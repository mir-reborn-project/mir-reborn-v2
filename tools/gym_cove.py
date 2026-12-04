#!/usr/bin/env python3
"""gym_cove (owner request, 2026-12-04): a scale test for a north-Cornish coast at Mir's scale.

Three tiers climb up-screen from the sea, every face from the rock kit as it is today (no new art):
  sea cliffs   the tall shore set along the coast (headlands and small inlets), v (x + y) about 143
  the cove     a notch in the cliffs, both walls facing the camera, a beach at its back
  the valley   runs inland up-right from the cove (along -y); its north-west wall a tall face, its south-east
               side a rim of outcrops (that face would look away from the camera), a stream, trees, a path up
               to the valley head, where a flight climbs to the second tier
  tier lines   tall land chains at v about 108 (with steps) and v about 64 (with steps); tors (crags) on the top
The sea is found by flood fill from the bottom corner, blocked by the shore chains' base lines.

    python3 tools/gym_cove.py            # writes data/gym_cove.gd and prints the map
Shots: tools/tests/cove_preview.gd.
"""
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render_rocks as RR         # chain() and JOINS only (no Blender needed)

N = 128
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
OUT = os.path.join(ROOT, "data", "gym_cove.gd")


def rock_feet():
    s = open(os.path.join(ROOT, "data", "props.gd")).read()
    a = json.loads(re.search(r"const ANCHORS := (\{.*?\})\n", s, re.S).group(1))
    return {k.split("rockfoot_", 1)[1]: v for k, v in a.items() if "/rockfoot_" in k}


T, TS = "tall_", "tall_shore_"


def cycles(p, lens):
    """A line held straight across the screen: (x run, y run) pairs joined by an outer then an inner corner; an x run of
    6 is a flight of steps, 8 two 4s; a y run of 6 a 4 and a 2, 8 two 4s (lengths vary so the line is no sawtooth)."""
    out = []
    for xl, yl in lens:
        out += {6: [p + "steps"], 8: [p + "run_x4"] * 2}.get(xl, [p + "run_x%d" % xl]) + [p + "corner_out"]
        out += {6: [p + "run_y4", p + "run_y2"], 8: [p + "run_y4"] * 2}.get(yl, [p + "run_y%d" % yl])
        out += [p + "corner_in"]
    return out


def placed(ids, piece, at):
    """The chain's first frame such that ids[piece]'s frame lands at `at`."""
    f = RR.chain((0, 0), ids)[piece][1]
    return (at[0] - f[0], at[1] - f[1]), ids


# A: the west coast, the cove's west wall (the sea, then the beach and the valley), the valley head's flight and the
# second tier's line east of the valley, out to the map's north-east edge
_A0 = [TS + "end_l"] + cycles(TS, [(2, 4), (4, 2)]) + [TS + "run_x4", TS + "corner_out"]
_A = _A0 + [TS + "run_y4"] * 6 + \
     [T + "run_y4", T + "run_y2", T + "run_y4", T + "run_y4", T + "run_y2", T + "run_y4", T + "run_y4", T + "run_y2",
      T + "run_y4", T + "run_y4", T + "corner_in", T + "steps", T + "run_x2"] + \
     cycles(T, [(8, 4), (2, 6)]) + [T + "run_x4", T + "corner_out", T + "run_y2", T + "end_r"]
A = placed(_A, len(_A0), (79, 105))        # the cove's west wall from (79.5, 108.5) up
# B: the cove's east wall (from its free end at the valley's mouth) and the east coast
B = ((90, 84), [TS + "end_l", TS + "run_x4", TS + "run_x4", TS + "run_x4", TS + "run_x2", TS + "corner_out"] +
     [TS + "run_y2", TS + "corner_in"] + cycles(TS, [(4, 4)]) + [TS + "run_x2", TS + "corner_out", TS + "run_y2",
                                                                  TS + "end_r"])
# C: the second tier's line west of the valley, from the map's south-west edge to short of the valley's wall
_C = [T + "end_l"] + cycles(T, [(8, 2), (6, 4), (2, 8), (4, 2), (2, 6), (4, 4)]) + \
     [T + "run_x2", T + "corner_out", T + "run_y2", T + "end_r"]
C = placed(_C, len(_C) - 1, (70, 52))
# D: the third tier's line (the moor's edge), across the top from the north-west edge to the north-east edge
_D = [T + "end_l"] + cycles(T, [(8, 4), (2, 8), (6, 2), (4, 6), (2, 2), (8, 4), (2, 6)]) + \
     [T + "run_x2", T + "corner_out", T + "run_y2", T + "end_r"]
