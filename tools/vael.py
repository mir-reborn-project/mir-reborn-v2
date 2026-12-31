#!/usr/bin/env python3
"""T209: Vael, the barrow queen, the last boss: her model, built in code on gear_body.py's human (MakeHuman, CC0) and dressed
with gear_kit.py, from the owner's three pictures (plan/pictures.md; plan/later.md, "The two bosses' own looks").

    python3 tools/vael.py build                     # her model, once: tools/.cache/vael/vael.blend (~1-2 min; the cloth is cached)
    python3 tools/vael.py look <out.png> [180,90]   # large, the game's camera and one from eye height
    python3 tools/vael.py stand <dir> <zoom> [dirs] # sprites at the game's size, 2x and shrunk as every set
    python3 tools/vael.py panel <dir> <out> [pic..] # the target panel, from <dir>'s looks and tools/tests/t209_shots.gd's shots; with the owner's
                                                    # pictures it is for the owner only, never committed (plan/pictures.md)

Metres; x her left, -y the way she faces, z up, feet on 0. She is built 1.80 m tall and drawn bigger by `zoom` (render_chars.ZOOM).
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import bpy  # noqa: E402
import numpy as np  # noqa: E402
from mathutils import Vector  # noqa: E402
from mathutils.noise import noise as pnoise  # noqa: E402

import gear_kit as K  # noqa: E402
from gear_body import Body, clip, loops, normals, relax, unit  # noqa: E402

OUT = os.path.join(HERE, ".cache", "vael")
BLEND = os.path.join(OUT, "vael.blend")
TALL = 1.80
FRAME, FEET = 512, 400          # px of a frame at the larger size (her clips' own frame is set by step 3), and where her feet are

# She stands straight, the arms a little out from the gown, the forearms and the long hands held a little forward (the side view).
QUEEN = {"aim": {"pelvis": (0, 0.0, 1), "spine_01": (0, 0.02, 1), "spine_02": (0, 0.03, 1), "spine_03": (0, 0.02, 1),
                 "neck_01": (0, -0.04, 1), "head": (0, 0.36, 1),
                 "thigh_l": (0.05, -0.02, -1), "calf_l": (0.0, 0.05, -1), "thigh_r": (-0.05, -0.02, -1), "calf_r": (0.0, 0.05, -1),
                 "foot_l": (0.1, -0.85, -0.42), "foot_r": (-0.1, -0.85, -0.42),
                 "upperarm_l": (0.40, 0.08, -1), "lowerarm_l": (0.26, -0.46, -1), "hand_l": (0.10, -0.30, -1),
                 "upperarm_r": (-0.40, 0.08, -1), "lowerarm_r": (-0.26, -0.46, -1), "hand_r": (-0.10, -0.30, -1)},
         "thumb": {"l": (-0.5, -1, 0), "r": (0.5, -1, 0)}, "curl": {"l": (7, 14, 12), "r": (10, 18, 14)}}

# Paler than the owner's pictures (gown #1b1f1b to #40453d, hair #8d8375, gold #77674b): her chamber's light brings them down to those.
SKIN = (0.78, 0.74, 0.69)
HAIR = (0.90, 0.865, 0.79)
GOLD = (0.76, 0.655, 0.445)
SEA = (0.335, 0.385, 0.340)
MOSS = (0.500, 0.490, 0.380)
RUST = (0.430, 0.345, 0.265)
ANTLER = (0.90, 0.83, 0.70)
BONE = (0.76, 0.69, 0.55)


# ------------------------------------------------------------------ what she is made of

def gown_mat():
    """A rotted sea-green weave: moss and ochre in its nap, brown where it has stood in water, its fold backs rubbed pale."""
    k = K.Nodes("gown")
    ph = k.n("RGBToBW", {0: k.photo("caban", 2.6)})
    grain = k.math("ADD", k.math("MULTIPLY", ph, 1.6, False), 0.55, False)
    tall = k.n("Mapping", {"Vector": k.n("TexCoord", out=3), "Scale": (1.0, 1.0, 0.28)})      # stains run down the cloth
    run = k.n("TexNoise", {"Vector": tall, "Scale": 9.0, "Detail": 6.0, "Roughness": 0.65})
    broad = k.n("TexNoise", {"Vector": tall, "Scale": 3.2, "Detail": 4.0, "Roughness": 0.6})
    nap = k.noise(75.0, 7, 0.8)
    col = k.mix(k.math("MULTIPLY", k.step(run, 0.40, 0.60), 0.9), K.lin(SEA), K.lin(tuple(c * 0.66 for c in SEA)))
    col = k.mix(k.math("MULTIPLY", k.step(nap, 0.42, 0.66), 0.55), col, K.lin(MOSS))
    col = k.mix(k.math("MULTIPLY", k.step(broad, 0.48, 0.63), 0.80), col, K.lin(RUST))
    fold = k.n("NewGeometry", out=7)
    col = k.mix(k.math("MULTIPLY", k.step(fold, 0.505, 0.58), 0.42), col, K.lin(tuple(c * 1.15 + 0.02 for c in MOSS)))
    col = k.mix(k.math("MULTIPLY", k.step(fold, 0.495, 0.43), 0.7), col, K.lin(tuple(c * 0.38 for c in SEA)))
    low = k.math("ADD", k.height(), k.math("MULTIPLY", k.math("SUBTRACT", run, 0.5, False), 0.5, False), False)
    col = k.mix(k.math("MULTIPLY", k.step(low, 0.42, 0.02), 0.72), col, K.lin((0.44, 0.40, 0.31)))      # silt at the hem
    fray = k.n("Attribute", out=2, attribute_name="fray")
    col = k.mix(k.math("MULTIPLY", fray, k.step(nap, 0.36, 0.54)), col, K.lin((0.62, 0.575, 0.44)))
    col = k.mix(1.0, col, k.n("CombineColor", {0: grain, 1: grain, 2: grain}), "MULTIPLY")
    ao = k.n("AmbientOcclusion", {"Distance": 0.10}, out=1, samples=4)
    col = k.mix(k.math("MULTIPLY", k.step(ao, 0.82, 0.25), 0.72), col, K.lin((0.085, 0.105, 0.095)))
    k.set(k.b.inputs["Base Color"], col)
    k.set(k.b.inputs["Roughness"], k.math("SUBTRACT", 0.88, k.math("MULTIPLY", k.step(run, 0.5, 0.7), 0.25)))      # still wet in its stains
    k.set(k.b.inputs["Normal"], k.bump(k.rough("caban", 2.6), 0.8, 0.004, k.bump(nap, 0.6, 0.008)))
    return k.m


def gold_mat(pat="scroll", size=0.10):
    """Barrow gold: chased, black in its hollows, bright on its edges. Half metal only: the game's light has no sky for it to mirror."""
    k = K.Nodes("gold")
    p = k.pat(pat, size) if pat else k.noise(40.0, 5)
    fine, soot = k.noise(55.0, 7, 0.7), k.noise(13.0, 6, 0.7)
    col = k.mix(k.math("MULTIPLY", fine, 0.55), K.lin(GOLD), K.lin(tuple(c * 0.6 for c in GOLD)))
    col = k.mix(k.math("MULTIPLY", k.step(p, 0.5, 0.08), 0.72), col, K.lin((0.33, 0.245, 0.13)))
    col = k.mix(k.math("MULTIPLY", k.step(soot, 0.44, 0.66), 0.78), col, K.lin((0.34, 0.285, 0.185)))
    col = k.mix(k.math("MULTIPLY", k.step(k.noise(21.0, 5, 0.7), 0.58, 0.72), 0.5), col, K.lin((0.33, 0.37, 0.29)))      # green in its hollows
    lie = k.n("VectorMath", {0: k.n("NewGeometry", out=1), 1: k.n("Bevel", {"Radius": 0.006}, samples=2)}, out=1, operation="DOT_PRODUCT")
    col = k.mix(k.math("MULTIPLY", k.step(lie, 0.995, 0.93), 0.8), col, K.lin((1.0, 0.90, 0.64)))
    ao = k.n("AmbientOcclusion", {"Distance": 0.03}, out=1, samples=3)
    col = k.mix(k.math("MULTIPLY", k.step(ao, 0.85, 0.35), 0.8), col, K.lin((0.10, 0.07, 0.03)))
    k.set(k.b.inputs["Base Color"], col)
    k.set(k.b.inputs["Metallic"], 0.45)
    k.set(k.b.inputs["Roughness"], k.math("ADD", 0.30, k.math("MULTIPLY", fine, 0.3)))
    k.set(k.b.inputs["Normal"], k.bump(p, 1.0, 0.006, k.bump(fine, 0.3, 0.002)))
    return k.m


