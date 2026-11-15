#!/usr/bin/env python3
"""Pre-renders 3D characters into sprite strips, the way old isometric MMOs did.

Uses the CC0 Quaternius "Universal Animation Library" mannequin and animations
(downloaded from OpenGameArt into tools/.cache/), dresses it per character
(clothing materials, hair, helmet, hat, sword), and renders every animation in
8 directions with an orthographic camera at the game's isometric angle.

Needs Blender as a Python module:  pip install bpy

    python3 tools/render_chars.py                 # all characters
    python3 tools/render_chars.py sentry farmer   # just these
    python3 tools/render_chars.py --test          # calibration sheet only

Output: tools/.cache/chars_raw/<name>/<Anim>_Body_<dir>.png (then run
tools/pack_sprites.py to make the game's sheets), one row of square frames per
strip, dir in 000..315 (degrees clockwise from screen-up). The feet are always
at pixel (frame/2, feet) of each frame; main.gd's SETS entry uses that. People
use 128 px frames; monsters use 256 px so their death falls stay in frame.
"""
import math
import os
import sys
import tempfile
import urllib.request
import zipfile

import bpy
from mathutils import Vector
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(HERE, ".cache")
OUT = os.path.join(CACHE, "chars_raw")   # raw strips; tools/pack_sprites.py packs them into sprites/
UAL_URL = "https://opengameart.org/sites/default/files/universal_animation_librarystandard.zip"
UAL_GLB = os.path.join(CACHE, "ual", "Animation Library[Standard]", "Godot", "AnimationLibrary_Godot_Standard.glb")

FRAME = 128            # px per frame
FEET = 110             # px from the top of a frame to the feet
CHAR_PX = 88           # on-screen height of the 1.83 m mannequin (matches the hero sprite)
ELEV = math.asin(64 / 96)   # camera pitch that squashes the ground like our 96x64 tiles
DIRS = [0, 45, 90, 135, 180, 225, 270, 315]

# game animation name -> (UAL action, take every n-th frame)
ANIMS_ARMED = {"Idle": ("Idle_Loop", 4), "Run": ("Jog_Fwd_Loop", 1), "Attack": ("Sword_Attack", 2), "Death": ("Death01", 2)}
ANIMS_CIVIL = {"Idle": ("Idle_Loop", 4), "Run": ("Walk_Loop", 2), "Attack": ("Interact", 3), "Death": ("Death01", 2)}

