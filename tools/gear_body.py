"""A real human body for gear concepts (owner request, 2026-12-23): MakeHuman's CC0 base mesh with its age, build and
face shapes, its skeleton and its garment helpers, posed in numpy. The figure packs the heroes are rendered from sit
behind itch.io's browser check (T184); this one comes from PyPI: the `anny` wheel carries MPFB's data, CC0 (its
data/mpfb2/LICENSE.md). Only that data is used, none of the wheel's code.

    b = Body(sex=1, muscle=0.7, face={"nose/nose-hump-incr": 0.5})
    b.patch("helper-tights")      # rest and posed vertices, faces, and where on a limb each vertex lies

Blender axes, metres: x the figure's left, -y the way it faces, z up, feet on 0.
"""
import gzip
import io
import json
import math
import os
import urllib.request
import zipfile

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(HERE, ".cache")
DATA = os.path.join(CACHE, "mpfb2")
_mesh = {}


def fetch():
    if os.path.exists(os.path.join(DATA, "3dobjs", "base.obj")):
        return
    meta = json.loads(urllib.request.urlopen("https://pypi.org/pypi/anny/0.6.2/json", timeout=60).read())
    url = next(u["url"] for u in meta["urls"] if u["filename"].endswith(".whl"))
    z = zipfile.ZipFile(io.BytesIO(urllib.request.urlopen(url, timeout=300).read()))
    for n in z.namelist():
        if n.startswith("anny/data/mpfb2/") and not n.endswith("/") and ".." not in n:
            p = os.path.join(DATA, n[len("anny/data/mpfb2/"):])
            os.makedirs(os.path.dirname(p), exist_ok=True)
            open(p, "wb").write(z.read(n))


def base():
    if not _mesh:
        fetch()
        V, T, F, FT, g = [], [], {}, {}, None
        for l in open(os.path.join(DATA, "3dobjs", "base.obj")):
            if l.startswith("v "):
                V.append([float(x) for x in l.split()[1:4]])
            elif l.startswith("vt "):
                T.append([float(x) for x in l.split()[1:3]])
            elif l.startswith("g "):
                g = l.split()[1]
            elif l.startswith("f "):
                c = [x.split("/") for x in l.split()[1:]]
                F.setdefault(g, []).append([int(x[0]) - 1 for x in c])
                FT.setdefault(g, []).append([int(x[1]) - 1 for x in c])
        rig = json.load(open(os.path.join(DATA, "rigs", "standard", "rig.game_engine.json")))
        w = json.load(open(os.path.join(DATA, "rigs", "standard", "weights.game_engine.json")))["weights"]
        names = []
        while len(names) < len(rig):        # parents first
            for k, b in rig.items():
                if k not in names and (not b["parent"] or b["parent"] in names):
                    names.append(k)
        W = np.zeros((len(V), len(names)))
        for i, n in enumerate(names):
            for v, x in w.get(n, []):
                W[v, i] = x
        W /= np.maximum(W.sum(1, keepdims=True), 1e-9)
        _mesh.update(V=np.array(V), T=np.array(T), F=F, FT=FT, rig=rig, names=names, W=W)
    return _mesh


_targets = {}


def target(name):
    if name not in _targets:
        d = np.zeros_like(base()["V"])
        p = os.path.join(DATA, "targets", name + ".target.gz")
        for l in gzip.open(p, "rt"):
            s = l.split()
            if len(s) == 4 and not l.startswith("#"):
                d[int(s[0])] = [float(x) for x in s[1:]]
        _targets[name] = d
    return _targets[name]


def unit(v):
    v = np.asarray(v, float)
    return v / max(np.linalg.norm(v), 1e-9)


def rot(axis, a):
    x, y, z = unit(axis)
    c, s = math.cos(a), math.sin(a)
    C = 1 - c
    return np.array([[c + x * x * C, x * y * C - z * s, x * z * C + y * s], [y * x * C + z * s, c + y * y * C, y * z * C - x * s],
                     [z * x * C - y * s, z * y * C + x * s, c + z * z * C]])


def align(a, b):
    a, b = unit(a), unit(b)
    ax = np.cross(a, b)
    s = np.linalg.norm(ax)
    return np.eye(3) if s < 1e-8 else rot(ax / s, math.atan2(s, float(a @ b)))


