"""Локален контролен панел (стартира се с ./main.sh).

Бутони за всичко: проверка, преобразуване, преглед на сайта, редактор на
картата, публикуване. Работи само на вашия компютър (127.0.0.1).
"""
from __future__ import annotations

import json
import os
import re
import signal
import subprocess
import sys
import threading
import time
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

import main as ann
from i18n import JS as JS_STRINGS, TOOL_EN, lang_of, tr

ROOT = ann.ROOT
HTML = Path(__file__).resolve().parent / "dashboard" / "index.html"
LOCK = threading.Lock()
PROCS: dict = {}
LAST: dict = {"results": [], "time": None}

STEPS = {
    "git": lambda: ann.step_git(True),
    "pptx": ann.step_pptx,
    "catalog": ann.step_catalog,
    "size": ann.step_size,
    "notebooks": ann.step_notebooks,
    "build": ann.step_build,
}


def _alive(name):
    p = PROCS.get(name)
    return p is not None and p.poll() is None


def start_proc(name):
    if _alive(name):
        return
    env = dict(os.environ, JUPYTER_PLATFORM_DIRS="1")
    if name == "preview":
        cmd = [sys.executable, "-m", "mkdocs", "serve", "-a", "127.0.0.1:8000"]
    else:
        cmd = [sys.executable, "scripts/map_editor.py", "--no-browser"]
    PROCS[name] = subprocess.Popen(cmd, cwd=ROOT, env=env, stdout=subprocess.DEVNULL,
                                   stderr=subprocess.DEVNULL, start_new_session=True)


def stop_proc(name):
    p = PROCS.get(name)
    if p and p.poll() is None:
        try:
            os.killpg(p.pid, signal.SIGINT)  # graceful: mkdocs removes its temp folder
            p.wait(timeout=5)
        except Exception:
            p.terminate()
    PROCS.pop(name, None)


GUIDE_ORDER = ["index", "workflow", "adding-units", "designing-curricula", "running-a-course",
               "teaching-modes", "publishing", "catalog-reference"]
GUIDE_CSS = """
body{margin:0;font:16px/1.6 Roboto,system-ui,sans-serif;color:#222;background:#f4f5f9}
.wrap{display:grid;grid-template-columns:16rem 1fr;max-width:1200px;margin:0 auto;gap:1.5rem;padding:1rem}
nav{position:sticky;top:1rem;align-self:start;background:#fff;border-radius:10px;padding:1rem}
nav a{display:block;padding:.25rem 0;color:#3f51b5;text-decoration:none}nav a.on{font-weight:700}
article{background:#fff;border-radius:10px;padding:1.5rem 2rem;min-width:0}
h1{color:#3f51b5;margin-top:0}table{border-collapse:collapse;margin:1rem 0}td,th{border:1px solid #ddd;padding:.35rem .6rem;text-align:left;vertical-align:top}
pre{background:#272822;color:#f8f8f2;padding:.8rem;border-radius:6px;overflow:auto}code{background:#eef0fb;padding:.05rem .3rem;border-radius:3px}
pre code{background:none;padding:0}.admonition{border-left:4px solid #ff6e42;background:#fff5f0;padding:.5rem 1rem;margin:1rem 0;border-radius:4px}
.admonition-title{font-weight:700;margin:0}.tabbed-set{border:1px solid #ddd;border-radius:6px;padding:.6rem 1rem;margin:1rem 0}
.tabbed-set>input{display:none}.tabbed-labels{display:flex;gap:1rem;border-bottom:1px solid #ddd;margin-bottom:.5rem}
.tabbed-labels label{cursor:pointer;padding:.2rem 0;color:#3f51b5}.top{display:block;margin-bottom:1rem}
@media(max-width:800px){.wrap{grid-template-columns:1fr}nav{position:static}}
"""


def guide_dir() -> Path:
    lang = lang_of(ROOT)
    d = ROOT / "guide" / lang
    return d if d.is_dir() else ROOT / "guide" / "bg"


def guide_pages() -> list:
    d = guide_dir()
    if not d.is_dir():
        return []
    names = [p.stem for p in d.glob("*.md")]
    names.sort(key=lambda n: (GUIDE_ORDER.index(n) if n in GUIDE_ORDER else 99, n))
    out = []
    for n in names:
        first = next((ln[2:].strip() for ln in (d / f"{n}.md").read_text(encoding="utf-8").splitlines()
                      if ln.startswith("# ")), n)
        out.append({"name": n, "title": first})
    return out


def guide_html(name: str) -> str:
    import markdown
    d = guide_dir()
    f = d / f"{name}.md"
    if not re.fullmatch(r"[a-z0-9-]+", name) or not f.is_file():
        return ""
    txt = f.read_text(encoding="utf-8")
    txt = re.sub(r"\]\(([a-z0-9-]+)\.md(#[^)]*)?\)", lambda m: f"](/guide/{m.group(1)}{m.group(2) or ''})", txt)
    body = markdown.markdown(txt, extensions=["tables", "admonition", "attr_list", "md_in_html", "toc",
                                              "pymdownx.superfences", "pymdownx.details",
                                              "pymdownx.tabbed"], extension_configs={
        "pymdownx.tabbed": {"alternate_style": True}})
    nav = "".join(f'<a href="/guide/{p["name"]}"{" class=on" if p["name"] == name else ""}>{p["title"]}</a>'
                  for p in guide_pages())
    back = tr(lang_of(ROOT), "← Контролен панел")
    return (f'<!DOCTYPE html><html lang="{lang_of(ROOT)}"><head><meta charset="utf-8"><title>Kittie · {name}</title>'
            f'<style>{GUIDE_CSS}</style></head><body><div class="wrap"><nav><a class="top" href="/">{back}</a>{nav}</nav>'
            f"<article>{body}</article></div></body></html>")


