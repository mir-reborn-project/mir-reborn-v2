# Mock-up: Flashfire called down as a pillar that hits the floor and flows out like
# liquid fire, led by orbs along traced lines. Stronger: a higher pillar, a longer reach.
# usage: python3 -I flash.py <repo> <downloads dir> <out dir>
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import fxlib as F
import emp
import ladders2 as L2
import others as O
from fxlib import arr, place, glow_blob, add, add_center, over, over_center, flat, frame, light_map, PW, BURST, TORCH
from ladders2 import glint, sparks, finish

TAU = 2 * math.pi
NOISE = arr(Image.open(F.REPO + "/tiles/noise.png").convert("RGBA"))

def nz(u, v, ch=0):
    return NOISE[np.asarray(v).astype(int) % 256, np.asarray(u).astype(int) % 256, ch]

ORANGE, HOT, WHITE = np.array((1.0, 0.42, 0.08)), np.array((1.0, 0.62, 0.2)), np.array((1.0, 0.93, 0.68))
STRENGTH = {   # reach in tiles, pillar start above the feet (px), pillar width, orbs, crest height near / far
    False: dict(R=2, top=165, w=46, orbs=8, h_near=40, h_far=24),
    True: dict(R=3, top=235, w=62, orbs=12, h_near=54, h_far=32),
    "power": dict(R=3.5, top=300, w=76, orbs=10, h_near=66, h_far=40),
}
RV = {False: 0, True: 1, "power": 2}

def glyph_layer(idx, px, rot=0.0):
    """One of our Cinders glyphs, glowing: an RGBA float array, upright."""
    S = px * 4; im = Image.new("L", (S, S), 0); d = ImageDraw.Draw(im); lw = max(3, int(S * 0.085))
    for stroke in F.GLYPHS[idx % len(F.GLYPHS)]:
        d.line([(x * S * 0.76 + S * 0.12, y * S * 0.76 + S * 0.12) for (x, y) in stroke], fill=255, width=lw, joint="curve")
    if rot: im = im.rotate(math.degrees(rot), resample=Image.BICUBIC)
    im = im.resize((px, px), Image.LANCZOS)
    a = np.clip(arr(im) + arr(im.filter(ImageFilter.GaussianBlur(px * 0.07))) * 0.8 + arr(im.filter(ImageFilter.GaussianBlur(px * 0.2))) * 0.5, 0, 1.4)
    core = np.clip(arr(im) - 0.5, 0, 1)[..., None]
    rgb = np.ones((px, px, 3)) * np.array((1.0, 0.5, 0.15)) * np.clip(a, 0, 1)[..., None] + core * WHITE * 0.9
    return np.concatenate([rgb, np.ones((px, px, 1))], -1)

def ramp(h):
    lo = np.array((0.32, 0.05, 0.01)); h = np.asarray(h)[..., None]
    a = lo + (ORANGE - lo) * np.clip(h / 0.5, 0, 1)
    return np.where(h < 0.5, a, ORANGE + (WHITE - ORANGE) * np.clip((h - 0.5) / 0.6, 0, 1))

def swell(th, seed):
    """Smooth, low variation round the ring (no fractal noise)."""
    return 1 + 0.12 * np.sin(3 * th + seed) + 0.07 * np.sin(5 * th + 2.1 * seed)

