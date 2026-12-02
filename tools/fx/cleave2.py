# Cleave reworked (owner, 2026-11-30): a half-moon sweep in front with a half ring of Fury runes
# splashing on the floor; the later move a full turn (all within two tiles, the runes closing
# into a ring), then a second strike on the three in front that runs on as a cone.
# usage: python3 -I cleave2.py <repo> <downloads dir> <out dir>
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import fxlib as F
import emp
import ladders2 as L2
import others as O
from fxlib import arr, glow_blob, add, add_center, over_center, flat, frame, PW
from ladders2 import glint, sparks, finish, FURY, GOLD_EDGE, GOLD_CORE

TAU = 2 * math.pi
NOISE = arr(Image.open(F.REPO + "/tiles/noise.png").convert("RGBA"))
def nz(u, v, ch=0):
    return NOISE[np.asarray(v).astype(int) % 256, np.asarray(u).astype(int) % 256, ch]
HOT_C, CORE_C, OUT_C, LIGHT_C = L2.RUNES["fury"][1], L2.RUNES["fury"][2], L2.RUNES["fury"][3], L2.RUNES["fury"][4]
RED = (0.9, 0.14, 0.05)

def sweep(cx, cy, rx, ry, head, extent, width, edge_c, core_c, gain):
    ys, xs = np.mgrid[0:F.PH, 0:PW].astype(np.float32)
    dx, dy = (xs - cx) / rx, (ys - cy) / ry
    rho = np.sqrt(dx * dx + dy * dy); th = np.arctan2(dy, dx)
    rel = (head - th) % TAU
    ramp = np.where(rel < extent, 1 - rel / extent, 0) ** 1.7
    past = (th - head) % TAU                                    # just ahead of the blade: a soft lead
    ramp = np.maximum(ramp, np.where(past < 1.0, np.exp(-(past / 0.12) ** 2), 0))
    prof = np.exp(-((rho - 1) / (width * 1.15)) ** 2)
    streak = 0.45 + 0.55 * nz(th / TAU * 1024, rho * 90, 2)          # smeared along the swing
    fray = np.clip(ramp * 1.4 - 0.25 * nz(th / TAU * 512, rho * 30, 1), 0, 1)   # a broken tail
    core = np.exp(-((rho - 1) / (width * 0.3)) ** 2) * ramp ** 2.5 * 0.55
    rgb = ((prof * fray * streak)[..., None] * np.array(edge_c) + core[..., None] * np.array(core_c)) * gain
    front = (dy > 0)[..., None]
    return rgb * ~front, rgb * front

def rune_arc(px, angles, levels, arc=(0.0, TAU)):
    """Top-down: Fury glyphs at `angles` (0 = in front), each at its own brightness in `levels`
    (0 carved only, ~0.6 the splash, 1 burning), on an arc of rings from arc[0] to arc[1]."""
    S = px * 4; carve = Image.new("L", (S, S), 0); dc = ImageDraw.Draw(carve)
    lits = [Image.new("L", (S, S), 0) for _ in angles]
    c = S / 2; R = S * 0.47; r_in = S * 0.19; lw = max(2, int(S * 0.012))
    a0, a1 = math.degrees(arc[0]), math.degrees(arc[1])
    band = (R * 0.93 + r_in) / 2; gs = (R * 0.93 - r_in) * 0.92
    for k, ang in enumerate(angles):
        dl = ImageDraw.Draw(lits[k])
        for stroke in FURY[k % len(FURY)]:
            pts = []
            for (gx, gy) in stroke:
                tx, ty = (gx - .5) * gs, (gy - .5) * gs
                pts.append((c + math.cos(ang) * (band - ty) - math.sin(ang) * tx, c + math.sin(ang) * (band - ty) + math.cos(ang) * tx))
            for d in (dc, dl): d.line(pts, fill=255, width=int(lw * 2.8), joint="curve")
    carve = arr(carve.resize((px, px), Image.LANCZOS))[..., None]
    carved = np.concatenate([np.ones((px, px, 3)) * np.array([0.62, 0.48, 0.26]), carve * 0.55], -1)
    hot = np.zeros((px, px, 3)); core = np.zeros((px, px, 3))
    for k, im in enumerate(lits):
        if levels[k] <= 0: continue
        im = im.resize((px, px), Image.LANCZOS)
        a = np.maximum(arr(im), arr(im.filter(ImageFilter.GaussianBlur(px * 0.012))) * 0.9)
        hot += a[..., None] * np.array(HOT_C) * levels[k]
        core += arr(im)[..., None] * np.array(CORE_C) * 0.6 * max(0, levels[k] - 0.5) * 2
    return carved, np.concatenate([hot, np.ones((px, px, 1))], -1), np.concatenate([core, np.ones((px, px, 1))], -1)