# Clothing per body region (region -> (rgb, roughness, metallic)). Regions come
# from which bone moves each part of the mesh.
SKIN = ((0.62, 0.45, 0.35), 0.6, 0.0)
CHARS = {
    "sentry": {
        # sentries stand their post: no walking or dying needed
        "anims": {k: ANIMS_ARMED[k] for k in ("Idle", "Attack")},
        "regions": {"torso": ((0.10, 0.13, 0.22), 0.85, 0.0), "skirt": ((0.10, 0.13, 0.22), 0.85, 0.0),
                    "arms": ((0.36, 0.36, 0.37), 0.55, 0.55), "hands": ((0.16, 0.11, 0.08), 0.7, 0.0),
                    "legs": ((0.18, 0.14, 0.11), 0.8, 0.0), "feet": ((0.09, 0.07, 0.05), 0.6, 0.0),
                    "head": SKIN},
        "gear": ["helmet", "sword"],
    },
    "townsfolk": {
        # light, neutral clothes: the game tints each townsperson differently
        "anims": {k: ANIMS_CIVIL[k] for k in ("Idle", "Run")},
        "regions": {"torso": ((0.36, 0.28, 0.20), 0.9, 0.0), "skirt": ((0.36, 0.28, 0.20), 0.9, 0.0),
                    "arms": ((0.58, 0.54, 0.46), 0.9, 0.0), "hands": SKIN,
                    "legs": ((0.17, 0.15, 0.13), 0.85, 0.0), "feet": ((0.09, 0.07, 0.05), 0.7, 0.0),
                    "head": SKIN},
        "gear": ["hair"],
    },
    # ---- monsters (256 px frames, feet at 128,160)
    "skeleton": {
        "frame": 256, "feet": 160,
        "anims": {"Idle": ("Idle_Loop", 4), "Run": ("Walk_Loop", 1), "Attack": ("Sword_Attack", 2), "Death": ("Death01", 2)},
        "regions": {r: ((0.74, 0.70, 0.58), 0.85, 0.0) for r in ("torso", "arms", "hands", "legs", "feet", "head")}
        | {"skirt": ((0.22, 0.17, 0.12), 0.95, 0.0)},     # a rotten loincloth
        "gear": ["sockets", "rustsword"],
        "bony": True,
    },
    "drowned": {
        "frame": 256, "feet": 160,
        "anims": {"Idle": ("Idle_Loop", 4), "Run": ("Walk_Loop", 1), "Attack": ("Punch_Cross", 1), "Death": ("Death01", 2)},
        "regions": {"torso": ((0.20, 0.23, 0.24), 0.95, 0.0), "skirt": ((0.20, 0.23, 0.24), 0.95, 0.0),
                    "arms": ((0.44, 0.50, 0.42), 0.6, 0.0), "hands": ((0.44, 0.50, 0.42), 0.6, 0.0),
                    "legs": ((0.16, 0.19, 0.15), 0.95, 0.0), "feet": ((0.40, 0.46, 0.38), 0.6, 0.0),
                    "head": ((0.46, 0.52, 0.44), 0.55, 0.0)},
        "gear": ["sockets", "weedhair"],
    },
    "farmer": {
        "anims": {k: ANIMS_CIVIL[k] for k in ("Idle", "Run")},
        "regions": {"torso": ((0.30, 0.32, 0.20), 0.9, 0.0), "skirt": ((0.30, 0.32, 0.20), 0.9, 0.0),
                    "arms": ((0.52, 0.46, 0.36), 0.9, 0.0), "hands": SKIN,
                    "legs": ((0.40, 0.33, 0.22), 0.9, 0.0), "feet": ((0.14, 0.10, 0.07), 0.7, 0.0),
                    "head": SKIN},
        "gear": ["hair", "strawhat"],
    },
    "merchant": {
        # a hooded pedlar in a long oxblood coat with a heavy pack; stands at his stall
        # and gestures (Interact, played as "Attack") when the hero comes to trade
        "anims": {"Idle": ANIMS_CIVIL["Idle"], "Attack": ANIMS_CIVIL["Attack"]},
        "regions": {"torso": ((0.30, 0.12, 0.10), 0.9, 0.0), "skirt": ((0.30, 0.12, 0.10), 0.9, 0.0),
                    "arms": ((0.26, 0.11, 0.09), 0.9, 0.0), "hands": ((0.16, 0.11, 0.08), 0.7, 0.0),
                    "legs": ((0.22, 0.10, 0.08), 0.9, 0.0), "feet": ((0.09, 0.07, 0.05), 0.7, 0.0),
                    "head": SKIN},
        "gear": ["hood", "coat", "pack", "purse"],
    },
}


def fetch_ual():
    if os.path.exists(UAL_GLB):
        return
    os.makedirs(CACHE, exist_ok=True)
    z = os.path.join(CACHE, "ual.zip")
    req = urllib.request.Request(UAL_URL, headers={"User-Agent": "game-asset-fetch/1.0"})
    with urllib.request.urlopen(req, timeout=300) as r, open(z, "wb") as f:
        f.write(r.read())
    with zipfile.ZipFile(z) as zf:
        zf.extractall(os.path.join(CACHE, "ual"))


# ------------------------------------------------------------------ scene

def material(name, rgb, rough, metal, noise=0.0):
    # Colours in this file are written as on-screen (sRGB) values; Blender wants linear.
    rgb = tuple(c ** 2.2 for c in rgb)
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (*rgb, 1)
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    if noise > 0:
        # subtle cloth/metal variation so surfaces aren't flat
        tex = nt.nodes.new("ShaderNodeTexNoise")
        tex.inputs["Scale"].default_value = 60.0
        mix = nt.nodes.new("ShaderNodeMix")
        mix.data_type = "RGBA"
        mix.inputs["Factor"].default_value = noise
        mix.inputs["A"].default_value = (*rgb, 1)
        mix.inputs["B"].default_value = (rgb[0] * 0.6, rgb[1] * 0.6, rgb[2] * 0.6, 1)
        nt.links.new(tex.outputs["Fac"], mix.inputs["Factor"])
        nt.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])
    return m


