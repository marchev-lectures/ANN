#!/usr/bin/env python3
"""Визуален редактор на общата карта и учебните програми (само локално).

    ./edit-map.sh               # или: python scripts/map_editor.py
    ./edit-map.sh applied       # започва с програмата applied избрана

Отваря браузър на http://127.0.0.1:8777 (или следващия свободен порт).
  * Общата карта: местите единиците с мишката (позиции -> map.yml);
    „Подреди по сходство“ ги нарежда автоматично.
  * Програмите (paths/*.yml): заглавие, описание, цвят, модули, стъпки,
    разклонения, допълнителни единици, стрелки; „Нова програма“ създава файл.
„Запази“ записва в map.yml и paths/*.yml, като запазва коментарите.
Нищо не се публикува, докато не направите commit + push.
"""
from __future__ import annotations

import argparse
import json
import mimetypes
import re
import sys
import threading
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

ROOT = Path(__file__).resolve().parent.parent

try:
    import yaml  # noqa: F401
    from ruamel.yaml import YAML
    from ruamel.yaml.comments import CommentedMap, CommentedSeq
except ImportError as _e:  # pragma: no cover - environment help
    import os
    venv_py = ROOT / ".venv" / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
    if venv_py.exists() and Path(sys.executable).resolve() != venv_py.resolve():
        print(f"Липсва модул ({_e.name}); стартирам с {venv_py} …", flush=True)
        os.execv(str(venv_py), [str(venv_py), str(Path(__file__).resolve())] + sys.argv[1:])
    print(
        f"Липсва Python модул: {_e.name}\n"
        "Инсталирайте зависимостите веднъж:\n"
        f"    cd {ROOT}\n"
        "    python3 -m venv .venv && .venv/bin/pip install -r requirements.txt\n"
        "и стартирайте отново:  ./edit-map.sh",
        file=sys.stderr,
    )
    sys.exit(1)
sys.path.insert(0, str(ROOT / "hooks"))
from annlib import CourseData, global_model, load_map  # noqa: E402
from i18n import JS as JS_STRINGS, TOOL_EN, lang_of, tr  # noqa: E402

EDITOR_DIR = ROOT / "scripts" / "map_editor"
STATIC = {
    "/vendor/": ROOT / "docs" / "assets" / "vendor",
    "/js/": ROOT / "docs" / "assets" / "js",
    "/static/": EDITOR_DIR,
}
STRUCT_KEYS = ("title", "description", "color", "level", "order", "modules", "edges", "hide_edges")
ID_RE = re.compile(r"^[a-z0-9][a-z0-9-]{1,40}$")


def yaml_rt() -> YAML:
    y = YAML()
    y.preserve_quotes = True
    y.width = 100
    y.indent(mapping=2, sequence=4, offset=2)
    return y


def flow(seq):
    s = CommentedSeq(seq)
    s.fa.set_flow_style()
    return s


def clean_struct(b: dict) -> dict:
    mods = []
    for m in b.get("modules") or []:
        steps = []
        for st in m.get("steps") or []:
            if isinstance(st, dict) and "choose" in st:
                alts = [x for x in st["choose"] if x]
                if len(alts) == 1:
                    steps.append(alts[0])
                elif alts:
                    steps.append({"choose": alts})
            elif st:
                steps.append(st)
        mods.append({"title": (m.get("title") or "Модул").strip(), "steps": steps,
                     "optional": [x for x in (m.get("optional") or []) if x]})
    color = str(b.get("color") or "")
    return {
        "title": (b.get("title") or "").strip(),
        "description": (b.get("description") or "").strip(),
        "color": color if re.fullmatch(r"#[0-9a-fA-F]{6}", color) else "",
        "level": b.get("level") or "",
        "order": b.get("order"),
        "modules": mods,
        "edges": [list(e) for e in b.get("edges") or [] if len(e) == 2],
        "hide_edges": [list(e) for e in b.get("hide_edges") or [] if len(e) == 2],
    }


