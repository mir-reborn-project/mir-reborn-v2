"""Each class's own weapons and the one very rare find (T198, the second panel), beside hero_weapons.py and in the same space: `d` along
the weapon out of the fist, `e` toward the foe (the lower side in every picture), `u` through its thickness.

Built after the owner's six photographs (2026-12-27 and 28; reference only, never committed): the numbers are parts of the whole
weapon's length, butt 0, head 1, as T198's card lists them. Made bolder than the photographs where the game's size (48 px a metre)
would lose them: each builder says what.
"""
import math
import random

from mathutils import Vector, noise

from hero_weapons import _mix, P, loft, mesh, rod, smooth, stuff, turned, upright, wrap


# ------------------------------------------------------------------ shapes

def at(vals, t):
    """`vals` (numbers evenly spaced, or (t, value) pairs) at t, rounded between them."""
    if not isinstance(vals, (list, tuple)):
        return vals
    if not isinstance(vals[0], (list, tuple)):
        vals = [(i / (len(vals) - 1), v) for i, v in enumerate(vals)]
    if t <= vals[0][0]:
        return vals[0][1]
    for (a, x), (b, y) in zip(vals, vals[1:]):
        if t <= b:
            k = (t - a) / max(1e-9, b - a)
            k = k * k * (3 - 2 * k)
            return x + (y - x) * k
    return vals[-1][1]


def body(name, mat, line, radius, n=40, m=120, oval=1.0, skin=None, paint=None, caps=0.6, sharp=60):
    """A solid drawn through `line` (points), `radius(t)` thick in its plane and `oval` times that through u. `skin(p, t, a)` moves its
    surface out (m) and `paint(p, t, a)` gives (edge, green): what the material wears and stains. Its ends are rounded over `caps` radii."""
    pts = smooth(line, m + 1)
    rings, edge, green = [], [], []
    r0, r1 = at(radius, 0.0), at(radius, 1.0)
    run = sum((b - a).length for a, b in zip(pts, pts[1:]))
    for i, p in enumerate(pts):
        t = i / m
        way = (pts[min(i + 1, m)] - pts[max(i - 1, 0)]).normalized()
        side = Vector((0, way.z, -way.y)).normalized()          # toward e
        r = at(radius, t)
        for end, re in ((t, r0), (1 - t, r1)):                  # a rounded end
            k = end * run / max(1e-6, re * caps)
            if k < 1:
                r *= math.sqrt(max(0.004, 1 - (1 - k) ** 2))
        ring = []
        for j in range(n):
            a = 2 * math.pi * j / n
            out = side * math.cos(a) + Vector((math.sin(a) * at(oval, t), 0, 0))
            q = p + out * r
            if skin:
                q = q + out * skin(q, t, a) * min(1.0, r / max(1e-6, at(radius, t)))
            ring.append(q)
            e, g = paint(q, t, a) if paint else (0.0, 0.0)
            edge.append(e)
            green.append(g)
        rings.append(ring)
    v, f = loft(rings)
    return mesh(name, v, f, mat, edge, green, sharp=sharp)


def blob(name, mat, c, size, skin=None, paint=None, n=40, m=26, square=1.0, sharp=70):
    """A lump round `c`, `size` its half (u, e, d); `square` under 1 flattens its sides."""
    f = lambda x: math.copysign(abs(x) ** square, x)
    rings, edge, green = [], [], []
    for i in range(m + 1):
        b = math.pi * (0.02 + 0.96 * i / m)
        ring = []
        for j in range(n):
            a = 2 * math.pi * j / n
            w = Vector((f(math.sin(b) * math.sin(a)), f(math.sin(b) * math.cos(a)), f(-math.cos(b))))
            q = c + Vector((w.x * size[0], w.y * size[1], w.z * size[2]))
            if skin:
                q = q + w.normalized() * skin(q, w)
            ring.append(q)
            e, g = paint(q, w) if paint else (0.0, 0.0)
            edge.append(e)
            green.append(g)
        rings.append(ring)
    v, fa = loft(rings)
    return mesh(name, v, fa, mat, edge, green, sharp=sharp)


def standing(name, mat, d, u, rows, n=32, skin=None, paint=None, sharp=60, lean=(0.0, 0.0)):
    """Turned round a line across the weapon, standing up from its back (a candle, a dish): `rows` of (radius, height above the middle)."""
    rows = [(max(0.0005, v.x), v.y) for v in smooth([Vector((r, h)) for r, h in rows], (len(rows) - 1) * 6 + 1)]
    rings, edge, green = [], [], []
    for r, h in rows:
        ring = []
        for j in range(n):
            a = 2 * math.pi * j / n
            w = Vector((math.sin(a), 0, math.cos(a)))
            q = Vector((u + lean[0] * h, -h, d + lean[1] * h)) + w * r
            if skin:
                q = q + w * skin(q, h, a)
            ring.append(q)
            e, g = paint(q, h, a) if paint else (0.0, 0.0)
            edge.append(e)
            green.append(g)
        rings.append(ring)
    v, f = loft(rings)
    return mesh(name, v, f, mat, edge, green, sharp=sharp)


def rough(p, size, deep, seed=0.0, octaves=3):
    """Weather: -deep to deep, `size` metres a lump."""
    return deep * noise.fractal(p / size + Vector((seed, seed * 1.7, seed * 0.6)), 1.0, 2.0, octaves)


def cracks(p, size, seed=0.0):
    """0 in a crack to 1 in the middle of a block, the blocks `size` (u, e, d) metres."""
    q = Vector((p.x / size[0], p.y / size[1], p.z / size[2])) + Vector((seed, seed, seed))
    near = noise.voronoi(q)[0]
    return min(1.0, (near[1] - near[0]) / 0.28)


