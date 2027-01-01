#!/usr/bin/env python3
"""T210: Old Ember, the burnt vixen, the Warrens' boss: her model, her bones and her clips, all in code, from the owner's picture
(plan/pictures.md; plan/later.md, "The two bosses' own looks"). The CC0 fox's mesh (107 points) was a squirrel at this size, so nothing of it is used.

    python3 tools/ember.py build                       # her shape and her hair, once: tools/.cache/ember/ember.npz (~30 s)
    python3 tools/ember.py look <out.png> [90,135] [clip:frame]     # large, the game's camera and one from eye height (GREY=1: no hair, flat grey)
    python3 tools/ember.py stand <dir> <zoom> [dirs]   # sprites at the game's size, 2x and shrunk as every set
    python3 tools/ember.py clips <dir> <zoom> Idle,Run [dirs]       # her clips as raw strips for pack_sprites.py (FRAMES=0,8 for some; SAMPLES)

Metres; x her left, -y the way she faces, z up, feet on 0, her tile under the middle of her body. 1.3 m at the shoulder, drawn bigger by `zoom`.
Her body is one skin round capsules, each on a bone (`FLESH`); a pose (`STAND`, `CLIPS`) turns the spine and puts the paws, and the legs follow.
"""
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
OUT = os.path.join(HERE, ".cache", "ember")
NPZ = os.path.join(OUT, "ember.npz")
FRAME, FEET = 512, 320
V = lambda *a: np.array(a, float)

# ---- her bones -------------------------------------------------------------------------------------------------------------------
# name: (parent, where it turns); the legs' are her left's (x > 0), mirrored for the right
SPINE = {"pelvis": (None, V(0, 0.58, 1.05)), "loin": ("pelvis", V(0, 0.34, 1.08)), "chest": ("loin", V(0, 0.02, 1.07)),
         "neck": ("chest", V(0, -0.45, 1.10)), "skull": ("neck", V(0, -0.79, 1.365)), "jaw": ("skull", V(0, -0.90, 1.315)),
         "ear_l": ("skull", V(0.07, -0.835, 1.465)), "ear_r": ("skull", V(-0.07, -0.835, 1.465))}
FORE = {"blade": V(0.12, -0.33, 1.15), "arm": V(0.175, -0.57, 0.86), "fore": V(0.165, -0.365, 0.665), "past": V(0.145, -0.425, 0.285), "paw": V(0.145, -0.465, 0.075)}
HIND = {"thigh": V(0.12, 0.56, 0.99), "shin": V(0.185, 0.375, 0.68), "meta": V(0.155, 0.775, 0.42), "foot": V(0.155, 0.69, 0.075)}
side = lambda p, s: p * V(s, 1, 1)
BONES = dict(SPINE)
for _t, _s in (("l", 1), ("r", -1)):
    for _g, _root in ((FORE, "chest"), (HIND, "pelvis")):
        _p = _root
        for _n, _at in _g.items():
            BONES["%s_%s" % (_n, _t)] = (_p, side(_at, _s))
            _p = "%s_%s" % (_n, _t)
NAMES = list(BONES)
REST = {n: BONES[n][1] for n in NAMES}
ROOT = V(0, 0.76, 1.09)       # where all seven tails spring from

# ---- her flesh: (bone, from, to, radius from, radius to, how wide it is against how deep); `both` for the legs', made twice ------
TORSO = [
    ("chest", V(0, -0.47, 0.98), V(0, -0.05, 0.98), 0.255, 0.235, 0.78), ("chest", V(0, -0.50, 0.86), V(0, -0.12, 0.81), 0.185, 0.145, 0.76),
    ("chest", V(0, -0.37, 1.185), V(0, -0.02, 1.10), 0.125, 0.120, 0.90), ("loin", V(0, -0.02, 0.99), V(0, 0.38, 1.03), 0.215, 0.165, 0.76),
    ("pelvis", V(0, 0.36, 1.05), V(0, 0.66, 1.03), 0.165, 0.150, 0.90), ("neck", V(0, -0.43, 1.06), V(0, -0.76, 1.325), 0.215, 0.145, 0.82)]
HEAD = [
    ("skull", V(0, -0.83, 1.390), V(0, -0.955, 1.385), 0.116, 0.100, 1.06), ("skull", V(0, -0.96, 1.355), V(0, -1.245, 1.296), 0.082, 0.034, 0.84),
    ("skull", V(0, -1.245, 1.306), V(0, -1.262, 1.304), 0.028, 0.024, 1.05)]
CHEEKS = [("skull", V(0.064, -0.86, 1.340), V(0.046, -0.97, 1.335), 0.080, 0.052, 1.0), ("skull", V(0.046, -0.955, 1.440), V(0.034, -1.030, 1.398), 0.034, 0.022, 1.0)]
JAW = [("jaw", V(0, -0.91, 1.278), V(0, -1.205, 1.262), 0.054, 0.024, 0.82)]
LEG_F = [
    ("blade", V(0.115, -0.33, 1.10), V(0.160, -0.53, 0.90), 0.155, 0.140, 0.62), ("arm", V(0.160, -0.55, 0.87), V(0.160, -0.38, 0.69), 0.112, 0.082, 0.85),
    ("fore", V(0.162, -0.375, 0.68), V(0.147, -0.42, 0.30), 0.077, 0.043, 0.85), ("past", V(0.145, -0.425, 0.285), V(0.145, -0.46, 0.085), 0.045, 0.042, 1.0),
    ("paw", V(0.145, -0.47, 0.064), V(0.145, -0.525, 0.050), 0.056, 0.048, 1.15)]
LEG_H = [
    ("thigh", V(0.105, 0.54, 0.97), V(0.165, 0.42, 0.72), 0.170, 0.105, 0.66), ("thigh", V(0.110, 0.66, 0.93), V(0.165, 0.56, 0.66), 0.115, 0.065, 0.66),
    ("shin", V(0.175, 0.40, 0.70), V(0.158, 0.745, 0.445), 0.092, 0.040, 0.80), ("meta", V(0.155, 0.772, 0.425), V(0.155, 0.695, 0.085), 0.044, 0.040, 1.0),
    ("foot", V(0.155, 0.685, 0.064), V(0.155, 0.63, 0.049), 0.054, 0.046, 1.15)]
TOES = [(-0.040, -0.006), (-0.014, -0.030), (0.014, -0.030), (0.040, -0.006)]


def both(rows):
    return [("%s_%s" % (b, t), side(p, s), side(q, s), r0, r1, w) if b not in BONES else (b, side(p, s), side(q, s), r0, r1, w)
            for b, p, q, r0, r1, w in rows for t, s in (("l", 1), ("r", -1))]