def bone_mat(rgb, bark=False):
    k = K.Nodes("bone")
    fine, broad = k.noise(70.0, 6, 0.7), k.noise(9.0, 4)
    col = k.mix(k.math("MULTIPLY", k.step(broad, 0.4, 0.7), 0.6), K.lin(rgb), K.lin(tuple(c * d for c, d in zip(rgb, (0.62, 0.55, 0.44)))))
    if bark:                            # an antler's grooves, from a bark's photograph
        g = k.n("RGBToBW", {0: k.photo("bark_brown_02", 7.0)})
        col = k.mix(k.math("MULTIPLY", k.step(g, 0.22, 0.06), 0.6), col, K.lin(tuple(c * 0.42 for c in rgb)))
        nrm = k.bump(g, 0.8, 0.004)
    else:
        nrm = k.bump(fine, 0.4, 0.002)
    ao = k.n("AmbientOcclusion", {"Distance": 0.025}, out=1, samples=3)
    col = k.mix(k.math("MULTIPLY", k.step(ao, 0.9, 0.35), 0.75), col, K.lin((0.11, 0.085, 0.055)))
    k.set(k.b.inputs["Base Color"], col)
    k.set(k.b.inputs["Roughness"], k.math("ADD", 0.45, k.math("MULTIPLY", fine, 0.3)))
    k.set(k.b.inputs["Normal"], nrm)
    return k.m


# ------------------------------------------------------------------ helpers

def rag(x, seed, big=1.0):
    """0..1, a torn edge's depth round it: long rents, then teeth, then threads."""
    a = max(0.0, pnoise(Vector((x * 2.3, seed * 7.1, 0.3))) * 1.6 + 0.10)
    b = abs(pnoise(Vector((x * 8.0, seed * 3.7, 1.9))))
    c = max(0.0, 1 - 7 * abs(pnoise(Vector((x * 5.5, seed * 5.3, 4.1)))))         # a rent: narrow and deep
    bad = min(1.0, max(0.12, 0.42 + 1.9 * pnoise(Vector((x * 1.25, seed * 9.7, 6.2)))))       # some of it is nearly whole
    return big * a * 0.8 + bad * (b * 0.8 + big * c * 1.5) + 0.12 * b


WAIST = 1.125


def middle(f, z):
    """Her body's middle at height z (gear_kit's own line runs down her back)."""
    if not hasattr(f, "_mid"):
        f._mid = {}
    k = round(max(z, 0.62), 2)
    if k not in f._mid:
        a = f.axis(k)
        fr, bk = (f.sup(k, t)[1] for t in (0.0, math.pi))
        f._mid[k] = np.array([a[0], (fr + bk) / 2])
    return f._mid[k]


def hair_mat():
    """Drowned hair: the colour of old linen, wet, darker toward the root and in some of its strands."""
    k = K.Nodes("hair")                 # a plain surface, not the hair shader: that one drinks the light a mass of strands needs here
    r, t = k.n("HairInfo", out=5), k.n("HairInfo", out=1)
    col = k.mix(k.step(t, 0.0, 0.3), K.lin(tuple(c * 0.74 for c in HAIR)), K.lin(HAIR))
    k.set(k.b.inputs["Base Color"], k.mix(k.math("MULTIPLY", k.step(r, 0.55, 0.0), 0.8), col, K.lin(tuple(c * 0.58 for c in HAIR))))
    k.set(k.b.inputs["Roughness"], 0.42)
    k.set(k.b.inputs["Specular IOR Level"], 0.6)
    return k.m


