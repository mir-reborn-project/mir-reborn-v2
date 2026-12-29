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


# --------------------------------------------------------------------------------------------------------- the steps
# T172 (owner, Gate 17: "Fewer, taller steps: Flatter ground between, then one big rise"). The land is flat benches, and a
# rise is a step at the rock kit's heights or it is nothing: LOW 2.66 m, TIER 5.32 m, or two tiers with a ledge between
# (10.64 m). Each is a foot line by hand, west to east: (the x it starts at, the first low row from there on). From the
# camera only a south or an east face can be seen and elevation.gd's CAP forbids any other, so a line only ever steps north
# as it goes east: each jog is an east face, every corner the kit's. A run is 4 tiles or more, never the last one's length.
# "level" is the bench on top, over the lowland's. A bench whose west or north side is open comes down there as a slope.
LOW, TIER = 2.66, 5.32
SLOPE = 0.5                                  # the slopes that face away from the camera, metres a tile (under CAP)
STEPS = [
    dict(id="heath", name="the heath step", level=LOW, foot=[(0, 110), (158, 106), (176, 101), (200, 97), (224, 92), (242, 87)],
         why="across the valley from the gorge's foot to the east edge: the Salt and the Millburn both run off it"),
    dict(id="downs_low", name="the Downs' scarp, lower tier; the gorge's west side; the shelf at its head", level=TIER,
         foot=[(0, 149), (19, 144), (43, 138), (60, 131), (73, 123), (89, 118), (111, 114), (126, 101), (131, 90), (135, 73), (140, 37)],
         why="the Downs' south edge, then up the west side of the gorge and round its head"),
    dict(id="downs", name="the Downs' scarp, upper tier; the gorge's; the pass", level=2 * TIER,
         foot=[(0, 136), (21, 131), (47, 126), (69, 115), (79, 107), (101, 93), (122, 84), (127, 64), (131, 47), (136, 26)],
         why="set back on a ledge from 5 to 30 tiles deep, never its line again; round the gorge's head it is the wall under the pass"),
    dict(id="crags_low", name="the north crags, lower tier", level=3 * TIER, foot=[(0, 39), (15, 34), (38, 30), (70, 24), (103, 13), (127, -1)],
         why="over the Downs, ending at the pass; the Hollow Deep's hill stands out in front of it"),
    dict(id="crags", name="the north crags, upper tier", level=4 * TIER, foot=[(0, 33), (9, 28), (31, 23), (63, 18), (97, 8), (122, -1)], why=""),
    dict(id="ember_low", name="the Ember scarp, lower tier", level=LOW + TIER, east=True,
         foot=[(0, 77), (191, 71), (203, 62), (216, 43), (240, 37), (251, 32)],
         why="behind the Warrens' hill, the mill's west wall, and the Millburn's fall into the mill pond"),
    dict(id="ember", name="the Ember scarp, upper tier", level=LOW + 2 * TIER, east=True,
         foot=[(0, 70), (183, 60), (199, 50), (210, 38), (235, 32), (246, 27)], why=""),
    dict(id="burnt_low", name="the north crags over the heath, lower tier", level=LOW + 3 * TIER, east=True, foot=[(0, 17), (196, 12), (219, 8)], why=""),
    dict(id="burnt", name="the north crags over the heath, upper tier", level=LOW + 4 * TIER, east=True, foot=[(0, 11), (191, 7), (213, 3)], why=""),
    dict(id="watch", name="Watch Hill", level=TIER, foot=[(0, 197), (190, 191), (208, 186), (214, 177), (222, 168), (227, -1)], west=173, north=153,
         why="the watchtower's hill over the marsh and the Salt's mouth: steep to the south and east, its back a slope"),
]
STEP = {t["id"]: t for t in STEPS}
# Where a scarp comes forward of its line (the Surveyor, draft 1: no tier may echo the next): (x0, x1), (y0, y1), the step it is
# of. Its near side is a face like the rest; its back, west ("w") or north ("n"), a slope down to the bench below.
SPURS = [
    dict(step="downs_low", x=(23, 43), y=(120, 150), back="w", why="a nose of the Downs into the old oak woods"),
    dict(step="downs_low", x=(93, 115), y=(100, 125), back="w", why="another over the lowland meadows, the Oak Brook under its back"),
    dict(step="downs_low", x=(124, 144), y=(40, 60), back="n", why="into the gorge, where the Salt swings round it"),
]
# Where a road climbs a step: a strip x0-x1, y0-y1 rising along `up` from `lo` to `hi` (over the lowland's). In a corner of
# the step (its west side an east face, its head a south one) nothing else has to move, and no side of it faces away from the
# camera. One column more than the road is wide: the shoulder's face stands there. (Onto the shelf at the gorge's head the
# valley road needs none: the step dies into Ember's slope and the road goes round its end.)
RAMPS = [
    dict(x=(158, 161), y=(106, 109), up="n", lo=0.0, hi=LOW, bank=9, why="the valley road up the heath step"),
    dict(x=(176, 179), y=(101, 104), up="n", lo=0.0, hi=LOW, bank=7, why="the mill lane up the heath step"),
    dict(x=(73, 76), y=(123, 128), up="n", lo=0.0, hi=TIER, bank=7, why="the west track up the Downs' scarp to its ledge"),
    dict(x=(69, 72), y=(115, 120), up="n", lo=TIER, hi=2 * TIER, why="and on up to the Downs"),
    dict(x=(136, 139), y=(26, 31), up="n", lo=TIER, hi=2 * TIER, why="the valley road from the shelf up to the pass and the Hollow Deep"),
    dict(x=(208, 213), y=(186, 189), up="w", lo=0.0, hi=TIER, why="the coast road down Watch Hill's east end"),
]


