#!/usr/bin/env python3
"""Builds photographic ground, wall and roof textures from CC0 Poly Haven
photos, overwriting the matching placeholders made by gen_tiles.py.

Run gen_tiles.py first (it makes the things that have no photo: water,
hedges, decals, glows), then this:

    python3 tools/gen_tiles.py && python3 tools/fetch_textures.py

Scale: a map tile is about 1.3 m across. Ground textures span "span" tiles
(set per ground in data/maps.gd "ground_span"); wall and roof photos are
scaled so one photo covers 2 tiles (128 px).
"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from polyhaven import photo  # noqa: E402
from gen_tiles import roots  # noqa: E402

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tiles")
PX_PER_TILE = 128


def save(img, theme, name):
    os.makedirs(os.path.join(ROOT, theme), exist_ok=True)
    img.save(os.path.join(ROOT, theme, name), optimize=True)


def level(img, target):
    """Scale brightness so the mean luminance is `target` (0-1); keeps sets consistent."""
    a = np.asarray(img).astype(float) / 255
    lum = (a @ np.array([0.299, 0.587, 0.114])).mean()
    return Image.fromarray(np.clip(a * (target / max(lum, 1e-3)) * 255, 0, 255).astype(np.uint8))


def tint(img, rgb):
    a = np.asarray(img).astype(float) * np.asarray(rgb)[None, None, :]
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def ground(asset, span, target):
    size = int(round(PX_PER_TILE * span))
    return level(photo(asset).resize((size, size), Image.LANCZOS), target)


def tiled(src, w, h, tile=PX_PER_TILE, target=None):
    t = src.resize((tile, tile), Image.LANCZOS)
    if target is not None:
        t = level(t, target)
    out = Image.new("RGB", (w, h))
    for y in range(0, h, tile):
        for x in range(0, w, tile):
            out.paste(t, (x, y))
    return out


def strip(src, w, h):
    """A w x h piece of a photo (for beams, door boards), resized from the photo's middle."""
    s = src.resize((256, 256), Image.LANCZOS)
    return s.crop((0, 0, w, h)) if w <= 256 and h <= 256 else s.resize((w, h))


def facade(w, h, door=False):
    """Half-timbered wall: photo plaster, photo timber, stone footing, windows or a door."""
    plaster = tint(tiled(photo("white_rough_plaster"), w, h, target=0.62), (0.95, 0.88, 0.74))
    timber = level(photo("weathered_brown_planks"), 0.22)
    stone = photo("castle_wall_slates")
    img = plaster.copy()

    def beam(x0, y0, x1, y1, vertical=False):
        piece = timber.resize((256, 256)).rotate(90 if not vertical else 0)
        img.paste(piece.resize((x1 - x0, y1 - y0)), (x0, y0))

    beam(0, 0, w, 7)
    beam(0, int(h * 0.45), w, int(h * 0.45) + 6)
    img.paste(tiled(stone, w, 12, tile=64, target=0.3), (0, h - 12))
    for x in range(0, w, 64):
        beam(x, 0, x + 7, h - 12, vertical=True)
    d = ImageDraw.Draw(img)
    if door:
        boards = level(photo("wood_planks_dirt"), 0.24).resize((128, 128)).crop((0, 0, 28, 58))
        img.paste(boards, (19, h - 12 - 58))
        d.rectangle([15, h - 12 - 62, 51, h - 12 - 58], fill=(52, 36, 24))
        d.rectangle([15, h - 12 - 58, 18, h - 12], fill=(52, 36, 24))
        d.rectangle([47, h - 12 - 58, 50, h - 12], fill=(52, 36, 24))
        d.ellipse([40, h - 40, 44, h - 36], fill=(120, 105, 70))
    else:
        for x in range(0, w, 128):
            wx = x + 20
            d.rectangle([wx - 3, 14, wx + 29, 40], fill=(48, 34, 22))
            glass = Image.new("RGB", (26, 20), (34, 40, 44))
            g = ImageDraw.Draw(glass)
            g.line([(0, 0), (26, 20)], fill=(52, 60, 64), width=6)      # dull reflection
            img.paste(glass, (wx, 17))
            d.line([(wx + 13, 17), (wx + 13, 37)], fill=(48, 34, 22), width=2)
            d.line([(wx, 27), (wx + 26, 27)], fill=(48, 34, 22), width=2)
            d.rectangle([wx - 4, 40, wx + 30, 43], fill=(70, 62, 55))
    # soot and rain streaks
    a = np.asarray(img).astype(float)
    rng = np.random.default_rng(3)
    n = np.convolve(np.tile(rng.random(w), 3), np.ones(9) / 9, mode="same")[w:2 * w]   # soft, wraps
    streak = np.clip((n - 0.45) * 3, 0, 1)[None, :].repeat(h, 0) * np.linspace(0.05, 0.3, h)[:, None]
    grime = np.linspace(0.92, 0.7, h)[:, None]
    a *= (grime * (1 - streak * 0.5))[..., None]
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def saltmere():
    T = "saltmere"
    save(tint(ground("forrest_ground_01", 3, 0.40), (0.86, 1.1, 0.74)), T, "grass.png")
    save(ground("brown_mud_dry", 3, 0.36), T, "dirt.png")
    save(ground("cobblestone_floor_04", 2.5, 0.40), T, "cobble.png")
    save(ground("coast_sand_01", 3, 0.52), T, "sand.png")
    save(ground("farm_soil", 3, 0.24), T, "soil.png")
    save(ground("weathered_planks", 2, 0.34), T, "planks.png")
    wall = photo("castle_wall_slates")
    save(tiled(wall, 256, 64, target=0.42), T, "stone_side.png")
    save(tiled(wall, 256, 256, target=0.46), T, "stone_top.png")
    save(tiled(photo("grey_roof_tiles"), 256, 256, target=0.30), T, "roof_top.png")
    save(facade(256, 96), T, "plaster_side.png")
    save(facade(64, 96, door=True), T, "door_side.png")
    save(tiled(photo("rock_face_03"), 256, 128, target=0.36), T, "rock_side.png")
    save(tint(tiled(photo("aerial_grass_rock"), 256, 256, target=0.36), (0.85, 0.88, 0.72)), T, "rock_top.png")
    save(level(photo("wood_planks_dirt").resize((256, 256)).crop((0, 0, 64, 256)), 0.28), T, "wood.png")


def warrens():
    T = "warrens"
    save(ground("monastery_stone_floor", 3, 0.34), T, "floor.png")
    side = tiled(photo("rock_wall_07"), 256, 64, target=0.34)
    save(side, T, "wall_side.png")
    save(roots(side, np.random.default_rng(111)), T, "wall_side_1.png")
    save(tiled(photo("stacked_stone_wall"), 256, 256, target=0.3), T, "wall_top.png")
    save(level(photo("wood_planks_dirt").resize((256, 256)).crop((0, 0, 64, 256)), 0.24), T, "wood.png")


if __name__ == "__main__":
    saltmere()
    warrens()
    print("photo textures written")
