#!/usr/bin/env python3
"""T92: Saltmere's town, laid out by hand from T91's kit (PLAN "Places made for the camera").

Every building, stall, lamp, prop, boat and person in the town is one line below: its tile (the town's own
coordinates; the province adds TOWN), what it is, and what it is there for. So is its ground (T95's GROUND: what
wears each area). tools/gen_world.py calls stamp() on
the 80x80 town before it is pasted into the province, and writes the map's "kit" table from KIT.

Composed for the camera: u = x - y runs across the screen, v = x + y down it (a larger v is nearer the viewer).
  - the quay runs straight across the screen (v 96-99), the harbour basin below it (v >= 100), the town above;
  - the road inland comes down from the north gate, first south, then straight down the screen (u -29..-26),
    so the buildings beside it never stand in front of it;
  - the market is the paved square where the road meets the quay: the Harbour Warehouse on its north side,
    the Tarred Gull on its west, open to the quay, the basin and the landing's beach;
  - the crowded part (Chandler's, the Gull's back, Netmender's yard, the lane to the west gate) is up-screen
    of all three; the work buildings stand in a row along the north wall, their doors on the coast road east.

    python3 tools/town.py        # prints the town as characters and the camera check (no file changes)
"""
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render_rocks as RR         # T93c: chain() lines the rock pieces up by their joins (no Blender needed)

# kit piece -> (w, d, door column from x0 (on the south face), L-shaped, body char, door char, height on screen in
# v units (32 px): what the piece hides up-screen of its back edge)
PIECES = {
    "netmender": (6, 7, 2, False, "N", "V", 8), "cottage_a": (6, 7, 3, False, "N", "V", 8),
    "cottage_b": (6, 7, 2, False, "N", "V", 8), "shed": (4, 5, 1, False, "N", "V", 6),
    "loft": (4, 8, 2, False, "B", "w", 9), "warehouse": (10, 8, 5, False, "B", "w", 10),
    "chandler": (7, 8, 2, True, "X", "x", 12), "ropewalker": (7, 8, 2, True, "X", "x", 12),
    "townhouse": (7, 8, 3, False, "X", "x", 12), "townhouse_l": (7, 8, 2, True, "X", "x", 12),
    "gull": (7, 9, 3, False, "I", "i", 12), "smithy": (7, 7, None, False, "O", None, 8),
    "barracks": (10, 5, 5, False, "B", "w", 9),           # T129b
    "lighthouse": (6, 6, 2, False, "L", "L", 38),        # T100b: its door (69, 81) a portal into its storey
}

# ---- buildings: name, kit piece, top-left tile, interior (its portal step char), what it is there for
BUILDINGS = [
    ("Chandler's Townhouse", "chandler", (7, 44), ("townhouse_north", "4"),
     "the oldest corner, against the rampart; its door on the lane to the west gate"),
    ("The Tarred Gull", "gull", (15, 53), ("inn", "J"),
     "the market's west side; its door on the landing's beach, the stalls along its east wall"),
    ("Netmender's Cottage", "netmender", (7, 57), ("cottage_west", "1"),
     "on the landing, gable to the sea, its yard behind it"),
    ("Harbour Warehouse", "warehouse", (27, 44), ("warehouse_north", "6"),
     "the market's north side, its doors on the square and the quay"),
    ("The smithy", "smithy", (38, 44), None, "beside the warehouse, its open front on the quay's east end"),
    ("Ropewalker's Townhouse", "ropewalker", (46, 44), ("townhouse_south", "5"),
     "along the coast road east, its notch to the road"),
    ("Tallow Store", "loft", (54, 44), ("warehouse_south", "7"), "the last on the coast road east, by the east gate"),
    ("Saltcooper's Cottage", "cottage_b", (52, 55), ("cottage_east", "2"),
     "by the harbour mouth across the basin, nothing behind it but the coast road's far side"),
    ("The lighthouse", "lighthouse", (67, 76), ("lighthouse", "8"),
     "T100: on the island out at sea, its door over the stair's landing, ~24.5 m; its strip up-screen falls on the sea"
     " and Saltcooper's south-west corner, nowhere near a route"),
    ("The barracks", "barracks", (44, 10), None, "T129b: along the top of its yard outside the wall, its long wall, door and "
     "shields on the drill yard; what its strip hides is its own back fence and the meadow"),
]
INN_RETURN = "K"            # the inn's return tile: one south of its step
SOUTH = 24                  # T100: rows of sea the province grew south (gen_world.py adds them under the town's 80)