def region_of(bone, z):
    if "head" in bone or "neck" in bone:
        return "head"
    if "hand" in bone or "f_" in bone or "thumb" in bone:
        return "hands"
    if "arm" in bone or "shoulder" in bone:
        return "arms"
    if "foot" in bone or "toe" in bone:
        return "feet"
    if "thigh" in bone:
        return "skirt" if z > 0.72 else "legs"
    if "shin" in bone:
        return "legs"
    return "torso"


def setup_scene(frame=FRAME, feet=FEET):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=UAL_GLB)
    for o in list(bpy.data.objects):
        if o.name.startswith("Icosphere"):
            bpy.data.objects.remove(o)
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = 16
    sc.cycles.use_denoising = True
    sc.render.film_transparent = True
    sc.render.resolution_x = sc.render.resolution_y = frame
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGBA"
    sc.view_settings.view_transform = "Standard"
    world = bpy.data.worlds.new("w")
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.32, 0.32, 0.34, 1)
    world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.6
    sc.world = world
    # camera: orthographic, looking north (+Y) and down at the isometric pitch
    cam = bpy.data.cameras.new("cam")
    cam.type = "ORTHO"
    px_per_m = CHAR_PX / (1.83 * math.cos(ELEV))
    cam.ortho_scale = frame / px_per_m
    cam.shift_y = (feet - frame / 2) / frame
    co = bpy.data.objects.new("cam", cam)
    co.location = Vector((0, -math.cos(ELEV), math.sin(ELEV))) * 20
    co.rotation_euler = (math.pi / 2 - ELEV, 0, 0)
    sc.collection.objects.link(co)
    sc.camera = co
    # key light from the screen's upper left, like the props and textures
    sun = bpy.data.lights.new("sun", "SUN")
    sun.energy = 3.0
    so = bpy.data.objects.new("sun", sun)
    so.rotation_euler = (math.radians(50), math.radians(-35), math.radians(-30))
    sc.collection.objects.link(so)
    rig = bpy.data.objects["Rig"]
    rig.rotation_mode = "XYZ"   # glTF imports use quaternions; we turn the rig with Euler Z
    return rig, bpy.data.objects["Mannequin"]


def dress(rig, man, spec):
    man.data.materials.clear()
    names = ["torso", "skirt", "arms", "hands", "legs", "feet", "head"]
    for n in names:
        rgb, rough, metal = spec["regions"][n]
        man.data.materials.append(material("m_" + n, rgb, rough, metal, noise=0.25 if n != "head" else 0.0))
    groups = {g.index: g.name for g in man.vertex_groups}
    vreg = []
    for v in man.data.vertices:
        best = max(v.groups, key=lambda g: g.weight, default=None)
        bone = groups.get(best.group, "") if best else ""
        vreg.append(region_of(bone, v.co.z if abs(man.matrix_world.to_euler().x) < 0.1 else (man.matrix_world @ v.co).z))
    for p in man.data.polygons:
        counts = {}
        for vi in p.vertices:
            counts[vreg[vi]] = counts.get(vreg[vi], 0) + 1
        p.material_index = names.index(max(counts, key=counts.get))
    if spec.get("bony"):
        # pull every vertex part-way towards its main bone: gaunt, bony limbs
        for v in man.data.vertices:
            best = max(v.groups, key=lambda g: g.weight, default=None)
            if best is None:
                continue
            b = rig.data.bones.get(groups.get(best.group, ""))
            if b is None:
                continue
            a, c = b.head_local, b.tail_local
            ab = c - a
            t = max(0.0, min(1.0, (v.co - a).dot(ab) / max(ab.length_squared, 1e-6)))
            closest = a + ab * t
            k = 0.45 if "head" not in b.name else 0.15
            v.co = v.co + (closest - v.co) * k
    for g in spec["gear"]:
        GEAR[g](rig)


def attach(obj, rig, bone):
    """Parents obj to a bone, keeping its current world placement."""
    mw = obj.matrix_world.copy()
    obj.parent = rig
    obj.parent_type = "BONE"
    obj.parent_bone = bone
    bpy.context.view_layer.update()
    obj.matrix_world = mw


def head_centre(rig):
    b = rig.data.bones["DEF-head"]
    h = rig.matrix_world @ b.head_local
    t = rig.matrix_world @ b.tail_local
    return h + (t - h) * 0.45


