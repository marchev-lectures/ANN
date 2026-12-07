"""Shared logic for the course site.

Used by hooks/catalog.py (MkDocs hook), scripts/unlock.py and
scripts/map_editor.py, so that visibility, unlocking and the curriculum graph
are computed identically everywhere.

Data files (repo root):
  catalog.yml   - levels, types and the pool of units
  paths/*.yml   - curricula designed by the instructor
  courses.yml   - course runs and the unlock switch
"""
from __future__ import annotations

import os
import re
from pathlib import Path
from typing import Dict, List, Optional, Set, Tuple

import yaml

from i18n import lang_of, t as _t

ROOT = Path(__file__).resolve().parent.parent


class CourseDataError(Exception):
    """Raised when catalog / paths / courses contain errors."""

    def __init__(self, errors: List[str]):
        self.errors = errors
        super().__init__(
            "Errors / Грешки:\n  - " + "\n  - ".join(errors)
        )


def _load_yaml(path: Path):
    with open(path, encoding="utf-8") as fh:
        return yaml.safe_load(fh) or {}


# --------------------------------------------------------------------------
# Loading
# --------------------------------------------------------------------------
class CourseData:
    def __init__(self, root: Path = ROOT, docs_dir: Optional[Path] = None, apply_hidden: bool = True):
        self.root = Path(root)
        self.docs_dir = Path(docs_dir) if docs_dir else self.root / "docs"
        cat = _load_yaml(self.root / "catalog.yml")
        self.levels: Dict[str, dict] = cat.get("levels") or {}
        self.types: Dict[str, dict] = cat.get("types") or {}
        self.units_list: List[dict] = cat.get("units") or []
        self.units: Dict[str, dict] = {}
        self.paths: Dict[str, dict] = {}
        self.path_files: Dict[str, Path] = {}
        for pf in sorted((self.root / "paths").glob("*.yml")):
            p = _load_yaml(pf)
            pid = p.get("id") or pf.stem
            p["id"] = pid
            self.paths[pid] = p
            self.path_files[pid] = pf
        self.paths = dict(
            sorted(self.paths.items(), key=lambda kv: (kv[1].get("order", 999), kv[0]))
        )
        courses = _load_yaml(self.root / "courses.yml")
        self.gated: bool = bool(courses.get("gated", False))
        self.runs: List[dict] = courses.get("runs") or []
        self.errors: List[str] = []
        self.lang = lang_of(self.root)
        self._index_units()
        self.auto_units: List[str] = []
        self._discover_publications()
        if apply_hidden:
            self._strip_hidden()

    # ------------------------------------------------------------------
    def _index_units(self):
        for u in self.units_list:
            uid = u.get("id")
            if not uid:
                self.errors.append(self.t("v.no_id", t=u.get("title", u)))
                continue
            if uid in self.units:
                self.errors.append(self.t("v.dup_id", id=uid))
            self.units[uid] = u

    def _discover_publications(self):
        """PDFs dropped into docs/publications/ without a catalog entry."""
        pub_type = self.publication_type()
        folder = self.types.get(pub_type, {}).get("folder") if pub_type else None
        if not folder:
            return
        known = {u.get("file") for u in self.units.values()}
        for pdf in sorted((self.docs_dir / folder).glob("*.pdf")):
            rel = f"{folder}/{pdf.name}"
            if rel in known:
                continue
            uid = "pub-" + re.sub(r"[^a-z0-9]+", "-", pdf.stem.lower()).strip("-")
            if uid in self.units:
                continue
            title = re.sub(r"[_-]+", " ", pdf.stem).strip()
            u = {"id": uid, "title": title, "type": pub_type, "level": next(iter(self.levels), ""),
                 "file": rel, "auto": True, "topics": []}
            self.units[uid] = u
            self.units_list.append(u)
            self.auto_units.append(uid)

    def _strip_hidden(self):
        """Remove units with hidden: true from every curriculum, as if they
        were never placed there (steps that become empty disappear, so step
        numbers and unlocking stay consistent). The map editor loads the data
        with apply_hidden=False so that it never drops them from paths/*.yml."""
        hidden = {k for k, u in self.units.items() if u.get("hidden")}
        if not hidden:
            return
        for p in self.paths.values():
            mods = []
            for m in p.get("modules") or []:
                m = dict(m)
                steps = []
                for st in m.get("steps") or []:
                    if isinstance(st, dict) and "choose" in st:
                        alts = [x for x in st["choose"] if x not in hidden]
                        if len(alts) > 1:
                            steps.append({"choose": alts})
                        elif alts:
                            steps.append(alts[0])
                    elif st not in hidden:
                        steps.append(st)
                m["steps"] = steps
                m["optional"] = [x for x in (m.get("optional") or []) if x not in hidden]
                mods.append(m)
            p["modules"] = mods
            for key in ("edges", "hide_edges"):
                p[key] = [e for e in (p.get(key) or []) if not (set(e) & hidden)]
            p["positions"] = {k: v for k, v in (p.get("positions") or {}).items() if k not in hidden}
        for r in self.runs:
            r["extra"] = [x for x in (r.get("extra") or []) if x not in hidden]

    def t(self, key: str, **kw) -> str:
        return _t(self.lang, key, **kw)

    def publication_type(self) -> Optional[str]:
        """Type used for the author's publications: `role: publications` in
        catalog.yml types (or a type named публикация / publication)."""
        for k, v in self.types.items():
            if (v or {}).get("role") == "publications":
                return k
        for k in ("публикация", "publication"):
            if k in self.types:
                return k
        return None

    def related(self, uid: str) -> List[str]:
        """Related unit ids in both directions, catalog order."""
        u = self.units.get(uid, {})
        ids = set(u.get("related") or [])
        ids |= {k for k, x in self.units.items() if uid in (x.get("related") or [])}
        ids.discard(uid)
        return [k for k in self.units if k in ids]

    @property
    def active_runs(self) -> List[dict]:
        return [r for r in self.runs if r.get("active")]

    # ------------------------------------------------------------------
    # Validation
    # ------------------------------------------------------------------
    def validate(self) -> List[str]:
        errs = list(self.errors)
        for uid, u in self.units.items():
            where = self.t("w.catalog", id=uid)
            for key in ("title", "type", "level"):
                if not u.get(key):
                    errs.append(self.t("v.missing", w=where, k=key))
            if u.get("type") and u["type"] not in self.types:
                errs.append(
                    self.t("v.type", w=where, v=u["type"], a=", ".join(self.types))
                )
            if u.get("level") and u["level"] not in self.levels:
                errs.append(
                    self.t("v.level", w=where, v=u["level"], a=", ".join(self.levels))
                )
            if not u.get("file") and not u.get("url"):
                errs.append(self.t("v.file_or_url", w=where))
            if u.get("file") and u.get("url"):
                errs.append(self.t("v.only_one", w=where))
            for r in u.get("related") or []:
                if r not in self.units:
                    errs.append(self.t("v.related", w=where, r=r))
            for f in [u.get("file"), u.get("source")] + list(u.get("assets") or []):
                if f and not (self.docs_dir / f).is_file():
                    errs.append(self.t("v.nofile", w=where, f=f))
        for pid, p in self.paths.items():
            errs.extend(self._validate_path(pid, p))
        seen_runs = set()
        for r in self.runs:
            rid = r.get("id")
            where = self.t("w.run", id=rid)
            if not rid:
                errs.append(self.t("v.run_noid"))
                continue
            if rid in seen_runs:
                errs.append(self.t("v.run_dup", w=where))
            seen_runs.add(rid)
            if r.get("path") not in self.paths:
                errs.append(self.t("v.run_path", w=where, p=r.get("path")))
            if not isinstance(r.get("unlocked", 0), int):
                errs.append(self.t("v.run_int", w=where))
            for x in r.get("extra") or []:
                if x not in self.units:
                    errs.append(self.t("v.run_extra", w=where, x=x))
        return errs

    def _validate_path(self, pid: str, p: dict) -> List[str]:
        errs = []
        where = f"paths/{self.path_files[pid].name}"
        if p.get("color") and not re.fullmatch(r"#[0-9a-fA-F]{6}", str(p["color"])):
            errs.append(self.t("v.color", w=where))
        placed: Dict[str, int] = {}
        for uid in self.path_units(p):
            placed[uid] = placed.get(uid, 0) + 1
        for uid, n in placed.items():
            if uid not in self.units:
                errs.append(self.t("v.p_unknown", w=where, u=uid))
            if n > 1:
                errs.append(self.t("v.p_twice", w=where, u=uid, n=n))
        for e in (p.get("edges") or []) + (p.get("hide_edges") or []):
            if not (isinstance(e, (list, tuple)) and len(e) == 2):
                errs.append(self.t("v.edge", w=where, e=e))
                continue
            for x in e:
                if x not in placed:
                    errs.append(self.t("v.edge_out", w=where, e=e))
        if not errs:
            cyc = find_cycle(graph_edges(p))
            if cyc:
                errs.append(self.t("v.cycle", w=where, c=" → ".join(cyc)))
        return errs

    def check(self):
        errs = self.validate()
        if errs:
            raise CourseDataError(errs)

    # ------------------------------------------------------------------
    # Paths, steps, unlocking
    # ------------------------------------------------------------------
    @staticmethod
    def steps(p: dict) -> List[dict]:
        """Flatten modules into an ordered list of steps.

        Each step: {"units": [...], "choice": bool, "module": index}.
        """
        out = []
        for mi, m in enumerate(p.get("modules") or []):
            for s in m.get("steps") or []:
                if isinstance(s, dict) and "choose" in s:
                    out.append({"units": list(s["choose"]), "choice": True, "module": mi})
                else:
                    out.append({"units": [s], "choice": False, "module": mi})
        return out

    @classmethod
    def path_units(cls, p: dict) -> List[str]:
        ids = []
        for st in cls.steps(p):
            ids.extend(st["units"])
        for m in p.get("modules") or []:
            ids.extend(m.get("optional") or [])
        return ids

    @classmethod
    def module_end_step(cls, p: dict, module: str) -> int:
        """Number of steps up to and including the module (by title or 1-based index)."""
        mods = p.get("modules") or []
        idx = None
        for i, m in enumerate(mods):
            if m.get("title") == module or str(i + 1) == str(module):
                idx = i
        if idx is None:
            raise KeyError(module)
        return sum(1 for s in cls.steps(p) if s["module"] <= idx)

    @classmethod
    def unlocked_in(cls, p: dict, n: int, extra=()) -> Set[str]:
        steps = cls.steps(p)
        n = max(0, int(n or 0))
        got: Set[str] = set()
        open_modules = set()
        for st in steps[:n]:
            got.update(st["units"])
            open_modules.add(st["module"])
        for mi, m in enumerate(p.get("modules") or []):
            if mi in open_modules:
                got.update(m.get("optional") or [])
        got.update(extra or [])
        return got

    def run_unlocked(self, run: dict) -> Set[str]:
        p = self.paths.get(run.get("path"))
        if not p:
            return set()
        return self.unlocked_in(p, run.get("unlocked", 0), run.get("extra") or [])

    def published(self, show_all: bool = False) -> Set[str]:
        """Unit ids that are visible on the site."""
        if show_all:
            return set(self.units)
        in_paths: Set[str] = set()
        for p in self.paths.values():
            in_paths.update(self.path_units(p))
        unlocked: Set[str] = set()
        for r in self.active_runs:
            unlocked |= self.run_unlocked(r)
        vis = set()
        for uid, u in self.units.items():
            if u.get("hidden"):
                continue
            if self.gated and uid in in_paths and uid not in unlocked:
                continue
            vis.add(uid)
        return vis

    def hidden_files(self, show_all: bool = False) -> Set[str]:
        """docs-relative files (pages + assets) of unpublished units."""
        pub = self.published(show_all)
        out = set()
        for uid, u in self.units.items():
            if uid in pub:
                continue
            for f in [u.get("file"), u.get("source")] + list(u.get("assets") or []):
                if f:
                    out.add(f.replace(os.sep, "/"))
            f = u.get("file") or ""
            if f.endswith(".md"):
                # images that belong to the page (e.g. a converted presentation: docs/<folder>/<name>/...)
                out.add(f[:-3] + "/")
        return out


