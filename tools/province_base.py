#!/usr/bin/env python3
"""The province's base (owner request, 2026-12-21): Saltmere's land built land first. A sketch for the owner.

Owner: "Can the geographer look at the map as a whole. Its original design doesnt have to be set in stone. The set
pieces can be placed anywhere that it sees fit. Dungeons on either side of a river vally. The mill appears to be a the
source of a tributary. Lets work out a good base to put all of our set pieces on rather than retrofit upgrades into a
grid like map."

gen_world.py draws today's land as bands: moor and heath above a scarp at y 100 split by a ruled line at x 112,
meadows with a river along a sine, a ridge at y 165, a rectangle of marsh, and the valley added in the east with the
river rising at the mill. The Geographer (REVISE, 2026-12-21) asked for the land first. So this builds, in order:

  1. the relief (`land`): the country tilts from the north crags down to the south coast, every steep face looking
     south or east (toward the camera, as elevation.gd needs); the Downs (the barrow moor) a plateau in the west, Ember's
     heath a plateau in the north-east behind a south-facing scarp, the lowland between them and the sea;
  2. the water that runs down it (`RIVERS`): each river rises at a real source and falls all the way to the sea or
     to a bigger river, its bed cut into the land below its banks; tributaries join and never split;
  3. each country by the land (height, which side of the river, the faces, wetness), never by a ruled line;
  4. every set piece on a site that suits it (`SITES`: tile, what, why), the town's stamp (tools/town.py, passed at
     Gate 13d) pasted from the game's rows unchanged.

    python3 tools/province_base.py tools/mockups/province_base.png    # the sheet: from above and from the camera

It writes no data file: since T166 gen_world.py builds Saltmere on build() (its G the game's ground characters, its O
T64's object names, H the heights it writes).
"""
import collections
import math
import os
import re
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, HT = 256, 280
TOWN, TN = (88, 176), 80                    # the town's stamp: x 88-167, its rows y 176-279 (the sea included)
CAP = 0.6                                   # elevation.gd: no rise toward +x or +y steeper than this a tile
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
X, Y = np.meshgrid(np.arange(W, dtype=float), np.arange(HT, dtype=float))


def ss(a, b, t):
    t = np.clip((np.asarray(t, dtype=float) - a) / (b - a), 0.0, 1.0)
    return t * t * (3 - 2 * t)


def vnoise(seed, cell):
    """Smooth noise in about -1..1, features about `cell` tiles across."""
    rng = np.random.default_rng(seed)
    gw, gh = W // cell + 4, HT // cell + 4
    img = Image.fromarray(rng.random((gh, gw)).astype(np.float32), mode="F").resize((gw * cell, gh * cell), Image.BICUBIC)
    a = np.asarray(img, dtype=float)[cell:cell + HT, cell:cell + W]
    return (a - 0.5) * 2.4


def shore(x):                                # today's coast line (gen_world.py SHORE): the wrecks stay in its swash
    return 245 + np.round(1.6 * np.sin(x / 6.0) + 1.0 * np.sin(x / 2.3))


def ds(x):                                   # the Downs' south scarp (faces south), wandering
    return 128 + 6 * np.sin(x / 15.0 + 1) + 2.5 * np.sin(x / 4.7)


def es(x):                                   # the Ember scarp (faces south-east): the heath's edge, from the valley north-east
    return 84 - 40 * ss(165, 240, x) + 3.5 * np.sin(x / 13.0) + 1.5 * np.sin(x / 5.7)


def rim(x):                                  # the north crags' foot, ragged
    return 11 + 3 * np.sin(x / 7.0) + 2 * np.sin(x / 3.1 + 1) + 2.5 * np.sin(x / 17.0)


# ---------------------------------------------------------------------------------------------------------- the water
# Each river: its points from the source down; its water's radius at the source and at the end; its floor's half-width;
# how steep its walls may be (a wall rising toward +x or +y is held to CAP whatever this says).
MILL_R = 231                                 # the Millburn's line past the mill (T115's HX; the mill sits west of it)
MILL_HY = int(round(float(es(MILL_R)))) + 2  # T115's HY: the fall's foot, the weir; the mill's box from HY + 2
RIVERS = {
    "salt": dict(name="the Salt", pts=[(138, 15), (139, 24), (141, 34), (145, 46), (149, 58), (151, 70), (150, 82),
                                       (147, 94), (146, 106), (150, 118), (156, 129), (161, 141), (164, 154), (170, 166),
                                       (168, 178), (174, 190), (170, 202), (175, 214), (171, 226), (172, 238), (171, 256)],
                 w=(1.1, 2.1), floor=(3.0, 9.0, 6.0), wall=(3.2, 1.2, 0.6), bed=25.0),
    "millburn": dict(name="the Millburn", pts=[(247, 11), (243, 19), (238, 27), (234, MILL_HY - 10), (MILL_R, MILL_HY - 4),
                                                (MILL_R, MILL_HY + 4), (MILL_R, MILL_HY + 17), (228, MILL_HY + 27), (221, 84),
                                                (213, 94), (202, 103), (190, 110), (178, 116), (167, 122), (159, 127)],
                     w=(0.8, 1.35), floor=(2.0, 3.0, 3.0), wall=(1.4, 1.2, 0.9), into="salt"),
    "westburn": dict(name="the West Burn", pts=[(38, 56), (46, 64), (54, 74), (59, 88), (62, 102), (64, 116), (66, 128),
                                                 (66, 140), (63, 154), (60, 170), (56, 186), (52, 202), (48, 214), (45, 226),
                                                 (49, 237), (47, 252)],
                     w=(0.6, 1.1), floor=(2.0, 3.0, 4.0), wall=(1.6, 1.2, 0.8), into="sea"),
    "oakbrook": dict(name="the Oak Brook", pts=[(98, 96), (94, 108), (90, 120), (87, 132), (82, 146), (74, 160), (66, 172),
                                                (59, 182)],
                     w=(0.5, 0.8), floor=(1.5, 2.0, 2.5), wall=(1.4, 1.2, 0.9), into="westburn"),
}
TARN = (32, 48, 6.5)                         # the moor's tarn (the West Burn's source): centre, radius
CREEKS = [[(173, 236), (181, 233), (189, 235), (197, 231), (204, 233)], [(173, 214), (182, 211), (191, 214), (199, 210)],
          [(189, 235), (194, 241)], [(182, 211), (186, 204)], [(197, 231), (203, 224), (211, 222)]]   # tidal, into the Salt
