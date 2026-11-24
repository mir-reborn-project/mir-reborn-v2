#!/usr/bin/env python3
"""Builds photographic ground, wall and roof textures from CC0 Poly Haven
photos, overwriting the matching placeholders made by gen_tiles.py.

Run gen_tiles.py first (it makes the things that have no photo: water,
hedges, decals, glows), then this:

    python3 tools/gen_tiles.py && python3 tools/fetch_textures.py

Scale: a map tile's edge is TILE_EDGE_M = 1.05 m (48 px at 64.5 px/m, turned
45 degrees). Saltmere's ground photos go in at their real width over that
(data/maps.gd "ground_span" matches); wall and roof photos are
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
TILE_EDGE_M = 1.05
GROUND_LAYER_PX = 384   # main.gd: the splat Texture2DArray's layer size
# Props.SUN's ground direction in the texture's axes (u = grid x, v = grid y, image y down):
# shadows fall to grid (0.19, -1), so the light comes from (-0.19, +1), 45 degrees up.
_LH = np.array([-0.186, 0.983]) * np.cos(np.radians(45))
LIGHT = np.array([_LH[0], _LH[1], np.sin(np.radians(45))])


def save(img, theme, name):
    os.makedirs(os.path.join(ROOT, theme), exist_ok=True)
    img.save(os.path.join(ROOT, theme, name), optimize=True)


def level(img, target):
    """Scale brightness so the mean luminance is `target` (0-1); keeps sets consistent."""
    a = np.asarray(img).astype(float) / 255
    lum = (a @ np.array([0.299, 0.587, 0.114])).mean()
    return Image.fromarray(np.clip(a * (target / max(lum, 1e-3)) * 255, 0, 255).astype(np.uint8))


def lit_ground(asset, target, rgb=None):
    """True-size ground photo with the sun baked into its relief: colour x AO x (0.55 + 0.6 max(0, n.L)),
    levelled to `target`, lightly sharpened, saved at GROUND_LAYER_PX."""
    n = np.asarray(photo(asset, kind="nor_gl")).astype(float) / 255 * 2 - 1
    nx, ny, nz = n[..., 0], -n[..., 1], n[..., 2]     # nor_gl's green points up the image; v points down
    ndl = np.maximum(0, nx * LIGHT[0] + ny * LIGHT[1] + nz * LIGHT[2]) / np.maximum(1e-3, np.sqrt(nx**2 + ny**2 + nz**2))
    ao = np.asarray(photo(asset, kind="AO")).astype(float) / 255
    col = np.asarray(photo(asset)).astype(float) / 255
    if rgb is not None:
        col = col * np.asarray(rgb)[None, None, :]
    lit = col * ao[..., None] * (0.55 + 0.6 * ndl)[..., None]
    img = Image.fromarray(np.clip(lit * 255, 0, 255).astype(np.uint8))
    img = img.resize((GROUND_LAYER_PX, GROUND_LAYER_PX), Image.LANCZOS)
    img = level(img, target)
    return img.filter(ImageFilter.UnsharpMask(radius=1, percent=50, threshold=0))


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
    # real widths: forrest_ground_01 2.0 m, brown_mud_dry 1.3, cobblestone_floor_04 1.5, farm_soil 2.0,
    # weathered_planks 2.0 (span = width / TILE_EDGE_M: 1.9, 1.24, 1.43, 1.9, 1.9)
    save(lit_ground("forrest_ground_01", 0.40, (0.86, 1.1, 0.74)), T, "grass.png")
    save(lit_ground("brown_mud_dry", 0.36), T, "dirt.png")
    save(lit_ground("cobblestone_floor_04", 0.40), T, "cobble.png")
    save(ground("coast_sand_01", 3, 0.52), T, "sand.png")
    save(lit_ground("farm_soil", 0.24), T, "soil.png")
    save(lit_ground("weathered_planks", 0.34), T, "planks.png")
    wall = photo("castle_wall_slates")
    save(tiled(wall, 256, 64, target=0.42), T, "stone_side.png")
    save(tiled(wall, 256, 256, target=0.46), T, "stone_top.png")
    save(tiled(photo("grey_roof_tiles"), 256, 256, target=0.30), T, "roof_top.png")
    save(facade(256, 96), T, "plaster_side.png")
    save(facade(64, 96, door=True), T, "door_side.png")
    save(tiled(photo("rock_face_03"), 256, 128, target=0.36), T, "rock_side.png")
    save(tint(tiled(photo("aerial_grass_rock"), 256, 256, target=0.36), (0.85, 0.88, 0.72)), T, "rock_top.png")
    save(level(photo("wood_planks_dirt").resize((256, 256)).crop((0, 0, 64, 256)), 0.28), T, "wood.png")


def province():
    """T67: the province's four new grounds (heath, mud, scree, burnt earth), real size like the town's.
    Poly Haven sparse_grass (tinted towards heather and bracken), brown_mud_02, brown_mud_rocks_01 and
    burned_ground_01 are each about 2 m across (maps.gd "ground_span" 1.9)."""
    T = "saltmere"
    for asset, name, target, rgb in (("sparse_grass", "heath", 0.30, (1.12, 0.86, 0.9)),
                                     ("brown_mud_02", "mud", 0.22, (0.8, 0.85, 0.8)),
                                     ("brown_mud_rocks_01", "scree", 0.32, (0.95, 0.95, 1.0)),
                                     ("burned_ground_01", "burnt", 0.20, None)):
        try:
            img = lit_ground(asset, target, rgb)
        except Exception:     # no normal or AO map: the plain photo
            img = ground(asset, 1.9, target).resize((GROUND_LAYER_PX, GROUND_LAYER_PX), Image.LANCZOS)
            if rgb:
                img = tint(img, rgb)
        save(img, T, name + ".png")
    # the barrow moor: grass killed back by frost (the 12th ground)
    save(lit_ground("forrest_ground_01", 0.46, (0.85, 1.0, 1.05)), T, "frostgrass.png")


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
    province()
    warrens()
    print("photo textures written")
