"""True DOCX Template Cloner & Content Injector.

Preserves 100% of a user-provided .docx template's internal package structure
(styles.xml, theme, margins, headers/footers, page numbering, kop surat, and cover page)
while cleanly replacing the body after the cover/anchor with newly verified Markdown content.

Two modes:
1. Analyze mode (for mandatory user confirmation before cloning):
   python clone_docx.py --template ref.docx --analyze
2. Clone & build mode:
   python clone_docx.py --template ref.docx --input report.md --output out.docx [--keep-cover] [--replace replacements.json]
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import docx
import markdown
from bs4 import BeautifulSoup
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Cm, Pt, RGBColor

SCRIPT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPT_DIR))

from build_docx import (
    add_inline_runs,
    clean_latex_math,
    compute_col_widths,
    insert_picture_block,
    preprocess_visual_blocks,
    render_list,
    set_table_borders,
    set_table_margins,
    cm_to_dxa,
    hex_to_rgb,
)
from inspect_template import inspect_docx_template


def find_first_page_break_index(doc: docx.Document) -> int | None:
    """Return index in doc.element.body right after the cover's page break, if present."""
    body = doc.element.body
    children = list(body)
    for idx, el in enumerate(children):
        if el.tag.endswith("}sectPr"):
            continue
        for br in el.findall(f".//{{{el.nsmap.get('w', 'http://schemas.openxmlformats.org/wordprocessingml/2006/main')}}}br"):
            if br.get(qn("w:type")) == "page":
                return idx
        # Also detect section break inside pPr
        if el.find(f".//{qn('w:sectPr')}") is not None and idx < 25:
            return idx
    return None


def analyze_template(template_path: Path) -> None:
    profile = inspect_docx_template(template_path)
    doc = docx.Document(str(template_path))
    brk_idx = find_first_page_break_index(doc)
    cover_preview = []
    if brk_idx is not None:
        for p in doc.paragraphs[:25]:
            t = p.text.strip()
            if t:
                cover_preview.append(t)
    summary = {
        "template_file": template_path.name,
        "has_detectable_cover_break": brk_idx is not None,
        "cover_break_element_index": brk_idx,
        "cover_text_preview": cover_preview[:12],
        "styles_detected": profile["custom_style"],
        "outline_headings": profile["detected_outline"],
        "headers_count": sum(1 for s in doc.sections if s.header and any(p.text.strip() for p in s.header.paragraphs)),
        "footers_count": sum(1 for s in doc.sections if s.footer and any(p.text.strip() for p in s.footer.paragraphs)),
    }
    print(json.dumps(summary, indent=2, ensure_ascii=False))


def apply_cover_replacements(elements: list, replacements: dict[str, str]) -> None:
    if not replacements:
        return
    for el in elements:
        for t_node in el.findall(f".//{qn('w:t')}"):
            if t_node.text:
                new_t = t_node.text
                for old_s, new_s in replacements.items():
                    if old_s in new_t:
                        new_t = new_t.replace(old_s, new_s)
                t_node.text = new_t


def resolve_template_heading_style(doc: docx.Document, level: int) -> str:
    candidates = [f"Heading {level}", f"heading {level}", f"Judul {level}"]
    for c in candidates:
        if c in doc.styles:
            return c
    return "Normal"