def splash(px, a0, a1, gain):
    """Light thrown up off the floor where the runes flare: a soft fan, flat."""
    S = px; ys, xs = np.mgrid[0:S, 0:S].astype(np.float32); c = S / 2
    r = np.sqrt((xs - c) ** 2 + (ys - c) ** 2) / (S / 2); th = np.arctan2(ys - c, xs - c)
    if a1 - a0 < TAU:   # fade out toward the ends of the arc, no hard edge
        mid = (a0 + a1) / 2; half = (a1 - a0) / 2
        d = abs((th - mid + math.pi) % TAU - math.pi)
        inside = np.clip((half - d) / 0.5, 0, 1)
    else:
        inside = 1.0
    a = np.exp(-((r - 0.62) / 0.2) ** 2) * inside * gain
    return np.concatenate([np.ones((S, S, 3)) * np.array(HOT_C), a[..., None]], -1)

CONES = {   # body, front, fringe of the finishing strike's cone
    "violet": ((0.62, 0.55, 0.98), (0.95, 0.93, 1.0), (0.4, 0.3, 0.78)),
    "moon": ((0.8, 0.86, 0.95), (1.0, 1.0, 1.0), (0.55, 0.6, 0.72)),
    "earth": ((0.8, 0.6, 0.36), (1.0, 0.9, 0.72), (0.45, 0.32, 0.18)),
}
CONE = "violet"

def cone(R, half, gain, cols=None):
    """Top-down: the second strike running on as a cone toward +x, its front brightest."""
    rx = R * 68; D = int(rx * 2.2); c = D / 2
    ys, xs = np.mgrid[0:D, 0:D].astype(np.float32)
    r = np.sqrt((xs - c) ** 2 + (ys - c) ** 2) / rx; th = np.arctan2(ys - c, xs - c)
    side = np.clip((half - abs(th)) / 0.22, 0, 1) ** 1.5
    rag = 0.92 + 0.12 * (nz((th + math.pi) / TAU * 900, 40, 3) - 0.5)
    front = np.exp(-((r - 0.9 * rag) / 0.13) ** 2) * 0.7
    fill = np.clip(r / rag, 0, 1) ** 2.2 * 0.4 * np.clip((rag - r) / 0.1, 0, 1)
    grain = 0.6 + 0.4 * nz(xs * 0.7, ys * 0.7, 1)
    a = np.clip((front + fill) * side * np.clip((r - 0.25) / 0.2, 0, 1) * grain, 0, 1.2) * gain
    body, fr_c, fringe = (np.array(c) for c in (cols or CONES[CONE]))
    rgb = np.ones((D, D, 3)) * body + (front * side)[..., None] * (fr_c - body) * 0.7 \
          + ((1 - np.clip(r / rag, 0, 1)) * 0.6)[..., None] * (fringe - body)
    return np.concatenate([rgb, a[..., None]], -1)

