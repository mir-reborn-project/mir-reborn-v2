#!/usr/bin/env python3
"""T92: Saltmere's town, laid out by hand from T91's kit (PLAN "Places made for the camera").

Every building, stall, lamp, prop, boat and person in the town is one line below: its tile (the town's own
coordinates; the province adds TOWN), what it is, and what it is there for. tools/gen_world.py calls stamp() on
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
    "lighthouse": (3, 3, None, False, "L", None, 18),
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
    ("The lighthouse", "lighthouse", (63, 63), None,
     "on the point's ledge above the harbour mouth, its lantern seen from the market across the basin"),
]
INN_RETURN = "K"            # the inn's return tile: one south of its step

# ---- the market's four stalls (today's 3x1 along x and 1x3 along y), against its built sides, awnings to the square
STALLS = [
    ((28, 52), "x", "against the warehouse, west of its door"),
    ((34, 52), "x", "Odric's, against the warehouse, east of its door"),
    ((22, 55), "y", "along the Gull's east wall"),
    ((22, 60), "y", "along the Gull's east wall, nearer the beach"),
]
# ---- lamps where a road comes in (one each, never in pairs)
LAMPS = [
    ((22, 52), "the road inland's foot"),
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
BOATS = [((38, 65), "@", "moored alongside the quay, off the market's beach end"),
         ((43, 61), "@", "moored off the quay's east end, clear of the causeway (T93c)"),
         ((11, 66), "e", "drawn up on the landing, below Netmender's door"),
         ((21, 66), "e", "drawn up on the landing's shingle, bow to the sea"),
         ((29, 65), "e", "drawn up by the quay's west end")]
# ---- people
PEOPLE = [
    ((33, 56), "S", "the start: the market, south of Odric's stall"),
    ((37, 52), "M", "Odric the Pedlar, at the near end of his stall"),
    ((21, 50), "Q", "Warden Hale, at the road inland's foot"),
    ((26, 62), "q", "Tolvar, by the beach, 4+ tiles from Hale and Odric"),
    ((28, 58), "v", "the market"), ((35, 60), "v", "the quay"), ((20, 65), "v", "the landing"),
    ((44, 54), "v", "the coast road east"), ((11, 52), "v", "the lane to the west gate"),
]
# ---- people of today's map moved out of the way (from, to, why)
MOVED = [((37, 42), (39, 42), "the farmer, a step aside from the farmhouse gate")]
# ---- the rampart (T64c's timber palisade) round the new core; the north gate where it was
WALL = [((6, 43), (6, 63)), ((6, 43), (58, 43)), ((58, 43), (58, 59))]
GATES = [((18, 43), (20, 43), "north gate (T64's road)"), ((6, 51), (6, 53), "west gate"),
         ((58, 52), (58, 54), "east gate (the coast road east)"),
         ((37, 43), (37, 43), "farmhouse gate: the lane between the warehouse and the smithy, to the farmhouse door")]

# ---- T93c: the headland and the lighthouse. A raised rocky point south of Saltcooper's closes the harbour mouth on its
# east side: its shore faces (tools/render_rocks.py) stand in the sea toward the camera, the cove east of it and the
# harbour mouth below. The causeway of set stones runs from the quay's east end straight down the screen along the
# basin's east side (u -13..-11, the strip and the beach on its right), then along the foot of the
# point's faces (y 72-73, a row of water between) to the stair, which climbs onto the ledge round the lighthouse.
# The point's back joins the land behind it (a headland, not an islet: an islet's back would meet the water at the
# top's own level on screen, with no face).
POINT = ((62, 70), ["shore_end_l", "shore_steps", "shore_corner_out", "shore_run_y4", "shore_end_r"])   # 1st frame, chain
ROCK_ONE = [((71, 72), "shore_boulder_a", "where the point's tip meets the sea, past the causeway's end"),
            ((73, 66), "shore_boulder_b", "in the cove east of the point")]                          # frames
LEDGE = (62, 62, 66, 67)          # packed ground round the tower (x0, y0, x1, y1), the lighthouse's 3x3 inside it
ROCKS = {}                        # filled by stamp(): footprint top-left tile -> piece id (the map's "rocks" table)
KEEP_Z = []                       # the east shore's drowned marks under the point (gen_world.py keeps their spawn list)


def rock_feet():
    """rockfoot_<id> from data/props.gd: [w, d, mask, ox, oy]."""
    s = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "props.gd")).read()
    a = json.loads(re.search(r"const ANCHORS := (\{.*?\})\n", s, re.S).group(1))
    return {k.split("rockfoot_", 1)[1]: v for k, v in a.items() if "/rockfoot_" in k}


def causeway(x, y):
    return (-13 <= x - y <= -11 and x + y >= 96 and y <= 73) or (72 <= y <= 73 and 59 <= x <= 68)


def channel(x, y):           # the water in front of the point's faces and the cove east of it
    return (y == 71 and 61 <= x <= 71) or (72 <= x <= 74 and 62 <= y <= 71)


def point_top(x, y):
    return 60 <= x <= 71 and 61 <= y <= 70 and x - y >= -9


# ---- ground
SEA_Y = 68                                   # the sea from here down (x 5-58)
STRAND_Y = 64                                # the landing's beach and the shore


def basin(x, y):
    return y < SEA_Y and x + y >= 100 and x - y <= -14          # T93c: -10 before the causeway


def quay(x, y):
    return y < SEA_Y and 96 <= x + y <= 99 and x - y <= -13


def market(x, y):
    return 22 <= x and 52 <= y <= 63 and x + y <= 95 and x - y <= -12


def road_inland(x, y):
    return (18 <= x <= 20 and 44 <= y <= 47) or (48 <= y <= 53 and -29 <= x - y <= -26)


def coast_road_east(x, y):
    return 52 <= y <= 54 and 38 <= x <= 57


def lane(x, y):
    return (y == 52 and 7 <= x <= 21) or (13 <= x <= 14 and 53 <= y <= 63)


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


def stamp(T):
    """Lay the town over T (80 rows of lists, today's map). Returns (BLD, KIT): BLD the buildings as dicts (name,
    piece, box, door, step, interior), KIT {(x0, y0): piece} in the town's coordinates."""
    N = len(T)
    put = lambda x, y, c: T[y].__setitem__(x, c) if 0 <= x < N and 0 <= y < N else None
    for y in range(43, N):
        for x in range(5, 59):
            if y >= SEA_Y:
                put(x, y, "~")
            elif x >= 6:
                put(x, y, "_" if y >= STRAND_Y else ".")
    for y in range(43, SEA_Y):
        for x in range(6, 59):
            if basin(x, y):
                put(x, y, "~")
            elif quay(x, y) or market(x, y) or road_inland(x, y):
                put(x, y, ":")
            elif coast_road_east(x, y) or lane(x, y) or (21 <= x <= 26 and 44 <= y <= 50):
                put(x, y, ",")
    KEEP_Z.clear()
    for y in range(43, N):                  # T93c: the causeway, the channel and cove, the point and its ledge
        for x in range(5, N):
            if T[y][x] == "z" and (causeway(x, y) or channel(x, y) or point_top(x, y)):
                KEEP_Z.append((x, y))
            if causeway(x, y):
                put(x, y, ":")
            elif channel(x, y):
                put(x, y, "~")
            elif point_top(x, y):
                put(x, y, "," if LEDGE[0] <= x <= LEDGE[2] and LEDGE[1] <= y <= LEDGE[3] else ".")
    feet = rock_feet()
    ROCKS.clear()
    for pid, (fx, fy) in RR.chain(*POINT) + [(pid, f) for f, pid, _why in ROCK_ONE]:
        w, d, mask, ox, oy = feet[pid]
        ROCKS[(fx + ox, fy + oy)] = pid
        for k, c in enumerate(mask):        # the stair's treads: walkable ground under the flight
            if c == "s":
                put(fx + ox + k % w, fy + oy + k // w, ",")
    for (ax, ay), (bx, by) in WALL:
        for y in range(ay, by + 1):
            for x in range(ax, bx + 1):
                put(x, y, "W")
    for (ax, ay), (bx, by), _why in GATES:
        for y in range(ay, by + 1):
            for x in range(ax, bx + 1):
                put(x, y, "d")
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
        if T[ay][ax] in "GvuMQq" and T[by][bx] in ".,:_":
            T[by][bx], T[ay][ax] = T[ay][ax], "."
    for (x, y), c, _why in PEOPLE:
        assert T[y][x] in ".,:_", "%s on %s at %s" % (c, T[y][x], (x, y))
        put(x, y, c)
    return BLD, KIT


# ---- the camera check (a rough model of town_view.gd: a building hides what is up-screen of its footprint for its
# height; the routes must not stand behind one)
def routes():
    out = set()
    for y in range(43, SEA_Y):
        for x in range(6, 59):
            if quay(x, y) or market(x, y) or road_inland(x, y):
                out.add((x, y))
    for y in range(43, 80):
        for x in range(5, 80):
            if causeway(x, y):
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
    T = [["." for _ in range(80)] for _ in range(80)]
    BLD, KIT = stamp(T)
    print("    " + "".join(str(i // 10) for i in range(80)))
    print("    " + "".join(str(i % 10) for i in range(80)))
    R = routes()
    bad = sorted((round(hidden(x, y, BLD), 2), (x, y)) for x, y in R if T[y][x] in ":" and hidden(x, y, BLD) > 0.1)
    for y in range(40, 80):
        print("%3d " % y + "".join("#" if any(p == (x, y) for _s, p in bad) else T[y][x] for x in range(80)))
    print("route tiles:", len(R), "hidden > 10%:", len(bad), bad[:12])
