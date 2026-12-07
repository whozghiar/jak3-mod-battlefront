"""Make the Battlefront gun HUD's pixel-art icons (goal_src/jak3/pc/features/battlefront/battlefront-icons.gc).

Each source is one of the mod author's pixel-art drawings on black (ICONS). Its art pixels are CELL
picture pixels wide, on a grid found in the picture (`grid_phase`): each is sampled at its middle, the colors are reduced to COLORS, the black
around the drawing (dark art pixels reached from its border; for an icon with HOLES every dark art
pixel, as the black inside a trigger guard) is left out, the icon is cropped to
the drawing, and each row is cut into runs of one color. An icon with a tint has its colors tinted (TINT), each keeping its brightness
against the most used one. The gun HUD draws each run as a flat rectangle (battlefront.gc
`bf-draw-pixel-icon`), so the icons need no texture.

Usage: python scripts/battlefront/make_hud_icons.py
"""

from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
OUT = ROOT / "goal_src" / "jak3" / "pc" / "features" / "battlefront" / "battlefront-icons.gc"

CELL = 8     # picture pixels across one art pixel
COLORS = 6   # colors kept
BLACK = 60   # an art pixel this dark or darker, reached from the border, is the background
RED_GUN = (186, 0, 0)  # the red gun 1's HUD icon (the game's hud-gunred-01a texture), round 72

# name in the GOAL file, source picture, tint (None: its own colors), holes (every dark art pixel
# left out, not only those around the drawing)
ICONS = [
    ("rocket", HERE / "rocket-icon.png", None, False),    # the jetpack's rockets (round 36, purple since 37; the author's purple drawing since 42)
    ("grenade", HERE / "grenade-icon.png", None, False),  # the robotguard's grenades (round 38; the author's new drawing since 42)
    # Ashelin's pistols (round 57; round 74 the author's new drawing, 2000 x 1116 pixels of 120 x 67
    # art pixels, put on 8-pixel cells, in the red gun 1's red, the black in its trigger guard clear)
    ("pistol", HERE / "pistol-icon.png", RED_GUN, True),
]

# Sig's grenade (round 72): the grenade's runs in the red gun 1's colors, each purple by its
# brightness on that red, its brightest a lighter red; written as they were tuned, in the grenade's
# color order.
SIG_GRENADE_COLORS = [0x80283ce6, 0x8000006e, 0x80000077, 0x80000076, 0x800000ba, 0x8000007c]


def lum(c):
    """Brightness of color C (r, g, b)."""
    return 0.299 * c[0] + 0.587 * c[1] + 0.114 * c[2]


def background(art):
    """The set of art pixels (x, y) of ART that are dark and reached from its border through dark ones."""
    w, h = art.size
    dark = lambda x, y: max(art.getpixel((x, y))) <= BLACK
    seen = set()
    todo = [(x, y) for x in range(w) for y in (0, h - 1)] + [(x, y) for x in (0, w - 1) for y in range(h)]
    while todo:
        x, y = todo.pop()
        if (x, y) in seen or not (0 <= x < w and 0 <= y < h) or not dark(x, y):
            continue
        seen.add((x, y))
        todo += [(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)]
    return seen


def grid_phase(src):
    """Where the drawing's art pixels start (x, y offsets, 0 to CELL - 1): the offsets whose cells
    hold the most even colors. A drawing whose grid is off the picture's corner sampled its
    one-pixel outline on its edges, which then vanished (round 42's rocket)."""
    a = np.asarray(src, dtype=np.float32)

    def spread(offset, axis):
        # the colors' change between neighbours inside the cells, along one axis
        d = np.abs(np.diff(a, axis=axis)).sum(axis=2)
        n = d.shape[axis]
        inside = [(i - offset) % CELL != CELL - 1 for i in range(n)]
        return d.take(np.nonzero(inside)[0], axis=axis).sum()

    return (min(range(CELL), key=lambda o: spread(o, 1)), min(range(CELL), key=lambda o: spread(o, 0)))


