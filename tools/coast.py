#!/usr/bin/env python3
"""T163b: Saltmere's sea cliffs (T163's four chains), finished. gen_world.py calls it.

  CHAINS   the shore faces of the rock kit, by hand, screen-left to right, each with what it is for
  lay()    which tiles are the land over a face, the sea in front of it, a cove's beach before it
  rise()   the land made to stand over them: a cliff is a real drop (T174's way: World.ROCK_FEET), the headland rising to its
           top from inland and from the beach beside it at CLIMB metres a tile, so a free end comes down with the land
  bank()   the sand heaped against a wreck's landward side

A chain's left end can only be a low one: land may not climb toward +x or +y faster than elevation.gd's CAP_M, so beside a
beach it starts at 2.66 m and a tall face stands forward of it as a buttress, the turf behind climbing on from one to the other.
"""
import math, random

import numpy as np

import render_rocks as RR
import scarps as SC

TS, S = "tall_shore_", "shore_"
PIECES = lambda s, *ids: [(s + i.lstrip("!<")) if i[0] not in "!<" else i[0] + (s if i[0] == "!" else S) + i[1:] for i in ids]
# "<id": the low set in a tall chain; "!id": drawn by past.py (the cliffs run on past the map's edge), here only for its tiles
CHAINS = [
    dict(at=(-3, 245), zawn=True, top=9.0, ids=PIECES(TS, "!run_x4", "!run_x4", "run_x4:0", "run_x2:1", "corner_out", "run_y2:0", "corner_in", "run_x4:1",
                                            "run_x2:2", "corner_out", "run_y2:1", "end_r"),
         why="the west headland: tall cliffs on from the map's west edge, stepping back six rows round a cliff-bound inlet and "
             "turning in at its zawn"),
    dict(at=(29, 243), zawn=False, ids=PIECES(S, "end_l", "run_x4:0", "run_x4:1", "corner_out", "run_y4:0", "run_y2:1", "end_r"),
         why="past the zawn the coast is low, 2.66 m: its free end in fallen stone, its wall turned into the West Burn's cove (the west side)"),
    dict(at=(68, 242), zawn=False, butt=True, dry=2, ids=PIECES(S, "end_l", "corner_out") + ["corner_in", "run_x2:1"],
         why="the fisher's cliffs start low, out of the West Burn cove's beach (its east side): a spit, turned in to the chapel's cove"),
    dict(at=(74, 240), zawn=False, dry=0, ids=["tall_end_l", "tall_cave", "tall_corner_out", "tall_run_y2:0", "tall_end_r"],
         why="T205 (owner, 2026-12-28: \"push the cliff back and have an open space left of the chapel leading to a cliff cave\"): the "
             "cove's back, tall, the cave at its head, then turned in along the graves; it was a buttress in the sea at y 244"),
    dict(at=(237, 243), zawn=False, butt=True, ids=PIECES(S, "end_l", "run_x4:0", "run_x2:0"),
         why="the east cliffs start low, out of Last light's cove (its east side)"),
    dict(at=(245, 245), zawn=False, top=9.0, ids=PIECES(TS, "end_l", "run_x2:0", "corner_out", "corner_in", "!run_x4"),
         why="the tall point under the tor, then back four rows round a bay and on past the map's east edge"),
]
WEST, EAST = (4.5, 245.5), (252.5, 241.5)      # the joins past.py runs on from
# T205: the cove's sand, between the spit, the cave and the chapel: x -> its last dry row
COVE = {71: 242, 72: 243, 73: 243, 74: 244, 75: 244, 76: 244, 77: 245, 78: 245, 79: 246, 80: 246, 81: 246, 82: 247, 83: 247, 84: 247, 85: 246}
ONE = [((7, 247), "shore_boulder_a", "a stack off the west headland's point, in the swash"),
       ((17, 244), "shore_boulder_b", "and a second, in the inlet behind it"),
       ((78, 247), "shore_boulder_a", "left standing off the cove when the cliff went back"),
       ((243, 248), "shore_boulder_a", "fallen from the east point"),
       ((252, 245), "shore_boulder_b", "a stack in the bay behind it"),
       # the tors: each a crag on a low knoll among its fallen stones, over a cliff (never a tor alone on open grass)
       ((5, 236), "crag_d", "a tor on the west headland's top"), ((9, 240), "outcrop_c", "its stones, toward the inlet"),
       ((2, 240), "outcrop_a", "and toward the point"), ((13, 233), "talus_a:0", "and the rubble under it"),
       ((250, 233), "crag_c", "a tor on the east cliffs' top, over the bay"),
       ((248, 235), "outcrop_d", "its stones, on the same knoll"), ((252, 236), "talus_a:1", "and the rubble under it"),
       # what has come down at the free ends
       ((21, 229), "outcrop_b:0", "at the headland's inner end, by the zawn"), ((26, 246), "shore_boulder_a", "off the low cliffs' west end"),
       # bedrock through the thin turf of the tops (walkable), where they lie level
       ((16, 236), "shelf_x4:0", "over the inlet")]
