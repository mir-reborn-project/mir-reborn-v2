"""T180: the mill's water: its wheel turning, the launder that feeds it and the weir that holds the pond.

  python3 tools/mill.py [wheel launder]        the wheel's frames with the water off it, and the launder (~3 min)
  python3 tools/render_buildings.py --kit mill the house: it asks `at_house` for its foundation, its lantern and the wheel's shadow
  python3 tools/render_rocks.py weir           the weir: `build_weir`, its water run over it by falls.py as a rapids' is

Everything stands where the map has it: province tiles (x, y), metres over the yard (z). The pond is 0.2 m over the yard, the race and
the stream 0.85 m under it (gen_world.py, T180). The launder takes the stream above the fall, 5.5 m up, and runs down on trestles to
the crown of the wheel (the owner's photograph of a mill, 2026-12-25: a high launder on braced trestles, an overshot wheel of closed
buckets, its axle on a stone pier), so the wheel turns over toward the yard and empties into the race. The land hides what it hides in the game: `terrain` is a holdout of the drawn ground.

The wheel is one eighth of a wheel eight times over, so FRAMES pictures, an eighth of a turn, go round for ever (mill_wheel.gd)."""
import math
import os
import re
import sys
import tempfile

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "tiles", "saltmere")
CENTRE, YARD = (223.0, 50.5), 7.40                 # the house's middle (gen_world.py MILL, 7x8 at (220, 47)); the yard's height, m
HALF_U = 3.5                                       # tiles from its middle to the wheel's wall
WHEEL_R, WHEEL_W, WHEEL_V, WHEEL_Z = 2.15, 0.9, 1.85, 1.4      # radius, width, centre along v from the house's middle, axle (m)
FRAMES, SECTORS = 8, 8
LAUNDER = dict(a=(229.15, 40.7), b=(227.1, 52.0), z=(5.56, 3.86), half=0.31)        # its mouth in the upper stream, its end; the water's height
LAUNDER_AT, LAUNDER_FOOT = (227, 41), [3, 10, "..#..#..#.##.#..#..#..#.##.##."]       # its footprint's top-left tile; its cells
BENTS = (44.2, 45.9, 47.6, 49.75)                                                    # its trestles' y
FILL_ROT = (math.radians(50), 0.0, math.radians(65))         # the fill light: from the race's side (none of it on the sunny wall), no shadow
FILL = 1.6
SHADOW = 0.4                                       # the size the launder's shadow is kept at
WEIR_AT, WEIR_LIP, WEIR_H, WEIR_LOW = (230, 47), 47.15, 1.05, -0.85     # its frame's tile, its lip's y, its fall; the stream below it


def heights():
    al = re.search(r'ALPHA := "([^"]+)"', open(os.path.join(HERE, "..", "elevation.gd")).read()).group(1)
    t = open(os.path.join(HERE, "..", "data", "world_saltmere.gd")).read()
    t = t[t.index("const HEIGHTS"):]
    rows = re.findall(r'^\t"([^"]*)",$', t[:t.index("]\n")], re.M)
    ix = {c: i for i, c in enumerate(al)}
    return lambda x, y: (ix[rows[y][2 * x]] * 64 + ix[rows[y][2 * x + 1]]) / 100.0


def drawn(H):
    """The ground as the game draws it at (x, y): a tile's corners are the means of the four tiles there."""
    c = {}

    def corner(i, j):
        if (i, j) not in c:
            c[i, j] = sum(H(i - a, j - b) for a in (0, 1) for b in (0, 1)) / 4 - YARD
        return c[i, j]

    def at(x, y):
        i, j = math.floor(x + 0.5), math.floor(y + 0.5)
        f, g = x + 0.5 - i, y + 0.5 - j
        return (corner(i, j) * (1 - f) + corner(i + 1, j) * f) * (1 - g) + (corner(i, j + 1) * (1 - f) + corner(i + 1, j + 1) * f) * g
    return at


def holdout():
    import bpy
    m = bpy.data.materials.new("holdout")
    m.use_nodes = True
    nt = m.node_tree
    for nd in list(nt.nodes):
        nt.nodes.remove(nd)
    nt.links.new(nt.nodes.new("ShaderNodeHoldout").outputs[0], nt.nodes.new("ShaderNodeOutputMaterial").inputs["Surface"])
    return m


def terrain(G, x0, x1, y0, y1, z=0.0, sub=6):
    """The drawn ground held out over tiles x0..x1, y0..y1."""
    import falls as FL
    at = drawn(heights())
    xs, ys = np.linspace(x0, x1, int((x1 - x0) * sub) + 1), np.linspace(y0, y1, int((y1 - y0) * sub) + 1)
    V = [G(x, y, at(x, y) + z) for x in xs for y in ys]
    o = FL.mesh("holdout_land", np.array([tuple(v) for v in V]), FL.grid(len(xs), len(ys)), holdout())
    o["model_only"] = True
    return o


def land(RB, at0):
    """What the works' and the house's shadows fall on (render_passes' `catcher`), at0 the tile the scene stands on: level with the yard, but
    for the race and the stream down in their cut. (On a level alone the race's wall, all of it below the yard, had no shadow; on the land
    as it is, the house's climbed the cliff behind it and dimmed the hills.)"""
    import falls as FL
    at = drawn(heights())
    xs, ys = np.linspace(196.5, 262.5, 133), np.linspace(20.5, 76.5, 113)
    V = [tuple(RB.g2w(x - at0[0], y - at0[1], min(at(x, y), 0.0) if 224.6 <= x <= 234.4 and 46.4 <= y <= 57.6 else 0.0)) for x in xs for y in ys]
    o = FL.mesh("land", np.array(V), FL.grid(len(xs), len(ys)), holdout())
    o.data.materials.clear()
    o.hide_render = True
    return o


def fill_light(sc, energy=FILL):
    import bpy
    li = bpy.data.lights.new("fill", "SUN")
    li.energy, li.use_shadow = energy, False
    o = bpy.data.objects.new("fill", li)
    o.rotation_euler = FILL_ROT
    sc.collection.objects.link(o)


def unseen(o, shadow=True):
    """Out of the picture, still in its light; out of the shadow passes too unless `shadow`."""
    o.visible_camera = False
    if not shadow:
        o["model_only"] = True
    return o


def grey(skip=()):
    """RENDER_GREY: the target panel's shapes: everything grey but the water."""
    import bpy
    m = bpy.data.materials.new("grey")
    m.use_nodes = True
    m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.4, 0.4, 0.4, 1)
    m.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.85
    for o in bpy.data.objects:
        if o.type == "MESH" and o not in skip and not o.name.startswith("holdout"):
            o.data.materials.clear()
            o.data.materials.append(m)


# ------------------------------------------------------------------ the wheel

def granite(RB, name, rgb):
    """The quay's dressed stone (render_rocks.py `granite_image`): one slab's grain, for blocks too big for a photo of rubble."""
    import shutil
    import render_rocks as RR
    if not os.path.exists(RB.tex_path("granite")):
        shutil.copy(RR.granite_image(), RB.tex_path("granite"))
    return paler(RB.mat_image(name, "granite", rough=0.92), rgb)


def paler(m, rgb):
    """The photo's colour times rgb: the town's timber is near black, and black in the shade here (the sweep's fault at 227:53)."""
    nt = m.node_tree
    base = nt.nodes["Principled BSDF"].inputs["Base Color"]
    v = nt.nodes.new("ShaderNodeVectorMath")
    v.operation = "MULTIPLY"
    nt.links.new(base.links[0].from_socket, v.inputs[0])
    v.inputs[1].default_value = rgb
    nt.links.new(v.outputs[0], base)
    return m


def wet_wood(RB, name, tex, weed=0.6, rgb=(3.0, 2.45, 1.95)):
    """The town's timber worn by water: smoother, green weed in patches that belong to the wood (they turn with it)."""
    m = paler(RB.mat_image(name, tex, rough=0.55), rgb)
    nt = m.node_tree
    tc = nt.nodes.new("ShaderNodeTexCoord")
    n2 = nt.nodes.new("ShaderNodeTexNoise")
    n2.inputs["Scale"].default_value, n2.inputs["Detail"].default_value = 6.5, 6
    nt.links.new(tc.outputs["Object"], n2.inputs["Vector"])
    k = nt.nodes.new("ShaderNodeMath")
    k.operation, k.inputs[1].default_value = "MULTIPLY", weed
    nt.links.new(RB._ramp(nt, n2.outputs["Fac"], 0.52, 0.66), k.inputs[0])
    RB._mixcol(m, k.outputs[0], (0.036, 0.052, 0.016))
    return m


