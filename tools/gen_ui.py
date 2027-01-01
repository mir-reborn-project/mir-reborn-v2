#!/usr/bin/env python3
"""UI art for the start screen and HUD: ui/*.png (owner's pick, 2026-11-19).

Carved dark stone with gold filigree (style A of the mock-ups) in the phone
layout (style C): an ancient, embellished look, no steel and no rivets.
Everything is procedural: ornaments (scrolls, curls, beads, leaves, rosettes,
set gems) are drawn as masks, turned into height fields and lit from the
upper left (the game's sun); materials come from value noise. Sizes match
the layouts in tools/mockups/ui_preview.gd.
Run: python3 tools/gen_ui.py  (numpy, Pillow; fonts from fonts/).
"""
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = os.path.normpath(os.path.join(os.path.dirname(__file__), ".."))
FONTS = os.path.join(ROOT, "fonts")
OUT = os.path.join(ROOT, "ui")
LIGHT = np.array([-0.55, -0.65, 0.75])
LIGHT = LIGHT / np.linalg.norm(LIGHT)
TAU = 2 * np.pi
EMBER = (1.0, 0.42, 0.08)
AMBER = (1.0, 0.62, 0.18)
GARNET = (0.62, 0.06, 0.05)
JADE = (0.12, 0.45, 0.32)
SAPPHIRE = (0.10, 0.22, 0.70)


# ---------------------------------------------------------------- noise, shapes
def vnoise(w, h, cx, cy, seed):
    rng = np.random.default_rng(abs(int(seed)))
    cx, cy = max(1.0, cx), max(1.0, cy)
    gw, gh = int(w / cx) + 4, int(h / cy) + 4
    g = (rng.random((gh, gw)) * 255).astype(np.uint8)
    img = Image.fromarray(g).resize((int(gw * cx), int(gh * cy)), Image.BICUBIC)
    a = np.asarray(img, np.float32) / 255.0
    return a[int(cy):int(cy) + h, int(cx):int(cx) + w]


def fbm(w, h, cell, octaves=4, seed=0, ax=1.0, ay=1.0):
    t = np.zeros((h, w), np.float32)
    amp, tot = 1.0, 0.0
    for o in range(octaves):
        c = cell / 2 ** o
        t += amp * vnoise(w, h, c * ax, c * ay, seed * 31 + o)
        tot += amp
        amp *= 0.5
    t /= tot
    return (t - t.min()) / max(1e-6, t.max() - t.min())


def grid(w, h):
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    return x + 0.5, y + 0.5


def sd_rrect(x, y, x0, y0, x1, y1, r):
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    hw, hh = (x1 - x0) / 2, (y1 - y0) / 2
    qx = np.abs(x - cx) - (hw - r)
    qy = np.abs(y - cy) - (hh - r)
    return np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - r


def sd_circle(x, y, cx, cy, r):
    return np.hypot(x - cx, y - cy) - r


def sd_diamond(x, y, cx, cy, r):
    return (np.abs(x - cx) + np.abs(y - cy) - r) * 0.7071


def smooth(t):
    t = np.clip(t, 0, 1)
    return t * t * (3 - 2 * t)


def cover(sd):
    """Anti-aliased coverage of a signed distance (negative inside)."""
    return np.clip(0.5 - sd, 0, 1)


def bevel(sd, width):
    """Height rising from 0 at the edge to 1 at `width` px inside."""
    return smooth(-sd / width)


def blur(a, r):
    """Gaussian blur of a 0-1 mask (8-bit)."""
    if r <= 0:
        return a
    img = Image.fromarray(np.clip(a * 255, 0, 255).astype(np.uint8))
    return np.asarray(img.filter(ImageFilter.GaussianBlur(r)), np.float32) / 255.0


def _box(a, r, axis):
    pad = [(0, 0), (0, 0)]
    pad[axis] = (r + 1, r)
    c = np.cumsum(np.pad(a, pad, mode="edge"), axis=axis)
    if axis == 0:
        return (c[2 * r + 1:] - c[:-2 * r - 1]) / (2 * r + 1)
    return (c[:, 2 * r + 1:] - c[:, :-2 * r - 1]) / (2 * r + 1)


def fblur(a, r):
    """Float blur (three box passes, about gaussian)."""
    r = int(max(1, round(r / 1.7)))
    for _ in range(3):
        a = _box(_box(a, r, 0), r, 1)
    return a


def shade(hgt, strength):
    gy, gx = np.gradient(hgt)
    nx, ny = -gx * strength, -gy * strength
    n = np.sqrt(nx * nx + ny * ny + 1.0)
    d = (nx * LIGHT[0] + ny * LIGHT[1] + LIGHT[2]) / n
    return d / LIGHT[2]          # 1.0 on flat ground, >1 facing the light


def mix(a, b, t):
    t = t[..., None] if np.ndim(t) == 2 else t
    return np.asarray(a, np.float32) * (1 - t) + np.asarray(b, np.float32) * t


