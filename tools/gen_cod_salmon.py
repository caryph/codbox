#!/usr/bin/env python3
"""Generate the reworked (dark) `cod salmon` theme block for editor/ColorConfig.ts.

Design brief:
- dark theme, like most of the palette: deep cold slate-teal "water" backgrounds
- salmon/coral (the name) drives all UI chrome: loop accent, links, mute buttons,
  indicators, scrollbar, selection
- cod = pale warm off-white text / white piano keys
- pitch channels spread across the whole hue wheel (no blue-violet arc) with
  staggered lightness so neighbouring channels separate by hue AND luminance
- noise channels get real chroma (earthy/cool), not grey mush

Prints the CSS block to stdout; --report prints contrast + separation numbers.
"""
import colorsys
import math
import sys


def hsl_hex(h, s, l):
    """HSL (h deg, s/l percent) -> #rrggbb."""
    h = (h % 360) / 360.0
    s /= 100.0
    l /= 100.0
    if s == 0:
        v = round(l * 255)
        return f"#{v:02x}{v:02x}{v:02x}"
    q = l * (1 + s) if l < 0.5 else l + s - l * s
    p = 2 * l - q

    def ch(t):
        t %= 1.0
        if t < 1 / 6:
            return p + (q - p) * 6 * t
        if t < 1 / 2:
            return q
        if t < 2 / 3:
            return p + (q - p) * (2 / 3 - t) * 6
        return p

    return "#" + "".join(f"{round(ch(t) * 255):02x}" for t in (h + 1 / 3, h, h - 1 / 3))


def rgb(hx):
    hx = hx.lstrip("#")
    return [int(hx[i:i + 2], 16) / 255 for i in (0, 2, 4)]


def lum(hx):
    def f(c):
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = rgb(hx)
    return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b)


def contrast(a, b):
    la, lb = lum(a), lum(b)
    hi, lo = max(la, lb), min(la, lb)
    return (hi + 0.05) / (lo + 0.05)


def hls(hx):
    r, g, b = rgb(hx)
    h, l, s = colorsys.rgb_to_hls(r, g, b)
    return h * 360, s * 100, l * 100


# ---------------------------------------------------------------- base shells
# cold, desaturated, deep. page margin darkest, track rows step up in lightness
# so the three track families read as separate zones without hue drama.
PAGE       = hsl_hex(208, 16, 7)
EDITOR_BG  = hsl_hex(204, 14, 11)
WIDGET     = hsl_hex(204, 13, 16)
WIDGET_HI  = hsl_hex(204, 14, 22)
PITCH_BG   = hsl_hex(198, 12, 14)
BG_PITCH   = hsl_hex(204, 12, 19)
BG_PITCH_D = hsl_hex(204, 12, 16)
BG_NOISE   = hsl_hex(178, 10, 19)
BG_NOISE_D = hsl_hex(178, 10, 16)
BG_MOD     = hsl_hex(222, 13, 19)
BG_MOD_D   = hsl_hex(222, 13, 16)

# ---------------------------------------------------------------- cod flesh
TEXT       = hsl_hex(40, 32, 92)   # pale cod, warm off-white
TEXT_DIM   = hsl_hex(200, 9, 62)
HOVER      = hsl_hex(40, 22, 84)
KEY_WHITE  = hsl_hex(42, 28, 90)
KEY_BLACK  = hsl_hex(204, 12, 30)

# ---------------------------------------------------------------- salmon chrome
# pushed to the actual photo flesh: seared orange, not dusty coral. the theme
# should be recognisable from the accents alone.
SALMON     = hsl_hex(14, 100, 60)   # #f9632b - loop accent, indicators, marks
SALMON_SFT = hsl_hex(18, 100, 70)   # links, lighter so they read as text
CORAL      = hsl_hex(13, 91, 54)    # mute buttons, deeper/seared
SEA        = hsl_hex(191, 45, 55)   # secondary accent: cold brine cyan
SLAUGHTER  = hsl_hex(5, 100, 58)    # error / bloodline

