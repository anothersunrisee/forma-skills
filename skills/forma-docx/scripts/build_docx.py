"""Configurable Anti-Slop Markdown-to-DOCX Builder.

Combines:
- Academic UNY 2023 geometry (A4 4-4-3-3 cm) & Modern Clean presets
- Dynamic Cover Page from config.json (zero hardcoded personal identity)
- Automatic Mermaid -> HD PNG rendering via Kroki + tall-diagram vertical slicing
- Non-destructive image compression & optional 1x1 framed screenshot boxes
- Strict ISO/IEC 29500 OOXML tables (tblGrid + tcW DXA, ShadingType.CLEAR, tblHeader, cantSplit)
- True Word Heading 1..4 with outlineLvl & keep_with_next
- Solid Unicode bullets (Times New Roman / Calibri) with explicit hanging indent & tab stops
- LaTeX-to-Unicode inline/display math & APA bibliography hanging indent

Usage:
    python build_docx.py --input report.md --output report.docx [--config config.json] [--preset hybrid-navy]
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

import docx
import markdown
from bs4 import BeautifulSoup, NavigableString
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Cm, Pt, RGBColor
from PIL import Image

SCRIPT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPT_DIR))

from compress_docx_images import compress_image
from render_flowchart import render_flowchart_spec
from render_mermaid import render_mermaid_block
from split_tall_diagrams import slice_tall_image

CM_TO_DXA = 566.9291338583

PRESETS = {
    "academic-uny": {
        "font": "Times New Roman",
        "code_font": "Consolas",
        "body_pt": 12.0,
        "margins_cm": (4.0, 4.0, 3.0, 3.0),  # left, top, right, bottom
        "body_indent_cm": 1.25,
        "line_spacing": 1.5,
        "h1_color": "000000",
        "h1_align": WD_ALIGN_PARAGRAPH.CENTER,
        "h1_underline": False,
        "h2_color": "000000",
        "tbl_header_fill": "EDF1F7",
        "tbl_header_text": "000000",
        "tbl_zebra": False,
        "tbl_border_color": "B8C0CC",
        "frame_images": False,
    },
    "hybrid-navy": {
        "font": "Times New Roman",
        "code_font": "Consolas",
        "body_pt": 12.0,
        "margins_cm": (4.0, 4.0, 3.0, 3.0),
        "body_indent_cm": 1.25,
        "line_spacing": 1.35,
        "h1_color": "1F4E79",
        "h1_align": WD_ALIGN_PARAGRAPH.LEFT,
        "h1_underline": True,
        "h2_color": "1B365D",
        "tbl_header_fill": "1F4E79",
        "tbl_header_text": "FFFFFF",
        "tbl_zebra": True,
        "tbl_border_color": "CBD5E1",
        "frame_images": True,
    },
    "modern-clean": {
        "font": "Calibri",
        "code_font": "Consolas",
        "body_pt": 11.0,
        "margins_cm": (2.5, 2.5, 2.5, 2.5),
        "body_indent_cm": 0.0,
        "line_spacing": 1.18,
        "h1_color": "1B365D",
        "h1_align": WD_ALIGN_PARAGRAPH.LEFT,
        "h1_underline": True,
        "h2_color": "2C3E50",
        "tbl_header_fill": "2C3E50",
        "tbl_header_text": "FFFFFF",
        "tbl_zebra": True,
        "tbl_border_color": "CBD5E1",
        "frame_images": True,
    },
}


def cm_to_dxa(cm_val: float) -> int:
    return int(round(cm_val * CM_TO_DXA))


def hex_to_rgb(hex_str: str) -> RGBColor:
    h = hex_str.lstrip("#")
    return RGBColor(int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def _convert_math_expr(inner: str) -> str:
    replacements = (
        (r"\ge", "≥"), (r"\geq", "≥"), (r"\le", "≤"), (r"\leq", "≤"),
        (r"\neq", "≠"), (r"\approx", "≈"), (r"\pm", "±"), (r"\times", "×"),
        (r"\cdot", "·"), (r"\in", "∈"), (r"\alpha", "α"), (r"\beta", "β"),
        (r"\gamma", "γ"), (r"\delta", "δ"), (r"\Delta", "Δ"), (r"\mu", "μ"),
        (r"\sigma", "σ"), (r"\sum", "∑"), (r"\prod", "∏"), (r"\kappa", "κ"),
        (r"\infty", "∞"), (r"{,}", ","),
    )
    for k, v in replacements:
        inner = inner.replace(k, v)
    inner = re.sub(r"\\frac\{([^{}]+)\}\{([^{}]+)\}", r"(\1) / (\2)", inner)
    inner = re.sub(r"\\sqrt\{([^{}]+)\}", r"√(\1)", inner)
    inner = re.sub(r"\\text\{([^}]+)\}", r"\1", inner)
    inner = re.sub(r"\\bar\{([^}]+)\}", r"\1̄", inner)
    inner = re.sub(r"\\hat\{Y\}", "Ŷ", inner)
    inner = re.sub(r"\\widehat\{([^}]+)\}", r"\1̂", inner)
    inner = re.sub(r"\\hat\{([^}]+)\}", r"\1̂", inner)
    inner = re.sub(r"\\mathbf\{([^}]+)\}", r"\1", inner)
    inner = re.sub(r"([a-zA-ZŶ])_\{([^}]+)\}", r"\1_\2", inner)
    inner = re.sub(r"\^\{2\}", "²", inner)
    inner = re.sub(r"\^\{3\}", "³", inner)
    inner = re.sub(r"\^\{([^}]+)\}", r"^(\1)", inner)
    inner = re.sub(r"\\longrightarrow|\\rightarrow|\\to", " -> ", inner)
    return inner.replace(r"\{", "{").replace(r"\}", "}")


def clean_latex_math(text: str) -> str:
    def repl_display(match: re.Match) -> str:
        inner = _convert_math_expr(match.group(1).strip())
        return f"\n<div class='eq'>{inner}</div>\n"

    text = re.sub(r"\$\$(.*?)\$\$", repl_display, text, flags=re.DOTALL)

    def repl_inline(match: re.Match) -> str:
        return _convert_math_expr(match.group(1).strip())

    return re.sub(r"\$([^$\n]+?)\$", repl_inline, text)


def set_rfonts(style_el, font_name: str) -> None:
    rPr = style_el.get_or_add_rPr()
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = OxmlElement("w:rFonts")
        rPr.insert(0, rFonts)
    for attr in ("ascii", "hAnsi", "cs", "eastAsia"):
        rFonts.set(qn(f"w:{attr}"), font_name)


def configure_styles(doc: docx.Document, style_cfg: dict) -> None:
    font_name = style_cfg["font"]
    body_pt = style_cfg["body_pt"]

    normal = doc.styles["Normal"]
    normal.font.name = font_name
    normal.font.size = Pt(body_pt)
    normal.font.color.rgb = RGBColor(0x1A, 0x1A, 0x1A)
    set_rfonts(normal.element, font_name)

    h1_pt = body_pt + 2.0
    heading_specs = [
        ("Heading 1", h1_pt, True, False, style_cfg["h1_align"], 0.0, 14, 10, 0, style_cfg["h1_color"]),
        ("Heading 2", body_pt, True, False, WD_ALIGN_PARAGRAPH.LEFT, 0.0, 12, 6, 1, style_cfg["h2_color"]),
        ("Heading 3", body_pt, True, False, WD_ALIGN_PARAGRAPH.LEFT, 0.4, 9, 4, 2, style_cfg["h2_color"]),
        ("Heading 4", body_pt, True, True, WD_ALIGN_PARAGRAPH.LEFT, 0.6, 6, 3, 3, "2C3E50"),
    ]
    for name, size_pt, bold, italic, align, left_cm, before_pt, after_pt, outline_lvl, hex_col in heading_specs:
        st = doc.styles[name]
        st.font.name = font_name
        st.font.size = Pt(size_pt)
        st.font.bold = bold
        st.font.italic = italic
        st.font.color.rgb = hex_to_rgb(hex_col)
        set_rfonts(st.element, font_name)

        pf = st.paragraph_format
        pf.alignment = align
        pf.left_indent = Cm(left_cm)
        pf.first_line_indent = Cm(0)
        pf.space_before = Pt(before_pt)
        pf.space_after = Pt(after_pt)
        pf.line_spacing = 1.25
        pf.keep_with_next = True
        pf.widow_control = True

        pPr = st.element.get_or_add_pPr()
        for existing in pPr.findall(qn("w:outlineLvl")):
            pPr.remove(existing)
        ol = OxmlElement("w:outlineLvl")
        ol.set(qn("w:val"), str(outline_lvl))
        pPr.append(ol)


def setup_page_layout(doc: docx.Document, style_cfg: dict, footer_cfg: dict, cover_enabled: bool) -> float:
    l_cm, t_cm, r_cm, b_cm = style_cfg["margins_cm"]
    pw_cm = float(style_cfg.get("page_width_cm", 21.0))
    ph_cm = float(style_cfg.get("page_height_cm", 29.7))
    section = doc.sections[0]
    section.page_width = Cm(pw_cm)
    section.page_height = Cm(ph_cm)
    section.left_margin = Cm(l_cm)
    section.top_margin = Cm(t_cm)
    section.right_margin = Cm(r_cm)
    section.bottom_margin = Cm(b_cm)
    section.footer_distance = Cm(1.5)
    section.different_first_page_header_footer = cover_enabled and not footer_cfg.get("show_on_cover", False)

    footer = section.footer
    p_footer = footer.paragraphs[0]
    p_footer.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    p_footer.paragraph_format.first_line_indent = Cm(0)

    prefix = footer_cfg.get("prefix", "Halaman ")
    r_foot = p_footer.add_run(prefix)
    r_foot.font.name = style_cfg["font"]
    r_foot.font.size = Pt(10)
    r_foot.font.color.rgb = RGBColor(0x59, 0x67, 0x75)

    r_pg = p_footer.add_run()
    r_pg.font.name = style_cfg["font"]
    r_pg.font.size = Pt(10)
    r_pg.font.color.rgb = RGBColor(0x59, 0x67, 0x75)
    for fld_type in ("begin", "separate", "end"):
        if fld_type == "separate":
            instr = OxmlElement("w:instrText")
            instr.set(qn("xml:space"), "preserve")
            instr.text = "PAGE"
            r_pg._r.append(instr)
        el = OxmlElement("w:fldChar")
        el.set(qn("w:fldCharType"), fld_type)
        r_pg._r.append(el)

    return pw_cm - l_cm - r_cm


def set_table_borders(table, color: str = "B8C0CC", sz: str = "4", val: str = "single") -> None:
    tblPr = table._tbl.tblPr
    for old in tblPr.findall(qn("w:tblBorders")):
        tblPr.remove(old)
    borders_xml = f"""
        <w:tblBorders {nsdecls("w")}>
            <w:top w:val="{val}" w:sz="{sz}" w:space="0" w:color="{color}"/>
            <w:left w:val="{val}" w:sz="{sz}" w:space="0" w:color="{color}"/>
            <w:bottom w:val="{val}" w:sz="{sz}" w:space="0" w:color="{color}"/>
            <w:right w:val="{val}" w:sz="{sz}" w:space="0" w:color="{color}"/>
            <w:insideH w:val="{val}" w:sz="{sz}" w:space="0" w:color="{color}"/>
            <w:insideV w:val="{val}" w:sz="{sz}" w:space="0" w:color="{color}"/>
        </w:tblBorders>
    """
    tblPr.append(parse_xml(borders_xml))


def set_table_margins(table, top: int = 75, bottom: int = 75, left: int = 110, right: int = 110) -> None:
    tblPr = table._tbl.tblPr
    for old in tblPr.findall(qn("w:tblCellMar")):
        tblPr.remove(old)
    mar_xml = f"""
        <w:tblCellMar {nsdecls("w")}>
            <w:top w:w="{top}" w:type="dxa"/>
            <w:left w:w="{left}" w:type="dxa"/>
            <w:bottom w:w="{bottom}" w:type="dxa"/>
            <w:right w:w="{right}" w:type="dxa"/>
        </w:tblCellMar>
    """
    tblPr.append(parse_xml(mar_xml))


def build_cover_page(doc: docx.Document, cover_cfg: dict, style_cfg: dict, base_dir: Path) -> None:
    font_name = style_cfg["font"]
    title = cover_cfg.get("title", "LAPORAN PRAKTIKUM")
    subtitle = cover_cfg.get("subtitle", "")
    course = cover_cfg.get("course", "")
    lecturer = cover_cfg.get("lecturer", "")
    logo_path_str = cover_cfg.get("logo_path", "")
    logo_width_cm = float(cover_cfg.get("logo_width_cm", 5.0))
    authors_label = cover_cfg.get("authors_label", "Disusun Oleh:")
    authors = cover_cfg.get("authors", [])
    institution_lines = cover_cfg.get("institution_lines", [])

    def add_centered(txt: str, size: float, bold: bool = False, italic: bool = False,
                     before: float = 4, after: float = 4, color_hex: str = "000000") -> None:
        p = doc.add_paragraph(style="Normal")
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.first_line_indent = Cm(0)
        p.paragraph_format.space_before = Pt(before)
        p.paragraph_format.space_after = Pt(after)
        p.paragraph_format.line_spacing = 1.3
        r = p.add_run(txt)
        r.font.name = font_name
        r.font.size = Pt(size)
        r.bold = bold
        r.italic = italic
        r.font.color.rgb = hex_to_rgb(color_hex)

    add_centered(title, 15, bold=True, before=6, after=6, color_hex=style_cfg["h1_color"])
    if subtitle:
        add_centered(subtitle, 13, bold=True, italic=True, before=2, after=12)
    if course:
        add_centered(course, 12.5, bold=True, before=6, after=2)
    if lecturer:
        add_centered(lecturer, 12, bold=False, before=0, after=12)

    if logo_path_str:
        logo_path = Path(logo_path_str)
        if not logo_path.is_absolute():
            logo_path = (base_dir / logo_path).resolve()
        if logo_path.exists():
            p_logo = doc.add_paragraph(style="Normal")
            p_logo.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p_logo.paragraph_format.first_line_indent = Cm(0)
            p_logo.paragraph_format.space_before = Pt(28)
            p_logo.paragraph_format.space_after = Pt(28)
            p_logo.add_run().add_picture(str(logo_path), width=Cm(logo_width_cm))

    if authors:
        add_centered(authors_label, 12, bold=True, before=12, after=8)
        tbl = doc.add_table(rows=len(authors), cols=2)
        tbl.autofit = False
        col_w = [2.6, 6.2]
        total_dxa = sum(cm_to_dxa(w) for w in col_w)
        tblPr = tbl._tbl.tblPr
        saved_look = tblPr.find(qn("w:tblLook"))
        for tname in ("w:tblW", "w:jc", "w:tblBorders", "w:tblLayout", "w:tblCellMar", "w:tblLook"):
            for old in tblPr.findall(qn(tname)):
                tblPr.remove(old)
        tblPr.append(parse_xml(f'<w:tblW {nsdecls("w")} w:w="{total_dxa}" w:type="dxa"/>'))
        tblPr.append(parse_xml(f'<w:jc {nsdecls("w")} w:val="center"/>'))
        set_table_borders(tbl, color="auto", sz="0", val="none")
        tblPr.append(parse_xml(f'<w:tblLayout {nsdecls("w")} w:type="fixed"/>'))
        set_table_margins(tbl, top=40, bottom=40, left=80, right=80)
        if saved_look is not None:
            tblPr.append(saved_look)

        tblGrid = tbl._tbl.tblGrid
        if tblGrid is not None:
            for old in list(tblGrid):
                tblGrid.remove(old)
            for w in col_w:
                gc = OxmlElement("w:gridCol")
                gc.set(qn("w:w"), str(cm_to_dxa(w)))
                tblGrid.append(gc)

        for r_idx, row_vals in enumerate(authors):
            k_txt = str(row_vals[0]) if len(row_vals) > 0 else ""
            v_txt = str(row_vals[1]) if len(row_vals) > 1 else ""
            if k_txt and not k_txt.endswith(":"):
                k_txt = f"{k_txt} :"
            row = tbl.rows[r_idx]
            for c_idx, val_txt in enumerate((k_txt, v_txt)):
                cell = row.cells[c_idx]
                tcPr = cell._tc.get_or_add_tcPr()
                for old in tcPr.findall(qn("w:tcW")):
                    tcPr.remove(old)
                tcPr.append(parse_xml(f'<w:tcW {nsdecls("w")} w:w="{cm_to_dxa(col_w[c_idx])}" w:type="dxa"/>'))
                cp = cell.paragraphs[0]
                cp.alignment = WD_ALIGN_PARAGRAPH.LEFT
                cp.paragraph_format.first_line_indent = Cm(0)
                cp.paragraph_format.space_before = Pt(1)
                cp.paragraph_format.space_after = Pt(1)
                rc = cp.add_run(val_txt)
                rc.font.name = font_name
                rc.font.size = Pt(12)
                rc.bold = (c_idx == 0)

    for idx, line in enumerate(institution_lines):
        add_centered(str(line), 12, bold=True, before=44 if idx == 0 else 0, after=2)

    doc.add_page_break()


def add_inline_runs(
    p,
    element,
    style_cfg: dict,
    font_size_pt: float,
    force_bold: bool = False,
    is_bold: bool = False,
    is_italic: bool = False,
    is_code: bool = False,
    color_rgb: RGBColor | None = None,
) -> None:
    for child in element.children:
        if isinstance(child, NavigableString):
            raw_text = str(child)
            if not raw_text:
                continue
            r = p.add_run(raw_text)
            r.font.name = style_cfg["code_font"] if is_code else style_cfg["font"]
            r.font.size = Pt(max(8.5, font_size_pt - 1.0) if is_code else font_size_pt)
            if color_rgb is not None:
                r.font.color.rgb = color_rgb
            else:
                r.font.color.rgb = RGBColor(0x1B, 0x36, 0x5D) if is_code else RGBColor(0x1A, 0x1A, 0x1A)
            r.bold = True if force_bold else is_bold
            r.italic = is_italic
        elif child.name in ("strong", "b"):
            add_inline_runs(p, child, style_cfg, font_size_pt, force_bold, True, is_italic, is_code, color_rgb)
        elif child.name in ("em", "i"):
            add_inline_runs(p, child, style_cfg, font_size_pt, force_bold, is_bold, True, is_code, color_rgb)
        elif child.name == "code":
            add_inline_runs(p, child, style_cfg, font_size_pt, force_bold, is_bold, is_italic, True, color_rgb)
        elif child.name == "br":
            p.add_run().add_break()
        elif child.name in ("ul", "ol"):
            continue
        else:
            add_inline_runs(p, child, style_cfg, font_size_pt, force_bold, is_bold, is_italic, is_code, color_rgb)


def render_list(doc: docx.Document, list_tag, style_cfg: dict, level: int = 0, is_bibliography: bool = False) -> None:
    is_ordered = list_tag.name == "ol"
    font_name = style_cfg["font"]
    body_pt = style_cfg["body_pt"]

    for idx, li in enumerate(list_tag.find_all("li", recursive=False), 1):
        p = doc.add_paragraph(style="Normal")
        p.paragraph_format.widow_control = True

        if is_bibliography and level == 0:
            p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            p.paragraph_format.left_indent = Cm(1.25)
            p.paragraph_format.first_line_indent = Cm(-1.25)
            p.paragraph_format.line_spacing = 1.15
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(5)
            add_inline_runs(p, li, style_cfg, font_size_pt=body_pt)
        else:
            left_cm = 1.25 if level == 0 else (2.00 if level == 1 else 2.75)
            hang_cm = 0.55 if level == 0 else 0.50
            p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            p.paragraph_format.left_indent = Cm(left_cm)
            p.paragraph_format.first_line_indent = Cm(-hang_cm)
            p.paragraph_format.tab_stops.add_tab_stop(Cm(left_cm), WD_TAB_ALIGNMENT.LEFT)
            p.paragraph_format.line_spacing = style_cfg["line_spacing"]
            p.paragraph_format.space_before = Pt(1)
            p.paragraph_format.space_after = Pt(3)

            if is_ordered:
                prefix = f"{idx}.\t" if level == 0 else f"{chr(96 + idx)}.\t"
            else:
                prefix = "\u2022\t" if level == 0 else "-\t"

            r_pre = p.add_run(prefix)
            r_pre.font.name = font_name
            r_pre.font.size = Pt(body_pt)
            r_pre.font.color.rgb = RGBColor(0x1A, 0x1A, 0x1A)
            r_pre.bold = is_ordered and level == 0

            direct_ps = li.find_all("p", recursive=False)
            if direct_ps:
                add_inline_runs(p, direct_ps[0], style_cfg, font_size_pt=body_pt)
            else:
                add_inline_runs(p, li, style_cfg, font_size_pt=body_pt)

        for sub in li.find_all(["ul", "ol"], recursive=False):
            render_list(doc, sub, style_cfg, level=level + 1, is_bibliography=False)


def compute_col_widths(rows, col_count: int, content_w_cm: float) -> list[float]:
    if col_count <= 1:
        return [content_w_cm]
    max_lens = [4] * col_count
    max_words = [2] * col_count
    for r in rows[:25]:
        cells = r.find_all(["th", "td"])
        for idx, c in enumerate(cells):
            if idx < col_count:
                txt = c.get_text(" ", strip=True)
                max_lens[idx] = max(max_lens[idx], min(len(txt), 42))
                for tok in txt.split():
                    max_words[idx] = max(max_words[idx], min(len(tok), 16))

    first_texts = [r.find_all(["th", "td"])[0].get_text(strip=True) for r in rows if r.find_all(["th", "td"])]
    has_compact_no = bool(first_texts and max(len(t) for t in first_texts) <= 4 and col_count >= 3)

    min_floors = []
    for idx in range(col_count):
        if idx == 0 and has_compact_no:
            min_floors.append(1.0)
        elif col_count <= 6:
            min_floors.append(round(max(1.85, min(3.0, max_words[idx] * 0.23 + 0.55)), 2))
        else:
            min_floors.append(1.1)

    if sum(min_floors) >= content_w_cm:
        scale = content_w_cm / sum(min_floors)
        widths = [round(w * scale, 2) for w in min_floors]
        widths[-1] = round(content_w_cm - sum(widths[:-1]), 2)
        return widths

    rem_cm = content_w_cm - sum(min_floors)
    extra_weights = [0.0 if (idx == 0 and has_compact_no) else float(max(1, max_lens[idx] - 6)) for idx in range(col_count)]
    tot_extra = sum(extra_weights) or 1.0
    widths = [round(min_floors[idx] + rem_cm * (extra_weights[idx] / tot_extra), 2) for idx in range(col_count)]
    widths[-1] = round(content_w_cm - sum(widths[:-1]), 2)
    return widths


def insert_picture_block(
    doc: docx.Document,
    img_path: Path,
    content_w_cm: float,
    framed: bool,
    cache_dir: Path,
    border_color: str = "CBD5E1",
) -> None:
    if not img_path.exists():
        p_miss = doc.add_paragraph(style="Normal")
        p_miss.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_miss.paragraph_format.first_line_indent = Cm(0)
        r = p_miss.add_run(f"[Gambar tidak ditemukan: {img_path.name}]")
        r.italic = True
        r.font.color.rgb = RGBColor(0xA1, 0x2F, 0x2F)
        return

    slices = slice_tall_image(img_path, cache_dir / "slices")
    for part_str in slices:
        opt_path = Path(compress_image(part_str, cache_dir))
        with Image.open(opt_path) as im:
            iw, ih = im.size
        max_w_cm = min(content_w_cm - (0.4 if framed else 0.0), 13.6)
        max_h_cm = 17.5
        w_cm = max_w_cm
        h_cm = w_cm * (ih / iw) if iw else 8.0
        if h_cm > max_h_cm:
            h_cm = max_h_cm
            w_cm = h_cm * (iw / ih)

        if framed:
            tbl = doc.add_table(rows=1, cols=1)
            tbl.autofit = False
            frame_w_dxa = cm_to_dxa(content_w_cm)
            tblPr = tbl._tbl.tblPr
            saved_look = tblPr.find(qn("w:tblLook"))
            for tname in ("w:tblW", "w:jc", "w:tblBorders", "w:tblLayout", "w:tblCellMar", "w:tblLook"):
                for old in tblPr.findall(qn(tname)):
                    tblPr.remove(old)
            tblPr.append(parse_xml(f'<w:tblW {nsdecls("w")} w:w="{frame_w_dxa}" w:type="dxa"/>'))
            tblPr.append(parse_xml(f'<w:jc {nsdecls("w")} w:val="center"/>'))
            set_table_borders(tbl, color=border_color, sz="6", val="single")
            tblPr.append(parse_xml(f'<w:tblLayout {nsdecls("w")} w:type="fixed"/>'))
            set_table_margins(tbl, top=80, bottom=80, left=80, right=80)
            if saved_look is not None:
                tblPr.append(saved_look)
            tblGrid = tbl._tbl.tblGrid
            if tblGrid is not None:
                for old in list(tblGrid):
                    tblGrid.remove(old)
                gc = OxmlElement("w:gridCol")
                gc.set(qn("w:w"), str(frame_w_dxa))
                tblGrid.append(gc)
            trPr = tbl.rows[0]._tr.get_or_add_trPr()
            trPr.append(parse_xml(f'<w:cantSplit {nsdecls("w")}/>'))
            cell = tbl.rows[0].cells[0]
            tcPr = cell._tc.get_or_add_tcPr()
            for old in tcPr.findall(qn("w:tcW")):
                tcPr.remove(old)
            tcPr.append(parse_xml(f'<w:tcW {nsdecls("w")} w:w="{frame_w_dxa}" w:type="dxa"/>'))
            cp = cell.paragraphs[0]
            cp.alignment = WD_ALIGN_PARAGRAPH.CENTER
            cp.paragraph_format.first_line_indent = Cm(0)
            cp.paragraph_format.space_before = Pt(2)
            cp.paragraph_format.space_after = Pt(2)
            cp.paragraph_format.keep_with_next = True
            cp.add_run().add_picture(str(opt_path), width=Cm(w_cm))
        else:
            p_img = doc.add_paragraph(style="Normal")
            p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p_img.paragraph_format.first_line_indent = Cm(0)
            p_img.paragraph_format.space_before = Pt(8)
            p_img.paragraph_format.space_after = Pt(4)
            p_img.paragraph_format.keep_with_next = True
            p_img.add_run().add_picture(str(opt_path), width=Cm(w_cm))


def add_h1_bottom_border(p, color_hex: str) -> None:
    pPr = p._p.get_or_add_pPr()
    pBdr = parse_xml(
        f'<w:pBdr {nsdecls("w")}>'
        f'  <w:bottom w:val="single" w:sz="10" w:space="4" w:color="{color_hex}"/>'
        "</w:pBdr>"
    )
    pPr.append(pBdr)


def preprocess_visual_blocks(md_text: str, cache_dir: Path, enable_mermaid: bool) -> tuple[str, dict[str, Path]]:
    visual_map: dict[str, Path] = {}
    lines = md_text.replace("\r\n", "\n").split("\n")
    out_lines: list[str] = []
    i = 0
    idx = 0
    while i < len(lines):
        stripped = lines[i].strip()
        if stripped.startswith("```flowchart"):
            i += 1
            buf: list[str] = []
            while i < len(lines) and lines[i].strip() != "```":
                buf.append(lines[i])
                i += 1
            raw_json = "\n".join(buf)
            idx += 1
            token = f"FLOWCHART_FIG_{idx:03d}"
            try:
                spec = json.loads(raw_json)
                png_path = render_flowchart_spec(spec, cache_dir / "flowcharts" / f"flow_{idx:02d}.png")
                visual_map[token] = png_path
                out_lines.append(f"\n![Diagram {idx}]({token})\n")
            except Exception as exc:
                print(f"[WARN] Flowchart diagram {idx} failed ({exc}); keeping JSON.", file=sys.stderr)
                out_lines.append("```text")
                out_lines.append(raw_json)
                out_lines.append("```")
        elif enable_mermaid and stripped.startswith("```mermaid"):
            i += 1
            buf = []
            while i < len(lines) and lines[i].strip() != "```":
                buf.append(lines[i])
                i += 1
            code = "\n".join(buf)
            idx += 1
            token = f"MERMAID_FIG_{idx:03d}"
            try:
                png_path = render_mermaid_block(code, cache_dir / "mermaid", name_prefix=f"fig_{idx:02d}")
                visual_map[token] = png_path
                out_lines.append(f"\n![Diagram {idx}]({token})\n")
            except Exception as exc:
                print(f"[WARN] Mermaid diagram {idx} failed ({exc}); keeping code block.", file=sys.stderr)
                out_lines.append("```text")
                out_lines.append(code)
                out_lines.append("```")
        else:
            out_lines.append(lines[i])
        i += 1
    return "\n".join(out_lines), visual_map


def resolve_style_cfg(preset_name: str, config: dict) -> dict:
    base = dict(PRESETS["hybrid-navy" if preset_name == "custom" else preset_name])
    custom = config.get("custom_style", {})
    if isinstance(custom, dict):
        for k, v in custom.items():
            if k == "h1_align" and isinstance(v, str):
                base[k] = WD_ALIGN_PARAGRAPH.CENTER if v.upper() == "CENTER" else WD_ALIGN_PARAGRAPH.LEFT
            else:
                base[k] = v
    if "frame_images" in config:
        base["frame_images"] = bool(config["frame_images"])
    return base


def build_docx_from_markdown(
    md_path: Path,
    docx_path: Path,
    config: dict,
    preset_name: str,
    no_cover: bool,
    enable_mermaid: bool,
) -> None:
    style_cfg = resolve_style_cfg(preset_name, config)

    cover_cfg = dict(config.get("cover", {}))
    cover_enabled = False if no_cover else bool(cover_cfg.get("enabled", True))
    raw_logo = str(cover_cfg.get("logo_path", "")).strip()
    if raw_logo.lower() in ("none", "false"):
        cover_cfg["logo_path"] = ""
    elif (not raw_logo and preset_name == "academic-uny") or raw_logo.lower() in ("auto", "uny"):
        bundled_uny = Path(__file__).resolve().parent.parent / "assets" / "logo_uny.png"
        if bundled_uny.exists():
            cover_cfg["logo_path"] = str(bundled_uny)
    footer_cfg = dict(config.get("footer", {}))

    cache_dir = docx_path.parent / ".tmp_docx_cache"
    raw_md = md_path.read_text(encoding="utf-8")
    md_with_mermaid, mermaid_map = preprocess_visual_blocks(raw_md, cache_dir, enable_mermaid)
    cleaned_md = clean_latex_math(md_with_mermaid)

    html = markdown.markdown(cleaned_md, extensions=["tables", "fenced_code"])
    soup = BeautifulSoup(html, "html.parser")

    doc = docx.Document()
    configure_styles(doc, style_cfg)
    content_w_cm = setup_page_layout(doc, style_cfg, footer_cfg, cover_enabled)

    top_tags = soup.find_all(recursive=False)
    body_tags = top_tags

    if cover_enabled:
        # If the markdown has an opening block before the first `---` AND config didn't specify title, extract it
        if top_tags and any(t.name == "hr" for t in top_tags[:12]):
            cover_tags: list = []
            rest_tags: list = []
            seen_hr = False
            for t in top_tags:
                if not seen_hr:
                    if t.name == "hr":
                        seen_hr = True
                    else:
                        cover_tags.append(t)
                else:
                    rest_tags.append(t)
            if not cover_cfg.get("title") and cover_tags:
                cover_cfg["title"] = cover_tags[0].get_text(" ", strip=True)
            body_tags = rest_tags
        build_cover_page(doc, cover_cfg, style_cfg, md_path.parent)

    in_bibliography = False
    body_h1_seen = 0

    for tag in body_tags:
        name = tag.name
        if name == "hr":
            continue

        if name == "div" and "eq" in (tag.get("class") or []):
            p = doc.add_paragraph(style="Normal")
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.first_line_indent = Cm(0)
            p.paragraph_format.space_before = Pt(6)
            p.paragraph_format.space_after = Pt(8)
            r = p.add_run(tag.get_text(strip=True))
            r.font.name = style_cfg["font"]
            r.font.size = Pt(style_cfg["body_pt"] - 0.5)
            r.bold = True
            continue

        if name in ("h1", "h2", "h3", "h4"):
            txt = tag.get_text(strip=True)
            in_bibliography = any(k in txt.lower() for k in ("pustaka", "daftar pustaka", "referensi", "references"))
            if name == "h1":
                if body_h1_seen > 0 and any(k in txt.upper() for k in ("BAB ", "BAGIAN ", "LAMPIRAN")):
                    doc.add_page_break()
                body_h1_seen += 1
                p = doc.add_paragraph(style="Heading 1")
                add_inline_runs(
                    p,
                    tag,
                    style_cfg,
                    font_size_pt=style_cfg["body_pt"] + 2.0,
                    force_bold=True,
                    color_rgb=hex_to_rgb(style_cfg["h1_color"]),
                )
                if style_cfg["h1_underline"]:
                    add_h1_bottom_border(p, style_cfg["h1_color"])
            elif name == "h2":
                p = doc.add_paragraph(style="Heading 2")
                add_inline_runs(
                    p, tag, style_cfg, font_size_pt=style_cfg["body_pt"], force_bold=True, color_rgb=hex_to_rgb(style_cfg["h2_color"])
                )
            elif name == "h3":
                p = doc.add_paragraph(style="Heading 3")
                add_inline_runs(
                    p, tag, style_cfg, font_size_pt=style_cfg["body_pt"], force_bold=True, color_rgb=hex_to_rgb(style_cfg["h2_color"])
                )
            else:
                p = doc.add_paragraph(style="Heading 4")
                add_inline_runs(
                    p, tag, style_cfg, font_size_pt=style_cfg["body_pt"], force_bold=True, is_italic=True, color_rgb=hex_to_rgb("2C3E50")
                )
            continue

        if name == "p":
            img_tag = tag.find("img")
            if img_tag and img_tag.get("src"):
                src_val = img_tag["src"]
                if src_val in mermaid_map:
                    insert_picture_block(doc, mermaid_map[src_val], content_w_cm, framed=False, cache_dir=cache_dir)
                else:
                    clean_src = src_val.replace("file:///", "")
                    cand = Path(clean_src)
                    if not cand.is_absolute():
                        cand = (md_path.parent / clean_src).resolve()
                    insert_picture_block(
                        doc,
                        cand,
                        content_w_cm,
                        framed=style_cfg["frame_images"],
                        cache_dir=cache_dir,
                        border_color=style_cfg["tbl_border_color"],
                    )
                continue

            txt = tag.get_text(strip=True)
            if not txt:
                continue

            p = doc.add_paragraph(style="Normal")
            p.paragraph_format.widow_control = True

            if (txt.startswith("Gambar ") or txt.startswith("Figure ")) and tag.find("em") and len(list(tag.children)) == 1:
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                p.paragraph_format.first_line_indent = Cm(0)
                p.paragraph_format.line_spacing = 1.15
                p.paragraph_format.space_before = Pt(3)
                p.paragraph_format.space_after = Pt(8)
                add_inline_runs(p, tag, style_cfg, font_size_pt=10.5, is_italic=True, color_rgb=hex_to_rgb("475569"))
                continue

            p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            p.paragraph_format.first_line_indent = Cm(style_cfg["body_indent_cm"])
            p.paragraph_format.line_spacing = style_cfg["line_spacing"]
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(4 if style_cfg["body_indent_cm"] > 0 else 6)
            add_inline_runs(p, tag, style_cfg, font_size_pt=style_cfg["body_pt"])
            continue

        if name in ("ul", "ol"):
            render_list(doc, tag, style_cfg, level=0, is_bibliography=in_bibliography)
            continue

        if name == "table":
            rows = tag.find_all("tr")
            if not rows:
                continue
            col_count = max(len(r.find_all(["th", "td"])) for r in rows)
            tbl = doc.add_table(rows=len(rows), cols=col_count)
            tbl.autofit = False

            col_widths = compute_col_widths(rows, col_count, content_w_cm)
            total_dxa = sum(cm_to_dxa(w) for w in col_widths)
            tblPr = tbl._tbl.tblPr
            saved_look = tblPr.find(qn("w:tblLook"))
            for tname in ("w:tblW", "w:tblBorders", "w:tblLayout", "w:tblCellMar", "w:tblLook"):
                for old in tblPr.findall(qn(tname)):
                    tblPr.remove(old)
            tblPr.append(parse_xml(f'<w:tblW {nsdecls("w")} w:w="{total_dxa}" w:type="dxa"/>'))
            set_table_borders(tbl, color=style_cfg["tbl_border_color"], sz="4")
            tblPr.append(parse_xml(f'<w:tblLayout {nsdecls("w")} w:type="fixed"/>'))
            set_table_margins(tbl, top=75, bottom=75, left=105, right=105)
            if saved_look is not None:
                tblPr.append(saved_look)

            tblGrid = tbl._tbl.tblGrid
            if tblGrid is not None:
                for old in list(tblGrid):
                    tblGrid.remove(old)
                for w in col_widths:
                    gc = OxmlElement("w:gridCol")
                    gc.set(qn("w:w"), str(cm_to_dxa(w)))
                    tblGrid.append(gc)

            table_font_pt = 9.0 if col_count >= 7 else (9.5 if col_count >= 5 else 10.0)
            hdr_text_rgb = hex_to_rgb(style_cfg["tbl_header_text"])

            for row_idx, r in enumerate(rows):
                docx_row = tbl.rows[row_idx]
                trPr = docx_row._tr.get_or_add_trPr()
                trPr.append(parse_xml(f'<w:cantSplit {nsdecls("w")}/>'))
                is_header = row_idx == 0
                if is_header:
                    trPr.append(parse_xml(f'<w:tblHeader {nsdecls("w")}/>'))

                cells = r.find_all(["th", "td"])
                for col_idx, c in enumerate(cells):
                    if col_idx >= col_count:
                        break
                    docx_cell = docx_row.cells[col_idx]
                    tcPr = docx_cell._tc.get_or_add_tcPr()
                    for tname in ("w:tcW", "w:shd", "w:vAlign"):
                        for old in tcPr.findall(qn(tname)):
                            tcPr.remove(old)
                    tcPr.append(parse_xml(f'<w:tcW {nsdecls("w")} w:w="{cm_to_dxa(col_widths[col_idx])}" w:type="dxa"/>'))
                    if is_header:
                        fill = style_cfg["tbl_header_fill"]
                    elif style_cfg["tbl_zebra"] and row_idx % 2 == 0:
                        fill = "F4F7FA"
                    else:
                        fill = "FFFFFF"
                    tcPr.append(parse_xml(f'<w:shd {nsdecls("w")} w:val="clear" w:color="auto" w:fill="{fill}"/>'))
                    if is_header:
                        tcPr.append(parse_xml(f'<w:vAlign {nsdecls("w")} w:val="center"/>'))

                    cell_p = docx_cell.paragraphs[0]
                    cell_p.text = ""
                    cell_p.paragraph_format.first_line_indent = Cm(0)
                    cell_p.paragraph_format.line_spacing = 1.15
                    cell_p.paragraph_format.space_before = Pt(1.5)
                    cell_p.paragraph_format.space_after = Pt(1.5)
                    if is_header:
                        cell_p.paragraph_format.keep_with_next = True

                    cell_txt = c.get_text(strip=True)
                    is_short_center = is_header or (col_idx == 0 and len(cell_txt) <= 5)
                    cell_p.alignment = WD_ALIGN_PARAGRAPH.CENTER if is_short_center else WD_ALIGN_PARAGRAPH.LEFT
                    add_inline_runs(
                        cell_p,
                        c,
                        style_cfg,
                        font_size_pt=table_font_pt,
                        force_bold=is_header,
                        color_rgb=hdr_text_rgb if is_header else None,
                    )

            p_sp = doc.add_paragraph(style="Normal")
            p_sp.paragraph_format.first_line_indent = Cm(0)
            p_sp.paragraph_format.space_before = Pt(0)
            p_sp.paragraph_format.space_after = Pt(4)
            continue

        if name == "blockquote":
            p = doc.add_paragraph(style="Normal")
            p.paragraph_format.left_indent = Cm(1.0)
            p.paragraph_format.right_indent = Cm(0.6)
            p.paragraph_format.first_line_indent = Cm(0)
            p.paragraph_format.line_spacing = 1.25
            p.paragraph_format.space_before = Pt(4)
            p.paragraph_format.space_after = Pt(6)
            p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            pPr = p._p.get_or_add_pPr()
            pPr.append(
                parse_xml(
                    f'<w:shd {nsdecls("w")} w:val="clear" w:color="auto" w:fill="F0F5FA"/>'
                )
            )
            add_inline_runs(p, tag, style_cfg, font_size_pt=style_cfg["body_pt"] - 0.5, is_italic=True)
            continue

        if name == "pre":
            p = doc.add_paragraph(style="Normal")
            p.paragraph_format.left_indent = Cm(0.6)
            p.paragraph_format.first_line_indent = Cm(0)
            p.paragraph_format.line_spacing = 1.12
            p.paragraph_format.space_before = Pt(4)
            p.paragraph_format.space_after = Pt(6)
            run = p.add_run(tag.get_text())
            run.font.name = style_cfg["code_font"]
            run.font.size = Pt(9.0)
            continue

    docx_path.parent.mkdir(parents=True, exist_ok=True)
    doc.save(docx_path)
    print(f"[OK] DOCX generated: {docx_path} ({docx_path.stat().st_size / 1024:.1f} KB)")


def main() -> None:
    parser = argparse.ArgumentParser(description="Build anti-slop DOCX report from Markdown")
    parser.add_argument("--input", required=True, help="Input Markdown file")
    parser.add_argument("--output", required=True, help="Output .docx file")
    parser.add_argument("--config", default=None, help="Optional JSON config for cover & preset")
    parser.add_argument("--preset", default=None, choices=sorted(list(PRESETS) + ["custom"]), help="Override formatting preset")
    parser.add_argument("--no-cover", action="store_true", help="Disable separate cover page")
    parser.add_argument("--no-mermaid", action="store_true", help="Skip Kroki Mermaid rendering")
    args = parser.parse_args()

    cfg = {}
    if args.config:
        cfg = json.loads(Path(args.config).read_text(encoding="utf-8"))

    preset = args.preset or cfg.get("preset", "hybrid-navy")
    if preset not in PRESETS and preset != "custom":
        raise ValueError(f"Unknown preset '{preset}'. Choose from: {', '.join(PRESETS)}, custom")

    build_docx_from_markdown(
        md_path=Path(args.input).resolve(),
        docx_path=Path(args.output).resolve(),
        config=cfg,
        preset_name=preset,
        no_cover=args.no_cover,
        enable_mermaid=not args.no_mermaid,
    )


if __name__ == "__main__":
    main()
