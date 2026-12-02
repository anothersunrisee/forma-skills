"""Publication-Grade ISO 5807 300-DPI Flowchart Renderer (Pillow, 2x Supersampled).

Supports authentic flowchart geometry (not just rounded cards):
- terminator : Stadium / Pill shape (Start / End)
- process    : Crisp Flowchart Rectangle (Process / Activity step)
- decision   : True Diamond / Rhombus with Ya (down) & Tidak loop-back arrows
- io / data  : Parallelogram (Input / Output data)
- document   : Document block with smooth wavy bottom edge
- database   : Cylinder storage symbol
- subprocess : Predefined Process rectangle with double vertical side bars
- split_row  : Side-by-side branch nodes (each supporting any node shape above)

Can be imported (`render_flowchart_spec`) or invoked via CLI:
    python render_flowchart.py --spec flowchart.json --output diagram.png
"""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

SCALE = 2  # Render at 2x resolution and downsample via LANCZOS for crisp diagonals/curves

TONES = {
    "blue": ("#E4ECFB", "#2659C7", "#1D4396"),
    "purple": ("#ECE7FA", "#5A3EA3", "#462D85"),
    "amber": ("#FBEEDD", "#8A4A0E", "#743C09"),
    "green": ("#E2F4E8", "#1E6B3E", "#16522F"),
    "red": ("#FBE6E6", "#A12F2F", "#861F1F"),
    "slate": ("#F2F4F7", "#334155", "#0F172A"),
    "teal": ("#E0F2F1", "#0F766E", "#115E59"),
}

SHAPE_ALIASES = {
    "terminator": "terminator",
    "start": "terminator",
    "end": "terminator",
    "start_end": "terminator",
    "oval": "terminator",
    "pill": "terminator",
    "process": "process",
    "single": "process",
    "step": "process",
    "rect": "process",
    "box": "process",
    "decision": "decision",
    "diamond": "decision",
    "branch": "decision",
    "io": "io",
    "data": "io",
    "input": "io",
    "output": "io",
    "parallelogram": "io",
    "document": "document",
    "doc": "document",
    "report": "document",
    "database": "database",
    "db": "database",
    "storage": "database",
    "cylinder": "database",
    "subprocess": "subprocess",
    "predefined": "subprocess",
    "subroutine": "subprocess",
    "card": "card",
}


def normalize_shape(node: dict, default: str = "process") -> str:
    raw = str(node.get("shape") or node.get("type") or default).strip().lower()
    return SHAPE_ALIASES.get(raw, default)


def load_font(size: int, bold: bool = False):
    candidates = (
        [
            r"C:\Windows\Fonts\segoeuib.ttf",
            r"C:\Windows\Fonts\arialbd.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
            "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
        ]
        if bold
        else [
            r"C:\Windows\Fonts\segoeui.ttf",
            r"C:\Windows\Fonts\arial.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
            "/System/Library/Fonts/Supplemental/Arial.ttf",
        ]
    )
    for c in candidates:
        if Path(c).exists():
            return ImageFont.truetype(c, size)
    return ImageFont.load_default()


def wrap_lines(draw: ImageDraw.ImageDraw, text: str, font, max_w: int) -> list[str]:
    lines: list[str] = []
    for raw in str(text).split("\n"):
        words = raw.split()
        if not words:
            lines.append("")
            continue
        cur = words[0]
        for w in words[1:]:
            test = f"{cur} {w}"
            if draw.textlength(test, font=font) <= max_w:
                cur = test
            else:
                lines.append(cur)
                cur = w
        lines.append(cur)
    return lines


def _body_list(node: dict) -> list[str]:
    body = node.get("body", [])
    if isinstance(body, str):
        return [body] if body.strip() else []
    return [str(x) for x in body if str(x).strip()]