def strap(name, mat, line, radius, turns, lap=0.0026, seed=1, oval=1.0):
    """A flat strap wound along `line`, each turn lying over the last: uneven turns, never a thread."""
    way = lambda t: t + 0.95 / turns * noise.noise(Vector((t * turns * 0.45, seed * 3.1, 0.0)))
    turn = lambda t, a: (way(t) * turns + a / (2 * math.pi) + 0.09 * math.sin(a * 2 + seed + t * 9)) % 1.0
    return body(name, mat, line, radius, 44, 200, oval,
                lambda p, t, a: lap * (turn(t, a) ** 1.6 - 0.4) + rough(p, 0.014, 0.0009, seed),
                lambda p, t, a: (0.75 * max(0.0, turn(t, a) - 0.72) / 0.28 * (0.5 + noise.noise(p * 60.0)), 0.0), 0.12, sharp=35)


def studs(name, mat, places, r, up=0.6):
    """Domed rivets, one on each flat side at each (e, d, how far out)."""
    o = []
    for i, (e, d, u) in enumerate(places):
        for s in (1, -1):
            c = P(e, d, s * u)
            o.append(blob("%s%d%s" % (name, i, "ab"[s < 0]), mat, c, (r * up, r, r), n=12, m=8, paint=lambda q, w: (0.55, 0.0)))
    return o


def hoop(name, mat, d, r, wide, tall=0.004, line=None, seed=1):
    """A band of beaten iron round a haft."""
    c = line(d) if line else 0.0
    rng = random.Random(seed)
    lean = rng.uniform(-0.06, 0.06)
    return body(name, mat, [P(c, d - wide), P(c, d), P(c, d + wide)], [r, r + 0.0008, r], n=36, m=12, caps=0.14,
                skin=lambda p, t, a: rough(p, 0.012, 0.0011, seed) + lean * tall * math.cos(a),
                paint=lambda p, t, a: (0.5 * (abs(t - 0.5) * 2) ** 6, 0.0), sharp=40)


# ------------------------------------------------------------------ the Warrens: the Ashcaller's, the Saltbinder's

def charred_rod(R):
    """A branch burnt to charcoal in three iron bands, an iron claw round a dead coal. Bolder than the photograph: the head a third
    larger, the coal's ash and the claw's worn edges paler, or it is one more dark stick on a dark floor. The branch itself has gone grey with ash:
    black, the head swung about on nothing (the Swordmaster; owner, 2026-12-28: "Try it")."""
    S, G = 0.58, 0.23
    D = lambda s: (s - G) * S
    char = stuff(R, "w_char", "bark_willow_02", (10.0, 10.0, 10.0), (0.46, 0.435, 0.405), 0.85, 0.0, 0.9, (0.24, 0.225, 0.21), 0.4,
                 (0.74, 0.705, 0.66), 0.0, green=(0.52, 0.41, 0.3), plain=0.35)
    iron = stuff(R, "w_rough", "rusty_metal_02", 9.0, (0.34, 0.3, 0.275), 0.6, 0.35, 0.7, (0.3, 0.19, 0.125), 0.35, (0.72, 0.68, 0.63), 0.6, plain=0.2)
    coal = stuff(R, "w_coal", "rock_face_03", 11.0, (0.17, 0.16, 0.155), 0.9, 0.0, 0.8, (0.1, 0.095, 0.09), 0.4, (0.6, 0.575, 0.55), 0.0, plain=0.3)
    bend = lambda s: 0.0045 * math.sin(s * 7.5 + 0.6)
    thick = [(0.0, 0.0185), (0.09, 0.0195), (0.2, 0.0185), (0.4, 0.0215), (0.52, 0.019), (0.68, 0.0215), (1.0, 0.0205)]     # by part of the branch, not the rod
    def skin(p, t, a):
        k = cracks(p, (0.012, 0.012, 0.024), 3.0)
        return -0.0032 * (1 - k) * min(1.0, t * 7) + rough(p, 0.04, 0.002, 1.0)
    def paint(p, t, a):
        ash = max(0.0, noise.noise(p * 38.0)) * cracks(p, (0.012, 0.012, 0.024), 3.0)
        return 0.75 * ash, max(0.0, 1.5 - t * 9.0)
    o = [body("branch", char, [P(bend(s), D(s)) for s in (0.0, 0.1, 0.2, 0.32, 0.45, 0.58, 0.7, 0.79)], thick, 64, 200, 1.0, skin, paint, 0.8)]
    for i, s in enumerate((0.11, 0.35, 0.60, 0.745)):
        o.append(hoop("band%d" % i, iron, D(s), 0.0252 if i < 3 else 0.0268, 0.013 if i < 3 else 0.0185, line=lambda d: bend(d / S + G), seed=i + 2))
    for k, way in enumerate((1, -1)):           # the claw: two flat arms, their tips turned in
        line = [P(way * e + bend(0.76), D(0.735) + d) for e, d in ((0.012, 0.0), (0.034, 0.022), (0.066, 0.052), (0.083, 0.088), (0.081, 0.121), (0.067, 0.151), (0.0445, 0.172 + 0.006 * k))]
        o.append(body("claw%d" % k, iron, line, [(0, 0.0115), (0.35, 0.0115), (0.75, 0.0105), (1, 0.0045)], 24, 60, [(0, 1.7), (0.6, 1.75), (1, 1.4)],
                      lambda p, t, a: rough(p, 0.014, 0.0015, 5.0 + k), lambda p, t, a: (0.42 + 0.45 * t + 0.5 * noise.noise(p * 50.0), 0.0), 0.6))
    o += studs("rivet", iron, [(bend(0.76), D(0.752), 0.0275)], 0.0075, 0.7)
    def lump(p, w):
        return -0.0055 * (1 - cracks(p, (0.03, 0.03, 0.034), 7.0)) + rough(p, 0.045, 0.006, 2.0)
    def ash(p, w):                              # ash lies where the light falls, and on the lumps, not in the cracks
        lit = max(0.0, 0.8 - 0.35 * w.y) * 0.95 + 0.55 * noise.noise(p * 45.0)
        return min(1.0, max(0.0, lit)) * (0.25 + 0.75 * cracks(p, (0.03, 0.03, 0.034), 7.0)), 0.0
    o.append(blob("coal", coal, P(bend(0.76), D(0.735) + 0.127), (0.054, 0.0585, 0.061), lump, ash, 72, 48))
    return o


