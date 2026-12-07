#!/usr/bin/env python3
"""Kittie — главен скрипт: проверява всичко, обработва новите файлове и публикува.

    ./main.sh                 # контролен панел в браузъра (по подразбиране)
    ./main.sh check           # всички проверки и преобразувания, без публикуване
    ./main.sh publish         # проверки + commit + push (пита за потвърждение)
    ./main.sh publish -m "Нов урок за CNN" --yes
    ./main.sh init           # настройка на нов курс (заглавие, автор, GitHub хранилище)
    ./main.sh brand --color "#00695c" --logo лого.png   # цвят на менюто и лого

Стъпки (в този ред):
  1. git      — изтегля промените от GitHub (бутона „Отключи материал“, редакции в сайта)
  2. pptx     — преобразува новите .pptx в редактируеми .md и изтрива оригиналите
  3. каталог  — открива нови файлове без запис в catalog.yml и добавя чернови записи
  4. размер   — предупреждава за големи файлове (GitHub отказва файлове над 100 MB)
  5. тетрадки — предупреждава за тетрадки без запазени резултати
  6. сайт     — пълно сглобяване в строг режим (същото като в GitHub)
  7. публикуване — commit + push; сайтът се обновява след ~2 минути
"""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
from pathlib import Path
from typing import Dict, List

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
PY = sys.executable
WARN_MB, LIMIT_MB = 20, 95
SKIP_DIRS = {".git", ".venv", "site", ".cache", "__pycache__", "node_modules"}

try:
    import yaml  # noqa: F401
except ImportError as _e:  # pragma: no cover
    venv_py = ROOT / ".venv" / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
    if venv_py.exists() and Path(sys.executable).resolve() != venv_py.resolve():
        os.execv(str(venv_py), [str(venv_py), str(Path(__file__).resolve())] + sys.argv[1:])
    sys.exit("Липсват зависимости. Стартирайте ./main.sh (създава .venv автоматично).")
sys.path.insert(0, str(ROOT / "hooks"))
from annlib import CourseData  # noqa: E402
from i18n import lang_of as _lang_of, tr as _tr  # noqa: E402
_LANG = _lang_of(ROOT)
_print = print


def print(*args, **kw):  # noqa: A001 — messages follow the course language
    _print(*[_tr(_LANG, str(a)) for a in args], **kw)


# ---------------------------------------------------------------------------


def run(cmd: List[str], **kw) -> subprocess.CompletedProcess:
    env = dict(os.environ, JUPYTER_PLATFORM_DIRS="1")
    return subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, env=env, **kw)


def result(step: str, status: str, lines: List[str]) -> dict:
    return {"step": step, "status": status, "lines": lines}


# ---------------------------------------------------------------- 1. git
def git_state() -> dict:
    if not (ROOT / ".git").exists():
        return {"repo": False}
    branch = run(["git", "rev-parse", "--abbrev-ref", "HEAD"]).stdout.strip()
    changes = [ln for ln in run(["git", "status", "--porcelain"]).stdout.splitlines() if ln.strip()]
    ahead = behind = 0
    up = run(["git", "rev-list", "--left-right", "--count", "HEAD...@{upstream}"])
    if up.returncode == 0 and up.stdout.strip():
        ahead, behind = (int(x) for x in up.stdout.split())
    remote = run(["git", "remote", "get-url", "origin"]).stdout.strip()
    return {"repo": True, "branch": branch, "changes": changes, "ahead": ahead, "behind": behind, "remote": remote}


def step_git(pull: bool = True) -> dict:
    st = git_state()
    if not st.get("repo"):
        return result("git", "warn", ["Папката още не е git хранилище — виж README.md на Kittie, стъпка 6 (първо публикуване)."])
    lines = [f"клон: {st['branch']}"]
    if pull:
        f = run(["git", "fetch", "--quiet"])
        if f.returncode != 0:
            return result("git", "warn", lines + ["Няма връзка с GitHub — работите офлайн (публикуването ще изчака)."])
        st = git_state()
        if st["behind"]:
            p = run(["git", "pull", "--rebase", "--autostash"])
            if p.returncode != 0:
                return result("git", "error", lines + ["Неуспешно изтегляне от GitHub:", p.stderr.strip()[-800:]])
            lines.append(f"изтеглени {st['behind']} нови промени от GitHub")
        else:
            lines.append("в синхрон с GitHub")
    st = git_state()
    lines.append(f"локални промени: {len(st['changes'])} файла" if st["changes"] else "няма локални промени")
    return result("git", "ok", lines)


