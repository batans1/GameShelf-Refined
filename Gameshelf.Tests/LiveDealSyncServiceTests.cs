using System.Diagnostics;
using System.Globalization;
using System.Net;
using System.Text;
using System.Text.Json;
using System.Text.RegularExpressions;
using GameShelf.Business.Services.Implementations;
using GameShelf.Data.Persistance;
using GameShelf.Models.Domain.Entities;
using Microsoft.EntityFrameworkCore;
using Microsoft.Extensions.Logging.Abstractions;
using Moq;
using Xunit;

namespace GameShelf.Tests;

/// <summary>
/// Tests for the CheapShark synchronisation: data mapping, idempotency, expiry, fault tolerance
/// (HTTP errors, rate limiting, network failures) and the client-side throttling (page cap + delays).
/// The HTTP layer is replaced by a scripted handler, so no real network calls are made.
/// </summary>
public class LiveDealSyncServiceTests
{
    private static readonly CultureInfo Inv = CultureInfo.InvariantCulture;

    // Delays in the service are 400 ms between pages and 600 ms between platforms.
    // A tolerance is used because timers may fire slightly early.
    private static readonly TimeSpan MinPageGap = TimeSpan.FromMilliseconds(350);

    // ---------- test infrastructure ----------

    private sealed class ScriptedHandler : HttpMessageHandler
    {
        public Func<HttpRequestMessage, int, HttpResponseMessage> Respond { get; set; }
        public List<(Uri Uri, DateTime At)> Requests { get; } = new();

        public ScriptedHandler(Func<HttpRequestMessage, int, HttpResponseMessage> respond) => Respond = respond;

        protected override Task<HttpResponseMessage> SendAsync(HttpRequestMessage request, CancellationToken cancellationToken)
        {
            Requests.Add((request.RequestUri!, DateTime.UtcNow));
            return Task.FromResult(Respond(request, Requests.Count));
        }
    }

    private static (LiveDealSyncService Service, ApplicationDbContext Db, ScriptedHandler Handler) Create(
        Func<HttpRequestMessage, int, HttpResponseMessage> respond,
        params string[] platformNames)
    {
        var options = new DbContextOptionsBuilder<ApplicationDbContext>()
            .UseInMemoryDatabase(Guid.NewGuid().ToString("N"))
            .Options;
        var db = new ApplicationDbContext(options);

        foreach (var name in platformNames)
        {
            db.Platforms.Add(new Platform
            {
                Id = Guid.NewGuid(),
                Name = name,
                WebsiteUrl = "https://example.com",
                SupportUrl = "https://example.com/help"
            });
        }
        db.SaveChanges();

        var handler = new ScriptedHandler(respond);
        var factory = new Mock<IHttpClientFactory>();
        factory.Setup(f => f.CreateClient(It.IsAny<string>()))
               .Returns(() => new HttpClient(handler, disposeHandler: false));

        var service = new LiveDealSyncService(db, factory.Object, NullLogger<LiveDealSyncService>.Instance);
        return (service, db, handler);
    }

    /// <summary>Builds a CheapShark-style JSON array (numbers are strings, like the real API).</summary>
    private static string BuildFeed(int count, int startIndex = 0, string idPrefix = "deal", decimal salePrice = 4.99m, decimal savings = 75m)
    {
        var items = Enumerable.Range(startIndex, count).Select(i => new
        {
            title = $"Game {i}",
            dealID = $"{idPrefix}{i}",
            salePrice = salePrice.ToString("0.00", Inv),
            normalPrice = "19.99",
            savings = savings.ToString("0.000000", Inv),
            thumb = "https://example.com/thumb.jpg",
            steamAppID = "123"
        });
        return JsonSerializer.Serialize(items);
    }

    private static HttpResponseMessage Ok(string json) =>
        new(HttpStatusCode.OK) { Content = new StringContent(json, Encoding.UTF8, "application/json") };

    private static HttpResponseMessage Status(HttpStatusCode code, string body = "") =>
        new(code) { Content = new StringContent(body, Encoding.UTF8, "application/json") };

    private static int PageNumber(HttpRequestMessage request) =>
        int.Parse(Regex.Match(request.RequestUri!.Query, @"pageNumber=(\d+)").Groups[1].Value, Inv);

    // ---------- data mapping ----------

