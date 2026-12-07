"""MkDocs hook: turns catalog.yml + paths/*.yml + courses.yml into the site.

* validates the course data (build fails with a clear message)
* hides unpublished units (gradual unlocking) - their files are not built
* builds the navigation
* generates curriculum pages, course-run pages, listings and the tags page
* renders curriculum maps (<!-- map ... --> placeholders)
* adds the unit info box (level, time, goals, Colab, slides, "done" checkbox)
* generates reveal.js slides for notebooks with slideshow metadata

Environment:
  SHOW_ALL=1  - publish everything (preview hidden material locally)
"""
from __future__ import annotations

import html
import json
import logging
import os
import re
import sys
from pathlib import Path
from typing import Dict, List, Optional

from mkdocs.exceptions import PluginError
from mkdocs.plugins import event_priority
from mkdocs.structure.files import File, Files
from mkdocs.utils import get_relative_url

sys.path.insert(0, str(Path(__file__).resolve().parent))
from annlib import (CourseData, CourseDataError, global_model, is_external, load_map, media_kind,  # noqa: E402
                    page_src, preview_embed, video_embed)
import pptx2md  # noqa: E402
from i18n import JS as JS_STRINGS, lang_of, t as _t  # noqa: E402

log = logging.getLogger("mkdocs.hooks.catalog")

STATE: dict = {}



def T(key: str, **kw) -> str:
    return _t(STATE.get("lang", "bg"), key, **kw)


def _show_all() -> bool:
    return os.environ.get("SHOW_ALL", "").lower() in ("1", "true", "yes")


def _type_index(t: dict) -> str:
    return f"{t['folder']}/index.md"


# ==========================================================================
# on_config: load + validate data, build nav
# ==========================================================================
def on_config(config, **kwargs):
    root = Path(config.config_file_path).resolve().parent
    STATE["lang"] = lang_of(root)
    data = CourseData(root=root, docs_dir=Path(config.docs_dir), apply_hidden=not _show_all())
    try:
        # validate on the full data (hidden units included)
        CourseData(root=root, docs_dir=Path(config.docs_dir), apply_hidden=False).check()
    except CourseDataError as e:
        raise PluginError(str(e))
    show_all = _show_all()
    published = data.published(show_all)
    lang = STATE.get("lang", "bg")
    STATE.clear()
    STATE.update(
        lang=lang,
        data=data,
        show_all=show_all,
        published=published,
        hidden_files=data.hidden_files(show_all),
        repo=_repo_slug(config),
    )
    for uid in data.auto_units:
        log.info(T("log.newpub"), data.units[uid]["file"], uid)
    if show_all:
        log.warning(T("log.showall"))
    config.extra["kittie_i18n"] = JS_STRINGS.get(STATE["lang"], JS_STRINGS["bg"])
    pub = _pub(config)
    config.extra["kittie_pub"] = {
        "line": " · ".join(x for x in [
            ", ".join(y for y in (pub.get("publisher"), pub.get("city"), pub.get("country")) if y),
            pub["year"] if pub.get("publisher") else "",
            f"ISSN {pub['issn']}" if pub.get("issn") else "",
            f"ISBN {pub['isbn']}" if pub.get("isbn") else "",
        ] if x),
        "doi": pub.get("doi") or "",
        "label": T("pub.publisher"),
    }
    config.extra["kittie_ui"] = {
        "done": T("box.done"), "done_title": T("box.done.title"), "goals": T("box.goals"),
        "related": T("box.related"), "video": T("video"), "curriculum": T("page.run.curriculum"),
    }

    nav: List[dict] = [{T("nav.home"): "index.md"}]
    cur = [{T("nav.map"): "map.md"}]
    for pid, p in data.paths.items():
        cur.append({p.get("title", pid): f"curricula/{pid}.md"})
    nav.append({T("nav.curricula"): cur})
    if data.active_runs:
        nav.append(
            {T("nav.runs"): [{r.get("title", r["id"]): f"runs/{r['id']}.md"} for r in data.active_runs]}
        )
    mats = []
    for tname, t in data.types.items():
        items: List = [_type_index(t)]
        for uid, u in data.units.items():
            src = page_src(data, u)
            if u.get("type") == tname and src and uid in published:
                items.append({u["title"]: src})
        mats.append({t.get("title", tname): items})
    nav.append({T("nav.materials"): mats})
    nav.append({T("nav.tags"): "tags.md"})
    docs = Path(config.docs_dir)
    if (docs / "help.md").is_file():
        nav.append({T("nav.help"): "help.md"})
    if (docs / "about.md").is_file():
        nav.append({T("nav.about"): "about.md"})
    config.nav = nav
    return config


