"""Hero and closing-band art for the publication pages, from the template's gradients.

Usage: python _tools/publications/make_web_art.py   (needs Pillow and numpy)
Writes assets/img/publications/tbv-hero-1..5.webp (the five crossfading hero layers)
and tbv-closing.webp (mirrored, like the PDF's back cover). Only needed if the art changes.
"""
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

HERE = Path(__file__).resolve().parent
out = HERE.parents[1] / "assets/img/publications"
art = HERE / "pdf-template/assets"
rng = np.random.default_rng(7)


def grain(im: Image.Image) -> Image.Image:
    a = np.asarray(im).astype(np.int16) + rng.integers(-3, 4, size=im.size[::-1])[..., None]
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def frame(src: Path, x: float, y: float, zoom: float, mirror: bool = False,
          size: tuple[int, int] = (1600, 800)) -> Image.Image:
    im = Image.open(src).convert("RGB")
    if mirror:
        im = im.transpose(Image.FLIP_LEFT_RIGHT)
    sw, sh = im.size
    cw = sw / zoom
    ch = cw * size[1] / size[0]
    if ch > sh:
        ch = sh
        cw = ch * size[0] / size[1]
    x0 = (sw - cw) * x
    y0 = (sh - ch) * y
    im = im.crop((round(x0), round(y0), round(x0 + cw), round(y0 + ch)))
    im = im.resize(size, Image.LANCZOS).filter(ImageFilter.GaussianBlur(10))
    return grain(im)


spots = [(1, 0.30, 0.5), (2, 0.45, 0.4), (3, 0.38, 0.5), (4, 0.55, 0.6), (5, 0.25, 0.5)]
for i, (n, x, y) in enumerate(spots, 1):
    frame(art / f"setC-{n}.jpg", x, y, 1.6).save(out / f"tbv-hero-{i}.webp", quality=80)
frame(art / "setC-3.jpg", 0.38, 0.5, 1.6, mirror=True).save(out / "tbv-closing.webp", quality=80)
print("art written to", out)
