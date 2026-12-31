#!/usr/bin/env python3
"""T71: dungeon floors from a seed and a few numbers per floor.

Writes data/dungeons.gd (`FLOORS`, merged into the maps `world.gd` `load_map` knows) and a preview per floor,
tools/mockups/floor_<id>.png, plus the contact sheet tools/mockups/floors.png.

T133 (owner: "150x150 another floor and corridors twice as wide"): every floor is ~150x150, its runs 2-6 tiles wide, its
rooms larger in step, the path from `<` to `>` about twice as long; the edges wander (bulges and nibbles that keep every
run 2 wide); the first floors (`warrens`, `hollow`) are generated too, each from a hand-made entrance room stamped in
(`entrance`), and each dungeon has a floor more (`warrens_3`, `hollow_4`).

T142 (owner: "each floor its own shape"): a floor's "shape" picks how build() carves it (shape_burrows .. shape_nave); the
passes after it (thicken, wander, the stairs, the gauntlet, landmarks, pools, packs, the checks) are every floor's.

A floor is: rooms (count, sizes) joined by runs 2-6 tiles wide, extra links so a pack can be
led round and lost (`loops`), dead ends, side dens, `<` and `>` far apart (a path-length target) at a room's far end, the last
GAUNTLET_LEN tiles before `>` widened for the gauntlet, spawn characters thin near `<` and thicker towards `>`,
torches thinning with depth. Boss chambers stay hand-made in data/maps.gd.

Every floor is checked: all floor tiles connected, `<` to `>` within its target, nothing within 6 of `<`; and (the Surveyor
on T133's draft) no rock thinner than MIN_WALL, no rock island under ISLAND_MIN tiles, monsters in packs, not a crowd.
The tools' own failure is a raised AssertionError; a seed that fails is stepped (`seed + 1000 * try`) until one passes.

  python3 tools/gen_dungeon.py            # writes data/dungeons.gd and the previews
  python3 tools/gen_dungeon.py --check    # only generates and checks
"""
import math
import os
import random
import sys
from collections import deque

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GAUNTLET_LEN = 50      # tiles of the way before `>` that are widened
GAUNTLET_W = 10        # ... to this many tiles wide
MIN_RUN = 2            # no run is narrower (every open tile lies in a 2x2 block of open tiles)
NO_SPAWN = 6           # nothing within this many tiles of `<` (world.gd floor_rules)
# The Surveyor on T133's draft (owner: "fix the Surveyor's layout points"):
MIN_WALL = 3           # no wall thinner: every wall tile lies in a 3x3 block of wall (the wall kit's footprints are 3-4 deep)
ISLAND_MIN = 40        # ... and no island of rock smaller than this standing alone in the floor ("stubs and islands cut the
                       # open floor into slivers")
PACK = (2, 5)          # monsters stand in packs ("one crowd with no route through, not packs") of 2-5, more deeper down,
PACK_R = 2             # ... within this of the pack's middle, which has open floor all round it that far,
PACK_GAP = 10          # ... the middles at least this far apart,
WAY_CLEAR = 4          # ... and at least this far off the way from `<` to `>`, so a route runs past them
SINGLES = 0.2          # this share of a floor's monsters stand alone, at least SINGLE_GAP from any other
SINGLE_GAP = 6
BONE_PILE = "%"        # T107b (owner: "larger piles up against walls"): render_props3d.py's heaped bones, a solid prop,
WALL_PILES = 8         # this many against a wall in the rooms and dens, off the way, one tile each (owner, draft 3: "one
# works as a stand alone"; a dead end closed by bones is a wall kit piece, T107c, not props side by side: "they look printed")
BONE_HEAP = "="        # T107c: floor under a bones_x2/bones_y2 piece's heap (the 2x2 tiles before a dead end's end face): impassable

# --- T136 (owner: "Each floor its own look"): each floor its own ground photo (fetch_textures.py FLOOR_PHOTOS, at real
# width: "span" = metres / 1.05), its light (ambient; the torches' colour, reach and strength; the glows' kinds and colour),
# its colour grade and its wall kit's tint ("rock_tint", a modulate on the rendered pieces: over 1 lifts the Hollow Deep's
# near-black stone off the void, T135's note), and its random decals. Two dungeons, two themes: tiles/warrens/, tiles/hollow/.
def grade(sat, con, bri, tint, vig):
    return '{"saturation": %s, "contrast": %s, "brightness": %s, "tint": Color(%s, %s, %s), "vignette": %s}' % ((sat, con, bri) + tint + (vig,))


WARRENS_LOOK = {   # the Upper Runs: dry sandy earth and roots
    "ambience": "cave", "theme": "warrens", "ground": "earth", "span": 1.9, "ambient": (0.25, 0.2, 0.155),
    "grade": grade(0.88, 1.05, 1.03, (1.07, 0.98, 0.87), 0.55), "rock_tint": (1.1, 1.02, 0.92),
    "torch": ((1.0, 0.7, 0.38), 330, 1.05), "glow_kinds": ["ember"], "glow_light": (1.0, 0.45, 0.12), "glow_chance": 0.0,
    "day": ((0.72, 0.87, 1.0), 360, 1.25, 0.7),      # T191: the daylight on the way out's steps
    "pool": 0.55, "stair": ((1.0, 0.72, 0.42), 440, 1.25, 0.6), "glow_power": 1.0,      # T146 (below)
    "decals": (["crack", "bones", "rubble", "roots"], 0.1),
}
DEEP_LOOK = dict(WARRENS_LOOK, ground="ash", span=2.86, ambient=(0.2, 0.16, 0.145),   # the Deep Runs: packed ash, ember vents
                 grade=grade(0.8, 1.07, 1.0, (1.03, 0.95, 0.9), 0.57), rock_tint=(0.9, 0.84, 0.8),
                 torch=((1.0, 0.62, 0.3), 300, 1.0), stair=((1.0, 0.66, 0.36), 420, 1.2, 0.6), glow_power=1.15, glow_chance=0.012, decals=(["ash", "ash", "crack", "bones", "rubble"], 0.14))
CINDER_LOOK = dict(WARRENS_LOOK, ground="cinder", span=2.86, ambient=(0.22, 0.13, 0.11),   # scorched black rock, glowing seams
                   grade=grade(0.95, 1.1, 1.04, (1.08, 0.92, 0.84), 0.58), rock_tint=(0.8, 0.72, 0.68),
                   torch=((1.0, 0.56, 0.26), 270, 0.9), glow_kinds=["seam", "ember"], glow_light=(1.0, 0.24, 0.05),
                   stair=((1.0, 0.9, 0.72), 460, 1.6, 1.0), glow_power=1.7,   # (Weatherby: the way down lost in the red)
                   glow_chance=0.03, decals=(["ash", "crack", "rubble"], 0.12))
HOLLOW_LOOK = {    # the Barrow Passage: packed earth and grave slabs
    "ambience": "cave", "theme": "hollow", "ground": "earth", "span": 1.9, "ambient": (0.17, 0.2, 0.25),
    "grade": grade(0.76, 1.08, 1.0, (0.92, 1.0, 1.04), 0.58), "rock_tint": (1.4, 1.45, 1.45),
    "torch": ((1.0, 0.74, 0.5), 280, 0.9), "glow_kinds": [], "glow_light": (0.6, 0.9, 0.85), "glow_chance": 0.0,
    "day": ((0.72, 0.86, 1.0), 330, 0.85, 0.6),
    "pool": 1.0,      # (Weatherby, draft 1: "warm each pool where it meets the cold stone")
 "stair": ((0.95, 0.8, 0.62), 420, 1.15, 0.55), "glow_power": 1.0,
    "decals": (["crack", "bones", "rubble", "roots"], 0.08),
}
OSSUARY_LOOK = dict(HOLLOW_LOOK, ground="dust", span=2.36, ambient=(0.19, 0.205, 0.24),   # dust and bones
                    grade=grade(0.7, 1.06, 1.02, (0.97, 0.99, 1.0), 0.58), rock_tint=(1.5, 1.5, 1.46),
                    torch=((1.0, 0.75, 0.52), 280, 0.9), decals=(["bones", "bones", "crack", "rubble"], 0.14))
CRYPTS_LOOK = dict(HOLLOW_LOOK, ground="flags", span=1.9, ambient=(0.16, 0.195, 0.235),   # wet flags and black water
# (T136: each Hollow floor darker than the one above it, as T73 set it and `dungeon2.gd` checks)
                   grade=grade(0.74, 1.1, 1.0, (0.88, 1.0, 1.05), 0.6), rock_tint=(1.32, 1.42, 1.45),
                   torch=((1.0, 0.72, 0.48), 300, 1.0), ambience="cave_wet", air=(0.7, 0.8, 0.84), shimmer=((0.5, 0.78, 0.86), 0.32), decals=(["crack", "bones", "rubble"], 0.08))
NAVE_LOOK = dict(HOLLOW_LOOK, ground="saltflags", span=2.26, ambient=(0.15, 0.185, 0.23),   # salt-crusted flags, standing water
                 grade=grade(0.68, 1.08, 1.02, (0.9, 1.0, 1.06), 0.6), rock_tint=(1.55, 1.62, 1.62),   # (T133's Surveyor: lifted)
                 torch=((1.0, 0.74, 0.5), 300, 1.0), ambience="cave_wet", air=(0.74, 0.82, 0.86), shimmer=((0.55, 0.8, 0.88), 0.36), decals=(["salt", "crack", "rubble"], 0.1))
# T146 (owner, Gate 16: "Lighting and mood"): each floor's light pushed past T136's: the Upper Runs dry and warm, the Deep
# Runs' vents and the Cinder Galleries' seams red through a darker air (`glow_power`), the Hollow Deep cold (blue air, pale
# torches, its stone lifted further off the void); `pool` a warm pool on the stone round each sconce (lighting.gdshader),
# `stair` the light on each < and > [colour, radius, strength, pool]; the Crypts and the Nave's water `shimmer`s and drips
# (`ambience` "cave_wet": the drip sounds come from the drips seen), `air` its mist's colour (air.gd).
# Clutter by room kind (owner: "Clutter and set pieces"; render_props3d.py T136): a den's nest and bones, a run's rubble,
# roots and fallen stone, a crypt's urns and broken bier, weed and salt at the water's edge (webs in corners
# dropped on Weatherby's draft 1: "a flat white fan of thin lines that reads as a drawing"; coffins dropped by the owner
# at draft 2, until they are reworked: render_props3d.py keeps `coffin`).
# Chars: solid props (N nest, F fallen stone or arch, U urns) and structures (Y a bier: two tiles) block;
# ground clutter (CLUTTER_DECALS: a decal on a walkable tile) does not. Per floor: per den, per room, and a floor's total
# along its runs, at its water's edge and in its inner corners.
CLUTTER_DECALS = {"r": "rubble", "t": "roots", "l": "slab", "e": "weed", "z": "salt", "o": "bones"}
SOLIDS = {"N": "nest", "F": "fallen", "U": "urns"}
STRUCTS = {"Y": "bier", "K": "coffin", "A": "altar"}   # (T144: the coffin reworked, back in the Drowned Crypts; T145: the altar)
LM_PROPS = {"B": "bell", "M": "smelter", "T": "digtools"}   # T145: the landmark rooms' one-offs (render_props3d.py), solid
TORCH_HEIGHT = 66      # px above a face's foot: ~1.4 m up the 2.3 m wall pieces (T135's note: they hung at 0.5 m)
SOLID_CHARS = "".join(SOLIDS) + "".join(STRUCTS) + "".join(LM_PROPS)
CLUTTER = {
    "warrens": {"den": {"N": 1, "o": 3}, "room": {"r": 2, "t": 2}, "run": {"t": 70, "r": 50, "F": 12}, "corner": {}},
    "warrens_2": {"den": {"N": 1, "o": 3}, "room": {"r": 3}, "run": {"r": 70, "t": 15, "F": 14}, "corner": {}},
    "warrens_3": {"den": {"o": 2}, "room": {"r": 3}, "run": {"r": 80, "F": 16}, "corner": {}},
    "hollow": {"den": {"o": 3}, "room": {"l": 3, "U": 1}, "run": {"t": 40, "r": 40, "F": 10}, "corner": {}},
    "hollow_2": {"den": {"o": 4}, "room": {"o": 3, "U": 1, "Y": 1}, "run": {"r": 50, "o": 30, "F": 10}, "corner": {}},
    "hollow_3": {"den": {"o": 2}, "room": {"U": 2, "Y": 1}, "run": {"r": 50, "F": 10}, "edge": {"e": 70}, "corner": {}},
    "hollow_4": {"den": {"o": 2}, "room": {"Y": 1, "U": 1}, "run": {"r": 40, "F": 10}, "edge": {"z": 80}, "corner": {}},
}
# T137 (owner: "Landmark rooms"): hand-made rooms stamped into the generated floors, each with a purpose: a chest (`C`, a
# loot roll one tier up: data/items.gd CHESTS), an elite (`!`: the floor's first kind, always elite: the map's
# "elite_tiles") and a line of lore (STORY.md's voice: the Ember short and hungry, the Hollow slow and quiet), shown by
# landmarks.gd the first time the hero walks in. Rows: `#` rock (every rock tile in a MIN_WALL block, the box's margin
# counting), `+` the door (on the border; a run leaves it along `out` to the nearest floor), `=` a bones piece's heap
# (2x2 under a 2-wide face of rock: lay_walls puts the wall kit's bones piece there), other chars as the floors use them.
# Its light (the Surveyor, draft 1: "almost entirely black"): `torches` rock tiles of its back walls that always get a
# torch (the map's "torch_at"), `lights` (x, y, radius, strength) and `fires` (x, y, size) in the map's own keys.
# Doors face down-screen (+x or +y), so the walls the camera sees are the room's back. Placed after the gauntlet in rock
# MIN_WALL clear all round, off the way and LM_CLEAR from either stair; the passes after it leave its tiles alone.
# T145 (owner, Gate 16: "at least two on every floor"): fourteen rooms, two or more a floor, built from T143's and T144's
# pieces (landmark_pieces): `pieces` (id, x, y) a set piece stood at its frame (a column's tile `_` in the rows; pews on
# the room's water), `door_piece` a curtain of roots or a carved lintel over the door, `dress` {kind: n} wall dressings
# (timber, beam, slabs, niche) in place of runs of 4 on its back walls; and one-offs: LM_PROPS (the dig's tools, the
# smelter, the bell) and the altar (`A`, a 2x1 structure). `turn: False` keeps a room as drawn (pews have no x piece).
# T143 (owner, Gate 16: "Set pieces in runs"): rendered one-offs along the Warrens' runs (render_rocks.py SETS, EDGES),
# each floor its own: the Upper Runs curtains of roots across a run, the Deep Runs shored runs and a shoring's cap come down
# across one, the Cinder Galleries chasms across a gallery on plank bridges; every Warrens floor's near edges break into the
# black (world.gd draws the lips and the chasms' drops as decals, the floor's "lips"). Its own rng: the floors are unchanged.
# T144 (T143's way, for the Hollow Deep): the Barrow Passage carved lintels over passages 3 wide and grave slabs stood
# against its runs, the Ossuary bone niches in its walls, the Sunken Nave columns down its aisles' edge on the water,
# fallen ones' drums lying in it and drowned pews (`nave_pieces`); the Drowned Crypts' coffins are clutter (`K`). Every
# Hollow floor gets "lips" too.
SET_PIECES = {"warrens": {"roots": 10}, "warrens_2": {"timber": 8, "beam": 4}, "warrens_3": {"chasm": 2},
              "hollow": {"lintel": 8, "slabs": 8}, "hollow_2": {"niche": 16}, "hollow_3": {"coffin": 10}, "hollow_4": {"column": 7, "colfall": 4, "pews": 6}}
SET_DEEP = {"beam": 3, "timber": 2, "slabs": 4, "niche": 4}   # (T144 draft 1, the Surveyor: 3 wide past a niche wall)   # floor this deep in front of a run a dressing replaces
BAY_FROM = 14          # T191: an edge straight this long is ruled (tools/tile_check.py RULED_RUN)
SET_GAP = 14           # tiles between set pieces
SET_SOLID = "_"        # the floor under a set piece's solid cells (a post, the fallen beam): impassable, the floor's ground
CHASM = " "            # a chasm: void with no block (no wall rises from it and no torch hangs over it)
BRIDGE = "b"           # its bridge's deck while the floor is made (written as CHASM: the bridge's planks walk it)
SET_BASES = ("roots_x3", "roots_y3", "timber_x4", "timber_y4", "beam_x4", "beam_y4", "bridge_x4",
             "lintel_x3", "lintel_y3", "slabs_x4", "slabs_y4", "niche_x4", "niche_y4", "column", "colfall_x4", "pews_y3")