def data_with(structs: dict) -> CourseData:
    """CourseData (hidden units kept) with curricula replaced by editor state."""
    data = CourseData(ROOT, apply_hidden=False)
    for pid, st in structs.items():
        p = dict(data.paths.get(pid, {"id": pid}))
        p.update({k: v for k, v in st.items() if v not in (None, "")})
        p["id"] = pid
        p["modules"] = st["modules"]
        p["edges"], p["hide_edges"] = st["edges"], st["hide_edges"]
        data.paths[pid] = p
        data.path_files.setdefault(pid, ROOT / "paths" / f"{pid}.yml")
    return data


def model_for(data: CourseData, positions: dict) -> dict:
    pos = {k: (float(v[0]), float(v[1])) for k, v in positions.items()}
    return global_model(data, positions=pos)


def save_path(pid: str, st: dict):
    pf = ROOT / "paths" / f"{pid}.yml"
    y = yaml_rt()
    if pf.is_file():
        doc = y.load(pf.read_text(encoding="utf-8"))
    else:
        doc = y.load(
            f"# Учебна програма: {st['title'] or pid}\n"
            "# Редактирайте този файл ръчно или визуално:  ./edit-map.sh\n"
            f"id: {pid}\n"
        )
    doc["id"] = pid
    doc["title"] = st["title"] or doc.get("title", pid)
    if st.get("order") is not None:
        doc["order"] = st["order"]
    if st.get("level"):
        doc["level"] = st["level"]
    doc["description"] = st["description"]
    if st["color"]:
        doc["color"] = st["color"]
    for k in ("layout", "positions"):  # obsolete per-path layout keys
        if k in doc:
            del doc[k]
    old = {m.get("title"): m for m in (doc.get("modules") or [])}
    mods = CommentedSeq()
    for m in st["modules"]:
        cm = old.get(m["title"]) or CommentedMap()
        cm["title"] = m["title"]
        steps = CommentedSeq()
        for s_ in m["steps"]:
            if isinstance(s_, dict):
                c = CommentedMap()
                c["choose"] = flow(s_["choose"])
                steps.append(c)
            else:
                steps.append(s_)
        cm["steps"] = steps
        if m["optional"]:
            cm["optional"] = flow(m["optional"])
        elif "optional" in cm:
            del cm["optional"]
        mods.append(cm)
    doc["modules"] = mods
    for key in ("edges", "hide_edges"):
        seq = CommentedSeq([flow(e) for e in st[key]])
        if not st[key]:
            seq.fa.set_flow_style()
        doc[key] = seq
    with open(pf, "w", encoding="utf-8") as fh:
        y.dump(doc, fh)
    return pf


def save_map(positions: dict):
    mf = ROOT / "map.yml"
    y = yaml_rt()
    doc = y.load(mf.read_text(encoding="utf-8")) if mf.is_file() else CommentedMap()
    pos = CommentedMap()
    for k in sorted(positions):
        v = positions[k]
        pos[k] = flow([round(float(v[0])), round(float(v[1]))])
    if not positions:
        pos.fa.set_flow_style()
    doc["positions"] = pos
    with open(mf, "w", encoding="utf-8") as fh:
        y.dump(doc, fh)


