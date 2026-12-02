"""Inspect a user-provided .pptx or .potx template and extract its canvas,
fonts, dominant theme colors, and slide layout inventory.

Usage:
    python inspect_template.py template.pptx [--out learned_theme.json]
"""

from __future__ import annotations

import argparse
import json
import zipfile
from collections import Counter
from pathlib import Path

import defusedxml.ElementTree as ET
from pptx import Presentation

DRAWING_NS = "http://schemas.openxmlformats.org/drawingml/2006/main"


def _hex_to_rgb_tuple(hex_str: str) -> list[int]:
    h = hex_str.lstrip("#")
    return [int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)]


def _tint_soft(hex_str: str, mix: float = 0.88) -> str:
    r, g, b = _hex_to_rgb_tuple(hex_str)
    sr = int(round(r * (1 - mix) + 255 * mix))
    sg = int(round(g * (1 - mix) + 255 * mix))
    sb = int(round(b * (1 - mix) + 255 * mix))
    return f"{sr:02X}{sg:02X}{sb:02X}"


def inspect_pptx_template(path: Path) -> dict:
    prs = Presentation(str(path))
    w_in = round(prs.slide_width.inches, 3)
    h_in = round(prs.slide_height.inches, 3)

    fonts: Counter[str] = Counter()
    for slide in list(prs.slides)[:15]:
        for sh in slide.shapes:
            if sh.has_text_frame:
                for p in sh.text_frame.paragraphs:
                    for r in p.runs:
                        if r.text.strip() and r.font.name:
                            fonts[r.font.name] += len(r.text)

    top_fonts = [f for f, _ in fonts.most_common(2)]
    head_font = top_fonts[0] if top_fonts else "Calibri"
    body_font = top_fonts[1] if len(top_fonts) > 1 else head_font

    accent1 = "1F4E8C"
    accent2 = "0F766E"
    try:
        with zipfile.ZipFile(path, "r") as zf:
            theme_parts = [n for n in zf.namelist() if n.startswith("ppt/theme/theme") and n.endswith(".xml")]
            if theme_parts:
                root = ET.fromstring(zf.read(sorted(theme_parts)[0]))
                for tag_name, target in (("accent1", "a1"), ("accent2", "a2")):
                    node = root.find(f".//{{{DRAWING_NS}}}{tag_name}/{{{DRAWING_NS}}}srgbClr")
                    if node is not None and node.get("val"):
                        if target == "a1":
                            accent1 = node.get("val").upper()
                        else:
                            accent2 = node.get("val").upper()
    except Exception:
        pass

    layouts = [ly.name for ly in prs.slide_layouts]
    slide_titles = []
    for idx, sl in enumerate(prs.slides, 1):
        title_txt = sl.shapes.title.text.strip() if sl.shapes.title else ""
        slide_titles.append({"slide": idx, "layout": sl.slide_layout.name, "title": title_txt})

    return {
        "source_template": path.name,
        "canvas_inches": [w_in, h_in],
        "head_font": head_font,
        "body_font": body_font,
        "theme": {
            "primary": accent1,
            "primary_soft": _tint_soft(accent1),
            "accent": accent2,
            "accent_soft": _tint_soft(accent2),
            "glow1": _hex_to_rgb_tuple(accent1),
            "glow2": _hex_to_rgb_tuple(accent2),
        },
        "available_layouts": layouts,
        "existing_slides": slide_titles[:20],
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Extract theme/layout profile from a user .pptx/.potx file")
    parser.add_argument("template", help="Path to reference .pptx/.potx file")
    parser.add_argument("--out", default=None, help="Optional output JSON file path")
    args = parser.parse_args()

    profile = inspect_pptx_template(Path(args.template).resolve())
    text = json.dumps(profile, indent=2, ensure_ascii=False)
    if args.out:
        out_p = Path(args.out).resolve()
        out_p.parent.mkdir(parents=True, exist_ok=True)
        out_p.write_text(text, encoding="utf-8")
        print(f"[OK] Extracted PPTX template profile -> {out_p}")
    else:
        print(text)


if __name__ == "__main__":
    main()
