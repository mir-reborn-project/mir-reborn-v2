#!/usr/bin/env python3
"""T174: the rock kit laid along the land's steps (province_base.py STEPS), in place of the `^` cubes. gen_world.py calls it.

  trace()   the steps' foot lines, read off the benches S: each a line of grid corners, the high side on its left
  lay()     a chain of kit pieces (render_rocks.py JOINS) along each: the cheapest path through the pieces near the line,
            with a cost for a piece beside itself, a random liking per place, and a few low lengths where the crest dips
  level()   the land made to fit: every tile by a face at exactly its foot's or its lip's height, the free ends eased out
  dress()   fallen rock at the foot, standing rock and bedrock behind the lip, outcrops on the open ground

A corner (cx, cy) is the north-west corner of tile (cx, cy), so a face whose first low row is y has cy = y. A line runs
from screen-left to right: along +x (a face looking south, "x") or -y (a face looking east, "y").
"""
import collections, heapq, math, random

import numpy as np

import render_rocks as RR

LOW, TIER = RR.H0, RR.H_TALL           # 2.66 and 5.32 m
STRIP = 3.6                            # tiles each side of a line held at its lip's or its foot's height
EASE = 15                              # tiles over which the land beyond comes back to its own height
BAND = 2.6                             # how far a chain may wander from its step's line
JOINT_M = 0.022                        # the most two neighbours' feet may differ (1 px: no seam at the join)
X_ONLY = {"run_x2", "run_x4", "back_x4", "fwd_x4", "pitch_x4", "step_down", "step_up"}
Y_ONLY = {"run_y2", "run_y4", "fwd_y4", "back_y4", "pitch_y4", "step_down_y", "step_up_y"}
TURN = {"corner_out": "xy", "wide_out": "xy", "corner_in": "yx", "wide_in": "yx"}
FALLS = {("fall", 5): "tall_fall_x5", ("fall", 3): "tall_fall_x3", ("rapids", 5): "rapids_x5"}      # T192: by kind and width
KINDS = {**{k: "xx" for k in X_ONLY}, **{k: "yy" for k in Y_ONLY}, **TURN}
ORDER = sorted(KINDS)                   # (a set's own order changes from run to run)
LIKE = {"run_x4": 0.3, "run_y4": 0.3, "run_x2": 1.6, "run_y2": 1.6, "corner_out": 1.2, "corner_in": 1.2, "wide_out": 0.6,
        "wide_in": 0.6, "back_x4": 0.4, "fwd_x4": 0.4, "fwd_y4": 0.4, "back_y4": 0.5, "pitch_x4": 0.6, "pitch_y4": 0.6}


def pid_of(base, tall):
    return base if base.startswith("step_") or not tall else "tall_" + base


def shape(base):
    """A piece's line in its own frame, as points (its corner square)."""
    if base in RR.PITCH:
        return RR.PITCH[base][0]
    a, b = RR.JOINS[base]
    if base in ("corner_out", "corner_in"):
        return [a, (b[0], a[1]) if base == "corner_out" else (a[0], b[1]), b]
    if base == "end_l":
        return [(-.5, .5), b]
    if base == "end_r":
        return [a, (.5, -.5)]
    return [a, b]


FEET = {}