# --------------------------------------------------------------------------
# Previews (PDF / Google Drive)
# --------------------------------------------------------------------------
_DRIVE = re.compile(r"https?://drive\.google\.com/file/d/([\w-]+)")


def preview_embed(u: dict) -> Optional[Tuple[str, str]]:
    """('local', docs-path) | ('remote', embeddable-url) | None."""
    pv = u.get("preview")
    if pv is False:
        return None
    if isinstance(pv, str):
        return ("remote", pv)
    f = u.get("file") or ""
    if f.lower().endswith(".pdf"):
        return ("local", f)
    m = _DRIVE.match(u.get("url") or "")
    if m:
        return ("remote", f"https://drive.google.com/file/d/{m.group(1)}/preview")
    return None


_YT = [
    re.compile(r"(?:youtube\.com/watch\?(?:.*&)?v=|youtu\.be/|youtube\.com/(?:embed|shorts|live)/)([\w-]{11})"),
]
_YT_LIST = re.compile(r"youtube\.com/(?:playlist|watch)\?(?:.*&)?list=([\w-]+)")
_VIMEO = re.compile(r"vimeo\.com/(?:video/)?(\d+)")
_TIME = re.compile(r"[?&#](?:t|start)=(\d+)")


def video_embed(url: str) -> Optional[str]:
    """Embeddable player URL for YouTube (privacy mode) / Vimeo links."""
    if not url:
        return None
    t = _TIME.search(url)
    start = f"?start={t.group(1)}" if t else ""
    for rx in _YT:
        m = rx.search(url)
        if m:
            return f"https://www.youtube-nocookie.com/embed/{m.group(1)}{start}"
    m = _YT_LIST.search(url)
    if m:
        return f"https://www.youtube-nocookie.com/embed/videoseries?list={m.group(1)}"
    m = _VIMEO.search(url)
    if m:
        return f"https://player.vimeo.com/video/{m.group(1)}"
    return None