def grid(rows, cols):
    """The faces of a tube of rows + 1 rings of cols."""
    return [[i * cols + j, (i + 1) * cols + j, (i + 1) * cols + (j + 1) % cols, i * cols + (j + 1) % cols] for i in range(rows) for j in range(cols)]


def finer(V, rows, cols, kr, kc):
    """A settled tube with kr and kc times its rows and columns, along smooth curves (the tears need finer cloth than the settling does)."""
    G = np.asarray(V).reshape(rows + 1, cols, 3)
    def along(A, k, loop):
        n = len(A)
        t = np.arange(n * k if loop else (n - 1) * k + 1) / k
        i = np.floor(t).astype(int)
        f = (t - i)[:, None, None]
        at = (lambda j: A[j % n]) if loop else (lambda j: A[np.clip(j, 0, n - 1)])
        a, b, c, d = at(i - 1), at(i), at(i + 1), at(i + 2)
        return 0.5 * (2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f ** 2 + (3 * b - a - 3 * c + d) * f ** 3)
    G = along(G, kr, False)
    G = along(G.transpose(1, 0, 2), kc, True).transpose(1, 0, 2)
    return G.reshape(-1, 3), rows * kr, cols * kc


def torn(V, rows, cols, depth, seed, uvr, length):
    """The tube cut along a torn edge at its foot: depth(turn 0..1, rag) is how far up it goes, of its length."""
    t = np.repeat(np.linspace(0, 1, rows + 1), cols)
    a = np.tile(np.arange(cols) / cols, rows + 1)
    ring = [Vector((math.sin(2 * math.pi * x) * 1.0, math.cos(2 * math.pi * x) * 1.0, 0)) for x in np.arange(cols) / cols]
    cut = np.array([depth(j / cols, rag(4.0 * j / cols + 0.3 * ring[j].x, seed)) for j in range(cols)])
    blend = np.clip(np.minimum(np.arange(cols), cols - np.arange(cols)) / (0.03 * cols), 0, 1)       # closes on itself at the back seam
    cut = cut * blend + cut[0] * (1 - blend)
    p = {"pos": np.asarray(V), "t": t, "a": a, "faces": grid(rows, cols)}
    q = clip(p, lambda x: 1 - np.interp(np.mod(x["a"], 1.0), np.arange(cols + 1) / cols, np.append(cut, cut[0])) - x["t"])
    uv = []
    for f in q["faces"]:
        x = q["a"][f].copy()
        if x.max() - x.min() > 0.5:
            x[x < 0.5] += 1
        uv.append([(u * uvr, -v * length) for u, v in zip(x, q["t"][f])])
    return q, uv


def frayed(o, V, faces, wide=0.035):
    """Marks how near each point is to an open edge at a foot: its threads are pale there."""
    lp = max(loops(faces), key=lambda l: -V[l][:, 2].mean())
    from mathutils.kdtree import KDTree
    kd = KDTree(len(lp))
    for i, v in enumerate(lp):
        kd.insert(Vector(V[v]), i)
    kd.balance()
    a = o.data.attributes.new("fray", "FLOAT", "POINT")
    a.data.foreach_set("value", np.array([max(0.0, 1 - kd.find(Vector(p))[2] / wide) for p in V], np.float32))
    return lp


def outside(tree, V, N, gap, reach=0.08):
    """Lifts each point of a stiff piece to `gap` off whatever cloth stands through it."""
    V = V.copy()
    for i, (p, n) in enumerate(zip(V, N)):
        h = tree.ray_cast(Vector(p + n * reach), Vector(-n), reach + 0.03)[0]
        if h is not None:
            d = (np.array(h) - p) @ n + gap
            if d > 0:
                V[i] = p + n * d
    return V


# ------------------------------------------------------------------ the queen

def body():
    b = Body(sex=0.0, age=0.55, muscle=0.12, weight=0.04, height=TALL, proportions=1.0, pose=QUEEN,
             face={"cheek/*-cheek-bones-incr": 0.8, "cheek/*-cheek-volume-decr": 0.7, "head/head-oval": 0.3, "nose/nose-hump-incr": 0.3})
    k = 1.16                            # long hands: her claw has to be seen
    for n in ("index", "middle", "ring", "pinky", "thumb"):             # and longer fingers
        for s in "lr":
            at, tip = b.heads["%s_01_%s" % (n, s)].copy(), b.tails["%s_03_%s" % (n, s)].copy()
            d = unit(tip - at)
            w = sum(b.m["W"][:, b.names.index("%s_0%d_%s" % (n, i, s))] for i in (1, 2, 3))
            b.rest = b.rest + d * (np.maximum((b.rest - at) @ d, 0) * w * 0.42)[:, None]
            for q in (b.heads, b.tails):
                for i in (1, 2, 3):
                    e = "%s_0%d_%s" % (n, i, s)
                    q[e] = q[e] + d * max(0.0, float((q[e] - at) @ d)) * 0.42
    w = b.w_hand[:, None]
    for s in "lr":
        at = b.heads["hand_" + s].copy()
        me = (b.rest[:, 0] > 0) == (s == "l")
        b.rest[me] = b.rest[me] + (b.rest[me] - at) * (k - 1) * w[me]
        for d in (b.heads, b.tails):
            for n in d:
                if n.endswith("_" + s) and n.split("_")[0] in ("hand", "index", "middle", "ring", "pinky", "thumb"):
                    d[n] = at + (d[n] - at) * k
    b.pose(QUEEN)
    return b


