#!/usr/bin/env python3
"""Generates placeholder prop sprites into tiles/<theme>/prop_<name>_<n>.png.

Props stand on one map tile; each image is drawn so the point where it touches
the ground is at the bottom centre (main.gd lines that point up with the tile
centre). Replace any PNG with real art of the same name and the game uses it;
keep the ground point at the bottom centre. Re-run to regenerate (overwrites):

    python3 tools/gen_props.py

cave_mouth.png is different: it is stretched over a cliff face (2 tiles wide),
so it fills the whole image edge to edge.
"""
import math
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tiles")
K = 3          # supersampling factor
INK = (28, 22, 16, 255)


def new(w, h):
    return Image.new("RGBA", (w * K, h * K), (0, 0, 0, 0))


def done(img, theme, name):
    w, h = img.width // K, img.height // K
    img = img.resize((w, h), Image.LANCZOS)
    os.makedirs(os.path.join(ROOT, theme), exist_ok=True)
    img.save(os.path.join(ROOT, theme, name + ".png"), optimize=True)


def sc(pts):
    return [(x * K, y * K) for x, y in pts]


def ell(d, cx, cy, rx, ry, fill, outline=INK, width=2):
    d.ellipse([(cx - rx) * K, (cy - ry) * K, (cx + rx) * K, (cy + ry) * K], fill=fill,
              outline=outline, width=width * K if outline else 0)


def shade(c, k):
    return tuple(max(0, min(255, int(v * k))) for v in c[:3]) + (c[3] if len(c) > 3 else 255,)


def ground_shadow(img, cx, cy, rx, ry, a=90):
    sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).ellipse([(cx - rx) * K, (cy - ry) * K, (cx + rx) * K, (cy + ry) * K], fill=(0, 0, 0, a))
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(4 * K)))


# ------------------------------------------------------------------ nature

def tree(rng, kind="leafy"):
    W, H = 170, 230
    img = new(W, H)
    cx, gy = W // 2, H - 14
    ground_shadow(img, cx, gy, 48, 16)
    d = ImageDraw.Draw(img)
    trunk = (96, 66, 42, 255)
    d.polygon(sc([(cx - 9, gy), (cx - 6, gy - 80), (cx + 6, gy - 80), (cx + 10, gy)]), fill=trunk, outline=INK)
    d.polygon(sc([(cx - 9, gy), (cx - 18, gy + 3), (cx - 4, gy - 4)]), fill=trunk)
    if kind == "pine":
        base = np.array([40, 92, 60])
        for i, (y, w) in enumerate([(gy - 40, 62), (gy - 85, 50), (gy - 125, 38), (gy - 160, 24)]):
            col = tuple(int(v) for v in base * (0.8 + 0.12 * i)) + (255,)
            d.polygon(sc([(cx - w, y), (cx, y - 70), (cx + w, y)]), fill=col, outline=INK)
            d.polygon(sc([(cx - w + 6, y - 3), (cx, y - 64), (cx - 6, y - 3)]), fill=shade(col, 1.18))
        return img
    base = np.array([62, 112, 48]) * (0.85 + rng.random() * 0.3)
    blobs = []
    for _ in range(14):
        a = rng.random() * math.tau
        r = rng.random() * 40
        blobs.append((cx + math.cos(a) * r * 1.2, gy - 130 + math.sin(a) * r * 0.8, 24 + rng.random() * 16))
    blobs.sort(key=lambda b: b[1])
    for x, y, r in blobs:
        ell(d, x, y + 4, r, r * 0.9, tuple(int(v * 0.55) for v in base) + (255,), None)
    for x, y, r in blobs:
        ell(d, x, y, r, r * 0.88, tuple(int(v) for v in base) + (255,), INK, 2)
        ell(d, x - r * 0.3, y - r * 0.3, r * 0.45, r * 0.35, tuple(int(min(255, v * 1.3)) for v in base) + (255,), None)
    return img


def bush(rng):
    W, H = 100, 80
    img = new(W, H)
    cx, gy = W // 2, H - 10
    ground_shadow(img, cx, gy, 34, 10)
    d = ImageDraw.Draw(img)
    base = np.array([58, 105, 45]) * (0.85 + rng.random() * 0.3)
    for _ in range(7):
        x, y, r = cx + rng.normal() * 14, gy - 22 + rng.normal() * 6, 14 + rng.random() * 8
        ell(d, x, y, r, r * 0.85, tuple(int(v) for v in base) + (255,), INK, 2)
        ell(d, x - 4, y - 4, r * 0.4, r * 0.3, tuple(int(min(255, v * 1.3)) for v in base) + (255,), None)
    if rng.random() < 0.5:
        for _ in range(6):
            ell(d, cx + rng.normal() * 16, gy - 24 + rng.normal() * 8, 2.5, 2.5, (200, 40, 60, 255), None)
    return img


