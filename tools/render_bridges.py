#!/usr/bin/env python3
"""Bridge concepts (owner request, 2026-12-22): eight crossings over water and gorges of different widths and depths, so
the land can be cut to fit them later. Not game art: no file here is loaded by the game.

    pip install bpy
    python3 tools/render_bridges.py --out <dir> [--draft] [ids]     # one picture and one side view each
    python3 tools/render_bridges.py --out <dir> --sheet             # tools/mockups/bridges.jpg from them (needs all eight)
    python3 tools/render_bridges.py --sites                         # today's land at each bridge's spot against what it needs

Each concept is a piece of real land built from its row in BRIDGES (rim to rim, the water's width and where it runs, the
rim's height over the water) with the bridge standing on it, seen by the game's camera under the game's sun at real size
(render_rocks.py's stone, timber, scans and plants; the map's own ground photos; the game's own people and trees). The
side view is the same bridge seen level, for the section under each picture.

Coordinates: s runs along the bridge (- the far side, up-screen; + the near side), t along the river (+ the side the
camera sees), z up from the water's surface, all in metres; a tile is U m. `axis` is the grid axis the bridge runs along.
"""
import json
import math
import os
import re
import sys
import zlib

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
sys.path.insert(0, HERE)
import render_rocks as rr  # noqa: E402

ELEV = math.asin(64 / 96)
PX_X = 88 / (1.83 * math.cos(ELEV))          # px a metre across the screen; PX_Z px a metre of height
PX_Z = 88 / 1.83
U = 48 / PX_X * math.sqrt(2)                 # a tile's edge, 1.05 m
HIDE = 1 / math.tan(ELEV) / math.sqrt(2)     # m of floor hidden behind the near rim for each metre of depth (0.79)

# rim: tiles rim to rim; water: tiles; off: the water's middle, tiles from the bridge's (- toward the far side);
# depth: m from the rim to the water; bed: m of water; deck: tiles wide; size: the picture at 1:1, scale: its enlargement;
# aim: the picture's middle (s, z in m); at: a crossing of today's map (T166's land) it could stand on
BRIDGES = {
    "clapper": dict(name="Clapper bridge", axis="x", rim=5, water=2.5, off=0, depth=0.6, bed=0.35, deck=2, size=(840, 560),
                    scale=2.0, wall="bank", aim=(0.1, 0.5), kind="Brook", at="the west track over the Oak Brook (82, 143)"),
    "logs": dict(name="Log footbridge", axis="y", rim=6, water=3.5, off=-0.2, depth=1.4, bed=0.5, deck=2, size=(900, 600),
                 scale=1.85, wall="bank", aim=(0.0, 0.9), kind="Burn", at="the Millburn at the gibbet crossroads (161, 126)"),
    "packhorse": dict(name="Packhorse arch", axis="x", rim=8, water=5, off=0, depth=1.6, bed=0.7, deck=2, size=(1000, 680),
                      scale=1.65, wall="bank", aim=(0.0, 1.6), kind="River", at="the Salt in the meadows (167, 159)"),
    "trestle": dict(name="Timber trestle", axis="x", rim=12, water=9, off=0, depth=1.5, bed=1.0, deck=3, size=(1180, 780),
                    scale=1.4, wall="bank", aim=(0.2, 1.2), kind="Wide river", at="the coast road over the Salt (178, 228)"),
    "threearch": dict(name="Three-arch road bridge", axis="x", rim=16, water=13, off=0, depth=2.2, bed=1.2, deck=3,
                      size=(1420, 930), scale=1.15, wall="bank", aim=(0.2, 1.6), kind="Tidal river",
                      at="the Salt just below the coast road (178, 232)"),
    "mended": dict(name="Broken arch, mended", axis="x", rim=8, water=3, off=-1.6, depth=5.5, bed=0.5, deck=2, size=(1120, 860),
                   scale=1.45, wall="cliff", aim=(-0.2, 3.6), kind="Ravine", at="the Oak Brook through the Downs' scarp (87, 130)"),
    "rope": dict(name="Rope bridge", axis="y", rim=12, water=4, off=-2.9, depth=9, bed=0.8, deck=2, size=(1330, 1080), scale=1.2,
                 wall="cliff", aim=(-0.6, 5.4), kind="Gorge", at="the Salt's gorge below the pass (146, 51)"),
    "viaduct": dict(name="Great stone bridge", axis="x", rim=16, water=5, off=-4.2, depth=12, bed=1.0, deck=3, size=(1560, 1290),
                    scale=1.05, wall="cliff", aim=(-0.6, 6.6), kind="Deep gorge", at="the Hollow track over the Salt, at the gorge's head (141, 33)"),
}
smooth, waves, wsum = rr.smooth, rr.waves, rr.wsum
UP = np.array([0, 0, 1.0])


def hump(s, ease=2.6):
    """The packhorse's rise over its rims, metres, s m from its crown: ease, how slowly it comes down on the near side."""
    return 1.25 * math.exp(-(abs(s) / (2.6 if s < 0 else ease)) ** 2.4)


def road_end(over_rim, end):
    """A stone bridge's road, metres over the rims: it dives into the land at each end (end: 0 at the sheet's edge, 1 where the bridge is)."""
    return over_rim + 0.03 - (over_rim + 0.11) * (1 - end) ** 2


def quarry(rng):
    """One stone's own shade: warm grey, some iron-stained, some cool (the quay's, T97)."""
    g, w = rng.uniform(1.05, 1.75), rng.uniform(-0.02, 0.13)
    return [g * 1.06 * (1 + w), g * 0.97 * (1 + w * 0.4), g * 0.84 * (1 - w * 0.6), 0.0]


