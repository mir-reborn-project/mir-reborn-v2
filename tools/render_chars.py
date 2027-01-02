#!/usr/bin/env python3
"""Pre-renders 3D characters into sprite strips, the way old isometric MMOs did.

Uses the CC0 Quaternius "Universal Animation Library" mannequin and animations
(downloaded from OpenGameArt into tools/.cache/), dresses it per character
(clothing materials, hair, helmet, hat, sword), and renders every animation in
8 directions with an orthographic camera at the game's isometric angle.

Needs Blender as a Python module:  pip install bpy

    python3 tools/render_chars.py                 # all characters
    python3 tools/render_chars.py sentry farmer   # just these
    python3 tools/render_chars.py heroes          # a group (GROUPS): the 24 hero sets and 6 start-screen figures
    python3 tools/render_chars.py --test          # calibration sheet only

Output: tools/.cache/chars_raw/<name>/<Anim>_Body_<dir>.png (then run
tools/pack_sprites.py to make the game's sheets), one row of square frames per
strip, dir in 000..315 (degrees clockwise from screen-up). The feet are always
at pixel (frame/2, feet) of each frame; main.gd's SETS entry uses that. People
use 128 px frames; monsters use 256 px so their death falls stay in frame.
"""
import json
import math
import os
import sys
import tempfile
import urllib.request
import zipfile

import random

import bpy
import bmesh      # only once bpy is loaded
from mathutils import Euler, Matrix, Quaternion, Vector
from PIL import Image, ImageFilter
import flinch
import windup
import render_device

HERE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(HERE, ".cache")
OUT = os.environ.get("CHAR_OUT") or os.path.join(CACHE, "chars_raw")   # raw strips; tools/pack_sprites.py packs them into sprites/ (T138: CHAR_OUT for a draft)
UAL_URL = "https://opengameart.org/sites/default/files/universal_animation_librarystandard.zip"
UAL_GLB = os.path.join(CACHE, "ual", "Animation Library[Standard]", "Godot", "AnimationLibrary_Godot_Standard.glb")
# T41: a CC0 figure with its own rig and clips (Quaternius "LowPoly RPG Characters")
RPG_URL = "https://opengameart.org/sites/default/files/rpg_characters_-_nov_2020.zip"
RPG_DIR = os.path.join(CACHE, "rpg", "RPG Characters - Nov 2020")

# T52: Quaternius "Universal Base Characters" + "Modular Character Outfits - Fantasy" (CC0, itch.io downloads
# unpacked into tools/.cache/q_ubc and q_mco; see tiles/CREDITS.md; T114: fetched by fetch_quaternius, so a fresh
# clone, the Kaggle page among them, renders them). Unreal-style bone names: the mannequin's clips are retargeted.
Q_PACKS = {"q_ubc": ("https://quaternius.itch.io/universal-base-characters", "Universal Base Characters[Standard]"),
           "q_mco": ("https://quaternius.itch.io/modular-character-outfits-fantasy",
                     "Modular Character Outfits - Fantasy[Standard]")}
Q_UBC = os.path.join(CACHE, "q_ubc", Q_PACKS["q_ubc"][1])
Q_MCO = os.path.join(CACHE, "q_mco", Q_PACKS["q_mco"][1])
Q_OUTFIT = os.path.join(Q_MCO, "Exports", "glTF (Godot-Unreal)", "Outfits")
Q_HAIR = os.path.join(Q_UBC, "Hairstyles", "Rigged to Head Bone", "glTF (Godot -Unreal)")
Q_BODY = os.path.join(Q_UBC, "Base Characters", "Godot - UE", "Superhero_Male_FullBody.gltf")
Q_TEX = os.path.join(Q_MCO, "Textures")
Q_PARTS = os.path.join(Q_MCO, "Exports", "glTF (Godot-Unreal)", "Modular Parts")
# mannequin bone -> Quaternius bone (fingers stay at rest)
Q_BONES = {"DEF-hips": "pelvis", "DEF-spine.001": "spine_01", "DEF-spine.002": "spine_02", "DEF-spine.003": "spine_03",
           "DEF-neck": "neck_01", "DEF-head": "Head"}
for _s, _q in (("L", "l"), ("R", "r")):
    Q_BONES.update({"DEF-shoulder." + _s: "clavicle_" + _q, "DEF-upper_arm." + _s: "upperarm_" + _q,
                    "DEF-forearm." + _s: "lowerarm_" + _q, "DEF-hand." + _s: "hand_" + _q,
                    "DEF-thigh." + _s: "thigh_" + _q, "DEF-shin." + _s: "calf_" + _q,
                    "DEF-foot." + _s: "foot_" + _q, "DEF-toe." + _s: "ball_" + _q})

FRAME = 128            # px per frame
FEET = 110             # px from the top of a frame to the feet
CHAR_PX = 88           # on-screen height of the 1.83 m mannequin (matches the hero sprite)
ZOOM = [1.0]           # T77: the start screen's figures render at twice the size
ELEV = math.asin(64 / 96)   # camera pitch that squashes the ground like our 96x64 tiles
DIRS = [0, 45, 90, 135, 180, 225, 270, 315]

# game animation name -> (UAL action, take every n-th frame)
ANIMS_ARMED = {"Idle": ("Idle_Loop", 4), "Run": ("Jog_Fwd_Loop", 1), "Attack": ("Sword_Attack", 2), "Death": ("Death01", 2)}
ANIMS_CIVIL = {"Idle": ("Idle_Loop", 4), "Run": ("Walk_Loop", 2), "Attack": ("Interact", 3), "Death": ("Death01", 2)}

# Clothing per body region (region -> (rgb, roughness, metallic)). Regions come
# from which bone moves each part of the mesh.
SKIN = ((0.62, 0.45, 0.35), 0.6, 0.0)
LINEN = ((0.60, 0.54, 0.42), 0.95, 0.0)     # undyed linen
OCHRE = ((0.52, 0.35, 0.13), 0.9, 0.0)      # quilted tunic
BROWN = ((0.19, 0.12, 0.07), 0.8, 0.0)      # studded leather
HIDE = ((0.14, 0.05, 0.04), 0.7, 0.0)       # black-red hide
HERO_TEX = {"MI_Peasant": "Peasant/T_Peasant_BaseColor.png", "MI_Ranger": "Ranger/T_Ranger_3_BaseColor.png"}
CHARS = {
    "pianist": {
        # the Tarred Gull's pianist (owner request, 2026-11-20): Quaternius's Regular male seated
        # on a bench rendered with him; his "Idle" is the playing loop, facing the piano only
        "ue": {"outfit": "Male_Peasant", "tex": {"MI_Peasant": "Peasant/T_Peasant_BaseColor.png"},
               "hair": ["Hair_Long", "Hair_Beard"]},
        "mute": (0.8, 0.9),
        "anims": {"Idle": ("Sitting_Idle_Loop", 1)},
        "dirs": [315],
        "piano": True,
    },
    # the Tarred Gull's regulars and Marta behind the bar (owner request, 2026-11-20), one direction
    # each: two on bar stools and one standing at the bar (facing it), three at the tables
    "drinker_bar": {
        "ue": {"outfit": "Male_Peasant", "tex": {"MI_Peasant": "Peasant/T_Peasant_2_BaseColor.png"},
               "hair": "Hair_Buzzed", "hair_tint": (0.42, 0.28, 0.18)},
        "mute": (0.8, 0.9), "anims": {"Idle": ("Sitting_Idle_Loop", 1)}, "passes": 2, "dirs": [45],
        "stage": {"seat": 0.75, "rest": (0.5, 1.05), "lean": 0.08},
    },
    "drinker_bar2": {
        "ue": {"outfit": "Male_Ranger", "tex": {"MI_Ranger": "Ranger/T_Ranger_BaseColor.png"},
               "hair": ["Hair_SimpleParted", "Hair_Beard"], "hair_tint": (0.26, 0.22, 0.2)},
        "mute": (0.8, 0.9), "anims": {"Idle": ("Sitting_Talking_Loop", 1)}, "dirs": [45],
        "stage": {"seat": 0.75, "rest": (0.5, 1.05), "lean": 0.08},
    },
    "drinker_stand": {
        "ue": {"outfit": "Female_Peasant", "tex": {"MI_Peasant": "Peasant/T_Peasant_BaseColor.png"},
               "body": "female", "height": 1.7, "hair": "Hair_Buns", "hair_tint": (0.72, 0.36, 0.2)},
        "mute": (0.8, 0.9), "anims": {"Idle": ("Idle_Loop", 1)}, "dirs": [45],
        "stage": {"rest": (0.42, 1.05), "lean": 0.1},
    },
    "drinker_e": {
        "ue": {"outfit": "Male_Peasant", "tex": {"MI_Peasant": "Peasant/T_Peasant_BaseColor.png"},
               "hair": ["Hair_Long", "Hair_Beard"], "hair_tint": (0.5, 0.33, 0.2)},
        "mute": (0.8, 0.9), "anims": {"Idle": ("Sitting_Talking_Loop", 1)}, "dirs": [135],
        "stage": {"seat": 0.45, "rest": (0.48, 0.76), "lean": 0.06},
    },
    "drinker_w": {
        "ue": {"outfit": "Male_Ranger", "tex": {"MI_Ranger": "Ranger/T_Ranger_3_BaseColor.png"},
               "hair": "Hair_Buzzed", "hair_tint": (0.95, 0.8, 0.52)},
        "mute": (0.8, 0.9), "anims": {"Idle": ("Sitting_Idle_Loop", 1)}, "passes": 2, "dirs": [315],
        "stage": {"seat": 0.45, "rest": (0.48, 0.76), "lean": 0.06},
    },
    "drinker_w2": {
        "ue": {"outfit": "Female_Ranger", "tex": {"MI_Ranger": "Ranger/T_Ranger_BaseColor.png"},
               "body": "female", "height": 1.7, "hair": "Hair_Long", "hair_tint": (0.24, 0.2, 0.18)},
        "mute": (0.8, 0.9), "anims": {"Idle": ("Sitting_Talking_Loop", 1)}, "dirs": [315],
        "stage": {"seat": 0.45, "rest": (0.48, 0.76), "lean": 0.06},
    },
    "barkeep": {
        "ue": {"outfit": "Female_Peasant", "tex": {"MI_Peasant": "Peasant/T_Peasant_2_BaseColor.png"},
               "body": "female", "height": 1.7, "hair": "Hair_Buns", "hair_tint": (0.45, 0.3, 0.2)},
        "mute": (0.8, 0.9), "anims": {"Idle": ("Idle_Loop", 1)}, "dirs": [180],
        "stage": {"wipe": True},
    },
    # T79: the town's people are Quaternius figures too (the game tints some of them)
    "sentry": {      # the most armoured parts: Ranger coat, pauldron, boots; a helmet and a sword
        "frame": 144, "feet": 112,      # T184: at 128 the toes toward the camera were cut
        "ue": {"parts": [("Male_Ranger_Body", (0.4, 0.46, 0.62)), ("Male_Ranger_Arms", (0.55, 0.57, 0.62)),
                         ("Male_Ranger_Legs", (0.5, 0.45, 0.4)), ("Male_Ranger_Feet_Boots", (0.35, 0.3, 0.27)),
                         ("Male_Ranger_Acc_Pauldron", (0.62, 0.62, 0.66))],
               "tex": HERO_TEX, "hair": [], "gear": ["helmet"]},
        # T184: his "Run" is a walk too (the patrol, trade_road.gd), but a guard's: upright and even, the sword arm still
        # (the townsfolk's Walk_Loop was "a townsman's walk"; owner, Gate 17)
        "mute": (0.8, 0.9), "anims": {"Idle": ANIMS_ARMED["Idle"], "Run": ("Walk_Formal_Loop", 2), "Attack": ANIMS_ARMED["Attack"]},
        "weapon": "bronze",
    },
    "warden": {      # Warden Hale: older, a long coat over the sentry's armour, a grey beard
        "ue": {"parts": [("Male_Ranger_Body", (0.36, 0.38, 0.5)), ("Male_Ranger_Arms", (0.5, 0.5, 0.55)),
                         ("Male_Ranger_Legs", (0.42, 0.38, 0.34)), ("Male_Ranger_Feet_Boots", (0.3, 0.26, 0.23)),
                         ("Male_Ranger_Acc_Pauldron", (0.62, 0.62, 0.66))],
               "tex": HERO_TEX, "hair": ["Hair_SimpleParted", "Hair_Beard"], "hair_tint": (0.72, 0.72, 0.7),
               "gear": [("coat", (0.2, 0.22, 0.3))]},
        "mute": (0.8, 0.9), "anims": {"Idle": ANIMS_CIVIL["Idle"]},
    },
    "townsfolk": {   # plain working clothes, light and neutral: the game tints each townsperson
        "ue": {"outfit": "Male_Peasant", "tex": {"MI_Peasant": "Peasant/T_Peasant_BaseColor.png"},
               "hair": "Hair_SimpleParted", "hair_tint": (0.3, 0.22, 0.15)},
        "mute": (0.8, 0.9), "anims": {k: ANIMS_CIVIL[k] for k in ("Idle", "Run")},
    },
    "townsfolk_f": {
        "ue": {"outfit": "Female_Peasant", "tex": {"MI_Peasant": "Peasant/T_Peasant_BaseColor.png"},
               "body": "female", "height": 1.7, "hair": "Hair_Buns", "hair_tint": (0.35, 0.25, 0.17)},
        "mute": (0.8, 0.9), "anims": {k: ANIMS_CIVIL[k] for k in ("Idle", "Run")},
    },
    "gravedigger": {  # Tolvar: older, in a dirt-brown smock
        "ue": {"parts": [("Male_Peasant_Body", (0.5, 0.38, 0.26)), ("Male_Peasant_Arms", (0.5, 0.38, 0.26)),
                         ("Male_Peasant_Legs", (0.42, 0.34, 0.26)), ("Male_Peasant_Feet", (0.3, 0.24, 0.19))],
               "tex": HERO_TEX, "height": 1.72, "hair": ["Hair_SimpleParted", "Hair_Beard"], "hair_tint": (0.6, 0.6, 0.58)},
        "mute": (0.8, 0.9), "anims": {"Idle": ANIMS_CIVIL["Idle"]},
    },
    # ---- monsters (256 px frames, feet at 128,160)
    "drowned": {     # T80: a Quaternius man in the most ragged parts, skin and cloth in drowned greys and greens
        "frame": 256, "feet": 160,
        "ue": {"parts": [("Male_Peasant_Body", (0.36, 0.42, 0.42)), ("Male_Peasant_Arms", (0.4, 0.46, 0.42)),
                         ("Male_Peasant_Legs", (0.3, 0.36, 0.3)), ("Male_Peasant_Feet", (0.5, 0.58, 0.5))],
               "tex": HERO_TEX, "hair": "Hair_Long", "hair_tint": (0.2, 0.3, 0.14), "skin_tint": (0.62, 0.8, 0.62),
               "gear": ["sockets"]},
        "mute": (0.7, 0.85),
        # the UAL has no zombie clips: today's
        "anims": {"Idle": ("Idle_Loop", 4), "Run": ("Walk_Loop", 1), "Attack": ("windup", 1), "Death": ("Death01", 2),
                  "Hit": ("flinch", 1)},
    },
    "farmer": {
        "ue": {"outfit": "Male_Peasant", "tex": {"MI_Peasant": "Peasant/T_Peasant_2_BaseColor.png"},
               "hair": "Hair_Buzzed", "hair_tint": (0.4, 0.3, 0.2), "gear": ["strawhat"]},
        "mute": (0.8, 0.9), "anims": {k: ANIMS_CIVIL[k] for k in ("Idle", "Run")},
    },
    "merchant": {
        # Odric: a hooded man in a long oxblood coat with a pack and a purse; stands at his stall and
        # gestures (Interact, played as "Attack") when the hero comes to trade
        "ue": {"parts": [("Male_Ranger_Body", (0.8, 0.33, 0.27)), ("Male_Ranger_Arms", (0.7, 0.3, 0.25)),
                         ("Male_Ranger_Legs", (0.45, 0.25, 0.2)), ("Male_Ranger_Feet_Boots", (0.3, 0.22, 0.17)),
                         ("Male_Ranger_Head_Hood", (0.7, 0.28, 0.23))],
               "tex": HERO_TEX, "hair": [], "gear": ["pack", "purse"]},
        "mute": (0.8, 0.9), "anims": {"Idle": ANIMS_CIVIL["Idle"], "Attack": ANIMS_CIVIL["Attack"]},
    },
}
# T129b, T184: the traders on the road inland (T129a), the townsfolk's and the farmer's own figures under Odric's pack.
# Three men make up the pairs (trade_road.gd): the pedlar, the carrier in his straw hat, and one with his hat off, his
# coat in a second dye and a bigger load, who is the second of two pedlars and the carrier who walks alone. (The dye is
# rendered: a tint in the game strong enough to change the coat turned his face and hands sickly.)
TRADERS = {      # name: (figure, hair, coat and sleeves' dye, gear)
    "pedlar": ("townsfolk", "Hair_SimpleParted", (0.86, 0.56, 0.4), ["pack", "straps"]),               # faded russet
    "carrier": ("farmer", "Hair_Buzzed", (1.3, 1.24, 1.1), ["strawhat", "pack", "straps"]),            # undyed grey wool
    "carrier_load": ("townsfolk", "Hair_Buzzed", (0.5, 0.62, 0.76), [("pack", True), "straps"])}       # dull indigo
for _n, (_of, _hair, _dye, _gear) in TRADERS.items():
    CHARS[_n] = dict(CHARS[_of], ue=dict(CHARS[_of]["ue"], hair=_hair, gear=_gear, parts=[
        ("Male_Peasant_Body", _dye), ("Male_Peasant_Arms", _dye), ("Male_Peasant_Legs", (0.62, 0.56, 0.5)),
        ("Male_Peasant_Feet", (0.5, 0.42, 0.36))]),
        # 10 frames of standing, not 15 (main.gd plays them at "idle_fps"): the web build's 2 MB for the four sets
        frame=144, feet=112, anims={"Idle": ("Idle_Loop", 6), "Run": ANIMS_CIVIL["Run"]})


# ---- T75: the hero's looks, made in code. One set per class, gender and armour look:
# hero_<class>_<g>_<look>. A class gives hair, legs, feet and its dyes; a look gives the torso and
# arms (parts of the Peasant or Ranger outfit, dyed). T76 adds the other two classes' entries.
ANIMS_HERO = {"Idle": ("Idle_Loop", 4), "Run": ("Jog_Fwd_Loop", 1), "Attack": ("swing", 1),     # "swing": tools/swing.py (2026-12-25)
              "Cast": ("Spell_Simple_Shoot", 2), "Hit": ("recoil", 1),     # "recoil": tools/recoil.py (T195)
              "Death": ("Death01", 2)}
HERO_ARMOUR = {      # look -> outfit its torso and arms come from, and the dye (None: the class's bare dye)
    "bare": {"kind": "Peasant", "tint": None},
    "padded": {"kind": "Peasant", "tint": (0.62, 0.55, 0.4)},      # quilted, T114: a duller dye (the ochre was a loud mustard)
    "leather": {"kind": "Ranger", "tint": (0.85, 0.62, 0.45), "extra": ["pauldron"]},                           # the most leathered torso
    "ember": {"kind": "Ranger", "tint": (1.7, 0.82, 0.46)},                             # T114 draft 3: a lighter red-brown hide that reads (was near black)
}
HERO_CLASSES = {
    "sellsword": {      # a blade for hire: cropped hair (the woman's tied back), soldier's trousers, boots
        "bare": (0.64, 0.41, 0.35),                      # a faded red shirt and jerkin (T114 full set: was (0.95, 0.52, 0.46), a flat saturated block)
        "legs": (0.62, 0.64, 0.7), "feet": (0.55, 0.38, 0.26),   # iron grey, worn brown leather
        "m": {"hair": "Hair_Buzzed", "hair_tint": (0.2, 0.15, 0.11)},
        "f": {"hair": "Hair_Buns", "hair_tint": (0.3, 0.2, 0.13)},
    },
    "ashcaller": {      # who calls fire: a hood, a long coat (the Ranger torso), soot and ash
        "bare": (0.5, 0.48, 0.46),                       # an ash grey shirt and jerkin
        "legs": (0.42, 0.4, 0.4), "feet": (0.26, 0.21, 0.18),    # soot black
        "hood": (0.3, 0.25, 0.23),
        "m": {"hair": []},
        "f": {"hair": []},
    },
    "saltbinder": {     # a salt mystic of the coast: a long coat (the Ranger torso), bleached salt-white and sea grey-green
        "bare": (0.66, 0.68, 0.64),                      # a salt-white shirt and coat (T114 full set: was (0.84, 0.86, 0.82), too clean for the wear to show)
        "legs": (0.32, 0.44, 0.4), "feet": (0.2, 0.28, 0.26),    # sea grey-green
        "m": {"hair": ["Hair_SimpleParted", "Hair_Beard"], "hair_tint": (0.7, 0.7, 0.68)},   # older, grey and bearded
        "f": {"hair": "Hair_Long", "hair_tint": (0.55, 0.53, 0.5)},                           # long hair streaked grey
    },
}


def hero_spec(cls, g, look):
    c, a = HERO_CLASSES[cls], HERO_ARMOUR[look]
    G = "Male" if g == "m" else "Female"
    tint = a["tint"] or c["bare"]
    parts = [(G + "_%s_Body" % a["kind"], tint), (G + "_%s_Arms" % ("Ranger" if a["kind"] == "Peasant" else a["kind"]), tint),   # T150a: the pack's Peasant arms are short sleeves now: long sleeves
             (G + "_Ranger_Legs", c["legs"]), (G + "_Ranger_Feet" + ("_Boots" if g == "m" else ""), c["feet"])]
    for x in a.get("extra", []):
        parts.append((G + "_Ranger_Acc_Pauldron" + ("" if g == "m" else "s"), tint))
    if c.get("hood"):
        parts.append((G + "_Ranger_Head_Hood", c["hood"]))
    if g == "f":    # the woman's Peasant rig rests in another pose than her Ranger legs: the rig comes from the legs
        parts = parts[2:] + parts[:2]
    ue = {"parts": parts, "tex": HERO_TEX, "wear": True, **c[g]}
    ue["newer"] = cls == "sellsword" and (g == "m" or look in ("leather", "ember"))      # see setup_ue's graft
    if g == "f":
        ue.update(body="female", height=1.7)
    return {"ue": ue, "mute": (0.8, 0.9), "anims": ANIMS_HERO}


for _c in HERO_CLASSES:
    for _g in "mf":
        for _l in HERO_ARMOUR:
            CHARS["hero_%s_%s_%s" % (_c, _g, _l)] = hero_spec(_c, _g, _l)

# T77: weapon overlays on the new bodies: the weapon alone, the bare Sellsword of that gender a holdout.
for _g in "mf":
    for _w in ("rusty", "bronze", "sabre", "fang", "hatchet", "cutlass", "bell", "charred_rod", "marsh_hook", "barrow", "candle", "tidebone", "keeper"):
        CHARS["hero_w_%s_%s" % (_g, _w)] = dict(hero_spec("sellsword", _g, "bare"), holdout=True, weapon=_w)
        CHARS["hero_w_%s_%s" % (_g, _w)]["ue"]["newer"] = "all"
# T219: helmets the same way (tools/helmets.py), a set for each head they fit: a man's, a woman's, and each in the Ashcaller's cowl.
# The body that cuts them is bald: a helmet covers the hair, of whatever class, and only the cowl's folds lie over it.
# Iron and bronze have nothing to reflect under the field's one sun and came out near black: each look's (lift of its darks, colour).
HELM_LOOKS = {"cap": (1.45, 0.8), "watch": (1.8, 1.2), "brush": (1.7, 1.05), "shell": (1.75, 1.0)}
for _g in "mf":
    for _h in ("", "h"):
        for _w in HELM_LOOKS:
            _s = hero_spec("ashcaller" if _h else "sellsword", _g, "bare")
            CHARS["hero_h_%s%s_%s" % (_g, _h, _w)] = dict(_s, holdout=True, helm=(_w, _g + _h), lift=HELM_LOOKS[_w])
# T77: the start screen's figures: the class's bare look with its weapon, Idle facing 180, twice the size.
FIGURE_WEAPON = {"sellsword": "sabre", "ashcaller": None, "saltbinder": "fang"}   # data/classes.gd
for _c in HERO_CLASSES:
    for _g in "mf":
        CHARS["figure_%s_%s" % (_c, _g)] = dict(hero_spec(_c, _g, "bare"), frame=256, feet=220, zoom=2.0, dirs=[180],
                                                weapon=FIGURE_WEAPON[_c], anims={"Idle": ANIMS_HERO["Idle"]})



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


def from_release(name, dest, repo="mir-reborn-project/mir-reborn-v2"):
    """A file the owner attached to one of the repository's releases (a draft's too, so through `gh`); GitHub turns the spaces and brackets
    of its name into dots."""
    import json
    import re
    import subprocess
    dots = lambda n: re.sub(r"[^A-Za-z0-9]+", ".", n)
    rows = json.loads(subprocess.run(["gh", "api", "repos/%s/releases?per_page=100" % repo], check=True, capture_output=True, timeout=60).stdout)
    ids = [a["id"] for r in rows for a in r["assets"] if dots(a["name"]) == dots(name)]
    if not ids:
        raise RuntimeError("no release of %s holds %s" % (repo, name))
    with open(dest + ".part", "wb") as f:
        subprocess.run(["gh", "api", "-H", "Accept: application/octet-stream", "repos/%s/releases/assets/%d" % (repo, ids[0])], check=True, stdout=f, timeout=600)
    os.replace(dest + ".part", dest)


def fetch_quaternius():
    """T114: downloads and unpacks the two itch.io packs the first time (tools/itch.py)."""
    from itch import download
    for d, (page, name) in Q_PACKS.items():
        if os.path.isdir(os.path.join(CACHE, d, name)):
            continue
        z = os.path.join(CACHE, d + ".zip")
        try:
            download(page, name + ".zip", z)
        except Exception as e:      # since 2026-12-28 itch.io asks every visitor to prove a browser: the owner's copies on this repository
            print("itch.io: %s; the repository's own copy instead" % e, flush=True)
            from_release(name + ".zip", z)
        with zipfile.ZipFile(z) as zf:
            zf.extractall(os.path.join(CACHE, d))
        os.remove(z)