def clone_and_build(
    template_path: Path,
    md_path: Path,
    out_path: Path,
    keep_cover: bool,
    replacements: dict[str, str],
) -> None:
    profile = inspect_docx_template(template_path)
    style_cfg = dict(profile["custom_style"])
    style_cfg["frame_images"] = True
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    style_cfg["h1_align"] = WD_ALIGN_PARAGRAPH.CENTER if style_cfg.get("h1_align") == "CENTER" else WD_ALIGN_PARAGRAPH.LEFT

    doc = docx.Document(str(template_path))
    body = doc.element.body
    children = list(body)
    sect_prs = [el for el in children if el.tag.endswith("}sectPr")]

    brk_idx = find_first_page_break_index(doc) if keep_cover else None
    if keep_cover and brk_idx is not None:
        kept_cover = children[: brk_idx + 1]
        apply_cover_replacements(kept_cover, replacements)
        for el in children[brk_idx + 1 :]:
            if not el.tag.endswith("}sectPr"):
                body.remove(el)
    else:
        for el in children:
            if not el.tag.endswith("}sectPr"):
                body.remove(el)

    page_w_cm = float(style_cfg.get("page_width_cm", 21.0))
    l_cm, _, r_cm, _ = style_cfg.get("margins_cm", [4.0, 4.0, 3.0, 3.0])
    content_w_cm = page_w_cm - l_cm - r_cm

    cache_dir = out_path.parent / ".tmp_docx_cache"
    raw_md = md_path.read_text(encoding="utf-8")
    md_pre, visual_map = preprocess_visual_blocks(raw_md, cache_dir, enable_mermaid=True)
    cleaned_md = clean_latex_math(md_pre)
    html = markdown.markdown(cleaned_md, extensions=["tables", "fenced_code"])
    soup = BeautifulSoup(html, "html.parser")

    # Skip cover block in Markdown before first --- if cover was kept from template
    top_tags = soup.find_all(recursive=False)
    body_tags = top_tags
    if keep_cover and brk_idx is not None and any(t.name == "hr" for t in top_tags[:12]):
        seen_hr = False
        rest = []
        for t in top_tags:
            if not seen_hr:
                if t.name == "hr":
                    seen_hr = True
            else:
                rest.append(t)
        body_tags = rest

    in_bibliography = False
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
            lvl = int(name[1])
            txt = tag.get_text(strip=True)
            in_bibliography = any(k in txt.lower() for k in ("pustaka", "daftar pustaka", "referensi", "references"))
            st_name = resolve_template_heading_style(doc, lvl)
            p = doc.add_paragraph(style=st_name)
            p.paragraph_format.keep_with_next = True
            add_inline_runs(
                p,
                tag,
                style_cfg,
                font_size_pt=style_cfg["body_pt"] + (2.0 if lvl == 1 else 0.0),
                force_bold=True,
                is_italic=(lvl == 4),
                color_rgb=hex_to_rgb(style_cfg["h1_color"] if lvl == 1 else style_cfg["h2_color"]),
            )
            continue

        if name == "p":
            img_tag = tag.find("img")
            if img_tag and img_tag.get("src"):
                src_val = img_tag["src"]
                if src_val in visual_map:
                    insert_picture_block(doc, visual_map[src_val], content_w_cm, framed=False, cache_dir=cache_dir)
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
                p.paragraph_format.space_before = Pt(3)
                p.paragraph_format.space_after = Pt(8)
                add_inline_runs(p, tag, style_cfg, font_size_pt=10.5, is_italic=True, color_rgb=hex_to_rgb("475569"))
                continue
            p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            p.paragraph_format.first_line_indent = Cm(style_cfg["body_indent_cm"])
            p.paragraph_format.line_spacing = style_cfg["line_spacing"]
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(4)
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
                for col_idx, c in enumerate(r.find_all(["th", "td"])):
                    if col_idx >= col_count:
                        break
                    docx_cell = docx_row.cells[col_idx]
                    tcPr = docx_cell._tc.get_or_add_tcPr()
                    for tname in ("w:tcW", "w:shd", "w:vAlign"):
                        for old in tcPr.findall(qn(tname)):
                            tcPr.remove(old)
                    tcPr.append(parse_xml(f'<w:tcW {nsdecls("w")} w:w="{cm_to_dxa(col_widths[col_idx])}" w:type="dxa"/>'))
                    fill = style_cfg["tbl_header_fill"] if is_header else ("F4F7FA" if row_idx % 2 == 0 else "FFFFFF")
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
                    cell_p.alignment = WD_ALIGN_PARAGRAPH.CENTER if (is_header or (col_idx == 0 and len(cell_txt) <= 5)) else WD_ALIGN_PARAGRAPH.LEFT
                    add_inline_runs(cell_p, c, style_cfg, font_size_pt=table_font_pt, force_bold=is_header, color_rgb=hdr_text_rgb if is_header else None)
            p_sp = doc.add_paragraph(style="Normal")
            p_sp.paragraph_format.first_line_indent = Cm(0)
            p_sp.paragraph_format.space_after = Pt(4)
            continue

    # Ensure final sectPr remains last element in body
    for sp in sect_prs:
        if sp in body:
            body.remove(sp)
            body.append(sp)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    doc.save(out_path)
    print(f"[OK] Cloned DOCX generated: {out_path} ({out_path.stat().st_size / 1024:.1f} KB)")


def main() -> None:
    parser = argparse.ArgumentParser(description="Clone a user .docx template and inject verified Markdown content")
    parser.add_argument("--template", required=True, help="Source .docx file to clone")
    parser.add_argument("--analyze", action="store_true", help="Inspect template cover/styles/margins for confirmation")
    parser.add_argument("--input", default=None, help="Input Markdown file")
    parser.add_argument("--output", default=None, help="Output cloned .docx file")
    parser.add_argument("--keep-cover", action="store_true", help="Preserve template cover/kop before first page break")
    parser.add_argument("--replace", default=None, help="Optional JSON dict of text replacements on kept cover")
    args = parser.parse_args()

    tpl_path = Path(args.template).resolve()
    if args.analyze:
        analyze_template(tpl_path)
        return

    if not args.input or not args.output:
        parser.error("--input and --output are required unless --analyze is specified")

    repl = json.loads(Path(args.replace).read_text(encoding="utf-8")) if args.replace else {}
    clone_and_build(
        template_path=tpl_path,
        md_path=Path(args.input).resolve(),
        out_path=Path(args.output).resolve(),
        keep_cover=args.keep_cover,
        replacements=repl,
    )


if __name__ == "__main__":
    main()