# ---------------------------------------------------------------- materials
def material(name, w, h, seed, hgt):
    """Returns (rgb, extra height, specular colour, specular power)."""
    top = max(1e-3, float(hgt.max()))
    low = 1 - smooth(hgt / top * 1.6)            # 1 in recesses, 0 on raised parts
    if name == "bronze":
        n1 = fbm(w, h, 26, 4, seed)
        pat = fbm(w, h, 40, 3, seed + 9)
        rgb = mix((0.17, 0.11, 0.06), (0.47, 0.32, 0.15), n1)
        rgb = mix(rgb, (0.14, 0.22, 0.17), np.clip(low * 0.55 + (pat - 0.55) * 0.8, 0, 0.75))
        return rgb, n1 * 0.12, (1.0, 0.78, 0.45), 12.0
    if name == "bone":
        n1 = fbm(w, h, 30, 4, seed)
        cracks = 1 - smooth(np.abs(fbm(w, h, 44, 3, seed + 3) - 0.5) * 55)
        rgb = mix((0.30, 0.26, 0.20), (0.60, 0.54, 0.43), n1)
        rgb = mix(rgb, (0.20, 0.16, 0.11), low * 0.55)
        rgb *= (1 - cracks * 0.4)[..., None]
        return rgb, n1 * 0.15 - cracks * 0.25, (0.95, 0.9, 0.8), 8.0
    if name == "brass":
        n1 = fbm(w, h, 24, 4, seed)
        tarn = smooth((fbm(w, h, 30, 3, seed + 9) - 0.5) * 3)
        rgb = mix((0.40, 0.28, 0.11), (0.66, 0.50, 0.22), n1)
        rgb = mix(rgb, (0.20, 0.23, 0.16), np.clip(tarn * 0.35 + low * 0.45, 0, 0.7))
        return rgb, n1 * 0.08, (1.0, 0.88, 0.58), 14.0
    if name == "gold":
        n1 = fbm(w, h, 20, 3, seed)
        rgb = mix((0.46, 0.32, 0.11), (0.80, 0.62, 0.27), n1)
        rgb = mix(rgb, (0.28, 0.18, 0.06), low * 0.4)
        return rgb, n1 * 0.05, (1.0, 0.93, 0.66), 26.0
    if name == "wood":         # weathered, sea-grey driftwood
        grain = fbm(w, h, 34, 5, seed, ax=7.0, ay=0.35)
        knots = smooth((fbm(w, h, 50, 2, seed + 2) - 0.8) * 8)
        rgb = mix((0.16, 0.145, 0.13), (0.42, 0.38, 0.32), grain)
        rgb = mix(rgb, (0.09, 0.07, 0.06), np.clip(knots * 0.6 + low * 0.35, 0, 0.8))
        rgb *= (0.8 + 0.2 * fbm(w, h, 90, 2, seed + 6))[..., None]
        return rgb, grain * 0.5, (0.55, 0.52, 0.48), 6.0
    if name == "stone":        # dark carved basalt
        n1 = fbm(w, h, 50, 4, seed)
        speck = vnoise(w, h, 1.5, 1.5, seed + 1)
        rgb = mix((0.075, 0.075, 0.085), (0.165, 0.16, 0.17), n1 * 0.75 + speck * 0.25)
        cracks = 1 - smooth(np.abs(fbm(w, h, 70, 3, seed + 8) - 0.5) * 70)
        rgb *= (1 - cracks * 0.4 - low * 0.25)[..., None]
        return rgb, n1 * 0.4 - cracks * 0.5 + speck * 0.15, (0.6, 0.6, 0.66), 10.0
    if name == "parchment":
        n1 = fbm(w, h, 60, 4, seed)
        stain = smooth((fbm(w, h, 80, 3, seed + 3) - 0.55) * 3)
        rgb = mix((0.56, 0.48, 0.35), (0.71, 0.63, 0.48), n1)
        rgb = mix(rgb, (0.42, 0.32, 0.20), stain * 0.35)
        rgb *= (0.92 + 0.08 * vnoise(w, h, 1.2, 1.2, seed + 2))[..., None]
        return rgb, n1 * 0.1, (0.3, 0.28, 0.25), 4.0
    if name == "lacquer":      # dark red-brown lacquered wood, for panel faces
        n1 = fbm(w, h, 40, 4, seed)
        grain = fbm(w, h, 30, 3, seed + 4, ax=6.0, ay=0.4)
        rgb = mix((0.055, 0.03, 0.025), (0.13, 0.07, 0.05), n1 * 0.5 + grain * 0.5)
        return rgb, grain * 0.1, (0.6, 0.45, 0.35), 20.0
    if name == "rope":
        n1 = fbm(w, h, 10, 3, seed)
        rgb = mix((0.22, 0.17, 0.10), (0.50, 0.42, 0.28), n1)
        return rgb, n1 * 0.2, (0.5, 0.45, 0.35), 4.0
    raise ValueError(name)


def render(name, alpha, hgt, seed=0, strength=6.0, spec_gain=1.0):
    """Lit RGBA float array for one material over a height field."""
    h, w = alpha.shape
    rgb, extra, spec_col, power = material(name, w, h, seed, hgt)
    full = hgt + extra * 0.25
    s = shade(full, strength)
    ao = np.clip(1 - np.maximum(fblur(full, 4) - full, 0) * 0.45, 0.35, 1)
    lit = rgb * (np.clip(s, 0.15, 2.2) * ao)[..., None]
    spec = np.clip(s - 1.0, 0, 1) ** (power / 8.0) * spec_gain
    lit = lit + np.asarray(spec_col, np.float32) * spec[..., None] * 0.55
    return np.dstack([np.clip(lit, 0, 1), alpha])


# ---------------------------------------------------------------- compositing
class Canvas:
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.x, self.y = grid(w, h)

    def put(self, rgba):
        a = (np.clip(rgba, 0, 1) * 255).astype(np.uint8)
        self.img = Image.alpha_composite(self.img, Image.fromarray(a, "RGBA"))

    def shadow(self, alpha, dx=3, dy=4, r=3.0, k=0.75):
        """Soft drop shadow of a shape, cast down-right (light from upper left)."""
        a = np.roll(np.roll(blur(alpha, r), dy, axis=0), dx, axis=1) * k
        self.put(np.dstack([np.zeros((self.h, self.w, 3), np.float32), a]))

    def glow(self, alpha, colour, r, k):
        a = np.clip(blur(alpha, r) * k, 0, 1)
        self.put(np.dstack([np.zeros((self.h, self.w, 3), np.float32) + colour, a]))

    def tint(self, mask, colour, k):
        self.put(np.dstack([np.zeros((self.h, self.w, 3), np.float32) + colour, np.clip(mask * k, 0, 1)]))

    def flat(self, mask, colour):
        self.put(np.dstack([np.zeros((self.h, self.w, 3), np.float32) + colour, np.clip(mask, 0, 1)]))

    def save(self, *path):
        p = os.path.join(OUT, *path)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        self.img.save(p, optimize=True)
        print("wrote", os.path.relpath(p, ROOT), self.img.size)


def save_np(path, rgba):
    p = os.path.join(OUT, *path)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    Image.fromarray((np.clip(rgba, 0, 1) * 255).astype(np.uint8), "RGBA").save(p, optimize=True)
    print("wrote", os.path.relpath(p, ROOT))


# ---------------------------------------------------------------- ornament masks
SS = 3   # masks are drawn 3x and box-filtered down


class Mask:
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.im = Image.new("L", (w * SS, h * SS), 0)
        self.d = ImageDraw.Draw(self.im)

    def dot(self, x, y, r, v=255):
        r = max(float(r), 0.3) * SS
        x, y = float(x) * SS, float(y) * SS
        self.d.ellipse((x - r, y - r, x + r, y + r), fill=v)

    def line(self, pts, w0, w1=None, v=255, ridges=0.0):
        """Stroke along pts, full width tapering from w0 to w1."""
        P = np.asarray(pts, np.float64)
        seg = np.hypot(*np.diff(P, axis=0).T)
        L = np.concatenate([[0.0], np.cumsum(seg)])
        if L[-1] <= 0:
            return
        n = max(2, int(L[-1] * SS * 0.9))
        s = np.linspace(0, L[-1], n)
        x = np.interp(s, L, P[:, 0])
        y = np.interp(s, L, P[:, 1])
        r = np.linspace(w0, w0 if w1 is None else w1, n) / 2
        if ridges:
            r = r * (1 + ridges * np.sin(s / 2.0))
        for xi, yi, ri in zip(x, y, r):
            self.dot(xi, yi, ri, v)

    def poly(self, pts, v=255):
        self.d.polygon([(float(x) * SS, float(y) * SS) for x, y in pts], fill=v)

    def rrect(self, x0, y0, x1, y1, r, v=255):
        self.d.rounded_rectangle((x0 * SS, y0 * SS, x1 * SS, y1 * SS), r * SS, fill=v)

    def get(self):
        return np.asarray(self.im.resize((self.w, self.h), Image.BOX), np.float32) / 255.0


