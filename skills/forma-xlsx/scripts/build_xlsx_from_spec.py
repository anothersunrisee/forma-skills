"""Deterministic Formula-First XLSX Builder from JSON Specification.

Builds multi-sheet Excel workbooks with Parameter Box, Formula-driven Tables,
Conditional Status Highlighting, Assumptions Block, Auto-width, and Print Setup.

Usage:
    python build_xlsx_from_spec.py --spec workbook_spec.json --output workbook.xlsx
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import openpyxl
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter


def build_workbook(spec_path: Path, out_path: Path) -> None:
    spec = json.loads(spec_path.read_text(encoding="utf-8"))
    font_family = spec.get("font", "Segoe UI")
    hdr_hex = spec.get("header_color", "1F4E79").lstrip("#")

    header_fill = PatternFill(start_color=hdr_hex, end_color=hdr_hex, fill_type="solid")
    header_font = Font(name=font_family, size=10.5, bold=True, color="FFFFFF")
    title_font = Font(name=font_family, size=14, bold=True, color=hdr_hex)
    subtitle_font = Font(name=font_family, size=10.5, bold=True, color="333333")
    section_font = Font(name=font_family, size=10.5, bold=True, color="1F2937")
    bold_font = Font(name=font_family, size=10, bold=True, color="111827")
    regular_font = Font(name=font_family, size=10, color="1F2937")
    italic_font = Font(name=font_family, size=9.5, italic=True, color="4B5563")

    pass_fill = PatternFill(start_color="E2EFDA", end_color="E2EFDA", fill_type="solid")
    pass_font = Font(name=font_family, size=10, bold=True, color="375623")
    fail_fill = PatternFill(start_color="FCE4D6", end_color="FCE4D6", fill_type="solid")
    fail_font = Font(name=font_family, size=10, bold=True, color="C65911")
    zebra_fill = PatternFill(start_color="F8FAFC", end_color="F8FAFC", fill_type="solid")
    summary_fill = PatternFill(start_color="EDF2F7", end_color="EDF2F7", fill_type="solid")

    thin_side = Side(style="thin", color="D1D5DB")
    thin_border = Border(left=thin_side, right=thin_side, top=thin_side, bottom=thin_side)

    wb = openpyxl.Workbook()
    wb.remove(wb.active)

    sheets_spec = spec.get("sheets", [])
    for s_spec in sheets_spec:
        ws = wb.create_sheet(title=str(s_spec.get("name", "Sheet1"))[:31])
        ws.views.sheetView[0].showGridLines = True

        ws["B2"] = s_spec.get("title", "DATA WORKBOOK")
        ws["B2"].font = title_font
        if s_spec.get("subtitle"):
            ws["B3"] = s_spec["subtitle"]
            ws["B3"].font = subtitle_font

        cur_row = 5
        params = s_spec.get("parameters", [])
        if params:
            ws[f"B{cur_row}"] = s_spec.get("parameters_title", "Parameter Masukan:")
            ws[f"B{cur_row}"].font = section_font
            cur_row += 1
            for p in params:
                ws[f"B{cur_row}"] = p.get("code", "")
                ws[f"C{cur_row}"] = p.get("label", "")
                ws[f"D{cur_row}"] = p.get("value", "")
                ws[f"E{cur_row}"] = p.get("unit", "")
                ws[f"B{cur_row}"].font = bold_font
                ws[f"C{cur_row}"].font = regular_font
                ws[f"D{cur_row}"].font = bold_font
                ws[f"D{cur_row}"].alignment = Alignment(horizontal="right", vertical="center")
                if p.get("format"):
                    ws[f"D{cur_row}"].number_format = p["format"]
                ws[f"E{cur_row}"].font = italic_font
                for c in ("B", "C", "D", "E"):
                    ws[f"{c}{cur_row}"].border = thin_border
                cur_row += 1
            cur_row += 1

        tbl = s_spec.get("table", {})
        headers = tbl.get("headers", [])
        rows = tbl.get("rows", [])
        formats = tbl.get("formats", [])
        summary_row = tbl.get("summary_row")

        if tbl.get("title"):
            ws[f"B{cur_row}"] = tbl["title"]
            ws[f"B{cur_row}"].font = section_font
            cur_row += 1

        if headers:
            hdr_row = cur_row
            ws.row_dimensions[hdr_row].height = 28
            for col_offset, h in enumerate(headers):
                cell = ws.cell(row=hdr_row, column=2 + col_offset, value=h)
                cell.fill = header_fill
                cell.font = header_font
                cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
                cell.border = thin_border
            cur_row += 1

            all_rows = list(rows)
            has_summary = bool(summary_row)
            if has_summary:
                all_rows.append(summary_row)

            for r_idx, r_vals in enumerate(all_rows):
                is_summary = has_summary and (r_idx == len(all_rows) - 1)
                ws.row_dimensions[cur_row].height = 22
                for c_idx in range(len(headers)):
                    val = r_vals[c_idx] if c_idx < len(r_vals) else ""
                    cell = ws.cell(row=cur_row, column=2 + c_idx, value=val)
                    cell.border = thin_border

                    if is_summary:
                        cell.fill = summary_fill
                        cell.font = bold_font
                    elif r_idx % 2 == 1:
                        cell.fill = zebra_fill
                        cell.font = regular_font
                    else:
                        cell.font = regular_font

                    val_str = str(val)
                    is_formula = val_str.startswith("=")
                    is_num = isinstance(val, (int, float)) or (is_formula and not val_str.upper().startswith("=IF("))
                    if c_idx == 0 and (isinstance(val, int) or len(val_str) <= 4):
                        cell.alignment = Alignment(horizontal="center", vertical="center")
                        if not is_summary:
                            cell.font = bold_font
                    elif is_num:
                        cell.alignment = Alignment(horizontal="right", vertical="center")
                        if not is_summary:
                            cell.font = bold_font
                    else:
                        cell.alignment = Alignment(horizontal="left", vertical="center", wrap_text=True)

                    if c_idx < len(formats) and formats[c_idx]:
                        cell.number_format = formats[c_idx]

                    upper_v = val_str.upper()
                    if any(tok in upper_v for tok in ("LULUS", "PASS", "MEMENUHI", "TERPENUHI", "VALID")) and not is_formula:
                        cell.fill = pass_fill
                        cell.font = pass_font
                        cell.alignment = Alignment(horizontal="center", vertical="center")
                    elif any(tok in upper_v for tok in ("GAGAL", "FAIL", "MELEBIHI", "DILANGGAR", "TIDAK VALID")) and not is_formula:
                        cell.fill = fail_fill
                        cell.font = fail_font
                        cell.alignment = Alignment(horizontal="center", vertical="center")

                cur_row += 1

            ws.freeze_panes = f"B{hdr_row + 1}"
            cur_row += 1

        assumptions = s_spec.get("assumptions", [])
        if assumptions:
            ws[f"B{cur_row}"] = s_spec.get("assumptions_title", "Asumsi & Sumber Data:")
            ws[f"B{cur_row}"].font = section_font
            cur_row += 1
            for note in assumptions:
                ws[f"B{cur_row}"] = note
                ws[f"B{cur_row}"].font = italic_font
                cur_row += 1

        # Auto-fit column widths cleanly without collapsing formulas
        for col in ws.columns:
            col_letter = get_column_letter(col[0].column)
            if col_letter == "A":
                ws.column_dimensions[col_letter].width = 4
                continue
            max_len = 8
            for cell in col:
                if cell.row in (2, 3) and cell.column == 2:
                    continue
                v = str(cell.value or "")
                if v.startswith("="):
                    max_len = max(max_len, 14)
                else:
                    longest_line = max(v.split("\n"), key=len) if v else ""
                    max_len = max(max_len, min(len(longest_line), 44))
            ws.column_dimensions[col_letter].width = min(max_len + 4, 48)

        # Clean landscape fit-to-1-page-wide print setup
        ws.page_setup.orientation = ws.ORIENTATION_LANDSCAPE
        ws.page_setup.paperSize = ws.PAPERSIZE_A4
        ws.sheet_properties.pageSetUpPr.fitToPage = True
        ws.page_setup.fitToWidth = 1
        ws.page_setup.fitToHeight = 0

    out_path.parent.mkdir(parents=True, exist_ok=True)
    wb.save(out_path)
    print(f"[OK] XLSX generated: {out_path} ({len(sheets_spec)} sheets, {out_path.stat().st_size / 1024:.1f} KB)")


def main() -> None:
    parser = argparse.ArgumentParser(description="Build formula-first XLSX workbook from JSON spec")
    parser.add_argument("--spec", required=True, help="Path to workbook_spec.json")
    parser.add_argument("--output", required=True, help="Output .xlsx file")
    args = parser.parse_args()
    build_workbook(Path(args.spec).resolve(), Path(args.output).resolve())


if __name__ == "__main__":
    main()