def haystack(rng):
    W, H = 110, 90
    img = new(W, H)
    cx, gy = W // 2, H - 12
    ground_shadow(img, cx, gy, 44, 12)
    d = ImageDraw.Draw(img)
    hay = (214, 176, 84, 255)
    d.pieslice([(cx - 46) * K, (gy - 70) * K, (cx + 46) * K, (gy + 30) * K], 180, 360, fill=hay, outline=INK, width=2 * K)
    d.rectangle([(cx - 46) * K, (gy - 20) * K, (cx + 46) * K, gy * K], fill=hay)
    d.line(sc([(cx - 46, gy), (cx + 46, gy)]), fill=INK, width=2 * K)
    for _ in range(40):
        x = cx + rng.normal() * 22
        y = gy - 10 - rng.random() * 45
        d.line(sc([(x, y), (x + rng.normal() * 4, y + 6)]), fill=(160, 125, 50, 255), width=K)
    return img


def scarecrow(rng):
    W, H = 80, 130
    img = new(W, H)
    cx, gy = W // 2, H - 8
    ground_shadow(img, cx, gy, 16, 5)
    d = ImageDraw.Draw(img)
    pole = (110, 80, 50, 255)
    d.line(sc([(cx, gy), (cx, gy - 100)]), fill=INK, width=7 * K)
    d.line(sc([(cx, gy), (cx, gy - 100)]), fill=pole, width=4 * K)
    d.line(sc([(cx - 30, gy - 75), (cx + 30, gy - 75)]), fill=INK, width=7 * K)
    d.line(sc([(cx - 30, gy - 75), (cx + 30, gy - 75)]), fill=pole, width=4 * K)
    d.polygon(sc([(cx - 22, gy - 80), (cx + 22, gy - 80), (cx + 16, gy - 42), (cx - 16, gy - 42)]), fill=(150, 60, 50, 255), outline=INK)
    ell(d, cx, gy - 92, 11, 12, (220, 190, 120, 255))
    d.polygon(sc([(cx - 20, gy - 98), (cx + 20, gy - 98), (cx + 9, gy - 104), (cx, gy - 118), (cx - 9, gy - 104)]), fill=(120, 95, 50, 255), outline=INK)
    return img


# ------------------------------------------------------------------ town

def well(rng):
    W, H = 120, 150
    img = new(W, H)
    cx, gy = W // 2, H - 16
    ground_shadow(img, cx, gy, 44, 14)
    d = ImageDraw.Draw(img)
    stone = (150, 145, 135, 255)
    d.rectangle([(cx - 38) * K, (gy - 34) * K, (cx + 38) * K, gy * K], fill=stone)
    ell(d, cx, gy, 38, 13, stone)
    d.rectangle([(cx - 38) * K, (gy - 34) * K, (cx + 38) * K, gy * K], fill=stone)
    for row in range(3):
        for k in range(6):
            x = cx - 38 + k * 13 + (row % 2) * 6
            d.rectangle([x * K, (gy - 32 + row * 11) * K, (x + 11) * K, (gy - 23 + row * 11) * K], outline=shade(stone, 0.6), width=K)
    ell(d, cx, gy - 34, 38, 13, shade(stone, 1.1))
    ell(d, cx, gy - 34, 30, 9, (25, 40, 50, 255), None)
    wood = (110, 75, 45, 255)
    for x in (cx - 32, cx + 32):
        d.rectangle([(x - 3) * K, (gy - 100) * K, (x + 3) * K, (gy - 34) * K], fill=wood, outline=INK, width=K)
    d.polygon(sc([(cx - 46, gy - 96), (cx, gy - 128), (cx + 46, gy - 96), (cx, gy - 106)]), fill=(140, 60, 45, 255), outline=INK)
    d.line(sc([(cx, gy - 100), (cx, gy - 60)]), fill=(80, 70, 60, 255), width=K)
    d.rectangle([(cx - 7) * K, (gy - 62) * K, (cx + 7) * K, (gy - 50) * K], fill=wood, outline=INK, width=K)
    return img


