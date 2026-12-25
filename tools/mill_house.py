"""T194: the mill's house after the owner's photograph (2026-12-25): the upper storey in unpainted boards, lapped on the sunlit gable face,
upright on the wheel's wall, silver-grey where the sun has them and rust-brown where the wet runs; split wooden shingles; a loft window;
a plank landing on brackets at a dark doorway. The stone storey, the door on the yard and the works (mill.py) are as they were.

  python3 tools/render_buildings.py --kit mill      timber_house() asks `clad`, `shingle_roof` and `landing` (preset `village_mill`)

One photo for all of it: Poly Haven's CC0 `brown_planks_03` (boards by the sea, 1 m), one of its planks on each board. A board is `plank`:
a strip with a face, two edges and two ends, carrying `tone` (its own colour) and `wet` (0-1, where water runs) for `silver`'s shader."""
import math

import numpy as np

# The game's sun turns a neutral grey tan (about 1.18, 1.09, 0.92 a channel at noon): these leave the boards silver in the game, not in the picture
WALL_RGB, ROOF_RGB = (1.24, 1.37, 1.61), (0.92, 1.07, 1.33)
PLANKS = [(0.012, 0.112), (0.135, 0.228), (0.245, 0.342), (0.362, 0.452), (0.468, 0.552), (0.572, 0.655), (0.672, 0.768), (0.785, 0.876), (0.896, 0.985)]
REAL = 1.6                                    # metres of board to a repeat of the photo: its planks are 0.11 m, ours ~0.2
LOFT = dict(u=0.35, up=0.75, w=0.42, h=0.52)  # the loft's window in the gable: off the middle, metres over the wall's top
LAND = dict(u=(-3.42, -1.32), out=1.0, door=(-2.8, -1.85), high=1.85, rail=0.92)   # the landing: metres along the yard's face, its doorway


def silver(RB, name, rough=0.9, rust=0.85, dark=0.6, moss=0.0, rgb=(1.0, 1.0, 1.0)):
    """The boards' material: the photo by `rgb` and each board's `tone`, then rust-brown and dark runs down the wall where `wet` is high."""
    import mill
    m = mill.paler(RB.mat_image(name, "silver", rough=rough), rgb)
    nt = m.node_tree
    new, link = nt.nodes.new, nt.links.new

    def attr(n):
        a = new("ShaderNodeAttribute")
        a.attribute_name = n
        return a

    def noise(scale, detail):
        """Noise stretched down the wall, so that what it masks runs as water does."""
        geo, mp, nz = new("ShaderNodeNewGeometry"), new("ShaderNodeMapping"), new("ShaderNodeTexNoise")
        mp.inputs["Scale"].default_value = scale
        nz.inputs["Scale"].default_value, nz.inputs["Detail"].default_value = 1.0, detail
        link(geo.outputs["Position"], mp.inputs["Vector"])
        link(mp.outputs["Vector"], nz.inputs["Vector"])
        return nz.outputs["Fac"]

    def madd(a, k, b):
        n = new("ShaderNodeMath")
        n.operation, n.inputs[1].default_value = "MULTIPLY_ADD", k
        link(a, n.inputs[0])
        if isinstance(b, float):
            n.inputs[2].default_value = b
        else:
            link(b, n.inputs[2])
        return n.outputs[0]
    tone = attr("tone")
    RB._mixcol(m, RB._ramp(nt, tone.outputs["Alpha"], 0.0, 1.0), tone.outputs["Color"], "MULTIPLY")
    w = attr("wet").outputs["Fac"]
    if rust:
        RB._mixcol(m, madd(RB._ramp(nt, madd(w, 0.5, noise((6.0, 6.0, 0.55), 5)), 0.62, 0.86), rust, 0.0), (1.0, 0.5, 0.25), "MULTIPLY")
    RB._mixcol(m, madd(RB._ramp(nt, madd(w, 0.4, noise((13.0, 13.0, 0.8), 4)), 0.7, 0.92), dark, 0.0), (0.34, 0.29, 0.25), "MULTIPLY")
    if moss:
        g = RB._ramp(nt, madd(w, 0.5, noise((3.2, 3.2, 3.2), 8)), 0.785, 0.96)             # in clumps toward the eave (owner: "more moss", then "Darker green, it looks like lichen"),
        k = new("ShaderNodeMath")                                                         # broken by a fine noise, the grain through it
        k.operation = "MULTIPLY"
        link(g, k.inputs[0])
        link(RB._ramp(nt, noise((21.0, 21.0, 21.0), 6), 0.24, 0.45), k.inputs[1])
        RB._mixcol(m, madd(k.outputs[0], moss, 0.0), (0.018, 0.031, 0.005))
    return m