def _repo_slug(config) -> Optional[str]:
    url = (config.repo_url or "").rstrip("/")
    m = re.search(r"github\.com/([^/]+/[^/]+)$", url)
    return m.group(1) if m else None


# ==========================================================================
# on_files: hide unpublished, add generated pages + slides
# ==========================================================================
def on_files(files: Files, config, **kwargs):
    data: CourseData = STATE["data"]
    hidden = STATE["hidden_files"]
    hidden_dirs = tuple(h for h in hidden if h.endswith("/"))
    for f in list(files):
        if f.src_uri in hidden or (hidden_dirs and f.src_uri.startswith(hidden_dirs)):
            files.remove(f)

    def gen(uri: str, content: str):
        existing = files.get_file_from_path(uri)
        if existing is not None:
            return  # a hand-written file wins
        files.append(File.generated(config, uri, content=content))

    gen("map.md", _page_map(data))
    for pid, p in data.paths.items():
        gen(f"curricula/{pid}.md", _page_curriculum(data, p))
    for r in data.active_runs:
        gen(f"runs/{r['id']}.md", _page_run(data, r))
    for tname, t in data.types.items():
        gen(_type_index(t), _page_type(tname, t))
    gen("tags.md", f"# {T('page.tags')}\n\n<!-- tags-index -->\n")
    for uid in STATE["published"]:
        u = data.units[uid]
        src = page_src(data, u)
        if not src or src == u.get("file"):
            continue
        if media_kind(u) == "slides":
            _gen_slides(config, files, gen, data, u, src)
        else:
            gen(src, _page_preview(u))

    # reveal.js slides for notebooks with slideshow metadata
    STATE["slides"] = {}
    for uid in STATE["published"]:
        u = data.units[uid]
        f = u.get("file") or ""
        if f.endswith(".ipynb"):
            html_ = _notebook_slides(Path(config.docs_dir) / f)
            if html_:
                uri = f[: -len(".ipynb")] + ".slides.html"
                files.append(File.generated(config, uri, content=html_))
                STATE["slides"][uid] = uri
    STATE["files"] = files
    return files


def _notebook_slides(path: Path) -> Optional[str]:
    try:
        nb = json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return None
    if not any((c.get("metadata") or {}).get("slideshow") for c in nb.get("cells", [])):
        return None
    try:
        from nbconvert import SlidesExporter

        body, _ = SlidesExporter().from_filename(str(path))
        return body
    except Exception as e:  # pragma: no cover
        log.warning("Неуспешно генериране на слайдове за %s: %s", path, e)
        return None


# ---- generated page sources ---------------------------------------------
def _page_map(data: CourseData) -> str:
    return "\n".join([
        "---", "hide: [toc]", "---", "",
        f"# {T('page.map.title')}", "",
        T("page.map.text"),
        "", "<!-- map -->", "",
    ])


def _page_curriculum(data: CourseData, p: dict) -> str:
    pid = p["id"]
    lv = data.levels.get(p.get("level"), {})
    badge = f'<span class="lvl-badge" style="--lvl:{lv.get("color", "#777")}">{lv.get("label", "")}</span>' if lv else ""
    return "\n".join([
        "---", "hide: [toc]", "---", "",
        f"# {p.get('title', pid)}", "",
        badge, "",
        (p.get("description") or "").strip(), "",
        f"<!-- map path={pid} -->", "",
        "## Стъпки", "",
        f"<!-- path-list path={pid} -->", "",
    ]).replace("## Стъпки", "## " + T("page.steps"))


def _page_run(data: CourseData, r: dict) -> str:
    p = data.paths.get(r["path"], {})
    return "\n".join([
        "---", "hide: [toc]", "---", "",
        f"# {r.get('title', r['id'])}", "",
        f"{T('page.run.curriculum')}: **{p.get('title', r['path'])}**. " + T("page.run.text"), "",
        f"<!-- map run={r['id']} -->", "",
        "## Стъпки", "",
        f"<!-- path-list run={r['id']} -->", "",
    ]).replace("## Стъпки", "## " + T("page.steps"))


def _page_preview(u: dict) -> str:
    kind = media_kind(u)
    ph = {"pdf": "pdf-embed", "drive": "pdf-embed", "video": "video-unit", "swf": "swf"}.get(kind, "external-unit")
    return "\n".join([f"# {u['title']}", "", f"<!-- {ph} id={u['id']} -->", ""])