def marsh_hook(R):
    """Driftwood in tarred cord, a clump of salt at its neck, one broad bone turned down to the foe. Bolder than the photograph: the bone
    kept thick to its last third and its point let further down."""
    S, G = 0.64, 0.33
    D = lambda s: (s - G) * S
    drift = stuff(R, "w_drift", upright(R, "weathered_brown_planks"), (9.0, 9.0, 1.8), (0.4, 0.33, 0.265), 0.85, 0.0, 0.7, (0.24, 0.19, 0.15), 0.4,
                  (0.52, 0.45, 0.37), 0.0, plain=0.1)
    cord = stuff(R, "w_tar", "hessian_230", 9.0, (0.2, 0.185, 0.165), 0.65, 0.0, 0.6, (0.1, 0.09, 0.08), 0.5)
    salt = stuff(R, "w_salt", "coral_fort_wall_01", 9.0, (0.6, 0.585, 0.56), 0.75, 0.0, 0.7, (0.42, 0.395, 0.36), 0.35, (0.88, 0.87, 0.84), 0.0, plain=0.45)
    bone = stuff(R, "w_hookbone", "rock_face_03", (5.0, 5.0, 5.0), (0.74, 0.645, 0.51), 0.55, 0.0, 0.5, (0.55, 0.45, 0.33), 0.35, (0.87, 0.8, 0.67), 0.0,
                 green=(0.31, 0.225, 0.15), plain=0.6)
    sag = lambda s: 0.007 * math.sin(math.pi * min(1.0, s / 0.8))
    line = lambda d: P(sag(d / S + G), d)
    haft = [(0.0, 0.028), (0.06, 0.0295), (0.12, 0.0215), (0.3, 0.0205), (0.55, 0.0205), (0.8, 0.022), (1.0, 0.0225)]
    grain = lambda p, t, a: rough(Vector((p.x, p.y, p.z * 0.2)), 0.012, 0.0016, 4.0) + (0.0035 * math.sin(3 * a + 1) * max(0.0, 1 - t * 9))
    o = [body("haft", drift, [line(D(s)) for s in (0.0, 0.12, 0.25, 0.4, 0.55, 0.7, 0.8)], haft, 40, 140, 1.0, grain,
              lambda p, t, a: (0.8 * max(0.0, noise.noise(p * 60.0)) + (0.4 if t < 0.06 else 0), 0.0), 0.9)]
    for i, (a, b, n) in enumerate(((0.085, 0.14, 5), (0.19, 0.225, 3.4), (0.27, 0.62, 25), (0.3, 0.6, -9))):
        o.append(wrap("cord%d" % i, D(a), D(b), 0.0212 + 0.001 * (i == 3), n, 0.0036, cord, line, seed=21 + i, loose=0.8))
    nk = lambda s, e=0.0, u=0.0: P(sag(s) + e, D(s), u)
    for i, (s, tall, tip) in enumerate(((0.668, 0.042, 0.004), (0.722, 0.05, -0.003), (0.776, 0.045, 0.003))):       # one pale clump, three lumps
        o.append(blob("salt%d" % i, salt, nk(s, tip), (0.0335, tall, 0.0175),
                      lambda p, w, i=i: rough(p, 0.03, 0.0065, 3.0 + i) + rough(p, 0.009, 0.0016, i),
                      lambda p, w, i=i: (0.35 + 0.5 * max(abs(w.y), abs(w.z)) ** 3 + 0.3 * noise.noise(p * 70.0), 0.0), 44, 28, 0.62, 45))
    for k in (1, -1):                                           # tied with a cross of cord, over both flat sides
        for u in (1, -1):
            pts = smooth([nk(0.64, -0.02 * k, 0.016 * u), nk(0.672, -0.03 * k, 0.036 * u), nk(0.722, 0.0, 0.041 * u), nk(0.772, 0.03 * k, 0.036 * u), nk(0.808, 0.02 * k, 0.016 * u)], 26)
            o.append(rod("tie", pts, 0.0036, cord, 7))
    for i, s in enumerate((0.635, 0.81)):
        o.append(wrap("lash%d" % i, D(s - 0.011), D(s + 0.011), 0.0225, 3, 0.0036, cord, line, seed=31 + i, loose=0.5))
    hook = [nk(0.77), P(-0.006, D(0.845)), P(-0.011, D(0.915)), P(0.0, D(0.985)), P(0.029, D(1.03)), P(0.063, D(1.025)), P(0.093, D(0.985)), P(0.112, D(0.94))]
    o.append(body("bone", bone, hook, [(0, 0.026), (0.2, 0.0315), (0.45, 0.0335), (0.68, 0.0295), (0.86, 0.0185), (1, 0.0035)], 40, 160, [(0, 0.8), (0.5, 0.6), (1, 0.6)],
                  lambda p, t, a: rough(Vector((p.x, p.y, p.z)), 0.02, 0.0016, 9.0) + 0.0016 * math.cos(5 * a),
                  lambda p, t, a: (0.55 * max(0.0, math.cos(a + math.pi)) + 0.35 * t, max(0.0, 1.1 - t * 5.0)), 0.7))
    return o


# ------------------------------------------------------------------ the Hollow Deep: one a class

