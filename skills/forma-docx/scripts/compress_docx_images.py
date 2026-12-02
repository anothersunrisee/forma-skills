"""Non-destructive image compressor for DOCX embedding.

Original source files are never modified. Optimized copies are written to cache_dir.
"""

from __future__ import annotations

import hashlib
import json
import os
import sys
from pathlib import Path

from PIL import Image

MAX_W_DETAIL = 2400
MAX_H_DETAIL = 6500
JPEG_QUALITY = 85


def compress_image(src_path: str | Path, cache_dir: str | Path | None = None) -> str:
    src = Path(src_path)
    if not src.exists():
        return str(src)

    target_dir = Path(cache_dir) if cache_dir else Path.cwd() / ".tmp_docx_images"
    target_dir.mkdir(parents=True, exist_ok=True)

    st = os.stat(src)
    sig = f"{src.resolve()}|{st.st_mtime_ns}|{st.st_size}|{MAX_W_DETAIL}|{JPEG_QUALITY}"
    key = hashlib.sha1(sig.encode("utf-8")).hexdigest()[:12]
    stem = src.stem

    cached_jpg = target_dir / f"{stem}_{key}.jpg"
    cached_png = target_dir / f"{stem}_{key}.png"
    if cached_jpg.exists():
        return str(cached_jpg)
    if cached_png.exists():
        return str(cached_png)

    with Image.open(src) as im:
        im.load()
        if im.mode in ("RGBA", "LA") or (im.mode == "P" and "transparency" in im.info):
            bg = Image.new("RGB", im.size, (255, 255, 255))
            rgba = im.convert("RGBA")
            bg.paste(rgba, mask=rgba.split()[3])
            rgb = bg
        else:
            rgb = im.convert("RGB")

        w, h = rgb.size
        scale = min(
            MAX_W_DETAIL / w if w > MAX_W_DETAIL else 1.0,
            MAX_H_DETAIL / h if h > MAX_H_DETAIL else 1.0,
        )
        if scale < 1.0:
            rgb = rgb.resize((max(1, int(round(w * scale))), max(1, int(round(h * scale)))), Image.Resampling.LANCZOS)

        tmp_jpg = target_dir / f"{stem}_{key}.jpg.tmp"
        rgb.save(tmp_jpg, format="JPEG", quality=JPEG_QUALITY, optimize=True, subsampling=0)
        jpg_size = tmp_jpg.stat().st_size

        tmp_png = target_dir / f"{stem}_{key}.png.tmp"
        pal = rgb.quantize(colors=128, method=Image.Quantize.FASTOCTREE)
        pal.save(tmp_png, format="PNG", optimize=True)
        png_size = tmp_png.stat().st_size

        if png_size <= jpg_size:
            tmp_jpg.unlink(missing_ok=True)
            cached_png.unlink(missing_ok=True)
            tmp_png.replace(cached_png)
            return str(cached_png)
        tmp_png.unlink(missing_ok=True)
        cached_jpg.unlink(missing_ok=True)
        tmp_jpg.replace(cached_jpg)
        return str(cached_jpg)


def main() -> None:
    raw = sys.stdin.read()
    paths = json.loads(raw) if raw.strip() else []
    result = {p: compress_image(p) for p in paths}
    print(json.dumps(result))


if __name__ == "__main__":
    main()