# --------------------------------------------------------------- 2. pptx
def step_pptx() -> dict:
    new = sorted(p for p in DOCS.rglob("*.pptx") if not p.with_suffix(".md").exists())
    old = sorted(DOCS.rglob("*.ppt"))
    lines = []
    status = "ok"
    if new:
        r = run([PY, "scripts/pptx_to_md.py", "--all"])
        lines += [ln for ln in r.stdout.splitlines() if ln.strip()]
        if r.returncode != 0:
            status = "error"
            lines.append(r.stderr.strip()[-800:])
    for p in old:
        status = "warn" if status == "ok" else status
        lines.append(f"{p.relative_to(ROOT)}: стар формат .ppt — отворете и запишете като .pptx")
    leftovers = [p for p in DOCS.rglob("*.pptx") if p.with_suffix(".md").exists()]
    for p in leftovers:
        lines.append(f"{p.relative_to(ROOT)}: вече има .md — оригиналът може да се изтрие")
    return result("pptx", status, lines or ["няма нови презентации"])


# ------------------------------------------------------------ 3. catalog
CONTENT_EXT = (".md", ".ipynb", ".pdf", ".swf", ".pptx")


def _title_from(path: Path) -> str:
    try:
        if path.suffix == ".md":
            for ln in path.read_text(encoding="utf-8").splitlines():
                if ln.startswith("# "):
                    return ln[2:].strip()
        if path.suffix == ".ipynb":
            nb = json.loads(path.read_text(encoding="utf-8"))
            for c in nb.get("cells", []):
                if c.get("cell_type") == "markdown":
                    for ln in "".join(c.get("source", "")).splitlines():
                        if ln.startswith("# "):
                            return ln[2:].strip()
    except Exception:
        pass
    return re.sub(r"[_-]+", " ", path.stem).strip().capitalize()


def unregistered() -> List[dict]:
    data = CourseData(ROOT, apply_hidden=False)
    known = set()
    for u in data.units.values():
        for f in [u.get("file"), u.get("source")] + list(u.get("assets") or []):
            if f:
                known.add(f)
    page_dirs = {f[:-3] + "/" for f in known if f.endswith(".md")}
    out = []
    for tname, t in data.types.items():
        folder = DOCS / t.get("folder", "")
        if not folder.is_dir() or tname == data.publication_type():  # publications are auto-discovered
            continue
        for p in sorted(folder.rglob("*")):
            rel = p.relative_to(DOCS).as_posix()
            if (p.suffix.lower() not in CONTENT_EXT or p.name == "index.md" or rel in known
                    or any(rel.startswith(d) for d in page_dirs) or "/html/" in rel):
                continue
            if p.suffix.lower() == ".pptx":
                continue  # handled by the pptx step
            out.append({"file": rel, "type": tname, "title": _title_from(p),
                        "id": re.sub(r"[^a-z0-9]+", "-", p.stem.lower()).strip("-") or "unit"})
    return out


def step_catalog(add: bool = True) -> dict:
    data = CourseData(ROOT, apply_hidden=False)
    errs = data.validate()
    new = unregistered()
    lines = []
    if new and add:
        existing = set(data.units)
        block = ["", "  # ---- добавени автоматично от ./main.sh — проверете заглавие, ниво и теми ----"]
        for n in new:
            uid = n["id"]
            while uid in existing:
                uid += "-2"
            existing.add(uid)
            block += [f"  - id: {uid}", f"    title: {json.dumps(n['title'], ensure_ascii=False)}", f"    type: {n['type']}",
                      "    level: средно            # TODO: начинаещи | средно | напреднали",
                      "    topics: []", f"    file: {n['file']}"]
            lines.append(f"добавен запис: {n['file']} (id: {uid}) — проверете заглавието и нивото")
        with open(ROOT / "catalog.yml", "a", encoding="utf-8") as fh:
            fh.write("\n".join(block) + "\n")
        errs = CourseData(ROOT, apply_hidden=False).validate()
    elif new:
        lines += [f"без запис в catalog.yml: {n['file']}" for n in new]
    if errs:
        return result("каталог", "error", lines + errs)
    if not lines:
        lines = [f"{len(data.units)} единици, всички файлове са описани"]
    return result("каталог", "warn" if new else "ok", lines)