def toes(bone, at):
    return [("%s_%s" % (bone, t), side(at + V(x, 0.05, 0), s), side(at + V(x * 1.15, y - 0.045, -0.012), s), 0.021, 0.018, 1.0) for x, y in TOES for t, s in (("l", 1), ("r", -1))]


FLESH = [(TORSO, 0.030), (HEAD + both(CHEEKS), 0.016), (both(LEG_F), 0.018), (both(LEG_H), 0.018),
         (toes("paw", V(0.145, -0.525, 0.036)) + toes("foot", V(0.155, 0.630, 0.036)), 0.006)]
SOFT = {"pelvis": 0.055, "loin": 0.065, "chest": 0.055, "neck": 0.050, "skull": 0.022}        # how far a bone's hold reaches past its own flesh


def capsule(P, row):
    _, a, b, ra, rb, w = row
    k = V(1 / w, 1, 1)
    c = V(a[0], 0, 0)
    q, a1, b1 = (P - c) * k, (a - c) * k, (b - c) * k
    ab = b1 - a1
    h = np.clip((q - a1) @ ab / (ab @ ab), 0, 1)
    return np.linalg.norm(q - a1 - h[:, None] * ab, axis=1) - (ra + h * (rb - ra))


def smin(ds, k):
    m = np.min(ds, 0)
    return m - k * np.log(np.sum(np.exp(-(ds - m) / k), 0))


_LAT = {}


def noise(P, scale, seed=0, octaves=3):
    """Smooth 3-D noise, 0 to 1."""
    out, amp, tot = 0.0, 1.0, 0.0
    for o in range(octaves):
        L = _LAT.setdefault(seed + 31 * o, np.random.default_rng(seed + 31 * o).random((32, 32, 32)))
        q = P * scale * 2 ** o + 100.0
        i = np.floor(q).astype(int)
        f = q - i
        f = f * f * (3 - 2 * f)
        v = 0.0
        for c in range(8):
            d = np.array([c & 1, c >> 1 & 1, c >> 2])
            w = np.prod(np.where(d, f, 1 - f), 1)
            j = (i + d) % 32
            v = v + w * L[j[:, 0], j[:, 1], j[:, 2]]
        out, tot, amp = out + amp * v, tot + amp, amp * 0.5
    return np.clip((out / tot - 0.5) * 1.9 + 0.5, 0, 1)


def S(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def mix(a, b, t):
    t = np.asarray(t)
    return a + (b - a) * (t[..., None] if np.ndim(a) > t.ndim or np.ndim(b) > t.ndim else t)


def unit(v):
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)


# ---- her coat --------------------------------------------------------------------------------------------------------------------
# sRGB; lighter than the picture's, for hair shades itself and her den's light brings them down
RUST = (V(0.44, 0.25, 0.14), V(0.71, 0.42, 0.22), V(0.84, 0.60, 0.39))
GREY = V(0.66, 0.61, 0.55)
BLACK = V(0.215, 0.185, 0.175)
CHAR = (V(0.13, 0.105, 0.095), V(0.34, 0.27, 0.235))


def regions(P, W):
    """What a place on her is, 0 to 1 each, from where it is at rest and whose flesh it is."""
    w = {n: W[:, i] for i, n in enumerate(NAMES)}
    y, z, x = P[:, 1], P[:, 2], np.abs(P[:, 0])
    g = {"head": w["skull"] + w["jaw"], "neck": w["neck"], "ears": w["ear_l"] + w["ear_r"]}
    low = lambda *n: sum(w["%s_%s" % (a, t)] for a in n for t in "lr")
    g["leg"] = np.clip(low("fore", "past", "paw", "meta", "foot") + low("shin") * S(z, 0.72, 0.60) + low("arm") * S(z, 0.78, 0.66), 0, 1)
    g["foot"] = low("paw", "foot")
    g["muzzle"] = g["head"] * S(y, -0.97, -1.05)
    g["ruff"] = np.clip(w["neck"] * S(y, -0.84, -0.74) + w["chest"] * S(y, -0.34, -0.50), 0, 1)
    g["front"] = g["ruff"] * S(z - 1.13 + 0.80 * (y + 0.62), 0.02, -0.14)        # the throat and the breast
    g["haunch"] = low("thigh") + w["pelvis"] * S(y, 0.42, 0.6)
    g["belly"] = (w["chest"] + w["loin"]) * S(z, 0.90, 0.78) * (1 - g["front"])
    g["back"] = (w["chest"] + w["loin"] + w["pelvis"]) * S(z, 1.06, 1.18)
    return g


def burn(P, g):
    """Where the fur is gone and the skin is char: along the back, on the shoulder and the haunch, in patches with ragged edges."""
    y, z, x = P[:, 1], P[:, 2], np.abs(P[:, 0])
    spot = lambda cy, cz, ry, rz: np.exp(-(((y - cy) / ry) ** 2 + ((z - cz) / rz) ** 2))
    at = np.maximum.reduce([0.95 * np.exp(-((z - 1.20) / 0.085) ** 2) * S(y, -0.44, -0.26) * S(y, 0.74, 0.56), 0.98 * spot(-0.44, 0.95, 0.15, 0.17),
                            1.0 * spot(0.50, 0.90, 0.17, 0.19), 0.72 * spot(0.05, 1.05, 0.14, 0.10), 0.62 * spot(-0.60, 0.72, 0.16, 0.10)])
    n = noise(P, 7.0, 3, 4)
    return S(at * 0.80 + (n - 0.5) * 0.95, 0.36, 0.52) * (1 - np.clip(g["head"] + g["front"] + g["ears"], 0, 1))


def coat(P, g, rnd=0.0):
    """Her fur's colour at the root."""
    n, m = noise(P, 5.0, 11, 3), noise(P, 2.6, 17, 2)
    c = mix(RUST[0][None], RUST[1][None], S(n, 0.15, 0.62))
    c = mix(c, RUST[2][None], 0.75 * S(n, 0.60, 0.95))
    c = mix(c, BLACK[None], 0.72 * S(m, 0.60, 0.80) * (1 - g["head"]))                    # singed through in patches
    c = mix(c, GREY[None] * 0.94, 0.55 * g["belly"])
    c = mix(c, GREY[None], np.clip(g["front"] * (0.72 + 0.5 * (n - 0.3)), 0, 1))
    z, x = P[:, 2], np.abs(P[:, 0])
    c = mix(c, GREY[None], np.clip(g["head"] * S(z - 0.21 * (P[:, 1] + 0.96), 1.362, 1.322) + 0.7 * g["muzzle"], 0, 1) * 0.9)
    c = mix(c, BLACK[None], np.clip(g["leg"] * (0.78 + 0.6 * (0.5 - n) + 0.5 * S(z, 0.5, 0.3)), 0, 1))
    return np.clip(c, 0, 1)