def foot_line(sid):
    """A step's first low row for every x."""
    f = STEP[sid]["foot"]
    out = np.empty(W)
    for i, (x0, y0) in enumerate(f):
        out[x0:(f[i + 1][0] if i + 1 < len(f) else W)] = y0
    return out


def on(line, x):
    return line[np.clip(np.asarray(x).round().astype(int), 0, W - 1)]


def bank_foot(r):
    """The row where the bench on a ramp's inner (west) side ends: its bank runs down to there."""
    return int(foot_line(next(t["id"] for t in STEPS if abs(t["level"] - r["hi"]) < 0.01))[r["x"][0] - 1])


def ramp_box(r):
    """A ramp with the bank beside it (x0, x1, y0, y1): geo_check.py's `steps` measures no face in it."""
    (x0, x1), (y0, y1) = r["x"], r["y"]
    return (x0 - int(r.get("bank", 4.6)) - 2, x1 + 7, y0 - 2, max(y1 + 3, bank_foot(r) + 1)) if r["up"] == "n" else (x0 - 2, x1 + 7, y0 - 6, y1 + 3)


def ds(x):                                   # the Downs' south scarp
    return on(foot_line("downs_low"), x)


def es(x):                                   # the Ember scarp's foot: the heath's edge
    return on(foot_line("ember_low"), x)


def east_foot(y):                            # the foot of the slope up to Ember's heath, east of the gorge's road; nearer the
    y = np.asarray(y, dtype=float)           # river at the gorge's head, where the shelf's step dies into it and the road goes round
    return 157.0 + 1.5 * np.sin(y / 9.0) - 7.0 * ss(54, 42, y)


def rim(x):                                  # the north crags' foot
    return np.where(np.asarray(x) < 150, on(foot_line("crags_low"), x), on(foot_line("burnt_low"), x))


def benches():
    """The steps' levels (metres over the lowland) for every tile, the roads' ramps in them."""
    S = np.zeros((HT, W))
    rise = LOW + SLOPE * (X - east_foot(Y))                                   # Ember's side of the valley, rising east
    def nose(lv, top, under, south):         # where a bench comes down along its face, the face's end is a slope too: a
        soft_ = lv < top - 0.05              # cliff starts out of a hillside at its full height, never as a row of low blocks
        return np.where(soft_, np.minimum(lv, under + np.maximum(0.0, 0.9 * south)), lv)
    wander = 2.2 * vnoise(15, 12)
    for t in STEPS:
        top, line = t["level"], foot_line(t["id"])[None, :]
        lv = np.where(Y < line, top, 0.0)
        if t.get("east"):
            lv = np.minimum(lv, np.maximum(rise, 0.0))
            lv = nose(lv, top, top - (LOW if t["id"] == "heath" else TIER), line - Y)
        if "west" in t:                      # (a hill of its own: its back round, not square)
            u, v = X - t["west"] - wander, Y - t["north"] - 0.35 * (X - 200) - wander
            lv = np.minimum(lv, np.maximum(0.0, SLOPE * np.minimum(np.minimum(u, v), (u + v - 11) / 1.42)))
            lv = nose(lv, top, 0.0, line - Y)
        S = np.maximum(S, lv)
    for p in SPURS:
        (x0, x1), (y0, y1), t = p["x"], p["y"], STEP[p["step"]]
        top, under = t["level"], t["level"] - TIER
        up = (X - x0 - wander) if p["back"] == "w" else (Y - y0 - wander)
        lv = np.minimum(top, under + SLOPE * up)
        lv = nose(lv, top, under, y1 - Y) if p["back"] == "w" else np.where(lv < top - 0.05, np.minimum(lv, under + 1.1 * np.maximum(0, x1 - X)), lv)
        S = np.where((X >= x0) & (X < x1) & (Y >= y0) & (Y < y1), np.maximum(S, lv), S)
    for r in RAMPS:
        (x0, x1), (y0, y1) = r["x"], r["y"]
        n = (y1 - y0 if r["up"] == "n" else x1 - x0) + 2.0
        k = (y1 + 1 - Y) / n if r["up"] == "n" else (x1 + 1 - X) / n          # 0 at the foot, 1 on the bench
        h = r["lo"] + (r["hi"] - r["lo"]) * k
        # (the Surveyor, draft 1: "a gateway between two free-standing walls") the bench on the ramp's inner side comes down
        # to the road as a bank, so one side is a hillside and the other the step's face
        if r["up"] == "n":
            west = bank_foot(r)
            m = (Y >= y0 - 4) & (Y < west) & (X < x0) & (X > x0 - 12)
            wide = r.get("bank", 4.6)        # how many tiles the bank is wide; its foot rounds off, and the step's face
            lo_, hi_, q_ = r["lo"], r["hi"], np.clip((x0 - X) / wide, 0, 1)      # comes down into it over the outer half
            b = hi_ - (hi_ - np.clip(h, lo_, hi_)) * (1 - q_)
            front = lo_ + np.maximum(0.8 * (west - Y), (hi_ - lo_) * np.clip(2 * q_ - 1, 0, 1))
            S = np.where(m & (q_ < 1), np.minimum(S, np.minimum(b, front)), S)
        else:
            m = (X >= x0) & (X <= x1) & (Y < y0) & (Y > y0 - 9)
            S = np.where(m, np.minimum(S, h + 1.15 * (y0 - Y)), S)
        low = S.copy()
        S = np.where((Y >= y0) & (Y <= y1) & (X >= x0) & (X <= x1), np.maximum(S, h), S)
        # the shoulder (its last column, or row): the foot's own ground from where the road stands under 1.6 m over it, so the
        # face ends on the flat and no block hangs over the ramp
        m = (X == x1 if r["up"] == "n" else Y == y1) & (Y >= y0) & (Y <= y1) & (X >= x0) & (X <= x1)
        S = np.where(m & (h - low <= 1.6), low, S)
    return S


