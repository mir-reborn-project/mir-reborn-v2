#!/usr/bin/env python3
"""Renders the item icons (items/<id>.png, 64x64) from small 3D models in Blender.

Rings, the bottles and the coins are built from primitives; the weapons are the
ones he carries (render_chars.WEAPONS, T198); armour is cut from the CC0
Quaternius mannequin's torso (tools/render_chars.py downloads it) so garments
have a real shape. Item ids must match data/items.gd.

    pip install bpy
    python3 tools/render_items.py            (every icon)
    python3 tools/render_items.py --stones   (T124: only the 18 stones, ~1 min)
    python3 tools/render_items.py --weapons  (T198: only the 13 weapons, ~1 min)
    python3 tools/render_items.py --helmets  (T219: only the helmets)
    python3 tools/render_items.py --bottles  (only the potion, the tonic, the salts and the packs of six; 96x96; or those named after it)
    python3 tools/render_items.py --lights   (T212: only what he sees by: a candle, a small crystal, a great one)
"""
import math
import os
import sys
import tempfile
from types import SimpleNamespace

import bpy
import bmesh
from mathutils import Matrix, Vector
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import render_chars as R  # noqa: E402
from render_chars import fetch_ual, UAL_GLB, region_of  # noqa: E402

OUT = os.path.join(HERE, "..", "items")
SIZE = 64
SUPER = 3


def lin(rgb):
    return tuple(c ** 2.2 for c in rgb)