def barrow(R):
    """A buried king's sword: broad, straight, black and pitted, broken off blunt; worn gold at its hilt and one dark garnet.
    Bolder than the photograph: the blade a tenth broader, its edges, its rib and the break worn pale, or a black blade is lost on a black floor."""
    S, G = 0.9, 0.18
    D = lambda s: (s - G) * S
    iron = stuff(R, "w_grave", "rock_face_03", 7.0, (0.2, 0.196, 0.198), 0.6, 0.35, 1.0, (0.27, 0.2, 0.15), 0.25, (0.61, 0.58, 0.54), 0.45,
                 green=(0.31, 0.225, 0.16), plain=0.3)
    gold = stuff(R, "w_gold", "rusty_metal_02", 10.0, (0.475, 0.385, 0.25), 0.6, 0.45, 0.6, (0.25, 0.195, 0.14), 0.62, (0.76, 0.63, 0.4), 0.8, plain=0.45)
    hide = stuff(R, "w_gravehide", "brown_leather", 13.0, (0.23, 0.175, 0.145), 0.85, 0.0, 0.7, (0.14, 0.11, 0.09), 0.5, (0.42, 0.34, 0.28), 0.0, plain=0.1)
    gem = stuff(R, "w_garnet", "brown_leather", 3.0, (0.36, 0.035, 0.06), 0.12, 0.0, 0.0, plain=1.0)
    n, m, d0, d1 = 128, 470, 0.052, D(1.0)
    rng = random.Random(5)
    nick = [(rng.uniform(0.06, 0.95), rng.choice((1, -1)), rng.uniform(0.003, 0.0075), rng.uniform(0.006, 0.014)) for _ in range(13)]
    jag = lambda x: -0.034 * at([(0.36, 0.0), (0.56, 1.0)], (x + 1) / 2) - 0.011 * at([(0.0, 1.0), (0.2, 0.0)], (x + 1) / 2) - 0.009 * abs(noise.noise(Vector((x * 5.0, 2.0, 0.0))))      # where it snapped: a step
    v, edge, green = [], [], []
    for i in range(m + 1):
        t = i / m
        w = 0.0425 - 0.0085 * t
        for j in range(n):
            up, k = j < n // 2, (j % (n // 2)) / (n // 2)          # across one flat, then back across the other: rows as close as those along it
            x = 1 - 2 * k if up else 2 * k - 1
            s = 1 if x > 0 else -1
            d = d0 + (d1 + jag(x) - d0) * t
            bite = sum(deep * max(0.0, 1 - ((t - c) * (d1 - d0) / wide) ** 2) for c, side, deep, wide in nick if side == s) + 0.0016 * abs(noise.noise(Vector((t * 60, s * 3.0, 1.0))))
            half = w - bite * (abs(x) > 0.55)
            flat = 0.0075 * (1 - abs(x) ** 2.6) + 0.0026 * math.exp(-(x / 0.13) ** 2) + 0.0008       # a low rib down its middle
            p = P(x * half, d, flat if up else -flat)
            pit = max(0.0, noise.noise(p * 85.0) - 0.12) * 0.0042 + max(0.0, noise.noise(p * 210.0) - 0.1) * 0.0022
            p.x -= math.copysign(min(pit, flat * 0.6), p.x)
            v.append(p)
            edge.append(min(1.0, max(0.0, (abs(x) - 0.62) / 0.32) * (0.8 + 0.9 * noise.noise(p * 30.0)) + (0.8 if i > m - 5 else 0) + 0.6 * math.exp(-(x / 0.12) ** 2) * (0.7 + 1.1 * noise.noise(p * 26.0)) + 0.25 * max(0.0, noise.noise(p * 50.0))))
            green.append(max(0.0, 0.7 - t * 6.0 + 0.4 * noise.noise(p * 30.0)) + 0.6 * max(0.0, noise.noise(p * 14.0 + Vector((4, 0, 0))) - 0.18) * 2)
    f = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(m) for j in range(n)]
    f += [(m * n + j, m * n + j + 1, m * n + (n - j - 1), m * n + (n - j) % n) for j in range(n // 2)]        # its broken end
    o = [mesh("blade", v, f, iron, edge, green, sharp=50)]
    old = lambda p, t, a: rough(p, 0.016, 0.0016, 2.0) + rough(p, 0.05, 0.0014, 6.0)
    worn = lambda p, t, a: (0.5 + 0.75 * noise.noise(p * 42.0), 0.0)
    o.append(body("guard", gold, [P(e, d) for e, d in ((-0.093, 0.071), (-0.06, 0.066), (0.0, 0.062), (0.06, 0.066), (0.093, 0.071))],
                  [(0, 0.0235), (0.12, 0.0235), (0.36, 0.0175), (0.5, 0.0205), (0.64, 0.0175), (0.88, 0.0235), (1, 0.0235)], 36, 110, 0.78, old, worn, 0.2))
    o.append(strap("grip", hide, [P(0, 0.05), P(0.0005, 0.0), P(0, -0.05), P(0, -0.112)], [0.0215, 0.0205, 0.019, 0.0195, 0.0215], 6.5, 0.0032, 6, 0.9))
    o.append(blob("pommel", gold, P(0, D(0.034)), (0.026, 0.0385, 0.0315), lambda p, w: old(p, 0, 0), lambda p, w: worn(p, 0, 0), 40, 28))
    for s in (1, -1):
        c = P(0, 0.062, s * 0.0165)
        o.append(blob("setting", gold, c, (0.004, 0.0172, 0.0172), None, lambda p, w: (0.9, 0.0), 28, 10))
        o.append(blob("garnet", gem, c, (0.0105, 0.0133, 0.0133), None, None, 28, 14))
    return o


def candle(R):
    """A crypt keeper's sceptre: a twisted bronze shaft, a dish at its head, three stubs in one heavy lump of old wax. Unlit. Bolder than
    the photograph: the dish and its wax a quarter larger, the wax paler, the stubs
    further apart and the middle one taller: three pale fingers over a dark cup are what is known at 88 px. The shaft is
    worn brighter than the cup (`shaft`), or the wax floats off a stick no one sees; as bright as the wax, both are one gold club."""
    S, G, K = 0.58, 0.27, 1.25
    D = lambda s: (s - G) * S
    bronze = stuff(R, "w_crypt", "rusty_metal_02", 8.0, (0.27, 0.225, 0.16), 0.55, 0.4, 0.5, (0.19, 0.17, 0.125), 0.35, (0.55, 0.42, 0.27), 0.7,
                   green=(0.2, 0.255, 0.215), plain=0.4)
    shaft = stuff(R, "w_cryptshaft", "rusty_metal_02", 8.0, (0.49, 0.395, 0.247), 0.55, 0.4, 0.5, (0.3, 0.255, 0.172), 0.35,
                  (0.83, 0.665, 0.42), 0.7, green=(0.35, 0.39, 0.305), plain=0.4)
    wax = stuff(R, "w_wax", "rock_face_03", 5.0, (0.77, 0.67, 0.48), 0.42, 0.0, 0.25, (0.55, 0.44, 0.29), 0.45, (0.9, 0.83, 0.66), 0.0, green=(0.36, 0.275, 0.175), plain=0.45)
    wick = stuff(R, "w_wick", "hessian_230", 9.0, (0.07, 0.065, 0.06), 0.9, 0.0, 0.3)
    strand = lambda t, a: abs(math.cos(2 * (a - t * 2 * math.pi * 2.6)))
    o = [body("shaft", shaft, [P(0, D(0.125)), P(0, D(0.3)), P(0, D(0.5)), P(0, D(0.66))], 0.0148, 56, 260, 1.0,
              lambda p, t, a: 0.0042 * strand(t, a) ** 0.6 - 0.0012 + rough(p, 0.02, 0.0007, 1.0),
              lambda p, t, a: (0.62 * strand(t, a) ** 2, 0.8 * (1 - strand(t, a)) ** 0.7 + 0.12 + 0.4 * noise.noise(p * 26.0)), 0.2)]
    aged = lambda p, *_: rough(p, 0.03, 0.0009, 3.0)
    lobes = lambda p, w: 0.0028 * abs(math.cos(4 * math.atan2(w.x, w.y))) ** 0.7 * (1 - w.z * w.z) + aged(p)
    o.append(blob("knob", shaft, P(0, D(0.043)), (0.0275, 0.0285, 0.026), lobes, lambda p, w: (0.45 + 0.4 * noise.noise(p * 50.0), 0.35), 56, 28))
    o.append(turned("collar", [(0.019, D(0.075)), (0.0265, D(0.083)), (0.0285, D(0.092)), (0.026, D(0.1)), (0.0205, D(0.108)), (0.0215, D(0.118)), (0.0205, D(0.128)), (0.0185, D(0.136)), (0.014, D(0.14))],
                    shaft, 30, [0.1, 0.5, 0.6, 0.4, 0.1, 0.5, 0.1, 0.5, 0.1]))
    o.append(body("neck", shaft, [P(0, D(0.65)), P(0.001, D(0.72)), P(0.006, D(0.79)), P(0.018, D(0.85))], [0.0155, 0.0165, 0.02, 0.03], 32, 50, 1.0, lambda p, t, a: aged(p),
                  lambda p, t, a: (0.3 + 0.5 * noise.noise(p * 45.0), 0.55), 0.3))
    c, r = D(0.89) + 0.012, 0.0635 * K                          # the dish, seen from its side: a cup with a foot under it
    low = -0.0565 * K
    dish = [(0.003, low), (0.016, low + 0.001), (0.0205, low + 0.008), (0.024, low + 0.013), (r * 0.62, low * 0.62), (r * 0.88, low * 0.26), (r * 0.985, 0.0), (r, 0.0035),
            (r * 0.95, 0.004), (r * 0.8, low * 0.2), (0.003, low * 0.4)]
    o.append(standing("dish", bronze, c, 0.0, dish, 64, lambda p, h, a: rough(p, 0.03, 0.0016, 8.0), lambda p, h, a: (0.6 if h > -0.002 else 0.1 + 0.4 * noise.noise(p * 40.0), 0.6 if h < -0.006 else 0.1)))
    old = lambda p, h, a: (0.25 + 0.7 * noise.noise(p * 36.0) + 4.0 * max(0.0, h - 0.04), max(0.0, 0.9 - h * 12) * max(0.0, 0.45 + 1.2 * noise.noise(Vector((p.x * 70, p.y * 22, p.z * 70)))))
    side = lambda h: at([(0.0, r * 0.62), (0.45, r * 0.88), (0.78, r * 0.985), (1.0, r)], 1 + h / (-low * 0.62)) + 0.001       # the dish's outside at that height
    n, down = 120, 9                    # the pool: flat over the dish, then over its lip in tongues of every length, one skin
    rows, edge, green = [], [], []
    for i in range(6 + down + 2):
        ring = []
        for j in range(n):
            a = 2 * math.pi * j / n
            w = Vector((math.sin(a), 0, math.cos(a)))
            q = 0.5 + 0.9 * noise.noise(Vector((math.cos(a) * 2.6, math.sin(a) * 2.6, 4.2))) + 0.45 * math.sin(5 * a + 0.7)
            long = 0.005 + 0.038 * max(0.0, min(1.0, q)) ** 1.6
            if i < 6:
                x, h = ((0.0005, 0.031), (r * 0.3, 0.028), (r * 0.55, 0.019), (r * 0.8, 0.0115), (r * 0.94, 0.009), (r + 0.003, 0.0055))[i]
            elif i < 6 + down:
                k = (i - 5) / down
                h = 0.003 - long * k
                x = side(min(0.0, h)) + 0.0042 + 0.0035 * math.sin(math.pi * min(1.0, k * 1.05)) + 0.003 * max(0.0, k - 0.6) * (long > 0.02)
            else:
                h = -long + (0.0015 if i == 6 + down else 0.004)
                x = side(min(0.0, h)) - 0.002 * (i - 5 - down)
            v = Vector((0, -h, c - 0.002)) + w * x
            v += w * rough(v, 0.012, 0.0022, 5.0) + Vector((0, -rough(v, 0.018, 0.003, 8.0) * (i < 6), 0))
            ring.append(v)
            edge.append(0.3 + 0.6 * noise.noise(v * 40.0) + (0.25 if i >= 6 else 0))
            green.append(max(0.0, 0.35 + 0.8 * noise.noise(v * 34.0 + Vector((7, 0, 0)))) * (1.0 if 2 <= i < 5 or i > 12 else 0.4))
        rows.append(ring)
    v, f = loft(rows)
    o.append(mesh("pool", v, f, wax, edge, green, sharp=80))
    tops = []
    for i, (s, u, w, h, foot, tilt) in enumerate(((-0.044, 0.01, 0.0175, 0.052, 0.026, -0.1), (0.002, -0.004, 0.019, 0.104, 0.034, 0.02), (0.047, 0.006, 0.016, 0.066, 0.023, 0.1))):
        o.append(standing("stub%d" % i, wax, c + s, u, [(foot * 1.25, 0.004), (foot, 0.014), (w * 1.2, 0.03), (w * 1.02, h * 0.7), (w * 1.02, h - 0.008), (w * 0.94, h - 0.001), (w * 0.72, h + 0.001),
                                                        (w * 0.3, h - 0.003), (0.001, h - 0.004)], 40, lambda p, z, a, i=i: 0.0062 * max(0.0, noise.noise(Vector((math.cos(a) * 2.4, math.sin(a) * 2.4 + i * 5, z * 9)))) + 0.003 * abs(math.sin(2 * a + i * 2 + 12 * z)) + rough(p, 0.01, 0.0024, 11.0 + i), old, lean=(0.0, tilt)))
        k = c + s + tilt * h
        tops.append(rod("wick%d" % i, [P(-h + 0.004, k, u), P(-h - 0.004, k + 0.0005, u), P(-h - 0.011, k + 0.003, u + 0.001)], [0.0024, 0.0024, 0.0016], wick, 8))
    o += tops
    # what ran back along the shaft: one crust that hugs its upper half and sags down its sides, thin and broken at its far end
    sag = lambda p, t, a: 0.0105 * max(0.0, noise.noise(Vector((p.z * 42, math.copysign(2.0, p.x), 1.0))) + 0.12) * max(0.0, math.cos(a)) * t ** 0.5
    o.append(body("spill", wax, [P(-0.0085, D(0.6)), P(-0.0085, D(0.65)), P(-0.008, D(0.7)), P(-0.007, D(0.76)), P(-0.004, D(0.81)), P(0.0, D(0.85))], [(0, 0.007), (0.3, 0.0125), (0.6, 0.0165), (1, 0.024)], 36, 110, 1.22,
                  lambda p, t, a: rough(p, 0.016, 0.0028, 13.0) + sag(p, t, a), lambda p, t, a: (0.3 + 0.6 * noise.noise(p * 40.0), max(0.0, 0.3 + 0.9 * noise.noise(p * 52.0))), 0.8))
    return o


def tidebone(R):
    """A length of whale rib, a great shell broken open at its head, one dull pearl in it. Bolder than the photograph: the shell a fifth
    larger, broken wider so that its outline is no ball, its inside paler; the hide round its grip and under
    the shell is old and pale, or it cuts the shell off the bone."""
    S, G, K = 0.62, 0.23, 1.2
    D = lambda s: (s - G) * S
    rib = stuff(R, "w_rib", "bark_willow_02", (6.0, 6.0, 6.0), (0.74, 0.62, 0.47), 0.75, 0.0, 0.9, (0.5, 0.385, 0.27), 0.4, (0.92, 0.84, 0.7), 0.0,
                green=(0.29, 0.21, 0.14), plain=0.35)
    shell = stuff(R, "w_conch", "rock_face_03", 6.0, (0.55, 0.45, 0.335), 0.7, 0.0, 0.5, (0.36, 0.27, 0.185), 0.3, (0.82, 0.74, 0.61), 0.0, green=(0.66, 0.585, 0.49), plain=0.3)
    seal = stuff(R, "w_seal", "brown_leather", 14.0, (0.44, 0.37, 0.285), 0.5, 0.0, 0.5, (0.25, 0.205, 0.155), 0.5, (0.64, 0.55, 0.44), 0.0, plain=0.2)
    wire = stuff(R, "w_wire", "rusty_metal_02", 9.0, (0.47, 0.38, 0.23), 0.5, 0.5, 0.2, (0.3, 0.25, 0.16), 0.3, plain=0.5)
    pearl = stuff(R, "w_pearl", "lambis_shell", 2.0, (0.52, 0.51, 0.5), 0.42, 0.15, 0.2, (0.36, 0.345, 0.33), 0.5, plain=0.6)
    curve = [(0.0, 0.0195), (0.1, 0.0165), (0.2, 0.0105), (0.3, 0.003), (0.4, -0.009), (0.5, -0.021), (0.58, -0.023), (0.66, -0.013), (0.74, 0.006), (0.8, 0.018)]
    e = lambda s: at(curve, s) * S * 1.1
    line = lambda d: P(e(d / S + G), d)
    pores = lambda p: max(0.0, noise.noise(Vector((p.x * 130, p.y * 130, p.z * 42))) - 0.12) * 0.006
    o = [body("rib", rib, [line(D(s)) for s in (0.03, 0.1, 0.2, 0.3, 0.4, 0.5, 0.58, 0.66, 0.74, 0.8)], [(0, 0.021), (0.2, 0.0195), (0.6, 0.0205), (0.8, 0.0205), (1, 0.024)], 48, 220, 0.86,
              lambda p, t, a: rough(p, 0.03, 0.0016, 1.0) - pores(p), lambda p, t, a: (0.35 + 0.7 * noise.noise(Vector((p.x * 40, p.y * 40, p.z * 16))), min(1.0, pores(p) * 420)), 0.6)]
    for i, (de, dd) in enumerate(((-0.0125, 0.0), (0.014, 0.004))):             # the joint's two knuckles
        o.append(blob("joint%d" % i, rib, P(e(0.03) + de, D(0.03) + dd), (0.0235, 0.0225, 0.0185), lambda p, w: rough(p, 0.02, 0.002, 7.0) - pores(p),
                      lambda p, w: (0.5 + 0.5 * noise.noise(p * 45.0), min(1.0, pores(p) * 380)), 36, 24))
    o.append(strap("sleeve", seal, [line(D(s)) for s in (0.062, 0.15, 0.25, 0.33, 0.392)], [0.0245, 0.0235, 0.024, 0.0235, 0.0245], 7.5, 0.0036, 3, 0.95))
    o.append(body("cuff", seal, [line(D(s)) for s in (0.705, 0.74, 0.782)], 0.0245, 32, 30, 0.95, None, None, 0.15))
    for i, (a, b, n, w) in enumerate(((0.075, 0.095, 2.6, 0.0017), (0.095, 0.35, 2.6, 0.0017), (0.36, 0.1, 1.9, 0.0017), (0.285, 0.31, 2.2, 0.0017), (0.368, 0.384, 1.8, 0.0017))):
        o.append(wrap("wire%d" % i, D(a), D(b), 0.0252, n, w, wire, line, seed=40 + i, loose=0.1))
    o.append(wrap("neck", D(0.71), D(0.775), 0.0215, 4.5, 0.0068, seal, line, seed=5, loose=0.2))
    for i, s in enumerate((0.722, 0.757)):
        o.append(wrap("neckwire%d" % i, D(s - 0.01), D(s + 0.01), 0.0285, 2.2, 0.0017, wire, line, seed=50 + i, loose=0.12))
    # the shell: a cup round C, open up, forward and to the side he carries away from himself; ribs round its outside, broken at its lip
    C = P(0.0125 * K, D(0.872) + 0.008)
    size = Vector((0.052 * K, 0.0645 * K, 0.0735 * K))
    axis = Vector((0.6, -0.66, 0.42)).normalized()                              # out of its mouth
    a1 = axis.cross(Vector((1, 0, 0))).normalized()
    a2 = axis.cross(a1)
    nf, nr = 176, 40
    def lip(f):                         # how far up its wall stands (radians from its foot), by the way round
        w = a1 * math.cos(f) + a2 * math.sin(f)
        horn = 0.95 * max(0.0, w.dot(Vector((-0.72, -0.62, -0.1)).normalized())) ** 3.0 - 0.42 * max(0.0, w.dot(Vector((0.1, -0.35, 0.93)).normalized())) ** 5
        return 1.6 + horn + 0.12 * noise.noise(Vector((math.cos(f) * 2.2, math.sin(f) * 2.2, 3.0))) + 0.17 * noise.noise(Vector((math.cos(f) * 4.5, math.sin(f) * 4.5, 9.0)))
    v, edge, green = [], [], []
    for layer in range(2):
        for i in range(nr + 1):
            q = i / nr if layer == 0 else 1 - i / nr
            for j in range(nf):
                f = 2 * math.pi * j / nf
                psi = max(0.02, lip(f) * q)
                w = -axis * math.cos(psi) + (a1 * math.cos(f) + a2 * math.sin(f)) * math.sin(psi)
                ridge = abs(math.sin(10 * (f + 0.85 * psi))) ** 0.8
                far = 1 + (0.085 * ridge * min(1.0, q * 1.6) + 0.02 * noise.noise(w * 3.0) if layer == 0 else -0.15 + 0.05 * q + 0.02 * noise.noise(w * 4.0))
                far -= 0.06 * ridge * max(0.0, q - 0.85) / 0.15 if layer == 0 else 0.0
                v.append(C + Vector((w.x * size.x, w.y * size.y, w.z * size.z)) * far)
                edge.append((0.75 * ridge ** 2 * min(1.0, q * 1.6) if layer == 0 else 0.1 + 0.5 * max(0.0, noise.noise(w * 5.0))) + (0.5 if q > 0.97 else 0))
                green.append(0.0 if layer == 0 else 0.85 + 0.9 * noise.noise(w * 3.2) - 0.35 * max(0.0, 0.6 - q))
    rows = 2 * (nr + 1)
    fa = [(i * nf + j, i * nf + (j + 1) % nf, (i + 1) * nf + (j + 1) % nf, (i + 1) * nf + j) for i in range(rows - 1) for j in range(nf)]
    o.append(mesh("shell", v, fa, shell, edge, green, sharp=75))
    o.append(body("root", rib, [line(D(0.755)), P(e(0.79) + 0.004, D(0.785)), P(C.y * 1.25, D(0.822))], [0.0235, 0.034, 0.0395], 40, 50, 0.85, lambda p, t, a: rough(p, 0.02, 0.0025, 3.0) + 0.002 * math.sin(9 * a),
                  lambda p, t, a: (0.35 + 0.6 * noise.noise(p * 40.0), 0.3), 0.9))
    o.append(blob("pearl", pearl, C + Vector((0.006, 0.026, 0.004)), (0.0295, 0.0285, 0.03), lambda p, w: rough(p, 0.02, 0.0012, 3.0) - 0.004 * max(0.0, noise.noise(p * 150.0) - 0.25), None, 60, 40))
    return o


# ------------------------------------------------------------------ the one very rare find

def keeper(R):
    """The Keeper's Light: a broad blade of old lighthouse glass, stepped like its lens, held in a brass spine and guard. It does not
    glow. Its cutting edge paler than in the photograph and its brass brighter, or at 88 px it is the bronze-green cutlass again."""
    S, G = 0.8, 0.235
    D = lambda s: (s - G) * S
    glass = stuff(R, "w_lens", "rock_face_03", 6.0, (0.05, 0.19, 0.145), 0.14, 0.0, 0.2, plain=0.2)
    nt = glass.node_tree                                        # clear, not blotched: its colour goes by how thin it is, then its cut lines and chips
    b = nt.nodes["Principled BSDF"]
    col = b.inputs["Base Color"].links[0].from_socket
    for name, rgb in (("green", (0.27, 0.47, 0.385)), ("edge", (0.68, 0.81, 0.745))):
        at_ = nt.nodes.new("ShaderNodeAttribute")
        at_.attribute_name = name
        col = _mix(nt, at_.outputs["Fac"], col, R._lin(rgb))
    nt.links.new(col, b.inputs["Base Color"])
    b.inputs["Coat Weight"].default_value, b.inputs["Coat Roughness"].default_value = 0.6, 0.06
    brass = stuff(R, "w_brass", "rusty_metal_02", 10.0, (0.56, 0.455, 0.275), 0.45, 0.55, 0.35, (0.32, 0.25, 0.155), 0.35, (0.84, 0.7, 0.44), 0.85, plain=0.6)
    hide = stuff(R, "w_keephide", "brown_leather", 15.0, (0.15, 0.13, 0.125), 0.55, 0.0, 0.6, (0.09, 0.08, 0.075), 0.5, (0.33, 0.29, 0.27), 0.0, plain=0.2)
    top = [(0.33, -0.054), (0.45, -0.05), (0.6, -0.0465), (0.72, -0.046), (0.82, -0.0475), (0.92, -0.056), (1.0, -0.071)]
    low = [(0.33, 0.054), (0.42, 0.061), (0.55, 0.067), (0.68, 0.0705), (0.775, 0.0655), (0.85, 0.0515), (0.9, 0.037), (0.95, 0.009), (0.985, -0.03), (1.0, -0.058)]
    T, L = (lambda s: at(top, s) * S), (lambda s: at(low, s) * S)
    cuts, na, m = (0.0, 0.17, 0.42, 0.66, 1.0), 61, 260
    chips = [(0.515, 0.0035, 0.012), (0.655, 0.0085, 0.02), (0.69, 0.005, 0.011), (0.79, 0.004, 0.026), (0.875, 0.0085, 0.017)]
    v, edge, green = [], [], []
    for i in range(m + 1):
        s = 0.325 + 0.672 * i / m
        hi, lo = T(s) + 0.006, L(s) + 0.0012 * noise.noise(Vector((s * 45, 0.0, 5.0)))
        gone = max([deep * max(0.0, 1 - ((s - c) * S / wide) ** 2) for c, deep, wide in chips] + [0.0])
        cut = max(hi + 0.001, lo - gone * min(1.0, (lo - hi) / 0.03))      # a chip bites into the glass; the lens's lines run on straight
        ring = []
        for side in (1, -1):
            for j in (range(na) if side > 0 else reversed(range(na))):
                x = j / (na - 1)
                q = next((x - a_) / (b_ - a_) for a_, b_ in zip(cuts, cuts[1:]) if x <= b_)                    # each step swells, then drops to the next, as a lens is cut
                thick = 0.0088 * (1 - x) ** 0.75 + 0.0028 * q * (1 - x * 0.6) + 0.0007
                chip = 1.0 if gone > 0.001 and (lo - (hi + (lo - hi) * x)) < gone * 2.3 else 0.0
                p = P(min(hi + (lo - hi) * x, cut), D(s), side * thick)
                p.x -= side * chip * min(thick * 0.6, 0.0016 + 0.002 * abs(noise.noise(p * 160.0)))
                ring.append(p)
                line = 1.0 if q > 0.86 and x < 0.97 else 0.0
                edge.append(max((2.6 * noise.noise(Vector((x * 23, p.z * 13, side * 4.0))) - 0.35) * line, 0.9 if x > 0.96 else 0.0, 0.85 * chip * (0.6 + noise.noise(p * 90.0))))
                green.append(max(0.0, min(1.0, 0.75 * x ** 2.4 + 0.4 * q ** 3 + 0.55 * noise.noise(Vector((3.0, p.y * 9, p.z * 21))) + 0.4 * noise.noise(Vector((8.0, p.y * 55, p.z * 34))))))
        v += ring
    n = 2 * na
    f = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(m) for j in range(n)]
    f += [tuple(reversed(range(n))), tuple(range(m * n, m * n + n))]
    o = [mesh("glass", v, f, glass, edge, green, sharp=28)]
    old = lambda p, t, a: rough(p, 0.03, 0.0009, 2.0)
    worn = lambda p, t, a: (0.5 + 0.6 * noise.noise(p * 34.0), 0.0)
    ss = (0.32, 0.4, 0.5, 0.6, 0.7, 0.8, 0.88, 0.95, 0.992)
    o.append(body("spine", brass, [P(T(s) + 0.004, D(s)) for s in ss], [(0, 0.0125), (0.7, 0.0108), (0.94, 0.0095), (1, 0.006)], 28, 160, 1.22, old, worn, 0.5))
    o.append(body("tongue", brass, [P(L(s) - 0.008, D(s)) for s in (0.32, 0.36, 0.395, 0.425)], [(0, 0.0125), (0.6, 0.0105), (1, 0.004)], 24, 50, 0.95, old, worn, 0.5))
    o += studs("pin", brass, [(T(s) + 0.004, D(s), 0.0128) for s in (0.425, 0.575, 0.735, 0.9)], 0.0055)
    o.append(body("guard", brass, [P(a, d) for a, d in ((-0.082, 0.088), (-0.084, 0.071), (-0.062, 0.06), (0.0, 0.055), (0.062, 0.06), (0.084, 0.071), (0.082, 0.088))],
                  [(0, 0.0055), (0.16, 0.0115), (0.34, 0.0135), (0.5, 0.0185), (0.66, 0.0135), (0.84, 0.0115), (1, 0.0055)], 32, 130, 0.95, old, worn, 0.6))
    o += studs("boss", brass, [(0.0, 0.055, 0.0175)], 0.009, 0.7)
    o.append(turned("throat", [(0.0165, 0.024), (0.0215, 0.028), (0.0225, 0.04), (0.02, 0.052)], brass, 24, [0.3, 0.6, 0.4, 0.2]))
    o.append(strap("grip", hide, [P(0, 0.03), P(0, -0.02), P(0, -0.07), P(0, -0.128)], [0.0205, 0.0215, 0.02, 0.0215, 0.0225], 4.6, 0.003, 8, 0.92))
    o.append(turned("pommel", [(0.0195, D(0.088)), (0.026, D(0.08)), (0.0265, D(0.066)), (0.036, D(0.056)), (0.0385, D(0.042)), (0.0365, D(0.03)), (0.028, D(0.012)), (0.012, D(0.001)), (0.002, D(0.0))], brass, 34,
                    [0.3, 0.6, 0.2, 0.7, 0.7, 0.4, 0.5, 0.4, 0.4]))
    return o


MAKE = {"charred_rod": charred_rod, "marsh_hook": marsh_hook, "barrow": barrow, "candle": candle, "tidebone": tidebone, "keeper": keeper}