# ---------------------------------------------------------------------------------------------------------- the water
# Each river: its points from the source down; its water's radius at the source and at the end; its flood plain's half-width;
# how steep its sides are past it (a side rising toward +x or +y is held to CAP whatever this says). Its bed lies `cut`
# metres under the benches ((a point near it, metres) from the source down) and never rises downstream. It crosses a step
# only flowing south over a south face, so the camera sees it fall and the drop is the step's own height (build()'s "falls" lists them).
# "pool": the radius of the pool it rises in. "wide": local widths, (x, y, the water's radius, half the length it holds).
MILL_R = 231                                 # the Millburn's line past the mill (T115's HX; the mill sits west of it)
MILL_HY = 45                                 # T115's HY: the weir, two rows under the fall's foot; the mill's box from HY + 2
RIVERS = {
    "salt": dict(name="the Salt", pts=[(142, 11), (142, 18), (142, 26), (143, 32), (145, 38), (149, 45), (146, 53), (151, 61), (148, 70),
                                       (151.5, 78), (149, 87), (145, 96), (146, 106), (147, 115), (152, 126), (160, 138), (166, 149), (167, 154), (167, 159),
                                       (167, 164), (168, 172), (172, 182), (174, 192), (173, 203), (177, 215), (178, 222), (178, 228),
                                       (178, 234), (177, 243), (177, 256)],
                 w=(1.2, 2.1), floor=(1.5, 2.5, 3.0), wall=0.55, pool=2.6,
                 cut=[((142, 11), 0.5), ((146, 109), 0.55), ((154, 128), 1.75), ((167, 159), 1.0), ((174, 192), 0.5), ((177, 243), 0.6)],
                 wide=[(167, 159, 2.2, 3), (178, 228, 4.3, 4)]),
    "millburn": dict(name="the Millburn", pts=[(245, 11.5), (241, 20), (237, 25), (232, 30), (231, 36), (231, 46), (231, 62), (229, 72), (223, 81),
                                                (215, 88), (210, 94), (210, 101), (205, 108), (195, 113), (183, 117), (173, 122), (167, 126.5),
                                                (160, 126.5), (157, 128.5), (155.5, 132)],
                     w=(1.1, 1.4), floor=(1.5, 2.5, 1.5), wall=0.55, into="salt", pool=2.4,
                     cut=[((245, 11.5), 0.5), ((231, 38), 0.12), ((231, 60), 0.15), ((210, 98), 0.55), ((183, 117), 0.8), ((167, 126), 1.4), ((156, 131), 1.6)],
                     wide=[(161, 126, 2.0, 3)]),
    "westburn": dict(name="the West Burn", pts=[(35, 52), (39, 58), (46, 64), (54, 74), (59, 88), (62, 102), (63, 114), (64, 122), (64, 136), (64, 146),
                                                 (62, 158), (60, 170), (56, 186), (52, 202), (48, 214), (45, 226), (49, 237), (47, 252)],
                     w=(0.8, 1.2), floor=(2.0, 3.0, 4.0), wall=0.55, into="sea", cut=[((35, 52), 0.5), ((47, 252), 0.6)]),
    "oakbrook": dict(name="the Oak Brook", pts=[(100, 86), (97, 92), (93, 98), (92, 103), (92, 108), (92, 122), (88, 130), (83, 137), (82, 143), (82, 149),
                                                (76, 160), (67, 172), (59, 182)],
                     w=(0.8, 1.0), floor=(1.5, 2.0, 2.5), wall=0.55, into="westburn", pool=2.0,
                     cut=[((100, 86), 0.5), ((82, 143), 0.6), ((59, 182), 0.55)], wide=[(82, 143, 1.2, 3)]),
}
# The four crossings v0.1's bridges stand at (bridges.md; T178, T179): the middle, which way the road runs, rim to rim, the
# rims' height over the water, how wide the deck is. The rims lie level and flat `BACK` tiles back, the deck and one more wide.
CROSSINGS = {
    "clapper": dict(at=(82, 143), axis="x", river="oakbrook", rim=5, drop=0.6, deck=2),
    "logs": dict(at=(161, 126), axis="y", river="millburn", rim=6, drop=1.4, deck=2),
    "packhorse": dict(at=(167, 159), axis="x", river="salt", rim=8, drop=1.6, deck=2),
    "trestle": dict(at=(178, 228), axis="x", river="salt", rim=12, drop=1.5, deck=3),
}
BACK = 3
FLATS = [(166, 60, 188, 90, 75), (110, 4, 132, 25, 14.5), (215, 30, 234, 63, 75)]     # one level (x0, y0, x1, y1), the base's at row
#   y (T192: the mill's is the Warrens', so the Ember scarp's foot is level from one to the other), eased out over 22 tiles, right
#   across the steps behind: the Warrens' hill, the Hollow Deep's, the mill with its pond, yard and falls (each one pad)
SWELLS = [(102, 150, 1.0, 15.0),             # low rises by hand (x, y, metres, tiles across to nothing): the Lone Oak's
          (219.5, 121.5, 1.5, 14.0)]         # T190: and the lone barrow's on the south-east heath (tools/waymarks.py)