def _gen_slides(config, files, gen, data: CourseData, u: dict, src: str):
    """A .pptx that was not converted yet: convert it in memory for the site.
    (Run scripts/pptx_to_md.py once to get an editable .md page instead.)"""
    if not u["file"].lower().endswith(".pptx"):
        log.warning("%s: поддържа се само .pptx — запишете презентацията като .pptx", u["file"])
        gen(src, f"# {u['title']}\n\n*{T('pptx.only')}*\n")
        return
    folder = src.rsplit("/", 1)[0]
    title, body, images = pptx2md.convert(str(Path(config.docs_dir) / u["file"]), u["id"])
    for name, blob in images.items():
        files.append(File.generated(config, f"{folder}/{u['id']}/{name}", content=blob))
    log.info(T("log.pptx_tmp"), u["file"], u["file"])
    gen(src, f"# {u['title']}\n\n{body}")


def _page_type(tname: str, t: dict) -> str:
    return f"# {t.get('icon', '')} {t.get('title', tname)}\n\n<!-- catalog type={tname} -->\n"


# ==========================================================================
# on_page_markdown: placeholders
# ==========================================================================
PH = re.compile(r"<!--\s*(map|path-list|catalog|curricula-cards|curricula-maps|runs-cards|tags-index|pdf-embed|external-unit|video-unit|swf|citation|authors|colophon)\b([^>]*)-->")
VIDEO_PH = re.compile(r"<!--\s*video\s+(\S+)(?:\s+(.*?))?\s*-->")
FLASH_PH = re.compile(r"<!--\s*flash\s+(\S+?\.swf)(?:\s+(\d+)x(\d+))?\s*-->")


def _args(s: str) -> Dict[str, str]:
    out = {}
    for tok in s.split():
        if "=" in tok:
            k, v = tok.split("=", 1)
            out[k] = v
        else:
            out[tok] = "1"
    return out


@event_priority(50)
def on_page_markdown(markdown: str, page, config, files, **kwargs):
    def repl(m):
        kind, args = m.group(1), _args(m.group(2))
        try:
            if kind == "map":
                return _render_map(page, args)
            if kind == "path-list":
                return _render_path_list(page, args)
            if kind == "catalog":
                return _render_catalog(page, args)
            if kind == "curricula-cards":
                return _render_curricula_cards(page)
            if kind == "curricula-maps":
                return _render_curricula_maps(page)
            if kind == "runs-cards":
                return _render_runs_cards(page)
            if kind == "tags-index":
                return _render_tags(page)
            if kind == "citation":
                return _render_citation(config)
            if kind == "authors":
                return _render_authors()
            if kind == "colophon":
                return _render_colophon(config)
            if kind == "video-unit":
                u = STATE["data"].units[args["id"]]
                return _video_html(video_embed(u["url"]), u["title"])
            if kind == "swf":
                return _render_swf(page, config, STATE["data"].units[args["id"]])
            if kind == "external-unit":
                return _render_external(page, STATE["data"].units[args["id"]])
            if kind == "pdf-embed":
                return _render_pdf(page, STATE["data"].units[args["id"]])
        except KeyError as e:
            raise PluginError(f"{page.file.src_uri}: " + T("err.unknown_id", e=e, kind=kind))
        return m.group(0)

    def vrepl(m):
        emb = video_embed(m.group(1))
        if not emb:
            raise PluginError(f"{page.file.src_uri}: " + T("err.video", u=m.group(1)))
        return _video_html(emb, m.group(2) or "")

    def frepl(m):
        rel = m.group(1)
        target = os.path.normpath(os.path.join(os.path.dirname(page.file.src_uri), rel)).replace(os.sep, "/")
        if not (Path(config.docs_dir) / target).is_file():
            raise PluginError(f"{page.file.src_uri}: " + T("err.flash", f=rel))
        fake = {"file": target, "width": int(m.group(2) or 800), "height": int(m.group(3) or 600)}
        return _render_swf(page, config, fake)

    def expand(text):
        return PH.sub(repl, FLASH_PH.sub(frepl, VIDEO_PH.sub(vrepl, text)))

    # never touch placeholders shown as examples inside fenced code blocks
    parts = re.split(r"(^[ \t]*(?:```|~~~)[^\n]*\n.*?^[ \t]*(?:```|~~~)[ \t]*$)", markdown, flags=re.M | re.S)
    return "".join(part if i % 2 else expand(part) for i, part in enumerate(parts))


