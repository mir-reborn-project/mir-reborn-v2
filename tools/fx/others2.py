# The others, second pass: Shoulder Rush and Bind the Drowned made physical, in the style the
# owner settled on for Cleave, Bone Link and the self-buffs (few lines, no neon): dust, grit,
# cracked floor and real water instead of tinted outlines and glowing rings. Each ability is
# drawn three times: its first rank, its capstone (Battering Ram, Two Bound) and its power move,
# the capstone in the class's power colour (EFFECTS.md section 6). Flashfire's two panels are
# drawn by flash.py, unchanged.
# usage: python3 -I others2.py <repo> <downloads dir> <out dir>
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import fxlib as F
import emp
import ladders2 as L2
import others as O
import buffs2 as B
from fxlib import arr, glow_blob, add, add_center, over, over_center, flat, frame, PW
from ladders2 import sparks, finish, FURY, TITHE

TAU = 2 * math.pi
NOISE = arr(Image.open(F.REPO + "/tiles/noise.png").convert("RGBA"))
def nz(u, v, ch=0):
    return NOISE[np.asarray(v).astype(int) % 256, np.asarray(u).astype(int) % 256, ch]

TX, TY = 68, 45            # one tile's radius on the floor, as Flashfire measures it
DUST = (0.42, 0.37, 0.30)  # the Warrens' floor kicked up
PALE_DUST = (0.56, 0.51, 0.43)
WARM = (1.0, 0.86, 0.62)
GOLD_EDGE, GOLD_CORE = (1.0, 0.72, 0.32), (1.0, 0.95, 0.82)
FURY_HOT, FURY_CORE = L2.RUNES["fury"][1], L2.RUNES["fury"][2]
TEAL = (0.42, 0.95, 0.88)
DEPTH = (0.16, 0.46, 0.44)          # the cold light far down in the black water (deep blue in the power move)
SALT = (0.9, 0.93, 0.93)

# ---------------------------------------------------------------- shared pieces
def smear(fr, length, back=-1):
    """Motion blur: the sprite dragged `length` px along x (back -1 trails to the left).
    Returns the RGBA layer and the x shift that keeps its sharp copy where the sprite was."""
    h, w = fr.shape[:2]; n = max(2, int(length / 2))
    out = np.zeros((h, w + length, 4), np.float32); wsum = 0.0
    for i in range(n):
        off = int(round(i * length / (n - 1)))
        k = (1 - i / n) ** 1.5
        x0 = length - off if back < 0 else off
        out[:, x0:x0 + w, :3] += fr[..., :3] * fr[..., 3:4] * k
        out[:, x0:x0 + w, 3] += fr[..., 3] * k
        wsum += k
    out /= wsum
    out[..., :3] /= np.maximum(out[..., 3:4], 1e-4)
    return out, (-length if back < 0 else 0)

def draw(img, L, layers, x, y, alpha=1.0, blur=0, back=-1, lift=1.75):
    for (fr, ox, oy) in layers:
        dx = 0
        if blur: fr, dx = smear(fr, blur, back)
        over(img, fr, int(x + ox + dx), int(y + oy), alpha, L * lift)

def puff(i, rgb, w, alpha, squash=1.0):
    """A Kenney smoke sprite as a puff of dust (normal blend: dust gives off no light)."""
    s = L2.smoke(f"smoke_{i % 5 + 1:02d}", rgb, w, alpha)   # 06-10 are hollow rings
    if squash == 1.0: return s
    im = Image.fromarray((np.clip(s, 0, 1) * 255).astype(np.uint8))
    return arr(im.resize((int(w), max(2, int(w * squash))), Image.LANCZOS))

def grit(img, L, x, y, n, spread, rng, rise=0.6, col=(0.2, 0.17, 0.14)):
    """Grit and stone chips thrown up: small dark specks, no glow."""
    for _ in range(n):
        a = rng.uniform(0, TAU); r = spread * rng.random() ** 0.6
        g = glow_blob(rng.uniform(0.7, 1.5), col, 0.6); g[..., 3] = np.clip(g[..., 3] * 1.6, 0, 0.9)
        over_center(img, g, x + math.cos(a) * r, y + math.sin(a) * r * 0.6 - rng.uniform(0, spread * rise), 1.0, L * 1.4)