def add_mesh(name, verts_fn, mat):
    verts_fn()
    o = bpy.context.active_object
    o.name = name
    o.data.materials.append(mat)
    bpy.ops.object.shade_smooth()
    return o


def gear_helmet(rig):
    c = head_centre(rig)
    steel = material("steel", (0.38, 0.38, 0.39), 0.5, 0.6, noise=0.35)
    o = add_mesh("helmet", lambda: bpy.ops.mesh.primitive_uv_sphere_add(radius=0.135, location=c + Vector((0, 0.01, 0.03))), steel)
    o.scale = (1.0, 1.08, 0.95)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="DESELECT")
    bpy.ops.object.mode_set(mode="OBJECT")
    for v in o.data.vertices:
        v.select = v.co.z < -0.02
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.delete(type="VERT")
    bpy.ops.object.mode_set(mode="OBJECT")
    rim = add_mesh("rim", lambda: bpy.ops.mesh.primitive_torus_add(major_radius=0.14, minor_radius=0.012, location=c + Vector((0, 0.01, 0.01))), steel)
    attach(o, rig, "DEF-head")
    attach(rim, rig, "DEF-head")


def gear_hair(rig):
    c = head_centre(rig)
    hair = material("hair", (0.12, 0.08, 0.05), 0.7, 0.0, noise=0.4)
    o = add_mesh("hair", lambda: bpy.ops.mesh.primitive_uv_sphere_add(radius=0.128, location=c + Vector((0, 0.03, 0.035))), hair)
    o.scale = (1.0, 1.05, 1.0)
    attach(o, rig, "DEF-head")


def gear_strawhat(rig):
    c = head_centre(rig)
    straw = material("straw", (0.55, 0.45, 0.25), 0.9, 0.0, noise=0.5)
    brim = add_mesh("brim", lambda: bpy.ops.mesh.primitive_cylinder_add(radius=0.26, depth=0.012, location=c + Vector((0, 0.01, 0.07))), straw)
    crown = add_mesh("crown", lambda: bpy.ops.mesh.primitive_cone_add(radius1=0.12, radius2=0.07, depth=0.11, location=c + Vector((0, 0.01, 0.12))), straw)
    attach(brim, rig, "DEF-head")
    attach(crown, rig, "DEF-head")


def gear_sword(rig):
    b = rig.data.bones["DEF-hand.R"]
    hand = rig.matrix_world @ b.head_local
    tip = rig.matrix_world @ b.tail_local
    along = (tip - hand).normalized()
    grip = hand + along * 0.08
    steel = material("blade", (0.55, 0.56, 0.58), 0.35, 0.8, noise=0.2)
    leather = material("grip", (0.12, 0.08, 0.05), 0.7, 0.0)
    # The blade points out of the fist, perpendicular to the fingers (bone Z).
    z = (rig.matrix_world.to_3x3() @ b.matrix_local.to_3x3() @ Vector((0, 0, 1))).normalized()
    blade = add_mesh("blade", lambda: bpy.ops.mesh.primitive_cube_add(size=1, location=grip + z * 0.45), steel)
    blade.scale = (0.012, 0.035, 0.8)
    blade.rotation_mode = "QUATERNION"
    blade.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(z)
    guard = add_mesh("guard", lambda: bpy.ops.mesh.primitive_cube_add(size=1, location=grip + z * 0.04), steel)
    guard.scale = (0.03, 0.17, 0.02)
    guard.rotation_mode = "QUATERNION"
    guard.rotation_quaternion = blade.rotation_quaternion
    hilt = add_mesh("hilt", lambda: bpy.ops.mesh.primitive_cylinder_add(radius=0.016, depth=0.14, location=grip - z * 0.03), leather)
    hilt.rotation_mode = "QUATERNION"
    hilt.rotation_quaternion = blade.rotation_quaternion
    for o in (blade, guard, hilt):
        attach(o, rig, "DEF-hand.R")


def gear_sockets(rig):
    """Dark hollow eyes, for the undead."""
    c = head_centre(rig)
    dark = material("socket", (0.03, 0.02, 0.02), 1.0, 0.0)
    for side in (-1, 1):
        o = add_mesh("eye", lambda: bpy.ops.mesh.primitive_uv_sphere_add(radius=0.026, location=c + Vector((side * 0.038, -0.088, 0.015))), dark)
        attach(o, rig, "DEF-head")


