#!/usr/bin/env python3
"""T94: one 256-colour palette over the screen, made from our own in-game shots.

Median cut (weighted by pixel count, split at the weighted median of the widest
channel) over the PNGs of a screenshot tour (tools/tests/screenshots.gd plus the
Hollow Deep), then a 32x32x32 colour cube laid out 1024x32 (cell x = b*32 + r,
y = g) holding the nearest palette colour of every cell: tiles/palette_lut.png,
which lighting.gdshader reads with nearest filtering. Also writes the palette as
a 16x16 swatch sheet (tools/mockups/palette_swatches.png).

  python3 tools/gen_palette.py <shot dir> [<shot dir> ...]

Never made from another game's art: only our own shots.
"""
import glob, os, sys
import numpy as np
from PIL import Image

SKIP = ("s_start", "w_shop", "w_quest")   # start screen and panels: UI stone, not the world
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def load(dirs):
    px = []
    for d in dirs:
        for f in sorted(glob.glob(os.path.join(d, "*.png"))):
            if os.path.basename(f).startswith(SKIP):
                continue
            a = np.asarray(Image.open(f).convert("RGB"))
            px.append(a.reshape(-1, 3)[::3])   # every third pixel is plenty
    return np.concatenate(px)


def median_cut(px, n=256):
    # histogram on 6 bits a channel keeps it fast; the box holds (colour, count) rows
    q = (px >> 2).astype(np.int64)
    key = (q[:, 0] << 12) | (q[:, 1] << 6) | q[:, 2]
    k, cnt = np.unique(key, return_counts=True)
    cols = np.stack([(k >> 12) & 63, (k >> 6) & 63, k & 63], 1).astype(np.float64) * 4 + 1.5
    boxes = [(cols, cnt.astype(np.float64))]
    while len(boxes) < n:
        # split the box with the most pixel mass x spread (error), not the biggest count
        best, bs = -1, -1.0
        for i, (c, w) in enumerate(boxes):
            if len(c) < 2:
                continue
            s = w.sum() * (c.max(0) - c.min(0)).max()
            if s > bs:
                best, bs = i, s
        if best < 0:
            break
        c, w = boxes.pop(best)
        ch = int(np.argmax(c.max(0) - c.min(0)))
        o = np.argsort(c[:, ch])
        c, w = c[o], w[o]
        cut = int(np.searchsorted(np.cumsum(w), w.sum() / 2))
        cut = min(max(cut, 1), len(c) - 1)
        boxes.append((c[:cut], w[:cut]))
        boxes.append((c[cut:], w[cut:]))
    pal = np.array([(c * w[:, None]).sum(0) / w.sum() for c, w in boxes])
    return np.clip(np.round(pal), 0, 255).astype(np.uint8)


def cube(pal):
    g = np.arange(32) * 255.0 / 31.0
    r, gg, b = np.meshgrid(g, g, g, indexing="ij")   # [r, g, b]
    cell = np.stack([r, gg, b], -1).reshape(-1, 3)
    p = pal.astype(np.float64)
    near = np.empty(len(cell), np.int64)
    for i in range(0, len(cell), 4096):
        d = ((cell[i:i + 4096, None, :] - p[None]) ** 2).sum(-1)
        near[i:i + 4096] = d.argmin(1)
    lut = pal[near].reshape(32, 32, 32, 3)           # [r, g, b]
    img = np.zeros((32, 1024, 3), np.uint8)          # y = g, x = b*32 + r
    for b in range(32):
        img[:, b * 32:(b + 1) * 32] = lut[:, :, b].transpose(1, 0, 2)   # [g, r]
    return img


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    pal = median_cut(load(sys.argv[1:]))
    print(len(pal), "colours")
    Image.fromarray(cube(pal), "RGB").save(os.path.join(ROOT, "tiles", "palette_lut.png"), optimize=True)
    sw = np.zeros((16 * 8, 16 * 8, 3), np.uint8)
    for i, c in enumerate(pal):
        sw[(i // 16) * 8:(i // 16 + 1) * 8, (i % 16) * 8:(i % 16 + 1) * 8] = c
    Image.fromarray(sw, "RGB").save(os.path.join(ROOT, "tools", "mockups", "palette_swatches.png"))


if __name__ == "__main__":
    main()
