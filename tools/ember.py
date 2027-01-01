#!/usr/bin/env python3
"""T210: Old Ember, the Den Mother: a great burnt vixen with seven charred tails, built in code from the owner's pictures
(plan/pictures.md, old-ember-side-2.jpg; plan/later.md, "The two bosses' own looks").

    pip install bpy numpy pillow scikit-image
    python3 tools/ember.py build                    # her model, once: tools/.cache/ember/ember.blend (~30 s); GREY=1: the bare body in flat grey
    python3 tools/ember.py look <out.png> [180,90]  # large, from eye height and from the game's camera
    python3 tools/ember.py stand <dir> <zoom> [dirs]    # sprites at the game's size, 2x and shrunk as every set
    python3 tools/ember.py panel <dir> <out> [pic..]    # the target panel, from <dir>'s looks and tools/tests/t210_shots.gd's shots; with the
                                                    # owner's pictures it is for the owner only, never committed (plan/pictures.md)

The ordinary fox's model (render_chars.py ANIMALS["fox"]) has 107 points and a head as long as its back, which is what read as a squirrel; only the
idea of its tails is kept. Her body is one skin drawn round a sum of muscles (PARTS), each tied to a bone, so the same list gives the shape, the
skin's weights, and which way, how long and how steep the fur lies. Metres; x her left, -y the way she faces, z up, feet on 0, 1.15 m at the shoulder.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import bpy  # noqa: E402
import numpy as np  # noqa: E402
from mathutils import Vector  # noqa: E402

OUT = os.path.join(HERE, ".cache", "ember")
BLEND = os.path.join(OUT, "ember.blend")
GREY = bool(os.environ.get("GREY"))
FRAME, FEET = 512, 320
MIDDLE = 0.06                   # metres: the point of her (y) that stands on the tile's middle, half way between her paws
VOXEL = 0.0085

# Paler than the owner's picture (rust #63381f #885330 #a87046, skin #342925 #524541, legs #332c2a): her den's light brings them down to those.
RUST = [(0.52, 0.30, 0.18), (0.77, 0.47, 0.275), (0.95, 0.71, 0.47)]      # shade, middle, light
CHAR = [(0.14, 0.118, 0.112), (0.28, 0.232, 0.215)]
LEGS = [(0.24, 0.20, 0.19), (0.41, 0.335, 0.30)]
GREYS = [(0.70, 0.65, 0.60), (1.0, 0.96, 0.90)]
SKIN = [(0.15, 0.13, 0.125), (0.37, 0.315, 0.295)]

# ---- her body: (bone, kind, shape, blend, (fur's way), fur's length, fur's lift) ------------------------------------------------
# "cap": from a to b, radii ra to rb, its width times sx; "ell": centre, radii. Given for her left, the right is the mirror.
BACK, DOWN = (0, 1, -0.25), (0, 0.25, -1)


def parts():
    P = []

    def cap(bone, a, b, ra, rb, sx=1.0, way=BACK, fur=0.05, lift=18, k=0.030, both=False):
        for s in ((1, -1) if both else (1,)):
            m = np.array([s, 1, 1.0])
            P.append(dict(bone=bone + ({1: "_l", -1: "_r"}[s] if both else ""), kind="cap", a=np.array(a) * m, b=np.array(b) * m, ra=ra, rb=rb, sx=sx,
                          way=np.array(way) * m, fur=fur, lift=lift, k=k))

    def ell(bone, c, r, way=BACK, fur=0.05, lift=18, k=0.030, both=False):
        for s in ((1, -1) if both else (1,)):
            m = np.array([s, 1, 1.0])
            P.append(dict(bone=bone + ({1: "_l", -1: "_r"}[s] if both else ""), kind="ell", a=np.array(c) * m, r=np.array(r), way=np.array(way) * m, fur=fur, lift=lift, k=k))

    # the trunk: deep in the chest, high and heavy at the shoulder, drawn up to a lean loin
    ell("chest", (0, -0.27, 0.800), (0.200, 0.43, 0.320), fur=0.105, lift=24)
    ell("chest", (0, -0.53, 0.79), (0.145, 0.19, 0.235), way=(0, 0.35, -1), fur=0.17, lift=26)
    ell("chest", (0, -0.42, 1.065), (0.135, 0.26, 0.130), fur=0.115, lift=32)
    cap("loin", (0, -0.05, 0.925), (0, 0.50, 0.935), 0.188, 0.165, 0.86, fur=0.10, lift=24)
    ell("loin", (0, 0.10, 0.80), (0.140, 0.34, 0.145), way=(0, 0.8, -0.6), fur=0.135, lift=24)
    ell("pelvis", (0, 0.61, 0.945), (0.160, 0.225, 0.175), fur=0.10, lift=24)
    cap("pelvis", (0, 0.70, 1.0), (0, 0.84, 1.035), 0.115, 0.110, way=(0, 1, 0.45), fur=0.17, lift=36)
    # neck and head: the neck carried forward, the head long and low
    cap("neck", (0, -0.46, 0.975), (0, -0.76, 1.265), 0.195, 0.150, 0.90, way=(0, 0.9, -0.55), fur=0.16, lift=28)
    cap("neck2", (0, -0.74, 1.255), (0, -0.89, 1.365), 0.146, 0.124, 0.98, way=(0, 0.9, -0.5), fur=0.135, lift=28)
    ell("head", (0, -1.000, 1.315), (0.116, 0.125, 0.092), way=(0, 1, 0.1), fur=0.042, lift=20, k=0.018)
    ell("head", (0.074, -1.005, 1.262), (0.056, 0.092, 0.066), way=(0.55, 1, -0.50), fur=0.125, lift=30, k=0.018, both=True)
    cap("head", (0, -1.05, 1.298), (0, -1.335, 1.212), 0.078, 0.032, 0.95, way=(0, 1, 0.25), fur=0.024, lift=16, k=0.020)
    cap("head", (0, -1.07, 1.258), (0, -1.305, 1.192), 0.060, 0.029, 1.05, way=(0, 1, -0.2), fur=0.026, lift=16, k=0.014)
    cap("jaw", (0, -1.02, 1.218), (0, -1.280, 1.150), 0.046, 0.019, 1.1, way=(0, 1, -0.3), fur=0.026, lift=14, k=0.007)
    ell("head", (0.056, -1.100, 1.345), (0.026, 0.045, 0.018), way=(0, 1, 0.2), fur=0.015, lift=10, k=0.012, both=True)      # brows
    # the forelegs: the shoulder heavy, the rest long and dry
    cap("scapula", (0.105, -0.37, 1.045), (0.150, -0.585, 0.815), 0.118, 0.145, 0.82, way=(0, 0.7, -0.8), fur=0.10, lift=24, both=True)
    cap("upperarm", (0.150, -0.585, 0.800), (0.165, -0.385, 0.610), 0.138, 0.100, 0.88, way=(0, 0.5, -1), fur=0.085, lift=24, both=True)
    cap("forearm", (0.165, -0.385, 0.600), (0.158, -0.430, 0.205), 0.062, 0.035, way=DOWN, fur=0.040, lift=24, both=True)
    ell("forearm", (0.158, -0.432, 0.198), (0.036, 0.040, 0.040), way=DOWN, fur=0.022, both=True)
    cap("forepaw", (0.158, -0.432, 0.195), (0.158, -0.475, 0.070), 0.032, 0.033, way=DOWN, fur=0.020, both=True)
    ell("forepaw", (0.158, -0.525, 0.036), (0.046, 0.085, 0.034), way=(0, -1, -0.2), fur=0.012, lift=18, both=True)
    for x in (-0.034, -0.012, 0.012, 0.034):
        cap("forepaw", (0.158 + x * 1.1, -0.555, 0.034), (0.158 + x * 1.4, -0.640 + abs(x) * 0.8, 0.020), 0.018, 0.015, way=(0, -1, -0.3), fur=0.008, lift=14, k=0.006, both=True)
    # the hind legs: the thigh broad and flat, the hock high and sharp
    cap("thigh", (0.110, 0.60, 0.940), (0.158, 0.455, 0.665), 0.172, 0.112, 0.76, way=(0, 0.75, -0.8), fur=0.115, lift=24, both=True)
    cap("thigh", (0.110, 0.725, 0.900), (0.145, 0.620, 0.580), 0.108, 0.060, 0.75, way=(0, 0.7, -0.9), fur=0.14, lift=26, both=True)
    cap("shin", (0.158, 0.455, 0.645), (0.148, 0.745, 0.360), 0.070, 0.033, 0.90, way=(0, 0.8, -0.8), fur=0.040, both=True)
    ell("hock", (0.148, 0.765, 0.358), (0.030, 0.034, 0.038), way=DOWN, fur=0.022, both=True)
    cap("hock", (0.148, 0.758, 0.350), (0.148, 0.700, 0.070), 0.030, 0.032, way=DOWN, fur=0.022, both=True)
    ell("hindpaw", (0.148, 0.645, 0.035), (0.043, 0.088, 0.033), way=(0, -1, -0.2), fur=0.012, lift=18, both=True)
    for x in (-0.032, -0.011, 0.011, 0.032):
        cap("hindpaw", (0.148 + x * 1.1, 0.615, 0.033), (0.148 + x * 1.4, 0.530 + abs(x) * 0.8, 0.019), 0.017, 0.014, way=(0, -1, -0.3), fur=0.008, lift=14, k=0.006, both=True)
    for p in P:
        if p["bone"] in ("head", "jaw"):                # as broad as in her picture: a fox's face is most of its look
            for q in ("a", "b"):
                if q in p:
                    p[q] = big(p[q])
            for q in ("r", "ra", "rb"):
                if q in p:
                    p[q] = p[q] * HEAD
        elif not p["bone"].startswith("neck"):          # and broader than a fox: seen from before, its own width was a post's
            for q in ("a", "b", "r"):
                if q in p:
                    p[q] = p[q] * np.array([BROAD, 1, 1])
        if p["bone"][:-2] in ("forearm", "forepaw", "shin", "hock", "hindpaw"):
            for q in ("r", "ra", "rb"):
                if q in p:
                    p[q] = p[q] * (1.20 if p["bone"].startswith(("forepaw", "hindpaw")) else 1.48)
    return P


HEAD, BROAD, LIFT, NAPE = 1.38, 1.30, np.array([0.0, 0.05, 0.085]), np.array([0.0, -0.93, 1.270])


def big(v):
    return NAPE + LIFT + (np.asarray(v, float) - NAPE) * HEAD


TAIL_ROOT = np.array([0.0, 0.83, 1.045])
# Seven from one root, each in its own time: (length m, lean to her left at root and tip, height round the side view's circle at root and tip: 90 is
# straight up, 0 level behind her; girth, S wave), degrees. Even steps of height make the fan seen from the side. Seen from behind the camera looks down
# 42 degrees, so a tail lower than that points down the screen: the low ones lean far out (a fan), or all seven make a star (draft 1).
TAILS = [(1.46, (4, 12), (86, 112), 0.95, 9), (1.52, (-16, -34), (72, 96), 1.0, -9), (1.56, (20, 38), (56, 80), 1.05, 10), (1.50, (-6, -10), (40, 62), 1.05, -9),
         (1.50, (34, 58), (26, 48), 1.0, 10), (1.50, (-36, -62), (16, 30), 1.0, -10), (1.40, (34, 58), (2, -24), 1.05, 10)]
TAIL_R = 0.125                  # the core under the hair


def unit(v):
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)


def smooth(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def fbm(P, scale, seed=0, octaves=3):
    """Value noise, 0 to 1 about 0.5, on any number of points at once."""
    out, amp, tot = np.zeros(len(P)), 1.0, 0.0
    for o in range(octaves):
        q = P * scale * 2 ** o + 31.7 * (seed + 1) + 17.3 * o
        i = np.floor(q).astype(np.int64)
        f = q - i
        f = f * f * (3 - 2 * f)
        v = np.zeros(len(P))
        for c in range(8):
            b = np.array([c & 1, (c >> 1) & 1, (c >> 2) & 1])
            j = i + b
            h = (j[:, 0] * 73856093) ^ (j[:, 1] * 19349663) ^ (j[:, 2] * 83492791) ^ (seed * 2654435761)
            h = ((h ^ (h >> 13)) * 1274126177) & 0xffffffff
            v += np.prod(np.where(b == 1, f, 1 - f), axis=1) * (((h ^ (h >> 16)) & 0xffff) / 65535.0)
        out, tot, amp = out + amp * v, tot + amp, amp * 0.5
    return out / tot


def dist(p, P):
    """How far the points P are from a muscle's surface (less than 0 inside)."""
    if p["kind"] == "ell":
        q = P - p["a"]
        k0 = np.linalg.norm(q / p["r"], axis=1)
        return k0 * (k0 - 1) / np.maximum(np.linalg.norm(q / p["r"] ** 2, axis=1), 1e-6)
    m = np.array([1 / p["sx"], 1, 1])
    a, b = p["a"], p["b"]
    c = P.copy()
    mid = a[0] + (b[0] - a[0]) * np.clip(((P - a) @ (b - a)) / ((b - a) @ (b - a)), 0, 1)
    c[:, 0] = mid + (P[:, 0] - mid) * m[0]
    h = np.clip(((c - a) @ (b - a)) / ((b - a) @ (b - a)), 0, 1)
    return (np.linalg.norm(c - a - h[:, None] * (b - a), axis=1) - (p["ra"] + (p["rb"] - p["ra"]) * h)) * min(1.0, p["sx"])