def fetch_model(spec):
    """Downloads and unpacks a CC0 model pack ("model_zip") the first time."""
    if os.path.exists(spec["model"]):
        return
    os.makedirs(CACHE, exist_ok=True)
    z = os.path.join(CACHE, "model.zip")
    req = urllib.request.Request(spec["model_zip"], headers={"User-Agent": "game-asset-fetch/1.0"})
    with urllib.request.urlopen(req, timeout=300) as r, open(z, "wb") as f:
        f.write(r.read())
    with zipfile.ZipFile(z) as zf:
        zf.extractall(spec["unpack_to"])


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


# ---- T113: photographed materials (CC0 Poly Haven), box-projected in the object's own coordinates, so they ride the rig

def photo_image(asset):
    from polyhaven import photo
    photo(asset)                                    # downloaded once into tools/.cache
    return bpy.data.images.load(os.path.join(CACHE, "%s_diff_1k.jpg" % asset), check_existing=True)


def photo_mat(name, asset, scale=4.0, hsv=(0.5, 1.0, 1.0), rough=0.8, metal=0.0, bump=0.3):
    """A material on a photo, graded through Hue/Saturation/Value, its luminance a bump."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    tc, mp = nt.nodes.new("ShaderNodeTexCoord"), nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (scale,) * 3
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    img = nt.nodes.new("ShaderNodeTexImage")
    img.image = photo_image(asset)
    img.projection, img.projection_blend = "BOX", 0.35
    nt.links.new(mp.outputs["Vector"], img.inputs["Vector"])
    hsvn = nt.nodes.new("ShaderNodeHueSaturation")
    for k, v in zip(("Hue", "Saturation", "Value"), hsv):
        hsvn.inputs[k].default_value = v
    nt.links.new(img.outputs["Color"], hsvn.inputs["Color"])
    nt.links.new(hsvn.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = bump
    nt.links.new(img.outputs["Color"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def _lin(c):
    return (*[x ** 2.2 for x in c], 1)


def bronze_mat():
    """T113: cast bronze, dull and patinated: brown-gold metal under a grey-green patina in patches (noise), which
    the edges (the blade's "edge" attribute, 1 at its edges) have worn back to brighter metal."""
    m = bpy.data.materials.new("bronze")
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    edge = nt.nodes.new("ShaderNodeAttribute")
    edge.attribute_name = "edge"
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value, nz.inputs["Detail"].default_value = 45.0, 6.0
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    pat = nt.nodes.new("ShaderNodeMapRange")
    pat.inputs["From Min"].default_value, pat.inputs["From Max"].default_value = 0.4, 0.62
    nt.links.new(nz.outputs["Fac"], pat.inputs["Value"])
    keep = nt.nodes.new("ShaderNodeMath")              # patina, less where the edge is worn
    keep.operation, keep.use_clamp = "SUBTRACT", True
    nt.links.new(pat.outputs["Result"], keep.inputs[0])
    nt.links.new(edge.outputs["Fac"], keep.inputs[1])
    worn = nt.nodes.new("ShaderNodeMix")
    worn.data_type = "RGBA"
    worn.inputs["A"].default_value, worn.inputs["B"].default_value = _lin((0.40, 0.29, 0.17)), _lin((0.6, 0.46, 0.29))
    nt.links.new(edge.outputs["Fac"], worn.inputs["Factor"])
    col = nt.nodes.new("ShaderNodeMix")
    col.data_type = "RGBA"
    col.inputs["B"].default_value = _lin((0.31, 0.35, 0.29))
    nt.links.new(worn.outputs["Result"], col.inputs["A"])
    nt.links.new(keep.outputs["Value"], col.inputs["Factor"])
    nt.links.new(col.outputs["Result"], bsdf.inputs["Base Color"])
    for socket, lo, hi in (("Metallic", 0.85, 0.1), ("Roughness", 0.5, 0.85)):
        mr = nt.nodes.new("ShaderNodeMapRange")
        mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = lo, hi
        nt.links.new(keep.outputs["Value"], mr.inputs["Value"])
        nt.links.new(mr.outputs["Result"], bsdf.inputs[socket])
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


def setup_render(frame, feet):
    """Render settings, world, the isometric orthographic camera and the sun, in the current scene."""
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    render_device.use(sc)              # the CPU; every GPU when RENDER_GPU is set (tools/kaggle_render.py)
    sc.cycles.samples = render_device.samples(16)      # 8 for a draft (RENDER_DRAFT=1)
    sc.cycles.use_denoising = True
    sc.render.film_transparent = True
    sc.render.resolution_x = sc.render.resolution_y = frame
    sc.render.resolution_percentage = 100      # T113b: fox.blend's own 50% drew the fox at half size in the frame's corner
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
    px_per_m = ZOOM[0] * CHAR_PX / (1.83 * math.cos(ELEV))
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
    return sc


def setup_scene(frame=FRAME, feet=FEET, model=None, ue=False):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    if model:
        bpy.ops.import_scene.fbx(filepath=model)
    else:
        bpy.ops.import_scene.gltf(filepath=UAL_GLB)
    for o in list(bpy.data.objects):
        if o.name.startswith("Icosphere"):
            bpy.data.objects.remove(o)
    sc = setup_render(frame, feet)
    if ue:      # the mannequin supplies the clips; hide it from the render
        rig = bpy.data.objects["Rig"]
        rig.rotation_mode = "XYZ"
        for o in rig.children_recursive:
            o.hide_render = True
        return sc, rig, None
    if model:   # a whole model: its armature and all its meshes
        rig = next(o for o in bpy.data.objects if o.type == "ARMATURE")
        rig.rotation_mode = "XYZ"
        return rig, [o for o in bpy.data.objects if o.type == "MESH"]
    rig = bpy.data.objects["Rig"]
    rig.rotation_mode = "XYZ"   # glTF imports use quaternions; we turn the rig with Euler Z
    return rig, bpy.data.objects["Mannequin"]


def setup_ue(spec):
    """T52: a Quaternius outfit on the Regular male rig, with the head, hands and hair of the base
    character; returns (target rig, its meshes, the mannequin rig that supplies the clips)."""
    u = spec["ue"]
    sc, src, _ = setup_scene(spec.get("frame", FRAME), spec.get("feet", FEET), ue=True)
    sc.render.use_persistent_data = True      # T184: the scene stays loaded between frames: 0.4 s a frame, not 1.2, the same pixels
    before = set(bpy.data.objects)
    parts = u.get("parts")      # T75: parts of several outfits, each (file, tint or None)
    bpy.ops.import_scene.gltf(filepath=os.path.join(Q_PARTS, parts[0][0] + ".gltf") if parts
                              else os.path.join(Q_OUTFIT, u["outfit"] + ".gltf"))
    new = set(bpy.data.objects) - before
    trg = next(o for o in new if o.type == "ARMATURE")
    trg.rotation_mode = "XYZ"
    meshes = [o for o in new if o.type == "MESH"]
    tex_cache = {}
    ptint = {}          # material name -> tint of the part that uses it
    if parts:
        for o in meshes:
            for sl in o.material_slots:
                ptint[sl.material.name] = parts[0][1]

    def graft(path, keep=None):
        """Bring another glTF's meshes onto the target rig (they share its bone names)."""
        b4 = set(bpy.data.objects)
        # The pack's newer export dropped a few parts (Female_Ranger_Feet): its Legacy folder keeps them. T150a: the newer
        # Peasant arms stop at the elbow, the Legacy ones have forearms, and from there on every part was Legacy's. Six of
        # the Sellsword's looks were drawn before that ("newer"), and a clip drawn anew must match them (tools/hero_match.py).
        # The weapons' sheets: the newer export's Peasant too ("all").
        if not os.path.exists(path) or not u.get("newer") or ("Peasant" in os.path.basename(path) and u["newer"] != "all"):
            path = path.replace(os.sep + "Exports" + os.sep, os.sep + "Legacy" + os.sep + "Exports" + os.sep)
        bpy.ops.import_scene.gltf(filepath=path)
        added = list(set(bpy.data.objects) - b4)
        out = []
        own = next((o for o in added if o.type == "ARMATURE"), None)
        for o in added:
            if o.type != "MESH" or o.name.startswith(("Icosphere", "Sphere")):
                continue
            if u.get("fit") and own:
                fit_rest(o, own, trg)
            for md in o.modifiers:
                if md.type == "ARMATURE":
                    md.object = trg
            o.parent = trg
            o.matrix_parent_inverse = trg.matrix_world.inverted()
            out.append(o)
        for o in added:
            if o not in out:
                bpy.data.objects.remove(o)
        return out

    female = u.get("body") == "female"
    body = [o for o in graft(Q_BODY.replace("Male", "Female") if female else Q_BODY)
            if o.name.lower().startswith("superhero_")]
    for o in body:     # keep only head, neck and hands: the outfit covers the rest
        keep = {i for i, g in enumerate(o.vertex_groups) if g.name in ("Head", "neck_01", "hand_l", "hand_r")
                or g.name.startswith(("index_", "middle_", "ring_", "pinky_", "thumb_"))}
        import bmesh
        bm = bmesh.new(); bm.from_mesh(o.data)
        dl = bm.verts.layers.deform.verify()
        gone = [v for v in bm.verts if not any(i in keep and w > 0.5 for i, w in v[dl].items())]
        if u.get("fit"):      # a large picture sees into the collar: all of the neck, and the throat down to the breastbone
            base = (o.matrix_world.inverted() @ trg.matrix_world @ trg.data.bones["neck_01"].head_local)
            gone = [v for v in gone if sum(w for i, w in v[dl].items() if i in keep) < 0.2
                    and not (abs(v.co.x - base.x) < 0.075 and v.co.z > base.z - 0.11)]
            bm.normal_update()
            palm = {i for i, g in enumerate(o.vertex_groups) if g.name.startswith("hand_") or "_01_" in g.name}
            dropped = set(gone)
            for v in bm.verts:      # drawn in under the shirt and the glove, or it shows through them
                if v in dropped:
                    continue
                if sum(w for i, w in v[dl].items() if i in palm) > 0.3:
                    v.co -= v.normal * 0.009
                elif v.co.z < base.z - 0.02 and sum(w for i, w in v[dl].items() if i in keep) < 0.6:
                    v.co -= v.normal * 0.02
        bmesh.ops.delete(bm, geom=gone, context="VERTS")
        bm.to_mesh(o.data); bm.free()
    meshes += body
    for pf, pt in (parts or [])[1:]:
        for o in graft(os.path.join(Q_PARTS, pf + ".gltf")):
            meshes.append(o)
            for sl in o.material_slots:
                ptint[sl.material.name] = pt
    for h in u["hair"] if isinstance(u["hair"], list) else [u["hair"]]:
        meshes += graft(os.path.join(Q_HAIR, h + ".gltf"))
    meshes += graft(os.path.join(Q_HAIR, "Eyebrows_Female.gltf" if female else "Eyebrows_Regular.gltf"))
    # textures: the darkest colour set for the outfit, the dark skin for the body
    skin = os.path.join(Q_TEX, "Base", "T_Regular_%s_Dark_BaseColor.png" % ("Female" if female else "Male"))
    # T184: the Legacy parts name maps that lie elsewhere in the pack (T_Ranger_ORM.png): a missing image reads as magenta,
    # so as metal 1, and the cloth rendered near black. (Not on the heroes' "wear" sets, which were passed as they are.)
    if not u.get("wear"):
        found = {f: os.path.join(d, f) for d, _, fs in os.walk(Q_TEX) if "Unreal" not in d for f in fs}
        for im in bpy.data.images:
            f = os.path.basename(im.filepath.replace("\\", "/"))
            if f in found and not os.path.exists(bpy.path.abspath(im.filepath)):
                im.filepath = found[f]
                im.reload()
    done = set()
    for o in meshes:
        for sl in o.material_slots:
            m = sl.material
            if not m or m.name in done:
                continue
            done.add(m.name)
            key = m.name.split(".")[0]          # an outfit's parts may import as MI_Peasant and MI_Peasant.001
            path = None
            if key in u["tex"]:
                path = os.path.join(Q_TEX, u["tex"][key])
            elif "Regular_" in m.name or "Superhero" in m.name.title():
                path = skin
            elif "Hair" in m.name:
                path = os.path.join(Q_UBC, "Hairstyles", "Textures", "T_Hair_1_BaseColor.png")
            if path is None:
                continue
            m.use_nodes = True
            nt = m.node_tree
            bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
            if path not in tex_cache:
                tex_cache[path] = bpy.data.images.load(path)
            tex = nt.nodes.new("ShaderNodeTexImage")
            tex.image = tex_cache[path]
            hsv = nt.nodes.new("ShaderNodeHueSaturation")
            hsv.inputs["Saturation"].default_value = spec["mute"][0]
            hsv.inputs["Value"].default_value = spec["mute"][1]
            nt.links.new(tex.outputs["Color"], hsv.inputs["Color"])
            nt.links.new(hsv.outputs["Color"], bsdf.inputs["Base Color"])
            tint = u.get("hair_tint") if "Hair" in m.name else (u.get("skin_tint") if path == skin else ptint.get(m.name))
            if tint:     # the hair textures are grey, made to be tinted; hero parts are dyed too
                mul = nt.nodes.new("ShaderNodeMix")
                mul.data_type = "RGBA"
                mul.blend_type = "MULTIPLY"
                mul.inputs[0].default_value = 1.0
                nt.links.new(hsv.outputs["Color"], mul.inputs[6])
                mul.inputs[7].default_value = (*[c ** 2.2 for c in tint], 1.0)
                nt.links.new(mul.outputs[2], bsdf.inputs["Base Color"])
            if u.get("wear") and m.name in ptint:       # T114: the heroes' cloth is worn, grimed at the hems
                out = tint_out = (mul.outputs[2] if tint else hsv.outputs["Color"])
                wcol, fine = wear_nodes(nt, out)
                nt.links.new(wcol, bsdf.inputs["Base Color"])
                bmp = nt.nodes.new("ShaderNodeBump")      # cloth relief: a fibrous bump from the fine grain
                bmp.inputs["Strength"].default_value = 0.9
                bmp.inputs["Distance"].default_value = 0.02
                nt.links.new(fine, bmp.inputs["Height"])
                nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
            if not (u.get("wear") and m.name in ptint):
                for k in list(bsdf.inputs["Normal"].links):
                    nt.links.remove(k)
            bsdf.inputs["Roughness"].default_value = 0.85
            bsdf.inputs["Metallic"].default_value = 0.0
    if u.get("wear"):
        grime_attr([o for o in meshes if any(sl.material and sl.material.name in ptint for sl in o.material_slots)])
    bpy.context.view_layer.update()
    top = max((o.matrix_world @ Vector(c)).z for o in meshes for c in o.bound_box)
    trg.scale = (u.get("height", 1.83) / top,) * 3
    bpy.context.view_layer.update()
    return trg, meshes, src


def grime_attr(meshes):
    """T114: a point attribute "grime" on each worn piece: 1 at its lowest point (hem, cuff, boot sole), falling to 0
    over HEM_BAND metres of the rest pose; it rides the skin, so the dirt stays on the cloth as the hero moves."""
    bpy.context.view_layer.update()
    for o in meshes:
        zs = [(o.matrix_world @ v.co).z for v in o.data.vertices]
        z0 = min(zs)
        band = 0.42 if "Feet" in o.name else 0.3
        a = o.data.color_attributes.new("grime", "FLOAT_COLOR", "POINT")
        for v, z in zip(o.data.vertices, zs):
            t = max(0.0, min(1.0, 1.0 - (z - z0) / band))
            t = t * t * (3 - 2 * t)
            a.data[v.index].color = (t, t, t, 1.0)


def wear_nodes(nt, col):
    """T114: wear on a dyed cloth colour socket: scuffed pale where it rubs, stained dark in patches, mud and soot at
    the hems (the "grime" attribute broken up by noise). Returns the new colour socket."""
    def node(kind, **kw):
        n = nt.nodes.new(kind)
        for k, v in kw.items():
            setattr(n, k, v)
        return n

    def mix(fac, a, b):
        n = node("ShaderNodeMix", data_type="RGBA")
        if isinstance(fac, (int, float)):
            n.inputs[0].default_value = fac
        else:
            nt.links.new(fac, n.inputs[0])
        for i, x in ((6, a), (7, b)):
            if isinstance(x, tuple):
                n.inputs[i].default_value = x
            else:
                nt.links.new(x, n.inputs[i])
        return n.outputs[2]

    def math(op, a, b=0.0, clamp=True):
        n = node("ShaderNodeMath", operation=op, use_clamp=clamp)
        if isinstance(a, float):
            n.inputs[0].default_value = a
        else:
            nt.links.new(a, n.inputs[0])
        if isinstance(b, float):
            n.inputs[1].default_value = b
        else:
            nt.links.new(b, n.inputs[1])
        return n.outputs[0]

    def noise(scale, detail=6.0, rough=0.62):
        n = node("ShaderNodeTexNoise")
        n.inputs["Scale"].default_value = scale
        n.inputs["Detail"].default_value = detail
        n.inputs["Roughness"].default_value = rough
        nt.links.new(node("ShaderNodeTexCoord").outputs["Generated"], n.inputs["Vector"])
        return n.outputs["Fac"]
    broad, fine = noise(5.0, 4.0), noise(34.0, 8.0)
    # scuffs: where the fine grain is high, the dye rubs back toward pale thread
    rub = math("MULTIPLY", math("SUBTRACT", fine, 0.5, False), 2.6)     # draft 3: rubs through more of the cloth, paler thread
    col = mix(math("MULTIPLY", rub, 0.95), col, (0.46, 0.4, 0.3, 1.0))
    # stains: broad dark patches
    dark = math("MULTIPLY", math("SUBTRACT", broad, 0.58, False), 3.0)
    col = mix(math("MULTIPLY", dark, 0.8), col, (0.015, 0.012, 0.009, 1.0))
    # hems and boots: the grime attribute, broken up by the fine noise, mud-brown to soot
    at = node("ShaderNodeAttribute", attribute_type="GEOMETRY", attribute_name="grime")
    g = math("MULTIPLY", math("ADD", at.outputs["Fac"], math("SUBTRACT", fine, 0.5, False), False), 2.0)
    col = mix(math("MULTIPLY", g, 1.0), col, (0.07, 0.052, 0.036, 1.0))
    # a darker damp band wider than the mud, and streaks running down from it
    damp = math("MULTIPLY", at.outputs["Fac"], 0.0 + 1.0)
    col = mix(math("MULTIPLY", math("SUBTRACT", damp, math("SUBTRACT", 0.5, fine, False), False), 0.5), col, (0.03, 0.026, 0.02, 1.0))
    return col, fine


def fit_rest(o, own, trg):
    """A part moved from the rest pose of the rig it came with to the target rig's ("fit": the equipment window's pictures).
    The pack's parts rest in two poses: joined as they are, a man's glove and his hand hang a hand's width apart. The
    field's sets were passed that way, at 88 px, and keep it."""
    turn = {b.name: trg.data.bones[b.name].matrix_local @ b.matrix_local.inverted() for b in own.data.bones if b.name in trg.data.bones}
    names = {g.index: g.name for g in o.vertex_groups}
    here = own.matrix_world.inverted() @ o.matrix_world
    back = here.inverted()
    for v in o.data.vertices:
        at, to, total = here @ v.co, Vector((0, 0, 0)), 0.0
        for g in v.groups:
            m = turn.get(names[g.group])
            if m and g.weight > 0:
                to += (m @ at) * g.weight
                total += g.weight
        if total > 0:
            v.co = back @ (to / total)


def retarget(src, trg):
    """Copy the mannequin's current pose onto the Quaternius rig: each bone's turn from its rest
    pose, taken in armature space (the two rigs' bone axes differ), plus the hips' travel."""
    s_rest = {b.name: b.matrix_local for b in src.data.bones}
    t_rest = {b.name: b.matrix_local for b in trg.data.bones}
    inv = {v: k for k, v in Q_BONES.items()}
    hip_ratio = t_rest["pelvis"].translation.z / s_rest["DEF-hips"].translation.z
    for pb in trg.pose.bones:
        sn = inv.get(pb.name)
        if sn is None:
            pb.matrix_basis = Matrix.Identity(4)
            continue
        sm = src.pose.bones[sn].matrix
        d = sm.to_3x3() @ s_rest[sn].to_3x3().inverted()
        rot = (d @ t_rest[pb.name].to_3x3()).to_4x4()
        if pb.parent is None or pb.name == "pelvis":
            pos = t_rest[pb.name].translation + (sm.translation - s_rest[sn].translation) * hip_ratio
        else:
            par = pb.parent
            pos = par.matrix @ (t_rest[par.name].inverted() @ t_rest[pb.name]).translation
        rot.translation = pos
        pb.matrix = rot
        bpy.context.view_layer.update()


def prepare_model(rig, meshes, spec):
    """A whole model: its texture, muted ("mute": saturation, value), and its height set
    to the mannequin's 1.83 m."""
    img = bpy.data.images.load(spec["texture"])
    for m in {sl.material for o in meshes for sl in o.material_slots if sl.material}:
        m.use_nodes = True
        nt = m.node_tree
        bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
        tex = nt.nodes.new("ShaderNodeTexImage")
        tex.image = img
        tex.interpolation = "Closest"
        hsv = nt.nodes.new("ShaderNodeHueSaturation")
        hsv.inputs["Saturation"].default_value = spec["mute"][0]
        hsv.inputs["Value"].default_value = spec["mute"][1]
        nt.links.new(tex.outputs["Color"], hsv.inputs["Color"])
        nt.links.new(hsv.outputs["Color"], bsdf.inputs["Base Color"])
        bsdf.inputs["Roughness"].default_value = 0.85
        bsdf.inputs["Metallic"].default_value = 0.0
    # FBX clips also key the armature object; drop those keys so our turn and scale hold
    for act in bpy.data.actions:
        bags = [b for ly in getattr(act, "layers", []) for st in ly.strips for b in st.channelbags]
        for fcurves in [b.fcurves for b in bags] or [act.fcurves]:
            for fc in [fc for fc in fcurves if not fc.data_path.startswith("pose.bones")]:
                fcurves.remove(fc)
    bpy.context.view_layer.update()
    top = max((o.matrix_world @ Vector(c)).z for o in meshes for c in o.bound_box)
    rig.scale = (1.83 / top,) * 3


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
        if g.startswith("armour:"):
            gear_armour(rig, g[7:])
        else:
            GEAR[g](rig)
    if spec.get("holdout"):
        # the body and clothes only cut the weapon where they cover it; they draw nothing themselves
        for o in bpy.data.objects:
            if o.type == "MESH":
                o.is_holdout = True
        gear_weapon(rig, spec["weapon"])


def B(rig, name):
    """T79: a mannequin bone name as this rig knows it (Quaternius rigs have their own)."""
    return name if name in rig.data.bones else Q_BONES[name]


def attach(obj, rig, bone):
    """Parents obj to a bone, keeping its current world placement."""
    bone = B(rig, bone)
    mw = obj.matrix_world.copy()
    obj.parent = rig
    obj.parent_type = "BONE"
    obj.parent_bone = bone
    bpy.context.view_layer.update()
    obj.matrix_world = mw


def head_centre(rig):
    b = rig.data.bones[B(rig, "DEF-head")]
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


def gear_shell(rig, name, rows, mat, thick, close=False, bone="DEF-head"):
    """T184: rows of points as one thin sheet on a bone (a helmet's bowl, a band, a brim)."""
    n = len(rows[0])
    faces = [(r * n + k, r * n + (k + 1) % n, (r + 1) * n + (k + 1) % n, (r + 1) * n + k)
             for r in range(len(rows) - 1) for k in range(n if close else n - 1)]
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for row in rows for v in row], [], faces)
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    me.materials.append(mat)
    for p in me.polygons:
        p.use_smooth = True
    sol = o.modifiers.new("thick", "SOLIDIFY")
    sol.thickness, sol.offset = thick, 0.0
    bpy.context.view_layer.update()       # attach() reads matrix_world
    attach(o, rig, bone)


def gear_helmet(rig):
    """T184: a guard's old iron hat (it was a smooth ball the skull came through; the owner's pick of four heads): a round
    bowl with one rib from brow to nape over a wide sloping brim, in photographed rusty iron, tipped back off the brow."""
    c = head_centre(rig) + Vector((0, 0.01, 0.0))
    iron = photo_mat("helm", "rusty_metal_02", 7.0, (0.5, 0.42, 0.36), 0.62, 0.5, 0.6)
    band = photo_mat("helm_band", "rusty_metal_02", 9.0, (0.5, 0.8, 0.17), 0.75, 0.3, 0.4)
    ring = [k * 360 / 40 for k in range(40)]
    tilt = 0.3

    def dome(az, el, out=0.0):
        """A point on the bowl, az round from his left (90 the nape, 270 the brow), el 0 at the brim to 90 at the top, pushed
        out by out."""
        a, e = math.radians(az), math.radians(el)
        r = math.cos(e) ** 0.85
        y = (0.15 + out) * math.sin(a) * r
        return c + Vector(((0.128 + out) * math.cos(a) * r, y, 0.075 - tilt * y + (0.12 + out) * math.sin(e)))

    def flare(az, out, drop):
        a = math.radians(az)
        return dome(az, 0) + Vector((math.cos(a) * out, math.sin(a) * out, -tilt * math.sin(a) * out - drop))

    gear_shell(rig, "helmet", [[dome(a, e) for a in ring] for e in (0, 8, 18, 30, 42, 54, 65, 75, 83, 89.9)], iron, 0.006, True)
    arc = (4, 15, 28, 42, 55, 67, 78, 88)
    path = [(90, e) for e in arc] + [(270, e) for e in reversed(arc)]
    gear_shell(rig, "rib", [[dome(a, e, 0.008) + Vector((0.013 * k, 0, 0)) for k in (-1, 1)] for a, e in path], iron, 0.01)
    gear_shell(rig, "brow", [[dome(a, e, 0.004) for a in ring] for e in (1, 9)], band, 0.01, True)
    gear_shell(rig, "brim", [[flare(a, o, d) for a in ring] for o, d in ((-0.004, -0.004), (0.02, 0.006), (0.05, 0.02), (0.085, 0.04))], iron, 0.007, True)
    gear_shell(rig, "edge", [[flare(a, o, d) for a in ring] for o, d in ((0.08, 0.036), (0.09, 0.044))], band, 0.014, True)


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
    crown = add_mesh("crown", lambda: bpy.ops.mesh.primitive_cone_add(radius1=0.14, radius2=0.105, depth=0.15, location=c + Vector((0, 0.01, 0.145))), straw)    # T184: closed over the skull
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


