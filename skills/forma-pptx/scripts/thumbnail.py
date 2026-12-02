"""Create a labeled thumbnail contact sheet of slides via LibreOffice + pdftoppm,
with automatic Windows Microsoft PowerPoint COM fallback when LibreOffice is absent.

Usage:
    python thumbnail.py deck.pptx --out slide_grid.jpg
"""

from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from PIL import Image, ImageDraw


def _render_via_powerpoint_com(pptx_path: Path, tmp_dir: Path) -> list[Path]:
    try:
        import win32com.client
    except ImportError:
        return []
    try:
        ppt = win32com.client.Dispatch("PowerPoint.Application")
        pres = ppt.Presentations.Open(str(pptx_path.resolve()), WithWindow=False)
        try:
            pres.Export(str(tmp_dir), "JPG", 960, 540)
        finally:
            pres.Close()
        imgs = sorted(
            tmp_dir.glob("*.JPG"),
            key=lambda p: int("".join(ch for ch in p.stem if ch.isdigit()) or "0"),
        )
        return imgs
    except Exception:
        return []


def make_grid(pptx_path: Path, out_path: Path, cols: int = 3) -> None:
    soffice = shutil.which("soffice") or shutil.which("libreoffice")
    pdftoppm = shutil.which("pdftoppm")

    with tempfile.TemporaryDirectory() as tmp:
        tmp_dir = Path(tmp)
        imgs: list[Path] = []

        if soffice and pdftoppm:
            subprocess.run([soffice, "--headless", "--convert-to", "pdf", "--outdir", str(tmp_dir), str(pptx_path)], check=True)
            pdf_file = tmp_dir / f"{pptx_path.stem}.pdf"
            subprocess.run([pdftoppm, "-jpeg", "-r", "120", str(pdf_file), str(tmp_dir / "slide")], check=True)
            imgs = sorted(tmp_dir.glob("slide-*.jpg"))
        elif sys.platform == "win32":
            imgs = _render_via_powerpoint_com(pptx_path, tmp_dir)

        if not imgs:
            print(
                "[INFO] Visual grid skipped: neither LibreOffice+pdftoppm nor Windows PowerPoint COM was available.",
                file=sys.stderr,
            )
            return

        tw, th, pad = 480, 270, 18
        rows = (len(imgs) + cols - 1) // cols
        sheet = Image.new("RGB", (cols * (tw + pad) + pad, rows * (th + pad + 22) + pad), (244, 246, 248))
        draw = ImageDraw.Draw(sheet)

        for idx, p in enumerate(imgs):
            r, c = divmod(idx, cols)
            x = pad + c * (tw + pad)
            y = pad + r * (th + pad + 22)
            with Image.open(p) as im:
                thumb = im.resize((tw, th), Image.Resampling.LANCZOS)
            sheet.paste(thumb, (x, y))
            draw.text((x + 4, y + th + 4), f"Slide {idx + 1}", fill=(30, 41, 59))

        out_path.parent.mkdir(parents=True, exist_ok=True)
        sheet.save(out_path, quality=92)
        print(f"[OK] Slide grid saved: {out_path} ({len(imgs)} slides)")


def main() -> None:
    parser = argparse.ArgumentParser(description="Render PPTX slide grid for Visual QA")
    parser.add_argument("pptx", help="Input .pptx file")
    parser.add_argument("--out", default="slide_grid.jpg", help="Output contact sheet image")
    parser.add_argument("--cols", type=int, default=3, help="Grid columns")
    args = parser.parse_args()
    make_grid(Path(args.pptx).resolve(), Path(args.out).resolve(), cols=args.cols)


if __name__ == "__main__":
    main()