class Boards:
    """Many planks in one mesh."""
    def __init__(self, seed):
        self.rng = np.random.default_rng(seed)
        self.V, self.F, self.UV, self.TONE, self.WET = [], [], [], [], []

    def shade(self, lo=0.78, hi=1.18, brown=0.12):
        """No two boards alike: lighter or darker, and some browner."""
        r = self.rng
        v, b = r.uniform(lo, hi), r.uniform(0.0, 0.05) if r.random() < 0.75 else r.uniform(0.3, 1.0) * brown
        return (v * (1 + b), v * (1 - 0.35 * b), v * (1 - 1.3 * b), 1.0)

    def plank(self, at, L, out, tone, wet=lambda p: 0.0, seg=0.35, under=0.03, ends=True, lip=0.0):
        """`at(f, t, h)`: the world point at f (0-1 along the board), t (0-1 across it), h over the wall; `out(f, t)` its face's height
        there; `wet(f)`; L its length in metres (the photo's grain runs along it); `lip` takes its t = 0 edge into the photo's dark joint."""
        r = self.rng
        n = max(1, int(math.ceil(L / seg)))
        a, b = PLANKS[r.integers(len(PLANKS))]
        if r.random() < 0.5:
            a, b = b, a
        a -= math.copysign(lip, b - a)
        v0 = r.uniform(0, 1)
        fs = [k / n for k in range(n + 1)]
        mid = at(0.5, 0.5, out(0.5, 0.5) - under)

        def quad(pts, uvs, wets):
            i = len(self.V)
            nrm = (pts[1] - pts[0]).cross(pts[2] - pts[0])
            c = (pts[0] + pts[1] + pts[2] + pts[3]) / 4
            self.V += pts
            self.UV += uvs
            self.TONE += [tone] * 4
            self.WET += wets
            self.F.append((i, i + 1, i + 2, i + 3) if nrm.dot(c - near(c)) > 0 else (i + 3, i + 2, i + 1, i))
        ax = at(1.0, 0.5, 0.0) - at(0.0, 0.5, 0.0)
        ax.normalize()
        near = lambda c: mid + ax * (c - mid).dot(ax) * 0.999
        P = {(k, t, top): at(f, t, out(f, t) - (0 if top else under)) for k, f in enumerate(fs) for t in (0, 1) for top in (0, 1)}
        uv = lambda k, t, e=0.0: (a + (b - a) * min(1.0, max(0.0, t + e)), v0 + fs[k] * L / REAL)
        for k in range(n):
            w0, w1 = wet(fs[k]), wet(fs[k + 1])
            quad([P[k, 0, 1], P[k, 1, 1], P[k + 1, 1, 1], P[k + 1, 0, 1]], [uv(k, 0), uv(k, 1), uv(k + 1, 1), uv(k + 1, 0)], [w0, w0, w1, w1])
            for t, e in ((0, 0.12), (1, -0.12)):
                quad([P[k, t, 0], P[k, t, 1], P[k + 1, t, 1], P[k + 1, t, 0]], [uv(k, t, e), uv(k, t), uv(k + 1, t), uv(k + 1, t, e)], [w0, w0, w1, w1])
        for k in ((0, n) if ends else ()):
            w = wet(fs[k])
            quad([P[k, 0, 0], P[k, 1, 0], P[k, 1, 1], P[k, 0, 1]], [uv(k, 0), uv(k, 1), uv(k, 1), uv(k, 0)], [w] * 4)

    def mesh(self, RB, name, mat):
        o = RB.mesh_from(name, self.V, self.F, mat, lambda i: self.UV[i])
        t = o.data.color_attributes.new("tone", "FLOAT_COLOR", "POINT")
        t.data.foreach_set("color", [c for q in self.TONE for c in q])
        w = o.data.attributes.new("wet", "FLOAT", "POINT")
        w.data.foreach_set("value", self.WET)
        return o


def openings(hw, STOREY, FLOOR_T, top):
    """What the boarding adds to the yard face's openings (a0, a1, z0, z1): the loft's window and the landing's doorway."""
    f = STOREY + FLOOR_T
    return dict(loft=(LOFT["u"] - LOFT["w"] / 2, LOFT["u"] + LOFT["w"] / 2, top + LOFT["up"], top + LOFT["up"] + LOFT["h"]),
                door=(LAND["door"][0], LAND["door"][1], f, f + LAND["high"]))


