#!/usr/bin/env python3
"""gym_blend (owner request, 2026-12-04): the hills' heights (elevation.gd) with the rendered rock kit, a test.

gym_hills's land (the moor rolling down to the sea, a valley with a stream to a cove) whose sea cliffs are the kit's
shore faces instead of stretched ground: the west coast tall (5.32 m) stepping down to 2.66 m before the cove, the
cove's walls 2.66 m, the east coast 2.66 m with a flight down to the sea; above every face the land goes on rising by
the heights (a grass slope over a rock band, as the north coast's cliffs are), more on the headlands, none at the
valley. Inland: tors on the moor, outcrops on the valley's sides, one tall rock band with a flight on the slope west
of the valley. Every rendered piece stands on a pad: its footprint box and a tile round it flat at one height (the
kit's faces are drawn for flat ground: the height a face shows is the picture's, as on a flat map), blended into the
land over three tiles. u = x - y across the screen, v = x + y down it.

    python3 tools/gym_blend.py      # writes data/gym_blend.gd (ROWS, HEIGHTS, ROCKS, SHOTS)
Shots: GYM=gym_blend with tools/tests/hills_preview.gd.
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render_rocks as RR                       # chain() and JOINS only (no Blender needed)
from gym_cove import rock_feet, cycles, placed, simple_path, T, TS
from gym_hills import ss, ALPHA, CAP_M, level, uneven

N = 128
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "gym_blend.gd")
S = "shore_"
UC = 10                                         # the valley's line (u) where it meets the cove

# W: the west coast's tall cliffs, stepping down to 2.66 m, then the cove's west wall up to the beach
_W = [TS + "end_l"] + cycles(TS, [(4, 2), (2, 4), (4, 4)]) + \
     [TS + "run_x4", S + "step_down", S + "run_x2", S + "corner_out"] + [S + "run_y4"] * 3 + [S + "run_y2", S + "end_r"]
W = placed(_W, _W.index(S + "corner_out"), (93, 100))
# E: the cove's east wall from its free end at the beach down to the coast, then the east coast with a flight
_E = [S + "end_l", S + "run_x4", S + "run_x4", S + "run_x2", S + "corner_out", S + "run_y2", S + "corner_in",
      S + "steps", S + "corner_out", S + "run_y2", S + "end_r"]
E = ((100, 81), _E)
# the band: a tall land face with a flight, on the slope west of the valley
_BAND = [T + "end_l", T + "run_x2", T + "steps", T + "run_x4", T + "corner_out", T + "run_y2", T + "end_r"]
BAND = ((44, 76), _BAND)
# free pieces at (u, v): tors on the moor, outcrops on the valley's sides, boulders on the slopes and the beach
FREE = [(-22, 46, "crag_f"), (24, 40, "crag_e"), (-46, 70, "crag_d"), (44, 74, "crag_c"), (-8, 30, "outcrop_c"),
        (-14, 52, "outcrop_a"), (30, 50, "outcrop_b"), (48, 100, "crag_b"),
        (-42, 96, "outcrop_d"), (-46, 142, "crag_a"), (30, 112, "outcrop_c"), (26, 140, "crag_b"), (34, 92, "outcrop_a"),
        (-12, 152, "outcrop_b"), (-36, 160, "boulder_a"), (44, 156, "boulder_b"), (52, 120, "outcrop_d")]
CHAINS = (W, E, BAND)
# T161: a hamlet on the slope, each piece on the pad as the rocks are: the kit's shed (a building, 4x5), a barrow (a
# structure, 2x2) and a run of rock blocks; (dx, dy, w, d, char) from its top-left, found clear of every other piece
HAMLET = [(0, 0, 4, 5, "H"), (6, 3, 2, 2, "z"), (0, 8, 5, 1, "^")]
HAMLET_AT = (-14, 84)                           # (u, v) the search starts from


def uc(v):                                      # the valley's floor line, wandering
    return UC + 5 * math.sin(v / 21.0)


def hamlet_at(boxes):
    """T161: the hamlet's top-left tile nearest HAMLET_AT whose pieces stand 8 tiles clear of every other piece and 16
    of the valley's line, well up from the coast."""
    w = max(dx + bw for dx, dy, bw, bd, ch in HAMLET)
    d = max(dy + bd for dx, dy, bw, bd, ch in HAMLET)
    best = None
    for v in range(40, 160):
        for u in range(-60, 61):
            if (u + v) % 2:
                continue
            x, y = (u + v) // 2, (v - u) // 2
            if not (2 <= x and 2 <= y and x + w + 2 <= N and y + d + 2 <= N) or abs(x - y - uc(x + y)) < 16:
                continue
            if any(x - 8 < bx + bw and bx - 8 < x + w and y - 8 < by + bd and by - 8 < y + d for bx, by, bw, bd, g in boxes):
                continue
            k = abs(u - HAMLET_AT[0]) + abs(v - HAMLET_AT[1])
            if best is None or k < best[0]:
                best = (k, x, y)
    return best[1], best[2]


