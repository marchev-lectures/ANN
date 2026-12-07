"""Kittie interface strings (site, tools). Languages: bg, en.

The language is the `theme.language` of mkdocs.yml (bg | en). Add a language
by adding a dictionary with the same keys.
"""
from __future__ import annotations

import re
from pathlib import Path

LANGS = ("bg", "en")

S = {
    "bg": {
        # navigation
        "nav.home": "Начало", "nav.curricula": "Учебни програми", "nav.map": "Карта на програмите",
        "nav.runs": "Курсове", "nav.materials": "Материали", "nav.tags": "Етикети",
        "nav.about": "За авторите", "nav.instructors": "За преподаватели", "nav.help": "Помощ",
        "pub.title": "Данни за изданието", "pub.publisher": "Издател", "pub.year": "Година",
        "pub.edition": "Издание", "pub.license": "Лиценз", "pub.url": "Адрес", "pub.authors": "Автори",
        "instr.index": "Въведение", "instr.workflow": "Работен процес (./main.sh)",
        "instr.adding": "Добавяне на методическа единица", "instr.designing": "Проектиране на програма",
        "instr.running": "Провеждане на курс", "instr.modes": "Преподаване и самостоятелна работа",
        "instr.reference": "Справочник catalog.yml",
        # generated pages
        "page.tags": "Етикети", "page.map.title": "Карта на учебните програми",
        "page.map.text": "Всички методически единици са в едно общо пространство. Всяка учебна програма е път с "
                         "различен цвят. Кликнете програма в легендата, за да я откроите; светещите единици са "
                         "следващите стъпки според отбелязаното като „Готово ✓“.",
        "page.steps": "Стъпки", "page.run.curriculum": "Учебна програма",
        "page.run.text": "Новите материали се отключват постепенно по време на курса.",
        "page.runs.current": "Текущи курсове", "page.empty": "Все още няма публикувани материали в този раздел.",
        "list.choice": "По избор:", "list.optional": "Допълнително:", "list.or": "или",
        "card.modules": "{m} модула · {s} стъпки", "card.unlocked": "Отключени стъпки: {n} от {t}",
        "tags.level": "По ниво", "tags.type": "По вид", "tags.topic": "По тема",
        "locked": "Скоро", "cite.title": "Как да цитирате",
        "video": "Видео", "flash.loading": "▶ Зареждане на Flash анимацията (Ruffle)…",
        "flash.note": "Flash анимацията се възпроизвежда с <a href=\"https://ruffle.rs\" target=\"_blank\" "
                      "rel=\"noopener\">Ruffle</a> — емулатор на Flash, написан на Rust.",
        "ext.open": "Отвори ↗", "ext.note": "Материалът се отваря в нов раздел на браузъра.",
        "pdf.note": "Ако прегледът не се зарежда (напр. на телефон), използвайте бутона по-горе.",
        "pptx.only": "Запишете презентацията като .pptx.",
        # unit box
        "btn.colab": "Отвори в Colab", "btn.nb": "Изтегли тетрадката", "btn.slides": "Презентация (слайдове)",
        "btn.original": "Изтегли оригинала", "btn.newwin": "Отвори в нов прозорец", "btn.download": "Изтегли",
        "btn.fullscreen": "Отвори на цял екран",
        "box.done": "Готово", "box.done.title": "Отбележете, когато приключите с тази единица",
        "box.goals": "Цели:", "box.related": "Свързани:",
        # build messages / validation
        "err.data": "Грешки в учебните данни:",
        "err.unknown_id": "непознат идентификатор {e} в <!-- {kind} -->",
        "err.video": "не разпознавам видео адреса {u} (YouTube/Vimeo)",
        "err.flash": "Flash файлът {f} не съществува",
        "log.newpub": "Нова публикация без запис в catalog.yml: docs/%s (id: %s)",
        "log.showall": "SHOW_ALL=1: публикувани са ВСИЧКИ единици (преглед)",
        "log.pptx_tmp": "%s е показан временно; за редактируема страница изпълнете: python scripts/pptx_to_md.py docs/%s",
        "v.no_id": "единица без id: {t}", "v.dup_id": "повторен id в catalog.yml: '{id}'",
        "v.missing": "{w}: липсва поле '{k}'", "v.type": "{w}: непознат вид '{v}' (позволени: {a})",
        "v.level": "{w}: непознато ниво '{v}' (позволени: {a})", "v.file_or_url": "{w}: нужно е 'file' или 'url'",
        "v.only_one": "{w}: посочете само едно от 'file' и 'url'", "v.related": "{w}: непозната единица в related: '{r}'",
        "v.nofile": "{w}: файлът docs/{f} не съществува", "v.run_noid": "courses.yml: курс без id",
        "v.run_dup": "{w}: повторен id", "v.run_path": "{w}: непозната учебна програма '{p}'",
        "v.run_int": "{w}: 'unlocked' трябва да е цяло число", "v.run_extra": "{w}: непозната единица в extra: '{x}'",
        "v.color": "{w}: color трябва да е във вида \"#1e88e5\"", "v.p_unknown": "{w}: непозната единица '{u}'",
        "v.p_twice": "{w}: единицата '{u}' е поставена {n} пъти", "v.edge": "{w}: стрелката {e} трябва да е [от, към]",
        "v.edge_out": "{w}: стрелката {e} сочи към единица извън програмата", "v.cycle": "{w}: цикъл в стрелките: {c}",
        "w.catalog": "catalog.yml '{id}'", "w.run": "courses.yml курс '{id}'",
    },
    "en": {
        "nav.home": "Home", "nav.curricula": "Curricula", "nav.map": "Curriculum map",
        "nav.runs": "Courses", "nav.materials": "Materials", "nav.tags": "Tags",
        "nav.about": "About the authors", "nav.instructors": "For instructors", "nav.help": "Help",
        "pub.title": "Publication details", "pub.publisher": "Publisher", "pub.year": "Year",
        "pub.edition": "Edition", "pub.license": "License", "pub.url": "URL", "pub.authors": "Authors",
        "instr.index": "Introduction", "instr.workflow": "Workflow (./main.sh)",
        "instr.adding": "Adding a unit", "instr.designing": "Designing a curriculum",
        "instr.running": "Running a course", "instr.modes": "Teaching and self-study",
        "instr.reference": "catalog.yml reference",
        "page.tags": "Tags", "page.map.title": "Curriculum map",
        "page.map.text": "All learning units share one space. Every curriculum is a path in its own colour. "
                         "Click a curriculum in the legend to highlight it; glowing units are the next steps "
                         "according to what you marked as “Done ✓”.",
        "page.steps": "Steps", "page.run.curriculum": "Curriculum",
        "page.run.text": "New materials are unlocked gradually during the course.",
        "page.runs.current": "Current courses", "page.empty": "No materials published in this section yet.",
        "list.choice": "Choose one:", "list.optional": "Optional:", "list.or": "or",
        "card.modules": "{m} modules · {s} steps", "card.unlocked": "Unlocked steps: {n} of {t}",
        "tags.level": "By level", "tags.type": "By type", "tags.topic": "By topic",
        "locked": "Coming soon", "cite.title": "How to cite",
        "video": "Video", "flash.loading": "▶ Loading the Flash animation (Ruffle)…",
        "flash.note": "The Flash animation is played with <a href=\"https://ruffle.rs\" target=\"_blank\" "
                      "rel=\"noopener\">Ruffle</a> — a Flash emulator written in Rust.",
        "ext.open": "Open ↗", "ext.note": "The material opens in a new browser tab.",
        "pdf.note": "If the preview does not load (e.g. on a phone), use the button above.",
        "pptx.only": "Save the presentation as .pptx.",
        "btn.colab": "Open in Colab", "btn.nb": "Download notebook", "btn.slides": "Presentation (slides)",
        "btn.original": "Download original", "btn.newwin": "Open in a new window", "btn.download": "Download",
        "btn.fullscreen": "Open full screen",
        "box.done": "Done", "box.done.title": "Tick when you have finished this unit",
        "box.goals": "Goals:", "box.related": "Related:",
        "err.data": "Errors in the course data:",
        "err.unknown_id": "unknown identifier {e} in <!-- {kind} -->",
        "err.video": "unrecognised video address {u} (YouTube/Vimeo)",
        "err.flash": "Flash file {f} does not exist",
        "log.newpub": "New publication without a catalog.yml entry: docs/%s (id: %s)",
        "log.showall": "SHOW_ALL=1: ALL units are published (preview)",
        "log.pptx_tmp": "%s is shown temporarily; for an editable page run: python scripts/pptx_to_md.py docs/%s",
        "v.no_id": "unit without id: {t}", "v.dup_id": "duplicate id in catalog.yml: '{id}'",
        "v.missing": "{w}: missing field '{k}'", "v.type": "{w}: unknown type '{v}' (allowed: {a})",
        "v.level": "{w}: unknown level '{v}' (allowed: {a})", "v.file_or_url": "{w}: 'file' or 'url' is required",
        "v.only_one": "{w}: give only one of 'file' and 'url'", "v.related": "{w}: unknown unit in related: '{r}'",
        "v.nofile": "{w}: file docs/{f} does not exist", "v.run_noid": "courses.yml: course without id",
        "v.run_dup": "{w}: duplicate id", "v.run_path": "{w}: unknown curriculum '{p}'",
        "v.run_int": "{w}: 'unlocked' must be an integer", "v.run_extra": "{w}: unknown unit in extra: '{x}'",
        "v.color": "{w}: color must look like \"#1e88e5\"", "v.p_unknown": "{w}: unknown unit '{u}'",
        "v.p_twice": "{w}: unit '{u}' is placed {n} times", "v.edge": "{w}: arrow {e} must be [from, to]",
        "v.edge_out": "{w}: arrow {e} points to a unit outside the curriculum", "v.cycle": "{w}: cycle in arrows: {c}",
        "w.catalog": "catalog.yml '{id}'", "w.run": "courses.yml course '{id}'",
    },
}