# ---- the market's four stalls (today's 3x1 along x and 1x3 along y), against its built sides, awnings to the square
STALLS = [
    ((28, 52), "x", "against the warehouse, west of its door"),
    ((34, 52), "x", "Odric's, against the warehouse, east of its door"),
    ((22, 55), "y", "along the Gull's east wall"),
    ((22, 60), "y", "along the Gull's east wall, nearer the beach"),
]
# ---- lamps where a road comes in (one each, never in pairs)
LAMPS = [
    ((26, 51), "the road inland's foot, by the warehouse's corner (T189: it stood behind the Gull's log store, its foot on the store's roof)"),
    ((45, 52), "the coast road east, between the smithy and Ropewalker's"),
    ((13, 63), "the lane down to the landing"),
    ((7, 51), "inside the west gate"),
]
# ---- props by hand
PROPS = [
    ((31, 52), "k", "crates at the warehouse door"), ((33, 52), "k", "barrels at the warehouse door"),
    ((22, 59), "k", "goods at the nearer west stall's end"), ((22, 54), "k", "goods at the first west stall's end"),
    ((27, 52), "k", "barrels at the first stall's end"),
    ((36, 62), "k", "barrels on the quay"), ((40, 57), "k", "crates on the quay"),
    ((14, 45), "A", "woodpile against Chandler's east wall"),
    ((13, 55), "A", "woodpile against the Gull's west wall"),
    ((45, 47), "U", "the handcart by the smithy"),
    ((16, 62), "Y", "a bench by the Gull's door"),
    ((11, 64), "Y", "a bench by Netmender's door"),
    ((8, 54), "p", "Netmender's yard"), ((9, 54), "p", "Netmender's yard"), ((10, 54), "p", "Netmender's yard"),
    ((23, 46), "t", "the yard behind the warehouse"), ((23, 47), "t", "the yard behind the warehouse"),
]
# ---- boats (T93), each a single-tile prop whose sprite lies along the screen (8 m / 5 m long, centred on the tile):
# "@" the fishing boat moored in the basin with her waterline at the surface, "e" a rowboat drawn up on the shingle
BOATS = [((38, 68), "@", "moored just off the quay's steps, clear of them (T97; the run below the market left clear)"),
         ((44, 64), "@", "moored out in the basin (T93c)"),
         ((11, 66), "e", "drawn up on the landing, below Netmender's door"),
         ((21, 66), "e", "drawn up on the landing's shingle, bow to the sea"),
         ((27, 66), "e", "drawn up by the quay's west end (T189: all of her on the sand, off the cobbles)")]
# T100c (owner: "perpendicular to the jetty", then "No the end of the jetty"): the island's rowboat lies along y, across the
# jetty's far end, afloat, her side to the last planks. Past the town's 80 columns (the jetty runs on to x 81), so
# gen_world.py sets it after the stamp: (x, y, char, why), the tile must be sea.
OUT_BOATS = [(82, 80, "(", "the island's rowboat (rowboat_y), moored across the jetty's end beside its boatman (maps.gd \"boatmen\")")]
# ---- people
PEOPLE = [
    ((33, 56), "S", "the start: the market, south of Odric's stall"),
    ((37, 52), "M", "Odric the Pedlar, at the near end of his stall"),
    ((21, 50), "Q", "Warden Hale, at the road inland's foot"),
    ((26, 62), "q", "Tolvar: his old place; T205 stands him by the open grave (tools/chapel.py TOLVAR) once all else is laid"),
    # T121: the trainers (SKILLS.md section 4; data/npc_types.gd "train")
    ((41, 51), "0", "Brennick, the Sellsword's trainer, in the smithy's open front"),
    ((10, 53), "9", "Wenna, the Ashcaller's trainer, at Chandler's Townhouse's door"),
    ((53, 63), ";", "Elowen, the Saltbinder's trainer, at Saltcooper's Cottage's door"),
    ((28, 58), "v", "the market"), ((35, 60), "v", "the quay"), ((20, 65), "v", "the landing"),
    ((44, 54), "v", "the coast road east"), ((11, 52), "v", "the lane to the west gate"),
]
# ---- people of today's map moved out of the way (from, to, why)
MOVED = [((37, 42), (39, 42), "the farmer, a step aside from the farmhouse's path")]
# ---- the rampart (its tiles; T98 draws it from RAMPART below). T98 round 2 (owner: "maybe on the outside of the farm
# area"): it closes the town and the farm north of it, the fields' outer hedges' line on the west (x 4) and north (y 22),
# then on past the road north to x 67 and down the east side to above the point; no building within 2 tiles of it.
WALL = [((4, 22), (4, 66)), ((4, 22), (67, 22)), ((67, 22), (67, 59))]
GATES = [((22, 22), (24, 22), "north gate: the road inland, where it leaves the fields for the road along y 19-21"),
         ((61, 22), (63, 22), "north-east gate: the road north (x 61-63) out of the strip east of the fields"),
         ((4, 52), (4, 54), "west gate: the lane to the west, past Chandler's door"),
         ((67, 51), (67, 53), "east gate: the coast road east, on to the east wood's road (town x 80)")]
EAST_ROAD = (63, 51, 79, 53)      # the coast road east from the road north to the map's east wood (x0, y0, x1, y1)

# ---- T129b: the barracks' yard (owner: "in its own fenced-off area abutting the town"): outside the wall, against the
# rampart west of the road north, fenced with the rampart's own pieces (its west and north sides, a watch platform at
# each corner, the ditch outside; the east side, along the road, the east wall's pieces with the ditch toward the camera),
# the hall across its top, the drill yard open below it. Its fourth side is the town's rampart (y 22), which hides the
# yard's last two rows from the camera, so nothing stands there. 14 x 13 inside (the card's 14 x 10 and those rows, and
# the clear strip behind the hall). Its one gate on the road, toward the north-east gate.
YARD = (42, 8, 57, 22)            # the fence's lines: west, north, east; south the rampart's
YARD_WN = ((42, 20), ["rampart_y2", "rampart_y4", "rampart_y2", "rampart_y4", "rampart_corner_in", "rampart_x4", "rampart_x2",
                      "rampart_x4", "rampart_x2", "rampart_corner_out"])
YARD_E = ((57, 20), ["rampart_ey2", "rampart_gate_ey", "rampart_ey4"])
YARD_GATE = [(57, 15), (57, 16), (57, 17)]
# its ground from (43, 9): trodden earth where the guard drills, stands and waters its horses, grass where nobody walks
YARD_ROWS = ["..............",
             "...........,..",       # (the hall over x 44-53, y 10-14)
             "...........,,.",
             "...........,,.",
             "...........,,.",
             "...........,,,",
             "..,,,,,,,,,,,,",
             ".,,,,,,,,,,,,,",
             "..,,,,,,,,,,,,",
             "..,,,,,,,,,,,.",
             ".,,,,,,,,,,,..",
             "...,,,,,.,,...",
             "......,,......"]