def film(R, p, seed, band=0.32):
    """Top-down: what the wave leaves behind it. Fire lives only in a band behind the crest
    (the outer `band` of the radius), dying back toward the centre; inside it, burnt floor
    with a few embers."""
    rx = R * 68; D = int(rx * 2.3); c = D / 2
    ys, xs = np.mgrid[0:D, 0:D].astype(np.float32)
    dx, dy = xs - c, ys - c
    r = np.sqrt(dx * dx + dy * dy) / rx; th = np.arctan2(dy, dx)
    edge = p * (1 + 0.02 * (swell(th, seed) - 1))
    m = np.clip((edge - r) / 0.03, 0, 1)
    s = np.clip(r / max(edge.max(), 1e-3), 0, 1)
    k = np.clip((s - (1 - band)) / band, 0, 1)              # 0 burnt out, 1 at the crest
    low = nz(xs * 0.22 + seed * 40, ys * 0.22, 0)
    heat = np.clip(0.16 + 0.9 * k ** 1.25 + 0.12 * (low - 0.5), 0, 1.1)
    live = m * np.clip(k * 2.2, 0, 1) * 0.95
    rs = np.random.default_rng(seed); spk = np.zeros((D, D), np.float32); n = int(D * D * 0.003)
    spk[rs.integers(0, D, n), rs.integers(0, D, n)] = rs.uniform(0.4, 1.0, n)
    spk = np.clip(arr(Image.fromarray((spk * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.1))) * 5, 0, 1)
    spark = spk * (1 - k) * m * (s > 0.08)   # embers: small specks on the burnt floor
    rgb = ramp(heat) * (heat ** 1.4)[..., None] * (k > 0)[..., None] + spark[..., None] * np.array((0.9, 0.32, 0.06))
    hot = np.concatenate([rgb, np.maximum(live, spark * 0.9)[..., None]], -1)
    char = m * (0.6 * (1 - k) + np.clip(0.45 - heat, 0, 0.35) * k)
    crust = np.concatenate([np.ones((D, D, 3)) * np.array((0.05, 0.03, 0.02)), char[..., None]], -1)
    return crust, hot

def crest(back, front, H, Y, R, p, h0, seed, gain):
    """The wave's crest: a low curtain of fire standing on the ring, curling outward at its lip."""
    rx, ry = R * 68 * p, R * 45 * p
    ys, xs = np.mgrid[0:F.PH, 0:PW].astype(np.float32)
    best = np.zeros((F.PH, PW), np.float32); best_rgb = np.zeros((F.PH, PW, 3), np.float32)
    is_front = np.zeros((F.PH, PW), bool)
    for z in range(0, int(h0 * 1.45)):
        gy = ys + z
        dx, dy = (xs - H) / rx, (gy - Y) / ry
        rho = np.sqrt(dx * dx + dy * dy); th = np.arctan2(dy, dx)
        hz = h0 * swell(th, seed) * (1 + 0.07 * np.sin(19 * th + seed))   # a gentle scallop of tongues
        f = z / hz
        target = 1 + 0.07 * f ** 2                           # the lip leans outward
        thick = 0.05 * (1 - 0.5 * np.clip(f, 0, 1)) + 0.012
        band = np.exp(-((rho - target) / thick) ** 2)
        body = np.clip(1 - f, 0, 1) ** 0.7
        lip = np.exp(-((f - 0.82) / 0.1) ** 2) * 0.55
        val = band * (body + lip) * (f < 1.15)
        up = val > best
        if up.any():
            rgb = ramp(1.05 - 0.55 * np.clip(f, 0, 1)) * val[..., None]
            best = np.where(up, val, best); best_rgb = np.where(up[..., None], rgb, best_rgb)
            is_front = np.where(up, dy > 0, is_front)
    back += best_rgb * (~is_front)[..., None] * gain; front += best_rgb * is_front[..., None] * gain

def pillar(fx_back, fx_front, H, y_top, y_bot, w, gain, fade_top=0.0, seed=0):
    """A straight, thick column of fire falling directly to the ground."""
    y0, y1 = max(0, int(y_top)), min(F.PH, int(y_bot) + 40)
    if y1 <= y0: return
    ys, xs = np.mgrid[y0:y1, 0:PW].astype(np.float32)
    X = xs - H
    t = (ys - y_top) / max(1, (y_bot - y_top))
    prof = np.exp(-(X / (w * 0.5)) ** 4)                       # flat-topped: a solid column
    glow = np.exp(-(X / (w * 0.9)) ** 2) * 0.35
    core = np.exp(-(X / (w * 0.22)) ** 2)
    flow = 0.85 + 0.15 * nz(X * 0.8 + 128 + seed * 31, ys * 0.12 + seed * 13, 3)   # faint downward grain
    body = (prof * flow + glow) * np.clip(t * 6, 0, 1) * np.clip((t - fade_top) / 0.15, 0, 1)
    body *= np.where(ys > y_bot, np.exp(-((ys - y_bot) / 5) ** 2), 1)
    tip = np.exp(-((ys - y_bot) / 10) ** 2) * np.exp(-(X / (w * 0.6)) ** 2) * (1 - fade_top)
    rgb = body[..., None] * ORANGE + (core * body)[..., None] * WHITE * 0.9 + tip[..., None] * WHITE
    fx_back[y0:y1] += rgb * gain
    fx_front[y0:y1] += rgb * gain * 0.33