def mat(name, rgb, rough=0.5, metal=0.0, emit=0.0, emit_rgb=None, noise=0.0, transmission=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*lin(rgb), 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if transmission:
        b.inputs["Transmission Weight"].default_value = transmission
        b.inputs["IOR"].default_value = 1.45
    if emit:
        b.inputs["Emission Color"].default_value = (*lin(emit_rgb or rgb), 1)
        b.inputs["Emission Strength"].default_value = emit
    if noise:
        tex = nt.nodes.new("ShaderNodeTexNoise")
        tex.inputs["Scale"].default_value = 30.0
        tex.inputs["Detail"].default_value = 8.0
        mix = nt.nodes.new("ShaderNodeMix")
        mix.data_type = "RGBA"
        mix.inputs["A"].default_value = (*lin(rgb), 1)
        mix.inputs["B"].default_value = (*lin(tuple(c * 0.55 for c in rgb)), 1)
        nt.links.new(tex.outputs["Fac"], mix.inputs["Factor"])
        nt.links.new(mix.outputs["Result"], b.inputs["Base Color"])
    return m


_fresh = [True]


def scene():
    # Reset Blender once; after that just clear objects, so materials made for
    # the next icon (before this call) survive.
    if _fresh[0]:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        _fresh[0] = False
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = 48
    sc.cycles.use_denoising = True
    sc.render.film_transparent = True
    sc.render.resolution_x = sc.render.resolution_y = SIZE * SUPER
    sc.view_settings.view_transform = "Standard"
    w = bpy.data.worlds.new("w")
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs["Color"].default_value = (0.35, 0.35, 0.38, 1)
    w.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.7
    sc.world = w
    cam = bpy.data.cameras.new("cam")
    cam.type = "ORTHO"
    co = bpy.data.objects.new("cam", cam)
    tilt = math.radians(28)               # look down a little, so flat things read
    co.location = (0, -5 * math.cos(tilt), 5 * math.sin(tilt))
    co.rotation_euler = (math.radians(90) - tilt, 0, 0)
    sc.collection.objects.link(co)
    sc.camera = co
    for rot, e in [((math.radians(40), math.radians(-30), math.radians(-35)), 3.5), ((math.radians(120), 0, math.radians(150)), 1.2)]:
        L = bpy.data.lights.new("l", "SUN")
        L.energy = e
        lo = bpy.data.objects.new("l", L)
        lo.rotation_euler = rot
        sc.collection.objects.link(lo)
    return sc


def frame_all(sc, pad=1.12):
    """Fit the ortho camera to everything in view (measured in the camera's own frame)."""
    bpy.context.view_layer.update()
    inv = sc.camera.matrix_world.inverted()
    xs, ys = [], []
    for o in sc.objects:
        if o.type != "MESH" or o.get("unframed"):
            continue
        for v in o.data.vertices:
            c = inv @ (o.matrix_world @ v.co)
            xs.append(c.x)
            ys.append(c.y)
    span = max(max(xs) - min(xs), max(ys) - min(ys)) * pad
    cam = sc.camera.data
    cam.ortho_scale = span
    cam.shift_x = (min(xs) + max(xs)) / 2 / span
    cam.shift_y = (min(ys) + max(ys)) / 2 / span


def save(sc, item, tmp, fit=True, pad=1.12, size=SIZE):
    sc.render.resolution_x = sc.render.resolution_y = size * SUPER
    if fit:
        frame_all(sc, pad)
    else:   # T124's stones: one fixed frame, so a grade's size shows
        sc.camera.data.ortho_scale = STONE_FRAME
        sc.camera.data.shift_x = sc.camera.data.shift_y = 0.0
    p = os.path.join(tmp, "i.png")
    sc.render.filepath = p
    bpy.ops.render.render(write_still=True)
    os.makedirs(OUT, exist_ok=True)
    Image.open(p).resize((size, size), Image.LANCZOS).save(os.path.join(OUT, item + ".png"), optimize=True)
    print("icon", item, flush=True)


def link(me, name, m):
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    me.materials.append(m)
    return o


# ------------------------------------------------------------------ the weapons he carries (T198)

WEAPON_LOOKS = {"rusty_sword": "rusty", "bronze_blade": "bronze", "wreckers_hatchet": "hatchet", "ashwood_sabre": "sabre", "dens_fang": "fang",
                "charred_rod": "charred_rod", "marsh_hook": "marsh_hook", "tidewardens_cutlass": "cutlass", "barrow_blade": "barrow",
                "crypt_candle": "candle", "tidebone_sceptre": "tidebone", "hollow_bell": "bell", "keepers_light": "keeper"}      # item: its look in data/items.gd


def weapon(kind):
    """The one in his fist, lying across the picture: its butt bottom left, its edge to the lower right."""
    sc = scene()
    sc.cycles.samples = 96
    z, y = Vector((1, 0, 1)).normalized(), Vector((1, 0, -1)).normalized()
    m = Matrix((y.cross(z), y, z)).transposed()
    hand = SimpleNamespace(head_local=-y * 0.08, tail_local=y * 0.02, matrix_local=m.to_4x4())       # gear_weapon's fist, with no arm (weapon_panel.side)
    rig = SimpleNamespace(data=SimpleNamespace(bones={"DEF-hand.R": hand}), matrix_world=Matrix.Identity(4))
    keep, R.attach = R.attach, lambda *a: None
    try:
        R.gear_weapon(rig, kind)
    finally:
        R.attach = keep
    return sc


HELM_LOOKS = {"leather_cap": "cap", "watchmans_helm": "watch", "emberbrush_helm": "brush", "tidewardens_helm": "shell"}


def helm(kind):
    """The helmet he wears (tools/helmets.py) with nobody in it, half turned."""
    import helmets
    helmets.FINE = True
    sc = scene()
    sc.cycles.samples = 96
    turn = Matrix.Rotation(math.radians(-36), 4, "Z")
    for o in helmets.HELMS[kind](R, Vector((0, 0, 0)), "m"):
        o.matrix_world = turn @ o.matrix_world
    return sc


def build_helmets(tmp):
    for item, kind in HELM_LOOKS.items():
        save(helm(kind), item, tmp, pad=1.02)
        p = os.path.join(OUT, item + ".png")        # dark iron in a dark slot: as the field's, its darks are raised
        R.lifted(Image.open(p).convert("RGBA"), 1.75, 1.0).save(p, optimize=True)


def build_weapons(tmp):
    for item, kind in WEAPON_LOOKS.items():
        save(weapon(kind), item, tmp)


# ------------------------------------------------------------------ armour from the mannequin torso

def garment(item, regions, cloth, extra=None):
    sc = scene()
    bpy.ops.import_scene.gltf(filepath=UAL_GLB)
    for o in list(sc.objects):
        if o.type == "MESH" and o.name.startswith("Icosphere"):
            bpy.data.objects.remove(o)
    man = bpy.data.objects["Mannequin"]
    rig = bpy.data.objects["Rig"]
    # strip the armature so we work with the rest pose mesh directly
    man.modifiers.clear()
    groups = {g.index: g.name for g in man.vertex_groups}
    keep = set()
    for v in man.data.vertices:
        best = max(v.groups, key=lambda g: g.weight, default=None)
        bone = groups.get(best.group, "") if best else ""
        z = (man.matrix_world @ v.co).z
        r = region_of(bone, z)
        if r in regions and not (r == "arms" and "forearm" in bone and "forearm" not in regions):
            keep.add(v.index)
    bm = bmesh.new()
    bm.from_mesh(man.data)
    bm.verts.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.index not in keep], context="VERTS")
    bm.to_mesh(man.data)
    man.data.materials.clear()
    man.data.materials.append(cloth)
    bpy.data.objects.remove(rig)
    man.parent = None
    man.rotation_euler = (0, 0, math.radians(20))
    bpy.ops.object.select_all(action="DESELECT")
    man.select_set(True)
    bpy.context.view_layer.objects.active = man
    bpy.ops.object.shade_smooth()
    if extra:
        extra(man)
    return sc


def studs(man):
    steel = mat("stud", (0.6, 0.6, 0.62), 0.3, 1.0)
    vs = [man.matrix_world @ v.co for v in man.data.vertices]
    front = [v for v in vs if v.y < -0.05]
    front.sort(key=lambda v: (round(v.z, 1), v.x))
    for v in front[::max(1, len(front) // 40)]:
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.018, location=v + Vector((0, -0.01, 0)))
        bpy.context.active_object.data.materials.append(steel)


# ------------------------------------------------------------------ rings, potion, gold

def ring(item, band_m, gem_m=None):
    sc = scene()
    bpy.ops.mesh.primitive_torus_add(major_radius=0.5, minor_radius=0.11, major_segments=48, minor_segments=16)
    t = bpy.context.active_object
    t.rotation_euler = (math.radians(70), 0, math.radians(20))
    t.data.materials.append(band_m)
    bpy.ops.object.shade_smooth()
    if gem_m:
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=0.2, location=(0, -0.12, 0.6))
        g = bpy.context.active_object
        g.scale = (1, 0.8, 1.1)
        g.data.materials.append(gem_m)
        bpy.ops.mesh.primitive_cylinder_add(radius=0.16, depth=0.12, location=(0, -0.05, 0.5))
        bpy.context.active_object.data.materials.append(band_m)
    return sc