def clad(RB, at, hw, hd, z0, top, um, zr, tan, oy, ox, seed, wheel_v=1.85):
    """The boards of the upper storey and the gable. `at(side, a, n, z)` a point n out from a face; oy, ox the openings of each."""
    m = silver(RB, "wallboards", rgb=WALL_RGB)
    B = Boards(seed)
    r = B.rng
    base = 0.03                                                       # the boards stand off the studs' line: the warp is coarser behind

    def wet_y(a, z):
        w = 0.42 * max(0.0, 1 - (z - z0) / 1.3) + 0.35 * max(0.0, 1 - (hw - abs(a)) / 0.5) * max(0.0, 1 - (z - z0) / 3.0)
        for a0, a1, s0, s1 in oy:
            if a0 - 0.12 < a < a1 + 0.12 and z < s0:
                w += 0.75 * math.exp(-(s0 - z) / 0.7)
        return min(1.0, w)

    def wet_x(a, z):                                                  # the wheel's side: the spray, and the eaves' drip at the foot
        w = 0.4 + 0.35 * max(0.0, 1 - (z - z0) / 1.6) + 0.4 * math.exp(-((a - wheel_v) / 1.7) ** 2)
        for a0, a1, s0, s1 in ox:
            if a0 - 0.12 < a < a1 + 0.12 and z < s0:
                w += 0.4 * math.exp(-(s0 - z) / 0.7)
        return min(1.0, w)

    def span(z):
        """How far the gable runs at height z, to each side of its middle."""
        return hw + 0.02 if z <= top else max(0.0, (zr - 0.2 - z) / tan)
    # the yard's face: lapped boards, each course's foot out over the one below
    z = z0 - 0.02
    while z < zr - 0.35:
        e = r.uniform(0.165, 0.235)
        lap, tilt, ph = 0.03, r.normal(0, 0.004), r.uniform(0, 6.28)
        a, end = -span(z), span(z)
        first = True
        while a < end - 0.02:
            b = min(end, a + (r.uniform(0.5, 2.4) if first else r.uniform(1.5, 3.1)))
            if end - b < 0.45:
                b = end
            first = False
            tone, dz, bow = B.shade(), r.normal(0, 0.006), r.normal(0, 0.007)
            cuts = sorted({a, b, *[q for o in oy if o[2] < z + e and o[3] > z for q in o[:2] if a < q < b]})
            for c0, c1 in zip(cuts, cuts[1:]):
                lo, hi = z, z + e + lap
                for o in oy:
                    if o[0] - 1e-6 <= c0 and c1 <= o[1] + 1e-6 and o[2] < z + e and o[3] > z:      # the piece over or under an opening
                        lo, hi = (lo, o[2]) if o[2] > lo else (o[3], hi)
                        if o[2] <= z and o[3] >= z + e:
                            hi = lo
                if hi - lo < 0.025:
                    continue
                g0, g1 = (r.uniform(0.002, 0.007) if c0 == a and a > -end else 0.0), (r.uniform(0.002, 0.007) if c1 == b and b < end else 0.0)

                def board(f, t, h, c0=c0 + g0, c1=c1 - g1, lo=lo, hi=hi):
                    zz = lo + (hi - lo) * t
                    k0, k1 = (max(c0, -span(zz)) if c0 <= -end + 0.01 else c0), (min(c1, span(zz)) if c1 >= end - 0.01 else c1)
                    x = k0 + (k1 - k0) * f
                    return at("y", x, h, zz + dz + tilt * x + 0.005 * math.sin(1.1 * x + ph) + bow * math.sin(math.pi * f))
                out = lambda f, t, lo=lo, hi=hi: base + 0.055 - 0.046 * ((lo + (hi - lo) * t) - z) / (e + lap)
                B.plank(board, c1 - c0, out, tone, lambda f, c0=c0, c1=c1: wet_y(c0 + (c1 - c0) * f, z), seg=0.3, under=0.035, lip=0.02 if lo == z else 0.0)
            a = b
        z += e
    # the wheel's wall: upright boards from the eaves down over the beam, no two of a width, their feet uneven
    v = -hd - 0.02
    while v < hd + 0.02:
        w = min(r.uniform(0.17, 0.31), hd + 0.02 - v)
        if hd + 0.02 - v - w < 0.12:
            w = hd + 0.02 - v
        foot, head = z0 - 0.02 - abs(r.normal(0, 0.03)), top - 0.2           # up into the roof's deck, never through its shingles
        parts = [(foot, head)]
        for o in ox:
            if o[0] < v + w - 0.02 and o[1] > v + 0.02:
                parts = [(foot, o[2]), (o[3], head)]
        if len(parts) == 1 and r.random() < 0.22:                     # pieced: a shorter board over an older foot
            j = r.uniform(z0 + 0.5, z0 + 1.5)
            parts = [(foot, j), (j + 0.006, head)]
        for p0, p1 in parts:
            soak = r.uniform(0.55, 1.15)                              # some boards take the wet, some shed it
            tone, lift, lean, g = B.shade(0.85, 1.25), r.uniform(0.0, 0.012), r.normal(0, 0.006), r.uniform(0.003, 0.009)

            def upright(f, t, h, p0=p0, p1=p1, v=v, w=w, lean=lean, g=g):
                return at("x", v + g + (w - 2 * g) * t + lean * f, h, p0 + (p1 - p0) * f)
            B.plank(upright, p1 - p0, lambda f, t, lift=lift: base + 0.028 + lift, tone,
                    lambda f, p0=p0, p1=p1, v=v, w=w, soak=soak: soak * wet_x(v + w / 2, p0 + (p1 - p0) * f), seg=0.3)
        v += w
    B.mesh(RB, "wallboards", m)


