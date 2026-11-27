#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.10"
# dependencies = ["pillow"]
# ///
"""Make Instagram pictures for a post that is not a blog post (see tools/instagram_manual.py).

    uv run tools/instagram_slides.py -o instagram/2026-11-27-nyd-launch --collage \\
        foxtrot.jpg:pad=Foxtrot fishbone.jpg=Fishbone plotter.jpg:pad=Plotter pallet.jpg:top=Pallet

Each photo becomes one 1080x1350 (4:5) JPEG, numbered in the order given (01.jpg, 02.jpg ...).
4:5 is the tallest shape Instagram allows, and every picture of a carousel must share one shape.
With --collage, 01.jpg is a grid of all the photos and the photos follow from 02.jpg.

Per photo, FILE[:MODE][=LABEL]:
    MODE   how it reaches 4:5: crop (centre), top / bottom / left / right (crop, keeping that
           side), pad (keep the whole photo, extend its own edges, stretched and blurred), or
           auto (the default: crop when that removes at most 12% of the photo, else pad)
    LABEL  a name written across the bottom (and on its collage cell)

Every picture carries the site's address across the top, in the same style as the blog's
Instagram pictures ([instagram] overlay in config/_default/params.toml); --no-band leaves it off.
Output has no metadata (no EXIF, no GPS).
"""
from __future__ import annotations

import argparse
import math
import tomllib
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

ROOT = Path(__file__).resolve().parent.parent
FONT = ROOT / "assets" / "fonts" / "DejaVuSans-Bold.ttf"
W, H = 1080, 1350
MODES = {"auto", "crop", "top", "bottom", "left", "right", "pad"}


def overlay_text():
    params = tomllib.loads((ROOT / "config" / "_default" / "params.toml").read_text())
    return params.get("instagram", {}).get("overlay", "")


def feather_mask(size, feather, axis):
    w, h = size
    m = Image.new("L", size, 255)
    d = ImageDraw.Draw(m)
    for i in range(feather):
        a = round(255 * (i + 1) / feather)
        if axis == "x":
            d.line((i, 0, i, h), fill=a)
            d.line((w - 1 - i, 0, w - 1 - i, h), fill=a)
        else:
            d.line((0, i, w, i), fill=a)
            d.line((0, h - 1 - i, w, h - 1 - i), fill=a)
    return m


