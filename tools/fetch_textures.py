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


def lit_ground(asset, target, rgb=None, light=LIGHT, grey=0.0):
    """True-size ground photo with the sun baked into its relief: colour x AO x (0.55 + 0.6 max(0, n.L)),
    levelled to `target`, lightly sharpened, saved at GROUND_LAYER_PX. (T136: `light` from above in the dungeons, the
    torches' soft light; `grey` 0-1 drains the photo's colour before `rgb` tints it.)"""
    n = np.asarray(photo(asset, kind="nor_gl")).astype(float) / 255 * 2 - 1
    nx, ny, nz = n[..., 0], -n[..., 1], n[..., 2]     # nor_gl's green points up the image; v points down
    ndl = np.maximum(0, nx * light[0] + ny * light[1] + nz * light[2]) / np.maximum(1e-3, np.sqrt(nx**2 + ny**2 + nz**2))
    ao = np.asarray(photo(asset, kind="AO")).astype(float) / 255
    col = np.asarray(photo(asset)).astype(float) / 255
    if grey:
        col = col * (1 - grey) + (col @ np.array([0.299, 0.587, 0.114]))[..., None] * grey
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


def dull(img, k, rgb=(1.0, 1.0, 1.0)):
    """T164, T188: saturation drawn toward the pixel's own luminance (k of it left), then tinted."""
    a = np.asarray(img).astype(float)
    lum = (a @ np.array([0.299, 0.587, 0.114]))[..., None]
    return Image.fromarray(np.clip((lum + (a - lum) * k) * np.asarray(rgb) + 0.5, 0, 255).astype(np.uint8))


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


DIRT = (0.75, (0.95, 0.965, 0.935))      # T188: brown_mud_dry is orange clay; toward the grass's own soil, a third of the way back (owner: "a little warmer")


def saltmere():
    T = "saltmere"
    # real widths: forrest_ground_01 2.0 m, brown_mud_dry 1.3, cobblestone_floor_04 1.5, farm_soil 2.0,
    # weathered_planks 2.0 (span = width / TILE_EDGE_M: 1.9, 1.24, 1.43, 1.9, 1.9)
    # (T188: the four grades T164 and T188 made in place are here too, so a rebuild keeps them)
    save(dull(lit_ground("forrest_ground_01", 0.40, (0.86, 1.1, 0.74)), 0.63), T, "grass.png")
    save(dull(lit_ground("brown_mud_dry", 0.36), *DIRT), T, "dirt.png")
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
    # (rock_side, rock_top: crag_faces(), T107)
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
        if name == "heath":
            img = dull(img, 0.50)
        save(img, T, name + ".png")
    # the barrow moor: grass killed back by frost (the 12th ground)
    save(dull(lit_ground("forrest_ground_01", 0.46, (0.85, 1.0, 1.05)), 0.68), T, "frostgrass.png")


def warrens():
    T = "warrens"
    save(ground("monastery_stone_floor", 3, 0.34), T, "floor.png")
    # (wall_side, wall_side_1, wall_top: warrens_walls(), T107)
    save(level(photo("wood_planks_dirt").resize((256, 256)).crop((0, 0, 64, 256)), 0.24), T, "wood.png")