# ---------------------------------------------------------- 4. large files
def large_files() -> List[tuple]:
    out = []
    for dirpath, dirnames, filenames in os.walk(ROOT):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for fn in filenames:
            p = Path(dirpath) / fn
            try:
                mb = p.stat().st_size / 1e6
            except OSError:
                continue
            if mb >= WARN_MB:
                out.append((p.relative_to(ROOT).as_posix(), mb))
    return sorted(out, key=lambda x: -x[1])


def step_size() -> dict:
    big = large_files()
    total = sum(p.stat().st_size for p in DOCS.rglob("*") if p.is_file()) / 1e6
    lines = [f"общ размер на материалите: {total:.0f} MB"]
    status = "ok"
    for rel, mb in big:
        if mb >= LIMIT_MB:
            status = "error"
            lines.append(f"✗ {rel}: {mb:.0f} MB — GitHub отказва файлове над 100 MB; намалете го или го сложете в Drive")
        else:
            status = "warn" if status == "ok" else status
            lines.append(f"! {rel}: {mb:.0f} MB — голям файл (бавно хранилище); помислете за компресиране")
    return result("размер", status, lines)


# ------------------------------------------------------------ 5. notebooks
def step_notebooks() -> dict:
    lines = []
    data = CourseData(ROOT, apply_hidden=False)
    templates = {u.get("file") for u in data.units.values() if u.get("template")}
    for p in sorted(DOCS.rglob("*.ipynb")):
        if ".ipynb_checkpoints" in p.parts or p.relative_to(DOCS).as_posix() in templates:
            continue
        try:
            nb = json.loads(p.read_text(encoding="utf-8"))
        except Exception as e:
            lines.append(f"✗ {p.relative_to(ROOT)}: невалидна тетрадка ({e})")
            continue
        code = [c for c in nb.get("cells", []) if c.get("cell_type") == "code" and "".join(c.get("source", "")).strip()]
        if code and not any(c.get("outputs") for c in code):
            lines.append(f"! {p.relative_to(ROOT)}: няма запазени резултати — изпълнете и запазете, "
                         "или я пуснете с бутона „Изпълни тетрадките“ в GitHub")
    status = "error" if any(ln.startswith("✗") for ln in lines) else ("warn" if lines else "ok")
    return result("тетрадки", status, lines or ["всички тетрадки имат запазени резултати"])


# ---------------------------------------------------------------- 6. build
def step_build() -> dict:
    r = run([PY, "-m", "mkdocs", "build", "--strict", "--quiet"])
    out = [ln for ln in (r.stdout + r.stderr).splitlines()
           if ("WARNING" in ln or "ERROR" in ln or "  - " in ln) and "MkDocs 2.0" not in ln]
    if r.returncode != 0:
        return result("сайт", "error", out[-30:] or ["сглобяването е неуспешно"])
    return result("сайт", "warn" if out else "ok", out or ["сайтът се сглобява без грешки (строг режим)"])