# The bottle (owner, 2027-01-02: "a shiny glass bottle, a brown cap for a lid and no neck on the bottle", then "Rounder", then "some brown string around the
# base of the lid. Where it is tied a little hangs down"): a ball of thick glass with a flat foot, a turned wooden cap set straight on
# it, twine wound three times round the cap's foot and knotted in front. What shines on it is two windows of light that only the glass
# sees. One bottle for all: what is in it is its colour, and small, medium and large are one picture the game draws at three sizes.
BOTTLE = 96       # over the other icons' 64: what a ring shows of it on a 1080p phone. No more: the browser build is at its limit of pictures
FILLS = {         # base colour, its own glow, how far up it stands
    "potion": ((0.36, 0.03, 0.03), (0.72, 0.07, 0.04), 0.85, 0.24),
    "tonic": ((0.05, 0.12, 0.33), (0.10, 0.26, 0.62), 0.85, 0.24),
    "salt": ((0.80, 0.77, 0.68), (0.9, 0.84, 0.72), 0.06, 0.14),
    # the three he reads (owner, 2027-01-02: "Make pictures for the three salts too"): smoked over a hearth, the day shut in a jar, and
    # what the wind laid down in bands
    "salt_home": ((0.90, 0.58, 0.30), (0.90, 0.48, 0.18), 0.05, 0.14),
    "salt_day": ((0.96, 0.90, 0.66), (1.0, 0.90, 0.55), 0.55, 0.14),
    "salt_drift": ((0.50, 0.66, 0.56), (0.45, 0.70, 0.60), 0.08, 0.14),
}
BANDS = {"salt_drift": (0.27, 0.43, 0.38)}      # a second colour it lies in, by height
BALL, FOOT, MOUTH = 0.60, -0.56, 0.31      # the ball's radius, where its foot is cut flat, how wide it opens under the cap


def ball(r, foot, top):
    """The profile of a ball of radius r from its flat foot up to where it is `top` high, the foot's edge rounded."""
    a0, a1 = math.asin(foot / r), math.asin(top / r)
    low = r * math.cos(a0)
    return [(0.01, foot), (low * 0.7, foot), (low * 0.93, foot + 0.006)] + [(r * math.cos(a), r * math.sin(a)) for a in (a0 + (a1 - a0) * (0.05 + 0.95 * k / 30) for k in range(31))]


RIM = math.sqrt(BALL ** 2 - MOUTH ** 2)
CAP = [(0.001, RIM - 0.03), (0.335, RIM - 0.03), (0.365, RIM), (0.365, RIM + 0.17), (0.345, RIM + 0.215), (0.29, RIM + 0.235), (0.001, RIM + 0.24)]


def smooth_profile(prof, steps=5):
    """The profile's corners rounded (Catmull-Rom), its ends kept."""
    out = []
    for i in range(len(prof) - 1):
        p = [prof[max(0, min(len(prof) - 1, i + k))] for k in (-1, 0, 1, 2)]
        for j in range(steps):
            t = j / steps
            out.append(tuple(0.5 * (2 * p[1][a] + (p[2][a] - p[0][a]) * t + (2 * p[0][a] - 5 * p[1][a] + 4 * p[2][a] - p[3][a]) * t * t
                                    + (3 * p[1][a] - p[0][a] - 3 * p[2][a] + p[3][a]) * t ** 3) for a in (0, 1)))
    return out + [prof[-1]]


def grain(m, scale=0.55):
    """The photo laid from three sides by the place in the world: wound round a turned cap it drew a spiral."""
    nt = m.node_tree
    tex = [n for n in nt.nodes if n.type == "TEX_IMAGE"][0]
    tex.projection, tex.projection_blend = "BOX", 0.25
    geo, by = nt.nodes.new("ShaderNodeNewGeometry"), nt.nodes.new("ShaderNodeVectorMath")
    by.operation = "SCALE"
    by.inputs["Scale"].default_value = scale
    nt.links.new(geo.outputs["Position"], by.inputs[0])
    nt.links.new(by.outputs["Vector"], tex.inputs["Vector"])
    return m


def banded(m, rgb):
    """Wavering bands of a second colour through the material's own, one over another."""
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    was = b.inputs["Base Color"].links[0].from_socket
    at, wave, edge, mix = (nt.nodes.new(n) for n in ("ShaderNodeTexCoord", "ShaderNodeTexWave", "ShaderNodeMapRange", "ShaderNodeMix"))
    wave.bands_direction = "Z"
    for k, v in (("Scale", 1.25), ("Distortion", 2.2), ("Detail", 1.5), ("Detail Scale", 0.9)):
        wave.inputs[k].default_value = v
    edge.inputs["From Min"].default_value, edge.inputs["From Max"].default_value = 0.5, 0.68
    mix.data_type = "RGBA"
    mix.inputs["B"].default_value = (*lin(rgb), 1)
    nt.links.new(at.outputs["Object"], wave.inputs["Vector"])
    nt.links.new(wave.outputs["Fac"], edge.inputs["Value"])
    nt.links.new(edge.outputs["Result"], mix.inputs["Factor"])
    nt.links.new(was, mix.inputs["A"])
    nt.links.new(mix.outputs["Result"], b.inputs["Base Color"])