def front_cells(pid):
    """The cells of a piece's footprint in front of its face (fallen rock, a buttress), from its frame."""
    if pid not in FEET:
        import town
        w, d, mask, ox, oy = town.rock_feet()[pid]
        one = [[(pid, (0, 0), shape(RR.base_of(pid)))]]
        sd = Side([[(p, f, [(a + 20, b + 20) for a, b in pts]) for p, f, pts in one[0]]], 40, 40, 12)
        FEET[pid] = [(ox + k % w, oy + k // w) for k, c in enumerate(mask) if c == "#" and not sd.hi[20 + oy + k // w, 20 + ox + k % w]]
    return FEET[pid]


def trace(S, solid):
    """[dict(pts, tall, lo, hi)]: every line where the land drops 2 m or more to the south or east; solid(x, y) says a tile
    can hold a face (not a road, not water). Bits less than 3 tiles apart at one level are one line."""
    HT, W = S.shape
    kind = lambda d: "tall" if d > 4.6 else "low" if 2.2 < d < 3.2 else None
    nxt = {}
    for y in range(HT):
        for x in range(2, W - 2):
            if not solid(x, y):
                continue
            for a, b, s, e in ((0, 1, (x, y + 1), (x + 1, y + 1)), (1, 0, (x + 1, y + 1), (x + 1, y))):
                if y + b < HT and solid(x + a, y + b):
                    lo, d = float(S[y + b, x + a]), float(S[y, x] - S[y + b, x + a])
                    if kind(d):
                        nxt.setdefault((s, kind(d), round(lo / 1.33)), {})[e] = 1
    # one line is one height of face over one level: where either changes (a low step running into a tall one) lines meet
    whole = collections.defaultdict(dict)
    for (s, k, l), es in nxt.items():
        for e in es:
            whole[(k, l)].setdefault(s, []).append(e)
    out = []
    for (k, l), g in whole.items():
        heads = sorted(set(g) - {e for v in g.values() for e in v}, key=lambda p: (p[1], p[0]))
        for h in heads:
            path = [h]
            while path[-1] in g and g[path[-1]]:
                c = g[path[-1]]
                if len(path) > 1:
                    d = (path[-1][0] - path[-2][0], path[-1][1] - path[-2][1])
                    c.sort(key=lambda q: (q[0] - path[-1][0], q[1] - path[-1][1]) != d)
                path.append(c.pop(0))
            out.append(dict(path=path, lo=round(l / 2) * LOW, tall=k == "tall"))
    merged = True
    while merged:                                           # (the bank of a burn cut a bit out of it)
        merged = False
        for a in out:
            b = next((b for b in out if b is not a and b["tall"] == a["tall"] and b["lo"] == a["lo"]
                      and 0 < math.dist(a["path"][-1], b["path"][0]) < 3.2 and b["path"][0][0] >= a["path"][-1][0]
                      and b["path"][0][1] <= a["path"][-1][1]), None)
            if b:
                (ax, ay), (bx, by) = a["path"][-1], b["path"][0]
                a["path"] += ([(x, ay) for x in range(ax + 1, bx + 1)] + [(bx, y) for y in range(ay - 1, by - 1, -1)])[:-1] + b["path"]
                out.remove(b)
                merged = True
                break
    return sorted((t for t in out if len(t["path"]) > 3), key=lambda t: (t["path"][0][1], t["path"][0][0]))


def lay(line, bar_, start, end, dips, seed, joints=()):
    """[(id, frame, points)] along a line. start, end: "join" (exactly there: a river's shoulder, the map's edge, another
    face) or "free" (an end piece). barred(x, y): no face, nor the tile in front of it, here. dips: distances along the line
    where the crest should be low, [(from, to)]. joints: the other chains' joins, which no join may stand under or over."""
    rng = random.Random(seed)
    ref = line["path"]
    under = lambda p: any(abs((p[0] - p[1]) - (q[0] - q[1])) < 1 and math.dist(p, q) < 17 for q in joints)
    first, goal = ref[0], ref[-1]
    near = {}

    def dev(p):                                             # (tiles from the line, how far along it)
        if p not in near:
            i = min(range(len(ref)), key=lambda k: (ref[k][0] - p[0]) ** 2 + (ref[k][1] - p[1]) ** 2)
            near[p] = (math.dist(ref[i], p), i)
        return near[p]
    noise = {}
    like = lambda p, b: noise.setdefault((p, b), rng.uniform(0, 2.4))
    ok = {}

    def fits(base, f):
        if (base, f) not in ok:
            good, pts = True, [(f[0] + a, f[1] + b) for a, b in shape(base)]
            by_join = [q for q, k in ((first, start), (goal, end)) if k == "join"]      # (a fall's pool, another face)
            barred = lambda x, y: bar_(x, y) and not any(max(abs(x - q[0]), abs(y - q[1])) <= 4 for q in by_join)
            for a, b in front_cells(pid_of(base, line["tall"])):
                good &= not barred(f[0] + a, f[1] + b)
            for (ax, ay), (bx, by) in zip(pts, pts[1:]):
                n = max(1, int(max(abs(bx - ax), abs(by - ay))))
                for k in range(n):
                    t = (k + 0.5) / n
                    px, py = ax + (bx - ax) * t, ay + (by - ay) * t
                    died = base == "end_r" and k == n - 1 or base == "end_l" and k == 0      # (its free half dies into the bank)
                    for q in ((px + .5, py + .5), (px + 1.2, py + 1.2)) + (() if died else ((px - .5, py - .5),)):
                        good &= not barred(int(round(q[0])), int(round(q[1])))
            ok[(base, f)] = good
        return ok[(base, f)]
    tall = line["tall"]
    d0, d1 = ("x" if ref[1][0] > ref[0][0] else "y"), ("x" if ref[-1][0] > ref[-2][0] else "y")
    heap, best, n_ = [], {}, 0
    if start != "free":                                     # "join": exactly there; "loose": a tile or two about it
        for dx in ((0,) if start == "join" else (0, -1, 1)):
            for dy in ((0,) if start == "join" else (0, -1, 1)):
                n_ += 1
                heap.append((0.7 * (abs(dx) + abs(dy)), n_, ((first[0] + dx, first[1] + dy), d0, tall, "")))
    else:                                                   # an end_l: its free end within 3 tiles of the line's own
        for dx in range(-3, 4):
            for dy in range(-2, 3):
                p = (first[0] + dx, first[1] + dy)
                f = (p[0], p[1] - 1)
                if fits("end_l", f):
                    n_ += 1
                    heap.append((0.8 * math.hypot(dx, dy) + rng.random(), n_, ((p[0] + 2, p[1]), "x", tall, "end_l")))
    heapq.heapify(heap)
    came = {}
    for c, _, s in heap:
        best[s] = c
    done = None
    while heap:
        c, _, s = heapq.heappop(heap)
        if c > best[s] + 1e-9:
            continue
        p, d, hi, last = s
        there = p == goal or (end == "loose" and max(abs(p[0] - goal[0]), abs(p[1] - goal[1])) <= 1)
        if last == "END" or (end != "free" and there and d == d1 and hi == tall and last):
            done = s
            break
        steps = [k for k in ORDER if KINDS[k][0] == d]
        if end == "free" and d == "y" and hi == tall and math.dist(p, goal) <= 4.5 and last != "end_l":
            f = (p[0] - 1, p[1] - 2)
            if fits("end_r", f):
                q = ((p[0], p[1] - 2), "y", hi, "END")
                nc = c + 1.2 * math.dist(q[0], goal)
                if nc < best.get(q, 1e9):
                    best[q], came[q] = nc, (s, "end_r", f)
                    n_ += 1
                    heapq.heappush(heap, (nc, n_, q))
        for b in steps:
            down, up = b.startswith("step_down"), b.startswith("step_up")
            if (down or up) and (not tall or hi != down):
                continue
            (la, lb), (ra, rb) = RR.JOINS[b]
            f = (int(p[0] - .5 - la), int(p[1] - .5 - lb))
            e = (int(f[0] + ra + .5), int(f[1] + rb + .5))
            dv, i = dev(e)
            lim = BAND if end == "free" or math.dist(e, goal) > 6 else BAND + 0.5
            if dv > lim or not fits(b, f):
                continue
            h2 = False if down else True if up else hi
            size = abs(e[0] - p[0]) + abs(e[1] - p[1])
            nc = c + 0.25 * size * (LIKE.get(b, 0.5) + like(p, b)) + 0.16 * dv * dv
            if b == last:
                nc += 2.6
            elif {b[:3], last[:3]} == {"run"}:
                nc += 1.2
            if tall:                                        # the crest's waves
                want = any(a_ <= i <= b_ for a_, b_ in dips)
                nc += size * (0.0 if want != h2 else 1.5 if want else 6.0)
            nc += 0.9 * under(e)
            q = (e, KINDS[b][1], h2, b)
            if nc < best.get(q, 1e9) - 1e-9:
                best[q], came[q] = nc, (s, b, f)
                n_ += 1
                heapq.heappush(heap, (nc, n_, q))
    if done is None:
        return None
    out, s = [], done
    while s in came:
        s0, b, f = came[s]
        out.append((pid_of(b, tall if b.startswith("end") else s0[2]), f, [(f[0] + a, f[1] + q) for a, q in shape(b)]))
        s = s0
    if start == "free":
        p = s[0]
        f = (p[0] - 2, p[1] - 1)
        out.append((pid_of("end_l", tall), f, [(f[0] + a, f[1] + q) for a, q in shape("end_l")]))
    return out[::-1]


def vary(chain, seed):
    """Each piece with its variant, `id:n`: never the one its neighbour, or the last piece of its kind, wears."""
    rng, last, out = random.Random(seed), {}, []
    for pid, f, pts in chain:
        n = RR.nvariants(RR.base_of(pid), pid.startswith("tall_")) if RR.base_of(pid) not in ("end_l", "end_r") else 1
        pick = [k for k in range(n) if k != last.get(pid)] or [0]
        last[pid] = rng.choice(pick)
        out.append(("%s:%d" % (pid, last[pid]) if n > 1 else pid, f, pts))
    return out


class Side:
    """Where every tile lies by the chains: d (tiles to the nearest face), hi (behind it), and which piece."""

    def __init__(self, chains, W, HT, reach):
        self.d = np.full((HT, W), 99.0)
        self.hi = np.zeros((HT, W), bool)
        self.piece = np.full((HT, W, 2), -1, int)
        self.along = np.zeros((HT, W))                      # 0-1 along the piece
        perp = np.zeros((HT, W))
        for ci, ch in enumerate(chains):
            for pi, (_pid, _f, pts) in enumerate(ch):
                total = sum(math.dist(a, b) for a, b in zip(pts, pts[1:]))
                run = 0.0
                for (ax, ay), (bx, by) in zip(pts, pts[1:]):
                    L = math.dist((ax, ay), (bx, by))
                    x0, x1 = max(0, int(min(ax, bx) - reach)), min(W, int(max(ax, bx) + reach) + 2)
                    y0, y1 = max(0, int(min(ay, by) - reach)), min(HT, int(max(ay, by) + reach) + 2)
                    if x0 >= x1 or y0 >= y1:
                        continue
                    X, Y = np.meshgrid(np.arange(x0, x1), np.arange(y0, y1))
                    ux, uy = (bx - ax) / L, (by - ay) / L
                    t = np.clip((X - ax) * ux + (Y - ay) * uy, 0, L)
                    dd = np.hypot(X - ax - t * ux, Y - ay - t * uy)
                    cr = ux * (Y - ay) - uy * (X - ax)       # under 0: the high side
                    box = (slice(y0, y1), slice(x0, x1))
                    old, op = self.d[box], perp[box]
                    m = (dd < old - 1e-6) | ((np.abs(dd - old) <= 1e-6) & (np.abs(cr) > op))
                    old[m], op[m] = dd[m], np.abs(cr)[m]
                    self.hi[box][m] = (cr < 0)[m]
                    self.piece[box][m] = (ci, pi)
                    self.along[box][m] = ((run + t) / total)[m]
                    run += L


def lips(pid, u):
    """A piece's lip over its foot, metres, at u (0-1 along it)."""
    p = pid.split(":")[0]
    if p.startswith("step_"):
        a, b = RR.CLIFFS[p]["drop"]                         # tiles along it: tall before a, low after b (a step up the other way)
        k = min(1.0, max(0.0, (u * 4 - a) / (b - a)))
        return TIER - (TIER - LOW) * k
    return TIER if p.startswith("tall_") else LOW


def level(S, B, chains, lows, dry, still, soft=(), hold=(), falls=()):
    """(the land's new height over the old S + B, the tiles set exactly, the pieces' feet): S the benches, B the ground under
    them; `lows` each chain's bench below; soft: lines too short for a face, eased into slopes; hold: ((x, y), B), a foot's ground by a corner; dry: tiles that may move; still: tiles that keep their own height (roads, the town)."""
    HT, W = S.shape
    sd = Side(chains, W, HT, EASE + 2)
    under, over = np.full((HT, W), 99.0), np.full((HT, W), -99.0)      # the benches follow the faces as laid, not the lines they
    for ci, ch in enumerate(chains):                        # were traced from: below each no higher than its foot, behind it no lower
        one, top_ = Side([ch], W, HT, 7), TIER if any(p[0].startswith("tall_") for p in ch) else LOW     # than its lip
        past = ((one.piece[..., 1] == 0) & (one.along == 0)) | ((one.piece[..., 1] == len(ch) - 1) & (one.along == 1))
        m = (one.d < 6) & ~past
        under[m & ~one.hi] = np.minimum(under[m & ~one.hi], lows[ci])
        over[m & one.hi] = np.maximum(over[m & one.hi], lows[ci] + top_)
    S = np.where(dry & ~still, np.minimum(np.maximum(S, over), under), S)
    foot = []
    for ci, ch in enumerate(chains):                        # each piece's foot: the ground's own height there, evened out
        b = []
        for pid, f, pts in ch:
            v = [B[min(HT - 1, max(0, int(round(y + 1)))), min(W - 1, max(0, int(round(x + 1))))] for x, y in pts]
            b.append(float(np.mean(v)))
        r = JOINT_M
        up = [min(b[j] + r * abs(i - j) for j in range(len(b))) for i in range(len(b))]
        dn = [max(b[j] - r * abs(i - j) for j in range(len(b))) for i in range(len(b))]
        ft = [(p + q) / 2 for p, q in zip(up, dn)]
        for (x, y), h in hold:
            at = [i for i, p in enumerate(ch) if min(math.dist(q, (x - .5, y - .5)) for q in p[2]) < 1]
            ft = [min(max(v, h - r * min(abs(i - j) for j in at)), h + r * min(abs(i - j) for j in at)) for i, v in enumerate(ft)] if at else ft
        foot.append(ft)
    where = {f: (ci, pi) for ci, ch in enumerate(chains) for pi, (_pid, f, _p) in enumerate(ch)}
    seen = {}
    for w in sorted(falls, key=lambda w: -w["foot"]):       # T192: from the sea up: a fall's pool stands over the next one's lip; the
        ci, j = where[(w["x"][0] - 1, w["foot"] - 1)]        # mill's at its pond's level ("at": the foot it must have)
        h = w.get("at", foot[ci][j] + lows[ci])
        if w["river"] in seen:
            y, lip = seen[w["river"]]
            h = max(h, lip + 0.01 * (y - w["foot"]))
        h -= lows[ci]
        foot[ci] = [min(max(v, h - JOINT_M * abs(i - j)), h + JOINT_M * abs(i - j)) for i, v in enumerate(foot[ci])]
        seen[w["river"]] = (w["foot"], h + lows[ci] + w["drop"])
    new, exact = S + B, np.zeros((HT, W), bool)
    move = np.zeros((HT, W))
    for y, x in zip(*np.nonzero(sd.d < EASE)):
        ci, pi = sd.piece[y, x]
        if not dry[y, x]:
            continue
        d, base = sd.d[y, x], foot[ci][pi]
        pid = chains[ci][pi][0]
        end_ = RR.base_of(pid.split(":")[0]) in ("end_l", "end_r", "rapids_end_x5")
        k = 1.0 if d <= STRIP else 1 - _ss(STRIP, EASE, d)
        move[y, x] = k * (base - B[y, x])
        if d <= STRIP and not still[y, x]:
            u = sd.along[y, x]
            off = (end_ and ((u < 0.5) if "end_l" in pid else (u > (0.5 if "end_r" in pid else 0.85))))
            tall = TIER if any(p[0].startswith("tall_") for p in chains[ci]) else LOW
            lip = lips(pid, u)
            if sd.hi[y, x]:
                lip = min(tall, lip + (0.0 if d < 1.6 else 0.62 * (d - 1.6)))
            s = lows[ci] + (lip if sd.hi[y, x] else 0.0)
            if not off:
                new[y, x] = s + base
                exact[y, x] = True
                move[y, x] = 0.0
    dips = [(ci, pi) for ci, ch in enumerate(chains) for pi, p in enumerate(ch) if RR.base_of(p[0].split(":")[0]).startswith("step_")
            or (not p[0].startswith("tall_") and any(q[0].startswith("tall_") for q in ch))]
    for y, x in zip(*np.nonzero((sd.d > STRIP) & (sd.d < 7.5) & sd.hi)):      # behind a dip the turf climbs back to the bench
        ci, pi = sd.piece[y, x]
        if (ci, pi) in dips and dry[y, x] and not still[y, x]:
            want = lows[ci] + min(TIER, lips(chains[ci][pi][0], sd.along[y, x]) + 0.62 * (sd.d[y, x] - 1.6))
            move[y, x] += min(0.0, want - S[y, x])
    new = np.where(exact, new, new + move)
    # round a free end the land eases from the face's two levels to its own
    free = np.zeros((HT, W), bool)
    for ch in chains:
        for pid, f, pts in (ch[0], ch[-1]):
            if RR.base_of(pid.split(":")[0]) in ("end_l", "end_r", "rapids_end_x5"):
                q = pts[0] if "end_l" in pid else pts[-1]
                X, Y = np.meshgrid(np.arange(W), np.arange(HT))
                free |= np.hypot(X - q[0], Y - q[1]) < 8
    for t in soft:
        for p in t["path"]:
            free[max(0, p[1] - 6):p[1] + 6, max(0, p[0] - 6):p[0] + 6] = True
    for y, x in zip(*np.nonzero((sd.d > 1.3) & dry)):       # and round any drop that has no face
        if y + 1 < HT and x + 1 < W and new[y, x] - min(new[y + 1, x], new[y, x + 1]) > CLIFF and dry[y + 1, x] and dry[y, x + 1]:
            free[max(0, y - 4):y + 5, max(0, x - 4):x + 5] = True
    free &= dry & ~exact & ~still
    ys, xs = np.nonzero(free)
    for _ in range(120):
        n = np.pad(new, 1, mode="edge")
        new[ys, xs] = 0.25 * (n[ys, xs + 1] + n[ys + 2, xs + 1] + n[ys + 1, xs] + n[ys + 1, xs + 2])
    return new, exact, foot, sd


def rivers(BASE, H, chains, lows, foot, wet, pond):
    """T192: H (changed in place): each river's water bent to meet its falls: over the lip at the bench's height less the piece's
    CUT, the pool CUT under its foot, between them its own fall. pond: {(x, y): metres}, water whose level is the mill's."""
    import falls as FL
    at = {(f[0], f[1]): (lows[ci] + foot[ci][pi], pid) for ci, ch in enumerate(chains) for pi, (pid, f, _p) in enumerate(ch) if "fall_x" in pid or "rapids" in pid}
    names = {r["name"]: k for k, r in __import__("province_base").RIVERS.items()}
    HT, W = BASE["water"].shape
    out = []
    for key in names.values():
        inf = BASE["info"][key]
        mine = [w for w in BASE["falls"] if names[w["river"]] == key]
        bed, idx = inf["bed"].astype(float), inf["idx"]
        n = len(bed)
        cells = [(int(x), int(y)) for y, x in zip(*np.nonzero(inf["wet"])) if wet[y, x]]
        sure = {}                                           # sample -> (its level above it, below it)
        for w in mine:
            h, pid = at[(w["x"][0] - 1, w["foot"] - 1)]
            cut, tall = FL.CUT[RR.base_of(pid.split(":")[0])], pid.startswith("tall")
            up = [idx[w["foot"] - 1, x] for x in range(w["x"][0], w["x"][1] + 1)]
            down = [idx[w["foot"], x] for x in range(w["x"][0], w["x"][1] + 1)]
            sure[(max(up) + min(down)) // 2] = (h + (TIER if tall else LOW) - cut, h - cut)
        cuts = sorted(sure)

        def sample(x, y):
            k = int(idx[y, x])
            for c, w in zip(cuts, sorted(mine, key=lambda w: w["foot"])):      # which side of a lip is its row's, not its sample's
                if abs(y - w["foot"]) <= 3 and w["x"][0] - 3 <= x <= w["x"][1] + 3:
                    k = min(k, c) if y < w["foot"] else max(k, c + 1)
            return k
        old = {}
        for x, y in cells:
            old.setdefault(sample(x, y), []).append(H[y, x])
        old, lev = {k: float(np.mean(v)) for k, v in old.items()}, np.zeros(n)
        ends = [0] + cuts + [n - 1]
        for a, b in zip(ends, ends[1:]):                    # each reach: its own fall, its two ends moved to meet the pieces
            seg = np.arange(a + (a in sure), b + 1)
            ya = sure[a][1] if a in sure else None
            yb = sure[b][0] if b in sure else None
            ks = [k for k in sorted(old) if seg[0] <= k <= seg[-1]]             # (its own side of each lip only: a pool's level
            lev[seg] = np.interp(seg, ks, [old[k] for k in ks])                 # read into the lip lifted the whole river over it)
            q = np.minimum.accumulate(lev[seg])
            u = (seg - seg[0]) / max(1, len(seg) - 1)
            da = ya - q[0] if ya is not None else 0.0
            db = yb - q[-1] if yb is not None else 0.0
            if ya is None or yb is None:                    # (a spring's or the sea's end stays: the change dies out over 24 tiles)
                far = np.clip(np.abs(seg - (seg[-1] if ya is None else seg[0])) / 48.0, 0, 1)
                q = q + (db if ya is None else da) * (1 - far * far * (3 - 2 * far))
                if ya is None and yb is None:
                    continue
            else:
                q = q + da * (1 - u) + db * u
            q = np.minimum.accumulate(q) if yb is None else np.maximum.accumulate(q[::-1])[::-1]
            if ya is not None:
                q = np.minimum(q, ya)
            lev[seg] = q
        for x, y in cells:
            H[y, x] = pond.get((x, y), lev[sample(x, y)])
        for c, w in zip(cuts, sorted(mine, key=lambda w: w["foot"])):         # the written heights are the pieces' own
            for y, want in ((w["foot"] - 1, sure[c][0]), (w["foot"], sure[c][1])):
                got = [H[y, x] for x in range(w["x"][0], w["x"][1] + 1) if wet[y, x] and (x, y) not in pond]
                assert not got or max(abs(g - want) for g in got) < 0.12, ("T192: water off its piece", w, y, want, got)
        out += [(w["river"], w["foot"], [round(v, 2) for v in sure[c]]) for c, w in zip(cuts, sorted(mine, key=lambda w: w["foot"]))]
    return out


def _ss(a, b, t):
    t = min(1.0, max(0.0, (t - a) / (b - a)))
    return t * t * (3 - 2 * t)


def walk_to(p, q):
    """Grid corners from p to q: along x, then up y (or back down it)."""
    sx, sy = (1 if q[0] >= p[0] else -1), (1 if q[1] >= p[1] else -1)
    return [(x, p[1]) for x in range(p[0], q[0], sx)] + [(q[0], y) for y in range(p[1], q[1], sy)] + [q]


def plan(S, falls, barred, pins=()):
    """(chains, their benches' levels below, the lines no chain fits): every step of S laid. barred(x, y): roads, water, what
    already stands. falls: province_base.py's; the two chains by one end a tile from its water, for T192's piece."""
    HT, W = S.shape
    lines = trace(S, lambda x, y: not barred(x, y))
    for t in lines:
        t["ends"] = ["free", "free"]
    gaps = []
    for w in falls:                                         # (its left bank's end, its right bank's start)
        (x0, x1), y, tall = w["x"], w["foot"], w["drop"] > 4
        lo = round(float(S[y, x0]) / 1.33)                  # (T192: a line of this fall's own bench: two tiers lie 5 tiles apart)
        gaps += [((x0 - 1, y), 1, tall, lo), ((x1 + 2, y), 0, tall, lo)]
        for t in list(lines):                               # a line traced on over the water is two
            i = [k for k, p in enumerate(t["path"]) if x0 - 1 <= p[0] <= x1 + 2 and abs(p[1] - y) <= 3]
            if i and t["tall"] == tall and round(t["lo"] / 1.33) == lo:
                lines.remove(t)
                lines += [dict(t, path=q, ends=["free", "free"]) for q in (t["path"][:i[0] + 1], t["path"][i[-1]:]) if len(q) > 1]
    for g, e, tall, lo in gaps:
        near = [t for t in lines if t["tall"] == tall and round(t["lo"] / 1.33) == lo and math.dist(t["path"][-e], g) < 5.5 and
                (t["path"][-1][0] - g[0]) * (1 - 2 * e) + (t["path"][0][0] - g[0]) * (1 - 2 * e) >= 0]
        t = min(near, key=lambda t: math.dist(t["path"][-e], g)) if near else None
        keep = [p for p in t["path"] if (p[0] < g[0] if e else p[0] > g[0])] if t else []
        if t and len(keep) < 5:
            lines.remove(t)
        if len(keep) >= 5:
            t["path"] = keep + walk_to(keep[-1], g)[1:] if e else walk_to(g, keep[0])[:-1] + keep
        else:                                               # a bank too soft for a face of its own: a short one, turning in
            lo = float(S[g[1], g[0]])
            t = dict(path=walk_to((g[0] - 5, g[1]), g) if e else walk_to(g, (g[0] + 2, g[1])) + [(g[0] + 2, g[1] - k) for k in (1, 2, 3)],
                     lo=round(lo / LOW) * LOW, tall=tall, ends=["free", "free"])
            lines.append(t)
        t["ends"][e] = "join"
    for q in pins:                                          # a corner a line must pass by exactly: two chains, joined there
        t = min(lines, key=lambda t: min(math.dist(p, q) for p in t["path"]))
        i = t["path"].index(q)
        lines.remove(t)
        lines += [dict(t, path=t["path"][:i + 1], ends=[t["ends"][0], "join"]), dict(t, path=t["path"][i:], ends=["join", t["ends"][1]])]
    on = collections.Counter(p for t in lines for p in t["path"])
    chains, lows, left, joints = [], [], [], []
    for n, t in enumerate(sorted(lines, key=lambda t: (t["path"][0][1], t["path"][0][0]))):
        ref = t["path"]
        for e in (0, -1):
            p = ref[e]
            if t["ends"][e] == "free" and (p[0] <= 3 or p[0] >= W - 3 or p[1] <= 1 or on[p] > 1):
                t["ends"][e] = "loose"
        rng, dips, i = random.Random(7000 + n), [], 0
        while t["tall"]:                                    # where the crest dips: room behind it, no road, no water
            i += rng.randint(8, 19)
            k = rng.randint(8, 13)
            if i + k + 7 > len(ref):
                break
            deep = [(ref[j][0] - 1 - a, ref[j][1] - 1 - a) for j in range(i, i + k) for a in range(6)]
            if all(x < 0 or y < 0 or (not barred(x, y) and abs(S[y, x] - t["lo"] - TIER) < 0.3) for x, y in deep):
                dips.append((i, i + k))
                i += k
        short = len(ref) < 10 and t["ends"] == ["free", "free"] and any(
            u is not t and min(math.dist(ref[len(ref) // 2], q) for q in u["path"]) < 7 for u in lines)
        ch = None if short else next((c for d in (dips, []) for s in range(3) for c in [lay(t, barred, *t["ends"], d, 100 * n + s, joints)] if c), None)
        if ch is None:
            left.append(t)
            continue
        chains.append(vary(ch, n))
        joints += [(int(p[2][0][0] + .5), int(p[2][0][1] + .5)) for p in ch[1:]]
        lows.append(t["lo"])
    worn = {}
    for w in falls:                                         # T192: each fall's piece in its gap, one chain with both its banks, so
        (x0, x1), y = w["x"], w["foot"]                     # all three stand at one height
        a, b = (x0 - 1.5, y - .5), (x1 + 1.5, y - .5)
        L = next((i for i, c in enumerate(chains) if math.dist(c[-1][2][-1], a) < .1), None)
        Rt = next((i for i, c in enumerate(chains) if math.dist(c[0][2][0], b) < .1), None)
        w["banks"] = (L is not None, Rt is not None)
        pid = FALLS[(w["kind"], x1 - x0 + 3)] if Rt is not None else "rapids_end_x5"
        assert L is not None and (Rt is not None or w["kind"] == "rapids"), ("no rock beside a fall", w)
        n = worn[pid] = worn.get(pid, -1) + 1               # (the looks by turns: never one above itself)
        one = [("%s:%d" % (pid, n % RR.nvariants(RR.base_of(pid), True)), (x0 - 1, y - 1), [a, b])]
        low = lows[L] if L is not None else lows[Rt] if Rt is not None else round(float(S[y, x0]) / LOW) * LOW
        new = (chains[L] if L is not None else []) + one + (chains[Rt] if Rt is not None else [])
        for i in sorted({i for i in (L, Rt) if i is not None}, reverse=True):
            del chains[i], lows[i]
        chains.append(new)
        lows.append(low)
    return chains, lows, left


def dress(chains, sd, free, H, seed=174):
    """[(id, its top-left tile)]: free(x, y) says a tile is dry, open, off the roads. sd: level()'s Side."""
    rng = random.Random(seed)
    HT, W = sd.d.shape
    taken, out = set(), []
    alike = lambda name, x, y: any(o == name and math.dist(at, (x, y)) < 16 for o, at in out)      # (no piece in sight of its twin)

    def put(pid, x, y, hi, lo_d, hi_d, gap=1):
        w, d = RR.CRAGS[pid]["size"] if pid in RR.CRAGS else {"boulder_a": (3, 1), "boulder_b": (2, 3)}[pid]
        cells = [(x + a, y + b) for a in range(w) for b in range(d)]
        if not all(1 < u < W - 2 and 0 < v < HT - 1 and free(u, v) and sd.hi[v, u] == hi and lo_d <= sd.d[v, u] <= hi_d for u, v in cells):
            return False
        if any((u + a, v + b) in taken for u, v in cells for a in range(-gap, gap + 1) for b in range(-gap, gap + 1)):
            return False
        ring = [H[v, u] for v in range(y - 1, y + d + 1) for u in range(x - 1, x + w + 1)]        # level ground only
        ring = [h for h in ring if abs(h - H[y + (d - 1) // 2, x + (w - 1) // 2]) < CLIFF]
        if max(ring) - min(ring) > 0.2:
            return False
        n = RR.nvariants(pid) if not pid.startswith("boulder") else 1
        names = [q for q in (["%s:%d" % (pid, k) for k in range(n)] if n > 1 else [pid]) if not alike(q, x, y)]
        if not names:
            return False
        taken.update(cells)
        out.append((rng.choice(names), (x, y)))
        return True
    for ch in chains:
        groups, i = set(), rng.randint(1, 4)                # the crests: a group of two or three pieces, then a bare length
        while i < len(ch):
            n = rng.randint(2, 3)
            groups.update(range(i, i + n))
            i += n + rng.randint(3, 6)
        for i, (pid, f, pts) in enumerate(ch):
            base = RR.base_of(pid.split(":")[0])
            (ax, ay), (bx, by) = [(int(p[0] + .5), int(p[1] + .5)) for p in (pts[0], pts[-1])]
            along_y = base in Y_ONLY or base == "end_r"
            bend = base in TURN or base.startswith(("pitch", "end"))
            if i in groups:                                 # standing rock behind the lip
                for _ in range(4):
                    k = rng.choice(["crest_x4", "crest_x4", "crest_a"] if not along_y else ["crest_y4", "crest_y4", "crest_a"])
                    x = rng.randint(min(ax, bx) - 1, max(ax, bx) - 1) - (3 if along_y else 0)
                    y = rng.randint(min(ay, by) - 1, max(ay, by)) - (0 if along_y else 3)
                    if put(k, x, y, True, 1.0, 5.0):
                        break
            elif rng.random() < 0.5:                        # bedrock level with the turf, to walk on
                for _ in range(4):
                    k = rng.choice(["shelf_a", "shelf_y4" if along_y else "shelf_x4"])
                    if put(k, rng.randint(min(ax, bx) - 3, max(ax, bx) - 1) - (2 if along_y else 0),
                           rng.randint(min(ay, by) - 2, max(ay, by)) - (0 if along_y else 3), True, 1.0, 5.5):
                        break
            if rng.random() < (0.85 if bend else 0.5):      # fallen rock at the foot, thicker below a turn
                for _ in range(6):
                    k = rng.choice(["talus_a", "talus_y4" if along_y else "talus_x4", "talus_a" if bend else "talus_x4"])
                    if put(k, rng.randint(min(ax, bx) - 1, max(ax, bx)), rng.randint(min(ay, by) - 1, max(ay, by) + 1), False, 0.4, 3.1):
                        break
            for _ in range(2 if bend else 1):               # stones rolled further out
                if rng.random() < (0.55 if bend else 0.3):
                    k = rng.choice(["outcrop_a", "outcrop_a", "outcrop_b", "outcrop_d", "boulder_a", "outcrop_c"])
                    put(k, rng.randint(min(ax, bx), max(ax, bx) + 5), rng.randint(min(ay, by), max(ay, by) + 5), False, 2.0, 7.0)
            if rng.random() < 0.16:                         # and an outcrop back from the edge, never alone
                x, y = rng.randint(min(ax, bx) - 9, max(ax, bx) - 5), rng.randint(min(ay, by) - 9, max(ay, by) - 5)
                if put(rng.choice(["crag_a", "crag_b", "outcrop_d", "crest_a"]), x, y, True, 5.0, 12.0, 2):
                    for _ in range(2):
                        put(rng.choice(["outcrop_a", "outcrop_b", "outcrop_c"]), x + rng.randint(-3, 5), y + rng.randint(-3, 5), True, 5.0, 14.0)
    return out, taken


def outcrops(spots, free, taken, seed=175):
    """Crags on the flat ground in twos and threes about each of `spots` ((x, y), the biggest piece), open ground between."""
    rng, out = random.Random(seed), []

    def put(pid, x, y, gap):
        w, d = RR.CRAGS[pid]["size"]
        w, d = max(w, FOOT(pid)[0]), max(d, FOOT(pid)[1])
        cells = [(x + a, y + b) for a in range(w) for b in range(d)]
        if not all(free(u + a, v + b) for u, v in cells for a in (-1, 0, 1) for b in (-1, 0, 1)) or \
                any((u + a, v + b) in taken for u, v in cells for a in range(-gap, gap + 1) for b in range(-gap, gap + 1)):
            return False
        taken.update(cells)
        out.append((pid, (x, y)))
        return True
    for (cx, cy), big in spots:
        for _ in range(60):
            if put(big, cx + rng.randint(-3, 3), cy + rng.randint(-3, 3), 2):
                x, y = out[-1][1]
                for k in rng.sample(["outcrop_d", "outcrop_c", "outcrop_b", "crag_a", "outcrop_a"], rng.randint(2, 3)):
                    for _ in range(20):
                        if put(k, x + rng.randint(-4, 8), y + rng.randint(-4, 8), 1):
                            break
                break
    return out


def FOOT(pid):
    import town
    return town.rock_feet()[pid]


TURF, SCATTER = ".%-*_", "TPb!{j"       # grounds a face may cross, and the props that make way for it
EDGE = 2                                # the map's rim of `^` (T175's)
CLIFF = 1.6                             # elevation.gd's: two tiles further apart than this are two levels, cut, not folded


def install(big, BASE, BH, own, keep, behind, hold, pond=None):
    """The scarps laid into the game's rows `big` (changed in place: the inland `^` and the scree about them go back to turf,
    scree is laid at the new feet, trees by a face go). own: tiles of the rock already standing; keep: tiles whose height
    stays (the town, the mill, the mouths); behind: those a face may cross all the same (the ground behind a mouth's hill,
    whose pieces stand on a flat pad); hold: {corner: B}, where a line must
    pass by exactly, its foot on that ground. Returns dict: H, exact, rocks {tile: [(id, its foot in cm or -1)]}, boxes of the
    pieces that need a flat pad, solid, sd, chains, left."""
    PH, W = len(big), len(big[0])
    down = lambda A: np.vstack([A, np.repeat(A[-1:], max(0, PH - A.shape[0]), axis=0)])[:PH]
    S, road = down(BASE["S"]), down(BASE["road"]).copy()
    B = BH - S
    for y in range(8, PH - 8):                              # a barrow on a step's very lip would break the face: further back
        for x in range(8, W - 8):
            if big[y][x] == "z" and big[y][x - 1] != "z" and big[y - 1][x] != "z" and not keep[y, x] and np.ptp(S[y - 2:y + 6, x - 2:x + 6]) > 2:
                w, d = 2 if big[y][x + 1] == "z" else 1, 2 if big[y + 1][x] == "z" else 1
                spot = next(((x - i, y - j) for r in range(3, 8) for i, j in ((r, r), (0, r), (r, 0)) if np.ptp(S[y - j - 2:y - j + 6, x - i - 2:x - i + 6]) < 0.3
                             and all(big[v][u] in TURF + "$" + SCATTER and not road[v, u] and not keep[v, u] for v in range(y - j - 1, y - j + d + 1) for u in range(x - i - 1, x - i + w + 1)
                                     if not (x <= u < x + w and y <= v < y + d))), None)
                if spot:
                    for v in range(d):
                        for u in range(w):
                            big[y + v][x + u] = big[y + v][x - 1] if big[y + v][x - 1] in TURF else "-"
                    for v in range(d):
                        for u in range(w):
                            big[spot[1] + v][spot[0] + u] = "z"
    R = np.array([list(r) for r in big])
    wet = np.isin(R, list("~+"))
    near = lambda A, r: np.array([[A[max(0, y - r):y + r + 1, max(0, x - r):x + r + 1].any() for x in range(W)] for y in range(PH)])
    firm = ~np.isin(R, list(TURF + SCATTER + "&$^'},~+"))   # a barrow, a shrine, the tower: with a tile round each
    bar = near(np.isin(R, list("mzf>?<A")), 2) | firm | wet | road | ((own | keep) & ~behind)
    keep = (keep & ~behind) | near(firm, 1)
    barred = lambda x, y: 0 <= x < W and 0 <= y < PH and bool(bar[y, x])
    chains, lows, left = plan(S, BASE["falls"], barred, list(hold))
    pond = pond or {}
    for w in BASE["falls"]:
        lv = [pond[(x, w["foot"])] for x in range(w["x"][0], w["x"][1] + 1) if (x, w["foot"]) in pond]
        if lv:
            import falls as FL
            w["at"] = float(np.mean(lv)) + FL.CUT["fall_x%d" % (w["x"][1] - w["x"][0] + 3)]
    H, exact, foot, sd = level(S, B, chains, lows, ~wet, road | keep, left, list(hold.items()), BASE["falls"])
    lev = rivers(BASE, H, chains, lows, foot, wet, pond)
    inside = np.zeros((PH, W), bool)
    inside[EDGE:PH - EDGE, EDGE:W - EDGE] = True
    cube = (R == "^") & inside
    gone = cube | ((R == "$") & near(cube, 3) & inside) | (np.isin(R, list(SCATTER)) & (sd.d < 2.4))
    rng = np.random.default_rng(174)
    rag = rng.random((PH, W))
    bend = np.zeros((PH, W), bool)
    for y, x in zip(*np.nonzero(sd.d < 4)):
        b = RR.base_of(chains[sd.piece[y, x, 0]][sd.piece[y, x, 1]][0].split(":")[0])
        bend[y, x] = b in TURN or b.startswith("pitch")

    def turf(todo):                                         # from its rim inward, each side of a face from its own side
        todo = set(todo)
        for strict in (True, False):
            while todo:
                done = {}
                for x, y in todo:
                    n = [big[v][u] for v in range(max(0, y - 1), min(PH, y + 2)) for u in range(max(0, x - 1), min(W, x + 2))
                         if (u, v) not in todo and big[v][u] in TURF and (not strict or sd.hi[v, u] == sd.hi[y, x] or sd.d[y, x] > 3)]
                    if n:
                        done[(x, y)] = max(TURF, key=n.count)
                if not done:
                    break
                for (x, y), c in done.items():
                    big[y][x] = c
                todo -= set(done)
        for x, y in todo:
            big[y][x] = "-"
    turf({(int(x), int(y)) for y, x in zip(*np.nonzero(gone))})
    apart = near(road | wet, 1)
    for y, x in zip(*np.nonzero((sd.d < 3.2) & ~sd.hi & ~apart & ~own & ~keep & inside)):     # scree at the feet, ragged
        if big[y][x] in TURF + "&" and sd.d[y, x] < 0.8 + (1.9 if bend[y, x] else 1.1) * rag[y, x]:
            big[y][x] = "$"
    R = np.array([list(r) for r in big])
    clear = np.isin(R, list(TURF + "$" + SCATTER)) & ~near(road | wet | own | keep, 1) & inside
    clear &= ~near(~np.isin(R, list(TURF + "$&,^" + SCATTER)), 1)
    free = lambda x, y: 0 <= x < W and 0 <= y < PH and bool(clear[y, x])
    dressed, taken = dress(chains, sd, free, H)
    for y, x in zip(*np.nonzero((sd.d < 7) | (np.hypot(*np.gradient(H)) > 0.22))):
        clear[y, x] = False
    spots, pick = [], random.Random(1740)                   # crags on the heath's flat ground, a screen or more apart
    for _ in range(6000):
        x, y = pick.randint(8, W - 9), pick.randint(5, 172)
        if len(spots) < 18 and big[y][x] in "-%*" and all(math.dist(q, (x, y)) > 23 for q, _k in spots) and \
                clear[y - 3:y + 5, x - 3:x + 5].all():
            spots.append(((x, y), pick.choice(["crag_f", "crag_e", "crag_d", "crag_c", "crag_b", "crag_d", "crag_e"])))
    dressed += outcrops(spots, free, taken)
    rocks, boxes, solid = collections.defaultdict(list), [], set()
    lip = np.zeros((PH, W), bool)
    for a, b in ((0, 1), (1, 0), (1, 1)):
        lip[:PH - b, :W - a] |= H[:PH - b, :W - a] - H[b:, a:] > CLIFF
    for ci, ch in enumerate(chains):
        for pi, (pid, f, _pts) in enumerate(ch):
            w, d, mask, ox, oy = FOOT(pid.split(":")[0])[:5]
            at, h = (f[0] + ox, f[1] + oy), lows[ci] + foot[ci][pi]
            rocks[at].append((pid, int(round(h * 100))))
            for y in range(max(0, at[1] - 1), min(PH, at[1] + d + 1)):      # world.gd place_rocks' rule
                for x in range(max(0, at[0] - 1), min(W, at[0] + w + 1)):
                    k = (y - at[1]) * w + x - at[0]
                    ins = at[0] <= x < at[0] + w and at[1] <= y < at[1] + d
                    if lip[y, x] or (ins and mask[k] == "#" and H[y, x] < h + CLIFF):
                        solid.add((x, y))
    faces, props = set(solid), set()
    for pid, at in dressed:
        w, d, mask = FOOT(pid.split(":")[0])[:3]
        rocks[at].append((pid, -1))
        boxes.append((pid, (at[0], at[1], at[0] + w - 1, at[1] + d - 1)))
        solid |= {(at[0] + k % w, at[1] + k // w) for k, c in enumerate(mask) if c == "#"}
        props |= {(x, y) for y in range(at[1] - 1, at[1] + d + 1) for x in range(at[0] - 1, at[0] + w + 1) if big[y][x] in SCATTER}
    turf(props)
    return dict(H=H, exact=exact, rocks=rocks, boxes=boxes, solid=solid, faces=faces, sd=sd, chains=chains, left=left, lip=lip, rivers=lev)
