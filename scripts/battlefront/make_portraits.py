"""Make the Battlefront class page's pictures (goal_src/jak3/pc/features/battlefront/battlefront-portraits.gc).

The pictures come from smoke scenario 151 (docs/modding/current_mod/battlefront_smoke.gc
`smoke-s151`, round 62): each class model alone on black, its whole body in the frame, a 1920 x
1440 screenshot each (the game window's 4:3, nothing stretched), `smoke-portrait-<class>.png`.
Each picture is cropped around the model (a margin around it), shrunk to fit a CELL_W x CELL_H
cell whole (its proportions kept, centered, the rest transparent), its black background
transparent. Each cell is its own texture of 8-bit palette indices with its own 256-color palette
(index 0 transparent), uploaded and drawn as the war zone's map is (battlefront.gc
`bf-draw-portrait`, only the shown class's). A cell for each slot of the class page (side times 4
plus row, Ashelin, the Freedom League's fifth row, slot 9): round 46's Freedom League robotguard
and spider robot (slots 2 and 3) are the red ones' pictures with the red turned blue by the models'
rule (models.jsonc "recolor", mod_models.py `recolor_pixels`), as their models are.

Until round 61: 51 x 93 cells cut to two thirds of the model's height across (the spider robot's
legs and the jetpack guards' packs cut off), one palette for all, from 1280 x 720 shots.

Usage: python scripts/battlefront/make_portraits.py [shots folder]  (default out/smoke/r62-portraits)
"""

import math
import struct
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "modding"))
from mod_models import recolor_pixels  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
SHOTS = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "out" / "smoke" / "r62-portraits"
OUT = ROOT / "goal_src" / "jak3" / "pc" / "features" / "battlefront" / "battlefront-portraits.gc"

# the page's slots (side x 4 + row): blue guard, blue jetpack, blue robotguard, blue spider, red guard,
# red jetpack, robotguard, spider, Baron, Ashelin, Krew (round 64: smoke scenario 159's shot, put
# beside scenario 151's), Sig (round 70: scenario 182's); each the picture of a class (BF_CLASS_*),
# recolored blue for slots 2 and 3
SLOTS = 12
PICTURE = {2: 6, 3: 7}
# models.jsonc's bf-robot-blue rule, its hue window wider: on the screenshot the light turns some of
# the texture's red orange, which the model's own rule (hues -15 to 15, on the texture) left orange
BLUE = {"hues": [-25, 50], "rotate": 217, "min_saturation": 0.3}
CELL_W, CELL_H = 270, 360   # the class page's frame is about 3:4 on a 16:9 screen
MARGIN = 0.03               # around the model, of its larger side
BLACK = 14                  # a pixel this dark or darker is the background


def swizzle(i: int) -> int:
    """Position of palette entry I in a PS2 ct32 palette (bits 3 and 4 swapped)."""
    return (i & 0xE7) | ((i & 8) << 1) | ((i & 16) >> 1)


