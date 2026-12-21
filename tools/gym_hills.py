#!/usr/bin/env python3
"""gym_hills (owner request, 2026-12-04): real heights on the flat plane, a test (elevation.gd).

A north-Cornish coast with the land's own heights, no rock pieces: sea cliffs that rise and fall along the coast
(4-18 m) and sink to a beach in a cove; a valley that slopes down to the cove with a stream on its floor; the land
rolling up inland to a moor about 25-35 m up. In u = x - y (across the screen) and v = x + y (down the screen).
Rules elevation.gd needs: tiles beside the sea at 0 m (the water mesh is flat there), and no rise toward +x or +y
steeper than CAP_M a tile (a slope facing away from the camera steeper than that would fold over the ground behind it).

    python3 tools/gym_hills.py      # writes data/gym_hills.gd (ROWS, HEIGHTS, SHOTS)
Shots: tools/tests/hills_preview.gd.
"""
import math
import os
import random

N = 128
CAP_M = 0.6
ALPHA = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz-_"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "gym_hills.gd")
UC = 4                                   # the cove's and the valley's line (u)


def ss(a, b, t):
    t = min(1.0, max(0.0, (t - a) / (b - a)))
    return t * t * (3 - 2 * t)


def level(H, pads, fixed):
    """T161: every piece on a flat pad. pads: [(x0, y0, x1, y1, h)], each box and a tile round it set to h; fixed: cells
    that never move (the sea's edge, pads laid before). Then no fold again (a rise toward +x or +y of CAP_M a tile at
    most): land down-screen of a pad comes down to it, land up-screen of one too low for it is raised to it, as
    gym_blend's rock pads. Returns fixed with the new pads in it."""
    n = len(H)
    fixed = set(fixed)
    for x0, y0, x1, y1, h in pads:
        for y in range(max(0, y0 - 1), min(n, y1 + 2)):
            for x in range(max(0, x0 - 1), min(n, x1 + 2)):
                if (x, y) not in fixed:
                    H[y][x] = h
        fixed |= {(x, y) for y in range(max(0, y0 - 1), min(n, y1 + 2)) for x in range(max(0, x0 - 1), min(n, x1 + 2))}
    for y in range(n):
        for x in range(n):
            if (x, y) not in fixed:
                H[y][x] = min(H[y][x], (H[y - 1][x] + CAP_M) if y else 99.0, (H[y][x - 1] + CAP_M) if x else 99.0)
    for y in range(n - 1, -1, -1):
        for x in range(n - 1, -1, -1):
            if y and (x, y - 1) not in fixed:
                H[y - 1][x] = max(H[y - 1][x], H[y][x] - CAP_M)
            if x and (x - 1, y) not in fixed:
                H[y][x - 1] = max(H[y][x - 1], H[y][x] - CAP_M)
    return fixed


def uneven(H, boxes):
    """T161: [(box, metres)] for each (x0, y0, x1, y1) whose box and a tile round it are not flat (as world.gd warns)."""
    n, out = len(H), []
    for b in boxes:
        hs = [H[y][x] for y in range(max(0, b[1] - 1), min(n, b[3] + 2)) for x in range(max(0, b[0] - 1), min(n, b[2] + 2))]
        if max(hs) - min(hs) > 0.05:
            out.append((b, round(max(hs) - min(hs), 2)))
    return out


def coast_v(u):                          # the water line's v; the cove a notch whose walls face the camera
    return 206 + 5 * math.sin(u / 9.0) + 3 * math.sin(u / 4.1 + 1) - 28 * max(0.0, 1 - abs(u - UC) / 30.0)


def uc(v):                               # the valley's floor line, wandering
    return UC + 5 * math.sin(v / 21.0)