# -------------------------------------------------------------- 7. publish
def step_publish(message: str) -> dict:
    st = git_state()
    if not st["changes"] and not st["ahead"]:
        return result("публикуване", "ok", ["няма какво да се публикува"])
    lines = []
    if st["changes"]:
        run(["git", "add", "-A"])
        c = run(["git", "commit", "-m", message or "Обновяване на материалите"])
        if c.returncode != 0:
            return result("публикуване", "error", ["commit неуспешен:", c.stderr.strip()[-800:]])
        lines.append("commit: " + (message or "Обновяване на материалите"))
    p = run(["git", "push"])
    if p.returncode != 0:
        return result("публикуване", "error", lines + [
            "push неуспешен (няма интернет или права за GitHub?):", p.stderr.strip()[-800:],
            "Промените са запазени локално — опитайте отново по-късно."])
    m = re.search(r"github\.com[:/]([^/]+/[^/.]+)", st.get("remote", ""))
    if m:
        lines.append(f"публикувано — проследете: https://github.com/{m.group(1)}/actions")
    lines.append("сайтът се обновява след ~2 минути")
    return result("публикуване", "ok", lines)


# ----------------------------------------------------------------- init
STARTER_FILES = ["authors.yml", "catalog.yml", "courses.yml", "map.yml", "paths", "docs/index.md", "docs/about.md",
                 "docs/lessons/example-lesson.md", "docs/help.md", "README.md"]


def _only_example_content() -> bool:
    try:
        data = CourseData(ROOT, apply_hidden=False)
    except Exception:
        return True
    return all(uid.startswith("example-") for uid in data.units)


def apply_starter(lang: str) -> List[str]:
    """Copy the starter course of a language (.kittie/starters/<lang>) into the course."""
    import shutil
    src = ROOT / ".kittie" / "starters" / lang
    if not src.is_dir():
        return []
    if not _only_example_content():
        return ["съдържанието не е примерно — стартовите файлове не са заменени"]
    for rel in STARTER_FILES:
        s, d = src / rel, ROOT / rel
        if not s.exists():
            continue
        if s.is_dir():
            if d.exists():
                shutil.rmtree(d)
            shutil.copytree(s, d)
        else:
            d.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(s, d)
    return [f"примерен курс: {lang}"]


def set_language(lang: str):
    mk = ROOT / "mkdocs.yml"
    txt = mk.read_text(encoding="utf-8")
    txt = re.sub(r"^(  language:\s*)[a-z]{2}", rf"\g<1>{lang}", txt, count=1, flags=re.M)
    search = "[en]" if lang == "en" else "[ru, en]"
    txt = re.sub(r"^(      lang:\s*)\[[^\]]*\]", rf"\g<1>{search}", txt, count=1, flags=re.M)
    mk.write_text(txt, encoding="utf-8")