def lamppost(rng):
    W, H = 50, 150
    img = new(W, H)
    cx, gy = W // 2, H - 6
    ground_shadow(img, cx, gy, 10, 4)
    d = ImageDraw.Draw(img)
    iron = (45, 42, 40, 255)
    d.rectangle([(cx - 3) * K, (gy - 110) * K, (cx + 3) * K, gy * K], fill=iron)
    d.rectangle([(cx - 7) * K, (gy - 8) * K, (cx + 7) * K, gy * K], fill=iron)
    d.polygon(sc([(cx - 11, gy - 112), (cx + 11, gy - 112), (cx + 8, gy - 138), (cx - 8, gy - 138)]), fill=(255, 210, 120, 255), outline=iron)
    d.line(sc([(cx, gy - 112), (cx, gy - 138)]), fill=iron, width=2 * K)
    d.polygon(sc([(cx - 13, gy - 138), (cx + 13, gy - 138), (cx, gy - 148)]), fill=iron)
    return img


def stall(rng, awning):
    W, H = 150, 140
    img = new(W, H)
    cx, gy = W // 2, H - 14
    ground_shadow(img, cx, gy, 58, 16)
    d = ImageDraw.Draw(img)
    wood = (125, 85, 50, 255)
    d.polygon(sc([(cx - 56, gy - 34), (cx + 56, gy - 34), (cx + 56, gy), (cx - 56, gy)]), fill=wood, outline=INK)
    for k in range(4):
        x = cx - 50 + k * 26
        col = [(200, 60, 50), (230, 180, 60), (120, 170, 70), (180, 120, 200)][int(rng.integers(4))]
        for j in range(3):
            ell(d, x + 6 + j * 6, gy - 38 - (j % 2) * 3, 5, 4, col + (255,), INK, 1)
    for x in (cx - 54, cx + 54):
        d.rectangle([(x - 3) * K, (gy - 100) * K, (x + 3) * K, (gy - 30) * K], fill=wood, outline=INK, width=K)
    stripes = 8
    for k in range(stripes):
        x0 = cx - 64 + k * 128 / stripes
        col = awning if k % 2 == 0 else (240, 235, 220)
        d.polygon(sc([(x0, gy - 106), (x0 + 128 / stripes, gy - 106), (x0 + 128 / stripes + 4, gy - 84), (x0 + 4, gy - 84)]), fill=col + (255,))
    d.polygon(sc([(cx - 64, gy - 106), (cx + 64, gy - 106), (cx + 68, gy - 84), (cx - 60, gy - 84)]), outline=INK)
    return img


def barrel(rng):
    W, H = 50, 64
    img = new(W, H)
    cx, gy = W // 2, H - 8
    ground_shadow(img, cx, gy, 18, 6)
    d = ImageDraw.Draw(img)
    wood = (130, 85, 48, 255)
    d.rounded_rectangle([(cx - 16) * K, (gy - 44) * K, (cx + 16) * K, gy * K], radius=8 * K, fill=wood, outline=INK, width=2 * K)
    for y in (gy - 36, gy - 10):
        d.line(sc([(cx - 16, y), (cx + 16, y)]), fill=(60, 55, 50, 255), width=3 * K)
    ell(d, cx, gy - 44, 15, 5, shade(wood, 0.8))
    return img


def crates(rng):
    W, H = 90, 90
    img = new(W, H)
    cx, gy = W // 2, H - 10
    ground_shadow(img, cx, gy, 36, 10)
    d = ImageDraw.Draw(img)
    wood = (165, 120, 70, 255)

    def box(x, y, s):
        d.rectangle([(x - s) * K, (y - 2 * s) * K, (x + s) * K, y * K], fill=wood, outline=INK, width=2 * K)
        d.line(sc([(x - s, y - 2 * s), (x + s, y)]), fill=shade(wood, 0.7), width=2 * K)
        d.line(sc([(x - s, y), (x + s, y - 2 * s)]), fill=shade(wood, 0.7), width=2 * K)
    box(cx - 16, gy, 16)
    box(cx + 17, gy, 15)
    box(cx - 2, gy - 32, 14)
    return img