def bottle_mats(kind):
    import render_props3d as P
    base, glow, strength, _ = FILLS[kind]
    glass = mat("glass_" + kind, (0.93, 0.97, 0.95), 0.015, transmission=1.0)
    inside = mat("in_" + kind, base, 0.95 if kind.startswith("salt") else 0.12, emit=strength, emit_rgb=glow, noise=0.35 if kind.startswith("salt") else 0.0)
    if kind in BANDS:
        banded(inside, BANDS[kind])
    nt = inside.node_tree      # the light goes through and gathers low on the side away from the sun: deep above, bright below
    b = nt.nodes["Principled BSDF"]
    geo = nt.nodes.new("ShaderNodeTexCoord")
    at = nt.nodes.new("ShaderNodeVectorMath")
    at.operation = "DOT_PRODUCT"
    at.inputs[1].default_value = (0.55, -0.35, -0.75)
    ramp = nt.nodes.new("ShaderNodeMapRange")
    ramp.inputs["From Min"].default_value, ramp.inputs["From Max"].default_value = -0.35, 0.62
    ramp.inputs["To Min"].default_value, ramp.inputs["To Max"].default_value = strength * 0.12, strength
    nt.links.new(geo.outputs["Object"], at.inputs[0])
    nt.links.new(at.outputs["Value"], ramp.inputs["Value"])
    face = nt.nodes.new("ShaderNodeLayerWeight")       # and its edges go deep, where one looks through the most of it
    face.inputs["Blend"].default_value = 0.35
    deep = nt.nodes.new("ShaderNodeMapRange")
    deep.inputs["From Min"].default_value, deep.inputs["From Max"].default_value = 0.1, 0.8
    deep.inputs["To Min"].default_value, deep.inputs["To Max"].default_value = 1.0, 0.1
    both = nt.nodes.new("ShaderNodeMath")
    both.operation = "MULTIPLY"
    nt.links.new(face.outputs["Facing"], deep.inputs["Value"])
    nt.links.new(ramp.outputs["Result"], both.inputs[0])
    nt.links.new(deep.outputs["Result"], both.inputs[1])
    nt.links.new(both.outputs["Value"], b.inputs["Emission Strength"])
    cap = P.tinted_mat("cap", "brown_planks_03", (1.25, 0.66, 0.34), 0.42, grey=0.0, stain=0.25, stain_scale=4)
    grain(cap)
    string = grain(P.tinted_mat("string", "hessian_380", (0.78, 0.52, 0.30), 0.95, grey=0.0, stain=0.3, stain_scale=6), 3.0)
    return glass, inside, cap, string


TIE = math.radians(-86)      # where the twine is tied: in front, between the two lights on the glass


def on_ball(z):
    return max(math.sqrt(max(0.0, BALL ** 2 - z ** 2)), 0.36 if z > RIM - 0.03 else 0.0)


def twine(mat, root, turn=0.0, z0=RIM, wide0=0.365, skin=on_ball, ends=(0.40, 0.27)):
    """Three turns round the lid's foot (at z0, `wide0` from the middle), a knot, and two ends that hang over the glass (`skin`: how
    far out it is at a height), the one longer. The objects it made."""
    import render_props3d as P
    import random
    rng = random.Random(7)
    thick = 0.027
    made = []
    for k in range(3):
        z, wide = z0 - 0.012 + k * thick * 1.75, wide0 + thick * (0.9 if k else 1.0)
        pts = [(wide * math.cos(a), wide * math.sin(a), z + 0.008 * math.sin(a * 2 + k * 2.1)) for a in (i / 40 * math.tau for i in range(40))]
        made.append(P.rope_line("turn", pts, thick, mat, root, cyclic=True))
    tie = TIE + turn
    out = wide0 + thick * 2.2

    def on(da, z, lift):      # a place on the glass (or the cap above it), `da` round from the knot, lifted off it
        r = skin(z) + lift
        return (r * math.cos(tie + da), r * math.sin(tie + da), z)
    made.append(P.rope_line("knot", [(out * math.cos(tie + 0.13 * math.cos(a)), out * math.sin(tie + 0.13 * math.cos(a)), z0 + 0.03 + 0.045 * math.sin(a)) for a in (i / 10 * math.tau for i in range(10))], thick * 1.15, mat, root, cyclic=True))
    made.append(P.rope_line("over", [(q * math.cos(tie + d), q * math.sin(tie + d), z0 + z) for q, d, z in ((out - 0.02, -0.05, 0.1), (out + 0.045, 0.0, 0.035), (out, 0.05, -0.04))], thick * 1.15, mat, root))
    for side, length in zip((-1, 1), ends):
        pts = [(out * math.cos(tie + side * 0.03), out * math.sin(tie + side * 0.03), z0 + 0.02)]
        for i in range(1, 7):
            t = i / 6
            pts.append(on(side * (0.05 + 0.2 * t ** 0.8) + 0.03 * math.sin(t * 5), z0 - 0.01 - length * t, thick * 1.1))
        made.append(P.rope_line("end", pts, thick * 0.95, mat, root))
        for _ in range(4):      # its strands come apart
            p, q = Vector(pts[-1]), Vector(pts[-1]) - Vector(pts[-2])
            q = p + q.normalized() * 0.055 + Vector((rng.uniform(-0.03, 0.03), rng.uniform(-0.02, 0.0), rng.uniform(-0.01, 0.01)))
            made.append(P.spar("strand", tuple(p), tuple(q), thick * 0.4, thick * 0.2, mat, root, 5))
    return made