def gear_weedhair(rig):
    c = head_centre(rig)
    weed = material("weed", (0.14, 0.18, 0.10), 0.6, 0.0, noise=0.6)
    o = add_mesh("hair", lambda: bpy.ops.mesh.primitive_uv_sphere_add(radius=0.125, location=c + Vector((0, 0.04, 0.0))), weed)
    o.scale = (1.0, 1.05, 1.35)   # long, lank, hanging down the back
    attach(o, rig, "DEF-head")


def gear_rustsword(rig):
    gear_sword(rig)
    rust = material("rust", (0.36, 0.22, 0.14), 0.9, 0.3, noise=0.6)
    for o in bpy.data.objects:
        if o.name.startswith(("blade", "guard")):
            o.data.materials.clear()
            o.data.materials.append(rust)


def gear_hood(rig):
    """Deep cloth hood: a shell round the head, open at the face, draping down the back."""
    c = head_centre(rig)
    cloth = material("hood", (0.22, 0.10, 0.08), 0.95, 0.0, noise=0.45)
    o = add_mesh("hood", lambda: bpy.ops.mesh.primitive_uv_sphere_add(radius=0.172, location=c + Vector((0, 0.025, 0.05))), cloth)
    o.scale = (1.0, 1.1, 1.12)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="DESELECT")
    bpy.ops.object.mode_set(mode="OBJECT")
    for v in o.data.vertices:          # cut the face opening (front is -Y)
        v.select = v.co.y < -0.1 and -0.14 < v.co.z < 0.02
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.delete(type="VERT")
    bpy.ops.object.mode_set(mode="OBJECT")
    drape = add_mesh("drape", lambda: bpy.ops.mesh.primitive_cone_add(radius1=0.2, radius2=0.1, depth=0.3, location=c + Vector((0, 0.07, -0.2))), cloth)
    drape.scale = (1.0, 0.55, 1.0)
    attach(o, rig, "DEF-head")
    attach(drape, rig, "DEF-spine.003")


def gear_pack(rig):
    """Trader's pack on the back: a laden box with a rolled blanket on top."""
    b = rig.data.bones["DEF-spine.003"]
    top = rig.matrix_world @ b.head_local
    wood = material("pack", (0.28, 0.20, 0.13), 0.85, 0.0, noise=0.5)
    roll = material("roll", (0.30, 0.27, 0.20), 0.95, 0.0, noise=0.5)
    box = add_mesh("pack", lambda: bpy.ops.mesh.primitive_cube_add(size=1, location=top + Vector((0, 0.2, -0.08))), wood)
    box.scale = (0.34, 0.2, 0.42)
    bed = add_mesh("roll", lambda: bpy.ops.mesh.primitive_cylinder_add(radius=0.07, depth=0.4, location=top + Vector((0, 0.2, 0.2)), rotation=(0, math.pi / 2, 0)), roll)
    for o in (box, bed):
        attach(o, rig, "DEF-spine.003")


def gear_coat(rig):
    """Long coat skirt from the waist to the shins."""
    b = rig.data.bones["DEF-spine.001"]
    hip = rig.matrix_world @ b.head_local
    cloth = material("coat", (0.27, 0.11, 0.09), 0.95, 0.0, noise=0.45)
    o = add_mesh("coat", lambda: bpy.ops.mesh.primitive_cone_add(radius1=0.27, radius2=0.17, depth=0.62, location=hip + Vector((0, 0.01, -0.3))), cloth)
    o.scale = (1.0, 0.8, 1.0)
    attach(o, rig, "DEF-spine.001")


def gear_purse(rig):
    """Coin purse hanging at the hip."""
    b = rig.data.bones["DEF-spine.001"]
    hip = rig.matrix_world @ b.head_local
    leather = material("purse", (0.35, 0.24, 0.12), 0.7, 0.0, noise=0.4)
    o = add_mesh("purse", lambda: bpy.ops.mesh.primitive_uv_sphere_add(radius=0.06, location=hip + Vector((0.25, -0.06, -0.08))), leather)
    o.scale = (0.8, 0.6, 1.1)
    attach(o, rig, "DEF-spine.001")


GEAR = {"hood": gear_hood, "coat": gear_coat, "pack": gear_pack, "purse": gear_purse, "helmet": gear_helmet, "hair": gear_hair, "strawhat": gear_strawhat, "sword": gear_sword,
        "sockets": gear_sockets, "weedhair": gear_weedhair, "rustsword": gear_rustsword}