MEDIA_EXT = {".pdf": "pdf", ".swf": "swf", ".pptx": "slides", ".ppt": "slides"}  # .pptx: in-memory fallback


def media_kind(u: dict) -> Optional[str]:
    """pdf | drive | video | swf | slides | external | None (own md/ipynb page)."""
    f = (u.get("file") or "").lower()
    for ext, kind in MEDIA_EXT.items():
        if f.endswith(ext):
            return kind
    if f:
        return None
    url = u.get("url") or ""
    if u.get("preview") is not False and video_embed(url):
        return "video"
    if preview_embed(u):
        return "drive"
    return "external" if url else None


def page_src(data: "CourseData", u: dict) -> Optional[str]:
    """docs-relative page of a unit: its .md/.ipynb, or a generated preview page."""
    f = u.get("file") or ""
    if f.endswith((".md", ".ipynb")):
        return f
    if u.get("page") is False:
        return None  # pure link, no page
    if media_kind(u):
        folder = data.types.get(u.get("type"), {}).get("folder", "resources")
        return f"{folder}/{u['id']}.md"
    return None


def is_external(data: "CourseData", u: dict) -> bool:
    return page_src(data, u) is None and bool(u.get("url"))


# --------------------------------------------------------------------------
# Curriculum graph
# --------------------------------------------------------------------------
def graph_edges(p: dict) -> List[Tuple[str, str, str]]:
    """All edges drawn for a path: (source, target, kind).

    kind: 'seq' (default step order), 'opt' (to an optional unit),
          'extra' (added by the instructor). Edges listed in hide_edges are
          removed.
    """
    steps = CourseData.steps(p)
    edges: List[Tuple[str, str, str]] = []
    for a, b in zip(steps, steps[1:]):
        for s in a["units"]:
            for t in b["units"]:
                edges.append((s, t, "seq"))
    for mi, m in enumerate(p.get("modules") or []):
        first = next((s for s in steps if s["module"] == mi), None)
        for o in m.get("optional") or []:
            if first:
                for s in first["units"]:
                    edges.append((s, o, "opt"))
    for e in p.get("edges") or []:
        if isinstance(e, (list, tuple)) and len(e) == 2:
            edges.append((e[0], e[1], "extra"))
    hidden = {tuple(e) for e in (p.get("hide_edges") or []) if isinstance(e, (list, tuple))}
    seen = set()
    out = []
    for s, t, k in edges:
        if (s, t) in hidden or (s, t) in seen:
            continue
        seen.add((s, t))
        out.append((s, t, k))
    return out