def bottle(kind, mats, root, at=(0, 0, 0), turn=0.0):
    import render_props3d as P
    glass, inside, cap, string = mats
    for o in twine(string, root, turn):
        o.location = Vector(o.location) + Vector(at)
    top = FILLS[kind][3]
    wall = ball(BALL - 0.055, FOOT + 0.075, top)
    for o in (P.lathe("glass", ball(BALL, FOOT, RIM), glass, root, seg=96),
              P.lathe("inside", wall + [(wall[-1][0] - 0.01, top), (0.01, top)], inside, root, seg=96),
              P.lathe("cap", smooth_profile(CAP, 4), cap, root, seg=64)):
        o.location = at      # (its own middle stays the bottle's: the light in it is laid by that)


# The salts' own jars (owner, 2027-01-02: "They dont have to be exactly the same bottles"): a family by their glass, brown lids and string.
# The glass's outline from the foot up, how many sides it has, how high the salt stands, the string's place and how far its ends hang.
JARS = {
    "salt_home": {"glass": [(0.01, -0.50), (0.46, -0.50), (0.60, -0.46), (0.66, -0.34), (0.67, -0.12), (0.65, 0.08), (0.58, 0.20), (0.49, 0.27), (0.48, 0.36)],
                  "sides": 96, "top": 0.06, "tie": (0.30, 0.50), "ends": (0.46, 0.33)},
    "salt_day": {"glass": [(0.01, -0.74), (0.37, -0.74), (0.43, -0.69), (0.43, 0.30), (0.40, 0.38), (0.29, 0.47), (0.28, 0.55)],
                 "sides": 6, "top": 0.14, "tie": (0.53, 0.325), "ends": (0.42, 0.28)},
    "salt_drift": {"glass": [(0.01, -0.60), (0.30, -0.60), (0.49, -0.50), (0.575, -0.30), (0.55, -0.06), (0.42, 0.16), (0.27, 0.32), (0.20, 0.44), (0.19, 0.56), (0.22, 0.60)],
                   "sides": 96, "top": -0.02, "tie": (0.45, 0.20), "ends": (0.44, 0.30), "lean": 13},
}


def cloth_lid(r, top, tie, mat, root):
    """A round of coarse cloth over a jar's mouth: flat on top, drawn in by the string, flaring in folds below it."""
    import render_props3d as P
    n, rows = 144, [(0.01, top + 0.03, 0.0), (r * 0.5, top + 0.035, 0.0), (r * 0.86, top + 0.02, 0.05), (r + 0.01, top - 0.02, 0.12), (r + 0.025, tie + 0.09, 0.3), (r, tie + 0.03, 0.15),
                    (r + 0.01, tie - 0.03, 0.3), (r + 0.10, tie - 0.10, 0.75), (r + 0.17, tie - 0.19, 1.0), (r + 0.155, tie - 0.195, 1.0)]
    V, F = [], []
    for wide, z, fold in rows:
        for i in range(n):
            a = i / n * math.tau
            f = fold * (0.055 * math.sin(a * 11 + 0.6 * math.sin(a * 3)) + 0.02 * math.sin(a * 23 + 1.0))
            V.append(((wide + f) * math.cos(a), (wide + f) * math.sin(a), z - 0.5 * fold * abs(f) + (0.035 * math.sin(a * 4 + 0.7) if fold == 1.0 else 0.0)))
    for k in range(len(rows) - 1):
        for i in range(n):
            a, b = k * n + i, k * n + (i + 1) % n
            F.append((a, b, b + n, a + n))
    o = P.mesh_obj("cloth", V, F, [(0, 0)] * len(V), mat, root)
    for q in o.data.polygons:
        q.use_smooth = True
    return o


