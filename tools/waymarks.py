#!/usr/bin/env python3
"""T190: something to walk towards on the empty ground (plan/seam_sweep.md 18), all by hand, from pieces the game already has.

gen_world.py calls `lay` last of all, after the spawn lists, the rivers' rocks and the chapel, so nothing earlier re-rolls. The barrow's
rise is province_base.py's (SWELLS). Tiles are the province's; every line says why the thing is there.

    the heath    the drovers' track: from the marsh road through the gap between the scarp and the tors, past a ruined fold where it
                 bends, under a lone barrow, to the Millburn, and down its bank to the log bridge at the crossroads. (The scarp shuts the
                 heath from the mill, so that bridge is the only way over the burn a walker here can want.)
    the meadow   a path off the valley road, through the gate of a hedge gone wild (the cart left by it), to a stand of oaks
    the cove     the edge of an old field, its hedge gone to clumps, running down from a few oaks
    the pass     the ruled band of heath along its lip, broken by one fall of rock
"""
import math
import random

LAND = ".%-,$*"                    # what a thing here may stand on

# name, points, half-width in tiles, how much that wanders
TRACKS = [
    ("the drovers' track", [(216, 188.5), (220.5, 187), (225, 183), (225, 177.5), (226.5, 171.5), (226, 165), (228.5, 158), (229, 150),
                            (228.5, 142), (228, 134.5), (222, 129.5), (215.5, 126), (212.5, 120.5), (212, 115.5), (207.5, 112)], 1.35, 0.25),
    ("its way on down the burn", [(208, 113), (203, 118.5), (196, 123.5), (188.5, 126.5), (182, 130.5), (174.5, 132.5), (168, 133.5), (163, 132)], 1.2, 0.2),
    ("the field path", [(155, 163.5), (149, 160), (143, 156.5), (138.5, 155.5), (134, 151), (131.5, 145), (131, 141.5)], 0.9, 0.2),
]

# (piece or letter, x, y): a piece is the rock kit's (its footprint's top-left tile), a letter one of the map's props
FOLD = [                           # a pen of tumbled stone, its worst gaps stopped with hurdles, its one gateway toward the track
    ("outcrop_d:0", 215, 135), ("crest_x4:1", 217, 134), ("talus_x4:0", 221, 134),       # the north wall, built onto an outcrop
    ("talus_y4:0", 215, 137), ("outcrop_b:0", 215, 141), ("t", 215, 142),                   # the west wall
    ("p", 216, 143), ("p", 217, 143), ("outcrop_c:0", 218, 143), ("p", 220, 143), ("p", 221, 143), ("p", 222, 143),     # the south, mostly hurdles
    ("talus_y4:1", 223, 136), ("t", 223, 142),                                              # the east wall, the gateway, the hurdle that shut it
    ("bank_b:2", 218, 138), ("b", 213, 139)]
BARROW = [("z", 219, 121), ("?", 222, 120), ("?", 217, 123), ("?", 221, 124), ("r", 218, 119), ("bank_b:1", 216, 121), ("bank_b:0", 223, 123)]
HEATH = [("bank_b:0", 229, 163), ("outcrop_a:0", 224, 154), ("bank_b:2", 225, 155), ("b", 232, 153), ("b", 229, 181),
         ("b", 210, 126), ("b", 201, 124), ("b", 178, 134), ("r", 192, 122), ("outcrop_b:0", 183, 127), ("bank_b:1", 185, 126)]
MEADOW = [("hedge_end_n", 138, 141), ("hedge_y4", 138, 143), ("hedge_end_s", 138, 147), ("b", 138, 149),      # the hedge: three clumps, never quite in
          ("hedge_end_n", 139, 150), ("hedge_end_s", 139, 152), ("b", 139, 154),                               # line, a bush gone wild at the foot of each
          ("t", 139, 157), ("U", 143, 153),                                                      # its gate, hung on the hedge, and the cart left by it
          ("hedge_y4", 139, 158), ("hedge_end_s", 139, 162), ("b", 139, 164),
          ("b", 141, 161), ("b", 140, 145),
          ("T", 124, 140), ("T", 127, 135), ("T", 132, 133), ("T", 136, 139), ("T", 126, 145), ("T", 140, 137), ("T", 124, 158),     # the stand and one apart (a tree
          ("b", 133, 130), ("b", 122, 138),                                                     # takes its picture from its tile: these are the oaks)
          ("T", 136, 92), ("T", 139, 97), ("T", 134, 97)]                                        # three more under the Downs' scarp (124:79)
COVE = [("hedge_end_n", 246, 203), ("hedge_y4", 246, 205), ("hedge_end_s", 246, 209), ("b", 246, 211),         # one field edge, down from the oaks,
        ("hedge_end_n", 245, 213), ("hedge_y3", 245, 215), ("hedge_end_s", 245, 218), ("b", 245, 220),         # a gap trodden through it
        ("b", 248, 206), ("b", 243, 212),
        ("T", 237, 202), ("T", 240, 199), ("T", 246, 201), ("T", 244, 195), ("T", 239, 194), ("T", 249, 197)]
PASS = [("talus_a:0", 141, 4), ("outcrop_b:0", 143, 2), ("bank_b:0", 143, 4), ("bank_b:1", 140, 6), ("bank_b:2", 145, 1)]