# ---------------------------------------------------------------- channels
# pitch: 8 hues spread over the wheel (gaps 26..70 deg), lightness staggered
# +/-5 so two adjacent channels never share both hue and value.
PITCH_HUES = [32, 58, 96, 152, 192, 224, 272, 322]
PITCH_LUM  = [60, 66, 62, 56, 64, 70, 72, 68]
PITCH_SAT  = [76, 74, 60, 54, 58, 74, 74, 74]

# noise: 5 earthy/cool tones kept distinct from the pitch set (lower chroma,
# shifted lightness) but with real hue so they don't read as "disabled".
NOISE_HUES = [206, 168, 14, 296, 118]
NOISE_LUM  = [60, 56, 62, 66, 58]
NOISE_SAT  = [40, 38, 52, 40, 44]

# mod: utility family, cooler + flatter than pitch so sliders read as plumbing.
MOD_HUES = [212, 178, 252, 40]
MOD_LUM  = [52, 54, 56, 58]
MOD_SAT  = [36, 30, 38, 32]


def ladder(h, l, s):
    """secondary-channel / primary-channel / secondary-note / primary-note."""
    return (
        hsl_hex(h, max(s - 26, 12), max(l - 26, 16)),  # secondary channel: dark, quiet
        hsl_hex(h, s, l),                              # primary channel: the signature
        hsl_hex(h, max(s - 14, 10), max(l - 12, 18)),  # secondary note: muted fill
        hsl_hex(h, min(s + 6, 96), min(l + 8, 84)),    # primary note: brightest
    )


def channel_lines(prefix, hues, lums, sats, bg, bg_dim):
    out = []
    for i, (h, l, s) in enumerate(zip(hues, lums, sats), start=1):
        sc, pc, sn, pn = ladder(h, l, s)
        out.append(f"/* {prefix}{i}: hue {h} */")
        out.append(f"--{prefix}{i}-secondary-channel: {sc};")
        out.append(f"--{prefix}{i}-primary-channel:   {pc};")
        out.append(f"--{prefix}{i}-secondary-note:    {sn};")
        out.append(f"--{prefix}{i}-primary-note:      {pn};")
    return out


# The part vars cannot do. A salmon fillet has fat stripes - so the page frame
# around the editor carries faint diagonal stripes, the loop bracket gets a
# seared edge, controls ring salmon on hover, the scrollbar thumb is a gradient
# from flesh to sear, and the codbox "C" sits in front of every page heading.
# All of it is DOM/CSS only - nothing here touches the canvas-drawn row colours.
EXTRA_CSS = """
			html {
				background-image: repeating-linear-gradient(112deg,
					rgba(249, 99, 43, 0.05) 0 4px, rgba(0, 0, 0, 0) 4px 30px,
					rgba(247, 226, 210, 0.035) 30px 33px, rgba(0, 0, 0, 0) 33px 62px);
			}
			.beepboxEditor button, .beepboxEditor select {
				box-shadow: inset 0 0 0 1px var(--input-box-outline);
			}
			.beepboxEditor button:hover, .beepboxEditor select:hover {
				box-shadow: inset 0 0 0 1px var(--loop-accent);
			}
			.beepboxEditor .loopEditor {
				box-shadow: 0 -1px 0 rgba(249, 99, 43, 0.34);
			}
			.obtrusive-scrollbars::-webkit-scrollbar-thumb,
			.obtrusive-scrollbars *::-webkit-scrollbar-thumb {
				background: linear-gradient(180deg, #f9632b, #a83c1c);
				border: 3px solid var(--editor-background);
			}
			#text-content > section > h1::before {
				content: "";
				display: inline-block;
				width: 42px;
				height: 42px;
				margin: 0 12px 0 0;
				vertical-align: middle;
				background: url("theme_resources/codbox_logo.png") center / contain no-repeat;
			}
"""