def flesh(f, b):
    """Her skin where the gown leaves it: head, neck and breast to the collar, the arms from above the elbow."""
    bpy.data.objects.remove(f.sk)
    p = b.patch("body")
    on = (p["w_head"] > 0.05) | ((p["w_arm"] > 0.5) & (p["arm"] > 0.55)) | (p["rest"][:, 2] > 1.38) & (p["w_arm"] < 0.4)
    keep = [i for i, q in enumerate(p["faces"]) if on[q].all()]
    f.sk = K.mesh("skin", p["pos"], [p["faces"][i] for i in keep], K.skin(SKIN, 0.62, 0.0), uv=[p["tc"][i] for i in keep], sub=1)
    m = f.sk.data.materials[0].node_tree.nodes
    s = next(x for x in m if x.type == "BSDF_PRINCIPLED")
    s.inputs["Subsurface Weight"].default_value = 0.05


def skirt(f, mat):
    rows, cols = 34, 168
    rnd = np.random.default_rng(11)
    ph, V = rnd.uniform(0, 6.28, 6), []
    for i in range(rows + 1):
        t = i / rows
        z = WAIST + (0.004 - WAIST) * t
        c = middle(f, WAIST) * (1 - t) + (middle(f, 0.7) + [0, 0.015]) * t
        for j in range(cols):
            th = 2 * math.pi * j / cols - math.pi
            r0 = np.linalg.norm(f.sup(max(z, 0.62), th, axis=middle(f, z))[:2] - middle(f, z)) + (0.008 if t < 0.03 else 0.018)
            wide = 0.095 + 0.222 * t ** 0.75
            fold = math.sin(12 * th + ph[0] + 1.1 * math.sin(2 * th + ph[1])) + 0.5 * math.sin(19 * th + ph[2] + t) + 0.35 * math.sin(5 * th + ph[3])
            r = max(r0 if t < 0.45 else 0, wide) + (0.003 + 0.027 * min(1, t * 1.7) ** 0.8) * fold
            V.append([c[0] + math.sin(th) * r, c[1] - math.cos(th) * r, z])
    V, F = np.array(V), grid(rows, cols)
    t = np.repeat(np.linspace(0, 1, rows + 1), cols)
    pin = np.maximum(np.clip(1 - t * rows / 2.0, 0, 1), 0.10 + 0.30 * t ** 2)      # held a little all the way down, or it falls straight
    V = f.settle(V, F, pin, frames=20, grow=0.0, stiff=10, bend=0.08, gap=0.018)
    V[:, 2] = np.maximum(V[:, 2], 0.003)
    V, R, C = finer(V, rows, cols, 3, 2)
    q, uv = torn(V, R, C, lambda a, r: 0.004 + 0.105 * r, 3, 1.9, WAIST)
    o = K.mesh("skirt", q["pos"], q["faces"], mat, uv=uv, thick=0.005, sub=0)
    frayed(o, q["pos"], q["faces"], 0.05)
    f.worn.append(o)
    return o


def rents(f, mat, tree):
    """An over-gown rotted to strips: long tongues of the same cloth hanging from the belt over the skirt."""
    rnd = np.random.default_rng(5)
    for th0, wide, long in ((-62, 30, 0.50), (-18, 20, 0.30), (30, 34, 0.62), (74, 26, 0.36), (118, 36, 0.70), (165, 30, 0.42), (-112, 38, 0.66), (-155, 28, 0.34)):
        n, m = 14, 26
        V, a0 = [], math.radians(th0)
        for i in range(m + 1):
            t = i / m
            z = WAIST - 0.01 - long * t
            for j in range(n + 1):
                u = j / n - 0.5
                half = math.radians(wide) * 0.5 * (1.0 - 0.45 * t + 0.10 * math.sin(7 * t + th0))
                th = a0 + 2 * u * half + 0.05 * math.sin(5 * t + th0)
                d = np.array([math.sin(th), -math.cos(th), 0])
                c = np.array([*middle(f, z), z])
                h = tree.ray_cast(Vector(c + d * 0.6), Vector(-d), 0.6)[0]
                r = np.linalg.norm(np.array(h) - c) if h is not None else 0.2
                V.append(c + d * (r + 0.012 + 0.006 * math.sin(9 * u + 4 * t + th0)))
        F = [[i * (n + 1) + j, (i + 1) * (n + 1) + j, (i + 1) * (n + 1) + j + 1, i * (n + 1) + j + 1] for i in range(m) for j in range(n)]
        V = relax(np.array(V), F, 2)
        t = np.repeat(np.linspace(0, 1, m + 1), n + 1)
        u = np.tile(np.linspace(-0.5, 0.5, n + 1), m + 1)
        s = float(rnd.uniform(0, 50))
        foot = lambda q: np.array([1 - 0.55 * rag(x * 1.6 + 0.4 * y, s, 0.8) * (0.35 + 0.65 * y) - y for x, y in zip(q["u"], q["t"])])
        side = lambda q: np.array([0.5 - 0.20 * y * abs(pnoise(Vector((9 * y, s + (3 if x > 0 else 0), 0)))) * 2 - abs(x) for x, y in zip(q["u"], q["t"])])
        q = clip(clip({"pos": V, "t": t, "u": u, "faces": F}, side), foot)
        frayed(K.mesh("rent", q["pos"], q["faces"], mat, uv=[(x * 0.3, -y * long) for x, y in zip(q["u"], q["t"])], thick=0.004, sub=0), q["pos"], q["faces"], 0.03)


