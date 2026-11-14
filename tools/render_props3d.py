#!/usr/bin/env python3
"""Renders CC0 Poly Haven 3D models (https://polyhaven.com, licence:
https://polyhaven.com/license) into prop and decal sprites, with the same
orthographic camera, scale (1.83 m = 88 px) and upper-left sun as the
characters and buildings, so they sit in the world like everything else.

Needs Blender as a Python module:  pip install bpy

    python3 tools/render_props3d.py             # everything in SPRITES
    python3 tools/render_props3d.py barrel fern # just these kinds

Models download once into tools/.cache/ph_models/ (git-ignored). Output:
  tiles/<theme>/prop_<kind>_<n>.png   solid props: the ground point under the
                                      model sits PROP_BASE px above the bottom
                                      edge, centred (main.gd build_prop)
  tiles/<theme>/decal_<kind>_<n>.png  walk-over ground cover: the ground point
                                      is the image centre (main.gd draw_decals)
Each kind is one or more variants; a variant is a group of models (offset in
metres, yaw in degrees) rendered together, so clutter can come in clusters.
"""
import json
import math
import os
import sys
import tempfile
import urllib.request

import bpy
from mathutils import Vector
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
CACHE = os.path.join(HERE, ".cache", "ph_models")
HEADERS = {"User-Agent": "game-asset-fetch/1.0"}   # Poly Haven refuses default library agents
ELEV = math.asin(64 / 96)
PX_PER_M = 88 / (1.83 * math.cos(ELEV))
FRAME = 512
FEET = 340              # where the ground point lands in the raw render
PROP_BASE = 12          # must match main.gd

def cluster(assets, n, radius, seed):
    """n pieces picked from assets, scattered within radius metres (deterministic)."""
    import random
    rng = random.Random(seed)
    return [(assets[i % len(assets)], rng.uniform(-radius, radius), rng.uniform(-radius, radius),
             rng.uniform(0, 360), None, rng.uniform(0.8, 1.2)) for i in range(n)]


# kind -> {"theme", "type": "prop"/"decal", "variants": [[(asset, dx, dy, yaw, fit[, scale, "on"]), ...], ...]}
# asset: a Poly Haven model id, or "id:mesh_prefix" for one variant of a multi-variant file
# fit: scale so the model's largest horizontal size is this many metres (None = real size);
# scale: extra size factor; "on": stand on top of the previous part of the variant
# "boost": extra scale for readability (small things read too small at true scale)
SPRITES = {
    # market stall built in code (see build_stall), replacing gen_props.py's flat one
    "stall": {"theme": "saltmere", "type": "prop", "variants": [
        [("@stall", 45, "red")], [("@stall", -45, "blue")]]},
    "barrel": {"theme": "saltmere", "type": "prop", "variants": [
        [("wine_barrel_01", 0, 0, 20, None)],
        [("wine_barrel_01", -0.25, 0.1, 70, None), ("wooden_bucket_01", 0.45, -0.3, 0, None)],
    ], "boost": 1.15},
    "crates": {"theme": "saltmere", "type": "prop", "variants": [
        [("wooden_crate_01", 0, 0, 45, None)],
        [("wooden_crate_02", -0.2, 0.15, 30, None), ("wicker_basket_01", 0.45, -0.25, 10, None)],
        [("wooden_crate_01", 0, 0, 40, None), ("wooden_crate_02", 0.05, 0.0, 55, None, 0.62, "on")],
    ], "boost": 1.15},
    "goods": {"theme": "saltmere", "type": "prop", "variants": [
        [("wooden_crate_02", -0.25, 0.25, 15, None), ("wine_barrel_01", 0.45, -0.1, 0, None, 0.8), ("wooden_bucket_01", -0.1, -0.5, 0, None)],
        [("wine_barrel_01", -0.3, 0.2, 0, None), ("wicker_basket_02", 0.35, -0.2, 20, None), ("wooden_bucket_02", 0.1, -0.55, 0, None)],
    ], "boost": 1.1},
    "stump": {"theme": "saltmere", "type": "prop", "variants": [
        [("tree_stump_01", 0, 0, 0, 0.9)], [("tree_stump_02", 0, 0, 90, 0.9)]]},
    "rocks": {"theme": "saltmere", "type": "prop", "variants": [
        [("rock_moss_set_02:rock_moss_set_02_rock08", 0, 0, 0, 1.1)],
        [("rock_moss_set_02:rock_moss_set_02_rock10", 0, 0, 60, 1.25)],
        [("rock_moss_set_01:rock_moss_set_01_rock03", 0, 0, 0, 1.2), ("rock_moss_set_02:rock_moss_set_02_rock07", 0.55, -0.35, 30, 0.6)]]},
    # ground cover (walk-over decals), drawn larger than life so it reads at this zoom
    "fern": {"theme": "saltmere", "type": "decal", "boost": 1.5, "variants": [
        [("fern_02:fern_02_b", 0, 0, 0, None)],
        [("fern_02:fern_02_c", 0, 0, 90, None)],
        [("fern_02:fern_02_a", -0.2, 0.1, 0, None), ("fern_02:fern_02_d", 0.35, -0.25, 40, None)]]},
    "grass": {"theme": "saltmere", "type": "decal", "boost": 1.9, "variants": [
        cluster(["grass_medium_02:grass_medium_02_d", "grass_medium_02:grass_medium_02_c", "grass_medium_01:grass_medium_01_large_a"], 5, 0.28, 1),
        cluster(["grass_medium_02:grass_medium_02_e", "grass_medium_01:grass_medium_01_mid_a", "grass_medium_01:grass_medium_01_large_b"], 4, 0.25, 2),
        cluster(["grass_medium_01:grass_medium_01_large_c", "grass_medium_02:grass_medium_02_b"], 6, 0.32, 3)]},
    "weeds": {"theme": "saltmere", "type": "decal", "boost": 1.9, "variants": [
        cluster(["dandelion_01:dandelion_01_a", "dandelion_01:dandelion_01_b", "grass_medium_02:grass_medium_02_b"], 3, 0.18, 4),
        cluster(["celandine_01:celandine_01_a", "celandine_01:celandine_01_b", "celandine_01:celandine_01_c"], 3, 0.2, 5),
        cluster(["weed_plant_02:weed_plant_02_a", "weed_plant_02:weed_plant_02_b", "nettle_plant:nettle_plant_tall_a"], 3, 0.2, 6)]},
    "stones": {"theme": "saltmere", "type": "decal", "boost": 2.2, "variants": [
        cluster(["stone_01"], 4, 0.18, 7), cluster(["stone_01"], 2, 0.12, 8)]},
    "litter": {"theme": "saltmere", "type": "decal", "boost": 0.9, "variants": [
        cluster(["bark_debris_01:bark_debris_01_a", "bark_debris_01:bark_debris_01_b", "stone_01"], 5, 0.3, 9),
        cluster(["bark_debris_01:bark_debris_01_c", "stone_01", "stone_01"], 4, 0.25, 10)]},
    "branches": {"theme": "saltmere", "type": "decal", "variants": [
        [("dry_branches_medium_01:dry_branches_medium_01_a", 0, 0, 20, None)],
        [("bark_debris_01:bark_debris_01_c", -0.1, 0, 30, None, 1.3), ("bark_debris_01:bark_debris_01_a", 0.25, -0.1, 110, None, 1.3)]]},
}


