"""Whitespace-aware vertical slicer for extra-tall diagrams in DOCX generation.

Can be imported (`slice_tall_image`) or invoked with JSON array on stdin.
"""

from __future__ import annotations

import hashlib
import json
import os
import sys
from pathlib import Path

import numpy as np
from PIL import Image


def slice_tall_image(src_path: str | Path, slice_dir: str | Path | None = None) -> list[str]:
    src = Path(src_path)
    if not src.exists():
        return [str(src)]

    target_dir = Path(slice_dir) if slice_dir else src.parent / "slices"

    with Image.open(src) as im:
        im.load()
        rgba = im.convert("RGBA")
        w, h = rgba.size
        if h <= int(w * 1.55) or h < 1100:
            return [str(src)]

        bg = Image.new("RGB", (w, h), (255, 255, 255))
        bg.paste(rgba, mask=rgba.split()[3])
        arr = np.array(bg)

        # Cut across rows with fewest ink pixels so text boxes stay intact.
        nonwhite_per_row = (arr.min(axis=2) < 245).sum(axis=1)
        max_slice_h = max(int(w * 1.15), 750)

        cuts = [0]
        cur = 0
        while cur + max_slice_h < h - 80:
            lo = cur + int(max_slice_h * 0.45)
            hi = min(cur + max_slice_h, h - 1)
            win = nonwhite_per_row[lo : hi + 1]
            min_val = int(win.min())
            candidates = np.where(win <= min_val + 4)[0]
            cut = lo + int(candidates[-1])
            cuts.append(cut)
            cur = cut
        cuts.append(h)

        if len(cuts) <= 2:
            return [str(src)]

        target_dir.mkdir(parents=True, exist_ok=True)
        st = os.stat(src)
        sig = hashlib.sha1(f"{src.resolve()}|{st.st_mtime_ns}|{w}x{h}".encode("utf-8")).hexdigest()[:10]
        stem = src.stem

        out_paths: list[str] = []
        for idx in range(len(cuts) - 1):
            y0, y1 = cuts[idx], cuts[idx + 1]
            out_file = target_dir / f"{stem}_{sig}_part{idx + 1}.png"
            if not out_file.exists():
                crop = bg.crop((0, y0, w, y1))
                crop.save(out_file, format="PNG", optimize=True)
            out_paths.append(str(out_file))
        return out_paths


def main() -> None:
    raw = sys.stdin.read()
    paths = json.loads(raw) if raw.strip() else []
    result = {p: slice_tall_image(p) for p in paths}
    print(json.dumps(result))


if __name__ == "__main__":
    main()
