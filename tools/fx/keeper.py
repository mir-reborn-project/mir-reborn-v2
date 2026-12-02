# Mock-up: the Saltbinder's familiar, the Crypt Keeper (working name; owner, 2026-11-30).
# It raises skeletons up to five, tanks with a taunt, and with five up hands grab from the
# floor; Bone Link threads tendrils between the hero, the Keeper and the skeletons.
# usage: python3 -I keeper.py <repo> <downloads dir> <out dir>
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import fxlib as F
import ladders2 as L2
import others as O
from fxlib import arr, glow_blob, add, add_center, over, over_center, flat, frame, PW
from ladders2 import glint, sparks, finish

TAU = 2 * math.pi
LINK_ALPHA = 0.75  # owner, 2026-11-30: the tendrils at half opacity, then back up to 75%
MIST = (0.6, 0.66, 0.56)        # owner: ghostly, no fluorescence: a pale grey-green mist
MIST_POWER = (0.52, 0.55, 0.7)  # the power move's: a pale dusky blue-grey
HAND_ALPHA = 0.75  # and the floor hands
TEAL = (0.42, 0.95, 0.88)
BONE = (0.86, 0.82, 0.72)
DUST = (0.42, 0.38, 0.32)
ROT = (0.42, 0.78, 0.28)

def scaled(fr_ox_oy, s):
    fr, ox, oy = fr_ox_oy
    im = Image.fromarray((np.clip(fr, 0, 1) * 255).astype(np.uint8))
    im = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
    return arr(im), int(ox * s), int(oy * s)