def find_cycle(edges) -> Optional[List[str]]:
    adj: Dict[str, List[str]] = {}
    for s, t, _ in edges:
        adj.setdefault(s, []).append(t)
    WHITE, GREY, BLACK = 0, 1, 2
    color: Dict[str, int] = {}
    stack: List[str] = []

    def dfs(n):
        color[n] = GREY
        stack.append(n)
        for m in adj.get(n, []):
            c = color.get(m, WHITE)
            if c == GREY:
                return stack[stack.index(m):] + [m]
            if c == WHITE:
                r = dfs(m)
                if r:
                    return r
        stack.pop()
        color[n] = BLACK
        return None

    for n in list(adj):
        if color.get(n, WHITE) == WHITE:
            r = dfs(n)
            if r:
                return r
    return None


PATH_COLORS = ["#1e88e5", "#e53935", "#43a047", "#8e24aa", "#fb8c00", "#00897b", "#d81b60", "#6d4c41"]
DX, DY = 230, 120


def path_color(data: "CourseData", pid: str) -> str:
    p = data.paths.get(pid, {})
    if p.get("color"):
        return str(p["color"])
    idx = list(data.paths).index(pid) if pid in data.paths else 0
    return PATH_COLORS[idx % len(PATH_COLORS)]


def load_map(root: Path) -> dict:
    f = Path(root) / "map.yml"
    m = _load_yaml(f) if f.is_file() else {}
    pos = {}
    for k, v in (m.get("positions") or {}).items():
        if isinstance(v, (list, tuple)) and len(v) == 2:
            pos[k] = (float(v[0]), float(v[1]))
    return {"positions": pos}


