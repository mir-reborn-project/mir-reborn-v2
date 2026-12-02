# Self-buffs, second pass: the sigil above the head stays; the body effects become physical
# (stone, silky ash, real water), and each gets its capstone and its power move side by side.
# usage: python3 -I buffs2.py <repo> <downloads dir> <out dir>
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import fxlib as F
import ladders2 as L2
import others as O
from fxlib import arr, glow_blob, add, add_center, over, over_center, flat, frame, PW
from ladders2 import sparks, finish

TAU = 2 * math.pi
NOISE = arr(Image.open(F.REPO + "/tiles/noise.png").convert("RGBA"))
STONE = arr(Image.open(F.REPO + "/tiles/warrens/wall_side.png").convert("RGB"))
def nz(u, v, ch=0):
    return NOISE[np.asarray(v).astype(int) % 256, np.asarray(u).astype(int) % 256, ch]

SIGIL = {   # the buff's colour, then its power move's (section 6: bloodier, hotter, deeper)
    "iron": ((1.0, 0.78, 0.38), (0.95, 0.2, 0.12)),
    "ash": ((1.0, 0.52, 0.18), (0.58, 0.72, 1.0)),
    "brine": ((0.42, 0.95, 0.88), (0.4, 0.48, 1.0)),
}
HEROES = {
    "iron": lambda: [frame("hero_sellsword_m_leather", "Idle_135", 0), frame("hero_w_m_sabre", "Idle_135", 0)],
    "ash": lambda: [frame("hero_ashcaller_m_ember", "Idle_135", 0)],
    "brine": lambda: [frame("hero_saltbinder_f_padded", "Idle_135", 0)],
}

def petrify(layers, x, y, k, crack_col=None):
    """Iron Skin: the hero partly turned to grainy stone, cracked. Returns (layers, additive crack glow)."""
    out = []; glow = None
    for (fr, ox, oy) in layers:
        h, w = fr.shape[:2]
        ys, xs = np.mgrid[0:h, 0:w].astype(np.float32)
        X, Y = xs + x + ox, ys + y + oy
        st = STONE[(Y * 1.3).astype(int) % STONE.shape[0], (X * 1.3).astype(int) % STONE.shape[1]]
        grey = (0.4 + 0.6 * st.mean(-1, keepdims=True)) * np.array((0.86, 0.84, 0.8))   # pale weathered stone
        a = fr[..., 3:4]
        cr = np.exp(-((nz(X * 2.2, Y * 2.2, 2) - 0.5) / 0.018) ** 2)[..., None] * a   # crack lines
        fr2 = fr.copy()
        fr2[..., :3] = fr[..., :3] * (1 - k) + grey * k
        fr2[..., :3] *= (1 - cr * 0.75)
        out.append((fr2, ox, oy))
        if crack_col is not None:
            g = np.concatenate([np.ones((h, w, 3)) * np.array(crack_col), cr * 0.9], -1)
            glow = (glow or []) + [(g, ox, oy)]
    return out, glow

def ash_strands(x, y, rng, n=20):
    """Ash Ward: silky grey strands of ash swirling round the waist. Returns (behind, in front) opacity maps."""
    SS = 2; ims = [Image.new("L", (PW * SS, F.PH * SS), 0) for _ in range(2)]
    ds = [ImageDraw.Draw(im) for im in ims]
    cx, cy = x, y - 46
    for k in range(n):
        a0 = rng.uniform(0, TAU); span = rng.uniform(2.6, 4.6); A = rng.uniform(2, 7); fq = rng.uniform(1.2, 2.2)
        ph = rng.uniform(0, TAU); w = rng.uniform(0.6, 1.8); al = rng.uniform(0.25, 0.55)
        rr = rng.uniform(0.85, 1.15); rise = rng.uniform(-6, 10)
        prev = None
        for i in range(60):
            t = i / 59; th = a0 + span * t
            px_ = cx + math.cos(th) * 40 * rr
            py_ = cy + math.sin(th) * 15 * rr + A * math.sin(fq * th + ph) - rise * t
            q = (px_ * SS, py_ * SS)
            if prev is not None:
                fade = math.sin(math.pi * t)
                ds[0 if math.sin(th) < 0 else 1].line([prev, q], fill=int(255 * al * fade), width=max(1, int(w * SS)))
            prev = q
    out = []
    for im in ims:
        im = im.resize((PW, F.PH), Image.LANCZOS)
        out.append(np.clip(arr(im) * 1.2 + arr(im.filter(ImageFilter.GaussianBlur(2.5))) * 0.8, 0, 0.9))
    return out

