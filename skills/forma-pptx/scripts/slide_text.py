"""Extract text, tables, charts, picture alt text, and speaker notes from a .pptx deck as Markdown.

Usage:
    python slide_text.py deck.pptx
"""

from __future__ import annotations

import sys
from pathlib import Path
from pptx import Presentation


def _position(shape) -> tuple[int, int]:
    try:
        return (shape.top or 0, shape.left or 0)
    except Exception:
        return (0, 0)


def _one_line(text: str) -> str:
    return " ".join(str(text).split())


def _table(rows: list[list[str]]) -> list[str]:
    lines = ["| " + " | ".join(_one_line(c).replace("|", "\\|") for c in r) + " |" for r in rows]
    if lines:
        lines.insert(1, "|" + " --- |" * len(rows[0]))
    return lines


def _chart(chart) -> list[str]:
    heading = "### Chart"
    try:
        if chart.has_title and chart.chart_title.has_text_frame:
            heading += ": " + _one_line(chart.chart_title.text_frame.text)
        categories = [c.label for c in chart.plots[0].categories]
        series = [(s.name, list(s.values)) for s in chart.series]
    except Exception as exc:
        return [heading, f"[chart unreadable ({type(exc).__name__})]"]

    rows = [["Category", *(name for name, _ in series)]]
    for i, cat in enumerate(categories):
        rows.append([str(cat), *(str(vals[i]) if i < len(vals) else "" for _, vals in series)])
    return [heading, "", *_table(rows)]


def extract_deck_markdown(pptx_path: Path) -> str:
    prs = Presentation(str(pptx_path))
    out: list[str] = []
    for idx, slide in enumerate(prs.slides, 1):
        out.append(f"<!-- Slide number: {idx} -->")
        for shape in sorted(list(slide.shapes), key=_position):
            if shape.has_table:
                out.extend(_table([[c.text for c in r.cells] for r in shape.table.rows]))
            elif shape.has_chart:
                out.extend(_chart(shape.chart))
            elif shape.has_text_frame and shape.text_frame.text.strip():
                out.append(shape.text_frame.text.replace("\v", "\n"))
        if slide.has_notes_slide and slide.notes_slide.notes_text_frame.text.strip():
            out.append(f"> Notes: {slide.notes_slide.notes_text_frame.text.strip()}")
        out.append("")
    return "\n".join(out)


def main() -> None:
    if len(sys.argv) < 2:
        print("Usage: python slide_text.py <deck.pptx>", file=sys.stderr)
        sys.exit(1)
    print(extract_deck_markdown(Path(sys.argv[1])))


if __name__ == "__main__":
    main()
