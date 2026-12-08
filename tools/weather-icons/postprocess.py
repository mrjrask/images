#!/usr/bin/env python3
"""Turn raw 1024px Draw Things renders (pink/magenta background) into transparent,
square, tiered icons in the images-repo layout:
  OUT/standard/WeatherKit/NAME.png (128x128), OUT/720plus/... (256), OUT/1080plus/... (512)
and write OUT/review-sheet.png comparing old vs new on dark and light backgrounds.

Usage: python3 postprocess.py RAW_DIR OUT_DIR [OLD_ICON_DIR]
"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

TIERS = {"standard": 128, "720plus": 256, "1080plus": 512}


def key_out(im):
    a = np.asarray(im.convert("RGB")).astype(np.float32)
    edge = np.concatenate([a[:6].reshape(-1, 3), a[-6:].reshape(-1, 3),
                           a[:, :6].reshape(-1, 3), a[:, -6:].reshape(-1, 3)])
    bg = np.median(edge, axis=0)
    dist = np.linalg.norm(a - bg, axis=-1)
    alpha = np.clip((dist - 50) / 80, 0, 1)          # 0 near bg colour, 1 when clearly different
    # Weather icons never contain magenta: the more magenta a pixel is, the more background it is.
    mag = np.clip(np.minimum(a[..., 0], a[..., 2]) - a[..., 1], 0, None)
    mbg = max(float(min(bg[0], bg[2]) - bg[1]), 1.0)
    alpha = np.minimum(alpha, np.clip((0.55 - mag / mbg) / 0.35, 0, 1))
    # Un-premultiply the background out of semi-transparent edge pixels.
    al = np.maximum(alpha, 1e-3)[..., None]
    fg = np.where(alpha[..., None] > 0.98, a, np.clip((a - (1 - al) * bg) / al, 0, 255))
    # Despill: strip any remaining magenta cast (pink rims, pink-tinted moons).
    m2 = np.clip(np.minimum(fg[..., 0], fg[..., 2]) - fg[..., 1], 0, None)[..., None]
    fg = fg.copy(); fg[..., 0:1] -= m2; fg[..., 2:3] -= m2
    img = Image.fromarray(np.dstack([np.clip(fg, 0, 255), alpha * 255]).astype(np.uint8), "RGBA")
    a8 = img.getchannel("A").filter(ImageFilter.MedianFilter(3)).filter(ImageFilter.MinFilter(3))
    img.putalpha(a8)                                  # 1px erode at 1024px removes the last rim
    return img


def square(img, pad=0.06):
    box = img.getchannel("A").point(lambda v: 255 if v > 24 else 0).getbbox()
    if box:
        img = img.crop(box)
    side = int(max(img.size) * (1 + 2 * pad))
    c = Image.new("RGBA", (side, side), (0, 0, 0, 0))
    c.alpha_composite(img, ((side - img.width) // 2, (side - img.height) // 2))
    return c


def sheet(names, out_dir, old_dir):
    cell, cols = 150, 4      # each entry: old | new on dark | new on light
    w = cols * cell * 3
    rows = (len(names) + cols - 1) // cols
    s = Image.new("RGBA", (w, rows * (cell + 18)), (255, 255, 255, 255))
    d = ImageDraw.Draw(s)
    for i, n in enumerate(names):
        x0, y0 = (i % cols) * cell * 3, (i // cols) * (cell + 18)
        new = Image.open(out_dir / "720plus" / "WeatherKit" / f"{n}.png").resize((128, 128), Image.LANCZOS)
        panels = []
        old_p = old_dir / f"{n}.png" if old_dir else None
        old = Image.open(old_p).convert("RGBA").resize((128, 128), Image.LANCZOS) if old_p and old_p.exists() else None
        for j, (bgc, icon) in enumerate([((0, 0, 0, 255), old), ((0, 0, 0, 255), new), ((235, 235, 235, 255), new)]):
            d.rectangle([x0 + j * cell, y0, x0 + (j + 1) * cell - 2, y0 + cell - 2], fill=bgc)
            if icon is not None:
                s.alpha_composite(icon, (x0 + j * cell + 11, y0 + 11))
        d.text((x0 + 4, y0 + cell + 2), f"{n}  (old | new dark | new light)", fill=(0, 0, 0, 255))
    s.convert("RGB").save(out_dir / "review-sheet.png", optimize=True)


def main(raw, out, old=None):
    raw, out = Path(raw), Path(out)
    old = Path(old) if old else None
    names = []
    for f in sorted(raw.glob("*.png")):
        icon = square(key_out(Image.open(f)))
        for tier, px in TIERS.items():
            d = out / tier / "WeatherKit"
            d.mkdir(parents=True, exist_ok=True)
            icon.resize((px, px), Image.LANCZOS).save(d / f.name, optimize=True)
        names.append(f.stem)
        print(f.name)
    sheet(names, out, old)
    print("done", len(names))


if __name__ == "__main__":
    main(*sys.argv[1:4])