def keeper_layers(face="Idle_090"):
    """Placeholder Keeper: a skeleton 1.2x, a tattered shroud and hood, a scythe (no art yet)."""
    fr, ox, oy = scaled(frame("skeleton", face, 0), 1.2)
    h, w = fr.shape[:2]
    pad = 40
    S = 4; W, Hh = (w + 2 * pad) * S, (h + pad) * S
    im = Image.new("RGBA", (W, Hh), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    cx = (w / 2 + pad) * S; top = pad * S
    def P(x, y): return (cx + x * S, top + y * S)
    # the scythe: a worn wooden haft held at his side, a bone-pale blade curling forward over his head
    d.line([P(15, -26), P(9, h - 6)], fill=(118, 90, 60, 255), width=int(2.6 * S))
    d.line([P(16, -26), P(10, h - 6)], fill=(150, 118, 82, 255), width=S)
    blade = [P(14, -26), P(30, -33), P(48, -28), P(60, -14), P(46, -20), P(30, -22), P(16, -19)]
    d.polygon(blade, fill=(178, 172, 152, 255))
    d.line(blade[:5], fill=(232, 226, 204, 255), width=S)
    # the shroud: ragged, worn thin, hanging from the shoulders past the knees, the bones showing through
    hem = [P(-15 + i * 3.3, h * 0.74 + (7 if i % 2 else -3) + (i % 3) * 4) for i in range(10)]
    cloth = [P(-9, h * 0.17), P(9, h * 0.17), P(15, h * 0.42), P(16, h * 0.74)] + hem[::-1] + [P(-15, h * 0.42)]
    d.polygon(cloth, fill=(46, 40, 34, 150))
    for i in range(4):   # torn strips
        x0 = -12 + i * 7
        d.line([P(x0, h * 0.5), P(x0 + 1, h * 0.86 + (i % 2) * 5)], fill=(40, 35, 30, 170), width=int(2.4 * S))
    # an open hood round the skull, the face left bare
    d.arc([P(-12, -4), P(12, 24)], 160, 380, fill=(38, 34, 30, 220), width=int(3.2 * S))
    d.line([P(-11, 12), P(-12, h * 0.2)], fill=(38, 34, 30, 200), width=int(3 * S))
    d.line([P(11, 12), P(12, h * 0.2)], fill=(38, 34, 30, 200), width=int(3 * S))
    over_layer = arr(im.resize((W // S, Hh // S), Image.LANCZOS))
    base = np.zeros_like(over_layer); base[pad:pad + h, pad:pad + w] = fr
    out = base.copy()
    a = over_layer[..., 3:4]
    out[..., :3] = base[..., :3] * (1 - a) + over_layer[..., :3] * a
    out[..., 3:4] = np.maximum(base[..., 3:4], a)
    return [(out, ox - pad, oy - pad)]

def rising(img, L, x, y, cut, face="Idle_090"):
    """A skeleton clawing up from the floor: drawn down to the floor line."""
    fr, ox, oy = frame("skeleton", face, 0)
    fr = fr.copy(); h = fr.shape[0]; line = int(h * cut)
    fr[line:, :, 3] = 0
    fr[max(0, line - 5):line, :, 3] *= np.linspace(1, 0, min(5, line))[:, None]
    over(img, fr, int(x + ox), int(y + oy + h * (1 - cut) * 0.9), 1.0, L * 1.7)

def grave_hole(img, x, y, w, alpha=1.0):
    hole = glow_blob(w / 2, (0.02, 0.02, 0.02), 1.0); hole[..., 3] = np.clip(hole[..., 3] * 2, 0, 0.9) * alpha
    over_center(img, flat(hole, w), x, y)

def hand(img, L, fx, x, y, s, side, rng):
    """A bony hand reaching up out of the floor, fingers curled to grab."""
    S = 4; W = int(44 * s); im = Image.new("RGBA", (W * S, W * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    c = W * S / 2; base_y = W * S * 0.95
    def P(px_, py_): return (c + px_ * s * S * side, base_y - py_ * s * S)
    bone = (220, 210, 186, 255); lw = max(2, int(2.2 * s * S))
    d.line([P(-3, 0), P(-2, 14)], fill=bone, width=lw); d.line([P(3, 0), P(3, 14)], fill=bone, width=lw)
    d.polygon([P(-5, 14), P(6, 14), P(8, 21), P(-6, 21)], fill=bone)
    for i, fx_ in enumerate((-5, -1.5, 2, 5.5)):   # four fingers, two joints each, curling over
        k = 1 + 0.15 * (i % 2)
        d.line([P(fx_, 21), P(fx_ + 1.5, 28 * k), P(fx_ + 6, 31 * k)], fill=bone, width=max(2, int(1.7 * s * S)), joint="curve")
    d.line([P(-6, 17), P(-11, 22), P(-10, 27)], fill=bone, width=max(2, int(1.8 * s * S)), joint="curve")
    h_ = arr(im.resize((W, W), Image.LANCZOS))
    over(img, h_, int(x - W / 2), int(y - W * 0.95), HAND_ALPHA, L * 1.5)

def chill_mist(img, x, y, rng):   # the slow: a cold, pale mist round the legs, no light
    for k in range(5):
        m = O.smoke(f"smoke_0{k + 1}", (0.62, 0.68, 0.7), rng.uniform(22, 34), 0.42 * HAND_ALPHA * 2)
        over_center(img, m, x + rng.uniform(-14, 14), y - rng.uniform(2, 20))

def chill(fx, x, y, rng):   # (the glowing frost it replaced)
    add_center(fx, flat(glow_blob(24, TEAL, 1.4), 56), x, y, 0.45 * HAND_ALPHA)
    sparks(fx, x, y - 14, 10, 14, rng, TEAL, 0.6 * HAND_ALPHA, rise=0.8)

def pips(img, x, y, n, of=5):   # the debuff's stacks, a row of small diamonds over the head
    for i in range(of):
        px_ = x + (i - (of - 1) / 2) * 7
        on = i < n
        S = 4; im = Image.new("RGBA", (8 * S, 8 * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        col = (120, 240, 220, 255) if on else (40, 60, 58, 200)
        d.polygon([(4 * S, 0), (8 * S - 1, 4 * S), (4 * S, 8 * S - 1), (0, 4 * S)], fill=col)
        over_center(img, arr(im.resize((8, 8), Image.LANCZOS)), px_, y)

def tendril(img, L, fx, p0, p1, rng, gain=1.0):
    """Bone Link: a sagging cord of vertebrae between two allies, glowing teal."""
    n = int(math.hypot(p1[0] - p0[0], p1[1] - p0[1]) / 2.2)
    pts = []
    for i in range(n + 1):
        t = i / n
        x = p0[0] + (p1[0] - p0[0]) * t
        y = p0[1] + (p1[1] - p0[1]) * t + 16 * math.sin(math.pi * t) + 2.5 * math.sin(t * 19 + p0[0])
        pts.append((x, y))
    for (x, y) in pts[::2]:
        add_center(fx, glow_blob(5.5, TEAL, 1.6), x, y, 0.16 * gain)
    for i, (x, y) in enumerate(pts[::4]):
        b = glow_blob(2.1, BONE, 0.9); b[..., 3] = np.clip(b[..., 3] * 2.2, 0, 1)
        over_center(img, b, x, y, 0.9, L * 1.5)
    return pts

LINK = (0.4, 0.64, 0.2)           # Bone Link: a murky, rotten green round a black cord (owner: less neon)
LINK_POWER = (0.3, 0.35, 0.78)   # the power move: a dusky take on the Saltbinder's deep blue
NOISE = arr(Image.open(F.REPO + "/tiles/noise.png").convert("RGBA"))
def nz(u, v, ch=0):
    return NOISE[np.asarray(v).astype(int) % 256, np.asarray(u).astype(int) % 256, ch]

def lash_path(p0, p1, phase):
    """One connection's line: sagging, writhing, still at its ends."""
    n = 70; dx, dy = p1[0] - p0[0], p1[1] - p0[1]; ln = math.hypot(dx, dy) or 1
    nx, ny = -dy / ln, dx / ln; pts = []
    for i in range(n + 1):
        t = i / n; env = math.sin(math.pi * t)
        off = (7 * math.sin(TAU * 1.6 * t + phase) + 3 * math.sin(TAU * 3.1 * t + 2 * phase)) * env
        pts.append((p0[0] + dx * t + nx * off, p0[1] + dy * t + 14 * env + ny * off))
    return pts

def chain(points, phase):
    """A tendril's last two connections, oldest first: [(points, fade at start, fade at end)].
    It fades to nothing at its oldest end and is strongest at its head."""
    segs = []; m = len(points) - 1
    for k in range(m):
        segs.append((lash_path(points[k], points[k + 1], phase + 1.1 * k), k / m, (k + 1) / m))
    return segs

def draw_tendrils(chains, col):
    """Returns (glow RGB to add as light, black cord alpha, dark haze alpha, all the points)."""
    SS = 2; g, c, h = (Image.new("L", (PW * SS, F.PH * SS), 0) for _ in range(3))
    dg, dc, dh = ImageDraw.Draw(g), ImageDraw.Draw(c), ImageDraw.Draw(h)
    allpts = []
    for segs in chains:
        for (pts, f0, f1) in segs:
            n = len(pts) - 1
            for i in range(n):
                t = i / n; f = f0 + (f1 - f0) * t; s = 0.12 + 0.88 * f ** 1.3
                env = math.sin(math.pi * min(0.999, max(0.001, t))) ** 0.5 * 0.6 + 0.4
                a, b = (pts[i][0] * SS, pts[i][1] * SS), (pts[i + 1][0] * SS, pts[i + 1][1] * SS)
                dg.line([a, b], fill=int(255 * s), width=max(1, int((2.2 + 3.5 * env) * SS)))
                dc.line([a, b], fill=int(255 * min(1, s * 1.4)), width=max(1, int((1.1 + 1.6 * env) * SS)))
                dh.line([a, b], fill=int(150 * s), width=max(1, int((7 + 6 * env) * SS)))
                if s > 0.15: allpts.append((pts[i][0], pts[i][1], s))
    g, c, h = (im.resize((PW, F.PH), Image.LANCZOS) for im in (g, c, h))
    ys, xs = np.mgrid[0:F.PH, 0:PW].astype(np.float32)
    grit = 0.3 + 0.7 * nz(xs * 3.1, ys * 3.1, 1)                      # black noise breaking up the light
    glow = (arr(g) * 1.1 + arr(g.filter(ImageFilter.GaussianBlur(3))) * 1.0 + arr(g.filter(ImageFilter.GaussianBlur(8))) * 0.55) * grit
    cord = arr(c) * (0.65 + 0.35 * nz(xs * 2.3 + 90, ys * 2.3, 2))
    haze = arr(h.filter(ImageFilter.GaussianBlur(4))) * np.clip(nz(xs * 1.4, ys * 1.4 + 40, 3) * 1.4 - 0.25, 0, 1)
    return glow[..., None] * np.array(col), cord, haze, allpts

SILK = (0.78, 0.86, 0.96)         # owner's reference: pale silver-blue strands of smoke
SILK_POWER = (0.6, 0.5, 0.98)     # the power move: a deeper violet-indigo

def silk(chains, rng):
    """Each tendril as a bundle of fine, silky strands of smoke twisting round its line, layered from
    faint to dense, fanning out loosely at the head; fading at its oldest end. Returns an opacity map."""
    SS = 2; acc = np.zeros((F.PH, PW), np.float32)
    for segs in chains:
        line = []   # the tendril's whole line, with how far along it each point is (0 oldest, 1 head)
        for (pts, f0, f1) in segs:
            n = len(pts) - 1
            line += [(pts[i][0], pts[i][1], f0 + (f1 - f0) * i / n) for i in range(n + (segs[-1][0] is pts))]
        m = len(line)
        fq0 = rng.uniform(0.45, 0.7)   # one slow rhythm per tendril, so its strands braid instead of scribble
        for layer, (count, w_lo, w_hi, a_lo, a_hi, blur) in enumerate([(22, 0.5, 1.0, 0.2, 0.45, 0),
                                                                      (7, 1.2, 2.2, 0.15, 0.3, 1.2),
                                                                      (4, 4.0, 7.0, 0.08, 0.14, 4)]):
            im = Image.new("L", (PW * SS, F.PH * SS), 0); d = ImageDraw.Draw(im)
            for _ in range(count):
                A = rng.uniform(3, 9); fq = fq0 * rng.uniform(0.92, 1.08); ph = rng.uniform(0, TAU)
                fan = rng.gauss(0, 16); w = rng.uniform(w_lo, w_hi); a = rng.uniform(a_lo, a_hi)
                prev = None
                for i in range(m):
                    x, y, f = line[i]
                    j0, j1 = max(0, i - 1), min(m - 1, i + 1)
                    tx, ty = line[j1][0] - line[j0][0], line[j1][1] - line[j0][1]; ln = math.hypot(tx, ty) or 1
                    nx, ny = -ty / ln, tx / ln
                    off = A * math.sin(TAU * fq * f * 2 + ph) * (0.5 + 0.5 * math.sin(math.pi * f)) + fan * f ** 4
                    q = ((x + nx * off) * SS, (y + ny * off) * SS)
                    if prev is not None:
                        s = (0.05 + 0.95 * f ** 1.4) * a
                        d.line([prev, q], fill=int(255 * min(1, s)), width=max(1, int(w * SS)))
                    prev = q
            im = im.resize((PW, F.PH), Image.LANCZOS)
            if blur: im = im.filter(ImageFilter.GaussianBlur(blur))
            acc += arr(im) * (1.0 if layer == 0 else 1.3)
    return np.clip(acc, 0, 0.95)

def near(allpts, x, y, tile=1.0):
    """Within one tile of a tendril (on the floor: 96 x 64 px a tile)."""
    return any(((px_ - x) / (68 * tile)) ** 2 + ((py_ + 46 - y) / (45 * tile)) ** 2 < 1 and s > 0.3 for (px_, py_, s) in allpts)

def crosses(pts, x, y, r=14):
    return any(abs(px_ - x) < r and abs(py_ - y) < 30 for (px_, py_) in pts)

def panel(kind, rng):
    saved = (F.PH, F.FEET_Y, F.HERO_X)
    F.PH, F.FEET_Y, F.HERO_X = 330, 215, 110
    H, Y = F.HERO_X, F.FEET_Y
    KX, KY = H + 80, Y - 26
    skel_pos = [(H + 175, Y - 52), (H + 205, Y - 4), (H + 168, Y + 44), (H + 245, Y + 30), (H + 250, Y - 48)]
    nsk = {"call": 2, "taunt": 5, "hands": 5, "link": 5, "link_power": 5, "stack": 5}[kind]
    mobs = [(H + 330, Y - 40, "Idle_270"), (H + 360, Y + 18, "Idle_270"), (H + 300, Y + 60, "Idle_270"), (H + 440, Y - 20, "Idle_270")]
    if kind == "call": mobs = mobs[:2]
    if kind in ("link", "link_power", "stack"):   # mobs pushing in among the skeletons, crossing the links
        mobs = [(H + 228, Y + 4, "Idle_270"), (H + 300, Y - 30, "Idle_270"), (H + 330, Y + 40, "Idle_270"), (H + 440, Y - 20, "Idle_270")]
    lights = [(KX, KY, 90, 0.6, TEAL)]
    img, L = O.base(lights)   # the hands and the tendrils cast no light
    fx = np.zeros_like(img); back = np.zeros_like(img)
    # grave holes where skeletons rose; dust
    for i, (x, y) in enumerate(skel_pos[:nsk]):
        grave_hole(img, x, y + 2, 40)
    rising_at = skel_pos[1] if kind == "call" else None
    if kind == "call":
        for k in range(5):
            over_center(img, O.smoke(f"smoke_0{k + 1}", DUST, rng.uniform(30, 46), 0.4), rising_at[0] + rng.uniform(-16, 16), rising_at[1] - rng.uniform(0, 22), 1.0, L * 1.4)
        add_center(back, flat(glow_blob(30, TEAL, 1.5), 80), rising_at[0], rising_at[1] + 2, 0.7)
    if False:   # (the taunt's ring and dust: gone, owner: the taunt is invisible)
        D = 600; ys, xs = np.mgrid[0:D, 0:D].astype(np.float32); c = D / 2
        r = np.sqrt((xs - c) ** 2 + (ys - c) ** 2) / (D / 2)
        n = F.arr(Image.open(F.REPO + "/tiles/noise.png").convert("L").resize((D, D)))
        ring = np.exp(-((r - 0.82) / 0.09) ** 2) * (0.6 + 0.4 * n) + np.exp(-(r / 0.5) ** 2) * 0.2
        layer = np.concatenate([np.ones((D, D, 3)) * np.array((0.7, 0.92, 0.88)), ring[..., None]], -1)
        add_center(back, flat(layer, 330), KX, KY + 26, 0.6)
        for k in range(10):
            a = k * TAU / 10 + rng.uniform(-.2, .2)
            over_center(img, O.smoke(f"smoke_0{k % 5 + 1}", (0.55, 0.53, 0.48), rng.uniform(26, 40), 0.3),
                        KX + math.cos(a) * 135, KY + 26 + math.sin(a) * 90 - 10, 1.0, L * 1.3)
    for (x, y, _) in mobs: O.shadow(img, x, y)
    for (x, y) in skel_pos[:nsk]: O.shadow(img, x, y)
    O.shadow(img, H, Y); O.shadow(img, KX, KY)
    img += back
    # the grasping hands (five up): round each mob within three tiles of a skeleton
    if kind in ("hands", "stack"):
        for (x, y, _) in mobs[:3]:
            for j, (dx, dy, sd) in enumerate([(-14, 6, 1), (12, 4, -1), (-2, 12, 1)]):
                grave_hole(img, x + dx, y + dy, 18, HAND_ALPHA)
                hand(img, L, fx, x + dx, y + dy + 2, 0.9, sd, rng)
            chill_mist(img, x, y, rng)
    # actors, back to front
    acts = [([frame("hero_saltbinder_f_padded", "Cast_090" if kind != "call" else "Idle_090", 4 if kind != "call" else 0)], H, Y),
            (keeper_layers(), KX, KY)]
    for i, (x, y) in enumerate(skel_pos[:nsk]):
        if (x, y) == rising_at: continue
        acts.append(([frame("skeleton", "Attack_090" if kind in ("taunt", "hands") and i % 2 else "Idle_090", 6 if i % 2 else 0)], x, y))
    for (x, y, d) in mobs: acts.append(([frame("drowned", "Idle_270" if kind != "taunt" else "Run_270", 0 if kind != "taunt" else 6)], x, y))
    for (lay, ax, ay) in sorted(acts, key=lambda a: a[2]): O.actor(img, L, lay, ax, ay)
    if rising_at: rising(img, L, rising_at[0], rising_at[1], 0.55)
    # Bone Link: a tendril leaves the hero and lashes skeleton to skeleton; only its last two connections
    # show, fading behind it; anything within a tile of it is hurt each tick. Two at a time, four in the power move.
    cords = None
    if kind in ("link", "link_power", "stack"):
        sk = [(x, y - 46) for (x, y) in skel_pos[:nsk]]
        hero_c = (H + 6, Y - 50)
        if kind == "link_power":
            routes = [[hero_c, sk[0], sk[3]], [sk[1], sk[4], sk[2]], [hero_c, sk[2], sk[1]], [sk[3], sk[0], sk[4]]]
            col = LINK_POWER
        else:
            routes = [[hero_c, sk[0], sk[3]], [sk[1], sk[4], sk[2]]]
            col = LINK
        chains = [chain(r, 1.3 * i) for i, r in enumerate(routes)]
        glow, cords, haze, allpts = draw_tendrils(chains, col)   # (its points, for what the tendrils reach)
        silk_a = silk(chains, rng)
        heads = [segs[-1][0][-1] for segs in chains]
        healed = list({(round(px_), round(py_)) for r in routes for (px_, py_) in r})   # every ally it runs through
        for (x, y, _) in mobs:
            if near(allpts, x, y):   # struck: a puff of pale dust, no flash
                over_center(img, O.smoke("smoke_02", (0.72, 0.74, 0.7), 30, 0.35), x - 4, y - 50)
    # the taunt's marks: every mob drawn to the Keeper
    # the taunt shows nothing: the Keeper beckons with both hands (an animation), the mobs turn on it
    if kind == "call":   # the Keeper's scythe glows as it calls; bone chips round the one rising
        add_center(fx, glow_blob(16, TEAL, 1.6), KX + 42, KY - 150, 0.6)
        sparks(fx, rising_at[0], rising_at[1] - 20, 18, 22, rng, BONE, 0.6, rise=1.0)
    # small damage ticks from the hands; the stacking debuffs
    if kind in ("hands", "stack"):
        for (x, y, _) in mobs[:3]:
            over_center(img, O.smoke("smoke_03", (0.7, 0.72, 0.7), 16, 0.35), x - 6, y - 26)   # a bite: a puff of grave dust
    if kind == "stack":   # Salt Charm's Marsh Rot on top: the debuffs stack on one mob
        x, y, _ = mobs[0]
        sparks(fx, x, y - 40, 24, 22, rng, ROT, 0.8, rise=1.4)
        add_center(fx, flat(glow_blob(30, ROT, 1.5), 70), x, y, 0.4)
    out = finish(img, fx)
    if cords is not None:   # the silk: translucent strands laid over the scene, no light of their own
        mc = np.array(SILK_POWER if kind == "link_power" else SILK)
        a = (silk_a * LINK_ALPHA)[..., None]
        out[:] = out * (1 - a) + mc * a
        for (hx, hy) in heads:   # where the strands gather at the head: a soft pale bloom
            hb = glow_blob(10, tuple(mc), 1.5); hb[..., 3] = np.clip(hb[..., 3] * 0.5 * LINK_ALPHA, 0, 0.6)
            over_center(out, hb, hx, hy)
        for (ax, ay) in healed:   # it heals the party: pale motes of mist rising from each ally it touches
            for k in range(10):
                up = rng.uniform(0, 46); r = rng.uniform(1.0, 2.2)
                mt = glow_blob(r, tuple(0.5 + 0.5 * mc), 1.0); mt[..., 3] *= (0.75 - up / 80) * LINK_ALPHA
                over_center(out, mt, ax + rng.gauss(0, 7), ay - 6 - up)
    if kind == "stack":
        pips(out, mobs[0][0] - 2, mobs[0][1] - 118, 5)
        pips(out, mobs[1][0] - 2, mobs[1][1] - 118, 3)
        pips(out, mobs[2][0] - 2, mobs[2][1] - 118, 2)
    F.PH, F.FEET_Y, F.HERO_X = saved
    return out

if __name__ == "__main__":
    OUTDIR = sys.argv[3]
    panels = [
        ("call", "1  The Keeper calls", "Every few seconds a skeleton claws up from the floor, up to five."),
        ("taunt", "2  The Keeper tanks", "No effect: it beckons with both hands, and every mob near turns on it."),
        ("hands", "3  Five up: the grasping hands", "Pale hands grab from the floor round mobs near a skeleton: slowed, bitten."),
        ("link", "4  Bone Link", "Hero to skeleton to skeleton: it hurts what it passes and heals the party."),
        ("link_power", "    Bone Link, power move", "Four at once, in a deeper violet-indigo."),
        ("stack", "5  The stacking build", "Hands, tendrils and Marsh Rot on one mob: its stacks fill (5 of 5)."),
    ]
    blocks = []
    head = Image.new("RGB", (PW, 74), L2.BG); d = ImageDraw.Draw(head)
    d.text((14, 10), "The Crypt Keeper (working name)", font=ImageFont.truetype(F.REPO + "/fonts/MarcellusSC.ttf", 30), fill=L2.INK)
    d.text((14, 48), "EFFECTS.md section 5d. The Saltbinder's familiar. Placeholder Keeper: no art yet.", font=L2.fS, fill=(176, 158, 128))
    blocks.append(head)
    for i, (k, t1, t2) in enumerate(panels):
        p = Image.fromarray((np.clip(panel(k, random.Random(50 + i)), 0, 1) * 255).astype(np.uint8))
        cap = Image.new("RGB", (PW, 58), L2.BG); d = ImageDraw.Draw(cap)
        d.text((14, 6), t1, font=L2.fH, fill=L2.INK); d.text((14, 34), t2, font=L2.fT, fill=L2.TEXT)
        blocks += [cap, p]
    foot = Image.new("RGB", (PW, 44), L2.BG); d = ImageDraw.Draw(foot)
    d.text((14, 6), "Saltbinder, skeletons and Drowned: our sprites. The Keeper: a skeleton with a drawn", font=L2.fS, fill=L2.DIM)
    d.text((14, 23), "shroud and scythe, a stand-in. Dust: Kenney (CC0). Hands, tendrils, pulse: drawn in code.", font=L2.fS, fill=L2.DIM)
    blocks.append(foot)
    out = Image.new("RGB", (PW, sum(b.height for b in blocks)), L2.BG); y = 0
    for b in blocks: out.paste(b, (0, y)); y += b.height
    out.save(os.path.join(OUTDIR, "effects_crypt_keeper.png")); print(out.size)
