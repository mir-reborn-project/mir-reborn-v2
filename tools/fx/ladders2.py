# Mock-ups: Cleave (Sellsword, Fury) and Salt Charm (Saltbinder, Tithe) at each step
# of EFFECTS.md's ladder, at true game scale, like effects_ladder.png (Firebolt).
# usage: python3 -I ladders2.py <repo> <downloads dir> <out dir>
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import fxlib as F
import emp
from fxlib import (arr, place, glow_blob, add, add_center, over, over_center, flat, frame,
                   kenney, light_map, rune_ring, outer_ring, PW, PH, TILE)

OUTDIR = sys.argv[3]
FY = F.FEET_Y
TAU = 2 * math.pi

# ---------------------------------------------------------------- our runes
# Fury (Sellsword): angular cuts. Tithe (Saltbinder): crystals and knots.
# Unit box, y down, "up" points out of the ring. None is a letter.
FURY = [
    [[(.28, .1), (.52, .92), (.62, .5), (.78, .62)]],
    [[(.25, .9), (.68, .08)], [(.5, .55), (.8, .72)], [(.3, .3), (.31, .31)]],
    [[(.35, .05), (.62, .38), (.4, .55), (.66, .95)], [(.62, .38), (.8, .3)]],
    [[(.25, .5), (.45, .15)], [(.55, .1), (.75, .45)], [(.5, 1), (.5, .45)], [(.5, .3), (.51, .31)]],
    [[(.3, .15), (.7, .15), (.7, .55), (.5, .85), (.3, .55), (.3, .15)], [(.5, .3), (.5, .6)]],
]
TITHE = [
    [[(.5, .05), (.66, .3), (.66, .7), (.5, .95), (.34, .7), (.34, .3), (.5, .05)], [(.5, .3), (.5, .7)]],
    [[(.5, .95), (.3, .65), (.5, .4), (.7, .15), (.5, .05), (.3, .15), (.5, .4), (.7, .65), (.5, .95)]],
    [[(.5, .9), (.5, .22)], [(.5, .9), (.28, .42)], [(.5, .9), (.72, .42)], [(.5, .12), (.51, .13)], [(.24, .33), (.25, .34)], [(.76, .33), (.77, .34)]],
    [[(.2, .6), (.35, .45), (.5, .6), (.65, .45), (.8, .6)], [(.5, .6), (.5, .95)], [(.5, .25), (.51, .26)]],
    [[(.5, .18), (.64, .24), (.7, .38), (.64, .52), (.5, .58), (.36, .52), (.3, .38), (.36, .24), (.5, .18)], [(.5, .58), (.5, .95), (.62, .85)]],
]
RUNES = {  # glyphs, lit colour, core colour, outer ring colour, light colour
    "fury": (FURY, (0.95, 0.24, 0.08), (1.0, 0.8, 0.5), (1.0, 0.42, 0.16), (1.0, 0.35, 0.15)),
    "tithe": (TITHE, (0.32, 0.86, 0.80), (0.88, 1.0, 0.97), (0.45, 0.92, 0.88), (0.45, 0.9, 0.85)),
}

def ring_layers(img, L, step, cx, cy, rune, echoes):
    glyphs, hot_c, core_c, out_c, _ = RUNES[rune]
    adds = []
    if step < 2: return adds
    lit = {2: 0, 3: 0, 4: 3, 5: 5}[step]
    px = 196 if step < 5 else 210
    carved, hot, core = rune_ring(px * 2, lit, glyphs=glyphs, hot_c=hot_c, core_c=core_c)
    over_center(img, flat(carved, px), cx, cy, 0.55 if step < 4 else 0.8, L * 1.6)
    if lit:
        adds += [(flat(hot, px), cx, cy, 1.0 if step == 5 else 0.85), (flat(core, px), cx, cy, 0.8)]
    if step == 5:
        adds.append((flat(np.rot90(outer_ring(440, out_c)).copy(), 220), cx, cy, 0.75))
        for (ex, ey, size, shock) in echoes:   # the ring echoed where the blow lands (and its shockwave)
            _, h2, _ = rune_ring(int(size * 2), 5, glyphs=glyphs, hot_c=hot_c, core_c=core_c)
            adds.append((flat(h2, size), ex, ey, 0.55 if shock else 0.7))
            if shock:
                adds.append((flat(outer_ring(int(size * 3.3), out_c), size * 1.66), ex, ey, 0.45))
    return adds

