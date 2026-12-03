# Mock-ups: self-buffs (a sigil above the head) and the other abilities (motion, ground
# and water, no runes), at true game scale, beside the signature-attack ladders.
# usage: python3 -I others.py <repo> <downloads dir> <out dir>
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import fxlib as F
import ladders2 as L2
from fxlib import (arr, place, glow_blob, add, add_center, over, over_center, flat, frame,
                   kenney, light_map, PW, PH, TILE, BURST, TORCH)
from ladders2 import glint, sparks, smoke, sweep, finish, luma_decal

OUTDIR = sys.argv[3]
TAU = 2 * math.pi

def setup(hero_x, feet_y):
    F.HERO_X, F.FEET_Y = hero_x, feet_y

def base(lights):
    L = light_map(lights)
    img = F.ground() * L
    for (dx, dy, n) in [(-90, 50, "decal_crack_0"), (250, 70, "decal_bones_0"), (420, -40, "decal_crack_1"), (330, -80, "decal_ash_0")]:
        d = arr(Image.open(f"{F.REPO}/tiles/warrens/{n}.png").convert("RGBA"))
        over(img, d, 120 + dx - 48, F.FEET_Y + dy - 32, 0.9, L)
    return img, L

def shadow(img, x, y):
    sh = glow_blob(26, (0, 0, 0), 1.2); sh[..., 3] *= 0.55
    over_center(img, flat(sh, 56), x, y + 2)

def actor(img, L, layers, x, y, alpha=1.0, tint=None):
    for (fr, ox, oy) in layers:
        if tint is not None:
            fr = fr.copy(); fr[..., :3] = fr[..., :3] * 0.35 + np.array(tint) * 0.65
            over(img, fr, int(x + ox), int(y + oy), alpha)
        else:
            over(img, fr, int(x + ox), int(y + oy), alpha, L * 1.75)

# ---------------------------------------------------------------- sigils (upright, above the head)
def sigil(kind, px, rich):
    """Original sigils drawn at 4x: an RGBA float array, white, to be tinted."""
    S = px * 4; im = Image.new("L", (S, S), 0); d = ImageDraw.Draw(im)
    c = S / 2; lw = max(3, int(S * 0.035))
    def P(x, y): return (c + x * S / 2, c + y * S / 2)
    def poly(pts, close=False):
        q = [P(*p) for p in pts] + ([P(*pts[0])] if close else [])
        d.line(q, fill=255, width=lw, joint="curve")
    def dot(x, y, r=1.0):
        (px_, py_) = P(x, y); rr = lw * r
        d.ellipse((px_ - rr, py_ - rr, px_ + rr, py_ + rr), fill=255)
    def circle(r): d.ellipse((c - r * S / 2, c - r * S / 2, c + r * S / 2, c + r * S / 2), outline=255, width=lw)
    if kind == "iron":       # a hexagon shield cut with a fang and two notches
        hexa = [(math.cos(-math.pi / 2 + k * TAU / 6) * .78, math.sin(-math.pi / 2 + k * TAU / 6) * .78) for k in range(6)]
        poly(hexa, True)
        poly([(-.28, -.42), (.06, .5), (.18, .02), (.36, .14)])
        poly([(-.42, .1), (-.2, .1)]); poly([(.2, -.3), (.42, -.3)])
        for (x, y) in hexa: dot(x, y, 1.1)
        if rich:
            inner = [(x * .6, y * .6) for (x, y) in hexa]; poly(inner, True)
            for (x, y) in hexa: poly([(x * 1.0, y * 1.0), (x * 1.22, y * 1.22)])
    elif kind == "ash":      # a circle holding a flame tongue that curls into a spiral
        circle(.74)
        poly([(0, -.56), (.24, -.1), (.2, .24), (0, .4), (-.2, .24), (-.24, -.1), (0, -.56)])
        poly([(0, .2), (.1, .1), (.06, -.04), (-.06, -.04), (-.08, .08)])
        dot(0, .58); dot(-.5, .42, .8); dot(.5, .42, .8)
        if rich:
            for k in range(8):
                a = -math.pi / 2 + k * TAU / 8 + TAU / 16
                x0, y0 = math.cos(a) * .76, math.sin(a) * .76
                x1, y1 = math.cos(a + .12) * .9, math.sin(a + .12) * .9
                x2, y2 = math.cos(a - .05) * 1.0, math.sin(a - .05) * 1.0
                poly([(x0, y0), (x1, y1), (x2, y2)])
    elif kind == "brine":    # a crystal diamond with a knot of brine in it
        poly([(0, -.84), (.56, 0), (0, .84), (-.56, 0)], True)
        poly([(0, .52), (-.2, .3), (0, .06), (.2, -.18), (0, -.4), (-.2, -.18), (0, .06), (.2, .3), (0, .52)])
        dot(0, -.62, .9); dot(0, .66, .9)
        if rich:
            circle(.95)
            for (x, y) in [(0, -1.0), (1.0, 0), (0, 1.0), (-1.0, 0)]:
                poly([(x * .95 - y * .07, y * .95 + x * .07), (x * 1.1, y * 1.1), (x * .95 + y * .07, y * .95 - x * .07)], True)
    im = im.resize((px, px), Image.LANCZOS)
    g1 = im.filter(ImageFilter.GaussianBlur(px * 0.04)); g2 = im.filter(ImageFilter.GaussianBlur(px * 0.12))
    a = np.clip(arr(im) * 1.0 + arr(g1) * 0.8 + arr(g2) * 0.6, 0, 1.6)
    return a