# ---- building her ---------------------------------------------------------------------------------------------------------------
def ear(s, stump):
    """One ear as a cupped leaf, its rim ragged; the other burnt to a stump."""
    rows, cols, h, w = 15, 13, 0.225, 0.080
    u, t = np.meshgrid(np.linspace(-1, 1, cols), np.linspace(0, 1, rows))
    at = V(s * 0.072, -0.845, 1.440)
    up, out, fw = unit(V(s * 0.26, 0.08, 1)), unit(V(s * 1, 0.55, -0.2)), unit(V(s * 0.62, -1, 0.10))
    top = np.ones(cols)
    if stump:
        top = 0.34 + 0.20 * np.random.default_rng(5).random(cols) + 0.10 * np.abs(np.linspace(-1, 1, cols))
    tt = t * top[None]
    wide = w * (1 - tt ** 1.9) * (1 + 0.22 * np.sin(math.pi * tt))
    P = at + up * (tt * h)[..., None] + out * (u * wide)[..., None] - fw * (0.042 * (1 - u ** 2) * (1 - 0.75 * tt))[..., None]
    F = [(i * cols + j, i * cols + j + 1, (i + 1) * cols + j + 1, (i + 1) * cols + j) for i in range(rows - 1) for j in range(cols - 1)]
    return P.reshape(-1, 3), F, -fw, tt.reshape(-1)


def locks(rng, P, N, lay, L, kids, width, close, steps, lift, curl, droop):
    """Hair in locks: each a guide that leaves the skin, bends to the way the coat lies (`lay`) and hangs a little, with finer hairs round it that
    close on its tip. Returns the points (hairs, steps, 3), whose root each is, and its lock's and its own chance (0 to 1)."""
    n = len(P)
    T = unit(lay - N * np.sum(lay * N, 1)[:, None])
    B = np.cross(N, T)
    s = np.linspace(0, 1, steps)[None, :, None]
    L = (L * rng.uniform(0.70, 1.25, n))[:, None, None]
    up = (lift * rng.uniform(0.6, 1.5, n))[:, None, None]
    way = rng.normal(0, curl, (n, 1, 1)) * B[:, None] + rng.normal(0, curl * 0.5, (n, 1, 1)) * N[:, None]
    G = P[:, None] + L * (T[:, None] * s + N[:, None] * (up * s * (1.35 - s)) + way * s ** 1.6 + V(0, 0, -1)[None, None] * droop * s ** 2)
    own = np.repeat(np.arange(n), kids)
    wide = width[own]
    a, r = rng.uniform(0, 2 * math.pi, len(own)), wide * np.sqrt(rng.random(len(own)))
    off = (T[own] * np.cos(a)[:, None] + B[own] * np.sin(a)[:, None]) * r[:, None]
    end = rng.uniform(0.62, 1.0, len(own))[:, None, None]
    stray = np.where(rng.random(len(own)) < 0.07, 3.0, 1.0)[:, None, None] * rng.normal(0, 0.35, (len(own), 1, 3)) * wide[:, None, None]
    root = P[own][:, None]
    H = root + (G[own] - root) * end + off[:, None] * (1 - close * s) + stray * s
    return H, own, rng.random(n)[own], rng.random(len(own))


TAIL_N = 7
TAIL_L = V(1.55, 1.72, 1.66, 1.80, 1.70, 1.66, 1.60)
TAIL_R = V(0.88, 1.0, 0.94, 1.08, 1.0, 0.92, 0.90)


def thick(u):
    """A tail's flesh along its length (share of its greatest): narrow at the root, fullest past the middle, drawn out to a ragged end."""
    return (0.30 + 0.70 * S(u, 0.0, 0.55)) * (1 - 0.80 * S(u, 0.66, 1.0))


def bands(u, k, n):
    """Rust and char by turns, the last quarter black; `n` breaks each band's edge. Returns how charred (0 to 1) and how light the rust."""
    e = u + (n - 0.5) * 0.26 + 0.06 * math.sin(k * 2.4)
    dark = np.maximum.reduce([0.72 * S(e, 0.24, 0.34) * S(e, 0.50, 0.40), 1.0 * S(e, 0.64, 0.80), 0.45 * S(e, 0.12, 0.0)])
    return dark, S(e, 0.44, 0.60) * 0.55 + 0.35 * n


