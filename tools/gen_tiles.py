#!/usr/bin/env python3
"""Generates the placeholder tile textures in tiles/<theme>/.

Every file here is a slot: replace any PNG with hand-painted or bought art of
the same name and size and the game will use it. Re-run this script only to
regenerate the placeholders (it overwrites them):

    python3 tools/gen_tiles.py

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


def field():
    rng = np.random.default_rng(7)
    save(grass(512, rng), "field", "floor.png")
    save(to_img(stones(256, 4, (0.50, 0.50, 0.46), rng, mortar=3, var=0.15)), "field", "wall_top.png")
    side = to_img(bricks(256, 64, 3, 5, (0.55, 0.53, 0.48), rng, mortar=3, irregular=0.6, var=0.25))
    save(side, "field", "wall_side.png")
    extra = np.random.default_rng(77)
    save(moss(side, extra), "field", "wall_side_1.png")
    for i in range(3):
        save(tuft(rng), "field", "decal_tuft_%d.png" % i)
    for i in range(2):
        save(pebbles(rng), "field", "decal_pebbles_%d.png" % i)


if __name__ == "__main__":
    warrens()
    field()
    print("wrote", sorted(os.listdir(os.path.join(ROOT, "warrens"))), sorted(os.listdir(os.path.join(ROOT, "field"))))