def gear_pack(rig, big=False):
    """T113: the trader's pack in photographed leather: a body that sags under its load (wider and bulging low,
    its top dipping), a flap over the top and down its back, two straps with iron buckles, a hessian blanket rolled
    on top and tied. Built round the origin, then moved onto the back. T184: `big` is a carrier's load: the pack longer
    and wider, a second roll slung under it, a tied sack and an iron pot at its sides."""
    import bmesh
    b = rig.data.bones[B(rig, "DEF-spine.003")]
    c = rig.matrix_world @ b.head_local + Vector((0, 0.2, -0.08))
    hide = photo_mat("pack", "brown_leather", 5.0, (0.5, 0.75, 0.9), 0.7, 0.0, 0.3)
    dark = photo_mat("strap", "brown_leather", 11.0, (0.5, 0.6, 0.3), 0.6, 0.0, 0.2)
    cloth = photo_mat("roll", "hessian_230", 7.0, (0.5, 0.5, 0.85), 0.95, 0.0, 0.5)
    iron = material("buckle", (0.26, 0.24, 0.22), 0.6, 0.8, noise=0.4)
    W, D, H = (0.46, 0.29, 0.6) if big else (0.4, 0.25, 0.5)
    c = c + Vector((0, 0.05 if big else 0.03, -0.07 if big else -0.02))

    def surf(x, z, out=0.0):
        """The body's outer (back) face at x across and z up (-0.5..0.5 of its size), pushed out by out."""
        u, low = 1 - (2 * x) ** 2, 0.5 - z
        return Vector((x * W * (1 + 0.1 * low), D / 2 * (1 + 0.45 * u * low) + out, z * H - 0.035 * u * (z + 0.5) ** 2))

    def sheet(name, xs, pts, mat, thick):
        """A strip of leather through rows of points (pts(x, row)), thickened."""
        rows = len(pts)
        verts = [tuple(f(x)) for f in pts for x in xs]
        n = len(xs)
        faces = [(r * n + i, r * n + i + 1, (r + 1) * n + i + 1, (r + 1) * n + i) for r in range(rows - 1) for i in range(n - 1)]
        me = bpy.data.meshes.new(name)
        me.from_pydata(verts, [], faces)
        o = bpy.data.objects.new(name, me)
        bpy.context.scene.collection.objects.link(o)
        me.materials.append(mat)
        o.modifiers.new("thick", "SOLIDIFY").thickness = thick
        sub = o.modifiers.new("round", "SUBSURF")
        sub.levels = sub.render_levels = 1
        for p in me.polygons:
            p.use_smooth = True
        return o

    bpy.ops.mesh.primitive_cube_add(size=1)
    body = bpy.context.active_object
    body.name = "pack"
    bm = bmesh.new()
    bm.from_mesh(body.data)
    bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=6, use_grid_fill=True)
    bm.to_mesh(body.data)
    bm.free()
    for v in body.data.vertices:
        x, y, z = v.co
        u, low = 1 - (2 * x) ** 2, 0.5 - z
        v.co = Vector((x * W * (1 + 0.1 * low), y * D * (1 + (0.45 * low if y > 0 else 0.05) * u), z * H - 0.035 * u * (z + 0.5) ** 2))
    body.data.materials.append(hide)
    sub = body.modifiers.new("round", "SUBSURF")
    sub.levels = sub.render_levels = 2
    for p in body.data.polygons:
        p.use_smooth = True
    parts = [body]

    def over(s0, s1, drop, out, n=12):
        """Rows over the top (s 0..1, inner edge to outer) and down the outer face (s 1..2, drop of its height)."""
        rows = []
        for k in range(n + 1):
            sv = s0 + (s1 - s0) * k / n
            if sv <= 1.0:
                rows.append(lambda x, sv=sv: Vector((x * W, -D / 2 + sv * D, H / 2 - 0.035 * (1 - (2 * x) ** 2) + out)))
            else:
                rows.append(lambda x, sv=sv: surf(x, 0.5 - (sv - 1) * drop * (1 - 0.3 * (2 * x) ** 4), out))
        return rows

    parts.append(sheet("flap", [-0.53, -0.4, -0.25, -0.1, 0.05, 0.2, 0.35, 0.53], over(0.0, 2.0, 0.42, 0.012), hide, 0.008))
    for x0 in (-0.27, 0.27):
        parts.append(sheet("strap", [x0 - 0.05, x0 + 0.05], over(0.8, 2.0, 0.95, 0.024, 16), dark, 0.005))
        bpy.ops.mesh.primitive_cube_add(size=1, location=surf(x0, 0.03, 0.032))
        bk = bpy.context.active_object
        bk.scale = (0.045, 0.012, 0.04)
        bk.data.materials.append(iron)
        parts.append(bk)
    for y, z in [(0, H / 2 + 0.06)] + ([(0.02, -H / 2 - 0.09)] if big else []):
        bpy.ops.mesh.primitive_cylinder_add(radius=0.085, depth=0.52, location=(0, y, z), rotation=(0, math.pi / 2, 0))
        roll = bpy.context.active_object
        roll.data.materials.append(cloth)
        parts.append(roll)
        for x0 in (-0.14, 0.14):
            bpy.ops.mesh.primitive_torus_add(major_radius=0.089, minor_radius=0.007, location=(x0, y, z), rotation=(0, math.pi / 2, 0))
            tie = bpy.context.active_object
            tie.data.materials.append(dark)
            parts.append(tie)
    if big:     # at his sides, never over his head (draft 1's sack on top read as a gnome's hat): a tied sack and an iron pot
        sacking = photo_mat("sack", "hessian_230", 5.0, (0.5, 0.75, 0.55), 0.95, 0.0, 0.5)
        bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=16, radius=0.13, location=(0, 0, 0))
        sack = bpy.context.active_object
        for v in sack.data.vertices:      # it hangs from its neck: narrow above, sagging full below
            x, y, z = v.co
            k = 1 - 0.7 * max(0.0, z / 0.13) ** 1.5
            v.co = Vector((x * k * 0.85, y * k * 1.1, z * (1.0 if z < 0 else 1.6)))
        sack.location = (-W / 2 - 0.1, 0.03, -0.1)
        sack.data.materials.append(sacking)
        bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=12, radius=0.105, location=(W / 2 + 0.09, 0.03, -0.12))
        pot = bpy.context.active_object
        pot.scale = (0.8, 1.0, 0.85)
        pot.data.materials.append(iron)
        bpy.ops.mesh.primitive_torus_add(major_radius=0.085, minor_radius=0.012, location=(W / 2 + 0.09, 0.03, -0.045))
        rim = bpy.context.active_object
        rim.scale = (0.8, 1.0, 1.0)
        rim.data.materials.append(iron)
        parts += [sack, pot, rim]
    for o in parts:
        bpy.ops.object.select_all(action="DESELECT")
        o.select_set(True)
        bpy.context.view_layer.objects.active = o
        bpy.ops.object.shade_smooth()
        o.location = o.location + c
        bpy.context.view_layer.update()       # attach() reads matrix_world
        attach(o, rig, "DEF-spine.003")


def gear_straps(rig):
    """T184: the pack's two shoulder straps, laid over the chest by rays cast at the body in its rest pose: from the
    front the pack is behind him, and they are what says he carries one."""
    from mathutils.bvhtree import BVHTree
    dark = photo_mat("shoulder_strap", "brown_leather", 11.0, (0.5, 0.65, 0.42), 0.6, 0.0, 0.2)
    trees = []
    for o in rig.children_recursive:
        # (only what is skinned: a ray must not stop on the hat or the pack, which hang from a bone)
        if o.type == "MESH" and any(m.type == "ARMATURE" for m in o.modifiers) and not o.name.lower().startswith(("superhero", "hair", "eyebrow")):
            me = o.data
            trees.append(BVHTree.FromPolygons([o.matrix_world @ v.co for v in me.vertices], [tuple(p.vertices) for p in me.polygons]))
    chest = rig.matrix_world @ rig.data.bones[B(rig, "DEF-spine.003")].head_local
    for side in (-1, 1):
        rows = []
        for k in range(23):
            a = math.radians(40 + 190 * k / 22)        # 0 behind him, 90 over the shoulder, 180 the chest, 230 the lowest rib
            x = side * (0.105 + 0.05 * max(0.0, (k - 12) / 10))
            out = Vector((0, math.cos(a), math.sin(a)))
            hits = [h[0] for t in trees for h in [t.ray_cast(Vector((x, chest.y, chest.z)) + out * 0.6, -out, 0.6)] if h[0]]
            if hits:
                h = max(hits, key=lambda q: (q - chest).dot(out))
                rows.append([tuple(h + out * 0.012 + Vector((w, 0, 0))) for w in (-0.026, 0.026)])
        me = bpy.data.meshes.new("shoulder_strap")
        me.from_pydata([v for r in rows for v in r], [], [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(rows) - 1)])
        o = bpy.data.objects.new("shoulder_strap", me)
        bpy.context.scene.collection.objects.link(o)
        me.materials.append(dark)
        o.modifiers.new("thick", "SOLIDIFY").thickness = 0.012
        for p in me.polygons:
            p.use_smooth = True
        bpy.context.view_layer.update()
        attach(o, rig, "DEF-spine.003")


def gear_coat(rig, rgb=(0.27, 0.11, 0.09)):
    """Long coat skirt from the waist to the shins."""
    b = rig.data.bones[B(rig, "DEF-spine.001")]
    hip = rig.matrix_world @ b.head_local
    cloth = material("coat", rgb, 0.95, 0.0, noise=0.45)
    o = add_mesh("coat", lambda: bpy.ops.mesh.primitive_cone_add(radius1=0.27, radius2=0.17, depth=0.62, location=hip + Vector((0, 0.01, -0.3))), cloth)
    o.scale = (1.0, 0.8, 1.0)
    attach(o, rig, "DEF-spine.001")


def gear_purse(rig):
    """Coin purse hanging at the hip."""
    b = rig.data.bones[B(rig, "DEF-spine.001")]
    hip = rig.matrix_world @ b.head_local
    leather = photo_mat("purse", "brown_leather", 14.0, (0.5, 0.7, 0.55), 0.7, 0.0, 0.25)    # T113
    o = add_mesh("purse", lambda: bpy.ops.mesh.primitive_uv_sphere_add(radius=0.06, location=hip + Vector((0.25, -0.06, -0.08))), leather)
    o.scale = (0.8, 0.6, 1.1)
    attach(o, rig, "DEF-spine.001")


def bone_mid(rig, name, t=0.5):
    b = rig.data.bones[B(rig, name)]
    h, e = rig.matrix_world @ b.head_local, rig.matrix_world @ b.tail_local
    return h + (e - h) * t


def gear_armour(rig, kind):
    """Shapes on top of the dyed body: padded = a thick quilted torso, leather = metal
    shoulder pieces and a belt, ember = a raised collar and a hide skirt."""
    chest = bone_mid(rig, "DEF-spine.002")
    waist = bone_mid(rig, "DEF-spine.001", 0.2)
    parts = []
    if kind == "padded":
        quilt = material("quilt", (0.55, 0.37, 0.14), 0.95, 0.0, noise=0.5)
        o = add_mesh("quilt", lambda: bpy.ops.mesh.primitive_cylinder_add(radius=0.19, depth=0.5, location=(chest + waist) / 2 + Vector((0, 0, 0.04))), quilt)
        o.scale = (1.0, 0.72, 1.0)
        parts.append((o, "DEF-spine.002"))
        for i in range(3):      # horizontal quilting seams
            r = add_mesh("seam", lambda: bpy.ops.mesh.primitive_torus_add(major_radius=0.192, minor_radius=0.008, location=waist + Vector((0, 0, 0.12 * (i + 1)))), material("seam", (0.30, 0.19, 0.07), 0.9, 0.0))
            r.scale = (1.0, 0.72, 1.0)
            parts.append((r, "DEF-spine.002"))
        for side in (-1, 1):    # padded sleeve tops
            m = add_mesh("sleeve", lambda: bpy.ops.mesh.primitive_uv_sphere_add(radius=0.085, location=bone_mid(rig, "DEF-upper_arm.L" if side > 0 else "DEF-upper_arm.R", 0.15)), quilt)
            parts.append((m, "DEF-upper_arm.L" if side > 0 else "DEF-upper_arm.R"))
    elif kind == "leather":
        steel = material("studs", (0.45, 0.45, 0.47), 0.4, 0.8, noise=0.3)
        belt = add_mesh("belt", lambda: bpy.ops.mesh.primitive_torus_add(major_radius=0.155, minor_radius=0.022, location=waist + Vector((0, 0, 0.02))), material("belt", (0.08, 0.05, 0.03), 0.7, 0.0))
        belt.scale = (1.0, 0.75, 1.0)
        parts.append((belt, "DEF-spine.001"))
        for side, bn in ((1, "DEF-upper_arm.L"), (-1, "DEF-upper_arm.R")):
            pl = add_mesh("pauldron", lambda: bpy.ops.mesh.primitive_uv_sphere_add(radius=0.115, location=bone_mid(rig, bn, 0.1) + Vector((0, 0, 0.03))), steel)
            pl.scale = (1.1, 1.0, 0.7)
            parts.append((pl, bn))
        for i in range(4):      # rivets down the front
            st = add_mesh("stud", lambda: bpy.ops.mesh.primitive_uv_sphere_add(radius=0.016, location=waist + Vector((0, -0.14, 0.08 * (i + 1)))), steel)
            parts.append((st, "DEF-spine.002"))
    elif kind == "ember":
        hide = material("hide", (0.17, 0.06, 0.05), 0.7, 0.0, noise=0.4)
        glow = material("ember", (0.45, 0.10, 0.04), 0.6, 0.0)
        o = add_mesh("vest", lambda: bpy.ops.mesh.primitive_cylinder_add(radius=0.18, depth=0.46, location=(chest + waist) / 2 + Vector((0, 0, 0.04))), hide)
        o.scale = (1.0, 0.7, 1.0)
        parts.append((o, "DEF-spine.002"))
        neck = bone_mid(rig, "DEF-spine.003", 0.95)
        col = add_mesh("collar", lambda: bpy.ops.mesh.primitive_cone_add(radius1=0.12, radius2=0.2, depth=0.16, location=neck + Vector((0, 0.03, 0.02))), hide)
        col.scale = (1.0, 0.8, 1.0)
        parts.append((col, "DEF-spine.003"))
        rim = add_mesh("collar_rim", lambda: bpy.ops.mesh.primitive_torus_add(major_radius=0.2, minor_radius=0.012, location=neck + Vector((0, 0.03, 0.1))), glow)
        rim.scale = (1.0, 0.8, 1.0)
        parts.append((rim, "DEF-spine.003"))
        tail = add_mesh("hideskirt", lambda: bpy.ops.mesh.primitive_cone_add(radius1=0.2, radius2=0.14, depth=0.26, location=waist + Vector((0, 0, -0.12))), hide)
        tail.scale = (1.0, 0.8, 1.0)
        parts.append((tail, "DEF-spine.001"))
    for o, bone in parts:
        attach(o, rig, bone)


WEAPONS = {
    # `length` m from the fist (swing.py, recoil.py). T113: the bronze a cast leaf blade, dull and patinated, built here (blade_mesh)
    "bronze": dict(length=0.72, width=0.04, guard=(0.55, 0.37, 0.16), grip=(0.10, 0.07, 0.05)),
    # `shine`: how many times swing.py's flash off the flat (GLINT, set by polished steel): dark iron and bronze need more of it to be seen
    # as they land (the Swordmaster), glass less.
    # T198: swept meshes, the edge to the foe (tools/hero_weapons.py); then each class's own and the rare find (tools/class_weapons.py)
    "rusty": dict(make="rusty", length=0.55, shine=8), "sabre": dict(make="sabre", length=0.95, shine=1.6), "fang": dict(make="fang", length=0.85),
    "hatchet": dict(make="hatchet", length=0.46, shine=10), "cutlass": dict(make="cutlass", length=0.7, shine=8), "bell": dict(make="bell", length=0.57, shine=16),
    "charred_rod": dict(make="charred_rod", length=0.48, shine=10), "marsh_hook": dict(make="marsh_hook", length=0.45, shine=2), "barrow": dict(make="barrow", length=0.74, shine=8),
    "candle": dict(make="candle", length=0.45, shine=3), "tidebone": dict(make="tidebone", length=0.48, shine=4), "keeper": dict(make="keeper", length=0.61, shine=0.3),
}


def blade_profile(w, t):
    """T113: the bronze's half-width at t along it, 0 at the hilt, 1 at the tip: waisted above the hilt, widest two-thirds up, then the point."""
    return w["width"] * (0.72 + 0.42 * math.sin(math.pi * min(1.0, t / 0.9) * 0.75)) * min(1.0, (1.0 - t) / 0.22) ** 0.8


def blade_mesh(kind, w, grip, z, y, x, mat):
    """T113: a blade as one mesh, its outline swept along its length: a ridge down the middle, thin edges, nicks
    worn in them; a point attribute "edge" (1 at the edges) for the material's wear."""
    import random
    rng = random.Random(kind)
    n = 64
    nicks = {rng.randrange(6, n - 8): rng.uniform(0.002, 0.005) for _ in range(5)}
    seg = w["length"] / n
    pos = grip + z * 0.07
    across = x.cross(z).normalized()
    verts, edge = [], []
    for i in range(n + 1):
        t = i / n
        bk = blade_profile(w, t)
        f = max(0.0, bk - nicks.get(i, 0.0))
        th = 0.007 * (1 - 0.7 * t) + 0.0012
        verts += [tuple(pos + across * f), tuple(pos + x * th), tuple(pos - across * bk), tuple(pos - x * th)]
        edge += [1.0, 0.0, 1.0, 0.0]
        pos = pos + z * seg
    faces = [(0, 1, 2, 3)] + [(4 * i + k, 4 * i + (k + 1) % 4, 4 * (i + 1) + (k + 1) % 4, 4 * (i + 1) + k)
                              for i in range(n) for k in range(4)]
    me = bpy.data.meshes.new("blade_" + kind)
    me.from_pydata(verts, [], faces)
    me.attributes.new("edge", "FLOAT", "POINT").data.foreach_set("value", edge)
    me.materials.append(mat)
    o = bpy.data.objects.new("blade_" + kind, me)
    bpy.context.scene.collection.objects.link(o)
    return o


def gear_weapon(rig, kind):
    """The one-handed weapon WEAPONS[kind], held in the right fist."""
    w = WEAPONS[kind]
    hb = "DEF-hand.R" if "DEF-hand.R" in rig.data.bones else Q_BONES["DEF-hand.R"]
    b = rig.data.bones[hb]
    hand = rig.matrix_world @ b.head_local
    along = (rig.matrix_world @ b.tail_local - hand).normalized()
    grip = hand + along * 0.08
    m3 = rig.matrix_world.to_3x3() @ b.matrix_local.to_3x3()
    z = (m3 @ Vector((0, 0, 1))).normalized()       # blade direction (out of the fist)
    y = (m3 @ Vector((0, 1, 0))).normalized()       # across the blade (its width)
    if w.get("make"):       # T198: one swept mesh, its edge outside the curve (tools/hero_weapons.py)
        import hero_weapons
        for o in hero_weapons.place(sys.modules[__name__], w["make"], grip, z, y):
            o.is_holdout = False
            attach(o, rig, hb)
        return
    x = z.cross(y).normalized()                     # blade thickness
    blade_m = guard_m = bronze_mat()       # T113: the guard and pommel cast with it; a grip wrapped in leather
    grip_m = photo_mat("grip_" + kind, "brown_leather", 30.0, (0.5, 0.6, 0.4), 0.65, 0.0, 0.4)
    parts = []

    def place(o, centre, zdir, ydir):
        xd = zdir.cross(ydir).normalized()
        yd = xd.cross(zdir).normalized()
        from mathutils import Matrix
        rot = Matrix(((xd.x, yd.x, zdir.x), (xd.y, yd.y, zdir.y), (xd.z, yd.z, zdir.z)))
        o.rotation_mode = "QUATERNION"
        o.rotation_quaternion = rot.to_quaternion()
        o.location = centre
        parts.append(o)

    parts.append(blade_mesh(kind, w, grip, z, y, x, blade_m))
    guard = add_mesh("guard", lambda: bpy.ops.mesh.primitive_cube_add(size=1, location=grip + z * 0.05), guard_m)
    guard.scale = (0.03, 0.17, 0.022)
    place(guard, grip + z * 0.05, z, y)
    hilt = add_mesh("hilt", lambda: bpy.ops.mesh.primitive_cylinder_add(radius=0.017, depth=0.15, location=grip - z * 0.02), grip_m)
    place(hilt, grip - z * 0.02, z, y)
    pom = add_mesh("pommel", lambda: bpy.ops.mesh.primitive_uv_sphere_add(radius=0.026, location=grip - z * 0.1), guard_m)
    parts.append(pom)
    for o in parts:
        o.is_holdout = False
        attach(o, rig, hb)


def gear_helm(rig, kind, fit):
    """T219: one of the hero's helmets on his head (tools/helmets.py); its objects."""
    import helmets
    b = rig.data.bones[B(rig, "DEF-head")]
    at = rig.matrix_world @ b.head_local
    for o in [o for o in bpy.data.objects if "Head_Hood" in o.name and o.type == "MESH"]:
        helmets.flatten(o, at, fit)
    objs = helmets.HELMS[kind](sys.modules[__name__], at, fit)
    bpy.context.view_layer.update()
    for o in objs:
        attach(o, rig, "DEF-head")
    return objs


GEAR = {"hood": gear_hood, "coat": gear_coat, "pack": gear_pack, "straps": gear_straps, "purse": gear_purse, "helmet": gear_helmet, "hair": gear_hair, "strawhat": gear_strawhat, "sword": gear_sword,
        "sockets": gear_sockets, "weedhair": gear_weedhair, "rustsword": gear_rustsword}


# ------------------------------------------------------------------ rendering

def facing_offset(rig, toe_bone="DEF-toe.L"):
    """Angle that turns the rig's own forward to face +Y (screen up)."""
    toe = rig.data.bones[toe_bone]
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
    pb = rig.pose.bones.get("root") or rig.pose.bones.get("Root")
    if pb:
        pb.location = (0, 0, 0)


def frame_size(frame, feet):
    """The size of a rendered frame (px) and where the feet are in it; the figure keeps its scale."""
    sc = bpy.context.scene
    sc.render.resolution_x = sc.render.resolution_y = frame
    sc.camera.data.ortho_scale = frame / (ZOOM[0] * CHAR_PX / (1.83 * math.cos(ELEV)))
    sc.camera.data.shift_y = (feet - frame / 2) / frame


def weapon_window(blade):
    """T198: a weapon's sheet holds nothing but the weapon (the body only cuts it), so only its part of the frame is rendered."""
    from bpy_extras.object_utils import world_to_camera_view
    sc = bpy.context.scene
    r = sc.render
    bpy.context.view_layer.update()
    seen = [world_to_camera_view(sc, sc.camera, o.matrix_world @ Vector(c)) for o in blade for c in o.bound_box]
    room = 6.0 / r.resolution_x
    r.use_border, r.use_crop_to_border = True, False
    def span(vs):       # never thinner than its room, even with the weapon out of the frame (his death): Blender refuses a border of nothing
        lo, hi = max(0.0, min(min(vs) - room, 1.0 - 2 * room)), min(1.0, max(max(vs) + room, 2 * room))
        return lo, hi
    r.border_min_x, r.border_max_x = span([v.x for v in seen])
    r.border_min_y, r.border_max_y = span([v.y for v in seen])


def render_frame(rig, path):
    bpy.context.scene.render.filepath = path
    bpy.ops.render.render(write_still=True)


# The pianist: the keys' tops are 0.715 m up and their front edge 0.45 m in front of his hips
# (render_props3d.py "piano1x2"); his wrists rest a little above and behind the fingertips.
PIANO_WRIST = (0.46, 0.79)      # metres in front of the hips, height


def turn_bone(rig, name, axis, angle):
    """Turns a posed bone (and so everything below it) about a world axis through its head."""
    pb = rig.pose.bones[name]
    ax = (rig.matrix_world.to_3x3().inverted() @ axis).normalized()
    m = pb.matrix.copy()
    head = m.translation.copy()
    m.translation = Vector((0, 0, 0))
    m = Matrix.Rotation(angle, 4, ax) @ m
    m.translation = head
    pb.matrix = m
    bpy.context.view_layer.update()


def stool(seat, at, a):
    """T113: prop_stool's CC0 model (Poly Haven's wooden_stool_01, render_props3d.py's "stool") under a seated
    figure, its legs drawn out to the seat's height (a bar stool's), its top as modelled."""
    from render_props3d import fetch
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=fetch("wooden_stool_01"))
    new = [o for o in bpy.data.objects if o not in before]
    meshes = [o for o in new if o.type == "MESH"]
    bpy.ops.object.select_all(action="DESELECT")
    for o in meshes:
        o.select_set(True)
    bpy.context.view_layer.objects.active = meshes[0]
    bpy.ops.object.parent_clear(type="CLEAR_KEEP_TRANSFORM")
    if len(meshes) > 1:
        bpy.ops.object.join()
    o = bpy.context.view_layer.objects.active
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    for e in new:
        if e is not o and e.name in bpy.data.objects and e.type != "MESH":
            bpy.data.objects.remove(e)
    lo, hi = world_bbox([o])
    sz = seat / (hi.z - lo.z)
    for v in o.data.vertices:
        v.co = Vector((v.co.x - (lo.x + hi.x) / 2, v.co.y - (lo.y + hi.y) / 2, (v.co.z - lo.z) * sz))
    for slot in o.material_slots:        # its wood darker with use, grime and damp up the feet
        nt = slot.material.node_tree
        bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
        link = bsdf.inputs["Base Color"].links
        tc, sp = nt.nodes.new("ShaderNodeTexCoord"), nt.nodes.new("ShaderNodeSeparateXYZ")
        nt.links.new(tc.outputs["Generated"], sp.inputs["Vector"])
        mr = nt.nodes.new("ShaderNodeMapRange")
        mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = 0.0, 0.3
        mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = 0.25, 0.42
        nt.links.new(sp.outputs["Z"], mr.inputs["Value"])
        mul = nt.nodes.new("ShaderNodeMix")
        mul.data_type, mul.blend_type = "RGBA", "MULTIPLY"
        mul.inputs["Factor"].default_value = 1.0
        if link:
            nt.links.new(link[0].from_socket, mul.inputs["A"])
        else:
            mul.inputs["A"].default_value = bsdf.inputs["Base Color"].default_value
        cm = nt.nodes.new("ShaderNodeCombineColor")
        for ch in ("Red", "Green", "Blue"):
            nt.links.new(mr.outputs["Result"], cm.inputs[ch])
        nt.links.new(cm.outputs["Color"], mul.inputs["B"])
        nt.links.new(mul.outputs["Result"], bsdf.inputs["Base Color"])
    o.location = at
    o.rotation_euler = (0.0, 0.0, -a)
    return o