MARSH = (197, 222, 27.0, 23.0)               # the Salt's estuary flats: centre and half-axes

# --------------------------------------------------------------------------------------------------------- the sites
# Placed by hand, Mir's way: tile, what, why (the land's reason for it being there).
SITES = [
    ("mill", (MILL_R - 9, MILL_HY + 4), "the mill",
     "on the Millburn just below its fall through the Ember scarp: a weir at the fall's foot, the race down its east side"),
    ("warrens", (177, int(round(float(es(177)))) + 3), "the Warrens' mouth",
     "east side of the valley: in the Ember scarp's south face where it ends over the valley"),
    ("hollow", (121, 22), "the Hollow Deep's mouth",
     "west side of the valley: in the south face of a spur of the Downs at the valley's head, under the pass"),
    ("pass", (131, 3), "the rockfall pass", "a saddle in the north crags above the Salt's spring: the way out north (T129)"),
    ("ford", (142, 33), "the ford stone", "where the Hollow track fords the Salt in the gorge, below the Deep"),
    ("gibbet", (162, 121), "gibbet at the crossroads", "where the mill lane leaves the valley road, by the Millburn's bridge"),
    ("burntmill", (241, 21), "the burnt mill", "on the Millburn's upper course on the heath: the old mill, burnt with it"),
    ("cairn", (80, 60), "cairn on the Downs", "the Downs' summit"),
    ("stones", (64, 36), "ring of standing stones", "a flat shoulder of the Downs, the tarn below"),
    ("lone_oak", (102, 150), "the Lone Oak", "a knoll in the lowland meadows, the west track beside it"),
    ("tower", (192, 186), "ruined watchtower", "a knoll on the east slope over the Salt's mouth and the marsh"),
    ("shrine", (198, 224), "great seal shrine", "the marsh's firm hummock between the creeks"),
    ("grey", (58, 243), "wreck of the Grey Margaret", "in the West Burn's cove (T104b's beach)"),
    ("last", (226, 243), "Last light (east wreck)", "in the cove under the east cliffs (T104b's beach)"),
    ("fisher", (78, 233), "fisher's cairn", "the cliff top west of the town, over the harbour's approach"),
]
SITE = {k: t for k, t, _, _ in SITES}
SHRINES = [(184, 214), (208, 234), (190, 239), (212, 216), (198, 224)]
GATES = {"north gate": (111, 198), "north-east gate": (150, 198), "west gate": (92, 229), "east gate": (155, 228)}


def shift(a, dx, dy, fill=False):
    """a moved by (dx, dy) tiles, no wrap: out[y, x] = a[y - dy, x - dx]."""
    out = np.full_like(a, fill)
    ys, yd = (slice(0, HT - dy), slice(dy, HT)) if dy >= 0 else (slice(-dy, HT), slice(0, HT + dy))
    xs, xd = (slice(0, W - dx), slice(dx, W)) if dx >= 0 else (slice(-dx, W), slice(0, W + dx))
    out[yd, xd] = a[ys, xs]
    return out


def chaikin(pts, n=3):
    p = np.array(pts, dtype=float)
    for _ in range(n):
        q = [p[0]]
        for a, b in zip(p[:-1], p[1:]):
            q += [0.75 * a + 0.25 * b, 0.25 * a + 0.75 * b]
        q.append(p[-1])
        p = np.array(q)
    return p


def resample(p, step=0.5):
    seg = np.hypot(*np.diff(p, axis=0).T)
    s = np.concatenate([[0], np.cumsum(seg)])
    t = np.arange(0, s[-1], step)
    return np.stack([np.interp(t, s, p[:, 0]), np.interp(t, s, p[:, 1])], axis=1), t / s[-1]


def nearest(samples):
    """For every tile: the distance to the nearest sample and its index."""
    d = np.empty((HT, W)); idx = np.empty((HT, W), dtype=int)
    for y0 in range(0, HT, 20):
        xs, ys = X[y0:y0 + 20].ravel(), Y[y0:y0 + 20].ravel()
        d2 = (xs[:, None] - samples[None, :, 0]) ** 2 + (ys[:, None] - samples[None, :, 1]) ** 2
        k = d2.argmin(axis=1)
        idx[y0:y0 + 20] = k.reshape(-1, W)
        d[y0:y0 + 20] = np.sqrt(d2[np.arange(len(k)), k]).reshape(-1, W)
    return d, idx