# ---- helpers ---------------------------------------------------------------
def _unit_href(page, u: dict) -> Optional[str]:
    """Relative link from page to the unit (site URL), or external url."""
    src = page_src(STATE["data"], u)
    if src is None:
        return u.get("url")
    files: Files = STATE["files"]
    f = files.get_file_from_path(src)
    if f is None:
        return None
    return get_relative_url(f.url, page.url)


def _page_href(page, src_uri: str) -> Optional[str]:
    f = STATE["files"].get_file_from_path(src_uri)
    return get_relative_url(f.url, page.url) if f else None


def _lvl_badge(data: CourseData, u: dict) -> str:
    lv = data.levels.get(u.get("level"), {})
    return f'<span class="lvl-badge" style="--lvl:{lv.get("color", "#777")}">{html.escape(lv.get("label", u.get("level", "")))}</span>'


def _type_chip(data: CourseData, u: dict) -> str:
    t = data.types.get(u.get("type"), {})
    return f'<span class="type-chip">{t.get("icon", "")} {html.escape(u.get("type", ""))}</span>'


def _unit_link(page, u: dict, locked: bool) -> str:
    title = html.escape(u.get("title", u["id"]))
    if locked:
        return f'<span class="unit-locked" title="{T("locked")}">🔒 {title}</span>'
    href = _unit_href(page, u)
    if not href:
        return title
    ext = ' target="_blank" rel="noopener" class="ext"' if is_external(STATE["data"], u) else ""
    return f'<a href="{html.escape(href)}"{ext}>{title}</a>'


def _context(args):
    data: CourseData = STATE["data"]
    if "run" in args:
        run = next((r for r in data.active_runs if r["id"] == args["run"]), None)
        if run is None:
            raise KeyError(args["run"])
        p = data.paths[run["path"]]
        unlocked = data.run_unlocked(run) & STATE["published"]
        if STATE["show_all"]:
            unlocked = data.run_unlocked(run)
        return p, unlocked, f"run:{run['id']}"
    p = data.paths[args["path"]]
    return p, set(STATE["published"]), f"path:{p['id']}"


# ---- map -----------------------------------------------------------------
def _render_map(page, args) -> str:
    """The shared curriculum map. args: path=ID (focus) | run=ID | nothing (all)."""
    data: CourseData = STATE["data"]
    focus, run_title = None, None
    unlocked = set(STATE["published"])
    if "run" in args:
        p, unlocked, key = _context(args)
        focus = p["id"]
        run_title = next((r.get("title", r["id"]) for r in data.active_runs if r["id"] == args["run"]), None)
    elif "path" in args:
        if args["path"] not in data.paths:
            raise KeyError(args["path"])
        focus = args["path"]
    model = global_model(data, unlocked=unlocked, url_for=lambda u: _unit_href(page, u), focus=focus,
                         positions=load_map(data.root)["positions"], run_title=run_title)
    for pth in model["paths"]:
        pth["href"] = _page_href(page, f"curricula/{pth['id']}.md")
    model["types"] = [{"name": k, "shape": v.get("shape", "ellipse"), "icon": v.get("icon", "")}
                      for k, v in data.types.items()]
    payload = json.dumps(model, ensure_ascii=False).replace("</", "<\\/")
    return (
        f'<div class="cmap" data-focus="{focus or ""}"></div>\n'
        f'<script type="application/json" class="cmap-data">{payload}</script>\n'
    )


# ---- ordered list of a curriculum / run ---------------------------------
def _render_path_list(page, args) -> str:
    data: CourseData = STATE["data"]
    p, unlocked, key = _context(args)
    steps = CourseData.steps(p)
    all_ids = [u for u in CourseData.path_units(p) if u in unlocked]
    out = [
        f'<div class="path-progress" data-units="{",".join(all_ids)}">'
        '<div class="path-progress__bar"><span></span></div>'
        '<div class="path-progress__label"></div></div>',
        "",
        f'<ol class="path-list" data-context="{key}">',
    ]
    n = 0
    for mi, m in enumerate(p.get("modules") or []):
        out.append(f'<li class="path-module"><div class="path-module__title">{html.escape(m.get("title", ""))}</div><ol>')
        for st in [s for s in steps if s["module"] == mi]:
            n += 1
            if st["choice"]:
                inner = f" <em>{T('list.or')}</em> ".join(_step_unit(page, data, uid, unlocked) for uid in st["units"])
                out.append(f'<li class="path-step path-step--choice" value="{n}"><span class="choice-label">{T("list.choice")}</span> {inner}</li>')
            else:
                out.append(f'<li class="path-step" value="{n}">{_step_unit(page, data, st["units"][0], unlocked)}</li>')
        opt = m.get("optional") or []
        if opt:
            inner = ", ".join(_step_unit(page, data, uid, unlocked) for uid in opt)
            out.append(f'<li class="path-step path-step--optional"><span class="choice-label">{T("list.optional")}</span> {inner}</li>')
        out.append("</ol></li>")
    out.append("</ol>")
    return "\n".join(out) + "\n"


