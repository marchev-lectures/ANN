#!/usr/bin/env python3
"""Еднократно преобразуване на PowerPoint (.pptx) в редактируема Markdown страница.

    python scripts/pptx_to_md.py docs/lessons/neuron.pptx     # един файл
    python scripts/pptx_to_md.py --all                        # всички .pptx без .md

Резултат:
    docs/lessons/neuron.md          <- обикновена страница: редактирайте я свободно
    docs/lessons/neuron/slide-*.png <- картинките от слайдовете
Оригиналният .pptx се изтрива след успешно преобразуване (--keep го запазва).
В catalog.yml записът с file: …/neuron.pptx става file: …/neuron.md.
Ако .md вече съществува, не се презаписва (освен с --force) — редакциите ви са в безопасност.
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
try:
    import pptx  # noqa: F401
except ImportError as _e:  # pragma: no cover
    import os
    venv_py = ROOT / ".venv" / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
    if venv_py.exists() and Path(sys.executable).resolve() != venv_py.resolve():
        os.execv(str(venv_py), [str(venv_py), str(Path(__file__).resolve())] + sys.argv[1:])
    sys.exit("Липсва python-pptx. Изпълнете: pip install -r requirements.txt")
sys.path.insert(0, str(ROOT / "hooks"))
import pptx2md  # noqa: E402
from i18n import lang_of as _lang_of, tr as _tr  # noqa: E402
_LANG = _lang_of(ROOT)
_print = print


def print(*args, **kw):  # noqa: A001 — messages follow the course language
    _print(*[_tr(_LANG, str(a)) for a in args], **kw)


DOCS = ROOT / "docs"


def convert_one(src: Path, force: bool = False, quiet: bool = False, keep: bool = False) -> bool:
    md_path = src.with_suffix(".md")
    if md_path.exists() and not force:
        if not quiet:
            print(f"пропускам {md_path.relative_to(ROOT)} (вече съществува; --force за презаписване)")
        return False
    img_dir = src.with_suffix("")
    title, body, images = pptx2md.convert(str(src), img_dir.name)
    img_dir.mkdir(exist_ok=True)
    for name, blob in images.items():
        (img_dir / name).write_bytes(blob)
    rel_src = src.relative_to(DOCS).as_posix()
    md_path.write_text(
        f"<!-- Преобразувано от {src.name}. Това е обикновена страница — редактирайте я свободно.\n"
        f"     Всеки „##“ е отделен слайд в режим презентация. -->\n\n"
        f"# {title or src.stem}\n\n{body}",
        encoding="utf-8",
    )
    _update_catalog(rel_src, md_path.relative_to(DOCS).as_posix())
    print(f"✓ {src.relative_to(ROOT)} → {md_path.relative_to(ROOT)} ({len(images)} картинки)")
    if not keep:
        src.unlink()
        print(f"  изтрит оригинал: {src.relative_to(ROOT)}")
    return True


def _update_catalog(pptx_rel: str, md_rel: str):
    cat = ROOT / "catalog.yml"
    s = cat.read_text(encoding="utf-8")
    pat = re.compile(rf"^([ \t]*)file:[ \t]*['\"]?{re.escape(pptx_rel)}['\"]?[ \t]*$", re.M)
    if pat.search(s):
        s = pat.sub(lambda m: f"{m.group(1)}file: {md_rel}", s, count=1)
        cat.write_text(s, encoding="utf-8")
        print(f"  catalog.yml: file → {md_rel}")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("files", nargs="*", help="пътища до .pptx файлове")
    ap.add_argument("--all", action="store_true", help="всички .pptx в docs/, които още нямат .md")
    ap.add_argument("--force", action="store_true", help="презапиши съществуващ .md")
    ap.add_argument("--keep", action="store_true", help="не изтривай оригиналния .pptx")
    ap.add_argument("--quiet", action="store_true")
    a = ap.parse_args(argv)
    files = [Path(f).resolve() for f in a.files]
    if a.all:
        files += sorted(p for p in DOCS.rglob("*.pptx") if not p.with_suffix(".md").exists())
    if not files:
        if not a.quiet:
            print("Няма .pptx за преобразуване.")
        return 0
    for f in files:
        if f.suffix.lower() != ".pptx":
            print(f"пропускам {f.name}: поддържа се само .pptx (запишете .ppt като .pptx)")
            continue
        convert_one(f, force=a.force, quiet=a.quiet, keep=a.keep)
    return 0


if __name__ == "__main__":
    sys.exit(main())