def pad(im, edge=24, feather=20):
    """Fit the whole photo inside WxH and fill the rest with its own edges, stretched and blurred."""
    s = min(W / im.width, H / im.height)
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    w, h = im.size
    bg = Image.new("RGB", (W, H))
    if w < W:  # extend left and right
        p = (W - w) // 2 + feather
        bg.paste(im.crop((0, 0, edge, h)).resize((p, h)).filter(ImageFilter.GaussianBlur(6)), (0, (H - h) // 2))
        bg.paste(im.crop((w - edge, 0, w, h)).resize((p, h)).filter(ImageFilter.GaussianBlur(6)), (W - p, (H - h) // 2))
        bg.paste(im, ((W - w) // 2, (H - h) // 2), feather_mask(im.size, feather, "x"))
    else:      # extend top and bottom
        p = (H - h) // 2 + feather
        bg.paste(im.crop((0, 0, w, edge)).resize((w, p)).filter(ImageFilter.GaussianBlur(6)), ((W - w) // 2, 0))
        bg.paste(im.crop((0, h - edge, w, h)).resize((w, p)).filter(ImageFilter.GaussianBlur(6)), ((W - w) // 2, H - p))
        bg.paste(im, ((W - w) // 2, (H - h) // 2), feather_mask(im.size, feather, "y"))
    return bg


def crop(im, keep, w_out=W, h_out=H):
    """Scale to cover w_out x h_out, then crop, keeping the centre or the named side."""
    s = max(w_out / im.width, h_out / im.height)
    im = im.resize((math.ceil(im.width * s), math.ceil(im.height * s)), Image.LANCZOS)
    dx, dy = im.width - w_out, im.height - h_out
    x = {"left": 0, "right": dx}.get(keep, dx // 2)
    y = {"top": 0, "bottom": dy}.get(keep, dy // 2)
    return im.crop((x, y, x + w_out, y + h_out))


def to_slide(im, mode):
    if mode == "auto":
        r = im.width / im.height
        lost = 1 - min(r, W / H) / max(r, W / H)
        mode = "crop" if lost <= 0.12 else "pad"
    return pad(im) if mode == "pad" else crop(im, mode)


def band(im, box, text, size):
    """Darken and blur the area in box, then write text across its middle (white, bold)."""
    x0, y0, x1, y1 = box
    area = im.crop(box).filter(ImageFilter.GaussianBlur(10)).point(lambda v: max(0, v - 140))
    im.paste(area, (x0, y0))
    d = ImageDraw.Draw(im)
    d.text(((x0 + x1) / 2, (y0 + y1) / 2), text, font=ImageFont.truetype(str(FONT), size),
           fill="white", anchor="mm")


def top_band(im, text):
    band(im, (0, 0, im.width, round(im.width * 0.09)), text, round(im.width * 0.042))


def label(im, box, text):
    x0, y0, x1, y1 = box
    h = round((x1 - x0) * 0.085)
    band(im, (x0, y1 - h, x1, y1), text, round((x1 - x0) * 0.048))


def collage(slides, labels, top=0, bottom=0, gap=8):
    """A grid of the slides on a dark ground, between strips of height top and bottom kept for
    text (the address band, or --collage-top / --collage-bottom), so no text covers a photo."""
    n = len(slides)
    cols = 1 if n == 1 else 2 if n <= 4 else 3
    rows = math.ceil(n / cols)
    cw, ch = (W - gap * (cols - 1)) // cols, (H - top - bottom - gap * (rows - 1)) // rows
    out = Image.new("RGB", (W, H), "#111111")
    ox = (W - (cw * cols + gap * (cols - 1))) // 2
    oy = top + (H - top - bottom - (ch * rows + gap * (rows - 1))) // 2
    for i, (s, name) in enumerate(zip(slides, labels)):
        r, c = divmod(i, cols)
        x, y = ox + c * (cw + gap), oy + r * (ch + gap)
        out.paste(crop(s, "crop", cw, ch), (x, y))
        if name:
            label(out, (x, y, x + cw, y + ch), name)
    return out


def parse(arg):
    path, _, name = arg.partition("=")
    mode = "auto"
    if ":" in path and path.rsplit(":", 1)[1] in MODES:
        path, mode = path.rsplit(":", 1)
    return Path(path), mode, name.strip()


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("photos", nargs="+", help="FILE[:MODE][=LABEL], in posting order")
    ap.add_argument("-o", "--out", required=True, help="folder for the pictures, e.g. instagram/<date>-<slug>")
    ap.add_argument("--collage", action="store_true", help="start with a grid of all the photos")
    ap.add_argument("--collage-top", default="", metavar="TEXT",
                    help="headline across the top of the collage, instead of the site's address")
    ap.add_argument("--collage-bottom", default="", metavar="TEXT", help="line across the bottom of the collage")
    ap.add_argument("--no-band", action="store_true", help="leave the site's address off")
    a = ap.parse_args()

    specs = [parse(p) for p in a.photos]
    slides = [to_slide(ImageOps.exif_transpose(Image.open(p)).convert("RGB"), m) for p, m, _ in specs]
    names = [n for _, _, n in specs]
    text = "" if a.no_band else overlay_text()
    pictures = [(s, n, True) for s, n in zip(slides, names)]  # (picture, label, gets the address)
    if a.collage:
        strip, size = round(W * 0.09), round(W * 0.055)
        top = strip if (a.collage_top or text) else 0
        bottom = strip if a.collage_bottom else 0
        grid = collage(slides, names, top, bottom)
        if a.collage_top:
            band(grid, (0, 0, W, top), a.collage_top, size)
        if a.collage_bottom:
            band(grid, (0, H - bottom, W, H), a.collage_bottom, size)
        pictures.insert(0, (grid, "", not a.collage_top))
    if len(pictures) > 10:
        ap.error("Instagram takes at most 10 pictures per post")

    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    for i, (im, name, address) in enumerate(pictures, 1):
        im = im.copy()
        if name:
            label(im, (0, 0, W, H), name)
        if text and address:
            top_band(im, text)
        f = out / f"{i:02d}.jpg"
        im.save(f, "JPEG", quality=90, optimize=True, progressive=True)  # no exif= : no metadata
        print(f, im.size, f"{f.stat().st_size // 1024} KB")


if __name__ == "__main__":
    main()