def masonry(RB, W, u0, u1, v0, v1, z0, z1, rng, batter=0.0, wet=0.4):
    """A pier of the house's rubble, wet at its foot, drawn in by `batter` m a side to its top."""
    st = RB.mat_image("pier", "rubble")
    RB.weather(st, -0.85, 0.3, wet, 1.0, jitter=0.3)
    RB.moss(st)
    span, out, k = 4 * RB.TILE_M * math.sqrt(2), [], 0.0
    ring = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
    mu, mv = (u0 + u1) / 2, (v0 + v1) / 2
    for p, q in zip(ring, ring[1:] + ring[:1]):
        L_ = math.dist(p, q)
        n, m = max(2, int(L_ / 0.13)), max(3, int((z1 - z0) / 0.13))
        V, UV = [], []
        for i in range(n + 1):
            for j in range(m + 1):
                u, v = p[0] + (q[0] - p[0]) * i / n, p[1] + (q[1] - p[1]) * i / n
                b = batter * (j / m)
                b0 = (rng.uniform(-0.018, 0.018) if 0 < i < n else 0.0)
                V.append(W(u - math.copysign(b + b0, u - mu), v - math.copysign(b + b0, v - mv), z0 + (z1 - z0) * j / m))
                UV.append(((k + L_ * i / n) / span, (z0 + (z1 - z0) * j / m) / span))
        F = [(i * (m + 1) + j, (i + 1) * (m + 1) + j, (i + 1) * (m + 1) + j + 1, i * (m + 1) + j + 1) for i in range(n) for j in range(m)]
        out.append(RB.mesh_from("pier", V, F, st, lambda i_, UV=UV: UV[i_]))
        k += L_
    return out


RACE = (5.3, 5.86, -3.55, 4.15)          # its outer wall: u0, u1, v0, v1 (m from the house's middle); the wheel's pier stands into it


def race(RB, G):
    """The race's stone trough (owner: "this section looks shallow, if it was in a stone trough"): a wall down its stream side and one
    across its head, of the pier's rubble under worn capstones; the house's foot is its other side."""
    M, rng = RB.TILE_M * math.sqrt(2), np.random.default_rng(1802)
    W = lambda u, v, z: G(CENTRE[0] + u / M, CENTRE[1] + v / M, z)
    u0, u1, v0, v1 = RACE
    A, Vd = (W(1, 0, 0) - W(0, 0, 0)).normalized(), (W(0, 1, 0) - W(0, 0, 0)).normalized()
    out = masonry(RB, W, u0, u1, v0, v1, -1.4, -0.2, rng, 0.03, 0.22) + masonry(RB, W, 3.55, u1, v0 - 0.1, v0 + 0.42, -1.4, -0.1, rng, 0.02, 0.22)
    caps = [granite(RB, "racecap%d" % k, tuple(c * t for c in (1.0, 0.95, 0.86))) for k, t in enumerate((0.78, 0.98, 1.2, 1.42))]
    for m in caps:
        RB.weather(m, -0.4, 0.1, 0.8, 1.0, jitter=0.4)

    def slab(along, mid, half, q, e, z, tone=None, broken=1.0):                        # sawn flat and square: with round worn arrises and moss they were sandbags (owner)
        t0, t1 = rng.uniform(-0.008, 0.008, 2)
        a, b = ((mid, q + 0.007), (mid, e - 0.007)) if along else ((q + 0.007, mid), (e - 0.007, mid))
        out.append(RB.hewn("racecap", W(*a, z + t0), W(*b, z + t1), A if along else Vd, half - 0.004, 0.05, caps[int(rng.integers(4)) if tone is None else tone], rng, chamf=0.009 * broken,
                           jit=0.004 * broken, worn=0.002 * broken, real=1.6))
    for along in (True, False):
        q, end = (v0 + 0.42, v1 - 1.62) if along else (3.62, u1 + 0.05)
        c, w_, top = ((u0 + u1) / 2, 0.33, -0.15) if along else (v0 + 0.16, 0.31, -0.05)
        while q < end - 0.2:
            e = min(end, q + rng.uniform(0.38, 1.25))
            e = end if end - e < 0.3 else e
            z, cut = top + rng.uniform(-0.018, 0.018), rng.uniform(-0.35, 0.35) * w_
            r = rng.random()
            if r < 0.5:                                        # one slab across the wall, or two of them; none left out (owner: "One of the slabs is missing")
                slab(along, c + rng.uniform(-0.02, 0.02), w_, q, e, z)
            else:
                slab(along, c + (cut - w_) / 2, (w_ + cut) / 2, q, e, z)
                slab(along, c + (cut + w_) / 2, (w_ - cut) / 2, q, e, z + rng.uniform(-0.015, 0.015))
            q = e
    c = (u0 + u1) / 2                                          # its lower end, wet and broken: a long slab, a short one split, a corner gone and lying by it
    slab(True, c - 0.01, 0.33, v1 - 1.62, v1 - 0.58, -0.155, 0, 2.0)
    slab(True, c - 0.12, 0.2, v1 - 0.57, v1 + 0.04, -0.18, 1, 2.5)
    slab(True, c + 0.2, 0.115, v1 - 0.57, v1 - 0.2, -0.165, 0, 2.5)
    out.append(RB.hewn("racecap", W(c + 0.16, v1 - 0.14, -0.2), W(c + 0.27, v1 + 0.03, -0.235), A, 0.07, 0.04, caps[0], rng, chamf=0.02, jit=0.012, worn=0.01, real=1.6))
    return out


def race_foot(RB, G):
    """Stone packed against the trough wall's foot on the stream's side, thick at its lower end where the stream comes round it: the wall
    is seen to stand in the bank (owner: "makes it look like a floating asset")."""
    rng = np.random.default_rng(1803)
    u0, u1, v0, v1 = RACE
    spots = []
    v = v0 + 0.9
    while v < v1 - 0.9:                                        # in clusters, bare earth between them
        for _ in range(int(rng.integers(2, 6))):
            spots.append((u1 + rng.uniform(0.0, 0.2), v + rng.uniform(-0.3, 0.3), rng.uniform(0.12, 0.3)))
        v += rng.uniform(0.6, 1.25)
    for _ in range(9):
        spots.append((u1 + rng.uniform(-0.02, 0.32), rng.uniform(v1 - 1.1, v1 + 0.1), rng.uniform(0.16, 0.42)))
    for u, w, s in ((u0 + 0.12, v1 + 0.16, 0.34), (u0 + 0.42, v1 + 0.2, 0.5), (u1 + 0.1, v1 + 0.12, 0.44), (u0 + 0.22, v1 + 0.42, 0.22), (u1 + 0.32, v1 + 0.3, 0.26)):
        spots.append((u, w, s))
    foot_stones(RB, G, spots, rng)


def foot_stones(RB, G, spots, rng, dark=1.0):
    """River stone lying on the drawn ground, a little sunk: (u, v, its length), m from the house's middle."""
    M, at, root = RB.TILE_M * math.sqrt(2), drawn(heights()), RB.props3d.prop_root("foot_stones", 0)
    for u, v, s in spots:
        x, y = CENTRE[0] + u / M, CENTRE[1] + v / M
        p = G(x, y, at(x, y))
        RB.props3d.scan(("boulder_01", "rock_07")[int(rng.integers(2))], (s, s * rng.uniform(0.7, 1.05), s * rng.uniform(0.55, 0.85)), tuple(p), root,
                        float(rng.uniform(0, 360)), (float(rng.uniform(-12, 12)), float(rng.uniform(-12, 12))), sink=s * float(rng.uniform(0.15, 0.3)))
    river_stone([o for o in root.children_recursive if o.type == "MESH"], dark)


