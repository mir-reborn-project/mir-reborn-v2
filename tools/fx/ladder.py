# Mock-up: Firebolt at each step of EFFECTS.md's ladder, at true game scale.
# usage: python3 -I ladder.py <repo> <downloads dir> <out.png>
import sys, glob, json, re, math, random, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import emp
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

REPO, DL, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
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

def rune_ring(px, n_lit, total=5, outer=False):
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
        for stroke in GLYPHS[k % len(GLYPHS)]:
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
    hot = np.concatenate([np.ones((px, px, 3)) * np.array([1.0, 0.52, 0.16]), a_l], -1)
    core = np.concatenate([np.ones((px, px, 3)) * np.array([1.0, 0.9, 0.6]), arr(lit)[..., None] * 0.6], -1)
    return carved, hot, core

def outer_ring(px):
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
    return np.concatenate([np.ones((px, px, 3)) * np.array([1.0, 0.62, 0.22]), a], -1)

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

# ---------------------------------------------------------------- one panel
def panel(step, rng):
    tgt_x = HERO_X + (TILE if step == 0 else 3 * TILE)
    hand = (HERO_X + 30, FEET_Y - 58)
    hit = (tgt_x - 2, FEET_Y - 48)
    lights = []
    if step == 0: lights = [(hit[0] - 20, FEET_Y - 10, 70, 0.55, (1.0, 0.55, 0.25))]
    else:
        imp = {1: (110, 1.0), 2: (125, 1.3), 3: (150, 1.6), 4: (150, 1.7), 5: (200, 2.4)}[step]
        lights = [(hit[0], FEET_Y - 8, imp[0], imp[1], (1.0, 0.52, 0.2)),
                  (hand[0], FEET_Y - 20, 60 + step * 8, 0.5 + 0.12 * step, (1.0, 0.55, 0.25))]
        if step >= 4: lights.append((HERO_X, FEET_Y, 110, 0.35 + 0.25 * (step - 3), (1.0, 0.45, 0.15)))
    if step == 5: lights = emp.lights(lights, "cinders")
    L = light_map(lights)
    img = ground() * L

    # decals: a few cracks and bones of the Warrens, the scorch of Wildfire
    for (dx, dy, n) in [(-60, 40, "decal_crack_0"), (230, 60, "decal_bones_0"), (420, -30, "decal_crack_1"), (300, -70, "decal_ash_0")]:
        d = arr(Image.open(f"{REPO}/tiles/warrens/{n}.png").convert("RGBA"))
        over(img, d, HERO_X + dx - 48, FEET_Y + dy - 32, 0.9, L)
    if step >= 3:
        sk = arr(kenney("scorch_01")); a = sk[..., :3].mean(-1, keepdims=True)
        sc = flat(np.concatenate([np.ones_like(sk[..., :3]) * 0.03, a * 0.9], -1), 210 if step < 5 else 260)
        over_center(img, sc, hit[0], FEET_Y, 0.8)

    # the rune ring under the hero (carved, then what is lit)
    rings_add = []
    if step >= 2:
        lit = {2: 0, 3: 0, 4: 3, 5: 5}[step]
        px = 196 if step < 5 else 210
        carved, hot, core = rune_ring(px * 2, lit, outer=False)
        over_center(img, flat(carved, px), HERO_X, FEET_Y, 0.55 if step < 4 else 0.8, L * 1.6)
        if lit:
            rings_add.append((flat(hot, px), HERO_X, FEET_Y, 1.0 if step == 5 else 0.85))
            rings_add.append((flat(core, px), HERO_X, FEET_Y, 0.8))
        if step == 5:
            o = outer_ring(440)
            rings_add.append((flat(np.rot90(o).copy(), 220), HERO_X, FEET_Y, 0.75))
            # the ring echoed under the target, with its shockwave
            c2, h2, k2 = rune_ring(360, 5)
            rings_add.append((flat(h2, 180), hit[0], FEET_Y, 0.55))
            sw = outer_ring(600)
            rings_add.append((flat(sw, 300), hit[0], FEET_Y, 0.45))

    # shadows (soft, fall right and away as the sun's do; here the fire's light throws them left)
    for x in (HERO_X, tgt_x):
        sh = glow_blob(26, (0, 0, 0), 1.2); sh[..., 3] *= 0.55
        over_center(img, flat(sh, 56), x, FEET_Y + 2)

    # characters, lit by the fire
    if step == 0:
        hf, ox, oy = frame("hero_ashcaller_m_ember", "Attack_090", 10)
    else:
        hf, ox, oy = frame("hero_ashcaller_m_ember", "Cast_090", 4)
    mf, mox, moy = frame("drowned", "Idle_270", 0)
    over(img, mf, tgt_x + mox, FEET_Y + moy, 1.0, L * 1.75)
    over(img, hf, HERO_X + ox, FEET_Y + oy, 1.0, L * 1.75)

    fx = np.zeros_like(img)
    for (a, x, y, g) in rings_add: add_center(fx, a, x, y, g)

    if step == 0:
        sl = tint(kenney("slash_02").rotate(-20, expand=True), (1.0, 0.55, 0.2))
        sl = place(Image.fromarray((np.clip(sl, 0, 1) * 255).astype(np.uint8)), 70)
        add_center(fx, sl, tgt_x - 34, FEET_Y - 52, 0.55)
        add_center(fx, place(BURST, 34), hit[0] - 4, hit[1], 0.8)
        embers(fx, hit[0], hit[1], 6, 14, rng, 0.7)
    else:
        size = {1: 1.0, 2: 1.15, 3: 1.25, 4: 1.3, 5: 1.6}[step]
        gain = {1: 0.8, 2: 1.0, 3: 1.1, 4: 1.2, 5: 1.5}[step]
        # hand glow
        add_center(fx, glow_blob(14 * size, (1.0, 0.5, 0.15), 1.6), *hand, 0.9 * gain)
        add_center(fx, glow_blob(5 * size, (1.0, 0.85, 0.5), 1.2), *hand, 0.9)
        # the streak to the target, and the head as it lands
        streak(fx, hand[0] + 8, hand[1], hit[0] - 18, hit[1] - 2, 7 * size, gain, rng)
        add_center(fx, place(BALL, 34 * size), hit[0] - 22, hit[1], 0.9 * gain)
        # the burst
        add_center(fx, place(BURST, 78 * size), hit[0], hit[1], 1.0 * gain)
        if step >= 2:   # a white-hot core
            add_center(fx, glow_blob(12 * size, (1.0, 0.9, 0.7), 1.3), hit[0], hit[1], 0.5 + 0.2 * (step - 2))
        if step >= 3:
            flame_ring(fx, hit[0], FEET_Y - 4, 96 if step < 5 else 118, rng, gain)
        embers(fx, hit[0], hit[1], {1: 8, 2: 22, 3: 30, 4: 34, 5: 60}[step], 26 * size, rng)
        if step >= 4:   # motes rising from the lit runes
            embers(fx, HERO_X, FEET_Y - 20, 10 * (step - 3), 50, rng, 0.8)

    if step == 5: fx = emp.recolor(fx, "cinders")
    out = img + fx
    k = 0.75; hi = out > k
    out = np.where(hi, k + (1 - k) * (1 - np.exp(-(out - k) / (1 - k))), out)
    return out