CHEST = "C"
ELITE = "!"
LM_REACH = 24          # the door's run reaches floor within this many tiles
LM_CLEAR = 15          # the room this far (walking) from `<` and `>`
LANDMARKS = {
    "warrens": [{
        "id": "dig", "name": "The Abandoned Dig", "out": (0, 1), "dress": {"timber": 2},
        "lore": "Picks dropped mid-swing. They dug toward the warm. Something dug back.",
        "torches": [(5, 0), (0, 5)], "lights": [(5, 3, 300.0, 1.1)],
        "rows": [
            "################",
            "###T.........###",
            "##..r.........##",
            "#....rr....r...#",
            "#...rr.....C...#",
            "#.r.......r....#",
            "#.....t........#",
            "#..a.......c...#",
            "#..........r...#",
            "##............##",
            "####........####",
            "######+++#######",
        ]}, {
        "id": "rootfall", "name": "The Root Fall", "out": (0, 1), "dress": {"beam": 1}, "door_piece": "roots",
        "lore": "The roof came down here. The roots came after it, thirsty. The young ones sleep in them now.",
        "torches": [(0, 6)], "lights": [(3, 3, 340.0, 1.4)],
        "rows": [
            "##############",
            "##FF........##",
            "#FFF..t.t....#",
            "#FF.!........#",
            "#Ft..t.......#",
            "#t.......N...#",
            "#....t.......#",
            "#..........t.#",
            "#.N......r...#",
            "##...r......##",
            "###........###",
            "####......####",
            "#####+++######",
        ]}],
    "warrens_2": [{
        "id": "hearth", "name": "The Foxes' Hearth", "out": (0, 1),
        "lore": "Warm here. They gnaw the old bones and wait for me. So do you.",
        "torches": [(9, 0), (0, 7)], "fires": [(8.6, 7.1, 2.4), (9.4, 7.6, 1.3)], "lights": [(9, 8, 340.0, 1.5)],   # (T145: the fire read faintly)
        "rows": [
            "##################",
            "#######......#####",
            "####...........###",
            "###..t...!......##",
            "##..N...........##",
            "##.......o.o.....#",
            "#.....o%%%o......#",
            "#....o.%%%%......#",
            "#..a...o%o...a...#",
            "##..a....o....a..#",
            "##.............N.#",
            "###.............##",
            "####...........###",
            "#####.........####",
            "#######+++########",
        ]}, {
        "id": "pit", "name": "The Ember Pit", "out": (1, 0),
        "lore": "The floor is warm as a belly here. Lie down. Sleep. We will wake you.",
        "torches": [(5, 0), (0, 5)], "fires": [(3.3, 5.4, 1.2)], "lights": [(3, 6, 300.0, 1.2)],
        "rows": [
            "###############",
            "##...........##",
            "#..*.*....k...#",
            "#.*!**..r.....#",
            "#**.*.........#",
            "#.*.*.........+",
            "#*C**...r.....+",
            "#.**.*........+",
            "#*.*..........#",
            "#..*.......r..#",
            "##.....k.....##",
            "###.........###",
            "###############",
        ]}],
    "warrens_3": [{
        "id": "gallery", "name": "The Fallen Gallery", "out": (1, 0),
        "lore": "Scratched in the fallen stone: \"Dug for salt. Found it warm. Ran.\"",
        "torches": [(5, 1), (20, 0)], "lights": [(6, 3, 300.0, 1.3), (14, 3, 340.0, 1.5), (12, 7, 340.0, 1.5), (19, 2, 300.0, 1.4)], "dress": {"beam": 1, "timber": 1},   # (T145: the collapse read faintly)
        "rows": [
            "##########################",
            "#######.......#####.....##",
            "####.*C*.r...FF.r...r....#",
            "###.......r.FFFr.........#",
            "##..r.......rFF.....r....#",
            "##.....r..........r......+",
            "##.*........r......r.....+",
            "##...r.....rFF...........+",
            "###.......FFFFr......r...#",
            "#####....##########......#",
            "##########################",
        ]}, {
        "id": "smelter", "name": "The Cold Smelter", "out": (0, 1), "dress": {"timber": 1},
        "lore": "Cold for years. In the soot on its lip: \"Not salt. Not silver. It moved in the fire.\"",
        "torches": [(8, 0), (0, 5)], "lights": [(5, 3, 300.0, 1.2)],
        "rows": [
            "################",
            "###_M_.......###",
            "#..r...r.......#",
            "#.r...r.r......#",
            "#....*....!....#",
            "#..r.....r..C..#",
            "#.*....r.......#",
            "#....r.....*...#",
            "#..........r...#",
            "##............##",
            "####........####",
            "######+++#######",
        ]}],
    "hollow": [{
        "id": "shrine", "name": "The Barrow Shrine", "out": (0, 1),
        "lore": "Cut in the bier's edge: \"Salt on her, salt round her. Let the cold lie down.\"",
        "torches": [(5, 0), (0, 6)], "lights": [(8, 3, 280.0, 0.9)],
        "rows": [
            "################",
            "#####.lYYl.#####",
            "###.U.l..lU.####",
            "##....l..lC....#",
            "##.............#",
            "#..............#",
            "#...l.......o..#",
            "#..............#",
            "##.......l.....#",
            "###...........##",
            "####.........###",
            "#####.......####",
            "#######+++######",
        ]}, {
        "id": "walk", "name": "The Mourners' Walk", "out": (1, 0), "dress": {"slabs": 2}, "door_piece": "lintel",
        "lore": "They walked her down here slowly, salt in their hands. The salt is still on the floor. So is she.",
        "torches": [(0, 3)], "lights": [(3, 2, 280.0, 0.9)],
        "rows": [
            "######################",
            "#YY..U.........U.....#",
            "#..z.......l.........#",
            "#..l.l...l..l...l....+",
            "#.z...l.......l......+",
            "#..l....l..l.......l.+",
            "#.C........z.........#",
            "##U.................##",
            "######################",
        ]}],
    "hollow_2": [{
        "id": "bone_hall", "name": "The Bone Hall", "out": (1, 0),
        "lore": "So many, resting. Lie down a while among them. No one will wake you.",
        "torches": [(10, 0), (16, 0)],
        "rows": [
            "########################",
            "###==..==...==....==..##",
            "###==..==...==....==...#",
            "#........o.......o.....#",
            "#..U.q..........U......+",
            "#..!.o................o+",
            "#...q.............o....+",
            "##....o..........U.....#",
            "####..............######",
            "########################",
        ]}, {
        "id": "sorting", "name": "The Sorting Room", "out": (0, 1), "dress": {"niche": 1},
        "lore": "Skulls to one side. Long bones to the other. Someone kept count once, and then stopped.",
        "torches": [(5, 0), (0, 6)], "lights": [(10, 6, 280.0, 0.9)],
        "rows": [
            "##################",
            "##==...==...==...#",
            "##==...==...==...#",
            "#................#",
            "#.....%%...%.YY..#",
            "#......%....!o...#",
            "#..........%%.C..#",
            "#....%...o.......#",
            "#.............o..#",
            "##..............##",
            "####..........####",
            "#######+++########",
        ]}],
    "hollow_3": [{
        "id": "vault", "name": "The Flooded Vault", "out": (0, 1),
        "lore": "The sea came in and they did not mind. Nothing minds, down here.",
        "torches": [(6, 0), (10, 0)], "lights": [(6, 3, 320.0, 1.1), (9, 13, 300.0, 1.0), (8, 8, 240.0, 0.7)],
        "rows": [
            "####################",
            "#####.......########",
            "###....C..U..~~~####",
            "##..U.......~~~~~~##",
            "##.....!...~~~~~~~~#",
            "#~~.......~~~~~~~~~#",
            "#~~~~e..l.~~~~~~~~~#",
            "#~~~~~~..~~~~~~~~~~#",
            "#~~~~~~.l~~~~~~~~~~#",
            "#~~~~~~~..~~~~~~~~~#",
            "##~~~~~~l.e~~~~~~~##",
            "##~~~~~e..~~~~~~~###",
            "###~~~~..l~~~~~~####",
            "####~~~...~~~~######",
            "#####~...e..~~######",
            "##########+++#######",
        ]}, {
        "id": "dry", "name": "The Last Dry Crypt", "out": (0, 1), "door_piece": "lintel",
        "lore": "When the sea came in they carried their dead up here, to the dry. Then the sea came up too.",
        "torches": [(4, 0), (0, 3)], "lights": [(8, 3, 300.0, 1.0), (4, 2, 260.0, 1.0), (12, 4, 260.0, 1.0)],
        "rows": [
            "#################",
            "##..KK...U...KK.#",
            "#...............#",
            "#.U..KK....C....#",
            "#.........!.....#",
            "#..e.......KK...#",
            "#~~...........~~#",
            "#~~~~.e...~~~~~~#",
            "#~~~~~~...~~~~~~#",
            "##~~~~~...~~~~~##",
            "###~~~~...~~~~###",
            "#####~~...~~#####",
            "#######+++#######",
        ]}],
    "hollow_4": [{
        "id": "bell", "name": "The Fallen Bell", "out": (0, 1),
        "pieces": [("column", 4, 1), ("column", 14, 1), ("column", 3, 5), ("column", 13, 5)],
        "lore": "It rang the drowned to prayer. When the tower fell it came down through the floor. Put your ear to it. It is ringing still.",
        "torches": [(0, 4)], "lights": [(8, 5, 320.0, 1.2)],
        "rows": [
            "#################",
            "##.._........._.#",
            "#...............#",
            "#..z..!..r..z...#",
            "#......___......#",
            "#.._..._B_..._..#",
            "#......___......#",
            "#..r.......z....#",
            "#~~~.........~~~#",
            "#~~~~.......~~~~#",
            "##~~~.......~~~##",
            "###~~.......~~###",
            "#####.......#####",
            "#######+++#######",
        ]}, {
        "id": "altar", "name": "The Drowned Altar", "out": (0, 1), "turn": False,
        "pieces": [("column", 4, 1), ("column", 14, 1), ("column", 6, 4), ("column", 12, 5), ("column", 6, 7),
                   ("pews_y3", 2, 5), ("pews_y3", 14, 5)],
        "lore": "Kneel, the sea told them, and they knelt. They are kneeling still.",
        "torches": [(7, 0), (11, 0)], "lights": [(8, 2, 360.0, 1.5), (9, 9, 260.0, 0.9)],
        "rows": [
            "##################",
            "###._...AA...._###",
            "##..!...........##",
            "#..C.............#",
            "#~~~~~_......~~~~#",
            "#~~~~~......_~~~~#",
            "#~~~~~.......~~~~#",
            "#~~~~~_......~~~~#",
            "#~~~~~.......~~~~#",
            "#~~~~~.......~~~~#",
            "##~~~~.......~~~##",
            "###............###",
            "####..........####",
            "#######+++########",
        ]}],
}
ELITE_CHANCE = 0.06    # MonsterTypes.ELITE["chance"]; a floor's "elite" overrides it ("elite_chance")

ENTRANCE = [          # the hand-made entrance room of a first floor (under 20x20): `<` with its landing `u`, the start `S`
    "##########",
    "#........#",
    "#.u<.....#",
    "#........#",
    "#...S....#",
    "#........#",
    "#........#",
    "##########",
]

FLOORS = [
    {   # floor 1 of the Warrens: the Upper Runs (was hand-made); its door is Saltmere's `R`
        "id": "warrens", "name": "The Upper Runs", "look": WARRENS_LOOK, "seed": 7101,
        "size": (150, 150), "shape": "burrows", "rooms": 26, "room_w": (7, 12), "room_h": (7, 11),
        "loops": 0.4, "dead_ends": 30, "dens": 12, "rag": (0.06, 0.1), "vents": 14, "bays": True,
        "target": (170, 330), "spawn": (0.006, 0.030), "torch": 0.20,
        "entrance": (10, 12),
        "kinds": {"a": ("ashen", 3), "c": ("cub", 2)}, "gauntlet": ["ashen", "cub"], "gauntlet_n": 8,
        "mouth": ("saltmere", "R"), "up": ("saltmere", "R"), "up_stair": False, "down": ("warrens_2", "u"),
        "up_name": "Saltmere", "down_name": "Down",
    },
    {   # floor 2: tangled runs, side dens, ember vents
        "id": "warrens_2", "name": "The Deep Runs", "look": DEEP_LOOK, "seed": 7201,
        "size": (150, 150), "shape": "cavern", "cavern": (64, 54), "pillars": 9, "rooms": 11, "room_w": (10, 16),
        "room_h": (9, 15), "loops": 0.45, "dead_ends": 8, "dens": 6, "vents": 30,
        "target": (180, 340), "spawn": (0.006, 0.032), "torch": 0.20,
        # T138: the Warrens' own below the first floor; the Ashen Fox stays first (the Foxes' Hearth's elite)
        "kinds": {"a": ("ashen", 2), "k": ("gnawer", 3)}, "gauntlet": ["gnawer", "ashen"], "gauntlet_n": 8,
        "mouth": ("saltmere", "R"), "up": ("warrens", "v"), "down": ("warrens_3", "u"), "up_name": "Up", "down_name": "Down",
    },
    {   # T133 floor 3: the warmest floor, ember vents everywhere, more elites
        "id": "warrens_3", "name": "The Cinder Galleries", "look": CINDER_LOOK, "seed": 7401, "elite": 0.12,
        "size": (150, 150), "shape": "galleries", "halls": 3, "cuts": 2, "rooms": 14, "room_w": (10, 15), "room_h": (8, 11),
        "dead_ends": 6, "dens": 24, "rag": (0.03, 0.03), "vents": 70, "bays": 10,
        "target": (180, 340), "spawn": (0.007, 0.035), "torch": 0.25,
        "kinds": {"x": ("cinder_gnawer", 3), "k": ("gnawer", 2)}, "gauntlet": ["cinder_gnawer", "gnawer"], "gauntlet_n": 10,   # T138
        "mouth": ("saltmere", "R"), "up": ("warrens_2", "v"), "down": ("warrens_den", "u"), "up_name": "Up", "down_name": "Down",
    },
    {   # floor 1 of the Hollow Deep: the Barrow Passage (was hand-made); its door is Saltmere's `E`
        "id": "hollow", "name": "The Barrow Passage", "look": HOLLOW_LOOK, "seed": 7001,
        "size": (150, 150), "shape": "barrow", "bands": 4, "cross": 1, "rooms": 24, "dens": 8,
        "dead_ends": 10, "rag": (0.12, 0.08), "vents": 0,
        "target": (170, 330), "spawn": (0.006, 0.030), "torch": 0.18,
        "entrance": (12, 120),
        "kinds": {"g": ("gloom", 3), "p": ("pup", 2)}, "gauntlet": ["gloom", "pup"], "gauntlet_n": 8,
        "mouth": ("saltmere", "E"), "up": ("saltmere", "E"), "up_stair": False, "down": ("hollow_2", "u"),
        "up_name": "Saltmere", "down_name": "Down",
    },
    {   # floor 2: rooms of niches and bone-lined runs
        "id": "hollow_2", "name": "The Ossuary", "look": OSSUARY_LOOK, "seed": 7301,
        "size": (150, 150), "shape": "ossuary", "grid": (6, 6), "rooms": 14, "loops": 0.3,
        "dead_ends": 12, "dens": 14, "rag": (0.05, 0.05), "vents": 0,
        "target": (180, 340), "spawn": (0.006, 0.030), "torch": 0.17,
        "kinds": {"q": ("chitter", 3), "w": ("barrow", 2)}, "gauntlet": ["chitter", "barrow"], "gauntlet_n": 8,   # T138
        "mouth": ("saltmere", "E"), "up": ("hollow", "v"), "down": ("hollow_3", "u"), "up_name": "Up", "down_name": "Down",
    },
    {   # floor 3: flooded galleries (`~` water to go round), the darkest, more elites at the way down
        "id": "hollow_3", "name": "The Drowned Crypts", "look": CRYPTS_LOOK, "seed": 7302, "elite": 0.15,
        "size": (150, 150), "shape": "crypts", "rooms": 16, "room_w": (12, 19), "room_h": (10, 15), "basin": 7,
        "loops": 0.35, "dead_ends": 8, "dens": 6, "rag": (0.1, 0.08), "vents": 0, "pools": 6,
        "target": (180, 340), "spawn": (0.007, 0.034), "torch": 0.08,
        "kinds": {"j": ("crawler", 3), "m": ("grubber", 2)}, "gauntlet": ["crawler", "grubber"], "gauntlet_n": 10,   # T138
        "mouth": ("saltmere", "E"), "up": ("hollow_2", "v"), "down": ("hollow_4", "u"), "up_name": "Up", "down_name": "Down",
    },
    {   # T133 floor 4: flooded galleries under a drowned church, the deepest and darkest
        "id": "hollow_4", "name": "The Sunken Nave", "look": NAVE_LOOK, "seed": 7501, "elite": 0.18,
        "size": (150, 150), "shape": "nave", "nave": (112, 5, 16), "chapels": 12, "rooms": 12, "room_w": (10, 16),
        "room_h": (9, 13), "loops": 0.4, "dead_ends": 8, "dens": 6, "rag": (0.1, 0.08), "vents": 0, "pools": 110,
        "target": (180, 340), "spawn": (0.007, 0.036), "torch": 0.06,
        "kinds": {"m": ("grubber", 3), "j": ("crawler", 2)}, "gauntlet": ["grubber", "crawler"], "gauntlet_n": 12,   # T138: its toughest leads
        "mouth": ("saltmere", "E"), "up": ("hollow_3", "v"), "down": ("hollow_chamber", "u"), "up_name": "Up", "down_name": "Down",
    },
]

D4 = ((1, 0), (-1, 0), (0, 1), (0, -1))
D8 = D4 + ((1, 1), (-1, 1), (1, -1), (-1, -1))
OPEN_NOT = "# "


