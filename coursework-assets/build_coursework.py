# -*- coding: utf-8 -*-
"""Generate GameShelf coursework DOCX (~12 pages)."""
from pathlib import Path
from docx import Document
from docx.shared import Pt, Cm, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

ASSETS = Path(r"D:\GameShelfForClaude\GameShelf\coursework-assets")
OUT_PATHS = [
    Path(r"D:\Download\Курсова работа Стоян Тончев (GameShelf).docx"),
    Path(r"D:\GameShelfForClaude\GameShelf\Курсова работа Стоян Тончев (GameShelf).docx"),
]


def set_run_font(run, name="Times New Roman", size=12, bold=False, italic=False):
    run.font.name = name
    run._element.rPr.rFonts.set(qn("w:eastAsia"), name)
    run.font.size = Pt(size)
    run.bold = bold
    run.italic = italic


def add_para(doc, text, *, size=12, bold=False, italic=False, align="justify",
             space_after=8, space_before=0, first_line=True):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.space_after = Pt(space_after)
    pf.space_before = Pt(space_before)
    pf.line_spacing_rule = WD_LINE_SPACING.ONE_POINT_FIVE
    if first_line and align == "justify":
        pf.first_line_indent = Cm(1.25)
    if align == "center":
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        pf.first_line_indent = Cm(0)
    elif align == "left":
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        pf.first_line_indent = Cm(0)
    elif align == "right":
        p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        pf.first_line_indent = Cm(0)
    else:
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    run = p.add_run(text)
    set_run_font(run, size=size, bold=bold, italic=italic)
    return p


def add_heading_custom(doc, text, level=1):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.space_before = Pt(16 if level == 1 else 12)
    pf.space_after = Pt(8)
    pf.line_spacing_rule = WD_LINE_SPACING.ONE_POINT_FIVE
    pf.first_line_indent = Cm(0)
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    run = p.add_run(text)
    set_run_font(run, size=14 if level == 1 else 13, bold=True)
    return p


def add_caption(doc, text):
    p = add_para(doc, text, size=11, italic=True, align="center", first_line=False, space_after=12)
    return p


def add_image(doc, path, width_inches=5.8):
    path = Path(path)
    if not path.exists():
        add_para(doc, f"[Липсва изображение: {path.name}]", italic=True, align="center", first_line=False)
        return
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.first_line_indent = Cm(0)
    p.paragraph_format.space_after = Pt(4)
    run = p.add_run()
    run.add_picture(str(path), width=Inches(width_inches))


def add_code(doc, text):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.space_before = Pt(6)
    pf.space_after = Pt(6)
    pf.first_line_indent = Cm(0)
    pf.line_spacing = 1.0
    # light shading
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), "F2F2F2")
    shd.set(qn("w:val"), "clear")
    p._p.get_or_add_pPr().append(shd)
    run = p.add_run(text)
    set_run_font(run, name="Consolas", size=9)
    return p


def set_cell_text(cell, text, bold=False, size=10):
    cell.text = ""
    p = cell.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    run = p.add_run(text)
    set_run_font(run, size=size, bold=bold)


def add_table(doc, headers, rows):
    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, h in enumerate(headers):
        set_cell_text(table.rows[0].cells[i], h, bold=True, size=10)
    for r_i, row in enumerate(rows):
        for c_i, val in enumerate(row):
            set_cell_text(table.rows[r_i + 1].cells[c_i], str(val), size=10)
    doc.add_paragraph()
    return table


