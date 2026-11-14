#!/usr/bin/env python3
"""Generates prop sprites into tiles/<theme>/prop_<name>_<n>.png.

Painterly, outline-free placeholders: foliage is shaded from noise and fake
normals (light from the upper left), and wood/stone/roof surfaces are mapped
with CC0 Poly Haven photos (see tools/polyhaven.py).

Each image's ground point (where it touches the floor) is 12 px above the
bottom edge, horizontally centred; main.gd lines that point up with the tile
centre (PROP_BASE). Replace any PNG with real art of the same name, keeping
that ground point. Re-run to regenerate (overwrites):

    python3 tools/gen_props.py

cave_mouth.png is different: it is stretched over a cliff face 2 tiles wide,
so it fills the whole image edge to edge.
"""
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from polyhaven import photo  # noqa: E402

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tiles")
K = 2                      # supersampling
BASE = 12                  # ground point above the bottom edge (matches PROP_BASE)
LIGHT = np.array([-0.55, -0.65, 0.52])
LIGHT = LIGHT / np.linalg.norm(LIGHT)
_tex = {}


def tex(asset, size=256, level=None):
    key = (asset, size, level)
    if key not in _tex:
        a = np.asarray(photo(asset).resize((size, size), Image.LANCZOS)).astype(float) / 255
        if level:
            a = a * (level / max(a.mean(), 1e-3))
        _tex[key] = np.clip(a, 0, 1)
    return _tex[key]


# ------------------------------------------------------------------ canvas helpers