YARD_APRON = [(58, 15, 60, 17), (59, 14, 60, 18)]            # from the gate to the road north
YARD_PROPS = [
    ((48, 19), ")", "the weapons rack between the pells, out from the hall and the fence, so its spears stand against bare ground"),
    ((51, 15), "k", "casks by the door"), ((53, 15), "Y", "a bench against the wall past them"),
    ((44, 18), "[", "a pell (the tile picks the one with the shield)"), ((52, 18), "[", "the other, across the yard"),
    ((54, 12), "`", "the trough along the hall's gable end, handy for the gate"),
    ((43, 14), "A", "the hall's firewood, at its far end"),
    # weeds and fallen stones along the fence's foot, where no boot goes: over the ditch's cut ends by the gate and the
    # straight lip of the bank, at no even step (the Joiner)
    ((58, 19), "b", "over the ditch's end south of the gate (the sentry stands by its north end)"),
    ((59, 11), "b", "on the ditch's lip"), ((59, 9), "r", "stones off the bank"),
    ((49, 21), "b", "the foot of the rampart's bank, inside the yard"), ((44, 20), "r", "the same"),
    ((46, 24), "b", "the bank's lip on the town's side"), ((51, 24), "r", "the same"), ((53, 24), "b", "the same"),
]
YARD_PEOPLE = [((58, 14), "G", "the sentry at the yard's gate, close by its north post, off the way out")]
YARD_POSTS = [(55, 14), (55, 18)]    # where the patrol's two stand between patrols, inside the gate by its posts, off the
YARD_MUSTER = (55, 16)               # way out; and where they fall in (gen_world.py writes both into data/routes.gd)
# The road between the two north gates ran along the rampart here (y 19-21): it goes round the yard now, on up to the road
# north. Its middle, r 1.3 (town tiles).
YARD_ROAD = [(24, 20), (29, 19.5), (34, 15.5), (37, 9), (41, 4), (48, 2.5), (61, 2.5)]

# ---- T93c: the headland and the lighthouse; T100 (Gate 13b: "on an actual peninsula headland possibly island with
# causeway"; the owner over T100's draft, tools/mockups/peninsula_draft.png: the island, not the peninsula): a rock off
# the shore east of the harbour mouth, cut from it by a channel, T99's tall shore faces on its south and east sides
# (the ones the camera sees), the tower (6x6, ~24.5 m) at its south-west, the cove east of it; its north and west
# sides (away from the camera: no face) a low rocky shore. T100 re-carded (the owner over round 6's draft: "move the
# whole thing further out to the sea. Scrap the causeway, we can have a boat row the hero out to the island. There
# needs to be a wooden stair going down to a sea level jetty on the side"): the province grows south (gen_world.py
# SOUTH), the island stands ~10 tiles off the shore (10 below Saltcooper's, 7 off the east shore's corner), its east
# face is render_rocks.py's tall_shore_jetty_y (draft 2, owner: the east face, not the south: a wooden stair from the
# ledge, which runs on from the tower's front to the island's south-east corner, down along the face to a jetty at the
# water's level, where T100c's boat comes in), and the causeway is gone: no way out until T100c.
HEAD = dict(chain=((66, 88), ["tall_shore_end_l", "tall_shore_run_x2", "tall_shore_run_x4", "tall_shore_run_x2",
                              "tall_shore_corner_out", "tall_shore_jetty_y", "tall_shore_end_r"]),
            top=(62, 73, 73, 84), root=lambda x, y: False, channel=(55, 61, 79, 64))
# top: the raised ground as the camera sees it (x0, y0, x1, y1; its faces' cells come from their footprints); root: the
# low shore it joins (none: an island); channel: the water between the shore and the island
POINT = HEAD["chain"]                   # 1st frame, chain (the south face, the corner, the east face)
# ---- T97: the quay wall (tools/render_rocks.py QUAY). The quay stands 1.33 m over the water on dressed granite: its
# front straight across the screen, the coping's edge where the cobbles end (v 99.5), the face over the cells v 100-101
# (v 100 cobbled under it, v 101 water), the water below; at its west end the wall turns to the sea and dies into the
# landing's sand; at its east end it turns down the basin's east side (seen edge on) along the path to Saltcooper's
# and goes down to the sea where that land ends (T100: the causeway that ran on to the point is gone).
QUAY_WALL = ((32, 67), ["quay_end_l", "quay_steps", "quay_run4", "quay_turn", "quay_side4",
                        "quay_end_r"])   # the steps where the boats come in, below the market's west half
# ---- T98: the rampart, rendered (tools/render_rocks.py RAMPART): split oak stakes lashed to two rails on an earth bank.
# Chained like POINT: the west wall from its foot by the landing (y 66) up to the north-west corner, the north wall
# along to the north-east corner; the east wall from its foot (y 59, above the point) up to that corner's second join
# (RR.RAMPART_DOWN). The gates where GATES has their openings; lengths of 2 and 4 alternate, and T206's
# `wall_looks` gives each run a look no other on the screen has. Round 2's line (round 1's, on today's 'W' by the houses, was turned down: PLAN T98). The ditch is on the
# outside (round 4): behind the north and west walls, toward the camera on the east wall (its own "rampart_e..." pieces).
_RUNS = lambda a, n: [("rampart_%s2" if k % 2 == 0 else "rampart_%s4") % a for k in range(n)]     # 2, 4, 2, ... 2
RAMPART_WN = ((4, 65), ["rampart_end", "rampart_y2", "rampart_y4", "rampart_y2", "rampart_gate_y"] + _RUNS("y", 9)
              + ["rampart_corner_in"] + _RUNS("x", 5) + ["rampart_gate_x"] + _RUNS("x", 11) + ["rampart_gate_x",
                                                                                            "rampart_corner_out"])
