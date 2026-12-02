# Mock-up: Firebolt at each step of EFFECTS.md's ladder, at true game scale.
# usage: python3 -I ladder.py <repo> <downloads dir> <out.png>
import sys, glob, json, re, math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

REPO, DL = sys.argv[1], sys.argv[2]
PW, PH = 600, 290            # panel, game pixels (1:1 with the phone)
FEET_Y = 192
HERO_X = 120
TILE = 96

SPR = json.loads(re.search(r"\{.*\}", open(REPO + "/data/sprites.gd").read(), re.S).group(0))

def frame(set_, anim, i):
    w, h, n, cols, ox, oy = SPR[set_][anim]
    sheet = Image.open(f"{REPO}/sprites/{set_}/{anim}.png").convert("RGBA")
    i = min(i, n - 1)
    im = sheet.crop(((i % cols) * w, (i // cols) * h, (i % cols + 1) * w, (i // cols + 1) * h))
    oy = oy[i] if isinstance(oy, list) else oy
    return np.asarray(im, np.float32) / 255, ox, oy

def kenney(name):
    return Image.open(glob.glob(f"{DL}/kenney/x/**/{name}.png", recursive=True)[0]).convert("RGBA")

def peak_frame(folder):
    fs = [f for f in sorted(glob.glob(f"{DL}/fireandspell/x/{folder}/*.png")) if "converted" not in f]
    ims = [Image.open(f).convert("RGBA") for f in fs[::2]]
    return max(ims, key=lambda im: np.asarray(im)[..., 3].sum())

BURST = peak_frame("firespell1")
BALL = peak_frame("fireball2")
TORCH = [Image.open(f).convert("RGBA") for f in sorted(glob.glob(f"{DL}/fireandspell/x/torch/*.png"))[::5] if "converted" not in f]

def arr(im): return np.asarray(im, np.float32) / 255

# ---------------------------------------------------------------- ground
FLOOR = arr(Image.open(REPO + "/tiles/warrens/floor.png").convert("RGB"))
def ground():
    ys, xs = np.mgrid[0:PH, 0:PW].astype(np.float32)
    sx, sy = xs - HERO_X, ys - FEET_Y
    u = (sx / 48 + sy / 32) / 2          # tiles
    v = (sy / 32 - sx / 48) / 2
    tex = FLOOR.shape[0] / 3.0           # one texture repeat = 3 tiles
    tu = ((u * tex) % FLOOR.shape[1]).astype(int)
    tv = ((v * tex) % FLOOR.shape[0]).astype(int)
    g = FLOOR[tv, tu]
    return g * np.array([0.95, 0.88, 0.80])

# ---------------------------------------------------------------- light
def light_map(lights, ambient=0.30):
    ys, xs = np.mgrid[0:PH, 0:PW].astype(np.float32)
    L = np.full((PH, PW, 3), ambient * np.array([0.55, 0.62, 0.85]), np.float32)
    for (x, y, r, i, col) in lights:
        d2 = ((xs - x) ** 2 + ((ys - y) * 1.5) ** 2) / (r * r)
        L += i * np.exp(-d2)[..., None] * np.array(col, np.float32)
    return L

# ---------------------------------------------------------------- compositing
def over(dst, src, x, y, alpha=1.0, light=None):
    """Normal blend of an RGBA float array with its top-left at (x, y)."""
    h, w = src.shape[:2]
    x0, y0, x1, y1 = max(0, x), max(0, y), min(PW, x + w), min(PH, y + h)
    if x0 >= x1 or y0 >= y1: return
    s = src[y0 - y:y1 - y, x0 - x:x1 - x]
    rgb = s[..., :3] * (light[y0:y1, x0:x1] if light is not None else 1)
    a = s[..., 3:4] * alpha
    dst[y0:y1, x0:x1] = dst[y0:y1, x0:x1] * (1 - a) + rgb * a

def add(dst, src, x, y, gain=1.0):
    h, w = src.shape[:2]
    x0, y0, x1, y1 = max(0, x), max(0, y), min(PW, x + w), min(PH, y + h)
    if x0 >= x1 or y0 >= y1: return
    s = src[y0 - y:y1 - y, x0 - x:x1 - x]
    dst[y0:y1, x0:x1] += s[..., :3] * s[..., 3:4] * gain

def place(img, w, h=None):
    h = h or int(img.height * w / img.width)
    return arr(img.resize((max(1, int(w)), max(1, int(h))), Image.LANCZOS))

def tint(img, rgb, gamma=1.0):
    a = arr(img); lum = a[..., :3].mean(-1, keepdims=True) ** gamma
    out = np.concatenate([np.clip(lum * np.array(rgb), 0, 4), a[..., 3:4]], -1)
    return out

def glow_blob(r, col, power=2.0):
    s = int(r * 2)
    ys, xs = np.mgrid[0:s, 0:s].astype(np.float32)
    d = np.sqrt((xs - r) ** 2 + (ys - r) ** 2) / r
    a = np.clip(1 - d, 0, 1) ** power
    return np.concatenate([np.ones((s, s, 3)) * np.array(col), a[..., None]], -1)

def add_center(dst, src, cx, cy, gain=1.0):
    add(dst, src, int(cx - src.shape[1] / 2), int(cy - src.shape[0] / 2), gain)

def over_center(dst, src, cx, cy, alpha=1.0, light=None):
    over(dst, src, int(cx - src.shape[1] / 2), int(cy - src.shape[0] / 2), alpha, light)

def flat(src, w):
    """Lay a top-down RGBA float array flat on the iso floor (2:3)."""
    im = Image.fromarray((np.clip(src, 0, 1) * 255).astype(np.uint8))
    return arr(im.resize((int(w), int(w * 2 / 3)), Image.LANCZOS))

# ---------------------------------------------------------------- our runes (Cinders)
# Five original glyphs, flame tongues cut in stone: (x, y) in a unit box, y down.
GLYPHS = [
    [[(.42, 1), (.5, .75), (.4, .5), (.52, .25), (.62, .05)], [(.7, .6), (.71, .61)]],
    [[(.5, 1), (.32, .62), (.38, .32), (.28, .08)], [(.5, 1), (.68, .62), (.6, .36), (.72, .14)], [(.5, .52), (.51, .53)]],
    [[(.5, 1), (.5, .44)], [(.24, .18), (.32, .38), (.5, .46), (.68, .38), (.76, .18)], [(.5, .14), (.51, .15)]],
    [[(.5, 1), (.5, .6), (.67, .5), (.67, .29), (.5, .2), (.35, .31), (.42, .44)], [(.27, .78), (.28, .79)]],
    [[(.5, .04), (.72, .44), (.64, .76), (.5, .88), (.36, .76), (.28, .44), (.5, .04)], [(.5, .42), (.5, .68)]],
]
SS = 4   # supersample

def rune_ring(px, n_lit, total=5, outer=False, glyphs=None, hot_c=(1.0, 0.52, 0.16), core_c=(1.0, 0.9, 0.6)):
    glyphs = glyphs or GLYPHS
    """Top-down ring, px wide: (carved layer RGBA, lit glow layer RGBA)."""
    S = px * SS
    carve = Image.new("L", (S, S), 0); lit = Image.new("L", (S, S), 0)
    dc, dl = ImageDraw.Draw(carve), ImageDraw.Draw(lit)
    c = S / 2; R = S * 0.47; r_in = S * 0.19; lw = max(2, int(S * 0.012))
    for rr in (R, R * 0.93, r_in):
        dc.ellipse((c - rr, c - rr, c + rr, c + rr), outline=255, width=lw)
    band = (R * 0.93 + r_in) / 2; gs = (R * 0.93 - r_in) * 0.92
    for k in range(total):
        ang = -math.pi / 2 + k * 2 * math.pi / total
        on = k < n_lit
        for stroke in glyphs[k % len(glyphs)]:
            pts = []
            for (gx, gy) in stroke:
                # glyph's up points outward; tangent along the ring
                tx, ty = (gx - .5) * gs, (gy - .5) * gs
                ox = math.cos(ang) * (band - ty) + -math.sin(ang) * tx
                oy = math.sin(ang) * (band - ty) + math.cos(ang) * tx
                pts.append((c + ox, c + oy))
            for d in ((dc,) + ((dl,) if on else ())):
                d.line(pts, fill=255, width=int(lw * 2.8), joint="curve")
        # a dot between glyphs
        a2 = ang + math.pi / total
        dx, dy = c + math.cos(a2) * band, c + math.sin(a2) * band
        dc.ellipse((dx - lw, dy - lw, dx + lw, dy + lw), fill=255)
        if on and k + 1 < n_lit or n_lit == total:
            dl.ellipse((dx - lw, dy - lw, dx + lw, dy + lw), fill=255)
    if n_lit == total:
        for rr in (R, R * 0.93, r_in):
            dl.ellipse((c - rr, c - rr, c + rr, c + rr), outline=255, width=lw)
    if outer:   # the second ring of the empowered cast: notches and small marks
        for k in range(24):
            ang = k * 2 * math.pi / 24
            p0 = (c + math.cos(ang) * R * 1.0, c + math.sin(ang) * R * 1.0)
            p1 = (c + math.cos(ang) * R * (1.07 if k % 2 else 1.04), c + math.sin(ang) * R * (1.07 if k % 2 else 1.04))
            for d in (dc, dl): d.line([p0, p1], fill=255, width=lw)
    carve = carve.resize((px, px), Image.LANCZOS); lit = lit.resize((px, px), Image.LANCZOS)
    glow = lit.filter(ImageFilter.GaussianBlur(px * 0.012))
    a_c = arr(carve)[..., None]; a_l = np.maximum(arr(lit), arr(glow) * 0.9)[..., None]
    carved = np.concatenate([np.ones((px, px, 3)) * np.array([0.62, 0.48, 0.26]), a_c * 0.55], -1)
    hot = np.concatenate([np.ones((px, px, 3)) * np.array(hot_c), a_l], -1)
    core = np.concatenate([np.ones((px, px, 3)) * np.array(core_c), arr(lit)[..., None] * 0.6], -1)
    return carved, hot, core

def outer_ring(px, col=(1.0, 0.62, 0.22)):
    """The counter-turning outer ring: a thin band of small cut marks."""
    S = px * SS; im = Image.new("L", (S, S), 0); d = ImageDraw.Draw(im)
    c = S / 2; R = S * 0.47; lw = max(2, int(S * 0.008))
    d.ellipse((c - R, c - R, c + R, c + R), outline=255, width=lw)
    d.ellipse((c - R * 0.9, c - R * 0.9, c + R * 0.9, c + R * 0.9), outline=255, width=lw)
    for k in range(30):
        a = k * 2 * math.pi / 30
        rr = R * 0.95
        x, y = c + math.cos(a) * rr, c + math.sin(a) * rr
        t = (-math.sin(a), math.cos(a))
        if k % 3 == 0:
            d.ellipse((x - lw * 1.5, y - lw * 1.5, x + lw * 1.5, y + lw * 1.5), fill=255)
        else:
            d.line([(x - t[0] * S * .012, y - t[1] * S * .012), (x + t[0] * S * .012, y + t[1] * S * .012)], fill=255, width=lw)
    im = im.resize((px, px), Image.LANCZOS)
    g = im.filter(ImageFilter.GaussianBlur(px * 0.01))
    a = np.maximum(arr(im), arr(g))[..., None]
    return np.concatenate([np.ones((px, px, 3)) * np.array(col), a], -1)

# ---------------------------------------------------------------- pieces of the bolt
def streak(dst, x0, y0, x1, y1, width, gain, rng):
    n = int(math.hypot(x1 - x0, y1 - y0))
    for i in range(0, n, 2):
        t = i / n
        x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
        w = width * (0.25 + 0.75 * t)
        col = np.array([0.55, 0.12, 0.03]) * (1 - t) + np.array([1.0, 0.55, 0.15]) * t
        add_center(dst, glow_blob(max(2, w), col, 2.2), x, y, gain * (0.15 + 0.85 * t) * 0.35)
    for _ in range(int(14 * gain)):
        t = rng.random() ** 0.6
        x = x0 + (x1 - x0) * t + rng.gauss(0, 4); y = y0 + (y1 - y0) * t + rng.gauss(0, 5) - t * 4
        add_center(dst, glow_blob(rng.uniform(1.2, 2.4), (1.0, 0.6, 0.25), 1.5), x, y, gain * 0.9)

def embers(dst, cx, cy, n, spread, rng, gain=1.0):
    for _ in range(n):
        a = rng.uniform(0, 2 * math.pi); r = spread * rng.random() ** 0.5
        x, y = cx + math.cos(a) * r, cy + math.sin(a) * r * 0.75 - rng.uniform(0, spread * 0.5)
        add_center(dst, glow_blob(rng.uniform(1.0, 2.6), (1.0, rng.uniform(0.45, 0.75), 0.2), 1.4), x, y, gain)

def flame_ring(dst, cx, cy, rx, rng, gain):
    """Wildfire's splash: tongues of fire round the target, on the floor."""
    pool = glow_blob(rx * 1.15, (1.0, 0.4, 0.1), 1.6)
    add_center(dst, flat(pool, rx * 2.3), cx, cy, 0.35 * gain)
    for k in range(24):
        a = k * 2 * math.pi / 24 + rng.uniform(-.12, .12)
        rr = rx * rng.uniform(0.8, 1.05)
        x, y = cx + math.cos(a) * rr, cy + math.sin(a) * rr * 2 / 3
        near = 0.75 + 0.25 * math.sin(a)          # the near side is bigger and brighter
        f = place(rng.choice(TORCH), rng.uniform(34, 54) * near)
        add(dst, f, int(x - f.shape[1] / 2), int(y - f.shape[0] * 0.9), gain * rng.uniform(0.55, 0.85) * near)