def ground_torch(back, front, x, y, rng, height=104):
    """A short torch of fire rising from the ground, about a mob's height."""
    add_center(back, flat(glow_blob(40, HOT, 1.5), 74), x, y, 0.7)
    parts = [(0, 1.0, 1.0), (-11, 0.72, 0.7), (12, 0.66, 0.65)]
    for (dx, s, g) in parts:
        f = place(rng.choice(TORCH), height * 1.3 * s)
        fx_, fy_ = int(x + dx - f.shape[1] / 2), int(y + 6 - f.shape[0])
        add(back, f, fx_, fy_, 0.95 * g)
        add(front, f, fx_, fy_, 0.5 * g)

def orb(fx, x, y, s, gain):
    add_center(fx, glow_blob(7 * s, HOT, 1.8), x, y, 0.55 * gain)
    add_center(fx, glow_blob(2.6 * s, WHITE, 1.2), x, y, 1.0 * gain)

def flash_panel(moment, rich, seed):
    st = STRENGTH[rich]
    saved = (F.PH, F.FEET_Y, F.HERO_X)
    rv = RV[rich]
    F.PH, F.FEET_Y, F.HERO_X = (490, 322, 300) if rich == "power" else (400, 252, 300)
    rng = random.Random(seed)
    H, Y = F.HERO_X, F.FEET_Y
    R = st["R"]; rx, ry = R * 68, R * 45
    p = {"call": 0.0, "wave": 0.42, "reach": 1.0}[moment]
    h0 = st["h_near"] if moment == "wave" else st["h_far"]
    y_top = Y - st["top"]
    y_bot = y_top + 0.5 * (Y - y_top) if moment == "call" else Y
    fr_ = (R - 0.3) / R
    foes = [(H + math.cos(a) * rx * fr_, Y + math.sin(a) * ry * fr_, d) for (a, d) in
            [(0.3, "Idle_270"), (2.55, "Idle_045"), (4.15, "Idle_135"), (1.4, "Idle_000")]]
    lights = [(H, Y - 10, 70 if moment == "call" else 110, 0.6 if moment == "call" else 1.2, (1.0, 0.5, 0.18))]
    if p > 0:
        for k in range(10):
            a = k * TAU / 10
            lights.append((H + math.cos(a) * rx * p, Y + math.sin(a) * ry * p, 60 + 20 * rv, 0.55, (1.0, 0.5, 0.18)))
    if rv == 2: lights = emp.lights(lights, "cinders")
    img, L = O.base(lights)
    back = np.zeros_like(img); front = np.zeros_like(img)
    w2 = int(rx * 2.3)
    if p > 0:
        band = (0.68 if moment == "wave" else 0.58) + 0.06 * (rv == 2)
        crust, hot = film(R, p * 0.97, seed, band)
        over_center(img, flat(crust, w2), H, Y, 1.0)
        add_center(back, flat(hot, w2), H, Y, 0.9 if moment == "wave" else 0.8)
        if rv == 2:   # runes seared into the floor behind the crest, fading as the fire dies
            for k in range(16 if moment == "reach" else 7):
                a = k * TAU / (16 if moment == "reach" else 7) + rng.uniform(-.15, .15)
                kk = rng.uniform(0.15, 0.95)
                s_ = (1 - band + band * kk) * p * 0.95
                gl = flat(glyph_layer(k, 60, rng.uniform(-0.6, 0.6)), 60)
                add_center(back, gl, H + math.cos(a) * rx * s_, Y + math.sin(a) * ry * s_, 0.5 + 0.8 * kk)
        # smoke rising from the burnt floor
        for k in range(int(14 * R * p) + 3):
            a = rng.uniform(0, TAU); s_ = rng.uniform(0.15, 1 - band) * p
            sx, sy = H + math.cos(a) * rx * s_, Y + math.sin(a) * ry * s_
            for j in range(4):   # a thin wisp: soft dark puffs, rising and spreading
                sm = glow_blob(7 + 4 * j, (0.1, 0.09, 0.08), 1.4); sm[..., 3] *= 0.3 - 0.05 * j
                over_center(img, sm, sx + rng.gauss(0, 3) + j * 2, sy - 8 - j * 12)
        # flames dying back behind the crest: smaller and dimmer toward the centre
        for k in range(int(170 * R * p)):
            a = rng.uniform(0, TAU); kk = rng.random() ** 0.7
            s_ = (1 - band + band * kk) * p * 0.97
            f = place(rng.choice(TORCH), h0 * (0.2 + 1.05 * kk ** 1.2) * rng.uniform(0.8, 1.2))
            x, y = H + math.cos(a) * rx * s_, Y + math.sin(a) * ry * s_
            add(back if math.sin(a) < 0.3 else front, f, int(x - f.shape[1] / 2), int(y + 2 - f.shape[0]), (0.35 + 0.65 * kk))
    for (fx_, fy_, _) in foes: O.shadow(img, fx_, fy_)
    O.shadow(img, H, Y)
    if moment == "call":   # where it will land: a glow on the floor
        add_center(back, flat(glow_blob(60, HOT, 1.6), st["w"] * 2.6), H, Y, 0.6)
    pillar(back, front, H, y_top, y_bot, st["w"], 1.0 if moment != "reach" else 0.5,
           fade_top=0.8 if moment == "reach" else 0.0, seed=seed)
    if moment != "reach":   # the orbs that call it, round its top
        for k in range(5 + 2 * min(rv, 1)):
            a = k * TAU / (5 + 2 * min(rv, 1)) + seed
            x, y = H + math.cos(a) * st["w"] * (0.75 if rv < 2 else 0.95), y_top + 6 + math.sin(a) * (8 if rv < 2 else 12)
            if rv == 2:
                add_center(back if math.sin(a) < 0 else front, glyph_layer(k, 26), x, y - 4, 0.95)
            else:
                orb(back if math.sin(a) < 0 else front, x, y, 0.8, 0.9)
    if moment == "wave":
        add_center(back, flat(glow_blob(60, WHITE, 1.5), rx * 0.55), H, Y, 0.7)
    if p > 0:
        crest(back, front, H, Y, R, p, h0, seed, 1.0)
        n = int(20 * R * p) + 10   # small flames flickering along the crest's lip
        for k in range(n):
            a = k * TAU / n + rng.uniform(-.06, .06)
            hz = h0 * float(swell(np.array(a), seed)) * (1 + 0.07 * math.sin(19 * a + seed))
            x = H + math.cos(a) * rx * p * 1.06; y = Y + math.sin(a) * ry * p * 1.06 - hz * 0.92
            f = place(rng.choice(TORCH), h0 * rng.uniform(0.75, 1.2))
            near = 0.8 + 0.2 * math.sin(a)
            add(back if math.sin(a) < 0 else front, f, int(x - f.shape[1] / 2), int(y - f.shape[0] * 0.95),
                rng.uniform(0.45, 0.85) * near)
        for k in range(st["orbs"]):   # the orbs ride the crest
            a = k * TAU / st["orbs"] + 0.2
            hz = h0 * float(swell(np.array(a), seed))
            x = H + math.cos(a) * rx * p * 1.05; y = Y + math.sin(a) * ry * p * 1.05 - hz * 0.95
            if rv == 2:
                add_center(back if math.sin(a) < 0 else front, glyph_layer(k, 32), x, y - 14, 1.0)
            else:
                orb(back if math.sin(a) < 0 else front, x, y, 0.9 + 0.2 * rv, 1.0)
    if moment == "reach":   # each foe it passes: a torch of fire from the ground up
        for (fx_, fy_, _) in foes:
            ground_torch(back, front, fx_, fy_, rng)
    if rv == 2: back = emp.recolor(back, "cinders")
    img += back
    acts = [([frame("drowned", d, 0)], fx_, fy_) for (fx_, fy_, d) in foes]
    acts.append(([frame("hero_ashcaller_m_ember", "Cast_135", 4)], H, Y))
    for (lay, ax, ay) in sorted(acts, key=lambda a: a[2]): O.actor(img, L, lay, ax, ay)
    fx = front
    if moment == "reach":
        for (fx_, fy_, _) in foes:
            sparks(fx, fx_, fy_ - 70, 10, 18, rng, (1.0, 0.6, 0.25), 0.7, rise=1.2)
    if rv == 2: fx = emp.recolor(fx, "cinders")
    out = finish(img, fx)
    F.PH, F.FEET_Y, F.HERO_X = saved
    return out