def _get(url):
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=300) as r:
        return r.read()


def fetch(asset):
    """Downloads the asset's 1k glTF and its textures once; returns the .gltf path."""
    d = os.path.join(CACHE, asset)
    meta = os.path.join(d, "files.json")
    if not os.path.exists(meta):
        os.makedirs(d, exist_ok=True)
        files = json.loads(_get("https://api.polyhaven.com/files/" + asset))
        g = files["gltf"]["1k"]["gltf"]
        for rel, inc in g.get("include", {}).items():
            p = os.path.normpath(os.path.join(d, rel))
            if not p.startswith(d):
                raise ValueError("unexpected path in %s: %s" % (asset, rel))
            os.makedirs(os.path.dirname(p), exist_ok=True)
            with open(p, "wb") as f:
                f.write(_get(inc["url"]))
        with open(os.path.join(d, asset + ".gltf"), "wb") as f:
            f.write(_get(g["url"]))
        with open(meta, "w") as f:
            json.dump({"asset": asset}, f)
    return os.path.join(d, asset + ".gltf")


def new_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = 32
    sc.cycles.use_denoising = True
    sc.render.film_transparent = True
    sc.render.resolution_x = sc.render.resolution_y = FRAME
    sc.view_settings.view_transform = "Standard"
    world = bpy.data.worlds.new("w")
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.32, 0.32, 0.34, 1)
    world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.6
    sc.world = world
    cam = bpy.data.cameras.new("cam")
    cam.type = "ORTHO"
    cam.ortho_scale = FRAME / PX_PER_M
    cam.shift_y = (FEET - FRAME / 2) / FRAME
    co = bpy.data.objects.new("cam", cam)
    co.location = Vector((0, -math.cos(ELEV), math.sin(ELEV))) * 40
    co.rotation_euler = (math.pi / 2 - ELEV, 0, 0)
    sc.collection.objects.link(co)
    sc.camera = co
    sun = bpy.data.lights.new("sun", "SUN")
    sun.energy = 3.0
    so = bpy.data.objects.new("sun", sun)
    so.rotation_euler = (math.radians(50), math.radians(-35), math.radians(-30))
    sc.collection.objects.link(so)
    return sc