def build():
    from skimage.measure import marching_cubes
    os.makedirs(OUT, exist_ok=True)
    rng = np.random.default_rng(210)
    h, lo, hi = 0.0115, V(-0.34, -1.40, -0.02), V(0.34, 0.92, 1.56)
    ax = [np.arange(a, b, h) for a, b in zip(lo, hi)]
    G = np.stack(np.meshgrid(*ax, indexing="ij"), -1).reshape(-1, 3)
    rows = [r for g, _ in FLESH for r in g]
    groups = [smin(np.stack([capsule(G, r) for r in g]), k) for g, k in FLESH]
    D = smin(np.stack(groups), 0.013).reshape([len(a) for a in ax])
    P, F, _, _ = marching_cubes(D, 0.0, spacing=(h,) * 3)
    P = P + lo
    J, FJ, _, _ = marching_cubes(smin(np.stack([capsule(G, r) for r in JAW]), 0.01).reshape(D.shape), 0.0, spacing=(h,) * 3)
    J = J + lo
    # whose flesh each point is
    def hold(Q):
        d = np.full((len(Q), len(NAMES)), 9.0)
        for r in rows:
            i = NAMES.index(r[0])
            d[:, i] = np.minimum(d[:, i], capsule(Q, r))
        k = np.array([SOFT.get(n, 0.020) for n in NAMES])
        W = np.exp(-np.maximum(d - d.min(1, keepdims=True), 0) / k)
        W[W < 0.01] = 0
        return W / W.sum(1, keepdims=True)
    W = hold(P)
    only = lambda n, name: np.eye(len(NAMES))[NAMES.index(name)][None].repeat(n, 0)
    parts = {"skin": (P, F, W), "jaw": (J, FJ, only(len(J), "jaw"))}
    ears = {}
    for s, name, stump in ((1, "ear_l", True), (-1, "ear_r", False)):
        E, FE, back, t = ear(s, stump)
        parts[name] = (E, np.array(FE), only(len(E), name))
        ears[name] = (E, FE, back, t)
    out = {}
    roots, norms, hold_, lens, lays, lifts, singes, cols = [], [], [], [], [], [], [], []
    for name, (Q, f, w) in parts.items():
        f = np.asarray(f)
        tri = f if f.shape[1] == 3 else np.concatenate([f[:, :3], f[:, [0, 2, 3]]])
        c = np.cross(Q[tri[:, 1]] - Q[tri[:, 0]], Q[tri[:, 2]] - Q[tri[:, 0]])
        area = np.linalg.norm(c, axis=1) / 2
        g = regions(Q, w)
        b = burn(Q, g) if name == "skin" else np.zeros(len(Q))
        under = coat(Q, g) * 0.55
        n = noise(Q, 26.0, 23, 3)
        skin = mix(CHAR[0][None], CHAR[1][None], S(n, 0.25, 0.8))
        if name == "ear_l":
            b = S(ears[name][3], 0.05, 0.22)
        if name == "ear_r":
            under = mix(under, BLACK[None] * 0.8, S(ears[name][3], 0.25, 0.6))
        nose = (S(Q[:, 1], -1.240, -1.254) if name == "skin" else 0 * b)
        col = mix(mix(under, skin, b), V(0.07, 0.06, 0.06)[None], nose)
        out.update({name + "_P": Q, name + "_F": f, name + "_W": w, name + "_col": col, name + "_burn": np.maximum(b, 0.0)})
        if name == "ear_l":
            continue
        # where hair grows: by area, none on the burns, short where the coat is short
        want = {"skin": 9200, "jaw": 260, "ear_r": 330}[name]
        pick = rng.choice(len(tri), int(want * 1.9), p=area / area.sum())
        bc = rng.dirichlet((1, 1, 1), len(pick))
        R = np.einsum("ij,ijk->ik", bc, Q[tri[pick]])
        N = unit(c[pick])
        if name == "skin" or name == "jaw":     # outward: away from the flesh's middle
            probe = np.min(np.stack([capsule(R + N * 0.006, r) for r in (rows if name == "skin" else JAW)]), 0) - np.min(np.stack([capsule(R, r) for r in (rows if name == "skin" else JAW)]), 0)
            N = N * np.where(probe < 0, -1, 1)[:, None]
        else:
            N = np.where((N @ ears[name][2] < 0)[:, None], -N, N)
        rw = np.einsum("ij,ijk->ik", bc, w[tri[pick]])
        g = regions(R, rw)
        if name == "ear_r":
            g["ears"][:] = 1
        b = burn(R, g) if name == "skin" else np.zeros(len(R))
        y, z = R[:, 1], R[:, 2]
        back, down = V(0, 1, 0), V(0, 0, -1)
        lay = back + down * 0.38 + 0 * R
        lay = mix(lay, (back * 0.45 + down)[None], g["front"])
        lay = mix(lay, (down + back * 0.30)[None], np.clip(g["leg"] + 0.45 * g["haunch"], 0, 1))
        lay = mix(lay, (back * 1.0 + down * 0.15)[None] + np.sign(R[:, :1]) * V(0.5, 0, 0)[None], g["head"])
        lay = mix(lay, V(0, 0.1, 1)[None], g["ears"])
        L = 0.082 + 0 * y
        L = mix(L, 0.200, g["ruff"])
        L = mix(L, 0.195, g["front"])
        L = mix(L, 0.118, np.clip(g["haunch"], 0, 1))
        L = mix(L, 0.100, g["belly"])
        L = mix(L, 0.038, g["leg"])
        L = mix(L, 0.016, g["foot"])
        L = mix(L, 0.020 + 0.075 * S(y, -0.98, -0.84) * S(z, 1.47, 1.36), g["head"])
        L = mix(L, 0.022, g["ears"])
        L = L * (1 - 0.55 * S(b, 0.05, 0.6))                      # singed short at a burn's edge
        stub = (b > 0.45) & (rng.random(len(R)) < 0.16)
        L = np.where(stub, 0.030, L)
        keep = ((rng.random(len(R)) > S(b, 0.35, 0.72)) | stub) & (nose_free(R) if name != "ear_r" else True)
        keep &= rng.random(len(R)) < np.clip(0.50 + 0.6 * (g["ruff"] + g["haunch"] + g["head"] * 0.9 + g["leg"] * 0.5), 0, 1)
        lift = mix(0.34 + 0 * L, 0.55 + 0 * L, g["ruff"])
        lift = mix(lift, 0.20 + 0 * L, np.clip(g["leg"] + g["head"], 0, 1))
        cc = coat(R, g)
        if name == "ear_r":
            cc = mix(cc, BLACK[None], S(z, 1.50, 1.58))
        cc = mix(cc, BLACK[None] * 0.9, S(b, 0.10, 0.5))
        for a, v in ((roots, R), (norms, N), (hold_, rw), (lens, L), (lays, lay), (lifts, lift), (singes, S(b, 0.02, 0.35) * 0.8 + 0.25 * g["leg"]), (cols, cc)):
            a.append(v[keep])
    R, N, w, L, lay, lift, singe, cc = (np.concatenate(a) for a in (roots, norms, hold_, lens, lays, lifts, singes, cols))
    wide = np.clip(L * 0.17, 0.006, 0.022)
    H, own, tl, ts = locks(rng, R, N, lay, L, 11, wide, 0.72, 6, lift, 0.15, 0.10)
    out.update(hair_P=H.astype(np.float32), hair_own=own, hair_W=w.astype(np.float32), hair_root=R, hair_col=tones(cc[own], tl, ts), hair_singe=singe[own],
               hair_r=np.clip(0.0016 + L[own] * 0.018, 0.0018, 0.0042) * rng.uniform(0.8, 1.2, len(own)))
    print("body: %d points, %d hairs" % (len(P), len(H)), flush=True)
    tails(rng, out)
    np.savez(NPZ, **out)


def nose_free(R):
    eyes = np.min([np.linalg.norm(R - side(EYE, s), axis=1) for s in (1, -1)], 0)
    return (R[:, 1] > -1.232) & (eyes > 0.027)


def eye_at():
    """Where her left eye sits: the skin of the face along a line out of the skull."""
    p, d = V(0.015, -0.95, 1.385), unit(V(0.62, -0.74, 0.16))
    t = np.linspace(0, 0.2, 400)
    D = smin(np.stack([capsule(p + t[:, None] * d, r) for r in HEAD + both(CHEEKS)]), 0.016)
    return p + d * (t[np.argmax(D > 0)] - 0.004)


