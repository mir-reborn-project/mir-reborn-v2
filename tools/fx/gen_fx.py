# The game's effect textures (EFFECTS.md section 8): every effect a named PNG slot in fx/,
# drawn with the mock-ups' own code so the game moves what the sheets showed.
# Most are white shapes to tint in the game (modulate); the water, the cracks and the fire keep
# their own colours. Top-down ones (rings, pools, cracks) are laid flat by fx.gd (2:3).
# usage: python3 -I tools/fx/gen_fx.py <repo> <downloads dir> <out dir, normally fx>
import sys, os, glob, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import fxlib as F
import ladders2 as L2
import others as O
from fxlib import arr

OUT = sys.argv[3]
os.makedirs(OUT, exist_ok=True)
TAU = 2 * math.pi
NOISE = arr(Image.open(F.REPO + "/tiles/noise.png").convert("RGBA"))
def nz(u, v, ch=0):
    return NOISE[np.asarray(v).astype(int) % 256, np.asarray(u).astype(int) % 256, ch]

def save(name, a):
    """a: float RGBA (straight alpha) or an alpha-only array (saved white)."""
    if a.ndim == 2:
        a = np.concatenate([np.ones(a.shape + (3,)), a[..., None]], -1)
    Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).save(os.path.join(OUT, name + ".png"))
    print(name, a.shape[1], "x", a.shape[0])

def blur(a, r):
    return arr(Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r)))

def lines(S, strokes, lw, box=(0.12, 0.76)):
    im = Image.new("L", (S, S), 0); d = ImageDraw.Draw(im)
    for st in strokes:
        d.line([(x * S * box[1] + S * box[0], y * S * box[1] + S * box[0]) for (x, y) in st], fill=255, width=lw, joint="curve")
    return im

# ---------------------------------------------------------------- soft shapes
def glow(px=64):
    ys, xs = np.mgrid[0:px, 0:px].astype(np.float32); c = (px - 1) / 2
    d = np.sqrt((xs - c) ** 2 + (ys - c) ** 2) / (px / 2)
    return np.clip(1 - d, 0, 1) ** 2

def spark(px=32):
    return np.clip(L2.glint(px / 2 - 0.5, (1, 1, 1))[..., 3], 0, 1)[:px, :px]

def smoke(i, px=128):
    k = arr(F.kenney(f"smoke_0{i}").resize((px, px), Image.LANCZOS))
    return k[..., 3] * (k[..., :3].mean(-1) if k[..., 3].min() > 0.99 else 1)

# ---------------------------------------------------------------- runes: one strip per class
# Row 0: the glyph with its halo (tint it); row 1: the stroke alone (the white core). Upright,
# "up" is the top of the cell; fx.gd turns each to point out of its ring.
GLYPH_SETS = {"fury": L2.FURY, "cinders": F.GLYPHS, "tithe": L2.TITHE}
def rune_strip(glyphs, px=64):
    out = np.zeros((px * 2, px * 5), np.float32)
    for k in range(5):
        im = lines(px * 4, glyphs[k], int(px * 4 * 0.085)).resize((px, px), Image.LANCZOS)
        sharp = arr(im)
        halo = np.clip(sharp + blur(sharp, px * 0.06) * 0.8 + blur(sharp, px * 0.16) * 0.45, 0, 1)
        out[:px, k * px:(k + 1) * px] = halo
        out[px:, k * px:(k + 1) * px] = sharp
    return out

def ring(px=256):
    """The spell ring's circles, top-down (Firebolt and Salt Charm keep them; Cleave's runes stand alone)."""
    S = px * 4; im = Image.new("L", (S, S), 0); d = ImageDraw.Draw(im)
    c = S / 2; R = S * 0.47; lw = max(2, int(S * 0.012))
    for rr in (R, R * 0.93, S * 0.19):
        d.ellipse((c - rr, c - rr, c + rr, c + rr), outline=255, width=lw)
    a = arr(im.resize((px, px), Image.LANCZOS))
    return np.clip(a + blur(a, px * 0.01) * 0.8, 0, 1)

def outer_ring(px=256):
    return np.clip(F.outer_ring(px)[..., 3], 0, 1)