def river_stone(objs, dark):
    """The scans' photographs (pink and pale) taken to the stream's own stone: grey-green, dark with wet."""
    for m in {s.material for o in objs for s in o.material_slots if s.material}:
        nt = m.node_tree
        inp = nt.nodes["Principled BSDF"].inputs["Base Color"] if "Principled BSDF" in nt.nodes else next(
            n for n in nt.nodes if n.type == "BSDF_PRINCIPLED").inputs["Base Color"]
        src = inp.links[0].from_socket
        hs, mx = nt.nodes.new("ShaderNodeHueSaturation"), nt.nodes.new("ShaderNodeMix")
        hs.inputs["Saturation"].default_value = 0.3
        mx.data_type, mx.blend_type = "RGBA", "MULTIPLY"
        mx.inputs[0].default_value = 1.0
        mx.inputs[7].default_value = (0.42 * dark, 0.44 * dark, 0.375 * dark, 1)
        nt.links.new(src, hs.inputs["Color"])
        nt.links.new(hs.outputs["Color"], mx.inputs[6])
        nt.links.new(mx.outputs[2], inp)


def race_water(RB, G):
    """The trough's water: dark and deep between its walls, hardly moving, thinning out where it opens into the stream."""
    import falls as FL
    M, at = RB.TILE_M * math.sqrt(2), drawn(heights())
    x0, x1 = CENTRE[0] + 3.6 / M, CENTRE[0] + (RACE[0] + 0.1) / M
    X, Y = np.meshgrid(np.linspace(x0, x1, 30), np.linspace(47.4, 55.8, 138), indexing="ij")
    P = np.array([[tuple(G(x, y, at(x, y) + 0.03)) for x, y in zip(*r)] for r in zip(X, Y)])
    end = 55.0 + 0.25 * np.sin(X * 5.1) + 0.12 * np.sin(X * 13 + 1)
    cov = 0.93 * FL.smooth((end + 0.35 - Y) / 1.1) * FL.smooth((X - Y - 173.4) / 0.9)      # (gone before the picture's left edge: it ended in a line)
    S_, L_ = (X - x0) * M, (Y - 47.4) * M
    wt = 0.05 + 0.1 * FL.smooth((Y - 51.5) / 2)
    return sheet("fallwater_race", P, wt, 0 * wt + 1.0, cov, (Y - 47.4) * 0.9, S_, np.stack([S_, L_], -1),
                 FL.water_mat("fallwater_race", (0.010, 0.017, 0.015), (0.10, 0.13, 0.115), 2.2, 0.5), run=0.3)


def wheel(RB, tex, seed=89):
    """The wheel about its axle: `turn(angle)` sets it, a dict of its objects: turning, rim (the near one), still (its pier)."""
    import bpy
    from mathutils import Matrix, Vector
    rng, DEEP_ = np.random.default_rng(seed + 303), 0.36                       # (the buckets' depth, m)
    M = RB.TILE_M * math.sqrt(2)
    W = lambda u, v, z: RB.g2w(u / M, v / M, z)
    wood, pale = wet_wood(RB, "wheel", tex, 0.5, (4.6, 3.9, 3.2)), wet_wood(RB, "wheel_rim", tex, 0.35, (6.6, 5.8, 4.9))      # (its rims and boards worn silver)
    iron = RB.aged_metal("wheel_iron", (0.07, 0.055, 0.045), (0.15, 0.085, 0.045), 0.68, 0.5)
    hw = HALF_U * M
    A, Vd, Z = (W(1, 0, 0) - W(0, 0, 0)).normalized(), (W(0, 1, 0) - W(0, 0, 0)).normalized(), Vector((0, 0, 1))
    uc = hw + 0.22 + WHEEL_W / 2
    ue = uc + WHEEL_W / 2 + 0.42
    at = lambda u, r, a: W(u, WHEEL_V + r * math.cos(a), WHEEL_Z + r * math.sin(a))
    S = math.tau / SECTORS
    one, near = [], []
    for side in (-1, 1):
        us, new = uc + side * (WHEEL_W / 2 - 0.06), []
        for k in range(2):                                                    # felloes, two to an eighth, a strap over each joint
            a0, a1 = (k - 0.03) / 2 * S, (k + 1.03) / 2 * S
            am, r = (a0 + a1) / 2, WHEEL_R - DEEP_ / 2
            for b0, b1 in ((a0, am), (am, a1)):                               # (each in two, to follow the round)
                new.append(RB.hewn("felloe", at(us, r, b0 - 0.012), at(us, r, b1 + 0.012), A, 0.045, DEEP_ / 2 + 0.01, pale, rng, chamf=0.018, jit=0.007,
                                   worn=0.004, real=1.2))
            new.append(RB.hewn("strap", at(us + side * 0.047, r - 0.15, a0 + 0.02), at(us + side * 0.047, r + 0.15, a0 + 0.02), Vd, 0.05, 0.008, iron,
                               rng, chamf=0.003, jit=0.001, worn=0.002))
        a = 0.31 * S
        new.append(RB.hewn("spoke", at(us, 0.2, a), at(us, WHEEL_R - DEEP_ + 0.04, a), A, 0.05, 0.075, wood, rng, chamf=0.014, jit=0.008, worn=0.008, real=1.2))
        c0, c1 = at(us - 0.1, 0.2, a), at(us + 0.1, 0.2, a)                    # the hub's eighth, banded
        tv = (at(us, 0.2, a + 0.1) - at(us, 0.2, a - 0.1)).normalized()
        new.append(RB.hewn("hub", c0, c1, tv, 0.105, 0.09, wood, rng, chamf=0.008, jit=0.0, worn=0.004, real=1.2))
        for d in (-0.075, 0.075):
            new.append(RB.hewn("band", at(us + d - 0.02, 0.245, a), at(us + d + 0.02, 0.245, a), tv, 0.112, 0.05, iron, rng, chamf=0.002, jit=0.0, worn=0.0))
        one += new
        near += [o for o in new if o.name.startswith(("felloe", "strap"))] if side > 0 else []
    for k in range(3):                                                        # closed buckets: a board leaning out from the sole, the sole behind it
        a, worn = (k + 0.4) / 3 * S, (0.0, 0.05, 0.015)[k]
        p, q = at(uc, WHEEL_R - DEEP_ + 0.01, a), at(uc, WHEEL_R - 0.01 - worn, a + 0.15)
        c_, e_, h_ = (p + q) / 2, (q - p).normalized(), A * (WHEEL_W / 2 - 0.1)
        one.append(RB.hewn("bucket", c_ - h_, c_ + h_, e_, (q - p).length / 2, 0.018, pale, rng, chamf=0.007, jit=0.008, worn=0.004, real=1.2))
        am, rs = a + S / 6, WHEEL_R - DEEP_ - 0.005
        tv = (at(uc, rs, am + 0.05) - at(uc, rs, am - 0.05)).normalized()
        one.append(RB.hewn("sole", at(uc, rs, am) - h_, at(uc, rs, am) + h_, tv, rs * math.tau / 48 + 0.004, 0.016, wood, rng, chamf=0.005, jit=0.004,
                           worn=0.002, real=1.2))
    a = 0.31 * S
    tv = (at(uc, 0.1, a + 0.1) - at(uc, 0.1, a - 0.1)).normalized()
    one.append(RB.hewn("shaft", at(hw - 0.15, 0.1, a), at(ue + 0.14, 0.1, a), tv, 0.062, 0.06, wood, rng, chamf=0.004, jit=0.0, worn=0.003, real=1.2))
    ctr = W(uc, WHEEL_V, WHEEL_Z)
    copies = []
    for o in one:
        for k in range(SECTORS):
            q = o if k == 0 else bpy.data.objects.new(o.name, o.data)
            if k:
                bpy.context.scene.collection.objects.link(q)
            copies.append((q, k, o in near))

    def turn(ang):
        for q, k, _ in copies:                 # (the grid's axes are left-handed in the world: its angle runs the other way about A)
            q.matrix_world = Matrix.Translation(ctr) @ Matrix.Rotation(-(k * S + ang), 4, A) @ Matrix.Translation(-ctr)
    turn(0.0)
    still = masonry(RB, W, ue - 0.27, ue + 0.27, WHEEL_V - 0.52, WHEEL_V + 0.52, -1.4, WHEEL_Z - 0.32, rng, 0.07)
    still += [RB.hewn("cope", W(ue, WHEEL_V - 0.55, WHEEL_Z - 0.27), W(ue, WHEEL_V + 0.55, WHEEL_Z - 0.27), A, 0.3, 0.06, granite(RB, "cope", (0.95, 0.88, 0.78)), rng,
                      chamf=0.03, jit=0.015, worn=0.02),
              RB.hewn("bearing", W(ue, WHEEL_V - 0.34, WHEEL_Z - 0.15), W(ue, WHEEL_V + 0.34, WHEEL_Z - 0.15), A, 0.13, 0.07, wood, rng),
              RB.hewn("cap", W(ue - 0.03, WHEEL_V - 0.2, WHEEL_Z + 0.14), W(ue - 0.03, WHEEL_V + 0.2, WHEEL_Z + 0.14), A, 0.06, 0.02, iron, rng, chamf=0.01)]
    for dv in (-1, 1):
        still.append(RB.hewn("cheek", W(ue - 0.02, WHEEL_V + dv * 0.17, WHEEL_Z - 0.12), W(ue - 0.02, WHEEL_V + dv * 0.17, WHEEL_Z + 0.13), A, 0.07, 0.035, iron, rng, chamf=0.01))
    return dict(turn=turn, moving=[q for q, _, _ in copies], rim=[q for q, _, n in copies if n], still=still, uc=uc, W=W)