D = placed(_D, 0, (4, 84))
VALLEY = (80, 87)
SPRING = 51                # the stream's source, at the valley head's foot          # the valley floor's columns (x), between A's wall and the rim
RIM = [((71, 48), "crag_b"), ((74, 49), "outcrop_a"), ((74, 50), "outcrop_b")] + [((88, y), p) for y, p in zip(range(50, 80, 2), ["outcrop_d", "crag_a", "outcrop_d", "outcrop_c", "crag_a",
                                                       "outcrop_d", "crag_a", "outcrop_d", "outcrop_c", "crag_a",
                                                       "outcrop_d", "crag_a", "outcrop_d", "crag_a", "outcrop_c",
                                                       "outcrop_d", "crag_a"])]
TORS = [((20, 34), "crag_f"), ((40, 14), "crag_e"), ((8, 58), "crag_c"), ((60, 6), "crag_b"), ((22, 22), "crag_d"),
        ((6, 30), "outcrop_d"), ((26, 16), "outcrop_c"), ((36, 6), "outcrop_a"), ((12, 8), "outcrop_b"),
        ((14, 50), "outcrop_a")]
STONES = [((50, 120), "boulder_a"), ((40, 110), "boulder_b"), ((60, 90), "outcrop_c"), ((36, 80), "outcrop_d"),
          ((100, 60), "boulder_b"), ((110, 40), "outcrop_a"), ((70, 30), "boulder_a"), ((100, 52), "outcrop_c")]


def simple_path(base, f):
    """The face's base line through its joins (corners squared off), in map coordinates."""
    fx, fy = f
    pts = {"end_l": [(-.5, .5), (1.5, .5)], "end_r": [(.5, 1.5), (.5, -.5)],
           "corner_out": [(-.5, .5), (1.5, .5), (1.5, -1.5)], "corner_in": [(.5, 1.5), (.5, -.5), (2.5, -.5)]}
    p = pts.get(base) or list(RR.JOINS[base])
    return [(fx + a, fy + b) for a, b in p]


