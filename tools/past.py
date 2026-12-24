#!/usr/bin/env python3
"""T175: the land past the map's edge. gen_world.py calls it.

  rim()    the map's own part: the border's `^` cubes go back to the ground beside them; each step's face that reaches the west,
           north or east edge is run on past it, its first piece laid with the map's own (SCARP["rocks"])
  make()   the band of M tiles past those edges, from the finished map: grounds, heights, the faces' other pieces and what
           grows and lies there, thick at the edge and thinning outward. Drawn by world.gd (PAST in data/world_saltmere.gd),
           faded into the dark over its outer half; nothing in it is solid, or known to a path or a save.

Coordinates are the map's own tiles, so the west band is x -M to -1 and the north one y -M to -1. South is the sea (sea_past).
"""
import math, random

import numpy as np

import render_rocks as RR
import scarps as SC

M = 24                                  # tiles the land runs on (he sees about 13 past where he stands)
STOP = (2, 1, 2)                        # the edge's solid tiles: west, north, east (world.gd; a road's tiles stay open)
ROAD_X = 131                            # the trade road's middle where it leaves by the pass
TURF = ".%-*"
X_TALL = ["run_x4", "run_x4", "run_x2", "pitch_x4", "back_x4", "fwd_x4"]
Y_TALL = ["run_y4", "run_y4", "run_y2", "pitch_y4", "back_y4", "fwd_y4"]
STRIP = 3.6


def road_at(d):                         # the pass road's middle d tiles past the edge: it bends off behind the rocks
    return ROAD_X + 0.02 * max(0.0, d - 1) ** 2