def sleeve(f, mat, s):
    """Wide, torn at the elbow, trailing threads: hung from high on the arm."""
    H, sg = f.H, f.side(s)
    A, B, C = H["upperarm_" + s], H["lowerarm_" + s], H["hand_" + s]
    rows, cols = 22, 60
    d = unit(B - A)
    e = unit(np.cross(d, [0, 1.0, 0]))
    g = np.cross(d, e)
    V, L = [], np.linalg.norm(B - A)
    for i in range(rows + 1):
        t = i / rows
        c = A + d * L * (0.02 + 1.12 * t) + np.array([0, 0.07, -0.34 * L * 2]) * max(0, t - 0.50) / 0.50
        for j in range(cols):
            p = 2 * math.pi * j / cols
            r = 0.056 + 0.092 * t ** 0.9 + (0.014 * t) * math.sin(6 * p + 1.3 * sg) + 0.008 * t * math.sin(11 * p + 2)
            V.append(c + (e * math.cos(p) + g * math.sin(p)) * r)
    V, F = np.array(V), grid(rows, cols)
    pin = np.repeat(np.clip(1.5 - np.arange(rows + 1) / 2.0, 0, 1), cols)
    V = f.settle(V, F, pin, frames=22, grow=0.0, stiff=8, bend=0.05, gap=0.012)
    V, R, Cc = finer(V, rows, cols, 3, 3)
    back = np.array([0.35 * sg, 1.0, 0])
    lean = np.array([float(unit((V.reshape(R + 1, Cc, 3)[R, j] - V.reshape(R + 1, Cc, 3)[R].mean(0))) @ unit(back)) for j in range(Cc)])
    q, uv = torn(V, R, Cc, lambda a, r: 0.02 + (0.16 - 0.16 * lean[int(a * Cc) % Cc]) + 0.26 * r * (0.8 - 0.3 * lean[int(a * Cc) % Cc]), 5 if s == "l" else 9, 0.6, L * 1.2)
    o = K.mesh("sleeve", q["pos"], q["faces"], mat, uv=uv, thick=0.005, sub=0)
    f.worn.append(o)
    edge = frayed(o, q["pos"], q["faces"], 0.05)                                  # threads and strips from the torn edge
    rnd = np.random.default_rng(3 if s == "l" else 4)
    for i in rnd.choice(len(edge), 26, replace=False):
        p, l = q["pos"][edge[i]], rnd.uniform(0.05, 0.14) * (2.2 if rnd.random() < 0.25 else 1)
        w = rnd.normal(0, 0.010, 2)
        K.tube(K.spline([p + [0, 0, 0.01], p + [w[0], w[1] + 0.004, -l * 0.5], p + [w[0] * 0.4, w[1] + 0.010, -l]], 8), list(np.linspace(0.0036, 0.0014, 8)), mat, name="thread")
    return o


def collar(f, gold, tree):
    """A broad flat collar of gold laid over the shoulders to their ends, dipping at the breast and to a point behind."""
    p = f.dense(f.region("torso", 1.0, 1.535, 1.2), 2)
    c = np.array([0, float(f.b.heads["neck_01"][1]) + 0.004, float(f.b.heads["neck_01"][2]) - 0.012])
    def far(q):
        v = q["rest"] - c
        th = np.arctan2(v[:, 0], -v[:, 1])
        side = np.sin(th) ** 2
        R = 0.172 + 0.034 * side - 0.050 * np.exp(-((np.abs(th) - 2.25) / 0.38) ** 2) + 0.020 * np.exp(-(th / 0.5) ** 2) + 0.045 * np.exp(-((np.abs(th) - math.pi) / 0.35) ** 2)
        return np.linalg.norm(v, axis=1), R, th
    p = clip(p, lambda q: far(q)[1] - far(q)[0])
    p = clip(p, lambda q: far(q)[0] - 0.088)
    p = clip(p, lambda q: q["rest"][:, 2] - (c[2] - 0.215 + 0.075 * np.sin(far(q)[2]) ** 2))        # not down into the armpits
    p = clip(p, lambda q: np.where((np.linalg.norm(q["rest"][:, :2] - c[:2], axis=1) < 0.075) & (q["rest"][:, 2] > c[2] - 0.02), -1.0, 1.0))
    seen, q = set(), [0]                # the one piece round her neck, not the scraps under the arms
    nb = {}
    for i_, fc in enumerate(p["faces"]):
        for v in fc:
            nb.setdefault(v, []).append(i_)
    q = nb[int(np.argmin(np.linalg.norm(p["rest"] - [0, -0.1, 1.40], axis=1)))][:1]
    while q:
        i_ = q.pop()
        if i_ not in seen:
            seen.add(i_)
            q += [n_ for v in p["faces"][i_] for n_ in nb[v] if n_ not in seen]
    p["faces"] = [p["faces"][i_] for i_ in sorted(seen)]
    V = relax(p["pos"], p["faces"], 14)
    N = normals(V, p["faces"])
    N = N if (N @ np.array([0, 0, 1.0])).mean() > 0 else -N
    V = outside(tree, V + N * 0.018, N, 0.010)
    V = relax(V, p["faces"], 6)
    V = outside(tree, V, N, 0.008)
    d, R, th = far(p)
    uv = [(float(a) * 0.16, float(x)) for a, x in zip(th, d)]
    o = K.mesh("collar", V, p["faces"], gold, uv=uv, thick=0.007, sub=1)
    plain = gold_mat(None)
    for lp in loops(p["faces"]):
        if np.linalg.norm(np.diff(V[lp], axis=0), axis=1).sum() < 0.45:
            continue
        K.tube(K.relax_loop(V[lp], 3), 0.0075, plain, closed=True, name="rim")
    N = normals(V, p["faces"])
    N = N if (N @ np.array([0, 0, 1.0])).mean() > 0 else -N
    for a, q in ((0, 1.25), (38, 0.86), (-35, 0.95), (80, 1.12), (-76, 1.04), (121, 0.80), (152, 0.92), (-150, 0.84)):      # round bosses, a ring and a knob; one is lost
        i = int(np.argmin(np.abs(np.angle(np.exp(1j * (th - math.radians(a))))) * 0.2 + np.abs(d - (0.088 + R) / 2 - 0.006)))
        K.lathe([(u * q, v) for u, v in ((0.0, 0.017), (0.010, 0.015), (0.014, 0.006), (0.024, 0.006), (0.028, 0.013), (0.033, 0.013), (0.037, 0.0))], plain, at=V[i] + N[i] * 0.004, axis=N[i], seg=22)
    f.hard.append(o)
    return o


