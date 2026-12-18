#!/usr/bin/env python3
"""Render a mock of the track editor for a theme, so palettes can be judged
without booting the app.

Usage: python3 tools/render_theme_preview.py [theme-name] [out.png]
Defaults to "cod salmon" -> /tmp/codbox_theme_preview_<theme>.png (scratch,
not repo clutter)
"""
import os
import re
import sys

from PIL import Image, ImageDraw

SRC = "editor/ColorConfig.ts"


def theme_css(src, name):
    i = src.index('"%s": `' % name)
    j = src.index("`,", i + len(name) + 4)
    return src[i:j]


def vars_of(css):
    return {m.group(1): m.group(2) for m in
            re.finditer(r"(--[a-z0-9-]+):\s*(#[0-9a-fA-F]{6})\b", css)}


def hx(v):
    return v


def main():
    name = sys.argv[1] if len(sys.argv) > 1 else "cod salmon"
    src = open(SRC).read()
    v = vars_of(theme_css(src, name))
    d = {}
    for k, val in v.items():
        d[k.lstrip("-")] = val

    def g(key, fallback="#808080"):
        return d.get(key, fallback)

    W, H = 1180, 1030
    img = Image.new("RGB", (W, H))
    dr = ImageDraw.Draw(img)

    page = g("page-margin")
    editor = g("editor-background")
    dr.rectangle([0, 0, W, H], fill=page)
    dr.rectangle([16, 16, W - 16, H - 16], fill=editor)

    # theme CSS can stripe the page frame (the cod salmon "fat stripes") - draw
    # it so the flourish is judgeable next to the swatches
    import math
    for off in range(-H, W, 62):
        dr.line([(off, 0), (off + H * math.tan(0.35), H)], fill=(249, 99, 43, 14), width=4)
        dr.line([(off + 30, 0), (off + 30 + H * math.tan(0.35), H)], fill=(247, 226, 210, 9), width=3)
    dr.rectangle([16, 16, W - 16, H - 16], fill=editor)

    # ---- widget bar
    dr.rectangle([28, 28, W - 28, 92], fill=g("ui-widget-background"))
    dr.text((40, 44), "codbox", fill=g("primary-text"))
    for i, (lbl, col) in enumerate([("mute", g("mute-button-normal")),
                                    ("mod", g("mute-button-mod"))]):
        x = 150 + i * 74
        dr.rectangle([x, 40, x + 62, 74], fill=col)
        dr.text((x + 10, 50), lbl, fill=g("inverted-text"))
    dr.rectangle([300, 40, 470, 74], fill=g("ui-widget-focus"),
                 outline=g("input-box-outline"))
    dr.text((312, 50), "input box", fill=g("primary-text"))
    dr.text((520, 50), "link accent", fill=g("link-accent"))
    dr.text((640, 50), "secondary text", fill=g("secondary-text"))
    dr.text((790, 50), "error text", fill=g("error-text"))

    # ---- piano-ish strip
    y0 = 100
    for i in range(24):
        white = i % 7 not in (2, 6)
        x = 150 + i * 22
        dr.rectangle([x, y0, x + 21, y0 + 54],
                     fill=g("white-piano-key") if white else g("black-piano-key"))

    # ---- track rows
    rows = []
    for fam, n in (("pitch", 8), ("noise", 5), ("mod", 4)):
        rows += [(fam, i) for i in range(1, n + 1)]

    top = 176
    rowh = 46
    left = 150
    lane = 34
    for r, (fam, i) in enumerate(rows):
        y = top + r * rowh
        bg = g(f"track-editor-bg-{fam}")
        bgd = g(f"track-editor-bg-{fam}-dim")
        dr.rectangle([left, y, W - 30, y + rowh - 3], fill=bgd)
        # channel name plate
        dr.rectangle([16, y, left - 4, y + rowh - 3], fill=g("editor-background"))
        dr.text((24, y + 14), f"{fam}{i}", fill=g(f"{fam}{i}-primary-channel"))
        dr.rectangle([16, y, 20, y + rowh - 3], fill=g(f"{fam}{i}-secondary-channel"))
        # notes: alternate primary/secondary, plus tonic/fifth row tints
        for c in range(24):
            if (r * 5 + c * 3) % 7 > 3:
                continue
            x = left + c * lane
            primary = (c + r) % 3 != 0
            col = g(f"{fam}{i}-{'primary' if primary else 'secondary'}-note")
            dr.rectangle([x + 2, y + 4, x + lane - 3, y + rowh - 7], fill=col)
        # dim strip under every other bar to mimic beat shading
        for c in range(0, 24, 4):
            dr.rectangle([left + c * lane, y, left + c * lane + lane, y + rowh - 3],
                         fill=bg)

    # ---- loop accent + playhead + selection
    dr.line([left + 3 * lane, top, left + 3 * lane, top + len(rows) * rowh],
            fill=g("loop-accent"), width=4)
    dr.line([left + 11 * lane, top, left + 11 * lane, top + len(rows) * rowh],
            fill=g("loop-accent"), width=4)
    dr.line([left + 17 * lane, 96, left + 17 * lane, H - 120],
            fill=g("playhead"), width=3)
    dr.rectangle([left + 5 * lane, top + rowh, left + 10 * lane, top + 4 * rowh],
                 outline=g("loop-accent"))
    dr.rectangle([left + 5 * lane, top + rowh, left + 10 * lane, top + 4 * rowh],
                 fill=g("text-selection"))

    # ---- oscilloscope box
    import math
    ox0, oy0 = 28, top + len(rows) * rowh + 20
    dr.rectangle([ox0, oy0, 300, H - 28], fill=g("pitch-background"))
    for x in range(ox0 + 6, 296, 2):
        t = (x - ox0) / 268 * 6.283
        dr.line([(x, oy0 + 60 + 30 * math.sin(t)), (x, oy0 + 60 + 30 * math.sin(t + 0.6))],
                fill=g("oscilloscope-line-L"))
    # ---- pitch background with tonic/fifth markers
    px0 = 320
    dr.rectangle([px0, oy0, W - 28, H - 28], fill=g("pitch-background"))
    dr.rectangle([px0, oy0 + 30, W - 28, oy0 + 52], fill=g("tonic"))
    dr.rectangle([px0, oy0 + 78, W - 28, oy0 + 96], fill=g("fifth-note"))
    dr.text((px0 + 10, oy0 + 36), "tonic", fill=g("primary-text"))
    dr.text((px0 + 10, oy0 + 110), g("primary-text").ljust(9) + " primary text",
            fill=g("primary-text"))

    # scratch output, deliberately outside the repo
    out = sys.argv[2] if len(sys.argv) > 2 else \
        "/tmp/codbox_theme_preview_%s.png" % name.replace(" ", "_")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    img.save(out)
    print(out)


if __name__ == "__main__":
    main()