GENERIC_TOPICS = {"статия", "книга", "публикация", "видео", "курс", "код",
                  "article", "paper", "book", "publication", "video", "course", "code"}


def similarity(data: "CourseData", a: str, b: str, linked: Set[Tuple[str, str]]) -> float:
    """0..1 similarity of two units: shared topics, type, level, direct links."""
    ua, ub = data.units.get(a, {}), data.units.get(b, {})
    ta = {t.lower() for t in (ua.get("topics") or [])} - GENERIC_TOPICS
    tb = {t.lower() for t in (ub.get("topics") or [])} - GENERIC_TOPICS
    jac = len(ta & tb) / len(ta | tb) if (ta | tb) else 0.0
    same_type = 1.0 if ua.get("type") == ub.get("type") else 0.0
    lv = list(data.levels)
    try:
        dl = abs(lv.index(ua.get("level")) - lv.index(ub.get("level"))) / max(len(lv) - 1, 1)
    except ValueError:
        dl = 1.0
    link = 1.0 if (a, b) in linked or (b, a) in linked else 0.0
    return 0.5 * jac + 0.15 * same_type + 0.15 * (1 - dl) + 0.2 * link


def auto_positions(data: "CourseData", node_ids: List[str]) -> Dict[str, Tuple[float, float]]:
    """Place units by similarity: similar units close together (stress
    layout on 1 - similarity), beginner -> advanced drifting left -> right,
    then overlaps removed so labels stay readable. Deterministic."""
    import math

    n = len(node_ids)
    if n == 0:
        return {}
    linked: Set[Tuple[str, str]] = set()
    for p in data.paths.values():
        for s_, t, _ in graph_edges(p):
            linked.add((s_, t))
    for uid in node_ids:
        for r in data.units.get(uid, {}).get("related") or []:
            linked.add((uid, r))
    S = [[similarity(data, a, b, linked) if a != b else 1.0 for b in node_ids] for a in node_ids]
    D0, DMIN = 700.0, 170.0
    target = [[DMIN + D0 * (1 - S[i][j]) for j in range(n)] for i in range(n)]
    lv = list(data.levels)
    lvl = [lv.index(data.units.get(u, {}).get("level")) if data.units.get(u, {}).get("level") in lv else 1
           for u in node_ids]
    # deterministic start: circle in catalog order
    X = [math.cos(2 * math.pi * i / n) * 400 for i in range(n)]
    Y = [math.sin(2 * math.pi * i / n) * 400 for i in range(n)]
    for it in range(400):
        step = 0.08 * (1 - it / 400) + 0.01
        for i in range(n):
            gx = gy = 0.0
            for j in range(n):
                if i == j:
                    continue
                dx, dy = X[i] - X[j], Y[i] - Y[j]
                d = math.hypot(dx, dy) or 0.01
                w = 1.0 / (target[i][j] ** 1.2)
                f = w * (d - target[i][j]) / d
                gx -= f * dx
                gy -= f * dy
            gx += 0.0012 * ((lvl[i] - 1) * 450 - X[i])  # mild level drift: beginner left, advanced right
            X[i] += step * gx * 400
            Y[i] += step * gy * 400
    # remove overlaps (label boxes ~190 x 110)
    for _ in range(200):
        moved = False
        for i in range(n):
            for j in range(i + 1, n):
                dx, dy = X[j] - X[i], Y[j] - Y[i]
                ox, oy = 190 - abs(dx), 110 - abs(dy)
                if ox > 0 and oy > 0:
                    moved = True
                    if ox / 190 < oy / 110:
                        sgn = 1 if dx >= 0 else -1
                        X[i] -= sgn * ox / 2
                        X[j] += sgn * ox / 2
                    else:
                        sgn = 1 if dy >= 0 else -1
                        Y[i] -= sgn * oy / 2
                        Y[j] += sgn * oy / 2
        if not moved:
            break
    mx, my = min(X), min(Y)
    return {u: (X[k] - mx, Y[k] - my) for k, u in enumerate(node_ids)}