def crown(f, gold, antler):
    """A band of pointed leaves, and a stag's antlers rising from it over the ears, spread to both sides."""
    c, h = f.skull()
    z0 = c[2] + 0.044
    tilt = -0.10                         # lower behind
    n, V, uv = 180, [], []
    rx, ry = h[0] + 0.018, h[1] + 0.020
    def leaf(th):
        x = (th / (2 * math.pi) * 11) % 1.0
        front = math.exp(-(th / 0.28) ** 2)
        return 0.032 + (0.036 + 0.034 * front) * (1 - abs(2 * x - 1)) ** 1.6
    for i, lv in enumerate((0.0, 0.33, 0.66, 1.0)):
        for j in range(n):
            th = 2 * math.pi * (j / n) + math.pi / 11
            th = (th + math.pi) % (2 * math.pi) - math.pi
            top = leaf(th + math.pi / 11)
            out = 1 + 0.05 * lv + (0.10 * (lv * top / 0.06) ** 2)
            y = c[1] - math.cos(th) * ry * out
            V.append([c[0] + math.sin(th) * rx * out, y, z0 + lv * top - tilt * (y - c[1])])
            uv.append((th * 0.09, lv * top))
    F = [[i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j] for i in range(3) for j in range(n)]
    V = np.array(V)
    K.mesh("crown", V, F, gold, uv=uv, thick=0.006, sub=1)
    plain = gold_mat(None)
    K.tube(V[:n], 0.0062, plain, closed=True, name="band")
    K.tube(V[:n] + [0, 0, 0.030], 0.0045, plain, closed=True, name="band")
    K.lathe([(0.0, 0.016), (0.010, 0.013), (0.016, 0.0)], plain, at=(c[0], c[1] - ry * 1.02, z0 + 0.022 + tilt * ry), axis=(0, -1, 0.1), seg=16)
    for o in bpy.data.objects:
        if o.name.split(".")[0] in ("crown", "band"):
            o.visible_shadow = False
    for sg in (1, -1):
        at = np.array([c[0], c[1] + 0.004, z0 + 0.024])
        P = lambda x, y, z: at + np.array([sg * x, y, z]) * 1.20
        w = 1 + 0.04 * sg                # never the same both sides
        beam = [P(0.066, 0, 0.0), P(0.105, 0.022, 0.030), P(0.160 * w, 0.058, 0.060), P(0.200 * w, 0.070, 0.120), P(0.197 * w, 0.040, 0.190), P(0.160 * w, -0.012, 0.262 * w)]
        K.horn(beam, 0.0275, antler, n=34, tip=0.34)
        for pts, r in (([(0.092, 0.012, 0.020), (0.092, -0.040, 0.062), (0.074, -0.086, 0.122)], 0.0190),         # the brow tine
                       ([(0.172 * w, 0.062, 0.074), (0.150, 0.098, 0.130), (0.112, 0.112, 0.200)], 0.0190),
                       ([(0.196 * w, 0.068, 0.108), (0.236, 0.046, 0.140), (0.250 * w, 0.006, 0.196)], 0.0170),
                       ([(0.199 * w, 0.052, 0.168), (0.218, 0.082, 0.205), (0.216, 0.100, 0.250)], 0.0140)):
            K.horn([P(*p) for p in pts], r, antler, n=16, tip=0.22)
        K.lathe([(0.018, -0.006), (0.031, 0.0), (0.034, 0.007), (0.028, 0.014), (0.019, 0.018)], plain, at=P(0.066, 0, 0.0), axis=beam[1] - beam[0], seg=18)
    return c, h


def belt(f, bone, gold, tree):
    """Small bones hung on a cord in front; behind, a plaited gold cord, its end hanging on her right."""
    z, cord = WAIST - 0.006, K.cloth((0.42, 0.34, 0.20), wear=0.8)
    def at(th, zz, off):
        d = np.array([math.sin(th), -math.cos(th), 0])
        c = np.array([*middle(f, zz), zz])
        h = tree.ray_cast(Vector(c + d * 0.6), Vector(-d), 0.6)[0]
        return c + d * ((np.linalg.norm(np.array(h) - c) if h is not None else 0.15) + off)
    th = np.linspace(-math.pi, math.pi, 160, endpoint=False)
    ring = K.relax_loop(np.array([at(a, z - 0.018 * math.cos(a), 0.010) for a in th]), 6)
    for k in range(3):                  # plaited: three strands that change places
        off = np.array([[0.004 * math.sin(26 * a + 2.09 * k) * math.sin(a), -0.004 * math.sin(26 * a + 2.09 * k) * math.cos(a), 0.008 * math.cos(13 * a + 2.09 * k)] for a in th])
        K.tube(ring + off, 0.0068, gold if k else cord, closed=True, name="plait")
    rnd = np.random.default_rng(8)
    def knuckle(p, q, r):
        ax = unit(q - p)
        sd = unit(np.cross(ax, [0.2, 1.0, 0.1]))
        K.tube(K.spline([p, p + (q - p) * 0.3 + sd * 0.002, p + (q - p) * 0.7 - sd * 0.002, q], 12), [r * (0.62 + 0.45 * abs(2 * t - 1) ** 2.5) for t in np.linspace(0, 1, 12)], bone, name="bone")
        for e, m in ((p, 1.0), (q, 1.15)):
            for s in (1, -1):
                K.ball(e + sd * s * r * 0.75, r * 0.92 * m, bone, seg=12)
    for i, a in enumerate(np.radians([-82, -61, -54, -31, -14, -8, 13, 19, 43, 56, 63, 81])):
        L = (0.10, 0.15, 0.065, 0.23, 0.08, 0.13, 0.27, 0.095, 0.07, 0.19, 0.11, 0.06)[i]
        r = 0.0085 + 0.022 * L * rnd.uniform(0.75, 1.25)
        top = at(a, z - 0.030, 0.014)
        low = at(a + rnd.uniform(-0.20, 0.20), z - 0.030 - L, 0.020)
        K.tube([ring[int((a + math.pi) / (2 * math.pi) * 160) % 160], (top + ring[int((a + math.pi) / (2 * math.pi) * 160) % 160]) / 2 + [0, 0, 0.002], top], 0.0030, cord, name="tie")
        knuckle(top, low, r)
    for i in range(9):                  # and laid along the cord
        a = math.radians(-74 + i * 18.5 + rnd.uniform(-4, 4))
        knuckle(at(a - 0.15, z + rnd.uniform(-0.016, 0.006), 0.022), at(a + 0.15, z + rnd.uniform(-0.016, 0.006), 0.022), 0.0085)
    a0, b0 = at(math.radians(-128), z - 0.02, 0.014), at(math.radians(-124), z - 0.33, 0.022)
    end = [a0 + (b0 - a0) * t + np.array([-0.012, 0.010, 0]) * math.sin(math.pi * t) for t in np.linspace(0, 1, 14)]
    for k in range(2):
        K.tube([p + np.array([0.005 * math.sin(16 * t + 3.1 * k), 0.005 * math.cos(16 * t + 3.1 * k), 0]) for p, t in zip(end, np.linspace(0, 1, 14))], 0.0070, cord if k else gold, name="plait")