def _step_unit(page, data: CourseData, uid: str, unlocked) -> str:
    u = data.units[uid]
    locked = uid not in unlocked
    meta = ""
    if not locked:
        meta = " " + _lvl_badge(data, u)
        if u.get("time"):
            meta += ' <span class="unit-time">⏱ ' + html.escape(str(u["time"])) + "</span>"
    return f'<span class="unit-ref" data-unit="{uid}">{_unit_link(page, u, locked)}{meta}<span class="done-mark" aria-hidden="true">✓</span></span>'


# ---- listing table ----------------------------------------------------------
def _render_catalog(page, args) -> str:
    data: CourseData = STATE["data"]
    pub = STATE["published"]
    rows = [
        u for uid, u in data.units.items()
        if uid in pub
        and ("type" not in args or u.get("type") == args["type"])
        and ("level" not in args or u.get("level") == args["level"])
        and ("topic" not in args or args["topic"] in (u.get("topics") or []))
    ]
    if not rows:
        return f"*{T('page.empty')}*\n"
    out = ['<div class="unit-cards">']
    for u in rows:
        links = "".join(
            f' <a class="unit-card__link" href="{html.escape(l["url"])}" target="_blank" rel="noopener">{html.escape(l["title"])}</a>'
            for l in (u.get("links") or [])
        )
        topics = " ".join(f'<span class="topic">#{html.escape(t)}</span>' for t in (u.get("topics") or []))
        time_ = f'<span class="unit-time">⏱ {html.escape(str(u["time"]))}</span>' if u.get("time") else ""
        if u.get("date"):
            time_ += f' <span class="unit-time">📅 {html.escape(str(u["date"]))}</span>'
        out.append(
            f'<div class="unit-card" data-unit="{u["id"]}">'
            f'<div class="unit-card__head">{_type_chip(data, u)} {_lvl_badge(data, u)} {time_}<span class="done-mark" aria-hidden="true">✓</span></div>'
            f'<div class="unit-card__title">{_unit_link(page, u, False)}</div>'
            f'<div class="unit-card__summary">{html.escape(u.get("summary", ""))}</div>'
            f'<div class="unit-card__foot">{topics}{links}</div>'
            "</div>"
        )
    out.append("</div>")
    return "\n".join(out) + "\n"


# ---- home page cards -------------------------------------------------------
def _render_curricula_cards(page) -> str:
    data: CourseData = STATE["data"]
    out = ['<div class="curr-cards">']
    for pid, p in data.paths.items():
        href = _page_href(page, f"curricula/{pid}.md")
        steps = len(CourseData.steps(p))
        lv = data.levels.get(p.get("level"), {})
        badge = f'<span class="lvl-badge" style="--lvl:{lv.get("color", "#777")}">{html.escape(lv.get("label", ""))}</span>' if lv else ""
        out.append(
            f'<a class="curr-card" href="{href}">'
            f'<div class="curr-card__title">{html.escape(p.get("title", pid))}</div>'
            f'<div class="curr-card__meta">{badge} <span>{T("card.modules", m=len(p.get("modules") or []), s=steps)}</span></div>'
            f'<div class="curr-card__desc">{html.escape((p.get("description") or "").strip())}</div>'
            "</a>"
        )
        out.append("")
    out.append("</div>")
    return "\n".join(out) + "\n"


def _render_curricula_maps(page) -> str:
    return _render_map(page, {})


def _render_runs_cards(page) -> str:
    data: CourseData = STATE["data"]
    if not data.active_runs:
        return ""
    out = ["## " + T("page.runs.current"), "", '<div class="curr-cards">']
    for r in data.active_runs:
        p = data.paths.get(r["path"], {})
        total = len(CourseData.steps(p))
        href = _page_href(page, f"runs/{r['id']}.md")
        out.append(
            f'<a class="curr-card curr-card--run" href="{href}">'
            f'<div class="curr-card__title">{html.escape(r.get("title", r["id"]))}</div>'
            f'<div class="curr-card__meta"><span>{html.escape(p.get("title", ""))}</span></div>'
            f'<div class="curr-card__desc">{T("card.unlocked", n=min(int(r.get("unlocked", 0)), total), t=total)}</div>'
            "</a>"
        )
    out.append("</div>")
    return "\n".join(out) + "\n"