# ---------------------------------------------------------------- Cleave's swing
def sweep(px=256):
    """Top-down: a blade's smear round the centre, its head at angle 0 (+x), its tail behind it
    (counter-clockwise), broken like motion blur. The ring sits at 0.8 of the half-width."""
    ys, xs = np.mgrid[0:px, 0:px].astype(np.float32); c = (px - 1) / 2
    dx, dy = (xs - c) / (px * 0.4), (ys - c) / (px * 0.4)
    rho = np.sqrt(dx * dx + dy * dy); th = np.arctan2(dy, dx)
    extent = 2.6
    rel = (-th) % TAU
    ramp = np.where(rel < extent, 1 - rel / extent, 0) ** 1.7
    lead = np.where(th > 0, np.exp(-(th / 0.12) ** 2), 0)
    ramp = np.maximum(ramp, lead)
    prof = np.exp(-((rho - 1) / 0.13) ** 2)
    streak = 0.45 + 0.55 * nz(th / TAU * 1024, rho * 90, 2)
    fray = np.clip(ramp * 1.4 - 0.25 * nz(th / TAU * 512, rho * 30, 1), 0, 1)
    core = np.exp(-((rho - 1) / 0.04) ** 2) * ramp ** 2.5 * 0.55
    return np.clip(prof * fray * streak + core, 0, 1)

# ---------------------------------------------------------------- fire (the CC0 pack, its own colours)
def frames(folder, n, px, step):
    fs = [f for f in sorted(glob.glob(f"{F.DL}/fireandspell/x/{folder}/*.png")) if "converted" not in f]
    return [arr(Image.open(f).convert("RGBA").resize((px, px), Image.LANCZOS)) for f in fs[::step][:n]]

def strip(fr):
    return np.concatenate(fr, 1)

def pillar(w=64, h=256):
    ys, xs = np.mgrid[0:h, 0:w].astype(np.float32)
    X = (xs - (w - 1) / 2) / (w * 0.5)
    t = ys / (h - 1)
    prof = np.exp(-(X / 0.62) ** 4) * (0.85 + 0.15 * nz(xs * 0.8 + 128, ys * 0.12, 3)) + np.exp(-(X / 0.9) ** 2) * 0.3
    a = prof * np.clip(t * 6, 0, 1) * np.clip((1 - t) * 14, 0, 1)
    core = np.exp(-(X / 0.2) ** 2) * a
    rgb = np.ones((h, w, 3)) * np.array((1.0, 0.42, 0.08)) * (1 - core[..., None]) + np.array((1.0, 0.93, 0.68)) * core[..., None]
    return np.concatenate([rgb, np.clip(a, 0, 1)[..., None]], -1)

def fire_band(px=256):
    """Top-down: the band of fire behind the wave's crest (bright at the rim, dying inward), white."""
    ys, xs = np.mgrid[0:px, 0:px].astype(np.float32); c = (px - 1) / 2
    r = np.sqrt((xs - c) ** 2 + (ys - c) ** 2) / (px * 0.46); th = np.arctan2(ys - c, xs - c)
    edge = 1 + 0.03 * np.sin(5 * th)
    k = np.clip((r / edge - 0.45) / 0.55, 0, 1) * (r < edge)
    a = k ** 1.4 * (0.7 + 0.3 * nz(xs * 0.6, ys * 0.6, 0)) + np.exp(-((r - edge) / 0.025) ** 2) * 0.8
    return np.clip(a, 0, 1)

def burnt(px=256):
    ys, xs = np.mgrid[0:px, 0:px].astype(np.float32); c = (px - 1) / 2
    r = np.sqrt((xs - c) ** 2 + (ys - c) ** 2) / (px * 0.46)
    a = np.clip(1 - r, 0, 1) ** 0.6 * (0.55 + 0.45 * nz(xs * 0.9 + 40, ys * 0.9, 1)) * 0.85
    return np.concatenate([np.ones((px, px, 3)) * np.array((0.05, 0.03, 0.02)), a[..., None]], -1)

# ---------------------------------------------------------------- salt, water, stone
def charm(px=32):
    return np.clip(L2.charm(px / 4, (1, 1, 1))[..., 3], 0, 1)[:px, :px]

