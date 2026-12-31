#!/usr/bin/env python3
"""T209: Vael, the barrow queen, the last boss: her model, built in code on gear_body.py's human (MakeHuman, CC0) and dressed
with gear_kit.py, from the owner's three pictures (plan/pictures.md; plan/later.md, "The two bosses' own looks").

    python3 tools/vael.py build                     # her model, once: tools/.cache/vael/vael.blend (~1-2 min; the cloth is cached)
    python3 tools/vael.py look <out.png> [180,90]   # large, the game's camera and one from eye height
    python3 tools/vael.py stand <dir> <zoom> [dirs] # sprites at the game's size, 2x and shrunk as every set
    python3 tools/vael.py clips <dir> <zoom> Idle,Attack [dirs]     # her clips as raw strips for pack_sprites.py (FRAMES=0,8 for some; SAMPLES)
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
from gear_body import Body, align, clip, loops, normals, relax, rot, unit  # noqa: E402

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
ANTLER = (0.95, 0.85, 0.66)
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
        P = lambda x, y, z: at + np.array([sg * x, y, z]) * 1.27
        w = 1 + 0.04 * sg                # never the same both sides
        beam = [P(0.066, 0, 0.0), P(0.105, 0.022, 0.030), P(0.160 * w, 0.058, 0.060), P(0.200 * w, 0.070, 0.120), P(0.197 * w, 0.040, 0.190), P(0.160 * w, -0.012, 0.262 * w)]
        K.horn(beam, 0.0350, antler, n=34, tip=0.36)       # thick, and few tines: thin ones were lost against the rock (the art lead and the Lookout)
        for pts, r in (([(0.092, 0.012, 0.020), (0.092, -0.040, 0.062), (0.074, -0.086, 0.122)], 0.0245),         # the brow tine
                       ([(0.172 * w, 0.062, 0.074), (0.150, 0.098, 0.130), (0.112, 0.112, 0.200)], 0.0240),
                       ([(0.196 * w, 0.068, 0.108), (0.236, 0.046, 0.140), (0.250 * w, 0.006, 0.196)], 0.0225)):
            K.horn([P(*p) for p in pts], r, antler, n=16, tip=0.22)
        K.lathe([(0.026, -0.006), (0.043, 0.0), (0.047, 0.008), (0.040, 0.016), (0.028, 0.020)], plain, at=P(0.066, 0, 0.0), axis=beam[1] - beam[0], seg=18)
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
    lock = (y < 0.072) & (y > 0.010) & (np.abs(P[:, 0]) > 0.026) & (z < 0.095)          # falls from the temples; the rest goes back
    def fall(q, t):                     # back past the ears, then in, so it lies as one mass half her shoulders' width
        f_ = np.clip((ey + 0.115 - q[:, 1]) / 0.05, 0, 1) * (q[:, 2] > 1.46)
        gather = np.clip((np.abs(q[:, 0]) - 0.030) / 0.10, 0, 1) * np.clip((1.66 - q[:, 2]) / 0.12, 0, 1)
        return np.stack([-np.sign(q[:, 0]) * 0.55 * gather, 1.15 * f_ - 0.14 * (q[:, 2] < 1.42), 0 * f_], 1)
    B, NB = P[~lock], N[~lock]
    dirs = NB * 0.45 + np.stack([B[:, 0] * 2.0, np.full(len(B), 1.2), np.full(len(B), 0.10)], 1)
    # Lank (the owner on the panel: "lanker hair"): a thin wet cap to the shoulders, then limp, nearly straight strings, each
    # closed on its own tip, with the gown between them.
    cap = f.strands(B, dirs, 0.46, m, grav=0.62, spread=0.045, steps=24, wave=0.02, vary=0.45, hug=0.008, comb=fall, kids=26, r=0.00115, tuft=0.0062, close=0.86, seed=5)
    rnd = np.random.default_rng(12)
    pick = rnd.permutation(np.where(B[:, 2] - f.eye_l[2] < 0.075)[0])[:44]
    pick = pick[np.argsort(B[pick, 0])]
    lane = np.linspace(-0.165, 0.165, len(pick)) + rnd.normal(0, 0.011, len(pick))      # where each string hangs across her back
    def hang(q, t):
        g = fall(q, t)
        g[:, 0] = np.clip((lane - q[:, 0]) * 5.0, -0.5, 0.5) * np.clip((1.62 - q[:, 2]) / 0.12, 0, 1)
        return g
    back = f.strands(B[pick], dirs[pick], 1.24, m, grav=0.66, spread=0.05, steps=36, wave=0.03, vary=0.50, hug=0.014, comb=hang, kids=80, r=0.00115, tuft=0.0078, close=0.86, seed=15)
    A, NA, sa = P[lock], N[lock], s[lock]
    def fore(q, t):                     # before the shoulder and down over the collar, clear of the face
        cheek = np.clip((0.082 - np.abs(q[:, 0])) / 0.03, 0, 1) * (q[:, 2] > 1.50)
        near = np.clip((np.abs(q[:, 0]) - 0.105) / 0.05, 0, 1)
        # only from the temples, so that her profile is bare from the side (the art lead), and forward over the collar as they reach it
        on = np.clip((q[:, 1] + 0.095) / 0.05, 0, 1) * _s(q[:, 2], 1.58, 1.52)
        return np.stack([np.sign(q[:, 0]) * (0.45 * cheek - 0.55 * near), -0.95 * on, 0 * cheek], 1)
    lk = f.strands(A, NA * 0.35 + np.stack([sa * 0.6, np.full(len(A), 0.0), np.full(len(A), -0.2)], 1), 0.72, m, grav=0.62, spread=0.05, steps=26, wave=0.12, vary=0.5, hug=0.010, comb=fore, kids=22, r=0.00115, tuft=0.0050, close=0.80, seed=6)
    pick = np.random.default_rng(3).permutation(len(A))[:22]
    l2 = f.strands(A[pick], NA[pick] * 0.5 + np.stack([sa[pick] * 0.8, np.full(22, 0.0), np.full(22, -0.1)], 1), 0.86, m, grav=0.58, spread=0.10, steps=28, wave=0.20, vary=0.55, hug=0.022, comb=fore, kids=150, r=0.0012, tuft=0.0105, close=0.68, seed=16)
    for o, q, long in ((cap, B, 0.16), (back, lane, 0.86), (lk, A, 0.30), (l2, pick, 0.62)):      # how many strings, and how long they lie on the heap (`Rig.sunk`)
        o["strings"], o["long"] = len(q), long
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
    known = set(bpy.data.objects)
    def part(name, what, *a):           # each piece told which part of her it is, for the rig (`Rig.pose`)
        what(*a)
        for o in set(bpy.data.objects) - known:
            o["part"] = name
            known.add(o)
    part("skirt", skirt, f, gown)
    # the rags and the belt before the sleeves: laid over a sleeve, they stood off her hips when the arm rose
    part("skirt", rents, f, gown, f.tree(f.worn))
    part("belt", belt, f, bone_mat(BONE), gold_mat(None), f.tree(f.worn))
    part("sleeve_l", sleeve, f, gown, "l")
    part("sleeve_r", sleeve, f, gown, "r")
    part("collar", collar, f, gold, f.tree(f.worn))
    part("crown", crown, f, gold_mat("band", 0.07), bone_mat(ANTLER, True))
    part("hair", hair, f, f.tree([f.coll] + f.worn + f.hard))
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


# ---- her bones and her clips ----------------------------------------------------------------------------------------------------
# Posed in numpy, not with an armature: her body's own skeleton (gear_body.py) turned from the QUEEN stand it was dressed in, and each part
# carried its own way: the skin and the bodice by the bones' weights, the collar on the breast, the crown on the head, the sleeves hung from the
# arm (raised, they fall toward the shoulder), the skirt from the hips with its hem on the floor, the hair from the head down to the hips.
def _mix(a, b, t):
    return a + (b - a) * t


def _s(x, a=0.0, b=1.0):
    x = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1)
    return x * x * (3 - 2 * x)


def _both(up, low, hand):               # the same for both arms, given for her left
    m = lambda v: (-v[0], v[1], v[2])
    return {"upperarm_l": up, "lowerarm_l": low, "hand_l": hand, "upperarm_r": m(up), "lowerarm_r": m(low), "hand_r": m(hand)}


# Key poses: `aim` the way a bone points, `twist` degrees about itself (+ to her left), `curl` degrees more in each finger joint, `move` the whole of her
# (m), `trail` how far the hem hangs behind the hips and `lag` the hair (m, the way they lean: x, y), `flare` how much wider the hem. What a pose does not name is the stand's.
STANDS = {}
DRAWN = {"aim": {"spine_01": (0, 0.05, 1), "spine_02": (-0.05, 0.10, 1), "spine_03": (-0.10, 0.12, 1), "neck_01": (0.02, -0.10, 1), "head": (0.02, 0.22, 1),
                 "upperarm_r": (-0.82, 0.72, 0.36), "lowerarm_r": (-0.52, 0.42, 0.86), "hand_r": (-0.25, -0.20, 1.0),
                 "upperarm_l": (0.52, -0.42, -0.85), "lowerarm_l": (0.10, -0.95, -0.25), "hand_l": (0.02, -0.80, -0.60)},
         "twist": {"pelvis": -13, "spine_01": -7, "spine_02": -12, "spine_03": -13, "neck_01": 14, "head": 27}, "curl": {"r": 8, "l": 8}, "move": (0.02, 0.09, 0.015), "trail": (0.02, -0.09), "lag": (-0.02, 0.0)}
COILED = {**DRAWN, "curl": {"r": 24, "l": 14}, "move": (0.025, 0.115, 0.008), "trail": (0.02, -0.075), "lag": (-0.03, 0.01)}      # the hold creeps from one to the other (BITES `held`)
OVER = {"aim": {"spine_01": (0, -0.02, 1), "spine_02": (0, -0.08, 1), "spine_03": (0, -0.12, 1), "neck_01": (0, -0.16, 1), "head": (0, 0.20, 1),
                "upperarm_r": (-0.62, -0.42, 0.66), "lowerarm_r": (-0.20, -0.62, 0.76), "hand_r": (0.0, -0.90, 0.40),
                "upperarm_l": (0.50, -0.10, -0.95), "lowerarm_l": (0.22, -0.75, -0.6), "hand_l": (0.10, -0.60, -0.8)},
        "twist": {"pelvis": 4, "spine_01": 2, "spine_02": 4, "spine_03": 5, "neck_01": -4, "head": -7}, "curl": {"r": 4, "l": 8}, "move": (0, -0.06, 0), "trail": (0, 0.10), "lag": (0.0, 0.09)}
# He is half her height: she stoops, and the arm goes down to his breast, not out over his head.
RAKED = {"aim": {"spine_01": (0, -0.18, 1), "spine_02": (0.03, -0.42, 1), "spine_03": (0.05, -0.62, 1), "neck_01": (0, -0.50, 1), "head": (0, 0.02, 1),
                 "upperarm_r": (-0.10, -0.80, -0.62), "lowerarm_r": (0.10, -0.62, -0.80), "hand_r": (0.16, -0.62, -0.80),
                 "upperarm_l": (0.55, 0.25, -0.9), "lowerarm_l": (0.35, -0.45, -0.9), "hand_l": (0.15, -0.35, -1)},
         "twist": {"pelvis": 13, "spine_01": 5, "spine_02": 11, "spine_03": 12, "neck_01": -12, "head": -23}, "curl": {"r": 22, "l": 10}, "move": (0, -0.17, -0.055), "trail": (-0.02, 0.17), "lag": (0.03, 0.09), "flare": 0.06}
ACROSS = {"aim": {"spine_01": (0, -0.17, 1), "spine_02": (0.06, -0.38, 1), "spine_03": (0.10, -0.54, 1), "neck_01": (0, -0.44, 1), "head": (0, 0.05, 1),
                  "upperarm_r": (0.10, -0.76, -0.70), "lowerarm_r": (0.36, -0.60, -0.82), "hand_r": (0.42, -0.45, -0.88),
                  "upperarm_l": (0.58, 0.32, -0.9), "lowerarm_l": (0.38, -0.35, -0.9), "hand_l": (0.15, -0.30, -1)},
          "twist": {"pelvis": 17, "spine_01": 7, "spine_02": 13, "spine_03": 14, "neck_01": -14, "head": -26}, "curl": {"r": 26, "l": 10}, "move": (0.03, -0.17, -0.06), "trail": (-0.05, 0.11), "lag": (0.06, 0.05), "flare": 0.08}
# ... and up from it, the hem swinging on past her hips and the hair after it
RISES = {"aim": {"spine_01": (0, -0.08, 1), "spine_02": (0.03, -0.18, 1), "spine_03": (0.05, -0.25, 1), "neck_01": (0, -0.24, 1), "head": (0, 0.20, 1),
                 "upperarm_r": (0.02, -0.38, -1.0), "lowerarm_r": (0.26, -0.60, -0.85), "hand_r": (0.30, -0.25, -1),
                 "upperarm_l": (0.50, 0.20, -0.95), "lowerarm_l": (0.32, -0.40, -0.95), "hand_l": (0.12, -0.30, -1)},
         "twist": {"pelvis": 7, "spine_01": 3, "spine_02": 5, "spine_03": 5, "neck_01": -5, "head": -9}, "curl": {"r": 12, "l": 5}, "move": (0.015, -0.07, -0.015), "trail": (0.05, -0.05), "lag": (-0.02, -0.04), "flare": 0.03}
OPEN = {"aim": {"spine_02": (0, 0.03, 1), "spine_03": (0, 0.05, 1), "head": (0, 0.30, 1), **_both((0.95, -0.22, -0.30), (0.62, -0.72, 0.02), (0.45, -0.88, 0.12))},
        "curl": {"r": -2, "l": -2}, "trail": (0, 0.0), "lag": (0, 0.01)}
RAISED = {"aim": {"spine_01": (0, 0.05, 1), "spine_02": (0, 0.09, 1), "spine_03": (0, 0.12, 1), "neck_01": (0, 0.06, 1), "head": (0, 0.56, 1), **_both((0.90, -0.10, 0.60), (0.40, -0.16, 1.0), (0.28, -0.40, 0.90))},
          "curl": {"r": 3, "l": 3}, "move": (0, 0.06, 0.03), "trail": (0, -0.06), "lag": (0, -0.03), "flare": -0.05}
HELD = {**RAISED, "aim": {**RAISED["aim"], "spine_03": (0, 0.17, 1), "head": (0, 0.66, 1), **_both((0.86, -0.02, 0.70), (0.34, -0.10, 1.0), (0.24, -0.28, 0.95))},
        "curl": {"r": 20, "l": 20}, "move": (0, 0.075, 0.055), "trail": (0, -0.05), "flare": -0.07}
DOWN = {"aim": {"spine_01": (0, -0.62, 1), "spine_02": (0, -1.0, 0.62), "spine_03": (0, -1.0, 0.36), "neck_01": (0, -1.0, 0.62), "head": (0, -0.42, 1), **_both((0.26, -0.52, -0.82), (0.06, -0.26, -1.0), (0.10, -0.85, -0.52))},
        "curl": {"r": -4, "l": -4}, "move": (0, -0.16, -0.43), "trail": (0, 0.10), "lag": (0, 0.05), "flare": 0.30}
SETTLED = {**DOWN, "curl": {"r": 12, "l": 12}, "move": (0, -0.17, -0.46), "trail": (0, 0.04), "lag": (0, -0.02), "flare": 0.36}      # her weight comes down after her hands
REBOUNDS = {"aim": {"spine_01": (0, -0.08, 1), "spine_02": (0, -0.18, 1), "spine_03": (0, -0.24, 1), "neck_01": (0, -0.24, 1), "head": (0, 0.16, 1), **_both((0.38, -0.28, -0.95), (0.24, -0.62, -0.80), (0.12, -0.60, -0.80))},
            "curl": {"r": 4, "l": 4}, "move": (0, -0.05, -0.01), "trail": (0, -0.06), "lag": (0, -0.05), "flare": 0.05}
FAILS = {"aim": {"spine_02": (0.02, 0.10, 1), "spine_03": (0.04, 0.16, 1), "neck_01": (0.05, 0.10, 1), "head": (0.10, 0.72, 1), **_both((0.60, -0.12, -0.80), (0.42, -0.60, -0.70), (0.30, -0.60, -0.75))},
         "curl": {"r": -4, "l": -4}, "lag": (0, 0.02)}
SLUMPS = {"aim": {"spine_02": (0, -0.12, 1), "spine_03": (0.02, -0.22, 1), "neck_01": (0.03, -0.45, 1), "head": (0.06, -0.10, 1), **_both((0.36, -0.05, -1), (0.16, -0.20, -1), (0.06, -0.15, -1))},
          "curl": {"r": 4, "l": 4}, "lag": (0, 0.0)}

# Each clip: how many frames, and its key poses by frame; between two keys she eases from one to the other ("in": gathering speed, "out": losing it).
# data/monster_types.gd BITES has the frames the game plays by: Attack gathers to 7 and lands on 10, Cast to 9 and 12.
CLIPS = {
    "Idle": (16, [(0, STANDS, "")]),
    "Attack": (16, [(0, STANDS, ""), (5, DRAWN, "both"), (7, COILED, "both"), (8, OVER, "in"), (10, RAKED, "out"), (12, ACROSS, "out"), (14, RISES, "both"), (16, STANDS, "both")]),
    "Cast": (20, [(0, STANDS, ""), (3, OPEN, "both"), (7, RAISED, "both"), (9, HELD, "both"), (12, DOWN, "in"), (14, SETTLED, "out"), (18, REBOUNDS, "both"), (20, STANDS, "both")]),
    "Death": (16, [(0, STANDS, ""), (3, FAILS, "out"), (7, SLUMPS, "both"), (15, SLUMPS, "")]),
}
NECK = np.array([0.0, 0.01, 1.50])


def key_at(clip, i):
    n, K_ = CLIPS[clip]
    a = max((k for k in K_ if k[0] <= i), key=lambda k: k[0])
    b = min((k for k in K_ if k[0] > i), key=lambda k: k[0], default=a)
    t = (i - a[0]) / max(1, b[0] - a[0])
    t = {"both": float(_s(t)), "in": t ** 1.7, "out": 1 - (1 - t) ** 1.7}.get(b[2], t)
    full = lambda p: {"aim": {**{k: v for k, v in QUEEN["aim"].items() if k.split("_")[0] in ("spine", "neck", "head", "upperarm", "lowerarm", "hand")}, **p.get("aim", {})}, **{k: v for k, v in p.items() if k != "aim"}}
    A, B_ = full(a[1]), full(b[1])
    out = {"aim": {k: _mix(unit(np.array(A["aim"][k], float)), unit(np.array(B_["aim"][k], float)), t) for k in A["aim"]}}
    for g in ("twist", "curl"):
        out[g] = {k: _mix(A.get(g, {}).get(k, 0), B_.get(g, {}).get(k, 0), t) for k in set(A.get(g, {})) | set(B_.get(g, {}))}
    for g, z in (("move", (0, 0, 0)), ("trail", (0, 0.03)), ("lag", (0, 0)), ("flare", 0.0)):
        out[g] = _mix(np.array(A.get(g, z), float), np.array(B_.get(g, z), float), t)
    return out


class Rig:
    def __init__(self):
        from mathutils import kdtree
        self.b = b = body()
        self.G0, self.H0, self.Q0 = b.G, b.H, b.Q
        self.parts = []
        W = b.m["W"]
        ids = np.unique(np.concatenate([np.array(f) for f in b.m["F"]["body"]]))
        kd = kdtree.KDTree(len(ids))
        for i in ids:
            kd.insert(Vector(b.pos[i]), int(i))
        kd.balance()
        for o in bpy.data.objects:
            if o.type not in ("MESH", "CURVE", "CURVES"):
                continue
            X, kind = self.read(o), o.get("part", o.name.split(".")[0])
            it = {"o": o, "X": X, "part": kind}
            if kind == "skin":
                it["W"] = W[ids]
                assert len(ids) == len(X), "her skin is not the body's"
            elif kind == "shirt":
                N = [kd.find_n(Vector(x), 5) for x in X]
                w = np.array([[1 / (d + 0.004) for _, _, d in n] for n in N])
                it["W"] = np.einsum("ij,ijk->ik", w / w.sum(1, keepdims=True), W[np.array([[i for _, i, _ in n] for n in N])])
            elif kind == "hair":
                it["n"], it["strings"], it["long"] = len(X) // len(o.data.curves), o["strings"], o["long"]
                it["r"] = np.repeat(np.random.default_rng(7).random(len(X) // it["n"]), it["n"])
                it["u"] = np.tile(np.linspace(0, 1, it["n"]), len(X) // it["n"])
            self.parts.append(it)

    @staticmethod
    def read(o):
        if o.type == "MESH":
            v = np.empty(len(o.data.vertices) * 3, np.float32)
            o.data.vertices.foreach_get("co", v)
        elif o.type == "CURVES":
            v = np.empty(len(o.data.points) * 3, np.float32)
            o.data.attributes["position"].data.foreach_get("vector", v)
        else:
            v = np.array([list(p.co)[:3] for s in o.data.splines for p in (s.bezier_points if s.type == "BEZIER" else s.points)])
        return v.reshape(-1, 3).astype(float)

    @staticmethod
    def write(o, X):
        v = np.asarray(X, np.float32).reshape(-1)
        if o.type == "MESH":
            o.data.vertices.foreach_set("co", v)
            o.data.update()
        elif o.type == "CURVES":
            o.data.attributes["position"].data.foreach_set("vector", v)
            o.data.update_tag()
        else:
            i = 0
            for s in o.data.splines:
                for p in (s.bezier_points if s.type == "BEZIER" else s.points):
                    if s.type == "BEZIER":
                        d = Vector(X[i]) - p.co
                        p.handle_left, p.handle_right, p.co = p.handle_left + d, p.handle_right + d, p.co + d
                    else:
                        p.co = (*X[i], p.co[3])
                    i += 1

    def bones(self, p):
        """Every bone's turn and place, from the stand's."""
        G, H, C, par = {}, {}, {}, self.b.m["rig"]
        for n in self.b.names:
            u = par[n]["parent"]
            c = C[u] if u else np.eye(3)
            H[n] = H[u] + c @ (self.H0[n] - self.H0[u]) if u else self.H0[n] + p["move"]
            d = c @ (self.Q0[n] - self.H0[n])
            if n in p["aim"]:
                a = align(d, p["aim"][n])
                c, d = a @ c, a @ d
            if p["twist"].get(n):
                c = rot(unit(d), math.radians(p["twist"][n])) @ c
            f = n.split("_")[0]
            if f in ("index", "middle", "ring", "pinky") and p["curl"].get(n[-1]):
                q = self.b.palm[n[-1]]
                c = rot(unit(c @ np.cross(unit(self.Q0[n] - self.H0[n]), q["normal"])), math.radians(p["curl"][n[-1]])) @ c
            C[n], G[n] = c, c @ self.G0[n]
        self.C, self.H = C, H

    def on(self, n, X):
        return (X - self.H0[n]) @ self.C[n].T + self.H[n]

    def weighted(self, X, W):
        P = np.zeros_like(X)
        for i, n in enumerate(self.b.names):
            w = W[:, i:i + 1]
            u = w[:, 0] > 1e-4
            if u.any():
                P[u] += w[u] * self.on(n, X[u])
        return P / np.maximum(W.sum(1, keepdims=True), 1e-6)

    def hung(self, X, s, ph=0.0, sway=0.0):
        """A sleeve: its top turns with the arm, what hangs off it hangs down, and with the arm raised it slides toward the shoulder."""
        a, e = "upperarm_" + s, "lowerarm_" + s
        A, B_, A1, B1 = self.H0[a], self.H0[e], self.H[a], self.H[e]
        L, d0, d1 = np.linalg.norm(B_ - A), unit(B_ - A), unit(B1 - A1)
        t = np.clip((X - A) @ d0 / L, 0, 1.12)[:, None]
        o = X - (A + d0 * L * t)
        up = float(np.clip((d1[2] + 0.55) / 1.1, 0, 1))
        turned = float(np.clip(math.degrees(math.acos(float(np.clip(d0 @ d1, -1, 1)))) / 60, 0, 1))
        r = np.linalg.norm(o, axis=1, keepdims=True)
        w = o @ self.C[a].T / np.maximum(r, 1e-6)
        rest = np.maximum(r - 0.055, 0)
        way = w + turned * np.array([0, 0, -2.4]) + sway * 0.13 * np.array([math.sin(ph - 1.9), 0.6 * math.sin(ph - 2.6), 0])
        way /= np.maximum(np.linalg.norm(way, axis=1, keepdims=True), 1e-6)
        q = A1 + d1 * L * (t * (1 - 0.30 * up)) + w * np.minimum(r, 0.055) + way * rest
        k = _s((X - A) @ d0 / L, -0.05, 0.30)[:, None]          # its top is sewn to the shoulder of the bodice
        return self.on("spine_03", X) * (1 - k) + q * k

    def skirts(self, X, p, ph, sway):
        t = np.clip((WAIST - X[:, 2]) / WAIST, 0, 1)[:, None]
        s = _s(t)
        top = self.on("pelvis", X)
        P = top * (1 - s) + (X + [p["move"][0] * 0.8, p["move"][1] * 0.8, 0]) * s
        P[:, :2] += p["trail"] * t ** 1.7
        th = np.arctan2(X[:, 0], -X[:, 1])
        d = np.stack([np.sin(th), -np.cos(th)], 1)
        P[:, :2] += d * (t[:, 0] ** 1.4 * (sway * (0.72 + 0.28 * -np.cos(th)) * (0.017 * np.sin(ph + 2 * th) + 0.008 * np.sin(ph * 2 - 3 * th + 1.0)) + p["flare"] * np.linalg.norm(X[:, :2], axis=1)))[:, None]
        P[:, 0] += t[:, 0] ** 1.6 * sway * 0.014 * math.sin(ph - 0.7)
        return P

    def locks(self, X, it, p, ph, sway):
        z = X[:, 2]
        h, c = _s(z, 1.36, 1.66)[:, None], _s(z, 0.95, 1.30)[:, None]
        P = self.on("head", X) * h + (1 - h) * (self.on("spine_03", X) * c + self.on("pelvis", X) * (1 - c))
        t = np.clip((1.62 - z) / 1.0, 0, 1)
        P[:, :2] += p["lag"] * (t ** 1.3)[:, None]
        P[:, 0] += t ** 1.4 * sway * 0.013 * np.sin(ph - 1.6 - 1.1 * t + 0.9 * it["r"])
        P[:, 1] += t ** 1.4 * sway * 0.008 * np.maximum(0, np.sin(ph - 2.2 + 0.7 * it["r"]))
        return P

    def pose(self, clip, i):
        n = CLIPS[clip][0]
        p = key_at(clip, i)
        ph = 2 * math.pi * i / 16
        sway = {"Idle": 2.6, "Death": 1.0}.get(clip, 1.4)
        if clip == "Idle":              # she floats: a breath in the breast, the arms with it, the head still over it all
            br = math.sin(ph)
            p["move"] = np.array([0.010 * math.sin(ph - 1.0), 0, 0.017 * math.sin(ph - 0.5)])
            for q in ("spine_02", "spine_03"):
                p["aim"][q] = p["aim"][q] + [0, 0.022 * br, 0]
            for q, sg in (("l", 1), ("r", -1)):
                p["aim"]["upperarm_" + q] = p["aim"]["upperarm_" + q] + [0.055 * sg * math.sin(ph - 0.6), 0.04 * math.sin(ph - 0.6), 0]
                p["aim"]["lowerarm_" + q] = p["aim"]["lowerarm_" + q] + [0.05 * sg * math.sin(ph - 1.2), 0.09 * math.sin(ph - 1.2), 0]
                p["aim"]["hand_" + q] = p["aim"]["hand_" + q] + [0, 0.18 * math.sin(ph - 1.9), 0]
                p["curl"][q] = 9.0 * math.sin(ph - 2.2 - 0.5 * (sg > 0))
        self.bones(p)
        fall = float(_s(i, 3.5, 13.5)) if clip == "Death" else 0.0
        for it in self.parts:
            o, X, k = it["o"], it["X"], it["part"]
            if k in ("skin", "shirt"):
                P = self.weighted(X, it["W"])
            elif k == "eye" or k == "crown":
                P = self.on("head", X)
            elif k == "collar":
                P = self.on("spine_03", X)
            elif k.startswith("sleeve"):
                P = self.hung(X, k[-1], ph, sway)
            elif k == "hair":
                P = self.locks(X, it, p, ph, sway)
            else:
                P = self.skirts(X, p, ph, sway)
            if clip == "Death":
                P = self.sunk(P, it, fall, i)
            self.write(o, P)

    LAY = unit(np.array([0.80, 0.42, 0.0]))        # which way the gown falls: over to her left and back

    def heap(self, P, lift=0.0, smooth=0.0):
        """Where a point of the empty gown comes to lie: one flat spill of cloth, the skirt spread where she stood and the breast fallen to one side,
        with a few long folds along it. A gown let straight down lay in a ring of petals, and read as dead leaves (the art lead)."""
        d, e = self.LAY, np.array([-self.LAY[1], self.LAY[0], 0])
        z = np.clip(P[:, 2], 0, 1.55)
        r = np.linalg.norm(P[:, :2], axis=1)
        t = np.clip((WAIST - z) / WAIST, 0, 1)
        plain = r * (1 - smooth) + (0.095 + 0.222 * t ** 0.75) * smooth       # its pleats let out
        E = P * (plain / np.maximum(r, 1e-6))[:, None]
        th = np.arctan2(P[:, 1], P[:, 0])
        far = 1.24 + 0.55 * np.array([pnoise(Vector((math.cos(a) * 1.1, math.sin(a) * 1.1, 5.0))) for a in th])
        E = E * (1 + (far - 1) * _s(z, 1.0, 0.3))[:, None] + d * (0.46 * _s(z, 0.35, 1.45))[:, None]
        u, v = E @ e, E @ d
        no = np.array([pnoise(Vector((a * 2.6, b * 1.3, c * 0.8))) for a, b, c in zip(u, v, z)])
        E += e * (0.10 * no)[:, None]
        E[:, 2] = 0.012 + 0.085 * _s(z, 0.0, 1.3) + 0.075 * (0.5 + 0.5 * np.sin(u * 23 + 5.0 * no + 1.0 * v)) ** 2 * _s(z, 0.0, 0.25) + 0.03 * np.maximum(0, no) + lift
        return E

    def sunk(self, P, it, k, i):
        """Death: she goes down into her gown until it lies empty, the crown on it. k 0 standing, 1 gone."""
        o, part = it["o"], it["part"]
        o.hide_render = part in ("skin", "eye") and k > 0.90
        if k <= 0:
            return P
        belly = 1 + 0.16 * math.sin(math.pi * k)
        if part == "crown":             # it rides her head down and is left on the breast of the gown, tipped to one side
            c = self.on("head", np.array([[0, 0.02, 1.74]]))[0]
            R = rot(np.array([-self.LAY[1], self.LAY[0], 0]), math.radians(18) * _s(k, 0.55, 1))
            return (P - c) @ R.T + _mix(c, self.LAY * 0.47 + [0, 0, 0.235], k)
        if part == "collar":
            c = self.on("spine_03", NECK[None])[0]
            return (P - c) @ rot(np.array([1.0, 0, 0]), math.radians(9) * k).T * [1, 1, 1 - 0.6 * k] + _mix(c, self.LAY * 0.42 + [0, 0, 0.125], k)
        if part in ("skin", "eye"):
            hd = _s(P[:, 2], 1.44, 1.54)[:, None]
            low = P * [1 - 0.75 * k, 1 - 0.75 * k, 1 - k] + self.LAY * (0.46 * k * _s(P[:, 2], 0.35, 1.45))[:, None]
            head = (P - [0, 0, 1.5]) * (1 - 0.75 * k) + [0, 0, 1.5 * (1 - k) - 0.10 * k] + self.LAY * 0.42 * k      # under the crown and the collar all the way
            return low * (1 - hd) + head * hd
        if part == "belt":              # each bone and cord whole: it tips over and lies on the cloth
            c = P.mean(0)
            to = self.heap(c[None], 0.045)[0]
            ax = unit(np.array([-c[1], c[0], 0]) + 1e-6)
            long = float(np.ptp(P[:, 2])) > 0.04 and float(np.ptp(P[:, 0])) < 0.2
            return (P - c) @ (rot(ax, math.radians(78) * k * (-1 if long else 0))).T * [1, 1, 1 if long else 1 - 0.8 * k] + _mix(c, to, k)
        if part == "hair":              # it stays, spilled from the crown down over the cloth
            n, m, u = it["n"], it["strings"], it["u"]
            of = np.repeat(np.arange(len(P) // n) % m, n)               # each string goes its own way, its strands with it
            rnd = np.random.default_rng(m)
            a = math.atan2(-self.LAY[1], -self.LAY[0]) + rnd.normal(0, 0.20, m)[of] * (0.5 + 0.5 * u)
            L = it["long"] * rnd.uniform(0.45, 1.0, m)[of] * u
            ph = rnd.uniform(0, 6.28, m)[of]
            w = 0.030 * np.sin(math.pi * u) * np.sin(0.8 * ph) + 0.022 * u * np.sin(9 * u * it["long"] + ph) + rnd.normal(0, 0.035, m)[of] * u
            E = np.stack([np.cos(a) * L - np.sin(a) * w, np.sin(a) * L + np.cos(a) * w, 0 * u], 1) + self.LAY * 0.42
            X = it["X"].reshape(-1, n, 3)
            E += np.clip((X - X[np.arange(len(X)) % m]).reshape(-1, 3), -0.02, 0.02) * [0.8, 0.8, 0.3]
            E[:, 2] += 0.20 - 0.085 * _s(u) - 0.03 * u + 0.012 * np.sin(9 * u + ph)
            return _mix(P, E, _s(k, 0.05, 1.0))
        Q = _mix(P, self.heap(P, 0.0, 0.5 if part == "skirt" else 0.0), k)
        Q[:, :2] *= belly
        return Q


def clips(out, zoom, names, dirs, only=None, samples=16):
    """Her clips as raw strips for pack_sprites.py: twice the size and shrunk, every direction of one frame after another."""
    import json
    from PIL import Image
    import render_chars as RC
    os.makedirs(out, exist_ok=True)
    bpy.ops.wm.open_mainfile(filepath=BLEND)
    sc = bpy.context.scene
    RC.ZOOM[0] = zoom
    RC.frame_size(FRAME, FEET)
    r = sc.render
    r.resolution_percentage, r.use_persistent_data = 200, True
    r.use_border, r.use_crop_to_border = True, False
    r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = 0.17, 0.83, 1 - 490 / FRAME, 1 - 60 / FRAME
    sc.cycles.samples = samples
    if os.environ.get("DENOISE") == "0":
        sc.cycles.use_denoising = False
    rig = Rig()
    tmp = os.path.join(OUT, "clip_%d.png" % os.getpid())
    for a in names:
        n = CLIPS[a][0]
        fr = [i for i in (only or range(n)) if i < n]
        strips = {d: Image.new("RGBA", (FRAME * len(fr), FRAME)) for d in dirs}
        for j, i in enumerate(fr):
            rig.pose(a, i)
            for d in dirs:
                turn(d)
                r.filepath = tmp
                bpy.ops.render.render(write_still=True)
                strips[d].paste(RC.shrink(Image.open(tmp), 2), (FRAME * j, 0))
            print(a, i, flush=True)
        for d in dirs:
            strips[d].save(os.path.join(out, "%s_Body_%03d.png" % (a, d)))
    os.remove(tmp)
    json.dump({"frame": FRAME, "feet": FEET, "full": True, "room": 5}, open(os.path.join(out, "meta.json"), "w"))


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
    elif what == "clips":
        d_ = [int(x) for x in (sys.argv[5] if len(sys.argv) > 5 else "0,45,90,135,180,225,270,315").split(",")]
        o_ = [int(x) for x in os.environ["FRAMES"].split(",")] if os.environ.get("FRAMES") else None
        clips(sys.argv[2], float(sys.argv[3]), sys.argv[4].split(","), d_, o_, int(os.environ.get("SAMPLES", "16")))