def site_info() -> dict:
    txt = (ROOT / "mkdocs.yml").read_text(encoding="utf-8")
    name = re.search(r"^site_name:\s*(.+)$", txt, re.M)
    url = re.search(r"^site_url:\s*(\S+)", txt, re.M)
    path = urlparse(url.group(1)).path if url else "/"
    return {"name": name.group(1).strip().strip("'\"") if name else "Курс",
            "preview": f"http://127.0.0.1:8000{path or '/'}"}


def _translated_last(lang):
    res = [dict(r, step=tr(lang, r["step"]), lines=[tr(lang, ln) for ln in r["lines"]]) for r in LAST["results"]]
    return {"results": res, "time": LAST["time"]}


def status() -> dict:
    st = ann.git_state()
    lang = lang_of(ROOT)
    return {
        "lang": lang,
        "tool_en": TOOL_EN if lang != "bg" else {},
        "site": site_info(),
        "guide": guide_pages(),
        "brand": ann.brand_state(),
        "git": st,
        "unregistered": ann.unregistered(),
        "pptx": [p.relative_to(ROOT).as_posix() for p in ann.DOCS.rglob("*.pptx")
                 if not p.with_suffix(".md").exists()],
        "large": [{"file": f, "mb": round(mb, 1)} for f, mb in ann.large_files()],
        "preview": _alive("preview"),
        "editor": _alive("editor"),
        "last": _translated_last(lang),
    }


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def _json(self, obj, code=200):
        body = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        u = urlparse(self.path)
        if u.path in ("/", "/index.html"):
            body = HTML.read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        if u.path == "/api/status":
            return self._json(status())
        if u.path.startswith("/guide"):
            name = u.path[len("/guide"):].strip("/") or "index"
            page = guide_html(name)
            if page:
                body = page.encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)
                return
        self._json({"error": "not found"}, 404)

    def do_POST(self):
        u = urlparse(self.path)
        n = int(self.headers.get("Content-Length") or 0)
        body = json.loads(self.rfile.read(n).decode("utf-8") or "{}") if n else {}
        parts = u.path.strip("/").split("/")
        if parts[:1] == ["api"] and len(parts) == 3 and parts[1] in ("preview", "editor"):
            (start_proc if parts[2] == "start" else stop_proc)(parts[1])
            time.sleep(1.5 if parts[2] == "start" else 0.2)
            return self._json(status())
        if u.path == "/api/brand":
            import base64
            try:
                logo = base64.b64decode(body["logo"].split(",", 1)[-1]) if body.get("logo") else b""
                lines = ann.set_brand(body.get("color", ""), body.get("accent", ""), logo, body.get("ext", ""))
                LAST.update(results=[ann.result("външен вид", "ok", lines)], time=time.strftime("%H:%M:%S"))
            except ValueError as e:
                LAST.update(results=[ann.result("външен вид", "error", [str(e)])], time=time.strftime("%H:%M:%S"))
            return self._json(status())
        if not LOCK.acquire(blocking=False):
            return self._json({"error": "Друга операция още работи — изчакайте."}, 409)
        try:
            if u.path == "/api/check":
                res = ann.check_all(pull=not body.get("offline"))
            elif parts[:2] == ["api", "step"] and len(parts) == 3 and parts[2] in STEPS:
                res = [STEPS[parts[2]]()]
            elif u.path == "/api/publish":
                res = ann.check_all(pull=True)
                if any(r["status"] == "error" for r in res):
                    res.append(ann.result("публикуване", "error", ["Има грешки — нищо не е публикувано."]))
                else:
                    res.append(ann.step_publish(body.get("message", "")))
            else:
                return self._json({"error": "unknown"}, 404)
            LAST.update(results=res, time=time.strftime("%H:%M:%S"))
            return self._json(status())
        finally:
            LOCK.release()


def serve(port: int = 8790, open_browser: bool = True):
    srv = None
    for p in range(port, port + 20):
        try:
            srv = ThreadingHTTPServer(("127.0.0.1", p), Handler)
            port = p
            break
        except OSError:
            continue
    if srv is None:
        print("Няма свободен порт за контролния панел.", file=sys.stderr)
        return 1
    url = f"http://127.0.0.1:{port}/"
    print(tr(lang_of(ROOT), f"\n  Контролен панел:  {url}\n  (Ctrl+C за изход — спира и прегледа, и редактора)\n"), flush=True)
    if open_browser and not os.environ.get("ANN_NO_BROWSER"):
        threading.Timer(0.6, lambda: webbrowser.open(url)).start()
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        print(tr(lang_of(ROOT), "\nДовиждане!"))
    finally:
        for name in list(PROCS):
            stop_proc(name)
    return 0
