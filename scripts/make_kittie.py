#!/usr/bin/env python3
"""Сглобява дистрибуцията на Kittie — zip с инструментариума и примерен курс.

    python scripts/make_kittie.py       # -> dist/kittie-<версия>.zip

Инструментариумът се взима от текущото хранилище (винаги актуален), а
съдържанието — от kittie/starter/ (малък примерен курс). Нищо от материалите на
този курс не влиза в zip-а.
"""
from __future__ import annotations

import re
import shutil
import sys
import tempfile
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FRAMEWORK = [
    "hooks", "overrides", "scripts", "docs/assets", "guide", "templates",
    ".github/workflows", "main.sh", "preview.sh", "edit-map.sh",
    "requirements.txt", "requirements-notebooks.txt", ".gitignore", "VERSION", "LICENSE",
]
SKIP = {"__pycache__", ".ipynb_checkpoints"}
GENERIC = {
    "site_name": '"{{TITLE}}"', "site_description": '"{{DESCRIPTION}}"', "site_author": '"{{AUTHOR}}"',
    "site_url": "https://example.github.io/course/", "repo_url": "https://github.com/example/course",
    "repo_name": "example/course", "copyright": '"Учебни материали · сайт с Kittie"',
}


def copy(src: Path, dst: Path):
    if src.is_dir():
        shutil.copytree(src, dst, ignore=shutil.ignore_patterns(*SKIP), dirs_exist_ok=True)
    elif src.is_file():
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)


def main(out_folder: str = ""):
    version = (ROOT / "VERSION").read_text().strip()
    out_dir = ROOT / "dist"
    out_dir.mkdir(exist_ok=True)
    zpath = out_dir / f"kittie-{version}.zip"
    with tempfile.TemporaryDirectory() as tmp:
        kit = Path(tmp) / "kittie"
        for rel in FRAMEWORK:
            copy(ROOT / rel, kit / rel)
        (kit / "scripts" / "make_kittie.py").unlink(missing_ok=True)
        # starters: bg (with the Bulgarian guides of the engine) and en
        starters = kit / ".kittie" / "starters"
        copy(ROOT / "kittie" / "starters" / "bg", starters / "bg")
        copy(ROOT / "kittie" / "starters" / "en", starters / "en")
        copy(starters / "bg", kit)                      # default content: bg (builds as-is)
        for name in ("README.md", "README.bg.md"):      # Kittie product READMEs
            copy(ROOT / "kittie" / name, kit / name)
        copy(ROOT / "kittie" / "HANDOVER.md", kit / ".kittie" / "HANDOVER.md")  # developer handover
        for d in ("exercises", "case-studies", "projects", "demos", "resources", "publications"):
            (kit / "docs" / d).mkdir(parents=True, exist_ok=True)
            (kit / "docs" / d / ".gitkeep").touch()
        mk = (ROOT / "mkdocs.yml").read_text(encoding="utf-8")
        for k, v in GENERIC.items():
            mk = re.sub(rf"^{k}:.*$", f"{k}: {v}", mk, count=1, flags=re.M)
        # neutral publication data (each course sets its own)
        for k in ("publisher", "city", "country", "edition", "issn", "doi", "isbn"):
            mk = re.sub(rf'^(    {k}:).*$', rf'\1 ""', mk, count=1, flags=re.M)
        mk = re.sub(r'^(    year:).*$', r'\1 auto', mk, count=1, flags=re.M)
        mk = mk.replace("{{TITLE}}", "Kittie").replace("{{DESCRIPTION}}", "Kittie course").replace("{{AUTHOR}}", "Kittie")
        (kit / "mkdocs.yml").write_text(mk, encoding="utf-8")
        for f in (kit / "docs" / "index.md", kit / "docs" / "about.md", kit / "authors.yml"):
            if f.exists():
                f.write_text(f.read_text(encoding="utf-8").replace("{{TITLE}}", "Kittie")
                             .replace("{{DESCRIPTION}}", "Учебни материали").replace("{{AUTHOR}}", "Преподавател"),
                             encoding="utf-8")
        if out_folder:  # also export as a plain folder (e.g. to push to the Kittie repository)
            dest = Path(out_folder)
            if dest.exists():
                for child in dest.iterdir():
                    if child.name != ".git":
                        shutil.rmtree(child) if child.is_dir() else child.unlink()
            shutil.copytree(kit, dest, dirs_exist_ok=True)
        with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED) as z:
            for p in sorted(kit.rglob("*")):
                if p.is_file():
                    info = zipfile.ZipInfo.from_file(p, p.relative_to(kit.parent).as_posix())
                    if p.suffix == ".sh" or (p.parent.name == "scripts" and p.suffix == ".py"):
                        info.external_attr = 0o100755 << 16
                    with open(p, "rb") as fh:
                        z.writestr(info, fh.read(), zipfile.ZIP_DEFLATED)
    print(f"✓ {zpath.relative_to(ROOT)} ({zpath.stat().st_size / 1e6:.1f} MB)")
    if out_folder:
        print(f"✓ папка: {out_folder}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else ""))
