#!/usr/bin/env python3
"""Pre-renders the buildings of a map (houses, the lighthouse) in Blender.

Reads the map rows (data/world_saltmere.gd), finds every building (connected
tiles of H/n = house, L = lighthouse), models it at its exact footprint with
pitched slate roof, half-timbered walls, a door on the side marked 'n',
chimney and stone footing, and renders it with the same orthographic camera
as the characters (tools/render_chars.py), so scale and angle match.

    pip install bpy
    python3 tools/render_buildings.py          # everything
    python3 tools/render_buildings.py inn      # only the buildings of one kind
    python3 tools/render_buildings.py --kit [id ...]   # T91: the town kit's pieces (bld_kit_<id>), see KIT
    python3 tools/render_buildings.py --preview sheet.png   # every kind (inn, townhouse, cottage, warehouse,
                                               # smithy) once, with a mannequin, into tools/.cache/; nothing else changes

Output: tiles/saltmere/bld_<x0>_<y0>.png per building (x0, y0 = its top-left
tile), plus bldshadow_<x0>_<y0>.png: its shadow on the ground (sun shadow and
the darkening along the foot of the walls), half size, with where it goes
recorded in data/props.gd. In each image the centre of the footprint, on the ground, is at pixel
(width / 2, height - BOTTOM - 16 * (w + d)), w x d = footprint in tiles;
main.gd places it with the same formula. Photo textures come from Poly Haven
(CC0) via tools/polyhaven.py.
"""
import json
import math
import os
import re
import sys
import tempfile

import bpy
import bmesh
import numpy as np
from mathutils import Vector
from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from polyhaven import photo, CACHE  # noqa: E402
from fetch_textures import tiled, level, tint  # noqa: E402
import render_props3d as props3d  # noqa: E402  (the shared sun and the shadow passes)
import render_device  # noqa: E402  (the CPU, or the GPU when RENDER_GPU is set)

WORLD = os.path.join(HERE, "..", "data", "world_saltmere.gd")
OUT = os.path.join(HERE, "..", "tiles", "saltmere")
ELEV = math.asin(64 / 96)
PX_PER_M = 88 / (1.83 * math.cos(ELEV))     # same scale as the characters
TILE_M = 48 / PX_PER_M                       # world offset of one grid step along each screen axis
SCALE = 1.5                                  # T84: stored scale of the LOOKS buildings (tallest ~1,660 px)
BOTTOM = 20                                  # px below the footprint's front corner
WALL_H = 2.5
GROUPS = {"X": "townhouse", "x": "townhouse", "N": "cottage", "V": "cottage", "B": "warehouse", "w": "warehouse",
          "O": "smithy", "L": "lighthouse", "I": "inn", "i": "inn"}
DOORS = "xVwin"                                  # door tiles (the body chars are X N B O I)


def g2w(gx, gy, z=0.0):
    """Grid coordinates (tiles, relative to the building centre) -> Blender world."""
    return Vector((TILE_M * (gx - gy), -TILE_M * (gx + gy), z))


# ------------------------------------------------------------------ textures (built once into tools/.cache)

def tex_path(name):
    return os.path.join(CACHE, "bld_" + name + ".png")


# T83: the village photos at their real width in metres (Poly Haven's `dimensions`); a texture repeats every so far.
REAL_M = {"thatch_roof_angled": 0.54, "reed_roof_04": 2.5, "clay_plaster": 2.0, "rough_plaster_broken": 1.5,
          "old_stone_wall_02": 2.09, "mossy_stone_wall": 2.0, "weathered_brown_planks": 1.8, "wood_planks_dirt": 2.0}
VILLAGE_M = {"daub": 2.0, "daub_b": 2.0, "timber_dark": 1.8, "field": 2.09, "field_b": 2.0, "planks_v": 2.0,
             "thatch": 0.54, "thatch_b": 2.5, "tar": 2.0, "tar_t": 1.8, "turf": 2.0,
             "rubble": 2.5, "pantile": 4.0, "silver": 1.6}                       # texture name -> metres per repeat