def main():
    feet = rock_feet()
    rnd = random.Random(7)
    G = [["." for _ in range(N)] for _ in range(N)]
    rocks, kind, boxes = {}, {}, []           # boxes: (x0, y0, w, d, group); group 0 shore (pad 0), else its own
    def put(pid, f, grp):
        w, d, mask, ox, oy = feet[pid]
        key = (f[0] + ox, f[1] + oy)
        if not (0 <= key[0] and 0 <= key[1] and key[0] + w <= N and key[1] + d <= N):
            print("OFF MAP", pid, f, key, w, d)
        rocks[key] = pid
        boxes.append((key[0], key[1], w, d, grp))
        for k, c in enumerate(mask):
            if c in "#s":
                kind[(key[0] + k % w, key[1] + k // w)] = c
    for gi, (frame, ids) in enumerate(CHAINS):
        for pid, f in RR.chain(frame, ids):
            put(pid, f, 0 if gi < 2 else 1)
    for i, (u, v, pid) in enumerate(FREE):
        put(pid, ((u + v) // 2, (v - u) // 2), 2 + i)
    hx, hy = hamlet_at(boxes)
    pieces = {}
    for k, (dx, dy, w, d, ch) in enumerate(HAMLET):
        boxes.append((hx + dx, hy + dy, w, d, 2 + len(FREE) + k))
        pieces[(hx + dx, hy + dy)] = (ch, w, d)
    print("hamlet at", (hx, hy))
    # the water line: the shore chains' base lines (u always grows along a chain), the cove's back straight between
    # them, run on level past both ends; a cell is sea when its v is past the line at its u
    line = []
    for frame, ids in (W, E):
        for pid, f in RR.chain(frame, ids):
            line += [(x - y, x + y) for x, y in simple_path(RR.base_of(pid), f)]
    line.sort()
    def lv(u):
        if u <= line[0][0]:
            return line[0][1]
        for (u0, v0), (u1, v1) in zip(line, line[1:]):
            if u0 <= u <= u1 and u1 > u0:
                return v0 + (v1 - v0) * (u - u0) / (u1 - u0)
        return line[-1][1]
    wtop, estart = RR.chain(*W)[-1][1], RR.chain(*E)[0][1]
    print("W", line[0], "top", (wtop[0] - wtop[1], wtop[0] + wtop[1]), "E start", (estart[0] - estart[1], estart[0] + estart[1]),
          "end", line[-1])
    H = [[0.0] * N for _ in range(N)]
    D = [[0.0] * N for _ in range(N)]
    sea = set()
    for y in range(N):
        for x in range(N):
            u, v = x - y, x + y
            d = lv(u) - v
            D[y][x] = d
            if d < 0:
                sea.add((x, y))
                G[y][x] = "~"
                continue
            head = (2 + 4 * (0.5 + 0.5 * math.sin(u / 13 + 0.4)) + 1.5 * math.sin(u / 5.7)) * ss(6, 24, abs(u - UC))
            land = head * ss(4, 16, d) * (1 - ss(40, 80, d)) + 18 * ss(10, 170, d) + 2.2 * math.sin(u / 15) * math.sin(v / 11) * ss(8, 30, d)
            floor = 0.06 * max(d, 0.0)
            k = max(ss(3, 21, abs(u - uc(v))), ss(120, 150, d))
            H[y][x] = floor + (land - floor) * k
    # the pads: the shore pieces' boxes and a tile round them at 0 m, the land rising from them over four tiles;
    # every other piece flat at the land's height at its box's centre, blended over three
    dist = [[99] * N for _ in range(N)]
    todo = []
    for x0, y0, w, d, grp in boxes:
        if grp == 0:
            for y in range(y0 - 1, y0 + d + 1):
                for x in range(x0 - 1, x0 + w + 1):
                    if 0 <= x < N and 0 <= y < N and dist[y][x]:
                        dist[y][x] = 0
                        todo.append((x, y))
    for c in sea:
        if dist[c[1]][c[0]]:
            dist[c[1]][c[0]] = 0
            todo.append(c)
    while todo:                                # Chebyshev distance from the shore pads and the sea
        nxt = []
        for x, y in todo:
            for a in (-1, 0, 1):
                for b in (-1, 0, 1):
                    if 0 <= x + a < N and 0 <= y + b < N and dist[y + b][x + a] > dist[y][x] + 1:
                        dist[y + b][x + a] = dist[y][x] + 1
                        nxt.append((x + a, y + b))
        todo = nxt
    reach_u = {}                               # how far up from the water line the shore pieces reach, by u
    for x0, y0, w, d, grp in boxes:
        if grp == 0:
            for y in range(y0 - 1, y0 + d + 1):
                for x in range(x0 - 1, x0 + w + 1):
                    reach_u[x - y] = max(reach_u.get(x - y, 0.0), lv(x - y) - (x + y))
    depth = lambda u: max([reach_u.get(u + a, 0.0) for a in range(-5, 6)] + [3.0])
    for y in range(N):
        for x in range(N):
            H[y][x] *= ss(depth(x - y), depth(x - y) + 12, D[y][x]) if dist[y][x] else 0.0
    groups = {}                                # pieces whose blends would meet share one pad (union by box)
    free_boxes = [b for b in boxes if b[4]]
    root = list(range(len(free_boxes)))
    def find(i):
        while root[i] != i:
            i = root[i]
        return i
    for i, a in enumerate(free_boxes):
        for j, b in enumerate(free_boxes[:i]):
            if a[0] - 7 < b[0] + b[2] and b[0] - 7 < a[0] + a[2] and a[1] - 7 < b[1] + b[3] and b[1] - 7 < a[1] + a[3]:
                root[find(i)] = find(j)
    for i, b in enumerate(free_boxes):
        groups.setdefault(find(i), []).append(b)
    pads = []
    for grp, bs in groups.items():
        x0 = min(b[0] for b in bs); y0 = min(b[1] for b in bs)
        x1 = max(b[0] + b[2] for b in bs) - 1; y1 = max(b[1] + b[3] for b in bs) - 1
        cells = [(x, y) for y in range(max(0, y0), min(N, y1 + 1)) for x in range(max(0, x0), min(N, x1 + 1))
                 if x + y >= x1 + y1 - 2]       # the box's front: the land in front of a piece never stands over it
        hp = sum(H[y][x] for x, y in cells) / len(cells)
        pads.append([x0, y0, x1, y1, hp, hp])
        for y in range(y0 - 11, y1 + 12):
            for x in range(x0 - 11, x1 + 12):
                if 0 <= x < N and 0 <= y < N:
                    e = max(x0 - x, x - x1, y0 - y, y - y1, 0)
                    H[y][x] += (hp - H[y][x]) * (1.0 - ss(1, 11, e))
    for pd in pads:                            # each pad flat again where another's blend reached it
        for y in range(max(0, pd[1] - 1), min(N, pd[3] + 2)):
            for x in range(max(0, pd[0] - 1), min(N, pd[2] + 2)):
                H[y][x] = pd[4]
    for y in range(N):                         # the shore pads stay at 0 m whatever blends reached them
        for x in range(N):
            if dist[y][x] == 0:
                H[y][x] = 0.0
    for v in range(40, 200):                   # the stream down the valley's floor, to the beach
        u = round(uc(v))
        if (u + v) % 2:
            u += 1
        x, y = (u + v) // 2, (v - u) // 2
        if 0 <= x < N and 0 <= y < N and 3 < D[y][x] < 140 and (x, y) not in kind:
            G[y][x] = "~"
            if x + 1 < N and D[y][x + 1] > 3 and (x + 1, y) not in kind:
                G[y][x + 1] = "~"
    for y in range(N):                         # beside the sea: 0 m
        for x in range(N):
            if (x, y) not in sea and any((x + a, y + b) in sea for a in (-1, 0, 1) for b in (-1, 0, 1)):
                H[y][x] = 0.0
    fixed = {(x, y) for y in range(N) for x in range(N) if dist[y][x] == 0}     # the shore pads and the sea's edge
    for pd in pads:
        fixed |= {(x, y) for y in range(max(0, pd[1] - 1), min(N, pd[3] + 2)) for x in range(max(0, pd[0] - 1), min(N, pd[2] + 2))}
    for y in range(N):                         # no fold: a rise toward +x or +y of CAP_M a tile at most; land down-screen
        for x in range(N):                     # of a pad comes down to it, a pad never moves
            if (x, y) not in fixed:
                H[y][x] = min(H[y][x], (H[y - 1][x] + CAP_M) if y else 99.0, (H[y][x - 1] + CAP_M) if x else 99.0)
    for y in range(N - 1, -1, -1):             # and land up-screen of a pad too low for it is raised to it
        for x in range(N - 1, -1, -1):
            if y and (x, y - 1) not in fixed:
                H[y - 1][x] = max(H[y - 1][x], H[y][x] - CAP_M)
            if x and (x - 1, y) not in fixed:
                H[y][x - 1] = max(H[y][x - 1], H[y][x] - CAP_M)
    worst = 0.0                                # every piece's box and the tile round it flat
    for x0, y0, w, d, grp in boxes:
        hs = [H[y][x] for y in range(max(0, y0 - 1), min(N, y0 + d + 1)) for x in range(max(0, x0 - 1), min(N, x0 + w + 1))]
        worst = max(worst, max(hs) - min(hs))
        if max(hs) - min(hs) > 0.05:
            print("UNEVEN", rocks.get((x0, y0), pieces.get((x0, y0))), (x0, y0), round(min(hs), 2), round(max(hs), 2))
    at = lambda x, y: H[min(max(y, 0), N - 1)][min(max(x, 0), N - 1)]
    for y in range(N):                         # ground by slope and place
        for x in range(N):
            if G[y][x] == "~":
                continue
            u, v, d = x - y, x + y, D[y][x]
            g = max(abs(at(x + 1, y) - at(x - 1, y)), abs(at(x, y + 1) - at(x, y - 1))) / 2
            if (d < 8 and abs(u - UC) < 12) or ((x, y) not in kind and any((x + a, y + b) in sea for a in (-1, 0, 1) for b in (-1, 0, 1))):
                G[y][x] = "_"                  # the cove's beach; sand at the salt water
            elif g > 1.1:
                G[y][x] = "r"
            elif g > 0.45 and math.sin(x / 3.1 + math.sin(y / 4.3)) * math.sin(y / 2.7 + 1.3) > 0.35:
                G[y][x] = ","
    for v in range(30, 200):                   # the path up the valley, beside the stream
        u = round(uc(v)) - 2
        if (u + v) % 2:
            u -= 1
        x, y = (u + v) // 2, (v - u) // 2
        if 0 <= x < N and 0 <= y < N and G[y][x] in "." and (x, y) not in kind:
            G[y][x] = ","
    for (x0, y0), (ch, w, d) in pieces.items():     # T161: the hamlet's pieces, over the grounds just laid
        for y in range(y0, y0 + d):
            for x in range(x0, x0 + w):
                G[y][x] = ch
                kind[(x, y)] = "#"
    boxed = set()
    for x0, y0, w, d, grp in boxes:
        boxed |= {(x, y) for y in range(y0 - 1, y0 + d + 1) for x in range(x0 - 1, x0 + w + 1)}
    free = lambda x, y: 0 <= x < N and 0 <= y < N and G[y][x] in ".," and (x, y) not in boxed
    trees = []
    for _ in range(6000):                      # trees in the valley's shelter, bare tops
        x, y = rnd.randrange(N), rnd.randrange(N)
        u, v, d = x - y, x + y, D[y][x]
        if free(x, y) and 10 < d < 120 and 3 < abs(u - uc(v)) < 11 and all(math.hypot(x - a, y - b) >= 4 for a, b in trees):
            trees.append((x, y))
            G[y][x] = "T"
        if len(trees) >= 22:
            break
    for _ in range(30):                        # gorse and scrub on the open slopes
        for _t in range(300):
            x, y = rnd.randrange(N), rnd.randrange(N)
            if free(x, y) and D[y][x] > 8 and abs(x - y - uc(x + y)) > 14:
                G[y][x] = "b"
                break
    # T161: each tree and bush on a flat pad as in gym_hills (one touching another pad or the sea's edge goes)
    props = [(x, y) for y in range(N) for x in range(N) if G[y][x] in "Tb"]
    ring = lambda x, y: {(x + a, y + b) for a in (-1, 0, 1) for b in (-1, 0, 1)}
    taken = set(fixed) | sea
    for x, y in list(props):
        if ring(x, y) & taken or not (0 < x < N - 1 and 0 < y < N - 1):
            props.remove((x, y))
            G[y][x] = "."
            trees = [t for t in trees if t != (x, y)]
        else:
            taken |= ring(x, y)
    level(H, [(x, y, x, y, H[y][x]) for x, y in props], fixed | sea)
    bad = uneven(H, [(b[0], b[1], b[0] + b[2] - 1, b[1] + b[3] - 1) for b in boxes] + [(x, y, x, y) for x, y in props])
    print("props on pads: %d; pieces not on a flat pad: %s" % (len(props), bad[:8]))
    def tile(u, v, ok="._,"):                  # the nearest free tile to (u, v)
        x0, y0 = round((u + v) / 2), round((v - u) / 2)
        return min(((x, y) for y in range(y0 - 8, y0 + 9) for x in range(x0 - 8, x0 + 9)
                    if 0 <= x < N and 0 <= y < N and G[y][x] in ok and (x, y) not in kind),
                   key=lambda p: abs(p[0] - x0) + abs(p[1] - y0))
    s = tile(UC, lv(UC) - 4, "_")
    G[s[1]][s[0]] = "S"
    for p in (tile(-40, lv(-40) - 12), tile(40, lv(40) - 10), tile(-26, 110), tile(0, 60)):
        G[p[1]][p[0]] = "G"                    # sentries for scale: both cliff tops, the band's top, the moor
    solid = {c for c, k in kind.items() if k == "#"}
    ok = lambda x, y: 0 <= x < N and 0 <= y < N and G[y][x] not in "~Tb" and (x, y) not in solid
    seen, todo = {s}, [s]
    while todo:
        cx, cy = todo.pop()
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                n = (cx + dx, cy + dy)
                if n not in seen and ok(*n) and (not (dx and dy) or (ok(cx + dx, cy) and ok(cx, cy + dy))):
                    seen.add(n); todo.append(n)
    reach = {nm: tile(u, v) in seen for nm, (u, v) in
             (("west cliff top", (-40, lv(-40) - 12)), ("east cliff top", (40, lv(40) - 10)),
              ("above the band", (-26, 104)), ("the moor", (0, 40)))}
    bx, by = BAND[0]
    shots = [("blend_all", tile(0, 120), 0.2), ("blend_cove", s, 0.45), ("blend_beach", s, 1.0),
             ("blend_west", tile(-36, lv(-36) - 14), 0.5), ("blend_east", tile(36, lv(36) - 12), 0.5),
             ("blend_band", tile(bx - by + 4, bx + by + 8), 1.0), ("blend_valley", tile(uc(130) + 2, 130), 0.5),
             ("blend_moor", tile(0, 52), 0.5), ("blend_edge", tile(44, 176), 0.5),
             ("blend_hamlet", tile(hx - hy + 1, hx + hy + 14), 1.0)]
    enc = lambda h: ALPHA[min(4095, int(round(h * 100))) // 64] + ALPHA[min(4095, int(round(h * 100))) % 64]
    with open(OUT, "w") as f:
        f.write("# Generated by tools/gym_blend.py (owner request, 2026-12-04): the hills' heights with the rock kit, a test.\n")
        f.write("const ROWS := [\n" + "".join('\t"%s",\n' % "".join(r) for r in G) + "]\n")
        f.write("const HEIGHTS := [\n" + "".join('\t"%s",\n' % "".join(enc(h) for h in r) for r in H) + "]\n")
        f.write("const ROCKS := {%s}\n" % ", ".join('Vector2i(%d, %d): "%s"' % (k[0], k[1], v)
                                                  for k, v in sorted(rocks.items(), key=lambda kv: (kv[0][1], kv[0][0]))))
        f.write("const KIT := {%s}\n" % ", ".join('Vector2i(%d, %d): "shed"' % k for k, p in pieces.items() if p[0] == "H"))
        f.write("const SHOTS := [%s]\n" % ", ".join('["%s", Vector2i(%d, %d), %s]' % (n, p[0], p[1], z) for n, p, z in shots))
    top = max(max(r) for r in H)
    folds = sum(1 for y in range(N) for x in range(1, N) if H[y][x] - H[y][x - 1] > CAP_M + 1e-6)
    print("highest %.1f m, sea %d, pieces %d, trees %d, folds %d, worst pad %.2f m, start %s" %
          (top, len(sea), len(rocks), len(trees), folds, worst, s))
    L = (-0.134, 0.693, 0.708)               # elevation.gd's shade, RELIEF 2.2: tiles in deep shade (k < 0.45)
    def k(x, y):
        dx, dy = (at(x + 1, y) - at(x - 1, y)) / 2.1, (at(x, y + 1) - at(x, y - 1)) / 2.1
        n = (-dx * 2.2, -dy * 2.2, 1.0)
        return sum(a * b for a, b in zip(n, L)) / math.sqrt(sum(c * c for c in n)) / L[2]
    near = {(x, y) for pd in pads for y in range(pd[1] - 12, pd[3] + 13) for x in range(pd[0] - 12, pd[2] + 13)}
    dark = [(x, y) for y in range(N) for x in range(N) if (x, y) not in sea and k(x, y) < 0.45]
    print("deep shade: %d land tiles, %d of them by a free pad" % (len(dark), sum(1 for c in dark if c in near)))
    print("reach", reach)
    if "-v" in sys.argv:
        for y in range(0, N, 2):
            print("".join(kind.get((x, y), G[y][x]) if G[y][x] != "~" else "~" for x in range(N)))


if __name__ == "__main__":
    main()