def slash_mark(fx, x, y, ang, length, col, gain):
    """A short bright cut across a foe (two make the X of a double strike)."""
    for i in range(int(length)):
        t = i / length - 0.5
        w = 1.0 + 1.6 * (1 - abs(t) * 2)
        add_center(fx, glow_blob(w, col, 1.3), x + math.cos(ang) * t * length, y + math.sin(ang) * t * length, 0.5)

ELEC = (0.62, 0.55, 0.98)   # the lightning: the cone's violet, so blow and bolt read as one force
ELEC_POWER = (0.95, 0.16, 0.1)   # the power move's lightning: red (owner)

def bolt_path(p0, p1, rng, rough=0.16, depth=6):
    """A jagged path from p0 to p1 by midpoint displacement."""
    pts = [p0, p1]
    for _ in range(depth):
        out = [pts[0]]
        for a, b in zip(pts, pts[1:]):
            dx, dy = b[0] - a[0], b[1] - a[1]; ln = math.hypot(dx, dy) or 1
            off = rng.gauss(0, rough * ln)
            out += [((a[0] + b[0]) / 2 - dy / ln * off, (a[1] + b[1]) / 2 + dx / ln * off), b]
        pts = out
    return pts

def draw_bolts(paths, glow=ELEC, core_c=(1.0, 0.98, 1.0)):
    """Paths [(points, width at start, width at end)] -> an RGB layer: a white core, a coloured glow."""
    SS = 2; im = Image.new("L", (PW * SS, F.PH * SS), 0); d = ImageDraw.Draw(im)
    for (pts, w0, w1) in paths:
        n = len(pts) - 1
        for i in range(n):
            w = w0 + (w1 - w0) * i / max(1, n)
            d.line([(pts[i][0] * SS, pts[i][1] * SS), (pts[i + 1][0] * SS, pts[i + 1][1] * SS)], fill=255, width=max(1, int(w * SS)))
    im = im.resize((PW, F.PH), Image.LANCZOS)
    core = arr(im); g1 = arr(im.filter(ImageFilter.GaussianBlur(3))); g2 = arr(im.filter(ImageFilter.GaussianBlur(11)))
    return core[..., None] * np.array(core_c) + (g1 * 1.1)[..., None] * np.array(glow) + (g2 * 0.9)[..., None] * np.array(glow)

def column(H, Y, h, n, rng, rx=32, ry=12):
    """Electricity gathering round the hero: wide at the base, thinning to small forks above him.
    Returns (behind-the-hero paths, in-front paths)."""
    back, front = [], []
    for i in range(n):
        a = i * TAU / n + rng.uniform(-.25, .25)
        b = (H + math.cos(a) * rx, Y + math.sin(a) * ry - 4)
        top = (H + rng.gauss(0, 5), Y - h * rng.uniform(0.82, 1.0))
        pts = bolt_path(b, top, rng, 0.12, 5)
        dst = back if math.sin(a) < 0 else front
        dst.append((pts, 2.8, 0.6))
        for _ in range(rng.randint(1, 3)):   # small forks near the top
            j = int(len(pts) * rng.uniform(0.62, 0.95)); q = pts[j]
            end = (q[0] + rng.choice([-1, 1]) * rng.uniform(8, 24), q[1] - rng.uniform(6, 22))
            dst.append((bolt_path(q, end, rng, 0.22, 3), 0.9, 0.35))
    return back, front

def column_glow(H, Y, h):
    ys, xs = np.mgrid[0:F.PH, 0:PW].astype(np.float32)
    t = np.clip((Y - ys) / h, 0, 1)
    w = 40 * (1 - t) + 9 * t
    below = np.exp(-(np.clip(ys - (Y - 4), 0, None) / 6) ** 2)        # fades out at the floor
    above = np.clip(1 - (Y - ys) / (h * 1.1), 0, 1) ** 1.3             # and up the column
    a = np.exp(-((xs - H) / w) ** 2) * below * above
    return a[..., None] * np.array(ELEC)