class Canvas:
    def __init__(self, w, h):
        self.w, self.h = w * K, h * K
        self.rgb = np.zeros((self.h, self.w, 3))
        self.a = np.zeros((self.h, self.w))
        self.ys, self.xs = np.mgrid[0:self.h, 0:self.w].astype(float)
        self.gx = w // 2                  # ground point, in output pixels
        self.gy = h - BASE

    def p(self, x, y):
        """Output-pixel coordinates -> supersampled coordinates."""
        return x * K, y * K

    def put(self, mask, rgb, alpha=1.0):
        m = np.clip(mask, 0, 1) * alpha
        if np.ndim(rgb) == 1:
            rgb = np.asarray(rgb)[None, None, :]
        self.rgb = self.rgb * (1 - m[..., None]) + rgb * m[..., None]
        self.a = self.a + m * (1 - self.a)

    def shadow(self, rx, ry, strength=0.45):
        cx, cy = self.p(self.gx, self.gy)
        d = ((self.xs - cx) / (rx * K)) ** 2 + ((self.ys - cy) / (ry * K)) ** 2
        m = np.clip(1.0 - d, 0, 1) ** 1.5 * strength
        self.put(m, np.zeros(3))

    def save(self, theme, name):
        img = np.dstack([np.clip(self.rgb, 0, 1), np.clip(self.a, 0, 1)])
        im = Image.fromarray((img * 255).astype(np.uint8), "RGBA")
        im = im.resize((self.w // K, self.h // K), Image.LANCZOS)
        os.makedirs(os.path.join(ROOT, theme), exist_ok=True)
        im.save(os.path.join(ROOT, theme, name + ".png"), optimize=True)


def noise(h, w, cell, rng):
    gh, gw = max(2, h // cell + 2), max(2, w // cell + 2)
    g = Image.fromarray((rng.random((gh, gw)) * 255).astype(np.uint8))
    big = g.resize((gw * cell, gh * cell), Image.BICUBIC)
    return np.asarray(big).astype(float)[:h, :w] / 255


def fbm(h, w, rng, cells=(48, 24, 12, 6, 3)):
    out = np.zeros((h, w))
    amp, tot = 1.0, 0.0
    for c in cells:
        out += amp * noise(h, w, max(1, c * K), rng)
        tot += amp
        amp *= 0.55
    return out / tot


def poly_mask(cv, pts):
    m = Image.new("L", (cv.w, cv.h), 0)
    ImageDraw.Draw(m).polygon([(x * K, y * K) for x, y in pts], fill=255)
    return np.asarray(m).astype(float) / 255


def quad(cv, o, u, v, texture, reps=(1.0, 1.0), shade=1.0, alpha=1.0, clip=None):
    """Paints a textured parallelogram: corner o, edges u and v (output px)."""
    o, u, v = (np.asarray(t, float) * K for t in (o, u, v))
    det = u[0] * v[1] - u[1] * v[0]
    if abs(det) < 1e-6:
        return
    px, py = cv.xs - o[0], cv.ys - o[1]
    a = (px * v[1] - py * v[0]) / det
    b = (u[0] * py - u[1] * px) / det
    inside = (a >= 0) & (a < 1) & (b >= 0) & (b < 1)
    if clip is not None:
        inside = inside & (clip > 0.5)
    th, tw, _ = texture.shape
    tx = ((a * reps[0]) % 1.0 * tw).astype(int).clip(0, tw - 1)
    ty = ((b * reps[1]) % 1.0 * th).astype(int).clip(0, th - 1)
    col = texture[ty, tx] * (shade if np.ndim(shade) == 0 else shade[..., None])
    cv.put(inside.astype(float), col, alpha)


def cylinder(cv, cx, top, bottom, r, texture, reps=(2.0, 1.0), ry=None, dark=0.45):
    """Vertical textured cylinder (barrel, well, trunk) with side lighting."""
    ry = ry if ry is not None else r * 0.35
    cxk, rk = cx * K, r * K
    dx = (cv.xs - cxk) / rk
    body = (np.abs(dx) < 1) & (cv.ys >= top * K) & (cv.ys <= bottom * K + ry * K * np.sqrt(np.clip(1 - dx ** 2, 0, 1)))
    ang = np.arcsin(np.clip(dx, -1, 1))
    nx = np.sin(ang)
    nz = np.cos(ang)
    lam = np.clip(nx * LIGHT[0] + nz * LIGHT[2] + 0.35, 0, 1.3)
    shade = dark + (1 - dark) * lam
    th, tw, _ = texture.shape
    u = ((ang / math.pi + 0.5) * reps[0] % 1 * tw).astype(int).clip(0, tw - 1)
    v = (((cv.ys - top * K) / max(1, (bottom - top) * K)) * reps[1] % 1 * th).astype(int).clip(0, th - 1)
    cv.put(body.astype(float), texture[v, u] * shade[..., None])


def canopy(cv, blobs, dark, light, rng, ragged=0.35, leafiness=0.7):
    """Foliage: union of noisy spheres, lit from the upper left, with leafy edges."""
    h, w = cv.h, cv.w
    n_edge = fbm(h, w, rng, cells=(10, 5, 3))
    n_leaf = fbm(h, w, rng, cells=(6, 3, 2))
    zbuf = np.full((h, w), -1e9)
    nx = np.zeros((h, w))
    ny = np.zeros((h, w))
    nz = np.zeros((h, w))
    inside_any = np.zeros((h, w), bool)
    for cx, cy, r in blobs:
        dx = (cv.xs - cx * K) / (r * K)
        dy = (cv.ys - cy * K) / (r * K)
        d2 = dx * dx + dy * dy
        limit = (1.0 + ragged * (n_edge - 0.5) * 2) ** 2
        inside = d2 < limit
        z = np.sqrt(np.clip(1 - d2, 0, 1)) * r + cy * 0.6
        win = inside & (z > zbuf)
        zbuf = np.where(win, z, zbuf)
        nz_b = np.sqrt(np.clip(1 - d2, 0.05, 1))
        nx = np.where(win, dx, nx)
        ny = np.where(win, dy, ny)
        nz = np.where(win, nz_b, nz)
        inside_any |= inside
    lam = np.clip(nx * LIGHT[0] + ny * LIGHT[1] + nz * LIGHT[2], 0, 1)
    top = min(cy - r for cx, cy, r in blobs) * K
    bot = max(cy + r for cx, cy, r in blobs) * K
    ao = 0.55 + 0.45 * np.clip(1 - (cv.ys - top) / max(1, bot - top), 0, 1)
    leaf = (1 - leafiness) + leafiness * np.clip((n_leaf - 0.3) * 2.2, 0, 1)
    k = np.clip(lam * ao * leaf, 0, 1)[..., None]
    col = np.asarray(dark)[None, None, :] * (1 - k) + np.asarray(light)[None, None, :] * k
    # thin out the very edge so the silhouette reads as leaves, not a cut-out
    edge_alpha = np.where(n_leaf > 0.35, 1.0, 0.0)
    alpha = inside_any * np.where(nz < 0.35, edge_alpha, 1.0)
    cv.put(alpha.astype(float), col)


# ------------------------------------------------------------------ nature

def tree(rng):
    cv = Canvas(230, 240)
    gx, gy = cv.gx, cv.gy
    cv.shadow(54, 18)
    bark = tex("bark_brown_02", 128, 0.32)
    lean = rng.normal() * 4
    for i, (w0, w1) in enumerate([(9, 6)]):
        trunk = poly_mask(cv, [(gx - w0, gy), (gx - w1 + lean, gy - 95), (gx + w1 + lean, gy - 95), (gx + w0 + 1, gy)])
        dx = (cv.xs - gx * K) / (w0 * K)
        shade = 0.45 + 0.55 * np.clip(0.6 - dx * 0.5, 0, 1)
        th, tw, _ = bark.shape
        col = bark[(cv.ys / 2).astype(int) % th, (cv.xs / 2).astype(int) % tw] * shade[..., None]
        cv.put(trunk, col)
    for side in (-1, 1):   # a couple of branches into the crown
        br = poly_mask(cv, [(gx + lean, gy - 70), (gx + lean + side * 30, gy - 115), (gx + lean + side * 34, gy - 112), (gx + lean + side * 4, gy - 64)])
        cv.put(br, bark[0:1, 0:1].mean(axis=(0, 1)) * 0.6)
    blobs = []
    cx0, cy0 = gx + lean, gy - 130
    for _ in range(22):
        a = rng.random() * math.tau
        r = rng.random() ** 0.6 * 52
        blobs.append((cx0 + math.cos(a) * r * 1.2, cy0 + math.sin(a) * r * 0.8, 22 + rng.random() * 18))
    blobs.append((cx0, cy0 + 34, 26))   # low centre clump hides the fork
    hue = rng.random()
    dark = (0.06, 0.09 + 0.02 * hue, 0.05)
    light = (0.36 + 0.06 * hue, 0.42, 0.20)
    canopy(cv, blobs, dark, light, rng)
    return cv


def pine(rng):
    cv = Canvas(150, 250)
    gx, gy = cv.gx, cv.gy
    cv.shadow(42, 14)
    bark = tex("bark_brown_02", 128, 0.25)
    trunk = poly_mask(cv, [(gx - 6, gy), (gx - 4, gy - 60), (gx + 4, gy - 60), (gx + 7, gy)])
    cv.put(trunk, bark[(cv.ys / 2).astype(int) % 128, (cv.xs / 2).astype(int) % 128] * 0.7)
    n = fbm(cv.h, cv.w, rng, cells=(8, 4, 2))
    streak = noise(cv.h, cv.w, 3, rng)
    dark = np.array([0.04, 0.07, 0.06])
    light = np.array([0.20, 0.28, 0.20])
    layers = [(gy - 30, 58), (gy - 72, 50), (gy - 110, 40), (gy - 145, 30), (gy - 175, 19)]
    for i, (by, half) in enumerate(layers):
        top = by - 85 if i < len(layers) - 1 else by - 70
        # ragged bottom edge
        rag = (n - 0.5) * 16
        m = poly_mask(cv, [(gx - half, by), (gx, top), (gx + half, by)])
        below = cv.ys > (by * K + rag * K)
        m = m * (~below)
        dx = (cv.xs - gx * K) / (half * K)
        lam = np.clip(0.55 - dx * 0.45 + (streak - 0.5) * 0.5, 0, 1)
        vert = np.clip((cv.ys - top * K) / max(1, (by - top) * K), 0, 1)
        k = np.clip(lam * (0.5 + 0.5 * vert ** 0.5) * (0.6 + 0.6 * n), 0, 1)[..., None]
        cv.put(m, dark * (1 - k) + light * k)
    return cv


def bush(rng):
    cv = Canvas(110, 90)
    gx, gy = cv.gx, cv.gy
    cv.shadow(36, 11)
    blobs = [(gx + rng.normal() * 14, gy - 20 + rng.normal() * 5, 13 + rng.random() * 8) for _ in range(7)]
    canopy(cv, blobs, (0.05, 0.08, 0.04), (0.30, 0.37, 0.17), rng, ragged=0.4)
    if rng.random() < 0.5:
        for _ in range(6):
            x, y = gx + rng.normal() * 14, gy - 22 + rng.normal() * 7
            d = ((cv.xs - x * K) ** 2 + (cv.ys - y * K) ** 2) < (2.0 * K) ** 2
            cv.put(d.astype(float), np.array([0.42, 0.12, 0.14]))
    return cv


def haystack(rng):
    cv = Canvas(120, 100)
    gx, gy = cv.gx, cv.gy
    cv.shadow(48, 13)
    dx = (cv.xs - gx * K) / (46 * K)
    dy = (cv.ys - (gy - 8) * K) / (62 * K)
    m = ((dx * dx + dy * dy) < 1) & (cv.ys < gy * K + 4 * K)
    nz = np.sqrt(np.clip(1 - dx * dx - dy * dy, 0, 1))
    lam = np.clip(dx * LIGHT[0] + dy * LIGHT[1] + nz * LIGHT[2], 0, 1)
    straw = noise(cv.h, cv.w, 2, rng) * 0.5 + noise(cv.h, cv.w, 5, rng) * 0.5
    k = np.clip(lam * (0.6 + 0.6 * straw), 0, 1)[..., None]
    col = np.array([0.20, 0.15, 0.07]) * (1 - k) + np.array([0.62, 0.52, 0.30]) * k
    cv.put(m.astype(float), col)
    return cv


def scarecrow(rng):
    cv = Canvas(90, 140)
    gx, gy = cv.gx, cv.gy
    cv.shadow(18, 6)
    wood = tex("wood_planks_dirt", 64, 0.26)
    quad(cv, (gx - 3, gy - 105), (6, 0), (0, 105), wood, shade=0.8)
    quad(cv, (gx - 32, gy - 80), (64, 0), (0, 5), wood, reps=(4, 1), shade=0.7)
    cloth = noise(cv.h, cv.w, 3, rng)
    m = poly_mask(cv, [(gx - 22, gy - 84), (gx + 22, gy - 84), (gx + 17, gy - 44), (gx - 17, gy - 44)])
    dx = (cv.xs - gx * K) / (22 * K)
    k = np.clip(0.75 - dx * 0.35, 0.3, 1) * (0.8 + 0.3 * cloth)
    cv.put(m, np.array([0.33, 0.20, 0.15]) * k[..., None])
    hd = (((cv.xs - gx * K) / (10 * K)) ** 2 + ((cv.ys - (gy - 95) * K) / (11 * K)) ** 2) < 1
    cv.put(hd.astype(float), np.array([0.55, 0.47, 0.32]) * np.clip(0.8 - dx * 0.4, 0.4, 1)[..., None])
    hat = poly_mask(cv, [(gx - 21, gy - 101), (gx + 21, gy - 101), (gx + 8, gy - 107), (gx, gy - 122), (gx - 8, gy - 107)])
    cv.put(hat, np.array([0.42, 0.34, 0.20]) * (0.7 + 0.4 * cloth[..., None]))
    return cv


# ------------------------------------------------------------------ town

def well(rng):
    cv = Canvas(130, 160)
    gx, gy = cv.gx, cv.gy
    cv.shadow(46, 15)
    stone = tex("castle_wall_slates", 128, 0.42)
    wood = tex("weathered_brown_planks", 128, 0.26)
    roof = tex("grey_roof_tiles", 128, 0.3)
    cylinder(cv, gx, gy - 36, gy, 38, stone, reps=(3, 1), ry=12)
    rim = (((cv.xs - gx * K) / (38 * K)) ** 2 + ((cv.ys - (gy - 36) * K) / (12 * K)) ** 2) < 1
    cv.put(rim.astype(float), stone[(cv.ys).astype(int) % 128, (cv.xs).astype(int) % 128] * 1.1)
    hole = (((cv.xs - gx * K) / (30 * K)) ** 2 + ((cv.ys - (gy - 36) * K) / (8.5 * K)) ** 2) < 1
    cv.put(hole.astype(float), np.array([0.03, 0.04, 0.05]))
    for x in (gx - 33, gx + 30):
        quad(cv, (x, gy - 104), (5, 0), (0, 70), wood, shade=0.75 if x < gx else 0.5)
    quad(cv, (gx - 34, gy - 98), (68, 0), (0, 4), wood, reps=(3, 1), shade=0.6)
    quad(cv, (gx - 50, gy - 98), (50, -32), (0, 8), roof, reps=(2, 0.3), shade=0.85)
    quad(cv, (gx, gy - 130), (50, 32), (0, 8), roof, reps=(2, 0.3), shade=0.6)
    quad(cv, (gx - 1, gy - 98), (2, 0), (0, 38), np.full((2, 2, 3), 0.2))
    bucket = tex("weathered_brown_planks", 32, 0.3)
    cylinder(cv, gx, gy - 62, gy - 50, 7, bucket, ry=2.5)
    return cv


def lamppost(rng):
    cv = Canvas(50, 160)
    gx, gy = cv.gx, cv.gy
    cv.shadow(11, 4)
    iron = np.full((8, 8, 3), 0.14)
    cylinder(cv, gx, gy - 115, gy, 3, iron, ry=1, dark=0.3)
    cylinder(cv, gx, gy - 8, gy, 7, iron, ry=2.5, dark=0.3)
    glass = poly_mask(cv, [(gx - 10, gy - 117), (gx + 10, gy - 117), (gx + 8, gy - 142), (gx - 8, gy - 142)])
    gk = np.clip(1 - np.abs(cv.xs - gx * K) / (12 * K), 0, 1)[..., None]
    cv.put(glass, np.array([0.55, 0.42, 0.22]) * (0.6 + 0.6 * gk))
    cap = poly_mask(cv, [(gx - 12, gy - 142), (gx + 12, gy - 142), (gx, gy - 152)])
    cv.put(cap, np.array([0.12, 0.12, 0.12]))
    return cv


def stall(rng, cloth):
    cv = Canvas(160, 150)
    gx, gy = cv.gx, cv.gy
    cv.shadow(60, 17)
    wood = tex("weathered_brown_planks", 128, 0.28)
    quad(cv, (gx - 58, gy - 34), (116, 0), (0, 34), wood, reps=(2, 0.5), shade=0.7)
    quad(cv, (gx - 58, gy - 40), (116, 0), (0, 6), wood, reps=(3, 0.1), shade=0.95)
    goods = [(0.42, 0.16, 0.12), (0.50, 0.40, 0.18), (0.28, 0.34, 0.16), (0.36, 0.26, 0.32)]
    for k in range(18):
        x = gx - 52 + (k % 9) * 13 + rng.normal()
        y = gy - 43 - (k // 9) * 5
        col = np.asarray(goods[int(rng.integers(len(goods)))])
        d = ((cv.xs - x * K) / (5.5 * K)) ** 2 + ((cv.ys - y * K) / (4.5 * K)) ** 2
        nz = np.sqrt(np.clip(1 - d, 0, 1))
        lam = np.clip(nz * 0.7 + ((cv.xs - x * K) / (5.5 * K)) * LIGHT[0] * 0.6, 0.25, 1)
        cv.put((d < 1).astype(float), col * lam[..., None])
    for x in (gx - 56, gx + 52):
        quad(cv, (x, gy - 108), (5, 0), (0, 76), wood, shade=0.6)
    stripes = 8
    folds = noise(cv.h, cv.w, 3, rng)
    for k in range(stripes):
        x0 = gx - 66 + k * 132 / stripes
        col = np.asarray(cloth if k % 2 == 0 else (0.62, 0.58, 0.48))
        m = poly_mask(cv, [(x0, gy - 112), (x0 + 132 / stripes, gy - 112), (x0 + 132 / stripes + 4, gy - 88), (x0 + 4, gy - 88)])
        vert = np.clip((cv.ys - (gy - 112) * K) / (24 * K), 0, 1)
        sag = 0.75 + 0.25 * np.sin((cv.xs - x0 * K) / (132 / stripes * K) * math.pi)
        k2 = (sag * (0.95 - 0.35 * vert) * (0.85 + 0.25 * folds))[..., None]
        cv.put(m, col * k2)
    return cv


def barrel(rng):
    cv = Canvas(56, 70)
    gx, gy = cv.gx, cv.gy
    cv.shadow(19, 6)
    wood = tex("wood_planks_dirt", 128, 0.3)
    cylinder(cv, gx, gy - 46, gy, 17, wood, reps=(2, 1), ry=6)
    for y in (gy - 38, gy - 10):
        band = (np.abs(cv.ys - y * K) < 1.6 * K) & (np.abs(cv.xs - gx * K) < 17 * K)
        cv.put(band.astype(float), np.array([0.10, 0.10, 0.10]))
    top = (((cv.xs - gx * K) / (16 * K)) ** 2 + ((cv.ys - (gy - 46) * K) / (5.5 * K)) ** 2) < 1
    cv.put(top.astype(float), wood[(cv.ys).astype(int) % 128, (cv.xs).astype(int) % 128] * 0.8)
    return cv


def crates(rng):
    cv = Canvas(100, 100)
    gx, gy = cv.gx, cv.gy
    cv.shadow(40, 12)
    wood = tex("weathered_brown_planks", 128, 0.32)

    def box(cx, base, s, hgt):
        # isometric box: right face, left face, top
        hw, hh = s, s * 2 / 3
        quad(cv, (cx, base), (hw, -hh), (0, -hgt), wood, reps=(1, 1), shade=0.55)          # right
        quad(cv, (cx - hw, base - hh), (hw, hh), (0, -hgt), wood, reps=(1, 1), shade=0.8)   # left
        quad(cv, (cx - hw, base - hh - hgt), (hw, hh), (hw, -hh), wood, reps=(1, 1), shade=1.0)  # top
    box(gx - 14, gy, 16, 24)
    box(gx + 16, gy + 2, 15, 22)
    box(gx + 1, gy - 22, 14, 20)
    return cv


def ship(rng):
    cv = Canvas(380, 320)
    gx, gy = cv.gx, cv.gy
    wl = gy - 20
    hull = tex("weathered_brown_planks", 128, 0.24)
    deck = tex("weathered_planks", 128, 0.32)
    sail_n = noise(cv.h, cv.w, 6, rng)
    # wake / foam
    foam = (((cv.xs - gx * K) / (175 * K)) ** 2 + ((cv.ys - (wl + 6) * K) / (34 * K)) ** 2) < 1
    cv.put(foam.astype(float), np.array([0.5, 0.56, 0.56]), 0.25)
    # hull side (long diagonal) and deck
    # side of the hull: rounded stern on the left, pointed bow on the right
    side = poly_mask(cv, [(gx - 160, wl - 72), (gx + 120, wl - 8), (gx + 178, wl - 30), (gx + 150, wl + 6),
                          (gx + 110, wl + 20), (gx - 120, wl - 32), (gx - 150, wl - 44)])
    quad(cv, (gx - 170, wl - 80), (360, 82), (0, 50), hull, reps=(6, 1), shade=0.62, clip=side)
    deckm = poly_mask(cv, [(gx - 160, wl - 72), (gx + 120, wl - 8), (gx + 178, wl - 30), (gx + 140, wl - 34),
                           (gx - 128, wl - 94), (gx - 158, wl - 86)])
    quad(cv, (gx - 170, wl - 100), (360, 82), (0, 40), deck, reps=(6, 1), shade=0.9, clip=deckm)
    rail = Image.new("L", (cv.w, cv.h), 0)
    ImageDraw.Draw(rail).line([((gx - 160) * K, (wl - 72) * K), ((gx + 120) * K, (wl - 8) * K), ((gx + 178) * K, (wl - 30) * K)], fill=255, width=3 * K)
    cv.put(np.asarray(rail) / 255, np.array([0.12, 0.09, 0.06]))
    # darker band at the waterline
    band = side * np.clip(((cv.ys - (wl - 30) * K) - (cv.xs - (gx - 150) * K) * 0.22) / (14 * K), 0, 1)
    cv.rgb *= 1 - 0.45 * band[..., None]
    mastwood = tex("bark_brown_02", 64, 0.22)
    for mx, my, hgt in [(gx - 50, wl - 56, 210), (gx + 55, wl - 30, 180)]:
        cylinder(cv, mx, my - hgt, my, 4, mastwood, ry=1.5)
        quad(cv, (mx - 46, my - hgt + 28), (92, 16), (0, 4), mastwood, shade=0.7)
        o = (mx - 42, my - hgt + 32)
        u = (86, 15)
        v = (6, hgt - 90)
        n = sail_n
        quad(cv, o, u, v, np.dstack([0.58 + 0.12 * n, 0.55 + 0.11 * n, 0.46 + 0.1 * n]) * 1.0, shade=1.0)
        # belly shading across the sail
        across = np.clip(((cv.xs - o[0] * K) / (u[0] * K)), 0, 1)
        belly = 0.65 + 0.35 * np.sin(across * math.pi)
        m = poly_mask(cv, [o, (o[0] + u[0], o[1] + u[1]), (o[0] + u[0] + v[0], o[1] + u[1] + v[1]), (o[0] + v[0], o[1] + v[1])])
        cv.rgb *= np.where(m[..., None] > 0, belly[..., None], 1.0)
    for a, b in [((gx - 50, wl - 266), (gx + 165, wl - 22)), ((gx - 50, wl - 266), (gx - 165, wl - 68)), ((gx + 55, wl - 210), (gx + 165, wl - 22))]:
        line = Image.new("L", (cv.w, cv.h), 0)
        ImageDraw.Draw(line).line([(a[0] * K, a[1] * K), (b[0] * K, b[1] * K)], fill=255, width=K)
        cv.put(np.asarray(line) / 255, np.array([0.08, 0.07, 0.06]), 0.8)
    return cv


def cave_mouth(rng):
    """Mapped onto a cliff face 2 tiles wide; fills the whole image."""
    W, H = 128, 96
    img = Image.new("RGBA", (W * 3, H * 3), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    arch = []
    for i in range(21):
        a = math.pi * i / 20
        r = 1 + rng.normal() * 0.05
        arch.append((W / 2 - math.cos(a) * 46 * r, H - math.sin(a) * 78 * r))
    rim = [(x + (x - W / 2) * 0.18, y - (H - y) * 0.12) for x, y in arch]
    d.polygon([(x * 3, y * 3) for x, y in rim], fill=(52, 46, 41, 255))
    d.polygon([(x * 3, y * 3) for x, y in arch], fill=(6, 5, 5, 255))
    inner = [(W / 2 + (x - W / 2) * 0.7, H - (H - y) * 0.75) for x, y in arch]
    glow = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(glow).polygon([(x * 3, y * 3) for x, y in inner], fill=(130, 50, 18, 110))
    img.alpha_composite(glow.filter(ImageFilter.GaussianBlur(30)))
    img = img.resize((W, H), Image.LANCZOS)
    os.makedirs(os.path.join(ROOT, "saltmere"), exist_ok=True)
    img.save(os.path.join(ROOT, "saltmere", "cave_mouth.png"), optimize=True)


if __name__ == "__main__":
    T = "saltmere"
    rng = np.random.default_rng(5)
    for i in range(3):
        tree(rng).save(T, "prop_tree_%d" % i)
    for i in range(2):
        pine(rng).save(T, "prop_pine_%d" % i)
        bush(rng).save(T, "prop_bush_%d" % i)
        haystack(rng).save(T, "prop_haystack_%d" % i)
    scarecrow(rng).save(T, "prop_scarecrow_0")
    well(rng).save(T, "prop_well_0")
    lamppost(rng).save(T, "prop_lamppost_0")
    stall(rng, (0.40, 0.14, 0.11)).save(T, "prop_stall_0")
    stall(rng, (0.18, 0.24, 0.32)).save(T, "prop_stall_1")
    # barrels and crates are now 3D renders (tools/render_props3d.py); these
    # procedural ones only stand in until that has been run
    if not os.path.exists(os.path.join(ROOT, T, "prop_barrel_0.png")):
        barrel(rng).save(T, "prop_barrel_0")
        crates(rng).save(T, "prop_crates_0")
    else:
        barrel(rng), crates(rng)   # keep the random sequence for the props after these
    ship(rng).save(T, "prop_ship_0")
    cave_mouth(rng)
    print("props written")