    [Fact]
    public async Task Sync_StoresDealsInUsd_SkipsZeroSavings_AndDecodesDealIds()
    {
        var json = JsonSerializer.Serialize(new[]
        {
            new { title = "Discounted", dealID = "abc%2Fdef%3D", salePrice = "4.99", normalPrice = "19.99", savings = "75.037519", thumb = "https://example.com/t.jpg", steamAppID = "10" },
            new { title = "Not discounted", dealID = "zzz", salePrice = "9.99", normalPrice = "9.99", savings = "0.000000", thumb = "https://example.com/t.jpg", steamAppID = "11" }
        });
        var (service, db, _) = Create((_, _) => Ok(json), "Steam");

        await service.SyncLiveDealsForPlatformAsync("Steam");

        var deal = await db.GameDeals.SingleAsync();
        Assert.Equal("Discounted", deal.Name);
        Assert.Equal("abc/def=", deal.DealId);          // percent-encoding is removed
        Assert.Equal(4.99m, deal.Price);                // stored in USD, converted only when displayed
        Assert.Equal(19.99m, deal.OriginalPrice);
        Assert.Equal(75, deal.DiscountPercent);
        Assert.Equal(DealSource.Live, deal.Source);
        Assert.Equal("Steam", deal.StoreName);
        Assert.True(deal.IsActive && deal.IsAvailable);
    }

    // ---------- idempotency and expiry ----------

    [Fact]
    public async Task Sync_RunTwiceWithSameFeed_DoesNotCreateDuplicates()
    {
        var feed = BuildFeed(10);
        var (service, db, _) = Create((_, _) => Ok(feed), "Steam");

        await service.SyncLiveDealsForPlatformAsync("Steam");
        await service.SyncLiveDealsForPlatformAsync("Steam");

        Assert.Equal(10, await db.GameDeals.CountAsync());
        Assert.Equal(10, await db.GameDeals.Select(d => d.DealId).Distinct().CountAsync());
    }

    [Fact]
    public async Task Sync_DealMissingFromNewFeed_IsRemoved_AndChangedPriceIsUpdated()
    {
        var current = BuildFeed(3, salePrice: 4.99m);
        var (service, db, handler) = Create((_, _) => Ok(current), "Steam");
        await service.SyncLiveDealsForPlatformAsync("Steam");
        Assert.Equal(3, await db.GameDeals.CountAsync());

        // Next hour: deal2 is gone, deal0 got cheaper.
        current = BuildFeed(2, salePrice: 2.49m);
        await service.SyncLiveDealsForPlatformAsync("Steam");

        Assert.Equal(2, await db.GameDeals.CountAsync());
        Assert.DoesNotContain(db.GameDeals, d => d.DealId == "deal2");
        Assert.All(db.GameDeals, d => Assert.Equal(2.49m, d.Price));
    }

    // ---------- fault tolerance: the old data must survive a failed sync ----------

    [Theory]
    [InlineData(HttpStatusCode.TooManyRequests)]
    [InlineData(HttpStatusCode.BadRequest)]
    [InlineData(HttpStatusCode.InternalServerError)]
    [InlineData(HttpStatusCode.ServiceUnavailable)]
    public async Task Sync_HttpErrorStatus_KeepsExistingDeals_AndStopsImmediately(HttpStatusCode failure)
    {
        var failing = false;
        var feed = BuildFeed(5);
        var (service, db, handler) = Create((_, _) => failing ? Status(failure, "oops") : Ok(feed), "Steam");
        await service.SyncLiveDealsForPlatformAsync("Steam");
        var requestsAfterFirstSync = handler.Requests.Count;

        failing = true;
        await service.SyncLiveDealsForPlatformAsync("Steam");

        Assert.Equal(5, await db.GameDeals.CountAsync());
        Assert.Equal(requestsAfterFirstSync + 1, handler.Requests.Count); // one failed request, no retry storm
    }

    [Fact]
    public async Task Sync_RateLimitMessageInBody_KeepsExistingDeals()
    {
        var limited = false;
        var feed = BuildFeed(5);
        var (service, db, _) = Create((_, _) => limited ? Ok("{\"error\":\"Rate limit exceeded\"}") : Ok(feed), "Steam");
        await service.SyncLiveDealsForPlatformAsync("Steam");

        limited = true;
        await service.SyncLiveDealsForPlatformAsync("Steam");

        Assert.Equal(5, await db.GameDeals.CountAsync());
    }