def add_sigil(fx, kind, cx, cy, px, rich, col, gain):
    a = sigil(kind, px, rich)
    core = np.clip(a - 0.6, 0, 1)
    layer = np.concatenate([np.ones(a.shape + (3,)) * np.array(col), np.clip(a, 0, 1)[..., None]], -1)
    add_center(fx, layer, cx, cy, gain)
    hot = np.concatenate([np.ones(a.shape + (3,)) * np.array((1.0, 0.97, 0.9)), core[..., None]], -1)
    add_center(fx, hot, cx, cy, gain * 0.8)

def rim(fr, col, width=3):
    """A glowing outline round a sprite (Iron Skin's shell)."""
    solid = (fr[..., 3] > 0.35).astype(np.float32)
    a = Image.fromarray((solid * 255).astype(np.uint8))
    grow = a.filter(ImageFilter.MaxFilter(width * 2 + 1)).filter(ImageFilter.GaussianBlur(1.5))
    r = np.clip(arr(grow) - solid, 0, 1)
    return np.concatenate([np.ones(r.shape + (3,)) * np.array(col), r[..., None]], -1)

# ---------------------------------------------------------------- self-buffs
GOLD, EMBER, TEAL, GREEN = (1.0, 0.78, 0.38), (1.0, 0.52, 0.18), (0.42, 0.95, 0.88), (0.6, 0.95, 0.4)
def buff_panel(kind, rng):
    setup(150, 210)
    xs = [150, 450]
    if kind == "iron": hero = lambda: [frame("hero_sellsword_m_leather", "Idle_135", 0), frame("hero_w_m_sabre", "Idle_135", 0)]
    if kind == "ash": hero = lambda: [frame("hero_ashcaller_m_ember", "Idle_135", 0)]
    if kind == "brine": hero = lambda: [frame("hero_saltbinder_f_padded", "Idle_135", 0)]
    col = {"iron": GOLD, "ash": EMBER, "brine": TEAL}[kind]
    head_y = F.FEET_Y - (118 if kind != "brine" else 112)
    lights = []
    for i, x in enumerate(xs):
        lights.append((x, head_y + 20, 70, 0.7 + 0.3 * i, col))
        if kind == "ash": lights.append((x, F.FEET_Y - 30, 60, 0.35 + 0.25 * i, EMBER))
        if kind == "brine": lights.append((x, F.FEET_Y, 70, 0.45 + 0.2 * i, TEAL))
        if kind == "iron" and i: lights.append((x, F.FEET_Y, 70, 0.5, GREEN))
    img, L = base(lights)
    fx = np.zeros_like(img)
    for i, x in enumerate(xs):
        rich = i == 1
        y = F.FEET_Y
        if kind == "brine" and rich:   # Salt Circle: plain white salt on the floor, no runes
            for k in range(140):
                a = rng.uniform(0, TAU); r = rng.gauss(1.0, 0.05)
                over_center(img, glow_blob(rng.uniform(1.0, 1.8), (0.92, 0.95, 0.95), 1.0),
                            x + math.cos(a) * 62 * r, y + math.sin(a) * 41 * r, 0.9, L * 1.4 + 0.25)
        shadow(img, x, y)
        layers = hero()
        back = np.zeros_like(img)
        if kind == "ash":   # an ash swirl round the waist: the far side behind the hero
            for k in range(46):
                a = k * TAU / 46 + rng.uniform(-.1, .1); r = rng.uniform(0.85, 1.1)
                sx, sy = x + math.cos(a) * 44 * r, y - 44 + math.sin(a) * 18 * r - k * 0.5
                pf = smoke(f"smoke_0{k % 5 + 1}", (0.66, 0.62, 0.58), rng.uniform(18, 28), 0.62)
                if math.sin(a) < 0: over_center(img, pf, sx, sy, 1.0, L * 1.3)
        actor(img, L, layers, x, y)
        if kind == "ash":
            for k in range(46):
                a = k * TAU / 46 + rng.uniform(-.1, .1); r = rng.uniform(0.85, 1.1)
                sx, sy = x + math.cos(a) * 44 * r, y - 44 + math.sin(a) * 18 * r - k * 0.5
                pf = smoke(f"smoke_0{k % 5 + 1}", (0.66, 0.62, 0.58), rng.uniform(18, 28), 0.62)
                if math.sin(a) >= 0: over_center(img, pf, sx, sy, 1.0, L * 1.3)
            if rich: sparks(fx, x, y - 44, 26, 46, rng, EMBER, 0.9, rise=0.3)
        if kind == "iron":   # a stone shell: a pale outline round the body
            m = np.zeros((PH, PW), np.float32)
            for (fr, ox, oy) in layers:
                x0, y0 = int(x + ox), int(y + oy); h, w = fr.shape[:2]
                m[y0:y0 + h, x0:x0 + w] = np.maximum(m[y0:y0 + h, x0:x0 + w], fr[..., 3])
            solid = (m > 0.35).astype(np.float32)
            g = Image.fromarray((solid * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(7)).filter(ImageFilter.GaussianBlur(1.5))
            fx += np.clip(arr(g) - solid, 0, 1)[..., None] * np.array((0.78, 0.70, 0.55)) * 0.6
            if rich:   # Unbroken: a pulse of healing rising from the feet
                add_center(fx, flat(glow_blob(50, GREEN, 1.6), 120), x, y, 0.35)
                sparks(fx, x, y - 40, 22, 30, rng, GREEN, 0.8, rise=1.6)
        if kind == "brine":   # droplets rising, a cold shimmer from the feet
            add_center(fx, flat(glow_blob(40, TEAL, 1.6), 100), x, y, 0.3)
            for k in range(18 + 10 * i):
                dx = rng.gauss(0, 16); dy = rng.uniform(10, 95)
                drop = glow_blob(2.2, TEAL, 1.2)
                drop = arr(Image.fromarray((np.clip(drop, 0, 1) * 255).astype(np.uint8)).resize((4, 9)))
                add_center(fx, drop, x + dx, y - dy, 0.6 * (1 - dy / 110) + 0.2)
        # the sigil above the head, a thread of light down to it, motes falling
        px = 52 if not rich else 66
        add_sigil(fx, kind, x, head_y - (0 if not rich else 6), px, rich, col, 0.9 + 0.2 * i)
        for k in range(12):
            t = rng.random()
            add_center(fx, glow_blob(1.4, col, 1.3), x + rng.gauss(0, 7), head_y + 18 + t * 26, 0.5 * (1 - t))
    return finish(img, fx)

# ---------------------------------------------------------------- Shoulder Rush
def rush_panel(rich, rng):
    setup(110, 200)
    H = F.HERO_X; tx = H + 4 * TILE; y = F.FEET_Y
    hx = tx - 70
    foes = [(tx, y, "Idle_270")]
    if rich: foes += [(tx + 48, y - 32, "Idle_225"), (tx + 48, y + 32, "Idle_315")]
    lights = [(tx - 20, y - 30, 90 + 30 * rich, 0.8 + 0.5 * rich, (1.0, 0.8, 0.55))]
    img, L = base(lights)
    # the dust wake along the floor
    for k in range(9):
        t = k / 9
        over_center(img, smoke(f"smoke_0{k % 5 + 1}", (0.36, 0.31, 0.25), 40 + 30 * t, 0.22 + 0.2 * t),
                    H + (hx - H) * t, y - 6 - 8 * t, 1.0, L * 1.5)
    for (fx_, fy_, _) in foes: shadow(img, fx_, fy_)
    shadow(img, hx, y)
    run = lambda: [frame("hero_sellsword_m_leather", "Run_090", 6), frame("hero_w_m_sabre", "Run_090", 6)]
    # afterimages: the same stride, fading, tinted red-gold
    for k, t in enumerate((0.25, 0.45, 0.65)):
        actor(img, L, run(), H + (hx - H) * t, y, 0.07 + 0.07 * k, tint=(0.8, 0.45, 0.2))
    for (fx_, fy_, a) in sorted(foes, key=lambda f: f[1]):
        actor(img, L, [frame("drowned", a, 0)], fx_, fy_)
    actor(img, L, run(), hx, y)
    fx = np.zeros_like(img)
    # speed lines behind him
    for k in range(10):
        ly = y - rng.uniform(15, 85); lx0 = H + rng.uniform(0, 60); lx1 = hx - rng.uniform(25, 60)
        for i in range(0, int(lx1 - lx0), 3):
            t = i / max(1, lx1 - lx0)
            add_center(fx, glow_blob(1.4, (1.0, 0.85, 0.6), 1.2), lx0 + i, ly, 0.12 * t)
    hit = (tx - 18, y - 48)
    add_center(fx, glint(22 + 8 * rich, (1.0, 0.95, 0.85)), *hit, 1.0)
    b, f = sweep(hit[0] + 4, hit[1], 22, 34, 0.0, 2.4, 0.16, (1.0, 0.7, 0.3), (1.0, 0.95, 0.8), 0.9)
    fx += b + f
    sparks(fx, *hit, 22 + 14 * rich, 22, rng, (1.0, 0.8, 0.45), 0.9)
    if rich:   # Battering Ram: a plain shockwave on the floor, the neighbours struck
        ys, xs_ = np.mgrid[0:PH, 0:PW].astype(np.float32)
        rho = np.sqrt(((xs_ - tx) / 96) ** 2 + ((ys - y) / 64) ** 2)
        wave = np.exp(-((rho - 1) / 0.07) ** 2) * 0.9 + np.exp(-((rho - 0.75) / 0.18) ** 2) * 0.25
        fx += wave[..., None] * np.array((1.0, 0.78, 0.45))
        for (fx_, fy_, _) in foes[1:]:
            add_center(fx, glint(12, (1.0, 0.95, 0.85)), fx_ - 4, fy_ - 48, 0.8)
            sparks(fx, fx_, fy_ - 48, 10, 14, rng, (1.0, 0.8, 0.45), 0.8)
    return finish(img, fx)

# ---------------------------------------------------------------- Flashfire
def nova_panel(rich, rng):
    setup(300, 152)
    H, y = F.HERO_X, F.FEET_Y
    R = 3 if rich else 2
    rx, ry = R * 68, R * 45
    foes = [(H + math.cos(a) * rx * 0.92, y + math.sin(a) * ry * 0.92, d) for (a, d) in
            [(0.25, "Idle_270"), (2.6, "Idle_045"), (4.3, "Idle_135"), (1.5, "Idle_000")]]
    lights = [(H, y, rx * 1.1, 1.1 + 0.4 * rich, (1.0, 0.5, 0.18))]
    img, L = base(lights)
    # radial streaks of fire burned into the floor (drawn top-down, laid flat)
    S = 600; top = Image.new("L", (S, S), 0); d = ImageDraw.Draw(top); c = S / 2; ends = []
    for k in range(40):
        a = k * TAU / 40 + rng.uniform(-.05, .05)
        r0, r1 = S * rng.uniform(0.04, 0.12), S * rng.uniform(0.22, 0.48)
        pts = []
        for i in range(7):
            r = r0 + (r1 - r0) * i / 6; aa = a + rng.uniform(-.04, .04)
            pts.append((c + math.cos(aa) * r, c + math.sin(aa) * r))
        d.line(pts, fill=int(rng.uniform(90, 230)), width=int(rng.uniform(2, 8)), joint="curve")
        ends.append((math.cos(a) * r1 / (S / 2), math.sin(a) * r1 / (S / 2)))
    top = top.filter(ImageFilter.GaussianBlur(3))
    t_ = arr(top)
    streaks = np.concatenate([np.ones(t_.shape + (3,)) * np.array((1.0, 0.45, 0.12)), t_[..., None]], -1)
    scorch = np.concatenate([np.ones(t_.shape + (3,)) * 0.02, t_[..., None] * 0.6], -1)
    over_center(img, flat(scorch, rx * 2.2), H, y, 0.8)
    for (fx_, fy_, _) in foes: shadow(img, fx_, fy_)
    shadow(img, H, y)
    fx_back = np.zeros_like(img)
    add_center(fx_back, flat(streaks, rx * 2.2), H, y, 0.75)
    for (ex, ey) in ends[::3]:
        f = place(rng.choice(TORCH), rng.uniform(22, 36))
        add(fx_back, f, int(H + ex * rx * 1.1 - f.shape[1] / 2), int(y + ey * ry * 1.1 - f.shape[0] * 0.9), 0.6)
    add_center(fx_back, flat(glow_blob(80, (1.0, 0.75, 0.4), 1.4), rx * 1.0), H, y, 0.8)
    if rich:   # Wide Ring: a second pulse chasing the first
        add_center(fx_back, flat(streaks, rx * 1.4), H, y, 0.5)
    img += fx_back
    acts = [([frame("drowned", a, 0)], fx_, fy_) for (fx_, fy_, a) in foes]
    acts.append(([frame("hero_ashcaller_m_ember", "Cast_135", 4)], H, y))
    for (lay, ax, ay) in sorted(acts, key=lambda a: a[2]): actor(img, L, lay, ax, ay)
    fx = np.zeros_like(img)
    for (fx_, fy_, _) in foes:   # each foe caught flares
        add_center(fx, place(BURST, 46 + 10 * rich), fx_, fy_ - 40, 0.8)
        sparks(fx, fx_, fy_ - 40, 10, 18, rng, (1.0, 0.6, 0.25), 0.8)
    sparks(fx, H, y - 20, 30 + 20 * rich, rx * 0.8, rng, (1.0, 0.6, 0.25), 0.7, rise=0.3)
    return finish(img, fx)

# ---------------------------------------------------------------- Bind the Drowned
def pool(img, fx, L, cx, cy, w, rng):
    """A pool of black water opening in the floor, cold light from it."""
    h = w * 0.42
    ys, xs = np.mgrid[0:PH, 0:PW].astype(np.float32)
    rho = np.sqrt(((xs - cx) / (w / 2)) ** 2 + ((ys - cy) / (h / 2)) ** 2)
    inside = np.clip((1 - rho) / 0.08, 0, 1)[..., None]
    water = np.array((0.02, 0.05, 0.06))
    img[:] = img * (1 - inside) + water * inside
    wob = 1 + 0.04 * np.sin(np.arctan2(ys - cy, xs - cx) * 7 + rng.uniform(0, 6))
    fx += (np.exp(-((rho * wob - 1) / 0.06) ** 2) * 0.28)[..., None] * np.array(TEAL)
    for r in (0.6, 1.25):
        fx += (np.exp(-((rho * wob - r) / 0.03) ** 2) * 0.08)[..., None] * np.array(TEAL)
    fx += (np.clip(1 - rho, 0, 1) ** 2 * 0.12)[..., None] * np.array(TEAL)

def rising(img, L, fx, x, y, cut, rng):
    """The Drowned rising: drawn down to the water line, streaming water."""
    fr, ox, oy = frame("drowned", "Idle_270", 0)
    fr = fr.copy(); h = fr.shape[0]
    line = int(h * cut)
    fr[line:, :, 3] = 0
    fr[line - 6:line, :, 3] *= np.linspace(1, 0, 6)[:, None]
    over(img, fr, int(x + ox), int(y + oy + h * (1 - cut) * 0.55), 1.0, L * 1.9)
    for k in range(12):
        sx = x + rng.gauss(0, 9); sy0 = y - rng.uniform(30, 80)
        for i in range(0, int(rng.uniform(10, 26)), 2):
            add_center(fx, glow_blob(1.2, TEAL, 1.1), sx, sy0 + i, 0.25)

def bind_panel(rich, rng):
    setup(130, 200)
    H, y = F.HERO_X, F.FEET_Y
    pools = [(H + 150, y + 6, 1.0, 0.82)] + ([(H + 300, y - 44, 0.85, 0.6)] if rich else [])
    lights = [(px_, py_, 90, 0.9, TEAL) for (px_, py_, _, _) in pools] + [(H + 26, y - 56, 40, 0.5, TEAL)]
    img, L = base(lights)
    fx = np.zeros_like(img)
    for (px_, py_, s, cut) in sorted(pools, key=lambda p: p[1]):
        pool(img, fx, L, px_, py_, 130 * s, rng)
    shadow(img, H, y)
    actor(img, L, [frame("hero_saltbinder_f_padded", "Cast_090", 4)], H, y)
    for (px_, py_, s, cut) in sorted(pools, key=lambda p: p[1]):
        rising(img, L, fx, px_, py_, cut, rng)
    add_center(fx, glow_blob(10, TEAL, 1.6), H + 28, y - 56, 0.8)
    for (px_, py_, s, cut) in pools:
        sparks(fx, px_, py_ - 20, 16, 40 * s, rng, TEAL, 0.6, rise=1.0)
    return finish(img, fx)

# ---------------------------------------------------------------- the sheets
def sheet(name, title, sub, panels, credits):
    blocks = []
    head = Image.new("RGB", (PW, 74), L2.BG); d = ImageDraw.Draw(head)
    d.text((14, 10), title, font=ImageFont.truetype(F.REPO + "/fonts/MarcellusSC.ttf", 30), fill=L2.INK)
    d.text((14, 48), sub, font=L2.fS, fill=(176, 158, 128))
    blocks.append(head)
    for (t1, t2, fn) in panels:
        p = Image.fromarray((np.clip(fn(), 0, 1) * 255).astype(np.uint8))
        cap = Image.new("RGB", (PW, 58), L2.BG); d = ImageDraw.Draw(cap)
        d.text((14, 6), t1, font=L2.fH, fill=L2.INK); d.text((14, 34), t2, font=L2.fT, fill=L2.TEXT)
        blocks += [cap, p]
    foot = Image.new("RGB", (PW, 44), L2.BG); d = ImageDraw.Draw(foot)
    d.text((14, 6), credits[0], font=L2.fS, fill=L2.DIM); d.text((14, 23), credits[1], font=L2.fS, fill=L2.DIM)
    blocks.append(foot)
    out = Image.new("RGB", (PW, sum(b.height for b in blocks)), L2.BG); yy = 0
    for b in blocks: out.paste(b, (0, yy)); yy += b.height
    out.save(os.path.join(OUTDIR, name)); print(name, out.size)

R = lambda s: random.Random(s)
if __name__ == "__main__":
    import flash
    which = sys.argv[4:]   # superseded sheets only; others2.py draws effects_others.png
    if "buffs_first_pass" in which:   # superseded by buffs2.py; never the default
        sheet("effects_buffs_first_pass.png", "Self-buffs: a sigil above the head",
              "EFFECTS.md section 5b. Left: the buff. Right: with its capstone (a richer sigil).", [
                  ("Iron Skin  ·  Unbroken", "A shield sigil; a stone shell round the body. Unbroken: healing rises.",
                   lambda: buff_panel("iron", R(1))),
                  ("Ash Ward  ·  Burning Ward", "A flame sigil; ash swirls at the waist. Burning Ward: embers in it.",
                   lambda: buff_panel("ash", R(2))),
                  ("Brine Mend  ·  Salt Circle", "A crystal sigil; droplets rise. Salt Circle: white salt on the floor.",
                   lambda: buff_panel("brine", R(3))),
              ], ("Heroes: our sprites. Ash: Kenney smoke (CC0).", "Sigils, shells, droplets, salt and light: drawn in code."))
    if "others_first_pass" in which:   # superseded by others2.py; never the default
        sheet("effects_others_first_pass.png", "The others: motion, ground, water",
              "EFFECTS.md section 5c. No runes, so the ring stays the signature attack's.", [
                  ("Shoulder Rush", "Afterimages and a dust wake; a star and a short arc where he lands.",
                   lambda: rush_panel(False, R(4))),
                  ("Shoulder Rush  ·  Battering Ram", "A shockwave on the floor strikes the foes beside the target.",
                   lambda: rush_panel(True, R(5))),
                  ("Flashfire", "Called down as a pillar; it rolls out as a wave of fire, two tiles.",
                   lambda: flash.flash_panel("reach", False, 6)),
                  ("Flashfire  ·  Wide Ring", "A higher, thicker pillar; the wave rolls out three tiles.",
                   lambda: flash.flash_panel("reach", True, 7)),
                  ("Bind the Drowned", "Black water opens; the Drowned rises, streaming.",
                   lambda: bind_panel(False, R(8))),
                  ("Bind the Drowned  ·  Two Bound", "Two pools, two Drowned, one further out of the water.",
                   lambda: bind_panel(True, R(9))),
              ], ("Heroes and Drowned: our sprites. Fire: CC0 'Fire and spell animations'; dust: Kenney (CC0).",
                  "Afterimages, streaks, water, shockwave and light: drawn in code."))
