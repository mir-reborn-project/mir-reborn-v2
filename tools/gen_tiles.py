#!/usr/bin/env python3
"""Generates the placeholder tile textures in tiles/<theme>/.

Every file here is a slot: replace any PNG with hand-painted or bought art of
the same name and size and the game will use it. Re-run this script only to
regenerate the placeholders (it overwrites them):

    python3 tools/gen_tiles.py
    python3 tools/gen_tiles.py palisade   # only Saltmere's rampart (T64c)
    python3 tools/gen_tiles.py tide       # only the tide line's wrack and shingle (T96)

Texture layout (all seamless / tileable):
  floor.png      512x512, spans 8x8 map tiles in grid space (64 px per tile)
  wall_top.png   256x256, spans 4x4 tiles, drawn on top of wall blocks
  wall_side.png  256x64,  spans 4 tiles along a wall run, full wall height
  wall_side_1.png  variant of wall_side.png (same bricks, overgrown); used on
                 some blocks, so it must line up with wall_side.png
  wood.png       64x256 timber, for doorway frames
  decal_*.png    small clutter sprites, already in isometric projection
  glow_*.png     emissive decals, drawn additively above the darkness

Needs numpy and Pillow.
"""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tiles")


# ------------------------------------------------------------------ noise

def tile_noise(size, cells, rng, octaves=4):
    """Seamless value noise in [0,1], shape (size, size)."""
    out = np.zeros((size, size))
    amp, total = 1.0, 0.0
    for o in range(octaves):
        n = cells * (2 ** o)
        if n > size:
            break
        lattice = rng.random((n, n))
        coords = np.arange(size) * n / size
        i0 = np.floor(coords).astype(int)
        f = coords - i0
        f = f * f * (3 - 2 * f)
        i1 = (i0 + 1) % n
        a = lattice[np.ix_(i0, i0)]
        b = lattice[np.ix_(i0, i1)]
        c = lattice[np.ix_(i1, i0)]
        d = lattice[np.ix_(i1, i1)]
        fy, fx = f[:, None], f[None, :]
        out += amp * ((a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy)
        total += amp
        amp *= 0.5
    return out / total


def voronoi(size, points):
    """Seamless (torus) Voronoi: nearest-cell id, d1, d2 in pixels."""
    ys, xs = np.mgrid[0:size, 0:size]
    best1 = np.full((size, size), 1e9)
    best2 = np.full((size, size), 1e9)
    ids = np.zeros((size, size), dtype=int)
    for k, (px, py) in enumerate(points):
        dx = np.abs(xs - px)
        dy = np.abs(ys - py)
        dx = np.minimum(dx, size - dx)
        dy = np.minimum(dy, size - dy)
        d = np.sqrt(dx * dx + dy * dy)
        closer = d < best1
        best2 = np.where(closer, best1, np.minimum(best2, d))
        ids = np.where(closer, k, ids)
        best1 = np.where(closer, d, best1)
    return ids, best1, best2


def jittered_points(size, n, rng, jitter=0.8):
    step = size / n
    pts = []
    for gy in range(n):
        for gx in range(n):
            pts.append(((gx + 0.5 + (rng.random() - 0.5) * jitter) * step,
                        (gy + 0.5 + (rng.random() - 0.5) * jitter) * step))
    return pts


def to_img(rgb):
    return Image.fromarray(np.clip(rgb * 255, 0, 255).astype(np.uint8), "RGB")


def colour(base, shade):
    return np.asarray(base)[None, None, :] * shade[..., None]


# ------------------------------------------------------------------ surfaces

def stones(size, n, base, rng, mortar=3.0, mortar_col=(0.35, 0.35, 0.35), var=0.18, grain=0.25):
    """Irregular flagstones / cobbles."""
    ids, d1, d2 = voronoi(size, jittered_points(size, n, rng))
    edge = d2 - d1
    tint = 1.0 + (rng.random(n * n) - 0.5) * 2 * var
    shade = tint[ids]
    shade *= 0.75 + 0.25 * np.clip(edge / (mortar * 4), 0, 1)       # bevel toward edges
    shade *= 1.0 - grain + grain * 2 * tile_noise(size, 8, rng)
    rgb = colour(base, shade)
    m = np.clip((mortar - edge) / 1.5, 0, 1)[..., None]
    rgb = rgb * (1 - m) + np.asarray(mortar_col)[None, None, :] * np.asarray(base)[None, None, :] * m
    return rgb


def bricks(w, h, rows, per_row, base, rng, mortar=2, var=0.2, irregular=0.0):
    """Brick courses for a wall face; seamless horizontally."""
    rgb = np.zeros((h, w, 3))
    noise = tile_noise(max(w, h), 8, rng)[:h, :w]
    row_h = h / rows
    for r in range(rows):
        y0, y1 = int(round(r * row_h)), int(round((r + 1) * row_h))
        edges = np.linspace(0, w, per_row + 1)
        if irregular:
            edges[1:-1] += (rng.random(per_row - 1) - 0.5) * (w / per_row) * irregular
        edges = (edges + (w / per_row) * 0.5 * (r % 2)) % w
        edges = np.sort(edges)
        xs = np.arange(w)
        idx = np.searchsorted(edges, xs, side="right")
        tint = 1.0 + (rng.random(per_row + 2) - 0.5) * 2 * var
        shade = tint[idx % (per_row + 1)][None, :].repeat(y1 - y0, 0)
        # mortar: vertical joints and the bottom of each course
        dist = np.min(np.abs(xs[:, None] - np.concatenate([edges, edges + w, edges - w])[None, :]), axis=1)
        joint = (dist < mortar)[None, :].repeat(y1 - y0, 0)
        joint[-mortar:, :] = True
        top_light = np.linspace(1.08, 0.88, y1 - y0)[:, None]
        shade = shade * top_light * (0.8 + 0.4 * noise[y0:y1])
        shade = np.where(joint, 0.35, shade)
        rgb[y0:y1] = colour(base, shade)
    soot = np.linspace(0.75, 1.0, h)[::-1][:, None, None]   # darker toward the floor
    return rgb * soot


def grass(size, rng):
    n1 = tile_noise(size, 4, rng)
    n2 = tile_noise(size, 16, rng)
    base = np.array([0.24, 0.33, 0.18])
    dry = np.array([0.36, 0.36, 0.20])
    t = np.clip((n1 - 0.45) * 3, 0, 1)[..., None]
    rgb = base * (1 - t) + dry * t
    rgb = rgb * (0.75 + 0.5 * n2)[..., None]
    img = to_img(rgb)
    d = ImageDraw.Draw(img)
    for _ in range(1400):   # blades
        x, y = rng.random() * size, rng.random() * size
        g = 0.75 + rng.random() * 0.6
        c = tuple(int(v * 255 * g) for v in (0.30, 0.45, 0.20))
        for ox in (-size, 0, size):
            for oy in (-size, 0, size):
                d.line([(x + ox, y + oy), (x + ox + rng.normal() * 2, y + oy - 3 - rng.random() * 4)], fill=c, width=1)
    return img


# ------------------------------------------------------------------ decals (iso space)

def blank(w, h):
    return Image.new("RGBA", (w, h), (0, 0, 0, 0))


def crack(rng, col=(20, 15, 12, 200), w=96, h=64, width=2, branches=2):
    img = blank(w, h)
    d = ImageDraw.Draw(img)
    def walk(x, y, ang, steps, wd):
        pts = [(x, y)]
        for _ in range(steps):
            ang += rng.normal() * 0.5
            x += np.cos(ang) * 5
            y += np.sin(ang) * 3.3
            pts.append((x, y))
        d.line(pts, fill=col, width=wd)
        return pts
    pts = walk(w * 0.25 + rng.random() * 10, h * 0.5, rng.normal() * 0.4, 10, width)
    for _ in range(branches):
        p = pts[rng.integers(2, len(pts) - 1)]
        walk(p[0], p[1], rng.normal() * 1.5, 4, max(1, width - 1))
    return img


def ember_glow(rng):
    core = crack(rng, col=(255, 150, 40, 255), width=2, branches=3)
    halo = core.filter(ImageFilter.GaussianBlur(4))
    out = blank(96, 64)
    out.alpha_composite(halo)
    out.alpha_composite(halo)
    out.alpha_composite(core)
    return out


def bones(rng):
    img = blank(96, 64)
    d = ImageDraw.Draw(img)
    for _ in range(3):
        x, y = 30 + rng.random() * 36, 22 + rng.random() * 20
        ang = rng.random() * np.pi
        dx, dy = np.cos(ang) * 11, np.sin(ang) * 6
        c = (205, 195, 170, 235)
        d.line([(x - dx, y - dy), (x + dx, y + dy)], fill=c, width=3)
        for sx, sy in ((x - dx, y - dy), (x + dx, y + dy)):
            d.ellipse([sx - 2.5, sy - 2, sx + 2.5, sy + 2], fill=c)
    skull = rng.random() < 0.5
    if skull:
        x, y = 40 + rng.random() * 16, 28
        d.ellipse([x - 7, y - 6, x + 7, y + 5], fill=(215, 205, 180, 240))
        d.ellipse([x - 4, y - 2, x - 1, y + 1], fill=(30, 25, 20, 240))
        d.ellipse([x + 1, y - 2, x + 4, y + 1], fill=(30, 25, 20, 240))
    return img


def pile(rng, col, n=40, spread=(22, 12)):
    img = blank(96, 64)
    d = ImageDraw.Draw(img)
    for _ in range(n):
        x = 48 + rng.normal() * spread[0] * 0.5
        y = 34 + rng.normal() * spread[1] * 0.5
        r = 1 + rng.random() * 3
        g = 0.7 + rng.random() * 0.5
        d.ellipse([x - r, y - r * 0.7, x + r, y + r * 0.7], fill=tuple(int(c * g) for c in col) + (220,))
    return img.filter(ImageFilter.GaussianBlur(0.6))


def tuft(rng):
    img = blank(96, 64)
    d = ImageDraw.Draw(img)
    cx, cy = 48 + rng.normal() * 8, 38
    for _ in range(14):
        x = cx + rng.normal() * 6
        g = 0.8 + rng.random() * 0.5
        d.line([(x, cy), (x + rng.normal() * 4, cy - 6 - rng.random() * 9)],
               fill=(int(70 * g), int(120 * g), int(45 * g), 255), width=2)
    if rng.random() < 0.6:
        for _ in range(3):
            x, y = cx + rng.normal() * 9, cy - 4 - rng.random() * 6
            col = [(235, 225, 120), (220, 120, 160), (240, 240, 240)][rng.integers(3)]
            d.ellipse([x - 2, y - 1.5, x + 2, y + 1.5], fill=col + (255,))
    return img


def pebbles(rng):
    return pile(rng, (120, 115, 105), n=7, spread=(30, 16))


# ------------------------------------------------------------------ overlays

def roots(img, rng, col=(58, 40, 28)):
    """Roots hanging from the top of a wall face; wraps horizontally."""
    out = img.copy().convert("RGBA")
    layer = blank(*img.size)
    d = ImageDraw.Draw(layer)
    w, h = img.size
    for _ in range(9):
        x = rng.random() * w
        y = 0.0
        pts = [(x, y)]
        length = h * (0.35 + rng.random() * 0.6)
        while y < length:
            x += rng.normal() * 2.2
            y += 3
            pts.append((x, y))
        g = 0.7 + rng.random() * 0.6
        c = tuple(int(v * g) for v in col) + (255,)
        for ox in (-w, 0, w):
            d.line([(px + ox, py) for px, py in pts], fill=c, width=2 if rng.random() < 0.6 else 3)
    shadow = layer.filter(ImageFilter.GaussianBlur(1.5))
    out.alpha_composite(Image.eval(shadow, lambda v: v // 2), (1, 2))
    out.alpha_composite(layer)
    return out.convert("RGB")


def moss(img, rng):
    """Green growth creeping up from the bottom of a wall face."""
    arr = np.asarray(img).astype(float) / 255
    h, w, _ = arr.shape
    n = tile_noise(max(w, h), 8, rng)[:h, :w]
    ramp = np.linspace(0, 1, h)[:, None] ** 1.5
    a = np.clip((n * 0.9 + ramp * 0.8 - 0.75) * 4, 0, 1)[..., None]
    green = np.array([0.24, 0.36, 0.16]) * (0.7 + 0.6 * n[..., None])
    return to_img(arr * (1 - a) + green * a)


def wood(rng, w=64, h=256, base=(0.42, 0.28, 0.17)):
    xs = np.arange(w)
    grain = tile_noise(256, 16, rng)[:h, :w] * 0.5 + tile_noise(256, 4, rng)[:h, :w] * 0.5
    stretch = np.repeat(grain[::8, :], 8, axis=0)[:h]          # long vertical grain
    shade = 0.75 + 0.45 * stretch
    lines = (np.sin(xs / w * np.pi * 9 + stretch * 6) > 0.85)
    shade = np.where(lines[None, :] if lines.ndim == 1 else lines, shade * 0.7, shade)
    edge = np.minimum(xs, w - 1 - xs)[None, :]
    shade = shade * np.clip(0.55 + edge / 10, 0.55, 1.0)
    return to_img(colour(base, shade))


def palisade(rng):
    """T64c: Saltmere's small wooden rampart (the 'W' block, h 40): a timber palisade on a low bank. Side (256 x 64,
    4 tiles along the run, the top row at the top of the wall): split stakes of uneven widths, a withy band, damp
    feet, then the bank's earth and turf. Top (256 x 256, 4 x 4 tiles): the stakes' cut ends, packed, from above."""
    w, h, bank = 256, 64, 46
    grain = tile_noise(256, 16, rng)[:h, :w]
    fine = np.repeat(tile_noise(256, 32, rng)[::4, :w], 4, axis=0)[:h]          # long vertical grain
    side = np.zeros((h, w, 3))
    x, ys = 0, np.arange(h)[:, None]
    while x < w:
        sw = min(int(rng.integers(10, 16)), w - x) if w - x > 20 else w - x
        cols = np.arange(sw)[None, :]
        tint = 0.8 + rng.random() * 0.35
        top = int(rng.integers(0, 4))                                           # stakes of uneven height
        shade = tint * (0.5 + 0.5 * np.sin(np.pi * (cols + 0.5) / sw)) * (0.8 + 0.3 * fine[:, x:x + sw]) * np.ones((h, 1))
        shade = np.where(ys < top, 0.25, shade)                                 # the dark gap above a short stake
        shade = np.where((ys >= top) & (ys < top + 3), shade * 1.25, shade)     # the cut top catches the light
        shade[:, :1] *= 0.35                                                    # the gap between stakes
        shade *= np.clip(1.0 - (ys - 30) / 40.0, 0.62, 1.0)                     # damp feet
        side[:, x:x + sw] = colour((0.42, 0.31, 0.21), shade)
        x += sw
    band = (ys >= 13) & (ys < 17)                                               # the withy band, twisted
    twist = 0.55 + 0.25 * np.sin((np.arange(w)[None, :] + ys * 3) / 2.2)
    side = np.where(band[..., None], colour((0.30, 0.24, 0.15), twist * np.ones((h, 1))), side)
    earth = colour((0.36, 0.30, 0.21), 0.75 + 0.4 * grain)
    turf = colour((0.24, 0.30, 0.15), 0.75 + 0.45 * grain)
    mix = np.clip((ys - bank - 6) / 10.0 + (grain - 0.5), 0, 1)[..., None]
    ground = earth * (1 - mix) + turf * mix
    ground[bank:bank + 3] *= np.array([0.45, 0.6, 0.8])[:, None, None]         # contact shadow under the stakes
    side[bank:] = ground[bank:]
    # top: the cut ends of the stakes, rows offset like packed logs, end grain rings, dark gaps
    S = 256
    top = colour((0.12, 0.09, 0.06), 0.8 + 0.4 * tile_noise(S, 8, rng))
    yy, xx = np.mgrid[0:S, 0:S]
    n = 20
    for r in range(n):
        for c in range(n):
            cx = (c + 0.5 * (r % 2) + (rng.random() - 0.5) * 0.3) * S / n
            cy = (r + 0.5 + (rng.random() - 0.5) * 0.3) * S / n
            rad = S / n * (0.42 + rng.random() * 0.1)
            dx = (xx - cx + S / 2) % S - S / 2
            dy = (yy - cy + S / 2) % S - S / 2
            d = np.hypot(dx, dy)
            m = d < rad
            ring = (0.85 + 0.15 * np.sin(d[m] * 2.4)) * (1.0 - 0.35 * (d[m] / rad) ** 3) * (0.8 + rng.random() * 0.35)
            top[m] = colour((0.50, 0.42, 0.32), ring[None, :])[0]
    return to_img(top), to_img(side)


# ------------------------------------------------------------------ themes

def save(img, theme, name):
    os.makedirs(os.path.join(ROOT, theme), exist_ok=True)
    img.save(os.path.join(ROOT, theme, name), optimize=True)


def warrens():
    rng = np.random.default_rng(11)
    floor = stones(512, 12, (0.36, 0.30, 0.27), rng, mortar=2.5, mortar_col=(0.25, 0.22, 0.2))
    ash = tile_noise(512, 4, rng)
    floor *= (0.8 + 0.35 * np.clip((ash - 0.5) * 2, -0.5, 1))[..., None]
    save(to_img(floor), "warrens", "floor.png")
    save(to_img(stones(256, 5, (0.40, 0.30, 0.26), rng, mortar=3, var=0.12)), "warrens", "wall_top.png")
    side = to_img(bricks(256, 64, 4, 8, (0.52, 0.30, 0.22), rng, irregular=0.35))
    save(side, "warrens", "wall_side.png")
    extra = np.random.default_rng(111)   # separate stream: keeps the textures above unchanged
    save(roots(side, extra), "warrens", "wall_side_1.png")
    save(wood(extra), "warrens", "wood.png")
    for i in range(3):
        save(crack(rng), "warrens", "decal_crack_%d.png" % i)
    for i in range(2):
        save(bones(rng), "warrens", "decal_bones_%d.png" % i)
    save(pile(rng, (95, 90, 88)), "warrens", "decal_ash_0.png")
    save(pile(rng, (70, 60, 55), n=25), "warrens", "decal_ash_1.png")
    for i in range(3):
        save(ember_glow(rng), "warrens", "glow_ember_%d.png" % i)


# ------------------------------------------------------------------ saltmere (port town + overworld)

def dirt(size, rng):
    n = tile_noise(size, 6, rng)
    m = tile_noise(size, 24, rng)
    rgb = colour((0.46, 0.36, 0.25), 0.8 + 0.3 * n + 0.15 * (m - 0.5))
    img = to_img(rgb)
    d = ImageDraw.Draw(img)
    for _ in range(500):
        x, y, r = rng.random() * size, rng.random() * size, 1 + rng.random() * 2.5
        g = 0.6 + rng.random() * 0.7
        d.ellipse([x - r, y - r, x + r, y + r], fill=tuple(int(c * g) for c in (120, 105, 85)))
    return img


def sand(size, rng):
    n = tile_noise(size, 5, rng)
    ys = np.arange(size)[:, None]
    ripples = 0.5 + 0.5 * np.sin(ys / size * np.pi * 2 * 14 + tile_noise(size, 4, rng) * 6)
    return to_img(colour((0.80, 0.72, 0.52), 0.85 + 0.15 * n + 0.06 * ripples))


def soil(size, rng):
    """Tilled field: dark earth with furrows (one ridge per 32 px = 2 per tile)."""
    n = tile_noise(size, 8, rng)
    ys = (np.arange(size)[:, None] + tile_noise(size, 4, rng) * 3)
    ridge = 0.5 + 0.5 * np.cos(ys / 32 * np.pi * 2)
    return to_img(colour((0.36, 0.25, 0.16), 0.65 + 0.4 * ridge + 0.15 * (n - 0.5)))


def planks(size, rng, base=(0.50, 0.36, 0.22)):
    img = np.zeros((size, size, 3))
    board = 32
    grain = tile_noise(size, 16, rng)
    for b in range(size // board):
        x0 = b * board
        tint = 0.8 + rng.random() * 0.35
        seam = int(rng.random() * size)
        cols = slice(x0, x0 + board)
        shade = tint * (0.85 + 0.3 * grain[:, cols])
        shade[:, :2] *= 0.45                      # gap between boards
        shade[max(0, seam - 1):seam + 1, :] *= 0.5  # board end joint
        img[:, cols] = colour(base, shade)
    return to_img(img)


def water(size, rng):
    n = tile_noise(size, 4, rng)
    m = tile_noise(size, 12, rng)
    rgb = colour((0.12, 0.2, 0.22), 0.75 + 0.35 * n)
    caustic = np.clip((m - 0.62) * 6, 0, 1)[..., None]
    return to_img(rgb * (1 - caustic * 0.3) + np.array([0.32, 0.4, 0.4]) * caustic * 0.3)


def leaves(w, h, rng, base=(0.16, 0.23, 0.11)):
    n = tile_noise(max(w, h), 16, rng)[:h, :w]
    m = tile_noise(max(w, h), 4, rng)[:h, :w]
    rgb = colour(base, 0.6 + 0.6 * n * (0.7 + 0.5 * m))
    img = to_img(rgb)
    d = ImageDraw.Draw(img)
    for _ in range(int(w * h / 40)):
        x, y = rng.random() * w, rng.random() * h
        g = 0.6 + rng.random() * 0.9
        d.ellipse([x - 2, y - 1.5, x + 2, y + 1.5], fill=tuple(int(c * 255 * g) for c in base))
    return img


def rock_face(w, h, rng):
    n = tile_noise(max(w, h), 8, rng)[:h, :w]
    xs = np.arange(w)[None, :]
    streak = tile_noise(256, 32, rng)[:1, :w].repeat(h, 0)
    shade = 0.6 + 0.35 * n + 0.2 * (streak - 0.5)
    shade *= np.linspace(1.1, 0.75, h)[:, None]
    img = to_img(colour((0.50, 0.45, 0.40), shade))
    d = ImageDraw.Draw(img)
    for _ in range(14):
        x, y = rng.random() * w, rng.random() * h * 0.7
        pts = [(x, y)]
        for _ in range(6):
            x += rng.normal() * 3
            y += 4 + rng.random() * 4
            pts.append((x, y))
        for ox in (-w, 0, w):
            d.line([(px + ox, py) for px, py in pts], fill=(45, 38, 32), width=2)
    return img


def plaster(w=256, h=96, rng=None, door=False):
    """Half-timbered facade: one tile = 64 px; windows on alternate tiles."""
    n = tile_noise(256, 8, rng)[:h, :w]
    img = to_img(colour((0.86, 0.80, 0.66), 0.85 + 0.2 * n))
    d = ImageDraw.Draw(img)
    beam = (78, 52, 32)
    d.rectangle([0, 0, w, 7], fill=beam)
    d.rectangle([0, h - 9, w, h], fill=(70, 60, 52))           # stone footing
    d.rectangle([0, h * 0.45, w, h * 0.45 + 5], fill=beam)
    for x in range(0, w, 64):
        d.rectangle([x, 0, x + 6, h], fill=beam)
    if door:
        d.rectangle([20, 34, 46, h - 9], fill=(92, 58, 34), outline=(40, 26, 16), width=3)
        d.line([(33, 36), (33, h - 10)], fill=(60, 38, 22), width=2)
        d.ellipse([39, 60, 43, 64], fill=(200, 170, 80))
        d.rectangle([16, 30, 50, 35], fill=beam)
        return img
    for x in range(0, w, 128):
        for wx in (x + 20, x + 84):
            if wx == x + 84:
                continue
            d.rectangle([wx, 16, wx + 26, 36], fill=(48, 62, 72), outline=beam, width=3)
            d.line([(wx + 13, 16), (wx + 13, 36)], fill=beam, width=2)
            d.rectangle([wx - 2, 60, wx + 28, 64], fill=beam)
    return img


def shingles(size, rng, base=(0.55, 0.24, 0.17)):
    img = np.zeros((size, size, 3))
    row = 16
    n = tile_noise(size, 8, rng)
    for r in range(size // row):
        y0 = r * row
        off = (r % 2) * 12
        xs = (np.arange(size) + off) % 24
        tint = 0.75 + rng.random(size // 24 + 2) * 0.4
        idx = ((np.arange(size) + off) // 24) % len(tint)
        shade = tint[idx][None, :] * np.linspace(1.05, 0.7, row)[:, None]
        shade = np.where(xs[None, :] < 2, 0.4, shade) * (0.85 + 0.3 * n[y0:y0 + row])
        img[y0:y0 + row] = colour(base, shade)
    return to_img(img)


def flowers(rng):
    img = blank(96, 64)
    d = ImageDraw.Draw(img)
    col = [(196, 180, 104), (168, 112, 118), (200, 196, 184), (138, 128, 160)][rng.integers(4)]
    for _ in range(9):
        x, y = 48 + rng.normal() * 14, 34 + rng.normal() * 7
        d.line([(x, y), (x, y + 5)], fill=(52, 72, 38, 255), width=1)
        d.ellipse([x - 2, y - 1.5, x + 2, y + 1.5], fill=col + (230,))
    return img


def crop(rng, ripe=False):
    img = blank(96, 64)
    d = ImageDraw.Draw(img)
    for row in range(3):
        for k in range(5):
            x = 16 + k * 16 + row * 8 + rng.normal() * 1.5
            y = 20 + row * 12 + rng.normal() * 1.0
            if ripe:
                d.line([(x, y + 6), (x + rng.normal(), y - 10)], fill=(200, 170, 70, 255), width=2)
                d.ellipse([x - 2, y - 14, x + 2, y - 7], fill=(225, 190, 90, 255))
            else:
                for dx in (-3, 0, 3):
                    d.line([(x, y + 4), (x + dx, y - 4)], fill=(80, 150, 55, 255), width=2)
    return img


def shells(rng):
    img = blank(96, 64)
    d = ImageDraw.Draw(img)
    for _ in range(4):
        x, y = 48 + rng.normal() * 16, 34 + rng.normal() * 8
        d.ellipse([x - 3, y - 2, x + 3, y + 2], fill=(235, 225, 210, 230), outline=(150, 130, 110, 230))
    return img


def wrack(rng):
    """T96: a drift of wrack at the tide line: dark olive and brown weed strands, bladder pods, a pale twig, on a
    damp patch; drawn at 2x and shrunk, so the strands stay fine. Shadows fall right (the sun is upper left)."""
    k = 2
    img = Image.new("RGBA", (96 * k, 64 * k), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    cx, cy = 48 * k, 36 * k
    ang = rng.normal() * 0.3
    ca, sa = np.cos(ang), np.sin(ang)
    for _ in range(3):   # damp, darker sand under the drift
        ex, ey = cx + rng.normal() * 6 * k, cy + rng.normal() * 2 * k
        rx, ry = (14 + rng.random() * 8) * k, (4 + rng.random() * 2) * k
        d.ellipse([ex - rx, ey - ry, ex + rx, ey + ry], fill=(40, 34, 24, 26))
    cols = [(52, 44, 22), (70, 58, 28), (40, 36, 20), (78, 66, 30), (58, 54, 26), (34, 30, 18)]
    strands = []
    for _ in range(30 + int(rng.integers(14))):    # short curled blades matted into one drift
        u0 = rng.normal() * 9 * k
        v0 = rng.normal() * 2.2 * k
        length = (3 + rng.random() * 7) * k
        a = rng.random() * np.pi * 2
        pts, x, y = [], u0, v0
        for i in range(5):
            pts.append((cx + x * ca - y * sa, cy + x * sa + y * ca))
            a += rng.normal() * 0.7
            x += np.cos(a) * length / 5
            y += np.sin(a) * length / 5 * 0.55
        strands.append((pts, cols[rng.integers(len(cols))], int(1 + rng.integers(2)) * k + int(rng.random() < 0.3) * k))
    for pts, col, wd in strands:      # shadow first
        d.line([(x + 1.5 * k, y + 0.5 * k) for x, y in pts], fill=(18, 14, 8, 120), width=wd + k)
    for pts, col, wd in strands:
        g = 0.8 + rng.random() * 0.4
        d.line(pts, fill=tuple(int(c * g) for c in col) + (240,), width=wd, joint="curve")
        x, y = pts[-1]
        if rng.random() < 0.35:       # bladder pods
            r = (0.9 + rng.random() * 0.8) * k
            d.ellipse([x - r, y - r * 0.8, x + r, y + r * 0.8], fill=tuple(int(c * 0.75) for c in col) + (245,))
    if rng.random() < 0.25:           # a bleached twig
        x, y = cx + rng.normal() * 10 * k, cy + rng.normal() * 3 * k
        dx = (6 + rng.random() * 8) * k
        d.line([(x + 1.5 * k, y + 1 * k), (x + dx + 1.5 * k, y + 1 * k + rng.normal() * 2 * k)], fill=(30, 24, 16, 100), width=2 * k)
        d.line([(x, y), (x + dx, y + rng.normal() * 2 * k)], fill=(150, 136, 112, 240), width=int(1.5 * k))
    return img.resize((96, 64), Image.LANCZOS)


def shingle(rng):
    """T96: a scatter of shingle at the tide line: rounded pebbles, greys and browns, lit from the upper left."""
    k = 2
    img = Image.new("RGBA", (96 * k, 64 * k), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    cx, cy = 48 * k, 36 * k
    ang = rng.normal() * 0.3
    stones = []
    for _ in range(22 + int(rng.integers(20))):
        u, v = rng.normal() * 15 * k, rng.normal() * 3.5 * k
        x, y = cx + u * np.cos(ang) - v * np.sin(ang), cy + u * np.sin(ang) + v * np.cos(ang)
        r = (1.0 + rng.random() ** 2 * 2.6) * k
        base = [(128, 124, 116), (110, 102, 92), (146, 138, 124), (96, 92, 88), (132, 118, 98)][rng.integers(5)]
        stones.append((x, y, r, base))
    stones.sort(key=lambda s: s[1])
    for x, y, r, base in stones:
        d.ellipse([x - r + 0.8 * k, y - r * 0.65 + 0.3 * k, x + r + 1.2 * k, y + r * 0.65 + 0.5 * k], fill=(24, 20, 16, 120))
    for x, y, r, base in stones:
        g = 0.8 + rng.random() * 0.35
        d.ellipse([x - r, y - r * 0.65, x + r, y + r * 0.65], fill=tuple(int(c * g) for c in base) + (250,))
        hr = r * 0.45
        d.ellipse([x - r * 0.45 - hr, y - r * 0.3 - hr * 0.6, x - r * 0.45 + hr, y - r * 0.3 + hr * 0.6],
                  fill=tuple(min(255, int(c * g * 1.25)) for c in base) + (200,))
    return img.resize((96, 64), Image.LANCZOS)


def tide():
    """T96: only the tide line's decals; nothing else is overwritten."""
    rng = np.random.default_rng(96)
    for i in range(4):
        save(wrack(rng), "saltmere", "decal_wrack_%d.png" % i)
    for i in range(3):
        save(shingle(rng), "saltmere", "decal_shingle_%d.png" % i)


def saltmere():
    T = "saltmere"
    rng = np.random.default_rng(21)
    save(grass(512, rng), T, "grass.png")
    save(dirt(512, rng), T, "dirt.png")
    save(to_img(stones(512, 22, (0.55, 0.52, 0.48), rng, mortar=2.5, var=0.16)), T, "cobble.png")
    save(sand(512, rng), T, "sand.png")
    save(soil(512, rng), T, "soil.png")
    save(planks(512, rng), T, "planks.png")
    save(water(512, rng), T, "water.png")
    # town wall
    save(to_img(stones(256, 4, (0.55, 0.53, 0.50), rng, mortar=3, var=0.12)), T, "stone_top.png")
    save(to_img(bricks(256, 64, 3, 4, (0.58, 0.56, 0.52), rng, mortar=3, var=0.15)), T, "stone_side.png")
    # houses
    save(shingles(256, rng), T, "roof_top.png")
    save(plaster(rng=rng), T, "plaster_side.png")
    save(plaster(64, 96, rng=rng, door=True), T, "door_side.png")
    # hedges and cliffs
    save(leaves(256, 256, rng), T, "hedge_top.png")
    save(leaves(256, 64, rng, base=(0.12, 0.18, 0.09)), T, "hedge_side.png")
    top = stones(256, 5, (0.48, 0.45, 0.40), rng, mortar=3, var=0.2)
    g = tile_noise(256, 4, rng)
    t = np.clip((g - 0.5) * 3, 0, 1)[..., None]
    save(to_img(top * (1 - t) + np.array([0.26, 0.36, 0.2]) * (0.8 + 0.3 * g[..., None]) * t), T, "rock_top.png")
    save(rock_face(256, 128, rng), T, "rock_side.png")
    save(wood(rng), T, "wood.png")
    # decals: decal_<kind>_<n>.png; maps choose kinds per terrain
    for i in range(3):
        save(tuft(rng), T, "decal_tuft_%d.png" % i)
        save(flowers(rng), T, "decal_flowers_%d.png" % i)
    for i in range(2):
        save(pebbles(rng), T, "decal_pebbles_%d.png" % i)
        save(crop(rng), T, "decal_sprouts_%d.png" % i)
        save(crop(rng, ripe=True), T, "decal_wheat_%d.png" % i)
        save(shells(rng), T, "decal_shells_%d.png" % i)


if __name__ == "__main__":
    import sys
    if sys.argv[1:] == ["tide"]:              # T96: only the tide line's wrack and shingle
        tide()
        print("wrote tiles/saltmere/decal_wrack_0-3.png and decal_shingle_0-2.png")
        sys.exit(0)
    if sys.argv[1:] == ["palisade"]:          # T64c: only the rampart's two textures; nothing else is overwritten
        t, sd = palisade(np.random.default_rng(64))
        save(t, "saltmere", "palisade_top.png")
        save(sd, "saltmere", "palisade_side.png")
        print("wrote tiles/saltmere/palisade_top.png and palisade_side.png")
        sys.exit(0)
    warrens()
    saltmere()
    for theme in ("warrens", "saltmere"):
        print(theme, sorted(os.listdir(os.path.join(ROOT, theme))))
