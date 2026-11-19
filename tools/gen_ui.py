#!/usr/bin/env python3
"""UI art for the three style options the owner picks from: ui/<style>/*.png.

Owner, 2026-11-19: "ancient world feel", embellished, no steel and rivets.
  ember      aged bronze and carved bone, ember glow, two orbs on a console
  driftwood  carved sea-grey timber, brass filigree, parchment scrolls
  basalt     dark carved stone with gold filigree, one split HP/MP orb on a
             classic console (belt, chat panel, day/night dial)

Everything is procedural: ornaments (scrolls, curls, horns, beads, leaves,
rosettes, set gems) are drawn as masks, turned into height fields and lit from
the upper left (the game's sun); materials come from value noise. Sizes match
the mock-up layouts in tools/mockups/ui_preview.gd.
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


def flourish_pair(m, cx, cy, half_w, h, w, gap):
    """Symmetric S-scroll flourishes either side of a centre (for logos)."""
    for side in (-1, 1):
        x_in = cx + side * gap
        x_out = cx + side * (gap + half_w)
        main = curl((x_in, cy), (x_out - side * h * 0.25, cy - h * 0.2), h * 0.3,
                    np.pi / 2 if side < 0 else np.pi / 2, 1.2, side > 0, 0.6, 0.2)
        if side < 0:
            main = curl((x_in, cy), (x_out + h * 0.25, cy - h * 0.2), h * 0.3, np.pi / 2, 1.2, False, 0.6, 0.2)
        m.line(main, w, w * 0.4)
        small = curl((x_in + side * half_w * 0.35, cy + h * 0.02), (x_in + side * half_w * 0.55, cy + h * 0.32),
                     h * 0.17, -np.pi / 2, 1.1, side < 0, 0.6, 0.25)
        m.line(small, w * 0.75, w * 0.35)
        leaf(m, (x_in + side * half_w * 0.2, cy), -np.pi / 2 - side * 0.5, h * 0.3, h * 0.12)


# ---------------------------------------------------------------- ember: bronze, bone, ember
def ember():
    s = "ember"
    # logo: bronze capitals, ember glow, scroll flourishes and a rule with a gem
    tm = text_mask("MIR REBORN", "CinzelDecorative-Bold.ttf", 104, 40)
    th, tw = tm.shape
    W, H = tw + 300, th + 40
    m = np.zeros((H, W), np.float32)
    place(m, tm, 150, 0)
    fm = Mask(W, H)
    flourish_pair(fm, W / 2, th * 0.52, 140, 104, 9, tw / 2 - 30)
    fm.line([(150 + 40, th + 4), (W - 190, th + 4)], 3.2)
    cv = Canvas(W, H)
    cv.glow(m, np.asarray(EMBER), 14, 0.7)
    letters(cv, m, "bronze", 3)
    emboss(cv, fm.get(), "bronze", 4, 2.5, 1.0, 5.0, 0.8, 1.3)
    gem(cv, W / 2, th + 4, 9, EMBER, "bronze", 5, 0.9)
    cv.save(s, "logo.png")

    for lit in (False, True):
        cv = Canvas(244, 62)
        cartouche(cv, 4, 6, 240, 56, "bronze", 11)
        if lit:
            line = np.exp(-((sd_rrect(cv.x, cv.y, 26, 12, 218, 50, 6)) ** 2) / 3.0)
            cv.glow(line, np.asarray(EMBER), 3.0, 0.8)
            gem(cv, 122, 8, 5.5, EMBER, "bronze", 3, 1.0)
        else:
            gem(cv, 122, 8, 5.0, GARNET, "bronze", 3, 0.0, 0.6)
        cv.save(s, "plate_lit.png" if lit else "plate.png")

    # select-screen console: bronze frame, wave scroll along the top, carved dividers
    cv = Canvas(1280, 206)
    sd, inner = frame(cv, 0, 4, 1280, 240, 14, 20, "bronze", 21, "lacquer", 5)
    m = Mask(1280, 206)
    wave_scroll(m, 40, 1240, 14, 19, 4.2)
    for bx in (636, 948):
        m.rrect(bx - 5, 44, bx + 5, 206, 3)
        for sy, y in ((1, 44), (-1, 200)):
            m.line(curl((bx, y), (bx - 13, y - sy * 9), 7, 0, 1.1, sy < 0, 0.5), 4.5, 1.6)
            m.line(curl((bx, y), (bx + 13, y - sy * 9), 7, np.pi, 1.1, sy > 0, 0.5), 4.5, 1.6)
    emboss(cv, m.get(), "bronze", 22, 2.4, 0.9, 5.0, 0.8, 1.2)
    for gx in (14, 1266):
        gem(cv, gx, 14, 7, EMBER, "bronze", gx, 0.6)
    for bx in (636, 948):
        gem(cv, bx, 26, 6, EMBER, "bronze", bx, 0.6)
    cv.save(s, "bar.png")

    for lit in (False, True):
        cv = Canvas(300, 88)
        cartouche(cv, 6, 8, 294, 80, "bronze", 31, border=8)
        line = np.exp(-((sd_rrect(cv.x, cv.y, 38, 16, 262, 72, 6)) ** 2) / 3.0)
        cv.glow(line, np.asarray(EMBER), 3.0, 1.0 if lit else 0.5)
        gem(cv, 150, 9, 6.5, EMBER, "bronze", 3, 1.0 if lit else 0.3)
        cv.save(s, "button_lit.png" if lit else "button.png")

    # HUD console between the orbs
    cv = Canvas(1280, 124)
    frame(cv, 150, 10, 1130, 160, 10, 14, "bronze", 41, "lacquer", 6)
    m = Mask(1280, 124)
    wave_scroll(m, 200, 1080, 17, 12, 2.4)
    rosette(m, (640, 17), 10, 8)
    emboss(cv, m.get(), "bronze", 42, 2.2, 0.8, 5.0, 0.7, 1.2)
    gem(cv, 640, 17, 4.5, EMBER, "bronze", 43, 0.8)
    cv.save(s, "console.png")

    # orb ring with a bone ram's horn sweeping up from it (mirror for the right)
    W, H, cx, cy = 300, 260, 104, 150
    cv = Canvas(W, H)
    hm = Mask(W, H)
    hm.line(curl((cx + 84, cy - 46), (cx + 104, cy - 112), 36, 0.0, 1.35, False, 0.75, 0.16), 34, 5, ridges=0.07)
    hm.line(curl((cx + 30, cy - 92), (cx + 2, cy - 128), 14, np.pi * 0.05, 1.1, False, 0.6, 0.2), 15, 3, ridges=0.07)
    emboss(cv, hm.get(), "bone", 50, 6.0, 2.2, 4.0, 0.9, 1.0)
    so = sd_circle(cv.x, cv.y, cx, cy, 100)
    si = sd_circle(cv.x, cv.y, cx, cy, 77)
    band = cover(so) * (1 - cover(si))
    cv.shadow(band, 3, 4, 3.0, 0.7)
    cv.put(render("bronze", band, np.minimum(bevel(so, 4), bevel(-si, 4)) * 3.0, 51, 5.0))
    m = Mask(W, H)
    beads_ring(m, (cx, cy), 88.5, 9.5, 2.6)
    emboss(cv, m.get(), "bronze", 52, 1.8, 0.6, 5.0, 0.5, 1.3)
    for a in (-np.pi / 2, -np.pi * 0.16, -np.pi * 0.84, np.pi * 0.25, np.pi * 0.75):
        gem(cv, cx + np.cos(a) * 88.5, cy + np.sin(a) * 88.5, 6, EMBER, "bronze", int(a * 10), 0.5)
    cv.save(s, "orb_ring.png")

    cv = Canvas(98, 98)
    frame(cv, 5, 5, 93, 93, 6, 9, "bronze", 61, "lacquer", 62)
    m = Mask(98, 98)
    for (px, py), a in (((5, 5), np.pi * 1.25), ((93, 5), np.pi * 1.75), ((5, 93), np.pi * 0.75), ((93, 93), np.pi * 0.25)):
        leaf(m, (px - np.cos(a) * 8, py - np.sin(a) * 8), a, 10, 7, 0)
    beads_line(m, (20, 9.5), (78, 9.5), 7, 1.8)
    beads_line(m, (20, 88.5), (78, 88.5), 7, 1.8)
    emboss(cv, m.get(), "bronze", 63, 2.0, 0.7, 5.0, 0.6, 1.2)
    cv.save(s, "socket.png")

    cv = Canvas(136, 58)
    cartouche(cv, 4, 6, 132, 52, "bronze", 71, border=5, beads=False)
    cv.save(s, "tab.png")

    for on in (False, True):
        cv = Canvas(28, 28)
        gem(cv, 14, 14, 7.5, EMBER if on else GARNET, "bronze", 5, 1.1 if on else 0.0, 1.0 if on else 0.45, "diamond")
        cv.save(s, "pip_on.png" if on else "pip_off.png")


# ---------------------------------------------------------------- driftwood: carved timber, brass, scrolls
def carved_board(cv, x0, y0, x1, y1, seed, r=9, waves=True, planks=1):
    """A weathered board with a carved wave border along its long edges."""
    sd = sd_rrect(cv.x, cv.y, x0, y0, x1, y1, r)
    a = cover(sd)
    cv.shadow(a, 4, 5, 3.0, 0.75)
    hgt = bevel(sd, 4.0) * 2.0
    if planks > 1:
        k = (y1 - y0) / planks
        pos = cv.y - y0
        edge = np.abs(((pos / k) % 1.0) - 0.5) * k
        hgt = hgt - (1 - smooth((k / 2 - edge) / 1.5)) * 1.5
    cv.put(render("wood", a, hgt, seed, 4.0))
    if waves:
        m = Mask(cv.w, cv.h)
        bh = min(14.0, (y1 - y0) * 0.2)
        wave_scroll(m, x0 + 14, x1 - 14, y0 + bh * 0.62, bh, 2.6)
        wave_scroll(m, x0 + 14, x1 - 14, y1 - bh * 0.62, bh, 2.6, True)
        emboss(cv, m.get(), "wood", seed + 1, 2.0, 0.8, 4.0, 0.6, 0.8)
    return sd


def brass_corner(m, x, y, sx, sy, size):
    """A small brass filigree curl pair hugging a corner (sx, sy: +1/-1 into the board)."""
    c1 = (x + sx * size * 0.62, y + sy * size * 0.25)
    c2 = (x + sx * size * 0.25, y + sy * size * 0.62)
    m.line(curl((x + sx * 2, y + sy * 2), c1, size * 0.2, np.pi / 2 if sy > 0 else -np.pi / 2, 1.1, (sx > 0) != (sy > 0), 0.6), 3.2, 1.4)
    m.line(curl((x + sx * 2, y + sy * 2), c2, size * 0.2, np.pi if sx > 0 else 0.0, 1.1, (sx > 0) == (sy > 0), 0.6), 3.2, 1.4)
    m.dot(x + sx * 3, y + sy * 3, 3.2)


def driftwood():
    s = "driftwood"
    tm = text_mask("Mir Reborn", "IMFellEnglishSC.ttf", 118, 36, 2)
    th, tw = tm.shape
    W, H = tw + 260, th
    m = np.zeros((H, W), np.float32)
    place(m, tm, 130, 0)
    fm = Mask(W, H)
    for side in (-1, 1):
        x = W / 2 + side * (tw / 2 - 10)
        for k, (dx, r) in enumerate(((60, 16), (100, 11))):
            c = (x + side * dx, th * 0.58 - k * 6)
            fm.line(curl((x + side * (dx - 52), th * 0.78), c, r, -np.pi / 2, 1.2, side > 0, 0.55, 0.22), 6 - k, 2)
    cv = Canvas(W, H)
    cv.glow(m, np.array((1.0, 0.75, 0.4)), 14, 0.22)
    letters(cv, m, "brass", 3)
    emboss(cv, fm.get(), "brass", 4, 2.2, 0.9, 5.0, 0.8, 1.3)
    cv.save(s, "logo.png")

    for lit in (False, True):
        cv = Canvas(276, 134)
        for rx in (46, 230):
            rsd = sd_rrect(cv.x, cv.y, rx - 3.5, 0, rx + 3.5, 46, 3)
            twist = 0.5 + 0.5 * np.sin((cv.y + cv.x * 0.7) * 1.25)
            hgt = bevel(rsd, 2.5) * 2 + twist * 0.6
            cv.shadow(cover(rsd), 3, 2, 1.5, 0.6)
            cv.put(render("rope", cover(rsd), hgt, rx, 4.0))
        carved_board(cv, 6, 34, 270, 128, 11 if lit else 12)
        m = Mask(276, 134)
        for (x, y, sx, sy) in ((10, 38, 1, 1), (266, 38, -1, 1), (10, 124, 1, -1), (266, 124, -1, -1)):
            brass_corner(m, x, y, sx, sy, 26)
        for rx in (46, 230):
            m.rrect(rx - 7, 30, rx + 7, 44, 3)          # rope bindings: brass collars
        emboss(cv, m.get(), "brass", 13, 2.0, 0.7, 5.0, 0.7, 1.4 if lit else 0.9)
        if lit:
            warm = smooth((cv.x - 40) / 260) * cover(sd_rrect(cv.x, cv.y, 6, 34, 270, 128, 9))
            cv.tint(warm, (1.0, 0.7, 0.35), 0.2)
        cv.save(s, "sign_lit.png" if lit else "sign.png")

    # an unrolled scroll on two turned wooden rollers
    W, H = 470, 590
    cv = Canvas(W, H)
    psd = sd_rrect(cv.x, cv.y, 34, 34, W - 34, H - 34, 2)
    torn = (fbm(W, H, 6, 3, 77) - 0.5) * 3
    pa = cover(np.maximum(psd, np.abs(cv.y - H / 2) - (H / 2 - 40)) + torn * (np.abs(cv.x - W / 2) > W / 2 - 50))
    cv.shadow(pa, 4, 6, 4.0, 0.7)
    page = render("parchment", pa, fbm(W, H, 50, 3, 2), 22, 2.0)
    edge = 1 - smooth(np.minimum(cv.x - 34, W - 34 - cv.x) / 22.0)
    curlshade = np.exp(-((cv.y - 52) ** 2) / 300) + np.exp(-((cv.y - (H - 52)) ** 2) / 300)
    page[..., :3] *= (1 - edge * 0.45 - curlshade * 0.35)[..., None]
    cv.put(page)
    for ry in (30, H - 30):
        rsd = sd_rrect(cv.x, cv.y, 14, ry - 15, W - 14, ry + 15, 14)
        ra = cover(rsd)
        cyl = 1 - ((cv.y - ry) / 15.0) ** 2
        cv.shadow(ra, 3, 5, 3.0, 0.75)
        cv.put(render("wood", ra, np.sqrt(np.clip(cyl, 0, 1)) * 6.0, ry, 3.0))
        m = Mask(W, H)
        for fx in (14, W - 14):
            m.dot(fx, ry, 15)
            m.rrect(fx - 4, ry - 18, fx + 4, ry + 18, 3)
        for bx in (40, W - 40):
            m.rrect(bx - 5, ry - 16.5, bx + 5, ry + 16.5, 2)
        emboss(cv, m.get(), "brass", ry + 1, 3.0, 1.2, 5.0, 0.7, 1.3)
    cv.save(s, "page.png")

    for lit in (False, True):
        cv = Canvas(282, 90)
        carved_board(cv, 8, 8, 274, 82, 31)
        m = Mask(282, 90)
        for (x, y, sx, sy) in ((12, 12, 1, 1), (270, 12, -1, 1), (12, 78, 1, -1), (270, 78, -1, -1)):
            brass_corner(m, x, y, sx, sy, 24)
        emboss(cv, m.get(), "brass", 33, 2.0, 0.7, 5.0, 0.7, 1.4 if lit else 1.0)
        if lit:
            cv.tint(cover(sd_rrect(cv.x, cv.y, 8, 8, 274, 82, 9)), (1.0, 0.7, 0.35), 0.12)
        cv.save(s, "button_lit.png" if lit else "button.png")

    def wood_ring(size, r_out, r_in, seed, face=True):
        cv = Canvas(size, size)
        c = size / 2
        if face:
            fsd = sd_circle(cv.x, cv.y, c, c, r_in + 1)
            cv.put(render("wood", cover(fsd), smooth(-fsd / 12) * 1.5, seed, 3.0))
            sh = (1 - smooth(-fsd / 14.0)) * cover(fsd)
            cv.tint(sh, (0, 0, 0), 0.55)
        so = sd_circle(cv.x, cv.y, c, c, r_out)
        si = sd_circle(cv.x, cv.y, c, c, r_in)
        band = cover(so) * (1 - cover(si))
        cv.shadow(band, 3, 4, 3.0, 0.7)
        cv.put(render("wood", band, np.minimum(bevel(so, 4), bevel(-si, 3)) * 3.0, seed + 1, 4.0))
        m = Mask(size, size)
        beads_ring(m, (c, c), (r_out + r_in) / 2, 8.5, (r_out - r_in) * 0.17)
        emboss(cv, m.get(), "wood", seed + 2, 1.8, 0.6, 4.0, 0.5, 0.8)
        m = Mask(size, size)
        for k in range(4):
            a = np.pi / 4 + k * np.pi / 2
            p = (c + np.cos(a) * r_out * 0.98, c + np.sin(a) * r_out * 0.98)
            leaf(m, p, a + np.pi, r_out * 0.34, r_out * 0.17, 0)
        ri = sd_circle(cv.x, cv.y, c, c, r_in + 2.5)
        ring_mask = np.clip(1 - np.abs(ri) / 2.0, 0, 1)
        mm = np.maximum(m.get(), ring_mask)
        emboss(cv, mm, "brass", seed + 3, 2.0, 0.6, 5.0, 0.6, 1.3)
        return cv

    cv = wood_ring(148, 70, 52, 41, face=False)
    cv.save(s, "medallion.png")
    wood_ring(118, 56, 44, 47).save(s, "skill_ring.png")
    wood_ring(106, 51, 40, 48).save(s, "flask_ring.png")

    # glass vial in a carved cradle (HP / mana)
    cv = Canvas(336, 48)
    rail = sd_rrect(cv.x, cv.y, 20, 4, 316, 44, 12)
    win = sd_rrect(cv.x, cv.y, 26, 9, 310, 39, 10)
    band = cover(rail) * (1 - cover(win))
    cv.shadow(cover(rail) * (1 - cover(win + 3)), 3, 3, 2.0, 0.7)
    cv.put(render("wood", band, np.minimum(bevel(rail, 3), bevel(-win, 3)) * 2.5, 51, 4.0))
    m = Mask(336, 48)
    for x0 in (2, 304):
        m.rrect(x0, 0, x0 + 30, 48, 8)
    emboss(cv, m.get(), "wood", 52, 3.0, 1.2, 4.0, 0.7, 0.8)
    m = Mask(336, 48)
    for x0 in (2, 304):
        m.rrect(x0 + 4, 0, x0 + 9, 48, 2)
        m.rrect(x0 + 21, 0, x0 + 26, 48, 2)
        m.dot(x0 + 15, 24, 4.0)
    for side, x in ((1, 40), (-1, 296)):
        m.line(curl((x - side * 6, 6.5), (x + side * 10, 14), 4, -np.pi / 2, 1.0, side > 0, 0.5), 2.2, 1.2)
    emboss(cv, m.get(), "brass", 53, 2.0, 0.6, 5.0, 0.6, 1.3)
    cv.save(s, "tube.png")

    cv = Canvas(128, 56)
    carved_board(cv, 4, 4, 124, 52, 61, 8, waves=False)
    m = Mask(128, 56)
    for (x, y, sx, sy) in ((7, 7, 1, 1), (121, 7, -1, 1), (7, 49, 1, -1), (121, 49, -1, -1)):
        brass_corner(m, x, y, sx, sy, 18)
    emboss(cv, m.get(), "brass", 62, 1.8, 0.6, 5.0, 0.6, 1.0)
    cv.save(s, "tab.png")

    for on in (False, True):
        cv = Canvas(24, 24)
        gem(cv, 12, 12, 6.5, AMBER, "brass", 3, 1.2 if on else 0.0, 1.0 if on else 0.4)
        cv.save(s, "notch_on.png" if on else "notch_off.png")


# ---------------------------------------------------------------- basalt: carved stone, gold filigree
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


def basalt():
    s = "basalt"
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
        pad = 18
        W, H = 300 + 2 * pad, 452 + 2 * pad
        cv = Canvas(W, H)
        x0, y0, x1, y1 = pad, pad + 12, 300 + pad, 452 + pad
        if lit:
            cv.glow(cover(sd_rrect(cv.x, cv.y, x0, y0 - 12, x1, y1, 8)), np.array((1.0, 0.75, 0.3)), 9.0, 0.85)
        # arched top: a slab plus a half-disc crest
        crest = sd_circle(cv.x, cv.y, (x0 + x1) / 2, y0 + 8, 34)
        top = np.minimum(sd_rrect(cv.x, cv.y, x0, y0, x1, y1, 6), np.maximum(crest, cv.y - (y0 + 8)))
        cv.shadow(cover(top), 4, 5, 4.0, 0.8)
        cv.put(render("stone", cover(top), bevel(top, 5) * 3.0, 11, 5.0))
        rec = sd_rrect(cv.x, cv.y, x0 + 20, y0 + 22, x1 - 20, y1 - 106, 3)
        cv.put(np.dstack([np.zeros((H, W, 3)) + (0.02, 0.02, 0.025), cover(rec) * 0.85]))
        gold_rule(cv, rec, -2.0, 1.4, 12, 1.0 if lit else 0.7)
        gold_beads_rect(cv, x0 + 9, y0 + 9, x1 - 9, y1 - 9, 13)
        m = Mask(W, H)
        for (px, py, sx, sy) in ((x0 + 9, y0 + 9, 1, 1), (x1 - 9, y0 + 9, -1, 1), (x0 + 9, y1 - 9, 1, -1), (x1 - 9, y1 - 9, -1, -1)):
            filigree_corner(m, px, py, sx, sy, 40)
        cxm = (x0 + x1) / 2
        for side in (-1, 1):
            m.line(curl((cxm + side * 14, y1 - 98), (cxm + side * 60, y1 - 92), 7, -np.pi / 2, 1.1, side > 0, 0.6), 2.4, 1.0)
            m.line([(cxm + side * 14, y1 - 98), (x0 + 30 if side < 0 else x1 - 30, y1 - 98)], 1.4)
        emboss(cv, m.get(), "gold", 14, 1.8, 0.6, 5.0, 0.7, 1.4 if lit else 0.9)
        gem(cv, cxm, y0 - 2, 11, GARNET if not lit else (0.85, 0.12, 0.08), "gold", 15, 0.8 if lit else 0.0)
        gem(cv, cxm, y1 - 98, 5.5, JADE, "gold", 16, 0.0)
        cv.save(s, "card_lit.png" if lit else "card.png")

    cv = Canvas(1010, 66)
    sd = stone_slab(cv, 4, 4, 1006, 62, 5, 21)
    gold_beads_rect(cv, 14, 11, 996, 55, 22, 10, 1.7)
    m = Mask(1010, 66)
    for (px, py, sx, sy) in ((14, 11, 1, 1), (996, 11, -1, 1), (14, 55, 1, -1), (996, 55, -1, -1)):
        filigree_corner(m, px, py, sx, sy, 26, 1.8)
    emboss(cv, m.get(), "gold", 23, 1.6, 0.5, 5.0, 0.6, 1.2)
    cv.save(s, "band.png")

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

    # the split orb's socket: carved stone ring, gold bead ring, wing scrolls
    W, H, c = 340, 300, (170, 160)
    cv = Canvas(W, H)
    m = Mask(W, H)
    for side in (-1, 1):
        for k, (dy, r, wdt) in enumerate(((-58, 22, 7.0), (-14, 17, 5.5), (30, 12, 4.5))):
            start = (c[0] + side * 116, c[1] + dy + 10)
            cc = (c[0] + side * (146 - k * 4), c[1] + dy - r * 0.6)
            vine(m, curl(start, cc, r, np.pi / 2, 1.2, side < 0, 0.55, 0.2), wdt, 16, 8, 0.15, 0.55)
        m.line(curl((c[0] + side * 8, c[1] - 128), (c[0] + side * 34, c[1] - 140), 10, np.pi / 2, 1.15, side < 0, 0.6), 4.5, 1.6)
        leaf(m, (c[0] + side * 6, c[1] - 128), -np.pi / 2 - side * 0.6, 22, 9, 0)
    emboss(cv, m.get(), "gold", 40, 2.0, 0.7, 5.0, 0.8, 1.3)
    so = sd_circle(cv.x, cv.y, c[0], c[1], 126)
    si = sd_circle(cv.x, cv.y, c[0], c[1], 96)
    band = cover(so) * (1 - cover(si))
    cv.shadow(band, 4, 5, 4.0, 0.8)
    cv.put(render("stone", band, np.minimum(bevel(so, 6), bevel(-si, 4)) * 3.0, 41, 5.0))
    gold_rule(cv, so, 6.0, 1.6, 42)
    gold_rule(cv, si, -3.0, 1.6, 43)
    m = Mask(W, H)
    beads_ring(m, c, 111, 10, 2.4)
    emboss(cv, m.get(), "gold", 44, 1.6, 0.5, 4.0, 0.6, 1.3)
    gem(cv, c[0], c[1] - 111, 9, GARNET, "gold", 45, 0.0)
    gem(cv, c[0] - 78, c[1] - 78, 6, JADE, "gold", 46, 0.0)
    gem(cv, c[0] + 78, c[1] - 78, 6, JADE, "gold", 47, 0.0)
    cv.save(s, "orb_socket.png")

    # classic console: stone body, chat recess, right panel; slots drawn on top
    cv = Canvas(1280, 150)
    body = sd_rrect(cv.x, cv.y, 200, 30, 1280, 190, 10)
    crown = sd_rrect(cv.x, cv.y, 320, 0, 840, 60, 14)
    shape = np.minimum(body, crown)
    cv.shadow(cover(shape), 4, 5, 4.0, 0.8)
    cv.put(render("stone", cover(shape), bevel(shape, 5) * 3.0, 51, 5.0))
    chat = sd_rrect(cv.x, cv.y, 334, 70, 826, 146, 4)
    cv.put(np.dstack([np.zeros((150, 1280, 3)) + (0.02, 0.018, 0.02), cover(chat) * 0.9]))
    gold_rule(cv, chat, -2.0, 1.4, 52)
    gold_rule(cv, shape, 7.0, 1.4, 53, 0.8)
    m = Mask(1280, 150)
    for (px, py, sx, sy) in ((338, 8, 1, 1), (822, 8, -1, 1)):
        filigree_corner(m, px, py, sx, sy, 30, 1.8)
    for x in (870, 1240):
        rosette(m, (x, 44), 9, 8)
    beads_line(m, (880, 120), (1230, 120), 10, 1.8)
    emboss(cv, m.get(), "gold", 54, 1.6, 0.5, 5.0, 0.6, 1.2)
    cv.save(s, "console.png")

    for name, size in (("slot.png", 92), ("belt.png", 66)):
        cv = Canvas(size, size)
        sd = stone_slab(cv, 3, 3, size - 3, size - 3, 4, 61 + size)
        rec = sd_rrect(cv.x, cv.y, 10, 10, size - 10, size - 10, 2)
        cv.put(np.dstack([np.zeros((size, size, 3)) + 0.02, cover(rec) * 0.85]))
        gold_rule(cv, rec, -1.5, 1.3, 62)
        m = Mask(size, size)
        for (px, py, sx, sy) in ((6, 6, 1, 1), (size - 6, 6, -1, 1), (6, size - 6, 1, -1), (size - 6, size - 6, -1, -1)):
            leaf(m, (px, py), np.arctan2(sy, sx), size * 0.12, size * 0.07, 0)
        emboss(cv, m.get(), "gold", 63, 1.4, 0.5, 5.0, 0.5, 1.2)
        cv.save(s, name)

    cv = Canvas(70, 70)
    so = sd_circle(cv.x, cv.y, 35, 35, 32)
    cv.shadow(cover(so), 3, 4, 3.0, 0.8)
    cv.put(render("stone", cover(so), bevel(so, 5) * 3.0, 71, 5.0))
    gold_rule(cv, so, 4.5, 1.5, 72)
    m = Mask(70, 70)
    beads_ring(m, (35, 35), 24, 7, 1.4)
    emboss(cv, m.get(), "gold", 73, 1.4, 0.5, 4.0, 0.5, 1.2)
    cv.save(s, "round.png")

    # day/night dial: stone ring with a sky window (noon: the sun high)
    cv = Canvas(124, 124)
    c = 62
    win = sd_circle(cv.x, cv.y, c, c, 40)
    sky = mix((0.10, 0.20, 0.36), (0.42, 0.58, 0.78), smooth((c + 40 - cv.y) / 80))
    cv.put(np.dstack([sky, cover(win)]))
    sun = sd_circle(cv.x, cv.y, c + 10, c - 12, 11)
    cv.glow(cover(sun), np.array((1.0, 0.85, 0.5)), 6, 1.2)
    cv.flat(cover(sun), (1.0, 0.92, 0.7))
    hill = cover(np.maximum(win, (c + 18 + 5 * np.sin(cv.x / 9)) - cv.y))
    cv.flat(hill, (0.08, 0.10, 0.07))
    so = sd_circle(cv.x, cv.y, c, c, 58)
    band = cover(so) * (1 - cover(win))
    cv.shadow(band, 3, 4, 3.0, 0.8)
    cv.put(render("stone", band, np.minimum(bevel(so, 5), bevel(-win, 3)) * 3.0, 81, 5.0))
    gold_rule(cv, win, -2.0, 1.5, 82)
    m = Mask(124, 124)
    for k in range(12):
        a = k * TAU / 12
        r0, r1 = 46, (53 if k % 3 == 0 else 50)
        m.line([(c + np.cos(a) * r0, c + np.sin(a) * r0), (c + np.cos(a) * r1, c + np.sin(a) * r1)], 2.2 if k % 3 == 0 else 1.4)
    emboss(cv, m.get(), "gold", 83, 1.4, 0.5, 4.0, 0.5, 1.2)
    cv.save(s, "dial.png")

    for on in (False, True):
        cv = Canvas(26, 26)
        gem(cv, 13, 13, 7.5, (1.0, 0.72, 0.28) if on else (0.35, 0.28, 0.16), "gold", 6, 1.1 if on else 0.0,
            1.0 if on else 0.6, "diamond")
        cv.save(s, "rune_on.png" if on else "rune_off.png")


if __name__ == "__main__":
    import sys
    shared()
    want = sys.argv[1:] or ["ember", "driftwood", "basalt"]
    for name in want:
        globals()[name]()