def droplet(img, x, y, s, col, alpha=0.7):
    """A drop of brine: a small elongated drop of water with a bright point, no glow."""
    S = 4; w, h = max(3, int(4 * s)), max(4, int(6 * s))
    im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    c = tuple(int(255 * v) for v in col)
    d.ellipse([0, h * S * 0.25, w * S - 1, h * S - 1], fill=c + (255,))
    d.polygon([(w * S / 2, 0), (w * S * 0.15, h * S * 0.55), (w * S * 0.85, h * S * 0.55)], fill=c + (255,))
    d.ellipse([w * S * 0.25, h * S * 0.5, w * S * 0.5, h * S * 0.72], fill=(255, 255, 255, 255))
    dr = arr(im.resize((w, h), Image.LANCZOS)); dr[..., 3] *= alpha
    over_center(img, dr, x, y)

def motes(img, x, y, n, col, rng, height=80, alpha=0.6):   # rising motes, laid over (no glow)
    for _ in range(n):
        up = rng.uniform(0, height); m = glow_blob(rng.uniform(0.9, 1.8), col, 1.0)
        m[..., 3] *= alpha * (1 - up / (height * 1.2))
        over_center(img, m, x + rng.gauss(0, 12), y - 8 - up)

def hero_panel(kind, rng):
    saved = (F.PH, F.FEET_Y, F.HERO_X)
    F.PH, F.FEET_Y, F.HERO_X = 300, 225, 100
    xs = [100, 300, 500]; Y = F.FEET_Y
    head = Y - (118 if kind != "brine" else 112)
    lights = []
    for v, x in enumerate(xs):
        col = SIGIL[kind][1 if v == 2 else 0]
        lights.append((x, head + 20, 70, 0.55 + 0.15 * v, col))
        lights.append((x, Y - 50, 80, 0.45, (0.9, 0.88, 0.82)))   # a soft light on the hero, so the body reads
        if kind == "ash" and v >= 1: lights.append((x, Y - 40, 60, 0.35, SIGIL[kind][1 if v == 2 else 0]))
    img, L = O.base(lights)
    fx = np.zeros_like(img)
    for v, x in enumerate(xs):
        rich = v >= 1; power = v == 2
        col = SIGIL[kind][1 if power else 0]
        if kind == "brine" and rich:   # Salt Circle: a ring of plain white salt on the floor
            for k in range(150):
                a = rng.uniform(0, TAU); r = rng.gauss(1.0, 0.05)
                g = glow_blob(rng.uniform(0.9, 1.7), (0.9, 0.93, 0.93), 1.0); g[..., 3] *= 0.85
                over_center(img, g, x + math.cos(a) * 62 * r, Y + math.sin(a) * 41 * r)
        O.shadow(img, x, Y)
        layers = HEROES[kind]()
        if kind == "ash":
            back, front = ash_strands(x, Y, rng)
            ashc = np.array((0.66, 0.63, 0.6))
            img[:] = img * (1 - back[..., None] * 0.8) + ashc * back[..., None] * 0.8
        if kind == "brine":
            water = (0.32, 0.42, 0.9) if power else (0.62, 0.8, 0.88)
            drops = []
            for k in range(34):
                t = k / 33; th = t * 2.5 * TAU + v
                r = 24 - t * 8
                drops.append((x + math.cos(th) * r, Y - 8 - t * 104 + math.sin(th) * r * 0.35, 1.2 - 0.6 * t, math.sin(th) > 0))
            for (dx, dy, s, fr_) in drops:
                if not fr_: droplet(img, dx, dy, s, water, 0.55)
            ripple = glow_blob(30, water, 1.2); ripple[..., 3] *= 0.25
            over_center(img, flat(ripple, 80), x, Y + 2)
        glow = None
        if kind == "iron":
            layers, glow = petrify(layers, x, Y, 0.62 + 0.04 * v, crack_col=col if power else None)
        O.actor(img, L, layers, x, Y)
        if glow:
            for (g, ox, oy) in glow: add(fx, g, int(x + ox), int(Y + oy), 0.9)
        if kind == "iron":   # dust and stone chips falling off the shell
            for k in range(22):
                g = glow_blob(rng.uniform(0.7, 1.4), (0.6, 0.58, 0.54), 1.0); g[..., 3] *= 0.8
                over_center(img, g, x + rng.gauss(0, 13), Y - rng.uniform(0, 70))
            if rich:   # Unbroken: healing rising, pale gold-green motes
                motes(img, x, Y, 24, (0.8, 0.9, 0.6), rng, 90, 0.7)
        if kind == "ash":
            img[:] = img * (1 - front[..., None] * 0.8) + ashc * front[..., None] * 0.8
            for k in range(16):   # flakes of ash drifting
                g = glow_blob(rng.uniform(0.8, 1.5), (0.7, 0.68, 0.64), 1.0); g[..., 3] *= 0.7
                over_center(img, g, x + rng.gauss(0, 30), Y - 46 + rng.gauss(0, 18))
            if rich:   # Burning Ward: embers caught in the ash (blue-edged in the power move)
                sparks(fx, x, Y - 46, 26, 44, rng, col if power else (1.0, 0.52, 0.18), 0.8, rise=0.3)
        if kind == "brine":
            for (dx, dy, s, fr_) in drops:
                if fr_: droplet(img, dx, dy, s, water, 0.7)
        # the sigil above the head, a little quieter than before; richer with the capstone
        px = 52 if not rich else 66
        O.add_sigil(fx, kind, x, head - (0 if not rich else 6), px, rich, col, 0.75 + 0.15 * v)
        for k in range(10):
            t = rng.random()
            add_center(fx, glow_blob(1.3, col, 1.3), x + rng.gauss(0, 6), head + 18 + t * 24, 0.4 * (1 - t))
    out = finish(img, fx)
    F.PH, F.FEET_Y, F.HERO_X = saved
    return out