def field(PT, P):
    """One skin round all of them: a smooth union, each muscle melting into the rest by its own `k`."""
    D = np.stack([dist(p, P) for p in PT], 1)
    d = D[:, 0]
    for i, p in enumerate(PT[1:], 1):
        k = p["k"]
        h = np.clip(0.5 + 0.5 * (d - D[:, i]) / k, 0, 1)
        d = d + (D[:, i] - d) * h - k * h * (1 - h)
    return d, D


def skin(PT):
    """The skin's points and faces, and how much each muscle has to say at every point."""
    from skimage.measure import marching_cubes
    lo, hi = np.array([-0.44, -1.58, -0.02]), np.array([0.44, 1.02, 1.62])
    n = np.ceil((hi - lo) / VOXEL).astype(int)
    ax = [lo[i] + VOXEL * np.arange(n[i]) for i in range(3)]
    vol = np.full(n, 0.2, np.float32)
    # only the cells near some muscle are worked out
    near = np.zeros(n, bool)
    for p in PT:
        pts = [p["a"]] if p["kind"] == "ell" else [p["a"], p["b"]]
        r = p["r"] if p["kind"] == "ell" else np.full(3, max(p["ra"], p["rb"]))
        a, b = np.min(pts, 0) - r - 0.05, np.max(pts, 0) + r + 0.05
        s = [slice(max(0, int((a[i] - lo[i]) / VOXEL)), max(0, int((b[i] - lo[i]) / VOXEL) + 1)) for i in range(3)]
        near[tuple(s)] = True
    idx = np.argwhere(near)
    for c in np.array_split(idx, max(1, len(idx) // 200000)):
        vol[tuple(c.T)] = field(PT, lo + c * VOXEL)[0]
    V, F, _, _ = marching_cubes(vol, 0.0)
    V = lo + V * VOXEL
    V = V + 0.0035 * (fbm(V, 16, 3)[:, None] - 0.5) * 2 * normal(PT, V)      # no skin is as smooth as a sum of spheres
    D = field(PT, V)[1]
    W = np.exp(-np.maximum(D - D.min(1, keepdims=True), 0) / 0.016)
    return V, F[:, ::-1], W / W.sum(1, keepdims=True)


def normal(PT, V, e=0.003):
    return unit(np.stack([field(PT, V + e * np.eye(3)[i])[0] - field(PT, V - e * np.eye(3)[i])[0] for i in range(3)], 1))


def burnt(V, N):
    """Where the fire went to the skin, 0 to 1: in patches along the back, on the shoulder and the haunch."""
    y, z, x = V[:, 1], V[:, 2], np.abs(V[:, 0])
    back = smooth(z, 0.94, 1.05) * smooth(y, -0.42, -0.20) * smooth(y, 0.72, 0.58)
    shoulder = np.exp(-(((y + 0.47) / 0.17) ** 2 + ((z - 0.80) / 0.20) ** 2)) * smooth(x, 0.05, 0.12)
    haunch = np.exp(-(((y - 0.58) / 0.19) ** 2 + ((z - 0.80) / 0.20) ** 2)) * smooth(x, 0.04, 0.10)
    flank = 0.35 * smooth(y, -0.2, 0.0) * smooth(y, 0.45, 0.25) * smooth(z, 0.70, 0.80)
    zone = np.maximum.reduce([0.95 * back, 1.0 * shoulder, 1.0 * haunch, 1.6 * flank]) * smooth(y, 0.80, 0.68)
    return np.clip((fbm(V, 4.0, 11, 4) - 0.5) * 2.3 + (fbm(V, 21, 12, 2) - 0.5) * 0.9 + zone * 1.0 - 0.10, 0, 1) * smooth(zone, 0.04, 0.25)


def ramp(cols, t):
    c = np.array(cols)
    t = np.clip(t, 0, 1) * (len(c) - 1)
    i = np.minimum(t.astype(int), len(c) - 2)
    return c[i] + (c[i + 1] - c[i]) * (t - i)[:, None]


def coat(V, N, burn, rnd=0.0):
    """The fur's colour at the root: rust, grey at muzzle and breast, black legs, charred round every burn."""
    y, z = V[:, 1], V[:, 2]
    hy, hz = (NAPE + (V - NAPE - LIFT) * (1.20 / HEAD)).T[1:]        # the face's marks follow the head's size and lift
    n1, n2 = fbm(V, 5.0, 21), fbm(V, 17.0, 22)
    c = ramp(RUST, 0.52 + 1.5 * (n1 - 0.5) + 1.1 * (n2 - 0.5) + rnd)
    grey = ramp(GREYS, 0.5 + 1.6 * (n2 - 0.5) + rnd)
    breast = smooth(y, -0.50, -0.60) * smooth(z, 1.12, 0.96) * smooth(-N[:, 1], -0.05, 0.35) * smooth(z, 0.52, 0.62)
    breast = np.maximum(breast, smooth(y, -0.66, -0.78) * smooth(N[:, 2], 0.05, -0.45) * smooth(y, -1.25, -0.95))
    line = 1.306 + (hy + 1.05) * 0.30             # from the cheek to the nose: under it she is grey
    face = smooth(hy, -0.90, -0.98) * smooth(hz - line, 0.006, -0.026)
    face = np.maximum(face, 0.75 * smooth(hy, -1.26, -1.37))
    belly = 0.55 * smooth(N[:, 2], -0.45, -0.85) * smooth(z, 0.55, 0.66)
    g = np.clip(np.maximum.reduce([breast, face, belly]) * (0.75 + 0.9 * (n2 - 0.3)), 0, 1)
    c = c + (grey - c) * g[:, None]
    limb = smooth(z + 0.16 * (n1 - 0.5), 0.60, 0.44)
    c = c + (ramp(LEGS, 0.4 + 1.8 * (n2 - 0.5) + rnd) - c) * limb[:, None]
    soot = smooth(burn + 0.5 * (n2 - 0.5), 0.14, 0.42)
    c = c + (ramp(CHAR, 0.35 + 1.5 * (n1 - 0.5) + rnd) - c) * (0.9 * soot)[:, None]
    return np.clip(c, 0, 1)


def lin(c):
    return np.asarray(c, float) ** 2.2


# ---- making things in Blender ------------------------------------------------------------------------------------------------------

def mesh(name, V, F, mat, attrs=None):
    me = bpy.data.meshes.new(name)
    me.from_pydata(np.asarray(V, float).tolist(), [], np.asarray(F).tolist())
    for k, v in (attrs or {}).items():
        v = np.asarray(v, np.float32)
        if v.ndim == 2:
            me.attributes.new(k, "FLOAT_COLOR", "POINT").data.foreach_set("color", np.concatenate([v, np.ones((len(v), 1), np.float32)], 1).ravel())
        else:
            me.attributes.new(k, "FLOAT", "POINT").data.foreach_set("value", v)
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    me.materials.append(mat)
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    return o


def hide_mat():
    """Under the fur: dark hide; where she is burnt, cracked black skin (a photograph of dried mud for its cracks), a little red left in it."""
    import gear_kit as K
    k = K.Nodes("hide")
    if GREY:
        k.set(k.b.inputs["Base Color"], (0.45, 0.45, 0.45, 1))
        return k.m
    at = lambda n, out=0: k.n("Attribute", out=out, attribute_name=n)
    burn = at("burn", 2)
    crack = k.rough("dry_mud_field_001", 1.5)
    ph = k.n("RGBToBW", {0: k.photo("dry_mud_field_001", 1.5)})
    broad = k.noise(6.0, 6, 0.7)
    bent = k.n("VectorMath", {0: k.n("TexCoord", out=3), 1: k.n("VectorMath", {0: k.n("TexNoise", {"Scale": 9.0, "Vector": k.n("TexCoord", out=3)}, out=1), 1: (0.12, 0.12, 0.12)}, operation="MULTIPLY")}, operation="ADD")
    split = k.n("TexVoronoi", {"Vector": bent, "Scale": 26.0}, feature="DISTANCE_TO_EDGE")
    dead = k.mix(k.step(ph, 0.12, 0.42), (*lin(SKIN[0]), 1), (*lin(SKIN[1]), 1))
    dead = k.mix(k.math("MULTIPLY", k.step(broad, 0.54, 0.72), 0.40), dead, (*lin((0.40, 0.20, 0.13)), 1))
    dead = k.mix(k.step(split, 0.075, 0.01), dead, k.mix(k.step(broad, 0.40, 0.55), (*lin((0.045, 0.03, 0.03)), 1), (*lin((0.30, 0.085, 0.05)), 1)))
    col = k.mix(k.step(burn, 0.22, 0.38), k.mix(0.55, at("col"), (*lin((0.10, 0.07, 0.055)), 1)), dead)
    rise = k.math("ADD", k.math("MULTIPLY", k.step(split, 0.0, 0.16), 0.8, False), k.math("MULTIPLY", crack, 0.5, False), False)
    crack = k.math("MULTIPLY", rise, k.math("ADD", k.step(burn, 0.2, 0.4), 0.15), False)
    k.set(k.b.inputs["Base Color"], col)
    k.set(k.b.inputs["Roughness"], 0.50)
    k.set(k.b.inputs["Normal"], k.bump(crack, 0.5, 0.007, k.bump(k.noise(30.0, 5, 0.6), 0.4, 0.006)))
    return k.m


def fur_mat():
    """Each strand its own colour (`col`), dark in the depth of the pile and paler to its end."""
    import gear_kit as K
    k = K.Nodes("fur")
    info = k.nt.nodes.new("ShaderNodeHairInfo")
    deep = k.n("MapRange", {0: info.outputs["Intercept"], 1: 0.0, 2: 0.9, 3: 0.60, 4: 1.30})
    own = k.n("MapRange", {0: info.outputs["Random"], 1: 0.0, 2: 1.0, 3: 0.82, 4: 1.18})
    f = k.math("MULTIPLY", deep, own, False)
    k.set(k.b.inputs["Base Color"], k.mix(1.0, k.n("Attribute", attribute_name="col"), k.n("CombineColor", {0: f, 1: f, 2: f}), "MULTIPLY"))
    k.set(k.b.inputs["Roughness"], 0.55)
    k.set(k.b.inputs["Specular IOR Level"], 0.3)
    return k.m


def plain(name, rgb, rough=0.5, glow=0.0):
    import gear_kit as K
    k = K.Nodes(name)
    k.set(k.b.inputs["Base Color"], (*lin(rgb), 1))
    k.set(k.b.inputs["Roughness"], rough)
    if glow:
        k.set(k.b.inputs["Emission Color"], (*lin(rgb), 1))
        k.set(k.b.inputs["Emission Strength"], glow)
    return k.m


def strands(name, S, col, r, mat):
    """Hair as curves: S strands x points x 3, a colour and a thickness each."""
    n, m = S.shape[:2]
    hc = bpy.data.hair_curves.new(name)
    hc.add_curves([m] * n)
    hc.position_data.foreach_set("vector", S.astype(np.float32).ravel())
    rad = hc.attributes.get("radius") or hc.attributes.new("radius", "FLOAT", "POINT")
    rad.data.foreach_set("value", (np.asarray(r)[:, None] * (1 - 0.78 * np.linspace(0, 1, m) ** 1.5)).astype(np.float32).ravel())
    hc.attributes.new("col", "FLOAT_COLOR", "CURVE").data.foreach_set("color", np.concatenate([lin(col), np.ones((n, 1))], 1).astype(np.float32).ravel())
    hc.materials.append(mat)
    o = bpy.data.objects.new(name, hc)
    bpy.context.scene.collection.objects.link(o)
    return o


def locks(R, N, way, length, lift, kids, wide, rng, points=6, close=0.72, grav=0.25, bend=0.35, wild=0.10):
    """Fur in locks: from every root R a guide that leaves the skin at `lift` and bends to lie its `way`; `kids` strands start round it and draw in to its tip."""
    n = len(R)
    t = unit(way - N * np.sum(way * N, 1, keepdims=True))
    lf = np.radians(lift)[:, None]
    d = unit(t * np.cos(lf) + N * np.sin(lf) + rng.normal(0, wild, (n, 3)))
    G = [R - N * 0.004]
    for j in range(points - 1):
        G.append(G[-1] + d * (length / (points - 1))[:, None])
        d = unit(d + t * bend * 0.5 + np.array([0, 0, -1.0]) * grav * 0.4 + rng.normal(0, wild * 0.6, (n, 3)))
    G = np.stack(G, 1)
    b = np.cross(t, N)
    a, q = rng.uniform(0, 2 * np.pi, (n, kids)), np.sqrt(rng.uniform(0, 1, (n, kids)))
    off = (t[:, None] * np.cos(a)[..., None] + b[:, None] * np.sin(a)[..., None]) * (q * wide[:, None])[..., None]
    u = np.linspace(0, 1, points)[None, None, :, None]
    S = G[:, None] + off[:, :, None] * (1 - close * u) + rng.normal(0, 1, (n, kids, 1, 3)) * (wide[:, None, None, None] * 0.35) * u
    k = rng.uniform(0.72, 1.08, (n, kids, 1, 1))                   # no lock is cut level
    S = S[:, :, :1] + (S - S[:, :, :1]) * k
    return S.reshape(n * kids, points, 3)


def pelt(V, F, W, PT, N, burn, mat):
    """Her coat: short on the body, long at ruff and haunch, none where she is burnt."""
    rng = np.random.default_rng(6)
    T = V[F]
    area = np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1) / 2
    fur = W @ np.array([p["fur"] for p in PT])
    lift = W @ np.array([p["lift"] for p in PT], float)
    way = unit(W @ np.array([unit(p["way"].astype(float)) for p in PT]))
    dens = np.clip((0.045 / np.maximum(fur, 0.012)) ** 1.6, 0.45, 7.0) * (1 - 0.86 * smooth(burn, 0.24, 0.40))
    dens = dens * smooth(V[:, 1], big((0, -1.352, 1.2))[1], big((0, -1.335, 1.2))[1])                 # not on the nose
    w = area * dens[F].mean(1)
    n = 15000
    f = rng.choice(len(F), n, p=w / w.sum())
    u = rng.uniform(0, 1, (n, 2))
    u = np.where(u.sum(1, keepdims=True) > 1, 1 - u, u)
    bc = np.stack([1 - u.sum(1), u[:, 0], u[:, 1]], 1)
    at = lambda A: np.einsum("ij,ij...->i...", bc, A[F[f]])
    R, Nr, br = at(V), unit(at(N)), at(burn)
    ln = at(fur) * rng.uniform(0.7, 1.35, n) * (1 - 0.62 * smooth(br, 0.10, 0.36))            # singed short round a burn
    ln = ln * (0.8 + 0.5 * fbm(R, 7, 33))
    kids = 8
    S = locks(R, Nr, unit(at(way)), ln, at(lift) * rng.uniform(0.6, 1.5, n), kids, np.clip(ln * 0.20, 0.006, 0.019), rng)
    tone = np.repeat(rng.normal(0, 0.17, n), kids)
    col = coat(np.repeat(R, kids, 0), np.repeat(Nr, kids, 0), np.repeat(br, kids), tone)
    r = np.repeat(np.clip(0.0011 + 0.014 * ln, 0.0013, 0.0026), kids)
    o = strands("fur", S, col, r, mat)
    return o, dict(fur_root=np.repeat(F[f], kids, 0), fur_bc=np.repeat(bc, kids, 0), fur=S)


def tail_line(spec, n=40):
    """A tail's middle line from the root, its way at every point, and two ways across it."""
    L, (a0, a1), (e0, e1), _, wave = spec
    u = np.linspace(0, 1, n)
    el = np.radians(e0 + (e1 - e0) * u + 1.9 * wave * np.sin(2 * np.pi * u))
    le = np.radians(a0 + (a1 - a0) * smooth(u, 0, 1) - 1.3 * wave * np.sin(2 * np.pi * u))
    T = np.stack([np.sin(le), np.cos(le) * np.cos(el), np.cos(le) * np.sin(el)], 1)
    P = TAIL_ROOT + np.array([0.11 * math.sin(math.radians(a1)), 0, 0]) + np.concatenate([np.zeros((1, 3)), np.cumsum((T[1:] + T[:-1]) / 2 * L / (n - 1), 0)])
    side = np.array([math.cos(math.radians((a0 + a1) / 2)), 0.0, -math.sin(math.radians((a0 + a1) / 2))])
    A = unit(side - T * (T @ side)[:, None])
    return P, T, A, np.cross(T, A)


def girth(u):
    """Full from the root, fullest past the middle, then burnt off blunt: drawn to a point they read as palm fronds."""
    return np.where(u < 0.5, 0.62 + 0.38 * smooth(u, 0.0, 0.45), 1.0 - 0.74 * smooth(u, 0.70, 1.0))


def tails(mat, hide):
    """Her seven tails: a dark core and the long hair on it, banded rust and char, the last quarter black, thin and ragged."""
    out, keep = [], {}
    for k, spec in enumerate(TAILS):
        rng = np.random.default_rng(40 + k)
        P, T, A, B = tail_line(spec)
        n, seg, L = len(P), 12, spec[0]
        R = TAIL_R * spec[3]
        u = np.linspace(0, 1, n)
        a = np.linspace(0, 2 * np.pi, seg, endpoint=False)
        rr = R * girth(u) * 0.8
        V = (P[:, None] + (A[:, None] * np.cos(a)[None, :, None] + B[:, None] * np.sin(a)[None, :, None]) * rr[:, None, None]).reshape(-1, 3)
        F = [(i * seg + j, i * seg + (j + 1) % seg, (i + 1) * seg + (j + 1) % seg, (i + 1) * seg + j) for i in range(n - 1) for j in range(seg)]
        out.append(mesh("tail%d" % k, V, F, hide, {"burn": np.zeros(len(V)), "col": lin(np.tile((0.20, 0.12, 0.08), (len(V), 1)))}))
        if GREY:
            continue
        m, kids = 1700, 9
        ur = np.concatenate([rng.uniform(0, 0.97, int(m * 0.86)), rng.uniform(0.80, 1.0, m - int(m * 0.86))])
        an = rng.uniform(0, 2 * np.pi, m)
        at = lambda X: np.stack([np.interp(ur, u, X[:, i]) for i in range(3)], 1)
        Pr, Tr, Ar, Br = at(P), unit(at(T)), unit(at(A)), unit(at(B))
        Nr = Ar * np.cos(an)[:, None] + Br * np.sin(an)[:, None]
        root = Pr + Nr * (R * girth(ur) * 0.78)[:, None]
        end = smooth(ur, 0.78, 0.92)
        ln = (0.13 + 0.115 * smooth(ur, 0.05, 0.45)) * spec[3] * rng.uniform(0.75, 1.3, m) * np.where(end > 0.3, rng.uniform(0.35, 1.45, m), 1.0) * (1 - 0.30 * end)
        lift = (22 + 6 * rng.normal(0, 1, m)) * (1 + 0.25 * end)
        S = locks(root, Nr, Tr, ln, lift, kids, 0.027 * (1 - 0.3 * end), rng, close=0.45, grav=0.06, bend=0.34, wild=0.07)
        # bands: rust from the root, a char band, rust again, then black; their edges torn by the locks
        v = ur + rng.normal(0, 0.055, m) + 0.09 * np.sin(an + 2.3 * k) + 0.14 * (fbm(root, 6, 70 + k) - 0.5)
        sh = 0.05 * math.sin(k * 2.1)
        band = smooth(v, 0.20 + sh, 0.33 + sh) * smooth(v, 0.52 + sh, 0.39 + sh) * 0.66
        black = np.maximum(band, 0.94 * smooth(v, 0.66 + sh * 0.5, 0.90 + sh * 0.5))
        black = np.maximum(black, 0.7 * (fbm(root, 9, 50 + k) > 0.68))
        tone = rng.normal(0, 0.20, m)
        c = ramp(RUST, 0.50 + tone + 1.0 * (fbm(root, 7, 60 + k) - 0.5))
        c = c + (ramp(CHAR, 0.30 + tone) - c) * black[:, None]
        o = strands("tailfur%d" % k, S, np.repeat(c, kids, 0), np.full(m * kids, 0.0024), mat)
        out.append(o)
        keep["tail%d" % k] = S
    return out, keep


def ear(s, height, torn, mat, seed=2):
    """An ear: a leaf of skin curled round its hollow, turned a little out; `torn` burns it down to a stump with a ragged edge."""
    rng = np.random.default_rng(seed)
    n, m = 15, 13
    at = big((s * 0.080, -0.975, 1.372))
    up = unit(np.array([s * 0.36, 0.02, 1.0]))
    fr = unit(np.array([s * 0.42, -1.0, 0.0]))
    fr = unit(fr - up * (fr @ up))
    ac = np.cross(up, fr)
    top = np.ones(m)
    if torn:
        top = 0.34 + 0.30 * np.abs(np.interp(np.arange(m), np.arange(0, m, 2), rng.uniform(0, 1, len(range(0, m, 2)))))
    V = []
    for i in range(n):
        for j in range(m):
            v, t = i / (n - 1) * top[j], (j / (m - 1) - 0.5) * 2
            w = 0.108 * (1 - v ** 1.5) ** 0.8 * (1 + 0.35 * math.sin(math.pi * min(1, v * 1.3)))
            curl = t * math.radians(74)
            V.append(at + up * (v * height - 0.018) + ac * (w * math.sin(curl)) + fr * (w * (0.50 - math.cos(curl)) * 0.9))
    F = [(i * m + j, i * m + j + 1, (i + 1) * m + j + 1, (i + 1) * m + j) for i in range(n - 1) for j in range(m - 1)]
    V = np.array(V)
    o = mesh("ear_%s" % ("l" if s > 0 else "r"), V, F, mat, {"burn": np.full(len(V), 0.8 if torn else 0.0), "col": lin(np.tile(CHAR[1], (len(V), 1)))})
    o.modifiers.new("thick", "SOLIDIFY").thickness = 0.007
    if torn or GREY:
        return [o], {}
    # fur on its back and rims, pale hair in the hollow
    i, j = rng.uniform(0.02, 0.93, 260), rng.uniform(0, m - 1.001, 260)
    ii, jj = (i * (n - 1)).astype(int), j.astype(int)
    R = V[ii * m + jj]
    c = at + up * ((R - at) @ up)[:, None]
    Nr = unit(R - c)
    c = ramp(RUST, rng.uniform(0.2, 0.8, 260))
    c = c + (ramp(CHAR, rng.uniform(0, 1, 260)) - c) * smooth(i, 0.45, 0.75)[:, None]
    S = locks(R, Nr, np.tile(up + np.array([0, 0.25, 0]), (260, 1)), rng.uniform(0.018, 0.034, 260), np.full(260, 14.0), 7, np.full(260, 0.007), rng, grav=0.0)
    return [o, strands("earfur", S, np.repeat(c, 7, 0), np.full(260 * 7, 0.0015), fur_mat())], {"ear": S}


def face(PT):
    """Her nose and her eyes: amber, dark-rimmed, each set where the skin is."""
    out = []
    ball = lambda name, c, r, mat: _ball(name, c, r, mat)
    out.append(ball("nose", big((0, -1.362, 1.216)), (0.028, 0.024, 0.021), plain("nose", (0.07, 0.06, 0.06), 0.35)))
    for s in (1, -1):
        d = unit(np.array([s * 0.66, -0.62, 0.30]))
        p = big((s * 0.014, -1.085, 1.310))
        for _ in range(60):             # out along d to the skin
            p = p + d * max(0.0005, -field(PT, p[None])[0][0] * 0.8)
            if field(PT, p[None])[0][0] > -0.0006:
                break
        long = unit(np.array([s * 0.50, 0.86, 0.34]))               # the slit runs up and out, toward the ear
        long = unit(long - d * (long @ d))
        for name, r, at, mat in (("rim", (0.027, 0.0150, 0.0130), -0.0060, plain("rim", (0.05, 0.04, 0.038), 0.5)),
                                 ("eye", (0.0185, 0.0098, 0.0120), -0.0012, plain("eye", (0.95, 0.58, 0.15), 0.2, 0.5)),
                                 ("pupil", (0.0048, 0.0085, 0.0060), 0.0062, plain("pupil", (0.02, 0.02, 0.02), 0.2))):
            o = ball(name, (0, 0, 0), r, mat)
            M = np.stack([long, np.cross(d, long), d], 1)
            X = np.array([v.co for v in o.data.vertices]) @ M.T + p + d * at
            o.data.vertices.foreach_set("co", X.ravel())
            out.append(o)
    return out


def _ball(name, c, r, mat):
    import bmesh
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=10, radius=1.0)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    V = np.array([v.co for v in me.vertices]) * np.array(r) + np.array(c)
    me.vertices.foreach_set("co", V.ravel())
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    me.materials.append(mat)
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    return o