def global_model(
    data: CourseData,
    unlocked: Optional[Set[str]] = None,
    url_for=None,
    focus: Optional[str] = None,
    positions: Optional[Dict[str, Tuple[float, float]]] = None,
    run_title: Optional[str] = None,
) -> dict:
    """One shared map: every unit placed in any curriculum is a node; every
    curriculum is a coloured route (its own edges) through the shared space.

    unlocked: open unit ids (None = all open); url_for(unit) -> link.
    focus: curriculum id highlighted initially.
    """
    node_ids: List[str] = []
    member: Dict[str, List[str]] = {}
    step_of: Dict[str, Dict[str, int]] = {}
    for pid, p in data.paths.items():
        for i, st in enumerate(CourseData.steps(p)):
            for u in st["units"]:
                step_of.setdefault(u, {})[pid] = i + 1
        for u in CourseData.path_units(p):
            if u not in member:
                node_ids.append(u)
            member.setdefault(u, []).append(pid)
    manual = dict(positions or {})
    auto = auto_positions(data, node_ids)
    placed = [u for u in node_ids if u in manual]
    if placed:
        # units not yet placed by hand go next to their most similar placed unit
        linked: Set[Tuple[str, str]] = set()
        for p in data.paths.values():
            for s_, t, _ in graph_edges(p):
                linked.add((s_, t))
        taken = [manual[u] for u in placed]
        offsets = [(0, 130), (200, 0), (-200, 0), (0, -130), (200, 130), (-200, 130), (200, -130), (-200, -130)]
        for uid in node_ids:
            if uid in manual:
                continue
            best = max(placed, key=lambda q: similarity(data, uid, q, linked))
            bx, by = manual[best]
            spot = None
            for ring in range(1, 6):
                for ox, oy in offsets:
                    cand = (bx + ox * ring, by + oy * ring)
                    if all(abs(cand[0] - tx) >= 190 or abs(cand[1] - ty) >= 110 for tx, ty in taken):
                        spot = cand
                        break
                if spot:
                    break
            spot = spot or (bx + 200, by + 130)
            auto[uid] = spot
            taken.append(spot)
    nodes = []
    for uid in node_ids:
        u = data.units.get(uid, {"title": uid})
        locked = unlocked is not None and uid not in unlocked
        t = data.types.get(u.get("type"), {})
        lv = data.levels.get(u.get("level"), {})
        x, y = manual.get(uid) or auto.get(uid, (0, 0))
        nodes.append({
            "id": uid, "title": u.get("title", uid), "type": u.get("type", ""),
            "shape": t.get("shape", "ellipse"), "icon": t.get("icon", ""),
            "level": u.get("level", ""), "levelLabel": lv.get("label", u.get("level", "")),
            "color": lv.get("color", "#777"), "time": u.get("time", ""),
            "paths": member[uid], "steps": step_of.get(uid, {}),
            "locked": locked,
            "url": None if locked or url_for is None else url_for(u),
            "external": is_external(data, u) and not locked,
            "x": round(x), "y": round(y), "placed": uid in manual,
        })
    edges = []
    paths = []
    for pid, p in data.paths.items():
        col = path_color(data, pid)
        steps = CourseData.steps(p)
        for s, t, k in graph_edges(p):
            edges.append({"source": s, "target": t, "kind": k, "path": pid, "color": col})
        paths.append({
            "id": pid, "title": p.get("title", pid),
            "description": (p.get("description") or "").strip(),
            "color": col, "level": p.get("level", ""),
            "steps": [st["units"] for st in steps],
            "optional": [o for m in (p.get("modules") or []) for o in (m.get("optional") or [])],
            "modules": [{"title": m.get("title", ""), "units": [u for st in steps if st["module"] == mi for u in st["units"]]}
                        for mi, m in enumerate(p.get("modules") or [])],
        })
    return {"nodes": nodes, "edges": edges, "paths": paths, "focus": focus, "runTitle": run_title}


def graph_model(data: CourseData, p: dict, unlocked=None, url_for=None) -> dict:
    """Backwards-compatible single-curriculum model (shared map focused on p)."""
    return global_model(data, unlocked=unlocked, url_for=url_for, focus=p.get("id"),
                        positions=load_map(data.root)["positions"])