def write_citation(title: str, author: str, site_url: str, repo_url: str, orcid: str = ""):
    """CITATION.cff (GitHub "Cite this repository") and .zenodo.json (Zenodo DOI metadata)."""
    parts = author.replace(",", " ").split()
    family = parts[-1] if parts else author
    given = " ".join(parts[:-1])
    cff = ["cff-version: 1.2.0", "message: \"If you use these materials, please cite them as below.\"",
           f"title: {json.dumps(title, ensure_ascii=False)}", "type: dataset", "authors:",
           f"  - family-names: {json.dumps(family, ensure_ascii=False)}",
           f"    given-names: {json.dumps(given, ensure_ascii=False)}"]
    if orcid:
        cff.append(f"    orcid: \"https://orcid.org/{orcid}\"")
    cff += [f"url: \"{site_url}\"", f"repository-code: \"{repo_url}\"", "license: MIT"]
    (ROOT / "CITATION.cff").write_text("\n".join(cff) + "\n", encoding="utf-8")
    creator = {"name": f"{family}, {given}".strip(", ")}
    if orcid:
        creator["orcid"] = orcid
    zen = {"title": title, "upload_type": "lesson", "creators": [creator], "license": "MIT",
           "description": f"{title} — {site_url}", "related_identifiers": [
               {"identifier": site_url, "relation": "isDocumentedBy", "resource_type": "publication-other"}]}
    (ROOT / ".zenodo.json").write_text(json.dumps(zen, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def set_publication(publisher: str = "", city: str = "", country: str = ""):
    mk = ROOT / "mkdocs.yml"
    txt = mk.read_text(encoding="utf-8")
    for k, v in (("publisher", publisher), ("city", city), ("country", country)):
        if v:
            txt = re.sub(rf"^(    {k}:).*$", lambda m: f"{m.group(1)} {json.dumps(v, ensure_ascii=False)}",
                         txt, count=1, flags=re.M)
    mk.write_text(txt, encoding="utf-8")


def init_course(title: str, author: str, repo: str, description: str = "", lang: str = "",
                orcid: str = "", publisher: str = "", city: str = "", country: str = "") -> List[str]:
    """Set course title / author / GitHub repository / language in mkdocs.yml and starter pages."""
    out_pre = []
    orcid = (orcid or "").strip().replace("https://orcid.org/", "")
    if orcid and not re.fullmatch(r"\d{4}-\d{4}-\d{4}-\d{3}[\dX]", orcid):
        raise ValueError("ORCID трябва да е във вида 0000-0002-1825-0097 (или оставете празно)")
    if lang:
        if lang not in ("bg", "en"):
            raise ValueError("езикът трябва да е bg или en")
        # the Kittie product README moves to .kittie/ (for reference); the course gets its own README
        kd = ROOT / ".kittie"
        if kd.is_dir():
            for src_name, dst_name in (("README.md", "README.kittie.md"), ("README.bg.md", "README.kittie.bg.md")):
                f = ROOT / src_name
                if f.exists() and "kittie-product-readme" in f.read_text(encoding="utf-8"):
                    f.replace(kd / dst_name)
        out_pre += apply_starter(lang)
        set_language(lang)
        out_pre.append(f"език: {lang}")
        global _LANG
        _LANG = lang
    m = re.fullmatch(r"(?:https?://github\.com/)?([\w.-]+)/([\w.-]+?)(?:\.git)?/?", repo.strip())
    if not m:
        raise ValueError("хранилището трябва да е във вида акаунт/име (напр. marchev-lectures/risk)")
    owner, name = m.group(1), m.group(2)
    site_url = f"https://{owner.lower()}.github.io/{name}/"
    lang_now = lang or _LANG
    desc = description or (f"Learning materials: {title}" if lang_now == "en" else f"Учебни материали: {title}")
    fields = {
        "site_name": title, "site_description": desc, "site_author": author, "site_url": site_url,
        "repo_url": f"https://github.com/{owner}/{name}", "repo_name": f"{owner}/{name}",
        "copyright": (f"Learning materials by {author} · site made with Kittie" if lang_now == "en"
                      else f"Учебни материали на {author} · сайт с Kittie"),
    }
    mk = ROOT / "mkdocs.yml"
    txt = mk.read_text(encoding="utf-8")
    for k, v in fields.items():
        line = f"{k}: {json.dumps(v, ensure_ascii=False)}"
        txt, n = re.subn(rf"^{k}:.*$", lambda _m: line, txt, count=1, flags=re.M)
        if not n:
            txt = line + "\n" + txt
    mk.write_text(txt, encoding="utf-8")
    tokens = {"{{TITLE}}": title, "{{AUTHOR}}": author, "{{SITE_URL}}": site_url,
              "{{REPO}}": f"{owner}/{name}", "{{DESCRIPTION}}": desc}
    changed = ["mkdocs.yml"]
    for f in ("README.md", "docs/index.md", "docs/about.md", "authors.yml"):
        p = ROOT / f
        if p.is_file():
            t = p.read_text(encoding="utf-8")
            t2 = t
            for a, b in tokens.items():
                t2 = t2.replace(a, b)
            if t2 != t:
                p.write_text(t2, encoding="utf-8")
                changed.append(f)
    write_citation(title, author, site_url, f"https://github.com/{owner}/{name}", orcid)
    set_publication(publisher, city, country)
    if orcid:
        af = ROOT / "authors.yml"
        if af.is_file():
            af.write_text(re.sub(r'^(    orcid:)\s*""', rf'\1 "{orcid}"', af.read_text(encoding="utf-8"), count=1, flags=re.M),
                          encoding="utf-8")
    changed += ["CITATION.cff", ".zenodo.json"]
    return out_pre + [f"сайт: {site_url}", f"хранилище: https://github.com/{owner}/{name}",
                      "обновени: " + ", ".join(changed)]


# ---------------------------------------------------------------- brand
def _hex(c: str):
    c = c.strip().lstrip("#")
    if not re.fullmatch(r"[0-9a-fA-F]{6}", c):
        raise ValueError("цветът трябва да е във вида #00695c")
    return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))