def glyph_top(glyphs, idx, px, ang):
    """One of a class's glyphs drawn top-down, its up pointing outward at `ang`: an alpha array."""
    S = px * 4; im = Image.new("L", (S, S), 0); d = ImageDraw.Draw(im); lw = max(3, int(S * 0.085))
    for stroke in glyphs[idx % len(glyphs)]:
        d.line([(gx * S * 0.76 + S * 0.12, gy * S * 0.76 + S * 0.12) for (gx, gy) in stroke], fill=255, width=lw, joint="curve")
    im = im.rotate(-90 - math.degrees(ang), resample=Image.BICUBIC).resize((px, px), Image.LANCZOS)
    return im

def floor_glyph(img, back, glyphs, idx, x, y, ang, px, col, core, scorch=0.0, salt=0.0, gain=0.9):
    """A glyph laid on the floor: seared (a dark scorch under a glow) or crusted in salt (white,
    a glow beneath). No circle round it."""
    im = glyph_top(glyphs, idx, px * 2, ang)
    sharp = arr(im.resize((px, px), Image.LANCZOS))
    soft = arr(im.filter(ImageFilter.GaussianBlur(px * 0.14)).resize((px, px), Image.LANCZOS))
    one = np.ones((px, px, 3))
    if scorch:   # seared: a dark burnt groove, embers deep in it, broken
        burnt = np.concatenate([one * 0.03, np.clip(soft * 1.4 + sharp, 0, 1)[..., None] * scorch], -1)
        over_center(img, flat(burnt, px), x, y)
        ys, xs = np.mgrid[0:px, 0:px]
        ember = arr(Image.fromarray((sharp * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.8)))
        ember *= np.clip(nz(xs * 4 + idx * 40, ys * 4, 1) * 1.4 + 0.15, 0, 1)
        glow = np.concatenate([one * np.array(col), np.clip(ember * 1.2 + soft * 0.25, 0, 1)[..., None]], -1)
    else:
        glow = np.concatenate([one * np.array(col), np.clip(soft * 1.1 + sharp * 0.45, 0, 1)[..., None]], -1)
    add_center(back, flat(glow, px), x, y, gain)
    if salt:
        grain = 0.35 + 0.65 * np.asarray(np.random.default_rng(idx).random((px, px)), np.float32)
        crust = np.concatenate([one * np.array(SALT), (sharp * grain * salt)[..., None]], -1)
        over_center(img, flat(crust, px), x, y)
    else:
        hot = np.concatenate([one * np.array(core), np.clip(sharp - 0.6, 0, 1)[..., None] * (glow[..., 3:4] > 0.5)], -1)
        add_center(back, flat(hot, px), x, y, gain * 0.4)