class Site:
    """One concept's land and bridge, in local metres: x = s, y = sgn * t."""

    def __init__(self, bid, coarse=1.0):
        self.id, self.b = bid, BRIDGES[bid]
        b = self.b
        self.rng = np.random.default_rng(zlib.crc32(bid.encode()) & 0xFFFF)
        self.parts = rr.Parts(rr.TILE_M)
        self.sgn = -1.0 if b["axis"] == "x" else 1.0
        self.sd, self.td = np.array([1.0, 0, 0]), np.array([0, self.sgn, 0])
        self.R, self.W, self.O = b["rim"] * U / 2, b["water"] * U / 2, b["off"] * U
        self.D, self.dw = b["depth"], b["deck"] * U / 2
        self.rocks, self.plants, self.boards, self.wakes = [], [], [], []
        self.rails = {}                                                         # T178: far, near: the parts he walks between
        self.face = []                                                          # T179: the arch's down-screen face, drawn with its near parapet
        self.coarse = coarse
        w, h = b["size"]
        self.ext = (w / 2 / PX_X + (h / 2 + self.D * PX_Z) / (PX_X * math.sin(ELEV))) / math.sqrt(2) + 2

    def P(self, s, t, z):
        return np.stack(np.broadcast_arrays(np.asarray(s, float), self.sgn * np.asarray(t, float), np.asarray(z, float)), -1)

    # ------------------------------------------------------------------------------------------------ the land
    def land(self):
        b, rng, D, E = self.b, self.rng, self.D, self.ext
        cliff = b["wall"] == "cliff"
        dt = 0.1 * self.coarse * (1.25 if E > 22 else 1.0)
        t = np.arange(-E, E + dt, dt)
        fade = smooth((np.abs(t) - self.dw - 0.5) / 2.5)
        big, small = (0.6, 0.1) if cliff else (0.4, 0.13)
        wob = lambda: fade * (wsum(waves(rng, 1, 4, 5, 14, big), t) + wsum(waves(rng, 1, 5, 1.0, 3.5, small), t))
        rl, rr_ = -self.R + wob(), self.R + wob()
        wl, wr = self.O - self.W + 0.6 * wob(), self.O + self.W + 0.6 * wob()
        self.t, self.rl, self.rr = t, rl, rr_
        nf = int(max(20, D / (0.085 * self.coarse))) if cliff else 26
        cols_s, cols_z, face, plat = [], [], [], []
        for side, rim, wat in ((-1, rl, wl), (1, rr_, wr)):
            S, Z, Fm, Pl = [], [], [], []
            q = E * np.linspace(1, 0, 110)[:-1] ** 2.1                        # the plateau, finer toward the rim
            S.append(rim[:, None] + side * q[None]); Z.append(np.full((len(t), len(q)), D))
            Fm.append(np.zeros(len(q))); Pl.append(np.ones(len(q)))
            u = np.linspace(0, 1, nf)[None]
            gap = np.maximum(0.3, side * (rim - wat))[:, None]
            if cliff:                                                          # a face, then fallen rock down to the water
                run = np.minimum(0.09 * D, gap * 0.35)
                zf = np.minimum(0.24 * D, (gap - run) * 0.75)
                S.append(rim[:, None] - side * run * u); Z.append(D + (zf - D) * u)
                Fm.append(np.minimum(1, np.minimum(u[0] * 9, (1 - u[0]) * 6))); Pl.append(np.zeros(nf))
                v = np.linspace(0, 1, 14)[None, 1:]
                S.append(rim[:, None] - side * (run + (gap - run) * v)); Z.append(zf * (1 - v) ** 1.15)
                Fm.append(np.full(13, 0.12)); Pl.append(np.zeros(13))
            else:                                                              # a worn earth bank: a lip, a slope, the strand
                S.append(rim[:, None] - side * gap * u)
                Z.append(np.broadcast_to(D * (1 - (0.5 * smooth(u * 2.4) + 0.5 * u ** 1.1)), (len(t), nf)))
                Fm.append(np.zeros(nf)); Pl.append(np.zeros(nf))
            v = np.linspace(0, 1, 16)[None, 1:]
            half = np.maximum(0.3, (wr - wl) / 2)[:, None]
            S.append(wat[:, None] - side * half * v); Z.append(np.broadcast_to(-b["bed"] * smooth(v * 1.8), (len(t), 15)))
            Fm.append(np.zeros(15)); Pl.append(np.zeros(15))
            S, Z = np.concatenate(S, 1), np.concatenate(Z, 1)
            Fm, Pl = np.concatenate(Fm), np.concatenate(Pl)
            if side > 0:
                S, Z, Fm, Pl = S[:, ::-1][:, 1:], Z[:, ::-1][:, 1:], Fm[::-1][1:], Pl[::-1][1:]
            cols_s.append(S); cols_z.append(Z); face.append(Fm); plat.append(Pl)
        self.nc0 = cols_s[0].shape[1]
        S, Z = np.concatenate(cols_s, 1), np.concatenate(cols_z, 1)
        Fm, Pl = np.concatenate(face)[None], np.concatenate(plat)[None]
        T = np.broadcast_to(t[:, None], S.shape)
        fd = fade[:, None]
        out = np.where(S < self.O, 1.0, -1.0)
        dn = 0.0
        if cliff:                                                              # buttresses, beds of rock with ledges, grain
            zz = Z + 0.09 * T + wsum(waves(rng, 1, 4, 4, 13, 0.24), T)                       # beds that dip a little, near straight
            saw = np.mod(zz / 1.25, 1.0)
            thin = np.mod(zz / 0.41 + 0.3 * wsum(waves(rng, 1, 3, 2, 7, 1.0), T), 1.0)
            rough = smooth(0.5 + wsum(waves(rng, 2, 5, 2.5, 8, 0.6), T, Z))                  # broken here, a quiet face there
            blk = np.round(2.2 * wsum(waves(rng, 2, 6, 0.9, 4.0, 0.6), T, Z * 0.45)) / 2.2    # blocks parted along upright joints
            fc = 0.85 + 0.15 * fd if self.id == "rope" else 0.25 + 0.75 * fd                   # (a masonry end wants a flat wall behind it)
            dn = fc * (0.36 * saw ** 1.5 + 0.1 * rough * thin ** 1.5 + 0.24 * blk + wsum(waves(rng, 2, 5, 2.5, 8, 0.25), T, Z)) + \
                (0.3 + 0.35 * rough) * (self.disp(T / 1.9, Z / 1.9) - 0.5)
        S = S + out * Fm * dn
        far = np.where(S < self.O, 1.0, 0.0)
        q = np.maximum(0, np.abs(S - self.O) - self.R)
        Z = Z + Pl * (fd * wsum(waves(rng, 2, 7, 1.3, 7, 0.07), S, T) * np.minimum(1, q * 2) + far * 0.05 * np.maximum(0, q - 1.5))
        Z = Z + (1 - Pl) * (1 - Fm) * wsum(waves(rng, 2, 6, 0.4, 2.2, 0.035), S, T)
        if cliff:                                                              # the turf rounds over both lips
            e = np.minimum(np.abs(S - rl[:, None]), np.abs(S - rr_[:, None]))
            Z = Z - Pl * 0.24 * np.exp(-(e / 0.28) ** 1.3)
            Z = Z - (1 - Pl) * 0.24 * smooth((Z - (D - 0.9)) / 0.9)                # and the face's top comes down to meet it
        dS, dZ, dT = np.gradient(S, axis=1), np.gradient(Z, axis=1), dt
        St, Zt = np.gradient(S, axis=0) / dT, np.gradient(Z, axis=0) / dT
        nz = np.abs(dS) / np.sqrt(dS ** 2 + dZ ** 2 + (dZ * St - dS * Zt) ** 2 + 1e-9)
        self.S, self.Z = S, Z
        pw = self.path(S)
        path = smooth(1.25 - np.abs(T - pw) / (self.dw * 0.92)) * Pl
        lip = np.minimum(np.abs(S - rl[:, None]), np.abs(S - rr_[:, None]))
        grass = smooth((nz - 0.55) / 0.3) * np.where(Pl > 0, 1.0, 0.62 if cliff else 0.75) * smooth((Z - 0.25) / 0.35) * (1 - path)
        grass = grass * (1 - 0.35 * np.exp(-lip / 0.3)) * (1 - 0.5 * Pl * smooth((wsum(waves(rng, 2, 6, 2.5, 9, 1.0), S, T) - 1.0) / 0.8))
        if cliff:                                                              # ledges' grass in patches, not a stripe a row
            g = grass
            for ax in (0, 0, 0, 1, 1):
                g = (np.roll(g, 1, ax) + g + np.roll(g, -1, ax)) / 3
            patch = smooth(0.35 + wsum(waves(rng, 2, 5, 1.2, 4, 0.6), T, Z))
            grass = np.where(Pl > 0, grass, g * 1.25 * patch)
        soil = np.maximum(path * 0.95, np.where(Pl > 0, 1.0, 0.0 if cliff else 0.85))
        soil = np.maximum(soil, 0.7 * np.exp(-lip / 0.35))
        grav = np.where(Pl > 0, 0.0, smooth((0.5 - Z) / 0.35) * 0.95)
        if cliff:
            grav = np.maximum(grav, (1 - Fm) * (1 - Pl) * 0.75)
        damp = 1 - 0.42 * smooth((0.28 - Z) / 0.25)
        self.w = np.stack([grass, soil, grav, damp], -1)
        self.path_w = path

    def path(self, s):
        """The track's middle line (t) at s: straight over the bridge, wandering off beyond it."""
        if not hasattr(self, "_pw"):
            self._pw = waves(np.random.default_rng(len(self.id) * 7 + 3), 1, 3, 9, 22, 1.1)
        s = np.asarray(s, float)
        return smooth((np.abs(s) - self.R - 1.5) / 6) * wsum(self._pw, s)

    def gz(self, s, t):
        """The land's height at (s, t)."""
        i = int(np.clip(round((t - self.t[0]) / (self.t[1] - self.t[0])), 0, len(self.t) - 1))
        o = np.argsort(self.S[i])
        return float(np.interp(s, self.S[i][o], self.Z[i][o]))

    def face_at(self, t, z):
        """s of the far face at (t, z)."""
        i = int(np.clip(round((t - self.t[0]) / (self.t[1] - self.t[0])), 0, len(self.t) - 1))
        Z, S = self.Z[i, :self.nc0], self.S[i, :self.nc0]
        ok = S > self.rl[i] - 0.02
        k = np.argmin(np.abs(Z[ok] - z))
        return float(S[ok][k])

    # ------------------------------------------------------------------------------------------------ dressing
    def seen(self, s, t, m=0.6):
        """Whether (s, t) on the rim's level lies in the picture (m metres past its edge allowed)."""
        x, y = self.screen(s, t, self.gz(s, t))
        w, h = self.b["size"]
        return -m * PX_X < x < w + m * PX_X and -m * PX_X < y < h + 2 * m * PX_X

    def screen(self, s, t, z):
        """Pixel at 1:1 of a local point."""
        k = math.sqrt(0.5)
        X, Y = ((s - t) * k, -(s + t) * k) if self.b["axis"] == "x" else ((t - s) * k, -(s + t) * k)
        ax, ay = self.anchor()
        return ax + X * PX_X, ay - (Y * math.sin(ELEV) + z * math.cos(ELEV)) * PX_X

    def anchor(self):
        k = math.sqrt(0.5)
        s, z = self.b["aim"]
        X, Y = (s * k, -s * k) if self.b["axis"] == "x" else (-s * k, -s * k)
        w, h = self.b["size"]
        return w / 2 - X * PX_X, h / 2 + (Y * math.sin(ELEV) + z * math.cos(ELEV)) * PX_X

    def dress(self):
        b, rng, D, E = self.b, self.rng, self.D, self.ext
        cliff = b["wall"] == "cliff"
        clear = self.dw + 0.7
        if cliff:                                                              # scanned rock down the far face, course on course
            for _ in range(int(D * 2 * E * 0.085)):                             # groups of broken stone; the rest is whole face
                t0, z0 = rng.uniform(-E, E), D * rng.uniform(0.0, 0.92) ** 1.35
                big = rng.uniform(0.9, 2.3) * (1.3 - 0.6 * z0 / D)
                for j in range(int(rng.integers(1, 5))):
                    k = big * (1.0 if j == 0 else rng.uniform(0.22, 0.55))
                    t, z = t0 + (0 if j == 0 else rng.normal(0, 0.8 * big)), z0 - (0 if j == 0 else rng.uniform(-0.1, 0.9) * big)
                    if z < 0 or (abs(t) < clear + 0.5 * k and z > D - 2.6) or z + 0.45 * k > D:
                        continue
                    s = self.face_at(t, z)
                    self.rocks.append(("scan_boulder_01_0", (s - 0.62 * k, t, z - 0.5 * k), k, rng.uniform(0, 6.3), (rng.normal(0, 0.9), rng.normal(0, 0.9))))
            for _ in range(int(E * 5)):                                        # and fallen at its foot
                t = rng.uniform(-E, E)
                s = rng.uniform(self.O - self.W - 1.2, self.O - self.W + 0.7)
                k = rng.uniform(0.2, 0.75) ** 1.3
                self.rocks.append(("scan_boulder_01_0", (s, t, self.gz(s, t) - 0.3 * k), k, rng.uniform(0, 6.3), (rng.normal(0, 0.4), rng.normal(0, 0.4))))
                if -0.6 * k < self.gz(s, t) < 0:
                    self.wakes.append((s, t, 0.8 * k))
            for side in (-1, 1):                                               # stones breaking both rims' lines
                for _ in range(int(E * 0.9)):
                    t = rng.uniform(-E, E)
                    if abs(t) < clear + 0.6:
                        continue
                    i = int((t - self.t[0]) / (self.t[1] - self.t[0]))
                    s = (self.rl if side < 0 else self.rr)[min(i, len(self.t) - 1)] + side * rng.uniform(-0.1, 0.5)
                    k = rng.uniform(0.25, 0.8)
                    self.rocks.append(("scan_boulder_01_0", (s, t, D - 0.62 * k), k, rng.uniform(0, 6.3), (rng.normal(0, 0.3), rng.normal(0, 0.3))))
        for _ in range(int(E * (1.5 if cliff else 1.3) * (1 + b["water"] / 8))):              # stones in the water
            t, s = rng.uniform(-E, E), self.O + self.W * rng.choice([-1, 1]) * (1 - abs(rng.normal(0, 0.22)))
            k = rng.uniform(0.14, 0.42) * (1.5 if cliff else 1.0)
            if abs(t) < self.dw + 0.4 and self.id not in ("rope",):
                continue
            zb = self.gz(s, t)
            self.rocks.append(("scan_boulder_01_0", (s, t, zb - 0.2 * k), k, rng.uniform(0, 6.3), (rng.normal(0, 0.2), rng.normal(0, 0.2))))
            if zb < 0.02 and zb + 0.7 * k > 0.05:
                self.wakes.append((s, t, 0.85 * k))
        for _ in range(int(E * 16)):                                           # pebbles on the strand
            t, side = rng.uniform(-E, E), rng.choice([-1, 1])
            s = self.O + side * (self.W + rng.normal(0.15, 0.35))
            k = rng.uniform(0.25, 0.9)
            self.rocks.append(("scan_rock_07_0", (s, t, self.gz(s, t) - 0.03), k, rng.uniform(0, 6.3), (0, 0)))
        bushes = ["plant_searsia_lucida_%s" % c for c in "abcdef"]
        low = ["plant_searsia_lucida_%s" % c for c in "defg"]
        ferns = ["plant_fern_02_%s" % c for c in "abcd"]
        for _ in range(int(E * E * 1.0)):                                     # the plateau: clumps, never on the track
            s, t = rng.uniform(-E, E), rng.uniform(-E, E)
            if -self.R - 0.1 < s < self.R + 0.1 or not self.seen(s, t, 2.0):
                continue
            off = abs(t - float(self.path(s)))
            clump = math.sin(s * 0.55 + 1.3 * math.sin(t * 0.3)) + math.sin(t * 0.47 + 2)
            if off < self.dw + 0.8 or clump < 0.1 or (off < self.dw + 2.2 and s > 0):
                continue
            v = bushes[rng.integers(6)] if rng.random() < 0.42 and off > self.dw + 1.6 else (low[rng.integers(4)] if rng.random() < 0.5 else ferns[rng.integers(4)])
            self.plants.append((v, (s, t, self.gz(s, t) - 0.03), rng.uniform(0.75, 1.12), rng.uniform(0, 6.3)))
        for _ in range(int(E * (7 if cliff else 11))):                         # the banks and the face's ledges
            t = rng.uniform(-E, E)
            if abs(t) < clear + 0.3:
                continue
            if cliff:
                z = D * rng.uniform(0.12, 0.99)
                s = self.face_at(t, z) + 0.28
                v = (ferns + low)[rng.integers(8)] if rng.random() < 0.85 else bushes[rng.integers(3, 6)]
            else:
                side = rng.choice([-1, 1])
                s = self.O + side * (self.W + rng.uniform(0.35, max(0.5, self.R - self.W)))
                z = self.gz(s, t)
                v = ferns[rng.integers(4)] if rng.random() < 0.7 else low[rng.integers(4)]
                if z < 0.2:
                    continue
            self.plants.append((v, (s, t, z - 0.05), rng.uniform(0.7, 1.1), rng.uniform(0, 6.3)))
        spots = []                                                             # grass: along the lips, the track, in drifts
        for _ in range(int(E * 260)):
            r = rng.random()
            t = rng.uniform(-E, E)
            if r < 0.4:
                i = min(len(self.t) - 1, int((t - self.t[0]) / (self.t[1] - self.t[0])))
                side = rng.choice([-1, 1])
                s = (self.rl if side < 0 else self.rr)[i] + side * abs(rng.normal(-0.05, 0.25))
                if abs(t) < self.dw:
                    continue
            else:
                s = rng.choice([-1, 1]) * (self.R + rng.uniform(0, E - self.R))
                if r < 0.65:
                    t = float(self.path(s)) + rng.choice([-1, 1]) * (self.dw * 0.95 + abs(rng.normal(0, 0.35)))
                elif math.sin(s * 0.9 + 2) + math.sin(t * 0.8 + math.sin(s)) < 0.1 or abs(t - float(self.path(s))) < self.dw:
                    continue
            if self.seen(s, t):
                spots.append((s, t, self.gz(s, t)))
        self.tufts(np.array(spots))
        if not cliff:                                                          # rushes at the water's edge, in clumps
            sp = []
            for _ in range(int(E * 90)):
                t, side = rng.uniform(-E, E), rng.choice([-1, 1])
                if abs(t) < self.dw + 0.5 or math.sin(t * 1.1 * side + side) + math.sin(t * 0.37 + 1) < 0.55:
                    continue
                s = self.O + side * (self.W + rng.normal(0.02, 0.16))
                if self.seen(s, t):
                    sp.append((s, t, max(-0.1, self.gz(s, t))))
            self.tufts(np.array(sp), (0.3, 0.72), 0.075)

    def tufts(self, p, tall=(0.05, 0.17), lean=0.05):
        """Clumps of grass blades at local points p (n, 3), all at once."""
        rng, m = self.rng, 8
        q = np.repeat(self.P(p[:, 0], p[:, 1], p[:, 2]), m, 0)
        n = len(q)
        q[:, :2] += rng.normal(0, 0.045, (n, 2))
        q[:, 2] -= 0.01
        a = rng.uniform(0, math.pi, n)
        side = np.stack([np.cos(a), np.sin(a), 0 * a], 1) * 0.011
        tip = q + np.stack([rng.normal(0, lean, n), rng.normal(0, lean, n), rng.uniform(*tall, n)], 1)
        V = np.stack([q - side, q + side, tip], 1).reshape(-1, 3)
        g = np.array([0.15, 0.185, 0.07]) * rng.uniform(0.6, 1.3, (n, 1))
        dry = rng.random(n) < 0.14
        g[dry] = np.array([0.3, 0.26, 0.14]) * rng.uniform(0.7, 1.1, (int(dry.sum()), 1))
        C = np.concatenate([np.stack([g * 0.6, g * 0.6, g * 1.1], 1).reshape(-1, 3), np.zeros((3 * n, 1))], 1)
        self.parts.add("tufts", V, np.arange(3 * n).reshape(-1, 3).tolist(), "plant", tint=C)

    # ------------------------------------------------------------------------------------------------ masonry
    def mtint(self, base, moss=None):
        """A stone's colour at its vertices: mottled, dark and weedy at the water, moss in its low and shaded parts."""
        rng = self.rng
        ws = waves(rng, 3, 4, 0.2, 1.2, 1.0)
        moss = rng.random() < 0.55 if moss is None else moss
        if not hasattr(self, "streak"):
            self.streak = waves(np.random.default_rng(11), 1, 9, 0.25, 2.2, 1.0)
        off = rng.uniform(-0.1, 0.12)

        def col(V):
            T = np.tile(np.array(list(base[:3]) + [0.0], float), (len(V), 1))
            g = wsum(ws, V[:, 0], V[:, 1], V[:, 2])
            T[:, :3] *= (1 + 0.09 * g)[:, None]
            if moss:
                k = 0.62 * smooth((g - 0.15) / 0.7)
                T[:, :3] = T[:, :3] * (1 - k[:, None]) + np.array([0.33, 0.37, 0.17]) * k[:, None]
            run = smooth((wsum(self.streak, V[:, 0] + 0.6 * V[:, 1]) - 0.5) / 0.9)      # rain's dark streaks down the face
            T[:, :3] *= (1 - 0.42 * run)[:, None]
            low = 1 - smooth((V[:, 2] - 0.5 - 2 * off) / 1.1)                             # green damp over the water
            T[:, :3] = T[:, :3] * (1 - 0.4 * low[:, None]) + np.array([0.24, 0.27, 0.13]) * 0.4 * low[:, None]
            wet = 1 - smooth((V[:, 2] - 0.3 - off) / 0.3)
            weed = 1 - smooth((V[:, 2] - 0.08 - off * 0.5) / 0.12)
            T[:, :3] *= (1 - 0.5 * wet)[:, None]
            T[:, :3] = T[:, :3] * (1 - 0.6 * weed[:, None]) + np.array([0.09, 0.1, 0.04]) * 0.6 * weed[:, None]
            T[:, 3] = 0.5 * wet
            return T
        return col

    def courses(self, o, a_dir, n_dir, a0, a1, zb, zt, off=None, skip=None, hs=(0.15, 0.4), ls=(0.24, 1.05), depth=0.3, step=0.13):
        """Coursed stones on a face: from o (local) along a_dir from a0(z) to a1(z), its outward normal n_dir, from zb up
        to zt(a); off(z): how far the face stands out (a batter); skip(a, b, z0, z1): the stretches of a..b that stand."""
        rng = self.rng
        fn = lambda v: v if callable(v) else (lambda *_: v)
        a0, a1, zt, off = fn(a0), fn(a1), fn(zt), fn(off or 0.0)
        z, top = zb, max(zt(a0(zb) + (a1(zb) - a0(zb)) * f) for f in np.linspace(0, 1, 15))
        while z < top - 0.03:
            h = rng.uniform(*hs)
            z1 = z + h
            if top - z1 < hs[0] * 0.6:
                z1 = top
            zm = (z + z1) / 2
            A, B = a0(zm), a1(zm)
            a = A
            while a < B - 0.04:
                ln = rng.uniform(*ls)
                b_ = B if B - a - ln < ls[0] * 0.6 else a + ln
                for p, q in (skip(a, b_, z, z1) if skip else [(a, b_)]):
                    if q - p < 0.07 or zt((p + q) / 2) < z + 0.05:
                        continue
                    j0, j1 = rng.uniform(-0.012, 0.012, 2)
                    hi = (lambda f, p=p, q=q, z1=z1, j1=j1: min(z1 - 0.012 + j1, zt(p + (q - p) * f)))
                    base = quarry(rng)
                    rr.block(self.parts, rng, "stone", o + n_dir * (off(zm) + rng.uniform(-0.02, 0.025)), a_dir, n_dir, UP, p + 0.008, q - 0.008, -depth, 0.0,
                             z + 0.004 + j0, hi, self.mtint(base), mat="stone", chamf=0.035, chip=0.05, rough=0.006,
                             bulge={0: 0.035}, ends=0.02, step=step, mixw=rng.uniform(0, 1), cracks=(0,) if rng.random() < 0.1 else ())
                a = b_
            z = z1

    def arch(self, c, half, rise, zs, w, ring=0.42, n=None, keep=None):
        """An arch's ring of wedge stones over s c - half..c + half, springing at zs, w m either side of the middle.
        Returns the opening's edge for the courses round it: open(z) -> half the width to leave out, and its radius."""
        rng = self.rng
        R = (half ** 2 + rise ** 2) / (2 * rise)
        zc = zs + rise - R
        ph = math.asin(min(1.0, half / R)) if rise <= half else math.pi - math.asin(half / R)
        n = n or max(9, int(2 * ph * (R + ring / 2) / 0.3))
        for k in range(n):
            a = -ph + 2 * ph * (k + 0.5) / n
            if keep and not keep(c + (R + ring / 2) * math.sin(a), a):
                continue
            rad = self.sd * math.sin(a) + UP * math.cos(a)
            tan = self.sd * math.cos(a) - UP * math.sin(a)
            wd = 2 * ph * (R + ring * 0.6) / n
            cuts = [-w] + sorted(rng.uniform(-w * 0.6, w * 0.6, 2)) + [w]
            for i, (p, q) in enumerate(zip(cuts[:-1], cuts[1:])):
                if q - p < 0.1:
                    continue
                tn = quarry(rng)
                tn[:3] = [v * 1.08 for v in tn[:3]]
                if q == w:                                                      # (T179: the down-screen face's own)
                    self.face.append(len(self.parts.list))
                rr.block(self.parts, rng, "voussoir", self.P(c, 0, zc), self.td, rad, tan, p, q + (0.035 if i == 2 else 0), R + rng.uniform(-0.015, 0.015),
                         R + ring + rng.uniform(-0.03, 0.05), -wd / 2 + 0.008, wd / 2 - 0.008, self.mtint(tn), mat="stone",
                         chamf=0.03, chip=0.045, rough=0.005, ends=0.025, step=0.2, mixw=rng.uniform(0, 1))

        def opening(z):
            if z < zs:
                return half
            r = R + ring * 0.75
            return math.sqrt(max(0.0, r * r - (z - zc) ** 2)) if z - zc < r else 0.0
        return opening

    def leave(self, arches, keep=None):
        """courses()' skip for a face with arches [(c, opening)] cut out of it (and, keep(s, z), a broken part)."""
        def skip(a, b, z0, z1):
            segs = [(a, b)]
            for c, op in arches:
                hw = op((z0 + z1) / 2)
                new = []
                for p, q in segs:
                    if hw <= 0 or q <= c - hw or p >= c + hw:
                        new.append((p, q))
                        continue
                    if p < c - hw:
                        new.append((p, c - hw))
                    if q > c + hw:
                        new.append((c + hw, q))
                segs = new
            return [g for g in segs if keep is None or keep((g[0] + g[1]) / 2, (z0 + z1) / 2)]
        return skip

    def core(self, s0, s1, w, deck, arches, low, keep=None):
        """The bridge's rubble heart, just behind its faces: what shows in the joints and closes the arches."""
        V, F = [], []
        ss = np.arange(s0, s1 + 0.05, 0.1)
        for a, b in zip(ss[:-1], ss[1:]):
            m = (a + b) / 2
            zl = low(m)
            for c, op in arches:
                if abs(m - c) < op(-99) + 0.14:                  # (kept 0.14 m behind the opening's stones)
                    z = np.linspace(deck(m), low(m), 90)
                    hit = [q for q in z if op(q) + (0.14 if op(q) > 0 else 0) > abs(m - c)]
                    if hit:
                        zl = max(zl, hit[0])
            zh = deck(m) - 0.06
            if keep:
                zs = [q for q in np.linspace(zl, zh, 40) if keep(m, q)]
                if not zs:
                    continue
                zl, zh = zs[0], zs[-1]
            if zh - zl < 0.03:
                continue
            i = len(V)
            V += [self.P(x, y, z) for x in (a, b) for y in (-w, w) for z in (zl, zh)]
            F += [[i + q for q in f] for f in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3))]
        V = np.array(V)
        self.parts.add("core", V, F, "stone", tint=np.tile([0.5, 0.46, 0.4, 0.0], (len(V), 1)))

    def parapet(self, s0, s1, t, deck, h=0.75, th=0.3, keep=None, rows=2):
        """A parapet along the deck's edge at t: courses that follow the deck, a worn coping, a gap where stones have gone."""
        rng = self.rng
        cop = 0.17
        zs = np.linspace(-0.12, h - cop, rows + 1)
        for r in range(rows + 1):
            z0, z1 = (zs[r], zs[r + 1]) if r < rows else (h - cop, h)
            s = s0
            while s < s1 - 0.05:
                ln = rng.uniform(0.25, 0.95) if r < rows else rng.uniform(0.38, 1.5)
                e = s1 if s1 - s - ln < 0.3 else s + ln
                if keep is None or keep((s + e) / 2, z1):
                    j, j1 = (rng.uniform(-0.07, 0.03), rng.uniform(-0.05, 0.05)) if r == rows else (rng.uniform(-0.02, 0.02), 0.0)
                    wide = rng.uniform(0.0, 0.075) if r == rows else 0.0
                    lo = (lambda f, s=s, e=e, z0=z0: deck(s + (e - s) * f) + z0 - 0.03)
                    hi = (lambda f, s=s, e=e, z1=z1, j=j, j1=j1: deck(s + (e - s) * f) + z1 + j + j1 * f - 0.01)
                    tn = quarry(rng)
                    if r == rows:
                        tn[:3] = [v * 1.1 for v in tn[:3]]
                    rr.block(self.parts, rng, "parapet", self.P(0, t + rng.uniform(-0.03, 0.03), 0), self.sd, self.td, UP, s + 0.006, e - 0.006,
                             -th / 2 - wide, th / 2 + wide, lo, hi, self.mtint(tn), mat="stone", chamf=0.05 if r == rows else 0.03, chip=0.12 if r == rows else 0.06,
                             rough=0.006, bulge={0: 0.02, 2: 0.02}, ends=0.025, step=0.12, mixw=rng.uniform(0, 1))
                s = e

    def deck_sheet(self, s0, s1, w, deck, cobble=0.0, keep=None, name="deck"):
        """The road over a stone bridge: worn earth and set stones, dished along the ruts, grass at its edges."""
        ns, nt = int((s1 - s0) / 0.07) + 2, int(2 * w / 0.07) + 2
        s, t = np.meshgrid(np.linspace(s0, s1, ns), np.linspace(-w, w, nt), indexing="ij")
        end = smooth(np.minimum(s - s0, s1 - s) / 1.3)
        z = np.array([deck(x) for x in s[:, 0]])[:, None] - 0.16 * (1 - end) ** 2 + wsum(waves(self.rng, 2, 5, 0.3, 1.6, 0.012), s, t) - 0.03 * np.cos(t / w * 2.4 * math.pi) ** 2
        if "look" in self.b:                                                    # T179: the set stones run out into the road ragged, not along a line
            up = np.array([deck(x) for x in s[:, 0]])[:, None] - self.D - 0.03
            z = self.D + road_end(up, end) + wsum(waves(self.rng, 2, 5, 0.3, 1.6, 0.012), s, t) + (1 - end) * wsum(waves(self.rng, 2, 6, 0.6, 2.4, 0.04), s, t)
        F = rr.grid_faces(ns, nt)
        if keep:
            F = [f for f in F if keep(float(s.ravel()[f[0]]), 99)]
        edge = smooth((np.abs(t) - w + 0.5) / 0.4)
        W = np.stack([0.62 * edge, np.full(s.shape, 0.9), 0 * s, np.full(s.shape, 1.0)], -1)
        self.sheets.append((name, self.P(s, t, z).reshape(-1, 3), F, W.reshape(-1, 4), (cobble * smooth(end * 1.5 - 0.25 + 0.35 * wsum(waves(self.rng, 2, 5, 0.3, 1.2, 1.0), s, t))).ravel()))

    # ------------------------------------------------------------------------------------------------ timber
    def tn(self, k=1.0):
        return [v * k * 2.3 * self.rng.uniform(0.8, 1.15) for v in (0.55, 0.555, 0.53)] + [0.0]      # (weathered: silver-brown)

    def beam(self, p0, p1, w, h, k=1.4, sag=0.0, name="beam", chamf=0.03, over=None):
        """A squared timber from p0 to p1 (local points on its bottom's middle), w wide and h high."""
        p0, p1 = np.asarray(p0, float), np.asarray(p1, float)
        d = p1 - p0
        ln = float(np.linalg.norm(d))
        d /= ln
        side = np.cross(UP, d) if abs(d[2]) < 0.95 else self.sd
        side /= np.linalg.norm(side)
        up = np.cross(d, side)
        rr.block(self.parts, self.rng, name, p0, d, side, up, 0, ln, -w / 2, w / 2, 0, h, self.wood(self.tn(k)), chamf=chamf, chip=0.03, rough=0.005,
                 sag=sag, cracks=tuple(self.rng.choice(4, 2, replace=False)), ends=0.03, step=0.12)

    def wood(self, tint):
        """A timber's colour: wet and green at the water, silvered above."""
        off = self.rng.uniform(-0.06, 0.1)

        def col(V):
            T = np.tile(np.array(list(tint[:3]) + [0.0], float), (len(V), 1))
            wet = 1 - smooth((V[:, 2] - 0.25 - off) / 0.25)
            T[:, :3] *= (1 - 0.55 * wet)[:, None]
            mo = 1 - smooth((V[:, 2] - 0.55 - 2 * off) / 0.35)
            T[:, :3] = T[:, :3] * (1 - 0.55 * mo[:, None]) + np.array([0.3, 0.4, 0.12]) * 0.55 * mo[:, None]
            T[:, 3] = 0.7 * wet
            return T
        return col

    def planks(self, s0, s1, deck, w, k=2.0, gone=0.0, wmin=0.17, wmax=0.27, slope=None, zone=None, split=False):
        """Split planks laid across from s0 to s1, their tops on deck(s); a few cracked, some gone."""
        rng, s = self.rng, s0
        while s < s1:
            pw = rng.uniform(wmin, wmax)
            m = s + pw / 2
            if not (rng.random() < gone and (zone is None or zone[0] < m < zone[1])):
                g = (deck(m + 0.05) - deck(m - 0.05)) / 0.1
                d = np.array([1.0, 0, g]) / math.hypot(1, g)
                up = np.array([-g, 0, 1.0]) / math.hypot(1, g)
                jit, sk = rng.normal(0, 0.05), rng.normal(0, 0.022)
                th = 0.1 if split else 0.05
                tone = rng.uniform(1.5, 1.9) if rng.random() < 0.06 else rng.uniform(0.62, 1.15)      # a few newer boards
                ax = self.td + d * sk
                ax /= np.linalg.norm(ax)
                rr.block(self.parts, rng, "plank", self.P(m, 0, deck(m) - th + rng.uniform(-0.012, 0.014)), ax, d, up, -w + jit - rng.uniform(-0.09, 0.05), w + jit + rng.uniform(-0.09, 0.05),
                         -pw / 2 + 0.008, pw / 2 - 0.008, 0, th, self.wood(self.tn(1.45 * k * tone)), chamf=[0.01, 0.05, 0.05, 0.01] if split else 0.012, chip=0.045, rough=0.005,
                         sag=rng.uniform(-0.01, 0.018), cracks=(1,) if rng.random() < 0.45 else (), ends=0.03, step=0.16)
            s += pw

    def trunk(self, p0, p1, r0, r1, sag=0.0):
        """A felled tree in its bark from p0 to p1, its two sawn ends pale."""
        rng, n, m = self.rng, 40, 14
        f = np.linspace(0, 1, n)
        bend = waves(rng, 1, 3, 1.5, 6, 0.035)
        L = float(np.linalg.norm(p1 - p0))
        P = p0 + (p1 - p0) * f[:, None]
        P[:, 2] += wsum(bend, f * L) - sag * 4 * f * (1 - f)
        V, F, uv = rr.tube_mesh(P, r0 + (r1 - r0) * f + 0.012 * wsum(waves(rng, 1, 3, 0.4, 1.4, 1.0), f * L), m)
        ax = np.repeat(P, m, 0)
        ws = waves(rng, 3, 5, 0.1, 0.5, 0.07)
        k = wsum(ws, V[:, 0], V[:, 1], V[:, 2])
        up = (V - ax)[:, 2] / np.maximum(np.linalg.norm(V - ax, axis=1), 1e-6)
        if "look" in self.b:                                                    # T178 (the art lead): no even swelling like joints: a few knots,
            own = np.random.default_rng([self.b["look"], int(abs(p0 @ [131, 977, 13]) * 100)])      # wherever they come
            along, k = np.repeat(f, m) * L, 0.45 * k
            for at in own.uniform(0.04, 0.96, 4) * L:
                k = k + own.uniform(0.05, 0.13) * np.exp(-((along - at) / own.uniform(0.05, 0.11)) ** 2) * np.clip(((V - ax) @ own.normal(0, 1, 3)) / r0, 0, 1)
        V = ax + (V - ax) * (1 + k)[:, None]
        T = self.mtint([1.5, 1.45, 1.35], True)(V)
        if "look" in self.b:                                                    # its top as dark as its sides (bleached, it made a flat board with a pale lip)
            T[:, :3] *= (1 - (0.5 if self.b["axis"] == "y" else 0.35) * smooth((up - 0.05) / 0.7))[:, None]
        self.parts.add("trunk", V, F, "bark", uv=uv * np.array([3.0, 1.6]), tint=T)
        for i, q in ((0, 0), (n - 1, 1)):
            c = V[i * m:(i + 1) * m]
            C = np.concatenate([c, c.mean(0)[None]])
            self.parts.add("sawn", C, [[k, (k + 1) % m, m] if q else [(k + 1) % m, k, m] for k in range(m)], "wood",
                           uv=C[:, :2] * 0.5, tint=np.array([[1.5, 1.35, 1.05, 0]] * m + [[2.3, 2.0, 1.5, 0]]))

    def post(self, s, t, z0, z1, w=0.14, k=1.1, lean=(0, 0), name="post"):
        top = self.P(lean[0], lean[1], 0.0)
        self.beam_up(self.P(s, t, z0), self.P(s, t, z1) + top, w, k, name)

    def beam_up(self, p0, p1, w, k, name="post"):
        d = p1 - p0
        ln = float(np.linalg.norm(d))
        d = d / ln
        e1 = self.sd - d * np.dot(self.sd, d)
        e1 /= np.linalg.norm(e1)
        rr.block(self.parts, self.rng, name, p0, d, e1, np.cross(d, e1), 0, ln, -w / 2, w / 2, -w / 2, w / 2, self.wood(self.tn(k)), chamf=w * 0.22,
                 chip=0.025, rough=0.005, cracks=(0, 1), ends=0.025, step=0.12)

    def rope(self, pts, r=0.02, k=1.0, name="rope"):
        V, F, uv = rr.tube_mesh(np.asarray(pts), np.full(len(pts), r), 6)
        c = np.array([0.23, 0.19, 0.125]) * k * self.rng.uniform(0.85, 1.1)
        self.parts.add(name, V, F, "plant", uv=uv, tint=np.tile(list(c) + [0.0], (len(V), 1)))

    def rail(self, p0, p1, r=0.045, k=1.7, sag=0.02):
        rr.pole(self.parts, self.rng, np.asarray(p0, float), np.asarray(p1, float), r, self.tn(k), sides=7, sag=sag)

    # ------------------------------------------------------------------------------------------------ the bridges
    def build(self):
        self.sheets = []
        getattr(self, "b_" + self.id)()

    def slab(self, c, d, half_l, half_w, th, tilt=0.0, k=1.0):
        """A big unhewn slab: its top's middle at c, long along d."""
        rng = self.rng
        d = d + UP * tilt
        d /= np.linalg.norm(d)
        e = np.cross(UP, d)
        e /= np.linalg.norm(e)
        up = np.cross(d, e)
        base = [v * k * c for v, c in zip(quarry(rng)[:3], (0.86, 1.06, 1.36))]       # (the scan's photo is brown: to grey)
        ws = waves(rng, 1, 3, 0.7, 2.4, 0.05)
        rr.block(self.parts, rng, "slab", np.asarray(c, float), d, e, up, -half_l, half_l, -half_w, half_w, lambda f: -th + float(wsum(ws, f * 3)) * 0.6,
                 lambda f: float(wsum(ws, f * 2 + 9)) * 0.4, self.mtint(base, True), mat="slab", chamf=[0.015, 0.025, 0.025, 0.015], chip=0.09, rough=0.004,
                 bulge={0: rng.uniform(-0.05, 0.07), 2: rng.uniform(-0.05, 0.07)}, ends=0.03, step=0.08, mixw=rng.uniform(0, 1), cracks=(), chips_m=5)
        V = self.parts.list[-1][1]
        V += np.stack([wsum(waves(rng, 3, 7, 0.18, 0.9, a), V[:, 0], V[:, 1], V[:, 2]) for a in (0.022, 0.022, 0.009)], 1)

    def b_clapper(self):
        rng, D = self.rng, self.D
        top, e = D + 0.2, self.dw - U                                           # e: what a deck 3 tiles wide has over the concept's 2, each side
        for s in (-0.98, 0.98):                                                 # two piers of stacked slabs, nose to the stream
            z, n = -self.b["bed"] - 0.05, 0
            while z < top - 0.27:
                th = min(rng.uniform(0.17, 0.27), top - 0.24 - z)
                if e > 0:                                                       # (two stones to a course, their joint never over the last one's)
                    hl, j = 1.32 + e - 0.05 * n + rng.uniform(-0.06, 0.06), (0.35 if n % 2 else -0.4) + rng.uniform(-0.2, 0.2)
                    for a, c in ((-hl, j - 0.01), (j + 0.01, hl)):
                        self.slab(self.P(s + rng.normal(0, 0.035), (a + c) / 2, z + th), self.td, (c - a) / 2, 0.36 - 0.02 * n + rng.uniform(-0.03, 0.03), th, rng.normal(0, 0.012), 0.8)
                    z, n = z + th, n + 1
                    continue
                self.slab(self.P(s + rng.normal(0, 0.035), rng.normal(0, 0.05), z + th), self.td, 1.32 - 0.05 * n + rng.uniform(-0.06, 0.06),
                          0.36 - 0.02 * n, th, rng.normal(0, 0.012), 0.8)
                z, n = z + th, n + 1
            self.wakes += [(s, t, 0.42) for t in np.arange(-1.3, 1.4, 0.3)]
        edges = [-2.95, -0.98, 0.98, 2.95]
        turn = -1 if self.b.get("look", 0) else 1                               # T178: a second look is laid the other way round
        for i in range(3):                                                      # three spans, two slabs abreast
            for t, hw in (((-0.34, 0.7), (0.72, 0.3)), ((0.02, 0.98),), ((-0.6, 0.42), (0.4, 0.55)))[i] if e == 0 else (       # none alike: split ones, one whole
                    ((-0.8, 0.7), (0.71, 0.76)), ((-0.5, 1.0), (1.02, 0.48)), ((-1.07, 0.42), (-0.04, 0.57), (1.03, 0.45)))[i]:
                a, b_ = edges[i], edges[i + 1]
                self.slab(self.P(turn * (a + b_) / 2, turn * t, top - 0.05 * (i != 1) + rng.uniform(-0.03, 0.03)), self.sd + self.td * rng.normal(0, 0.03), (b_ - a) / 2 + rng.uniform(-0.05, 0.05), hw,
                          rng.uniform(0.17, 0.25), rng.normal(0, 0.014), rng.uniform(0.75, 1.05))
        for side in (-1, 1):                                                    # stones bedded in the banks, and flags on the way
            for t in (-0.6, 0.55) if e == 0 else (-1.05, 0.02, 1.08):
                self.slab(self.P(side * 2.75, t, D - 0.02), self.td, 0.62 if e == 0 else 0.55, 0.42, 0.45, 0, 0.8)
            if "look" in self.b:                                                # T178 (the Joiner): bedded askew, big and small, no file of tiles
                own = np.random.default_rng([self.b["look"], side + 1, self.b["axis"] == "x", 3])
                s, sizes = 3.3, own.permutation([0.6, 0.24, 0.42, 0.17, 0.3])
                for k in range(own.integers(4, 6)):
                    q, a = sizes[k], own.uniform(-0.75, 0.75)
                    self.slab(self.P(side * (s + q * 0.5), (1 if k % 2 else -1) * own.uniform(0.0, 0.8 + 0.7 * e), D + self.b["flag"] - 0.014 * k),
                              self.td * math.cos(a) + self.sd * math.sin(a), q, q * own.uniform(0.5, 0.9), 0.12, 0, own.uniform(0.7, 0.95))
                    s += q * 0.9 + own.uniform(0.05, 0.4)
                continue
            for k in range(5):
                self.slab(self.P(side * (3.4 + 0.62 * k + rng.uniform(-0.1, 0.1)), rng.uniform(-0.45, 0.45), D + self.b.get("flag", 0.045) - 0.012 * k), self.td, rng.uniform(0.25, 0.65), rng.uniform(0.17, 0.31), 0.12, 0, rng.uniform(0.7, 0.95))
        self.top = lambda s: top if abs(s) < 2.95 else D + 0.03

    def b_logs(self):
        rng, D, L = self.rng, self.D, self.R + self.b.get("over", 0.95)
        e = self.dw - U                                                         # (as the clapper's)
        dk = lambda s: D + 0.33 - 0.05 * (1 - (s / L) ** 2)
        for side in (-1, 1):                                                    # log cribs in both banks
            for j, z in enumerate((-0.33, -0.06)):
                self.trunk(self.P(side * (self.R - 0.28 + 0.2 * j), -1.6 - e, D + z), self.P(side * (self.R - 0.28 + 0.2 * j), 1.65 + e, D + z), 0.15, 0.13)
            for t in (-1.2 - e, 1.2 + e):
                self.post(side * (self.R - 0.5), t, D - 1.1, D + 0.1, 0.17, 1.0)
        for t, r0, r1 in ((-1.03, 0.2, 0.16), (0.0, 0.17, 0.2), (1.05, 0.17, 0.22)) if e == 0 else (
                (-1.03 - e, 0.2, 0.17), (-0.5, 0.17, 0.2), (0.55, 0.19, 0.16), (1.05 + e, 0.18, 0.23)):      # three trees (four, wide) laid across, bark on, the outer two bare of deck
            self.trunk(self.P(-L - rng.uniform(0.1, 0.5), t, D + 0.1), self.P(L + rng.uniform(0.1, 0.5), t * 0.98, D + 0.1), r0, r1, 0.06)
        so = self.O
        for t in (-0.95, 0.95) if e == 0 else (-0.95, 0.03, 0.95):              # one trestle in the stream
            go = e * np.sign(round(t))
            self.beam_up(self.P(so, t * 1.28 + go, -0.6), self.P(so, t * 0.9 + go, D - 0.12), 0.2, 1.1)
            self.wakes.append((so, t * 1.22 + go, 0.24))
        self.beam(self.P(so, -1.3 - e, D - 0.18), self.P(so, 1.3 + e, D - 0.18), 0.22, 0.2, 1.2)
        self.beam(self.P(so + 0.12, -1.12 - e, 0.35), self.P(so + 0.12, 1.02 + e, D - 0.25), 0.1, 0.1, 1.2)
        self.planks(-L + 0.1, L - 0.1, dk, 0.98 + e, 1.9, 0.03, 0.13, 0.24, zone=(-2, 2), split=True)
        xs = [-L + 0.25, -L / 3, L / 3, L - 0.25]
        own = np.random.default_rng(self.b.get("look", 0) + 5) if "look" in self.b else None      # T178: no two spans sag alike, a post or two leans
        for t in (-1.0 - e, 1.0 + e):
            tops, first = [], len(self.parts.list)
            for s in xs:
                ln = (rng.normal(0, 0.05), rng.normal(0, 0.04))
                if own is not None:
                    ln = (ln[0] + own.choice([-1, 1]) * own.uniform(0.02, 0.12), ln[1] + np.sign(t) * own.uniform(-0.01, 0.08))
                self.post(s, t, dk(s) - 0.3, dk(s) + 1.0, 0.11, 1.4, ln)
                tops.append((s + ln[0], t + ln[1]))
            for z in (0.5, 0.93):
                for (s0, t0), (s1, t1) in zip(tops[:-1], tops[1:]):
                    if t > 0 and z < 0.6 and s0 < -2:                           # one rail has gone
                        continue
                    self.rail(self.P(s0 - 0.12, t0, dk(s0) + z), self.P(s1 + 0.12, t1, dk(s1) + z + rng.normal(0, 0.03)), 0.042,
                              sag=0.02 if own is None else own.uniform(0.015, 0.1))
                for s, tt in tops:
                    rr.lashing(self.parts, rng, self.P(s, tt, dk(s) + z), UP, 0.075, 3)
            self.rails["far" if t < 0 else "near"] = range(first, len(self.parts.list))
        self.top = dk

    def b_packhorse(self):
        D, L, w, c = self.D, self.R + self.b.get("over", 1.6), self.dw + 0.14, self.O      # c: the arch stands over the water's middle
        dk = lambda s: D + 0.04 + hump(s - c, self.b.get("ease", 2.6))
        half = self.W + self.b.get("spring", 0.12)                              # (T179: the piece's springs from a short pier in the water: at its
        rise, zs = self.b.get("arch", (2.0, 0.28))                              # steep far bank the foot ended in a point, in the air)
        op = self.arch(c, half, rise, zs, w, 0.4)
        ars = [(c, op)]
        low = lambda s: -1.0 if abs(s - c) < self.W + 0.8 else self.D - 1.6
        for t, nd in ((w, self.td), (-w, -self.td)):
            if t > 0:
                first = len(self.parts.list)
                self.courses(self.P(0, t, 0), self.sd, nd, -L, L, -0.75, dk, None, self.leave(ars))
                self.face += range(first, len(self.parts.list))
        self.courses(self.P(c - half, 0, 0), self.td, self.sd, -w + 0.05, w - 0.05, -0.75, zs + 0.02)
        self.core(-L, L, w - 0.08, dk if "look" not in self.b else (lambda s: dk(s) - 0.35 * (1 - smooth((L + 0.1 - abs(s)) / 1.2))), ars, low)      # (never up through the road's end)
        for t in (w - 0.12, -w + 0.12) if "look" not in self.b else (-w + 0.12, w - 0.12):
            first = len(self.parts.list)
            self.parapet(-L, L, t, dk, self.b.get("wall", 0.6), 0.28)            # (T179: at 0.6 it hid only his boots' tips: he stood on it)
            self.rails["far" if t < 0 else "near"] = [*range(first, len(self.parts.list))] + (self.face if t > 0 else [])      # (the whole
        # near wall, or a big carcass beside it lies on the arch's face below the parapet)
        self.deck_sheet(-L - 0.5, L + 0.5, w - 0.2, lambda s: dk(s) + 0.03, 0.9)
        if "look" in self.b:                                                    # the map's own road is darker than the concept's: trodden earth over the stones
            nm, v, f, W, cob = self.sheets[-1]
            pat = wsum(waves(self.rng, 2, 6, 0.7, 2.6, 1.0), v[:, 0], v[:, 1])
            W[:, 3] *= 1 - (0.2 + 0.07 * pat) * np.clip(cob / 0.9, 0, 1)
            self.sheets[-1] = (nm, v, f, W, cob * smooth(1.05 - 0.5 * np.maximum(pat - 0.35, 0)))
        self.wakes += [(c + q * half, t, 0.3) for q in (-1, 1) for t in np.arange(-1.2, 1.4, 0.3)]
        self.top = dk

    def b_trestle(self):
        rng, L, w, c = self.rng, self.R + self.b.get("over", 1.2), self.dw, self.O
        D, gap = self.D + self.b.get("sit", 0.0), self.b.get("gap", 2.2)        # T179: sit: the whole frame let down into the banks; gap: bent to bent
        settle = [0.0, -0.05, 0.03, -0.06, 0.02, -0.04, 0.0]                    # each bent has sunk its own way
        dk = lambda s: D + 0.42 + float(np.interp(s - c, [-6.3, -4.4, -2.2, 0, 2.2, 4.4, 6.3], settle)) - 0.03 * math.sin(math.pi * (s + 6.6) / 2.2) ** 2
        bents = [c + gap * q for q in (-2, -1, 0, 1, 2)]
        land = self.b.get("ashore", [])                                         # T179: short bents on a bank that climbs slowly
        for s in bents + land:                                                  # piles, raked outside, capped and braced
            for t, rk in ((-w + 0.3, -0.35), (0.0, 0.0), (w - 0.3, 0.35)):
                self.beam_up(self.P(s + rng.normal(0, 0.04), t + rk, -1.2), self.P(s, t, D - 0.02), 0.26, 1.0, "pile")
                if s in bents:
                    self.wakes.append((s, t + rk * 0.7, 0.3))
            self.beam(self.P(s, -w - 0.25, D - 0.06), self.P(s, w + 0.25, D - 0.06), 0.28, 0.25, 1.3)
            if s in land:
                continue
            self.beam(self.P(s + 0.16, -w - 0.05, 0.2), self.P(s + 0.16, w - 0.2, D - 0.3), 0.1, 0.14, 1.4)
            self.beam(self.P(s - 0.16, w + 0.05, 0.2), self.P(s - 0.16, -w + 0.2, D - 0.3), 0.1, 0.14, 1.4)
            self.beam(self.P(s + 0.62, w - 0.1, D - 0.85), self.P(s + 0.02, w - 0.1, D - 0.02), 0.1, 0.1, 1.3)
        for t in (-w + 0.25, -0.5, 0.5, w - 0.25):
            self.beam(self.P(-L, t, D + 0.16), self.P(c + 0.3, t, D + 0.16), 0.2, 0.22, 1.3, 0.02)
            self.beam(self.P(c - 0.3, t, D + 0.16), self.P(L, t, D + 0.16), 0.2, 0.22, 1.3, 0.02)
        for side in (-1, 1):
            for z in (-0.5, -0.22, 0.04):                                       # the banks held by sleepers
                self.beam(self.P(side * (self.R - 0.1), -w - 0.3, D + z - 0.1), self.P(side * (self.R - 0.1), w + 0.3, D + z - 0.1), 0.26, 0.26, 1.15, chamf=0.05)
            for t in (-w - 0.1, 0, w + 0.1):
                self.post(side * (self.R - 0.34), t, D - 1.2, D + 0.12, 0.2, 1.0)
        self.planks(-L, L, dk, w + 0.06, 1.9, 0.025 if "look" not in self.b else 0.0, 0.2, 0.32)      # (T179: no gaps in the game: he stood on air)
        for t in (-w + 0.08, w - 0.08):
            first = len(self.parts.list)
            self.beam(self.P(-L + 0.1, t, dk(0)), self.P(c + 0.1, t, dk(0)), 0.16, 0.14, 1.5)
            self.beam(self.P(c, t, dk(0) + 0.005), self.P(L - 0.1, t, dk(0) + 0.005), 0.16, 0.14, 1.5)
            xs = [-L + 0.15] + bents + land + [L - 0.15]
            for s in xs:
                end = s in (xs[0], xs[-1])
                self.post(s, t, dk(s) - 0.3, dk(s) + (1.35 if end else 1.05), 0.2 if end else 0.14, 1.3, (rng.normal(0, 0.055), rng.normal(0, 0.06)))
                if t > 0 and not end:
                    self.beam(self.P(s, t + 0.42, D + 0.12), self.P(s, t + 0.03, dk(s) + 0.6), 0.08, 0.08, 1.3)
            for z in (0.5, 0.92):
                for q, (a, b_) in enumerate(zip(xs[:-1], xs[1:])):
                    fell = t > 0 and z < 0.6 and q == 3                          # one rail hangs from its last peg
                    self.beam(self.P(a - 0.08, t, dk(a) + z + rng.normal(0, 0.03)), self.P(b_ + 0.08, t + (0.12 if fell else 0), dk(b_) + (0.06 if fell else z + rng.normal(0, 0.03))), 0.07, 0.12, rng.uniform(1.3, 2.3), 0.035, chamf=0.02)
            self.rails["far" if t < 0 else "near"] = range(first, len(self.parts.list))
        self.top = dk

    def b_threearch(self):
        D, L, w = self.D, self.R + 1.4, self.dw + 0.16
        dk = lambda s: D + 0.1 + 0.75 * math.exp(-(abs(s) / 6.2) ** 2.6)
        pier, half = 0.62, 1.95
        cs = [-(2 * half + 2 * pier), 0.0, 2 * half + 2 * pier]
        ars = [(c, self.arch(c, half, r, 0.55, w, 0.38)) for c, r in zip(cs, (1.42, 1.75, 1.42))]
        self.courses(self.P(0, w, 0), self.sd, self.td, -L, L, -1.0, dk, None, self.leave(ars))
        for c in cs:                                                            # what shows of the piers through the arches
            self.courses(self.P(c - half, 0, 0), self.td, self.sd, -w + 0.05, w - 0.05, -0.8, 0.6)
        for p in ((cs[0] + cs[1]) / 2, (cs[1] + cs[2]) / 2):                    # cutwaters: a pointed nose under a sloped cap
            ln = 1.0
            for sg in (-1, 1):
                a, b_ = self.P(p + sg * pier, w, 0), self.P(p, w + ln, 0)
                d = (b_ - a) / np.linalg.norm(b_ - a)
                nd = np.cross(d, UP) * (1 if np.dot(np.cross(d, UP), self.sd * sg) > 0 else -1)
                self.courses(a, d, nd, 0, float(np.linalg.norm(b_ - a)), -0.8, 1.32, None, None, (0.24, 0.34), (0.4, 0.75))
            V = [self.P(p - pier - 0.05, w, 1.3), self.P(p + pier + 0.05, w, 1.3), self.P(p, w + ln + 0.07, 1.3), self.P(p, w - 0.02, 2.0), self.P(p, w + 0.1, 1.98)]
            n = 9
            G = []
            for i in range(n):
                for j in range(n):
                    u, v = i / (n - 1), j / (n - 1) * 2 - 1
                    base = V[2] * u + (V[0] * (1 - v) / 2 + V[1] * (1 + v) / 2) * (1 - u) if True else 0
                    h = (1 - u) * (1 - abs(v)) * 0.7
                    G.append(base + UP * (h + self.rng.normal(0, 0.012)))
            T = self.mtint(quarry(self.rng), True)(np.array(G) + UP * 2)
            self.parts.add("cap", np.array(G), rr.grid_faces(n, n), "stone", tint=T)
            self.wakes += [(p, w + ln, 0.35), (p - 0.4, w + 0.5, 0.35), (p + 0.4, w + 0.5, 0.35)]
        self.core(-L, L, w - 0.08, dk, ars, lambda s: -1.3 if abs(s) < self.W + 1 else D - 2.0)
        for t in (-w + 0.13, w - 0.13):
            self.parapet(-L, L, t, dk, 0.78, 0.3)
        self.deck_sheet(-L - 0.6, L + 0.6, w - 0.25, lambda s: dk(s) + 0.03, 1.0)
        self.top = dk

    def b_mended(self):
        rng, D, L, w = self.rng, self.D, self.R + 1.3, self.dw + 0.12
        dk = lambda s: D + 0.06 + 0.3 * math.exp(-(s / 3.0) ** 2)
        half, zs = self.R - 0.75, D - 3.5
        jag = waves(np.random.default_rng(5), 1, 4, 0.35, 1.3, 0.2)
        gap = lambda z: 1.28 + float(wsum(jag, z * 1.0)) + 0.24 * (D + 0.4 - z)
        keep = lambda s, z: abs(s + 0.25) > gap(min(z, D + 0.6))
        op = self.arch(0, half, 2.75, zs, w, 0.42, keep=lambda s, a: abs(s + 0.25) > 1.75 + 0.2 * math.sin(a * 9))
        ars = [(0, op)]
        self.courses(self.P(0, w, 0), self.sd, self.td, -L, L, zs - 0.9, dk, None, self.leave(ars, keep))
        self.courses(self.P(-half, 0, 0), self.td, self.sd, -w, w, zs - 1.2, zs + 0.05)
        self.core(-L, L, w - 0.09, dk, ars, lambda s: zs - 1.2, keep)
        for t in (-w + 0.13, w - 0.13):
            self.parapet(-L, L, t, dk, 0.66, 0.28, keep=lambda s, z, t=t: abs(s + 0.25) > 2.05 + (0.7 if t > 0 else 0.15))
        self.deck_sheet(-L - 0.5, L + 0.5, w - 0.2, lambda s: dk(s) + 0.03, 0.85, keep=lambda s, z: abs(s + 0.25) > 1.7)
        td = lambda s: D + 0.62                                                 # the mend: logs over the gap, planks, a rope
        for t in (-0.72, 0.05, 0.75):
            self.beam(self.P(-2.75, t, D + 0.33), self.P(2.3, t, D + 0.33), 0.24, 0.23, 1.35, 0.05, "log", 0.08)
        self.planks(-2.7, 2.25, td, 0.98, 2.1, 0.06, zone=(-1, 1))
        for t in (-0.55, 0.55):                                                 # struts down to the broken haunches
            self.beam(self.P(-2.5, t, D - 1.75), self.P(-0.75, t, D + 0.3), 0.15, 0.15, 1.2)
        for t in (-0.98, 0.98):
            tops = []
            for s in (-2.55, -0.25, 2.1):
                ln = (rng.normal(0, 0.04), rng.normal(0, 0.05))
                self.post(s, t, td(s) - 0.35, td(s) + 0.95, 0.11, 1.4, ln)
                tops.append((s + ln[0], t + ln[1]))
            for (a, ta), (b_, tb) in zip(tops[:-1], tops[1:]):
                f = np.linspace(0, 1, 14)
                self.rope(self.P(a + (b_ - a) * f, ta + (tb - ta) * f, td(0) + 0.86 - 0.17 * np.sin(math.pi * f)), 0.02)
            for s, tt in tops:
                rr.lashing(self.parts, rng, self.P(s, tt, td(0) + 0.86), UP, 0.07, 3)
        for _ in range(26):                                                     # the fallen crown in the stream
            s, t = self.O + rng.normal(0.2, 0.95), rng.normal(0.5, 1.3)
            z, sz = self.gz(s, t), rng.uniform(0.3, 0.62)
            a = rng.uniform(0, 3)
            d = np.array([math.cos(a), math.sin(a), rng.normal(0, 0.25)])
            d /= np.linalg.norm(d)
            e = np.cross(UP, d)
            e /= np.linalg.norm(e)
            tl = quarry(rng)
            rr.block(self.parts, rng, "fallen", self.P(s, t, z + 0.05), d, e, np.cross(d, e), -sz / 2, sz / 2, -sz * 0.33, sz * 0.33, -0.1, sz * 0.5, self.mtint(tl), mat="stone",
                     chamf=0.05, chip=0.08, rough=0.008, ends=0.04, step=0.12, mixw=rng.uniform(0, 1))
            if rng.random() < 0.3:
                self.wakes.append((s, t, 0.3))
        self.top = lambda s: td(s) if -2.7 < s < 2.25 else dk(s) + 0.03

    def b_rope(self):
        rng, D, L, w = self.rng, self.D, self.R + 0.55, 0.82
        sag = 1.15
        foot = lambda s: D + 0.12 - sag * (1 - (s / L) ** 2)
        hand = lambda s: D + 1.28 - (sag - 0.12) * (1 - (s / L) ** 2)
        for side in (-1, 1):                                                    # a pair of heavy posts at each rim, stayed back
            for t in (-w - 0.12, w + 0.12):
                self.post(side * L, t, D - 0.8, D + 1.95, 0.27, 1.05, (side * 0.1, 0.05 * np.sign(t)))
                rr.lashing(self.parts, rng, self.P(side * (L + 0.06), t, D + 1.3), UP, 0.16, 7, 0.013)
                rr.lashing(self.parts, rng, self.P(side * (L + 0.02), t, D + 0.12), UP, 0.16, 5, 0.013)
                f = np.linspace(0, 1, 10)
                for e in (-0.05, 0.06):
                    self.rope(self.P(side * (L + 0.1 + 2.0 * f), t * (1 + 0.3 * f) + e, D + 1.5 - 1.42 * f - 0.08 * np.sin(math.pi * f)), 0.021)
                self.beam_up(self.P(side * (L + 2.25), t * 1.3, D - 0.4), self.P(side * (L + 1.98), t * 1.3, D + 0.42), 0.15, 1.1)
            self.beam(self.P(side * L, -w - 0.45, D + 1.62), self.P(side * L, w + 0.45, D + 1.62), 0.17, 0.17, 1.2)
            for k in range(3):                                                  # a sill of timbers to step from
                self.beam(self.P(side * (L - 0.28 + 0.27 * k), -w - 0.35, D - 0.04), self.P(side * (L - 0.28 + 0.27 * k), w + 0.35, D - 0.04), 0.25, 0.16, 1.5)
        s = np.linspace(-L, L, 70)
        sway = 0.05 * np.sin(s * 0.7)
        for t in (-w, w):
            for e in (-0.05, 0.05):
                self.rope(self.P(s, t * 0.86 + e + sway, np.array([foot(x) for x in s]) - 0.075), 0.026)
            self.rope(self.P(s, t * 1.12 + sway, np.array([hand(x) for x in s])), 0.03)
            self.rope(self.P(s, t * 1.05 + sway, np.array([foot(x) * 0.52 + hand(x) * 0.48 for x in s])), 0.015)
            for x in np.arange(-L + 0.5, L - 0.3, 0.62):                        # hangers, crossed
                q = x + rng.uniform(-0.1, 0.1)
                for dx in (-0.2, 0.2):
                    f = np.linspace(0, 1, 4)
                    self.rope(self.P(q + dx * f, t * (1.12 - 0.26 * f) + 0.05 * math.sin(q * 0.7), hand(q) * (1 - f) + (foot(q) - 0.05) * f), 0.011)
        self.planks(-L + 0.3, L - 0.3, foot, w - 0.04, 2.1, 0.07, 0.17, 0.25, zone=(-4.5, 4.5))
        self.top = foot

    def b_viaduct(self):
        D, L, w = self.D, self.R + 1.2, self.dw + 0.16
        dk = lambda s: D + 0.08 + 0.35 * math.exp(-(abs(s) / 6.5) ** 3)
        pw, half = 1.15, 3.1                                                    # the pier's half width at the springing, the arches' half span
        zs = D - 4.15
        cs = [-(pw + half), pw + half]
        ars = [(c, self.arch(c, half, 3.05, zs, w, 0.5)) for c in cs]
        bat = lambda z: 0.052 * max(0.0, zs - z)                                # the pier's batter
        open_ = []
        for c, op in ars:
            open_.append((c, op))
        face = lambda s: dk(s)
        self.courses(self.P(0, w, 0), self.sd, self.td, -L, L, zs, face, None, self.leave(open_), (0.17, 0.46), (0.28, 1.2), step=0.2)
        zb = -0.9
        P0 = self.P(0, w, 0)                                                    # the tall pier: its two faces the camera sees
        self.courses(P0, self.sd, self.td, lambda z: -pw - bat(z), lambda z: pw + bat(z), zb, zs, bat, None, (0.18, 0.5), (0.3, 1.2), step=0.2)
        self.courses(self.P(pw, 0, 0), self.td, self.sd, lambda z: -w - bat(z), lambda z: w + bat(z), zb, zs, bat, None, (0.18, 0.5), (0.3, 1.2), step=0.2)
        ab = zs - 4.4                                                           # the abutments, built up off the rock
        self.courses(self.P(cs[0] - half, 0, 0), self.td, self.sd, -w - 0.1, w + 0.1, ab, zs + 0.05, None, None, (0.18, 0.48), (0.3, 1.1), step=0.2)
        self.courses(self.P(0, w, 0), self.sd, self.td, -L - 0.4, cs[0] - half, ab, zs, None, None, (0.18, 0.48), (0.3, 1.1), step=0.2)
        self.courses(self.P(0, w, 0), self.sd, self.td, cs[1] + half, L + 0.4, ab, zs, None, None, (0.18, 0.48), (0.3, 1.1), step=0.2)
        self.core(-L, L, w - 0.09, dk, [(c, (lambda z, op=op: op(max(z, zs)))) for c, op in ars], lambda s: zs - 0.02)
        V, F = [], []
        for z in np.linspace(zb, zs, 12):
            a, b_ = pw + bat(z) - 0.09, w + bat(z) - 0.09
            V += [self.P(x, y, z) for x, y in ((-a, -b_), (a, -b_), (a, b_), (-a, b_))]
        for i in range(11):
            F += [[4 * i + k, 4 * i + (k + 1) % 4, 4 * i + 4 + (k + 1) % 4, 4 * i + 4 + k] for k in range(4)]
        for x0, x1 in ((-L - 0.4, cs[0] - half - 0.09), (cs[1] + half + 0.09, L + 0.4)):
            i = len(V)
            V += [self.P(x, y, z) for x in (x0, x1) for y in (-w + 0.05, w - 0.09) for z in (ab, zs)]
            F += [[i + q for q in f] for f in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6))]
        self.parts.add("core", np.array(V), F, "stone", tint=np.tile([0.5, 0.46, 0.4, 0.0], (len(V), 1)))
        for sg in (0,):                                                         # a set-off course at the springing
            rrng = self.rng
            for o, d, nd, a, b_ in ((self.P(0, w, 0), self.sd, self.td, -pw - 0.1, pw + 0.12), (self.P(pw, 0, 0), self.td, self.sd, -w - 0.1, w + 0.12)):
                x = a
                while x < b_ - 0.05:
                    e = min(b_, x + rrng.uniform(0.5, 0.9))
                    rr.block(self.parts, rrng, "setoff", o, d, nd, UP, x + 0.006, e - 0.006, -0.25, 0.13, zs - 0.13, zs + 0.09, self.mtint(quarry(rrng)), mat="stone",
                             chamf=0.04, chip=0.06, rough=0.006, ends=0.025, step=0.2, mixw=rrng.uniform(0, 1))
                    x = e
        for t in (-w + 0.14, w - 0.14):
            self.parapet(-L, L, t, dk, 0.85, 0.32)
        self.deck_sheet(-L - 0.6, L + 0.6, w - 0.25, lambda s: dk(s) + 0.03, 1.0)
        self.top = dk