EYE = eye_at()


def tones(c, lock, own):
    """A hair's own shade: its lock's, then its own, a few locks pale."""
    c = c * (0.74 + 0.50 * lock)[:, None] * (0.88 + 0.24 * own)[:, None]
    return np.clip(mix(c, V(0.86, 0.72, 0.54)[None], 0.35 * (lock > 0.93)), 0, 1).astype(np.float32)


def tails(rng, out):
    """The seven, each in its own straight space: along (share of its length), and out from its middle line (metres, two ways). `Rig` bends them."""
    rings, seg = 40, 14
    u, a = np.meshgrid(np.linspace(0, 1, rings), np.arange(seg) * 2 * math.pi / seg, indexing="ij")
    F = [(i * seg + j, i * seg + (j + 1) % seg, (i + 1) * seg + (j + 1) % seg, (i + 1) * seg + j) for i in range(rings - 1) for j in range(seg)]
    al, xy, cols, own_t, rad, singe, core, ccol = [], [], [], [], [], [], [], []
    for k in range(TAIL_N):
        R, Ln = 0.088 * TAIL_R[k], TAIL_L[k]
        uu, aa = u.reshape(-1), a.reshape(-1)
        r = R * thick(uu)
        core.append(np.stack([uu, r * np.cos(aa), r * np.sin(aa)], 1))
        pos = np.stack([r * np.cos(aa) * 3 + k * 7, r * np.sin(aa) * 3, uu * Ln], 1)
        d, li = bands(uu, k, noise(pos, 5.0, 41, 3))
        ccol.append(mix(mix(RUST[0][None], RUST[1][None], li) * 0.6, BLACK[None] * 0.7, d))
        n, kids, steps = 1150, 11, 6
        v = rng.random(n * 2)
        v = v[rng.random(len(v)) < 0.35 + 0.65 * thick(v)][:n]
        n = len(v)
        b = rng.uniform(0, 2 * math.pi, n)
        tip = S(v, 0.70, 0.95)
        L = (0.115 + 0.085 * S(v, 0.05, 0.45) + 0.05 * tip) * rng.uniform(0.65, 1.3, n) * (0.9 + 0.1 * TAIL_R[k])
        lift = np.radians(rng.uniform(17, 38, n)) * (1 - 0.62 * tip)
        wild = rng.random(n) < 0.06
        lift = np.where(wild, lift * 1.9, lift)
        s = np.linspace(0, 1, steps)[None, :]
        o = np.repeat(np.arange(n), kids)
        rr = np.repeat((R * thick(v) * 0.82), kids)
        q0, q1 = rng.normal(0, 0.016, len(o)), rng.normal(0, 0.016, len(o))
        end = rng.uniform(0.6, 1.0, len(o))[:, None]
        L2, lf, bb = L[o][:, None], lift[o][:, None], b[o][:, None]
        turn = (rng.normal(0, 0.16, n)[o])[:, None] * s ** 1.5
        outw = rr[:, None] + L2 * end * np.sin(lf) * s * (1.45 - 0.72 * s) + q0[:, None] * (1 - 0.7 * s) * 0.4
        along = v[o][:, None] + (L2 * end * np.cos(lf) * s + q0[:, None] * (1 - 0.7 * s)) / Ln
        ang = bb + turn + (q1[:, None] * (1 - 0.72 * s)) / np.maximum(rr[:, None], 0.03)
        al.append(along)
        xy.append(np.stack([outw * np.cos(ang), outw * np.sin(ang)], -1))
        pos = np.stack([rr * np.cos(b[o]) * 3 + k * 7, rr * np.sin(b[o]) * 3, v[o] * Ln], 1)
        d, li = bands(v[o], k, np.clip(noise(pos, 5.0, 41, 3) + rng.normal(0, 0.16, n)[o], 0, 1))
        c = mix(mix(RUST[0][None], RUST[1][None], S(li, 0.0, 0.35)), RUST[2][None], 0.8 * S(li, 0.35, 0.9))
        c = mix(c, BLACK[None], d * 0.93)
        cols.append(tones(c, rng.random(n)[o], rng.random(len(o))))
        own_t.append(np.full(len(o), k))
        singe.append(0.15 + 0.5 * d)
        rad.append(rng.uniform(0.0032, 0.0048, len(o)) * (1 - 0.25 * tip[o]))
    out.update(tail_core=np.stack(core), tail_F=np.array(F), tail_ccol=np.stack(ccol), tail_al=np.concatenate(al).astype(np.float32), tail_xy=np.concatenate(xy).astype(np.float32),
               tail_col=np.concatenate(cols), tail_own=np.concatenate(own_t), tail_r=np.concatenate(rad), tail_singe=np.concatenate(singe))
    print("tails: %d hairs" % len(out["tail_own"]), flush=True)


# ---- her poses -------------------------------------------------------------------------------------------------------------------
# A fan is a row a tail: (which way it leaves the root, from straight back to her left; the same at its tip; how steeply up it leaves; the same at
# its tip; an S in it), degrees. From the side they stand from upright to level, from before and behind they spread to both sides.
FAN = V([8, -14, 84, 66, 7], [-30, -52, 68, 42, -8], [30, 50, 62, 34, 8], [-14, 6, 46, 20, -9], [44, 66, 36, 8, 9], [-46, -74, 28, 2, -8], [12, 26, 14, -24, 10])
# a pose: "at" the hips' way (y back, z up), "pitch" of pelvis, loin, chest, neck, skull (degrees, + nose down), "yaw" of the same, "jaw", "ears" (back),
# the four paws' ways from where they stand ("fl", "fr", "hl", "hr": x out, y, z), how far each heel is turned up ("heel"), "fan", "sway"
STAND = {"at": (0, 0), "pitch": (0, 0, 1, 2, 3), "yaw": (0, 0, 0, 0, 0), "jaw": 0, "ears": 0, "fl": (0, -0.07, 0), "fr": (0, 0.06, 0), "hl": (0, 0.10, 0), "hr": (0, -0.12, 0),
         "heel": (0, 0, 0, 0), "fan": FAN, "sway": 5.0}
CLIPS = {"Idle": (12, [(0, STAND, "")])}


def rx(d):
    c, s = math.cos(math.radians(d)), math.sin(math.radians(d))
    return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])


def rz(d):
    c, s = math.cos(math.radians(d)), math.sin(math.radians(d))
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])