RAMPART_E = ["rampart_end_e", "rampart_ey2", "rampart_gate_ey"] + _RUNS("ey", 9)   # its ditch toward the camera
ROCK_ONE = [((60, 80), "shore_boulder_b", "off the island's low west shore, toward the town"),
            # T100 draft 3 (owner: "The back of the island doesnt look right. Scale seems off, no cliff face from
            # behind"; chosen: a rocky rim, deep dark water behind, data/maps.gd "shore_steep"): its back (north and
            # west) edge, which no face can show from this camera, rough with outcrops and crags, boulders off it
            ((62, 73), "crag_a", "the island's north-west corner: its highest rock"),
            ((65, 73), "outcrop_c", "along the north edge"), ((68, 73), "outcrop_a", "along the north edge"),
            ((71, 73), "outcrop_b", "along the north edge, by the east face's free end"),
            ((62, 76), "outcrop_d", "along the west edge"), ((62, 79), "outcrop_b", "along the west edge"),
            ((62, 82), "outcrop_a", "along the west edge, by the south face's free end"),
            ((64, 71), "shore_boulder_a", "off the north edge"), ((70, 71), "shore_boulder_b", "off the north edge"),
            ((60, 75), "shore_boulder_a", "off the west edge"),
            ((69, 82), "boardwalk_lh", "T100 drafts 3-6: the boardwalk from the stair's landing round the tower's south, west "
             "and north sides, past its door (69, 82), raised on posts, level with the landing, its rail running on round it"),
            ((69, 82), "boardwalk_lh_w", "its west and north sides, behind the tower (a piece of their own, so the tower "
             "sorts between them and the south side)"),
            ((71, 91), "shore_boulder_a", "off the island's tall south face (T100: clear of the east face's stair)")]      # frames
LEDGE = (66, 75, 73, 84)          # packed ground round the tower (x0, y0, x1, y1), the lighthouse's 6x6 inside it, and on
#                                   to the stair's landing in front of it
# ---- T105: the fields' hedges, rendered (tools/render_rocks.py HEDGE): shrubs on a low bank, replacing today's 'h'
# blocks on the same lines (gen_world.py FIELDS' rings and the farm's east hedge at x 41). Each straight side is a chain
# (render_rocks.chain: x sides from the west, y sides from the south, so the first frame is the southmost piece's top
# tile), lengths mixed so no piece stands beside itself; the corners one tile each. The gaps where the paths cross into
# the fields (hedge_gap_y: its middle two tiles open) where today's are, but the lower fields' (y 38-39) a tile south
# (39-40), so one gap piece serves every side.
_X, _Y = ["hedge_end_w", "hedge_x2", "hedge_x4", "hedge_x2"], ["hedge_end_w", "hedge_x3", "hedge_x2", "hedge_x3"]
HEDGES = [((6, 25), _X, "the west field's north side, from the rampart's corner (a tile clear of it) to its corner"),
          ((6, 34), _Y, "the west field's south side"), ((6, 35), _X, "the south-west field's north side, beside it"),
          ((6, 42), _Y, "the south-west field's south side, above the town's north row"),
          ((25, 25), _X, "the middle field's north side, from the road's bend by the north gate"),
          ((24, 34), ["hedge_x4", "hedge_x3", "hedge_x4"], "the middle field's south side"),
          ((24, 35), ["hedge_x2", "hedge_x4"], "the south field's north side, beside it"),
          ((24, 42), ["hedge_x4", "hedge_x2"], "the south field's south side, above the farmhouse's yard"),
          ((16, 32), ["hedge_y2", "hedge_gap_y", "hedge_y2"], "the west field's east side, its gate (29-30) onto the road"),
          ((16, 38), ["hedge_gap_y", "hedge_y2"], "the south-west field's east side, its gate (39-40) onto the road"),
          ((35, 32), ["hedge_y2", "hedge_y4", "hedge_y2"], "the middle field's east side"),
          ((23, 32), ["hedge_y2", "hedge_gap_y", "hedge_end_n"], "the middle field's west side, its gate (29-30) onto "
           "the road; its north end free where the road bends to the north gate"),
          ((30, 38), ["hedge_y4", "hedge_y2"], "the south field's east side, toward the farmhouse"),
          ((23, 38), ["hedge_gap_y", "hedge_y2"], "the south field's west side, its gate (39-40) onto the road"),
          ((41, 41), ["hedge_end_s", "hedge_y4", "hedge_y3", "hedge_gap_y", "hedge_y4", "hedge_end_n"],
           "the farm's east hedge (x 41), from above the town's north row to a tile below the rampart; its gap (31-32) "
           "onto the strip east of the fields")]
HEDGE_CORNERS = [((16, 25), "hedge_corner_ne"), ((16, 34), "hedge_corner_se"), ((16, 35), "hedge_corner_ne"),
                 ((16, 42), "hedge_corner_se"), ((35, 25), "hedge_corner_ne"), ((35, 34), "hedge_corner_se"),
                 ((23, 34), "hedge_corner_sw"), ((23, 35), "hedge_corner_nw"), ((30, 35), "hedge_corner_ne"),
                 ((30, 42), "hedge_corner_se"), ((23, 42), "hedge_corner_sw")]      # (frames: the corner's tile)