def piano_stage(rig, src, d, f0):
    """A bench under the seated figure, his hips moved over the sprite's anchor (so the game draws
    him in front of the piano), and IK on both forearms towards targets on the keys."""
    sc = bpy.context.scene
    sc.frame_set(f0)
    pin_root(src)
    retarget(src, rig)
    hips = rig.matrix_world @ rig.pose.bones["pelvis"].head
    rig.location -= Vector((hips.x, hips.y, 0.0))
    bpy.context.view_layer.update()
    a = math.radians(d)
    fwd, right = Vector((math.sin(a), math.cos(a), 0.0)), Vector((math.cos(a), -math.sin(a), 0.0))
    seat = hips.z - 0.1
    stool(seat, fwd * -0.06, a)             # T113: the CC0 stool, not a bench of boxes
    targets = {}
    for side in ("l", "r"):
        e = bpy.data.objects.new("ik_" + side, None)
        sc.collection.objects.link(e)
        c = rig.pose.bones["lowerarm_" + side].constraints.new("IK")
        c.target = e
        c.chain_count = 2
        targets[side] = e
    return {"fwd": fwd, "right": right, "targets": targets}


def piano_pose(rig, st, i, n):
    """One frame of playing, periodic over the n frames: the right hand runs a melody up and down,
    the left keeps time with chords, the body leans in and sways, the head nods."""
    t = 2 * math.pi * i / n
    fwd, right = st["fwd"], st["right"]
    reach, wz = PIANO_WRIST
    turn_bone(rig, "spine_01", right, -0.1)                   # lean in to the keys
    turn_bone(rig, "spine_03", fwd, 0.05 * math.sin(t))       # sway with the phrase
    turn_bone(rig, "Head", right, -0.12 + 0.06 * math.sin(2 * t + 0.6))
    r_lat = 0.2 + 0.07 * math.sin(2 * t + 0.3) + 0.03 * math.sin(5 * t)
    l_lat = -0.21 + 0.05 * math.sin(t + 1.0)
    st["targets"]["r"].location = fwd * reach + right * r_lat + Vector((0, 0, wz - 0.014 * abs(math.sin(5 * t))))
    st["targets"]["l"].location = fwd * reach + right * l_lat + Vector((0, 0, wz - 0.018 * max(0.0, math.cos(4 * t))))
    bpy.context.view_layer.update()


# The Tarred Gull's patrons and Marta (owner request, 2026-11-20): one direction each, a tankard in
# hand. "stage": "seat" (seat height, rendered with them; none: standing), "rest" (where the mug
# stands: metres in front of the hips, the surface's height: a table 0.76, the bar 1.05), "lean",
# "wipe" (Marta polishes her tankard at her chest instead of drinking).
def tankard():
    wood = material("tankard", (0.42, 0.27, 0.15), 0.6, 0.0)
    band = material("band", (0.32, 0.32, 0.33), 0.4, 0.6)
    foam = material("foam", (0.93, 0.87, 0.72), 0.9, 0.0)
    root = bpy.data.objects.new("tankard", None)
    bpy.context.scene.collection.objects.link(root)

    def cyl(r, h, z, m):
        bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=r, depth=h, location=(0, 0, z))
        o = bpy.context.active_object
        o.data.materials.append(m)
        o.parent = root
    cyl(0.045, 0.15, 0.075, wood)
    for z in (0.025, 0.125):
        cyl(0.048, 0.012, z, band)
    cyl(0.04, 0.012, 0.148, foam)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.035, minor_radius=0.01, location=(0.06, 0, 0.08),
                                     rotation=(math.pi / 2, 0, 0))
    h = bpy.context.active_object
    h.data.materials.append(band)
    h.parent = root
    return root