# Standing at ease, the right fist upright on a weapon held at the side, the left arm hanging clear of the hip.
# The weight on the right leg, the left knee loose: hips and shoulders tilt against each other.
STAND = {"aim": {"pelvis": (0.055, 0.0, 1), "spine_01": (-0.015, 0.02, 1), "spine_02": (-0.045, 0.02, 1), "spine_03": (-0.03, 0.06, 1),
                 "thigh_l": (0.20, -0.22, -1), "calf_l": (0.08, 0.17, -1), "foot_l": (0.50, -0.80, -0.42),
                 "thigh_r": (-0.10, 0.01, -1), "calf_r": (-0.07, 0.09, -1), "foot_r": (-0.34, -0.85, -0.42),
                 "ball_l": (0.42, -0.9, 0), "ball_r": (-0.36, -0.9, 0),
                 "upperarm_l": (0.44, 0.10, -1), "lowerarm_l": (0.22, -0.36, -1), "hand_l": (0.08, -0.28, -1),
                 "upperarm_r": (-0.50, 0.02, -0.9), "lowerarm_r": (-0.42, -0.85, -0.05), "hand_r": (-0.34, -0.92, 0.0)},
         "thumb": {"r": (-0.1, 0.12, 1), "l": (-0.3, -1, 0)}, "curl": {"r": (72, 88, 50), "l": (26, 36, 24)}}

# Both arms at rest.
EASE = {"aim": {**STAND["aim"], "upperarm_r": (-0.40, 0.08, -1), "lowerarm_r": (-0.20, -0.30, -1), "hand_r": (-0.08, -0.28, -1)},
        "thumb": {"r": (0.3, -1, 0), "l": (-0.3, -1, 0)}, "curl": {"r": (18, 26, 18), "l": (18, 26, 18)}}