def house_shade(RB):
    """The house as a plain block, never seen: the wheel's and the launder's light comes past it."""
    M = RB.TILE_M * math.sqrt(2)
    u, v, e, r = HALF_U * M, 4 * M, 5.3, 8.2
    W = lambda a, b, z: RB.g2w(a / M, b / M, z)
    V = [W(s * u, t * v, z) for z in (-1.0, e) for s, t in ((-1, -1), (1, -1), (1, 1), (-1, 1))] + [W(0, -v, r), W(0, v, r)]
    F = [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 8), (6, 7, 9), (5, 6, 9, 8), (7, 4, 8, 9)]
    return unseen(RB.mesh_from("shade", V, F, RB.mat_colour("shade", (0.2, 0.18, 0.15), 0.9), lambda i: (0.0, 0.0)), shadow=False)


def froth(RB, G, at, x0, x1, y0, y1, amount, t0, seed):
    """White water lying on the race: amount(x, y) 0 to 1."""
    import falls as FL
    rng = np.random.default_rng(seed)
    X, Y = np.meshgrid(np.linspace(x0, x1, 30), np.linspace(y0, y1, 70), indexing="ij")
    p = rng.uniform(0, 6.3, 4)
    al = np.vectorize(amount)(X, Y) * (1 + 0.3 * np.sin(X * 9 + Y * 2.3 + p[0]) + 0.25 * np.sin(Y * 5.1 - X * 4 + p[1]))
    al = np.clip(al, 0, 1) * FL.smooth((X - x0) / 0.25) * FL.smooth((x1 - X) / 0.25)
    V = np.array([tuple(G(x, y, at(x, y) + 0.02 + 0.05 * a)) for x, y, a in zip(X.ravel(), Y.ravel(), al.ravel())])
    fl = np.stack([al * 0.85, np.clip((t0 + (Y - y0) / 0.9) / FL.FLOW_T, 0, 1), np.clip((X - x0 + 0.5) / FL.FLOW_U, 0, 1), np.ones_like(X)], -1).reshape(-1, 4)
    return FL.mesh("froth", V, FL.grid(*X.shape), FL.soft_white("froth", 6.0, 1.7, 1.25, -0.42, 0.86), None,
                   np.stack([0 * X + 0.52, 0 * X + 0.58, 0 * X + 0.575, al], -1).reshape(-1, 4), fl)


def sheet(name, P, white, whole, cover, t, s, uv, mat, run=1.0):
    """A sheet of falling water from arrays (across, along); run: how much its streaks show as they slide."""
    import falls as FL
    fl = np.stack([np.clip(cover * run, 0, 1), np.clip(t / FL.FLOW_T, 0, 1), np.clip(s / FL.FLOW_U, 0, 1), np.ones_like(t)], -1).reshape(-1, 4)
    return FL.mesh(name, P.reshape(-1, 3), FL.grid(*t.shape), mat, uv.reshape(-1, 2), np.stack([white, whole, 0 * whole, cover], -1).reshape(-1, 4), fl)


def strands(rng, S, F, wide, across=16, along=5):
    """0-1 over a sheet: threads down it, each breaking where it likes (value noise long down the fall; two sines made a checkerboard)."""
    def noise(n, m):
        g = rng.random((n + 3, m + 3))
        x, y = (S / wide + 0.5) * n, F * m
        i, j = np.clip(x.astype(int), 0, n), np.clip(y.astype(int), 0, m)
        u, v = (lambda t: t * t * (3 - 2 * t))(np.clip(x - i, 0, 1)), (lambda t: t * t * (3 - 2 * t))(np.clip(y - j, 0, 1))
        return (g[i, j] * (1 - u) + g[i + 1, j] * u) * (1 - v) + (g[i, j + 1] * (1 - u) + g[i + 1, j + 1] * u) * v
    return 0.62 * noise(across, along) + 0.38 * noise(across * 2 + 3, along * 2 - 1)


def run_off(RB, wh, at):
    """The water on the wheel: the launder's spill on to the paddles, what falls off them as they rise, the race's white."""
    import falls as FL
    rng = np.random.default_rng(180)
    G = lambda x, y, z: RB.g2w(x - CENTRE[0], y - CENTRE[1], z)
    M, W, uc, obs = RB.TILE_M * math.sqrt(2), wh["W"], wh["uc"], []
    low = -0.8
    a, b = (np.array(LAUNDER[k]) for k in "ab")
    d = (b - a) / np.linalg.norm(b - a)
    n_ = np.array([-d[1], d[0]])
    for q in range(2):                                          # what the launder pours on the crown, and a looser sheet over it
        S, T = np.meshgrid(np.linspace(-LAUNDER["half"] + 0.03, LAUNDER["half"] - 0.03, 22), np.linspace(-0.12, 0.33 + 0.05 * q, 40), indexing="ij")
        v0 = 1.5 + 0.45 * q + 0.12 * np.sin(S * 11 + q)
        tf = np.maximum(T, 0)
        fwd = v0 * T / M
        P = np.array([[tuple(G(b[0] + d[0] * f + n_[0] * s / M, b[1] + d[1] * f + n_[1] * s / M, LAUNDER["z"][1] + 0.01 + 0.04 * q - 0.2 * t - 4.9 * t * t))
                       for f, s, t in zip(*r)] for r in zip(fwd, S, tf)])
        wt = np.clip(0.25 + 2.2 * tf + 0.3 * q, 0, 1)
        cov = FL.smooth((LAUNDER["half"] - 0.02 - np.abs(S) + 0.05 * np.sin(T * 30 + S * 9)) / 0.1) * FL.smooth((T + 0.12) / 0.08) * (1 - 0.35 * q)
        arc = np.cumsum(np.concatenate([np.zeros((22, 1)), np.hypot(np.diff(fwd * M, axis=1), np.diff(4.9 * tf * tf, axis=1))], 1), 1)
        obs.append(sheet("fallwater_spill%d" % q, P, wt, 1 - 0.7 * FL.smooth((wt - 0.2) / 0.6), cov, T + 5.4, S + 0.5, np.stack([S + 3 * q, arc], -1),
                         FL.water_mat("fallwater_spill%d" % q, FL.DEEP, FL.PALE, 8.0, 1.2)))
    S, B = np.meshgrid(np.linspace(-WHEEL_W / 2 + 0.1, WHEEL_W / 2 - 0.1, 60), np.linspace(math.radians(88), math.radians(-52), 160), indexing="ij")
    f = (B[0, 0] - B) / (B[0, 0] - B[0, -1])                    # the full buckets going down toward the yard, slopping over
    P = np.array([[tuple(W(uc + s, WHEEL_V + (WHEEL_R + 0.015) * math.cos(a_), WHEEL_Z + (WHEEL_R + 0.015) * math.sin(a_))) for s, a_ in zip(*r)] for r in zip(S, B)])
    cov = FL.smooth((strands(rng, S, f, WHEEL_W) - 0.56 + 0.32 * np.exp(-(f / 0.3) ** 2)) / 0.24) * (0.62 + 0.38 * np.exp(-(f / 0.3) ** 2)) * FL.smooth((WHEEL_W / 2 - 0.1 - abs(S)) / 0.08) * FL.smooth((1 - f) / 0.08)
    obs.append(sheet("fallwater_slop", P, 0.72 + 0 * f, 0.3 + 0 * f, np.clip(cov, 0, 1), 5.7 + f * 1.6, S + 0.5, np.stack([S + 9, f * 5], -1), FL.water_mat("fallwater_slop", FL.DEEP, FL.PALE, 10.0, 0.9)))
    for i, (deg, much) in enumerate(((-22, 0.45), (-38, 0.85), (-54, 1.0), (-70, 1.0), (-86, 0.7))):      # and emptying as they turn under
        th = math.radians(deg)
        v, z0 = WHEEL_V + (WHEEL_R - 0.02) * math.cos(th), WHEEL_Z + (WHEEL_R - 0.02) * math.sin(th)
        fall = math.sqrt(max(0.05, z0 - low) / 4.9)
        S, T = np.meshgrid(np.linspace(-WHEEL_W / 2 + 0.07, WHEEL_W / 2 - 0.05, 40), np.linspace(0, fall, 60), indexing="ij")
        P = np.array([[tuple(W(uc + s, v + 0.12 * t, z0 - 4.9 * t * t)) for s, t in zip(*r)] for r in zip(S, T)])
        f = T / fall
        cov = np.clip(much * FL.smooth((strands(rng, S, f, WHEEL_W, 14, 2) - 0.36 - 0.12 * f) / 0.25), 0, 1) * FL.smooth(f / 0.04)
        arc = 4.9 * T * T
        obs.append(sheet("fallwater_off%d" % i, P, 0.45 + 0.3 * f, 0.62 - 0.35 * f, cov, T + 0.3 * i, S + 0.5, np.stack([S + 1.7 * i, arc], -1),
                         FL.water_mat("fallwater_off%d" % i, FL.DEEP, FL.PALE, 13.0, 1.1)))
    yw = CENTRE[1] + WHEEL_V / M

    def amount(x, y):
        e = lambda c, w0: math.exp(-((y - c) / w0) ** 2)
        k = 1.0 if x < 227.65 else math.exp(-((x - 227.65) / 0.35) ** 2)
        tail = 0.55 * math.exp(-(y - yw - 1.6) / 1.1) if y > yw + 1.6 else 0.0
        return k * (0.55 + 0.45 * math.sin(x * 5.3 + y * 3.1) * math.sin(y * 4.7 - x * 2.2)) * min(1.0, 0.25 * e(yw + 0.1, 0.6) + 1.15 * e(yw + 1.2, 0.55) + tail)
    obs.append(froth(RB, G, at, 226.55, 228.45, yw - 2.4, yw + 3.4, amount, 0.4, 7))
    return obs