KNOLLS = {"crag_d": 1.0, "crag_c": 1.1}        # metres a tor's knoll stands over the land round it
CLIMB, TOP, BACK = 0.5, 4.5, 0.42              # metres a tile; tiles level behind a lip; metres a tile down inland from there
FALL = 0.8                                     # and the most it may fall toward the camera where there is no face to hide it
NEAR = 3.4                                     # tiles before a face that are its foot (the sea, or a cove's beach)
PATH = [(89, 229), (82, 230), (74, 231), (68, 233), (64, 235.5), (60, 238)]     # the way down to the West Burn's cove: out of the
#                                                town's west gate, round the back of the fisher's cliffs, down its east side
PATH_R = 1.35
PATH_EAST = [(225, 230), (225, 234), (223, 237)]        # and the last of the way from the coast road onto Last light's sand
KEPT = {(25, 234), (24, 234), (25, 235), (25, 239)}      # the zawn's inner end, mud at its corners: not a dock's square one


def tidy(ids):
    return [i.lstrip("!<") for i in ids]


class Coast:
    """The chains laid: faces [(pid with its variant, frame, footprint's top-left)], and for every tile d (tiles to the nearest
    face), hi (behind it), lip (its height there), x_face (whether it looks out to sea), past (off a free end)."""

    def __init__(self, W, PH):
        self.W, self.PH = W, PH
        self.faces, self.edge, self.chains, self.boxes = [], [], [], []
        sh = (PH, W)
        self.d, self.hi, self.lip = np.full(sh, 99.0), np.zeros(sh, bool), np.zeros(sh)
        self.x_face, self.past, self.zawn, self.end, self.dry = (np.zeros(sh, bool) for _ in range(5))
        self.env = np.full(sh, -99.0)                       # how high the land may stand for every piece near it
        Y, X = np.mgrid[0:PH, 0:W]
        for c in CHAINS:
            ids = tidy(c["ids"])
            chain = RR.chain(c["at"], [i.split(":")[0] for i in ids])
            line = []
            for raw, pid, (base, f) in zip(c["ids"], ids, chain):
                pts = [(f[0] + u, f[1] + v) for u, v in SC.shape(RR.base_of(base))]
                line.append((pid, f, pts))
                ox, oy = SC.FOOT(base)[3:5]
                (self.edge if raw[0] == "!" else self.faces).append((pid, f, (f[0] + ox, f[1] + oy)))
            self.chains.append(line)
            for k, (pid, f, pts) in enumerate(line):
                one = SC.Side([[(pid, f, pts)]], W, PH, 26)
                base = RR.base_of(pid.split(":")[0])
                lip = np.vectorize(lambda u: self.lip_of(pid, u))(one.along)
                free = ((k == 0) & (one.along <= 0)) | ((k == len(line) - 1) & (one.along >= 1))
                # a low chain that dies behind a buttress has no free right end: the buttress goes on
                if c.get("butt") and k == len(line) - 1:
                    one.d[(one.along >= 1)] = 99.0
                up = one.hi & (one.d < 26)
                e = lip - np.where(free, 0.7 * one.d, BACK * np.maximum(0, one.d - c.get("top", TOP)))
                self.env = np.where(up | (free & (one.d < 12) & (Y < pts[0][1] + 0.5)), np.maximum(self.env, e), self.env)
                nearer = one.d < self.d - 1e-6
                horiz = np.zeros(sh, bool)                  # which arm of a corner a tile stands before
                for (ax, ay), (bx, by) in zip(pts, pts[1:]):
                    if ay == by:
                        horiz |= (X >= min(ax, bx) - 0.1) & (X <= max(ax, bx) + 0.1) & (Y > ay)
                self.d[nearer], self.hi[nearer], self.lip[nearer] = one.d[nearer], one.hi[nearer], lip[nearer]
                self.x_face[nearer], self.past[nearer], self.zawn[nearer] = horiz[nearer], free[nearer], c["zawn"]
                self.end[nearer] = base in ("end_l", "end_r")
                self.dry[nearer] = k >= c.get("dry", 99)        # (sand before it, not the sea)
        for (fx, fy), pid, _why in ONE:
            w, d, _m, ox, oy = SC.FOOT(pid.split(":")[0])[:5]
            self.boxes.append((pid, (fx + ox, fy + oy, fx + ox + w - 1, fy + oy + d - 1)))

    @staticmethod
    def lip_of(pid, u):
        p = pid.split(":")[0]
        if RR.base_of(p) == "step_down":
            a, b = RR.CLIFFS["step_down"]["drop"]
            return SC.TIER - (SC.TIER - SC.LOW) * min(1.0, max(0.0, (u * 4 - a) / (b - a)))
        return SC.TIER if p.startswith("tall_") else SC.LOW

    def land(self):
        """The tiles over the faces that must be land, the sea before them, the coves' beach before them (sets of (x, y))."""
        T = lambda m: {(int(x), int(y)) for y, x in zip(*np.nonzero(m))}
        on = ~self.past
        land = self.hi & on & (self.d < TOP)
        front = ~self.hi & on & (self.d < NEAR)
        sea = front & (self.x_face | self.zawn) & ~self.dry
        return T(land), T(sea), T(front & ~sea)

    def rise(self, H, wet, sea, hold, props=()):
        """The land's height (metres) where the coast sets it, else nan. H: the land as it was; wet, sea: tiles; hold: tiles that
        keep their own (the town); props: boxes that need a flat pad. A tile's climb toward +x or +y is held to CLIMB but where a face's own stone hides it."""
        PH, W = self.PH, self.W
        up = (self.hi | self.past) & (self.d < 26) & ~wet & ~hold
        under = self.hi & ~self.past & (self.d < 2.6)       # beneath a piece's own picture
        rng = np.random.default_rng(163)
        g = rng.random((PH // 6 + 3, W // 6 + 3)) * 2 - 1    # a slow lie of its own, none by the lip
        v, u = np.mgrid[0:PH, 0:W] / 6.0
        j, i = v.astype(int), u.astype(int)
        a, b = u - i, v - j
        lie = (g[j, i] * (1 - a) + g[j, i + 1] * a) * (1 - b) + (g[j + 1, i] * (1 - a) + g[j + 1, i + 1] * a) * b
        want = np.minimum(self.env, np.where(self.past, 99.0, self.lip + 0.55 * np.maximum(0, self.d - 1.2)))
        want = want + 0.35 * lie * np.clip((self.d - 2.5) / 4, 0, 1)
        for pid, (x0, y0, x1, y1) in self.boxes:            # the tors' knolls
            if pid in KNOLLS:
                Y, X = np.mgrid[0:PH, 0:W]
                r = np.hypot(np.maximum(np.maximum(x0 - X, X - x1), 0), np.maximum(np.maximum(y0 - Y, Y - y1), 0))
                want = want + KNOLLS[pid] * np.clip(1.25 - r / 4.0, 0, 1)
        Z = np.where(up, np.maximum(H, want), H)
        by_sea = np.zeros((PH, W), bool)
        P = np.pad(sea, 1)
        for b_ in (0, 1, 2):
            for a_ in (0, 1, 2):
                by_sea |= P[b_:b_ + PH, a_:a_ + W]
        shore = by_sea & ~sea & ~under
        foot = ~self.hi & ~self.past & (self.d < NEAR) & ~wet
        lo = ~self.hi & ~wet & ~hold & (self.d < NEAR + 5)  # (a cove's floor eased down to the face's foot)
        Z[lo] *= np.clip((self.d[lo] - NEAR) / 5.0, 0, 1)
        Z[(shore | foot | sea) & ~hold] = 0.0
        fixed = shore | foot | wet | hold
        pads = [(p, b_) for p, b_ in self.boxes if not p.startswith("shore_")] + [("prop", b_) for b_ in props]

        def cap():
            for y in range(max(1, PH - 80), PH):
                for x in range(1, W):
                    if fixed[y, x]:
                        continue
                    hid = under[y, x]
                    if not (hid and sea[y - 1, x]):
                        Z[y, x] = min(Z[y, x], Z[y - 1, x] + CLIMB)
                    if not (hid and sea[y, x - 1]):
                        Z[y, x] = min(Z[y, x], Z[y, x - 1] + CLIMB)
            # and it comes down as a slope, not a cut, but over a face
            for y in range(PH - 2, max(0, PH - 80), -1):
                for x in range(W - 2, -1, -1):
                    if fixed[y, x]:
                        continue
                    for a, b in ((1, 0), (0, 1)):
                        if not (over[y, x] and before[y + b, x + a]):
                            Z[y, x] = min(Z[y, x], Z[y + b, x + a] + FALL)
        over = self.hi & ~self.past
        before = (~self.hi & ~self.past & (self.d < NEAR)) | (sea & (self.d < NEAR))
        cap()
        for _ in range(4):                                  # flat pads under the tors and the stones, at the lowest of each
            for _pid, (x0, y0, x1, y1) in pads:
                ys, xs = slice(max(0, y0 - 1), y1 + 2), slice(max(0, x0 - 1), min(W, x1 + 2))
                Z[ys, xs] = Z[ys, xs].min()
            cap()
        self.Z = Z
        self.sets = (up | foot | shore | lo) & ~hold & ~wet
        for _pid, (x0, y0, x1, y1) in pads:
            self.sets[max(0, y0 - 1):y1 + 2, max(0, x0 - 1):x1 + 2] = True
        self.sets &= ~wet & ~hold
        # what a face's picture hides of the land behind it, where that lies under its lip: no one walks there
        self.hidden = self.hi & ~self.past & ~wet & (Z < self.lip - 0.9) & (self.d < 0.75 * (self.lip - Z) + 0.1)
        return Z

    def solid(self):
        """The tiles no one stands on: a face's footprint under its lip, the lip itself, what the picture hides."""
        out = {(int(x), int(y)) for y, x in zip(*np.nonzero(self.hidden))}
        for pid, _f, (ax, ay) in self.faces + self.edge:
            w, d, mask = SC.FOOT(pid.split(":")[0])[:3]
            for k, c in enumerate(mask):
                x, y = ax + k % w, ay + k // w
                if c == "#" and 0 <= x < self.W and 0 <= y < self.PH and self.Z[y, x] <= SC.CLIFF:
                    out.add((x, y))
        for pid, (x0, y0, x1, y1) in self.boxes:
            w, mask = SC.FOOT(pid.split(":")[0])[0], SC.FOOT(pid.split(":")[0])[2]
            out |= {(x0 + k % w, y0 + k // w) for k, c in enumerate(mask) if c == "#"}
        L = self.Z
        for y, x in zip(*np.nonzero(self.hi & (self.d < 2.5))):
            if x + 1 < self.W and y + 1 < self.PH and L[y, x] - min(L[y, x + 1], L[y + 1, x], L[y + 1, x + 1]) > 2.2:
                out.add((int(x), int(y)))
        return out


def bank(Z, hull, mark, wet, sea, wide=5, high=1.25):
    """T163b: sand heaped against a wreck: Z raised over the beach on her landward side, highest at her planks. hull: her tiles; mark: her own, whose ring stays level."""
    PH, W = Z.shape
    out = {}
    far, near = np.full(Z.shape, 99), sea.copy()            # tiles from the sea: the bank runs out to it, no wall of sand over the swash
    far[near] = 0
    for k in range(1, 6):
        P = np.pad(near, 1)
        near = np.logical_or.reduce([P[b:b + PH, a:a + W] for b in range(3) for a in range(3)])
        far[near & (far == 99)] = k
    lee = [t for t in hull if not wet[t[1], t[0]]]          # (the landward half of her plan)
    for y in range(min(t[1] for t in hull) - wide - 1, max(t[1] for t in hull) + 1):
        for x in range(min(t[0] for t in hull) - wide - 1, max(t[0] for t in hull) + wide + 1):
            if not (0 <= x < W and 0 <= y < PH) or max(abs(x - mark[0]), abs(y - mark[1])) < 2 or wet[y, x] or sea[max(0, y - 1):y + 2, max(0, x - 1):x + 2].any():
                continue
            k = min(math.dist((x, y), t) for t in lee)
            h = min(high * (1 - SC._ss(0.6, wide, k)), 0.45 * (far[y, x] - 1))
            if h > 0.02:
                out[(x, y)] = h
    return out


def beach(Z, sets, zone, wet, sea, up=0.35, wide=8):
    """A cove's floor comes up out of the sea as one slope: no tile stands over it alone (Z and sets changed in place)."""
    near = sea.copy()
    for k in range(wide):                                   # k tiles up the beach from the ones the sea laps
        P = np.pad(near, 1)
        ring = np.logical_or.reduce([P[b:b + Z.shape[0], a:a + Z.shape[1]] for b in range(3) for a in range(3)]) & ~near
        here = ring & zone & ~wet & (Z > up * k)
        Z[here] = up * k
        sets |= here
        near |= ring


def lone(big, zone, W, PH, kinds="_$.&"):
    """A cove's tile that stands out of its own ground (alone, or five of the eight round it another) takes theirs: no square of
    sand in the shingle, no step a tile wide. Returns how many."""
    n = 0
    for _ in range(3):
        swap = []
        for y in range(1, PH - 1):
            for x in range(1, W - 1):
                if big[y][x] not in kinds or not zone(x, y):
                    continue
                by = [big[y + b][x + a] for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))]
                ring = [big[y + b][x + a] for a in (-1, 0, 1) for b in (-1, 0, 1) if a or b]
                c = max(kinds, key=lambda k: (ring.count(k), by.count(k)))
                if c != big[y][x] and by.count(c) >= 2 and (big[y][x] not in by or ring.count(c) >= 5):
                    swap.append((x, y, c))
        for x, y, c in swap:
            big[y][x] = c
        n += len(swap)
    return n


def shingle(big, zone, rock, W, PH, seed=1163):
    """A cove's upper beach: a ragged band of shingle and small rocks between the sand and the turf, in place of dune heath.
    Returns {(x, y): pid}: the rocks (geo_check: shingle has rock within 3 tiles)."""
    rng = random.Random(seed)
    at = lambda x, y: big[y][x] if 0 <= x < W and 0 <= y < PH else " "
    near = lambda x, y, r, cs: any(at(x + a, y + b) in cs for a in range(-r, r + 1) for b in range(-r, r + 1))
    cells = [(x, y) for y in range(PH) for x in range(W) if zone(x, y)]
    for x, y in cells:                                      # the old dune heath: turf again
        if at(x, y) == "%":
            big[y][x] = "."
    band = [(x, y) for x, y in cells if at(x, y) == "." and (near(x, y, 1, "_") or (near(x, y, 2, "_") and (x * 7 + y * 13 + x * y % 5) % 3))]
    for x, y in band:
        big[y][x] = "$"
    out, todo = {}, [t for t in band if not any(rock[max(0, t[1] - 3):t[1] + 4, max(0, t[0] - 3):t[0] + 4].ravel())]
    kinds = ["outcrop_a", "outcrop_b:0", "outcrop_b:1", "bank_a:0", "outcrop_c", "bank_a:1"]
    last = ""
    while todo:
        x, y = todo[rng.randrange(min(3, len(todo)))]
        ways = [(x + a, y + b) for a in (0, 1, 2, -1) for b in (0, -1, 1, -2) if at(x + a, y + b) in ".$" and at(x + a + 1, y + b) in ".$"
                and not any(abs(x + a - u) < 2 and abs(y + b - v) < 2 for u, v in out)]
        if not ways:
            todo.remove((x, y))
            big[y][x] = "&"
            continue
        t = ways[rng.randrange(min(5, len(ways)))]
        near_ = {p for q, p in out.items() if max(abs(q[0] - t[0]), abs(q[1] - t[1])) < 10} | {last}      # (none twice in ten tiles)
        last = rng.choice([k for k in kinds if k not in near_] or [k for k in kinds if k != last])
        out[t] = last
        todo = [q for q in todo if max(abs(q[0] - t[0]), abs(q[1] - t[1])) > 3]
    return out