ROCKS = {}                        # filled by stamp(): footprint top-left tile -> piece id (the map's "rocks" table)
KEEP_M = []                       # T129b: the old map's monster marks (x, y, char) under the barracks' yard and its road, likewise
KEEP_Z = []                       # the east shore's drowned marks under the point (gen_world.py keeps their spawn list)


def rock_feet():
    """rockfoot_<id> from data/props.gd: [w, d, mask, ox, oy]."""
    s = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "props.gd")).read()
    a = json.loads(re.search(r"const ANCHORS := (\{.*?\})\n", s, re.S).group(1))
    return {k.split("rockfoot_", 1)[1]: v for k, v in a.items() if "/rockfoot_" in k}


def rampart_pieces():
    """[(piece, frame)]: both chains, the east one shifted so its last join meets the north-east corner's second."""
    wn = RR.chain(*RAMPART_WN)
    cx, cy = wn[-1][1]
    e = RR.chain((0, 0), RAMPART_E)
    j = RR.JOINS[RAMPART_E[-1]][1]
    lx, ly = e[-1][1]
    dx, dy = round(cx + RR.RAMPART_DOWN[0] - lx - j[0]), round(cy + RR.RAMPART_DOWN[1] - ly - j[1])
    return wn + [(pid, (fx + dx, fy + dy)) for pid, (fx, fy) in e]


SCREEN = (1600, 720)             # a long phone's screen at the game's zoom, px of the world


def wall_looks(rocks):
    """T206: {tile: look}: which picture (render_rocks.py's variants, palisade.py LOOKS) stands at each of the wall's runs, so that no
    two alike are ever on one screen. The hardest place first: the one whose neighbours have used up the most looks."""
    def box(at, pid):             # the run's ends on the screen
        n = int(pid[-1])
        dx, dy = (n, 0) if pid[-2] == "x" else (0, n)
        ends = [(at[0] - (0.5 if dx else 0), at[1] - (0.5 if dy else 0))]
        ends.append((ends[0][0] + dx, ends[0][1] + dy))
        u, v = [(x - y) * 48 for x, y in ends], [(x + y) * 32 for x, y in ends]
        return min(u), max(u), min(v), max(v)

    def together(a, b):
        return max(a[0], b[0]) - min(a[1], b[1]) < SCREEN[0] and max(a[2], b[2]) - min(a[3], b[3]) < SCREEN[1]
    out = {}
    for pid in RR.PAL.LOOKS:
        at = sorted(t for t, p in rocks.items() if p == pid)
        bx = {t: box(t, pid) for t in at}
        near = {t: [q for q in at if q != t and together(bx[t], bx[q])] for t in at}
        mine = {}
        while len(mine) < len(at):
            t = max((t for t in at if t not in mine), key=lambda t: (len({mine[q] for q in near[t] if q in mine}), len(near[t])))
            used = {mine[q] for q in near[t] if q in mine}
            free = [k for k in range(RR.PAL.LOOKS[pid]) if k not in used]
            assert free, ("too few looks of", pid, "for one screen at", t)
            mine[t] = min(free, key=lambda k: (list(mine.values()).count(k), k))
        out.update(mine)
    return out


def hedge_pieces():
    """[(piece, frame)]: every side's chain and the corners."""
    out = [pc for f, ids, _why in HEDGES for pc in RR.chain(f, ids)]
    return out + [(pid, f) for f, pid in HEDGE_CORNERS]


WAY_OUT = [(66, 82, 73, 84), (73, 77, 82, 85)]   # T100: the ledge in front of the tower and beside it, the stair, the jetty:
#                                   town_view's "to the tower" (every walkable tile in it)


def point_top(x, y):          # the headland: its raised ground (the cells under its faces are added by stamp()) and the
    x0, y0, x1, y1 = HEAD["top"]                     # shore it joins
    return x0 <= x <= x1 and y0 <= y <= y1 or HEAD["root"](x, y)


def channel(x, y):            # the sea round the island and between it and the shore (T100: where the causeway ran too)
    c = HEAD["channel"]
    return (y >= 64 and x >= 45) or (c is not None and c[0] <= x <= c[2] and c[1] <= y <= c[3])


# ---- ground
SEA_Y = 68                                   # the sea from here down (x 5-58)
STRAND_Y = 64                                # the landing's beach and the shore


# T189: the strand under Saltcooper's: the sea ran in under the corner of the house (stamp lays it over the channel)
SALT_SHORE = ({(x, y) for y in range(61, 64) for x in range(55, 63 - (y - 61))} | {(x, 64) for x in range(52, 59)} | {(55, 65), (56, 65)}
              | {(58, 60), (59, 60), (60, 60)})


def basin(x, y):          # T93c: -10 before the causeway; T97: 100 before the wall; T100: open to the sea past the land
    return y < SEA_Y and x + y >= 101 and (x - y <= -14 or y >= 64)


def quay(x, y):
    return y < SEA_Y and 96 <= x + y <= 99 and x - y <= -13


def market(x, y):
    return 22 <= x and 52 <= y <= 63 and x + y <= 95 and x - y <= -12


def road_upper(x, y):         # from the north gate south, then the first of its turn down the screen
    return (18 <= x <= 20 and 44 <= y <= 47) or (48 <= y <= 49 and -29 <= x - y <= -26)


def road_foot(x, y):          # its last stretch, where it opens into the market
    return 50 <= y <= 53 and -29 <= x - y <= -26


def road_inland(x, y):
    return road_upper(x, y) or road_foot(x, y)