# ---- tags -----------------------------------------------------------------
def _render_tags(page) -> str:
    data: CourseData = STATE["data"]
    pub = STATE["published"]
    units = [u for uid, u in data.units.items() if uid in pub]
    out = []

    def section(title, groups):
        out.append(f"## {title}\n")
        for name, items in groups:
            if not items:
                continue
            out.append(f"### {name}\n")
            for u in items:
                out.append(f"- {_unit_link(page, u, False)} {_lvl_badge(data, u)}")
            out.append("")

    section(T("tags.level"), [(lv.get("label", k), [u for u in units if u.get("level") == k]) for k, lv in data.levels.items()])
    section(T("tags.type"), [(t.get("title", k), [u for u in units if u.get("type") == k]) for k, t in data.types.items()])
    topics = sorted({t for u in units for t in (u.get("topics") or [])}, key=str.lower)
    section(T("tags.topic"), [(t, [u for u in units if t in (u.get("topics") or [])]) for t in topics])
    return "\n".join(out) + "\n"


def _authors() -> list:
    f = STATE["data"].root / "authors.yml"
    if not f.is_file():
        return []
    import yaml
    return (yaml.safe_load(f.read_text(encoding="utf-8")) or {}).get("authors") or []


def _author_names(config) -> str:
    names = [a.get("citation_name") or a.get("name", "") for a in _authors()]
    return ", ".join(n for n in names if n) or (config.site_author or "")


def _pub(config) -> dict:
    pub = dict((config.extra or {}).get("publication") or {})
    if str(pub.get("year") or "").lower() in ("", "auto"):
        import datetime
        pub["year"] = str(datetime.date.today().year)
    return pub


def _render_authors() -> str:
    """Author cards from authors.yml (several authors supported)."""
    out = []
    for a in _authors():
        photo = a.get("photo") or "assets/img/author.svg"
        links = " · ".join(f"[{html.escape(l.get('label', ''))}]({l.get('url', '')})" for l in (a.get("links") or []))
        if a.get("orcid"):
            links = (links + " · " if links else "") + f"[ORCID](https://orcid.org/{a['orcid']})"
        out += [
            '<div class="author-card" markdown>', "",
            f'![{html.escape(a.get("name", ""))}]({photo}){{ .author-photo }}', "",
            '<div markdown>', "",
            f'### {a.get("name", "")}', "",
        ]
        for line in (a.get("position"), a.get("affiliation")):
            if line:
                out += [f"**{line}**", ""]
        if a.get("bio"):
            out += [str(a["bio"]).strip(), ""]
        if a.get("interests"):
            out += [f"*{str(a['interests']).strip()}*", ""]
        if links:
            out += [links, ""]
        out += ["</div>", "</div>", ""]
    return "\n".join(out) + "\n"


def _render_colophon(config) -> str:
    """Publication details (publisher, place, year, ISSN, DOI, ...)."""
    pub = _pub(config)
    rows = [(T("pub.authors"), _author_names(config))]
    place = ", ".join(x for x in (pub.get("publisher"), pub.get("city"), pub.get("country")) if x)
    if place:
        rows.append((T("pub.publisher"), place))
    rows.append((T("pub.year"), pub["year"]))
    if pub.get("edition"):
        rows.append((T("pub.edition"), pub["edition"]))
    for k in ("isbn", "issn"):
        if pub.get(k):
            rows.append((k.upper(), pub[k]))
    if pub.get("doi"):
        rows.append(("DOI", f"[{pub['doi']}](https://doi.org/{pub['doi']})"))
    if config.site_url:
        rows.append((T("pub.url"), f"<{config.site_url}>"))
    if pub.get("license"):
        rows.append((T("pub.license"), pub["license"]))
    import re as _re

    def cell(v):  # small markdown subset -> HTML ([text](url), <url>)
        v = html.escape(str(v), quote=False)
        v = _re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r'<a href="\2">\1</a>', v)
        return _re.sub(r"&lt;(https?://[^&]+)&gt;", r'<a href="\1">\1</a>', v)
    body = "".join(f"<tr><th>{html.escape(k)}</th><td>{cell(v)}</td></tr>" for k, v in rows)
    return f'<table class="colophon"><tbody>{body}</tbody></table>\n'



