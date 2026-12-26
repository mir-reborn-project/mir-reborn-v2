#!/usr/bin/env python3
"""The Lookout's rule (owner request, 2026-12-25): does the whole screen read, held in a hand?

  python3 tools/screen_check.py <dir>        the screens tools/tests/screen_shots.gd saved there (its top says how)

The phone is taken as 6.5 inches at 20:9: its screen is 68 mm high. The rules:
  hero    how far his colours stand off what is right behind and round him (CIE Lab, the middle of his outline's points): 14 or more
  shown   how much of him shows, against the other screens' middle: half or more (a big foe can hide him)
  dark    how much of the picture, the HUD off, is as good as black: under 40%
  cover   how much of the picture the HUD hides: under 25%
  text    the smallest writing on the screen: 1.6 mm letters or more (about what a phone's own small print is)
  touch   the smallest button: 7 mm or more across (48 dp, Android's own rule, is about 7.6)
  bars    how much of a 20:9 phone is black bars down the sides: none, the picture should fill it
Exit code is always 0 (it lists, never fails).
"""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter

MM = 68.0


def lab(a):
    a = a / 255.0
    a = np.where(a > 0.04045, ((a + 0.055) / 1.055) ** 2.4, a / 12.92)
    x = a @ np.array([[0.4124, 0.2126, 0.0193], [0.3576, 0.7152, 0.1192], [0.1805, 0.0722, 0.9505]]) / np.array([0.9505, 1, 1.089])
    f = np.where(x > 0.008856, np.cbrt(x), 7.787 * x + 16 / 116)
    return np.stack([116 * f[..., 1] - 16, 500 * (f[..., 0] - f[..., 1]), 200 * (f[..., 1] - f[..., 2])], -1)


def measure(d, i):
    full, bare, gone = (Image.open(d / f"{i}{s}.png").convert("RGB") for s in ("", "_bare", "_gone"))
    info = json.loads((d / f"{i}.json").read_text())
    F, B, G = (np.asarray(x, np.float32) for x in (full, bare, gone))
    (vw, vh), (ww, wh) = info["view"], info["window"]
    out = {"bars": max(0.0, 1 - (vw / vh) / (ww / wh))}      # the picture keeps its shape: what is left of the window is black
    him = np.abs(B - G).max(-1) > 10
    s = full.height / info["view"][1]      # only near him: water and flames move between the two shots
    hx, hy = info["hero"][0] * s, info["hero"][1] * s
    yy, xx = np.mgrid[:him.shape[0], :him.shape[1]]
    him &= (abs(xx - hx) < 75 * s) & (yy > hy - 125 * s) & (yy < hy + 25 * s)
    m = Image.fromarray((him * 255).astype(np.uint8)).filter(ImageFilter.MedianFilter(3))
    him = np.asarray(m) > 128
    out["seen"] = int(him.sum())
    if him.sum() > 200:
        rim = him & ~(np.asarray(m.filter(ImageFilter.MinFilter(7))) > 128)      # his outer 3 px
        ring = (np.asarray(m.filter(ImageFilter.MaxFilter(13))) > 128) & ~him     # the 6 px round him
        L = lab(B)
        k = 9
        ys, xs = np.nonzero(rim)
        got = []
        for y, x in list(zip(ys, xs))[::3]:
            s = (slice(max(0, y - k), y + k + 1), slice(max(0, x - k), x + k + 1))
            r = ring[s]
            if r.sum() > 8:
                got.append(np.linalg.norm(L[s][him[s]].mean(0) - L[s][r].mean(0)))
        out["hero"] = float(np.median(got)) if got else None
    lum = B @ np.array([0.2126, 0.7152, 0.0722])
    out["dark"] = float((lum < 13).mean())
    out["cover"] = float((np.abs(F - B).max(-1) > 8).mean())
    px = MM / info["view"][1]
    T = [(u[2] * px, u[1]) for u in info["ui"] if u[0] == "text" and u[4] > 1]
    H = [(min(u[3], u[4]) * px, u[1]) for u in info["ui"] if u[0] == "button" and min(u[3], u[4]) > 1]
    out["text"], out["touch"] = min(T, default=None), min(H, default=None)
    return out


def report(d):
    d = Path(d)
    R = {f.stem: measure(d, f.stem) for f in sorted(d.glob("*.json"))}
    print(f"The Lookout: {len(R)} screens")

    def rule(name, text, bad, key=""):
        key = key or name
        rows = [(k, text(r[key]), bad(r[key])) for k, r in R.items() if r.get(key) is not None]
        n = sum(x[2] for x in rows)
        print(f"{name:7s}{'OUT ' if n else 'PASS'} {n} of {len(rows)}   " + "; ".join(f"{k} {t}{' *' if b else ''}" for k, t, b in rows))
    rule("hero", lambda v: f"{v:.0f}", lambda v: v < 14)
    usual = float(np.median([r["seen"] for r in R.values()])) or 1.0
    rule("shown", lambda v: f"{100 * v / usual:.0f}%", lambda v: v < 0.5 * usual, "seen")
    rule("dark", lambda v: f"{100 * v:.0f}%", lambda v: v > 0.4)
    rule("cover", lambda v: f"{100 * v:.0f}%", lambda v: v > 0.25)
    rule("text", lambda v: f"{v[0] * 0.7:.1f} mm ({v[1]!r})", lambda v: v[0] * 0.7 < 1.6)      # a capital is ~0.7 of the font's size
    rule("touch", lambda v: f"{v[0]:.1f} mm ({v[1]})", lambda v: v[0] < 7)
    rule("bars", lambda v: f"{100 * v:.0f}%", lambda v: v > 0.02)
    return R


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    report(sys.argv[1])