# ---------------------------------------------------------------------------------------------------- Blender
def nodes(m):
    """Small helpers over a material's node tree: (nt, new, link, math op, mix)."""
    nt = m.node_tree

    def new(kind, **kw):
        n = nt.nodes.new(kind)
        for k, v in kw.items():
            setattr(n, k, v)
        return n

    def put(sock, v):
        if hasattr(v, "is_output"):
            nt.links.new(v, sock)
        elif isinstance(v, tuple) and len(v) == 3:
            sock.default_value = (*v, 1)
        else:
            sock.default_value = v

    def op(o, a, b=None, c=None, clamp=False):
        n = new("ShaderNodeMath", operation=o, use_clamp=clamp)
        for i, v in enumerate((a, b, c)):
            if v is not None:
                put(n.inputs[i], v)
        return n.outputs[0]

    def mix(a, b, f, mode="MIX"):
        n = new("ShaderNodeMix", data_type="RGBA", blend_type=mode)
        put(rr.sock(n.inputs, "Factor_Float"), f)
        put(rr.sock(n.inputs, "A_Color"), a)
        put(rr.sock(n.inputs, "B_Color"), b)
        return rr.sock(n.outputs, "Result_Color")
    return nt, new, put, op, mix


def land_mat(imgs):
    """The land: rock under gravel under soil under grass (attribute w, damp in its alpha), each a photo laid from three
    sides at the map's own size, their borders broken by noise."""
    import bpy
    m = bpy.data.materials.new("land")
    m.use_nodes = True
    nt, new, put, op, mix = nodes(m)
    bsdf = nt.nodes["Principled BSDF"]
    co = new("ShaderNodeTexCoord").outputs["Object"]

    def tex(img, size, ext="REPEAT"):
        mp = new("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = (1 / size,) * 3
        put(mp.inputs["Vector"], co)
        n = new("ShaderNodeTexImage", image=img, projection="BOX", projection_blend=0.35, extension=ext)
        put(n.inputs["Vector"], mp.outputs["Vector"])
        return n.outputs["Color"]
    w = new("ShaderNodeAttribute", attribute_name="w")
    sep = new("ShaderNodeSeparateColor")
    put(sep.inputs[0], w.outputs["Color"])
    cob = new("ShaderNodeAttribute", attribute_name="cob")

    def noise(scale, det=6.0):
        n = new("ShaderNodeTexNoise")
        n.inputs["Scale"].default_value, n.inputs["Detail"].default_value = scale, det
        n.inputs["Roughness"].default_value = 0.65
        put(n.inputs["Vector"], co)
        return n.outputs["Fac"]
    n1, n2 = noise(0.9), noise(5.0)
    nn = op("ADD", op("MULTIPLY", op("SUBTRACT", n1, 0.5), 0.8), op("MULTIPLY", op("SUBTRACT", n2, 0.5), 1.0))
    mask = lambda v: op("MULTIPLY_ADD", op("ADD", v, nn), 5.0, -2.0, clamp=True)
    rock = mix(tex(imgs["rock"], 1.7, "MIRROR"), tex(imgs["beds"], 2.4), 0.45)
    hsv = new("ShaderNodeHueSaturation")
    hsv.inputs["Saturation"].default_value, hsv.inputs["Value"].default_value = 0.26, 1.5
    put(hsv.inputs["Color"], rock)
    ao = new("ShaderNodeAmbientOcclusion")
    ao.inputs["Distance"].default_value = 0.6
    put(ao.inputs["Color"], hsv.outputs["Color"])
    rock = mix(hsv.outputs["Color"], ao.outputs["Color"], 0.9)
    col = mix(rock, tex(imgs["scree"], 4.2), mask(sep.outputs["Blue"]))
    col = mix(col, tex(imgs["soil"], 4.2), mask(sep.outputs["Green"]))
    col = mix(col, tex(imgs["cobble"], 4.2), op("MULTIPLY", cob.outputs["Fac"], mask(op("ADD", 0.72, 0.0))))
    col = mix(col, tex(imgs["grass"], 4.2), mask(sep.outputs["Red"]))
    big = op("MULTIPLY_ADD", op("SUBTRACT", noise(0.2, 4.0), 0.5), 1.9, 0.94)      # large damp and dry patches
    dk = op("MULTIPLY", w.outputs["Alpha"], big)
    cc = new("ShaderNodeCombineColor")
    for i in range(3):
        put(cc.inputs[i], dk)
    col = mix(col, cc.outputs[0], 1.0, "MULTIPLY")
    put(bsdf.inputs["Base Color"], col)
    put(bsdf.inputs["Roughness"], op("MULTIPLY_ADD", w.outputs["Alpha"], 1.0, -0.1, clamp=True))
    bw = new("ShaderNodeRGBToBW")
    put(bw.inputs[0], col)
    bump = new("ShaderNodeBump")
    bump.inputs["Strength"].default_value, bump.inputs["Distance"].default_value = 0.7, 0.16
    put(bump.inputs["Height"], op("ADD", bw.outputs[0], op("MULTIPLY", n2, 0.35)))
    put(bsdf.inputs["Normal"], bump.outputs["Normal"])
    return m


def water_mat():
    """Dark teal water (the game's): clearer at its edges (attribute wd: depth, foam), drifting streaks, broken foam."""
    import bpy
    m = bpy.data.materials.new("water")
    m.use_nodes = True
    nt, new, put, op, mix = nodes(m)
    bsdf, out = nt.nodes["Principled BSDF"], nt.nodes["Material Output"]
    a = new("ShaderNodeAttribute", attribute_name="wd")
    sep = new("ShaderNodeSeparateColor")
    put(sep.inputs[0], a.outputs["Color"])
    co = new("ShaderNodeTexCoord").outputs["Object"]

    def noise(sx, sy, det=5.0):
        mp = new("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = (sx, sy, 1)
        put(mp.inputs["Vector"], co)
        n = new("ShaderNodeTexNoise")
        n.inputs["Scale"].default_value, n.inputs["Detail"].default_value = 1.0, det
        n.inputs["Distortion"].default_value = 0.6
        put(n.inputs["Vector"], mp.outputs["Vector"])
        return n.outputs["Fac"]
    st, fine = noise(2.6, 0.55), noise(8.0, 3.4, 9.0)
    col = mix((0.009, 0.02, 0.022), (0.034, 0.055, 0.053), op("MULTIPLY_ADD", st, 3.0, -1.15, clamp=True))
    foam = op("MULTIPLY_ADD", op("ADD", sep.outputs["Green"], op("MULTIPLY", op("SUBTRACT", fine, 0.5), 1.9)), 2.6, -1.35, clamp=True)
    foam = op("MULTIPLY", foam, op("MULTIPLY", sep.outputs["Green"], 2.5, clamp=True))
    col = mix(col, (0.3, 0.34, 0.32), op("MULTIPLY", foam, 0.75))
    put(bsdf.inputs["Base Color"], col)
    put(bsdf.inputs["Roughness"], op("MULTIPLY_ADD", foam, 0.6, 0.12))
    bump = new("ShaderNodeBump")
    bump.inputs["Strength"].default_value, bump.inputs["Distance"].default_value = 0.5, 0.08
    put(bump.inputs["Height"], op("ADD", st, op("MULTIPLY", fine, 0.4)))
    put(bsdf.inputs["Normal"], bump.outputs["Normal"])
    tr = new("ShaderNodeBsdfTransparent")
    tr.inputs[0].default_value = (0.75, 0.88, 0.86, 1)
    ms = new("ShaderNodeMixShader")
    put(ms.inputs[0], op("MAXIMUM", op("MULTIPLY_ADD", sep.outputs["Red"], 0.72, 0.2), op("MULTIPLY", foam, 0.7)))
    put(ms.inputs[1], tr.outputs[0])
    put(ms.inputs[2], bsdf.outputs[0])
    put(out.inputs["Surface"], ms.outputs[0])
    return m


def add_mesh(name, V, F, mat, attrs, M):
    import bpy
    me = bpy.data.meshes.new(name)
    me.from_pydata(np.asarray(V).tolist(), [], F)
    me.update()
    for k, a in attrs.items():
        a = np.asarray(a, np.float32)
        if a.ndim == 1:
            a = np.repeat(a[:, None], 4, 1)
        me.color_attributes.new(k, "FLOAT_COLOR", "POINT").data.foreach_set("color", a.ravel())
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    me.materials.append(mat)
    o = bpy.data.objects.new(name, me)
    o.matrix_world = M
    bpy.context.scene.collection.objects.link(o)
    return o


def sprite_data():
    s = open(os.path.join(ROOT, "data", "sprites.gd")).read()
    i = s.index("const SPRITES := ") + len("const SPRITES := ")
    sp = json.JSONDecoder().raw_decode(s[i:])[0]
    s = open(os.path.join(ROOT, "data", "props.gd")).read()
    return sp, json.loads(re.search(r"const ANCHORS := (\{.*?\})\n", s, re.S).group(1))


PEOPLE = {"clapper": [("hero_sellsword_m_leather", "Run", 135, 0.3, -0.1)],
          "logs": [("hero_saltbinder_f_padded", "Run", 225, 0.9, 0.1)],
          "packhorse": [("hero_sellsword_m_padded", "Run", 135, 0.6, 0.0)],
          "trestle": [("hero_sellsword_m_leather", "Run", 135, 1.3, -0.35), ("farmer", "Idle", 225, -7.9, 1.2)],
          "threearch": [("hero_saltbinder_f_padded", "Run", 315, 2.4, -0.3), ("farmer", "Run", 135, -4.6, 0.4)],
          "mended": [("hero_sellsword_m_padded", "Run", 135, -0.2, -0.1)],
          "rope": [("hero_sellsword_m_padded", "Run", 225, 1.0, 0.1)],
          "viaduct": [("hero_sellsword_m_leather", "Run", 135, 1.2, 0.2), ("farmer", "Run", 315, -5.2, -0.4)]}
TREES = {"packhorse": ("tree_2", "tree_0"), "trestle": ("tree_3", "tree_2"), "threearch": ("tree_1", "tree_3"),      # far, near
         "mended": ("pine_2", "pine_1"), "rope": ("pine_1", "pine_3"), "viaduct": ("pine_3", "pine_1")}


def board(img, foot, px, at, glow=1.0):
    """A sprite stood in the scene as an upright card facing the camera, lit by nothing, its foot (pixel) at `at` (world):
    it lands pixel for pixel as the game draws it, hidden by what stands in front of it."""
    import bpy
    from mathutils import Vector
    a = np.asarray(img.convert("RGBA"), np.float32) / 255.0
    h, w = a.shape[:2]
    im = bpy.data.images.new("sprite", w, h, alpha=True)
    im.pixels.foreach_set(a[::-1].ravel())
    im.pack()
    m = bpy.data.materials.new("sprite")
    m.use_nodes = True
    nt, new, put, op, mix = nodes(m)
    t = new("ShaderNodeTexImage", image=im)
    em, tr, ms = new("ShaderNodeEmission"), new("ShaderNodeBsdfTransparent"), new("ShaderNodeMixShader")
    put(em.inputs[0], t.outputs["Color"])
    em.inputs[1].default_value = glow
    put(ms.inputs[0], t.outputs["Alpha"])
    put(ms.inputs[1], tr.outputs[0])
    put(ms.inputs[2], em.outputs[0])
    put(nt.nodes["Material Output"].inputs["Surface"], ms.outputs[0])
    x0, x1 = -foot[0] / (px * PX_X), (w - foot[0]) / (px * PX_X)
    z0, z1 = -(h - foot[1]) / (px * PX_Z), foot[1] / (px * PX_Z)
    me = bpy.data.meshes.new("board")
    me.from_pydata([(x0, 0, z0), (x1, 0, z0), (x1, 0, z1), (x0, 0, z1)], [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new()
    for i, c in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))):
        uv.data[i].uv = c
    me.materials.append(m)
    o = bpy.data.objects.new("board", me)
    o.location = Vector(at)
    o.visible_diffuse = o.visible_glossy = False
    bpy.context.scene.collection.objects.link(o)


def bridge_mats(imgs, photo, CACHE):
    """The bridges' stone and timber, by the parts' material names (imgs: grass, soil, and rock, the scans' own stone)."""
    import bpy
    ld = lambda *p: bpy.data.images.load(os.path.join(*p))
    tex = {"diff": ld(rr.granite_image()), "nor": ld(CACHE, "%s_nor_gl_1k.jpg" % rr.ROCK), "grass": imgs["grass"], "soil": imgs["soil"], "sand": imgs["soil"]}
    tex["nor"].colorspace_settings.name = "Non-Color"
    mats = {q: rr.material(q, tex) for q in ("box", "plant", "moss", "foam")}
    mats["stone"] = mats["box"]
    mats["slab"] = rr.material("box", dict(tex, diff=imgs["rock"]))
    for nd in mats["slab"].node_tree.nodes:
        if nd.type == "TEX_IMAGE":
            nd.extension = "MIRROR"
    for q in ("slab", "stone"):                                                 # the photo's own grain raised on every stone
        nt, new, put, op, mix = nodes(mats[q])
        bs = nt.nodes["Principled BSDF"]
        bw, bp = new("ShaderNodeRGBToBW"), new("ShaderNodeBump")
        put(bw.inputs[0], bs.inputs["Base Color"].links[0].from_socket)
        bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = 0.6, 0.05 if q == "slab" else 0.025
        put(bp.inputs["Height"], bw.outputs[0])
        put(bs.inputs["Normal"], bp.outputs["Normal"])
    for nd in mats["box"].node_tree.nodes:
        if nd.type == "TEX_IMAGE":
            nd.extension, nd.projection_blend = "MIRROR", 0.15
        if nd.type == "MAPPING" and nd.inputs["Scale"].default_value[0] < 0.6:
            nd.inputs["Scale"].default_value = (1 / 0.42,) * 3
    tw = dict(tex, diff=ld(rr.wood_image()), nor=ld(CACHE, "%s_nor_gl_1k.jpg" % rr.WOOD_TEX))
    tw["nor"].colorspace_settings.name = "Non-Color"
    mats["wood"] = rr.material("rock", tw)
    mats["rock"] = mats["wood"]
    photo("bark_brown_02"); photo("bark_brown_02", kind="nor_gl")
    tb = dict(tex, diff=ld(CACHE, "bark_brown_02_diff_1k.jpg"), nor=ld(CACHE, "bark_brown_02_nor_gl_1k.jpg"))
    tb["nor"].colorspace_settings.name = "Non-Color"
    mats["bark"] = rr.material("rock", tb)
    return mats


def render(bid, out, draft):
    import bpy
    from mathutils import Matrix, Euler
    import render_buildings as rb
    import render_props3d as props3d
    from polyhaven import photo, CACHE
    for k, v in dict(OUT=rb.OUT, ELEV=rb.ELEV, PX_PER_M=rb.PX_PER_M, TILE_M=rb.TILE_M, CACHE=CACHE, photo=photo, props3d=props3d).items():
        setattr(rr, k, v)
    photo(rr.ROCK); photo(rr.ROCK, kind="nor_gl"); photo(rr.WOOD_TEX, kind="nor_gl")
    rr.build_library("land"); rr.PDIMS.update(rr.build_plants())
    Site.disp = staticmethod(rr.sampler(photo(rr.ROCK, kind="Displacement")))
    site = Site(bid, 1.5 if draft else 1.0)
    b = site.b
    site.land(); site.build(); site.dress()
    w, h = b["size"]
    ax, ay = site.anchor()
    sc = rb.new_scene(w, h, ay, ax, b["scale"] * (0.5 if draft else 0.86))
    sc.cycles.samples = 8 if draft else 24
    sc.cycles.max_bounces, sc.cycles.transparent_max_bounces = 4, 16
    if os.environ.get("BR_THREADS"):
        sc.render.threads_mode, sc.render.threads = "FIXED", int(os.environ["BR_THREADS"])
    bpy.data.objects["sun"].data.energy = 3.7
    sc.world.node_tree.nodes["Background"].inputs["Strength"].default_value = 1.0 if b["wall"] == "cliff" and b["axis"] == "x" else 0.8
    k = math.sqrt(0.5)
    M = Matrix(((k, k, 0, 0), (-k, k, 0, 0), (0, 0, 1, 0), (0, 0, 0, 1))) if b["axis"] == "x" else \
        Matrix(((-k, k, 0, 0), (-k, -k, 0, 0), (0, 0, 1, 0), (0, 0, 0, 1)))
    ld = lambda *p: bpy.data.images.load(os.path.join(*p))
    tiles = os.path.join(ROOT, "tiles", "saltmere")
    imgs = {g: ld(tiles, g + ".png") for g in ("grass", "soil", "scree", "cobble")}
    imgs["rock"] = ld(rr.scan_image())
    imgs["beds"] = ld(CACHE, "%s_diff_1k.jpg" % rr.ROCK)
    lm = land_mat(imgs)
    # the land, its decks' sheets and the water
    n, c = site.S.shape
    F = np.array(rr.grid_faces(n, c))
    if site.sgn > 0:
        F = F[:, ::-1]
    T = np.broadcast_to(site.t[:, None], site.S.shape)
    ground = add_mesh("land", site.P(site.S, T, site.Z).reshape(-1, 3), F.tolist(), lm, {"w": site.w.reshape(-1, 4), "cob": np.zeros(n * c)}, M)
    for name, V, Fs, W, cob in site.sheets:
        add_mesh(name, V, [f[::-1] for f in Fs] if site.sgn > 0 else Fs, lm, {"w": W, "cob": cob}, M)
    ws = np.linspace(site.O - site.W - 1.6, site.O + site.W + 1.6, int((2 * site.W + 3.2) / 0.08))
    wt = site.t[::1]
    dep = np.zeros((len(wt), len(ws)))
    for i in range(len(wt)):
        o = np.argsort(site.S[i])
        dep[i] = -np.interp(ws, site.S[i][o], site.Z[i][o])
    WS, WT = np.meshgrid(ws, wt)
    foam = 0.36 * np.exp(-(np.maximum(dep, 0) / 0.07) ** 2)
    for s, t, r in site.wakes:                                                  # broken water round what stands in it, trailing down-stream
        d = np.hypot((WS - s), np.where(WT > t, (WT - t) * 0.45, WT - t)) - r
        foam = np.maximum(foam, 0.52 * np.exp(-np.maximum(d, 0) / 0.09))
    wd = np.stack([np.clip(dep / 0.45, 0, 1), foam, 0 * foam, 0 * foam + 1], -1)
    Fw = np.array(rr.grid_faces(len(wt), len(ws)))
    add_mesh("water", site.P(WS, WT, 0 * WS + 0.004 * np.sin(WS * 3)).reshape(-1, 3), (Fw[:, ::-1] if site.sgn > 0 else Fw).tolist(), water_mat(), {"wd": wd.reshape(-1, 4)}, M)
    mats = bridge_mats(imgs, photo, CACHE)
    before = set(bpy.data.objects)
    rr.make(site.parts, mats)
    bridge = [o for o in bpy.data.objects if o not in before]
    for o in bridge:
        o.matrix_world = M
        if o.data.materials[0] == mats["slab"]:                                  # (rr.make smooths what it doesn't know: cushions)
            o.data.polygons.foreach_set("use_smooth", [False] * len(o.data.polygons))
    # scanned rocks and plants
    with bpy.data.libraries.load(rr.lib_path("land")[0], link=False) as (src, dst):
        dst.objects = [q for q in src.objects if q.startswith("scan_")]
    lib = {o.name: o for o in dst.objects}
    for m in {m for o in lib.values() for m in o.data.materials if m}:
        rr.set_tone(m)
    for o in lib.values():
        o.data.polygons.foreach_set("use_smooth", [True] * len(o.data.polygons))
    for nm, p, sz, yaw, (tx, ty) in site.rocks:
        o = bpy.data.objects.new("r", lib[nm].data)
        o.matrix_world = M @ (Matrix.Translation(site.P(*p)) @ Matrix.Rotation(yaw, 4, "Z") @ Euler((tx, ty, 0)).to_matrix().to_4x4() @ Matrix.Scale(sz, 4))
        sc.collection.objects.link(o)
    with bpy.data.libraries.load(rr.lib_path("plants")[0], link=False) as (src, dst):
        dst.objects = [q for q in src.objects if q.startswith("plant_")]
    pl = {}
    for o in dst.objects:
        pl.setdefault(o.name.split("__")[0], []).append(o)
    for var, p, sz, yaw in site.plants:
        for so in pl[var]:
            o = bpy.data.objects.new("p", so.data)
            o.matrix_world = M @ (Matrix.Translation(site.P(*p)) @ Matrix.Rotation(yaw, 4, "Z") @ Matrix.Scale(sz, 4))
            sc.collection.objects.link(o)
    # the game's own people and trees
    sp, anc = sprite_data()
    for who, anim, face, s, t in PEOPLE.get(bid, []):
        key = "%s_%03d" % (anim, face)
        d = sp[who]
        key = key if key in d else next(q for q in d if q.endswith("_%03d" % face))
        fw, fh, cnt, cols, xo, yo = d[key][:6]
        fr = cnt // 3
        yo = yo[fr] if isinstance(yo, list) else yo
        im = Image.open(os.path.join(ROOT, "sprites", who, key + ".png")).convert("RGBA")
        up = im.width / (min(cols, cnt) * fw)
        q = [round(v * up) for v in ((fr % cols) * fw, (fr // cols) * fh, (fr % cols + 1) * fw, (fr // cols + 1) * fh)]
        z = site.top(s) if abs(s) < site.R + 1 else site.gz(s, t)
        board(im.crop(q), (-xo * up, -yo * up), up, M @ __import__("mathutils").Vector(site.P(s, t, z + 0.02)), 2.5)
    for i, name in enumerate(TREES.get(bid, ())):                               # one each side, off the track, inside the picture
        s, t = (site.R + (1.9 if i else 2.5)) * (1 if i else -1), -(site.dw + 3.3) if i else site.dw + (5.4 if name.startswith("tree") else 4.0)
        im = Image.open(os.path.join(tiles, "prop_%s.png" % name)).convert("RGBA")
        a = anc["saltmere/prop_%s" % name]
        px = a[2] if len(a) > 2 else 1.0
        board(im, (a[0], a[1]), px, M @ __import__("mathutils").Vector(site.P(s, t, site.gz(s, t) - 0.05)), 1.15)
    print(bid, "scene: %d rocks, %d plants, %d bridge parts" % (len(site.rocks), len(site.plants), len(bridge)), flush=True)
    sc.render.image_settings.file_format = "PNG"
    sc.render.filepath = os.path.join(out, "raw_%s.png" % bid)
    bpy.ops.render.render(write_still=True)
    # the side view: the bridge alone, level, looking along the river
    keep = {o.name for o in bridge if o.name.split(".")[0] != "tufts"} | {o.name for o in bpy.data.objects if o.name.split(".")[0] == "deck"}
    for o in list(sc.collection.objects):
        if o.type == "MESH" and o.name not in keep:
            bpy.data.objects.remove(o)
    half = site.R + 4 * U
    top = site.D + 2.6
    lo = -b["bed"] - 0.9
    px = 40
    sc.render.resolution_x, sc.render.resolution_y = int(2 * half * px), int((top - lo) * px)
    cam = sc.camera
    cam.data.shift_x = cam.data.shift_y = 0
    cam.data.ortho_scale = max(2 * half, top - lo)
    td = M.to_3x3() @ __import__("mathutils").Vector(site.td)
    cam.location = td * 45 + __import__("mathutils").Vector((0, 0, (top + lo) / 2))
    cam.rotation_euler = (-td).to_track_quat("-Z", "Y").to_euler()
    bpy.data.objects["sun"].rotation_euler = (-(td * 0.8 + __import__("mathutils").Vector((-0.4, 0, 0.8)))).to_track_quat("-Z", "Y").to_euler()
    sc.cycles.samples = 12
    sc.render.filepath = os.path.join(out, "side_%s.png" % bid)
    bpy.ops.render.render(write_still=True)
    if b["axis"] == "y":                                                        # far always on the left
        im = Image.open(sc.render.filepath)
        im.transpose(Image.FLIP_LEFT_RIGHT).save(sc.render.filepath)
    i = len(site.t) // 2
    json.dump(dict(s=site.S[i].round(3).tolist(), z=site.Z[i].round(3).tolist(), px=px, half=half, top=top, lo=lo, deck=float(site.top({"threearch": 1.2, "rope": -1.6}.get(bid, 0.0)))), open(os.path.join(out, "side_%s.json" % bid), "w"))
    print(bid, "done", flush=True)


# T178: the bridges the game lays (tools/crossings.py shapes the land under each to these numbers; world.gd lay_deck draws them).
# A piece's tiles run along s from the far rim: `banks` far and near (the near bank climbs toward the camera, CAP_M a tile at most,
# so a drop of 1.2 m takes two), `water` between them; the deck is DECK tiles wide. top: m from the rims up to where he walks (`walk`:
# a hump has a height every half tile). The rest is the bridge's own: see its b_<id>.
CAP_M = 0.6
DECK = 3                        # tiles across, every bridge in the game (the owner, 2026-12-24: "slightly wider i want to introduce cart traffic")
PIECES = {
    "bridge_clapper_x": dict(of="clapper", axis="x", water=3, banks=(1, 1), depth=0.6, top=0.17, looks=2),
    "bridge_clapper_y": dict(of="clapper", axis="y", water=3, banks=(1, 1), depth=0.6, top=0.17, looks=2),
    "bridge_logs_x": dict(of="logs", axis="x", water=4, banks=(1, 2), depth=1.2, top=0.3, looks=2),
    "bridge_logs_y": dict(of="logs", axis="y", water=4, banks=(1, 2), depth=1.2, top=0.3, looks=1),
    "bridge_packhorse": dict(of="packhorse", axis="x", water=5, banks=(1, 3), depth=1.6, top=0.04, looks=1, over=0.75, ease=3.0, spring=-0.85, arch=(1.85, 0.42), wall=0.84),      # T179
    "bridge_trestle": dict(of="trestle", axis="x", water=9, banks=(1, 3), depth=1.5, top=0.22, looks=1, sit=-0.18, gap=2.0, ashore=[4.85]),
}
OWN = ("over", "ease", "spring", "arch", "wall", "sit", "gap", "ashore")


def tiles_of(pid):
    """A piece's length in tiles."""
    return PIECES[pid]["water"] + sum(PIECES[pid]["banks"])


def section(pid):
    """The land under a piece: metres over the water at each of its tiles' middles, far rim to near rim."""
    p = PIECES[pid]
    far, near = p["banks"]
    return [p["depth"]] * far + [0.0] * p["water"] + [min(p["depth"], CAP_M * (k + 1)) for k in range(near)]


def middle(pid):
    """Tiles from the piece's middle to its water's (- toward the far rim)."""
    p = PIECES[pid]
    return p["banks"][0] + (p["water"] - 1) / 2 - (tiles_of(pid) - 1) / 2


def walk(pid):
    """Metres over the rims where he walks, every half tile from the far end's edge to the near end's; [] for a level deck."""
    p, n = PIECES[pid], tiles_of(pid)
    if p["of"] != "packhorse":
        return []
    out, end = [], ((n - 1) / 2 * U + p["over"] + 0.5)                          # (b_packhorse's road: its deck_sheet)
    for k in range(2 * n + 1):
        s = (k / 2 - n / 2) * U
        out.append(round(float(road_end(0.04 + hump(s - middle(pid) * U, p["ease"]), smooth((end - abs(s)) / 1.3))), 3))
    assert max(b - a for a, b in zip(out, out[1:])) <= CAP_M / 2 + 0.005, ("steeper toward the camera than CAP_M", out)
    return out


def footing(site, pid):
    """T179: what lies where the arch's down-screen face meets its banks: stones that have come off it (at the water's edge under the
    steep far bank: on its slope they hung in the air), and grass along its foot on the near one."""
    rng, n, w = np.random.default_rng(179), tiles_of(pid), site.dw + 0.14
    g = lambda s: float(np.interp(s, [(i - (n - 1) / 2) * U for i in range(n)], section(pid)))
    for a, b, many, out in ((site.O - 2.5, site.O - 1.8, 7, 0.32), (site.O + 1.9, site.O + 4.2, 9, 0.75)):
        for _ in range(many):
            s, t, q, yaw = rng.uniform(a, b), w + 0.1 + out * rng.random() ** 1.5, rng.uniform(0.11, 0.27), rng.uniform(-1.4, 1.4)
            d = site.sd * math.cos(yaw) + site.td * math.sin(yaw) + UP * rng.normal(0, 0.16)
            d /= np.linalg.norm(d)
            e = np.cross(UP, d)
            e /= np.linalg.norm(e)
            h = q * rng.uniform(0.7, 1.1)
            rr.block(site.parts, rng, "rubble", site.P(s, t, g(s) - 0.3 * h), d, e, np.cross(d, e), -q, q, -q * 0.7, q * 0.7, 0, h, site.mtint(quarry(rng), True),
                     mat="stone", chamf=0.05, chip=0.1, rough=0.008, bulge={0: 0.04, 2: 0.04}, ends=0.04, step=0.1, mixw=rng.uniform(0, 1))
    s = rng.uniform(site.O + 2.4, site.O + 5.2, 80)
    site.tufts(np.stack([s, w + 0.03 + 0.4 * rng.random(len(s)) ** 2, [g(q) for q in s]], 1), (0.07, 0.22))
    s = rng.uniform(site.O - 4.6, site.O - 2.75, 90)                            # and down the steep bank, close in: the wall's stepped foot looked hung there
    site.tufts(np.stack([s, w + 0.02 + 0.22 * rng.random(len(s)) ** 2, [g(q) - 0.03 for q in s]], 1), (0.1, 0.3))


def piece(pid, n, tmp):
    """Look n of a piece: its pictures {"": the deck with its own shadow on the water and the banks, "_far", "_near": its rails}
    and where its middle lies in each, at the rims' height. What lies under the ground or the water is held out."""
    import bpy
    from mathutils import Matrix
    import render_buildings as rb
    import render_props3d as props3d
    import render_device
    from polyhaven import photo, CACHE
    for k, v in dict(OUT=rb.OUT, ELEV=rb.ELEV, PX_PER_M=rb.PX_PER_M, TILE_M=rb.TILE_M, CACHE=CACHE, photo=photo, props3d=props3d).items():
        setattr(rr, k, v)
    photo(rr.ROCK); photo(rr.ROCK, kind="nor_gl"); photo(rr.WOOD_TEX, kind="nor_gl")
    p, length = PIECES[pid], tiles_of(pid)
    mid = (length - 1) / 2
    key = "%s_%d" % (pid, n)
    BRIDGES[key] = dict(BRIDGES[p["of"]], axis=p["axis"], rim=length - 1, water=p["water"], depth=p["depth"], deck=DECK, flag=0.085, look=n, off=middle(pid),
                        **{"over": 0.6, **{k: p[k] for k in OWN if k in p}})
    site = Site(key)
    site.id = p["of"]
    site.build()
    if p["of"] == "packhorse":
        footing(site, pid)
    D = p["depth"]
    if p["of"] == "clapper":                                                    # white water at the piers' noses and tails
        weak = 0.95 if p["axis"] == "x" else 0.6                                # (the y ones stand in the marsh's slow creek)
        spots = [(s, t, 0.44, 0.62, weak) for s in (-0.98, 0.98) for t in (-0.15 - DECK * U / 2, 0.15 + DECK * U / 2)]
    elif p["of"] == "packhorse":                                                # where the arch meets the stream, down-screen: all that shows
        spots = [(site.O + q * (site.W + p["spring"] + 0.25), DECK * U / 2 + 0.25, 0.42, 0.4, 0.8) for q in (-1, 1)]
    else:
        spots = [(s, t, 0.26, 0.34, 0.9) for s, t, _ in site.wakes]
    ang = np.linspace(0, 2 * math.pi, 64, endpoint=False)
    for i, (s, t, rx, ry, most) in enumerate(spots):                            # a soft swirl, its edge drawn in and out, never a wedge
        lobes = 0.78 + 0.14 * np.sin(2 * ang + 1.9 * i + n) + 0.12 * np.sin(3 * ang + 2.7 * i)
        rr.disc(site.parts, "foam", "foam", site.P(s, t, 0), rx, ry, np.array([0.05, 0.4, 0.7, 0.95, 1.2, 1.5, 1.9]),
                most * lobes[:, None] * np.array([0.95, 0.95, 0.85, 0.65, 0.45, 0.22, 0.0])[None], 0.8, 0.012)
    k = math.sqrt(0.5)
    M = np.array([[k, k, 0], [-k, k, 0], [0, 0, 1]]) if p["axis"] == "x" else np.array([[-k, k, 0], [-k, -k, 0], [0, 0, 1]])
    V = np.concatenate([q[1] for q in site.parts.list]) @ M.T - np.array([0, 0, D])
    sx, sy = V[:, 0] * PX_X, -(V[:, 1] * math.sin(ELEV) + V[:, 2] * math.cos(ELEV)) * PX_X
    left, top = int(-sx.min()) + 40, int(-sy.min()) + 70
    sc = rb.new_scene(int(left + sx.max()) + 130, int(top + sy.max()) + 60, top, left, 1.0)
    sun, sky = rr.LIGHTS[rr.LIGHT]
    bpy.data.objects["sun"].data.energy = sun
    back = sc.world.node_tree.nodes["Background"]
    back.inputs["Strength"].default_value = sky
    fill = bpy.data.lights.new("fill", "SUN")                                   # (the kit's faint light from the camera's side)
    fill.energy, fill.use_shadow = rr.FILL, False
    fo = bpy.data.objects.new("fill", fill)
    fo.rotation_euler = (math.radians(50), 0.0, 0.0)
    sc.collection.objects.link(fo)
    tiles = os.path.join(ROOT, "tiles", "saltmere")
    imgs = {g: bpy.data.images.load(os.path.join(tiles, g + ".png")) for g in ("grass", "soil")}
    imgs["rock"] = bpy.data.images.load(rr.scan_image())
    mats = bridge_mats(imgs, photo, CACHE)
    if PIECES[pid]["axis"] == "x":                                              # (its near logs face the sun: the bark burnt pale)
        nt, new, put, op, mix = nodes(mats["bark"])
        bc, hs = nt.nodes["Principled BSDF"].inputs["Base Color"], new("ShaderNodeHueSaturation")
        src = bc.links[0].from_socket
        hs.inputs["Value"].default_value, hs.inputs["Saturation"].default_value = BARK_SUN, 1.15
        put(hs.inputs["Color"], src)
        put(bc, hs.outputs["Color"])
    n0 = len(sc.collection.objects)
    rr.make(site.parts, mats)
    objs = list(sc.collection.objects)[n0:]
    assert len(objs) == len(site.parts.list)
    if site.sheets:                                                             # T179: a stone bridge's road, in the map's own photos
        for g in ("dirt", "scree", "cobble"):
            imgs[g] = bpy.data.images.load(os.path.join(tiles, g + ".png"))
        lm = land_mat(dict(imgs, soil=imgs["dirt"], beds=imgs["scree"]))
        objs += [add_mesh(nm, v, f, lm, {"w": w_, "cob": cob}, Matrix(M.tolist()).to_4x4()) for nm, v, f, w_, cob in site.sheets]
    W = Matrix.Translation((0, 0, -D)) @ Matrix(M.tolist()).to_4x4()
    for o in objs:
        o.matrix_world = W
        if o.data.materials[0] == mats["slab"]:
            o.data.polygons.foreach_set("use_smooth", [False] * len(o.data.polygons))
    zs = section(pid)                                                           # the banks and the water, as the game's heights lay them
    ss = [-14.0] + [(i - mid) * U for i in range(length)] + [14.0]
    zs = [D] + zs + [D]
    G = np.array([site.P(s, t, z) for s, z in zip(ss, zs) for t in (-12.0, 12.0)])
    gm = bpy.data.materials.new("ground")
    gm.use_nodes = True
    gm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*props3d.GROUND_RGB, 1)
    gm.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 1.0
    me = bpy.data.meshes.new("ground")
    me.from_pydata(G.tolist(), [], [[2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1] for i in range(len(ss) - 1)])
    me.materials.append(gm)
    ground = bpy.data.objects.new("ground", me)
    ground.matrix_world = W
    sc.collection.objects.link(ground)
    sc.cycles.samples = samples = render_device.samples(32)
    sc.cycles.transparent_max_bounces = 16
    sc.cycles.sample_clamp_direct = sc.cycles.sample_clamp_indirect = 3.0
    if os.environ.get("BR_THREADS"):
        sc.render.threads_mode, sc.render.threads = "FIXED", int(os.environ["BR_THREADS"])
    path = os.path.join(tmp, key + ".png")
    sc.render.filepath = path

    def shot():
        bpy.ops.render.render(write_still=True)
        return Image.open(path).convert("RGBA").copy()
    ground.is_holdout = True
    rails = {q: {objs[i] for i in r} for q, r in site.rails.items()}
    out = {}
    for q in [""] + list(rails):                                                # the deck without its rails (their shadows on it), then each rail
        for o in objs:
            railed = any(o in r for r in rails.values())
            o.is_holdout = q != "" and not railed
            o.visible_camera = not railed if q == "" else (not railed or o in rails[q])
        out["_" + q if q else ""] = shot()
    ground.is_holdout, ground.is_shadow_catcher = False, True                   # then its shadow, the sun's and the contact's (render_passes' way)
    for o in objs:
        o.is_holdout, o.visible_camera = False, False
        if o.name.split(".")[0] == "foam":
            o.hide_render = True
    back.inputs["Strength"].default_value = 0.0
    fill.energy = 0.0
    a_sun = np.asarray(shot(), np.float32)[..., 3] / 255
    bpy.data.objects["sun"].data.energy = 0.0
    back.inputs["Color"].default_value, back.inputs["Strength"].default_value = (1, 1, 1, 1), 1.0
    sc.cycles.samples = samples * 2
    a_ao = np.clip((np.asarray(shot(), np.float32)[..., 3] / 255 - 0.1) / 0.9, 0, 1) ** 0.7
    shade = 1 - (1 - props3d.K_SUN * a_sun) * (1 - props3d.K_AO * a_ao)
    for ax in (0, 1):
        shade = np.apply_along_axis(lambda r: np.convolve(r, np.ones(3) / 3, mode="same"), ax, shade)
    shade = np.clip((shade - 0.03) / 0.97, 0, 1) * SUN_ALPHA
    h_, w_ = shade.shape                                                        # (T179: the wide faint dark round a tall one ran into the picture's edge)
    shade = shade * smooth(np.minimum(np.minimum(np.arange(w_), w_ - 1 - np.arange(w_))[None], np.minimum(np.arange(h_), h_ - 1 - np.arange(h_))[:, None]) / 40)
    A = np.asarray(out[""], np.float32) / 255                                    # baked under the deck: the game draws it as ground
    a = A[..., 3] + shade * (1 - A[..., 3])
    rgb = (A[..., :3] * A[..., 3:] + np.array(SUN_SHADE) * (shade * (1 - A[..., 3]))[..., None]) / np.maximum(a, 1e-4)[..., None]
    out[""] = Image.fromarray((np.clip(np.dstack([rgb, a]), 0, 1) * 255 + 0.5).astype(np.uint8), "RGBA")
    got = {}
    for q, im in out.items():
        x0, y0, x1, y1 = Image.fromarray(np.where(np.asarray(im)[..., 3] > 5, 255, 0).astype(np.uint8)).getbbox()
        im = im.crop((x0, y0, x1, y1))
        sharp = im.convert("RGB").filter(ImageFilter.UnsharpMask(radius=1, percent=50, threshold=0))
        sharp.putalpha(im.getchannel("A"))
        got[q] = (sharp, (left - x0, top - y0))
    print(pid, n, {q or "deck": v[0].size for q, v in got.items()}, flush=True)
    return got


SUN_ALPHA, SUN_SHADE = 0.56, (0.03, 0.04, 0.1)          # data/maps.gd's "sun" for Saltmere: the game's own shadows lie beside it
BARK_SUN = 0.36                # what is left of the bark's light on a bridge whose near side faces the sun


def pieces(ids, tmp):
    """Renders the pieces ("<id>" or one look, "<id>:<n>") into tiles/saltmere/rock_<id>_<n>[_far|_near].png. The numbers go into
    <tmp>/<id>_<n>.json, so looks can render side by side; `file_pieces` then writes data/props.gd once."""
    from render_buildings import OUT
    for one in ids:
        pid, _, only = one.partition(":")
        for n in [int(only)] if only else range(PIECES[pid]["looks"]):
            an = {}
            for q, (im, o) in piece(pid, n, tmp).items():
                im.save(os.path.join(OUT, "rock_%s_%d%s.png" % (pid, n, q)), optimize=True)
                an["saltmere/rock_%s_%d%s" % (pid, n, q)] = [o[0], o[1], 1.0]
            json.dump(an, open(os.path.join(tmp, "%s_%d.json" % (pid, n)), "w"))


def file_pieces(tmp):
    """data/props.gd: each picture's middle, the pieces' cells (rockfoot_: all planks) and rockdeck_: how he walks each."""
    import render_props3d as props3d
    A = props3d.load_data()
    for pid, p in PIECES.items():
        length = tiles_of(pid)
        A["saltmere/rockfoot_" + pid] = [length, DECK, "p" * DECK * length, 0, 0] if p["axis"] == "x" else [DECK, length, "p" * DECK * length, 0, 0]
        A["saltmere/rockdeck_" + pid] = [p["axis"], p["top"]] + ([walk(pid)] if walk(pid) else [])
        for n in range(p["looks"]):
            f = os.path.join(tmp, "%s_%d.json" % (pid, n))
            if os.path.exists(f):
                A.update(json.load(open(f)))
    props3d.save_data(A)


def sites():
    """Print what data/world_saltmere.gd holds at each bridge's spot beside what the bridge needs, and today's plank crossings
    (no Blender). Measured across the river's own line (province_base.py's RIVERS): the wet tiles, then the land's rise over
    the water at the bridge's rim and 12 tiles out, up-screen and down-screen of it. A bridge runs across its river: TURN
    where the river there runs along the bridge as drawn (its `axis`), so it must be rendered with the other axis."""
    import province_base as pb
    src = open(os.path.join(ROOT, "data", "world_saltmere.gd")).read()

    def rows(name):
        i = src.index("const %s := [" % name)
        return [x.replace('\\\\', '\\').replace('\\"', '"') for x in re.findall(r'"((?:[^"\\]|\\.)*)"', src[i:src.index("\n]", i)])]
    al = re.search(r'const ALPHA := "([^"]+)"', open(os.path.join(ROOT, "elevation.gd")).read()).group(1)
    G = np.array([list(x) for x in rows("ROWS")])
    H = np.array([[al.index(x[2 * i]) * 64 + al.index(x[2 * i + 1]) for i in range(len(x) // 2)] for x in rows("HEIGHTS")]) / 100
    lines = {k: pb.resample(pb.chaikin(v["pts"], 2), 0.5)[0] for k, v in pb.RIVERS.items()}
    print("%-10s %-10s %-9s | needs: rim water drop | today: water  rise at the rims  12 tiles out (far, near; m)" % ("bridge", "tile", "river"))
    for bid, b in BRIDGES.items():
        x, y = (int(v) for v in re.search(r"\((\d+), (\d+)\)", b["at"]).groups())
        key = min(lines, key=lambda k: np.hypot(*(lines[k] - (x, y)).T).min())
        L = lines[key]
        i = int(np.argmin(np.hypot(*(L - (x, y)).T)))
        t = L[min(i + 6, len(L) - 1)] - L[max(i - 6, 0)]
        n = np.array([-t[1], t[0]]) / np.hypot(*t)
        n = n if n.sum() > 0 else -n                                            # toward the camera: + is the near side
        at = lambda a, d: a[tuple(np.clip(np.round((L[i] + n * d)[::-1]).astype(int), 0, np.array(a.shape) - 1))]
        d = [0.0, 0.0]                                                          # the run of wet tiles through the river's line
        for k, sg in enumerate((-1, 1)):
            while d[k] < 12 and at(G, sg * (d[k] + 0.25)) in "~+":
                d[k] += 0.25
        wet = [(np.hypot(u - x, v - y), H[v, u]) for v in range(y - 5, y + 6) for u in range(x - 5, x + 6) if G[v, u] == "~"]   # the water
        bed = min(wet)[1] if wet else at(H, 0)                                  # beside today's planks (they lie from bank to bank)
        rise = [at(H, sg * q) - bed for q in (b["rim"] / 2 + 0.5, 12) for sg in (-1, 1)]
        sea = [w for w, sg in (("far", -1), ("near", 1)) if any(at(G, sg * q) in "~" for q in np.arange(d[sg > 0] + 0.5, b["rim"] / 2 + 3, 0.5))]
        flag = ("  TURN" if (abs(t[0]) > abs(t[1])) != (b["axis"] == "y") else "") + "".join("  WATER BEHIND the %s bank" % w for w in sea)
        print("%-10s (%d, %d) %-9s |        %3g %5g %4.1f | %12.1f  %4.1f, %4.1f       %4.1f, %4.1f%s" % (bid, x, y, key, b["rim"], b["water"], b["depth"], sum(d), *rise, flag))
    left = {(x, y) for y, x in zip(*np.where(G == "+"))}
    print("today's planks ('+'):")
    while left:
        grp, todo = [], [left.pop()]
        while todo:
            x, y = todo.pop()
            grp.append((x, y))
            for q in [(x + a, y + c) for a in (-1, 0, 1) for c in (-1, 0, 1)]:
                if q in left:
                    left.remove(q)
                    todo.append(q)
        g = np.array(grp)
        print("  (%d, %d)-(%d, %d), %d tiles" % (*g.min(0), *g.max(0), len(g)))


if __name__ == "__main__":
    args = sys.argv[1:]
    if "--sites" in args:
        sites()
        sys.exit()
    if "--pieces" in args or "--file" in args:                                  # T178: the game's own
        work = args[args.index("--work") + 1]
        os.makedirs(work, exist_ok=True)
        if "--pieces" in args:
            pieces([a for a in args if a.partition(":")[0] in PIECES] or list(PIECES), work)
        else:
            file_pieces(work)
        sys.exit()
    out = args[args.index("--out") + 1]
    ids = [a for a in args if a in BRIDGES] or list(BRIDGES)
    os.makedirs(out, exist_ok=True)
    if "--sheet" in args:
        import bridge_sheet
        bridge_sheet.sheet(out, "--review" in args)
    else:
        for bid in ids:
            render(bid, out, "--draft" in args)