def align(a, b):
    """The least turn that brings a onto b."""
    a, b = unit(np.asarray(a, float)), unit(np.asarray(b, float))
    v, c = np.cross(a, b), float(a @ b)
    K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])
    return np.eye(3) + K + K @ K / max(1e-6, 1 + c)


def bend(A, B, l1, l2, pole):
    """Where the joint between A and B lies, bent toward `pole`; B is drawn in if the leg cannot reach it."""
    u = B - A
    d = np.linalg.norm(u)
    u = u / d
    d = min(d, (l1 + l2) * 0.998)
    p = unit(pole - u * (pole @ u))
    c = np.clip((l1 * l1 + d * d - l2 * l2) / (2 * l1 * d), -1, 1)
    return A + l1 * (c * u + math.sqrt(1 - c * c) * p), A + u * d


def key_at(clip, i):
    n, K = CLIPS[clip]
    a = max((k for k in K if k[0] <= i), key=lambda k: k[0])
    b = min((k for k in K if k[0] > i), key=lambda k: k[0], default=a)
    t = (i - a[0]) / max(1, b[0] - a[0])
    t = {"both": float(S(t, 0, 1)), "in": t ** 1.7, "out": 1 - (1 - t) ** 1.7}.get(b[2], t)
    return {k: np.asarray(a[1][k], float) * (1 - t) + np.asarray(b[1][k], float) * t for k in STAND}


class Rig:
    def __init__(self):
        self.d = dict(np.load(NPZ))

    def bones(self, p):
        C, H = {}, {}
        for i, n in enumerate(("pelvis", "loin", "chest", "neck", "skull")):
            up = BONES[n][0]
            turn = rz(p["yaw"][i]) @ rx(p["pitch"][i])
            C[n] = (C[up] if up else np.eye(3)) @ turn
            H[n] = H[up] + C[up] @ (REST[n] - REST[up]) if up else REST[n] + V(0, *p["at"])
        for n, a in (("jaw", float(p["jaw"])), ("ear_l", -float(p["ears"])), ("ear_r", -float(p["ears"]))):
            C[n], H[n] = C["skull"] @ rx(a), H["skull"] + C["skull"] @ (REST[n] - REST["skull"])
        for j, (leg, s) in enumerate((("fl", 1), ("fr", -1), ("hl", 1), ("hr", -1))):
            t = leg[1]
            names = [n + "_" + t for n in (("blade", "arm", "fore", "past", "paw") if leg[0] == "f" else ("thigh", "shin", "meta", "foot"))]
            top = "chest" if leg[0] == "f" else "pelvis"
            on = lambda q: H[top] + C[top] @ (q - REST[top])
            A = on(REST[names[-4]])
            paw = REST[names[-1]] + V(s, 1, 1) * V(*p[leg])
            heel = rx(-float(p["heel"][j]))
            K0, E0 = REST[names[-2]], REST[names[-1]]
            K = paw + heel @ (K0 - E0)
            l1, l2 = np.linalg.norm(REST[names[-3]] - REST[names[-4]]), np.linalg.norm(K0 - REST[names[-3]])
            pole = C[top] @ (V(s * 0.12, 1, 0) if leg[0] == "f" else V(s * 0.25, -1, 0))
            M, K2 = bend(A, K, l1, l2, pole)
            paw = paw + (K2 - K)
            if leg[0] == "f":
                C[names[0]], H[names[0]] = C[top] @ np.eye(3), on(REST[names[0]])
            for n, a, b, a0, b0 in ((names[-4], A, M, REST[names[-4]], REST[names[-3]]), (names[-3], M, K2, REST[names[-3]], K0), (names[-2], K2, paw, K0, E0)):
                C[n], H[n] = align(C[top] @ (b0 - a0), b - a) @ C[top], a
            C[names[-1]], H[names[-1]] = heel if p["heel"][j] < 0 else rx(-0.35 * float(p["heel"][j])), paw
        return C, H

    def spread(self, p, C, H, t):
        """Each tail's middle line and its two ways across, bent by the fan, swaying each in its own time (t: 0 to 1 over the clip)."""
        n = 41
        u = np.linspace(0, 1, n)
        back = C["pelvis"]
        at = H["pelvis"] + back @ (ROOT - REST["pelvis"])
        half = align(V(0, 0, 1), V(0, 0, 1) * 0.45 + back @ V(0, 0, 1) * 0.55)        # the fan follows her hips by half
        out = []
        for k in range(TAIL_N):
            a0, a1, e0, e1, wv = p["fan"][k]
            ph, sw = k * 0.381966, float(p["sway"])
            ripple = np.sin(2 * math.pi * (t + ph - 0.45 * u)) * u ** 0.8
            az = np.radians(a0 + (a1 - a0) * u + 0.9 * sw * np.sin(2 * math.pi * (t + ph * 1.7 - 0.4 * u)) * u ** 0.8)
            el = np.radians(e0 + (e1 - e0) * u ** 1.25 + wv * np.sin(2 * math.pi * u) + sw * ripple)
            T = np.stack([np.sin(az) * np.cos(el), np.cos(az) * np.cos(el), np.sin(el)], 1) @ half.T
            step = TAIL_L[k] / (n - 1)
            p0 = at + V(0.022 * math.sin(k * 2.6), 0.0, 0.022 * math.cos(k * 2.6))
            Q = p0 + np.concatenate([np.zeros((1, 3)), np.cumsum((T[1:] + T[:-1]) / 2 * step, 0)])
            X = np.empty((n, 3))
            x = unit(np.cross(T[0], V(1, 0.1, 0.05)))
            for i in range(n):                       # carried along without a twist
                x = unit(x - T[i] * (x @ T[i]))
                X[i] = x
            out.append((Q, T, X, np.cross(T, X)))
        return out

    def pose(self, clip, i):
        """Every point of her for a frame: {name: points}."""
        p = key_at(clip, i)
        C, H = self.bones(p)
        d, out = self.d, {}
        M = np.stack([C[n] for n in NAMES])
        T = np.stack([H[n] - C[n] @ REST[n] for n in NAMES])
        for n in ("skin", "jaw", "ear_l", "ear_r"):
            W = d[n + "_W"]
            out[n] = np.einsum("nb,bij,nj->ni", W, M, d[n + "_P"], optimize=True) + W @ T
        W = d["hair_W"]
        RM, RT = np.einsum("nb,bij->nij", W, M), W @ T
        o = d["hair_own"]
        out["hair"] = np.einsum("nij,nsj->nsi", RM[o], d["hair_P"]) + RT[o][:, None]
        out["eyes"] = [H["skull"] + C["skull"] @ (side(EYE, s) - REST["skull"]) for s in (1, -1)]
        out["skull"] = C["skull"], H["skull"]
        sp = self.spread(p, C, H, i / CLIPS[clip][0])

        def on(k, al, xy):
            Q, Tn, X, Y = sp[k]
            f = np.clip(al, 0, 0.99999) * 40
            j = f.astype(int)
            w = (f - j)[..., None]
            get = lambda A: A[j] * (1 - w) + A[j + 1] * w
            return get(Q) + get(X) * xy[..., :1] + get(Y) * xy[..., 1:] + get(Tn) * ((al - np.clip(al, 0, 1)) * TAIL_L[k])[..., None]
        out["tails"] = [on(k, c[:, 0], c[:, 1:]) for k, c in enumerate(d["tail_core"])]
        th = np.empty(d["tail_al"].shape + (3,))
        for k in range(TAIL_N):
            m = d["tail_own"] == k
            th[m] = on(k, d["tail_al"][m], d["tail_xy"][m])
        out["tailhair"] = th
        return out