def measure_shape_dims(
    draw: ImageDraw.ImageDraw,
    shape: str,
    node: dict,
    max_w: int,
    font_t,
    font_b,
) -> tuple[int, int]:
    """Return (width, height) in scaled pixel coordinates."""
    s = SCALE
    title = str(node.get("title", "")).strip()
    body = _body_list(node)
    question = str(node.get("question", "")).strip()

    if shape == "terminator":
        target_w = min(max_w, 860 * s) if not body else min(max_w, 1020 * s)
        pad_x = 48 * s
        inner_w = target_w - 2 * pad_x
        t_lines = wrap_lines(draw, title, font_t, inner_w) if title else []
        b_lines: list[str] = []
        for item in body:
            b_lines.extend(wrap_lines(draw, item, font_b, inner_w))
        h = max(84 * s, 22 * s + len(t_lines) * 32 * s + (8 * s if b_lines and t_lines else 0) + len(b_lines) * 28 * s + 22 * s)
        return target_w, h

    if shape == "decision":
        text_w = 430 * s
        t_lines = wrap_lines(draw, title or "KEPUTUSAN", font_t, text_w)
        q_lines = wrap_lines(draw, question or " ".join(body), font_b, text_w) if (question or body) else []
        inner_h = len(t_lines) * 32 * s + (10 * s if q_lines else 0) + len(q_lines) * 28 * s + 24 * s
        # For a diamond, inscribed box of width W needs height H >= inner_h / (1 - W/D_w)
        d_w = min(max_w, 900 * s)
        ratio = max(0.32, 1.0 - (text_w / d_w))
        d_h = max(210 * s, int(inner_h / ratio) + 18 * s)
        return d_w, d_h

    if shape == "io":
        skew = 44 * s
        inner_w = max_w - 2 * skew - 36 * s
        t_lines = wrap_lines(draw, title, font_t, inner_w) if title else []
        b_lines = []
        for item in body:
            b_lines.extend(wrap_lines(draw, item, font_b, inner_w))
        h = max(108 * s, 22 * s + len(t_lines) * 34 * s + (8 * s if b_lines and t_lines else 0) + len(b_lines) * 28 * s + 20 * s)
        return max_w, h

    if shape == "database":
        inner_w = max_w - 48 * s
        t_lines = wrap_lines(draw, title, font_t, inner_w) if title else []
        b_lines = []
        for item in body:
            b_lines.extend(wrap_lines(draw, item, font_b, inner_w))
        rim_h = 34 * s
        h = max(136 * s, rim_h + 26 * s + len(t_lines) * 34 * s + (8 * s if b_lines and t_lines else 0) + len(b_lines) * 28 * s + 26 * s)
        return max_w, h

    if shape == "document":
        inner_w = max_w - 48 * s
        t_lines = wrap_lines(draw, title, font_t, inner_w) if title else []
        b_lines = []
        for item in body:
            b_lines.extend(wrap_lines(draw, item, font_b, inner_w))
        wave_pad = 28 * s
        h = max(124 * s, 22 * s + len(t_lines) * 34 * s + (8 * s if b_lines and t_lines else 0) + len(b_lines) * 28 * s + wave_pad + 14 * s)
        return max_w, h

    # process, subprocess, card
    extra_pad = 44 * s if shape == "subprocess" else 0
    inner_w = max_w - 48 * s - extra_pad
    t_lines = wrap_lines(draw, title, font_t, inner_w) if title else []
    b_lines = []
    for item in body:
        b_lines.extend(wrap_lines(draw, item, font_b, inner_w))
    h = max(106 * s, 20 * s + len(t_lines) * 34 * s + (8 * s if b_lines and t_lines else 0) + len(b_lines) * 28 * s + 20 * s)
    return max_w, h


def _draw_centered_text_block(
    draw: ImageDraw.ImageDraw,
    cx: int,
    ym: int,
    max_w: int,
    title: str,
    lines: list[str],
    title_col: str,
    font_t,
    font_b,
) -> None:
    s = SCALE
    t_lines = wrap_lines(draw, title, font_t, max_w) if title else []
    b_lines: list[str] = []
    for item in lines:
        b_lines.extend(wrap_lines(draw, item, font_b, max_w))

    t_h = len(t_lines) * 31 * s
    gap = (8 * s) if (t_lines and b_lines) else 0
    b_h = len(b_lines) * 27 * s
    total_h = t_h + gap + b_h
    cy = ym - total_h // 2

    for line in t_lines:
        draw.text((cx, cy + 15 * s), line, font=font_t, fill=title_col, anchor="mm")
        cy += 31 * s
    cy += gap
    for line in b_lines:
        draw.text((cx, cy + 13 * s), line, font=font_b, fill="#1E293B", anchor="mm")
        cy += 27 * s


def _draw_left_text_block(
    draw: ImageDraw.ImageDraw,
    x0: int,
    y0: int,
    w: int,
    title: str,
    body_lines: list[str],
    title_col: str,
    font_t,
    font_b,
) -> None:
    s = SCALE
    ty = y0
    if title:
        for line in wrap_lines(draw, title, font_t, w):
            draw.text((x0, ty), line, font=font_t, fill=title_col)
            ty += 34 * s
        if body_lines:
            ty += 6 * s
    for item in body_lines:
        for line in wrap_lines(draw, item, font_b, w):
            draw.text((x0, ty), line, font=font_b, fill="#1E293B")
            ty += 28 * s


