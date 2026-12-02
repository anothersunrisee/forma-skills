"""Publication-Ready LaTeX (.tex) Exporter from Verified Markdown.

Supports:
- Native math ($...$ and $$...$$) preserved untouched for LaTeX compilation
- Publication-grade 300-DPI flowchart JSON blocks (```flowchart) rendered via render_flowchart.py
- Crisp booktabs tables, nested enumerate/itemize lists, framed figures, and hyperref
- Clean UTF-8 .tex output ready for pdflatex / xelatex / Overleaf

Usage:
    python build_latex.py --input paper.md --output paper.tex [--title "..."] [--author "..."]
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPT_DIR))

from render_flowchart import render_flowchart_spec


def tex_escape(text: str) -> str:
    """Escape LaTeX special characters outside inline $...$ math and `code`."""
    parts = re.split(r"(\$[^$\n]+?\$|`[^`\n]+?`)", text)
    out: list[str] = []
    for p in parts:
        if p.startswith("$") and p.endswith("$"):
            out.append(p)
        elif p.startswith("`") and p.endswith("`"):
            inner = p[1:-1].replace("\\", r"\textbackslash{}").replace("_", r"\_").replace("%", r"\%")
            out.append(rf"\texttt{{{inner}}}")
        else:
            s = p.replace("\\", r"\textbackslash{}")
            for ch, rep in (("&", r"\&"), ("%", r"\%"), ("#", r"\#"), ("_", r"\_"), ("{", r"\{"), ("}", r"\}")):
                s = s.replace(ch, rep)
            s = re.sub(r"\*\*([^*]+)\*\*", r"\\textbf{\1}", s)
            s = re.sub(r"\*([^*]+)\*", r"\\textit{\1}", s)
            out.append(s)
    return "".join(out)


def md_to_latex(md_path: Path, out_tex: Path, title: str, author: str, affiliation: str) -> None:
    raw = md_path.read_text(encoding="utf-8").replace("\r\n", "\n")
    fig_dir = out_tex.parent / "figures"
    lines = raw.split("\n")

    body: list[str] = []
    i = 0
    fig_idx = 0
    in_ul = False
    in_ol = False

    def close_lists() -> None:
        nonlocal in_ul, in_ol
        if in_ul:
            body.append(r"\end{itemize}")
            in_ul = False
        if in_ol:
            body.append(r"\end{enumerate}")
            in_ol = False

    while i < len(lines):
        line = lines[i]
        s = line.strip()

        if s == "---":
            close_lists()
            i += 1
            continue

        if s.startswith("```flowchart"):
            close_lists()
            i += 1
            buf = []
            while i < len(lines) and lines[i].strip() != "```":
                buf.append(lines[i])
                i += 1
            fig_idx += 1
            png_out = fig_dir / f"flowchart_{fig_idx:02d}.png"
            render_flowchart_spec(json.loads("\n".join(buf)), png_out)
            body.append(rf"\begin{{figure}}[htbp]\centering\includegraphics[width=0.92\linewidth]{{figures/{png_out.name}}}\end{{figure}}")
            i += 1
            continue

        if s.startswith("$$"):
            close_lists()
            if s.endswith("$$") and len(s) > 4:
                body.append(r"\begin{equation}")
                body.append(s[2:-2].strip())
                body.append(r"\end{equation}")
            else:
                i += 1
                eq_buf = []
                while i < len(lines) and not lines[i].strip().endswith("$$"):
                    eq_buf.append(lines[i])
                    i += 1
                body.append(r"\begin{equation}")
                body.append("\n".join(eq_buf))
                body.append(r"\end{equation}")
            i += 1
            continue

        if m := re.match(r"^(#{1,4})\s+(.+)$", s):
            close_lists()
            lvl = len(m.group(1))
            cmd = {1: "section", 2: "subsection", 3: "subsubsection", 4: "paragraph"}[lvl]
            body.append(rf"\{cmd}{{{tex_escape(m.group(2))}}}")
            i += 1
            continue

        if m := re.match(r"^!\[([^\]]*)\]\(([^)]+)\)$", s):
            close_lists()
            cap, path_s = m.group(1), m.group(2)
            body.append(rf"\begin{{figure}}[htbp]\centering\includegraphics[width=0.90\linewidth]{{{path_s}}}\caption{{{tex_escape(cap)}}}\end{{figure}}")
            i += 1
            continue

        if s.startswith("|") and i + 1 < len(lines) and re.match(r"^\|[\s:|\-]+\|$", lines[i + 1].strip()):
            close_lists()
            tbl_rows = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                row_s = lines[i].strip()
                if not re.match(r"^\|[\s:|\-]+\|$", row_s):
                    tbl_rows.append([c.strip() for c in row_s.strip("|").split("|")])
                i += 1
            if tbl_rows:
                ncols = len(tbl_rows[0])
                col_spec = "l" * ncols
                body.append(r"\begin{table}[htbp]\centering\small")
                body.append(rf"\begin{{tabular}}{{{col_spec}}}")
                body.append(r"\toprule")
                body.append(" & ".join(rf"\textbf{{{tex_escape(c)}}}" for c in tbl_rows[0]) + r" \\")
                body.append(r"\midrule")
                for r in tbl_rows[1:]:
                    padded = r + [""] * (ncols - len(r))
                    body.append(" & ".join(tex_escape(c) for c in padded[:ncols]) + r" \\")
                body.append(r"\bottomrule")
                body.append(r"\end{tabular}\end{table}")
            continue

        if m := re.match(r"^[-*]\s+(.+)$", s):
            if in_ol:
                body.append(r"\end{enumerate}")
                in_ol = False
            if not in_ul:
                body.append(r"\begin{itemize}")
                in_ul = True
            body.append(rf"  \item {tex_escape(m.group(1))}")
            i += 1
            continue

        if m := re.match(r"^\d+\.\s+(.+)$", s):
            if in_ul:
                body.append(r"\end{itemize}")
                in_ul = False
            if not in_ol:
                body.append(r"\begin{enumerate}")
                in_ol = True
            body.append(rf"  \item {tex_escape(m.group(1))}")
            i += 1
            continue

        close_lists()
        if s:
            body.append(tex_escape(s))
        else:
            body.append("")
        i += 1

    close_lists()

    tex = rf"""\documentclass[12pt,a4paper]{{article}}
