"""T192: the rivers' flow map, tiles/saltmere/riverflow.png, one pixel a tile, written by gen_world.py and read by water.gdshader
and ground.gdshader: R how white the water runs (0: not a river, 0.1: a still reach, 1: under a fall), G how far its banks may
wander off the tiles' edges (none at a lip, a foot, a bridge, a quay), B which way it runs (0.5: toward +y, 0 and 1: -x and +x)."""
import heapq
import math
import os

import numpy as np
from PIL import Image

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tiles", "saltmere", "riverflow.png")
REACH = {"tall": (1.0, 3.6), "rapids": (0.85, 3.0), "beck": (0.8, 1.7)}      # how white at the foot, tiles it takes to settle


def blur(A, s):
    r = int(3 * s + 0.5)
    k = np.exp(-0.5 * (np.arange(-r, r + 1) / s) ** 2)
    k /= k.sum()
    for ax in (0, 1):
        P = np.pad(A, [(r, r) if a == ax else (0, 0) for a in (0, 1)], mode="edge")
        A = sum(k[i] * np.take(P, range(i, i + A.shape[ax]), axis=ax) for i in range(2 * r + 1))
    return A


def box(A, r):
    P = np.pad(np.cumsum(np.cumsum(np.pad(A.astype(float), r, mode="edge"), 0), 1), ((1, 0), (1, 0)))
    n = 2 * r + 1
    return P[n:, n:] - P[:-n, n:] - P[n:, :-n] + P[:-n, :-n]


def make(rows, falls, riffles, stones, keep, town, sea=None):
    """rows: the map's; falls: BASE["falls"]; riffles, stones: tiles of the rocks in the water; keep: tiles whose bank must not
    move (pieces built to it); town: (x0, y0, x1, y1), whose quays are straight; sea: the sea's tiles, never a river (T163b)."""
    h, w = len(rows), len(rows[0])
    wet = np.array([[c in "~+" for c in r] for r in rows])
    Y, X = np.mgrid[0:h, 0:w]
    river = wet & (box(wet, 7) / 225.0 < 0.45) & ~(sea if sea is not None else False)
    # which way it runs: the long axis of the water round each tile, down-stream being +y (every fall looks that way)
    m, x_, y_ = (box(river * q, 3) for q in (1.0, X, Y))
    m = np.maximum(m, 1)
    cxx, cyy, cxy = box(river * X * X, 3) / m - (x_ / m) ** 2, box(river * Y * Y, 3) / m - (y_ / m) ** 2, box(river * X * Y, 3) / m - x_ * y_ / m ** 2
    th = 0.5 * np.arctan2(2 * cxy, cyy - cxx)
    white, still = np.where(river, 0.1, 0.0), np.zeros((h, w), bool)
    for f in falls:
        kind = "beck" if f["x"][0] == f["x"][1] else "tall" if f["drop"] > 4 else "rapids"
        top, far = REACH[kind]
        y0 = f["foot"] + (2 if kind == "rapids" else 0)
        q, D = [(0.0, x, y0) for x in range(f["x"][0], f["x"][1] + 1)], {}
        while q:
            d, x, y = heapq.heappop(q)
            if (x, y) in D or not (0 <= x < w and f["foot"] <= y < h) or not wet[y, x] or d > 14:
                continue
            D[x, y] = d
            for a in (-1, 0, 1):
                for b in (-1, 0, 1):
                    if a or b:
                        heapq.heappush(q, (d + math.hypot(a, b), x + a, y + b))
        for (x, y), d in D.items():
            white[y, x] = max(white[y, x], 0.1 + 0.9 * (top * math.exp(-(d / far) ** 1.4) + 0.12 * math.exp(-d / 7.0)))
        near = (X >= f["x"][0] - 2) & (X <= f["x"][1] + 2)
        still |= near & (Y >= f["foot"] - 3) & (Y <= f["foot"] + (2 if kind == "rapids" else 1))
        th[near & (np.abs(Y - f["foot"]) < 4)] = 0.0
        lip = river & near & (Y < f["foot"]) & (Y >= f["foot"] - 3)
        white[lip] = np.maximum(white[lip], 0.32 - 0.07 * (f["foot"] - Y[lip]))      # (it quickens to the lip)
    for (x, y), s, r in [(p, 0.5, 1.9) for p in riffles] + [(p, 0.2, 1.1) for p in stones]:
        white = np.maximum(white, np.where(river, 0.1 + s * np.exp(-(np.hypot(X - x, Y - y - 0.5) / r) ** 2), 0))
    still |= np.array([[c == "+" for c in r] for r in rows])
    for x, y in keep:
        still[y, x] = True
    still |= (X >= town[0] - 2) & (X < town[2] + 2) & (Y >= town[1] - 2) & (Y < town[3] + 2)
    near_still = box(still, 1) > 0
    share = box(river, 1) > 0                                             # (the bank's own tiles look it up too)
    wander = blur(np.where(near_still | ~share, 0.0, 1.0), 0.8) * (~still) * share
    # carried a tile or two past the banks, so the picture's own smoothing never fades it at the water's edge
    for A in (white, th):
        got = river.copy()
        for _ in range(2):
            n = box(got, 1)
            v = box(np.where(got, A, 0.0), 1) / np.maximum(n, 1)
            new = ~got & (n > 0)
            A[new] = v[new]
            got |= new
    S = blur(np.where(white > 0, 1.0, 0.0), 0.7)
    th = blur(th * (white > 0), 0.7) / np.maximum(S, 1e-3)
    P = np.stack([np.clip(white, 0, 1), np.clip(wander, 0, 1), np.clip(th / math.pi + 0.5, 0, 1)], -1)
    return Image.fromarray((P * 255 + 0.5).astype(np.uint8), "RGB")