if __name__ == "__main__":
    OUTDIR = sys.argv[3]
    rows = [
        ("iron", "Iron Skin  ·  Unbroken  ·  power move", "Part turned to stone, cracked, shedding dust; healing; the cracks crimson."),
        ("ash", "Ash Ward  ·  Burning Ward  ·  power move", "Silky strands of ash at the waist; embers caught in them; blue-edged."),
        ("brine", "Brine Mend  ·  Salt Circle  ·  power move", "Drops of brine spiral up the body; white salt on the floor; deep blue."),
    ]
    blocks = []
    head = Image.new("RGB", (PW, 74), L2.BG); d = ImageDraw.Draw(head)
    d.text((14, 10), "Self-buffs, second pass", font=ImageFont.truetype(F.REPO + "/fonts/MarcellusSC.ttf", 30), fill=L2.INK)
    d.text((14, 48), "EFFECTS.md section 5b. Each row: the buff, with its capstone, its power move.", font=L2.fS, fill=(176, 158, 128))
    blocks.append(head)
    for i, (k, t1, t2) in enumerate(rows):
        p = Image.fromarray((np.clip(hero_panel(k, random.Random(60 + i)), 0, 1) * 255).astype(np.uint8))
        cap = Image.new("RGB", (PW, 58), L2.BG); d = ImageDraw.Draw(cap)
        d.text((14, 6), t1, font=L2.fH, fill=L2.INK); d.text((14, 34), t2, font=L2.fT, fill=L2.TEXT)
        blocks += [cap, p]
    foot = Image.new("RGB", (PW, 44), L2.BG); d = ImageDraw.Draw(foot)
    d.text((14, 6), "Heroes: our sprites. Stone: the Warrens' wall texture.", font=L2.fS, fill=L2.DIM)
    d.text((14, 23), "Sigils, stone, ash, brine, salt and light: drawn in code.", font=L2.fS, fill=L2.DIM)
    blocks.append(foot)
    out = Image.new("RGB", (PW, sum(b.height for b in blocks)), L2.BG); y = 0
    for b in blocks: out.paste(b, (0, y)); y += b.height
    out.save(os.path.join(OUTDIR, "effects_buffs.png")); print(out.size)