class Floor:
    def __init__(self, spec, seed):
        self.spec = spec
        self.rng = random.Random(seed)
        self.w, self.h = spec["size"]
        self.g = [["#"] * self.w for _ in range(self.h)]
        self.rooms = []      # (x0, y0, x1, y1) inclusive
        self.dens = []
        self.hub = {}        # room -> the tile its runs meet (its core's middle: an uneven room's box middle may be rock)
        self.entrance_up = None
        self.entrance_box = None
        self.stubs = []      # T107b: the dead ends (x, y, dx, dy, px, py, n)
        self.heaps = 0       # T107c: dead ends closed by bones (bone_ends)
        self.lock = set()    # T137: the landmarks' tiles (no later pass changes them) ...
        self.lock_near = set()   # ... and their surroundings (no spawn or clutter of the floor's own)
        self.marks = []
        self.elites = []
        self.lm_faces = set()    # the landmarks' bones faces for lay_walls (as bone_ends gives them)
        self.first = 0           # T142: rooms[0] is the entrance's when the floor has one
        self.keep = set()        # ... rock the bulges never bite (the Deep Runs' pillars)
        self.square = set()      # ... worked rooms and their walls, which the bulges and shelves leave square
        self.dry = set()         # ... floor the pools leave dry (the Sunken Nave's aisles)

    # -- carving ------------------------------------------------------------------------------------------------
    def inside(self, x, y):
        return 1 <= x < self.w - 1 and 1 <= y < self.h - 1

    def carve(self, x, y):
        if self.inside(x, y) and self.g[y][x] == "#":
            self.g[y][x] = "."

    def carve_rect(self, x0, y0, x1, y1):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.carve(x, y)

    def all_rock(self, x0, y0, x1, y1):
        if x0 < 1 or y0 < 1 or x1 > self.w - 2 or y1 > self.h - 2:
            return False
        return all(self.g[y][x] == "#" for y in range(y0, y1 + 1) for x in range(x0, x1 + 1))

    def paint(self, pts, width, ch=".", over="#"):
        """A brush `width` tiles square along the centre line `pts`: the tiles under it that are `over` become `ch`."""
        lo, hi = -((width - 1) // 2), width // 2
        for x, y in pts:
            for yy in range(y + lo, y + hi + 1):
                for xx in range(x + lo, x + hi + 1):
                    if self.inside(xx, yy) and self.g[yy][xx] in over:
                        self.g[yy][xx] = ch

    def clamp(self, v, axis, pad=8):
        return min(max(v, pad), (self.w if axis == 0 else self.h) - pad - 1)

    def leg(self, a, b):
        """The centre line of an L from a to b (along x first or along y first, at random)."""
        (ax, ay), (bx, by) = a, b
        sx, sy = (1 if bx >= ax else -1), (1 if by >= ay else -1)
        xs, ys = range(ax, bx + sx, sx), range(ay, by + sy, sy)
        if self.rng.random() < 0.5:
            return [(x, ay) for x in xs] + [(bx, y) for y in ys]
        return [(ax, y) for y in ys] + [(x, by) for x in xs]

    def jog(self, a, b):
        """T133's run: an L, a long one jogging through a wandering midpoint so it is no ruler-straight L."""
        if abs(a[0] - b[0]) + abs(a[1] - b[1]) > 36:
            m = (self.clamp((a[0] + b[0]) // 2 + self.rng.randint(-9, 9), 0), self.clamp((a[1] + b[1]) // 2 + self.rng.randint(-9, 9), 1))
            return self.leg(a, m) + self.leg(m, b)
        return self.leg(a, b)

    def zed(self, a, b):
        """A worked hall from a to b: along its long axis to a point near halfway, across, and on (it meets both ends
        square, as a mason cuts it)."""
        (ax, ay), (bx, by) = a, b
        if abs(bx - ax) >= abs(by - ay):
            mx = (ax + bx) // 2 + self.rng.randint(-3, 3)
            return self.leg_axis(a, (mx, ay), 0) + self.leg_axis((mx, ay), (mx, by), 1) + self.leg_axis((mx, by), b, 0)
        my = (ay + by) // 2 + self.rng.randint(-3, 3)
        return self.leg_axis(a, (ax, my), 1) + self.leg_axis((ax, my), (bx, my), 0) + self.leg_axis((bx, my), b, 1)

    @staticmethod
    def leg_axis(a, b, axis):
        s = 1 if b[axis] >= a[axis] else -1
        return [((t, a[1]) if axis == 0 else (a[0], t)) for t in range(a[axis], b[axis] + s, s)]

    def wind(self, a, b, sway, step=(5, 9)):
        """A winding centre line from a to b: a waypoint every 5-9 tiles along it, pushed sideways by a random walk of at
        most `sway` tiles (none at either end), joined by short Ls."""
        rng = self.rng
        (ax, ay), (bx, by) = a, b
        d = math.hypot(bx - ax, by - ay)
        n = max(1, round(d / rng.randint(*step)))
        nx, ny = (-(by - ay) / d, (bx - ax) / d) if d else (0.0, 0.0)
        pts, prev, off = [], a, 0.0
        for k in range(1, n):
            t = k / n
            off = max(-sway, min(sway, off + rng.uniform(-3, 3)))
            amp = off * min(1.0, 3 * min(t, 1 - t))
            q = (self.clamp(round(ax + (bx - ax) * t + nx * amp), 0, 4), self.clamp(round(ay + (by - ay) * t + ny * amp), 1, 4))
            pts += self.leg(prev, q)
            prev = q
        return pts + self.leg(prev, b)

    def gallery(self, axis, at, a, b):
        """A worked gallery's centre line along `axis` (0 x, 1 y) from a to b, nearly straight: a jog of 2 every 30-50."""
        rng = self.rng
        pts, t = [], a
        while t < b:
            nt = min(b, t + rng.randint(30, 50))
            pts += [((u, at) if axis == 0 else (at, u)) for u in range(t, nt + 1)]
            if nt < b:
                na = at + rng.choice((-2, 2))
                st = 1 if na > at else -1
                pts += [((nt, v) if axis == 0 else (v, nt)) for v in range(at, na + st, st)]
                at = na
            t = nt
        return pts

    def room_free(self, r, pad=3):
        x0, y0, x1, y1 = r
        if x0 < 3 or y0 < 3 or x1 > self.w - 4 or y1 > self.h - 4:
            return False
        for o in self.rooms + self.dens:
            if not (x1 + pad < o[0] or o[2] + pad < x0 or y1 + pad < o[1] or o[3] + pad < y0):
                return False
        return True

    def centre(self, r):
        return self.hub.get(r, ((r[0] + r[2]) // 2, (r[1] + r[3]) // 2))

    # -- rooms of each kind ----------------------------------------------------------------------------------------
    def carve_ellipse(self, cx, cy, rx, ry):
        for y in range(int(cy - ry) - 1, int(cy + ry) + 2):
            for x in range(int(cx - rx) - 1, int(cx + rx) + 2):
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                    self.carve(x, y)

    def carve_round(self, r):
        """A round den or chamber: the ellipse in r (the burrows, the Deep Runs' ash chambers)."""
        x0, y0, x1, y1 = r
        self.carve_ellipse((x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0 + 1) / 2, (y1 - y0 + 1) / 2)
        self.hub[r] = ((x0 + x1) // 2, (y0 + y1) // 2)

    def carve_box(self, r):
        """A worked room: the plain rectangle (the barrows' chambers, the crypts, the bays, the chapels); the bulges and
        shelves leave it square."""
        self.carve_rect(*r)
        self.hub[r] = ((r[0] + r[2]) // 2, (r[1] + r[3]) // 2)
        self.square |= {(x, y) for y in range(r[1] - 1, r[3] + 2) for x in range(r[0] - 1, r[2] + 2)}

    def carve_cross(self, r):
        """A cross-shaped room (the Ossuary): an arm along x and one along y through the box's middle, each 5 wide (the Surveyor: wider, it read as a square)."""
        x0, y0, x1, y1 = r
        cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
        a = 5
        lo, hi = -((a - 1) // 2), a // 2
        self.carve_rect(x0, cy + lo, x1, cy + hi)
        self.carve_rect(cx + lo, y0, cx + hi, y1)
        self.hub[r] = (cx, cy)
        self.square |= {(x, y) for y in range(y0 - 1, y1 + 2) for x in range(x0 - 1, x1 + 2)}

    def stamp_entrance(self):
        ox, oy = self.spec["entrance"]
        for dy, row in enumerate(ENTRANCE):
            for dx, ch in enumerate(row):
                self.g[oy + dy][ox + dx] = ch
        self.rooms.append((ox + 1, oy + 1, ox + len(ENTRANCE[0]) - 2, oy + len(ENTRANCE) - 2))
        self.first = 1
        self.entrance_up = (ox + 3, oy + 2)
        self.entrance_box = (ox, oy, ox + len(ENTRANCE[0]) - 1, oy + len(ENTRANCE) - 1)

    # -- placing and joining ---------------------------------------------------------------------------------------
    def place_rooms(self, n, rw, rh, pad, carve):
        """n rooms of rw x rh where they are `pad` clear of the others, each cut by `carve`."""
        rng, start, tries = self.rng, len(self.rooms), 0
        while len(self.rooms) - start < n and tries < 6000:
            tries += 1
            w, h = rng.randint(*rw), rng.randint(*rh)
            x0, y0 = rng.randint(3, self.w - w - 4), rng.randint(3, self.h - h - 4)
            r = (x0, y0, x0 + w - 1, y0 + h - 1)
            if self.room_free(r, pad):
                self.rooms.append(r)
        assert len(self.rooms) - start >= max(4, n - 3), "could not place the rooms"
        for r in self.rooms[start:]:
            carve(r)

    def link(self, cs, loops, carve):
        """A spanning tree over the points cs (nearest first), then `loops` of its count again between near pairs, so a
        pack can be led round and lost; carve(a, b) cuts each."""
        rng = self.rng
        order = sorted(range(len(cs)), key=lambda i: (cs[i][0] + cs[i][1]))
        joined, links = [order[0]], set()
        rest = order[1:]
        while rest:
            best = None
            for j in rest:
                for i in joined:
                    d = abs(cs[i][0] - cs[j][0]) + abs(cs[i][1] - cs[j][1])
                    if best is None or d < best[0]:
                        best = (d, i, j)
            _, i, j = best
            links.add((min(i, j), max(i, j)))
            joined.append(j)
            rest.remove(j)
        pairs = sorted(((abs(cs[i][0] - cs[j][0]) + abs(cs[i][1] - cs[j][1]), i, j)
                        for i in range(len(cs)) for j in range(i + 1, len(cs)) if (i, j) not in links))
        near = [p for p in pairs if p[0] < (self.w + self.h) * 0.4]
        rng.shuffle(near)
        for _, i, j in near[:int(len(links) * loops)]:
            links.add((i, j))
        for i, j in sorted(links):
            carve(cs[i], cs[j])

    def add_dens(self, n, size, carve_den, carve_link):
        """Side dens: a small room near a run, joined to the nearest floor outside the rooms."""
        rng = self.rng
        for _ in range(n):
            for _try in range(300):
                rw, rh = rng.randint(*size), rng.randint(*size)
                x0, y0 = rng.randint(3, self.w - rw - 4), rng.randint(3, self.h - rh - 4)
                r = (x0, y0, x0 + rw - 1, y0 + rh - 1)
                if not self.room_free(r, 4):
                    continue
                spot = self.nearest_floor(self.centre(r), 22)
                if spot is None:
                    continue
                carve_den(r)
                self.dens.append(r)
                carve_link(self.centre(r), spot)
                break

    def side_rooms(self, line, n, dims, gap, door, into, carve, sides=D4):
        """Rooms cut off a passage (the barrows' chambers, the galleries' bays and chambers, the nave's chapels, the
        Ossuary's niches): from a tile of `line` straight out past the passage's side, `gap` tiles of rock (a door `door`
        wide through it; none, and the room opens off the passage along its width), then the room, dims() = (w, h), its
        box and MIN_WALL round it rock (on the passage's side, the door's length). Into `into` (rooms or dens)."""
        rng, m, got = self.rng, MIN_WALL, 0
        for _try in range(n * 80):
            if got >= n:
                break
            x, y = rng.choice(line)
            dx, dy = rng.choice(sides)
            k = 1
            while k <= 8 and self.inside(x + dx * k, y + dy * k) and self.g[y + dy * k][x + dx * k] != "#":
                k += 1
            if k > 8 or not self.inside(x + dx * k, y + dy * k):
                continue
            w, h = dims()
            g = rng.randint(*gap)
            far = k + g                             # the room's first tile out from (x, y)
            if dx:
                bx0 = x + far if dx > 0 else x - far - w + 1
                by0 = y - h // 2 + rng.randint(-(h // 4), h // 4)
            else:
                by0 = y + far if dy > 0 else y - far - h + 1
                bx0 = x - w // 2 + rng.randint(-(w // 4), w // 4)
            r = (bx0, by0, bx0 + w - 1, by0 + h - 1)
            ex = [g if dx > 0 else m, g if dy > 0 else m, g if dx < 0 else m, g if dy < 0 else m]
            if not self.room_free(r, m) or not self.all_rock(r[0] - ex[0], r[1] - ex[1], r[2] + ex[2], r[3] + ex[3]):
                continue
            carve(r)
            into.append(r)
            if g:
                self.paint([(x + dx * j, y + dy * j) for j in range(far + 1)], door)
            got += 1
        return got

    def pillars(self, box, n, clear=4):
        """Rock islands standing in the open floor of `box` (a disc of radius 3.8-5, or two overlapping), each ISLAND_MIN
        tiles or more, with open floor `clear` round it and off the room's hub; the bulges never bite them (`keep`)."""
        rng = self.rng
        x0, y0, x1, y1 = box
        hx, hy = self.centre(box)
        got = 0
        for _try in range(n * 60):
            if got >= n:
                break
            px, py = rng.randint(x0 + 6, x1 - 6), rng.randint(y0 + 6, y1 - 6)
            discs = [(px, py, rng.uniform(3.8, 5.0))]
            if rng.random() < 0.5:
                a = rng.uniform(0, 2 * math.pi)
                discs.append((px + 3 * math.cos(a), py + 3 * math.sin(a), rng.uniform(3.2, 4.2)))
            cells = {(x, y) for cx, cy, r in discs for y in range(int(cy - r) - 1, int(cy + r) + 2)
                     for x in range(int(cx - r) - 1, int(cx + r) + 2) if (x - cx) ** 2 + (y - cy) ** 2 <= r * r}
            if len(cells) < ISLAND_MIN + 6:
                continue
            xs, ys = [c[0] for c in cells], [c[1] for c in cells]
            bx0, by0, bx1, by1 = min(xs) - clear, min(ys) - clear, max(xs) + clear, max(ys) + clear
            if bx0 <= hx <= bx1 and by0 <= hy <= by1:
                continue
            if not all(self.inside(x, y) and self.g[y][x] == "." for y in range(by0, by1 + 1) for x in range(bx0, bx1 + 1)):
                continue
            for x, y in cells:
                self.g[y][x] = "#"
            self.keep |= cells
            got += 1
        self.pillar_n = got

    def dead_ends(self, n, length):
        """Dead ends: a 2-wide stub straight off a run into rock, `length` tiles, MIN_WALL of rock round it."""
        rng = self.rng
        for _ in range(n):
            for _try in range(300):
                x, y = rng.randrange(3, self.w - 3), rng.randrange(3, self.h - 3)
                if self.g[y][x] != ".":
                    continue
                dx, dy = rng.choice(D4)
                px, py = dy, dx
                k_n = rng.randint(*length)
                if self.g[y + dy][x + dx] != "#":
                    continue
                ok = True
                for k in range(1, k_n + 1 + MIN_WALL):
                    for o in range(-MIN_WALL, 2 + MIN_WALL):
                        xx, yy = x + dx * k + px * o, y + dy * k + py * o
                        if not (2 <= xx < self.w - 2 and 2 <= yy < self.h - 2):
                            ok = False
                        elif self.g[yy][xx] != "#" and not (k == 1 and o in (-1, 2)):
                            ok = False
                        if not ok:
                            break
                    if not ok:
                        break
                if ok:
                    for k in range(1, k_n + 1):
                        for o in (0, 1):
                            self.carve(x + dx * k + px * o, y + dy * k + py * o)
                    self.stubs.append((x, y, dx, dy, px, py, k_n))
                    break

    # -- T142: each floor its own shape (owner, Gate 16: "Shape of the floors"; T133's one grammar made the seven one
    # generator). A floor's spec names its "shape"; build() calls shape_<it>. The rules every floor keeps (the size, the
    # path target, runs 2 wide or more, MIN_WALL, ISLAND_MIN, the gauntlet, the packs) are the passes after it.
    def build(self):
        if "entrance" in self.spec:
            self.stamp_entrance()
        getattr(self, "shape_" + self.spec["shape"])()

    def shape_burrows(self):
        """The Upper Runs: burrows. Small round dens joined by narrow winding runs (2-3), many short dead ends."""
        s, rng = self.spec, self.rng
        self.place_rooms(s["rooms"], s["room_w"], s["room_h"], 3, self.carve_round)
        self.link([self.centre(r) for r in self.rooms], s["loops"],
                  lambda a, b: self.paint(self.wind(a, b, 7), rng.choice((2, 2, 3))))
        self.add_dens(s["dens"], (5, 7), self.carve_round, lambda a, b: self.paint(self.wind(a, b, 3), 2))
        self.dead_ends(s["dead_ends"], (4, 9))

    def shape_cavern(self):
        """The Deep Runs: wide tunnels (4-6) winding between round ash chambers, and one great ash cavern (an oval with
        seven lobes round it), its roof held up by rock islands, each ISLAND_MIN or more, floor 4 or more round each."""
        s, rng = self.spec, self.rng
        cw, ch = s["cavern"]
        x0, y0 = rng.randint(26, self.w - cw - 26), rng.randint(26, self.h - ch - 26)
        cav = (x0, y0, x0 + cw - 1, y0 + ch - 1)
        cx, cy = x0 + cw / 2, y0 + ch / 2
        self.carve_ellipse(cx, cy, cw * 0.36, ch * 0.36)
        for k in range(7):
            a = 2 * math.pi * (k + rng.uniform(-0.3, 0.3)) / 7
            rx, ry = cw * rng.uniform(0.14, 0.2), ch * rng.uniform(0.14, 0.2)
            self.carve_ellipse(cx + math.cos(a) * (cw / 2 - rx), cy + math.sin(a) * (ch / 2 - ry), rx, ry)
        self.rooms.append(cav)
        self.hub[cav] = (round(cx), round(cy))
        self.place_rooms(s["rooms"], s["room_w"], s["room_h"], 4, self.carve_round)
        self.link([self.centre(r) for r in self.rooms], s["loops"],
                  lambda a, b: self.paint(self.wind(a, b, 4, (8, 12)), rng.choice((4, 4, 5, 6))))
        self.add_dens(s["dens"], (5, 8), self.carve_round, lambda a, b: self.paint(self.wind(a, b, 3), 3))
        self.dead_ends(s["dead_ends"], (8, 14))
        self.pillars(cav, s["pillars"])

    def shape_galleries(self):
        """The Cinder Galleries: worked galleries. Long halls along x (5-6 wide), nearly straight, and one along y across
        them; cross-cuts (3-4) between neighbouring halls; chambers cut square off the halls behind a door, and bays
        opening straight off them (the one floor where straight reads right: few bulges or shelves)."""
        s, rng = self.spec, self.rng
        n = s["halls"]
        band = (self.h - 24) / n
        halls = []
        for i in range(n):
            y = round(12 + band * (i + 0.5)) + rng.randint(-3, 3)
            pts = self.gallery(0, y, rng.randint(6, 12), rng.randint(137, 143))
            self.paint(pts, rng.choice((5, 6)))
            halls.append(pts)

        def at_x(pts, x):
            return next(p[1] for p in pts if p[0] == x)
        for i in range(n - 1):
            lo = max(halls[i][0][0], halls[i + 1][0][0]) + 4
            hi = min(halls[i][-1][0], halls[i + 1][-1][0]) - 4
            cuts = []
            for _try in range(40):
                if len(cuts) >= s["cuts"]:
                    break
                x = rng.randint(lo, hi)
                if all(abs(x - c) >= 16 for c in cuts):
                    cuts.append(x)
                    self.paint([(x, y) for y in range(at_x(halls[i], x), at_x(halls[i + 1], x) + 1)], rng.choice((3, 4)))
        x = rng.randint(45, 105)
        cross = self.gallery(1, x, at_x(halls[0], x), at_x(halls[-1], x))
        self.paint(cross, 5)
        along_x = [p for pts in halls for p in pts]
        sq = lambda lo, hi: (lambda k: (k, k))(rng.randint(lo, hi))
        self.side_rooms(along_x, s["rooms"], lambda: (rng.randint(*s["room_w"]), rng.randint(*s["room_h"])), (3, 4), 3,
                        self.rooms, self.carve_box, ((0, 1), (0, -1)))
        self.side_rooms(cross, 2, lambda: sq(8, 10), (3, 4), 3, self.rooms, self.carve_box, ((1, 0), (-1, 0)))
        self.side_rooms(along_x, s["dens"], lambda: (rng.randint(7, 11), rng.randint(5, 8)), (0, 0), 0, self.dens,
                        self.carve_box, ((0, 1), (0, -1)))
        self.dead_ends(s["dead_ends"], (8, 16))

    def shape_barrow(self):
        """The Barrow Passage: one winding way (3-4) back and forth across the floor in bands from the entrance, square
        burial chambers cut off it (a straight door 2 wide), a few cross-ways (2-3) between its bends to lead a pack round."""
        s, rng = self.spec, self.rng
        if self.entrance_box:
            ex0, ey0, ex1, ey1 = self.entrance_box
            cur = (ex1 - 2, (ey0 + ey1) // 2)
        else:
            cur = (12, self.h - 24)
        nb = s["bands"]
        ys = [cur[1]] + [round(cur[1] - (cur[1] - 24) * i / (nb - 1)) + rng.randint(-3, 3) for i in range(1, nb)]
        bands = []
        for i, y in enumerate(ys):
            tx = rng.randint(124, 134) if i % 2 == 0 else rng.randint(14, 24)
            band = self.wind(cur, (tx, y), 10, (6, 10))
            self.paint(band, rng.choice((3, 4)))
            bands.append(band)
            cur = (tx, y)
            if i + 1 < nb:
                turn = self.wind(cur, (tx, ys[i + 1]), 6)
                self.paint(turn, 4)
                cur = (tx, ys[i + 1])
        for _ in range(s["cross"]):
            i = rng.randrange(nb - 1)
            p = rng.choice([q for q in bands[i] if 40 <= q[0] <= 110])
            tx = p[0] + rng.randint(-6, 6)
            q = min(bands[i + 1], key=lambda t: abs(t[0] - tx))
            self.paint(self.wind(p, q, 3), rng.choice((2, 3)))
        way = [p for b in bands for p in b]
        sq = lambda lo, hi: (lambda k: (k, k))(rng.randint(lo, hi))
        self.side_rooms(way, s["rooms"], lambda: sq(7, 11), (3, 5), 2, self.rooms, self.carve_box)
        self.side_rooms(way, s["dens"], lambda: sq(5, 6), (3, 4), 2, self.dens, self.carve_box)
        self.dead_ends(s["dead_ends"], (6, 12))

    def shape_ossuary(self):
        """The Ossuary: narrow halls (2-3) in a loose grid (its crossings set off a true grid by up to 6, every hall
        cut square into them), cross-shaped rooms at some crossings, small niches off the halls."""
        s, rng = self.spec, self.rng
        nc, nr = s["grid"]
        node = {(i, j): (round(14 + (self.w - 29) * i / (nc - 1)) + rng.randint(-6, 6),
                         round(14 + (self.h - 29) * j / (nr - 1)) + rng.randint(-6, 6)) for i in range(nc) for j in range(nr)}
        for k in rng.sample(sorted(node), len(node)):
            if len(self.rooms) >= s["rooms"]:
                break
            cx, cy = node[k]
            half = rng.randint(8, 11)
            r = (cx - half, cy - half, cx + half, cy + half)
            if self.room_free(r, 3):
                self.rooms.append(r)
                self.carve_cross(r)
        edges = [((i, j), (i + 1, j)) for i in range(nc - 1) for j in range(nr)] + \
                [((i, j), (i, j + 1)) for i in range(nc) for j in range(nr - 1)]
        rng.shuffle(edges)
        up = {k: k for k in node}

        def root(k):
            while up[k] != k:
                up[k] = up[up[k]]
                k = up[k]
            return k
        halls = []
        for a, b in edges:
            ra, rb = root(a), root(b)
            if ra != rb or rng.random() < s["loops"]:
                up[ra] = rb
                pts = self.zed(node[a], node[b])
                self.paint(pts, rng.choice((2, 2, 3)))
                halls += pts
        sq = lambda lo, hi: (lambda k: (k, k))(rng.randint(lo, hi))
        self.side_rooms(halls, s["dens"], lambda: sq(5, 6), (3, 4), 2, self.dens, self.carve_box)
        self.dead_ends(s["dead_ends"], (4, 10))

    def shape_crypts(self):
        """The Drowned Crypts: crypt rooms half under water (the half on one side of the middle), joined by causeways
        3 wide between pools (a basin either side of the middle third of each run); the causeways run on, dry, across the
        flooded halves to the rooms' middles."""
        s, rng = self.spec, self.rng
        self.place_rooms(s["rooms"], s["room_w"], s["room_h"], 6, self.carve_box)
        ways = []

        def causeway(a, b):
            pts = self.jog(a, b)
            cut = len(pts) // 3                     # (the pools along the middle third: the Sunken Nave stays the wettest)
            self.paint(pts[cut:len(pts) - cut], s["basin"], "~", "#")
            self.paint(pts, 3, ".", "#~")
            ways.append(pts)
        self.link([self.centre(r) for r in self.rooms], s["loops"], causeway)
        for r in self.rooms[self.first:]:
            x0, y0, x1, y1 = r
            cx, cy = self.centre(r)
            half = {(1, 0): (cx + 2, y0, x1, y1), (-1, 0): (x0, y0, cx - 2, y1),
                    (0, 1): (x0, cy + 2, x1, y1), (0, -1): (x0, y0, x1, cy - 2)}[rng.choice(D4)]
            for y in range(half[1], half[3] + 1):
                for x in range(half[0], half[2] + 1):
                    if self.g[y][x] == ".":
                        self.g[y][x] = "~"
        for pts in ways:
            self.paint(pts, 3, ".", "~")
        self.add_dens(s["dens"], (5, 7), self.carve_box, lambda a, b: self.paint(self.jog(a, b), 2, ".", "#~"))   # (dry over a pool)
        self.dead_ends(s["dead_ends"], (6, 12))

    def shape_nave(self):
        """The Sunken Nave: one long nave along x, flooded down its middle with a dry aisle either side (the aisles'
        edge on the water kept straight and open for T144's columns), dry at its west end, a round apse at its east,
        a crossing dry from aisle to aisle; undercrofts round it joined by winding ways (3-4) to its ends and its
        crossing; side chapels cut square off both aisles."""
        s, rng = self.spec, self.rng
        length, aisle, wet = s["nave"]
        x0 = rng.randint(12, self.w - length - 20)
        x1 = x0 + length - 1
        y0 = rng.randint(64, 80) - aisle - wet // 2
        y1 = y0 + 2 * aisle + wet - 1
        mid = (y0 + y1) // 2
        self.carve_rect(x0, y0, x1, y1)
        self.carve_ellipse(x1, (y0 + y1) / 2, 9, (y1 - y0 + 1) / 2)
        xc = x0 + round(length * rng.choice((rng.uniform(0.3, 0.38), rng.uniform(0.62, 0.7))))   # (the Surveyor: two pools
        short = (x0 + 10, xc - 4) if xc - x0 < x1 - xc else (xc + 3, x1 - 7)                       # unlike, never twins)
        for y in range(y0 + aisle, y1 - aisle + 1):
            for x in range(x0 + 10, x1 - 6):
                inset = 2 if short[0] <= x <= short[1] else 0
                if not xc - 3 <= x <= xc + 2 and y0 + aisle + inset <= y <= y1 - aisle - inset:
                    self.g[y][x] = "~"
        nave = (x0, y0, x1 + 9, y1)
        self.rooms.append(nave)
        self.hub[nave] = (xc, mid)
        self.square |= {(x, y) for y in range(y0 - 1, y1 + 2) for x in range(x0 - 1, x1 + 2)}
        self.dry |= {(x, y) for y in range(y0, y1 + 1) for x in range(x0, x1 + 10)}
        self.nave = (x0, y0, x1, y1, aisle, xc)                                               # (T144's columns and pews)
        self.place_rooms(s["rooms"], s["room_w"], s["room_h"], 5, self.carve_box)
        ends = [(x0 + 3, mid), (x1 + 4, mid), (xc, y0 + 2), (xc, y1 - 2)]
        self.link(ends + [self.centre(r) for r in self.rooms[1:]], s["loops"],             # (the nave's own four are one)
                  lambda a, b: None if a in ends and b in ends else self.paint(self.wind(a, b, 4), rng.choice((3, 4))))
        def clusters():
            spans = [rng.randint(x0 + 4, x1 - 30) for _ in range(2)]
            return [x for x in range(x0 + 4, x1 - 3) if any(a <= x <= a + rng.randint(18, 26) for a in spans)]
        north = [(x, y0 + 2) for x in clusters()]
        south = [(x, y1 - 2) for x in clusters()]
        dims = lambda: (rng.randint(7, 10), rng.randint(6, 9))
        self.side_rooms(north, s["chapels"] // 2, dims, (3, 3), 3, self.rooms, self.carve_box, ((0, -1),))
        self.side_rooms(south, s["chapels"] - s["chapels"] // 2, dims, (3, 3), 3, self.rooms, self.carve_box, ((0, 1),))
        self.add_dens(s["dens"], (5, 7), self.carve_box, lambda a, b: self.paint(self.wind(a, b, 3), 2))
        self.dead_ends(s["dead_ends"], (6, 12))

    # -- ragged edges ------------------------------------------------------------------------------------------------
    def open(self, x, y):
        return 0 <= x < self.w and 0 <= y < self.h and self.g[y][x] not in OPEN_NOT

    def in_block(self, x, y):
        """The open tile lies in a 2x2 block of open tiles (no run narrower than MIN_RUN)."""
        for bx in (x - 1, x):
            for by in (y - 1, y):
                if all(self.open(bx + i, by + j) for i in (0, 1) for j in (0, 1)):
                    return True
        return False

    def wander(self):
        """Edges that are not ruler-straight: 2x2..3x3 bulges out of a run, then (the Surveyor: no stubs) shelves of rock
        3-5 long and 1-2 deep stood out from a wall where every run stays 2 wide and whole and no wall thinner than MIN_WALL.
        T142: a floor's "rag" is the share of edge tiles that get each (the galleries are worked, so few); they leave the
        worked rooms square (`square`) and the pillars whole (`keep`)."""
        rng = self.rng
        bulge, shelf = self.spec.get("rag", (0.2, 0.1))
        edge = [(x, y) for y in range(2, self.h - 2) for x in range(2, self.w - 2)
                if self.g[y][x] == "." and any(self.g[y + dy][x + dx] == "#" for dx, dy in D4)]
        rng.shuffle(edge)
        n = len(edge)
        for x, y in edge[: int(n * bulge)]:
            dx, dy = rng.choice(D4)
            if self.g[y + dy][x + dx] != "#":
                continue
            bw, bh = rng.randint(2, 3), rng.randint(2, 3)
            x0 = x + dx - (bw - 1 if dx < 0 else 0) + (rng.randint(-1, 0) if dx == 0 else 0)
            y0 = y + dy - (bh - 1 if dy < 0 else 0) + (rng.randint(-1, 0) if dy == 0 else 0)
            if x0 < 3 or y0 < 3 or x0 + bw > self.w - 3 or y0 + bh > self.h - 3:
                continue
            rect = {(xx, yy) for yy in range(y0, y0 + bh) for xx in range(x0, x0 + bw)}
            if (x, y) in self.square or rect & self.square or rect & self.keep:
                continue
            self.carve_rect(x0, y0, x0 + bw - 1, y0 + bh - 1)
        self.thicken()
        edge = [(x, y) for y in range(4, self.h - 4) for x in range(4, self.w - 4)
                if self.g[y][x] == "." and any(self.g[y + dy][x + dx] == "#" for dx, dy in D4)]
        rng.shuffle(edge)
        for x, y in edge[: int(len(edge) * shelf)]:
            if self.g[y][x] != "." or (x, y) in self.square:
                continue
            dx, dy = rng.choice([d for d in D4 if self.g[y + d[1]][x + d[0]] == "#"])
            px, py = dy, dx
            n, deep = rng.randint(3, 5), rng.randint(1, 2)
            off = rng.randint(1 - n, 0)
            cells = [(x - dx * k + px * (off + i), y - dy * k + py * (off + i)) for k in range(deep) for i in range(n)]
            if not any(c in self.square for c in cells):
                self.try_shelf(cells)

    def try_shelf(self, cells):
        """Stands rock on `cells` if they are plain floor outside the entrance, every one lies in a MIN_WALL block of
        rock, the floor round them keeps every run MIN_RUN wide and stays one piece; else leaves the floor as it was."""
        if any(not self.inside(x, y) or self.g[y][x] != "." for x, y in cells):
            return False
        if self.entrance_box:
            ex0, ey0, ex1, ey1 = self.entrance_box
            if any(ex0 - 2 <= x <= ex1 + 2 and ey0 - 2 <= y <= ey1 + 2 for x, y in cells):
                return False
        for x, y in cells:
            self.g[y][x] = "#"
        xs, ys = [c[0] for c in cells], [c[1] for c in cells]
        bx0, by0, bx1, by1 = min(xs), min(ys), max(xs), max(ys)
        ok = all(self.in_wall_block(x, y) for x, y in cells)
        ring = [(x, y) for y in range(by0 - 2, by1 + 3) for x in range(bx0 - 2, bx1 + 3) if self.open(x, y)]
        ok = ok and bool(ring) and all(self.in_block(x, y) for x, y in ring)
        if ok:   # the floor round the shelf stays one piece (within a few tiles of it)
            lo_x, lo_y, hi_x, hi_y = bx0 - 6, by0 - 6, bx1 + 6, by1 + 6
            seen = {ring[0]}
            q = deque([ring[0]])
            while q:
                cx, cy = q.popleft()
                for ddx, ddy in D4:
                    nx, ny = cx + ddx, cy + ddy
                    if (nx, ny) not in seen and lo_x <= nx <= hi_x and lo_y <= ny <= hi_y and self.open(nx, ny):
                        seen.add((nx, ny))
                        q.append((nx, ny))
            ok = all(t in seen for t in ring)
        if not ok:
            for x, y in cells:
                self.g[y][x] = "."
        return ok

    # -- the walls' thickness (the Surveyor) --------------------------------------------------------------------------
    def rock(self, x, y):
        return not (0 <= x < self.w and 0 <= y < self.h) or self.g[y][x] == "#"

    def in_wall_block(self, x, y):
        """The rock tile lies in a MIN_WALL x MIN_WALL block of rock (off the map counts as rock)."""
        n = MIN_WALL
        for bx in range(x - n + 1, x + 1):
            for by in range(y - n + 1, y + 1):
                if all(self.rock(bx + i, by + j) for i in range(n) for j in range(n)):
                    return True
        return False

    def wall_blocks(self):
        """Per tile: it lies in a MIN_WALL block of rock (a summed-area table over the map padded with rock)."""
        n, w, h = MIN_WALL, self.w, self.h
        pw, ph = w + 2 * (n - 1), h + 2 * (n - 1)
        sat = [[0] * (pw + 1) for _ in range(ph + 1)]
        for y in range(ph):
            row, up, acc = sat[y + 1], sat[y], 0
            for x in range(pw):
                acc += 1 if self.rock(x - n + 1, y - n + 1) else 0
                row[x + 1] = up[x + 1] + acc
        keep = [[False] * w for _ in range(h)]
        for by in range(ph - n + 1):
            for bx in range(pw - n + 1):
                if sat[by + n][bx + n] - sat[by][bx + n] - sat[by + n][bx] + sat[by][bx] == n * n:
                    for j in range(n):
                        yy = by + j - n + 1
                        if 0 <= yy < h:
                            for i in range(n):
                                xx = bx + i - n + 1
                                if 0 <= xx < w:
                                    keep[yy][xx] = True
        return keep

    def islands(self):
        """Rock standing alone in the floor (8-connected, touching no map edge) smaller than ISLAND_MIN tiles."""
        seen = [[False] * self.w for _ in range(self.h)]
        out = []
        for y in range(self.h):
            for x in range(self.w):
                if seen[y][x] or self.g[y][x] != "#":
                    continue
                part, edge, q = [], False, deque([(x, y)])
                seen[y][x] = True
                while q:
                    cx, cy = q.popleft()
                    part.append((cx, cy))
                    edge = edge or cx in (0, self.w - 1) or cy in (0, self.h - 1)
                    for dx, dy in D8:
                        nx, ny = cx + dx, cy + dy
                        if 0 <= nx < self.w and 0 <= ny < self.h and not seen[ny][nx] and self.g[ny][nx] == "#":
                            seen[ny][nx] = True
                            q.append((nx, ny))
                if not edge and len(part) < ISLAND_MIN:
                    out.append(part)
        return out

    def thicken(self):
        """The Surveyor ("wall stubs and islands cut the open floor into slivers"): rock thinner than MIN_WALL opens into
        the floor round it (what is left is the union of the MIN_WALL blocks of rock), and the islands go. An opening can
        leave a gap one tile wide between two thick walls: the 2x2 round it with the least rock opens too, until both hold."""
        while True:
            changed = False
            keep = self.wall_blocks()
            for y in range(self.h):
                for x in range(self.w):
                    if self.g[y][x] == "#" and not keep[y][x] and (x, y) not in self.lock:
                        self.g[y][x] = "."
                        changed = True
            for part in self.islands():
                for x, y in part:
                    if (x, y) not in self.lock:
                        self.g[y][x] = "."
                        changed = True
            for y in range(1, self.h - 1):
                for x in range(1, self.w - 1):
                    if self.g[y][x] in OPEN_NOT or self.in_block(x, y):
                        continue
                    blocks = [[(bx + i, by + j) for i in (0, 1) for j in (0, 1)] for bx in (x - 1, x) for by in (y - 1, y)]
                    blocks = [b for b in blocks if all(self.inside(*c) for c in b)]
                    b = min(blocks, key=lambda b: sum(self.g[c[1]][c[0]] == "#" for c in b))
                    for cx, cy in b:
                        if self.g[cy][cx] == "#" and (cx, cy) not in self.lock:
                            self.g[cy][cx] = "."
                            changed = True
            if not changed:
                return

    def nearest_floor(self, c, limit):
        best = None
        for y in range(max(1, c[1] - limit), min(self.h - 1, c[1] + limit + 1)):
            for x in range(max(1, c[0] - limit), min(self.w - 1, c[0] + limit + 1)):
                if self.g[y][x] == ".":
                    r = next((o for o in self.rooms + self.dens if o[0] <= x <= o[2] and o[1] <= y <= o[3]), None)
                    if r is None:
                        d = abs(x - c[0]) + abs(y - c[1])
                        if best is None or d < best[0]:
                            best = (d, (x, y))
        return best[1] if best else None

    # -- queries --------------------------------------------------------------------------------------------------
    def walkable(self, x, y):
        return 0 <= x < self.w and 0 <= y < self.h and self.g[y][x] not in "#~ " + BONE_PILE + BONE_HEAP + SOLID_CHARS + SET_SOLID

    def bfs(self, src):
        dist = {src: 0}
        q = deque([src])
        while q:
            x, y = q.popleft()
            for dx, dy in D4:
                n = (x + dx, y + dy)
                if n not in dist and self.walkable(*n):
                    dist[n] = dist[(x, y)] + 1
                    q.append(n)
        return dist

    def path(self, a, b):
        prev = {a: None}
        q = deque([a])
        while q:
            c = q.popleft()
            if c == b:
                break
            for dx, dy in D4:
                n = (c[0] + dx, c[1] + dy)
                if n not in prev and self.walkable(*n):
                    prev[n] = c
                    q.append(n)
        out, c = [], b
        while c is not None:
            out.append(c)
            c = prev[c]
        return out[::-1]

    def floor_tiles(self):
        return [(x, y) for y in range(self.h) for x in range(self.w) if self.walkable(x, y)]

    # -- stairs, the gauntlet, pools, spawns ------------------------------------------------------------------------
    def place_stairs(self):
        s = self.spec
        lo, hi = s["target"]
        cs = [self.centre(r) for r in self.rooms]
        rng = self.rng
        cands = []
        for i, a in enumerate(cs):
            if "entrance" in s and i != 0:
                continue
            dist = self.bfs(a)
            for j, b in enumerate(cs):
                if i != j and b in dist and lo <= dist[b] <= hi:
                    cands.append((dist[b], i, j))
        assert cands, "no room pair within the path target"
        cands.sort(reverse=True)
        _, i, j = cands[rng.randrange(min(4, len(cands)))]
        # `<` and `>` with a landing tile beside each (u beside `<`, v beside `>`, the gym's way), each at its room's
        # far end (T133: the room's rim farthest from the other end by walking), and S for the start
        if "entrance" in s:
            self.up = self.entrance_up
        else:
            self.up = self.stair_spot(self.rooms[i], "<", "u", self.bfs(cs[j]))
        self.down = self.stair_spot(self.rooms[j], ">", "v", self.bfs(self.up))

    def stair_spot(self, room, ch, land, dist):
        """The room's floor farthest from the other end by walking, against its rock where it can be (an uneven room's
        box rim may be rock, so every tile of the box is weighed)."""
        x0, y0, x1, y1 = room
        best = None
        for y in range(y0, y1):
            for x in range(x0, x1):
                block = ((x, y), (x + 1, y), (x, y + 1), (x + 1, y + 1))
                if all(self.g[yy][xx] == "." for xx, yy in block):
                    by_rock = any(self.g[yy + dy][xx + dx] == "#" for xx, yy in block for dx, dy in D4)
                    d = (by_rock, dist.get((x, y), -1))
                    if best is None or d > best[0]:
                        best = (d, (x, y))
        assert best is not None, "no room for a stair"
        x, y = best[1]
        self.g[y][x] = ch
        self.g[y][x + 1] = land
        return (x, y)

    def widen_gauntlet(self):
        full = self.path(self.up, self.down)
        lo, hi = -((GAUNTLET_W - 1) // 2), GAUNTLET_W // 2
        for x, y in full[-GAUNTLET_LEN:]:
            for dy in range(lo, hi + 1):
                for dx in range(lo, hi + 1):
                    if self.inside(x + dx, y + dy) and self.g[y + dy][x + dx] in "#~":    # (T142: dry, where a floor is flooded)
                        self.g[y + dy][x + dx] = "."
        self.gauntlet_path = full[-GAUNTLET_LEN:]

    def add_pools(self):
        """Flooded galleries: `~` blobs in rooms, kept only where every floor tile stays connected."""
        n = self.spec.get("pools", 0)
        rng = self.rng
        done = 0
        keepset = set()
        for x, y in self.path(self.up, self.down) + self.gauntlet_path:      # the way and the gauntlet's width stay dry
            for dy in range(-6, 7):
                for dx in range(-6, 7):
                    keepset.add((x + dx, y + dy))
        for _try in range(n * 12):
            if done >= n:
                break
            r = rng.choice(self.rooms)
            cx, cy = rng.randint(r[0] + 2, r[2] - 2), rng.randint(r[1] + 2, r[3] - 2)
            rad = rng.randint(2, 5)
            blob = [(x, y) for y in range(cy - rad, cy + rad + 1) for x in range(cx - rad, cx + rad + 1)
                    if (x - cx) ** 2 + (y - cy) ** 2 <= rad * rad + 1 and self.g[y][x] == "."
                    and (x, y) not in keepset and (x, y) not in self.dry and abs(x - self.up[0]) + abs(y - self.up[1]) > 8
                    and abs(x - self.down[0]) + abs(y - self.down[1]) > 8]
            if len(blob) < 4:
                continue
            for x, y in blob:
                self.g[y][x] = "~"
            tiles = self.floor_tiles()
            if len(self.bfs(self.up)) != len(tiles):
                for x, y in blob:
                    self.g[y][x] = "."
            else:
                done += 1

    def flood_strays(self):
        """T142: on a flooded floor, rock thinner than MIN_WALL between two pools opens (thicken) as dry floor the water
        cuts off: such floor, out of reach from `<` and beside the water, goes under it."""
        if not any("~" in r for r in self.g):
            return
        dist = self.bfs(self.up)
        for x, y in self.floor_tiles():
            if (x, y) not in dist and self.g[y][x] == "." and any(self.g[y + j][x + i] == "~" for i, j in D8):
                self.g[y][x] = "~"

    def add_vents(self):
        n = self.spec.get("vents", 0)
        tiles = [t for t in self.floor_tiles() if self.g[t[1]][t[0]] == "." and t not in self.lock]
        self.rng.shuffle(tiles)
        for x, y in tiles[:n]:
            self.g[y][x] = "*"

    def spawn(self):
        """As many monsters as before (a tile's chance `spawn` runs from lo near `<` to hi at the far end), but in packs
        (the Surveyor: "one crowd with no route through, not packs"): PACK monsters within PACK_R of a middle with open
        floor all round it, the middles PACK_GAP apart and WAY_CLEAR off the way from `<` to `>`, bigger and likelier deeper
        down; a SINGLES share stand alone, SINGLE_GAP from any other. A pack is mostly one kind."""
        s, rng = self.spec, self.rng
        dist = self.bfs(self.up)
        far = max(dist.values())
        chars = list(s["kinds"].items())
        total = sum(w for _, (_, w) in chars)
        lo, hi = s["spawn"]
        self.counts = {}

        def free(x, y):
            return self.g[y][x] == "." and max(abs(x - self.up[0]), abs(y - self.up[1])) >= NO_SPAWN + 1 and (x, y) not in self.lock_near

        def depth(t):
            return (dist[t] / far) ** 1.3

        def kind(lead):
            if lead and rng.random() < 0.7:
                return lead
            pick = rng.uniform(0, total)
            for ch, (_, w) in chars:
                pick -= w
                if pick <= 0:
                    return ch
            return chars[-1][0]

        def put(x, y, ch):
            self.g[y][x] = ch
            k = s["kinds"][ch][0]
            self.counts[k] = self.counts.get(k, 0) + 1

        tiles = sorted(t for t in dist if free(*t))
        want = round(sum(lo + (hi - lo) * depth(t) for t in tiles))
        near_way = set()
        for x, y in self.path(self.up, self.down):
            for dy in range(1 - WAY_CLEAR, WAY_CLEAR):
                for dx in range(1 - WAY_CLEAR, WAY_CLEAR):
                    near_way.add((x + dx, y + dy))
        room = range(-PACK_R, PACK_R + 1)
        middles = [t for t in tiles if t not in near_way
                   and all(self.walkable(t[0] + i, t[1] + j) for i in room for j in room)]
        rng.shuffle(middles)
        packs, placed = [], 0
        for chance in (True, False):        # deeper first by chance, then anywhere still free if short
            for t in middles:
                if placed >= want * (1 - SINGLES):
                    break
                if chance and rng.random() > (lo + (hi - lo) * depth(t)) / hi:
                    continue
                if any(max(abs(t[0] - p[0]), abs(t[1] - p[1])) < PACK_GAP for p in packs):
                    continue
                spots = [(t[0] + i, t[1] + j) for j in room for i in room if free(t[0] + i, t[1] + j)]
                size = rng.randint(PACK[0], PACK[0] + round((PACK[1] - PACK[0]) * depth(t)))
                if len(spots) < size:
                    continue
                rng.shuffle(spots)
                lead = kind(None)
                for x, y in spots[:size]:
                    put(x, y, kind(lead))
                packs.append(t)
                placed += size
        self.packs = packs
        rng.shuffle(tiles)
        mon = set(s["kinds"])
        for t in tiles:
            if placed >= want:
                break
            if not free(*t) or rng.random() > (lo + (hi - lo) * depth(t)) / hi:
                continue
            g = SINGLE_GAP - 1
            if any(0 <= t[1] + j < self.h and 0 <= t[0] + i < self.w and self.g[t[1] + j][t[0] + i] in mon
                   for j in range(-g, g + 1) for i in range(-g, g + 1)):
                continue
            put(t[0], t[1], kind(None))
            placed += 1

    def start(self):
        if "entrance" in self.spec:
            return
        x, y = self.up
        for dx, dy in ((0, 1), (-1, 0), (0, -1), (1, 1), (-1, 1), (-1, -1)):
            if self.g[y + dy][x + dx] == ".":
                self.g[y + dy][x + dx] = "S"
                return
        raise AssertionError("no tile for S")

    # -- the checks ------------------------------------------------------------------------------------------------
    def check(self):
        s = self.spec
        tiles = self.floor_tiles()
        dist = self.bfs(self.up)
        assert len(dist) == len(tiles), "floor tiles not connected (%d of %d)" % (len(dist), len(tiles))
        assert self.down in dist, "`>` not reachable"
        lo, hi = s["target"]
        assert lo <= dist[self.down] <= hi, "path %d outside target %s" % (dist[self.down], s["target"])
        for y in range(self.h):
            for x in range(self.w):
                if self.g[y][x] in "acgwp" and max(abs(x - self.up[0]), abs(y - self.up[1])) < NO_SPAWN:
                    raise AssertionError("spawn within %d of `<`" % NO_SPAWN)
                if self.g[y][x] not in "# " and not self.in_block(x, y):
                    raise AssertionError("a run under %d wide at %s" % (MIN_RUN, (x, y)))
        # the Surveyor: no rock thinner than MIN_WALL, no small island, no crowd (at most a pack within 4 of a monster)
        keep = self.wall_blocks()
        thin = [(x, y) for y in range(self.h) for x in range(self.w) if self.g[y][x] == "#" and not keep[y][x]]
        assert not thin, "rock thinner than %d at %s" % (MIN_WALL, thin[0])
        assert not self.islands(), "an island of rock under %d tiles" % ISLAND_MIN
        mon = set(s["kinds"])
        for y in range(self.h):
            for x in range(self.w):
                if self.g[y][x] in mon:
                    n = sum(1 for j in range(-4, 5) for i in range(-4, 5)
                            if 0 <= y + j < self.h and 0 <= x + i < self.w and self.g[y + j][x + i] in mon)
                    assert n <= PACK[1], "a crowd of %d at %s" % (n, (x, y))
        # the last GAUNTLET_LEN tiles are wide: every one has GAUNTLET_W cells across it
        lo, hi = -((GAUNTLET_W - 1) // 2), GAUNTLET_W // 2
        for x, y in self.gauntlet_path[:-2]:
            ok = all(self.walkable(x + dx, y + dy) or (x + dx, y + dy) == self.down
                     for dx in range(lo, hi + 1) for dy in range(lo, hi + 1))
            assert ok, "gauntlet not widened at %s" % ((x, y),)
        self.path_len = dist[self.down]
        self.spec_check = True

    def bone_piles(self):
        """T107b: WALL_PILES heaped bones (`%`) against walls the camera sees in rooms and dens, 12 apart; never one
        that cuts any floor off. Its own rng, after the checks, so the floor round them is as it was. (`self.stubs`, the
        dead ends, wait for T107c's bone wall pieces.)"""
        rng = random.Random(self.spec["seed"] + 7107)
        way = set(self.path(self.up, self.down)) | set(self.gauntlet_path)
        near = {(x + i, y + j) for x, y in way for i in range(-3, 4) for j in range(-3, 4)}
        near |= {(sx + i, sy + j) for sx, sy in (self.up, self.down) for i in range(-6, 7) for j in range(-6, 7)}
        base = len(self.bfs(self.up))

        def put(cells):
            if not cells or any(c in near or self.g[c[1]][c[0]] != "." for c in cells):
                return 0
            for x, y in cells:
                self.g[y][x] = BONE_PILE
            if len(self.bfs(self.up)) != base - len(cells):
                for x, y in cells:
                    self.g[y][x] = "."
                return 0
            base_minus[0] += len(cells)
            return len(cells)
        base_minus = [0]
        rooms = list(self.rooms) + list(self.dens)
        spots = []
        for x0, y0, x1, y1 in rooms:
            for y in range(y0, y1 + 1):
                for x in range(x0, x1 + 1):
                    if self.g[y][x] == "." and (self.rock(x - 1, y) or self.rock(x, y - 1)) and all(
                            self.g[y + j][x + i] == "." for i, j in ((1, 0), (0, 1), (1, 1), (2, 0), (0, 2), (2, 2))):
                        spots.append((x, y))
        rng.shuffle(spots)
        placed = []
        for x, y in spots:
            if len(placed) >= WALL_PILES:
                break
            if all(abs(x - a) + abs(y - b) > 12 for a, b in placed) and put([(x, y)]):
                base -= 1
                placed.append((x, y))
        self.piles = base_minus[0]

    def bone_ends(self):
        """T107c (owner: "If they block off the end of a run they need to be like a version of the wall not a floor
        tile"): every dead end running up-screen (-x or -y) whose end face is still a 2-wide face of rock gets the wall
        kit's bones piece there (lay_walls); the 2x2 floor tiles its heap covers become BONE_HEAP. One whose tiles hold a
        spawn or a heap already, or whose heap would cut floor off, is left open. Down-screen dead ends end in the black
        void: no heap. Returns {(kind, the face's two tiles)} for lay_walls."""
        ends = set()
        base = len(self.bfs(self.up))
        for x, y, dx, dy, px, py, n in self.stubs:
            if (dx, dy) not in ((0, -1), (-1, 0)) or n < 2:
                continue
            face = [(x + dx * (n + 1) + px * o, y + dy * (n + 1) + py * o) for o in (0, 1)]
            heap = [(x + dx * k + px * o, y + dy * k + py * o) for k in (n, n - 1) for o in (0, 1)]
            sides = [(x + dx * k + px * o, y + dy * k + py * o) for k in (n, n + 1) for o in (-1, 2)]
            if not all(self.rock(*t) for t in face + sides) or any(self.g[b][a] != "." for a, b in heap):
                continue
            for a, b in heap:
                self.g[b][a] = BONE_HEAP
            if len(self.bfs(self.up)) != base - len(heap):
                for a, b in heap:
                    self.g[b][a] = "."
                continue
            base -= len(heap)
            ends.add(("x" if dy else "y", tuple(sorted(face))))
        self.heaps = len(ends)
        return ends

    def clutter(self):
        """T136: each floor's clutter by room kind (CLUTTER): per den and per room among its tiles, along the runs (roots
        where a run meets the rock), at the water's edge, and in the inner corners the camera sees (rock at -x, -y and
        both). Solid props and structures stand in open floor (all within 2 open, so no run narrows under 2), 6 apart,
        off the way and the gauntlet, never cutting floor off; ground clutter keeps 3 apart. Its own rng, after the checks
        and the bones, so the floor, its packs and its walls are as they were."""
        plan = CLUTTER.get(self.spec["id"], {})
        rng = random.Random(self.spec["seed"] + 13600)
        way = set(self.path(self.up, self.down)) | set(self.gauntlet_path)
        near = {(x + i, y + j) for x, y in way for i in range(-2, 3) for j in range(-2, 3)}
        near |= {(sx + i, sy + j) for sx, sy in (self.up, self.down) for i in range(-6, 7) for j in range(-6, 7)}
        near |= self.lock_near                     # T137: the landmarks are dressed by hand
        if self.entrance_box:
            x0, y0, x1, y1 = self.entrance_box
            near |= {(x, y) for y in range(y0 - 1, y1 + 2) for x in range(x0 - 1, x1 + 2)}
        base = [len(self.bfs(self.up))]
        placed = []
        self.clutter_n = {}

        def is_open(x, y, r):
            return all(0 <= x + i < self.w and 0 <= y + j < self.h and self.g[y + j][x + i] == "."
                       for i in range(-r, r + 1) for j in range(-r, r + 1))

        def spaced(x, y, gap):
            return all(max(abs(x - a), abs(y - b)) >= gap for a, b in placed)

        def put(ch, cands, n):
            got = 0
            for x, y in cands:
                if got >= n:
                    break
                if self.g[y][x] != "." or (x, y) in near and ch not in "tjer":
                    continue
                if ch in CLUTTER_DECALS:
                    if spaced(x, y, 3):
                        self.g[y][x] = ch
                        placed.append((x, y))
                        got += 1
                    continue
                cells = [(x, y)]
                if ch in STRUCTS:
                    dx, dy = rng.choice(((1, 0), (0, 1)))
                    cells.append((x + dx, y + dy))
                if any(c in near for c in cells) or not all(is_open(cx, cy, 2) for cx, cy in cells) or not spaced(x, y, 6):
                    continue
                for cx, cy in cells:
                    self.g[cy][cx] = ch
                if len(self.bfs(self.up)) != base[0] - len(cells):
                    for cx, cy in cells:
                        self.g[cy][cx] = "."
                    continue
                base[0] -= len(cells)
                placed.extend(cells)
                got += 1
            self.clutter_n[ch] = self.clutter_n.get(ch, 0) + got

        def ordered(spots):            # solids first (they need open floor), then ground clutter
            return sorted(spots.items(), key=lambda kv: kv[0] in CLUTTER_DECALS)
        inbox = set()
        for kind, boxes in (("den", self.dens), ("room", self.rooms)):
            for x0, y0, x1, y1 in boxes:
                tiles = [(x, y) for y in range(y0, y1 + 1) for x in range(x0, x1 + 1)]
                inbox |= set(tiles)
                for ch, n in ordered(plan.get(kind, {})):
                    rng.shuffle(tiles)
                    put(ch, tiles, n)
        rock = self.rock
        runs = [(x, y) for y in range(self.h) for x in range(self.w) if self.g[y][x] == "." and (x, y) not in inbox | self.lock_near]
        for ch, n in ordered(plan.get("run", {})):
            cands = [t for t in runs if any(rock(t[0] + i, t[1] + j) for i, j in D4)] if ch == "t" else list(runs)
            rng.shuffle(cands)
            put(ch, cands, n)
        edge = [(x, y) for y in range(self.h) for x in range(self.w)
                if self.g[y][x] == "." and (x, y) not in self.lock_near and any(0 <= x + i < self.w and 0 <= y + j < self.h and self.g[y + j][x + i] == "~" for i, j in D4)]
        for ch, n in ordered(plan.get("edge", {})):
            rng.shuffle(edge)
            put(ch, edge, n)
        corners = [(x, y) for y in range(self.h) for x in range(self.w)
                   if self.g[y][x] == "." and (x, y) not in self.lock_near and rock(x - 1, y) and rock(x, y - 1) and rock(x - 1, y - 1)]
        for ch, n in ordered(plan.get("corner", {})):
            rng.shuffle(corners)
            put(ch, corners, n)

    # -- T137: the landmark rooms ------------------------------------------------------------------------------------
    def place_landmarks(self):
        """Each of the floor's LANDMARKS stamped where its box and MIN_WALL round it are rock, its door's run reaches the
        floor within LM_REACH, and the floor it reaches is LM_CLEAR or more (walking) from both stairs and off the way;
        the shortest runs first, one of them by the floor's own rng. A side branch: one door, so no shortcut. The rows may
        be turned over the diagonal (x for y: the walls the camera sees stay the back ones, the door still down-screen)."""
        rng = random.Random(self.spec["seed"] + 13700)
        way = set(self.path(self.up, self.down)) | set(self.gauntlet_path)
        dist_up, dist_down = self.bfs(self.up), self.bfs(self.down)
        m = MIN_WALL - 1                                  # (the box's own border is the third)
        for lm in LANDMARKS.get(self.spec["id"], []):
            assert all(len(r) == len(lm["rows"][0]) for r in lm["rows"]), "%s: rows of unequal width" % lm["id"]
            turns = [(lm["rows"], lm["out"]), (["".join(c) for c in zip(*lm["rows"])], lm["out"][::-1])][:1 + lm.get("turn", True)]
            rock = [[0] * (self.w + 1) for _ in range(self.h + 1)]
            for y in range(self.h):
                acc = 0
                for x in range(self.w):
                    acc += self.g[y][x] == "#" and (x, y) not in self.lock_near
                    rock[y + 1][x + 1] = rock[y][x + 1] + acc

            def all_rock(x0, y0, x1, y1):
                if x0 < 1 or y0 < 1 or x1 > self.w - 2 or y1 > self.h - 2:
                    return False
                return rock[y1 + 1][x1 + 1] - rock[y0][x1 + 1] - rock[y1 + 1][x0] + rock[y0][x0] == (x1 - x0 + 1) * (y1 - y0 + 1)
            cands = []
            for o, (rows, (dx, dy)) in enumerate(turns):
              h, w = len(rows), len(rows[0])
              door = [(x, y) for y, r in enumerate(rows) for x, ch in enumerate(r) if ch == "+"]
              for y0 in range(2, self.h - h - 2):
                for x0 in range(2, self.w - w - 2):
                    if not all_rock(x0 - m, y0 - m, x0 + w - 1 + m, y0 + h - 1 + m):
                        continue
                    for k in range(1, LM_REACH + 1):
                        hit = [(x0 + x + dx * k, y0 + y + dy * k) for x, y in door]
                        if any(t in dist_up for t in hit):
                            ok = all(t in dist_up and dist_up[t] >= LM_CLEAR and dist_down.get(t, 0) >= LM_CLEAR and t not in way
                                     for t in hit)
                            if ok:
                                cands.append((k, x0, y0, o))
                            break
            assert cands, "%s: no room for %s" % (self.spec["id"], lm["id"])
            cands.sort()
            k, x0, y0, o = rng.choice(cands[:max(1, len(cands) // 10)])
            rows, (dx, dy) = turns[o]
            h, w = len(rows), len(rows[0])
            door = [(x, y) for y, r in enumerate(rows) for x, ch in enumerate(r) if ch == "+"]
            mark = {"id": lm["id"], "name": lm["name"], "lore": lm["lore"], "rect": (x0, y0, w, h), "chest": []}
            turn = (lambda x, y: (y, x)) if o else (lambda x, y: (x, y))
            mark["torches"] = [tuple(a + b for a, b in zip((x0, y0), turn(x, y))) for x, y in lm.get("torches", [])]
            mark["lights"] = [(x0 + turn(x, y)[0], y0 + turn(x, y)[1], r, st) for x, y, r, st in lm.get("lights", [])]
            mark["fires"] = [(x0 + turn(x, y)[0], y0 + turn(x, y)[1], z) for x, y, z in lm.get("fires", [])]
            swap = lambda b: b.replace("_x", "_\0").replace("_y", "_x").replace("_\0", "_y") if o else b    # T145
            mark["pieces"] = [(swap(b), x0 + turn(x, y)[0], y0 + turn(x, y)[1]) for b, x, y in lm.get("pieces", [])]
            mark["door"] = [(x0 + x, y0 + y) for x, y in door]
            mark["door_piece"], mark["dress"] = lm.get("door_piece"), lm.get("dress", {})
            for y, r in enumerate(rows):
                for x, ch in enumerate(r):
                    t = (x0 + x, y0 + y)
                    if ch == "+":
                        ch = "."
                    elif ch == ELITE:
                        ch = next(iter(self.spec["kinds"]))       # the floor's first kind, always an elite
                        self.elites.append(t)
                    elif ch == CHEST:
                        mark["chest"].append(t)
                    self.g[t[1]][t[0]] = ch
                    self.lock.add(t)
            for x, y in door:                                          # the run from the door to the floor
                for j in range(1, k):
                    self.carve(x0 + x + dx * j, y0 + y + dy * j)
            self.lock_near |= {(x0 + i, y0 + j) for i in range(-6, w + 6) for j in range(-6, h + 6)}
            for y in range(h - 1):                                     # the bones faces: a 2x2 heap under 2 tiles of rock
                for x in range(w - 1):
                    if all(rows[y + j][x + i] == BONE_HEAP for i in (0, 1) for j in (0, 1)) and \
                            (x == 0 or rows[y][x - 1] != BONE_HEAP) and (y == 0 or rows[y - 1][x] != BONE_HEAP):
                        if y > 0 and rows[y - 1][x] == "#" and rows[y - 1][x + 1] == "#":
                            self.lm_faces.add(("x", ((x0 + x, y0 + y - 1), (x0 + x + 1, y0 + y - 1))))
                        elif x > 0 and rows[y][x - 1] == "#" and rows[y + 1][x - 1] == "#":
                            self.lm_faces.add(("y", ((x0 + x - 1, y0 + y), (x0 + x - 1, y0 + y + 1))))
            self.marks.append(mark)

    def landmark_check(self):
        """Every landmark whole after the passes, and its door's run walked to from `<` (its chest's side too)."""
        dist = self.bfs(self.up)
        for mk, lm in zip(self.marks, LANDMARKS.get(self.spec["id"], [])):
            x0, y0, w, h = mk["rect"]
            inside = [(x0 + x, y0 + y) for y in range(h) for x in range(w) if self.walkable(x0 + x, y0 + y)]
            assert inside and all(t in dist for t in inside), "%s: %s not reached" % (self.spec["id"], mk["id"])
            for x, y in mk["chest"]:
                assert any((x + i, y + j) in dist for i, j in D8), "%s: %s's chest not reached" % (self.spec["id"], mk["id"])


    # -- T143: set pieces along the Warrens' runs ----------------------------------------------------------------------
    def way_out(self):
        """T191: a first floor's `<` (its landing `u` beside it) moved to the foot of the entrance room's up-screen wall, under the
        middle of a run of 4 clear of the wall's corners, where the stair with the daylight stands (`way`: the run's first tile)."""
        self.way = None
        if self.spec.get("up_stair", True):
            return
        ux, uy = self.up
        y = uy
        while self.open(ux, y - 1):
            y -= 1
        x0 = x1 = ux
        while self.open(x0 - 1, y) and self.rock(x0 - 1, y - 1):
            x0 -= 1
        while self.open(x1 + 1, y) and self.rock(x1 + 1, y - 1):
            x1 += 1
        spots = [x for x in range(x0 + 2, x1 - 2) if x + 3 <= x1 - 1]
        assert spots, "the entrance room's wall is too short for the way out"
        x = min(spots, key=lambda a: abs(a + 1 - ux))
        lx, ly = next((a, b) for b in range(self.h) for a in range(self.w) if self.g[b][a] == "u")
        self.g[uy][ux] = self.g[ly][lx] = "."
        for a in range(x, x + 4):                    # nothing lies before the steps
            for b in (y, y + 1):
                if self.g[b][a] != "S":
                    self.g[b][a] = "."
        self.up, self.way = (x + 1, y), (x, y - 1)
        self.g[y][x + 1], self.g[y][x] = "<", "u"

    def bays(self):
        """T191 (the Joiner: warrens_3's fourteen ruled edges): a floor's "bays": every up-screen edge straight for BAY_FROM tiles
        or more is broken by bays, 3-5 long and 1-2 deep, cut into the rock where it stays MIN_WALL thick, or by a shelf of rock
        stood out from it (try_shelf). Its own rng, after the packs and the clutter: the routes run as they did."""
        if not self.spec.get("bays"):
            return
        rng = random.Random(self.spec["seed"] + 19101)
        least = BAY_FROM if self.spec["bays"] is True else self.spec["bays"]       # (a number: that long, and the near edges too, where
        sides = ((0, -1), (-1, 0)) + (() if self.spec["bays"] is True else ((0, 1), (1, 0)))     # the floor ends on the black)
        near = {(sx + i, sy + j) for sx, sy in (self.up, self.down) for i in range(-6, 7) for j in range(-6, 7)} | self.lock_near
        way = set(self.path(self.up, self.down))
        self.n_bays = [0, 0]

        def ruled():
            out = []
            for dx, dy in sides:
                step = (1, 0) if dy else (0, 1)
                edge = {(x, y) for y in range(1, self.h - 1) for x in range(1, self.w - 1) if self.open(x, y) and self.rock(x + dx, y + dy)}
                for x, y in sorted(edge):
                    if (x - step[0], y - step[1]) in edge:
                        continue
                    n = 0
                    while (x + step[0] * n, y + step[1] * n) in edge:
                        n += 1
                    if n >= least:
                        out.append(((x, y), step, (dx, dy), n))
            return out
        for _ in range(4):                           # (a bay's own two ends may still leave a long stretch)
            for (x, y), st, up, n in ruled():
                tries = list(range(3, n - 6))
                tries.sort(key=lambda a: abs(a + 2 - n * (0.5 if n < 24 else 0.36)) + rng.uniform(0, 3))
                for a in tries:
                    long_, deep = rng.randint(3, 5), rng.randint(1, 2)
                    line = [(x + st[0] * (a + i), y + st[1] * (a + i)) for i in range(long_)]
                    if any(t in near for t in line):
                        continue
                    cut = [(cx + up[0] * (k + 1), cy + up[1] * (k + 1)) for cx, cy in line for k in range(deep)]
                    if rng.random() < 0.7 and self.try_bay(cut):
                        self.n_bays[0] += 1
                        break
                    out_ = [(cx - up[0] * k, cy - up[1] * k) for cx, cy in line for k in range(deep)]
                    if not way & set(out_) and self.try_shelf(out_):
                        self.n_bays[1] += 1
                        break
        assert set(self.path(self.up, self.down)) & way, "the bays moved the way"
        self.left_ruled = len(ruled())

    def try_bay(self, cells):
        """Cuts `cells` out of the rock if every rock tile round them still lies in a MIN_WALL block and no chasm or other floor is
        broken into; else leaves the rock as it was."""
        cs = set(cells)
        if any(not (4 <= x < self.w - 4 and 4 <= y < self.h - 4) or self.g[y][x] != "#" for x, y in cells):
            return False
        for x, y in cells:
            self.g[y][x] = "."
        ring = {(x + i, y + j) for x, y in cells for i in range(-3, 4) for j in range(-3, 4)} - cs
        ok = all(self.in_wall_block(x, y) for x, y in ring if self.g[y][x] == "#") and all(self.in_block(x, y) for x, y in cells)
        if not ok:
            for x, y in cells:
                self.g[y][x] = "#"
        return ok

    def chasms(self):
        """The Cinder Galleries: SET_PIECES' "chasm" gaps 3 tiles wide cut across a gallery where five columns of it run
        straight (5-9 tiles across, rock 2 deep on either side), off the gauntlet, the landmarks and 12 from the stairs,
        on the way first, 30 apart. Two rows in the middle stay as the bridge's deck ('b', CHASM in the rows: the
        bridge_x4 piece's planks make them walkable in the game); never one that cuts floor off. Its own rng, after the
        clutter, so the floor, its packs and its clutter are as they were. Before the walls: no face rises from a gap."""
        self.bridges, self.set_torches = [], []
        n = SET_PIECES.get(self.spec["id"], {}).get("chasm", 0)
        if not n or "bridge_x4" not in set_kit(dungeon_of(self.spec["id"])):
            return
        rng = random.Random(self.spec["seed"] + 14300)
        g = self.g
        way, gway = set(self.path(self.up, self.down)), set(self.gauntlet_path)
        base = len(self.bfs(self.up))
        cands = []
        for x in range(3, self.w - 6):
            for y in range(3, self.h - 3):
                if g[y - 1][x] != "#" or g[y][x] != ".":
                    continue
                yb = y
                while yb + 1 < self.h - 2 and g[yb + 1][x] == ".":
                    yb += 1
                if not 5 <= yb - y + 1 <= 9:
                    continue
                if not all(g[y - 1][c] == g[y - 2][c] == g[yb + 1][c] == g[yb + 2][c] == "#" and
                           all(g[yy][c] == "." for yy in range(y, yb + 1)) for c in range(x - 1, x + 4)):
                    continue
                band = [(c, yy) for c in range(x - 1, x + 4) for yy in range(y, yb + 1)]
                if any(t in gway or t in self.lock_near or abs(t[0] - sx) + abs(t[1] - sy) < 12
                       for t in band for sx, sy in (self.up, self.down)):
                    continue
                cands.append((not any(t in way for t in band), rng.random(), x, y, yb))
        for _, _, x, y, yb in sorted(cands):
            if len(self.bridges) >= n:
                break
            if any(abs(x - 1 - bx) + abs(y - by) < 30 for bx, by in self.bridges):
                continue
            by = y + (yb - y - 1) // 2
            cut = [(c, yy) for c in range(x, x + 3) for yy in range(y, yb + 1) if yy not in (by, by + 1)]
            for c, yy in cut:
                g[yy][c] = CHASM
            for c in range(x, x + 3):
                g[by][c] = g[by + 1][c] = BRIDGE
            reach = self.bfs(self.up)
            solid = lambda a, b: g[b][a] in "# " + BRIDGE           # (as the rows say: the deck is the chasm's)
            narrow = any(g[yy][c] not in "# " + BRIDGE and not any(all(not solid(bx + i, by_ + j) for i in (0, 1) for j in (0, 1))
                                                               for bx in (c - 1, c) for by_ in (yy - 1, yy))
                         for c in range(x - 3, x + 6) for yy in range(y - 1, yb + 2))
            if narrow or len(reach) != base - len(cut) or self.down not in reach:
                for c in range(x, x + 3):
                    for yy in range(y, yb + 1):
                        g[yy][c] = "."
                continue
            base -= len(cut)
            self.bridges.append((x - 1, by))
            self.set_torches += [(x - 1, y - 1), (x + 3, y - 1)]      # draft 2 (the Surveyor): both landings lit

    def set_pieces(self):
        """After the walls: SET_PIECES' pieces along the runs, each floor its own, its own rng (the floor, its packs and
        its walls are as they were), on the way first, SET_GAP apart, 6 off the stairs and off the landmarks: the bridges
        over the chasms; roots_x3/_y3 where a run's cross-section is 3 tiles between rock (walked through); timber_ and
        beam_ in place of a run of 4 with open floor in front (3 deep for a beam: its foot lies ~2 m out), their solid
        cells on the floor SET_SOLID, never cutting floor off."""
        dun = dungeon_of(self.spec["id"])
        plan, sk = SET_PIECES.get(self.spec["id"], {}), set_kit(dun)
        rng = random.Random(self.spec["seed"] + 14301)
        g = self.g
        way = set(self.path(self.up, self.down))
        near = {(sx + i, sy + j) for sx, sy in (self.up, self.down) for i in range(-6, 7) for j in range(-6, 7)} | self.lock_near
        placed, self.sets = [], {}
        base = [len(self.bfs(self.up))]

        def put(bid, fr):
            pid = "dwall_%s_%s" % (dun, bid)
            key = (fr[0] + sk[bid][3], fr[1] + sk[bid][4])
            self.rocks[key] = (self.rocks[key] + "|" + pid) if key in self.rocks else pid
            self.sets[bid] = self.sets.get(bid, 0) + 1
            placed.append(fr)

        def spaced(t):
            return all(max(abs(t[0] - a), abs(t[1] - b)) >= SET_GAP for a, b in placed)

        def spaced_n(t):                                        # (T144: the Ossuary's niches are its walls: closer)
            return all(max(abs(t[0] - a), abs(t[1] - b)) >= 6 for a, b in placed)
        for fr in getattr(self, "bridges", []):
            put("bridge_x4", fr)
        for curtain in ("roots", "lintel"):                     # (T144: a lintel stands where a root curtain hangs)
            if not (plan.get(curtain) and curtain + "_x3" in sk and curtain + "_y3" in sk):
                continue
            cands = []
            for y in range(2, self.h - 4):
                for x in range(2, self.w - 4):
                    for bid, (dx, dy) in ((curtain + "_x3", (1, 0)), (curtain + "_y3", (0, 1))):
                        line = [(x + dx * k, y + dy * k) for k in range(3)]
                        if not (self.rock(x - dx, y - dy) and self.rock(x + 3 * dx, y + 3 * dy)):
                            continue
                        if not all(g[b][a] == "." and self.walkable(a + dy, b + dx) and self.walkable(a - dy, b - dx)
                                   and (a, b) not in near for a, b in line):
                            continue
                        cands.append((not any(t in way for t in line), rng.random(), bid, (x, y)))
            got = 0
            for _, _, bid, fr in sorted(cands):
                if got < plan[curtain] and spaced(fr):
                    put(bid, fr)
                    if curtain == "lintel":                     # (T144 draft 1, the Surveyor: a torch beside it)
                        self.set_torches.append((fr[0] - 1, fr[1]) if bid.endswith("x3") else (fr[0], fr[1] - 1))
                    got += 1
        for kind in ("beam", "timber", "slabs", "niche"):
            deep = SET_DEEP[kind]
            if not plan.get(kind) or kind + "_x4" not in sk or kind + "_y4" not in sk:
                continue
            runs = [(k, v) for k, v in self.rocks.items() if "|" not in v and v.split(":")[0] in
                    ("dwall_%s_run_x4" % dun, "dwall_%s_run_y4" % dun)]
            rng.shuffle(runs)
            got = 0
            for key, name in runs:
                if got >= plan[kind]:
                    break
                pid = name.split(":")[0]
                ax = pid[-2]
                rf = _ANCHORS["%s/rockfoot_%s" % (dun, pid)]
                fr = (key[0] - int(rf[3]), key[1] - int(rf[4]))
                front = [(fr[0] + i, fr[1] + 1 + j) if ax == "x" else (fr[0] + 1 + j, fr[1] + i) for i in range(4) for j in range(deep)]
                if kind in ("slabs", "niche"):      # (T144 draft 4: an outer corner's rock juts toward the camera and is
                    ends = (fr, (fr[0] + 3, fr[1]) if ax == "x" else (fr[0], fr[1] + 3))     # drawn over what stands beside it)
                    if any("corner_out" in v2 and min(max(abs(k2[0] - e[0]), abs(k2[1] - e[1])) for e in ends) <= 3
                           for k2, v2 in self.rocks.items()):
                        continue
                if not (spaced(fr) if kind != "niche" else spaced_n(fr)) or any(not (0 <= a < self.w and 0 <= b < self.h) or g[b][a] != "." or (a, b) in near for a, b in front):
                    continue
                bid = "%s_%s4" % (kind, ax)
                w, d, mask, ox, oy = sk[bid]
                solid = [(fr[0] + ox + k % w, fr[1] + oy + k // w) for k in range(w * d) if mask[k] == "#"]
                solid = [(a, b) for a, b in solid if 0 <= a < self.w and 0 <= b < self.h and g[b][a] == "."]
                if kind == "beam" and any(t in way for t in solid):
                    continue
                for a, b in solid:
                    g[b][a] = SET_SOLID
                if len(self.bfs(self.up)) != base[0] - len(solid):
                    for a, b in solid:
                        g[b][a] = "."
                    continue
                base[0] -= len(solid)
                del self.rocks[key]
                put(bid, fr)
                got += 1
        if plan.get("column") and "column" in sk:
            self.nave_pieces(plan, rng, near, base, put)
        if plan.get("coffin"):
            self.coffins(plan["coffin"], rng, near, base)

    def landmark_pieces(self):
        """T145: each landmark's own set pieces (T143's and T144's): `pieces` stood at their frames, `door_piece` (roots or a
        lintel, with a torch beside it) over the door, and `dress` {kind: n}: timber, beam, slabs or niches in place of runs
        of 4 on the room's back walls with its floor SET_DEEP in front, their solid cells SET_SOLID, never cutting floor
        off. A dressing that finds no run of 4 is counted short (self.lm_short), the floor unchanged."""
        dun = dungeon_of(self.spec["id"])
        sk, g = set_kit(dun), self.g
        base = len(self.bfs(self.up))
        self.lm_short = []

        def put(bid, fr):
            assert bid in sk, "no set piece %s in %s" % (bid, dun)
            pid = "dwall_%s_%s" % (dun, bid)
            key = (fr[0] + sk[bid][3], fr[1] + sk[bid][4])
            self.rocks[key] = (self.rocks[key] + "|" + pid) if key in self.rocks else pid
            self.sets[bid] = self.sets.get(bid, 0) + 1
        for mk in self.marks:
            x0, y0, w, h = mk["rect"]
            inside = lambda a, b: x0 <= a < x0 + w and y0 <= b < y0 + h
            for bid, x, y in mk["pieces"]:
                put(bid, (x, y))
            if mk["door_piece"]:
                door = sorted(mk["door"])
                ax = "x" if door[0][1] == door[-1][1] else "y"
                put("%s_%s3" % (mk["door_piece"], ax), door[0])
                if mk["door_piece"] == "lintel":
                    self.set_torches.append((door[0][0] - 1, door[0][1]) if ax == "x" else (door[0][0], door[0][1] - 1))
            for kind, n in sorted(mk["dress"].items()):
                got = 0
                for key, name in sorted(self.rocks.items()):
                    pid = name.split(":")[0]
                    if got >= n or "|" in name or pid not in ("dwall_%s_run_x4" % dun, "dwall_%s_run_y4" % dun):
                        continue
                    ax = pid[-2]
                    rf = _ANCHORS["%s/rockfoot_%s" % (dun, pid)]
                    fr = (key[0] - int(rf[3]), key[1] - int(rf[4]))
                    front = [(fr[0] + i, fr[1] + 1 + j) if ax == "x" else (fr[0] + 1 + j, fr[1] + i) for i in range(4) for j in range(SET_DEEP[kind])]
                    if not all(inside(a, b) and self.walkable(a, b) for a, b in front):
                        continue
                    bid = "%s_%s4" % (kind, ax)
                    w2, d, mask, ox, oy = sk[bid]
                    solid = [(fr[0] + ox + k % w2, fr[1] + oy + k // w2) for k in range(w2 * d) if mask[k] == "#"]
                    solid = [(a, b) for a, b in solid if inside(a, b) and self.walkable(a, b)]
                    was = [g[b][a] for a, b in solid]
                    for a, b in solid:
                        g[b][a] = SET_SOLID
                    if len(self.bfs(self.up)) != base - len(solid):
                        for (a, b), ch in zip(solid, was):
                            g[b][a] = ch
                        continue
                    base -= len(solid)
                    del self.rocks[key]
                    put(bid, fr)
                    got += 1
                if got < n:
                    self.lm_short.append("%s %s %d/%d" % (mk["id"], kind, got, n))

    def coffins(self, n, rng, near, base):
        """T144: the Drowned Crypts' coffins (render_props3d.py `coffin`, the floor's structure `K`, 2x1 or 1x2) on dry
        floor in the rooms, by the water first, off the way and 8 apart; every walkable tile within 3 keeps its 2x2 block
        (no run under 2 wide) and none is cut off. (The clutter's rule, all within 2 open, never fits these half-flooded
        rooms: no bier stood here either.)"""
        g = self.g
        way = set(self.path(self.up, self.down)) | set(self.gauntlet_path)
        off = {(x + i, y + j) for x, y in way for i in range(-2, 3) for j in range(-2, 3)} | near
        wet = lambda x, y: any(0 <= x + i < self.w and 0 <= y + j < self.h and g[y + j][x + i] == "~" for i in range(-2, 3) for j in range(-2, 3))
        cands = []
        for y in range(3, self.h - 4):
            for x in range(3, self.w - 4):
                for dx, dy in ((1, 0), (0, 1)):
                    cells = [(x, y), (x + dx, y + dy)]
                    if all(g[b + j][a + i] == "." and (a + i, b + j) not in off for a, b in cells for i in (-1, 0, 1) for j in (-1, 0, 1)):
                        cands.append((not wet(x, y), rng.random(), cells))
        placed = []
        for _, _, cells in sorted(cands):
            if len(placed) >= n:
                break
            if any(max(abs(cells[0][0] - a), abs(cells[0][1] - b)) < 8 for a, b in placed):
                continue
            for a, b in cells:
                g[b][a] = "K"
            near_t = [(cells[0][0] + i, cells[0][1] + j) for i in range(-3, 5) for j in range(-3, 5)]
            narrow = any(self.walkable(a, b) and not any(all(self.walkable(c + i, d + j) for i in (0, 1) for j in (0, 1))
                                                         for c in (a - 1, a) for d in (b - 1, b)) for a, b in near_t)
            if narrow or len(self.bfs(self.up)) != base[0] - 2:
                for a, b in cells:
                    g[b][a] = "."
                continue
            base[0] -= 2
            placed.append(cells[0])
        self.sets["coffin"] = len(placed)

    def nave_pieces(self, plan, rng, near, base, put):
        """T144: the Sunken Nave's columns on its aisles' edge on the water, every `column` tiles along it (none at the
        crossing), every third slot a fallen one's drums lying in the water off its edge instead (colfall_x4, at most
        `colfall`), and `pews` sets of drowned pews across the water's middle. A column's tile is SET_SOLID, never cutting
        floor off; the drums and pews lie on water, which no one walks."""
        g = self.g
        x0, y0, x1, y1, aisle, xc = self.nave
        wet = lambda x, y: 0 <= x < self.w and 0 <= y < self.h and g[y][x] == "~"
        fell, taken = 0, set()
        def slots(side):                                    # (T144 draft 2, the Surveyor: clustered, gaps, not every 7)
            x, out = x0 + 11 + (side > 0) * 3, []
            while x < x1 - 7:
                out.append(x)
                x += rng.choice((3, 4, 4, 9, 12, 15))
            return out
        for side in (-1, 1):
            for slot, x in enumerate(slots(side)):
                if xc - 5 <= x <= xc + 4:
                    continue
                ys = range(y0 + aisle - 2, y0 + aisle + 4) if side < 0 else range(y1 - aisle - 3, y1 - aisle + 3)
                y = next((y for y in ys if g[y][x] == "." and wet(x, y - side)), None)
                if y is None or (x, y) in near:
                    continue
                if slot % 3 == 1 and fell < plan.get("colfall", 0) and "colfall_x4" in set_kit("hollow"):
                    fy = y - side * 3
                    cells = [(x - 1 + i, fy + j) for i in range(-1, 5) for j in (-1, 0, 1)]
                    if all(wet(a, b) and (a, b) not in taken for a, b in cells):
                        put("colfall_x4", (x - 1, fy))
                        taken |= set(cells)
                        fell += 1
                        continue
                g[y][x] = SET_SOLID
                if len(self.bfs(self.up)) != base[0] - 1:
                    g[y][x] = "."
                    continue
                base[0] -= 1
                put("column", (x, y))
        mid = (y0 + y1) // 2
        got = 0
        if "pews_y3" not in set_kit("hollow"):
            return
        for k, x in enumerate(range(x0 + 13, x1 - 8, 8)):        # (draft 1: by the aisles' lit edge, not mid-water)
            if got >= plan.get("pews", 0):
                break
            if k % 2:
                y = next((yy for yy in range(y0 + aisle - 1, y0 + aisle + 4) if wet(x, yy)), mid) + 1
            else:
                y = next((yy for yy in range(y1 - aisle + 1, y1 - aisle - 4, -1) if wet(x, yy)), mid) - 3
            cells = [(x + i, y + j) for i in range(-1, 3) for j in range(-1, 4)]
            if all(wet(a, b) and (a, b) not in taken for a, b in cells):
                put("pews_y3", (x, y))
                taken |= set(cells)
                got += 1

    def rows(self):
        return ["".join(r).replace(BRIDGE, CHASM) for r in self.g]


# --- T147: a floor that falls to its way down (a test, judged at Gate 16b) ---------------------------------------------
# A floor with "fall" (metres) gets "heights" (elevation.gd, gym_hills' system): the floor falls from `<` to `>` by that
# much. Its rooms, dens and landmark rooms are flat, each at the level the way gives it (by walking: dd / (du + dd), 1 at
# `<`, 0 at `>`, so a side room keeps about its junction's level), each a step below the one before it on the way; the
# runs between them are ramps (the floor relaxed between the flat rooms); the rock takes its nearest floor's height and
# is held to CAP_M (no rise toward +x or +y steeper than that a tile, or the ground folds over what is behind it and the
# y-sort breaks; elevation.gd). lay_walls lays runs of 2 where a run of 4's floor in front changes by more than
# RAMP_STEP, so a ramp's walls step down a piece at a time; world.gd place_rocks stands each piece at the height of the
# floor in front of its middle tile.
CAP_M = 0.6
RAMP_STEP = 0.1        # metres along a run of 4's front before it is laid as runs of 2
RELAX = (1500, 1.85)   # the ramps: red-black over-relaxation, its sweeps and factor
ALPHA = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz-_"   # elevation.gd's: two a tile, centimetres


def floor_heights(rows, up, down, fall, regions):
    """Metres per tile (rows of floats): the floor falling `fall` from `up` to `down`, each region (x0, y0, x1, y1) flat,
    the rest relaxed between them, the rock at its nearest floor's height held to CAP_M. Also the folds left (rises past
    CAP_M toward +x or +y with a floor tile on either side) and the floor's steepest step."""
    import numpy as np
    h, w = len(rows), len(rows[0])
    opn = np.array([[c not in OPEN_NOT for c in row] for row in rows])

    def walk(src):                       # steps from src over every open tile (solids too: the heights are the ground's)
        d = np.full((h, w), np.inf)
        d[src[1], src[0]] = 0
        q = deque([src])
        while q:
            x, y = q.popleft()
            for dx, dy in D4:
                nx, ny = x + dx, y + dy
                if 0 <= nx < w and 0 <= ny < h and opn[ny, nx] and d[ny, nx] == np.inf:
                    d[ny, nx] = d[y, x] + 1
                    q.append((nx, ny))
        return d
    du, dd = walk(up), walk(down)
    with np.errstate(invalid="ignore"):          # (rock: inf / inf, masked out)
        c = np.where(opn & np.isfinite(du), dd / np.maximum(du + dd, 1), 0.0)
    fixed = np.zeros((h, w), bool)
    for x0, y0, x1, y1 in regions:       # rooms flat, at their tiles' mean
        m = np.zeros((h, w), bool)
        m[y0:y1 + 1, x0:x1 + 1] = True
        m &= opn & ~fixed
        if m.any():
            c[m] = c[m].mean()
            fixed |= m
    lo, hi = c[down[1], down[0]], c[up[1], up[0]]
    v = np.clip((c - lo) / (hi - lo), 0.0, 1.0) * fall
    v[~opn] = 0.0
    o = np.pad(opn, 1).astype(float)
    n = o[:-2, 1:-1] + o[2:, 1:-1] + o[1:-1, :-2] + o[1:-1, 2:]
    yy, xx = np.mgrid[0:h, 0:w]
    free = opn & ~fixed & (n > 0)
    cols = [free & ((xx + yy) % 2 == k) for k in (0, 1)]
    sweeps, omega = RELAX
    for _ in range(sweeps):              # the ramps: each free tile the mean of its open neighbours (Neumann at the rock)
        for col in cols:
            p = np.pad(v, 1)
            s = p[:-2, 1:-1] + p[2:, 1:-1] + p[1:-1, :-2] + p[1:-1, 2:]
            v[col] += omega * (s[col] / n[col] - v[col])
    H = [[float(v[y, x]) if opn[y, x] else None for x in range(w)] for y in range(h)]
    q = deque((x, y) for y in range(h) for x in range(w) if opn[y, x])
    while q:                             # the rock at its nearest floor's height
        x, y = q.popleft()
        for dx, dy in D4:
            nx, ny = x + dx, y + dy
            if 0 <= nx < w and 0 <= ny < h and H[ny][nx] is None:
                H[ny][nx] = H[y][x]
                q.append((nx, ny))
    for _ in range(6):                   # the rock held to CAP_M: lowered from up-screen, raised from down-screen
        for y in range(h):
            for x in range(w):
                if not opn[y, x]:
                    lim = min(H[y - 1][x] + CAP_M if y else 99.0, H[y][x - 1] + CAP_M if x else 99.0)
                    H[y][x] = min(H[y][x], lim)
        for y in range(h - 1, -1, -1):
            for x in range(w - 1, -1, -1):
                if not opn[y, x]:
                    lim = max(H[y + 1][x] - CAP_M if y < h - 1 else -99.0, H[y][x + 1] - CAP_M if x < w - 1 else -99.0)
                    H[y][x] = max(H[y][x], lim, 0.0)
    folds, steep = 0, 0.0
    for y in range(h):
        for x in range(w):
            for nx, ny in ((x + 1, y), (x, y + 1)):
                if nx < w and ny < h and (opn[y, x] or opn[ny, nx]):
                    folds += H[ny][nx] - H[y][x] > CAP_M + 1e-6
                    if opn[y, x] and opn[ny, nx]:
                        steep = max(steep, abs(H[ny][nx] - H[y][x]))
    return H, folds, steep


def enc_heights(H):
    enc = lambda m: ALPHA[min(4095, int(round(m * 100))) // 64] + ALPHA[min(4095, int(round(m * 100))) % 64]
    return ["".join(enc(m) for m in row) for row in H]


def make(spec):
    for attempt in range(40):
        f = Floor(spec, spec["seed"] + 1000 * attempt)
        try:
            f.build()
            f.thicken()
            f.wander()
            f.place_stairs()
            f.start_pos = None
            f.widen_gauntlet()
            f.thicken()
            f.place_landmarks()                                                              # T137
            f.thicken()
            f.add_pools()
            f.flood_strays()                                                                 # T142
            f.add_vents()
            f.start()
            f.spawn()
            f.check()
            f.landmark_check()
            f.bone_piles()
            ends = f.bone_ends() if "bones_x2" in kit(dungeon_of(spec["id"])) else set()   # (once its bones pieces are rendered)
            f.clutter()                                                                      # T136
            f.chasms()                                                                       # T143
            f.way_out()                                                                      # T191
            f.bays()
            f.hgt = None
            if spec.get("fall"):                                                             # T147
                regions = f.rooms + f.dens + [(x0, y0, x0 + rw - 1, y0 + rh - 1) for x0, y0, rw, rh in (mk["rect"] for mk in f.marks)]
                f.hgt, f.folds, f.steep = floor_heights(f.rows(), f.up, f.down, spec["fall"], regions)
            f.rocks, f.bare = lay_walls(f.rows(), dungeon_of(spec["id"]), spec["seed"], set(ends) | f.lm_faces, f.hgt, f.way)
            f.laps = lay_walls.laps
            f.set_pieces()                                                                   # T143
            f.landmark_pieces()                                                              # T145
            f.landmark_check()
            f.attempt = attempt
            return f
        except (AssertionError, ValueError, IndexError, KeyError) as e:
            last = e
    raise SystemExit("floor %s failed 40 seeds: %s" % (spec["id"], last))


# --- T135: the walls laid ---------------------------------------------------------------------------------------------
# Every wall face the camera sees (a rock tile with open floor at +x or +y; tools/render_rocks.py's kit only has faces that
# look down-screen) gets a piece of the dungeon's wall kit (T134: `dwall_<dungeon>_<id>`, data/props.gd `rockfoot_`). Such
# faces make monotone chains, screen-left to screen-right (x faces run +x, y faces run -y): an x face then a y face is an
# outer corner, a y face then an x face an inner one. A corner piece goes where both its legs are 2 or more; the rest of a
# face is runs of 4 and 2, the last one stepped back over its neighbour when one tile is left (a jog of one tile takes a run
# of 2 over the rock beside it along its line); a chain's free left end on an x face is `end_l`, its free right end on a y
# face `end_r`. Variants by the floor's seed, never one next to itself. The game keeps a piece's cells on rock only
# (`"rock_trim"`: the corners' and ends' fallen stone lies on walkable floor), so the floor is not changed.
# T191: an outer corner with a leg of one tile takes `nook_out` over the runs that meet there; a first floor's `<` stands at the foot of
# `stair_day` (`way_out`); no two pictures take turns (A B A B). Every piece's stones cross the join it owns (render_rocks.py `owned`), so
# where a run is stepped back over its neighbour the one whose owned end lies on the other is in front (world.gd `sort_spill`).
KIT_BASES = ("run_x2", "run_x4", "run_y2", "run_y4", "corner_out", "corner_in", "end_l", "end_r", "bones_x2", "bones_y2", "nook_out", "stair_day")
_ANCHORS = {}


def kit(dungeon):
    if not _ANCHORS:
        import json
        import re
        src = open(os.path.join(ROOT, "data", "props.gd")).read()
        _ANCHORS.update(json.loads(re.search(r"const ANCHORS := (\{.*?\})\n", src, re.S).group(1)))
    out = {}
    for base in KIT_BASES:
        pid = "dwall_%s_%s" % (dungeon, base)
        if base.startswith(("bones_", "nook_", "stair_")) and "%s/rockfoot_%s" % (dungeon, pid) not in _ANCHORS:
            continue                                  # (T107c: the bones pieces not rendered yet)
        foot = _ANCHORS["%s/rockfoot_%s" % (dungeon, pid)]     # T136: each dungeon's kit in its own theme
        nv = 0
        while "%s/rock_%s_%d" % (dungeon, pid, nv) in _ANCHORS:
            nv += 1
        out[base] = (pid, (int(foot[3]), int(foot[4])), max(nv, 1))
    return out


def set_kit(dungeon="warrens"):
    """T143: the set pieces rendered so far: base -> their footprint [w, d, mask, ox, oy] (T144: in either dungeon)."""
    kit(dungeon)
    pre = "%s/rockfoot_dwall_%s_" % (dungeon, dungeon)
    return {b: _ANCHORS[pre + b] for b in SET_BASES if pre + b in _ANCHORS}


def face_edges(rows):
    """(x faces, y faces): rock tiles with open floor at +y, and at +x."""
    h = len(rows)

    def rock(x, y):
        return x < 0 or y < 0 or y >= h or x >= len(rows[y]) or rows[y][x] in OPEN_NOT
    xe = {(x, y) for y in range(h) for x in range(len(rows[y])) if rock(x, y) and not rock(x, y + 1)}
    ye = {(x, y) for y in range(h) for x in range(len(rows[y])) if rock(x, y) and not rock(x + 1, y)}
    return xe, ye, rock


def lay_walls(rows, dungeon, seed, ends=(), hgt=None, way=None):
    """{footprint top-left: piece id (":<variant>" when it has several; "a|b" two pieces at one tile)}, and the faces
    left bare. T107c: `ends` (Floor.bone_ends) are dead ends' end faces, (kind, two tiles): each gets the kit's bones
    piece first, and no corner or end piece takes its tiles (the legs beside it get runs). T147: on a floor with `hgt`
    (floor_heights), a run of 4 whose floor in front changes by more than RAMP_STEP is laid as runs of 2. T191: `way` is the
    first of the 4 tiles of the way out's stair, along an x face."""
    xe, ye, rock = face_edges(rows)

    def ramp(kind, span):                # the floor in front of a run's faces: +y of an x face, +x of a y face
        if hgt is None:
            return False
        fr = [hgt[y + 1][x] if kind == "x" else hgt[y][x + 1] for x, y in span]
        return max(fr) - min(fr) > RAMP_STEP
    k, rng, table, bare = kit(dungeon), random.Random(seed), {}, 0
    lay_walls.laps = laps = {}           # T191: see `lap` below

    def succ(kind, t):
        x, y = t
        if kind == "x":
            return ("x", (x + 1, y)) if (x + 1, y) in xe else (("y", t) if t in ye else None)
        return ("y", (x, y - 1)) if (x, y - 1) in ye else (("x", (x + 1, y - 1)) if (x + 1, y - 1) in xe else None)
    nodes = [("x", t) for t in sorted(xe)] + [("y", t) for t in sorted(ye)]
    nxt = {n: succ(*n) for n in nodes}
    has_pred = {v for v in nxt.values() if v}
    for first in nodes:
        if first in has_pred:
            continue
        segs, n = [], first
        while n:
            if segs and segs[-1][0] == n[0]:
                segs[-1][1].append(n[1])
            else:
                segs.append([n[0], [n[1]]])
            n = nxt[n]
        cov = [[False] * len(ts) for _, ts in segs]
        at = [sum(len(ts) for _, ts in segs[:j]) for j in range(len(segs))]
        pieces = []                                   # (place along the chain, base, frame)
        over = []                                     # (kind, place): an odd tile two pieces share
        for j, (kind, ts) in enumerate(segs):         # T107c: a dead end's end face: the bones piece
            for i in range(len(ts) - 1):
                if (kind, tuple(sorted(ts[i:i + 2]))) in ends and "bones_" + kind + "2" in k and not cov[j][i]:
                    pieces.append((at[j] + i, "bones_%s2" % kind, ts[i] if kind == "x" else ts[i + 1]))
                    cov[j][i] = cov[j][i + 1] = True
        for j, (kind, ts) in enumerate(segs):         # T191: the way out
            if way and kind == "x" and way in ts and "stair_day" in k:
                i = ts.index(way)
                assert len(ts) >= i + 4 and not any(cov[j][i:i + 4]), "no room for the way out's stair"
                pieces.append((at[j] + i, "stair_day", way))
                cov[j][i:i + 4] = [True] * 4
        nooks = []                                    # T191: outer corners no corner_out takes
        for j in range(len(segs) - 1):
            (ka, ta), (_, tb) = segs[j], segs[j + 1]
            if ka == "x" and "nook_out" in k and not (len(ta) >= 2 and len(tb) >= 2 and not (cov[j][-1] or cov[j][-2] or cov[j + 1][0] or cov[j + 1][1])):
                if not (cov[j][-1] and cov[j + 1][0]):    # (a bones piece either side is its own corner)
                    nooks.append(ta[-1])
            if len(ta) >= 2 and len(tb) >= 2 and not (cov[j][-1] or cov[j][-2] or cov[j + 1][0] or cov[j + 1][1]):
                pieces.append((at[j] + len(ta) - 2, "corner_out" if ka == "x" else "corner_in",
                               (ta[-1][0] - 1, ta[-1][1]) if ka == "x" else ta[-1]))
                cov[j][-1] = cov[j][-2] = cov[j + 1][0] = cov[j + 1][1] = True
        if segs[0][0] == "x" and len(segs[0][1]) >= 2 and not (cov[0][0] or cov[0][1]):
            pieces.append((0, "end_l", segs[0][1][0]))
            cov[0][0] = cov[0][1] = True
        if segs[-1][0] == "y" and len(segs[-1][1]) >= 2 and not (cov[-1][-1] or cov[-1][-2]):
            pieces.append((at[-1] + len(segs[-1][1]) - 2, "end_r", segs[-1][1][-1]))
            cov[-1][-1] = cov[-1][-2] = True
        for j, (kind, ts) in enumerate(segs):
            i = 0
            while i < len(ts):
                if cov[j][i]:
                    i += 1
                    continue
                e = i
                while e < len(ts) and not cov[j][e]:
                    e += 1
                p = i
                while p < e:
                    rem = e - p
                    size = 4 if rem >= 4 and (rem < 6 or rng.random() < 0.6) else min(rem, 2)
                    if size == 4 and ramp(kind, ts[p:p + 4]):
                        size = 2
                    span = ts[p:p + size]
                    if size == 1:                     # one edge left: a run of 2 over it and its neighbour on the line
                        x, y = ts[p]
                        before, after = ((x - 1, y), (x + 1, y)) if kind == "x" else ((x, y + 1), (x, y - 1))
                        if p > 0:
                            span = ts[p - 1:p + 1]
                            over.append((kind, at[j] + p, at[j] + p - 1))
                        elif p + 1 < len(ts):
                            span = ts[p:p + 2]
                            over.append((kind, at[j] + p, at[j] + p + 1))
                        elif rock(*before):
                            span = [before, ts[p]]
                        elif rock(*after):
                            span = [ts[p], after]
                        else:
                            bare += 1
                            p += 1
                            continue
                    base = ("run_x" if kind == "x" else "run_y") + str(max(len(span), size))
                    pieces.append((at[j] + p, base, span[0] if kind == "x" else span[-1]))
                    p += size
                i = e
        # T191: where two pieces share a tile, the one whose joint stones cross the other's plumb end lies in front (world.gd sort_spill):
        # the later piece on an x face, the earlier one on a y face
        length = lambda b: int(b[-1]) if b[-1].isdigit() else 2 if b.startswith("end_") else 4
        for kind, own_, spot in over:
            both = [q for q in pieces if q[0] == own_] + [q for q in pieces if q[0] != own_ and q[0] <= spot < q[0] + length(q[1])]
            if len(both) >= 2:
                both = sorted((q[0] - (0.5 if q[0] == own_ and spot < own_ else 0), q) for q in both[:2])
                _, base, fr = both[1 if kind == "x" else 0][1]
                laps[(fr[0] + k[base][1][0], fr[1] + k[base][1][1])] = kind
        names = []
        for _, base, fr in sorted(pieces):
            pid, (ox, oy), nv = k[base]
            v = rng.randrange(nv)
            for _ in range(nv - 1):                   # never next to itself; T191: nor two taking turns
                if names[-1:] == [(base, v)] or len(names) > 2 and names[-2] == (base, v) and names[-1] == names[-3]:
                    v = (v + 1) % nv
            key = (fr[0] + ox, fr[1] + oy)
            name = ("%s:%d" % (pid, v)) if nv > 1 else pid
            table[key] = (table[key] + "|" + name) if key in table else name    # (two pieces sharing a top-left tile)
            names.append((base, v))
        for x, y in nooks:                            # (its variant by its place: the runs' draws stay as they were)
            pid, (ox, oy), nv = k["nook_out"]
            key, name = (x + ox, y + oy), "%s:%d" % (pid, (x * 7 + y * 13 + x * y) % nv)
            table[key] = (table[key] + "|" + name) if key in table else name
    return table, bare


def dungeon_of(map_id):
    return "hollow" if map_id.startswith("hollow") else "warrens"


def gd_rocks(table):
    return "{%s}" % ", ".join('Vector2i(%d, %d): "%s"' % (t[0], t[1], v) for t, v in sorted(table.items(), key=lambda kv: (kv[0][1], kv[0][0])))


CHAMBERS = ("warrens_den", "hollow_chamber")   # the hand-made boss chambers in data/maps.gd


def chamber_rows(map_id):
    import re
    src = open(os.path.join(ROOT, "data", "maps.gd")).read()
    body = src[src.index('\t"%s": {' % map_id):]
    body = body[body.index('"rows": ['):]
    return re.findall(r'^\t+"(.*)",$', body[: body.index("\t\t],")], re.M)


# --- output -----------------------------------------------------------------------------------------------------------
def gd_floor(f):
    s, look = f.spec, f.spec["look"]
    a = look["ambient"]
    spawns = ", ".join('"%s": "%s"' % (ch, kind) for ch, (kind, _) in s["kinds"].items())
    gname = look["ground"]
    pool = '\t\t"impassable_ground": ["~", "%s", "%s"],\n' % (BONE_HEAP, SET_SOLID) if s.get("pools") else '\t\t"impassable_ground": ["%s", "%s"],\n' % (BONE_HEAP, SET_SOLID)
    ground = ('{".": "%s", "%s": "%s", "%s": "%s", "~": "water"}' if s.get("pools") else '{".": "%s", "%s": "%s", "%s": "%s"}') % (gname, BONE_HEAP, gname, SET_SOLID, gname)
    span = ('{"%s": %s, "water": 8.0}' if s.get("pools") else '{"%s": %s}') % (gname, look["span"])
    tc, tr, ts = look["torch"]
    dk, dn = look["decals"]
    col = lambda c: "Color(%s, %s, %s)" % tuple(c)
    lines = [
        '\t"%s": {' % s["id"],
        '\t\t"name": "%s",' % s["name"],
        '\t\t"ambience": "%s",' % look["ambience"],
        '\t\t"theme": "%s",' % look["theme"],
        ('\t\t"mouth": ["%s", "%s"],' % s["mouth"]) if s.get("mouth") else None,
        '\t\t"ambient": Color(%s, %s, %s),' % a,
        '\t\t"default_ground": "%s",' % gname,
        '\t\t"ground": %s,' % ground,
        pool.rstrip("\n") if pool else None,
        '\t\t"ground_span": %s,' % span,
        '\t\t"splat": {"relief": {"%s": 0.3}, "patch_strength": 0.18, "wall_shadow": 0.65},' % gname,
        '\t\t"grade": %s,' % look["grade"],
        '\t\t"decals": {"%s": [[%s], %s]},' % (gname, ", ".join('"%s"' % k for k in dk), dn),
        '\t\t"clutter": {%s},' % ", ".join('"%s": "%s"' % kv for kv in CLUTTER_DECALS.items()),            # T136
        '\t\t"props": {"%s": "bonepile", "%s": "coffer", %s},' % (BONE_PILE, CHEST, ", ".join('"%s": "%s"' % kv for kv in list(SOLIDS.items()) + list(LM_PROPS.items()))),
        '\t\t"structures": {%s},' % ", ".join('"%s": "%s"' % kv for kv in STRUCTS.items()),
        '\t\t"rock_tint": %s,' % col(look["rock_tint"]),
        '\t\t"torch_light": [%s, %s, %s],' % (col(tc), tr, ts),
        '\t\t"torch_height": %s,' % TORCH_HEIGHT,
        '\t\t"glow_kinds": [%s],' % ", ".join('"%s"' % k for k in look["glow_kinds"]),
        '\t\t"glow_light": %s,' % col(look["glow_light"]),
        '\t\t"glow_chance": %s,' % look["glow_chance"],
        '\t\t"glow_power": %s,' % look["glow_power"],                                                       # T146
        '\t\t"torch_pool": %s,' % look["pool"],
        '\t\t"stair_light": [%s, %s, %s, %s],' % ((col(look["stair"][0]),) + tuple(look["stair"][1:])),
        ('\t\t"way_light": [%s, %s, %s, %s],' % ((col(look["day"][0]),) + tuple(look["day"][1:]))) if not s.get("up_stair", True) else None,   # T191
        ('\t\t"shimmer": [%s, %s],' % (col(look["shimmer"][0]), look["shimmer"][1])) if look.get("shimmer") else None,
        ('\t\t"air": %s,' % col(look["air"])) if look.get("air") else None,
        '\t\t"torch_chance": %s,' % s["torch"],
        '\t\t"blocks": {"#": {"top": "wall_top", "void": true}},',       # T135: no code-drawn walls, the rock is black
        '\t\t"rock_trim": true,',
        '\t\t"lips": true,',                                  # T143: the near edges broken (T144: the Hollow Deep's too)
        '\t\t"rocks": %s,' % gd_rocks(f.rocks),
        '\t\t"laps": %s,' % gd_rocks(f.laps),        # T191
        '\t\t"minimap": "explored",',
        '\t\t"floor_respawn": 180.0,',
        '\t\t"leash": 18,',
        ('\t\t"elite_chance": %s,' % s["elite"]) if s.get("elite", ELITE_CHANCE) != ELITE_CHANCE else None,
        '\t\t"spawns": {%s},' % spawns,
        ('\t\t"elite_tiles": [%s],' % ", ".join("Vector2i(%d, %d)" % t for t in f.elites)) if f.elites else None,     # T137
        ('\t\t"torch_at": [%s],' % ", ".join("Vector2i(%d, %d)" % t for t in [t for mk in f.marks for t in mk["torches"]] + getattr(f, "set_torches", [])))
        if f.marks or getattr(f, "set_torches", []) else None,
        ('\t\t"lights": [%s],' % ", ".join('{"tile": Vector2i(%d, %d), "lift": 40, "radius": %s, "strength": %s}' % l for mk in f.marks for l in mk["lights"]))
        if any(mk["lights"] for mk in f.marks) else None,
        ('\t\t"fires": [%s],' % ", ".join('{"at": Vector2(%s, %s), "lift": 26, "size": %s}' % fi for mk in f.marks for fi in mk["fires"]))
        if any(mk["fires"] for mk in f.marks) else None,
        ('\t\t"landmarks": [%s],' % ", ".join(gd_mark(mk, dungeon_of(s["id"])) for mk in f.marks)) if f.marks else None,
        '\t\t"gauntlet": {"kinds": [%s], "count": %d},' % (", ".join('"%s"' % k for k in s["gauntlet"]), s["gauntlet_n"]),
        '\t\t"portals": {',
        ('\t\t\t"<": {"to": "%s", "at": "%s", "label": "%s", "color": Color(0.55, 0.75, 1.0), "stair": true, "down": false},' % (s["up"][0], s["up"][1], s["up_name"]))
        if s.get("up_stair", True) else
        ('\t\t\t"<": {"to": "%s", "at": "%s", "label": "%s", "color": Color(0.4, 0.7, 1.0), "day": true},' % (s["up"][0], s["up"][1], s["up_name"])),
        '\t\t\t">": {"to": "%s", "at": "%s", "label": "%s", "color": Color(1.0, 0.8, 0.45), "stair": true, "down": true},' % (s["down"][0], s["down"][1], s["down_name"]),
        '\t\t},',
        '\t\t"rows": [',
    ]
    lines = [ln for ln in lines if ln is not None]
    if f.hgt:                                                  # T147: elevation.gd's rows
        lines += ['\t\t"heights": ['] + ['\t\t\t"%s",' % r for r in enc_heights(f.hgt)] + ['\t\t],', '\t\t"rows": [']
        lines.remove('\t\t"rows": [')
    lines += ['\t\t\t"%s",' % r for r in f.rows()]
    lines += ['\t\t],', '\t},']
    return "\n".join(lines)


def gd_mark(mk, dungeon):
    x0, y0, w, h = mk["rect"]
    return '{"id": "%s", "name": "%s", "lore": "%s", "rect": Rect2i(%d, %d, %d, %d), "chests": [%s], "roll": "%s"}' % (
        mk["id"], mk["name"], mk["lore"].replace('"', '\\"'), x0, y0, w, h, ", ".join("Vector2i(%d, %d)" % t for t in mk["chest"]), dungeon)


# T147: gym_slope (data/gyms.gd), the test before the floor: two rooms joined by a ramp 4 wide, the floor falling
# SLOPE_FALL from the east room (down-screen, the start) to the west one (up-screen), as the Deep Runs fall from `<` to
# `>`; its rows, heights and wall pieces are written to data/dungeons.gd (SLOPE_ROWS, SLOPE_HEIGHTS, SLOPE_ROCKS).
SLOPE_FALL = 2.0
SLOPE_ROOMS = ((3, 3, 14, 15), (33, 3, 44, 15))      # west (low), east (high)
SLOPE_RAMP = (15, 7, 32, 10)


def gym_slope():
    w, h = 48, 20
    g = [["#"] * w for _ in range(h)]
    for x0, y0, x1, y1 in SLOPE_ROOMS + (SLOPE_RAMP,):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                g[y][x] = "."
    g[9][38] = "S"
    rows = ["".join(r) for r in g]
    H, folds, steep = floor_heights(rows, (40, 9), (8, 9), SLOPE_FALL, SLOPE_ROOMS)
    table, bare = lay_walls(rows, "warrens", 147, (), H)
    print("gym_slope      %d wall pieces, %d faces bare, %d folds, steepest step %.2f m" % (len(table), bare, folds, steep))
    return rows, H, table


def write_gd(floors):
    head = (
        "# Generated by tools/gen_dungeon.py (T71): do not edit by hand. Dungeon floors, merged into the maps world.gd `load_map` knows.\n"
        "# Each floor: `<` (stair up) with `u` beside it where a stair down from the floor above lands you, `>` with `v` beside it\n"
        "# where a stair up from the floor below does, `S` a start tile, `~` water (the Drowned Crypts). T72/T73 hook the floors up\n"
        "# to the hand-made ones (`warrens`, `warrens_den`, `hollow`, `hollow_chamber`, whose maps must carry `u` and `v`).\n"
        "extends RefCounted\n\nconst FLOORS := {\n")
    body = "\n".join(gd_floor(f) for f in floors)
    cham = []
    for cid in CHAMBERS:
        table, bare = lay_walls(chamber_rows(cid), dungeon_of(cid), 135)
        print("%-14s %d wall pieces, %d faces bare" % (cid, len(table), bare))
        cham.append('\t"%s": %s,' % (cid, gd_rocks(table)))
        cham.append('\t"%s_laps": %s,' % (cid, gd_rocks(lay_walls.laps)))
    tail = "\n# T135: the boss chambers' wall pieces (data/maps.gd rows; world.gd place_rocks reads them by map id)\nconst CHAMBER_ROCKS := {\n%s\n}\n" % "\n".join(cham)
    rows, H, table = gym_slope()
    tail += ("\n# T147: gym_slope's rows, heights and wall pieces (data/gyms.gd)\nconst SLOPE_ROWS := [\n%s]\nconst SLOPE_HEIGHTS := [\n%s]\n"
             "const SLOPE_ROCKS := %s\n") % ("".join('\t"%s",\n' % r for r in rows), "".join('\t"%s",\n' % r for r in enc_heights(H)), gd_rocks(table))
    with open(os.path.join(ROOT, "data", "dungeons.gd"), "w") as fh:
        fh.write(head + body + "\n}\n" + tail)


COL = {"#": (22, 20, 24), ".": (96, 88, 80), "S": (240, 240, 120), "<": (110, 190, 255), ">": (255, 200, 110),
       "u": (110, 190, 255), "v": (255, 200, 110), "*": (255, 120, 40), "~": (40, 70, 120),
       "a": (220, 70, 60), "c": (230, 140, 60), "w": (150, 220, 210), "g": (120, 120, 230), "p": (200, 120, 200)}


def preview(f, scale=6):
    from PIL import Image, ImageDraw
    img = Image.new("RGB", (f.w * scale, f.h * scale), COL["#"])
    px = img.load()
    for y in range(f.h):
        for x in range(f.w):
            c = COL.get(f.g[y][x], COL["."])
            for dy in range(scale):
                for dx in range(scale):
                    px[x * scale + dx, y * scale + dy] = c
    d = ImageDraw.Draw(img)
    for x0, y0, w, h in (mk["rect"] for mk in f.marks):
        d.rectangle([x0 * scale, y0 * scale, (x0 + w) * scale - 1, (y0 + h) * scale - 1], outline=(120, 255, 140))
    for x, y in f.gauntlet_path:
        d.rectangle([x * scale + 2, y * scale + 2, x * scale + scale - 3, y * scale + scale - 3], outline=(255, 255, 255))
    return img


def sheet(floors):
    from PIL import Image, ImageDraw
    imgs = [preview(f) for f in floors]
    W = sum(i.width for i in imgs) + 20 * (len(imgs) + 1)
    H = max(i.height for i in imgs) + 60
    out = Image.new("RGB", (W, H), (12, 12, 14))
    d = ImageDraw.Draw(out)
    x = 20
    for f, i in zip(floors, imgs):
        out.paste(i, (x, 40))
        d.text((x, 12), "%s  %dx%d  path %d (target %s)  %s" % (f.spec["id"], f.w, f.h, f.path_len, f.spec["target"], f.counts), fill=(220, 210, 190))
        x += i.width + 20
    return out


def main():
    floors = [make(s) for s in FLOORS]
    for f in floors:
        print("%-10s %dx%d rooms %d path %d (target %s) spawns %s seed try %d, %d wall pieces, %d faces bare, %d dead ends of bones, clutter %s" % (
            f.spec["id"], f.w, f.h, len(f.rooms), f.path_len, f.spec["target"], f.counts, f.attempt, len(f.rocks), f.bare, f.heaps, f.clutter_n))
        for mk in f.marks:
            print("    landmark %s at %s, chests %s, elites %s" % (mk["id"], mk["rect"], mk["chest"], f.elites))
        if f.hgt:
            print("    heights: falls %.1f m from < to >, %d folds, steepest step %.2f m" % (f.spec["fall"], f.folds, f.steep))
        if getattr(f, "lm_short", None):
            print("    SHORT: landmark dressings not placed:", ", ".join(f.lm_short))
    if "--check" in sys.argv:
        return
    write_gd(floors)
    mock = os.path.join(ROOT, "tools", "mockups")
    for f in floors:
        preview(f).save(os.path.join(mock, "floor_%s.png" % f.spec["id"]))
    sheet(floors).save(os.path.join(mock, "floors.png"))


if __name__ == "__main__":
    main()