TARN = (32, 48, 6.5)                         # the moor's tarn (the West Burn's source): centre, radius
CREEKS = [[(179, 236), (185, 233), (190, 235), (197, 231), (204, 233)], [(176, 214), (183, 211), (191, 214), (199, 210)],
          [(190, 235), (194, 241)], [(183, 211), (187, 204)], [(197, 231), (203, 224), (211, 222)]]   # tidal, into the Salt
# T192 (owner: "Plunge pools need to match flow rate"; the Geographer's sizes): the pool a fall digs, row by row from its foot:
# how many tiles it reaches past the fall's own columns on one side and on the other (no edge straight for three rows: the
# Joiner), by the river's width at the lip, then by whether the water drops free; "short" where the next lip leaves four rows.
# The mill's pond takes the Millburn's lower fall: its shape is the race's and the weir's.
POOL = {(3, True): ((1, 1), (1, 2), (2, 2), (1, 3), (0, 2), (0, 1)), "short": ((1, 1), (1, 2), (2, 2), (1, 1)), (3, False): ((0, 0), (0, 1), (1, 1), (1, 1), (0, 1)),
        (1, True): ((0, 1), (1, 1), (1, 0)), (1, False): ((0, 1),), ("the Millburn", 43): ((1, 1), (1, 1), (0, 0))}


def plunge(X, Y, cx, fy, n, dz, room, name, may):
    """The water a fall `n` tiles wide digs at its foot, from row `fy` on: POOL's rows (its deep side the one with room), then the
    river, no narrower than it came over the lip. room: rows to the next lip; may: where water may lie."""
    n, both = 3 if n > 1 else 1, []
    rows, x0 = POOL.get((name, fy)) or POOL["short" if n == 3 and dz > 4 and room < 7 else (n, dz > 4)], math.floor(cx - (n - 1) / 2 + 0.5)
    for flip in ((1, -1) if (fy * 7 + int(cx)) % 2 else (-1, 1)):
        wet = np.zeros(X.shape, bool)
        for j, row in enumerate((rows + ((0, 0),) * 3)[:max(1, room)]):
            l, r = row[::flip]
            wet |= (Y == fy + j) & (X >= x0 - l) & (X < x0 + n + r)
        both.append(wet & may)
    return max(both, key=np.count_nonzero)


CREEK_END = [(204, 233), (199, 210), (194, 241), (187, 204), (211, 222)]     # T172: each ends in a pool the tide leaves
MARSH = (197, 222, 27.0, 23.0)               # the Salt's estuary flats: centre and half-axes