def build():
    doc = Document()
    for section in doc.sections:
        section.top_margin = Cm(2.5)
        section.bottom_margin = Cm(2.5)
        section.left_margin = Cm(2.5)
        section.right_margin = Cm(2.5)

    # ---- Title page ----
    for _ in range(2):
        doc.add_paragraph()
    add_para(doc, "КУРСОВА РАБОТА", size=18, bold=True, align="center", first_line=False, space_after=18)
    add_para(doc, "Стоян Матеев Тончев", size=14, bold=True, align="center", first_line=False, space_after=10)
    add_para(doc, "Обща тема: „Разработване и изследване на програмни решения“",
             size=12, align="center", first_line=False, space_after=6)
    add_para(
        doc,
        "Индивидуална тема: „Уеб приложение GameShelf за агрегиране и изследване "
        "на игрови оферти чрез ASP.NET Core и външно API“",
        size=12, align="center", first_line=False, space_after=14,
    )
    add_para(doc, "Факултетен номер: 2601551026", size=12, align="center", first_line=False, space_after=4)
    add_para(doc, "Специалност: Информационна и мрежова сигурност", size=12, align="center", first_line=False, space_after=4)
    add_para(doc, "2026 г.", size=12, align="center", first_line=False, space_after=24)

    doc.add_page_break()

    # ---- 1. Увод ----
    add_heading_custom(doc, "1. Увод", 1)
    add_para(
        doc,
        "Цените на компютърните игри се променят често. В магазини като Steam, GOG и Epic Games "
        "една и съща игра може да е с различен процент намаление в различни дни, а потребителят "
        "рядко има време да проверява ръчно всеки каталог. Същевременно публичните API-та, които "
        "предоставят данни за оферти, имат ограничения върху честотата на заявките. Ако едно "
        "приложение ги извиква при всяко отваряне на страница, бързо се стига до забавяне или до "
        "отказ с код 429 (Too Many Requests).",
    )
    add_para(
        doc,
        "В тази курсова работа е разработено уеб приложението GameShelf. То събира live оферти "
        "от външното API на CheapShark, записва ги в локална база данни и ги показва през уеб "
        "интерфейс и REST endpoints. Освен прегледа на намаленията, системата позволява "
        "общностни оценки от типа „Buy Now / Wait / Not Worth It“, проследяване на кликове към "
        "магазина и лична „кошница на спестяванията“. Част от функционалността е свързана и с "
        "ролеви достъп: администратор, собственик на платформа и обикновен потребител.",
    )
    add_para(
        doc,
        "Целта на разработката е да се създаде работещо ASP.NET Core решение, което агрегира "
        "оферти надеждно и да се изследва поведението му при синхронизация с външно API и при "
        "натоварване със заявки. За постигането ѝ са поставени няколко задачи: да се проектира "
        "многослойна архитектура; да се реализира фонова синхронизация със защита срещу частично "
        "или неуспешно обновяване; да се въведе rate limiting към собственото API; да се "
        "проведат експерименти с unit тестове и с реални HTTP заявки; и да се анализират "
        "получените резултати.",
    )
    add_para(
        doc,
        "Проектът има учебен характер, но работи с реални данни. Изследването не претендира да "
        "бъде пълно натоварващо тестване на продукция, а да покаже как избраните програмни "
        "решения се държат при конкретни сценарии – успешна синхронизация, грешка от външното "
        "API и превишаване на лимита на заявки.",
    )

    # ---- 2. Теоретични основи ----
    add_heading_custom(doc, "2. Теоретични основи", 1)
    add_heading_custom(doc, "2.1. Агрегиране на данни от външно API", 2)
    add_para(
        doc,
        "Агрегаторът на оферти не продава игри сам по себе си. Той чете информация от външен "
        "източник, нормализира я и я представя по удобен начин. В GameShelf източникът е "
        "CheapShark – публично API, което връща списъци с намаления по магазини (storeID). "
        "За Steam, GOG и Epic Games са използвани съответно идентификатори 1, 7 и 25.",
    )
    add_para(
        doc,
        "Има два основни подхода. При първия всяка потребителска заявка отива директно към "
        "външното API. Предимството е „най-пресни“ данни, но цената е зависимост от наличността "
        "на услугата и бързо изчерпване на нейния rate limit. При втория подход данните се "
        "изтеглят периодично и се пазят локално. Потребителят чете от базата данни, а външното "
        "API се вика контролирано. GameShelf използва втория подход.",
    )

    add_heading_custom(doc, "2.2. Rate limiting", 2)
    add_para(
        doc,
        "Rate limiting ограничава броя заявки за даден период. В мрежовата сигурност това е "
        "основен механизъм срещу злоупотреби, случайни цикли и примитивни DoS опити. В "
        "ASP.NET Core се използва вграденият middleware за rate limiting с политики от типа "
        "fixed window – фиксиран прозорец от време и максимален брой разрешени заявки [1].",
    )
    add_para(
        doc,
        "В проекта са заложени три нива, обобщени в таблицата по-долу. При отказ отговорът е "
        "HTTP 429 с кратко съобщение. Идентификаторът на partition-а е потребителско име при "
        "вход или IP адрес при анонимен достъп.",
    )
    add_table(
        doc,
        ["Политика", "Лимит", "Прозорец", "Опашка"],
        [
            ["GlobalLimiter", "120", "1 мин.", "20"],
            ["AuthenticatedApiPolicy", "100", "1 мин.", "10"],
            ["AnonymousApiPolicy", "30", "1 мин.", "5"],
        ],
    )
    add_caption(doc, "Таблица 0. Конфигурирани rate limit политики в GameShelf.")

    add_heading_custom(doc, "2.3. Идемпотентна синхронизация", 2)
    add_para(
        doc,
        "Синхронизацията трябва да може да се изпълнява многократно без да създава дублирани "
        "записи. За live офертите ключът е външният DealId. Ако офертата вече съществува, се "
        "обновяват цена, отстъпка и време на последна синхронизация. Ако липсва в новия "
        "отговор на API-то, се третира като изтекла и се премахва. Ако обаче външното API върне "
        "грешка или празен резултат, съществуващите записи не трябва да се изтриват – иначе "
        "временен проблем би опразнил витрината.",
    )
    add_para(
        doc,
        "От гледна точка на сигурността и надеждността това е свързано с принципа „fail safe“. "
        "По-добре е потребителят за кратко да вижда малко остарели цени, отколкото празен "
        "каталог заради временен отказ на външната услуга. Същият принцип се среща и в "
        "препоръките за устойчиви API интеграции: външната зависимост се изолира, а локалното "
        "състояние се променя само след успешен и достатъчно пълен отговор [6].",
    )

    add_heading_custom(doc, "2.4. Общностен сигнал вместо само числова оценка", 2)
    add_para(
        doc,
        "Класическата оценка с звезди е удобна, но често е шумна: петица може да означава "
        "„играта е добра“, без да казва дали конкретната цена в момента е изгодна. Затова в "
        "GameShelf е избран друг модел – три вердикта, насочени към решението за покупка. "
        "Buy Now подсказва, че офертата си заслужава сега; Wait – че е по-разумно да се изчака; "
        "Not Worth It – че намалението не е достатъчно убедително. Към всеки вердикт има "
        "фиксиран набор от причини, което улеснява и статистиката, и модерацията.",
    )

    # ---- 3. Проектиране ----
    add_heading_custom(doc, "3. Проектиране на решението", 1)
    add_heading_custom(doc, "3.1. Изисквания", 2)
    add_para(
        doc,
        "Приложението трябва да показва live оферти за Steam, GOG и Epic Games; да позволява "
        "филтриране и сортиране; да поддържа custom оферти, създадени от собственици на "
        "платформи; да събира общностни оценки; да ограничава честотата на API заявките; и да "
        "синхронизира данните във фонов режим. Технологично е избрана платформата .NET 8 с "
        "ASP.NET Core MVC, Web API, Identity и Entity Framework Core върху SQL Server / LocalDB.",
    )

    add_heading_custom(doc, "3.2. Архитектура", 2)
    add_para(
        doc,
        "Решението е разделено на няколко проекта. Gameshelf.Web съдържа MVC контролери, API "
        "контролери, middleware, health checks и конфигурацията на приложението. "
        "Gameshelf.Business държи бизнес услугите, фоновата синхронизация и authorization "
        "handlers. Gameshelf.Data съдържа DbContext, миграции и seed данни. Gameshelf.Models "
        "описва domain entities и view models. Gameshelf.Tests съдържа автоматизирани тестове.",
    )
    add_image(doc, ASSETS / "fig1_architecture.png", 5.9)
    add_caption(doc, "Фигура 1. Архитектура на GameShelf – слоеве и външни зависимости.")

    add_heading_custom(doc, "3.3. Модел на данните", 2)
    add_para(
        doc,
        "Централната същност е GameDeal. Тя има поле Source с стойности Custom и Live. Live "
        "офертите носят DealId от CheapShark, StoreName и LastSyncedAt. Към офертата са "
        "свързани DealRating записи с уникален индекс по двойката (GameDealId, UserId) – един "
        "потребител може да има само една оценка за дадена оферта. Отделно се пазят DealClick "
        "събития, елементи от savings cart, потребителски профили и статус за модерация на "
        "текстови ревюта.",
    )
    add_para(
        doc,
        "Общностният вердикт не е класическа оценка от 1 до 5 звезди, а едно от три решения: "
        "Buy Now, Wait или Not Worth It, плюс предварително дефинирана причина. Това прави "
        "статистиката по-лесна за агрегиране и по-ясна за потребителя, който търси дали "
        "офертата „си заслужава сега“.",
    )

    add_heading_custom(doc, "3.4. Проектиране на синхронизацията", 2)
    add_para(
        doc,
        "Фоновата услуга LiveDealSyncBackgroundService стартира първия sync около 3 секунди "
        "след вдигане на приложението, след което повтаря процеса на всеки час. За всяка "
        "платформа се обхождат до 15 страници по 60 оферти (теоретичен максимум 900 записа). "
        "Между страниците има пауза от 400 ms, а между платформите – 600 ms. Така самият клиент "
        "намалява риска да предизвика rate limit към CheapShark.",
    )
    add_image(doc, ASSETS / "fig2_sync_flow.png", 4.6)
    add_caption(doc, "Фигура 2. Последователност при синхронизация на live офертите.")

    add_heading_custom(doc, "3.5. Проектиране на rate limiting", 2)
    add_para(
        doc,
        "Собственото API също е защитено. Контролерът /api/live-deals използва "
        "AnonymousApiPolicy. При превишаване на лимита ASP.NET Core може първо да постави "
        "заявката в кратка опашка (QueueLimit = 5) и едва след като опашката е пълна да я "
        "отхвърли с 429. Това е съзнателен компромис: кратки пикове се изглаждат, а продължителен "
        "burst се реже.",
    )

    # ---- 4. Реализация ----
    add_heading_custom(doc, "4. Програмна реализация", 1)
    add_heading_custom(doc, "4.1. Използвани средства", 2)
    add_para(
        doc,
        "Разработката е на C# / ASP.NET Core 8. Използвани са Entity Framework Core 8, ASP.NET "
        "Core Identity с роли, AutoMapper, Serilog (конзола и дневен файл), Swashbuckle "
        "(Swagger в Development), health checks към базата и към CheapShark, както и xUnit и "
        "Moq за тестовете. Пълният програмен код се предоставя отделно; тук са включени само "
        "фрагменти, нужни за обяснение на решенията.",
    )

    add_heading_custom(doc, "4.2. Четене от базата вместо директни API заявки", 2)
    add_para(
        doc,
        "Публичният endpoint за live оферти не вика CheapShark при всяка заявка. Той делегира "
        "към услуга, която чете вече синхронизираните записи от SQL Server, конвертира цените "
        "към евро и връща страница от резултата. Така потребителският трафик и външното API са "
        "разделени.",
    )
    add_code(
        doc,
        "[HttpGet]\n"
        "public async Task<ActionResult<IEnumerable<LiveDealDto>>> GetLiveDeals(\n"
        "    [FromQuery] string platform,\n"
        "    [FromQuery] int pageNumber = 1,\n"
        "    [FromQuery] int pageSize = 40)\n"
        "{\n"
        "    var size = Math.Clamp(pageSize, 1, 60);\n"
        "    var page = Math.Max(1, pageNumber);\n"
        "    var deals = await _externalDealsService\n"
        "        .GetLiveDealsAsync(platform.Trim(), page, size);\n"
        "    return Ok(deals);\n"
        "}",
    )
    add_para(
        doc,
        "Фрагментът показва и друга практическа мярка: pageSize се ограничава между 1 и 60, "
        "за да не може клиент да поиска прекалено голям отговор с една заявка.",
        first_line=True,
    )

    add_heading_custom(doc, "4.3. Запазване на старите данни при грешка", 2)
    add_para(
        doc,
        "В LiveDealSyncService при HTTP 429, друг неуспешен статус, съобщение „rate limit“ в "
        "тялото или мрежово изключение синхронизацията се прекъсва за текущата платформа. Ако "
        "няма надежден пълен списък с нови оферти, методът прекратява работата без да изтрива "
        "съществуващите live записи. Това е ключово за устойчивостта на витрината.",
    )
    add_code(
        doc,
        "if (hadApiErrorOrRateLimit || dealsList.Count == 0)\n"
        "{\n"
        "    _logger.LogWarning(\n"
        "        \"Live deal sync for {Platform} did not fetch any deals. \" +\n"
        "        \"Keeping existing live deals unchanged.\", platformName);\n"
        "    return;\n"
        "}",
    )

    add_heading_custom(doc, "4.4. Удостоверяване, роли и модерация", 2)
    add_para(
        doc,
        "Входът е през ASP.NET Identity. Поддържа се вход с потребителско име или имейл чрез "
        "собствен SignInManager. Ролите са Admin, PlatformOwner и User. Управлението на дадена "
        "платформа минава през resource-based политика PlatformAccessPolicy – администраторът "
        "има достъп до всички, а собственикът само до поверените му магазини.",
    )
    add_para(
        doc,
        "Текстовите ревюта минават през ReviewModerationService. При открит нецензурен език "
        "текстът се цензурира, а потребителят получава предупреждения. След няколко "
        "предупреждения следват временни ограничения (timeout) с нарастваща продължителност. "
        "Така оценката може да се запази, но злоупотребата с текста се ограничава.",
    )

    add_heading_custom(doc, "4.5. Health checks и наблюдаемост", 2)
    add_para(
        doc,
        "Приложението експонира endpoint /health с три проверки: достъпност на базата данни, "
        "наличие на live оферти след sync и достижимост на CheapShark (/stores с кратък "
        "timeout). Това не замества пълния мониторинг, но дава бърз сигнал дали системата е "
        "готова да обслужва потребители. Логовете чрез Serilog се пишат в конзолата и в "
        "дневно ротиран файл, което помогна и при записването на резултатите от реалния sync.",
    )

    add_heading_custom(doc, "4.6. Потребителски интерфейс и API документация", 2)
    add_para(
        doc,
        "Интерфейсът е реализиран с Razor изгледи. Началната страница представя наличните "
        "магазини. Страницата с оферти показва карти с отстъпка, цена в евро и филтри по цена "
        "и минимален процент намаление. Разделът Featured подрежда игри според общностния "
        "вердикт. В Development среда е налична и Swagger документация на REST API-то.",
    )
    add_para(
        doc,
        "Пример за вход и изход към публичното API: заявка "
        "GET /api/live-deals?platform=Steam&pageNumber=1&pageSize=1 връща JSON масив с полета "
        "като title, salePriceUsd, normalPriceUsd, salePriceEur, savingsPercent, thumbUrl и "
        "dealUrl. При липса на параметър platform отговорът е HTTP 400 с кратко съобщение за "
        "грешка. При превишен лимит – HTTP 429. Тази предвидимост е важна, ако API-то се ползва "
        "не само от собствения UI, но и от външен клиент.",
    )
    add_image(doc, ASSETS / "screen_home_full.png", 5.8)
    add_caption(doc, "Фигура 5. Начален екран на GameShelf с наличните магазини.")
    add_image(doc, ASSETS / "screen_steam_deals.png", 5.8)
    add_caption(doc, "Фигура 6. Live оферти за Steam – данни, заредени от локалната база.")
    add_image(doc, ASSETS / "screen_featured.png", 5.8)
    add_caption(doc, "Фигура 7. Featured games според общностния вердикт „Buy now“.")
    add_image(doc, ASSETS / "screen_swagger.png", 5.8)
    add_caption(doc, "Фигура 8. Swagger UI с групираните REST endpoints на GameShelf API.")

    # ---- 5. Експерименти ----
    add_heading_custom(doc, "5. Експерименти и анализ на резултатите", 1)
    add_heading_custom(doc, "5.1. Методика", 2)
    add_para(
        doc,
        "Проведени са три групи проверки. Първата е автоматизиран unit тестов набор върху "
        "LiveDealSyncService с подменен HTTP слой (scripted handler), така че да се симулират "
        "успех, 429, празен отговор и мрежова грешка без реални заявки към CheapShark. Втората "
        "е наблюдение на реален sync при стартиране на приложението спрямо живото API. Третата "
        "е burst тест към собствения endpoint /api/live-deals с 45 едновременни заявки, за да "
        "се провери AnonymousApiPolicy.",
    )
    add_para(
        doc,
        "Целта не е да се измери маркетинговата „точност“ на офертите, а поведението на "
        "програмните механизми: идемпотентност, защита на старите данни и реакцията при "
        "превишен лимит.",
    )

    add_heading_custom(doc, "5.2. Unit тестове на синхронизацията", 2)
    add_para(
        doc,
        "Изпълнен е филтър върху тестовете за LiveDealSync. Резултатът е 15 успешни теста "
        "(0 неуспешни) за около 9 секунди. По-важните сценарии и очакваното поведение са "
        "обобщени в таблица 1.",
    )
    add_table(
        doc,
        ["№", "Сценарий", "Наблюдаван резултат"],
        [
            ["1", "Успешен feed с savings > 0", "Запис в USD; DealId се декодира"],
            ["2", "Два sync-а със същия feed", "Без дубликати (идемпотентност)"],
            ["3", "Оферта липсва в новия feed", "Изтрива се като expired; цените се обновяват"],
            ["4", "HTTP 429 / 500 / 503", "Старите deals се запазват; няма „буря“ от retries"],
            ["5", "Тяло с „rate limit“ при 200", "Старите deals се запазват"],
            ["6", "Празен масив []", "Витрината не се опразва"],
            ["7", "Грешка на страница 1 след пълна страница 0", "Частичният резултат не се записва"],
            ["8", "Максимум страници", "Спира на 15 × 60 = 900 оферти"],
            ["9", "Пауза между страници / платформи", "≥ ~400 ms / ~600 ms"],
        ],
    )
    add_caption(doc, "Таблица 1. Резултати от unit тестовете на LiveDealSyncService.")
    add_para(
        doc,
        "Особено показателен е сценарий 7. Ако първата страница е успешна, а втората върне "
        "429, системата не записва „наполовина“ изтеглен списък. В противен случай офертите, "
        "които просто още не са били свалени, биха изглеждали като изтекли и биха били изтрити. "
        "Това е пример как защитата срещу rate limit трябва да се мисли заедно с логиката за "
        "expiry, а не отделно от нея.",
    )

    add_heading_custom(doc, "5.3. Реален sync при стартиране", 2)
    add_para(
        doc,
        "При стартиране на приложението във Development среда фоновата услуга извърши пълен "
        "sync към CheapShark. От логовете се вижда следната картина: Steam – 900 оферти "
        "(премахнати 8 изтекли); GOG – 900 оферти; Epic Games – 809 оферти. Целият цикъл приключи "
        "успешно за около половин минута. След това UI страницата за Steam показва пагинация "
        "от порядъка на 51 страници, което съответства на записаните live deals.",
    )
    add_image(doc, ASSETS / "fig4_sync_run.png", 5.6)
    add_caption(doc, "Фигура 4. Брой синхронизирани оферти и приблизително време по платформи.")
    add_para(
        doc,
        "Тези числа потвърждават, че горният праг от 900 оферти на магазин е достижим в "
        "практика за Steam и GOG. Epic върна по-малко от максимума, затова sync-ът спря по-рано "
        "при по-къса последна страница – според заложената логика.",
    )

    add_heading_custom(doc, "5.4. Burst тест на собствения rate limit", 2)
    add_para(
        doc,
        "Към http://localhost:5068/api/live-deals?platform=Steam&pageSize=1 бяха изпратени "
        "45 едновременни GET заявки от една и съща машина (един и същ IP partition). "
        "Конфигурацията на AnonymousApiPolicy е PermitLimit = 30, Window = 1 минута, "
        "QueueLimit = 5.",
    )
    add_table(
        doc,
        ["Резултат", "Брой заявки", "Средно време", "Тълкуване"],
        [
            ["HTTP 200", "30", "~96 ms", "В рамките на PermitLimit"],
            ["Timeout / опашка", "5", "~20 s", "Заети места в QueueLimit"],
            ["HTTP 429", "10", "~93 ms", "Опашката е пълна; отказ"],
        ],
    )
    add_caption(doc, "Таблица 2. Резултати от burst теста (45 едновременни заявки).")
    add_image(doc, ASSETS / "fig3_ratelimit.png", 5.6)
    add_caption(doc, "Фигура 3. Разпределение на отговорите при burst към /api/live-deals.")
    add_para(
        doc,
        "Полученото съотношение 30 / 5 / 10 съвпада точно с параметрите на политиката: тридесет "
        "разрешени заявки, пет места в опашката и останалите десет отхвърлени веднага с текст "
        "„Rate limit exceeded. Please try again later.“ Това показва, че механизмът не е само "
        "конфигуриран „на хартия“, а работи при реален конкурентен трафик.",
    )
    add_para(
        doc,
        "В предварителен последователен тест се наблюдаваше друго поведение: след изчерпване "
        "на лимита следващите заявки чакаха в опашката и при кратък клиентски timeout изглеждаха "
        "като „виси“. Това е полезен практически извод – при наличие на QueueLimit мониторингът "
        "трябва да следи не само 429, но и нарастващото време за отговор.",
    )

    add_heading_custom(doc, "5.5. Сравнение на подходите в светлината на резултатите", 2)
    add_para(
        doc,
        "Ако GameShelf викаше CheapShark при всяко зареждане на страница, burst от няколко "
        "потребители лесно би се превърнал в burst към външната услуга. С избраната схема "
        "външният трафик е почти константен – около един пълен sync на час – а потребителският "
        "трафик се обслужва от SQL Server и се реже от локалния rate limiter. Това разделяне "
        "се оказа работещо и в практиката: UI-то остана използваемо веднага след sync-а, а "
        "експериментът с 45 заявки натовари собствения API, без да генерира 45 нови обръщения "
        "към CheapShark.",
    )
    add_para(
        doc,
        "От гледна точка на учебната специалност това е добър пример как мерките за защита и "
        "мерките за надеждност се преплитат. Rate limiting пази ресурсите. Идемпотентният sync "
        "пази целостта на данните. Опашката пред отказа смекчава кратки пикове, но изисква "
        "внимание към латентността. Нито един от тези елементи сам по себе си не е достатъчен; "
        "стойността идва от комбинацията им.",
    )

    add_heading_custom(doc, "5.6. Ограничения на експеримента", 2)
    add_para(
        doc,
        "Тестовете са правени локално, върху Development конфигурация и LocalDB. Те не "
        "измерват поведение в облак с много различни IP адреси или с reverse proxy. Unit "
        "тестовете за sync умишлено не зависят от реалната наличност на CheapShark; реалният "
        "sync е една наблюдавана сесия и може да се различава в други дни според каталога на "
        "магазините. Не е правен продължителен тест през няколко часови цикъла на фоновата "
        "услуга. Въпреки това комбинацията от автоматизирани сценарии и живи измервания дава "
        "достатъчно основание за изводи относно избраните програмни решения.",
    )

    # ---- 6. Заключение ----
    add_heading_custom(doc, "6. Заключение", 1)
    add_para(
        doc,
        "В рамките на курсовата работа беше разработено уеб приложението GameShelf – ASP.NET "
        "Core решение за агрегиране на игрови оферти от външно API, с локално съхранение, "
        "общностни оценки, ролеви достъп и REST интерфейс. Основният технически акцент падна "
        "върху надеждната синхронизация и върху ограничаването на заявките.",
    )
    add_para(
        doc,
        "Експериментите показаха, че sync-ът може да зареди стотици оферти на платформа и че "
        "при грешка или rate limit от външния източник старите данни се запазват. Burst "
        "тестът към собственото API потвърди политиката от 30 заявки в минута за анонимни "
        "клиенти: 30 успешни отговора, 5 заявки в опашка и 10 отказа с HTTP 429. Unit "
        "тестовете допълниха картината с проверки за идемпотентност, expiry и паузите между "
        "заявките към CheapShark.",
    )
    add_para(
        doc,
        "Работата позволи да се приложат на практика многослойна архитектура, фонови услуги, "
        "Identity и resource-based authorization, както и мерки, близки до мрежовата сигурност "
        "– rate limiting, валидация на вход и базова модерация. Възможни продължения са по-богато "
        "интеграционно тестване с WebApplicationFactory, метрики върху опашката на rate "
        "limiter-а и разширяване на sync-а към още магазини без да се нарушават лимитите на "
        "външното API.",
    )

    # ---- 7. Източници ----
    add_heading_custom(doc, "7. Използвани източници", 1)
    sources = [
        "[1] Microsoft Learn. Rate limiting middleware in ASP.NET Core. "
        "https://learn.microsoft.com/aspnet/core/performance/rate-limit",
        "[2] CheapShark API documentation. https://apidocs.cheapshark.com/",
        "[3] Microsoft Learn. Background tasks with hosted services in ASP.NET Core. "
        "https://learn.microsoft.com/aspnet/core/fundamentals/host/hosted-services",
        "[4] Microsoft Learn. Policy-based authorization in ASP.NET Core. "
        "https://learn.microsoft.com/aspnet/core/security/authorization/policies",
        "[5] Microsoft Learn. Overview of ASP.NET Core MVC. "
        "https://learn.microsoft.com/aspnet/core/mvc/overview",
        "[6] OWASP Foundation. API Security Top 10. "
        "https://owasp.org/www-project-api-security/",
    ]
    for s in sources:
        add_para(doc, s, align="left", first_line=False, space_after=6)

    # Save
    for out in OUT_PATHS:
        out.parent.mkdir(parents=True, exist_ok=True)
        doc.save(str(out))
        print("saved", out)

    # rough char count
    text = "\n".join(p.text for p in doc.paragraphs)
    print("paragraph_chars", len(text))
    print("approx_pages_1800", round(len(text) / 1800, 1))


if __name__ == "__main__":
    build()