def salt_jar(kind):
    import render_props3d as P
    sc, root = bottle_scene()
    glass, inside, cap, string = bottle_mats(kind)
    J = JARS[kind]
    facets = J["sides"] < 20
    turn = math.radians(20) if facets else 0.0                      # two sides to the eye, the one lit and the other not
    flat = math.cos(math.pi / J["sides"]) / math.cos(turn) if facets else 1.0      # a flat side is nearer the middle than its corners
    out = J["glass"] if facets else smooth_profile(J["glass"])
    top, (tie, wide), mouth = J["top"], J["tie"], J["glass"][-1][1]

    def skin(z):      # how far out the glass's corners are at a height
        for (r0, z0), (r1, z1) in zip(out, out[1:]):
            if z0 <= z <= z1 and z1 > z0:
                return r0 + (r1 - r0) * (z - z0) / (z1 - z0)
        return wide

    def reach(z):     # and what the string's ends lie on there
        if kind == "salt_home" and z > tie - 0.22:
            return max(skin(z), 0.49 + 0.21 * min(1.0, max(0.0, (tie - z) / 0.15)))
        return max(skin(z) * flat, 0.33 if kind == "salt_day" and z > mouth - 0.06 else 0.0)
    shell = P.lathe("glass", out, glass, root, seg=J["sides"])
    wall = [(max(0.01, r - 0.055), z + (0.07 if z < out[0][1] + 0.02 else 0.0)) for r, z in out if z < top] + [(skin(top) - 0.055, top)]
    salt = P.lathe("inside", wall + [(wall[-1][0] * 0.5, top + 0.035), (0.01, top + 0.05)], inside, root, seg=J["sides"])      # heaped, as salt is
    if facets:
        for o in (shell, salt):
            for q in o.data.polygons:
                q.use_smooth = False
            o.rotation_euler = (0, 0, turn)
        bev = shell.modifiers.new("edges", "BEVEL")      # worn corners, which catch the light
        bev.width, bev.segments, bev.angle_limit = 0.045, 3, math.radians(25)
    if kind == "salt_home":
        cloth = grain(P.tinted_mat("cloth", "hessian_380", (0.80, 0.68, 0.52), 0.95, grey=0.0, stain=0.35, stain_scale=3), 1.6)
        cloth_lid(0.49, mouth, tie, cloth, root)
    elif kind == "salt_day":
        P.lathe("cap", smooth_profile([(0.001, mouth - 0.05), (0.30, mouth - 0.05), (0.325, mouth - 0.02), (0.325, mouth + 0.13), (0.305, mouth + 0.17), (0.25, mouth + 0.19), (0.001, mouth + 0.195)], 4), cap, root, seg=64)
    else:
        P.lathe("cork", smooth_profile([(0.001, mouth - 0.12), (0.165, mouth - 0.12), (0.185, mouth + 0.02), (0.20, mouth + 0.13), (0.185, mouth + 0.17), (0.13, mouth + 0.185), (0.001, mouth + 0.19)], 4), cap, root, seg=48)
    twine(string, root, 0.0, tie, wide, reach, J["ends"])
    root.rotation_euler = (0, math.radians(J.get("lean", 0)), 0)
    return sc


def windows(sc):
    """What the glass mirrors: a tall window up to the left, a thin one behind to the right. The camera never sees them."""
    for at, size, power in (((-3.5, -1.9, 2.5), (1.9, 3.4), 13.0), ((3.2, -0.9, 0.9), (0.8, 4.6), 6.0)):
        bpy.ops.mesh.primitive_plane_add(size=1, location=at)
        o = bpy.context.active_object
        o.scale = (size[0], size[1], 1)
        o.rotation_euler = (-Vector(at)).to_track_quat("Z", "Y").to_euler()
        o.data.materials.append(mat("window", (1, 1, 1), emit=power, emit_rgb=(1.0, 0.96, 0.88)))
        o.visible_camera = o.visible_diffuse = o.visible_shadow = False
        o["unframed"] = True


def bottle_scene():
    import render_props3d as P
    sc = scene()
    sc.cycles.samples = 160
    sc.cycles.transparent_max_bounces = sc.cycles.transmission_bounces = 12
    windows(sc)
    return sc, P.prop_root("bottles", 0)


def one_bottle(kind):
    sc, root = bottle_scene()
    bottle(kind, bottle_mats(kind), root)
    return sc


def six_pack(kind):
    """Six of them, three by two, in a low tray of worn boards with a batten along each side."""
    import render_props3d as P
    sc, root = bottle_scene()
    mats = bottle_mats(kind)
    root.rotation_euler = (0, 0, math.radians(-32))      # turned, so it fills a square and shows that it is two deep
    for y in (0.63, -0.63):
        for x in (-1.26, 0.0, 1.26):
            bottle(kind, mats, root, (x, y, 0.0), math.radians(32 + 14 * math.sin(x * 5 + y * 3)))      # the knots to us, no two alike
    wood = P.tinted_mat("tray", "brown_planks_03", (1.15, 0.78, 0.5), 0.8, grey=0.15, stain=0.35, stain_scale=3)
    grain(wood, 0.4)
    w, d, lo = 2.02, 1.4, FOOT - 0.12
    P.wbox("floor", -w, w, -d, d, lo, lo + 0.1, wood, root, bevel=0.02)
    for s in (-1, 1):
        P.wbox("side", -w, w, s * d - 0.06, s * d + 0.06, lo - 0.03, lo + 0.38, wood, root, bevel=0.025)
        P.wbox("end", s * w - 0.06, s * w + 0.06, -d, d, lo - 0.03, lo + 0.5, wood, root, bevel=0.025)
    return sc


def build_bottles(tmp, only=()):
    for kind in FILLS:
        if not only or kind in only:
            save(salt_jar(kind) if kind in JARS else one_bottle(kind), kind, tmp, pad=1.06, size=BOTTLE)
    for kind in ("potion", "tonic"):
        if not only or kind + "_pack" in only:
            save(six_pack(kind), kind + "_pack", tmp, pad=1.02, size=BOTTLE)