def place(asset, dx, dy, yaw, fit, scale=1.0, boost=1.0, z=0.0):
    """Imports one model, stands it at (dx, dy, z) metres, turned yaw degrees.
    Returns the height of its top."""
    asset, _, pick = asset.partition(":")
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=fetch(asset))
    new = [o for o in bpy.data.objects if o not in before]
    # Poly Haven files often hold several variants side by side, plus lower-detail
    # copies: keep the one asked for ("asset:mesh_prefix") and only full detail.
    for o in list(new):
        drop = "_LOD" in o.name and "_LOD0" not in o.name
        if pick and o.type == "MESH" and not o.name.startswith(pick):
            drop = True
        if drop:
            new.remove(o)
            bpy.data.objects.remove(o)
    root = bpy.data.objects.new("grp_" + asset, None)
    bpy.context.scene.collection.objects.link(root)
    for o in new:
        if o.parent is None:
            o.parent = root
    bpy.context.view_layer.update()
    pts = [o.matrix_world @ Vector(c) for o in new if o.type == "MESH" for c in o.bound_box]
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    k = scale * boost
    if fit:
        k *= fit / max(hi.x - lo.x, hi.y - lo.y)
    centre = Vector(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, lo.z))
    for o in new:
        if o.parent is root:
            o.location -= centre
    root.scale = (k, k, k)
    # the iso grid runs at 45 degrees to the camera, so 45 squares a box to the tiles
    root.rotation_euler = (0, 0, math.radians(yaw + 45))
    root.location = Vector((dx, dy, z))
    bpy.context.view_layer.update()
    return z + (hi.z - lo.z) * k


def render(variant, boost, path):
    sc = new_scene()
    top = 0.0
    for part in variant:
        if part[0].startswith("@"):
            BUILDERS[part[0][1:]](*part[1:])
            continue
        asset, dx, dy, yaw, fit = part[:5]
        scale = part[5] if len(part) > 5 else 1.0
        on = len(part) > 6 and part[6] == "on"      # stacked on top of the previous part
        top = place(asset, dx, dy, yaw, fit, scale, boost, top if on else 0.0)
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)


# ------------------------------------------------------------------ built props

def image_mat(name, path, rough=0.85):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(path)
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = rough
    return m


