#!/usr/bin/env python3
"""T93b: the rock kit. Cliff pieces pre-rendered like the town kit (tools/render_buildings.py's camera, sun
and passes), their faces toward the camera. Heights the way Mir made them on one flat plane: the raised
ground simply lies up-screen of a face, and the cells under the face are solid.

    pip install bpy
    python3 tools/render_rocks.py                 # every piece of both sets (~1 min each)
    python3 tools/render_rocks.py run_x4 shore_steps    # only these
    python3 tools/render_rocks.py --list          # the joins, for chaining pieces (no Blender needed)

Output (tiles/saltmere/): rock_<id>.png (1x) and rockshadow_<id>.png (its ground shadow, 1x), and in
data/props.gd ANCHORS:
    rock_<id>        [x, y, 1]   the pixel on the centre of the footprint rect, on the ground
    rockshadow_<id>  [x, y, 1]   the same pixel in the shadow sprite
    rockfoot_<id>    [w, d, mask, ox, oy]   the footprint: w*d chars row by row from its top-left tile
                     ('#' solid, 's' steps: walkable, '.' not the piece's), and that tile relative to the
                     piece's frame (the grid its JOINS are given in).
A map's "rocks" table (world.gd place_rocks) puts a piece by its footprint's top-left tile, so a piece whose
frame is at F goes in the table at F + (ox, oy). chain() lines pieces up by their joins.

Two sets: the land set (dry rock, grass and sea pinks on the top edge, scree at the foot) and the shore set
(ids "shore_..."; wet rock, weed and a foam line at the foot, for standing in water). Each has straight runs
along x and along y (two lengths), an outer and an inner corner, two ends, a run of steps and two boulders.
A face is a base line (tiles, in the piece's frame) with a height (H_M: 128 px on screen, so the ground
behind a face's top edge lies 2 tiles up in x and y from where that edge is in 3D). Along a chain the
texture and the strata run on without a break and each piece's own noise fades out at its joins, so pieces
meet without a seam. Which cells are solid is found by casting the camera's rays at the model: a cell whose
ray first meets the rock face is under the face; one whose ray meets a stair tread is a step.
"""
import json
import math
import os
import shutil
import sys
import tempfile
import zlib

import numpy as np
from PIL import Image, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

H_PX = 128                       # face height on screen
H_M = H_PX / (88 / 1.83)         # 2.66 m (88 px = 1.83 m)
TEX_M = 2.0                      # the rock photo's size; one repeat per 2 tiles along a face (2.1 m)
ROCK = "dark_rock_02"            # Poly Haven, CC0: stratified dark rock, with displacement and normals
R = 0.7                          # corner radius (tiles)
LEAN = 0.04                      # the face leans back 4 cm per metre
STRIP = 0.3                      # depth of the grass edge behind the lip (tiles); fades out to the ground
#   (a hero on the first row behind a face stands ~11 px above its lip on screen: the edge, tufts and sea pinks stay under that)
# T99: the blend and the flight along the face
TURF = (0.1, 0.34)               # m: how far the map's grass hangs over the lip and down the face (ragged)
LIP_SOIL = (0.08, 0.2)           # m: the soil showing under the turf, below its ragged edge
FOOT_REACH = (0.5, 1.0)          # tiles: how far the foot's soil, scree and tufts spread onto the lower ground
FLIGHT_IN, FLIGHT_OUT = 0.55, 0.3      # (round 3: narrower)     # tiles: a flight's treads run from inside the face to this far in front of it
LANDING = 0.5                    # tiles: the top tread, flush with the lip, at the flight's left end
# the rock's tone (T99, chosen in the --preview rows): HSV value and saturation over the scans' brown, and how
# much the crevices darken (ambient occlusion: its mix and distance m)
TONES = {"a_today": (1.45, 0.30, 0.85, 0.35), "b_lighter": (1.75, 0.26, 0.95, 0.4), "c_light": (2.05, 0.22, 1.0, 0.55)}
TONE = "c_light"         # the owner, T99 draft round 1

# Where each piece meets the next, screen-left to screen-right (frame tiles): (left join, right join);
# None = a free end. A chain: end_l, run_x*/steps, corner_out, run_y*, corner_in, run_x*, ..., run_y*, end_r.
JOINS = {
    "end_l": (None, (1.5, 0.5)),
    "run_x2": ((-0.5, 0.5), (1.5, 0.5)), "run_x4": ((-0.5, 0.5), (3.5, 0.5)),
    "steps": ((-0.5, 0.5), (5.5, 0.5)),
    "corner_out": ((-0.5, 0.5), (1.5, -1.5)),
    "run_y2": ((0.5, 1.5), (0.5, -0.5)), "run_y4": ((0.5, 3.5), (0.5, -0.5)),
    "corner_in": ((0.5, 1.5), (2.5, -0.5)),
    "end_r": ((0.5, 1.5), None),
    "step_down": ((-0.5, 0.5), (3.5, 0.5)),      # T93e: a tall face on the left, a 128 px one on the right
}


def base_of(pid):
    """The piece's shape: tall_ and shore_ ids share their 128 px land piece's path and joins; T134: so do
    dwall_<dungeon>_ ids (the dungeons' wall kit)."""
    for d in DWALL:
        pid = pid.replace("dwall_%s_" % d, "")
    return pid.replace("tall_", "").replace("shore_", "")


def dwall_of(pid):
    """T134: the dungeon a `dwall_<dungeon>_<id>` piece belongs to, or None."""
    return next((d for d in DWALL if pid.startswith("dwall_%s_" % d)), None)


def chain(frame, ids):
    """[(id, frame)] for pieces joined left to right, the first one's frame at `frame` (shore_ and tall_ ids too)."""
    out, f = [], tuple(frame)
    for i, pid in enumerate(ids):
        base = base_of(pid)
        if i:
            prev = JOINS[base_of(ids[i - 1])][1]
            left = JOINS[base][0]
            f = (round(out[-1][1][0] + prev[0] - left[0]), round(out[-1][1][1] + prev[1] - left[1]))
        out.append((pid, f))
    return out


def _line(a, b):
    return ("line", a, b)


def _arc(c, r, a0, a1):
    return ("arc", c, r, a0, a1)


CLIFFS = {
    "run_x2": dict(path=[_line((-.5, .5), (1.5, .5))]),
    "run_x4": dict(path=[_line((-.5, .5), (3.5, .5))]),
    "run_y2": dict(path=[_line((.5, 1.5), (.5, -.5))]),
    "run_y4": dict(path=[_line((.5, 3.5), (.5, -.5))]),
    "corner_out": dict(path=[_line((-.5, .5), (1.5 - R, .5)), _arc((1.5 - R, .5 - R), R, 90, 0),
                             _line((1.5, .5 - R), (1.5, -1.5))]),
    "corner_in": dict(path=[_line((.5, 1.5), (.5, -.5 + R)), _arc((.5 + R, -.5 + R), R, 180, 270),
                            _line((.5 + R, -.5), (2.5, -.5))]),
    "end_l": dict(path=[_line((-.5, .5), (1.5, .5))], free=(True, False)),
    "end_r": dict(path=[_line((.5, 1.5), (.5, -.5))], free=(False, True)),
    # T99: a flight along the face (x from, x to): its landing flush with the lip at the left, down to the right to
    # its foot on the ground; against the face and cut into it, nothing standing out in front
    "steps": dict(path=[_line((-.5, .5), (5.5, .5))], stair=(1.4, 4.6), stair_tall=(0.2, 4.6)),   # (its foot clear of
    # the next piece's cells; round 3: shorter, the face showing beside it; a tall face needs the longer run)
    # T93e: the lip falls from H_TALL to H0 between these distances along the run (tiles): a shoulder, no cross face
    "step_down": dict(path=[_line((-.5, .5), (3.5, .5))], drop=(1.0, 2.9)),
}
# T134 (owner, Gate 14: "Walls need a proper texture ... Not enough character"): the dungeons' wall kit, `dwall_<dungeon>_<id>`,
# built by build_cliff with spec["dw"] set: the rock kit's face, camera, sun and joins, 2.3 m (110 px) tall, with no turf: the
# broken top fades to the black beyond (as Mir's dungeons draw it), roots hang from the lip, rubble and scree lie at the foot,
# damp and mineral streaks climb to ~0.8 m. The stone is graded per dungeon: `grade` multiplies the scans' grey, `value` its
# brightness, `damp` how wet the lower 0.8 m reads (roughness), `streak` the mineral streaks' colour.
DW_H = 2.3
# T134's doorways: a run of 4 with an arched opening in it, `door` = (t from, t to (distance along the run, tiles), the
# arch's crown m, kind): "open" a broken arch over a way through (its cells 'o': walkable, sorted as the piece; frame
# tiles 1-2 of an x run, 1-2 of a y run), "up" a flight climbing into the dark, "down" a flight going down into it (the
# stair's portal is the floor tile in front of its door, (1, 1) in the frame; its cells stay solid). Each arch is a ring
# of worn voussoirs set in the face; the opening's is broken by its crown. Every door is a hole through the wall's depth
# (DOOR_OPEN_DEEP behind the face); a stair's flight and the black beyond it stay within the wall's outline.
CLIFFS["opening_x"] = dict(path=[_line((-.5, .5), (3.5, .5))], door=(1.0, 3.0, 2.05, "open"))
CLIFFS["opening_y"] = dict(path=[_line((.5, 3.5), (.5, -.5))], door=(1.0, 3.0, 2.05, "open"))
CLIFFS["stair_up"] = dict(path=[_line((-.5, .5), (3.5, .5))], door=(0.75, 2.25, 2.0, "up"))
CLIFFS["stair_down"] = dict(path=[_line((-.5, .5), (3.5, .5))], door=(0.75, 2.25, 2.0, "down"))
# T191: the way out of a dungeon: the stair up with the day at its head instead of the dark (a first floor's `<`); and a corner
# whose legs are one tile each, for the many turns too short for corner_out (their faces met in a plumb cut)
CLIFFS["stair_day"] = dict(path=[_line((-.5, .5), (3.5, .5))], door=(0.7, 2.3, 2.05, "day"))
NOOK_R = 0.42
CLIFFS["nook_out"] = dict(path=[_line((-.5, .5), (.5 - NOOK_R, .5)), _arc((.5 - NOOK_R, .5 - NOOK_R), NOOK_R, 90, 0),
                                _line((.5, .5 - NOOK_R), (.5, -.5))])
JOINS.update({"opening_x": JOINS["run_x4"], "stair_up": JOINS["run_x4"], "stair_down": JOINS["run_x4"],
              "opening_y": JOINS["run_y4"], "stair_day": JOINS["run_x4"], "nook_out": ((-0.5, 0.5), (0.5, -0.5))})
DOOR_OPEN_DEEP = 0.85    # m: a door's reveal (the wall's depth, behind its face)
DOOR_DEEP = 0.45 + DOOR_OPEN_DEEP      # m from the base line (RECESS + the reveal): the black at the back of a stair
DOOR_RISE, DOOR_GOING = 0.19, 0.29     # m: a stair's step
RING = 0.34              # m: a voussoir's depth from the arch's inside to its outside
DW_SET = ["run_x2", "run_x4", "run_y2", "run_y4", "corner_out", "corner_in", "end_l", "end_r",
          "opening_x", "opening_y", "stair_up", "stair_down", "stair_day", "nook_out"]
DW_TOP = 0.8                     # tiles: how far the rock's broken top reaches back before it fades to black
DWALL = {
    "warrens": dict(grade=(1.0, 0.74, 0.5), value=0.8, damp=0.35, streak=(0.55, 0.3, 0.16), scree=(0.62, 0.5, 0.38)),
    "hollow": dict(grade=(0.66, 0.82, 0.76), value=0.92, damp=0.75, streak=(0.1, 0.2, 0.17), scree=(0.34, 0.4, 0.38)),
}
DW_NAMES = [("dwall_%s_%s" % (d, p)) for d in DWALL for p in DW_SET]
BOULDERS = {"boulder_a": dict(size=(0.55, 0.5, 0.6), at=(0.0, 0.0)), "boulder_b": dict(size=(1.05, 0.85, 1.0), at=(0.5, 0.5))}
PIECES = [p for p in CLIFFS] + [p for p in BOULDERS]

# T93d: faces built from Poly Haven's CC0 photoscanned rocks (decimated once into tools/.cache), stacked in tiers in
# front of the displaced sheet, which now stands RECESS behind the base line and wanders inward in plan.
# Candidates; build_library keeps only meshes shaped like a rock (some "rocks" are 60 m patches of shore).
# (Tried and left out: rock_09 and coast_land_rocks_02-04 are flat; coast_rocks_02/03 and coastal_cliff_01/02/04 are
# 20-90 m strips of shore; coast_rocks_04 has no files; mountainside is an open shell that shows as shards.)
SCANS = {"land": ["boulder_01", "rock_07"], "shore": ["coast_rocks_05", "boulder_01", "rock_07"]}
BOULDER_SCANS = {"land": {"boulder_a": 0.95, "boulder_b": 1.6}, "shore": {"boulder_a": 0.95, "boulder_b": 1.6}}
RECESS = 0.45            # m behind the base line
WANDER = 0.4             # tiles: how far the sheet's line may wander inward between joins
VARIANTS = 3             # renders of every run (rock_<id>_<n>); corners, ends and steps one each
# tiers along a face: (start, as a share of its height; heights (m); the rock's front relative to the base line (m))
TIERS = [(0.0, (1.2, 1.8), (-0.15, 0.1)), (0.34, (0.9, 1.3), (-0.3, -0.02)), (0.6, (0.8, 1.15), (-0.38, -0.08))]   # T99: the top course up under the turf
LIGHTS = {"houses": (3.0, 0.6), "hard": (4.5, 0.35), "harder": (6.0, 0.25)}     # sun energy, sky strength
LIGHT = "hard"           # chosen in the --preview sheet against the slice's cottage


# T93e: the tall set, crags and outcrops, dressing
H0 = H_M                 # the 128 px face (2.66 m); H_M is set per piece in render_variant
H_TALL = 2 * H0          # 256 px (5.32 m): the raised ground lies 4 tiles up in x and y from the face's 3D top
TALL = ["tall_" + p for p in CLIFFS if p != "step_down"] + ["tall_shore_" + p for p in CLIFFS if p != "step_down"]
# free-standing formations from the land scans, stood like boulders: footprint (tiles), height (m), columns
CRAGS = {
    "crag_a": dict(size=(2, 2), h=3.2, n=2), "crag_b": dict(size=(3, 3), h=4.4, n=3),
    "crag_c": dict(size=(4, 3), h=5.4, n=4), "crag_d": dict(size=(4, 4), h=6.4, n=4),
    "crag_e": dict(size=(5, 5), h=7.2, n=5), "crag_f": dict(size=(6, 6), h=8.0, n=6),
    "outcrop_a": dict(size=(1, 1), h=1.5, n=1), "outcrop_b": dict(size=(1, 1), h=2.1, n=2),
    "outcrop_c": dict(size=(2, 1), h=2.5, n=2), "outcrop_d": dict(size=(2, 2), h=3.0, n=3),
}
# T173: the top of a mass wider than one piece: low bedrock breaking through a turf hummock, to lie in a crag's or a
# scarp's middle (T174) where the blocks' tops drew black
LIDS = {"lid_a": dict(size=(2, 2), h=0.55), "lid_b": dict(size=(3, 3), h=0.8), "lid_c": dict(size=(4, 3), h=0.95)}
CRAGS.update({k: dict(v, n=0, lid=True) for k, v in LIDS.items()})
# T173 (owner, on the jigsaw: "It needs to look a lot busier. Combinations of assets forming natural waves in elevation, boulders
# around the base, outcrops, rocky tiles that are walkable along [the] top"): what is laid with a cliff. crest_ stands on the
# raised ground behind a lip and lifts the skyline; talus_ lies at a face's foot, its heavy stones at the back (the face's
# side); shelf_ is bedrock level with the turf, every cell walkable ('s'). _x4 lies along an x face, _y4 along a y face, _a anywhere
DRESS = {"crest_x4": dict(size=(4, 2), h=2.5), "crest_y4": dict(size=(2, 4), h=2.5), "crest_a": dict(size=(3, 3), h=3.2),
         "talus_x4": dict(size=(4, 2), h=1.25), "talus_y4": dict(size=(2, 4), h=1.25), "talus_a": dict(size=(2, 2), h=1.0),
         "shelf_x4": dict(size=(4, 2), h=0.1), "shelf_y4": dict(size=(2, 4), h=0.1), "shelf_a": dict(size=(3, 3), h=0.1)}
CRAGS.update({k: dict(v, n=0, dress=k.split("_")[0]) for k, v in DRESS.items()})
STRETCH = 1.35           # a crag's stone (a scan stood on its long axis) may be stretched upward this much
# a tall face's tiers: twice as many courses of the 128 px faces' rocks, not bigger rocks
TIERS_TALL = [(0.0, (1.9, 2.6), (-0.15, 0.1)), (0.2, (1.6, 2.2), (-0.22, 0.04)), (0.38, (1.4, 1.9), (-0.3, -0.02)),
              (0.56, (1.1, 1.6), (-0.38, -0.08)), (0.74, (1.0, 1.4), (-0.38, -0.08))]
# CC0 Poly Haven plants (render_props3d.py's bushes, shrubs and ferns), kept in a library like the scans
PLANT_ASSETS = ["searsia_lucida", "shrub_sorrel_01", "wild_rooibos_bush", "fern_02"]
PDIMS = {}               # plant_<variant> -> size (m), filled by build_plants


# T173 (owner, Gate 17: "real cliffs at each step"): the land and shore cliffs' joints, ends, feet and tops. At a join both
# neighbours wear one relief (joint_field), and the piece that sorts in front there (the right one on an x face, the left one
# on a y face: `owned`) carries whole stones across it, its own per variant, and its sheet dissolves over the neighbour's for
# SPILL tiles (world.gd build_rock keeps those columns in front). T191: the dungeons' walls (spec["dw"]) wear the joints and the
# whole scans too (`jig`), not the turf, the courses or the ends (`kit`).
SPILL = 0.42             # tiles past an owned join: the sheet's ragged dissolve
JOINT_BLEND = 0.75       # tiles: how far from a join a piece's own relief takes over
FILL = 0.45              # the kit's fill light (the sun is 3)
SHADE = (1.65, 2.2)       # the kit's stones' tone (the library's 1.3-1.6 is for the boulders that stand alone)
DW_SHADE = (1.4, 1.8)     # T191: the dungeons' walls' (they are graded darker after it)
PALE = 0.76               # and boulder_01's share of it: whole, its photo is the palest of the three
CALM = 3                 # smoothing passes on the pitted scan (boulder_01) where a cliff or a crag wears it
APRON = 0.3              # m: how far soil, scree and turf bank up against a land face's foot
FALLS = {False: ((0.16, 0.3), (0.66, 0.66), (1.2, 1.0)), True: ((0.12, 0.24), (0.52, 0.5), (0.94, 0.77), (1.36, 1.0))}
#                          a free end's falls (tall?): (tiles in from the end, the lip's share of the full height there)


def nvariants(base, tall=False):
    if base in EDGES:                                 # T143: a lip's or a drop's variants (RENDER_ONE=1: one, the target)
        return 1 if os.environ.get("RENDER_ONE") else EDGES[base]["n"]
    if base in SETS and "n" in SETS[base]:            # T144: a column's, a fallen column's, the pews' variants
        return 1 if os.environ.get("RENDER_ONE") else SETS[base]["n"]
    if base in FL.FALLS:                              # T192
        return len(FL.FALLS[base]["looks"])
    if base in FL.STREAM:
        return FL.STREAM[base]["n"]
    if base.startswith(("talus_", "shelf_")) or base == "crest_x4":        # T173: laid in numbers
        return 2
    if tall and base in ("run_x4", "run_y4"):         # T173: the two pieces seen most
        return VARIANTS + 1
    if base in PAL.LOOKS:                             # T206: enough that no two alike share a screen
        return 1 if os.environ.get("RENDER_ONE") else PAL.LOOKS[base]
    return VARIANTS if base.startswith(("run_", "nook_", "quay_run", "quay_side", "hedge_x",
                                        "hedge_y")) else 1
ALL = PIECES + ["shore_" + p for p in PIECES] + TALL + list(CRAGS)



def _poly(pts, r=1.1):
    """T173: a path through `pts` (grid), its bends rounded to radius r: lines and arcs."""
    out, a = [], np.array(pts[0], float)
    for i in range(1, len(pts) - 1):
        p, q, z = (np.array(pts[j], float) for j in (i, i - 1, i + 1))
        d0, d1 = (p - q) / np.linalg.norm(p - q), (z - p) / np.linalg.norm(z - p)
        cr = d0[0] * d1[1] - d0[1] * d1[0]
        th, sg = math.acos(max(-1.0, min(1.0, float(d0 @ d1)))), 1.0 if cr > 0 else -1.0
        s0 = p - d0 * r * math.tan(th / 2)
        a0 = math.atan2(-sg * d0[0], sg * d0[1])
        c = s0 - r * np.array([math.cos(a0), math.sin(a0)])
        out += [_line(tuple(a), tuple(s0)), _arc(tuple(c), r, math.degrees(a0), math.degrees(a0 + sg * th))]
        a = p + d1 * r * math.tan(th / 2)
    return out + [_line(tuple(a), tuple(pts[-1]))]


# T173 (owner, on the target: "if a section is unwalkable then it doesn't have to look like one pitch. There needs to be a set
# of angled pitches that can be put together like a jigsaw to make more natural look terrain"): faces at other angles than
# the grid's two. Every join is an x face's or a y face's, as the runs', so they chain with anything and each other:
#   back_x4   an x face stepping 2 tiles back up-screen through a pitch square to the camera
#   fwd_x4    an x face swinging 1 tile forward          fwd_y4, back_y4   the same two for a y face (forward 2, back 1)
#   wide_out  a corner taken wide: x face, a broad pitch square to the camera, y face; wide_in the same for an inner corner
#   pitch_x4, pitch_y4   a run whose rock slopes out into a stepped buttress (`pitch`: tiles out at the foot, tall and low)
PITCH = {
    "back_x4": ([(-.5, .5), (.6, .5), (2.6, -1.5), (3.5, -1.5)], None),
    "fwd_x4": ([(-.5, .5), (.3, .5), (2.7, 1.5), (3.5, 1.5)], None),
    "fwd_y4": ([(.5, 3.5), (.5, 2.4), (2.5, .4), (2.5, -.5)], None),
    "back_y4": ([(.5, 3.5), (.5, 2.7), (-.5, .3), (-.5, -.5)], None),
    "wide_out": ([(-.5, .5), (.5, .5), (3.5, -2.5), (3.5, -3.5)], None),
    "wide_in": ([(.5, 3.5), (.5, 2.5), (3.5, -.5), (4.5, -.5)], None),
    "pitch_x4": ([(-.5, .5), (3.5, .5)], (1.7, 1.0)),
    "pitch_y4": ([(.5, 3.5), (.5, -.5)], (1.7, 1.0)),
}
for k_, (pts_, out_) in PITCH.items():
    CLIFFS[k_] = dict(path=_poly(pts_), **({"pitch": out_} if out_ else {}))
    JOINS[k_] = (pts_[0], pts_[-1])
# (owner: "natural waves in elevation": the step down's mirror and both along a y face, so a crest rises and falls as often as
# the ground behind it does)
STEPS = {"step_up": "x", "step_down_y": "y", "step_up_y": "y"}
for k_, ax_ in STEPS.items():
    pts_ = [(-.5, .5), (3.5, .5)] if ax_ == "x" else [(.5, 3.5), (.5, -.5)]
    CLIFFS[k_] = dict(path=[_line(*pts_)], drop=(1.0, 2.9) if "down" in k_ else (3.0, 1.1))
    JOINS[k_] = tuple(pts_)
ALL += list(PITCH) + ["tall_" + p for p in PITCH] + list(STEPS)
# T192: the rivers' falls and rapids (tools/falls.py), by name: tall_fall_x5, tall_fall_x3, rapids_x5, stream_a, stream_b (`--t192`)
import falls as FL  # noqa: E402
import mill as MILL                       # T180: the mill's weir
import palisade as PAL                    # T206: the town's wall
for k_, sp_ in FL.FALLS.items():
    CLIFFS[k_] = dict(path=[_line((-.5, .5), (sp_["n"] - .5, .5))], fall=sp_, **({"free": (False, True)} if sp_.get("free") else {}))
    JOINS[k_] = ((-.5, .5), (sp_["n"] - .5, .5))
BOULDERS.update({k_: dict(size=(v_["w"], 1, v_["size"][0]), at=(0.0, 0.0), stream=v_) for k_, v_ in FL.STREAM.items()})
T192 = ["tall_fall_x5", "tall_fall_x3", "rapids_x5", "rapids_end_x5"] + list(FL.STREAM)

# T100: the island's wooden stair and jetty (the owner over T100's draft: "a wooden stair going down to a sea level
# jetty on the side"), one piece with the tall shore face it stands against: tall_shore_jetty_y (not in ALL: rendered
# by name). The face is a y run of 8 (draft 2, owner: on the island's east face, not its south one); in front of it a
# flight in the houses' dark timber (WOOD_TEX, as T98's rampart; owner: "Dark, as now") on a trestle of posts in the
# sea: a landing flush with the lip at the left (the face's south end; s from wood[0], s the distance along the face
# from its left join less 0.5), down to the right along the face (the owner's rule for stairs, Gate 13b) to a plank
# jetty on piles at the water's level (s from wood[1], JETTY out from the face), where the boat comes in. Its treads,
# landing and deck are "deck": the rays make their cells 'p' (walkable even over water; world.gd place_rocks), so the
# footprint walks from the jetty to the lip.
CLIFFS["jetty_y"] = dict(path=[_line((.5, 7.5), (.5, -.5))], wood=(0.0, 5.7))
JOINS["jetty_y"] = ((0.5, 7.5), (0.5, -0.5))
# T107: the dungeons' mouths (the Warrens', the Hollow Deep's): a tall land face of 8 tiles standing in open land, both
# ends sloping down, a cave cut into it: inside a ragged arch (t from, t to, its height in m) the sheet runs back into
# the hill CAVE_DEEP and darkens to black; a dark earth floor under it. Its opening lies in front of frame tile 4 (the
# portal tile, one row down); rendered by name (`tall_cave`, not in ALL); gen_world.py places it at both mouths.
# T107c (owner, on T107b's draft 3: "the piece is out in the open and looks unnatural"): both ends joined, like a run of 8,
# so gen_world.py MOUTHS chains it with the tall land set either side: the mouth is a door in a long face.
CLIFFS["cave"] = dict(path=[_line((-.5, .5), (7.5, .5))], cave=(3.45, 5.55, 2.75))
JOINS["cave"] = ((-0.5, 0.5), (7.5, 0.5))
# T107c (owner: "If they block off the end of a run they need to be like a version of the wall not a floor tile"): the
# dungeons' wall kit's bones_x2/bones_y2, a run of 2 with a heap of bones piled against it in the same render (bone_wall,
# render_props3d.py bone_heap's bones, dirtied as T107b's draft 3): about BONE_H at the wall, spilling BONE_OUT onto the
# floor across the run's width. gen_dungeon.py lay_walls puts one on the end face of every dead end running up-screen.
CLIFFS["bones_x2"] = dict(path=[_line((-.5, .5), (1.5, .5))], bones=True)
CLIFFS["bones_y2"] = dict(path=[_line((.5, 1.5), (.5, -.5))], bones=True)
JOINS.update({"bones_x2": JOINS["run_x2"], "bones_y2": JOINS["run_y2"]})
DW_SET = DW_SET + ["bones_x2", "bones_y2"]
DW_NAMES = [("dwall_%s_%s" % (d, p)) for d in DWALL for p in DW_SET]
BONE_H = 1.7             # m: the heap's height at the wall's face (the wall's broken top shows over it)
BONE_OUT = 2.1           # m: how far it spills from the base line onto the floor (2 tiles)
BONE_BACK = 0.6          # m: how far its core runs back into the wall (hidden), so it meets the broken foot
CAVE_DEEP = 3.4          # m: how far the opening runs back into the hill
STAIR_IN, STAIR_W = 0.56, 0.95   # tiles: the flight's inner edge (against the face's rocks) and its width, from gy 0
DECK_Z = 0.55                    # m: the jetty's deck over the water (z 0)
JETTY = (1.45, 3.6)              # tiles: the jetty's width along the face and how far out it runs from the base line
RISE = 0.22                      # m: a step's rise (about 37 degrees down the face)
JETTY_LIFT = 1.35                # T109: the frame (posts, stringers, rails) as the boardwalk's; the treads, landing and deck
#                                  in the boardwalk's planks (owner, draft 2: "The texture of the boardwalk is different")


TREAD_LIFT = 2.6                 # T189: the flight lies in the cliff's own shade


def build_wood_stair(parts, rng, xa, xb):
    """T100: the landing, the flight and the jetty (see CLIFFS["jetty_y"]) in the face's own frame: s along it from
    screen-left to right (grid -y on a y face, from grid y 7.5 at s = -0.5), o out from it toward the camera (grid x;
    its base line at o 0.5)."""
    ex, ey, up = np.array([1.0, 1.0, 0.0]) / math.sqrt(2), np.array([1.0, -1.0, 0.0]) / math.sqrt(2), np.array([0, 0, 1.0])
    U = parts.unit
    Htop = H_M + WALK_Z                                               # draft 4: the landing level with the boardwalk
    W = lambda s, o, z: world(np.array(o, float), 7.0 - np.array(s, float), np.array(z, float), TILE_M)
    tone = rng.uniform(0.94, 1.04) * JETTY_LIFT
    tn = lambda: [1.7 * tone * rng.uniform(0.94, 1.06)] * 3 + [0.0]       # (T189: 1.7: its posts were black on black rock)
    g_in, g_out = STAIR_IN, STAIR_IN + STAIR_W                       # the flight's inner and outer edges (gy)
    g_mid = (g_in + g_out) / 2
    la0, la1 = xa - 1.04, xa + 0.48     # the landing (s): draft 5 (owner: "continuity in the way the stairs turn the corner
    # and meet the house"): as wide as the boardwalk (WALK_W), so on screen the boardwalk's deck runs straight into its
    # west side and its south rail into the landing's, which turns the corner into the flight's
    lb_in = 0.5 - 1.15                                                # it reaches back over the lip onto the top
    nst = max(4, round((Htop - DECK_Z) / RISE))
    rise = (Htop - DECK_Z) / nst
    go = (xb - la1) / (nst - 1)                                       # the last riser steps down onto the jetty
    T_ = 0.05                                                         # plank thickness (m)

    def planks(x0, x1, y0, y1, z, along_x, name, sag=0.01, nose=False, lift=1.0):
        """T109: a deck of planks of varied width and tone between x0..x1, y0..y1 (grid), sagging between their
        bearers, their ends ragged and worn, a check here and there; `nose`: the last one's front arris worn round."""
        L = (x1 - x0) if along_x else (y1 - y0)
        span = ((y1 - y0) if along_x else (x1 - x0)) * U
        cuts = [0.0]
        while cuts[-1] < span - 0.1:
            cuts.append(cuts[-1] + rng.uniform(0.16, 0.27))
        cuts[-1] = span
        a0 = (y0 if along_x else x0)
        for k, (ca, cb) in enumerate(zip(cuts[:-1], cuts[1:])):
            a, b = a0 + ca / U, a0 + cb / U
            cx, cy = ((x0 + x1) / 2, (a + b) / 2) if along_x else ((a + b) / 2, (y0 + y1) / 2)
            g = lift * tone / JETTY_LIFT * WALK_LIGHT * rng.uniform(0.75, 1.25) * (0.7 if rng.random() < 0.08 else 1.0)
            last = nose and k == len(cuts) - 2
            block(parts, rng, name, W(cx, cy, z + rng.uniform(-0.005, 0.005)), ex if along_x else ey, ey if along_x else ex,
                  up, -L * U / 2 + rng.uniform(0.0, 0.035), L * U / 2 - rng.uniform(0.0, 0.035),
                  -(cb - ca) / 2 + rng.uniform(0.003, 0.012), (cb - ca) / 2 - rng.uniform(0.003, 0.012), -T_, 0.0,
                  [g * 0.92, g * 0.96, g, 0.0], cls="deck", bulge={1: -0.004},
                  chamf=[0.008, 0.03, 0.008, 0.008] if last else 0.008, chip=0.03 if last else 0.012, rough=0.0015,
                  sag=sag * rng.uniform(0.6, 1.3), cracks=(1,) if rng.random() < 0.35 else (), ends=0.016, step=0.1,
                  chips_m=1.5)

    def post(gx, gy, z1, w=0.14, foot=-0.6, name="post", pile=False):
        hewn_post(parts, rng, W(gx, gy, 0.0), ex, z1, w * rng.uniform(0.85, 1.15), w * rng.uniform(0.85, 1.15), tn(),
                  foot=foot, name=name, wet=0.55, chamf=0.3 * w if pile else 0.025, cracks=(0,),
                  lean=np.array([rng.normal(0, 0.035), rng.normal(0, 0.035), 0.0]))
        if pile or rng.random() < 0.6:
            pile_weed(parts, rng, W(gx, gy, 0.0), w * (0.45 if pile else 0.5))

    def beam(p0, p1, r=0.05, name="beam", sag=0.0):
        pole(parts, rng, p0, p1, r, tn(), sides=7, sag=sag, name=name)

    def hew(name, c, ax, e1, e2, L, w, d, sag=0.0, lift=1.0):
        block(parts, rng, name, c, ax, e1, e2, -L / 2 + rng.uniform(-0.02, 0.02), L / 2 + rng.uniform(-0.02, 0.02),
              -w / 2, w / 2, -d / 2, d / 2, [c_ * lift for c_ in tn()[:3]] + [0.0], chamf=0.015, chip=0.02, rough=0.003, sag=sag, cracks=(0,),
              ends=0.02, step=0.1)
    # the landing: planks across the face on bearers, its back on the lip, two posts under its front
    planks(la0, la1, lb_in, g_out, Htop + 0.02, False, "landing")
    for gy in (lb_in + 0.15,):                        # (its back on short posts on the top)
        for gx in (la0 + 0.08, (la0 + la1) / 2, la1 - 0.08):
            hewn_post(parts, rng, W(gx, gy, H_M), ex, WALK_Z - 0.06, 0.14, 0.14, tn(), foot=-0.2, cracks=(0,))
    for gy in (lb_in + 0.15, g_out - 0.08):
        hew("bearer", W((la0 + la1) / 2, gy, Htop - 0.06), ex, ey, up, (la1 - la0) * U, 0.1, 0.14)
    for gx in (la0 + 0.08, la1 - 0.08):
        post(gx, g_out - 0.08, Htop - 0.06, w=0.16)
        beam(W(gx, g_out - 0.08, 0.6), W(gx, 0.5 + 0.25, Htop - 0.6), 0.045, "brace")
    # the flight: treads between two stringers, posts under the outer one, braces, a hand rail
    for k in range(1, nst):
        x0 = la1 + go * (k - 1)
        planks(x0 - 0.01, x0 + go + 0.02, g_in, g_out, Htop - rise * k + 0.01 + rng.uniform(-0.012, 0.012), False,
               "tread", sag=0.004, nose=True, lift=TREAD_LIFT)
        r3 = np.random.default_rng(1890 + k)                   # T189: a riser to each: open, the flight read as a black strip with thin lines
        g3 = TREAD_LIFT * 2.3 * tone / JETTY_LIFT * WALK_LIGHT * r3.uniform(0.8, 1.2)
        block(parts, r3, "riser", W(x0 + 0.02, (g_in + g_out) / 2, Htop - rise * (k - 0.5) - 0.02), ey, ex, up, -(g_out - g_in) * U / 2 + 0.02,
              (g_out - g_in) * U / 2 - 0.02, -0.014, 0.014, -rise / 2 + 0.01, rise / 2 - 0.012, [g3 * 0.92, g3 * 0.96, g3, 0.0], chamf=0.006,
              chip=0.01, rough=0.002, ends=0.01, step=0.1)
    dv = (ex * (xb - la1) * U - up * (Htop - DECK_Z)) / math.hypot((xb - la1) * U, Htop - DECK_Z)
    for gy in (g_in + 0.04, g_out - 0.04):
        hew("stringer", W((la1 + xb) / 2, gy, (Htop + DECK_Z) / 2 - 0.12), dv, ey, np.cross(ey, dv),
            math.hypot((xb - la1) * U, Htop - DECK_Z) + 0.3, 0.07, 0.26, lift=2.2)
    xs = list(np.arange(la1 + 0.9, xb - 0.2, 1.05))
    for x in xs:                                      # the trestle: a post under the outer stringer, one against the rock
        z = Htop - (Htop - DECK_Z) * (x - la1) / (xb - la1) - 0.25
        post(x, g_out - 0.04, z)
        post(x, g_in + 0.04, z, w=0.12)
        hew("ledger", W(x, g_mid, z - 0.08), ey, ex, up, STAIR_W * U + 0.1, 0.08, 0.14)
    for a, b in zip([la0 + 0.08] + xs, xs + [xb]):    # cross braces between the outer posts
        za = Htop - (Htop - DECK_Z) * max(0.0, a - la1) / (xb - la1) - 0.5
        zb = Htop - (Htop - DECK_Z) * (b - la1) / (xb - la1) - 0.5
        beam(W(a, g_out + 0.02, 0.4), W(b, g_out + 0.02, max(0.6, zb)), 0.04, "brace")
        if za > 1.6:
            beam(W(a, g_out + 0.02, za), W(b, g_out + 0.02, 0.5), 0.04, "brace")
    rail = [(la0 + 0.05, Htop), (la1, Htop)] + [(xb - 0.05, DECK_Z + rise)]
    for x in [la0 + 0.05, la1] + xs + [xb - 0.05]:   # hand rail posts on the outer side
        z = Htop if x <= la1 else Htop - (Htop - DECK_Z) * (x - la1) / (xb - la1)
        hewn_post(parts, rng, W(x, g_out + 0.03, z), ex, 0.98, 0.08, 0.08, tn(), foot=-0.1, name="railpost",
                  chamf=0.012, cracks=(0,))
    for (xa_, za), (xb_, zb) in zip(rail[:-1], rail[1:]):
        beam(W(xa_, g_out + 0.03, za + 0.95), W(xb_, g_out + 0.03, zb + 0.95), 0.035, "handrail", sag=0.015)
    beam(W(la0 + 0.05, g_out + 0.03, Htop + 0.95), W(la0 + 0.05, lb_in + 0.05, Htop + 0.95), 0.035, "handrail", sag=0.01)
    for o in (lb_in + 0.05, (lb_in + g_out) / 2):    # its south rail's posts, on to the boardwalk's
        hewn_post(parts, rng, W(la0 + 0.05, o, Htop), ex, 0.98, 0.08, 0.08, tn(), foot=-0.1, name="railpost",
                  chamf=0.012, cracks=(0,))
    # the jetty: planks across it on two bearers, piles down into the sea, the outer pair standing proud to moor to
    jx0, jx1 = xb, xb + JETTY[0]
    jy0, jy1 = 0.5 + 0.1, 0.5 + JETTY[1]
    planks(jx0, jx1, jy0, jy1, DECK_Z, True, "deck", sag=0.014)
    for gx in (jx0 + 0.1, jx1 - 0.1):
        hew("bearer", W(gx, (jy0 + jy1) / 2, DECK_Z - T_ - 0.08), ey, ex, up, (jy1 - jy0) * U, 0.12, 0.16, sag=0.012)
        for k, gy in enumerate(np.linspace(jy0 + 0.15, jy1 - 0.1, 4)):
            post(gx + rng.uniform(-0.02, 0.02), gy + rng.uniform(-0.03, 0.03), DECK_Z + (0.42 if k == 3 else -0.05),
                 w=0.17 * rng.uniform(0.9, 1.1), foot=-0.8, name="pile", pile=True)
    for k, gy in enumerate(np.linspace(jy0 + 0.15, jy1 - 0.1, 4)[1:]):
        beam(W(jx0 + 0.1, gy, 0.15), W(jx1 - 0.1, gy, DECK_Z - 0.2), 0.04, "brace")
    parts.wood = (la0, xb + JETTY[0])


# ------------------------------------------------------------------ T109: hewn timber and dressed stone, worn
# Gate 13c's art lead: the quay read as stacked boxes, the gates' posts and lintel and the platforms' sticks as bare
# cuboids, the boardwalk and the jetty as ruler-straight, even, near-black planks. block() sweeps a rectangle's section
# along a timber or a stone: its arrises chamfered and chipped, its faces uneven or pillowed, a check along a face, a
# sag, its ends worn back. The quay's stones, coping and treads, the gates, the platforms, the boardwalk and the jetty
# are made of it.
NRM4 = [np.array([1.0, 0.0]), np.array([0.0, 1.0]), np.array([-1.0, 0.0]), np.array([0.0, -1.0])]


def block(parts, rng, name, o, t, e1, e2, s0, s1, a0, a1, b0, b1, tint, mat="wood", cls=None, chamf=0.02, chip=0.015,
          rough=0.003, bulge=None, sag=0.0, cracks=(), ends=0.012, step=0.07, mixw=0.0, uvs=1.8, scale=None,
          chips_m=2.5):
    """T109: a block swept along t from s0 to s1 m past o, its section a0..a1 along e1 by b0..b1 along e2 (b0 and b1
    may be functions of f, 0..1 along it: a sloping top). Every arris chamfered about `chamf` (or a list, one a corner:
    0 +e1/-e2, 1 +e1/+e2, 2 -e1/+e2, 3 -e1/-e2) and chipped deeper in places (up to `chip`, `chips_m` chips a metre);
    its faces uneven by `rough` and pillowed or hollowed by `bulge` {side: m} (sides 0 +e1, 1 +e2, 2 -e1, 3 -e2);
    sagging `sag` m along -e2 at mid-length; a check (a dark groove) along each side in `cracks`; its ends worn back
    about `ends`; scale(f) -> (sa, sb) narrows the section (a post's point). tint: [r, g, b(, a)] or tint(V) -> (n, 4)."""
    t, e1, e2, o = (np.asarray(x, float) for x in (t, e1, e2, o))
    L = float(s1 - s0)
    if L < 0.01:
        return
    lo = b0 if callable(b0) else (lambda f: b0)
    hi = b1 if callable(b1) else (lambda f: b1)
    ee = min(ends, L / 5)
    n_in = max(2, int(math.ceil(L / step)) + 1)
    if ee > 1e-4:
        fs = [0.0, ee / L] + [f for f in np.linspace(0, 1, n_in) if ee / L + 1e-3 < f < 1 - ee / L - 1e-3] + [1 - ee / L, 1.0]
    else:
        fs = list(np.linspace(0, 1, n_in))
    ch = list(chamf) if isinstance(chamf, (list, tuple)) else [chamf] * 4
    cw = [(c * rng.uniform(0.75, 1.25), waves(rng, 1, 3, 0.15, 1.5, 0.3 * c)) for c in ch]
    chips = [[(rng.uniform(s0, s1), rng.uniform(0.02, 0.08), rng.uniform(0.3, 1.0) * chip)
              for _ in range(rng.poisson(chips_m * L))] for _ in range(4)]
    rw = [[waves(rng, 1, 2, 0.2, 1.2, rough) for _ in range(7)] for _ in range(4)]
    mids = [rng.uniform(0.35, 0.65) for _ in range(4)]
    crk = {}
    for k in cracks:
        fa = rng.uniform(0.0, 0.45)
        crk[k] = (fa, min(1.0, fa + rng.uniform(0.3, 0.7)), rng.uniform(0.006, 0.014))
    u0, v0 = rng.uniform(0, 1), rng.uniform(0, 1)
    V, UV, M, ctrs = [], [], [], []
    for i, f in enumerate(fs):
        s = s0 + f * L
        lb = float(lo(f))
        hb = max(float(hi(f)), lb + 0.01)
        C = [np.array(p, float) for p in ((a1, lb), (a1, hb), (a0, hb), (a0, lb))]
        lens = [hb - lb, a1 - a0, hb - lb, a1 - a0]
        cap = 0.42 * min(lens)
        cc, fresh = [], []
        for k in range(4):
            dch = max([d * max(0.0, 1 - ((s - sc) / w) ** 2) for sc, w, d in chips[k]] + [0.0])
            cc.append(float(np.clip(cw[k][0] + wsum(cw[k][1], s) + dch, 0.002, cap)))
            fresh.append(min(1.0, dch / max(chip, 1e-6)))
        ctr = np.array([(a0 + a1) / 2, (lb + hb) / 2])
        sa, sb = scale(f) if scale else (1.0, 1.0)
        endf = (i == 0 or i == len(fs) - 1) and ee > 1e-4
        dz = sag * 4 * f * (1 - f)
        ctrs.append(o + t * s + e1 * ctr[0] + e2 * (ctr[1] - dz))
        for k in range(4):
            A, B = C[k], C[(k + 1) % 4]
            d = (B - A) / lens[k]
            p0, p1 = A + d * cc[k], B - d * cc[(k + 1) % 4]
            span = max(1e-6, lens[k] - cc[k] - cc[(k + 1) % 4])
            dl = min(0.007, span * 0.1) / span
            for j, q in enumerate((0.0, 0.22, mids[k] - dl, mids[k], mids[k] + dl, 0.78, 1.0)):
                P = p0 + (p1 - p0) * q
                off, m = 0.0, 1.0
                if 0 < j < 6:
                    off += float(wsum(rw[k][j], s))
                    if bulge and k in bulge:
                        off += bulge[k] * math.sin(math.pi * f) * math.sin(math.pi * q)
                else:                                   # an arris: worn paler, a fresh chip paler still
                    m = 1.07 + 0.2 * fresh[k if j == 0 else (k + 1) % 4]
                if j == 3 and k in crk and crk[k][0] < f < crk[k][1]:
                    fa, fb, dep = crk[k]
                    off -= dep * math.sin(math.pi * (f - fa) / (fb - fa))
                    m = 0.35
                P = P + NRM4[k] * off
                P = ctr + (P - ctr) * np.array([sa, sb])
                if endf:                                # the worn end: its rim pulled in and rounded
                    dd = float(np.linalg.norm(ctr - P))
                    P = P + (ctr - P) * min(0.45, ee * rng.uniform(0.5, 1.5) / max(dd, 1e-6))
                    m *= 0.82
                V.append(o + t * s + e1 * P[0] + e2 * (P[1] - dz))
                UV.append((u0 + s / uvs, v0 + 0.07 * (k + q) / 4))
                M.append(m)
    R, ns = 28, len(fs)
    for i in (0, ns - 1):                               # the end caps: fans from the section's centre, end grain darker
        V.append(ctrs[i])
        UV.append((u0 + (s0 + fs[i] * L) / uvs, v0 + 0.035))
        M.append(0.7)
    F = [[i * R + j, i * R + (j + 1) % R, (i + 1) * R + (j + 1) % R, (i + 1) * R + j] for i in range(ns - 1) for j in range(R)]
    F += [[ns * R, (j + 1) % R, j] for j in range(R)]
    F += [[ns * R + 1, (ns - 1) * R + j, (ns - 1) * R + (j + 1) % R] for j in range(R)]
    if np.dot(np.cross(e1, e2), t) < 0:
        F = [f_[::-1] for f_ in F]
    V = np.array(V)
    if callable(tint):
        T = np.array(tint(V), float)
    else:
        T = np.tile((list(tint[:4]) + [0.0])[:4] if len(tint) >= 3 else [1, 1, 1, 0], (len(V), 1)).astype(float)
    T[:, :3] *= np.array(M)[:, None]
    parts.add(name, V, F, mat, uv=np.array(UV), tint=T, mixw=np.full(len(V), mixw), cls=cls)


def damp_foot(tint, z0, reach=0.4, bleach=0.0):
    """A timber's colour: damp and darker for `reach` m over the ground at z0 (as stake()); `bleach`: silvered by the
    sun and the salt toward its top (T109)."""
    def col(V):
        z = V[:, 2] - z0
        T = np.tile(np.array(list(tint[:3]) + [0.0], float), (len(V), 1))
        T[:, :3] *= (0.62 + 0.38 * smooth((z - 0.05) / reach))[:, None]
        if bleach:
            k = (bleach * smooth((z - 0.7) / 1.4))[:, None]
            T[:, :3] = T[:, :3] * (1 - k) + T[:, :3].mean(1, keepdims=True) * np.array([1.25, 1.3, 1.38]) * k
        return T
    return col


def wet_pile(tint, rng, top=0.55):
    """A pile's colour in the sea (the water at z 0): wet and dark up to about `top`, weed-green at the waterline,
    pale barnacles scattered between (T109: "the piles wet and weedy at the water")."""
    ws = waves(rng, 2, 4, 0.15, 0.8, 0.06)

    def col(V):
        z = V[:, 2] - wsum(ws, V[:, 0], V[:, 1])
        T = np.tile(np.array(list(tint[:3]) + [0.0], float), (len(V), 1))
        wet = 1 - smooth((z - top) / 0.18)
        weed = 1 - smooth((z - 0.2) / 0.12)
        T[:, :3] *= (1 - 0.45 * wet)[:, None]
        T[:, :3] = T[:, :3] * (1 - weed[:, None]) + np.array([0.06, 0.065, 0.03]) * weed[:, None]
        barn = (rng.random(len(V)) < 0.22) & (z > 0.18) & (z < top - 0.05)
        T[barn, :3] = np.array([0.36, 0.35, 0.31]) * rng.uniform(0.7, 1.1, (int(barn.sum()), 1))
        T[:, 3] = 0.85 * wet
        return T
    return col


def hewn_post(parts, rng, p, ta, h, w, d, tint, foot=-0.3, point=0.0, lean=None, cracks=(0, 1), name="post",
              cls="body", chamf=0.025, wet=None, ends=0.02, bleach=0.0):
    """T109: an upright hewn post from `foot` to h m over p (world, on the ground), its faces across ta, chamfered,
    chipped and checked; a blunt, worn point over its last `point` m; `lean`: its top's offset (world, m); damp at the
    foot, or (wet: the top of the wet band) wet, weedy and barnacled in the sea."""
    up = np.array([0, 0, 1.0])
    ta = np.asarray(ta, float) / np.linalg.norm(ta)
    top = p + up * h + (np.zeros(3) if lean is None else np.asarray(lean, float))
    bot = p + up * foot
    Lp = float(np.linalg.norm(top - bot))
    ax = (top - bot) / Lp
    e1 = ta - ax * np.dot(ta, ax)
    e1 /= np.linalg.norm(e1)
    e2 = np.cross(ax, e1)
    sc = None
    if point > 0:
        fp = 1 - point / Lp
        sc = lambda f: (1.0, 1.0) if f < fp else (max(0.12, 1 - 0.88 * (f - fp) / (1 - fp)),) * 2
    col = wet_pile(tint, rng, wet) if wet is not None else damp_foot(tint, p[2], bleach=bleach)
    block(parts, rng, name, bot, ax, e1, e2, 0.0, Lp, -w / 2, w / 2, -d / 2, d / 2, col, cls=cls, chamf=chamf, chip=0.02,
          rough=0.004, cracks=cracks, ends=0.008 if point > 0 else ends, scale=sc, step=0.09)


def lashing(parts, rng, p, ax, r, turns=4, rope=0.009):
    """T109: rope wound `turns` times round a pole of radius r at p (world), along its axis ax."""
    ax = np.asarray(ax, float) / np.linalg.norm(ax)
    e1 = np.cross(ax, np.array([0, 0, 1.0]))
    e1 = e1 / np.linalg.norm(e1) if np.linalg.norm(e1) > 1e-6 else np.array([1.0, 0, 0])
    e2 = np.cross(ax, e1)
    col = np.array([0.16, 0.13, 0.085]) * rng.uniform(0.8, 1.1)
    a, b = np.meshgrid(np.linspace(0, 2 * math.pi, 14), np.linspace(0, 2 * math.pi, 5), indexing="ij")
    for k in range(turns):
        c = p + ax * (k - (turns - 1) / 2) * rope * 2.1
        tl = rng.normal(0, 0.12)
        Rr = r + rope
        V = (c + (Rr + rope * np.cos(b))[..., None] * (np.cos(a)[..., None] * e1 + np.sin(a)[..., None] * (e2 + ax * tl))
             + (rope * np.sin(b))[..., None] * ax)
        parts.add("lashing", V.reshape(-1, 3), grid_faces(14, 5), "plant",
                  tint=np.tile(list(col * rng.uniform(0.85, 1.1)) + [0.0], (70, 1)))


def pile_weed(parts, rng, p, r, top=0.34):
    """T109: weed hanging round a pile at the waterline (the sea at z 0): dark, tapering blades lying down its sides."""
    V, F, C = [], [], []
    for k in range(int(rng.integers(9, 16))):
        a = rng.uniform(0, 2 * math.pi)
        rd = np.array([math.cos(a), math.sin(a), 0.0])
        sd = np.array([-rd[1], rd[0], 0.0])
        z0 = rng.uniform(0.12, top)
        ln = rng.uniform(0.12, 0.3)
        w = rng.uniform(0.012, 0.025)
        base = p + rd * (r + 0.004) + np.array([0, 0, z0])
        tip = p + rd * (r + rng.uniform(0.02, 0.07)) + sd * rng.normal(0, 0.03) + np.array([0, 0, max(0.0, z0 - ln)])
        mid = (base + tip) / 2 + rd * 0.015
        i = len(V)
        V += [base - sd * w, base + sd * w, mid + sd * w * 0.7, mid - sd * w * 0.7, tip]
        F += [[i, i + 1, i + 2, i + 3], [i + 3, i + 2, i + 4]]
        g = np.array([0.07, 0.075, 0.03]) * rng.uniform(0.7, 1.3)
        C += [list(g * 0.8) + [0.0]] * 2 + [list(g) + [0.0]] * 2 + [list(g * 1.2) + [0.0]]
    parts.add("pileweed", np.array(V), F, "plant", tint=np.array(C))


def joint_weed(parts, A, D, X, ln, w, col):
    """T109: moss or weed in a joint: a strip from A (world, just in front of the face) along D for ln m, w m wide
    across X, its edge broken by the moss material's noise."""
    nl, nx = max(3, int(ln / 0.03) + 1), 5
    L_, Xx = np.meshgrid(np.linspace(0, ln, nl), np.linspace(-w / 2, w / 2, nx), indexing="ij")
    V = A + D * L_[..., None] + X * Xx[..., None]
    al = (1 - np.abs(Xx) / (w / 2)) * np.minimum(1.0, np.minimum(L_, ln - L_) / max(0.02, ln * 0.2) + 0.15)
    T = np.concatenate([np.tile(col, (nl, nx, 1)), np.clip(al, 0, 1)[..., None]], -1)
    parts.add("moss", V.reshape(-1, 3), grid_faces(nl, nx), "moss", tint=T.reshape(-1, 4))


# ------------------------------------------------------------------ T97: the quay wall
# Dressed granite in courses under long coping stones, iron rings and bollards, a wet foot with weed and barnacles;
# built with the kit's camera, sun, passes, rays and joins. Plan coordinates here are screen units in the piece's frame:
# u = x - y across the screen, v = x + y down it (one unit is TILE_M along world X, or along -Y). The frame's cell (0, 0)
# is on the quay's last walkable row (v 0). A front runs straight across the screen: its coping's front edge stands
# at plan v 2.5, and the wall being QUAY_H (64 px, 2 v) high, it shows at v 0.5, where the map's cobbles end; the cells
# under the face are v 1 and 2, the water begins below v 2.5. A side (the basin's east side along the causeway) runs
# down the screen with its face to screen-left at plan u 1: seen edge on, its coping and its wet foot.
QUAY_H = 64 / (88 / 1.83)        # 1.33 m: the lip lands one tile up in x and y, on the grid
QUAY_TEX = "granite_tile"        # Poly Haven, CC0: grey granite; one slab's middle (no joints) is the stones' texture
COPE_D, COPE_T, COPE_OVER = 0.62, 0.26, 0.05        # coping depth, thickness, overhang (m)
COURSES = [0.0, 0.37, 0.72, QUAY_H - COPE_T]        # course bottoms and the face's top under the coping (m)
QPERIOD = 4                      # u (or v) units: the bond repeats every 4, so every join meets the same stones
BOND = [[0.45, 1.75, 2.95], [1.1, 2.35, 3.55], [0.15, 1.4, 2.6]]   # joints in each course, within one period
COPE_JOINTS = [0.0, 1.25, 2.1, 3.3]   # T109: stones of varied length (the period still 4)
QFRONT_V = 2.5                   # plan v of the front's face
QSIDE_U = 1.0                    # plan u of a side's face
BATTER = 0.34                    # T189: a side's face leans back this much (m) from foot to top, as harbour walls do: seen dead edge on it was
#                                  a strip of coping with no wall under it; leaning, its courses show about 20 px
QUAY = {
    "quay_run4": dict(front=(-1, 7)),
    "quay_steps": dict(front=(-1, 7), stair=(0.6, 4.6)),          # the flight along the face, top at the left
    "quay_turn": dict(front=(-3, 1), side=(QFRONT_V, 5)),          # the front turns down the basin's side
    "quay_side2": dict(side=(1, 5)), "quay_side4": dict(side=(1, 9)),
    "quay_end_l": dict(front=(-0.5, 1), wing=(-4.0, -0.5)),       # the front's west end: the corner, and a face
    #                       along x (toward +y, to the sea) back to the beach, where the sand rises to the coping
    "quay_end_r": dict(side=(1, 5), fall=True),                    # the side's end: the causeway goes down to the sea
}
JOINS.update({
    "quay_run4": ((0, 1), (4, -3)), "quay_steps": ((0, 1), (4, -3)),
    "quay_turn": ((-1, 2), (3, 2)), "quay_side2": ((1, 0), (3, 2)), "quay_side4": ((1, 0), (5, 4)),
    "quay_end_l": (None, (1, 0)), "quay_end_r": ((1, 0), None),
})
QUAY_ALL = list(QUAY)


def _uv(u, v, z=0.0):
    """Plan (screen units) and height -> Blender world."""
    return np.array([TILE_M * u, -TILE_M * v, z])


def qstone(parts, o, t, n, s0, s1, z0, z1, depth, rng, tint, cls="body", chamfer=0.045, out=0.0, z1b=None, rough=0.035,
           zlo=None, ztop=None, hollow=0.0, ends=0.015, chip=0.05, cracks=()):
    """A dressed stone: its face on the plane through o (world) with outward normal n, from s0 to s1 metres along t,
    z0 to z1 (z1b: the top at s1 when it slopes; zlo, ztop: its bottom and top as functions of f, 0..1 along it),
    `depth` back from the face. T109 (block()): its arrises chamfered and chipped, its face pitched and pillowed by
    `rough`, its top dished by `hollow` (a tread), its ends worn; mottled, lichened, damp in a ragged band (qtint)."""
    e = out + rng.uniform(-0.01, 0.016)
    hi = ztop if ztop is not None else ((lambda f: z1 + (z1b - z1) * f) if z1b is not None else z1)
    lo = zlo if zlo is not None else z0
    ws = waves(rng, 3, 5, 0.12, 0.7, 1.0)
    lich = rng.random() < (0.8 if cls == "top" else 0.45)

    def col(V):
        T = qtint(parts, V, tint)
        g = wsum(ws, V[:, 0], V[:, 1], V[:, 2])
        T[:, :3] *= (1 + 0.07 * g)[:, None]                              # mottled
        if cls == "top":                                                 # damp patches on the coping and treads
            T[:, :3] *= (1 - 0.18 * smooth((g - 0.3) / 0.8))[:, None]
        if lich:
            lc = 0.6 * smooth((-g - 0.8) / 0.5) * (V[:, 2] > 0.55)
            T[:, :3] = T[:, :3] * (1 - lc[:, None]) + np.array([0.74, 0.71, 0.53]) * lc[:, None]
        return T
    bl = {0: rough}
    if hollow:
        bl[1] = hollow
    block(parts, rng, "stone", o, t, n, np.array([0, 0, 1.0]), s0, s1, -depth, e, lo, hi, col, mat="stone", cls=cls,
          chamf=chamfer, chip=chip, rough=0.004, bulge=bl, ends=ends, step=0.06, mixw=rng.uniform(0, 1), chips_m=3.0,
          cracks=cracks)


def qtint(parts, V, tint):
    """T109: a quay stone's colour at its vertices: dark and wet at the foot under a damp band whose top wanders
    (parts.damp), greener in the band, weed-brown at the waterline (alpha: wetness)."""
    x, y, z = V[:, 0], V[:, 1], V[:, 2]
    top = 0.52 + wsum(parts.damp, x, y)
    wet = 1 - smooth((z - top) / 0.2)
    weed = 1 - smooth((z - 0.1 - 0.6 * wsum(parts.damp, y, x)) / 0.14)
    c = np.tile(np.array(tint[:3], float), (len(V), 1)) * (1 - 0.46 * wet)[:, None]
    c *= 1 + (wet * (1 - weed))[:, None] * (np.array([0.96, 1.02, 0.92]) - 1)
    c = c * (1 - weed)[:, None] + c * np.array([0.5, 0.46, 0.24]) * weed[:, None]
    return np.concatenate([c, np.maximum(tint[3], 0.9 * wet)[:, None]], 1)


def stone_tint(rng):
    g = rng.uniform(0.56, 0.88)                  # owner, T97 draft: darker and warmer, to sit with the cobbles (T109:
    #                                              a little lifted: the art lead found it near black in the game)
    w = rng.uniform(-0.03, 0.1)                  # a warm (pinkish, iron-stained) or cool cast
    return [g * 1.06 * (1 + w), g * 0.97 * (1 + w * 0.4), g * 0.84 * (1 - w * 0.6), 0.0]


def lay_face(parts, rng, o, t, n, s_a, s_b, origin, unit, h=None, zbase=0.0):
    """Courses of stones on a face from s_a to s_b metres along t; joints from BOND counted from `origin` (m along t),
    `unit` metres per plan unit. A stone belongs to the piece holding its left end, so it may run past s_b (into the
    next piece's gap) but never starts before s_a. h(s): the top where the wall comes down (free ends)."""
    period = QPERIOD * unit
    for ci in range(len(COURSES) - 1):
        z0, z1 = COURSES[ci], COURSES[ci + 1]
        js = sorted(origin + period * k + unit * b for k in range(-4, 12) for b in BOND[ci % len(BOND)])
        for a2, b2 in zip(js[:-1], js[1:]):
            if b2 <= s_a + 1e-6 or a2 >= s_b - 1e-6:
                continue
            if a2 < s_a - 1e-6:            # starts in the left neighbour: its stone, unless this is a corner or an end
                if not parts.free_l:
                    continue
                a2 = s_a
            if parts.cut_r:
                b2 = min(b2, s_b)
            if b2 - a2 < 0.05:
                continue
            ztop = None
            if h is not None:                  # T109: the stones' tops slope down with the coping (no voxel steps);
                if float(h((a2 + b2) / 2)) - COPE_T <= z0 + 0.05:      # which stones stand is T97's rule (the footprint)
                    continue
                ztop = (lambda f, a2=a2, b2=b2, z0=z0, z1=z1: zbase + min(z1, float(h(a2 + (b2 - a2) * f)) - COPE_T))
            cut = [a2, b2]
            if b2 - a2 > 0.75 and rng.random() < 0.4:        # T109: some stones split in two of unequal length
                cut = [a2, a2 + (b2 - a2) * rng.uniform(0.3, 0.7), b2]
            for c0, c1 in zip(cut[:-1], cut[1:]):
                l0, l1 = rng.uniform(0.0, 0.02, 2)                 # each stone's bed and top a little tilted, so no
                h0, h1 = rng.uniform(-0.03, 0.022, 2)              # course runs dead straight (art lead, draft 1)
                zl = (lambda f, l0=l0, l1=l1, z0=z0: z0 + zbase + l0 + (l1 - l0) * f)
                if ztop is None:
                    zt_ = (lambda f, h0=h0, h1=h1, z1=z1: z1 + zbase + h0 + (h1 - h0) * f)
                else:
                    zt_ = (lambda f, c0=c0, c1=c1, a2=a2, b2=b2: ztop((c0 + (c1 - c0) * f - a2) / (b2 - a2)))
                qstone(parts, o, t, n, c0, c1, z0, z1, 0.45, rng, stone_tint(rng), zlo=zl, ztop=zt_,
                       cracks=(0,) if rng.random() < 0.15 else ())
            if ci < 2 and a2 > s_a + 0.02 and rng.random() < (0.6 if ci == 0 else 0.4):     # weed in the lower joints
                up = np.array([0, 0, 1.0])
                ln = (z1 - z0) * rng.uniform(0.5, 1.0)
                joint_weed(parts, o + t * a2 + n * 0.018 + up * (z0 + zbase), up, t, ln, rng.uniform(0.05, 0.09),
                           [0.26, 0.27, 0.14] if ci == 0 else [0.29, 0.31, 0.17])
            if ci == 1 and rng.random() < 0.35:                               # and along a bed joint
                ln = (b2 - a2) * rng.uniform(0.3, 0.8)
                joint_weed(parts, o + t * (a2 + rng.uniform(0, b2 - a2 - ln)) + n * 0.018 + np.array([0, 0, z0 + zbase]),
                           t, np.array([0, 0, 1.0]), ln, rng.uniform(0.04, 0.07), [0.27, 0.28, 0.15])


def lay_coping(parts, rng, o, t, n, s_a, s_b, origin, unit, h=None):
    """T109: coping stones of varied length (COPE_JOINTS), each set a little high or low and tilted, open joints with
    moss down the front and a tuft on top here and there; following h where the wall comes down."""
    js = sorted(origin + QPERIOD * unit * k + unit * b for k in range(-4, 12) for b in COPE_JOINTS)
    cuts = [s_a] + [j for j in js if s_a + 0.2 < j < s_b - 0.2] + [s_b]
    hh = h if h is not None else (lambda x_: QUAY_H)
    up = np.array([0, 0, 1.0])
    for a, b in zip(cuts[:-1], cuts[1:]):
        if max(float(hh(a)), float(hh(b))) < 0.12:
            continue
        tn = stone_tint(rng)
        tn[:3] = [c * 1.06 for c in tn[:3]]
        g0 = rng.uniform(0.004, 0.012) if a > s_a + 1e-6 else 0.0
        g1 = rng.uniform(0.004, 0.012) if b < s_b - 1e-6 else 0.0
        d0, d1 = rng.uniform(-0.03, 0.015), rng.uniform(-0.03, 0.015)
        top = (lambda f, a=a, b=b, d0=d0, d1=d1: max(0.02, float(hh(a + (b - a) * f)) + d0 + (d1 - d0) * f))
        bot = (lambda f, top=top: max(0.0, top(f) - COPE_T))
        qstone(parts, o, t, n, a + g0, b - g1, None, None, COPE_D, rng, tn, cls="top", chamfer=0.04, out=COPE_OVER,
               zlo=bot, ztop=top, rough=0.01, ends=0.025, chip=0.085, cracks=(1,) if rng.random() < 0.3 else ())
        if float(hh((a + b) / 2)) > 0.5 and rng.random() < 0.35:       # moss over the lip, on the top and down the front
            x0_ = rng.uniform(a, max(a, b - 0.3))
            ln = rng.uniform(0.2, min(0.8, b - x0_ + 0.01))
            wm = rng.uniform(0.1, 0.22)
            zt0 = top((x0_ - a) / (b - a))
            joint_weed(parts, o + t * x0_ + n * (COPE_OVER - wm / 2) + up * (zt0 + 0.006), t, n, ln, wm, [0.27, 0.29, 0.16])
            dr = rng.uniform(0.06, 0.18)
            joint_weed(parts, o + t * (x0_ + ln / 2) + n * (COPE_OVER + 0.014) + up * (zt0 - dr), up, t, dr,
                       ln * rng.uniform(0.4, 0.8), [0.25, 0.27, 0.15])
        if b < s_b - 1e-6 and float(hh(b)) > 0.5:
            if rng.random() < 0.45:
                ln = rng.uniform(0.12, COPE_T + 0.1)
                joint_weed(parts, o + t * b + n * (COPE_OVER + 0.02) + up * (float(hh(b)) - ln + 0.01), up, t, ln,
                           rng.uniform(0.04, 0.07), [0.27, 0.29, 0.16])
            if rng.random() < 0.35:
                bank_tufts(parts, rng, [o + t * b + n * rng.uniform(-COPE_D + 0.12, -0.05) + up * float(hh(b))])


def wet_band(parts, rng, o, t, n, s_a, s_b):
    """Weed at the waterline and barnacles above it: a ragged see-through skin just in front of the face."""
    ns, nz = max(8, int((s_b - s_a) / 0.025)), 26
    S, Z = np.meshgrid(np.linspace(s_a, s_b, ns), np.linspace(0.0, 0.62, nz), indexing="ij")
    weed_top = 0.13 + wsum(waves(rng, 1, 10, 0.05, 0.5, 0.06), S) + rng.normal(0, 0.025, S.shape)
    weed = (Z < weed_top).astype(float) * np.clip(1.4 - Z / np.maximum(weed_top, 0.05) * 0.5, 0, 1)
    spk = rng.random(S.shape)
    barn = ((Z > weed_top - 0.05) & (Z < 0.34 + wsum(waves(rng, 1, 6, 0.1, 0.8, 0.06), S)) & (spk > 0.86)).astype(float)
    barn *= 0.5 * (1 - smooth((Z - 0.18) / 0.18) * 0.8)
    col = np.where(weed[..., None] > 0, np.array([0.07, 0.07, 0.03]), np.array([0.42, 0.41, 0.37]))
    alpha = np.clip(np.maximum(weed * 0.92, barn), 0, 1)
    V = o + t * S[..., None] + n * 0.012 + np.array([0, 0, 1.0]) * Z[..., None]
    parts.add("wetband", V.reshape(-1, 3), grid_faces(ns, nz), "foam", None,
              np.concatenate([col, alpha[..., None]], -1).reshape(-1, 4))


def wet_foot(parts, rng, o, t, n, s_a, s_b):
    """Rounded rubble at the foot, half in the water, weedy."""
    for k in range(int((s_b - s_a) * 3)):
        s = rng.uniform(s_a, s_b)
        w = o + t * s + n * rng.uniform(0.02, 0.22)
        u, v = w[0] / TILE_M, -w[1] / TILE_M
        rock_lump(parts, rng, "foot", np.array([(u + v) / 2, (v - u) / 2]), rng.uniform(0.07, 0.16), (1, 0.8, 0.45),
                  shore=True, cls=None)
        parts.list[-1][5][:, :3] *= np.array([0.42, 0.4, 0.26])


def ring(parts, rng, o, t, n, s, z):
    """An iron mooring ring hanging on its staple, against the face, and its rust streak."""
    R, r = 0.085, 0.014
    a, b = np.meshgrid(np.linspace(0, 2 * math.pi, 18), np.linspace(0, 2 * math.pi, 7), indexing="ij")
    up = np.array([0, 0, 1.0])
    tilt = 0.35                                           # it hangs leaning out from the wall a little
    ax = up * math.cos(tilt) + n * math.sin(tilt)
    c = o + t * s + n * 0.03 + up * (z - R)
    V = (c + (R + r * np.cos(b))[..., None] * (np.cos(a)[..., None] * t + np.sin(a)[..., None] * ax)
         + (r * np.sin(b))[..., None] * np.cross(t, ax))
    parts.add("ring", V.reshape(-1, 3), grid_faces(18, 7), "plant", tint=np.tile([0.07, 0.05, 0.04, 0.0], (18 * 7, 1)))
    S, Z = np.meshgrid(np.linspace(s - 0.05, s + 0.05, 6), np.linspace(z - 0.55, z - 2 * R, 10), indexing="ij")
    al = (1 - np.abs(S - s) / 0.05) * smooth((Z - (z - 0.55)) / 0.4) * 0.55
    V = o + t * S[..., None] + n * 0.013 + up * Z[..., None]
    parts.add("rust", V.reshape(-1, 3), grid_faces(6, 10), "foam", None,
              np.concatenate([np.tile([0.2, 0.09, 0.03], (60, 1)), al.reshape(-1, 1)], -1))


def bollard(parts, rng, p):
    """A squat cast-iron bollard standing on the coping."""
    prof = [(0.0, 0.13), (0.06, 0.12), (0.32, 0.095), (0.4, 0.12), (0.46, 0.13), (0.5, 0.09), (0.52, 0.0)]
    na = 14
    V = []
    for z, r in prof:
        for k in range(na):
            a = 2 * math.pi * k / na
            V.append(p + np.array([r * math.cos(a), r * math.sin(a), QUAY_H + z]))
    F = [[i * na + k, i * na + (k + 1) % na, (i + 1) * na + (k + 1) % na, (i + 1) * na + k]
         for i in range(len(prof) - 1) for k in range(na)]
    g = rng.uniform(0.8, 1.2)
    parts.add("bollard", np.array(V), F, "plant", tint=np.tile([0.05 * g, 0.05 * g, 0.055 * g, 0.0], (len(V), 1)))


def quay_stair(parts, rng, o, t, n, s_a, s_b):
    """A flight along the face, against it: a landing flush with the quay at the left, then down to the right to its
    last tread above the water; its outer side a stepped wall of the same stone. T109: the treads vary a little in
    going and rise, their nosings worn round and falling away, their tops dished where feet go."""
    W = 1.0                                               # how far it stands out from the face (m)
    land, nst = 0.55, 6
    rise = (QUAY_H - 0.2) / nst
    gos = rng.uniform(0.92, 1.08, nst)
    gos *= (s_b - s_a - land) / gos.sum()
    edges = [s_a, s_a + land] + list(s_a + land + np.cumsum(gos))
    zts = [QUAY_H - rise * k + (rng.uniform(-0.025, 0.02) if 0 < k < nst else 0.0) for k in range(nst + 1)]
    hstep = lambda x_: zts[min(nst, max(0, int(np.searchsorted(edges, x_, side="right")) - 1))] - 0.12 + COPE_T
    fl, cr = parts.free_l, parts.cut_r                    # T109: its outer side coursed like the wall, under the treads
    parts.free_l, parts.cut_r = True, True
    for k in range(nst + 1):
        qstone(parts, o + n * (W - 0.12), t, n, edges[k], edges[k + 1], 0.0, zts[k] - 0.12, W - 0.15, rng,
               stone_tint(rng), cls="body", out=0.0, chamfer=0.01, rough=0.0)
    lay_face(parts, rng, o + n * W, t, n, s_a, s_b, s_a, TILE_M, h=hstep)
    parts.free_l, parts.cut_r = fl, cr
    for k in range(nst + 1):
        a, b = edges[k], edges[k + 1]
        zt = zts[k]
        tn2 = stone_tint(rng)
        tn2[:3] = [c * 1.08 for c in tn2[:3]]
        nose = rng.uniform(0.035, 0.065) if k < nst else 0.0
        tilt = rng.uniform(-0.012, 0.012)
        qstone(parts, o + n * (W + 0.04), t, n, a - 0.01, b + 0.04, zt - 0.12, zt, W - 0.03, rng, tn2, cls="tread",
               chamfer=0.05, ztop=(lambda f, zt=zt, nose=nose, tilt=tilt: zt + tilt * f - nose * f ** 2), hollow=-0.022,
               ends=0.055, chip=0.07, rough=0.012, cracks=(1,) if rng.random() < 0.4 else ())
    wet_band(parts, rng, o + n * (W + 0.01), t, n, s_a, s_b)


def low_stones(parts, rng, spots, tint=(0.42, 0.4, 0.27), dressed=False):
    """T189: loose stones where the quay's masonry gives out, weedy and half in the water: [(u, v, r, z)] in plan units, r and z in metres.
    The bigger ones are the wall's own blocks, broken and tumbled (all round lumps, they were a heap of pebbles)."""
    for u, v, r, z in spots:
        if dressed or (r > 0.13 and rng.random() < 0.8):
            ya, a1, a2 = rng.uniform(0, 2 * math.pi), rng.uniform(-0.45, 0.45), rng.uniform(-0.5, 0.5)
            t = np.array([math.cos(ya) * math.cos(a1), math.sin(ya) * math.cos(a1), math.sin(a1)])
            e1 = np.array([-math.sin(ya), math.cos(ya), 0.0])
            e2 = np.cross(t, e1)
            e1, e2 = e1 * math.cos(a2) + e2 * math.sin(a2), e2 * math.cos(a2) - e1 * math.sin(a2)
            L, a, b = r * rng.uniform(2.0, 3.0), r * rng.uniform(1.3, 1.9), r * rng.uniform(0.85, 1.3)
            if dressed:                                  # (a coping stone come down whole: squared, lying nearly flat)
                L, a, b = r * 2.5, r * 1.9, r * 1.05
            tn = np.array(stone_tint(rng), float)
            tn[:3] *= rng.uniform(1.35, 1.7)             # (the heap darker than the wall it fell from read as another stone)
            o = world(np.array((u + v) / 2), np.array((v - u) / 2), np.array(0.0), parts.tile_m) + np.array([0, 0, z + b * 0.3])
            block(parts, rng, "foot", o, t, e1, e2, -L / 2, L / 2, -a / 2, a / 2, -b / 2, b / 2, lambda V: qtint(parts, V, tn), mat="stone",
                  cls=None, chamf=0.035, chip=0.08, rough=0.012, bulge={0: 0.02, 1: 0.02}, ends=0.06, step=0.06, chips_m=4.0)
            V = parts.list[-1][1]
            V[:, 2] = np.maximum(V[:, 2], 0.0)
            continue
        rock_lump(parts, rng, "foot", np.array([(u + v) / 2, (v - u) / 2]), r, (1, 0.85, 0.62), shore=True, cls=None)
        V = parts.list[-1][1]
        V[:, 2] += z
        k = rng.uniform(0.85, 1.25)
        dry = smooth((V[:, 2] - 0.18) / 0.3)[:, None]
        parts.list[-1][5][:, :3] *= (np.array(tint) * (1 - dry) + np.array([0.66, 0.63, 0.55]) * dry) * k


def landing_stage(parts, rng, ua, ub, va, vb):
    """T189: the flight's foot: big worn slabs just above the water, where the boatman stands (the map's cobbles showed there, afloat),
    on stones that go down into it."""
    v = va
    for row, dv in enumerate((0.95, vb - va - 0.95)):
        us = [ua + rng.uniform(-0.12, 0.1) + 0.25 * row]
        while us[-1] < ub - 0.5:
            us.append(us[-1] + rng.uniform(0.75, 1.25))
        for a, b in zip(us[:-1], us[1:]):
            tn = stone_tint(rng)
            tn[:3] = [c * 1.15 for c in tn[:3]]
            top, tilt, w = 0.21 - 0.04 * row + rng.uniform(-0.015, 0.015), rng.uniform(-0.02, 0.02), rng.uniform(-0.1, 0.1)
            qstone(parts, _uv(0, v + dv + w), np.array([1.0, 0, 0]), np.array([0, -1.0, 0]), a * TILE_M + 0.012, b * TILE_M - 0.012, -0.12, top,
                   dv * TILE_M + w * TILE_M - 0.015, rng, tn, cls="tread", chamfer=0.06, ztop=(lambda f, top=top, tilt=tilt: top + tilt * (f - 0.5)),
                   hollow=-0.018, ends=0.07, chip=0.09, rough=0.02, cracks=(1,) if rng.random() < 0.4 else ())
        v += dv
    edge = [(rng.uniform(ua - 0.1, ub + 0.35), vb + rng.uniform(-0.05, 0.22), rng.uniform(0.07, 0.17), rng.uniform(-0.05, 0.0)) for _ in range(11)]
    edge += [(ub + rng.uniform(-0.05, 0.35), rng.uniform(va, vb), rng.uniform(0.08, 0.18), -0.02) for _ in range(5)]
    low_stones(parts, rng, edge)


def build_quay(pid, spec, seed):
    parts = Parts(TILE_M)
    rng = np.random.default_rng(seed)
    parts.damp = waves(np.random.default_rng(seed + 97), 2, 6, 0.25, 2.2, 0.08)    # T109: the damp band's ragged top
    unit = TILE_M
    parts.free_l, parts.cut_r = False, False
    Ps, Ns, free = [], [], (pid == "quay_end_l", pid == "quay_end_r")
    if "front" in spec:
        ua, ub = spec["front"]
        o = _uv(0, QFRONT_V)
        t, n = np.array([1.0, 0, 0]), np.array([0, -1.0, 0])
        parts.free_l = "wing" in spec                       # the corner: stones start at it
        parts.cut_r = "side" in spec                        # the turn: stones stop at the side's face
        sa, sb = ua * unit, ub * unit
        origin = {"quay_turn": -3, "quay_end_l": 1}.get(pid, -1) * unit     # a join: the bond's period starts there
        lay_face(parts, rng, o, t, n, sa, sb, origin, unit)
        lay_coping(parts, rng, o, t, n, sa, sb + (COPE_D - COPE_OVER if "side" in spec else 0), origin, unit)
        if "stair" in spec:
            quay_stair(parts, rng, o, t, n, spec["stair"][0] * unit, spec["stair"][1] * unit)
            wet_band(parts, rng, o, t, n, sa, spec["stair"][0] * unit)
            wet_band(parts, rng, o, t, n, spec["stair"][1] * unit, sb)
            wet_foot(parts, rng, o, t, n, spec["stair"][1] * unit + 1.1, sb)
            landing_stage(parts, np.random.default_rng(seed + 189), 2.7, 5.35, 3.72, 5.25)
        else:
            wet_band(parts, rng, o, t, n, sa, sb)
            wet_foot(parts, rng, o, t, n, sa, sb)
        span = sb - sa
        if "side" not in spec and "wing" not in spec:
            for k in range(max(1, int(span / 2.6))):          # rings in the second course, a bollard on some runs
                s = sa + span * (k + rng.uniform(0.3, 0.7)) / max(1, int(span / 2.6))
                if "stair" in spec and spec["stair"][0] * unit - 0.3 < s < spec["stair"][1] * unit + 0.3:
                    s = sa + 0.6
                ring(parts, rng, o, t, n, s, COURSES[2] + 0.12)
            if rng.random() < 0.6 or "stair" in spec:
                s = sa + rng.uniform(0.25, 0.75) * span
                if "stair" in spec:
                    s = spec["stair"][0] * unit - 0.45
                bollard(parts, rng, o + t * s - n * (COPE_D * 0.5 - COPE_OVER))
        uu = np.linspace(ua, ub, 40)
        Ps += [np.stack([(uu + QFRONT_V) / 2, (QFRONT_V - uu) / 2], 1)]
        Ns += [np.tile([math.sqrt(0.5), math.sqrt(0.5)], (40, 1))]
    if "wing" in spec:                                      # end_l: along x toward the beach, the sand rising to the top
        wa, wb = spec["wing"]                               # in u along the wing (it runs (1, 1)/2 per unit of u...)
        corner = _uv(-0.5, QFRONT_V)
        t = np.array([1.0, -1.0, 0]) / math.sqrt(2)         # grid +x: screen down-right
        n = np.array([-1.0, -1.0, 0]) / math.sqrt(2)        # grid +y: toward the sea
        L = 3.5 * TILE_M * math.sqrt(2)                     # 3.5 tiles from the corner back to the beach
        o = corner - t * L
        h = lambda s: QUAY_H * smooth((s - 0.2) / 1.7)
        parts.free_l, parts.cut_r = True, True
        lay_face(parts, rng, o, t, n, 0.0, L, L, unit, h=h)
        lay_coping(parts, rng, o, t, n, 0.25, L, L, unit, h=h)
        wet_band(parts, rng, o, t, n, 1.0, L)
        wet_foot(parts, rng, o, t, n, 0.8, L)
        r2, st = np.random.default_rng(seed + 189), []      # T189: its last stones tipped into the sea over a black gap: the wall
        for _ in range(26):                                  # runs out in a spill of its own rubble, biggest against it
            s_, off = r2.uniform(-0.55, 1.75), r2.uniform(-0.62, 0.3)
            w_ = o + t * s_ + n * off
            st.append((w_[0] / TILE_M, -w_[1] / TILE_M, r2.uniform(0.1, 0.27) * (1.15 - 0.3 * abs(s_ - 0.7)),
                       max(0.0, float(h(s_)) - 0.42) * r2.uniform(0.2, 0.75) if off < 0.1 else 0.0))
        low_stones(parts, r2, st)
        gs = np.linspace(-2.5, 1.0, 30)
        Ps.insert(0, np.stack([gs, np.full(30, 1.5)], 1))
        Ns.insert(0, np.tile([0.0, 1.0], (30, 1)))
    if "side" in spec:
        va, vb = spec["side"]
        o = _uv(QSIDE_U, 0)
        t, n = np.array([0, -1.0, 0]), np.array([-1.0, 0, 0])
        first = len(parts.list)
        h = (lambda s: QUAY_H * (1 - smooth((s - (va + 0.4) * unit) / ((vb - va - 0.4) * unit)))) if spec.get("fall") else None
        parts.free_l, parts.cut_r = "front" in spec, False
        lay_face(parts, rng, o, t, n, va * unit, vb * unit, (vb if "front" in spec else va) * unit, unit, h=h)
        lay_coping(parts, rng, o, t, n, va * unit + (COPE_OVER if "front" in spec else 0), vb * unit,
                   (vb if "front" in spec else va) * unit, unit, h=h)
        wet_band(parts, rng, o, t, n, va * unit, vb * unit)
        wet_foot(parts, rng, o, t, n, va * unit, vb * unit)
        if not spec.get("fall") and "front" not in spec and rng.random() < 0.7:
            ring(parts, rng, o, t, n, rng.uniform(va + 0.8, vb - 0.8) * unit, COURSES[2] + 0.12)
        for e in parts.list[first:]:                         # T189: the batter
            e[1][:, 0] -= BATTER * np.clip(1 - e[1][:, 2] / QUAY_H, 0, 1)
        if spec.get("fall"):                                 # T189: and its end, sawn off square in the water, gives out in fallen stone
            r2, st = np.random.default_rng(seed + 189), []
            for _ in range(40):
                f = r2.uniform(0, 1) ** 0.8
                v_ = va + 1.3 + f * (vb - va - 0.3)
                u_ = QSIDE_U + 0.32 + r2.normal(0, 0.42 + 0.2 * f)
                on = abs(u_ - QSIDE_U - 0.4) < 0.45
                st.append((u_, v_, r2.uniform(0.12, 0.34) * (1.1 - 0.45 * f), max(0.0, float(h(v_ * unit)) - 0.25) * (0.9 if on else 0.15)))
            low_stones(parts, r2, st)
            low_stones(parts, r2, [(QSIDE_U + du_, va + dv_, r_, z_) for du_, dv_, r_, z_ in
                                   ((0.42, 1.55, 0.36, 0.5), (0.7, 2.05, 0.33, 0.26), (0.2, 2.3, 0.35, 0.2), (0.55, 2.8, 0.3, 0.05))], dressed=True)
        vv = np.linspace(va, vb, 40)
        Ps += [np.stack([(QSIDE_U + vv) / 2, (vv - QSIDE_U) / 2], 1)]
        Ns += [np.tile([-math.sqrt(0.5), math.sqrt(0.5)], (40, 1))]
    parts.base = (np.concatenate(Ps), np.concatenate(Ns), free)
    parts.quay = True
    return parts


def granite_image():
    """The middle of one slab of QUAY_TEX (between its joints), saved once into the cache: the stones' texture."""
    from polyhaven import photo, CACHE
    path = os.path.join(CACHE, "%s_stone.png" % QUAY_TEX)
    if not os.path.exists(path):
        im = np.asarray(photo(QUAY_TEX).convert("RGB"), dtype=np.float32)
        g = im.mean(2)
        box = []
        for prof in (g.mean(0), g.mean(1)):           # the joints are the darkest lines (one ~every 200 px): the first
            p = np.convolve(prof, np.ones(5) / 5, "same")      # slab between two of them
            lows = [i for i in range(60, len(p) - 60) if p[i] == p[i - 60:i + 61].min()]
            box.append((lows[0] + 14, lows[0] + 160))
        (x0, x1), (y0, y1) = box
        c = im[y0:y1, x0:x1]
        c = np.clip((c - c.mean((0, 1))) * 1.8 + c.mean((0, 1)), 0, 255)
        Image.fromarray(c.astype(np.uint8)).save(path)
        print("granite crop", x0, x1, y0, y1)
    return path


# ------------------------------------------------------------------ T98: the rampart
# Split oak stakes on a low earth bank, lashed to two rails, round the town and the farm north of it (T98 round 2: the
# houses' dark timber, every stake alike, a gate of the same stakes and rails); built with the kit's camera, sun, passes,
# joins and variants. A rampart is a line, not a face: each piece is a polyline through its tiles' centres (frame grid,
# tile (0, 0) the frame's), its stakes PER_TILE to a tile so pieces meet without a seam, the bank a ridge along it whose
# noise fades out at the joins. From this camera a run along x shows its +y face and one along y its +x face; the bank
# and stakes are alike on both sides, so one set serves every wall (the north and west walls show the town side, the
# east wall the outside): the rails, the gates' leaves and the lantern are on the face seen. The footprint is the tiles
# the line crosses ('#' solid) and a gate's opening ('o': walkable, sorted as the piece), not found by rays.
RAMP_H = 1.8                     # m: the stakes' points over the bank they stand on (86 px)
BANK_H, BANK_W, SKIRT = 0.6, 0.95, 0.4    # the rampart (T98 round 3: "the wall on a small rampart"): an earth bank,
                                          # its height, half-width at its foot, the grass fading out past it (m)
DITCH_W, DITCH_D = 1.15, 0.3     # the dry ditch on the outside (round 4: "if there is a dyke it needs to be on the
                                 # outside"), from the bank's foot out: its width and depth (m); the bank is its spoil.
                                 # Round 5 (owner: "Why does the base of the palisade look jagged?"): shallower, its floor
                                 # hardly darker than the grass, the skirt wider and its edge smooth, so the stakes' shadow
                                 # and the picture's edge meet the map's ground without a ragged black band
GATE_H = 3.0                     # m: a gate post's point (squared, taller than the stakes); the lintel under it
PLATFORM = 2.55                  # m: a corner's watch platform's floor (T98 round 3: "a rudimentary tower or just a
                                 # viewing platform. Doesnt need to be tall"), a man's chest over the stakes' points
PER_TILE = 6                     # stakes per tile
RAILS = (0.62, 1.34)             # the two rails' heights (m)
WOOD_TEX = "weathered_brown_planks"     # Poly Haven, CC0: the houses' dark timber (render_buildings.py timber_dark)
# ditch: per segment, the side the ditch is on: -1 behind (away from the camera: the north and west walls' outside),
# +1 the face seen (the east wall's outside, toward the camera: its own pieces, "rampart_e...")
RAMPART = {
    "rampart_x2": dict(line=[(-0.5, 0), (1.5, 0)], ditch=-1),
    "rampart_x4": dict(line=[(-0.5, 0), (3.5, 0)], ditch=-1),
    "rampart_y2": dict(line=[(0, 1.5), (0, -0.5)], ditch=-1),
    "rampart_y4": dict(line=[(0, 3.5), (0, -0.5)], ditch=-1),
    "rampart_corner_in": dict(line=[(0, 1.5), (0, 0), (1.5, 0)], ditch=-1),   # the north-west corner, seen from inside
    "rampart_corner_out": dict(line=[(-0.5, 0), (1, 0), (1, 0.5)], ditch=[-1, 1]),   # the north-east: down the east side
    "rampart_end": dict(line=[(0, 1.5), (0, -0.5)], free=True, ditch=-1),     # a y run whose +y end stops (at the shore)
    "rampart_gate_x": dict(line=[(-0.5, 0), (6.5, 0)], gate=(2, 5), ditch=-1),   # the opening between the posts (tiles)
    "rampart_gate_y": dict(line=[(0, 6.5), (0, -0.5)], gate=(2, 5), ditch=-1),
    "rampart_ey2": dict(line=[(0, 1.5), (0, -0.5)], ditch=1),                 # the east wall: its ditch toward the camera
    "rampart_ey4": dict(line=[(0, 3.5), (0, -0.5)], ditch=1),
    "rampart_end_e": dict(line=[(0, 1.5), (0, -0.5)], free=True, ditch=1),
    "rampart_gate_ey": dict(line=[(0, 6.5), (0, -0.5)], gate=(2, 5), ditch=1),
}
JOINS.update({k: (None if v.get("free") else v["line"][0], None if k == "rampart_corner_out" else v["line"][-1])
              for k, v in RAMPART.items()})
RAMPART_DOWN = (1, 0.5)          # rampart_corner_out's second join (frame tiles): the east wall's top
# T100 draft 3 (owner: "Boardwalk is needed to continue passage from top of stairs to front door"): a boardwalk of the
# same timber on posts, a polyline through its tiles' centres like a rampart piece; every tile it crosses 'p'. Draft 4
# (owner: "Straight to the door", "Raise it on posts", "Wider, lighter planks"): one straight run along the tower's front,
# raised WALK_Z on posts with a hand rail on its open side, its planks worn lighter than the frame; the stair's landing
# raised to the same height, so they meet level.
# Draft 6 (owner: "it stops to short of the step. It should probably wrap around the entire island. If it overlaps the
# stairs going up then maybe just three sides"; chosen: hugging the tower): round the tower's south, west and north
# sides like a veranda, past its door; the rail on the side away from `around` (the tower's centre, frame tiles).
# In two pieces (owner, after the full render: "The step is over the handrail"): the south side, in front of the tower,
# and the west and north sides behind it, so no slice holds both and each sorts on its own side of the tower.
WALKS = {"boardwalk_lh": dict(line=[(3.3, 0.28), (-3.28, 0.28), (-3.28, -0.48)], free=True, around=(0.5, -3.5)),
         "boardwalk_lh_w": dict(line=[(-3.28, -0.48), (-3.28, -7.28), (3.5, -7.28)], free=True, around=(0.5, -3.5))}
#                                 the island: from the stair's landing round the tower (town.py ROCK_ONE)
WALK_W, WALK_Z = 1.6, 0.45       # m: its width and its deck's top over the ground
WALK_LIGHT = 3.3                 # its planks' tone over the frame's (worn by feet; T109: lighter, silvered: the art lead)
JOINS.update({k: (None, None) for k in WALKS})
RAMPART_ALL = list(RAMPART)
# T105: the fields' hedges, rendered like the rampart (a piece is a polyline through its tiles' centres, frame grid): CC0
# shrubs from the plant library (searsia_lucida, its larger variants) stood close along the line on a low earth bank,
# squashed across it to a hedge's width; its height wanders, with thin places and dead patches (the leaves browned and
# sparse, bare twigs showing), the lowest third darker (the shade inside a hedge); nettles, tufts, ferns and stones at
# its foot. Runs along x and y (2, 3, 4 tiles, VARIANTS each), free ends (the free end first in the line), one-tile
# corners (an arm's half tile each way, so no slice holds two arms far apart), and a gap where a path crosses (one
# tile of hedge, two open 'o', one of hedge). Footprint: the tiles the line crosses '#', the gap's 'o'.
HEDGE_H = (1.25, 1.6)            # m: a shrub's height (a hedge about chest high on a man)
HEDGE_W = 1.0                    # m: its width across the line (the shrubs squashed to it)
HEDGE_BANK = (0.22, 0.5, 0.18)   # m: the bank's height, half-width at its foot, and the grass fading out past it
HEDGE_SHRUBS = ["plant_searsia_lucida_a", "plant_searsia_lucida_b", "plant_searsia_lucida_c", "plant_searsia_lucida_d",
                "plant_searsia_lucida_e"]
HEDGE_FOOT = ["plant_wild_rooibos_bush_a", "plant_wild_rooibos_bush_b", "plant_fern_02_b", "plant_fern_02_c"]
HEDGE_PER_TILE = 4               # shrubs a tile along the line
HEDGE_DEAD = 0.42                # the dead patches' share of a hedge's length (where its slow wave runs low)
HEDGE_LEAF = (0.47, 0.9, 0.78)   # the leaves' hue shift (0.5 none: toward olive), saturation and value (art lead, draft 1:
                                 # "lavender", "frosted": matte now, no metallic or sheen from the model's packed map)
HEDGE_DEAD_TINT = (0.5, 0.36, 0.2)      # a dead shrub's leaves: their grey times this brown
HEDGE_TONE = (0.72, 0.5)         # the bank's grass: its tone, and how dark at the hedge's foot (damp, shaded)
HEDGE = {
    "hedge_x2": dict(line=[(-0.5, 0), (1.5, 0)]), "hedge_x3": dict(line=[(-0.5, 0), (2.5, 0)]),
    "hedge_x4": dict(line=[(-0.5, 0), (3.5, 0)]),
    "hedge_y2": dict(line=[(0, 1.5), (0, -0.5)]), "hedge_y3": dict(line=[(0, 2.5), (0, -0.5)]),
    "hedge_y4": dict(line=[(0, 3.5), (0, -0.5)]),
    "hedge_end_w": dict(line=[(-0.15, 0), (1.5, 0)], free=True),      # an x run's west end
    "hedge_end_n": dict(line=[(0, -0.15), (0, 1.5)], free=True),      # a y run's north end
    "hedge_end_s": dict(line=[(0, 1.15), (0, -0.5)], free=True),      # a y run's south end
    "hedge_corner_ne": dict(line=[(-0.5, 0), (0, 0), (0, 0.5)]),      # >   (the arms: west and south)
    "hedge_corner_se": dict(line=[(-0.5, 0), (0, 0), (0, -0.5)]),     # V   (west and north)
    "hedge_corner_sw": dict(line=[(0.5, 0), (0, 0), (0, -0.5)]),      # <   (east and north)
    "hedge_corner_nw": dict(line=[(0, 0.5), (0, 0), (0.5, 0)]),       # /\  (south and east)
    "hedge_gap_y": dict(line=[(0, 3.5), (0, -0.5)], gate=(1, 3)),     # a y run of 4: its middle two open (a path)
}
JOINS.update({"hedge_end_w": (None, (1.5, 0)), "hedge_end_n": ((0, 1.5), None), "hedge_end_s": (None, (0, -0.5)),
              "hedge_corner_ne": ((-0.5, 0), (0, 0.5)), "hedge_corner_se": ((-0.5, 0), (0, -0.5)),
              "hedge_corner_sw": ((0, -0.5), (0.5, 0)), "hedge_corner_nw": ((0, 0.5), (0.5, 0))})
JOINS.update({k: (v["line"][0], v["line"][-1]) for k, v in HEDGE.items() if k not in JOINS})
HEDGE_ALL = list(HEDGE)


def hedge_cells(pid):
    """The piece's footprint by tile without rendering it ({(gx, gy): '#' or 'o'}): town.py lays the draft with it."""
    return ramp_cells(HEDGE[pid])


def build_hedge(pid, spec, seed):
    parts = Parts(TILE_M)
    rng = np.random.default_rng(seed)
    W, cum, at = ramp_geom(spec)
    L, LT = cum[-1], TILE_M * math.sqrt(2)
    up = np.array([0, 0, 1.0])
    free = bool(spec.get("free"))
    height = build_bank(parts, rng, dict(spec, ditch=0, bank=HEDGE_BANK[:2], skirt=HEDGE_BANK[2], tone=HEDGE_TONE), W, cum, at, ("free" if free else "join", "join"))
    op = spec.get("gate")
    cut = (op[0] * LT, op[1] * LT) if op else None
    corners = list(cum[1:-1])
    # the slow wave along the line: where it runs low, a dead patch; a second, quicker one makes the top wander. Both
    # are read at the line's own distance from its join, so a dead patch can carry on into the next piece only by chance
    ph = rng.uniform(0, 2 * math.pi, 4)
    lam = rng.uniform(2.2, 3.6)
    slow = lambda s: 0.6 * math.sin(2 * math.pi * s / lam + ph[0]) + 0.4 * math.sin(2 * math.pi * s / (lam * 0.47) + ph[1])
    quick = lambda s: math.sin(2 * math.pi * s / 0.9 + ph[2]) * 0.5 + math.sin(2 * math.pi * s / 0.53 + ph[3]) * 0.5
    dead_at = np.quantile([slow(s) for s in np.linspace(0, L, 64)], HEDGE_DEAD) if rng.random() < 0.85 else -9

    def ground(q):
        return float(height(np.array([q[0]]), np.array([q[1]]))[0][0])

    def taper(s):                  # lower toward a free end and into a gap
        f = 1.0
        if free:
            f *= 0.45 + 0.55 * smooth((s - 0.05) / 0.9)
        if cut:
            f *= 0.4 + 0.6 * max(smooth((cut[0] - s) / 0.6), smooth((s - cut[1]) / 0.6))
        return f
    parts.hedge, bounds = [], []
    n = int(round(L / (LT / HEDGE_PER_TILE)))
    stops = [((k + 0.5) * L / n) for k in range(n)] + corners
    for s in stops:
        if cut and cut[0] - 0.12 < s < cut[1] + 0.12:
            continue
        if free and s < 0.12:
            continue
        for extra in range(2 if rng.random() < 0.35 else 1):
            ss = float(np.clip(s + rng.normal(0, 0.06), 0.02, L - 0.02))
            p, t, nn = at(ss)
            q = p + nn * rng.normal(0, 0.07)
            dead = slow(ss) < dead_at
            if dead and rng.random() < 0.3:                   # a hole: the twigs alone
                hole = True
            else:
                hole = False
            hgt = rng.uniform(*HEDGE_H) * (0.86 + 0.14 * quick(ss)) * taper(ss) * (0.78 if dead else 1.0) * (0.8 if extra else 1.0)
            var = HEDGE_SHRUBS[int(rng.integers(3))]          # the body: the larger, fuller shrubs
            if dead and rng.random() < 0.5:                   # thin places: a smaller shrub
                var = HEDGE_SHRUBS[int(rng.integers(2, len(HEDGE_SHRUBS)))]
            dx, dy, dz = PDIMS[var]
            sc = hgt / dz
            k = min(1.0, HEDGE_W / (max(dx, dy) * sc)) * rng.uniform(0.85, 1.1)      # squashed across the line
            yaw_line = math.atan2(t[1], t[0])
            if not hole:
                parts.hedge.append((var, q, ground(q) - 0.06, hgt, yaw_line, k, rng.uniform(0, 2 * math.pi), dead))
            r = max(dx, dy) * sc / 2
            for e in (-r, r):
                for z in (0.0, hgt + 0.1):
                    bounds.append(q + t * e + up * z)
                    bounds.append(q + nn * e + up * z)
            if dead:                                          # bare twigs through the browned leaves
                for _ in range(int(rng.integers(4, 8))):
                    b = q + t * rng.normal(0, 0.2) + nn * rng.normal(0, 0.12)
                    b[2] = ground(b) - 0.05
                    tip = b + t * rng.normal(0, 0.25) + nn * rng.normal(0, 0.18) + up * hgt * rng.uniform(0.75, 1.1)
                    mid = b + (tip - b) * rng.uniform(0.35, 0.6) + t * rng.normal(0, 0.1) + nn * rng.normal(0, 0.08)
                    r = rng.uniform(0.008, 0.016)          # crooked, not reeds (the art lead, draft 2)
                    pole(parts, rng, b, mid, r, [0.11, 0.095, 0.08], sides=4, name="twig")
                    pole(parts, rng, mid, tip + (tip - mid) * 0.02, r * 0.7, [0.11, 0.095, 0.08], sides=4, name="twig")
    # its foot: tufts, nettles, a fern or a low bush now and then, a few stones
    spots = []
    for _ in range(int(L / 0.08)):
        s = rng.uniform(0, L)
        if cut and cut[0] - 0.05 < s < cut[1] + 0.05:
            continue
        p, t, nn = at(s)
        q = p + nn * rng.choice([-1, 1]) * rng.uniform(0.3, HEDGE_BANK[1] + 0.15)
        q[2] = ground(q)
        spots.append(q)
    bank_tufts(parts, rng, spots)
    for _ in range(int(L / LT * 2.4) + 1):
        s = rng.uniform(0.1, L - 0.1)
        if cut and cut[0] - 0.3 < s < cut[1] + 0.3:
            continue
        p, t, nn = at(s)
        nettles(parts, rng, p + nn * rng.choice([-1, 1]) * rng.uniform(0.35, 0.7), int(rng.integers(3, 8)))
    LV, LF, LC = [], [], []                            # leaf litter on the damp soil under it
    for _ in range(int(L / LT * 260)):
        s = rng.uniform(0, L)
        if cut and cut[0] < s < cut[1]:
            continue
        p, t, nn = at(s)
        q = p + nn * rng.normal(0, 0.22)
        q[2] = ground(q) + 0.008
        a = rng.uniform(0, math.pi)
        u, v = np.array([math.cos(a), math.sin(a), 0.0]) * 0.03, np.array([-math.sin(a), math.cos(a), 0.0]) * 0.018
        i = len(LV)
        LV += [q - u, q + v, q + u, q - v]
        LF.append([i, i + 1, i + 2, i + 3])
        c = np.array([0.2, 0.14, 0.08]) * rng.uniform(0.5, 1.2) if rng.random() < 0.8 else np.array([0.12, 0.13, 0.07])
        LC += [list(c) + [0.0]] * 4
    parts.add("litter", np.array(LV), LF, "plant", tint=np.array(LC))
    for _ in range(int(L / LT * 0.7) + 1):
        s = rng.uniform(0.1, L - 0.1)
        if cut and cut[0] - 0.2 < s < cut[1] + 0.2:
            continue
        p, t, nn = at(s)
        q = p + nn * rng.choice([-1, 1]) * rng.uniform(0.4, 0.7)
        var = HEDGE_FOOT[int(rng.integers(len(HEDGE_FOOT)))]
        hgt = rng.uniform(0.3, 0.55)
        parts.hedge.append((var, q, ground(q) - 0.03, hgt, 0.0, 1.0, rng.uniform(0, 2 * math.pi), False))
    for _ in range(int(L / LT * 1.6) + 1):
        s = rng.uniform(0.1, L - 0.1)
        p, t, nn = at(s)
        q = p + nn * rng.choice([-1, 1]) * rng.uniform(0.3, 0.75)
        gxy = ((q[0] / TILE_M - q[1] / TILE_M) / 2, (-q[0] / TILE_M - q[1] / TILE_M) / 2)
        rock_lump(parts, rng, "stone", np.array(gxy), rng.uniform(0.06, 0.13), (1, 0.85, 0.55))
    parts.hedge_bounds = np.array(bounds)
    parts.ramp_cells = ramp_cells(spec)
    return parts


def make_hedge(parts):
    """Stands the hedge's library plants in the scene, each squashed across the line (k) and marked dead or not (an
    object attribute read by hedge_leaves)."""
    import bpy
    from mathutils import Matrix
    blend, _ = lib_path("plants")
    with bpy.data.libraries.load(blend, link=False) as (src, dst):
        dst.objects = [n for n in src.objects if n.startswith("plant_")]
    lib = {}
    for o in dst.objects:
        lib.setdefault(o.name.split("__")[0], []).append(o)
    for i, (var, q, z0, hgt, yaw_line, k, yaw, dead) in enumerate(parts.hedge):
        s = hgt / PDIMS[var][2]
        M = (Matrix.Translation((float(q[0]), float(q[1]), z0)) @ Matrix.Rotation(yaw_line, 4, "Z")
             @ Matrix.Diagonal((s, s * k, s, 1.0)) @ Matrix.Rotation(yaw, 4, "Z"))
        for j, so in enumerate(lib[var]):
            ob = bpy.data.objects.new("plant%d_%d" % (i, j), so.data)
            ob.matrix_world = M
            ob["dead"] = 1.0 if dead else 0.0
            bpy.context.scene.collection.objects.link(ob)
    hedge_leaves()


def hedge_leaves():
    """The library plants' own materials: leaves matte and toward olive (HEDGE_LEAF), a dead plant's browned and paler, and everything
    darker in the lowest third (the shade inside a hedge), by the world height."""
    import bpy
    mats = {m for o in bpy.data.objects if o.name.startswith("plant") for m in o.data.materials if m and m.use_nodes}
    for m in mats:
        nt = m.node_tree
        bsdf = next((nd for nd in nt.nodes if nd.type == "BSDF_PRINCIPLED"), None)
        if bsdf is None:
            continue
        inp = bsdf.inputs["Base Color"]
        if inp.is_linked:
            src = inp.links[0].from_socket
        else:
            rgb = nt.nodes.new("ShaderNodeRGB")
            rgb.outputs[0].default_value = inp.default_value
            src = rgb.outputs[0]
        for name, v in (("Metallic", 0.0), ("Roughness", 0.85), ("Specular IOR Level", 0.25)):    # matte (draft 1)
            for ln in list(bsdf.inputs[name].links):
                nt.links.remove(ln)
            bsdf.inputs[name].default_value = v
        live = nt.nodes.new("ShaderNodeHueSaturation")
        live.inputs["Hue"].default_value, live.inputs["Saturation"].default_value, live.inputs["Value"].default_value = HEDGE_LEAF
        nt.links.new(src, live.inputs["Color"])
        grey = nt.nodes.new("ShaderNodeHueSaturation")
        grey.inputs["Saturation"].default_value, grey.inputs["Value"].default_value = 0.0, 1.5
        nt.links.new(src, grey.inputs["Color"])
        dead = nt.nodes.new("ShaderNodeMix")
        dead.data_type, dead.blend_type = "RGBA", "MULTIPLY"
        sock(dead.inputs, "Factor_Float").default_value = 1.0
        nt.links.new(grey.outputs["Color"], sock(dead.inputs, "A_Color"))
        sock(dead.inputs, "B_Color").default_value = list(HEDGE_DEAD_TINT) + [1.0]
        da = nt.nodes.new("ShaderNodeAttribute")
        da.attribute_type, da.attribute_name = "OBJECT", "dead"
        mix = nt.nodes.new("ShaderNodeMix")
        mix.data_type = "RGBA"
        nt.links.new(da.outputs["Fac"], sock(mix.inputs, "Factor_Float"))
        nt.links.new(live.outputs["Color"], sock(mix.inputs, "A_Color"))
        nt.links.new(sock(dead.outputs, "Result_Color"), sock(mix.inputs, "B_Color"))
        geo = nt.nodes.new("ShaderNodeNewGeometry")
        sep = nt.nodes.new("ShaderNodeSeparateXYZ")
        nt.links.new(geo.outputs["Position"], sep.inputs["Vector"])
        mr = nt.nodes.new("ShaderNodeMapRange")
        mr.interpolation_type = "SMOOTHSTEP"
        mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = 0.05, HEDGE_H[0] / 3 + 0.1
        mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = 0.32, 1.0
        nt.links.new(sep.outputs["Z"], mr.inputs["Value"])
        mul = nt.nodes.new("ShaderNodeMix")
        mul.data_type, mul.blend_type = "RGBA", "MULTIPLY"
        sock(mul.inputs, "Factor_Float").default_value = 1.0
        nt.links.new(sock(mix.outputs, "Result_Color"), sock(mul.inputs, "A_Color"))
        nt.links.new(mr.outputs["Result"], sock(mul.inputs, "B_Color"))
        nt.links.new(sock(mul.outputs, "Result_Color"), inp)


def wood_image():
    """The houses' dark timber: WOOD_TEX tinted by its own AO and levelled as render_buildings.py's timber_dark (T85),
    not greyed (owner, T98 round 1: the wood to match the houses), saved once into the cache."""
    from polyhaven import CACHE
    path = os.path.join(CACHE, "rampart_timber_dark.png")
    if not os.path.exists(path):
        from render_buildings import lit_photo
        lit_photo(WOOD_TEX, 0.09).convert("RGB").save(path)
    return path


def ramp_geom(spec):
    """The line in world metres: corner points (n,3), cumulative length at each, and P(s) -> point, t, n (n: the
    horizontal normal toward the camera, the face seen)."""
    G = np.array(spec["line"], float)
    W = world(G[:, 0], G[:, 1], np.zeros(len(G)), TILE_M)
    cum = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(W, axis=0), axis=1))])

    def at(s):
        i = int(np.clip(np.searchsorted(cum, s, side="right") - 1, 0, len(W) - 2))
        t = (W[i + 1] - W[i]) / (cum[i + 1] - cum[i])
        n = np.array([-t[1], t[0], 0.0])
        n = n if n[1] < 0 else -n
        return W[i] + t * (s - cum[i]), t, n
    return W, cum, at


def ramp_cells(spec):
    """{(gx, gy): '#' or 'o'}: the tiles the line crosses; an opening's tiles 'o'."""
    G = np.array(spec["line"], float)
    op = spec.get("gate")
    cells, along = {}, 0.0
    for a, b in zip(G[:-1], G[1:]):
        L = float(np.abs(b - a).sum())
        for k in range(int(round(L / 0.05))):
            f = (k + 0.5) * 0.05
            p = a + (b - a) * f / L
            c = (int(math.floor(p[0] + 0.5)), int(math.floor(p[1] + 0.5)))
            v = "o" if op and op[0] < along + f < op[1] else "#"
            cells[c] = "#" if cells.get(c) == "#" else v
        along += L
    return cells


def wbox(parts, name, c, ax, ay, az, size, tint, mat="wood", uv0=(0.0, 0.0), cls=None):
    """A box centred on c with axes ax, ay, az (unit vectors) and size (a, b, h) in metres; UVs along its long axis."""
    a, b, h = size
    V, UV = [], []
    for i, j, k in ((-1, -1, -1), (1, -1, -1), (1, 1, -1), (-1, 1, -1), (-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1)):
        V.append(c + ax * a / 2 * i + ay * b / 2 * j + az * h / 2 * k)
        long = max(a, b, h)
        UV.append((uv0[0] + (i * a if long == a else (k * h if long == h else j * b)) / 3.6,
                   uv0[1] + 0.035 * (j if long != b else i) + 0.035 * (k if long != h else j)))
    F = [[0, 3, 2, 1], [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]]
    if np.dot(np.cross(ax, ay), az) < 0:
        F = [f[::-1] for f in F]
    parts.add(name, np.array(V), F, mat, uv=np.array(UV), tint=np.tile(tint, (8, 1)), cls=cls)


SPLIT = ([0.0, 1.0, 2.2, 3.14, 4.2, 5.3], [1.0, 0.85, 0.9, 1.0, 0.9, 0.8])    # the one split section (T98 round 2)
SQUARE = ([0.785, 2.356, 3.927, 5.498], [1.414] * 4)                            # a squared post


def stake(parts, rng, p, t, n, h, tint, w=0.2, d=0.11, sec=SPLIT, point=0.26, foot=-0.15, name="stake"):
    """A split oak stake standing at p (world, on the ground), h metres to its point: every one alike (T98 round 2:
    "regular stakes"), the same wedge section split from the log, upright, the same axe point; only its grain (where
    the photo is read) and its tone differ. Damp and darker at the foot. `sec` SQUARE makes a squared post."""
    ang, rad = sec
    m = len(ang)
    sec = [(math.cos(a) * r * w / 2, math.sin(a) * r * d / 2) for a, r in zip(ang, rad)]
    pt = point
    zs = [foot, 0.22, 0.45, h - pt]
    u0, v0 = rng.uniform(0, 1), rng.uniform(0, 1)
    V, UV, T = [], [], []
    per = np.cumsum([0] + [math.hypot(sec[(i + 1) % m][0] - sec[i][0], sec[(i + 1) % m][1] - sec[i][1]) for i in range(m)])
    for z in zs:
        damp = 0.62 + 0.38 * smooth((z - 0.05) / 0.4)
        for i in range(m + 1):
            sx, sy = sec[i % m]
            V.append(p + t * sx + n * sy + np.array([0, 0, z]))
            UV.append((u0 + z / 1.8, v0 + per[i] / per[-1] * 0.07))
            T.append([tint[0] * damp, tint[1] * damp, tint[2] * damp, 0.0])
    V.append(p + np.array([0, 0, h]))
    UV.append((u0 + h / 1.8, v0 + 0.035))
    T.append(list(tint[:3]) + [0.0])
    F = [[r * (m + 1) + i, r * (m + 1) + i + 1, (r + 1) * (m + 1) + i + 1, (r + 1) * (m + 1) + i]
         for r in range(len(zs) - 1) for i in range(m)]
    top = (len(zs) - 1) * (m + 1)
    F += [[top + i, top + i + 1, len(V) - 1] for i in range(m)]
    if np.dot(np.cross(t, n), np.array([0, 0, 1.0])) < 0:
        F = [f[::-1] for f in F]
    parts.add(name, np.array(V), F, "wood", uv=np.array(UV), tint=np.array(T), cls="body")


def pole(parts, rng, p0, p1, r, tint, sides=7, sag=0.0, name="rail"):
    """A round pole (a rail) from p0 to p1, sagging by `sag` metres in its middle."""
    ax = p1 - p0
    L = float(np.linalg.norm(ax))
    ax = ax / L
    e1 = np.cross(ax, np.array([0, 0, 1.0]))
    e1 = e1 / np.linalg.norm(e1) if np.linalg.norm(e1) > 1e-6 else np.array([1.0, 0, 0])
    e2 = np.cross(e1, ax)
    nl = max(2, int(L / 0.25) + 1)
    u0, v0 = rng.uniform(0, 1), rng.uniform(0, 1)
    V, UV = [], []
    for i in range(nl):
        f = i / (nl - 1)
        c = p0 + ax * L * f - np.array([0, 0, sag * 4 * f * (1 - f)])
        for k in range(sides + 1):
            a = 2 * math.pi * k / sides
            V.append(c + (e1 * math.cos(a) + e2 * math.sin(a)) * r * (1 + 0.08 * math.sin(3 * a + i)))
            UV.append((u0 + L * f / 1.8, v0 + 0.07 * k / sides))
    F = [[i * (sides + 1) + k, i * (sides + 1) + k + 1, (i + 1) * (sides + 1) + k + 1, (i + 1) * (sides + 1) + k]
         for i in range(nl - 1) for k in range(sides)]
    parts.add(name, np.array(V), F, "wood", uv=np.array(UV), tint=np.tile(list(tint[:3]) + [0.0], (len(V), 1)))


def nettles(parts, rng, p, n_stems):
    """A clump of nettles at world point p: upright stems, pairs of drooping pointed leaves turning a quarter at each node."""
    V, F, C = [], [], []
    for _ in range(n_stems):
        b = p + np.array([rng.normal(0, 0.07), rng.normal(0, 0.07), 0.0])
        H = rng.uniform(0.3, 0.72)
        bend = np.array([rng.normal(0, 0.06), rng.normal(0, 0.06), 0.0])
        top = b + bend + np.array([0, 0, H])
        k = len(V)
        V += [b + np.array([0.006, 0, 0]), b - np.array([0.006, 0, 0]), top]
        F.append([k, k + 1, k + 2])
        C += [[0.12, 0.15, 0.05, 0.0]] * 3
        nn = int(H / 0.085)
        a0 = rng.uniform(0, math.pi)
        for j in range(nn):
            f = 0.25 + 0.75 * j / max(1, nn - 1)
            q = b + bend * f * f + np.array([0, 0, H * f])
            L = (0.05 + 0.07 * math.sin(math.pi * min(1.0, f * 1.2))) * rng.uniform(0.8, 1.15)
            for side in (0, math.pi):
                a = a0 + j * math.pi / 2 + side + rng.normal(0, 0.2)
                u = np.array([math.cos(a), math.sin(a), 0.0])
                v = np.array([-u[1], u[0], 0.0])
                droop = np.array([0, 0, -rng.uniform(0.35, 0.8)])
                P = lambda x, y: q + u * x * L + droop * x * x * L + v * y * L
                k = len(V)
                V += [P(0, 0), P(0.35, 0.26), P(1.0, 0.0), P(0.35, -0.26), P(0.7, 0.0)]
                F += [[k, k + 1, k + 4], [k + 1, k + 2, k + 4], [k, k + 4, k + 3], [k + 4, k + 2, k + 3]]
                g = np.array([0.06, 0.12, 0.03]) * rng.uniform(0.75, 1.3)
                C += [list(g * (0.8 if i == 0 else 1.0)) + [0.0] for i in range(5)]
    parts.add("nettles", np.array(V), F, "plant", tint=np.array(C))


def bank_tufts(parts, rng, spots):
    """Rough grass along the bank's feet and up its sides: blades and a few seed heads."""
    V, F, C = [], [], []
    for p in spots:
        for _ in range(rng.integers(5, 10)):
            b = p + np.array([rng.normal(0, 0.04), rng.normal(0, 0.04), 0.0])
            a = rng.uniform(0, math.pi)
            side = np.array([math.cos(a), math.sin(a), 0]) * 0.011
            tall = rng.uniform(0.06, 0.2) * (2.2 if rng.random() < 0.08 else 1.0)
            tip = b + np.array([rng.normal(0, 0.05), rng.normal(0, 0.05), tall])
            k = len(V)
            V += [b - side, b + side, tip]
            F.append([k, k + 1, k + 2])
            g = np.array([0.2, 0.25, 0.08]) * rng.uniform(0.65, 1.25)
            if tall > 0.25:
                g = np.array([0.4, 0.36, 0.2]) * rng.uniform(0.8, 1.1)      # a dry seed stalk
            C += [list(g * 0.7) + [0.0], list(g * 0.7) + [0.0], list(g) + [0.0]]
    if V:
        parts.add("tufts", np.array(V), F, "plant", tint=np.array(C))


def build_bank(parts, rng, spec, W, cum, at, ends):
    """The earth bank: a grassed ridge along the line, a strip per segment (overlapping at a corner) whose height comes
    from the distance to the whole line; ends: (start, end) as 'join', 'free' or None. Openings cut it with sloped ends."""
    bh, bw = spec.get("bank", (BANK_H, BANK_W))       # T105: a hedge's bank is lower and narrower
    sk = spec.get("skirt", SKIRT)
    L = cum[-1]
    op = spec.get("gate")
    LT = TILE_M * math.sqrt(2)
    cuts = [(op[0] * LT, op[1] * LT)] if op else []
    lumps = waves(rng, 2, 9, 0.25, 1.4, 0.025)
    hue = waves(rng, 2, 6, 0.4, 2.0, 0.5)
    dsign = spec.get("ditch", -1)
    dsign = dsign if isinstance(dsign, list) else [dsign] * (len(W) - 1)
    segn = [at((cum[i] + cum[i + 1]) / 2)[2][:2] for i in range(len(W) - 1)]

    def height(X, Y, out=None):
        P = np.stack([X, Y], -1)
        best, sb, side = np.full(X.shape, 1e9), np.zeros(X.shape), np.zeros(X.shape)
        for i in range(len(W) - 1):
            a, b = W[i][:2], W[i + 1][:2]
            ab = b - a
            f = np.clip(((P - a) @ ab) / (ab @ ab), 0, 1)
            Q = P - (a + f[..., None] * ab)
            dd = np.linalg.norm(Q, axis=-1)
            take = dd < best - 1e-9
            best = np.where(take, dd, best)
            sb = np.where(take, cum[i] + f * (cum[i + 1] - cum[i]), sb)
            side = np.where(take, (Q @ segn[i]) * dsign[i], side)
        z = bh * (1 - smooth((best / bw - 0.3) / 0.7))
        dig = DITCH_D * smooth(1 - np.abs(best - bw - DITCH_W / 2) / (DITCH_W / 2) * 1.15) * (side > 0)
        if out is not None:
            out["side"], out["dig"] = side, dig
        fade = np.ones(X.shape)                       # the noise fades out toward a join, so neighbours meet exactly
        if ends[0] == "join":
            fade = fade * smooth(sb / 0.5)
        if ends[1] == "join":
            fade = fade * smooth((L - sb) / 0.5)
        taper = np.ones(X.shape)
        if ends[0] == "free":
            taper = taper * smooth((sb - 0.05) / 0.5)
        for c0, c1 in cuts:                           # a gate's passage: the bank falls away at the posts
            taper = taper * np.maximum(smooth((c0 + 0.05 - sb) / 0.8), smooth((sb - c1 + 0.05) / 0.8))
        z = (z + wsum(lumps, X, Y) * fade * (z > 0.02)) * taper
        if out is not None:
            out["dig"] = dig * taper
        return np.maximum(z, 0.0) - dig * taper, best, sb, fade
    for i in range(len(W) - 1):
        a, b = cum[i], cum[i + 1]
        ea = (bw + sk) if (i > 0 or ends[0] == "free") else 0.0
        eb = (bw + sk) if i < len(W) - 2 else 0.0
        S = np.linspace(a - ea, b + eb, max(4, int((b - a + ea + eb) / 0.045)))
        D = np.linspace(-(bw + DITCH_W + sk), bw + DITCH_W + sk, 52)
        SS, DD = np.meshgrid(S, D, indexing="ij")
        p0, t, n = at((a + b) / 2)
        o = W[i] - t * cum[i]
        P = o + t * SS[..., None] + n * DD[..., None]
        info = {}
        Z, dist, sb, fade = height(P[..., 0], P[..., 1], info)
        P[..., 2] = Z + 0.004
        reach = bw + sk + DITCH_W * (info["side"] > 0)        # the ditch's side reaches past it
        edge = smooth((reach - dist) / sk + 0.05 * wsum(hue, P[..., 0] * 3, P[..., 1] * 3))
        al = np.clip(edge, 0, 1) * (dist < reach)
        for c0, c1 in cuts:
            al = al * np.maximum(smooth((c0 - sb) / 0.2), smooth((sb - c1) / 0.2)) ** 0.5
        crest = 1 - smooth((dist - 0.06) / 0.16)
        g = 1 + 0.12 * wsum(hue, P[..., 0], P[..., 1]) * fade
        col = np.stack([g, g, g], -1) * (1 - crest[..., None] * 0.55) + crest[..., None] * np.array([0.62, 0.48, 0.32]) * 0.55
        side = 1 - 0.18 * smooth(Z / bh)
        col = col * side[..., None] * 0.8
        if "tone" in spec:                             # T105: a hedge's bank darker overall and darkest at its foot
            tn, ft = spec["tone"]
            col = col * (tn * (ft + (1 - ft) * smooth(dist / (bw + sk))))[..., None]
        wet = info["dig"] / DITCH_D                     # the ditch's floor: darker, peaty, a little damp
        col = col * (1 - 0.12 * wet[..., None]) + wet[..., None] * np.array([0.3, 0.22, 0.14]) * 0.1
        G = np.stack([(P[..., 0] / TILE_M - P[..., 1] / TILE_M) / 2, (-P[..., 0] / TILE_M - P[..., 1] / TILE_M) / 2], -1)
        UVs = G.reshape(-1, 2)
        ns, nd = SS.shape
        F = [[i_ * nd + j, i_ * nd + j + 1, (i_ + 1) * nd + j + 1, (i_ + 1) * nd + j] for i_ in range(ns - 1) for j in range(nd - 1)
             if al[i_, j] + al[i_ + 1, j + 1] + al[i_, j + 1] + al[i_ + 1, j] > 0]
        if np.dot(np.cross(t, n), np.array([0, 0, 1.0])) > 0:
            F = [f[::-1] for f in F]
        parts.add("bank", P.reshape(-1, 3), F, "grass", uv=UVs,
                  tint=np.concatenate([col.reshape(-1, 3), al.reshape(-1, 1)], -1), cls="body")
    return height


def lantern(parts, post, n, t, z):
    """A lantern hung from an iron bracket on the post's face; returns its glass's centre (world)."""
    iron = [0.05, 0.045, 0.04, 0.0]
    up = np.array([0, 0, 1.0])
    wbox(parts, "bracket", post + n * 0.33 + up * (z + 0.32), n, t, up, (0.4, 0.025, 0.03), iron, mat="plant")
    a, b = post + n * 0.16 + up * (z + 0.02), post + n * 0.45 + up * (z + 0.32)
    dv = (b - a) / np.linalg.norm(b - a)
    wbox(parts, "strut", (a + b) / 2, dv, t, np.cross(dv, t), (float(np.linalg.norm(b - a)), 0.018, 0.018), iron, mat="plant")
    g = post + n * 0.47 + up * z
    wbox(parts, "chain", g + up * 0.22, t, n, up, (0.012, 0.012, 0.2), iron, mat="plant")
    wbox(parts, "cap", g + up * 0.11, t, n, up, (0.17, 0.17, 0.04), iron, mat="plant")
    wbox(parts, "glass", g, t, n, up, (0.12, 0.12, 0.18), [0.95, 0.72, 0.32, 0.0], mat="plant")
    for i, j in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
        wbox(parts, "frame", g + t * 0.065 * i + n * 0.065 * j, t, n, up, (0.014, 0.014, 0.2), iron, mat="plant")
    wbox(parts, "base", g - up * 0.105, t, n, up, (0.16, 0.16, 0.03), iron, mat="plant")
    return g


def platform(parts, rng, W, at, c, tone, height, ladder=(0.2, 0.2)):
    """A corner's watch platform: four squared posts round the corner on the bank, a plank floor at PLATFORM, a
    breastwork of boards on its two outer sides, a rail, and a ladder up from the town side (the first wall's face
    seen). T109 (the art lead: "a cage of identical square posts and rails"): the posts hewn, splayed at the foot,
    the frame leaning a little; X braces and the rail round poles lashed to the posts; the floor and the breastwork
    planks of varied width with ragged, worn ends; the ladder's rungs lashed."""
    up = np.array([0, 0, 1.0])
    P, ta, na = at(c - 0.3)
    P = at(c)[0]
    tb = at(c + 0.3)[1]
    nb = at(c + 0.3)[2]
    hw = 0.62
    top = PLATFORM + 1.15
    lv = ta * rng.uniform(-1, 1) + tb * rng.uniform(-1, 1)
    lv = lv / np.linalg.norm(lv) * rng.uniform(0.1, 0.16)             # the whole frame leans a little
    hz = lambda q: float(height(np.array([q[0]]), np.array([q[1]]))[0][0])
    legs = {}
    for i in (-1, 1):
        for j in (-1, 1):
            q = P + ta * i * (hw + 0.05) + tb * j * (hw + 0.05)       # the feet splayed out a little
            z = hz(q)
            tq = P + ta * i * hw + tb * j * hw + lv
            tt = top + rng.uniform(-0.12, 0.08)
            hewn_post(parts, rng, q + up * z, ta, tt - z, rng.uniform(0.17, 0.24), rng.uniform(0.17, 0.24),
                      [tone * rng.uniform(0.9, 1.08)] * 3, foot=-0.3, lean=(tq - q) * tt / top, name="tower", chamf=0.035,
                      cracks=(0, 1), ends=0.035, bleach=0.3)
            legs[(i, j)] = (q + up * (z - 0.3), tq + up * top)

    def leg_at(k, zz):                                  # the point of leg k at height zz, and its axis
        f, t_ = legs[k]
        return f + (t_ - f) * (zz - f[2]) / (t_[2] - f[2]), (t_ - f) / np.linalg.norm(t_ - f)
    fz = PLATFORM
    cen = P + lv * fz / top
    for jj in (-1, 1):                                  # the floor: two bearers, planks across them
        block(parts, rng, "floor", cen + tb * jj * (hw - 0.02) + up * (fz - 0.1), ta, tb, up, -(hw + 0.2), hw + 0.2,
              -0.05, 0.05, -0.06, 0.06, [tone] * 3, chamf=0.015, chip=0.02, cracks=(1,), ends=0.025, step=0.1)
    x, xe = -(hw + 0.22), hw + 0.22
    while x < xe - 0.05:
        x1 = min(xe, x + rng.uniform(0.14, 0.28))
        x1 = xe if xe - x1 < 0.08 else x1
        g = tone * rng.uniform(0.85, 1.15)
        block(parts, rng, "floor", cen + ta * (x + x1) / 2 + up * fz, tb, ta, up, -(hw + 0.24) + rng.uniform(-0.08, 0.04),
              hw + 0.24 + rng.uniform(-0.04, 0.08), -(x1 - x) / 2 + rng.uniform(0.004, 0.015), (x1 - x) / 2 - 0.006,
              -0.045, 0.0, [g] * 3, chamf=0.01, chip=0.02, cracks=(1,) if rng.random() < 0.5 else (), ends=0.025,
              step=0.12, sag=rng.uniform(-0.01, 0.025), bulge={1: -0.005})
        x = x1
    sides = [((-1, -1), (1, -1), -tb), ((-1, 1), (1, 1), tb), ((-1, -1), (-1, 1), -ta), ((1, -1), (1, 1), ta)]
    for k, (la, lb, out) in enumerate(sides):
        pa, axa = leg_at(la, fz + 0.95)
        pb, axb = leg_at(lb, fz + 0.95)
        d = (pb - pa) / np.linalg.norm(pb - pa)
        pole(parts, rng, pa - d * rng.uniform(0.08, 0.16) + out * 0.13, pb + d * rng.uniform(0.08, 0.16) + out * 0.13,
             rng.uniform(0.032, 0.048), [tone * rng.uniform(0.9, 1.15)] * 3, sides=7, sag=rng.uniform(0.025, 0.05),
             name="rail")
        lashing(parts, rng, pa + out * 0.11, axa, 0.1, turns=3)
        lashing(parts, rng, pb + out * 0.11, axb, 0.1, turns=3)
        lo_, hi_ = (la, lb) if k % 2 == 0 else (lb, la)       # an X brace's one pole, the other way round on each side
        p0, ax0 = leg_at(lo_, legs[lo_][0][2] + 0.75)
        p1, ax1 = leg_at(hi_, fz - 0.22)
        pole(parts, rng, p0 + out * 0.13, p1 + out * 0.13, rng.uniform(0.035, 0.055), [tone * rng.uniform(0.85, 1.1)] * 3,
             sides=7, sag=rng.uniform(0.0, 0.02), name="brace")
        lashing(parts, rng, p0 + out * 0.11, ax0, 0.1, turns=3)
        lashing(parts, rng, p1 + out * 0.11, ax1, 0.1, turns=3)
        if np.dot(out, na + nb) < 0:                    # the sides away from the camera: a breastwork of boards
            pm = (pa + pb) / 2 - up * 0.95 + out * 0.12
            x, xe = -(hw + 0.08), hw + 0.08
            while x < xe - 0.05:
                x1 = min(xe, x + rng.uniform(0.22, 0.36))
                x1 = xe if xe - x1 < 0.1 else x1
                ht = rng.uniform(0.55, 0.7)
                block(parts, rng, "board", pm + d * (x + x1) / 2 + up * 0.04, up, d, out, 0.0, ht, -(x1 - x) / 2 + 0.008,
                      (x1 - x) / 2 - 0.008, -0.02, 0.02, [tone * rng.uniform(0.88, 1.08)] * 3, chamf=0.008, chip=0.02,
                      cracks=(0,) if rng.random() < 0.5 else (), ends=0.02, step=0.12)
                x = x1
    foot = P + na * (hw + 1.0) - ta * ladder[0]                # the ladder: two poles and rungs, from the town side
    head = P + na * hw - ta * ladder[1] + up * (PLATFORM + 0.5) + lv * 0.9
    for sd in (-1, 1):
        pole(parts, rng, foot + ta * sd * 0.22, head + ta * sd * 0.22, 0.035, [tone] * 3, name="ladder")
    axl = (head - foot) / np.linalg.norm(head - foot)
    for r in range(1, 8):
        f = r / 8.4
        q = foot * (1 - f) + head * f + up * rng.uniform(-0.03, 0.03)
        pole(parts, rng, q - ta * 0.26, q + ta * 0.26, 0.022, [tone * rng.uniform(0.85, 1.1)] * 3, name="rung")
        for sd in (-1, 1):
            lashing(parts, rng, q + ta * sd * 0.22, axl, 0.035, turns=2, rope=0.007)


def build_boardwalk(pid, spec, seed):
    """T100: planks across the line on two bearers, squared posts under its edges every ~1.1 m, the hand rail on its
    open side; damp and dark at the posts' feet. T109 (block()): planks of varied width and tone, a few darker patched
    ones, sagging between the posts, their ends ragged and worn (no kerb over them); posts, bearers and the rail hewn,
    chamfered and checked, the rail sagging."""
    parts = Parts(TILE_M)
    rng = np.random.default_rng(seed)
    W, cum, at = ramp_geom(spec)
    up = np.array([0, 0, 1.0])
    tone = rng.uniform(0.94, 1.04) * 1.35
    tn = lambda: [tone * rng.uniform(0.88, 1.12)] * 3 + [0.0]
    nseg = len(W) - 1
    C = world(np.array(spec["around"][0]), np.array(spec["around"][1]), np.array(0.0), TILE_M) if "around" in spec else None
    for i in range(nseg):
        a, b = cum[i], cum[i + 1]
        t = (W[i + 1] - W[i]) / (b - a)
        nn = at((a + b) / 2)[2]
        Pt = lambda x_, i=i, t=t: W[i] + t * (x_ - cum[i])
        m = max(1, int(round((b - a) / 1.1)))
        posts = [a + (b - a) * k / m for k in range(m + 1)]
        sa = a + (WALK_W / 2 if i > 0 else 0.0)         # a corner's square: the planks of the arm before it run on over it
        sb = b + (WALK_W / 2 if i < nseg - 1 else 0.0)
        x = sa
        while x < sb - 0.04:
            x1 = min(sb, x + rng.uniform(0.15, 0.27))
            x1 = sb if sb - x1 < 0.1 else x1
            mid = (x + x1) / 2
            k = min(m - 1, max(0, int((mid - a) / ((b - a) / m))))
            fr = min(1.0, max(0.0, (mid - posts[k]) / (posts[k + 1] - posts[k])))
            dz = -0.02 * math.sin(math.pi * fr) if mid <= b else 0.0
            g = tone / 1.35 * WALK_LIGHT * rng.uniform(0.75, 1.25) * (0.7 if rng.random() < 0.08 else 1.0)
            off = rng.uniform(-0.025, 0.025)
            block(parts, rng, "plank", Pt(mid) + up * (WALK_Z + dz), nn, t, up, -WALK_W / 2 + off + rng.uniform(-0.04, 0.01),
                  WALK_W / 2 + off + rng.uniform(-0.01, 0.04), -(x1 - x) / 2 + rng.uniform(0.003, 0.012),
                  (x1 - x) / 2 - rng.uniform(0.003, 0.012), -0.05, rng.uniform(-0.006, 0.006), [g * 0.92, g * 0.96, g, 0.0],
                  cls="deck", chamf=0.01, chip=0.02, rough=0.002, sag=rng.uniform(-0.012, 0.016), bulge={1: -0.005},
                  cracks=(1,) if rng.random() < 0.5 else (), ends=0.022, step=0.12, chips_m=2.5)
            x = x1
        p_ = Pt((a + b) / 2)
        rs = 1 if C is None or np.dot(nn, p_ - C) > 0 else -1     # the rail's side: toward the camera, or away from `around`
        for side in (-1, 1):
            q = nn * side * (WALK_W / 2 - 0.08)
            block(parts, rng, "bearer", Pt(a) + q + up * (WALK_Z - 0.11), t, nn, up, -0.05, b - a + 0.05, -0.05, 0.05,
                  -0.06, 0.06, tn(), chamf=0.015, chip=0.02, cracks=(0,), ends=0.02, step=0.1)
            for k in range(m + 1):
                pp = Pt(posts[k]) + q
                hewn_post(parts, rng, pp, t, WALK_Z - 0.06, 0.13, 0.13, tn(), foot=-0.2, cracks=(0,))
                if side == rs:                         # the hand rail on the open side
                    hewn_post(parts, rng, pp + nn * side * 0.04 + up * WALK_Z, t, 0.95, 0.08, 0.08, tn(), foot=-0.05,
                              name="railpost", chamf=0.012, cracks=(0,))
            if side == rs:
                q2 = Pt(a) + nn * side * (WALK_W / 2 - 0.04) + up * (WALK_Z + 0.93)
                block(parts, rng, "handrail", q2, t, nn, up, -0.04, b - a + 0.04, -0.035, 0.035, -0.03, 0.03, tn(),
                      chamf=0.018, chip=0.015, sag=0.02, cracks=(1,), ends=0.02, step=0.1)
    parts.ramp_cells = {c: "p" for c in ramp_cells(spec)}
    return parts


# ------------------------------------------------------------------ noise and sampling (numpy)

def smooth(x):
    x = np.clip(x, 0.0, 1.0)
    return x * x * (3 - 2 * x)


def waves(rng, dims, n, lmin, lmax, amp):
    """n sine waves with wavelengths lmin..lmax (log-spread), summing to noise with std `amp`."""
    out = []
    for _ in range(n):
        lam = math.exp(rng.uniform(math.log(lmin), math.log(lmax)))
        d = rng.normal(size=dims)
        d /= np.linalg.norm(d)
        out.append((d * 2 * math.pi / lam, rng.uniform(0, 2 * math.pi), lam))
    tot = math.sqrt(sum(l * l for _, _, l in out) / 2)
    return [(k, p, amp * l / tot) for k, p, l in out]


def wsum(ws, *X):
    r = 0.0
    for k, p, a in ws:
        r = r + a * np.sin(sum(ki * xi for ki, xi in zip(k, X)) + p)
    return r


def sampler(img):
    a = np.asarray(img, dtype=np.float32) / 255.0
    h, w = a.shape

    def f(u, v):
        x, y = (np.asarray(u) % 1.0) * w, ((1.0 - np.asarray(v)) % 1.0) * h
        x0, y0 = np.floor(x).astype(int), np.floor(y).astype(int)
        fx, fy = x - x0, y - y0
        x0, y0 = x0 % w, y0 % h
        x1, y1 = (x0 + 1) % w, (y0 + 1) % h
        return a[y0, x0] * (1 - fx) * (1 - fy) + a[y0, x1] * fx * (1 - fy) + a[y1, x0] * (1 - fx) * fy + a[y1, x1] * fx * fy
    return f


def sample_path(path, step=0.03):
    segs = []
    for s in path:
        if s[0] == "line":
            a, b = np.array(s[1], float), np.array(s[2], float)
            L = float(np.linalg.norm(b - a))
            segs.append((L, lambda u, a=a, b=b, L=L: (a + (b - a) * u, (b - a) / L)))
        else:
            c, r, a0, a1 = np.array(s[1], float), s[2], math.radians(s[3]), math.radians(s[4])
            sg = 1.0 if a1 > a0 else -1.0

            def f(u, c=c, r=r, a0=a0, a1=a1, sg=sg):
                a = a0 + (a1 - a0) * u
                return c + r * np.array([math.cos(a), math.sin(a)]), sg * np.array([-math.sin(a), math.cos(a)])
            segs.append((abs(a1 - a0) * r, f))
    T = sum(L for L, _ in segs)
    ts = np.linspace(0, T, max(8, int(math.ceil(T / step))) + 1)
    P, N = [], []
    for t in ts:
        acc = 0.0
        for L, f in segs:
            if t <= acc + L + 1e-9:
                p, d = f(min(1.0, (t - acc) / L))
                break
            acc += L
        P.append(p)
        N.append(np.array([-d[1], d[0]]))      # outward: toward the low ground and the camera
    return ts, np.array(P), np.array(N), T


# ------------------------------------------------------------------ geometry (numpy parts, Blender-free)

def world(gx, gy, z, tile_m):
    """Grid (tiles) and height (m) -> Blender world, as render_buildings.g2w (centre 0, 0)."""
    return np.stack([tile_m * (gx - gy), -tile_m * (gx + gy), z], axis=-1)


class Parts:
    """Meshes to make once the scene exists: (name, V world (n,3), faces, material, uv, tint (n,4), mixw (n,), cls)."""
    def __init__(self, tile_m):
        self.tile_m, self.unit = tile_m, tile_m * math.sqrt(2)
        self.list = []
        self.rocks = []      # scanned rocks: (scan, centre grid xy, base z m, scale, yaw rad, cuts [(join xy, tangent, end)])
        self.extra = []      # their world triangles for the rays: (V, F, cls)
        self.plants = []     # T93e: library plants: (variant, grid xy, base z m, height m, yaw rad)
        self.rubble = []     # T134: stones fallen on a dungeon wall's broken top: (grid xy, lip height m, size m)
        self.fade = {}       # T173: part name -> its dissolve past an owned join, 1 to 0 by vertex
        self.ghosts = []     # T173: (end, lip m): the neighbour's face past a join, unseen, for its shade and shadow
        self.strands = []    # T93e: creepers, wrack and barnacles, laid by drape(): (kind, grid xy, normal, tangent, z, length)

    def add(self, name, V, F, mat, uv=None, tint=None, mixw=None, cls=None):
        V = np.asarray(V, dtype=np.float64).reshape(-1, 3)
        n = len(V)
        if tint is None:
            tint = np.tile([1.0, 1.0, 1.0, 0.0], (n, 1))
        if mixw is None:
            mixw = np.zeros(n)
        self.list.append((name, V, F, mat, uv, np.asarray(tint).reshape(n, 4), np.asarray(mixw).reshape(n), cls))


def grid_faces(n, m, off=0):
    i, j = np.meshgrid(np.arange(n - 1), np.arange(m - 1), indexing="ij")
    a = (off + i * m + j).ravel()
    return np.stack([a, a + m, a + m + 1, a + 1], axis=1).tolist()


ICO = {}


def ico(sub):
    if sub not in ICO:
        import bmesh
        bm = bmesh.new()
        bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1.0)
        V = np.array([v.co[:] for v in bm.verts])
        F = [[v.index for v in f.verts] for f in bm.faces]
        bm.free()
        ICO[sub] = (V, F)
    return ICO[sub]


def facets(V, rng, n, depth):
    """Cuts n flat fracture faces into a unit-ish blob: points beyond a random plane are pressed onto it."""
    for _ in range(n):
        d = rng.normal(size=3)
        d[2] = abs(d[2]) * 0.6
        d /= np.linalg.norm(d)
        k = V @ d - rng.uniform(*depth)
        V = V - np.maximum(k, 0)[:, None] * d
    return V


def rock_lump(parts, rng, name, centre_xy, r, squash=(1.0, 0.8, 0.5), shore=False, cls=None, mat="box"):
    """A small rough stone (scree) at grid point centre_xy, r metres across."""
    V0, F = ico(2)
    yaw = rng.uniform(0, 2 * math.pi)
    s = np.array(squash) * r * rng.uniform(0.8, 1.2, 3)
    V = facets(V0 * (1 + rng.uniform(-0.1, 0.1, (len(V0), 1))), rng, 3, (0.55, 0.8)) * s
    c, sn = math.cos(yaw), math.sin(yaw)
    V = V @ np.array([[c, sn, 0], [-sn, c, 0], [0, 0, 1]])
    base = world(np.array(centre_xy[0]), np.array(centre_xy[1]), np.array(0.0), parts.tile_m)
    V = V + base + np.array([0, 0, s[2] * 0.35])
    V[:, 2] = np.maximum(V[:, 2], 0.0)
    g = rng.uniform(0.95, 1.2)
    tint = np.tile([g, g, g * 0.97, 0.6 if shore else 0.0], (len(V), 1))
    parts.add(name, V, F, mat, tint=tint, cls=cls)


def tufts_and_pinks(parts, rng, spots, shore, pinks=0.24, hang=None):
    """Grass tufts and sea pinks (thrift) at world points `spots` (n,3) along the top edge. T99: hang (n,3), world
    outward directions: the blades hang over the lip instead of standing up."""
    V, F, C = [], [], []
    for si, p in enumerate(spots):
        if hang is not None:                         # T99: blades hanging over the edge of the turf
            for _ in range(rng.integers(3, 7)):
                b = p + np.array([rng.normal(0, 0.03), rng.normal(0, 0.03), rng.uniform(-0.01, 0.02)])
                a = rng.uniform(0, math.pi)
                side = np.array([math.cos(a), math.sin(a), 0]) * 0.011
                tip = b + hang[si] * rng.uniform(0.02, 0.07) + np.array([rng.normal(0, 0.03), rng.normal(0, 0.03),
                                                                          -rng.uniform(0.06, 0.16)])
                k = len(V)
                V += [b - side, b + side, tip]
                F.append([k, k + 1, k + 2])
                C += [list(np.array([0.20, 0.27, 0.07]) * rng.uniform(0.7, 1.3)) + [0.0]] * 3
            continue
        if rng.random() < pinks:                     # a sea-pink cushion: green mound, pink heads
            for _ in range(rng.integers(5, 9)):
                q = p + np.array([rng.normal(0, 0.03), rng.normal(0, 0.03), rng.uniform(0.025, 0.055)])
                k = len(V)
                r = rng.uniform(0.018, 0.028)
                for d in ((r, 0, 0), (-r, 0, 0), (0, r, 0), (0, -r, 0), (0, 0, r), (0, 0, -r)):
                    V.append(q + np.array(d))
                F += [[k, k + 2, k + 4], [k + 2, k + 1, k + 4], [k + 1, k + 3, k + 4], [k + 3, k, k + 4],
                      [k + 2, k, k + 5], [k + 1, k + 2, k + 5], [k + 3, k + 1, k + 5], [k, k + 3, k + 5]]
                pink = np.array([0.78, 0.26, 0.42]) * rng.uniform(0.8, 1.1)
                C += [list(pink) + [0.0]] * 6
        for _ in range(rng.integers(4, 7)):          # blades
            b = p + np.array([rng.normal(0, 0.03), rng.normal(0, 0.03), 0.0])
            a = rng.uniform(0, math.pi)
            side = np.array([math.cos(a), math.sin(a), 0]) * 0.012
            tip = b + np.array([rng.normal(0, 0.04), rng.normal(0, 0.04), rng.uniform(0.04, 0.1)])
            k = len(V)
            V += [b - side, b + side, tip]
            F.append([k, k + 1, k + 2])
            g = np.array([0.20, 0.27, 0.07]) * rng.uniform(0.7, 1.3)
            C += [list(g) + [0.0]] * 3
    if V:
        parts.add("tufts", np.array(V), F, "plant", tint=np.array(C))


def owned(spec):
    """T173: the joins whose crossing stones this piece carries: its left one on an x face, its right one on a y face."""
    out = []
    for e, sg in ((0, spec["path"][0]), (1, spec["path"][-1])):
        d = np.subtract(sg[2], sg[1])
        if not spec.get("free", (False, False))[e] and (abs(d[0]) > abs(d[1])) == (e == 0):
            out.append(e)
    return out


def spills(base, mx0, my0):
    """T173: the joins a piece's stones cross, for the game's sorting: [x, y in tiles from its footprint's corner, -1 left or 1
    right]; none for a talus, a crest, an end."""
    if base not in CLIFFS:
        return []
    path = CLIFFS[base]["path"]
    return [[float(path[0][1][0]) - mx0, float(path[0][1][1]) - my0, -1] if e == 0 else
            [float(path[-1][2][0]) - mx0, float(path[-1][2][1]) - my0, 1] for e in owned(CLIFFS[base])]


def jointed(X, Z, seed, bw=1.05, bh=0.62):
    """T173: a jointed face: blocks between cracks (a jittered grid, each row shifted), every one set in or out and tilted
    a little, the cracks sunk; -1..1, X along the face and Z up it (m)."""
    def hsh(a, b, k):
        return np.modf(np.abs(np.sin(a * 127.1 + b * 311.7 + k * 74.7 + seed * 13.37) * 43758.5453))[0]
    u = X / bw + 0.16 * np.sin(Z * 3.1 + seed) + 0.07 * np.sin(Z * 9.7 + X * 2.0)
    v = Z / bh + 0.2 * np.sin(X * 1.7 + seed * 2.0) + 0.08 * np.sin(X * 6.3)
    jv = np.floor(v)
    f1, f2, val = np.full(X.shape, 9.0), np.full(X.shape, 9.0), np.zeros(X.shape)
    for dj in (-1, 0, 1):
        b = jv + dj
        us = u + 0.5 * np.mod(b, 2)
        for di in (-1, 0, 1):
            a = np.floor(us) + di
            du = us - a - 0.5 - 0.7 * (hsh(a, b, 1) - 0.5)
            dv = v - b - 0.5 - 0.55 * (hsh(a, b, 2) - 0.5)
            d = np.sqrt(du * du + dv * dv)
            here = 2 * hsh(a, b, 3) - 1 + 1.1 * (hsh(a, b, 4) - 0.5) * du + 1.3 * (hsh(a, b, 5) - 0.35) * dv
            near = d < f1
            f2 = np.where(near, f1, np.minimum(f2, d))
            val = np.where(near, here, val)
            f1 = np.where(near, d, f1)
    return val - 0.7 * (1 - smooth((f2 - f1) / 0.12))


def end_height(x, tall, rng):
    """T173: the lip's share of its full height x tiles in from a free end: three or four falls to the ground, each
    ledge sloping a little, never one cut or one wedge."""
    out, last = np.zeros_like(x), 0.0
    for k, (at, lv) in enumerate(FALLS[tall]):
        at = at + rng.uniform(-0.05, 0.05)
        lv = 1.0 if lv == 1.0 else lv + rng.uniform(-0.04, 0.04)
        out = out + (lv - last) * (0.78 * smooth((x - at) / 0.13) + 0.22 * smooth((x - at) / 0.5))
        last = lv
    return np.clip(out, 0.0, 1.0)


def build_cliff(pid, spec, shore, disp, seed, dims):
    """The parts of one cliff piece: face, grass edge, end caps, scree or foam, tufts, the stair."""
    parts = Parts(TILE_M)
    U = parts.unit
    rng = np.random.default_rng(seed)
    if H_M != H0 and "stair_tall" in spec:               # T99: a tall face's flight takes the longer run
        spec = dict(spec, stair=spec["stair_tall"])
    ts, P, N, T = sample_path(spec["path"], 0.012 if "cave" in spec else 0.03)   # (T107d: finer columns round the arch)
    free = spec.get("free", (False, False))
    dw = DWALL.get(spec.get("dw"))                      # T134: a dungeon's wall
    tang = np.stack([N[:, 1], -N[:, 0]], 1)            # along the face, screen-left to right
    kit = dw is None                                    # T173: the land and shore cliffs
    jig = True                                          # T173's joints; T191: the dungeons' walls too
    fall = spec.get("fall")                             # T192: a river comes down it: its rock goes on under the pool
    parts.cut = FL.CUT[pid] if fall else 0.0
    parts.zb = zb = parts.cut + FL.SINK if fall else 0.0
    parts.look = spec.get("look", 0)
    own = owned(spec) if jig else []
    base0, rows0, n0 = (P.copy(), N.copy(), free), len(ts), 0      # (random columns are drawn from the piece's own)
    if not free[0] and 0 not in own:                    # each face runs 2 cm into its neighbours: no seam line between them
        P[0] = P[0] - tang[0] * 0.06
    if not free[1] and 1 not in own:
        P[-1] = P[-1] + tang[-1] * 0.06
    if own:                                             # T173: past an owned join, to dissolve over the neighbour
        ex = np.arange(1, int(round(SPILL / 0.03)) + 1) * SPILL / round(SPILL / 0.03)
        for e in own:
            i, sg = (0, -1) if e == 0 else (-1, 1)
            Pe, Ne = P[i] + sg * tang[i] * ex[:, None], np.repeat(N[i][None], len(ex), 0)
            te = (0.0 if e == 0 else T) + sg * ex
            if e == 0:
                ts, P, N, n0 = np.concatenate([te[::-1], ts]), np.concatenate([Pe[::-1], P]), np.concatenate([Ne, N]), len(ex)
            else:
                ts, P, N = np.concatenate([ts, te]), np.concatenate([P, Pe]), np.concatenate([N, Ne])
        tang = np.stack([N[:, 1], -N[:, 0]], 1)
    fade = np.ones_like(ts)                              # 1 on the piece, falling to 0 over SPILL past an owned join
    if own:
        fade = 1 - np.clip(np.maximum(-ts, ts - T) / SPILL, 0, 1)
    phase = ts * (max(2, round(T / 2) * 2) / T)          # texture coordinate along the face: whole repeats per piece
    w = np.ones_like(ts)                                 # this piece's own noise: faded out at every join
    h = np.full_like(ts, H_M)
    if "drop" in spec:                                   # T93e: the step down's shoulder
        a, b = spec["drop"]
        q = (ts - a) / (b - a)                           # T173: in two falls with a ledge between, not one slope
        h = H0 + (H_M - H0) * (1 - 0.2 * smooth(q) - 0.42 * smooth((q - 0.08) / 0.16) - 0.38 * smooth((q - 0.7) / 0.18))
    for end, x in ((0, ts), (1, T - ts)):
        if free[end] and kit:            # T173: down in falls
            h = h * end_height(x, H_M != H0, np.random.default_rng(seed + 31 + end))
        elif free[end]:                  # T108: the slope down to a free end in broken ledges, not one straight wedge
            rg = np.random.default_rng(seed + 31 + end)
            brk = (0.17 * np.sin(x * 2 * math.pi / rg.uniform(0.5, 0.75) + rg.uniform(0, 6.3))
                   + 0.09 * np.sin(x * 2 * math.pi / rg.uniform(0.22, 0.35) + rg.uniform(0, 6.3)))
            L_ = 1.7 if H_M == H0 else 1.95
            h = h * np.clip(smooth(x / L_) * (1 + brk * (H_M / H0) * (1 - smooth(x / (L_ + 0.2)))), 0.0, 1.0)
        else:
            w = w * smooth(x / (0.3 if spec.get("bones") else min(JOINT_BLEND, 0.4 * T) if dw else JOINT_BLEND))   # (T107d: a bones piece's noise fills its run of 2)
    if dw:                               # T134: a broken top: chipped away in steps, never a level lip
        rgw = np.random.default_rng(seed + 77)
        chip = np.clip(wsum(waves(rgw, 1, 7, 0.3, 1.3, 1.0), ts * TILE_M / 1.0) - 0.15, 0, 1)
        step_ = np.floor(chip * 5) / 5
        gap = smooth((wsum(waves(rgw, 1, 3, 1.6, 3.0, 1.0), ts * TILE_M) - 0.55) / 0.2)       # a collapsed gap here and there
        mid = smooth((np.minimum(ts, T - ts) - 0.2) / 0.95)
        h = h - (0.34 * step_ + 0.38 * gap) * mid - 0.26 * (1 - mid)     # (T191: from the join on, in a slope: cut
        #                                                              dead at 0.6 it left each join standing as a tower, a sheer edge either side)
    if spec.get("bones"):                # T107d (art lead on draft 1: "a bare slab with a flat lid" over the heap): the
        rgb = np.random.default_rng(seed + 79)          # crown broken in steps right across a bones piece (the kit's
        chip = np.clip(0.5 + wsum(waves(rgb, 1, 4, 0.45, 1.1, 0.6), ts * TILE_M), 0, 1)   # rule above keeps a run of 2
        h = h - smooth(np.minimum(ts, T - ts) / 0.3) * (0.1 + 0.45 * terrace(chip, 3))   # whole), never under 1.7 m
    if spec.get("cave"):                 # T107d (art lead: left of the mouth "a flat panel"): the lip there broken down
        c0 = spec["cave"][0]             # in ledges, as if a corner of the hill had fallen
        rgc = np.random.default_rng(seed + 83)
        notch = smooth((ts - (c0 - 2.4)) / 0.5) * (1 - smooth((ts - (c0 - 0.55)) / 0.4))
        ledge = terrace(np.clip(0.55 + wsum(waves(rgc, 1, 4, 0.35, 0.9, 0.6), ts * TILE_M), 0, 1), 3)
        h = h - notch * (0.45 + 0.75 * ledge)
        # draft 3 (art lead: "a long, even, parallel-banded face", the hill's skyline a straight line): ledges all along
        sky = terrace(np.clip(0.45 + wsum(waves(rgc, 1, 4, 1.2, 3.2, 0.55), ts * TILE_M), 0, 1), 2)   # (draft 4: broad ledges)   # its top
        h = h - smooth(np.minimum(ts, T - ts) / 0.6) * (1 - notch) * 0.95 * sky
        # (draft 3 also pushed the face out in slabs and its top courses over: that buried rock_layout's scans in the sheet
        # and left only their crests as shards, the owner's "low poly glitchy look"; draft 4 has none of it)
    door = spec.get("door")              # T134: a doorway: the wall stands whole over it
    if door:
        h = np.where((ts > door[0] - 0.45) & (ts < door[1] + 0.45), np.maximum(h, H_M), h)
    h = np.maximum(h, 0.02)
    steep = smooth((np.abs(np.gradient(h, ts)) - 1.6) / 1.6) if kit else 0.0      # T173: no turf down a fall's riser
    if kit and "cave" not in spec:       # T173: the lip broken: chipped down here and there, never one level line
        rgl = np.random.default_rng(seed + 41)
        if fall:                         # T192: the lip worn down where the water goes over
            h = h - FL.env(ts, fall, 0.05, 0.5) * (parts.cut + 0.12)
        h = h - w * (h > 1.2) * (0.2 if not fall else 0.12) * terrace(np.clip(0.3 + wsum(waves(rgl, 1, 6, 0.4, 1.7, 0.42), ts * U), 0, 1), 3)
    gf = smooth((h - 1.0) / 1.0) if shore else np.ones_like(h)   # T108 (owner, draft 2: "where a cliff or any texture
    # meets salt water the texture cannot be grass"): a shore face's grass and soil end where its lip comes down to the sea
    gf = gf * (1 - steep) * smooth((h - 0.12) / 0.1) if kit else gf
    if kit:                              # T173: the turf comes to the edge in lengths, bare rock between, no rope of it
        gap = wsum(waves(np.random.default_rng(seed + 43), 1, 7, 0.7, 2.6, 1.0), ts * U)
        gapj = wsum(waves(np.random.default_rng(4343), 1, 7, 0.7, 2.6, 1.0), np.where(ts < T / 2, ts, ts - T) * U)
        tf = smooth((w * gap + (1 - w) * gapj + 0.22) / 0.4)
        for a_, b_ in arc_ranges(spec):  # (bare rock at a tight bend's middle: the roll of turf round it was the hose)
            tf = tf * smooth((np.abs(ts - (a_ + b_) / 2) - 0.25) / 0.3)
    else:
        tf = np.ones_like(h)
    if fall:                             # T192: (no turf over the water)
        gf, tf = gf * (1 - FL.env(ts, fall, 0.12, 0.3)), tf * (1 - FL.env(ts, fall, 0.12, 0.3))
    nv = int((H_M + zb) / 0.035) + 1
    Z = (h + zb)[:, None] * np.linspace(0, 1, nv)[None, :] - zb
    TM = (ts * U)[:, None] + 0 * Z
    W = w[:, None]
    cave = spec.get("cave")
    if cave:                             # T107: the mouth's arch (ragged), 0 outside it, 1 at its heart
        xm = (ts[:, None] - (cave[0] + cave[1]) / 2) * U + wsum(waves(rng, 2, 8, 0.12, 0.6, 0.06), TM, Z)
        za = Z * (1 + wsum(waves(rng, 1, 6, 0.25, 1.0, 0.07), TM))
        q = (np.abs(xm) / ((cave[1] - cave[0]) / 2 * U)) ** 2.6 + (za / cave[2]) ** 2.2
        inside = smooth((1 - q) / 0.6)
    if door:                             # T134: a round arch on upright jambs (a little worn), 0 outside it, 1 within
        half = (door[1] - door[0]) / 2 * U
        spring = door[2] - half
        xm = (ts[:, None] - (door[0] + door[1]) / 2) * U + wsum(waves(rng, 2, 8, 0.15, 0.6, 0.012), TM, Z)
        za = Z - spring
        dist = np.where(za < 0, half - np.abs(xm), half - np.sqrt(xm ** 2 + np.maximum(za, 0) ** 2))
        inside = smooth(dist / 0.07 + 0.5)
    bulge = wsum(waves(rng, 2, 14, 0.7, 3.2, 0.085), TM, Z) + wsum(waves(rng, 2, 12, 0.18, 0.6, 0.028), TM, Z)
    Zs = Z + 0.16 * TM + 0.25 * np.sin(TM * 1.3) if cave else Z      # T107d draft 3: the cave's beds tilted, not level bands
    strata = -0.05 * ((Zs / 0.46 + 0.12 * np.sin(Zs * 3.1)) % 1.0) ** 1.5
    tex = (disp(phase[:, None] / 2, Z / TEX_M) - 0.5) * 0.16
    if jig:                              # T173: jointed rock, and at a join the relief both neighbours wear (S: m from it)
        S = np.where(ts < T / 2, ts, ts - T)[:, None] * U + 0 * Z
        rgj = np.random.default_rng(1973)
        shared = (wsum(waves(rgj, 2, 12, 0.7, 2.6, 0.085), S, Z) + wsum(waves(rgj, 2, 10, 0.18, 0.6, 0.026), S, Z)
                  + 0.1 * jointed(S, Z, 5.0))
        if not cave:
            bulge = bulge + 0.1 * jointed(TM, Z, seed % 97)
    bulge = bulge * (1 - smooth((Z - (h[:, None] - 0.6)) / 0.5))     # a clean lip line: the ground behind it is the map's
    wander = -WANDER * U * w * np.clip(0.55 + wsum(waves(rng, 1, 5, 1.2, 4.0, 0.45), ts * U), 0, 1)
    if door:                             # T134: the face runs straight across a door (its arch is set in it)
        wander = wander * smooth(np.maximum(np.maximum(door[0] - ts, ts - door[1]), 0) / 0.6)
    off = -LEAN * Z + strata + tex + W * bulge - RECESS + wander[:, None]
    if jig:
        off = off + (1 - W) * shared * (1 - smooth((Z - (h[:, None] - 0.45)) / 0.4))
    if kit:
        zq = Z / np.maximum(H_M, 1e-6) + 0.05 * np.sin(np.where(ts < T / 2, ts, ts - T) * 2.3)[:, None]
        off = off + 0.2 * (1 - smooth((zq - 0.24) / 0.07)) - 0.07 * smooth((zq - 0.6) / 0.06)   # T173: in courses set
        #                                                                     back as they rise: not one upright plane
    off = off + (1.0 if kit else W) * RECESS * 0.85 * (1 - smooth(Z / (0.55 * H_M / H0)))   # T108 (art lead:
    # the undercut read as a black slot): the foot runs out over the ground under the first course
    if "stair" in spec:                  # T99: under the flight the rock comes forward to its front: the stair is cut
        xa, xb = spec["stair"]           # into the face, its treads on the rock, nothing standing out beyond it
        nfl = round(8 * H_M / H0)
        zl = np.array([flight_z(t, xa, xb, nfl) - 1.25 * H_M / nfl if xa - 0.1 < t - 0.5 < xb + 0.05 else -9.0 for t in ts])
        fwd = smooth((zl[:, None] - Z) / 0.1 + 0.5)
        off = off * (1 - fwd) + (FLIGHT_OUT * U - 0.3 - 0.3 * LEAN * Z + 0.6 * tex + 0.5 * strata) * fwd   # (round 6:
        # set back, so the boulders rock_layout stands along it make the plinth's front)
    off -= 0.08 * smooth((Z - (h[:, None] - 0.15)) / 0.15) ** 2           # the lip rounds over
    if cave:                             # T107d: a shoulder of rock juts out left of the mouth, thick at its foot and
        sh = W * np.exp(-((ts - (cave[0] - 1.15)) / 0.85) ** 2)[:, None]   # leaning back as it rises
        off = off + sh * (0.62 * (1 - Z / H_M) ** 0.8 - 0.12 + 0.25 * crag_lean(rng, TM, Z))
    if cave:                             # T107: walls, roof and back of the cave: the sheet pushed into the hill
        off = off - CAVE_DEEP * inside
        # T107b (T107's look: "the arch's bare sheet is smooth beside the scans"): its reveal and walls broken rock,
        # lumps and ledges strongest round the rim, where the camera sees them
        rim = np.clip(4 * inside * (1 - inside), 0, 1)
        crag = wsum(waves(rng, 2, 12, 0.2, 0.9, 0.17), TM, Z) + wsum(waves(rng, 2, 10, 0.06, 0.22, 0.05), TM, Z)
        off = off + crag * smooth(inside / 0.05) * (0.45 + 0.55 * rim)
    if door:                             # T134: the reveal (an opening) or the passage (a stair) pushed into the wall
        off = off - DOOR_OPEN_DEEP * inside
    slope = lambda t, z: 0.0                             # T173: m the rock stands out at (distance along, height)
    Pf = P                                               # the foot's own line
    if "pitch" in spec:                  # T173: rock sloping out in a stepped buttress, deepest a little off its middle
        reach_ = spec["pitch"][0 if H_M != H0 else 1] * U
        rgp = np.random.default_rng(seed + 59)
        mid_, lump = T * rgp.uniform(0.42, 0.58), waves(rgp, 1, 5, 0.8, 2.4, 0.16)

        def slope(t, z):
            t, q = np.asarray(t, float), np.clip(np.asarray(z, float) / H_M, 0, 1)
            env = smooth((t - 0.4) / (mid_ - 0.75)) * smooth((T - 0.4 - t) / (T - 0.75 - mid_))       # broad, no point
            q = np.clip(q + 0.05 * np.sin(t * 2.6 + seed), 0, 1)
            return reach_ * env * np.clip(1 + wsum(lump, t * U), 0.5, 1.4) * (1 - 0.3 * q - 0.7 * terrace(np.clip(q * 1.02, 0, 0.999), 3))
        off = off + slope(ts[:, None], Z)
        Pf = P + N * (slope(ts, 0 * ts) / U)[:, None]
    if fall:                             # T192: the slot worn back behind the water, the ledges it breaks on
        slope = FL.slope_of(fall, parts.look, seed, pid.startswith("rapids"))
        off = off + slope(ts[:, None], Z)
    XY = P[:, None, :] + N[:, None, :] * (off / U)[..., None]
    V = world(XY[..., 0], XY[..., 1], Z, TILE_M)
    uv = np.stack([np.repeat(phase[:, None], nv, 1), Z / 0.5], -1)      # T99: the scans' stone, ~1 m x 0.5 m a repeat
    if cave:                             # T107b: the stone runs on into the cave, not stretched over its depth
        uv = uv + (CAVE_DEEP * inside)[..., None] * np.array([0.6, 1.2])
    # colour: lichen patches, rain streaks, the earth and moss under the turf, the foot (dark, or wet and weedy)
    lich = W * np.clip(wsum(waves(rng, 2, 10, 0.5, 1.8, 1.0), TM, Z) * 1.4 - 0.7, 0, 1)
    streak = W * np.clip(wsum(waves(rng, 1, 8, 0.12, 0.5, 1.0), TM) - 0.4, 0, 1) * (Z / H_M)
    if jig:                              # T173: the lichen and streaks run on across a join
        lich = lich + (1 - W) * np.clip(wsum(waves(rgj, 2, 10, 0.5, 1.8, 1.0), S, Z) * 1.4 - 0.7, 0, 1)
        streak = streak + (1 - W) * np.clip(wsum(waves(rgj, 1, 8, 0.12, 0.5, 1.0), S) - 0.4, 0, 1) * (Z / H_M)
    tint = np.ones(Z.shape + (3,)) * 0.85
    tint = tint * (1 + lich[..., None] * (np.array([1.2, 1.16, 0.98]) - 1) * 0.8)
    tint = tint * (1 - 0.28 * streak)[..., None]
    # (T99: no band of earth painted on the sheet's top any more: the map's turf and soil hang over it, below)
    wet = np.zeros_like(Z)
    if shore:
        n1 = wsum(waves(rng, 1, 6, 0.4, 1.5, 0.12), TM)
        wet = 1 - smooth((Z - (0.8 + W * n1)) / 0.25)
        tint = tint * (1 - 0.45 * wet)[..., None]
        weed = (1 - smooth((Z - (0.32 + W * n1 * 0.7)) / 0.12))[..., None]
        tint = tint * (1 - weed) + tint * np.array([0.42, 0.38, 0.16]) * weed
    elif dw:                             # T134: damp to 0.8 m (dark, glossy, mineral streaks run up it)
        damp = (1 - smooth(Z / 0.8)) * (0.6 + 0.4 * W * np.clip(wsum(waves(rng, 1, 6, 0.3, 1.2, 1.0), TM) + 0.5, 0, 1))
        tint = tint * (1 - 0.55 * damp)[..., None]
        mossy = np.clip(1 - Z / 0.55, 0, 1) * W * np.clip(wsum(waves(rng, 2, 8, 0.2, 0.8, 1.0), TM, Z) + 0.4, 0, 1)
        tint = tint * (1 - 0.6 * dw["damp"] * mossy[..., None]) + tint * np.array([0.45, 0.75, 0.35]) * 0.6 * dw["damp"] * mossy[..., None]
        minr = W * np.clip(wsum(waves(rng, 2, 9, 0.1, 0.45, 1.0), TM, Z) - 0.25, 0, 1) * np.clip(1.3 - Z / 1.6, 0, 1)
        sk = np.array(dw["streak"]) / 0.85
        tint = tint * (1 - 0.9 * minr[..., None]) + tint * sk * 0.9 * minr[..., None]
        wet = damp * dw["damp"]
    else:
        tint = tint * (1 - 0.22 * (1 - smooth(Z / 0.35)))[..., None]
    if cave:                             # T107: darker the further in, near black at the back
        tint = tint * (0.06 + 0.94 * (1 - inside) ** 2.2)[..., None]
    faces = grid_faces(len(ts), nv)
    if door:                             # T134: the reveal shaded (darker over a stair), and the door a hole
        tint = tint * (1 - (0.5 if door[3] == "open" else 0.15 if door[3] == "day" else 0.8) * inside)[..., None]
        fa = np.array(faces)
        faces = fa[~(inside.ravel()[fa] > 0.98).all(1)].tolist()
    mixw = W * np.clip(wsum(waves(rng, 2, 8, 0.8, 2.5, 1.0), TM, Z) + 0.5, 0, 1)
    if jig:
        mixw = mixw + (1 - W) * np.clip(wsum(waves(rgj, 2, 8, 0.8, 2.5, 1.0), S, Z) + 0.5, 0, 1)
        parts.fade["face"] = np.repeat(fade[:, None], nv, 1).ravel()
        parts.ghosts = [(e, float(h[0 if e == 0 else -1])) for e in (0, 1) if not free[e]]
    parts.add("face", V.reshape(-1, 3), faces, "face" if jig else "rock", uv.reshape(-1, 2),
              np.concatenate([tint, wet[..., None]], -1).reshape(-1, 4), mixw.ravel(), "body")

    if cave:                             # T107: the cave's floor, dark earth running in under the arch
        fi = np.nonzero((ts > cave[0] - 0.15) & (ts < cave[1] + 0.15))[0]
        dk = np.linspace(0, 1, 12)
        FXY = P[fi][:, None, :] + N[fi][:, None, :] * ((0.08 - (CAVE_DEEP + 0.5) * dk) / U)[None, :, None]
        ft = np.ones((len(fi), len(dk), 3)) * (0.4 * (1 - dk) ** 2 + 0.03)[None, :, None]
        parts.add("cavefloor", world(FXY[..., 0], FXY[..., 1], 0.006 + 0 * FXY[..., 0], TILE_M).reshape(-1, 3),
                  grid_faces(len(fi), len(dk)), "soil",
                  np.stack([np.repeat(phase[fi][:, None] / 2, len(dk), 1), dk[None, :] * (CAVE_DEEP + 0.5) / U / 2 + 0 * phase[fi][:, None]], -1).reshape(-1, 2),
                  np.concatenate([ft, np.ones((len(fi), len(dk), 1))], -1).reshape(-1, 4), None, "body")
    # the grass edge on top, from the lip back STRIP tiles, fading out to the map's own ground
    lip = XY[:, -1, :] + N * (0.04 / U)
    nk = 8
    dk = np.linspace(0, 1, nk + 1)
    strip = DW_TOP if dw else STRIP
    SXY = lip[:, None, :] - N[:, None, :] * (strip * dk)[None, :, None]
    DK = dk[None, :] + 0 * ts[:, None]
    SZ = h[:, None] + 0.025 * smooth(DK / 0.3) - 0.04 * (1 - DK) ** 6
    an = wsum(waves(rng, 2, 8, 0.15, 0.6, 0.25), (ts * U)[:, None] + 0 * DK, DK * strip * U)
    alpha = np.clip(1 - DK * 2.2 + w[:, None] * an * 0.6, 0, 1) * (gf * tf * fade)[:, None]
    gt = np.ones(DK.shape + (3,)) * np.array([1.0, 1.0, 0.95])
    if dw:                               # T134: the rock's top, dark and broken, fading into the black beyond it
        gt = np.ones(DK.shape + (3,)) * (0.11 * (1 - 0.85 * DK) + 0.42 * np.exp(-DK * 8))[..., None] * np.array(dw["grade"])     # (T191: lit where
        #                                                              it breaks off, so the crest has a thickness and is no paper edge)
        alpha = np.clip(1 - DK * 1.1 + w[:, None] * an * 1.6, 0, 1) ** 1.5 * np.clip(0.55 + 2.0 * an, 0, 1) * fade[:, None]   # broken, never a band
    parts.add("edge", world(SXY[..., 0], SXY[..., 1], SZ, TILE_M).reshape(-1, 3), grid_faces(len(ts), nk + 1),
              "soil" if dw else "grass",
              np.stack([np.repeat(phase[:, None] / 2, nk + 1, 1), -DK * strip / 2], -1).reshape(-1, 2),
              np.concatenate([gt, alpha[..., None]], -1).reshape(-1, 4), None, "top")
    # T99: the turf hangs over the lip and down the face, ragged, the soil under it showing below (the map's own grass
    # and soil photos): the raised ground gives way over the edge, no band that reads as another ground
    along = (ts * U)[:, None]
    rows = len(ts)

    def on_face(zz, out_m):                  # grid xy on the sheet at heights zz (rows, k), out_m in front of it
        fi = np.clip((zz + zb) / (h[:, None] + zb) * (nv - 1), 0, nv - 1)
        a0 = np.floor(fi).astype(int)
        a1, fr = np.minimum(a0 + 1, nv - 1), fi - np.floor(fi)
        r_ = np.arange(rows)[:, None]
        o = off[r_, a0] * (1 - fr) + off[r_, a1] * fr + out_m
        return P[:, None, :] + N[:, None, :] * (o / U)[..., None]
    d1 = TURF[0] + (TURF[1] - TURF[0]) * np.clip(0.5 + w * wsum(waves(rng, 1, 7, 0.25, 1.4, 0.4), ts * U), 0, 1)
    if kit:                              # (its depth uneven too: a roll of one thickness read as a hose; the Caulker, draft 1)
        d1 = d1 * np.clip(0.75 + wsum(waves(np.random.default_rng(seed + 47), 1, 8, 0.18, 0.8, 0.6), ts * U), 0.15, 1.9)
    d2 = d1 + LIP_SOIL[0] + (LIP_SOIL[1] - LIP_SOIL[0]) * np.clip(0.5 + w * wsum(waves(rng, 1, 6, 0.2, 1.0, 0.4), ts * U), 0, 1)
    for name, mat, dd, out_m, shade in (() if dw else (("lipsoil", "soil", d2, 0.012, 0.8), ("turf", "grass", d1, 0.03, 1.0))):
        fk = np.linspace(0, 1, 9)
        DEP = (dd[:, None] + 0.06) * fk[None, :]                    # m below the lip
        ZZ = np.maximum(h[:, None] - DEP, 0.0)
        TXY = on_face(ZZ, out_m + 0.02 * smooth(1 - fk / 0.3)[None, :])
        rag = wsum(waves(rng, 2, 12, 0.03, 0.18, 0.5), along + 0 * DEP, DEP)
        al = np.clip((dd[:, None] - DEP) / 0.05 + 0.4 + rag, 0, 1) * (gf * fade * (tf if name == "turf" else (0.12 if kit else 0.35) + (0.88 if kit else 0.65) * tf))[:, None]
        tn = np.ones(DEP.shape + (3,)) * shade * (1 - 0.25 * smooth(DEP / 0.3))[..., None]
        parts.add(name, world(TXY[..., 0], TXY[..., 1], ZZ + 0.012 * (1 - fk[None, :]), TILE_M).reshape(-1, 3),
                  grid_faces(rows, len(fk)), mat, np.stack([np.repeat(phase[:, None] / 2, len(fk), 1), DEP / U / 2], -1).reshape(-1, 2),
                  np.concatenate([tn, al[..., None]], -1).reshape(-1, 4), None, None)
    fl = spec.get("stair")
    in_flight = (lambda t: fl[0] + 0.5 - 0.3 < t < fl[1] + 0.5 + 0.3) if fl else (lambda t: False)
    if cave:                             # T107: nothing in front of the mouth (the way in)
        in_flight = lambda t: cave[0] - 0.25 < t < cave[1] + 0.25
    if fall:                             # T192: water all along the foot
        in_flight = lambda t: True
    if door:                             # T134: nor in front of a doorway
        in_flight = lambda t: door[0] - 0.2 < t < door[1] + 0.2
    hidx = [i for i in rng.integers(0, rows0, int(T * 9)) + n0 if not (fl and fl[0] - 0.3 < ts[i] < fl[0] + 1.6)
            and gf[i] * tf[i] > 0.5]
    if hidx and not dw:
        hz = h[hidx] - d1[hidx] * rng.uniform(0.6, 1.0, len(hidx))
        q = P[hidx] + N[hidx] * ((np.array([np.interp(z, Z[i], off[i]) for i, z in zip(hidx, hz)]) + 0.035) / U)[:, None]
        hw = world(np.array([N[i][0] for i in hidx]), np.array([N[i][1] for i in hidx]), np.zeros(len(hidx)), TILE_M)
        hw /= np.linalg.norm(hw, axis=1, keepdims=True)
        tufts_and_pinks(parts, rng, world(q[:, 0], q[:, 1], hz, TILE_M), shore, hang=hw)
    # T99: the foot: on land soil, scree and tufts spread half a tile to a tile onto the lower ground and fade into it;
    # in the sea wet stones, a sandy shallow and broken foam. None of it casts a shadow (make(): NOCAST)
    reach = FOOT_REACH[0] + (FOOT_REACH[1] - FOOT_REACH[0]) * np.clip(0.5 + w * wsum(waves(rng, 1, 6, 0.6, 2.5, 0.45), ts * U), 0, 1)
    endfade = np.ones_like(ts)
    for end, x in ((0, ts), (1, T - ts)):
        if fall:
            endfade = 0.0 * endfade
        if free[end]:
            endfade = endfade * smooth((x + 0.05) / 0.7 if kit else x / 1.7)
    sk = np.linspace(0, 1, 9)
    SD = reach[:, None] * sk[None, :]                                # tiles out from the base line
    foot = XY[:, 0, :]
    KXY = foot[:, None, :] + N[:, None, :] * ((Pf - foot) * N).sum(1)[:, None, None] + N[:, None, :] * SD[..., None]
    KXY[:, 0, :] = foot                                               # (from under the face's foot)
    bank = np.zeros(SD.shape)
    if kit and not shore:                # T173: the foot banked with soil, scree and turf, no black strip under the face
        bk = 0.55 + 0.45 * w * np.clip(wsum(waves(np.random.default_rng(seed + 47), 1, 6, 0.5, 2.0, 0.6), ts * U), -1, 1)
        open_ = np.array([in_flight(t) for t in ts])
        for _ in range(12):
            open_ = open_ | np.roll(open_, 1) | np.roll(open_, -1)
        bank = APRON * (bk * endfade * ~open_)[:, None] * (1 - sk[None, :]) ** 1.5
    kn = w[:, None] * wsum(waves(rng, 2, 10, 0.1, 0.6, 0.4), along + 0 * SD, SD * U)
    skirt_uv = np.stack([np.repeat(phase[:, None] / 2, len(sk), 1), SD / 2], -1).reshape(-1, 2)
    if shore:
        al = np.clip((1 - sk[None, :]) * 1.3 - 0.1, 0, 1) * endfade[:, None]      # T108: (kn unused: the material breaks it)
        parts.add("shallows", world(KXY[..., 0], KXY[..., 1], 0.003 + 0 * SD, TILE_M).reshape(-1, 3), grid_faces(rows, len(sk)),
                  "shallows", skirt_uv, np.concatenate([np.ones(SD.shape + (3,)) * 0.8, (al * fade[:, None])[..., None]], -1).reshape(-1, 4))
        fk = 12
        fd = np.linspace(0, 1, fk + 1)
        base = Pf - N * 0.1
        FXY = base[:, None, :] + N[:, None, :] * (0.45 * fd)[None, :, None]
        FD = fd[None, :] + 0 * ts[:, None]
        fn = wsum(waves(rng, 2, 10, 0.12, 0.7, 0.35), along + 0 * FD, FD * 0.5)
        brk = np.clip(0.35 + wsum(waves(rng, 1, 8, 0.2, 1.1, 0.9), along), 0, 1)       # broken into pieces
        fa = np.clip(1.05 - FD * 1.5, 0, 1) * (0.2 + 0.8 * smooth(brk)) * (endfade * fade)[:, None]   # T108: (fn unused)
        parts.add("foam", world(FXY[..., 0], FXY[..., 1], 0.012 + 0 * FD, TILE_M).reshape(-1, 3),
                  grid_faces(rows, fk + 1), "foam", None,
                  np.concatenate([np.ones(FD.shape + (3,)) * np.array([0.8, 0.8, 0.76]), fa[..., None]], -1).reshape(-1, 4))
        for k in range(int(T * 4)):                  # wet stones half in the water
            i = int(rng.integers(0, rows0)) + n0
            out = rng.uniform(0, 1) ** 1.5 * reach[i] * 0.7 + 0.05
            if in_flight(ts[i]) and out < FLIGHT_OUT + 0.2 or rng.random() > endfade[i]:
                continue
            r = (0.06 + 0.22 * rng.random() ** 2) * (1 - 0.5 * out / reach[i])
            rock_lump(parts, rng, "scree", Pf[i] + N[i] * out + np.array([N[i][1], -N[i][0]]) * rng.normal(0, 0.05), r,
                      shore=True)
    else:
        al = np.clip((1 - sk[None, :]) * 1.5 - 0.15, 0, 1) ** 1.3 * (endfade * fade)[:, None]   # T108: (kn unused: the material)
        tn = np.ones(SD.shape + (3,)) * (0.72 + 0.28 * smooth(sk))[None, :, None]       # damp and dark under the face
        if dw:                           # T134: the floor's dust and grit, in the dungeon's own tone
            tn = tn * np.array(dw["scree"]) * 0.8
        if kit:                          # T173: (dry soil, not a dark strip)
            tn = np.ones(SD.shape + (3,)) * (0.9 + 0.1 * smooth(sk))[None, :, None]
        parts.add("skirt", world(KXY[..., 0], KXY[..., 1], 0.004 + bank, TILE_M).reshape(-1, 3), grid_faces(rows, len(sk)),
                  "skirt", skirt_uv, np.concatenate([tn, al[..., None]], -1).reshape(-1, 4))
        if kit:                          # T173: the turf of the ground in front running up over it, in patches
            ag = smooth(sk / 0.22)[None, :] * np.clip((1 - sk[None, :]) * 2.2, 0, 1) * (endfade * fade)[:, None]
            if cave:                     # (the way in is trodden earth)
                ag = ag * (1 - smooth((ts - cave[0] + 0.5) / 0.4) * smooth((cave[1] + 0.5 - ts) / 0.4))[:, None]
            parts.add("apron", world(KXY[..., 0], KXY[..., 1], 0.01 + bank, TILE_M).reshape(-1, 3), grid_faces(rows, len(sk)),
                      "moss", skirt_uv, np.concatenate([np.ones(SD.shape + (3,)), ag[..., None]], -1).reshape(-1, 4))
        for k in range(int(T * 9)):                  # scree, smaller and sparser further out
            i = int(rng.integers(0, rows0)) + n0
            out = rng.uniform(0, 1) ** 1.6 * reach[i] + 0.02
            if in_flight(ts[i]) and (out < FLIGHT_OUT + 0.15 or cave or door) or rng.random() > endfade[i]:
                continue
            r = (0.04 + 0.22 * rng.random() ** 2.4) * (1 - 0.6 * out / reach[i])
            tg_ = np.array([N[i][1], -N[i][0]]) * rng.normal(0, 0.05)
            rock_lump(parts, rng, "scree", Pf[i] + N[i] * (out + r / U * 0.5) + tg_, r)
        ti = [i for i in rng.integers(0, rows0, int(T * 12)) + n0 if rng.random() < endfade[i] and not (cave and in_flight(ts[i])) and not dw]
        to = np.array([rng.uniform(0.15, 1.0) * reach[i] for i in ti])
        tp = Pf[ti] + N[ti] * to[:, None]
        tufts_and_pinks(parts, rng, world(tp[:, 0], tp[:, 1], np.zeros(len(ti)), TILE_M), shore, pinks=0.0)
    # tufts and sea pinks along the top edge
    idx = rng.integers(0, rows0, 0 if dw else int(T * 16)) + n0
    dd = rng.uniform(0.0, 0.07, len(idx))
    ok = (gf * tf)[idx] > 0.5
    dd, idx = dd[ok], idx[ok]                                        # T108
    sp = lip[idx] - N[idx] * dd[:, None]
    lipw = world(sp[:, 0], sp[:, 1], h[idx] + 0.02, TILE_M)
    if kit:                              # T173: the pinks in a clump or two, not beaded along the whole edge
        cl = w[idx] * wsum(waves(np.random.default_rng(seed + 67), 1, 5, 1.6, 4.5, 1.0), ts[idx] * U) > 0.95
        tufts_and_pinks(parts, rng, lipw[~cl], shore, pinks=0.0)
        tufts_and_pinks(parts, rng, lipw[cl], shore, pinks=0.45)
    else:
        tufts_and_pinks(parts, rng, lipw, shore)
    if "wood" in spec:                   # T100: the wooden stair and the jetty in front of the face
        build_wood_stair(parts, rng, *spec["wood"])
    if fl:
        build_flight(parts, rng, *fl, n=round(8 * H_M / H0))
        parts.flight = fl[1] - 1.6 * (fl[1] - fl[0] - LANDING) / (round(8 * H_M / H0) - 1)   # x of its lowest steps
    parts.base = base0
    parts.lip_h = (P, h)
    if jig:
        ghost_faces(parts, spec, base0, T)
        joint_stones(parts, np.random.default_rng(seed + 97), spec, own, h, dims)
    rock_layout(parts, rng, spec, ts, P, N, T, h, w, free, dims, slope)
    if "pitch" in spec:                  # T173: blocks down its ledges, lying where they broke off
        rgq, nms = np.random.default_rng(seed + 67), sorted(dims)
        for q in range(15 if H_M != H0 else 8):
            t = T / 2 + (T / 2 - 0.55) * rgq.uniform(-1, 1)
            lv = (q % 3) / 3 + rgq.uniform(0.0, 0.12)
            nm = nms[int(rgq.integers(len(nms)))]
            k, r, dep, tilt, up = stood(dims, nm, H_M * rgq.uniform(0.16, 0.34), rgq, 0.55)
            i = min(len(ts) - 1, int(np.searchsorted(ts, t)))
            parts.rocks.append((nm, P[i] + N[i] * ((float(slope(t, lv * H_M + 0.02)) - 0.55 * dep) / U + rgq.uniform(-0.06, 0.12)),
                                lv * H_M + up * rgq.uniform(0.3, 0.48), k, rgq.uniform(0, 2 * math.pi), [], tilt, 1.0))
    if kit and not shore and not cave:   # T173: fallen blocks half sunk along the foot, in ones and twos
        rgb, nms, t = np.random.default_rng(seed + 71), sorted(dims), 0.5
        while t < T - 0.35:
            for _ in range(int(rgb.integers(1, 3))):
                nm = nms[int(rgb.integers(len(nms)))]
                k, r, dep, tilt, up = stood(dims, nm, rgb.uniform(0.28, 0.75), rgb, 0.36)
                i = min(len(ts) - 1, int(np.searchsorted(ts, min(T - 0.3, t + rgb.uniform(-0.2, 0.2)))))
                if not in_flight(ts[i]):
                    parts.rocks.append((nm, Pf[i] + N[i] * rgb.uniform(0.12, 0.42), up * rgb.uniform(0.2, 0.36), k,
                                        rgb.uniform(0, 2 * math.pi), [], tilt, 1.0))
            t += rgb.uniform(0.8, 1.7)
    if fall:                             # T192
        parts.fall = (fall, pid.startswith("rapids"), H_M)
        parts.fall_bounds = np.array([world(np.array(x_), np.array(y_), np.array(-zb), TILE_M) for x_ in (-1.0, T) for y_ in (0.5, 5.6)])
        FL.foot_stones(parts, np.random.default_rng(seed + 419), fall, dims, P, N, ts, T, slope, stood, parts.cut, *parts.fall[1:])
    end_heaps(parts, np.random.default_rng(seed + 53), spec, ts, P, N, T, h, free, dims, shore)     # T108 (own rng)
    dressing(parts, rng, spec, ts, P, N, T, h, lip, free, shore, Pf)
    if door:
        build_door(parts, np.random.default_rng(seed + 61), spec)
    for xy, hz, r in parts.rubble:                  # T134: lumps on the lip (lifted from the floor to the top)
        n0 = len(parts.list)
        rock_lump(parts, rng, "rubble", xy, r)
        for e in parts.list[n0:]:
            e[1][:, 2] += hz
    return parts


def build_door(parts, rng, spec):
    """T134: a doorway's built parts (its arched hole is build_cliff's): the arch, a ring of worn voussoirs (the
    opening's broken by its crown: one gone, its neighbours slipped, two fallen below), and a stair's flight in worn
    blocks of the same stone, climbing into the dark ("up") or going down into it ("down": the well's walls and a
    holdout floor in front, so nothing below the floor shows through the game's own)."""
    d0, d1, crown, kind = spec["door"]
    U = parts.unit
    half = (d1 - d0) / 2 * U
    spring = crown - half
    a, b = np.array(spec["path"][0][1], float), np.array(spec["path"][0][2], float)
    tg = (b - a) / np.linalg.norm(b - a)                      # along the face (grid), screen-left to right
    nrm = np.array([-tg[1], tg[0]])                           # out of the face, toward the floor
    wv = lambda g: np.array([TILE_M * (g[0] - g[1]), -TILE_M * (g[0] + g[1]), 0.0])
    unit = lambda v: v / np.linalg.norm(v)
    T3, I3, Z3 = wv(tg) / U, -wv(nrm) / U, np.array([0.0, 0.0, 1.0])     # along, into the wall, up (world)
    cg = a + tg * (d0 + d1) / 2
    C = world(np.array(cg[0]), np.array(cg[1]), np.array(0.0), TILE_M)

    def shade(base, wet=0.2):            # darker the further in (and the deeper down): the dark beyond the door
        def f(V):
            d = (V - C) @ I3
            v = base * (0.03 + 0.97 * np.clip(1 - (d - RECESS * 0.6) / (DOOR_DEEP - RECESS * 0.6), 0, 1) ** 1.8) \
                * np.exp(1.4 * np.minimum(V[:, 2], 0))
            return np.stack([v, v, v * 0.97, np.full(len(V), wet)], 1)
        return f
    n = int(round(math.pi * half / 0.33)) | 1
    key = n // 2
    aw = math.pi * half / n / 2 - 0.012
    ri = half - (0.07 if kind == "day" else 0.0)
    for i in range(n):
        if kind == "open" and i == key + 1:
            continue
        th = math.pi * (1 - (i + 0.5) / n)
        rad = math.cos(th) * T3 + math.sin(th) * Z3
        tan_ = math.sin(th) * T3 - math.cos(th) * Z3
        drop = {key: 0.05, key + 2: 0.1}.get(i, 0.0) if kind == "open" else 0.0
        g = rng.uniform(0.8, 1.0)
        block(parts, rng, "vous", C + Z3 * (spring - drop) + I3 * rng.uniform(-0.015, 0.015) + T3 * rng.uniform(-0.01, 0.01),
              rad, tan_, I3, ri + rng.uniform(-0.012, 0.012), half + RING + rng.uniform(-0.04, 0.03), -aw, aw,
              RECESS - 0.12 + rng.uniform(-0.03, 0.02), DOOR_DEEP - 0.05,
              shade(g) if kind != "open" else [g, g, g * 0.97, 0.15], mat="box", cls="body", chamf=0.03, chip=0.04,
              rough=0.006, step=0.05, ends=0.0, scale=lambda f, r0=half: ((r0 + RING * f) / r0, 1.0))
    if kind == "open":                   # the missing voussoir and a chip of another, fallen below the gap (not solid)
        for j, (tt, out, sz) in enumerate(((d1 - 0.35, -0.15, 1.0), (d1 + 0.15, 0.45, 0.6))):
            yaw = rng.uniform(0, 2 * math.pi)
            ax = math.cos(yaw) * T3 + math.sin(yaw) * I3
            side = np.cross(Z3, ax)
            p = a + tg * tt + nrm * out
            o = world(np.array(p[0]), np.array(p[1]), np.array(0.0), TILE_M)
            g = rng.uniform(0.75, 0.9)
            block(parts, rng, "fallen", o, ax, side, unit(Z3 + side * rng.uniform(-0.25, 0.25)), -RING / 2 * sz, RING / 2 * sz,
                  -0.17 * sz, 0.17 * sz, -0.02, 0.27 * sz, [g, g, g * 0.97, 0.1], mat="box", chamf=0.03, chip=0.05, rough=0.008,
                  step=0.05, ends=0.0)
        cells = []
        for gy in range(-8, 9):
            for gx in range(-8, 9):
                q = np.array([gx, gy], float) - a
                if d0 < q @ tg < d1 and -2.9 < q @ nrm < 0:
                    cells.append((gx, gy))
        parts.door_cells = cells
        return
    sh = shade(0.82, 0.35)
    tread = lambda s0, b0, top: block(parts, rng, "tread", C, I3, -T3, Z3, s0, DOOR_DEEP + 0.05, -half + 0.03, half - 0.03,
                                      b0, top, sh, mat="box", cls="body", chamf=0.025, chip=0.035, rough=0.005,
                                      bulge={1: -0.012}, step=0.06, ends=0.0)
    low = 0.0
    if kind == "day":                    # (lit from its head: the stone keeps its colour all the way in)
        sh = [0.95, 0.95, 0.92, 0.2]
        for sgn in (-1, 1):              # (its sides in courses: the sheet's lining is one photo pulled out over the depth)
            z0 = 0.0
            while z0 < spring - 0.05:
                z1 = min(z0 + rng.uniform(0.26, 0.36), spring) if spring - z0 > 0.45 else spring
                s0 = RECESS - 0.12
                while s0 < DOOR_DEEP - 0.05:
                    s1 = min(s0 + rng.uniform(0.4, 0.75), DOOR_DEEP)
                    g = rng.uniform(0.72, 0.95)
                    block(parts, rng, "jambs", C, I3, T3 * sgn, Z3, s0 + 0.006, s1, ri + rng.uniform(-0.015, 0.012), half + 0.2, z0 + 0.006, z1,
                          [g, g, g * 0.97, 0.15], mat="box", cls="body", chamf=0.025, chip=0.035, rough=0.006, step=0.06, ends=0.0)
                    s0 = s1
                z0 = z1
    if kind in ("up", "day"):            # from a step at the door, up into the dark (T191: or the day)
        k = 0
        while 0.12 + DOOR_GOING * k < DOOR_DEEP - 0.15:
            if kind == "day":            # two or three worn stones a step, no two set quite alike
                cuts = [-half + 0.03] + sorted(rng.uniform(-0.55, 0.55, 1 if k % 2 else 2) * half) + [half - 0.03]
                for e0, e1 in zip(cuts, cuts[1:]):
                    if e1 - e0 > 0.12:
                        g = rng.uniform(0.62, 0.9)
                        block(parts, rng, "tread", C, I3, -T3, Z3, 0.12 + DOOR_GOING * k + rng.uniform(-0.05, 0.05), DOOR_DEEP + 0.05,
                              e0 + 0.008, e1 - 0.008, 0.0, DOOR_RISE * (k + 1) + rng.uniform(-0.03, 0.01), [g, g, g * 0.95, 0.2], mat="box",
                              cls="body", chamf=0.05, chip=0.09, rough=0.014, bulge={1: -0.035}, step=0.045, ends=0.0)
            else:
                tread(0.12 + DOOR_GOING * k, 0.0, DOOR_RISE * (k + 1))
            k += 1
    else:                                # the threshold, then down into the dark
        tread(0.06, -0.3, 0.0)
        s0, k = RECESS + 0.05, 1
        while s0 < DOOR_DEEP - 0.1:
            tread(s0, -DOOR_RISE * k - 0.45, -DOOR_RISE * k)
            s0, k = s0 + DOOR_GOING, k + 1
        low = -DOOR_RISE * k - 0.5
        ss = np.linspace(RECESS - 0.1, DOOR_DEEP + 0.02, 6)
        for sgn in (-1, 1):              # the well's sides below the floor
            V = np.array([C + I3 * s_ + T3 * sgn * half + Z3 * z_ for s_ in ss for z_ in (0.02, low)])
            parts.add("well", V, grid_faces(len(ss), 2), "rock", np.array([[s_ / 2, z_ / 2] for s_ in ss for z_ in (0, 1)]),
                      sh(V), None, "body")
    th = np.linspace(math.pi, 0, 15)     # the black at the back: the arch's shape, down to the well's foot
    ring = [(-half, low)] + [(half * math.cos(t), spring + half * math.sin(t) + 0.04) for t in th] + [(half, low)]
    V = np.array([C + I3 * (DOOR_DEEP + 0.03) + T3 * e_ * 1.03 + Z3 * z_ for e_, z_ in [(0.0, (low + spring) / 2)] + ring])
    if kind == "day":                    # T191: the way out: open sky past the last step, falling on the steps, the jambs and the arch
        V = V + (C + I3 * (DOOR_DEEP + 0.03) + Z3 * spring * 0.9 - V) * 0.12       # (inside the ring: past it, it showed as white specks)
        parts.add("day", V, [[0, i, i + 1] for i in range(1, len(ring))], "day", np.zeros((len(V), 2)), np.ones((len(V), 4)))
        nm = [k for k in sorted(PDIMS) if "fern" in k]
        if nm:                           # one fern at the foot, in the jamb's corner, where the light still reaches
            g = cg + tg * (half + 0.12) / U + nrm * 0.12 / U
            parts.plants.append((nm[int(rng.integers(len(nm)))], g, 0.0, 0.32, rng.uniform(0, 2 * math.pi)))
        return
    parts.add("dark", V, [[0, i, i + 1] for i in range(1, len(ring))], "rock", np.zeros((len(V), 2)),
              np.tile([0.012, 0.012, 0.012, 0.0], (len(V), 1)), None, "body")
    if kind == "up":
        return
    hw = half + 1.3                      # the floor in front of the door, held out (pass 1 only: render_passes)
    V = np.array([C + I3 * s_ + T3 * e_ + Z3 * 0.001 for s_ in (-2.2, 0.06) for e_ in (-hw, hw)])
    parts.add("holdout", V, [[0, 1, 3, 2]], "holdout")


DAY = {"warrens": ((0.86, 0.93, 1.0), 58.0), "hollow": ((0.76, 0.89, 1.0), 40.0)}     # T191: the sky's colour and strength at a stair_day's head


def day_mat(dungeon):
    """T191: the daylight at the head of the way out: light, never a painted white."""
    import bpy
    m = bpy.data.materials.new("day")
    m.use_nodes = True
    nt = m.node_tree
    for nd in list(nt.nodes):
        nt.nodes.remove(nd)
    e = nt.nodes.new("ShaderNodeEmission")
    e.inputs["Color"].default_value = (*DAY[dungeon][0], 1.0)
    e.inputs["Strength"].default_value = DAY[dungeon][1]
    geo, dot, pw, mul, lp, mix = (nt.nodes.new("ShaderNode" + k) for k in ("NewGeometry", "VectorMath", "Math", "Math", "LightPath", "Mix"))
    dot.operation, pw.operation, mul.operation = "DOT_PRODUCT", "POWER", "MULTIPLY"      # it falls out and down the steps, not on the vault
    dot.inputs[1].default_value = (-0.606, -0.606, -0.515)
    pw.inputs[1].default_value, mul.inputs[1].default_value = 3.0, DAY[dungeon][1]
    pw.use_clamp = True
    nt.links.new(geo.outputs["Incoming"], dot.inputs[0])
    nt.links.new(dot.outputs["Value"], pw.inputs[0])
    nt.links.new(pw.outputs[0], mul.inputs[0])
    mix.inputs[3].default_value = 2.2    # (what the camera itself sees of it)
    nt.links.new(lp.outputs["Is Camera Ray"], mix.inputs[0])
    nt.links.new(mul.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], e.inputs["Strength"])
    nt.links.new(e.outputs[0], nt.nodes.new("ShaderNodeOutputMaterial").inputs["Surface"])
    return m


def holdout_mat():
    """T134: a holdout surface: what lies behind it is cut out of the image (the game's own floor shows there)."""
    import bpy
    m = bpy.data.materials.new("holdout")
    m.use_nodes = True
    nt = m.node_tree
    for nd in list(nt.nodes):
        nt.nodes.remove(nd)
    nt.links.new(nt.nodes.new("ShaderNodeHoldout").outputs[0], nt.nodes.new("ShaderNodeOutputMaterial").inputs["Surface"])
    return m


def dressing(parts, rng, spec, ts, P, N, T, h, lip, free, shore, Pf):
    """T93e: low shrubs on the lip (kept under the feet of a hero standing behind it), bushes and ferns at a land
    face's foot, creepers down the land faces, barnacles and wrack on the shore faces (laid later by drape())."""
    tg = np.stack([N[:, 1], -N[:, 0]], 1)
    stair = (spec["stair"][0] + 0.2, spec["stair"][1] + 0.9) if "stair" in spec else None
    if "wood" in spec:                   # T100: no shrub on the lip under the wooden landing (nothing else cleared)
        stair = (spec["wood"][0] + 0.5, spec["wood"][0] + 0.5)
    if "cave" in spec:                   # T107: no bush or creeper across the mouth
        stair = (spec["cave"][0] - 0.3, spec["cave"][1] + 0.3)
    if "fall" in spec:                   # T192: nor over the water
        stair = (spec["fall"]["water"][0] - 0.4, spec["fall"]["water"][1] + 0.4)
    if "door" in spec:                   # T134: no root across a doorway
        stair = (spec["door"][0] - 0.3, spec["door"][1] + 0.3)
    idx = lambda t: min(len(ts) - 1, int(np.searchsorted(ts, t)))
    clear = lambda t: not (stair and stair[0] < t < stair[1])
    top = (stair[0] - 0.9, stair[0] + 1.6) if stair and "door" not in spec else None          # T99: the flight's top, where it meets the lip
    if "fall" in spec:
        top = stair
    inner = lambda t: not (top and top[0] < t < top[1]) and t > (1.0 if free[0] else 0.1) and t < T - (1.0 if free[1] else 0.1)
    lipk = sorted(k for k in PDIMS if not k.startswith(("plant_fern", "plant_shrub_sorrel")))   # T108: (sorrel: ~5 cm
    footk = sorted(k for k in PDIMS if not k.startswith("plant_shrub_sorrel"))                # leaves, blown up black)
    dwk = spec.get("dw")
    if dwk:                              # T134: no shrubs in a dungeon: roots from the lip, below
        lipk = footk = []
    if lipk:
        t = rng.uniform(0.2, 0.9)
        while t < T:
            i = idx(t)
            if inner(t) and (not shore or h[i] > 2.0):          # T108: no shrub where a shore lip meets the sea
                parts.plants.append((lipk[int(rng.integers(len(lipk)))], lip[i] - N[i] * rng.uniform(0.0, 0.08),
                                     h[i] - 0.05, rng.uniform(0.22, 0.4), rng.uniform(0, 2 * math.pi)))
            t += rng.uniform(0.8, 1.8)
        t = rng.uniform(0.0, 0.8)
        while t < T and not shore and "fall" not in spec:
            i = idx(t)
            if clear(t) and rng.random() < 0.75:
                for _ in range(int(rng.integers(1, 4))):
                    parts.plants.append((footk[int(rng.integers(len(footk)))], Pf[i] + N[i] * rng.uniform(0.12, 0.5)
                                         + tg[i] * rng.normal(0, 0.2), 0.0, rng.uniform(0.3, 0.85), rng.uniform(0, 2 * math.pi)))
            t += rng.uniform(0.9, 2.0)
    for _ in range(int(T * (2.6 if not shore else 0) * (1.0 if dwk else 1.0))):            # creepers from the lip down the face
        t = rng.uniform(0, T)
        if inner(t) and rng.random() < 0.75:
            i = idx(t)
            if clear(t):
                parts.strands.append(("root" if dwk else "creeper", P[i], N[i], tg[i], h[i] - 0.03,
                                      rng.uniform(0.5, 0.62 * h[i]) * (1.3 if dwk else 1.0)))
    for _ in range(int(T * 3) if dwk else 0):                      # T134: rubble fallen on the lip, over the broken top
        t = rng.uniform(0.7, max(0.8, T - 0.7))
        i = idx(t)
        parts.rubble.append((lip[i] - N[i] * rng.uniform(0.02, 0.3), h[i], rng.uniform(0.05, 0.15)))
    for _ in range(int(T * (14 if shore else 0))):                 # barnacle patches in the splash zone
        t = rng.uniform(0, T)
        if clear(t):
            i = idx(t)
            parts.strands.append(("barnacle", P[i], N[i], tg[i], rng.uniform(0.25, 0.95), 0.1))
    for _ in range(int(T * (16 if shore else 0))):                 # wrack hanging at the foot
        t = rng.uniform(0, T)
        if clear(t):
            i = idx(t)
            parts.strands.append(("weed", P[i], N[i], tg[i], rng.uniform(0.1, 0.62), rng.uniform(0.1, 0.28)))


def rock_layout(parts, rng, spec, ts, P, N, T, h, w, free, dims, slope=lambda t, z: 0.0):
    """Scanned rocks along a face: three tiers, big low and smaller up, a few outcrops above the lip away from
    the joins, nothing across a join plane but the shared JOIN_STONES, nothing in front of a stair."""
    U = parts.unit
    names = sorted(dims)
    hat = lambda t: float(np.interp(t, ts, h))

    def at(t):
        i = min(len(ts) - 1, int(np.searchsorted(ts, t)))
        return P[i], N[i], w[i]
    lo, hi = (-9.0 if free[0] else 0.05), (T + 9.0 if free[1] else T - 0.05)
    stair = None
    if "stair" in spec:                              # its x range, as distances along the run (t = x + .5)
        stair = (spec["stair"][0] + 0.5 - 0.3, spec["stair"][1] + 0.5 + 0.3)
        nfl = round(8 * H_M / H0)
        over = lambda t0, t1: max(flight_z(t, *spec["stair"], nfl) for t in np.linspace(t0 - 0.3, t1 + 0.3, 12)) + 1.9
        under = lambda t0, t1: min(flight_z(t, *spec["stair"], nfl) if stair[0] < t < stair[1] else 99.0
                                   for t in np.linspace(t0 - 0.2, t1 + 0.2, 12)) - 1.3 * H_M / nfl
    tiers = TIERS if H_M == H0 else TIERS_TALL           # T93e
    if spec.get("dw"):                                   # T134: a wall of coursed, broken stone: smaller blocks
        tiers = [(0.0, (0.75, 1.1), (-0.15, 0.1)), (0.34, (0.6, 0.9), (-0.3, -0.02)), (0.62, (0.5, 0.8), (-0.38, -0.08))]
    cave = spec.get("cave")
    door = spec.get("door")
    arcs = arc_ranges(spec)                              # T108: in a corner only the round scan, no wider than 0.55
    in_arc = lambda t: any(a - 0.5 < t < b + 0.5 for a, b in arcs)   # tiles (rock_07 there made a slab shelf)
    roundest = max(names, key=lambda n: min(dims[n]) / max(dims[n]))
    for ti, (zf, (h0, h1), (f0, f1)) in enumerate(tiers):
        t = 0.0
        while t < T:
            nm = names[int(rng.integers(len(names)))]
            if in_arc(t) and spec.get("dw"):
                nm = roundest
            dx, dy, dz = dims[nm]
            hc = hat(min(T, t + 0.3))
            hgt = rng.uniform(h0, h1) * hc / H_M
            k = hgt / dz
            r = max(dx, dy) / 2 * k / U
            if in_arc(t) and r > 0.55:
                k, hgt, r = k * 0.55 / r, hgt * 0.55 / r, 0.55
            tc = t + r * 0.9
            z0 = zf * hat(min(T, tc)) - 0.12 * hgt
            outcrop = False
            if ti == len(tiers) - 1 and at(min(T, tc))[2] > 0.9 and rng.random() < 0.3:   # an outcrop above the lip
                top = hat(tc) + rng.uniform(0.5, 1.4)
                if spec.get("dw"):                        # T191: a stone or two standing proud, not a spike behind a set piece
                    top = hat(tc) + 0.22 * (top - hat(tc))
                k2 = (top - z0) / dz
                if tc + max(dx, dy) / 2 * k2 / U < hi and tc - max(dx, dy) / 2 * k2 / U > lo:
                    k, r, outcrop = k2, max(dx, dy) / 2 * k2 / U, True
            if not outcrop:                               # an ordinary rock stays under the top edge
                hgt = min(hgt, hat(min(T, tc)) - z0 - 0.08)
                k = hgt / dz
            fwd = 0.0
            if stair and tc + r > stair[0] and tc - r < stair[1] and z0 < over(tc - r, tc + r):
                top = under(tc - r, tc + r)                    # T99: under the flight, brought forward to its front
                hgt = min(hgt, top - z0)
                k, fwd = hgt / dz, FLIGHT_OUT * U - 0.12
            if T < 3 and tc + r > hi and not outcrop and fwd == 0.0 and (hi - t) / 1.9 > 0.2:   # T108: a short run's
                q = (hi - t) / 1.9 / r                                                           # stones fit it
                k, hgt, r = k * q, hgt * q, r * q
                tc = t + r * 0.9
            if hgt < 0.3 or tc - r < lo or tc + r > hi or (cave and tc + 0.55 * r > cave[0] and tc - 0.55 * r < cave[1]
                                                           and z0 < cave[2] - 0.35) or (   # T107: the arch kept open
                    door and tc + 0.55 * r > door[0] - 0.12 and tc - 0.55 * r < door[1] + 0.12):    # T134: and the door's
                t += 0.25
                continue
            Pc, Nc, _ = at(tc)
            half = (dx + dy) / 4 * k / U
            fwd += float(slope(tc, z0 + 0.45 * hgt))                # T173: on a pitch the stones lie along its slope
            back = [(Pc + Nc * (float(slope(tc, z0 + 0.45 * hgt)) - RECESS - 0.15) / U, Nc, True)]   # cut just behind the sheet: relief on the face only
            parts.rocks.append((nm, Pc + Nc * ((rng.uniform(f0, f1) + fwd) / U - half), z0, k, rng.uniform(0, 2 * math.pi), back,
                                (rng.uniform(-0.2, 0.2), rng.uniform(-0.2, 0.2))))
            t = tc + r * (rng.uniform(0.4, 0.62) if H_M == H0 else rng.uniform(0.3, 0.48))   # packed: each overlaps the last
    if stair:          # T99 round 6: the plinth under the flight dressed in scanned boulders (owner: "softened")
        t = stair[0] + 0.15
        while t < stair[1] - 0.1:
            top = under(t - 0.2, t + 0.2)
            z0 = -0.08 if rng.random() < 0.55 else rng.uniform(0.15, 0.45) * max(top, 0.0)
            hgt = min(rng.uniform(0.55, 1.25), top - z0)
            if hgt >= 0.3:
                nm = names[int(rng.integers(len(names)))]
                dx, dy, dz = dims[nm]
                k = hgt / dz
                Pc, Nc, _ = at(t)
                parts.rocks.append((nm, Pc + Nc * ((FLIGHT_OUT * U + rng.uniform(-0.08, 0.08)) / U - (dx + dy) / 4 * k / U),
                                    z0, k, rng.uniform(0, 2 * math.pi), [(Pc - Nc * (RECESS + 0.15) / U, Nc, True)],
                                    (rng.uniform(-0.2, 0.2), rng.uniform(-0.2, 0.2))))
            t += rng.uniform(0.14, 0.28)


def join_frame(spec, e):
    """T173: a join's point, the direction along the face there (screen-left to right) and outward, in grid terms."""
    sg = spec["path"][0 if e == 0 else -1]
    a, b = np.array(sg[1], float), np.array(sg[2], float)
    d = (b - a) / np.linalg.norm(b - a)
    return (a if e == 0 else b), d, np.array([-d[1], d[0]])


def ghost_faces(parts, spec, base0, T):
    """T173: past each join the neighbour's face, two tiles of it, unseen by the camera: without it the light came in at
    the open end, so every join was brighter than the rock either side of it."""
    for e, hj in parts.ghosts:
        J, d, n = join_frame(spec, e)
        sg = -1 if e == 0 else 1
        g0, g1 = J + d * sg * 0.01, J + d * sg * 2.0
        back = -RECESS - LEAN * hj - 0.6                 # (behind the sheet's own dissolving end)
        q = [(g0, -0.6, 0.0), (g1, -0.6, 0.0), (g1, back, hj - 0.02), (g0, back, hj - 0.02)]
        V = np.array([world(*(c + n * o / parts.unit), z, TILE_M) for c, o, z in q])
        parts.add("ghost", V, [[0, 1, 2, 3]], "box")


def stood(dims, nm, hgt, rng, rmax, lying=False):
    """T173: a scan turned any way up: (scale, half-width in tiles, half-depth m, tilt, height m) for a height hgt, no wider
    than rmax tiles either side; its place is its centre (make_rocks' stood stones)."""
    dx, dy, dz = dims[nm]
    if rng.random() < 0.5 and not lying:
        tx, up, wide = math.pi / 2, dy, max(dx, dz)
    else:
        tx, up, wide = 0.0, dz, max(dx, dy)
    k = min(hgt / up, 2 * rmax * TILE_M * math.sqrt(2) / wide)
    return k, wide / 2 * k / (TILE_M * math.sqrt(2)), wide / 2 * k, (tx + rng.uniform(-0.25, 0.25), rng.uniform(-0.25, 0.25)), up * k


def joint_stones(parts, rng, spec, own, h, dims):
    """T173: whole stones across each join this piece owns, coursed from foot to lip, the courses' middles to one side and
    the other of it: the variant's own, never the same at the next join."""
    U, names = parts.unit, sorted(dims)
    for e in own:
        J, d, n = join_frame(spec, e)
        hj, past = float(h[0 if e == 0 else -1]), (-1 if e == 0 else 1)
        rows_ = ((0.14, 0.34, 0.16), (0.36, 0.29, 0.02), (0.58, 0.26, -0.12), (0.79, 0.22, -0.22)) if hj > 1.5 * H0 else (
            (0.24, 0.52, 0.12), (0.66, 0.4, -0.12))
        side = 1 if rng.random() < 0.5 else -1
        for zc, share, front in rows_:
            for q in (0, 1):                             # one across the join, a smaller one beside it
                hgt = hj * share * rng.uniform(0.9, 1.25) * (1.0 if q == 0 else 0.7)
                nm = names[int(rng.integers(len(names)))]
                k, r, dep, tilt, up = stood(dims, nm, hgt, rng, 0.6 if q == 0 else 0.42)
                at = side * rng.uniform(0.08, 0.3) if q == 0 else -side * (r + rng.uniform(0.15, 0.4))
                at = min(at, 0.93 - r)                   # tiles past the join: within the column the front piece draws
                z = min(hj * (zc + rng.uniform(-0.04, 0.04)), hj - 0.06 - up / 2)
                c = J + d * past * at + n * (front + rng.uniform(-0.05, 0.05) - dep * 0.8) / U
                parts.rocks.append((nm, c, z, k, rng.uniform(0, 2 * math.pi), [(J - n * (RECESS + 0.2) / U, n, True)], tilt, 1.0))
            side = -side


def arc_ranges(spec):
    """T108: the stretches of a piece's run (distance along it, tiles) that are corner arcs."""
    acc, arcs = 0.0, []
    for sg in spec["path"]:
        L = float(np.linalg.norm(np.subtract(sg[2], sg[1]))) if sg[0] == "line" else abs(math.radians(sg[4] - sg[3])) * sg[2]
        if sg[0] == "arc" and abs(sg[4] - sg[3]) > 60:       # (T173: a bend is no corner)
            arcs.append((acc, acc + L))
        acc += L
    return arcs


def end_heaps(parts, rng, spec, ts, P, N, T, h, free, dims, shore):
    """T108: corners and free ends break their lines: fallen stone (the round scan, tumbled) down a free end's slope
    and just past it, and at a corner's foot; tufts round them on land, wrack on them in the sea."""
    U = parts.unit
    names = sorted(dims)
    roundest = max(names, key=lambda n: min(dims[n]) / max(dims[n]))
    dx, dy, dz = dims[roundest]
    sc = (H_M / H0) ** 0.75
    stones = []                                          # (centre grid xy, outward normal, height m, cut behind the sheet)
    kit = not spec.get("dw")
    if kit:
        end_falls(parts, rng, ts, P, N, T, h, free, dims, shore)
    for end in (0, 1) if not kit else ():
        if not free[end]:
            continue
        i0 = 0 if end == 0 else len(ts) - 1
        Ne, din = N[i0], np.array([N[i0][1], -N[i0][0]]) * (1 if end == 0 else -1)
        for _ in range(int(rng.integers(5, 9))):
            d = rng.uniform(-0.3, 1.6)                   # tiles in from the end (< 0: just past it)
            hgt = rng.uniform(0.3, 0.72) * sc * (1.25 if 0.3 < d < 1.2 else 0.8)
            out = rng.uniform(-0.05, 0.45) + (dx + dy) / 4 * hgt / dz / U * 0.6
            stones.append((P[i0] + din * d + Ne * out, Ne, hgt, d > 0.15))
        for _ in range(int(rng.integers(3, 5)) if H_M != H0 else 2):   # lodged up the slope, standing proud of it
            d = rng.uniform(0.25, 1.5)
            i = int(np.clip(np.searchsorted(ts, (d if end == 0 else T - d)), 0, len(ts) - 1))
            z0 = float(h[i]) * rng.uniform(0.25, 0.6)
            hgt = max(0.3, float(h[i]) * 1.08 - z0) * rng.uniform(0.85, 1.1)
            stones.append((P[i0] + din * d + Ne * ((dx + dy) / 4 * hgt / dz / U * 0.35), Ne, hgt, True, z0))
    for a, b in arc_ranges(spec) if kit else ():         # T173: a corner's stones mixed, coursed like a join's, none
        rows_ = ((0.13, 0.3), (0.33, 0.27), (0.54, 0.25), (0.76, 0.24)) if H_M != H0 else ((0.22, 0.48), (0.64, 0.42))   # its
        lean = 1 if rng.random() < 0.5 else -1                                                              # whole height
        for q, (zc, share) in enumerate(rows_):
            for big in (True, False):
                i = int(np.clip(np.searchsorted(ts, (a + b) / 2 + lean * (0.12 if big else -0.42) * (b - a)
                                                + rng.uniform(-0.08, 0.08)), 0, len(ts) - 1))
                nm = roundest if big and q == 0 else names[int(rng.integers(len(names)))]
                k, r, dep, tilt, up = stood(dims, nm, float(h[i]) * share * rng.uniform(1.0, 1.3) * (1.0 if big else 0.7),
                                            rng, 0.58 if big else 0.4)
                z = min(float(h[i]) * zc, float(h[i]) - 0.05 - up / 2)
                parts.rocks.append((nm, P[i] + N[i] * ((0.12 - 0.1 * q - 0.75 * dep) / U), z, k, rng.uniform(0, 2 * math.pi), [], tilt, 1.0))
            lean = -lean
        for _ in range(int(rng.integers(3, 6))):
            i = int(np.clip(np.searchsorted(ts, rng.uniform(a, b)), 0, len(ts) - 1))
            hgt = rng.uniform(0.25, 0.5) * sc
            stones.append((P[i] + N[i] * (rng.uniform(0.15, 0.5) + (dx + dy) / 4 * hgt / dz / U * 0.6), N[i], hgt, True))
    for a, b in arc_ranges(spec) if not kit else ():
        for q in range(3 if H_M != H0 else 1):        # T108 (art lead: a chimney): stones up the corner, the top one
            i = int(np.clip(np.searchsorted(ts, rng.uniform(a + 0.2 * (b - a), b - 0.2 * (b - a))), 0, len(ts) - 1))
            z0 = float(h[i]) * (0.18 + 0.3 * q) + rng.uniform(-0.15, 0.15)            # over the lip, leaning out
            hgt = (float(h[i]) * 1.06 - z0 if q == 2 else rng.uniform(1.0, 1.5) * sc) * rng.uniform(0.95, 1.12)
            stones.append((P[i] + N[i] * ((dx + dy) / 4 * hgt / dz / U * 0.3 - 0.05 * q), N[i], hgt, True, z0))
        for _ in range(int(rng.integers(2, 4))):
            i = int(np.clip(np.searchsorted(ts, rng.uniform(a, b)), 0, len(ts) - 1))
            hgt = rng.uniform(0.3, 0.62) * sc
            stones.append((P[i] + N[i] * (rng.uniform(0.15, 0.5) + (dx + dy) / 4 * hgt / dz / U * 0.6), N[i], hgt, True))
    cave = spec.get("cave")
    if cave:                             # T107d (art lead: "scree at the foot"): stone fallen from the broken shoulder
        for _ in range(int(rng.integers(7, 10))):
            i = int(np.clip(np.searchsorted(ts, rng.uniform(cave[0] - 2.6, cave[0] - 0.3)), 0, len(ts) - 1))
            hgt = rng.uniform(0.25, 0.75) * sc
            stones.append((P[i] + N[i] * (rng.uniform(0.05, 0.75) + (dx + dy) / 4 * hgt / dz / U * 0.6), N[i], hgt, True))
        jambs = len(stones)              # T107d (owner on draft 4: "the inside of the cave mouth still appears to show
        for t, out, hgt in ((cave[0] - 0.12, 0.12, 0.62), (cave[1] + 0.12, 0.1, 0.5)):   # the mesh"; on draft 5's boulders
            i = int(np.clip(np.searchsorted(ts, t), 0, len(ts) - 1))         # in it: "it now doesnt work as an entrance"):
            stones.append((P[i] + N[i] * out, N[i], hgt, True))             # draft 6, a small stone tight against each
    for k, (c, n, hgt, cut, *zb) in enumerate(stones):                     # jamb, outside it: the mouth wide and open
        if cave and k < jambs:                           # T107: no fallen stone across the mouth
            tc, rad = float(np.dot(c - P[0], [N[0][1], -N[0][0]])), (dx + dy) / 4 * hgt / dz / U
            if tc + rad > cave[0] - 0.2 and tc - rad < cave[1] + 0.2:
                continue
        back = [(c - n * ((dx + dy) / 4 * hgt / dz / U + (RECESS + 0.15) / U), n, True)] if cut else []
        parts.rocks.append((roundest, c, zb[0] if zb else -0.12 * hgt, hgt / dz, rng.uniform(0, 2 * math.pi), back,
                            (rng.uniform(-0.35, 0.35), rng.uniform(-0.35, 0.35))))
        tg = np.array([n[1], -n[0]])
        if shore:
            for _ in range(int(rng.integers(2, 5))):
                parts.strands.append(("weed", c, n, tg, rng.uniform(0.12, 0.5) * min(1.0, hgt), rng.uniform(0.1, 0.25)))
        elif not spec.get("dw"):         # (T134: no tufts in a dungeon)
            ring = [c + np.array([math.cos(q), math.sin(q)]) * (dx + dy) / 4 * hgt / dz / U * rng.uniform(0.9, 1.3)
                    for q in rng.uniform(0, 2 * math.pi, 5)]
            tufts_and_pinks(parts, rng, np.array([world(np.array(q[0]), np.array(q[1]), np.array(0.0), TILE_M) for q in ring]),
                            False, pinks=0.1)


def end_falls(parts, rng, ts, P, N, T, h, free, dims, shore):
    """T173: a free end's stone: at each fall a block or two with its top at the ledge it holds up, lying lower toward
    the end, then tumbled stones and scree out past it onto the slope, tufts among them."""
    U, names, tall = parts.unit, sorted(dims), H_M != H0
    for end in (0, 1):
        if not free[end]:
            continue
        i0 = 0 if end == 0 else len(ts) - 1
        Ne, din = N[i0], np.array([N[i0][1], -N[i0][0]]) * (1 if end == 0 else -1)
        hx = lambda x: float(np.interp(x if end == 0 else T - x, ts, h))
        last = 0.0
        for at, lv in FALLS[tall]:
            top = hx(at + 0.2)
            for q in range(2):
                nm = names[int(rng.integers(len(names)))]
                hgt = (top - last) * (rng.uniform(1.0, 1.3) if q == 0 else rng.uniform(0.6, 0.9)) + 0.12
                k, r, dep, tilt, up = stood(dims, nm, hgt, rng, 0.5 if q == 0 else 0.36, lying=lv == 1.0)
                x = at + (rng.uniform(-0.04, 0.1) if q == 0 else rng.uniform(0.2, 0.42))
                z = (top + 0.05 if q == 0 else top - rng.uniform(0.25, 0.6) * (top - last)) - up / 2
                c = P[i0] + din * x + Ne * (rng.uniform(-0.05, 0.12) - 0.75 * dep + 0.25 * (1 - lv)) / U
                back = [(P[i0] + Ne * (-(RECESS + 0.45) / U), Ne, True)] if x > 0.3 else []
                parts.rocks.append((nm, c, max(z, up * 0.3), k, rng.uniform(0, 2 * math.pi), back, tilt, 1.0))
                z -= up / 2                                      # (a stone too short for its fall hung in the air: more under it,
                while z > last - 0.05 and z > 0.1:               # down to the ledge below)
                    nm = names[int(rng.integers(len(names)))]
                    k, r, dep, tilt, up = stood(dims, nm, max(0.4, z - last + 0.2), rng, 0.52 if q == 0 else 0.4)
                    c2 = P[i0] + din * (x + rng.uniform(-0.06, 0.1)) + Ne * (rng.uniform(0.0, 0.15) - 0.75 * dep + 0.25 * (1 - lv)) / U
                    parts.rocks.append((nm, c2, max(z + 0.12 - up / 2, up * 0.3), k, rng.uniform(0, 2 * math.pi), back, tilt, 1.0))
                    z -= max(0.2, up - 0.12)
            last = top
        spots = []
        for q in range(9 if tall else 6):                # tumbled: smaller and sparser further down the slope
            x = 0.55 - 1.5 * rng.random() ** 1.3
            nm = names[int(rng.integers(len(names)))]
            k, r, dep, tilt, up = stood(dims, nm, rng.uniform(0.2, 0.55) * (1.25 if tall else 1.0) * (0.55 + 0.45 * (x + 0.95) / 1.5),
                                        rng, 0.4)
            c = P[i0] + din * x + Ne * (rng.uniform(-0.3, 0.55) if x < 0.1 else rng.uniform(0.05, 0.6))
            parts.rocks.append((nm, c, up * rng.uniform(0.18, 0.36), k, rng.uniform(0, 2 * math.pi), [], tilt, 1.0))
            spots.append((c, r))
        for q in range(26 if tall else 18):
            x = 0.7 - 1.9 * rng.random() ** 1.2
            c = P[i0] + din * x + Ne * (rng.normal(0.1, 0.32) if x < 0.1 else rng.uniform(0.05, 0.7))
            rock_lump(parts, rng, "scree", c, 0.03 + 0.12 * rng.random() ** 2, shore=shore)
        for c, r in spots:
            if shore:
                for _ in range(2):
                    parts.strands.append(("weed", c, Ne, np.array([Ne[1], -Ne[0]]), rng.uniform(0.1, 0.4), rng.uniform(0.1, 0.25)))
                continue
            ring = [c + np.array([math.cos(q), math.sin(q)]) * r * rng.uniform(0.9, 1.35) for q in rng.uniform(0, 2 * math.pi, 5)]
            tufts_and_pinks(parts, rng, np.array([world(np.array(q[0]), np.array(q[1]), np.array(0.0), TILE_M) for q in ring]),
                            False, pinks=0.05)


def flight_z(t, xa, xb, n):
    """T99: the tread height (m) over a flight's x range at distance t along its run (t = x + .5); 0 off it."""
    x = t - 0.5
    if x < xa or x > xb:
        return 0.0
    go = (xb - xa - LANDING) / (n - 1)
    k = 0 if x < xa + LANDING else min(n - 1, 1 + int((x - xa - LANDING) / go))
    return H_M * (n - k) / n


def scan_image(kind="diff"):
    """T99 (owner, draft rounds 4-6: "the same texture as the surrounding rocks", "the rest of the cliff being a
    continuous dappled texture"): the scans' own stone, a clean stretch of boulder_01's photo (the bottom of its atlas:
    one run of rock, cracks and lichen, no seams; PATCH_UV), as granite_image() takes the quay's stone from one slab's
    middle; kind "diff" or "nor_gl". The cliffs' sheet wears it, greyed and toned like the scans by dress/set_tone."""
    out = os.path.join(HERE, ".cache", "scan_patch_%s.png" % kind)
    if not os.path.exists(out):
        src = os.path.join(HERE, ".cache", "ph_models", "boulder_01", "textures", "boulder_01_%s_1k.jpg" % kind)
        if not os.path.exists(src):                          # (a fresh clone, no library built yet)
            props3d.fetch("boulder_01")
        Image.open(src).convert("RGB").crop((20, 650, 820, 1000)).save(out)
    return out


PATCH_UV = (0.03, 0.78, 0.03, 0.36)    # boulder_01's atlas: its clean stretch of rock (u0, u1, v0, v1; scan_image)


def make_flight(parts, kind, rng):
    """T99 round 5: each step of a flight carved from a scan: boulder_01 (its own material, dressed and toned like every
    scan) stretched over the step's box, cut flat at its tread and its riser, each cut capped and given UVs
    in a clean stretch of the same scan's photo (PATCH_UV), so the stair is cut from the rock around it. Not in the
    rays: the footprint walks the steps' boxes (build_flight's parts.extra). The scans' cut outlines are not closed
    loops (holes, seams), so each cut gets an explicit flat cap of the step's box."""
    import bpy
    import bmesh
    from mathutils import Matrix, Vector
    blend, _ = lib_path(kind)
    with bpy.data.libraries.load(blend, link=False) as (src, dst):
        dst.objects = [n for n in src.objects if n.startswith("scan_boulder_01")]
    lib = sorted(dst.objects, key=lambda o: -len(o.data.polygons))
    U, tm = parts.unit, TILE_M
    a = 1 / math.sqrt(2)
    R4 = Matrix(((a, -a, 0, 0), (-a, -a, 0, 0), (0, 0, 1, 0), (0, 0, 0, 1)))   # grid x, y (m) -> Blender world
    tri = lambda x: 1 - abs((x % 2.0) - 1)
    u0, u1, v0, v1 = PATCH_UV
    for i, (x0, x1, y0, y1, z0, z1) in enumerate(parts.flight_boxes):
        src_ = lib[int(rng.integers(len(lib)))]
        me = src_.data.copy()
        me.transform(Matrix.Rotation(int(rng.integers(4)) * math.pi / 2 + rng.uniform(-0.12, 0.12), 4, "Z"))
        co = np.empty(len(me.vertices) * 3)
        me.vertices.foreach_get("co", co)
        co = co.reshape(-1, 3)
        lo, hi = co.min(0), co.max(0)
        me.transform(Matrix.Translation(Vector((-(lo[0] + hi[0]) / 2, -(lo[1] + hi[1]) / 2, -lo[2]))))
        ext = hi - lo
        sx, sy = (x1 - x0) * U * 1.35 / ext[0], (y1 - y0) * U * 1.3 / ext[1]
        sz = 2 * (z1 - z0 + 0.08) / ext[2]                  # its middle (where it is widest) at the tread
        c = world(np.array((x0 + x1) / 2 - 0.08), np.array((y0 + y1) / 2), np.array(0.0), tm)
        me.transform(Matrix.Translation(Vector((float(c[0]), float(c[1]), z0 - 0.08))) @ R4
                     @ Matrix.Diagonal((sx, -sy, sz, 1.0)))          # (the mirror undoes R4's, so normals stay out)
        bm = bmesh.new()
        bm.from_mesh(me)
        uvl = bm.loops.layers.uv.active
        gx_dir = Vector((a, -a, 0.0))
        gy_dir = Vector((-a, -a, 0.0))
        yf2 = y1 - 0.03                  # (the outer side is the scan's own rock: only the tread and the riser are cut)
        CH = 0.13                        # T108: the nosing's corner cut away (m), inside the rounded cap laid over it
        n45 = (gx_dir + Vector((0.0, 0.0, 1.0))).normalized()
        for co_, no_ in (((0, 0, z1), (0, 0, 1)), (tuple(world(np.array(x1), np.array(0.0), np.array(0.0), tm)), tuple(gx_dir)),
                         ((0, 0, 0), (0, 0, -1)), (tuple(world(np.array(x1), np.array(0.0), np.array(z1 - CH), tm)), tuple(n45))):
            bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=co_, plane_no=no_,
                                   clear_outer=True)
        # T108 (the art lead: a voxel stair): one cap over the tread, the nosing and the riser, in the scan's material,
        # its UVs in the clean stretch of the same photo: the nosing rounded (its radius wandering along it) and
        # chipped, a hollow worn in the tread's middle, the riser a little uneven
        zr = z0
        ny, yy = 9, np.linspace(0, 1, 9)
        ph = rng.uniform(0, 6.3, 3)
        rn = 0.035 + 0.04 * (0.5 + 0.5 * np.sin(yy * rng.uniform(4, 9) + ph[0]))
        chip = (0.045 if rng.random() < 0.45 else 0.025) * np.clip(np.sin(yy * rng.uniform(5, 14) + ph[1]) * 2.2 - 1.0, 0, 1)
        slope = rng.uniform(0.0, 0.04)                  # the tread worn lower at its front (m)
        grid = []
        for jy in range(ny):
            y, r_ = y0 + (yf2 - y0) * yy[jy], rn[jy] / U
            row = []
            for x in np.linspace(x0 + 0.02, x1 - r_, 9):
                f = (x - x0) / max(1e-6, x1 - x0)
                hol = 0.022 * math.exp(-((yy[jy] - 0.45) / 0.3) ** 2) * math.sin(math.pi * min(1.0, f)) ** 1.5
                row.append((x, y, z1 - hol - slope * min(1.0, f) ** 2 + 0.004 * math.sin(x * 37 + y * 23 + ph[2])))
            for a in np.linspace(math.pi / 2, 0, 7)[1:]:
                d = rn[jy] - chip[jy]
                row.append((x1 - r_ + d / U * math.cos(a), y, z1 - slope - rn[jy] + d * math.sin(a)))
            for z in np.linspace(z1 - slope - rn[jy], zr, 6)[1:]:
                row.append((x1 + 0.004 / U * (0.5 + 0.5 * math.sin(z * 29 + y * 17)), y, z))
            grid.append(row)
        nc = len(grid[0])
        vs = [[bm.verts.new(tuple(world(np.array(x), np.array(y), np.array(z), tm))) for x, y, z in row] for row in grid]
        new = []
        for jy in range(ny - 1):
            for ic in range(nc - 1):
                new.append(bm.faces.new((vs[jy][ic], vs[jy][ic + 1], vs[jy + 1][ic + 1], vs[jy + 1][ic])))
        for f in new:
            f.normal_update()
        if new[0].normal.z < 0:
            for f in new:
                f.normal_flip()
        for f in new:
            f.smooth = True
            for lp in f.loops:
                jy = next(k for k in range(ny) if lp.vert in vs[k])
                ic = vs[jy].index(lp.vert)
                arc = sum(abs(grid[jy][q + 1][0] - grid[jy][q][0]) * U + abs(grid[jy][q + 1][2] - grid[jy][q][2])
                          for q in range(ic))
                if uvl is not None:
                    lp[uvl].uv = (u0 + (u1 - u0) * tri((grid[jy][ic][1] - y0) * U / 1.2), v0 + (v1 - v0) * tri(arc / 0.6))
        caps = len(new)
        bm.to_mesh(me)
        bm.free()
        print("flight step %d: %s, %d faces, %d flat (cut)" % (i, src_.name, len(me.polygons), caps), flush=True)
        ob = bpy.data.objects.new("step%d" % i, me)
        bpy.context.scene.collection.objects.link(ob)


def build_flight(parts, rng, xa, xb, n=8):
    """T99: a flight along an x face, cut into it: its landing flush with the lip at x = xa (the left), then n - 1 steps
    down to the right to the last one, a rise above the ground, ending at x = xb. Each step is carved from a scan by
    make_flight (draft round 5, owner: "These look placed, not carved"), from inside the face (FLIGHT_IN behind the base
    line) out to FLIGHT_OUT in front of it; under it the face's buttress (build_cliff), its front scanned boulders
    (rock_layout, round 6). The rays meet each step's box (parts.extra), so the footprint walks as the flight does.
    (Round 7's ramp up to the lip was not what the owner meant: round 6 kept.)"""
    rise = H_M / n
    go = (xb - xa - LANDING) / (n - 1)
    yb, yf = 0.5 - FLIGHT_IN, 0.5 + FLIGHT_OUT
    parts.flight_boxes = []
    j = lambda a: rng.uniform(-a, a)
    rj = np.random.default_rng(n * 1009 + int(1000 * xb))     # T108: the steps' own variation (the face's rng untouched)
    for k in range(n):
        x0 = xa if k == 0 else xa + LANDING + go * (k - 1)
        x1 = xa + LANDING + go * k
        zt = H_M - rise * k + (0.0 if k == 0 else j(0.025) + rj.uniform(-0.025, 0.025))
        a0, a1 = x0 + j(0.02), x1 + 0.03 + j(0.02)            # each step runs a little under the next one's
        zb = max(0.0, zt - 1.6 * rise)                        # cut from the rock under it (build_cliff's buttress)
        c = [world(np.array(x), np.array(y), np.array(z), TILE_M) for x, y, z in        # the rays meet the step's box
             ((a0, yb, zb), (a1, yb, zb), (a1, yf, zb), (a0, yf, zb), (a0, yb, zt), (a1, yb, zt), (a1, yf, zt),
              (a0, yf, zt))]
        parts.extra.append((np.array(c), [[4, 5, 6, 7]], "tread"))
        parts.extra.append((np.array(c), [[1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7], [0, 1, 5, 4]], "body"))
        parts.flight_boxes.append((a0 + rj.uniform(-0.025, 0.025), a1 + rj.uniform(-0.025, 0.025), yb,
                                   yf + rj.uniform(-0.16, 0.05), zb, zt))   # carved from a scan by make_flight
        mx, my = np.linspace(a0 + 0.03, a1 - 0.06, 7), np.linspace(yb + 0.02, yb + 0.7 * (yf - yb), 5)   # T108: soil and
        GX, GY = np.meshgrid(mx, my, indexing="ij")          # moss in the tread's back corner, out of the way of feet
        env = np.clip(np.maximum(1 - (GY - yb) / (0.7 * (yf - yb)), 1 - (GX - a0) / 0.35), 0, 1)
        for nm_, mat_, z_, tone_, gain in (("skirt", "skirt", 0.004, (0.7, 0.66, 0.6), rj.uniform(0.6, 1.0)),
                                           ("moss", "moss", 0.007, (0.6, 0.68, 0.48), rj.uniform(0.55, 1.0))):
            parts.add(nm_, world(GX, GY, zt + z_ + 0 * GX, TILE_M).reshape(-1, 3), grid_faces(7, 5), mat_,
                      np.stack([GX / 2 + rj.random(), GY / 2], -1).reshape(-1, 2),
                      np.concatenate([np.ones((35, 3)) * np.array(tone_), (env * gain).reshape(-1, 1)], 1))


def build_boulder(pid, spec, shore, seed, dims=None):
    parts = Parts(TILE_M)
    rng = np.random.default_rng(seed)
    if spec.get("stream"):                            # T192: two or three stones in a stream, white below each (it runs to +y)
        names = [q for q in sorted(dims) if "boulder" in q] or sorted(dims)
        parts.cut = 0.15                               # (wet_rock: dark nearly to their tops)
        for hgt, x, y in FL.stream_stones(rng, spec["stream"]):
            dry = spec["stream"].get("dry")                # (on the bank: dry, half sunk in the turf, some of the cliffs' own stone)
            nm = names[int(rng.integers(len(names)))] if not dry or rng.random() < 0.65 else sorted(dims)[int(rng.integers(len(dims)))]
            k, r, dep, tilt, up = stood(dims, nm, hgt * (1.35 if dry else 1.7), rng, 0.42)
            if dry:
                parts.rocks.append((nm, np.array((x, y), float), up * 0.24, k, rng.uniform(0, 2 * math.pi), [], tilt, 1.0))
                continue
            parts.rocks.append((nm, np.array((x, y), float), up * 0.12, k, rng.uniform(0, 2 * math.pi), [], tilt, 1.0))
            FL.wake(parts, world, TILE_M, x, y, dep, rng)
        return parts
    if dims:                                          # T93d: a scanned rock, stood on the piece's centre
        hgt = BOULDER_SCANS["shore" if shore else "land"][pid]
        roundest = sorted(dims, key=lambda n: -min(dims[n]) / max(dims[n]))      # the most boulder-like scans
        nm = roundest[0 if pid == "boulder_b" else min(1, len(roundest) - 1)]
        parts.rocks.append((nm, np.array(spec["at"], float), -0.08, hgt / dims[nm][2], rng.uniform(0, 2 * math.pi), []))
    V0, F = ico(4)
    rx, ry, rz = spec["size"]
    dirs = V0 / np.linalg.norm(V0, axis=1, keepdims=True)
    r = 1 + wsum(waves(rng, 3, 12, 0.9, 2.5, 0.12), *dirs.T) + wsum(waves(rng, 3, 14, 0.12, 0.5, 0.035), *dirs.T)
    V = facets(dirs * r[:, None], rng, 6, (0.62, 0.85)) * np.array([rx, ry, rz])     # fractured, not a pebble
    c = world(np.array(spec["at"][0]), np.array(spec["at"][1]), np.array(rz * 0.55), TILE_M)
    V = V + c
    V[:, 2] = np.maximum(V[:, 2], 0.0)
    Zb = V[:, 2]
    lich = np.clip(wsum(waves(rng, 3, 8, 0.5, 1.5, 1.0), *dirs.T) * 1.4 - 0.5, 0, 1) * smooth(dirs[:, 2] * 2)
    tint = np.ones((len(V), 3)) * 1.1 * (1 + lich[:, None] * (np.array([1.2, 1.16, 0.98]) - 1) * 0.8)
    wet = np.zeros(len(V))
    if shore:
        wet = 1 - smooth((Zb - 0.75) / 0.25)
        tint = tint * (1 - 0.45 * wet)[:, None]
        weed = (1 - smooth((Zb - 0.3) / 0.12))[:, None]
        tint = tint * (1 - weed) + tint * np.array([0.42, 0.38, 0.16]) * weed
    else:
        tint = tint * (1 - 0.25 * (1 - smooth(Zb / 0.3)))[:, None]
    if not dims:
        parts.add("boulder", V, F, "box", tint=np.concatenate([tint, wet[:, None]], 1), cls="body")
    ring = []
    for k in range(48 if shore else 10):
        a = rng.uniform(0, 2 * math.pi)
        e = np.array([math.cos(a) * rx, math.sin(a) * ry]) * rng.uniform(0.85, 1.05)
        ring.append(c[:2] + e)
    r2 = np.random.default_rng(seed + 41)            # T108: the foot's own rng (the boulder and its rays untouched)
    g = np.array(spec["at"], float)
    if shore:          # T108: a ragged foam (broken in the material, no drawn ring), sand under the shallows, wrack
        ang = np.linspace(0, 2 * math.pi, 64, endpoint=False)          # and barnacles on the wet foot
        rr = np.linspace(0.95, 1.6, 9)
        fn = wsum(waves(rng, 2, 8, 0.3, 1.2, 0.3), np.cos(ang)[:, None] * 3 + 0 * rr, rr[None, :] + 0 * ang[:, None])
        disc(parts, "foam", "foam", c, rx, ry, rr, np.clip(1.0 - (rr[None, :] - 0.95) * 1.5 + 1.2 * fn, 0, 1), 0.8, 0.012)
        rs = np.linspace(0.9, 2.0, 9)
        disc(parts, "shallows", "shallows", c, rx, ry, rs, np.clip(1 - (rs - 0.9) / 1.1, 0, 1), 0.8, 0.003)
        for _ in range(16):
            a = r2.uniform(-0.6, 2.2)                  # the sides the camera sees (grid +x .. +y)
            n_ = np.array([math.cos(a), math.sin(a)])
            parts.strands.append(("weed", g, n_, np.array([n_[1], -n_[0]]), r2.uniform(0.15, 0.45), r2.uniform(0.12, 0.3)))
            parts.strands.append(("barnacle", g, n_, np.array([n_[1], -n_[0]]), r2.uniform(0.3, 0.75), 0.1))
    else:
        spots = [np.array([q[0], q[1], 0.0]) for q in ring]
        tufts_and_pinks(parts, rng, np.array(spots), shore)
        for k in range(6):
            q = ring[k]
            rock_lump(parts, rng, "scree", (0, 0), 0.07 + 0.08 * rng.random())
            parts.list[-1][1][:, :2] += q            # world xy (rock_lump placed it at the frame origin)
        rs = np.linspace(0.85, 2.0, 8)               # T108: damp soil round its foot, a fern or bush, a creeper or two
        disc(parts, "skirt", "skirt", c, rx, ry, rs, np.clip(1 - (rs - 0.85) / 1.15, 0, 1) ** 1.2, 0.74, 0.004)
        foot = sorted(k for k in PDIMS if k.startswith(("plant_fern", "plant_wild_rooibos")))
        for _ in range(int(r2.integers(1, 4)) if foot else 0):
            a = r2.uniform(-0.6, 2.2)
            parts.plants.append((foot[int(r2.integers(len(foot)))], g + np.array([math.cos(a), math.sin(a)]) * (rx + ry) / 2
                                 / parts.unit * r2.uniform(0.9, 1.3), 0.0, r2.uniform(0.3, 0.6), r2.uniform(0, 2 * math.pi)))
        for _ in range(int(r2.integers(1, 3))):
            a = r2.uniform(-0.3, 1.9)
            n_ = np.array([math.cos(a), math.sin(a)])
            parts.strands.append(("creeper", g, n_, np.array([n_[1], -n_[0]]), rz * 1.6 * r2.uniform(0.7, 0.9),
                                  rz * r2.uniform(0.5, 0.9)))
    return parts


def disc(parts, name, mat, c, rx, ry, rr, env, tone, z):
    """T108: a ground layer round a boulder's foot: rings at radii rr (times its size) round world point c, alpha env
    (per ring, or angle x ring), broken into a ragged edge by its material."""
    na = 64
    ang = np.linspace(0, 2 * math.pi, na, endpoint=False)
    nr = len(rr)
    X = c[0] + np.cos(ang)[:, None] * rx * rr[None, :]
    Y = c[1] + np.sin(ang)[:, None] * ry * rr[None, :]
    V = np.stack([X, Y, z + 0 * X], -1).reshape(-1, 3)
    F = [[i * nr + j, (i + 1) % na * nr + j, (i + 1) % na * nr + j + 1, i * nr + j + 1] for i in range(na) for j in range(nr - 1)]
    al = np.broadcast_to(np.asarray(env, float).reshape(-1, nr), (na, nr)).reshape(-1, 1)
    parts.add(name, V, F, mat, V[:, :2] / (2 * parts.unit), np.concatenate([np.ones((len(V), 3)) * tone, al], 1))


def tor_core(parts, rng, c, w, d, prof, seed, lean=(0.0, 0.0)):
    """T173: the body of a crag or a lid: a jointed mound over its footprint, `prof` its outline from foot to middle
    [(share of its half-width, height m)]; its ledges and top face up, so turf_tops grasses them."""
    U = parts.unit
    q = np.array(prof, float)
    run = np.concatenate([[0], np.cumsum(np.hypot(np.diff(q[:, 0]) * min(w, d) / 2 * U, np.diff(q[:, 1])))])
    v = np.linspace(0, run[-1], max(24, int(run[-1] / 0.05)))
    rho, zz = np.interp(v, run, q[:, 0]), np.interp(v, run, q[:, 1])
    th = np.linspace(0, 2 * math.pi, 40 + int(26 * max(w, d)))
    A, V_ = np.meshgrid(th, v, indexing="ij")
    R_, Z = np.repeat(rho[None], len(th), 0), np.repeat(zz[None], len(th), 0)
    ring = np.stack([np.cos(A), np.sin(A)], -1)
    P3 = np.stack([ring[..., 0] * R_, ring[..., 1] * R_, Z / max(1e-6, q[:, 1].max())], -1)
    out = wsum(waves(rng, 2, 9, 0.7, 2.4, 0.1), P3[..., 0] * w * U / 2, P3[..., 1] * d * U / 2)
    along = np.cos(A) * w * U / 2 + np.sin(A) * d * U / 2
    ease = np.clip(R_ * 3, 0, 1)
    out = out + 0.06 * jointed(along * 1.6, Z + 0.3 * np.sin(A * 2), seed % 89) - (0.0 if len(prof) == 5 and prof[0][0] == 1.0 else 0.18)
    k = 1 + out / (min(w, d) * U / 2) * ease         # (a crag's body stands behind its blocks)
    Z = np.maximum(Z + 0.07 * wsum(waves(rng, 2, 9, 0.4, 1.5, 1.0), P3[..., 0] * w * U / 2, P3[..., 1] * d * U / 2)
                   * np.clip(Z / 0.3, 0, 1), 0)
    G = c + ring * R_[..., None] * k[..., None] * np.array([w, d]) / 2 + np.array(lean) * (1 - R_[..., None])
    parts.add("core", world(G[..., 0], G[..., 1], Z, TILE_M).reshape(-1, 3), [f[::-1] for f in grid_faces(len(th), len(v))], "rock",
              np.stack([A / (2 * math.pi) * round((w + d) * U / 1.0), V_ / 0.5], -1).reshape(-1, 2),
              np.tile([0.85, 0.85, 0.85, 0.0], (A.size, 1)), None, "body")
    return lambda x: float(np.interp(-x, -q[:, 0], q[:, 1]))


def build_dress(parts, rng, spec, seed, dims):
    """T173: a crest, a talus or a shelf (DRESS)."""
    U, names, kind = parts.unit, sorted(dims), spec["dress"]
    w, d = spec["size"]
    c, H = np.array([(w - 1) / 2, (d - 1) / 2]), spec["h"]
    long_x, square = w > d, w == d
    ax, ac = (np.array([1.0, 0.0]), np.array([0.0, 1.0])) if long_x or square else (np.array([0.0, 1.0]), np.array([1.0, 0.0]))
    L, D = (w, d) if long_x or square else (d, w)         # along the face, and out from it
    at = lambda s, o: c + ax * s * L / 2 + ac * o * D / 2      # (s, o in -1..1; o -1: the face's side)
    wp = lambda g, z=0.0: world(np.array(g[0]), np.array(g[1]), np.array(z), TILE_M)
    cw_ = wp(c)

    def put(g, hgt, rmax, z=0.42, lying=False):
        nm = names[int(rng.integers(len(names)))]
        k, r, dep, tilt, up = stood(dims, nm, hgt, rng, rmax, lying)
        parts.rocks.append((nm, g, up * z, k, rng.uniform(0, 2 * math.pi), [], tilt, 1.0))
        return r
    spots = []
    if kind == "shelf":                                   # bedrock through the turf: a jointed slab, ragged, no kerb
        gx, gy = np.arange(-0.9, w - 0.1 + 1e-6, 0.028), np.arange(-0.9, d - 0.1 + 1e-6, 0.028)
        X, Y = np.meshgrid(gx, gy, indexing="ij")
        # plates (the art lead, draft 1: "grey mud stains, not bedrock"): cells of a jittered lattice laid askew, each its own height
        # and tilt, broken off whole at the rim, the turf standing in the cracks between them
        wob = lambda q: wsum(q, X * U, Y * U)
        px, py = X + wob(waves(rng, 2, 7, 0.25, 0.9, 0.05)), Y + wob(waves(rng, 2, 7, 0.25, 0.9, 0.05))
        ca, sa, ga, gb = math.cos(0.5), math.sin(0.5), 1.35, 0.85
        A_, B_ = (px * ca + py * sa) / ga, (-px * sa + py * ca) / gb
        d1_, d2_, own_, by_ = np.full(X.shape, 9.0), np.full(X.shape, 9.0), np.zeros(X.shape + (6,)), np.zeros(X.shape)
        for i_ in range(int(A_.min()) - 1, int(A_.max()) + 2):
            for j_ in range(int(B_.min()) - 1, int(B_.max()) + 2):
                q = rng.random(6)
                a_, b_ = i_ + 0.5 * (j_ % 2) + 1.0 * (q[0] - 0.5), j_ + 1.0 * (q[1] - 0.5)
                D_ = np.hypot((A_ - a_) * ga, (B_ - b_) * gb)
                x_, y_ = a_ * ga * ca - b_ * gb * sa, a_ * ga * sa + b_ * gb * ca
                e_ = min(x_ + 0.9, w - 0.1 - x_, y_ + 0.9, d - 0.1 - y_)
                nearer, kept_ = D_ < d1_, float(e_ - 0.6 * q[2] > -0.05)
                by_ = np.where(nearer, own_[..., 0], np.where(D_ < d2_, kept_, by_))         # (whether the next plate over is there)
                d2_ = np.where(nearer, d1_, np.minimum(d2_, D_))
                d1_ = np.where(nearer, D_, d1_)
                own_[nearer] = [kept_, q[3], q[4] - 0.5, q[5] - 0.5, x_, y_]
        rim = (d2_ - d1_) / 2 - 0.012 - 0.05 * np.clip(wob(waves(rng, 2, 8, 0.12, 0.5, 0.7)), 0, 1)       # tiles in from the plate's edge
        turf_ = smooth((wob(waves(rng, 2, 7, 0.7, 2.4, 1.0)) + 0.35 - 7.0 * np.maximum(rim, 0)) / 0.35)      # turf creeping in along
        edge_ = np.clip((np.minimum(np.minimum(X + 0.9, w - 0.1 - X), np.minimum(Y + 0.9, d - 0.1 - Y))                    # some cracks
                         + wob(waves(rng, 2, 8, 0.2, 0.8, 0.12)) - 0.12) / 0.06, 0, 1)
        f = own_[..., 0] * np.maximum(np.clip(rim / 0.03 + 0.5, 0, 1), by_) * (1 - turf_) * edge_
        lift = 0.05 + 0.1 * own_[..., 1] ** 1.5 + 0.12 * (own_[..., 2] * (X - own_[..., 4]) + own_[..., 3] * (Y - own_[..., 5]))
        Z = np.maximum(lift, 0.03) * (0.35 + 0.65 * smooth((rim + 0.012) / 0.05)) * np.clip(f * 1.5, 0, 1) + wob(waves(rng, 2, 9, 0.1, 0.45, 0.006)) * smooth(rim / 0.05)
        Z = np.maximum(Z, 0.0)
        tone = (0.8 + 0.25 * own_[..., 1]) * (0.4 + 0.6 * smooth((rim + 0.01) / 0.035))
        parts.fade["shelf"] = f.ravel()
        parts.add("shelf", world(X, Y, Z + 0.004, TILE_M).reshape(-1, 3), grid_faces(len(gx), len(gy)), "shelf",
                  np.stack([X * U / 1.7 + 0.2 * Y + own_[..., 1] * 3, Y * U / 0.9 + own_[..., 2] * 3], -1).reshape(-1, 2),
                  np.concatenate([tone[..., None] * np.array([1.04, 1.0, 0.88]), 0 * tone[..., None]], -1).reshape(-1, 4), np.full(X.size, 0.5), None)
        for _ in range(int(w * d * 1.5)):                 # its slabs: scans lying, sunk till only their tops show
            g = np.array([rng.uniform(-0.4, w - 0.6), rng.uniform(-0.4, d - 0.6)])
            nm = names[int(rng.integers(len(names)))]
            k, r, dep, tilt, up = stood(dims, nm, rng.uniform(0.5, 0.95), rng, rng.uniform(0.35, 0.62), True)
            parts.rocks.append((nm, g, rng.uniform(0.06, 0.15) - up / 2, k, rng.uniform(0, 2 * math.pi), [], (tilt[0] * 0.3, tilt[1] * 0.3), 1.0))
        for _ in range(int(w * d * 2.2)):
            rock_lump(parts, rng, "scree", (rng.uniform(-0.6, w - 0.4), rng.uniform(-0.6, d - 0.4)), 0.025 + 0.06 * rng.random() ** 2)
        g = [(rng.uniform(-0.7, w - 0.3), rng.uniform(-0.7, d - 0.3)) for _ in range(w * d * 7)]
        tufts_and_pinks(parts, rng, np.array([wp(q, 0.03) for q in g]), False, pinks=0.06)
        return
    rs = np.linspace(0.3, 1.0, 8)
    disc(parts, "skirt", "skirt", cw_, w * TILE_M * 0.85, d * TILE_M * 0.85, rs, np.clip(1 - (rs - 0.3) / 0.7, 0, 1) * 0.8, 0.95, 0.004)
    if kind == "crest":                                   # a ridge: turf banked against a line of standing rock, two waves in it
        tor_core(parts, rng, c, w * 0.95, d * 0.95, [(1.0, 0.0), (0.8, 0.09 * H), (0.5, 0.18 * H), (0.2, 0.22 * H), (0.0, 0.23 * H)], seed)
        pk = [rng.uniform(-0.5, -0.1), rng.uniform(0.35, 0.65)]
        if rng.random() < 0.5:
            pk = [-q for q in pk]
        n = 8 if L > 3 else 6
        for i in range(n):
            s_ = -0.84 + 1.68 * i / (n - 1) + rng.uniform(-0.06, 0.06)
            wave = max(math.exp(-((s_ - pk[0]) / 0.3) ** 2), 0.68 * math.exp(-((s_ - pk[1]) / 0.25) ** 2))
            hg = H * (0.36 + 0.62 * wave) * rng.uniform(0.9, 1.08)
            put(at(s_, rng.uniform(-0.32, 0.0)), hg, 0.75, 0.46)
            if wave > 0.3:                                # a lower one leaning on it, in front
                put(at(s_ + rng.uniform(-0.12, 0.12), rng.uniform(0.22, 0.5)), hg * rng.uniform(0.42, 0.62), 0.6, 0.42)
        for _ in range(n + 3):                            # broken off it, toward the lip and behind
            g = at(rng.uniform(-0.95, 0.95), rng.uniform(0.2, 0.85) * (1 if rng.random() < 0.75 else -1))
            spots.append((g, put(g, H * rng.uniform(0.1, 0.3), 0.42, 0.36)))
    else:                                                 # talus: heavy at the face, small out on the slope
        for i in range(int(w * d * 2.1) + 2):
            o = rng.random() ** 1.35
            if square:
                a = rng.uniform(0, 2 * math.pi)
                g = c + np.array([math.cos(a), math.sin(a)]) * o * 0.85
            else:
                g = at(rng.uniform(-0.95, 0.95), -0.85 + 1.75 * o)
            hgt = H * (1.0 - 0.72 * o) * rng.uniform(0.55, 1.1)
            spots.append((g, put(g, max(0.18, hgt), 0.62, 0.36, rng.random() < 0.6)))
    for _ in range(int(w * d * 4)):
        g = at(rng.uniform(-1.05, 1.05), rng.uniform(-0.8, 1.15))
        rock_lump(parts, rng, "scree", g, 0.03 + 0.11 * rng.random() ** 2)
    ring = [g + np.array([math.cos(a), math.sin(a)]) * r * rng.uniform(0.85, 1.3) for g, r in spots for a in rng.uniform(0, 2 * math.pi, 5)]
    tufts_and_pinks(parts, rng, np.array([wp(q) for q in ring]), False, pinks=0.08)
    footk = sorted(k for k in PDIMS if not k.startswith("plant_shrub_sorrel"))
    for q in ring[:: max(1, len(ring) // (2 if square else 3))] if footk else []:
        parts.plants.append((footk[int(rng.integers(len(footk)))], q, 0.0, rng.uniform(0.3, 0.7), rng.uniform(0, 2 * math.pi)))


def build_crag(pid, spec, seed, dims):
    """T173 (T93e's were stones stacked in a column: "thin spires", their tops black): a tor: a jointed body in ledges as
    wide as its footprint, scanned blocks standing along each ledge's face, its top and ledges turf. A lid (LIDS) is
    its top alone: low bedrock through a hummock. Scree, tufts and shrubs at the foot, creepers down the lit sides."""
    parts = Parts(TILE_M)
    U = parts.unit
    rng = np.random.default_rng(seed)
    w, d = spec["size"]
    c = np.array([(w - 1) / 2, (d - 1) / 2])
    H, lid, names = spec["h"], spec.get("lid"), sorted(dims)
    if spec.get("dress"):
        build_dress(parts, rng, spec, seed, dims)
        parts.low = 0.38
        return parts
    small = min(w, d) == 1
    la = rng.uniform(2.6, 5.2)                           # its upper ledges set to one side (up-screen), never a cone
    lean = np.array([math.cos(la) * w, math.sin(la) * d]) / 2 * (0.0 if lid or small else 0.42)
    if lid:
        prof = [(1.0, 0.0), (0.86, 0.3 * H), (0.6, 0.62 * H), (0.3, 0.76 * H), (0.0, 0.8 * H)]
        falls = []
    elif H < 3.6:
        prof = [(0.92, 0.0), (0.84, 0.46 * H), (0.62, 0.54 * H), (0.55, 0.88 * H), (0.0, 0.93 * H)]
        falls = [(0.88, 0.0, 0.5), (0.58, 0.5, 0.96)]
    else:
        prof = [(0.94, 0.0), (0.87, 0.33 * H), (0.72, 0.39 * H), (0.66, 0.66 * H), (0.5, 0.71 * H), (0.44, 0.92 * H), (0.0, 0.95 * H)]
        falls = [(0.9, 0.0, 0.36), (0.69, 0.36, 0.7), (0.47, 0.68, 0.98)]
    hi = tor_core(parts, rng, c, w, d, prof, seed, lean)
    for rho, z0, z1 in falls:                            # blocks clad each ledge's face, in one course or two
        rows_ = (0.0,) if small or (z1 - z0) * H < 1.3 else (0.0, 0.5)
        for lift in rows_:
            span = (z1 - z0) * H / len(rows_)
            a, turn = rng.uniform(0, 2 * math.pi), 0.0
            while turn < 2 * math.pi:
                nm = names[int(rng.integers(len(names)))]
                k, r, dep, tilt, up = stood(dims, nm, span * rng.uniform(1.05, 1.5), rng, 0.5 if small else min(0.95, 0.2 * min(w, d) + 0.25))
                rr = np.array([math.cos(a + turn), math.sin(a + turn)]) * np.array([w, d]) / 2 * rho
                far = max(0.3, float(np.linalg.norm(rr)))
                g = c + lean * (1 - rho) + rr * max(0.2, 1 - 0.55 * r / far) + rng.normal(0, 0.05, 2)
                parts.rocks.append((nm, g, (z0 + lift * (z1 - z0)) * H + up * rng.uniform(0.36, 0.48), k,
                                    rng.uniform(0, 2 * math.pi), [], tilt, 1.0))
                turn += r / far * rng.uniform(0.95, 1.4)
    for _ in range(0 if small else (4 + w * d // 2 if lid else max(1, w * d // 6))):       # bedrock through the turf on top
        q = rng.uniform(0, 1) ** 0.5 * (0.8 if lid else 0.3)
        a = rng.uniform(0, 2 * math.pi)
        nm = names[int(rng.integers(len(names)))]
        k, r, dep, tilt, up = stood(dims, nm, rng.uniform(0.35, 0.8) * (H if lid else 1.0), rng, 0.6)
        g = c + lean * (1 - q) + np.array([math.cos(a) * w, math.sin(a) * d]) / 2 * q
        parts.rocks.append((nm, g, hi(q) + up * rng.uniform(0.0, 0.2), k, rng.uniform(0, 2 * math.pi), [], tilt, 1.0))
    cw_ = world(np.array(c[0]), np.array(c[1]), np.array(0.0), TILE_M)
    rs = np.linspace(0.3, 1.0, 8)
    disc(parts, "skirt", "skirt", cw_, w * TILE_M * 0.78, d * TILE_M * 0.78, rs, np.clip(1 - (rs - 0.3) / 0.7, 0, 1) * (0.5 if lid else 1.0), 0.9, 0.004)
    ring = [c + np.array([math.cos(a) * w, math.sin(a) * d]) * 0.5 * rng.uniform(0.85, 1.12)
            for a in rng.uniform(0, 2 * math.pi, 14 + 4 * (w + d))]
    tufts_and_pinks(parts, rng, np.array([world(np.array(q[0]), np.array(q[1]), np.array(0.0), TILE_M) for q in ring]), False, pinks=0.1)
    for q in ring[:6 + 2 * (w + d)]:
        rock_lump(parts, rng, "scree", q, 0.05 + 0.16 * rng.random() ** 2)
    top = [(rng.uniform(0, 1) ** 0.5 * (0.85 if lid else prof[-2][0]), rng.uniform(0, 2 * math.pi)) for _ in range(6 * w * d if lid else 3 * w * d)]
    tufts_and_pinks(parts, rng, np.array([world(*(c + lean * (1 - q) + np.array([math.cos(a) * w, math.sin(a) * d]) / 2 * q), np.array(hi(q)), TILE_M)
                                          for q, a in top]), False, pinks=0.12)
    footk = sorted(k for k in PDIMS if not k.startswith("plant_shrub_sorrel"))      # T108
    for q in ring[: 1 + (w + d) // 2] if footk and not lid else []:
        parts.plants.append((footk[int(rng.integers(len(footk)))], q, 0.0, rng.uniform(0.35, 0.85), rng.uniform(0, 2 * math.pi)))
    for _ in range(0 if lid else int(H * 1.2)):
        a = rng.uniform(-0.5, 2.1)                     # the sides facing the camera (grid +x .. +y)
        n = np.array([math.cos(a), math.sin(a)])
        parts.strands.append(("creeper", c, n, np.array([n[1], -n[0]]), H * rng.uniform(0.35, 0.95), rng.uniform(0.4, 0.35 * H)))
    return parts


# ------------------------------------------------------------------ Blender

def sock(coll, ident):
    """A node socket by identifier (the Mix node repeats its names for every data type)."""
    for x in coll:
        if x.identifier == ident:
            return x
    return coll[ident]


def material(kind, tex):
    import bpy
    m = bpy.data.materials.new(kind)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    attr = nt.nodes.new("ShaderNodeAttribute")
    attr.attribute_name = "tint"
    if kind in ("rock", "box"):
        if kind == "box":
            tc = nt.nodes.new("ShaderNodeTexCoord")
            mp = nt.nodes.new("ShaderNodeMapping")
            mp.inputs["Scale"].default_value = (1 / TEX_M,) * 3
            nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
            vec = mp.outputs["Vector"]
        else:
            uvn = nt.nodes.new("ShaderNodeUVMap")
            uvn.uv_map = "UVMap"
            vec = uvn.outputs["UV"]
        ta = nt.nodes.new("ShaderNodeTexImage")
        ta.image = tex["diff"]
        tb = nt.nodes.new("ShaderNodeTexImage")
        tb.image = tex["diff"]
        if kind == "box":
            ta.projection = tb.projection = "BOX"
            ta.projection_blend = tb.projection_blend = 0.3
        nt.links.new(vec, ta.inputs["Vector"])
        mp2 = nt.nodes.new("ShaderNodeMapping")
        mp2.inputs["Scale"].default_value = (0.73, 0.73, 0.73)
        mp2.inputs["Location"].default_value = (0.37, 0.21, 0.13)
        nt.links.new(vec, mp2.inputs["Vector"])
        nt.links.new(mp2.outputs["Vector"], tb.inputs["Vector"])
        mw = nt.nodes.new("ShaderNodeAttribute")
        mw.attribute_name = "mixw"
        mix = nt.nodes.new("ShaderNodeMix")
        mix.data_type = "RGBA"
        nt.links.new(mw.outputs["Fac"], sock(mix.inputs, "Factor_Float"))
        nt.links.new(ta.outputs["Color"], sock(mix.inputs, "A_Color"))
        nt.links.new(tb.outputs["Color"], sock(mix.inputs, "B_Color"))
        mul = nt.nodes.new("ShaderNodeMix")
        mul.data_type, mul.blend_type = "RGBA", "MULTIPLY"
        sock(mul.inputs, "Factor_Float").default_value = 1.0
        nt.links.new(sock(mix.outputs, "Result_Color"), sock(mul.inputs, "A_Color"))
        nt.links.new(attr.outputs["Color"], sock(mul.inputs, "B_Color"))
        nt.links.new(sock(mul.outputs, "Result_Color"), bsdf.inputs["Base Color"])
        mr = nt.nodes.new("ShaderNodeMapRange")
        mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = 0.92, 0.28
        nt.links.new(attr.outputs["Alpha"], mr.inputs["Value"])
        nt.links.new(mr.outputs["Result"], bsdf.inputs["Roughness"])
        if kind == "rock":
            tn = nt.nodes.new("ShaderNodeTexImage")
            tn.image = tex["nor"]
            nt.links.new(vec, tn.inputs["Vector"])
            nm = nt.nodes.new("ShaderNodeNormalMap")
            nm.uv_map = "UVMap"
            nt.links.new(tn.outputs["Color"], nm.inputs["Color"])
            nt.links.new(nm.outputs["Normal"], bsdf.inputs["Normal"])
        return m
    if kind == "plant":
        nt.links.new(attr.outputs["Color"], bsdf.inputs["Base Color"])
        bsdf.inputs["Roughness"].default_value = 0.8
        return m
    # "grass" (the top edge, the map's own grass photo) and "foam": faded by the tint's alpha
    out = nt.nodes["Material Output"]
    photo_ = BREAKUP[kind][0] if kind in BREAKUP else kind
    if photo_ in ("grass", "soil", "sand"):               # T99: the map's soil and sand photos too
        uvn = nt.nodes.new("ShaderNodeUVMap")
        uvn.uv_map = "UVMap"
        tg = nt.nodes.new("ShaderNodeTexImage")
        tg.image = tex[photo_]
        nt.links.new(uvn.outputs["UV"], tg.inputs["Vector"])
        mul = nt.nodes.new("ShaderNodeMix")
        mul.data_type, mul.blend_type = "RGBA", "MULTIPLY"
        sock(mul.inputs, "Factor_Float").default_value = 1.0
        nt.links.new(tg.outputs["Color"], sock(mul.inputs, "A_Color"))
        nt.links.new(attr.outputs["Color"], sock(mul.inputs, "B_Color"))
        nt.links.new(sock(mul.outputs, "Result_Color"), bsdf.inputs["Base Color"])
        bsdf.inputs["Roughness"].default_value = 0.95
    else:
        nt.links.new(attr.outputs["Color"], bsdf.inputs["Base Color"])
        bsdf.inputs["Roughness"].default_value = 0.6
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    ms = nt.nodes.new("ShaderNodeMixShader")
    alpha = attr.outputs["Alpha"]
    if kind in BREAKUP:          # T108: alpha = the vertex envelope, its edge broken by fBm noise at every pixel
        _, scale, detail, amp, gain, bias, amax = BREAKUP[kind]

        def op(o, a, b=None, c=None, clamp=False):
            n = nt.nodes.new("ShaderNodeMath")
            n.operation, n.use_clamp = o, clamp
            for i, v in enumerate((a, b, c)):
                if v is None:
                    continue
                if isinstance(v, (int, float)):
                    n.inputs[i].default_value = v
                else:
                    nt.links.new(v, n.inputs[i])
            return n.outputs[0]
        tcn = nt.nodes.new("ShaderNodeTexCoord")
        nz = nt.nodes.new("ShaderNodeTexNoise")
        nz.inputs["Scale"].default_value, nz.inputs["Detail"].default_value = scale, detail
        nz.inputs["Roughness"].default_value = 0.62
        nt.links.new(tcn.outputs["Object"], nz.inputs["Vector"])
        e = op("MULTIPLY_ADD", alpha, gain, bias)
        t = op("MULTIPLY_ADD", op("SUBTRACT", nz.outputs["Fac"], 0.5), amp, e, clamp=True)
        alpha = op("MULTIPLY", op("MULTIPLY", t, amax), op("MULTIPLY", alpha, 4.0, clamp=True))
    nt.links.new(alpha, ms.inputs["Fac"])
    nt.links.new(tr.outputs["BSDF"], ms.inputs[1])
    nt.links.new(bsdf.outputs["BSDF"], ms.inputs[2])
    nt.links.new(ms.outputs["Shader"], out.inputs["Surface"])
    return m


def dissolve(m):
    """T173: a sheet's ragged end past an owned join: its "fade" (1 on the piece) broken by noise at every pixel."""
    nt = m.node_tree
    out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
    src = out.inputs["Surface"].links[0].from_socket
    at = nt.nodes.new("ShaderNodeAttribute")
    at.attribute_name = "fade"
    nz, tc = nt.nodes.new("ShaderNodeTexNoise"), nt.nodes.new("ShaderNodeTexCoord")
    nz.inputs["Scale"].default_value, nz.inputs["Detail"].default_value = 5.0, 6.0
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    a = nt.nodes.new("ShaderNodeMath")
    a.operation = "MULTIPLY_ADD"
    nt.links.new(at.outputs["Fac"], a.inputs[0])
    a.inputs[1].default_value, a.inputs[2].default_value = 2.6, -1.3
    b = nt.nodes.new("ShaderNodeMath")
    b.operation, b.use_clamp = "ADD", True
    nt.links.new(a.outputs[0], b.inputs[0])
    nt.links.new(nz.outputs["Fac"], b.inputs[1])
    tr, ms = nt.nodes.new("ShaderNodeBsdfTransparent"), nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(b.outputs[0], ms.inputs["Fac"])
    nt.links.new(tr.outputs["BSDF"], ms.inputs[1])
    nt.links.new(src, ms.inputs[2])
    nt.links.new(ms.outputs["Shader"], out.inputs["Surface"])


def turf_tops(m, grass, flat, cover=(0.36, 0.5)):
    """T173: what lies level on land rock is the map's own turf (dress's "turf" mix painted it a near-black moss: "a black
    top that reads as a hole"); and no land stone shines like a wet one."""
    nt = m.node_tree
    mx = nt.nodes.get("turf") if m.use_nodes else None
    if mx is None:
        return
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (0.48, 0.48, 0.48)          # (about two tiles a repeat, as on the lip)
    nt.links.new(geo.outputs["Position"], mp.inputs["Vector"])
    im = nt.nodes.new("ShaderNodeTexImage")
    im.image = grass
    nt.links.new(mp.outputs["Vector"], im.inputs["Vector"])
    ml = nt.nodes.new("ShaderNodeMix")
    ml.data_type, ml.blend_type = "RGBA", "MULTIPLY"
    sock(ml.inputs, "Factor_Float").default_value = 1.0
    nt.links.new(im.outputs["Color"], sock(ml.inputs, "A_Color"))
    sock(ml.inputs, "B_Color").default_value = (flat, flat, flat, 1)
    nt.links.new(sock(ml.outputs, "Result_Color"), sock(mx.inputs, "B_Color"))
    for lk in sock(mx.inputs, "Factor_Float").links:               # more of it, and whole
        for l2 in lk.from_node.inputs[1].links:
            r = l2.from_node
            r.inputs["From Min"].default_value, r.inputs["From Max"].default_value = cover
            r.inputs["To Max"].default_value = 1.0
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    rough = b.inputs["Roughness"]
    if rough.links:
        mxr = nt.nodes.new("ShaderNodeMath")
        mxr.operation = "MAXIMUM"
        nt.links.new(rough.links[0].from_socket, mxr.inputs[0])
        mxr.inputs[1].default_value = 0.7
        nt.links.new(mxr.outputs[0], rough)
    else:
        rough.default_value = max(0.7, rough.default_value)


def clay():
    """T173: the target's shape renders for the cliffs (RENDER_GREY): every surface one grey, its cut edges and fades kept."""
    import bpy
    for m in bpy.data.materials:
        for b in [n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"] if m.use_nodes else []:
            for i in ("Base Color", "Normal"):
                for lk in list(b.inputs[i].links):
                    m.node_tree.links.remove(lk)
            g_ = 0.7 if m.name.startswith(("fall", "froth", "spray")) else 0.32          # (T192: water paler than rock)
            b.inputs["Base Color"].default_value, b.inputs["Roughness"].default_value = (g_, g_, g_, 1), 0.85


def make(parts, mats):
    import bpy
    for name, V, F, mat, uv, tint, mixw, cls in parts.list:
        me = bpy.data.meshes.new(name)
        me.from_pydata(V.tolist(), [], F)
        me.update()
        if uv is not None:
            ul = me.uv_layers.new(name="UVMap")
            li = np.zeros(len(me.loops), dtype=np.int32)
            me.loops.foreach_get("vertex_index", li)
            ul.data.foreach_set("uv", np.asarray(uv, dtype=np.float32)[li].ravel())
        ca = me.color_attributes.new("tint", "FLOAT_COLOR", "POINT")
        ca.data.foreach_set("color", tint.astype(np.float32).ravel())
        cm = me.color_attributes.new("mixw", "FLOAT_COLOR", "POINT")
        cm.data.foreach_set("color", np.repeat(mixw.astype(np.float32)[:, None], 4, 1).ravel())
        if name in parts.fade:          # T173
            cf = me.color_attributes.new("fade", "FLOAT_COLOR", "POINT")
            cf.data.foreach_set("color", np.repeat(parts.fade[name].astype(np.float32)[:, None], 4, 1).ravel())
        me.polygons.foreach_set("use_smooth", [mat not in ("plant", "stone", "wood")] * len(me.polygons))
        o = bpy.data.objects.new(name, me)
        bpy.context.scene.collection.objects.link(o)
        me.materials.append(mats[mat])
        if name in NOCAST:          # T99: ground layers at the foot: seen, lit and shaded, but they cast nothing
            o.visible_shadow = o.visible_diffuse = o.visible_glossy = o.visible_transmission = False
        if name == "ghost":
            o.visible_camera = False


NOCAST = ("skirt", "shallows", "foam", "moss", "holdout", "apron")
# T108: the ground layers' ragged edges come from noise in the material, per pixel (vertex alpha over a coarse grid
# broke into stripes and squares): kind -> (photo, noise scale /m, detail, how far the noise moves the edge,
# the envelope's gain, its offset, the most opacity)
BREAKUP = {"skirt": ("soil", 4.5, 8, 0.9, 1.5, -0.25, 0.92), "shallows": ("sand", 3.2, 6, 1.3, 1.3, -0.3, 0.38),
           "foam": (None, 7.5, 10, 2.6, 1.1, -0.38, 0.5), "moss": ("grass", 9.0, 8, 1.6, 1.4, -0.2, 0.9)}
PLANT_UP = 1.15          # T108: a plant is never drawn more than this over its real size (rule: real size)


def footprint(parts, boulder):
    """The cells under the piece: {(gx, gy): '#' or 's'}, from rays cast at the model (see the module doc)."""
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    trees = {}
    for cls in ("body", "top", "tread", "rock", "deck"):
        Vs, Fs, k = [], [], 0
        for name, V, F, mat, uv, tint, mixw, c in parts.list + [(None, V, F, None, None, None, None, c) for V, F, c in parts.extra]:
            if c == cls:
                Vs += V.tolist()
                Fs += [[i + k for i in f] for f in F]
                k += len(V)
        if Fs:
            trees[cls] = BVHTree.FromPolygons(Vs, Fs)
    fwd = Vector((0, math.cos(ELEV), -math.sin(ELEV)))

    def at(gx, gy):
        return Vector(world(np.array(gx), np.array(gy), np.array(0.0), TILE_M).tolist())

    def first(gx, gy):
        o = at(gx, gy) - fwd * 60
        best, bd = None, 60.0 + 1e-4
        for cls, tr in trees.items():
            loc, nor, i, dist = tr.ray_cast(o, fwd, 61.0)
            if loc is not None and dist < bd:
                best, bd = cls, dist
                hl = H_M
                if hasattr(parts, "lip_h"):                   # T93e: the lip's own height (the step down's falls)
                    PP, hh = parts.lip_h
                    q = np.array([(loc.x - loc.y) / TILE_M / 2, (-loc.x - loc.y) / TILE_M / 2])
                    hl = hh[((PP - q) ** 2).sum(1).argmin()]
                if cls == "body" and loc.z > hl - 0.3:      # the rounded lip: a hero behind it stands on the top
                    best = "top"
        if best == "body" and "tread" in trees:       # T93e: a stone's own side a few cm in front of its tread is a step
            loc, _, _, dist = trees["tread"].ray_cast(o, fwd, 61.0)
            if loc is not None and dist - bd < 0.15:
                best = "tread"
        return best

    low = getattr(parts, "low", 0.02)                 # T173: a talus' small stones are stepped over

    def above(gx, gy):
        tr = trees.get("rock", trees.get("body"))
        loc, _, _, _ = tr.ray_cast(at(gx, gy) + Vector((0, 0, 20)), Vector((0, 0, -1)), 25.0) if tr else (None,) * 4
        return loc is not None and loc.z > low

    allv = np.concatenate([V for _, V, *_ in parts.list] + [V for V, _, _ in parts.extra])
    gx_ = (allv[:, 0] / TILE_M - allv[:, 1] / TILE_M) / 2
    gy_ = (-allv[:, 0] / TILE_M - allv[:, 1] / TILE_M) / 2
    x0, x1 = int(math.floor(gx_.min())) - 4, int(math.ceil(gx_.max())) + 2
    y0, y1 = int(math.floor(gy_.min())) - 4, int(math.ceil(gy_.max())) + 2
    cells = {}
    samples = ((0, 0), (0.3, 0), (-0.3, 0), (0, 0.3), (0, -0.3))
    for gy in range(y0, y1 + 1):
        for gx in range(x0, x1 + 1):
            if getattr(parts, "flight", False) and gy >= 1 and gx >= parts.flight - 0.5 and first(gx, gy) is None:
                continue        # T99: the ground in front of a flight's lowest steps: the way onto it
            if boulder:
                if any(above(gx + dx, gy + dy) for dx, dy in samples):
                    cells[(gx, gy)] = "#"
                continue
            if any(first(gx + dx, gy + dy) == "deck" for dx, dy in samples):
                cells[(gx, gy)] = "p"      # T100: a wooden tread, landing or deck: walkable, even over the sea
            elif first(gx, gy) == "tread" or ((getattr(parts, "quay", False) or getattr(parts, "flight", False) is not False) and  # T97, T99: along
                                            any(first(gx + dx, gy + dy) == "tread" for dx, dy in samples)):   # the face
                cells[(gx, gy)] = "s"
            elif any(first(gx + dx, gy + dy) in ("body", "rock") for dx, dy in samples):
                cells[(gx, gy)] = "#"
            elif getattr(parts, "quay", False) and any(first(gx + dx, gy + dy) == "top" for dx, dy in samples):
                cells[(gx, gy)] = "s"      # T97: the quay's top by the coping (walkable; the slices sort behind a hero)
    comps = []                                        # T100: a wooden stair's rays can skip a cell between its treads:
    for c in sorted(c for c, v in cells.items() if v == "p"):    # join its pieces across the gap, as the planks do
        near = [k for k, comp in enumerate(comps) if any(abs(c[0] - q[0]) <= 1 and abs(c[1] - q[1]) <= 1 for q in comp)]
        merged = {c}.union(*[comps[k] for k in near])
        comps = [comp for k, comp in enumerate(comps) if k not in near] + [merged]
    while len(comps) > 1:
        a_, b_ = min(((q, r) for q in comps[0] for comp in comps[1:] for r in comp),
                     key=lambda qr: max(abs(qr[0][0] - qr[1][0]), abs(qr[0][1] - qr[1][1])))
        n_ = max(abs(a_[0] - b_[0]), abs(a_[1] - b_[1]))
        for k in range(1, n_):
            cells[(a_[0] + round((b_[0] - a_[0]) * k / n_), a_[1] + round((b_[1] - a_[1]) * k / n_))] = "p"
        other = next(comp for comp in comps[1:] if b_ in comp)
        comps = [comps[0] | other | {c for c, v in cells.items() if v == "p"}] + [comp for comp in comps[1:] if comp is not other]
        comps = [comps[0]] + [comp for comp in comps[1:] if not comp & comps[0]]
    plank_links(cells)
    for c in getattr(parts, "door_cells", []):       # T134: an opening's way through (walkable, sorted as the piece)
        cells[c] = "o"
    for v_ in ("s", "p"):
        steps = [c for c, v in cells.items() if v == v_]
        if steps:                                     # T93e: the top step meets the lip: the cells behind it are walkable
            tx, ty = min(steps, key=lambda c: c[0] + c[1])
            if cells.get((tx, ty - 1)) == "#":
                cells[(tx, ty - 1)] = v_
    return cells


def plank_links(cells):
    """T100: the game steps diagonally only past two open sides (world.gd: DIAGONAL_MODE_ONLY_IF_NO_OBSTACLES), so
    every diagonal step between two 'p' cells gets both its side cells as 'p' too (the treads run on beside them)."""
    pc = [c for c, v in cells.items() if v == "p"]
    for (x, y) in pc:
        for dx, dy in ((1, 1), (1, -1)):
            if cells.get((x + dx, y + dy)) == "p":
                cells[(x + dx, y)] = cells[(x, y + dy)] = "p"
    return cells


def lib_path(kind):
    return os.path.join(HERE, ".cache", "rocks_lib_%s.blend" % kind), os.path.join(HERE, ".cache", "rocks_lib_%s.json" % kind)


def set_tone(mat, tone=None):
    """T99: the rock's grey and its crevices (TONES) on a dressed material: its HSV node and its occlusion's mix."""
    v, sat, mixf, dist = TONES[tone or TONE]
    for nd in mat.node_tree.nodes if mat.use_nodes else []:
        if nd.type == "HUE_SAT":
            nd.inputs["Saturation"].default_value, nd.inputs["Value"].default_value = sat, v
        elif nd.type == "AMBIENT_OCCLUSION":
            nd.inputs["Distance"].default_value = dist
            for lk in nd.outputs["Color"].links:
                if lk.to_node.type == "MIX":
                    sock(lk.to_node.inputs, "Factor_Float").default_value = mixf


def dress(mat, kind):
    """Cavity darkening, moss on upward ledges, and for the shore a wet, weedy foot (world height)."""
    nt = mat.node_tree
    bsdf = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
    if bsdf is None or not bsdf.inputs["Base Color"].links:
        return
    src = bsdf.inputs["Base Color"].links[0].from_socket

    def mix(a, b, fac, mode="MIX"):
        m = nt.nodes.new("ShaderNodeMix")
        m.data_type, m.blend_type = "RGBA", mode
        if isinstance(fac, float):
            sock(m.inputs, "Factor_Float").default_value = fac
        else:
            nt.links.new(fac, sock(m.inputs, "Factor_Float"))
        nt.links.new(a, sock(m.inputs, "A_Color"))
        if isinstance(b, tuple):
            sock(m.inputs, "B_Color").default_value = (*b, 1)
        else:
            nt.links.new(b, sock(m.inputs, "B_Color"))
        return sock(m.outputs, "Result_Color")

    def ramp(v, a, b, c=0.0, d=1.0):
        mr = nt.nodes.new("ShaderNodeMapRange")
        mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = a, b
        mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = c, d
        nt.links.new(v, mr.inputs["Value"])
        return mr.outputs["Result"]
    hsv = nt.nodes.new("ShaderNodeHueSaturation")        # the scans are brown: Mir's stone is light grey
    hsv.inputs["Saturation"].default_value = 0.3
    hsv.inputs["Value"].default_value = 1.45
    oi = nt.nodes.new("ShaderNodeObjectInfo")             # T108: each stone (and step) its own shade round the tone
    vr = nt.nodes.new("ShaderNodeMapRange")
    vr.inputs["To Min"].default_value, vr.inputs["To Max"].default_value = 1.3, 1.6
    nt.links.new(oi.outputs["Random"], vr.inputs["Value"])
    nt.links.new(vr.outputs["Result"], hsv.inputs["Value"])
    nt.links.new(src, hsv.inputs["Color"])
    src = hsv.outputs["Color"]
    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.inputs["Distance"].default_value = 0.35
    nt.links.new(src, ao.inputs["Color"])
    col = mix(src, ao.outputs["Color"], 0.85)
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    nz = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(geo.outputs["Normal"], nz.inputs[0])
    pz = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(geo.outputs["Position"], pz.inputs[0])
    tn = nt.nodes.new("ShaderNodeTexNoise")
    tn.inputs["Scale"].default_value = 1.3
    nt.links.new(geo.outputs["Position"], tn.inputs["Vector"])
    m1 = nt.nodes.new("ShaderNodeMath")
    m1.operation = "MULTIPLY"
    nt.links.new(ramp(nz.outputs["Z"], 0.55, 0.9), m1.inputs[0])
    nt.links.new(ramp(tn.outputs["Fac"], 0.42, 0.62, 0.0, 0.8 if kind == "land" else 0.35), m1.inputs[1])
    col = mix(col, (0.07, 0.09, 0.03), m1.outputs[0])
    col.node.name = "turf"                                # (T173: turf_tops finds it)
    tn2 = nt.nodes.new("ShaderNodeTexNoise")            # T108: the wet line and the damp foot ragged, not level
    tn2.inputs["Scale"].default_value, tn2.inputs["Detail"].default_value = 5.0, 6.0
    nt.links.new(geo.outputs["Position"], tn2.inputs["Vector"])
    zj = nt.nodes.new("ShaderNodeMath")
    zj.operation = "MULTIPLY_ADD"
    nt.links.new(tn2.outputs["Fac"], zj.inputs[0])
    zj.inputs[1].default_value, zj.inputs[2].default_value = 0.32, -0.16
    zz = nt.nodes.new("ShaderNodeMath")
    zz.operation = "ADD"
    nt.links.new(pz.outputs["Z"], zz.inputs[0])
    nt.links.new(zj.outputs[0], zz.inputs[1])
    if kind == "land":
        col = mix(col, (0.7, 0.68, 0.64), ramp(zz.outputs[0], 0.0, 0.4, 1.0, 0.0), "MULTIPLY")
    if kind == "shore":
        wet = ramp(zz.outputs[0], 0.55, 1.0, 1.0, 0.0)
        col = mix(col, (0.5, 0.5, 0.5), wet, "MULTIPLY")
        col = mix(col, (0.1, 0.085, 0.03), ramp(zz.outputs[0], 0.22, 0.4, 0.72, 0.0))
        rough = bsdf.inputs["Roughness"]
        rm = nt.nodes.new("ShaderNodeMath")
        rm.operation = "MULTIPLY"
        if rough.links:
            nt.links.new(rough.links[0].from_socket, rm.inputs[0])
        else:
            rm.inputs[0].default_value = rough.default_value
        nt.links.new(ramp(pz.outputs["Z"], 0.55, 1.0, 0.4, 1.0), rm.inputs[1])
        nt.links.new(rm.outputs[0], rough)
    nt.links.new(col, bsdf.inputs["Base Color"])


def build_library(kind):
    """Imports the set's scans once (full detail only), decimates every mesh to ~15k faces, stands each on its
    base at the origin, dresses its material, and writes them to tools/.cache (.blend, and their sizes in .json)."""
    import json
    import bpy
    from mathutils import Matrix
    import render_props3d as props3d
    blend, meta = lib_path(kind)
    if os.path.exists(blend) and os.path.exists(meta):
        return json.load(open(meta))
    bpy.ops.wm.read_factory_settings(use_empty=True)
    keep, dims = [], {}
    for asset in SCANS[kind]:
        before = set(bpy.data.objects)
        try:
            bpy.ops.import_scene.gltf(filepath=props3d.fetch(asset))
        except Exception as e:                        # a candidate that won't come: say so and go on
            print("scan", asset, "skipped:", e, flush=True)
            continue
        new = [o for o in bpy.data.objects if o not in before]
        bpy.context.view_layer.update()
        meshes = [o for o in new if o.type == "MESH" and not ("_LOD" in o.name and "_LOD0" not in o.name)]
        for i, o in enumerate(meshes):
            nf = len(o.data.polygons)
            if nf > 15000:
                o.modifiers.new("dec", "DECIMATE").ratio = 15000 / nf
            dg = bpy.context.evaluated_depsgraph_get()
            me = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
            me.transform(o.matrix_world)
            co = np.empty(len(me.vertices) * 3)
            me.vertices.foreach_get("co", co)
            co = co.reshape(-1, 3)
            lo_, hi_ = co.min(0), co.max(0)
            ext = hi_ - lo_
            if ext[2] < 0.3 * max(ext[0], ext[1]) or min(ext[0], ext[1]) < 0.25 * max(ext[0], ext[1]):
                print("scan", asset, i, "skipped: not shaped like a rock (%.2f x %.2f x %.2f m)" % tuple(ext), flush=True)
                continue
            me.transform(Matrix.Translation((-(lo_[0] + hi_[0]) / 2, -(lo_[1] + hi_[1]) / 2, -lo_[2])))
            name = "scan_%s_%d" % (asset, i)
            ob = bpy.data.objects.new(name, me)
            bpy.context.scene.collection.objects.link(ob)
            keep.append(ob)
            dims[name] = [float(x) for x in hi_ - lo_]
            o.modifiers.clear()                        # T173: and the same scan joined before it is decimated (`welded`)
            o.data = welded(o.data)
            if nf > 15000:
                o.modifiers.new("dec", "DECIMATE").ratio = 15000 / nf
            whole = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
            whole.transform(Matrix.Translation((-(lo_[0] + hi_[0]) / 2, -(lo_[1] + hi_[1]) / 2, -lo_[2])) @ o.matrix_world)
            ob = bpy.data.objects.new("whole_" + name, whole)
            bpy.context.scene.collection.objects.link(ob)
            keep.append(ob)
            print("scan", name, "%d faces" % len(me.polygons), "%.2f x %.2f x %.2f m" % tuple(hi_ - lo_), flush=True)
        for o in new:
            bpy.data.objects.remove(o)
    for m in {m for ob in keep for m in ob.data.materials if m}:
        dress(m, kind)
    bpy.data.libraries.write(blend, set(keep), path_remap="ABSOLUTE", fake_user=True)
    json.dump(dims, open(meta, "w"))
    return dims


def welded(src):
    """T173: a copy of a scan's full mesh with its photo's seams joined. Decimated unjoined (the library's own copies, which the
    dungeons' walls wear) boulder_01 came apart along half its edges: chips up close, a net once smoothed."""
    import bmesh
    me = src.copy()
    bm = bmesh.new()
    bm.from_mesh(me)
    size = max(max(v.co) for v in bm.verts) - min(min(v.co) for v in bm.verts)
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=size * 1e-5)
    bm.to_mesh(me)
    bm.free()
    if "custom_normal" in me.attributes:
        me.attributes.remove(me.attributes["custom_normal"])
    return me


def calm(me, passes):
    """T173: a scan's mesh smoothed, its corners worn; an open edge stays where it is."""
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-5)
    inside = [v for v in bm.verts if not v.is_boundary]
    for _ in range(passes):
        bmesh.ops.smooth_vert(bm, verts=inside, factor=0.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
    bm.to_mesh(me)
    bm.free()


def make_rocks(parts, kind, soft=False, shade=SHADE):
    """Stands the layout's scanned rocks in the scene (each a copy cut at its join planes and at the ground) and
    keeps their world triangles for the rays."""
    import bpy
    import bmesh
    from mathutils import Matrix
    blend, _ = lib_path(kind)
    with bpy.data.libraries.load(blend, link=False) as (src, dst):
        dst.objects = [n for n in src.objects if n.startswith(("scan_", "whole_"))]
    lib = {o.name: o for o in dst.objects}
    if soft:                      # T173: the pitted scan's mesh is all spikes at this size: calmed, its photo keeps the grain
        for nm in {r[0] for r in parts.rocks}:                  # (the others a little: corners worn, no cut blocks)
            lib[nm].data = lib["whole_" + nm].data
            calm(lib[nm].data, CALM if "boulder_01" in nm else 2)
        for m, nm in {m: o.name for o in lib.values() for m in o.data.materials if m}.items():   # as light as their sheet: the
            for n_ in m.node_tree.nodes:                                          # stones across a join stood out black
                if n_.type == "HUE_SAT" and n_.inputs["Value"].links:
                    vr = n_.inputs["Value"].links[0].from_node
                    vr.inputs["To Min"].default_value, vr.inputs["To Max"].default_value = [
                        v * (PALE if "boulder_01" in nm else 1.0) for v in shade]
    for i, (nm, c, z0, k, yaw, cuts, *tilt) in enumerate(parts.rocks):
        me = lib[nm].data.copy()
        wx, wy, _ = world(np.array(c[0]), np.array(c[1]), np.array(0.0), TILE_M)
        tx, ty = tilt[0] if tilt else (0.0, 0.0)
        if len(tilt) > 1:         # T93e: a crag's stone: stood on end about its centre (z0), stretched upward, smooth
            dz = lib[nm].dimensions.z
            me.transform(Matrix.Translation((float(wx), float(wy), z0)) @ Matrix.Diagonal((1.0, 1.0, tilt[1], 1.0))
                         @ Matrix.Rotation(yaw, 4, "Z") @ Matrix.Rotation(tx, 4, "X") @ Matrix.Rotation(ty, 4, "Y")
                         @ Matrix.Scale(k, 4) @ Matrix.Translation((0.0, 0.0, -dz / 2)))
            me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
        else:
            me.transform(Matrix.Translation((float(wx), float(wy), z0)) @ Matrix.Rotation(yaw, 4, "Z") @ Matrix.Rotation(tx, 4, "X")
                         @ Matrix.Rotation(ty, 4, "Y") @ Matrix.Scale(k, 4))
            if soft:              # T173: the decimated scans' facets showed ("sharp gravel-like chips"): shaded smooth
                me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
        bm = bmesh.new()
        bm.from_mesh(me)
        planes = [((0.0, 0.0, -getattr(parts, "zb", 0.0)), (0.0, 0.0, 1.0), True)]                  # nothing below the ground
        for J, d, front in cuts:                     # (grid point, grid normal, keep the side it points to)
            jw = world(np.array(J[0]), np.array(J[1]), np.array(0.0), TILE_M)
            dw = np.array([d[0] - d[1], -(d[0] + d[1]), 0.0])
            planes.append((tuple(jw), tuple(dw / np.linalg.norm(dw)), bool(front)))
        for co, no, inner in planes:
            bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=co, plane_no=no,
                                   clear_inner=inner, clear_outer=not inner)
        bm.to_mesh(me)
        bm.free()
        ob = bpy.data.objects.new("rock%d" % i, me)
        bpy.context.scene.collection.objects.link(ob)
        if hasattr(me, "calc_loop_triangles"):
            me.calc_loop_triangles()
        tri = np.empty(len(me.loop_triangles) * 3, np.int64)
        me.loop_triangles.foreach_get("vertices", tri)
        co = np.empty(len(me.vertices) * 3)
        me.vertices.foreach_get("co", co)
        if len(tri):
            parts.extra.append((co.reshape(-1, 3), tri.reshape(-1, 3).tolist(), "rock"))


def rock_bounds(parts, dims):
    """Rough world corners of the layout's rocks (for the canvas, before the scene exists)."""
    out = []
    for nm, c, z0, k, yaw, cuts, *rest in parts.rocks:
        dx, dy, dz = dims[nm]
        r = max(dx, dy) / 2 * k / parts.unit
        zs = (max(0.0, z0), z0 + dz * k)
        if len(rest) > 1:                              # a crag's stone stands on end about z0
            r, zs = max(dx, dz) / 2 * k / parts.unit * 1.2, (max(0.0, z0 - dy * k * rest[1] / 2), z0 + dy * k * rest[1] / 2)
        for ex in (-r, r):
            for ey in (-r, r):
                for z in zs:
                    out.append(world(np.array(c[0] + ex), np.array(c[1] + ey), np.array(z), TILE_M))
    for var, c, z0, hgt, yaw in parts.plants:          # T93e
        dx, dy, dz = PDIMS[var]
        hgt = min(hgt, dz * PLANT_UP)                  # T108
        r = max(dx, dy) / 2 * hgt / dz / parts.unit
        for ex in (-r, r):
            for ey in (-r, r):
                for z in (z0, z0 + hgt):
                    out.append(world(np.array(c[0] + ex), np.array(c[1] + ey), np.array(z), TILE_M))
    return np.array(out).reshape(-1, 3)


def build_plants():
    """T93e: imports the plant models once (full detail), each variant stood on its base at the origin, into
    tools/.cache (.blend, and their sizes in .json), like build_library."""
    import json
    import bpy
    from mathutils import Matrix
    import render_props3d as props3d
    blend, meta = lib_path("plants")
    if os.path.exists(blend) and os.path.exists(meta):
        return json.load(open(meta))
    bpy.ops.wm.read_factory_settings(use_empty=True)
    keep, dims = [], {}
    for asset in PLANT_ASSETS:
        before = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=props3d.fetch(asset))
        new = [o for o in bpy.data.objects if o not in before]
        bpy.context.view_layer.update()
        groups = {}
        for o in new:
            if o.type == "MESH" and not ("_LOD" in o.name and "_LOD0" not in o.name):
                rest = o.name[len(asset):]
                key = asset + (rest[:2] if rest.startswith("_") and len(rest) > 1 and rest[1].isalpha() else "")
                groups.setdefault(key, []).append(o)
        for key, obs in groups.items():
            mes = []
            for o in obs:
                me = o.data.copy()
                me.transform(o.matrix_world)
                mes.append(me)
            co = np.concatenate([np.array([v.co[:] for v in me.vertices]) for me in mes])
            lo_, hi_ = co.min(0), co.max(0)
            for j, me in enumerate(mes):
                me.transform(Matrix.Translation((-(lo_[0] + hi_[0]) / 2, -(lo_[1] + hi_[1]) / 2, -lo_[2])))
                ob = bpy.data.objects.new("plant_%s__%d" % (key, j), me)
                bpy.context.scene.collection.objects.link(ob)
                keep.append(ob)
            dims["plant_" + key] = [float(x) for x in hi_ - lo_]
            print("plant", key, "%.2f x %.2f x %.2f m" % tuple(hi_ - lo_), flush=True)
        for o in new:
            bpy.data.objects.remove(o)
    bpy.data.libraries.write(blend, set(keep), path_remap="ABSOLUTE", fake_user=True)
    json.dump(dims, open(meta, "w"))
    return dims


def make_plants(parts):
    """Stands the piece's library plants in the scene (sharing the library's meshes)."""
    if not parts.plants:
        return
    import bpy
    from mathutils import Matrix
    blend, _ = lib_path("plants")
    with bpy.data.libraries.load(blend, link=False) as (src, dst):
        dst.objects = [n for n in src.objects if n.startswith("plant_")]
    lib = {}
    for o in dst.objects:
        lib.setdefault(o.name.split("__")[0], []).append(o)
    for i, (var, c, z0, hgt, yaw) in enumerate(parts.plants):
        hgt = min(hgt, PDIMS[var][2] * PLANT_UP)       # T108: real size (a fern was drawn 4x over, a sorrel leaf 15x)
        wx, wy, _ = world(np.array(c[0]), np.array(c[1]), np.array(0.0), TILE_M)
        M = Matrix.Translation((float(wx), float(wy), z0)) @ Matrix.Rotation(yaw, 4, "Z") @ Matrix.Scale(hgt / PDIMS[var][2], 4)
        for j, so in enumerate(lib[var]):
            ob = bpy.data.objects.new("plant%d_%d" % (i, j), so.data)
            ob.matrix_world = M
            bpy.context.scene.collection.objects.link(ob)


def drape(parts, rng):
    """T93e: creepers, barnacles and wrack laid on whatever a level ray from the camera's side meets first (the
    scanned rocks or the sheet behind them), as small leaf and blade cards."""
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    out = Parts(TILE_M)
    if not parts.strands:
        return out
    Vs, Fs, k = [], [], 0
    for V, F, c in [(V, F, c) for _, V, F, _, _, _, _, c in parts.list] + parts.extra:
        if c in ("body", "rock"):
            Vs += V.tolist()
            Fs += [[i + k for i in f] for f in F]
            k += len(V)
    tree = BVHTree.FromPolygons(Vs, Fs)

    def wdir(n):
        d = np.array([n[0] - n[1], -(n[0] + n[1]), 0.0])
        return d / np.linalg.norm(d)

    def hit(g, n, z):
        o = world(np.array(g[0]), np.array(g[1]), np.array(z), TILE_M) + wdir(n) * 9.0
        loc, nor, _, _ = tree.ray_cast(Vector(o.tolist()), Vector((-wdir(n)).tolist()), 14.0)
        return (np.array(loc[:]), np.array(nor[:])) if loc is not None else (None, None)
    LV, LF, LC = [], [], []

    def leaf(p, nor, s, col):
        u = np.cross(nor, rng.normal(size=3))
        u /= np.linalg.norm(u) + 1e-9
        v = np.cross(nor, u)
        c0 = p + nor * 0.012
        i = len(LV)
        LV.extend([c0 - u * s * 0.5, c0 + v * s * 0.32 + nor * s * 0.15, c0 + u * s * 0.5 + nor * s * 0.25,
                   c0 - v * s * 0.32 + nor * s * 0.15])
        LF.append([i, i + 1, i + 2, i + 3])
        LC.extend([list(col) + [0.0]] * 4)
    for kind, g, n, tg, ztop, L in parts.strands:
        side = wdir(tg)
        if kind in ("creeper", "root"):
            off, z = 0.0, ztop
            while z > max(0.05, ztop - L):
                off += rng.normal(0, 0.012)
                loc, nor = hit(g + tg * off, n, z)
                if loc is not None:
                    near = 1.0 - (ztop - z) / L
                    for _ in range(int(3 + 4 * near)):
                        col = np.array([0.075, 0.13, 0.03]) * rng.uniform(0.75, 1.8)
                        if kind == "root":                     # T134: a root: pale brown, thin, dark in the shade
                            col = np.array([0.07, 0.05, 0.032]) * rng.uniform(0.6, 1.3)
                        leaf(loc + side * rng.normal(0, 0.05 + 0.07 * near) + np.array([0, 0, rng.normal(0, 0.025)]), nor,
                             rng.uniform(0.07, 0.13), col)
                z -= 0.05
        elif kind == "barnacle":
            for _ in range(int(rng.integers(14, 28))):
                loc, nor = hit(g + tg * rng.normal(0, 0.08), n, ztop + rng.normal(0, 0.08))
                if loc is not None:
                    leaf(loc, nor, rng.uniform(0.03, 0.05), np.array([0.66, 0.64, 0.58]) * rng.uniform(0.8, 1.15))
        else:                     # wrack (T108: not a comb): a clump of blades of mixed length and width, each tapering,
            for _ in range(int(rng.integers(3, 9))):   # swaying and curling off the rock, the long ones lying at the foot
                loc, nor = hit(g + tg * rng.normal(0, 0.1), n, ztop + rng.normal(0, 0.06))
                if loc is None:
                    continue
                ln, wd = L * rng.uniform(0.3, 1.3), rng.uniform(0.025, 0.08)
                sway, curl = rng.normal(0, 0.09), rng.uniform(0.02, 0.14)
                hz = np.array([nor[0], nor[1], 0.0])
                hz /= np.linalg.norm(hz) + 1e-9
                col = np.array([0.14, 0.105, 0.025]) * rng.uniform(0.6, 1.35) * np.array([1.0, rng.uniform(0.85, 1.2), 1.0])
                prev = None
                for q in range(5):
                    f = q / 4
                    pt = loc + nor * 0.01 + hz * curl * f * f + side * sway * f * f - np.array([0, 0, ln * f])
                    if pt[2] < 0.012:
                        pt = pt + hz * (0.012 - pt[2]) * 0.9
                        pt[2] = 0.012
                    wq = wd * (1 - 0.75 * f) * (1 + 0.3 * math.sin(f * 7 + sway * 40))
                    a_, b_ = pt - side * wq / 2, pt + side * wq / 2
                    if prev is not None:
                        i = len(LV)
                        LV.extend([prev[0], prev[1], b_, a_])
                        LF.append([i, i + 1, i + 2, i + 3])
                        LC.extend([list(col * (0.8 + 0.4 * f)) + [0.0]] * 4)
                    prev = (a_, b_)
    if LV:
        out.add("drape", np.array(LV), LF, "plant", tint=np.array(LC))
    return out


WORK = None                      # T206: --work <dir>: pictures and their numbers go there, not into the game (file_work puts them in)


def render_variant(pid, n, disp, dims, tmp, light=LIGHT, preview=False, tone=None):
    """Renders variant n of a piece; writes rock_<pid>_<n>.png and rockshadow_<pid>_<n>.png (unless preview) and
    returns its cells and where the piece's frame origin lies in both images."""
    import bpy
    from render_buildings import new_scene
    import render_props3d as props3d
    global H_M
    base = base_of(pid)
    shore = "shore_" in pid
    kind = "shore" if shore else "land"
    H_M = H_TALL if (pid.startswith("tall_") or "drop" in CLIFFS.get(base, {})) else H0     # T93e
    dwn = dwall_of(pid)                               # T134
    if dwn:
        H_M = DW_H
    seed = (zlib.crc32(pid.encode()) + 7919 * n) & 0xFFFF
    boulder = base in BOULDERS or base in CRAGS
    fall = base in FL.FALLS or base == "weir"         # T192 (T180: the mill's weir)
    quay = base in QUAY
    hedge = base in HEDGE                             # T105
    edge, setp = base in EDGES, base in SETS          # T143
    ramp = (base in RAMPART or base in WALKS or hedge or edge or setp) and base != "weir"  # T98, T100 (T116: the weir as the quay)
    if base == "weir":
        H_M = MILL.WEIR_H
        parts = MILL.build_weir(sys.modules[__name__], seed, dims["land"])
    elif edge:
        parts = build_edge(base, EDGES[base], seed)
    elif setp:
        parts = SET_BUILD[SETS[base]["kind"]](base, SETS[base], seed)        # (T144: the Hollow Deep's kinds)
    elif hedge:
        parts = build_hedge(base, HEDGE[base], seed)
    elif base in WALKS:
        parts = build_boardwalk(base, WALKS[base], seed)
    elif ramp:
        parts = PAL.build(sys.modules[__name__], base, RAMPART[base], seed, n, tmp)
    elif quay:                                        # T97
        H_M = QUAY_H
        parts = build_quay(base, QUAY[base], seed)
    elif base in CRAGS:
        parts = build_crag(base, CRAGS[base], seed, dims["land"])
    elif boulder:
        parts = build_boulder(base, BOULDERS[base], shore, seed, dims[kind])
    else:
        parts = build_cliff(base, dict(CLIFFS[base], dw=dwn) if dwn else dict(CLIFFS[base], look=n) if fall else CLIFFS[base], shore, disp, seed, dims[kind])
    if CLIFFS.get(base, {}).get("bones"):            # T107c: the heap in front of the face
        heap_place(parts)
    if CLIFFS.get(base, {}).get("timber"):           # T143: a shored run's timber
        shoring(parts, seed, CLIFFS[base]["timber"])
    if CLIFFS.get(base, {}).get("dress") == "slabs":   # T144: grave slabs stood against the run
        stood_slabs(parts, seed)
    elif CLIFFS.get(base, {}).get("dress") == "niches":   # T144: the Ossuary's niche wall (its bones after the rays)
        niche_wall(parts, seed)
    wall = base in RAMPART                            # T206
    allv = np.concatenate([V for nm, V, *_ in parts.list if nm != "ghost" or not wall] + ([] if quay or ramp else [rock_bounds(parts, dims[kind])])
                          + ([parts.hedge_bounds] if hedge else []) + ([parts.heap_bounds] if hasattr(parts, "heap") else [])
                          + ([parts.fall_bounds] if fall else []))
    sx = allv[:, 0] * PX_PER_M
    sy = -(allv[:, 1] * math.sin(ELEV) + allv[:, 2] * math.cos(ELEV)) * PX_PER_M
    hpx = allv[:, 2].max() * PX_PER_M * math.cos(ELEV)
    gsx, gsy = props3d.game_sun()
    left, top = -sx.min() + 60, -sy.min() + 40 + (-gsy) * hpx
    cw, ch = int(left + sx.max() + 60 + gsx * hpx), int(top + sy.max() + 60)
    sc = new_scene(cw, ch, top, left, 1.0)            # (it resets Blender: textures are loaded after it)
    if not dwn and (base in CLIFFS or base in CRAGS or base == "weir"):
        fill = bpy.data.lights.new("fill", "SUN")         # T173: a faint shadowless light from the camera's side: the hollows
        fill.energy, fill.use_shadow = FILL, False         # and the y faces went black in the game's contrast
        fo = bpy.data.objects.new("fill", fill)
        fo.rotation_euler = (math.radians(50), 0.0, 0.0)
        sc.collection.objects.link(fo)
        if base == "weir":                                # T180: its wing's face toward the race's side is in the shade
            MILL.fill_light(sc, 1.1)
    if os.environ.get("ROCK_THREADS"):                # T206: several side by side (--work)
        sc.render.threads_mode, sc.render.threads = "FIXED", int(os.environ["ROCK_THREADS"])
    sun, sky = LIGHTS[light]
    bpy.data.objects["sun"].data.energy = sun
    sc.world.node_tree.nodes["Background"].inputs["Strength"].default_value = sky
    tex = {"diff": bpy.data.images.load(os.path.join(CACHE, "%s_diff_1k.jpg" % ROCK)),
           "nor": bpy.data.images.load(os.path.join(CACHE, "%s_nor_gl_1k.jpg" % ROCK)),
           "grass": bpy.data.images.load(os.path.join(HERE, "..", "tiles", "saltmere", "grass.png")),
           "soil": bpy.data.images.load(os.path.join(HERE, "..", "tiles", "saltmere", "soil.png")),
           "sand": bpy.data.images.load(os.path.join(HERE, "..", "tiles", "saltmere", "sand.png"))}
    tex["nor"].colorspace_settings.name = "Non-Color"
    if quay:
        tex["diff"] = bpy.data.images.load(granite_image())
    lit = FILL * 0.64 if not dwn and (base in CLIFFS or base in CRAGS or base == "weir") else 0.0
    flat = (LIGHTS["houses"][0] * 0.707 + LIGHTS["houses"][1]) / (sun * 0.707 + sky + lit)   # the grass edge lit like the map's grass
    if wall:
        parts.flat = flat = (LIGHTS["houses"][0] * 0.707 + LIGHTS["houses"][1]) / PAL.light(sc, parts)
    for i, (name, V, F, mat, uv, tint, mixw, cls) in enumerate(parts.list):
        if wall and os.environ.get("RENDER_GREY"):    # (the target panel: shapes only)
            tint[:, :3] = 1.0
        if mat in ("grass", "plant", "soil", "sand", "skirt", "shallows", "moss"):
            tint[:, :3] *= flat
    mats = {k: material(k, tex) for k in ("rock", "box", "grass", "foam", "plant", "soil", "sand", "skirt", "shallows", "moss")}
    if CLIFFS.get(base, {}).get("door", (0,) * 4)[3] == "day":       # T191
        mats["day"] = day_mat(dwn or "warrens")
    mats["holdout"] = holdout_mat()   # T134: the floor in front of a stair down (the game's own floor shows there)
    if ramp:                           # T98: the stakes' grain from the town's timber photo, greyed; stones of the rock photo
        from polyhaven import photo
        photo(WOOD_TEX, kind="nor_gl")
        texw = dict(tex, diff=bpy.data.images.load(wood_image()),
                    nor=bpy.data.images.load(os.path.join(CACHE, "%s_nor_gl_1k.jpg" % WOOD_TEX)))
        texw["nor"].colorspace_settings.name = "Non-Color"
        mats["wood"] = material("rock", texw)
        if wall:
            mats["timber"], mats["land"] = mats["wood"], PAL.land_material(parts)
        make(parts, mats)
        if hedge:                      # T105: the shrubs from the plant library
            make_hedge(parts)
        if dwn:                        # T143: a set piece's faces and stones in its dungeon's stone
            for k in ("rock", "box"):
                grade_stone(mats[k], DWALL[dwn])
        cells = dict(parts.ramp_cells)
    elif quay:                           # T97: one slab's grain, mirrored, about 0.4 m a repeat
        mats["stone"] = mats["box"]
        for nd in mats["box"].node_tree.nodes:
            if nd.type == "TEX_IMAGE":
                nd.extension = "MIRROR"
                nd.projection_blend = 0.15
            if nd.type == "MAP_RANGE":           # T189: wet stone at 0.28 threw the sun back in white squares (T192's falls: the same)
                nd.inputs["To Max"].default_value = 0.5
            if nd.type == "MAPPING" and nd.inputs["Scale"].default_value[0] < 0.6:
                nd.inputs["Scale"].default_value = (1 / 0.42,) * 3
        make(parts, mats)
        cells = footprint(parts, boulder)
    else:
        kit = not dwn and (base in CLIFFS or base in CRAGS or base in BOULDERS)     # T173
        if base in CLIFFS or base in CRAGS or base == "weir":   # T99 round 6: the sheet in the scans' own dappled stone (scan_image), mirrored
            texs = dict(tex, diff=bpy.data.images.load(scan_image()), nor=bpy.data.images.load(scan_image("nor_gl")))
            texs["nor"].colorspace_settings.name = "Non-Color"
            mats["rock"] = material("rock", texs)
            if base == "weir":         # T180: its set stones of the same rock as the stream's
                mats["box"] = material("box", texs)
            for nd in mats["rock"].node_tree.nodes:
                if nd.type == "TEX_IMAGE":
                    nd.extension = "MIRROR"
        dress(mats["rock"], kind)      # T93e: the sheet greyed, cavity-darkened and mossed like the scans in front of it
        dress(mats["box"], kind)       # T99: the scree too
        if kit or dwn:                 # T173: the sheet's own copy, dissolving past an owned join
            for k_ in ("face", "shelf"):
                mats[k_] = mats["rock"].copy()
                dissolve(mats[k_])
        if hasattr(parts, "wood"):     # T100: the stair and jetty in the rampart's timber (T98)
            from polyhaven import photo
            photo(WOOD_TEX, kind="nor_gl")
            texw = dict(tex, diff=bpy.data.images.load(wood_image()),
                        nor=bpy.data.images.load(os.path.join(CACHE, "%s_nor_gl_1k.jpg" % WOOD_TEX)))
            texw["nor"].colorspace_settings.name = "Non-Color"
            mats["wood"] = material("rock", texw)
        make(parts, mats)
        make_rocks(parts, kind, soft=kit or base == "weir" or bool(dwn), shade=DW_SHADE if dwn else SHADE)
        if kit and kind == "land":     # T173
            for m in bpy.data.materials:
                if m is not mats.get("wood"):
                    turf_tops(m, tex["grass"], flat, (0.54, 0.62) if m is mats.get("shelf") else (0.36, 0.5))
        if getattr(parts, "flight_boxes", None):
            make_flight(parts, kind, np.random.default_rng(seed + 5))      # T99 round 5: steps carved from a scan
        for m in bpy.data.materials:   # T99: one tone (TONES) on the sheet, the scans and the stones
            if m is not mats.get("wood"):
                set_tone(m, tone)
        if dwn:                        # T191: no green lids underground (the land's moss, flat on every top): a dark dust, none by the way out
            for m in bpy.data.materials:
                mx = m.node_tree.nodes.get("turf") if m.use_nodes else None
                if mx is not None:
                    sock(mx.inputs, "B_Color").default_value = (0.085, 0.075, 0.06, 1)
                    if "day" in mats:    # (one that the sky lights is a bright toy green)
                        for ln in list(sock(mx.inputs, "Factor_Float").links):
                            m.node_tree.links.remove(ln)
                        sock(mx.inputs, "Factor_Float").default_value = 0.0
        if dwn:                        # T134: the dungeon's own stone
            dw = DWALL[dwn]
            if dwn == "warrens" and "door" in CLIFFS.get(base, {}):    # T143 (T134's note): the Warrens' doors less warm
                mean = sum(dw["grade"]) / 3
                dw = dict(dw, grade=tuple(g + (mean - g) * DOOR_GREY for g in dw["grade"]))
            for m in bpy.data.materials:
                if m is not mats.get("wood"):  # (T143: the shoring keeps its timber's colour)
                    grade_stone(m, dw)
        if fall or BOULDERS.get(base, {}).get("stream") and not FL.STREAM[base].get("dry"):     # T192: the stone wet by the water; then the water run down over it
            wc = parts.fall if fall else (dict(water=(99.0, 100.0)), False, 0.0)        # (a stone's foot only)
            for m in list(bpy.data.materials):
                FL.wet_rock(m, wc[0], parts, H_M, getattr(parts, "cut", 0.45), getattr(parts, "world", world), TILE_M, wc[1])
            bpy.context.scene.cycles.sample_clamp_direct = bpy.context.scene.cycles.sample_clamp_indirect = 2.0    # (the sun's glint on wet stone: white specks)
            mats["froth"] = FL.soft_white("froth", 6.0, 1.7, 1.25, -0.42, 0.86)
            mats["spray"] = FL.soft_white("spray", 1.6, 1.3, 1.0, -0.3, 0.32)
        cells = footprint(parts, boulder)
        if BOULDERS.get(base, {}).get("stream"):
            cells = {(x, 0): "o" if FL.STREAM[base].get("flat") else "#" for x in range(FL.STREAM[base]["w"])}      # (o: walked over)
        if base == "weir":
            cells = MILL.weir_cells()
            FL.make_water(parts, wc[0], H_M, parts.cut, seed, parts.world, TILE_M, mats, wc[1])
            MILL.weir_ground(sys.modules[__name__])
        elif fall:
            FL.make_water(parts, wc[0], H_M, parts.cut, seed, world, TILE_M, mats, wc[1])
            z_ = -parts.cut + 0.006      # below the pool's level: the map's own water shows there
            q_ = [world(np.array(x), np.array(y), np.array(z_), TILE_M) for x, y in ((-0.7, -0.2), (FL.FALLS[base]["n"] - 0.3, -0.2),
                                                                                   (FL.FALLS[base]["n"] - 0.3, 6.2), (-0.7, 6.2))]
            FL.mesh("holdout", q_, [[0, 1, 2, 3]], mats["holdout"])
        if CRAGS.get(base, {}).get("lid"):               # T173: its whole rectangle
            cells = {(x, y): "#" for x in range(CRAGS[base]["size"][0]) for y in range(CRAGS[base]["size"][1])}
        elif CRAGS.get(base, {}).get("dress"):           # (a shelf is walked on; the rest no wider than its rectangle)
            w_, d_ = CRAGS[base]["size"]
            cells = {(x, y): "s" if base.startswith("shelf") else cells.get((x, y), "#" if base.startswith("crest") else ".")
                     for x in range(w_) for y in range(d_)}
        if not CLIFFS.get(base, {}).get("dress"):     # (T144 drafts 1-3: the roots draped from the lip hung over the slabs
            make(drape(parts, np.random.default_rng(seed + 11)), mats)   # and the niches as "poles" and "bars")
        make_plants(parts)
        if hasattr(parts, "heap"):     # T107c: after the rays and the stone's grade (the floor's tiles under it are
            bone_wall(parts, seed)     # gen_dungeon.py's impassable ground; the heap keeps bonepile's colours)
        if hasattr(parts, "niches"):   # T144: the niches' bones, after the rays and the grade
            niche_bones(parts, seed)
    if os.environ.get("RENDER_GREY"):  # T143: the target panel's shape renders
        MILL.grey(parts.water) if base == "weir" else clay() if base in CLIFFS and not dwn or base in CRAGS else grey_scene()
    img, shadow = props3d.render_passes(sc, tmp, 32, ao_floor=0.1, ground_z=-parts.cut if fall else 0.0,
                                       model_z=-PAL.DD - 0.3 if wall else None, shade=PAL.SHADOW_K ** 2 if wall else 1.0)       # (T206: the plane lay over the ditch: black)
    if wall:
        shadow = PAL.share(parts.land, shadow, left, top)
        shadow[shadow < 0.03] = 0.0
        faint = np.array(img)
        faint[faint[..., 3] < 6] = 0
        img = Image.fromarray(faint, "RGBA")
    if not quay and not ramp:          # T99: a soft contact shadow (blurred ~4 px)
        for ax in (0, 1, 0, 1):
            k = np.ones(5) / 5
            shadow = np.apply_along_axis(lambda r: np.convolve(r, k, mode="same"), ax, shadow)
        shadow[shadow < 0.03] = 0.0
    if not boulder and not ramp and base != "weir":     # a cliff's shadow only on the low ground: in front of its face, or beyond a free end
        P, N, free = parts.base
        ys, xs = np.nonzero(shadow > 0)
        gm, gp = (xs + 0.5 - left) / 48.0, (ys + 0.5 - top) / 32.0
        g = np.stack([(gp + gm) / 2, (gp - gm) / 2], 1)
        keep = np.zeros(len(xs), bool)
        for c0 in range(0, len(xs), 20000):
            gg = g[c0:c0 + 20000]
            i = ((gg[:, None, :] - P[None, :, :]) ** 2).sum(-1).argmin(1)
            rel = gg - P[i]
            along = (rel * np.stack([N[i][:, 1], -N[i][:, 0]], 1)).sum(1)
            keep[c0:c0 + 20000] = ((rel * N[i]).sum(1) > 0.0) | ((i == 0) & (along < 0) & free[0]) | ((i == len(P) - 1) & (along > 0) & free[1])
            if not dwn:                # T173: past a join the ground is the neighbour's to shade (two shadows made a dark bar)
                keep[c0:c0 + 20000] &= ~(((i == 0) & (along < 0) & (not free[0])) | ((i == len(P) - 1) & (along > 0) & (not free[1])))
        shadow[ys[~keep], xs[~keep]] = 0.0
        out = np.zeros(shadow.shape, bool)       # T173: beyond a free end no ground is raised: the trim below cut its shadow in bars
        if not dwn and any(free):
            i_ = ((g[:, None, :] - P[[0, -1]][None]) ** 2).sum(-1)
            for e_, t_ in ((0, -1), (-1, 1)):
                if free[e_]:
                    d_ = np.array([N[e_][1], -N[e_][0]]) * t_
                    out[ys, xs] |= keep & (((g - P[e_]) * d_).sum(1) > 0) & (i_[:, e_] <= i_[:, -1 - e_])
    a = np.asarray(img)[..., 3]
    for x in range(a.shape[1]) if not (boulder or ramp or fall or base == "weir") else []:   # no shadow above a cliff's top edge: that ground is the raised
        col = np.nonzero(a[:, x] > 128)[0]               # ground (T93e: not for boulders and crags, whose scree and shrubs
        if len(col):                                     # cut the shadow behind them into strips)
            up_ = slice(0, max(0, col[0] - 1))
            shadow[up_, x] = np.where(out[up_, x], shadow[up_, x], 0.0) if base in CLIFFS and not dwn else 0.0
    bx0, by0, bx1, by1 = img.getbbox()
    bx0, by0 = max(0, bx0 - 1), max(0, by0 - 1)
    if fall:                           # T192: even, for its half-size flow picture
        bx0, by0, bx1, by1 = bx0 // 2 * 2, by0 // 2 * 2, (bx1 + 2) // 2 * 2 - 1, (by1 + 2) // 2 * 2 - 1
        flow = FL.flow_pass(sc, tmp, parts.water, (bx0, by0, bx1 + 1, by1 + 1))
    img = img.crop((bx0, by0, min(cw, bx1 + 1), min(ch, by1 + 1)))
    sharp = img.convert("RGB").filter(ImageFilter.UnsharpMask(radius=1, percent=50, threshold=0))
    sharp.putalpha(img.getchannel("A"))
    if preview:
        return sharp
    if wall:                           # T206: colours in steps of 4: no eye sees it, and the file is a third smaller (the web build is lossless)
        q_ = np.asarray(sharp).astype(int)
        sharp = Image.fromarray(np.where(q_[..., 3:] > 0, np.minimum((q_ + 2) // 4 * 4, [252, 252, 252, 255]), 0).astype(np.uint8), "RGBA")
    outd = WORK or piece_dir(pid)
    # (T192: the falls keep every colour: 256 with their soft alpha made speckle of the froth and the strands)
    (sharp if fall or wall else sharp.quantize(256, method=Image.Quantize.FASTOCTREE)).save(os.path.join(outd, "rock_%s_%d.png" % (pid, n)), optimize=True)
    if fall:
        FL.quartered(flow).save(os.path.join(outd, "rockflow_%s_%d.png" % (pid, n)), optimize=True)
    if fall:                           # T192: still water shows a shade that stops short of nothing
        shadow = np.clip((shadow - 0.03) / 0.97, 0, 1)
    shadow = props3d.fade_rim(shadow)      # T188
    syy, sxx = np.nonzero(shadow > 0)
    s0x, s0y = max(0, sxx.min() - 1), max(0, syy.min() - 1)
    sh = props3d.shadow_image(shadow[s0y:syy.max() + 2, s0x:sxx.max() + 2])
    if wall:                           # T206: kept smaller; on a whole number of its pixels, so none falls half outside
        k_ = round(1 / PAL.SHADOW_K)
        w_, h_ = -(-sh.width // k_), -(-sh.height // k_)
        full = Image.new("RGBA", (w_ * k_, h_ * k_))
        full.paste(sh)
        sh = full.resize((w_, h_), Image.BOX)
    sh.save(os.path.join(outd, "rockshadow_%s_%d.png" % (pid, n)), optimize=True)
    print(pid, n, "%dx%d" % img.size, "%d rocks" % len(parts.rocks), flush=True)
    info = {"cells": cells, "o": (left - bx0, top - by0), "so": (left - s0x, top - s0y)}
    if wall:
        info["sk"] = PAL.SHADOW_K
    if hasattr(parts, "glass"):        # T98: the gate lantern's glass, in this image's pixels (lit at night, as T90's)
        g = parts.glass
        info["glass"] = (round(left + g[0] * PX_PER_M - bx0, 1),
                         round(top - (g[1] * math.sin(ELEV) + g[2] * math.cos(ELEV)) * PX_PER_M - by0, 1))
    return info


def crag_lean(rng, TM, Z):
    """T107d: the shoulder's own breaks: ledges and slabs in its face."""
    return wsum(waves(rng, 2, 9, 0.25, 0.9, 0.5), TM, Z) + 0.6 * np.clip(wsum(waves(rng, 2, 4, 0.4, 1.0, 0.5), TM, Z) + 0.5, 0, 1)


def terrace(x, n):
    """T107d draft 4: ledges along a lip that stay one surface: each of n steps flat, then rising over its last third
    (np.floor's hard steps tore the mesh into shards: the owner's "low poly glitchy look")."""
    k = np.floor(x * n)
    return np.clip((k + smooth((x * n - k - 0.67) / 0.33)) / n, 0, 1)


def heap_place(parts):
    """T107c: where a bones piece's heap lies: the middle of its run on the base line, the face's outward normal and the
    run's width (m); its bounds for the canvas."""
    P, N, _ = parts.base
    i = len(P) // 2
    c, out = P[i], N[i] / np.linalg.norm(N[i])
    along = np.array([out[1], -out[0]])
    W = float(np.linalg.norm(P[-1] - P[0])) * parts.unit
    parts.heap = (c, out, W)
    U = parts.unit
    pts = [c + along * a / U + out * d / U for a in (-W / 2 - 0.3, W / 2 + 0.3) for d in (-BONE_BACK, BONE_OUT + 0.75)]
    parts.heap_bounds = np.concatenate([world(np.array([p[0] for p in pts]), np.array([p[1] for p in pts]), np.full(len(pts), z), TILE_M)
                                        for z in (0.0, BONE_H + 0.4)])


def bone_wall(parts, seed):
    """T107c: the heap against a bones piece's face: a core of dark earth sloping from BONE_H at the wall to the floor
    BONE_OUT out, full height from side to side (it blocks the dead end), lumpy, under render_props3d.py bone_heap's
    layers of limb bones, ribs, skulls and broken bits (dirty, as T107b's draft 3's heaps). The root sits on the base
    line's middle, local x along the run, local -y out of the wall."""
    import random
    import render_props3d as props3d
    c, out, W = parts.heap
    bx, by = out[0] - out[1], -(out[0] + out[1])          # the outward direction in Blender's world
    root = props3d.prop_root("boneheap", 0)
    root.location = tuple(world(np.array(c[0]), np.array(c[1]), 0.0, TILE_M))
    root.rotation_euler = (0, 0, math.atan2(bx, -by))
    rng, nrng = random.Random(seed + 107), np.random.default_rng(seed + 107)
    D, B = BONE_OUT, BONE_BACK
    Hc = BONE_H / ((D + 0.35) / (D + B)) ** 0.85            # BONE_H where the face stands (~0.35 m behind the base line)
    lump = waves(nrng, 2, 10, 0.2, 1.1, 0.11)
    # T107d (art lead on draft 1: "a wedge with twigs on it", a smooth ramp with straight edges and base): big lumps and
    # knobs, one side slumped lower and spilling further, the foot's line wandering in and out
    big = waves(nrng, 2, 6, 0.7, 1.6, 0.16)   # (draft 4: broad, no tents)
    foot = waves(nrng, 1, 3, 0.9, 2.0, 0.1)    # (draft 4: wider swings; 0.3-0.9 m ones folded the slope into tents)
    flank = waves(nrng, 1, 4, 0.4, 1.0, 0.15)          # draft 3 (art lead: "straight-sided"): its sides wander too
    side = 1.0 if rng.random() < 0.5 else -1.0
    knobs = [(rng.uniform(-0.8, 0.8) * W / 2, rng.uniform(0.1, 0.8) * D, rng.uniform(0.38, 0.6), rng.uniform(0.15, 0.3))
             for _ in range(7)]
    xn = rng.uniform(-0.5, 0.5) * W / 2                 # draft 3: a collapsed notch down the slope

    def hgt0(x, y):
        d = -y
        sx = side * x / (W / 2)
        Dx = D * (1 + float(wsum(foot, np.array(x)))) + 0.4 * max(0.0, sx)
        f = min(1.0, max(0.0, (Dx - d) / (Dx + B)))
        s = max(0.0, 1 - (abs(x) / (W / 2 + 0.1 + float(wsum(flank, np.array(d))))) ** 2.5)
        slump = 1 - 0.4 * float(smooth(np.array((sx - 0.05) / 0.8)))
        kn = sum(a * math.exp(-((x - mx) ** 2 + (d - md) ** 2) / r ** 2) for mx, md, r, a in knobs)
        lumps = float(wsum(lump, np.array(x), np.array(d))) + float(wsum(big, np.array(x), np.array(d)))
        notch = 0.55 * math.exp(-((x - xn) / 0.3) ** 2) * 4 * f * (1 - f)
        return max(0.0, Hc * slump * f ** 1.15 * s ** 0.5 + (lumps * f ** 0.4 + kn * f ** 0.3) * s - notch)

    xs = np.linspace(-W / 2 - 0.15, W / 2 + 0.15, 60)
    ds = np.linspace(-B, D + 0.62, 60)
    G = np.array([[hgt0(x, -d) for x in xs] for d in ds])
    for _ in range(10):        # draft 4 (owner on draft 3: "a low poly glitchy look"): the field blurred ~12 cm, so no
        G = np.pad(G, 1, mode="edge")                   # crease, kink or tooth reaches the mesh; the bones lie on it too
        G = (G[:-2, 1:-1] + G[2:, 1:-1] + G[1:-1, :-2] + G[1:-1, 2:] + 2 * G[1:-1, 1:-1]) / 6

    def hgt(x, y):
        fi = float(np.clip((-y - ds[0]) / (ds[1] - ds[0]), 0, len(ds) - 1.001))
        fj = float(np.clip((x - xs[0]) / (xs[1] - xs[0]), 0, len(xs) - 1.001))
        i, j, a, b = int(fi), int(fj), fi - int(fi), fj - int(fj)
        return float(G[i, j] * (1 - a) * (1 - b) + G[i + 1, j] * a * (1 - b) + G[i, j + 1] * (1 - a) * b + G[i + 1, j + 1] * a * b)
    V = [(x, -d, G[k, i]) for k, d in enumerate(ds) for i, x in enumerate(xs)]
    nx = len(xs)
    F = [(j * nx + i, j * nx + i + 1, (j + 1) * nx + i + 1, (j + 1) * nx + i) for j in range(len(ds) - 1) for i in range(nx - 1)]
    core = props3d.fade_edge(props3d.tinted_mat("heapcore", props3d.FLOOR_PHOTO, (0.42, 0.39, 0.36), 0.95, grey=0.5,
                                                stain=0.4, stain_scale=9), D * 0.8, D * 1.06, 0.12)
    o = props3d.mesh_obj("heapcore", V, F, [(v[0] / 1.8, v[1] / 1.8) for v in V], core, root)
    for p in o.data.polygons:
        p.use_smooth = True

    def spot(r, kind):
        x = r.uniform(-W / 2, W / 2) * 0.96
        if kind == "bits" or (kind in ("long", "rib") and r.random() < 0.2):   # spilled loose over its foot (T107d)
            return x, -D * r.uniform(0.78, 1.25)
        return x, -(-0.25 + (D + 0.1) * r.random() ** 1.15)
    # T107d (art lead: "one fine stick texture, straw or brushwood"): fewer bones and the big ones (femurs, shins, upper
    # arms at the top of their real size), skulls lying on top, darker and weathered, the earth showing between them
    props3d.bone_heap(root, rng, nrng, W / 2, BONE_H, 170, 55, 40, 110, None, dirty=True, out=0.3, shape=(hgt, spot), big=True)


KEEP_FOOT = set(QUAY) | {"jetty_y"}    # T109: wear only, so the quay's and the jetty's cells stay as T97 and T100
#                                     laid them (the rays found a cell or two more or less as the stones tilt and split)


def piece_dir(pid):
    """T134: the dungeons' walls live in their dungeon's theme folder (T136: the Hollow Deep's in tiles/hollow/)."""
    from render_buildings import OUT
    return os.path.join(OUT, "..", dwall_of(pid)) if dwall_of(pid) else OUT


def grade_stone(mat, dw):
    """T134: multiplies a rock or soil material's colour by the dungeon's grade (the scans' grey becomes sandstone, or cold
    green-black wet stone); fading ground layers and the plant cards keep their own."""
    if mat.name.startswith("plant"):     # (T191: a fern by the way out: a toy's green under the sky's light)
        dw = dict(dw, grade=(0.62, 0.42, 0.5), value=0.8, damp=0.2)
    if not mat.use_nodes or mat.name.startswith(("foam", "grass", "wood")):
        return
    nt = mat.node_tree
    bsdf = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
    if bsdf is None or not bsdf.inputs["Base Color"].links:
        return
    src = bsdf.inputs["Base Color"].links[0].from_socket
    m = nt.nodes.new("ShaderNodeMix")
    m.data_type, m.blend_type = "RGBA", "MULTIPLY"
    sock(m.inputs, "Factor_Float").default_value = 1.0
    nt.links.new(src, sock(m.inputs, "A_Color"))
    sock(m.inputs, "B_Color").default_value = (*[c * dw["value"] for c in dw["grade"]], 1.0)
    nt.links.new(sock(m.outputs, "Result_Color"), bsdf.inputs["Base Color"])
    rough = bsdf.inputs["Roughness"]           # no glare off a scan (a wet stone shines a little, a dry one not at all)
    mx = nt.nodes.new("ShaderNodeMath")
    mx.operation = "MAXIMUM"
    if rough.links:
        nt.links.new(rough.links[0].from_socket, mx.inputs[0])
    else:
        mx.inputs[0].default_value = rough.default_value
    mx.inputs[1].default_value = 0.92 - 0.6 * dw["damp"]
    nt.links.new(mx.outputs[0], rough)


def theme_of(pid):
    return dwall_of(pid) or "saltmere"     # T136: each dungeon its own theme


# --- T143: set pieces in the Warrens' runs (owner, Gate 16: "Set pieces in runs"; tools/gen_dungeon.py SET_PIECES lays
# them). Each floor its own, all `dwall_warrens_<id>` in the wall kit's camera and sun: the Upper Runs a curtain of roots
# hanging across a run (roots_x3/_y3: a line of 3 tiles across the run, its cells 'o': walked through, the hero under the
# see-through window), the Deep Runs a shored run (timber_x4/_y4: the kit's run of 4 with posts, laggings and a cap) and
# the same with its cap come down across the run (beam_x4/_y4: one post snapped, the beam's foot on the floor), the
# Cinder Galleries a chasm across a gallery crossed on a plank bridge (bridge_x4: two logs over the gap, planks across,
# a rope on posts; its deck 'p', walkable over the void). Every Warrens floor's near (down-screen) edges break into the
# black (lip_x/_y: the floor's edge bitten ragged, a short broken face under it, rubble on the lip; T135's Weatherby
# note: "a straight cut to black"), and a chasm's near edge falls away in a rendered face (drop_x/_y). Lips and drops are
# written as decals (decal_<id>_<n>, anchored at their tile's centre: world.gd draws them under whoever stands by them),
# since they lie below the floor: a piece sorted with the actors would cover a hero on the bridge in front of the face.
SETS = {"roots_x3": dict(kind="roots", line=((-0.5, 0.0), (2.5, 0.0))),
        "roots_y3": dict(kind="roots", line=((0.0, 2.5), (0.0, -0.5))),
        "bridge_x4": dict(kind="bridge", span=(0.35, 4.65), rows=(0, 1))}   # frame (0, 0): the west lip; the gap x 1-3
EDGES = {"lip_x": dict(axis="x", h=0.8, n=4), "lip_y": dict(axis="y", h=0.8, n=4),
         "drop_x": dict(axis="x", h=2.6, n=3), "drop_y": dict(axis="y", h=2.6, n=3)}
CLIFFS["timber_x4"] = dict(path=CLIFFS["run_x4"]["path"], timber="shored")
CLIFFS["timber_y4"] = dict(path=CLIFFS["run_y4"]["path"], timber="shored")
CLIFFS["beam_x4"] = dict(path=CLIFFS["run_x4"]["path"], timber="fallen")
CLIFFS["beam_y4"] = dict(path=CLIFFS["run_y4"]["path"], timber="fallen")
JOINS.update({"timber_x4": JOINS["run_x4"], "beam_x4": JOINS["run_x4"], "timber_y4": JOINS["run_y4"], "beam_y4": JOINS["run_y4"]})
JOINS.update({k: (None, None) for k in list(SETS) + list(EDGES)})
T143_SET = ["roots_x3", "roots_y3", "timber_x4", "timber_y4", "beam_x4", "beam_y4", "bridge_x4", "lip_x", "lip_y",
            "drop_x", "drop_y", "opening_x", "opening_y", "stair_up", "stair_down"]
T143_NAMES = ["dwall_warrens_" + p for p in T143_SET]
T143_DRAFT = ["roots_x3", "timber_x4", "beam_x4", "bridge_x4", "lip_x", "lip_y", "drop_y"]
DOOR_GREY = 0.3          # T143 (T134's note): the Warrens' doors less warm: their grade this far toward grey
TIMBER_TINT = (0.62, 0.55, 0.48)
TIMBER_PALE = 2.2        # the bridge's planks and the fallen beam, weathered pale (owner, draft 2: "Yes, lighter timber")


def tube_mesh(P, R, sides=6):
    """A tube swept along the polyline P (n, 3) with radii R (n,): (V, quads, uv)."""
    P, R = np.asarray(P, float), np.asarray(R, float)
    T = np.gradient(P, axis=0)
    T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-9
    ref = np.where(np.abs(T[:, :1]) > 0.9, [[0, 1.0, 0]], [[1.0, 0, 0]])
    N1 = np.cross(T, ref)
    N1 /= np.linalg.norm(N1, axis=1, keepdims=True)
    N2 = np.cross(T, N1)
    ang = np.linspace(0, math.tau, sides, endpoint=False)
    V = P[:, None, :] + R[:, None, None] * (np.cos(ang)[None, :, None] * N1[:, None, :] + np.sin(ang)[None, :, None] * N2[:, None, :])
    n = len(P)
    F = [[i * sides + k, i * sides + (k + 1) % sides, (i + 1) * sides + (k + 1) % sides, (i + 1) * sides + k]
         for i in range(n - 1) for k in range(sides)]
    seg = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    uv = np.stack(np.broadcast_arrays((np.arange(sides) / sides)[None, :] * 0.2, seg[:, None] * 0.6), -1).reshape(-1, 2)
    return V.reshape(-1, 3), F, uv


def stone(parts, rng, p, size, name="stone", tint=None, cls=None):
    """A broken stone ~size m lying at world point p (box-mapped rock)."""
    a = rng.uniform(0, math.tau)
    t = np.array([math.cos(a), math.sin(a), 0.0])
    e1 = np.array([-t[1], t[0], 0.0])
    g = rng.uniform(0.75, 1.05)
    block(parts, rng, name, np.asarray(p, float), t, e1, np.array([0, 0, 1.0]), -size / 2, size / 2,
          -size * rng.uniform(0.3, 0.5), size * rng.uniform(0.3, 0.5), -0.01, size * rng.uniform(0.35, 0.6),
          list(tint or (g, g * 0.97, g * 0.93)) + [0.0], mat="box", cls=cls, chamf=size * 0.2, chip=size * 0.15,
          rough=size * 0.04, ends=size * 0.1, step=max(0.02, size / 4), chips_m=6.0)


def build_edge(base, spec, seed):
    """T143: a floor tile's near edge (axis x: the void at +y; y: at +x) broken into the black: the bite line wanders
    0.03-0.3 tile into the floor (the game's ground behind it shows; the face hides the straight cut), a face of broken
    strata falls `h` m from it, darkening to black, stones lie on the lip and lodge down the face. Runs 0.06 tile past
    each end of its tile so the next tile's face overlaps it."""
    parts = Parts(TILE_M)
    rng = np.random.default_rng(seed)
    H, U = spec["h"], parts.unit
    out = np.array([0.0, 1.0]) if spec["axis"] == "x" else np.array([1.0, 0.0])
    along = np.array([1.0, 0.0]) if spec["axis"] == "x" else np.array([0.0, -1.0])
    ns, nz = 44, 30 if H > 1.5 else 12
    s = np.linspace(-0.56, 0.56, ns)
    ph = rng.uniform(0, math.tau, 6)
    H *= rng.uniform(0.7, 1.25)                    # draft 2 (the Surveyor: "an even, repeated ragged lip"): each its own
    amp = rng.uniform(0.6, 1.5)
    bite = (0.13 + amp * 0.09 * np.sin(s * 5.3 + ph[0]) + 0.06 * np.sin(s * 13.1 + ph[1]) + 0.035 * np.sin(s * 29 + ph[2]))
    bite += np.where(rng.random(ns) < 0.1, rng.uniform(0.05, 0.14, ns), 0.0)
    if rng.random() < 0.5:                          # a collapsed notch
        c0 = rng.uniform(-0.3, 0.3)
        bite += rng.uniform(0.1, 0.2) * np.clip(1 - np.abs(s - c0) / rng.uniform(0.08, 0.18), 0, 1)
    bite = np.clip(np.convolve(np.pad(bite, 1, mode="edge"), [0.25, 0.5, 0.25], mode="valid"), 0.03, 0.38)
    bite *= np.clip((0.56 - np.abs(s)) / 0.12, 0.45, 1.0)           # the ends meet the next tile's at ~0.05
    z = -H * (np.linspace(0, 1, nz) ** 1.15)
    S, Z = np.meshgrid(s, z, indexing="ij")
    Zf = Z * (1.0 + 0.3 * np.sin(S * 4.1 + ph[1]) + 0.15 * np.sin(S * 11.3 + ph[2]))[...]   # the black comes up unevenly
    beds = 0.05 * np.sin(Z * 9.0 + 1.3 * np.sin(S * 3 + ph[3])) + 0.035 * np.sin(Z * 23 + S * 4 + ph[4])
    ledge = 0.06 * np.clip(np.sin(Z * 3.1 + ph[5]), 0, 1) * (1 + np.sin(S * 7))
    d = -bite[:, None] + (beds + ledge) / U - Z * 0.12 / U + rng.normal(0, 0.006, S.shape)   # leaning out a little
    G = 0.5 * out[None, None, :] + S[..., None] * along[None, None, :] + d[..., None] * out[None, None, :]
    V = world(G[..., 0], G[..., 1], Z, TILE_M).reshape(-1, 3)
    shade = 1.2 * np.clip(1.0 + Zf / (0.8 * H), 0.0, 1.0) ** 1.4      # (draft 2: its broken top caught by the light)
    tint = np.stack([shade * 0.95, shade * 0.9, shade * 0.84, np.zeros_like(shade)], -1).reshape(-1, 4)
    parts.add("face", V, grid_faces(ns, nz), "box", tint=tint)
    P0 = 0.5 * out[None, :] + s[:, None] * along[None, :] - bite[:, None] * out[None, :]
    for k in range(int(rng.integers(5, 9))):       # stones on the lip, a few out over it
        i = int(rng.integers(3, ns - 3))
        back = rng.uniform(-0.02, 0.22)
        g = P0[i] - out * back
        stone(parts, rng, world(g[0], g[1], 0.0, TILE_M), rng.uniform(0.05, 0.16))
    for k in range(int(rng.integers(8, 16))):      # grit
        i = int(rng.integers(1, ns - 1))
        g = P0[i] - out * rng.uniform(0.0, 0.3)
        stone(parts, rng, world(g[0], g[1], 0.0, TILE_M), rng.uniform(0.02, 0.05))
    for k in range(int(rng.integers(2, 5) if H > 1.5 else rng.integers(1, 3))):   # lodged down the face on its ledges
        i = int(rng.integers(4, ns - 4))
        zz = -rng.uniform(0.15, 0.6) * H
        j = int(np.argmin(np.abs(z - zz)))
        g = G[i, j] + out * rng.uniform(0.02, 0.08)
        stone(parts, rng, world(g[0], g[1], zz, TILE_M), rng.uniform(0.08, 0.2), tint=[0.6 * (1 + zz / H)] * 3)
    parts.ramp_cells = {}
    return parts


def build_roots(base, spec, seed):
    """T143: a curtain of roots hanging across a run from the dark over it: 60-80 strands along the line, thick ones
    twisting down to ~0.4-1.6 m over the floor, hair roots thinning to nothing, clods of earth caught in them; their tops
    fade into the black as the walls' broken tops do. Walked through: its cells 'o'."""
    parts = Parts(TILE_M)
    rng = np.random.default_rng(seed)
    (ax, ay), (bx, by) = spec["line"]
    A, B = np.array([ax, ay], float), np.array([bx, by], float)
    L = float(np.linalg.norm(B - A))
    across = np.array([-(B - A)[1], (B - A)[0]]) / L
    for k in range(int(rng.integers(105, 125))):     # draft 2 (the Surveyor: "a smudge"): denser, over the run's width
        f = (k + rng.uniform(0.2, 0.8)) / 125 * 0.98 + 0.01
        g = A + (B - A) * f + across * rng.normal(0, 0.12)
        thick = rng.random() < 0.3
        top = rng.uniform(2.5, 2.9)
        bot = rng.uniform(0.35, 1.0) if thick else rng.uniform(0.6, 1.9) * (0.8 + 0.4 * math.sin(f * 9))
        n = 18
        zs = np.linspace(top, bot, n)
        w0 = world(g[0], g[1], 0.0, TILE_M)
        sway = np.cumsum(rng.normal(0, 0.025 if thick else 0.04, (n, 2)), 0) * np.linspace(0, 1, n)[:, None] ** 0.7
        P = np.stack([w0[0] + sway[:, 0], w0[1] + sway[:, 1], zs], 1)
        r0 = rng.uniform(0.022, 0.045) if thick else rng.uniform(0.004, 0.014)
        R = r0 * (1 - 0.85 * np.linspace(0, 1, n) ** 1.3) + 0.0015
        V, F, uv = tube_mesh(P, R, 6 if thick else 4)
        sh = np.clip((2.45 - V[:, 2]) / 0.6, 0.0, 1.0)
        t = rng.uniform(0.75, 1.15) * np.array(TIMBER_TINT)
        parts.add("root%d" % k, V, F, "wood", uv=uv, tint=np.stack([sh * t[0], sh * t[1], sh * t[2], 0 * sh], 1), cls="roots")
        if thick and rng.random() < 0.5:           # a side root and a clod
            j = int(rng.integers(5, 12))
            Q = P[j] + np.cumsum(np.vstack([[0, 0, 0], rng.normal(0, 0.05, (7, 3)) + [0, 0, -0.06]]), 0)
            V, F, uv = tube_mesh(Q, np.linspace(R[j] * 0.5, 0.0015, 8), 4)
            parts.add("side%d" % k, V, F, "wood", uv=uv, tint=np.tile(list(t * 0.9) + [0.0], (len(V), 1)), cls="roots")
            if rng.random() < 0.6:
                stone(parts, rng, P[j + 2] - [0, 0, 0.03], rng.uniform(0.04, 0.09), name="clod", tint=(0.42, 0.34, 0.27), cls="roots")
    cells = {}
    for k in range(int(round(L))):
        c = A + (B - A) * (k + 0.5) / L
        cells[(int(round(c[0])), int(round(c[1])))] = "o"
    parts.ramp_cells = cells
    return parts


def build_bridge(base, spec, seed):
    """T143: a plank bridge over a chasm 3 tiles wide: two logs laid across it on the lips, split planks across them
    (worn, one or two gone, one cracked), a rope hand-line on posts on its up-screen side. Its deck 'p'."""
    parts = Parts(TILE_M)
    rng = np.random.default_rng(seed)
    x0, x1 = spec["span"]
    r0, r1 = spec["rows"]
    c, half = (r0 + r1) / 2, (r1 - r0) / 2 + 0.4
    U = parts.unit
    o0 = world(0.0, 0.0, 0.0, TILE_M)
    tdir = world(1.0, 0.0, 0.0, TILE_M) - o0
    tdir /= np.linalg.norm(tdir)
    ndir = world(0.0, 1.0, 0.0, TILE_M) - o0
    ndir /= np.linalg.norm(ndir)
    up = np.array([0, 0, 1.0])
    tn = lambda k=1.0: [v * k * rng.uniform(0.85, 1.1) for v in TIMBER_TINT] + [0.0]
    for side in (-1, 1):                            # the logs
        o = world(x0, c + side * (half - 0.2), 0.0, TILE_M)
        block(parts, rng, "log", o, tdir, ndir, up, 0.0, (x1 - x0) * U, -0.12, 0.12, 0.0, 0.22, tn(1.5), chamf=0.06,
              chip=0.03, sag=0.06, cracks=(1,), ends=0.04, step=0.1, cls=None)
    gx = x0 + 0.25
    while gx < x1 - 0.3:
        w = rng.uniform(0.17, 0.27) / U
        mid = gx + w / 2
        if not (1.2 < mid < 3.8 and rng.random() < 0.07):     # a plank or two gone over the gap
            jit = rng.uniform(-0.04, 0.04)
            block(parts, rng, "plank", world(mid, c, 0.215, TILE_M), ndir, tdir, up, -half * U + jit + rng.uniform(0, 0.05),
                  half * U + jit - rng.uniform(0, 0.05), -w * U / 2 + 0.006, w * U / 2 - 0.006, 0.0, 0.045,
                  tn(TIMBER_PALE * rng.uniform(0.8, 1.15)), cls="deck", chamf=0.01, chip=0.025, rough=0.003,
                  sag=rng.uniform(-0.01, 0.015), cracks=(1,) if rng.random() < 0.4 else (), ends=0.03, step=0.1)
        gx += w
    for gxp in (x0 + 0.15, x1 - 0.15):              # the hand-line's posts, on the lips, and the rope
        hewn_post(parts, rng, world(gxp, c - half + 0.05, 0.0, TILE_M), tdir, 1.0, 0.1, 0.1, tn(0.9), foot=-0.05,
                  name="railpost", chamf=0.015, cracks=(0,))
    n = 24
    f = np.linspace(0, 1, n)
    P = world(x0 + 0.15 + (x1 - x0 - 0.3) * f, np.full(n, c - half + 0.05), 0.95 - 0.28 * np.sin(math.pi * f), TILE_M)
    V, F, uv = tube_mesh(P, np.full(n, 0.016), 5)
    parts.add("rope", V, F, "wood", uv=uv, tint=np.tile([0.55, 0.48, 0.38, 0.0], (len(V), 1)))
    parts.ramp_cells = {(i, j): "p" for i in range(int(round(x0 - 0.35)), int(round(x1 - 0.65)) + 1) for j in range(r0, r1 + 1)}
    return parts


# T116: the mill's weir (tools/gen_world.py lays it across the river where the race leaves it, at T115's site)
SETS["weir"] = dict(kind="weir", span=(-0.45, 3.35))      # frame (0, 0): its west end, by the race's mouth; the east bank at 3.4
JOINS["weir"] = (None, None)


def shoring(parts, seed, kind):
    """T143: timber in front of a run of 4 (parts.base): three posts on sills, a cap over them, split laggings between
    them and the rock; `fallen`: the right post snapped at the knee, its cap come down across the run, its foot on the
    floor ~2 m out, the post's top lying by the stump, stone fallen with it."""
    rng = np.random.default_rng(seed + 143)
    parts.wood = True
    P, N, _ = parts.base
    A, B = np.asarray(P[0], float), np.asarray(P[-1], float)
    n = np.asarray(N[len(N) // 2], float)
    n /= np.linalg.norm(n)
    U = parts.unit
    w = lambda f, out_m, z=0.0: world(*(A + (B - A) * f + n * out_m / U), z, TILE_M)
    tdir = w(1, 0) - w(0, 0)
    L = float(np.linalg.norm(tdir))
    tdir /= L
    ndir = w(0, 1) - w(0, 0)
    ndir /= np.linalg.norm(ndir)
    up = np.array([0, 0, 1.0])
    tn = lambda k=1.0: [v * k * rng.uniform(0.85, 1.1) for v in TIMBER_TINT] + [0.0]
    HT, OUT = 2.1, 0.3
    fs = (rng.uniform(0.06, 0.14), rng.uniform(0.42, 0.56), rng.uniform(0.84, 0.93))   # draft 2 (Weatherby: "evenly spaced",
    lean = lambda: tdir * rng.uniform(-0.09, 0.09) + ndir * rng.uniform(0.0, 0.08)      # "no sag, lean or wear")
    for i, f in enumerate(fs):
        if kind == "fallen" and i == 2:
            hewn_post(parts, rng, w(f, OUT), tdir, 0.72, 0.2, 0.2, tn(), foot=-0.05, cracks=(0,), point=0.12)
            o = w(f + 0.08, OUT + 0.55, 0.11)        # its top, lying by the stump
            block(parts, rng, "postlog", o, tdir, ndir, up, -0.1, 1.25, -0.1, 0.1, -0.1, 0.1, tn(0.9), cls="body",
                  chamf=0.03, chip=0.04, cracks=(0,), ends=0.06, step=0.1)
            continue
        hewn_post(parts, rng, w(f, OUT), tdir, HT, 0.2, 0.2, tn(), foot=-0.05, cracks=(0, 1), lean=lean())
    capL = (fs[1] + 0.12) * L if kind == "fallen" else L + 0.3
    block(parts, rng, "cap", w(0, OUT, HT) - tdir * 0.15, tdir, ndir, up, 0.0, capL, -0.12, 0.12, 0.0, 0.24, tn(0.95),
          cls="body", chamf=0.035, chip=0.06, sag=0.07, cracks=(0, 1), ends=0.06, step=0.1)
    for k, zb in enumerate((0.3, 0.7, 1.1, 1.5, 1.85)):
        zb += rng.uniform(-0.06, 0.06)     # laggings, between the posts and the rock
        if rng.random() < 0.15:
            continue
        s0 = rng.uniform(-0.1, 0.1)
        s1 = L - rng.uniform(0.0, 0.5 if kind == "fallen" and zb > 0.8 else 0.1)
        block(parts, rng, "lag%d" % k, w(0, OUT - 0.16, zb), tdir, ndir, up, s0, s1, -0.03, 0.03, 0.0, rng.uniform(0.18, 0.27),
              tn(rng.uniform(0.85, 1.25)), cls="body", chamf=0.012, chip=0.04, rough=0.006, sag=rng.uniform(0.0, 0.05),
              cracks=(0,), ends=0.05, step=0.1)
    if kind == "fallen":
        top = w(fs[1] + 0.05, OUT, HT + 0.12)      # draft 2 (both reviewers): a long beam across the run, its foot ~3 m out
        foot = w(1.12, 3.1, 0.14)
        t = foot - top
        Lb = float(np.linalg.norm(t))
        t /= Lb
        e1 = np.cross(up, t)
        e1 /= np.linalg.norm(e1)
        block(parts, rng, "beam", top, t, e1, np.cross(t, e1), -0.1, Lb + 0.25, -0.15, 0.15, -0.15, 0.15, tn(TIMBER_PALE),
              cls="body", chamf=0.03, chip=0.05, cracks=(0, 1), ends=0.08, step=0.1)
        for k in range(9):
            stone(parts, rng, foot + ndir * rng.uniform(-0.6, 0.5) + tdir * rng.uniform(-0.6, 0.6), rng.uniform(0.06, 0.22))


def grey_scene():
    """T143: the target's shape renders (RENDER_GREY=1): every surface one grey, a holdout kept."""
    import bpy
    g = bpy.data.materials.new("greyshape")
    g.use_nodes = True
    b = next(n for n in g.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (0.32, 0.32, 0.32, 1)
    b.inputs["Roughness"].default_value = 0.85
    gt = g.copy()                                     # (a mesh with a tint: its shading kept, the fades to black)
    nt = gt.node_tree
    bt = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    at = nt.nodes.new("ShaderNodeAttribute")
    at.attribute_name = "tint"
    mx = nt.nodes.new("ShaderNodeMix")
    mx.data_type, mx.blend_type = "RGBA", "MULTIPLY"
    sock(mx.inputs, "Factor_Float").default_value = 1.0
    nt.links.new(at.outputs["Color"], sock(mx.inputs, "A_Color"))
    sock(mx.inputs, "B_Color").default_value = (0.32, 0.32, 0.32, 1)
    nt.links.new(sock(mx.outputs, "Result_Color"), bt.inputs["Base Color"])
    for o in bpy.context.scene.objects:
        if o.type == "MESH":
            for sl in o.material_slots:
                if sl.material is None or not sl.material.name.startswith("holdout"):
                    sl.material = gt if "tint" in o.data.color_attributes else g

# --- T144: set pieces in the Hollow Deep (owner, Gate 16: "Set pieces in runs"; T143's way, gen_dungeon.py SET_PIECES
# lays them). All `dwall_hollow_<id>` in the wall kit's camera and sun, each floor its own: the Barrow Passage a carved
# lintel on two jambs over a passage 3 wide (lintel_x3/_y3: walked under, its cells 'o') and grave slabs stood against
# a run of 4 (slabs_x4/_y4); the Ossuary bone niches in the wall from floor to roof (niche_x4/_y4: a wall of dressed
# stone built against the run, four tiers of niches packed with long bones ends out and rows of skulls); the Sunken Nave
# columns down the aisles' edge on the water (column: one rising whole into the dark, one broken off), drums of fallen
# ones lying in the water (colfall_x4) and drowned pews (pews_y3). Every Hollow floor's near edges break into the black
# as the Warrens' do (lip_x/_y in the Hollow's stone). The Drowned Crypts' coffins are render_props3d.py's `coffin`.
SETS.update({"lintel_x3": dict(kind="lintel", line=((-0.5, 0.0), (2.5, 0.0))),
             "lintel_y3": dict(kind="lintel", line=((0.0, 2.5), (0.0, -0.5))),
             "column": dict(kind="column", n=2), "colfall_x4": dict(kind="colfall", n=2), "pews_y3": dict(kind="pews", n=2)})
CLIFFS["slabs_x4"] = dict(path=CLIFFS["run_x4"]["path"], dress="slabs")
CLIFFS["slabs_y4"] = dict(path=CLIFFS["run_y4"]["path"], dress="slabs")
CLIFFS["niche_x4"] = dict(path=CLIFFS["run_x4"]["path"], dress="niches")
CLIFFS["niche_y4"] = dict(path=CLIFFS["run_y4"]["path"], dress="niches")
JOINS.update({"slabs_x4": JOINS["run_x4"], "niche_x4": JOINS["run_x4"], "slabs_y4": JOINS["run_y4"], "niche_y4": JOINS["run_y4"]})
JOINS.update({k: (None, None) for k in SETS if k not in JOINS})
T144_SET = ["lintel_x3", "lintel_y3", "slabs_x4", "slabs_y4", "niche_x4", "niche_y4", "column", "colfall_x4", "pews_y3",
            "lip_x", "lip_y"]
T144_NAMES = ["dwall_hollow_" + p for p in T144_SET]
T144_DRAFT = ["lintel_x3", "slabs_x4", "niche_x4", "column", "colfall_x4", "pews_y3", "lip_x"]
HOLLOW_STONE = (1.4, 1.38, 1.29)      # dressed stone before the Hollow's grade (cold green-grey once graded); draft 1: the
#                                       box photo undressed read far darker than the walls' dressed scans
PEW_PALE = 3.0                         # the pews' timber bleached by the salt water (as T143's "Yes, lighter timber")
SET_BUILD = {"roots": lambda b, s, seed: build_roots(b, s, seed), "bridge": lambda b, s, seed: build_bridge(b, s, seed),
             "lintel": lambda b, s, seed: build_lintel(b, s, seed), "column": lambda b, s, seed: build_column(b, s, seed),
             "colfall": lambda b, s, seed: build_colfall(b, s, seed), "pews": lambda b, s, seed: build_pews(b, s, seed),
             }


def unit_dirs():
    """World directions of grid +x and +y, and up."""
    o = world(0.0, 0.0, 0.0, TILE_M)
    gx, gy = world(1.0, 0.0, 0.0, TILE_M) - o, world(0.0, 1.0, 0.0, TILE_M) - o
    return gx / np.linalg.norm(gx), gy / np.linalg.norm(gy), np.array([0, 0, 1.0])


def carved_tint(base, rng, damp=0.6, fade=None, sunk=False, salt=None, mott=0.13):
    """tint(V) for worked stone: damp and darker low down, `fade` (z0, z1) going to black up into the dark, `sunk` black
    under the water's line and slimed dark just over it, `salt` (z0, z1) a pale tide line; mottled so no face is flat."""
    k0 = rng.uniform(0.9, 1.08)
    ph = rng.uniform(0, math.tau, 3)

    def f(V):
        z = V[:, 2]
        m = 1.0 + mott * np.sin(V[:, 0] * 7.1 + ph[0]) * np.sin(V[:, 1] * 5.3 + ph[1]) + 0.07 * np.sin(z * 11 + ph[2]) \
            + 0.6 * mott * np.sin(V[:, 0] * 23 + V[:, 1] * 17 + ph[1]) * np.sin(V[:, 1] * 19 - z * 13 + ph[0])
        k = k0 * m * (damp + (1 - damp) * np.clip(z / 0.7, 0, 1))
        if fade:
            k = k * np.clip(1 - (z - fade[0]) / (fade[1] - fade[0]), 0, 1) ** 1.3
        if sunk:
            k = k * np.clip((z + 0.12) / 0.16, 0, 1) * np.where(z < 0.3, 0.65 + 0.35 * np.clip(z / 0.3, 0, 1), 1.0)
        if salt:
            k = k * (1 + 0.45 * np.clip(1 - np.abs(z - (salt[0] + salt[1]) / 2) / ((salt[1] - salt[0]) / 2), 0, 1))
        return np.stack([k * base[0], k * base[1], k * base[2], 0 * k], 1)
    return f


def cyl(parts, name, P0, P1, r0, r1, tint, mat="box", sides=20, flutes=0, rough=0.0, rng=None, broken=0.0, cls=None):
    """A drum or shaft from world P0 to P1, radius r0 to r1, capped at both ends; `flutes` shallow grooves round it,
    `rough` chipped, `broken` the top cap shattered that deep (m)."""
    P0, P1 = np.asarray(P0, float), np.asarray(P1, float)
    ax = P1 - P0
    L = float(np.linalg.norm(ax))
    t = ax / L
    ref = np.array([0, 1.0, 0]) if abs(t[0]) > 0.9 else np.array([1.0, 0, 0])
    e1 = np.cross(t, ref)
    e1 /= np.linalg.norm(e1)
    e2 = np.cross(t, e1)
    nz = max(4, int(L / 0.08))
    ang = np.linspace(0, math.tau, sides, endpoint=False)
    rng = rng or np.random.default_rng(1)
    V = []
    for i in range(nz + 1):
        f = i / nz
        r = r0 + (r1 - r0) * f
        rr = r * (1 - (0.045 * np.clip(np.cos(ang * flutes), 0, 1) ** 2 if flutes else 0)) + rng.normal(0, rough, sides)
        s = np.full(sides, f * L)
        if broken and i == nz:
            s = s - rng.uniform(0, broken, sides)
        V.append(P0[None, :] + t[None, :] * s[:, None] + rr[:, None] * (np.cos(ang)[:, None] * e1 + np.sin(ang)[:, None] * e2))
    V = np.concatenate(V)
    F = [[i * sides + k, i * sides + (k + 1) % sides, (i + 1) * sides + (k + 1) % sides, (i + 1) * sides + k]
         for i in range(nz) for k in range(sides)]
    c0, c1 = len(V), len(V) + 1
    V = np.vstack([V, P0, P1 - t * broken * 0.6])
    F += [[c0, (k + 1) % sides, k] for k in range(sides)] + [[c1, nz * sides + k, nz * sides + (k + 1) % sides] for k in range(sides)]
    uv = np.stack([np.arctan2((V - P0) @ e2, (V - P0) @ e1) * (r0 + r1) * 0.3, (V - P0) @ t * 0.6], 1)
    parts.add(name, V, F, mat, uv=uv, tint=tint(V) if callable(tint) else np.tile(tint, (len(V), 1)), cls=cls)


def incise_ring(parts, rng, c, e1, e2, n, R, name="ring"):
    """A worn cup-and-ring mark cut in a face: a dark cup at c and rings round it in the plane (e1, e2), the face's normal
    n; some rings broken off where the stone has flaked."""
    dark = [0.1, 0.1, 0.1, 0.0]
    for k, r in enumerate([0.022] + [R * (j + 1) / 2 for j in range(int(rng.integers(1, 3)))]):
        if k == 0:
            a = np.linspace(0, math.tau, 9)
            P = c[None, :] + n * 0.004 + 0.012 * (np.cos(a)[:, None] * e1 + np.sin(a)[:, None] * e2)
            V, F, uv = tube_mesh(P, np.full(len(P), 0.02), 5)
        else:
            a0 = rng.uniform(0, math.tau)
            a = np.linspace(a0, a0 + math.tau * rng.uniform(0.7, 1.0), 28)
            P = c[None, :] + n * 0.003 + r * (np.cos(a)[:, None] * e1 + np.sin(a)[:, None] * e2)
            V, F, uv = tube_mesh(P, np.full(len(P), 0.02), 5)       # (drafts 2-3: cut deeper, so the marks read)
        parts.add("%s%d" % (name, k), V, F, "box", uv=uv, tint=np.tile(dark, (len(V), 1)))


def build_lintel(base, spec, seed):
    """T144: a carved lintel over a passage 3 wide in the Barrow Passage: two rough-dressed jambs against the rock either
    side of the way, a long stone across them at ~2.1 m, its face toward the camera cut with a worn border and cup-and-ring
    marks, packing stones on it fading into the dark, stone fallen at a jamb's foot. Walked under: its cells 'o'."""
    parts = Parts(TILE_M)
    rng = np.random.default_rng(seed)
    (ax, ay), (bx, by) = spec["line"]
    A, B = np.array([ax, ay], float), np.array([bx, by], float)
    L = float(np.linalg.norm(B - A))
    d = (B - A) / L
    across = np.array([-d[1], d[0]])
    U = parts.unit
    wp = lambda g, z=0.0: world(g[0], g[1], z, TILE_M)
    tdir = wp(A + d) - wp(A)
    tdir /= np.linalg.norm(tdir)
    ndir = wp(A + across) - wp(A)
    ndir /= np.linalg.norm(ndir)
    up = np.array([0, 0, 1.0])
    JW, JD, HT, LH, LD = 0.5, 0.56, 2.0, 0.6, 0.64         # (draft 2: heavier, lighter, so it stands off the rock)
    lift = 1.35
    for k, g in enumerate((A - d * (JW / 2 + 0.02) / U, B + d * (JW / 2 + 0.02) / U)):
        block(parts, rng, "jamb%d" % k, wp(g, -0.05), up, tdir, ndir, 0.0, HT + 0.05, -JW / 2, JW / 2, -JD / 2, JD / 2,
              carved_tint([v * lift for v in HOLLOW_STONE], rng, 0.55, fade=(2.4, 3.4), mott=0.3), mat="box", chamf=0.06, chip=0.07, rough=0.012,
              cracks=(1,), ends=0.03, step=0.08, chips_m=6.0)
    s0, s1 = -(JW + 0.12), L * U + JW + 0.12
    o = wp(A, HT)
    block(parts, rng, "lintel", o, tdir, ndir, up, s0, s1, -LD / 2, LD / 2, 0.0, LH,
          carved_tint([v * lift for v in HOLLOW_STONE], rng, 0.9, fade=(2.6, 3.2), mott=0.3), mat="box", chamf=0.07, chip=0.08, rough=0.014, sag=0.025,
          cracks=(0,), ends=0.05, step=0.08, chips_m=6.0)
    face = o + ndir * (LD / 2)
    dark = [0.09, 0.09, 0.09, 0.0]
    for zb in (0.075, LH - 0.075):                  # the worn border, broken where the face has flaked
        a = s0 + 0.18
        while a < s1 - 0.25:
            ln = rng.uniform(0.4, 1.3)
            b = min(a + ln, s1 - 0.18)
            if rng.random() < 0.8:
                block(parts, rng, "border", face + up * zb + tdir * a, tdir, ndir, up, 0.0, b - a, -0.004, 0.006, -0.011, 0.011,
                      dark, mat="box", chamf=0.003, chip=0.0, rough=0.002, ends=0.01, step=0.05)
            a = b + rng.uniform(0.05, 0.2)
    n_marks = 5
    for k in range(n_marks):                        # cup-and-ring marks along it
        s = s0 + (s1 - s0) * (k + 0.5 + rng.uniform(-0.15, 0.15)) / n_marks
        incise_ring(parts, rng, face + tdir * s + up * (LH / 2 + rng.uniform(-0.03, 0.03)), tdir, up, ndir,
                    rng.uniform(0.11, 0.15), "mark%d" % k)
    for k in range(int(rng.integers(5, 9))):        # packing stones on it, into the dark
        s = rng.uniform(s0 + 0.1, s1 - 0.1)
        stone(parts, rng, o + tdir * s + ndir * rng.uniform(-0.2, 0.15) + up * LH, rng.uniform(0.12, 0.26),
              tint=[0.3] * 3)
    for k in range(int(rng.integers(3, 6))):        # fallen at a jamb's foot
        g = (A if rng.random() < 0.5 else B) + across * rng.uniform(0.15, 0.6) + d * rng.uniform(-0.1, 0.1)
        stone(parts, rng, wp(g), rng.uniform(0.07, 0.2))
    cells = {}
    for k in range(int(round(L))):
        c = A + (B - A) * (k + 0.5) / L
        cells[(int(round(c[0])), int(round(c[1])))] = "o"
    parts.ramp_cells = cells
    return parts


def build_column(base, spec, seed):
    """T144: a column of the Sunken Nave on its tile at the aisle's edge: a square plinth, a moulded base, fluted drums
    set a little out of true, a pale tide line of salt; variant 0 whole, rising into the dark (black from ~2.6 m), variant 1
    broken off at ~2.3 m, its top shattered and its pieces at its foot."""
    parts = Parts(TILE_M)
    rng = np.random.default_rng(seed)
    gx, gy, up = unit_dirs()
    c = world(0.0, 0.0, 0.0, TILE_M)
    broken = (seed - zlib.crc32(("dwall_hollow_" + base).encode())) & 0xFFFF != 0     # variant 0 whole, the others broken off
    fade = (2.7, 4.2)                                    # (draft 4: flat 47%, the black over it was most of that)
    st = lambda: carved_tint(HOLLOW_STONE, rng, 0.5, fade=fade, salt=(0.3, 0.55))
    sc = lambda: column_tint(st(), c, rng)
    block(parts, rng, "plinth", c - up * 0.05, up, gx, gy, 0.0, 0.34, -0.47, 0.47, -0.47, 0.47, st(), mat="box", chamf=0.05,
          chip=0.06, rough=0.01, cracks=(0,), ends=0.02, step=0.08)
    cyl(parts, "torus0", c + up * 0.29, c + up * 0.4, 0.42, 0.4, sc(), sides=24, rough=0.006, rng=rng)
    cyl(parts, "torus1", c + up * 0.4, c + up * 0.5, 0.37, 0.34, sc(), sides=24, rough=0.006, rng=rng)
    z, top = 0.5, (rng.uniform(2.1, 2.6) if broken else 4.4)
    k = 0
    while z < top - 0.05:
        h = min(rng.uniform(0.55, 0.78), top - z)
        off = (gx * rng.uniform(-0.015, 0.015) + gy * rng.uniform(-0.015, 0.015)) * (k > 0)
        last = z + h >= top - 0.05
        cyl(parts, "drum%d" % k, c + off + up * (z + 0.006), c + off + up * (z + h), 0.3 - 0.012 * z / 4, 0.3 - 0.012 * (z + h) / 4,
            sc(), sides=48, flutes=16, rough=0.004, rng=rng, broken=(rng.uniform(0.12, 0.3) if broken and last else 0.0))
        z += h
        k += 1
    if broken:
        for j in range(int(rng.integers(6, 10))):        # its pieces at its foot
            a = rng.uniform(0, math.tau)
            r = rng.uniform(0.55, 1.2)
            stone(parts, rng, c + (gx * math.cos(a) + gy * math.sin(a)) * r, rng.uniform(0.08, 0.26),
                  tint=[x * 0.85 for x in HOLLOW_STONE])
    parts.ramp_cells = {(0, 0): "#"}
    return parts


def build_colfall(base, spec, seed):
    """T144: a fallen column lying in the Sunken Nave's water along grid x over 4 tiles: three or four of its drums and
    its capital come apart where they struck, half sunk, black under the water's line, slimed just over it."""
    parts = Parts(TILE_M)
    rng = np.random.default_rng(seed)
    gx, gy, up = unit_dirs()
    s = rng.uniform(-0.35, -0.15)
    k = 0
    while s < 3.2:
        h = rng.uniform(0.35, 0.9)
        r = rng.uniform(0.2, 0.31)
        yaw = rng.uniform(0.35, 0.9) * rng.choice((-1, 1))     # (draft 2: turned so their round ends face the camera)
        t = gx * math.cos(yaw) + gy * math.sin(yaw)
        mid = world(s + h / 2 / 1.05, rng.uniform(-0.12, 0.12), 0.0, TILE_M)
        zc = rng.uniform(-0.05, 0.12)
        tilt = up * rng.uniform(-0.08, 0.08)
        if rng.random() < 0.25:                      # one stood on end where it fell
            t, tilt = up * 0.95 + t * 0.3, 0 * up
        cyl(parts, "drum%d" % k, mid - t * h / 2 + up * (zc - 0.1 * r) - tilt, mid + t * h / 2 + up * zc + tilt, r, r * 0.97,
            carved_tint(HOLLOW_STONE, rng, 1.0, sunk=True, mott=0.25), sides=40, flutes=16, rough=0.008, rng=rng,
            broken=rng.uniform(0.08, 0.2) if rng.random() < 0.3 else 0.0)     # (draft 2: "squared": round ends showing)
        for j in range(int(rng.integers(1, 4))):     # chips off its broken ends
            stone(parts, rng, mid + t * rng.choice((-1, 1)) * h * 0.6 + gy * rng.uniform(-0.3, 0.3), rng.uniform(0.06, 0.15),
                  tint=[x * 0.8 for x in HOLLOW_STONE])
        s += h / 1.05 + rng.uniform(0.15, 0.6)
        k += 1
    cap = world(rng.uniform(1.2, 2.0), rng.choice((-0.55, 0.55)), 0.0, TILE_M)   # its capital, tipped over beside the drums
    a = rng.uniform(0, math.tau)
    t = gx * math.cos(a) + gy * math.sin(a)
    block(parts, rng, "capital", cap - up * 0.2, t, np.cross(up, t), up, -0.36, 0.36, -0.36, 0.36, 0.0, 0.42,
          carved_tint(HOLLOW_STONE, rng, 1.0, sunk=True), mat="box", chamf=0.06, chip=0.08, rough=0.01, cracks=(0,), step=0.08)
    parts.ramp_cells = {(i, 0): "#" for i in range(4)}
    return parts


def lift_tops(inner, base):
    """T144 draft 4: a pew's tint with its seat and top edges lifted (z over ~0.38 m) and the part under the water's line a
    mottled dark, never one flat black."""
    def f(V):
        out = inner(V)
        z = V[:, 2]
        lift = 1 + 0.5 * np.clip((z - 0.38) / 0.25, 0, 1)
        floor = 0.16 * (1 + 0.4 * np.sin(V[:, 0] * 31 + V[:, 1] * 27) * np.sin(V[:, 1] * 13 - z * 17))
        out[:, :3] = np.maximum(out[:, :3] * lift[:, None], floor[:, None] * np.asarray(base[:3])[None, :])
        return out
    return f


def column_tint(inner, c, rng):
    """T144 draft 4 (Weatherby: "one flat dark tone", flat 47%): a drum's tint with water streaks down it, green damp low
    on one side, and its flutes' ridges lit, their grooves dark (by each vertex's radius against the drum's median)."""
    ph = rng.uniform(0, math.tau, 3)

    def f(V):
        out = inner(V)
        d = V[:, :2] - np.asarray(c[:2])[None, :]
        r = np.hypot(d[:, 0], d[:, 1])
        a = np.arctan2(d[:, 1], d[:, 0])
        z = V[:, 2]
        ridge = np.clip(1 + 9 * (r / max(float(np.median(r)), 1e-3) - 1), 0.7, 1.3)
        st = np.sin(a * 9 + ph[0]) + 0.7 * np.sin(a * 23 + ph[1] + z * 0.8) + 0.5 * np.sin(a * 41 + ph[2])
        streak = 1 - 0.35 * np.clip((st - 0.6) / 1.6, 0, 1) * np.clip(1.4 - z / 3.0, 0.3, 1)
        out[:, :3] *= (ridge * streak)[:, None]
        moss = np.clip(1 - (z - 0.35) / 0.8, 0, 1) * np.clip(0.5 + 0.5 * np.sin(a * 2 + ph[1]), 0, 1)
        out[:, 0] *= 1 - 0.25 * moss
        out[:, 2] *= 1 - 0.35 * moss
        return out
    return f


def build_pews(base, spec, seed):
    """T144: three pews of the Sunken Nave drowned where they stood, across the nave (along grid y over 3 tiles): seat,
    back and end boards of dark old timber, each sunk and listing its own way, one broken in two; black under the water's
    line, slimed just over it."""
    parts = Parts(TILE_M)
    rng = np.random.default_rng(seed)
    gx, gy, up = unit_dirs()
    base_t = [v * PEW_PALE for v in TIMBER_TINT]
    for k, px in enumerate((0.05, 0.95, 1.85)):
        if rng.random() < 0.12:
            continue
        sink = rng.uniform(0.0, 0.12)            # (draft 1, Weatherby: "pews: nothing", sunk out of sight)
        roll, pitch = rng.uniform(0.1, 0.3) * rng.choice((-1, 1)), rng.uniform(-0.09, 0.09)   # (draft 3: "straight, parallel")
        t = gy + up * pitch
        t /= np.linalg.norm(t)
        e1 = gx * math.cos(roll) + up * math.sin(roll)
        e2 = np.cross(t, e1)
        if e2[2] < 0:
            e2 = -e2
        o = world(px, -0.45, 0.0, TILE_M) - up * sink
        L = 3.0 + rng.uniform(-0.15, 0.05)
        brk = rng.random() < 0.35
        bt = [v * rng.uniform(0.75, 1.15) for v in base_t]
        tn = lift_tops(carved_tint(bt, rng, 1.0, sunk=True, mott=0.4), bt)   # (draft 1: flat 59%; draft 4, Weatherby: lift the
        #                                                                     seats and top edges over the black waterline)
        for j, (a0, a1) in enumerate(((0.0, L * 0.47), (L * 0.53, L)) if brk else ((0.0, L),)):
            dz = -0.08 * j if brk else 0.0
            block(parts, rng, "seat%d_%d" % (k, j), o + e2 * (0.45 + dz), t, e1, e2, a0, a1, -0.19, 0.19, 0.0, 0.05, tn,
                  mat="wood", chamf=0.012, chip=0.05, rough=0.006, sag=0.08, cracks=(0,), ends=0.04, step=0.1)
        if rng.random() < 0.85:
            block(parts, rng, "back%d" % k, o - e1 * 0.2 + e2 * 0.6, t, e1, e2, 0.05, L - 0.05 - rng.uniform(0, 0.6), -0.02, 0.02,
                  0.0, 0.42, tn, mat="wood", chamf=0.008, chip=0.03, rough=0.004, cracks=(0,), ends=0.04, step=0.1)
        for j, a in enumerate((0.05, L / 2, L - 0.05)):    # the end boards and the middle leg
            block(parts, rng, "end%d_%d" % (k, j), o + t * a, e2, e1, t, -0.1, 1.0 if j != 1 else 0.47, -0.22, 0.22, -0.03, 0.03,
                  tn, mat="wood", chamf=0.01, chip=0.03, rough=0.004, cracks=(), ends=0.03, step=0.1)
    parts.ramp_cells = {(i, j): "#" for i in range(2) for j in range(3)}
    return parts


def stood_slabs(parts, seed):
    """T144: grave slabs of the Barrow Passage stood against a run of 4 (parts.base): three or four worn stones 1.2-1.8 m
    tall leaning back on the rock, their faces cut with a worn border and a ring, damp and mossed low; one snapped, its
    top lying at its foot."""
    rng = np.random.default_rng(seed + 144)
    P, N, _ = parts.base
    A, B = np.asarray(P[0], float), np.asarray(P[-1], float)
    n = np.asarray(N[len(N) // 2], float)
    n /= np.linalg.norm(n)
    U = parts.unit
    w = lambda f, out_m, z=0.0: world(*(A + (B - A) * f + n * out_m / U), z, TILE_M)
    tdir = w(1, 0) - w(0, 0)
    L = float(np.linalg.norm(tdir))
    tdir /= L
    ndir = w(0, 1) - w(0, 0)
    ndir /= np.linalg.norm(ndir)
    up = np.array([0, 0, 1.0])
    fs = sorted(rng.uniform(0.08, 0.92, 4)) if rng.random() < 0.5 else sorted(rng.uniform(0.1, 0.9, 3))
    fs = [f for i, f in enumerate(fs) if i == 0 or f - fs[i - 1] > 0.17]
    snap = int(rng.integers(0, len(fs)))
    for i, f in enumerate(fs):
        H = rng.uniform(1.2, 1.8) * (0.55 if i == snap else 1.0)
        W, T = rng.uniform(0.68, 0.92), rng.uniform(0.17, 0.25)       # (draft 1: read as stakes)
        lean = rng.uniform(0.08, 0.18)
        t = up * math.cos(lean) - ndir * math.sin(lean)
        yaw = rng.uniform(0.18, 0.4) * rng.choice((-1, 1))
        e1 = tdir * math.cos(yaw) + ndir * math.sin(yaw)
        e1 /= np.linalg.norm(e1)
        e2 = np.cross(t, e1)
        if e2 @ ndir < 0:
            e2 = -e2
        foot = w(f, SLAB_OUT + H * math.sin(lean), -0.06)     # (draft 3: at 0.35 m the face's stones buried all but their edges)
        tint = carved_tint((1.6, 1.62, 1.5), rng, 0.6, mott=0.18)   # (drafts 1-2: dark as the wall, only their edges read)
        block(parts, rng, "slab%d" % i, foot, t, e1, e2, 0.0, H, -W / 2, W / 2, 0.0, T, tint, mat="box", cls="body",
              chamf=0.04, chip=0.07, rough=0.01, bulge={1: 0.012}, cracks=(), ends=0.06, step=0.08, chips_m=5.0)
        fc = foot + e2 * (T + 0.003)
        dark = [0.08, 0.08, 0.08, 0.0]
        for a0, a1, b in ((0.1, H - 0.12, -W / 2 + 0.07), (0.1, H - 0.12, W / 2 - 0.07)):     # the border, up its sides
            if rng.random() < 0.0:                    # (draft 2: the dark side borders read as posts)
                block(parts, rng, "bord", fc + e1 * b, t, e1, e2, a0, a1 * rng.uniform(0.7, 1.0), -0.009, 0.009, -0.004, 0.005,
                      dark, mat="box", chamf=0.003, chip=0.0, rough=0.002, ends=0.01, step=0.05)
        if i != snap:
            incise_ring(parts, rng, fc + t * H * 0.66, e1, t, e2, rng.uniform(0.08, 0.12), "ring%d" % i)
        else:                                       # its top, lying at its foot
            g = w(f + rng.uniform(-0.05, 0.05), SLAB_OUT + H * 0.2 + 0.6, 0.0)
            a = rng.uniform(-0.5, 0.5)
            tt = tdir * math.cos(a) + ndir * math.sin(a)
            block(parts, rng, "slabtop%d" % i, g, tt, np.cross(up, tt), up, -0.45, 0.45, -W / 2, W / 2, -0.03, T,
                  tint, mat="box", cls="body", chamf=0.04, chip=0.08, rough=0.01, ends=0.08, step=0.08)
        for k in range(int(rng.integers(5, 9))):     # grit, chips and fallen stone at its foot
            stone(parts, rng, foot + ndir * rng.uniform(0.0, 0.3) + tdir * rng.uniform(-0.4, 0.4), rng.uniform(0.04, 0.1))


NICHE = dict(tiers=4, z0=0.3, h=0.38, course=0.12, w=0.6, front=0.78, back=0.38, deep=-0.45)   # (draft 3: built out in
SLAB_OUT = 0.78          # front of the face's stones, which stand ~0.5 m out and buried all but the piers' and slabs' edges)


def niche_wall(parts, seed):
    """T144: the Ossuary's bone niches, a wall of dressed stone built against a run of 4 (parts.base) from floor to roof:
    a plinth, four tiers of niches between piers under long shelf stones, the highest tier broken and going into the
    dark; each niche's back black. Its bones are niche_bones' (after the rays)."""
    rng = np.random.default_rng(seed + 145)
    P, N, _ = parts.base
    A, B = np.asarray(P[0], float), np.asarray(P[-1], float)
    n = np.asarray(N[len(N) // 2], float)
    n /= np.linalg.norm(n)
    U = parts.unit
    w = lambda f, out_m, z=0.0: world(*(A + (B - A) * f + n * out_m / U), z, TILE_M)
    tdir = w(1, 0) - w(0, 0)
    L = float(np.linalg.norm(tdir))
    tdir /= L
    ndir = w(0, 1) - w(0, 0)
    ndir /= np.linalg.norm(ndir)
    up = np.array([0, 0, 1.0])
    k = NICHE
    o = w(0, 0)
    fade = (1.45, 2.3)      # (draft 4: the top tier into the dark, its caps no longer flat green boxes)
    st = lambda d=0.5: carved_tint((1.05, 1.03, 0.96), rng, d, fade=fade, mott=0.2)    # (draft 2: "a cage", lighter)
    block(parts, rng, "plinth", o, tdir, ndir, up, 0.02, L - 0.02, k["deep"], k["front"] + 0.05, -0.05, k["z0"], st(0.4),
          mat="box", cls="body", chamf=0.03, chip=0.05, rough=0.008, cracks=(0,), ends=0.03, step=0.08)
    nw = int((L - 0.2) / (k["w"] + 0.2))
    pw = (L - nw * k["w"]) / (nw + 1)
    parts.niches = []
    for tier in range(k["tiers"]):
        z0 = k["z0"] + tier * (k["h"] + k["course"])
        top = tier == k["tiers"] - 1
        for j in range(nw + 1):                      # the piers
            s = pw / 2 + j * (k["w"] + pw)
            if tier >= 2 and rng.random() < 0.2:      # (draft 2: a broken outline, piers fallen from the upper tiers)
                continue
            hh = k["h"] * (rng.uniform(0.5, 1.0) if top and rng.random() < 0.6 else 1.0)
            block(parts, rng, "pier", o + tdir * s + up * z0, up, tdir, ndir, 0.0, hh, -pw / 2, pw / 2, k["deep"], k["front"],
                  st(), mat="box", cls="body", chamf=0.025, chip=0.04, rough=0.006, ends=0.01, step=0.06)
        for j in range(nw):                          # the niches' black backs
            s = pw + j * (k["w"] + pw)
            block(parts, rng, "back", o + tdir * s + up * z0, tdir, ndir, up, 0.0, k["w"], k["deep"], k["back"], 0.0, k["h"],
                  [0.03, 0.03, 0.03, 0.0], mat="box", chamf=0.01, chip=0.0, rough=0.004, step=0.1)
            if not (top and rng.random() < 0.3):
                parts.niches.append((o + tdir * (s + k["w"] / 2) + up * z0, tier))
        zc = z0 + k["h"]                             # the shelf stones over them, in lengths, set unevenly
        if top:
            continue
        s = 0.0
        while s < L - 0.05:
            ln = min(rng.uniform(0.9, 1.6), L - s)
            if tier and rng.random() < 0.15:          # (draft 1: a shelf stone fallen out)
                s += ln
                continue
            block(parts, rng, "shelf", o + tdir * s + up * (zc + rng.uniform(-0.01, 0.01)), tdir, ndir, up, 0.005, ln - 0.005,
                  k["deep"], k["front"] + rng.uniform(0.02, 0.06), 0.0, k["course"], st(0.7), mat="box", cls="body",
                  chamf=0.02, chip=0.045, rough=0.006, cracks=(0,) if rng.random() < 0.3 else (), ends=0.02, step=0.06)
            s += ln
    parts.niche_frame = (tdir, ndir)
    for j in range(int(rng.integers(4, 8))):         # fallen from the top tier
        stone(parts, rng, w(rng.uniform(0.05, 0.95), k["front"] + rng.uniform(0.05, 0.5)), rng.uniform(0.05, 0.14))


def niche_bones(parts, seed):
    """T144: the bones in niche_wall's niches, laid as an ossuary's are: long bones in rows ends out, two or three layers,
    a row of skulls on them looking out, a layer of long bones over the skulls; a niche or two fallen in or half empty.
    render_props3d.py's bones (T107b), dirtied to the floor's tone; after the rays, so none of it is solid."""
    import random
    import render_props3d as props3d
    rng, nrng = random.Random(seed + 146), np.random.default_rng(seed + 146)
    tdir, ndir = parts.niche_frame
    k = NICHE
    root = props3d.prop_root("niches", 0)
    bone = props3d.tinted_mat("bone_niche", "lambis_shell", (0.92, 0.86, 0.72), 0.8, grey=0.8, stain=0.55, stain_scale=22)
    old = props3d.tinted_mat("bone_niche_old", "lambis_shell", (0.5, 0.45, 0.36), 0.8, grey=0.75, stain=0.65, stain_scale=22)
    dark = props3d.flat_mat("socket", (0.018, 0.015, 0.012), 1.0)
    yaw = math.atan2(ndir[1], ndir[0])
    if parts.niches:                                 # (draft 1: spilled out onto the floor at its foot)
        c0, c1 = parts.niches[0][0], parts.niches[-1][0]
        for j in range(rng.randint(8, 13)):
            f = rng.random()
            p = c0 + (c1 - c0) * f
            p = np.array([p[0], p[1], 0.02]) + ndir * rng.uniform(0.42, 0.95)
            a = rng.uniform(0, math.tau)
            props3d.bone_between(root, old, rng, tuple(p), tuple(p + np.array([math.cos(a), math.sin(a), 0.0]) * rng.uniform(0.3, 0.44)), 0.019)
        for j in range(rng.randint(1, 3)):
            p = c0 + (c1 - c0) * rng.random()
            props3d.skull(root, bone, dark, (p[0] + ndir[0] * 0.6, p[1] + ndir[1] * 0.6, 0.0), rng.uniform(0, 6.28), 0.0, rng.uniform(-0.5, 0.5))
    for c, tier in parts.niches:
        mat = lambda: old if rng.random() < 0.35 + 0.3 * (tier == 3) else bone
        if rng.random() < 0.25:                      # fallen in: a slumped few
            for j in range(rng.randint(2, 5)):
                a = c + tdir * rng.uniform(-0.25, 0.25) + ndir * (k["back"] + 0.03) + np.array([0, 0, 0.03])
                props3d.bone_between(root, mat(), rng, tuple(a), tuple(a + ndir * 0.35 + tdir * rng.uniform(-0.15, 0.15)
                                                                   + np.array([0, 0, rng.uniform(-0.02, 0.08)])), 0.019)
            continue
        z = 0.025
        for layer in range(rng.randint(2, 3)):       # long bones, ends out
            m = 6 if layer % 2 == 0 else 5
            for j in range(m):
                a = (j + 0.5) / m - 0.5
                p = c + tdir * a * (k["w"] - 0.08) + np.array([0, 0, z])
                L = rng.uniform(0.36, 0.46)
                p0 = p + ndir * (k["back"] + 0.02)
                props3d.bone_between(root, mat(), rng, tuple(p0), tuple(p0 + ndir * L + np.array([0, 0, rng.uniform(-0.01, 0.01)])),
                                     rng.uniform(0.016, 0.021))
            z += 0.042
        ns = rng.choice((2, 3, 3))
        for j in range(ns):                          # the skulls, looking out
            if rng.random() < 0.1:
                continue
            a = (j + 0.5) / ns - 0.5
            at = c + tdir * a * (k["w"] - 0.18) + ndir * (k["front"] - 0.12) + np.array([0, 0, z])
            props3d.skull(root, mat(), dark, tuple(at), yaw + rng.uniform(-0.3, 0.3), rng.uniform(-0.1, 0.15), rng.uniform(-0.12, 0.12),
                          s=rng.uniform(0.95, 1.08))
        if z + 0.16 < k["h"] - 0.04 and rng.random() < 0.7:
            for j in range(5):                       # a layer over the skulls
                a = (j + 0.5) / 5 - 0.5
                p = c + tdir * a * (k["w"] - 0.1) + np.array([0, 0, z + 0.16])
                p0 = p + ndir * (k["back"] + 0.02)
                props3d.bone_between(root, mat(), rng, tuple(p0), tuple(p0 + ndir * rng.uniform(0.34, 0.42)), rng.uniform(0.015, 0.019))



def render_piece(pid, disp, dims, anchors, tmp):
    """Every variant of a piece, one footprint for them all (the union of their cells)."""
    base = base_of(pid)
    file_piece(pid, [render_variant(pid, n, disp, dims, tmp) for n in range(nvariants(base, pid.startswith("tall_run")))], anchors)


def file_piece(pid, infos, anchors):
    """A rendered piece's footprint and anchors, into `anchors` (data/props.gd)."""
    base = base_of(pid)
    th = theme_of(pid)
    if base in EDGES:                                 # T143: written as decals, anchored at their tile's centre
        outd = piece_dir(pid)
        for k in [k for k in anchors if k.startswith(th + "/decal_%s_" % base)]:
            del anchors[k]
        for f in os.listdir(outd):
            if f.startswith("decal_%s_" % base):
                os.remove(os.path.join(outd, f))
        for n, inf in enumerate(infos):
            os.replace(os.path.join(outd, "rock_%s_%d.png" % (pid, n)), os.path.join(outd, "decal_%s_%d.png" % (base, n)))
            os.remove(os.path.join(outd, "rockshadow_%s_%d.png" % (pid, n)))
            anchors[th + "/decal_%s_%d" % (base, n)] = [round(inf["o"][0], 1), round(inf["o"][1], 1)]
        print(pid, "decals", len(infos), flush=True)
        return
    cells = {}
    for inf in infos:
        for c, v in inf["cells"].items():
            cells[c] = "#" if v == "#" or cells.get(c) == "#" else v
    xs, ys = [c[0] for c in cells], [c[1] for c in cells]
    mx0, my0, w, d = min(xs), min(ys), max(xs) - min(xs) + 1, max(ys) - min(ys) + 1
    mask = "".join(cells.get((mx0 + i, my0 + j), ".") for j in range(d) for i in range(w))
    old = anchors.get(th + "/rockfoot_" + pid)
    kept = old if old and base not in FL.FALLS and base not in FL.STREAM and (base in CLIFFS or base in CRAGS or base in BOULDERS) else None
    if kept:                                          # T173: the land laid round these keeps its cells whatever the stones do
        if [w, d, mask, mx0, my0] != kept:
            print(pid, "keeps its footprint %s; the rays: %s" % (kept, [w, d, mask, mx0, my0]), flush=True)
        w, d, mask, mx0, my0 = kept
    elif base in KEEP_FOOT and old and [w, d, mask, mx0, my0] != old:       # (T189: whatever its size: rubble at an end is no wall)
        print(pid, "keeps its footprint %s; the rays: %s" % (old, [w, d, mask, mx0, my0]), flush=True)
        w, d, mask, mx0, my0 = old
    cx, cy = mx0 + (w - 1) / 2, my0 + (d - 1) / 2
    for k in [k for k in anchors if k in (th + "/rock_" + pid, th + "/rockshadow_" + pid)
              or k.startswith((th + "/rock_%s_" % pid, th + "/rockshadow_%s_" % pid))]:
        if k[len(th + "/rock_"):].rsplit("_", 1)[-1].isdigit() or k.endswith("_" + pid) or k.endswith("/rock_" + pid):
            del anchors[k]
    for n, inf in enumerate(infos):
        ox, oy = inf["o"]
        nd = 1 if dwall_of(pid) else None            # T173: whole pixels, or a column's edge on a pixel's middle left a hairline
        anchors[th + "/rock_%s_%d" % (pid, n)] = [round(ox + 48 * (cx - cy), nd), round(oy + 32 * (cx + cy), nd), 1.0]
        if base.startswith("shelf_"):                # T173: level with the turf: no shadow (world.gd draws none)
            os.remove(os.path.join(piece_dir(pid), "rockshadow_%s_%d.png" % (pid, n)))
            continue
        ox, oy = inf["so"]
        sk = inf.get("sk", 1.0)                       # (T206: the wall's are kept at a third)
        anchors[th + "/rockshadow_%s_%d" % (pid, n)] = [round((ox + 48 * (cx - cy)) * sk, 2), round((oy + 32 * (cx + cy)) * sk, 2), sk]
        if "glass" in inf:
            anchors[th + "/rocklantern_%s_%d" % (pid, n)] = list(inf["glass"])
    anchors[th + "/rockfoot_" + pid] = [w, d, mask, mx0, my0]
    if base in CLIFFS or not dwall_of(pid) and CRAGS.get(base, {}).get("dress"):       # T173 (world.gd build_rock; T191: the dungeons' too)
        anchors[th + "/rockspill_" + pid] = spills(base, mx0, my0)
    print(pid, "foot %dx%d at %+d,%+d" % (w, d, mx0, my0), flush=True)
    for j in range(d):
        print("   ", mask[j * w:(j + 1) * w])


def preview(path, disp, dims, tmp):
    """T99: the tone rows: under each of TONES the land run_x4 on the map's grass and the shore run_x4 on its sand,
    beside the slice's cottage on grass (T93d compared LIGHTS the same way)."""
    from PIL import ImageDraw
    cot = Image.open(os.path.join(OUT, "bld_kit_netmender.png")).convert("RGBA")
    rows = [[("run_x4  tone %s" % t, render_variant("run_x4", 0, disp, dims, tmp, preview=True, tone=t), "grass"),
             ("shore_run_x4  tone %s" % t, render_variant("shore_run_x4", 0, disp, dims, tmp, preview=True, tone=t), "sand"),
             ("bld_kit_netmender (the slice)", cot, "grass")] for t in TONES]
    cw_ = max(im.width for r in rows for _, im, _ in r) + 20
    ch_ = max(im.height for r in rows for _, im, _ in r) + 40
    sheet = Image.new("RGBA", (3 * cw_, len(rows) * ch_))
    dr = ImageDraw.Draw(sheet)
    for j, r in enumerate(rows):
        for i, (label, im, ground) in enumerate(r):
            g = Image.open(os.path.join(OUT, ground + ".png")).convert("RGBA")
            ox, oy = i * cw_, j * ch_
            for y in range(0, ch_, g.height):
                for x in range(0, cw_, g.width):
                    sheet.paste(g, (ox + x, oy + y), None)
            sheet.paste((0, 0, 0, 255), (ox + cw_ - 2, oy, ox + cw_, oy + ch_))
            sheet.alpha_composite(im, (ox + (cw_ - im.width) // 2, oy + ch_ - 10 - im.height))
            dr.text((ox + 10, oy + 8), label, fill=(255, 255, 240, 255))
    sheet.convert("RGB").save(path)
    print("wrote", path)


def file_work(work, anchors):
    """T206: puts what --work rendered into the game: every look of a piece must be there."""
    got = {}
    for f in sorted(os.listdir(work)):
        if f.startswith("info_") and f.endswith(".json"):
            pid, n = f[5:-5].rsplit("_", 1)
            inf = json.load(open(os.path.join(work, f)))
            inf["cells"] = {(x, y): v for x, y, v in inf["cells"]}
            got.setdefault(pid, {})[int(n)] = inf
    for pid, by in got.items():
        want = nvariants(base_of(pid), pid.startswith("tall_run"))
        assert sorted(by) == list(range(want)), (pid, "looks", sorted(by), "of", want)
        for f in os.listdir(piece_dir(pid)):          # (a look this piece no longer has)
            stem, _, k = f[:-4].rpartition("_")
            if f.endswith(".png") and k.isdigit() and stem in ("rock_" + pid, "rockshadow_" + pid):
                os.remove(os.path.join(piece_dir(pid), f))
        for n in by:
            for k in ("rock", "rockshadow"):
                shutil.copyfile(os.path.join(work, "%s_%s_%d.png" % (k, pid, n)), os.path.join(piece_dir(pid), "%s_%s_%d.png" % (k, pid, n)))
        file_piece(pid, [by[n] for n in sorted(by)], anchors)


if __name__ == "__main__":
    if "--list" in sys.argv:
        for k, v in JOINS.items():
            print("%-11s left %-12s right %s" % (k, v[0], v[1]))
        sys.exit(0)
    from render_buildings import OUT, ELEV, PX_PER_M, TILE_M  # noqa: E402  (imports bpy)
    import bpy  # noqa: E402
    import render_props3d as props3d  # noqa: E402
    from polyhaven import photo, CACHE  # noqa: E402
    photo(ROCK)
    photo(ROCK, kind="nor_gl")
    disp = sampler(photo(ROCK, kind="Displacement"))
    if "--file" in sys.argv:             # T206: --work's pictures into the game
        anchors = props3d.load_data()
        file_work(sys.argv[sys.argv.index("--file") + 1], anchors)
        props3d.save_data(anchors)
        sys.exit(0)
    if "--work" in sys.argv:             # T206: "piece:look" ones, several processes side by side (ROCK_THREADS=1), then --file <dir>
        k_ = sys.argv.index("--work")
        WORK = sys.argv[k_ + 1]
        os.makedirs(WORK, exist_ok=True)
        del sys.argv[k_:k_ + 2]
    if "--rampart" in sys.argv:          # T206: the whole wall
        sys.argv += RAMPART_ALL
    req = [a for a in sys.argv[1:] if not a.startswith("--")] or (HEDGE_ALL if "--hedges" in sys.argv else [])
    if "--dwall" in sys.argv or "--dwall-draft" in sys.argv:              # T134: the dungeons' wall kits (--dwall-draft: a run, a corner and an end of each)
        req = req or [n for n in DW_NAMES if "--dwall-draft" not in sys.argv or base_of(n) in ("run_x4", "corner_out", "end_r")]
    if "--t173" in sys.argv:             # T173: the kit, with the two by-name pieces that chain with it
        req = req or [a for a in ALL if not base_of(a).startswith(("opening_", "stair_", "nook_"))] + ["tall_cave", "tall_shore_jetty_y"]
    if "--t192" in sys.argv:             # T192: the falls, the rapids, the stream's stones
        req = req or T192
    if "--t143" in sys.argv or "--t143-draft" in sys.argv:              # T143: the Warrens' set pieces (and doors)
        req = req or ["dwall_warrens_" + p for p in (T143_DRAFT if "--t143-draft" in sys.argv else T143_SET)]
    if "--t144" in sys.argv or "--t144-draft" in sys.argv:              # T144: the Hollow Deep's set pieces and lips
        req = req or ["dwall_hollow_" + p for p in (T144_DRAFT if "--t144-draft" in sys.argv else T144_SET)]
    one = {a: a.partition(":") for a in req}
    if req and all(q[0] in RAMPART for q in one.values()):                                         # (T206: its shore ends' stones)
        dims = {"land": build_library("land"), "shore": None}
    elif req and all(base_of(a) in QUAY or a in WALKS or a in HEDGE for a in req):                 # T97, T100, T105:
        dims = {k: None for k in SCANS}                                                            # no scans
        if any(a in HEDGE for a in req):
            PDIMS.update(build_plants())                                                           # (T105: the plants)
    elif req and all(dwall_of(a) for a in req):                                                    # T134: the land scans only
        dims = {"land": build_library("land"), "shore": None}
        PDIMS.update(build_plants())
    elif req and all(base_of(a) in FL.FALLS or a in FL.STREAM or a == "weir" for a in req):                       # T192: the land's too
        dims = {"land": build_library("land"), "shore": None}
        PDIMS.update(build_plants())
    else:
        dims = {k: build_library(k) for k in SCANS}
        PDIMS.update(build_plants())
    with tempfile.TemporaryDirectory() as tmp:
        if "--preview" in sys.argv:
            preview(sys.argv[sys.argv.index("--preview") + 1], disp, dims, tmp)
            sys.exit(0)
        if WORK:
            for pid, _, n in one.values():
                for n in [int(n)] if n else range(nvariants(base_of(pid), pid.startswith("tall_run"))):
                    inf = render_variant(pid, n, disp, dims, tmp)
                    inf["cells"] = [[int(x), int(y), v] for (x, y), v in inf["cells"].items()]
                    json.dump(inf, open(os.path.join(WORK, "info_%s_%d.json" % (pid, n)), "w"))
            sys.exit(0)
        ids = req or ALL                      # (--hedges: every hedge piece, T105)
        anchors = props3d.load_data()
        for pid in ids:
            render_piece(pid, disp, dims, anchors, tmp)
            props3d.save_data(anchors)
            for f in ("rock_%s.png" % pid, "rockshadow_%s.png" % pid):     # T93b's single renders
                if os.path.exists(os.path.join(OUT, f)):
                    os.remove(os.path.join(OUT, f))
