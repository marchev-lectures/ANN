#!/usr/bin/env python3
"""Изпълнява тетрадки и записва резултатите в тях (локално или в GitHub Actions).

    python scripts/run_notebooks.py                      # всички с execute: true в catalog.yml
    python scripts/run_notebooks.py docs/case-studies/gan-tabular-data.ipynb

Тетрадката се изпълнява в собствената си папка (относителните пътища до данни
работят). Тетрадки с ядро, различно от Python (напр. R), се пропускат.
Неуспешна тетрадка не се презаписва — показва се грешката.
"""
from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "hooks"))
from i18n import lang_of as _lang_of, tr as _tr  # noqa: E402
_LANG = _lang_of(ROOT)
_print = print


def print(*args, **kw):  # noqa: A001 — messages follow the course language
    _print(*[_tr(_LANG, str(a)) for a in args], **kw)



def rel(f: Path) -> str:
    try:
        return str(f.relative_to(ROOT))
    except ValueError:
        return str(f)


def targets(paths):
    if paths:
        return [Path(p).resolve() for p in paths]
    from annlib import CourseData
    data = CourseData(ROOT, apply_hidden=False)
    return [ROOT / "docs" / u["file"] for u in data.units.values()
            if u.get("execute") and (u.get("file") or "").endswith(".ipynb")]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("paths", nargs="*")
    ap.add_argument("--timeout", type=int, default=1200, help="секунди на клетка (по подразбиране 1200)")
    a = ap.parse_args(argv)
    import nbformat
    from nbclient import NotebookClient
    files = targets(a.paths)
    if not files:
        print("Няма тетрадки за изпълнение (отбележете ги с execute: true в catalog.yml).")
        return 0
    failed = 0
    for f in files:
        nb = nbformat.read(str(f), as_version=4)
        lang = (nb.metadata.get("kernelspec") or {}).get("language") or (nb.metadata.get("language_info") or {}).get("name", "python")
        if lang.lower() != "python":
            print(f"— {rel(f)}: ядро „{lang}“ — пропускам (поддържа се само Python)")
            continue
        t0 = time.time()
        try:
            NotebookClient(nb, timeout=a.timeout, kernel_name="python3",
                           resources={"metadata": {"path": str(f.parent)}}).execute()
        except Exception as e:  # keep the old file
            failed += 1
            msg = str(e).strip().splitlines()
            print(f"✗ {rel(f)}: грешка — {msg[-1] if msg else e}")
            continue
        nbformat.write(nb, str(f))
        print(f"✓ {rel(f)} ({time.time() - t0:.0f} s)")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