# ------------------------------------------------------------------ rendering

def facing_offset(rig):
    """Angle that turns the rig's own forward to face +Y (screen up)."""
    toe = rig.data.bones["DEF-toe.L"]
    fwd = (rig.matrix_world.to_3x3() @ (toe.tail_local - toe.head_local))
    fwd.z = 0
    return math.atan2(fwd.x, fwd.y)


def set_action(rig, name):
    act = bpy.data.actions[name]
    if rig.animation_data is None:
        rig.animation_data_create()
    rig.animation_data.action = act
    if hasattr(rig.animation_data, "action_slot") and len(getattr(act, "slots", [])) > 0:
        rig.animation_data.action_slot = act.slots[0]
    return act


def pin_root(rig):
    """Keep the character on the spot (strip forward root motion)."""
    pb = rig.pose.bones.get("root")
    if pb:
        pb.location = (0, 0, 0)


def render_frame(rig, path):
    bpy.context.scene.render.filepath = path
    bpy.ops.render.render(write_still=True)


def render_char(name, spec, tmp):
    frame = spec.get("frame", FRAME)
    rig, man = setup_scene(frame, spec.get("feet", FEET))
    dress(rig, man, spec)
    off = facing_offset(rig)
    out_dir = os.path.join(OUT, name)
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "meta.json"), "w") as f:
        f.write('{"frame": %d, "feet": %d}' % (frame, spec.get("feet", FEET)))
    sc = bpy.context.scene
    for anim, (action, step) in spec["anims"].items():
        act = set_action(rig, action)
        f0, f1 = int(act.frame_range[0]), int(act.frame_range[1])
        frames = list(range(f0, f1 + (0 if anim in ("Idle", "Run") else 1), step))  # loops skip the repeat frame
        for d in DIRS:
            rig.rotation_euler = (0, 0, off - math.radians(d))
            strip = Image.new("RGBA", (frame * len(frames), frame))
            for i, f in enumerate(frames):
                sc.frame_set(f)
                pin_root(rig)
                p = os.path.join(tmp, "f.png")
                render_frame(rig, p)
                strip.paste(Image.open(p), (i * frame, 0))
            # 256-colour PNG: ~5x smaller, visually the same at sprite size
            strip = strip.quantize(256, method=Image.Quantize.FASTOCTREE)
            strip.save(os.path.join(out_dir, "%s_Body_%03d.png" % (anim, d)), optimize=True)
        print(name, anim, "%d frames x %d dirs" % (len(frames), len(DIRS)), flush=True)


def test_sheet(tmp):
    """Idle in all 8 directions plus attack/run poses, for checking angle, scale and gear."""
    sheet = Image.new("RGBA", (FRAME * 8, FRAME * 3), (60, 60, 60, 255))
    for row, (name, anim, frac) in enumerate([("sentry", "Idle", 0.0), ("sentry", "Attack", 0.45), ("farmer", "Run", 0.3)]):
        spec = CHARS[name]
        rig, man = setup_scene()
        dress(rig, man, spec)
        off = facing_offset(rig)
        act = set_action(rig, spec["anims"][anim][0])
        f0, f1 = act.frame_range
        bpy.context.scene.frame_set(int(f0 + (f1 - f0) * frac))
        pin_root(rig)
        for i, d in enumerate(DIRS):
            rig.rotation_euler = (0, 0, off - math.radians(d))
            p = os.path.join(tmp, "t.png")
            render_frame(rig, p)
            im = Image.open(p)
            sheet.alpha_composite(im, (i * FRAME, row * FRAME))
    for i in range(8):        # feet marker
        for x in range(i * FRAME + FRAME // 2 - 3, i * FRAME + FRAME // 2 + 4):
            sheet.putpixel((x, FEET), (255, 0, 0, 255))
    out = os.path.join(tmp, "..", "char_test.png")
    sheet.save(out)
    print("test sheet:", os.path.abspath(out))


if __name__ == "__main__":
    fetch_ual()
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    with tempfile.TemporaryDirectory() as tmp:
        if "--test" in sys.argv:
            test_sheet(os.environ.get("CHAR_TEST_DIR", tmp))
        else:
            for name in args or list(CHARS):
                render_char(name, CHARS[name], tmp)