if __name__ == "__main__":
    OUTDIR = sys.argv[3]
    blocks = []
    head = Image.new("RGB", (PW, 74), L2.BG); d = ImageDraw.Draw(head)
    d.text((14, 10), "Flashfire, called down", font=ImageFont.truetype(F.REPO + "/fonts/MarcellusSC.ttf", 30), fill=L2.INK)
    d.text((14, 48), "EFFECTS.md section 5c. A pillar from above; on the floor it rolls out as a wave.", font=L2.fS, fill=(176, 158, 128))
    blocks.append(head)
    panels = [
        ("1  Flashfire: the call", "A straight, thick pillar falls directly to the ground.", "call", False),
        ("2  The wave", "It lands and rolls out as a wave of fire, orbs riding the crest.", "wave", False),
        ("3  The reach", "The fire dies back behind the crest; a torch of fire under each foe.", "reach", False),
        ("4  Wide Ring: the call", "Stronger: the pillar starts higher and is thicker.", "call", True),
        ("5  The wave", "A taller wave, more orbs on its crest.", "wave", True),
        ("6  The reach", "It rolls out three tiles; a torch of fire under each foe it passes.", "reach", True),
        ("7  Power move: the call", "Empowered: the pillar from higher still, runes circling its top.", "call", "power"),
        ("8  The wave", "A taller wave with runes riding its crest.", "wave", "power"),
        ("9  The reach", "Three and a half tiles; runes seared in the floor fade as the fire dies.", "reach", "power"),
    ]
    for i, (t1, t2, mom, rich) in enumerate(panels):
        p = Image.fromarray((np.clip(flash_panel(mom, rich, 20 + RV[rich]), 0, 1) * 255).astype(np.uint8))
        cap = Image.new("RGB", (PW, 58), L2.BG); d = ImageDraw.Draw(cap)
        d.text((14, 6), t1, font=L2.fH, fill=L2.INK); d.text((14, 34), t2, font=L2.fT, fill=L2.TEXT)
        blocks += [cap, p]
    foot = Image.new("RGB", (PW, 44), L2.BG); d = ImageDraw.Draw(foot)
    d.text((14, 6), "Ashcaller and Drowned: our sprites. Flames: CC0 'Fire and spell animations'.", font=L2.fS, fill=L2.DIM)
    d.text((14, 23), "Pillar, wave, film of fire, orbs, our Cinders runes and light: drawn in code.", font=L2.fS, fill=L2.DIM)
    blocks.append(foot)
    out = Image.new("RGB", (PW, sum(b.height for b in blocks)), L2.BG); yy = 0
    for b in blocks: out.paste(b, (0, yy)); yy += b.height
    out.save(os.path.join(OUTDIR, "effects_flashfire.png")); print(out.size)