# ---------------------------------------------------------------- Shoulder Rush
def rush(level, rng):
    """level 0: Shoulder Rush; 1: Battering Ram; 2: Battering Ram as the power move (crimson)."""
    saved = (F.PH, F.FEET_Y, F.HERO_X)
    F.PH, F.FEET_Y, F.HERO_X = 300, 200, 84
    H, Y = F.HERO_X, F.FEET_Y
    ram, power = level >= 1, level == 2
    tx = H + 352; hx = tx - 60            # the target, knocked back half a step; where he lands
    HIT = (tx - 16, Y - 54)               # shoulder to chest
    side = [(tx + 52, Y - 36, "Idle_225"), (tx + 52, Y + 36, "Idle_315")] if ram else []
    lights = [(HIT[0], Y - 30, 70 + 30 * ram, 0.45 + 0.25 * ram, WARM)]
    if power: lights = emp.lights(lights + [(tx, Y, 90, 0.4, FURY_HOT)], "fury")
    # the room's own light along his path (a torch off-panel), so the wake reads; not the effect's
    lights += [((H + hx) / 2, Y - 20, 170, 0.32, (0.95, 0.85, 0.7)), (hx, Y - 30, 80, 0.25, (0.95, 0.85, 0.7))]
    img, L = O.base(lights)
    back = np.zeros_like(img); fx = np.zeros_like(img)
    ys, xs = np.mgrid[0:F.PH, 0:PW].astype(np.float32)
    # where he plants his feet: two skid marks scuffed into the floor
    skid = np.zeros((F.PH, PW), np.float32)
    for (sx, sy, ln) in [(hx - 34, Y + 4, 30), (hx - 22, Y - 5, 24)]:
        skid += np.exp(-((xs - sx) / ln) ** 2 - ((ys - sy) / 2.2) ** 2) * (0.6 + 0.4 * nz(xs * 3, ys * 3, 1))
    img *= (1 - np.clip(skid, 0, 1) * 0.45)[..., None]
    if ram:   # the floor under the target cracks; in the power move the cracks burn crimson
        for (n, dx, dy) in [("decal_crack_0", -30, 10), ("decal_crack_1", 30, -6), ("decal_crack_2", 4, 20), ("decal_crack_1", -8, -14)]:
            d = arr(Image.open(f"{F.REPO}/tiles/warrens/{n}.png").convert("RGBA"))
            over_center(img, d, tx + dx, Y + dy, 1.0, L)
            if power:
                a = d[..., 3:4]
                g = arr(Image.fromarray((a[..., 0] * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.6)))[..., None]
                add_center(back, np.concatenate([np.ones_like(d[..., :3]) * np.array(FURY_HOT), np.clip(g * 1.3, 0, 1)], -1), tx + dx, Y + dy, 0.45)
                add_center(back, np.concatenate([np.ones_like(d[..., :3]) * np.array(FURY_CORE), a * 0.5], -1), tx + dx, Y + dy, 0.25)
        if power:   # Fury glyphs seared into the floor where the wave passed, none in a ring
            for k, a in enumerate((-2.2, -0.95, 0.35, 1.5, 2.75)):
                floor_glyph(img, back, FURY, k, tx + math.cos(a) * TX * 0.6, Y + math.sin(a) * TY * 0.6, a, 40,
                            FURY_HOT, FURY_CORE, scorch=0.75, gain=0.9)
        add_center(back, flat(glow_blob(40, WARM, 1.6), 120), tx, Y, 0.25)   # the blow's light on the floor
    for (x, y, _) in side: O.shadow(img, x + 6, y)
    O.shadow(img, tx + 8, Y); O.shadow(img, hx, Y)
    # the dust wake: kicked from his heels, older puffs behind him bigger, higher and fainter
    for k in range(24):
        t = k / 23; px_ = H + 10 + (hx - 34 - H) * t + rng.uniform(-6, 6)
        over_center(img, puff(k, PALE_DUST, 60 - 26 * t, 0.12 + 0.2 * t, 0.6), px_, Y - 5 - 12 * (1 - t) + rng.uniform(-3, 3), 1.0, L * 1.7)
    grit(img, L, hx - 40, Y - 4, 16, 22, rng, rise=0.8)
    # the shockwave: a ring of dust rolling out over the floor, one tile round the target
    ring = []
    if ram:
        for k in range(38):
            a = k * TAU / 38 + rng.uniform(-.06, .06); r = rng.uniform(0.92, 1.08)
            ring.append((tx + math.cos(a) * TX * r, Y + math.sin(a) * TY * r, rng.uniform(30, 46), math.sin(a) > 0.05, k))
        for k in range(20):   # thinner dust still lifting behind the front
            a = k * TAU / 20 + rng.uniform(-.1, .1)
            over_center(img, puff(k + 3, PALE_DUST, rng.uniform(30, 44), 0.2, 0.5), tx + math.cos(a) * TX * 0.62, Y + math.sin(a) * TY * 0.62 - 4, 1.0, L * 1.4)
        for (x, y, w, fr_, k) in ring:
            if not fr_: over_center(img, puff(k, PALE_DUST, w, 0.6, 0.55), x, y - 5, 1.0, L * 1.9)
    img += emp.recolor(back, "fury") if power else back
    # afterimages: the same stride blurred along its path, fading (no tint, no glow)
    run = lambda: [frame("hero_sellsword_m_leather", "Run_090", 6), frame("hero_w_m_sabre", "Run_090", 6)]
    for k, t in enumerate((0.2, 0.42, 0.64)):
        draw(img, L, run(), H + (hx - H) * t, Y, 0.24 + 0.1 * k, blur=26, lift=2.2)
    acts = [(run(), hx, Y, dict(blur=24))]
    acts.append(([frame("drowned", "Death_270", 3)], tx + 8, Y, dict(blur=12, back=-1)))
    for (x, y, d) in side:
        acts.append(([frame("drowned", d, 0)], x + 6, y + (-3 if y < Y else 3), dict(blur=8, back=-1)))
    for (lay, ax, ay, kw) in sorted(acts, key=lambda a: a[2]):
        if kw.get("blur"):   # a smear under the sharp figure: it's moving
            draw(img, L, lay, ax, ay, 0.45, blur=kw["blur"], back=kw.get("back", -1))
        draw(img, L, lay, ax, ay)
    # the near half of the dust ring passes in front of their legs
    for (x, y, w, fr_, k) in ring:
        if fr_: over_center(img, puff(k, PALE_DUST, w, 0.62, 0.55), x, y - 5, 1.0, L * 1.9)
    if ram: grit(img, L, tx, Y - 2, 40, TX * 1.25, rng, rise=0.3)
    # the hit: a soft flash and a few sparks, then dust knocked off him
    add_center(fx, glow_blob(26 + 8 * ram, WARM, 1.8), *HIT, 0.4 + 0.1 * ram)
    add_center(fx, glow_blob(7, GOLD_CORE, 1.4), *HIT, 0.7)
    sparks(fx, HIT[0], HIT[1], 12 + 8 * ram, 16 + 4 * ram, rng, GOLD_EDGE, 0.85)
    for k in range(4):
        over_center(img, puff(k + 5, PALE_DUST, rng.uniform(20, 30), 0.3, 1.0), HIT[0] + rng.uniform(-4, 14), HIT[1] + rng.uniform(-10, 10), 1.0, L * 1.5)
    for (x, y, _) in side:   # the neighbours struck by the wave
        add_center(fx, glow_blob(14, WARM, 1.8), x - 2, y - 48, 0.35)
        sparks(fx, x - 2, y - 46, 8, 12, rng, GOLD_EDGE, 0.75)
        over_center(img, puff(7, PALE_DUST, 26, 0.3, 0.6), x + 4, y - 4, 1.0, L * 1.5)
    if power: fx = emp.recolor(fx, "fury")
    out = finish(img, fx)
    F.PH, F.FEET_Y, F.HERO_X = saved
    return out