# ---------------------------------------------------------------- the sheet
if __name__ == "__main__":
    TITLES = [
        ("0  Basic hit", "The staff's arc and a spark where it lands; no rune."),
        ("1  Firebolt", "A glow at the hands, an ember streak, a burst on the target."),
        ("2  Kindling 3/3", "Brighter: a white-hot core, more embers; the ring is carved, unlit."),
        ("3  Wildfire (capstone)", "The form changes: fire round the target, a scorch that stays."),
        ("4  Cinders 3 of 5", "Kill power: one rune lights for each stack."),
        ("5  Empowered cast", "All five lit; a second ring turns the other way; the ring echoes at the target."),
    ]
    fH = ImageFont.truetype(REPO + "/fonts/MarcellusSC.ttf", 24)
    fT = ImageFont.truetype(REPO + "/fonts/Spectral-Medium.ttf", 17)
    fS = ImageFont.truetype(REPO + "/fonts/Spectral-Medium.ttf", 14)
    CAP = 58
    blocks = []
    head = Image.new("RGB", (PW, 74), (16, 13, 11)); d = ImageDraw.Draw(head)
    d.text((14, 10), "Firebolt, step by step", font=ImageFont.truetype(REPO + "/fonts/MarcellusSC.ttf", 30), fill=(226, 190, 112))
    d.text((14, 48), "EFFECTS.md section 4. Mock-up at true scale in the Warrens; our own Cinders runes.", font=fS, fill=(176, 158, 128))
    blocks.append(head)
    for s in range(6):
        rng = random.Random(7 + s)
        p = Image.fromarray((np.clip(panel(s, rng), 0, 1) * 255).astype(np.uint8))
        cap = Image.new("RGB", (PW, CAP), (16, 13, 11)); d = ImageDraw.Draw(cap)
        d.text((14, 6), TITLES[s][0], font=fH, fill=(226, 190, 112))
        d.text((14, 34), TITLES[s][1], font=fT, fill=(196, 178, 146))
        blocks += [cap, p]
    foot = Image.new("RGB", (PW, 44), (16, 13, 11)); d = ImageDraw.Draw(foot)
    d.text((14, 6), "Hero and Drowned: our sprites. Fire: CC0 'Fire and spell animations' (OpenGameArt);", font=fS, fill=(150, 134, 108))
    d.text((14, 23), "scorch: Kenney (CC0). Runes, rings, streak, embers and light: drawn in code.", font=fS, fill=(150, 134, 108))
    blocks.append(foot)
    sheet = Image.new("RGB", (PW, sum(b.height for b in blocks)), (16, 13, 11)); y = 0
    for b in blocks:
        sheet.paste(b, (0, y)); y += b.height
    sheet.save(OUT); print(sheet.size)