def sky_bolt(ix, iy, rng):
    """A bolt from the sky onto the spot the blow lands, with branches and a crawl on the floor."""
    top = (ix + rng.uniform(-40, 40), -12)
    main = bolt_path(top, (ix, iy), rng, 0.15, 7)
    paths = [(main, 2.0, 4.2)]
    for _ in range(4):
        j = int(len(main) * rng.uniform(0.12, 0.7)); q = main[j]
        end = (q[0] + rng.choice([-1, 1]) * rng.uniform(25, 70), q[1] + rng.uniform(25, 70))
        paths.append((bolt_path(q, end, rng, 0.2, 5), 1.4, 0.4))
    for _ in range(7):
        a = rng.uniform(0, TAU); ln = rng.uniform(25, 60)
        paths.append((bolt_path((ix, iy), (ix + math.cos(a) * ln, iy + math.sin(a) * ln * 0.5), rng, 0.25, 4), 1.6, 0.3))
    return paths

def ground_crawl(ox, oy, reach_px, half, prog, rng, n=34):
    """Lightning running out through the floor as a cone from (ox, oy), out to prog of the reach."""
    paths = []
    for _ in range(n):
        a = rng.uniform(-half, half); r0 = rng.uniform(0.1, max(0.12, prog - 0.08)) * reach_px
        ln = rng.uniform(18, 42); a2 = a + rng.gauss(0, 0.15)
        p0 = (ox + math.cos(a) * r0, oy + math.sin(a) * r0 * 2 / 3)
        p1 = (ox + math.cos(a2) * (r0 + ln), oy + math.sin(a2) * (r0 + ln) * 2 / 3)
        paths.append((bolt_path(p0, p1, rng, 0.25, 4), 1.5, 0.3))
    return paths