def tex0(w: int, h: int) -> int:
    """GS TEX0: tbp0 8, tbw w / 64, psm mt8 (#x13), tw and th their log2 rounded up, tcc (texture
    alpha), cld 1. The PC renderer reads a sprite's texels against the uploaded size."""
    tw = max(1, math.ceil(math.log2(w)))
    th = max(1, math.ceil(math.log2(h)))
    return 8 | ((w // 64) << 14) | (0x13 << 20) | (tw << 26) | (th << 30) | (1 << 34) | (1 << 61)


def cell(path: Path) -> Image.Image:
    """One class's picture: cropped around the model, fit whole into CELL_W x CELL_H, RGBA."""
    img = Image.open(path).convert("RGB")
    box = img.convert("L").point(lambda v: 255 if v > BLACK else 0).getbbox()
    if not box:
        sys.exit(f"{path.name}: nothing but black")
    left, top, right, bottom = box
    if left == 0 or top == 0 or right == img.width or bottom == img.height:
        sys.exit(f"{path.name}: the model touches the frame's edge {box}: frame it smaller (smoke-s151)")
    pad = int(MARGIN * max(right - left, bottom - top))
    crop = img.crop((left - pad, top - pad, right + pad, bottom + pad))
    k = min(CELL_W / crop.width, CELL_H / crop.height)
    w, h = max(1, round(crop.width * k)), max(1, round(crop.height * k))
    small = crop.resize((w, h), Image.LANCZOS)
    out = Image.new("RGBA", (CELL_W, CELL_H), (0, 0, 0, 0))
    px = np.asarray(small)
    alpha = np.where(px.max(axis=2) <= BLACK, 0, 255).astype(np.uint8)
    rgba = Image.fromarray(np.dstack([px, alpha]), "RGBA")
    out.paste(rgba, ((CELL_W - w) // 2, (CELL_H - h) // 2))
    return out


def indexed(pic: Image.Image):
    """PIC as palette indices (0 transparent) and its ct32 palette in the PS2's swizzled order."""
    rgb = Image.new("RGB", pic.size)
    rgb.paste(pic, mask=pic.getchannel("A"))
    q = rgb.quantize(colors=255, method=Image.Quantize.MEDIANCUT)
    pal = q.getpalette()[: 255 * 3]
    pal += [0] * (255 * 3 - len(pal))
    alpha = np.asarray(pic.getchannel("A")).ravel()
    idx = np.asarray(q).ravel().astype(np.int32) + 1
    texels = np.where(alpha == 0, 0, idx).astype(np.uint8).tobytes()
    clut = [0] * 256
    for i in range(255):
        r, g, b = pal[3 * i: 3 * i + 3]
        clut[swizzle(i + 1)] = r | (g << 8) | (b << 16) | (0x80 << 24)
    return texels, clut


def main():
    texels = bytearray()
    cluts = []
    for slot in range(SLOTS):
        src = PICTURE.get(slot, slot)
        path = SHOTS / f"smoke-portrait-{src}.png"
        if not path.exists():
            sys.exit(f"{path} missing: run smoke scenario 151 first")
        pic = cell(path)
        if slot in PICTURE:
            pixels = bytearray(pic.tobytes())
            recolor_pixels(pixels, BLUE["hues"], BLUE["rotate"], BLUE["min_saturation"])
            pic = Image.frombytes("RGBA", pic.size, bytes(pixels))
        t, c = indexed(pic)
        texels += t
        cluts += c
    words = struct.unpack(f"<{len(texels) // 8}Q", bytes(texels))

    def rows(values, per, fmt):
        return "\n".join("    " + " ".join(fmt(v) for v in values[i:i + per]) for i in range(0, len(values), per))

    OUT.write_text(f""";;-*-Lisp-*-
(in-package goal)

;; name: battlefront-portraits.gc
;; name in dgo: battlefront-portraits
;; dgos: GAME

#|
  Battlefront mod -- the class page's picture of each class (battlefront.gc `bf-draw-portrait`).

  GENERATED by scripts/battlefront/make_portraits.py from smoke scenario 151's screenshots (each
  class model alone on black, round 62): do not edit by hand. A {CELL_W} x {CELL_H} picture of 8-bit
  palette indices for each slot of the class page, one after the other, each with its own palette,
  palette index 0 transparent.
|#

;; DECOMP BEGINS

;; Texels: the pictures one after the other, each row after row ({CELL_W} a row).
(define *bf-portrait-texels*
  (new 'static 'array uint64 {len(words)}
{rows(words, 6, lambda v: f"#x{v:016x}")}
    )
  )

;; The palettes, 256 colors each, ct32 in the PS2's swizzled order, one after the other.
(define *bf-portrait-clut*
  (new 'static 'array uint32 {len(cluts)}
{rows(cluts, 8, lambda v: f"#x{v:08x}")}
    )
  )

;; GS TEX0 of a picture as uploaded (tbp 8, mt8, {CELL_W} x {CELL_H}, its alpha used, palette loaded).
(define *bf-portrait-tex0* (new 'static 'array uint64 1 #x{tex0(CELL_W, CELL_H):x}))

(defconstant BF_PORTRAIT_W {CELL_W}) ;; a picture's texels across
(defconstant BF_PORTRAIT_H {CELL_H}) ;; and down
(defconstant BF_PORTRAIT_COUNT {SLOTS}) ;; pictures: one for each slot of the class page (side x 4 + row, Ashelin 9, Krew 10, Sig 11)
""", encoding="utf-8", newline="\n")
    print(f"{OUT.relative_to(ROOT)}: {SLOTS} pictures, {len(texels)} bytes of texels")


if __name__ == "__main__":
    main()