def bezier(p0, p1, p2, p3, n=48):
    t = np.linspace(0, 1, n)[:, None]
    p0, p1, p2, p3 = (np.asarray(p, np.float64) for p in (p0, p1, p2, p3))
    return (1 - t) ** 3 * p0 + 3 * (1 - t) ** 2 * t * p1 + 3 * (1 - t) * t ** 2 * p2 + t ** 3 * p3


def spiral(c, r0, r1, turns, a0, cw=True):
    n = int(70 * turns + 12)
    t = np.linspace(0, 1, n)
    r = r0 * (r1 / r0) ** t
    a = a0 + (1 if cw else -1) * TAU * turns * t
    return np.stack([c[0] + r * np.cos(a), c[1] + r * np.sin(a)], 1)


def curl(start, c, r, a0, turns=1.1, cw=True, pull=0.5, end=0.2):
    """A stem from `start` flowing into a spiral round c (entering at angle a0)."""
    c = np.asarray(c, np.float64)
    s = np.asarray(start, np.float64)
    p0 = c + r * np.array([np.cos(a0), np.sin(a0)])
    sg = 1 if cw else -1
    tan = sg * np.array([-np.sin(a0), np.cos(a0)])
    k = np.linalg.norm(p0 - s) * pull
    stem = bezier(s, s + (p0 - s) * 0.3, p0 - tan * k, p0, 40)
    return np.concatenate([stem, spiral(c, r, r * end, turns, a0, cw)[1:]])


def mirror_x(pts, cx):
    p = np.asarray(pts, np.float64).copy()
    p[:, 0] = 2 * cx - p[:, 0]
    return p


def mirror_y(pts, cy):
    p = np.asarray(pts, np.float64).copy()
    p[:, 1] = 2 * cy - p[:, 1]
    return p


def leaf(m, base, ang, length, width, bend=0.15):
    t = np.linspace(0, 1, 28)
    d = np.array([np.cos(ang), np.sin(ang)])
    nrm = np.array([-d[1], d[0]])
    centre = np.asarray(base, np.float64) + np.outer(t * length, d) + np.outer(np.sin(t * np.pi) * bend * length, nrm)
    half = width / 2 * np.sin(t * np.pi) ** 0.7
    m.poly(np.concatenate([centre + nrm * half[:, None], (centre - nrm * half[:, None])[::-1]]))


def vine(m, pts, w, every=0, size=7.0, start=0.3, stop=0.8):
    """A filigree stem with small leaves along it, alternating sides."""
    m.line(pts, w, w * 0.55)
    if not every:
        return
    P = np.asarray(pts)
    L = np.concatenate([[0.0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))])
    s, k = L[-1] * start, 0
    while s < L[-1] * stop:
        i = min(int(np.searchsorted(L, s)), len(P) - 2)
        d = P[i + 1] - P[i]
        a = np.arctan2(d[1], d[0]) + (0.8 if k % 2 == 0 else -0.8)
        leaf(m, P[i], a, size, size * 0.5)
        s += every
        k += 1


def rosette(m, c, r, n=8, a0=0.0):
    for i in range(n):
        leaf(m, c, a0 + i * TAU / n, r, r * 0.55, 0.0)
    m.dot(c[0], c[1], r * 0.34)


