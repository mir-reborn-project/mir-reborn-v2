#!/usr/bin/env python3
"""Generates placeholder item icons into items/<item_id>.png (64x64).

Like the tiles, each file is a slot: replace it with real icon art of the same
name. Item ids must match data/items.gd. Re-run to regenerate (overwrites):

    python3 tools/gen_items.py
"""
import os
from PIL import Image, ImageDraw, ImageFilter

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "items")
S = 64
OUTLINE = (20, 14, 10, 255)


def canvas():
    return Image.new("RGBA", (S * 4, S * 4), (0, 0, 0, 0))   # draw at 4x, downsample


def finish(img, name):
    img = img.resize((S, S), Image.LANCZOS)
    shadow = Image.new("RGBA", img.size, (0, 0, 0, 0))
    shadow.putalpha(img.getchannel("A").point(lambda v: v * 0.6))
    shadow = shadow.filter(ImageFilter.GaussianBlur(1.2))
    out = Image.new("RGBA", img.size, (0, 0, 0, 0))
    out.alpha_composite(shadow, (1, 2))
    out.alpha_composite(img)
    os.makedirs(OUT, exist_ok=True)
    out.save(os.path.join(OUT, name + ".png"), optimize=True)


def shade(c, k):
    return tuple(max(0, min(255, int(v * k))) for v in c[:3]) + (255,)


def sword(name, blade, hilt, guard, length=1.0, curve=0.0, glow=None):
    img = canvas()
    d = ImageDraw.Draw(img)
    # diagonal: hilt bottom-left, tip top-right (in 256 space)
    L = 150 * length
    bx, by = 88, 168
    tip = (bx + L * 0.72, by - L * 0.72)
    w = 24
    perp = (0.707 * w, 0.707 * w)
    mid = ((bx + tip[0]) / 2 + curve * 20, (by + tip[1]) / 2 + curve * 20)
    poly = [(bx - perp[0], by - perp[1]), (mid[0] - perp[0], mid[1] - perp[1]), tip,
            (mid[0] + perp[0], mid[1] + perp[1]), (bx + perp[0], by + perp[1])]
    if glow:
        g = Image.new("RGBA", img.size, (0, 0, 0, 0))
        ImageDraw.Draw(g).polygon(poly, fill=glow + (200,))
        img.alpha_composite(g.filter(ImageFilter.GaussianBlur(14)))
        d = ImageDraw.Draw(img)
    d.polygon(poly, fill=blade + (255,), outline=OUTLINE, width=6)
    d.line([(bx, by), tip], fill=shade(blade, 1.25), width=4)                      # fuller highlight
    # crossguard, perpendicular to the blade
    d.line([(bx - 36, by - 36), (bx + 36, by + 36)], fill=OUTLINE, width=28)
    d.line([(bx - 32, by - 32), (bx + 32, by + 32)], fill=guard + (255,), width=16)
    d.line([(bx, by), (bx - 42, by + 42)], fill=OUTLINE, width=24)                 # grip
    d.line([(bx, by), (bx - 40, by + 40)], fill=hilt + (255,), width=14)
    d.ellipse([bx - 58, by + 34, bx - 34, by + 58], fill=guard + (255,), outline=OUTLINE, width=5)
    finish(img, name)


def vest(name, body, trim, studs=False, glow=None):
    img = canvas()
    d = ImageDraw.Draw(img)
    pts = [(70, 50), (102, 40), (128, 70), (154, 40), (186, 50), (214, 92), (190, 112),
           (184, 214), (72, 214), (66, 112), (42, 92)]
    if glow:
        g = Image.new("RGBA", img.size, (0, 0, 0, 0))
        ImageDraw.Draw(g).polygon(pts, fill=glow + (220,))
        img.alpha_composite(g.filter(ImageFilter.GaussianBlur(16)))
        d = ImageDraw.Draw(img)
    d.polygon(pts, fill=body + (255,), outline=OUTLINE, width=7)
    d.line([(128, 70), (128, 210)], fill=shade(trim, 0.8), width=8)
    d.line([(72, 196), (184, 196)], fill=trim + (255,), width=12)
    d.line([(102, 40), (128, 70), (154, 40)], fill=trim + (255,), width=10)
    if studs:
        for y in range(100, 190, 26):
            for x in (96, 160):
                d.ellipse([x - 7, y - 7, x + 7, y + 7], fill=(200, 200, 190, 255), outline=OUTLINE, width=3)
    finish(img, name)