def draw_flowchart_shape(
    draw: ImageDraw.ImageDraw,
    shape: str,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    node: dict,
    font_t,
    font_b,
) -> tuple[int, int, int, int]:
    """Draw an ISO 5807 flowchart shape and return (top_y, bottom_y_conn, left_x_conn, right_x_conn)."""
    s = SCALE
    tone = node.get("tone", "red" if shape == "decision" else "blue")
    fill, border, title_col = TONES.get(tone, TONES["blue"])
    title = str(node.get("title", "")).strip()
    body = _body_list(node)
    cx = (x0 + x1) // 2
    ym = (y0 + y1) // 2
    stroke = 3 * s

    if shape == "terminator":
        radius = (y1 - y0) // 2
        draw.rounded_rectangle([x0, y0, x1, y1], radius=radius, fill=fill, outline=border, width=stroke)
        _draw_centered_text_block(draw, cx, ym, (x1 - x0) - 80 * s, title, body, title_col, font_t, font_b)
        return y0, y1, x0, x1

    if shape == "decision":
        fill_dec = node.get("fill", "#FFFFFF")
        if tone != "red":
            fill_dec = fill
        pts = [(cx, y0), (x1, ym), (cx, y1), (x0, ym)]
        draw.polygon(pts, fill=fill_dec)
        # Crisp polygon outline
        draw.line(pts + [pts[0]], fill=border, width=4 * s, joint="curve")
        question = str(node.get("question", "")).strip()
        lines = [question] if question else body
        _draw_centered_text_block(draw, cx, ym, int((x1 - x0) * 0.50), title or "KEPUTUSAN", lines, title_col, font_t, font_b)
        return y0, y1, x0, x1

    if shape == "io":
        skew = 44 * s
        pts = [(x0 + skew, y0), (x1, y0), (x1 - skew, y1), (x0, y1)]
        draw.polygon(pts, fill=fill)
        draw.line(pts + [pts[0]], fill=border, width=stroke, joint="curve")
        pad_x = skew + 22 * s
        _draw_left_text_block(draw, x0 + pad_x, y0 + 18 * s, (x1 - x0) - 2 * pad_x, title, body, title_col, font_t, font_b)
        return y0, y1, x0 + skew // 2, x1 - skew // 2

    if shape == "document":
        amp = 13 * s
        base_y = y1 - amp
        pts = [(x0, y0), (x1, y0), (x1, base_y)]
        steps = 48
        for k in range(steps + 1):
            t = k / steps
            px = int(round(x1 - t * (x1 - x0)))
            py = int(round(base_y + amp * math.sin(2.0 * math.pi * t)))
            pts.append((px, py))
        draw.polygon(pts, fill=fill)
        draw.line(pts + [pts[0]], fill=border, width=stroke, joint="curve")
        _draw_left_text_block(draw, x0 + 24 * s, y0 + 18 * s, (x1 - x0) - 48 * s, title, body, title_col, font_t, font_b)
        mid_bottom_y = int(round(base_y + amp * math.sin(math.pi)))
        return y0, mid_bottom_y, x0, x1

    if shape == "database":
        rim_h = 30 * s
        draw.ellipse([x0, y1 - rim_h, x1, y1], fill=fill)
        draw.rectangle([x0, y0 + rim_h // 2, x1, y1 - rim_h // 2], fill=fill)
        draw.arc([x0, y1 - rim_h, x1, y1], start=0, end=180, fill=border, width=stroke)
        draw.line([(x0, y0 + rim_h // 2), (x0, y1 - rim_h // 2)], fill=border, width=stroke)
        draw.line([(x1, y0 + rim_h // 2), (x1, y1 - rim_h // 2)], fill=border, width=stroke)
        draw.ellipse([x0, y0, x1, y0 + rim_h], fill=fill, outline=border, width=stroke)
        _draw_left_text_block(draw, x0 + 24 * s, y0 + rim_h + 10 * s, (x1 - x0) - 48 * s, title, body, title_col, font_t, font_b)
        return y0, y1, x0, x1

    if shape == "subprocess":
        draw.rectangle([x0, y0, x1, y1], fill=fill, outline=border, width=stroke)
        bar = 22 * s
        draw.line([(x0 + bar, y0), (x0 + bar, y1)], fill=border, width=stroke)
        draw.line([(x1 - bar, y0), (x1 - bar, y1)], fill=border, width=stroke)
        pad_x = bar + 20 * s
        _draw_left_text_block(draw, x0 + pad_x, y0 + 18 * s, (x1 - x0) - 2 * pad_x, title, body, title_col, font_t, font_b)
        return y0, y1, x0, x1

    if shape == "card":
        draw.rounded_rectangle([x0, y0, x1, y1], radius=18 * s, fill=fill, outline=border, width=stroke)
        _draw_left_text_block(draw, x0 + 24 * s, y0 + 18 * s, (x1 - x0) - 48 * s, title, body, title_col, font_t, font_b)
        return y0, y1, x0, x1

    # Default ISO Flowchart "process": Crisp rectangle (tiny 4px corner polish)
    draw.rounded_rectangle([x0, y0, x1, y1], radius=5 * s, fill=fill, outline=border, width=stroke)
    _draw_left_text_block(draw, x0 + 24 * s, y0 + 18 * s, (x1 - x0) - 48 * s, title, body, title_col, font_t, font_b)
    return y0, y1, x0, x1


def draw_arrow_down(draw: ImageDraw.ImageDraw, x: int, y0: int, y1: int, color: str = "#475569") -> None:
    s = SCALE
    draw.line([(x, y0), (x, y1 - 12 * s)], fill=color, width=4 * s)
    draw.polygon([(x - 10 * s, y1 - 15 * s), (x + 10 * s, y1 - 15 * s), (x, y1)], fill=color)


def render_flowchart_spec(spec: dict, out_path: Path) -> Path:
    s = SCALE
    W = 1600 * s
    nodes = spec.get("nodes", [])
    has_feedback = any(normalize_shape(n) == "decision" and n.get("loop_to") for n in nodes)

    font_head = load_font(28 * s, bold=True)
    font_t = load_font(22 * s, bold=True)
    font_b = load_font(18 * s, bold=False)
    font_pill = load_font(16 * s, bold=True)

    dummy = Image.new("RGB", (W, 400 * s), "#FFFFFF")
    d_draw = ImageDraw.Draw(dummy)

    left_x = 90 * s
    right_x = (1350 if has_feedback else 1510) * s
    center_x = (left_x + right_x) // 2
    full_w = right_x - left_x
    gap_y = 54 * s

    cur_y = (96 if spec.get("title") else 42) * s
    layout = []
    # id_centers[id] = (center_x, y_mid, right_conn_x)
    id_centers: dict[str, tuple[int, int, int]] = {}

    for node in nodes:
        ntype = str(node.get("type", "")).strip().lower()
        nid = str(node.get("id", len(layout) + 1))

        if ntype == "split_row":
            left = node.get("left", {})
            right = node.get("right", {})
            l_shape = normalize_shape(left, default="process")
            r_shape = normalize_shape(right, default="process")
            col_gap = 44 * s
            col_w = (full_w - col_gap) // 2
            _, hl = measure_shape_dims(d_draw, l_shape, left, col_w, font_t, font_b)
            _, hr = measure_shape_dims(d_draw, r_shape, right, col_w, font_t, font_b)
            h = max(hl, hr)
            layout.append(("split_row", cur_y, cur_y + h, col_w, col_gap, node))
            r_skew = (44 * s // 2) if r_shape == "io" else 0
            id_centers[nid] = (center_x, cur_y + h // 2, right_x - r_skew)
            cur_y += h + gap_y

        else:
            shape = normalize_shape(node, default="process")
            sw, sh = measure_shape_dims(d_draw, shape, node, full_w, font_t, font_b)
            sx0 = center_x - sw // 2
            sx1 = center_x + sw // 2
            extra_gap = 22 * s if shape == "decision" else 0
            layout.append(("shape", cur_y, cur_y + sh, sx0, sx1, (shape, node)))
            skew_adj = (44 * s // 2) if shape == "io" else 0
            id_centers[nid] = (center_x, cur_y + sh // 2, sx1 - skew_adj)
            cur_y += sh + gap_y + extra_gap

    H = max(440 * s, cur_y - gap_y + 44 * s)
    img = Image.new("RGB", (W, H), "#FFFFFF")
    draw = ImageDraw.Draw(img)

    if spec.get("title"):
        draw.text((W // 2, 28 * s), str(spec["title"]).upper(), font=font_head, fill="#0F172A", anchor="mt")

    for i, item in enumerate(layout):
        kind, y0, y1, arg1, arg2, payload = item
        is_last = i == len(layout) - 1
        next_y0 = layout[i + 1][1] if not is_last else None

        if kind == "split_row":
            col_w, col_gap = arg1, arg2
            l_cfg = payload.get("left", {})
            r_cfg = payload.get("right", {})
            l_shape = normalize_shape(l_cfg, default="process")
            r_shape = normalize_shape(r_cfg, default="process")
            lx0, lx1 = left_x, left_x + col_w
            rx0, rx1 = lx1 + col_gap, right_x
            _, l_bot, _, _ = draw_flowchart_shape(draw, l_shape, lx0, y0, lx1, y1, l_cfg, font_t, font_b)
            _, r_bot, _, _ = draw_flowchart_shape(draw, r_shape, rx0, y0, rx1, y1, r_cfg, font_t, font_b)
            if next_y0 is not None:
                mid_y = max(l_bot, r_bot) + 22 * s
                draw.line(
                    [((lx0 + lx1) // 2, l_bot), ((lx0 + lx1) // 2, mid_y), ((rx0 + rx1) // 2, mid_y), ((rx0 + rx1) // 2, r_bot)],
                    fill="#475569",
                    width=4 * s,
                )
                draw_arrow_down(draw, center_x, mid_y, next_y0 - 2 * s)

        else:
            shape, node = payload
            sx0, sx1 = arg1, arg2
            _, bot_y, _, r_edge = draw_flowchart_shape(draw, shape, sx0, y0, sx1, y1, node, font_t, font_b)

            if shape == "decision":
                loop_target = str(node.get("loop_to", ""))
                if loop_target and loop_target in id_centers:
                    _, tgt_y, tgt_rx = id_centers[loop_target]
                    loop_x = right_x + 125 * s
                    ymid = (y0 + y1) // 2
                    draw.line([(r_edge, ymid), (loop_x, ymid), (loop_x, tgt_y), (tgt_rx + 8 * s, tgt_y)], fill="#A12F2F", width=4 * s)
                    draw.polygon([(tgt_rx + 18 * s, tgt_y - 10 * s), (tgt_rx + 18 * s, tgt_y + 10 * s), (tgt_rx + 2 * s, tgt_y)], fill="#A12F2F")
                    lbl = str(node.get("fail_label", "Tidak / Revisi"))
                    pill_y = (ymid + tgt_y) // 2
                    pw = max(172 * s, int(draw.textlength(lbl, font=font_pill)) + 36 * s)
                    draw.rounded_rectangle([loop_x - pw // 2, pill_y - 21 * s, loop_x + pw // 2, pill_y + 21 * s], radius=10 * s, fill="#FBE6E6", outline="#A12F2F", width=2 * s)
                    draw.text((loop_x, pill_y), lbl, font=font_pill, fill="#861F1F", anchor="mm")

                if next_y0 is not None:
                    draw_arrow_down(draw, center_x, bot_y, next_y0 - 2 * s, color="#1E6B3E")
                    pass_lbl = str(node.get("pass_label", "Ya / Lanjut"))
                    pw = max(168 * s, int(draw.textlength(pass_lbl, font=font_pill)) + 34 * s)
                    py = (bot_y + next_y0) // 2
                    draw.rounded_rectangle([center_x + 18 * s, py - 18 * s, center_x + 18 * s + pw, py + 18 * s], radius=10 * s, fill="#E2F4E8", outline="#1E6B3E", width=2 * s)
                    draw.text((center_x + 18 * s + pw // 2, py), pass_lbl, font=font_pill, fill="#16522F", anchor="mm")

            elif next_y0 is not None:
                draw_arrow_down(draw, center_x, bot_y, next_y0 - 2 * s)

    final_img = img.resize((W // s, H // s), Image.Resampling.LANCZOS)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    final_img.save(out_path, dpi=(300, 300))
    return out_path


def main() -> None:
    parser = argparse.ArgumentParser(description="Render ISO 5807 300-DPI flowchart from JSON spec")
    parser.add_argument("--spec", required=True, help="Input JSON spec file")
    parser.add_argument("--output", required=True, help="Output PNG file")
    args = parser.parse_args()

    spec = json.loads(Path(args.spec).read_text(encoding="utf-8"))
    out = render_flowchart_spec(spec, Path(args.output).resolve())
    print(f"[OK] Flowchart rendered (300 DPI): {out}")


if __name__ == "__main__":
    main()
