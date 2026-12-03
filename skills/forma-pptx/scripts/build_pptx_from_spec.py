"""Light Studio Minimalist & Anti-Slop PPTX Builder from JSON Specification.

Supports 9 layout types:
  cover, section, kpi_cards, two_column, process_steps,
  chart_commentary, image_showcase, table, closing

Usage:
    python build_pptx_from_spec.py --spec deck_spec.json --output deck.pptx
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_LABEL_POSITION, XL_TICK_MARK
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml import parse_xml
from pptx.oxml.ns import nsdecls
from pptx.util import Inches, Pt

try:
    from apply_animations import apply_slide_animations_ooxml, apply_slide_transition_ooxml
except ImportError:
    apply_slide_animations_ooxml = None
    apply_slide_transition_ooxml = None

PALETTES = {
    "ocean-slate": {
        "primary": "1F4E8C",
        "primary_soft": "E5EEFB",
        "accent": "0F766E",
        "accent_soft": "E0F2F1",
        "glow1": (31, 78, 140),
        "glow2": (15, 118, 110),
    },
    "emerald-gold": {
        "primary": "145A32",
        "primary_soft": "E3F3EA",
        "accent": "96560E",
        "accent_soft": "FBEFDC",
        "glow1": (20, 118, 66),
        "glow2": (214, 152, 58),
    },
    "charcoal-minimal": {
        "primary": "1E293B",
        "primary_soft": "F1F5F9",
        "accent": "2563EB",
        "accent_soft": "DBEAFE",
        "glow1": (30, 41, 59),
        "glow2": (37, 99, 235),
    },
    "berry-cream": {
        "primary": "6D2E46",
        "primary_soft": "F7E8EE",
        "accent": "9A3412",
        "accent_soft": "FFEDD5",
        "glow1": (109, 46, 70),
        "glow2": (154, 52, 18),
    },
}

C_WHITE = RGBColor(0xFF, 0xFF, 0xFF)
C_SUNKEN = RGBColor(0xF6, 0xF8, 0xFA)
C_INK = RGBColor(0x15, 0x17, 0x1B)
C_INK2 = RGBColor(0x43, 0x4C, 0x56)
C_INK3 = RGBColor(0x64, 0x6E, 0x7A)
C_LINE = RGBColor(0xD4, 0xDC, 0xE4)
C_LINE_SOFT = RGBColor(0xE6, 0xEB, 0xF0)

C_OK = RGBColor(0x1E, 0x6B, 0x3E)
C_OK_SOFT = RGBColor(0xE2, 0xF4, 0xE8)
C_WARN = RGBColor(0x8A, 0x4A, 0x0E)
C_WARN_SOFT = RGBColor(0xFB, 0xEE, 0xDD)
C_BAD = RGBColor(0xA1, 0x2F, 0x2F)
C_BAD_SOFT = RGBColor(0xFB, 0xE6, 0xE6)

_ANIM = {"enabled": False, "step": None, "delay": 0, "kind": "FLOAT", "seq": 0, "default_kind": None}


def hex_rgb(hex_str: str) -> RGBColor:
    h = hex_str.lstrip("#")
    return RGBColor(int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def set_anim(step: int | None = None, delay_ms: int = 0, kind: str = "FLOAT") -> None:
    _ANIM["step"] = step
    _ANIM["delay"] = delay_ms
    _ANIM["kind"] = (_ANIM["default_kind"] or kind).upper()


def tag_shape(sh):
    if _ANIM["enabled"] and _ANIM["step"] is not None:
        _ANIM["seq"] += 1
        sh.name = f"ANIM_S{_ANIM['step']}_D{_ANIM['delay']}_{_ANIM['kind']}_{_ANIM['seq']}"
    return sh


def generate_ambient_bg(path: Path, glow1: tuple[int, int, int], glow2: tuple[int, int, int], hero: bool = False) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    w, h = 1920, 1080
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    xn = xx / w
    yn = yy / h
    img = np.ones((h, w, 3), dtype=np.float32) * 255.0

    d1 = np.sqrt((xn - 0.03) ** 2 + (yn - 0.05) ** 2)
    w1 = np.clip(1.0 - d1 / (0.68 if hero else 0.52), 0.0, 1.0) ** 2.2 * (0.14 if hero else 0.075)
    c1 = np.array(glow1, dtype=np.float32)

    d2 = np.sqrt((xn - 0.97) ** 2 + (yn - 0.95) ** 2)
    w2 = np.clip(1.0 - d2 / (0.62 if hero else 0.48), 0.0, 1.0) ** 2.2 * (0.11 if hero else 0.06)
    c2 = np.array(glow2, dtype=np.float32)

    for ch in range(3):
        img[:, :, ch] = img[:, :, ch] * (1.0 - w1 - w2) + c1[ch] * w1 + c2[ch] * w2
    Image.fromarray(np.clip(img, 0, 255).astype(np.uint8), "RGB").save(path, quality=94)
    return path


def apply_subtle_shadow(shape) -> None:
    sp_pr = shape._element.spPr
    for old in sp_pr.findall("{http://schemas.openxmlformats.org/drawingml/2006/main}effectLst"):
        sp_pr.remove(old)
    eff = parse_xml(
        f'<a:effectLst {nsdecls("a")}>'
        '  <a:outerShdw blurRad="101600" dist="22860" dir="5400000" algn="ctr" rotWithShape="0">'
        '    <a:srgbClr val="10141A"><a:alpha val="6000"/></a:srgbClr>'
        '  </a:outerShdw>'
        '</a:effectLst>'
    )
    sp_pr.append(eff)


def add_bg(slide, bg_path: Path) -> None:
    sh = slide.shapes.add_picture(str(bg_path), Inches(0), Inches(0), width=Inches(13.333), height=Inches(7.5))
    sh.name = "BG_Static"


def add_card(slide, x, y, w, h, fill=C_WHITE, border=C_LINE, radius=0.06, border_pt=1.0, shadow=True):
    sh = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    sh.adjustments[0] = radius
    sh.fill.solid()
    sh.fill.fore_color.rgb = fill
    if border is not None:
        sh.line.color.rgb = border
        sh.line.width = Pt(border_pt)
    elif fill == C_SUNKEN:
        sh.line.color.rgb = C_LINE_SOFT
        sh.line.width = Pt(0.75)
    else:
        sh.line.fill.background()
    sh.shadow.inherit = False
    if shadow and fill == C_WHITE and border is not None:
        apply_subtle_shadow(sh)
    return tag_shape(sh)


def add_pill(slide, x, y, w, h, text, fill=C_SUNKEN, text_color=C_INK, font_face="Calibri", font_size=10.5, bold=True):
    sh = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    sh.adjustments[0] = 0.5
    sh.fill.solid()
    sh.fill.fore_color.rgb = fill
    if fill in (C_WHITE, C_SUNKEN):
        sh.line.color.rgb = C_LINE
        sh.line.width = Pt(0.8)
    else:
        sh.line.fill.background()
    sh.shadow.inherit = False
    tf = sh.text_frame
    tf.word_wrap = False
    tf.margin_left = Inches(0.08)
    tf.margin_right = Inches(0.08)
    tf.margin_top = Inches(0.02)
    tf.margin_bottom = Inches(0.02)
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = text
    r.font.name = font_face
    r.font.size = Pt(font_size)
    r.font.bold = bold
    r.font.color.rgb = text_color
    return tag_shape(sh)


def add_tb(
    slide,
    x,
    y,
    w,
    h,
    text,
    size=14,
    color=C_INK,
    bold=False,
    italic=False,
    align=PP_ALIGN.LEFT,
    font_name="Calibri",
    line_spacing=1.18,
    valign=MSO_ANCHOR.TOP,
):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0)
    tf.margin_right = Inches(0)
    tf.margin_top = Inches(0)
    tf.margin_bottom = Inches(0)
    tf.vertical_anchor = valign
    for idx, line in enumerate(str(text).split("\n")):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.alignment = align
        p.line_spacing = line_spacing
        r = p.add_run()
        r.text = line
        r.font.name = font_name
        r.font.size = Pt(size)
        r.font.bold = bold
        r.font.italic = italic
        r.font.color.rgb = color
    return tag_shape(tb)


def add_bullets(slide, x, y, w, h, items, font_name="Calibri", size=13.0, color=C_INK2, space_after=6, line_spacing=1.16):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0)
    tf.margin_right = Inches(0)
    tf.margin_top = Inches(0)
    tf.margin_bottom = Inches(0)
    for idx, item in enumerate(items):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.alignment = PP_ALIGN.LEFT
        p.space_after = Pt(space_after)
        p.line_spacing = line_spacing
        if isinstance(item, (list, tuple)) and len(item) >= 2:
            lead, body = str(item[0]), str(item[1])
            r1 = p.add_run()
            r1.text = f"\u2022 {lead} "
            r1.font.name = font_name
            r1.font.size = Pt(size)
            r1.font.bold = True
            r1.font.color.rgb = C_INK
            r2 = p.add_run()
            r2.text = body
            r2.font.name = font_name
            r2.font.size = Pt(size)
            r2.font.color.rgb = color
        else:
            r = p.add_run()
            r.text = f"\u2022 {item}"
            r.font.name = font_name
            r.font.size = Pt(size)
            r.font.color.rgb = color
    return tag_shape(tb)


def add_fitted_pic(slide, img_path: Path, box_x, box_y, box_w, box_h, cache_dir: Path):
    if not img_path.exists():
        add_card(slide, box_x, box_y, box_w, box_h, fill=C_SUNKEN, border=C_LINE)
        return add_tb(
            slide,
            box_x + 0.2,
            box_y + 0.2,
            box_w - 0.4,
            box_h - 0.4,
            f"[Gambar tidak ditemukan: {img_path.name}]",
            size=12,
            color=C_BAD,
            align=PP_ALIGN.CENTER,
            valign=MSO_ANCHOR.MIDDLE,
        )

    # Convert WebP/RGBA to clean RGB JPG in cache so PowerPoint embeds reliably
    ext = img_path.suffix.lower()
    use_path = img_path
    if ext not in (".jpg", ".jpeg", ".png"):
        cache_dir.mkdir(parents=True, exist_ok=True)
        converted = cache_dir / f"{img_path.stem}.jpg"
        with Image.open(img_path) as im:
            im.convert("RGB").save(converted, quality=92)
        use_path = converted

    with Image.open(use_path) as im:
        iw, ih = im.size
    ratio = iw / ih if ih else 1.5
    box_ratio = box_w / box_h
    if ratio > box_ratio:
        w = box_w
        h = box_w / ratio
    else:
        h = box_h
        w = box_h * ratio
    px = box_x + (box_w - w) / 2.0
    py = box_y + (box_h - h) / 2.0
    sh = slide.shapes.add_picture(str(use_path), Inches(px), Inches(py), width=Inches(w), height=Inches(h))
    return tag_shape(sh)


def add_header_and_footer(slide, spec_s: dict, idx: int, total: int, pal: dict, font_head: str, font_body: str, footer_left: str) -> None:
    set_anim(0, 0, "FADE")
    kicker = spec_s.get("kicker", "")
    if kicker:
        pw = min(4.2, max(1.6, len(kicker) * 0.11 + 0.45))
        add_pill(
            slide,
            0.65,
            0.42,
            pw,
            0.30,
            kicker.upper(),
            fill=hex_rgb(pal["primary_soft"]),
            text_color=hex_rgb(pal["primary"]),
            font_face=font_body,
            font_size=9.5,
            bold=True,
        )
    title_y = 0.80 if kicker else 0.48
    title_txt = str(spec_s.get("title", "")).rstrip(".")
    add_tb(slide, 0.65, title_y, 12.0, 0.62, title_txt, size=24, color=C_INK, bold=True, font_name=font_head, line_spacing=1.12)

    subtitle = spec_s.get("subtitle", "")
    if subtitle:
        add_tb(slide, 0.65, title_y + 0.56, 12.0, 0.34, subtitle, size=12.5, color=C_INK2, font_name=font_body)

    set_anim(None)
    if footer_left:
        add_tb(slide, 0.65, 7.06, 8.5, 0.28, footer_left, size=9.5, color=C_INK3, font_name=font_body)
    add_tb(slide, 11.4, 7.06, 1.28, 0.28, f"{idx} / {total}", size=9.5, color=C_INK3, bold=True, align=PP_ALIGN.RIGHT, font_name=font_body)


def tone_colors(tone: str, pal: dict) -> tuple[RGBColor, RGBColor]:
    if tone == "ok":
        return C_OK, C_OK_SOFT
    if tone == "warn":
        return C_WARN, C_WARN_SOFT
    if tone == "bad":
        return C_BAD, C_BAD_SOFT
    if tone == "accent":
        return hex_rgb(pal["accent"]), hex_rgb(pal["accent_soft"])
    return hex_rgb(pal["primary"]), hex_rgb(pal["primary_soft"])


def resolve_asset(raw: str, spec_dir: Path) -> Path:
    p = Path(raw)
    return p if p.is_absolute() else (spec_dir / p).resolve()


def build_deck(
    spec_path: Path,
    out_path: Path,
    transition_override: str | None = None,
    animate_override: bool | None = None,
) -> None:
    spec = json.loads(spec_path.read_text(encoding="utf-8"))
    spec_dir = spec_path.parent
    cache_dir = out_path.parent / ".tmp_pptx_cache"

    theme_val = spec.get("theme", "ocean-slate")
    if isinstance(theme_val, dict):
        pal = {
            "primary": theme_val.get("primary", "1F4E8C").lstrip("#"),
            "primary_soft": theme_val.get("primary_soft", "E5EEFB").lstrip("#"),
            "accent": theme_val.get("accent", "0F766E").lstrip("#"),
            "accent_soft": theme_val.get("accent_soft", "E0F2F1").lstrip("#"),
            "glow1": tuple(theme_val.get("glow1", [31, 78, 140])),
            "glow2": tuple(theme_val.get("glow2", [15, 118, 110])),
        }
    else:
        pal = PALETTES.get(str(theme_val), PALETTES["ocean-slate"])

    font_head = spec.get("head_font", "Calibri")
    font_body = spec.get("body_font", "Calibri")
    footer_left = spec.get("footer_left", spec.get("title", ""))

    deck_animate = bool(spec.get("animate", True)) if animate_override is None else animate_override
    deck_transition = transition_override or spec.get("transition", "fade" if deck_animate else "none")
    deck_tr_dir = spec.get("transition_dir", "l")
    deck_tr_dur = float(spec.get("transition_duration", 0.45))
    deck_anim_style = spec.get("animation_style")

    _ANIM["seq"] = 0
    _ANIM["step"] = None

    bg_hero = generate_ambient_bg(cache_dir / "bg_hero.jpg", pal["glow1"], pal["glow2"], hero=True)
    bg_light = generate_ambient_bg(cache_dir / "bg_light.jpg", pal["glow1"], pal["glow2"], hero=False)

    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank_layout = prs.slide_layouts[6]

    slides_spec = spec.get("slides", [])
    total_slides = len(slides_spec)
    slide_motion_cfgs: list[dict] = []

    for s_idx, s in enumerate(slides_spec, 1):
        slide = prs.slides.add_slide(blank_layout)
        stype = s.get("type", "two_column")
        s_animate = bool(s.get("animate", deck_animate)) if animate_override is None else animate_override
        _ANIM["enabled"] = s_animate
        _ANIM["default_kind"] = s.get("animation_style", deck_anim_style)
        _ANIM["step"] = None
        slide_motion_cfgs.append(
            {
                "transition": s.get("transition", deck_transition),
                "dir": s.get("transition_dir", deck_tr_dir),
                "duration": float(s.get("transition_duration", deck_tr_dur)),
                "animate": s_animate,
                "anim_style": s.get("animation_style", deck_anim_style),
            }
        )
        notes_txt = s.get("notes", "")
        if notes_txt:
            slide.notes_slide.notes_text_frame.text = notes_txt

        if stype == "cover":
            add_bg(slide, bg_hero)
            set_anim(0, 0, "FLOAT")
            pill_txt = s.get("pill", "PRESENTASI")
            pw = min(4.8, max(1.8, len(pill_txt) * 0.11 + 0.5))
            add_pill(
                slide,
                0.85,
                1.05,
                pw,
                0.38,
                pill_txt.upper(),
                fill=hex_rgb(pal["primary_soft"]),
                text_color=hex_rgb(pal["primary"]),
                font_face=font_body,
                font_size=11,
            )
            raw_logo = s.get("logo_path")
            if str(raw_logo or "").strip().lower() in ("uny", "auto") or (
                raw_logo is None and str(spec.get("mode", "")).strip().lower() in ("uny", "academic-uny")
            ):
                lp = Path(__file__).resolve().parent.parent / "assets" / "logo_uny.png"
                if lp.exists():
                    add_fitted_pic(slide, lp, 11.4, 0.72, 1.25, 1.25, cache_dir)
            elif raw_logo and str(raw_logo).strip().lower() not in ("none", "false"):
                lp = resolve_asset(str(raw_logo), spec_dir)
                add_fitted_pic(slide, lp, 11.4, 0.72, 1.25, 1.25, cache_dir)

            add_tb(slide, 0.85, 1.65, 10.6, 1.9, str(s.get("title", "")).rstrip("."), size=38, color=C_INK, bold=True, font_name=font_head, line_spacing=1.12)
            if s.get("subtitle"):
                add_tb(slide, 0.85, 3.65, 10.4, 0.95, s["subtitle"], size=17, color=C_INK2, font_name=font_body, line_spacing=1.25)

            meta_lines = s.get("meta", [])
            if meta_lines:
                set_anim(0, 120, "FADE")
                add_card(slide, 0.85, 5.15, 11.6, 1.45, fill=C_WHITE, border=C_LINE, radius=0.08)
                add_tb(
                    slide,
                    1.15,
                    5.33,
                    11.0,
                    1.1,
                    "\n".join(str(m) for m in meta_lines),
                    size=13.5,
                    color=C_INK2,
                    font_name=font_body,
                    line_spacing=1.32,
                    valign=MSO_ANCHOR.MIDDLE,
                )
            continue

        if stype == "section":
            add_bg(slide, bg_hero)
            set_anim(0, 0, "FLOAT")
            num_txt = str(s.get("number", f"{s_idx:02d}"))
            add_pill(
                slide,
                0.85,
                2.05,
                1.1,
                0.42,
                num_txt,
                fill=hex_rgb(pal["primary"]),
                text_color=C_WHITE,
                font_face=font_head,
                font_size=14,
            )
            add_tb(slide, 0.85, 2.70, 11.4, 1.4, str(s.get("title", "")).rstrip("."), size=36, color=C_INK, bold=True, font_name=font_head)
            if s.get("subtitle"):
                add_tb(slide, 0.85, 4.15, 10.8, 0.9, s["subtitle"], size=16.5, color=C_INK2, font_name=font_body)
            set_anim(None)
            add_tb(slide, 11.4, 7.06, 1.28, 0.28, f"{s_idx} / {total_slides}", size=9.5, color=C_INK3, bold=True, align=PP_ALIGN.RIGHT, font_name=font_body)
            continue

        # Standard content slides share clean Light Studio bg + header + footer
        add_bg(slide, bg_light)
        add_header_and_footer(slide, s, s_idx, total_slides, pal, font_head, font_body, footer_left)
        top_y = 1.85 if s.get("subtitle") else 1.55

        if stype == "kpi_cards":
            cards = s.get("cards", [])[:4]
            n = max(1, len(cards))
            gap = 0.28
            cw = (12.03 - gap * (n - 1)) / n
            for i, c in enumerate(cards):
                set_anim(1, i * 80, "FLOAT")
                cx = 0.65 + i * (cw + gap)
                fg, soft = tone_colors(c.get("tone", "primary"), pal)
                add_card(slide, cx, top_y, cw, 2.05, fill=C_WHITE, border=C_LINE, radius=0.07)
                add_pill(slide, cx + 0.22, top_y + 0.20, min(cw - 0.44, 2.1), 0.28, str(c.get("tag", "METRIK")).upper(), fill=soft, text_color=fg, font_face=font_body, font_size=9.5)
                add_tb(slide, cx + 0.22, top_y + 0.62, cw - 0.44, 0.72, str(c.get("value", "")), size=34, color=fg, bold=True, font_name=font_head)
                add_tb(slide, cx + 0.22, top_y + 1.38, cw - 0.44, 0.52, str(c.get("label", "")), size=12.5, color=C_INK2, font_name=font_body)

            bullets = s.get("bullets", [])
            if bullets:
                set_anim(2, 0, "FLOAT")
                by = top_y + 2.30
                bh = 6.85 - by
                add_card(slide, 0.65, by, 12.03, bh, fill=C_SUNKEN, border=C_LINE_SOFT, radius=0.06)
                if s.get("takeaway_title"):
                    add_tb(slide, 0.92, by + 0.20, 11.4, 0.34, s["takeaway_title"], size=15, color=C_INK, bold=True, font_name=font_head)
                    add_bullets(slide, 0.92, by + 0.60, 11.4, bh - 0.78, bullets, font_name=font_body, size=13.5)
                else:
                    add_bullets(slide, 0.92, by + 0.25, 11.4, bh - 0.45, bullets, font_name=font_body, size=13.5)

        elif stype == "two_column":
            cols = [s.get("left", {}), s.get("right", {})]
            gap = 0.35
            cw = (12.03 - gap) / 2.0
            bh = 6.82 - top_y
            for i, col in enumerate(cols):
                set_anim(i + 1, 0, "FLOAT")
                cx = 0.65 + i * (cw + gap)
                fg, soft = tone_colors(col.get("tone", "primary" if i == 0 else "accent"), pal)
                add_card(slide, cx, top_y, cw, bh, fill=C_WHITE, border=C_LINE, radius=0.06)
                if col.get("badge"):
                    add_pill(slide, cx + 0.26, top_y + 0.24, min(cw - 0.52, 2.6), 0.30, col["badge"].upper(), fill=soft, text_color=fg, font_face=font_body, font_size=9.5)
                htitle_y = top_y + (0.66 if col.get("badge") else 0.26)
                if col.get("heading"):
                    add_tb(slide, cx + 0.26, htitle_y, cw - 0.52, 0.40, col["heading"], size=16.5, color=C_INK, bold=True, font_name=font_head)
                body_y = htitle_y + (0.48 if col.get("heading") else 0.05)
                if col.get("image"):
                    ip = resolve_asset(col["image"], spec_dir)
                    add_fitted_pic(slide, ip, cx + 0.26, body_y, cw - 0.52, bh - (body_y - top_y) - 0.26, cache_dir)
                elif col.get("bullets"):
                    add_bullets(slide, cx + 0.26, body_y, cw - 0.52, bh - (body_y - top_y) - 0.26, col["bullets"], font_name=font_body, size=13.5)
                elif col.get("text"):
                    add_tb(slide, cx + 0.26, body_y, cw - 0.52, bh - (body_y - top_y) - 0.26, col["text"], size=13.5, color=C_INK2, font_name=font_body, line_spacing=1.28)

        elif stype == "process_steps":
            steps = s.get("steps", [])[:4]
            n = max(1, len(steps))
            gap = 0.26
            cw = (12.03 - gap * (n - 1)) / n
            bh = 4.95 if not s.get("subtitle") else 4.65
            for i, st in enumerate(steps):
                set_anim(i + 1, 0, "FLOAT")
                cx = 0.65 + i * (cw + gap)
                fg, soft = tone_colors(st.get("tone", "primary"), pal)
                add_card(slide, cx, top_y, cw, bh, fill=C_WHITE, border=C_LINE, radius=0.06)
                add_pill(slide, cx + 0.24, top_y + 0.24, 1.35, 0.32, st.get("step", f"TAHAP {i + 1}"), fill=soft, text_color=fg, font_face=font_body, font_size=10)
                add_tb(slide, cx + 0.24, top_y + 0.72, cw - 0.48, 0.58, st.get("heading", ""), size=16, color=C_INK, bold=True, font_name=font_head)
                if st.get("bullets"):
                    add_bullets(slide, cx + 0.24, top_y + 1.38, cw - 0.48, bh - 1.62, st["bullets"], font_name=font_body, size=12.5)
                elif st.get("text"):
                    add_tb(slide, cx + 0.24, top_y + 1.38, cw - 0.48, bh - 1.62, st["text"], size=13, color=C_INK2, font_name=font_body, line_spacing=1.25)

        elif stype == "chart_commentary":
            chart_spec = s.get("chart", {})
            set_anim(1, 0, "FLOAT")
            ch_h = 6.80 - top_y
            add_card(slide, 0.65, top_y, 7.35, ch_h, fill=C_WHITE, border=C_LINE, radius=0.06)

            cdata = CategoryChartData()
            cdata.categories = chart_spec.get("categories", [])
            for ser in chart_spec.get("series", []):
                cdata.add_series(ser.get("name", "Series"), ser.get("values", []))

            kind_map = {
                "column": XL_CHART_TYPE.COLUMN_CLUSTERED,
                "bar": XL_CHART_TYPE.BAR_CLUSTERED,
                "line": XL_CHART_TYPE.LINE_MARKERS,
            }
            xl_type = kind_map.get(chart_spec.get("kind", "column"), XL_CHART_TYPE.COLUMN_CLUSTERED)
            chart_frame = tag_shape(slide.shapes.add_chart(xl_type, Inches(0.85), Inches(top_y + 0.22), Inches(6.95), Inches(ch_h - 0.42), cdata))
            chart = chart_frame.chart
            chart.has_legend = len(chart_spec.get("series", [])) > 1
            if chart_spec.get("title"):
                chart.has_title = True
                chart.chart_title.text_frame.text = chart_spec["title"]
                for r in chart.chart_title.text_frame.paragraphs[0].runs:
                    r.font.name = font_head
                    r.font.size = Pt(13)
                    r.font.bold = True
                    r.font.color.rgb = C_INK
            else:
                chart.has_title = False

            plot = chart.plots[0]
            plot.has_data_labels = True
            plot.data_labels.font.name = font_body
            plot.data_labels.font.size = Pt(10.5)
            plot.data_labels.font.color.rgb = C_INK
            if chart_spec.get("kind", "column") != "line":
                plot.data_labels.position = XL_LABEL_POSITION.OUTSIDE_END

            series_colors = [hex_rgb(pal["primary"]), hex_rgb(pal["accent"]), C_INK3]
            for s_i, ser in enumerate(plot.series):
                col = series_colors[s_i % len(series_colors)]
                if chart_spec.get("kind") == "line":
                    ser.format.line.color.rgb = col
                    ser.format.line.width = Pt(2.25)
                else:
                    ser.format.fill.solid()
                    ser.format.fill.fore_color.rgb = col

            for ax in (chart.category_axis, chart.value_axis):
                ax.tick_labels.font.name = font_body
                ax.tick_labels.font.size = Pt(10.5)
                ax.tick_labels.font.color.rgb = C_INK2
                ax.major_tick_mark = XL_TICK_MARK.NONE

            set_anim(2, 0, "FLOAT")
            add_card(slide, 8.28, top_y, 4.40, ch_h, fill=C_SUNKEN, border=C_LINE_SOFT, radius=0.06)
            add_tb(slide, 8.54, top_y + 0.26, 3.88, 0.40, s.get("commentary_title", "Interpretasi Data"), size=16.5, color=C_INK, bold=True, font_name=font_head)
            add_bullets(slide, 8.54, top_y + 0.78, 3.88, ch_h - 1.04, s.get("bullets", []), font_name=font_body, size=13)

        elif stype == "image_showcase":
            images = s.get("images", [])[:2]
            bh = 6.80 - top_y
            set_anim(1, 0, "FLOAT")
            if len(images) == 1:
                img_item = images[0]
                add_card(slide, 0.65, top_y, 7.65, bh, fill=C_WHITE, border=C_LINE, radius=0.05)
                add_fitted_pic(slide, resolve_asset(img_item["path"], spec_dir), 0.83, top_y + 0.18, 7.29, bh - 0.68, cache_dir)
                if img_item.get("caption"):
                    add_tb(slide, 0.83, top_y + bh - 0.42, 7.29, 0.30, img_item["caption"], size=10.5, color=C_INK3, italic=True, align=PP_ALIGN.CENTER, font_name=font_body)
                set_anim(2, 0, "FLOAT")
                add_card(slide, 8.55, top_y, 4.13, bh, fill=C_SUNKEN, border=C_LINE_SOFT, radius=0.06)
                add_tb(slide, 8.80, top_y + 0.26, 3.63, 0.40, s.get("analysis_title", "Analisis Bukti"), size=16.5, color=C_INK, bold=True, font_name=font_head)
                if s.get("bullets"):
                    add_bullets(slide, 8.80, top_y + 0.78, 3.63, bh - 1.04, s["bullets"], font_name=font_body, size=13)
                elif s.get("text"):
                    add_tb(slide, 8.80, top_y + 0.78, 3.63, bh - 1.04, s["text"], size=13.5, color=C_INK2, font_name=font_body, line_spacing=1.26)
            else:
                gap = 0.35
                cw = (12.03 - gap) / 2.0
                pic_h = bh - (1.25 if s.get("bullets") else 0.0)
                for i, img_item in enumerate(images):
                    set_anim(i + 1, 0, "FLOAT")
                    cx = 0.65 + i * (cw + gap)
                    add_card(slide, cx, top_y, cw, pic_h, fill=C_WHITE, border=C_LINE, radius=0.05)
                    add_fitted_pic(slide, resolve_asset(img_item["path"], spec_dir), cx + 0.18, top_y + 0.16, cw - 0.36, pic_h - 0.62, cache_dir)
                    if img_item.get("caption"):
                        add_tb(slide, cx + 0.18, top_y + pic_h - 0.40, cw - 0.36, 0.30, img_item["caption"], size=10.5, color=C_INK3, italic=True, align=PP_ALIGN.CENTER, font_name=font_body)
                if s.get("bullets"):
                    set_anim(len(images) + 1, 0, "FLOAT")
                    add_card(slide, 0.65, top_y + pic_h + 0.18, 12.03, 1.05, fill=C_SUNKEN, border=C_LINE_SOFT, radius=0.06)
                    add_bullets(slide, 0.90, top_y + pic_h + 0.28, 11.5, 0.88, s["bullets"], font_name=font_body, size=12.5, space_after=3)

        elif stype == "table":
            headers = s.get("headers", [])
            rows = s.get("rows", [])
            n_rows = 1 + len(rows)
            n_cols = max(1, len(headers))
            avail_h = 6.65 - top_y - (0.95 if s.get("takeaway") else 0.0)
            row_h = min(0.55, avail_h / max(1, n_rows))
            set_anim(1, 0, "FLOAT")
            tbl_shape = tag_shape(slide.shapes.add_table(n_rows, n_cols, Inches(0.65), Inches(top_y), Inches(12.03), Inches(row_h * n_rows)))
            tbl = tbl_shape.table
            col_w = Inches(12.03 / n_cols)
            for c_i in range(n_cols):
                tbl.columns[c_i].width = col_w

            all_rows = [headers] + rows
            for r_i, r_vals in enumerate(all_rows):
                is_hdr = r_i == 0
                for c_i in range(n_cols):
                    cell = tbl.cell(r_i, c_i)
                    cell.vertical_anchor = MSO_ANCHOR.MIDDLE
                    cell.fill.solid()
                    cell.fill.fore_color.rgb = hex_rgb(pal["primary"]) if is_hdr else (C_SUNKEN if r_i % 2 == 0 else C_WHITE)
                    p = cell.text_frame.paragraphs[0]
                    p.alignment = PP_ALIGN.CENTER if (is_hdr or c_i == 0) else PP_ALIGN.LEFT
                    run = p.add_run()
                    run.text = str(r_vals[c_i]) if c_i < len(r_vals) else ""
                    run.font.name = font_body
                    run.font.size = Pt(12 if is_hdr else 11.5)
                    run.font.bold = is_hdr or (c_i == 0)
                    run.font.color.rgb = C_WHITE if is_hdr else C_INK

            if s.get("takeaway"):
                set_anim(2, 0, "FLOAT")
                ty = top_y + row_h * n_rows + 0.22
                add_card(slide, 0.65, ty, 12.03, 0.72, fill=hex_rgb(pal["primary_soft"]), border=C_LINE_SOFT, radius=0.06)
                add_tb(slide, 0.90, ty + 0.14, 11.5, 0.44, s["takeaway"], size=13, color=hex_rgb(pal["primary"]), bold=True, font_name=font_body, valign=MSO_ANCHOR.MIDDLE)

        elif stype == "closing":
            set_anim(1, 0, "FLOAT")
            items = s.get("bullets", [])
            add_card(slide, 0.65, top_y, 7.65, 4.75, fill=C_WHITE, border=C_LINE, radius=0.06)
            add_tb(slide, 0.95, top_y + 0.28, 7.05, 0.42, s.get("summary_title", "Kesimpulan & Tindak Lanjut"), size=18, color=C_INK, bold=True, font_name=font_head)
            add_bullets(slide, 0.95, top_y + 0.85, 7.05, 3.65, items, font_name=font_body, size=14)

            set_anim(2, 0, "FLOAT")
            add_card(slide, 8.58, top_y, 4.10, 4.75, fill=hex_rgb(pal["primary"]), border=None, radius=0.06)
            add_tb(slide, 8.88, top_y + 0.32, 3.50, 0.42, s.get("cta_title", "Kontak & Repositori"), size=17, color=C_WHITE, bold=True, font_name=font_head)
            cta_lines = "\n".join(str(x) for x in s.get("cta_lines", ["Terima kasih atas perhatiannya."]))
            add_tb(slide, 8.88, top_y + 0.92, 3.50, 3.45, cta_lines, size=13.5, color=C_WHITE, font_name=font_body, line_spacing=1.35)

    tr_applied = 0
    anim_applied = 0
    for slide, mcfg in zip(prs.slides, slide_motion_cfgs):
        if apply_slide_transition_ooxml is not None and mcfg["transition"] != "none":
            if apply_slide_transition_ooxml(slide, kind=mcfg["transition"], direction=mcfg["dir"], duration_s=mcfg["duration"]):
                tr_applied += 1
        if apply_slide_animations_ooxml is not None and mcfg["animate"]:
            anim_applied += apply_slide_animations_ooxml(slide, override_kind=mcfg["anim_style"])

    out_path.parent.mkdir(parents=True, exist_ok=True)
    prs.save(out_path)
    print(
        f"[OK] PPTX generated: {out_path} ({total_slides} slides, "
        f"{tr_applied} transitions, {anim_applied} staged animations, "
        f"{out_path.stat().st_size / 1024:.1f} KB)"
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="Build Light Studio Minimalist PPTX from JSON spec")
    parser.add_argument("--spec", required=True, help="Path to deck_spec.json")
    parser.add_argument("--output", required=True, help="Output .pptx file path")
    parser.add_argument(
        "--transition",
        default=None,
        choices=["fade", "push", "wipe", "cover", "pull", "split", "cut", "morph", "none"],
        help="Override global slide transition preset",
    )
    anim_grp = parser.add_mutually_exclusive_group()
    anim_grp.add_argument("--animate", dest="animate", action="store_true", help="Enable staged entrance animations")
    anim_grp.add_argument("--no-animate", dest="animate", action="store_false", help="Disable staged entrance animations")
    parser.set_defaults(animate=None)
    args = parser.parse_args()
    build_deck(
        Path(args.spec).resolve(),
        Path(args.output).resolve(),
        transition_override=args.transition,
        animate_override=args.animate,
    )


if __name__ == "__main__":
    main()