def lit_ground(RB, z):
    """The ground's bounce, unseen (render_passes' first pass)."""
    import bpy
    bpy.ops.mesh.primitive_plane_add(size=120, location=(0, 0, z))
    o = bpy.context.active_object
    o.name = "Plane"
    o.data.materials.append(RB.mat_colour("bounce", RB.props3d.GROUND_RGB, 1.0))
    o.visible_camera = False


def still(sc, tmp, samples=32):
    import bpy
    import render_device
    from PIL import Image
    sc.cycles.samples = render_device.samples(samples)
    sc.cycles.sample_clamp_direct = sc.cycles.sample_clamp_indirect = 2.0          # (the sun's glint on wet wood: white specks)
    sc.render.filepath = os.path.join(tmp, "still.png")
    bpy.ops.render.render(write_still=True)
    return Image.open(sc.render.filepath).convert("RGBA").copy()


def sharp(img, k=55):
    from PIL import ImageFilter
    s = img.convert("RGB").filter(ImageFilter.UnsharpMask(radius=1, percent=k, threshold=0))
    s.putalpha(img.getchannel("A"))
    return s


def even_box(img, pad=2, by=4):
    x0, y0, x1, y1 = img.getchannel("A").point(lambda a: 255 if a > 6 else 0).getbbox()
    x0, y0 = max(0, x0 - pad) // 2 * 2, max(0, y0 - pad) // 2 * 2
    w, h = -(-(x1 + pad - x0) // by) * by, -(-(y1 + pad - y0) // by) * by
    return x0, y0, x0 + w, y0 + h


def write_flow(img, name):
    """rockflow_<name>_0.png, kept exact by an .import copied from a fall's."""
    img.save(os.path.join(OUT, "rockflow_%s_0.png" % name), optimize=True)
    src = open(os.path.join(OUT, "rockflow_rapids_x5_0.png.import")).read()
    p = os.path.join(OUT, "rockflow_%s_0.png.import" % name)
    if not os.path.exists(p):
        src = "\n".join(l for l in src.split("\n") if not l.startswith("uid="))
        open(p, "w").write(src.replace("rockflow_rapids_x5_0", "rockflow_%s_0" % name))


def render_wheel(anchors, tmp):
    """tiles/saltmere/mill_wheel.png (FRAMES pictures, four to a row) and mill_spill.png, the water on it."""
    import bpy
    import falls as FL
    import render_buildings as RB
    from PIL import Image
    cw, ch, ax, ay = 640, 760, 60, 330
    sc = RB.new_scene(cw, ch, ay, ax, 1.0)
    fill_light(sc, FILL * 1.5)
    wh = wheel(RB, "timber_dark")
    house_shade(RB)
    G = lambda x, y, z: RB.g2w(x - CENTRE[0], y - CENTRE[1], z)
    terrain(G, 226.5, 232.5, 47.5, 58.5, 0.01)
    lit_ground(RB, -0.85)
    if os.environ.get("RENDER_GREY"):
        grey()
    pics = []
    for f in range(FRAMES):
        wh["turn"](-f / FRAMES * math.tau / SECTORS)           # (over the crown toward the yard)
        pics.append(sharp(still(sc, tmp)))
    every = Image.new("L", (cw, ch))
    for p in pics:
        every = Image.fromarray(np.maximum(np.asarray(every), np.asarray(p.getchannel("A"))))
    m = Image.new("RGBA", (cw, ch))
    m.putalpha(every)
    x0, y0, x1, y1 = even_box(m)
    w, h = x1 - x0, y1 - y0
    strip = Image.new("RGBA", (w * 4, h * (FRAMES // 4)))
    for f, p in enumerate(pics):
        strip.paste(p.crop((x0, y0, x1, y1)), (f % 4 * w, f // 4 * h))
    strip.save(os.path.join(OUT, "mill_wheel.png"), optimize=True)
    anchors["saltmere/mill_wheel"] = [ax - x0, ay - y0, 1.0]
    print("mill_wheel", strip.size, "a frame", (w, h), flush=True)
    wh["turn"](0.0)
    hold = holdout()
    for o in wh["moving"] + wh["still"]:
        if o in wh["rim"] or o in wh["still"]:
            o.data = o.data.copy()
            o.data.materials.clear()
            o.data.materials.append(hold)
            o.name = "wheelrim"
        else:
            unseen(o)
    for o in race(RB, G):
        o.data.materials.clear()
        o.data.materials.append(hold)
        o.name = "wheelrace"
    water = run_off(RB, wh, drawn(heights()))
    img = still(sc, tmp)
    box = even_box(img)
    img.crop(box).save(os.path.join(OUT, "mill_spill.png"), optimize=True)
    write_flow(FL.quartered(FL.flow_pass(sc, tmp, water, box)), "mill")
    anchors["saltmere/mill_spill"] = [ax - box[0], ay - box[1], 1.0]
    print("mill_spill", img.crop(box).size, flush=True)


# ------------------------------------------------------------------ the launder

def render_launder(anchors, tmp):
    """rock_launder_0.png (a piece of World.ROCKS), its shadow and its flow: a plank trough from a sluice in the bank above the fall,
    down to the wheel's crown on four braced trestles, the last two in the race."""
    import falls as FL
    import render_buildings as RB
    from mathutils import Vector
    rng = np.random.default_rng(1801)
    w, d, mask = LAUNDER_FOOT
    c = (LAUNDER_AT[0] + (w - 1) / 2, LAUNDER_AT[1] + (d - 1) / 2)
    cw, ch, ax, ay = 1040, 1080, 440, 700
    sc = RB.new_scene(cw, ch, ay, ax, 1.0)
    fill_light(sc)
    G = lambda x, y, z: RB.g2w(x - c[0], y - c[1], z)
    M, at = RB.TILE_M * math.sqrt(2), drawn(heights())
    dry, wood = paler(RB.mat_image("launder", "timber_dark", rough=0.8), (3.1, 2.8, 2.45)), wet_wood(RB, "launder_wet", "timber_dark", 0.8, (2.8, 2.5, 2.15))
    RB.weather(dry, -0.8, 1.6, 0.6, 1.25, jitter=0.4)                       # (silvered up in the weather, dark at the foot)
    iron = RB.aged_metal("sluice_iron", (0.07, 0.055, 0.045), (0.15, 0.085, 0.045), 0.68, 0.5)
    a, b, (za, zb), half = np.array(LAUNDER["a"]), np.array(LAUNDER["b"]), LAUNDER["z"], LAUNDER["half"]
    L = float(np.linalg.norm(b - a)) * M
    dv = (b - a) / np.linalg.norm(b - a)
    nv = np.array([-dv[1], dv[0]]) * -1                  # (toward +x, the camera's right)
    P = lambda s, q, z=0.0: G(*(a + dv * s / M + nv * q / M), za + (zb - za) * s / L + z)      # s m along, q across, z over the water
    E, Z = (P(0, 1) - P(0, 0)).normalized(), Vector((0, 0, 1))
    s_at = lambda y: (y - a[1]) / dv[1] * M
    cuts = [0.05] + [s_at(y) + rng.uniform(-0.12, 0.12) for y in BENTS] + [L]      # a length of trough from trestle to trestle, each lodged a little otherwise
    for i, (s0, s1) in enumerate(zip(cuts, cuts[1:])):
        o = rng.uniform(-0.014, 0.014, 4)
        RB.hewn("trough", P(s0 - 0.04, o[0], -0.235), P(s1 + 0.05, o[1], -0.235), E, half + 0.05, 0.025, wood, rng, chamf=0.008, jit=0.006, sag=0.03)
        for g in (-1, 1):
            hi = rng.uniform(0.155, 0.185)
            RB.hewn("trough_side", P(s0 - 0.05, g * (half + 0.03) + o[2], -0.05), P(s1 + 0.06, g * (half + 0.03) + o[3], -0.05), Z, hi, 0.028,
                    wood if g > 0 else dry, rng, chamf=0.01, jit=0.01, sag=0.026)
            RB.hewn("stringer", P(s0 - 0.12, g * (half - 0.04), -0.34), P(min(s1 + 0.12, L - 0.62), g * (half - 0.04), -0.34), Z, 0.075, 0.055, dry, rng, chamf=0.014, sag=0.03)
    s = 0.8
    while s < L - 0.1:                                   # clamps up its sides, a tie across most of them
        for g in (-1, 1):
            RB.hewn("clamp", P(s, g * (half + 0.085), -0.33), P(s, g * (half + 0.08), 0.18), E, 0.03, 0.045, wood, rng, chamf=0.008)
        if rng.random() < 0.7:
            RB.hewn("tie", P(s, -half - 0.13, 0.17), P(s, half + 0.13, 0.17), Z, 0.028, 0.045, dry, rng, chamf=0.008)
        s += rng.uniform(0.55, 0.95)
    legs = []                                            # the trestles: two splayed legs, a cap, a girt and crossed braces
    for y in BENTS:
        s, spl = s_at(y), 0.34 + 0.05 * (za - zb)
        ft = [a + dv * (s + rng.uniform(-0.08, 0.08)) / M + nv * g * (half + spl) / M for g in (-1, 1)]
        ends = []
        for g, f in zip((-1, 1), ft):
            z = min(at(*f), 0.45) - 0.3
            top = P(s, g * (half + 0.06), -0.46)
            RB.hewn("trestle", G(f[0], f[1], z), top, E, 0.08, 0.08, dry, rng, chamf=0.018, jit=0.012)
            ends.append((G(f[0], f[1], z + 0.4), top))
        legs.append((s, ends))
        RB.hewn("cap", P(s, -half - 0.32, -0.47), P(s, half + 0.32, -0.47), Z, 0.07, 0.085, dry, rng, chamf=0.016)
        ln = lambda g, f: ends[g][0].lerp(ends[g][1], f)
        RB.hewn("girt", ln(0, 0.47) - E * 0.12, ln(1, 0.47) + E * 0.12, Z, 0.05, 0.035, dry, rng, chamf=0.01)
        for lo, hi in ((0.03, 0.46), (0.49, 0.95)):
            RB.hewn("brace", ln(0, lo), ln(1, hi), Z, 0.05, 0.026, dry, rng, chamf=0.008)
            RB.hewn("brace", ln(1, lo), ln(0, hi), Z, 0.05, 0.026, dry, rng, chamf=0.008)
    for (s0, e0), (s1, e1) in zip(legs, legs[1:]):       # and braces from trestle to trestle, crossed on the side toward the camera
        for g in (1, 0):
            RB.hewn("sway", e0[g][0].lerp(e0[g][1], 0.12), e1[g][0].lerp(e1[g][1], 0.93), Z, 0.05, 0.028, dry, rng, chamf=0.008, sag=0.02)
            if g:
                RB.hewn("sway", e0[g][0].lerp(e0[g][1], 0.93), e1[g][0].lerp(e1[g][1], 0.12), Z, 0.05, 0.028, dry, rng, chamf=0.008, sag=0.02)
    s = L - 0.95                                         # its last length hangs from a beam out of the house's wall
    q0 = a + dv * s / M
    zz = za + (zb - za) * s / L
    RB.hewn("bracket", G(226.45, q0[1], zz - 0.36), G(q0[0] + 0.55, q0[1], zz - 0.36), Z, 0.07, 0.07, dry, rng, chamf=0.016)
    s = 0.75                                             # the sluice: two posts and a head, its gate drawn up on an iron rack
    for g in (-1, 1):
        RB.hewn("sluice_post", P(s, g * (half + 0.14), -0.7), P(s, g * (half + 0.12) + 0.015, 1.12 + 0.05 * g), E, 0.075, 0.075, dry, rng, chamf=0.02)
    RB.hewn("sluice_head", P(s, -half - 0.34, 1.0), P(s, half + 0.36, 1.02), Z, 0.065, 0.085, dry, rng, chamf=0.02)
    for z in (0.33, 0.54):
        RB.hewn("sluice_gate", P(s + 0.05, -half - 0.05, z), P(s + 0.05, half + 0.05, z + 0.01), Z, 0.1, 0.022, wood, rng, chamf=0.006)
    RB.hewn("sluice_rack", P(s + 0.05, 0.02, 0.3), P(s + 0.05, 0.02, 1.38), E, 0.028, 0.014, iron, rng, chamf=0.004)
    RB.hewn("sluice_lever", P(s + 0.1, 0.05, 1.12), P(s + 0.62, 0.3, 1.28), Z, 0.024, 0.024, dry, rng, chamf=0.006)
    S, Q = np.meshgrid(np.linspace(-0.3, L + 0.02, 220), np.linspace(-half, half, 12), indexing="ij")
    S, Q = S.T, Q.T                                      # (across, along)
    V = np.array([[tuple(P(s_, q_, 0.012 * math.sin(s_ * 7 + q_ * 5))) for s_, q_ in zip(*r)] for r in zip(S, Q)])
    wt = np.clip(0.24 + 0.3 * np.exp(-((S - 0.95) / 0.3) ** 2) + 0.22 * np.sin(S * 1.9 + Q * 6) ** 2 + 0.25 * FL.smooth((S - L + 0.9) / 0.9), 0, 1)
    water = [sheet("fallwater", V, wt, 0 * wt + 1.0, FL.smooth((S + 0.3) / 0.35), S / 2.1, Q + 0.5, np.stack([Q, S], -1),
                   FL.water_mat("fallwater", FL.DEEP, FL.PALE, 5.0, 0.55))]
    for i, (s0, much, wide) in enumerate(((s_at(48.6), 0.7, 0.12), (cuts[4], 0.95, 0.2), (cuts[3] + 0.05, 0.55, 0.09))):     # it leaks at its joints, toward the camera
        N_, T = np.meshgrid(np.linspace(-wide, wide, 48), np.linspace(0, 1, 120), indexing="ij")
        x_, y_ = a + dv * s0 / M + nv * (half + 0.09) / M
        top_, bot = za + (zb - za) * s0 / L - 0.2, at(x_, y_) + 0.02
        Vl = np.array([[tuple(P(s0 + n_ * (1 - 0.25 * t_), half + 0.09 + 0.06 * t_)) for n_, t_ in zip(*r)] for r in zip(N_, T)])
        Vl[..., 2] = top_ - (top_ - bot) * T ** 2
        drop, cov = (top_ - bot) * T ** 2, 0 * T
        for _ in range(int(9 * wide / 0.2) + 2):
            c_, ln, w_ = rng.uniform(-wide, wide) * 0.85, rng.uniform(0.18, 0.95) * much, rng.uniform(0.012, 0.03)
            cov = np.maximum(cov, FL.smooth((w_ * (1 - drop / ln) - abs(N_ - c_ - 0.02 * np.sin(drop * 9 + c_ * 40))) / 0.014))
        t_ = T * math.sqrt((top_ - bot) / 4.9)
        water.append(sheet("fallwater_leak%d" % i, Vl, 0.5 + 0.2 * T, 0.5 - 0.25 * T, 0.85 * cov, t_, N_ + 0.5,
                           np.stack([N_ + i, 4.9 * t_ * t_], -1), FL.water_mat("fallwater_leak%d" % i, FL.DEEP, FL.PALE, 14.0, 1.1)))
    race(RB, G)
    race_foot(RB, G)
    water.append(race_water(RB, G))
    terrain(G, 225.5, 233.5, 43.6, 57.5, 0.01, sub=6)
    if os.environ.get("RENDER_GREY"):
        grey(water)
    finish_piece("launder", sc, tmp, anchors, water, (ax, ay), LAUNDER_FOOT + [0, 0], 0.2, land(RB, c))


def finish_piece(pid, sc, tmp, anchors, water, at, foot, ground_z, catcher=None):
    import falls as FL
    import render_buildings as RB
    from PIL import Image
    sc.cycles.sample_clamp_direct = sc.cycles.sample_clamp_indirect = 2.0
    img, shadow = RB.props3d.render_passes(sc, tmp, 32, ao_floor=0.1, ground_z=ground_z, model_z=-0.86, catcher=catcher)
    box = even_box(img)
    sharp(img.crop(box), 50).save(os.path.join(OUT, "rock_%s_0.png" % pid), optimize=True)
    fl = FL.quartered(FL.flow_pass(sc, tmp, water, box))
    write_flow(fl.resize((fl.width * 2 // 3, fl.height * 2 // 3), Image.BILINEAR), pid)      # (a sixth: it is lossless, four times a picture's memory)
    ys, xs = np.nonzero(shadow > 0)
    x0, y0 = max(0, xs.min() - 1), max(0, ys.min() - 1)
    sh = RB.props3d.shadow_image(shadow[y0:ys.max() + 2, x0:xs.max() + 2])      # (small: it is soft, and 0.4 MB whole)
    sh.resize((round(sh.width * SHADOW), round(sh.height * SHADOW)), 4).save(os.path.join(OUT, "rockshadow_%s_0.png" % pid), optimize=True)
    anchors["saltmere/rock_%s_0" % pid] = [at[0] - box[0], at[1] - box[1], 1.0]
    anchors["saltmere/rockshadow_%s_0" % pid] = [float(at[0] - x0) * SHADOW, float(at[1] - y0) * SHADOW, SHADOW]
    anchors["saltmere/rockfoot_" + pid] = foot
    print(pid, img.crop(box).size, flush=True)


# ------------------------------------------------------------------ the house (render_buildings.py)

def at_house(RB, hw, hd, foot_tex, iron, lamp):
    """What the house has of the works: its rubble carried down to the race's water along the wheel's wall, its corner in quoins, a lantern
    on a bracket by the wheel (LANTERN["glass2"]), and the wheel itself unseen, for its shadow."""
    M = RB.TILE_M * math.sqrt(2)
    W = lambda u, v, z: RB.g2w(u / M, v / M, z)
    G = lambda x, y, z: RB.g2w(x - CENTRE[0], y - CENTRE[1], z)
    st = RB.mat_image("mill_foot", foot_tex)
    RB.weather(st, -0.85, 0.5, 0.45, 1.0, jitter=0.3)
    RB.moss(st)
    rng = np.random.default_rng(180)
    out, span, low, k = 0.07, 4 * M, -1.15, 0.0
    for p0, p1 in (((hw + out, -hd - 0.3), (hw + out, hd + out)), ((hw + out, hd + out), (hw - 1.6, hd + out))):       # its two faces
        n = max(2, int(math.dist(p0, p1) / 0.15))
        V = [W(p0[0] + (p1[0] - p0[0]) * i / n + rng.uniform(-0.012, 0.012), p0[1] + (p1[1] - p0[1]) * i / n + rng.uniform(-0.012, 0.012),
               low + (0.06 - low) * j / 8) for i in range(n + 1) for j in range(9)]
        F = [(i * 9 + j, (i + 1) * 9 + j, (i + 1) * 9 + j + 1, i * 9 + j + 1) for i in range(n) for j in range(8)]
        o = RB.mesh_from("millfoot", V, F, st, lambda q, k=k, n=n, L_=math.dist(p0, p1): (((q // 9) / n * L_ + k) / span, (low + (0.06 - low) * (q % 9) / 8) / span))
        k += math.dist(p0, p1)
    dressed = granite(RB, "quoin", (1.75, 1.6, 1.4))      # its corner by the wheel in big worn blocks, from the race
    RB.weather(dressed, -0.85, 0.35, 0.6, 1.0, jitter=0.35)                    # to the upper floor (owner: "Bottom corner by wheel out of stone")
    RB.moss(dressed)
    Vd, z, i = W(0, 1, 0) - W(0, 0, 0), -1.15, 0
    while z < 2.2:
        h = min(rng.uniform(0.4, 0.5), 2.36 - z)
        lu, lv = ((1.3 if z < 0.7 else 0.92, 0.5), (0.5, 1.15))[i % 2]
        lu, lv, pu, pv = lu * rng.uniform(0.88, 1.12), lv * rng.uniform(0.88, 1.12), rng.uniform(0.1, 0.15), rng.uniform(0.1, 0.15)
        RB.hewn("quoin", W(hw - lu, hd + pv - lv / 2, z + h / 2), W(hw + pu, hd + pv - lv / 2, z + h / 2), Vd, lv / 2, h / 2 - 0.012, dressed, rng, chamf=0.04,
                jit=0.014, worn=0.02, real=1.6)
        z, i = z + h, i + 1
    u, v, z = hw - 0.24, hd + 0.62, 2.72                                        # the lantern's arm, out of the corner toward the yard
    RB.hewn("arm", W(u, hd - 0.05, z), W(u, v + 0.08, z + 0.02), RB.Vector((0, 0, 1)), 0.022, 0.022, iron, rng, chamf=0.005, jit=0.002)
    RB.hewn("arm", W(u, hd - 0.02, z - 0.42), W(u, v - 0.14, z), RB.Vector((0, 0, 1)), 0.016, 0.016, iron, rng, chamf=0.004, jit=0.002)
    bx = lambda nm, r, z0, z1, m: RB.hewn(nm, W(u, v, z0), W(u, v, z1), W(1, 0, 0) - W(0, 0, 0), r, r, m, rng, chamf=0.006, jit=0.0, worn=0.0)
    bx("hang", 0.01, z - 0.12, z, iron)
    bx("hood", 0.1, z - 0.155, z - 0.12, iron)
    bx("glass", 0.062, z - 0.36, z - 0.155, lamp)
    bx("base", 0.085, z - 0.39, z - 0.36, iron)
    for p, q in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        RB.hewn("rib", W(u + p * 0.068, v + q * 0.068, z - 0.37), W(u + p * 0.068, v + q * 0.068, z - 0.14), W(1, 0, 0) - W(0, 0, 0), 0.01, 0.01, iron, rng, chamf=0.002, jit=0.0)
    RB.LANTERN["glass2"] = W(u, v, z - 0.26)
    wh = wheel(RB, "timber_dark")
    for o in wh["moving"] + wh["still"]:
        unseen(o)
    rng2, spots = np.random.default_rng(1804), [(hw + 0.3, hd - 0.12, 0.26), (hw + 0.36, hd + 0.16, 0.34), (hw + 0.1, hd + 0.34, 0.4)]      # stone at the corner's
    for _ in range(9):                                                         # foot, where it stands in the race's bank
        spots.append((hw - rng2.uniform(0.0, 1.3), hd + rng2.uniform(0.16, 0.32), rng2.uniform(0.14, 0.34)))
    foot_stones(RB, G, spots, rng2, 0.62)
    terrain(G, 224.5, 232.5, 45.5, 57.5, 0.0)



# ------------------------------------------------------------------ the weir (render_rocks.py)

WEIR = dict(n=5, water=(0.24, 2.76), froth=0.2, calm=0.2, deep=(0.030, 0.048, 0.043), looks=[dict(ledges=[], v=0.95, slot=0.0)])


def build_weir(RR, seed, dims):
    """A sill of long worn stones across the stream, their lip standing out so that the water leaps clear of it, a course below them
    and an apron of river stone it breaks on, a low wing wall of the same stones each side, keyed into the banks. Its z 0 is the
    stream below it; falls.py lets the water run over it."""
    rng = np.random.default_rng(seed + 180)
    parts = RR.Parts(RR.TILE_M)
    U, H = parts.unit, WEIR_H
    dy = WEIR_LIP - WEIR_AT[1] - 0.5
    parts.world = at = lambda x, y, z, tm: RR.world(x, np.asarray(y) + dy, z, tm)
    parts.cut, parts.look, parts.fall, parts.weir = 0.0, 0, (WEIR, True, 0.0), True
    o = at(np.array(-0.5), np.array(0.5), np.array(0.0), RR.TILE_M)                 # s 0 on the lip's line
    t, n, up = at(np.array(0.5), np.array(0.5), np.array(0.0), RR.TILE_M) - o, at(np.array(-0.5), np.array(1.5), np.array(0.0), RR.TILE_M) - o, np.array([0, 0, 1.0])
    t, n = t / np.linalg.norm(t), n / np.linalg.norm(n)
    k = lambda: [rng.uniform(0.8, 1.15) * c for c in (1.0, 0.98, 0.94)] + [0.0]

    def course(s0, s1, a0, a1, z0, z1, ln, wob, along=t, out=n, org=o, chamf=0.05, loose=0.03, gap=0.0, tone=None):
        s = s0
        while s < s1 - 0.12:
            e = min(s1, s + rng.uniform(*ln))
            e = s1 if s1 - e < 0.25 else e
            f = up * 1.0 + along * rng.uniform(-loose, loose) + out * rng.uniform(-loose, loose)
            if rng.random() < gap:
                s = e
                continue
            RR.block(parts, rng, "weirstone", org, along, out, f / np.linalg.norm(f), s, e - rng.uniform(0.012, 0.035), a0 + rng.uniform(-wob, wob), a1 + rng.uniform(-wob, wob),
                     z0, z1 + rng.uniform(-wob, wob) * 0.8, [c * tone * rng.uniform(0.75, 1.25) for c in (1.0, 0.95, 0.88)] + [0.0] if tone else k(), mat="box", cls="body",
                     chamf=chamf, chip=0.09 if tone else 0.06, rough=0.014, bulge=None if tone else {0: 0.02, 1: 0.03}, ends=0.012 if tone else 0.03, step=0.08, chips_m=5.0 if tone else 3.5)
            s = e
    W_ = 3.0 * U
    course(-0.3, W_ + 0.3, -0.62, 0.02, 0.6, H - 0.075, (0.65, 1.2), 0.035)          # the sill
    course(-0.3, W_ + 0.3, -0.6, -0.14, 0.18, 0.62, (0.5, 0.95), 0.03)               # under it, set back
    course(-0.3, W_ + 0.3, -0.6, 0.1, -0.25, 0.24, (0.5, 0.95), 0.05)
    course(-0.2, W_ + 0.2, 0.1, 0.52, -0.25, 0.3, (0.38, 0.8), 0.09, chamf=0.07)     # the step it lands on, uneven
    for side in (0, 1):                                                              # the wings: courses along the stream, stepping down with it
        th, inner = 0.42, (-0.04 if side == 0 else W_ + 0.04)
        a0, a1 = (inner - th, inner) if side == 0 else (inner, inner + th)
        org, wide = o, t
        for z0, z1, s0, s1 in ((-0.3, 0.2, -1.5, 1.75), (0.2, 0.56, -1.5, 1.3), (0.56, 0.9, -1.5, 0.62), (0.9, H + (0.17 if side == 0 else 0.1), -1.5, -0.02)):
            top = z0 > 0.4                                                           # (squared and broken, not pillows; two rows of unlike width, the outer sunk)
            for w0, w1, down in ((0.0, 1.0, 0.0),) if not top else ((0.0, 0.58, 0.0), (0.6, 1.25, rng.uniform(0.1, 0.2))):
                b0, b1 = (a1 - w1 * th, a1 - w0 * th) if side == 0 else (a0 + w0 * th, a0 + w1 * th)
                course(s0 + rng.uniform(-0.25, 0.25), s1 + rng.uniform(-0.25, 0.2), b0, b1, z0, z1 - down, (0.2, 1.35) if top else (0.45, 0.9), 0.05 if top else 0.03, along=n, out=wide,
                       org=org, chamf=0.016, loose=0.07 if top else 0.02, gap=0.2 if down else 0.0, tone=0.58)
    names = [q for q in sorted(dims) if "boulder" in q] or sorted(dims)

    def put(s, out, hgt, z, sunk, rmax=0.42):
        nm = names[int(rng.integers(len(names)))]
        kk, r, dep, tilt, tall = RR.stood(dims, nm, hgt, rng, rmax)
        parts.rocks.append((nm, np.array([s / U - 0.5, 0.5 + dy + out / U]), z + tall * (0.5 - sunk), kk, rng.uniform(0, math.tau), [], tilt, 1.0))
    for q in range(7):                                                               # the apron: river stone thrown in below the step
        put((q + 0.5) / 7 * W_ + rng.uniform(-0.16, 0.16), rng.uniform(0.5, 0.78), rng.uniform(0.38, 0.62), 0.0, rng.uniform(0.32, 0.45))
    for q in range(6):
        put((q + rng.uniform(0.1, 0.9)) / 6 * W_, rng.uniform(0.95, 1.55), rng.uniform(0.24, 0.5), 0.0, rng.uniform(0.35, 0.5))
    for s, out, hgt, z in ((-0.25, 1.95, 0.6, 0.05), (0.1, 1.6, 0.42, 0.0), (W_ + 0.15, 1.95, 0.55, 0.05), (W_ - 0.1, 1.5, 0.4, 0.0), (-0.62, 0.9, 0.5, 0.5), (W_ + 0.72, 0.6, 0.45, 0.6)):
        put(s, out, hgt, z, 0.35)                                                    # at the wings' feet, and lodged behind them
    for s, out, hgt, z in ((-0.62, -0.7, 0.3, 0.8), (-0.6, 0.5, 0.36, 0.6), (W_ + 0.62, 0.1, 0.34, 0.7)):
        put(s, out, hgt, z, 0.35, 0.3)                                               # and lodged where a block of the outer row has gone
    parts.fall_bounds = np.array([at(np.array(x), np.array(y), np.array(z), RR.TILE_M) for x in (-1.6, 3.6) for y in (-1.6, 3.6) for z in (0.0, 1.6)])
    return parts


def weir_cells():
    return {(x, y): "#" for x in range(-1, 4) for y in (0, 1)}


def weir_ground(RR):
    """The banks each side and the stream below held out."""
    import falls as FL
    G = lambda x, y, z: RR.world(np.array(x - WEIR_AT[0]), np.array(y - WEIR_AT[1]), np.array(z - WEIR_LOW), RR.TILE_M)
    terrain(G, 226.5, 229.5, 44.5, 51.5, 0.0)
    terrain(G, 232.5, 236.5, 44.5, 51.5, 0.0)
    q = [G(x, y, WEIR_LOW + 0.006) for x, y in ((229.5, 47.4), (232.5, 47.4), (232.5, 52.5), (229.5, 52.5))]
    FL.mesh("holdout_stream", np.array(q), [[0, 1, 2, 3]], holdout())


if __name__ == "__main__":
    sys.path.insert(0, HERE)
    import render_buildings as RB
    RB.make_textures()
    ids = [a for a in sys.argv[1:] if not a.startswith("--")] or ["wheel", "launder"]
    table = RB.props3d.load_data()
    with tempfile.TemporaryDirectory() as tmp_:
        for i_ in ids:
            {"wheel": render_wheel, "launder": render_launder}[i_](table, tmp_)
            RB.props3d.save_data(table)
