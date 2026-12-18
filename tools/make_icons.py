#!/usr/bin/env python3
"""Regenerate the project icon set from codbox.png (the salmon-fillet "C" mark).

Produces, in website/:
  favicon.ico                 16/24/32/48, transparent outside the disc
  apple-touch-icon.png        180
  icon_shadow_192.png         192  (manifest purpose "any")
  icon_maskable_192.png       192  (manifest purpose "maskable", safe-zone padded)
  icon_windows_150.png        150  (browserconfig / Windows tile)
and website/theme_resources/codbox_logo.png (96, used by the cod salmon theme
and anywhere the mark is needed inline).

Usage: python3 tools/make_icons.py [--src codbox.png] [--dry-run]
"""
import argparse
import os

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter

SRC_DEFAULT = "codbox.png"
OUT_DIR = "website"
THEME_LOGO = "website/theme_resources/codbox_logo.png"


def fit_disc(im: Image.Image):
    """Find the artwork disc: center + radius, from the extent of non-black pixels."""
    gray = im.convert("L")
    # threshold high: the mark carries a soft drop-shadow glow out to the canvas
    # edge, which would inflate the bounding box and shrink the mark in the tile.
    bbox = gray.point(lambda p: 255 if p > 90 else 0).getbbox()
    if bbox is None:
        raise SystemExit("no artwork found in source image")
    x0, y0, x1, y1 = bbox
    w, h = x1 - x0, y1 - y0
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    r = max(w, h) / 2
    return (cx, cy, r), bbox


def square_crop(im: Image.Image, centre, radius, pad=0.04):
    """Crop a square around the disc, padded, keeping the artwork centred."""
    cx, cy, r = centre
    half = r * (1 + pad)
    box = (cx - half, cy - half, cx + half, cy + half)
    canvas = Image.new("RGB", im.size, (0, 0, 0))
    canvas.paste(im, (0, 0))
    return canvas.crop(box)


def disc_mask(size: int, inset=0.0, feather=1.5):
    """Circular alpha mask for a square canvas of `size`."""
    m = Image.new("L", (size, size), 0)
    d = ImageDraw.Draw(m)
    k = size * inset
    d.ellipse([k, k, size - k, size - k], fill=255)
    if feather > 0:
        from PIL.ImageFilter import GaussianBlur
        m = m.filter(GaussianBlur(feather))
    return m


def render(src: Image.Image, size: int, *, inset=0.0, tile=None, feather=1.5):
    """Art cropped to a square, scaled to `size`, masked to a disc (or full tile).

    Below 40px the fillet detail turns to mud and the C reads as an O, so small
    frames get the photo treatment: contrast + chroma up, then sharpen.
    """
    art = src.resize((size, size), Image.LANCZOS)
    if size < 40:
        f = ImageEnhance.Contrast(art).enhance(1.18)
        f = ImageEnhance.Color(f).enhance(1.25)
        art = f.filter(ImageFilter.UnsharpMask(radius=0.8, percent=140, threshold=2))
    if tile is not None:  # full-bleed background colour (maskable / tiles)
        out = Image.new("RGBA", (size, size), tile)
        k = round(size * inset)
        if k:  # maskable safe zone: shrink the mark into the central ~76%
            art = art.resize((size - 2 * k, size - 2 * k), Image.LANCZOS)
        out.paste(art, (k, k))
        return out
    out = art.convert("RGBA")
    out.putalpha(disc_mask(size, inset, feather))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", default=SRC_DEFAULT)
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    src = Image.open(args.src).convert("RGB")
    disc, bbox = fit_disc(src)
    print(f"source {src.size}, artwork bbox {bbox}, disc centre ({disc[0]:.0f},{disc[1]:.0f}) r={disc[2]:.0f}")
    art = square_crop(src, disc, radius=disc[2], pad=0.07)

    deep = (15, 18, 21, 255)      # --page-margin of the cod salmon theme
    salmon = (242, 98, 46, 255)   # --loop-accent family, for the windows tile

    targets = [
        # apple touch icon must be opaque and full-bleed - iOS masks it itself
        (f"{OUT_DIR}/apple-touch-icon.png", 180, dict(tile=(0, 0, 0, 255))),
        (f"{OUT_DIR}/icon_shadow_192.png", 192, dict(inset=0.0)),
        # maskable: art must sit inside the ~80% safe zone -> 12% inset, on the theme's dark
        (f"{OUT_DIR}/icon_maskable_192.png", 192, dict(inset=0.12, tile=deep, feather=0.0)),
        (f"{OUT_DIR}/icon_windows_150.png", 150, dict(inset=0.0)),
        (THEME_LOGO, 96, dict(inset=0.0)),
    ]
    for path, size, kw in targets:
        img = render(art, size, **kw)
        print(f"{path:46} {size}x{size}")
        if not args.dry_run:
            img.save(path)

    ico = f"{OUT_DIR}/favicon.ico"
    sizes = [(16, dict(inset=0.0, feather=0.0)), (24, dict(inset=0.0, feather=0.6)),
             (32, dict(inset=0.0)), (48, dict(inset=0.0)), (64, dict(inset=0.0))]
    frames = [render(art, s, **kw) for s, kw in sizes]
    print(f"{ico:46} {[s for s, _ in sizes]}")
    if not args.dry_run:
        # each frame rendered at its own size, then packed into one .ico
        frames[-1].save(ico, format="ICO", sizes=[(s, s) for s, _ in sizes])
    # a 32px contact sheet so the tiny sizes can be eyeballed
    if not args.dry_run:
        sheet = Image.new("RGBA", (32 * 5 + 40, 84), (24, 29, 32, 255))
        from PIL import ImageDraw as ID
        d = ID.Draw(sheet)
        x = 8
        for f in frames:
            sheet.paste(f, (x, 8), f)
            x += f.width + 8
        sheet.save("/tmp/codbox_favicon_contact_sheet.png")
        print("/tmp/codbox_favicon_contact_sheet.png")
    print(f"(windows tile colour would be {salmon[:3]})")


if __name__ == "__main__":
    main()