# ---- in Blender ----------------------------------------------------------------------------------------------------------------
def lin(c):
    return np.asarray(c, float) ** 2.2


class Scene:
    """Her in Blender under the game sprites' own camera and sun (render_chars.setup_render)."""
    def __init__(self, zoom, frame=FRAME, feet=FEET, samples=16, bare=False):
        import bpy
        import render_chars as RC
        self.bpy, self.RC, self.rig, self.bare = bpy, RC, Rig(), bare
        bpy.ops.wm.read_factory_settings(use_empty=True)
        RC.ZOOM[0] = zoom
        sc = RC.setup_render(frame, feet)
        sc.cycles.samples, sc.cycles.use_denoising = samples, False
        sc.cycles.max_bounces, sc.cycles.diffuse_bounces = 4, 2
        if os.environ.get("THREADS"):
            sc.render.threads_mode, sc.render.threads = "FIXED", int(os.environ["THREADS"])
        sc.render.use_persistent_data = False
        self.root = bpy.data.objects.new("root", None)
        sc.collection.objects.link(self.root)
        self.obj = {}
        d = self.rig.d
        skin = self.skin_mat()
        for n in ("skin", "jaw", "ear_l", "ear_r"):
            self.mesh(n, d[n + "_P"], d[n + "_F"], skin, d[n + "_col"], d[n + "_burn"])
            if n.startswith("ear"):
                s = self.obj[n].modifiers.new("thick", "SOLIDIFY")
                s.thickness, s.offset = 0.009, 0
        for k in range(TAIL_N):
            self.mesh("tail%d" % k, np.zeros((len(d["tail_core"][k]), 3)), d["tail_F"], skin, d["tail_ccol"][k], np.zeros(len(d["tail_core"][k])))
        if not bare:
            hm = self.hair_mat()
            self.hair("hair", d["hair_P"].shape[:2], hm, d["hair_col"], d["hair_singe"], d["hair_r"])
            self.hair("tailhair", d["tail_al"].shape, hm, d["tail_col"], d["tail_singe"], d["tail_r"])
        self.eyes = []
        for s in (1, -1):
            bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=10, radius=0.0165)
            o = bpy.context.object
            o.data.materials.append(self.eye_mat())
            o.parent = self.root
            bpy.ops.object.shade_smooth()
            self.eyes.append(o)

    def nodes(self, name):
        import gear_kit as K
        return K.Nodes(name)

    def skin_mat(self):
        k = self.nodes("char")
        col = k.n("Attribute", out=0, attribute_name="col")
        burnt = k.n("Attribute", out=2, attribute_name="burn")
        at = k.n("Attribute", out=1, attribute_name="rest")
        bent = k.n("VectorMath", {0: at, 1: k.n("VectorMath", {0: k.n("TexNoise", {"Vector": at, "Scale": 9.0, "Detail": 4.0}, out=1), 3: 0.16}, operation="SCALE")}, operation="ADD")
        cell = k.n("TexVoronoi", {"Vector": bent, "Scale": 17.0}, feature="DISTANCE_TO_EDGE")
        fine = k.n("TexVoronoi", {"Vector": bent, "Scale": 46.0}, feature="DISTANCE_TO_EDGE")
        crack = k.math("MAXIMUM", k.step(cell, 0.07, 0.0), k.math("MULTIPLY", k.step(fine, 0.12, 0.0), 0.55))
        rough = k.n("TexNoise", {"Vector": at, "Scale": 60.0, "Detail": 3.0})
        c = k.mix(k.math("MULTIPLY", crack, k.math("MULTIPLY", burnt, 0.85)), col, (0.006, 0.005, 0.005))
        if self.bare:
            c = (0.35, 0.35, 0.35)
        k.set(k.b.inputs["Base Color"], c)
        k.set(k.b.inputs["Roughness"], k.math("SUBTRACT", 0.85, k.math("MULTIPLY", burnt, 0.33)))
        k.set(k.b.inputs["Specular IOR Level"], 0.35)
        h = k.math("SUBTRACT", k.math("MULTIPLY", rough, 0.35), crack, False)
        k.set(k.b.inputs["Normal"], k.bump(k.math("MULTIPLY", h, burnt, False), 0.9 if not self.bare else 0.0, 0.012))
        return k.m

    def hair_mat(self):
        k = self.nodes("coat")
        col, singe, t = k.n("Attribute", out=0, attribute_name="col"), k.n("Attribute", out=2, attribute_name="singe"), k.n("HairInfo", out=1)
        deep = k.mix(k.step(t, 0.55, 0.0), col, k.mix(0.62, col, (0.004, 0.003, 0.003)))                     # dark at the root, in the pile
        c = k.mix(k.math("MULTIPLY", k.step(t, 0.45, 1.0), singe), deep, (0.014, 0.011, 0.010))                # the ends burnt
        k.set(k.b.inputs["Base Color"], c)
        k.set(k.b.inputs["Roughness"], 0.55)
        k.set(k.b.inputs["Specular IOR Level"], 0.25)
        return k.m

    def eye_mat(self):
        k = self.nodes("eye")
        k.set(k.b.inputs["Base Color"], tuple(lin((0.95, 0.60, 0.16))))
        k.set(k.b.inputs["Roughness"], 0.15)
        k.set(k.b.inputs["Emission Color"], tuple(lin((1.0, 0.62, 0.18))))
        k.set(k.b.inputs["Emission Strength"], 0.35)
        return k.m

    def mesh(self, name, P, F, mat, col, burnt):
        bpy = self.bpy
        me = bpy.data.meshes.new(name)
        me.from_pydata([tuple(x) for x in P], [], [tuple(int(i) for i in f) for f in F])
        me.attributes.new("col", "FLOAT_COLOR", "POINT").data.foreach_set("color", np.concatenate([lin(col), np.ones((len(P), 1))], 1).astype(np.float32).reshape(-1))
        me.attributes.new("burn", "FLOAT", "POINT").data.foreach_set("value", np.asarray(burnt, np.float32))
        me.attributes.new("rest", "FLOAT_VECTOR", "POINT").data.foreach_set("vector", np.asarray(P, np.float32).reshape(-1))
        me.materials.append(mat)
        me.shade_smooth()
        o = bpy.data.objects.new(name, me)
        bpy.context.scene.collection.objects.link(o)
        o.parent = self.root
        self.obj[name] = o

    def hair(self, name, shape, mat, col, singe, r):
        bpy = self.bpy
        n, steps = shape
        hc = bpy.data.hair_curves.new(name)
        hc.add_curves([steps] * n)
        t = np.linspace(0, 1, steps)
        rad = hc.attributes.get("radius") or hc.attributes.new("radius", "FLOAT", "POINT")
        rad.data.foreach_set("value", (r[:, None] * (1 - 0.72 * t ** 1.5)[None]).astype(np.float32).reshape(-1))
        hc.attributes.new("col", "FLOAT_COLOR", "CURVE").data.foreach_set("color", np.concatenate([lin(col), np.ones((n, 1))], 1).astype(np.float32).reshape(-1))
        hc.attributes.new("singe", "FLOAT", "CURVE").data.foreach_set("value", np.asarray(singe, np.float32))
        hc.materials.append(mat)
        o = bpy.data.objects.new(name, hc)
        bpy.context.scene.collection.objects.link(o)
        o.parent = self.root
        self.obj[name] = o

    def put(self, clip, i):
        X = self.rig.pose(clip, i)
        for n, o in self.obj.items():
            P = X["tails"][int(n[4:])] if n.startswith("tail") and n != "tailhair" else X[n]
            v = np.asarray(P, np.float32).reshape(-1)
            if o.type == "MESH":
                o.data.vertices.foreach_set("co", v)
                o.data.update()
            else:
                o.data.attributes["position"].data.foreach_set("vector", v)
                o.data.update_tag()
        for o, at in zip(self.eyes, X["eyes"]):
            o.location = at
        self.bpy.context.view_layer.update()
        return X

    def turn(self, d):
        self.root.rotation_euler = (0, 0, math.radians(180 - d))

    def shoot(self, path):
        self.bpy.context.scene.render.filepath = path
        self.bpy.ops.render.render(write_still=True)