# ---------------------------------------------------------------- Bind the Drowned
def pool(img, glow, x, y, w, seed, power):
    """Black water opening in the floor: a damp edge, dark still water, a sheen of the light on its
    far half broken by ripples, a cold glow far down in it (no rim drawn). Returns its water mask."""
    rx, ry = w / 2, w / 3
    ys, xs = np.mgrid[0:F.PH, 0:PW].astype(np.float32)
    dx, dy = (xs - x) / rx, (ys - y) / ry
    rho = np.sqrt(dx * dx + dy * dy); th = np.arctan2(dy, dx)
    r = rho / (1 + 0.035 * np.sin(3 * th + seed) + 0.025 * np.sin(7 * th + 2 * seed))
    inside = np.clip((1 - r) / 0.05, 0, 1)
    damp = np.clip((1.38 - r) / 0.38, 0, 1) * (1 - inside) * (0.6 + 0.5 * nz(xs * 1.6 + seed * 50, ys * 1.6, 2))
    img *= (1 - np.clip(damp, 0, 1) * 0.5)[..., None]
    rim_c = np.array((0.03, 0.045, 0.1) if power else (0.035, 0.06, 0.065))
    deep_c = np.array((0.008, 0.012, 0.05) if power else (0.01, 0.03, 0.035))
    depth = np.clip(1 - r, 0, 1)
    water = rim_c * (1 - depth[..., None]) + deep_c * depth[..., None]
    img[:] = img * (1 - inside[..., None]) + water * inside[..., None]
    ripple = (0.5 + 0.5 * np.sin(r * 26 - seed)) ** 4 * (0.6 + 0.4 * nz(xs * 2, ys * 2, 1))
    sheen = inside * np.exp(-((dy + 0.45) / 0.3) ** 2) * (0.2 + 0.8 * ripple) * 0.11
    img += sheen[..., None] * np.array((0.75, 0.8, 0.82))
    glow += (depth ** 2.2 * 0.28 * inside)[..., None] * np.array(DEPTH)
    return inside

def risen(name, cut):
    fr, ox, oy = frame("drowned", name, 0)
    fr = fr.copy(); h = fr.shape[0]; line = int(h * cut)
    fr[line:, :, 3] = 0
    fr[line - 4:line, :, 3] *= np.linspace(1, 0.2, 4)[:, None]
    return fr, ox, oy, line