# ---------------------------------------------------------------- small pieces
def glint(r, col):
    s = int(r * 2) + 1
    ys, xs = np.mgrid[0:s, 0:s].astype(np.float32)
    dx, dy = (xs - r) / r, (ys - r) / r
    a = np.maximum(np.exp(-(dy / 0.07) ** 2) * np.clip(1 - abs(dx), 0, 1) ** 2,
                   np.exp(-(dx / 0.07) ** 2) * np.clip(1 - abs(dy), 0, 1) ** 2)
    a = np.maximum(a, np.clip(1 - np.sqrt(dx * dx + dy * dy) * 2.2, 0, 1) ** 2)
    return np.concatenate([np.ones((s, s, 3)) * np.array(col), a[..., None]], -1)

def sparks(dst, cx, cy, n, spread, rng, col, gain=1.0, rise=0.5):
    for _ in range(n):
        a = rng.uniform(0, TAU); r = spread * rng.random() ** 0.5
        x, y = cx + math.cos(a) * r, cy + math.sin(a) * r * 0.75 - rng.uniform(0, spread * rise)
        c = np.array(col) * rng.uniform(0.8, 1.1)
        add_center(dst, glow_blob(rng.uniform(1.0, 2.4), c, 1.4), x, y, gain)

def luma_decal(name, rgb, w):
    """Kenney's white-on-black sprites: their brightness is the alpha."""
    k = arr(kenney(name)); a = k[..., :3].mean(-1, keepdims=True)
    return flat(np.concatenate([np.ones_like(k[..., :3]) * np.array(rgb), a], -1), w)

def smoke(name, rgb, w, alpha):
    k = arr(kenney(name)); a = k[..., 3:4] * (k[..., :3].mean(-1, keepdims=True) if k[..., 3].min() > 0.99 else 1)
    s = np.concatenate([np.ones_like(k[..., :3]) * np.array(rgb), a * alpha], -1)
    im = Image.fromarray((np.clip(s, 0, 1) * 255).astype(np.uint8))
    return arr(im.resize((int(w), int(w)), Image.LANCZOS))

def sweep(cx, cy, rx, ry, head, extent, width, edge_c, core_c, gain):
    """A blade's smear along an ellipse round (cx, cy): back half, front half (RGB arrays)."""
    ys, xs = np.mgrid[0:PH, 0:PW].astype(np.float32)
    dx, dy = (xs - cx) / rx, (ys - cy) / ry
    rho = np.sqrt(dx * dx + dy * dy); th = np.arctan2(dy, dx)
    rel = (head - th) % TAU                       # 0 at the blade, growing toward the tail
    ramp = np.where(rel < extent, 1 - rel / extent, 0) ** 1.7
    w = np.where(rho > 1, width * 0.45, width)    # a crisp outer edge, a soft inner smear
    prof = np.exp(-((rho - 1) / w) ** 2)
    core = np.exp(-((rho - 1) / (width * 0.28)) ** 2) * ramp ** 2
    rgb = (prof * ramp)[..., None] * np.array(edge_c) + core[..., None] * np.array(core_c)
    rgb *= gain
    front = (dy > 0)[..., None]
    return rgb * ~front, rgb * front

