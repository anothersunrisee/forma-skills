"""Audit an Excel (.xlsx) workbook for formula usage, error tokens, and anti-slop leaks.

Usage:
    python audit_xlsx.py workbook.xlsx
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

import openpyxl

ERROR_TOKENS = ("#REF!", "#DIV/0!", "#VALUE!", "#NAME?", "#N/A", "#NUM!")
PLACEHOLDER_RE = re.compile(r"\b(?:TODO|FIXME|lorem|ipsum)\b|\bx{3,}\b|\[insert\b", re.I)
SUMMARY_LABEL_RE = re.compile(r"^\s*(?:total|rerata|rata-rata|average|jumlah|selisih|grand total)\b", re.I)


def audit_workbook(xlsx_path: Path) -> int:
    if not xlsx_path.exists():
        print(f"[ERROR] File not found: {xlsx_path}", file=sys.stderr)
        return 2

    wb = openpyxl.load_workbook(xlsx_path, data_only=False)
    errors: list[str] = []
    warnings: list[str] = []
    formula_count = 0

    for ws in wb.worksheets:
        for row in ws.iter_rows():
            col_b = str(row[1].value or "") if len(row) > 1 else ""
            is_param_row = bool(re.match(r"^(?:P\d+|Plafon|Target|Param)\b", col_b, re.I))
            row_has_summary_label = (not is_param_row) and any(
                isinstance(c.value, str) and SUMMARY_LABEL_RE.search(c.value) for c in row[:4]
            )
            for cell in row:
                val = cell.value
                if isinstance(val, str):
                    if val.startswith("="):
                        formula_count += 1
                    for err in ERROR_TOKENS:
                        if err in val:
                            errors.append(f"{ws.title}!{cell.coordinate}: Excel error token '{err}'")
                    if m := PLACEHOLDER_RE.search(val):
                        errors.append(f"{ws.title}!{cell.coordinate}: Placeholder '{m.group(0)}'")
                    if "\u2014" in val:
                        warnings.append(f"{ws.title}!{cell.coordinate}: Em-dash found")
                elif row_has_summary_label and isinstance(val, (int, float)) and cell.column > 2:
                    warnings.append(
                        f"{ws.title}!{cell.coordinate}: Numeric value '{val}' in summary row is hardcoded instead of a formula"
                    )

    print(f"Spreadsheet audit for: {xlsx_path.name}")
    print(f"  Sheets: {len(wb.worksheets)} | Active formulas: {formula_count}")
    print(f"  Errors: {len(errors)} | Warnings: {len(warnings)}")
    for e in errors:
        print(f"  [FAIL] {e}")
    for w in warnings:
        print(f"  [WARN] {w}")

    if formula_count == 0:
        warnings.append("Workbook contains zero Excel formulas (=...). Verify calculations are not hardcoded.")
        print("  [WARN] Workbook contains zero Excel formulas.")

    if not errors and not warnings:
        print("  [PASS] Formula-driven and zero error tokens.")
    return 1 if errors else 0


def main() -> None:
    parser = argparse.ArgumentParser(description="Audit XLSX formulas and anti-slop cleanliness")
    parser.add_argument("path", help="Path to .xlsx file")
    args = parser.parse_args()
    sys.exit(audit_workbook(Path(args.path)))


if __name__ == "__main__":
    main()