def coast_road_east(x, y):
    return 52 <= y <= 54 and 38 <= x <= 57


def box(x0, y0, x1, y1):
    return lambda x, y: x0 <= x <= x1 and y0 <= y <= y1


# ---- T95: the town's ground by use (Gate 13b: "thought is needed as to what areas would and should be cobbled").
# Laid in this order over the town inside the rampart down to the sea (x 6-58, y 43-67), each area over the ones before
# it: cobbles only where carts, barrels and crowds wear the ground hardest; packed earth where feet and the odd cart
# go, its edges worn into the grass by ground.gdshader's ragged borders; grass where nothing wears it; sand at the
# landing. Today's grounds only: "." grass, "," dirt (packed earth), ":" cobble, "_" sand, "=" soil.
GROUND = [
    (".", lambda x, y: y < STRAND_Y, "grass: behind and between the houses, where nothing wears it"),
    ("_", lambda x, y: y >= STRAND_Y, "the landing's sand: rowboats drawn up, nets spread to dry"),
    ("~", basin, "the harbour basin"),
    (",", box(24, 44, 26, 50), "the warehouse's back yard behind its hurdles (grass between them and the road): "
                               "carts stand and casks wait there"),
    (",", box(11, 48, 13, 51), "Chandler's yard, in the L of the house"),
    (",", box(50, 48, 52, 51), "Ropewalker's yard, in the L of the house, open to the coast road"),
    ("=", box(7, 55, 12, 56), "Netmender's kitchen plot behind the cottage, hurdles between it and the lane"),
    (",", road_upper, "the road inland from the north gate: packed earth, as it runs on outside the wall"),
    (",", coast_road_east, "the coast road east, past the work buildings' doors to the east gate"),
    (",", lambda x, y: y == 52 and 7 <= x <= 21, "the lane from the west gate past Chandler's door"),
    (",", box(13, 53, 14, 63), "the lane down to the landing along the Gull's west wall"),
    (",", box(37, 43, 37, 51), "the path up to the farmhouse between the warehouse and the smithy (T98: no gate now)"),
    (",", box(35, 43, 36, 43), "the farmhouse's doorstep"),
    (",", box(38, 51, 45, 51), "trodden earth before the smithy's open front"),
    (",", box(17, 62, 21, 63), "the Gull's doorstep, trodden from the market and the beach"),
    (",", box(52, 62, 54, 63), "Saltcooper's doorstep and its path to the quay"),
    (",", lambda x, y: -13 <= x - y <= -11 and x + y >= 96 and y <= 63, "T100: the path down the basin's east side "
     "from the quay to Saltcooper's, behind the quay wall's coping (the causeway's set stones gone)"),
    (":", road_foot, "the road's last stretch, where the carts turn into the market"),
    (":", market, "the market: cobbles under the stalls' crowds and the carts"),
    (":", quay, "the quay where the boats unload: cobbles under the casks and carts"),
]


def body_tiles(piece, x0, y0):
    w, d, door, ell, body, dch, h = PIECES[piece]
    out = {}
    for y in range(y0, y0 + d):
        for x in range(x0, x0 + w):
            if not (ell and x >= x0 + 4 and y >= y0 + 4):
                out[(x, y)] = body
    if door is not None:
        out[(x0 + door, y0 + d - 1)] = dch
    return out


def lay_yard(T, feet):
    """T129b: the barracks' yard: its ground, the road round it, its fence, props and people (the hall is in BUILDINGS)."""
    x0, y0, x1, y1 = YARD
    marks = {(x, y): T[y][x] for y in range(22) for x in range(len(T[0])) if T[y][x] in "fgas"}
    for y in range(17, 22):                   # the old road along the rampart, from past the north gate to the road north
        for x in range(27, 60):
            if T[y][x] == ",":
                T[y][x] = "."
    for y in range(y0 - 2, y1):               # nothing standing in it, or within two tiles of its fence
        for x in range(x0 - 2, x1 + 3):
            if T[y][x] in "TPj^br":
                T[y][x] = "."
    for (ax, ay), (bx, by) in zip(YARD_ROAD, YARD_ROAD[1:]):
        n = int(max(abs(bx - ax), abs(by - ay)) * 3) + 1
        for i in range(n + 1):
            px, py = ax + (bx - ax) * i / n, ay + (by - ay) * i / n
            for y in range(max(0, int(py) - 2), int(py) + 3):
                for x in range(int(px) - 2, int(px) + 3):
                    if (x - px) ** 2 + (y - py) ** 2 <= 1.7 and T[y][x] not in "DFERC":     # (the old map's cave, which
                        T[y][x] = ","                                                       # gen_world.py turns to road)
    for r, row in enumerate(YARD_ROWS):
        for k, c in enumerate(row):
            T[y0 + 1 + r][x0 + 1 + k] = c
    for ax, ay, bx, by in YARD_APRON:
        for y in range(ay, by + 1):
            for x in range(ax, bx + 1):
                T[y][x] = ","
    for pid, (fx, fy) in RR.chain(*YARD_WN) + RR.chain(*YARD_E):
        w, d, mask, ox, oy = feet[pid]
        ROCKS[(fx + ox, fy + oy)] = pid
        for k, c in enumerate(mask):
            x, y = fx + ox + k % w, fy + oy + k // w
            if c != ".":
                assert T[y][x] in ".,", (pid, (x, y), T[y][x])
                assert (c == "o") == ((x, y) in YARD_GATE), (pid, (x, y), c)
                T[y][x] = "|" if c == "#" else "d"
    for (x, y), c, _why in YARD_PROPS + YARD_PEOPLE:
        assert T[y][x] in ".,", ("the yard's", c, "on", T[y][x], (x, y))
        T[y][x] = c
    KEEP_M[:] = [(x, y, c) for (x, y), c in marks.items() if T[y][x] != c]


