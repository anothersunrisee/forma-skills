"""Inspect a user-provided .xlsx workbook to learn its sheet structure,
fonts, header fill colors, and column headers for reuse.

Usage:
    python inspect_template.py reference.xlsx [--out learned_xlsx.json]
"""

from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path

import openpyxl

LIGHT_TINTS = {"FFFFFF", "F8FAFC", "F4F7FA", "EDF2F7", "E2EFDA", "FCE4D6", "000000"}


def inspect_xlsx_template(path: Path) -> dict:
    wb = openpyxl.load_workbook(path, data_only=False)
    font_counts: Counter[str] = Counter()
    hdr_colors: Counter[str] = Counter()
    sheets_info = []

    for ws in wb.worksheets:
        formula_count = 0
        detected_headers = []
        for row in ws.iter_rows(max_row=40):
            non_empty = [c for c in row if c.value is not None and str(c.value).strip() != ""]
            row_fills = []
            for c in non_empty:
                if isinstance(c.value, str) and c.value.startswith("="):
                    formula_count += 1
                if c.font and c.font.name:
                    font_counts[c.font.name] += 1
                if c.fill and c.fill.fill_type == "solid" and c.fill.start_color and c.fill.start_color.rgb:
                    rgb = str(c.fill.start_color.rgb)[-6:].upper()
                    if len(rgb) == 6 and rgb not in LIGHT_TINTS:
                        row_fills.append(rgb)
                        hdr_colors[rgb] += 1

            if not detected_headers and len(non_empty) >= 3:
                has_header_fill = len(row_fills) >= 3 and len(set(row_fills)) == 1
                all_bold_text = all(
                    c.font and c.font.bold and isinstance(c.value, str) and not c.value.startswith("=")
                    for c in non_empty
                )
                if has_header_fill or all_bold_text:
                    detected_headers = [str(c.value).strip() for c in non_empty]

        sheets_info.append({
            "name": ws.title,
            "max_row": ws.max_row,
            "max_col": ws.max_column,
            "sample_formulas": formula_count,
            "detected_headers": detected_headers,
        })

    return {
        "source_template": path.name,
        "font": font_counts.most_common(1)[0][0] if font_counts else "Segoe UI",
        "header_color": hdr_colors.most_common(1)[0][0] if hdr_colors else "1F4E79",
        "sheets": sheets_info,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Extract layout & styling profile from a user .xlsx file")
    parser.add_argument("template", help="Path to reference .xlsx file")
    parser.add_argument("--out", default=None, help="Optional output JSON file path")
    args = parser.parse_args()

    profile = inspect_xlsx_template(Path(args.template).resolve())
    text = json.dumps(profile, indent=2, ensure_ascii=False)
    if args.out:
        out_p = Path(args.out).resolve()
        out_p.parent.mkdir(parents=True, exist_ok=True)
        out_p.write_text(text, encoding="utf-8")
        print(f"[OK] Extracted XLSX template profile -> {out_p}")
    else:
        print(text)


if __name__ == "__main__":
    main()