# T136 (owner: "Each floor its own look"): each of the seven floors its own ground, CC0 Poly Haven photos at their real
# width (gen_dungeon.py LOOKS sets "ground_span" = width / TILE_EDGE_M), lit from above as the torches light it (no sun
# underground), greyed and tinted toward the floor's look. (theme, ground name, asset, mean luminance, grey, tint)
FLOOR_PHOTOS = (
    ("warrens", "earth", "dirt", 0.31, 0.5, (1.04, 0.97, 0.88)),              # (T191: duller, or it glared ochre beside the timber) the Upper Runs: dry sandy earth, 2.0 m
    ("warrens", "ash", "dry_mud_field_001", 0.30, 0.7, (1.05, 0.97, 0.88)),   # (T191: warmer, or it read as cold gravel under brown rock) the Deep Runs: packed ash, 3.0 m
    ("warrens", "cinder", "rocks_ground_06", 0.2, 0.7, (1.0, 0.9, 0.84)),     # the Cinder Galleries: scorched rock, 3.0 m
    ("hollow", "earth", "forest_ground_05", 0.32, 0.35, (0.96, 0.96, 0.92)),   # the Barrow Passage: packed earth, 2.0 m
    ("hollow", "dust", "gravelly_sand", 0.40, 0.7, (1.04, 1.0, 0.94)),        # the Ossuary: bone dust, 2.48 m
    ("hollow", "flags", "stone_tiles_02", 0.32, 0.45, (0.9, 0.98, 1.0)),       # the Drowned Crypts: wet flags, 2.0 m
    ("hollow", "saltflags", "slab_tiles", 0.36, 0.6, (1.0, 1.0, 0.98)),        # the Sunken Nave: salt-crusted flags, 2.37 m
)
TOP = np.array([0.0, 0.0, 1.0])


def dungeon_floors():
    for theme, name, asset, target, grey, rgb in FLOOR_PHOTOS:
        save(lit_ground(asset, target, rgb, light=TOP, grey=grey), theme, name + ".png")
    # the Hollow Deep's pools: black water (T71's Parking lot: they were the Warrens' missing `water`), Saltmere's
    # water darkened and cooled, so water.gdshader's drift still moves on it
    sea = np.asarray(Image.open(os.path.join(ROOT, "saltmere", "water.png")).convert("RGB")).astype(float)
    save(Image.fromarray(np.clip(sea * np.array([0.16, 0.2, 0.22]), 0, 255).astype(np.uint8)), "hollow", "water.png")


