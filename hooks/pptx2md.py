"""PowerPoint (.pptx) -> editable Markdown.

One "##" section per slide (presentation mode shows one slide at a time),
clean text (bullets with levels, bold, links), pictures extracted as files with
their size relative to the slide, side-by-side placement kept as two columns,
tables as Markdown tables. Speaker notes are ignored.

Used by scripts/pptx_to_md.py (one-time conversion into a regular .md page that
you then edit as usual) and by the site build as a fallback for a .pptx that
has not been converted yet.
"""
from __future__ import annotations

import re
from typing import Dict, List, Tuple

from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE_TYPE, PP_PLACEHOLDER

_MD_ESC = re.compile(r"([\\`*_\[\]<>|])")


def _esc(t: str) -> str:
    return _MD_ESC.sub(r"\\\1", t)


def _runs(para) -> str:
    out = []
    for r in para.runs:
        t = r.text.replace("\v", " ").replace("\u000b", " ")
        if not t:
            continue
        lead = t[: len(t) - len(t.lstrip())]
        trail = t[len(t.rstrip()):]
        core = _esc(t.strip())
        if core:
            if r.font.bold:
                core = f"**{core}**"
            elif r.font.italic:
                core = f"*{core}*"
            link = r.hyperlink.address if r.hyperlink is not None else None
            if link:
                core = f"[{core}]({link})"
        out.append(lead + core + trail)
    return re.sub(r"\s+", " ", "".join(out)).strip()


def _is_bulleted(para) -> bool:
    pPr = para._p.pPr
    if pPr is None:
        return False
    for child in pPr:
        tag = child.tag.rsplit("}", 1)[-1]
        if tag in ("buChar", "buAutoNum", "buBlip"):
            return True
        if tag == "buNone":
            return False
    return False


def _text_md(shape, body_placeholder: bool) -> str:
    paras = [p for p in shape.text_frame.paragraphs if _runs(p)]
    if not paras:
        return ""
    lines = []
    bullets = body_placeholder and len(paras) > 1
    for p in paras:
        txt = _runs(p)
        if bullets or _is_bulleted(p) or p.level > 0:
            lines.append("    " * p.level + "- " + txt)
        else:
            if lines and not lines[-1].startswith(("-", " ")):
                lines.append("")
            lines.append(txt)
    return "\n".join(lines)


def _table_md(tbl) -> str:
    rows = [[_esc(c.text.strip().replace("\n", " ")) for c in r.cells] for r in tbl.rows]
    if not rows:
        return ""
    n = max(len(r) for r in rows)
    rows = [r + [""] * (n - len(r)) for r in rows]
    out = ["| " + " | ".join(rows[0]) + " |", "|" + "---|" * n]
    out += ["| " + " | ".join(r) + " |" for r in rows[1:]]
    return "\n".join(out)


def _flatten(shapes, dx=0, dy=0):
    for s in shapes:
        if s.shape_type == MSO_SHAPE_TYPE.GROUP:
            yield from _flatten(s.shapes, dx, dy)
        else:
            yield s


def convert(pptx_path: str, img_prefix: str) -> Tuple[str, str, Dict[str, bytes]]:
    """Return (presentation title, markdown, {image file name: bytes}).

    img_prefix: folder (relative to the .md file) where images will be stored.
    """
    prs = Presentation(pptx_path)
    W, H = prs.slide_width or 12192000, prs.slide_height or 6858000
    images: Dict[str, bytes] = {}
    sections: List[str] = []
    deck_title = ""
    for si, slide in enumerate(prs.slides, 1):
        title_shape = slide.shapes.title
        title = ""
        if title_shape is not None and title_shape.has_text_frame:
            title = re.sub(r"\s+", " ", title_shape.text_frame.text).strip()
        if si == 1:
            deck_title = title
        items = []  # (top, left, width, height, kind, md)
        for shp in _flatten(slide.shapes):
            if title_shape is not None and shp.shape_id == title_shape.shape_id:
                continue
            if shp.left is None or shp.top is None:
                continue
            box = (shp.top, shp.left, shp.width or 0, shp.height or 0)
            if shp.shape_type == MSO_SHAPE_TYPE.PICTURE or (hasattr(shp, "image") and shp.shape_type != MSO_SHAPE_TYPE.PLACEHOLDER and getattr(shp, "image", None) is not None):
                try:
                    img = shp.image
                except Exception:
                    continue
                name = f"slide-{si:02d}-{len([k for k in images if k.startswith(f'slide-{si:02d}-')]) + 1}.{img.ext}"
                images[name] = img.blob
                items.append(box + ("img", name))
            elif getattr(shp, "has_table", False) and shp.has_table:
                items.append(box + ("table", _table_md(shp.table)))
            elif getattr(shp, "has_text_frame", False) and shp.has_text_frame:
                is_body = False
                if shp.is_placeholder:
                    try:
                        is_body = shp.placeholder_format.type in (PP_PLACEHOLDER.BODY, PP_PLACEHOLDER.OBJECT)
                    except Exception:
                        is_body = False
                md = _text_md(shp, is_body)
                if md:
                    items.append(box + ("text", md))
            elif getattr(shp, "has_chart", False) and shp.has_chart:
                items.append(box + ("text", "*(диаграма от PowerPoint — заменете с изображение)*"))

        head = title or f"Слайд {si}"
        sec = [f"## {_esc(head)}", ""]
        sec.append(_layout(items, W, img_prefix))
        sections.append("\n".join(sec).rstrip() + "\n")
    return deck_title, "\n".join(sections), images


def _img_md(name: str, width_emu: int, ref_emu: int, prefix: str) -> str:
    pct = max(15, min(100, round(100 * width_emu / max(ref_emu, 1))))
    return f'![]({prefix}/{name}){{ style="width:{pct}%" }}'


def _block(items, ref_w, prefix) -> str:
    out = []
    for top, left, w, h, kind, md in sorted(items, key=lambda x: (round(x[0] / 300000), x[1])):
        out.append(_img_md(md, w, ref_w, prefix) if kind == "img" else md)
    return "\n\n".join(out)


def _layout(items, W, prefix) -> str:
    """Single column, or two columns when content sits side by side."""
    if not items:
        return ""
    left = [i for i in items if i[1] + i[2] <= W * 0.58 and i[1] + i[2] / 2 < W / 2]
    right = [i for i in items if i[1] >= W * 0.42 and i[1] + i[2] / 2 >= W / 2]
    side_by_side = False
    if left and right and len(left) + len(right) == len(items):
        for a in left:
            for b in right:
                if a[0] < b[0] + b[3] and b[0] < a[0] + a[3]:  # overlap vertically
                    side_by_side = True
    if not side_by_side:
        return _block(items, W, prefix)
    lw = max(i[1] + i[2] for i in left) - min(i[1] for i in left)
    rw = max(i[1] + i[2] for i in right) - min(i[1] for i in right)
    ratio = round(100 * lw / max(lw + rw, 1))
    return (
        f'<div class="slide-cols" style="--left:{ratio}fr; --right:{100 - ratio}fr" markdown>\n'
        f'<div markdown>\n\n{_block(left, lw, prefix)}\n\n</div>\n'
        f'<div markdown>\n\n{_block(right, rw, prefix)}\n\n</div>\n'
        "</div>"
    )