def runs_of(src, holes=False):
    """The icon's size in art pixels, its colors (r, g, b) and its runs (x, y, length, color). With
    HOLES every dark art pixel is left out, not only those reached from the border."""
    ox, oy = grid_phase(src)
    w, h = (src.width - ox) // CELL, (src.height - oy) // CELL
    art = Image.new("RGB", (w, h))
    for y in range(h):
        for x in range(w):
            sx = min(src.width - 1, ox + x * CELL + CELL // 2)
            sy = min(src.height - 1, oy + y * CELL + CELL // 2)
            art.putpixel((x, y), src.getpixel((sx, sy)))
    back = background(art)
    if holes:
        back |= {(x, y) for y in range(h) for x in range(w) if max(art.getpixel((x, y))) <= BLACK}
    # the dark art pixels pure black: the near-blacks of a smoothed picture took the palette's
    # colors, the drawing's own tones one (round 42's rocket lost its outline)
    for y in range(h):
        for x in range(w):
            if max(art.getpixel((x, y))) <= BLACK:
                art.putpixel((x, y), (0, 0, 0))
    q = art.quantize(colors=COLORS + 1, method=Image.Quantize.MEDIANCUT)
    pal, idx = q.getpalette(), q.load()
    used, runs = {}, []
    for y in range(h):
        x = 0
        while x < w:
            if (x, y) in back:
                x += 1
                continue
            c, n = idx[x, y], 1
            while x + n < w and idx[x + n, y] == c and (x + n, y) not in back:
                n += 1
            runs.append((x, y, n, used.setdefault(c, len(used))))
            x += n
    colors = [tuple(pal[3 * c: 3 * c + 3]) for c in sorted(used, key=used.get)]
    # cropped to the drawing: no margin of background around it
    x0, y0 = min(r[0] for r in runs), min(r[1] for r in runs)
    w, h = max(r[0] + r[2] for r in runs) - x0, max(r[1] for r in runs) + 1 - y0
    return w, h, colors, [(x - x0, y - y0, n, c) for x, y, n, c in runs]


def tinted(colors, runs, tint):
    """COLORS in TINT: the most used one (in art pixels) becomes TINT, the others as much brighter
    or darker as they were."""
    count = [0] * len(colors)
    for _, _, n, c in runs:
        count[c] += n
    ref = lum(colors[count.index(max(count))])
    return [tuple(min(255, round(t * lum(c) / ref)) for t in tint) for c in colors]


def rows(values, per):
    return "\n".join("    " + " ".join(f"#x{v:08x}" for v in values[i:i + per]) for i in range(0, len(values), per))


def icon_gc(name, src, tint, holes):
    """The GOAL definitions of one icon, and a line about it."""
    w, h, colors, runs = runs_of(Image.open(src).convert("RGB"), holes)
    if tint:
        colors = tinted(colors, runs, tint)
    assert w < 256 and h < 256 and len(colors) < 256
    words = [x | (y << 8) | (n << 16) | (c << 24) for x, y, n, c in runs]
    rgba = [r | (g << 8) | (b << 16) | (0x80 << 24) for r, g, b in colors]
    up = name.upper()
    gc = f""";; The {name} icon ({src.name}{", tinted" if tint else ""}): {w} x {h} art pixels.
;; Its colors (rgba, alpha 128: opaque).
(define *bf-{name}-icon-colors*
  (new 'static 'array uint32 {len(rgba)}
{rows(rgba, 8)}
    )
  )
{SIG if name == "grenade" else ""}
;; Its runs, row after row: x, y and length in art pixels, then the color's index, a byte each
;; (x | y << 8 | length << 16 | color << 24).
(define *bf-{name}-icon-runs*
  (new 'static 'array uint32 {len(words)}
{rows(words, 8)}
    )
  )

(defconstant BF_{up}_ICON_W {w})       ;; the icon's art pixels across
(defconstant BF_{up}_ICON_H {h})        ;; and down
(defconstant BF_{up}_ICON_RUNS {len(words)}) ;; its runs
"""
    return gc, f"{name}: {w} x {h}, {len(colors)} colors, {len(words)} runs"


SIG = f"""
;; Its colors for Sig (round 72, the author's wish: his grenades in the red gun 1's colors, the HUD's
;; hud-gunred-01a, 186 0 0): each purple by its brightness on that red, its brightest a lighter red.
(define *bf-sig-grenade-icon-colors*
  (new 'static 'array uint32 {len(SIG_GRENADE_COLORS)}
{rows(SIG_GRENADE_COLORS, 8)}
    )
  )
"""


def main():
    parts, notes = [], []
    for name, src, tint, holes in ICONS:
        gc, note = icon_gc(name, src, tint, holes)
        parts.append(gc)
        notes.append(note)
    OUT.write_text(""";;-*-Lisp-*-
(in-package goal)

;; name: battlefront-icons.gc
;; name in dgo: battlefront-icons
;; dgos: GAME

#|
  Battlefront mod -- the gun HUD's pixel-art icons (battlefront.gc `bf-draw-pixel-icon`): the
  jetpack's rocket, the robotguard's grenade and Ashelin's pistol.

  GENERATED by scripts/battlefront/make_hud_icons.py from the mod author's drawings in
  scripts/battlefront/: do not edit by hand. Each picture as runs of one color.
|#

""" + "\n".join(parts), encoding="utf-8", newline="\n")
    print(f"{OUT.relative_to(ROOT)}: " + "; ".join(notes))


if __name__ == "__main__":
    main()