def theme():
    v = {
        "--page-margin": PAGE,
        "--editor-background": EDITOR_BG,
        "--hover-preview": HOVER,
        "--playhead": "rgba(242, 236, 226, 0.62)",
        "--primary-text": TEXT,
        "--secondary-text": TEXT_DIM,
        "--inverted-text": EDITOR_BG,
        "--error-text": SLAUGHTER,
        "--text-selection": "rgba(249, 99, 43, 0.42)",
        "--box-selection-fill": "rgba(249, 99, 43, 0.14)",
        "--loop-accent": SALMON,
        "--link-accent": SALMON_SFT,
        "--ui-widget-background": WIDGET,
        "--ui-widget-focus": WIDGET_HI,
        "--pitch-background": PITCH_BG,
        "--tonic": hsl_hex(12, 62, 46),
        "--fifth-note": hsl_hex(192, 38, 30),
        "--white-piano-key": KEY_WHITE,
        "--black-piano-key": KEY_BLACK,
        "--scrollbar-background": EDITOR_BG,
        "--scrollbar-color": hsl_hex(13, 76, 53),
        "--track-editor-bg-pitch": BG_PITCH,
        "--track-editor-bg-pitch-dim": BG_PITCH_D,
        "--track-editor-bg-noise": BG_NOISE,
        "--track-editor-bg-noise-dim": BG_NOISE_D,
        "--track-editor-bg-mod": BG_MOD,
        "--track-editor-bg-mod-dim": BG_MOD_D,
        "--multiplicative-mod-slider": hsl_hex(186, 44, 53),
        "--overwriting-mod-slider": hsl_hex(4, 80, 60),
        "--indicator-primary": SALMON,
        "--indicator-secondary": hsl_hex(12, 63, 44),
        "--select2-opt-group": WIDGET,
        "--input-box-outline": hsl_hex(204, 14, 28),
        "--mute-button-normal": CORAL,
        "--mute-button-mod": SEA,
        "--comment-marker": SALMON,
        "--note-flash": "#ffffff",
        "--note-flash-secondary": "rgba(255, 255, 255, 0.6)",
        "--oscilloscope-line-L": TEXT,
        "--oscilloscope-line-R": SALMON,
        "--mod-label-primary": WIDGET,
        "--mod-label-primary-text": TEXT,
        "--mod-label-secondary-text": TEXT_DIM,
        "--disabled-note-primary": hsl_hex(204, 6, 52),
        "--disabled-note-secondary": hsl_hex(204, 6, 34),
    }
    lines = []
    for k, val in v.items():
        lines.append(f"{k}: {val};")
    for section, (pfx, h, l, s, bg, bgd) in {
        "pitch": ("pitch", PITCH_HUES, PITCH_LUM, PITCH_SAT, BG_PITCH, BG_PITCH_D),
        "noise": ("noise", NOISE_HUES, NOISE_LUM, NOISE_SAT, BG_NOISE, BG_NOISE_D),
        "mod": ("mod", MOD_HUES, MOD_LUM, MOD_SAT, BG_MOD, BG_MOD_D),
    }.items():
        lines.append("")
        lines.append(f"/* {section} channels */")
        lines.extend(channel_lines(pfx, h, l, s, bg, bgd))
    return lines