def capped(rate, ux, uy):
    """A wall's rise a tile toward (ux, uy), held to CAP toward +x and +y."""
    lim = 0.92 * CAP / np.maximum(1e-3, np.maximum(np.maximum(ux, 0), np.maximum(uy, 0)))
    return np.minimum(rate, lim)


def fold_cap(H, fixed=None):
    """elevation.gd's rule: no rise toward +x or +y steeper than CAP a tile (one raster sweep is exact)."""
    i = np.arange(W) * CAP
    for y in range(HT):
        row = H[y] if y == 0 else np.minimum(H[y], H[y - 1] + CAP)
        row = np.minimum.accumulate(row - i) + i
        H[y] = row if fixed is None else np.where(fixed[y], H[y], row)
    return H


def raise_up(H, fixed):
    """Land up-screen of a tile (a pad, a bed) too low for it is raised to within CAP of it; fixed tiles stay."""
    i = np.arange(W) * CAP
    for y in range(HT - 1, -1, -1):
        row = H[y] if y == HT - 1 else np.maximum(H[y], H[y + 1] - CAP)
        m = np.maximum.accumulate((row - i)[::-1])[::-1]
        H[y] = np.where(fixed[y], H[y], np.maximum(row, m + i))
    return H


def build(town=None):
    """The land. `town`: the town's stamp, its rows from TOWN[1] down, TN wide (T166: gen_world.py passes tools/town.py's);
    without it, the stamp is read from the game's rows (data/world_saltmere.gd)."""
    n1, n2, n3, n4 = vnoise(11, 26), vnoise(12, 9), vnoise(13, 44), vnoise(14, 16)
    if town is None:
        rows = re.findall(r'^\t"([^"]*)",?$', open(os.path.join(ROOT, "data", "world_saltmere.gd")).read().split("const HEIGHTS")[0], re.M)
        town = [r[TOWN[0]:TOWN[0] + TN] for r in rows[TOWN[1]:]]
    stamp = np.zeros((HT, W), dtype=bool); stamp[TOWN[1]:, TOWN[0]:TOWN[0] + TN] = True
    tch = np.full((HT, W), " ")
    for y in range(TOWN[1], HT):
        tch[y, TOWN[0]:TOWN[0] + TN] = [("." if c == "^" and y < TOWN[1] + 2 else c) for c in town[y - TOWN[1]]]
    sea = (~stamp & (Y >= shore(X))) | (stamp & (tch == "~"))

    # ---- 1. the relief: the regional rise, the Downs, the Ember scarp, the north crags
    L = 7 + 0.105 * (245 - Y) + 2.2 * n1 + 0.7 * n2 + 2.4 * n3 + 1.3 * n4
    downs = 26 + 8 * np.exp(-((X - 80) ** 2 + (Y - 60) ** 2) / (2 * 34.0 ** 2)) + 1.8 * n1 + 0.8 * n2
    k = ss(ds(X) + 1.5, ds(X) - 2.5, Y) * ss(175, 140, X)
    L = L * (1 - k) + np.maximum(L, downs) * k
    L = L + 0.05 * np.maximum(0, X - 150)                                    # the east rises gently away from the valley
    L = L + 9 * ss(es(X) + 1.5, es(X) - 2.5, Y) * ss(148, 172, X)             # the Ember scarp's step
    L = L + 14 * ss(rim(X) + 5, rim(X) - 3, Y)                               # the north crags
    L = np.minimum(L, 31 + 0.6 * np.abs(X - 131) + 0.5 * Y)                  # the pass: a saddle in them over the spring
    L = np.maximum(L, 0.5)

    # ---- the bowls the land falls into: the town's, the marsh's, the coves'
    dtown = np.hypot(np.maximum(0, TOWN[0] - X) + np.maximum(0, X - (TOWN[0] + TN - 1)), np.maximum(0, TOWN[1] - Y))
    L = np.minimum(L, np.where(stamp, 0.0, 0.3 + 0.45 * dtown + 0.4 * n2))
    b = np.hypot((X - MARSH[0]) / MARSH[2], (Y - MARSH[1]) / MARSH[3])
    L = np.minimum(L, 0.5 + 0.25 * n2 + 0.5 * MARSH[3] * np.maximum(0, b - 1 - 0.15 * n1))
    for cx, cy, r in ((54, 246, 9), (227, 246, 7)):
        d = np.hypot(X - cx, Y - cy)
        L = np.minimum(L, 0.4 + 0.15 * np.maximum(0, d - 3) + 0.9 * np.maximum(0, d - r))

    # ---- 2. the water: each bed falls from its source and is cut into the land
    H = L.copy()
    water = sea.copy()
    info = {}
    for key in ("salt", "millburn", "westburn", "oakbrook"):
        R = RIVERS[key]
        smp, s = resample(chaikin(R["pts"]))
        ground = H[np.clip(smp[:, 1].round().astype(int), 0, HT - 1), np.clip(smp[:, 0].round().astype(int), 0, W - 1)]
        if key == "salt":
            bed = np.minimum(R["bed"] * (1 - s) ** 1.45, np.minimum.accumulate(ground) - 2.5)
        else:
            bed = np.minimum.accumulate(ground) - 1.0
        bed = np.maximum(np.minimum.accumulate(bed), 0.0)
        if R.get("into") in info:
            end = info[R["into"]]["bed_at"](smp[-1])
            bed = np.maximum(bed, end)
        bed[-1] = min(bed[-1], bed[-2])
        d, idx = nearest(smp)
        sp = s[idx]
        wr = R["w"][0] + (R["w"][1] - R["w"][0]) * sp
        if key == "salt":                                                   # the trunk wider below the Millburn's join
            sj = s[np.hypot(*(smp - np.array(RIVERS["millburn"]["pts"][-1], dtype=float)).T).argmin()]
            wr = wr + 0.6 * ss(sj - 0.005, sj + 0.03, sp)
        f0, f1, f2 = R["floor"]
        hw = np.where(sp < 0.5, f0 + (f1 - f0) * ss(0.2, 0.5, sp), f1 + (f2 - f1) * ss(0.6, 0.9, sp))
        r0, r1, r2 = R["wall"]
        rate = np.where(sp < 0.3, r0 + (r1 - r0) * ss(0.2, 0.3, sp), r1 + (r2 - r1) * ss(0.4, 0.8, sp))
        ux, uy = (X - smp[idx, 0]) / np.maximum(d, 1e-3), (Y - smp[idx, 1]) / np.maximum(d, 1e-3)
        V = bed[idx] + np.where(d <= wr, 0.0, 0.4 + 0.05 * np.minimum(d - wr, hw)) + capped(rate, ux, uy) * np.maximum(0, d - hw - wr)
        H = np.minimum(H, V)
        wet = (d <= wr) & ~stamp
        water |= wet
        smp_i = smp.copy()
        info[key] = dict(smp=smp_i, bed=bed, d=d, idx=idx, wr=wr, wet=wet,
                         bed_at=(lambda p, smp_i=smp_i, bed=bed: float(bed[np.hypot(*(smp_i - p).T).argmin()])))
    # the tarn in its hollow, the West Burn's source
    tx, ty, tr = TARN
    dt = np.hypot(X - tx, Y - ty)
    lvl = float(info["westburn"]["bed"][0]) + 0.2
    H = np.minimum(H, np.where(dt <= tr, lvl, lvl + 0.4 + 0.5 * np.maximum(0, dt - tr)))
    water |= dt <= tr
    ob0 = RIVERS["oakbrook"]["pts"][0]                       # T166 (the Geographer): the Oak Brook rises at a spring pool
    dsp = np.hypot(X - ob0[0], Y - ob0[1])
    H = np.where(dsp <= 1.6, np.minimum(H, float(info["oakbrook"]["bed"][0])), H)
    water |= dsp <= 1.6
    # the marsh's creeks (dead ends the tide fills, draining to the Salt) and its pools
    creek = np.zeros((HT, W), dtype=bool)
    for c in CREEKS:
        smp, _ = resample(np.array(c, dtype=float), 0.4)
        for px, py in smp:
            creek[int(round(py)), int(round(px))] = True
    pools = (b < 0.85) & (n2 > 0.75) & ~creek
    marsh_low = (b < 1.05 + 0.15 * n1) & ~stamp
    water |= creek | pools
    H = np.where(creek | pools, np.minimum(H, 0.2), H)

    # ---- the sea at 0 m, the town flat, the cap; the mill's pad
    H[sea] = 0.0
    H[stamp] = 0.0
    beside = np.zeros_like(sea)
    for dx, dy in [(1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, -1), (1, -1), (-1, 1)]:
        beside |= shift(sea, dx, dy)
    H[beside & ~sea] = 0.0
    fixed = sea | beside | stamp | water
    H = fold_cap(H)
    mx, my = SITE["mill"]
    box = (slice(MILL_HY + 1, MILL_HY + 18), slice(MILL_R - 15, MILL_R - 2))
    pad = float(np.median(H[box]))
    H[box] = pad
    padm = np.zeros_like(sea); padm[box] = True
    for (mx_, my_) in (SITE["warrens"], SITE["hollow"]):                     # each mouth: a pad, its hill behind higher
        fr = (slice(my_, my_ + 4), slice(mx_ - 6, mx_ + 7))
        h0 = float(np.median(H[fr]))
        H[fr] = h0
        bk = (slice(max(0, my_ - 9), my_), slice(mx_ - 6, mx_ + 7))
        H[bk] = np.maximum(H[bk], h0 + 7.0)
        padm[fr] = True
    for _ in range(3):
        H = raise_up(H, fixed | padm)
        H = fold_cap(H, fixed | padm)
    H = fold_cap(H, sea | beside | stamp | padm)        # a fall's water too (lowering it never makes a bed rise downstream)

    # ---- the faces: a drop toward the camera steeper than this is a face (crags: rock pieces, not walkable)
    drop = np.maximum(H - shift(H, -1, 0, 0.0), H - shift(H, 0, -1, 0.0))
    drop[:, -1] = 0; drop[-1, :] = 0
    crag = (drop > 1.25) & ~water & ~stamp & ~beside
    crag |= ((X < 2) | (X > W - 3)) & ~sea & ~stamp
    near_crag = np.zeros_like(crag)
    for dx, dy in [(1, 0), (0, 1), (1, 1), (2, 0), (0, 2), (2, 1), (1, 2)]:
        near_crag |= shift(crag, dx, dy)

    # ---- 3. the countries by the land
    salt = info["salt"]
    west_of_salt = X < salt["smp"][salt["idx"], 0]
    G = np.full((HT, W), ".", dtype=object)
    floor_ = info["salt"]["d"] < 9 + 5 * n4 + 2 * n2                         # the valley's floor: meadow, wandering
    G[west_of_salt & (H > 21 + 2.5 * n2 + 1.5 * n4) & ~floor_] = "-"         # the barrow moor: the Downs' top
    G[~west_of_salt & (H > 12.5 + 3 * n2 + 2 * n4) & ~floor_] = "%"          # Ember's heath: the east side, dry
    combe = (info["millburn"]["d"] < 5 + 2 * n2) & (Y > es(X) + 2)
    G[combe & (G == "%")] = "."                                              # the Millburn's combe: grass, oaks
    G[near_crag & (G != "~")] = "$"                                          # scree under every face
    G[marsh_low] = "&"
    bank = np.zeros_like(sea)
    for key in RIVERS:
        r = info[key]
        bank |= (r["d"] > r["wr"]) & (r["d"] <= r["wr"] + 1.3)
    bank |= (dt > tr) & (dt <= tr + 1.6)
    bank &= ~stamp & ~water
    lower = Y > 190
    G[bank & lower] = "&"                                                    # the tidal reach's mud
    G[bank & ~lower & (n2 > 0.35)] = "$"                                     # gravel on the bends
    G[bank & ~lower & (n2 <= 0.35) & (n2 > -0.4)] = ","                      # bare earth banks
    G[bank & ~lower & (n2 <= -0.4)] = "$"                                    # stones
    G[(dt > tr) & (dt <= tr + 1.6)] = "$"                                    # the tarn's stony shore
    G[(dsp > 1.6) & (dsp <= 3.4) & ~water] = "&"                             # the spring's mud
    for cx, cy, r in ((54, 246, 11), (227, 246, 9), (171, 247, 6)):          # the coves' beaches
        G[(np.hypot(X - cx, Y - cy) < r) & (H < 1.6) & ~water] = "_"
    G[beside & ~sea & (G == ".")] = "$"                                      # the cliffs' feet (T163: rock faces)
    G[marsh_low & beside] = "_"                                              # the marsh's bar
    G[water] = "~"
    G[crag] = "^"
    G[stamp] = "T"                                                           # the town's rows (drawn from tch)

    # ---- objects: woods, pines, copses, barrows (a deterministic scatter, thinned like gen_world.py)
    rng = np.random.default_rng(2026)
    rnd = rng.random((HT, W))
    O = np.full((HT, W), "", dtype=object)
    mill_d = info["millburn"]["d"]
    open_ = ~water & ~crag & ~stamp & ~bank & (G != "_") & (G != "&") & (G != "$")
    woods = open_ & (X < 92) & (Y > ds(X) + 3) & (n1 + 0.6 * n2 > 0.1) & (rnd < 0.3)
    woods |= open_ & (mill_d < 7) & (Y > es(X) + 3) & (rnd < 0.22)
    woods |= open_ & (G == ".") & (rnd < 0.006)
    O[woods] = "oak"
    O[open_ & (G == "-") & (H > 29) & (Y < 75) & (X < 75) & (rnd < 0.16)] = "fpine"
    O[open_ & (G == "%") & (Y < es(X) - 2) & (n2 > 0.5) & (rnd < 0.32)] = "burnt"
    grass = G == "."
    edge = np.zeros_like(grass)
    for dx in (-2, -1, 0, 1, 2):
        for dy in (-2, -1, 0, 1, 2):
            edge |= shift(grass, dx, dy)
    O[open_ & (G == "%") & edge & (O == "") & (rnd < 0.22)] = "gorse"        # gorse where the heath meets the meadow
    barrows = []
    for i in np.argsort(rnd.ravel()):
        y, x = divmod(int(i), W)
        if G[y, x] == "-" and open_[y, x] and drop[y, x] < 0.4 and all(math.hypot(x - u, y - v) > 9 for u, v in barrows):
            barrows.append((x, y)); O[y, x] = "barrow"
        if len(barrows) >= 28:
            break
    sx, sy = SITE["stones"]
    for a in range(7):
        O[int(round(sy + 3.5 * math.sin(a * 0.9))), int(round(sx + 3.5 * math.cos(a * 0.9)))] = "stone"
    for x, y in SHRINES:
        O[y, x] = "shrine"
    kept = []
    for y, x in zip(*np.nonzero(np.isin(O, ["oak", "fpine"]))):             # life-size trees: 4 tiles apart
        if any((x - u) ** 2 + (y - v) ** 2 < 16 for u, v in kept[-400:]):
            O[y, x] = ""
        else:
            kept.append((x, y))

    # ---- roads (the hand-written list): the valley road east of the Salt, its branches
    sm = salt["smp"]
    vr = [(float(p[0]) + 7, float(p[1])) for p in sm[::14] if 20 < p[1] < 160][::-1] + [(141, 12), (131, 3)]
    vr = [p for p in vr if p[1] < 170]
    vr = [(150, 176), (153, 168)] + vr
    ROADS = {
        "the valley road (the trade road)": vr,
        "the mill lane": [(162, 121), (172, 116), (186, 110), (200, 103), (212, 96), (218, MILL_HY + 18)],
        "the Warrens' track": [(158, 96), (166, 92), SITE["warrens"]],
        "the Hollow track": [(149, 36), (142, 33), (134, 28), SITE["hollow"]],
        "the west track": [(111, 176), (108, 165), (102, 154), (88, 146), (74, 138), (70, 126), (72, 108), (76, 86),
                           SITE["cairn"], (70, 46), SITE["stones"], (44, 46)],
        "the coast road east": [(168, 228), (180, 227), (190, 214), (196, 200), (192, 188), (204, 190), (216, 200),
                                (222, 214), (226, 232)],
    }
    road = np.zeros_like(sea)
    for pts in ROADS.values():
        smp, _ = resample(chaikin(pts, 2), 0.4)
        for px, py in smp:
            for yy in range(int(py) - 2, int(py) + 3):
                for xx in range(int(px) - 2, int(px) + 3):
                    if 0 <= xx < W and 0 <= yy < HT and (xx - px) ** 2 + (yy - py) ** 2 <= 2.0 and not stamp[yy, xx]:
                        road[yy, xx] = True
    bridge = road & water & ~sea
    road &= ~sea
    O[road] = ""
    G[road & ~water] = ","                                                   # (a road through a face cuts it: T166)
    G[bridge] = "#"
    crag &= ~road

    # ---- the walks (8 directions, no corner cutting, one step a tile): from each gate
    solid_town = ~np.isin(tch, list(".,:_=+123456789JDFRfgaszGvuMQqS09;d"))
    walk = ~(sea | (water & ~bridge) | crag | (O != "") | (stamp & solid_town))
    walk[TOWN[1]:TOWN[1] + 1, :] |= False

    def bfs(start):
        dist = np.full((HT, W), -1, dtype=int)
        q = collections.deque([start]); dist[start[1], start[0]] = 0
        while q:
            x, y = q.popleft()
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    nx, ny = x + dx, y + dy
                    if (dx or dy) and 0 <= nx < W and 0 <= ny < HT and dist[ny, nx] < 0 and walk[ny, nx] and \
                            (not (dx and dy) or (walk[y, nx] and walk[ny, x])):
                        dist[ny, nx] = dist[y, x] + 1
                        q.append((nx, ny))
        return dist
    goals = {"the mill": (SITE["mill"][0], MILL_HY + 13), "the Warrens": (SITE["warrens"][0], SITE["warrens"][1] + 2),
             "the Hollow Deep": (SITE["hollow"][0], SITE["hollow"][1] + 2), "the pass": (131, 4)}
    walks = {}
    for gname, g in GATES.items():
        gx, gy = g
        st = next(((x, y) for r in range(0, 4) for y in range(gy - r, gy + r + 1) for x in range(gx - r, gx + r + 1)
                   if walk[y, x]), g)
        dist = bfs(st)
        walks[gname] = {k: int(dist[v[1], v[0]]) if dist[v[1], v[0]] >= 0 else None for k, v in goals.items()}
        walks[gname]["_dist"] = dist

    # ---- the checks the land must pass
    bad = sorted(set([(int(x) + 1, int(y)) for y, x in zip(*np.nonzero(H[:, 1:] - H[:, :-1] > CAP + 1e-6))] +
                     [(int(x), int(y) + 1) for y, x in zip(*np.nonzero(H[1:, :] - H[:-1, :] > CAP + 1e-6))]))
    viol = int(((H[:, 1:] - H[:, :-1] > CAP + 1e-6).sum()) + ((H[1:, :] - H[:-1, :] > CAP + 1e-6).sum()))
    beside_bad = int((H[beside & ~sea] > 1e-6).sum())
    rivers_ok = {k: bool(np.all(np.diff(info[k]["bed"]) <= 1e-9)) for k in RIVERS}
    return dict(H=H, G=G, O=O, tch=tch, stamp=stamp, sea=sea, water=water, crag=crag, road=road, bridge=bridge,
                info=info, walks=walks, goals=goals, roads=ROADS, checks=dict(fold=viol, beside_sea=beside_bad,
                rivers_fall=rivers_ok, mill_pad=pad, fold_at=bad[:12]), n2=n2)