def ring(name, band, gem, glow=None):
    img = canvas()
    d = ImageDraw.Draw(img)
    if glow:
        g = Image.new("RGBA", img.size, (0, 0, 0, 0))
        ImageDraw.Draw(g).ellipse([62, 92, 194, 218], outline=glow + (230,), width=40)
        img.alpha_composite(g.filter(ImageFilter.GaussianBlur(18)))
        d = ImageDraw.Draw(img)
    d.ellipse([62, 92, 194, 218], outline=OUTLINE, width=34)
    d.ellipse([66, 96, 190, 214], outline=band + (255,), width=22)
    d.ellipse([74, 104, 182, 206], outline=shade(band, 1.3), width=5)
    if gem:
        d.polygon([(128, 46), (164, 82), (128, 118), (92, 82)], fill=gem + (255,), outline=OUTLINE, width=6)
        d.polygon([(128, 56), (148, 78), (128, 82), (108, 78)], fill=shade(gem, 1.5))
    finish(img, name)


def potion(name):
    img = canvas()
    d = ImageDraw.Draw(img)
    d.rectangle([108, 36, 148, 80], fill=(150, 120, 90, 255), outline=OUTLINE, width=6)
    d.ellipse([56, 74, 200, 222], fill=(190, 30, 40, 255), outline=OUTLINE, width=7)
    d.ellipse([78, 96, 128, 140], fill=(255, 140, 140, 200))
    d.rectangle([100, 26, 156, 44], fill=(110, 80, 50, 255), outline=OUTLINE, width=5)
    finish(img, name)


def gold(name):
    img = canvas()
    d = ImageDraw.Draw(img)
    coins = [(80, 170), (128, 180), (176, 168), (104, 140), (152, 142), (128, 110)]
    for x, y in coins:
        d.ellipse([x - 38, y - 22, x + 38, y + 22], fill=(150, 105, 20, 255), outline=OUTLINE, width=6)
        d.ellipse([x - 34, y - 26, x + 34, y + 14], fill=(235, 190, 60, 255), outline=OUTLINE, width=5)
        d.ellipse([x - 18, y - 18, x + 6, y - 4], fill=(255, 235, 150, 255))
    finish(img, name)


STEEL = (190, 195, 200)
if __name__ == "__main__":
    sword("rusty_sword", (150, 110, 80), (90, 60, 40), (110, 90, 70), length=0.85)
    sword("bronze_blade", (205, 150, 80), (80, 50, 30), (170, 120, 60))
    sword("ashwood_sabre", (200, 205, 215), (120, 95, 70), (90, 90, 100), length=1.05, curve=0.8)
    sword("dens_fang", (240, 225, 200), (110, 40, 25), (200, 90, 40), length=1.15, glow=(255, 120, 40))
    vest("padded_tunic", (150, 130, 100), (110, 90, 70))
    vest("studded_leather", (120, 80, 50), (80, 55, 35), studs=True)
    vest("emberhide_vest", (170, 60, 35), (230, 150, 60), studs=True, glow=(255, 110, 40))
    ring("copper_band", (190, 110, 60), None)
    ring("mending_ring", (200, 200, 205), (80, 210, 120))
    ring("cinder_ring", (60, 50, 50), (255, 120, 30), glow=(255, 110, 30))
    potion("potion")
    gold("gold")
    print("wrote", sorted(os.listdir(OUT)))