def look(out, dirs, clip="Idle", i=0):
    """Large, for judging the model: each side from the game's camera, and from eye height."""
    from PIL import Image
    W, H = 820, 680
    bare = os.environ.get("GREY") == "1"
    s = Scene(1.0, samples=int(os.environ.get("SAMPLES", "8")), bare=bare)
    sc, cam, ims = s.bpy.context.scene, s.bpy.context.scene.camera, []
    sc.render.resolution_x, sc.render.resolution_y = W, H
    cam.data.sensor_fit = "HORIZONTAL"
    s.put(clip, i)
    for pitch in (s.RC.ELEV, math.radians(7)):
        cam.data.ortho_scale, cam.data.shift_x, cam.data.shift_y = 4.1, 0, 0
        cam.rotation_euler = (math.pi / 2 - pitch, 0, 0)
        up = V(0, math.sin(pitch), math.cos(pitch))
        cam.location = V(0, -math.cos(pitch), math.sin(pitch)) * 20 + up * 1.15 * math.cos(pitch)
        for d in dirs:
            s.turn(d)
            tmp = os.path.join(OUT, "look_%d.png" % os.getpid())
            s.shoot(tmp)
            im = Image.open(tmp).convert("RGBA")
            ims.append(Image.alpha_composite(Image.new("RGBA", im.size, (104, 104, 104, 255)), im))
            os.remove(tmp)
    sheet = Image.new("RGB", (W * len(dirs), H * 2))
    for j, im in enumerate(ims):
        sheet.paste(im.convert("RGB"), (W * (j % len(dirs)), H * (j // len(dirs))))
    sheet.save(out)


def clips(out, zoom, names, dirs, only=None, samples=16, still=False):
    """Her clips as raw strips for pack_sprites.py: twice the size and shrunk, every direction of one frame after another."""
    import json
    from PIL import Image
    os.makedirs(out, exist_ok=True)
    s = Scene(zoom, samples=samples)
    s.bpy.context.scene.render.resolution_percentage = 200
    tmp = os.path.join(OUT, "clip_%d.png" % os.getpid())
    for a in names:
        fr = [i for i in (only or range(CLIPS[a][0])) if i < CLIPS[a][0]]
        strips = {d: Image.new("RGBA", (FRAME * len(fr), FRAME)) for d in dirs}
        for j, i in enumerate(fr):
            s.put(a, i)
            for d in dirs:
                s.turn(d)
                s.shoot(tmp)
                strips[d].paste(s.RC.shrink(Image.open(tmp), 2), (FRAME * j, 0))
            print(a, i, flush=True)
        for d in dirs:
            strips[d].save(os.path.join(out, ("ember_%03d.png" % d) if still else "%s_Body_%03d.png" % (a, d)))
            print(a, d, strips[d].getbbox())
    os.remove(tmp)
    if not still:
        json.dump({"frame": FRAME, "feet": FEET, "full": True}, open(os.path.join(out, "meta.json"), "w"))


if __name__ == "__main__":
    what, arg = sys.argv[1], sys.argv[2:]
    dirs_ = lambda i, default: [int(x) for x in (arg[i] if len(arg) > i else default).split(",")]
    if what == "build":
        build()
    elif what == "look":
        c_, f_ = (arg[2] if len(arg) > 2 else "Idle:0").split(":")
        look(arg[0], dirs_(1, "90,135"), c_, int(f_))
    elif what == "stand":
        clips(arg[0], float(arg[1]), ["Idle"], dirs_(2, "180,135,90,0"), [0], 24, still=True)
    elif what == "clips":
        o_ = [int(x) for x in os.environ["FRAMES"].split(",")] if os.environ.get("FRAMES") else None
        clips(arg[0], float(arg[1]), arg[2].split(","), dirs_(3, "0,45,90,135,180,225,270,315"), o_, int(os.environ.get("SAMPLES", "16")))
