"""Builds the cover, back-cover and sidebar images, in a light and a dark version.

Usage: python make_art.py
Source art: the soft blue ZAIS website gradients assets/setC-1.jpg ... setC-5.jpg.
- Cover and back cover: setC-3, cropped to A4 portrait (back cover mirrored).
- Sidebar: a 37 mm slice (34 mm visible after the 3 mm bleed) on the left of every inside
  page, taken from setC-1 ... setC-5 in turn, so the pattern changes from page to page.
- Dark version: the same images on a darker tone curve. Mid-tones drop a lot and highlights
  only a little, so the swirls keep their contrast ("movement") while the page reads darker.
Writes assets/light/ and assets/dark/: cover.jpg, back.jpg, page1.jpg ... page5.jpg.
"""
import pathlib
import numpy as np
from PIL import Image, ImageFilter

HERE = pathlib.Path(__file__).parent
DPI = 200
mm = lambda v: round(v / 25.4 * DPI)
W, H = mm(216), mm(303)          # A4 plus 3 mm bleed on every side
BAND = mm(34 + 3)
rng = np.random.default_rng(7)


def portrait(path, x_frac=0.38):
    im = Image.open(path).convert("RGB")
    sw, sh = im.size
    cw = round(sh * W / H)
    x0 = min(max(0, round(sw * x_frac)), sw - cw)
    return im.crop((x0, 0, x0 + cw, sh)).resize((W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(6))


def tone(im, dark):
    a = np.asarray(im).astype(np.float32) / 255
    if dark:
        lum = (a @ np.array([0.30, 0.55, 0.15], np.float32))[..., None] + 1e-4
        a = a * (lum ** 1.2 * 0.9 / lum) * lum ** 0.0   # darken by luminance only, hue kept
        a = a * 0.85 + np.array([2, 5, 34], np.float32) / 255 * 0.15  # settle the shadows into Dark Blue
    a = a * 255 + rng.integers(-4, 5, size=a.shape[:2])[..., None]  # grain against banding
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


for variant in ("light", "dark"):
    out = HERE / "assets" / variant
    out.mkdir(parents=True, exist_ok=True)
    dark = variant == "dark"
    cover = tone(portrait(HERE / "assets/setC-3.jpg"), dark)
    cover.save(out / "cover.jpg", quality=92)
    cover.transpose(Image.FLIP_LEFT_RIGHT).save(out / "back.jpg", quality=92)
    for i in range(1, 6):
        art = tone(portrait(HERE / f"assets/setC-{i}.jpg", 0.30), dark)
        pg = Image.new("RGB", (W, H), "white")
        pg.paste(art.crop((W // 2 - BAND // 2, 0, W // 2 + BAND // 2 + 1, H)), (0, 0))
        pg.save(out / f"page{i}.jpg", quality=90)
print("art written to", HERE / "assets")