class Body:
    def __init__(self, sex=1.0, age=0.0, muscle=0.6, weight=0.45, tall=0.0, race=None, face=None, pose=STAND, height=1.83, proportions=0.5):
        """sex 0 woman, 1 man; age 0 young, 1 old; muscle and weight 0..1 (0.5 average); face: target -> weight."""
        m = base()
        V = m["V"].copy()
        race = race or {"caucasian": 1.0}
        ages, sexes = (("young", 1 - age), ("old", age)), (("female", 1 - sex), ("male", sex))
        mus = (("minmuscle", max(0, 1 - 2 * muscle)), ("averagemuscle", 1 - abs(2 * muscle - 1)), ("maxmuscle", max(0, 2 * muscle - 1)))
        wei = (("minweight", max(0, 1 - 2 * weight)), ("averageweight", 1 - abs(2 * weight - 1)), ("maxweight", max(0, 2 * weight - 1)))
        for g, wg in sexes:
            for a, wa in ages:
                for r, wr in race.items():
                    if wg * wa * wr > 0.001:
                        V += wg * wa * wr * target("macrodetails/%s-%s-%s" % (r, g, a))
                for mu, wm in mus:
                    for we, ww in wei:
                        k = wg * wa * wm * ww
                        if k > 0.001:
                            V += k * target("macrodetails/universal-%s-%s-%s-%s" % (g, a, mu, we))
                            if proportions:
                                V += k * proportions * target("macrodetails/proportions/%s-%s-%s-%s-idealproportions" % (g, a, mu, we))
        for n, x in (face or {}).items():
            for nn in ([n.replace("*", "l"), n.replace("*", "r")] if "*" in n else [n]):
                V += x * target(nn)
        R = np.stack([V[:, 0], -V[:, 2], V[:, 1]], 1) * 0.1
        body = np.unique(np.concatenate([np.array(f) for f in m["F"]["body"]]))
        k = height / (R[body, 2].max() - R[body, 2].min())
        R = (R - [0, 0, R[body, 2].min()]) * k
        self.m, self.rest, self.names, self.height = m, R, m["names"], height
        self.heads, self.tails = {}, {}
        for n in self.names:
            b = m["rig"][n]
            for end, out in (("head", self.heads), ("tail", self.tails)):
                e = b[end]
                ids = np.unique(np.array(m["F"][e["cube_name"]])) if e["strategy"] == "CUBE" else e.get("vertex_indices", [e.get("vertex_index", 0)])
                out[n] = R[ids].mean(0)
        self.pose(pose)

    def pose(self, p):
        aim, G, H = p["aim"], {}, {}
        rig = self.m["rig"]
        rh, rt = self.heads, self.tails

        def walk(n, extra=None):
            par = rig[n]["parent"]
            Rp = G[par] if par else np.eye(3)
            H[n] = H[par] + Rp @ (rh[n] - rh[par]) if par else rh[n].copy()
            R = Rp
            if n in aim:
                R = align(Rp @ (rt[n] - rh[n]), aim[n]) @ Rp
            G[n] = extra @ R if extra is not None else R
        fingers = ("index", "middle", "ring", "pinky", "thumb")
        for n in self.names:
            if n[:-5] in fingers:
                continue
            walk(n)
            if n.startswith("hand_") and n[-1] in p.get("thumb", {}):      # turn the wrist so the thumb's side points where asked
                s = n[-1]
                d = unit(G[n] @ (rh["middle_01_" + s] - rh[n]))
                now = G[n] @ (rh["index_01_" + s] - rh["pinky_01_" + s])
                want = np.array(p["thumb"][s], float)
                a, b = now - d * (now @ d), want - d * (want @ d)
                t = math.atan2(float(np.cross(a, b) @ d), float(a @ b))
                G[n] = rot(d, t) @ G[n]
                f = "lowerarm_" + s
                G[f] = rot(H[n] - H[f], t * 0.5) @ G[f]
        self.palm = {}
        for s in "lr":
            h = "hand_" + s
            d = unit(G[h] @ (rh["middle_01_" + s] - rh[h]))
            across = unit(G[h] @ (rh["index_01_" + s] - rh["pinky_01_" + s]))
            n = np.cross(d, across) * (1 if s == "r" else -1)              # out of the palm
            if (G[h] @ (rh["thumb_03_" + s] - rh["index_01_" + s])) @ n < 0:
                n = -n
            c = p.get("curl", {}).get(s, (0, 0, 0))
            for f in fingers:
                for i in (1, 2, 3):
                    b = "%s_0%d_%s" % (f, i, s)
                    par = rig[b]["parent"]
                    H[b] = H[par] + G[par] @ (rh[b] - rh[par])
                    if f == "thumb":
                        a = (0.25 if i == 1 else 0.55) * math.radians(c[1]) * 0.7
                        G[b] = rot(np.cross(unit(G[par] @ (rt[b] - rh[b])), n - 0.5 * across), a) @ G[par]
                    else:
                        G[b] = rot(np.cross(unit(G[par] @ (rt[b] - rh[b])), n if i == 1 else G[par] @ self._n(G[h], n)), math.radians(c[i - 1])) @ G[par]
            k = (H["middle_01_" + s] + H["index_01_" + s] + H["ring_01_" + s]) / 3
            self.palm[s] = {"at": k + n * 0.028 - d * 0.012, "axis": across, "normal": n, "dir": d}
        self.G, self.H = G, H
        P = np.zeros_like(self.rest)
        for i, n in enumerate(self.names):
            w = self.m["W"][:, i:i + 1]
            u = w[:, 0] > 1e-4
            P[u] += w[u] * ((self.rest[u] - rh[n]) @ G[n].T + H[n])
        body = np.unique(np.concatenate([np.array(f) for f in self.m["F"]["body"]]))
        self.drop = P[body, 2].min()
        P[:, 2] -= self.drop
        for n in H:
            H[n] = H[n] - [0, 0, self.drop]
        for s in "lr":
            self.palm[s]["at"] = self.palm[s]["at"] - [0, 0, self.drop]
        self.pos = P
        self.Q = {n: H[n] + G[n] @ (rt[n] - rh[n]) for n in H}
        self._where()

    @staticmethod
    def _n(Gh, n):
        return Gh.T @ n

    def _where(self):
        """Per vertex: arm (0 shoulder, 1 elbow, 2 wrist) and leg (0 hip, 1 knee, 2 ankle) runs, and each limb's weight."""
        R, W, nm = self.rest, self.m["W"], self.names
        idx = {n: i for i, n in enumerate(nm)}

        def run(a, b, c, s):
            A, B, C = self.heads[a + s], self.heads[b + s], self.heads[c + s]
            t1 = (R - A) @ (B - A) / ((B - A) @ (B - A))
            t2 = (R - B) @ (C - B) / ((C - B) @ (C - B))
            return np.where(t1 < 1, t1, 1 + np.maximum(t2, 0))
        left = R[:, 0] > 0
        self.arm = np.where(left, run("upperarm_", "lowerarm_", "hand_", "l"), run("upperarm_", "lowerarm_", "hand_", "r"))
        self.leg = np.where(left, run("thigh_", "calf_", "foot_", "l"), run("thigh_", "calf_", "foot_", "r"))
        lim = lambda *k: sum(W[:, idx[n]] for n in nm if n.startswith(k))
        self.w_arm = lim("upperarm", "lowerarm", "hand", "index", "middle", "ring", "pinky", "thumb")
        self.w_leg = lim("thigh", "calf", "foot", "ball")
        self.w_head = lim("head") + 0.5 * lim("neck")
        self.w_hand = lim("hand", "index", "middle", "ring", "pinky", "thumb")
        self.w_foot = lim("foot", "ball")

    def patch(self, group):
        F = self.m["F"][group]
        ids = np.unique(np.concatenate([np.array(f) for f in F]))
        at = {v: i for i, v in enumerate(ids)}
        p = {k: getattr(self, k)[ids].copy() for k in ("rest", "pos", "arm", "leg", "w_arm", "w_leg", "w_head", "w_hand", "w_foot")}
        p["faces"] = [[at[v] for v in f] for f in F]
        if group == "body":
            p["tc"] = [[self.m["T"][t] for t in f] for f in self.m["FT"][group]]
        return p