# ground, centre, radius: ragged discs
PATCHES = [(".", (219.5, 121.5), 2.7, "%"),                 # the barrow's cropped turf
           (",", (220, 139.5), 2.6, "%"),                   # the fold's trodden floor
           (",", (141.5, 154.5), 1.7, "."),                 # and the earth at the meadow's gate
           ("$", (141, 4.8), 2.0, "%-."), ("$", (143.5, 2.5), 2.2, "%-.")]
SCREE = (188, 104, 250, 180)       # the heath's tors, and the fold, stand in their own fallen stone
SCREE_R = 2.5


def lay(big, out, H, rocks, solid, taken, feet, water, chaikin, resample, log=print):
    """Lays it all: `big`/`out` the rows (as laid, as written), `H` the heights, `rocks` {tile: [(piece, foot)]}, `solid` the kit's solid tiles,
    `taken` every rock's footprint, `feet` {piece: footprint}, `water` the water's tiles."""
    rng = random.Random(190)
    grain = {(x, y): rng.random() for y in range(len(big)) for x in range(len(big[0]))}
    soft = lambda x, y: sum(grain.get((x + a, y + b), 0.5) for a in (-1, 0, 1) for b in (-1, 0, 1)) / 9      # (0.5, give or take 0.1)
    free = lambda x, y: big[y][x] in LAND and (x, y) not in taken and (x, y) not in solid and (x, y) not in water

    def put(x, y, c):
        big[y][x] = out[y][x] = c

    for c, (cx, cy), r, over in PATCHES:
        for y in range(int(cy - r) - 1, int(cy + r) + 3):
            for x in range(int(cx - r) - 1, int(cx + r) + 3):
                if free(x, y) and big[y][x] in over and math.hypot(x - cx, y - cy) < r * (1 + 2.6 * (soft(x, y) - 0.5)):
                    put(x, y, c)
    trod = set()
    for name, pts, half, wander in TRACKS:
        p, _s = resample(chaikin(pts, 3), 0.4)
        n = 0
        for i, (px, py) in enumerate(p):
            w = half + wander * math.sin(i / 7.3 + len(name)) * math.sin(i / 3.1)
            for y in range(int(py) - 2, int(py) + 4):
                for x in range(int(px) - 2, int(px) + 4):
                    if math.hypot(x - px, y - py) <= w and (x, y) not in trod and free(x, y):
                        put(x, y, ",")
                        trod.add((x, y))
                        n += 1
        log("  T190: %s, %d tiles of it" % (name, n))
    pads, laid, bad = set(), 0, []
    for what in (FOLD, BARROW, HEATH, MEADOW, COVE, PASS):
        for pid, x, y in what:
            foot = feet[pid.split(":")[0]] if len(pid) > 1 else [2, 2, "####"] if pid == "z" else [1, 1, "#"]
            w, d, mask = foot[:3]
            cells = {(x + k % w, y + k // w): c for k, c in enumerate(mask) if c != "."}
            bad += [("no room for", pid, (x, y), "at", t, big[t[1]][t[0]]) for t in cells if not free(*t)]
            bad += [("in the way", pid, (x, y), t) for t, c in cells.items() if c == "#" and t in trod]
            if len(pid) == 1:
                for t in cells:
                    put(*t, pid)
            else:
                rocks.setdefault((x, y), []).append((pid, -1))
                solid.update(t for t, c in cells.items() if c == "#")
            taken.update(cells)
            laid += 1
            if not pid.startswith("bank_b"):                        # (a loose stone lies on the ground as it is)
                ring = 0 if pid == "b" else 1                       # (a bush takes a gentle slope, or the hedge's pads run into one)
                pads.update((a, b) for a in range(x - ring, x + w + ring) for b in range(y - ring, y + d + ring) if (a, b) not in water)
    assert not bad, ("T190", bad)
    while pads:                                                     # each piece on level ground, touching ones at one level (T161)
        todo = [pads.pop()]
        for a, b in todo:
            near = {(a + i, b + j) for i in (-1, 0, 1) for j in (-1, 0, 1)} & pads
            pads -= near
            todo += near
        mean = sum(H[b][a] for a, b in todo) / len(todo)
        assert max(abs(H[b][a] - mean) for a, b in todo) < 0.6, ("T190: a pad on a slope", min(todo), max(todo), mean)
        for a, b in todo:
            H[b][a] = mean
    n = 0
    x0, y0, x1, y1 = SCREE
    stone = [(kx + k % feet[q][0], ky + k // feet[q][0]) for (kx, ky), ps in rocks.items() if x0 <= kx <= x1 and y0 <= ky <= y1
             for q in [p.split(":")[0] for p, _ in ps] if q.startswith(("crag_", "outcrop_", "talus_", "crest_")) for k, c in enumerate(feet[q][2]) if c == "#"]
    for x, y in sorted({(a + i, b + j) for a, b in stone for i in range(-3, 4) for j in range(-3, 4)}):
        near = min(math.hypot(x - a, y - b) for a, b in stone)
        if big[y][x] == "%" and near < SCREE_R * (1 + 3.4 * (soft(x, y) - 0.5)) - 0.4:
            put(x, y, "$")
            n += 1
    log("T190: %d things laid by hand, %d tiles of scree about the heath's stones" % (laid, n))
