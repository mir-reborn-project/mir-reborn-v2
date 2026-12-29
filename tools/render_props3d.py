#!/usr/bin/env python3
"""Renders CC0 Poly Haven 3D models (https://polyhaven.com, licence:
https://polyhaven.com/license) into prop and ground-cover sprites, with the
same orthographic camera and scale (1.83 m = 88 px) as the characters and
buildings — and with each sprite's TRUE SHADOW, rendered on a ground plane, so
things sit on the ground instead of floating over a guessed shadow.

Needs Blender as a Python module:  pip install bpy

    python3 tools/render_props3d.py              # everything in SPRITES
    python3 tools/render_props3d.py barrel fern  # just these kinds
    python3 tools/render_props3d.py --sheet out.png [kinds]   # also a contact sheet
    python3 tools/render_props3d.py --work <dir> tree:1 stones    # T187: only render, into <dir> ("kind:n" one variant):
                                                 # safe side by side (PROPS_THREADS=1 or 2 each), nothing in the game changes
    python3 tools/render_props3d.py --file <dir> [names]          # then put <dir>'s sprites and anchors in the game, once

Models download once into tools/.cache/ph_models/ (git-ignored). Output:
  tiles/<theme>/prop_<kind>_<n>.png    solid props (main.gd build_prop)
  tiles/<theme>/shadow_<kind>_<n>.png  that prop's ground shadow: black, alpha =
                                       sun shadow + contact darkening; drawn in
                                       the game's shadow layer.
  tiles/<theme>/decal_<kind>_<n>.png   walk-over ground cover, shadow baked in
  data/props.gd                        ANCHORS: the pixel of each sprite (and of
                                       each shadow, with the scale it is stored
                                       at) that sits on the tile centre; SUN:
                                       the shadow direction the game must use
                                       for its own (character) shadows to match

Sizes are real: Poly Haven models are in metres and are used at scale 1 unless
a part says otherwise (kegs are wine barrels at 0.6-0.8, since a full barrique
is as wide as two people at this camera angle). Small things stay small; the
richness comes from clustering many of them.
"""
import json
import math
import os
import random
import shutil
import sys
import tempfile
import urllib.request

import bpy
import numpy as np
from mathutils import Matrix, Vector
from PIL import Image
import render_device

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
CACHE = os.path.join(HERE, ".cache", "ph_models")
DATA = os.path.join(ROOT, "data", "props.gd")
HEADERS = {"User-Agent": "game-asset-fetch/1.0"}   # Poly Haven refuses default library agents
ELEV = math.asin(64 / 96)
PX_PER_M = 88 / (1.83 * math.cos(ELEV))
SCALE = 1.5     # stored scale of the plaza's stalls and props (owner, after Gate 12b; as T84's houses)

# The sun. Compass direction as in the character/building renders (light comes
# from the viewer's upper left, so shadows fall to the right and away), 45
# degrees up so a shadow is as long as its object is tall.
SUN_AZ = math.degrees(math.atan2(0.7026, 0.479))    # light travels this way: degrees from +Y (into the screen) towards +X
SUN_EL = 45.0
K_SUN = 0.8             # darkness of a full sun shadow (1 = black) in the shadow sprite
K_AO = 0.8              # darkness of full contact occlusion
SOFT = 0.3              # T187: how much of the contact darkening fades in from nothing (render_passes)
DECAL_SHADOW = 0.5      # how dark the shadow baked into a decal is (the game's shadow layer has its own opacity)
GROUND_RGB = (0.26, 0.24, 0.18)     # bounce colour of the unseen ground under the models


def sun_direction():
    az, el = math.radians(SUN_AZ), math.radians(SUN_EL)
    return Vector((math.sin(az) * math.cos(el), math.cos(az) * math.cos(el), -math.sin(el)))


def game_sun():
    """Screen offset of a shadow per pixel of sprite height (x right, y down)."""
    az, el = math.radians(SUN_AZ), math.radians(SUN_EL)
    k = 1.0 / (math.tan(el) * math.cos(ELEV))
    return (math.sin(az) * k, -math.cos(az) * math.sin(ELEV) * k)


def P(asset, x=0.0, y=0.0, yaw=0.0, s=1.0, fit=None, on=False, keep_origin=False, sink=None):
    """One model of a variant: at (x, y) metres (x right, y away from the camera),
    turned yaw degrees, scaled s (or to fit: largest horizontal size in metres).
    on: stands on the previous part. keep_origin: the model's own origin goes on
    the spot (trees: trunk) instead of the middle of its bounding box. sink: stood
    that many metres into the ground, and nothing of it drawn under the ground (T187)."""
    return {"asset": asset, "x": x, "y": y, "yaw": yaw, "s": s, "fit": fit, "on": on, "keep": keep_origin, "sink": sink}


def scatter(assets, n, radius, seed, s=(0.8, 1.2), squash=0.75):
    """n models picked in turn from assets, scattered within radius metres."""
    rng = random.Random(seed)
    out = []
    for i in range(n):
        r, a = radius * math.sqrt(rng.random()), rng.uniform(0, math.tau)
        out.append(P(assets[i % len(assets)], r * math.cos(a), r * math.sin(a) * squash,
                     rng.uniform(0, 360), rng.uniform(*s)))
    return out


def rows(assets, n_rows, per_row, gap, step, seed, s=(0.8, 1.2)):
    """T103: models in crop rows along grid x (world (1, -1)/sqrt 2), n_rows gap metres apart, per_row step apart,
    jittered, the ends ragged, so a patch reads as a piece of a sown field."""
    rng = random.Random(seed)
    gx, gy = (0.7071, -0.7071), (-0.7071, -0.7071)
    out = []
    for r in range(n_rows):
        v = (r - (n_rows - 1) / 2) * gap
        k0 = rng.randint(0, 1)
        for k in range(k0, per_row - rng.randint(0, 1)):
            u = (k - (per_row - 1) / 2) * step + rng.uniform(-0.03, 0.03)
            vv = v + rng.uniform(-0.02, 0.02)
            out.append(P(assets[(r + k) % len(assets)], u * gx[0] + vv * gy[0], u * gx[1] + vv * gy[1],
                         rng.uniform(0, 360), rng.uniform(*s)))
    return out


KEG = "wine_barrel_01"
G1, G2 = "grass_medium_01:grass_medium_01_", "grass_medium_02:grass_medium_02_"

# kind -> {"theme", "type": "prop" | "decal", "variants": [[P(...), ...], ...],
#          optional "canvas": (width, height, ground x, ground y) of the render in px
#          (default CANVAS; big things need room, and their shadow falls to the right),
#          "shadow_res" (0.5 = store the shadow at half size), "samples",
#          "scale" (SCALE: rendered at that many times the pixels and drawn at 1/scale, so it
#          lands 1:1 on the phone; its anchor is [x, y, scale]; the shadow stays 1x)}
CANVAS = (384, 384, 192, 238)
DUNGEON_TINT = {"warrens": (1.08, 0.88, 0.68), "hollow": (0.7, 0.8, 0.78)}   # T136: shared clutter in each dungeon's stone
TREE_CANVAS = (1280, 1024, 420, 730)
SPRITES = {
    # ---- solid clutter: each variant fits on one tile (about 1 m)
    "barrel": {"theme": "saltmere", "type": "prop", "scale": SCALE, "variants": [
        [P(KEG, 0, 0, 20, 0.72)],
        [P(KEG, -0.22, 0.12, 70, 0.75), P(KEG, 0.26, -0.1, 10, 0.6), P("wooden_bucket_01", -0.05, -0.38, 30, 0.9)],
        [P(KEG, 0.0, 0.1, 40, 0.8), P("wooden_bucket_01", 0.36, -0.22, 0)],
    ]},
    "crates": {"theme": "saltmere", "type": "prop", "scale": SCALE, "variants": [
        # crate_01 is long in x, crate_02 long in y: turned so a long side faces the camera
        [P("wooden_crate_01", 0, 0.08, -25), P("wicker_basket_01", 0.12, -0.34, 60)],
        [P("wooden_crate_02", 0, 0, 70, 0.75), P("wooden_crate_01", 0.0, 0.0, -30, 0.7, on=True)],
        [P("wooden_crate_01", -0.1, 0.24, -65, 0.9), P("wooden_crate_01", 0.16, -0.18, -20, 0.75), P("wooden_bucket_01", -0.36, -0.2, 0, 0.9)],
    ]},
    "goods": {"theme": "saltmere", "type": "prop", "scale": SCALE, "variants": [
        [P(KEG, -0.26, 0.2, 0, 0.7), P("wooden_crate_01", 0.22, 0.12, -30, 0.85), P("ceramic_pot", -0.02, -0.34, 10, 0.6), P("planter_pot_clay", 0.38, -0.26, 80)],
        [P("wicker_basket_02", -0.28, -0.05, 20, 1.5), P("wicker_basket_01", 0.18, -0.3, 50), P(KEG, 0.16, 0.24, 0, 0.62), P("wooden_bucket_02", -0.2, 0.3, 0, 0.7)],
        [P("ceramic_pot", -0.22, 0.14, 0, 0.75), P("ceramic_pot", 0.2, 0.12, 40, 0.6), P("planter_pot_clay", -0.02, -0.28, 0), P("planter_pot_clay", 0.3, -0.24, 0, 0.8), P("brass_pot_01", -0.36, -0.2, 0, 0.9)],
    ]},
    # ---- market stalls: three tiles long. "3x1" runs along grid x (front to the
    # lower left), "1x3" along grid y (front to the lower right).
    "stall3x1": {"theme": "saltmere", "type": "prop", "canvas": (640, 640, 320, 396), "scale": SCALE, "variants": [
        [("@stall", -45, "fruit")], [("@stall", -45, "wares")]]},
    "stall1x3": {"theme": "saltmere", "type": "prop", "canvas": (640, 640, 320, 396), "scale": SCALE, "variants": [
        [("@stall", 45, "fruit")], [("@stall", 45, "wares")]]},
    "well": {"theme": "saltmere", "type": "prop", "canvas": (512, 512, 220, 330), "scale": SCALE, "variants": [[("@well",)]]},
    "lamppost": {"theme": "saltmere", "type": "prop", "canvas": (512, 512, 200, 380), "scale": SCALE, "variants": [[("@lamppost",)]]},
    # T87: things round the houses, one tile each, at 1.5x like the other plaza props
    "woodpile": {"theme": "saltmere", "type": "prop", "scale": SCALE, "variants": [[("@woodpile", -45)]]},
    "handcart": {"theme": "saltmere", "type": "prop", "scale": SCALE, "variants": [[("@handcart", -45)]]},
    # T116: a millstone leaning on a chock in the mill's yard, in the well's stone; at 1x (the province's props)
    "millstone": {"theme": "saltmere", "type": "prop", "canvas": (256, 256, 112, 170), "variants": [[("@millstone", 20)]]},
    # T129b: the barracks' yard: two pells, the weapons rack (its front to +y, against the hall's long wall), the trough
    "pell": {"theme": "saltmere", "type": "prop", "scale": SCALE, "variants": [[("@pell", 0)], [("@pell", 1)]]},
    "armsrack": {"theme": "saltmere", "type": "prop", "scale": SCALE, "variants": [[("@armsrack", -45)]]},
    "trough": {"theme": "saltmere", "type": "prop", "scale": SCALE, "variants": [
        [("@trough", 45), P("wooden_bucket_01", 0.1, -0.74, 30)]]},
    "hurdle_x": {"theme": "saltmere", "type": "prop", "scale": SCALE, "variants": [[("@hurdle", -45)]]},
    "hurdle_y": {"theme": "saltmere", "type": "prop", "scale": SCALE, "variants": [[("@hurdle", 45)]]},
    "bench": {"theme": "saltmere", "type": "prop", "scale": SCALE, "variants": [[("@bench", -45)]]},
    # T93: the harbour's boats, real size, one tile each (the sprite overhangs its neighbours like a tree)
    "rowboat": {"theme": "saltmere", "type": "prop", "canvas": (800, 640, 400, 400), "scale": SCALE, "half": True, "variants": [[("@rowboat", -45)], [("@rowboat", 0)]]},
    "rowboat_y": {"theme": "saltmere", "type": "prop", "canvas": (800, 640, 400, 400), "scale": SCALE, "half": True, "variants": [[("@rowboat", 45)]]},   # T100c: along y, across the island jetty
    "fishing_boat": {"theme": "saltmere", "type": "prop", "canvas": (1280, 1000, 600, 640), "scale": SCALE, "half": True,
                     "variants": [[("@fishing_boat", 0)], [("@fishing_boat", 180)]]},      # T189: two boats, two looks (180: her bow the other way)
    # T104: the farm's ricks and scarecrows (1.5x like the things round the houses) and the wrecks' ship (1x: two of them,
    # out on the south shore's sand, and big), built in code from photographs in place of gen_props.py's drawings
    "haystack": {"theme": "saltmere", "type": "prop", "canvas": (576, 480, 230, 330), "scale": SCALE, "variants": [
        [("@haystack", 0)], [("@haystack", 1)]]},
    "scarecrow": {"theme": "saltmere", "type": "prop", "canvas": (384, 384, 160, 300), "scale": SCALE, "variants": [[("@scarecrow",)]]},
    "ship": {"theme": "saltmere", "type": "prop", "canvas": (1760, 1100, 560, 760), "variants": [[("@ship", -30, -14)]]},
    "stump": {"theme": "saltmere", "type": "prop", "variants": [
        [P("tree_stump_01", fit=0.9)], [P("tree_stump_02", yaw=90, fit=0.9)]]},
    "rocks": {"theme": "saltmere", "type": "prop", "variants": [
        [P("rock_moss_set_02:rock_moss_set_02_rock08", fit=1.05)],
        [P("rock_moss_set_02:rock_moss_set_02_rock10", yaw=60, fit=1.2)],
        [P("rock_moss_set_01:rock_moss_set_01_rock03", fit=1.1), P("rock_moss_set_02:rock_moss_set_02_rock07", 0.5, -0.32, 30, fit=0.5)]]},

    # ---- inn furniture (T23), real size. "table1x2" runs along grid y, "bed2x1" along grid x;
    # models are assumed long along their own x and facing -y.
    "table1x2": {"theme": "saltmere", "type": "prop", "canvas": (512, 512, 256, 300), "variants": [
        [("@table",)]]},
    "bench1x2": {"theme": "saltmere", "type": "prop", "canvas": (512, 512, 256, 300), "variants": [
        [("@settle",)]]},
    "bed2x1": {"theme": "saltmere", "type": "prop", "canvas": (512, 512, 256, 300), "variants": [
        [("@bed",)]]},
    "shelf": {"theme": "saltmere", "type": "prop", "canvas": (512, 512, 256, 340), "variants": [
        [("@shelf",)]]},
    # ---- inn furnishing kit (T24), real size. Structures: "hearth1x2" and "counter1x2" run along
    # grid y (front to the lower right), "counter2x1" along grid x (front to the lower left).
    "hearth1x2": {"theme": "saltmere", "type": "prop", "canvas": (512, 512, 256, 340), "variants": [[("@hearth",)]]},
    # the Tarred Gull as a tavern (owner request, 2026-11-20): an inglenook for a big fire, and the bar
    # with tankards and bottles on it
    "hearth1x3": {"theme": "saltmere", "type": "prop", "canvas": (512, 512, 256, 340), "variants": [[("@hearth", True)]]},
    "bar2x1": {"theme": "saltmere", "type": "prop", "canvas": (640, 512, 320, 330), "variants": [[("@counter", -45, True)]]},
    "bar1x2": {"theme": "saltmere", "type": "prop", "canvas": (640, 512, 320, 330), "variants": [[("@counter", 45, True)]]},
    "counter2x1": {"theme": "saltmere", "type": "prop", "canvas": (640, 512, 320, 330), "variants": [[("@counter", -45)]]},
    "counter1x2": {"theme": "saltmere", "type": "prop", "canvas": (640, 512, 320, 330), "variants": [[("@counter", 45)]]},
    # the Tarred Gull's upright piano (owner request, 2026-11-20): runs along grid y like the hearth
    "piano1x2": {"theme": "saltmere", "type": "prop", "canvas": (512, 512, 256, 340), "variants": [[("@piano",)]]},
    "stool": {"theme": "saltmere", "type": "prop", "variants": [[P("wooden_stool_01", yaw=30)]]},
    "chair": {"theme": "saltmere", "type": "prop", "variants": [[("@chair",)]]},
    "chest": {"theme": "saltmere", "type": "prop", "variants": [[P("treasure_chest", yaw=0, fit=0.9)]]},
    "rack": {"theme": "saltmere", "type": "prop", "canvas": (512, 512, 256, 330), "variants": [[("@rack",)]]},
    "wallshelf": {"theme": "saltmere", "type": "prop", "canvas": (512, 512, 256, 340), "variants": [
        [("@wallshelf",)]]},
    "rug": {"theme": "saltmere", "type": "decal", "canvas": (512, 384, 256, 192), "variants": [[("@rug",)]]},
    # ---- T100b: the lighthouse's interior. Its stair winds up round a central stone column (a 3x3 structure in the
    # storey room), the lamp and its lens stand in the middle of the light room, the hatch is where the stair comes up
    "lhstair3x3": {"theme": "saltmere", "type": "prop", "canvas": (768, 640, 384, 430), "variants": [[("@lhstair",)]]},
    "lens": {"theme": "saltmere", "type": "prop", "canvas": (512, 512, 256, 400), "variants": [[("@lens",)]]},
    "hatch": {"theme": "saltmere", "type": "decal", "canvas": (512, 384, 256, 192), "variants": [[("@hatch",)]]},
    # ---- trees at life size (6-8 m): the trunk stands on the tile, the crown spreads over its neighbours
    "tree": {"theme": "saltmere", "type": "prop", "canvas": TREE_CANVAS, "shadow_res": 0.5, "samples": 24, "variants": [
        [P("tree_small_02", s=1.5, keep_origin=True)],
        # T187: these two are scanned with a slab of their own ground: sunk to its top, roots and grass over the join
        [P("island_tree_01", s=1.3, keep_origin=True, sink=0.085), ("@treefoot", 1, 0.46, 0.44, (0.5, 0.47, 0.43))],
        [P("island_tree_02", s=1.7, keep_origin=True, sink=0.11), ("@treefoot", 2, 0.4, 0.4, (0.5, 0.42, 0.33))],
        [P("tree_small_02", yaw=140, s=1.25, keep_origin=True)],
    ]},
    "pine": {"theme": "saltmere", "type": "prop", "canvas": TREE_CANVAS, "shadow_res": 0.5, "samples": 24, "variants": [
        [P("fir_sapling_medium:fir_sapling_medium_a", s=0.85, keep_origin=True, sink=0.25)],
        [P("fir_sapling_medium:fir_sapling_medium_b", s=0.9, keep_origin=True, sink=0.0)],
        [P("fir_sapling_medium:fir_sapling_medium_c", keep_origin=True, sink=0.0)],
        [P("pine_sapling_medium:pine_sapling_medium_c", keep_origin=True, sink=0.3)],
    ]},
    "bush": {"theme": "saltmere", "type": "prop", "canvas": (640, 512, 240, 340), "variants": [
        [P("searsia_lucida:searsia_lucida_b", keep_origin=True)],
        [P("searsia_lucida:searsia_lucida_c", keep_origin=True)],
        [P("searsia_lucida:searsia_lucida_d", -0.2, 0.1, keep_origin=True), P("searsia_lucida:searsia_lucida_f", 0.5, -0.25, 80, keep_origin=True)],
        [P("searsia_lucida:searsia_lucida_e", 0.1, 0.1, keep_origin=True), P("searsia_lucida:searsia_lucida_f", -0.45, -0.2, 200, keep_origin=True), P("searsia_lucida:searsia_lucida_f", 0.5, -0.3, 90, 0.8, keep_origin=True)],
    ]},

    # ---- ground cover you walk over: real-size plants, many to a patch
    "grass": {"theme": "saltmere", "type": "decal", "variants": [
        scatter([G2 + "d", G2 + "c", G1 + "large_a", G1 + "mid_a", G2 + "e"], 11, 0.5, 1),
        scatter([G2 + "e", G1 + "mid_b", G1 + "large_b", G2 + "c"], 8, 0.42, 2),
        scatter([G1 + "large_c", G2 + "b", G1 + "small_a", G2 + "d"], 13, 0.55, 3),
        scatter([G2 + "c", G1 + "mid_c", G2 + "b"], 5, 0.3, 11),
    ]},
    "fern": {"theme": "saltmere", "type": "decal", "variants": [
        [P("fern_02:fern_02_a", -0.15, 0.1), P("fern_02:fern_02_d", 0.28, -0.12, 40), P(G2 + "d", 0.05, -0.3, 0)],
        [P("fern_02:fern_02_c", 0, 0, 90, 0.62), P("fern_02:fern_02_a", 0.36, 0.14, 200, 0.8)],
        [P("fern_02:fern_02_b", 0, 0, 0, 0.6), P(G1 + "large_a", -0.3, -0.18), P(G1 + "mid_a", 0.3, -0.2)]]},
    "weeds": {"theme": "saltmere", "type": "decal", "variants": [
        scatter(["dandelion_01:dandelion_01_a", "dandelion_01:dandelion_01_b", G2 + "b", "dandelion_01:dandelion_01_c"], 6, 0.36, 4),
        scatter(["celandine_01:celandine_01_a", "celandine_01:celandine_01_b", "celandine_01:celandine_01_c", G1 + "small_a"], 6, 0.36, 5),
        scatter(["periwinkle_plant:periwinkle_plant_01", "periwinkle_plant:periwinkle_plant_02", "periwinkle_plant:periwinkle_plant_03", G2 + "b"], 6, 0.36, 6),
        scatter(["weed_plant_02:weed_plant_02_a", "weed_plant_02:weed_plant_02_b", "nettle_plant:nettle_plant_tall_a", "nettle_plant:nettle_plant_tall_b"], 6, 0.34, 12),
    ]},
    "stones": {"theme": "saltmere", "type": "decal", "variants": [
        scatter(["stone_01"], 5, 0.3, 7, s=(0.5, 1.7)), scatter(["stone_01"], 3, 0.2, 8, s=(0.6, 1.4)),
        # T187: one big one half sunk with crumbs by it; a loose string of small ones; a pair in the grass
        [P("boulder_01", 0.02, 0.04, 35, fit=0.3, sink=0.05), P("stone_01", 0.24, -0.08, 100, 0.9), P("stone_01", -0.2, -0.12, 10, 0.6), P("stone_01", 0.3, 0.06, 200, 0.45)],
        scatter(["stone_01"], 8, 0.46, 61, s=(0.3, 0.9), squash=0.45),
        [P("boulder_01", -0.1, 0.05, 250, fit=0.24, sink=0.04), P("boulder_01", 0.14, -0.06, 160, fit=0.17, sink=0.03), P(G2 + "b", -0.02, -0.1, 30, 0.8), P(G1 + "small_a", 0.22, 0.05, 0, 0.8)]]},
    "litter": {"theme": "saltmere", "type": "decal", "variants": [
        scatter(["bark_debris_01:bark_debris_01_a", "bark_debris_01:bark_debris_01_b", "stone_01"], 5, 0.3, 9, s=(0.6, 0.9)),
        scatter(["bark_debris_01:bark_debris_01_c", "stone_01", "stone_01"], 4, 0.25, 10, s=(0.5, 0.8))]},

    # ---- T67: the new lands. Dead and burnt trees (the same bare trunks; burnt ones charred), standing
    # stones, a cairn, and the structures: barrow mound and seal shrine (2x2), the ruined watchtower (2x2).
    "deadtree": {"theme": "saltmere", "type": "prop", "canvas": TREE_CANVAS, "shadow_res": 0.5, "samples": 24, "variants": [
        [P("dead_quiver_trunk", keep_origin=True)],
        [P("dead_quiver_trunk", yaw=130, s=0.8, keep_origin=True)],
        [P("dead_quiver_trunk", yaw=250, s=1.2, keep_origin=True)],
    ]},
    "burnt": {"theme": "saltmere", "type": "prop", "canvas": TREE_CANVAS, "shadow_res": 0.5, "samples": 24,
              "tint": (0.16, 0.14, 0.13), "variants": [
        [P("dead_quiver_trunk", yaw=60, s=0.9, keep_origin=True)],
        [P("dead_quiver_trunk", yaw=200, s=0.7, keep_origin=True)],
        [P("dead_quiver_trunk", yaw=300, s=1.1, keep_origin=True)],
    ]},
    "menhir": {"theme": "saltmere", "type": "prop", "canvas": (384, 512, 192, 330), "variants": [
        [("@menhir", 2.2, 0, 3)], [("@menhir", 1.7, 40, 8)], [("@menhir", 2.6, 100, 12)]]},
    "cairn": {"theme": "saltmere", "type": "prop", "variants": [[("@cairn", -45)]]},
    "barrow2x2": {"theme": "saltmere", "type": "prop", "canvas": (640, 512, 320, 330), "variants": [
        [("@barrow", "door", -45)], [("@barrow", "slipped", 45)], [("@barrow", "robbed", 0)]]},     # T187: no two alike (gen_world.py's World.LOOKS)
    "shrine2x2": {"theme": "saltmere", "type": "prop", "canvas": (640, 512, 320, 330), "variants": [[("@shrine", 0)], [("@shrine", 1)]]},
    "tower2x2": {"theme": "saltmere", "type": "prop", "canvas": (1024, 896, 330, 660), "variants": [[("@tower", -45)]]},
    # decals: heather tufts, marsh reeds, burnt twigs, frost on the barrow grass
    "heather": {"theme": "saltmere", "type": "decal", "tint": (1.3, 0.8, 1.05), "variants": [
        scatter(["shrub_sorrel_01:shrub_sorrel_01_a", "wild_rooibos_bush:wild_rooibos_bush_a", G2 + "d"], 4, 0.4, 21, s=(0.75, 1.15)),
        scatter(["shrub_sorrel_01:shrub_sorrel_01_b", G1 + "mid_a", G2 + "c", G2 + "e"], 8, 0.5, 22, s=(0.9, 1.5)),
        scatter([G2 + "c", G1 + "small_a", G2 + "b"], 9, 0.5, 23, s=(1.0, 1.6)),
        # T187: low sprigs apart, turned another way, grass between (the one bush was stamped all over the heath)
        [P("wild_rooibos_bush:wild_rooibos_bush_a", -0.3, 0.12, 205, 0.5), P("shrub_sorrel_01:shrub_sorrel_01_b", 0.02, -0.14, 60, 0.8),
         P("wild_rooibos_bush:wild_rooibos_bush_a", 0.34, 0.06, 95, 0.38), P(G2 + "d", 0.14, 0.2, 40, 0.9), P(G2 + "b", -0.1, -0.24, 0, 0.9)],
        # (the owner, from the art lead's note: a drift's plants looked alike) a low mat, a lone leggy bush, a scatter of seedlings
        [P("wild_rooibos_bush:wild_rooibos_bush_a", -0.2, -0.05, 310, 0.62), P("wild_rooibos_bush:wild_rooibos_bush_a", 0.12, 0.1, 140, 0.5),
         P("wild_rooibos_bush:wild_rooibos_bush_a", 0.34, -0.12, 20, 0.34), P("shrub_sorrel_01:shrub_sorrel_01_a", -0.42, 0.16, 250, 0.6)],
        [P("wild_rooibos_bush:wild_rooibos_bush_a", 0.0, 0.0, 75, 0.95), P(G2 + "c", 0.22, -0.12, 10, 1.0)],
        scatter(["shrub_sorrel_01:shrub_sorrel_01_b", G1 + "small_a", G2 + "b", "wild_rooibos_bush:wild_rooibos_bush_a"], 7, 0.62, 27, s=(0.3, 0.7))]},
    "reeds": {"theme": "saltmere", "type": "decal", "tint": (0.78, 0.74, 0.42), "variants": [
        scatter([G2 + "e", G1 + "large_b", G2 + "d", G1 + "mid_a"], 7, 0.35, 31, s=(1.3, 2.1), squash=0.9),
        scatter([G2 + "d", G2 + "e", G1 + "large_b"], 5, 0.3, 32, s=(1.3, 2.0), squash=0.9),
        scatter([G1 + "large_c", G1 + "large_a", G2 + "d", G2 + "c"], 9, 0.42, 33, s=(1.4, 2.4), squash=0.9)]},
    "twigs": {"theme": "saltmere", "type": "decal", "tint": (0.22, 0.2, 0.19), "variants": [
        [P("dry_branches_medium_01:dry_branches_medium_01_a", yaw=70, s=0.8)],
        [P("bark_debris_01:bark_debris_01_c", -0.1, 0, 30), P("bark_debris_01:bark_debris_01_a", 0.25, -0.1, 110)]]},
    "frost": {"theme": "saltmere", "type": "decal", "tint": (1.6, 1.8, 2.0), "variants": [
        scatter([G2 + "d", G2 + "c", G1 + "mid_a"], 6, 0.45, 41, s=(1.0, 1.6)),
        scatter([G2 + "d", G2 + "e", G1 + "small_a", G2 + "b"], 7, 0.5, 46, s=(0.9, 1.5)),
        scatter([G2 + "c", G2 + "b", G1 + "mid_b"], 5, 0.34, 43, s=(0.8, 1.3)),
        scatter([G2 + "e", G1 + "large_b", G2 + "b"], 4, 0.2, 44, s=(1.1, 1.8)),
        scatter([G2 + "b", G1 + "small_a", G2 + "c"], 9, 0.66, 45, s=(0.6, 1.2))]},
    "branches": {"theme": "saltmere", "type": "decal", "variants": [
        [P("dry_branches_medium_01:dry_branches_medium_01_a", yaw=20)],
        [P("bark_debris_01:bark_debris_01_c", -0.1, 0, 30), P("bark_debris_01:bark_debris_01_a", 0.25, -0.1, 110)],
        # T187: two more sticks at other angles, and bark with a twig
        [P("dry_branches_medium_01:dry_branches_medium_01_b", 0.05, 0.04, 118, 0.95), P("bark_debris_01:bark_debris_01_d", -0.3, -0.12, 60, 0.6)],
        [P("dry_branches_medium_01:dry_branches_medium_01_a", 0, 0, 205, 0.7), P("dry_branches_medium_01:dry_branches_medium_01_c", 0.2, -0.16, 95, 0.8)],
        [P("dry_branches_medium_01:dry_branches_medium_01_c", 0.02, 0.06, -30, 1.0), P("bark_debris_01:bark_debris_01_b", 0.18, -0.14, 165, 0.7)]]},

    # ---- T103: the ground decals that gen_tiles.py painted, rendered (STYLE.md rule 1). Same ids and variant counts,
    # so data/maps.gd is untouched: the farm's crops in rows along grid x (ripe wheat built from the thatch photo's
    # straw, young sprouts from the grass models), the heath's low tufts of a flowering shrub with its pink faded,
    # the grass's wildflowers small and few among the blades.
    "wheat": {"theme": "saltmere", "type": "decal", "tint": (2.1, 1.72, 1.0), "samples": 64, "variants": [
        [("@crop", 31)], [("@crop", 32)]]},
    "sprouts": {"theme": "saltmere", "type": "decal", "tint": (0.95, 1.05, 0.78), "variants": [
        rows([G2 + "b", G1 + "small_a", G2 + "c"], 5, 9, 0.19, 0.11, 51, s=(0.6, 0.8)) + rows([G1 + "small_a", G2 + "c"], 5, 9, 0.19, 0.11, 53, s=(0.5, 0.7)),
        rows([G1 + "small_a", G2 + "b", G1 + "mid_b"], 5, 8, 0.19, 0.12, 52, s=(0.55, 0.75)) + rows([G2 + "b", G2 + "e"], 5, 8, 0.19, 0.12, 54, s=(0.45, 0.6))]},
    "tuft": {"theme": "saltmere", "type": "decal", "tint": (0.84, 0.95, 0.82), "variants": [
        [P("leipoldtia_schultzei:leipoldtia_schultzei_Medium", 0, 0, 0, fit=0.42), P(G2 + "c", 0.2, -0.08, 40, 0.8), P(G2 + "b", -0.18, -0.1, 0, 0.7)],
        [P("leipoldtia_schultzei:leipoldtia_schultzei_Small", 0, 0, 60, fit=0.45), P(G1 + "small_a", -0.2, -0.06, 0, 0.9)],
        [P("leipoldtia_schultzei:leipoldtia_schultzei_Large", -0.04, 0.02, 120, fit=0.5), P(G2 + "d", -0.24, -0.1, 0, 0.6),
         P(G1 + "small_a", 0.24, -0.08, 0, 0.7)],
        # T187: two more, turned, one of them past flowering
        [P("leipoldtia_schultzei:leipoldtia_schultzei_Small", -0.12, 0.05, 200, fit=0.36), P("leipoldtia_schultzei:leipoldtia_schultzei_Medium", 0.2, -0.07, 250, fit=0.3), P(G2 + "b", 0.02, -0.14, 120, 0.8)],
        [P(G2 + "e", -0.05, 0.06, 80, 0.7), P(G1 + "mid_a", 0.16, -0.05, 200, 0.7), P("leipoldtia_schultzei:leipoldtia_schultzei_Small", -0.2, -0.1, 300, fit=0.26), P(G2 + "c", 0.02, -0.12, 10, 0.6)]]},
    "flowers": {"theme": "saltmere", "type": "decal", "variants": [
        [P(G2 + "d", 0.0, 0.08, 0, 0.9), P("flower_heliophila:flower_heliophila_medium", -0.04, 0.02, 0, fit=0.5), P(G2 + "c", 0.2, -0.06, 30, 0.8), P(G1 + "small_a", -0.22, -0.1, 0, 0.8)],
        [P(G2 + "d", 0.04, 0.1, 60, 0.9), P("flower_empodium:flower_empodium_a", 0, 0, 0), P("flower_empodium:flower_empodium_c", 0.16, -0.08, 90), P("flower_empodium:flower_empodium_e", -0.12, -0.1, 200),
         P(G2 + "b", -0.2, 0.06, 0, 0.8), P(G2 + "c", 0.24, 0.04, 0, 0.7)],
        [P(G2 + "e", -0.02, 0.1, 0, 0.9), P("celandine_01:celandine_01_a", 0, 0, 0, 0.9), P("celandine_01:celandine_01_c", 0.2, -0.1, 140, 0.8),
         P(G1 + "small_a", -0.2, -0.08, 0, 0.8)]]},
    # ---- T111: the shore's small things, rendered (they were painted by gen_tiles.py). Same ids and variant counts.
    "pebbles": {"theme": "saltmere", "type": "decal", "tint": (1.4, 1.3, 1.2), "variants": [[("@pebbles", 1)], [("@pebbles", 2)],
        [("@pebbles", 3, 6, 0.24)], [("@pebbles", 4, 14, 0.46, 0.025, 0.065)]]},     # T187: a handful close together, a wide sprinkle of small ones
    "shells": {"theme": "saltmere", "type": "decal", "variants": [[("@shells", 1)], [("@shells", 2)]]},
    "shingle": {"theme": "saltmere", "type": "decal", "tint": (1.7, 1.55, 1.4), "variants": [[("@shingle", 1)], [("@shingle", 2)], [("@shingle", 3)]]},
    "wrack": {"theme": "saltmere", "type": "decal", "variants": [[("@wrack", 1)], [("@wrack", 2)], [("@wrack", 3)], [("@wrack", 4)]]},
    # ---- T107: the Warrens' floor clutter, rendered (gen_tiles.py painted them: an icon, ellipses, a pen stroke)
    "bones": {"theme": ("warrens", "hollow"), "type": "decal", "variants": [[("@bones", 1)], [("@bones", 2)]]},
    "ash": {"theme": "warrens", "type": "decal", "variants": [[("@ash", 1)], [("@ash", 2)]]},
    "crack": {"theme": ("warrens", "hollow"), "type": "decal", "variants": [[("@crack", 1)], [("@crack", 2)], [("@crack", 3)]]},
    # T107b (owner): heaped bones, a solid prop against the walls and filling dead ends (gen_dungeon.py `%`)
    "bonepile": {"theme": ("warrens", "hollow"), "type": "prop", "variants": [[("@bonepile", 1)], [("@bonepile", 2)], [("@bonepile", 3)]]},
    # ---- T136: each floor's clutter (gen_dungeon.py CLUTTER), lit from above, a solid prop's shadow baked in
    "roots": {"theme": ("warrens", "hollow"), "type": "decal", "light": "above", "variants": [[("@roots", 1)], [("@roots", 2)]]},
    "rubble": {"theme": ("warrens", "hollow"), "type": "decal", "light": "above", "tints": DUNGEON_TINT,
               "variants": [[("@rubble", 1)], [("@rubble", 2)], [("@rubble", 3)]]},
    "fallen": {"theme": ("warrens", "hollow"), "type": "prop", "light": "above", "bake": True, "tints": DUNGEON_TINT,
               "variants": [[("@fallen", 1)], [("@fallen", 2)]]},
    "seam": {"theme": "warrens", "type": "glow", "light": "above", "variants": [[("@seam", 1)], [("@seam", 2)], [("@seam", 3)]]},
    "nest": {"theme": "warrens", "type": "prop", "light": "above", "bake": True, "variants": [[("@nest", 1)], [("@nest", 2)]]},
    "slab": {"theme": "hollow", "type": "decal", "light": "above", "variants": [[("@slab", 1)], [("@slab", 2)], [("@slab", 3)]]},
    "urns": {"theme": "hollow", "type": "prop", "light": "above", "bake": True, "variants": [[("@urns", 1)], [("@urns", 2)]]},
    "bier2x1": {"theme": "hollow", "type": "prop", "light": "above", "bake": True, "canvas": (640, 512, 320, 330), "variants": [[("@bier", 1, -45)]]},
    "bier1x2": {"theme": "hollow", "type": "prop", "light": "above", "bake": True, "canvas": (640, 512, 320, 330), "variants": [[("@bier", 1, 45)]]},
    # T144: the Drowned Crypts' coffins, reworked (gen_dungeon.py `K`, a 2x1 or 1x2 structure)
    "coffin2x1": {"theme": "hollow", "type": "prop", "light": "above", "bake": True, "canvas": (640, 512, 320, 330),
                  "variants": [[("@coffin", 1, -45)], [("@coffin", 2, -45)]]},
    "coffin1x2": {"theme": "hollow", "type": "prop", "light": "above", "bake": True, "canvas": (640, 512, 320, 330),
                  "variants": [[("@coffin", 1, 45)], [("@coffin", 2, 45)]]},
    "weed": {"theme": "hollow", "type": "decal", "light": "above", "tint": (0.42, 0.5, 0.36), "variants": [[("@wrack", 1)], [("@wrack", 3)]]},
    "salt": {"theme": "hollow", "type": "decal", "light": "above", "variants": [[("@salt", 1)], [("@salt", 2)]]},
    # T137: the landmark rooms' chest (gen_dungeon.py `C`), Saltmere's CC0 treasure_chest lit from above, its shadow baked in
    "coffer": {"theme": ("warrens", "hollow"), "type": "prop", "light": "above", "bake": True, "tints": DUNGEON_TINT,
               "variants": [[P("treasure_chest", yaw=25, fit=0.9)]]},
    # T145: the opened chest (landmarks.gd shows it once a chest is opened) and the landmark rooms' one-offs
    "coffer_open": {"theme": ("warrens", "hollow"), "type": "prop", "light": "above", "bake": True, "tints": DUNGEON_TINT,
                    "variants": [[("@coffer_open",)]]},
    "digtools": {"theme": "warrens", "type": "prop", "light": "above", "bake": True, "variants": [[("@digtools", 1)]]},
    "smelter": {"theme": "warrens", "type": "prop", "light": "above", "bake": True, "canvas": (512, 448, 256, 300),
                "variants": [[("@smelter", 1)]]},
    "bell": {"theme": "hollow", "type": "prop", "light": "above", "bake": True, "canvas": (512, 448, 256, 300), "variants": [[("@bell", 1)]]},
    "altar2x1": {"theme": "hollow", "type": "prop", "light": "above", "bake": True, "canvas": (640, 512, 320, 330), "variants": [[("@altar", 1, -45)]]},
    "altar1x2": {"theme": "hollow", "type": "prop", "light": "above", "bake": True, "canvas": (640, 512, 320, 330), "variants": [[("@altar", 1, 45)]]},
    # T146: the torches' iron sconce, for the dungeons' wall pieces: _0 on a face looking down-left, _1 down-right
    "sconce": {"theme": ("warrens", "hollow"), "type": "prop", "light": "above", "canvas": (256, 256, 128, 160),
               "variants": [[("@sconce", 1, -45)], [("@sconce", 2, 45)]]},
}


# ------------------------------------------------------------------ models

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


# Leaf cards whose cut-out Poly Haven ships as its own map: the 1k glTF's photo is a JPEG with none, so the card's black
# ground shows round every leaf (the seam sweep, 2026-12-22: the heather's black bushes; T187: the grass's dark blots, every
# other plant and the trees' leaves). asset -> the map's name in the API's list of files. Fetched and linked by cut_out.
CUTOUT = {"wild_rooibos_bush": "Alpha", "grass_medium_01": "Alpha", "grass_medium_02": "Alpha", "fern_02": "Alpha", "dandelion_01": "Alpha",
          "celandine_01": "Alpha", "periwinkle_plant": "opacity", "weed_plant_02": "Alpha", "nettle_plant": "Alpha", "shrub_sorrel_01": "Alpha",
          "flower_heliophila": "Alpha", "flower_empodium": "Alpha", "searsia_lucida": "Alpha", "tree_small_02": "leaves_alpha",
          "island_tree_01": "leaves_alpha", "island_tree_02": "leaves_alpha", "fir_sapling_medium": "twigs_alpha"}
# T187: scans whose own colour is louder than any stone here (the "red pebbles" of the sweep): multiplied by this.
# grass_medium_01's blades are finer than a pixel here, so a clump is one dark cushion: lifted to the turf's own value it is a tussock.
CALM = {"stone_01": (0.66, 0.86, 1.02), "rock_07": (0.8, 0.95, 1.12), "boulder_01": (0.8, 0.95, 1.1), "bark_debris_01": (0.8, 0.88, 0.95),
        "grass_medium_01": (2.0, 1.65, 2.9), "wild_rooibos_bush": (2.0, 1.85, 2.4), "shrub_sorrel_01": (1.5, 1.3, 1.45)}


def cut_out(asset, objs):
    """Links the asset's own alpha map into its leaf materials (those the glTF marks see-through)."""
    path = os.path.join(CACHE, asset, "textures", asset + "_alpha_1k.png")
    if not os.path.exists(path):
        files = json.loads(_get("https://api.polyhaven.com/files/" + asset))
        data = _get(files[CUTOUT[asset]]["1k"]["png"]["url"])
        tmp = "%s.%d" % (path, os.getpid())           # (whole or not there: another render may be fetching it too)
        with open(tmp, "wb") as f:
            f.write(data)
        os.replace(tmp, path)
    img = bpy.data.images.load(path, check_existing=True)
    img.colorspace_settings.name = "Non-Color"
    for m in {s.material for o in objs if o.type == "MESH" for s in o.material_slots if s.material}:
        nt = m.node_tree
        bsdf = nt.nodes.get("Principled BSDF") if nt else None
        if bsdf is None or not bsdf.inputs["Alpha"].links or m.get("cut_out"):
            continue
        tex = nt.nodes.new("ShaderNodeTexImage")
        tex.image = img
        nt.links.new(tex.outputs["Color"], bsdf.inputs["Alpha"])
        m["cut_out"] = True


def bury(m):
    """T187: material m is not there below the ground (world z 0), in every pass: a trunk stood into the turf, a bough that
    hung under it. A step in the shader, so a mesh of a million leaves is not touched."""
    nt = m.node_tree
    bsdf = nt.nodes.get("Principled BSDF") if nt else None
    if bsdf is None or m.get("buried"):
        return
    geo, sep = nt.nodes.new("ShaderNodeNewGeometry"), nt.nodes.new("ShaderNodeSeparateXYZ")
    over, mul = nt.nodes.new("ShaderNodeMath"), nt.nodes.new("ShaderNodeMath")
    over.operation, mul.operation = "GREATER_THAN", "MULTIPLY"
    nt.links.new(geo.outputs["Position"], sep.inputs[0])
    nt.links.new(sep.outputs["Z"], over.inputs[0])
    over.inputs[1].default_value = 0.0
    alpha = bsdf.inputs["Alpha"]
    if alpha.links:
        nt.links.new(alpha.links[0].from_socket, mul.inputs[0])
    else:
        mul.inputs[0].default_value = alpha.default_value
    nt.links.new(over.outputs[0], mul.inputs[1])
    nt.links.new(mul.outputs[0], alpha)
    m["buried"] = True


def new_scene(w, h, gx, gy, scale=1.0):
    """Empty scene with the game's camera, rendering w x h px; the ground point
    (0, 0, 0) lands at pixel (gx, gy). scale: the same view in that many times
    the pixels each way (a stored scale, see SCALE)."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    if os.environ.get("PROPS_THREADS"):          # T187: renders side by side (--work) share the machine's cores
        sc.render.threads_mode, sc.render.threads = "FIXED", int(os.environ["PROPS_THREADS"])
    render_device.use(sc)              # the CPU; every GPU when RENDER_GPU is set (tools/kaggle_render.py)
    sc.cycles.samples = 32
    sc.cycles.use_denoising = True
    sc.render.film_transparent = True
    sc.render.resolution_x, sc.render.resolution_y = round(w * scale), round(h * scale)
    sc.view_settings.view_transform = "Standard"
    world = bpy.data.worlds.new("w")
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.32, 0.32, 0.34, 1)
    world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.6
    sc.world = world
    cam = bpy.data.cameras.new("cam")
    cam.type = "ORTHO"
    big = max(w, h)
    cam.ortho_scale = big / PX_PER_M
    cam.shift_x = (w / 2 - gx) / big
    cam.shift_y = (gy - h / 2) / big
    co = bpy.data.objects.new("cam", cam)
    co.location = Vector((0, -math.cos(ELEV), math.sin(ELEV))) * 60
    co.rotation_euler = (math.pi / 2 - ELEV, 0, 0)
    cam.clip_end = 200
    sc.collection.objects.link(co)
    sc.camera = co
    sun = bpy.data.lights.new("sun", "SUN")
    sun.energy = 3.0
    sun.angle = math.radians(3.0)       # slightly soft shadow edges
    so = bpy.data.objects.new("sun", sun)
    so.rotation_euler = sun_direction().to_track_quat("-Z", "Y").to_euler()
    sc.collection.objects.link(so)
    return sc


def place(asset, x=0.0, y=0.0, yaw=0.0, s=1.0, fit=None, z=0.0, keep=False, sink=None):
    """Imports one model and stands it at (x, y, z) metres, turned yaw degrees.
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
    meshes = [o for o in new if o.type == "MESH"]
    if sum(len(o.data.polygons) for o in meshes) > (3000000 if "tree" in asset or "sapling" in asset else 300000):      # (T187: the life-size trees are 1-1.6 M)
        raise RuntimeError("%s has more than 300,000 polygons: skipped" % asset)
    if not meshes:
        raise RuntimeError("no mesh named %s* in %s" % (pick, asset))
    if asset in CUTOUT:
        cut_out(asset, meshes)
    mats = {sl.material for o in meshes for sl in o.material_slots if sl.material}
    if asset in CALM:
        for m in mats:
            if not m.get("calmed"):
                tint_mat(m, CALM[asset])
                m["calmed"] = True
    if sink is not None:
        z -= sink
        for m in mats:
            bury(m)
    root = bpy.data.objects.new("grp_" + asset, None)
    bpy.context.scene.collection.objects.link(root)
    for o in new:
        if o.parent is None:
            o.parent = root
    bpy.context.view_layer.update()
    pts = [o.matrix_world @ Vector(c) for o in meshes for c in o.bound_box]
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    k = s
    if fit:
        k *= fit / max(hi.x - lo.x, hi.y - lo.y)
    if keep:
        t = meshes[0].matrix_world.translation
        centre = Vector((t.x, t.y, t.z))
    else:
        centre = Vector(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, lo.z))
    for o in new:
        if o.parent is root:
            o.location -= centre
    root.scale = (k, k, k)
    # the iso grid runs at 45 degrees to the camera, so 45 squares a box to the tiles
    root.rotation_euler = (0, 0, math.radians(yaw + 45))
    root.location = Vector((x, y, z))
    bpy.context.view_layer.update()
    return z + (hi.z - centre.z) * k



def tint_mat(m, rgb):
    """T136: multiplies one material's colour by rgb (tint_scene for one)."""
    nt = m.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    inp = bsdf.inputs["Base Color"]
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type, mix.blend_type = "RGBA", "MULTIPLY"
    mix.inputs[0].default_value = 1.0
    mix.inputs[7].default_value = (*rgb, 1)
    if inp.links:
        nt.links.new(inp.links[0].from_socket, mix.inputs[6])
    else:
        mix.inputs[6].default_value = inp.default_value
    nt.links.new(mix.outputs[2], inp)


def tint_scene(rgb):
    """Multiplies every material's colour by rgb (burnt wood, frosted grass, heather) with a Mix node."""
    for m in bpy.data.materials:
        if not m.use_nodes:
            continue
        nt = m.node_tree
        bsdf = nt.nodes.get("Principled BSDF")
        if bsdf is None:
            continue
        inp = bsdf.inputs["Base Color"]
        mix = nt.nodes.new("ShaderNodeMix")
        mix.data_type = "RGBA"
        mix.blend_type = "MULTIPLY"
        mix.clamp_result = False
        mix.inputs[0].default_value = 1.0
        mix.inputs[7].default_value = (*rgb, 1)
        if inp.links:
            src = inp.links[0].from_socket
            nt.links.new(src, mix.inputs[6])
        else:
            mix.inputs[6].default_value = inp.default_value
        nt.links.new(mix.outputs[2], inp)


def overhead(sc):
    """T136: underground there is no sun: a soft light from straight above, as the torches give."""
    so = sc.objects["sun"]
    so.rotation_euler = (0.0, 0.0, 0.0)
    so.data.angle = math.radians(40.0)
    so.data.energy = 2.6


def build(variant):
    top = 0.0
    for part in variant:
        if isinstance(part, tuple):                 # ("@builder", args...)
            BUILDERS[part[0][1:]](*part[1:])
            continue
        top = place(part["asset"], part["x"], part["y"], part["yaw"], part["s"], part["fit"],
                    top if part["on"] else 0.0, part["keep"], part["sink"])


def render_passes(sc, tmp, samples=32, ao_floor=0.06, ground_z=0.0, model_z=None, catcher=None, soft=0.0, shade=1.0, half=False):
    """Renders what is in the scene three times: the models alone (lit with the
    ground's bounce and occlusion, ground unseen), then only their sun shadow on
    the ground, then only their contact darkening (ao_floor: how much of its
    faint outer halo to drop; big things have wide halos). `catcher`: land the
    shadows fall on in the plane's place (T180). shade: the shadow passes' share
    of the samples (T206: a ninth for one kept at a third of its size). half: the shadow passes at half the
    picture's size (T189: a house's shadow is stored at half anyway; they took two thirds of its time). Returns (RGBA image,
    shadow alpha as a float array)."""
    import render_device
    samples = render_device.samples(samples)          # 8 for a draft (RENDER_DRAFT=1)
    objs = [o for o in sc.objects if o.type == "MESH"]
    bpy.ops.mesh.primitive_plane_add(size=120, location=(0, 0, ground_z))       # (T192: a fall's pool lies under its piece's foot)
    ground = bpy.context.active_object
    mat = bpy.data.materials.new("ground")
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (*GROUND_RGB, 1)
    bsdf.inputs["Roughness"].default_value = 1.0
    ground.data.materials.append(mat)
    ground.visible_camera = False
    if model_z is not None:                           # (T180: the mill's works go down to the race: no light under a ground at the yard's height)
        ground.location.z = model_z
    sc.cycles.samples = samples
    path = os.path.join(tmp, "pass.png")
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)
    img = Image.open(path).convert("RGBA").copy()

    ground.location.z = ground_z
    for o in sc.objects:                                 # T189: a light that only fills the picture throws nothing on the ground
        if o.type == "LIGHT" and o.get("model_only"):
            o.hide_render = True
    if catcher is not None:
        ground.hide_render, ground = True, catcher
        catcher.hide_render = False
        objs = [o for o in objs if o is not catcher]
    ground.visible_camera = True
    ground.is_shadow_catcher = True
    for o in objs:
        o.visible_camera = False
        if o.get("model_only"):              # T104b: in the model pass only (the ship's sand, held out at its edge)
            o.hide_render = True
    if half:
        sc.render.resolution_percentage = 50
    background = sc.world.node_tree.nodes["Background"]
    background.inputs["Strength"].default_value = 0.0
    sc.cycles.samples = max(4, int(samples * shade))
    bpy.ops.render.render(write_still=True)
    a_sun = np.asarray(Image.open(path).convert("RGBA"), dtype=np.float32)[..., 3] / 255.0

    bpy.data.objects["sun"].data.energy = 0.0
    background.inputs["Color"].default_value = (1, 1, 1, 1)
    background.inputs["Strength"].default_value = 1.0
    sc.cycles.samples = max(4, int(samples * 2 * shade))
    bpy.ops.render.render(write_still=True)
    a_ao = np.asarray(Image.open(path).convert("RGBA"), dtype=np.float32)[..., 3] / 255.0
    a_ao = np.clip((a_ao - ao_floor) / (1 - ao_floor), 0, 1)     # drop the faint wide halo, firm up the contact
    ease = np.clip(a_ao / soft, 0, 1) if soft else 1.0           # soft: the halo dies away over this much of it: cut dead, it drew
    a_ao = a_ao ** 0.7 * (ease * ease * (3 - 2 * ease))          # a disc's edge round every tree, stone and mound (T187)
    shadow = 1.0 - (1.0 - K_SUN * a_sun) * (1.0 - K_AO * a_ao)
    shadow[shadow < 0.03] = 0.0
    if half:
        sc.render.resolution_percentage = 100
        shadow = np.asarray(Image.fromarray(shadow.astype(np.float32), "F").resize(img.size, Image.BILINEAR))
    return img, shadow


def bbox(mask, w, h, what):
    ys, xs = np.nonzero(mask)
    if len(xs) == 0:
        return None
    x0, x1 = max(0, xs.min() - 1), min(w, xs.max() + 2)
    y0, y1 = max(0, ys.min() - 1), min(h, ys.max() + 2)
    if x0 == 0 or y0 == 0 or x1 == w or y1 == h:
        print("  warning: the %s touches the edge of its %dx%d canvas; give it a bigger \"canvas\"" % (what, w, h))
    return x0, y0, x1, y1


def cut(img, shadow, canvas, together):
    """Crops the model and its shadow to what each uses (together: to one shared
    box, for decals, which are saved as one image). Returns
    (image, its anchor, shadow, its anchor): an anchor is the pixel of the crop
    that sits on the ground point."""
    w, h, gx, gy = canvas
    solid = np.asarray(img)[..., 3] > 8
    lone = shadow > 0                                  # a lone speck with no neighbour (T104: one at the top of the ship's
    near = sum(np.roll(np.roll(lone, i, 0), j, 1) for i in (-1, 0, 1) for j in (-1, 0, 1))   # canvas) is dropped,
    shadow = np.where(lone & (near <= 1), 0, shadow)  # not cropped round
    dark = shadow > 0
    bo = bbox(solid | dark if together else solid, w, h, "sprite")
    if bo is None:
        return None, None, None, None
    bs = bo if together else (bbox(dark, w, h, "shadow") or bo)
    return (img.crop(bo), [int(gx - bo[0]), int(gy - bo[1])],
            shadow[bs[1]:bs[3], bs[0]:bs[2]], [int(gx - bs[0]), int(gy - bs[1])])


def cut_scaled(img, shadow, canvas, s):
    """cut() for a sprite rendered at s times its screen size (new_scene(scale=s)): the
    model is cropped at s x, its anchor recorded as [x, y, s]; the shadow is shrunk back
    to 1 x first, so every shadow sprite keeps one size."""
    w, h, gx, gy = canvas
    shadow = np.asarray(Image.fromarray(shadow.astype(np.float32), "F").resize((w, h), Image.BOX)).copy()
    shadow[shadow < 0.03] = 0.0
    bo = bbox(np.asarray(img)[..., 3] > 8, img.width, img.height, "sprite")
    if bo is None:
        return None, None, None, None
    bs = bbox(shadow > 0, w, h, "shadow") or (int(bo[0] / s), int(bo[1] / s),
                                              math.ceil(bo[2] / s), math.ceil(bo[3] / s))
    return (img.crop(bo), [int(round(gx * s) - bo[0]), int(round(gy * s) - bo[1]), s],
            shadow[bs[1]:bs[3], bs[0]:bs[2]], [int(gx - bs[0]), int(gy - bs[1])])


def save_shadow(shadow, anchor, res, path, anchors, key):
    """Writes a shadow sprite (stored res x its screen size) and records its
    anchor as [x, y, res]: x, y in the stored image's pixels."""
    sh = shadow_image(shadow)
    if res != 1.0:
        sh = sh.resize((max(1, round(sh.width * res)), max(1, round(sh.height * res))), Image.LANCZOS)
    sh.save(path, optimize=True)
    anchors[key] = [round(anchor[0] * res, 1), round(anchor[1] * res, 1), res]


def fade_rim(shadow, px=14):
    """T188: a shade the canvas's edge cut off, faded out over px before it there: on smooth turf even 5% dark ended in a ruled line.
    (A joint's tip touches the edge in a pixel or two: left, or the run's shade would dip at every joint.)"""
    for ax in (0, 1):
        for a in (shadow, np.flip(shadow)):       # (views: each end of the axis in turn)
            line = np.moveaxis(a, ax, 0)
            cut = line[0] > 0.015
            if cut.sum() >= 4 and line.shape[0] > 3 * px:
                near = np.convolve(np.pad(cut.astype(float), px, mode="edge"), np.ones(2 * px + 1) / (2 * px + 1), mode="valid")
                near = np.minimum(near * 2, 1)[None]      # (the uncut part beside it keeps its shade, with no step between)
                ramp = np.linspace(0, 1, px)[:, None]
                line[:px] *= 1 - near * (1 - ramp)
    return shadow


def shadow_image(shadow, k=1.0):
    a = np.clip(shadow * k * 255.0, 0, 255).astype(np.uint8)
    out = np.zeros(a.shape + (4,), dtype=np.uint8)
    out[..., 3] = a
    return Image.fromarray(out, "RGBA")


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
    """T106: the awning's canvas from a photographed weave (Poly Haven's CC0 `hessian_380`, laid at its real size,
    0.27 m a repeat), its stripes dyed into it: faded madder (the fruit stall) or dull indigo (the other) on a
    grey-cream ground, the dye uneven and bled at the stripes' edges, sun-faded toward the ridge, water stains with
    darker rims, mildew specks, grime gathering toward the hem, and the hem frayed (alpha). The image spans the
    roof's 2.84 m across and the canvas (roof and valance) from the ridge (top) to the hem (bottom). Cached."""
    path = os.path.join(CACHE, "awning6_%s.png" % colour)
    if os.path.exists(path):
        return path
    sys.path.insert(0, HERE)
    from polyhaven import photo
    W, H, PX_M = 1024, 640, 1024 / 2.84
    rng = np.random.default_rng(7 if colour == "red" else 11)
    weave = photo("hessian_380")
    k = max(8, round(0.274 * PX_M))
    weave = np.asarray(weave.resize((k, k), Image.LANCZOS), dtype=np.float32) / 255.0
    lum = weave @ np.array([0.3, 0.59, 0.11], dtype=np.float32)
    lum = np.tile(lum, (H // k + 2, W // k + 2))[:H, :W]
    detail = 1.0 + 0.85 * (lum / lum.mean() - 1.0)                 # the weave's light and shade, around 1

    def noise(scale, seed):
        """Smooth value noise, 0..1, features about `scale` px."""
        g = np.random.default_rng(seed).random((H // scale + 3, W // scale + 3)).astype(np.float32)
        im = Image.fromarray((g * 255).astype(np.uint8)).resize(((W // scale + 3) * scale, (H // scale + 3) * scale), Image.BICUBIC)
        return np.asarray(im, dtype=np.float32)[:H, :W] / 255.0

    ys, xs = np.mgrid[0:H, 0:W].astype(np.float32)
    # stripes 1/8 of the width, their edges wandering with the weave and the dye bled out a little
    wob = 3.0 * (noise(40, 1) - 0.5) + 1.5 * (noise(6, 2) - 0.5)
    ph = ((xs + wob) % 256.0) / 256.0
    edge = np.minimum(np.abs(ph - 0.0), np.minimum(np.abs(ph - 0.5), np.abs(ph - 1.0))) * 256.0   # px to a stripe edge
    inside = (ph < 0.5)
    sharp = np.clip(edge / 2.5, 0, 1)
    dye_amt = np.where(inside, 0.5 + 0.5 * sharp, 0.5 - 0.5 * sharp)
    dye_amt = np.maximum(dye_amt, np.where(inside, 0, 0.22 * np.exp(-edge / 5.0)))     # the bleed into the cream
    dye_amt *= 0.72 + 0.28 * noise(70, 3)                                             # uneven dyeing
    dye_amt *= 1.0 - 0.32 * np.clip(1.0 - ys / (0.7 * H), 0, 1) * (0.6 + 0.4 * noise(90, 4))  # sun-faded toward the ridge
    dye = {"red": (122, 62, 50), "blue": (58, 66, 80)}[colour]
    cream = (150, 142, 122)
    rgb = np.empty((H, W, 3), dtype=np.float32)
    for c in range(3):
        rgb[..., c] = cream[c] + (dye[c] - cream[c]) * dye_amt
    rgb *= detail[..., None]
    # the canvas's grain at game size: slubs (thicker threads, a few px long), cm-scale mottling of the fading
    slub = np.ones((H, W), dtype=np.float32)
    for _ in range(3000):
        y0, x0, n, t = int(rng.integers(0, H)), int(rng.integers(0, W)), int(rng.integers(8, 40)), int(rng.integers(1, 3))
        if rng.random() < 0.5:
            slub[y0:y0 + t, x0:x0 + n] *= rng.uniform(0.86, 1.1)
        else:
            slub[y0:y0 + n, x0:x0 + t] *= rng.uniform(0.86, 1.1)
    rgb *= (slub * (1.0 + 0.16 * (noise(7, 12) - 0.5) + 0.12 * (noise(14, 13) - 0.5)))[..., None]
    # water stains: blotches a little darker and browner, a darker tide mark at the rim
    st = noise(110, 5) * 0.75 + noise(22, 6) * 0.25
    blot = np.clip((st - 0.70) / 0.05, 0, 1)
    rim = np.exp(-((st - 0.705) / 0.01) ** 2)
    stain = 1.0 - 0.06 * blot - 0.12 * rim
    rgb *= stain[..., None]
    rgb[..., 2] *= 1.0 - 0.06 * blot
    # two or three large tide-marks where rain stood in the sag: a faint brown fill, a dark ragged rim (art lead)
    for _ in range(int(rng.integers(2, 4))):
        cx, cy, R = rng.uniform(0.1, 0.9) * W, rng.uniform(0.25, 0.75) * H, rng.uniform(60, 130)
        r = np.hypot((xs - cx) / R, (ys - cy) / (R * 0.75)) + 0.22 * (noise(24, int(rng.integers(99))) - 0.5)
        fill = np.clip((1.0 - r) / 0.08, 0, 1)
        ring = np.exp(-((r - 1.0) / 0.035) ** 2)
        rgb *= (1.0 - 0.07 * fill - 0.2 * ring)[..., None]
        rgb[..., 2] *= 1.0 - 0.05 * fill - 0.08 * ring
    # mildew specks and grime: more toward the hem and the roof's low edge
    low = np.clip((ys / H - 0.45) / 0.55, 0, 1) ** 1.5
    speck = (rng.random((H, W)) < 0.004 + 0.02 * low) * rng.uniform(0.6, 0.85, (H, W)).astype(np.float32)
    rgb *= np.where(speck > 0, speck, 1.0)[..., None]
    grime = 1.0 - (0.38 * low + 0.12) * (0.55 + 0.45 * noise(30, 7))
    # the damp band along the roof's low edge and the valance: darker, its top edge ragged, splashed (art lead)
    band = np.clip((ys / H - (0.72 + 0.06 * (noise(20, 14) - 0.5))) / 0.06, 0, 1)
    grime *= 1.0 - band * (0.28 + 0.18 * noise(8, 15))
    grime *= np.where(ys > 0.86 * H, 0.78 - 0.14 * noise(5, 16), 1.0)                 # the valance: rain-splashed, handled
    rgb *= grime[..., None]
    rgb[..., 0] *= 1.0 + 0.04 * low                                # dirt is brown, not grey
    # the frayed hem: the last few px of the valance ragged, loose threads hanging lower here and there
    fray = 8 + 22 * noise(9, 8)[0] ** 2 + (rng.random(W) < 0.08) * rng.uniform(0, 18, W)      # ragged, a few loose threads
    for _ in range(5):                                                               # torn notches
        c, w2 = int(rng.integers(0, W)), int(rng.integers(6, 22))
        fray[max(0, c - w2):c + w2] += rng.uniform(12, 30) * np.hanning(len(fray[max(0, c - w2):c + w2]))
    alpha = np.where(ys < H - fray[None, :], 1.0, 0.0)
    alpha[(ys >= H - fray[None, :] - 3) & (alpha > 0)] *= 0.85
    out = np.dstack([np.clip(rgb, 0, 255), alpha * 255]).astype(np.uint8)
    os.makedirs(CACHE, exist_ok=True)
    Image.fromarray(out, "RGBA").save(path)
    return path


def cloth_sheet(name, nu, nv, at, mat, parent):
    """T106: a sheet of cloth, nu x nv quads; at(s, t) -> ((x, y, z), (u, v)) for s, t in 0..1. Smooth shaded."""
    me = bpy.data.meshes.new(name)
    pts, uvs, faces = [], [], []
    for j in range(nv + 1):
        for i in range(nu + 1):
            p, uv = at(i / nu, j / nv)
            pts.append(p)
            uvs.append(uv)
    for j in range(nv):
        for i in range(nu):
            a = j * (nu + 1) + i
            faces.append((a, a + 1, a + nu + 2, a + nu + 1))
    me.from_pydata(pts, [], faces)
    uv = me.uv_layers.new()
    for l in me.loops:
        uv.data[l.index].uv = uvs[l.vertex_index]
    for f in me.polygons:
        f.use_smooth = True
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    o.data.materials.append(mat)
    o.parent = parent
    return o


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


def build_stall(angle, wares):
    """A roofed market stall, 3 tiles long and 1 deep, at real size: plank table
    (2.3 x 0.8 m), four posts, a striped canvas roof 2.2-2.6 m up, goods on the
    table and stock under it. In its own frame u runs along the table, v to the
    back (v < 0 is where customers stand), z up. The roof stops 0.3 m in front of
    the table: with the game's high camera everything on the table still shows."""
    sys.path.insert(0, HERE)
    from polyhaven import photo
    rng = random.Random(wares)
    photo("weathered_brown_planks")                 # cached diffuse map
    wood = image_mat("wood", os.path.join(HERE, ".cache", "weathered_brown_planks_diff_1k.jpg"))
    cloth = image_mat("cloth", awning_cloth("red" if wares == "fruit" else "blue"), 0.95)
    nt = cloth.node_tree                               # T106: the frayed hem is cut by the canvas's alpha
    nt.links.new(nt.nodes["Image Texture"].outputs["Alpha"], nt.nodes["Principled BSDF"].inputs["Alpha"])
    root = bpy.data.objects.new("stall", None)
    bpy.context.scene.collection.objects.link(root)
    root.rotation_euler = (0, 0, math.radians(angle))
    a = math.radians(angle)
    top = 0.85

    box("top", (0, -0.05, top - 0.025), (2.3, 0.8, 0.05), wood, root)
    for u in (-1.08, 1.08):
        for v in (-0.38, 0.28):
            box("leg", (u, v, (top - 0.05) / 2), (0.07, 0.07, top - 0.05), wood, root)
        box("rail", (u, -0.05, 0.2), (0.05, 0.66, 0.06), wood, root)
    box("rail", (0, 0.28, 0.2), (2.16, 0.05, 0.06), wood, root)
    for u in (-1.25, 1.25):
        box("post", (u, 0.62, 2.55 / 2), (0.09, 0.09, 2.55), wood, root)
        box("post", (u, -0.58, 2.2 / 2), (0.09, 0.09, 2.2), wood, root)
    box("beam", (0, 0.62, 2.55), (2.68, 0.08, 0.1), wood, root)
    box("beam", (0, -0.58, 2.2), (2.68, 0.08, 0.1), wood, root)
    # T106: the canvas sags between the beams (most in the middle, where no post holds it), droops past them, and
    # the valance hangs from the front edge in loose waves; the same corners and UVs as before.
    ridge = random.Random(wares + "cloth")
    ripple = [ridge.uniform(0, math.tau) for _ in range(3)]
    t0, t1 = 0.18 / 1.52, 1.38 / 1.52                 # the back and front beams' lines on the roof

    def roof_at(s, t):
        x, y, z = -1.42 + 2.84 * s, 0.8 - 1.52 * t, 2.675 - 0.44 * t      # 1.5 cm over the beams: none shows through
        if t0 < t < t1:
            z -= 0.065 * math.sin(math.pi * (t - t0) / (t1 - t0)) * (0.55 + 0.45 * math.sin(math.pi * s))
        z -= 0.035 * (max(0.0, t - t1) / (1 - t1)) ** 2 + 0.02 * (max(0.0, t0 - t) / t0) ** 2
        z += 0.006 * math.sin(math.tau * 6 * s + ripple[0]) * math.sin(math.pi * t)
        z += 0.007 * math.sin(math.tau * (15 * s + 2 * t) + ripple[2]) * math.sin(math.pi * t) ** 2   # creases where it was folded
        return (x, y, z), (s, 1.0 - 0.86 * t)

    def valance_at(s, t):
        (x, y, z), _ = roof_at(s, 1.0)
        wave = 0.5 + 0.5 * math.sin(math.tau * 5 * s + ripple[1])
        dip = 0.025 * abs(math.sin(math.pi * 4 * s + ripple[2]))                      # hanging in loops between ties
        return (x, y - 0.006 - 0.02 * t * wave, z - 0.18 * t - dip * t), (s, 0.14 * (1 - t))

    cloth_sheet("roof", 96, 24, roof_at, cloth, root)
    cloth_sheet("valance", 48, 4, valance_at, cloth, root)
    bpy.context.view_layer.update()

    def put(asset, u, v, z=top, yaw=0.0, k=1.0):
        x = u * math.cos(a) - v * math.sin(a)
        y = u * math.sin(a) + v * math.cos(a)
        return place(asset, x, y, angle + yaw - 45, k, None, z)

    def heap(asset, u, v, z, radius, n, k=1.4):
        # fruit is drawn 1.4x so a heap still reads as fruit on a phone
        for i in range(n):
            r, t = radius * math.sqrt(rng.random()), rng.uniform(0, math.tau)
            put(asset, u + r * math.cos(t), v + r * math.sin(t) * 0.75,
                z + 0.05 * (1 - r / radius) + rng.uniform(0, 0.02), rng.uniform(0, 360), k * rng.uniform(0.9, 1.1))

    if wares == "fruit":
        t = put("wicker_basket_01", -0.86, -0.22, yaw=10)
        heap("food_apple_01", -0.86, -0.22, t - 0.06, 0.14, 14)
        t = put("wicker_basket_01", -0.4, -0.24, yaw=-15)
        heap("food_pomegranate_01", -0.4, -0.24, t - 0.06, 0.13, 8)
        t = put("wooden_bowl_01", 0.04, -0.24, k=1.15)
        heap("food_lime_01", 0.04, -0.24, t - 0.05, 0.11, 14)
        t = put("wicker_basket_02:wicker_basket_02_base", 0.46, -0.24, k=1.5)
        heap("lemon", 0.46, -0.24, t - 0.08, 0.1, 10)
        t = put("wooden_crate_01", -0.6, 0.12, yaw=0, k=0.7)
        heap("yellow_onion", -0.6, 0.12, t - 0.1, 0.16, 14)
        t = put("brass_pot_02", 0.02, 0.1, k=1.2)
        heap("sweet_potato", 0.02, 0.1, t - 0.05, 0.1, 8)
        t = put("wooden_cutting_board", 0.86, -0.22, yaw=20)
        heap("hamburger_buns:hamburger_buns_01", 0.86, -0.22, t, 0.12, 5, 1.2)
        put("croissant", 0.84, 0.02, yaw=40, k=1.2)
        put("croissant", 0.98, 0.08, yaw=100, k=1.2)
        for i, name in enumerate(["bordeaux", "burgundy", "alsace"]):
            put("wine_bottles_01:wine_bottles_01_" + name, 0.42 + 0.1 * i, 0.14)
        put(KEG, -0.68, -0.08, 0.0, 20, 0.58)
        put("wooden_crate_02", 0.2, -0.06, 0.0, 90, 0.6)
        put("wooden_bucket_01", 0.84, -0.1, 0.0, 0, 0.9)
    else:
        for u, k in [(-0.92, 1.0), (-0.66, 0.85), (-0.44, 1.0)]:
            put("planter_pot_clay", u, -0.24, k=k)
        put("brass_pot_01", -0.1, -0.22)
        put("brass_pot_02", 0.24, -0.24, k=1.1)
        put("brass_vase_01", 0.5, -0.24)
        put("brass_vase_02", 0.66, -0.2)
        put("brass_candleholders", 0.9, -0.2, yaw=30)
        put("ceramic_pot", -0.74, 0.12, yaw=20, k=0.62)
        put("ceramic_pot", -0.28, 0.14, yaw=70, k=0.5)
        t = put("wooden_bowl_01", 0.1, 0.1)
        put("wooden_bowl_01", 0.1, 0.1, t - 0.06, 30, 0.9)
        put("vintage_oil_lamp", 0.42, 0.12)
        put("wooden_lantern_01", 0.72, 0.12, yaw=20)
        for i in range(3):
            put("brass_goblets:brass_goblet_0%d" % (i + 1), 0.98 + 0.02 * i, -0.3 + 0.16 * i)
        put("treasure_chest", -0.5, -0.06, 0.0, 0, 0.72)
        put(KEG, 0.3, -0.06, 0.0, 0, 0.58)
        put("wooden_bucket_02", 0.86, -0.08, 0.0, 0, 0.6)
    # a lantern hanging under the front beam
    put("wooden_lantern_01", 1.02, -0.58, 1.74, 15)


def photo_mat(name, asset, rough=0.9):
    """Material from a CC0 Poly Haven photo texture (cached by tools/polyhaven.py)."""
    sys.path.insert(0, HERE)
    from polyhaven import photo
    photo(asset)
    return image_mat(name, os.path.join(HERE, ".cache", "%s_diff_1k.jpg" % asset), rough)


def build_well():
    """The town well at real size: a waist-high stone ring 1.5 m across, two
    posts carrying a small shingled roof, a windlass with rope and bucket."""
    # the same weathered grey stone as the town wall
    stone = image_mat("stone", os.path.join(ROOT, "tiles", "saltmere", "stone_side.png"), 0.95)
    wood = photo_mat("wood", "weathered_brown_planks", 0.85)
    slate = photo_mat("slate", "grey_roof_tiles", 0.8)
    dark = bpy.data.materials.new("water")
    dark.use_nodes = True
    dark.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.01, 0.015, 0.02, 1)
    dark.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.15
    root = bpy.data.objects.new("well", None)
    bpy.context.scene.collection.objects.link(root)
    root.rotation_euler = (0, 0, math.radians(45))      # posts along a grid axis
    n, ro, ri, h = 28, 0.74, 0.5, 0.78
    verts, faces, uvs = [], [], {}
    for i in range(n + 1):
        a = i / n * math.tau
        c, sn = math.cos(a), math.sin(a)
        verts += [(ro * c, ro * sn, 0), (ro * c, ro * sn, h), (ri * c, ri * sn, h), (ri * c, ri * sn, 0.2)]
        u = i / n * 5.0
        for k, v in enumerate([0.0, 0.8, 1.0, 1.6]):
            uvs[len(verts) - 4 + k] = (u, v)
    for i in range(n):
        b = i * 4
        for k in range(3):                               # outer wall, rim, inner wall
            faces.append((b + k, b + 4 + k, b + 5 + k, b + 1 + k))
    me = bpy.data.meshes.new("ring")
    me.from_pydata(verts, [], faces)
    layer = me.uv_layers.new()
    for i, l in enumerate(me.loops):
        layer.data[i].uv = uvs[l.vertex_index]
    ring = bpy.data.objects.new("ring", me)
    bpy.context.scene.collection.objects.link(ring)
    ring.data.materials.append(stone)
    ring.parent = root
    bpy.ops.mesh.primitive_circle_add(vertices=n, radius=ri + 0.01, fill_type="NGON", location=(0, 0, 0.22))
    water = bpy.context.active_object
    water.data.materials.append(dark)
    water.parent = root
    for x in (-0.62, 0.62):
        box("post", (x, 0, 1.15), (0.1, 0.1, 2.3), wood, root)
    box("tie", (0, 0, 2.3), (1.5, 0.08, 0.08), wood, root)
    for sgn in (-1, 1):                                  # two roof slopes and their gable ends
        quad("roof", [(-0.95, 0, 2.78), (0.95, 0, 2.78), (0.95, sgn * 0.62, 2.28), (-0.95, sgn * 0.62, 2.28)],
             [(0, 1), (1.6, 1), (1.6, 0), (0, 0)], slate, root)
    for x in (-0.9, 0.9):
        me = bpy.data.meshes.new("gable")
        me.from_pydata([(x, -0.56, 2.3), (x, 0.56, 2.3), (x, 0, 2.74)], [], [(0, 1, 2)])
        g = bpy.data.objects.new("gable", me)
        bpy.context.scene.collection.objects.link(g)
        g.data.materials.append(wood)
        g.parent = root
    bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.055, depth=1.5, location=(0, 0, 1.55), rotation=(0, math.pi / 2, 0))
    axle = bpy.context.active_object
    axle.data.materials.append(wood)
    axle.parent = root
    box("crank", (0.8, 0, 1.45), (0.04, 0.04, 0.28), wood, root)
    bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=0.012, depth=0.62, location=(0.12, 0, 1.24))
    rope = bpy.context.active_object
    rope.data.materials.append(wood)
    rope.parent = root
    bpy.context.view_layer.update()
    # the bucket hangs on the rope over the shaft; a second one stands by the wall
    c45, s45 = math.cos(math.radians(45)), math.sin(math.radians(45))
    place("wooden_bucket_01", 0.12 * c45, 0.12 * s45, 20, 0.9, None, 0.62)
    place("wooden_bucket_01", -0.55, -0.72, 70, 0.9)


def flat_mat(name, rgb, rough=0.8, glow=None):
    """Plain colour (linear rgb), optionally with a faint ember glow."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Roughness"].default_value = rough
    if glow:
        b.inputs["Emission Color"].default_value = (*glow, 1)
        b.inputs["Emission Strength"].default_value = 0.25
    return m


def lo_box(name, x0, x1, y0, y1, z0, z1, mat, parent):
    return box(name, ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), (x1 - x0, y1 - y0, z1 - z0), mat, parent)


def plank_mat():
    """The weathered plank photo the stalls and the well use (T87: the houses' village look)."""
    sys.path.insert(0, HERE)
    from polyhaven import photo
    photo("weathered_brown_planks")
    return image_mat("wood", os.path.join(HERE, ".cache", "weathered_brown_planks_diff_1k.jpg"), 0.85)


def cyl(name, centre, radius, depth, mat, parent, rot=(0, 0, 0), verts=8):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=radius, depth=depth, location=centre, rotation=rot)
    o = bpy.context.active_object
    o.name = name
    o.data.materials.append(mat)
    o.parent = parent
    return o


def prop_root(name, angle):
    root = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(root)
    root.rotation_euler = (0, 0, math.radians(angle))
    return root


def build_millstone(angle):
    """T116: a worn millstone 1.2 m across and 0.3 m thick, stood on edge and leaning back on a timber chock, its grinding
    face to the camera: a square eye, the furrows (harps) cut in it, its arrises chipped; the well's stone, damp at the
    foot."""
    stone = image_mat("stone", os.path.join(ROOT, "tiles", "saltmere", "stone_side.png"), 0.95)
    wood = old_timber("chock", (0.84, 0.8, 0.74), 0.3, 0.35, 0.5)
    root = prop_root("millstone", angle)
    rng = random.Random(1160)
    R, T, n = 0.6, 0.3, 48
    verts, faces, uvs = [], [], {}
    rings = [(0.11, 0.0, 0), (R - 0.05, 0.0, 1), (R, 0.04, 2), (R, T - 0.04, 3), (R - 0.05, T, 4), (0.11, T, 5)]
    for i in range(n):
        a = i / n * math.tau
        c, sn = math.cos(a), math.sin(a)
        chip = 1.0 - (rng.uniform(0.02, 0.07) if rng.random() < 0.25 else 0.0)
        for r, z, k in rings:
            groove = 0.0
            if k == 0 or k == 1:                                  # the grinding face: furrows cut along chords
                groove = 0.012 if (i % 6) in (0, 1) else 0.0
            rr = r * (chip if k in (1, 2, 3, 4) else 1.0)
            verts.append((rr * c, rr * sn, z + groove))
            uvs[len(verts) - 1] = (i / n * 3.0, z * 2 + r)
    m = len(rings)
    for i in range(n):
        j = (i + 1) % n
        for k in range(m - 1):
            faces.append((i * m + k, j * m + k, j * m + k + 1, i * m + k + 1))
    eye = len(verts)                                              # the square eye through the middle
    for z in (0.0, T):
        for x, y in ((-0.09, -0.09), (0.09, -0.09), (0.09, 0.09), (-0.09, 0.09)):
            verts.append((x, y, z))
            uvs[len(verts) - 1] = (x, y)
    for k in range(4):
        faces.append((eye + k, eye + (k + 1) % 4, eye + 4 + (k + 1) % 4, eye + 4 + k))
    me = bpy.data.meshes.new("millstone")
    me.from_pydata(verts, [], faces)
    layer = me.uv_layers.new()
    for i, l in enumerate(me.loops):
        layer.data[i].uv = uvs[l.vertex_index]
    ob = bpy.data.objects.new("millstone", me)
    bpy.context.scene.collection.objects.link(ob)
    ob.data.materials.append(stone)
    for poly in me.polygons:
        poly.use_smooth = True
    ob.parent = root
    ob.rotation_euler = (math.radians(90 - 16), 0, 0)             # on edge, the grinding face to the camera, leaning back
    ob.location = (0, 0.06, R * math.cos(math.radians(16)) - 0.04)
    box("chock", (0, 0.36, 0.09), (0.7, 0.16, 0.18), wood, root)
    box("wedge", (0.32, -0.1, 0.05), (0.14, 0.18, 0.1), wood, root)


def build_woodpile(angle):
    """Split logs stacked 1.2 m high (0.9 m square) between four stakes, under a plank lid."""
    wood = plank_mat()
    bark = flat_mat("bark", (0.05, 0.028, 0.016), 0.95)
    cut = flat_mat("cut", (0.32, 0.2, 0.1), 0.9)
    root = prop_root("woodpile", angle)
    rng = random.Random(87)
    r = 0.07
    layers = 8
    for k in range(layers):
        z = 0.08 + k * 0.138
        for i in range(6):
            x = -0.38 + i * 0.152 + rng.uniform(-0.01, 0.01) + (0.0 if k % 2 else 0.04)
            rr = r * rng.uniform(0.85, 1.1)
            cyl("log", (x, 0, z), rr, 0.9 + rng.uniform(-0.05, 0.03), bark, root, (math.pi / 2, 0, 0), 8)
            for sgn in (-1, 1):                          # the split, pale ends
                cyl("end", (x, sgn * 0.452, z), rr * 0.9, 0.006, cut, root, (math.pi / 2, 0, 0), 8)
    for sx in (-0.47, 0.47):
        for sy in (-0.42, 0.42):
            box("stake", (sx, sy, 0.55), (0.07, 0.07, 1.1), wood, root)
    box("lid", (0, 0, 1.2), (1.0, 1.0, 0.05), wood, root)
    box("lid2", (0.1, 0.05, 1.245), (0.7, 0.6, 0.03), wood, root)


def tavern_mug(x, y, z, parent, pewter, wood, foam):
    """A banded tankard of ale, 0.15 m tall, standing at (x, y, z) in the parent's frame."""
    def cyl(r, h, zc, m):
        bpy.ops.mesh.primitive_cylinder_add(vertices=14, radius=r, depth=h, location=(x, y, zc))
        o = bpy.context.active_object
        o.data.materials.append(m)
        o.parent = parent
    cyl(0.045, 0.15, z + 0.075, wood)
    for zz in (z + 0.025, z + 0.125):
        cyl(0.048, 0.012, zz, pewter)
    cyl(0.04, 0.01, z + 0.15, foam)


def build_rack():
    """A timber keg rack against the wall: plank base, two posts and a rail, five kegs."""
    wood = photo_mat("rwood", "weathered_brown_planks", 0.85)
    root = bpy.data.objects.new("rack", None)
    bpy.context.scene.collection.objects.link(root)
    root.rotation_euler = (0, 0, math.radians(45))
    lo_box("base", -0.7, 0.7, 0.05, 0.65, 0.0, 0.12, wood, root)
    for sx in (-0.66, 0.66):
        lo_box("post", sx - 0.04, sx + 0.04, 0.55, 0.63, 0.12, 1.45, wood, root)
    lo_box("rail", -0.7, 0.7, 0.55, 0.63, 1.37, 1.45, wood, root)
    lo_box("shelf", -0.7, 0.7, 0.05, 0.65, 0.64, 0.68, wood, root)
    bpy.context.view_layer.update()
    c, sn = math.cos(math.radians(45)), math.sin(math.radians(45))
    for x, z in ((-0.42, 0.12), (0.0, 0.12), (0.42, 0.12), (-0.21, 0.68), (0.21, 0.68)):
        y = 0.36
        place(KEG, x * c - y * sn, x * sn + y * c, 20 * x, 0.55, None, z)


def rug_cloth():
    """T103: a worn knotted rug from a CC0 carpet scan (Poly Haven dirty_carpet, its luminance as the pile): the field
    faded madder, a border of dull indigo-brown and grey-cream bands and a lozenge in the middle, each band's edge
    broken by the pile; trodden pale across the middle, dusty at its edges, frayed fringes at the short ends (alpha).
    1.9 x 1.25 m plus 6 cm of fringe at each end, 400 px a metre. Cached."""
    path = os.path.join(CACHE, "rug_t103.png")
    if os.path.exists(path):
        return path
    sys.path.insert(0, HERE)
    from polyhaven import photo
    os.makedirs(CACHE, exist_ok=True)
    rng = np.random.default_rng(103)
    k, fr = 400, 24
    w, h = int(1.9 * k) + 2 * fr, int(1.25 * k)
    pile = np.asarray(photo("dirty_carpet").convert("L").resize((k, k)), dtype=np.float32) / 255.0
    pile = np.tile(pile, (h // k + 1, w // k + 1))[:h, :w]
    pile = (pile - pile.mean()) / (pile.std() + 1e-6)
    soft = np.asarray(Image.fromarray(np.uint8(np.clip(rng.random((h // 20 + 1, w // 20 + 1)) * 255, 0, 255)))
                      .resize((w, h), Image.BICUBIC), dtype=np.float32) / 255.0
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    x = xx - fr
    e = np.minimum(np.minimum(x, w - 2 * fr - 1 - x), np.minimum(yy, h - 1 - yy))   # px in from the woven edge
    wob = np.asarray(Image.fromarray(np.uint8(rng.random((h // 60 + 2, w // 60 + 2)) * 255)).resize((w, h), Image.BICUBIC),
                     dtype=np.float32) / 255.0
    e = e + pile * 2.5 + (soft - 0.5) * 6 + (wob - 0.5) * 14                          # broken by the pile, wandering
    madder, dark, cream, deep = (np.array(c, np.float32) / 255 for c in
                                 ((112, 58, 48), (56, 48, 50), (150, 134, 108), (78, 42, 38)))
    col = np.empty((h, w, 3), np.float32)
    col[:] = madder
    col[e < 64] = deep
    col[e < 52] = dark
    col[(e >= 30) & (e < 38)] = cream
    col[e < 22] = dark
    cx, cy = (w - 1) / 2, (h - 1) / 2
    lz = np.abs(xx - cx) / 150 + np.abs(yy - cy) / 95 + (pile * 0.02) + (soft - 0.5) * 0.06   # the lozenge
    col[lz < 1.0] = dark
    col[lz < 0.82] = deep
    col[lz < 0.28] = cream
    abrash = np.repeat(rng.uniform(0.9, 1.1, w // 14 + 1), 14)[:w][None, :]     # dye lots, band by band
    col *= (abrash * (1 + 0.3 * pile + 0.22 * (soft - 0.5)))[..., None]
    dust = np.array((128, 116, 98), np.float32) / 255
    tread = np.exp(-((yy - cy) / (h * 0.32)) ** 2) * (0.25 + 0.3 * soft)      # trodden across the middle
    col = col * (1 - tread[..., None]) + (col * 0.4 + dust * 0.6) * tread[..., None]
    edge = np.clip(1 - np.clip(e, 0, None) / 40, 0, 1) * np.clip(wob * 1.6 - 0.35, 0, 1) * (0.5 + 0.5 * soft)   # dust, in patches
    col = col * (1 - edge[..., None]) + dust * edge[..., None]
    side = np.minimum(yy, h - 1 - yy) - (wob - 0.5) * 8 - (soft - 0.5) * 3     # the long sides' selvedge, uneven
    alpha = (side > 2).astype(np.float32)
    alpha[(x < 0) | (x > w - 2 * fr - 1)] = 0.0
    thread = np.array((146, 134, 112), np.float32) / 255
    for x0 in range(0, h, 5):                   # the warp's ends: a thread every 5 px, frayed to random lengths
        ln = int(rng.uniform(0.3, 1.0) * fr) if rng.random() > 0.12 else 0
        for side in (0, 1):
            ln2 = int(ln * rng.uniform(0.6, 1.0))
            xs = slice(fr - ln2, fr) if side == 0 else slice(w - fr, w - fr + ln2)
            alpha[x0:x0 + 2, xs] = 1.0
            col[x0:x0 + 2, xs] = thread * (0.75 + 0.2 * rng.random())
    rgba = np.dstack([np.clip(col, 0, 1), alpha])
    Image.fromarray(np.uint8(rgba * 255), "RGBA").save(path)
    return path


def build_rug():
    """T103: the rug, 1.9 x 1.25 m and its fringes, lying on the floor: a grid with a little ruck across it and one
    corner lifted, so the sun picks out the lie of the cloth; the pile's luminance as a bump. Long side along model x."""
    mat = image_mat("rug", rug_cloth(), 0.95)
    nt = mat.node_tree
    tex = [n for n in nt.nodes if n.type == "TEX_IMAGE"][0]
    bsdf = nt.nodes["Principled BSDF"]
    nt.links.new(tex.outputs["Alpha"], bsdf.inputs["Alpha"])
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.6
    bump.inputs["Distance"].default_value = 0.002
    nt.links.new(tex.outputs["Color"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    root = bpy.data.objects.new("rug", None)
    bpy.context.scene.collection.objects.link(root)
    root.rotation_euler = (0, 0, math.radians(45))
    a, b, nx, ny = 1.01, 0.625, 48, 30
    V, F, UV = [], [], []
    for j in range(ny + 1):
        for i in range(nx + 1):
            u, v = i / nx, j / ny
            x, y = -a + 2 * a * u, -b + 2 * b * v
            z = 0.006 + 0.012 * math.exp(-((x - 0.3) / 0.12) ** 2) * (0.6 + 0.4 * math.sin(3 * v))   # a ruck
            z += 0.03 * max(0.0, 1 - math.hypot(x - a, y + b) / 0.3) ** 2                           # a corner lifts
            z += 0.006 * math.sin(x * 9 + 1.3) * max(0.0, 1 - (b - abs(y)) / 0.15)                   # the edges ripple
            V.append((x, y, z))
            UV.append((u, v))
    for j in range(ny):
        for i in range(nx):
            q = j * (nx + 1) + i
            F.append((q, q + 1, q + nx + 2, q + nx + 1))
    me = bpy.data.meshes.new("rugtop")
    me.from_pydata(V, [], F)
    uv = me.uv_layers.new()
    for poly in me.polygons:
        for li in poly.loop_indices:
            uv.data[li].uv = UV[me.loops[li].vertex_index]
    me.materials.append(mat)
    o = bpy.data.objects.new("rugtop", me)
    bpy.context.scene.collection.objects.link(o)
    o.parent = root
    for poly in me.polygons:
        poly.use_smooth = True


def build_crop(seed):
    """T103: a patch of ripe wheat, about a tile, in six rows along grid x 17 cm apart: stalks 0.5-0.75 m leaning a
    little with the wind, each with a leaf or two and a drooping ear (two crossed tapering cards), all cut from the
    thatch photo's straw (a narrow strip each, so no two alike); thinner and shorter towards a ragged edge. One mesh."""
    rng = random.Random(seed)
    mat = photo_mat("straw", "thatch_roof_angled", 0.7)
    ear = photo_mat("ear", "thatch_roof_angled", 0.6)        # the ears a shade paler than the straw, so they read
    nt = ear.node_tree
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type, mix.blend_type = "RGBA", "MULTIPLY"
    mix.inputs[0].default_value = 1.0
    mix.inputs[7].default_value = (1.45, 1.3, 1.05, 1)
    nt.links.new([n for n in nt.nodes if n.type == "TEX_IMAGE"][0].outputs["Color"], mix.inputs[6])
    nt.links.new(mix.outputs[2], nt.nodes["Principled BSDF"].inputs["Base Color"])
    V, F, UV, ears = [], [], [], []
    gx, gy = Vector((0.7071, -0.7071, 0)), Vector((-0.7071, -0.7071, 0))
    wind = Vector((0.5, 0.3, 0)).normalized()

    def strip(pts, widths, side, u0, v0, vl):
        base = len(V)
        for i, p in enumerate(pts):
            t = i / (len(pts) - 1)
            V.append(p - side * widths[i] / 2)
            V.append(p + side * widths[i] / 2)
            UV.extend(((u0, v0 + vl * t), (u0 + 0.01, v0 + vl * t)))
        for i in range(len(pts) - 1):
            q = base + 2 * i
            F.append((q, q + 1, q + 3, q + 2))

    def card_side(d):
        s = d.cross(Vector((0, 0, 1)))
        return s.normalized() if s.length > 1e-4 else Vector((1, 0, 0))

    for r in range(5):
        v = (r - 2) * 0.2
        ends = (-0.5 + rng.uniform(-0.03, 0.05), 0.5 + rng.uniform(-0.05, 0.03))   # a squared stand, rows to its ends
        u = ends[0]
        while u < ends[1]:
            u += rng.uniform(0.016, 0.034)
            vv = v + rng.uniform(-0.012, 0.012)
            fall = 1.0
            hgt = rng.uniform(0.62, 0.74) * fall
            p0 = gx * u + gy * vv
            lean = wind * rng.uniform(0.02, 0.09) + Vector((rng.uniform(-0.03, 0.03), rng.uniform(-0.03, 0.03), 0))
            pts = [p0 + lean * (t * t) + Vector((0, 0, hgt * t)) for t in (0.0, 0.35, 0.7, 1.0)]
            d = (pts[-1] - pts[-2]).normalized()
            yaw = rng.uniform(0, math.pi)
            side = Vector((math.cos(yaw), math.sin(yaw), 0))
            strip(pts, [0.005, 0.0045, 0.004, 0.0035], side, rng.random() * 0.98, rng.random() * 0.6, 0.35)
            for _ in range(rng.choice((1, 1, 2))):                  # a leaf, arching out and down
                t0 = rng.uniform(0.15, 0.5)
                a0 = pts[0] + (pts[-1] - pts[0]) * t0
                out = Vector((math.cos(yaw + 1.6), math.sin(yaw + 1.6), 0)) * rng.choice((-1, 1))
                ln = rng.uniform(0.1, 0.18)
                lp = [a0 + out * ln * t + Vector((0, 0, ln * (0.5 * t - 0.75 * t * t))) for t in (0, 0.33, 0.66, 1.0)]
                strip(lp, [0.004, 0.011, 0.009, 0.001], Vector((0, 0, 0)) + side, rng.random() * 0.98, rng.random() * 0.7, 0.2)
            droop = (d + wind * rng.uniform(0.2, 0.6) - Vector((0, 0, rng.uniform(0.0, 0.35)))).normalized()
            ln = rng.uniform(0.1, 0.13)
            ep = [pts[-1] + droop * ln * t for t in (0, 0.25, 0.5, 0.75, 1.0)]
            prof = [0.012, 0.026, 0.028, 0.022, 0.005]
            s1 = card_side(droop)
            s2 = droop.cross(s1).normalized()
            u0, v0 = rng.random() * 0.98, rng.random() * 0.9
            e0 = len(F)
            strip(ep, prof, s1, u0, v0, 0.08)
            strip(ep, prof, s2, u0, v0, 0.08)
            ears.extend(range(e0, len(F)))
    me = bpy.data.meshes.new("wheat")
    me.from_pydata([tuple(p) for p in V], [], F)
    uv = me.uv_layers.new()
    for poly in me.polygons:
        for li in poly.loop_indices:
            uv.data[li].uv = UV[me.loops[li].vertex_index]
    me.materials.append(mat)
    me.materials.append(ear)
    for fi in ears:
        me.polygons[fi].material_index = 1
    o = bpy.data.objects.new("wheat", me)
    bpy.context.scene.collection.objects.link(o)


def wood_mat(name, dark, light, rough=0.4):
    """Varnished wood: Blender's wave texture as grain (no download), between two linear colours."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    co = nt.nodes.new("ShaderNodeTexCoord")
    wave = nt.nodes.new("ShaderNodeTexWave")
    wave.inputs["Scale"].default_value = 2.2
    wave.inputs["Distortion"].default_value = 9.0
    wave.inputs["Detail"].default_value = 3.0
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (*dark, 1)
    ramp.color_ramp.elements[1].color = (*light, 1)
    nt.links.new(co.outputs["Object"], wave.inputs["Vector"])
    nt.links.new(wave.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = rough
    return m


def piano_keys():
    """The keyboard seen from above: 52 aged ivory keys with dark gaps (generated, cached)."""
    path = os.path.join(CACHE, "piano_keys.png")
    if not os.path.exists(path):
        os.makedirs(CACHE, exist_ok=True)
        img = Image.new("RGB", (52 * 24, 96), (205, 190, 152))
        px = img.load()
        rng = random.Random(5)
        for k in range(52):
            tone = rng.uniform(0.86, 1.0)                    # yellowed unevenly, like old ivory
            for x in range(k * 24, k * 24 + 24):
                for y in range(96):
                    gap = x % 24 in (0, 23)
                    c = (60, 48, 36) if gap else tuple(int(v * tone * (0.92 + 0.08 * y / 95)) for v in (205, 190, 152))
                    px[x, y] = c
        img.save(path)
    return path


# ---- T67: the province's props, built in code like the well (stone from Poly Haven's rock photos)
def rock_mat(name, asset="rock_wall_08", rough=0.95):
    sys.path.insert(0, HERE)
    from polyhaven import photo
    photo(asset)
    return image_mat(name, os.path.join(HERE, ".cache", "%s_diff_1k.jpg" % asset), rough)


def slab(name, centre, size, mat, parent, yaw=0.0, jitter=0.06, seed=1):
    """A rough-cut stone: a box with its corners pushed about, so no two edges are straight."""
    o = box(name, centre, size, mat, parent)
    rng = random.Random(seed)
    for v in o.data.vertices:
        v.co.x += rng.uniform(-jitter, jitter)
        v.co.y += rng.uniform(-jitter, jitter)
        v.co.z += rng.uniform(-jitter, jitter) * 0.5
    o.rotation_euler = (0, 0, math.radians(yaw))
    return o


# ---- T93: boats, built in code. A hull is a lofted surface: x along the keel, t from the keel (0) to the sheer (1).
FINE = 0.55                       # how fast a hull closes at its ends (T189: BOAT_FINE for the harbour's boats: a stem, not a tub's end)
BOAT_FINE = 0.86


def hull_point(L, B, H0, sheer, tuck, x, t, side, fine=None):
    """(x, y, z) of a hull point: L long, B wide (beam), H0 deep amidships, the sheer lifting `sheer` m at the
    ends, `tuck` the share of the beam left at the keel (1 = flat bottom, 0 = a knife)."""
    u = abs(2 * x / L)
    half = 0.5 * B * max(1e-3, 1 - u ** 2.4) ** (fine or FINE) * (tuck + (1 - tuck) * t ** 0.75)
    z = t * (H0 + sheer * u ** 2)
    return (x, side * half, z)


def hull_strip(name, pts_fn, nx, t0, t1, mat, parent, flip=False, uvscale=(1.0, 1.0)):
    """One strake (or a whole skin): a grid of nx stations by 2 edges, both sides, as one mesh."""
    verts, faces, uvs = [], [], []
    for side in (-1, 1):
        base = len(verts)
        for i in range(nx + 1):
            for k, t in enumerate((t0, t1)):
                verts.append(pts_fn(i / nx, t, side))
                uvs.append((i / nx * uvscale[0], k * uvscale[1]))
        for i in range(nx):
            a, b, c, d = base + 2 * i, base + 2 * i + 1, base + 2 * i + 3, base + 2 * i + 2
            faces.append((a, b, c, d) if (side > 0) != flip else (d, c, b, a))
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    layer = me.uv_layers.new()
    for i, l in enumerate(me.loops):
        layer.data[i].uv = uvs[l.vertex_index]
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    o.data.materials.append(mat)
    o.parent = parent
    return o


def lap_hull(root, L, B, H0, sheer, tuck, strakes, outer, inner, z0=0.0, clinker=0.014, wale=None, fine=None, bottom=None):
    """Clinker planking: `strakes` overlapping boards, an inner skin, a gunwale cap. T189: `fine` closes the ends to a stem, stations drawn
    together there (no facets); `bottom` a floor from side to side at the keel: without one the sea showed through her."""
    nx = 28 if fine is None else 56
    at = (lambda f: (f - 0.5) * L) if fine is None else (lambda f: -0.5 * L * math.cos(math.pi * f))
    for k in range(strakes):
        t0, t1 = k / strakes, (k + 1) / strakes
        off = clinker * (k + 1) / strakes

        def fn(f, t, side, off=off, k=k):
            x, y, z = hull_point(L, B, H0, sheer, tuck, at(f), t, side, fine)
            return (x, y + side * (off + clinker * 0.6 * (t - t0) / (t1 - t0 if t1 > t0 else 1)), z + z0)
        hull_strip("strake", fn, nx, t0, t1 * 1.01, outer, root, uvscale=(L / 1.2, 1.0))

    def inside(f, t, side):
        x, y, z = hull_point(L, B - 0.07, H0 - 0.03, sheer, tuck, at(f), t, side, fine)
        return (x, y, z + z0 + 0.03)
    hull_strip("inner", inside, nx, 0.0, 1.0, inner, root, flip=True, uvscale=(L / 1.2, 1.0))
    if bottom:
        def sole(f, t, side):
            x, y, z = hull_point(L, B, H0, sheer, tuck, at(f), 0.0, side, fine)
            return (x, y * t, z + z0 + 0.035)
        hull_strip("sole", sole, nx, 0.0, 1.0, bottom, root, uvscale=(L / 1.2, 0.8))

    def rail(f, t, side):
        x, y, z = hull_point(L, B + 0.03, H0, sheer, tuck, at(f), 1.0, side, fine)
        return (x, side * max(0.0, abs(y) - (0.0 if t > 0.5 else 0.09)), z + z0 + 0.005)
    hull_strip("gunwale", rail, nx, 0.0, 1.0, wale or outer, root, uvscale=(L / 1.2, 0.2))


def hull_room(L, B, H0, sheer, tuck, fine, z, y, gap=0.06):
    """How far from amidships (m) a board at height z and |y| can run before it meets the planking."""
    x = 0.0
    while x < L / 2:
        t = min(1.0, max(0.0, z / (H0 + sheer * (2 * x / L) ** 2)))
        if hull_point(L, B - 0.07, H0, sheer, tuck, x, t, 1, fine)[1] < abs(y) + gap:
            return x
        x += 0.02
    return x


def stem(root, L, H0, sheer, wood, z0, seed):
    """T189: the stem and stern posts, a hand higher than the sheer, raked."""
    for sg in (-1, 1):
        beam("stem", (sg * (L / 2 - 0.1), 0, z0 - 0.02), (sg * (L / 2 + 0.05), 0, z0 + H0 + sheer + 0.13), 0.11, 0.14, wood, root, seed=seed + sg,
             cuts=4, up=(0, 1, 0))


# ---- T104: the farm's haystacks and scarecrows and the wrecks' ship, built in code from photographed straw, sacking,
# wool, canvas and planks (STYLE.md rules 1-3) in place of gen_props.py's drawings. The camera looks from world -y.
def tinted_mat(name, asset, tint=(1.0, 1.0, 1.0), rough=0.9, grey=0.0, bands=(), stain=0.0, stain_scale=5.0):
    """A CC0 photo (tools/polyhaven.py) multiplied by tint and faded `grey` of the way to its own grey, stained in
    patches about 1 / stain_scale m across (noise-masked, up to `stain` darker and browner: a fine photo such as the wool's weave
    is below a pixel at game size and would read as a flat fill), then worn by
    height: each band (z0, z1, rgb, how, wander) comes in from none at z0 to all at z1 (the object's own z), its edge
    wandered by noise up to `wander` m; how "mul" multiplies rgb in (damp, weed, grime), "grey" fades the colour to its
    own grey times rgb (rain-greyed straw, sun-faded wool)."""
    m = photo_mat(name, asset, rough)
    nt = m.node_tree
    tex = [n for n in nt.nodes if n.type == "TEX_IMAGE"][0]

    def mix(a, b, fac, blend):
        n = nt.nodes.new("ShaderNodeMix")
        n.data_type, n.blend_type, n.clamp_result = "RGBA", blend, False
        if isinstance(fac, float):
            n.inputs[0].default_value = fac
        else:
            nt.links.new(fac, n.inputs[0])
        nt.links.new(a, n.inputs[6])
        if isinstance(b, tuple):
            n.inputs[7].default_value = (*b, 1)
        else:
            nt.links.new(b, n.inputs[7])
        return n.outputs[2]

    def greyed(c, rgb):
        hs = nt.nodes.new("ShaderNodeHueSaturation")
        hs.inputs["Saturation"].default_value = 0.12
        nt.links.new(c, hs.inputs["Color"])
        return mix(hs.outputs["Color"], rgb, 1.0, "MULTIPLY")

    col = mix(tex.outputs["Color"], tuple(tint), 1.0, "MULTIPLY")
    if grey:
        col = mix(col, greyed(col, (1.0, 1.0, 1.0)), float(grey), "MIX")
    if stain:
        co = nt.nodes.new("ShaderNodeTexCoord")
        sn = nt.nodes.new("ShaderNodeTexNoise")
        sn.inputs["Scale"].default_value = stain_scale
        sn.inputs["Detail"].default_value = 8.0
        sn.inputs["Roughness"].default_value = 0.65
        nt.links.new(co.outputs["Object"], sn.inputs["Vector"])
        mr = nt.nodes.new("ShaderNodeMapRange")
        mr.clamp = True
        mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = 0.38, 0.68
        nt.links.new(sn.outputs["Fac"], mr.inputs["Value"])
        col = mix(col, (1 - stain, 1 - stain * 0.93, 1 - stain * 0.8), mr.outputs["Result"], "MULTIPLY")
    if bands:
        co = nt.nodes.new("ShaderNodeTexCoord")
        sep = nt.nodes.new("ShaderNodeSeparateXYZ")
        nt.links.new(co.outputs["Object"], sep.inputs[0])
        noise = nt.nodes.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value = 2.5
        noise.inputs["Detail"].default_value = 6.0
        nt.links.new(co.outputs["Object"], noise.inputs["Vector"])
        for z0, z1, rgb, how, wander in bands:
            sub = nt.nodes.new("ShaderNodeMath")
            sub.operation = "SUBTRACT"
            nt.links.new(noise.outputs["Fac"], sub.inputs[0])
            sub.inputs[1].default_value = 0.5
            zz = nt.nodes.new("ShaderNodeMath")
            zz.operation = "MULTIPLY_ADD"
            nt.links.new(sub.outputs[0], zz.inputs[0])
            zz.inputs[1].default_value = 2 * wander
            nt.links.new(sep.outputs["Z"], zz.inputs[2])
            mr = nt.nodes.new("ShaderNodeMapRange")
            mr.clamp = True
            mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = z0, z1
            nt.links.new(zz.outputs[0], mr.inputs["Value"])
            col = mix(col, rgb, mr.outputs["Result"], "MULTIPLY") if how == "mul" else \
                mix(col, greyed(col, rgb), mr.outputs["Result"], "MIX")
    nt.links.new(col, nt.nodes["Principled BSDF"].inputs["Base Color"])
    return m


def mesh_obj(name, V, F, UV, mat, parent):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(p) for p in V], [], F)
    uv = me.uv_layers.new()
    for poly in me.polygons:
        for li in poly.loop_indices:
            uv.data[li].uv = UV[me.loops[li].vertex_index]
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    o.data.materials.append(mat)
    o.parent = parent
    return o


def loft(name, rings, mat, parent, closed=True, tex_m=0.5, u0=0.0, v0=0.0, swap=False):
    """A skin through rings of points (all the same count; closed loops unless told), its photo at real size
    (tex_m metres a repeat): u round each ring, v along the rings (swapped: the photo's u along the rings, so a
    plank photo's grain runs down a mast)."""
    n = len(rings[0])
    m = n + (1 if closed else 0)
    V, F, UV = [], [], []
    vcum = [0.0] * m
    for j, ring in enumerate(rings):
        pts = [Vector(p) for p in ring] + ([Vector(ring[0])] if closed else [])
        prev = [Vector(p) for p in rings[j - 1]] + ([Vector(rings[j - 1][0])] if closed else []) if j else None
        ucum = 0.0
        for i, p in enumerate(pts):
            if i:
                ucum += (p - pts[i - 1]).length
            if j:
                vcum[i] += (p - prev[i]).length
            V.append(p)
            uv = (u0 + ucum / tex_m, v0 + vcum[i] / tex_m)
            UV.append((uv[1], uv[0]) if swap else uv)
    for j in range(len(rings) - 1):
        for i in range(m - 1):
            a = j * m + i
            F.append((a, a + 1, a + 1 + m, a + m))
    return mesh_obj(name, V, F, UV, mat, parent)


def rope_line(name, pts, r, mat, parent, cyclic=False):
    """A rope (or a post) along a polyline: a curve with a round bevel, made a mesh (render_passes hides only meshes
    from the camera in its shadow passes)."""
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = r
    cu.bevel_resolution = 1
    sp = cu.splines.new("POLY")
    sp.points.add(len(pts) - 1)
    for p, q in zip(sp.points, pts):
        p.co = (q[0], q[1], q[2], 1)
    sp.use_cyclic_u = cyclic
    c = bpy.data.objects.new(name, cu)
    bpy.context.scene.collection.objects.link(c)
    me = bpy.data.meshes.new_from_object(c.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(c)
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    o.data.materials.clear()
    o.data.materials.append(mat)
    o.parent = parent
    return o


def spar(name, p0, p1, r0, r1, mat, parent, verts=8):
    """A round spar (mast, yard, post, stay) from p0 (radius r0) to p1 (radius r1), the photo's grain along it."""
    p0, p1 = Vector(p0), Vector(p1)
    d = p1 - p0
    a = d.cross(Vector((0, 0, 1)) if abs(d.normalized().z) < 0.9 else Vector((1, 0, 0))).normalized()
    b = d.cross(a).normalized()
    rings = []
    for t in (0.0, 0.5, 1.0):
        c, r = p0 + d * t, r0 + (r1 - r0) * t
        rings.append([c + (a * math.cos(k * math.tau / verts) + b * math.sin(k * math.tau / verts)) * r for k in range(verts)])
    return loft(name, rings, mat, parent, tex_m=1.8, u0=random.random(), swap=True)


def straws(name, lines, mat, parent, rng, width=(0.008, 0.016)):
    """Straws as thin strips along polylines (each cut from a narrow strip of the photo, so no two alike), one mesh."""
    V, F, UV = [], [], []
    for pts in lines:
        pts = [Vector(p) for p in pts]
        d = (pts[-1] - pts[0])
        side = d.cross(Vector((0, 0, 1)))
        if side.length < 1e-4:
            side = Vector((1, 0, 0))
        side = (side.normalized() + Vector((0, 0, rng.uniform(-0.6, 0.6)))).normalized()
        w = rng.uniform(*width)
        u0, v0 = rng.random() * 0.98, rng.random() * 0.7
        base = len(V)
        for i, p in enumerate(pts):
            t = i / (len(pts) - 1)
            k = w * (1.0 - 0.6 * t)
            V.extend((p - side * k / 2, p + side * k / 2))
            UV.extend(((u0, v0 + 0.3 * t), (u0 + 0.012, v0 + 0.3 * t)))
        for i in range(len(pts) - 1):
            q = base + 2 * i
            F.append((q, q + 1, q + 3, q + 2))
    return mesh_obj(name, V, F, UV, mat, parent)


def hay_mat(name, weather, foot=True):
    """The thatch photo's straw warmed to hay, greyed by the rain above `weather` m, damp and darker at the foot."""
    return tinted_mat(name, "thatch_roof_angled", (2.05, 1.72, 1.02), 0.85, stain=0.22, bands=(
        (weather - 0.35, weather + 0.35, (1.12, 0.98, 0.78), "grey", 0.3),) + (     # a brown grey, like the cottage's thatch
        ((0.55, 0.0, (0.42, 0.38, 0.3), "mul", 0.12),) if foot else ()))


def build_haystack(variant):
    """T104: a hay rick at real size, its straw combed down its sides (the thatch photo's fibres run down the stack),
    the top rain-greyed, damp at the foot, loose hay at its base. 0: a round rick 2.5 m across and 2.9 m high,
    roped over the top, stones hung on the ropes' ends against the wind; 1: an older, lower one, leaning, its girdle
    rope sunk into it and a stack pole through its top."""
    rng = random.Random(41 + variant)
    R, H, belly, lean, weather = ((1.22, 2.9, 0.07, 0.05, 2.35), (1.12, 2.35, 0.05, 0.13, 1.75))[variant]
    root = prop_root("haystack", rng.uniform(0, 360))
    hay = hay_mat("hay", weather)
    waves = [(rng.uniform(0.01, 0.022), rng.randint(2, 6), rng.uniform(0, math.tau), rng.uniform(1.0, 4.0), rng.uniform(0, math.tau))
             for _ in range(6)]

    def surf(theta, t, out=0.0):
        """The stack's surface at angle theta and height share t, pushed `out` m outward."""
        dome = 1.0 if t < 0.42 else max(0.0, 1 - ((t - 0.42) / 0.58) ** 2) ** 0.62
        r = R * (1 + belly * math.sin(math.pi * min(t / 0.5, 1.0))) * dome * (0.92 + 0.08 * min(t / 0.07, 1.0))
        r *= 1 + sum(a * math.sin(k * theta + p + f * t * math.pi + q) for a, k, p, f, q in waves) * min(1.0, dome * 3)
        r += out
        z = H * t
        x = r * math.cos(theta) + lean * H * t * t
        return (x, r * math.sin(theta), z)

    NT, NZ = 64, 34
    ts = [1 - (1 - i / NZ) ** 1.25 for i in range(NZ + 1)]
    rings = [[surf(math.tau * j / NT, t) for j in range(NT)] for t in ts]
    loft("stack", rings, hay, root, tex_m=0.54)
    rope = flat_mat("rope", (0.075, 0.06, 0.042), 0.95)
    stone = rock_mat("stone")
    if variant == 0:
        for k in range(4):                                   # ropes over the top, a stone hung on each end
            th = math.radians(45 + 90 * k + rng.uniform(-12, 12))
            pts = [surf(th, t, 0.015) for t in (0.999, 0.95, 0.88, 0.8, 0.72, 0.64, 0.56, 0.5, 0.45)]
            rope_line("rope", pts, 0.014, rope, root)
            ex, ey, ez = surf(th, 0.42, 0.13)
            before = set(bpy.data.objects)
            place("stone_01", 0, 0, rng.uniform(0, 360), fit=0.3)
            for o in set(bpy.data.objects) - before:
                if o.type == "MESH":
                    o.data.materials.clear()
                    o.data.materials.append(stone)
            st = [o for o in bpy.data.objects if o.name.startswith("grp_stone_01") and o.parent is None][-1]
            st.location = (ex, ey, ez - 0.32)
            st.parent = root
            rope_line("tie", [pts[-1], (ex, ey, ez - 0.12)], 0.012, rope, root)
    else:
        rope_line("girdle", [surf(math.tau * j / 40, 0.62, -0.01) for j in range(40)], 0.016, rope, root, cyclic=True)
        spar("pole", (lean * H, 0, H - 0.4), (lean * H * 1.05, 0.02, H + 0.5), 0.045, 0.03, plank_mat(), root)
    # straw ends combed down the sides, ragged at the outline and the top
    ends = []
    for _ in range(2600):
        th = rng.uniform(0, math.tau)
        t = rng.random() ** 0.8 * 0.985
        p = Vector(surf(th, t, 0.004))
        down = (Vector(surf(th, max(0.0, t - 0.04))) - p).normalized()
        out = Vector((math.cos(th), math.sin(th), 0))
        d = (down * (0.4 if t > 0.9 else 0.85) + out * rng.uniform(0.08, 0.5)
             + Vector((rng.uniform(-0.25, 0.25), rng.uniform(-0.25, 0.25), rng.uniform(-0.1, 0.35 if t > 0.9 else 0.05)))).normalized()
        L = rng.uniform(0.06, 0.17)
        ends.append([p, p + d * L * 0.5, p + d * L - Vector((0, 0, 0.02 * L))])
    straws("ends", ends, hay, root, rng, width=(0.01, 0.018))
    # loose hay at the foot: trodden clumps, darker than the stack
    lines = []
    for _ in range(26 if variant == 0 else 32):
        th = rng.uniform(0, math.tau)
        r = R * (0.96 + rng.random() ** 1.6 * (0.45 + 0.2 * variant))
        c = Vector((r * math.cos(th), r * math.sin(th), 0))
        for _ in range(rng.randint(10, 34)):
            a = rng.uniform(0, math.tau)
            ln = rng.uniform(0.07, 0.2)
            p = c + Vector((rng.gauss(0, 0.09), rng.gauss(0, 0.09), rng.uniform(0.004, 0.035)))
            d = Vector((math.cos(a), math.sin(a), rng.uniform(-0.05, 0.05)))
            lines.append([p, p + d * ln * 0.5 + Vector((0, 0, 0.01)), p + d * ln])
    for _ in range(70):                                       # pulled from the lowest course, fallen over
        th = rng.uniform(0, math.tau)
        p = Vector(surf(th, rng.uniform(0.01, 0.08), -0.02))
        out = Vector((math.cos(th), math.sin(th), 0))
        ln = rng.uniform(0.15, 0.3)
        lines.append([p, p + out * ln * 0.5 - Vector((0, 0, p.z * 0.6)), p + out * ln - Vector((0, 0, p.z))])
    for ln in lines:
        for q in ln:
            q.z = max(q.z, 0.003)
    trodden = tinted_mat("trodden", "thatch_roof_angled", (1.45, 1.22, 0.8), 0.9, stain=0.4, stain_scale=3.0)
    straws("loose", lines, trodden, root, rng, width=(0.014, 0.026))


def build_scarecrow():
    """T104: a scarecrow at real size: a cross of old timber 2 m high, a hessian sack stuffed for a head and tied at
    the neck with twine, a battered felt hat, a faded wool coat hung on the cross-bar (sun-faded on the shoulders,
    grimed at a ragged hem, a rope for a belt), straw out of the cuffs, the collar and the hem."""
    rng = random.Random(77)
    root = prop_root("scarecrow", -18)
    root.rotation_euler = (math.radians(2.5), math.radians(-2), math.radians(-18))       # driven in a little askew
    wood = tinted_mat("timber", "weathered_brown_planks", (0.95, 0.93, 0.9), 0.9, grey=0.35, stain=0.3,
                      bands=((0.4, 0.0, (0.5, 0.46, 0.38), "mul", 0.08),))
    spar("post", (0, 0, -0.05), (0, 0, 2.0), 0.05, 0.042, wood, root, verts=7)
    spar("bar", (-0.74, 0.03, 1.5), (0.74, 0.03, 1.52), 0.034, 0.03, wood, root, verts=7)
    sack = tinted_mat("sack", "hessian_230", (0.82, 0.76, 0.66), 0.95, grey=0.2, stain=0.35,
                      bands=((1.78, 1.6, (0.62, 0.56, 0.46), "mul", 0.04),))
    bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=12, radius=0.15, location=(0, 0, 1.79))
    head = bpy.context.active_object
    head.name = "head"
    for v in head.data.vertices:                              # stuffed lumpy, sagging to one side
        c = v.co
        k = 1 + 0.07 * math.sin(3 * c.x / 0.15 + 1.3) * math.cos(2 * c.z / 0.15) + 0.05 * math.sin(4 * c.y / 0.15)
        v.co = Vector((c.x * k * 1.02, c.y * k * 0.92, c.z * k * 1.08 - 0.02 * (c.x / 0.15)))
    head.data.materials.append(sack)
    head.parent = root
    loft("neck", [[(r * math.cos(a) * (1 + 0.18 * math.sin(9 * a)), r * math.sin(a) * (1 + 0.18 * math.sin(9 * a)), z)
                   for a in (math.tau * j / 28 for j in range(28))] for r, z in ((0.06, 1.67), (0.085, 1.62), (0.12, 1.57))],
         sack, root, tex_m=0.27)
    rope = flat_mat("twine", (0.1, 0.08, 0.05), 0.95)
    rope_line("twine", [(0.068 * math.cos(a), 0.068 * math.sin(a), 1.665) for a in (math.tau * j / 16 for j in range(16))],
              0.009, rope, root, cyclic=True)
    felt = tinted_mat("felt", "poly_wool_herringbone", (0.5, 0.42, 0.33), 0.95, grey=0.2, stain=0.35)
    tilt = math.radians(10)

    def hat(x, y, z):
        y2, z2 = y * math.cos(tilt) - (z - 1.9) * math.sin(tilt), y * math.sin(tilt) + (z - 1.9) * math.cos(tilt) + 1.9
        return (x + 0.01, y2 - 0.01, z2)
    ring = [math.tau * j / 32 for j in range(32)]
    brim = []
    for r, dz in ((0.125, 0.0), (0.2, -0.012), (0.27, -0.03)):
        brim.append([hat(r * math.cos(a), r * math.sin(a), 1.915 + dz - (0.035 * (r / 0.27) ** 2) * max(0, math.sin(a + 0.6))
                         + 0.012 * math.sin(5 * a)) for a in ring])
    loft("brim", brim, felt, root, tex_m=0.27)
    crown = [[hat(r * math.cos(a), r * math.sin(a), z - (0.03 * max(0, math.cos(2 * a)) if z > 2.0 else 0)) for a in ring]
             for r, z in ((0.125, 1.915), (0.12, 1.99), (0.105, 2.05), (0.06, 2.062), (0.001, 2.05))]
    loft("crown", crown, felt, root, tex_m=0.27)
    loft("band", [[hat(r * math.cos(a), r * math.sin(a), z) for a in ring] for r, z in ((0.128, 1.92), (0.126, 1.95))],
         flat_mat("hatband", (0.035, 0.03, 0.025), 0.9), root)
    def coat_mat(name, k):
        return tinted_mat(name, "poly_wool_herringbone", (1.05 * k, 0.86 * k, 0.64 * k), 0.95, grey=0.15, stain=0.5,
                          stain_scale=9.0, bands=(
                              (1.3, 1.62, (1.15, 1.08, 0.98), "grey", 0.1),           # faded by the sun on the shoulders
                              (1.05, 0.78, (0.5, 0.45, 0.36), "mul", 0.07)))          # grimed at the hem
    coat = coat_mat("coat", 1.0)
    cuff = coat_mat("cuff", 0.6)
    body = []
    key = ((1.62, 0.09, 0.075), (1.575, 0.2, 0.1), (1.53, 0.25, 0.125), (1.4, 0.245, 0.135), (1.22, 0.235, 0.14),
           (1.1, 0.23, 0.14), (0.96, 0.27, 0.16), (0.8, 0.3, 0.175))
    levels = []
    for (za, wa, da), (zb, wb, db) in zip(key, key[1:]):
        n = 1 if za > 1.5 else 3
        levels += [(za + (zb - za) * i / n, wa + (wb - wa) * i / n, da + (db - da) * i / n) for i in range(n)]
    levels.append(key[-1])
    crease = [(rng.uniform(0.008, 0.016), rng.randint(9, 23), rng.uniform(0, math.tau), rng.uniform(8, 30)) for _ in range(5)]
    for z, hw, hd in levels:
        row = []
        for j in range(72):
            a = math.tau * j / 72
            k = 1 + 0.06 * math.sin(7 * a + z * 9) + 0.07 * (1.6 - z) * max(0.0, math.sin(5 * a + 0.7)) ** 3 \
                + (0.04 * math.sin(11 * a) if z < 1.0 else 0) \
                + sum(c * math.sin(f * a + ph + fz * z) for c, f, ph, fz in crease)   # folds from the bar, creases
            zz = z + (rng.uniform(-0.055, 0.03) if z < 0.85 else 0)
            row.append((hw * k * math.cos(a), hd * k * math.sin(a), zz))
        body.append(row)
    loft("coat", body, coat, root, tex_m=0.27)
    for sx in (-1, 1):                                       # sleeves along the bar, sagging, ragged at the cuff
        rows = []
        for s in (0.0, 0.25, 0.5, 0.75, 0.92, 1.0):
            x = sx * (0.19 + 0.47 * s)
            r = 0.09 - 0.012 * s
            zc = 1.51 - r * 0.62 - 0.025 * s
            row = []
            for j in range(20):
                a = math.tau * j / 20
                rr = r * (1 + 0.06 * math.sin(5 * a + s * 7)) * (1.08 if math.sin(a) < 0 else 1.0)
                row.append((x + (sx * rng.uniform(-0.03, 0.025) if s == 1.0 else 0), 0.03 + rr * math.cos(a), zc + rr * math.sin(a)))
            rows.append(row)
        loft("sleeve", rows[:5], coat, root, tex_m=0.27)
        loft("cuff", rows[4:], cuff, root, tex_m=0.27)
    rope_line("belt", [(0.24 * math.cos(a), 0.148 * math.sin(a), 1.1) for a in (math.tau * j / 24 for j in range(24))],
              0.013, rope, root, cyclic=True)
    madder = tinted_mat("madder", "poly_wool_herringbone", (1.15, 0.62, 0.5), 0.95, grey=0.3, stain=0.4, stain_scale=12.0)
    for a0, z0, w, h, m in ((-1.95, 1.27, 0.2, 0.16, madder), (-1.2, 0.95, 0.16, 0.13, sack)):   # patches of other cloth
        rows = [[(0.255 * k * math.cos(a0 + da), 0.15 * k * math.sin(a0 + da), z) for da in (-w, -w / 2, 0, w / 2, w)]
                for z, k in ((z0 - h / 2, 1.08), (z0, 1.08), (z0 + h / 2, 1.07))]
        loft("patch", rows, m, root, closed=False, tex_m=0.27)
    straw = hay_mat("straw", 9.0)
    lines = []

    def bundle(o, d, n, ln, spread, droop):
        o, d = Vector(o), Vector(d).normalized()
        for _ in range(n):
            dd = (d + Vector((rng.uniform(-spread, spread) for _ in range(3)))).normalized()
            p0 = o + Vector((rng.uniform(-0.03, 0.03) for _ in range(3)))
            L = ln * rng.uniform(0.6, 1.2)
            lines.append([p0 + dd * L * t - Vector((0, 0, droop * L * t * t)) for t in (0.0, 0.5, 1.0)])
    for sx in (-1, 1):
        bundle((sx * 0.64, 0.03, 1.45), (sx, 0, -0.25), 34, 0.22, 0.7, 0.35)
    bundle((0, 0, 1.63), (0, -0.3, 0.4), 22, 0.12, 0.9, 0.1)
    bundle((0, 0, 0.83), (0, 0, -1), 56, 0.2, 0.5, 0.0)
    straws("straw", lines, straw, root, rng, width=(0.012, 0.02))


def boards(name, items, mat, parent, rng, span=1.8):
    """Boards as one mesh (T104, the ship's deckhouse and hatch; owner, ship draft 3: "the cabin on the deck looks
    too monolithic"): each item (centre, size, yaw[, tilt]) a cuboid in the parent's frame, size along its own x, y, z
    before it turns by yaw about z (after tilting by tilt about x); its faces carry the photo at real size, the grain
    (photo u) along the board's longest side, each board at its own place in the photo."""
    V, F, UV = [], [], []
    for it in items:
        c, sz, yaw = it[0], it[1], it[2]
        m = Matrix.Rotation(math.radians(yaw), 3, "Z") @ Matrix.Rotation(math.radians(it[3] if len(it) > 3 else 0.0), 3, "X")
        h = [sz[0] / 2, sz[1] / 2, sz[2] / 2]
        long = max(range(3), key=lambda i: sz[i])
        du, dv = rng.random(), rng.random()
        for n in range(3):
            a, b = [i for i in range(3) if i != n]
            ua, va = (a, b) if a == long or (b != long and sz[a] >= sz[b]) else (b, a)
            cyclic = (ua, va, n) in ((0, 1, 2), (1, 2, 0), (2, 0, 1))
            for sg in (-1, 1):
                q = []
                for su, sv in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                    loc = [0.0, 0.0, 0.0]
                    loc[n], loc[ua], loc[va] = sg * h[n], su * h[ua], sv * h[va]
                    q.append(len(V))
                    V.append(Vector(c) + m @ Vector(loc))
                    UV.append((loc[ua] / span + du, loc[va] / span + dv))
                F.append(tuple(q) if cyclic == (sg > 0) else tuple(reversed(q)))
    return mesh_obj(name, V, F, UV, mat, parent)


def build_ship(angle, heel):
    """T104: a two-masted clinker trader 12 m long, 3.8 m in the beam, run aground and heeled over: tarred
    strakes from the weathered plank photo (each strake one board of it), weed and damp below her old waterline, a
    faded ochre sheer strake, a salt-bleached deck with a deckhouse aft, a hatch and a few barrels, stem and stern posts,
    a rudder, a bowsprit; two masts with their sails furled on the yards (the photographed canvas, faded and grimed),
    shrouds, stays and a few slack lines."""
    rng = random.Random(104)
    root = prop_root("ship", 0)
    L, B, H0, sheer, tuck, nst, clinker = 12.0, 3.8, 1.7, 0.95, 0.28, 11, 0.02
    hull = tinted_mat("hull", "weathered_brown_planks", (0.62, 0.57, 0.5), 0.8, grey=0.3, stain=0.35, bands=(
        (1.6, 1.32, (1.4, 1.37, 1.28), "mul", 0.1),             # salt-bleached to her old waterline
        (1.32, 1.12, (0.4, 0.46, 0.31), "mul", 0.14),           # weed below it
        (0.7, 0.15, (0.7, 0.66, 0.58), "mul", 0.12)))           # damp where she lies
    sheer_m = tinted_mat("sheer", "weathered_brown_planks", (1.2, 0.78, 0.58), 0.8, grey=0.35)
    wood = tinted_mat("wood", "weathered_brown_planks", (0.9, 0.88, 0.85), 0.85, grey=0.3)
    deck_m = tinted_mat("deck", "weathered_brown_planks", (0.74, 0.7, 0.64), 0.9, grey=0.3, stain=0.55, stain_scale=3.0)
    spar_m = tinted_mat("spar", "weathered_brown_planks", (0.72, 0.67, 0.6), 0.85, grey=0.35, stain=0.35)
    rope = flat_mat("rope", (0.07, 0.058, 0.042), 0.95)
    for k in range(nst):
        t0, t1 = k / nst, (k + 1) / nst
        off = clinker * (k + 1) / nst

        def fn(f, t, side, off=off, t0=t0, t1=t1):
            x, y, z = hull_point(L, B, H0, sheer, tuck, (f - 0.5) * L, t, side)
            return (x, y + side * (off + clinker * 0.6 * (t - t0) / (t1 - t0)), z)
        # each strake laps down over the outside of the one below (no gap for the light to show through)
        o = hull_strip("strake", fn, 32, max(0.0, t0 - 0.35 / nst), t1 * 1.01, sheer_m if k == nst - 2 else hull, root,
                       uvscale=(L / 1.8, 0.11))
        du, dv = rng.random(), rng.random()
        for d in o.data.uv_layers.active.data:
            d.uv = (d.uv[0] + du, d.uv[1] + dv)

    def inside(f, t, side):
        x, y, z = hull_point(L, B - 0.1, H0 - 0.03, sheer, tuck, (f - 0.5) * L, t, side)
        return (x, y, z + 0.03)
    hull_strip("inner", inside, 32, 0.0, 1.0, wood, root, flip=True, uvscale=(L / 1.8, 0.3))

    def rail(f, t, side):
        x, y, z = hull_point(L, B + 0.06, H0, sheer, tuck, (f - 0.5) * L, 1.0, side)
        return (x, y - side * (0.0 if t > 0.5 else 0.14), z + 0.01)
    hull_strip("gunwale", rail, 32, 0.0, 1.0, wood, root, uvscale=(L / 1.8, 0.08))

    def deck_z(x):
        return H0 - 0.38 + sheer * (2 * x / L) ** 2 * 0.85
    V, F, UV = [], [], []
    for i in range(33):
        x = (i / 32 - 0.5) * L * 0.985
        u = abs(2 * x / L)
        hw = hull_point(L, B, H0, sheer, tuck, x, deck_z(x) / (H0 + sheer * u * u), 1)[1] - 0.03
        for sy in (-1, 1):
            V.append((x, sy * hw, deck_z(x)))
            UV.append((x / 1.8, sy * hw / 1.8 + 0.37))
    for i in range(32):
        F.append((2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2))
    mesh_obj("deck", V, F, UV, deck_m, root)
    box("keel", (0, 0, -0.06), (L - 1.4, 0.18, 0.2), wood, root)
    top = H0 + sheer
    rope_line("stem", [(L / 2 - 0.9, 0, -0.1), (L / 2 - 0.15, 0, 0.7), (L / 2 + 0.06, 0, top - 0.3), (L / 2 + 0.12, 0, top + 0.35),
                       (L / 2 + 0.02, 0, top + 0.6)], 0.09, wood, root)
    rope_line("sternpost", [(-L / 2 + 0.9, 0, -0.1), (-L / 2 + 0.1, 0, 0.8), (-L / 2 - 0.08, 0, top + 0.25)], 0.09, wood, root)
    box("rudder", (-L / 2 - 0.32, 0, 1.0), (0.55, 0.09, 1.9), wood, root)
    spar("tiller", (-L / 2 - 0.15, 0, top + 0.05), (-L / 2 + 1.3, 0, top - 0.1), 0.05, 0.035, spar_m, root)
    # the deckhouse aft, built board by board like the hull (owner, draft 3: "too monolithic"): corner posts, a sill and
    # a plate, its boards upright, each its own width and a hair proud or shy of its neighbours, a ledged door forward,
    # a port each side, a roof of boards cambered over the beam with an overhang, a stovepipe; grimed at its foot
    house_m = tinted_mat("house", "weathered_brown_planks", (0.8, 0.76, 0.7), 0.85, grey=0.3, stain=0.45, stain_scale=4.0)
    iron = flat_mat("iron", (0.05, 0.04, 0.034), 0.7)
    dark = flat_mat("dark", (0.012, 0.011, 0.01), 1.0)
    cx, HX, HY, HH = -3.7, 1.05, 0.9, 1.05
    z0 = deck_z(cx) - 0.04
    it = []

    def wall(n, sg, gap_at=None):                    # n = 0: the wall at x = cx + sg * HX, running along y; n = 1: along x
        half = HY if n == 0 else HX
        p = -half + 0.05
        while p < half - 0.06:
            w = min(rng.uniform(0.15, 0.22), half - 0.05 - p)
            q = p + w / 2
            out = (HX if n == 0 else HY) - 0.015 + rng.uniform(-0.004, 0.008)
            hb = HH + rng.uniform(-0.015, 0.01)
            if gap_at and abs(q) < gap_at[0] + w / 2:  # over the door: short boards above its head
                zb = z0 + gap_at[1]
                hb = HH - gap_at[1]
            else:
                zb = z0
            c = (cx + sg * out, q, zb + hb / 2) if n == 0 else (cx + q, sg * out, zb + hb / 2)
            it.append((c, (0.03, w - 0.008, hb) if n == 0 else (w - 0.008, 0.03, hb), 0))
            p += w
    wall(0, 1, (0.34, 0.97))
    wall(0, -1)
    wall(1, 1)
    wall(1, -1)
    for sx in (-1, 1):
        for sy in (-1, 1):
            it.append(((cx + sx * HX, sy * HY, z0 + HH / 2 + 0.02), (0.1, 0.1, HH + 0.04), 0))
    for zz, hh, pr in ((z0 + 0.05, 0.1, 0.035), (z0 + HH - 0.04, 0.08, 0.03)):     # the sill and the plate
        it.append(((cx, -HY - pr, zz), (2 * HX, 0.05, hh), 0))
        it.append(((cx, HY + pr, zz), (2 * HX, 0.05, hh), 0))
        it.append(((cx - HX - pr, 0, zz), (0.05, 2 * HY, hh), 0))
        it.append(((cx + HX + pr, 0.19, zz), (0.05, 2 * HY - 0.74, hh), 0) if zz < z0 + 0.5 else
                  ((cx + HX + pr, 0, zz), (0.05, 2 * HY, hh), 0))
    dx = cx + HX                                       # the door: its frame, four boards set back, two ledges and a brace
    for sy in (-1, 1):
        it.append(((dx + 0.01, sy * 0.36, z0 + 0.49), (0.07, 0.06, 0.98), 0))
    it.append(((dx + 0.01, 0, z0 + 0.99), (0.07, 0.8, 0.07), 0))
    for j in range(4):
        it.append(((dx - 0.035, -0.24 + j * 0.16, z0 + 0.48), (0.03, 0.155, 0.92 + rng.uniform(-0.01, 0.01)), 0))
    for zz in (0.2, 0.76):
        it.append(((dx - 0.01, 0, z0 + zz), (0.025, 0.6, 0.09), 0))
    it.append(((dx - 0.012, 0, z0 + 0.48), (0.022, 0.08, 0.68), 0, 42))
    for sg in (-1, 1):                                 # a port each side: a frame of battens round a dark pane
        px, pz = cx - 0.3, z0 + 0.64
        for du, dz, w, h in ((0, 0.19, 0.42, 0.06), (0, -0.19, 0.42, 0.06), (-0.18, 0, 0.06, 0.32), (0.18, 0, 0.06, 0.32)):
            it.append(((px + du, sg * (HY + 0.012), pz + dz), (w, 0.03, h), 0))
    # the roof: boards fore and aft, each set at the camber's slope where it lies, an overhang all round
    RY, RX, camber = HY + 0.14, HX + 0.13, 0.09
    top = z0 + HH + 0.02
    p = -RY
    while p < RY - 0.02:
        w = min(rng.uniform(0.17, 0.23), RY - p)
        q = p + w / 2
        z = top + camber * (1 - (q / RY) ** 2) + rng.uniform(-0.004, 0.004)
        tilt = math.degrees(math.atan(-2 * camber * q / RY ** 2))
        it.append(((cx + rng.uniform(-0.02, 0.02), q, z), (2 * RX + rng.uniform(-0.03, 0.03), w - 0.01, 0.035), 0, tilt))
        p += w
    boards("deckhouse", it, house_m, root, rng)
    for sg in (-1, 1):
        box("port", (cx - 0.3, sg * (HY + 0.004), z0 + 0.64), (0.3, 0.012, 0.26), dark, root)
    zr = top + camber * (1 - (0.45 / RY) ** 2)
    cyl("stovepipe", (cx + 0.55, 0.45, zr + 0.26), 0.06, 0.52, iron, root, verts=12)
    cyl("stovecap", (cx + 0.55, 0.45, zr + 0.54), 0.09, 0.05, iron, root, verts=12)
    # the hatch: a coaming of four boards, a lid of planks across it on two battens, one plank gone and one shoved askew
    hx, HXh, HYh = 0.9, 0.75, 0.7
    zh = deck_z(hx) - 0.02
    ht = []
    for sg in (-1, 1):
        ht.append(((hx + sg * HXh, 0, zh + 0.17), (0.07, 2 * HYh + 0.07, 0.34), 0))
        ht.append(((hx, sg * HYh, zh + 0.17), (2 * HXh - 0.07, 0.07, 0.34), 0))
        ht.append(((hx, sg * 0.45, zh + 0.37), (2 * HXh + 0.04, 0.09, 0.05), 0))
    xs, x = [], -HXh - 0.02
    while x < HXh:
        w = rng.uniform(0.19, 0.25)
        xs.append((x + w / 2, w))
        x += w
    for j, (q, w) in enumerate(xs):
        if j == 2:
            continue                                   # gone: the hold shows dark under it
        if j == 4:
            ht.append(((hx + q + 0.05, 0.08, zh + 0.43), (w - 0.012, 2 * HYh + 0.12, 0.04), 9))
        else:
            ht.append(((hx + q, rng.uniform(-0.01, 0.01), zh + 0.415), (w - 0.012, 2 * HYh + 0.12, 0.04), 0))
    boards("hatch", ht, house_m, root, rng)
    box("hold", (hx, 0, zh + 0.12), (2 * HXh - 0.1, 2 * HYh - 0.1, 0.01), dark, root)
    for x, y, yaw, s in ((-1.6, 0.85, 20, 0.62), (-2.1, 0.95, 70, 0.6), (3.6, -0.7, 10, 0.55)):
        before = set(bpy.data.objects)
        place(KEG, 0, 0, yaw, s)
        g = [o for o in bpy.data.objects if o not in before and o.name.startswith("grp_")][0]
        g.location = (x, y, deck_z(x))
        g.parent = root
    rope_line("coil", [(2.2 + 0.28 * math.cos(a), 0.9 + 0.28 * math.sin(a), deck_z(2.2) + 0.03 + 0.012 * a)
                       for a in (j * 0.35 for j in range(60))], 0.02, rope, root)
    # masts, yards, furled sails, rigging
    sail = tinted_mat("sail", "hessian_380", (0.8, 0.79, 0.76), 0.95, grey=0.55, stain=0.35, bands=(
        (11.0, 8.4, (0.72, 0.67, 0.58), "mul", 0.7),))
    for mx, mh, yl in ((2.6, 8.6, 5.2), (-0.9, 10.2, 6.4)):
        z0 = deck_z(mx)
        spar("mast", (mx, 0, 0.3), (mx, 0, z0 + mh), 0.15, 0.085, spar_m, root, verts=10)
        cyl("cap", (mx, 0, z0 + mh + 0.05), 0.11, 0.12, spar_m, root, verts=10)
        yz = z0 + mh - 1.5
        spar("yard", (mx, -yl / 2, yz), (mx, yl / 2, yz), 0.075, 0.075, spar_m, root)
        rows = []
        n = 15
        for i in range(n + 1):
            y = (i / n - 0.5) * yl * 0.92
            g = abs(math.sin(math.pi * i / 3.0))                  # bellies between the gaskets
            r = 0.13 + 0.09 * g * (1 - abs(y) / yl)
            zc = yz - 0.08 - r - 0.05 * g
            rows.append([(mx + r * 1.15 * math.cos(a) * (1 + 0.08 * math.sin(3 * a + i)), y, zc + r * math.sin(a))
                         for a in (math.tau * j / 18 for j in range(18))])
        loft("sail", rows, sail, root, tex_m=0.27)
        for i in range(0, n + 1, 3):
            y = (i / n - 0.5) * yl * 0.92
            rope_line("gasket", [(mx + 0.2 * math.cos(a), y, yz - 0.2 + 0.19 * math.sin(a)) for a in (math.tau * j / 12 for j in range(12))],
                      0.014, rope, root, cyclic=True)
        for sy in (-1, 1):                                          # shrouds to the rail
            gz = hull_point(L, B, H0, sheer, tuck, mx, 1.0, 1)
            for dx in (-0.9, -0.3, 0.3):
                spar("shroud", (mx, sy * 0.1, z0 + mh - 1.2), (mx + dx, sy * (gz[1] + 0.02), gz[2]), 0.016, 0.016, rope, root, 5)
        # a brace hanging slack from the yard's end to the rail
        y_end = yl / 2 * rng.choice((-1, 1))
        pts = []
        for i in range(9):
            t = i / 8
            pts.append((mx - 1.2 * t, y_end * (1 - 0.55 * t), yz * (1 - t) + (deck_z(mx - 1.2) + 0.4) * t - 1.4 * math.sin(math.pi * t)))
        rope_line("brace", pts, 0.015, rope, root)
    bow = (L / 2 + 0.05, 0, top + 0.2)
    tip = (L / 2 + 3.0, 0, top + 1.1)
    spar("bowsprit", (L / 2 - 1.2, 0, top - 0.15), tip, 0.11, 0.06, spar_m, root)
    spar("forestay", (2.6, 0, deck_z(2.6) + 8.4), tip, 0.02, 0.02, rope, root, 5)
    spar("stay", (-0.9, 0, deck_z(-0.9) + 10.0), (2.6, 0, deck_z(2.6) + 8.3), 0.018, 0.018, rope, root, 5)
    spar("backstay", (-0.9, 0, deck_z(-0.9) + 10.0), (-L / 2 + 0.2, 0, top + 0.1), 0.018, 0.018, rope, root, 5)
    spar("bobstay", tip, (bow[0], 0, 0.6), 0.016, 0.016, rope, root, 5)
    # aground: heeled over away from the camera, her bottom sunk 0.35 m into the ground; a holdout floor (camera only, like
    # the hatch's) hides what is under it, so the game's own ground shows round her
    root.rotation_euler = (math.radians(heel), 0, math.radians(angle))
    bpy.context.view_layer.update()
    low = min((o.matrix_world @ v.co).z for o in bpy.data.objects if o.type == "MESH" and o.name.startswith(("strake", "keel"))
              for v in o.data.vertices)
    root.location = (0, 0, -low - 0.35)
    hold = bpy.data.materials.new("holdout")
    hold.use_nodes = True
    nt = hold.node_tree
    for nd in list(nt.nodes):
        nt.nodes.remove(nd)
    nt.links.new(nt.nodes.new("ShaderNodeHoldout").outputs[0], nt.nodes.new("ShaderNodeOutputMaterial").inputs["Surface"])
    o = quad("floor", [(-30, -30, 0.002), (30, -30, 0.002), (30, 30, 0.002), (-30, 30, 0.002)], [(0, 0), (1, 0), (1, 1), (0, 1)], hold, None)
    o.visible_shadow = o.visible_diffuse = o.visible_glossy = o.visible_transmission = False
    # sand heaped against her where she lies (the game's own sand photo, at its span): wet and dark at the hull; T104b: only
    # its wet rings are drawn, held out ("fade", per ring like "wet", broken by noise) to nothing before its edge, so the
    # sprite's sand dies into the map's own sand round her (gen_world.py); shingle and wrack on the part that is drawn
    bpy.context.view_layer.update()
    near = [o.matrix_world @ v.co for o in bpy.data.objects if o.type == "MESH" and o.name.startswith("strake")
            for v in o.data.vertices]
    near = [p for p in near if abs(p.z) < 0.12]
    c = sum(near, Vector()) / len(near)
    c.z = 0
    NB = 96
    rad = {}
    for p in near:
        k = int((math.atan2(p.y - c.y, p.x - c.x) + math.pi) / math.tau * NB) % NB
        rad[k] = max(rad.get(k, 0.0), (Vector((p.x, p.y, 0)) - c).length)
    have = sorted(rad)
    edge = []
    for k in range(NB):
        if k not in rad:                                      # between the bins the hull's points reach, the radius runs on
            a = max([h for h in have if h < k] or [have[-1] - NB])
            b = min([h for h in have if h > k] or [have[0] + NB])
            ra, rb = rad[a % NB], rad[b % NB]
            rad[k] = ra + (rb - ra) * (k - a) / (b - a)
        th = (k + 0.5) / NB * math.tau - math.pi
        edge.append(c + Vector((math.cos(th), math.sin(th), 0)) * rad[k])
    ph = [rng.uniform(0, math.tau) for _ in range(3)]
    wob = [1 + 0.4 * math.sin(k * 0.29 + ph[0]) * math.sin(k * 0.11 + ph[1]) + 0.2 * math.sin(k * 0.7 + ph[2]) for k in range(NB)]
    raw = [rng.uniform(0.5, 1.5) for _ in range(NB)]           # ragged, not saw-toothed: each bin leans on its neighbours
    jag = [(raw[k - 2] + 2 * raw[k - 1] + 3 * raw[k] + 2 * raw[(k + 1) % NB] + raw[(k + 2) % NB]) / 9 for k in range(NB)]
    rings, wet = [], (1.0, 1.0, 0.55, 0.15, 0.0)
    for r_i, (out, z) in enumerate(((-0.12, -0.03), (0.05, 0.15), (0.22, 0.11), (0.42, 0.045), (0.66, -0.02))):
        ring = []
        for k, q in enumerate(edge):
            n = (q - c).normalized()
            w = wob[k] * (jag[k] if r_i == 4 else (0.5 + 0.5 * jag[k]) if r_i == 3 else 1.0)
            ring.append(q + n * out * w + Vector((0, 0, z if r_i == 4 else z * min(w, 1.3))))
        rings.append(ring)
    sand = image_mat("sand", os.path.join(ROOT, "tiles", "saltmere", "sand.png"), 0.95)
    nt = sand.node_tree                                  # darker, as the game's ground shader shows sand; wetter at the hull
    mx = nt.nodes.new("ShaderNodeMix")
    mx.data_type, mx.blend_type, mx.clamp_result = "RGBA", "MULTIPLY", False
    mx.inputs[0].default_value = 1.0
    mx.inputs[7].default_value = (0.5, 0.47, 0.41, 1)
    nt.links.new([n for n in nt.nodes if n.type == "TEX_IMAGE"][0].outputs["Color"], mx.inputs[6])
    attr = nt.nodes.new("ShaderNodeAttribute")
    attr.attribute_name = "wet"
    mw = nt.nodes.new("ShaderNodeMix")
    mw.data_type, mw.blend_type, mw.clamp_result = "RGBA", "MULTIPLY", False
    nt.links.new(attr.outputs["Fac"], mw.inputs[0])
    nt.links.new(mx.outputs[2], mw.inputs[6])
    mw.inputs[7].default_value = (0.5, 0.49, 0.46, 1)
    nt.links.new(mw.outputs[2], nt.nodes["Principled BSDF"].inputs["Base Color"])
    fade = (0.0, 0.0, 0.35, 1.0, 1.0)                      # T104b: held out from the third ring on
    fa = nt.nodes.new("ShaderNodeAttribute")
    fa.attribute_name = "fade"
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 2.2
    nz.inputs["Detail"].default_value = 4.0
    nt.links.new(nt.nodes.new("ShaderNodeTexCoord").outputs["Object"], nz.inputs["Vector"])
    nadd = nt.nodes.new("ShaderNodeMath")                  # fade + (noise - 0.5) * 1.2, clamped: a ragged line, not a band
    nadd.operation, nadd.use_clamp = "MULTIPLY_ADD", False
    nt.links.new(nz.outputs["Fac"], nadd.inputs[0])
    nadd.inputs[1].default_value = 1.2
    nadd.inputs[2].default_value = -0.6
    nsum = nt.nodes.new("ShaderNodeMath")
    nsum.operation, nsum.use_clamp = "ADD", True
    nt.links.new(fa.outputs["Fac"], nsum.inputs[0])
    nt.links.new(nadd.outputs[0], nsum.inputs[1])
    out = nt.nodes["Material Output"]
    ms = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(nsum.outputs[0], ms.inputs[0])
    nt.links.new(nt.nodes["Principled BSDF"].outputs["BSDF"], ms.inputs[1])
    nt.links.new(nt.nodes.new("ShaderNodeHoldout").outputs[0], ms.inputs[2])
    nt.links.new(ms.outputs[0], out.inputs["Surface"])
    heap = loft("sand", rings, sand, None, tex_m=3.15)
    heap["model_only"] = True                              # no shadow of its own on the ground under it: held out, it would show
    ca = heap.data.attributes.new("wet", "FLOAT", "POINT")
    cf = heap.data.attributes.new("fade", "FLOAT", "POINT")
    for j in range(len(rings)):
        for i in range(NB + 1):
            ca.data[j * (NB + 1) + i].value = wet[j]
            cf.data[j * (NB + 1) + i].value = fade[j]
    stone = rock_mat("pebble")
    for _ in range(16):                                    # shingle on the heap
        k = rng.randrange(NB)
        t = rng.uniform(0.3, 0.9)
        p = rings[1][k].lerp(rings[2][k], t)
        before = set(bpy.data.objects)
        place("stone_01", 0, 0, rng.uniform(0, 360), fit=rng.uniform(0.05, 0.12))
        for o in set(bpy.data.objects) - before:
            if o.type == "MESH":
                o.data.materials.clear()
                o.data.materials.append(stone)
        g = [o for o in set(bpy.data.objects) - before if o.name.startswith("grp_")][0]
        g.location = (p.x, p.y, p.z - 0.015)
    wrack_m = tinted_mat("wrack", "thatch_roof_angled", (0.5, 0.5, 0.28), 0.6, stain=0.4, stain_scale=6.0)
    lines = []
    for _ in range(9):                                     # wrack left along the heap's outer slope
        k = rng.randrange(NB)
        a, b = rings[2][k], rings[2][(k + 3) % NB]
        tang = (b - a).normalized()
        for _ in range(rng.randint(10, 22)):
            p = a.lerp(rings[1][k], rng.uniform(0, 0.6)) + tang * rng.uniform(-0.25, 0.25)
            d = (tang + Vector((rng.uniform(-0.5, 0.5), rng.uniform(-0.5, 0.5), 0))).normalized()
            ln = rng.uniform(0.12, 0.3)
            lines.append([p + Vector((0, 0, 0.01)), p + d * ln * 0.5 + Vector((0, 0, 0.02)), p + d * ln + Vector((0, 0, 0.008))])
    straws("wrack", lines, wrack_m, None, rng, width=(0.02, 0.04))



# ---- T100b: the lighthouse's interior (data/interiors.gd). In these scenes grid +x is world -45 degrees and grid +y
# world +45 (the hearth's and the stalls' turn); the camera looks from world +x.
def solid(name, V, F, mat, parent, at=(0, 0, 0)):
    """A closed mesh from its vertices and faces, normals made outward, its photo cube-projected like box()'s."""
    for ob in list(bpy.context.selected_objects):
        ob.select_set(False)
    me = bpy.data.meshes.new(name)
    me.from_pydata(V, [], F)
    me.validate()
    me.update()
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    o.location = at
    bpy.context.view_layer.objects.active = o
    o.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.mesh.normals_make_consistent(inside=False)
    bpy.ops.uv.cube_project(cube_size=0.8)
    bpy.ops.object.mode_set(mode="OBJECT")
    o.select_set(False)
    o.data.materials.append(mat)
    o.parent = parent
    return o


def wedge(name, r0, r1, a0, a1, z0, z1, mat, parent, k=4, at=(0, 0, 0)):
    """A ring segment from radius r0 to r1 and angle a0 to a1 (radians), z0 to z1: a step of a winding stair, or (r0 0,
    a full turn) a column; r1 may be (r1 at z0, r1 at z1) for a frustum."""
    rb, rt = r1 if isinstance(r1, tuple) else (r1, r1)
    V, F = [], []
    for i in range(k + 1):
        a = a0 + (a1 - a0) * i / k
        c, s = math.cos(a), math.sin(a)
        V += [(r0 * c, r0 * s, z0), (rb * c, rb * s, z0), (rt * c, rt * s, z1), (r0 * c, r0 * s, z1)]
    for i in range(k):
        b, n = 4 * i, 4 * (i + 1)
        F += [(b + 3, b + 2, n + 2, n + 3), (b, n, n + 1, b + 1), (b + 1, n + 1, n + 2, b + 2), (b, b + 3, n + 3, n)]
    F += [(0, 1, 2, 3), (4 * k + 3, 4 * k + 2, 4 * k + 1, 4 * k)]
    if r0 == 0 and abs(a1 - a0 - math.tau) < 1e-6:          # a full solid of turn: no inner face, no end caps
        V = [(0, 0, z0), (0, 0, z1)]
        for i in range(k):
            a = a0 + math.tau * i / k
            V += [(rb * math.cos(a), rb * math.sin(a), z0), (rt * math.cos(a), rt * math.sin(a), z1)]
        F = []
        for i in range(k):
            p, q = 2 + 2 * i, 2 + 2 * ((i + 1) % k)
            F += [(p, q, q + 1, p + 1), (0, q, p), (1, p + 1, q + 1)]
    return solid(name, V, F, mat, parent, at)


def glass_mat(name, rgb, glow, rough=0.08):
    m = flat_mat(name, rgb, rough)
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Emission Color"].default_value = (1.0, 0.8, 0.5, 1)
    b.inputs["Emission Strength"].default_value = glow
    return m


# ---- T112: the tavern's and the lighthouse's furniture, hewn and worn (T109's `rough_block`: bevelled arrises, uneven faces)
_WSEED = [100]


def wbox(name, x0, x1, y0, y1, z0, z1, mat, parent, bevel=0.01, jit=0.003, cuts=1):
    """lo_box's signature, a worn block: arrises chamfered, faces a little uneven, its own seed each."""
    _WSEED[0] += 1
    return rough_block(name, ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), (x1 - x0, y1 - y0, z1 - z0), mat, parent,
                       None, _WSEED[0], bevel=bevel, jit=jit, cuts=cuts)


def furn_root(name, angle):
    root = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(root)
    root.rotation_euler = (0, 0, math.radians(angle))
    return root


def boards_run(root, x0, x1, y0, y1, z0, z1, axis, mat, seed, lo=0.13, hi=0.27, bevel=0.008):
    """A panel of separate boards of varied width: axis "z" stands them upright side by side along x (the front, in the
    y0-y1 thickness), axis "x" lays them along x side by side across y (a top)."""
    rng = random.Random(seed)
    p = x0 if axis == "z" else y0
    end = x1 if axis == "z" else y1
    while p < end - 0.02:
        w = min(rng.uniform(lo, hi), end - p)
        if end - p - w < 0.07:
            w = end - p
        g = 0.004
        if axis == "z":
            wbox("board", p + g, p + w - g, y0 + rng.uniform(-0.004, 0.004), y1, z0 + rng.uniform(0, 0.015), z1 - rng.uniform(0, 0.02),
                 mat, root, bevel=bevel)
        else:
            wbox("board", x0 + rng.uniform(0, 0.01), x1 - rng.uniform(0, 0.01), p + g, p + w - g, z0, z1, mat, root, bevel=bevel + 0.004)
        p += w


def course_block(root, x0, x1, y0, y1, z0, z1, mat, seed, h=(0.14, 0.24), w=(0.2, 0.42)):
    """Dressed masonry: a wall panel laid in courses of stones of varied height and length, each its own hewn block."""
    rng = random.Random(seed)
    z = z0
    row = 0
    while z < z1 - 0.02:
        hh = min(rng.uniform(*h), z1 - z)
        if z1 - z - hh < 0.08:
            hh = z1 - z
        x = x0 - (0.0 if row % 2 else rng.uniform(0.05, 0.15))
        while x < x1 - 0.02:
            ww = rng.uniform(*w)
            a, b = max(x, x0), min(x + ww, x1)
            if x1 - b < 0.1:
                b = x1
            if b - a > 0.06:
                wbox("stone", a + 0.004, b - 0.004, y0 + rng.uniform(-0.012, 0.006), y1, z + 0.004, z + hh - 0.004, mat, root,
                     bevel=0.014, jit=0.006)
            x = b
        z += hh
        row += 1


def patina_mat(name, base, wear, rough=0.45, metal=0.9, scale=14.0):
    """Metal that has lived: `base` colour with patches of `wear` (verdigris, rust) by noise, rough where worn."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    co = nt.nodes.new("ShaderNodeTexCoord")
    n = nt.nodes.new("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = scale
    n.inputs["Detail"].default_value = 9.0
    n.inputs["Roughness"].default_value = 0.7
    r = nt.nodes.new("ShaderNodeValToRGB")
    r.color_ramp.elements[0].position, r.color_ramp.elements[1].position = 0.42, 0.62
    r.color_ramp.elements[0].color = (*base, 1)
    r.color_ramp.elements[1].color = (*wear, 1)
    nt.links.new(co.outputs["Object"], n.inputs["Vector"])
    nt.links.new(n.outputs["Fac"], r.inputs["Fac"])
    nt.links.new(r.outputs["Color"], b.inputs["Base Color"])
    rr = nt.nodes.new("ShaderNodeMapRange")
    rr.inputs["To Min"].default_value, rr.inputs["To Max"].default_value = rough, min(1.0, rough + 0.4)
    nt.links.new(n.outputs["Fac"], rr.inputs["Value"])
    nt.links.new(rr.outputs["Result"], b.inputs["Roughness"])
    b.inputs["Metallic"].default_value = metal
    return m


def ember_mat(name, heat=1.0):
    """Charred wood with embers glowing in its cracks (Voronoi edges), not a flat orange fill."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    co = nt.nodes.new("ShaderNodeTexCoord")
    v = nt.nodes.new("ShaderNodeTexVoronoi")
    v.feature = "DISTANCE_TO_EDGE"
    v.inputs["Scale"].default_value = 14.0
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 5.0
    nz.inputs["Detail"].default_value = 6.0
    nt.links.new(co.outputs["Object"], v.inputs["Vector"])
    nt.links.new(co.outputs["Object"], nz.inputs["Vector"])
    inv = nt.nodes.new("ShaderNodeMapRange")                  # small edge distance -> glowing crack
    inv.inputs["From Min"].default_value, inv.inputs["From Max"].default_value = 0.0, 0.05
    inv.inputs["To Min"].default_value, inv.inputs["To Max"].default_value = 1.0, 0.0
    inv.clamp = True
    nt.links.new(v.outputs["Distance"], inv.inputs["Value"])
    mul = nt.nodes.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    nt.links.new(inv.outputs["Result"], mul.inputs[0])
    nt.links.new(nz.outputs["Fac"], mul.inputs[1])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (0.0, 0.0, 0.0, 1)
    ramp.color_ramp.elements[1].color = (1.0, 0.16, 0.02, 1)
    nt.links.new(mul.outputs[0], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], b.inputs["Emission Color"])
    b.inputs["Emission Strength"].default_value = 1.1 * heat
    b.inputs["Base Color"].default_value = (0.012, 0.01, 0.009, 1)
    b.inputs["Roughness"].default_value = 0.95
    return m


def grainy(name, tint, stain=0.65, scale=13.0):
    """T112 round 2: the planks' photo with fine stains and little greying, so it never reads as a flat fill."""
    return tinted_mat(name, "weathered_brown_planks", tint, 0.85, grey=0.05, stain=stain, stain_scale=scale,
                      bands=((0.3, 0.0, (0.5, 0.46, 0.4), "mul", 0.1),))


def tav_wood(name="tw", dark=False):
    return grainy(name, (0.8, 0.66, 0.54) if dark else (1.15, 0.95, 0.78), 0.6)


def tav_stone(name="ts"):
    return tinted_mat(name, "rock_wall_08", (1.5, 1.4, 1.28), 0.95, grey=0.15, stain=0.4, stain_scale=6.0,
                      bands=((0.6, 1.5, (0.62, 0.58, 0.55), "mul", 0.12),))


def paint_mat(name, rgb, stain=0.55):
    """Faded, chipped paint over timber: the planks' photo under a dull colour, stained in patches."""
    return tinted_mat(name, "weathered_brown_planks", rgb, 0.8, grey=0.35, stain=stain, stain_scale=7.0,
                      bands=((0.25, 0.0, (0.55, 0.52, 0.48), "mul", 0.08),))


def build_bench(angle):
    """A plank bench 1.0 m long, 0.3 m deep, seat at 0.45 m, on two slab ends (bevelled, worn on its seat, scuffed feet)."""
    wood = grainy("bench", (0.95, 0.88, 0.8))
    root = furn_root("bench", angle)
    wbox("seat", -0.5, 0.5, -0.16, 0.16, 0.405, 0.455, wood, root, bevel=0.012, cuts=3)
    for x in (-0.38, 0.38):
        wbox("end", x - 0.03, x + 0.03, -0.15, 0.15, 0.0, 0.41, wood, root, bevel=0.012)
    wbox("rail", -0.38, 0.38, -0.02, 0.02, 0.27, 0.32, wood, root, bevel=0.008)


def build_hearth(big=False):
    """A stone fireplace against the wall (model +y is the wall): coursed, soot-stained stone, an oak mantel, iron
    fire-dogs and charred logs with embers. 1.6 m wide, 1.4 m to the mantel; big: the tavern's inglenook over three
    tiles (2.9 m, mantel at 1.65 m, the breast to 3 m). The flames are the game's own glow."""
    stone = tav_stone()
    sooty = tinted_mat("soot_stone", "rock_wall_08", (0.3, 0.28, 0.26), 1.0, stain=0.3)
    ash = flat_mat("ash", (0.05, 0.045, 0.04), 1.0)
    wood = tav_wood("hm", True)
    iron = patina_mat("hiron", (0.03, 0.03, 0.032), (0.16, 0.07, 0.035), 0.55, 0.7)
    ember = ember_mat("ember")
    root = furn_root("hearth", 45)
    if big:
        j, wd, mz, bz, bw, bt = 0.75, 1.3, 1.65, 3.0, 1.0, 1.15
        x0, y0, sl = 1.45, -0.35, 0.08
        logs = ((0.3, 0.2, 0.09, 1.15), (0.45, 0.2, 0.08, 1.07), (0.36, 0.36, 0.085, 0.99), (0.52, 0.34, 0.07, 0.91), (0.42, 0.5, 0.075, 0.83))
        dogs = (-0.45, 0.45)
        dz, dy, dh = 0.5, 0.2, 0.12
    else:
        j, wd, mz, bz, bw, bt = 0.45, 0.8, 1.4, 2.6, 0.65, 0.97
        x0, y0, sl = 0.95, -0.2, 0.07
        logs = ((0.36, 0.16, 0.07, 0.72), (0.46, 0.16, 0.06, 0.72), (0.4, 0.3, 0.065, 0.72))
        dogs = (-0.3, 0.3)
        dz, dy, dh = 0.4, 0.28, 0.1
    wbox("slab", -x0, x0, y0, 0.7, 0.0, sl, stone, root, bevel=0.02, jit=0.006)
    course_block(root, -wd, -j, 0.05 if big else 0.1, 0.7, sl, mz, stone, 11)
    course_block(root, j, wd, 0.05 if big else 0.1, 0.7, sl, mz, stone, 12)
    wbox("lintel", -wd, wd, 0.05 if big else 0.1, 0.7, bt, mz, stone, root, bevel=0.02, jit=0.006, cuts=3)
    wbox("back", -j, j, 0.62, 0.7, sl, bt, sooty, root, bevel=0.01, jit=0.006)
    wbox("hearthstone", -j, j, 0.1, 0.62, sl, sl + 0.03, sooty, root, bevel=0.01)
    wbox("ashbed", -j * 0.8, j * 0.8, 0.22, 0.6, sl + 0.03, sl + 0.07, ash, root, bevel=0.02, jit=0.01)
    wbox("mantel", -x0, x0, 0.0 if big else 0.02, 0.7, mz, mz + 0.09, wood, root, bevel=0.016, cuts=3)
    course_block(root, -bw, bw, 0.2 if big else 0.25, 0.7, mz + 0.09, bz, stone, 13, h=(0.2, 0.34), w=(0.3, 0.55))
    for sx in dogs:
        wbox("dog", sx - 0.03, sx + 0.03, dy, dy + 0.06, sl, dz, iron, root, bevel=0.008)
        wbox("dogfoot", sx - 0.03, sx + 0.03, dy, dy + 0.35, sl, sl + dh * 0.4, iron, root, bevel=0.008)
    for i, (y, z, r, ln) in enumerate(logs):
        z = z + sl * 0.5
        c = rough_block("log", (0.05 * (i % 2), y, z), (ln, r * 2, r * 2), ember, root,
                        Matrix.Rotation(0.05 * i, 3, "X"), 40 + i, bevel=r * 0.5, jit=0.012, cuts=4)


def build_counter(angle, mugs=False):
    """A serving counter 2.6 m long, 0.6 m deep, plank top at 1.05 m (the hero's hip): a front of separate upright boards
    of varied width, a darker scuffed plinth, a top of laid boards with a worn, dished edge, a foot rail of worn iron, a jug on
    top. Front is model -y. mugs: the tavern's bar, with tankards and bottles on it too."""
    wood = tav_wood("cwood")
    dark = tav_wood("cdark", True)
    iron = patina_mat("ciron", (0.03, 0.03, 0.032), (0.17, 0.08, 0.04), 0.5, 0.7)
    root = furn_root("counter", angle)
    wbox("frame", -1.3, 1.3, -0.24, 0.28, 0.06, 0.95, dark, root, bevel=0.01)
    boards_run(root, -1.3, 1.3, -0.285, -0.24, 0.07, 0.95, "z", wood, 21, 0.1, 0.3, bevel=0.012)
    wbox("plinth", -1.3, 1.3, -0.31, -0.24, 0.0, 0.1, dark, root, bevel=0.016, jit=0.005, cuts=4)    # scuffed, kicked
    for x in (-1.3, 1.3):
        wbox("post", x - 0.03, x + 0.03, -0.29, 0.29, 0.0, 0.96, dark, root, bevel=0.012)
    boards_run(root, -1.38, 1.38, -0.4, 0.34, 0.95, 1.05, "x", wood, 22, 0.14, 0.25, bevel=0.01)
    wbox("lip", -1.38, 1.38, -0.405, -0.38, 0.93, 0.95, dark, root, bevel=0.008)
    wbox("rail", -1.25, 1.25, -0.4, -0.355, 0.18, 0.225, iron, root, bevel=0.01)
    if mugs:
        pewter = patina_mat("pewter", (0.2, 0.2, 0.21), (0.1, 0.1, 0.1), 0.4, 0.9)
        mwood = flat_mat("mwood", (0.16, 0.08, 0.035), 0.6)
        foam = flat_mat("foam", (0.6, 0.52, 0.36), 0.9)
        glass = flat_mat("glass", (0.012, 0.05, 0.02), 0.15)
        for x, y in ((-0.95, -0.12), (-0.78, 0.02), (0.15, -0.1), (0.42, 0.05)):
            tavern_mug(x, y, 1.05, root, pewter, mwood, foam)
        for x, y in ((-0.35, 0.12), (-0.24, 0.16)):
            bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.035, depth=0.2, location=(x, y, 1.15))
            b = bpy.context.active_object
            b.data.materials.append(glass)
            b.parent = root
            bpy.ops.mesh.primitive_cylinder_add(vertices=10, radius=0.013, depth=0.09, location=(x, y, 1.29))
            n = bpy.context.active_object
            n.data.materials.append(glass)
            n.parent = root
    bpy.context.view_layer.update()
    a = math.radians(angle)
    place("jug_01", 0.8 * math.cos(a), 0.8 * math.sin(a), 70, 1.0, None, 1.05)


def build_piano():
    """An old upright piano against the wall (model +y is the wall), real size: 1.48 m wide, 1.25 m tall, the keys at
    0.72 m: a darkened, worn case of bevelled panels (the planks' grain, scuffed at the foot and the lid's corners),
    ivory keys, a sheet on the desk, dulled brass pedals. Front is model -y."""
    wood = grainy("pwood", (0.7, 0.48, 0.34), 0.7, 16.0)
    dark = grainy("pdark", (0.4, 0.29, 0.22), 0.6, 16.0)
    ebony = flat_mat("pebony", (0.008, 0.008, 0.009), 0.35)
    brass = patina_mat("pbrass", (0.3, 0.19, 0.06), (0.1, 0.12, 0.07), 0.4, 0.9)
    paper = flat_mat("ppaper", (0.42, 0.37, 0.27), 0.9)
    keys = image_mat("pkeys", piano_keys(), 0.45)
    root = furn_root("piano", 45)
    wbox("plinth", -0.74, 0.74, 0.12, 0.5, 0.0, 0.07, dark, root, bevel=0.012, jit=0.004)
    wbox("body", -0.68, 0.68, 0.16, 0.5, 0.07, 1.2, wood, root, bevel=0.012, cuts=4)
    for s in (-1, 1):
        wbox("side", 0.68 if s > 0 else -0.74, 0.74 if s > 0 else -0.68, 0.14, 0.5, 0.0, 1.2, wood, root, bevel=0.012, cuts=4)
        x0, x1 = (0.66, 0.74) if s > 0 else (-0.74, -0.66)
        wbox("arm", x0, x1, -0.14, 0.16, 0.62, 0.78, wood, root, bevel=0.01)
        wbox("leg", x0 + 0.01, x1 - 0.01, -0.12, -0.05, 0.07, 0.62, wood, root, bevel=0.01)
        wbox("toe", x0 - 0.01, x1 + 0.01, -0.15, 0.16, 0.0, 0.07, dark, root, bevel=0.012, jit=0.005)
    wbox("panel", -0.66, 0.66, 0.1, 0.16, 0.8, 1.17, wood, root, bevel=0.012)
    for sx in (-0.33, 0.33):          # two raised panels
        wbox("fielded", sx - 0.28, sx + 0.28, 0.085, 0.11, 0.86, 1.12, dark, root, bevel=0.01)
    wbox("moulding", -0.75, 0.75, 0.11, 0.17, 1.16, 1.2, dark, root, bevel=0.012)
    wbox("lid", -0.77, 0.77, 0.1, 0.52, 1.2, 1.25, wood, root, bevel=0.012, cuts=4)
    wbox("kneeboard", -0.66, 0.66, 0.12, 0.16, 0.07, 0.62, wood, root, bevel=0.01)
    wbox("keybed", -0.66, 0.66, -0.14, 0.16, 0.62, 0.69, dark, root, bevel=0.01)
    wbox("keyslip", -0.66, 0.66, -0.15, -0.13, 0.63, 0.705, wood, root, bevel=0.008)
    wbox("nameboard", -0.66, 0.66, 0.1, 0.14, 0.69, 0.8, wood, root, bevel=0.01)
    z = 0.715
    quad("keys", [(-0.62, -0.13, z), (0.62, -0.13, z), (0.62, 0.1, z), (-0.62, 0.1, z)],
         [(0, 0), (1, 0), (1, 1), (0, 1)], keys, root)
    lo_box("keyfronts", -0.62, 0.62, -0.135, -0.13, 0.69, z, keys, root)
    wk = 1.24 / 52
    for k in range(51):
        if "ABCDEFG"[k % 7] in "ACDFG":
            cx = -0.62 + (k + 1) * wk
            lo_box("black", cx - 0.3 * wk, cx + 0.3 * wk, -0.03, 0.1, z, z + 0.02, ebony, root)
    desk = wbox("desk", -0.36, 0.36, 0.07, 0.1, 0.83, 1.03, wood, root, bevel=0.006)
    desk.rotation_euler = (math.radians(-12), 0, 0)
    sheet = lo_box("sheet", -0.24, 0.24, 0.062, 0.07, 0.86, 1.02, paper, root)
    sheet.rotation_euler = (math.radians(-12), 0, 0)
    for px_ in (-0.07, 0.0, 0.07):
        wbox("pedal", px_ - 0.018, px_ + 0.018, -0.02, 0.12, 0.05, 0.065, brass, root, bevel=0.006)
    for s in (-0.5, 0.5):
        wbox("hinge", s - 0.03, s + 0.03, 0.095, 0.105, 0.785, 0.8, brass, root, bevel=0.004)


def stock_shelves(root, x0, x1, y0, y1, zs, seed, depth_front):
    """Things on shelves: crocks, jars, bottles, a few books, small sacks, each row different."""
    rng = random.Random(seed)
    clay = tinted_mat("crock", "weathered_brown_planks", (0.9, 0.5, 0.3), 0.7, stain=0.5)
    glass = flat_mat("sglass", (0.015, 0.04, 0.02), 0.15)
    cloth = tinted_mat("scloth", "hessian_230", (0.7, 0.62, 0.5), 0.95, grey=0.2, stain=0.4)
    bookm = [paint_mat("book%d" % i, c, 0.4) for i, c in enumerate(((0.45, 0.18, 0.15), (0.22, 0.3, 0.2), (0.3, 0.24, 0.16), (0.2, 0.22, 0.32)))]
    for zi, z in enumerate(zs):
        x = x0 + 0.05
        while x < x1 - 0.08:
            y = (y0 + y1) / 2 + rng.uniform(-0.02, 0.02)
            kind = rng.choice(("crock", "bottle", "books", "jar", "sack", "gap"))
            if kind == "crock":
                r, h = rng.uniform(0.045, 0.07), rng.uniform(0.1, 0.17)
                cyl("crock", (x + r, y, z + h / 2), r, h, clay, root, verts=12)
                x += 2 * r + 0.03
            elif kind == "bottle":
                r, h = rng.uniform(0.028, 0.038), rng.uniform(0.18, 0.26)
                cyl("bottle", (x + r, y, z + h / 2), r, h, glass, root, verts=10)
                cyl("neck", (x + r, y, z + h + 0.03), r * 0.4, 0.07, glass, root, verts=8)
                x += 2 * r + 0.02
            elif kind == "books":
                for _ in range(rng.randint(2, 4)):
                    w, h = rng.uniform(0.03, 0.055), rng.uniform(0.16, 0.24)
                    wbox("book", x, x + w, y - 0.09, y + 0.09, z, z + h, rng.choice(bookm), root, bevel=0.004, jit=0.001, cuts=0)
                    x += w + 0.003
                x += 0.02
            elif kind == "jar":
                r, h = rng.uniform(0.04, 0.055), rng.uniform(0.09, 0.14)
                cyl("jar", (x + r, y, z + h / 2), r, h, glass, root, verts=12)
                cyl("lid", (x + r, y, z + h + 0.01), r * 1.05, 0.02, clay, root, verts=12)
                x += 2 * r + 0.03
            elif kind == "sack":
                w, h = rng.uniform(0.12, 0.2), rng.uniform(0.1, 0.16)
                wbox("sack", x, x + w, y - 0.1, y + 0.1, z, z + h, cloth, root, bevel=0.035, jit=0.008, cuts=2)
                x += w + 0.02
            else:
                x += rng.uniform(0.06, 0.14)


def build_shelf_unit(root, w, d, h, shelves, wood, seed):
    for sx in (-w / 2, w / 2 - 0.03):
        wbox("side", sx, sx + 0.03, -d / 2, d / 2, 0.0, h, wood, root, bevel=0.008)
    for z in shelves:
        wbox("shelf", -w / 2, w / 2, -d / 2 + 0.01, d / 2, z, z + 0.025, wood, root, bevel=0.007, cuts=2)
    wbox("back", -w / 2, w / 2, d / 2 - 0.015, d / 2, 0.0, h, wood, root, bevel=0.004, cuts=0)
    wbox("top", -w / 2 - 0.02, w / 2 + 0.02, -d / 2 - 0.02, d / 2 + 0.01, h, h + 0.03, wood, root, bevel=0.01, cuts=2)


def build_shelf():
    """T112: a worn open bookcase, 1.0 m wide, 0.35 m deep, 1.8 m tall, its shelves stocked (crocks, jars, bottles, books, sacks)."""
    wood = old_timber("shelf", (0.72, 0.62, 0.54), 0.25, 0.4, 0.35)
    root = furn_root("shelf", -45)
    build_shelf_unit(root, 1.0, 0.35, 1.8, (0.12, 0.5, 0.88, 1.26, 1.62), wood, 31)
    stock_shelves(root, -0.47, 0.47, -0.17, 0.17, (0.145, 0.525, 0.905, 1.285, 1.645), 32, 0.17)


def build_wallshelf():
    """T112: a painted cupboard 1.0 m wide, 0.4 m deep, 1.1 m tall: faded chipped paint, two doors with iron strap hinges, worn
    plinth and top, an open shelf above stocked with a few crocks and a jug."""
    paint = paint_mat("cab", (0.7, 0.74, 0.68), 0.6)
    wood = old_timber("cabw", (0.7, 0.6, 0.5), 0.25, 0.45, 0.3)
    iron = patina_mat("cabiron", (0.03, 0.03, 0.032), (0.16, 0.07, 0.035), 0.55, 0.7)
    root = furn_root("wallshelf", -45)
    wbox("carcase", -0.5, 0.5, -0.17, 0.2, 0.08, 1.0, paint, root, bevel=0.01, cuts=3)
    wbox("plinth", -0.51, 0.51, -0.18, 0.2, 0.0, 0.1, wood, root, bevel=0.012, jit=0.005)
    wbox("top", -0.53, 0.53, -0.2, 0.21, 1.0, 1.045, wood, root, bevel=0.012, cuts=3)
    for sx in (-0.245, 0.245):
        wbox("door", sx - 0.225, sx + 0.225, -0.2, -0.17, 0.14, 0.94, paint, root, bevel=0.012, cuts=2)
        wbox("panel", sx - 0.15, sx + 0.15, -0.215, -0.2, 0.26, 0.82, paint, root, bevel=0.012, cuts=1)
        for z in (0.3, 0.78):
            wbox("strap", sx - 0.2 if sx < 0 else sx - 0.02, sx + 0.02 if sx < 0 else sx + 0.2, -0.218, -0.2, z - 0.015, z + 0.015, iron, root, bevel=0.004, cuts=0)
        wbox("knob", sx + (0.19 if sx < 0 else -0.19) - 0.015, sx + (0.19 if sx < 0 else -0.19) + 0.015, -0.23, -0.215, 0.5, 0.56, iron, root, bevel=0.006, cuts=0)
    clay = tinted_mat("wcrock", "weathered_brown_planks", (0.9, 0.5, 0.3), 0.7, stain=0.5)
    cyl("crock", (0.3, 0.0, 1.045 + 0.07), 0.07, 0.14, clay, root, verts=12)
    cyl("crock2", (0.12, 0.05, 1.045 + 0.05), 0.05, 0.1, clay, root, verts=12)
    bpy.context.view_layer.update()
    a = math.radians(-45)
    place("jug_01", -0.18 * math.cos(a), -0.18 * math.sin(a), 20, 1.0, None, 1.045)


def build_table():
    """T112: the inn's table, 1.9 m long, 0.9 m across, 0.76 m high: laid planks of varied width, worn dished top with ring
    stains, scuffed feet, a stretcher; a coarse linen runner, dulled and stained, along it. Long along model x."""
    wood = old_timber("tbl", (0.62, 0.54, 0.47), 0.3, 0.45, 0.3)
    cloth = tinted_mat("linen", "poly_wool_herringbone", (0.62, 0.58, 0.5), 0.95, grey=0.4, stain=0.55, stain_scale=9.0)
    root = furn_root("table", 45)
    boards_run(root, -0.95, 0.95, -0.45, 0.45, 0.72, 0.76, "x", wood, 41, 0.14, 0.24, bevel=0.01)
    for x in (-0.8, 0.8):
        wbox("cleat", x - 0.04, x + 0.04, -0.4, 0.4, 0.66, 0.72, wood, root, bevel=0.01)
        for y in (-0.38, 0.38):
            wbox("leg", x - 0.045, x + 0.045, y - 0.045, y + 0.045, 0.0, 0.7, wood, root, bevel=0.012, jit=0.004, cuts=3)
    wbox("stretcher", -0.8, 0.8, -0.025, 0.025, 0.2, 0.26, wood, root, bevel=0.01)
    wbox("runner", -0.7, 0.7, -0.17, 0.17, 0.76, 0.768, cloth, root, bevel=0.003, jit=0.003, cuts=6)


def build_bench_settle():
    """T112: the inn's painted settle, 1.7 m long, 0.45 m deep, seat at 0.45 m, a high back: faded chipped paint worn through to
    the wood where it is sat on. Long along model x, back toward +y."""
    paint = tinted_mat("settle", "weathered_brown_planks", (0.7, 0.55, 0.45), 0.8, grey=0.0, stain=0.95, stain_scale=15.0,
                       bands=((0.35, 0.0, (0.45, 0.42, 0.38), "mul", 0.1),))
    wood = grainy("settlew", (0.95, 0.82, 0.7))
    root = furn_root("settle", 45)
    wbox("seat", -0.85, 0.85, -0.22, 0.22, 0.42, 0.47, wood, root, bevel=0.012, cuts=4)
    boards_run(root, -0.85, 0.85, 0.2, 0.23, 0.47, 1.0, "z", paint, 51, 0.1, 0.24, bevel=0.012)
    for x in (-0.84, 0.84):
        wbox("arm", x - 0.03, x + 0.03, -0.24, 0.24, 0.0, 0.7, paint, root, bevel=0.012, cuts=3)
    wbox("rail", -0.85, 0.85, -0.2, -0.16, 0.2, 0.25, paint, root, bevel=0.01)
    wbox("cap", -0.88, 0.88, 0.17, 0.25, 0.97, 1.01, wood, root, bevel=0.012)


def build_bed():
    """T112: a day bed 2.0 m long, 1.0 m wide: a hewn frame with turned-look posts and a low head and foot, a straw-ticking
    mattress and a coarse blanket, dulled and stained, a bolster. Long along model x, head toward +x."""
    wood = grainy("bed", (0.85, 0.7, 0.58))
    tick = tinted_mat("ticking", "hessian_230", (0.95, 0.85, 0.66), 0.95, grey=0.05, stain=0.7, stain_scale=16.0)
    wool = tinted_mat("blanket", "poly_wool_herringbone", (0.62, 0.36, 0.26), 0.95, grey=0.05, stain=0.7, stain_scale=18.0)
    linen = tinted_mat("bolster", "hessian_230", (0.9, 0.84, 0.7), 0.95, grey=0.1, stain=0.65, stain_scale=14.0)
    root = furn_root("bed", -45)
    wbox("rail_f", -1.0, 1.0, -0.5, -0.46, 0.2, 0.42, wood, root, bevel=0.012, cuts=3)
    wbox("rail_b", -1.0, 1.0, 0.46, 0.5, 0.2, 0.42, wood, root, bevel=0.012, cuts=3)
    for x in (-0.97, 0.97):
        for y in (-0.47, 0.47):
            wbox("post", x - 0.04, x + 0.04, y - 0.04, y + 0.04, 0.0, 0.8 if x > 0 else 0.62, wood, root, bevel=0.014, jit=0.004, cuts=3)
    wbox("head", 0.93, 1.01, -0.5, 0.5, 0.45, 0.82, wood, root, bevel=0.012, cuts=3)
    wbox("foot", -1.01, -0.93, -0.5, 0.5, 0.42, 0.64, wood, root, bevel=0.012, cuts=3)
    wbox("mattress", -0.92, 0.92, -0.46, 0.46, 0.36, 0.5, tick, root, bevel=0.05, jit=0.012, cuts=5)
    wbox("blanket", -0.9, 0.35, -0.48, 0.48, 0.5, 0.55, wool, root, bevel=0.02, jit=0.01, cuts=6)
    for k, (bx, by, bw) in enumerate(((-0.6, -0.1, 0.3), (-0.2, 0.15, 0.25), (-0.45, 0.3, 0.2))):     # the blanket's creases and folds
        wbox("fold", bx - bw / 2, bx + bw / 2, by - 0.12, by + 0.12, 0.55, 0.585, wool, root, bevel=0.012, jit=0.008, cuts=3)
    wbox("bolster", 0.45, 0.88, -0.3, 0.3, 0.5, 0.62, linen, root, bevel=0.06, jit=0.012, cuts=5)


def build_chair():
    """T112: a plain ladder-back chair 0.45 m square, seat at 0.46 m, back to 0.95 m: chipped faded paint, a worn seat. Faces model -y."""
    paint = paint_mat("chair", (0.6, 0.62, 0.58), 0.6)
    wood = old_timber("chairw", (0.72, 0.62, 0.52), 0.25, 0.45, 0.3)
    root = furn_root("chair", -45)
    for x in (-0.19, 0.19):
        wbox("legf", x - 0.025, x + 0.025, -0.2 - 0.025, -0.2 + 0.025, 0.0, 0.45, paint, root, bevel=0.008, cuts=2)
        wbox("legb", x - 0.025, x + 0.025, 0.2 - 0.025, 0.2 + 0.025, 0.0, 0.95, paint, root, bevel=0.008, cuts=3)
    wbox("seat", -0.23, 0.23, -0.24, 0.23, 0.43, 0.47, wood, root, bevel=0.01, cuts=3)
    for z in (0.64, 0.78, 0.9):
        wbox("slat", -0.19, 0.19, 0.185, 0.215, z - 0.03, z + 0.03, paint, root, bevel=0.006, cuts=2)
    wbox("rung", -0.19, 0.19, -0.2 - 0.012, -0.2 + 0.012, 0.2, 0.23, paint, root, bevel=0.005, cuts=1)


def build_lh_stair():
    """T100b, T112: the lighthouse's newel stair standing free in the storey room: a stone column 0.6 m across and 2.8 m up
    (the walls' cut), thirteen cast-iron treads 0.85 m long winding up round it nearly a full turn, 0.19 m a rise, each a thin
    plate cantilevered from the column with open risers ("slimmer, open", kept), an iron handrail on balusters round their outer
    edge. T112: the iron rusted, the treads worn bright where feet fall, the column coursed damp stone. The lowest step faces grid
    +x (the room's east walk, where the portal is); the stair climbs away from the camera and goes on up through the storey's ceiling."""
    stone = tav_stone("lhstone")
    iron = patina_mat("lhiron", (0.035, 0.035, 0.04), (0.2, 0.085, 0.04), 0.65, 0.6, 11.0)
    plate = patina_mat("lhplate", (0.12, 0.115, 0.11), (0.24, 0.1, 0.05), 0.55, 0.6, 7.0)
    bright = flat_mat("lhworn", (0.2, 0.19, 0.18), 0.35)
    bright.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = 0.8
    root = bpy.data.objects.new("lhstair", None)
    bpy.context.scene.collection.objects.link(root)
    R0, R1, RISE, N, A = 0.28, 1.15, 0.19, 13, math.radians(26)
    foot = math.radians(-45)
    wedge("plinth", 0, (0.42, 0.38), 0, math.tau, 0.0, 0.2, stone, root, k=28)
    wedge("column", 0, 0.3, 0, math.tau, 0.2, 2.8, stone, root, k=28)
    for zc in (0.5, 0.9, 1.3, 1.7, 2.1, 2.5):                    # course lines: a slightly proud ring at each bed
        wedge("course", 0, 0.312, 0, math.tau, zc - 0.012, zc + 0.012, stone, root, k=28)
    rng = random.Random(7)
    for i in range(N):
        a0 = foot + (i - 0.5) * A
        z1 = (i + 1) * RISE
        wedge("step%d" % i, R0, R1, a0 + 0.02, a0 + A - 0.05, z1 - 0.045, z1, plate, root, k=3)
        wedge("worn%d" % i, 0.5 + rng.uniform(0, 0.06), 1.0 - rng.uniform(0, 0.1), a0 + 0.05, a0 + A - 0.08, z1 - 0.001, z1 + 0.003, bright, root, k=3)
        wedge("rib%d" % i, R0, R1 - 0.1, a0 + A * 0.45, a0 + A * 0.55, z1 - 0.13, z1 - 0.045, iron, root, k=1)
    cu = bpy.data.curves.new("rail", "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = 0.022
    cu.bevel_resolution = 2
    sp = cu.splines.new("POLY")
    n = N * 4
    sp.points.add(n)
    RR = R1 - 0.05
    for j in range(n + 1):
        t = j / n
        phi = foot - 0.5 * A + t * N * A
        sp.points[j].co = (RR * math.cos(phi), RR * math.sin(phi), RISE * (0.5 + t * N) + 0.92, 1)
    rail = bpy.data.objects.new("rail", cu)
    bpy.context.scene.collection.objects.link(rail)
    rail.data.materials.append(iron)
    rail.parent = root
    for i in range(N):
        phi = foot + i * A
        z1 = (i + 1) * RISE
        wedge("baluster%d" % i, 0, 0.014, 0, math.tau, z1, RISE * (1 + i) + 0.92, iron, root, k=6,
              at=(RR * math.cos(phi), RR * math.sin(phi), 0))


def build_lens():
    """T100b, T112: the lamp and its lens in the middle of the light room: a cast-iron pedestal, the lens on it, a beehive of
    glass prism rings in brass frames, the belt round its middle, a brass cap and the lamp's chimney. 1.5 m across, 1.7 m high
    on a 0.8 m pedestal, 3 m to the chimney's top ("Lens bigger", kept). T112: each band is a stack of stepped prism rings
    (a Fresnel's sawtooth), the brass dulled and greened, the iron rusted at the foot. The lamp's light is the game's own."""
    iron = patina_mat("lniron", (0.035, 0.036, 0.04), (0.18, 0.08, 0.04), 0.6, 0.6, 9.0)
    brass = patina_mat("brass", (0.3, 0.19, 0.06), (0.1, 0.16, 0.1), 0.38, 0.9, 16.0)
    hi = glass_mat("lens_hi", (0.2, 0.28, 0.26), 0.3)
    lo = glass_mat("lens_lo", (0.07, 0.11, 0.11), 0.04, 0.05)
    root = bpy.data.objects.new("lens", None)
    bpy.context.scene.collection.objects.link(root)
    wedge("foot", 0, (0.52, 0.48), 0, math.tau, 0.0, 0.12, iron, root, k=16)
    wedge("pedestal", 0, (0.36, 0.32), 0, math.tau, 0.12, 0.72, iron, root, k=16)
    wedge("pedring", 0, 0.38, 0, math.tau, 0.4, 0.44, iron, root, k=16)
    wedge("table", 0, 0.62, 0, math.tau, 0.72, 0.82, iron, root, k=16)
    wedge("rim", 0, 0.64, 0, math.tau, 0.8, 0.84, brass, root, k=24)
    bands = [(0.84, 0.98, 0.34, 0.5), (0.98, 1.14, 0.5, 0.64), (1.14, 1.28, 0.64, 0.72)]
    bands += [(1.28 + 0.12 * i, 1.4 + 0.12 * i, 0.74, 0.74) for i in range(6)]
    bands += [(2.0, 2.14, 0.72, 0.64), (2.14, 2.28, 0.64, 0.5), (2.28, 2.4, 0.5, 0.34), (2.4, 2.5, 0.34, 0.18)]
    for i, (z0, z1, r0, r1) in enumerate(bands):
        steps = 4                                               # stepped prism rings: each a short sawtooth
        for s in range(steps):
            za = z0 + (z1 - z0) * s / steps
            zb = z0 + (z1 - z0) * (s + 1) / steps - 0.006
            ra = r0 + (r1 - r0) * s / steps
            rb = r0 + (r1 - r0) * (s + 1) / steps
            sag = 0.012 if r0 != r1 else 0.0
            wedge("prism%d_%d" % (i, s), 0, (ra, rb + sag), 0, math.tau, za, zb, hi if (i + s) % 2 == 0 else lo, root, k=40)
    for z in (1.27, 2.01):
        wedge("hoop", 0, 0.775, 0, math.tau, z - 0.025, z + 0.025, brass, root, k=40)
    for i in range(10):
        a = i * math.tau / 10
        wedge("bar%d" % i, 0, 0.02, 0, math.tau, 0.84, 2.46, brass, root, k=6, at=(0.752 * math.cos(a), 0.752 * math.sin(a), 0))
    wedge("capring", 0, 0.3, 0, math.tau, 2.5, 2.52, brass, root, k=24)
    wedge("cap", 0, (0.2, 0.07), 0, math.tau, 2.52, 2.64, brass, root, k=16)
    wedge("chimney", 0, 0.04, 0, math.tau, 2.64, 3.0, iron, root, k=8)


def rng_w(k):
    return (0.92, 1.0, 0.96, 1.04)[k % 4]


def build_hatch():
    """T100b: where the stair comes up into the light room: a square opening 0.9 m across in the floor, framed in
    timber, its top treads going down away from the camera into the dark, lit faintly from the room below. The
    floor round it is a holdout (the game's own floor shows); the scene's hidden ground plane keeps the sun out of
    the well, so only the light below reaches the treads."""
    hold = bpy.data.materials.new("holdout")
    hold.use_nodes = True
    nt = hold.node_tree
    for nd in list(nt.nodes):
        nt.nodes.remove(nd)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(nt.nodes.new("ShaderNodeHoldout").outputs[0], out.inputs["Surface"])
    wood = plank_mat()
    well = flat_mat("well", (0.03, 0.028, 0.025), 0.95)
    tread = image_mat("htread", os.path.join(ROOT, "tiles", "saltmere", "stone_top.png"), 0.9)
    root = bpy.data.objects.new("hatch", None)
    bpy.context.scene.collection.objects.link(root)
    root.rotation_euler = (0, 0, math.radians(45))
    H, F, Z = 0.45, 1.8, 0.001
    uv = [(0, 0), (1, 0), (1, 1), (0, 1)]
    for nm, pts in (("hs", [(-F, -F), (F, -F), (F, -H), (-F, -H)]), ("hn", [(-F, H), (F, H), (F, F), (-F, F)]),
                    ("hw", [(-F, -H), (-H, -H), (-H, H), (-F, H)]), ("he", [(H, -H), (F, -H), (F, H), (H, H)])):
        o = quad(nm, [(x, y, Z) for x, y in pts], uv, hold, root)
        o.visible_shadow = o.visible_diffuse = o.visible_glossy = o.visible_transmission = False
    T = 0.09
    for k, (nm, p0, p1, w) in enumerate((("trim_s", (-H - T, -H - T / 2), (H + T, -H - T / 2), T), ("trim_n", (-H - T, H + T / 2), (H + T, H + T / 2), T),
                                         ("trim_w", (-H - T / 2, -H), (-H - T / 2, H), T), ("trim_e", (H + T / 2, -H), (H + T / 2, H), T))):
        beam(nm, (*p0, 0.0125), (*p1, 0.0125), w * rng_w(k), 0.05, wood, root, seed=70 + k, bevel=0.012, jit=0.006, cuts=5)
    for nm, b in (("ws", (-H, H, -H - 0.05, -H)), ("wn", (-H, H, H, H + 0.05)),
                  ("ww", (-H - 0.05, -H, -H, H)), ("we", (H, H + 0.05, -H, H))):
        lo_box(nm, *b, -1.8, 0.0, well, root)
    for k in range(3):                 # 0.15 m a rise, 0.3 m a tread: shallower than the camera, so all three show
        lo_box("tread%d" % k, -H, H, -H + 0.3 * k, -H + 0.3 * (k + 1), -1.8, -0.15 * (k + 1), tread, root)
    li = bpy.data.lights.new("below", "POINT")
    li.energy = 6.0
    li.color = (1.0, 0.72, 0.42)
    lo = bpy.data.objects.new("below", li)
    bpy.context.scene.collection.objects.link(lo)
    lo.parent = root
    lo.location = (0.0, H - 0.05, -0.3)


# ---- T111: the outdoor props and the shore's small things, rebuilt from worn photographed timber and CC0 rock scans
# (STYLE.md rules 1 and 5: nothing a bare box). `rough_block` is the one hewn piece: a bevelled, uneven block whose
# vertices are in the prop's own frame (so tinted_mat's height bands read the prop's z), planks' grain along its length.
import bmesh
from mathutils import noise as mnoise


def old_timber(name="timber", tint=(0.8, 0.76, 0.7), grey=0.35, stain=0.32, damp=0.45):
    """The planks' photo, silvered and stained, damp and darker at the foot."""
    return tinted_mat(name, "weathered_brown_planks", tint, 0.88, grey=grey, stain=stain,
                      bands=((damp, 0.0, (0.5, 0.46, 0.4), "mul", 0.1), (0.5, 0.0, (0.42, 0.68, 0.34), "mul", 0.1)))


def rough_block(name, centre, size, mat, parent, basis=None, seed=1, bevel=0.012, jit=0.004, cuts=2, taper=None,
                tex_m=0.9):
    """A hewn block `size` (x, y, z in its own axes) at `centre`, its axes the columns of `basis` (a 3x3 Matrix):
    arrises chamfered `bevel`, faces and corners pushed about by `jit` (low-frequency noise and a little jitter),
    `taper(f)` -> scale of its section at f 0..1 along z; the photo's grain runs along its longest side."""
    rng = random.Random(seed)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co.x *= size[0]
        v.co.y *= size[1]
        v.co.z *= size[2]
    if bevel > 0:
        b = min(bevel, min(size) * 0.3)
        bmesh.ops.bevel(bm, geom=bm.edges[:], offset=b, segments=1, affect="EDGES")
    if cuts:
        bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=cuts, use_grid_fill=True)
    off = Vector((rng.uniform(0, 50), rng.uniform(0, 50), rng.uniform(0, 50)))
    for v in bm.verts:
        p = v.co.copy()
        if taper:
            k = taper(p.z / size[2] + 0.5)
            v.co.x *= k
            v.co.y *= k
        n = Vector((mnoise.noise(p * 3.1 + off), mnoise.noise(p * 3.1 + off + Vector((9, 0, 0))),
                    mnoise.noise(p * 3.1 + off + Vector((0, 9, 0)))))
        v.co += n * jit * 1.6 + Vector((rng.uniform(-jit, jit), rng.uniform(-jit, jit), rng.uniform(-jit, jit))) * 0.5
    bm.normal_update()
    uvl = bm.loops.layers.uv.new("UV")
    long = max(range(3), key=lambda i: size[i])
    du, dv = rng.random(), rng.random()
    for f in bm.faces:
        n = f.normal
        dom = max(range(3), key=lambda i: abs(n[i]))
        a, b2 = [i for i in range(3) if i != dom]
        ua, va = (a, b2) if (a == long or (b2 != long and size[a] >= size[b2])) else (b2, a)
        for l in f.loops:
            l[uvl].uv = (l.vert.co[ua] / tex_m + du, l.vert.co[va] / tex_m + dv)
    m3 = basis if basis is not None else Matrix.Identity(3)
    c = Vector(centre)
    for v in bm.verts:
        v.co = m3 @ v.co + c
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = False
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    o.data.materials.append(mat)
    o.parent = parent
    return o


def beam(name, p0, p1, w, d, mat, parent, seed=1, up=(0, 0, 1), **kw):
    """A hewn timber from p0 to p1 (w across, d deep)."""
    p0, p1 = Vector(p0), Vector(p1)
    ex = (p1 - p0).normalized()
    ey = Vector(up).cross(ex)
    if ey.length < 1e-3:
        ey = Vector((1, 0, 0)).cross(ex)
    ey.normalize()
    ez = ex.cross(ey)
    basis = Matrix(((ex.x, ey.x, ez.x), (ex.y, ey.y, ez.y), (ex.z, ey.z, ez.z)))
    return rough_block(name, (p0 + p1) / 2, ((p1 - p0).length, w, d), mat, parent, basis, seed, **kw)


def post(name, foot, h, w, mat, parent, seed=1, tip=0.0, lean=0.0, **kw):
    """An upright hewn post of section w x w from foot (x, y, z) up h metres; `tip` narrows its last fraction."""
    taper = (lambda f: 1.0 if f < 1 - tip else max(0.35, 1 - 0.65 * (f - (1 - tip)) / tip)) if tip else None
    basis = Matrix.Rotation(math.radians(lean), 3, "Y") @ Matrix.Rotation(math.radians(lean * 0.6), 3, "X") if lean else None
    return rough_block(name, (foot[0], foot[1], foot[2] + h / 2), (w, w, h), mat, parent, basis, seed=seed, taper=taper, **kw)


def worn_iron(name="iron"):
    return tinted_mat(name, "weathered_brown_planks", (0.1, 0.075, 0.06), 0.55, stain=0.5, stain_scale=9.0)


_SCANS = {}


def scan(asset, size, at, root, yaw=0.0, tilt=(0.0, 0.0), mat=None, sink=0.0):
    """A CC0 Poly Haven rock scan stretched to `size` (x, y, z m: its own axes, its base on z), stood at `at` in
    root's frame, turned yaw degrees about z and tilted (degrees about x, y); the first of an asset is imported,
    the rest copy its meshes. `mat` replaces its material. Returns the group's empty."""
    grp = None
    t = _SCANS.get(asset)
    try:
        if t is not None and bpy.data.objects.get(t.name) is t:
            grp = bpy.data.objects.new("grp_" + asset, None)
            bpy.context.scene.collection.objects.link(grp)

            def cp(o, par):
                for ch in o.children:
                    c2 = ch.copy()
                    c2.parent = par
                    c2.matrix_parent_inverse = ch.matrix_parent_inverse.copy()
                    bpy.context.scene.collection.objects.link(c2)
                    cp(ch, c2)
            cp(t, grp)
            dims = _SCANS[asset + "#d"]
        else:
            raise ReferenceError
    except ReferenceError:
        place(asset, 0, 0, 0, 1.0)
        grp = [o for o in bpy.data.objects if o.name.startswith("grp_" + asset) and o.parent is None][-1]
        grp.rotation_euler = (0, 0, 0)
        bpy.context.view_layer.update()
        ms = [o for o in bpy.data.objects if o.type == "MESH" and o.parent is not None]
        mine = [o for o in ms if o.parent is grp or (o.parent and o.parent.parent is grp)]
        pts = [o.matrix_world @ Vector(c) for o in mine for c in o.bound_box]
        dims = (max(p.x for p in pts) - min(p.x for p in pts), max(p.y for p in pts) - min(p.y for p in pts),
                max(p.z for p in pts) - min(p.z for p in pts))
        _SCANS[asset], _SCANS[asset + "#d"] = grp, dims
        for o in mine:                                   # the scans' reds calmed to grey-brown stone
            for sl in o.material_slots:
                nt = sl.material.node_tree if sl.material else None
                bsdf = nt and nt.nodes.get("Principled BSDF")
                if bsdf and bsdf.inputs["Base Color"].links:
                    src = bsdf.inputs["Base Color"].links[0].from_socket
                    hs = nt.nodes.new("ShaderNodeHueSaturation")
                    hs.inputs["Saturation"].default_value = 0.3
                    hs.inputs["Value"].default_value = 1.55
                    nt.links.new(src, hs.inputs["Color"])
                    nt.links.new(hs.outputs["Color"], bsdf.inputs["Base Color"])
        t = None
    grp.parent = root
    grp.scale = (size[0] / dims[0], size[1] / dims[1], size[2] / dims[2])
    grp.rotation_euler = (math.radians(tilt[0]), math.radians(tilt[1]), math.radians(yaw))
    grp.location = (at[0], at[1], at[2] - sink)
    if mat is not None:
        for o in bpy.data.objects:
            if o.type == "MESH" and o.parent is not None and (o.parent is grp or o.parent.parent is grp):
                o.data = o.data.copy()
                o.data.materials.clear()
                o.data.materials.append(mat)
    bpy.context.view_layer.update()
    return grp


STONES = ("boulder_01", "rock_07", "coast_rocks_05")


def rubble(root, rng, n, r0, r1, size, seed_assets=("boulder_01", "rock_07"), mat=None, z=0.0):
    """n scanned stones scattered between radii r0 and r1, each size[0]..size[1] long, squat and set into the ground."""
    for i in range(n):
        a, r = rng.uniform(0, math.tau), rng.uniform(r0, r1)
        s = rng.uniform(*size)
        scan(rng.choice(seed_assets), (s, s * rng.uniform(0.7, 1.1), s * rng.uniform(0.45, 0.8)),
             (r * math.cos(a), r * math.sin(a), z), root, rng.uniform(0, 360), (rng.uniform(-8, 8), rng.uniform(-8, 8)),
             mat, sink=s * 0.12)


def salt_mat():
    return tinted_mat("salt", "marble_rock_02", (1.0, 0.97, 0.92), 0.8, grey=0.2, stain=0.3, bands=(
        (0.4, 0.0, (0.55, 0.58, 0.5), "mul", 0.1),))


def by_world(m):
    """T187: material m's photo and wear laid by the place in the world, not in the object: a scan stretched to a slab drew its photo
    out into planks, and its own z is not up, so moss and damp by height never came."""
    nt = m.node_tree
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    for l in [l for l in nt.links if l.from_node.type == "TEX_COORD"]:
        nt.links.new(geo.outputs["Position"], l.to_socket)
    return m


def old_salt():
    """T187: the marsh rings' stones (the art lead, Gate 13d: "pale cream, clean, even, no moss, damp or streaks"): greyer,
    stained, mossed below and damp at the foot."""
    return by_world(tinted_mat("oldsalt", "marble_rock_02", (0.42, 0.43, 0.42), 0.9, grey=0.4, stain=0.6, stain_scale=3.0, bands=(
        (0.95, 0.15, (0.6, 0.72, 0.42), "mul", 0.5), (0.35, 0.0, (0.42, 0.44, 0.34), "mul", 0.16))))


def old_salt_down():
    """T187: a ring stone that has lain in the marsh (the owner, from the art lead's note: the fallen slabs too smooth and pale)."""
    m = by_world(tinted_mat("oldsaltdown", "marble_rock_02", (0.3, 0.31, 0.28), 0.97, grey=0.4, stain=0.9, stain_scale=11.0, bands=(
        (0.5, 0.1, (0.62, 0.8, 0.4), "mul", 0.6), (0.14, 0.0, (0.4, 0.4, 0.3), "mul", 0.1))))
    nt = m.node_tree                                         # the scan is smooth once laid flat to the sun: pitted by the weather
    noi, bump = nt.nodes.new("ShaderNodeTexNoise"), nt.nodes.new("ShaderNodeBump")
    noi.inputs["Scale"].default_value, noi.inputs["Detail"].default_value, noi.inputs["Roughness"].default_value = 9.0, 8.0, 0.7
    nt.links.new(nt.nodes.new("ShaderNodeNewGeometry").outputs["Position"], noi.inputs["Vector"])
    bump.inputs["Strength"].default_value, bump.inputs["Distance"].default_value = 0.9, 0.09
    nt.links.new(noi.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], nt.nodes["Principled BSDF"].inputs["Normal"])
    return m


def build_menhir(h=2.2, yaw=0, seed=3):
    """A standing stone: a scanned boulder drawn up to h metres, leaning, a few fallen stones at its foot."""
    root = prop_root("menhir", 0)
    rng = random.Random(seed)
    scan("rock_07", (0.8, 0.5, h), (0, 0, 0), root, yaw + seed * 20, (4, rng.uniform(-3, 3)), sink=0.06)
    rubble(root, rng, 5, 0.45, 0.8, (0.14, 0.3))


def build_cairn(angle=-45):
    """A cairn: scanned stones heaped 1.1 m high on a ring of larger ones."""
    root = prop_root("cairn", angle)
    rng = random.Random(11)
    layers = [(0.6, 7, 0.4, 0.04), (0.4, 5, 0.34, 0.26), (0.24, 4, 0.3, 0.5), (0.08, 3, 0.28, 0.72), (0.0, 1, 0.3, 0.9)]
    for k, (r, n, size, z) in enumerate(layers):
        for i in range(n):
            a = i / n * math.tau + rng.uniform(-0.2, 0.2) + k
            s = size * rng.uniform(0.9, 1.3)
            scan(rng.choice(("boulder_01", "rock_07")), (s * 1.2, s, s * 0.7), (r * math.cos(a), r * math.sin(a), z), root,
                 rng.uniform(0, 360), (rng.uniform(-10, 10), rng.uniform(-10, 10)))
    rubble(root, rng, 4, 0.75, 1.0, (0.12, 0.25))


def tree_foot(seed, r0, reach, tint):
    """T187: what stands over the join where a scanned trunk goes into the ground: roots of its own bark leaving the flare
    (r0 m from its heart) and diving within `reach` m, and grass grown up against it, thickest toward the camera."""
    root = prop_root("treefoot", 0)
    rng = random.Random(seed * 31 + 7)
    bark = tinted_mat("rootbark", "bark_brown_02", tint, 0.95, grey=0.45, stain=0.45, stain_scale=7.0)

    def root_out(ang, r, z, r1, length, depth=0):            # half sunk, winding, thinning to nothing as it dives
        pts, rad = [], []
        x, y, n = r * math.cos(ang), r * math.sin(ang), 18
        for i in range(n + 1):
            f = i / n
            rr = r1 * (1 - f) ** 1.5 + 0.005
            pts.append((x, y, z * (1 - f) ** 3 + rr * (0.45 - 0.95 * f)))
            rad.append(rr)
            ang += rng.uniform(-0.24, 0.24)
            x, y = x + length / n * math.cos(ang), y + length / n * math.sin(ang)
            if depth < 2 and i in (5, 9) and rng.random() < 0.65:
                root_out_at.append((x, y, ang + rng.choice((-1, 1)) * rng.uniform(0.45, 0.9), rr * 0.7, length * (1 - f) * 0.8, depth + 1))
        tube("treeroot%d" % len(root.children), pts, rad, bark, root, sides=8, flat=0.7, floor=-1.0, tex_m=0.3)
    root_out_at = []
    ang = rng.uniform(0, math.tau)
    for k in range(9):
        ang += math.tau / 9 * rng.uniform(0.55, 1.45)
        root_out(ang, r0 * 0.6, 0.15, rng.uniform(0.04, 0.11), r0 * 0.4 + reach * rng.uniform(0.7, 2.3))
    while root_out_at:
        x, y, a2, r2, length, depth = root_out_at.pop()
        pts, rad = [], []
        for i in range(11):
            f = i / 10
            rad.append(r2 * (1 - f) ** 1.4 + 0.004)
            pts.append((x, y, rad[-1] * (0.4 - 0.9 * f)))
            a2 += rng.uniform(-0.3, 0.3)
            x, y = x + length / 10 * math.cos(a2), y + length / 10 * math.sin(a2)
        tube("treeroot%d" % len(root.children), pts, rad, bark, root, sides=6, flat=0.7, floor=-1.0, tex_m=0.3)
    bury(bark)
    grass = [G2 + "b", G2 + "c", G1 + "small_a", G2 + "d", G1 + "mid_a", G2 + "b", G2 + "e"]
    for k in range(34):
        a = rng.gauss(-math.pi / 2, 1.35)
        r = r0 * rng.uniform(0.8, 1.1) + reach * 1.5 * rng.random() ** 1.7
        place(grass[k % len(grass)], r * math.cos(a), r * math.sin(a), rng.uniform(0, 360), rng.uniform(0.7, 1.2))


def turf_mound(name, root, mat, H, R, sink=None, seed=1, way=None):
    """T187: a mound of turf grown out of the ground: R(angle) m to its rim, H m high, its foot running out level and its last
    fifth fading into the map's own turf (vertex attribute "rim", 0 heart to 1 rim); `sink` (x, y, radius, depth) a hollow
    fallen in; `way` (half width, y) a way in dug level from the front as far as y. Its photo lies as the ground's does. Returns the height at (x, y)."""
    rng = random.Random(seed)
    off = Vector((rng.uniform(0, 50), rng.uniform(0, 50), 0.0))
    ph = [rng.uniform(0, math.tau) for _ in range(3)]

    def rim(a):
        return R(a) * (1 + 0.05 * math.sin(2 * a + ph[0]) + 0.035 * math.sin(3 * a + ph[1]) + 0.02 * math.sin(5 * a + ph[2]))

    def h(x, y):
        t = math.hypot(x, y) / rim(math.atan2(y, x))
        if t >= 1:
            return 0.0
        z = H * (1 - t ** 2.3) ** 1.65
        z *= 1 + 0.16 * mnoise.noise(Vector((x * 1.3, y * 1.3, 0)) + off) + 0.07 * mnoise.noise(Vector((x * 4.5, y * 4.5, 3)) + off)
        if sink:
            z -= sink[3] * math.exp(-((x - sink[0]) ** 2 + (y - sink[1]) ** 2) / sink[2] ** 2) * (1 + 0.45 * mnoise.noise(Vector((x * 2.6, y * 2.6, 7)) + off))
        if way:
            side, deep = (abs(x) - way[0]) / 0.3, (y - way[1]) / 0.12
            z *= min(1.0, max(0.0, side, deep)) ** 1.3
        return max(0.0, z)
    nr, na = 56, 160
    V, F, t = [(0.0, 0.0, h(0, 0))], [], [0.0]
    for k in range(1, nr + 1):
        for i in range(na):
            a = i / na * math.tau
            r = rim(a) * k / nr
            V.append((r * math.cos(a), r * math.sin(a), h(r * math.cos(a), r * math.sin(a)) + 0.004))
            t.append(k / nr)
    F += [(0, 1 + i, 1 + (i + 1) % na) for i in range(na)]
    for k in range(1, nr):
        for i in range(na):
            a0, a1 = 1 + (k - 1) * na + i, 1 + (k - 1) * na + (i + 1) % na
            F.append((a0, a0 + na, a1 + na, a1))
    o = mesh_obj(name, V, F, [(v[0] / 2.0, v[1] / 2.0) for v in V], mat, root)
    o.data.attributes.new("rim", "FLOAT", "POINT").data.foreach_set("value", t)
    o.data.attributes.new("pit", "FLOAT", "POINT").data.foreach_set("value", [math.exp(-((v[0] - sink[0]) ** 2 + (v[1] - sink[1]) ** 2) / sink[2] ** 2) if sink else 0.0 for v in V])
    for p in o.data.polygons:
        p.use_smooth = True
    return h


def moor_turf(name="turf", photo="frostgrass.png", tint=(1.0, 1.0, 1.0), lift=(0.0, 0.0, 0.0)):
    """The barrow moor's own ground (frostgrass.png, 2 m a photo as the map lays it), gone at the rim; bare earth where the mound's
    vertex attribute "pit" (0-1) says it was dug. photo, tint: a heap of another ground. The game's shader pales
    the high moor (T176), so MOOR is the photo x tint + lift: the moor's own colour on the lit side, its grain kept (measured from shots)."""
    m = image_mat(name, os.path.join(ROOT, "tiles", "saltmere", photo), 0.98)
    nt, bsdf = m.node_tree, m.node_tree.nodes["Principled BSDF"]
    tex = [n for n in nt.nodes if n.type == "TEX_IMAGE"][0]
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value, bump.inputs["Distance"].default_value = 0.5, 0.05
    nt.links.new(tex.outputs["Color"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    at, noi = nt.nodes.new("ShaderNodeAttribute"), nt.nodes.new("ShaderNodeTexNoise")
    at.attribute_name = "rim"
    tc = nt.nodes.new("ShaderNodeTexCoord")
    noi.inputs["Scale"].default_value, noi.inputs["Detail"].default_value = 5.0, 6.0
    nt.links.new(tc.outputs["Object"], noi.inputs["Vector"])
    ad, mr = nt.nodes.new("ShaderNodeMath"), nt.nodes.new("ShaderNodeMapRange")
    ad.operation = "MULTIPLY_ADD"
    nt.links.new(noi.outputs["Fac"], ad.inputs[0])
    ad.inputs[1].default_value = 0.5
    nt.links.new(at.outputs["Fac"], ad.inputs[2])
    mr.interpolation_type = "SMOOTHSTEP"
    mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = 0.86, 1.24
    mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = 1.0, 0.0
    nt.links.new(ad.outputs[0], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], bsdf.inputs["Alpha"])
    pit, dug, mix = nt.nodes.new("ShaderNodeAttribute"), nt.nodes.new("ShaderNodeMapRange"), nt.nodes.new("ShaderNodeMix")
    pit.attribute_name = "pit"
    add = nt.nodes.new("ShaderNodeMath")
    add.operation = "MULTIPLY_ADD"                            # (its edge broken by the same noise as the rim's)
    nt.links.new(noi.outputs["Fac"], add.inputs[0])
    add.inputs[1].default_value = 0.7
    nt.links.new(pit.outputs["Fac"], add.inputs[2])
    dug.inputs["From Min"].default_value, dug.inputs["From Max"].default_value = 0.62, 0.95
    nt.links.new(add.outputs[0], dug.inputs["Value"])
    mix.data_type, mix.blend_type = "RGBA", "MULTIPLY"
    nt.links.new(dug.outputs["Result"], mix.inputs["Factor"])
    whole = nt.nodes.new("ShaderNodeMix")
    whole.data_type, whole.blend_type = "RGBA", "MULTIPLY"
    whole.inputs["Factor"].default_value = 1.0
    nt.links.new(tex.outputs["Color"], whole.inputs[6])
    whole.inputs[7].default_value = (*tint, 1.0)
    up = nt.nodes.new("ShaderNodeVectorMath")
    up.operation = "ADD"
    nt.links.new(whole.outputs[2], up.inputs[0])
    up.inputs[1].default_value = lift
    nt.links.new(up.outputs["Vector"], mix.inputs[6])
    mix.inputs[7].default_value = (0.2, 0.14, 0.1, 1.0)
    nt.links.new(mix.outputs[2], bsdf.inputs["Base Color"])
    return m


MOOR = ((0.93, 0.99, 0.9), (0.012, 0.0, 0.0))

# T187: look -> (height, rim (a radius across, along the door's way), the hollow, its kerb stones (degrees from the door's
# side, how big), how much grass). The door's way is -y.
BARROWS = {
    "door": (1.4, (1.95, 1.8), None, ((-38, 0.42), (-66, 0.3), (41, 0.36), (75, 0.5), (118, 0.34), (-128, 0.4)), 95),
    "slipped": (1.2, (1.75, 2.15), None, ((-30, 0.3), (36, 0.52), (58, 0.28), (-84, 0.44), (150, 0.4)), 95),
    "robbed": (1.25, (2.05, 1.8), (0.0, -0.3, 0.74, 1.55), ((-52, 0.5), (-80, 0.36), (24, 0.42), (48, 0.3), (92, 0.46), (-126, 0.34), (152, 0.4)), 95)}


def build_barrow(look="door", angle=-45):
    """A barrow, 3.5-4 m across: a mound of the moor's own turf that runs out into it, kerb stones sunk round its foot.
    "door": a dry-stone doorway standing in its side; "slipped": longer and lower, its lintel down at one end on a leaning
    jamb and the way in half filled with stones; "robbed": dug into from above, its cap slabs tipped in the hollow."""
    H, (ra, rb), hollow, kerb, blades = BARROWS[look]
    root = prop_root("barrow", angle)
    seed = sorted(BARROWS).index(look) * 17 + 21
    rng = random.Random(seed)
    stone = by_world(tinted_mat("bstone", "marble_rock_02", (0.38, 0.45, 0.52), 0.95, grey=0.3, stain=0.5, stain_scale=5.0,
                                bands=((1.6, 0.2, (0.86, 0.93, 0.74), "mul", 0.7), (0.3, 0.0, (0.55, 0.58, 0.45), "mul", 0.12))))
    lichen = by_world(tinted_mat("blichen", "marble_rock_02", (0.27, 0.32, 0.35), 0.98, grey=0.3, stain=0.7, stain_scale=9.0,
                                 bands=((0.7, 1.15, (0.72, 0.88, 0.5), "mul", 0.7),)))
    dark = flat_mat("dark", (0.003, 0.003, 0.004), 0.95)
    fy = -rb * 0.6                                          # the front of the doorway
    h = turf_mound("mound", root, moor_turf(tint=MOOR[0], lift=MOOR[1]), H, lambda a: ra * rb / math.hypot(rb * math.cos(a), ra * math.sin(a)), hollow, seed,
                   None if look == "robbed" else (0.42, fy + 0.3))

    def block(at, size, yaw=0.0, tip=0.0, roll=0.0):
        basis = Matrix.Rotation(math.radians(yaw), 3, "Z") @ Matrix.Rotation(math.radians(tip), 3, "X") @ Matrix.Rotation(math.radians(roll), 3, "Y")
        o = rough_block("bstone%d" % len(root.children), at, size, stone, root, basis, seed=rng.randrange(9999), bevel=min(size) * 0.25,
                        jit=min(size) * 0.17, cuts=3, tex_m=1.1)
        for p in o.data.polygons:
            p.use_smooth = True

    def slab_(at, size, yaw=0.0, tip=0.0, roll=0.0, of=None, mat=None):          # a weathered slab or boulder: a scan in the same stone, its middle at `at`
        scan(of or rng.choice(("boulder_01", "rock_07")), size, (at[0], at[1], at[2] - size[2] / 2), root, yaw, (tip, roll), mat or stone)
    if look != "robbed":
        drop = -29 if look == "slipped" else 2
        if look == "slipped":                                # (stepped down under the slab's slant, or it stands up behind it)
            for x, hh in ((0.31, 0.86), (0.08, 0.68), (-0.16, 0.5), (-0.36, 0.36)):
                box("opening%d" % (hh * 100), (x, fy + 0.4, hh / 2), (0.25, 0.42, hh), dark, root)
        else:
            box("opening", (0, fy + 0.45, 0.4), (0.84, 0.42, 0.86), dark, root)
        for sx in (-1, 1):                                   # each jamb of rough courses, the passage's walls in front of and behind them
            low = look == "slipped" and sx < 0      # (the near side: its slant shows on the screen)
            z = -0.08
            for hh in ((0.3,) if low else (0.36, 0.28, 0.34)):
                block((sx * (0.52 + rng.uniform(-0.04, 0.04)), fy + 0.16, z + hh / 2), (0.32 + rng.uniform(0, 0.1), 0.42, hh), rng.uniform(-9, 9),
                      0, -9 if low else rng.uniform(-3, 3))
                z += hh * 0.95
            for k, (out, s_) in enumerate(((-0.24, 0.4), (-0.56, 0.28))):      # stones holding the turf back each side of the way in
                block((sx * (0.6 + 0.06 * k), fy + out, s_ * 0.3), (0.26, 0.36, s_), rng.uniform(-14, 14), rng.uniform(-6, 6))
        top = 0.86
        if look == "slipped":        # its high end still on the standing jamb, the other in the grass
            slab_((-0.16, fy + 0.18, 0.67), (1.9, 0.42, 0.27), -4, 0, drop, "boulder_01", stone)
        else:
            slab_((0.02, fy + 0.17, top + 0.12), (1.45, 0.5, 0.36), rng.uniform(-3, 3), 0, drop, "boulder_01", lichen)
        if look == "door":
            slab_((-0.06, fy + 0.56, top + 0.12), (1.2, 0.5, 0.3), 184, -4, 2, "boulder_01", lichen)
        if look == "slipped":
            for x, y, s_ in ((-0.3, -0.22, 0.24), (-0.02, -0.4, 0.15), (0.3, -0.36, 0.12)):
                slab_((x, fy + y, s_ * 0.3), (s_ * 1.2, s_, s_ * 0.8), rng.uniform(0, 360), rng.uniform(-20, 20))
    else:
        hx, hy = hollow[0], hollow[1]
        box("opening", (hx + 0.05, hy + 0.5, 0.05), (0.56, 0.3, 0.34), dark, root)     # the chamber, broken open at the pit's foot
        for x, y, z, size, yaw, tip, roll in ((-0.36, 0.26, 0.42, (0.78, 0.44, 0.26), 38, 14, 40), (0.42, 0.3, 0.4, (0.62, 0.42, 0.24), -30, 10, -48),      # its cap in two, each half tipped in
                                              (0.1, -0.22, 0.1, (0.36, 0.26, 0.2), 60, 8, 0), (-0.2, -0.3, 0.14, (0.24, 0.2, 0.16), 15, 0, 12)):
            slab_((hx + x, hy + y, z), size, yaw, tip, roll, "boulder_01", lichen)
        turf_mound("spoil", root, moor_turf("spoil", "soil.png", (0.85, 1.2, 1.35)), 0.42, lambda a: 0.6 + 0.12 * math.cos(2 * a - 0.8), None, seed + 5)
        sx, sy = 1.62, -1.5
        bpy.data.objects["spoil"].location = (sx, sy, 0.0)                     # what the diggers threw out: a loose heap clear of the foot
        for k in range(13):
            a, d, s_ = rng.uniform(0, math.tau), rng.uniform(0.05, 0.72), rng.uniform(0.09, 0.22)
            slab_((sx + d * math.cos(a), sy + d * 0.9 * math.sin(a), max(0.03, 0.4 * (1 - (d / 0.62) ** 1.6))), (s_ * 1.3, s_, s_ * 0.8), rng.uniform(0, 360), rng.uniform(-20, 20))
    for a, s_ in kerb:
        a = math.radians(a - 90)
        r = ra * rb / math.hypot(rb * math.cos(a), ra * math.sin(a)) * 0.87
        x, y = r * math.cos(a), r * math.sin(a)
        slab_((x, y, h(x, y) + s_ * 0.2), (s_ * 1.3, s_ * 0.85, s_ * rng.uniform(0.85, 1.3)), math.degrees(a) + 90 + rng.uniform(-25, 25),
              rng.uniform(-12, 12), rng.uniform(-9, 9))
    turn = math.radians(angle)
    grass = [G2 + "b", G2 + "c", G1 + "small_a", G2 + "d", G1 + "mid_a", G2 + "b"]
    for k in range(blades):                                  # tussocks on it, most at the foot, none in the doorway
        a, f = rng.uniform(0, math.tau), rng.uniform(0.35, 1.02) if k % 3 else rng.uniform(0.86, 1.04)
        r = f * ra * rb / math.hypot(rb * math.cos(a), ra * math.sin(a))
        x, y = r * math.cos(a), r * math.sin(a)
        if (look != "robbed" and abs(x) < 0.62 and y < -rb * 0.45) or (look == "robbed" and math.hypot(x - hollow[0], y - hollow[1]) < 0.85):
            continue
        place(grass[k % len(grass)], x * math.cos(turn) - y * math.sin(turn), x * math.sin(turn) + y * math.cos(turn), rng.uniform(0, 360),
              rng.uniform(0.6, 1.0), z=h(x, y) - 0.01)
    for m in bpy.data.materials:
        if m.name.startswith("grass_medium_02") and not m.get("moor"):      # the moor's straw, not the meadow's green
            tint_mat(m, (1.5, 1.3, 1.15))
            m["moor"] = True


def shrine_feet(at, seed):
    """T187: marsh grass grown up against each stone's foot, at (m from the middle, degrees), most on the side toward the camera."""
    rng = random.Random(seed)
    grass = [G2 + "b", G1 + "small_a", G2 + "c", G1 + "mid_a", G2 + "d"]
    for k, (r, deg) in enumerate(at):
        x, y = r * math.cos(math.radians(deg)), r * math.sin(math.radians(deg))
        for n in range(rng.randint(4, 7)):
            a = rng.gauss(-math.pi / 2, 1.2)
            d = rng.uniform(0.18, 0.36)
            place(grass[(k + n) % 5], x + d * math.cos(a), y + d * math.sin(a), rng.uniform(0, 360), rng.uniform(0.6, 1.1))
    for m in bpy.data.materials:
        if m.name.startswith("grass_medium") and not m.get("marsh"):
            tint_mat(m, (0.62, 0.62, 0.4))
            m["marsh"] = True


def build_shrine(look=0):
    """A seal shrine: a ring of seven salt-white scanned stones round an altar of grey stone, 3 m across. T187, look 1: another
    ring, turned: six stones of other heights, one snapped off, one down on its side, the altar's top slid off."""
    salt, down = old_salt(), old_salt_down()
    root = prop_root("shrine", 0)
    if look:
        for i, (deg, h, w, tilt) in enumerate(((40, 1.75, 0.5, (3, -4)), (88, 1.25, 0.62, (-5, 2)), (133, 1.5, 0.42, (4, 5)), (186, 0.62, 0.55, (0, 0)),
                                               (236, 1.2, 0.5, (-3, -7)), (338, 1.55, 0.56, (5, 3)))):
            a = math.radians(deg)
            scan("rock_07", (w, 0.34, h), (1.27 * math.cos(a), 1.27 * math.sin(a), 0), root, deg + 90 + 31 * i, tilt, salt, sink=0.07)
        scan("rock_07", (1.35, 0.46, 0.34), (1.25, -1.45, -0.1), root, -20, (0, 3), down)
        scan("rock_07", (0.42, 0.34, 0.3), (-1.5, -0.42, 0.0), root, 30, (12, 20), down, sink=0.08)
        scan("rock_07", (0.95, 0.75, 0.42), (0.02, 0.04, 0), root, 115, (0, 0), down, sink=0.1)
        scan("rock_07", (0.72, 0.5, 0.17), (0.34, -0.26, 0.15), root, 140, (26, 18), down)
        shrine_feet([(1.27, d) for d in (40, 88, 133, 186, 236, 338)] + [(1.6, -54), (1.35, -40), (1.95, -62), (1.75, -48), (1.5, -66), (0.4, 250), (0.55, 300), (0.5, 20), (1.6, 196)], 57)
        rubble(root, random.Random(57), 5, 1.65, 2.0, (0.1, 0.22), mat=salt)
        return
    for i in range(7):
        a = i / 7 * math.tau + 0.3
        h = 1.3 + 0.35 * math.sin(i * 2.1)
        scan("rock_07", (0.5, 0.34, h), (1.25 * math.cos(a), 1.25 * math.sin(a), 0), root, math.degrees(a) + 90 + 12 * i,
             (math.sin(i) * 3, math.cos(i) * 3), salt, sink=0.06)
    scan("rock_07", (0.95, 0.7, 0.4), (0, 0, 0), root, 20, (0, 0), down, sink=0.08)
    scan("rock_07", (0.86, 0.56, 0.17), (0.02, -0.02, 0.29), root, 32, (3, 7), down)
    shrine_feet([(1.25, math.degrees(i / 7 * math.tau + 0.3)) for i in range(7)] + [(0.5, 200), (0.5, 265), (0.5, 330)], 41)
    rubble(root, random.Random(41), 4, 1.7, 2.0, (0.12, 0.22), mat=salt)


def build_tower(angle=-45):
    """The ruined watchtower: a square keep 2.6 m across built of hewn courses, one corner standing 6 m, the rest
    broken lower, a window slit, scanned blocks and rubble at its foot."""
    stone = tinted_mat("tower", "castle_wall_slates", (0.78, 0.76, 0.72), 0.95, grey=0.3, stain=0.45, stain_scale=3.0, bands=(
        (1.6, 0.0, (0.38, 0.6, 0.3), "mul", 0.25),))
    dark = flat_mat("dark", (0.003, 0.003, 0.004), 0.95)
    root = prop_root("tower", angle)
    rng = random.Random(5)
    t, S = 0.55, 2.6
    hs = {"n": 6.0, "e": 4.0, "s": 2.2, "w": 3.6}
    # one wall: courses 0.26-0.34 m, each broken into stones of varying length, kept only below the wall's broken top
    def wall(key, p0, ax, ay):
        L = S if key in "ns" else S
        top = lambda u: hs[key] * (1 - 0.18 * abs(math.sin(u * 5.0 + len(key) + ord(key)))) - (0.9 * max(0, u - 0.7) if key in "ew" else 0)
        z = 0.0
        row = 0
        while z < hs[key]:
            ch = rng.uniform(0.2, 0.42)
            x = -L / 2 + (0.0 if row % 2 else 0.25)
            while x < L / 2 - 0.05:
                ln = min(rng.uniform(0.28, 0.95), L / 2 - x)
                if z + ch * 0.6 < top((x + L / 2) / L):
                    c = (p0[0] + ax[0] * (x + ln / 2) , p0[1] + ax[1] * (x + ln / 2), z + ch / 2)
                    sz = (ln if ax[0] else t, t if ax[0] else ln, ch * rng.uniform(0.9, 1.0))
                    rough_block("stone", c, sz, stone, root, seed=rng.randint(1, 9999), bevel=0.035, jit=0.02, cuts=1, tex_m=1.2)
                x += ln
            z += ch
            row += 1
    wall("s", (0, -1.3 + t / 2), (1, 0), None)
    wall("n", (0, 1.3 - t / 2), (1, 0), None)
    rough_block("w0", (0, 0, 0.1), (2.0, 2.0, 0.2), dark, root, bevel=0.0, cuts=0)
    # the east and west walls run along y: built as the north and south ones, offset
    for key, xx in (("w", -1.3 + t / 2), ("e", 1.3 - t / 2)):
        z, row = 0.0, 0
        while z < hs[key]:
            ch = rng.uniform(0.2, 0.42)
            y = -S / 2 + t + (0.0 if row % 2 else 0.25)
            while y < S / 2 - t - 0.05:
                ln = min(rng.uniform(0.28, 0.95), S / 2 - t - y)
                u = (y + S / 2) / S
                topz = hs[key] * (1 - 0.18 * abs(math.sin(u * 4.0 + ord(key)))) - (0.9 * max(0, 1 - u - 0.7) if key == "w" else 0)
                if z + ch * 0.6 < topz:
                    rough_block("stone", (xx, y + ln / 2, z + ch / 2), (t, ln, ch * rng.uniform(0.9, 1.0)), stone, root,
                                seed=rng.randint(1, 9999), bevel=0.035, jit=0.02, cuts=1, tex_m=1.2)
                y += ln
            z += ch
            row += 1
    rough_block("slit", (0, 1.3 - t / 2 - 0.02, 4.3), (0.22, t + 0.05, 0.9), dark, root, bevel=0.0, cuts=0)
    for i in range(10):
        a = rng.uniform(0, math.tau)
        r = rng.uniform(1.7, 2.6)
        s = rng.uniform(0.3, 0.6)
        scan("rock_07", (s * 1.2, s, s * 0.7), (r * math.cos(a), r * math.sin(a), 0), root, rng.uniform(0, 360),
             (rng.uniform(-10, 10), rng.uniform(-10, 10)), sink=0.05)
    rubble(root, rng, 6, 1.7, 2.8, (0.1, 0.22))


# ---- the timber props
def build_lamppost():
    """A street lantern: a hewn timber post on a footing of scanned stones, a braced arm morticed to it with an
    iron-bound lantern hanging from it, about 2.8 m tall."""
    wood = old_timber("post", (0.82, 0.78, 0.72), 0.3, 0.32, 0.5)
    iron = worn_iron()
    mossy = tinted_mat("footing", "rock_wall_08", (0.5, 0.52, 0.45), 0.95, stain=0.5, bands=((0.3, 0.0, (0.42, 0.68, 0.34), "mul", 0.08),))
    root = bpy.data.objects.new("lamppost", None)
    bpy.context.scene.collection.objects.link(root)
    root.rotation_euler = (0, 0, math.radians(-45))
    rng = random.Random(61)
    for i in range(5):
        a = i / 5 * math.tau + 0.4
        scan("boulder_01", (0.3, 0.26, 0.2), (0.15 * math.cos(a), 0.15 * math.sin(a), 0), root, rng.uniform(0, 360),
             (rng.uniform(-6, 6), rng.uniform(-6, 6)), mossy, sink=0.03)
    post("post", (0, 0, 0.08), 2.72, 0.15, wood, root, seed=4, tip=0.0, lean=3.0, bevel=0.022, jit=0.008, cuts=6)
    rough_block("cap", (0, 0, 2.82), (0.22, 0.22, 0.07), wood, root, seed=5, bevel=0.014, cuts=2)
    beam("arm", (-0.1, 0, 2.56), (0.64, 0, 2.56), 0.08, 0.08, wood, root, seed=6, bevel=0.012, cuts=4)
    beam("brace", (0.0, 0, 2.02), (0.4, 0, 2.52), 0.06, 0.06, wood, root, seed=7, bevel=0.01, cuts=3)
    for z in (0.5, 1.3, 2.3):
        rough_block("strap", (0, 0, z), (0.17, 0.17, 0.035), iron, root, seed=int(z * 10), bevel=0.005, jit=0.002, cuts=1)
    bpy.ops.mesh.primitive_cylinder_add(vertices=6, radius=0.008, depth=0.14, location=(0.52, 0, 2.45))
    chain = bpy.context.active_object
    chain.data.materials.append(iron)
    chain.parent = root
    bpy.context.view_layer.update()
    a = math.radians(-45)
    place("wooden_lantern_01", 0.52 * math.cos(a), 0.52 * math.sin(a), 20, 1.25, None, 1.88)


def build_handcart(angle):
    """A two-wheeled handcart: a bed of hewn planks on an axle, low sides, two spoked wheels (0.8 m across, felloes,
    an iron tyre) and two shafts sloping to the ground."""
    wood = old_timber("cart", (0.84, 0.8, 0.74), 0.3, 0.35, 0.5)
    iron = worn_iron()
    root = prop_root("handcart", angle)
    bz = 0.5
    for i in range(6):                                             # the bed, planks across
        beam("bed", (-0.5, -0.36 + 0.12 * i + 0.06, bz), (0.5, -0.36 + 0.12 * i + 0.06, bz), 0.113, 0.045, wood, root, seed=20 + i, cuts=3)
    for i, sy in enumerate((-0.36, 0.36)):
        for k, z in enumerate((bz + 0.07, bz + 0.17)):
            beam("side", (-0.5, sy, z), (0.5, sy, z), 0.04, 0.09, wood, root, seed=30 + 2 * i + k, cuts=3)
    for k, z in enumerate((bz + 0.07, bz + 0.17)):
        beam("back", (-0.5, -0.36, z), (-0.5, 0.36, z), 0.04, 0.09, wood, root, seed=36 + k, cuts=3)
    for x in (-0.3, 0.3):                                          # two bearers under the bed
        beam("bearer", (x, -0.4, bz - 0.06), (x, 0.4, bz - 0.06), 0.06, 0.07, wood, root, seed=int(40 + x * 10), cuts=3)
    spar("axle", (0.05, -0.56, 0.4), (0.05, 0.56, 0.4), 0.035, 0.035, wood, root)
    for sy in (-0.5, 0.5):
        cx = Vector((0.05, sy, 0.4))
        for k in range(10):                                        # felloes: ten short timbers round the wheel
            a0, a1 = k / 10 * math.tau, (k + 1) / 10 * math.tau
            p0 = cx + Vector((0.36 * math.cos(a0), 0, 0.36 * math.sin(a0)))
            p1 = cx + Vector((0.36 * math.cos(a1), 0, 0.36 * math.sin(a1)))
            beam("felloe", p0, p1, 0.065, 0.05, wood, root, seed=50 + k, up=(0, 1, 0), bevel=0.008, cuts=1)
        for k in range(8):
            a = k / 8 * math.tau + 0.2
            d = Vector((math.cos(a), 0, math.sin(a)))
            beam("spoke", cx + d * 0.04, cx + d * 0.35, 0.03, 0.036, wood, root, seed=70 + k, up=(0, 1, 0), bevel=0.006, cuts=2)
        spar("hub", cx + Vector((0, -0.07, 0)), cx + Vector((0, 0.07, 0)), 0.062, 0.062, wood, root, verts=10)
        bpy.ops.mesh.primitive_torus_add(major_radius=0.395, minor_radius=0.014, major_segments=40, minor_segments=6,
                                         location=cx, rotation=(math.pi / 2, 0, 0))
        tyre = bpy.context.active_object
        tyre.scale = (1, 1, 2.4)
        tyre.data.materials.append(iron)
        tyre.parent = root
    for i, sy in enumerate((-0.28, 0.28)):                         # shafts, tapering to the hand
        beam("shaft", (-0.25, sy, bz - 0.02), (1.25, sy, 0.1), 0.05, 0.05, wood, root, seed=90 + i, cuts=5)
    beam("rail", (1.0, -0.28, 0.17), (1.0, 0.28, 0.17), 0.04, 0.04, wood, root, seed=95, cuts=3)


def build_hurdle(angle):
    """A wattle fence panel: nine hewn stakes pointed at the top, withies woven in and out between them, a twisted
    top rail, 1.0 m long and 0.95 m high."""
    wood = old_timber("stake", (0.78, 0.74, 0.68), 0.35, 0.4, 0.3)
    withy = tinted_mat("withy", "weathered_brown_planks", (1.0, 0.66, 0.42), 0.9, grey=0.2, stain=0.45, stain_scale=9.0)
    root = prop_root("hurdle", angle)
    rng = random.Random(88)
    xs = [-0.48 + i * 0.12 for i in range(9)]
    for i, x in enumerate(xs):
        h = 0.94 + rng.uniform(-0.09, 0.03) - (0.3 if i == 6 else 0.0)
        post("stake", (x + rng.uniform(-0.016, 0.016), rng.uniform(-0.01, 0.01), 0.0), h, rng.uniform(0.04, 0.055), wood, root, seed=100 + i,
             tip=0.12, lean=rng.uniform(-4, 4), bevel=0.01, jit=0.005, cuts=3)
    for k in range(10):
        z = 0.11 + k * 0.088
        pts = []
        for i, x in enumerate(xs):
            side = 1 if (i + k) % 2 == 0 else -1
            pts.append((x, side * 0.03, z + rng.uniform(-0.006, 0.006)))
            if i < len(xs) - 1:
                pts.append((x + 0.06, -side * 0.01, z + 0.01))
        a0 = rng.choice((0, 0, 2, 4))
        b0 = len(pts) - rng.choice((0, 0, 3, 6))
        if k in (4, 5):
            b0 = len(pts) // 2 + rng.randint(0, 3)
        pts = pts[2 * a0 if a0 else 0:b0]
        if len(pts) < 3:
            continue
        rope_line("withy", pts, rng.uniform(0.013, 0.019), withy, root)
    for s in (-1, 1):                                              # the top's two twisted strands
        pts = [(-0.5 + 0.04 * i, s * 0.022 * math.sin(i * 0.9), 0.935 + 0.02 * math.cos(i * 0.9) * s) for i in range(26)]
        rope_line("top", pts, 0.022, withy, root)


# ---- T129b: the barracks' yard
def round_shield(root, at, r, basis, tint, seed, worn=0.5):
    """A round shield of boards, domed, in a rawhide rim round an iron boss, its middle at `at`, facing basis' z."""
    m3 = basis
    c = Vector(at)
    wood = tinted_mat("shield%d" % seed, "weathered_brown_planks", tint, 0.75, grey=0.15, stain=worn, stain_scale=6.0)
    hide = flat_mat("rawhide", (0.1, 0.066, 0.034), 0.85)
    N = 30
    V, F, UV = [c + m3 @ Vector((0, 0, 0.07))], [], [(0.3 * seed, 0.2 * seed)]
    rings = ((0.5, 0.06), (0.85, 0.03), (1.0, 0.0), (1.0, -0.03))
    for rr, z in rings:
        for k in range(N):
            a = k * math.tau / N
            V.append(c + m3 @ Vector((rr * r * math.cos(a), rr * r * math.sin(a), z)))
            UV.append((rr * r * math.cos(a) / 0.9 + 0.3 * seed, rr * r * math.sin(a) / 0.9 + 0.2 * seed))
    F += [(0, 1 + k, 1 + (k + 1) % N) for k in range(N)]
    for j in range(len(rings) - 1):
        F += [(1 + j * N + k, 1 + (j + 1) * N + k, 1 + (j + 1) * N + (k + 1) % N, 1 + j * N + (k + 1) % N) for k in range(N)]
    mesh_obj("shield", V, F, UV, wood, root)
    rope_line("rim", [c + m3 @ Vector((r * math.cos(k * math.tau / N), r * math.sin(k * math.tau / N), -0.01)) for k in range(N)],
              0.02, hide, root, cyclic=True)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=8, radius=0.085, location=c + m3 @ Vector((0, 0, 0.055)))
    b = bpy.context.active_object
    b.data.materials.append(tinted_mat("boss", "weathered_brown_planks", (0.42, 0.4, 0.4), 0.45, grey=0.8, stain=0.4))
    b.parent = root


def build_pell(variant):
    """A practice post for the guard's swords. 0: a hewn oak post a man high, its waist bound in straw and rope, a
    cross-bar with a battered shield hung on one arm; 1: the older one, no shield, its bar broken off short, hacked
    deep at the neck and thigh. Both notched to pale wood where the blades land, their feet packed with stones."""
    rng = random.Random(1290 + variant)
    root = prop_root("pell", (-28, -52)[variant])
    root.rotation_euler = (math.radians((1.5, -3)[variant]), math.radians((-1.5, 3)[variant]), math.radians((-28, -52)[variant]))
    wood = old_timber("pell", (0.9, 0.84, 0.76), 0.3, 0.4, 0.5)
    raw = tinted_mat("raw", "weathered_brown_planks", (1.5, 1.44, 1.08), 0.95, grey=0.3, stain=0.4, stain_scale=11.0)
    rope = flat_mat("rope", (0.11, 0.085, 0.05), 0.95)
    straw = hay_mat("straw", 9.0, foot=False)
    H, w = ((1.78, 0.2), (1.66, 0.22))[variant]
    body = post("pell", (0, 0, -0.05), H, w, wood, root, seed=300 + variant, tip=0.06, bevel=0.03, jit=0.008, cuts=6)
    # the cuts, taken out of the wood (a boolean, the floor of each in dull pale wood): slashes across the two faces the
    # camera sees and bites out of the arrises, at the neck and the thigh, no two alike
    cuts = [(1.54, 14, 0, 0.035), (1.47, -20, 0, 0.05), (1.33, 9, 0, 0.03), (0.74, -16, 0, 0.045), (0.66, 11, 0, 0.055), (0.55, -8, 0, 0.03),
            (1.5, 0, 45, 0.075), (0.69, 6, 45, 0.085), (0.6, 0, 45, 0.05), (1.42, -10, 90, 0.045), (0.72, 15, 90, 0.05)]
    if variant:
        cuts += [(1.02, 12, 0, 0.055), (0.94, -9, 0, 0.04), (0.98, 0, 45, 0.09), (0.47, 17, 0, 0.04), (0.9, -14, 90, 0.05), (1.44, 5, 45, 0.095)]
    for k, (z, tilt, turn, deep) in enumerate(cuts):
        hi = deep * rng.uniform(0.75, 1.15)
        V = [(-0.3, 0.1, -hi), (-0.3, 0.1, hi * 0.6), (-0.3, -deep, 0), (0.3, 0.1, -hi), (0.3, 0.1, hi * 0.6), (0.3, -deep, 0)]
        k2 = 0.1 + deep                                            # the wedge's mouth is outside the wood: widened to match
        V = [(x, y, z0 * k2 / deep if y > 0 else z0) for x, y, z0 in V]
        wedge = mesh_obj("wedge", V, [(0, 1, 2), (3, 5, 4), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)], [(v[0] + v[2], v[1] + 0.3 * v[2]) for v in V], raw, root)
        bm = bmesh.new()                                           # its faces turned outward, or the boolean takes the post
        bm.from_mesh(wedge.data)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.to_mesh(wedge.data)
        bm.free()
        reach = w / 2 * (1.0 if turn != 45 else 1.3)               # -y the front; turned toward +x for the arris and the side
        wedge.matrix_local = Matrix.Rotation(math.radians(turn), 4, "Z") @ Matrix.Translation((0, -reach, z)) @ Matrix.Rotation(math.pi, 4, "Z") @ Matrix.Rotation(math.radians(tilt), 4, "Y")
        wedge.hide_render = True
        m = body.modifiers.new("cut", "BOOLEAN")
        m.operation, m.solver, m.object, m.material_mode = "DIFFERENCE", "MANIFOLD", wedge, "TRANSFER"
    z0, z1 = (0.86, 1.3) if variant == 0 else (1.12, 1.34)          # the straw binding, bulging between its ropes
    rings = []
    for i in range(9):
        f = i / 8
        r = 0.165 + 0.035 * abs(math.sin(f * math.pi * (3 if variant == 0 else 2))) + rng.uniform(-0.004, 0.004)
        rings.append([(r * (1 + 0.06 * math.sin(7 * a + i)) * math.cos(a), r * (1 + 0.06 * math.sin(7 * a + i)) * math.sin(a),
                       z0 + (z1 - z0) * f) for a in (math.tau * j / 28 for j in range(28))])
    loft("binding", rings, straw, root, tex_m=0.3)
    lines = []
    for _ in range(150):                                           # straw ends standing out of it, more at the bottom
        a = rng.uniform(0, math.tau)
        z = z0 + (z1 - z0) * rng.random() ** 1.6
        p = Vector((0.175 * math.cos(a), 0.175 * math.sin(a), z))
        d = Vector((math.cos(a), math.sin(a), rng.uniform(-1.8, -0.5))).normalized() * rng.uniform(0.06, 0.15)
        lines.append([p, p + d * 0.6, p + d + Vector((0, 0, -0.02))])
    straws("straw", lines, straw, root, rng, width=(0.01, 0.018))
    n = 3 if variant == 0 else 2
    for k in range(n + 1):
        z = z0 + 0.02 + (z1 - z0 - 0.04) * k / n
        for q in range(2):
            rope_line("lash", [(0.172 * math.cos(a), 0.172 * math.sin(a), z + q * 0.024 + 0.008 * math.sin(a)) for a in
                               (math.tau * j / 18 for j in range(18))], 0.014, rope, root, cyclic=True)
    zb = 1.42 if variant == 0 else 1.4
    x0, x1 = (-0.56, 0.6) if variant == 0 else (-0.5, 0.2)
    beam("bar", (x0, 0.02, zb), (x1, 0.02, zb + 0.03), 0.09, 0.09, wood, root, seed=350 + variant, bevel=0.016, jit=0.006, cuts=4)
    for s in (-1, 1):                                              # lashed on crosswise
        rope_line("cross", [(s * 0.13, -0.07, zb - 0.09), (0, -w / 2 - 0.02, zb), (-s * 0.13, -0.07, zb + 0.09), (0, w / 2 + 0.03, zb)],
                  0.014, rope, root, cyclic=True)
    if variant == 0:
        tilt = Matrix.Rotation(math.radians(82), 3, "X") @ Matrix.Rotation(math.radians(20), 3, "Z")
        round_shield(root, (0.42, -0.09, 1.3), 0.33, tilt, (0.42, 0.56, 0.78), 5, 0.75)
        for x in (0.3, 0.5):
            rope_line("strap", [(x, -0.05, 1.33), (x, -0.06, 1.47), (x, 0.07, 1.49), (x, 0.08, 1.4)], 0.012, rope, root)
    for k in range(7):                                             # stones packed round its foot
        a = k / 7 * math.tau + rng.uniform(-0.3, 0.3)
        r = rng.uniform(0.17, 0.25)
        rough_block("stone", (r * math.cos(a), r * math.sin(a), 0.03), (rng.uniform(0.1, 0.17), rng.uniform(0.09, 0.14), rng.uniform(0.08, 0.13)),
                    rock_mat("stone"), root, Matrix.Rotation(rng.uniform(0, 3), 3, "Z"), seed=360 + k, bevel=0.03, jit=0.012, cuts=2)


def build_armsrack(angle):
    """The guard's weapons rack, 1.7 m long, against a wall: two hewn trestle ends, a foot board and a notched top rail;
    five spears and a bill stood in it leaning back, two sheathed swords hung from the rail by their belts and a round
    shield propped against its foot."""
    rng = random.Random(1292)
    root = prop_root("armsrack", angle)
    wood = old_timber("rack", (0.86, 0.8, 0.72), 0.3, 0.4, 0.4)
    ash = tinted_mat("ash", "weathered_brown_planks", (1.35, 1.1, 0.8), 0.75, grey=0.1, stain=0.3, stain_scale=8.0)
    steel = tinted_mat("steel", "weathered_brown_planks", (0.72, 0.72, 0.74), 0.35, grey=0.9, stain=0.35, stain_scale=14.0)
    steel.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = 0.35
    leather = tinted_mat("leather", "weathered_brown_planks", (0.42, 0.27, 0.17), 0.6, stain=0.4)
    rope = flat_mat("rope", (0.11, 0.085, 0.05), 0.95)
    for i, x in enumerate((-0.8, 0.8)):
        beam("leg", (x, -0.26, 0.0), (x, 0.14, 1.2), 0.09, 0.08, wood, root, seed=400 + i, up=(1, 0, 0), bevel=0.014, jit=0.005, cuts=4)
        beam("leg", (x, 0.3, 0.0), (x, 0.12, 1.16), 0.085, 0.075, wood, root, seed=404 + i, up=(1, 0, 0), bevel=0.014, jit=0.005, cuts=4)
        beam("tie", (x, -0.2, 0.3), (x, 0.27, 0.3), 0.06, 0.07, wood, root, seed=408 + i, up=(0, 0, 1), cuts=2)
    beam("rail", (-0.92, 0.1, 1.17), (0.92, 0.1, 1.19), 0.12, 0.09, wood, root, seed=412, bevel=0.016, jit=0.006, cuts=6)
    beam("low", (-0.86, -0.12, 0.34), (0.86, -0.12, 0.33), 0.12, 0.05, wood, root, seed=413, bevel=0.012, jit=0.005, cuts=6)
    beam("sill", (-0.86, -0.02, 0.05), (0.86, -0.02, 0.05), 0.3, 0.06, wood, root, seed=414, bevel=0.012, jit=0.006, cuts=6)

    def leaf(base, d, L, W, name):                                 # a leaf-shaped head on its socket, ridged down the middle
        side = Vector((1, 0, 0))
        nrm = d.cross(side).normalized()
        rings = []
        for t, k in ((0.0, 0.25), (0.12, 0.85), (0.3, 1.0), (0.6, 0.68), (0.85, 0.3), (1.0, 0.02)):
            c = base + d * L * t
            rings.append([c + side * W * k, c + nrm * 0.014 * (1.1 - t), c - side * W * k, c - nrm * 0.014 * (1.1 - t)])
        loft(name, rings, steel, root, tex_m=0.6)
        spar("socket", base - d * 0.16, base + d * 0.03, 0.024, 0.02, steel, root)
    for i, x in enumerate((-0.68, -0.44, -0.17, 0.12, 0.36, 0.66)):
        L = rng.uniform(1.95, 2.25)
        foot_ = Vector((x + rng.uniform(-0.03, 0.03), -0.09 + rng.uniform(-0.02, 0.02), 0.08))
        top = Vector((x + rng.uniform(-0.06, 0.06), 0.045, 1.24))
        d = (top - foot_).normalized()
        spar("shaft", foot_, foot_ + d * L, 0.021, 0.019, ash, root)
        end = foot_ + d * L
        if i == 4:                                                 # the bill: a broad chopping blade with a hook and a spike
            rings = []
            for t, a, b in ((0.0, 0.03, 0.03), (0.15, 0.09, 0.03), (0.45, 0.13, 0.03), (0.62, 0.11, 0.03), (0.8, 0.02, 0.03), (1.15, 0.004, 0.006)):
                c = end + d * 0.42 * t
                rings.append([c + Vector((a, 0, 0)), c + Vector((0, -0.013, 0)), c - Vector((b, 0, 0)), c + Vector((0, 0.013, 0))])
            loft("bill", rings, steel, root, tex_m=0.6)
            spar("socket", end - d * 0.2, end + d * 0.05, 0.027, 0.023, steel, root)
        else:
            leaf(end, d, rng.uniform(0.27, 0.34), rng.uniform(0.034, 0.045), "head")
    for i, x in enumerate((-0.3, 0.24)):                           # two sheathed swords slung in front
        a = Vector((x, -0.02 + 0.03 * i, 1.14))
        d = Vector((0.05 * (1 if i else -1), -0.16, -1)).normalized()
        beam("sheath", a - Vector((0, 0.04, 0)), a - Vector((0, 0.04, 0)) + d * 0.78, 0.062, 0.03, leather, root, seed=430 + i, up=(0, 1, 0), bevel=0.01, cuts=3)
        beam("guard", a + Vector((-0.1, -0.045, 0.02)), a + Vector((0.1, -0.045, 0.02)), 0.03, 0.03, steel, root, seed=434 + i, bevel=0.006, cuts=1)
        spar("grip", a + Vector((0, -0.045, 0.03)), a + Vector((0, -0.03, 0.17)), 0.018, 0.018, leather, root)
        bpy.ops.mesh.primitive_uv_sphere_add(segments=10, ring_count=6, radius=0.028, location=a + Vector((0, -0.028, 0.19)))
        bpy.context.active_object.data.materials.append(steel)
        bpy.context.active_object.parent = root
        rope_line("belt", [a + Vector((-0.03, -0.05, -0.1)), a + Vector((-0.02, 0.06, 0.08)), a + Vector((0.03, 0.08, 0.08)), a + Vector((0.04, -0.05, -0.12))], 0.011, leather, root)
    basis = Matrix.Rotation(math.radians(68), 3, "X") @ Matrix.Rotation(math.radians(-15), 3, "Z")
    round_shield(root, (0.5, -0.36, 0.36), 0.36, basis, (0.46, 0.6, 0.8), 7, 0.6)


def build_trough(angle):
    """A horse trough 1.8 m long, hollowed from one oak log: round-bellied, its bark still on in places, its ends left solid
    and split with drying, the water dark and still a hand under the rim, iron straps round both ends, on two chocks."""
    root = prop_root("trough", angle)
    wood = old_timber("trough", (0.8, 0.76, 0.68), 0.35, 0.45, 0.7)
    rng = random.Random(1293)
    bark = tinted_mat("bark", "bark_brown_02", (0.62, 0.5, 0.4), 0.95, grey=0.35, stain=0.6, stain_scale=4.0,
                      bands=((0.3, 0.05, (0.45, 0.6, 0.34), "mul", 0.08),))
    L, R, ri, zc = 0.9, 0.31, 0.2, 0.42
    A = [math.radians(180 + 180 * k / 14) for k in range(15)]
    xs = [-L + 2 * L * i / 16 for i in range(17)]
    wob = lambda x, a: 1 + 0.05 * math.sin(3 * a + 3.1 * x) + 0.035 * math.sin(7 * x + 2 * a) + 0.03 * x
    rings = []
    for x in xs:                                                   # the outside: a flattened round, open at the top
        rings.append([(x, R * wob(x, a) * (math.cos(a) * (1 + 0.16 * -math.sin(a))), max(0.05, zc + R * 1.16 * wob(x, a) * math.sin(a))) for a in A])
    loft("log", rings, bark, root, closed=False, tex_m=0.9, swap=True)
    inside = tinted_mat("inside", "weathered_brown_planks", (0.8, 0.75, 0.66), 0.8, grey=0.4, stain=0.5,     # wet to a line over the water
                        bands=((zc - 0.03, zc - 0.055, (0.3, 0.34, 0.26), "mul", 0.012),))
    inner = []
    for x in (-L + 0.14, -L + 0.17, -0.4, 0.0, 0.4, L - 0.17, L - 0.14):
        k = 1.0 if abs(x) < L - 0.16 else 0.9
        inner.append([(x, -ri * k * math.cos(a), zc + ri * k * math.sin(a)) for a in A])
    loft("hollow", inner, inside, root, closed=False, tex_m=0.9, swap=True)
    dark = flat_mat("split_dark", (0.006, 0.005, 0.004), 1.0)
    for s in (-1, 1):                                              # the lips, the solid ends' tops and the ends
        beam("lip", (-L, s * (R + ri) / 2, zc + 0.005), (L, s * (R + ri) / 2, zc + 0.005), R - ri + 0.01, 0.05, wood, root, seed=450 + s, bevel=0.018, jit=0.014, cuts=9)
        beam("end", (s * (L - 0.075), -R + 0.03, zc - 0.005), (s * (L - 0.075), R - 0.03, zc - 0.005), 0.15, 0.05, wood, root, seed=453 + s, bevel=0.012, jit=0.006, cuts=4)
        V = [Vector((s * L, 0, zc))] + [Vector(p) for p in rings[0 if s < 0 else -1]]
        F = [(0, k, k + 1) if s < 0 else (0, k + 1, k) for k in range(1, len(V) - 1)]
        mesh_obj("cap", V, F, [(v.y / 0.9 + 0.4, v.z / 0.9) for v in V], wood, root)
        V = [Vector((s * (L - 0.14), 0, zc))] + [Vector(p) for p in inner[0 if s < 0 else -1]]
        mesh_obj("inner_cap", V, [(0, k + 1, k) if s < 0 else (0, k, k + 1) for k in range(1, len(V) - 1)], [(v.y / 0.9, v.z / 0.9) for v in V], inside, root)
        for a, n in ((3.6, 0.8), (4.5, 0.95), (5.5, 0.6)):            # the drying splits, from the heart out
            q, o = Vector((0, math.cos(a), math.sin(a) * 1.1)) * R * n, Vector((0, -math.sin(a), math.cos(a))) * 0.016
            c0 = Vector((s * (L + 0.004), 0.01, zc - 0.07))
            V = [c0, c0 + q * 0.75 + o, c0 + q * 0.75 - o]
            mesh_obj("split", V, [(0, 1, 2), (0, 2, 1)], [(0, 0), (1, 0), (0, 1)], dark, root)
        rope_line("strap", [(s * (L - 0.24), (R + 0.012) * math.cos(a), max(0.05, zc + (R * 1.12 + 0.012) * math.sin(a))) for a in A], 0.016, worn_iron(), root)
        rough_block("chock", (s * 0.55, 0, 0.04), (0.16, 0.62, 0.12), wood, root, seed=457 + s, bevel=0.015, jit=0.006)
    water = flat_mat("trough_water", (0.012, 0.016, 0.015), 0.12)      # dark still water: a slow sheen on it, a few straws
    nt = water.node_tree
    bs = nt.nodes["Principled BSDF"]
    co, noise, ramp = nt.nodes.new("ShaderNodeTexCoord"), nt.nodes.new("ShaderNodeTexNoise"), nt.nodes.new("ShaderNodeValToRGB")
    noise.inputs["Scale"].default_value, noise.inputs["Detail"].default_value, noise.inputs["Roughness"].default_value = 3.6, 9.0, 0.78
    E = ramp.color_ramp.elements
    E[0].position, E[1].position = 0.42, 0.62
    E[0].color, E[1].color = (0.01, 0.014, 0.014, 1), (0.05, 0.062, 0.058, 1)
    nt.links.new(co.outputs["Object"], noise.inputs["Vector"])
    nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bs.inputs["Base Color"])
    chaff = []
    for x, y, a, n in ((-0.52, -0.12, 0.4, 0.11), (-0.44, -0.15, 2.2, 0.08), (0.1, 0.13, 1.1, 0.07), (0.58, -0.1, 2.7, 0.1)):
        chaff.append([(x + q * n * math.cos(a), y + q * n * math.sin(a), zc - 0.094) for q in (-0.5, 0.5)])
    straws("chaff", chaff, hay_mat("chaff", 9.0, foot=False), root, rng, width=(0.01, 0.016))
    quad("water", [(-L + 0.14, -ri, zc - 0.1), (L - 0.14, -ri, zc - 0.1), (L - 0.14, ri, zc - 0.1), (-L + 0.14, ri, zc - 0.1)],
         [(0, 0), (1, 0), (1, 1), (0, 1)], water, root)


# ---- boats
def build_oar(p0, d, root, wood, rope, reach=2.9):
    """A whole oar: a round loom from its handle p0 along unit d (xy), a leather collar, a spoon blade."""
    p0, d = Vector(p0), Vector((d[0], d[1], 0.0)).normalized()
    loom = reach - 0.7
    spar("loom", p0, p0 + d * loom, 0.026, 0.03, wood, root)
    spar("grip", p0, p0 + d * 0.22, 0.032, 0.032, wood, root)
    spar("collar", p0 + d * (loom * 0.45), p0 + d * (loom * 0.45 + 0.1), 0.04, 0.04, rope, root, verts=8)
    beam("blade", p0 + d * (loom - 0.02), p0 + d * reach, 0.19, 0.022, wood, root, seed=int(p0.y * 100) + 7, bevel=0.008, cuts=3,
         taper=None)


def sand_drift(root_angle, L, W, seed):
    """T189: the beach round a boat drawn up on it: the map's own sand (sand.png at its scale), scooped by the keel and heaped against
    the strakes, higher where the tide pushed it, dying into the map's sand at a ragged rim. In the boat's axes, on the ground."""
    rng = random.Random(seed)
    mat = moor_turf("drift", "sand.png")
    root = prop_root("drift", root_angle)
    nr, na, V, F, rim = 26, 96, [], [], []
    ph = [rng.uniform(0, math.tau) for _ in range(4)]
    for k in range(nr + 1):
        for i in range(na):
            a, f = i / na * math.tau, k / nr
            r = 0.15 + 0.85 * f
            wob = 1 + 0.1 * math.sin(2 * a + ph[0]) + 0.07 * math.sin(5 * a + ph[1])
            x, y = math.cos(a) * r * (L / 2 + 0.62) * wob, math.sin(a) * r * (W / 2 + 0.72) * wob
            e = math.hypot(x / (L / 2), y / (W / 2 * 0.62))
            bank = math.exp(-((e - 1.05) / 0.42) ** 2) * (0.13 + 0.05 * math.sin(3 * a + ph[2]) + 0.03 * math.sin(7 * a + ph[3]))
            z = max(0.004, bank * (1 - f ** 3) + 0.01 * mnoise.noise(Vector((x * 5, y * 5, seed))))
            V.append((x, y, z if e > 0.86 else -0.25))          # (none of it inside her)
            rim.append(max(0.0, (r - 0.55) / 0.45) * 0.98 + (0.0 if f < 1 else 0.3))
    for k in range(nr):
        for i in range(na):
            b, c = k * na + i, k * na + (i + 1) % na
            F.append((b, b + na, c + na, c))
    ca, sa = math.cos(math.radians(root_angle)), math.sin(math.radians(root_angle))
    o = mesh_obj("drift", V, F, [((v[0] * ca - v[1] * sa) / 2.0, (v[0] * sa + v[1] * ca) / 2.0) for v in V], mat, root)
    at = o.data.attributes.new("rim", "FLOAT", "POINT")
    at.data.foreach_set("value", rim)
    o.data.attributes.new("pit", "FLOAT", "POINT")
    for f in o.data.polygons:
        f.use_smooth = True
    o["model_only"] = True


def build_rowboat(angle):
    """A clinker-built open boat 5 m long, 1.7 m in the beam: stem and stern posts, three thwarts, a floor, a painter coiled in the
    bow; her strakes in paint weathered through to the grain. T189: her ends drawn to a stem, her thwarts laid flat (they stood on edge), her oars
    stowed fore and aft; drawn up (angle -45, 0) she lies over on her bilge, sunk in the sand's drift, and only afloat (45) on her keel."""
    wood = old_timber("boat_wood", (0.92, 0.84, 0.72), 0.3, 0.7, 0.35)
    tar = tinted_mat("tarred", "weathered_brown_planks", (0.2, 0.18, 0.16), 0.8, grey=0.4, stain=0.5)
    paint = tinted_mat("paint", "weathered_brown_planks", (0.14, 0.42, 0.34), 0.7, grey=0.1, stain=0.7, stain_scale=7.0, bands=(
        (0.8, 0.12, (0.3, 0.55, 0.28), "mul", 0.1),))
    rope = flat_mat("rope", (0.3, 0.23, 0.13), 0.95)
    root = prop_root("rowboat", angle)
    L, B, H0, sheer, tuck, fine = 5.0, 1.7, 0.55, 0.28, 0.24, 0.72
    if angle != 45:
        lay = Matrix.Translation((0, 0, -0.1)) @ Matrix.Rotation(math.radians(angle), 4, "Z") @ Matrix.Rotation(math.radians(9), 4, "X") \
            @ Matrix.Rotation(math.radians(-1.6), 4, "Y")
        root.rotation_euler, root.location = lay.to_euler(), lay.to_translation()
        sand_drift(angle, L, B, 11 + angle)
    lap_hull(root, L, B, H0, sheer, tuck, 5, paint, wood, z0=0.07, wale=tar, fine=fine, bottom=wood)
    stem(root, L, H0, sheer, tar, 0.07, 5)
    beam("keel", (-2.35, 0, 0.04), (2.35, 0, 0.04), 0.09, 0.1, tar, root, seed=1, cuts=6)
    for i in range(5):
        y = -0.22 + 0.11 * i
        r = min(1.75, hull_room(L, B, H0, sheer, tuck, fine, 0.1, y))
        beam("floor", (-r, y, 0.15), (r, y, 0.15), 0.1, 0.03, wood, root, seed=10 + i, cuts=4)
    for x in (-1.25, 0.05, 1.3):
        w = 2 * hull_point(L, B - 0.07, H0, sheer, tuck, x, 0.72, 1, fine)[1]
        beam("thwart", (x, -w / 2, 0.45), (x, w / 2, 0.45), 0.25 + 0.02 * x, 0.045, wood, root, seed=int(30 + x * 10), cuts=5)
    for sy in (-1, 1):                                            # the oars stowed on the thwarts, fore and aft
        build_oar((-1.62, sy * 0.24, 0.5), (0.997, sy * 0.05), root, wood, rope)
    for k in range(4):
        r = 0.16 - 0.025 * (k % 2)
        rope_line("painter", [(1.72 + r * math.cos(a), r * math.sin(a), 0.19 + 0.03 * k) for a in [i / 18 * math.tau for i in range(18)]], 0.018, rope, root, cyclic=True)


def crab_pot(root, at, r, h, rope, net, rng):
    """T189: a pot of bent withies under a net, its mouth on top."""
    x, y, z = at
    prof = [(1.0, 0.0), (1.02, 0.35), (0.86, 0.72), (0.34, 1.0)]
    for f, k in prof:
        rope_line("hoop", [(x + r * f * math.cos(a), y + r * f * math.sin(a), z + h * k + 0.015) for a in [i / 14 * math.tau for i in range(14)]],
                  0.013, rope, root, cyclic=True)
    for i in range(11):
        a = i / 11 * math.tau + rng.uniform(-0.05, 0.05)
        rope_line("rib", [(x + r * f * math.cos(a), y + r * f * math.sin(a), z + h * k + 0.015) for f, k in prof], 0.009, rope if i % 3 == 0 else net, root)


def build_fishing_boat(angle):
    """A clinker fishing boat 8 m long, 2.7 m in the beam, moored with her waterline at the surface: tarred and
    weathered-blue topsides, a pale wale, a half deck forward, a mast stepped with a canvas sail furled on its yard,
    a net of knotted mesh heaped in the stern, floats, a tiller."""
    wood = old_timber("boat_wood", (0.92, 0.84, 0.72), 0.3, 0.7, 0.35)
    other = angle == 180                 # T189: the second boat: dull red strakes, a tanned sail, pots and a keg where the first has her net
    paint = tinted_mat("paint", "weathered_brown_planks", (0.52, 0.2, 0.14) if other else (0.1, 0.22, 0.34), 0.7, grey=0.12, stain=0.55, stain_scale=6.0, bands=(
        (0.85, 0.1, (0.3, 0.55, 0.28), "mul", 0.1),))
    wale = tinted_mat("wale", "weathered_brown_planks", (0.9, 0.82, 0.62), 0.8, grey=0.35, stain=0.4)
    sail = tinted_mat("sail", "hessian_380", (0.62, 0.36, 0.22) if other else (0.8, 0.74, 0.62), 0.95, grey=0.25 if other else 0.4, stain=0.4)
    net = flat_mat("net", (0.05, 0.045, 0.035), 1.0)
    cork = flat_mat("cork", (0.18, 0.12, 0.05), 0.9)
    rope = flat_mat("rope", (0.2, 0.15, 0.08), 0.95)
    root = prop_root("fishing_boat", angle)
    L, B, H0, sheer, tuck, fine = 8.0, 2.7, 0.55, 0.55, 0.6, 0.74
    lap_hull(root, L, B, H0, sheer, tuck, 6, paint, wood, z0=0.0, clinker=0.018, wale=wale, fine=fine, bottom=wood)
    stem(root, L, H0, sheer, wale, 0.0, 7)
    for i in range(14):                                        # T189: every board runs to the planking, no further
        y = -0.845 + 0.13 * i
        r = hull_room(L, B, H0, sheer, tuck, fine, 0.08, y, 0.03)
        beam("floor", (-r, y, 0.1), (r, y, 0.1), 0.122, 0.04, wood, root, seed=10 + i, cuts=5)
    for i in range(12):
        y = -1.1 + 0.2 * i
        r = hull_room(L, B, H0, sheer, tuck, fine, 0.6, y, 0.05)
        if r > 1.8:
            beam("deck", (1.6, y, 0.62), (r, y, 0.62), 0.193, 0.05, wood, root, seed=20 + i, cuts=3)
    beam("coaming", (1.6, -1.0, 0.68), (1.6, 1.0, 0.68), 0.06, 0.24, wood, root, seed=30, cuts=4)
    for k, x in enumerate((0.55, -0.95)):                      # T189: laid flat, rail to rail
        w = hull_point(L, B - 0.07, H0, sheer, tuck, x, 0.75, 1, fine)[1]
        beam("thwart", (x, -w, 0.43), (x, w, 0.43), 0.3, 0.06, wood, root, seed=31 + k, cuts=5)
    tilt = math.radians(-11 if other else 14)
    spar("mast", (1.2, 0, 0.05), (1.2, 0, 4.4), 0.085, 0.055, wood, root, verts=10)
    up = 2.4 * math.sin(tilt)
    spar("yard", (1.2 - 2.4 * math.cos(tilt), 0, 3.3 - up), (1.2 + 2.4 * math.cos(tilt), 0, 3.3 + up), 0.05, 0.035, wood, root, verts=8)
    # the furled sail: a canvas sausage rolled along the yard, its section lobed by folds, sagging and swelling mid-yard
    p0, p1 = Vector((1.2 - 2.3 * math.cos(tilt), 0, 3.3 - 0.96 * up)), Vector((1.2 + 2.3 * math.cos(tilt), 0, 3.3 + 0.94 * up))
    d = (p1 - p0).normalized()
    a = d.cross(Vector((0, 1, 0))).normalized()
    b = d.cross(a).normalized()
    rng = random.Random(7)
    rings = []
    for j in range(24):
        t = j / 23
        c = p0 + (p1 - p0) * t + Vector((0, 0, -0.08 * math.sin(t * math.pi)))
        r0 = 0.15 + 0.07 * math.sin(t * math.pi) ** 0.6
        ring = []
        for k in range(18):
            ang = k / 18 * math.tau
            r = r0 * (1 + 0.28 * math.sin(5 * ang + t * 4 + 1.0) + 0.1 * math.sin(11 * ang - t * 7)) + 0.012 * rng.uniform(-1, 1)
            ring.append(c + (a * math.cos(ang) + b * math.sin(ang)) * r)
        rings.append(ring)
    loft("sail", rings, sail, root, tex_m=0.35)
    for t in (0.1, 0.27, 0.45, 0.63, 0.8, 0.92):                  # the gaskets binding the furl
        c = p0 + (p1 - p0) * t + Vector((0, 0, -0.08 * math.sin(t * math.pi)))
        r = 0.2 + 0.07 * math.sin(t * math.pi) ** 0.6
        rope_line("gasket", [c + (a * math.cos(k / 14 * math.tau) + b * math.sin(k / 14 * math.tau)) * r for k in range(14)], 0.012, rope, root, cyclic=True)
    for sgn in (-1, 1):                                            # shrouds to the rail
        for sx in (0.9, 1.5):
            rope_line("shroud", [(1.2, 0, 3.6), (sx, sgn * 1.2, 0.7)], 0.01, rope, root)
    # the net: a mesh of knotted lines draped over a heap in the stern
    def heap(x, y):
        return 0.3 + 0.34 * math.exp(-((x + 2.4) ** 2 / 0.55 + y ** 2 / 0.22))
    if other:                                                  # T189: her pots, a keg, a coil on the boards amidships
        for x, y, z, r in ((-1.75, 0.42, 0.14, 0.3), (-1.8, -0.36, 0.14, 0.28), (-2.45, 0.02, 0.14, 0.3), (-1.98, 0.05, 0.5, 0.27), (0.02, -0.55, 0.14, 0.27)):
            crab_pot(root, (x, y, z), r, 0.36, tinted_mat("withy", "thatch_roof_angled", (0.62, 0.5, 0.34), 0.9), net, rng)
        cyl("keg", (-0.2, 0.62, 0.38), 0.2, 0.46, wood, root, verts=14)
        for z in (0.24, 0.52):
            cyl("keg_hoop", (-0.2, 0.62, z), 0.208, 0.035, flat_mat("hoop", (0.06, 0.05, 0.045), 0.6), root, verts=14)
    else:
        for iy in range(-6, 7):
            y = iy * 0.085
            rope_line("net", [(-3.1 + 0.1 * i, y, heap(-3.1 + 0.1 * i, y) + 0.01) for i in range(15)], 0.006, net, root)
        for ix in range(15):
            x = -3.1 + ix * 0.1
            rope_line("net", [(x, -0.51 + 0.085 * i, heap(x, -0.51 + 0.085 * i) + 0.01) for i in range(13)], 0.006, net, root)
        for i in range(6):
            cyl("float", (-2.5 + rng.uniform(-0.5, 0.5), rng.uniform(-0.4, 0.4), 0.7 + rng.uniform(0, 0.06)), 0.07, 0.14, cork, root, verts=8)
    beam("tiller", (-3.7, 0, 0.85), (-2.6, 0, 0.85), 0.05, 0.05, wood, root, seed=60, cuts=4)
    for k in range(4):                                         # T189: a coil of rope, not a cheese
        c, r = (0.25, 0.3) if other else (2.5, -0.1), 0.25 - 0.035 * (k % 2)
        z = (0.15 if other else 0.66) + 0.035 * k
        rope_line("coil", [(c[0] + r * math.cos(a), c[1] + r * math.sin(a), z) for a in [i / 18 * math.tau for i in range(18)]], 0.022, rope, root, cyclic=True)


# ---- the shore's small things (decals: one tile, real size)
def pebbles_decal(seed, n, spread, lo, hi, flat=0.6):
    """Scanned stones strewn over a tile: n of lo..hi metres, squashed `flat` high, set into the ground."""
    root = prop_root("pebbles", 0)
    rng = random.Random(seed)
    for i in range(n):
        a, r = rng.uniform(0, math.tau), spread * math.sqrt(rng.random())
        s = rng.uniform(lo, hi)
        scan(rng.choice(("boulder_01", "rock_07")), (s * rng.uniform(1.0, 1.4), s, s * flat),
             (r * math.cos(a) * 1.1, r * math.sin(a) * 0.8, 0), root, rng.uniform(0, 360), (rng.uniform(-8, 8), rng.uniform(-8, 8)),
             sink=s * 0.2)


def shell_fan(root, at, r, yaw, mat, rng):
    """A scallop: a fan of ribbed shell, hinge ears, cupped a little."""
    V, F = [], []
    N, M = 14, 6
    for j in range(M + 1):
        for i in range(N + 1):
            th = (i / N - 0.5) * 2.1
            rr = r * (j / M)
            x, y = rr * math.sin(th), rr * math.cos(th) * 0.95
            z = 0.006 + 0.012 * (j / M) * (1 - (i / N - 0.5) ** 2 * 2) + 0.0035 * math.sin(th * 18) * (j / M)
            V.append((x, y, z))
    for j in range(M):
        for i in range(N):
            a = j * (N + 1) + i
            F.append((a, a + 1, a + N + 2, a + N + 1))
    UV = [(v[0] / 0.05 + 0.5, v[1] / 0.05) for v in V]
    o = mesh_obj("scallop", V, F, UV, mat, root)
    o.location, o.rotation_euler = (at[0], at[1], 0.0), (0.12, 0.05, math.radians(yaw))
    return o


def shell_whelk(root, at, r, yaw, mat):
    """A whelk: a spiral cone of whorls round an axis lying nearly flat, the mouth open at the wide end."""
    rings = []
    for j in range(26):
        t = j / 25
        rad = r * (0.18 + 0.82 * t ** 0.8) * (1 + 0.08 * math.sin(t * 22))
        c = (t * r * 3.0, 0.0, rad * 0.9)
        ring = []
        for k in range(14):
            a = k / 14 * math.tau
            ring.append((c[0] + 0.02 * math.sin(a) * rad, c[1] + rad * math.sin(a) * 0.9, c[2] + rad * math.cos(a) * 0.9))
        rings.append(ring)
    o = loft("whelk", rings, mat, root, tex_m=0.04)
    o.location, o.rotation_euler = (at[0], at[1], 0.0), (0.0, 0.0, math.radians(yaw))
    return o


def shell_mussel(root, at, r, yaw, mat):
    V, F = [], []
    N, M = 12, 8
    for j in range(M + 1):
        for i in range(N + 1):
            u, v = j / M, i / N
            x = (u - 0.5) * r * 2.4
            w = r * 0.8 * math.sin(math.pi * u ** 0.8) * (1.0 - 0.3 * u)
            y = (v - 0.5) * 2 * w
            z = 0.012 * math.sin(math.pi * v) * (0.4 + math.sin(math.pi * u)) + 0.002 * math.sin(u * 30)
            V.append((x, y, z + 0.004))
    for j in range(M):
        for i in range(N):
            a = j * (N + 1) + i
            F.append((a, a + 1, a + N + 2, a + N + 1))
    o = mesh_obj("mussel", V, F, [(p[0] / 0.05, p[1] / 0.05) for p in V], mat, root)
    o.location, o.rotation_euler = (at[0], at[1], 0.0), (0.0, 0.0, math.radians(yaw))
    return o


def shells_decal(seed):
    """Modelled shells on the sand: scallops (pale, banded), whelks, blue-black mussel halves, a few scanned pebbles."""
    root = prop_root("shells", 0)
    rng = random.Random(seed)
    scal = flat_mat("scallop", (0.62, 0.45, 0.34), 0.45)
    scal2 = flat_mat("scallop2", (0.7, 0.62, 0.5), 0.45)
    whelk = flat_mat("whelk", (0.5, 0.4, 0.3), 0.5)
    muss = flat_mat("mussel", (0.035, 0.04, 0.07), 0.3)
    for i in range(7):
        a, r = rng.uniform(0, math.tau), 0.4 * math.sqrt(rng.random())
        at = (r * math.cos(a), r * math.sin(a) * 0.8)
        k = i % 3
        if k == 0:
            shell_fan(root, at, rng.uniform(0.035, 0.06), rng.uniform(0, 360), rng.choice((scal, scal2)), rng)
        elif k == 1:
            shell_whelk(root, at, rng.uniform(0.014, 0.022), rng.uniform(0, 360), whelk)
        else:
            shell_mussel(root, at, rng.uniform(0.025, 0.04), rng.uniform(0, 360), muss)
    pebbles_decal(seed + 100, 5, 0.4, 0.03, 0.06)


def ribbon(name, pts, widths, mat, parent, rng):
    """A flat strand of weed along pts (a polyline), width widths[i], twisting a little, frilled at its edge."""
    V, F, UV = [], [], []
    for i, p in enumerate(pts):
        p = Vector(p)
        t = (Vector(pts[min(i + 1, len(pts) - 1)]) - Vector(pts[max(i - 1, 0)])).normalized()
        s = t.cross(Vector((0, 0, 1)))
        s = s.normalized() if s.length > 1e-4 else Vector((1, 0, 0))
        s = (s + Vector((0, 0, 0.6 * math.sin(i * 1.3 + rng.random())))).normalized()
        w = widths[i] * (1 + 0.25 * math.sin(i * 2.9 + rng.random()))
        V.extend((p - s * w / 2, p + s * w / 2))
        UV.extend(((0, i * 0.2), (1, i * 0.2)))
    for i in range(len(pts) - 1):
        q = 2 * i
        F.append((q, q + 1, q + 3, q + 2))
    return mesh_obj(name, V, F, UV, mat, parent)


def wrack_decal(seed):
    """A drift of wet kelp: strands laid in a loose wave across the tile, a few bladder pods, a pale twig."""
    root = prop_root("wrack", 0)
    rng = random.Random(seed)
    kelp = [flat_mat("kelp%d" % i, c, 0.28) for i, c in enumerate(((0.05, 0.065, 0.02), (0.1, 0.075, 0.025), (0.04, 0.05, 0.02)))]
    pod = flat_mat("pod", (0.12, 0.1, 0.03), 0.25)
    twig = flat_mat("twig", (0.5, 0.45, 0.36), 0.8)
    for i in range(rng.randint(5, 7)):
        x0, y0 = rng.uniform(-0.45, -0.2), rng.uniform(-0.25, 0.25)
        L = rng.uniform(0.45, 0.8)
        ang = rng.uniform(-0.35, 0.35)
        pts, ws = [], []
        for j in range(12):
            t = j / 11
            pts.append((x0 + L * t * math.cos(ang) + 0.04 * math.sin(t * 9 + i), y0 + L * t * math.sin(ang) * 0.6 + 0.05 * math.sin(t * 6 + i * 2),
                        0.008 + 0.006 * math.sin(t * 20 + i) + 0.01 * (1 - t) ** 3))
            ws.append(0.03 * (1 - 0.6 * t) * rng.uniform(0.8, 1.2) + 0.012)
        ribbon("kelp", pts, ws, rng.choice(kelp), root, rng)
    for i in range(rng.randint(3, 6)):
        r = 0.016 * rng.uniform(0.8, 1.3)
        bpy.ops.mesh.primitive_uv_sphere_add(segments=10, ring_count=6, radius=r, location=(rng.uniform(-0.4, 0.4), rng.uniform(-0.2, 0.2), r * 0.7))
        p = bpy.context.active_object
        p.data.materials.append(pod)
        p.parent = root
    spar("twig", (rng.uniform(-0.3, 0), rng.uniform(-0.2, 0.2), 0.012), (rng.uniform(0.1, 0.4), rng.uniform(-0.2, 0.2), 0.016), 0.006, 0.004, twig, root, verts=5)


def shingle_decal(seed):
    """Shingle at the tide line: rounded pebbles of the rock library's scans, many and small, greys and browns."""
    pebbles_decal(seed, 34, 0.42, 0.02, 0.05, flat=0.55)


# ---- T107: the Warrens' floor clutter as 3D decals (STYLE.md rule 1; were gen_tiles.py's painted icon, ellipses and
# pen stroke): bones half-buried in the floor's dust, ash and cinders with charred bits, a crack cut into the floor with
# a broken lip. "Half-buried": a bone's vertices under the floor are pressed up onto it, and the dust lies over it; the
# crack is a hole in a holdout floor (the game's own floor shows round it) over the dark below, which the scene's hidden
# ground plane keeps out of the sun (as T100b's hatch).
FLOOR_PHOTO = "monastery_stone_floor"     # the Warrens' floor (fetch_textures.py warrens)


def fade_edge(m, r0, r1, wander=0.08, scale=7.0):
    """The material's alpha falls from 1 at r0 to 0 at r1 m from its object's z axis, the edge wandered by noise."""
    nt = m.node_tree
    tc = nt.nodes.new("ShaderNodeTexCoord")
    flat = nt.nodes.new("ShaderNodeVectorMath")
    flat.operation = "MULTIPLY"
    flat.inputs[1].default_value = (1.0, 1.0, 0.0)
    nt.links.new(tc.outputs["Object"], flat.inputs[0])
    ln = nt.nodes.new("ShaderNodeVectorMath")
    ln.operation = "LENGTH"
    nt.links.new(flat.outputs[0], ln.inputs[0])
    noi = nt.nodes.new("ShaderNodeTexNoise")
    noi.inputs["Scale"].default_value = scale
    noi.inputs["Detail"].default_value = 5.0
    nt.links.new(tc.outputs["Object"], noi.inputs["Vector"])
    ad = nt.nodes.new("ShaderNodeMath")
    ad.operation = "MULTIPLY_ADD"
    nt.links.new(noi.outputs["Fac"], ad.inputs[0])
    ad.inputs[1].default_value = 2 * wander
    nt.links.new(ln.outputs["Value"], ad.inputs[2])
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.clamp = True
    mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = r0 + wander, r1 + wander
    mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = 1.0, 0.0
    nt.links.new(ad.outputs[0], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], nt.nodes["Principled BSDF"].inputs["Alpha"])
    return m


def mound(name, root, mat, rng, R, h, rough=0.5, tex_m=1.8):
    """A low heap R m round, h m high at its heart, its surface lumpy (noise), flat to the floor at its rim."""
    nr, na = 16, 40
    ox, oy = rng.uniform(0, 50), rng.uniform(0, 50)
    V, F = [(0.0, 0.0, h)], []
    for k in range(1, nr + 1):
        for i in range(na):
            a = i / na * math.tau
            r = R * k / nr
            x, y = r * math.cos(a), r * math.sin(a)
            lump = 1 + rough * mnoise.noise(Vector((x * 9 + ox, y * 9 + oy, 0.3)))
            V.append((x, y, max(0.0005, h * (1 - (r / R) ** 2) ** 1.6 * lump)))
    for i in range(na):
        F.append((0, 1 + i, 1 + (i + 1) % na))
    for k in range(1, nr):
        for i in range(na):
            a0, a1 = 1 + (k - 1) * na + i, 1 + (k - 1) * na + (i + 1) % na
            F.append((a0, a0 + na, a1 + na, a1))
    o = mesh_obj(name, V, F, [(v[0] / tex_m, v[1] / tex_m) for v in V], mat, root)
    for p in o.data.polygons:
        p.use_smooth = True
    return lambda x, y: max(0.0, h * (1 - min(1.0, (x * x + y * y) / R / R)) ** 1.6)


def tube(name, pts, radii, mat, root, sides=8, flat=0.85, floor=0.0, tex_m=0.06):
    """A bone (or a stick): rings round a path of points, its ends closed small; nothing under `floor` (buried)."""
    rings = []
    for k, (p, r) in enumerate(zip(pts, radii)):
        p = Vector(p)
        t = (Vector(pts[min(k + 1, len(pts) - 1)]) - Vector(pts[max(k - 1, 0)])).normalized()
        side = t.cross(Vector((0, 0, 1)))
        side = side.normalized() if side.length > 1e-4 else Vector((1, 0, 0))
        up = side.cross(t).normalized()
        ring = []
        for q in range(sides):
            a = q / sides * math.tau
            v = p + side * (r * math.cos(a)) + up * (r * flat * math.sin(a))
            ring.append((v.x, v.y, max(floor, v.z)))
        rings.append(ring)
    return loft(name, rings, mat, root, tex_m=tex_m)


def long_bone(root, mat, rng, at, length, yaw, sink, r=0.014, bend=0.04):
    """A limb bone: a shaft swelling to knuckled ends, a little bowed, tilted and sunk into the floor."""
    n = 16
    c, s_ = math.cos(yaw), math.sin(yaw)
    tilt = rng.uniform(-0.12, 0.12)
    pts, radii = [], []
    for j in range(n + 1):
        t = j / n
        end = max(0.0, 1 - min(t, 1 - t) / 0.17)
        x = (t - 0.5) * length
        yb = bend * length * math.sin(math.pi * t) * 0.3
        z = r * 0.7 - sink + tilt * x
        pts.append((at[0] + x * c - yb * s_, at[1] + x * s_ + yb * c, z))
        radii.append(r * (0.62 + 0.8 * end ** 2) * (0.35 if j in (0, n) else 1.0) * rng.uniform(0.95, 1.05))
    return tube("bone", pts, radii, mat, root, floor=0.0004)


def rib(root, mat, rng, at, R, yaw, sink, z0=0.0):
    """A rib: a thin flat curve lying on its side, one end lifted (z0: on a heap)."""
    a0 = rng.uniform(0, math.tau)
    pts, radii = [], []
    for j in range(13):
        a = a0 + j / 12 * 1.9
        pts.append((at[0] + R * math.cos(a), at[1] + R * 0.8 * math.sin(a), z0 + 0.006 - sink + 0.02 * (j / 12) ** 2))
        radii.append(0.0065 * (1 - 0.45 * j / 12))
    return tube("rib", pts, radii, mat, root, sides=6, flat=0.45, floor=0.0004)


def bone_mat():
    return tinted_mat("bone", "lambis_shell", (1.25, 1.16, 0.98), 0.75, grey=0.5, stain=0.4, stain_scale=28,
                      bands=((0.012, 0.0, (0.55, 0.5, 0.42), "mul", 0.006),))


def old_bone_mat():
    """T107b: bone long in the dirt: browner, stained darker, for a heap's lower layers."""
    return tinted_mat("bone_old", "lambis_shell", (0.92, 0.8, 0.6), 0.8, grey=0.5, stain=0.6, stain_scale=22,
                      bands=((0.012, 0.0, (0.5, 0.44, 0.36), "mul", 0.006),))


def bone_between(root, mat, rng, p0, p1, r):
    """T107b: a limb bone from p0 to p1 (any slope): a shaft swelling to knobbed ends (twice the shaft), a little
    bowed: long thin shafts alone read as a pile of sticks."""
    n = 14
    p0, p1 = Vector(p0), Vector(p1)
    d = p1 - p0
    side = d.cross(Vector((0, 0, 1)))
    side = side.normalized() if side.length > 1e-4 else Vector((1, 0, 0))
    bow = rng.uniform(-0.035, 0.035) * d.length
    pts, radii = [], []
    for j in range(n + 1):
        t = j / n
        end = max(0.0, 1 - min(t, 1 - t) / 0.17)
        pts.append(tuple(p0 + d * t + side * bow * math.sin(math.pi * t)))
        radii.append(r * (0.6 + 1.4 * end ** 2.5) * (0.4 if j in (0, n) else 1.0) * rng.uniform(0.95, 1.05))
    return tube("bone", pts, radii, mat, root, floor=0.0004)


def skull(root, mat, dark, at, yaw, pitch=0.0, roll=0.0, s=1.0):
    """T107b: a skull at real size (19 cm long): the cranium, the face under its front, dark sockets and nose cavity,
    its jaw gone; turned by yaw, pitched and rolled where it lies on a heap."""
    rot = Matrix.Rotation(yaw, 3, "Z") @ Matrix.Rotation(-pitch, 3, "Y") @ Matrix.Rotation(roll, 3, "X")
    at = Vector(at)

    def T(x, y, z):
        return tuple(at + rot @ (Vector((x, y, z)) * s))

    def blob(name, x0, x1, z, r, m, flat=0.9, n=9):
        pts = [T(x0 + (x1 - x0) * j / (n - 1), 0.0, z) for j in range(n)]
        rad = [max(0.003, s * r * math.sqrt(max(0.0, 1 - (2 * j / (n - 1) - 1) ** 2))) for j in range(n)]
        return tube(name, pts, rad, m, root, sides=14, flat=flat, floor=0.0004)
    blob("cranium", -0.105, 0.075, 0.068, 0.072, mat)
    blob("face", 0.02, 0.1, 0.035, 0.043, mat, flat=1.0)
    for sy in (-1, 1):                   # the sockets, set into the face
        pts = [T(0.088 - 0.012 * j / 4, sy * 0.023, 0.047) for j in range(5)]
        tube("socket", pts, [s * v for v in (0.004, 0.014, 0.016, 0.014, 0.004)], dark, root, sides=10, flat=1.0, floor=0.0004)
    tube("nose", [T(0.103, 0, 0.026), T(0.098, 0, 0.022), T(0.09, 0, 0.02)], [s * 0.003, s * 0.008, s * 0.003], dark, root,
         sides=8, flat=1.3, floor=0.0004)


def ribcage(root, mat, rng, at, yaw):
    """T107d: a ribcage lying on its back, rolled a little, its ribs arching up off the spine toward the breastbone
    (gone): real size, ~0.3 m long and 0.25 m across; a rib or two broken off."""
    c, s_ = math.cos(yaw), math.sin(yaw)
    roll, L = rng.uniform(-0.5, 0.5), rng.uniform(0.28, 0.34)

    def P(u, v, w):
        v, w = v * math.cos(roll) - w * math.sin(roll), v * math.sin(roll) + w * math.cos(roll)
        return (at[0] + u * c - v * s_, at[1] + u * s_ + v * c, at[2] + max(w, -0.01))
    tube("spine", [P(-L / 2 + L * j / 8, 0.0, 0.0) for j in range(9)], [0.017] * 9, mat, root, sides=8, flat=0.8, floor=0.0004)
    for j in range(7):
        u, b = -L / 2 + L * (j + 0.8) / 8, math.sin(math.pi * (j + 1) / 8)
        a, hh = 0.09 + 0.05 * b, 0.11 + 0.07 * b
        for sg in (-1, 1):
            if rng.random() < 0.15:
                continue
            q = [math.pi * 0.85 * i / 10 for i in range(11)]
            tube("rib", [P(u - 0.025 * i / 10, sg * a * math.sin(t), hh * (1 - math.cos(t)) / 2) for i, t in enumerate(q)],
                 [0.0068 * (1 - 0.4 * i / 10) for i in range(11)], mat, root, sides=6, flat=0.45, floor=0.0004)


def bone_heap(root, rng, nrng, R, H, n_long, n_rib, n_skull, n_bits, core, dirty=False, out=0.14, shape=None, big=False):
    """T107b: bones heaped R m round, H m high: a core under layers of limb bones lying along its slopes (the lowest
    browner, some stuck out), ribs, skulls on and in it, broken bits round its foot. Returns the core's height.
    T107c: `shape` = (hgt, spot) lays them on a core of another shape the caller built (render_rocks.py bone_wall's heap
    against a wall): hgt(x, y) its height, spot(rng, kind) a place on it ("bits" round its foot).
    T107d: `big` (the wall's heap): the long bones femurs, shins and upper arms at the top of their real size, darker and
    weathered, skulls of full size lying on the bones, not in them."""
    hgt = shape[0] if shape else mound("core", root, core, nrng, R, H, 0.3)
    bone, old = bone_mat(), old_bone_mat()
    if dirty:                            # T107b (art lead: "glow in the dark"): a big heap's bones dirtied to the floor's tone
        bone = tinted_mat("bone_heap", "lambis_shell", (0.82, 0.75, 0.62), 0.8, grey=0.8, stain=0.6, stain_scale=22,
                          bands=((0.012, 0.0, (0.5, 0.45, 0.38), "mul", 0.006),))
        old = tinted_mat("bone_heap_old", "lambis_shell", (0.58, 0.51, 0.4), 0.8, grey=0.75, stain=0.65, stain_scale=22)
    if big:
        bone = tinted_mat("bone_weathered", "lambis_shell", (0.74, 0.67, 0.53), 0.85, grey=0.8, stain=0.75, stain_scale=18,
                          bands=((0.014, 0.0, (0.42, 0.37, 0.3), "mul", 0.008),))
        old = tinted_mat("bone_weathered_old", "lambis_shell", (0.47, 0.41, 0.31), 0.85, grey=0.75, stain=0.75, stain_scale=18)
        pale = tinted_mat("bone_weathered_pale", "lambis_shell", (0.9, 0.84, 0.7), 0.85, grey=0.8, stain=0.6, stain_scale=18,
                          bands=((0.014, 0.0, (0.5, 0.45, 0.37), "mul", 0.008),))    # draft 3 (art lead): tones vary
    dark = flat_mat("socket", (0.018, 0.015, 0.012), 1.0)
    for k in range(n_long):
        if shape:
            x, y = shape[1](rng, "long")
        else:
            rr, a = R * 1.05 * math.sqrt(rng.random()), rng.uniform(0, math.tau)
            x, y = rr * math.cos(a), rr * math.sin(a)
        if big:
            L = rng.choice((0.48, 0.46, 0.43, 0.4, 0.37, 0.33, 0.3)) * rng.uniform(0.94, 1.04)   # femur, shin, upper arm
            yaw = rng.uniform(0, math.tau)
            rb = rng.uniform(0.018, 0.022)
        else:
            L = rng.choice((0.44, 0.38, 0.32, 0.26, 0.24, 0.2, 0.14)) * rng.uniform(0.9, 1.08)   # femur .. finger-short
            yaw = rng.uniform(0, math.tau)
            rb = rng.uniform(0.013, 0.017) * (0.75 if L < 0.2 else 1.0)
        lift = 0.5 * rb + 0.05 * H * k / n_long
        ends = []
        for sgn in (-1, 1):
            ex, ey = x + sgn * L / 2 * math.cos(yaw), y + sgn * L / 2 * math.sin(yaw)
            ends.append((ex, ey, hgt(ex, ey) + lift))
        if rng.random() < out:           # stuck out of the heap
            ends[1] = (ends[1][0], ends[1][1], ends[1][2] + rng.uniform(0.08, 0.2) * min(1.0, H / 0.3))
        bone_between(root, (old if k < n_long * 0.3 else (old, bone, pale)[k * 7 % 3]) if big else
                     (old if k < n_long * 0.4 else bone), rng, ends[0], ends[1], rb)
    for k in range(n_rib):
        if shape:
            x, y = shape[1](rng, "rib")
        else:
            rr, a = R * 1.1 * math.sqrt(rng.random()), rng.uniform(0, math.tau)
            x, y = rr * math.cos(a), rr * math.sin(a)
        rib(root, bone if k % 3 else old, rng, (x, y), rng.uniform(0.09, 0.14), 0.0, 0.0, z0=hgt(x, y) + 0.004)
    for k in range(n_skull):
        if shape:
            x, y = shape[1](rng, "skull")
        else:
            rr, a = R * (0.25 + 0.6 * rng.random()), rng.uniform(0, math.tau)
            x, y = rr * math.cos(a), rr * math.sin(a)
        sk = rng.uniform(0.78, 1.08)     # T107b (art lead): sizes, poses and depths vary (on its side, face down, half in)
        z = hgt(x, y) - rng.uniform(0.02, 0.07) * sk
        if big:
            sk, z = 0.98 + 0.14 * (sk - 0.78) / 0.3, hgt(x, y) + 0.06 * (sk - 0.78) / 0.3 + 0.03   # standing proud
        skull(root, (pale, bone, pale, old)[k % 4] if big else (bone if k % 2 == 0 else old), dark, (x, y, z), rng.uniform(0, math.tau),
              rng.uniform(-0.9, 0.9), rng.choice((0.0, 0.0, 1.4, -1.5, 3.0)) + rng.uniform(-0.4, 0.4), sk)
    for k in range(n_skull // 3 if big else 0):      # T107d draft 3 (art lead): ribcages standing proud of the heap
        x, y = shape[1](rng, "skull")
        ribcage(root, (bone, pale, old)[k % 3], rng, (x, y, hgt(x, y) + 0.01), rng.uniform(0, math.tau))
    for k in range(n_long // 3):         # vertebrae and knuckles: short thick lumps among the long bones
        if shape:
            (x, y), yaw = shape[1](rng, "vertebra"), rng.uniform(0, math.tau)
        else:
            rr, a = R * 0.95 * math.sqrt(rng.random()), rng.uniform(0, math.tau)
            x, y, yaw = rr * math.cos(a), rr * math.sin(a), rng.uniform(0, math.tau)
        z, L = hgt(x, y) + 0.01, rng.uniform(0.03, 0.05)
        tube("vertebra", [(x - L / 2 * math.cos(yaw), y - L / 2 * math.sin(yaw), z), (x, y, z + 0.004),
                          (x + L / 2 * math.cos(yaw), y + L / 2 * math.sin(yaw), z)], [0.016, 0.022, 0.016],
             old if k % 2 else bone, root, sides=8, flat=0.8, floor=0.0004)
    for k in range(n_bits):              # broken bits round its foot
        if shape:
            (x, y), yaw, L = shape[1](rng, "bits"), rng.uniform(0, math.tau), rng.uniform(0.03, 0.1)
        else:
            rr, a = R * rng.uniform(0.7, 1.35), rng.uniform(0, math.tau)
            x, y, yaw, L = rr * math.cos(a), rr * math.sin(a), rng.uniform(0, math.tau), rng.uniform(0.03, 0.1)
        z = hgt(x, y)
        tube("bit", [(x - L / 2 * math.cos(yaw), y - L / 2 * math.sin(yaw), z + 0.002), (x, y, z + 0.005),
                     (x + L / 2 * math.cos(yaw), y + L / 2 * math.sin(yaw), z + 0.002)], [0.005, 0.008, 0.005],
             old if k % 2 else bone, root, sides=6, floor=0.0004)
    return hgt


def bones_decal(seed):
    """T107b (owner, on the painted skull and crossbones: "2d and cartoonish"; "small rendered piles of bones"): a
    small heap of bones in a drift of the floor's dust, a skull on it (two in the second), ~0.7 m round and 12 cm
    high, low enough to lie under the actors as a decal."""
    root = prop_root("bones", 0)
    rng = random.Random(seed)
    nrng = np.random.default_rng(seed)
    dust = fade_edge(tinted_mat("dust", FLOOR_PHOTO, (0.95, 0.92, 0.88), 0.95, grey=0.3, stain=0.35, stain_scale=9), 0.1, 0.38, 0.1)
    mound("dust", root, dust, nrng, 0.42, 0.01, 0.9)
    core = tinted_mat("heapcore", FLOOR_PHOTO, (0.5, 0.46, 0.42), 0.95, grey=0.5, stain=0.4, stain_scale=9)
    bone_heap(root, rng, nrng, 0.3, 0.1, 12 + 3 * (seed % 2), 5, 2 + seed % 2, 10, core)


def bonepile(seed):
    """T107b (owner: "even larger piles up against walls or blocking off whole dead ends"): a heap of bones ~1.3 m
    round and ~0.6 m high, a solid prop: a core of dark earth under layers of limb bones, ribs and skulls."""
    root = prop_root("bonepile", 0)
    rng = random.Random(seed * 31 + 7)
    nrng = np.random.default_rng(seed * 31 + 7)
    dust = fade_edge(tinted_mat("dust", FLOOR_PHOTO, (1.0, 0.97, 0.93), 0.95, grey=0.3, stain=0.35, stain_scale=9), 0.2, 0.85, 0.16)
    mound("dust", root, dust, nrng, 0.9, 0.02, 0.9)
    R, H = rng.uniform(0.6, 0.7), rng.uniform(0.5, 0.65)
    core = fade_edge(tinted_mat("heapcore", FLOOR_PHOTO, (0.62, 0.58, 0.54), 0.95, grey=0.5, stain=0.4, stain_scale=9),
                     R * 0.45, R * 0.95, 0.12)    # T107b (art lead): no hard oval: the core fades into the dust
    bone_heap(root, rng, nrng, R, H, 75, 28, rng.randint(9, 12), 30, core, dirty=True, out=0.3)


def ash_decal(seed):
    """A spent fire: a low heap of pale ash, greyer and finer at its rim, charred sticks half in it, a few cinders
    still glowing, sooty stones round it."""
    root = prop_root("ash", 0)
    rng = random.Random(seed)
    nrng = np.random.default_rng(seed)
    ash = fade_edge(tinted_mat("ash", FLOOR_PHOTO, (1.55, 1.52, 1.48), 0.95, grey=0.92, stain=0.55, stain_scale=14), 0.1, 0.4, 0.1)
    R = rng.uniform(0.3, 0.38)
    hgt = mound("ash", root, ash, nrng, R, rng.uniform(0.03, 0.045), 0.7)
    char = tinted_mat("char", "weathered_brown_planks", (0.09, 0.08, 0.075), 0.9, grey=0.5, stain=0.3, stain_scale=20)
    for k in range(rng.randint(5, 8)):
        r, a = R * 0.75 * math.sqrt(rng.random()), rng.uniform(0, math.tau)
        x, y = r * math.cos(a), r * math.sin(a)
        L, wd = rng.uniform(0.06, 0.2), rng.uniform(0.018, 0.035)
        basis = Matrix.Rotation(rng.uniform(0, math.tau), 3, "Z") @ Matrix.Rotation(rng.uniform(-0.25, 0.25), 3, "Y")
        rough_block("char%d" % k, Vector((x, y, hgt(x, y) + wd * 0.15)), (L, wd, wd * 0.8), char, root, basis=basis,
                    seed=seed * 10 + k, bevel=0.005, jit=0.004, cuts=4)
    glow = flat_mat("cinder", (0.06, 0.03, 0.02), 0.9, glow=(1.0, 0.32, 0.06))
    glow.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 3.0
    for k in range(rng.randint(4, 8)):
        r, a = R * 0.55 * math.sqrt(rng.random()), rng.uniform(0, math.tau)
        x, y = r * math.cos(a), r * math.sin(a)
        rough_block("cinder%d" % k, Vector((x, y, hgt(x, y) + 0.002)), (rng.uniform(0.008, 0.016),) * 2 + (0.006,),
                    glow, root, seed=seed * 20 + k, bevel=0.002, jit=0.002, cuts=1)
    soot = tinted_mat("soot", FLOOR_PHOTO, (0.42, 0.4, 0.38), 0.9, grey=0.6)
    for k in range(rng.randint(3, 6)):
        a = rng.uniform(0, math.tau)
        s = rng.uniform(0.04, 0.09)
        scan(rng.choice(("boulder_01", "rock_07")), (s * 1.3, s, s * 0.6), ((R + 0.02) * math.cos(a), (R + 0.02) * math.sin(a) * 0.9, 0),
             root, rng.uniform(0, 360), (rng.uniform(-8, 8), rng.uniform(-8, 8)), mat=soot, sink=s * 0.2)


def crack_decal(seed, glow=False):
    """A crack cut into the floor: a jagged opening (wide in the middle, thin at its ends, a branch) through a holdout
    floor into the dark, its lip broken: flakes of the floor lifted and tilted along it, grit and dust spilled.
    (T136 `glow`: the Cinder Galleries' seam, its depth molten, the flakes scorched.)"""
    root = prop_root("crack", 0)
    rng = random.Random(seed)
    segs = []

    def walk(p, ang, n, w0):
        for j in range(n):
            ang += rng.uniform(-0.55, 0.55)
            q = (p[0] + 0.04 * math.cos(ang), p[1] + 0.04 * math.sin(ang))
            segs.append((p, q, (w0 * math.sin(math.pi * (j + 0.5) / n) ** 0.7 + 0.002) * rng.uniform(0.6, 1.45)))   # T107b: worn, uneven
            p = q
        return p
    a = rng.uniform(0, math.pi)
    start = (-0.36 * math.cos(a), -0.3 * math.sin(a))
    walk(start, a, rng.randint(17, 21), rng.uniform(0.034, 0.048))   # T107b: wider (was 1.6-2.4 cm)
    for _ in range(rng.randint(0, 1)):
        p0, q0, _w = segs[rng.randint(5, len(segs) - 6)]
        walk(q0, a + rng.choice((-1, 1)) * rng.uniform(0.5, 0.9), rng.randint(4, 6), 0.016)

    def dist(x, y):
        best = (9.0, 0.0)
        for (ax, ay), (bx, by), wd in segs:
            dx, dy = bx - ax, by - ay
            t = max(0.0, min(1.0, ((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy)))
            d = math.hypot(x - ax - t * dx, y - ay - t * dy)
            if d - wd < best[0] - best[1]:
                best = (d, wd)
        return best
    hold = bpy.data.materials.new("holdout")
    hold.use_nodes = True
    nt = hold.node_tree
    for nd in list(nt.nodes):
        nt.nodes.remove(nd)
    nt.links.new(nt.nodes.new("ShaderNodeHoldout").outputs[0], nt.nodes.new("ShaderNodeOutputMaterial").inputs["Surface"])
    n, F = 150, 0.6
    V = [(-F + 2 * F * i / n, -F + 2 * F * j / n, 0.0005) for j in range(n + 1) for i in range(n + 1)]
    Fc = []
    for j in range(n):
        for i in range(n):
            d, wd = dist(-F + 2 * F * (i + 0.5) / n, -F + 2 * F * (j + 0.5) / n)
            if d > wd:
                Fc.append((j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i))
    o = mesh_obj("holdout", V, Fc, [(v[0], v[1]) for v in V], hold, root)
    o.visible_shadow = o.visible_diffuse = o.visible_glossy = o.visible_transmission = False
    deep = tinted_mat("deep", FLOOR_PHOTO, (0.2, 0.19, 0.18), 0.95)
    if glow:                                     # T136: molten far down, brightest along the seam's middle
        deep = flat_mat("seam", (0.05, 0.02, 0.01), 0.9, glow=(1.0, 0.36, 0.07))
        deep.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = (0.9, 0.2, 0.03, 1)
        deep.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 1.1
    E = F - 0.1                                  # (inside the holdout as the camera sees it: no strip at its edge)
    quad("deep", [(-E, -E, -0.04), (E, -E, -0.04), (E, E, -0.04), (-E, E, -0.04)], [(0, 0), (1, 0), (1, 1), (0, 1)], deep, root)
    flake = tinted_mat("flake", FLOOR_PHOTO, (0.3, 0.27, 0.25) if glow else (1.2, 1.17, 1.12), 0.9, grey=0.6, stain=0.3, stain_scale=30)
    lipdust = tinted_mat("lipdust", FLOOR_PHOTO, (0.5, 0.42, 0.38) if glow else (1.45, 1.4, 1.32), 0.95, grey=0.7, stain=0.3, stain_scale=30)
    for k in range(rng.randint(14, 20)):         # the broken lip
        (ax, ay), (bx, by), wd = segs[rng.randrange(len(segs))]
        side = rng.choice((-1, 1))
        nx, ny = -(by - ay), bx - ax
        ln = math.hypot(nx, ny)
        s = rng.uniform(0.025, 0.06)
        cx, cy = (ax + bx) / 2 + side * nx / ln * (wd + s * 0.5), (ay + by) / 2 + side * ny / ln * (wd + s * 0.5)
        scan(rng.choice(("boulder_01", "rock_07")), (s * 1.4, s, s * 0.35), (cx, cy, 0.0), root,
             math.degrees(math.atan2(by - ay, bx - ax)), (side * rng.uniform(8, 22), rng.uniform(-6, 6)), mat=flake, sink=s * 0.1)
    for k in range(rng.randint(50, 70)):         # grit and pale dust spilled along its lip (T107b: was 14-22)
        (ax, ay), (bx, by), wd = segs[rng.randrange(len(segs))]
        nx, ny = -(by - ay), bx - ax
        ln = math.hypot(nx, ny)
        off = rng.choice((-1, 1)) * (wd + abs(rng.gauss(0, 0.025)))
        s = rng.uniform(0.005, 0.016)
        scan(rng.choice(("boulder_01", "rock_07")), (s, s, s * 0.5), (ax + nx / ln * off, ay + ny / ln * off, 0.0), root,
             rng.uniform(0, 360), mat=lipdust if k % 3 else flake, sink=s * 0.25)


# ---- T136 (owner: "Clutter and set pieces"): each floor's clutter, placed by gen_dungeon.py by room kind. Lit from above
# ("light": "above": a soft light as the torches give; no sun underground), the solid props' shadow baked in ("bake"), as
# the dungeons draw no shadow layer. Kinds both dungeons share render once per theme, tinted to its stone ("tints").
STONE_SCANS = ("boulder_01", "rock_07")


def dungeon_stone(name="dstone", tint=(0.78, 0.72, 0.64)):
    return tinted_mat(name, "rock_wall_08", tint, 0.95, grey=0.55, stain=0.4, stain_scale=6)


def earth_patch(root, rng, nrng, R, tint=(0.62, 0.56, 0.48)):
    """The floor's dust heaped thin under a piece, fading out at R, so nothing sits on the floor like a sticker."""
    m = fade_edge(tinted_mat("earthpatch", FLOOR_PHOTO, tint, 0.95, grey=0.5, stain=0.35, stain_scale=9), R * 0.35, R, R * 0.2)
    return mound("earthpatch", root, m, nrng, R * 1.1, 0.012, 0.8)


def roots_decal(seed):
    """Roots come through the floor from the rock: two or three thick ones snaking and forking, half sunk in the earth,
    thinning to hair roots, dirt heaped along them; ~1.3 m long."""
    root = prop_root("roots", 0)
    rng, nrng = random.Random(seed * 13 + 1), np.random.default_rng(seed * 13 + 1)
    earth_patch(root, rng, nrng, 0.55)
    bark = tinted_mat("bark", "bark_brown_02", (0.36, 0.28, 0.21), 0.9, grey=0.15, stain=0.45, stain_scale=8)

    def grow(p, ang, length, r0, depth):
        pts, rad = [], []
        n = max(4, int(length / 0.035))
        for k in range(n + 1):
            f = k / n
            ang += rng.uniform(-0.28, 0.28)
            pts.append((p[0], p[1], r0 * (1 - 0.8 * f) * rng.uniform(0.05, 0.4)))
            rad.append(r0 * (1 - 0.85 * f) + 0.002)
            p = (p[0] + length / n * math.cos(ang), p[1] + length / n * math.sin(ang))
            if depth < 2 and k > 2 and rng.random() < 0.09:
                grow(p, ang + rng.choice((-1, 1)) * rng.uniform(0.5, 1.1), length * (1 - f) * rng.uniform(0.4, 0.7),
                     rad[-1] * 0.6, depth + 1)
        tube("root%d" % len(root.children), pts, rad, bark, root, sides=7, flat=0.8, floor=0.0, tex_m=0.12)
    a = rng.uniform(0, math.tau)
    for k in range(rng.randint(2, 3)):
        b = a + rng.uniform(-0.6, 0.6)
        grow((-0.6 * math.cos(b) + rng.uniform(-0.1, 0.1), -0.6 * math.sin(b) + rng.uniform(-0.1, 0.1)), b,
             rng.uniform(0.9, 1.3), rng.uniform(0.05, 0.08), 0)


def rubble_decal(seed):
    """Stone fallen from the roof and walls: a scatter of broken scans 5-20 cm, grit and a drift of dust, ~1 m round,
    low enough to walk over."""
    root = prop_root("rubble", 0)
    rng, nrng = random.Random(seed * 17 + 3), np.random.default_rng(seed * 17 + 3)
    earth_patch(root, rng, nrng, 0.5, (0.7, 0.66, 0.6))
    st = dungeon_stone()
    rubble(root, rng, 5 + seed % 3, 0.0, 0.3, (0.1, 0.2), mat=st)
    rubble(root, rng, 14, 0.1, 0.5, (0.03, 0.08), mat=st)
    rubble(root, rng, 30, 0.0, 0.55, (0.008, 0.02), mat=st)


def nest(seed):
    """A den's nest (T136): a ring of gathered sticks and dry grass ~1 m round round a trodden hollow, tufts of shed fur,
    gnawed bones and a skull dragged in; ~0.3 m high, a solid prop."""
    root = prop_root("nest", 0)
    rng, nrng = random.Random(seed * 19 + 5), np.random.default_rng(seed * 19 + 5)
    earth_patch(root, rng, nrng, 0.75)
    stick = tinted_mat("stick", "bark_brown_02", (0.5, 0.43, 0.36), 0.9, grey=0.4, stain=0.4)
    grass = hay_mat("nestgrass", 0.75)
    for k in range(70):
        a = rng.uniform(0, math.tau)
        r = rng.uniform(0.3, 0.5)
        z = rng.uniform(0.02, 0.24) * (1 - abs(r - 0.4) * 2)
        L = rng.uniform(0.25, 0.55)
        t = a + math.pi / 2 + rng.uniform(-0.6, 0.6)
        c = (r * math.cos(a), r * math.sin(a), z)
        p0 = (c[0] - L / 2 * math.cos(t), c[1] - L / 2 * math.sin(t), max(0.004, z + rng.uniform(-0.08, 0.08)))
        p1 = (c[0] + L / 2 * math.cos(t), c[1] + L / 2 * math.sin(t), max(0.004, z + rng.uniform(-0.08, 0.08)))
        rr = rng.uniform(0.005, 0.012)
        tube("stick%d" % k, [p0, c, p1], [rr, rr * 1.1, rr * 0.7], stick, root, sides=5, flat=1.0)
    lines = []
    for k in range(260):
        a = rng.uniform(0, math.tau)
        r = rng.uniform(0.12, 0.5)
        t = a + math.pi / 2 + rng.uniform(-0.9, 0.9)
        z = 0.01 + 0.16 * max(0.0, 1 - abs(r - 0.38) / 0.22) * rng.random()
        L = rng.uniform(0.12, 0.3)
        x, y = r * math.cos(a), r * math.sin(a)
        lines.append([(x, y, z), (x + L * math.cos(t), y + L * math.sin(t), z + rng.uniform(-0.03, 0.03))])
    straws("nestgrass", lines, grass, root, rng)
    fur = tinted_mat("fur", FLOOR_PHOTO, (0.5, 0.4, 0.3), 1.0, grey=0.85, stain=0.3)
    for k in range(5):
        a, r = rng.uniform(0, math.tau), rng.uniform(0.0, 0.3)
        rough_block("fur%d" % k, Vector((r * math.cos(a), r * math.sin(a), 0.012)), (rng.uniform(0.06, 0.12),) * 2 + (0.02,),
                    fur, root, seed=seed * 7 + k, bevel=0.01, jit=0.012, cuts=3)
    bm, dark = old_bone_mat(), flat_mat("socket", (0.02, 0.018, 0.016), 1.0)
    for k in range(rng.randint(4, 6)):
        a, r = rng.uniform(0, math.tau), rng.uniform(0.0, 0.34)
        long_bone(root, bm, rng, (r * math.cos(a), r * math.sin(a), 0.02), rng.uniform(0.18, 0.36), rng.uniform(0, math.tau), 0.01)
    for k in range(rng.randint(3, 5)):          # (no skull: draft 1's read as an egg in the nest)
        a, r = rng.uniform(0, math.tau), rng.uniform(0.25, 0.45)
        long_bone(root, bm, rng, (r * math.cos(a), r * math.sin(a), 0.08), rng.uniform(0.15, 0.3), a + math.pi / 2, 0.02)


def fallen(seed):
    """Stone come down across a run (T136): variant 1 a block of the wall itself, split and settled, chips round it;
    variant 2 a collapsed arch, its voussoirs tumbled in a heap, one still standing on its end; ~1.1 m, a solid prop."""
    root = prop_root("fallen", 0)
    rng, nrng = random.Random(seed * 23 + 9), np.random.default_rng(seed * 23 + 9)
    earth_patch(root, rng, nrng, 0.7, (0.7, 0.66, 0.6))
    st = dungeon_stone()
    if seed == 1:
        scan("rock_07", (0.95, 0.75, 0.55), (0.0, 0.05, 0.0), root, rng.uniform(0, 360), (rng.uniform(-10, 10), rng.uniform(-8, 8)), st, 0.08)
        scan("boulder_01", (0.5, 0.42, 0.34), (0.42, -0.25, 0.0), root, rng.uniform(0, 360), (12, -6), st, 0.05)
    else:
        for k in range(7):          # voussoirs: tapered blocks ~0.5 x 0.3 x 0.25 m lying every which way
            a, r = rng.uniform(0, math.tau), rng.uniform(0.0, 0.42)
            up = k == 0
            basis = (Matrix.Rotation(rng.uniform(0, math.tau), 3, "Z") @ Matrix.Rotation(
                rng.uniform(-0.5, 0.5) if not up else 1.35, 3, "Y") @ Matrix.Rotation(rng.uniform(-0.4, 0.4), 3, "X"))
            size = (rng.uniform(0.38, 0.52), rng.uniform(0.24, 0.32), rng.uniform(0.2, 0.28))
            z = (0.26 if up else size[2] * 0.4) + (0.12 if k > 3 and r < 0.25 else 0.0)
            rough_block("vous%d" % k, Vector((r * math.cos(a), r * math.sin(a), z)), size, st, root, basis=basis,
                        seed=seed * 50 + k, bevel=0.025, jit=0.012, cuts=3, taper=lambda f: 1.0 - 0.28 * f)
    rubble(root, rng, 12, 0.3, 0.65, (0.04, 0.12), mat=st)
    rubble(root, rng, 24, 0.2, 0.7, (0.01, 0.03), mat=st)


def grave_slab(seed):
    """A grave slab set in the Barrow Passage's floor (T136): a worn stone ~1.9 x 0.8 m along grid x (variant 2 along
    y), its arrises rounded off, an incised border nearly worn away, split across in the third; earth over its edges."""
    root = prop_root("slab", -45 if seed != 2 else 45)
    rng, nrng = random.Random(seed * 31 + 13), np.random.default_rng(seed * 31 + 13)
    earth = fade_edge(tinted_mat("slabearth", FLOOR_PHOTO, (0.55, 0.5, 0.44), 0.95, grey=0.5, stain=0.35), 0.6, 1.15, 0.12)
    mound("slabearth", root, earth, nrng, 1.15, 0.01, 0.7)
    st = tinted_mat("slabstone", "rock_wall_08", (0.62, 0.64, 0.6), 0.95, grey=0.6, stain=0.65, stain_scale=9,
                    bands=((0.03, 0.0, (0.55, 0.6, 0.46), "mul", 0.02),))
    L, W = rng.uniform(1.6, 1.95), rng.uniform(0.66, 0.86)
    moss = tinted_mat("moss", "forrest_ground_01", (0.42, 0.48, 0.3), 1.0, grey=0.4, stain=0.4)
    for k in range(rng.randint(5, 9)):          # (Weatherby, draft 1: moss, a sunken edge, a broken corner)
        rough_block("moss%d" % k, Vector((rng.uniform(-L / 2, L / 2) * 0.9, rng.choice((-1, 1)) * rng.uniform(0.2, 0.42) * W, 0.062)),
                    (rng.uniform(0.08, 0.3), rng.uniform(0.04, 0.12), 0.01), moss, root, seed=seed * 80 + k, bevel=0.004, jit=0.01, cuts=2)
    rough_block("corner", Vector((L / 2 + 0.06, W / 2 + 0.05, 0.02)), (0.16, 0.12, 0.06), st, root,
                basis=Matrix.Rotation(0.7, 3, "Z") @ Matrix.Rotation(0.3, 3, "X"), seed=seed * 9, bevel=0.01, jit=0.012, cuts=2)
    halves = [(-L / 4 - 0.01, L / 2 - 0.02), (L / 4 + 0.01, L / 2 - 0.02)] if seed == 3 else [(0.0, L)]
    for k, (cx, ln) in enumerate(halves):
        basis = (Matrix.Rotation(rng.uniform(-0.06, 0.06), 3, "Z") @ Matrix.Rotation(rng.uniform(-0.05, 0.05) + (0.06 if k else 0), 3, "Y")
                 @ Matrix.Rotation(rng.uniform(-0.06, 0.06), 3, "X"))
        rough_block("slab%d" % k, Vector((cx, 0.0, 0.0)), (ln - 0.12 * (k == 0 and seed != 3), W, 0.09), st, root, basis=basis, seed=seed * 5 + k,
                    bevel=0.03, jit=0.016, cuts=8)
    groove = flat_mat("groove", (0.05, 0.05, 0.045), 1.0)
    for sx, sy, lx, ly in ((0, W / 2 - 0.09, L - 0.22, 0.012), (0, -W / 2 + 0.09, L - 0.22, 0.012),
                           (L / 2 - 0.11, 0, 0.012, W - 0.18), (-L / 2 + 0.11, 0, 0.012, W - 0.18)):
        if rng.random() < 0.8:
            box("groove", (sx, sy, 0.058), (lx, ly, 0.004), groove, root)
    rubble(root, rng, 10, 0.4, 0.9, (0.02, 0.05), mat=st)


def lathe(name, prof, mat, root, at=(0, 0, 0), seg=20, cut=None, rng=None):
    """A turned pot from its profile [(r, z)] (outside up, then the inside down), `cut` z where its top is broken off."""
    V, F = [], []
    for k, (r, z) in enumerate(prof):
        for i in range(seg):
            a = i / seg * math.tau
            zz = z
            if cut is not None and z > cut:
                zz = cut + (z - cut) * 0.0 - 0.04 * max(0.0, math.sin(a * 3 + 1.0))
            V.append((at[0] + r * math.cos(a), at[1] + r * math.sin(a), at[2] + min(z, zz) if cut is not None else at[2] + z))
    for k in range(len(prof) - 1):
        for i in range(seg):
            a, b = k * seg + i, k * seg + (i + 1) % seg
            F.append((a, b, b + seg, a + seg))
    o = mesh_obj(name, V, F, [(i / len(V), v[2]) for i, v in enumerate(V)], mat, root)
    for p in o.data.polygons:
        p.use_smooth = True
    return o


def urns(seed):
    """Burial urns in a crypt (T136): two to three clay jars of 0.4-0.7 m, chipped and stained, one broken open with its
    sherds about it, a lid fallen; a solid prop."""
    root = prop_root("urns", 0)
    rng, nrng = random.Random(seed * 37 + 17), np.random.default_rng(seed * 37 + 17)
    earth_patch(root, rng, nrng, 0.6, (0.6, 0.58, 0.54))
    clay = tinted_mat("clay", "clay_plaster", (0.62, 0.48, 0.36), 0.92, grey=0.35, stain=0.55, stain_scale=6,
                      bands=((0.12, 0.0, (0.5, 0.48, 0.42), "mul", 0.05),))
    spots = [(-0.18, 0.1), (0.2, 0.08), (0.02, -0.22)][: 2 + (seed % 2)]
    for k, (x, y) in enumerate(spots):
        h = rng.uniform(0.42, 0.68) * (1.0 if k == 0 else 0.8)
        rb = h * rng.uniform(0.3, 0.38)
        prof = [(0.06, 0.0), (rb * 0.6, 0.01), (rb, h * 0.38), (rb * 0.92, h * 0.65), (rb * 0.45, h * 0.88), (rb * 0.42, h * 0.95),
                (rb * 0.5, h), (rb * 0.42, h * 0.99), (rb * 0.36, h * 0.92), (rb * 0.8, h * 0.62), (rb * 0.85, h * 0.38), (0.04, 0.03)]
        lathe("urn%d" % k, prof, clay, root, (x, y, 0.0), cut=h * rng.uniform(0.5, 0.7) if k == len(spots) - 1 else None)
    for k in range(9):
        a, r = rng.uniform(0, math.tau), rng.uniform(0.2, 0.55)
        rough_block("sherd%d" % k, Vector((r * math.cos(a), r * math.sin(a), 0.01)), (rng.uniform(0.04, 0.1), rng.uniform(0.03, 0.07), 0.012),
                    clay, root, seed=seed * 40 + k, bevel=0.003, jit=0.004, cuts=1)
    lathe("lid", [(0.0, 0.05), (0.1, 0.035), (0.13, 0.0), (0.0, 0.0)], clay, root, (0.32, -0.25, 0.0))


def coffin(seed, angle=-45):
    """A coffin in the Drowned Crypts (T136; reworked at T144 on Weatherby's "boxy" and the art check's flat 45-47%): six-
    sided and tapered, of old boards with dark gaps between them, sunk at a slant into the wet floor; one long side burst
    out, a board lying where it fell; the coped lid broken across, its foot half slid off and leaning on the side; in
    the dark inside a skull and long bones; nail heads rusted black, the lower boards stained where the water stood.
    Along grid x (angle -45) or y (45): a 2x1 or 1x2 structure."""
    root = prop_root("coffin", angle)
    rng, nrng = random.Random(seed * 41 + 19), np.random.default_rng(seed * 41 + 19)
    earth_patch(root, rng, nrng, 1.15, (0.5, 0.5, 0.48))
    wood = old_timber("coffinwood", (0.92, 0.79, 0.64), 0.34, 0.8, 0.9)   # (draft 1: flat 36-37%; Weatherby: "a dark box";
    inside = old_timber("coffininside", (0.5, 0.42, 0.33), 0.3, 0.9, 0.9)  # draft 4: still, so lighter, and its inside boards
    # rotted grey-brown, not black: the black floor was most of the box's flat share)
    pale = old_timber("coffinpale", (0.98, 0.9, 0.78), 0.45, 0.8, 0.5)     # the lid's boards, bleached and dry
    dark = flat_mat("coffindark", (0.022, 0.02, 0.018), 1.0)
    iron = flat_mat("coffiniron", (0.05, 0.036, 0.03), 0.7)
    body = bpy.data.objects.new("coffinbody", None)
    bpy.context.scene.collection.objects.link(body)
    body.parent = root
    body.location = (0.0, 0.0, -0.06)
    body.rotation_euler = (rng.uniform(-0.05, 0.05), rng.uniform(0.04, 0.07) * rng.choice((-1, 1)), 0.0)   # sunk at a slant
    L, Ws, Wf, Wh, H = 1.9, 0.64, 0.38, 0.44, 0.46
    plan = [(-L / 2, -Wh / 2), (-L / 2 + 0.45, -Ws / 2), (L / 2, -Wf / 2), (L / 2, Wf / 2), (-L / 2 + 0.45, Ws / 2), (-L / 2, Wh / 2)]
    burst = 1 if seed % 2 else 4
    for i in range(6):                         # three boards to a side, gaps between them, the burst side's boards gone
        (x0, y0), (x1, y1) = plan[i], plan[(i + 1) % 6]
        ln, ang = math.hypot(x1 - x0, y1 - y0), math.atan2(y1 - y0, x1 - x0)
        nx, ny = (y1 - y0) / ln, -(x1 - x0) / ln
        for k in range(3):
            if i == burst and k >= 1 and seed % 3 != 2 or i == burst and k == 2:   # (draft 4: the side broken open)
                continue
            push = 0.06 * (k == 1) if i == burst else 0.0
            warp = Matrix.Rotation(ang, 3, "Z") @ Matrix.Rotation(rng.uniform(-0.07, 0.07) + (0.35 if i == burst and k == 1 else 0), 3, "X") \
                @ Matrix.Rotation(rng.uniform(-0.03, 0.03), 3, "Y")
            hb = H / 3 - 0.018
            rough_block("side%d_%d" % (i, k), Vector(((x0 + x1) / 2 + nx * (push - 0.016), (y0 + y1) / 2 + ny * (push - 0.016),
                        H * (k + 0.5) / 3)), (ln + rng.uniform(-0.04, 0.02), 0.034, hb), wood if k < 2 else pale, body, basis=warp,
                        seed=seed * 100 + i * 3 + k, bevel=0.012, jit=0.014, cuts=6)
            for j in range(int(ln / 0.3)):     # nail heads along its top edge
                f = (j + 0.5) / int(ln / 0.3)
                box("nail", (x0 + (x1 - x0) * f + nx * 0.004, y0 + (y1 - y0) * f + ny * 0.004, H * (k + 1) / 3 - 0.03),
                    (0.018, 0.018, 0.018), iron, body)
    inner = [(x * 0.92, y * 0.88, 0.07) for x, y in plan]
    mesh_obj("coffinhole", inner, [tuple(range(6))[::-1]], [(v[0] * 2, v[1] * 2) for v in inner], inside, body)
    for k in range(4):                         # its floor's boards, rotted, gaps between them dark
        rough_block("floor%d" % k, Vector((0.0, (k - 1.5) * 0.12, 0.075)), (L * 0.84, 0.1, 0.012), inside, body,
                    seed=seed * 30 + k, bevel=0.004, jit=0.01, cuts=6)
    bone = tinted_mat("bone_coffin", "lambis_shell", (1.0, 0.93, 0.78), 0.8, grey=0.75, stain=0.45, stain_scale=22)
    skull(body, bone, dark, (0.05, rng.uniform(-0.06, 0.06), 0.08), rng.uniform(-0.6, 0.6), 0.0, rng.uniform(-0.8, 0.8))   # (draft 2:
    for k in range(8):                         # in the open half, so it shows) long bones lying along it, fallen together
        x = rng.uniform(0.1, 0.6)
        bone_between(body, bone, rng, (x - 0.22, rng.uniform(-0.15, 0.15), 0.09), (x + 0.22, rng.uniform(-0.15, 0.15), 0.1), 0.02)
    for half, (xa, xb) in enumerate(((-L / 2 + 0.03, -0.32), (-0.26, L / 2 - 0.03))):   # (draft 1: the inside shows)    # the coped lid, broken across
        lid = bpy.data.objects.new("lid%d" % half, None)
        bpy.context.scene.collection.objects.link(lid)
        lid.parent = body
        for side in (-1, 1):
            w = (Ws if half == 0 else (Ws + Wf) / 2) / 2
            rough_block("lid%d_%d" % (half, side), Vector(((xa + xb) / 2, side * w / 2, 0.0)), (xb - xa - rng.uniform(0, 0.06), w, 0.034),
                        pale, lid, basis=Matrix.Rotation(-side * 0.16, 3, "X") @ Matrix.Rotation(rng.uniform(-0.03, 0.03), 3, "Z"),
                        seed=seed * 200 + half * 2 + side, bevel=0.012, jit=0.012, cuts=6, taper=lambda f: 1.0)
        if half == 0:                          # (draft 3: "a lidded box": slid askew, off one side)
            lid.location = (-0.22, rng.choice((-1, 1)) * 0.24, H + 0.04)     # (draft 4: wider, the inside shows)
            lid.rotation_euler = (rng.uniform(-0.08, 0.08), 0.05, rng.uniform(0.4, 0.55) * rng.choice((-1, 1)))
        else:                                  # slid off, leaning on the side opposite the burst one
            sgn = -1 if burst == 1 else 1
            lid.location = (0.25, sgn * (Ws / 2 + 0.22), 0.24)
            lid.rotation_euler = (sgn * -1.05, 0.06, rng.uniform(-0.1, 0.1))
    fx, fy = plan[burst]                       # the burst board, lying where it fell
    rough_block("fallenboard", Vector((fx * 0.4 + 0.25, fy * 1.9, 0.03)), (0.95, H / 3 - 0.02, 0.032), wood, root,
                basis=Matrix.Rotation(rng.uniform(-0.3, 0.3), 3, "Z") @ Matrix.Rotation(1.5, 3, "X"), seed=seed * 77, bevel=0.01,
                jit=0.012, cuts=5)
    for k in range(6):
        rough_block("splint%d" % k, Vector((rng.uniform(-0.6, 0.7), fy * rng.uniform(1.3, 2.3), 0.01)),
                    (rng.uniform(0.1, 0.28), 0.025, 0.012), wood, root, basis=Matrix.Rotation(rng.uniform(0, 3), 3, "Z"),
                    seed=seed * 60 + k, bevel=0.002, jit=0.003, cuts=2)
    rubble(root, rng, 12, 0.6, 1.05, (0.02, 0.06), mat=dungeon_stone())


def bier(seed, angle=-45):
    """A broken bier (T136): a stone table ~1.9 x 0.8 m on two plinths, its slab cracked through, one half dropped to the
    floor at a slant; along grid x (angle -45) or y (45). A 2x1 or 1x2 structure."""
    root = prop_root("bier", angle)
    rng, nrng = random.Random(seed * 43 + 23), np.random.default_rng(seed * 43 + 23)
    earth_patch(root, rng, nrng, 1.1, (0.62, 0.6, 0.56))
    st = tinted_mat("bierstone", "rock_wall_08", (0.66, 0.68, 0.64), 0.95, grey=0.7, stain=0.5, stain_scale=5,
                    bands=((0.05, 0.0, (0.5, 0.56, 0.44), "mul", 0.03),))
    for k, x in enumerate((-0.6, 0.6)):
        rough_block("plinth%d" % k, Vector((x, 0.0, 0.26)), (0.34, 0.6, 0.52), st, root, seed=seed * 3 + k, bevel=0.03, jit=0.01, cuts=3)
    rough_block("half0", Vector((-0.45, 0.0, 0.58)), (0.98, 0.82, 0.12), st, root,
                basis=Matrix.Rotation(-0.06, 3, "Y") @ Matrix.Rotation(0.04, 3, "X"), seed=seed * 7, bevel=0.04, jit=0.022, cuts=6)
    moss = tinted_mat("moss", "forrest_ground_01", (0.42, 0.48, 0.3), 1.0, grey=0.4, stain=0.4)
    for k in range(7):                          # (Weatherby, draft 1: moss and chips on the bare slab)
        rough_block("moss%d" % k, Vector((rng.uniform(-0.85, -0.1), rng.uniform(-0.35, 0.35), 0.645 + rng.uniform(-0.01, 0.01))),
                    (rng.uniform(0.06, 0.22), rng.uniform(0.04, 0.1), 0.01), moss, root, seed=seed * 90 + k, bevel=0.004, jit=0.01, cuts=2)
    rough_block("chip", Vector((-0.92, 0.38, 0.03)), (0.18, 0.12, 0.07), st, root, basis=Matrix.Rotation(0.9, 3, "Z"),
                seed=seed * 11, bevel=0.01, jit=0.012, cuts=2)
    rough_block("half1", Vector((0.5, 0.04, 0.32)), (0.94, 0.8, 0.12), st, root,
                basis=Matrix.Rotation(0.5, 3, "Y") @ Matrix.Rotation(0.06, 3, "X"), seed=seed * 7 + 1, bevel=0.03, jit=0.01, cuts=5)
    rubble(root, rng, 16, 0.15, 0.9, (0.03, 0.09), mat=st)


def salt_decal(seed):
    """Salt crust where the Sunken Nave's water stood and went down (T136): a thin pale crust in a ragged patch ~1 m,
    crazed into plates, crystals heaped at its rim. T144 (the art check: flat 37% against 30%): the plates lifted and
    tilted, each its own shade, dark cracks between them and the wet floor showing through, crystals in clumps."""
    root = prop_root("salt", 0)
    rng, nrng = random.Random(seed * 47 + 29), np.random.default_rng(seed * 47 + 29)
    tint_salt = lambda m, k=0.62: (tint_mat(m, (k, k, k * 0.97)), m)[1]   # (Weatherby, draft 1: "bright white glowing blobs")
    earth_patch(root, rng, nrng, 0.72, (0.3, 0.32, 0.33))             # damp round it
    crust = tint_salt(fade_edge(salt_mat(), 0.12, 0.6, 0.3, scale=3.0), 0.5)
    mound("crust", root, crust, nrng, 0.65, 0.006, 0.9)
    shades = [tint_salt(salt_mat(), k) for k in (0.42, 0.55, 0.68)]
    crack = flat_mat("saltcrack", (0.05, 0.055, 0.058), 1.0)
    for k in range(rng.randint(11, 15)):       # the plates, lifted and tilted
        a, r = rng.uniform(0, math.tau), 0.5 * math.sqrt(rng.random())
        rough_block("plate%d" % k, Vector((r * math.cos(a), r * math.sin(a), 0.012)), (rng.uniform(0.13, 0.28), rng.uniform(0.1, 0.22), 0.012),
                    rng.choice(shades), root, basis=Matrix.Rotation(rng.uniform(0, 3), 3, "Z") @ Matrix.Rotation(rng.uniform(-0.12, 0.12), 3, "X")
                    @ Matrix.Rotation(rng.uniform(-0.12, 0.12), 3, "Y"), seed=seed * 50 + k, bevel=0.003, jit=0.004, cuts=2)
    for k in range(rng.randint(16, 22)):       # the cracks between them
        a, r = rng.uniform(0, math.tau), 0.5 * math.sqrt(rng.random())
        rough_block("crack%d" % k, Vector((r * math.cos(a), r * math.sin(a), 0.009)), (rng.uniform(0.12, 0.32), 0.008, 0.004), crack, root,
                    basis=Matrix.Rotation(rng.uniform(0, 3), 3, "Z"), seed=seed * 60 + k, bevel=0.0005, jit=0.002, cuts=2)
    sm = tint_salt(salt_mat(), 0.66)
    for c in range(rng.randint(5, 8)):         # crystals in clumps, more at the rim
        a, r = rng.uniform(0, math.tau), rng.uniform(0.25, 0.55)
        for k in range(rng.randint(6, 12)):
            s = rng.uniform(0.01, 0.035)
            rough_block("xtal%d_%d" % (c, k), Vector((r * math.cos(a) + rng.gauss(0, 0.04), r * math.sin(a) + rng.gauss(0, 0.04), s * 0.35)),
                        (s, s * rng.uniform(0.7, 1.2), s * 0.8), sm, root, basis=Matrix.Rotation(rng.uniform(0, 3), 3, "Z"),
                        seed=seed * 70 + c * 13 + k, bevel=0.001, jit=0.002, cuts=1)


# ---- T145: the landmark rooms' one-offs (gen_dungeon.py LM_PROPS, STRUCTS `A`) and the opened chest

def sub_root(name, root, at=(0, 0, 0), rot=(0, 0, 0)):
    """An empty under `root` at `at`, turned `rot` (radians), to build a part in its own frame."""
    o = prop_root(name, 0)
    o.parent = root
    o.location, o.rotation_euler = at, rot
    return o


def coffer_open():
    """T137's coffer (Saltmere's CC0 treasure_chest) opened: its lid thrown back on the hinge, the box dark and empty."""
    place("treasure_chest", yaw=25, fit=0.9)
    grp = bpy.data.objects["grp_treasure_chest"]
    part = lambda n: next(o for o in bpy.data.objects if o.name.startswith("treasure_chest_" + n))
    lid, body = part("lid"), part("bottom")
    pts = [lid.matrix_basis @ Vector(c) for c in lid.bound_box]
    hinge = Vector((0.0, max(p.y for p in pts) - 0.015, min(p.z for p in pts) + 0.01))
    lid.matrix_basis = Matrix.Translation(hinge) @ Matrix.Rotation(math.radians(-112), 4, "X") @ Matrix.Translation(-hinge) @ lid.matrix_basis
    bp = [body.matrix_basis @ Vector(c) for c in body.bound_box]
    lo = [min(p[i] for p in bp) for i in range(3)]
    hi = [max(p[i] for p in bp) for i in range(3)]
    box("hollow", ((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, hi[2] - 0.012), (hi[0] - lo[0] - 0.1, hi[1] - lo[1] - 0.08, 0.012),
        tinted_mat("inside", "weathered_brown_planks", (0.46, 0.36, 0.27), 0.9, stain=0.6, stain_scale=9), grp)   # (art check: flat)


def digtools(seed):
    """T145, the Upper Runs' abandoned dig: a spoil heap ~1.2 m round, a pick driven into it to the eye, a shovel leant
    on it, a stave bucket on its side and the stones picked out of the spoil: left mid-work."""
    root = prop_root("digtools", 0)
    rng, nrng = random.Random(seed * 53 + 31), np.random.default_rng(seed * 53 + 31)
    earth_patch(root, rng, nrng, 0.95, (0.9, 0.78, 0.62))
    spoil = tinted_mat("spoil", FLOOR_PHOTO, (1.0, 0.86, 0.68), 0.95, grey=0.4, stain=0.45, stain_scale=7)
    mound("spoil", root, spoil, nrng, 0.66, 0.62, 0.8)   # (Weatherby, draft 1: "too low and dark")
    wood = old_timber("haft", tint=(0.74, 0.62, 0.5), grey=0.2, stain=0.4, damp=0.15)
    iron = worn_iron("tooliron")
    eye, d = Vector((0.06, 0.02, 0.5)), Vector((0.22, -0.18, 0.95)).normalized()     # the pick, its haft out to the right
    beam("pickhaft", eye, eye + d * 1.0, 0.06, 0.055, wood, root, seed=seed * 3, bevel=0.008, jit=0.003)
    up = Vector((0, 0, 1))
    h = (up - d * up.dot(d)).normalized()
    beam("pickhead", eye - h * 0.34 - d * 0.03, eye + h * 0.3 - d * 0.03, 0.08, 0.07, iron, root, seed=seed * 3 + 1, bevel=0.012, jit=0.006, cuts=3)
    foot, top = Vector((-0.62, -0.36, 0.02)), Vector((-0.34, -0.1, 0.62))           # the shovel leant on the heap
    a = (top - foot).normalized()
    beam("blade", foot, foot + a * 0.36, 0.3, 0.02, iron, root, seed=seed * 5, bevel=0.004, jit=0.004, cuts=2)
    beam("shaft", foot + a * 0.34, top + a * 0.42, 0.055, 0.05, wood, root, seed=seed * 5 + 1, bevel=0.007, jit=0.003)
    g = top + a * 0.42
    beam("grip", g - Vector((0.1, 0.07, 0)), g + Vector((0.1, 0.07, 0)), 0.045, 0.045, wood, root, seed=seed * 5 + 2, bevel=0.006, jit=0.002)
    bk = sub_root("bucket", root, (0.52, -0.3, 0.17), (0, 0, 0))   # (stood up beside the heap)
    lathe("staves", [(0.17, -0.17), (0.2, 0.17), (0.185, 0.17), (0.156, -0.15), (0.0, -0.15)], wood, bk, seg=18)
    for k, z in enumerate((-0.1, 0.1)):
        r = 0.185 + 0.03 * (z + 0.17) / 0.34
        lathe("hoop%d" % k, [(r - 0.006, z - 0.022), (r, z - 0.016), (r, z + 0.016), (r - 0.006, z + 0.022)], iron, bk, seg=18)
    rubble(root, rng, 9, 0.5, 0.95, (0.05, 0.11), mat=dungeon_stone())
    rubble(root, rng, 18, 0.3, 0.9, (0.015, 0.035), mat=spoil)


def smelter(seed):
    """T145, the Cinder Galleries' smelter gone cold: a squat stack of fire-cracked stones in courses, ~1.3 m round and
    1.4 m high, its top broken, its arched mouth to the front black with soot, slag run out of it in a dark glassy
    tongue; a heap of slag beside it and tongs left leaning."""
    root = prop_root("smelter", 0)
    rng, nrng = random.Random(seed * 59 + 37), np.random.default_rng(seed * 59 + 37)
    earth_patch(root, rng, nrng, 1.15, (0.46, 0.4, 0.37))
    st = dungeon_stone("smstone", (1.05, 0.9, 0.76))
    burnt = dungeon_stone("smburnt", (0.5, 0.42, 0.37))
    soot = flat_mat("soot", (0.018, 0.015, 0.013), 1.0)
    slag = tinted_mat("slag", "rock_wall_08", (0.24, 0.21, 0.2), 0.62, grey=0.7, stain=0.4)
    lathe("throat", [(0.0, 0.02), (0.5, 0.02), (0.44, 0.7), (0.24, 1.3), (0.0, 1.3)], soot, root, seg=20)
    front = -math.pi / 2                        # -y faces the camera
    for k in range(7):
        r, n, z = 0.64 - 0.046 * k, 10 - k // 3, 0.1 + 0.2 * k
        off = rng.uniform(0, math.tau / n)
        for i in range(n):
            a = off + i * math.tau / n
            da = abs((a - front + math.pi) % math.tau - math.pi)
            if k <= 3 and da < 0.45:            # the mouth
                continue
            if k >= 5 and rng.random() < (0.3 if k == 5 else 0.55):     # its top fallen in
                continue
            mat = burnt if (k <= 3 and da < 0.95) or k == 6 or rng.random() < 0.2 else st
            rough_block("c%d_%d" % (k, i), Vector((r * math.cos(a), r * math.sin(a), z)), (math.tau * r / n * 0.96, 0.26, 0.19), mat, root,
                        basis=Matrix.Rotation(a + math.pi / 2, 3, "Z") @ Matrix.Rotation(rng.uniform(-0.06, 0.06), 3, "X"),
                        seed=seed * 100 + k * 12 + i, bevel=0.022, jit=0.014, cuts=2)
    rough_block("lintel", Vector((0.0, -0.5, 0.71)), (0.66, 0.3, 0.17), burnt, root, basis=Matrix.Rotation(0.05, 3, "Y"),
                seed=seed * 7, bevel=0.02, jit=0.01, cuts=3)
    ash = fade_edge(tinted_mat("smash", FLOOR_PHOTO, (0.34, 0.32, 0.31), 0.95, grey=0.8, stain=0.3), 0.15, 0.5, 0.1)
    mound("ash", sub_root("ashat", root, (0.0, -0.72, 0.0)), ash, nrng, 0.5, 0.05, 0.6)
    for k in range(9):                          # the slag's tongue out of the mouth
        rough_block("tongue%d" % k, Vector((rng.gauss(0, 0.1), -0.62 - k * 0.07, 0.025)), (rng.uniform(0.12, 0.26), rng.uniform(0.1, 0.2), 0.05),
                    slag, root, basis=Matrix.Rotation(rng.uniform(0, 3), 3, "Z"), seed=seed * 30 + k, bevel=0.02, jit=0.02, cuts=2)
    heap = sub_root("slagheap", root, (0.82, 0.3, 0.0))
    mound("slagmound", heap, slag, nrng, 0.42, 0.26, 0.9)
    rubble(heap, rng, 14, 0.15, 0.5, (0.04, 0.1), mat=slag)
    iron = worn_iron("tongs")
    for k, dx in enumerate((-0.04, 0.05)):     # the tongs, leant on its side
        beam("tong%d" % k, (-0.66 + dx, -0.5, 0.0), (-0.5 - dx, -0.36, 0.78), 0.022, 0.018, iron, root, seed=seed * 9 + k, bevel=0.004, jit=0.003)
    rubble(root, rng, 14, 0.7, 1.1, (0.04, 0.1), mat=st)


def bronze_wear(m):
    """T145 (Weatherby, draft 2: "one smooth, even tone"): a bell's bronze worn as it hung: dark streaks run down from its
    shoulder along its axis (object z: noise stretched along it) and fine pitting, both multiplied into the patina."""
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    src = b.inputs["Base Color"].links[0].from_socket
    co = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (16.0, 16.0, 1.3)
    nt.links.new(co.outputs["Object"], mp.inputs["Vector"])
    out = src
    for k, (vec, scale, p0, c0, p1, c1) in enumerate(((mp.outputs["Vector"], 2.5, 0.38, 0.3, 0.66, 1.2),
                                                      (co.outputs["Object"], 70.0, 0.52, 0.5, 0.6, 1.05))):
        n = nt.nodes.new("ShaderNodeTexNoise")
        n.inputs["Scale"].default_value, n.inputs["Detail"].default_value = scale, 6.0
        nt.links.new(vec, n.inputs["Vector"])
        r = nt.nodes.new("ShaderNodeValToRGB")
        r.color_ramp.elements[0].position, r.color_ramp.elements[1].position = p0, p1
        r.color_ramp.elements[0].color, r.color_ramp.elements[1].color = (c0, c0, c0, 1), (c1, c1 * 0.97, c1 * 0.92, 1)
        nt.links.new(n.outputs["Fac"], r.inputs["Fac"])
        mix = nt.nodes.new("ShaderNodeMix")
        mix.data_type, mix.blend_type = "RGBA", "MULTIPLY"
        mix.inputs[0].default_value = 1.0
        nt.links.new(out, mix.inputs[6])
        nt.links.new(r.outputs["Color"], mix.inputs[7])
        out = mix.outputs[2]
    nt.links.new(out, b.inputs["Base Color"])
    return m


def bell(seed):
    """T145, the Sunken Nave's fallen bell: a bronze bell ~1.1 m high, green with verdigris, come down through the floor
    and lying on its side in a crater of broken, tilted flags, its mouth toward the camera; its oak headstock beside it."""
    root = prop_root("bell", 0)
    rng, nrng = random.Random(seed * 61 + 41), np.random.default_rng(seed * 61 + 41)
    earth_patch(root, rng, nrng, 1.15, (0.4, 0.42, 0.42))
    soot = tinted_mat("pit", "rock_wall_08", (0.16, 0.17, 0.17), 0.95, grey=0.6, stain=0.6, stain_scale=8)   # (art check: flat)
    cyl("pit", (0.0, 0.0, 0.004), 0.72, 0.008, soot, root, verts=24)
    flag = tinted_mat("flag", "rock_wall_08", (0.56, 0.58, 0.58), 0.95, grey=0.65, stain=0.5, stain_scale=6)
    for k in range(10):                         # the floor broken round it, its flags tipped into the hole
        a = k * math.tau / 10 + rng.uniform(-0.2, 0.2)
        r = rng.uniform(0.66, 0.86)
        rough_block("flag%d" % k, Vector((r * math.cos(a), r * math.sin(a), 0.03)), (rng.uniform(0.3, 0.46), rng.uniform(0.28, 0.4), 0.08), flag, root,
                    basis=Matrix.Rotation(a, 3, "Z") @ Matrix.Rotation(rng.uniform(0.2, 0.45), 3, "Y"), seed=seed * 20 + k, bevel=0.015, jit=0.012, cuts=3)
    bronze = bronze_wear(patina_mat("bronze", (0.15, 0.09, 0.045), (0.075, 0.1, 0.085), rough=0.62, metal=0.5, scale=5.0))   # (Weatherby, draft 1: duller)
    H = 1.08
    prof = [(0.47, 0.0), (0.52, 0.0), (0.515, 0.05), (0.44, 0.16), (0.37, 0.34), (0.335, 0.56), (0.32, 0.76), (0.31, 0.88), (0.25, 0.96),
            (0.13, 1.0), (0.0, 1.01), (0.0, 0.95), (0.22, 0.91), (0.27, 0.78), (0.285, 0.56), (0.32, 0.36), (0.39, 0.18), (0.45, 0.05), (0.47, 0.0)]
    pose = sub_root("bellpose", root, (0.04, 0.02, 0.27), (0.0, math.radians(-100), math.radians(-25)))
    lathe("bell", [(r * H, (z - 0.5) * H) for r, z in prof], bronze, pose, seg=40)
    rough_block("canon", Vector((0.0, 0.0, 0.56 * H)), (0.16, 0.08, 0.14), bronze, pose, seed=seed * 3, bevel=0.03, jit=0.005, cuts=2)
    oak = old_timber("stock", tint=(0.5, 0.42, 0.36), grey=0.3, stain=0.5, damp=0.6)
    beam("stock", (-0.75, 0.62, 0.12), (0.5, 0.82, 0.22), 0.22, 0.24, oak, root, seed=seed * 7, bevel=0.03, jit=0.02, cuts=6)
    iron = worn_iron("strap")
    for k, t in enumerate((0.2, 0.75)):
        c = Vector((-0.75, 0.62, 0.12)).lerp(Vector((0.5, 0.82, 0.22)), t)
        beam("strap%d" % k, c - Vector((0.03, 0.005, 0)), c + Vector((0.03, 0.005, 0)), 0.25, 0.27, iron, root, seed=seed * 7 + k, bevel=0.004, jit=0.003)
    rubble(root, rng, 16, 0.6, 1.05, (0.04, 0.12), mat=flag)
    rubble(root, rng, 20, 0.5, 1.0, (0.015, 0.04), mat=salt_mat())
    silt = tinted_mat("silt", FLOOR_PHOTO, (0.5, 0.5, 0.48), 0.95, grey=0.6, stain=0.5)     # (Weatherby: crust at its rim)
    for k in range(14):
        a = k * math.tau / 14
        c = pose.matrix_basis @ Vector((0.53 * H * math.cos(a), 0.53 * H * math.sin(a), -0.47 * H))
        if c.z > 0.02 and rng.random() < 0.8:
            rough_block("silt%d" % k, c, (rng.uniform(0.06, 0.14), rng.uniform(0.04, 0.08), 0.025), silt, root,
                        basis=Matrix.Rotation(rng.uniform(0, 3), 3, "Z"), seed=seed * 70 + k, bevel=0.008, jit=0.008, cuts=2)


def altar(seed, angle=-45):
    """T145, the Sunken Nave's drowned altar: a block of pale stone ~1.5 x 0.8 m and 1 m high under an overhanging slab,
    a carved panel on its front, on a step; a tide line, salt crusted on its top, one iron candlestick standing and one
    fallen on the step. Along grid x (angle -45) or y (45): a 2x1 or 1x2 structure."""
    root = prop_root("altar", angle)
    rng, nrng = random.Random(seed * 67 + 43), np.random.default_rng(seed * 67 + 43)
    earth_patch(root, rng, nrng, 1.2, (0.42, 0.44, 0.44))
    st = tinted_mat("altarstone", "rock_wall_08", (1.2, 1.22, 1.15), 0.95, grey=0.7, stain=0.5, stain_scale=5,
                    bands=((0.42, 0.0, (0.52, 0.56, 0.52), "mul", 0.05),))
    rough_block("step", Vector((0.0, 0.0, 0.08)), (2.0, 1.14, 0.16), st, root, seed=seed * 3, bevel=0.05, jit=0.025, cuts=8)   # (Weatherby: not blocky)
    rough_block("body", Vector((0.0, 0.04, 0.58)), (1.4, 0.7, 0.84), st, root, seed=seed * 3 + 1, bevel=0.06, jit=0.022, cuts=8)
    for k, (cx, ln, tilt) in enumerate(((-0.46, 0.98, 0.03), (0.5, 0.86, -0.07))):     # the slab overhanging, split and sagged
        rough_block("mensa%d" % k, Vector((cx, -0.04, 1.06 - 0.02 * k)), (ln, 1.02, 0.13), st, root,
                    basis=Matrix.Rotation(tilt, 3, "Y") @ Matrix.Rotation(0.03, 3, "X"), seed=seed * 3 + 2 + k, bevel=0.045, jit=0.02, cuts=7)
    rough_block("panel", Vector((0.0, 0.04 - 0.35 - 0.02, 0.6)), (0.9, 0.05, 0.5), st, root, seed=seed * 3 + 9, bevel=0.02, jit=0.012, cuts=4)
    groove = flat_mat("groove", (0.05, 0.055, 0.055), 1.0)
    fy = 0.04 - 0.35 - 0.048                    # the raised panel's face (-y, toward the camera in both turns)
    for sx, sz, lx, lz in ((0, 0.82, 0.8, 0.02), (0, 0.38, 0.8, 0.02), (-0.4, 0.6, 0.02, 0.44), (0.4, 0.6, 0.02, 0.44)):
        box("panel", (sx, fy, sz), (lx, 0.01, lz), groove, root)
    for k in range(14):                         # a roundel cut in the panel, half worn away
        if rng.random() < 0.8:
            a = k * math.tau / 14
            box("ring%d" % k, (0.15 * math.cos(a), fy, 0.6 + 0.15 * math.sin(a)), (0.07, 0.01, 0.02), groove, root).rotation_euler = (0, -a + math.pi / 2, 0)
    salt = salt_mat()
    tint_mat(salt, (0.5, 0.5, 0.48))           # (draft 1: full white read as paper)
    for k in range(rng.randint(14, 20)):        # salt crusted where the water stood, in small crazed plates
        rough_block("crust%d" % k, Vector((rng.uniform(-0.8, 0.8), rng.uniform(-0.42, 0.34), 1.13)), (rng.uniform(0.08, 0.22), rng.uniform(0.06, 0.16), 0.01),
                    salt, root, basis=Matrix.Rotation(rng.uniform(0, 3), 3, "Z"), seed=seed * 40 + k, bevel=0.003, jit=0.004, cuts=2)
    iron = worn_iron("candle")
    stick = sub_root("stick", root, (0.62, 0.1, 1.08))
    cyl("foot", (0, 0, 0.02), 0.09, 0.04, iron, stick, verts=12)
    cyl("stem", (0, 0, 0.27), 0.025, 0.5, iron, stick, verts=8)
    cyl("pan", (0, 0, 0.52), 0.08, 0.025, iron, stick, verts=12)
    down = sub_root("fallenstick", root, (-0.62, -0.44, 0.19), (math.radians(90), 0, math.radians(32)))
    cyl("foot2", (0, 0, -0.23), 0.09, 0.04, iron, down, verts=12)
    cyl("stem2", (0, 0, 0.02), 0.025, 0.5, iron, down, verts=8)
    rough_block("chip", Vector((0.95, -0.66, 0.03)), (0.2, 0.14, 0.08), st, root, basis=Matrix.Rotation(0.6, 3, "Z"), seed=seed * 11, bevel=0.01, jit=0.012, cuts=2)
    rubble(root, rng, 12, 1.0, 1.3, (0.03, 0.08), mat=st)
    rubble(root, rng, 14, 0.9, 1.3, (0.015, 0.035), mat=salt)


def sconce(seed, yaw):
    """T146, the dungeons' torch sconce, forged iron at real size: a flat strap spiked to the stone (its ends split and
    curled), a square arm and a strut out to a cage of four bowed bars on a ring, a stave in it wrapped in pitch, charred
    at its head (the flame is the game's). Origin: the wall's face at the cage's foot; the wall is at +y, the arm
    reaches -y toward the floor. Its own flame's warm light from the head, the rest from above."""
    root = prop_root("sconce", yaw)
    root.scale = (2.0, 2.0, 2.0)        # owner, the target: "Bigger": a great bracket, the strap 0.72 m, the cage 0.38 m out
    rng = random.Random(seed * 37 + 11)
    # (Weatherby, draft 1: "a dark post with a flame": a lighter, pitted, rusted iron, edge-lit by its own flame)
    # (owner, draft 2: "Render with fixes": Weatherby's "lost behind the flame" on the Warrens' warm stone: a grey iron)
    iron = tinted_mat("siron", "weathered_brown_planks", (0.27, 0.25, 0.24), 0.45, stain=0.8, stain_scale=26.0)
    rust = tinted_mat("srust", "weathered_brown_planks", (0.36, 0.17, 0.08), 0.8, stain=0.75, stain_scale=30.0)
    wood = tinted_mat("stave", "weathered_brown_planks", (0.34, 0.25, 0.17), 0.85, stain=0.5, stain_scale=11.0)
    pitch = tinted_mat("pitch", "weathered_brown_planks", (0.045, 0.036, 0.03), 0.5, stain=0.4, stain_scale=16.0)
    char = ember_mat("char", 0.35)
    j = lambda a: rng.uniform(-a, a)
    tilt = j(0.025)                                                 # the strap hung a little out of true
    spar("strap", (-tilt, 0.008, -0.16), (tilt, 0.008, 0.22), 0.03, 0.026, iron, root, 4)
    spar("scale", (-tilt * 0.4, 0.0, -0.06), (tilt * 0.6, 0.0, 0.1), 0.026, 0.02, rust, root, 4)     # rust scaled off it
    for k, z in enumerate((0.21, -0.15)):                           # its ends split and curled back to the stone
        for sx in (-1, 1):
            spar("curl%d%d" % (k, sx), (sx * 0.012, 0.0, z), (sx * 0.034, -0.012, z + 0.03 * (1 if z > 0 else -1)), 0.007, 0.005, iron, root, 5)
        spar("spike%d" % k, (0.0, 0.0, z - 0.03 * (1 if z > 0 else -1)), (0.0, -0.022, z - 0.03 * (1 if z > 0 else -1)), 0.012, 0.004, rust, root, 4)
    cx, cy = j(0.004), -0.19
    spar("arm", (0.0, -0.008, 0.035), (cx * 0.5, cy * 0.5, 0.034), 0.013, 0.012, iron, root, 4)
    spar("arm2", (cx * 0.5, cy * 0.5, 0.034), (cx, cy + 0.035, 0.012), 0.012, 0.01, rust, root, 4)       # sagged at its end
    spar("strut", (0.0, -0.008, -0.12), (cx, cy + 0.03, -0.005), 0.009, 0.008, iron, root, 4)
    n = 10
    for k in range(n):                                              # the ring the bars stand on
        a0, a1 = k * math.tau / n, (k + 1) * math.tau / n
        spar("ring%d" % k, (cx + 0.04 * math.cos(a0), cy + 0.04 * math.sin(a0), 0.0), (cx + 0.04 * math.cos(a1), cy + 0.04 * math.sin(a1), 0.0),
             0.006, 0.006, rust if k % 3 == 0 else iron, root, 4)
    for k in range(4):                                              # four bars bowed out, their tips turned
        a = k * math.tau / 4 + math.pi / 4 + j(0.15)
        p0 = (cx + 0.04 * math.cos(a), cy + 0.04 * math.sin(a), 0.0)
        p1 = (cx + 0.068 * math.cos(a), cy + 0.068 * math.sin(a), 0.07)
        p2 = (cx + 0.06 * math.cos(a), cy + 0.06 * math.sin(a), 0.13 + j(0.01))
        spar("bar%da" % k, p0, p1, 0.008 + j(0.002), 0.007, rust if k == 2 else iron, root, 4)
        spar("bar%db" % k, p1, p2, 0.007, 0.004, iron, root, 4)
    lean = (j(0.01), j(0.01))
    spar("stave", (cx - lean[0], cy - lean[1], -0.1), (cx + lean[0], cy + lean[1], 0.11), 0.019, 0.022, wood, root, 8)
    spar("head", (cx + lean[0], cy + lean[1], 0.09), (cx + lean[0] * 1.5, cy + lean[1] * 1.5, 0.2), 0.034, 0.03, pitch, root, 10)
    spar("burnt", (cx + lean[0] * 1.5, cy + lean[1] * 1.5, 0.2), (cx + lean[0] * 1.6, cy + lean[1] * 1.6, 0.218), 0.03, 0.018, char, root, 10)
    li = bpy.data.lights.new("flame", "POINT")                       # its own flame lights the cage from above the head
    li.energy, li.color, li.shadow_soft_size = 30.0, (1.0, 0.66, 0.36), 0.04
    lo = bpy.data.objects.new("flame", li)
    lo.location = (cx, cy - 0.02, 0.3)          # (the root's scale applies)
    lo.parent = root
    bpy.context.scene.collection.objects.link(lo)


def grey_scene():
    """T145: the target panel's shape renders (RENDER_GREY=1, as render_rocks.py's): every surface one grey. T187: a tree's
    leaves left off, so its foot shows; what is cut out or fades away stays so."""
    for m in list(bpy.data.materials):
        nt = m.node_tree
        bsdf = nt.nodes.get("Principled BSDF") if nt else None
        if bsdf is None:
            continue
        for sock in ("Base Color", "Alpha") if "leaves" in m.name else ("Base Color",):
            for l in list(bsdf.inputs[sock].links):
                nt.links.remove(l)
        if "leaves" in m.name:
            bsdf.inputs["Alpha"].default_value = 0.0
        elif m.name != "dark":
            bsdf.inputs["Base Color"].default_value = (0.45, 0.45, 0.45, 1)


BUILDERS = {
    "bones": bones_decal, "ash": ash_decal, "crack": crack_decal, "bonepile": bonepile,      # T107, T107b
    "roots": roots_decal, "rubble": rubble_decal, "seam": lambda seed: crack_decal(seed, True), "nest": nest,      # T136
    "fallen": fallen, "slab": grave_slab, "coffer_open": coffer_open, "digtools": digtools,
    "smelter": smelter, "bell": bell, "sconce": sconce, "altar": altar, "urns": urns, "coffin": coffin, "bier": bier, "salt": salt_decal,
    "pebbles": lambda seed, n=9, spread=0.4, lo=0.04, hi=0.09: pebbles_decal(seed, n, spread, lo, hi), "shells": shells_decal, "wrack": wrack_decal,
    "shingle": shingle_decal,
   "lhstair": build_lh_stair, "lens": build_lens, "hatch": build_hatch,
            "menhir": build_menhir, "cairn": build_cairn, "barrow": build_barrow, "treefoot": tree_foot, "shrine": build_shrine,
            "tower": build_tower, "stall": build_stall, "well": build_well, "millstone": build_millstone, "lamppost": build_lamppost, "hearth": build_hearth, "shelf": build_shelf, "wallshelf": build_wallshelf, "table": build_table,
            "settle": build_bench_settle, "bed": build_bed, "chair": build_chair,
            "counter": build_counter, "rack": build_rack, "rug": build_rug, "piano": build_piano, "crop": build_crop,
            "woodpile": build_woodpile, "handcart": build_handcart, "hurdle": build_hurdle, "bench": build_bench,
            "pell": build_pell, "armsrack": build_armsrack, "trough": build_trough,      # T129b
            "rowboat": build_rowboat, "fishing_boat": build_fishing_boat,
            "haystack": build_haystack, "scarecrow": build_scarecrow, "ship": build_ship}


# ------------------------------------------------------------------ output

def load_data():
    """ANCHORS already in data/props.gd, so rendering a few kinds keeps the rest."""
    if not os.path.exists(DATA):
        return {}
    text = open(DATA).read()
    key = "const ANCHORS := "
    if key not in text:
        return {}
    return json.loads(text[text.index(key) + len(key):].strip())


def save_data(anchors):
    sx, sy = game_sun()
    with open(DATA, "w") as f:
        f.write("# Generated by tools/render_props3d.py: do not edit.\n")
        f.write("# SUN: screen offset of a shadow per pixel of height, matching the shadows\n")
        f.write("#   rendered into shadow_*.png (main.gd uses it for characters and walls).\n")
        f.write("# ANCHORS[\"<theme>/<sprite>\"] = [x, y]: the pixel of that sprite that sits on\n")
        f.write("#   the tile centre. Sprites listed here are 3D renders lit from one side:\n")
        f.write("#   never mirror them. Shadow sprites (shadow_*, bldshadow_*) have a third\n")
        f.write("#   value: the scale they are stored at (0.5 = half size, draw at 2x).\n")
        f.write("const SUN := Vector2(%.3f, %.3f)\n" % (sx, sy))
        f.write("const ANCHORS := " + json.dumps(dict(sorted(anchors.items())), separators=(",", ":")) + "\n")


def file_work(work, names):
    """T187: puts the sprites in `work` (all, or those whose name starts with one of `names`) and their anchors in the game."""
    anchors, n = load_data(), 0
    for f in sorted(os.listdir(work)):
        if not f.endswith(".json"):
            continue
        for key, a in json.load(open(os.path.join(work, f))).items():
            theme, name = key.split("/")
            if names and not name.startswith(tuple(names)):
                continue
            shutil.copyfile(os.path.join(work, theme + "__" + name + ".png"), os.path.join(ROOT, "tiles", theme, name + ".png"))
            anchors[key], n = a, n + 1
    save_data(anchors)
    print("filed", n, "sprites from", work)


def main():
    args = sys.argv[1:]
    opt = {}
    for flag in ("--sheet", "--work", "--file"):
        if flag in args:
            i = args.index(flag)
            opt[flag] = args[i + 1]
            del args[i:i + 2]
    sheet, work = opt.get("--sheet"), opt.get("--work")
    kinds = [a for a in args if not a.startswith("-")]
    if "--file" in opt:
        return file_work(opt["--file"], kinds)
    if any(":" in k for k in kinds) and not work:
        sys.exit("one variant of a kind (kind:n) needs --work <dir>, then --file <dir>")
    only = {}                              # kind -> the variants asked for (none: all)
    for k in kinds or list(SPRITES):
        kind, _, n = k.partition(":")
        only.setdefault(kind, []).extend([int(n)] if n else [])
    if work:
        os.makedirs(work, exist_ok=True)
    anchors = load_data()
    made = []
    with tempfile.TemporaryDirectory() as tmp:
        for kind, theme in [(k, t) for k in only for t in (SPRITES[k]["theme"] if isinstance(SPRITES[k]["theme"], tuple) else (SPRITES[k]["theme"],))]:
            spec = SPRITES[kind]               # (T136: a kind both dungeons share renders once per theme)
            typ = spec["type"]
            baked = typ in ("decal", "glow") or spec.get("bake")
            out_dir = os.path.join(ROOT, "tiles", theme)
            if not work:
                os.makedirs(out_dir, exist_ok=True)
            at = (lambda name: os.path.join(work, theme + "__" + name + ".png")) if work else (lambda name: os.path.join(out_dir, name + ".png"))
            canvas = spec.get("canvas", CANVAS)
            scale = spec.get("scale", 1.0)
            # drop this kind's old sprites: the number of variants may have changed
            for f in os.listdir(out_dir) if not work else ():
                stem = f[:-4]
                if f.endswith(".png") and stem.rsplit("_", 1)[0] in ("%s_%s" % (typ, kind), "shadow_%s" % kind):  # noqa: E501
                    os.remove(os.path.join(out_dir, f))
                    anchors.pop("%s/%s" % (theme, stem), None)
            for n, variant in enumerate(spec["variants"]):
                if only[kind] and n not in only[kind]:
                    continue
                try:
                    sc = new_scene(*canvas, scale=scale)
                    if spec.get("light") == "above":
                        overhead(sc)
                    build(variant)
                    if spec.get("tint"):
                        tint_scene(spec["tint"])
                    if spec.get("tints"):
                        tint_scene(spec["tints"][theme])
                    if os.environ.get("RENDER_GREY"):
                        grey_scene()
                    img, shadow = render_passes(sc, tmp, spec.get("samples", 32), soft=SOFT, half=spec.get("half", False))
                except RuntimeError as e:     # a model Blender's glTF importer can't read
                    print("failed:", kind, n, str(e).splitlines()[-1])
                    continue
                if scale != 1.0:
                    img, anchor, shadow, s_anchor = cut_scaled(img, shadow, canvas, scale)
                else:
                    img, anchor, shadow, s_anchor = cut(img, shadow, canvas, baked)
                if img is None:
                    print("empty render:", kind, n)
                    continue
                name = "%s_%s_%d" % (typ, kind, n)
                mine = {} if work else anchors
                if baked:
                    out = shadow_image(shadow, DECAL_SHADOW)
                    out.alpha_composite(img)
                    out.save(at(name), optimize=True)
                else:
                    img.save(at(name), optimize=True)
                    save_shadow(shadow, s_anchor, spec.get("shadow_res", 1.0), at("shadow_%s_%d" % (kind, n)),
                                mine, "%s/shadow_%s_%d" % (theme, kind, n))
                mine["%s/%s" % (theme, name)] = anchor
                made.append((name, img, anchor, shadow, s_anchor))
                print("wrote", theme, name, img.size, "anchor", anchor, flush=True)
                if work:
                    json.dump(mine, open(os.path.join(work, "%s__%s.json" % (theme, name)), "w"))
                else:
                    save_data(anchors)
    if not work:
        save_data(anchors)
    if sheet and made:
        contact_sheet(made, sheet)


def contact_sheet(made, path):
    """All sprites just rendered, on a ground-coloured strip with their shadows,
    ground points on one line: for checking sizes and grounding by eye."""
    pad = 10
    boxes = []      # per sprite: left, top, right, bottom of sprite+shadow relative to its ground point
    for _, im, a, shadow, sa in made:
        boxes.append((min(-a[0], -sa[0]), min(-a[1], -sa[1]),
                      max(im.width - a[0], shadow.shape[1] - sa[0]), max(im.height - a[1], shadow.shape[0] - sa[1])))
    up = max(-b[1] for b in boxes)
    down = max(b[3] for b in boxes)
    w = sum(b[2] - b[0] + pad for b in boxes) + pad
    out = Image.new("RGBA", (w, up + down + 2 * pad), (126, 112, 84, 255))
    x = pad
    for (_, im, a, shadow, sa), b in zip(made, boxes):
        gx, gy = x - b[0], pad + up
        out.alpha_composite(shadow_image(shadow, 0.5), (gx - sa[0], gy - sa[1]))
        out.alpha_composite(im, (gx - a[0], gy - a[1]))
        x += b[2] - b[0] + pad
    out.save(path)
    print("contact sheet:", path)


if __name__ == "__main__":
    main()