def trim(RB, at, hw, hd, z0, top, mat, seed):
    """The boards that close the corners the camera sees, hewn, a little proud of the boarding."""
    r = np.random.default_rng(seed + 9)
    up = RB.Vector((0, 0, 1))
    for side, a, lo in (("y", -hw + 0.04, z0 - 0.06), ("y", hw - 0.02, z0 - 0.06), ("x", hd - 0.02, z0 - 0.06), ("x", -hd + 0.06, z0 - 0.06)):
        e = at(side, 1, 0, 0) - at(side, 0, 0, 0)
        RB.hewn("cornerboard", at(side, a, 0.08, lo), at(side, a, 0.08, top - (0.2 if side == "x" or a > 0 else 0.12)), e, 0.09, 0.035, mat, r, chamf=0.008, jit=0.004, worn=0.004, real=REAL)


def shingle_roof(RB, seed, ru0, ru1, um, rv0, rv1, zr, ze, pitch, eave, verge):
    """Split shingles in courses on the deck, bleached grey: each its own width, thickness and tone, its tail thick and a little lifted, the
    courses wandering; a few slipped, split short or gone (the course under them shows), moss at the eave; two ridge boards. Coordinates
    as board_roof(); `verge` the material of the boards along its two ends."""
    V3 = RB.Vector
    m = silver(RB, "shingles", rough=0.95, rust=0.0, dark=0.7, moss=0.92, rgb=ROOF_RGB)
    M = RB.TILE_M * math.sqrt(2)
    for sgn, ue in ((-1, ru0 - eave), (1, ru1 + eave)):
        B = Boards(seed + 300 + sgn)
        r = B.rng
        n = V3((sgn * math.sin(pitch), 0.0, math.cos(pitch)))
        up = V3((um - ue, 0.0, zr - ze))
        L = up.length
        up /= L
        pt = lambda s, v, h: RB.P2(V3((ue, v, ze)) + up * s + n * h, M)
        s, k = -0.06, 0
        while s < L - 0.1:
            g = r.uniform(0.155, 0.185)
            ph, amp = r.uniform(0, 6.28, 2), r.uniform(0.004, 0.012)
            v = rv0
            while v < rv1 - 0.01:
                w = min(r.uniform(0.09, 0.21), rv1 - v)
                if rv1 - v - w < 0.05:
                    w = rv1 - v
                x = r.random()
                drop = r.uniform(-0.012, 0.012) - (r.uniform(0.03, 0.08) if x < 0.02 else 0.0) + (r.uniform(0.03, 0.07) if x > 0.975 else 0.0)
                gone = 0.02 < x < 0.03 and k > 1
                if not gone:
                    s0 = s + drop + amp * math.sin(1.3 * v + ph[0]) + 0.5 * amp * math.sin(3.7 * v + ph[1])
                    s1 = min(L - 0.02, s0 + 2.3 * g)
                    thick, curl, lean, cant = r.uniform(0.016, 0.026), (r.uniform(0.01, 0.03) if r.random() < 0.08 else 0.0), r.normal(0, 0.006), r.normal(0, 0.006)
                    gap = r.uniform(0.002, 0.007)

                    def split(f, t, h, s0=s0, s1=s1, v=v, w=w, lean=lean, cant=cant, gap=gap):
                        return pt(s0 + (s1 - s0) * f + cant * (t - 0.5) * (1 - f), v + gap + (w - 2 * gap) * t + lean * f, h)
                    wet = max(0.0, 1 - s / (0.45 * L)) * 0.95
                    B.plank(split, s1 - s0, lambda f, t, thick=thick, curl=curl: 0.012 + (0.028 + thick + curl) * (1 - f) ** 1.3, B.shade(0.88, 1.13, 0.05),
                            lambda f, wet=wet: wet, seg=0.2, under=thick + 0.004)
                v += w
            s, k = s + g, k + 1
        for v0 in np.arange(rv0 - 0.04, rv1, 2.3):                                   # the ridge: a board a side, end to end
            v1 = min(rv1 + 0.04, v0 + 2.3)
            tone, wob = B.shade(0.8, 1.02), r.normal(0, 0.006)
            B.plank(lambda f, t, h, v0=v0, v1=v1, wob=wob: pt(L - 0.19 + (0.29 if sgn > 0 else 0.26) * t + wob * math.sin(3 * f), v0 + (v1 - v0) * f, h),
                    v1 - v0, lambda f, t: 0.075, tone, seg=0.4, under=0.03)
        B.mesh(RB, "shingles", m)
        for v in (rv1 + 0.012, rv0 - 0.012):                                          # a board along each verge, under the shingles' edge
            RB.hewn("verge", pt(-0.03, v, -0.05), pt(L + (0.05 if sgn > 0 else 0.0), v, -0.05), pt(0, 1, 0) - pt(0, 0, 0), 0.022, 0.085, verge, r,
                    chamf=0.008, jit=0.005, worn=0.004, real=REAL)