def terrain(u, v):
    d = coast_v(u) - v
    hc = (11 + 4 * math.sin(u / 14 + 0.5) + 3 * math.sin(u / 6.3)) * ss(4, 26, abs(u - UC))
    cliff = hc * ss(0.5, 4.0, d)
    rise = 18 * ss(10, 170, d) + 2.2 * math.sin(u / 15) * math.sin(v / 11) * ss(8, 30, d)
    land = cliff + rise
    floor = 0.06 * max(d, 0.0)
    k = max(ss(3, 21, abs(u - uc(v))), ss(120, 150, d))
    return floor + (land - floor) * k, d


def main():
    rnd = random.Random(7)
    H = [[0.0] * N for _ in range(N)]
    G = [["." for _ in range(N)] for _ in range(N)]
    D = [[0.0] * N for _ in range(N)]
    sea = set()
    for y in range(N):
        for x in range(N):
            u, v = x - y, x + y
            h, d = terrain(u, v)
            D[y][x] = d
            if d < 0:
                sea.add((x, y))
                G[y][x] = "~"
            else:
                H[y][x] = h
    for v in range(60, 230):                 # the stream down the valley's floor
        u = round(uc(v))
        if (u + v) % 2:
            u += 1
        x, y = (u + v) // 2, (v - u) // 2
        if 0 <= x < N and 0 <= y < N and 12 < D[y][x] < 112:
            G[y][x] = "~"
            if x + 1 < N and D[y][x + 1] > 12:
                G[y][x + 1] = "~"            # the step to the next diagonal: no gap between its tiles
    for y in range(N):                       # beside the sea: 0 m
        for x in range(N):
            if (x, y) not in sea and any((x + a, y + b) in sea for a in (-1, 0, 1) for b in (-1, 0, 1)):
                H[y][x] = 0.0
    for y in range(N):                       # no fold: a rise toward +x or +y of CAP_M a tile at most
        for x in range(N):
            lim = 99.0
            if y:
                lim = min(lim, H[y - 1][x] + CAP_M)
            if x:
                lim = min(lim, H[y][x - 1] + CAP_M)
            H[y][x] = min(H[y][x], lim)
    at = lambda x, y: H[min(max(y, 0), N - 1)][min(max(x, 0), N - 1)]
    for y in range(N):                       # ground by slope and place
        for x in range(N):
            if G[y][x] == "~":
                continue
            u, v, d = x - y, x + y, D[y][x]
            g = max(abs(at(x + 1, y) - at(x - 1, y)), abs(at(x, y + 1) - at(x, y - 1))) / 2
            if d < 7 and abs(u - UC) < 15:
                G[y][x] = "_"                # the cove's beach
            elif H[y][x] == 0.0:
                G[y][x] = "k" if max(at(x - 2, y), at(x, y - 2), at(x - 2, y - 2)) > 2.5 else "_"   # a cliff's foot
            elif g > 1.1:
                G[y][x] = "r"                # rock on the steep
            elif g > 0.45 and math.sin(x / 3.1 + math.sin(y / 4.3)) * math.sin(y / 2.7 + 1.3) > 0.35:
                G[y][x] = ","                # bare earth in patches on the slopes
    for v in range(50, 200):                 # the path up the valley, beside the stream
        u = round(uc(v)) - 2
        if (u + v) % 2:
            u -= 1
        x, y = (u + v) // 2, (v - u) // 2
        if 0 <= x < N and 0 <= y < N and G[y][x] in ".,":
            G[y][x] = ","
    trees, free = [], lambda x, y: 0 <= x < N and 0 <= y < N and G[y][x] in ".,"
    for _ in range(4000):                    # trees in the valley's shelter, bare tops
        x, y = rnd.randrange(N), rnd.randrange(N)
        u, v, d = x - y, x + y, D[y][x]
        if free(x, y) and 14 < d < 125 and 3 < abs(u - uc(v)) < 11 and all(math.hypot(x - a, y - b) >= 4 for a, b in trees):
            trees.append((x, y))
            G[y][x] = "T"
        if len(trees) >= 24:
            break
    for _ in range(25):                      # gorse and scrub on the open slopes
        for _t in range(200):
            x, y = rnd.randrange(N), rnd.randrange(N)
            if free(x, y) and D[y][x] > 8 and abs(x - y - uc(x + y)) > 14:
                G[y][x] = "b"
                break
    # T161: each tree and bush on a flat pad (its tile and one round it at its own height); the sea's edge stays 0 m
    props = [(x, y) for y in range(N) for x in range(N) if G[y][x] in "Tb"]
    edge = {(x, y) for y in range(N) for x in range(N) if H[y][x] == 0.0 and any(
        (x + a, y + b) in sea for a in (-1, 0, 1) for b in (-1, 0, 1))} | sea
    ring = lambda x, y: {(x + a, y + b) for a in (-1, 0, 1) for b in (-1, 0, 1)}
    taken = set(edge)
    for x, y in list(props):                 # one touching the sea's edge or another's pad goes (no flat pad there)
        if ring(x, y) & taken or not (0 < x < N - 1 and 0 < y < N - 1):
            props.remove((x, y))
            G[y][x] = "."
        else:
            taken |= ring(x, y)
    level(H, [(x, y, x, y, H[y][x]) for x, y in props], edge)
    bad = uneven(H, [(x, y, x, y) for x, y in props])
    print("props on pads: %d, not flat: %s" % (len(props), bad[:6]))
    def tile(u, v, ok="._,k"):               # the nearest free tile to (u, v)
        x0, y0 = round((u + v) / 2), round((v - u) / 2)
        return min(((x, y) for y in range(y0 - 6, y0 + 7) for x in range(x0 - 6, x0 + 7)
                    if 0 <= x < N and 0 <= y < N and G[y][x] in ok), key=lambda p: abs(p[0] - x0) + abs(p[1] - y0))
    s = tile(UC, coast_v(UC) - 3, "_")
    G[s[1]][s[0]] = "S"
    for p in (tile(-30, coast_v(-30) - 9), tile(UC + 12, 140), tile(10, 60)):
        G[p[1]][p[0]] = "G"                  # sentries for scale: the west cliff top, the valley's side, the moor
    shots = [("hills_all", tile(0, 128), 0.2), ("hills_cove", s, 0.45), ("hills_beach", s, 1.0),
             ("hills_valley", tile(uc(150) + 1, 150), 1.0), ("hills_side", tile(UC + 13, 120), 1.0),
             ("hills_cliffs", tile(-24, coast_v(-24) - 6), 0.5), ("hills_east", tile(30, coast_v(30) - 6), 0.5),
             ("hills_moor", tile(0, 60), 0.5), ("hills_edge", tile(44, 178), 0.5)]
    enc = lambda h: ALPHA[min(4095, int(round(h * 100))) // 64] + ALPHA[min(4095, int(round(h * 100))) % 64]
    with open(OUT, "w") as f:
        f.write("# Generated by tools/gym_hills.py (owner request, 2026-12-04): heights on the flat plane, a test.\n")
        f.write("const ROWS := [\n" + "".join('\t"%s",\n' % "".join(r) for r in G) + "]\n")
        f.write("const HEIGHTS := [\n" + "".join('\t"%s",\n' % "".join(enc(h) for h in r) for r in H) + "]\n")
        f.write("const SHOTS := [%s]\n" % ", ".join('["%s", Vector2i(%d, %d), %s]' % (n, p[0], p[1], z) for n, p, z in shots))
    top = max(max(r) for r in H)
    folds = sum(1 for y in range(N) for x in range(1, N) if H[y][x] - H[y][x - 1] > CAP_M + 1e-6)
    print("highest %.1f m, sea %d tiles, trees %d, folds %d, start %s" % (top, len(sea), len(trees), folds, s))
    for y in range(0, N, 4):
        print("".join(G[y][x] for x in range(0, N, 2)))


if __name__ == "__main__":
    main()
