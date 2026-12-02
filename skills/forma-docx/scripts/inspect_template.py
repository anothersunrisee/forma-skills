"""Inspect a user-provided .docx or .dotx template and extract its formatting profile
(page size, margins, fonts, heading colors, table header fill, and section outline)
into a config JSON compatible with build_docx.py.

Usage:
    python inspect_template.py template.docx [--out learned_config.json]
"""

from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path

import docx
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn

EMU_PER_CM = 360000.0


def emu_to_cm(val: int | None, fallback: float) -> float:
    return round(val / EMU_PER_CM, 2) if val is not None else fallback


def extract_color_hex(el) -> str | None:
    if el is None:
        return None
    rPr = el.find(qn("w:rPr"))
    if rPr is not None:
        col = rPr.find(qn("w:color"))
        if col is not None:
            v = col.get(qn("w:val"), "")
            if v and v.lower() != "auto" and len(v) == 6:
                return v.upper()
    return None


def inspect_docx_template(path: Path) -> dict:
    doc = docx.Document(str(path))
    sec = doc.sections[0]

    margins = [
        emu_to_cm(sec.left_margin, 3.0),
        emu_to_cm(sec.top_margin, 2.5),
        emu_to_cm(sec.right_margin, 2.5),
        emu_to_cm(sec.bottom_margin, 2.5),
    ]
    page_w_cm = emu_to_cm(sec.page_width, 21.0)
    page_h_cm = emu_to_cm(sec.page_height, 29.7)

    # Detect dominant body font and size
    font_counter: Counter[str] = Counter()
    size_counter: Counter[float] = Counter()
    indent_vals: list[float] = []
    spacing_vals: list[float] = []

    normal_st = doc.styles["Normal"]
    default_font = normal_st.font.name or "Calibri"
    default_pt = round(normal_st.font.size.pt, 1) if normal_st.font.size else 11.0

    for p in doc.paragraphs[:120]:
        if p.style and p.style.name.startswith("Heading"):
            continue
        if p.paragraph_format.first_line_indent:
            indent_vals.append(emu_to_cm(p.paragraph_format.first_line_indent, 0.0))
        if isinstance(p.paragraph_format.line_spacing, (int, float)):
            spacing_vals.append(float(p.paragraph_format.line_spacing))
        for r in p.runs:
            if r.text.strip():
                if r.font.name:
                    font_counter[r.font.name] += len(r.text)
                if r.font.size:
                    size_counter[round(r.font.size.pt, 1)] += len(r.text)

    dom_font = font_counter.most_common(1)[0][0] if font_counter else default_font
    dom_pt = size_counter.most_common(1)[0][0] if size_counter else default_pt
    body_indent = round(max(set(indent_vals), key=indent_vals.count), 2) if indent_vals else 0.0
    line_sp = round(sum(spacing_vals) / len(spacing_vals), 2) if spacing_vals else 1.25

    # Heading styles
    h1_color = "1F4E79"
    h2_color = "1B365D"
    h1_align = "LEFT"
    if "Heading 1" in doc.styles:
        h1_st = doc.styles["Heading 1"]
        h1_color = extract_color_hex(h1_st.element) or h1_color
        if h1_st.paragraph_format.alignment == WD_ALIGN_PARAGRAPH.CENTER:
            h1_align = "CENTER"
    if "Heading 2" in doc.styles:
        h2_color = extract_color_hex(doc.styles["Heading 2"].element) or h2_color

    # Table header fill
    tbl_header_fill = "1F4E79"
    tbl_header_text = "FFFFFF"
    for tbl in doc.tables[:5]:
        if len(tbl.rows) >= 2 and len(tbl.columns) >= 2:
            c0 = tbl.rows[0].cells[0]
            tcPr = c0._tc.find(qn("w:tcPr"))
            if tcPr is not None:
                shd = tcPr.find(qn("w:shd"))
                if shd is not None:
                    fill_hex = shd.get(qn("w:fill"), "")
                    if fill_hex and fill_hex.lower() not in ("auto", "ffffff"):
                        tbl_header_fill = fill_hex.upper()
                        # Estimate dark vs light header text
                        r_v, g_v, b_v = int(tbl_header_fill[0:2], 16), int(tbl_header_fill[2:4], 16), int(tbl_header_fill[4:6], 16)
                        luma = 0.299 * r_v + 0.587 * g_v + 0.114 * b_v
                        tbl_header_text = "000000" if luma > 165 else "FFFFFF"
                        break

    # Extract section outline headings
    outline = []
    for p in doc.paragraphs:
        st_name = p.style.name if p.style else ""
        txt = p.text.strip()
        if txt and st_name in ("Heading 1", "Heading 2", "Heading 3"):
            outline.append({"level": st_name, "text": txt})

    profile = {
        "source_template": path.name,
        "preset": "custom",
        "frame_images": True,
        "custom_style": {
            "font": dom_font,
            "code_font": "Consolas",
            "body_pt": dom_pt,
            "page_width_cm": page_w_cm,
            "page_height_cm": page_h_cm,
            "margins_cm": margins,
            "body_indent_cm": body_indent,
            "line_spacing": max(1.0, min(2.0, line_sp)),
            "h1_color": h1_color,
            "h1_align": h1_align,
            "h1_underline": h1_align == "LEFT",
            "h2_color": h2_color,
            "tbl_header_fill": tbl_header_fill,
            "tbl_header_text": tbl_header_text,
            "tbl_zebra": True,
            "tbl_border_color": "CBD5E1",
        },
        "cover": {
            "enabled": True,
            "title": "JUDUL LAPORAN / DOKUMEN",
            "subtitle": "Subjudul Dokumen",
            "course": "Mata Kuliah / Proyek",
            "lecturer": "Dosen / Pembina: [Isi Nama]",
            "logo_path": "",
            "logo_width_cm": 5.0,
            "authors_label": "Disusun Oleh:",
            "authors": [["Nama", "[Nama Penulis]"], ["ID / NIM", "[Nomor Identitas]"]],
            "institution_lines": ["UNIT / PROGRAM STUDI", "INSTITUSI", "2026"],
        },
        "footer": {"prefix": "Halaman ", "show_on_cover": False},
        "detected_outline": outline[:25],
    }
    return profile


def main() -> None:
    parser = argparse.ArgumentParser(description="Extract styling profile from a user .docx/.dotx template")
    parser.add_argument("template", help="Path to reference .docx/.dotx file")
    parser.add_argument("--out", default=None, help="Optional output JSON file path")
    args = parser.parse_args()

    profile = inspect_docx_template(Path(args.template).resolve())
    text = json.dumps(profile, indent=2, ensure_ascii=False)
    if args.out:
        out_p = Path(args.out).resolve()
        out_p.parent.mkdir(parents=True, exist_ok=True)
        out_p.write_text(text, encoding="utf-8")
        print(f"[OK] Extracted DOCX template profile -> {out_p}")
    else:
        print(text)


if __name__ == "__main__":
    main()