def shards(dst, cx, cy, n, length, rng, edge_c, core_c, gain):
    """A burst of salt crystals: thin spikes from the point of impact."""
    S = 4; size = int(length * 2.6); im = Image.new("L", (size * S, size * S), 0); d = ImageDraw.Draw(im)
    c = size * S / 2
    for _ in range(n):
        a = rng.uniform(0, TAU); ln = length * S * rng.uniform(0.45, 1.0); w = S * rng.uniform(1.3, 2.8)
        r0 = ln * 0.18
        bx, by = c + math.cos(a) * r0, c + math.sin(a) * r0 * 0.8
        tip = (c + math.cos(a) * ln, c + math.sin(a) * ln * 0.8)
        nx, ny = -math.sin(a) * w, math.cos(a) * w
        d.polygon([(bx + nx, by + ny), tip, (bx - nx, by - ny)], fill=int(255 * rng.uniform(0.55, 1)))
    im = im.resize((size, size), Image.LANCZOS)
    g = im.filter(ImageFilter.GaussianBlur(2.2))
    a_s, a_g = arr(im)[..., None], arr(g)[..., None]
    layer = np.concatenate([a_g * np.array(edge_c) + a_s * np.array(core_c), np.ones_like(a_s)], -1)
    add_center(dst, layer, cx, cy, gain)

def charm(r, col):
    """The thrown charm: a small diamond of salt, hot at its heart."""
    s = int(r * 4); im = Image.new("L", (s * 4, s * 4), 0); d = ImageDraw.Draw(im); c = s * 2
    d.polygon([(c, c - r * 5), (c + r * 3, c), (c, c + r * 5), (c - r * 3, c)], fill=255)
    im = im.resize((s, s), Image.LANCZOS)
    a = np.maximum(arr(im), arr(im.filter(ImageFilter.GaussianBlur(r * 0.6))) * 0.8)[..., None]
    return np.concatenate([np.ones((s, s, 3)) * np.array(col), a], -1)

def base(lights, extra_decals=()):
    L = light_map(lights)
    img = F.ground() * L
    for (dx, dy, n) in [(-60, 40, "decal_crack_0"), (230, 60, "decal_bones_0"), (420, -30, "decal_crack_1"), (300, -70, "decal_ash_0")] + list(extra_decals):
        d = arr(Image.open(f"{F.REPO}/tiles/warrens/{n}.png").convert("RGBA"))
        over(img, d, F.HERO_X + dx - 48, FY + dy - 32, 0.9, L)
    return img, L

def shadow(img, x):
    sh = glow_blob(26, (0, 0, 0), 1.2); sh[..., 3] *= 0.55
    over_center(img, flat(sh, 56), x, FY + 2)

def finish(img, fx):
    out = img + fx
    k = 0.75
    return np.where(out > k, k + (1 - k) * (1 - np.exp(-(out - k) / (1 - k))), out)

def draw_actors(img, L, actors):
    for (layers, x, y) in sorted(actors, key=lambda a: a[2]):
        for (fr, ox, oy) in layers:
            over(img, fr, int(x + ox), int(y + oy), 1.0, L * 1.75)

