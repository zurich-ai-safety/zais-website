"""Cover thumbnail (English) and link-preview image per language from the site's PDFs.

Usage: python _tools/publications/make_covers.py   (needs Pillow and pdftoppm from poppler-utils)
"""
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image

repo = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[2]
tmp = Path(tempfile.mkdtemp())
out = repo / "assets/img/publications"
for code in ("en", "de", "fr"):
    pdf = repo / f"assets/pdf/zais-trust-but-verify-{code}.pdf"
    subprocess.run(["pdftoppm", "-f", "1", "-singlefile", "-scale-to-x", "1296", "-scale-to-y", "-1",
                    "-png", str(pdf), str(tmp / f"cover-{code}")], check=True)
    cover = Image.open(tmp / f"cover-{code}.png").convert("RGB")
    if code == "en":
        cover.resize((432, round(cover.size[1] * 432 / cover.size[0])), Image.LANCZOS).save(
            out / "trust-but-verify.webp", quality=88)
    c = cover.resize((1200, round(cover.size[1] * 1200 / cover.size[0])), Image.LANCZOS)
    top = round(c.size[1] * 0.40)
    name = "trust-but-verify-og.jpg" if code == "en" else f"trust-but-verify-og-{code}.jpg"
    c.crop((0, top, 1200, top + 630)).save(out / name, quality=86)
    print(name, (out / name).stat().st_size // 1024, "KB")
