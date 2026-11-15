#!/usr/bin/env python3
"""Pre-renders the buildings of a map (houses, the lighthouse) in Blender.

Reads the map rows (data/world_saltmere.gd), finds every building (connected
tiles of H/n = house, L = lighthouse), models it at its exact footprint with
pitched slate roof, half-timbered walls, a door on the side marked 'n',
chimney and stone footing, and renders it with the same orthographic camera
as the characters (tools/render_chars.py), so scale and angle match.

    pip install bpy
    python3 tools/render_buildings.py

Output: tiles/saltmere/bld_<x0>_<y0>.png per building (x0, y0 = its top-left
tile), plus bldshadow_<x0>_<y0>.png: its shadow on the ground (sun shadow and
the darkening along the foot of the walls), half size, with where it goes
recorded in data/props.gd. In each image the centre of the footprint, on the ground, is at pixel
(width / 2, height - BOTTOM - 16 * (w + d)), w x d = footprint in tiles;
main.gd places it with the same formula. Photo textures come from Poly Haven
(CC0) via tools/polyhaven.py.
"""
import math
import os
import re
import sys
import tempfile

import bpy
import bmesh
import numpy as np
from mathutils import Vector
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from polyhaven import photo, CACHE  # noqa: E402
from fetch_textures import tiled, level, tint  # noqa: E402
import render_props3d as props3d  # noqa: E402  (the shared sun and the shadow passes)

WORLD = os.path.join(HERE, "..", "data", "world_saltmere.gd")
OUT = os.path.join(HERE, "..", "tiles", "saltmere")
ELEV = math.asin(64 / 96)
PX_PER_M = 88 / (1.83 * math.cos(ELEV))     # same scale as the characters
TILE_M = 48 / PX_PER_M                       # world offset of one grid step along each screen axis
BOTTOM = 20                                  # px below the footprint's front corner
WALL_H = 2.5
GROUPS = {"H": "house", "n": "house", "L": "lighthouse"}


def g2w(gx, gy, z=0.0):
    """Grid coordinates (tiles, relative to the building centre) -> Blender world."""
    return Vector((TILE_M * (gx - gy), -TILE_M * (gx + gy), z))


# ------------------------------------------------------------------ textures (built once into tools/.cache)

def tex_path(name):
    return os.path.join(CACHE, "bld_" + name + ".png")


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

    facade(256).save(tex_path("facade"))
    facade(64, door=True).save(tex_path("door"))
    plaster.save(tex_path("plaster"))
    tiled(photo("grey_roof_tiles"), 256, 256, target=0.28).save(tex_path("roof"))
    tiled(photo("castle_wall_slates"), 256, 256, target=0.36).save(tex_path("stone"))
    tiled(photo("rock_face_03"), 256, 256, target=0.3).save(tex_path("rock"))
    # lighthouse: whitewash with two red bands
    lh = tint(tiled(photo("white_rough_plaster"), 256, 512, target=0.7), (0.98, 0.95, 0.88))
    a = np.asarray(lh).astype(float)
    for y0, y1 in [(0.30, 0.42), (0.62, 0.74)]:
        a[int(512 * (1 - y1)):int(512 * (1 - y0))] *= np.array([0.62, 0.22, 0.18]) / 0.7
    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(tex_path("lighthouse"))


# ------------------------------------------------------------------ scene

def mat_image(name, img, rough=0.85, emit=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    t = nt.nodes.new("ShaderNodeTexImage")
    t.image = bpy.data.images.load(tex_path(img))
    nt.links.new(t.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = rough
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


def new_scene(width, height, anchor_y, anchor_x=None):
    """Scene with the game's camera; the footprint centre lands at pixel
    (anchor_x, anchor_y) (anchor_x defaults to the middle)."""
    if anchor_x is None:
        anchor_x = width / 2
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = 32
    sc.cycles.use_denoising = True
    sc.render.film_transparent = True
    sc.render.resolution_x, sc.render.resolution_y = width, height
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


def lighthouse(x0, y0, x1, y1, cx, cy):
    wallm = mat_image("lh", "lighthouse", rough=0.9)
    rock = mat_image("rock", "rock")
    iron = mat_colour("iron", (0.12, 0.12, 0.12), 0.5, 0.8)
    glass = mat_colour("lamp", (1.0, 0.82, 0.45), 0.2, 0.0, emit=4.0)
    slate = mat_colour("cap", (0.16, 0.16, 0.18), 0.5, 0.3)
    h = 8.0
    r0 = (x1 - x0 + 1) * TILE_M * 0.62
    bpy.ops.mesh.primitive_cone_add(vertices=24, radius1=r0, radius2=r0 * 0.68, depth=h, location=(0, 0, h / 2))
    tower = bpy.context.active_object
    tower.data.materials.append(wallm)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.uv.cylinder_project(direction="ALIGN_TO_OBJECT", scale_to_bounds=True)
    bpy.ops.object.mode_set(mode="OBJECT")
    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=r0 * 0.95, depth=0.15, location=(0, 0, h + 0.05))
    bpy.context.active_object.data.materials.append(iron)
    for i in range(16):                       # gallery railing
        a = i / 16 * math.tau
        bpy.ops.mesh.primitive_cylinder_add(vertices=6, radius=0.03, depth=0.6, location=(math.cos(a) * r0 * 0.92, math.sin(a) * r0 * 0.92, h + 0.4))
        bpy.context.active_object.data.materials.append(iron)
    bpy.ops.mesh.primitive_torus_add(major_radius=r0 * 0.92, minor_radius=0.03, location=(0, 0, h + 0.7))
    bpy.context.active_object.data.materials.append(iron)
    bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=r0 * 0.55, depth=1.2, location=(0, 0, h + 0.7))
    bpy.context.active_object.data.materials.append(glass)
    bpy.ops.mesh.primitive_cone_add(vertices=12, radius1=r0 * 0.66, radius2=0.05, depth=1.1, location=(0, 0, h + 1.85))
    bpy.context.active_object.data.materials.append(slate)
    door = mat_image("door", "door")
    a = Vector((-0.45, -r0 * 0.99, 0))
    b = Vector((0.45, -r0 * 0.99, 0))
    rot = lambda v: Vector((v.x * math.cos(-0.785) - v.y * math.sin(-0.785), v.x * math.sin(-0.785) + v.y * math.cos(-0.785), v.z))
    add_quad("door", [rot(a), rot(b), rot(b) + Vector((0, 0, 2.0)), rot(a) + Vector((0, 0, 2.0))], [(0, 0), (1, 0), (1, 0.8), (0, 0.8)], door)
    rng = np.random.default_rng(4)
    for i in range(9):                       # rocks around the foot
        a = rng.random() * math.tau
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=0.35 + rng.random() * 0.3,
                                              location=(math.cos(a) * r0 * 1.05, math.sin(a) * r0 * 1.05, 0.05))
        o = bpy.context.active_object
        o.scale = (1.0, 0.8 + rng.random() * 0.4, 0.55)
        o.data.materials.append(rock)
    return h + 2.5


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
            doors = [t for t in tiles if rows[t[1]][t[0]] == "n"]
            out.append((kind, min(xs), min(ys), max(xs), max(ys), doors))
    return out


