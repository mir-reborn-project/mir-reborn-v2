#!/usr/bin/env python3
"""locate.py <shot> <px> <py> [<px> <py> ...]: the map tile whose GROUND is under each pixel of a shot, and what is on it.
   locate.py --tile <x> <y>: the shots that show a tile and where."""
import glob, json, os, sys
S = os.environ.get("WORK", "/tmp/seam_sweep")
D = json.load(open(sorted(glob.glob(S + "/*/lift_%s.json" % os.environ.get("MAP", "saltmere")))[0]))
W, H, L, R = D["w"], D["h"], D["lift"], D["rows"]
shots = {}
for p in sorted(glob.glob(S + "/*/shots.txt")):
    if os.path.exists(p):
        for l in open(p):
            a = l.split(); shots[a[1]] = (float(a[4]), float(a[5]), float(a[6]), int(a[2]), int(a[3]))
def pos(x, y): return (x - y) * 48.0, (x + y) * 32.0 - L[y][x]
def under(s, px, py):
    cx, cy, z, *_ = shots[s]; k = z * 1.5
    wx, wy = cx + (px - 960) / k, cy + (py - 540) / k
    best = None
    for y in range(H):
        x0 = wx / 48.0 + y
        for x in range(max(0, int(x0) - 1), min(W, int(x0) + 3)):
            sx, sy = pos(x, y); d = abs(sx - wx) / 48 + abs(sy - wy) / 32
            if best is None or d < best[0]: best = (d, x, y)
    return best
if __name__ == "__main__":
    if sys.argv[1] == "--tile":
        x, y = int(sys.argv[2]), int(sys.argv[3]); sx, sy = pos(x, y)
        for s, (cx, cy, z, *_ ) in sorted(shots.items()):
            px, py = 960 + (sx - cx) * z * 1.5, 540 + (sy - cy) * z * 1.5
            if 0 <= px < 1920 and 0 <= py < 1080: print(s, round(px), round(py))
    else:
        s = sys.argv[1].replace(".png", "")
        for i in range(2, len(sys.argv), 2):
            d, x, y = under(s, float(sys.argv[i]), float(sys.argv[i + 1]))
            print(f"{s} ({sys.argv[i]},{sys.argv[i+1]}) -> tile ({x}, {y}) char '{R[y][x]}' height {L[y][x]/48.1:.1f} m" + ("  (off the map)" if d > 1.5 else ""))