# strings used by the JavaScript in the browser (injected as window.KITTIE_I18N)
JS = {
    "bg": {
        "done_n": "Готови: {n} от {t} достъпни единици ({p}%)", "none_unlocked": "Все още няма отключени единици.",
        "step_in": "Стъпка {s}/{t} в", "prev": "← Предишна стъпка: ", "next": "Следваща стъпка: ",
        "end": "Край на програмата 🎉", "or": "или",
        "map.zoomin": "Увеличи", "map.zoomout": "Намали", "map.fit": "Цялата карта", "map.full": "Цял екран (за проектор)",
        "map.curricula": "Учебни програми", "map.showall": "Покажи всички",
        "map.hint": "светещ възел = следваща стъпка · пунктир = допълнително · точки = добавена връзка",
        "map.steps": "{n} стъпки", "map.done": "готови {n}", "map.goto": "към програмата →",
        "map.step": "стъпка {n}", "map.optional": "допълнително", "map.locked": "🔒 Все още не е отключена",
        "map.external": "↗ външна връзка", "map.border": "рамка = ниво",
        "pres.title": "Режим презентация (Shift+P или T)", "pres.counter": "← → смяна на слайда · F цял екран · Esc изход",
        "side.title": "Скрий / покажи страничните панели (H)",
        "pdf.loading": "Зареждане…", "pdf.error": "Прегледът не може да се зареди — използвайте бутона „Изтегли“.",
        "pdf.page": "Страница {n} от {t}", "pdf.pages": "{t} стр.", "pdf.zoomout": "Намали", "pdf.fit": "По ширина",
        "pdf.zoomin": "Увеличи", "pdf.full": "⛶ Цял екран",
        "flash.error": "Flash анимацията не може да се зареди — изтеглете файла с бутона по-горе.",
        "zoom.close": "Кликнете или натиснете Esc, за да затворите",
    },
    "en": {
        "done_n": "Done: {n} of {t} available units ({p}%)", "none_unlocked": "No units unlocked yet.",
        "step_in": "Step {s}/{t} in", "prev": "← Previous step: ", "next": "Next step: ",
        "end": "End of the curriculum 🎉", "or": "or",
        "map.zoomin": "Zoom in", "map.zoomout": "Zoom out", "map.fit": "Whole map", "map.full": "Full screen (projector)",
        "map.curricula": "Curricula", "map.showall": "Show all",
        "map.hint": "glowing node = next step · dashed = optional · dotted = added link",
        "map.steps": "{n} steps", "map.done": "{n} done", "map.goto": "open curriculum →",
        "map.step": "step {n}", "map.optional": "optional", "map.locked": "🔒 Not unlocked yet",
        "map.external": "↗ external link", "map.border": "border = level",
        "pres.title": "Presentation mode (Shift+P or T)", "pres.counter": "← → change slide · F full screen · Esc exit",
        "side.title": "Hide / show side panels (H)",
        "pdf.loading": "Loading…", "pdf.error": "The preview cannot be loaded — use the “Download” button.",
        "pdf.page": "Page {n} of {t}", "pdf.pages": "{t} pages", "pdf.zoomout": "Zoom out", "pdf.fit": "Fit width",
        "pdf.zoomin": "Zoom in", "pdf.full": "⛶ Full screen",
        "flash.error": "The Flash animation cannot be loaded — download the file with the button above.",
        "zoom.close": "Click or press Esc to close",
    },
}


