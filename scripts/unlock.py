#!/usr/bin/env python3
"""Отключване на материали за курс (провеждане) от courses.yml.

Примери:
  python scripts/unlock.py --list
  python scripts/unlock.py --run example-module --next
  python scripts/unlock.py --run example-module --set 5
  python scripts/unlock.py --run example-module --module "Обучение"
  python scripts/unlock.py --run example-module --unit gan-lab
  python scripts/unlock.py --run example-module --activate
  python scripts/unlock.py --run example-module --deactivate

Файлът се редактира с ruamel.yaml, така че коментарите се запазват.
Същият скрипт се използва от GitHub Actions бутона "Отключи материал".
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

try:
    import yaml  # noqa: F401
    from ruamel.yaml import YAML
except ImportError as _e:  # pragma: no cover - environment help
    import os
    venv_py = ROOT / ".venv" / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
    if venv_py.exists() and Path(sys.executable).resolve() != venv_py.resolve():
        os.execv(str(venv_py), [str(venv_py), str(Path(__file__).resolve())] + sys.argv[1:])
    sys.exit(f"Липсва Python модул: {_e.name}. Изпълнете: pip install -r requirements.txt")
sys.path.insert(0, str(ROOT / "hooks"))
from annlib import CourseData  # noqa: E402
from i18n import lang_of as _lang_of, tr as _tr  # noqa: E402
_LANG = _lang_of(ROOT)
_print = print


def print(*args, **kw):  # noqa: A001 — messages follow the course language
    _print(*[_tr(_LANG, str(a)) for a in args], **kw)



def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", default=str(ROOT), help=argparse.SUPPRESS)
    ap.add_argument("--run", help="id на курса от courses.yml")
    ap.add_argument("--list", action="store_true", help="покажи курсовете и състоянието им")
    g = ap.add_mutually_exclusive_group()
    g.add_argument("--next", action="store_true", help="отключи следващата стъпка")
    g.add_argument("--prev", action="store_true", help="заключи последната отключена стъпка")
    g.add_argument("--set", type=int, metavar="N", help="отключи първите N стъпки")
    g.add_argument("--module", metavar="ИМЕ", help="отключи всичко до края на модула (име или номер)")
    g.add_argument("--unit", metavar="ID", help="отключи отделна единица извън реда")
    g.add_argument("--activate", action="store_true", help="активирай курса")
    g.add_argument("--deactivate", action="store_true", help="деактивирай курса")
    a = ap.parse_args(argv)

    root = Path(a.root)
    data = CourseData(root=root)
    if a.list or not a.run:
        for r in data.runs:
            p = data.paths.get(r.get("path"), {})
            total = len(CourseData.steps(p)) if p else 0
            print(f"{'●' if r.get('active') else '○'} {r['id']:<24} {r.get('path', ''):<12} "
                  f"отключени {r.get('unlocked', 0)}/{total}  {r.get('title', '')}")
        print(f"\ngated: {data.gated}  (false = всичко е публикувано)")
        return 0

    yaml = YAML()
    yaml.preserve_quotes = True
    yaml.indent(mapping=2, sequence=4, offset=2)
    cfile = root / "courses.yml"
    doc = yaml.load(cfile.read_text(encoding="utf-8"))
    run = next((r for r in doc.get("runs") or [] if r.get("id") == a.run), None)
    if run is None:
        print(f"Няма курс с id '{a.run}' в courses.yml", file=sys.stderr)
        return 2
    p = data.paths.get(run.get("path"))
    if p is None:
        print(f"Курсът '{a.run}' сочи към непозната програма '{run.get('path')}'", file=sys.stderr)
        return 2
    total = len(CourseData.steps(p))
    cur = int(run.get("unlocked") or 0)

    if a.next:
        run["unlocked"] = min(total, cur + 1)
    elif a.prev:
        run["unlocked"] = max(0, cur - 1)
    elif a.set is not None:
        if not 0 <= a.set <= total:
            print(f"N трябва да е между 0 и {total}", file=sys.stderr)
            return 2
        run["unlocked"] = a.set
    elif a.module:
        try:
            run["unlocked"] = CourseData.module_end_step(p, a.module)
        except KeyError:
            names = ", ".join(m.get("title", "") for m in p.get("modules") or [])
            print(f"Няма модул '{a.module}'. Модули: {names}", file=sys.stderr)
            return 2
    elif a.unit:
        if a.unit not in data.units:
            print(f"Няма единица '{a.unit}' в catalog.yml", file=sys.stderr)
            return 2
        extra = run.get("extra")
        if extra is None:
            run["extra"] = extra = []
        if a.unit not in extra:
            extra.append(a.unit)
    elif a.activate:
        run["active"] = True
    elif a.deactivate:
        run["active"] = False
    else:
        print("Посочете действие: --next, --prev, --set, --module, --unit, --activate или --deactivate",
              file=sys.stderr)
        return 2

    with open(cfile, "w", encoding="utf-8") as fh:
        yaml.dump(doc, fh)

    steps = CourseData.steps(p)
    n = int(run.get("unlocked") or 0)
    print(f"Курс '{a.run}': отключени {n}/{total} стъпки, активен: {bool(run.get('active'))}")
    for i, st in enumerate(steps):
        mark = "🔓" if i < n else "🔒"
        titles = " | ".join(data.units[u]["title"] for u in st["units"] if u in data.units)
        print(f"  {mark} {i + 1:>2}. {titles}")
    if run.get("extra"):
        print("  + извън реда: " + ", ".join(run["extra"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