def build():
    import time
    import render_chars as RC
    t0 = time.time()
    os.makedirs(OUT, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    PT = parts()
    V, F, W = skin(PT)
    N = normal(PT, V)
    burn = burnt(V, N)
    V = V + N * (smooth(burn, 0.2, 0.4) * ((fbm(V, 24, 5, 2) - 0.5) * 0.014 - 0.006))[:, None]      # burnt hide is drawn up in ridges and scabs
    hide, hair = hide_mat(), fur_mat()
    mesh("body", V, F, hide, {"burn": burn, "col": lin(coat(V, N, burn))})
    keep = dict(V=V, F=F, W=W, bones=np.array([p["bone"] for p in PT]))
    if not GREY:
        keep.update(pelt(V, F, W, PT, N, burn, hair)[1])
    keep.update(tails(hair, hide)[1])
    for s, h, torn in ((1, 0.25, True), (-1, 0.285, False)):       # the left is the burnt one
        keep.update(ear(s, h, torn, hide)[1])
    face(PT)
    root = bpy.data.objects.new("root", None)
    bpy.context.scene.collection.objects.link(root)
    for o in bpy.data.objects:
        if o is not root:
            o.parent = root
            o.location.y = -MIDDLE
    RC.setup_render(FRAME, FEET)
    bpy.ops.wm.save_as_mainfile(filepath=BLEND)
    np.savez(os.path.join(OUT, "ember.npz"), **keep)
    print("built: %d points, burnt %.0f%% of her skin, %.0f s" % (len(V), 100 * (burn > 0.31).mean(), time.time() - t0), flush=True)


def turn(d):
    bpy.data.objects["root"].rotation_euler = (0, 0, math.radians(180 - d))


def look(out, dirs):
    """Large, for judging the model: each side from eye height, and from the game's camera (several sides: one process each, `montage` after)."""
    from PIL import Image
    import render_chars as RC
    bpy.ops.wm.open_mainfile(filepath=BLEND)
    sc, W, H = bpy.context.scene, 760, 560
    sc.render.resolution_x, sc.render.resolution_y = W, H
    sc.cycles.samples = int(os.environ.get("SAMPLES", "10"))
    sc.cycles.use_denoising = GREY
    sc.render.use_persistent_data = True
    cam, ims = sc.camera, []
    close = [float(x) for x in os.environ.get("CLOSE", "0,0,4.0").split(",")]      # where to look and how wide, metres on the picture
    for pitch in (math.radians(8), RC.ELEV):
        cam.data.ortho_scale, cam.data.shift_x, cam.data.shift_y = close[2], close[0] / close[2], close[1] / close[2]
        cam.rotation_euler = (math.pi / 2 - pitch, 0, 0)
        up = Vector((0, math.sin(pitch), math.cos(pitch)))
        cam.location = Vector((0, -math.cos(pitch), math.sin(pitch))) * 20 + up * (1.12 * math.cos(pitch))
        for d in dirs:
            turn(d)
            sc.render.filepath = os.path.join(OUT, "look_%d.png" % os.getpid())
            bpy.ops.render.render(write_still=True)
            im = Image.open(sc.render.filepath).convert("RGBA")
            ims.append(Image.alpha_composite(Image.new("RGBA", im.size, (112, 112, 112, 255)), im))
    os.remove(sc.render.filepath)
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
    sc.cycles.samples, sc.cycles.use_denoising = 24, False      # the denoiser smooths hair back into a tube (T113b)
    for d in dirs:
        turn(d)
        sc.render.filepath = os.path.join(out, "raw_%03d.png" % d)
        bpy.ops.render.render(write_still=True)
        im = RC.shrink(Image.open(sc.render.filepath), 2)
        os.remove(sc.render.filepath)
        im.save(os.path.join(out, "ember_%03d.png" % d))
        print(d, im.getbbox(), flush=True)


def panel(src, out, pics):
    """The target panel (plan/art.md, "Art cards"): the model large, both sizes in the game, enraged, and her cubs in two tints."""
    from PIL import Image, ImageDraw, ImageFont
    font = ImageFont.load_default(24)
    W, y, sheet = 1840, 0, Image.new("RGB", (1840, 4200), (24, 24, 26))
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
    shot = lambda n, b: Image.open(os.path.join(src, "t210_%s.png" % n)).convert("RGB").crop(b)
    look = Image.open(os.path.join(src, "look.png")).convert("RGB")         # 90, 135, 180, 0: eye height over the game's camera
    if pics:
        row("Your picture", [Image.open(p).convert("RGB") for p in pics], 560)
    row("The model, large, from eye height: seven tails from one root, cracked burns on back, shoulder and haunch, one ear a stump", [look.crop((760 * i + a, 80, 760 * i + b, 545)) for i, a, b in ((0, 50, 640), (1, 20, 575), (2, 150, 605), (3, 155, 610))], 405)
    row("In her den at the game's size: SMALLER (left, 230 px nose to tail) and LARGER (right, 270 px); in front, today's boss and her cubs", [shot("sizes", (440, 170, 1480, 960))], 790)
    row("From four sides: smaller (left picture) and larger (right picture)", [shot("small", (400, 170, 1560, 870)), shot("large", (400, 170, 1560, 870))], 550)
    row("Left: enraged, in today's red.  Middle: the cubs and the Ashen Fox as they are.  Right: the same two kinds in a duller red",
        [shot("rage", (520, 200, 1320, 800)), shot("cubs", (680, 290, 1320, 770)), shot("cubs2", (680, 290, 1320, 770))], 440)
    row("On grass, where the same kinds live: as they are (left), duller (right)", [shot("grass", (640, 300, 1280, 660)), shot("grass2", (640, 300, 1280, 660))], 360)
    sheet.crop((0, 0, W, y)).save(out, quality=90)


if __name__ == "__main__":
    what = sys.argv[1]
    sides = lambda i: [int(x) for x in (sys.argv[i] if len(sys.argv) > i else "180,135,90,0").split(",")]
    if what == "build":
        build()
    elif what == "look":
        look(sys.argv[2], sides(3))
    elif what == "stand":
        stand(sys.argv[2], float(sys.argv[3]), sides(4))
    elif what == "panel":
        panel(sys.argv[2], sys.argv[3], sys.argv[4:])