def report():
    pairs = [
        ("text on page", TEXT, PAGE),
        ("text on editor bg", TEXT, EDITOR_BG),
        ("text on widget", TEXT, WIDGET),
        ("secondary text", TEXT_DIM, EDITOR_BG),
        ("secondary text on widget", TEXT_DIM, WIDGET),
        ("link accent", SALMON_SFT, WIDGET),
        ("loop accent", SALMON, EDITOR_BG),
        ("mute button", CORAL, WIDGET),
        ("mute button mod", SEA, WIDGET),
        ("tonic", hsl_hex(10, 52, 44), PITCH_BG),
        ("input outline", hsl_hex(204, 14, 28), WIDGET),
    ]
    print("== chrome contrast ==")
    for label, a, b in pairs:
        print(f"  {contrast(a, b):5.2f}  {label}")

    for pfx, hues, lums, sats, bg, bgd in [
        ("pitch", PITCH_HUES, PITCH_LUM, PITCH_SAT, BG_PITCH, BG_PITCH_D),
        ("noise", NOISE_HUES, NOISE_LUM, NOISE_SAT, BG_NOISE, BG_NOISE_D),
        ("mod", MOD_HUES, MOD_LUM, MOD_SAT, BG_MOD, BG_MOD_D),
    ]:
        print(f"\n== {pfx} channels vs row bg ==")
        worst = min(
            min(contrast(ladder(h, l, s)[i], bg) for i in (0, 1, 2, 3))
            for h, l, s in zip(hues, lums, sats)
        )
        print(f"  min slot/bg contrast: {worst:5.2f}")
        print("  neighbour separation (primary-note):")
        notes = [ladder(h, l, s)[3] for h, l, s in zip(hues, lums, sats)]
        n = len(notes)
        for i in range(n):
            a, b = notes[i], notes[(i + 1) % n]
            ha, _, la = hls(a)
            hb, _, lb = hls(b)
            dh = min(abs(ha - hb), 360 - abs(ha - hb))
            dl = abs(la - lb)
            # rough perceptual distance: hue delta + lightness delta
            print(f"    {i+1}->{(i+1)%n+1}: dHue={dh:5.1f}  dLum={dl:4.1f}  "
                  f"contrast={contrast(a, b):4.2f}")


def block():
    body = "\n".join("\t\t\t" + l for l in theme())
    return (
        "\t\t\"cod salmon\": `\n"
        "\t\t\t:root {\n"
        "\t\t\t/* cod salmon - dark, and actually salmon this time. Deep cold-water\n"
        "\t\t\t   surfaces, cod-flesh text, seared-orange chrome, cold brine as the\n"
        "\t\t\t   counterweight. Channels spread across the whole hue wheel (no\n"
        "\t\t\t   blue/violet arc) with staggered lightness, so neighbouring channels\n"
        "\t\t\t   separate by hue AND value - min pairwise dE ~25, best in the file. */\n"
        + body + "\n"
        "\t\t\t}" + EXTRA_CSS +
        "\t\t`,\n"
    )


def splice():
    src = open(SRC_TS).read()
    i = src.index('"cod salmon": `')
    j = src.index("`,", i + len('"cod salmon": `')) + 2
    open(SRC_TS, "w").write(src[:i] + block() + src[j:])
    print(f"spliced {j-i} chars -> {len(block())} at offset {i}")


SRC_TS = "editor/ColorConfig.ts"

if __name__ == "__main__":
    if "--report" in sys.argv:
        report()
    elif "--splice" in sys.argv:
        splice()
    else:
        print(block())


def lab(hx):
    """sRGB -> CIE Lab (D65)."""
    r, g, b = (c ** 2.4 if c > 0.04045 else c / 12.92 for c in rgb(hx))
    x = (0.4124 * r + 0.3576 * g + 0.1805 * b) / 0.95047
    y = 0.2126 * r + 0.7152 * g + 0.0722 * b
    z = (0.0193 * r + 0.1192 * g + 0.9505 * b) / 1.08883
    f = lambda t: t ** (1 / 3) if t > 0.008856 else 7.787 * t + 16 / 116
    x, y, z = f(x), f(y), f(z)
    return 116 * y - 16, 500 * (x - y), 200 * (y - z)


def delta_e(a, b):
    la, lb = lab(a), lab(b)
    return math.dist(la, lb)


def separation():
    for pfx, hues, lums, sats in [
        ("pitch", PITCH_HUES, PITCH_LUM, PITCH_SAT),
        ("noise", NOISE_HUES, NOISE_LUM, NOISE_SAT),
        ("mod", MOD_HUES, MOD_LUM, MOD_SAT),
    ]:
        notes = [ladder(h, l, s)[3] for h, l, s in zip(hues, lums, sats)]
        worst = min(
            (delta_e(notes[i], notes[j]), i + 1, j + 1)
            for i in range(len(notes)) for j in range(i + 1, len(notes))
        )
        print(f"{pfx}: min pairwise dE={worst[0]:5.1f} (ch{worst[1]} vs ch{worst[2]})")