def panel(step, rng):
    saved = (F.PH, F.FEET_Y, F.HERO_X)
    F.PH, F.FEET_Y, F.HERO_X = 330, 205, 190
    H, Y = F.HERO_X, F.FEET_Y
    full = step in ("3a", "3b", "3c", "3d", 4, 5)
    second = step in ("3c", "3d", 4, 5)
    landed = step == "3d"   # the wisps have reached their targets
    pw = step if isinstance(step, int) else 3
    IMP = (H + 62, Y + 4)   # where the two-handed blow lands
    front3 = [(H + 96, Y, "Idle_270"), (H + 48, Y - 32, "Idle_225"), (H + 48, Y + 32, "Idle_315")]
    if step == 0: foes = [front3[0]]
    elif not full: foes = front3 + [(H - 48, Y + 32, "Idle_045")]   # the one behind is not struck
    else:
        foes = front3 + [(H - 48, Y - 32, "Idle_135"), (H - 48, Y + 32, "Idle_045"), (H - 130, Y + 6, "Idle_090"),
                         (H + 205, Y - 12, "Idle_270"), (H + 268, Y + 24, "Idle_270"), (H + 300, Y - 44, "Idle_270")]
    struck = {0: front3[:1], 1: front3, 2: front3, "3a": foes[:3]}.get(step, foes[:6])
    cone_foes = foes[6:] if second else []
    reach = 4.6 if step == 5 else 4.0
    col_h = {"3a": 72, "3b": 170}.get(step, 0)
    lights = [(H, Y - 10, 100 + 40 * full, 0.5 + 0.12 * pw, (1.0, 0.85, 0.6))]
    if col_h: lights.append((H, Y - 10, 60 + col_h * 0.5, 0.5 + col_h / 200, ELEC))
    ec = ELEC_POWER if step == 5 else ELEC                      # the lightning's colour, sky and ground
    ec_core = (1.0, 0.88, 0.85) if step == 5 else (1.0, 0.98, 1.0)
    spiked = (front3 + foes[6:]) if step in ("3d", 4, 5) else []
    for (x, y, _) in spiked:   # the spikes light the floor and the mobs
        lights.append((x, y, 70, 0.8, ec))
    if step in (4, 5): lights.append((H, Y, 120, 0.3 + 0.3 * (pw - 3), LIGHT_C))
    if step == 5: lights = emp.lights(lights, "fury")
    if second: lights.append((IMP[0], IMP[1], 170, 2.0, (1.0, 0.45, 0.4) if step == 5 else (0.85, 0.82, 1.0)))   # the bolt's flash
    img, L = O.base(lights)
    back = np.zeros_like(img); front = np.zeros_like(img); cbuf = np.zeros_like(img); efront = np.zeros_like(img)
    voids = []
    # the rune splash on the floor: a half ring in front, the full ring for the later move
    if step != 0:
        if not full:
            angs = [-1.25, -0.42, 0.42, 1.25]; lv = [0.6 + 0.2 * (step == 2)] * 4   # between the foes
            carved, hot, core = rune_arc(560, angs, lv, arc=(-math.pi / 2 - 0.15, math.pi / 2 + 0.15))
        else:
            angs = [0.0, 1.257, 2.513, -2.513, -1.257]
            lit = {4: 3, 5: 5}.get(step, 0)
            lv = [1.0 if k < lit else (0.55 if step in ("3a", "3b") else 0.3) for k in range(5)]
            carved, hot, core = rune_arc(420, angs, lv)
        px = 280 if not full else 210
        over_center(img, flat(carved, px), H, Y, 0.7, L * 1.6)
        add_center(back, flat(hot, px), H, Y, 0.9)
        add_center(back, flat(core, px), H, Y, 0.8)
        add_center(back, flat(splash(420 if full else 560, 0 if full else -math.pi / 2, TAU if full else math.pi / 2, 0.35 if full else 0.3), 210 if full else 280), H, Y, 0.7 if step != 5 else 1.0)
    # the column of electricity gathering through the turn
    if col_h:
        cb, cf = column(H, Y, col_h, 6 if step == "3a" else 11, rng)
        cbuf += column_glow(H, Y, col_h) * 0.35
        add_center(cbuf, flat(glow_blob(40, ELEC, 1.5), 110), H, Y, 0.6)
        cbuf += draw_bolts(cb) * 0.9
        efront += draw_bolts(cf) * 0.75
    # the thunder strike: the bolt lands where the blow does, and the cone goes out from it
    if second:
        add_center(cbuf, flat(glow_blob(50, (1.0, 0.6, 0.55) if step == 5 else (0.95, 0.93, 1.0), 1.4), 170), IMP[0], IMP[1], 1.0)
        crack = arr(Image.open(f"{F.REPO}/tiles/warrens/decal_crack_1.png").convert("RGBA"))
        over_center(img, crack, IMP[0], IMP[1] + 2, 1.0, L * 0.4)
        sc = arr(kenney_scorch()); over_center(img, flat(sc, 110), IMP[0], IMP[1] + 2, 0.8)
        for k in range(4):
            over_center(img, O.smoke(f"smoke_0{k + 1}", (0.42, 0.37, 0.3), rng.uniform(40, 60), 0.35),
                        IMP[0] + rng.uniform(-24, 24), Y - rng.uniform(4, 26), 1.0, L * 1.1)
        if step != "3d":   # the bolt from the sky (red in the power move)
            efront += draw_bolts(sky_bolt(IMP[0], IMP[1], rng), ec, ec_core) * (1.25 if step == 5 else 1.0)
        # the cone: lightning running out through the floor, the same colour as the bolt
        prog = 0.6 if step == "3c" else 1.0
        cn = cone(reach * prog, 0.68, 0.45, cols=(ec, ec_core, tuple(np.array(ec) * 0.6)))
        add_center(cbuf, flat(cn, cn.shape[1]), H - 10, Y, 1.0)
        cbuf += draw_bolts(ground_crawl(H - 10, Y, reach * 68, 0.68, prog, rng), ec, ec_core) * 0.8
        # under each mob the cone reaches, lightning spikes up from the ground
        for (x, y, _) in spiked:
            sb, sf = column(x, y + 2, rng.uniform(96, 122), 5, rng, rx=18, ry=7)
            add_center(cbuf, flat(glow_blob(30, ec, 1.5), 70), x, y + 2, 0.8)
            cbuf += draw_bolts(sb, ec, ec_core) * 0.9
            efront += draw_bolts(sf, ec, ec_core) * 0.7
        if step == 5:
            for k, (x, y, _) in enumerate(cone_foes + front3):
                _, h2, c2 = rune_arc(200, [0.0], [1.0])
                add_center(back, flat(h2, 100), x - 28, y + 2, 0.9)
                add_center(back, flat(c2, 100), x - 28, y + 2, 0.7)
    for (x, y, _) in foes: O.shadow(img, x, y)
    O.shadow(img, H, Y)
    cy = Y - 38
    if step == 0:
        b, f = sweep(H + 10, cy, 70, 40, 0.55, 1.9, 0.10, GOLD_EDGE, GOLD_CORE, 0.6)
    elif not full:   # the half-moon: from behind the right shoulder round to the front-left
        b, f = sweep(H + 4, cy, 104, 62, math.pi / 2 + 0.25, math.pi + 0.5, 0.12 + 0.015 * step, GOLD_EDGE, GOLD_CORE, 0.85 + 0.15 * step)
    elif step == "3a":   # early in the turn
        b, f = sweep(H, cy, 150, 90, 0.4 + math.pi, 3.2, 0.13, GOLD_EDGE, GOLD_CORE, 1.0)
    elif step == "3b":   # the full turn, two tiles
        b, f = sweep(H, cy, 150, 90, 0.4, TAU - 0.35, 0.13, GOLD_EDGE, GOLD_CORE, 1.05)
    else:   # the turn ends in a two-handed blow: a tall arc from above the head down to the floor in front
        b, f = sweep(H + 22, Y - 62, 46, 74, 1.25, 3.3, 0.2, RED, (1.0, 0.85, 0.65), 1.25 + 0.2 * (step == 5))
        f = f + b; b = np.zeros_like(b)
        b2, f2 = sweep(H, cy, 150, 90, 0.4, TAU - 0.35, 0.10, GOLD_EDGE, GOLD_CORE, 0.3)   # the turn, fading
        b += b2; f += f2
    back += b; front += f
    if step == 5:
        back = emp.recolor(back, "fury")
    img += back + cbuf
    fr_i = 14 if second else 9   # the follow-through: the blade down in front (a two-handed clip is still to make)
    hero = [frame("hero_sellsword_m_leather", "Attack_090", fr_i), frame("hero_w_m_sabre", "Attack_090", fr_i)]
    acts = [(hero, H, Y)] + [([frame("drowned", a, 0)], x, y) for (x, y, a) in foes]
    for (lay, ax, ay) in sorted(acts, key=lambda a: a[2]): O.actor(img, L, lay, ax, ay)
    fx = front
    for (x, y, _) in struck:
        cx_ = x - (6 if x > H else -6); cyy = y - 50
        add_center(fx, glint(10 + 2 * pw, GOLD_CORE), cx_, cyy, 0.55 + 0.1 * pw)
        sparks(fx, cx_, cyy, 8 + 3 * pw, 16, rng, GOLD_EDGE, 0.9)
    if second:   # the three in front struck again, and those in the cone behind them
        for (x, y, _) in front3:
            add_center(fx, glint(13, (1.0, 0.7, 0.55)), x - 2, y - 60, 0.8)
            sparks(fx, x - 6, y - 50, 14, 18, rng, RED, 0.9)
        for (x, y, _) in spiked:   # each foe the spikes rise under
            add_center(fx, glint(12, ec_core), x - 4, y - 56, 0.7)
            sparks(fx, x - 4, y - 50, 12, 20, rng, ec, 0.8, rise=1.2)
    if step in (4, 5): sparks(fx, H, Y - 20, 8 * (pw - 3), 55, rng, HOT_C, 0.8)
    if step == 5: fx = emp.recolor(fx, "fury")
    out = finish(img, fx + efront)   # the lightning is drawn after the crimson pass: red by its own colour
    for (vx, vy) in voids:   # black hearts, laid over the light (light alone cannot make black)
        heart = glow_blob(6.5, (0.02, 0.0, 0.0), 1.1); heart[..., 3] = np.clip(heart[..., 3] * 1.6, 0, 0.95)
        over_center(out, heart, vx, vy)
    F.PH, F.FEET_Y, F.HERO_X = saved
    return out