def _render_citation(config) -> str:
    """'How to cite' box: authors, title, publisher, place, year, ISSN/DOI, URL."""
    pub = _pub(config)
    parts = [f"{_author_names(config)} ({pub['year']}). *{config.site_name}*."]
    if pub.get("edition"):
        parts.append(f"{pub['edition'].rstrip('.')}.")
    place = ", ".join(x for x in (pub.get("city"), pub.get("country")) if x)
    if pub.get("publisher"):
        parts.append(f"{place + ': ' if place else ''}{pub['publisher'].rstrip('.')}.")
    ids = [f"{k.upper()} {pub[k]}" for k in ("isbn", "issn") if pub.get(k)]
    if pub.get("doi"):
        ids.append(f"DOI [{pub['doi']}](https://doi.org/{pub['doi']})")
    if ids:
        parts.append(", ".join(ids) + ".")
    if config.site_url:
        parts.append(f"<{config.site_url}>")
    return f'!!! quote "{T("cite.title")}"\n    ' + " ".join(parts) + "\n"


def _video_html(embed: str, caption: str = "") -> str:
    cap = f'<figcaption>{html.escape(caption)}</figcaption>' if caption else ""
    return (
        f'<figure class="video-embed"><div class="video-embed__frame">'
        f'<iframe src="{html.escape(embed)}" title="{html.escape(caption or T("video"))}" loading="lazy" '
        'allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; fullscreen" '
        'referrerpolicy="strict-origin-when-cross-origin" allowfullscreen></iframe></div>'
        f"{cap}</figure>\n"
    )


RUFFLE_DEFAULT = "https://cdn.jsdelivr.net/npm/@ruffle-rs/ruffle@0.8.0/ruffle.js"


def _render_swf(page, config, u: dict) -> str:
    src = _page_rel_static(page, u["file"])
    ruffle = (config.extra or {}).get("ruffle_url") or RUFFLE_DEFAULT
    w, h = u.get("width", 800), u.get("height", 600)
    return (
        f'<div class="swf-player" data-src="{html.escape(src)}" data-ruffle="{html.escape(ruffle)}" '
        f'style="aspect-ratio:{int(w)}/{int(h)}">'
        '<div class="swf-player__placeholder">' + T("flash.loading") + '</div></div>\n'
        '<p class="pdf-note">' + T("flash.note") + '</p>\n'
    )


def _render_external(page, u: dict) -> str:
    url = html.escape(u["url"])
    out = []
    out.append(f'<p><a class="md-button md-button--primary ext-open" href="{url}" target="_blank" '
               f'rel="noopener">{T("ext.open")}</a></p>')
    if u.get("embed"):
        out.append(f'<iframe class="lesson-frame" src="{url}" title="{html.escape(u["title"])}" loading="lazy"></iframe>')
    else:
        out.append(f'<p class="pdf-note">{T("ext.note")}</p>')
    return "\n".join(out) + "\n"


def _render_pdf(page, u: dict) -> str:
    kind, target = preview_embed(u)
    if kind == "local":
        src = _page_rel_static(page, target)
        return (
            f'<div class="pdf-viewer" data-src="{html.escape(src)}">'
            f'<a href="{html.escape(src)}">{html.escape(u["title"])} (PDF)</a></div>\n'
        )
    src = target
    return (
        f'<iframe class="pdf-frame" src="{html.escape(src)}" title="{html.escape(u["title"])}" '
        'loading="lazy" allow="autoplay"></iframe>\n\n'
        '<p class="pdf-note">' + T("pdf.note") + '</p>\n'
    )