# --------------------------------------------------------------------------------------------------------- the sites
# Placed by hand, Mir's way: tile, what, why (the land's reason for it being there).
SITES = [
    ("mill", (MILL_R - 9, MILL_HY + 4), "the mill",
     "on the Millburn just below its fall through the Ember scarp: a weir at the fall's foot, the race down its east side"),
    ("warrens", (177, 87), "the Warrens' mouth",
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
SHRINES = [(184, 214), (208, 234), (190, 239), (212, 212)]      # T187: one stood half in the pool; a fifth had one tile left and no picture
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


def joined(water, H, keep_off):
    """T172: a stream's tiles meet along an edge: wherever two meet only at a corner, the lower of the two dry tiles between
    them (never one of keep_off) is water too."""
    water = water.copy()
    while True:
        add = []
        for (a, b, c, d) in (((0, 0), (1, 1), (0, 1), (1, 0)), ((0, 1), (1, 0), (0, 0), (1, 1))):     # (dy, dx) from (y, x)
            at = lambda q, A: A[q[0]:HT - 1 + q[0], q[1]:W - 1 + q[1]]
            hit = at(a, water) & at(b, water) & ~at(c, water) & ~at(d, water)
            for y, x in zip(*np.nonzero(hit)):
                two = [(y + q[0], x + q[1]) for q in (c, d) if not keep_off[y + q[0], x + q[1]]]
                if two:
                    add.append(min(two, key=lambda t: (H[t], t)))
        if not add:
            return water
        for t in add:
            water[t] = True


def low_beside(H, water):
    """The lowest water beside each tile (its own height where it has none): a tile added to a stream lies at its level."""
    h = np.where(water, H, np.inf)
    out = h.copy()
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        nb = shift(h, dx, dy, np.inf)
        out = np.where(np.abs(nb - H) < 1.0, np.minimum(out, nb), out)
    return np.where(np.isfinite(out), out, H)


def R_NAME(key):
    return RIVERS[key]["name"]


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

    # ---- 1. the relief (T172): flat benches, S metres over the lowland (STEPS, RAMPS), on one base B under them all, so
    # a step is its own height all along it: a tilt of 0.045 m a tile down to the coast, gentle rolls, nothing over 0.1
    S = benches()
    dtown = np.hypot(np.maximum(0, TOWN[0] - X) + np.maximum(0, X - (TOWN[0] + TN - 1)), np.maximum(0, TOWN[1] - Y))
    b = np.hypot((X - MARSH[0]) / MARSH[2], (Y - MARSH[1]) / MARSH[3])
    B0 = 0.6 + 0.045 * np.maximum(0, 172 - Y)
    b0 = lambda y: 0.6 + 0.045 * np.maximum(0, 172 - y)

    # ---- 2. the water: each bed `cut` metres under the benches, never rising downstream, falling only where it crosses a
    # step's foot line (the bench's level comes from the tile, not from the river's line: each drop is the step's height)
    info = {}
    for key in ("salt", "millburn", "westburn", "oakbrook"):
        R = RIVERS[key]
        smp, s = resample(chaikin(R["pts"]))
        arc = s * (len(s) - 1) * 0.5                                         # tiles from the source
        near_s = lambda q, smp=smp: int(np.hypot(*(smp - np.array(q, dtype=float)).T).argmin())
        cs = [near_s(q) for q, _ in R["cut"]]
        base = b0(smp[:, 1])
        for x0, y0, x1, y1, yl in FLATS:
            k = ss(22, 0, np.hypot(np.maximum(0, np.maximum(x0 - smp[:, 0], smp[:, 0] - x1)), np.maximum(0, np.maximum(y0 - smp[:, 1], smp[:, 1] - y1))))
            base = base * (1 - k) + b0(float(yl)) * k
        q = base - np.interp(np.arange(len(s)), cs, [c for _, c in R["cut"]])
        if R.get("into") in info:                                            # it meets the bigger river at its level
            big_ = info[R["into"]]
            inside = np.array([big_["d"][int(round(v)), int(round(u))] <= big_["wr"][int(round(v)), int(round(u))] for u, v in smp])
            q = np.maximum(q, big_["bed_at"](smp[int(inside.argmax()) if inside.any() else -1]))
        q = np.maximum(np.minimum.accumulate(q), 0.05 if R["into"] != "sea" else 0.0) if "into" in R else np.maximum(np.minimum.accumulate(q), 0.0)
        d, idx = nearest(smp)
        sp = s[idx]
        wide = R["w"][0] + (R["w"][1] - R["w"][0]) * s
        for wx, wy, wr_, hl in R.get("wide", []):
            k = ss(hl + 4, hl, np.abs(arc - arc[near_s((wx, wy))]))
            wide = wide * (1 - k) + wr_ * k
        wr = wide[idx]
        f0, f1, f2 = R["floor"]
        hw = np.where(sp < 0.5, f0 + (f1 - f0) * ss(0.2, 0.5, sp), f1 + (f2 - f1) * ss(0.6, 0.9, sp))
        wall = np.full((HT, W), R["wall"])
        for c in CROSSINGS.values():                                         # its sides rise from the water at a crossing
            if c["river"] == key:
                k = ss(10, 3, np.abs(arc[idx] - arc[near_s(c["at"])]))
                hw, wall = hw * (1 - k), wall + (0.8 - wall) * k
        ux, uy = (X - smp[idx, 0]) / np.maximum(d, 1e-3), (Y - smp[idx, 1]) / np.maximum(d, 1e-3)
        V = q[idx] + np.where(d <= wr, 0.0, 0.4 + 0.05 * np.minimum(d - wr, hw)) + capped(wall, ux, uy) * np.maximum(0, d - hw - wr)
        wet = (d <= wr) & ~stamp & ~sea
        if R.get("into") in info:
            wet &= ~info[R["into"]]["wet"]
        if "pool" in R:                                                      # it rises in a pool, not at a square end
            wet |= np.hypot(X - smp[0, 0], Y - smp[0, 1]) <= R["pool"] + 0.35 * n2
        info[key] = dict(smp=smp, bed=q, d=d, idx=idx, wr=wr, wet=wet, V=V,
                         bed_at=(lambda p, smp=smp, q=q: float(q[np.hypot(*(smp - p).T).argmin()])))
    # where each river leaves a bench: the fall's foot row, and the pool it digs there (T172), on the lower bench only
    falls = []
    for key in RIVERS:
        smp, f = info[key]["smp"], info[key]
        lv = [float(S[int(round(v)), int(round(u))]) if 0 <= v < HT - 0.5 else 0.0 for u, v in smp]
        for i in range(1, len(smp)):
            dz = lv[i - 1] - lv[i]
            if dz < 1.0:
                continue
            fx, fy = float(smp[i, 0]), int(round(smp[i, 1]))
            across = [x for x in range(W) if f["wet"][fy - 1, x] and abs(x - fx) < 6]
            next_ = min([q for q in range(i + 1, len(smp)) if lv[q - 1] - lv[q] >= 1.0], default=None)
            f["wet"] |= plunge(X, Y, (min(across) + max(across)) / 2, fy, len(across), dz,
                               99 if next_ is None else int(round(smp[next_, 1])) - fy, R_NAME(key), (np.abs(S - lv[i]) < 0.5) & ~stamp)
            falls.append(dict(river=R_NAME(key), step=next(t["name"] for t in STEPS if foot_line(t["id"])[int(round(fx))] == fy),
                              x=(min(across), max(across)), foot=fy, drop=round(dz, 2), kind="fall" if dz > 4 else "rapids"))
    dr = np.min([info[k]["d"] - info[k]["wr"] for k in RIVERS], axis=0)

    # the rolls fade out by the water, the sea, the marsh, the steps' feet and the town; the town's and the marsh's bowls
    sea_d = np.where(stamp, 99.0, shore(X) - Y)
    rolls = 0.5 * n1 + 0.9 * n3
    B = B0 + rolls * ss(2, 14, dr) * ss(0, 16, dtown) * ss(2, 18, sea_d) * ss(0.95, 1.4, b)
    for sx, sy, m, r in SWELLS:
        B = B + m * ss(r, 2, np.hypot(X - sx, Y - sy))
    for x0, y0, x1, y1, yl in FLATS:
        k = ss(22, 0, np.hypot(np.maximum(0, np.maximum(x0 - X, X - x1)), np.maximum(0, np.maximum(y0 - Y, Y - y1))))
        B = B * (1 - k) + float(b0(float(yl))) * k
    B = np.maximum(B, 0.4)
    B = np.minimum(B, 0.1 * dtown + np.where(stamp, 0.0, 0.05))
    B = np.minimum(B, 0.1 * np.maximum(0, sea_d) + 0.05)
    B = np.where(b < 1.15, np.minimum(B, 0.45 + 0.1 * n2 + 2.0 * np.maximum(0, b - 1)), B)
    rims = {}
    for cid, c in CROSSINGS.items():                                         # the rims: level, flat, `drop` over the water
        (cx, cy), al = c["at"], c["axis"] == "x"
        rims[cid] = info[c["river"]]["bed_at"](np.array(c["at"], dtype=float)) + c["drop"]
        u, v = (np.abs(X - cx), np.abs(Y - cy)) if al else (np.abs(Y - cy), np.abs(X - cx))
        dd = np.hypot(np.maximum(0, u - c["rim"] / 2 - BACK), np.maximum(0, v - c["deck"] / 2 - 1.5))
        k = ss(12, 0, dd)
        B = np.where(stamp, B, np.minimum(B * (1 - k) + rims[cid] * k, 0.5 * dtown + np.where(dtown > 0, 0.05, 0.0)))
    H = S + B
    water = sea.copy()
    for key in RIVERS:
        H = np.minimum(H, S + info[key]["V"])
        water |= info[key]["wet"]
        H = np.where(info[key]["wet"], np.minimum(H, S + info[key]["bed"][info[key]["idx"]]), H)
    # the tarn in its hollow, the West Burn's source
    tx, ty, tr = TARN
    dt = np.hypot(X - tx, Y - ty)
    lvl = 2 * TIER + float(info["westburn"]["bed"][0])
    H = np.where(dt <= tr + 8, np.minimum(H, np.where(dt <= tr, lvl, lvl + 0.4 + 0.2 * np.maximum(0, dt - tr))), H)
    water |= dt <= tr
    ob0 = RIVERS["oakbrook"]["pts"][0]                       # T166 (the Geographer): the Oak Brook rises at a spring pool
    dsp = np.hypot(X - ob0[0], Y - ob0[1])
    # the marsh's creeks (dead ends the tide fills, draining to the Salt) and its pools; each creek ends in one (T172)
    creek = np.zeros((HT, W), dtype=bool)
    for c in CREEKS:
        smp, _ = resample(np.array(c, dtype=float), 0.4)
        for px, py in smp:
            creek[int(round(py)), int(round(px))] = True
    for px, py in CREEK_END:
        creek |= (np.hypot(X - px, Y - py) <= 1.9 + 0.5 * n2) & (Y < shore(X) - 3)
    pools = (b < 0.85) & (n2 > 0.75) & ~creek
    for c in CROSSINGS.values():                             # (none by a crossing's rims: a bridge that leads into a pool)
        dry = (np.abs(X - c["at"][0]) <= c["rim"] / 2 + BACK + 2) & (np.abs(Y - c["at"][1]) <= 6)
        creek &= ~dry
        pools &= ~dry
    marsh_low = (b < 1.05 + 0.15 * n1) & ~stamp
    water |= (creek | pools) & ~stamp
    H = np.where((creek | pools) & ~info["salt"]["wet"], np.minimum(H, 0.2), H)
    water = joined(water, H, stamp)                          # T172: no stream met only at a corner
    H = np.where(water & ~sea, np.minimum(H, low_beside(H, water)), H)

    # ---- the sea at 0 m, the town flat, the cap; the mill's pad
    H[sea] = 0.0
    H[stamp] = 0.0
    beside = np.zeros_like(sea)
    for dx, dy in [(1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, -1), (1, -1), (-1, 1)]:
        beside |= shift(sea, dx, dy)
    H[beside & ~sea] = 0.0
    fixed = sea | beside | stamp | water
    H = fold_cap(H)
    box = (slice(MILL_HY + 1, MILL_HY + 18), slice(MILL_R - 15, MILL_R - 2))
    pad = float(np.median(H[box]))
    H[box] = pad
    padm = np.zeros_like(sea); padm[box] = True
    for (mx_, my_) in (SITE["warrens"], SITE["hollow"]):                     # each mouth: a pad (its hill's kit stands on it,
        fr = (slice(my_, my_ + 4), slice(mx_ - 6, mx_ + 7))                  # the step's wall behind it: T172)
        H[fr] = float(np.median(H[fr]))
        padm[fr] = True
    for _ in range(3):
        H = raise_up(H, fixed | padm)
        H = fold_cap(H, fixed | padm)
    H = fold_cap(H, sea | beside | stamp | padm)        # a fall's water too (lowering it never makes a bed rise downstream)

    # ---- the faces: a drop toward the camera steeper than this is a face (crags: rock pieces, not walkable)
    drop = np.maximum(H - shift(H, -1, 0, 0.0), H - shift(H, 0, -1, 0.0))
    drop[:, -1] = 0; drop[-1, :] = 0
    sdrop = np.maximum(S - shift(S, -1, 0, 0.0), S - shift(S, 0, -1, 0.0))
    face = (drop > 1.25) & (sdrop > 1.6) & ~stamp                            # (a step's, never a river's own bank)
    crag = face & ~water & ~beside
    crag |= ((X < 2) | (X > W - 3)) & ~sea & ~stamp
    near_crag = np.zeros_like(crag)
    for dx, dy in [(1, 0), (0, 1), (1, 1)]:
        near_crag |= shift(crag, dx, dy)
    for dx, dy in [(2, 0), (0, 2), (2, 1), (1, 2)]:                          # (ragged: a ledge keeps its grass)
        near_crag |= shift(crag, dx, dy) & (n2 > -0.1)

    # ---- 3. the countries by the land
    salt = info["salt"]
    west_of_salt = X < salt["smp"][salt["idx"], 0]
    G = np.full((HT, W), ".", dtype=object)
    floor_ = info["salt"]["d"] < 9 + 5 * n4 + 2 * n2                         # the valley's floor: meadow, wandering
    top_w = Y < foot_line("downs")[None, :]
    ledge_w = (Y < foot_line("downs_low")[None, :] - 3) & ~top_w
    G[west_of_salt & (top_w | (ledge_w & (n2 > 0.15))) & ~(floor_ & ~top_w)] = "-"   # the barrow moor: the Downs' top, scraps on its ledge
    east = 7 + 0.105 * (245 - Y) + 2.2 * n1 + 2.4 * n3 + 1.3 * n4 + 0.05 * np.maximum(0, X - 150)
    east = np.minimum(east, 0.5 + 0.25 * n2 + 0.5 * MARSH[3] * np.maximum(0, b - 1 - 0.15 * n1))      # (green round the marsh
    east = np.minimum(east, 0.4 + 0.45 * np.maximum(0, sea_d))                                         # and along the coast)
    on_heath = (Y < foot_line("ember_low")[None, :]) & (X > east_foot(Y) + 4 + 3 * n2)
    G[~west_of_salt & ((east > 13.5 + 3 * n2 + 2 * n4) & ~floor_ | on_heath)] = "%"  # Ember's heath: the east side, dry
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
    sm_ = np.hypot(X - RIVERS["millburn"]["pts"][0][0], Y - RIVERS["millburn"]["pts"][0][1])      # T172: the other springs' pools
    ss_ = np.hypot(X - RIVERS["salt"]["pts"][0][0], Y - RIVERS["salt"]["pts"][0][1])
    G[bank & lower] = "&"                                                    # the tidal reach's mud
    G[bank & ~lower & (n2 > 0.35)] = "$"                                     # gravel on the bends
    G[bank & ~lower & (n2 <= 0.35) & (n2 > -0.4)] = ","                      # bare earth banks
    G[bank & ~lower & (n2 <= -0.4)] = "$"                                    # stones
    G[(dt > tr) & (dt <= tr + 1.6)] = "$"                                    # the tarn's stony shore
    G[(np.minimum(dsp, np.minimum(sm_, ss_)) <= 4.0) & ~water & ~crag] = "&"             # the springs' mud
    # the coves' and the marsh's low ground, for the wrecks' beaches (gen_world.py BEACH_H): the lowland is all low now (T172)
    cove = 0.5 + 0.5 * MARSH[3] * np.maximum(0, b - 1 - 0.15 * n1)
    for cx, cy, r in ((54, 246, 9), (227, 246, 7)):
        d = np.hypot(X - cx, Y - cy)
        cove = np.minimum(cove, 0.4 + 0.15 * np.maximum(0, d - 3) + 0.9 * np.maximum(0, d - r))
    for cx, cy, r in ((54, 246, 11), (227, 246, 9), (177, 247, 6)):          # the coves' beaches
        G[(np.hypot(X - cx, Y - cy) < r) & (H < 1.6) & ((cove < 1.6) | (cx == 177)) & ~water] = "_"
    G[beside & ~sea & (G == ".")] = "$"                                      # the cliffs' feet (T163: rock faces)
    G[marsh_low & beside] = "_"                                              # the marsh's bar
    G[water] = "~"
    G[crag] = "^"
    G[stamp] = "T"                                                           # the town's rows (drawn from tch)

    # ---- objects: woods, pines, copses, barrows (a deterministic scatter, thinned like gen_world.py)
    rng = np.random.default_rng(2026)
    rnd = rng.random((HT, W))
    O = np.full((HT, W), "", dtype=object)
    lo3, hi3 = H.copy(), H.copy()                                            # T172: (nothing where its flat pad would straddle a step)
    for dx in (-2, -1, 0, 1, 2):
        for dy in (-2, -1, 0, 1, 2):
            m_ = shift(np.ones_like(sea), dx, dy)
            lo3, hi3 = np.where(m_, np.minimum(lo3, shift(H, dx, dy, 0.0)), lo3), np.where(m_, np.maximum(hi3, shift(H, dx, dy, 0.0)), hi3)
    clear_ = hi3 - lo3 < 1.0
    for c in CROSSINGS.values():                                             # (and no crown over a bridge)
        clear_ &= np.hypot(X - c["at"][0] - 2, Y - c["at"][1] - 2) > 8
    mill_d = info["millburn"]["d"]
    open_ = clear_ & ~water & ~crag & ~stamp & ~bank & (G != "_") & (G != "&") & (G != "$")
    woods = open_ & (X < 92) & (Y > ds(X) + 3) & (n1 + 0.6 * n2 > 0.1) & (rnd < 0.3)
    woods |= open_ & (mill_d < 7) & (Y > es(X) + 3) & (rnd < 0.22)
    woods |= open_ & (G == ".") & (rnd < 0.006)
    O[woods] = "oak"
    O[open_ & (G == "-") & (n1 + n3 > -0.2) & (Y < 75) & (X < 75) & (rnd < 0.16)] = "fpine"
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

    # ---- roads (the hand-written list): the valley road east of the Salt, its branches; T172: each climbs a step by a
    # ramp (RAMPS) and crosses a river square on, where its bridge will stand (CROSSINGS)
    ROADS = {
        "the valley road (the trade road)": [(150, 176), (153, 168), (157, 161), (162, 159), (172, 159), (174, 152), (171, 143), (165, 135), (161, 131),
                                             (161, 121), (159, 114), (159, 104), (156, 97), (154, 88), (155, 74), (155, 61), (154, 50), (157, 42),
                                             (157, 35), (153, 31), (148, 31), (142, 32), (137, 34), (137, 28), (137, 22), (134, 14), (131, 7), (131, 2)],
        "the mill lane": [(162, 121), (170, 115), (177, 108), (177, 98), (186, 92), (197, 86), (206, 78), (213, 70), (220, MILL_HY + 18)],
        "the Warrens' track": [(156, 97), (166, 92), SITE["warrens"]],
        "the Hollow track": [(137, 24), (130, 26), (122, 26), SITE["hollow"]],
        "the west track": [(111, 176), (108, 165), (102, 156), (91, 145), (86, 143), (78, 143), (75, 137), (74, 131), (74, 121), (70, 121), (70, 112),
                           (73, 102), (76, 86), SITE["cairn"], (70, 46), SITE["stones"], (44, 46)],
        "the coast road east": [(168, 228), (187, 228), (191, 216), (186, 205), (181, 195), (186, 186), (193, 182), (204, 185), (207, 187),
                                (214, 187), (219, 194), (223, 208), (226, 232)],
        # T172: an unbroken river needs a way over it (before, he slipped through where two of its tiles met at a corner)
        "the wreckers' path": [(78, 143), (71, 150), (62, 155), (51, 159), (43, 171), (37, 188), (34, 206), (34, 221), (40, 231), (48, 234),
                               (54, 235), (58, 238)],
        "the heath path": [(212, 71), (220, 74), (228, 74), (237, 74), (245, 79)],
        "the herders' ford": [(154, 88), (149, 88), (143, 86), (142, 80), (143, 74)],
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
                rivers_fall=rivers_ok, mill_pad=pad, fold_at=bad[:12]), n2=n2, S=S, rims=rims, face=face, cove=cove, falls=falls)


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
    print("falls (the water's columns at the lip; its foot's first row; the drop, metres):")
    for f in B["falls"]:
        print("  %-14s %-6s x %d-%d, foot y %d, %.2f m, %s" % (f["river"], f["kind"], *f["x"], f["foot"], f["drop"], f["step"]))
    if len(sys.argv) > 1:
        draw_sheet(B, sys.argv[1])
        print("wrote", sys.argv[1])