def _mix(rgb, other, t):
    return "#%02x%02x%02x" % tuple(round(a + (b - a) * t) for a, b in zip(rgb, other))


def brand_state() -> dict:
    css = (DOCS / "assets/css/brand.css").read_text(encoding="utf-8") if (DOCS / "assets/css/brand.css").exists() else ""
    mk = (ROOT / "mkdocs.yml").read_text(encoding="utf-8")
    col = re.search(r"--md-primary-fg-color:\s*(#[0-9a-fA-F]{6})", css)
    acc = re.search(r"--md-accent-fg-color:\s*(#[0-9a-fA-F]{6})", css)
    logo = re.search(r"^  logo:\s*(\S+)", mk, re.M)
    return {"color": col.group(1) if col else "#3f51b5", "accent": acc.group(1) if acc else "#ff6e42",
            "logo": logo.group(1) if logo else ""}


def set_brand(color: str = "", accent: str = "", logo: bytes = b"", logo_ext: str = "") -> List[str]:
    st = brand_state()
    color = color or st["color"]
    accent = accent or st["accent"]
    c, a = _hex(color), _hex(accent)
    lum = (0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]) / 255
    fg = "#ffffff" if lum < 0.6 else "#000000"
    fg_light = "rgba(255, 255, 255, 0.7)" if fg == "#ffffff" else "rgba(0, 0, 0, 0.6)"
    css = f"""/* Цветове на сайта — генерира се от ./main.sh brand --color … --accent …
   (може и ръчно: сменете стойностите по-долу). */
:root > * {{
  --md-primary-fg-color:        {color.lower()};
  --md-primary-fg-color--light: {_mix(c, (255, 255, 255), 0.2)};
  --md-primary-fg-color--dark:  {_mix(c, (0, 0, 0), 0.3)};
  --md-primary-bg-color:        {fg};
  --md-primary-bg-color--light: {fg_light};
  --md-accent-fg-color:         {accent.lower()};
  --md-accent-fg-color--transparent: rgba({a[0]}, {a[1]}, {a[2]}, 0.1);
}}
"""
    (DOCS / "assets/css").mkdir(parents=True, exist_ok=True)
    (DOCS / "assets/css/brand.css").write_text(css, encoding="utf-8")
    out = [f"цвят на менюто: {color}, акцент: {accent}"]
    if logo:
        ext = (logo_ext or "png").lower().lstrip(".")
        if ext not in ("png", "svg", "jpg", "jpeg", "webp", "ico"):
            raise ValueError("логото трябва да е png, svg, jpg, webp или ico")
        img = DOCS / "assets" / "img"
        img.mkdir(parents=True, exist_ok=True)
        for old in img.glob("logo.*"):
            old.unlink()
        (img / f"logo.{ext}").write_bytes(logo)
        mk = (ROOT / "mkdocs.yml").read_text(encoding="utf-8")
        mk = re.sub(r"^  (logo|favicon):.*\n", "", mk, flags=re.M)
        mk = mk.replace("  custom_dir: overrides\n",
                        f"  custom_dir: overrides\n  logo: assets/img/logo.{ext}\n  favicon: assets/img/logo.{ext}\n", 1)
        (ROOT / "mkdocs.yml").write_text(mk, encoding="utf-8")
        out.append(f"лого: docs/assets/img/logo.{ext} (и икона в браузъра)")
    return out


# ---------------------------------------------------------------------------
def check_all(pull: bool = True) -> List[dict]:
    steps = [lambda: step_git(pull), step_pptx, step_catalog, step_size, step_notebooks, step_build]
    return [s() for s in steps]


ICON = {"ok": "✓", "warn": "!", "error": "✗"}


