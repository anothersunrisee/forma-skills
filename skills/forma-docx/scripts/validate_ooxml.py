"""Standalone OOXML & Anti-Slop Deliverable Validator for .docx, .pptx, and .xlsx.

Checks:
1. ZIP integrity and forbidden folder entries ('*/') that break cloud co-editing.
2. XML well-formedness across all XML/rels parts using defusedxml.
3. Leftover placeholders (TODO, XXX, lorem ipsum, [insert ...]).
4. Raw markdown artifacts leaked into rendered text (**, ```, | --- |).
5. Em-dash (U+2014) or stray en-dash (U+2013) prose leaks.
"""

from __future__ import annotations

import argparse
import re
import sys
import zipfile
from pathlib import Path
from xml.etree import ElementTree as StdET

import defusedxml.ElementTree as ET

PLACEHOLDER_RE = re.compile(r"\b(?:TODO|FIXME|lorem|ipsum)\b|\bx{3,}\b|\[insert\b", re.I)
RAW_MD_RE = re.compile(r"\*\*[^*\n]+\*\*|```|\|\s*---+\s*\|")
EM_DASH = "\u2014"
EN_DASH_PROSE_RE = re.compile(r"(?<!\d)\u2013|\u2013(?!\d)")


def extract_visible_text(zf: zipfile.ZipFile, ext: str) -> list[tuple[str, str]]:
    texts: list[tuple[str, str]] = []
    if ext in (".docx", ".dotx"):
        targets = [n for n in zf.namelist() if n.startswith("word/") and n.endswith(".xml")]
    elif ext in (".pptx", ".potx"):
        targets = [n for n in zf.namelist() if re.match(r"ppt/(slides/slide|notesSlides/notesSlide)\d+\.xml$", n)]
    elif ext in (".xlsx", ".xltx"):
        targets = [n for n in zf.namelist() if n in ("xl/sharedStrings.xml",) or re.match(r"xl/worksheets/sheet\d+\.xml$", n)]
    else:
        targets = []

    for name in sorted(targets):
        try:
            root = ET.fromstring(zf.read(name))
        except Exception:
            continue
        chunks = [el.text for el in root.iter() if el.text and el.text.strip()]
        if chunks:
            texts.append((name, " ".join(chunks)))
    return texts


def validate_file(path: Path, allow_en_dash: bool = False) -> int:
    if not path.exists():
        print(f"[ERROR] File not found: {path}", file=sys.stderr)
        return 2

    ext = path.suffix.lower()
    errors: list[str] = []
    warnings: list[str] = []

    try:
        with zipfile.ZipFile(path, "r") as zf:
            bad = zf.testzip()
            if bad is not None:
                errors.append(f"Corrupt ZIP entry: {bad}")

            folder_entries = [n for n in zf.namelist() if n.endswith("/")]
            if folder_entries:
                warnings.append(f"ZIP contains {len(folder_entries)} directory entries (can cause cloud co-edit issues)")

            for name in zf.namelist():
                if name.endswith(".xml") or name.endswith(".rels"):
                    try:
                        ET.fromstring(zf.read(name))
                    except Exception as exc:
                        errors.append(f"Malformed XML in {name}: {exc}")

            for part_name, text in extract_visible_text(zf, ext):
                if m := PLACEHOLDER_RE.search(text):
                    errors.append(f"Placeholder leak in {part_name}: '{m.group(0)}'")
                if m := RAW_MD_RE.search(text):
                    warnings.append(f"Possible raw Markdown artifact in {part_name}: '{m.group(0)[:40]}'")
                if EM_DASH in text:
                    warnings.append(f"Em-dash (U+2014) found in {part_name}")
                if not allow_en_dash and EN_DASH_PROSE_RE.search(text):
                    warnings.append(f"Non-range en-dash (U+2013) found in {part_name}")

                # Check Excel formula error values cached in cells
                if ext in (".xlsx", ".xltx"):
                    for err_tok in ("#REF!", "#DIV/0!", "#VALUE!", "#NAME?", "#N/A", "#NUM!"):
                        if err_tok in text:
                            errors.append(f"Excel error token '{err_tok}' in {part_name}")
    except zipfile.BadZipFile:
        errors.append("Not a valid ZIP/OOXML archive")

    print(f"Validation report for: {path.name}")
    print(f"  Errors: {len(errors)} | Warnings: {len(warnings)}")
    for e in errors:
        print(f"  [FAIL] {e}")
    for w in warnings:
        print(f"  [WARN] {w}")

    if not errors and not warnings:
        print("  [PASS] Clean OOXML and zero anti-slop leaks.")
    return 1 if errors else 0


def main() -> None:
    parser = argparse.ArgumentParser(description="Validate OOXML integrity and anti-slop cleanliness")
    parser.add_argument("path", help="Path to .docx, .pptx, or .xlsx file")
    parser.add_argument("--allow-en-dash", action="store_true", help="Suppress warnings for non-numeric en-dashes")
    args = parser.parse_args()
    sys.exit(validate_file(Path(args.path), allow_en_dash=args.allow_en_dash))


if __name__ == "__main__":
    main()