\usepackage[utf8]{{inputenc}}
\usepackage[T1]{{fontenc}}
\usepackage{{amsmath,amssymb}}
\usepackage{{booktabs}}
\usepackage{{graphicx}}
\usepackage{{geometry}}
\usepackage{{hyperref}}
\geometry{{left=3.5cm,top=3.0cm,right=3.0cm,bottom=3.0cm}}

\title{{{tex_escape(title)}}}
\author{{{tex_escape(author)}\\ \small {tex_escape(affiliation)}}}
\date{{\today}}

\begin{{document}}
\maketitle

{chr(10).join(body)}

\end{{document}}
"""
    out_tex.parent.mkdir(parents=True, exist_ok=True)
    out_tex.write_text(tex, encoding="utf-8")
    print(f"[OK] LaTeX generated: {out_tex} ({out_tex.stat().st_size / 1024:.1f} KB)")


def main() -> None:
    parser = argparse.ArgumentParser(description="Export verified Markdown (+ flowcharts + math + tables) to LaTeX .tex")
    parser.add_argument("--input", required=True, help="Input Markdown file")
    parser.add_argument("--output", required=True, help="Output .tex file")
    parser.add_argument("--title", default="Academic Manuscript", help="Document title")
    parser.add_argument("--author", default="Author Name", help="Author name")
    parser.add_argument("--affiliation", default="Department / University", help="Affiliation")
    args = parser.parse_args()
    md_to_latex(Path(args.input).resolve(), Path(args.output).resolve(), args.title, args.author, args.affiliation)


if __name__ == "__main__":
    main()