def landing(RB, at, z0, seed, wood):
    """A plank landing out over the stone, on brackets, a rail round it, at a dark open doorway into the upper floor."""
    r = np.random.default_rng(seed + 40)
    (u0, u1), N, H = LAND["u"], LAND["out"], LAND["rail"]
    A, O, Z = at("y", 1, 0, 0) - at("y", 0, 0, 0), at("y", 0, 1, 0) - at("y", 0, 0, 0), RB.Vector((0, 0, 1))
    kw = dict(chamf=0.012, jit=0.006, worn=0.006, real=REAL)
    beam = lambda p, q, e, w, h: RB.hewn("landbeam", at("y", *p), at("y", *q), e, w, h, wood, r, **kw)
    B = Boards(seed + 41)
    a = u0
    while a < u1 - 0.02:                                               # the deck: planks out from the wall, their ends uneven
        w = min(B.rng.uniform(0.17, 0.27), u1 - a)
        if u1 - a - w < 0.1:
            w = u1 - a
        n1, tone, h = N + B.rng.uniform(-0.02, 0.07), B.shade(0.8, 1.15), z0 + B.rng.uniform(-0.004, 0.008)
        B.plank(lambda f, t, q, a=a, w=w, n1=n1: at("y", a + 0.004 + (w - 0.008) * t, 0.03 + (n1 - 0.03) * f, q), n1, lambda f, t, h=h: h, tone,
                lambda f: 0.35 + 0.4 * f, under=0.045)
        a += w
    B.mesh(RB, "wallboards_landing", silver(RB, "landboards", rust=0.5, rgb=(1.1, 1.15, 1.25)))
    zb = z0 - 0.045
    beam((u0 - 0.05, N - 0.12, zb - 0.07), (u1 + 0.05, N - 0.12, zb - 0.07), Z, 0.07, 0.055)
    for u in (u0 + 0.12, (u0 + u1) / 2, u1 - 0.12):                    # each bracket: an arm out of the wall, a strut under it
        beam((u, -0.05, zb - 0.2), (u, N + 0.02, zb - 0.2), A, 0.055, 0.065)
        beam((u, 0.05, zb - 1.5), (u, N - 0.17, zb - 0.25), A, 0.062, 0.062)
    posts = [(u0 + 0.05, N - 0.05), ((u0 + u1) / 2, N - 0.05), (u1 - 0.05, N - 0.05)]
    for u, n in posts:
        beam((u, n, zb - 0.16), (u + r.normal(0, 0.012), n + r.normal(0, 0.012), z0 + H + 0.03), A, 0.042, 0.042)
    for h, t in ((H, 0.034), (0.5 * H, 0.026)):                        # the rail: round three sides, a second one under it
        beam((u0 - 0.03, N - 0.05, z0 + h), (u1 + 0.03, N - 0.05, z0 + h + r.normal(0, 0.012)), Z, t, 0.028)
        for u in (u0 + 0.05, u1 - 0.05):
            beam((u, 0.03, z0 + h), (u, N - 0.05, z0 + h), Z, t, 0.028)
