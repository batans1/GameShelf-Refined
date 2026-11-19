using System.Text.RegularExpressions;

namespace GameShelf.Business.Services
{
    /// <summary>
    /// Upgrades CheapShark / Steam CDN thumbnail URLs to higher-resolution store art.
    /// Prefer Steam header (460×215) — fits modern store tiles without soft upscaling.
    /// </summary>
    public static partial class GameImageUrlHelper
    {
        public static string? Upgrade(string? thumbUrl, string? steamAppId = null, bool highQuality = false)
        {
            var appId = !string.IsNullOrWhiteSpace(steamAppId) && steamAppId != "0"
                ? steamAppId.Trim()
                : null;

            if (appId == null && !string.IsNullOrWhiteSpace(thumbUrl))
            {
                var match = SteamAppPathRegex().Match(thumbUrl);
                if (match.Success)
                    appId = match.Groups[1].Value;
            }

            var steamFile = highQuality ? "library_hero.jpg" : "header.jpg";

            if (appId != null)
                return $"https://cdn.cloudflare.steamstatic.com/steam/apps/{appId}/{steamFile}";

            if (string.IsNullOrWhiteSpace(thumbUrl))
                return thumbUrl;

            // CheapShark / Steam small capsules → header / hero
            foreach (var small in new[]
                     {
                         "capsule_sm_120.jpg", "capsule_sm_120.png",
                         "capsule_184x69.jpg", "capsule_184x69.png",
                         "capsule_231x87.jpg", "capsule_231x87.png",
                         "header_292x136.jpg",
                         "header.jpg"
                     })
            {
                if (thumbUrl.Contains(small, StringComparison.OrdinalIgnoreCase))
                    return thumbUrl.Replace(small, steamFile, StringComparison.OrdinalIgnoreCase);
            }

            return thumbUrl;
        }

        [GeneratedRegex(@"[/\\]steam[/\\]apps[/\\](\d+)[/\\]", RegexOptions.IgnoreCase)]
        private static partial Regex SteamAppPathRegex();
    }
}