# ==========================================================================
# on_page_context: unit box data + edit links for generated pages
# ==========================================================================
def on_page_context(context, page, config, nav, **kwargs):
    data: CourseData = STATE["data"]
    src = page.file.src_uri
    repo = STATE.get("repo")
    edit_base = f"https://github.com/{repo}/edit/main/" if repo else None
    if page.file.generated_by:
        if src.startswith("curricula/") and edit_base:
            pid = src[len("curricula/"):-3]
            pf = data.path_files.get(pid)
            page.edit_url = f"{edit_base}paths/{pf.name}" if pf else None
        elif src.startswith("runs/") and edit_base:
            page.edit_url = f"{edit_base}courses.yml"
        elif edit_base and src.endswith("index.md"):
            page.edit_url = f"{edit_base}catalog.yml"
        else:
            page.edit_url = None

    unit = next((u for u in data.units.values() if page_src(data, u) == src), None)
    if unit is None:
        return context
    t = data.types.get(unit.get("type"), {})
    lv = data.levels.get(unit.get("level"), {})
    box = {
        "id": unit["id"],
        "type": unit.get("type"),
        "type_icon": t.get("icon", ""),
        "level": lv.get("label", unit.get("level")),
        "color": lv.get("color", "#777"),
        "time": unit.get("time"),
        "date": str(unit.get("date") or ""),
        "summary": unit.get("summary"),
        "goals": unit.get("goals") or [],
        "links": unit.get("links") or [],
        "topics": unit.get("topics") or [],
        "buttons": [],
    }
    if src.endswith(".ipynb"):
        if repo:
            box["buttons"].append({
                "title": T("btn.colab"), "icon": "colab",
                "url": f"https://colab.research.google.com/github/{repo}/blob/main/docs/{src}",
            })
        box["buttons"].append({"title": T("btn.nb"), "icon": "download",
                               "url": os.path.basename(src), "download": True})
        if unit["id"] in STATE.get("slides", {}):
            box["buttons"].append({"title": T("btn.slides"), "icon": "slides",
                                   "url": _page_rel_static(page, STATE["slides"][unit["id"]])})
    kind = media_kind(unit)
    box["videos"] = [e for e in (video_embed(v) for v in (unit.get("videos") or [])) if e]
    pv = preview_embed(unit)
    if unit.get("source"):
        box["buttons"].append({"title": T("btn.original"), "icon": "download",
                               "url": _page_rel_static(page, unit["source"]), "download": True})
    if kind in ("swf", "slides"):
        box["buttons"].append({"title": T("btn.original"), "icon": "download",
                               "url": _page_rel_static(page, unit["file"]), "download": True})
    elif kind == "video":
        box["buttons"].append({"title": T("btn.newwin"), "icon": "open", "url": unit["url"]})
    if pv and pv[0] == "local":
        rel = _page_rel_static(page, pv[1])
        box["buttons"].append({"title": T("btn.download"), "icon": "download", "url": rel, "download": True})
    elif pv and unit.get("url"):
        box["buttons"].append({"title": T("btn.newwin"), "icon": "open", "url": unit["url"]})
    for a in unit.get("assets") or []:
        if a.endswith(".html"):
            box["buttons"].append({"title": T("btn.fullscreen"), "icon": "fullscreen",
                                   "url": _page_rel_static(page, a)})
    box["related"] = []
    for rid in data.related(unit["id"]):
        if rid not in STATE["published"]:
            continue
        r = data.units[rid]
        rt = data.types.get(r.get("type"), {})
        box["related"].append({"title": r["title"], "icon": rt.get("icon", ""),
                               "url": _unit_href(page, r), "external": is_external(data, r)})
    box["contexts"] = _unit_contexts(page, unit["id"])
    box["contexts_json"] = json.dumps(box["contexts"], ensure_ascii=False).replace("</", "<\\/")
    page.meta["unit"] = box
    return context


def _page_rel_static(page, src: str) -> str:
    f = STATE["files"].get_file_from_path(src)
    return get_relative_url(f.url, page.url) if f else src


def _unit_contexts(page, uid: str) -> dict:
    """prev/next of this unit in every curriculum / active run containing it."""
    data: CourseData = STATE["data"]
    out = {}
    ctxs = [("path:" + pid, p, set(STATE["published"]), p.get("title", pid), f"curricula/{pid}.md")
            for pid, p in data.paths.items()]
    for r in data.active_runs:
        p = data.paths[r["path"]]
        unl = data.run_unlocked(r) if STATE["show_all"] else data.run_unlocked(r) & STATE["published"]
        ctxs.append(("run:" + r["id"], p, unl, r.get("title", r["id"]), f"runs/{r['id']}.md"))
    for key, p, unlocked, title, ctx_page in ctxs:
        steps = CourseData.steps(p)
        idx = next((i for i, s in enumerate(steps) if uid in s["units"]), None)
        if idx is None:
            continue

        def refs(st):
            if st is None:
                return []
            res = []
            for x in st["units"]:
                u = data.units[x]
                locked = x not in unlocked
                res.append({"title": u["title"], "locked": locked,
                            "url": None if locked else _unit_href(page, u),
                            "external": is_external(data, u)})
            return res

        out[key] = {
            "title": title,
            "url": _page_href(page, ctx_page),
            "step": idx + 1,
            "steps": len(steps),
            "prev": refs(steps[idx - 1] if idx > 0 else None),
            "next": refs(steps[idx + 1] if idx + 1 < len(steps) else None),
        }
    return out