# ---------------------------------------------------------------- Cleave
GOLD_EDGE, GOLD_CORE = (1.0, 0.72, 0.32), (1.0, 0.95, 0.82)
def cleave_panel(step, rng):
    KEY = "fury"
    H = F.HERO_X
    foes = [(H + TILE, FY, "Idle_270")] if step == 0 else \
           [(H + TILE, FY, "Idle_270"), (H - 48, FY - 32, "Idle_135"), (H - 48, FY + 32, "Idle_045")]
    chest = [(x - (6 if a == "Idle_270" else -6), y - 50) for (x, y, a) in foes]
    gain = {0: 0.6, 1: 0.8, 2: 1.0, 3: 1.05, 4: 1.15, 5: 1.45}[step]
    lights = [(H, FY - 10, 90 + 20 * min(step, 3), 0.45 + 0.18 * step, (1.0, 0.85, 0.6))]
    if step >= 4: lights.append((H, FY, 120, 0.3 + 0.3 * (step - 3), RUNES["fury"][4]))
    if step == 5: lights += [(x, y, 70, 0.6, RUNES["fury"][4]) for (x, y, _) in foes]
    extra = []
    if step == 5: lights = emp.lights(lights, "fury")
    img, L = base(lights, extra)
    if step >= 3:   # Reaper's cuts in the floor
        for (x, y, _) in foes:
            over_center(img, luma_decal("scratch_01", (0.03, 0.02, 0.02), 90), x - (H - x) * 0.15, y + 4, 0.75)
    rings = ring_layers(img, L, step, H, FY, "fury", [(x, y, 84, False) for (x, y, _) in foes])
    for (x, y, _) in foes: shadow(img, x)
    shadow(img, H)
    # dust kicked up at the foes' feet
    if step >= 1:
        for (x, y, _) in foes:
            over_center(img, smoke("smoke_04", (0.32, 0.27, 0.22), 60, 0.28), x, y - 10, 1.0, L * 1.4)
    fx_back = np.zeros_like(img); fx_front = np.zeros_like(img)
    # the arcs: one short arc in front for a basic hit; the full sweep for Cleave
    cy = FY - 38
    if step == 0:
        b, f = sweep(H + 10, cy, 70, 40, 0.55, 1.9, 0.10, GOLD_EDGE, GOLD_CORE, gain)
    else:
        b, f = sweep(H, cy, 100, 60, 0.6, 5.6, 0.11 + 0.01 * step, GOLD_EDGE, GOLD_CORE, gain)
    fx_back += b; fx_front += f
    if step >= 3:   # Reaper: a second, wider arc with a red edge
        b, f = sweep(H, cy + 4, 124, 76, 0.1, 5.0, 0.12, (0.9, 0.14, 0.05), (1.0, 0.7, 0.45), gain * 0.85)
        fx_back += b; fx_front += f
    for (a, x, y, g) in rings: add_center(fx_back, a, x, y, g)   # flat on the floor: behind everyone
    if step == 5: fx_back = emp.recolor(fx_back, KEY)
    img += fx_back
    hero = [frame("hero_sellsword_m_leather", "Attack_090", 9), frame("hero_w_m_sabre", "Attack_090", 9)]
    draw_actors(img, L, [(hero, H, FY)] + [([frame("drowned", a, 0)], x, y) for (x, y, a) in foes])
    fx = fx_front
    for (x, y) in chest:   # where the blade bites
        add_center(fx, glint(9 + 3 * step, GOLD_CORE), x, y, 0.5 + 0.12 * step)
        sparks(fx, x, y, {0: 5, 1: 8, 2: 16, 3: 18, 4: 20, 5: 30}[step], 16, rng, GOLD_EDGE, 0.9)
        if step >= 3: sparks(fx, x, y, 8, 18, rng, (0.95, 0.25, 0.08), 0.8)
    if step >= 4: sparks(fx, H, FY - 20, 8 * (step - 3), 55, rng, RUNES["fury"][1], 0.8)
    if step == 5: fx = emp.recolor(fx, KEY)
    return finish(img, fx)