def beads_line(m, p0, p1, spacing, r, alt=True):
    p0, p1 = np.asarray(p0, np.float64), np.asarray(p1, np.float64)
    n = max(1, int(np.linalg.norm(p1 - p0) // spacing))
    for i in range(n + 1):
        p = p0 + (p1 - p0) * (i / n)
        m.dot(p[0], p[1], r if (not alt or i % 2 == 0) else r * 0.55)


def beads_ring(m, c, rad, spacing, r, alt=True, a_from=0.0, a_to=TAU):
    n = max(2, int(rad * (a_to - a_from) / spacing))
    for i in range(n + (0 if a_to - a_from >= TAU - 1e-3 else 1)):
        a = a_from + (a_to - a_from) * i / n
        m.dot(c[0] + rad * np.cos(a), c[1] + rad * np.sin(a), r if (not alt or i % 2 == 0) else r * 0.55)


def wave_scroll(m, x0, x1, yc, h, w, flip=False):
    """A running wave scroll along a horizontal band (`flip` turns it upside down)."""
    R = h * 0.34
    n = max(1, int(round((x1 - x0) / (h * 1.3))))
    U = (x1 - x0) / n
    for i in range(n):
        cx = x0 + (i + 0.62) * U
        c = (cx, yc)
        s = (x0, yc + R) if i == 0 else (x0 + (i - 0.38) * U, yc + R)
        pts = curl(s, c, R, -np.pi / 2, 1.0, True, 0.55, 0.25)
        if flip:
            pts = mirror_y(pts, yc)
        m.line(pts, w, w * 0.7)


def emboss(cv, mask, mat, seed, depth=2.5, soft=1.0, strength=5.0, shadow=0.7, spec=1.0):
    hgt = blur(mask, soft) * depth + blur(mask, soft * 3) * depth * 0.6
    if shadow:
        cv.shadow(mask, 2, 3, 2.0, shadow)
    cv.put(render(mat, mask, hgt, seed, strength, spec))


def gem(cv, cx, cy, r, col, bezel="gold", seed=0, glow=0.0, lit=1.0, cut="round"):
    """A cabochon or diamond-cut gem in a raised bezel."""
    x, y = cv.x - cx, cv.y - cy
    if cut == "round":
        d = np.hypot(x, y) / r
        so = sd_circle(cv.x, cv.y, cx, cy, r * 1.38)
        si = sd_circle(cv.x, cv.y, cx, cy, r)
    else:
        d = (np.abs(x) + np.abs(y)) / r
        so = sd_diamond(cv.x, cv.y, cx, cy, r * 1.45)
        si = sd_diamond(cv.x, cv.y, cx, cy, r)
    band = cover(so) * (1 - cover(si))
    cv.shadow(cover(so), 2, 2, 1.5, 0.75)
    cv.put(render(bezel, band, np.minimum(bevel(so, r * 0.25), bevel(-si, r * 0.25)) * 2.2, seed, 4.0, 1.2))
    if glow > 0:
        cv.glow(cover(si), np.asarray(col), r * 0.9, glow)
    c = np.asarray(col, np.float32)
    ang = np.arctan2(y, x)
    facet = np.cos(ang * (4 if cut == "round" else 2) + 0.4) * 0.5 + 0.5
    body = 0.25 + 0.7 * np.clip(1 - d, 0, 1) ** 0.6 + 0.2 * (facet - 0.5) * d
    rgb = c * (body * lit)[..., None]
    inner = np.exp(-((x - r * 0.25) ** 2 + (y - r * 0.3) ** 2) / (2 * (r * 0.38) ** 2))
    rgb += c * inner[..., None] * 0.7 * lit
    hl = np.exp(-((x + r * 0.33) ** 2 + (y + r * 0.38) ** 2) / (2 * (r * 0.2) ** 2))
    rgb += hl[..., None] * 0.85
    cv.put(np.dstack([np.clip(rgb, 0, 1), cover(si)]))


def text_mask(text, font, size, pad=40, spacing=0):
    f = ImageFont.truetype(os.path.join(FONTS, font), size)
    l, t, r, b = f.getbbox(text)
    w = int(r - l + 2 * pad + spacing * len(text))
    h = int(b - t + 2 * pad)
    img = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(img)
    xx = pad - l
    for ch in text:
        d.text((xx, pad - t), ch, font=f, fill=255)
        xx += f.getlength(ch) + spacing
    return np.asarray(img, np.float32) / 255.0


def letters(cv, m, mat, seed, glow_col=None, glow_k=0.0):
    if glow_col is not None:
        cv.glow(m, np.asarray(glow_col), 14, glow_k)
    cv.shadow(m, 4, 6, 3.0, 0.9)
    hgt = blur(m, 2.2) * 4.0 + blur(m, 0.8) * 2.0
    cv.put(render(mat, m, hgt, seed, 7.0, 1.4))


def place(big, small, x, y):
    """Paste a small mask into a bigger one at (x, y)."""
    h, w = small.shape
    big[y:y + h, x:x + w] = np.maximum(big[y:y + h, x:x + w], small)


# ---------------------------------------------------------------- frames
def frame(cv, x0, y0, x1, y1, r, border, mat, seed, face=None, face_seed=1, inner_shadow=True):
    """A raised band `border` px wide; optionally a sunken face inside it."""
    sd = sd_rrect(cv.x, cv.y, x0, y0, x1, y1, r)
    inner = sd + border
    if face is not None:
        fa = cover(inner + 0.5)
        rgba = render(face, fa, np.zeros_like(fa), face_seed, 2.0)
        if inner_shadow:
            sh = 1 - smooth((-inner) / 16.0)
            off = np.roll(np.roll(sh, 4, axis=0), 4, axis=1)
            rgba[..., :3] *= (1 - 0.6 * np.maximum(sh, off))[..., None]
        cv.put(rgba)
    band = cover(sd) * (1 - cover(inner))
    hgt = np.minimum(bevel(sd, 3.5), bevel(-inner, 3.5)) * 3.0
    cv.shadow(cover(sd) * (1 - cover(inner + 3)), 3, 4, 3.0, 0.65)
    cv.put(render(mat, band, hgt, seed, 5.0))
    return sd, inner


def band_beads(cv, x0, y0, x1, y1, border, mat, seed, spacing=8.0, r=None):
    """Beads along the middle of a rectangular frame band."""
    m = Mask(cv.w, cv.h)
    r = r or border * 0.24
    o = border / 2
    beads_line(m, (x0 + border, y0 + o), (x1 - border, y0 + o), spacing, r)
    beads_line(m, (x0 + border, y1 - o), (x1 - border, y1 - o), spacing, r)
    beads_line(m, (x0 + o, y0 + border), (x0 + o, y1 - border), spacing, r)
    beads_line(m, (x1 - o, y0 + border), (x1 - o, y1 - border), spacing, r)
    emboss(cv, m.get(), mat, seed, 1.6, 0.6, 5.0, 0.5, 1.3)


def scroll_end(m, x, yc, h, w, side):
    """A pair of curls closing the end of a cartouche (side -1 left, +1 right)."""
    for sy in (-1, 1):
        c = (x + side * h * 0.05, yc + sy * h * 0.24)
        start = (x - side * h * 0.45, yc + sy * h * 0.46)
        a0 = (-np.pi / 2 if sy < 0 else np.pi / 2) if side > 0 else (-np.pi / 2 if sy < 0 else np.pi / 2)
        cw = (side > 0) == (sy < 0)
        m.line(curl(start, c, h * 0.2, a0, 1.15, cw, 0.6, 0.22), w, w * 0.45)


def cartouche(cv, x0, y0, x1, y1, mat, seed, face="lacquer", ends=True, border=6, beads=True):
    yc, h = (y0 + y1) / 2, y1 - y0
    pad = h * 0.32 if ends else 0
    sd, inner = frame(cv, x0 + pad, y0, x1 - pad, y1, min(8, h * 0.18), border, mat, seed, face, seed + 5)
    if beads:
        m = Mask(cv.w, cv.h)
        beads_line(m, (x0 + pad + border + 4, y0 + border / 2), (x1 - pad - border - 4, y0 + border / 2), 7.5, border * 0.27)
        beads_line(m, (x0 + pad + border + 4, y1 - border / 2), (x1 - pad - border - 4, y1 - border / 2), 7.5, border * 0.27)
        emboss(cv, m.get(), mat, seed + 1, 1.5, 0.6, 5.0, 0.5, 1.3)
    if ends:
        m = Mask(cv.w, cv.h)
        scroll_end(m, x0 + pad * 0.55, yc, h, border * 1.25, -1)
        scroll_end(m, x1 - pad * 0.55, yc, h, border * 1.25, 1)
        emboss(cv, m.get(), mat, seed + 2, 2.5, 1.0, 5.0, 0.8, 1.2)
    return sd, inner


# ---------------------------------------------------------------- shared
def shared():
    w, h = 640, 360
    x, y = grid(w, h)
    r = np.sqrt(((x - w / 2) / (w / 2)) ** 2 + ((y - h * 0.46) / (h / 2)) ** 2)
    save_np(("vignette.png",), np.dstack([np.zeros((h, w, 3)), smooth((r - 0.45) / 0.85) * 0.92]))
    w, h = 256, 128
    x, y = grid(w, h)
    r = np.sqrt(((x - w / 2) / (w / 2)) ** 2 + ((y - h / 2) / (h / 2)) ** 2)
    save_np(("glow.png",), np.dstack([np.ones((h, w, 3)), (1 - smooth(r)) ** 1.6]))
    x, y = grid(96, 96)
    save_np(("cd_round.png",), np.dstack([np.zeros((96, 96, 3)), cover(sd_circle(x, y, 48, 48, 47)) * 0.62]))
    save_np(("cd_square.png",), np.dstack([np.zeros((96, 96, 3)), cover(sd_rrect(x, y, 0, 0, 96, 96, 3)) * 0.62]))


def stone_slab(cv, x0, y0, x1, y1, r, seed):
    sd = sd_rrect(cv.x, cv.y, x0, y0, x1, y1, r)
    a = cover(sd)
    cv.shadow(a, 4, 5, 4.0, 0.8)
    cv.put(render("stone", a, bevel(sd, 5) * 3.0, seed, 5.0))
    return sd


def gold_rule(cv, sd, inset, width=1.6, seed=0, k=1.0):
    d = sd + inset
    a = np.clip(width - np.abs(d), 0, 1)
    cv.put(render("gold", a * k, np.clip(width - np.abs(d), 0, width) / width * 2.0, seed, 3.0, 1.2))


def gold_beads_rect(cv, x0, y0, x1, y1, seed, spacing=9.0, r=1.9):
    m = Mask(cv.w, cv.h)
    beads_line(m, (x0, y0), (x1, y0), spacing, r)
    beads_line(m, (x0, y1), (x1, y1), spacing, r)
    beads_line(m, (x0, y0), (x0, y1), spacing, r)
    beads_line(m, (x1, y0), (x1, y1), spacing, r)
    emboss(cv, m.get(), "gold", seed, 1.5, 0.5, 4.0, 0.6, 1.3)


def filigree_corner(m, x, y, sx, sy, size, w=2.2):
    """Gold vine curls growing out of a corner along both edges."""
    m.line(curl((x, y), (x + sx * size * 0.75, y + sy * size * 0.3), size * 0.22,
                -np.pi / 2 if sy > 0 else np.pi / 2, 1.2, (sx > 0) == (sy > 0), 0.6), w, w * 0.45)
    m.line(curl((x, y), (x + sx * size * 0.3, y + sy * size * 0.75), size * 0.22,
                np.pi if sx > 0 else 0.0, 1.2, (sx > 0) != (sy > 0), 0.6), w, w * 0.45)
    leaf(m, (x, y), np.arctan2(sy, sx), size * 0.42, size * 0.2, 0)


def stone_ring(size, r_out, r_in, seed, face=True):
    """A carved stone ring with gold rules, a gold bead ring and four leaf clasps."""
    cv = Canvas(size, size)
    c = size / 2
    if face:
        fsd = sd_circle(cv.x, cv.y, c, c, r_in + 1)
        cv.put(render("stone", cover(fsd), smooth(-fsd / 14) * 1.2, seed, 3.0))
        cv.tint((1 - smooth(-fsd / 16.0)) * cover(fsd), (0, 0, 0), 0.6)
    so = sd_circle(cv.x, cv.y, c, c, r_out)
    si = sd_circle(cv.x, cv.y, c, c, r_in)
    band = cover(so) * (1 - cover(si))
    cv.shadow(band, 3, 4, 3.0, 0.75)
    cv.put(render("stone", band, np.minimum(bevel(so, 4), bevel(-si, 3)) * 3.0, seed + 1, 5.0))
    gold_rule(cv, so, 3.5, 1.4, seed + 2)
    gold_rule(cv, si, -2.0, 1.4, seed + 3)
    m = Mask(size, size)
    beads_ring(m, (c, c), (r_out + r_in) / 2, 8.5, max(1.3, (r_out - r_in) * 0.1))
    for k in range(4):
        a = np.pi / 4 + k * np.pi / 2
        leaf(m, (c + np.cos(a) * (r_out + 1), c + np.sin(a) * (r_out + 1)), a + np.pi, (r_out - r_in) * 0.95, (r_out - r_in) * 0.5, 0)
    emboss(cv, m.get(), "gold", seed + 4, 1.5, 0.5, 4.0, 0.6, 1.3)
    return cv


def stone():
    s = ""
    tm = text_mask("MIR REBORN", "MarcellusSC.ttf", 100, 36, 6)
    th, tw = tm.shape
    W, H = tw + 300, th + 30
    m = np.zeros((H, W), np.float32)
    place(m, tm, 150, 0)
    fm = Mask(W, H)
    for side in (-1, 1):
        x = W / 2 + side * (tw / 2 - 26)
        stem = curl((x, th * 0.55), (x + side * 112, th * 0.40), 17, np.pi / 2, 1.25, side < 0, 0.6, 0.2)
        vine(fm, stem, 3.4, 22, 9, 0.12, 0.7)
        fm.line(curl((x + side * 30, th * 0.58), (x + side * 70, th * 0.80), 10, -np.pi / 2, 1.1, side > 0, 0.6), 2.4, 1.0)
    fm.line([(150 + 60, th + 6), (W - 210, th + 6)], 2.0)
    cv = Canvas(W, H)
    cv.glow(m, np.array((1.0, 0.75, 0.3)), 14, 0.3)
    letters(cv, m, "gold", 3)
    emboss(cv, fm.get(), "gold", 4, 1.8, 0.7, 5.0, 0.8, 1.3)
    gem(cv, W / 2, th + 6, 7, JADE, "gold", 5, 0.3)
    cv.save(s, "logo.png")
    for lit in (False, True):
        cv = Canvas(324, 90)
        if lit:
            cv.glow(cover(sd_rrect(cv.x, cv.y, 16, 8, 308, 82, 6)), np.array((1.0, 0.75, 0.3)), 6.0, 0.8)
        sd = stone_slab(cv, 34, 10, 290, 80, 8, 31)
        gold_rule(cv, sd, 6.0, 1.5, 32)
        m = Mask(324, 90)
        scroll_end(m, 24, 45, 72, 3.4, -1)
        scroll_end(m, 300, 45, 72, 3.4, 1)
        emboss(cv, m.get(), "gold", 33, 1.8, 0.6, 5.0, 0.7, 1.3)
        gem(cv, 162, 9, 7, JADE, "gold", 34, 0.6 if lit else 0.0)
        cv.save(s, "button_lit.png" if lit else "button.png")
    for on in (False, True):
        cv = Canvas(26, 26)
        gem(cv, 13, 13, 7.5, (1.0, 0.72, 0.28) if on else (0.35, 0.28, 0.16), "gold", 6, 1.1 if on else 0.0,
            1.0 if on else 0.6, "diamond")
        cv.save(s, "rune_on.png" if on else "rune_off.png")

    # small menu tabs (Bag, Talents, Quests)
    cv = Canvas(124, 54)
    sd = stone_slab(cv, 4, 4, 120, 50, 5, 71)
    gold_rule(cv, sd, 4.5, 1.3, 72, 0.85)
    m = Mask(124, 54)
    for (px, py, sx, sy) in ((9, 9, 1, 1), (115, 9, -1, 1), (9, 45, 1, -1), (115, 45, -1, -1)):
        leaf(m, (px, py), np.arctan2(sy, sx), 9, 4.5, 0)
    emboss(cv, m.get(), "gold", 73, 1.4, 0.5, 4.0, 0.5, 1.2)
    cv.save(s, "tab.png")

    # class plaques for the start screen (the chosen one lit)
    for lit in (False, True):
        cv = Canvas(300, 116)
        if lit:
            cv.glow(cover(sd_rrect(cv.x, cv.y, 12, 10, 288, 106, 8)), np.array((1.0, 0.75, 0.3)), 8.0, 0.8)
        sd = stone_slab(cv, 12, 10, 288, 106, 8, 31)
        gold_rule(cv, sd, 6.0, 1.5, 32, 1.0 if lit else 0.75)
        m = Mask(300, 116)
        for (px, py, sx, sy) in ((21, 19, 1, 1), (279, 19, -1, 1), (21, 97, 1, -1), (279, 97, -1, -1)):
            filigree_corner(m, px, py, sx, sy, 30, 1.8)
        emboss(cv, m.get(), "gold", 33, 1.6, 0.5, 5.0, 0.6, 1.3 if lit else 0.9)
        gem(cv, 150, 10, 7, GARNET if lit else (0.3, 0.06, 0.05), "gold", 34, 0.8 if lit else 0.0, 1.0 if lit else 0.6)
        cv.save(s, "plaque_lit.png" if lit else "plaque.png")

    # the class description: a stele with an arched crest
    W, H = 450, 580
    cv = Canvas(W, H)
    x0, y0, x1, y1 = 14, 40, 436, 566
    crest = sd_circle(cv.x, cv.y, W / 2, y0 + 6, 40)
    top = np.minimum(sd_rrect(cv.x, cv.y, x0, y0, x1, y1, 8), np.maximum(crest, cv.y - (y0 + 6)))
    cv.shadow(cover(top), 5, 6, 5.0, 0.85)
    cv.put(render("stone", cover(top), bevel(top, 6) * 3.0, 61, 5.0))
    rec = sd_rrect(cv.x, cv.y, x0 + 24, y0 + 30, x1 - 24, y1 - 24, 4)
    cv.put(np.dstack([np.zeros((H, W, 3)) + (0.025, 0.022, 0.025), cover(rec) * 0.82]))
    gold_rule(cv, rec, -2.0, 1.4, 62)
    gold_beads_rect(cv, x0 + 11, y0 + 11, x1 - 11, y1 - 11, 63, 10, 1.8)
    m = Mask(W, H)
    for (px, py, sx, sy) in ((x0 + 11, y0 + 11, 1, 1), (x1 - 11, y0 + 11, -1, 1), (x0 + 11, y1 - 11, 1, -1), (x1 - 11, y1 - 11, -1, -1)):
        filigree_corner(m, px, py, sx, sy, 46)
    emboss(cv, m.get(), "gold", 64, 1.8, 0.6, 5.0, 0.7, 1.3)
    gem(cv, W / 2, y0 - 6, 12, GARNET, "gold", 65, 0.5)
    cv.save(s, "stele.png")

    # a gold rule with curled ends and a jade gem, between heading and text
    cv = Canvas(300, 28)
    m = Mask(300, 28)
    m.line([(46, 14), (254, 14)], 1.6)
    for side in (-1, 1):
        m.line(curl((150 + side * 100, 14), (150 + side * 128, 9), 6, np.pi / 2, 1.15, side < 0, 0.6), 2.2, 0.9)
    emboss(cv, m.get(), "gold", 66, 1.4, 0.5, 4.0, 0.6, 1.3)
    gem(cv, 150, 14, 5, JADE, "gold", 67, 0.0)
    cv.save(s, "divider.png")

    # HUD: level medallion (its glass is drawn by ui_orb.gdshader), HP / mana gauges
    cv = stone_ring(148, 70, 52, 41, face=False)
    gem(cv, 74, 9, 6, GARNET, "gold", 42, 0.0)
    cv.save(s, "medallion.png")
    cv = Canvas(336, 48)
    rail = sd_rrect(cv.x, cv.y, 16, 3, 320, 45, 12)
    win = sd_rrect(cv.x, cv.y, 26, 9, 310, 39, 9)
    band = cover(rail) * (1 - cover(win))
    cv.shadow(cover(rail) * (1 - cover(win + 3)), 3, 3, 2.0, 0.7)
    cv.put(render("stone", band, np.minimum(bevel(rail, 3), bevel(-win, 2.5)) * 2.5, 51, 5.0))
    gold_rule(cv, win, -1.5, 1.3, 52)
    for cx in (17, 319):
        so = sd_circle(cv.x, cv.y, cx, 24, 17)
        cv.shadow(cover(so), 2, 3, 2.0, 0.7)
        cv.put(render("stone", cover(so), bevel(so, 4) * 3.0, 53 + cx, 5.0))
        gold_rule(cv, so, 3.0, 1.3, 54)
    m = Mask(336, 48)
    for cx in (17, 319):
        rosette(m, (cx, 24), 9, 6)
    emboss(cv, m.get(), "gold", 55, 1.5, 0.5, 4.0, 0.6, 1.3)
    cv.save(s, "gauge.png")

    # skill rings (scaled up for the marked skill) and potion rings
    stone_ring(118, 56, 44, 47).save(s, "skill_ring.png")
    stone_ring(106, 51, 40, 48).save(s, "flask_ring.png")


def panels():
    """Nine-patch pieces for ui_theme.gd: panel, button (up / down), item slot."""
    s = ""
    # panel: stone slab, gold rule and corner filigree inside 40 px margins
    n = 160
    cv = Canvas(n, n)
    sd = stone_slab(cv, 4, 4, n - 4, n - 4, 8, 81)
    gold_rule(cv, sd, 9.0, 1.5, 82)
    gold_rule(cv, sd, 14.0, 0.9, 83, 0.7)
    m = Mask(n, n)
    for (px, py, sx, sy) in ((14, 14, 1, 1), (n - 14, 14, -1, 1), (14, n - 14, 1, -1), (n - 14, n - 14, -1, -1)):
        filigree_corner(m, px, py, sx, sy, 24, 1.6)
    emboss(cv, m.get(), "gold", 84, 1.5, 0.5, 5.0, 0.6, 1.2)
    cv.save(s, "panel.png")
    # buttons
    for down in (False, True):
        cv = Canvas(48, 48)
        sd = stone_slab(cv, 3, 3, 45, 45, 6, 91 + down)
        gold_rule(cv, sd, 5.0, 1.2, 93, 0.6 if down else 0.95)
        if down:
            cv.tint(cover(sd), (0, 0, 0), 0.35)
        cv.save(s, "button9_down.png" if down else "button9.png")
    # item slot: a dark recess with a gold rule
    cv = Canvas(80, 80)
    sd = sd_rrect(cv.x, cv.y, 3, 3, 77, 77, 5)
    cv.put(np.dstack([np.zeros((80, 80, 3)) + (0.03, 0.026, 0.028), cover(sd) * 0.9]))
    cv.tint((1 - smooth(-sd / 10.0)) * cover(sd), (0, 0, 0), 0.5)
    gold_rule(cv, sd, 1.5, 1.3, 95, 0.9)
    cv.save(s, "slot.png")
    # slot rim: white, so ui_theme.gd's rarity_rim can tint it; a bright 3 px line along
    # the recess's inner edge and a soft glow 6 px inward (T53)
    cv = Canvas(80, 80)
    d = np.clip(-sd, 0, None) * (sd < 0)
    line = np.clip(1 - np.abs(d - 4.5) / 1.8, 0, 1)
    glow = np.clip(1 - (d - 6) / 6.0, 0, 1) ** 2 * (d >= 6) * 0.45
    a = np.clip(np.maximum(line, glow), 0, 1) * cover(sd)
    cv.put(np.dstack([np.ones((80, 80, 3)), a]))
    cv.save(s, "slot_rim.png")


# ---------------------------------------------------------------- the equipment window (owner request, 2027-01-01)
def _band(m, pts, w):
    m.line(pts, w)


def _sym(m, pts, cx=40):
    """A closed shape given by its left half, top to bottom, and its mirror."""
    P = np.asarray(pts, np.float64)
    m.poly(np.concatenate([P, mirror_x(P, cx)[::-1]]))


def _glyph(kind, n=80):
    """What belongs in an empty slot, as a flat shape to be cut into the stone: (the shape, the lines left standing in it)."""
    m, c = Mask(n, n), Mask(n, n)
    if kind == "head":          # a helm with a nasal and a brow band
        _sym(m, np.concatenate([bezier((40, 15), (24, 15), (19, 28), (19, 42)), [(19, 60), (27, 66), (31, 64), (31, 47), (37, 47), (37, 60), (40, 62)]]))
        c.line([(19, 39), (61, 39)], 2.0)
        c.line([(40, 15), (40, 38)], 1.8)
    elif kind == "neck":        # a cord and a hung stone
        m.line(bezier((20, 17), (20, 44), (33, 52), (40, 53)), 2.8)
        m.line(bezier((60, 17), (60, 44), (47, 52), (40, 53)), 2.8)
        m.poly([(40, 47), (49, 57), (40, 68), (31, 57)])
        c.line([(31, 57), (49, 57)], 1.4)
    elif kind == "shoulders":   # two lapped pauldrons
        for f in (0, 1):
            P = np.concatenate([bezier((37, 27), (28, 17), (13, 25), (11, 45)), bezier((11, 45), (18, 41), (30, 42), (35, 48))])
            Q = np.concatenate([bezier((12, 48), (18, 44), (29, 45), (34, 51)), bezier((33, 60), (26, 55), (18, 54), (14, 59))])
            for K in (P, Q):
                m.poly(mirror_x(K, 40) if f else K)
            e = bezier((14, 36), (20, 31), (29, 32), (36, 37))
            c.line(mirror_x(e, 40) if f else e, 1.6)
    elif kind == "cloak":       # a mantle gathered at the throat
        _sym(m, np.concatenate([bezier((40, 15), (31, 15), (28, 19), (27, 24)), bezier((27, 24), (19, 38), (17, 54), (15, 66)), bezier((15, 66), (24, 61), (30, 69), (40, 64))]))
        for x0, x1 in ((34, 28), (40, 40), (46, 52)):
            c.line([(x0, 28), (x1, 62)], 1.6, 2.2)
        c.dot(40, 22, 3.0)
    elif kind == "armour":      # a cuirass
        _sym(m, np.concatenate([[(40, 24)], bezier((40, 24), (33, 24), (31, 19), (30, 15)), [(21, 18)], bezier((21, 18), (25, 29), (22, 36), (17, 39)), bezier((17, 39), (22, 50), (22, 56), (20, 66)), [(40, 68)]]))
        c.line([(40, 26), (40, 66)], 1.7)
        c.line(bezier((22, 41), (29, 48), (36, 46), (40, 42)), 1.7)
        c.line(bezier((58, 41), (51, 48), (44, 46), (40, 42)), 1.7)
        c.line([(22, 57), (58, 57)], 1.6)
    elif kind == "wrists":      # a laced bracer
        m.poly([(24, 15), (56, 15), (51, 65), (29, 65)])
        c.line([(24, 22), (56, 22)], 1.8)
        c.line([(29, 58), (51, 58)], 1.8)
        for y in (29, 37, 45):
            c.line([(35, y), (45, y + 7)], 1.5)
            c.line([(45, y), (35, y + 7)], 1.5)
    elif kind == "hands":       # a gauntlet
        m.poly(np.concatenate([[(27, 66), (24, 50)], bezier((24, 50), (21, 42), (20, 34), (22, 29)), [(27, 29), (30, 38), (30, 17), (36, 15), (37, 32), (38, 13), (44, 13), (44.5, 32), (46, 15), (52, 17), (51, 34), (53, 23), (58, 25)], bezier((58, 25), (58, 40), (56, 46), (53, 52)), [(55, 66)]]))
        c.line([(25, 53), (54, 53)], 2.0)
        c.line([(31, 41), (53, 39)], 1.5)
    elif kind == "belt":        # a belt and its buckle
        m.poly(np.concatenate([bezier((10, 34), (26, 40), (54, 40), (70, 34)), bezier((70, 48), (54, 54), (26, 54), (10, 48))]))
        for r, k in ((4, m), (-0.2, c), (-3.0, m)):
            k.rrect(31 - r, 36 - r, 49 + r, 55 + r, 3)
        c.line([(40, 46), (54, 46)], 2.0)
    elif kind == "legs":        # breeches with a knee plate
        _sym(m, [(40, 16), (23, 16), (20, 42), (23, 67), (35, 67), (37, 42), (40, 31)])
        c.line([(22, 23), (58, 23)], 1.8)
        for x in (29, 51):
            c.line(bezier((x - 6, 46), (x - 3, 52), (x + 3, 52), (x + 6, 46)), 1.7)
    elif kind == "feet":        # a boot with a turned top
        m.poly(np.concatenate([[(26, 14), (47, 14), (46, 44)], bezier((46, 44), (52, 50), (64, 50), (65, 60)), [(65, 66), (27, 66)], bezier((27, 66), (24, 54), (29, 42), (26, 14))]))
        c.line([(26, 23), (47, 23)], 1.8)
        c.line([(28, 61), (65, 61)], 1.7)
        c.line([(37, 44), (46, 40)], 1.5)
    elif kind == "ring":        # a band and its stone
        for r, k in ((19, m), (13.5, c)):
            k.dot(40, 48, r)
        m.poly([(40, 12), (51, 21), (46, 32), (34, 32), (29, 21)])
        c.line([(29, 21), (51, 21)], 1.4)
    elif kind == "weapon":      # a sword, point up
        d = np.array([0.66, -0.75])
        k = np.array([0.75, 0.66])
        at = np.array([31.0, 51.0])
        m.poly([at - k * 3.6, at + d * 41 - k * 2.4, at + d * 49, at + d * 41 + k * 2.4, at + k * 3.6])
        m.line([at - k * 11, at + k * 11], 4.2)
        m.line([at, at - d * 13], 4.0)
        m.dot(*(at - d * 16), 3.8)
        c.line([at + d * 4, at + d * 38], 1.3)
    elif kind == "offhand":     # a round-shouldered shield
        _sym(m, np.concatenate([[(40, 13)], bezier((40, 13), (32, 18), (24, 19), (18, 18)), bezier((18, 18), (17, 44), (24, 58), (40, 68))]))
        c.line([(40, 15), (40, 66)], 1.8)
        c.line([(19, 36), (61, 36)], 1.8)
        c.dot(40, 36, 6.5)
        m2 = Mask(n, n)
        m2.dot(40, 36, 4.2)
        return np.maximum(m.get() * (1 - c.get()), m2.get())
    return m.get() * (1 - c.get())


GLYPHS = ("head", "neck", "shoulders", "cloak", "armour", "wrists", "hands", "belt", "legs", "feet", "ring", "weapon", "offhand")


def equipment():
    """ui/glyph_<slot>.png, what an empty slot is for, cut into its stone; the gold frame round the hero's niche; the
    plate under a heading; the row a number stands on."""
    s = ""
    for i, k in enumerate(GLYPHS):
        cv = Canvas(80, 80)
        a = _glyph(k)
        deep = blur(a, 0.7)
        rgba = render("stone", np.clip(a * 1.02, 0, 1), (1 - deep) * 3.2, 300 + i, 7.0, 0.5)
        rgba[..., :3] = np.clip(rgba[..., :3] * np.array((2.5, 2.2, 1.75)), 0, 1)     # the cut shows paler, warmer stone
        cv.put(rgba)
        lip = np.clip(np.roll(np.roll(a, 1, 0), 1, 1) - a, 0, 1)                        # and catches the light on its far lip
        cv.tint(lip, (0.78, 0.62, 0.34), 0.5)
        cv.save(s, "glyph_%s.png" % k)
    # the niche's frame, a nine-patch with an empty middle: a stone moulding, two gold rules, a beaded run between, vines in the corners
    n = 192
    cv = Canvas(n, n)
    so, si = sd_rrect(cv.x, cv.y, 3, 3, n - 3, n - 3, 9), sd_rrect(cv.x, cv.y, 19, 19, n - 19, n - 19, 4)
    band = cover(so) * (1 - cover(si))
    cv.shadow(band, 3, 4, 4.0, 0.9)
    cv.put(render("stone", band, np.minimum(bevel(so, 5), bevel(-si, 5)) * 3.0, 331, 5.0))
    gold_rule(cv, so, 3.5, 1.5, 332)
    gold_rule(cv, so, 15.0, 1.7, 333)
    gold_beads_rect(cv, 12.2, 12.2, n - 12.2, n - 12.2, 334, 8.4, 1.5)
    m = Mask(n, n)
    for px, py, sx, sy in ((19, 19, 1, 1), (n - 19, 19, -1, 1), (19, n - 19, 1, -1), (n - 19, n - 19, -1, -1)):
        filigree_corner(m, px, py, sx, sy, 40, 2.4)
    emboss(cv, m.get(), "gold", 335, 1.8, 0.6, 5.0, 0.8, 1.2)
    for px in (11, n - 11):
        for py in (11, n - 11):
            gem(cv, px, py, 4.6, GARNET, "gold", 336)
    cv.save(s, "frame9.png")
    # the frame round the slot in hand: pale gold, with light round it, wider than the slot by 10 px a side. Rarity has the slot's own rim
    n = 104
    cv = Canvas(n, n)
    sd = sd_rrect(cv.x, cv.y, 10, 10, n - 10, n - 10, 6)
    ring = np.clip(3.6 - np.abs(sd + 1.0), 0, 1)
    cv.glow(ring, (1.0, 0.80, 0.42), 4.5, 1.5)
    cv.put(render("gold", ring, np.clip(3.6 - np.abs(sd + 1.0), 0, 3.6) * 1.2, 351, 3.0, 1.6))
    cv.tint(np.clip(1.5 - np.abs(sd + 1.0), 0, 1), (1.0, 0.95, 0.78), 0.85)
    cv.save(s, "slot_pick.png")
    # a sunk field for writing on: the details and the numbers
    cv = Canvas(64, 64)
    sd = sd_rrect(cv.x, cv.y, 2, 2, 62, 62, 5)
    cv.put(np.dstack([np.zeros((64, 64, 3)) + (0.022, 0.019, 0.02), cover(sd) * 0.72]))
    cv.tint((1 - smooth(-sd / 7.0)) * cover(sd), (0, 0, 0), 0.5)
    gold_rule(cv, sd, 1.2, 1.0, 341, 0.55)
    cv.save(s, "well9.png")


if __name__ == "__main__":
    import sys
    if "--equipment" in sys.argv:      # only the equipment window's own pieces
        equipment()
    else:
        shared()
        stone()
        panels()
        equipment()