def print_results(results: List[dict]):
    for r in results:
        print(f"{ICON[r['status']]} {r['step']}")
        for ln in r["lines"]:
            print(f"    {ln}")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd")
    sub.add_parser("dashboard", help="контролен панел в браузъра (по подразбиране)")
    c = sub.add_parser("check", help="проверки и преобразувания, без публикуване")
    c.add_argument("--offline", action="store_true", help="без връзка с GitHub")
    pb = sub.add_parser("publish", help="проверки + commit + push")
    pb.add_argument("-m", "--message", default="", help="описание на промените")
    pb.add_argument("--yes", action="store_true", help="без въпрос за потвърждение")
    br = sub.add_parser("brand", help="цвят на менюто и лого")
    br.add_argument("--color", default="", help="основен цвят (менюто), напр. #00695c")
    br.add_argument("--accent", default="", help="цвят за акценти, напр. #ff6e42")
    br.add_argument("--logo", default="", help="файл с лого (png, svg, jpg, webp)")
    it = sub.add_parser("init", help="настройка на нов курс")
    it.add_argument("--title")
    it.add_argument("--author")
    it.add_argument("--repo", help="GitHub хранилище: акаунт/име")
    it.add_argument("--description", default="")
    it.add_argument("--lang", default="", help="език на сайта: bg | en")
    it.add_argument("--orcid", default="", help="ORCID на автора (за CITATION.cff и Zenodo), напр. 0000-0002-…")
    it.add_argument("--publisher", default="", help="издател (показва се в долния край на страниците)")
    it.add_argument("--city", default="", help="град на издателя")
    it.add_argument("--country", default="", help="държава на издателя")
    a = ap.parse_args(argv)

    if a.cmd == "brand":
        try:
            data = Path(a.logo).read_bytes() if a.logo else b""
            for ln in set_brand(a.color, a.accent, data, Path(a.logo).suffix if a.logo else ""):
                print("✓", ln)
        except (ValueError, OSError) as e:
            print("✗", e)
            return 1
        print("Прегледът се обновява сам; ако не — рестартирайте ./preview.sh.")
        return 0

    if a.cmd == "init":
        lang = a.lang or (input("Language / Език [bg/en] (bg): ").strip().lower() or "bg")
        if lang in ("bg", "en"):
            globals()["_LANG"] = lang  # messages from here on in the chosen language
        title = a.title or input(_tr(lang, "Заглавие на курса: ")).strip()
        author = a.author or input(_tr(lang, "Автор (напр. А. Марчев): ")).strip()
        repo = a.repo or input(_tr(lang, "GitHub хранилище (акаунт/име, напр. marchev-lectures/risk): ")).strip()
        orcid = a.orcid
        if not a.orcid and not (a.title and a.author and a.repo):
            orcid = input(_tr(lang, "ORCID (по желание — Enter за пропускане): ")).strip()
        try:
            for ln in init_course(title, author, repo, a.description, lang, orcid,
                                  a.publisher, a.city, a.country):
                print("✓", ln)
        except ValueError as e:
            print("✗", e)
            return 1
        print("\nСледващи стъпки: виж .kittie/README.kittie.md, стъпки 4–7 (външен вид, преглед, публикуване, GitHub Pages).")
        return 0

    if a.cmd in (None, "dashboard"):
        from dashboard import serve  # noqa: E402
        return serve()

    results = check_all(pull=not getattr(a, "offline", False))
    print_results(results)
    failed = [r for r in results if r["status"] == "error"]
    if a.cmd == "check":
        return 1 if failed else 0
    if failed:
        print("\n✗ Има грешки — нищо не е публикувано. Поправете ги и опитайте отново.")
        return 1
    st = git_state()
    print("\nЩе бъдат публикувани:")
    for ln in st["changes"][:40]:
        print("   ", ln)
    if len(st["changes"]) > 40:
        print(f"    … и още {len(st['changes']) - 40}")
    if not a.yes:
        if input(_tr(_LANG, "\nПубликуване? [д/Н] ")).strip().lower() not in ("д", "да", "y", "yes"):
            print("Отказано.")
            return 0
        if not a.message:
            a.message = input(_tr(_LANG, "Кратко описание на промените: ")).strip()
    r = step_publish(a.message)
    print_results([r])
    return 0 if r["status"] != "error" else 1


if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    sys.exit(main())