def _noise(rng, h, w, cell):            # smooth, -1 to 1
    g = rng.random((h // cell + 3, w // cell + 3)) * 2 - 1
    y, x = np.mgrid[0:h, 0:w] / cell
    j, i = y.astype(int), x.astype(int)
    u, v = x - i, y - j
    u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v)
    return (g[j, i] * (1 - u) + g[j, i + 1] * u) * (1 - v) + (g[j + 1, i] * (1 - u) + g[j + 1, i + 1] * u) * v


def _run_on(p, way, tall, lo, hi, seed, first, kind="", reach=M):
    """Pieces on from the join p, one after another: [(pid:variant, frame, pts)]. way: "W", "E" (a face looking south) or "N" (one
    looking east). lo, hi: how far the line may wander off its own row. first: how many straight pieces it starts with."""
    rng, out, last, worn = random.Random(seed), [], "", {}
    cross = 0 if way == "N" else 1
    at0 = p[cross]
    done = lambda q: q[0] < -reach if way == "W" else q[0] > first[1] + reach if way == "E" else q[1] < -reach
    while not done(p):
        opts = []
        for b in (["run_x4", "run_x2"] if kind else Y_TALL if way == "N" else X_TALL):
            if len(out) < first[0] and not b.startswith(("run", "pitch")):
                continue
            a, e = RR.JOINS[b]
            f = (round(p[0] - (e if way == "W" else a)[0]), round(p[1] - (e if way == "W" else a)[1]))
            q = (f[0] + (a if way == "W" else e)[0], f[1] + (a if way == "W" else e)[1])
            if lo <= q[cross] - at0 <= hi:
                opts.append((rng.random() + (0.9 if b == last else 0) + (0.35 if b[:3] == last[:3] == "run" else 0)
                             + (0.3 if b.endswith("2") else 0), b, f, q))
        _, b, f, q = min(opts)
        pid = kind + SC.pid_of(b, tall)
        n = RR.nvariants(RR.base_of(pid), pid.startswith("tall_"))
        pick = rng.choice([k for k in range(n) if k != worn.get(pid)] or [0])
        worn[pid] = pick
        out.append(("%s:%d" % (pid, pick) if n > 1 else pid, f, [(f[0] + u, f[1] + v) for u, v in SC.shape(b)]))
        last, p = b, q
    return out


def crosses(pts, W, sea=False):
    """Whether any of a piece's line lies where he can come (the sea cliffs': on the map): if not, it is drawn with what lies past
    the edge (a draw call), not with the map's rock (its columns sort among the actors: 15-30)."""
    return any(-0.5 < u < W - (0.5 if sea else 2.5) and v > -0.5 for u, v in pts)


def rim(big, SCARP, BH, rockm):
    """See above. Returns the run-on faces for make(): [dict(ch, low, tall)], and the tiles laid anew (big's border)."""
    PH, W = len(big), len(big[0])
    turf = lambda x, y: big[y][x] in TURF + "$&"
    for y in range(PH):                                     # the border's cubes: the ground of the nearest open tile
        for x in range(W):
            if big[y][x] == "^":
                ring = sorted((math.hypot(a, b), abs(b), a, b) for a in range(-6, 7) for b in range(-6, 7)
                              if 0 <= x + a < W and 0 <= y + b < PH and turf(x + a, y + b))
                big[y][x] = big[y + ring[0][3]][x + ring[0][2]] if ring else "."
                rockm[y, x] = False
    faces = []

    def lay(ch, foot, tall):
        faces.append(dict(ch=ch, low=foot, tall=tall))
        for pid, f, pts in ch:
            w, d, mask, ox, oy = SC.FOOT(pid.split(":")[0])[:5]
            at = (f[0] + ox, f[1] + oy)
            if at[0] + w > 0 and at[1] + d > 0 and at[0] < W and at[1] < PH:         # some of it on the map
                if crosses(pts, W):
                    SCARP["rocks"][at].append((pid, int(round(foot * 100))))
                for k, c in enumerate(mask):
                    x, y = at[0] + k % w, at[1] + k // w
                    if c == "#" and 0 <= x < W and 0 <= y < PH and BH[y, x] < foot + SC.CLIFF:
                        SCARP["solid"].add((x, y))
                        rockm[y, x] = True

                if not crosses(pts, W) and pts[0][0] == W - 2.5:       # (its loose stones would lie over a hero right before its end)
                    SCARP["solid"].add((W - 3, int(pts[0][1] + 0.5)))

    def foot_of(pid, f):
        ox, oy = SC.FOOT(pid.split(":")[0])[3:5]
        return next(cm for q, cm in SCARP["rocks"][(f[0] + ox, f[1] + oy)] if q == pid) / 100.0
    # how far each line may wander: two lines 4 or 5 tiles apart never nearer
    for n, ch in enumerate(list(SCARP["chains"])):
        (p0, f0, a), (p1, f1, b) = ch[0], ch[-1]
        a, b = a[0], b[-1]
        if a[0] < 3 and not p0.startswith(("tall_end", "end_")):
            lay(_run_on(a, "W", p0.startswith("tall_"), -2, 2, 1750 + n, (1, W)), foot_of(p0, f0), p0.startswith("tall_"))
        if b[0] > W - 8 and RR.base_of(p1.split(":")[0]) not in ("end_r", "wide_in") or b[0] > W - 3:
            if b == (249.5, 36.5):                          # (a tall face that parts into the two low ones after it)
                continue
            lo, hi = {2.5: (-2, 0), 6.5: (0, 1), 32.5: (0, 1), 37.5: (0, 2)}.get(b[1], (-2, 2))
            lay(_run_on(b, "E", p1.startswith("tall_"), lo, hi, 1780 + n, (1, W)), foot_of(p1, f1), p1.startswith("tall_"))
        if b[1] < 1:
            up = foot_of(p1, f1)
            lay(_run_on(b, "N", True, -2, 0, 1810 + n, (1, W)), up, True)
            # the pass's own step, a tier below it: bare until now (two cubes stood on it). Its land made to fit
            low, x = up - SC.TIER, int(b[0] + 0.5) + 3
            for y in range(0, 9):
                for u in range(x - 2, x + 1):
                    if y < 6:
                        BH[y, u], SCARP["exact"][y, u] = up, True
                for u in range(x + 1, x + 4):
                    if y < 6:
                        BH[y, u], SCARP["exact"][y, u] = low, True
                if y >= 6:
                    BH[y, x + 1] = low + 0.6 * (y - 5)
            lay(_run_on((x + 0.5, 5.5), "N", True, 0, 2, 1840, (2, W)), low, True)
    return faces


def coast(big, COAST_ROCKS, SCARP):
    """The sea cliffs run on too: west of the headland's first piece, east of the last. Their feet are at the sea's level."""
    W, out = len(big[0]), []
    west = next(k for k, v in COAST_ROCKS.items() if v == "tall_shore_end_l" and k[0] < 6)
    del COAST_ROCKS[west]
    for y in range(243, 245):
        if big[y][W - 1] == "~":
            big[y][W - 1] = big[y][W - 2] if big[y][W - 2] in TURF else "."
    for p, way in (((4.5, 245.5), "W"), ((max(k[0] for k, v in COAST_ROCKS.items() if v == "tall_shore_run_x4") + 3.5, 244.5), "E")):
        ch = _run_on(p, way, True, 0, 0, 1860 + len(out), (99, W), "tall_shore_")
        ch = [(q.replace("tall_shore_tall_", "tall_shore_"), f, pts) for q, f, pts in ch]
        out.append(ch)
        for pid, f, pts in ch:
            ox, oy = SC.FOOT(pid.split(":")[0])[3:5]
            at = (f[0] + ox, f[1] + oy)
            if crosses(pts, W, True):
                SCARP["rocks"][at].append((pid, 0))
    return [dict(ch=ch, low=0.0, tall=False, sea=True) for ch in out]


def make(big, H, faces, feet, seed=175):
    """PAST: see the head. feet: rock_feet()."""
    PH, W = len(big), len(big[0])
    HT, WW = PH + M, W + 2 * M
    rng, nr = random.Random(seed), np.random.default_rng(seed)
    Y, X = np.mgrid[0:HT, 0:WW]
    X, Y = X - M, Y - M                                     # the map's tiles
    inmap = (X >= 0) & (X < W) & (Y >= 0)
    past = np.maximum(np.maximum(-X, X - W + 1), -Y)        # tiles past the edge: 1 and up
    sea_y = [next(y for y in range(PH - 1, 0, -1) if big[y][x] != "~") + 1 for x in (0, W - 1)]        # the first row of sea
    wet = ~inmap & (Y >= np.where(X < 0, sea_y[0], sea_y[1]))
    # ---- which side of which face
    sd = SC.Side([[(p, f, [(a + M, b + M) for a, b in pts]) for p, f, pts in fc["ch"]] for fc in faces if not fc.get("sea")], WW, HT, 12)
    land = [fc for fc in faces if not fc.get("sea")]
    # ---- heights: the edge's own carried outward, each face's strip exactly at its foot or its lip, the rest eased, with a
    # little lie of its own; no rise toward the camera over the cap (elevation.gd)
    Hm = np.array(H)
    Z = Hm[np.clip(Y, 0, PH - 1), np.clip(X, 0, W - 1)].copy()
    held = inmap | wet | (Y > 236)
    for y, x in zip(*np.nonzero(~held & (sd.d <= STRIP))):
        fc = land[sd.piece[y, x, 0]]
        Z[y, x] = fc["low"] + ((SC.TIER if fc["tall"] else SC.LOW) if sd.hi[y, x] else 0.0)
        held[y, x] = True
    free = ~held

    def ease(n, move):
        ys, xs = np.nonzero(move)
        for _ in range(n):
            q = np.pad(Z, 1, mode="edge")
            Z[ys, xs] = 0.25 * (q[ys, xs + 1] + q[ys + 2, xs + 1] + q[ys + 1, xs] + q[ys + 1, xs + 2])
    ease(60, free)
    k = SC._ss
    lie = _noise(nr, HT, WW, 9) * 0.7 + _noise(nr, HT, WW, 5) * 0.25
    away = np.vectorize(lambda d, s: k(1, 7, d) * k(STRIP, STRIP + 5, s))(past, sd.d)
    Z += np.where(free, lie * away * np.clip(Z / 2.0, 0.15, 1.0), 0.0)
    # ---- grounds: what lies a few tiles inside the edge, seen as in a mirror and drifting along it, each side of a face from its
    # own side; no scree but at a face's foot and round a crag, no mud
    G = np.array([list(r) for r in big])
    nat = np.isin(G, list(TURF))
    clean = G.copy()                                        # every tile of the map as the nearest turf by it
    todo = np.argwhere(~nat & (np.minimum(np.minimum(np.arange(W)[None, :], W - 1 - np.arange(W)[None, :]), np.arange(PH)[:, None]) < 18))
    for y, x in todo:
        best = None
        for r in range(1, 9):
            c = [G[v, u] for v in range(max(0, y - r), min(PH, y + r + 1)) for u in range(max(0, x - r), min(W, x + r + 1)) if nat[v, u]]
            if c:
                best = max(TURF, key=c.count)
                break
        clean[y, x] = best or "."
    drift, deep = _noise(nr, HT, WW, 8) * 5, _noise(nr, HT, WW, 7) * 3
    A = np.full((HT, WW), " ")
    A[M:, M:M + W] = G
    lines = [(fc, fc["ch"][0][2][0] if fc["ch"][0][2][0][0] > 0 else fc["ch"][0][2][-1]) for fc in land]
    for y, x in zip(*np.nonzero(~inmap)):
        gx, gy, d = int(X[y, x]), int(Y[y, x]), int(past[y, x])
        if wet[y, x]:
            A[y, x] = "~"
            continue
        if gy > 236:
            A[y, x] = clean[gy, 0 if gx < 0 else W - 1]
            continue
        q = min(15, max(0, abs(d - 1 + deep[y, x] * k(2, 8, d))))
        s = drift[y, x] * k(1, 9, d)
        u = q if gx < 0 else W - 1 - q if gx >= W else gx + (s if gy < 0 else 0)
        v = q if gy < 0 and 0 <= gx < W else max(0, gy) + (s if gy >= 0 else 0)
        if sd.d[y, x] < 9:                                  # by a face: its own side of the face where it leaves the map
            fc, at = lines[sd.piece[y, x, 0]]
            hi = sd.hi[y, x]
            if gy < 0 and 0 <= gx < W:
                u = min(u, at[0] - .5) if hi else max(u, at[0] + .5)
            else:
                v = min(v, at[1] - .5) if hi else max(v, at[1] + .5)
        A[y, x] = clean[min(PH - 1, max(0, int(round(v)))), min(W - 1, max(0, int(round(u))))]
    rag = nr.random((HT, WW))
    for y, x in zip(*np.nonzero(~inmap & ~wet & (sd.d < 3.0) & ~sd.hi)):
        if sd.d[y, x] < 0.8 + 1.7 * rag[y, x]:
            A[y, x] = "$"
    wob = _noise(nr, HT, WW, 3)
    on_road = ~inmap & (Y < 0) & (np.abs(X - np.vectorize(road_at)(-Y)) < 1.55 + 0.35 * wob)
    A[on_road] = ","
    for _ in range(2):                                      # green turf and frosted turf never meet: heath between (T164)
        for y, x in np.argwhere(~inmap & (A == "-")):
            if any(0 <= y + b < HT and 0 <= x + a < WW and A[y + b, x + a] == "." for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                A[y, x] = "%"
    # ---- what grows and lies there
    things, spots, same = [], {}, {}                        # spots, same: by 8-tile cell, what stands there; where each sprite is
    size = lambda s: (feet[s][0], feet[s][1]) if s in feet else (1, 1)

    def far(x, y, r, tree=False):                           # room for it: r tiles from the others (less their own)
        i, j = int(round(x)) + M, int(round(y)) + M
        if not (0 <= i < WW and 0 <= j < HT) or wet[j, i] or (tree and y > 232) or y > 240:
            return False
        if sd.d[j, i] < (1.6 + r * 0.7 if not sd.hi[j, i] else 1.2 + r) or (y < 3 and abs(x - road_at(-y)) < 2.0 + r * 0.8):
            return False
        for u in range(max(0, i - M - 2), min(W, i - M + 3)):
            for v in range(max(0, j - M - 2), min(PH, j - M + 3)):
                if G[v, u] not in TURF + "$&,~" and math.hypot(u - x, v - y) < 0.8 + r:
                    return False
        return all((x - a) ** 2 + (y - b) ** 2 > (r + c) ** 2 for a, b, c in near(spots, x, y))

    def near(grid, x, y):
        return [q for j in (-1, 0, 1) for i in (-1, 0, 1) for q in grid.get((int(x // 8) + i, int(y // 8) + j), [])]

    def fresh(stems, x, y, gap):                            # one of them with none like it within gap tiles; None: no such
        ok = [t for t in stems if all(math.hypot(x - a, y - b) > gap for a, b, c in near(same, x, y) if c == t)]
        return rng.choice(ok) if ok else None

    def put(stem, x, y, r, scale=1.0):
        things.append([stem, round(x, 2), round(y, 2), round(scale, 2)])
        spots.setdefault((int(x // 8), int(y // 8)), []).append((x, y, r))
        same.setdefault((int(x // 8), int(y // 8)), []).append((x, y, stem))
    for d in range(-3, M, 2):                               # the pass: the road runs on between its rocks
        for side in (-1, 1):
            x, y = road_at(d) + side * rng.uniform(2.3, 3.1), -d + rng.uniform(-.6, .6)
            if d > 0 and sd.d[int(y) + M, int(round(x)) + M] > 1.4:
                s = fresh(["prop_rocks_0", "prop_rocks_1", "prop_rocks_2", "rock_boulder_a_0", "rock_outcrop_a_0", "rock_talus_a_0", "rock_talus_a_1"], x, y, 3)
                put(s, x, y, 0.7, rng.uniform(0.9, 1.15) if s.startswith("prop") else 1.0)
    # by ground: (weight, stems, room, the nearest to the edge it may stand on the west and north, on the east), so nothing
    # tall stands between the camera and a hero at the east edge
    LOW_ = -1.4
    GORSE = (["prop_bush_0", "prop_bush_1", "prop_bush_2", "prop_bush_3"], 0.6, LOW_, LOW_)
    STONE = (["prop_rocks_0", "prop_rocks_1", "prop_rocks_2"], 0.6, LOW_, LOW_)
    PINE = (["prop_pine_0", "prop_pine_1", "prop_pine_2", "prop_pine_3"], 1.15, 0.4, 5.0)
    OAK = (["prop_tree_0", "prop_tree_3"], 1.5, 0.8, 5.5)
    CHAR = (["prop_burnt_0", "prop_burnt_1", "prop_burnt_2"], 0.9, LOW_, LOW_)
    KINDS = {"-": [(6, PINE), (2.4, GORSE), (0.5, STONE)], ".": [(4, OAK), (6, GORSE), (0.4, STONE)],
             "%": [(9, GORSE), (0.6, STONE)], "*": [(2, CHAR), (1, STONE)], "$": [(1, STONE)]}
    # outcrops in groups, no two alike near each other: (stem, room, the nearest to the edge on the west and north, on the east)
    ROCKS = [("rock_outcrop_a_0", 0.8, LOW_, LOW_), ("rock_outcrop_b_0", 0.8, LOW_, LOW_), ("rock_boulder_a_0", 0.9, LOW_, LOW_), ("rock_talus_a_0", 0.8, LOW_, LOW_),
             ("rock_talus_a_1", 0.8, LOW_, LOW_), ("rock_boulder_b_0", 1.1, 0, 2), ("rock_outcrop_c_0", 1.3, 0.6, 3.5), ("rock_outcrop_d_0", 1.3, 0.6, 3.5)]
    grow = (_noise(nr, HT, WW, 7) + 0.6 * _noise(nr, HT, WW, 4)) / 1.6      # where it is thick, and where it opens
    brink = 0.3 + 2.4 * _noise(nr, HT, WW, 5)               # the depth it begins at wanders, so no line runs along the edge
    cells = [(x, y) for y in range(-M, 241) for x in range(-M, W + M) if (x < 2 or x > W - 3 or y < 1)]
    depth = lambda x, y: max(-0.5 - x, x - W + 0.5, -0.5 - y)
    burnt = lambda x, y: (A[max(0, int(y) + M - 4):int(y) + M + 5, max(0, int(x) + M - 4):int(x) + M + 5] == "*").any()
    rng.shuffle(cells)
    crags = []
    for x, y in cells:                                      # crags first, the big ones back from the edge, a screen's third apart
        d = depth(x, y)
        s = rng.choice(["crag_b", "crag_c", "crag_d"])
        r = max(size(s)) / 2 + 0.6
        if d < r + (0.4 if x < W - 2 else 5) or d > 15 or any(math.dist(q, (x, y)) < 11 for q in crags) or y > 228 or burnt(x, y) or not far(x, y, r):
            continue
        if A[int(y) + M, int(x) + M] == "." and rng.random() < 0.45:      # (fewer on the green lowland)
            crags.append((x, y))
            continue
        crags.append((x, y))
        put("rock_%s_0" % s, x + rng.uniform(-.4, .4), y + rng.uniform(-.4, .4), r - 0.3)
        for _ in range(rng.randint(2, 4)):                  # its fallen stones, never a tor alone
            a, b = rng.uniform(0, 6.28), rng.uniform(r + 0.7, r + 2.2)
            u, v = x + math.cos(a) * b, y + math.sin(a) * b
            t = fresh(["rock_outcrop_a_0", "rock_outcrop_b_0", "rock_boulder_a_0", "rock_talus_a_0", "rock_talus_a_1"], u, v, 5)
            if t and far(u, v, 0.7) and depth(u, v) > -1:
                put(t, u, v, 0.7)
        for v in range(int(y - r - 1), int(y + r + 2)):
            for u in range(int(x - r - 1), int(x + r + 2)):
                if 0 <= u + M < WW and 0 <= v + M < HT and not inmap[v + M, u + M] and A[v + M, u + M] in TURF and \
                        math.hypot(u - x, v - y) < r + 0.2 + 1.2 * rag[v + M, u + M]:
                    A[v + M, u + M] = "$"
    groups = []
    rng.shuffle(cells)
    for x, y in cells:                                      # then the outcrops
        d = depth(x, y)
        i, j = x + M, min(HT - 1, y + M)
        if d < -1 or d > 16 or any(math.dist(q, (x, y)) < 6.5 for q in groups) or y > 236 or (not inmap[j, i] and A[j, i] not in TURF) or burnt(x, y):
            continue
        groups.append((x, y))
        if rng.random() < (0.35 if clean[max(0, min(PH - 1, y)), max(0, min(W - 1, x))] == "." else 0.15):
            continue
        for n in range(rng.choice([2, 3, 3, 4, 5])):
            a, b = rng.uniform(0, 6.28), 0.0 if n == 0 else rng.uniform(1.2, 3.0)
            u, v = x + math.cos(a) * b + rng.uniform(-.4, .4), y + math.sin(a) * b + rng.uniform(-.4, .4)
            t = fresh([o[0] for o in ROCKS if depth(u, v) >= (o[3] if u > W - 4 else o[2])] or ["rock_talus_a_0"], u, v, 7.5)
            room = next((o[1] for o in ROCKS if o[0] == t), 0)
            if t and depth(u, v) > LOW_ and far(u, v, room * 0.85):
                put(t, u, v, room * 0.85, rng.uniform(0.8, 1.12))
    for turn in range(3):
        rng.shuffle(cells)
        for x, y in cells:
            x, y = x + rng.uniform(-.48, .48), y + rng.uniform(-.48, .48)
            d = depth(x, y)
            if d > 21 or rng.random() > min(1.0, math.exp(-(d - 4.0) / 5.0)):
                continue
            i, j = min(WW - 1, max(0, int(round(x)) + M)), min(HT - 1, max(0, int(round(y)) + M))
            if d < brink[j, i] or rng.random() > min(1.0, max(0.03, 0.95 + 1.9 * grow[j, i])):
                continue
            g = A[j, i] if not inmap[j, i] or A[j, i] in KINDS else clean[j - M, i - M]
            if g not in KINDS:
                continue
            opts = [(w, o) for w, o in KINDS[g] if d >= (o[3] if x > W - 4 else o[2])]
            if not opts:
                continue
            stems, r = rng.choices([o for _, o in opts], [w for w, _ in opts])[0][:2]
            if far(x, y, r, r in (PINE[1], OAK[1])):
                t = fresh(stems, x, y, 0 if stems is GORSE[0] else 4)
                if t:
                    put(t, x, y, r, rng.uniform(0.85, 1.2))
    for t in things:                                        # each stands level: its tiles at one height
        s = t[0].split("_", 1)[1].rsplit("_", 1)[0]
        w, d = size(s) if t[0].startswith("rock_") else (1, 1)
        if max(w, d) > 1:
            x0, y0 = int(round(t[1] - (w - 1) / 2)) + M, int(round(t[2] - (d - 1) / 2)) + M
            box = (slice(max(0, y0), y0 + d), slice(max(0, x0), x0 + w))
            m = free[box]
            if m.any():
                Z[box] = np.where(m, Z[box][m].mean(), Z[box])
    for _ in range(3):                                      # no fold (gen_world.py no_fold), the map and the faces' strips as they are
        for y in range(HT):
            for x in np.nonzero(~held[y])[0]:
                Z[y, x] = min(Z[y, x], Z[y - 1, x] + 0.58 if y else 99, Z[y, x - 1] + 0.58 if x else 99)
        for y in range(HT - 1, -1, -1):
            for x in np.nonzero(~held[y])[0][::-1]:
                Z[y, x] = max(Z[y, x], Z[y + 1, x] - 0.58 if y + 1 < HT else 0, Z[y, x + 1] - 0.58 if x + 1 < WW else 0)
    Z = np.clip(Z, 0.0, 40.9)
    folds = sum(int((np.diff(Z, axis=a)[(slice(None), slice(None))] > 0.63).sum()) for a in (0, 1)) - \
        sum(int((np.diff(Hm, axis=a) > 0.63).sum()) for a in (0, 1))
    pieces = []                                             # the faces' pieces past the edge
    for fc in faces:
        for pid, f, pts in fc["ch"]:
            ox, oy = SC.FOOT(pid.split(":")[0])[3:5]
            at = (f[0] + ox, f[1] + oy)
            if not crosses(pts, W, fc.get("sea")):
                pieces.append([pid, at[0], at[1], int(round(fc["low"] * 100))])
    print("T175: past the edge %d faces run on (%d pieces past it), %d things, %d crags; %d folds" % (
        len(faces), len(pieces), len(things), sum("crag" in t[0] for t in things), folds))
    return dict(A=A, Z=Z, pieces=pieces, things=things, M=M)


def write(f, P, enc, W, PH):
    A, Z, m = P["A"], P["Z"], P["M"]
    f.write("# T175: the land past the west, north and east edges (tools/past.py; drawn by world.gd, nothing in it solid): `m` tiles deep.\n")
    f.write("# ground, heights: as ROWS and HEIGHTS, the north rows first (the whole width), then each row's west and east ends; stop: the edge's\n")
    f.write("# own solid tiles, west, north, east; rocks: [piece, footprint's top-left x, y, its foot in cm]; things: [sprite, x, y, scale]\n")
    f.write('const PAST := {"of": Vector2i(%d, %d), "m": %d, "stop": [%d, %d, %d],\n' % (W, PH, m, *STOP))
    for nm, row in (("ground", lambda r, a, b: "".join(A[r, a:b])), ("heights", lambda r, a, b: "".join(enc(h) for h in Z[r, a:b]))):
        f.write('\t"%s": [\n' % nm)
        for r in range(A.shape[0]):
            f.write('\t\t"%s",\n' % (row(r, 0, A.shape[1]) if r < m else row(r, 0, m) + row(r, m + W, A.shape[1])))
        f.write("\t],\n")
    for nm in ("pieces", "things"):
        f.write('\t"%s": [\n' % {"pieces": "rocks"}.get(nm, nm))
        for i in range(0, len(P[nm]), 6):
            f.write("\t\t" + " ".join('["%s", %s],' % (t[0], ", ".join("%g" % v for v in t[1:])) for t in P[nm][i:i + 6]) + "\n")
        f.write("\t],\n")
    f.write("}\n")