def wattle(w, h, rng):
    """Woven hazel rods (Poly Haven has no wattle): upright staves with weavers going over and under."""
    img = Image.new("RGB", (w, h), (46, 32, 22))
    d = ImageDraw.Draw(img)
    for x in range(int(rng.integers(0, 10)), w, 15):
        d.rectangle([x, 0, x + 6, h], fill=(104, 78, 50))
        d.line([(x + 1, 0), (x + 1, h)], fill=(132, 102, 68))
    for r, y in enumerate(range(0, h, 7)):
        for x in range(0, w, 15):
            over = (r + x // 15) % 2 == 0
            col = (88 + int(rng.integers(0, 28)), 64 + int(rng.integers(0, 20)), 40)
            if over:
                d.rectangle([x - 1, y, x + 16, y + 4], fill=col)
                d.line([(x - 1, y), (x + 16, y)], fill=(130, 100, 66))
    return img


def ragged_mask(size, cx, cy, r, rng):
    """A fallen-plaster patch: a blob of radius r px whose edge is cut from noise (not an oval), wrapped
    across the tile edge. Returns a float array, 1 inside."""
    def field(n):
        return np.asarray(Image.fromarray((rng.random((n, n)) * 255).astype(np.uint8)).resize((size, size), Image.BICUBIC), float) / 255
    noise = 0.65 * field(12) + 0.35 * field(40)
    yy, xx = np.mgrid[0:size, 0:size].astype(float)
    dx = (xx - cx + size / 2) % size - size / 2
    dy = (yy - cy + size / 2) % size - size / 2
    stretch = rng.uniform(0.7, 1.3)
    dist = np.sqrt((dx / stretch) ** 2 + (dy * stretch) ** 2) / r
    return np.clip((1.0 + 0.9 * (noise - 0.5) - dist) * 6 + 0.5, 0, 1)


DAUB_SAT = 0.6


def wash_wear(size, rng, share=0.15):
    """T88: where the limewash has worn off: ragged noise patches over about `share` of a tileable texture (1 = clay)."""
    def field(n):                                         # n x n random grid, wrapped, bicubic to `size` (tileable)
        g = np.tile(rng.random((n, n)), (3, 3))
        im = Image.fromarray((g * 255).astype(np.uint8)).resize((3 * size, 3 * size), Image.BICUBIC)
        return np.asarray(im, float)[size:2 * size, size:2 * size] / 255
    f = 0.6 * field(6) + 0.3 * field(16) + 0.1 * field(48)
    t = np.quantile(f, share)
    return np.clip((t - f) / 0.035 + 0.5, 0, 1)


def daub(base, tone, patches, seed, size=1024, wash=(205, 200, 188)):
    """Cracked clay plaster (2 m of photo, `size` px) with small ragged patches fallen off over wattle: the village
    wall texture. Returns the colour and its normal map (flat inside the patches)."""
    rng = np.random.default_rng(seed)
    ao = photo(base, kind="AO")
    clay = tint(level(photo(base), 0.6), tone)
    if ao is not None:
        clay = level(Image.fromarray((np.asarray(clay) * (np.asarray(ao)[..., None] / 255.0)).astype(np.uint8)), 0.6)
    # T88: a faded limewash over the clay (the photo's light and shade kept), worn off in ragged patches
    cl = np.asarray(clay).astype(float)
    shade = (cl.mean(axis=2, keepdims=True) / max(cl.mean(), 1)) ** 0.7
    lime = np.clip(np.array(wash, float) * shade, 0, 255)
    worn = wash_wear(size, rng)[..., None]
    clay = Image.fromarray(np.clip(lime * (1 - worn) + cl * worn, 0, 255).astype(np.uint8))
    grime = photo("rough_plaster_broken").resize((size, size), Image.LANCZOS).convert("L")
    a = np.asarray(clay).astype(float) * (0.55 + 0.45 * np.asarray(grime).astype(float)[..., None] / 255)
    img = np.clip(a, 0, 255)
    nor = np.asarray(photo(base, kind="nor_gl")).astype(float)
    pil = Image.fromarray(img.astype(np.uint8))
    d = ImageDraw.Draw(pil)
    for _ in range(8):                                    # hairline cracks (T88: 26 -> 8): short random walks
        x, y = rng.uniform(0, size, 2)
        ang = rng.uniform(0, math.tau)
        pts = [(x, y)]
        for _ in range(int(rng.integers(5, 12))):
            ang += rng.normal(0, 0.55)
            x, y = x + math.cos(ang) * 18, y + math.sin(ang) * 18
            pts.append((x, y))
        d.line(pts, fill=(78, 64, 50), width=2)
    img = np.asarray(pil).astype(float)
    wat = np.asarray(wattle(size // 2, size // 2, rng).resize((size, size), Image.LANCZOS)).astype(float)
    for cx, cy, r in patches:                             # r in px: 26..77 px = 5..15 cm radius at 512 px/m
        m = ragged_mask(size, cx, cy, r, rng)
        lip = np.roll(m, (7, 5), (0, 1)) * (1 - m)          # the shadow under the broken edge
        img = img * (1 - 0.8 * lip[..., None]) + 0.8 * lip[..., None] * np.array([38, 28, 20.0])
        img = img * (1 - m[..., None]) + wat * m[..., None]
        nor = nor * (1 - m[..., None]) + np.array([128, 128, 255.0]) * m[..., None]
    grey = img.mean(axis=2, keepdims=True)                  # T85: orange-tan pulled towards grey-buff (0.6x saturation)
    img = grey + DAUB_SAT * (img - grey)
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)), Image.fromarray(np.clip(nor, 0, 255).astype(np.uint8))


def lit_photo(asset, target, rgb=None):
    """A photo at its full 1k size, tinted, its ambient occlusion multiplied in, levelled to `target`."""
    img = photo(asset)
    if rgb:
        img = tint(img, rgb)
    ao = photo(asset, kind="AO")
    if ao is not None:
        img = Image.fromarray((np.asarray(img) * (np.asarray(ao)[..., None] / 255.0)).astype(np.uint8))
    return level(img, target)


def save_relief(name, asset, height=False):
    """The photo's normal map (and its displacement as a height map) beside the colour texture, as `<name>_n`, `_d`."""
    photo(asset, kind="nor_gl").save(tex_path(name + "_n"))
    if height:
        h = photo(asset, kind="Displacement")
        if h is not None:
            h.save(tex_path(name + "_d"))


def village_textures():
    """T81/T83: dark weathered timber, daub and wattle, fieldstone footings, thatch: 1k photos at real size,
    each with its normal map (thatch and fieldstone also a height map)."""
    for name, tone, patches, seed, wash in (("daub", (0.98, 0.9, 0.78), [(300, 360, 50), (780, 220, 36), (560, 840, 66)], 81, (205, 200, 188)),
                                      ("daub_b", (0.96, 0.95, 0.9), [(190, 700, 58), (700, 300, 42), (880, 880, 32)], 82, (200, 200, 194))):
        col, nor = daub("clay_plaster", tone, patches, seed, wash=wash)
        col.save(tex_path(name))
        nor.save(tex_path(name + "_n"))
    lit_photo("weathered_brown_planks", 0.09).save(tex_path("timber_dark"))          # T85: darker, older
    save_relief("timber_dark", "weathered_brown_planks")
    lit_photo("old_stone_wall_02", 0.3).save(tex_path("field"))
    save_relief("field", "old_stone_wall_02", True)
    lit_photo("mossy_stone_wall", 0.27).save(tex_path("field_b"))
    save_relief("field_b", "mossy_stone_wall", True)
    lit_photo("thatch_roof_angled", 0.5, (1.0, 0.92, 0.75)).save(tex_path("thatch"))
    save_relief("thatch", "thatch_roof_angled", True)
    lit_photo("reed_roof_04", 0.44, (0.98, 0.93, 0.82)).save(tex_path("thatch_b"))
    save_relief("thatch_b", "reed_roof_04", True)
    lit_photo("wood_planks_dirt", 0.22).save(tex_path("planks_v"))
    save_relief("planks_v", "wood_planks_dirt")
    # T85 Norse: upright tarred planks (the planks photo at about 0.35x, a little warm), near-black timber,
    # and the ground's grass photo (2.0 m) with its relief for the turf roof
    lit_photo("wood_planks_dirt", 0.075, (1.0, 0.9, 0.78)).save(tex_path("tar"))
    save_relief("tar", "wood_planks_dirt")
    lit_photo("weathered_brown_planks", 0.05, (1.0, 0.9, 0.8)).save(tex_path("tar_t"))
    save_relief("tar_t", "weathered_brown_planks")
    lit_photo("forrest_ground_01", 0.34, (0.86, 1.1, 0.74)).save(tex_path("turf"))
    save_relief("turf", "forrest_ground_01", True)
    # T116, the mill: its ground storey in the well's stone (castle_wall_slates, the town wall's and the well's photo) and
    # its clay pantiles (Poly Haven's CC0 clay_roof_tiles, 4 m; fetch_textures.py --t116), muted
    lit_photo("castle_wall_slates", 0.3).save(tex_path("rubble"))
    save_relief("rubble", "castle_wall_slates", True)
    lit_photo("clay_roof_tiles", 0.27, (1.0, 0.86, 0.74)).save(tex_path("pantile"))     # draft 3 (owner): "Redder clay"
    save_relief("pantile", "clay_roof_tiles")
    lit_photo("brown_planks_03", 0.36).save(tex_path("silver"))        # T194: the mill's boards and shingles, gone silver-grey
    save_relief("silver", "brown_planks_03")


def make_textures():
    os.makedirs(CACHE, exist_ok=True)
    W, H = 256, int(WALL_H * 256 / (4 * TILE_M * 1.414))   # 256 px = 4 tiles of wall run
    plaster = tint(tiled(photo("white_rough_plaster"), W, H, target=0.62), (0.95, 0.88, 0.74))
    timber = level(photo("weathered_brown_planks"), 0.2).resize((256, 256))
    stone = tiled(photo("castle_wall_slates"), W, 24, tile=64, target=0.3)

    def facade(w, door=False):
        img = plaster.crop((0, 0, w, H)).copy()
        d = ImageDraw.Draw(img)

        def beam(x0, y0, x1, y1):
            img.paste(timber.resize((max(1, x1 - x0), max(1, y1 - y0))), (x0, y0))
        beam(0, 0, w, 6)
        beam(0, int(H * 0.5), w, int(H * 0.5) + 6)
        for x in range(0, w, 64):
            beam(x, 0, x + 6, H - 24)
        img.paste(stone.crop((0, 0, w, 24)), (0, H - 24))
        if door:
            boards = level(photo("wood_planks_dirt"), 0.22).resize((128, 128)).crop((0, 0, 30, int(H * 0.42)))
            dy = H - 24 - boards.height
            img.paste(boards, (17, dy))
            d.rectangle([13, dy - 5, 51, dy], fill=(50, 34, 22))
            d.rectangle([13, dy, 17, H - 24], fill=(50, 34, 22))
            d.rectangle([47, dy, 51, H - 24], fill=(50, 34, 22))
            d.ellipse([40, dy + boards.height // 2, 44, dy + boards.height // 2 + 4], fill=(120, 105, 70))
            return img
        for i, x in enumerate(range(0, w, 64)):
            for (y0, y1) in [(0.12, 0.38), (0.6, 0.86)] if i % 2 == 0 else [(0.12, 0.38)]:
                wx, ya, yb = x + 20, int(H * y0), int(H * y1)
                d.rectangle([wx - 3, ya - 3, wx + 29, yb + 3], fill=(46, 32, 20))
                d.rectangle([wx, ya, wx + 26, yb], fill=(30, 36, 40))
                d.line([(wx, yb), (wx + 26, ya)], fill=(48, 56, 60), width=5)
                d.line([(wx + 13, ya), (wx + 13, yb)], fill=(46, 32, 20), width=2)
                d.line([(wx, (ya + yb) // 2), (wx + 26, (ya + yb) // 2)], fill=(46, 32, 20), width=2)
                d.rectangle([wx - 4, yb + 3, wx + 30, yb + 6], fill=(70, 62, 55))
        return img

    timber.save(tex_path("timber"))
    level(photo("wood_planks_dirt"), 0.22).resize((256, 256)).save(tex_path("planks"))
    facade(256).save(tex_path("facade"))
    facade(64, door=True).save(tex_path("door"))
    plaster.save(tex_path("plaster"))
    tiled(photo("grey_roof_tiles"), 256, 256, target=0.28).save(tex_path("roof"))
    tiled(photo("castle_wall_slates"), 256, 256, target=0.36).save(tex_path("stone"))
    tiled(photo("rock_face_03"), 256, 256, target=0.3).save(tex_path("rock"))
    village_textures()
    # T93c: the lighthouse: rubble stone under a limewash worn thin in patches (T88's wash_wear), the stone showing
    # (a first try at 22% worn and the stone at 0.34 read as black blotches: the stone shows pale and seldom)
    st = np.asarray(lit_photo("old_stone_wall_02", 0.5).convert("RGB").resize((1024, 1024), Image.LANCZOS), float)
    lum = st.mean(axis=2, keepdims=True)
    lime = np.array([214.0, 210.0, 198.0]) * np.clip(0.55 + 0.45 * lum / lum.mean(), 0, 1.15)
    wear = 0.7 * wash_wear(1024, np.random.default_rng(93), 0.07)[..., None]
    Image.fromarray(np.clip(st * wear + lime * (1 - wear), 0, 255).astype(np.uint8)).save(tex_path("lighthouse"))
    save_relief("lighthouse", "old_stone_wall_02", True)


# ------------------------------------------------------------------ scene

def _load(path, data=False):
    img = bpy.data.images.load(path)
    if data:
        img.colorspace_settings.name = "Non-Color"
    return img


def mat_image(name, img, rough=0.85, emit=0.0, real=None, courses=None):
    """A photo material. If `<img>_n.png` exists its normal map is applied; `<img>_d.png` becomes a bump (3 cm);
    `courses` adds a sawtooth Wave of that spacing (m) across the slope into the bump (thatch). `real` = metres per
    repeat (only the thatch's UVs need it)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    if real:
        m["real_m"] = real
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    t = nt.nodes.new("ShaderNodeTexImage")
    t.image = bpy.data.images.load(tex_path(img))
    nt.links.new(t.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = rough
    normal = None
    if os.path.exists(tex_path(img + "_n")):
        tn = nt.nodes.new("ShaderNodeTexImage")
        tn.image = _load(tex_path(img + "_n"), True)
        nm = nt.nodes.new("ShaderNodeNormalMap")
        nt.links.new(tn.outputs["Color"], nm.inputs["Color"])
        normal = nm.outputs["Normal"]
    height = None
    if os.path.exists(tex_path(img + "_d")):
        td = nt.nodes.new("ShaderNodeTexImage")
        td.image = _load(tex_path(img + "_d"), True)
        height = td.outputs["Color"]
        if courses:
            uv = nt.nodes.new("ShaderNodeTexCoord")
            wv = nt.nodes.new("ShaderNodeTexWave")
            wv.wave_type, wv.bands_direction, wv.wave_profile = "BANDS", "Y", "SAW"
            wv.inputs["Scale"].default_value = (real or 1.0) / courses       # UV units are `real` metres
            wv.inputs["Distortion"].default_value = 1.5
            nt.links.new(uv.outputs["UV"], wv.inputs["Vector"])
            mul = nt.nodes.new("ShaderNodeMath")
            mul.operation, mul.inputs[1].default_value = "MULTIPLY", 0.1      # T86: was 0.6, which drew dark course bands
            nt.links.new(wv.outputs["Fac"], mul.inputs[0])
            add = nt.nodes.new("ShaderNodeMath")
            add.operation = "ADD"
            nt.links.new(height, add.inputs[0])
            nt.links.new(mul.outputs[0], add.inputs[1])
            height = add.outputs[0]
    if height is not None:
        bp = nt.nodes.new("ShaderNodeBump")
        bp.inputs["Distance"].default_value = 0.03
        nt.links.new(height, bp.inputs["Height"])
        if normal is not None:
            nt.links.new(normal, bp.inputs["Normal"])
        normal = bp.outputs["Normal"]
    if normal is not None:
        nt.links.new(normal, bsdf.inputs["Normal"])
    return m


def weather(mat, z0, z1, lo, hi, jitter=0.0):
    """Multiplies the colour by a ramp over world height: `lo` at z0 to `hi` at z1 (grime at the foot of a wall,
    thatch darker towards the eaves, soot towards a chimney top)."""
    nt = mat.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    src = bsdf.inputs["Base Color"].links[0].from_socket
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(geo.outputs["Position"], sep.inputs[0])
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = z0, z1
    mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = lo, hi
    if jitter:                         # T85: the ramp's edge broken by noise (damp rising, not a band)
        nz = nt.nodes.new("ShaderNodeTexNoise")
        nz.inputs["Scale"].default_value = 3.5
        nt.links.new(geo.outputs["Position"], nz.inputs["Vector"])
        sub = nt.nodes.new("ShaderNodeMath")
        sub.operation, sub.inputs[1].default_value = "SUBTRACT", 0.5
        nt.links.new(nz.outputs["Fac"], sub.inputs[0])
        mul = nt.nodes.new("ShaderNodeMath")
        mul.operation, mul.inputs[1].default_value = "MULTIPLY", jitter * 2
        nt.links.new(sub.outputs[0], mul.inputs[0])
        add = nt.nodes.new("ShaderNodeMath")
        add.operation = "ADD"
        nt.links.new(sep.outputs["Z"], add.inputs[0])
        nt.links.new(mul.outputs[0], add.inputs[1])
        nt.links.new(add.outputs[0], mr.inputs["Value"])
    else:
        nt.links.new(sep.outputs["Z"], mr.inputs["Value"])
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type, mix.blend_type = "RGBA", "MULTIPLY"
    mix.inputs["Factor"].default_value = 1.0
    nt.links.new(src, mix.inputs["A"])
    nt.links.new(mr.outputs["Result"], mix.inputs["B"])
    nt.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])


def _mixcol(mat, fac_socket, rgb_b, mode="MIX"):
    """Mixes the material's base colour towards `rgb_b` (a socket or an rgb) by `fac_socket`."""
    nt = mat.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    src = bsdf.inputs["Base Color"].links[0].from_socket
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type, mix.blend_type = "RGBA", mode
    nt.links.new(fac_socket, mix.inputs["Factor"])
    nt.links.new(src, mix.inputs["A"])
    if isinstance(rgb_b, tuple):
        mix.inputs["B"].default_value = (*rgb_b, 1)
    else:
        nt.links.new(rgb_b, mix.inputs["B"])
    nt.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])


def _ramp(nt, src, a, b):
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = a, b
    nt.links.new(src, mr.inputs["Value"])
    return mr.outputs["Result"]


def cracks(mat, seed=0):
    """T85: a few hairline cracks in the daub: the edges of a 3D Voronoi, thin, shown only where a noise says so."""
    nt = mat.node_tree
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    vo = nt.nodes.new("ShaderNodeTexVoronoi")
    vo.feature = "DISTANCE_TO_EDGE"
    vo.inputs["Scale"].default_value = 1.3
    vo.inputs["Scale"].default_value = 1.3 + 0.01 * seed
    # T88: the edges wander (input moved by noise ~0.15 m), thinner (~1 cm), rarer, a mid grey-brown
    bend = nt.nodes.new("ShaderNodeTexNoise")
    bend.inputs["Scale"].default_value = 2.5
    nt.links.new(geo.outputs["Position"], bend.inputs["Vector"])
    shift = nt.nodes.new("ShaderNodeVectorMath")
    shift.operation = "SUBTRACT"
    shift.inputs[1].default_value = (0.5, 0.5, 0.5)
    nt.links.new(bend.outputs["Color"], shift.inputs[0])
    amt = nt.nodes.new("ShaderNodeVectorMath")
    amt.operation = "SCALE"
    amt.inputs["Scale"].default_value = 0.3
    nt.links.new(shift.outputs["Vector"], amt.inputs[0])
    moved = nt.nodes.new("ShaderNodeVectorMath")
    moved.operation = "ADD"
    nt.links.new(geo.outputs["Position"], moved.inputs[0])
    nt.links.new(amt.outputs["Vector"], moved.inputs[1])
    nt.links.new(moved.outputs["Vector"], vo.inputs["Vector"])
    line = _ramp(nt, vo.outputs["Distance"], 0.012, 0.004)          # 1 at the edge, 0 away from it
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 0.9
    nt.links.new(geo.outputs["Position"], nz.inputs["Vector"])
    sparse = _ramp(nt, nz.outputs["Fac"], 0.66, 0.72)
    both = nt.nodes.new("ShaderNodeMath")
    both.operation = "MULTIPLY"
    nt.links.new(line, both.inputs[0])
    nt.links.new(sparse, both.inputs[1])
    _mixcol(mat, both.outputs[0], (0.16, 0.12, 0.09))


def moss(mat):
    """T85: moss on the upward-facing parts of the footing stones, patchy."""
    nt = mat.node_tree
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(geo.outputs["Normal"], sep.inputs[0])
    up = _ramp(nt, sep.outputs["Z"], 0.55, 0.9)
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 14
    nt.links.new(geo.outputs["Position"], nz.inputs["Vector"])
    patch = _ramp(nt, nz.outputs["Fac"], 0.47, 0.62)
    both = nt.nodes.new("ShaderNodeMath")
    both.operation = "MULTIPLY"
    nt.links.new(up, both.inputs[0])
    nt.links.new(patch, both.inputs[1])
    _mixcol(mat, both.outputs[0], (0.04, 0.075, 0.02))


def roof_age(mat, z0, z1):
    """T86: age and moss on the lowest third of a roof slope (z0 = the eave, z1 = a third of the way up): darker, and
    green in patches, both fading to nothing at z1."""
    nt = mat.node_tree
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(geo.outputs["Position"], sep.inputs[0])
    low = nt.nodes.new("ShaderNodeMapRange")                      # 1 at the eave, 0 at z1
    low.inputs["From Min"].default_value, low.inputs["From Max"].default_value = z1, z0
    nt.links.new(sep.outputs["Z"], low.inputs["Value"])
    nt.links.new(geo.outputs["Position"], sep.inputs[0])
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 6
    nz.inputs["Detail"].default_value = 6
    nt.links.new(geo.outputs["Position"], nz.inputs["Vector"])
    patch = _ramp(nt, nz.outputs["Fac"], 0.45, 0.62)
    both = nt.nodes.new("ShaderNodeMath")
    both.operation = "MULTIPLY"
    nt.links.new(low.outputs["Result"], both.inputs[0])
    nt.links.new(patch, both.inputs[1])
    half = nt.nodes.new("ShaderNodeMath")
    half.operation, half.inputs[1].default_value = "MULTIPLY", 0.55
    nt.links.new(low.outputs["Result"], half.inputs[0])
    _mixcol(mat, half.outputs[0], (0.03, 0.03, 0.025))                 # age
    _mixcol(mat, both.outputs[0], (0.07, 0.11, 0.03))                  # moss


def streak_mat(rgb=(0.012, 0.01, 0.008), strength=0.7, name="streak"):
    """T85: a dark run-off stain, a quad hung below a sill or the eaves: darkest at its top, broken into vertical
    streaks by noise stretched along z, tapering at the sides. T110: `rgb` (linear) and `strength`, for rust."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Roughness"].default_value = 1.0
    uv = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (3.0, 0.45, 1.0)
    nt.links.new(uv.outputs["UV"], mp.inputs["Vector"])
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 2.5
    nt.links.new(mp.outputs["Vector"], nz.inputs["Vector"])
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(uv.outputs["UV"], sep.inputs[0])
    streaks = _ramp(nt, nz.outputs["Fac"], 0.42, 0.62)
    fade = nt.nodes.new("ShaderNodeMath")                               # v^1.6: strongest at the top
    fade.operation, fade.inputs[1].default_value = "POWER", 1.6
    nt.links.new(sep.outputs["Y"], fade.inputs[0])
    edge = nt.nodes.new("ShaderNodeMath")                               # u(1-u)*4: tapers at the sides
    edge.operation = "MULTIPLY"
    one = nt.nodes.new("ShaderNodeMath")
    one.operation, one.inputs[0].default_value = "SUBTRACT", 1.0
    nt.links.new(sep.outputs["X"], one.inputs[1])
    nt.links.new(sep.outputs["X"], edge.inputs[0])
    nt.links.new(one.outputs[0], edge.inputs[1])
    e4 = nt.nodes.new("ShaderNodeMath")
    e4.operation, e4.use_clamp = "MULTIPLY", True
    e4.inputs[1].default_value = 5.0
    nt.links.new(edge.outputs[0], e4.inputs[0])
    a1 = nt.nodes.new("ShaderNodeMath")
    a1.operation = "MULTIPLY"
    nt.links.new(streaks, a1.inputs[0])
    nt.links.new(fade.outputs[0], a1.inputs[1])
    a2 = nt.nodes.new("ShaderNodeMath")
    a2.operation = "MULTIPLY"
    nt.links.new(a1.outputs[0], a2.inputs[0])
    nt.links.new(e4.outputs[0], a2.inputs[1])
    a3 = nt.nodes.new("ShaderNodeMath")
    a3.operation, a3.inputs[1].default_value = "MULTIPLY", strength
    nt.links.new(a2.outputs[0], a3.inputs[0])
    nt.links.new(a3.outputs[0], b.inputs["Alpha"])
    return m


def mat_colour(name, rgb, rough=0.6, metal=0.0, emit=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes["Principled BSDF"]
    rgb = tuple(c ** 2.2 for c in rgb)
    bsdf.inputs["Base Color"].default_value = (*rgb, 1)
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    if emit:
        bsdf.inputs["Emission Color"].default_value = (*rgb, 1)
        bsdf.inputs["Emission Strength"].default_value = emit
    return m


def new_scene(width, height, anchor_y, anchor_x=None, scale=1.0):
    """Scene with the game's camera; the footprint centre lands at pixel
    (anchor_x, anchor_y) (anchor_x defaults to the middle)."""
    if anchor_x is None:
        anchor_x = width / 2
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    render_device.use(sc)              # the CPU; every GPU when RENDER_GPU is set (tools/kaggle_render.py)
    sc.cycles.samples = render_device.samples(32)     # 8 for a draft (RENDER_DRAFT=1)
    sc.cycles.use_denoising = True
    sc.render.film_transparent = True
    sc.render.resolution_x, sc.render.resolution_y = round(width * scale), round(height * scale)    # T84: same view, more pixels
    sc.view_settings.view_transform = "Standard"
    world = bpy.data.worlds.new("w")
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.32, 0.32, 0.34, 1)
    world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.6
    sc.world = world
    cam = bpy.data.cameras.new("cam")
    cam.type = "ORTHO"
    big = max(width, height)
    cam.ortho_scale = big / PX_PER_M
    cam.shift_x = (width / 2 - anchor_x) / big
    cam.shift_y = (anchor_y - height / 2) / big
    co = bpy.data.objects.new("cam", cam)
    co.location = Vector((0, -math.cos(ELEV), math.sin(ELEV))) * 40
    co.rotation_euler = (math.pi / 2 - ELEV, 0, 0)
    sc.collection.objects.link(co)
    sc.camera = co
    sun = bpy.data.lights.new("sun", "SUN")
    sun.energy = 3.0
    sun.angle = math.radians(3.0)
    so = bpy.data.objects.new("sun", sun)
    so.rotation_euler = props3d.sun_direction().to_track_quat("-Z", "Y").to_euler()
    sc.collection.objects.link(so)
    return sc


def add_quad(name, pts, uvs, mat):
    if BLOCK["swap"]:                  # T89: swapped axes mirror the faces: keep their winding
        pts, uvs = list(pts)[::-1], list(uvs)[::-1]
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    vs = [bm.verts.new(p) for p in pts]
    f = bm.faces.new(vs)
    uv = bm.loops.layers.uv.new()
    for loop, t in zip(f.loops, uvs):
        loop[uv].uv = t
    bm.to_mesh(me)
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    me.materials.append(mat)
    return o


def wall(a, b, h, mat, run_start, z0=0.0):
    """Vertical wall between ground points a, b (world), UVs in wall-run metres."""
    length = (b - a).length
    span = 4 * TILE_M * 1.414
    u0, u1 = run_start / span, (run_start + length) / span
    up = Vector((0, 0, h))
    zo = Vector((0, 0, z0))
    add_quad("wall", [a + zo, b + zo, b + up, a + up], [(u0, 0), (u1, 0), (u1, 1), (u0, 1)], mat)


def house(x0, y0, x1, y1, doors, cx, cy):
    facade = mat_image("facade", "facade")
    doorm = mat_image("door", "door")
    plaster = mat_image("plaster", "plaster")
    roof = mat_image("roof", "roof", rough=0.8)
    stone = mat_image("stone", "stone")
    # footprint corners in grid (relative to centre), inset a touch
    gx0, gx1 = x0 - 0.5 - cx + 0.05, x1 + 0.5 - cx - 0.05
    gy0, gy1 = y0 - 0.5 - cy + 0.05, y1 + 0.5 - cy - 0.05
    c = {k: g2w(*v) for k, v in {"nw": (gx0, gy0), "ne": (gx1, gy0), "se": (gx1, gy1), "sw": (gx0, gy1)}.items()}
    # visible walls: the +y side (sw->se) and the +x side (se->ne); the others for completeness
    for a, b in [("sw", "se"), ("se", "ne"), ("ne", "nw"), ("nw", "sw")]:
        wall(c[a], c[b], WALL_H, facade, 0.0)
    # doors: a door panel over the right tile of the right face
    for (dx, dy) in doors:
        if dy == y1:    # +y face
            a = g2w(dx - 0.5 - cx, gy1 + 0.01)
            b = g2w(dx + 0.5 - cx, gy1 + 0.01)
        else:           # +x face
            a = g2w(gx1 + 0.01, dy + 0.5 - cy)
            b = g2w(gx1 + 0.01, dy - 0.5 - cy)
        add_quad("door", [a, b, b + Vector((0, 0, WALL_H)), a + Vector((0, 0, WALL_H))], [(0, 0), (1, 0), (1, 1), (0, 1)], doorm)
    # pitched roof, ridge along the longer side
    w, d = gx1 - gx0, gy1 - gy0
    o = 0.3      # overhang (tiles)
    rise = 0.75 * min(w, d)          # ~37 degree pitch in tile units
    zr = WALL_H
    zt = WALL_H + rise * TILE_M * 1.414
    if w >= d:   # ridge along grid x
        ym = (gy0 + gy1) / 2
        e0, e1 = gx0 - o, gx1 + o
        for ya in (gy0 - o, gy1 + o):
            pts = [g2w(e0, ya, zr - 0.1), g2w(e1, ya, zr - 0.1), g2w(e1, ym, zt), g2w(e0, ym, zt)]
            slope = math.hypot(abs(ya - ym) * TILE_M * 1.414, zt - zr)
            add_quad("roof", pts, [(0, 0), ((e1 - e0) / 2, 0), ((e1 - e0) / 2, slope / 2), (0, slope / 2)], roof)
        for xa in (gx0, gx1):        # gables
            pts = [g2w(xa, gy0, zr), g2w(xa, gy1, zr), g2w(xa, ym, zt)]
            add_tri("gable", pts, plaster)
        chim = g2w(gx0 + 0.7, ym + 0.35)
    else:        # ridge along grid y
        xm = (gx0 + gx1) / 2
        e0, e1 = gy0 - o, gy1 + o
        for xa in (gx0 - o, gx1 + o):
            pts = [g2w(xa, e0, zr - 0.1), g2w(xa, e1, zr - 0.1), g2w(xm, e1, zt), g2w(xm, e0, zt)]
            slope = math.hypot(abs(xa - xm) * TILE_M * 1.414, zt - zr)
            add_quad("roof", pts, [(0, 0), ((e1 - e0) / 2, 0), ((e1 - e0) / 2, slope / 2), (0, slope / 2)], roof)
        for ya in (gy0, gy1):
            pts = [g2w(gx0, ya, zr), g2w(gx1, ya, zr), g2w(xm, ya, zt)]
            add_tri("gable", pts, plaster)
        chim = g2w(xm + 0.35, gy0 + 0.7)
    bpy.ops.mesh.primitive_cube_add(size=1, location=chim + Vector((0, 0, zt - 0.2)))
    ch = bpy.context.active_object
    ch.scale = (0.45, 0.45, 1.6)
    ch.rotation_euler = (0, 0, math.radians(-45))
    ch.data.materials.append(stone)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.uv.cube_project(cube_size=0.8)
    bpy.ops.object.mode_set(mode="OBJECT")
    return zt + 0.8


def add_tri(name, pts, mat):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    vs = [bm.verts.new(p) for p in pts]
    f = bm.faces.new(vs)
    uv = bm.loops.layers.uv.new()
    for loop, t in zip(f.loops, [(0, 0), (1.5, 0), (0.75, 0.8)]):
        loop[uv].uv = t
    bm.to_mesh(me)
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    me.materials.append(mat)


# T85, every look: the walls worn (damp rising, streaks, cracks, moss), a hood and a lantern over the door, shutters,
# sagging ridge and eaves (8 cm at mid-span), a firewood stack beside the door.
SHARED = dict(sign=False, worn=True, hood=True, lantern=True, woodpile=True, shutters=True, sag=0.08)

# Building kinds built by timber_house(): each preset overrides the inn's constants (T25).
# foot = footprint in tiles (w along grid x, d along grid y); tall = height in metres that the
# canvas must hold. layout: "house" (storeys of plaster and timber), "warehouse", "smithy".
PRESETS = {
    "inn": dict(turf=None, layout="house", foot=(7, 9), tall=11.6, storeys=2, storey=2.6, jetty=0.4, pitch=50, eave=0.5,
                sill_g=1.0, win_h=1.2, u_win=(0, 2), sign=True, door_plain=False, dormer=False, leanto=False,
                chimney=True, chim_v=1.3, gable=("plaster", "plaster"), gable_timbers=True, hoist=False,
                win_w=0.9, recess=0.12, plinth=0.5, shutters=True, crook=0.0, sag=0.0, norse=False, worn=False, hood=False,
                lantern=False, woodpile=False, ladder=False, l_wing=None, shutter_col=(0.17, 0.21, 0.17),
                wall="plaster", timber_tex="timber", foot_tex="stone", thatch=None, roof_tex="roof", seed=0),
    "townhouse": dict(foot=(7, 8), sign=False, door_plain=True),
    "cottage": dict(foot=(6, 7), tall=7.0, storeys=1, jetty=0.0, pitch=45, eave=0.4, sill_g=0.95, win_h=1.0,
                    u_win=(2,), dormer=True, leanto=True),
    "warehouse": dict(layout="warehouse", foot=(10, 8), tall=8.4, storeys=1, storey=4.5, jetty=0.0, pitch=30,
                      eave=0.6, u_win=(0, 2), chimney=False, gable=("planks", "planks"), gable_timbers=False,
                      hoist=True),
    "smithy": dict(layout="smithy", foot=(7, 7), tall=7.0, storeys=1, storey=3.2, jetty=0.0, pitch=32, eave=0.5,
                   chim_v=0.75, gable=("planks", "stone")),
    # T81: the village look. Thatch (or planks), crooked dark timber, daub and wattle, fieldstone footings.
    "village_cottage": dict(foot=(6, 7), tall=7.8, storeys=1, jetty=0.0, pitch=47, eave=0.45, sill_g=0.95, win_h=0.8,
                            u_win=(2,), leanto=True, chimney=True, gable=("wall", "wall"), gable_timbers=False,
                            win_w=0.65, recess=0.2, plinth=0.62, crook=1.0, door_plain=True,
                            wall="daub", timber_tex="timber_dark", foot_tex="field", thatch="thatch", seed=3, **SHARED),
    # T85: the Norse look. Upright tarred planks between corner posts, fieldstone footing, turf roof at 30 degrees,
    # crossed gable boards.
    "norse_cottage": dict(foot=(6, 7), tall=7.0, storeys=1, jetty=0.0, pitch=30, eave=0.45, sill_g=0.95, win_h=0.8,
                          u_win=(2,), leanto=True, chimney=False, gable=("wall", "wall"), gable_timbers=False,
                          win_w=0.65, recess=0.2, plinth=0.62, crook=1.0, door_plain=True, norse=True,
                          wall="tar", timber_tex="tar_t", foot_tex="field", thatch=None, turf="turf", seed=3,
                          shutter_col=(0.07, 0.055, 0.045), **{**SHARED}),
    "village_house": dict(foot=(7, 8), tall=12.0, storeys=2, jetty=0.45, pitch=50, eave=0.5, sill_g=1.0, win_h=0.85,
                          u_win=(0, 2), leanto=True, chimney=True, door_plain=True,
                          gable=("wall", "wall"), gable_timbers=False,
                          win_w=0.65, recess=0.2, plinth=0.62, crook=1.0,
                          wall="daub_b", timber_tex="timber_dark", foot_tex="field_b", thatch="thatch", seed=11, **SHARED),
    "village_smithy": dict(layout="smithy", foot=(7, 7), tall=7.2, storeys=1, storey=3.2, jetty=0.0, pitch=32,
                           eave=0.55, chim_v=0.75, gable=("wall", "stone"), leanto=True,
                           shutters=False, crook=0.8, timber_tex="timber_dark", foot_tex="field", roof_tex="planks_v",
                           seed=5, worn=True, sag=0.08, sign=True),   # T86: the shared parts that fit an open front, and the sign
    # T91: a warehouse in the village look (planks and daub, fieldstone footing), for the kit
    "village_warehouse": dict(layout="warehouse", foot=(10, 8), tall=8.4, storeys=1, storey=4.5, jetty=0.0, pitch=30,
                              eave=0.6, u_win=(0, 2), chimney=False, gable=("wall", "wall"), gable_timbers=False,
                              hoist=True, win_w=0.65, recess=0.2, plinth=0.62, crook=1.0, door_plain=True,
                              wall="daub_b", timber_tex="timber_dark", foot_tex="field", roof_tex="planks_v", seed=7,
                              **{**SHARED, "shutters": False, "woodpile": False}),
    # T116, T194: the mill after the owner's photograph: two storeys and a loft, the ground storey rubble stone (the well's), the upper in
    # unpainted boards (`boarded`, mill_house.py) under a steep roof of split shingles, six panes to a window, a plank landing; its works
    # on the +u wall over the race are mill.py's (T180)
    "village_mill": dict(foot=(7, 8), tall=10.5, storeys=2, storey=2.7, jetty=0.0, pitch=46, eave=0.32, sill_g=1.15,
                         win_h=0.75, u_win=(0,), leanto=False, chimney=False, door_plain=True, gable=("wall", "wall"),
                         gable_timbers=False, win_w=0.6, recess=0.22, plinth=0.3, crook=0.7, wall="timber_dark",
                         timber_tex="timber_dark", foot_tex="rubble", thatch=None, roof_tex="silver", seed=89, boarded=True, panes=True,
                         stone_ground=True, wheel=True, fill=True, **{**SHARED, "woodpile": False, "sag": 0.05, "shutters": False}),
    # T129b: the barracks: one long low storey of the town's daub between dark timbers under a board roof (the work
    # buildings'), its ridge along u (across: the one piece whose long wall is the sunlit +v one), its double door in that
    # wall (bays: the posts, in tiles from the wall's left end; side_door: the bay it is in), the guard's shields hung on
    # posts between (shields), a louvre on the ridge for the hearth's smoke instead of a chimney
    "village_hall": dict(foot=(10, 5), tall=7.6, storeys=1, storey=3.2, jetty=0.0, pitch=38, eave=0.4, sill_g=1.25,
                         win_h=0.65, u_win=(0, 2, 5), leanto=False, chimney=False, door_plain=False, gable=("wall", "wall"),
                         gable_timbers=True, win_w=0.6, recess=0.2, plinth=0.55, crook=0.8, wall="daub_b",
                         timber_tex="timber_dark", foot_tex="field", thatch=None, roof_tex="planks_v", seed=97,
                         across=True, side_door=3, bays=(0, 1.55, 3.1, 4.6, 6.4, 8.2, 10), door_w=1.5, shields=(1, 2, 5),
                         louvre=True, **{**SHARED, "woodpile": False, "shutters": False}),
}
# The four houses of the slice, by their top-left tile (T65: the province's tiles, the town's plus (88, 176)): (preset, overrides). No two alike.
# l_wing (T89, the two townhouses): an L, the main range across the back and a cross wing at the front left with
# its gable end to the street (see timber_house); gable_win: the windows (of 2 bays) on the main range's +u gable
# end, wing_win: those (of 2) on the wing's +u side, facing the notch.
LOOKS = {
    (96, 235): ("village_cottage", dict(ladder=True)),
    (136, 220): ("village_house", dict(l_wing=dict(gable_win=(1,), wing_win=(0,)))),
    (99, 220): ("village_house", dict(chimney=False, leanto=False, u_win=(1, 3), jetty=0.3, pitch=54, wall="daub",
                                    foot_tex="field", thatch="thatch", seed=23, l_wing=dict(gable_win=(0, 1), wing_win=(1,)))),
    (115, 222): ("village_smithy", {}),
}

# T91, the town kit: pieces rendered once, drawn by any building the map's "kit" table names (world.gd place_buildings).
# id: (preset, (w, d) tiles, door's tile column in the footprint, overrides, lantern). All at 1x (Gate 12b), the ridge
# along the footprint's long side v (w <= d; the warehouse's 10 x 8 ridge runs along v too), the door on the +v face.
KIT = {
    "shed": ("village_cottage", (4, 5), 1, dict(tall=6.2, chimney=False, leanto=False, ladder=False, thatch=None,
             roof_tex="planks_v", pitch=38, wall="daub_b", foot_tex="field_b", seed=31, lamp=False, woodpile=False)),
    "cottage_a": ("village_cottage", (6, 7), 3, dict(wall="daub", seed=41, u_win=(1,))),
    "cottage_b": ("village_cottage", (6, 7), 2, dict(wall="daub_b", foot_tex="field_b", chimney=False, pitch=44, seed=47,
                  lamp=False, u_win=(0, 2))),
    "loft": ("village_cottage", (4, 8), 2, dict(tall=7.4, thatch=None, roof_tex="planks_v", pitch=36, wall="daub",
             timber_tex="timber_dark", chimney=False, leanto=False, seed=53, lamp=False, u_win=(1, 3), win_h=0.65)),
    "townhouse": ("village_house", (7, 8), 3, dict(wall="daub_b", chimney=True, jetty=0.35, pitch=48,
                  seed=61, u_win=(0, 1, 3), leanto=False)),
    "townhouse_l": ("village_house", (7, 8), 2, dict(wall="daub", foot_tex="field_b", seed=67, jetty=0.4,
                    pitch=52, l_wing=dict(gable_win=(1,), wing_win=(1,)))),
    "warehouse": ("village_warehouse", (10, 8), 5, dict(lamp=False)),
}
# One-offs in the same look, at their tiles' footprints (T91): the Tarred Gull (its door as now) and the farmhouse.
KIT_ONE_OFFS = {
    "gull": ("village_house", (7, 9), 3, dict(sign=True, door_plain=False, jetty=0.4, pitch=50, seed=71, lamp=False,
             wall="daub", thatch="thatch", foot_tex="field")),
    "farmhouse": ("village_cottage", (6, 6), 2, dict(seed=79, wall="daub_b", lamp=False, foot_tex="field_b")),
    "lighthouse": ("lighthouse", (6, 6), 1, dict()),      # T93c: true size, its lantern lit at night; T100: twice the size
    "mill": ("village_mill", (7, 8), 3, dict()),          # T116: the watermill at T115's site, its door on the yard (+v)
    "barracks": ("village_hall", (10, 5), 5, dict()),     # T129b: the guard's hall, its long wall and door on the drill yard (+v)
}
# The slice's four join the kit: kit id -> their top-left tile; rendered from LOOKS at 1x like the rest (kit pass).
KIT_SLICE = {"netmender": (96, 235), "chandler": (99, 220), "ropewalker": (136, 220), "smithy": (115, 222)}
SLICE_FOOT = {"netmender": (6, 7, 2), "chandler": (7, 8, 2), "ropewalker": (7, 8, 2), "smithy": (7, 7, None)}   # w, d, door (town.py PIECES)

PRESETS = {k: {**PRESETS["inn"], **v} for k, v in PRESETS.items()}      # every preset is complete


def timber_house(x0, y0, x1, y1, doors, cx, cy, door_u=0.0, preset="inn", over=None):
    """A modelled, true-size timber-framed house (the pilot inn, T22).

    Built from boxes and quads in metres, in the footprint's own axes: u along
    grid x, v along grid y, z up. The two faces the camera sees are +v (the
    short one, with the door) and +u. Everything else is a constant below, so
    other sizes can reuse it.
    """
    K = {**PRESETS["inn"], **PRESETS[preset], **(over or {})}
    layout, storeys = K["layout"], K["storeys"]
    # ---- dimensions (metres) ----
    STOREY = K["storey"]      # storey height
    PLINTH_H, PLINTH_OUT = K["plinth"], 0.08
    BEAM_W, BEAM_OUT = 0.18, 0.05         # timber frame: width, how far it stands proud
    JETTY = K["jetty"]               # upper storeys overhang the two visible faces
    FLOOR_T = 0.15            # floor structure between the storeys
    DOOR_W, DOOR_H, DOOR_SILL, DOOR_RECESS = K.get("door_w", 1.0), 2.0, 0.2, 0.15
    STEP_H, STEP_OUT = 0.2, 0.55
    WIN_W, WIN_H, WIN_RECESS = K["win_w"], K["win_h"], K["recess"]
    SILL_G, SILL_U = K["sill_g"], 0.6             # window sill above the floor, ground / upper (the 0.5 m eaves and the
                                          # camera hide the top of a window under them, so the upper ones sit lower)
    PITCH = math.radians(K["pitch"])
    EAVE, ROOF_T = K["eave"], 0.14
    CHIM_W, CHIM_D, CHIM_ABOVE = 0.7, 0.9, 1.0
    INSET = 0.25              # walls are built this far behind the face so that recesses show

    village = preset.startswith(("village", "norse"))                      # T83: photos at real size, with relief and weathering
    plaster = mat_image("plaster", K["wall"])
    timber = mat_image("timber", K["timber_tex"], rough=0.8)
    stone = mat_image("stone", K["foot_tex"])
    roofm = mat_image("roof", K["roof_tex"], rough=0.8)
    turfm = mat_image("turf", K["turf"], rough=1.0, real=VILLAGE_M["turf"]) if K["turf"] else None
    thatchm = (mat_image("thatch", K["thatch"], rough=1.0, real=VILLAGE_M[K["thatch"]], courses=0.3)
               if K["thatch"] and village else mat_image("thatch", K["thatch"], rough=1.0) if K["thatch"] else None)
    planks = mat_image("planks", "planks_v" if village else "planks", rough=0.8)
    chim = mat_image("chimney", K["foot_tex"])
    soot = mat_image("soot", K["foot_tex"])                         # the smithy's forge
    scale = {plaster.name: (4.2, 2.5), timber.name: (1.2, 1.2), stone.name: (1.5, 1.5),
             roofm.name: (2.1, 2.1), planks.name: (1.2, 1.2), chim.name: (1.5, 1.5), soot.name: (1.5, 1.5)}
    if village:
        for m, tex in ((plaster, K["wall"]), (timber, K["timber_tex"]), (stone, K["foot_tex"]), (roofm, K["roof_tex"]),
                       (planks, "planks_v"), (chim, K["foot_tex"]), (soot, K["foot_tex"])):
            scale[m.name] = (VILLAGE_M.get(tex, 2.1),) * 2
            if m not in (roofm,):
                if K["worn"]:
                    weather(m, 0.0, 0.8, 0.4, 1.0, jitter=0.3)     # T85: damp rising to about 0.8 m, its top edge broken
                else:
                    weather(m, 0.0, 0.5, 0.45, 1.0)                 # grime on the walls' bottom 0.5 m
        if K["worn"]:
            moss(stone)
            if K["wall"].startswith("daub"):
                cracks(plaster, K["seed"])
    iron = mat_colour("iron", (0.1, 0.1, 0.1), 0.5, 0.8)
    glass = mat_colour("glass", (0.03, 0.04, 0.05), 0.15)
    shutter = mat_colour("shutter", K["shutter_col"], 0.8)
    lamp = mat_colour("lantern", (1.0, 0.7, 0.3), 0.3, 0.0, emit=3.0)
    streak = streak_mat() if K["worn"] else None
    board = mat_colour("signboard", (0.12, 0.09, 0.07), 0.8)
    coal = mat_colour("coal", (0.03, 0.025, 0.025), 0.9)
    logs = mat_colour("logs", (0.18, 0.11, 0.07), 0.9)
    casing = timber
    if K.get("boarded"):                                             # T194: unpainted boards, a shade browner than the wall's
        import mill_house
        casing = mat_image("casing", "silver", rough=0.9)
        tint_mul(casing, (0.62, 0.52, 0.43))
        scale[casing.name] = (VILLAGE_M["silver"],) * 2
    named = {"plaster": plaster, "planks": planks, "stone": stone, "timber": timber}
    gmat = {1: named.get(K["gable"][0], plaster), -1: named.get(K["gable"][1], plaster)}

    w, d = x1 - x0 + 1, y1 - y0 + 1
    hw, hd = w * TILE_M * math.sqrt(2) / 2 - 0.05, d * TILE_M * math.sqrt(2) / 2 - 0.05
    M = TILE_M * math.sqrt(2)
    top = STOREY * storeys + FLOOR_T * (storeys - 1)
    J = JETTY

    def P(p):
        return P2(p, M)

    def poly(pts, mat, uvs=None):
        pts = [Vector(p) for p in pts]
        if uvs is None:
            n = (pts[1] - pts[0]).cross(pts[2] - pts[0])
            ax = max(range(3), key=lambda i: abs(n[i]))
            su, sv = scale.get(mat.name, (1.0, 1.0))
            if ax == 2:
                uvs = [(p.x / su, p.y / su) for p in pts]
            elif ax == 1:
                uvs = [(p.x / su, p.z / sv) for p in pts]
            else:
                uvs = [(p.y / su, p.z / sv) for p in pts]
        add_quad("p", [P(p) for p in pts], uvs, mat)

    def box(u0, u1, v0, v1, z0, z1, mat):
        a, b = min(u0, u1), max(u0, u1)
        c, e = min(v0, v1), max(v0, v1)
        f, g = min(z0, z1), max(z0, z1)
        v = lambda i, j, k: Vector((b if i else a, e if j else c, g if k else f))
        for quad in [((0, 0, 0), (1, 0, 0), (1, 0, 1), (0, 0, 1)), ((0, 1, 0), (1, 1, 0), (1, 1, 1), (0, 1, 1)),
                     ((0, 0, 0), (0, 1, 0), (0, 1, 1), (0, 0, 1)), ((1, 0, 0), (1, 1, 0), (1, 1, 1), (1, 0, 1)),
                     ((0, 0, 1), (1, 0, 1), (1, 1, 1), (0, 1, 1)), ((0, 0, 0), (1, 0, 0), (1, 1, 0), (0, 1, 0))]:
            poly([v(*q) for q in quad], mat)

    def extrude(base, vec, mat):
        base = [Vector(p) for p in base]
        poly(base, mat)
        poly([p + vec for p in base], mat)
        for i in range(len(base)):
            j = (i + 1) % len(base)
            poly([base[i], base[j], base[j] + vec, base[i] + vec], mat)

    def S(side, a, n, z):
        """Point on a visible face: side 'y' = the +v face (a runs along u), 'x' = the +u face (a runs along v)."""
        return Vector((a, hd + n, z)) if side == "y" else Vector((hw + n, a, z))

    def fbox(side, a0, a1, n0, n1, z0, z1, mat):
        p, q = S(side, a0, n0, z0), S(side, a1, n1, z1)
        box(p.x, q.x, p.y, q.y, p.z, q.z, mat)

    def fquad(side, a0, a1, z0, z1, n, mat):
        poly([S(side, a0, n, z0), S(side, a1, n, z0), S(side, a1, n, z1), S(side, a0, n, z1)], mat)

    def fquad_uv(side, a0, a1, z0, z1, n, mat):
        add_quad("streak", [P(S(side, a0, n, z0)), P(S(side, a1, n, z0)), P(S(side, a1, n, z1)), P(S(side, a0, n, z1))],
                 [(0, 0), (1, 0), (1, 1), (0, 1)], mat)

    def sprofile(side, a0, a1, pts, mat):
        """A prism: the outline `pts` ((n, z) pairs) in the plane across a face, extruded from a0 to a1 along it."""
        extrude([S(side, a0, n, z) for n, z in pts], S(side, a1, 0, 0) - S(side, a0, 0, 0), mat)

    def fslab(side, pts, n0, n1, mat):
        base = [S(side, a, n0, z) for a, z in pts]
        extrude(base, S(side, 0, n1, 0) - S(side, 0, n0, 0), mat)

    def brace(side, a0, z0, a1, z1, n, flip, width=0.16):
        if flip:
            pts = [(a1, z0), (a1 - width, z0), (a0, z1), (a0 + width, z1)]
        else:
            pts = [(a0, z0), (a0 + width, z0), (a1, z1), (a1 - width, z1)]
        fslab(side, pts, n, n + BEAM_OUT, timber)

    def wall_face(side, A0, A1, z0, z1, n, openings, mat):
        zs = sorted({z0, z1, *[o[2] for o in openings], *[o[3] for o in openings]})
        for za, zb in zip(zs, zs[1:]):
            cut = sorted((o[0], o[1]) for o in openings if o[2] <= za + 1e-6 and o[3] >= zb - 1e-6)
            x = A0
            for c0, c1 in cut + [(A1, A1)]:
                if c0 > x + 1e-6:
                    fquad(side, x, c0, za, zb, n, mat)
                x = max(x, c1)

    def reveal(side, a0, a1, z0, z1, n, depth, mat):
        for a in (a0, a1):
            poly([S(side, a, n, z0), S(side, a, n - depth, z0), S(side, a, n - depth, z1), S(side, a, n, z1)], mat)
        for z in (z0, z1):
            poly([S(side, a0, n, z), S(side, a1, n, z), S(side, a1, n - depth, z), S(side, a0, n - depth, z)], mat)

    wins = []                                   # T85: every window (side, centre, n, sill, width), for the run-off streaks

    def window(side, ac, n, sill, ww=None, wh=None, shutters=True, rec=None):
        ww, wh, rec = ww or WIN_W, wh or WIN_H, rec or WIN_RECESS
        wins.append((side, ac, n, sill, ww))
        a0, a1, z0, z1 = ac - ww / 2, ac + ww / 2, sill, sill + wh
        reveal(side, a0, a1, z0, z1, n, rec, casing if K.get("boarded") else plaster)
        fquad(side, a0, a1, z0, z1, n - rec + 0.02, glass)
        fbox(side, a0 - 0.07, a0, n - rec, n + 0.04, z0 - 0.07, z1 + 0.07, casing)
        fbox(side, a1, a1 + 0.07, n - rec, n + 0.04, z0 - 0.07, z1 + 0.07, casing)
        fbox(side, a0, a1, n - rec, n + 0.04, z1, z1 + 0.07, casing)
        fbox(side, a0 - 0.09, a1 + 0.09, n - rec, n + 0.09, z0 - 0.07, z0, casing)      # sill
        if K.get("panes"):                                                                         # T194: six panes
            fbox(side, ac - 0.018, ac + 0.018, n - rec + 0.02, n - rec + 0.06, z0, z1, casing)
            for k in (1, 2):
                fbox(side, a0, a1, n - rec + 0.02, n - rec + 0.05, z0 + wh * k / 3 - 0.015, z0 + wh * k / 3 + 0.015, casing)
        if ww >= 0.8: fbox(side, ac - 0.025, ac + 0.025, n - 0.1, n - 0.04, z0, z1, timber)                  # mullion
        if wh >= 1.0: fbox(side, a0, a1, n - 0.1, n - 0.04, z0 + 0.78, z0 + 0.83, timber)                   # transom
        for s0, s1 in (((a0 - 0.08 - 0.46, a0 - 0.08 - 0.01), (a1 + 0.08 + 0.01, a1 + 0.08 + 0.46)) if shutters and K["shutters"] else ()):
            fbox(side, s0, s1, n, n + 0.05, z0 - 0.05, z1 + 0.05, shutter)                      # open shutters

    def door(side, ac, n):
        a0, a1, z0, z1 = ac - DOOR_W / 2, ac + DOOR_W / 2, DOOR_SILL, DOOR_SILL + DOOR_H
        reveal(side, a0, a1, z0, z1, n, DOOR_RECESS, timber)
        fquad(side, a0, a1, z0, z1, n - DOOR_RECESS + 0.01, planks)
        for zz in ((1.15,) if K["door_plain"] else (0.65, 1.15, 1.7)):                                                            # iron straps
            fbox(side, a0, a1, n - DOOR_RECESS, n - DOOR_RECESS + 0.025, zz - 0.04, zz + 0.04, iron)
        if DOOR_W > 1.2:                                                                           # T129b: two leaves
            fbox(side, ac - 0.015, ac + 0.015, n - DOOR_RECESS, n - DOOR_RECESS + 0.012, z0, z1, iron)
        fbox(side, a1 - 0.2, a1 - 0.15, n - DOOR_RECESS, n - DOOR_RECESS + 0.07, 1.0, 1.06, iron)  # handle
        fbox(side, a0 - 0.12, a0, n - DOOR_RECESS, n + BEAM_OUT, 0, z1 + 0.2, timber)
        fbox(side, a1, a1 + 0.12, n - DOOR_RECESS, n + BEAM_OUT, 0, z1 + 0.2, timber)
        fbox(side, a0 - 0.12, a1 + 0.12, n - DOOR_RECESS, n + BEAM_OUT, z1, z1 + 0.2, timber)  # lintel
        fbox(side, a0 - 0.25, a1 + 0.25, 0, STEP_OUT, 0, STEP_H, stone)                         # step

    def frame(side, A0, A1, z0, z1, n, nbays, win_bays, door_bay=None, edges=None):
        """Posts, rails and braces on one storey of one face; windows in the bays listed."""
        edges = edges or [A0 + (A1 - A0) * i / nbays for i in range(nbays + 1)]
        for i, e in enumerate(edges):
            if K["norse"] and i not in (0, nbays):
                continue                                           # T85 Norse: corner posts only
            half = BEAM_W / 2 * (1.25 if i in (0, nbays) else 1.0)
            lo, hi = (e, e + 2 * half) if i == 0 else (e - 2 * half, e) if i == nbays else (e - half, e + half)
            fbox(side, lo, hi, n, n + BEAM_OUT + (0.02 if i in (0, nbays) else 0), z0, z1, timber)
        for i in range(nbays):
            a0, a1 = edges[i], edges[i + 1]
            if i != door_bay:
                fbox(side, a0, a1, n, n + BEAM_OUT, z0, z0 + BEAM_W, timber)
            fbox(side, a0, a1, n, n + BEAM_OUT, z1 - BEAM_W, z1, timber)
            if i not in win_bays and i != door_bay and not K["norse"]:
                brace(side, a0 + BEAM_W / 2, z0 + BEAM_W, a1 - BEAM_W / 2, z1 - BEAM_W, n, i % 2 == 1)
        return edges

    def hall_front(dv, posts):
        """T129b: the barracks' long wall: a plank hood on brackets and a lantern over the door, and the guard's round
        shields hung on the wall's posts: boards in a rawhide rim round an iron boss, the paint worn to the wood."""
        zh, hh = 2.66, 1.1
        sprofile("x", dv - hh, dv + hh, [(-0.02, zh), (0.46, zh - 0.18), (0.46, zh - 0.12), (-0.02, zh + 0.06)], planks)
        for a in (dv - hh + 0.06, dv + hh - 0.12):
            sprofile("x", a, a + 0.06, [(0.0, zh - 0.02), (0.0, zh - 0.5), (0.4, zh - 0.17)], timber)
        la = dv + 1.12
        fbox("x", la - 0.02, la + 0.02, 0.0, 0.36, 2.28, 2.32, iron)
        fbox("x", la - 0.02, la + 0.02, 0.0, 0.05, 1.95, 2.32, iron)
        fbox("x", la - 0.015, la + 0.015, 0.2, 0.36, 2.0, 2.28, iron)
        fbox("x", la - 0.08, la + 0.08, 0.27, 0.43, 1.96, 1.99, iron)
        fbox("x", la - 0.06, la + 0.06, 0.29, 0.41, 1.99, 2.17, lamp)
        LANTERN["glass"] = P(S("x", la, 0.35, 2.08))
        fbox("x", la - 0.09, la + 0.09, 0.26, 0.44, 2.17, 2.2, iron)
        hide = mat_colour("rawhide", (0.36, 0.29, 0.2), 0.8)
        boss = aged_metal("boss", (0.3, 0.3, 0.31), (0.3, 0.2, 0.12), 0.45, 0.7)
        srng = np.random.default_rng(K["seed"] + 200)
        for i, a in enumerate(posts):
            sm = mat_image("shield%d" % i, "planks_v", rough=0.75)
            tint_mul(sm, ((0.42, 0.55, 0.78), (0.95, 0.82, 0.68), (0.5, 0.62, 0.8))[i % 3])
            r, zc, turn = 0.4 + srng.uniform(-0.02, 0.02), 1.68 + srng.uniform(-0.03, 0.03), srng.uniform(-0.25, 0.25)
            at = lambda rr, t, n: P(S("x", a + rr * math.cos(t), n, zc + rr * math.sin(t)))
            N = 28
            V, UVs = [at(0.0, 0.0, 0.15)], [(0.5, 0.5)]
            for rr, n in ((0.5, 0.14), (0.85, 0.115), (1.0, 0.09), (1.0, 0.06)):
                for k in range(N):
                    t = k * math.tau / N
                    V.append(at(r * rr, t, n))
                    UVs.append(((rr * r * math.cos(t + turn)) / 1.2 + i * 0.31, (rr * r * math.sin(t + turn)) / 1.2 + i * 0.17))
            F = [(0, 1 + (k + 1) % N, 1 + k) for k in range(N)]
            for j in range(3):
                F += [(1 + j * N + k, 1 + j * N + (k + 1) % N, 1 + (j + 1) * N + (k + 1) % N, 1 + (j + 1) * N + k) for k in range(N)]
            mesh_from("shield", V, F, sm, lambda q: UVs[q])
            ax = (P(S("x", 0, 1, 0)) - P(S("x", 0, 0, 0))).normalized()
            q = Vector((0, 0, 1)).rotation_difference(ax).to_euler()
            bpy.ops.mesh.primitive_torus_add(major_radius=r, minor_radius=0.022, major_segments=32, minor_segments=6,
                                             location=at(0, 0, 0.085), rotation=q)
            bpy.context.active_object.data.materials.append(hide)
            bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=8, radius=0.095, location=at(0, 0, 0.14))
            bpy.context.active_object.data.materials.append(boss)

    def warehouse_body():
        """1 storey of 4.5 m: stone to 1.2 m then planks; double cart door 2.6 x 3.0 m (centre of the +v
        face); two small high windows on the +u face. The hoist is added with the gable, further down."""
        hb = 1.3
        wm = plaster if village else planks                                          # kit: daub between the timbers
        box(-hw, hw - INSET, -hd, hd - INSET, 0, STOREY, wm)
        door_o = [(-hb, hb, 0.0, 3.0)]
        wall_face("y", -hw, hw, 0.0, 1.2, 0.0, door_o, stone)
        wall_face("y", -hw, hw, 1.2, STOREY, 0.0, door_o, wm)
        wrng = np.random.default_rng(K["seed"] + 120)
        if village:
            # T110 (Gate 13c's art lead: "long straight walls on an even plinth band read as a box"): the plinth's
            # face a course of stones of every length, standing proud by different amounts, its top uneven
            for side, runs in (("y", ((-hw - 0.06, -hb - 0.2), (hb + 0.2, hw + 0.06))), ("x", ((-hd - 0.06, hd + 0.06),))):
                along = P(S(side, 1, 0, 0)) - P(S(side, 0, 0, 0))
                for s0, s1 in runs:
                    a = s0
                    while a < s1 - 0.05:
                        ln = min(s1 - a, wrng.uniform(0.35, 0.95))
                        zt_ = 1.2 + wrng.uniform(-0.12, 0.1)
                        out = wrng.uniform(0.03, 0.1)
                        hewn("plinth", P(S(side, a + ln / 2, out / 2 - 0.02, -0.05)), P(S(side, a + ln / 2, out / 2 - 0.02, zt_)),
                             along, ln / 2 - 0.01, out / 2 + 0.03, stone, wrng, chamf=0.05, jit=0.015, worn=0.0, real=1.5)
                        a += ln
            # patched: fresher daub over old holes, and a few boards nailed over one
            patch = mat_image("daub_patch", K["wall"])
            weather(patch, 0.0, 10.0, 1.22, 1.22)
            scale[patch.name] = scale[wm.name]
            for side, ac, z0, w_, h_ in (("y", -hw * 0.62, 1.7, 0.7, 0.55), ("y", hw * 0.55, 2.6, 0.5, 0.8),
                                         ("x", -hd * 0.45, 1.5, 0.9, 0.6), ("x", hd * 0.15, 2.2, 0.55, 0.45)):
                pts = [(ac - w_ / 2 + wrng.uniform(-0.06, 0.06), z0 + wrng.uniform(-0.05, 0.05)),
                       (ac + w_ / 2 + wrng.uniform(-0.06, 0.06), z0 + wrng.uniform(-0.05, 0.05)),
                       (ac + w_ / 2 + wrng.uniform(-0.06, 0.06), z0 + h_ + wrng.uniform(-0.05, 0.05)),
                       (ac - w_ / 2 + wrng.uniform(-0.06, 0.06), z0 + h_ + wrng.uniform(-0.05, 0.05))]
                poly([S(side, a_, 0.008, z_) for a_, z_ in pts], patch)
            for k in range(3):                                                        # boards over a hole
                bz = 1.55 + k * 0.17
                fbox("x", hd * 0.62 + wrng.uniform(-0.05, 0.05), hd * 0.62 + 0.85 + wrng.uniform(-0.05, 0.05),
                     0.0, 0.025, bz, bz + 0.15, planks)
        else:
            for s0, s1 in ((-hw - 0.06, -hb - 0.2), (hb + 0.2, hw + 0.06)):
                fbox("y", s0, s1, -0.02, 0.06, 0, 1.2, stone)
            fbox("x", -hd - 0.06, hd + 0.06, -0.02, 0.06, 0, 1.2, stone)
        frame("y", -hw, hw, 1.2, STOREY, 0.0, 3, set(), door_bay=1, edges=[-hw, -hb, hb, hw])
        reveal("y", -hb, hb, 0.0, 3.0, 0.0, 0.15, timber)
        fquad("y", -hb, hb, 0.0, 3.0, -0.14, planks)
        fbox("y", -0.03, 0.03, -0.16, -0.11, 0.0, 3.0, iron)                          # the gap between the leaves
        for zz in (0.5, 1.5, 2.5):                                                    # iron straps, hinge to hinge
            fbox("y", -hb, hb, -0.16, -0.13, zz - 0.06, zz + 0.06, iron)
        brace("y", -hb + 0.12, 0.3, -0.12, 2.7, -0.16, False, 0.2)                     # Z-braces on the leaves
        brace("y", 0.12, 0.3, hb - 0.12, 2.7, -0.16, True, 0.2)
        fbox("y", -0.2, -0.08, -0.16, -0.08, 1.1, 1.4, iron)                          # ring handles
        fbox("y", 0.08, 0.2, -0.16, -0.08, 1.1, 1.4, iron)
        fbox("y", -hb - 0.22, -hb, -0.15, BEAM_OUT, 0, 3.3, timber)                     # door frame
        fbox("y", hb, hb + 0.22, -0.15, BEAM_OUT, 0, 3.3, timber)
        fbox("y", -hb - 0.22, hb + 0.22, -0.15, BEAM_OUT + 0.05, 3.0, 3.3, timber)
        fbox("y", -hb - 0.3, hb + 0.3, 0.0, 0.6, 0, 0.12, stone)                       # threshold
        ex = [-hd + (2 * hd) * i / 3 for i in range(4)]
        wins = [(ex[i] + ex[i + 1]) / 2 for i in K["u_win"]]
        wall_face("x", -hd, hd, 0.0, 1.2, 0.0, [], stone)
        wall_face("x", -hd, hd, 1.2, STOREY, 0.0, [(c - 0.3, c + 0.3, 3.0, 3.6) for c in wins], wm)
        frame("x", -hd, hd, 1.2, STOREY, 0.0, 3, set(K["u_win"]))
        for c in wins:
            window("x", c, 0.0, 3.0, 0.6, 0.6, False)

    def smithy_body():
        """Open-fronted on the camera side: posts carry the roof; stone back walls (-u and -v), a stone forge
        with a hood against the -v wall, an anvil on a stump. No painted fire: the glow is a light in the map."""
        hrng = np.random.default_rng(K["seed"] + 110)
        if village:                                       # T110: a floor of worn flags of every size, not one slab
            vv = -hd
            while vv < hd - 0.05:
                dv = min(hd - vv, hrng.uniform(0.45, 0.85))
                uu = -hw + hrng.uniform(-0.3, 0.0)
                while uu < hw - 0.05:
                    du = min(hw - uu, hrng.uniform(0.5, 1.0))
                    zt_ = hrng.uniform(0.05, 0.1)
                    hewn("flag", P(Vector((uu + du / 2, vv + dv / 2, -0.06))), P(Vector((uu + du / 2, vv + dv / 2, zt_))),
                         P(Vector((1, 0, 0))) - P(Vector((0, 0, 0))), du / 2 - 0.012, dv / 2 - 0.012, stone, hrng,
                         chamf=0.03, jit=0.01, worn=0.0, real=1.5)
                    uu += du
                vv += dv
        else:
            box(-hw, hw, -hd, hd, 0, 0.1, stone)                                       # floor
        box(-hw, -hw + 0.45, -hd, hd, 0, STOREY, stone)
        box(-hw, hw, -hd, -hd + 0.45, 0, STOREY, stone)
        for side, half, other in (("y", hw, hd), ("x", hd, hw)):
            posts = [-half + 0.2, -half / 3, half / 3, half - 0.2]
            if village:                                   # T110: the forge front hewn (Gate 13c's art lead: "plain square posts")
                along = P(S(side, 1, 0, 0)) - P(S(side, 0, 0, 0))
                hewn("plate", P(S(side, -half - 0.02, -0.19, STOREY - 0.15)), P(S(side, half + 0.02, -0.19, STOREY - 0.15)),
                     Vector((0, 0, 1)), 0.15, 0.15, timber, hrng, chamf=0.035, jit=0.012, sag=0.035, worn=0.02)
                for a in posts:
                    hewn("footing", P(S(side, a + hrng.normal(0, 0.03), -0.18, -0.08)), P(S(side, a, -0.18, hrng.uniform(0.24, 0.32))),
                         along, hrng.uniform(0.19, 0.24), hrng.uniform(0.18, 0.23), stone, hrng, chamf=0.07, jit=0.025,
                         worn=0.03, real=1.5)
                    lean = Vector((hrng.normal(0, 0.03), hrng.normal(0, 0.03), 0))
                    hewn("post", P(S(side, a, -0.19, 0.26)), P(S(side, a, -0.19, STOREY - 0.28)) + lean, along,
                         0.11 + hrng.uniform(-0.01, 0.01), 0.11 + hrng.uniform(-0.01, 0.01), timber, hrng,
                         chamf=0.03, jit=0.01, worn=0.02)
            else:
                fbox(side, -half, half, -0.34, -0.04, STOREY - 0.3, STOREY, timber)    # wall plate
            for a in (posts if not village else ()):
                fbox(side, a - 0.2, a + 0.2, -0.38, 0.02, 0, 0.3, stone)               # footing
                fbox(side, a - 0.11, a + 0.11, -0.3, -0.08, 0.3, STOREY - 0.3, timber)
            for a0, a1 in zip(posts, posts[1:]):                                       # knee braces both ends
                brace(side, a0 + 0.11, STOREY - 1.0, a0 + 0.95, STOREY - 0.3, -0.2, False)
                brace(side, a1 - 0.95, STOREY - 1.0, a1 - 0.11, STOREY - 0.3, -0.2, True)
        v0 = -hd + 0.45
        weather(soot, 0.9, STOREY + 0.3, 1.0, 0.2) if village else None             # soot over the forge
        fs = soot if village else stone
        box(-1.0, 1.0, v0, v0 + 0.7, 0, 0.9, fs)                                       # hearth
        box(-0.85, 0.85, v0 + 0.1, v0 + 0.6, 0.9, 0.98, coal)                          # dead coals
        box(-1.3, -1.0, v0, v0 + 0.75, 0, 1.9, fs)                                    # piers
        box(1.0, 1.3, v0, v0 + 0.75, 0, 1.9, fs)
        box(-1.05, 1.05, v0 + 0.65, v0 + 0.8, 1.75, 1.9, timber)                       # lintel
        box(-1.3, 1.3, v0, v0 + 0.75, 1.9, 2.5, fs)                                  # the hood, stepped
        box(-1.0, 1.0, v0, v0 + 0.6, 2.5, 3.0, fs)
        box(-0.7, 0.7, v0, v0 + 0.5, 3.0, STOREY + 0.3, fs)
        if K["sign"]:
            # T86: a hanging sign on the right-hand front post: an iron bracket 0.4 m out, a board with a horseshoe
            sa = hw / 3
            fbox("y", sa - 0.03, sa + 0.03, -0.08, 0.4, 2.5, 2.56, iron)
            fbox("y", sa - 0.02, sa + 0.02, 0.0, 0.05, 2.2, 2.56, iron)
            fbox("y", sa - 0.015, sa + 0.015, 0.1, 0.12, 2.25, 2.5, iron)
            fbox("y", sa - 0.015, sa + 0.015, 0.33, 0.35, 2.25, 2.5, iron)
            fbox("y", sa - 0.03, sa + 0.03, 0.06, 0.4, 1.8, 2.28, board)
            for k in range(9):                                                         # the horseshoe, open at the bottom
                t = math.radians(-40 + 260 * k / 8)
                cn, cz = 0.23 + 0.085 * math.cos(t), 2.03 + 0.1 * math.sin(t)
                fbox("y", sa + 0.03, sa + 0.045, cn - 0.022, cn + 0.022, cz - 0.022, cz + 0.022, iron)
        bx = 1.9                                                                       # quench trough
        box(bx, bx + 0.9, v0 + 0.1, v0 + 0.6, 0, 0.55, timber)
        box(bx + 0.06, bx + 0.84, v0 + 0.16, v0 + 0.54, 0.5, 0.52, coal)
        for lv in (-1.2, -0.3, 0.6):                                                   # work bench on the -u wall
            box(-hw + 0.45, -hw + 1.15, lv, lv + 0.1, 0, 0.85, timber)
        box(-hw + 0.45, -hw + 1.2, -1.3, 1.0, 0.85, 0.93, timber)
        sx, sy = 0.5, 0.5
        bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.28, depth=0.55, location=g2w(sx / M, sy / M, 0.275))
        bpy.context.active_object.data.materials.append(timber)
        box(sx - 0.17, sx + 0.17, sy - 0.1, sy + 0.1, 0.55, 0.65, iron)                # anvil: foot, waist, face, horn
        box(sx - 0.1, sx + 0.1, sy - 0.07, sy + 0.07, 0.65, 0.76, iron)
        box(sx - 0.38, sx + 0.3, sy - 0.12, sy + 0.12, 0.76, 0.86, iron)
        box(sx + 0.3, sx + 0.55, sy - 0.07, sy + 0.07, 0.78, 0.86, iron)

    # T89: one block, the footprint, for every house but an L (K["l_wing"]): the main range across the back (7 x 4,
    # its ridge along u: built in its own axes with u and v swapped, see BLOCK) and the cross wing at the front left
    # (4 x 4, its ridge along v, the door in the middle of its gable end), whose back end runs into the main range up
    # to its ridge, so Blender draws the valleys where the two roofs cross. The notch at the front right is open.
    # Per block: hw, hd (half sizes), o (centre, the house's metres), swap, dx (the door; None: no door), back (the
    # roof's overhang behind), vg (the +v ground floor: bay edges, window bays, door bay), vu (the +v upper storeys:
    # bays, window bays), ug, uu (the +u face, ground and upper: start, end, bays, window bays), main (the chimney,
    # the lean-to, the roof's age, the sag).
    blocks = [dict(hw=hw, hd=hd, o=(0.0, 0.0), swap=False, dx=door_u, back=EAVE, main=True,
                   vg=([-hw + (2 * hw) * i / 3 for i in range(4)], (2,), 1), vu=(3, (1,)),
                   ug=(-hd, hd, 4, tuple(K["u_win"])), uu=(-hd, hd + J, 4, tuple(K["u_win"])))]
    SD = K.get("side_door")                                                      # T129b: the door in the long +u wall
    BAYS = K.get("bays")
    if SD is not None:                                                           # (its block swapped, as an L's main range)
        blocks[0].update(hw=hd, hd=hw, swap=True, dx=None, vg=([-hd + (2 * hd) * i / 3 for i in range(4)], (1,), None),
                         ug=(-hw, hw, len(BAYS) - 1, tuple(K["u_win"])))
    if K["l_wing"] and layout == "house":
        LW = K["l_wing"]
        hm = 2 * M - 0.05                                   # both spans are 4 tiles, so the ridges meet at one height
        ovm = -hd + hm                                      # the main range's centre (v): its back wall is the house's
        ridge, vis = ovm + J / 2, ovm + hm                  # its ridge and its front wall (v)
        ouw = -hw + hm                                      # the wing's centre (u): its -u wall is the house's
        hdw, ovw = (hd - ridge) / 2, (hd + ridge) / 2       # the wing runs back to the main range's ridge
        dxw = door_u - ouw
        eg = [-hm, dxw - 0.66, dxw + 0.66, hm]              # the door's bay round it, the window in the wider one
        blocks = [
            dict(hw=hm, hd=hw, o=(0.0, ovm), swap=True, dx=None, back=EAVE, main=True,
                 vg=([-hm, 0.0, hm], tuple(LW["gable_win"]), None), vu=(2, tuple(LW["gable_win"])),
                 ug=(-hw, hw, 4, (3,)), uu=(-hw, hw + J, 4, (3,))),
            dict(hw=hm, hd=hdw, o=(ouw, ovw), swap=False, dx=dxw, back=0.0, main=False,
                 vg=(eg, (0,) if eg[1] - eg[0] >= eg[3] - eg[2] else (2,), 1), vu=(2, (0, 1)),
                 ug=(vis - ovw, hdw, 2, tuple(LW["wing_win"])), uu=(vis + J - ovw, hdw + J, 2, tuple(LW["wing_win"]))),
        ]
    sag = None
    for blk in blocks:
        hw, hd, dx = blk["hw"], blk["hd"], blk["dx"]
        BLOCK.update(o=blk["o"], swap=blk["swap"])
        wins.clear()
        if layout == "house":
            # ---- ground plan ----
            u0, u1, v0, v1 = -hw, hw + (J if storeys > 1 else 0), -hd, hd + (J if storeys > 1 else 0)
            # volumes behind the faces
            for s in range(storeys):
                z0 = s * (STOREY + FLOOR_T)
                j = J if s > 0 else 0.0
                box(-hw, hw + j - INSET, -hd, hd + j - INSET, z0 if s == 0 else z0 - FLOOR_T, z0 + STOREY,
                    stone if s == 0 and K.get("stone_ground") else plaster)          # T116: the mill's stone storey
            # plinth, in two pieces round the door
            for s0, s1 in (((-hw - PLINTH_OUT, dx - 0.8), (dx + 0.8, hw + PLINTH_OUT)) if dx is not None
                           else ((-hw - PLINTH_OUT, hw + PLINTH_OUT),)):
                fbox("y", s0, s1, -0.02, PLINTH_OUT, 0, PLINTH_H, stone)
            along_ = [-hd + 2 * hd * b / BAYS[-1] for b in BAYS] if BAYS else None        # T129b: the long wall's posts and
            dv = (along_[SD] + along_[SD + 1]) / 2 if SD is not None else None            # its door's centre
            for s0, s1 in (((-hd - PLINTH_OUT, dv - DOOR_W / 2 - 0.3), (dv + DOOR_W / 2 + 0.3, hd + PLINTH_OUT)) if dv is not None
                           else ((-hd - PLINTH_OUT, hd + PLINTH_OUT),)):
                fbox("x", s0, s1, -0.02, PLINTH_OUT, 0, PLINTH_H, stone)
            # ---- ground floor faces ----
            gz0, gz1 = 0.0, STOREY - (FLOOR_T if storeys > 1 else 0.0)
            wy = [(dx - DOOR_W / 2, dx + DOOR_W / 2, DOOR_SILL, DOOR_SILL + DOOR_H)] if dx is not None else []
            # +v face: three bays (door in the middle one), one window on the right (T89: the block's bays)
            ey, vwin, dbay = blk["vg"]
            wcs = [(ey[i] + ey[i + 1]) / 2 for i in vwin]
            wc = wcs[-1]
            for c in wcs:
                wy.append((c - WIN_W / 2, c + WIN_W / 2, SILL_G, SILL_G + WIN_H))
            gmat0 = stone if K.get("stone_ground") else plaster                 # T116: rubble, no frame, on the mill
            wall_face("y", -hw, hw, gz0, gz1, 0.0, wy, gmat0)
            if not K.get("stone_ground"):
                frame("y", -hw, hw, PLINTH_H, gz1, 0.0, len(ey) - 1, set(vwin), door_bay=dbay, edges=ey)
            if dx is not None:
                door("y", dx, 0.0)
            for i, c in zip(vwin, wcs):
                window("y", c, 0.0, SILL_G, shutters=ey[i + 1] - ey[i] >= 2.0)          # T89: none in a narrow bay
            # +u face: four bays, windows in the first and third (T89: the block's span, bays and windows)
            A0, A1, nb, uwin = blk["ug"]
            ex = along_ or [A0 + (A1 - A0) * i / nb for i in range(nb + 1)]
            wx = []
            for i in uwin:
                c = (ex[i] + ex[i + 1]) / 2
                wx.append((c - WIN_W / 2, c + WIN_W / 2, SILL_G, SILL_G + WIN_H))
            if dv is not None:
                wx.append((dv - DOOR_W / 2, dv + DOOR_W / 2, DOOR_SILL, DOOR_SILL + DOOR_H))
            wall_face("x", -hd, hd, gz0, gz1, 0.0, wx, gmat0)
            if not K.get("stone_ground"):
                frame("x", A0, A1, PLINTH_H, gz1, 0.0, nb, set(uwin), door_bay=SD, edges=ex)
            if dv is not None:
                door("x", dv, 0.0)
                hall_front(dv, [ex[i] for i in K["shields"]])
            for i in uwin:
                window("x", (ex[i] + ex[i + 1]) / 2, 0.0, SILL_G)
            # ---- upper storeys, jettied on the two visible faces ----
            for s in range(1, storeys):
                z0 = s * (STOREY + FLOOR_T)
                z1 = z0 + STOREY - (FLOOR_T if s < storeys - 1 else 0)
                zf = z0 - FLOOR_T
                # floor structure: rim board and joist ends standing out beneath it
                box(-hw, hw + J, -hd, hd + J, zf, z0, timber)
                clad = K.get("boarded")                                                  # T194: boards over the joists' ends
                for a in np.arange(-hw + 0.3, hw + J, 0.55) if not clad else ():
                    fbox("y", a - 0.06, a + 0.06, 0.0, J + 0.07, zf - 0.13, z0, timber)
                for a in np.arange(-hd + 0.3, hd + J, 0.55) if not clad else ():
                    fbox("x", a - 0.06, a + 0.06, 0.0, J + 0.07, zf - 0.13, z0, timber)
                fbox("y", -hw, hw + J + 0.05, J - 0.12, J + 0.05, zf - 0.2, zf, timber)           # bearers under the rim
                fbox("x", -hd, hd + J + 0.05, J - 0.12, J + 0.05, zf - 0.2, zf, timber)
                # +v face: window above the right-hand window, three bays (T89: the block's bays)
                A0, A1 = -hw, hw + J
                nv, vw = blk["vu"]
                ey = [A0 + (A1 - A0) * i / nv for i in range(nv + 1)]
                cs = [(ey[i] + ey[i + 1]) / 2 for i in vw]
                oy = [(c - WIN_W / 2, c + WIN_W / 2, z0 + SILL_U, z0 + SILL_U + WIN_H) for c in cs]
                if clad:                                         # T194: the studs' dark behind the boards; the landing's doorway, the loft's window
                    more = mill_house.openings(hw, STOREY, FLOOR_T, top)
                    oy += [more["door"], more["loft"]]
                    fquad("y", more["door"][0], more["door"][1], more["door"][2], more["door"][3], J - 0.24, mat_colour("dark", (0.006, 0.005, 0.005), 1.0))
                nf, rec = (J + 0.05, 0.11) if clad else (J, None)       # the boards' face; a boarded wall is thin
                wall_face("y", A0, A1, z0, z1, J - 0.1 if clad else J, [o for o in oy if o[2] < z1], plaster)
                if not clad:
                    frame("y", A0, A1, z0, z1, J, nv, set(vw))
                for c in cs:
                    window("y", c, nf, z0 + SILL_U, rec=rec)
                if clad:
                    a0, a1, zs0, zs1 = more["loft"]
                    window("y", (a0 + a1) / 2, nf, zs0, a1 - a0, zs1 - zs0, rec=rec)
                    a0, a1, zs0, zs1 = more["door"]
                    reveal("y", a0, a1, zs0, zs1, nf, 0.27, casing)
                    for q0, q1 in ((a0 - 0.1, a0), (a1, a1 + 0.1)):
                        fbox("y", q0, q1, J - 0.02, nf + 0.05, zs0 - 0.02, zs1 + 0.1, casing)
                    fbox("y", a0 - 0.14, a1 + 0.14, J - 0.02, nf + 0.07, zs1, zs1 + 0.13, casing)
                # +u face: four bays, windows over the ones below
                B0, B1, nb, uwin = blk["uu"]
                ex = [B0 + (B1 - B0) * i / nb for i in range(nb + 1)]
                wl = [((ex[i] + ex[i + 1]) / 2) for i in uwin]
                ox = [(c - WIN_W / 2, c + WIN_W / 2, z0 + SILL_U, z0 + SILL_U + WIN_H) for c in wl]
                wall_face("x", -hd, B1, z0, z1, J - 0.1 if clad else J, ox, plaster)
                if not clad:
                    frame("x", B0, B1, z0, z1, J, nb, set(uwin))
                for c in wl:
                    window("x", c, nf, z0 + SILL_U, rec=rec)
            if K["sign"] and dx is not None:
                # hanging sign on an iron bracket by the door
                sa = dx + 1.0
                fbox("y", sa - 0.03, sa + 0.03, 0.0, 0.85, 2.3, 2.36, iron)
                fbox("y", sa - 0.02, sa + 0.02, 0.0, 0.1, 2.0, 2.36, iron)
                fbox("y", sa - 0.02, sa + 0.02, 0.8, 0.84, 2.0, 2.3, iron)
                fbox("y", sa - 0.03, sa + 0.03, 0.3, 0.8, 1.65, 2.1, board)
                fbox("y", sa - 0.035, sa + 0.035, 0.28, 0.82, 1.62, 1.66, iron)
            if K["worn"]:
                if dx is not None:                                       # T89: the hood, lantern and woodpile go with the door
                    side_free = -1 if wc > dx else 1                     # the door's side away from the window
                    # hood over the door: a pent roof of planks on two brackets, 0.5 m deep
                    zh = 2.75 if J == 0 else 2.5                         # under a jetty it must clear the joists
                    hh = 0.75
                    sprofile("y", dx - hh, dx + hh, [(-0.02, zh), (0.52, zh - 0.2), (0.52, zh - 0.14), (-0.02, zh + 0.06)], planks)
                    for a in (dx - hh + 0.06, dx + hh - 0.12):
                        sprofile("y", a, a + 0.06, [(0.0, zh - 0.02), (0.0, zh - 0.5), (0.45, zh - 0.17)], timber)
                    # lantern on an iron bracket beside the door
                    la = dx + side_free * 0.95
                    if not K["sign"] and K.get("lamp", True):          # T91: a kit piece may have no lantern (lamp=False)
                        fbox("y", la - 0.02, la + 0.02, 0.0, 0.36, 2.28, 2.32, iron)
                        fbox("y", la - 0.02, la + 0.02, 0.0, 0.05, 1.95, 2.32, iron)
                        fbox("y", la - 0.015, la + 0.015, 0.2, 0.36, 2.0, 2.28, iron)
                        fbox("y", la - 0.01, la + 0.01, 0.34, 0.36, 2.0, 2.3, iron)
                        fbox("y", la - 0.08, la + 0.08, 0.27, 0.43, 1.96, 1.99, iron)                      # lantern: base, glass, cap
                        fbox("y", la - 0.06, la + 0.06, 0.29, 0.41, 1.99, 2.17, lamp)
                        LANTERN["glass"] = P(S("y", la, 0.35, 2.08))                                       # T90: the glass's centre, world space
                        fbox("y", la - 0.09, la + 0.09, 0.26, 0.44, 2.17, 2.2, iron)
                        fbox("y", la - 0.05, la + 0.05, 0.3, 0.4, 2.2, 2.26, iron)
                    # a firewood stack beside the door: about 1.2 m long, 1.1 m high, 0.3 m deep, logs end-on
                    # (T89: shorter where the corner is nearer, as on an L's wing)
                    pa1 = dx + side_free * 0.85
                    room = hw - 0.1 - pa1 if side_free > 0 else pa1 + hw - 0.1
                    pa0 = pa1 + side_free * min(1.2, room)
                    pa0, pa1 = min(pa0, pa1), max(pa0, pa1)
                    ncol = round((pa1 - pa0 - 0.14) / 0.1325) + 1
                    gdir = (g2w(0, 1, 0) - g2w(0, 0, 0)).normalized()
                    log = end_logs(K["seed"] + 41)
                    lrng = np.random.default_rng(K["seed"] + 40)
                    for r in range(9):
                        for c in range(ncol):
                            if r >= 6 and lrng.random() < 0.3 * (r - 5):
                                continue
                            a = pa0 + 0.07 + c * (pa1 - pa0 - 0.14) / (ncol - 1) + lrng.normal(0, 0.008)
                            log(P(Vector((a, hd + 0.24 + lrng.uniform(-0.02, 0.02), 0.07 + r * 0.123 + (0.06 if c % 2 else 0)))), gdir,
                                0.062 + lrng.uniform(-0.01, 0.008), 0.3 - lrng.uniform(0, 0.06))
                    for a in (pa0 - 0.03, pa1 + 0.03):                                  # the two stakes
                        fbox("y", a - 0.035, a + 0.035, 0.34, 0.41, 0, 1.1, timber)
                if K["ladder"]:
                    # T86: a ladder against the eaves of the +u face, its foot 0.4 m out, between two windows
                    lv = (ex[3] + ex[4]) / 2
                    zt_l = top - 0.55
                    n_at = lambda z: 0.43 - 0.35 * z / zt_l                        # the rail's centre: 0.43 m out at the foot
                    for rv in (lv - 0.22, lv + 0.22):
                        sprofile("x", rv - 0.03, rv + 0.03, [(0.4, 0.0), (0.46, 0.0), (n_at(zt_l) + 0.03, zt_l), (n_at(zt_l) - 0.03, zt_l)], timber)
                    for k in range(1, int(zt_l / 0.3) + 1):
                        zz = k * 0.3 - 0.1
                        fbox("x", lv - 0.22, lv + 0.22, n_at(zz) - 0.025, n_at(zz) + 0.025, zz - 0.02, zz + 0.02, timber)
                # run-off streaks: under every sill, and from under the eaves
                for sd, ac, n, sill, ww in wins:
                    lo = max(sill - 0.07 - 0.95, PLINTH_H + 0.02 if sill < STOREY else STOREY + FLOOR_T + 0.1)
                    if not (K.get("boarded") and sill > STOREY):                          # T194: the boards wear their own (`wet`)
                        fquad_uv(sd, ac - ww / 2 - 0.06, ac + ww / 2 + 0.06, lo, sill - 0.07, n + 0.012, streak)
                if not K.get("boarded"):
                    fquad_uv("y", -hw, hw, top - 1.0, top, J + 0.012, streak)
                    fquad_uv("x", -hd, hd, top - 1.0, top, J + 0.012, streak)
        elif layout == "warehouse":
            warehouse_body()
        else:
            smithy_body()
        # ---- roof: ridge along v, gable on the short faces ----
        z_wall = top
        ru0, ru1 = -hw, hw + J
        um = (ru0 + ru1) / 2
        zr = z_wall + (ru1 - ru0) / 2 * math.tan(PITCH)
        ze = z_wall - EAVE * math.tan(PITCH)
        rv0, rv1 = -hd - blk["back"], hd + J + EAVE
        if blk["main"]:                                                          # the sag follows the main range's ridge
            sag = ((rv0 + blk["o"][0], rv1 + blk["o"][0]), "u") if blk["swap"] else ((rv0, rv1), "v")
        pant = K["roof_tex"] == "pantile"                                          # T116: the mill's clay pantiles
        shing = K["roof_tex"] == "silver"                                          # T194: the mill's split shingles
        boards = village and not thatchm and not turfm and not pant and not shing  # kit pilot: modelled boards
        if pant:
            pantile_age(roofm, ze, ze + (zr - ze) / 3)                               # tone per tile; moss, lichen low
        elif boards and village:
            board_age(roofm)                                                         # T110: per board tone, moss low
        elif layout == "smithy" and village and K["worn"]:
            roof_age(roofm, ze, ze + (zr - ze) / 3)                                  # T86: the plank roof weathered and mossy
        if thatchm:
            if village and blk["main"]:
                roof_age(thatchm, ze, ze + (zr - ze) / 3)                            # T86: age and moss on the lowest third
            # T189: laid THATCH_UP over the plane through the wall's top corner: on that plane the wall plate stood through the
            # straw (a black pole along every eave) and the wall behind it as a white stripe on the far slope
            thatch_roof(thatchm, K["seed"] + (0 if blk["main"] else 7), ru0, ru1, um, rv0, rv1, zr + THATCH_UP, ze + THATCH_UP, PITCH, EAVE)
            if K["l_wing"] and not blk["main"]:
                valley_thatch(thatchm, K["seed"] + 9, um + blk["o"][0], blocks[0]["o"][1] + um, zr + THATCH_UP, ze + THATCH_UP, PITCH)
        if turfm:
            turf_roof(turfm, mat_colour("earth", (0.075, 0.05, 0.035), 1.0), K["seed"], ru0, ru1, um, rv0, rv1, zr, ze, PITCH, EAVE)
            eave_log = mat_image("eave_log", K["timber_tex"], rough=0.8)
            for sg, ue in ((-1, ru0 - EAVE), (1, ru1 + EAVE)):                                   # a log along each eave
                bpy.ops.mesh.primitive_cylinder_add(vertices=10, radius=0.1, depth=rv1 - rv0 + 0.1,
                                                    location=P(Vector((ue + sg * 0.1, (rv0 + rv1) / 2, ze - 0.05))))
                lo = bpy.context.active_object
                lo.data.materials.append(eave_log)
                lo.rotation_euler = Vector((0, 0, 1)).rotation_difference((g2w(0, 1, 0) - g2w(0, 0, 0)).normalized()).to_euler()
        for sgn, ue in (() if (thatchm or turfm) else ((-1, ru0 - EAVE), (1, ru1 + EAVE))):
            # kit: under the boards a thin deck 0.1 m down, so crooked()'s warp (coarser on the deck) never pokes it through
            d0, rt = (0.1, 0.05) if boards or pant or shing else (0.0, ROOF_T)
            back = 0.2 if boards or pant or shing else 0.0                                         # T110: the deck stops short of the
            ud, zd = ue - sgn * back * math.cos(PITCH), ze + back * math.sin(PITCH)  # ragged eave, out of sight under it
            prof = [(ud, zd - d0 / math.cos(PITCH)), (um, zr - d0 / math.cos(PITCH)), (um, zr - (d0 + rt) / math.cos(PITCH)),
                    (ud, zd - (d0 + rt) / math.cos(PITCH))]
            extrude([Vector((a, rv0, z)) for a, z in prof], Vector((0, rv1 - rv0, 0)), timber)
            nrm = Vector((sgn * math.sin(PITCH), 0, math.cos(PITCH))) * 0.012
            slope = math.hypot(abs(um - ue), zr - ze)
            pts = [Vector((ue, rv0, ze)), Vector((um, rv0, zr)), Vector((um, rv1, zr)), Vector((ue, rv1, ze))]
            if not boards and not pant and not shing:
                poly([p + nrm for p in pts], roofm, [(0, 0), (0, slope / 2.1), ((rv1 - rv0) / 2.1, slope / 2.1), ((rv1 - rv0) / 2.1, 0)])
        if boards:
            board_roof(roofm, K["seed"] + (0 if blk["main"] else 7), ru0, ru1, um, rv0, rv1, zr, ze, PITCH, EAVE)
        if pant:
            pantile_roof(roofm, mat_colour("mortar", (0.2, 0.19, 0.17), 0.95), K["seed"] + (0 if blk["main"] else 7),
                         ru0, ru1, um, rv0, rv1, zr, ze, PITCH, EAVE)
        elif shing:
            mill_house.shingle_roof(sys.modules[__name__], K["seed"], ru0, ru1, um, rv0, rv1, zr, ze, PITCH, EAVE, casing)
            face = lambda side, a, n, z: P(S(side, a, n, z))
            mill_house.clad(sys.modules[__name__], face, hw, hd, STOREY + FLOOR_T, top, um, zr, math.tan(PITCH), oy, ox, K["seed"])
            mill_house.trim(sys.modules[__name__], face, hw, hd, STOREY + FLOOR_T, top, casing, K["seed"])
            mill_house.landing(sys.modules[__name__], face, STOREY + FLOOR_T, K["seed"], casing)
        elif not thatchm and not turfm:
            box(um - 0.12, um + 0.12, rv0 - 0.1, rv1 + 0.1, zr - 0.04, zr + 0.14, timber)           # ridge board
        for vv, sgn in ((hd + J - (0.2 if shing else 0.0), 1), (-hd, -1)):                         # gable walls
            tri = [Vector((ru0, vv, z_wall - 0.05)), Vector((ru1, vv, z_wall - 0.05)), Vector((um, vv, zr - 0.3))]
            extrude(tri, Vector((0, -0.25 * sgn, 0)), gmat[sgn])
        if K["gable_timbers"]:
            # gable timbers on the visible end: king post, two struts, collar
            gh = zr - z_wall
            fbox("y", um - 0.09, um + 0.09, J, J + BEAM_OUT, z_wall, zr - 0.35, timber)
            for sgn in (-1, 1):
                a0, a1 = um + sgn * 1.9, um + sgn * 0.1
                brace("y", min(a0, a1), z_wall, max(a0, a1), z_wall + gh * 0.5, J, sgn > 0)
            fbox("y", um - 1.0, um + 1.0, J, J + BEAM_OUT, z_wall + gh * 0.62, z_wall + gh * 0.62 + 0.14, timber)
        if K["hoist"]:                       # loft hatch and the hoist beam under the gable
            hz = z_wall + 0.9
            fbox("y", um - 0.65, um + 0.65, -0.03, 0.08, hz - 0.12, hz + 1.3, timber)
            fquad("y", um - 0.52, um + 0.52, hz, hz + 1.1, 0.1, planks)
            fbox("y", um - 0.52, um + 0.52, 0.1, 0.13, hz + 0.5, hz + 0.58, iron)
            bz = zr - 0.55
            fbox("y", um - 0.08, um + 0.08, -0.05, 1.5, bz, bz + 0.2, timber)             # the beam
            brace("y", um - 0.06, bz - 0.7, um + 0.06, bz, 0.0, False, 0.12)
            fbox("y", um - 0.08, um + 0.08, 1.3, 1.5, bz - 0.14, bz, iron)                # pulley
            fbox("y", um - 0.012, um + 0.012, 1.39, 1.41, bz - 1.5, bz - 0.14, iron)      # rope
            fbox("y", um - 0.06, um + 0.06, 1.34, 1.46, bz - 1.65, bz - 1.5, iron)        # hook
        if K.get("louvre"):                  # T129b: a boarded smoke louvre astride the ridge, slats on its two seen sides
            lv, lu, lh, soot_ = 0.62, 0.45, 0.8, mat_colour("louvre_dark", (0.02, 0.018, 0.016), 1.0)
            zb = zr - lu * math.tan(PITCH) - 0.1
            vc = -hd * 0.22
            box(um - lu + 0.06, um + lu - 0.06, vc - lv + 0.06, vc + lv - 0.06, zb, zr + lh, soot_)
            for uu in (um - lu, um + lu):
                for vv in (vc - lv, vc, vc + lv):
                    box(uu - 0.055, uu + 0.055, vv - 0.055, vv + 0.055, zb, zr + lh, timber)
            for k in range(5):
                z = zr + 0.0 + k * 0.155
                box(um - lu - 0.03, um + lu + 0.03, vc + lv - 0.02, vc + lv + 0.04, z, z + 0.085, planks)
                box(um + lu - 0.02, um + lu + 0.04, vc - lv - 0.03, vc + lv + 0.03, z, z + 0.085, planks)
            for z in (zb + 0.1, zr + lh - 0.06):
                box(um - lu - 0.05, um + lu + 0.05, vc + lv - 0.04, vc + lv + 0.06, z, z + 0.09, timber)
                box(um + lu - 0.04, um + lu + 0.06, vc - lv - 0.05, vc + lv + 0.05, z, z + 0.09, timber)
            lr, le = zr + lh + 0.42, zr + lh - 0.06
            for sgn in (-1, 1):                                                 # its own little board roof
                ue = um + sgn * (lu + 0.24)
                n = 6
                for k in range(n):
                    v0 = vc - lv - 0.2 + (2 * lv + 0.4) * k / n
                    v1 = vc - lv - 0.2 + (2 * lv + 0.4) * (k + 1) / n - 0.015
                    dz = 0.012 * (k % 2)
                    extrude([Vector((ue, v0, le + dz)), Vector((um, v0, lr + dz)), Vector((um, v0, lr + dz - 0.04)),
                             Vector((ue, v0, le + dz - 0.04))], Vector((0, v1 - v0, 0)), planks)
            box(um - 0.07, um + 0.07, vc - lv - 0.24, vc + lv + 0.24, lr - 0.03, lr + 0.07, timber)
        if K["chimney"] and blk["main"]:
            # chimney: stone, rising above the ridge at the back (T89: an L's, near its main range's +u gable end)
            cv = hd - K["chim_v"] if blk["swap"] else -hd + K["chim_v"]
            if village:
                weather(chim, zr + CHIM_ABOVE - 0.6, zr + CHIM_ABOVE + 0.1, 1.0, 0.4)      # soot on the chimney top
            cm = chim if village else stone
            if village:
                stone_chimney(P, um, cv, CHIM_W / 2, CHIM_D / 2, zr - 0.9, zr + CHIM_ABOVE, cm, mat_colour("flue", (0.012, 0.011, 0.01), 1.0), K["seed"] + 60)
            else:
                box(um - CHIM_W / 2, um + CHIM_W / 2, cv - CHIM_D / 2, cv + CHIM_D / 2, z_wall - 0.5, zr + CHIM_ABOVE, cm)
                box(um - CHIM_W / 2 - 0.07, um + CHIM_W / 2 + 0.07, cv - CHIM_D / 2 - 0.07, cv + CHIM_D / 2 + 0.07, zr + CHIM_ABOVE - 0.14, zr + CHIM_ABOVE, cm)
        if K["dormer"] and blk["main"]:      # one dormer on the camera-side (+u) slope
            tn = math.tan(PITCH)
            roof_z = lambda u: ze + (ru1 + EAVE - u) * tn
            ex4 = [-hd + (2 * hd) * i / 4 for i in range(5)]
            vd, half = (ex4[2] + ex4[3]) / 2, 0.65
            uf = hw - 0.3
            zf = roof_z(uf)
            zeD, zrD = zf + 1.25, zf + 1.7
            wall_face("x", vd - half, vd + half, zf, zeD, uf - hw, [(vd - 0.3, vd + 0.3, zf + 0.25, zf + 0.95)], plaster)
            poly([S("x", vd - half, uf - hw, zeD), S("x", vd + half, uf - hw, zeD), S("x", vd, uf - hw, zrD)], plaster, [(0, 0), (1, 0), (0.5, 0.4)])
            window("x", vd, uf - hw, zf + 0.25, 0.6, 0.7, False)
            u_eave = ru1 + EAVE - (zeD - ze) / tn
            u_end = ru1 + EAVE - (zrD - ze) / tn
            for sg in (-1, 1):
                poly([Vector((uf, vd + sg * half, zf)), Vector((uf, vd + sg * half, zeD)), Vector((u_eave, vd + sg * half, zeD))], plaster, [(0, 0), (0, 1), (1, 1)])
                pts = [Vector((uf + 0.15, vd + sg * (half + 0.12), zeD - 0.05)), Vector((u_end, vd + sg * (half + 0.12), zeD - 0.05)),
                       Vector((u_end, vd, zrD + 0.05)), Vector((uf + 0.15, vd, zrD + 0.05))]
                poly(pts, roofm, [(0, 0), (1.5, 0), (1.5, 0.6), (0, 0.6)])
            fbox("x", vd - 0.05, vd + 0.05, uf - hw + 0.15, uf - hw - 0.05, zrD, zrD + 0.08, timber)
        if K["leanto"] and blk["main"]:      # log store against the +u wall, at the back (T89: an L's main range's +u gable end)
            ls, half = ("y", hw) if blk["swap"] else ("x", hd)
            lv0, lv1, dep = -half + 0.15, -half + 2.05, 1.5
            for a in (lv0, lv1 - 0.14):
                fbox(ls, a, a + 0.14, dep - 0.14, dep, 0, 1.65, timber)
            poly([S(ls, lv0 - 0.1, 0, 2.05), S(ls, lv0 - 0.1, dep + 0.2, 1.62), S(ls, lv1 + 0.1, dep + 0.2, 1.62),
                  S(ls, lv1 + 0.1, 0, 2.05)], planks)
            rng = np.random.default_rng(K["seed"] + 7)
            log, out_ = end_logs(K["seed"] + 8), (P(S(ls, 0, 1, 0)) - P(S(ls, 0, 0, 0))).normalized()
            for r in range(6):                              # T189: round logs, end-on, their row ends uneven
                for c in range(8 if r % 2 == 0 else 7):
                    if r >= 4 and rng.random() < 0.3 * (r - 3):
                        continue
                    ln = dep - 0.24 - rng.uniform(0, 0.16)
                    log(P(S(ls, lv0 + 0.2 + (0.0 if r % 2 == 0 else 0.11) + c * 0.218 + rng.normal(0, 0.012), 0.06 + ln / 2, 0.1 + r * 0.185)), out_,
                        rng.uniform(0.085, 0.112), ln)
        if K["norse"]:
            # crossed gable boards on the visible end: a board along each verge, the two crossing 0.6 m above the ridge,
            # their ends cut in a simple curl (a spiral, no heads or runes)
            vn = J + EAVE + 0.01
            for sg in (-1, 1):
                ue = um + sg * (um - ru0 + EAVE + 0.04)
                du, dz = um - ue, zr - ze
                ln = math.hypot(du, dz)
                du, dz = du / ln, dz / ln
                nx, nz = sg * abs(dz), abs(du)                                    # out of the slope
                off = 0.13                                                        # rides on the sod edge
                start = (ue - du * 0.05 + nx * off, ze - dz * 0.05 + nz * off)
                cross = (um + du * 0.6 + nx * off, zr + dz * 0.6 + nz * off)
                cl = [(start[0] + (cross[0] - start[0]) * k / 6, start[1] + (cross[1] - start[1]) * k / 6) for k in range(7)]
                ang0 = math.atan2(dz, du)
                dth = math.radians(250) / 12
                pos = cross
                for k in range(1, 13):                                            # the curl, tightening
                    ang = ang0 + sg * k * dth
                    ds = (0.15 - 0.09 * k / 12) * dth
                    pos = (pos[0] + math.cos(ang) * ds * 6, pos[1] + math.sin(ang) * ds * 6)
                    cl.append(pos)
                for i, (q0, q1) in enumerate(zip(cl, cl[1:])):
                    ex, ez = q1[0] - q0[0], q1[1] - q0[1]
                    el = math.hypot(ex, ez) or 1.0
                    wd0 = 0.1 if i < 6 else 0.1 - 0.05 * (i - 5) / 12
                    px, pz = -ez / el * wd0, ex / el * wd0
                    fslab("y", [(q0[0] + px, q0[1] + pz), (q1[0] + px, q1[1] + pz), (q1[0] - px, q1[1] - pz), (q0[0] - px, q0[1] - pz)],
                          vn, vn + 0.06, timber)
    BLOCK.update(o=(0.0, 0.0), swap=False)
    if K["crook"]:
        crooked(K["crook"], K["seed"], K["sag"], sag[0], ze - 0.3, sag[1])
    if K.get("wheel"):                                   # T180: after the warp: its foundation, the wheel's lantern and shadow
        import mill
        mill.at_house(sys.modules[__name__], hw, hd, K["foot_tex"], iron, lamp)
    return zr + CHIM_ABOVE


def pantile_roof(mat, mortar, seed, ru0, ru1, um, rv0, rv1, zr, ze, pitch, eave):
    """T116, the mill (owner: "Clay pantiles"): modelled S-shaped clay pantiles in courses on the deck, each a wide pan
    and a narrow roll lapping the next tile's pan, its tail lifted on the course below; sizes and set varying a little,
    a few slipped, cracked or patched (a fresher tile), the eave ragged; the ridge half-round tiles bedded in mortar.
    Every vertex carries `tone` (the tile's colour) and `up` (0 at the eave, 1 at the ridge) for pantile_age(); each tile
    wears its own patch of the photo. Same coordinates as board_roof()."""
    rng = np.random.default_rng(seed + 211)
    M = TILE_M * math.sqrt(2)
    rm = mat.get("real_m", 4.0)
    TW, GAUGE, LIFT, TT, PAN, ROLL, NP = 0.25, 0.28, 0.012, 0.016, 0.022, 0.034, 12
    prof = []                                                                 # across a tile: pan, then the roll
    for i in range(NP + 1):
        t = i / NP * 1.08                                                     # the roll laps 8% over the next pan
        prof.append((t, -PAN * math.sin(math.pi * t / 0.62) if t <= 0.62 else ROLL * math.sin(math.pi * (t - 0.62) / 0.46)))
    span = rv1 - rv0
    ntile = int(math.ceil(span / TW))
    for sgn, ue in ((-1, ru0 - eave), (1, ru1 + eave)):
        n = Vector((sgn * math.sin(pitch), 0.0, math.cos(pitch)))
        up = Vector((um - ue, 0.0, zr - ze))
        L = up.length
        up /= L
        V, F, UV, TONE, UP = [], [], [], [], []

        def tile(v0, w, s0, s1, lift0, tone, skew=0.0, drop=0.0):
            """One pantile from s0 (its tail, lifted lift0 on the course below) to s1 along the slope, v0..v0 + w across."""
            first = len(V)
            u0, w0 = rng.uniform(0, 1), rng.uniform(0, 1)
            for row, (s, lift) in enumerate(((s0, lift0), (s1, LIFT))):
                for t, z in prof:
                    vv = v0 + t * w + skew * row
                    V.append(P2(Vector((ue, vv, ze)) + up * s + n * (lift + z - drop), M))
                    UV.append((u0 + t * w / rm * sgn, w0 + s / rm))
                    TONE.append(tone)
                    UP.append(min(1.0, max(0.0, s / L)))
            for t, z in prof:                                                 # the tail's edge, the tile's thickness
                V.append(P2(Vector((ue, v0 + t * w, ze)) + up * s0 + n * (lift0 + z - drop - TT), M))
                UV.append((u0 + t * w / rm, w0 + s0 / rm))
                TONE.append(tuple(c * 0.7 for c in tone[:3]) + (1.0,))
                UP.append(min(1.0, max(0.0, s0 / L)))
            m = NP + 1
            for i in range(NP):
                for q in ((first + i, first + i + 1, first + m + i + 1, first + m + i),
                          (first + 2 * m + i, first + 2 * m + i + 1, first + i + 1, first + i)):
                    F.append(q if sgn > 0 else q[::-1])

        def clay():
            v = rng.uniform(0.76, 1.0) * (0.72 if rng.random() < 0.07 else 1.0)         # a few over-burnt, dark
            warm = rng.uniform(0.0, 0.08)                                       # (draft 3, owner: "Redder clay")
            return (v * (1.0 + warm), v, v * (1.0 - 1.3 * warm), 1.0)

        k = 0
        while True:
            s_t = -0.06 + k * GAUGE + rng.uniform(-0.025, 0.025)                  # draft 2: uneven courses
            if s_t > L - 0.12:
                break
            drift = rng.uniform(-0.04, 0.04)
            for i in range(ntile):
                w = TW * rng.uniform(0.96, 1.04)
                v0 = rv0 + i * TW + drift + rng.uniform(-0.012, 0.012)
                if v0 + w * 0.6 > rv1:
                    break
                s0 = s_t - (rng.uniform(0.0, 0.13) if k == 0 else rng.uniform(-0.015, 0.015))   # a ragged eave
                s1 = min(L - 0.01, s0 + rng.uniform(0.36, 0.40))
                lift0 = LIFT + (0.006 if k == 0 else TT + 0.006) + rng.uniform(0, 0.014)
                tone, skew, r = clay(), rng.normal(0, 0.006), rng.random()
                if r < 0.015 and 0 < k and s_t < L - 0.6:                     # gone: the dark deck shows
                    continue
                if r < 0.05 and k > 0:                                        # slipped: down the slope, askew
                    sl = rng.uniform(0.06, 0.14)
                    tile(v0, w, s0 - sl, s1 - sl, lift0 + 0.01, tuple(c * 0.9 for c in tone[:3]) + (1.0,),
                         rng.choice((-1, 1)) * rng.uniform(0.02, 0.04))
                elif r < 0.08:                                                # cracked across: two pieces, one sunk
                    sc_ = s0 + (s1 - s0) * rng.uniform(0.35, 0.65)
                    tile(v0, w, s0, sc_ - 0.006, lift0, tone, skew, 0.008)
                    tile(v0, w, sc_ + 0.006, s1, LIFT + 0.004, tone, skew)
                elif r < 0.1:                                                 # patched: a fresher tile, dull
                    tile(v0, w, s0, s1, lift0, (rng.uniform(1.0, 1.1), rng.uniform(0.86, 0.94), rng.uniform(0.74, 0.82), 1.0), skew)
                elif r < 0.24 and k == 0:                                     # broken short at the eave
                    tile(v0, w, s0 + rng.uniform(0.06, 0.2), s1, lift0, tone, skew)
                else:
                    tile(v0, w, s0, s1, lift0, tone, skew)
            k += 1
        o = mesh_from("pantiles", V, F, mat, lambda q: UV[q])
        ta = o.data.color_attributes.new("tone", "FLOAT_COLOR", "POINT")
        ta.data.foreach_set("color", [c for t in TONE for c in t])
        ua = o.data.attributes.new("up", "FLOAT", "POINT")
        ua.data.foreach_set("value", UP)
    # the ridge: half-round tiles, each lapping the next, bedded in a ragged fillet of mortar along both slopes
    V, F, UV, TONE, UP = [], [], [], [], []
    R, RL, NA = 0.13, 0.34, 10
    v = rv0 - 0.04
    while v < rv1 - 0.04:
        ln = min(RL * rng.uniform(0.96, 1.04), rv1 + 0.03 - v)
        tone = tuple(c * 0.92 for c in (rng.uniform(0.85, 1.1),) * 3) + (1.0,)
        tilt, du = rng.normal(0, 0.006), rng.normal(0, 0.006)
        first = len(V)
        for e, vv in enumerate((v, v + ln)):
            for a in range(NA + 1):
                th = math.radians(-14 + 208 * a / NA)
                for rr in (R, R - 0.016):
                    V.append(P2(Vector((um + du + rr * math.cos(th), vv, zr + 0.03 + tilt * e + rr * math.sin(th))), M))
                    UV.append((a / NA * 0.3, vv / rm))
                    TONE.append(tone)
                    UP.append(1.0)
        m = 2 * (NA + 1)
        for a in range(NA):
            i0, i1 = first + 2 * a, first + 2 * (a + 1)
            F.append((i0, i1, i1 + m, i0 + m))                                # outside
            F.append((i0 + 1, i0 + 1 + m, i1 + 1 + m, i1 + 1))                # inside
            F.append((i0, i0 + 1, i1 + 1, i1))                                # the end facing -v
            F.append((i0 + m, i1 + m, i1 + 1 + m, i0 + 1 + m))                # the end facing +v
        v += max(ln - 0.035, 0.06)
    o = mesh_from("ridge", V, F, mat, lambda q: UV[q])
    ta = o.data.color_attributes.new("tone", "FLOAT_COLOR", "POINT")
    ta.data.foreach_set("color", [c for t in TONE for c in t])
    ua = o.data.attributes.new("up", "FLOAT", "POINT")
    ua.data.foreach_set("value", UP)
    V, F = [], []
    tn = math.tan(pitch)
    for sgn in (-1, 1):
        nv = int((rv1 - rv0) / 0.12) + 1
        for i in range(nv + 1):
            vv = rv0 + (rv1 - rv0) * i / nv
            reach = 0.17 + rng.uniform(0.0, 0.07)
            V.append(P2(Vector((um + sgn * 0.08, vv, zr + 0.06)), M))
            V.append(P2(Vector((um + sgn * reach, vv, zr - reach * tn + LIFT + 0.03)), M))
        b = len(V) - 2 * (nv + 1)
        for i in range(nv):
            q = (b + 2 * i, b + 2 * i + 2, b + 2 * i + 3, b + 2 * i + 1)
            F.append(q if sgn > 0 else q[::-1])
    mesh_from("mortar", V, F, mortar, lambda q: (0.0, 0.0))


def pantile_age(mat, z0, z1):
    """T116: the pantiles' colour: the clay photo muted (STYLE.md: worn and muted), each tile its own tone (`tone`), then
    roof_age()'s age and moss on the lowest third, and lichen in pale crusts over the same third."""
    if mat.get("aged"):
        return
    mat["aged"] = 1
    nt = mat.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    src = bsdf.inputs["Base Color"].links[0].from_socket
    hs = nt.nodes.new("ShaderNodeHueSaturation")
    hs.inputs["Saturation"].default_value = 0.68                             # draft 2 (Weatherby) muted; draft 3 (owner) redder
    nt.links.new(src, hs.inputs["Color"])
    nt.links.new(hs.outputs["Color"], bsdf.inputs["Base Color"])
    geo0 = nt.nodes.new("ShaderNodeNewGeometry")                              # grime in broad patches over the whole roof
    gn = nt.nodes.new("ShaderNodeTexNoise")
    gn.inputs["Scale"].default_value = 2.2
    gn.inputs["Detail"].default_value = 5
    nt.links.new(geo0.outputs["Position"], gn.inputs["Vector"])
    gr = nt.nodes.new("ShaderNodeMath")
    gr.operation, gr.inputs[1].default_value = "MULTIPLY", 0.45
    nt.links.new(_ramp(nt, gn.outputs["Fac"], 0.42, 0.68), gr.inputs[0])
    _mixcol(mat, gr.outputs[0], (0.03, 0.026, 0.02))
    tone = nt.nodes.new("ShaderNodeAttribute")
    tone.attribute_name = "tone"
    _mixcol(mat, _ramp(nt, tone.outputs["Alpha"], 0.0, 1.0), tone.outputs["Color"], "MULTIPLY")
    roof_age(mat, z0, z1)
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(geo.outputs["Position"], sep.inputs[0])
    low = _ramp(nt, sep.outputs["Z"], z0 + (z1 - z0) * 2.6, z0)              # draft 2: thinning up to near the ridge
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 34
    nz.inputs["Detail"].default_value = 4
    nt.links.new(geo.outputs["Position"], nz.inputs["Vector"])
    crust = nt.nodes.new("ShaderNodeMath")
    crust.operation = "MULTIPLY"
    nt.links.new(_ramp(nt, nz.outputs["Fac"], 0.55, 0.63), crust.inputs[0])
    nt.links.new(low, crust.inputs[1])
    _mixcol(mat, crust.outputs[0], (0.2, 0.19, 0.13))                         # lichen, pale and dull


# (draft 3, owner: "Move the wheel towards the front corner of the same wall, out of the shadow": its rim 0.35 m short
# of the +u wall's +v corner)


def thatch_roof(mat, seed, ru0, ru1, um, rv0, rv1, zr, ze, pitch, eave):
    """T86: flat slopes with a clean-cut edge 0.35 m thick along the eaves and the verges (the cut straw ends show
    on its face), a block-cut ridge 0.5 m tall whose lower edge is cut in points, crossed spars along it. Coordinates
    are the footprint's own metres (u across, v along the ridge, z up), like timber_house()."""
    rng = np.random.default_rng(seed)
    M = TILE_M * math.sqrt(2)
    TH = 0.35
    nu, nv = 6, max(10, int((rv1 - rv0) / 0.3))
    rm = mat.get("real_m", 1.5)
    wob = np.convolve(rng.normal(0, 1, nv + 5), np.ones(3) / 3, "same")[2:nv + 3]
    for sgn, ue in ((-1, ru0 - eave), (1, ru1 + eave)):
        nrm = (sgn * math.sin(pitch), math.cos(pitch))
        T, B = [], []
        for i in range(nu + 1):
            s = i / nu
            for j in range(nv + 1):
                t = j / nv
                u = ue + (um - ue) * s
                z = ze + (zr - ze) * s - 0.1 * math.sin(math.pi * t) * (1 - s)        # the ridge's sag is added by crooked()
                z += 0.012 * rng.normal() * (0.4 + s) + 0.012 * wob[j] * (1 - s)    # nearly flat
                top = Vector((u, rv0 + (rv1 - rv0) * t, z))
                T.append(top)
                B.append(Vector((u - nrm[0] * TH, top.y, z - nrm[1] * TH)))
        idx = lambda i, j: i * (nv + 1) + j
        V = [P2(p, M) for p in T + B]
        n0 = len(T)
        pts = T + B
        F, E = [], []
        for i in range(nu):
            for j in range(nv):
                F.append((idx(i, j), idx(i + 1, j), idx(i + 1, j + 1), idx(i, j + 1)))
        for j in range(nv):                                                    # the eave's cut face
            E.append((idx(0, j), idx(0, j + 1), n0 + idx(0, j + 1), n0 + idx(0, j)))
        for i in range(nu):                                                    # and the verges'
            E.append((idx(i, 0), n0 + idx(i, 0), n0 + idx(i + 1, 0), idx(i + 1, 0)))
            E.append((idx(i, nv), idx(i + 1, nv), n0 + idx(i + 1, nv), n0 + idx(i, nv)))
        # T189: the photo runs down the slope at STRAW of its length (long straws), measured along the slope: by x + z it stood
        # still on a 45 degree roof (straw drawn out into planks) and ran double on the far one (a blank sheet)
        run = math.hypot(um - ue, zr - ze) * STRAW / rm
        mesh_from("thatch", V, F, mat, lambda k: (pts[k].y / rm, (k % n0) // (nv + 1) / nu * run))
        # the cut face: the straw ends, as the photo's fibres seen end-on (UVs run along the edge and up its thickness)
        mesh_from("thatch_edge", V, E, mat, lambda k: (pts[k].y / rm * 1.3 + 0.37, (pts[k].x * 0.7 + pts[k].z) / rm * 1.3))
    # the block-cut ridge: 0.5 m tall, flat top, lower edge in points
    ang = math.tan(pitch)
    sx = 0.5
    zs = zr - sx * ang                                                           # the slope's height under the ridge's foot
    zt = zr + 0.25
    nt_ = max(6, int((rv1 - rv0) / 0.28))
    V, F, pts2 = [], [], []
    for j in range(nt_ + 1):
        v = rv0 + (rv1 - rv0) * j / nt_
        tooth = j % 2 == 0
        zb = zs + (-0.03 if tooth else 0.16)
        for ux, z in ((-sx - 0.03 * tooth, zb), (-0.22, zt), (0.22, zt), (sx + 0.03 * tooth, zb)):
            pts2.append(Vector((um + ux, v, z)))
    V = [P2(p, M) for p in pts2]
    for j in range(nt_):
        a = j * 4
        for k in range(3):
            F.append((a + k, a + 4 + k, a + 5 + k, a + 1 + k))
    for j in (0, nt_):
        F.append((j * 4, j * 4 + 1, j * 4 + 2, j * 4 + 3))
    mesh_from("thatch_ridge", V, F, mat, lambda k: (pts2[k].y / rm, (pts2[k].x * 0.5 + pts2[k].z) / rm))
    # crossed spars along the ridge, at both gables and about every 1.4 m between
    spar = mat_colour("spar", (0.27, 0.2, 0.11), 0.9)
    nsp = max(1, round((rv1 - rv0) / 1.4))
    for c in range(nsp + 1):
        v = rv0 + 0.1 + (rv1 - rv0 - 0.2) * c / nsp
        for sg in (-1, 1):
            p0 = P2(Vector((um - sg * 0.5, v, zr - 0.12)), M)
            p1 = P2(Vector((um + sg * 0.28, v, zr + 0.72)), M)
            bpy.ops.mesh.primitive_cylinder_add(vertices=6, radius=0.028, depth=(p1 - p0).length, location=(p0 + p1) / 2)
            o = bpy.context.active_object
            o.name = "thatch_spar"
            o.rotation_euler = Vector((0, 0, 1)).rotation_difference((p1 - p0).normalized()).to_euler()
            o.data.materials.append(spar)


THATCH_UP, STRAW = 0.24, 0.24


def valley_thatch(mat, seed, uw, vr, zr, ze, pitch):
    """T189: the straw laid down the valley of an L (the wing's ridge along v at uw, the main range's along u at vr, both zr high):
    a hollow, not a crease, from the ridges down past the eave, its ragged sides dying into both slopes. In the house's own metres."""
    rng = np.random.default_rng(seed)
    o = dict(BLOCK)
    BLOCK.update(o=(0.0, 0.0), swap=False)
    M, rm, tn = TILE_M * math.sqrt(2), mat.get("real_m", 1.5), math.tan(pitch)
    H = (zr - ze) / tn
    nt, nq, R, W = 26, 14, 0.42, 0.62
    side = [[W * (0.82 + 0.18 * k) * rng.uniform(0.78, 1.12) for _ in range(nt + 1)] for k in (0, 1)]
    pts, uvs = [], []
    for i in range(nt + 1):
        a = 0.12 + (H - 0.2 - 0.12) * i / nt                 # (short of the eaves' corner)
        low = max(0.0, (i / nt - 0.72) / 0.28)               # its foot thins into the slopes: no lip there
        for j in range(nq + 1):
            q = 2 * j / nq - 1
            off = q * side[int(q > 0)][i] * min(1.0, 0.35 + 1.2 * i / nt)
            du, dv = a + off * 0.7071, a - off * 0.7071
            d = (du - dv) * tn
            r_ = R * (1 - 0.75 * low)
            z = zr - (du + dv) / 2 * tn + 0.5 * math.sqrt(d * d + r_ * r_) + 0.01 * rng.normal() - 0.05 * q * q - 0.05 * low * low - 0.12 * (i == nt)
            pts.append(Vector((uw + du, vr + dv, z)))
            uvs.append((0.31 + off / rm, a * 1.4 / math.cos(pitch) * STRAW / rm + 0.5 * abs(q) ** 2 * 0.1))
    F = [(k, k + nq + 1, k + nq + 2, k + 1) for i in range(nt) for k in range(i * (nq + 1), i * (nq + 1) + nq)]
    mesh_from("thatch_valley", [P2(p, M) for p in pts], F, mat, lambda k: uvs[k])
    BLOCK.update(o)


def stone_chimney(P, um, cv, a, b, z0, z1, mat, soot, seed):
    """T189: a chimney of laid stones round an open flue (it was a closed box in the photo of a whole wall, which read as boards): courses
    of uneven height, every other one long at the corners, a drip course, four capping slabs, soot inside. a, b: half its sides (u, v)."""
    rng = np.random.default_rng(seed)
    eu, ev, up = P(Vector((1, 0, 0))) - P(Vector((0, 0, 0))), P(Vector((0, 1, 0))) - P(Vector((0, 0, 0))), Vector((0, 0, 1))
    th = 0.13

    def ring(z, h, out, lens):
        k = rng.integers(0, 2)
        for axis, half, other, full in (("u", a, b, k), ("v", b, a, 1 - k)):
            L = half + out - (0.0 if full else 2 * th)
            for sg in (-1, 1):
                s = -L
                while s < L - 0.02:
                    ln = min(L - s, rng.uniform(*lens))
                    if L - s - ln < 0.12:
                        ln = L - s
                    c, n = s + ln / 2, sg * (other + out - th + rng.uniform(-0.012, 0.012))
                    at = Vector((um + (c if axis == "u" else n), cv + (n if axis == "u" else c), z))
                    hewn("chim", P(at), P(at + up * (h - 0.006)), eu if axis == "u" else ev, ln / 2 - 0.005, th, mat, rng,
                         chamf=0.022, jit=0.012, worn=0.006, real=2.3)
                    s += ln
    z = z0
    while z < z1 - 0.26:
        h = min(z1 - 0.18 - z, rng.uniform(0.13, 0.21))
        ring(z, max(h, 0.08), 0.0, (0.2, 0.42))
        z += max(h, 0.08)
    ring(z, 0.07, 0.06, (0.4, 0.7))                       # the drip course, then the caps
    ring(z + 0.07, 0.11, 0.02, (0.5, 1.4))
    V = [P(Vector((um + su * (a - 0.06), cv + sv * (b - 0.06), zz))) for zz in (z0, z1 - 0.34) for su, sv in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    mesh_from("chim_core", V, [(4, 5, 6, 7)] + [(i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i) for i in range(4)], soot, lambda k: (0, 0))


def end_logs(seed):
    """T189: split and sawn logs whose ends show: bark round them, pale end grain in four tones. Returns log(p, axis, r, length)."""
    rng = np.random.default_rng(seed)
    bark = mat_image("log_bark", "timber_dark", rough=0.95)
    tint_mul(bark, (1.9, 1.7, 1.5))
    ends = [mat_colour("log_end%d" % i, c, 0.95) for i, c in enumerate(((0.36, 0.25, 0.14), (0.29, 0.2, 0.115), (0.23, 0.165, 0.1), (0.31, 0.24, 0.16)))]

    def log(p, axis, r, length):
        rot = Vector((0, 0, 1)).rotation_difference(axis).to_euler()
        n = int(rng.integers(7, 11))
        bpy.ops.mesh.primitive_cylinder_add(vertices=n, radius=r, depth=length, location=p, rotation=rot)
        o = bpy.context.active_object
        o.data.materials.append(bark)
        o.data.materials.append(ends[int(rng.integers(0, 4))])
        for f in o.data.polygons:
            f.material_index = 1 if len(f.vertices) == n else 0
        for v in o.data.vertices:                          # no two of a size, none quite round
            v.co.x *= 1 + 0.12 * math.sin(3.1 * r * 100 + v.co.y * 40)
        return o
    return log


SHADE = 1.15                    # T189: the light the ground throws back at the walls the sun never reaches (W/m2; the sun is 3)


def shade_light(sc):
    """T189: the houses' +u walls were black (up to a third of a picture). A sun with no shadow, from their side and from below, as light
    comes off sunny ground: full on those walls and under the eaves, a third on the slope above them, none on the sunlit wall."""
    li = bpy.data.lights.new("shade", "SUN")
    li.energy, li.use_shadow, li.color = SHADE, False, (1.0, 0.95, 0.86)
    o = bpy.data.objects.new("shade", li)
    way = g2w(-1, 0, 0) - g2w(0, 0, 0)
    o.rotation_euler = (way.normalized() + Vector((0, 0, 0.45))).to_track_quat("-Z", "Y").to_euler()
    o["model_only"] = True
    sc.collection.objects.link(o)


def board_roof(mat, seed, ru0, ru1, um, rv0, rv1, zr, ze, pitch, eave):
    """Kit pilot (after T91): a board-and-batten roof, as modelled as the thatch. Boards run from the eave to the
    ridge on the deck, a batten over every joint and a wider one along each verge. Each board shows one plank of the
    photo (its grain down the slope). Same coordinates as thatch_roof(); the ridge board and the deck are
    timber_house()'s. T110 (Gate 13c's art lead: "one width, dead straight and evenly spaced"): boards of varied width
    (0.2-0.42 m) and tone, bowed a little along the slope; a few slipped down (the deck dark at their heads), broken
    short at the eave, or patched with a fresher piece; the eave ragged; battens wandering and a few broken. Every
    vertex carries `tone` (the board's colour) and `up` (0 at the eave, 1 at the ridge) for board_age()."""
    rng = np.random.default_rng(seed + 101)
    M = TILE_M * math.sqrt(2)
    rm = mat.get("real_m", 2.0)
    BT, BAT_W, BAT_T, LIFT = 0.025, 0.09, 0.024, 0.006        # draft 3 (owner: "too stripy and busy"): low battens
    span = rv1 - rv0
    for sgn, ue in ((-1, ru0 - eave), (1, ru1 + eave)):
        n = Vector((sgn * math.sin(pitch), 0.0, math.cos(pitch)))
        up = Vector((um - ue, 0.0, zr - ze))
        L = up.length
        up /= L
        V, F, UV, TONE, UP = [], [], [], [], []

        def strip(va, vb, s0, s1, h0, t, curl, u0, ut, v0, tone, bow=0.0, skew=0.0):
            """One board or batten: a box along the slope from s0 to s1 (m from the eave), across va..vb, from h0 to
            h0 + t above the deck; its foot lifted by `curl`; bowed across by `bow` mid-slope, sheared by `skew` over
            its length. Top, both sides and both ends."""
            nseg = max(3, int((s1 - s0) / 0.4))
            first = len(V)
            for k in range(nseg + 1):
                f = k / nseg
                s = s0 + (s1 - s0) * f
                c = curl * max(0.0, 1.0 - (s - s0) / 0.8) ** 2
                dv = bow * math.sin(math.pi * f) + skew * f
                for vv, h in ((va, 0.0), (va, t), (vb, t), (vb, 0.0)):
                    V.append(P2(Vector((ue, vv + dv, ze)) + up * s + n * (h0 + h + c), M))
                    UV.append((u0 + (vv - va) / max(vb - va, 1e-3) * ut, v0 + s / rm))
                    TONE.append(tone)
                    UP.append(min(1.0, max(0.0, s / L)))
            for k in range(nseg):
                a, b = first + 4 * k, first + 4 * (k + 1)
                quads = ((a + 1, a + 2, b + 2, b + 1), (a, a + 1, b + 1, b), (a + 2, a + 3, b + 3, b + 2))
                F.extend(q if sgn > 0 else q[::-1] for q in quads)
            e = first + 4 * nseg
            F.append((first, first + 3, first + 2, first + 1) if sgn > 0 else (first + 1, first + 2, first + 3, first))
            F.append((e + 1, e + 2, e + 3, e) if sgn > 0 else (e, e + 3, e + 2, e + 1))

        def shade():
            """A board's colour: the same warm brown, a little lighter or darker (owner, draft 2: "too dark and grey")."""
            v = rng.uniform(0.95, 1.18)
            warm = rng.uniform(0.0, 0.08)
            return (v * (1.06 + warm), v, v * (0.9 - warm), 1.0)

        widths = []                                                               # boards of varied width
        while sum(widths) < span:
            widths.append(rng.uniform(0.24, 0.4))
        widths = [w * span / sum(widths) for w in widths]
        edges = [rv0 + sum(widths[:i]) for i in range(len(widths) + 1)]
        for i in range(len(widths)):                                              # the boards
            va, vb = edges[i] + rng.uniform(0.004, 0.01), edges[i + 1] - rng.uniform(0.004, 0.01)
            curl = rng.uniform(0.01, 0.03) if rng.random() < 0.15 else 0.0
            tone = shade()
            bow = rng.normal(0, 0.008)
            r = rng.random()
            s0, s1 = -rng.uniform(0.0, 0.14), L - 0.01                            # a ragged eave
            if r < 0.035 and 0 < i < len(widths) - 1:                             # slipped: down the slope, askew
                sl = rng.uniform(0.08, 0.18)                                      # (owner, draft 2: "too broken")
                s0, s1 = s0 - sl, s1 - sl
                bow += rng.normal(0, 0.02)
                skew = rng.choice((-1, 1)) * rng.uniform(0.02, 0.05)
                tone = tuple(c * 0.92 for c in tone[:3]) + (1.0,)
            else:
                skew = 0.0
                if r < 0.075:                                                     # broken short at the eave
                    s0 = rng.uniform(0.08, 0.22)
            strip(va, vb, s0, s1, LIFT, BT, curl, rng.uniform(0, 0.9), 0.08, rng.uniform(0, 1), tone, bow, skew)
            if rng.random() < 0.06:                                               # a patch: a fresher piece nailed over
                p0 = rng.uniform(0.3, L * 0.6)
                fresh = (rng.uniform(1.15, 1.35), rng.uniform(1.05, 1.2), rng.uniform(0.85, 0.95), 1.0)
                strip(va - 0.03, vb + 0.03, p0, min(L - 0.2, p0 + rng.uniform(0.5, 1.1)), LIFT + BT, 0.02, 0.0,
                      rng.uniform(0, 0.9), 0.08, rng.uniform(0, 1), fresh, 0.0, rng.normal(0, 0.03))
        for i, vc in enumerate(edges):                                            # battens over the joints, verges wider
            hw_ = 0.07 if i in (0, len(widths)) else BAT_W / 2 * rng.uniform(0.8, 1.2)
            s0 = -rng.uniform(0.0, 0.12)
            if 0 < i < len(widths) and rng.random() < 0.04:                       # a broken batten
                s0 = rng.uniform(0.3, 1.2)
            strip(vc - hw_, vc + hw_, s0, L - 0.01, LIFT + BT, BAT_T, 0.0, rng.uniform(0, 0.95), 0.04,
                  rng.uniform(0, 1), shade(), rng.normal(0, 0.01) if 0 < i < len(widths) else 0.0)
        o = mesh_from("roofboards", V, F, mat, lambda k: UV[k])
        ta = o.data.color_attributes.new("tone", "FLOAT_COLOR", "POINT")
        ta.data.foreach_set("color", [c for t in TONE for c in t])
        ua = o.data.attributes.new("up", "FLOAT", "POINT")
        ua.data.foreach_set("value", UP)


def board_age(mat):
    """T110: the board roof's colour: the photo muted, each board its own tone (`tone`), darker and mossy only low
    on the slope (`up` from board_roof): moss in clumps at the eave thinning to none by half way up, never at the
    ridge."""
    if mat.get("aged"):
        return
    mat["aged"] = 1
    nt = mat.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    src = bsdf.inputs["Base Color"].links[0].from_socket
    hs = nt.nodes.new("ShaderNodeHueSaturation")
    hs.inputs["Saturation"].default_value = 0.95                                  # draft 3: the photo's own brown
    nt.links.new(src, hs.inputs["Color"])
    # draft 3: the grain shows (calm boards, not flat ones: the art check's "flat"): the colour times (lum / the
    # photo's mean)^0.7, a contrast pivoting on the photo's own mean, so its darks never crush to black
    bw = nt.nodes.new("ShaderNodeRGBToBW")
    nt.links.new(hs.outputs["Color"], bw.inputs["Color"])
    rel = nt.nodes.new("ShaderNodeMath")
    rel.operation, rel.inputs[1].default_value = "DIVIDE", 0.034               # planks_v's geometric mean (linear)
    nt.links.new(bw.outputs["Val"], rel.inputs[0])
    pw = nt.nodes.new("ShaderNodeMath")
    pw.operation, pw.inputs[1].default_value = "POWER", 0.7
    nt.links.new(rel.outputs[0], pw.inputs[0])
    gain = nt.nodes.new("ShaderNodeMix")
    gain.data_type, gain.blend_type = "RGBA", "MULTIPLY"
    gain.inputs["Factor"].default_value = 1.0
    nt.links.new(hs.outputs["Color"], gain.inputs["A"])
    nt.links.new(pw.outputs[0], gain.inputs["B"])
    nt.links.new(gain.outputs["Result"], bsdf.inputs["Base Color"])
    tone = nt.nodes.new("ShaderNodeAttribute")
    tone.attribute_name = "tone"
    _mixcol(mat, _ramp(nt, tone.outputs["Alpha"], 0.0, 1.0), tone.outputs["Color"], "MULTIPLY")
    up = nt.nodes.new("ShaderNodeAttribute")
    up.attribute_name = "up"
    low = _ramp(nt, up.outputs["Fac"], 0.5, 0.0)                                  # 1 at the eave, 0 half way up
    sq = nt.nodes.new("ShaderNodeMath")
    sq.operation, sq.inputs[1].default_value = "POWER", 1.6
    nt.links.new(low, sq.inputs[0])
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 3.0
    nz.inputs["Detail"].default_value = 8
    nt.links.new(geo.outputs["Position"], nz.inputs["Vector"])
    fine = nt.nodes.new("ShaderNodeTexNoise")
    fine.inputs["Scale"].default_value = 22
    nt.links.new(geo.outputs["Position"], fine.inputs["Vector"])
    add = nt.nodes.new("ShaderNodeMath")
    add.operation = "MULTIPLY_ADD"                                                # noise + 0.55 low: clumps, not a band
    nt.links.new(sq.outputs[0], add.inputs[0])
    add.inputs[1].default_value = 0.55
    nt.links.new(nz.outputs["Fac"], add.inputs[2])
    add2 = nt.nodes.new("ShaderNodeMath")
    add2.operation = "MULTIPLY_ADD"
    nt.links.new(fine.outputs["Fac"], add2.inputs[0])
    add2.inputs[1].default_value = 0.25
    nt.links.new(add.outputs[0], add2.inputs[2])
    moss_f = _ramp(nt, add2.outputs[0], 1.02, 1.2)                                 # clumps where noise + low is high
    age = nt.nodes.new("ShaderNodeMath")
    age.operation, age.inputs[1].default_value = "MULTIPLY", 0.15
    nt.links.new(sq.outputs[0], age.inputs[0])
    _mixcol(mat, age.outputs[0], (0.03, 0.028, 0.022))                             # damp and dark at the eave
    _mixcol(mat, moss_f, (0.05, 0.07, 0.025))                                      # moss, dull olive


def turf_roof(mat, earth, seed, ru0, ru1, um, rv0, rv1, zr, ze, pitch, eave):
    """T85 Norse: both slopes as turf slabs: a sod edge 0.25 m thick along the eaves and the verges with dark earth
    showing on its cut face, a lumpy grass top, a rolled ridge with a few tufts."""
    rng = np.random.default_rng(seed + 100)
    M = TILE_M * math.sqrt(2)
    TH = 0.25
    nu, nv = 6, max(10, int((rv1 - rv0) / 0.3))
    wob = np.convolve(rng.normal(0, 1, nv + 5), np.ones(3) / 3, "same")[2:nv + 3]
    rm = mat.get("real_m", 2.0)
    for sgn, ue in ((-1, ru0 - eave), (1, ru1 + eave)):
        nrm = (sgn * math.sin(pitch), math.cos(pitch))
        T, B = [], []
        for i in range(nu + 1):
            s = i / nu
            for j in range(nv + 1):
                t = j / nv
                lip = 0.04 * wob[j] * (1 - s) ** 2                              # an uneven sod edge
                u = ue + (um - ue) * s + sgn * lip
                z = ze + (zr - ze) * s - math.tan(pitch) * lip
                z += 0.025 * rng.normal() * (0.3 + s)                           # lumps
                top = Vector((u, rv0 + (rv1 - rv0) * t, z))
                T.append(top)
                B.append(Vector((u - nrm[0] * TH, top.y, z - nrm[1] * TH)))
        idx = lambda i, j: i * (nv + 1) + j
        V = [P2(p, M) for p in T + B]
        n0 = len(T)
        pts = T + B
        F, E = [], []
        for i in range(nu):
            for j in range(nv):
                F.append((idx(i, j), idx(i + 1, j), idx(i + 1, j + 1), idx(i, j + 1)))
        for j in range(nv):                                                    # the eave's cut face
            E.append((idx(0, j), idx(0, j + 1), n0 + idx(0, j + 1), n0 + idx(0, j)))
        for i in range(nu):                                                    # and the verges'
            E.append((idx(i, 0), n0 + idx(i, 0), n0 + idx(i + 1, 0), idx(i + 1, 0)))
            E.append((idx(i, nv), idx(i + 1, nv), n0 + idx(i + 1, nv), n0 + idx(i, nv)))
        for i in range(nu):
            E.append((n0 + idx(i, 0), n0 + idx(i, 1), n0 + idx(i + 1, 1), n0 + idx(i + 1, 0)))   # underside (hidden)
        mesh_from("turf", V, F, mat, lambda k: (pts[k].y / rm, (pts[k].x + pts[k].z) / rm))
        mesh_from("turf_edge", V, E, earth, lambda k: (0.0, 0.0))
    # the rolled ridge, and tufts along it
    gdir = (g2w(0, 1, 0) - g2w(0, 0, 0)).normalized()
    rot = Vector((0, 0, 1)).rotation_difference(gdir).to_euler()
    bpy.ops.mesh.primitive_cylinder_add(vertices=10, radius=0.2, depth=(rv1 - rv0) + 0.1,
                                        location=P2(Vector((um, (rv0 + rv1) / 2, zr + 0.02)), M), rotation=rot)
    bpy.context.active_object.name = "turf_ridge"
    bpy.context.active_object.data.materials.append(mat)
    grass = mat_colour("tuft", (0.16, 0.24, 0.07), 0.9)
    for c in range(6):
        v = rv0 + 0.4 + (rv1 - rv0 - 0.8) * (c + rng.uniform(0.1, 0.9)) / 6
        for _ in range(5):
            bpy.ops.mesh.primitive_cone_add(vertices=5, radius1=0.025, radius2=0.0, depth=rng.uniform(0.22, 0.34),
                                            location=P2(Vector((um + rng.normal(0, 0.06), v + rng.normal(0, 0.06), zr + 0.2)), M),
                                            rotation=(rng.normal(0, 0.35), rng.normal(0, 0.35), 0))
            bpy.context.active_object.name = "turf_tuft"
            bpy.context.active_object.data.materials.append(grass)


# T89: the block timber_house() is building, in the house's own metres: its centre, and whether its u and v are
# swapped (an L's main range, whose ridge runs along u, is built by the code that builds ridges along v).
BLOCK = dict(o=(0.0, 0.0), swap=False)
LANTERN = {}                                      # T90: timber_house leaves the door lantern's glass centre here (world space)


def P2(p, M):
    u, v = (p.y, p.x) if BLOCK["swap"] else (p.x, p.y)
    return g2w((u + BLOCK["o"][0]) / M, (v + BLOCK["o"][1]) / M, p.z)


def mesh_from(name, V, F, mat, uvf):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    vs = [bm.verts.new(v) for v in V]
    uv = bm.loops.layers.uv.new()
    ids = {id(v): i for i, v in enumerate(vs)}
    for f in F:
        f = tuple(f)[::-1] if BLOCK["swap"] else f      # T89: see add_quad
        face = bm.faces.new([vs[i] for i in f])
        for loop, i in zip(face.loops, f):
            loop[uv].uv = uvf(i)
    bm.to_mesh(me)
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    me.materials.append(mat)
    return o


def crooked(amount, seed, sag=0.0, ridge=(0.0, 1.0), z_roof=0.0, axis="v"):
    """Leans and bows everything built so far a few degrees (a smooth warp of world space, so every
    post, beam and board that meets another still meets it). Big flat pieces are cut up first."""
    bpy.context.view_layer.update()          # objects made with rotations need their matrices
    rng = np.random.default_rng(seed)
    ph = rng.uniform(0, math.tau, 5)
    sa = math.sin

    def warp(p):
        z = p.z
        zc = min(z, 6.0)
        dx = amount * zc * 0.05 * sa(0.7 * p.y + 0.4 * p.x + ph[0])
        dy = amount * zc * 0.04 * sa(0.6 * p.x - 0.5 * p.y + ph[1]) + amount * 0.05 * sa(1.7 * p.x + ph[3]) * min(z, 3.0) / 3
        dz = -amount * zc * 0.025 * (1 + sa(0.5 * p.x + 0.5 * p.y + ph[2])) - amount * 0.09 * sa(0.45 * (p.x - p.y) + ph[4]) ** 2 * zc / 6
        if sag:      # T85: ridge and eaves sag by `sag` m at mid-span (the roof and what is above the eave line)
            t = min(1.0, max(0.0, ((p.dot(gdir)) - ridge[0]) / (ridge[1] - ridge[0])))
            dz -= sag * math.sin(math.pi * t) * min(1.0, max(0.0, (z - z_roof) / 0.6))
        return Vector((p.x + dx, p.y + dy, p.z + dz))
    gdir = ((g2w(1, 0, 0) if axis == "u" else g2w(0, 1, 0)) - g2w(0, 0, 0)).normalized()     # the ridge's axis
    for o in [o for o in bpy.context.scene.objects if o.type == "MESH"]:
        me = o.data
        if not o.name.startswith(("thatch", "turf", "roofboards", "pantiles", "ridge", "mortar", "shingles", "wallboards")):    # T116: already fine
            cuts = int(min(4, max(o.dimensions) / 0.9))
            if cuts:
                bm = bmesh.new()
                bm.from_mesh(me)
                bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=cuts, use_grid_fill=True)
                bm.to_mesh(me)
                bm.free()
        mw = o.matrix_world.copy()
        for v in me.vertices:
            v.co = warp(mw @ v.co)
        o.matrix_world = mw.Identity(4)
        me.update()


def sea_foot(mat, strength=1.0):
    """T110: a sea-washed foot: dark olive weed up to ~0.8 m (its top edge broken), and above it a patchy white salt
    crust fading out by ~2.6 m."""
    nt = mat.node_tree
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(geo.outputs["Position"], sep.inputs[0])
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 4.0
    nz.inputs["Detail"].default_value = 6
    nt.links.new(geo.outputs["Position"], nz.inputs["Vector"])
    zj = nt.nodes.new("ShaderNodeMath")
    zj.operation = "MULTIPLY_ADD"
    nt.links.new(nz.outputs["Fac"], zj.inputs[0])
    zj.inputs[1].default_value = 0.7
    nt.links.new(sep.outputs["Z"], zj.inputs[2])                                 # z + 0.7 noise: a broken line
    weed = _ramp(nt, zj.outputs[0], 1.5, 1.0)
    patch = nt.nodes.new("ShaderNodeTexNoise")
    patch.inputs["Scale"].default_value = 9.0
    nt.links.new(geo.outputs["Position"], patch.inputs["Vector"])
    salt_p = _ramp(nt, patch.outputs["Fac"], 0.5, 0.66)
    rise = _ramp(nt, zj.outputs[0], 1.2, 1.6)
    fall = _ramp(nt, zj.outputs[0], 3.1, 2.3)
    band = nt.nodes.new("ShaderNodeMath")
    band.operation = "MULTIPLY"
    nt.links.new(rise, band.inputs[0])
    nt.links.new(fall, band.inputs[1])
    salt = nt.nodes.new("ShaderNodeMath")
    salt.operation = "MULTIPLY"
    nt.links.new(band.outputs[0], salt.inputs[0])
    nt.links.new(salt_p, salt.inputs[1])
    sk = nt.nodes.new("ShaderNodeMath")
    sk.operation, sk.inputs[1].default_value = "MULTIPLY", 0.55 * strength
    nt.links.new(salt.outputs[0], sk.inputs[0])
    _mixcol(mat, sk.outputs[0], (0.62, 0.62, 0.58))                              # salt
    wk = nt.nodes.new("ShaderNodeMath")
    wk.operation, wk.inputs[1].default_value = "MULTIPLY", 0.9 * strength
    nt.links.new(weed, wk.inputs[0])
    _mixcol(mat, wk.outputs[0], (0.028, 0.036, 0.016))                           # weed, dark olive


def tint_mul(mat, rgb):
    """T110: multiplies the material's colour by rgb (muting and warming a wash)."""
    v = mat.node_tree.nodes.new("ShaderNodeValue")
    v.outputs[0].default_value = 1.0
    _mixcol(mat, v.outputs[0], rgb, "MULTIPLY")


def flake(mat, img, real_ratio=1.0, low=6.0):
    """T110: lime-wash flaked back to the stone in broad patches (a second photo, `img`, shown through a large noise
    mask with a crisp, broken edge), more of them toward the foot (below `low` m)."""
    nt = mat.node_tree
    st = nt.nodes.new("ShaderNodeTexImage")
    st.image = bpy.data.images.load(tex_path(img))
    uv = nt.nodes.new("ShaderNodeTexCoord")
    sc = nt.nodes.new("ShaderNodeVectorMath")
    sc.operation, sc.inputs["Scale"].default_value = "SCALE", real_ratio
    nt.links.new(uv.outputs["UV"], sc.inputs[0])
    nt.links.new(sc.outputs["Vector"], st.inputs["Vector"])
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(geo.outputs["Position"], sep.inputs[0])
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 0.9
    nz.inputs["Detail"].default_value = 10
    nz.inputs["Roughness"].default_value = 0.65
    nt.links.new(geo.outputs["Position"], nz.inputs["Vector"])
    lowb = _ramp(nt, sep.outputs["Z"], low, 0.0)
    b = nt.nodes.new("ShaderNodeMath")
    b.operation = "MULTIPLY_ADD"
    nt.links.new(lowb, b.inputs[0])
    b.inputs[1].default_value = 0.12
    nt.links.new(nz.outputs["Fac"], b.inputs[2])
    _mixcol(mat, _ramp(nt, b.outputs[0], 0.6, 0.63), st.outputs["Color"])


def aged_metal(name, rgb, stain, rough=0.45, metal=0.5, scale=(6.0, 6.0, 0.5)):
    """T110: lead or iron that has weathered: its colour broken by run-down streaks of `stain` (verdigris on lead,
    rust on iron), noise stretched along z, and a mottle."""
    m = mat_colour(name, rgb, rough, metal)
    nt = m.node_tree
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = scale
    nt.links.new(geo.outputs["Position"], mp.inputs["Vector"])
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 2.0
    nz.inputs["Detail"].default_value = 6
    nt.links.new(mp.outputs["Vector"], nz.inputs["Vector"])
    mot = nt.nodes.new("ShaderNodeTexNoise")
    mot.inputs["Scale"].default_value = 14
    nt.links.new(geo.outputs["Position"], mot.inputs["Vector"])
    add = nt.nodes.new("ShaderNodeMath")
    add.operation = "MULTIPLY_ADD"
    nt.links.new(mot.outputs["Fac"], add.inputs[0])
    add.inputs[1].default_value = 0.4
    nt.links.new(nz.outputs["Fac"], add.inputs[2])
    m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*(c ** 2.2 for c in rgb), 1)
    col = nt.nodes.new("ShaderNodeRGB")
    col.outputs[0].default_value = (*(c ** 2.2 for c in rgb), 1)
    nt.links.new(col.outputs[0], nt.nodes["Principled BSDF"].inputs["Base Color"])
    _mixcol(m, _ramp(nt, add.outputs[0], 0.62, 0.85), tuple(c ** 2.2 for c in stain))
    return m


def rundown(mat):
    """T110: rain run down a tall wall: long vertical streaks of grime (noise stretched along z), uneven over the wall,
    so the wash is not one even blotch from foot to top."""
    nt = mat.node_tree
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (5.0, 5.0, 0.35)
    nt.links.new(geo.outputs["Position"], mp.inputs["Vector"])
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 1.6
    nz.inputs["Detail"].default_value = 4
    nt.links.new(mp.outputs["Vector"], nz.inputs["Vector"])
    big = nt.nodes.new("ShaderNodeTexNoise")
    big.inputs["Scale"].default_value = 0.25
    nt.links.new(geo.outputs["Position"], big.inputs["Vector"])
    st = _ramp(nt, nz.outputs["Fac"], 0.45, 0.7)
    bg = _ramp(nt, big.outputs["Fac"], 0.25, 0.6)
    m = nt.nodes.new("ShaderNodeMath")
    m.operation = "MULTIPLY"
    nt.links.new(st, m.inputs[0])
    nt.links.new(bg, m.inputs[1])
    k = nt.nodes.new("ShaderNodeMath")
    k.operation, k.inputs[1].default_value = "MULTIPLY", 0.6
    nt.links.new(m.outputs[0], k.inputs[0])
    _mixcol(mat, k.outputs[0], (0.16, 0.15, 0.135))


def hewn(name, p0, p1, e1, w, h, mat, rng, chamf=0.025, jit=0.01, sag=0.0, worn=0.015, real=1.8):
    """T110: a hewn timber or a dressed stone, swept along p0 -> p1 (world points): its section a rectangle of half
    sizes w (along e1, across the axis) by h, its arrises chamfered by ~`chamf` and chipped here and there (the cut
    wanders along the length), its faces uneven by ~`jit` (each side its own slow wave), its ends worn smaller, a
    `sag` (m) down at mid-length. The photo runs along the length at real size. Gate 13c's art lead: "plain square
    posts", "an even plinth band"."""
    a = p1 - p0
    L = a.length
    a = a / L
    e1 = (e1 - a * e1.dot(a)).normalized()
    e2 = a.cross(e1)
    nseg = max(2, int(L / 0.22))
    ph = rng.uniform(0, math.tau, (4, 2))
    amp = rng.uniform(0.4, 1.0, (4, 2)) * jit
    kc = rng.uniform(0.6, 1.5, 4)
    V, F, UV = [], [], []
    for k in range(nseg + 1):
        t = k / nseg
        side = [amp[i, 0] * math.sin(ph[i, 0] + t * L * 2.1) + amp[i, 1] * math.sin(ph[i, 1] + t * L * 5.3) for i in range(4)]
        c = [chamf * kc[i] * (1.0 + (rng.uniform(0.5, 1.8) if rng.random() < 0.18 else 0.0)) for i in range(4)]
        end = worn if k in (0, nseg) else 0.0
        W = [w + side[0] - end, h + side[1] - end, w + side[2] - end, h + side[3] - end]    # +e1, +e2, -e1, -e2
        ring = [(W[0] - c[0], W[1]), (-W[2] + c[1], W[1]), (-W[2], W[1] - c[1]), (-W[2], -W[3] + c[2]),
                (-W[2] + c[2], -W[3]), (W[0] - c[3], -W[3]), (W[0], -W[3] + c[3]), (W[0], W[1] - c[0])]
        ctr = p0 + a * (t * L) - Vector((0, 0, sag * math.sin(math.pi * t)))
        per = 0.0
        for i in range(9):
            x, y = ring[i % 8]
            if i:
                per += math.hypot(x - ring[i - 1][0], y - ring[i - 1][1])
            V.append(ctr + e1 * x + e2 * y)
            UV.append((per / real, t * L / real))
    for k in range(nseg):
        for i in range(8):
            a0, b0 = k * 9 + i, (k + 1) * 9 + i
            F.append((a0, a0 + 1, b0 + 1, b0))
    F.append(tuple(range(7, -1, -1)))
    F.append(tuple(nseg * 9 + i for i in range(8)))
    off = rng.uniform(0, 1, 2)
    return mesh_from(name, V, F, mat, lambda k: (UV[k][0] + off[0], UV[k][1] + off[1]))


LH_TALL = 25.2          # T100: the lighthouse's canvas height (m): twice T93c's 12.6, its top at ~24.9 m


def lighthouse(x0, y0, x1, y1, cx, cy):
    """T93c: the harbour light at true size in the kit's look: a tower of rubble stone under a limewash worn thin
    (T88's wash), damp rising from the rock and salt grime under the gallery, a stone gallery on corbels with an iron
    rail, a glazed lantern room under a lead dome; its door, hood and step and slit windows toward the camera.
    T100 (Gate 13b: "twice the size"; the owner over its drafts: "square base (slight rounding on the corners) then the
    original lighthouse on top", "a single story high", "the brick transition from square to conicular without a flat
    deck area", "Make the top section hexagon, focus on the transition"): a square storey on the 6x6 tiles (its walls
    on the footprint's edges, corners rounded), its masonry cut back above in sloping planes (a spire's broaches) to a
    six-sided tower, one arris running up its front from the storey's corner to the lantern; hexagonal gallery,
    lantern and dome; ~24.5 m in all; the door on the south face (grid +y) over the ledge. The lantern's centre goes to
    LANTERN (lit at night like T90's door lanterns). Returns the height for the canvas."""
    BLOCK.update(o=(0.0, 0.0), swap=False)      # T110: hewn() and add_quad() read it; a kit run may leave an L's here
    ZP, A0, A1, RC = 0.6, 3.0, 2.96, 0.45      # the plinth's top; the storey's half-sides at its foot and top; its corners
    zc, zt, zg = 3.6, 6.0, 19.1                # the storey's top, the broaches' top (the six sides' foot), the gallery
    H0, H1 = 2.5, 1.95                         # the six-sided tower's corner radii at its foot and under the gallery
    wallm = mat_image("lh", "lighthouse", rough=0.92)
    weather(wallm, 0.0, 1.4, 0.42, 1.0, jitter=0.3)
    weather(wallm, zg - 1.6, zg, 1.0, 0.8)
    cracks(wallm, 93)
    stone = mat_image("lh_foot", "field", rough=0.95)
    weather(stone, 0.0, 0.6, 0.45, 1.0)
    moss(stone)
    sea_foot(wallm, 1.0)                       # T110 (Gate 13c's art lead: "looks new"): the sea-washed foot,
    sea_foot(stone, 0.7)                       # run-down streaks over the wash
    rundown(wallm)
    flake(wallm, "field", 2.0 / 2.09)          # draft 2 (the art lead): the wash flaked back to stone in patches,
    weather(wallm, 0.0, 7.0, 0.62, 1.0, jitter=0.8)   # grime denser low, the wash lower in value and warmer
    tint_mul(wallm, (0.8, 0.75, 0.66))
    weather(wallm, 0.0, 1.3, 0.4, 1.0, jitter=0.25)   # draft 3 (the art lead): the lowest metre dark and damp
    iron = aged_metal("iron", (0.07, 0.055, 0.045), (0.36, 0.16, 0.06), 0.62, 0.5)
    lead = aged_metal("lead", (0.2, 0.21, 0.21), (0.3, 0.34, 0.31), 0.4, 0.35, (5.0, 5.0, 0.4))   # verdigris runs, muted
    glass = mat_colour("glass", (0.09, 0.11, 0.12), 0.08, 0.0)
    dark = mat_colour("slit", (0.16, 0.18, 0.19), 0.1, 0.0)   # T110: glazed (it shows the sky), deep in its reveal
    rust = streak_mat((0.2, 0.065, 0.018), 1.0, "rust")
    drip = streak_mat()
    door = mat_image("lh_door", "planks_v", rough=0.8)                 # draft 2: weathered planks, not a dark slab
    weather(door, 0.0, 0.8, 0.6, 1.0, jitter=0.2)
    dressed = mat_image("lh_dressed", "field", rough=0.9)             # the surrounds: lighter dressed stone
    tint_mul(dressed, (1.45, 1.4, 1.3))
    weather(dressed, 0.0, 1.2, 0.55, 1.0, jitter=0.3)
    Q = math.sqrt(2)
    N = 128                                    # columns round the wall, at equal fractions of each ring's length

    def mesh(name, V, F, U, mat, smooth):
        me = bpy.data.meshes.new(name)
        me.from_pydata(V, [], F)
        me.update()
        uv = me.uv_layers.new()
        for poly in me.polygons:
            poly.use_smooth = smooth and len(poly.vertices) == 4
            for li in poly.loop_indices:
                uv.data[li].uv = U[me.loops[li].vertex_index]
        ob = bpy.data.objects.new(name, me)
        bpy.context.scene.collection.objects.link(ob)
        ob.data.materials.append(mat)
        return ob

    def square(a, rc=RC):
        """N points round a square on the grid (its sides along grid x and y, as g2w turns them), half-side a, corners
        rounded to rc, at equal steps along it from its front corner (-90 degrees, toward the camera)."""
        P = []
        for k in range(4):
            c = Vector((math.cos(k * math.pi / 2), math.sin(k * math.pi / 2), 0)) * (a - rc) * Q
            for j in range(24):
                t = k * math.pi / 2 - math.pi / 4 + j * math.pi / 2 / 23
                P.append(c + Vector((math.cos(t), math.sin(t), 0)) * rc)
        P = P[-36:] + P[:-36]                   # start at the front corner's middle (corner 3, -90 degrees)
        L = [0.0]
        for i in range(1, len(P) + 1):
            L.append(L[-1] + (P[i % len(P)] - P[i - 1]).length)
        out, j = [], 0
        for i in range(N):
            d = L[-1] * i / N
            while L[j + 1] < d:
                j += 1
            f = (d - L[j]) / max(1e-9, L[j + 1] - L[j])
            out.append(P[j] + (P[(j + 1) % len(P)] - P[j]) * f)
        return out, L[-1]

    def circle(r):
        return [Vector((math.cos(-math.pi / 2 + i / N * math.tau), math.sin(-math.pi / 2 + i / N * math.tau), 0)) * r
                for i in range(N)], math.tau * r

    def loft(name, rings, mat, real=2.0):
        """One wall through the rings [(z, points, length)]; the photo at real size along each ring, measured from the
        front, so it runs on up the wall with no seam (it leans a little where the square turns round)."""
        V, U, F = [], [], []
        for z, pts, ln in rings:
            for i in range(N + 1):              # from the back round to the back, so the seam is out of sight
                p = pts[(i + N // 2) % N]
                V.append((p.x, p.y, z))
                U.append(((i / N - 0.5) * ln / real, z / real))
        for k in range(len(rings) - 1):
            for i in range(N):
                a0, b0 = k * (N + 1) + i, (k + 1) * (N + 1) + i
                F.append((a0, a0 + 1, b0 + 1, b0))
        return mesh(name, V, F, U, mat, True)

    def ring(name, r0, r1, z0, z1, mat, n=48, real=2.0, cap=True):
        """T93c's tapered cylinder with its photo at real size (`real` m a repeat) running round without a seam."""
        V, U = [], []
        rm = (r0 + r1) / 2
        for k in range(n + 1):
            a = k / n * math.tau
            V += [(r0 * math.cos(a), r0 * math.sin(a), z0), (r1 * math.cos(a), r1 * math.sin(a), z1)]
            U += [(k / n * math.tau * rm / real, z0 / real), (k / n * math.tau * rm / real, z1 / real)]
        F = [(2 * k, 2 * k + 2, 2 * k + 3, 2 * k + 1) for k in range(n)]
        if cap:
            F.append(tuple(range(1, 2 * n + 1, 2)))
        return mesh(name, V, F, U, mat, True)

    def box(name, mat, size, at, ang):
        bpy.ops.mesh.primitive_cube_add(size=1, location=at, rotation=(0, 0, ang))
        o = bpy.context.active_object
        o.scale = size
        o.data.materials.append(mat)
        return o
    def facets(name, polys, mat, real=2.0, bevel=0.0):
        """Flat stone faces, each with its photo laid on at real size in its own plane (seams fall on the arrises).
        T110: `bevel` softens the arrises (m; Gate 13c's art lead: "razor corners")."""
        V, F, UV = [], [], []
        for poly in polys:
            pts = [Vector(p) for p in poly]
            nrm = (pts[1] - pts[0]).cross(pts[2] - pts[0])
            h = Vector((nrm.x, nrm.y, 0))
            t = Vector((-h.y, h.x, 0)).normalized() if h.length > 1e-9 else Vector((1, 0, 0))
            F.append(tuple(range(len(V), len(V) + len(pts))))
            for p in pts:
                V.append(tuple(p))
                UV.append((p.dot(t) / real, p.z / real))
        ob = mesh(name, V, F, UV, mat, False)
        if bevel:
            bm = bmesh.new()
            bm.from_mesh(ob.data)
            bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-4)
            eds = [e for e in bm.edges if len(e.link_faces) == 2 and e.calc_face_angle(0.0) > math.radians(14)]
            bmesh.ops.bevel(bm, geom=eds, offset=bevel, segments=3, profile=0.5, affect="EDGES", clamp_overlap=True)
            bm.to_mesh(ob.data)
            bm.free()
        return ob

    def hexagon(r, z):                         # its corners at 30 + 60k degrees: one toward the camera (-90)
        return [Vector((math.cos(math.radians(30 + 60 * k)) * r, math.sin(math.radians(30 + 60 * k)) * r, z)) for k in range(6)]

    def prism(name, r0, r1, z0, z1, mat, real=2.0, cap=True, bevel=0.0):
        b, t = hexagon(r0, z0), hexagon(r1, z1)
        polys = [[b[k], b[(k + 1) % 6], t[(k + 1) % 6], t[k]] for k in range(6)]
        return facets(name, polys + ([t] if cap else []), mat, real, bevel)

    def hull(B, zb, T, zh):
        """The planes joining two convex rings (counter-clockwise, B below at zb, T above at zh): every face holds an
        edge of one ring and the corner of the other that leans out the same way (the broaches)."""
        def edges(P):
            return sorted((math.atan2(-(P[(i + 1) % len(P)] - P[i]).x, (P[(i + 1) % len(P)] - P[i]).y) % math.tau, i)
                          for i in range(len(P)))
        eb, et = edges(B), edges(T)
        ib, it = eb[0][1], et[0][1]
        b3 = lambda i: Vector((B[i % len(B)].x, B[i % len(B)].y, zb))
        t3 = lambda i: Vector((T[i % len(T)].x, T[i % len(T)].y, zh))
        polys = []
        for ang, which, i in sorted([(a, 0, i) for a, i in eb] + [(a, 1, i) for a, i in et]):
            if which == 0:
                polys.append([b3(i), b3(i + 1), t3(it)])
                ib = (i + 1) % len(B)
            else:
                polys.append([b3(ib), t3(i + 1), t3(i)])
                it = (i + 1) % len(T)
        return polys
    # ---- the plinth, the square storey, the broaches up to the six sides, the six-sided tower up to the gallery
    pts, ln = square(3.1, RC + 0.08)
    pts2, ln2 = square(3.06, RC + 0.08)
    loft("plinth", [(0.0, pts, ln), (ZP, pts2, ln2), (ZP + 0.02, *square(A0 - 0.12))], stone, real=1.6)      # T189: its top closed in under the
    #                                             storey: open, a slit a few pixels high ran along it, clear through the house
    sq0, sq1 = square(A0), square(A1, 0.1)      # T189: the rounding dies out as the storey rises: carried up into the broaches it stood out
    #                                             past the shaded side as a thin bright blade
    loft("storey", [(ZP, *sq0), (zc, *sq1)], wallm)
    facets("broaches", hull([Vector((p.x, p.y)) for p in sq1[0]], zc, [Vector((p.x, p.y)) for p in hexagon(H0, 0)], zt), wallm,
           bevel=0.16)
    prism("tower", H0, H1, zt, zg, wallm, cap=False, bevel=0.18)
    prism("t_corbel", H1 + 0.04, H1 + 0.62, zg - 0.85, zg, stone, real=1.6, cap=False, bevel=0.05)
    prism("t_gallery", H1 + 0.68, H1 + 0.68, zg, zg + 0.24, stone, real=1.6, bevel=0.04)
    zl = zg + 0.24
    rrng = np.random.default_rng(111)
    hx = hexagon(H1 + 0.58, 0)                             # the gallery rail: true height (1 m), posts every ~0.4 m
    for k in range(6):
        c0, c1 = hx[k], hx[(k + 1) % 6]
        for i in range(6):
            p = c0 + (c1 - c0) * (i / 6)
            bpy.ops.mesh.primitive_cylinder_add(vertices=6, radius=0.024, depth=1.0, location=(p.x, p.y, zl + 0.5),
                                                rotation=(rrng.normal(0, 0.03), rrng.normal(0, 0.03), 0))   # draft 2: bent
            bpy.context.active_object.data.materials.append(iron)
        mid, ang, lng = (c0 + c1) / 2, math.atan2((c1 - c0).y, (c1 - c0).x), (c1 - c0).length
        for zr in (zl + 0.52, zl + 1.0):
            o = box("rail", iron, (lng + 0.05, 0.05, 0.05), (mid.x, mid.y, zr - abs(rrng.normal(0, 0.02))), ang)
            o.rotation_euler.x = rrng.normal(0, 0.012)
    RG = 1.5                                               # the lantern room: six-sided, a stone base, 2.2 m of glazing
    prism("lantern_wall", RG + 0.05, RG + 0.05, zl, zl + 0.6, stone, real=1.6, bevel=0.04)
    prism("lantern_glass", RG, RG, zl + 0.6, zl + 2.8, glass, cap=False)
    for k, p in enumerate(hexagon(RG + 0.01, zl + 1.7)):   # the mullions at its corners and the iron bands round it
        box("mullion", iron, (0.09, 0.09, 2.2), p, math.radians(30 + 60 * k))
    for zr in (zl + 0.62, zl + 1.7, zl + 2.8):
        prism("band", RG + 0.03, RG + 0.03, zr - 0.04, zr + 0.04, iron, cap=False)
    dome = hexagon(RG + 0.3, zl + 2.8)                     # the lead dome: six planes up to the finial
    apex = Vector((0, 0, zl + 4.1))
    facets("dome", [[dome[k], dome[(k + 1) % 6], apex] for k in range(6)], lead, bevel=0.05)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, radius=0.21, location=(0, 0, zl + 4.25))
    bpy.context.active_object.data.materials.append(lead)
    bpy.ops.mesh.primitive_cylinder_add(vertices=6, radius=0.025, depth=0.8, location=(0, 0, zl + 4.75))
    bpy.context.active_object.data.materials.append(iron)
    LANTERN["glass"] = Vector((0, 0, zl + 1.7))
    # ---- on the faces the camera sees (south, grid +y: -135 degrees; east, grid +x: -45 degrees): the door, its
    # hood and step on the south face, a slit each in the storey; slits up the round tower toward the camera
    half = lambda z: A0 + (A1 - A0) * (z - ZP) / (zc - ZP)
    S, E = -0.75 * math.pi, -0.25 * math.pi

    def on_face(face, off, z, out):
        nn = Vector((math.cos(face), math.sin(face), 0))
        t = Vector((-nn.y, nn.x, 0))
        return nn, t, nn * (half(z) + out) + t * off + Vector((0, 0, z))
    lrng = np.random.default_rng(110)

    def surround(nn, t, p, w, h, depth, jw, lh, sill_out):
        """T110: an opening set in a reveal (Gate 13c's art lead: "flat black holes"): dressed jambs, a lintel and a
        sill standing `depth` m proud of the wall at p (the opening's centre on the wall's face), chamfered and worn;
        the opening itself stays on the wall's face, so its sides and sill show their depth."""
        up = Vector((0, 0, 1))
        c = nn * (depth / 2 - 0.04)
        for sg in (-1, 1):
            q = p + t * sg * (w / 2 + jw / 2) + c
            hewn("jamb", q - up * (h / 2 + 0.02), q + up * (h / 2 + lh * 0.3), t, jw / 2, depth / 2 + 0.04, dressed, lrng,
                 chamf=0.025, jit=0.008, worn=0.01, real=1.6)
        q = p + up * (h / 2 + lh / 2) + c
        hewn("lintel", q - t * (w / 2 + jw + 0.04), q + t * (w / 2 + jw + 0.04), up, lh / 2, depth / 2 + 0.04, dressed, lrng,
             chamf=0.03, jit=0.008, worn=0.015, real=1.6)
        if sill_out:
            q = p - up * (h / 2 + 0.05) + nn * (depth / 2 + sill_out / 2 - 0.04)
            hewn("sill", q - t * (w / 2 + jw + 0.02), q + t * (w / 2 + jw + 0.02), up, 0.05, depth / 2 + sill_out / 2 + 0.04,
                 dressed, lrng, chamf=0.02, jit=0.006, worn=0.01, real=1.6)
            b = p - up * (h / 2 + 0.1) + nn * 0.012                               # its run-off below
            ln = lrng.uniform(0.7, 1.4)
            add_quad("drip", [b - t * (w / 2 + 0.12) - up * ln, b + t * (w / 2 + 0.12) - up * ln, b + t * (w / 2 + 0.12),
                              b - t * (w / 2 + 0.12)], [(0, 0), (1, 0), (1, 1), (0, 1)], drip)

    nn, t, p = on_face(S, -0.6, ZP + 1.0, 0.02)
    add_quad("door", [p - t * 0.5 + Vector((0, 0, -1.0)), p + t * 0.5 + Vector((0, 0, -1.0)), p + t * 0.5 + Vector((0, 0, 1.05)),
                      p - t * 0.5 + Vector((0, 0, 1.05))], [(0, 0), (1, 0), (1, 1), (0, 1)], door)
    nn, t, p = on_face(S, -0.6, ZP + 1.02, 0.0)
    surround(nn, t, p, 1.0, 2.05, 0.2, 0.22, 0.3, 0.0)
    nn, t, p = on_face(S, -0.6, ZP + 2.5, 0.2)
    box("hood", stone, (0.2, 1.6, 0.14), p, S)
    q = nn * 3.32 + t * -0.6                                             # draft 2: a worn step, its arrises rounded
    hewn("step", q - Vector((0, 0, 0.05)), q + Vector((0, 0, 0.34)), t, 0.58, 0.25, dressed, lrng, chamf=0.07, jit=0.015,
         worn=0.03, real=1.6)

    def slit(p, t, nn):
        add_quad("slit", [p - t * 0.11 + Vector((0, 0, -0.36)), p + t * 0.11 + Vector((0, 0, -0.36)),
                          p + t * 0.11 + Vector((0, 0, 0.36)), p - t * 0.11 + Vector((0, 0, 0.36))],
                 [(0, 0), (1, 0), (1, 1), (0, 1)], dark)
        surround(nn, t, p - nn * 0.015, 0.22, 0.72, 0.15, 0.18, 0.22, 0.07)
    for face, off, z in ((S, 1.3, 1.6), (E, -0.4, 1.6)):
        nn, t, p = on_face(face, off, ZP + z, 0.015)
        slit(p, t, nn)
    inr = lambda z: (H0 + (H1 - H0) * (z - zt) / (zg - zt)) * math.cos(math.pi / 6)
    for face, off, z in ((-2 * math.pi / 3, 0.25, 1.6), (-math.pi / 3, -0.3, 5.1), (-2 * math.pi / 3, -0.1, 7.6), (-math.pi / 3, 0.3, 11.1)):
        nn = Vector((math.cos(face), math.sin(face), 0))  # the two faces either side of the front arris
        t = Vector((-nn.y, nn.x, 0))
        slit(nn * (inr(zt + z) + 0.015) + t * off + Vector((0, 0, zt + z)), t, nn)
    # T110: rust run down from the gallery's iron over the tower's faces the camera sees (Gate 13c's art lead)
    for face in (math.pi, -2 * math.pi / 3, -math.pi / 3, 0.0):
        nn = Vector((math.cos(face), math.sin(face), 0))
        t = Vector((-nn.y, nn.x, 0))
        for _ in range(6):
            z1 = zg - 0.86
            z0 = z1 - lrng.uniform(1.5, 5.5)
            w_ = lrng.uniform(0.2, 0.7)
            off = lrng.uniform(-0.6, 0.6)
            pts = [nn * (inr(z0) + 0.012) + t * (off - w_ / 2) + Vector((0, 0, z0)),
                   nn * (inr(z0) + 0.012) + t * (off + w_ / 2) + Vector((0, 0, z0)),
                   nn * (inr(z1) + 0.012) + t * (off + w_ / 2) + Vector((0, 0, z1)),
                   nn * (inr(z1) + 0.012) + t * (off - w_ / 2) + Vector((0, 0, z1))]
            add_quad("rust", pts, [(0, 0), (1, 0), (1, 1), (0, 1)], rust)
    return zl + 5.15


def components(rows):
    seen = set()
    out = []
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch not in GROUPS or (x, y) in seen:
                continue
            kind = GROUPS[ch]
            stack, tiles = [(x, y)], []
            seen.add((x, y))
            while stack:
                tx, ty = stack.pop()
                tiles.append((tx, ty))
                for nx, ny in ((tx + 1, ty), (tx - 1, ty), (tx, ty + 1), (tx, ty - 1)):
                    if 0 <= ny < len(rows) and 0 <= nx < len(rows[ny]) and (nx, ny) not in seen \
                            and rows[ny][nx] in GROUPS and GROUPS[rows[ny][nx]] == kind:
                        seen.add((nx, ny))
                        stack.append((nx, ny))
            xs, ys = [t[0] for t in tiles], [t[1] for t in tiles]
            doors = [t for t in tiles if rows[t[1]][t[0]] in DOORS]
            out.append((kind, min(xs), min(ys), max(xs), max(ys), doors))
    return out


def render(kind, x0, y0, x1, y1, doors, tmp, anchors, over=None, mock=None, lanterns=False, tag=None, scale=None):
    tag = tag or "%d_%d" % (x0, y0)                     # T91: a kit piece's files are bld_kit_<id> ("kit_<id>")
    w, d = x1 - x0 + 1, y1 - y0 + 1
    pad = 64 if kind in PRESETS else 0          # room for eaves and the jetty beyond the footprint
    tall = LH_TALL if kind == "lighthouse" else (over or {}).get("tall", PRESETS[kind]["tall"]) if kind in PRESETS else WALL_H + 0.75 * min(w, d) * TILE_M * 1.414 + 1.0
    width = (w + d) * 48 + 48 + pad
    works = (over or {}).get("fill", PRESETS.get(kind, {}).get("fill"))         # T180: the mill, its corner down in the race
    bottom = BOTTOM + (34 if works else 0)
    height = int((w + d) * 32 + tall * PX_PER_M * math.cos(ELEV) + bottom + 30)
    anchor_y = height - bottom - 16 * (w + d)
    # Rendered on a larger canvas with room for the shadow, which falls to the
    # right and away, as long as the building is tall, and for the soft
    # darkening round the foot of the walls.
    sx, sy = props3d.game_sun()
    tall_px = tall * PX_PER_M * math.cos(ELEV)
    ext_l, ext_dn = (260, 220) if kind in PRESETS else (150, 110)       # the inn's wide halo needs more room
    ext_r, ext_up = int(sx * tall_px) + 80 + pad, int(-sy * tall_px) + 40 + pad
    S = scale or (SCALE if kind.startswith(("village", "norse")) else 1.0)       # T84: the slice's houses are stored at 1.5x, drawn at 1/1.5
    cw, ch = width + ext_l + ext_r, height + ext_up + ext_dn
    sc = new_scene(cw, ch, anchor_y + ext_up, width / 2 + ext_l, S)
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    if kind == "lighthouse":
        lighthouse(x0, y0, x1, y1, cx, cy)
    elif kind in PRESETS:
        timber_house(x0, y0, x1, y1, doors, cx, cy, preset=kind, over=over, door_u=(doors[0][0] - cx) * TILE_M * math.sqrt(2) if doors else 0.0)
    else:
        house(x0, y0, x1, y1, doors, cx, cy)
    if works:                                           # T180: the mill's wheel stands on its dark side
        import mill
        mill.fill_light(sc)
        works = mill.land(sys.modules[__name__], mill.CENTRE)
    elif kind.startswith("village"):
        shade_light(sc)
    if os.environ.get("HOUSE_THREADS"):                  # T189: several side by side (--work)
        sc.render.threads_mode, sc.render.threads = "FIXED", int(os.environ["HOUSE_THREADS"])
    if "glass" in LANTERN:                              # T90: the lantern glass's pixel, as an offset from the footprint centre's
        from bpy_extras.object_utils import world_to_camera_view
        def px(v):
            c = world_to_camera_view(sc, sc.camera, v)
            return Vector((c.x * sc.render.resolution_x, (1 - c.y) * sc.render.resolution_y))
        lp, fp = px(LANTERN.pop("glass")), px(Vector((0, 0, 0)))
        a = [width / 2 * S, anchor_y * S]               # the bld_ anchor (the footprint centre in the stored image)
        anchors["saltmere/lantern_" + tag] = [round(a[0] + lp.x - fp.x, 1), round(a[1] + lp.y - fp.y, 1)]
        if "glass2" in LANTERN:                         # T180: the one by the mill's wheel
            lp = px(LANTERN.pop("glass2"))
            anchors["saltmere/lantern2_" + tag] = [round(a[0] + lp.x - fp.x, 1), round(a[1] + lp.y - fp.y, 1)]
    if lanterns:
        return
    if os.environ.get("RENDER_GREY"):                   # T116: the target panel's shape renders (as render_rocks.py's)
        grey = mat_colour("grey", (0.45, 0.45, 0.45), 0.8)
        for o in bpy.data.objects:
            if o.type == "MESH" and not any(m and m.name.startswith("holdout") for m in o.data.materials):
                o.data.materials.clear()
                o.data.materials.append(grey)
    img, shadow = props3d.render_passes(sc, tmp, 32, ao_floor=0.1, model_z=-0.86 if works else None, catcher=works or None,
                                        half=not works)
    out = mock or os.path.join(OUT, "bld_%s.png" % tag)
    if S != 1.0:                                        # the shadow passes stay at 1x (they are soft anyway)
        shadow = np.asarray(Image.fromarray(shadow.astype(np.float32), "F").resize((cw, ch), Image.BILINEAR))
    img = img.crop((round(ext_l * S), round(ext_up * S), round((ext_l + width) * S), round((ext_up + height) * S)))
    if kind.startswith(("village", "norse")):           # T83: a light unsharp mask on the colour pass only
        sharp = img.convert("RGB").filter(ImageFilter.UnsharpMask(radius=1, percent=60, threshold=0))
        sharp.putalpha(img.getchannel("A"))
        img = sharp
    if mock:                                            # T85: a picture only; tiles/ and data/props.gd stay as they are
        img.save(out, optimize=True)
        print(kind, (x0, y0), "->", out, img.size, flush=True)
        return
    if not PRESETS.get(kind, {}).get("boarded"):         # T194: 256 colours lost the rust on the mill's boards: it keeps its own
        img = img.quantize(256, method=Image.Quantize.FASTOCTREE)
    img.save(out, optimize=True)
    # the ground shadow (sun shadow + darkening along the walls), stored at half size
    ys, xs = np.nonzero(shadow > 0)
    bx0, by0 = max(0, xs.min() - 2), max(0, ys.min() - 2)
    if bx0 == 0 or by0 == 0 or xs.max() >= shadow.shape[1] - 1 or ys.max() >= shadow.shape[0] - 1:
        print("  warning: the shadow of", (x0, y0), "touches the edge of its canvas")
    sh = props3d.shadow_image(shadow[by0:ys.max() + 2, bx0:xs.max() + 2])
    sh = sh.resize((max(1, sh.width // 2), max(1, sh.height // 2)), Image.LANCZOS)
    sh.save(os.path.join(OUT, "bldshadow_%s.png" % tag), optimize=True)
    anchors["saltmere/bldshadow_" + tag] = [round((width / 2 + ext_l - bx0) / 2, 1), round((anchor_y + ext_up - by0) / 2, 1), 0.5]
    if S != 1.0 or tag.startswith("kit_"):    # the building's own anchor (screen px of the stored image's footprint centre) and its stored scale
        anchors["saltmere/bld_" + tag] = [round(width / 2 * S, 1), round(anchor_y * S, 1), S]
    else:
        anchors.pop("saltmere/bld_" + tag, None)
    print(kind, (x0, y0, x1, y1), "->", os.path.basename(out), "%dx%d" % (width, height), "shadow", sh.size, flush=True)


def mannequin(u, v):
    """A 1.83 m grey figure standing at (u, v) metres from the footprint centre, for scale in the preview."""
    m = mat_colour("man", (0.35, 0.35, 0.37), 0.8)
    M = TILE_M * math.sqrt(2)

    def part(op, z, **kw):
        op(location=g2w(u / M, v / M, z), **kw)
        bpy.context.active_object.data.materials.append(m)
        return bpy.context.active_object
    for dx in (-0.1, 0.1):
        part(bpy.ops.mesh.primitive_cylinder_add, 0.44, vertices=10, radius=0.075, depth=0.88).location.x += dx * TILE_M / M
    torso = part(bpy.ops.mesh.primitive_cube_add, 1.2, size=1)
    torso.scale = (0.4, 0.22, 0.64)
    part(bpy.ops.mesh.primitive_cylinder_add, 1.55, vertices=10, radius=0.05, depth=0.12)
    part(bpy.ops.mesh.primitive_uv_sphere_add, 1.71, segments=14, ring_count=8, radius=0.12)
    for dx in (-0.27, 0.27):
        part(bpy.ops.mesh.primitive_cylinder_add, 1.15, vertices=8, radius=0.05, depth=0.7).location.x += dx * TILE_M / M


def preview(path):
    """One render of each kind at its preset footprint with a mannequin beside it, on one contact sheet.
    Writes only the sheet (tools/.cache unless a directory is given); nothing in tiles/ or data/ changes."""
    path = path if os.path.dirname(path) else os.path.join(CACHE, path)
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    tiles = []
    with tempfile.TemporaryDirectory() as tmp:
        for kind, K in PRESETS.items():
            w, d = K["foot"]
            width = (w + d) * 48 + 48 + 64
            height = int((w + d) * 32 + K["tall"] * PX_PER_M * math.cos(ELEV) + BOTTOM + 30)
            sc = new_scene(width, height, height - BOTTOM - 16 * (w + d))
            timber_house(0, 0, w - 1, d - 1, [], (w - 1) / 2, (d - 1) / 2, preset=kind)
            hd = d * TILE_M * math.sqrt(2) / 2
            mannequin(-2.4, hd + 0.9)
            img, _ = props3d.render_passes(sc, tmp, 24, ao_floor=0.1)
            img = img.crop(img.getbbox())
            print("preview", kind, img.size, flush=True)
            tiles.append((kind, img))
    cols = 3
    cw, ch = max(t.width for _, t in tiles) + 20, max(t.height for _, t in tiles) + 40
    sheet = Image.new("RGBA", (cols * cw, ((len(tiles) + cols - 1) // cols) * ch), (96, 92, 84, 255))
    dr = ImageDraw.Draw(sheet)
    for i, (kind, img) in enumerate(tiles):
        ox, oy = (i % cols) * cw, (i // cols) * ch
        sheet.alpha_composite(img, (ox + (cw - img.width) // 2, oy + 30 + ch - 40 - img.height))
        dr.text((ox + 10, oy + 8), "%s  %dx%d" % ((kind,) + PRESETS[kind]["foot"]), fill=(240, 240, 230, 255))
    sheet.convert("RGB").save(path)
    print("wrote", path)


if __name__ == "__main__":
    if "--preview" in sys.argv:
        make_textures()
        preview(sys.argv[sys.argv.index("--preview") + 1] if sys.argv[-1] != "--preview" else "buildings_preview.png")
        sys.exit(0)
    rows = re.findall(r'^\t"([^"]*)",$', open(WORLD).read(), re.M)
    make_textures()
    if "--look" in sys.argv:       # python3 tools/render_buildings.py 8_58 --look norse_cottage --out tools/mockups/house_norse.png
        a = sys.argv
        look, outp, fp = a[a.index("--look") + 1], a[a.index("--out") + 1], a[1]
        comp = [c for c in components(rows) if "%d_%d" % (c[1], c[2]) == fp][0]
        with tempfile.TemporaryDirectory() as tmp:
            render(look, *comp[1:], tmp, {}, None, mock=outp)
        sys.exit(0)
    anchors = props3d.load_data()
    if "--lanterns" in sys.argv:    # T90: only the lantern anchors (every LOOKS house with a lantern); no PNG changes
        with tempfile.TemporaryDirectory() as tmp:
            for comp in components(rows):
                if (comp[1], comp[2]) in LOOKS:
                    preset, over = LOOKS[(comp[1], comp[2])]
                    LANTERN.clear()
                    render(preset, *comp[1:], tmp, anchors, over, lanterns=True)
        props3d.save_data(anchors)
        sys.exit(0)
    if "--file" in sys.argv:         # T189: --work's pictures and anchors into the game
        work = sys.argv[sys.argv.index("--file") + 1]
        import shutil
        for f in sorted(os.listdir(work)):
            if f.endswith(".json"):
                anchors.update(json.load(open(os.path.join(work, f))))
            elif f.endswith(".png") and f.startswith(("bld_", "bldshadow_")):
                shutil.copyfile(os.path.join(work, f), os.path.join(OUT, f))
                print("filed", f)
        props3d.save_data(anchors)
        sys.exit(0)
    if "--work" in sys.argv:         # T189: --kit <id ...> --work <dir>: nothing in the game changes, so several run side by side (HOUSE_THREADS=1)
        k_ = sys.argv.index("--work")
        OUT = sys.argv[k_ + 1]
        del sys.argv[k_:k_ + 2]
        os.makedirs(OUT, exist_ok=True)
        anchors = {}
        props3d.save_data = lambda a, f=os.path.join(OUT, "%s.json" % sys.argv[-1]): json.dump(a, open(f, "w"))
    if "--kit" in sys.argv:          # T91: python3 tools/render_buildings.py --kit [id ...]   (none: all, the slice's four from LOOKS)
        ids = [a for a in sys.argv[sys.argv.index("--kit") + 1:] if not a.startswith("--")]
        every = {**KIT, **KIT_ONE_OFFS}
        with tempfile.TemporaryDirectory() as tmp:
            for kid, (preset, (w, d), dc, over) in every.items():
                if ids and kid not in ids:
                    continue
                LANTERN.clear()
                render(preset, 0, 0, w - 1, d - 1, [(dc, d - 1)], tmp, anchors, over, tag="kit_" + kid, scale=1.0)
                props3d.save_data(anchors)
            for kid, (x, y) in KIT_SLICE.items():
                if ids and kid not in ids:
                    continue
                comp = ([c for c in components(rows) if (c[1], c[2]) == (x, y)] or [None])[0]
                if comp is None:     # T110: the town moved (T92), so the slice's tile is empty: its footprint from town.py PIECES
                    w, d, dc = SLICE_FOOT[kid]
                    comp = (None, 0, 0, w - 1, d - 1, [] if dc is None else [(dc, d - 1)])
                preset, over = LOOKS[(x, y)]
                LANTERN.clear()
                anchors.pop("saltmere/lantern_kit_" + kid, None)
                render(preset, *comp[1:], tmp, anchors, over, tag="kit_" + kid, scale=1.0)
                props3d.save_data(anchors)
        props3d.save_data(anchors)
        sys.exit(0)
    only = set(sys.argv[1:])               # e.g. "inn": render just that kind and touch nothing else
    if not only:
        for k in [k for k in anchors if k.startswith("saltmere/bldshadow_") and not k.startswith("saltmere/bldshadow_kit_")]:
            del anchors[k]                  # buildings may have moved
        for f in os.listdir(OUT):
            if f.startswith("bldshadow_") and f.endswith(".png") and not f.startswith("bldshadow_kit_"):
                os.remove(os.path.join(OUT, f))
    with tempfile.TemporaryDirectory() as tmp:
        for comp in components(rows):
            over = None
            if (comp[1], comp[2]) in LOOKS:               # T81: the slice's four houses
                preset, over = LOOKS[(comp[1], comp[2])]
                comp = (preset,) + comp[1:]
            if only and comp[0] not in only and "%d_%d" % (comp[1], comp[2]) not in only:
                continue
            render(*comp, tmp, anchors, over)
            props3d.save_data(anchors)