def shards(px=128):
    buf = np.zeros((F.PH, F.PW, 3), np.float32)
    saved = F.PH
    L2.shards(buf, px, px, 30, px * 0.36, random.Random(3), (0.5, 0.5, 0.5), (1, 1, 1), 1.0)
    a = buf[px // 2:px // 2 + px, px // 2:px // 2 + px].max(-1)
    return np.clip(a, 0, 1)

def drop(w=8, h=12):
    S = 4; im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse([0, h * S * 0.25, w * S - 1, h * S - 1], fill=(255, 255, 255, 170))
    d.polygon([(w * S / 2, 0), (w * S * 0.15, h * S * 0.55), (w * S * 0.85, h * S * 0.55)], fill=(255, 255, 255, 170))
    d.ellipse([w * S * 0.25, h * S * 0.5, w * S * 0.5, h * S * 0.72], fill=(255, 255, 255, 255))
    return arr(im.resize((w, h), Image.LANCZOS))

def pool(px=192, seed=1.3):
    """Black water, top-down and already laid flat (2:3): a damp edge, a sheen of light on its far
    half broken by ripples, darker toward the middle. Its own colours (fx.gd tints it deep blue)."""
    h = px * 2 // 3
    ys, xs = np.mgrid[0:h, 0:px].astype(np.float32)
    dx, dy = (xs - px / 2) / (px * 0.36), (ys - h / 2) / (h * 0.36)
    rho = np.sqrt(dx * dx + dy * dy); th = np.arctan2(dy, dx)
    r = rho / (1 + 0.035 * np.sin(3 * th + seed) + 0.025 * np.sin(7 * th + 2 * seed))
    inside = np.clip((1 - r) / 0.05, 0, 1)
    damp = np.clip((1.38 - r) / 0.38, 0, 1) * (1 - inside) * np.clip(0.6 + 0.5 * nz(xs * 1.6 + 50, ys * 1.6, 2), 0, 1)
    depth = np.clip(1 - r, 0, 1)[..., None]
    water = np.array((0.035, 0.06, 0.065)) * (1 - depth) + np.array((0.01, 0.03, 0.035)) * depth
    ripple = (0.5 + 0.5 * np.sin(r * 26 - seed)) ** 4 * (0.6 + 0.4 * nz(xs * 2, ys * 2, 1))
    sheen = (inside * np.exp(-((dy + 0.45) / 0.3) ** 2) * (0.2 + 0.8 * ripple) * 0.11)[..., None]
    rgb = water + sheen * np.array((0.75, 0.8, 0.82)) * 4
    rgb = rgb * inside[..., None] + np.array((0.02, 0.018, 0.015)) * (1 - inside[..., None])
    a = np.clip(inside + damp * 0.5, 0, 1)
    return np.concatenate([rgb, a[..., None]], -1)

def cracks(px=192):
    """The Warrens' crack decals gathered round one point, top-down-on-screen (no squash needed)."""
    h = px * 2 // 3; out = np.zeros((h, px), np.float32)
    for (n, dx, dy) in [("decal_crack_0", -30, 10), ("decal_crack_1", 30, -6), ("decal_crack_2", 4, 20), ("decal_crack_1", -8, -14)]:
        d = arr(Image.open(f"{F.REPO}/tiles/warrens/{n}.png").convert("RGBA"))[..., 3]
        y0, x0 = int(h / 2 + dy - d.shape[0] / 2), int(px / 2 + dx - d.shape[1] / 2)
        ys0, xs0 = max(0, y0), max(0, x0); ys1, xs1 = min(h, y0 + d.shape[0]), min(px, x0 + d.shape[1])
        out[ys0:ys1, xs0:xs1] = np.maximum(out[ys0:ys1, xs0:xs1], d[ys0 - y0:ys1 - y0, xs0 - x0:xs1 - x0])
    ys, xs = np.mgrid[0:h, 0:px].astype(np.float32)
    fade = np.clip(1.15 - np.sqrt(((xs - px / 2) / (px / 2)) ** 2 + ((ys - h / 2) / (h / 2)) ** 2), 0, 1)
    return np.clip(out * 1.25 * fade, 0, 1)

def sigils(px=96):
    """Row: iron, ash, brine; column 0 plain, 1 with the capstone (richer). White, glow baked in."""
    out = np.zeros((px * 3, px * 2), np.float32)
    for i, kind in enumerate(("iron", "ash", "brine")):
        for j, rich in enumerate((False, True)):
            size = 52 if not rich else 66
            a = np.clip(O.sigil(kind, size, rich), 0, 1)
            o = (px - size) // 2
            out[i * px + o:i * px + o + size, j * px + o:j * px + o + size] = a
    return out

def ash(px=128, front=True, seed=2):
    """Ash Ward's silky strands round the waist, the near or far half, on screen (already flat)."""
    h = px // 2; SS = 3; im = Image.new("L", (px * SS, h * SS), 0); d = ImageDraw.Draw(im)
    rng = random.Random(seed); cx, cy = px / 2, h / 2
    for k in range(20):
        a0 = rng.uniform(0, TAU); span = rng.uniform(2.6, 4.6); A = rng.uniform(2, 6); fq = rng.uniform(1.2, 2.2)
        ph = rng.uniform(0, TAU); w = rng.uniform(0.6, 1.8); al = rng.uniform(0.3, 0.6); rr = rng.uniform(0.85, 1.1)
        prev = None
        for i in range(60):
            t = i / 59; th = a0 + span * t
            q = ((cx + math.cos(th) * px * 0.36 * rr) * SS, (cy + math.sin(th) * h * 0.3 * rr + A * math.sin(fq * th + ph)) * SS)
            if prev is not None and ((math.sin(th) >= 0) == front):
                d.line([prev, q], fill=int(255 * al * math.sin(math.pi * t)), width=max(1, int(w * SS)))
            prev = q
    a = arr(im.resize((px, h), Image.LANCZOS))
    return np.clip(a * 1.3 + blur(a, 2) * 0.8, 0, 1)

def salt_ring(px=160):
    """Salt Circle: a ring of plain white salt on the floor, already flat (2:3); no glyphs."""
    h = px * 2 // 3; out = np.zeros((h, px), np.float32); rng = random.Random(5)
    for _ in range(420):
        a = rng.uniform(0, TAU); r = rng.gauss(0.88, 0.035)
        x, y = px / 2 + math.cos(a) * px / 2 * r, h / 2 + math.sin(a) * h / 2 * r
        rr = rng.uniform(0.5, 1.1)
        ys, xs = np.mgrid[0:h, 0:px].astype(np.float32)
        out = np.maximum(out, np.clip(1 - np.sqrt((xs - x) ** 2 + (ys - y) ** 2) / (rr + 0.6), 0, 1) * rng.uniform(0.6, 1.0))
    return out

def hand(px=44):
    """A bony hand reaching up out of the floor, fingers curled to grab (the Captain's Grasping Deep; from
    keeper.py's hand), bone-coloured, its wrist at the bottom."""
    S = 4; im = Image.new("RGBA", (px * S, px * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    c = px * S / 2; base_y = px * S * 0.98; s = px / 44
    def P(x, y): return (c + x * s * S, base_y - y * s * S)
    bone = (220, 210, 186, 255); lw = max(2, int(2.2 * s * S))
    d.line([P(-3, 0), P(-2, 14)], fill=bone, width=lw); d.line([P(3, 0), P(3, 14)], fill=bone, width=lw)
    d.polygon([P(-5, 14), P(6, 14), P(8, 21), P(-6, 21)], fill=bone)
    for i, fx_ in enumerate((-5, -1.5, 2, 5.5)):
        k = 1 + 0.15 * (i % 2)
        d.line([P(fx_, 21), P(fx_ + 1.5, 28 * k), P(fx_ + 6, 31 * k)], fill=bone, width=max(2, int(1.7 * s * S)), joint="curve")
    d.line([P(-6, 17), P(-11, 22), P(-10, 27)], fill=bone, width=max(2, int(1.8 * s * S)), joint="curve")
    return arr(im.resize((px, px), Image.LANCZOS))

if __name__ == "__main__":
    save("fx_glow", glow())
    save("fx_spark", spark())
    for i in (1, 2, 3, 4, 5):
        save(f"fx_smoke_{i}", smoke(i))
    for k, g in GLYPH_SETS.items():
        save(f"fx_runes_{k}", rune_strip(g))
    save("fx_ring", ring())
    save("fx_ring_outer", outer_ring())
    save("fx_sweep", sweep())
    save("fx_fireball", arr(F.BALL.resize((128, 128), Image.LANCZOS)))
    save("fx_burst", strip(frames("firespell1", 8, 128, 6)))
    save("fx_torch", strip(frames("torch", 8, 96, 8)))
    save("fx_pillar", pillar())
    save("fx_fire_band", fire_band())
    save("fx_burnt", burnt())
    save("fx_charm", charm())
    save("fx_shards", shards())
    save("fx_drop", drop())
    save("fx_pool", pool())
    save("fx_cracks", cracks())
    save("fx_sigils", sigils())
    save("fx_ash_back", ash(front=False))
    save("fx_ash_front", ash(front=True))
    save("fx_salt_ring", salt_ring())
    save("fx_hand", hand())