def main():
    feet = rock_feet()
    G = [["." for _ in range(N)] for _ in range(N)]
    rocks, owner, kind, blocked, pieces = {}, {}, {}, set(), []
    for gi, (frame, ids) in enumerate((A, B, C, D)):
        pieces += [(pid, f, gi) for pid, f in RR.chain(frame, ids)]
    pieces += [(pid, f, 10 + i) for i, (f, pid) in enumerate(RIM + TORS + STONES)]
    group = {}
    for pid, (fx, fy), gi in pieces:
        if pid not in feet:
            sys.exit("no footprint for " + pid)
        w, d, mask, ox, oy = feet[pid]
        key = (fx + ox, fy + oy)
        if not (0 <= key[0] and 0 <= key[1] and key[0] + w <= N and key[1] + d <= N):
            print("OFF MAP", pid, (fx, fy), key, w, d)
        if gi >= 10 and any((key[0] + k % w, key[1] + k // w) in owner for k, c in enumerate(mask) if c in "#s"):
            print("SKIP", pid, (fx, fy), "(on a face)")
            continue
        rocks[key] = pid
        for k, c in enumerate(mask):
            cell = (key[0] + k % w, key[1] + k // w)
            if c in "#s":
                if cell in owner and group[cell] != gi:
                    print("OVERLAP", pid, (fx, fy), "with", owner[cell], cell)
                owner[cell] = pid
                group[cell] = gi
                kind[cell] = c
    # the sea: flood fill from the bottom corner, blocked by the shore chains' base lines, their free ends run on to
    # the map's edges, and the cove's back (from B's free end west to A's wall)
    def block(a, b):
        (ax, ay), (bx, by) = a, b
        if ay == by:          # between rows ay - .5 and ay + .5
            for x in range(int(min(ax, bx) + .5), int(max(ax, bx) - .5) + 1):
                blocked.add(((x, int(ay - .5)), (x, int(ay + .5))))
        else:
            for y in range(int(min(ay, by) + .5), int(max(ay, by) - .5) + 1):
                blocked.add(((int(ax - .5), y), (int(ax + .5), y)))
    for frame, ids in (A, B):
        for pid, f in RR.chain(frame, ids):
            p = simple_path(RR.base_of(pid), f)
            for a, b in zip(p, p[1:]):
                block(a, b)
    a0 = simple_path("end_l", RR.chain(*A)[0][1])[0]
    block((a0[0], a0[1]), (a0[0], N - .5))                   # A's west end down to the map's south-west edge
    b0 = simple_path("end_l", RR.chain(*B)[0][1])[0]
    block((VALLEY[0] - .5, b0[1]), b0)                       # the cove's back, across the valley's mouth (A's wall
                                                             # at VALLEY[0] - .5)
    bl = RR.chain(*B)[-1]
    b1 = simple_path("end_r", bl[1])[-1]
    block(b1, (N - .5, b1[1]))                               # B's east end out to the map's east edge
    sea, todo = set(), [(N - 1, N - 1)]
    while todo:
        c = todo.pop()
        if c in sea or not (0 <= c[0] < N and 0 <= c[1] < N):
            continue
        sea.add(c)
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            n = (c[0] + dx, c[1] + dy)
            if (min(c, n), max(c, n)) not in blocked:
                todo.append(n)
    print("sea cells", len(sea))
    for (x, y) in sea:
        G[y][x] = "~"
    for y in range(N):                                       # land touching the sea is sand (no grass at salt water)
        for x in range(N):
            if G[y][x] != "~" and any((x + a, y + b) in sea for a in (-1, 0, 1) for b in (-1, 0, 1)):
                G[y][x] = "_"
    yb = int(b0[1] + .5)                                     # the beach: the valley floor's last rows before the sea
    for y in range(yb - 5, yb):
        for x in range(VALLEY[0], VALLEY[1] + 1):
            if G[y][x] != "~":
                G[y][x] = "_"
    for y in range(SPRING, yb - 1):                          # the stream down the valley, from its spring
        for x in (84, 85):
            G[y][x] = "~"
    for x in range(83, 87):
        for y in (SPRING - 1, SPRING):
            G[y][x] = "~"
    for y in range(SPRING - 2, yb - 5):                      # the path up the valley's west side
        G[y][81] = ","
    for (x, y) in [(87, 52), (82, 57), (87, 61), (82, 66), (87, 70), (82, 74)]:   # trees in the valley, bare tops
        G[y][x] = "T"
    for (x, y) in [(56, 104), (60, 100), (44, 96), (100, 70), (112, 56), (60, 70), (30, 76), (76, 40), (22, 96)]:
        G[y][x] = "b"                                        # gorse and scrub on the tiers
    G[yb - 3][82] = "S"
    G[yb - 2][86] = "G"                                      # sentries for scale: the beach, the second tier, the moor
    G[60][50] = "G"
    G[30][30] = "G"
    for cell, pid in owner.items():                          # nothing stands on a face's cells
        x, y = cell
        if G[y][x] in "TbSG":
            print("ON A FACE", G[y][x], cell, pid)
            G[y][x] = "."
    solid = {c for c, k in kind.items() if k == "#"}            # walkable: not water, not a face, no prop or person
    ok = lambda x, y: 0 <= x < N and 0 <= y < N and G[y][x] not in "~Tb" and (x, y) not in solid
    start = next((x, y) for y in range(N) for x in range(N) if G[y][x] == "S")
    seen, todo = {start}, [start]
    while todo:
        cx, cy = todo.pop()
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                n = (cx + dx, cy + dy)
                if n not in seen and ok(*n) and (not (dx and dy) or (ok(cx + dx, cy) and ok(cx, cy + dy))):
                    seen.add(n); todo.append(n)
    for name, c in (("tier 1 west", (30, 116)), ("tier 1 east", (100, 64)), ("tier 2", (50, 62)), ("the moor", (30, 32))):
        print("reach", name, c, c in seen)
    with open(OUT, "w") as f:
        f.write("# Generated by tools/gym_cove.py (owner request, 2026-12-04): a north-Cornish coast at Mir's scale, a test.\n")
        f.write("const ROWS := [\n")
        for r in G:
            f.write('\t"%s",\n' % "".join(r))
        f.write("]\n")
        f.write("const ROCKS := {%s}\n" % ", ".join('Vector2i(%d, %d): "%s"' % (k[0], k[1], v)
                                                  for k, v in sorted(rocks.items(), key=lambda kv: (kv[0][1], kv[0][0]))))
    for y in range(N):                                       # the map with every face's cells
        print("".join(kind[(x, y)] if (x, y) in owner and G[y][x] != "~" else
                      ("=" if (x, y) in owner else G[y][x]) for x in range(N)))
    print(len(rocks), "pieces")
    for nm, (fr, ids) in zip("ABCD", (A, B, C, D)):
        ch = RR.chain(fr, ids)
        print(nm, ch[0], ch[-1], [c for c in ch if "steps" in c[0] or "corner_in" in c[0]][:3])


if __name__ == "__main__":
    main()