def kenney_scorch():
    k = arr(F.kenney("scorch_01")); a = k[..., :3].mean(-1, keepdims=True)
    im = np.concatenate([np.ones_like(k[..., :3]) * 0.03, a * 0.8], -1)
    return Image.fromarray((np.clip(im, 0, 1) * 255).astype(np.uint8))

if __name__ == "__main__":
    OUTDIR = sys.argv[3]
    panels = [
        (0, "0  Basic hit", "One short arc in front, a spark where the blade bites; no rune."),
        (1, "1  Cleave", "A half-moon sweep in front; a half ring of Fury runes splashes on the floor."),
        (2, "2  Keen Edge 3/3", "A white edge, more sparks, the splash brighter. The one behind is spared."),
        ("3a", "3  Reaper: the turn begins", "The later move. Electricity gathers round him, low and wide."),
        ("3b", "    Reaper: the turn", "All within two tiles struck; the column grows, forking above his head."),
        ("3c", "    Reaper: the thunder strike", "The blow lands; lightning strikes the spot and runs out through the floor."),
        ("3d", "    Reaper: the spikes", "Lightning spikes up from the ground under every mob in the cone."),
        (4, "4  Fury 3 of 5", "Kill power: one rune lights for each stack."),
        (5, "5  Empowered cast", "All five lit, crimson; the lightning red, from the sky and from the ground."),
    ]
    blocks = []
    head = Image.new("RGB", (PW, 74), L2.BG); d = ImageDraw.Draw(head)
    d.text((14, 10), "Cleave, reworked", font=ImageFont.truetype(F.REPO + "/fonts/MarcellusSC.ttf", 30), fill=L2.INK)
    d.text((14, 48), "EFFECTS.md section 4. A half moon first; the final form a thunder strike.", font=L2.fS, fill=(176, 158, 128))
    blocks.append(head)
    for (s, t1, t2) in panels:
        p = Image.fromarray((np.clip(panel(s, random.Random(31 + len(blocks))), 0, 1) * 255).astype(np.uint8))
        cap = Image.new("RGB", (PW, 58), L2.BG); d = ImageDraw.Draw(cap)
        d.text((14, 6), t1, font=L2.fH, fill=L2.INK); d.text((14, 34), t2, font=L2.fT, fill=L2.TEXT)
        blocks += [cap, p]
    foot = Image.new("RGB", (PW, 44), L2.BG); d = ImageDraw.Draw(foot)
    d.text((14, 6), "Hero, sabre and Drowned: our sprites.", font=L2.fS, fill=L2.DIM)
    d.text((14, 23), "Arcs, Fury runes, splash, cone, sparks and light: drawn in code.", font=L2.fS, fill=L2.DIM)
    blocks.append(foot)
    out = Image.new("RGB", (PW, sum(b.height for b in blocks)), L2.BG); y = 0
    for b in blocks: out.paste(b, (0, y)); y += b.height
    out.save(os.path.join(OUTDIR, "effects_ladder_cleave.png")); print(out.size)