# --------------------------------------------------------------------------------------------------------- the sheet
COL = {".": (92, 112, 64), "-": (112, 118, 92), "%": (112, 84, 58), "*": (60, 50, 42), "$": (128, 122, 112),
       "&": (84, 82, 60), "_": (196, 182, 140), ",": (140, 112, 78), "~": (48, 76, 104), "#": (150, 120, 80),
       "^": (70, 66, 62)}
TOWN_COL = {"~": (48, 76, 104), ":": (150, 146, 136), "+": (150, 120, 80), "_": (196, 182, 140), ",": (140, 112, 78),
            "=": (110, 84, 60), ".": (92, 112, 64)}
OBJ_COL = {"oak": (38, 62, 34), "fpine": (70, 80, 78), "burnt": (36, 30, 26), "barrow": (84, 74, 96),
           "stone": (220, 220, 210), "shrine": (230, 210, 120), "gorse": (128, 122, 44)}


def colours(B):
    H, G, tch = B["H"], B["G"], B["tch"]
    img = np.zeros((HT, W, 3))
    for k, c in COL.items():
        img[G == k] = c
    t = B["stamp"]
    tc = np.array([TOWN_COL.get(c, (120, 60, 48)) for c in tch[t]])
    img[t] = tc
    for k, c in OBJ_COL.items():
        img[B["O"] == k] = c
    # the slope's shade: the sun from the viewer's upper left (from -x), 45 degrees up
    gx = np.gradient(H, axis=1); gy = np.gradient(H, axis=0)
    n = np.stack([-gx, -gy, np.ones_like(H)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True)
    lit = n @ (np.array([-1.0, -0.3, 1.2]) / np.linalg.norm([-1.0, -0.3, 1.2]))
    shade = np.clip(0.55 + 0.75 * (lit - 0.75), 0.45, 1.25)
    shade[B["water"] | B["sea"]] = 1.0
    img = img * shade[..., None]
    img[B["sea"]] = (40, 66, 96)
    return np.clip(img, 0, 255)


def draw_sheet(B, out):
    H = B["H"]
    S = 3
    f1 = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 13)
    f2 = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 11)
    fb = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 16)
    col = colours(B)
    # ---- from above, contours every 5 m
    plan = col.copy()
    band = np.floor(H / 5.0)
    edge = (band != np.roll(band, 1, 0)) | (band != np.roll(band, 1, 1))
    plan[edge & ~B["sea"] & ~B["stamp"]] *= 0.72
    pim = Image.fromarray(plan.astype(np.uint8)).resize((W * S, HT * S), Image.NEAREST)
    dp = ImageDraw.Draw(pim)
    for g in ("north-east gate",):
        dist = B["walks"][g]["_dist"]
    for name, goal in B["goals"].items():                                   # the shortest walk to each, from its gate
        best = min(B["walks"], key=lambda g: B["walks"][g][name] or 9999)
        dist = B["walks"][best]["_dist"]
        x, y = goal
        if dist[y, x] < 0:
            continue
        path = [(x, y)]
        while dist[y, x] > 0:
            x, y = next((x + dx, y + dy) for dx in (-1, 0, 1) for dy in (-1, 0, 1)
                        if 0 <= x + dx < W and 0 <= y + dy < HT and dist[y + dy, x + dx] == dist[y, x] - 1)
            path.append((x, y))
        dp.line([(px * S + 1, py * S + 1) for px, py in path], fill=(250, 210, 90), width=1)
    for pts in B["roads"].values():
        smp, _ = resample(chaikin(pts, 2), 0.5)
        dp.line([(px * S + 1, py * S + 1) for px, py in smp], fill=(190, 150, 100), width=2)
    for i, (k, (x, y), name, why) in enumerate(SITES, 1):
        dp.ellipse([x * S - 6, y * S - 6, x * S + 6, y * S + 6], fill=(20, 20, 20), outline=(250, 230, 160))
        dp.text((x * S - 3 - (3 if i > 9 else 0), y * S - 7), str(i), fill=(250, 230, 160), font=f2)
    for key, R in RIVERS.items():
        p = R["pts"][len(R["pts"]) // 3]
        dp.text((p[0] * S + 8, p[1] * S - 6), R["name"], fill=(180, 220, 255), font=f2)
    for txt, (x, y) in [("THE DOWNS (barrow moor)", (20, 92)), ("EMBER'S HEATH", (178, 30)), ("the lowland meadows", (100, 168)),
                        ("old oak woods", (8, 196)), ("salt marsh", (200, 214)), ("the valley", (152, 108)),
                        ("north crags", (150, 2)), ("SALTMERE", (112, 232)), ("Ember scarp", (184, 64)),
                        ("Downs' scarp", (14, 124)), ("tarn", (24, 38))]:
        dp.text((x * S, y * S), txt, fill=(245, 240, 225), font=f1, stroke_width=2, stroke_fill=(20, 20, 20))

    # ---- from the camera: the game's tilt (a tile 2:1.33 on screen), heights at true scale (2 px a metre here)
    sw, sh, sm = 2.0, 4.0 / 3.0, 2.0
    ox, oy = HT * sw + 10, 120
    cw, chh = int((W + HT) * sw + 20), int((W + HT) * sh + oy + 30)
    cim = Image.new("RGB", (cw, chh), (24, 24, 26))
    dc = ImageDraw.Draw(cim)
    Hp = np.pad(H, ((0, 1), (0, 1)), mode="edge")
    C = (Hp[:-1, :-1] + Hp[1:, :-1] + Hp[:-1, 1:] + Hp[1:, 1:]) / 4.0      # corner heights (corner at +x,+y of a tile)
    Cp = np.pad(C, ((1, 0), (1, 0)), mode="edge")
    def scr(x, y, h):
        return (ox + (x - y) * sw, oy + (x + y) * sh - h * sm)
    for v in range(W + HT - 1):
        for x in range(max(0, v - HT + 1), min(W, v + 1)):
            y = v - x
            c = tuple(int(q) for q in col[y, x])
            h00, h10, h01, h11 = Cp[y, x], Cp[y, x + 1], Cp[y + 1, x], Cp[y + 1, x + 1]
            top = [scr(x, y, h00), scr(x + 1, y, h10), scr(x + 1, y + 1, h11), scr(x, y + 1, h01)]
            dc.polygon(top, fill=c)
            low = min(h11, h10, h01)
            if B["H"][y, x] - min(H[min(y + 1, HT - 1), x], H[y, min(x + 1, W - 1)]) > 1.0:
                dark = tuple(int(q * 0.6) for q in c)
                dc.polygon([scr(x + 1, y, h10), scr(x + 1, y + 1, h11), scr(x + 1, y + 1, low - 3), scr(x + 1, y, low - 3)], fill=dark)
                dc.polygon([scr(x, y + 1, h01), scr(x + 1, y + 1, h11), scr(x + 1, y + 1, low - 3), scr(x, y + 1, low - 3)], fill=dark)
    for i, (k, (x, y), name, why) in enumerate(SITES, 1):
        px, py = scr(x + 0.5, y + 0.5, H[y, x])
        dc.ellipse([px - 6, py - 6, px + 6, py + 6], fill=(20, 20, 20), outline=(250, 230, 160))
        dc.text((px - 3 - (3 if i > 9 else 0), py - 7), str(i), fill=(250, 230, 160), font=f2)
    for txt, (x, y) in [("the Downs", (60, 80)), ("Ember's heath", (200, 40)), ("SALTMERE", (128, 232)),
                        ("the valley", (150, 120)), ("marsh", (200, 222)), ("oak woods", (40, 200))]:
        px, py = scr(x, y, H[y, x])
        dc.text((px, py), txt, fill=(245, 240, 225), font=f1, stroke_width=2, stroke_fill=(20, 20, 20))
    dc.text((10, 10), "From the game's camera (north is up-right, the sea down-left; heights at true scale)", fill=(235, 230, 215), font=fb)

    # ---- the sheet
    lw = 560
    sheet = Image.new("RGB", (W * S + cw + lw + 20, max(HT * S, chh, 1140) + 40), (24, 24, 26))
    sheet.paste(pim, (0, 40))
    sheet.paste(cim, (W * S + 10, 40))
    d = ImageDraw.Draw(sheet)
    d.text((8, 10), "Saltmere's base, land first (a sketch; north up; contours every 5 m; yellow: each walk from its gate)",
           fill=(235, 230, 215), font=fb)
    lx, ly = W * S + cw + 20, 48
    d.text((lx, ly), "SITES (placed by hand: why there)", fill=(250, 230, 160), font=fb); ly += 26
    for i, (k, (x, y), name, why) in enumerate(SITES, 1):
        d.text((lx, ly), "%d  %s (%d, %d)" % (i, name, x, y), fill=(240, 235, 220), font=f1); ly += 16
        words, line = why.split(), ""
        for wd in words:
            if len(line) + len(wd) > 70:
                d.text((lx + 18, ly), line, fill=(170, 165, 150), font=f2); ly += 14; line = ""
            line += wd + " "
        d.text((lx + 18, ly), line, fill=(170, 165, 150), font=f2); ly += 18
    ly += 6
    d.text((lx, ly), "WALKS (8 directions, 0.18 s a tile)", fill=(250, 230, 160), font=fb); ly += 24
    for name in B["goals"]:
        best = min(B["walks"], key=lambda g: B["walks"][g][name] or 9999)
        n = B["walks"][best][name]
        d.text((lx, ly), "%s: %s tiles (%s s) from the %s" % (name, n, "%.0f" % (n * 0.18) if n else "-", best),
               fill=(240, 235, 220), font=f1); ly += 17
    ly += 8
    ck = B["checks"]
    d.text((lx, ly), "CHECKS", fill=(250, 230, 160), font=fb); ly += 24
    for line in ["rises toward +x/+y over %.1f m a tile: %d" % (CAP, ck["fold"]),
                 "land beside the sea above 0 m: %d" % ck["beside_sea"],
                 "every river falls from source to mouth: %s" % ("yes" if all(ck["rivers_fall"].values()) else ck["rivers_fall"]),
                 "heights: %.0f-%.0f m" % (H.min(), H.max())]:
        d.text((lx, ly), line, fill=(240, 235, 220), font=f1); ly += 17
    ly += 8
    d.text((lx, ly), "GROUNDS", fill=(250, 230, 160), font=fb); ly += 24
    for k, nm in [(".", "grass (meadow)"), ("-", "frost grass (barrow moor)"), ("%", "heath"), ("$", "scree, stones"),
                  ("&", "mud"), ("_", "sand, gravel"), (",", "dirt: banks, roads"), ("~", "water"), ("^", "crags: faces")]:
        d.rectangle([lx, ly + 2, lx + 12, ly + 12], fill=COL[k])
        d.text((lx + 18, ly), nm, fill=(240, 235, 220), font=f1); ly += 16
    for k, nm in [("oak", "oak"), ("fpine", "frost-killed pine"), ("burnt", "burnt copse"), ("barrow", "barrow"),
                  ("stone", "standing stone"), ("shrine", "seal shrine"), ("gorse", "gorse (bush)")]:
        d.rectangle([lx, ly + 2, lx + 12, ly + 12], fill=OBJ_COL[k])
        d.text((lx + 18, ly), nm, fill=(240, 235, 220), font=f1); ly += 16
    sheet.save(out)


if __name__ == "__main__":
    B = build()
    for g, w in B["walks"].items():
        print("%-16s %s" % (g, {k: v for k, v in w.items() if k != "_dist"}))
    print("checks:", B["checks"])
    if len(sys.argv) > 1:
        draw_sheet(B, sys.argv[1])
        print("wrote", sys.argv[1])