def awning_cloth(colour):
    """Faded, grimy striped canvas, generated (cached)."""
    import random
    path = os.path.join(CACHE, "awning_%s.png" % colour)
    if os.path.exists(path):
        return path
    os.makedirs(CACHE, exist_ok=True)
    base = {"red": (112, 34, 28), "blue": (40, 56, 80)}[colour]
    cream = (178, 164, 132)
    rng = random.Random(colour)
    img = Image.new("RGB", (512, 256))
    px = img.load()
    for x in range(512):
        c = base if (x // 64) % 2 == 0 else cream
        for y in range(256):
            n = rng.uniform(0.82, 1.0) * (0.72 + 0.28 * (1 - y / 255))   # grime gathers at the hem
            px[x, y] = tuple(int(v * n) for v in c)
    img.save(path)
    return path


def box(name, centre, size, mat, parent):
    bpy.ops.mesh.primitive_cube_add(size=1, location=centre)
    o = bpy.context.active_object
    o.name = name
    o.scale = size
    bpy.ops.object.transform_apply(scale=True)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.cube_project(cube_size=0.8)
    bpy.ops.object.mode_set(mode="OBJECT")
    o.data.materials.append(mat)
    o.parent = parent
    return o


def quad(name, pts, uvs, mat, parent):
    me = bpy.data.meshes.new(name)
    me.from_pydata(pts, [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new()
    for i, l in enumerate(me.loops):
        uv.data[i].uv = uvs[l.vertex_index]
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    o.data.materials.append(mat)
    o.parent = parent
    return o


def build_stall(angle, colour):
    """A trader's stall: plank counter, four posts, a sloping striped awning,
    and goods on the counter (baskets of fruit, a bowl of limes, jug, pots)."""
    import random
    from polyhaven import photo
    rng = random.Random(colour)
    photo("weathered_brown_planks")                 # cached diffuse map
    wood = image_mat("wood", os.path.join(HERE, ".cache", "weathered_brown_planks_diff_1k.jpg"))
    cloth = image_mat("cloth", awning_cloth(colour), 0.95)
    cloth.use_backface_culling = False
    root = bpy.data.objects.new("stall", None)
    bpy.context.scene.collection.objects.link(root)
    root.rotation_euler = (0, 0, math.radians(angle))
    a = math.radians(angle)

    def world(u, v):           # stall frame (u along the counter, v back) -> world
        return (u * math.cos(a) - v * math.sin(a), u * math.sin(a) + v * math.cos(a))

    box("counter", (0, 0, 0.42), (1.5, 0.62, 0.84), wood, root)
    box("top", (0, -0.02, 0.86), (1.62, 0.72, 0.05), wood, root)
    # a lean-to awning over the back half only: our camera looks down from high
    # up, so a full roof would hide everything on the counter
    for u in (-0.76, 0.76):
        box("post", (u, 0.34, 1.0), (0.07, 0.07, 2.0), wood, root)
    box("beam", (0, 0.34, 2.0), (1.62, 0.08, 0.08), wood, root)
    quad("awning", [(-0.88, 0.44, 2.06), (0.88, 0.44, 2.06), (0.88, -0.02, 1.86), (-0.88, -0.02, 1.86)],
         [(0, 1), (1, 1), (1, 0.2), (0, 0.2)], cloth, root)
    quad("valance", [(-0.88, -0.02, 1.86), (0.88, -0.02, 1.86), (0.88, -0.02, 1.68), (-0.88, -0.02, 1.68)],
         [(0, 0.2), (1, 0.2), (1, 0), (0, 0)], cloth, root)
    bpy.context.view_layer.update()
    deg = angle
    g = 1.55                   # goods drawn larger than life
    counter = 0.885

    def put(asset, u, v, z=counter, yaw=0.0, k=1.0):
        x, y = world(u, v)
        return place(asset, x, y, deg + yaw, None, k * g, 1.0, z)

    def heap(asset, u, v, z, radius, n, k=1.0):
        for _ in range(n):
            put(asset, u + rng.uniform(-radius, radius), v + rng.uniform(-radius, radius) * 0.7,
                z + rng.uniform(0, 0.03), rng.uniform(0, 360), k * rng.uniform(0.9, 1.1))

    top = put("wicker_basket_01", -0.45, -0.14)
    heap("food_apple_01", -0.45, -0.14, top - 0.05, 0.15, 12)
    top = put("wooden_bowl_01", 0.06, -0.16)
    heap("food_lime_01", 0.06, -0.16, top - 0.04, 0.1, 8)
    top = put("wicker_basket_02:wicker_basket_02_base", 0.5, -0.12)
    heap("food_pomegranate_01", 0.5, -0.12, top - 0.06, 0.07, 4)
    put("jug_01", 0.28, 0.16, yaw=40)
    put("brass_pot_01", -0.12, 0.14, k=0.8)
    put("ceramic_vase_03", -0.62, 0.18, k=0.9)
    put("ceramic_pot", 1.05, -0.15, z=0.0, k=0.55)
    put("wooden_crate_02", -1.05, 0.05, z=0.0, yaw=10, k=0.55)


BUILDERS = {"stall": build_stall}


def crop(raw, kind_type):
    """Crops the render around the ground point (FRAME/2, FEET)."""
    im = Image.open(raw).convert("RGBA")
    box = im.getchannel("A").point(lambda a: 255 if a > 8 else 0).getbbox()
    if box is None:
        return None
    cx, fy = FRAME // 2, FEET
    half_w = max(cx - box[0], box[2] - cx) + 2
    if kind_type == "prop":
        top = box[1] - 2
        # The ground point is PROP_BASE above the bottom edge. A model whose front
        # reaches lower is kept whole; it then sits a few px further back on its tile.
        bottom = max(fy + PROP_BASE, box[3] + 1)
        return im.crop((cx - half_w, top, cx + half_w, bottom))
    half_h = max(fy - box[1], box[3] - fy) + 2
    return im.crop((cx - half_w, fy - half_h, cx + half_w, fy + half_h))


def main():
    kinds = [a for a in sys.argv[1:] if not a.startswith("-")] or list(SPRITES)
    with tempfile.TemporaryDirectory() as tmp:
        for kind in kinds:
            spec = SPRITES[kind]
            out_dir = os.path.join(ROOT, "tiles", spec["theme"])
            for n, variant in enumerate(spec["variants"]):
                raw = os.path.join(tmp, "raw.png")
                try:
                    render(variant, spec.get("boost", 1.0), raw)
                except RuntimeError as e:     # a model Blender's glTF importer can't read
                    print("failed:", kind, n, str(e).splitlines()[-1])
                    continue
                img = crop(raw, spec["type"])
                if img is None:
                    print("empty render:", kind, n)
                    continue
                name = "%s_%s_%d.png" % (spec["type"], kind, n)
                img.save(os.path.join(out_dir, name), optimize=True)
                print("wrote", spec["theme"], name, img.size, flush=True)


if __name__ == "__main__":
    main()