# ---------------------------------------------------------------- Salt Charm
SALT_EDGE, SALT_CORE = (0.45, 0.85, 0.85), (0.95, 1.0, 1.0)
ROT = (0.42, 0.78, 0.28)
def charm_panel(step, rng):
    KEY = "tithe"
    H = F.HERO_X
    tx = H + (TILE if step == 0 else 3 * TILE)
    hand = (H + 28, FY - 56)
    hit = (tx - 4, FY - 48)
    gain = {0: 0.6, 1: 0.8, 2: 1.0, 3: 1.05, 4: 1.15, 5: 1.45}[step]
    lights = [(hit[0], FY - 8, 70 + 15 * step, 0.5 + 0.3 * step, (0.6, 0.9, 0.95))]
    if step >= 1: lights.append((hand[0], FY - 20, 60, 0.5, (0.6, 0.9, 0.95)))
    if step >= 3: lights.append((tx, FY, 90, 0.5, ROT))
    if step >= 4: lights.append((H, FY, 120, 0.3 + 0.3 * (step - 3), RUNES["tithe"][4]))
    if step == 5: lights = emp.lights(lights, "tithe")
    img, L = base(lights)
    if step >= 3:   # the rot stains the floor
        over_center(img, luma_decal("scorch_01", (0.10, 0.16, 0.04), 180), tx, FY + 2, 0.85)
    rings = ring_layers(img, L, step, H, FY, "tithe", [(tx, FY, 180, True)])
    shadow(img, H); shadow(img, tx)
    fx_back = np.zeros_like(img)
    for (a, x, y, g) in rings: add_center(fx_back, a, x, y, g)
    if step == 5: fx_back = emp.recolor(fx_back, KEY)
    img += fx_back
    if step == 0:
        hero = [frame("hero_saltbinder_f_padded", "Attack_090", 10)]
    else:
        hero = [frame("hero_saltbinder_f_padded", "Cast_090", 4)]
    draw_actors(img, L, [(hero, H, FY), ([frame("drowned", "Idle_270", 0)], tx, FY)])
    if step >= 3:   # rot drifting on the foe
        for k in range(6):
            over_center(img, smoke(f"smoke_0{k % 5 + 1}", (0.36, 0.5, 0.18), rng.uniform(50, 80), 0.5),
                        tx + rng.uniform(-26, 26), FY - rng.uniform(4, 70), 1.0, L * 1.4)
    fx = np.zeros_like(img)
    if step == 0:
        add_center(fx, glint(10, SALT_CORE), hit[0] - 6, hit[1], 0.8)
        sparks(fx, hit[0], hit[1], 6, 12, rng, SALT_EDGE, 0.7)
        return finish(img, fx)
    size = {1: 1.0, 2: 1.2, 3: 1.25, 4: 1.3, 5: 1.6}[step]
    add_center(fx, glow_blob(12 * size, SALT_EDGE, 1.6), *hand, 0.8 * gain)
    add_center(fx, glint(8 * size, SALT_CORE), *hand, 0.8)
    # the charm's arc: a trail of glints, highest in the middle
    x0, y0, x1, y1 = hand[0] + 6, hand[1], hit[0] - 14, hit[1]
    for i in range(0, 40):
        t = i / 40
        x = x0 + (x1 - x0) * t; y = y0 + (y1 - y0) * t - 4 * 34 * t * (1 - t)
        add_center(fx, glow_blob(2.2 + 2 * t * size, SALT_EDGE, 2.0), x, y, 0.28 * gain * t)
        if i % 5 == 3: add_center(fx, glint(3 + 4 * t * size, SALT_CORE), x, y, 0.6 * t * gain)
    add_center(fx, charm(3.2 * size, SALT_CORE), x1, y1 - 2, 1.0)
    # the burst of salt
    shards(fx, hit[0], hit[1], {1: 12, 2: 22, 3: 22, 4: 24, 5: 36}[step], 34 * size, rng, SALT_EDGE, SALT_CORE, 0.9 * gain)
    add_center(fx, glow_blob(16 * size, SALT_EDGE, 1.5), hit[0], hit[1], 0.6 * gain)
    if step >= 2: add_center(fx, glint(14 * size, SALT_CORE), hit[0], hit[1], 0.9)
    sparks(fx, hit[0], hit[1], {1: 8, 2: 18, 3: 18, 4: 20, 5: 34}[step], 26 * size, rng, SALT_CORE, 0.8)
    if step >= 3:
        add_center(fx, flat(glow_blob(60, ROT, 1.5), 130), tx, FY, 0.35)
        sparks(fx, tx, FY - 30, 30, 34, rng, ROT, 0.9, rise=1.4)
    if step >= 4: sparks(fx, H, FY - 20, 8 * (step - 3), 55, rng, RUNES["tithe"][1], 0.8)
    if step == 5: fx = emp.recolor(fx, KEY)
    return finish(img, fx)