def hair(f, tree):
    """Long and lank: limp wet strings down her back to the thighs, thin ropes before the shoulders to the belt, over the collar."""
    f.bvh = tree
    m = hair_mat()
    ey = float((f.eye_l[1] + f.eye_r[1]) / 2)
    P, N = f.scalp(620, f.crown_zone, seed=4)
    y, z = P[:, 1] - ey, P[:, 2] - f.eye_l[2]
    s = np.sign(P[:, 0] + 1e-6)
    lock = (y < 0.062) & (np.abs(P[:, 0]) > 0.026) & (z < 0.095)          # falls from the temples; the rest goes back
    def fall(q, t):                     # back past the ears, then in, so it lies as one mass half her shoulders' width
        f_ = np.clip((ey + 0.115 - q[:, 1]) / 0.05, 0, 1) * (q[:, 2] > 1.46)
        gather = np.clip((np.abs(q[:, 0]) - 0.030) / 0.10, 0, 1) * np.clip((1.66 - q[:, 2]) / 0.12, 0, 1)
        return np.stack([-np.sign(q[:, 0]) * 0.55 * gather, 1.15 * f_ - 0.14 * (q[:, 2] < 1.42), 0 * f_], 1)
    B, NB = P[~lock], N[~lock]
    dirs = NB * 0.45 + np.stack([B[:, 0] * 2.0, np.full(len(B), 1.2), np.full(len(B), 0.10)], 1)
    # Lank (the owner on the panel: "lanker hair"): a thin wet cap to the shoulders, then limp, nearly straight strings, each
    # closed on its own tip, with the gown between them.
    f.strands(B, dirs, 0.46, m, grav=0.62, spread=0.045, steps=24, wave=0.02, vary=0.45, hug=0.008, comb=fall, kids=26, r=0.00115, tuft=0.0062, close=0.86, seed=5)
    rnd = np.random.default_rng(12)
    pick = rnd.permutation(np.where(B[:, 2] - f.eye_l[2] < 0.075)[0])[:44]
    pick = pick[np.argsort(B[pick, 0])]
    lane = np.linspace(-0.165, 0.165, len(pick)) + rnd.normal(0, 0.011, len(pick))      # where each string hangs across her back
    def hang(q, t):
        g = fall(q, t)
        g[:, 0] = np.clip((lane - q[:, 0]) * 5.0, -0.5, 0.5) * np.clip((1.62 - q[:, 2]) / 0.12, 0, 1)
        return g
    f.strands(B[pick], dirs[pick], 1.24, m, grav=0.66, spread=0.05, steps=36, wave=0.03, vary=0.50, hug=0.014, comb=hang, kids=80, r=0.00115, tuft=0.0078, close=0.86, seed=15)
    A, NA, sa = P[lock], N[lock], s[lock]
    def fore(q, t):                     # before the shoulder and down over the collar, clear of the face
        cheek = np.clip((0.082 - np.abs(q[:, 0])) / 0.03, 0, 1) * (q[:, 2] > 1.50)
        near = np.clip((np.abs(q[:, 0]) - 0.105) / 0.05, 0, 1)
        return np.stack([np.sign(q[:, 0]) * (0.45 * cheek - 0.55 * near), -0.05 * (q[:, 2] < 1.60), 0 * cheek], 1)
    lk = f.strands(A, NA * 0.35 + np.stack([sa * 0.6, np.full(len(A), -0.05), np.full(len(A), -0.2)], 1), 0.72, m, grav=0.62, spread=0.05, steps=26, wave=0.12, vary=0.5, hug=0.010, comb=fore, kids=22, r=0.00115, tuft=0.0050, close=0.80, seed=6)
    pick = np.random.default_rng(3).permutation(len(A))[:22]
    l2 = f.strands(A[pick], NA[pick] * 0.5 + np.stack([sa[pick] * 0.8, np.full(22, -0.05), np.full(22, -0.1)], 1), 0.86, m, grav=0.58, spread=0.10, steps=28, wave=0.20, vary=0.55, hug=0.022, comb=fore, kids=150, r=0.0012, tuft=0.0105, close=0.68, seed=16)
    l2.visible_shadow = False
    lk.visible_shadow = False           # nor the crown (`crown`): her face, 15 px of it, is what the eye looks for
    print("hair", len(B), "back,", len(A), "before", flush=True)


def build():
    os.makedirs(OUT, exist_ok=True)
    import render_chars as RC
    K.stage(200, 200)
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)
    b = body()
    f = K.Figure(b, rgb=SKIN, age=0.62, sex=0.0, race={"caucasian": 1.0}, eyes="grey" if os.path.exists(os.path.join(K.SKINS, "eyes_grey.png")) else "blue")
    flesh(f, b)
    gown, gold = gown_mat(), gold_mat()
    f.shirt(gown, hem=1.09, sleeve=0.62, collar=1.52, ease=0.013, grow=0.07)
    skirt(f, gown)
    sleeve(f, gown, "l")
    sleeve(f, gown, "r")
    rents(f, gown, f.tree(f.worn))
    collar(f, gold, f.tree(f.worn))
    belt(f, bone_mat(BONE), gold_mat(None), f.tree(f.worn))
    crown(f, gold_mat("band", 0.07), bone_mat(ANTLER, True))
    hair(f, f.tree([f.coll] + f.worn + f.hard))
    root = bpy.data.objects.new("root", None)
    bpy.context.scene.collection.objects.link(root)
    for o in bpy.data.objects:
        if o is not root and o.parent is None:
            o.parent = root
    bpy.data.objects.remove(f.coll)
    RC.setup_render(FRAME, FEET)
    bpy.ops.wm.save_as_mainfile(filepath=BLEND)
    print("built", len(bpy.data.objects), "objects", flush=True)


