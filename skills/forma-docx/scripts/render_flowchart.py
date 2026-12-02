"""Publication-Grade 300-DPI Flowchart & Architecture Diagram Renderer (Pillow).

Produces crisp, anti-slop academic and engineering diagrams (unlike cramped default Mermaid):
- Rounded semantic cards with pastel tints & crisp borders
- Side-by-side split rows with automatic converging arrows
- Decision gates with right-side feedback loops ("Tidak -> Revisi")

Can be imported (`render_flowchart_spec`) or invoked via CLI:
    python render_flowchart.py --spec flowchart.json --output diagram.png
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

TONES = {
    "blue": ("#E4ECFB", "#2659C7", "#1D4396"),
    "purple": ("#ECE7FA", "#5A3EA3", "#462D85"),
    "amber": ("#FBEEDD", "#8A4A0E", "#743C09"),
    "green": ("#E2F4E8", "#1E6B3E", "#16522F"),
    "red": ("#FBE6E6", "#A12F2F", "#861F1F"),
    "slate": ("#F2F4F7", "#334155", "#0F172A"),
}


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


def measure_box_height(draw: ImageDraw.ImageDraw, title: str, body_lines: list[str], box_w: int, font_b) -> int:
    pad_x = 24
    wrapped: list[str] = []
    for item in body_lines:
        wrapped.extend(wrap_lines(draw, item, font_b, box_w - 2 * pad_x))
    title_h = 46 if title else 12
    body_h = len(wrapped) * 28
    return max(108, 22 + title_h + body_h + 18)


def draw_card_box(
    draw: ImageDraw.ImageDraw,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    title: str,
    body_lines: list[str],
    tone: str,
    font_t,
    font_b,
) -> None:
    fill, border, title_col = TONES.get(tone, TONES["blue"])
    draw.rounded_rectangle([x0, y0, x1, y1], radius=18, fill=fill, outline=border, width=3)
    pad_x, pad_y = 24, 18
    if title:
        draw.text((x0 + pad_x, y0 + pad_y), title, font=font_t, fill=title_col)
    ty = y0 + pad_y + (38 if title else 6)
    for item in body_lines:
        for line in wrap_lines(draw, item, font_b, (x1 - x0) - 2 * pad_x):
            draw.text((x0 + pad_x, ty), line, font=font_b, fill="#1E293B")
            ty += 28


def draw_arrow_down(draw: ImageDraw.ImageDraw, x: int, y0: int, y1: int, color: str = "#475569") -> None:
    draw.line([(x, y0), (x, y1 - 12)], fill=color, width=4)
    draw.polygon([(x - 10, y1 - 15), (x + 10, y1 - 15), (x, y1)], fill=color)


def render_flowchart_spec(spec: dict, out_path: Path) -> Path:
    W = 1600
    nodes = spec.get("nodes", [])
    has_feedback = any(n.get("type") == "decision" and n.get("loop_to") for n in nodes)

    font_head = load_font(28, bold=True)
    font_t = load_font(23, bold=True)
    font_b = load_font(19, bold=False)
    font_pill = load_font(17, bold=True)

    dummy = Image.new("RGB", (W, 400), "#FFFFFF")
    d_draw = ImageDraw.Draw(dummy)

    left_x = 90
    right_x = 1360 if has_feedback else 1510
    center_x = (left_x + right_x) // 2
    full_w = right_x - left_x
    gap_y = 58

    # First pass: compute heights and positions
    cur_y = 92 if spec.get("title") else 40
    layout = []
    id_centers: dict[str, tuple[int, int, int]] = {}

    for node in nodes:
        ntype = node.get("type", "single")
        nid = str(node.get("id", len(layout) + 1))

        if ntype == "split_row":
            left = node.get("left", {})
            right = node.get("right", {})
            col_gap = 44
            col_w = (full_w - col_gap) // 2
            hl = measure_box_height(d_draw, left.get("title", ""), left.get("body", []), col_w, font_b)
            hr = measure_box_height(d_draw, right.get("title", ""), right.get("body", []), col_w, font_b)
            h = max(hl, hr)
            layout.append(("split_row", cur_y, cur_y + h, col_w, col_gap, node))
            id_centers[nid] = (center_x, cur_y + h // 2, right_x)
            cur_y += h + gap_y

        elif ntype == "decision":
            h = 104
            layout.append(("decision", cur_y, cur_y + h, 0, 0, node))
            id_centers[nid] = (center_x, cur_y + h // 2, center_x + 310)
            cur_y += h + gap_y + 18

        else:
            body = node.get("body", [])
            if isinstance(body, str):
                body = [body]
            h = measure_box_height(d_draw, node.get("title", ""), body, full_w, font_b)
            layout.append(("single", cur_y, cur_y + h, full_w, 0, node))
            id_centers[nid] = (center_x, cur_y + h // 2, right_x)
            cur_y += h + gap_y

    H = max(420, cur_y - gap_y + 48)
    img = Image.new("RGB", (W, H), "#FFFFFF")
    draw = ImageDraw.Draw(img)

    if spec.get("title"):
        draw.text((W // 2, 28), str(spec["title"]).upper(), font=font_head, fill="#0F172A", anchor="mt")

    for i, (kind, y0, y1, arg1, arg2, node) in enumerate(layout):
        is_last = i == len(layout) - 1
        next_y0 = layout[i + 1][1] if not is_last else None

        if kind == "split_row":
            col_w, col_gap = arg1, arg2
            l_cfg = node.get("left", {})
            r_cfg = node.get("right", {})
            lx0, lx1 = left_x, left_x + col_w
            rx0, rx1 = lx1 + col_gap, right_x
            draw_card_box(draw, lx0, y0, lx1, y1, l_cfg.get("title", ""), l_cfg.get("body", []), l_cfg.get("tone", "blue"), font_t, font_b)
            draw_card_box(draw, rx0, y0, rx1, y1, r_cfg.get("title", ""), r_cfg.get("body", []), r_cfg.get("tone", "red"), font_t, font_b)
            if next_y0 is not None:
                mid_y = y1 + 24
                draw.line([((lx0 + lx1) // 2, y1), ((lx0 + lx1) // 2, mid_y), ((rx0 + rx1) // 2, mid_y), ((rx0 + rx1) // 2, y1)], fill="#475569", width=4)
                draw_arrow_down(draw, center_x, mid_y, next_y0 - 2)

        elif kind == "decision":
            gx0, gx1 = center_x - 310, center_x + 310
            draw.rounded_rectangle([gx0, y0, gx1, y1], radius=24, fill="#FFFFFF", outline="#A12F2F", width=4)
            draw.text((center_x, y0 + 20), node.get("title", "KEPUTUSAN"), font=font_t, fill="#A12F2F", anchor="mt")
            draw.text((center_x, y0 + 56), node.get("question", ""), font=font_b, fill="#1E293B", anchor="mt")

            loop_target = str(node.get("loop_to", ""))
            if loop_target and loop_target in id_centers:
                _, tgt_y, tgt_rx = id_centers[loop_target]
                loop_x = right_x + 115
                ymid = (y0 + y1) // 2
                draw.line([(gx1, ymid), (loop_x, ymid), (loop_x, tgt_y), (tgt_rx + 8, tgt_y)], fill="#A12F2F", width=4)
                draw.polygon([(tgt_rx + 18, tgt_y - 10), (tgt_rx + 18, tgt_y + 10), (tgt_rx + 2, tgt_y)], fill="#A12F2F")
                lbl = node.get("fail_label", "Tidak / Revisi")
                draw.rounded_rectangle([loop_x - 86, (ymid + tgt_y) // 2 - 22, loop_x + 86, (ymid + tgt_y) // 2 + 22], radius=10, fill="#FBE6E6", outline="#A12F2F", width=2)
                draw.text((loop_x, (ymid + tgt_y) // 2), lbl, font=font_pill, fill="#861F1F", anchor="mm")

            if next_y0 is not None:
                draw_arrow_down(draw, center_x, y1, next_y0 - 2, color="#1E6B3E")
                pass_lbl = node.get("pass_label", "Ya / Lanjut")
                draw.rounded_rectangle([center_x + 18, y1 + 12, center_x + 200, y1 + 48], radius=10, fill="#E2F4E8", outline="#1E6B3E", width=2)
                draw.text((center_x + 109, y1 + 30), pass_lbl, font=font_pill, fill="#16522F", anchor="mm")

        else:
            body = node.get("body", [])
            if isinstance(body, str):
                body = [body]
            draw_card_box(draw, left_x, y0, right_x, y1, node.get("title", ""), body, node.get("tone", "blue"), font_t, font_b)
            if next_y0 is not None:
                draw_arrow_down(draw, center_x, y1, next_y0 - 2)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    img.save(out_path, dpi=(300, 300))
    return out_path


def main() -> None:
    parser = argparse.ArgumentParser(description="Render publication-grade 300-DPI flowchart from JSON spec")
    parser.add_argument("--spec", required=True, help="Input JSON spec file")
    parser.add_argument("--output", required=True, help="Output PNG file")
    args = parser.parse_args()

    spec = json.loads(Path(args.spec).read_text(encoding="utf-8"))
    out = render_flowchart_spec(spec, Path(args.output).resolve())
    print(f"[OK] Flowchart rendered (300 DPI): {out}")


if __name__ == "__main__":
    main()
