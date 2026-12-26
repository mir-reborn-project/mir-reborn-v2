"""Before one clip of the heroes is drawn anew: do today's renders match the sheets the game already has?

  python3 tools/hero_match.py <raw dir>     Idle's frame 1 (its second) facing 0 and 270, rendered into <raw dir> by
      ANIM_FRAMES=1 ANIM_DIRS=0,270 ONLY=Idle CHAR_OUT=<raw dir> python3 tools/render_chars.py <sets>

A set drawn from other parts, or with a texture missing, changes colour each time its clip changes (2026-12-25: the
swing's first draft was a fifth darker than his stand). Prints each set's mean colour against the sheet's, and how much of
the figure lies more than a pixel outside its other; OUT past 2 of 255 (a thin blade: 6) or 3%.
"""
import json
import os
import sys

import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def wide(m):
    p = np.pad(m, 1)
    return np.logical_or.reduce([p[1 + y:p.shape[0] - 1 + y, 1 + x:p.shape[1] - 1 + x] for y in (-1, 0, 1) for x in (-1, 0, 1)])


def fit(a, b):
    """How much of each figure lies more than a pixel outside the other, one slid over the other to the best place."""
    h, w = max(a.shape[0], b.shape[0]) + 6, max(a.shape[1], b.shape[1]) + 6
    base = np.zeros((h, w), bool)
    base[3:3 + a.shape[0], 3:3 + a.shape[1]] = a
    best = 1.0
    for y in range(h - b.shape[0] + 1):
        for x in range(w - b.shape[1] + 1):
            m = np.zeros((h, w), bool)
            m[y:y + b.shape[0], x:x + b.shape[1]] = b
            best = min(best, ((m & ~wide(base)).sum() + (base & ~wide(m)).sum()) / max(1, (m | base).sum()))
    return best


def solid(im):
    a = np.asarray(im.convert("RGBA")).astype(float)
    m = a[..., 3] > 128
    ys, xs = np.nonzero(m)
    a, m = (v[ys.min():ys.max() + 1, xs.min():xs.max() + 1] for v in (a, m))
    return a[m][:, :3].mean(0), m


def main(raw):
    t = open(os.path.join(ROOT, "data", "sprites.gd")).read()
    sheets = json.loads(t[t.index("SPRITES :=") + 10:].strip())
    bad = 0
    for s in sorted(os.listdir(raw)):
        for d in ("000", "270"):
            p = os.path.join(raw, s, "Idle_Body_%s.png" % d)
            if not os.path.exists(p):
                continue
            w, h, _, cols = sheets[s]["Idle_" + d][:4]
            old = Image.open(os.path.join(ROOT, "sprites", s, "Idle_%s.png" % d))
            k = old.width / (w * cols)
            ca, ma = solid(old.crop((round(w * k), 0, round(2 * w * k), round(h * k))))        # frame 1, as ANIM_FRAMES=1
            new = Image.open(p)
            cb, mb = solid(new.crop((0, 0, new.height, new.height)))
            far, out = abs(ca - cb).max(), fit(ma, mb)
            ok = far <= (6 if "_w_" in s else 2) and out <= 0.03
            bad += not ok
            print("%-4s %-26s %s  colour %5.1f %5.1f %5.1f / %5.1f %5.1f %5.1f  outline %2d%%" % (
                "ok" if ok else "OUT", s, d, *ca, *cb, round(out * 100)))
    print("hero_match:", "PASS" if not bad else "%d OUT" % bad)
    return bad


if __name__ == "__main__":
    sys.exit(1 if main(sys.argv[1]) else 0)
