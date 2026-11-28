#!/usr/bin/env python3
"""T94: one 256-colour palette from our own in-game shots, as a lookup texture.

    python3 tools/gen_palette.py [shot_dir ...]      (default: $SHOT_DIR or /tmp/shots)

Reads the `screenshots.gd` tour's world shots (town by day and night, the wilds, the
Warrens; the start screen, trade and quest windows and the inn/cottage interiors are
left out), runs median cut (weighted by pixel count, in sRGB) down to 256 colours and
writes `tiles/palette_lut.png`: a 32x32x32 colour cube laid out as 1024x32, where the cell
for (r, g, b) (each 0..31) is at x = b*32 + r, y = g and holds the palette colour nearest
to that cell's centre. `lighting.gdshader` reads it with nearest filtering, so no pixel can
leave the palette. Also writes `tools/.cache/palette.png` (the 256 swatches) for a look.
Original content only: the palette comes from our shots, never from another game.
"""
import os
import sys
import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKIP = ("s_start", "w_shop", "w_quest", "i_")
N = 256


def load(dirs):
    px = []
    for d in dirs:
        for f in sorted(os.listdir(d)):
            if not f.endswith(".png") or f.startswith(SKIP):
                continue
            im = np.asarray(Image.open(os.path.join(d, f)).convert("RGB"))
            h = im.shape[0]
            px.append(im[: int(h * 0.78)].reshape(-1, 3))   # leave the HUD's strip out
    return np.concatenate(px)


def median_cut(px, n):
    # quantise to 5 bits a channel and count, so each box is a few thousand weighted points
    q = px >> 3
    key = (q[:, 0].astype(np.int32) << 10) | (q[:, 1].astype(np.int32) << 5) | q[:, 2]
    k, cnt = np.unique(key, return_counts=True)
    pts = np.stack([(k >> 10) & 31, (k >> 5) & 31, k & 31], 1).astype(np.float64)
    boxes = [(pts, cnt.astype(np.float64))]
    while len(boxes) < n:
        # split the box with the biggest (weighted) spread along its longest axis
        best, bs = -1, -1.0
        for i, (p, w) in enumerate(boxes):
            if len(p) < 2:
                continue
            s = (p.max(0) - p.min(0)).max() * w.sum()
            if s > bs:
                best, bs = i, s
        if best < 0:
            break
        p, w = boxes.pop(best)
        ax = int(np.argmax(p.max(0) - p.min(0)))
        o = np.argsort(p[:, ax], kind="stable")
        p, w = p[o], w[o]
        cw = np.cumsum(w)
        cut = int(np.searchsorted(cw, cw[-1] / 2.0)) + 1
        cut = min(max(cut, 1), len(p) - 1)
        boxes.append((p[:cut], w[:cut]))
        boxes.append((p[cut:], w[cut:]))
    pal = []
    for p, w in boxes:
        pal.append((p * w[:, None]).sum(0) / w.sum())
    pal = np.array(pal) * 8 + 4   # back to 0..255 (cell centres)
    return np.clip(np.round(pal), 0, 255).astype(np.uint8)


def main():
    dirs = sys.argv[1:] or [os.environ.get("SHOT_DIR", "/tmp/shots")]
    px = load(dirs)
    pal = median_cut(px, N)
    print("pixels", len(px), "palette", len(pal))
    # the cube: cell (r, g, b) -> nearest palette colour to the cell's centre (levels i/31)
    lv = np.round(np.arange(32) * 255 / 31.0)
    r, g, b = np.meshgrid(lv, lv, lv, indexing="ij")
    cells = np.stack([r, g, b], -1).reshape(-1, 3)
    d = ((cells[:, None, :] - pal[None].astype(np.float64)) ** 2).sum(-1)
    near = pal[np.argmin(d, 1)].reshape(32, 32, 32, 3)   # [r][g][b]
    lut = np.zeros((32, 1024, 3), np.uint8)               # [y=g][x=b*32+r]
    for bi in range(32):
        lut[:, bi * 32 : bi * 32 + 32] = near[:, :, bi].transpose(1, 0, 2)
    Image.fromarray(lut).save(os.path.join(ROOT, "tiles", "palette_lut.png"))
    os.makedirs(os.path.join(ROOT, "tools", ".cache"), exist_ok=True)
    order = np.argsort(pal.astype(int) @ np.array([299, 587, 114]))
    sw = pal[order].reshape(16, 16, 3).repeat(16, 0).repeat(16, 1)
    Image.fromarray(sw).save(os.path.join(ROOT, "tools", ".cache", "palette.png"))


if __name__ == "__main__":
    main()
