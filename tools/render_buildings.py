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
GROUPS = {"H": "house", "n": "house", "L": "lighthouse", "I": "inn", "i": "inn"}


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

    timber.save(tex_path("timber"))
    level(photo("wood_planks_dirt"), 0.22).resize((256, 256)).save(tex_path("planks"))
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


def timber_house(x0, y0, x1, y1, doors, cx, cy, storeys=2, door_u=0.0):
    """A modelled, true-size timber-framed house (the pilot inn, T22).

    Built from boxes and quads in metres, in the footprint's own axes: u along
    grid x, v along grid y, z up. The two faces the camera sees are +v (the
    short one, with the door) and +u. Everything else is a constant below, so
    other sizes can reuse it.
    """
    # ---- dimensions (metres) ----
    STOREY = 2.6              # storey height
    PLINTH_H, PLINTH_OUT = 0.5, 0.08
    BEAM_W, BEAM_OUT = 0.18, 0.05         # timber frame: width, how far it stands proud
    JETTY = 0.4               # upper storeys overhang the two visible faces
    FLOOR_T = 0.15            # floor structure between the storeys
    DOOR_W, DOOR_H, DOOR_SILL, DOOR_RECESS = 1.0, 2.0, 0.2, 0.15
    STEP_H, STEP_OUT = 0.2, 0.55
    WIN_W, WIN_H, WIN_RECESS = 0.9, 1.2, 0.12
    SILL_G, SILL_U = 1.0, 0.6             # window sill above the floor, ground / upper (the 0.5 m eaves and the
                                          # camera hide the top of a window under them, so the upper ones sit lower)
    PITCH = math.radians(50)
    EAVE, ROOF_T = 0.5, 0.14
    CHIM_W, CHIM_D, CHIM_ABOVE = 0.7, 0.9, 1.0
    INSET = 0.25              # walls are built this far behind the face so that recesses show

    plaster = mat_image("plaster", "plaster")
    timber = mat_image("timber", "timber", rough=0.8)
    stone = mat_image("stone", "stone")
    roofm = mat_image("roof", "roof", rough=0.8)
    planks = mat_image("planks", "planks", rough=0.8)
    scale = {plaster.name: (4.2, 2.5), timber.name: (1.2, 1.2), stone.name: (1.5, 1.5),
             roofm.name: (2.1, 2.1), planks.name: (1.2, 1.2)}
    iron = mat_colour("iron", (0.1, 0.1, 0.1), 0.5, 0.8)
    glass = mat_colour("glass", (0.03, 0.04, 0.05), 0.15)
    shutter = mat_colour("shutter", (0.17, 0.21, 0.17), 0.8)
    board = mat_colour("signboard", (0.12, 0.09, 0.07), 0.8)

    w, d = x1 - x0 + 1, y1 - y0 + 1
    hw, hd = w * TILE_M * math.sqrt(2) / 2 - 0.05, d * TILE_M * math.sqrt(2) / 2 - 0.05
    M = TILE_M * math.sqrt(2)
    top = STOREY * storeys + FLOOR_T * (storeys - 1)
    J = JETTY

    def P(p):
        return g2w(p.x / M, p.y / M, p.z)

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

    def window(side, ac, n, sill):
        a0, a1, z0, z1 = ac - WIN_W / 2, ac + WIN_W / 2, sill, sill + WIN_H
        reveal(side, a0, a1, z0, z1, n, WIN_RECESS, plaster)
        fquad(side, a0, a1, z0, z1, n - WIN_RECESS + 0.02, glass)
        fbox(side, a0 - 0.07, a0, n - WIN_RECESS, n + 0.04, z0 - 0.07, z1 + 0.07, timber)
        fbox(side, a1, a1 + 0.07, n - WIN_RECESS, n + 0.04, z0 - 0.07, z1 + 0.07, timber)
        fbox(side, a0, a1, n - WIN_RECESS, n + 0.04, z1, z1 + 0.07, timber)
        fbox(side, a0 - 0.09, a1 + 0.09, n - WIN_RECESS, n + 0.09, z0 - 0.07, z0, timber)      # sill
        fbox(side, ac - 0.025, ac + 0.025, n - 0.1, n - 0.04, z0, z1, timber)                  # mullion
        fbox(side, a0, a1, n - 0.1, n - 0.04, z0 + 0.78, z0 + 0.83, timber)                   # transom
        for s0, s1 in ((a0 - 0.08 - 0.46, a0 - 0.08 - 0.01), (a1 + 0.08 + 0.01, a1 + 0.08 + 0.46)):
            fbox(side, s0, s1, n, n + 0.05, z0 - 0.05, z1 + 0.05, shutter)                      # open shutters

    def door(side, ac, n):
        a0, a1, z0, z1 = ac - DOOR_W / 2, ac + DOOR_W / 2, DOOR_SILL, DOOR_SILL + DOOR_H
        reveal(side, a0, a1, z0, z1, n, DOOR_RECESS, timber)
        fquad(side, a0, a1, z0, z1, n - DOOR_RECESS + 0.01, planks)
        for zz in (0.65, 1.15, 1.7):                                                            # iron straps
            fbox(side, a0, a1, n - DOOR_RECESS, n - DOOR_RECESS + 0.025, zz - 0.04, zz + 0.04, iron)
        fbox(side, a1 - 0.2, a1 - 0.15, n - DOOR_RECESS, n - DOOR_RECESS + 0.07, 1.0, 1.06, iron)  # handle
        fbox(side, a0 - 0.12, a0, n - DOOR_RECESS, n + BEAM_OUT, 0, z1 + 0.2, timber)
        fbox(side, a1, a1 + 0.12, n - DOOR_RECESS, n + BEAM_OUT, 0, z1 + 0.2, timber)
        fbox(side, a0 - 0.12, a1 + 0.12, n - DOOR_RECESS, n + BEAM_OUT, z1, z1 + 0.2, timber)  # lintel
        fbox(side, a0 - 0.25, a1 + 0.25, 0, STEP_OUT, 0, STEP_H, stone)                         # step

    def frame(side, A0, A1, z0, z1, n, nbays, win_bays, door_bay=None):
        """Posts, rails and braces on one storey of one face; windows in the bays listed."""
        edges = [A0 + (A1 - A0) * i / nbays for i in range(nbays + 1)]
        for i, e in enumerate(edges):
            half = BEAM_W / 2 * (1.25 if i in (0, nbays) else 1.0)
            lo, hi = (e, e + 2 * half) if i == 0 else (e - 2 * half, e) if i == nbays else (e - half, e + half)
            fbox(side, lo, hi, n, n + BEAM_OUT + (0.02 if i in (0, nbays) else 0), z0, z1, timber)
        for i in range(nbays):
            a0, a1 = edges[i], edges[i + 1]
            if i != door_bay:
                fbox(side, a0, a1, n, n + BEAM_OUT, z0, z0 + BEAM_W, timber)
            fbox(side, a0, a1, n, n + BEAM_OUT, z1 - BEAM_W, z1, timber)
            if i not in win_bays and i != door_bay:
                brace(side, a0 + BEAM_W / 2, z0 + BEAM_W, a1 - BEAM_W / 2, z1 - BEAM_W, n, i % 2 == 1)
        return edges

    # ---- ground plan ----
    u0, u1, v0, v1 = -hw, hw + (J if storeys > 1 else 0), -hd, hd + (J if storeys > 1 else 0)
    # volumes behind the faces
    for s in range(storeys):
        z0 = s * (STOREY + FLOOR_T)
        j = J if s > 0 else 0.0
        box(-hw, hw + j - INSET, -hd, hd + j - INSET, z0 if s == 0 else z0 - FLOOR_T, z0 + STOREY, plaster)
    # plinth, in two pieces round the door
    dx = door_u
    for s0, s1 in ((-hw - PLINTH_OUT, dx - 0.8), (dx + 0.8, hw + PLINTH_OUT)):
        fbox("y", s0, s1, -0.02, PLINTH_OUT, 0, PLINTH_H, stone)
    fbox("x", -hd - PLINTH_OUT, hd + PLINTH_OUT, -0.02, PLINTH_OUT, 0, PLINTH_H, stone)
    # ---- ground floor faces ----
    gz0, gz1 = 0.0, STOREY - FLOOR_T
    wy = [(dx - DOOR_W / 2, dx + DOOR_W / 2, DOOR_SILL, DOOR_SILL + DOOR_H)]
    # +v face: three bays (door in the middle one), one window on the right
    ey = [-hw + (2 * hw) * i / 3 for i in range(4)]
    wc = (ey[2] + ey[3]) / 2
    wy.append((wc - WIN_W / 2, wc + WIN_W / 2, SILL_G, SILL_G + WIN_H))
    wall_face("y", -hw, hw, gz0, gz1, 0.0, wy, plaster)
    frame("y", -hw, hw, PLINTH_H, gz1, 0.0, 3, {2}, door_bay=1)
    door("y", dx, 0.0)
    window("y", wc, 0.0, SILL_G)
    # +u face: four bays, windows in the first and third
    ex = [-hd + (2 * hd) * i / 4 for i in range(5)]
    wx = []
    for i in (0, 2):
        c = (ex[i] + ex[i + 1]) / 2
        wx.append((c - WIN_W / 2, c + WIN_W / 2, SILL_G, SILL_G + WIN_H))
    wall_face("x", -hd, hd, gz0, gz1, 0.0, wx, plaster)
    frame("x", -hd, hd, PLINTH_H, gz1, 0.0, 4, {0, 2})
    for i in (0, 2):
        window("x", (ex[i] + ex[i + 1]) / 2, 0.0, SILL_G)
    # ---- upper storeys, jettied on the two visible faces ----
    for s in range(1, storeys):
        z0 = s * (STOREY + FLOOR_T)
        z1 = z0 + STOREY - (FLOOR_T if s < storeys - 1 else 0)
        zf = z0 - FLOOR_T
        # floor structure: rim board and joist ends standing out beneath it
        box(-hw, hw + J, -hd, hd + J, zf, z0, timber)
        for a in np.arange(-hw + 0.3, hw + J, 0.55):
            fbox("y", a - 0.06, a + 0.06, 0.0, J + 0.07, zf - 0.13, z0, timber)
        for a in np.arange(-hd + 0.3, hd + J, 0.55):
            fbox("x", a - 0.06, a + 0.06, 0.0, J + 0.07, zf - 0.13, z0, timber)
        fbox("y", -hw, hw + J + 0.05, J - 0.12, J + 0.05, zf - 0.2, zf, timber)           # bearers under the rim
        fbox("x", -hd, hd + J + 0.05, J - 0.12, J + 0.05, zf - 0.2, zf, timber)
        # +v face: window above the right-hand window, three bays
        A0, A1 = -hw, hw + J
        ey = [A0 + (A1 - A0) * i / 3 for i in range(4)]
        c = (ey[1] + ey[2]) / 2
        wall_face("y", A0, A1, z0, z1, J, [(c - WIN_W / 2, c + WIN_W / 2, z0 + SILL_U, z0 + SILL_U + WIN_H)], plaster)
        frame("y", A0, A1, z0, z1, J, 3, {1})
        window("y", c, J, z0 + SILL_U)
        # +u face: four bays, windows over the ones below
        B0, B1 = -hd, hd + J
        ex = [B0 + (B1 - B0) * i / 4 for i in range(5)]
        wl = [((ex[i] + ex[i + 1]) / 2) for i in (0, 2)]
        wall_face("x", B0, B1, z0, z1, J, [(c - WIN_W / 2, c + WIN_W / 2, z0 + SILL_U, z0 + SILL_U + WIN_H) for c in wl], plaster)
        frame("x", B0, B1, z0, z1, J, 4, {0, 2})
        for c in wl:
            window("x", c, J, z0 + SILL_U)
    # hanging sign on an iron bracket by the door
    sa = dx + 1.0
    fbox("y", sa - 0.03, sa + 0.03, 0.0, 0.85, 2.3, 2.36, iron)
    fbox("y", sa - 0.02, sa + 0.02, 0.0, 0.1, 2.0, 2.36, iron)
    fbox("y", sa - 0.02, sa + 0.02, 0.8, 0.84, 2.0, 2.3, iron)
    fbox("y", sa - 0.03, sa + 0.03, 0.3, 0.8, 1.65, 2.1, board)
    fbox("y", sa - 0.035, sa + 0.035, 0.28, 0.82, 1.62, 1.66, iron)
    # ---- roof: ridge along v, gable on the short faces ----
    z_wall = top
    ru0, ru1 = -hw, hw + J
    um = (ru0 + ru1) / 2
    zr = z_wall + (ru1 - ru0) / 2 * math.tan(PITCH)
    ze = z_wall - EAVE * math.tan(PITCH)
    rv0, rv1 = -hd - EAVE, hd + J + EAVE
    for sgn, ue in ((-1, ru0 - EAVE), (1, ru1 + EAVE)):
        prof = [(ue, ze), (um, zr), (um, zr - ROOF_T / math.cos(PITCH)), (ue, ze - ROOF_T / math.cos(PITCH))]
        extrude([Vector((a, rv0, z)) for a, z in prof], Vector((0, rv1 - rv0, 0)), timber)
        nrm = Vector((sgn * math.sin(PITCH), 0, math.cos(PITCH))) * 0.012
        slope = math.hypot(abs(um - ue), zr - ze)
        pts = [Vector((ue, rv0, ze)), Vector((um, rv0, zr)), Vector((um, rv1, zr)), Vector((ue, rv1, ze))]
        poly([p + nrm for p in pts], roofm, [(0, 0), (0, slope / 2.1), ((rv1 - rv0) / 2.1, slope / 2.1), ((rv1 - rv0) / 2.1, 0)])
    box(um - 0.12, um + 0.12, rv0 - 0.1, rv1 + 0.1, zr - 0.04, zr + 0.14, timber)               # ridge board
    for vv, sgn in ((hd + J, 1), (-hd, -1)):                                                    # gable walls
        tri = [Vector((ru0, vv, z_wall - 0.05)), Vector((ru1, vv, z_wall - 0.05)), Vector((um, vv, zr - 0.3))]
        extrude(tri, Vector((0, -0.25 * sgn, 0)), plaster)
    # gable timbers on the visible end: king post, two struts, collar
    gh = zr - z_wall
    fbox("y", um - 0.09, um + 0.09, J, J + BEAM_OUT, z_wall, zr - 0.35, timber)
    for sgn in (-1, 1):
        a0, a1 = um + sgn * 1.9, um + sgn * 0.1
        brace("y", min(a0, a1), z_wall, max(a0, a1), z_wall + gh * 0.5, J, sgn > 0)
    fbox("y", um - 1.0, um + 1.0, J, J + BEAM_OUT, z_wall + gh * 0.62, z_wall + gh * 0.62 + 0.14, timber)
    # chimney: stone, rising above the ridge at the back
    cv = -hd + 1.3
    box(um - CHIM_W / 2, um + CHIM_W / 2, cv - CHIM_D / 2, cv + CHIM_D / 2, z_wall - 0.5, zr + CHIM_ABOVE, stone)
    box(um - CHIM_W / 2 - 0.07, um + CHIM_W / 2 + 0.07, cv - CHIM_D / 2 - 0.07, cv + CHIM_D / 2 + 0.07, zr + CHIM_ABOVE - 0.14, zr + CHIM_ABOVE, stone)
    return zr + CHIM_ABOVE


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
    pad = 64 if kind == "inn" else 0          # room for eaves and the jetty beyond the footprint
    tall = 11.0 if kind == "lighthouse" else 11.6 if kind == "inn" else WALL_H + 0.75 * min(w, d) * TILE_M * 1.414 + 1.0
    width = (w + d) * 48 + 48 + pad
    height = int((w + d) * 32 + tall * PX_PER_M * math.cos(ELEV) + BOTTOM + 30)
    anchor_y = height - BOTTOM - 16 * (w + d)
    # Rendered on a larger canvas with room for the shadow, which falls to the
    # right and away, as long as the building is tall, and for the soft
    # darkening round the foot of the walls.
    sx, sy = props3d.game_sun()
    tall_px = tall * PX_PER_M * math.cos(ELEV)
    ext_l, ext_dn = (260, 220) if kind == "inn" else (150, 110)       # the inn's wide halo needs more room
    ext_r, ext_up = int(sx * tall_px) + 80 + pad, int(-sy * tall_px) + 40 + pad
    sc = new_scene(width + ext_l + ext_r, height + ext_up + ext_dn, anchor_y + ext_up, width / 2 + ext_l)
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    if kind == "lighthouse":
        lighthouse(x0, y0, x1, y1, cx, cy)
    elif kind == "inn":
        timber_house(x0, y0, x1, y1, doors, cx, cy, door_u=(doors[0][0] - cx) * TILE_M * math.sqrt(2) if doors else 0.0)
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
    only = set(sys.argv[1:])               # e.g. "inn": render just that kind and touch nothing else
    if not only:
        for k in [k for k in anchors if k.startswith("saltmere/bldshadow_")]:
            del anchors[k]                  # buildings may have moved
        for f in os.listdir(OUT):
            if f.startswith("bldshadow_") and f.endswith(".png"):
                os.remove(os.path.join(OUT, f))
    with tempfile.TemporaryDirectory() as tmp:
        for comp in components(rows):
            if only and comp[0] not in only:
                continue
            render(*comp, tmp, anchors)
            props3d.save_data(anchors)