def ease(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


def drink_stage(rig, src, d, f0, spec):
    """Hips over the sprite's anchor (raised for a bar stool), the stool under them, IK on both
    forearms and a tankard."""
    st = spec["stage"]
    sc = bpy.context.scene
    sc.frame_set(f0)
    pin_root(src)
    retarget(src, rig)
    hips = rig.matrix_world @ rig.pose.bones["pelvis"].head
    seat = st.get("seat")
    rig.location += Vector((-hips.x, -hips.y, (seat - 0.45) if seat else 0.0))   # the clip sits at 0.45 m
    bpy.context.view_layer.update()
    a = math.radians(d)
    fwd, right = Vector((math.sin(a), math.cos(a), 0.0)), Vector((math.cos(a), -math.sin(a), 0.0))
    if seat:
        stool(seat, fwd * -0.06, a)         # T113: the CC0 stool, not boxes
    targets = {}
    for side in ("l", "r"):
        e = bpy.data.objects.new("ik_" + side, None)
        sc.collection.objects.link(e)
        cns = rig.pose.bones["lowerarm_" + side].constraints.new("IK")
        cns.target = e
        cns.chain_count = 2
        targets[side] = e
    return {"fwd": fwd, "right": right, "targets": targets, "mug": tankard(), "st": st}


def drink_pose(rig, s, i, n):
    """One frame: the tankard stands on the bar or table under the right hand, is lifted to the
    mouth (0.62-0.72 of the loop), drunk from with the head back (to 0.82) and set down (to 0.92);
    the left hand rests on the surface; the body sways a little. Marta polishes hers instead."""
    st, fwd, right = s["st"], s["fwd"], s["right"]
    up = Vector((0.0, 0.0, 1.0))
    t = 2 * math.pi * i / n
    p = i / n
    turn_bone(rig, "spine_01", right, -st.get("lean", 0.06))
    turn_bone(rig, "spine_03", fwd, 0.03 * math.sin(t))
    yaw = Matrix.Rotation(math.atan2(right.y, right.x), 4, "Z")      # handle towards the right hand
    if st.get("wipe"):
        turn_bone(rig, "Head", right, -0.08 + 0.03 * math.sin(t))
        cup = fwd * 0.3 + up * 1.06
        s["mug"].matrix_world = Matrix.Translation(cup) @ yaw
        s["targets"]["l"].location = cup + up * 0.06 - right * 0.08
        s["targets"]["r"].location = cup + up * (0.1 + 0.03 * math.sin(2 * t)) + right * (0.05 + 0.03 * math.cos(2 * t)) + fwd * 0.03
        bpy.context.view_layer.update()
        return
    reach, top = st.get("rest", (0.48, 0.76))
    lift = ease((p - 0.62) / 0.1) - ease((p - 0.82) / 0.1)
    tip = ease((p - 0.7) / 0.05) - ease((p - 0.8) / 0.05)
    turn_bone(rig, "Head", right, 0.22 * tip - 0.05)
    head = rig.matrix_world @ rig.pose.bones["Head"].head
    mouth = head + fwd * 0.13 + up * 0.04
    rest = fwd * reach + right * 0.12 + up * top
    base = rest.lerp(mouth - up * 0.11 + fwd * 0.02, lift)
    s["mug"].matrix_world = Matrix.Translation(base) @ Matrix.Rotation(1.0 * tip, 4, right) @ yaw
    s["targets"]["r"].location = base + up * 0.08 + right * 0.09 - fwd * 0.02
    s["targets"]["l"].location = fwd * (reach - 0.04) - right * 0.18 + up * (top + 0.05 + 0.01 * math.sin(t))
    bpy.context.view_layer.update()


def lifted(im, lift, colour):
    """A picture with its darks raised (1: as it is) and its colours stronger."""
    import numpy as np
    a = np.asarray(im).astype(np.float32)
    c = 1 - (1 - a[..., :3] / 255) ** lift
    grey = c.mean(-1, keepdims=True)
    a[..., :3] = np.clip(grey + (c - grey) * colour, 0, 1) * 255
    return Image.fromarray(a.round().astype(np.uint8))


def render_char(name, spec, tmp):
    frame = spec.get("frame", FRAME)
    src, blade, seen = None, [], None
    ZOOM[0] = spec.get("zoom", 1.0)
    if "ue" in spec:
        rig, man, src = setup_ue(spec)
        if spec.get("helm"):         # T219: gone only now that the body was brought to its height with it, as the other sets were
            for o in [o for o in man if o.name.startswith("Hair")]:
                man.remove(o)
                bpy.data.objects.remove(o)
        if spec.get("holdout"):      # the body only cuts the weapon where it covers it; it draws nothing itself
            for o in man:
                o.is_holdout = True
        for g in spec["ue"].get("gear", []):      # T79: hats, helmets, packs, a coat skirt
            GEAR[g[0]](rig, *g[1:]) if isinstance(g, tuple) else GEAR[g](rig)
        if spec.get("weapon"):
            bare = set(bpy.data.objects)
            gear_weapon(rig, spec["weapon"])
            blade = [o for o in bpy.data.objects if o not in bare]
        if spec.get("helm"):        # the face is in its picture: eyes and brows draw nothing either
            for o in bpy.data.objects:
                if o.type == "MESH":
                    o.is_holdout = True
            seen = gear_helm(rig, *spec["helm"])
    else:
        rig, man = setup_scene(frame, spec.get("feet", FEET), spec.get("model"))
    if "ue" in spec:
        pass
    elif "model" in spec:
        prepare_model(rig, man, spec)
    else:
        dress(rig, man, spec)
    off = facing_offset(rig, "ball_l" if src else spec.get("toe", "DEF-toe.L"))
    sup = spec.get("super", 1)      # T149: T138's 2x on the human stage too, each frame brought to size by `shrink`
    bpy.context.scene.render.resolution_percentage = 100 * sup
    out_dir = os.path.join(OUT, name)
    os.makedirs(out_dir, exist_ok=True)
    own = {}        # clips with a frame size of their own: the swing's raised blade needs the room, and the recoil's flung arm
    if any(a in ("swing", "recoil") for a, _ in spec["anims"].values()):
        import recoil
        import swing
        own = {n: (swing.FRAME, swing.FEET) for n, (a, _) in spec["anims"].items() if a in ("swing", "recoil")}
    with open(os.path.join(out_dir, "meta.json"), "w") as f:
        json.dump({"frame": frame, "feet": spec.get("feet", FEET), "full": sup > 1, "clips": own}, f)
    sc = bpy.context.scene
    for anim, (action, step) in spec["anims"].items():
        if os.environ.get("ONLY") and anim not in os.environ["ONLY"].split(","):
            continue            # ONLY=Idle,Run renders just those clips (a long set in several sittings)
        frame, feet = own.get(anim, (spec.get("frame", FRAME), spec.get("feet", FEET)))
        sc.render.use_border = False
        if own:
            frame_size(frame, feet)
        cut = swing.Swing(rig, src, blade) if action == "swing" else None
        if cut and spec.get("weapon"):
            cut.shine = float(os.environ.get("SHINE") or WEAPONS[spec["weapon"]].get("shine", 1.0))
        if action == "flinch":      # a struck foe's (tools/flinch.py)
            cut = flinch.human(rig, src, flinch.DROWNED)        # drawn anew for each facing, below
        if action == "recoil":      # the hero's (tools/recoil.py)
            cut = recoil.Recoil(rig, src, blade, 90)            # anew for each facing too
        if action == "windup":      # his blow (tools/windup.py)
            cut = windup.human(rig, src, windup.DROWNED)
        if cut:
            frames = list(range(len(cut.poses)))
        else:
            act = set_action(src or rig, action)
            f0, f1 = int(act.frame_range[0]), int(act.frame_range[1])
            frames = list(range(f0, f1 + (0 if anim in ("Idle", "Run") else 1), step))  # loops skip the repeat frame
            frames = frames * spec.get("passes", 1)
        if "ANIM_FRAMES" in os.environ:      # T184: as render_animal's, a look in seconds: a strip of those frames only
            frames = [f for k, f in enumerate(frames) if str(k) in os.environ["ANIM_FRAMES"].split(",")]
        dirs = [int(v) for v in os.environ["ANIM_DIRS"].split(",")] if "ANIM_DIRS" in os.environ else spec.get("dirs", DIRS)
        for d in dirs:
            rig.rotation_euler = (0, 0, off - math.radians(d))
            if action == "flinch":
                cut = flinch.human(rig, src, flinch.facing(flinch.DROWNED, d))
            if action == "recoil":
                cut = recoil.Recoil(rig, src, blade, d)
            stage = piano_stage(rig, src, d, frames[0]) if spec.get("piano") else None
            if "stage" in spec:
                stage = drink_stage(rig, src, d, frames[0], spec)
            strip = Image.new("RGBA", (frame * len(frames), frame))
            for i, f in enumerate(frames):
                if not cut:
                    sc.frame_set(f)
                if cut:
                    cut.pose(f, i == 0)
                    cut.window()
                elif src:
                    pin_root(src)
                    retarget(src, rig)
                else:
                    pin_root(rig)
                if stage:
                    (drink_pose if "stage" in spec else piano_pose)(rig, stage, i, len(frames))
                if spec.get("holdout") and not os.environ.get("WHOLE"):
                    weapon_window(seen or blade)
                p = os.path.join(tmp, "f.png")
                render_frame(rig, p)
                strip.paste(shrink(Image.open(p), sup), (i * frame, 0))
            if spec.get("lift"):
                strip = lifted(strip, *spec["lift"])
            if sup == 1:        # 256-colour PNG: ~5x smaller; a 2x set keeps its colours (T138: 256 banded its shading)
                strip = strip.quantize(256, method=Image.Quantize.FASTOCTREE)
            strip.save(os.path.join(out_dir, "%s_Body_%03d.png" % (anim, d)), optimize=True)
        print(name, anim, "%d frames x %d dirs" % (len(frames), len(dirs)), flush=True)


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


# ------------------------------------------------------------------ animals (T57)
# CC0 models on OpenGameArt: CDmir's deer, doe and rabbit, Teh_Bucket's boar and raven (credits in
# tiles/CREDITS.md). Each is a .blend with its own rig, textures packed in, and some clips; a clip a
# model lacks is posed in code ("pose"). Deltas are in the model's own armature axes (X sideways,
# Z up), so they do not depend on which way the animal faces.
OGA = "https://opengameart.org/sites/default/files/"
ANIMAL_DIR = os.path.join(CACHE, "animals")
ANIMALS = {
    "stag": {"blend": "deer1.blend", "ref": (["Body"], "z", 1.2), "fwd": (0, -1),     # 1.2 m at the shoulder
             "tex": {"Head": "head", "Body": "body", "Antlers": "deer-antlers.png", "Eye": (0.03, 0.02, 0.02)},
             "anims": {"Idle": {"clip": "Idle.000", "step": 8}, "Eat": {"clip": "Eat.001", "step": 8},
                       "Walk": {"clip": "Run", "step": 0.5}, "Run": {"clip": "Run", "step": 1}}},
    "hind": {"blend": "doe.blend", "ref": (["Body"], "z", 1.0), "fwd": (0, -1),       # 1.0 m
             "tex": {"body": "doe-body", "head": "doe-head", "Eye": (0.03, 0.02, 0.02)},
             "anims": {"Idle": {"clip": "Idle.000", "step": 8}, "Eat": {"clip": "Eat.001", "step": 8},
                       "Walk": {"clip": "Run", "step": 0.5}, "Run": {"clip": "Run", "step": 1}}},
    "boar": {"blend": "boar_0.blend", "ref": (None, "z", 0.9), "fwd": (0, 1),         # 0.9 m
             "tex": {"Material": "boar"},
             # T113: the near-black coat lifted to a grizzled grey-brown, a paler snout, mud up the legs, a dark
             # broken crest along the spine, a photographed pile's coarse grain (the art lead: "one flat near-black";
             # particle hair tried and dropped: at 45 px a crest of it reads as a fin)
             "grade": (0.5, 0.75, 3.0), "fur": ("curly_teddy_natural", 9.0, 1.0),
             "marks": [("Y", 0.84, 0.95, (0.45, 0.37, 0.33), 0.8, 0), ("Z", 0.32, 0.06, (0.24, 0.18, 0.12), 1.0, 7.0),
                       ("Z", 0.78, 0.97, (0.1, 0.085, 0.07), 0.75, 11.0)],
             "anims": {"Idle": {"clip": "default", "n": 16, "pose": {"rot": {"head": ((1, 0, 0), -4)}, "wave": "breathe"}},
                       "Eat": {"clip": "default", "n": 16, "pose": {"rot": {"head": ((1, 0, 0), -38), "body.002": ((1, 0, 0), -12)},
                                                                    "wave": "nod"}},
                       "Walk": {"clip": "walk", "step": 2}, "Run": {"clip": "walk", "step": 4}}},
    "hare": {"blend": "rabbit.blend", "ref": (["Rabbit"], "z", 0.3), "fwd": (0, -1),   # 0.3 m sitting
             "tex": {"Fur.001": "rabbot-skinn"}, "hide": ["Fur"],
             "anims": {"Idle": {"clip": "Sitting.000", "step": 8, "count": 16},
                       "Eat": {"clip": "Sitting.000", "n": 16, "pose": {"loc": {"IK_Head": (0, -1.5, -5.2), "IK_Spine.001": (0, -1.0, -2.8)},
                                                                       "wave": "nod"}},
                       "Walk": {"clip": "Jump", "step": 2}, "Run": {"clip": "Running", "step": 1}}},
    "rook": {"blend": "raven_0.blend", "ref": (None, "y", 0.45), "fwd": (0, 1), "ref_action": "stand",   # 0.45 m long
             "tex": {"raven_mat": "raven"},
             "tint": (0.30, 0.33, 0.45),
             "anims": {"Idle": {"clip": "stand", "n": 16, "pose": {"rot": {"Bone.001": ((0, 0, 1), 14)}, "wave": "look"}},
                       "Eat": {"clip": "stand", "n": 12, "pose": {"rot": {"Bone.001": ((1, 0, 0), -30)}, "wave": "peck"}},
                       "Walk": {"clip": "stand", "n": 8, "pose": {"loc": {"ROOT": (0, 0, 0.07)}, "wave": "hop"}},
                       "Run": {"clip": "fly", "step": 2}}},
}


# T80: "Boneman" by sandsound (CC0; the mesh is ScoutingNinja's "Dungeon Pack"): its .blend holds the
# rig and the mesh with idle and walk clips; the attack and dying clips are .md5anim files, which
# Blender can't read, so md5_* below skins the rig with them directly.
BONEMAN_URL = OGA + "boneman.zip"
MD5_DIR = os.path.join(ANIMAL_DIR, "boneman")
ANIMALS["skeleton"] = {
    "blend": "boneman.blend", "frame": 256, "feet": 160, "ref": (["Skeli"], "z", 1.8), "fwd": (1, 0),
    "md5": os.path.join(MD5_DIR, "boneman.md5mesh"), "tex": {"Skeli": "skeli"}, "tint": (0.85, 0.8, 0.68),
    "anims": {"Idle": {"md5": "idle", "step": 8}, "Run": {"md5": "running", "step": 6},
              "Attack": {"md5": "attack", "step": 5}, "Death": {"md5": "dying", "step": 4, "hold": 2}},
}


# T106: br-n518's "Fox" (CC0, OpenGameArt "Fox": 342 triangles, its own rig, idle, walk, run, bite, digging and death
# clips), drafted to replace fox.zip. Owner (T106): not as the monster (the many-tailed fox stays, "a completely
# different shape", a dungeon mob), but kept as an ordinary wild fox for the wood's animals (a later card), so it has
# the wildlife clips. Its painted orange coat is regraded to a muted brown ("grade": hue shift, saturation, value), its
# lower legs, ear tips and saddle darkened like a red fox's ("dark": by the mesh's rest coordinates, so the marks ride
# the rig), a photographed pile's grain over it ("fur"), smoothed by a subdivision after the armature. 1.05 m nose to
# tail. Not packed into the game yet.
ANIMALS["redfox"] = {
    "blend": "fox/fox.blend", "zip": "fox_source_v3.zip", "ref": (["Fox"], "y", 1.05), "fwd": (0, -1),
    "tex": {"MAT-Fox": "fox_diffuse.png"}, "grade": (0.495, 0.66, 0.5), "smooth": 1,
    "dark": {"below": (0.17, 0.27), "above": (0.88, 0.95), "rgb": (0.06, 0.047, 0.04),
             "saddle": {"z": (0.48, 0.66), "y": (0.26, 0.38, 0.6, 0.72), "k": 0.62}},
    "fur": ("curly_teddy_natural", 4.0, 0.9),       # a photographed pile's grain over the coat (art lead, draft 1)
    "anims": {"Idle": {"clip": "IDLE", "step": 1}, "Eat": {"clip": "DIGGING", "step": 1},
              "Walk": {"clip": "WALK", "step": 1}, "Run": {"clip": "RUN", "step": 1}},
}


# T113: the many-tailed fox, the dungeon mob (fox.zip retired), on T106's rig: its own tail folded away, seven
# modelled tails fanned behind (fox.zip's sprite), the coat a muted red, the game's clips by name: Idle, Run,
# Attack (BITE), Death, Appear (Idle fading in through embers). 256 px frames like the other monsters.
# T113b (the art lead on T113's draft 2: "one flat tan, no fur grain"; "a stiff, paddle-like fan"): the coat darker,
# the pile's grain coarser and stronger so it reads at sprite size, black stockings up to the knee, a dark muzzle and
# a darker underside (by the normal: "N"); the tails reworked (`tails`: tapering, tufted, crossing, darker below).
# Draft 2 (the art lead on draft 1: "a splayed hand", "no fur grain", "muddy", "a plain sausage"): each tail its own
# pose and length ("pose"), the roots spread over the rump; tufts bigger; the body's outline ragged ("ruff": a UV
# Voronoi displacement, metres and cell size) over a finer subdivision; the coat lighter and warmer, the stockings to
# the elbow, a larger dark muzzle; the ears taller and the chest and haunch fuller (`reshape`, before the rig).
# Its metres halved (3.0 to 1.5 m nose to the old tail's tip, the tails 0.85 m): T113 drafted it at fox.blend's 50%
# render size, so this keeps the drafted size now that every render is at 100% (`setup_render`).
# Drafts 5-6 (the art lead: "a star of straight tails", "a tube body", "tan, not rust"): the tails arcs (`tails`
# "pose"), the forequarters lifted ("lift"), a pointed muzzle ("muzzle") and ears ("ear_point"), eyes (`eyes`), the
# hue toward rust, patches, matting and mud. Owner on draft 6: its coat may pass the 0.45 character limit.
# Drafts 7-8 (the art lead: "smooth clay tubes", "the grain unseen at 1x"): hair strands on the tails (`tail_hair`), fur on
# the body (`body_fur`, the coat baked to its UVs), no denoiser, embers in Appear (`embers`); art lead PASS on draft 8.
# Owner on draft 8: "Stop, keep fox.zip": never packed (PLAN's T113b says how to use it later).
ANIMALS["fox"] = dict(
    ANIMALS["redfox"], frame=256, feet=160, ref=(["Fox"], "y", 2.25), grade=(0.49, 1.0, 0.64),
    fur=("curly_teddy_natural", (1.5, 0.8), 0.45, 1.4), smooth=2, ruff=(0.06, 0.03), eyes=(0.5, 0.03, 0.032),
    shape={"ears": (0.8, 1.75), "ear_point": 0.7, "legs": (0.34, 1.4, 0.02), "lift": (0.4, 0.08),
           "head": (0.3, 0.15, 0.16), "muzzle": (0.15, 0.3, 0.17, 1.12),
           "bulk": [(0.22, 0.05, 0.7, 0.9), (0.33, 0.08, 1.25, 1.6), (0.47, 0.07, 0.6, 0.65), (0.6, 0.08, 0.95, 0.95)]},
    dark={"below": (0.24, 0.4), "above": (0.9, 0.98), "rgb": (0.08, 0.06, 0.05),
          "saddle": {"z": (0.48, 0.66), "y": (0.26, 0.38, 0.6, 0.72), "k": 0.85}},
    marks=[("Y", 0.06, 0.015, (0.04, 0.03, 0.028), 1.0, 0),
           ("Y", 0.3, 0.2, (0.86, 0.8, 0.7), 1.0, 0, ("Z", 0.66, 0.5), ("Y", 0.1, 0.18)),
           ("Y", 0.16, 0.08, (0.86, 0.8, 0.7), 0.75, 0, ("Z", 0.62, 0.5)),
           ("N", 0.6, 0.05, (0.2, 0.11, 0.07), 0.55, 0), ("N", -0.15, -0.55, (0.62, 0.55, 0.44), 0.8, 0),
           ("Z", -1.0, 0.0, (0.24, 0.14, 0.09), 0.35, 5.0), ("Z", 0.12, 0.01, (0.36, 0.3, 0.23), 0.85, 8.0),
           ("Z", 0.48, 0.32, (0.14, 0.09, 0.06), 0.55, 14.0)],
    tails={"n": 7, "radius": 0.11, "sway": 5, "spread": (0.26, 0.1),
           # draft 6 (the art lead on draft 5: "a star of fat fingers", "let a few droop or trail"): (length m, azimuth
           # at root and tip from straight back, elevation at root and tip, girth, S wave): longer arcs tapering to a
           # soft hairy point, two drooping to trail behind, roots spread over the rump; none straight up
           # draft 7 (the art lead on draft 6: "fanned at near-equal angles"): lengths, girths and curls varied
           # more, the fifth sweeping across the second and fourth, the sixth and seventh trailing low
           "pose": [(1.8, (10, 55), (70, 5), 1.25, 0), (1.3, (-5, -30), (62, 10), 0.8, -10),
                    (1.55, (40, 70), (45, -15), 1.0, 12), (1.7, (-25, -95), (55, -12), 1.15, -6),
                    (1.25, (24, -22), (38, -25), 0.75, 8), (1.45, (-55, -80), (30, -30), 0.9, 0),
                    (1.6, (65, 125), (22, -28), 1.0, -8)],
           "root": (0.34, 0.17, 0.08), "coat": (0.7, 0.38, 0.16), "tip": (0.9, 0.84, 0.72),
           "ramp": ((0.25, "coat"), (0.55, "coat"), (0.72, "mid"), (0.86, "tip")),
           "under": (0.2, 0.1, 0.05), "grain": 1.5, "contrast": 1.3,
           # draft 7 (the art lead on draft 6: "smooth clay tubes"): a slimmer, darker core under hair strands
           "core": (0.5, 0.75), "core_r": 0.7,
           "hair": {"count": 3000, "per_lock": 10, "lock_r": 0.025, "clump": 0.75, "points": 6,
                    "len": (0.45, 0.24), "lift": (15, 40), "tip_lift": (2, 9), "fly_lift": (35, 75), "brush": 0.86,
                    "tip_k": 1.2, "fly": 0.08, "fly_k": 1.4, "jit": 0.12, "lay": 0.22, "droop": 0.08,
                    "radius": 0.005, "depth": (0.55, 1.35), "tone": (0.78, 1.2), "rough": 0.5, "cream": 0.8}},
    samples=32,
    # draft 7: the body's coat as hair (`body_fur`): metres, weights by region, the lie back and down
    coat_hair={"count": 3500, "children": 10, "length": 0.2, "flank": 0.5, "head": 0.55, "ear": 0.3, "paw": 0.15,
               "thigh": 0.6, "down": 0.3, "normal": 0.75, "lay": 0.8, "random": 0.2, "clump": 0.45,
               "rough": 0.006, "fly": 0.015, "radius": 0.005, "depth": (0.66, 1.35), "tone": (0.84, 1.15)},
    embers=(70, 0.014, 0.5),
    anims={"Idle": {"clip": "IDLE", "step": 2}, "Run": {"clip": "RUN", "step": 1},
           "Attack": {"clip": "BITE", "step": 1, "to_end": True}, "Death": {"clip": "DEATH", "step": 2, "to_end": True, "hold": 3},
           "Appear": {"clip": "IDLE", "step": 1, "count": 14, "appear": True}})


# T138: the dungeons' own monsters, CDmir's (Čestmír Dammer, www.kelgar.org) CC0 models on OpenGameArt, rigged and
# animated with their textures packed (the squirrel's beside its .blend in the zip). Their old materials hold no texture
# nodes, so `apply_textures` rebuilds them on their images ("uv": the mesh's UV map). Real size by "ref"; every one faces
# -Y. The game's names are data/monster_types.gd's, never the files'.
def wound(kind):
    """The blow of one of CDmir's with its own wind-up (tools/windup.py `beast`)."""
    c = getattr(windup, kind.upper())
    return {"clip": c["stand"], "n": c["frames"], "wind": kind}


def struck(kind, stand):
    """The flinch of one of CDmir's (2026-12-26; tools/flinch.py `beast`), from the first frame of the clip he stands in."""
    return {"clip": stand, "n": getattr(flinch, kind.upper())["frames"], "struck": kind}


ANIMALS["rat"] = {          # "Evil Giant Rat": the Warrens' Deep Runs and Cinder Galleries; 0.6 m at the back
    "blend": "rat_2.blend", "frame": 256, "feet": 160, "super": 2, "ref": (["Body"], "z", 0.6), "fwd": (0, -1), "ref_action": "Stand",
    "tex": {"body": "rat-body", "head": "rat-head", "head.001": (0.03, 0.02, 0.02), "Teeth": (0.62, 0.56, 0.44)},
    "hide": ["Hair"], "grade": (0.5, 0.85, 1.2), "tint": (1.0, 0.87, 0.74),       # draft 1: the pink tail and ears muted
    # the art lead ("clean toys", "the tail long and pale", "more grime and wet matting"): a pile's grain, grime in large
    # patches, mud up the legs, the bare tail near black from its root (Generated y: 0 at the nose, the tail from ~0.5)
    "fur": ("curly_teddy_natural", 5.0, 1.0, 1.9),
    "marks": [("Y", 0.42, 0.5, (0.07, 0.06, 0.05), 1.0, 0), ("Z", -1.0, 0.0, (0.1, 0.085, 0.07), 0.45, 3.5),
              ("Z", 0.35, 0.06, (0.16, 0.12, 0.08), 0.5, 7.0), ("Z", -1.0, 0.0, (0.36, 0.3, 0.24), 0.45, 9.0),
              ("N", 0.1, -0.5, (0.46, 0.4, 0.33), 0.6, 0)],   # draft 5 (Weatherby): grime eased, mottles, a pale belly
    "anims": {"Idle": {"clip": "Idle.001", "step": 6}, "Run": {"clip": "Run", "step": 1},
              "Attack": wound("rat"),
              "Death": {"clip": "Die", "step": 2, "to_end": True, "hold": 3},
              "Hit": struck("rat", "Idle.001")},
}
ANIMALS["squirrel"] = {     # "Undead Squirrel": the Ossuary; 0.9 m sitting up
    "blend": "squirrel/squirrel-anim.blend", "zip": "undeadsquirrell.zip", "frame": 256, "feet": 160, "super": 2,
    "ref": (["Squirrel"], "z", 0.9), "fwd": (0, -1), "ref_action": "Stand", "uv": "UV-Head",
    "tex": {"Body": "Body", "Head": "Head", "Ear-Hair": "Head"},
    "grade": (0.5, 0.45, 0.85), "tint": (0.88, 0.92, 0.76),      # draft 1 "a healthy red squirrel": rotted, grey-brown
    # the art lead ("nothing reads as undead"): bare, bone-pale hide and near-black rot in large patches, a matted grain
    "fur": ("curly_teddy_natural", 5.0, 1.0, 1.8),
    "marks": [("Z", -1.0, 0.0, (0.72, 0.67, 0.56), 1.0, 2.6), ("Z", -1.0, 0.0, (0.06, 0.05, 0.04), 0.9, 2.0),
              ("Z", -1.0, 0.0, (0.34, 0.1, 0.08), 0.75, 6.0), ("Z", -1.0, 0.0, (0.3, 0.36, 0.18), 0.55, 9.0)],
    # owner, draft 6: "Squirrel way to boring": open wounds and mould in the coat (above), the bushy tail drawn in to a
    # bare rope over its bones, rib tips through both flanks, a cold glow in the eyes
    "thin": ("Tail", 0.3), "glow_eyes": ("Head", 0.7, 0.02, (0.62, 0.95, 0.68), 8.0),
    "avoid": "Tail", "growths": [("spurs", ["Backbone", "Backbone.001"], 4, 0.1, (0.82, 0.78, 0.66), 0.5, (1, 0, 0.2)),
                                 ("spurs", ["Backbone", "Backbone.001"], 4, 0.1, (0.82, 0.78, 0.66), 0.5, (-1, 0, 0.2))],
    "anims": {"Idle": {"clip": "Idle.002", "step": 3}, "Run": {"clip": "Run", "step": 1},
              "Attack": wound("squirrel"),
              "Death": {"clip": "Die.000", "step": 1, "to_end": True, "hold": 3},
              "Hit": struck("squirrel", "Idle.002")},
}
ANIMALS["limule"] = {       # "Swamp Limule": the Drowned Crypts and the Sunken Nave; 2.2 m nose to tail spike
    "blend": "limule-final.blend", "frame": 256, "feet": 160, "super": 2, "ref": (["Limule-Predator"], "y", 2.2), "fwd": (0, -1),
    "ahead": 0.68,      # metres its shell's middle stands ahead of the whole's, tail and all: the shell goes on the tile, over its shadow
    "ref_action": "Idle", "tex": {"Material": "lim_tex_by_designandshine-ch.png"}, "grade": (0.5, 0.7, 0.95),   # no purple
    # the art lead ("no wet sheen, no silt"): a wet shell, silt and weed in large patches on what faces up (the normal)
    "thin": (("Back.004", "Back.005"), 2.6),      # T197: its whip was a hair; now it is seen
    "rough": 0.18, "marks": [("N", 0.4, 0.85, (0.38, 0.35, 0.28), 0.95, 3.5), ("N", 0.5, 0.9, (0.1, 0.17, 0.06), 0.8, 5.0)],
    "anims": {"Idle": {"clip": "Idle", "n": 12, "pose": {"loc": {"IK_tail": (1.2, 0, 0)}, "wave": "look"}},   # a still pose: the tail sways
              "Run": {"clip": "Forward", "step": 2},
              "Attack": wound("limule"),
              "Death": {"clip": "Idle", "n": 10, "fall": ("y", 180, 8), "hold": 3},     # its OnBack starts flipped
              "Hit": struck("limule", "Idle")},
}
def both_ways(entries):
    """T138: every row of spurs cast from behind (side y > 0) cast again from the front, so they stand out of the chest
    as from the back."""
    return entries + [e[:6] + ((e[6][0], -e[6][1], e[6][2]),) for e in entries if e[0] == "spurs" and len(e) > 6 and e[6][1] > 0]


ANIMALS["mudeater"] = {     # "Mudeater", a hunched man: the Drowned Crypts and the Sunken Nave; 1.75 m stood straight
    "blend": "mudeater.blend", "frame": 256, "feet": 160, "super": 2, "ref": (["Body"], "z", 1.75), "fwd": (0, -1),
    "ref_action": "Stand", "uv": "UVTex", "hide": ["MHJaw"],
    "tex": {"MmudeaterSkin.001": "caucasian-male-young.png.001", "MmudeaterShortsleeveMat": "shirt", "Bags": "Bags",
            "Hair": "hair-color.png.001"},
    # draft 1 "a young man in a T-shirt": grey with silt; the art lead ("near-black", "an ordinary clothed man, not caked
    # in silt"): lighter, a dried mud's cracked grain over all of him, caked to the waist, pale dried silt in large patches
    "grade": (0.5, 0.95, 1.25), "tint": (0.96, 0.9, 0.76), "fur": ("dry_mud_field_001", 2.5, 1.0, 2.2),
    "marks": [("Z", 0.55, 0.12, (0.55, 0.4, 0.2), 1.0, 4.0), ("Z", -1.0, 0.0, (0.62, 0.55, 0.36), 0.85, 2.4),
              ("Z", -1.0, 0.0, (0.2, 0.19, 0.15), 0.35, 6.0),
              ("Z", -1.0, 0.0, (0.24, 0.36, 0.13), 0.6, 7.0), ("Z", -1.0, 0.0, (0.52, 0.26, 0.12), 0.45, 5.0)],
    # owner, draft 7: "More colour on salt grubbler": ochre silt, green weed streaks and rust stains, more saturation;
    # draft 8: "Some spikes on the normal grubber, more on the rare grubber": shell shards out of his back; draft 9:
    # "Mirror the spikes on front and back" (`both_ways`)
    "growths": both_ways([("spurs", ["spine3", "spine4"], 2, 0.15, (0.66, 0.6, 0.48), 0.5, (0, 1, 0.4))]),
    "anims": {"Idle": {"clip": "Idle.Submissive.000", "step": 8}, "Run": {"clip": "Walk.Male.L", "step": 3},
              "Attack": wound("mudeater"),
              "Death": {"clip": "Idle.Submissive.000", "n": 10, "fall": ("x", 90, 8), "hold": 3},   # no clip for it
              "Hit": struck("mudeater", "Idle.Submissive.000")},
}
# T138's rare kinds (owner, draft 4: "a rare/semi rare version of each slight larger with extra detail"): an elite of
# these kinds draws its own set (`data/monster_types.gd` "elite_set"; the game draws an elite 1.15x), the same body with
# growths (`growths`: (kind, bones, per bone, metres, colour, roughness[, the side the rays come from])).
ANIMALS["rat_rare"] = dict(ANIMALS["rat"], growths=[
    ("spurs", ["Hip", "Backbone", "Backbone.001", "Backbone.002"], 2, 0.13, (0.6, 0.57, 0.5), 0.6)])
ANIMALS["squirrel_rare"] = dict(ANIMALS["squirrel"], growths=ANIMALS["squirrel"]["growths"] + [
    ("spurs", ["Backbone", "Backbone.001", "Neck"], 3, 0.13, (0.84, 0.79, 0.66), 0.5, (0, 1, 0.5))])
ANIMALS["limule_rare"] = dict(ANIMALS["limule"], growths=[
    ("crust", ["Back", "Back.001", "Back.002", "Back.003"], 4, 0.12, (0.5, 0.49, 0.45), 0.95),
    ("spurs", ["Back"], 3, 0.15, (0.34, 0.31, 0.24), 0.35)])
ANIMALS["mudeater_rare"] = dict(ANIMALS["mudeater"], growths=both_ways([
    ("crust", ["spine3", "spine4", "shoulder_L", "shoulder_R"], 6, 0.09, (0.56, 0.51, 0.41), 0.9, (0, 1, 0.6)),
    ("spurs", ["spine1", "spine2", "spine3", "spine4"], 3, 0.22, (0.7, 0.66, 0.56), 0.5, (0, 1, 0.4)),
    ("spurs", ["shoulder_L", "shoulder_R"], 2, 0.17, (0.7, 0.66, 0.56), 0.5, (0, 1, 0.9)),
    ("spurs", ["upperarm_L", "upperarm_R", "forearm_L", "forearm_R"], 2, 0.11, (0.66, 0.6, 0.48), 0.5, (0, 1, 0.3))]))


def reshape(meshes, shape):
    """T113b: the low-poly fox given a fox's shape before the rig moves it (rest coordinates, 0-1 over the mesh's
    bounds like Generated): "ears" (from, k) stretches everything above a height upward; "bulk" [(y, half width,
    kx, kz)] widens the body round a place along it (the chest, the haunch) and deepens it below the spine, never
    the legs. T113b draft 3: "legs" (top, k) draws the legs out below a height; "head" (from, to, lift) raises the
    head and neck in front of a place along the body, above the legs. Draft 5: "lift" (y, k) raises the forequarters
    in front of y, the legs drawn out under them (the paws stay); "muzzle" (to, k at the nose, cheeks' y, k) narrows
    the snout to a point and fills the cheeks behind it."""
    for o in meshes:
        vs = o.data.vertices
        lo = [min(v.co[i] for v in vs) for i in range(3)]
        hi = [max(v.co[i] for v in vs) for i in range(3)]
        zs = lo[2] + 0.56 * (hi[2] - lo[2])           # the spine's height
        G = []
        for v in vs:
            g = [(v.co[i] - lo[i]) / (hi[i] - lo[i]) for i in range(3)]
            G.append(g)
            if "head" in shape:       # draft 3: the head held up on a neck (the art lead: "a log body")
                y0, y1, k = shape["head"]
                v.co.z += k * (hi[2] - lo[2]) * (1 - _smooth(g[1], y1, y0)) * _smooth(g[2], 0.36, 0.5)
            if "legs" in shape and g[2] < shape["legs"][0]:     # draft 3: longer legs, fox.zip's stance
                if len(shape["legs"]) > 2:      # draft 4: thicker, along each vertex's normal
                    v.co += v.normal * shape["legs"][2] * (hi[2] - lo[2]) * (1 - _smooth(g[2], 0.26, shape["legs"][0]))
                z0 = lo[2] + shape["legs"][0] * (hi[2] - lo[2])
                v.co.z = z0 - (z0 - v.co.z) * shape["legs"][1]
            if "lift" in shape:       # draft 5: longer front legs: the chest and head raised over paws that stay put
                y1, k = shape["lift"]
                top = lo[2] + shape["legs"][0] * (hi[2] - lo[2]) if "legs" in shape else zs
                v.co.z += k * (hi[2] - lo[2]) * (1 - _smooth(g[1], y1 - 0.1, y1 + 0.05)) * min(1.0, max(0.0, (v.co.z - lo[2]) / (top - lo[2])))
            if "ears" in shape and g[2] > shape["ears"][0]:
                z0 = lo[2] + shape["ears"][0] * (hi[2] - lo[2])
                v.co.z = z0 + (v.co.z - z0) * shape["ears"][1]
            for y, hw, kx, kz in shape.get("bulk", []):
                w = max(0.0, 1 - ((g[1] - y) / hw) ** 2) * _smooth(g[2], 0.28, 0.4)
                if w > 0 and g[2] < 0.75:
                    v.co.x *= 1 + (kx - 1) * w
                    if v.co.z < zs:
                        v.co.z = zs + (v.co.z - zs) * (1 + (kz - 1) * w)
        if "muzzle" in shape:     # draft 6: the snout narrowed and lowered to a point, fuller cheeks behind it
            ye, kt, yc, kc = shape["muzzle"]
            sn = [v.co.z for v, g in zip(vs, G) if g[1] < ye and g[2] > 0.4]
            zc = sum(sn) / max(1, len(sn))
            for v, g in zip(vs, G):
                if g[2] > 0.4:
                    k = kt + (1 - kt) * _smooth(g[1], 0.0, ye)
                    v.co.x *= k * (1 + (kc - 1) * max(0.0, 1 - ((g[1] - yc) / 0.05) ** 2))
                    v.co.z = zc + (v.co.z - zc) * (0.4 + 0.6 * k)
        if "ear_point" in shape:  # draft 6: the ears drawn to points (the art lead: "block ears")
            ear = [v for v, g in zip(vs, G) if g[2] > shape["ears"][0]]
            xm, ym = sum(v.co.x for v in ear) / len(ear), sum(v.co.y for v in ear) / len(ear)
            z0, z1 = min(v.co.z for v in ear), max(v.co.z for v in ear)
            for v in ear:
                k = 1 - shape["ear_point"] * (v.co.z - z0) / (z1 - z0)
                v.co.x, v.co.y = xm + (v.co.x - xm) * k, ym + (v.co.y - ym) * k
        o.data.update()


def coat_grade(meshes, grade, dark, fur=None, marks=None, uv_name="UVMap"):
    """T106: the coat's texture through Hue/Saturation/Value, then darkened below and above given rest heights
    (Generated z, 0 at the paws, 1 at the ear tips: generated coordinates ignore the armature), a darker saddle over
    the back (Generated y: 0 at the nose), and a photographed pile's grain laid over it ("fur": its luminance about
    its mean, overlay and bump)."""
    h, s, v = grade
    seen = set()
    for o in meshes:
        for slot in o.material_slots:
            nt = slot.material.node_tree
            img = next((n for n in nt.nodes if n.type == "TEX_IMAGE"), None)
            if img is None or slot.material.name in seen:   # T138: a flat colour (the rat's teeth) left as it is; a
                continue                                    # material several meshes share graded once, not once each
            seen.add(slot.material.name)
            bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
            hsv = nt.nodes.new("ShaderNodeHueSaturation")
            hsv.inputs["Hue"].default_value, hsv.inputs["Saturation"].default_value, hsv.inputs["Value"].default_value = h, s, v
            nt.links.new(img.outputs["Color"], hsv.inputs["Color"])
            out = hsv.outputs["Color"]
            if dark:
                tc = nt.nodes.new("ShaderNodeTexCoord")
                sep = nt.nodes.new("ShaderNodeSeparateXYZ")
                nt.links.new(tc.outputs["Generated"], sep.inputs["Vector"])
                lo = nt.nodes.new("ShaderNodeMapRange")          # 1 at the paws, 0 above the stockings
                lo.inputs["From Min"].default_value, lo.inputs["From Max"].default_value = dark["below"][1], dark["below"][0]
                hi = nt.nodes.new("ShaderNodeMapRange")          # 1 at the ear tips
                hi.inputs["From Min"].default_value, hi.inputs["From Max"].default_value = dark["above"]
                for n in (lo, hi):
                    n.interpolation_type = "SMOOTHSTEP"
                    nt.links.new(sep.outputs["Z"], n.inputs["Value"])
                add = nt.nodes.new("ShaderNodeMath")
                add.operation, add.use_clamp = "ADD", True
                nt.links.new(lo.outputs["Result"], add.inputs[0])
                nt.links.new(hi.outputs["Result"], add.inputs[1])
                mix = nt.nodes.new("ShaderNodeMix")
                mix.data_type = "RGBA"
                mix.inputs["B"].default_value = (*[c ** 2.2 for c in dark["rgb"]], 1)
                nt.links.new(add.outputs["Value"], mix.inputs["Factor"])
                nt.links.new(out, mix.inputs["A"])
                out = mix.outputs["Result"]
                if "saddle" in dark:
                    sd = dark["saddle"]
                    sep_y = []
                    for a0, a1, comp in ((sd["z"][0], sd["z"][1], "Z"), (sd["y"][0], sd["y"][1], "Y"), (sd["y"][3], sd["y"][2], "Y")):
                        n = nt.nodes.new("ShaderNodeMapRange")
                        n.interpolation_type = "SMOOTHSTEP"
                        n.inputs["From Min"].default_value, n.inputs["From Max"].default_value = a0, a1
                        nt.links.new(sep.outputs[comp], n.inputs["Value"])
                        sep_y.append(n)
                    m1 = nt.nodes.new("ShaderNodeMath"); m1.operation = "MULTIPLY"
                    m2 = nt.nodes.new("ShaderNodeMath"); m2.operation = "MULTIPLY"
                    nt.links.new(sep_y[0].outputs["Result"], m1.inputs[0]); nt.links.new(sep_y[1].outputs["Result"], m1.inputs[1])
                    nt.links.new(m1.outputs["Value"], m2.inputs[0]); nt.links.new(sep_y[2].outputs["Result"], m2.inputs[1])
                    mul = nt.nodes.new("ShaderNodeMix")
                    mul.data_type, mul.blend_type = "RGBA", "MULTIPLY"
                    mul.inputs["B"].default_value = (sd["k"],) * 3 + (1,)
                    nt.links.new(m2.outputs["Value"], mul.inputs["Factor"])
                    nt.links.new(out, mul.inputs["A"])
                    out = mul.outputs["Result"]
            for comp, a0, a1, rgb, k, ns, *also in marks or []:    # T113: (axis, from, to, colour, strength, noise scale)
                tc2, sp = nt.nodes.new("ShaderNodeTexCoord"), nt.nodes.new("ShaderNodeSeparateXYZ")
                nt.links.new(tc2.outputs["Generated"], sp.inputs["Vector"])
                if comp == "N":     # T113b: the normal's z (world space), so an underside darkens however it moves
                    geo, sp = nt.nodes.new("ShaderNodeNewGeometry"), nt.nodes.new("ShaderNodeSeparateXYZ")
                    nt.links.new(geo.outputs["Normal"], sp.inputs["Vector"])
                    comp = "Z"
                mr = nt.nodes.new("ShaderNodeMapRange")
                mr.interpolation_type = "SMOOTHSTEP"
                mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = a0, a1
                mr.inputs["To Max"].default_value = k
                nt.links.new(sp.outputs[comp], mr.inputs["Value"])
                fac = mr.outputs["Result"]
                for c2, b0, b1 in also:     # T113b draft 4: and a second axis (the chest: in front and low)
                    m2 = nt.nodes.new("ShaderNodeMapRange")
                    m2.interpolation_type = "SMOOTHSTEP"
                    m2.inputs["From Min"].default_value, m2.inputs["From Max"].default_value = b0, b1
                    nt.links.new(sp.outputs[c2], m2.inputs["Value"])
                    both = nt.nodes.new("ShaderNodeMath")
                    both.operation = "MULTIPLY"
                    nt.links.new(fac, both.inputs[0]); nt.links.new(m2.outputs["Result"], both.inputs[1])
                    fac = both.outputs["Value"]
                if ns:      # broken up by noise, so a mark is patches, not a band
                    nz = nt.nodes.new("ShaderNodeTexNoise")
                    nz.inputs["Scale"].default_value, nz.inputs["Detail"].default_value = ns, 4.0
                    nt.links.new(tc2.outputs["Generated"], nz.inputs["Vector"])
                    br = nt.nodes.new("ShaderNodeMapRange")
                    br.inputs["From Min"].default_value, br.inputs["From Max"].default_value = 0.35, 0.6
                    nt.links.new(nz.outputs["Fac"], br.inputs["Value"])
                    mm = nt.nodes.new("ShaderNodeMath")
                    mm.operation, mm.use_clamp = "MULTIPLY", True
                    nt.links.new(fac, mm.inputs[0])
                    nt.links.new(br.outputs["Result"], mm.inputs[1])
                    fac = mm.outputs["Value"]
                mx = nt.nodes.new("ShaderNodeMix")
                mx.data_type = "RGBA"
                mx.inputs["B"].default_value = _lin(rgb)
                nt.links.new(fac, mx.inputs["Factor"])
                nt.links.new(out, mx.inputs["A"])
                out = mx.outputs["Result"]
            if fur:
                asset, scale, k, *more = fur        # T113b: a 4th number steepens the grain (contrast about its mean)
                det = nt.nodes.new("ShaderNodeTexImage")
                det.image = bpy.data.images.load(fur_detail(asset))
                det.image.colorspace_settings.name = "Non-Color"
                uv = nt.nodes.new("ShaderNodeUVMap"); uv.uv_map = uv_name       # T138: the spec's "uv"
                sx, sy = scale if isinstance(scale, tuple) else (scale, scale)     # T113b: (u, v): drawn out along v
                mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (sx, sy, 1)
                nt.links.new(uv.outputs["UV"], mp.inputs["Vector"]); nt.links.new(mp.outputs["Vector"], det.inputs["Vector"])
                grain = grain_contrast(nt, det.outputs["Color"], more[0] if more else 1.0)
                ov = nt.nodes.new("ShaderNodeMix")
                ov.data_type, ov.blend_type = "RGBA", "OVERLAY"
                ov.inputs["Factor"].default_value = k
                nt.links.new(out, ov.inputs["A"]); nt.links.new(grain, ov.inputs["B"])
                out = ov.outputs["Result"]
                bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.35 if not more else 0.6
                nt.links.new(grain, bump.inputs["Height"]); nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
            nt.links.new(out, bsdf.inputs["Base Color"])


def grain_contrast(nt, sock, c):
    """T113b: a grain socket (0.5 = no change) with its contrast about 0.5 multiplied by c, clamped."""
    if c == 1.0:
        return sock
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.clamp = True
    mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = 0.5 - 0.5 / c, 0.5 + 0.5 / c
    nt.links.new(sock, mr.inputs["Value"])
    return mr.outputs["Result"]


def fur_detail(asset):
    """A CC0 Poly Haven pile's luminance about its mean (0.5 = no change), cached as a PNG for an overlay."""
    path = os.path.join(CACHE, "furdetail_%s.png" % asset)
    if not os.path.exists(path):
        from polyhaven import photo
        import numpy as np
        lum = np.asarray(photo(asset).convert("L"), dtype=np.float32) / 255.0
        Image.fromarray(np.clip(0.5 + 1.2 * (lum - lum.mean()), 0, 1).__mul__(255).astype(np.uint8)).save(path)
    return path


def md5_quat(x, y, z):
    t = 1.0 - x * x - y * y - z * z
    return Quaternion((-math.sqrt(t) if t > 0 else 0.0, x, y, z))


def md5_tokens(path):
    import re
    return re.sub(r"//[^\n]*", "", open(path).read())


def md5_bind(path):
    """The mesh file's joints: name -> (parent index, world matrix) in file order."""
    import re
    txt = md5_tokens(path)
    body = txt[txt.index("joints {") + 8:]
    body = body[:body.index("}")]
    out = []
    for m in re.finditer(r'"([^"]+)"\s+(-?\d+)\s+\(([^)]*)\)\s+\(([^)]*)\)', body):
        p = [float(v) for v in m.group(3).split()]
        q = [float(v) for v in m.group(4).split()]
        out.append((m.group(1), int(m.group(2)), Matrix.Translation(p) @ md5_quat(*q).to_matrix().to_4x4()))
    return out


def md5_anim(path):
    """The anim file's frames as lists of world matrices (parent-relative data composed down the hierarchy)."""
    import re
    txt = md5_tokens(path)
    def block(name):
        i = txt.index(name + " {") + len(name) + 2
        return txt[i:txt.index("}", i)]
    hier = [(int(a), int(b), int(c)) for a, b, c in re.findall(r'"[^"]+"\s+(-?\d+)\s+(\d+)\s+(\d+)', block("hierarchy"))]
    base = [[float(v) for v in m.split()] for m in re.findall(r"\(([^)]*)\)", block("baseframe"))]
    base = [base[i] + base[i + 1] for i in range(0, len(base), 2)]
    frames = []
    for m in re.finditer(r"frame \d+ \{([^}]*)\}", txt):
        frames.append([float(v) for v in m.group(1).split()])
    out = []
    for fr in frames:
        world = []
        for j, (par, flags, start) in enumerate(hier):
            c = list(base[j])
            k = 0
            for bit in range(6):
                if flags & (1 << bit):
                    c[bit] = fr[start + k]
                    k += 1
            m = Matrix.Translation(c[:3]) @ md5_quat(*c[3:]).to_matrix().to_4x4()
            world.append(world[par] @ m if par >= 0 else m)
        out.append(world)
    return out


def md5_pose(rig, bind, world, A):
    """Skins the rig: each bone moves by (animated joint) x (bind joint)^-1, whatever the bone's own roll."""
    Ai = A.inverted()      # A: the rig's world matrix as loaded, which is the md5 file's space
    rest = {b.name: b.matrix_local.copy() for b in rig.data.bones}
    P = {}
    for (name, par, bm), w in zip(bind, world):
        pb = rig.pose.bones[name]
        P[name] = Ai @ (w @ bm.inverted()) @ A @ rest[name]
        if pb.parent:
            basis = (rest[pb.parent.name].inverted() @ rest[name]).inverted() @ P[pb.parent.name].inverted() @ P[name]
        else:
            basis = rest[name].inverted() @ P[name]
        pb.rotation_mode = "QUATERNION"
        pb.matrix_basis = basis


def fetch_animals(names=None):
    """Downloads the .blend files of the sets `names` (None: all) the first time (OpenGameArt wants a browser-ish
    user agent)."""
    os.makedirs(ANIMAL_DIR, exist_ok=True)
    specs = [ANIMALS[n] for n in (names or ANIMALS) if n in ANIMALS]
    if any(s["blend"] == "boneman.blend" for s in specs) and not os.path.exists(MD5_DIR):
        z = os.path.join(ANIMAL_DIR, "boneman.zip")
        req = urllib.request.Request(BONEMAN_URL, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=300) as r, open(z, "wb") as f:
            f.write(r.read())
        with zipfile.ZipFile(z) as zf:
            zf.extractall(ANIMAL_DIR)
        import shutil
        shutil.copy(os.path.join(MD5_DIR, "boneman_running.blend"), os.path.join(ANIMAL_DIR, "boneman.blend"))
    for spec in specs:
        path = os.path.join(ANIMAL_DIR, spec["blend"])
        if spec["blend"] == "boneman.blend":
            continue
        if "zip" in spec and not os.path.exists(path):      # T106: the fox comes zipped with its textures
            z = os.path.join(ANIMAL_DIR, spec["zip"])
            req = urllib.request.Request(OGA + spec["zip"], headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=300) as r, open(z, "wb") as f:
                f.write(r.read())
            with zipfile.ZipFile(z) as zf:
                zf.extractall(os.path.dirname(path), [n for n in zf.namelist() if n.endswith((".blend", ".png"))])
            continue
        if not os.path.exists(path):
            req = urllib.request.Request(OGA + spec["blend"], headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=300) as r, open(path, "wb") as f:
                f.write(r.read())


def world_bbox(meshes):
    """Min and max corner of the evaluated meshes in world space."""
    dg = bpy.context.evaluated_depsgraph_get()
    lo, hi = Vector((1e9,) * 3), Vector((-1e9,) * 3)
    for o in meshes:
        e = o.evaluated_get(dg)
        me = e.to_mesh()
        for v in me.vertices:
            w = e.matrix_world @ v.co
            lo = Vector(min(a, b) for a, b in zip(lo, w))
            hi = Vector(max(a, b) for a, b in zip(hi, w))
        e.to_mesh_clear()
    return lo, hi


def tint_materials(meshes, rgb):
    """Multiplies every image texture by a colour (the rook's blue-black)."""
    lin = tuple(c ** 2.2 for c in rgb)
    seen = set()
    for o in meshes:
        for slot in o.material_slots:
            if slot.material.name in seen:      # T138: a material several meshes share is tinted once, not once each
                continue
            seen.add(slot.material.name)
            nt = slot.material.node_tree
            for n in list(nt.nodes):
                if n.type == "TEX_IMAGE":
                    mix = nt.nodes.new("ShaderNodeMix")
                    mix.data_type = "RGBA"
                    mix.blend_type = "MULTIPLY"
                    mix.inputs["Factor"].default_value = 1.0
                    mix.inputs["B"].default_value = (*lin, 1)
                    for l in list(n.outputs["Color"].links):
                        to = l.to_socket
                        nt.links.remove(l)
                        nt.links.new(mix.outputs["Result"], to)
                    nt.links.new(n.outputs["Color"], mix.inputs["A"])


def apply_textures(tex, uv_name="UVMap", rough=0.85):
    """The old materials carry no texture nodes: rebuild each as a Principled shader on its image
    (or a flat colour), through the mesh's UV map ("UVMap" unless the spec's "uv" names another, T138).
    CHAR_GREY=1 (T138, PLAN's "Art cards" target panel): every material one flat grey, outline and mass only."""
    if os.environ.get("CHAR_GREY"):
        tex = {name: (0.5, 0.5, 0.5) for name in tex}
    for name, src in tex.items():
        m = bpy.data.materials[name]
        m.use_nodes = True
        nt = m.node_tree
        nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
        bsdf.inputs["Roughness"].default_value = rough       # T138: the spec's "rough" (the crawler's wet shell)
        nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
        if isinstance(src, str):
            img = nt.nodes.new("ShaderNodeTexImage")
            img.image = bpy.data.images[src]
            uv = nt.nodes.new("ShaderNodeUVMap")
            uv.uv_map = uv_name
            nt.links.new(uv.outputs["UV"], img.inputs["Vector"])
            nt.links.new(img.outputs["Color"], bsdf.inputs["Base Color"])
        else:
            bsdf.inputs["Base Color"].default_value = (*[c ** 2.2 for c in src], 1)


def animal_wave(kind, t):
    """0..1 curve over one loop of a posed clip."""
    s = math.sin(2 * math.pi * t)
    return {"breathe": 0.5 + 0.5 * s, "nod": 0.6 + 0.4 * s, "look": s,
            "peck": max(0.0, math.sin(4 * math.pi * t)) ** 0.6, "hop": abs(s)}[kind]


def animal_pose(rig, pose, t):
    """Adds the code pose (deltas in armature axes) on top of the clip's frame."""
    k = animal_wave(pose["wave"], t)
    for bone, d in pose.get("loc", {}).items():
        pb = rig.pose.bones[bone]
        pb.location += pb.bone.matrix_local.to_3x3().inverted() @ (Vector(d) * k)
    for bone, (axis, deg) in pose.get("rot", {}).items():
        pb = rig.pose.bones[bone]
        local = pb.bone.matrix_local.to_3x3().inverted() @ Vector(axis)
        q = Quaternion(local.normalized(), math.radians(deg) * k)
        if pb.rotation_mode == "QUATERNION":
            pb.rotation_quaternion = q @ pb.rotation_quaternion
        else:
            pb.rotation_euler = (q @ pb.rotation_euler.to_quaternion()).to_euler(pb.rotation_mode)
    bpy.context.view_layer.update()


def reset_pose(rig):
    for pb in rig.pose.bones:
        pb.location = (0, 0, 0)
        pb.rotation_quaternion = (1, 0, 0, 0)
        pb.rotation_euler = (0, 0, 0)
        pb.scale = (1, 1, 1)


TICKS = []        # T113: per-frame hooks (the fox's tails sway), called with (frame index, frame count)


def _smooth(v, a, b):
    t = min(1.0, max(0.0, (v - a) / (b - a)))
    return t * t * (3 - 2 * t)


def tails(rig, spec, meshes):
    """T113: the many-tailed fox's tails, modelled on (fox.zip's sprite: a fan rising behind it). Each a lofted tube
    on a curve from the rump, back and up then fanned out, the coat's colour with a dark band and a cream tip, the
    pile's grain; bone-parented to the tail's root through an empty that sways a little each frame (TICKS). The
    model's own tail is folded away (a Limit Scale on its bone).
    T113b (the art lead: "a stiff, paddle-like fan of near-identical lobes on one flat shape"): each tail its own
    plume on an S-curve, thin at the root, fullest past a third and drawn to a soft cream point, its edge tufted (alternate points of every
    ring out and in, turning ring to ring, swept toward the tip like lying hair); the fan wider and no longer one
    sheet: each tail leaves the rump bunched and low ("rise") and turns to its own height ("lift", shuffled across
    the fan), so they cross and overlap; the pile's grain laid along each tail by its own UVs ("grain": repeats
    round and along); a darker underside ("under", from each ring's side facing down).
    Draft 5 (the art lead on draft 4: "a star of straight tails"): each tail an arc, its heading turning steadily from
    the root ("pose": length, azimuths and elevations at root and tip, girth, an S "wave" in degrees), full from the
    root, fattest in the middle, wispy at the tip; tufts stand off it, more toward the tip; the grain in metres both
    ways ("grain", repeats a metre) under patches of lighter and darker pile."""
    import random
    t = spec["tails"]
    c = rig.pose.bones["TAIL"].constraints.new("LIMIT_SCALE")
    for ax in "xyz":
        setattr(c, "use_max_" + ax, True)
        setattr(c, "max_" + ax, 0.05)
    bpy.context.view_layer.update()
    root = rig.matrix_world @ rig.pose.bones["TAIL"].head
    fx, fy = spec["fwd"]
    back, up = -Vector((fx, fy, 0.0)), Vector((0.0, 0.0, 1.0))
    side = up.cross(back)
    m = bpy.data.materials.new("tails")
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    along = nt.nodes.new("ShaderNodeAttribute")
    along.attribute_name = "along"
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    els = ramp.color_ramp.elements
    els[0].position, els[0].color = 0.0, _lin(t["root"])
    els[1].position, els[1].color = 1.0, _lin(t["tip"])
    mid = tuple((a + b) / 2 for a, b in zip(t["coat"], t["tip"]))
    for pos, rgb in t.get("ramp", ((0.35, "coat"), (0.66, "coat"), (0.84, "mid"), (0.95, "tip"))):     # a soft fade to cream
        rgb = mid if rgb == "mid" else t[rgb]
        e = els.new(pos)
        e.color = _lin(rgb)
    nt.links.new(along.outputs["Fac"], ramp.inputs["Fac"])
    under = nt.nodes.new("ShaderNodeAttribute")
    under.attribute_name = "under"
    dk = nt.nodes.new("ShaderNodeMix")
    dk.data_type = "RGBA"
    dk.inputs["B"].default_value = _lin(t["under"])
    nt.links.new(under.outputs["Fac"], dk.inputs["Factor"])
    nt.links.new(ramp.outputs["Color"], dk.inputs["A"])
    det = nt.nodes.new("ShaderNodeTexImage")
    det.image = bpy.data.images.load(fur_detail(spec["fur"][0]))
    det.image.colorspace_settings.name = "Non-Color"
    uvn = nt.nodes.new("ShaderNodeUVMap")
    uvn.uv_map = "UVMap"
    nt.links.new(uvn.outputs["UV"], det.inputs["Vector"])
    grain = grain_contrast(nt, det.outputs["Color"], t.get("contrast", 1.0))
    nz = nt.nodes.new("ShaderNodeTexNoise")        # draft 5: the pile lighter and darker in patches, not combed
    nz.inputs["Scale"].default_value = 4.0
    nt.links.new(nt.nodes.new("ShaderNodeTexCoord").outputs["Object"], nz.inputs["Vector"])     # metres: no rings
    pat = nt.nodes.new("ShaderNodeMapRange")
    pat.inputs["From Min"].default_value, pat.inputs["From Max"].default_value = 0.3, 0.7
    pat.inputs["To Min"].default_value, pat.inputs["To Max"].default_value = t.get("core", (0.78, 1.12))   # T113b: darker under hair
    nt.links.new(nz.outputs["Fac"], pat.inputs["Value"])
    pm = nt.nodes.new("ShaderNodeMix")
    pm.data_type, pm.blend_type = "RGBA", "MULTIPLY"
    pm.inputs["Factor"].default_value = 1.0
    nt.links.new(dk.outputs["Result"], pm.inputs["A"])
    nt.links.new(pat.outputs["Result"], pm.inputs["B"])
    ov = nt.nodes.new("ShaderNodeMix")
    ov.data_type, ov.blend_type = "RGBA", "OVERLAY"
    ov.inputs["Factor"].default_value = 0.7
    nt.links.new(pm.outputs["Result"], ov.inputs["A"])
    nt.links.new(grain, ov.inputs["B"])
    nt.links.new(ov.outputs["Result"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.85
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.6
    nt.links.new(grain, bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    rng = random.Random(7)
    n, out = t["n"], []
    rings, seg = 56, 14
    hm = hair_mat(t) if "hair" in t else None

    def dirn(el, a):
        return ((side * math.sin(a) + back * math.cos(a)) * math.cos(el) + up * math.sin(el)).normalized()
    for k, (L, (a0, a1), (e0, e1), kr, wv) in enumerate(t["pose"]):
        R = t["radius"] * kr
        sx, sz = t["spread"]           # the roots spread over the rump and sunk into it, not one knot
        P0 = root + side * rng.uniform(-sx, sx) + up * rng.uniform(-0.4 * sz, sz) + back * rng.uniform(-0.12, 0.02)
        pts, tans = [P0], []           # draft 5: an arc: the heading turns steadily along the tail (and an S: "wave")
        for i in range(rings + 1):
            u = i / rings
            tans.append(dirn(math.radians(e0 + (e1 - e0) * u + wv * math.sin(2 * math.pi * u)), math.radians(a0 + (a1 - a0) * u)))
            if i < rings:
                pts.append(pts[-1] + tans[-1] * L / rings)
        verts, faces, al, und, uvs, frames = [], [], [], [], [], []
        clump = [(rng.uniform(2.5, 5), rng.uniform(0, 1), rng.uniform(0.6, 1.4)) for j in range(seg)]   # per column
        for i in range(rings + 1):
            u = i / rings
            p, tan = pts[i], tans[i]
            nx = tan.cross(up if abs(tan.dot(up)) < 0.95 else side).normalized()
            ny = tan.cross(nx).normalized()
            low = up - tan * tan.dot(up)               # the ring's side facing down is its underside
            low = low.normalized() if low.length > 0.2 else -back
            if u < 0.3:                                # full from the root, fattest in the middle, a soft hairy point
                s = 0.4 + 0.6 * math.sin(math.pi / 2 * u / 0.3)
            elif u < 0.5:
                s = 1.0
            else:
                s = max(0.0, 1 - ((u - 0.5) / 0.5) ** 1.6) ** 0.8
            r = R * s * t.get("core_r", 1.0)
            frames.append((p, tan, nx, ny, r, low))
            tf = [1 + (0.1 + 1.1 * u ** 3) * a * max(0.0, math.sin(2 * math.pi * (fq * u + ph0))) ** 2
                  for fq, ph0, a in clump]             # clumps of hair along each column, staggered: no rings
            ph = 0.0
            for j in range(seg + 1):                   # a seam column, so the UVs wrap cleanly
                a = 2 * math.pi * (j % seg) / seg + ph
                tuft = tf[j % seg]
                off = nx * math.cos(a) + ny * math.sin(a)
                q = p + off * r * tuft + tan * (r * 0.5 * (tuft - 1) if tuft > 1 else 0.0)    # swept toward the tip
                verts.append(tuple(q))
                al.append(u)
                und.append(min(1.0, max(0.0, -off.dot(low) * 1.3)))
                uvs.append((t["grain"] * 2 * math.pi * R * j / seg, t["grain"] * u * L))     # the grain in metres both ways
        for i in range(rings):
            for j in range(seg):
                a0, a1 = i * (seg + 1) + j, (i + 1) * (seg + 1) + j
                faces.append((a0, a0 + 1, a1 + 1, a1))
        me = bpy.data.meshes.new("tail%d" % k)
        me.from_pydata(verts, [], faces)
        me.attributes.new("along", "FLOAT", "POINT").data.foreach_set("value", al)
        me.attributes.new("under", "FLOAT", "POINT").data.foreach_set("value", und)
        uvl = me.uv_layers.new(name="UVMap")
        for lp in me.loops:
            uvl.data[lp.index].uv = uvs[lp.vertex_index]
        me.materials.append(m)
        for pg in me.polygons:
            pg.use_smooth = True
        o = bpy.data.objects.new("tail%d" % k, me)
        bpy.context.scene.collection.objects.link(o)
        piv = bpy.data.objects.new("tailpiv%d" % k, None)
        bpy.context.scene.collection.objects.link(piv)
        piv.location = root
        bpy.context.view_layer.update()       # matrix_world is read below
        o.parent = piv
        o.location = o.location - root
        mw = piv.matrix_world.copy()
        piv.parent, piv.parent_type, piv.parent_bone = rig, "BONE", "tailbone"
        bpy.context.view_layer.update()
        piv.matrix_world = mw
        base = piv.rotation_euler.copy()
        ph, amp = k / len(t["pose"]), math.radians(t["sway"])

        def tick(i, count, piv=piv, base=base, ph=ph, amp=amp):
            w = 2 * math.pi * (i / max(1, count) + ph)
            piv.rotation_euler = (base.x + amp * math.sin(w), base.y + amp * 0.6 * math.cos(w), base.z)
        TICKS.append(tick)
        out.append(o)
        if hm:
            out.append(tail_hair(o, frames, R, L, t["hair"], hm, random.Random(31 + k)))
    return out


def hair_mat(t):
    """T113b draft 7 (the art lead on draft 6: "smooth clay tubes in one flat brown"): the tails' hair strands, coloured
    along the tail as the core is ("along", the strand's root), darker on the underside ("under"), each strand darker
    at its root and lighter at its tip (Hair Info's Intercept: depth in the pile) and its own tone (Random)."""
    m = bpy.data.materials.new("tailhair")
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    along, under = nt.nodes.new("ShaderNodeAttribute"), nt.nodes.new("ShaderNodeAttribute")
    along.attribute_name, under.attribute_name = "along", "under"
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    els = ramp.color_ramp.elements
    els[0].position, els[0].color = 0.0, _lin(t["root"])
    els[1].position, els[1].color = 1.0, _lin(t["tip"])
    mid = tuple((a + b) / 2 for a, b in zip(t["coat"], t["tip"]))
    for pos, rgb in t["ramp"]:
        els.new(pos).color = _lin(mid if rgb == "mid" else t[rgb])
    nt.links.new(along.outputs["Fac"], ramp.inputs["Fac"])
    dk = nt.nodes.new("ShaderNodeMix")
    dk.data_type = "RGBA"
    dk.inputs["B"].default_value = _lin(t["under"])
    nt.links.new(under.outputs["Fac"], dk.inputs["Factor"])
    nt.links.new(ramp.outputs["Color"], dk.inputs["A"])
    info = nt.nodes.new("ShaderNodeHairInfo")
    lock = nt.nodes.new("ShaderNodeAttribute")
    lock.attribute_name = "lock"
    out = dk.outputs["Result"]
    # draft 8 (the art lead on draft 7: "a few cream or white-tipped locks"): some locks pale toward their ends
    ck, ci = nt.nodes.new("ShaderNodeMapRange"), nt.nodes.new("ShaderNodeMapRange")
    ck.inputs["From Min"].default_value, ck.inputs["From Max"].default_value = t["hair"]["cream"], t["hair"]["cream"] + 0.08
    ci.inputs["From Min"].default_value, ci.inputs["From Max"].default_value = 0.4, 1.0
    nt.links.new(lock.outputs["Fac"], ck.inputs["Value"])
    nt.links.new(info.outputs["Intercept"], ci.inputs["Value"])
    cf = nt.nodes.new("ShaderNodeMath")
    cf.operation = "MULTIPLY"
    nt.links.new(ck.outputs["Result"], cf.inputs[0]); nt.links.new(ci.outputs["Result"], cf.inputs[1])
    cm = nt.nodes.new("ShaderNodeMix")
    cm.data_type = "RGBA"
    cm.inputs["B"].default_value = _lin(t["tip"])
    nt.links.new(cf.outputs["Value"], cm.inputs["Factor"]); nt.links.new(out, cm.inputs["A"])
    out = cm.outputs["Result"]
    for sock, lo, hi in ((info.outputs["Intercept"], *t["hair"]["depth"]), (lock.outputs["Fac"], *t["hair"]["tone"]),
                         (info.outputs["Random"], 0.88, 1.12)):
        mr = nt.nodes.new("ShaderNodeMapRange")
        mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = lo, hi
        nt.links.new(sock, mr.inputs["Value"])
        mul = nt.nodes.new("ShaderNodeMix")
        mul.data_type, mul.blend_type = "RGBA", "MULTIPLY"
        mul.inputs["Factor"].default_value = 1.0
        nt.links.new(out, mul.inputs["A"])
        nt.links.new(mr.outputs["Result"], mul.inputs["B"])
        out = mul.outputs["Result"]
    nt.links.new(out, bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = t["hair"].get("rough", 0.6)
    return m


def tail_hair(o, frames, R, L, h, mat, rng):
    """T113b draft 7: a tail's pile as hair strands (a Curves object on the tail, swaying with it), in locks so they
    read at 1x: each lock a guide rooted in the core, lying toward the tip at a lift, bending toward the tail's line
    and drooping a little, longer toward the tip and a brush past it; its strands start spread round the guide's root
    and draw in toward its tip ("clump"). Some locks are a few flyaway strands standing off at the edges. "along",
    "under" and "lock" (the lock's own tone) for the colour."""
    up = Vector((0.0, 0.0, 1.0))
    n = len(frames) - 1
    seg = h["points"] - 1
    pts, alongs, unders, locks, rads = [], [], [], [], []
    made = 0
    while made < h["count"]:
        u = rng.random()
        p, tan, nx, ny, r, low = frames[min(n, int(u * n + 0.5))]
        if rng.random() > r / R + 0.25:            # fewer locks where the tail is thin
            continue
        a = rng.uniform(0, 2 * math.pi)
        off = nx * math.cos(a) + ny * math.sin(a)
        fly = rng.random() < h["fly"]
        tipz = u > h["brush"]
        lift = math.radians(rng.uniform(*(h["fly_lift"] if fly else (h["tip_lift"] if tipz else h["lift"]))))
        ln = h["len"][1] * (h["len"][0] + (1 - h["len"][0]) * math.sin(math.pi * min(1.0, u * 1.15)))   # tapering
        ln *= rng.uniform(*((0.5, 1.6) if tipz else (0.7, 1.3))) * (h["fly_k"] if fly else 1.0) * (h["tip_k"] if tipz else 1.0)
        q = p + off * r * 0.8
        d = (tan * math.cos(lift) + off * math.sin(lift)).normalized()
        guide = [q.copy()]
        for j in range(seg):
            jit = Vector((rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0, 1))) * (h["jit"] * (2.5 if fly else 1.0))
            d = (d + tan * h["lay"] - up * h["droop"] + jit).normalized()
            q = q + d * ln / seg
            guide.append(q.copy())
        side = d.cross(off).normalized()
        tone = rng.random()
        for _ in range(rng.randint(1, 3) if fly else h["per_lock"]):
            ra, rr = rng.uniform(0, 2 * math.pi), h["lock_r"] * math.sqrt(rng.random())
            o0 = (side * math.cos(ra) + off * math.sin(ra)) * rr
            drift = Vector((rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0, 1))) * h["lock_r"] * 0.3
            pts.append([g + o0 * (1 - h["clump"] * j / seg) + drift * (j / seg) for j, g in enumerate(guide)])
            alongs.append(u)
            unders.append(min(1.0, max(0.0, -off.dot(low) * 1.3)))
            locks.append(tone)
            rads.append(h["radius"] * (0.6 if fly else rng.uniform(0.8, 1.2)))
            made += 1
    hc = bpy.data.hair_curves.new("tailhair")
    hc.add_curves([h["points"]] * len(pts))
    hc.position_data.foreach_set("vector", [c for st in pts for q in st for c in q])
    rad = hc.attributes.get("radius") or hc.attributes.new("radius", "FLOAT", "POINT")
    rad.data.foreach_set("value", [rr * (1 - 0.8 * j / seg) for rr in rads for j in range(h["points"])])
    for name, vals in (("along", alongs), ("under", unders), ("lock", locks)):
        hc.attributes.new(name, "FLOAT", "CURVE").data.foreach_set("value", vals)
    hc.materials.append(mat)
    ho = bpy.data.objects.new("tailhair", hc)
    bpy.context.scene.collection.objects.link(ho)
    bpy.context.view_layer.update()       # o's matrix_world is stale until then (it read the rig's scale)
    ho.parent = o          # the strands are in world coordinates, like the tail's verts at its making
    ho.matrix_parent_inverse = o.matrix_world.inverted()
    return ho


def body_fur(spec, meshes):
    """T113b draft 7 (the art lead on draft 6: "the grain unseen at 1x", "legs straight rods", "a plain wedge"): the
    body's coat as particle hair after the rig, the subdivision and the ruff (so it follows every clip), coloured by
    the coat's own material (the emitter's UVs: stockings, muzzle, marks), lying back and a little down; its length
    by a weight from the rest shape: a shaggy ruff at the neck and chest, fuller cheeks, flanks and thighs, short on
    the muzzle and the lower legs, ragged on the ears; clumped (matting) with flyaway ends. Metres are the
    world's: under the scaled rig a hair setting is not in the mesh's own units (the gotcha)."""
    f = spec["coat_hair"]
    for o in meshes:
        s = 1.0       # lengths and roughness are world metres under the scaled rig (drafted); the radius is not
        vs = o.data.vertices
        lo = [min(v.co[i] for v in vs) for i in range(3)]
        hi = [max(v.co[i] for v in vs) for i in range(3)]
        vg = o.vertex_groups.new(name="furlen")
        for v in vs:
            y, z = [(v.co[i] - lo[i]) / (hi[i] - lo[i]) for i in (1, 2)]
            ruff = max(0.0, 1 - ((y - 0.22) / 0.12) ** 2) * _smooth(z, 0.3, 0.45)
            w = f["flank"] + (1 - f["flank"]) * ruff
            head = 1 - _smooth(y, 0.07, 0.15)
            w += (f["head"] * (0.3 + 0.7 * _smooth(y, 0.02, 0.09)) - w) * head
            w += (f["ear"] - w) * _smooth(z, 0.8, 0.86)
            leg = 1 - _smooth(z, 0.24, 0.36)
            w += (f["paw"] + (f["thigh"] - f["paw"]) * _smooth(z, 0.06, 0.3) - w) * leg
            w *= 1 - _smooth(y, 0.66, 0.72)       # the model's own tail, folded away under the new ones
            vg.add([v.index], max(0.0, min(1.0, w)), "REPLACE")
        hm = coat_hair_mat(bake_coat(o), f)      # draft 8: the coat's marks don't reach hair strands: bake them
        o.data.materials.append(hm)
        inv = o.matrix_world.inverted().to_3x3()
        fx, fy = spec["fwd"]
        lay = (inv @ Vector((-fx, -fy, -f["down"]))).normalized()
        mod = o.modifiers.new("fur", "PARTICLE_SYSTEM")
        ps = mod.particle_system
        st = ps.settings
        st.type, st.count = "HAIR", f["count"]
        st.use_modifier_stack = True
        st.emit_from, st.distribution = "FACE", "RAND"
        st.use_advanced_hair = True       # hair_length is 4 x normal_factor (one field): the lengths go in the factors
        q = f["length"] / 4 / s
        st.normal_factor = q * f["normal"]
        st.object_align_factor = tuple(lay * q * f["lay"])
        st.factor_random = q * f["random"]
        st.child_type = "INTERPOLATED"
        st.child_percent, st.rendered_child_count = 1, f["children"]
        st.clump_factor, st.clump_shape = f["clump"], 0.3
        st.roughness_1, st.roughness_1_size = f["rough"] / s, 1.0
        st.roughness_endpoint, st.roughness_end_shape = f["fly"] / s, 1.0
        st.roughness_2, st.roughness_2_threshold, st.roughness_2_size = f["fly"] * 2 / s, 0.85, 1.0
        sx = o.matrix_world.to_scale().x      # Cycles keeps a hair's radius in the mesh's own (scaled) units
        st.root_radius, st.tip_radius, st.radius_scale = 1.0, 0.2, 2 * f["radius"] / sx
        st.render_step = 3
        st.material_slot = hm.name
        ps.vertex_group_length = "furlen"


def bake_coat(o, size=512):
    """T113b draft 8: the coat's colour (texture, grade, stockings, marks by place and by normal) baked to an image in
    the body's UVs, so its hair (which reads the emitter's UVs at each root, not its Generated or its normal) wears it."""
    sc = bpy.context.scene
    img = bpy.data.images.new("coat_" + o.name, size, size)
    made = []
    for slot in o.material_slots:
        nt = slot.material.node_tree
        n = nt.nodes.new("ShaderNodeTexImage")
        n.image = img
        nt.nodes.active = n
        made.append((nt, n))
    for ob in bpy.context.view_layer.objects:
        ob.select_set(False)
    o.select_set(True)
    bpy.context.view_layer.objects.active = o
    keep = sc.cycles.samples
    sc.cycles.samples = 4
    sc.render.bake.margin = 4
    bpy.ops.object.bake(type="DIFFUSE", pass_filter={"COLOR"}, use_clear=True)
    sc.cycles.samples = keep
    for nt, n in made:
        nt.nodes.remove(n)
    return img


def coat_hair_mat(img, f):
    """T113b draft 8: the body's hair: the baked coat at each root, darker deep in the pile and lighter at the tips
    (Hair Info's Intercept: value contrast and the pile's shadow), each strand its own tone."""
    m = bpy.data.materials.new("coathair")
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    uv = nt.nodes.new("ShaderNodeUVMap")
    uv.uv_map = "UVMap"
    tx = nt.nodes.new("ShaderNodeTexImage")
    tx.image = img
    nt.links.new(uv.outputs["UV"], tx.inputs["Vector"])
    info = nt.nodes.new("ShaderNodeHairInfo")
    out = tx.outputs["Color"]
    for sock, (lo, hi) in (("Intercept", f["depth"]), ("Random", f["tone"])):
        mr = nt.nodes.new("ShaderNodeMapRange")
        mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = lo, hi
        nt.links.new(info.outputs[sock], mr.inputs["Value"])
        mul = nt.nodes.new("ShaderNodeMix")
        mul.data_type, mul.blend_type = "RGBA", "MULTIPLY"
        mul.inputs["Factor"].default_value = 1.0
        nt.links.new(out, mul.inputs["A"]); nt.links.new(mr.outputs["Result"], mul.inputs["B"])
        out = mul.outputs["Result"]
    nt.links.new(out, bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.5
    return m


def embers(rig, spec, objs):
    """T113b draft 8 (the art lead on draft 7: "the embers are missing"): sparks round the forming fox in Appear, glowing
    and flickering on and off frame to frame (4D noise on the dissolve's value), gone once it is whole (value 9).
    One mesh of small spheres, parented to the rig so it turns with each direction; casts no shadow. Returns the
    Value node, set with the dissolve's."""
    import bmesh, random
    n, r, rise = spec["embers"]
    rng = random.Random(5)
    lo, hi = world_bbox([o for o in objs if o.type == "MESH"])
    bm = bmesh.new()
    for _ in range(n):
        c = Vector((rng.uniform(lo.x, hi.x), rng.uniform(lo.y, hi.y), rng.uniform(lo.z, hi.z + rise)))
        sp = bmesh.ops.create_icosphere(bm, subdivisions=1, radius=r * rng.uniform(0.6, 1.4))
        bmesh.ops.translate(bm, verts=sp["verts"], vec=c)
    me = bpy.data.meshes.new("embers")
    bm.to_mesh(me)
    bm.free()
    m = bpy.data.materials.new("embers")
    m.use_nodes = True
    nt = m.node_tree
    outn = next(x for x in nt.nodes if x.type == "OUTPUT_MATERIAL")
    val = nt.nodes.new("ShaderNodeValue")
    val.outputs[0].default_value = 9.0
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.noise_dimensions = "4D"
    nz.inputs["Scale"].default_value = 3.0
    nt.links.new(nt.nodes.new("ShaderNodeTexCoord").outputs["Object"], nz.inputs["Vector"])
    w = nt.nodes.new("ShaderNodeMath"); w.operation = "MULTIPLY"; w.inputs[1].default_value = 9.0
    nt.links.new(val.outputs[0], w.inputs[0]); nt.links.new(w.outputs[0], nz.inputs["W"])
    on = nt.nodes.new("ShaderNodeMath"); on.operation = "GREATER_THAN"; on.inputs[1].default_value = 0.52
    nt.links.new(nz.outputs["Fac"], on.inputs[0])
    live = nt.nodes.new("ShaderNodeMath"); live.operation = "LESS_THAN"; live.inputs[1].default_value = 1.0
    nt.links.new(val.outputs[0], live.inputs[0])
    both = nt.nodes.new("ShaderNodeMath"); both.operation = "MULTIPLY"
    nt.links.new(on.outputs[0], both.inputs[0]); nt.links.new(live.outputs[0], both.inputs[1])
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (1.0, 0.36, 0.08, 1)
    em.inputs["Strength"].default_value = 8.0
    mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(both.outputs[0], mix.inputs[0])
    nt.links.new(nt.nodes.new("ShaderNodeBsdfTransparent").outputs[0], mix.inputs[1])
    nt.links.new(em.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], outn.inputs["Surface"])
    me.materials.append(m)
    o = bpy.data.objects.new("embers", me)
    bpy.context.scene.collection.objects.link(o)
    o.visible_shadow = False
    bpy.context.view_layer.update()
    o.parent = rig
    o.matrix_parent_inverse = rig.matrix_world.inverted()
    return val


def eyes(rig, spec, meshes):
    """T113b draft 5: two dark glossy eyes on the head bone ("eyes": fraction along it, height above it and radius,
    metres), each set into the head's surface where a ray from inside the skull meets it."""
    import bmesh
    f, h, r = spec["eyes"]
    bone = rig.pose.bones["root.004"]
    a, b = rig.matrix_world @ bone.head, rig.matrix_world @ bone.tail
    ax = (b - a).normalized()
    up = Vector((0.0, 0.0, 1.0))
    up = (up - ax * ax.dot(up)).normalized()
    side = ax.cross(up)
    c = a + (b - a) * f + up * h
    m = bpy.data.materials.new("eye")
    m.use_nodes = True
    bs = m.node_tree.nodes["Principled BSDF"]
    bs.inputs["Base Color"].default_value = (0.012, 0.008, 0.006, 1)
    bs.inputs["Roughness"].default_value = 0.2
    body = next(o for o in meshes if o.name == spec["ref"][0][0]).evaluated_get(bpy.context.evaluated_depsgraph_get())
    inv = body.matrix_world.inverted()
    out = []
    for sgn in (1, -1):
        d = (side * sgn * 0.8 + up * 0.35 + ax * 0.45).normalized()
        ok, loc, _, _ = body.ray_cast(inv @ c, (inv.to_3x3() @ d).normalized())
        p = body.matrix_world @ loc if ok else c + d * 0.05
        me = bpy.data.meshes.new("eye")
        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=12, v_segments=8, radius=r)
        bm.to_mesh(me)
        bm.free()
        me.materials.append(m)
        o = bpy.data.objects.new("eye", me)
        bpy.context.scene.collection.objects.link(o)
        o.location = p + d * r * 0.2
        bpy.context.view_layer.update()
        mw = o.matrix_world.copy()
        o.parent, o.parent_type, o.parent_bone = rig, "BONE", "root.004"
        bpy.context.view_layer.update()
        o.matrix_world = mw
        out.append(o)
    return out


def dissolve(objs):
    """T113: the fox's Appear: every material comes in through noise from nothing, embers at the edge; returns the
    Value nodes to set per frame (1.2 or more: whole)."""
    vals = []
    for o in objs:
        for slot in o.material_slots:
            nt = slot.material.node_tree
            outn = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
            src = outn.inputs["Surface"].links[0].from_socket
            val = nt.nodes.new("ShaderNodeValue")
            val.outputs[0].default_value = 9.0
            tc, nz = nt.nodes.new("ShaderNodeTexCoord"), nt.nodes.new("ShaderNodeTexNoise")
            nz.inputs["Scale"].default_value, nz.inputs["Detail"].default_value = 16.0, 5.0
            nt.links.new(tc.outputs["Generated"], nz.inputs["Vector"])      # each object's own box: one grain on all
            d = nt.nodes.new("ShaderNodeMath")
            d.operation = "SUBTRACT"
            nt.links.new(val.outputs[0], d.inputs[0])
            nt.links.new(nz.outputs["Fac"], d.inputs[1])
            seen = nt.nodes.new("ShaderNodeMath")
            seen.operation = "GREATER_THAN"
            seen.inputs[1].default_value = 0.0
            nt.links.new(d.outputs[0], seen.inputs[0])
            rim = nt.nodes.new("ShaderNodeMath")
            rim.operation = "LESS_THAN"
            rim.inputs[1].default_value = 0.012
            nt.links.new(d.outputs[0], rim.inputs[0])
            both = nt.nodes.new("ShaderNodeMath")
            both.operation = "MULTIPLY"
            nt.links.new(seen.outputs[0], both.inputs[0])
            nt.links.new(rim.outputs[0], both.inputs[1])
            em = nt.nodes.new("ShaderNodeEmission")
            em.inputs["Color"].default_value = (1.0, 0.36, 0.08, 1)
            em.inputs["Strength"].default_value = 3.0      # T113b draft 8: an ember's glow, not a pale rim
            glow = nt.nodes.new("ShaderNodeMixShader")
            nt.links.new(both.outputs[0], glow.inputs[0])
            nt.links.new(src, glow.inputs[1])
            nt.links.new(em.outputs[0], glow.inputs[2])
            tr = nt.nodes.new("ShaderNodeBsdfTransparent")
            mix = nt.nodes.new("ShaderNodeMixShader")
            nt.links.new(seen.outputs[0], mix.inputs[0])
            nt.links.new(tr.outputs[0], mix.inputs[1])
            nt.links.new(glow.outputs[0], mix.inputs[2])
            nt.links.new(mix.outputs[0], outn.inputs["Surface"])
            vals.append(val)
    return vals


SHARPEN = (0.8, 45, 2)       # T149: UnsharpMask's radius (px), percent and threshold after `shrink`; None for none


def shrink(im, k):
    """T138: a frame rendered k times over, brought to size by Lanczos on premultiplied colour (no dark fringe)."""
    if k == 1:
        return im
    w, h = im.size
    im = im.convert("RGBA").convert("RGBa").resize((w // k, h // k), Image.LANCZOS)
    if not SHARPEN:
        return im.convert("RGBA")
    r, g, b, a = im.split()      # T149 (Weatherby: "softer than 1x" in the game): a light unsharp mask on the
    rgb = Image.merge("RGB", (r, g, b)).filter(ImageFilter.UnsharpMask(*SHARPEN))     # premultiplied colour only
    return Image.merge("RGBa", (*rgb.split(), a)).convert("RGBA")


def thin(rig, meshes, prefix, k):
    """T138 (owner: "Squirrel way to boring"): a part drawn in toward its bones in rest coordinates (the Chitter's tail,
    bushy to bare): a vertex weighted to bones named `prefix`... moves toward the nearest point of its heaviest such
    bone's axis, keeping k of its distance where it is wholly theirs, less where it shares weight with the body. `prefix` may be
    several names, and k over 1 thickens (the crab's whip, T197)."""
    for o in meshes:
        M = o.matrix_world.inverted() @ rig.matrix_world
        idx = {g.index: g.name for g in o.vertex_groups}
        segs = {n: (M @ rig.data.bones[n].head_local, M @ rig.data.bones[n].tail_local) for n in idx.values()
                if n.startswith(prefix) and n in rig.data.bones}
        for v in o.data.vertices if segs else []:
            ws = [(g.weight, idx[g.group]) for g in v.groups if g.weight > 0]
            tot = sum(w for w, _ in ws)
            mine = [(w, n) for w, n in ws if n in segs]
            if not mine:
                continue
            a, b = segs[max(mine)[1]]
            ab = b - a
            q = a + ab * max(0.0, min(1.0, (v.co - a).dot(ab) / ab.length_squared))
            v.co = q + (v.co - q) * (1 - (1 - k) * sum(w for w, _ in mine) / tot)


def growth_mat(name, rgb, rough):
    """T138: a growth's material: its colour mottled by noise, darker in the hollows (Ambient Occlusion)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Specular IOR Level"].default_value = 0.5 if rough < 0.8 else 0.15     # a matt crust has no glints
    noise, ramp, ao, mul = (nt.nodes.new(t) for t in ("ShaderNodeTexNoise", "ShaderNodeValToRGB",
                                                      "ShaderNodeAmbientOcclusion", "ShaderNodeMix"))
    noise.inputs["Scale"].default_value = 40.0
    lin = tuple(c ** 2.2 for c in rgb)
    ramp.color_ramp.elements[0].color = tuple(c * 0.55 for c in lin) + (1,)
    ramp.color_ramp.elements[1].color = lin + (1,)
    nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    mul.data_type, mul.blend_type = "RGBA", "MULTIPLY"
    mul.inputs[0].default_value = 0.8
    nt.links.new(ramp.outputs["Color"], mul.inputs[6])
    nt.links.new(ao.outputs["AO"], mul.inputs[7])
    nt.links.new(mul.outputs[2], bsdf.inputs["Base Color"])
    return m


def growths(rig, spec, meshes):
    """T138's rare kinds (owner: "a rare/semi rare version of each slight larger with extra detail"): growths on the
    body's top, found by rays cast down at the posed body, each parented to its bone so it moves with it. An entry is
    (kind, bones, per bone, size in m, colour, roughness): "spurs" a row of curved horns of bone along each bone,
    raked back from its head; "crust" a cluster of barnacle-like cones scattered round each bone."""
    sc = bpy.context.scene
    dg = bpy.context.evaluated_depsgraph_get()
    rng = random.Random(spec.get("seed", 138))
    up = Vector((0, 0, 1))
    avoid = spec.get("avoid")       # bones whose faces take no growth (the Chitter's tail curls over its back)

    def part_of(ob, face):          # the bone a face's first corner is weighted to most
        v = ob.data.vertices[ob.data.polygons[face].vertices[0]]
        names = {g.index: g.name for g in ob.vertex_groups}
        return max(((g.weight, names[g.group]) for g in v.groups), default=(0, ""))[1]

    hits = []
    for kind, bones, n, size, rgb, rough, *side in spec.get("growths", []):
        mat = growth_mat("growth_" + kind, rgb, rough)
        src = Vector(side[0] if side else (0, 0, 1)).normalized()
        for bn in bones:
            pb = rig.pose.bones[bn]
            h, t = rig.matrix_world @ pb.head, rig.matrix_world @ pb.tail
            back = (h - t).normalized()
            for i in range(n):
                c = h.lerp(t, (i + 0.5 + rng.uniform(-0.35, 0.35)) / n if kind == "spurs" else rng.random())   # spaced unevenly
                if kind == "crust":
                    c = c + Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), 0)) * max(size * 2.5, (h - t).length * 0.4)
                o = c + src * 3.0
                for _ in range(4):      # through an avoided part to what lies behind it
                    hit, loc, nrm, face, ob, _ = sc.ray_cast(dg, o, -src)
                    if not (hit and avoid and part_of(ob, face).startswith(avoid)):
                        break
                    o, hit = loc - src * 0.002, False
                if hit and ob in meshes:
                    sz = size * rng.uniform(0.55, 1.3) * (1.0 - 0.35 * abs((i + 0.5) / n - 0.4) if kind == "spurs" else 1.0)
                    hits.append((kind, bn, loc, nrm, back, sz, mat))
    made = []
    for kind, bn, loc, nrm, back, sz, mat in hits:
        if kind == "spurs":     # a horn: a cone in 5 rings, bent back along its length
            bm = bmesh.new()
            rings = []
            for r in range(5):
                f = r / 4
                ring = []
                for j in range(7):
                    a = 2 * math.pi * j / 7
                    rad = 0.22 * sz * (1 - f) ** 1.3 + 0.004
                    ring.append(bm.verts.new((rad * math.cos(a), rad * math.sin(a) + 0.35 * sz * f * f, sz * f)))
                rings.append(ring)
            for r in range(4):
                for j in range(7):
                    bm.faces.new((rings[r][j], rings[r][(j + 1) % 7], rings[r + 1][(j + 1) % 7], rings[r + 1][j]))
            bm.faces.new(list(reversed(rings[0])))
            tip = bm.verts.new((0, 0.35 * sz, sz * 1.02))
            for j in range(7):
                bm.faces.new((rings[4][j], rings[4][(j + 1) % 7], tip))
            axis = (nrm + up * 0.4).normalized()
            rake = (back - axis * back.dot(axis)).normalized()
        else:                   # a barnacle: a ribbed cone cut off short, a dark hole at its top
            bm = bmesh.new()
            bmesh.ops.create_cone(bm, cap_ends=True, segments=8, radius1=0.5 * sz, radius2=0.22 * sz, depth=0.6 * sz)
            bmesh.ops.translate(bm, verts=bm.verts, vec=(0, 0, 0.18 * sz))
            axis, rake = nrm.normalized(), None
        me = bpy.data.meshes.new("growth")
        bm.to_mesh(me)
        bm.free()
        me.materials.append(mat)
        for poly in me.polygons:
            poly.use_smooth = True
        ob = bpy.data.objects.new("growth", me)
        sc.collection.objects.link(ob)
        z = axis
        y = rake if rake is not None and rake.length > 0.1 else z.orthogonal().normalized()
        x = y.cross(z).normalized()
        y = z.cross(x)
        rot = Matrix((x, y, z)).transposed().to_4x4()
        ob.matrix_world = Matrix.Translation(loc - z * 0.15 * sz) @ rot @ Matrix.Rotation(rng.uniform(-0.3, 0.3), 4, "Z")
        bpy.context.view_layer.update()
        mw = ob.matrix_world.copy()
        ob.parent, ob.parent_type, ob.parent_bone = rig, "BONE", bn
        bpy.context.view_layer.update()
        ob.matrix_world = mw
        made.append(ob)
    if "glow_eyes" in spec:     # T138: a cold glow in the eyes ("glow_eyes": bone, fraction along it, radius, colour,
        bn, f, r, rgb, power = spec["glow_eyes"]        # strength), set in the head's sides where rays from outside meet them
        m = bpy.data.materials.new("glow_eye")
        m.use_nodes = True
        bs = m.node_tree.nodes["Principled BSDF"]
        bs.inputs["Base Color"].default_value = (0.02, 0.02, 0.02, 1)
        bs.inputs["Emission Color"].default_value = tuple(c ** 2.2 for c in rgb) + (1,)
        bs.inputs["Emission Strength"].default_value = power
        pb = rig.pose.bones[bn]
        c = (rig.matrix_world @ pb.head).lerp(rig.matrix_world @ pb.tail, f)
        for sgn in (1, -1):
            side = Vector((sgn, 0, 0))
            hit, loc, nrm, _, ob, _ = sc.ray_cast(dg, c + side * 3.0, -side)
            if not hit:
                continue
            bm = bmesh.new()
            bmesh.ops.create_uvsphere(bm, u_segments=10, v_segments=6, radius=r)
            me = bpy.data.meshes.new("glow_eye")
            bm.to_mesh(me)
            bm.free()
            me.materials.append(m)
            o = bpy.data.objects.new("glow_eye", me)
            sc.collection.objects.link(o)
            o.location = loc + nrm * r * 0.3
            bpy.context.view_layer.update()
            mw = o.matrix_world.copy()
            o.parent, o.parent_type, o.parent_bone = rig, "BONE", bn
            bpy.context.view_layer.update()
            o.matrix_world = mw
            made.append(o)
    print("growths", len(made), flush=True)
    return made


def render_animal(name, spec, tmp):
    """T57: one animal from its own .blend, every clip in 8 directions, at real size."""
    frame, feet = spec.get("frame", FRAME), spec.get("feet", FEET)
    bpy.ops.wm.open_mainfile(filepath=os.path.join(ANIMAL_DIR, spec["blend"]))
    for o in list(bpy.data.objects):
        if o.type in ("CAMERA", "LIGHT") or (o.type == "MESH" and o.parent is None):
            bpy.data.objects.remove(o)
    setup_render(frame, feet)
    sup = spec.get("super", 1)      # T138 (owner: "dull and low resolution"): rendered at 2x, shrunk by `shrink`
    bpy.context.scene.render.resolution_percentage = 100 * sup
    rig = next(o for o in bpy.data.objects if o.type == "ARMATURE")
    for n in spec.get("hide", []):
        bpy.data.objects.remove(bpy.data.objects[n])
    meshes = [o for o in bpy.data.objects if o.type == "MESH"]
    if "md5" in spec:      # T80: the mesh's own skin image, not the blend's packed copy
        if "skeli" in bpy.data.images:
            bpy.data.images.remove(bpy.data.images["skeli"])
        img = bpy.data.images.load(os.path.join(MD5_DIR, "skin.png"))
        img.name = "skeli"
    apply_textures(spec["tex"], spec.get("uv", "UVMap"), spec.get("rough", 0.85))
    if "grade" in spec and not os.environ.get("CHAR_GREY"):
        coat_grade(meshes, spec["grade"], spec.get("dark"), spec.get("fur"), spec.get("marks"), spec.get("uv", "UVMap"))
    if "tint" in spec and not os.environ.get("CHAR_GREY"):      # T138: after the grade, so the texture is tinted, then graded
        tint_materials(meshes, spec["tint"])
    TICKS.clear()
    if "shape" in spec:
        reshape(meshes, spec["shape"])
    if "thin" in spec:
        thin(rig, meshes, *spec["thin"])
    for o in meshes if spec.get("smooth") else []:        # after the armature: the low-poly body rounded
        sub = o.modifiers.new("smooth", "SUBSURF")
        sub.levels = sub.render_levels = spec["smooth"]
    pivot = bpy.data.objects.new("pivot", None)          # turned per direction; the animal's middle is its origin
    bpy.context.scene.collection.objects.link(pivot)
    rig.parent = pivot
    # real size: scale so the reference meshes measure the card's metres along one axis
    if "md5" in spec:
        bind = md5_bind(spec["md5"])
        A0 = rig.matrix_world.copy()
        md5s = {a["md5"]: md5_anim(os.path.join(MD5_DIR, "boneman_%s.md5anim" % a["md5"])) for a in spec["anims"].values()}
        rig.animation_data_clear()
        reset_pose(rig)
    else:
        set_action(rig, spec.get("ref_action") or next(iter(spec["anims"].values()))["clip"])
    bpy.context.scene.frame_set(0)
    names, axis, metres = spec["ref"]
    ref = [o for o in meshes if names is None or o.name in names]
    lo, hi = world_bbox(ref)
    i = "xyz".index(axis)
    rig.scale = (metres / (hi[i] - lo[i]),) * 3
    bpy.context.view_layer.update()
    lo, hi = world_bbox(meshes)
    rig.location += Vector((-(lo.x + hi.x) / 2, -(lo.y + hi.y) / 2, -lo.z)) - Vector((*spec["fwd"], 0)) * spec.get("ahead", 0)
    bpy.context.view_layer.update()
    if "ruff" in spec:          # T113b: a ragged outline, fur standing off the low-poly body (after the rig's scale)
        tex = bpy.data.textures.new("ruff", "VORONOI")
        tex.noise_scale = spec["ruff"][1]
        for o in meshes:
            dm = o.modifiers.new("ruff", "DISPLACE")
            dm.texture, dm.texture_coords, dm.mid_level = tex, "UV", 0.3
            dm.strength = spec["ruff"][0] / rig.scale.x
    if "coat_hair" in spec:
        body_fur(spec, meshes)
    if "tails" in spec:
        meshes = meshes + tails(rig, spec, meshes)
    if "eyes" in spec:
        meshes = meshes + eyes(rig, spec, meshes)
    if "growths" in spec or "glow_eyes" in spec:
        meshes = meshes + growths(rig, spec, meshes)
    if "garb" in spec:          # T131: an overlay set, only what he carries and wears (bones_gear.py), built on the idle
        import bones_gear
        idle = md5s["idle"][0]
        md5_pose(rig, bind, idle, A0)
        bpy.context.view_layer.update()
        W = rig.matrix_world @ A0.inverted()
        bones_gear.dress(sys.modules[__name__], rig, meshes[0], spec["garb"], {n: W @ m.translation for (n, _, _), m in zip(bind, idle)})
    vals = dissolve(meshes) if any(a.get("appear") for a in spec["anims"].values()) else []
    if vals and "embers" in spec:
        vals.append(embers(rig, spec, meshes))
    if "samples" in spec:      # T113b draft 7: hair, no denoiser (it smoothed the strands back into tubes)
        bpy.context.scene.cycles.samples, bpy.context.scene.cycles.use_denoising = spec["samples"], False
    if vals:        # T113b: seven tails and a body overlapped pass Cycles' 8 transparent bounces: black blots
        bpy.context.scene.cycles.transparent_max_bounces = 64 if "coat_hair" not in spec else 256
    fx, fy = spec["fwd"]
    off = math.atan2(fx, fy)
    out_dir = os.path.join(OUT, name)
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "meta.json"), "w") as f:
        f.write('{"frame": %d, "feet": %d, "full": %s}' % (frame, feet, "true" if sup > 1 else "false"))
    sc = bpy.context.scene
    only = os.environ.get("ANIM_ONLY")
    dirs = [int(d) for d in os.environ["ANIM_DIRS"].split(",")] if "ANIM_DIRS" in os.environ else DIRS
    for anim, a in spec["anims"].items():
        if only and anim not in only.split(","):
            continue
        if "keys" in a:         # T155: a clip keyed by hand (the Leap) on the md5 clip's first frame
            keys = a["keys"]
            frames = list(range(len(keys[0] if isinstance(keys, dict) else keys)))      # a list of key poses, or one for each facing
        elif "md5" in a:
            frames = list(range(0, len(md5s[a["md5"]]), a["step"]))
            if a.get("hold"):       # a fall holds its last pose
                frames += [frames[-1]] * a["hold"]
        elif True:
            act = set_action(rig, a["clip"])
            f0, f1 = act.frame_range
        if "md5" in a:
            pass
        elif "n" in a:
            frames = [f0] * a["n"]
        else:
            frames = [f0 + k * a["step"] for k in range(max(1, int((f1 - f0) / a["step"])))]
            frames = frames[:a.get("count", len(frames))]
            if a.get("to_end"):         # T106: a clip that does not loop ends on its last key
                frames.append(f1)
            if a.get("reverse"):
                frames.reverse()
            if a.get("hold"):
                frames += [frames[-1]] * a["hold"]
        for d in dirs:
            pivot.rotation_euler = (0, 0, off - math.radians(d))
            pivot.location = (0, 0, 0)
            keys = a["keys"][d] if isinstance(a.get("keys"), dict) else a.get("keys")       # flinch.py
            strip = Image.new("RGBA", (frame * len(frames), frame))
            for k, f in enumerate(frames):
                if "ANIM_FRAMES" in os.environ and str(k) not in os.environ["ANIM_FRAMES"].split(","):
                    continue        # T131: a quick look at a few frames (their places in the strip kept, the rest empty)
                if "keys" in a:
                    md5_pose(rig, bind, leap_world(bind, md5s[a["md5"]][0], leap_key(keys, f)), A0)
                    bpy.context.view_layer.update()
                elif "md5" in a:
                    md5_pose(rig, bind, md5s[a["md5"]][f], A0)
                    bpy.context.view_layer.update()
                else:
                    act = set_action(rig, a["clip"])
                    reset_pose(rig)
                    sc.frame_set(int(f), subframe=f - int(f))
                if "pose" in a:
                    rig.animation_data.action = None      # keep the clip's pose, but let the code pose win over its keys
                    animal_pose(rig, a["pose"], k / len(frames))
                if "struck" in a:       # 2026-12-26: the flinch, on the first frame of his stand
                    rig.animation_data.action = None
                    flinch.beast(rig, a["struck"], flinch.facing(getattr(flinch, a["struck"].upper()), d), k)
                if "wind" in a:         # 2026-12-26: his blow, wound up (tools/windup.py)
                    windup.beast(rig, a["wind"], k, d)
                for tk in TICKS:
                    tk(k, len(frames))
                if "fall" in a:         # T138: a death the model has no clip for: the body rolls or topples about its own
                    ax, deg, n = a["fall"]      # axis ("x" its side: over forward; "y" its length: onto its back) over n
                    t = deg * ease(min(1.0, k / n))     # frames, put back on the floor every frame
                    pivot.rotation_euler = (math.radians(t) if ax == "x" else 0, math.radians(t) if ax == "y" else 0,
                                            off - math.radians(d))
                    pivot.location = (0, 0, 0)
                    bpy.context.view_layer.update()
                    pivot.location.z = -world_bbox(meshes)[0].z
                if a.get("ground"):     # T155: every frame back on the floor (the leap's height is the game's lift)
                    pivot.location.z = 0
                    bpy.context.view_layer.update()
                    pivot.location.z = -world_bbox(meshes)[0].z
                for v in vals:          # T113: Appear fades in through the noise; every other clip whole
                    v.outputs[0].default_value = (0.22 + 0.62 * k / max(1, len(frames) - 3)) if a.get("appear") else 9.0
                bpy.context.view_layer.update()
                p = os.path.join(tmp, "f.png")
                render_frame(rig, p)
                strip.paste(shrink(Image.open(p), sup), (k * frame, 0))
            if sup == 1:        # T138: a 2x set keeps its colours (256 banded its shading)
                strip = strip.quantize(256, method=Image.Quantize.FASTOCTREE)
            strip.save(os.path.join(out_dir, "%s_Body_%03d.png" % (anim, d)), optimize=True)
        print(name, anim, "%d frames x %d dirs" % (len(frames), len(dirs)), flush=True)


# T149 (owner, Gate 16: "Yes, all of them"): the townsfolk, monsters and animals at 2x in full colour, as T138's sets;
# the heroes, weapons and start-screen figures follow (T150a-c). Barrow Bones' elite draws a rare set (T138's way):
# short bone spurs out of the spine from behind (it faces +x), knobs of bone on the spine and collarbones, the skull
# plain (Weatherby on draft 1: horns on the skull and long spurs read as "a demon skeleton").
ANIMALS["skeleton_rare"] = dict(ANIMALS["skeleton"], growths=[
    ("spurs", ["LowerSpine", "UpperSpine"], 2, 0.16, (0.74, 0.69, 0.57), 0.55, (-1, 0, 0.35)),
    ("crust", ["UpperSpine", "LeftClavicle", "RightClavicle"], 3, 0.07, (0.74, 0.69, 0.57), 0.6)])
# T155 (owner, Gate 16b: "Yes, render a Leap clip"): the sailors (Bones' set, tinted sea-green in the game) leap at
# their target, and the Boneman pack has no jump, so the clip is keyed here by hand: a jump in place (the arc's height
# is T156's lift in code; every frame is put back on the floor, so his feet stay at the frame's foot as in Run).
# A key pose, in the idle's first frame's space (the md5 anims face +x, his left +y, z up; ~13.5 units tall):
# "root" moves the hips (UpperMain), "rot" turns a joint (degrees about x, y, z of that space, at the joint, carried
# down the hierarchy: +y pitches what stands up forward and swings what hangs down back), "feet" moves each ankle from
# where it stands (the legs reach it by two-bone IK, knees forward, a leg straight when it can't), "toe" points the
# feet down (degrees). Only `skeleton` takes it: `skeleton_rare` keeps its own `anims` (Barrow Bones never leap).
LEAP_KEYS = {
    "crouch_a": {"root": (-0.3, 0, -1.6), "rot": {"LowerSpine": (0, 18, 0), "UpperSpine": (0, 10, 0), "Head": (0, -15, 0),
                 "LeftHumerus": (0, 35, 0), "RightHumerus": (0, 35, 0), "LeftRadius": (0, -10, 0), "RightRadius": (0, -10, 0)},
                 "feet": {"L": (0, 0, 0), "R": (0, 0, 0)}, "toe": (0, 0)},
    "crouch": {"root": (-0.6, 0, -2.6), "rot": {"LowerSpine": (0, 28, 0), "UpperSpine": (0, 16, 0), "Head": (0, -25, 0),
               "LeftHumerus": (0, 60, 0), "RightHumerus": (0, 60, 0), "LeftRadius": (0, -15, 0), "RightRadius": (0, -15, 0)},
               "feet": {"L": (0, 0, 0), "R": (0, 0, 0)}, "toe": (0, 0)},
    "spring": {"root": (0.9, 0, 0.6), "rot": {"LowerSpine": (0, 22, 0), "UpperSpine": (0, 10, 0), "Head": (0, -15, 0),
               "LeftHumerus": (0, -155, 0), "RightHumerus": (0, -135, 0), "LeftRadius": (0, -10, 0), "RightRadius": (0, -10, 0)},
               "feet": {"L": (-1.2, 0, 0.8), "R": (-2.4, 0, 1.4)}, "toe": (55, 65)},
    "tuck": {"root": (0.6, 0, 0.3), "rot": {"LowerSpine": (0, 14, 0), "UpperSpine": (0, 6, 0), "Head": (0, -12, 0),
             "LeftHumerus": (0, -205, 0), "RightHumerus": (0, -80, -10), "LeftRadius": (0, -75, 0), "RightRadius": (0, -10, 0)},
             "feet": {"L": (0.7, 0.4, 5.2), "R": (0.1, -0.4, 4.6)}, "toe": (40, 40)},
    "land": {"root": (0.5, 0, -3.1), "rot": {"LowerSpine": (0, 35, 0), "UpperSpine": (0, 15, 0), "Head": (0, -30, 0),
             "LeftHumerus": (0, -100, 0), "RightHumerus": (0, 40, 0), "LeftRadius": (0, -25, 0), "RightRadius": (0, -10, 0)},
             "feet": {"L": (1.3, 0.3, 0), "R": (-0.9, -0.3, 0)}, "toe": (0, 0)},
    "strike": {"root": (0.6, 0, -2.6), "rot": {"LowerSpine": (0, 40, 0), "UpperSpine": (0, 18, 0), "Head": (0, -30, 0),
               "LeftHumerus": (0, -85, 0), "RightHumerus": (0, 50, 0), "LeftRadius": (0, -20, 0), "RightRadius": (0, -10, 0)},
               "feet": {"L": (1.3, 0.3, 0), "R": (-0.9, -0.3, 0)}, "toe": (0, 0)},
}
LEAP = [("crouch_a",), ("crouch",), ("spring",), ("spring", "tuck", 0.5), ("tuck",), ("tuck", "land", 0.45), ("land",),
        ("strike",)]       # 8 frames over T156's 0.6 s; a pair is mixed (ease)


# T131 (the owner on the draft's one-handed greatsword: "Make it two-handed"): `Swing`, the greatsword's own attack, keyed
# as the Leap is. The right arm is posed and carries the sword (bones_gear.py); "grip" brings the left fist to the hilt
# that many metres behind the right (two-bone IK, the elbow out). Raised over the head and held there, the tell; the
# blow falls on frame 12, as the wind-up ends (monster_types.gd ARMS); then he recovers.
SWING_KEYS = {
    "stand": {"root": (0, 0, 0), "rot": {}, "feet": {"L": (0, 0, 0), "R": (0, 0, 0)}, "toe": (0, 0)},
    "ready": {"root": (0, 0, -0.5), "rot": {"LowerSpine": (0, 6, 0), "RightHumerus": (22, -30, 0), "RightRadius": (10, -45, 0)},
              "feet": {"L": (0.9, 0.1, 0), "R": (-0.5, -0.1, 0)}, "toe": (0, 0)},
    "raise": {"root": (-0.5, 0, -0.5), "rot": {"LowerSpine": (0, -8, 0), "UpperSpine": (0, -8, 0), "Head": (0, 10, 0),
              "RightHumerus": (25, -125, 0), "RightRadius": (0, -45, 0)},
              "feet": {"L": (0.9, 0.1, 0), "R": (-1.1, -0.2, 0)}, "toe": (0, 0)},
    "coil": {"root": (-0.8, 0, -0.8), "rot": {"LowerSpine": (0, -12, 0), "UpperSpine": (0, -10, 0), "Head": (0, 14, 0),
             "RightHumerus": (25, -132, 0), "RightRadius": (0, -58, 0)},
             "feet": {"L": (0.9, 0.1, 0), "R": (-1.1, -0.2, 0)}, "toe": (0, 0)},
    "hit": {"root": (1.0, 0, -1.5), "rot": {"LowerSpine": (0, 26, 0), "UpperSpine": (0, 14, 0), "Head": (0, -22, 0),
            "RightHumerus": (22, -82, 0), "RightRadius": (0, -12, 0)},
            "feet": {"L": (2.1, 0.1, 0), "R": (-1.1, -0.2, 0)}, "toe": (0, 0)},
    "low": {"root": (1.1, 0, -1.8), "rot": {"LowerSpine": (0, 32, 0), "UpperSpine": (0, 18, 0), "Head": (0, -28, 0),
            "RightHumerus": (22, -58, 0), "RightRadius": (0, -8, 0)},
            "feet": {"L": (2.1, 0.1, 0), "R": (-1.1, -0.2, 0)}, "toe": (0, 0)},
}
for _k in SWING_KEYS.values():
    _k["grip"] = 0.17
LEAP_KEYS.update(SWING_KEYS)       # one table of key poses (`leap_key`)
SWING = [("stand", "ready", 0.6), ("ready",), ("ready", "raise", 0.4), ("ready", "raise", 0.75), ("raise",), ("raise", "coil", 0.5),
         ("coil",), ("coil",), ("coil",), ("coil",), ("coil", "hit", 0.35), ("coil", "hit", 0.75), ("hit",), ("low",), ("low",),
         ("low", "ready", 0.5)]


def leap_key(seq, k):
    """The key pose of frame k: a named key, two mixed, or the pose itself."""
    if isinstance(seq[k], dict):
        return seq[k]
    if len(seq[k]) == 1:
        return LEAP_KEYS[seq[k][0]]
    a, b, t = LEAP_KEYS[seq[k][0]], LEAP_KEYS[seq[k][1]], ease(seq[k][2])
    mix = lambda u, v: tuple(x + (y - x) * t for x, y in zip(u, v))
    return {"grip": a.get("grip", 0.0), "root": mix(a["root"], b["root"]), "toe": mix(a["toe"], b["toe"]),
            "rot": {j: mix(a["rot"].get(j, (0, 0, 0)), b["rot"].get(j, (0, 0, 0))) for j in set(a["rot"]) | set(b["rot"])},
            "feet": {s: mix(a["feet"][s], b["feet"][s]) for s in "LR"}}


def roll(axis, v, w, k):
    """The turn about `axis` (unit) that brings v round to face w, k of the way."""
    return Matrix.Rotation(k * math.atan2(axis.dot(v.cross(w)), v.dot(w) - v.dot(axis) * w.dot(axis)), 3, axis)


def leap_world(bind, base, p):
    """T155: one frame of a keyed clip as md5 world matrices, from `base` (the idle's first frame) and key pose `p`."""
    pos = [m.translation.copy() for m in base]
    idx = {n: i for i, (n, _, _) in enumerate(bind)}
    about = lambda c, R: Matrix.Translation(c) @ R.to_4x4() @ Matrix.Translation(-c)
    D = []
    for i, (name, par, _) in enumerate(bind):
        e = [math.radians(a) for a in p["rot"].get(name, (0, 0, 0))]
        local = about(pos[i], Euler(e, "XYZ").to_matrix())
        if name == "UpperMain":
            local = Matrix.Translation(p["root"]) @ local
        D.append((D[par] if par >= 0 else Matrix.Identity(4)) @ local)
    if p.get("grip"):       # T131: the left fist on the hilt behind the right one, the arm bent to reach it
        hu, ra, ha, rh = idx["LeftHumerus"], idx["LeftRadius"], idx["LeftHand"], idx["RightHand"]
        fist, m = 0.085, 13.5 / 1.8         # bones_gear.py Fit.hand: the fist's middle past the wrist, metres; units a metre
        f = (pos[rh] - pos[idx["RightRadius"]]).normalized()
        a13, a8 = math.radians(13), math.radians(-8)        # and the greatsword's lie in it
        d = Vector((math.cos(a13) * math.cos(a8), math.cos(a13) * math.sin(a8), -math.sin(a13)))
        hold = D[rh] @ (pos[rh] + (f * fist - d * p["grip"]) * m)
        S, E, H = pos[hu], pos[ra], pos[ha]
        T0 = H + (H - E).normalized() * fist * m
        S2, l1, l2 = D[hu] @ S, (E - S).length, (T0 - E).length
        u = hold - S2
        q = min(u.length, l1 + l2 - 1e-4)
        u.normalize()
        out = Vector((0.1, 1, -0.7))
        pole = (out - u * out.dot(u)).normalized()
        ca = max(-1.0, min(1.0, (l1 * l1 + q * q - l2 * l2) / (2 * l1 * q)))
        E2 = S2 + l1 * (ca * u + math.sqrt(1 - ca * ca) * pole)
        Ru = (E - S).rotation_difference(E2 - S2).to_matrix()
        Rl = (Ru @ (T0 - E)).rotation_difference(hold - E2).to_matrix() @ Ru
        moved = {hu: Matrix.Translation(S2) @ Ru.to_4x4() @ Matrix.Translation(-S),
                 ra: Matrix.Translation(E2) @ Rl.to_4x4() @ Matrix.Translation(-E)}
        for i, (_, par, _) in enumerate(bind):
            if i in moved or par in moved:
                D[i] = moved[i] = moved.get(i, moved.get(par))
        if u.length and (hold - S2).length > l1 + l2:
            print("grip out of reach by %.2f units" % ((hold - S2).length - l1 - l2), flush=True)
    for side, (to, on, bend) in p.get("hands", {}).items():      # T197: a hand put `to` arm's lengths from its shoulder (windup.reach)
        hu, ra, ha = idx[side + "Humerus"], idx[side + "Radius"], idx[side + "Hand"]
        S, E, H = pos[hu], pos[ra], pos[ha]
        S2, H1, l1, l2 = D[hu] @ S, D[ha] @ H, (E - S).length, (H - E).length
        H2 = H1.lerp(S2 + to * (l1 + l2), on)
        u = H2 - S2
        q = min(u.length, l1 + l2 - 1e-4)
        u.normalize()
        pole = (D[ra] @ E - (S2 + H2) / 2).lerp(bend * l1, on)
        pole = (pole - u * pole.dot(u)).normalized()
        ca = max(-1.0, min(1.0, (l1 * l1 + q * q - l2 * l2) / (2 * l1 * q)))
        E2 = S2 + l1 * (ca * u + math.sqrt(1 - ca * ca) * pole)
        H2 = S2 + u * q
        Ru = (D[hu].to_3x3() @ (E - S)).rotation_difference(E2 - S2).to_matrix() @ D[hu].to_3x3()
        Rl = (Ru @ (H - E)).rotation_difference(H2 - E2).to_matrix() @ Ru
        moved = {hu: Matrix.Translation(S2) @ Ru.to_4x4() @ Matrix.Translation(-S), ra: Matrix.Translation(E2) @ Rl.to_4x4() @ Matrix.Translation(-E)}
        if side == "Right" and "blade" in p:       # the fist turned until the blade (12 degrees down, 8 out in his stand) points there
            d0 = Vector((math.cos(0.21) * math.cos(0.14), -math.cos(0.21) * math.sin(0.14), -math.sin(0.21)))
            way = (Rl @ d0).lerp(p["blade"], on).normalized()
            Rh = (Rl @ d0).rotation_difference(way).to_matrix() @ Rl
            flat = Rh @ d0.cross(H - E)
            Rh = roll(way, flat, p["glint"] * math.copysign(1, flat.dot(p["glint"])), on) @ Rh
            moved[ha] = Matrix.Translation(H2) @ Rh.to_4x4() @ Matrix.Translation(-H)
        elif "guard" in p:          # the forearm turned until the shield on it faces there (bones_gear.py: its face in his stand)
            Rl = roll((H2 - E2).normalized(), Rl @ Vector((0.5, 0.85, 0.12)), p["guard"], on) @ Rl
            moved[ra] = Matrix.Translation(E2) @ Rl.to_4x4() @ Matrix.Translation(-E)
        for i, (_, par, _) in enumerate(bind):
            if i in moved or par in moved:
                D[i] = moved[i] = moved.get(i, moved.get(par))
    for s, side, toe in (("L", "Left", p["toe"][0]), ("R", "Right", p["toe"][1])):
        fe, sh, ft = idx[side + "Femur"], idx["IK%sLeg" % side], idx[side + "Foot"]
        H, K, A = pos[fe], pos[sh], pos[ft]
        H2, A2 = D[fe] @ H, A + Vector(p["feet"][s])
        l1, l2 = (K - H).length, (A - K).length
        u = A2 - H2
        d = min(u.length, l1 + l2 - 1e-4)
        u.normalize()
        pole = Vector((1, 0, 0)) - u * u.x
        pole = pole.normalized() if pole.length > 1e-6 else Vector((0, 0, 1))
        ca = max(-1.0, min(1.0, (l1 * l1 + d * d - l2 * l2) / (2 * l1 * d)))
        K2 = H2 + l1 * (ca * u + math.sqrt(1 - ca * ca) * pole)
        A2 = K2 + (A2 - K2).normalized() * l2       # out of reach: the leg straight toward its target
        Rf = (K - H).rotation_difference(K2 - H2).to_matrix()
        Rs = (Rf @ (A - K)).rotation_difference(A2 - K2).to_matrix() @ Rf
        D[fe] = Matrix.Translation(H2) @ Rf.to_4x4() @ Matrix.Translation(-H)
        D[sh] = Matrix.Translation(K2) @ Rs.to_4x4() @ Matrix.Translation(-K)
        foot = Matrix.Translation(A2 - A) @ about(A, Euler((0, math.radians(toe), 0), "XYZ").to_matrix())
        for j, (n, par, _) in enumerate(bind):     # the ankle's target, the foot and the toe move as one
            if n in ("Target" + s, side + "Foot", side + "Point"):
                D[j] = foot
    return [D[i] @ base[i] for i in range(len(bind))]


_SWING = {"md5": "idle", "keys": SWING, "ground": True}
_HIT = {"md5": "idle", "keys": {d: flinch.md5_keys(flinch.facing(flinch.BONES, d), 13.5 / 1.8) for d in DIRS}, "ground": True}       # struck (2026-12-25)
_HITL = dict(_HIT, keys={d: flinch.md5_keys(flinch.facing(flinch.other_hand(flinch.BONES), d), 13.5 / 1.8) for d in DIRS})      # the sailors' (2026-12-26)
_CUT = {"md5": "idle", "keys": {d: windup.bones(d, 13.5 / 1.8) for d in DIRS}, "ground": True}      # the Bones' sword and axe (T197); the sailors keep Attack
ANIMALS["skeleton"]["anims"] = dict(ANIMALS["skeleton"]["anims"], Cut=_CUT, Leap={"md5": "idle", "keys": LEAP, "ground": True}, Swing=_SWING, Hit=_HIT, HitL=_HITL)
ANIMALS["skeleton_rare"]["anims"] = dict(ANIMALS["skeleton_rare"]["anims"], Swing=_SWING, Hit=_HIT, Cut=_CUT)      # Barrow Bones' elite too
# T131: the Bones' arms and grave goods and the sailors' (bones_gear.py LOOKS), overlays drawn over `skeleton`; only
# the sailors leap. `render_chars.py t131` renders the six.
for _n in ("bones_sword", "bones_axe", "bones_great", "sailor_cutlass", "sailor_axe", "sailor_hook"):
    ANIMALS[_n] = dict(ANIMALS["skeleton"], garb=_n, super=2, anims={
        k: v for k, v in ANIMALS["skeleton"]["anims"].items()
        if k in ("Idle", "Run", {"bones_great": "Swing", "bones_sword": "Cut", "bones_axe": "Cut"}.get(_n, "Attack"), "Death")
        or k in (("Leap", "HitL") if _n.startswith("sailor_") else ("Hit",))})
TWO_X = [n for n in CHARS if not n.startswith(("hero_", "figure_"))] + ["drowned", "skeleton", "skeleton_rare", "stag",
                                                                         "hind", "boar", "hare", "rook"]
# T150a: the Sellsword's eight sets, its two start-screen figures and the eight weapon sets (worn by every class) at 2x too
TWO_X_SELLSWORD = [n for n in CHARS if n.startswith(("hero_sellsword_", "figure_sellsword_", "hero_w_"))]
# T150b: the Ashcaller's eight sets and two start-screen figures (the weapons are T150a's)
TWO_X_ASHCALLER = [n for n in CHARS if n.startswith(("hero_ashcaller_", "figure_ashcaller_"))]
# T150c: the Saltbinder's eight sets and two start-screen figures at 2x too (its weapons are T150a's)
TWO_X_SALTBINDER = [n for n in CHARS if n.startswith(("hero_saltbinder_", "figure_saltbinder_"))]
for _n in TWO_X + TWO_X_SELLSWORD + TWO_X_ASHCALLER + TWO_X_SALTBINDER:
    (CHARS[_n] if _n in CHARS else ANIMALS[_n])["super"] = 2


# T114: names for a group of sets, so the Kaggle page's COMMAND stays one short line
GROUPS = {"heroes": [n for n in CHARS if n.startswith(("hero_", "figure_")) and not n.startswith(("hero_w_", "hero_h_"))],
          "t219": [n for n in CHARS if n.startswith("hero_h_")],
          "t149": list(dict.fromkeys(TWO_X)), "t150a": TWO_X_SELLSWORD,
          "t131": [n for n in ANIMALS if "garb" in ANIMALS[n]],
          "t150b": TWO_X_ASHCALLER,
          "t150c": TWO_X_SALTBINDER,
          "t198": [n for n in CHARS if n.startswith(("hero_w_", "figure_sellsword_", "figure_saltbinder_")) and "bronze" not in n]}


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    names = [m for a in args for m in GROUPS.get(a, [a])] or list(CHARS) + list(ANIMALS)
    if any(n in ANIMALS for n in names):
        fetch_animals(names)
    if "--test" in sys.argv or any(n in CHARS and "model" not in CHARS[n] for n in names):
        fetch_ual()
    if any(n in CHARS and "ue" in CHARS[n] for n in names):
        fetch_quaternius()
    for n in names:
        if n in CHARS and "model" in CHARS[n]:
            fetch_model(CHARS[n])
    with tempfile.TemporaryDirectory() as tmp:
        if "--test" in sys.argv:
            test_sheet(os.environ.get("CHAR_TEST_DIR", tmp))
        else:
            for name in names:
                if name in ANIMALS:
                    render_animal(name, ANIMALS[name], tmp)
                else:
                    render_char(name, CHARS[name], tmp)