    [Fact]
    public async Task Sync_EmptyResponse_DoesNotWipeExistingDeals()
    {
        var empty = false;
        var feed = BuildFeed(5);
        var (service, db, _) = Create((_, _) => empty ? Ok("[]") : Ok(feed), "Steam");
        await service.SyncLiveDealsForPlatformAsync("Steam");

        empty = true;
        await service.SyncLiveDealsForPlatformAsync("Steam");

        Assert.Equal(5, await db.GameDeals.CountAsync());
    }

    [Fact]
    public async Task Sync_NetworkFailure_IsHandled_AndKeepsExistingDeals()
    {
        var down = false;
        var feed = BuildFeed(5);
        var (service, db, _) = Create((_, _) => down ? throw new HttpRequestException("network down") : Ok(feed), "Steam");
        await service.SyncLiveDealsForPlatformAsync("Steam");

        down = true;
        var ex = await Record.ExceptionAsync(() => service.SyncLiveDealsForPlatformAsync("Steam"));

        Assert.Null(ex);
        Assert.Equal(5, await db.GameDeals.CountAsync());
    }

    [Fact]
    public async Task Sync_FailureOnLaterPage_DiscardsPartialResult()
    {
        // Page 0 is fine (a full page), page 1 is rate limited: nothing must be written,
        // otherwise a half-downloaded feed would make the "missing" deals look expired.
        var (service, db, _) = Create((req, _) => PageNumber(req) == 0 ? Ok(BuildFeed(60)) : Status(HttpStatusCode.TooManyRequests), "Steam");

        await service.SyncLiveDealsForPlatformAsync("Steam");

        Assert.Equal(0, await db.GameDeals.CountAsync());
    }

    // ---------- client-side rate limiting (throttling towards CheapShark) ----------

    [Fact]
    public async Task Sync_FullPageThenShortPage_RequestsTwoPages_WithDelayBetweenThem()
    {
        var (service, db, handler) = Create((req, _) => PageNumber(req) == 0 ? Ok(BuildFeed(60)) : Ok(BuildFeed(10, startIndex: 60)), "Steam");

        await service.SyncLiveDealsForPlatformAsync("Steam");

        Assert.Equal(2, handler.Requests.Count);
        Assert.Equal(70, await db.GameDeals.CountAsync());
        Assert.True(handler.Requests[1].At - handler.Requests[0].At >= MinPageGap,
            "A pause is expected between two page requests.");
    }

    [Fact]
    public async Task Sync_NeverEndingFeed_StopsAtPageCap_AndKeepsDelaysBetweenRequests()
    {
        var (service, db, handler) = Create((req, _) => Ok(BuildFeed(60, startIndex: PageNumber(req) * 60)), "Steam");

        var sw = Stopwatch.StartNew();
        await service.SyncLiveDealsForPlatformAsync("Steam");
        sw.Stop();

        Assert.Equal(15, handler.Requests.Count);          // MaxPages
        Assert.Equal(900, await db.GameDeals.CountAsync()); // 15 pages x 60 deals
        for (var i = 1; i < handler.Requests.Count; i++)
        {
            Assert.True(handler.Requests[i].At - handler.Requests[i - 1].At >= MinPageGap,
                $"Gap before request {i + 1} is too small.");
        }
        Assert.True(sw.Elapsed >= TimeSpan.FromMilliseconds(14 * 350));
    }

    [Fact]
    public async Task Sync_UnsupportedPlatform_MakesNoRequests()
    {
        var (service, db, handler) = Create((_, _) => Ok(BuildFeed(5)), "EA App");

        await service.SyncLiveDealsForPlatformAsync("EA App");

        Assert.Empty(handler.Requests);
        Assert.Equal(0, await db.GameDeals.CountAsync());
    }

    [Fact]
    public async Task SyncAll_UsesCorrectStoreIdPerPlatform_AndPausesBetweenPlatforms()
    {
        var (service, db, handler) = Create((req, n) => Ok(BuildFeed(5, idPrefix: $"r{n}-")), "Steam", "GOG", "Epic Games");

        var sw = Stopwatch.StartNew();
        await service.SyncAllLiveDealsAsync();
        sw.Stop();

        Assert.Equal(3, handler.Requests.Count);
        Assert.Contains("storeID=1&", handler.Requests[0].Uri.Query);   // Steam
        Assert.Contains("storeID=7&", handler.Requests[1].Uri.Query);   // GOG
        Assert.Contains("storeID=25&", handler.Requests[2].Uri.Query);  // Epic Games
        Assert.Equal(15, await db.GameDeals.CountAsync());
        Assert.True(sw.Elapsed >= TimeSpan.FromMilliseconds(3 * 550));  // 3 x 600 ms pause
    }
}