def drowned(img, L, mask, x, y, cut, face, rng, power):
    """The Drowned rising: drawn down to the water line, its reflection under it, water running
    off it in streams and drops, foam round it at the line."""
    fr, ox, oy, line = risen(face, cut)
    h, w = fr.shape[:2]
    top = int(y + 2 - line)                 # the water line lands on the pool's surface
    left = int(x + ox)
    # its reflection: flipped, dark, broken by ripples, only on the water
    ref = fr[:line][::-1].copy()
    for i in range(ref.shape[0]):
        ref[i] = np.roll(ref[i], int(round(1.6 * math.sin(i * 0.55))), axis=0)
    ref[..., :3] = ref[..., :3] * 0.3 + np.array((0.02, 0.05, 0.1) if power else (0.02, 0.06, 0.06))
    fade = np.clip(1 - np.arange(ref.shape[0]) / 34, 0, 1)[:, None]
    y0 = int(y + 3); hh = min(ref.shape[0], F.PH - y0)
    m = mask[y0:y0 + hh, max(0, left):left + w]
    ref = ref[:hh, max(0, -left):max(0, -left) + m.shape[1]]
    ref[..., 3] *= fade[:hh] * m * 0.4
    over(img, ref, max(0, left), y0)
    water = (0.42, 0.52, 0.9) if power else (0.62, 0.78, 0.8)
    # foam at the water line: the back half, then the body, then the near half
    ring = []
    for k in range(70):
        a = rng.uniform(0, TAU); rr = rng.gauss(1.0, 0.18)
        ring.append((x + math.cos(a) * 19 * rr, y + 2 + math.sin(a) * 7 * rr, rng.uniform(0.7, 1.6), math.sin(a) > 0))
    def foam(front):
        for (fx_, fy_, s, f_) in ring:
            if f_ == front:
                g = glow_blob(s, (0.8, 0.86, 0.86), 1.0); g[..., 3] *= 0.6
                over_center(img, g, fx_, fy_, 1.0, L * 1.3 + 0.2)
    foam(False)
    over(img, fr, left, top, 1.0, L * 1.9)
    # streams running down the body: thin, broken, catching the light at a few points
    st = np.zeros((h, w, 4), np.float32)
    a = fr[..., 3]
    cols = [c for c in range(w) if a[int(line * 0.45), c] > 0.6] or [w // 2]
    for _ in range(6):
        c = rng.choice(cols) + rng.uniform(-1.5, 1.5); r0 = int(line * rng.uniform(0.18, 0.55)); ph = rng.uniform(0, TAU)
        for rrow in range(r0, line):
            cc = int(round(c + 0.8 * math.sin(rrow * 0.3 + ph)))
            if 0 <= cc < w and a[rrow, cc] > 0.4 and nz(cc * 7 + ph * 30, rrow * 3, 1) > 0.32:
                st[rrow, cc, :3] = water; st[rrow, cc, 3] = 0.28
                if rng.random() < 0.025: st[rrow, cc, :3] = (0.9, 0.95, 0.97); st[rrow, cc, 3] = 0.6
    over(img, st, left, top, 1.0, L * 1.5 + 0.15)
    # water pouring off at its sides, falling as drops back into the pool
    for side in (-1, 1):
        edge = [c for c in range(w) if a[int(line * 0.42), c] > 0.5]
        if not edge: continue
        ex = left + (edge[0] if side < 0 else edge[-1])
        for k in range(3):
            B.droplet(img, ex + side * rng.uniform(0, 3), top + line * 0.42 + (k + rng.random()) * (line * 0.58 / 3),
                      0.75, water, 0.4)
    for k in range(5):   # drops thrown up as it breaks the surface
        aa = rng.uniform(math.pi * 1.05, math.pi * 1.95)
        B.droplet(img, x + math.cos(aa) * rng.uniform(14, 26), y - rng.uniform(2, 14), rng.uniform(0.7, 0.9), water, 0.45)
    foam(True)

def salt_trickle(img, L, x, y, rng, n=26):
    """Salt falling from her hand as she binds: pale grains, no glow."""
    for _ in range(n):
        t = rng.random(); g = glow_blob(rng.uniform(0.6, 1.1), SALT, 0.6)
        g[..., 3] = np.clip(g[..., 3] * 1.6, 0, 0.85)
        over_center(img, g, x + rng.gauss(0, 1.5 + 3 * t), y + t * 52, 1.0, L * 1.2 + 0.35)

def bind(level, rng):
    """level 0: Bind the Drowned; 1: Two Bound; 2: Two Bound as the power move (deep blue)."""
    saved = (F.PH, F.FEET_Y, F.HERO_X)
    F.PH, F.FEET_Y, F.HERO_X = 300, 212, 90
    H, Y = F.HERO_X, F.FEET_Y
    two, power = level >= 1, level == 2
    deep = power and emp.ON   # the water's own colour follows the power pass (compare.py turns it off)
    pools = [(H + 175, Y + 4, 134, {0: 0.72, 1: 0.9, 2: 0.94}[level], "Idle_270", 1.3)]
    if two: pools.append((H + 345, Y - 46, 116, 0.66 if level == 1 else 0.78, "Idle_225", 4.1))
    lights = [(px_, py_ - 20, 70, 0.35, (0.4, 0.8, 0.76)) for (px_, py_, *_ ) in pools]
    if power: lights = emp.lights(lights, "tithe")
    # the room's own light (a torch off-panel), so the black water reads against the floor
    lights += [(H + 150, Y - 30, 260, 0.36, (0.95, 0.85, 0.7))]
    img, L = O.base(lights)
    glow = np.zeros_like(img); masks = {}
    for (px_, py_, w, cut, face, seed) in sorted(pools, key=lambda p: p[1]):
        masks[seed] = pool(img, glow, px_, py_, w, seed, deep)
        if power:   # a crust of white salt round the rim, Tithe glyphs in salt on the wet floor
            for k in range(110):
                a = rng.uniform(0, TAU); rr = rng.gauss(1.06, 0.05)
                g = glow_blob(rng.uniform(0.7, 1.4), SALT, 0.7); g[..., 3] *= 0.8
                over_center(img, g, px_ + math.cos(a) * w / 2 * rr, py_ + math.sin(a) * w / 3 * rr, 1.0, L * 1.2 + 0.4)
            for k, a in enumerate((-2.35, -1.25, 0.15) if seed < 2 else (-1.95, -0.55, 2.85)):   # a few, not a ring
                floor_glyph(img, glow, TITHE, k + int(seed), px_ + math.cos(a) * w / 2 * 1.27, py_ + math.sin(a) * w / 3 * 1.27,
                            a, 36, TEAL, (0.9, 1.0, 0.98), salt=0.6, gain=0.38)
    img += emp.recolor(glow, "tithe") if power else glow
    O.shadow(img, H, Y)
    acts = [("hero", H, Y)] + [(p, p[0], p[1]) for p in pools]
    for (who, ax, ay) in sorted(acts, key=lambda a: a[2]):
        if who == "hero":
            draw(img, L, [frame("hero_saltbinder_f_padded", "Cast_090", 4)], H, Y)
            salt_trickle(img, L, H + 28, Y - 56, rng, 26 + 12 * level)
        else:
            px_, py_, w, cut, face, seed = who
            drowned(img, L, masks[seed], px_, py_, cut, face, rng, deep)
    out = finish(img, np.zeros_like(img))
    F.PH, F.FEET_Y, F.HERO_X = saved
    return out

# ---------------------------------------------------------------- the sheet
R = lambda s: random.Random(s)
if __name__ == "__main__":
    import flash
    O.sheet("effects_others.png", "The others, second pass",
            "EFFECTS.md section 5c. Physical: dust, cracks, water. No runes but the power move's.", [
                ("Shoulder Rush", "Blurred afterimages, a dust wake; a flash, sparks and dust on the hit.",
                 lambda: rush(0, R(4))),
                ("Shoulder Rush  ·  Battering Ram", "A ring of dust rolls out a tile, the floor cracks, the foes beside struck.",
                 lambda: rush(1, R(5))),
                ("Battering Ram  ·  power move", "Crimson: the cracks burn, Fury glyphs seared into the floor.",
                 lambda: rush(2, R(6))),
                ("Flashfire", "Called down as a pillar; it rolls out as a wave of fire, two tiles.",
                 lambda: flash.flash_panel("reach", False, 6)),
                ("Flashfire  ·  Wide Ring", "A higher, thicker pillar; the wave rolls out three tiles.",
                 lambda: flash.flash_panel("reach", True, 7)),
                ("Bind the Drowned", "Black water opens, a cold glow deep in it; the Drowned rises, streaming.",
                 lambda: bind(0, R(8))),
                ("Bind the Drowned  ·  Two Bound", "Two pools; one Drowned further out of the water.",
                 lambda: bind(1, R(9))),
                ("Two Bound  ·  power move", "Deep blue water, white salt crusting the rims, Tithe glyphs in salt.",
                 lambda: bind(2, R(10))),
            ], ("Heroes and Drowned: our sprites. Fire: CC0 'Fire and spell animations'; dust: Kenney (CC0).",
                "Blur, cracks (the Warrens' decals), water, salt, glyphs and light: drawn in code."))
