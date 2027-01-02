#!/usr/bin/env python3
"""Renders the item icons (items/<id>.png, 64x64) from small 3D models in Blender.

Rings, the potion and the coins are built from primitives; the weapons are the
ones he carries (render_chars.WEAPONS, T198); armour is cut from the CC0
Quaternius mannequin's torso (tools/render_chars.py downloads it) so garments
have a real shape. Item ids must match data/items.gd.

    pip install bpy
    python3 tools/render_items.py            (every icon)
    python3 tools/render_items.py --stones   (T124: only the 18 stones, ~1 min)
    python3 tools/render_items.py --weapons  (T198: only the 13 weapons, ~1 min)
    python3 tools/render_items.py --helmets  (T219: only the helmets)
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
        if o.type != "MESH":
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


def save(sc, item, tmp, fit=True, pad=1.12):
    if fit:
        frame_all(sc, pad)
    else:   # T124's stones: one fixed frame, so a grade's size shows
        sc.camera.data.ortho_scale = STONE_FRAME
        sc.camera.data.shift_x = sc.camera.data.shift_y = 0.0
    p = os.path.join(tmp, "i.png")
    sc.render.filepath = p
    bpy.ops.render.render(write_still=True)
    os.makedirs(OUT, exist_ok=True)
    Image.open(p).resize((SIZE, SIZE), Image.LANCZOS).save(os.path.join(OUT, item + ".png"), optimize=True)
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


def potion():
    sc = scene()
    glass = mat("glass", (0.85, 0.9, 0.95), 0.05, 0.0, transmission=0.9)
    liquid = mat("liquid", (0.55, 0.04, 0.05), 0.2, 0.0, emit=0.6)
    cork = mat("cork", (0.45, 0.32, 0.2), 0.9, noise=0.6)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.5, location=(0, 0, 0))
    bpy.context.active_object.data.materials.append(glass)
    bpy.ops.object.shade_smooth()
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.44, location=(0, 0, -0.05))
    lq = bpy.context.active_object
    lq.scale = (1, 1, 0.85)
    lq.data.materials.append(liquid)
    bpy.ops.object.shade_smooth()
    bpy.ops.mesh.primitive_cylinder_add(radius=0.14, depth=0.4, location=(0, 0, 0.6))
    bpy.context.active_object.data.materials.append(glass)
    bpy.ops.mesh.primitive_cylinder_add(radius=0.12, depth=0.18, location=(0, 0, 0.84))
    bpy.context.active_object.data.materials.append(cork)
    return sc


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
    save(potion(), "potion", tmp)
    save(gold(), "gold", tmp)
    build_stones(tmp)
    build_lights(tmp)
    build_helmets(tmp)


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as tmp:
        if "--stones" in sys.argv:   # T124: only the 18 stones
            scene()
            build_stones(tmp)
        elif "--lights" in sys.argv:
            build_lights(tmp)
        elif "--helmets" in sys.argv:
            build_helmets(tmp)
        elif "--weapons" in sys.argv:
            build_weapons(tmp)
        else:
            build_all(tmp)