def gold():
    sc = scene()
    g = mat("gold", (0.9, 0.68, 0.25), 0.3, 1.0, noise=0.2)
    import random
    rnd = random.Random(3)
    for i in range(14):
        a = rnd.random() * math.tau
        r = rnd.random() ** 0.5 * 0.55
        z = (0.55 - r) * 0.6 + rnd.random() * 0.1
        bpy.ops.mesh.primitive_cylinder_add(radius=0.2, depth=0.05, location=(math.cos(a) * r, math.sin(a) * r, z))
        c = bpy.context.active_object
        c.rotation_euler = (rnd.uniform(-0.35, 0.35), rnd.uniform(-0.35, 0.35), rnd.random() * math.tau)
        c.data.materials.append(g)
        bpy.ops.object.shade_smooth()
    return sc


# ------------------------------------------------------------------ stones (T124)
# data/stones.gd's six, in three grades: a grade is the stone's size and finish (rough: a small lumpy pebble,
# matte; cut: faceted, satin; polished: a big glossy cabochon). All in one fixed frame (STONE_FRAME).
STONE_FRAME = 2.3
STONES = {   # base colour, fleck colour, fleck share, transmission, ember glow
    "toadstone": ((0.40, 0.34, 0.19), (0.66, 0.60, 0.32), 0.45, 0.0, 0.0),
    "coal_garnet": ((0.42, 0.04, 0.03), (0.16, 0.02, 0.02), 0.5, 0.45, 0.5),
    "rime_pearl": ((0.84, 0.89, 0.95), (0.70, 0.78, 0.88), 0.5, 0.0, 0.0),
    "thunder_egg": ((0.40, 0.31, 0.56), (0.22, 0.18, 0.30), 0.5, 0.15, 0.0),
    "bloodstone": ((0.07, 0.20, 0.12), (0.62, 0.07, 0.04), 0.28, 0.0, 0.0),
    "hagstone": ((0.52, 0.50, 0.47), (0.36, 0.35, 0.33), 0.5, 0.0, 0.0),
}
GRADES = {"rough": (0.62, 0.85), "cut": (0.78, 0.32), "polished": (0.95, 0.07)}   # size, roughness


def stone_mat(kind, grade):
    base, fleck, share, trans, glow = STONES[kind]
    m = mat("%s_%s" % (kind, grade), base, GRADES[grade][1], 0.0, transmission=trans if grade != "rough" else 0.0)
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    tex = nt.nodes.new("ShaderNodeTexNoise")
    tex.inputs["Scale"].default_value = 9.0 if kind != "bloodstone" else 22.0
    tex.inputs["Detail"].default_value = 6.0
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.interpolation = "CONSTANT" if kind == "bloodstone" else "EASE"
    ramp.color_ramp.elements[0].color = (*lin(base), 1)
    ramp.color_ramp.elements[1].position = 1.0 - share
    ramp.color_ramp.elements[1].color = (*lin(fleck), 1)
    nt.links.new(tex.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], b.inputs["Base Color"])
    if grade == "polished":
        b.inputs["Coat Weight"].default_value = 0.8
        b.inputs["Coat Roughness"].default_value = 0.03
    if kind == "rime_pearl":
        b.inputs["Sheen Weight"].default_value = 0.6
    if glow and grade != "rough":
        b.inputs["Emission Color"].default_value = (*lin((1.0, 0.32, 0.06)), 1)
        b.inputs["Emission Strength"].default_value = glow * (1.6 if grade == "polished" else 1.0)
    return m


def stone(kind, grade):
    sc = scene()
    size = GRADES[grade][0]
    if kind == "hagstone":   # the holed stone
        seg = (8, 6) if grade == "cut" else (48, 18)
        bpy.ops.mesh.primitive_torus_add(major_radius=0.55, minor_radius=0.3, major_segments=seg[0], minor_segments=seg[1])
        o = bpy.context.active_object
        o.rotation_euler = (math.radians(62), 0, math.radians(15))
        o.scale = (size, size, size * 0.8)
    elif grade == "polished":   # a cabochon
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.62, segments=48, ring_count=24)
        o = bpy.context.active_object
        o.scale = (size, size * 0.9, size * 0.6)
    else:
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1 if grade == "cut" else 4, radius=0.62)
        o = bpy.context.active_object
        o.scale = (size, size * 0.88, size * 0.72)
        o.rotation_euler = (0.3, 0.2, 0.5)
    if grade == "rough":   # lumpy and pitted
        t = bpy.data.textures.new("lumps_" + kind, "CLOUDS")
        t.noise_scale = 0.35
        d = o.modifiers.new("lumps", "DISPLACE")
        d.texture = t
        d.strength = 0.16
        d.mid_level = 0.5
    o.data.materials.append(stone_mat(kind, grade))
    if grade == "cut":
        bpy.ops.object.shade_flat()
    else:
        bpy.ops.object.shade_smooth()
    return sc


def build_stones(tmp):
    for kind in STONES:
        for grade in GRADES:
            save(stone(kind, grade), "%s_%s" % (kind, grade), tmp, fit=False)


# ------------------------------------------------------------------ what he sees by (T211, T212)

