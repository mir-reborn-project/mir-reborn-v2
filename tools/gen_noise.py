#!/usr/bin/env python3
"""Writes tiles/noise.png: tileable noise the ground shader (ground.gdshader) uses.

Each channel is band-limited white noise (filtered in the frequency domain, so
it wraps seamlessly), normalised to 0..1:
  R, G  medium (about 6 cycles across)   warp the borders between ground types
  B     coarse (about 3 cycles)          picks between two texture placements (anti-tiling)
  A     coarse (about 2 cycles)          large light/dark, damp/dry patches

    python3 tools/gen_noise.py
"""
import os

import numpy as np
from PIL import Image

N = 256
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tiles", "noise.png")


def band(rng, lo, hi):
    f = np.fft.fftfreq(N) * N
    r = np.hypot(*np.meshgrid(f, f))
    spec = np.fft.fft2(rng.standard_normal((N, N)))
    spec *= np.exp(-((r - (lo + hi) / 2) / ((hi - lo) / 2)) ** 2)   # soft band-pass
    out = np.real(np.fft.ifft2(spec))
    out = (out - out.mean()) / (out.std() * 4) + 0.5                  # ~ +-2 sigma -> 0..1
    return np.clip(out, 0, 1)


rng = np.random.default_rng(1987)
chans = [band(rng, 4, 9), band(rng, 4, 9), band(rng, 2, 4), band(rng, 1, 3)]
img = np.stack([(c * 255).round().astype(np.uint8) for c in chans], axis=-1)
Image.fromarray(img, "RGBA").save(OUT, optimize=True)
print("wrote", os.path.abspath(OUT))