def ship(rng):
    W, H = 360, 300
    img = new(W, H)
    cx, wl = W // 2, H - 40          # waterline
    d = ImageDraw.Draw(img)
    hull = (96, 62, 38, 255)
    # hull seen at an angle: long diagonal shape
    pts = [(cx - 150, wl - 70), (cx + 120, wl - 4), (cx + 160, wl - 26), (cx + 120, wl + 18), (cx - 140, wl - 34)]
    d.polygon(sc(pts), fill=hull, outline=INK)
    for k in range(1, 4):
        d.line(sc([(cx - 148 + k * 3, wl - 70 + k * 10), (cx + 125, wl - 4 + k * 7)]), fill=shade(hull, 0.7), width=2 * K)
    d.polygon(sc([(cx - 150, wl - 70), (cx + 120, wl - 4), (cx + 160, wl - 26), (cx - 110, wl - 86)]), fill=(150, 110, 70, 255), outline=INK)
    mast = (90, 60, 40, 255)
    for mx, my, hgt in [(cx - 50, wl - 60, 200), (cx + 50, wl - 36, 170)]:
        d.rectangle([(mx - 4) * K, (my - hgt) * K, (mx + 4) * K, my * K], fill=mast, outline=INK, width=K)
        d.line(sc([(mx - 44, my - hgt + 30), (mx + 44, my - hgt + 46)]), fill=mast, width=4 * K)
        sail = [(mx - 40, my - hgt + 32), (mx + 40, my - hgt + 46), (mx + 46, my - 50), (mx - 36, my - 64)]
        d.polygon(sc(sail), fill=(236, 228, 205, 255), outline=INK)
        d.line(sc([(mx, my - hgt + 40), (mx + 4, my - 58)]), fill=(200, 190, 165, 255), width=2 * K)
        d.line(sc([(mx, my - hgt), (cx + 158, wl - 28)]), fill=(60, 50, 40, 255), width=K)
    d.polygon(sc([(cx + 10, wl - 50 - 170), (cx + 10, wl - 50 - 150), (cx + 40, wl - 50 - 160)]), fill=(170, 40, 40, 255))
    # waterline foam
    d.line(sc([(cx - 140, wl - 32), (cx + 120, wl + 20)]), fill=(220, 235, 240, 200), width=3 * K)
    return img


def cave_mouth(rng):
    """Mapped onto a cliff face 2 tiles wide; fills the whole image."""
    W, H = 128, 96
    img = Image.new("RGBA", (W * K, H * K), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    arch = []
    for i in range(21):
        a = math.pi * i / 20
        r = 1 + rng.normal() * 0.05
        arch.append((W / 2 - math.cos(a) * 46 * r, H - math.sin(a) * 78 * r))
    rim = [(x + (x - W / 2) * 0.18, y - (H - y) * 0.12) for x, y in arch]
    d.polygon(sc(rim), fill=(70, 62, 55, 255))
    d.polygon(sc(arch), fill=(8, 6, 6, 255))
    inner = [(W / 2 + (x - W / 2) * 0.7, H - (H - y) * 0.75) for x, y in arch]
    glow = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(glow).polygon(sc(inner), fill=(150, 60, 20, 120))
    img.alpha_composite(glow.filter(ImageFilter.GaussianBlur(10 * K)))
    for x, y in arch[2:-2:3]:
        d.polygon(sc([(x - 4, y + 2), (x + 4, y + 2), (x + rng.normal() * 2, y + 12 + rng.random() * 8)]), fill=(60, 54, 48, 255))
    return img


if __name__ == "__main__":
    T = "saltmere"
    rng = np.random.default_rng(5)
    for i in range(3):
        done(tree(rng), T, "prop_tree_%d" % i)
    for i in range(2):
        done(tree(rng, "pine"), T, "prop_pine_%d" % i)
        done(bush(rng), T, "prop_bush_%d" % i)
        done(haystack(rng), T, "prop_haystack_%d" % i)
    done(scarecrow(rng), T, "prop_scarecrow_0")
    done(well(rng), T, "prop_well_0")
    done(lamppost(rng), T, "prop_lamppost_0")
    done(stall(rng, (190, 50, 45)), T, "prop_stall_0")
    done(stall(rng, (50, 90, 170)), T, "prop_stall_1")
    done(barrel(rng), T, "prop_barrel_0")
    done(crates(rng), T, "prop_crates_0")
    done(ship(rng), T, "prop_ship_0")
    done(cave_mouth(rng), T, "cave_mouth")
    print("wrote", sorted(f for f in os.listdir(os.path.join(ROOT, T)) if f.startswith(("prop_", "cave")) and f.endswith(".png")))