# the crystals, by the dungeons' builder: where each stands, its lean, its length and half its thickness. One frame for both, so the size shows
GLIMS = {"salt_glim": [((0.04, 0.0, -0.58), (0.16, 0.0, 1.0), 1.2, 0.25), ((-0.2, -0.06, -0.58), (-0.5, -0.1, 1.0), 0.62, 0.155)],
         "deep_glim": [((0.05, 0.0, -0.85), (0.2, 0.0, 1.0), 1.85, 0.27), ((-0.25, -0.05, -0.85), (-0.42, -0.1, 1.0), 1.12, 0.19), ((0.34, -0.1, -0.85), (0.62, 0.0, 1.0), 0.86, 0.16), ((0.04, -0.3, -0.85), (0.02, -0.25, 1.0), 0.56, 0.13)]}


def glim(item):
    import random
    import render_crystals as C
    import render_props3d as P
    sc = scene()
    rng = random.Random(item)
    root = P.prop_root(item, 0)
    lit = C.crystal_mat("salt")
    for i, (at, lean, length, r) in enumerate(GLIMS[item]):
        C.worn(C.crystal("c%d" % i, at, lean, length, r, lit, root, rng, snapped=False), r, rng, 0.25)
    return sc


def tallow_candle():
    """A short thick candle of tallow in its own wax, burning."""
    import random
    import render_props3d as P
    sc = scene()
    rng = random.Random(3)
    root = P.prop_root("candle", 0)
    wax = P.tinted_mat("wax", "marble_rock_02", (0.92, 0.80, 0.55), 0.5, grey=0.2, stain=0.3, stain_scale=3)
    P.lathe("foot", [(0.50, -0.90), (0.46, -0.86), (0.33, -0.82), (0.2, -0.80)], wax, root, at=(0, 0, 0), seg=18, rng=rng)
    P.lathe("tallow", [(0.27, -0.86), (0.245, -0.5), (0.235, 0.1), (0.23, 0.42), (0.18, 0.47), (0.08, 0.42), (0.01, 0.41)], wax, root, at=(0, 0, 0), seg=18, rng=rng)
    for a, low, r in ((-2.2, -0.45, 0.05), (-1.2, -0.1, 0.06), (-0.5, -0.62, 0.045)):      # what ran down its side
        c, s = math.cos(a) * 0.235, math.sin(a) * 0.235
        P.spar("run", (c, s, 0.42), (c * 1.06, s * 1.06, low), r * 0.8, r, wax, root, 8)
    P.spar("wick", (0, 0, 0.4), (0.02, 0, 0.56), 0.022, 0.018, mat("wick", (0.1, 0.08, 0.06), 1.0), root, 6)
    P.lathe("flame", [(0.02, 0.50), (0.085, 0.58), (0.09, 0.67), (0.05, 0.84), (0.005, 1.0)], mat("flame", (0.9, 0.5, 0.16), 0.5, emit=1.0, emit_rgb=(1.0, 0.68, 0.26)), root, at=(0.02, 0, 0), seg=14, rng=rng)
    return sc


def build_lights(tmp):
    save(tallow_candle(), "tallow_candle", tmp)
    for item in GLIMS:
        save(glim(item), item, tmp, fit=False)


# ------------------------------------------------------------------ all icons

def build_all(tmp):
    scene()
    build_weapons(tmp)
    fetch_ual()
    save(garment("padded_tunic", {"torso", "skirt", "arms"}, mat("quilt", (0.62, 0.55, 0.42), 0.95, noise=0.7)), "padded_tunic", tmp)
    save(garment("studded_leather", {"torso", "skirt", "arms"}, mat("sl", (0.38, 0.24, 0.14), 0.6, noise=0.6), extra=studs), "studded_leather", tmp)
    save(garment("emberhide_vest", {"torso", "skirt", "arms"}, mat("eh", (0.36, 0.11, 0.07), 0.6, noise=0.8, emit=0.12, emit_rgb=(1.0, 0.4, 0.1))), "emberhide_vest", tmp)
    save(ring("copper_band", mat("copper", (0.80, 0.45, 0.28), 0.35, 1.0)), "copper_band", tmp)
    save(ring("mending_ring", mat("silver", (0.82, 0.82, 0.85), 0.25, 1.0), mat("emerald", (0.15, 0.75, 0.35), 0.05, emit=0.5, transmission=0.4)), "mending_ring", tmp)
    save(ring("cinder_ring", mat("blackiron", (0.18, 0.16, 0.15), 0.5, 1.0), mat("cinder", (1.0, 0.45, 0.1), 0.2, emit=3.0)), "cinder_ring", tmp)
    build_bottles(tmp)
    save(gold(), "gold", tmp)
    build_stones(tmp)
    build_lights(tmp)
    build_helmets(tmp)


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as tmp:
        if "--stones" in sys.argv:   # T124: only the 18 stones
            scene()
            build_stones(tmp)
        elif "--bottles" in sys.argv:
            scene()
            build_bottles(tmp, sys.argv[sys.argv.index("--bottles") + 1:])
        elif "--lights" in sys.argv:
            build_lights(tmp)
        elif "--helmets" in sys.argv:
            build_helmets(tmp)
        elif "--weapons" in sys.argv:
            build_weapons(tmp)
        else:
            build_all(tmp)