def render(kind, x0, y0, x1, y1, doors, tmp, anchors):
    w, d = x1 - x0 + 1, y1 - y0 + 1
    tall = 11.0 if kind == "lighthouse" else WALL_H + 0.75 * min(w, d) * TILE_M * 1.414 + 1.0
    width = (w + d) * 48 + 48
    height = int((w + d) * 32 + tall * PX_PER_M * math.cos(ELEV) + BOTTOM + 30)
    anchor_y = height - BOTTOM - 16 * (w + d)
    # Rendered on a larger canvas with room for the shadow, which falls to the
    # right and away, as long as the building is tall, and for the soft
    # darkening round the foot of the walls.
    sx, sy = props3d.game_sun()
    tall_px = tall * PX_PER_M * math.cos(ELEV)
    ext_l, ext_dn = 150, 110
    ext_r, ext_up = int(sx * tall_px) + 80, int(-sy * tall_px) + 40
    sc = new_scene(width + ext_l + ext_r, height + ext_up + ext_dn, anchor_y + ext_up, width / 2 + ext_l)
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    if kind == "lighthouse":
        lighthouse(x0, y0, x1, y1, cx, cy)
    else:
        house(x0, y0, x1, y1, doors, cx, cy)
    img, shadow = props3d.render_passes(sc, tmp, 32, ao_floor=0.1)
    out = os.path.join(OUT, "bld_%d_%d.png" % (x0, y0))
    img.crop((ext_l, ext_up, ext_l + width, ext_up + height)).quantize(256, method=Image.Quantize.FASTOCTREE).save(out, optimize=True)
    # the ground shadow (sun shadow + darkening along the walls), stored at half size
    ys, xs = np.nonzero(shadow > 0)
    bx0, by0 = max(0, xs.min() - 2), max(0, ys.min() - 2)
    if bx0 == 0 or by0 == 0 or xs.max() >= shadow.shape[1] - 1 or ys.max() >= shadow.shape[0] - 1:
        print("  warning: the shadow of", (x0, y0), "touches the edge of its canvas")
    sh = props3d.shadow_image(shadow[by0:ys.max() + 2, bx0:xs.max() + 2])
    sh = sh.resize((max(1, sh.width // 2), max(1, sh.height // 2)), Image.LANCZOS)
    sh.save(os.path.join(OUT, "bldshadow_%d_%d.png" % (x0, y0)), optimize=True)
    anchors["saltmere/bldshadow_%d_%d" % (x0, y0)] = [round((width / 2 + ext_l - bx0) / 2, 1), round((anchor_y + ext_up - by0) / 2, 1), 0.5]
    print(kind, (x0, y0, x1, y1), "->", os.path.basename(out), "%dx%d" % (width, height), "shadow", sh.size, flush=True)


if __name__ == "__main__":
    rows = re.findall(r'^\t"([^"]*)",$', open(WORLD).read(), re.M)
    make_textures()
    anchors = props3d.load_data()
    for k in [k for k in anchors if k.startswith("saltmere/bldshadow_")]:
        del anchors[k]                      # buildings may have moved
    for f in os.listdir(OUT):
        if f.startswith("bldshadow_") and f.endswith(".png"):
            os.remove(os.path.join(OUT, f))
    with tempfile.TemporaryDirectory() as tmp:
        for comp in components(rows):
            render(*comp, tmp, anchors)
            props3d.save_data(anchors)