# ---------------------------------------------------------------- the sheets
fH = ImageFont.truetype(F.REPO + "/fonts/MarcellusSC.ttf", 24)
fT = ImageFont.truetype(F.REPO + "/fonts/Spectral-Medium.ttf", 17)
fS = ImageFont.truetype(F.REPO + "/fonts/Spectral-Medium.ttf", 14)
INK, TEXT, DIM, BG = (226, 190, 112), (196, 178, 146), (150, 134, 108), (16, 13, 11)

def sheet(name, title, sub, hero_x, fn, titles, credits):
    F.HERO_X = hero_x
    blocks = []
    head = Image.new("RGB", (PW, 74), BG); d = ImageDraw.Draw(head)
    d.text((14, 10), title, font=ImageFont.truetype(F.REPO + "/fonts/MarcellusSC.ttf", 30), fill=INK)
    d.text((14, 48), sub, font=fS, fill=(176, 158, 128))
    blocks.append(head)
    for s in range(6):
        p = Image.fromarray((np.clip(fn(s, random.Random(11 + s)), 0, 1) * 255).astype(np.uint8))
        cap = Image.new("RGB", (PW, 58), BG); d = ImageDraw.Draw(cap)
        d.text((14, 6), titles[s][0], font=fH, fill=INK)
        d.text((14, 34), titles[s][1], font=fT, fill=TEXT)
        blocks += [cap, p]
    foot = Image.new("RGB", (PW, 44), BG); d = ImageDraw.Draw(foot)
    d.text((14, 6), credits[0], font=fS, fill=DIM); d.text((14, 23), credits[1], font=fS, fill=DIM)
    blocks.append(foot)
    out = Image.new("RGB", (PW, sum(b.height for b in blocks)), BG); y = 0
    for b in blocks: out.paste(b, (0, y)); y += b.height
    out.save(os.path.join(OUTDIR, name)); print(name, out.size)

if __name__ == "__main__":
    which = sys.argv[4:] or ["charm"]
    if "cleave_first_pass" in which:   # the first Cleave, superseded by cleave2.py; never the default
        sheet("effects_ladder_cleave_first_pass.png", "Cleave, step by step",
              "EFFECTS.md section 4. Mock-up at true scale in the Warrens; our own Fury runes.", 290, cleave_panel, [
                  ("0  Basic hit", "One short arc in front, a spark where the blade bites; no rune."),
                  ("1  Cleave", "The blade sweeps all round, one tile: every foe in reach sparks."),
                  ("2  Keen Edge 3/3", "A white edge on the arc, more sparks; the Fury ring is carved, unlit."),
                  ("3  Reaper (capstone)", "The form changes: a second, wider arc with a red edge; cuts in the floor."),
                  ("4  Fury 3 of 5", "Kill power: one rune lights for each stack."),
                  ("5  Empowered cast", "All five lit; the outer ring turns; a ring echoes under each foe."),
              ], ("Hero, sabre and Drowned: our sprites. Dust and floor cuts: Kenney (CC0).",
                  "Arcs, runes, rings, sparks and light: drawn in code."))
    if "charm" in which:
        sheet("effects_ladder_salt_charm.png", "Salt Charm, step by step",
              "EFFECTS.md section 4. Mock-up at true scale in the Warrens; our own Tithe runes.", 120, charm_panel, [
                  ("0  Basic hit", "A pale glint where the blow lands; no rune."),
                  ("1  Salt Charm", "A charm thrown on a glinting arc, a burst of salt crystals."),
                  ("2  Sharp Salt 3/3", "More and longer shards, a white core; the Tithe ring is carved, unlit."),
                  ("3  Marsh Rot (capstone)", "The form changes: green rot drifts on the foe and stains the floor."),
                  ("4  Tithe 3 of 5", "Kill power: one rune lights for each stack."),
                  ("5  Empowered cast", "All five lit; the outer ring turns; the ring echoes at the target."),
              ], ("Saltbinder and Drowned: our sprites. Smoke and stain: Kenney (CC0).",
                  "Charm, crystals, runes, rings, sparks and light: drawn in code."))