def stamp(T):
    """Lay the town over T (80 rows of lists, today's map). Returns (BLD, KIT): BLD the buildings as dicts (name,
    piece, box, door, step, interior), KIT {(x0, y0): piece} in the town's coordinates."""
    N, NW = len(T), len(T[0])               # T100: rows past the town's 80 (the sea the province grew south)
    put = lambda x, y, c: T[y].__setitem__(x, c) if 0 <= x < NW and 0 <= y < N else None
    for y in range(SEA_Y, N):
        for x in range(5, 59) if y < 80 else range(NW):
            put(x, y, "~")
    for y in range(43, SEA_Y):
        for x in range(6, 59):
            for c, area, _why in GROUND:
                if area(x, y):
                    put(x, y, c)
    feet = rock_feet()
    cells = set()                           # T100: the cells under the island's faces are its ground, the rest sea;
    for pid, (fx, fy) in RR.chain(*POINT):  # the stair's ('p') too where they lie behind its face's base line (gx <= 0),
        if pid not in feet:                 # not the jetty's out in the sea (a piece not rendered yet: the draft)
            continue
        w, d, mask, ox, oy = feet[pid]
        cells |= {(fx + ox + k % w, fy + oy + k // w) for k, c in enumerate(mask)       # (a y face's base line at
                  if c in "#s" or (c == "p" and ox + k % w <= 0)}                       # x 0.5 in its frame)
    KEEP_Z.clear()
    for y in range(43, N):                  # T93c: the channel and cove, the island and its ledge
        for x in range(5, NW):
            land = point_top(x, y) or (x, y) in cells
            if T[y][x] == "z" and (channel(x, y) or land):
                KEEP_Z.append((x, y))
            if land:
                put(x, y, "," if LEDGE[0] <= x <= LEDGE[2] and LEDGE[1] <= y <= LEDGE[3] else ".")
            elif (x, y) in SALT_SHORE:       # T189
                put(x, y, "_")
            elif channel(x, y):
                put(x, y, "~")
    ROCKS.clear()
    for pid, (fx, fy) in RR.chain(*QUAY_WALL):     # T97: under the face cobbles above its middle, water below
        if pid not in feet:                        # (a piece not rendered yet: the draft)
            continue
        w, d, mask, ox, oy = feet[pid]
        ROCKS[(fx + ox, fy + oy)] = pid
        for k, c in enumerate(mask):
            x, y = fx + ox + k % w, fy + oy + k // w
            if c == "p":                                             # T189: the landing's slabs, over the sea
                put(x, y, "~")
            elif c == "s" and (pid == "quay_steps" or x + y <= 100):   # the treads and the quay's top (a side's
                put(x, y, ":")                                       # water column under its coping stays water)
            elif c == "#":
                put(x, y, ":" if x + y <= 100 else "~")
    for pid, (fx, fy) in RR.chain(*POINT) + [(pid, f) for f, pid, _why in ROCK_ONE]:
        if pid not in feet:
            continue
        w, d, mask, ox, oy = feet[pid]
        ROCKS[(fx + ox, fy + oy)] = pid
        for k, c in enumerate(mask):        # the stair's treads: walkable ground under the flight
            if c == "s":
                put(fx + ox + k % w, fy + oy + k // w, ",")
    line = {(x, y) for (ax, ay), (bx, by) in WALL for y in range(ay, by + 1) for x in range(ax, bx + 1)}
    for x in range(EAST_ROAD[0], EAST_ROAD[2] + 1):     # T98: the coast road east runs on out of the east gate
        for y in range(EAST_ROAD[1], EAST_ROAD[3] + 1):
            put(x, y, ",")
    for x, y in line:                       # T98: no tree, bush or rock on the line or against it, nor the hedge stubs
        for dx in range(-2, 3):             # left outside the north-west corner
            for dy in range(-2, 3):
                c = T[y + dy][x + dx] if 0 <= x + dx < NW and 0 <= y + dy < N else ""
                if c in "TPj^br" or (c == "h" and abs(dx) <= 1 and abs(dy) <= 1 and (x + dx, y + dy) not in line):
                    put(x + dx, y + dy, ".")
    for x, y in line:
        put(x, y, "W")
    for (ax, ay), (bx, by), _why in GATES:
        dx, dy = (1, 0) if ax == bx else (0, 1)     # across the wall
        for y in range(ay, by + 1):
            for x in range(ax, bx + 1):
                put(x, y, "d")
                for k in (-3, -2, -1, 1, 2, 3):     # trodden earth through it (the people stay where they stand)
                    if 0 <= x + dx * k < NW and 0 <= y + dy * k < N and T[y + dy * k][x + dx * k] not in "GvuMQqSW":
                        put(x + dx * k, y + dy * k, ",")
    for pid, (fx, fy) in rampart_pieces():    # T98: '|' under a piece's stakes (solid by the "rocks" table; gen_world.py
        if pid not in feet:                   # still walls it off), 'd' in its opening; a piece not rendered yet (the
            continue                          # draft) leaves today's 'W'
        w, d, mask, ox, oy = feet[pid]
        ROCKS[(fx + ox, fy + oy)] = pid
        for k, c in enumerate(mask):
            x, y = fx + ox + k % w, fy + oy + k // w
            if c == ".":                      # (not the piece's: corner_in's inner corner)
                continue
            assert T[y][x] == ("d" if c == "o" else "W"), (pid, (x, y), c, T[y][x])
            put(x, y, "|" if c == "#" else "d")
    for y in range(N):                        # T105: today's hedge blocks go; the rendered pieces take their lines
        for x in range(NW):
            if T[y][x] == "h":
                put(x, y, ".")
    for pid, (fx, fy) in hedge_pieces():
        if pid in feet:
            w, d, mask, ox, oy = feet[pid]
            ROCKS[(fx + ox, fy + oy)] = pid
            cells = {(fx + ox + k % w, fy + oy + k // w): c for k, c in enumerate(mask) if c != "."}
        else:                                 # a piece not rendered yet (the draft) leaves today's 'h'
            cells = {(fx + x, fy + y): c for (x, y), c in RR.hedge_cells(pid).items()}
        for (x, y), c in cells.items():
            assert T[y][x] in ".,=", (pid, (x, y), c, T[y][x])
            put(x, y, ("|" if pid in feet else "h") if c == "#" else ",")     # '|' solid by the "rocks" table; a
    lay_yard(T, feet)                                                         # gap's tiles trodden earth
    for at, k in wall_looks(ROCKS).items():
        ROCKS[at] += ":%d" % k
    BLD, KIT = [], {}
    for name, piece, (x0, y0), interior, why in BUILDINGS:
        w, d, door, ell, body, dch, h = PIECES[piece]
        for (x, y), c in body_tiles(piece, x0, y0).items():
            put(x, y, c)
        dt = (x0 + door, y0 + d - 1) if door is not None else None
        step = (dt[0], dt[1] + 1) if dt else None
        if interior:
            put(*step, interior[1])
            if interior[0] == "inn":
                put(step[0], step[1] + 1, INN_RETURN)
        BLD.append(dict(name=name, piece=piece, box=(x0, y0, x0 + w - 1, y0 + d - 1), door=dt, step=step,
                        interior=interior[0] if interior else None, why=why))
        KIT[(x0, y0)] = piece
    for (x, y), axis, _why in STALLS:
        for i in range(3):
            put(x + (i if axis == "x" else 0), y + (i if axis == "y" else 0), "m")
    for (x, y), _why in LAMPS:
        put(x, y, "l")
    for (x, y), c, _why in PROPS:
        put(x, y, c)
    for (x, y), c, _why in BOATS:
        assert T[y][x] == ("~" if c == "@" else "_"), "boat %s on %s at %s" % (c, T[y][x], (x, y))
        put(x, y, c)
    for (ax, ay), (bx, by), _why in MOVED:
        if T[ay][ax] in "GvuMQq09;" and T[by][bx] in ".,:_":
            T[by][bx], T[ay][ax] = T[ay][ax], "."
    for (x, y), c, _why in PEOPLE:
        assert T[y][x] in ".,:_", "%s on %s at %s" % (c, T[y][x], (x, y))
        put(x, y, c)
    near = [(x, y) for x, y in line for dx in range(-2, 3) for dy in range(-2, 3)
            if 0 <= x + dx < NW and 0 <= y + dy < N and T[y + dy][x + dx] in "XxNVOIiBwHnL"]
    assert not near, ("a building within 2 tiles of the rampart", near[:5])
    return BLD, KIT


# ---- the camera check (a rough model of town_view.gd: a building hides what is up-screen of its footprint for its
# height; the routes must not stand behind one)
def routes():
    out = set()
    for y in range(43, SEA_Y):
        for x in range(6, 59):
            if quay(x, y) or market(x, y) or road_inland(x, y):
                out.add((x, y))
    for y in range(43, 80 + SOUTH):
        for x in range(5, 80):
            if any(a <= x <= c and b <= y <= d for a, b, c, d in WAY_OUT):
                out.add((x, y))
    return out


def hidden(x, y, BLD):
    """Share of a hero's rect (40 x 88 px) at (x, y) under the buildings drawn in front of him (rough)."""
    hu, hv = x - y, x + y + 1
    worst = 0.0
    for b in BLD:
        x0, y0, x1, y1 = b["box"]
        h = PIECES[b["piece"]][6]
        cover = 0
        for i in range(8):                       # columns across the hero's 40 px (0.84 u)
            u = hu - 0.42 + 0.84 * (i + 0.5) / 8
            lo, hi = x0 - y1 - 1, x1 + 1 - y0
            if not (lo < u < hi):
                continue
            # front and back of the footprint's diamond at this u
            vf = min(2 * (x1 + 1) - u, u + 2 * (y1 + 1))
            vb = max(2 * x0 - u, u + 2 * y0)
            if hv >= vf:
                continue
            top = vb - h
            ov = max(0.0, min(hv, vf) - max(hv - 2.75, top))
            cover += ov / 2.75
        worst = max(worst, cover / 8)
    return worst


if __name__ == "__main__":
    T = [["." for _ in range(80)] for _ in range(80)] + [["~"] * 80 for _ in range(SOUTH)]
    BLD, KIT = stamp(T)
    print("    " + "".join(str(i // 10) for i in range(80)))
    print("    " + "".join(str(i % 10) for i in range(80)))
    R = routes()
    bad = sorted((round(hidden(x, y, BLD), 2), (x, y)) for x, y in R if T[y][x] in ":," and hidden(x, y, BLD) > 0.1)
    for y in range(40, 80 + SOUTH):
        print("%3d " % y + "".join("#" if any(p == (x, y) for _s, p in bad) else T[y][x] for x in range(80)))
    print("route tiles:", len(R), "hidden > 10%:", len(bad), bad[:12])
