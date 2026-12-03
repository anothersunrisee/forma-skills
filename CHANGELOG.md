# Changelog

## [1.2.0] - 2026-12-03

### Added
- **True Template Clone (`clone_docx.py`)**: Exact `.docx` style, header/footer, and cover preservation (`--keep-cover`, `--analyze`, `--replace`).
- **ISO 5807 300-DPI Flowchart Renderer (`render_flowchart.py`)**: 2x supersampled LANCZOS rendering with authentic `terminator`, `io` (parallelogram), `process`, `decision` (diamond with feedback loop), `document` (wavy bottom), `database` (cylinder), `subprocess`, and `split_row` symbols.
- **Cross-Platform PPTX Transitions & Staged Animations (`apply_animations.py`, `build_pptx_from_spec.py`)**: Native OOXML `<p:transition>` (`fade`, `push`, `wipe`, `split`, `cover`, `pull`, `cut`, `morph`) and staged `<p:timing>` (`FLOAT`, `FADE`, `WIPE`, `ZOOM`) working on Windows, macOS, and Linux without requiring COM.
- **LaTeX Support (`build_latex.py`)**: Clean `.tex` manuscript export with math equations, tables, and embedded 300-DPI flowcharts.
- **Merged Academic & Humanizer Rigor (`forma-audit`)**: Combines `humanizer-indonesia` (`metrik.py`, Uji Kalke 5b, voice calibration) with `academic-paper` and `nature-writing` evidence protocols.
- **BYOT Inspection (`inspect_template.py`)**: Style and layout extraction for `.docx`, `.pptx`/`.potx`, and `.xlsx` reference files.
- **NPX Installer (`bin/cli.js`)**: Zero-dependency installer supporting `npx skills add anothersunrisee/forma-skills` and `npx github:anothersunrisee/forma-skills`.