class Handler(BaseHTTPRequestHandler):
    default_path = None

    def log_message(self, fmt, *args):
        if "/api/" in (args[0] if args else ""):
            sys.stderr.write("  " + (fmt % args) + "\n")

    def _send(self, code, body: bytes, ctype):
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _json(self, obj, code=200):
        self._send(code, json.dumps(obj, ensure_ascii=False).encode("utf-8"), "application/json; charset=utf-8")

    def do_GET(self):
        u = urlparse(self.path)
        if u.path in ("/", "/index.html"):
            return self._send(200, (EDITOR_DIR / "index.html").read_bytes(), "text/html; charset=utf-8")
        if u.path == "/api/data":
            data = CourseData(ROOT, apply_hidden=False)
            positions = {k: list(v) for k, v in load_map(ROOT)["positions"].items()}
            return self._json({
                "start": self.default_path,
                "paths": [{"id": pid, "file": f"paths/{data.path_files[pid].name}",
                           "struct": {k: p.get(k) for k in STRUCT_KEYS}} for pid, p in data.paths.items()],
                "positions": positions,
                "model": model_for(data, positions),
                "catalog": [{"id": k, "title": x.get("title", k), "type": x.get("type", ""),
                             "level": x.get("level", ""), "hidden": bool(x.get("hidden"))}
                            for k, x in data.units.items()],
                "levels": list(data.levels),
                "lang": lang_of(ROOT),
                "js_i18n": JS_STRINGS.get(lang_of(ROOT), JS_STRINGS["bg"]),
                "tool_en": TOOL_EN if lang_of(ROOT) != "bg" else {},
            })
        for prefix, base in STATIC.items():
            if u.path.startswith(prefix):
                f = (base / u.path[len(prefix):]).resolve()
                if base.resolve() in f.parents and f.is_file():
                    ctype = mimetypes.guess_type(str(f))[0] or "application/octet-stream"
                    if f.suffix == ".js":
                        ctype = "text/javascript"
                    return self._send(200, f.read_bytes(), ctype)
        self._send(404, b"not found", "text/plain")

    def do_POST(self):
        u = urlparse(self.path)
        try:
            n = int(self.headers.get("Content-Length") or 0)
            body = json.loads(self.rfile.read(n).decode("utf-8") or "{}")
        except Exception as e:
            return self._json({"error": f"невалидни данни: {e}"}, 400)
        structs = {}
        for pid, st in (body.get("paths") or {}).items():
            if not ID_RE.match(pid):
                return self._json({"errors": [f"невалиден id на програма: '{pid}' (малки латински букви, цифри, тирета)"]}, 400)
            structs[pid] = clean_struct(st)
        positions = body.get("positions") or {}
        data = data_with(structs)
        errs = []
        for pid in structs:
            errs += data._validate_path(pid, data.paths[pid])
            if not structs[pid]["title"]:
                errs.append(f"програма '{pid}': липсва заглавие")
        if u.path == "/api/model":
            return self._json({"model": model_for(data, positions), "errors": errs})
        if u.path == "/api/save":
            if errs:
                return self._json({"errors": errs}, 400)
            saved = [str(save_path(pid, st).relative_to(ROOT)) for pid, st in structs.items()
                     if pid in set(body.get("dirty") or structs)]
            if body.get("save_map"):
                save_map(positions)
                saved.append("map.yml")
            return self._json({"saved": saved})
        self._json({"error": "unknown endpoint"}, 404)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("path", nargs="?", help="id на програмата, която да е избрана в началото")
    ap.add_argument("--port", type=int, default=8777)
    ap.add_argument("--no-browser", action="store_true")
    a = ap.parse_args(argv)
    data = CourseData(ROOT, apply_hidden=False)
    if a.path and a.path not in data.paths:
        print(f"Няма програма '{a.path}'. Налични: {', '.join(data.paths)}", file=sys.stderr)
        return 2
    Handler.default_path = a.path or next(iter(data.paths), None)
    srv = None
    for port in range(a.port, a.port + 20):
        try:
            srv = ThreadingHTTPServer(("127.0.0.1", port), Handler)
            break
        except OSError:
            continue
    if srv is None:
        print(f"Няма свободен порт между {a.port} и {a.port + 19}", file=sys.stderr)
        return 1
    url = f"http://127.0.0.1:{port}/"
    print(tr(lang_of(ROOT), f"\n  Редакторът работи на:  {url}\n  (отворете адреса в браузъра; Ctrl+C за изход)\n"), flush=True)
    if not a.no_browser:
        def _open():
            try:
                webbrowser.open(url)
            except Exception:
                pass
        threading.Timer(0.6, _open).start()
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        print("\nДовиждане!")
    return 0


if __name__ == "__main__":
    sys.exit(main())