def clip(p, field):
    """The part of a patch where field(p) > 0, cut cleanly along the line where it is 0."""
    f = field(p)
    keys = [k for k in p if k not in ("faces", "tc")]
    new, extra, cut, faces = {}, {k: [] for k in keys}, {}, []
    n0 = len(f)

    def mid(a, b):
        e = (min(a, b), max(a, b))
        if e not in cut:
            a, b = e
            t = f[a] / (f[a] - f[b])
            cut[e] = n0 + len(cut)
            for k in keys:
                extra[k].append(p[k][a] * (1 - t) + p[k][b] * t)
        return cut[e]
    for fc in p["faces"]:
        out = []
        for i, a in enumerate(fc):
            b = fc[(i + 1) % len(fc)]
            if f[a] > 0:
                out.append(a)
            if (f[a] > 0) != (f[b] > 0):
                out.append(mid(a, b))
        if len(out) > 2:
            faces.append(out)
    full = {k: np.concatenate([p[k], np.array(extra[k]).reshape((-1,) + p[k].shape[1:])]) if extra[k] else p[k] for k in keys}
    used = np.unique(np.concatenate([np.array(x) for x in faces]))
    at = {v: i for i, v in enumerate(used)}
    q = {k: full[k][used] for k in keys}
    q["faces"] = [[at[v] for v in fc] for fc in faces]
    return q


def normals(P, faces):
    N = np.zeros_like(P)
    for fc in faces:
        a = P[fc]
        n = np.cross(a - np.roll(a, 1, 0), np.roll(a, -1, 0) - a).sum(0)
        N[fc] += n
    return N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)


def relax(P, faces, k=1, keep=0.0):
    """Laplacian smoothing; the open edges slide only along themselves."""
    n = len(P)
    nb, count = [set() for _ in range(n)], {}
    for fc in faces:
        for i, a in enumerate(fc):
            b = fc[(i + 1) % len(fc)]
            nb[a].add(b)
            nb[b].add(a)
            count[(min(a, b), max(a, b))] = count.get((min(a, b), max(a, b)), 0) + 1
    edge = [set() for _ in range(n)]
    for (a, b), c in count.items():
        if c == 1:
            edge[a].add(b)
            edge[b].add(a)
    I, J, D = [], [], np.ones(n)
    for a in range(n):
        s = edge[a] or nb[a]
        D[a] = max(len(s), 1)
        for b in s:
            I.append(a)
            J.append(b)
    I, J = np.array(I), np.array(J)
    for _ in range(k):
        S = np.zeros_like(P)
        np.add.at(S, I, P[J])
        P = P * keep + (1 - keep) * (0.5 * P + 0.5 * S / D[:, None])
    return P


def loops(faces):
    """The open edges of a face list, as ordered vertex loops."""
    count = {}
    for fc in faces:
        for i, a in enumerate(fc):
            b = fc[(i + 1) % len(fc)]
            count.setdefault((min(a, b), max(a, b)), []).append((a, b))
    nxt = {}
    for e in count.values():
        if len(e) == 1:
            nxt.setdefault(e[0][0], []).append(e[0][1])
    out = []
    while nxt:
        a = next(iter(nxt))
        lp = [a]
        while a in nxt:
            b = nxt[a].pop()
            if not nxt[a]:
                del nxt[a]
            if b == lp[0]:
                break
            lp.append(b)
            a = b
        if len(lp) > 3:
            out.append(lp)
    return out