# ---- T107: the crags' block faces and the Warrens' walls from photographed stone at about real size, worn (STYLE.md
# rules 2, 3, 5): two tilings of one photo, the second shifted, mixed by a slow noise that wraps with the texture, so a
# face never shows the photo's repeat; then the wear painted from photos and noise (a damp foot, grime, streaks, lichen;
# the crag's turf and soil hanging over its lip). (rock_side/rock_top until Later's crag line replaces the blocks.)
def _wrap_noise(w, h, rng, octaves=((2, 1.0), (4, 0.5), (8, 0.25))):
    """Smooth noise in 0..1 that wraps at w x h (sums of whole-period waves)."""
    y, x = np.mgrid[0:h, 0:w].astype(float)
    n = np.zeros((h, w))
    for k, amp in octaves:
        for _ in range(3):
            fx, fy = int(rng.integers(0, k + 1)), int(rng.integers(0, max(1, k * h // w) + 1))
            if fx == 0 and fy == 0:
                fx = 1
            n += amp * np.sin(2 * np.pi * (fx * x / w + fy * y / h) + rng.uniform(0, 6.3))
    return (n - n.min()) / max(1e-6, n.max() - n.min())


def _shifted_mix(tile, w, h, rng, shift=(0.5, 0.37), soft=0.18):
    """tile (a seamless photo, H x W x 3, 0..1) repeated over w x h, mixed with a copy shifted by `shift` (of the tile)."""
    th, tw = tile.shape[:2]
    reps = np.tile(tile, (h // th + 2, w // tw + 2, 1))
    a = reps[:h, :w]
    oy, ox = int(th * shift[1]), int(tw * shift[0])
    b = reps[oy:oy + h, ox:ox + w]
    m = np.clip((_wrap_noise(w, h, rng) - 0.5) / soft + 0.5, 0, 1)[..., None]
    return a * (1 - m) + b * m


def _photo(asset, size, rgb=None, grey=0.0):
    img = np.asarray(photo(asset).resize(size, Image.LANCZOS)).astype(float) / 255
    if grey:
        img = img * (1 - grey) + img.mean(-1, keepdims=True) * grey
    return img * np.asarray(rgb) if rgb is not None else img


def _out(a, target):
    return level(Image.fromarray(np.clip(a * 255, 0, 255).astype(np.uint8)), target)


def crag_faces():
    """rock_side (256 x 128: 4 tiles along the face, 4.2 m, by its 2 m height): the rock kit's own stratified rock
    (dark_rock_02, 2.0 m: 2 repeats, 5% over real size), greyed; the map's turf and soil hanging ragged over the lip,
    lichen, rain streaks from the lip, a damp dark foot with a ragged edge. rock_top (256 x 256, 4x4 tiles): gray_rocks
    (1.8 m, sun baked into its relief like the ground photos) with the map's grass in its hollows."""
    T = "saltmere"
    rng = np.random.default_rng(107)
    w, h = 256, 128
    a = _shifted_mix(_photo(ROCK_KIT, (128, 128), grey=0.45), w, h, rng)
    y = np.arange(h)[:, None] / h
    n1, n2 = _wrap_noise(w, h, rng, ((8, 1.0), (16, 0.6), (32, 0.3))), _wrap_noise(w, h, rng, ((16, 1.0), (32, 0.5)))
    streak = np.clip(_wrap_noise(w, h, rng, ((24, 1.0), (48, 0.6)))[:1] * 1.6 - 0.7, 0, 1) * np.exp(-y * 2.2)
    a = a * (1 - 0.35 * streak)[..., None]                                          # rain streaks down from the lip
    crev = np.clip((_wrap_noise(w, h, rng, ((48, 1.0), (96, 0.5))) - 0.7) / 0.08, 0, 1)     # T107b (art lead): chips
    a = a * (1 - 0.45 * crev)[..., None]                                            # and crevices, not one flat slab
    foot = np.clip((y - (0.6 + 0.14 * (n1 - 0.5))) / 0.14, 0, 1)
    a = a * (1 - 0.5 * foot)[..., None] * (1 - 0.12 * foot[..., None] * np.array([0.0, -0.15, 0.3]))   # damp foot
    grass = np.asarray(Image.open(os.path.join(ROOT, T, "grass.png")).convert("RGB").resize((192, 192))).astype(float) / 255
    soil = np.asarray(Image.open(os.path.join(ROOT, T, "soil.png")).convert("RGB").resize((192, 192))).astype(float) / 255
    grass = grass * 0.4 + grass.mean(-1, keepdims=True) * 0.6                     # (no pure green: rule 4; T107b 0.6)
    soil = soil * 0.7 + soil.mean(-1, keepdims=True) * 0.3                         # (T107b: the longer tongues)
    gr, so = np.tile(grass, (1, 2, 1))[:h, :w], np.tile(soil, (1, 2, 1))[:h, :w]
    tongue = np.clip(_wrap_noise(w, h, rng, ((32, 1.0), (64, 0.5)))[:1] * 2 - 1.05, 0, 1)   # T107b: turf hanging in tongues
    turf = 0.05 + 0.1 * n1 + 0.04 * np.sin(np.arange(w) / w * 2 * np.pi * 9)[None, :] * n2 + 0.22 * tongue   # ragged, wraps
    dirt = turf + 0.04 + 0.04 * n2
    mt = np.clip((turf - y) / 0.012, 0, 1)[..., None]
    md = np.clip((dirt - y) / 0.015, 0, 1)[..., None] * (1 - mt)
    a = a * (1 - md) + so * 0.75 * md
    a = a * (1 - mt) + gr * (0.85 - 0.25 * np.clip((y - turf + 0.05) / 0.05, 0, 1))[..., None] * mt
    a = a * (1 - 0.25 * np.clip(1 - np.abs(y - dirt) / 0.02, 0, 1))[..., None]      # the shadow under the overhang
    save(_out(a, 0.34), T, "rock_side.png")
    top = np.asarray(lit_ground("gray_rocks", 0.36).resize((128, 128), Image.LANCZOS)).astype(float) / 255
    top = top * 0.6 + top.mean(-1, keepdims=True) * 0.4
    t = _shifted_mix(top, 256, 256, rng)
    g = np.tile(np.asarray(Image.open(os.path.join(ROOT, T, "grass.png")).convert("RGB").resize((122, 122))).astype(float) / 255, (3, 3, 1))[:256, :256]
    g = g * 0.55 + g.mean(-1, keepdims=True) * 0.45
    lum = t.mean(-1)
    mg = np.clip((_wrap_noise(256, 256, rng, ((4, 1.0), (8, 0.6), (16, 0.3))) * 0.8 + (0.45 - lum) * 1.2 - 0.55) / 0.08, 0, 1)[..., None]
    save(_out(t * (1 - mg) + g * 0.9 * mg, 0.36), T, "rock_top.png")


def warrens_walls():
    """wall_side (256 x 64: 4 tiles, 4.2 m, by the wall's 0.92 m): WALL_STONE (2.0 m) at real size in two shifted
    tilings, greyed and darkened, grime and damp rising unevenly from the foot, dust settled on the ledges; wall_side_1
    the same overgrown with roots. wall_top: stacked_stone_wall regraded (saturation halved, grime in patches)."""
    T = "warrens"
    rng = np.random.default_rng(1070)
    w, h = 256, 64
    tile = _photo(WALL_STONE, (128, 128), grey=0.5)
    a = _shifted_mix(tile[:64], w, h, rng, shift=(0.43, 0.0)) * 0.6 + _shifted_mix(tile[64:], w, h, rng, shift=(0.21, 0.0)) * 0.4
    y = np.arange(h)[:, None] / h
    n1 = _wrap_noise(w, h, rng, ((8, 1.0), (16, 0.6), (32, 0.3)))
    damp = np.clip((y - (0.55 + 0.2 * (n1 - 0.5))) / 0.3, 0, 1)
    a = a * (1 - 0.5 * damp)[..., None] * (1 + 0.08 * damp[..., None] * np.array([0.0, 0.05, -0.1]))
    streak = np.clip(_wrap_noise(w, h, rng, ((24, 1.0), (48, 0.6)))[:1] * 1.6 - 0.75, 0, 1)
    a = a * (1 - 0.12 * streak)[..., None]
    side = _out(a, 0.3)
    save(side, T, "wall_side.png")
    save(roots(side, np.random.default_rng(111)), T, "wall_side_1.png")
    top = np.asarray(photo("stacked_stone_wall").resize((256, 256), Image.LANCZOS)).astype(float) / 255
    top = top * 0.25 + top.mean(-1, keepdims=True) * 0.75
    g = _wrap_noise(256, 256, rng, ((4, 1.0), (8, 0.5), (16, 0.25)))[..., None]
    top = top * (0.72 + 0.4 * g) * np.array([0.98, 0.98, 1.0])
    save(_out(top, 0.28), T, "wall_top.png")


ROCK_KIT = "dark_rock_02"         # render_rocks.py ROCK: the kit's faces
WALL_STONE = "rock_wall_08"       # T107: the Warrens' walls


if __name__ == "__main__":
    if "--t107" in sys.argv:          # only T107's textures (the rest unchanged)
        crag_faces()
        warrens_walls()
        sys.exit(0)
    if "--t116" in sys.argv:          # T116: the mill's photos (render_buildings.py village_textures makes its textures)
        for a in ("clay_roof_tiles", "castle_wall_slates"):
            for kind in ("Diffuse", "AO", "nor_gl", "Displacement"):
                photo(a, kind=kind)
        print("T116's photos fetched")
        sys.exit(0)
    if "--t136" in sys.argv:          # only T136's dungeon floors
        dungeon_floors()
        sys.exit(0)
    saltmere()
    province()
    warrens()
    crag_faces()
    warrens_walls()
    print("photo textures written")