def turn(d):
    bpy.data.objects["root"].rotation_euler = (0, 0, math.radians(180 - d))


def look(out, dirs):
    """Large, for judging the model: each side from the game's camera, and from eye height."""
    from PIL import Image
    import render_chars as RC
    bpy.ops.wm.open_mainfile(filepath=BLEND)
    sc, W, H = bpy.context.scene, 480, 750
    sc.render.resolution_x, sc.render.resolution_y = W, H
    sc.cycles.samples = 10
    cam, ims = sc.camera, []
    cam.data.sensor_fit = "VERTICAL"
    for pitch in (RC.ELEV, math.radians(8)):
        cam.data.ortho_scale, cam.data.shift_x, cam.data.shift_y = 2.35, 0, 0
        cam.rotation_euler = (math.pi / 2 - pitch, 0, 0)
        up = Vector((0, math.sin(pitch), math.cos(pitch)))
        cam.location = Vector((0, -math.cos(pitch), math.sin(pitch))) * 20 + up * (1.10 * math.cos(pitch))
        for d in dirs:
            turn(d)
            sc.render.filepath = os.path.join(OUT, "look_%d.png" % os.getpid())      # several may run side by side
            bpy.ops.render.render(write_still=True)
            im = Image.open(sc.render.filepath).convert("RGBA")
            ims.append(Image.alpha_composite(Image.new("RGBA", im.size, (96, 96, 96, 255)), im))
    sheet = Image.new("RGB", (W * len(dirs), H * 2))
    for i, im in enumerate(ims):
        sheet.paste(im.convert("RGB"), (W * (i % len(dirs)), H * (i // len(dirs))))
    sheet.save(out)


def stand(out, zoom, dirs):
    """Her stand at the game's size from each side, as every set is made: twice the size, then shrunk."""
    from PIL import Image
    import render_chars as RC
    os.makedirs(out, exist_ok=True)
    bpy.ops.wm.open_mainfile(filepath=BLEND)
    sc = bpy.context.scene
    RC.ZOOM[0] = zoom
    RC.frame_size(FRAME, FEET)
    sc.render.resolution_percentage = 200
    sc.cycles.samples = 24
    for d in dirs:
        turn(d)
        sc.render.filepath = os.path.join(out, "raw_%03d.png" % d)
        bpy.ops.render.render(write_still=True)
        im = RC.shrink(Image.open(sc.render.filepath), 2)
        os.remove(sc.render.filepath)
        im.save(os.path.join(out, "vael_%03d.png" % d))
        print(d, im.getbbox(), flush=True)


def panel(src, out, pics):
    """The target panel (plan/art.md, "Art cards"): the model large, both sizes in the game, enraged, and whom she calls."""
    from PIL import Image, ImageDraw, ImageFont
    font = ImageFont.load_default(24)
    W, y, sheet = 1840, 0, Image.new("RGB", (1840, 3200), (24, 24, 26))
    d = ImageDraw.Draw(sheet)

    def row(text, ims, h):
        nonlocal y
        d.text((14, y + 10), text, font=font, fill=(214, 200, 160))
        y += 46
        ims = [im.resize((round(im.width * h / im.height), h), Image.LANCZOS) if im.height != h else im for im in ims]
        x = (W - sum(im.width for im in ims) - 10 * (len(ims) - 1)) // 2
        for im in ims:
            sheet.paste(im, (x, y))
            x += im.width + 10
        y += h + 8
    shot = lambda n, b: Image.open(os.path.join(src, "t209_%s.png" % n)).convert("RGB").crop(b)
    look = [Image.open(os.path.join(src, n)).convert("RGB") for n in ("look_front.png", "look_back.png")]
    big = [m.crop((30, 750 * k, 450, 750 * (k + 1))) for m in look for k in (1, 0)]
    if pics:
        row("Your pictures", [Image.open(p).convert("RGB") for p in pics], 700)
    row("The model, large: a drowned barrow queen, antlers and gold over a rotted gown (eye height, then the game's camera)", big, 700 if not pics else 620)
    row("In her chamber at the game's size: SMALLER (left, 1.6 x his height) and LARGER (right, 1.9 x); behind, today's Vael", [shot("sizes", (440, 60, 1480, 640))], 580)
    row("From four sides: smaller (left picture) and larger (right picture)", [shot("small", (505, 200, 1420, 640)), shot("large", (505, 200, 1420, 640))], 440)
    row("Left: enraged, in today's red and in half of it.  Middle: she calls her dead, three Restless Bones.  Right: she calls Hollow Pups, as today",
        [shot("red", (680, 200, 1285, 640)), shot("bones", (680, 200, 1285, 640)), shot("pups", (680, 200, 1285, 640))], 440)
    sheet.crop((0, 0, W, y)).save(out, quality=90)


if __name__ == "__main__":
    what = sys.argv[1]
    if what == "build":
        build()
    elif what == "look":
        look(sys.argv[2], [int(x) for x in (sys.argv[3] if len(sys.argv) > 3 else "180,135,90,0").split(",")])
    elif what == "panel":
        panel(sys.argv[2], sys.argv[3], sys.argv[4:])
    elif what == "stand":
        stand(sys.argv[2], float(sys.argv[3]), [int(x) for x in (sys.argv[4] if len(sys.argv) > 4 else "180,135,90,0").split(",")])
