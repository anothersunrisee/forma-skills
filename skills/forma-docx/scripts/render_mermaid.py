"""Render ```mermaid code blocks into crisp PNG files via Kroki.

Can be imported as a module (`render_mermaid_block`) or run via CLI:
    python render_mermaid.py --input report.md --out-dir .tmp_mermaid
"""

from __future__ import annotations

import argparse
import hashlib
import json
import struct
import time
import urllib.request
from pathlib import Path

KROKI_URL = "https://kroki.io/mermaid/png"
MERMAID_INIT = (
    "%%{init: "
    + json.dumps({"flowchart": {"wrappingWidth": 520, "nodeSpacing": 28, "rankSpacing": 36}})
    + "}%%\n"
)


def normalize_mermaid(code: str) -> str:
    stripped = code.lstrip()
    if stripped.startswith("%%{init") or stripped.startswith("gantt"):
        return code
    return MERMAID_INIT + code


def extract_mermaid_blocks(md_text: str) -> list[str]:
    lines = md_text.replace("\r\n", "\n").split("\n")
    blocks: list[str] = []
    i = 0
    while i < len(lines):
        if lines[i].strip().startswith("```mermaid"):
            i += 1
            buf: list[str] = []
            while i < len(lines) and lines[i].strip() != "```":
                buf.append(lines[i])
                i += 1
            blocks.append("\n".join(buf))
        i += 1
    return blocks


def render_mermaid_block(code: str, cache_dir: Path, name_prefix: str = "diagram") -> Path:
    cache_dir.mkdir(parents=True, exist_ok=True)
    payload = normalize_mermaid(code)
    code_hash = hashlib.sha256(payload.encode("utf-8")).hexdigest()[:16]
    out_png = cache_dir / f"{name_prefix}_{code_hash}.png"
    hash_file = cache_dir / f"{name_prefix}_{code_hash}.sha256"

    if out_png.exists() and hash_file.exists() and hash_file.read_text(encoding="utf-8").strip() == code_hash:
        raw = out_png.read_bytes()
        if len(raw) >= 24 and raw[:8] == b"\x89PNG\r\n\x1a\n":
            return out_png

    last_err: Exception | None = None
    for attempt in range(3):
        try:
            req = urllib.request.Request(
                KROKI_URL,
                data=payload.encode("utf-8"),
                headers={
                    "Content-Type": "text/plain; charset=utf-8",
                    "User-Agent": "fajarahnf-skills-docx/1.0",
                },
            )
            with urllib.request.urlopen(req, timeout=25) as resp:
                png = resp.read()
            if len(png) < 24 or png[:8] != b"\x89PNG\r\n\x1a\n":
                raise RuntimeError("Kroki response is not a valid PNG")
            out_png.write_bytes(png)
            hash_file.write_text(code_hash, encoding="utf-8")
            return out_png
        except Exception as exc:
            last_err = exc
            time.sleep(1.5 * (attempt + 1))

    raise RuntimeError(f"Failed to render Mermaid via Kroki: {last_err}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Render Mermaid blocks from Markdown to PNG via Kroki")
    parser.add_argument("--input", required=True, help="Path to Markdown file")
    parser.add_argument("--out-dir", default=".tmp_mermaid", help="Output cache directory")
    args = parser.parse_args()

    md_path = Path(args.input).resolve()
    out_dir = Path(args.out_dir).resolve()
    blocks = extract_mermaid_blocks(md_path.read_text(encoding="utf-8"))
    results = []
    for idx, block in enumerate(blocks, 1):
        png_path = render_mermaid_block(block, out_dir, name_prefix=f"{md_path.stem}_{idx:02d}")
        raw = png_path.read_bytes()
        w, h = struct.unpack(">II", raw[16:24])
        results.append({"index": idx, "path": str(png_path), "width": w, "height": h})
        print(f"[OK] Diagram {idx}: {png_path.name} ({w}x{h})")
    if not results:
        print("[INFO] No ```mermaid blocks found.")


if __name__ == "__main__":
    main()