def lang_of(root: Path) -> str:
    """Language of a course: theme.language in mkdocs.yml (default bg)."""
    try:
        txt = (Path(root) / "mkdocs.yml").read_text(encoding="utf-8")
        m = re.search(r"^theme:\s*\n(?:[ \t]+.*\n)*?[ \t]+language:\s*([a-z]{2})", txt, re.M)
        if m and m.group(1) in LANGS:
            return m.group(1)
    except OSError:
        pass
    return "bg"


def t(lang: str, key: str, **kw) -> str:
    s = S.get(lang, S["bg"]).get(key) or S["bg"].get(key, key)
    return s.format(**kw) if kw else s


# ---------------------------------------------------------------------------
# Instructor tools (main.sh, dashboard, map editor, converters): written in
# Bulgarian; for English courses the phrases below are replaced (longest first).
TOOL_EN = {
    # main.sh / checks
    "Липсват зависимости. Стартирайте ./main.sh (създава .venv автоматично).": "Missing dependencies. Run ./main.sh (it creates .venv automatically).",
    "Папката още не е git хранилище": "The folder is not a git repository yet",
    "виж KITTIE.md": "see KITTIE.md",
    "виж ": "see ",
    "стъпка 6 (първо публикуване)": "step 6 (first publish)",
    "стъпки 4–7 (външен вид, преглед, публикуване, GitHub Pages)": "steps 4–7 (appearance, preview, publish, GitHub Pages)",
    "Следващи стъпки": "Next steps",
    "Няма връзка с GitHub — работите офлайн (публикуването ще изчака).": "No connection to GitHub — working offline (publishing will wait).",
    "Неуспешно изтегляне от GitHub": "Pull from GitHub failed",
    "изтеглени": "pulled", "нови промени от GitHub": "new changes from GitHub",
    "в синхрон с GitHub": "in sync with GitHub", "локални промени": "local changes", "файла": "files",
    "няма локални промени": "no local changes", "клон": "branch",
    "стар формат .ppt — отворете и запишете като .pptx": "old .ppt format — open and save as .pptx",
    "вече има .md — оригиналът може да се изтрие": "already has a .md — the original can be deleted",
    "няма нови презентации": "no new presentations",
    "добавен запис": "added entry", "проверете заглавието и нивото": "check the title and level",
    "без запис в catalog.yml": "no catalog.yml entry",
    "единици, всички файлове са описани": "units, all files are described",
    "общ размер на материалите": "total size of materials",
    "GitHub отказва файлове над 100 MB; намалете го или го сложете в Drive": "GitHub refuses files over 100 MB; reduce it or put it in Drive",
    "голям файл (бавно хранилище); помислете за компресиране": "large file (slow repository); consider compressing it",
    "невалидна тетрадка": "invalid notebook",
    "няма запазени резултати — изпълнете и запазете": "no saved outputs — run and save it",
    "или я пуснете с бутона „Изпълни тетрадките“ в GitHub": "or use the “Run notebooks” button in GitHub",
    "всички тетрадки имат запазени резултати": "all notebooks have saved outputs",
    "сглобяването е неуспешно": "the build failed",
    "сайтът се сглобява без грешки (строг режим)": "the site builds without errors (strict mode)",
    "няма какво да се публикува": "nothing to publish", "Обновяване на материалите": "Update materials",
    "push неуспешен (няма интернет или права за GitHub?)": "push failed (no internet or no GitHub permission?)",
    "commit неуспешен": "commit failed",
    "Промените са запазени локално — опитайте отново по-късно.": "Changes are saved locally — try again later.",
    "публикувано — проследете": "published — follow", "сайтът се обновява след ~2 минути": "the site updates in ~2 minutes",
    "хранилището трябва да е във вида акаунт/име": "the repository must look like account/name",
    "обновени": "updated", "хранилище": "repository", "сайт": "site",
    "цветът трябва да е във вида": "the colour must look like", "цвят на менюто": "menu colour", "акцент": "accent",
    "логото трябва да е png, svg, jpg, webp или ico": "the logo must be png, svg, jpg, webp or ico",
    "и икона в браузъра": "and browser icon", "лого": "logo",
    "Прегледът се обновява сам; ако не — рестартирайте ./preview.sh.": "The preview refreshes itself; if not, restart ./preview.sh.",
    "Заглавие на курса": "Course title",
    "ORCID (по желание — Enter за пропускане): ": "ORCID (optional — press Enter to skip): ",
    "ORCID трябва да е във вида 0000-0002-1825-0097 (или оставете празно)": "ORCID must look like 0000-0002-1825-0097 (or leave it empty)", "Автор (напр. А. Марчев)": "Author (e.g. A. Marchev)",
    "GitHub хранилище (акаунт/име, напр. marchev-lectures/risk)": "GitHub repository (account/name, e.g. marchev-lectures/risk)",
    "Има грешки — нищо не е публикувано. Поправете ги и опитайте отново.": "There are errors — nothing was published. Fix them and try again.",
    "Има грешки — нищо не е публикувано.": "There are errors — nothing was published.",
    "Ще бъдат публикувани": "Will be published", "и още": "and", "Публикуване? [д/Н]": "Publish? [y/N]",
    "Отказано.": "Cancelled.", "Кратко описание на промените": "Short description of the changes",
    "Друга операция още работи — изчакайте.": "Another operation is still running — please wait.",
    "Няма свободен порт за контролния панел.": "No free port for the dashboard.",
    "← Контролен панел": "← Dashboard", "Контролен панел": "Dashboard", "Ръководство за преподаватели": "Instructor guide", "Ръководство": "Guide",
    "Не се публикува в сайта — само за вас.": "Not published on the site — for you only.", "Довиждане!": "Goodbye!",
    "за изход — спира и прегледа, и редактора": "to exit — also stops the preview and the editor",
    "съдържанието не е примерно — стартовите файлове не са заменени": "the content is not the example — starter files were not replaced",
    "примерен курс": "starter course", "език": "language", "езикът трябва да е bg или en": "the language must be bg or en",
    "виж README.md на Kittie": "see the Kittie README.md", "README.md на Kittie": "the Kittie README.md",
    # step names
    "каталог": "catalog", "размер": "size", "тетрадки": "notebooks", "публикуване": "publish",
    "външен вид": "appearance",
    # dashboard
    "работи…": "working…", "Работа": "Work", "Преглед на сайта": "Site preview", "спрян": "stopped",
    "Старт": "Start", "Стоп": "Stop", "отвори": "open", "Редактор на картата": "Map editor",
    "Добавяйте файлове в": "Add files to", "и записи в": "and entries to", "прегледът се обновява сам.": "the preview refreshes itself.",
    "Състояние": "Status", "Външен вид": "Appearance", "Цвят на менюто": "Menu colour", "Акцент": "Accent",
    "Лого (png, svg, jpg)": "Logo (png, svg, jpg)", "Приложи": "Apply",
    "Страницата „За автора“ е във файла": "The “About the author” page is the file",
    "снимка": "photo", "данни за ISBN/DOI и цитиране — в": "ISSN/DOI and citation data — in",
    "Проверка и обработка": "Check and process", "Провери всичко": "Check everything",
    "PPTX → страници": "PPTX → pages", "Нови файлове → каталог": "New files → catalog",
    "Големи файлове": "Large files", "Тетрадки": "Notebooks", "Сглоби сайта": "Build the site",
    "Изтегли от GitHub": "Pull from GitHub", "Натиснете „Провери всичко“.": "Press “Check everything”.",
    "Публикуване": "Publish", "Кратко описание на промените, напр. „Нов урок за CNN“": "Short description, e.g. “New lesson on CNN”",
    "Провери и публикувай": "Check and publish",
    "Изпълнява всички проверки; ако няма грешки — commit + push в GitHub.": "Runs all checks; if there are no errors — commit + push to GitHub.",
    "Сайтът се обновява след ~2 минути.": "The site updates in ~2 minutes.",
    "Няма връзка с контролния панел (спрян ли е ./main.sh?)": "No connection to the dashboard (is ./main.sh stopped?)",
    "текущо лого": "current logo", "без собствено лого": "no custom logo", "Клон": "Branch",
    "непубликувани commit-а": "unpublished commits", "нови в GitHub": "new on GitHub",
    "Не е git хранилище": "Not a git repository", "Нови презентации": "New presentations",
    "ще станат страници": "will become pages", "Файлове без запис в каталога": "Files without a catalog entry",
    "ще получат чернови записи": "will get draft entries", "Променени файлове": "Changed files",
    "Няма чакащи нови файлове.": "No new files waiting.", "Последно изпълнение": "Last run",
    "работи": "running",
    # map editor
    "Редактор на картата и учебните програми": "Map and curriculum editor", "Редактор на картата": "Map editor",
    "Запази": "Save", "Програма за редактиране": "Curriculum to edit", "Нова програма": "New curriculum",
    "Идентификатор (латиница, напр.": "Identifier (latin letters, e.g.", "Създай": "Create",
    "Описание (показва се под картата)": "Description (shown under the map)", "Цвят на пътя": "Path colour",
    "Модули и стъпки": "Modules and steps",
    "Редът на стъпките е редът на пътя (и на отключване). „Алтернатива“ превръща стъпката в избор.": "The order of steps is the order of the path (and of unlocking). “Alternative” turns a step into a choice.",
    "Нов модул": "New module", "Добави единица към програмата": "Add a unit to the curriculum",
    "Търси в каталога…": "Search the catalog…", "като стъпка": "as a step", "като допълнителна": "as optional",
    "Скрити стрелки на програмата": "Hidden arrows of the curriculum", "Грешки": "Errors",
    "Кликнете единица-начало, после единица-край": "Click the start unit, then the end unit",
    "Откроявай избраната програма": "Highlight the selected curriculum",
    "Нарежда всички единици по сходство (тема, вид, ниво, връзки)": "Arranges all units by similarity (topic, type, level, links)",
    "Подреди по сходство": "Arrange by similarity", "Цялата карта": "Whole map",
    "Влачете единиците · десен клик върху стрелка = изтриване · колелце = мащаб": "Drag units · right-click an arrow = delete · wheel = zoom",
    "незапазени промени": "unsaved changes", "заредено": "loaded", "Не е запазено — вижте грешките": "Not saved — see the errors",
    "Запазено": "Saved", "няма промени": "no changes",
    "Изберете единицата, към която сочи стрелката": "Choose the unit the arrow points to",
    "Стрелката е от друга програма — изберете": "The arrow belongs to another curriculum — select",
    "за да я промените": "to change it",
    "И двете единици трябва да са в избраната програма": "Both units must be in the selected curriculum",
    "нов файл": "new file", "създава се при запис": "created on save", "файл": "file",
    "Махни алтернативата": "Remove the alternative", "алтернатива (по избор)…": "alternative (choice)…",
    "Нагоре": "Up", "Надолу": "Down", "Направи допълнителна": "Make optional", "Махни от програмата": "Remove from curriculum",
    "Направи стъпка": "Make it a step", "Модулът нагоре": "Module up", "Модулът надолу": "Module down",
    "Изтрий модула": "Delete module", "Няма модули — добавете първия.": "No modules — add the first one.",
    "в модул": "in module", "Покажи отново": "Show again", "Първо махнете единиците от модула": "Remove the units from the module first",
    "Изберете единица от списъка": "Choose a unit from the list",
    "Идентификаторът: малки латински букви, цифри и тирета (напр. vision)": "Identifier: lowercase latin letters, digits and dashes (e.g. vision)",
    "Вече има програма с този идентификатор": "A curriculum with this identifier already exists",
    "Въведете заглавие": "Enter a title",
    "нова програма — добавете единици и натиснете „Запази“": "new curriculum — add units and press “Save”",
    "подредено по сходство — натиснете „Запази“, за да остане": "arranged by similarity — press “Save” to keep it",
    "Режим стрелка (за избраната програма): кликнете единица-начало": "Arrow mode (selected curriculum): click the start unit",
    "Стрелка": "Arrow", "скрита": "hidden", "Заглавие": "Title", "Ниво": "Level", "Ред": "Order", "няма": "none",
    "Редакторът работи на": "The editor is running at", "отворете адреса в браузъра; Ctrl+C за изход": "open the address in a browser; Ctrl+C to exit",
    "Няма програма": "No curriculum", "Налични": "Available", "Няма свободен порт между": "No free port between",
    # converters / unlock / notebooks
    "пропускам": "skipping", "вече съществува; --force за презаписване": "already exists; --force to overwrite",
    "картинки": "images", "изтрит оригинал": "original deleted", "Няма .pptx за преобразуване.": "No .pptx to convert.",
    "поддържа се само .pptx (запишете .ppt като .pptx)": "only .pptx is supported (save .ppt as .pptx)",
    "отключени": "unlocked", "всичко е публикувано": "everything is published", "Няма курс с id": "No course with id",
    "сочи към непозната програма": "points to an unknown curriculum", "трябва да е между 0 и": "must be between 0 and",
    "Няма модул": "No module", "Модули": "Modules", "Няма единица": "No unit", "стъпки, активен": "steps, active",
    "извън реда": "out of order", "Курс": "Course",
    "Няма тетрадки за изпълнение (отбележете ги с execute: true в catalog.yml).": "No notebooks to run (mark them with execute: true in catalog.yml).",
    "пропускам (поддържа се само Python)": "skipping (only Python is supported)", "ядро": "kernel", "грешка": "error",
}
_TOOL_KEYS = sorted(TOOL_EN, key=len, reverse=True)


def tr(lang: str, text: str) -> str:
    """Translate an instructor-tool message (Bulgarian source) to the course language."""
    if lang == "bg" or not text:
        return text
    for k in _TOOL_KEYS:
        if k in text:
            text = text.replace(k, TOOL_EN[k])
    return text
