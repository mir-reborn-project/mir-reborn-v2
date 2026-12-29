#!/usr/bin/env python3
"""Builds the Saltmere overworld layout and writes data/world_saltmere.gd.

The map is composed from shapes (sea, roads, town, fields, forests) so it is
easy to rearrange. Either tweak this script and re-run it, or hand-edit the
rows in data/world_saltmere.gd directly (re-running overwrites that file).

    python3 tools/gen_world.py            # writes the map
    python3 tools/gen_world.py preview.png  # also writes a top-down preview

Map legend (also see the "saltmere" entry in data/maps.gd):
  ground   .  grass   ,  dirt road   :  cobblestone   _  sand
           =  tilled soil   +  wooden planks   ~  water (impassable)   ¤  mud under a wall (impassable)
  blocks   W  town wall   H  house   n  house block with a door   L  lighthouse
           h  hedge   ^  cliff   C  cliff with the cave mouth (+ next tile)
  props    T  tree   P  pine   b  bush   o  well   l  lamppost
           m  market stall (three in a row = one stall)
           k  barrel/crates/goods   y  haystack   c  scarecrow   Z  ship
           r  mossy rocks   j  tree stump
  people   G  sentry   v  townsfolk   u  farmer   M  merchant (click to trade)   Q  quest-giver   q  Tolvar the Gravedigger
  monsters f  fox   g  bramble fox   a  ashen fox   s  skeleton   z  the Drowned
  inn      I  The Tarred Gull (7 x 9, true size)   i  its door tile
  J K      inn portal step / return marker (south of the door)
  1 2 3    cottage portal steps (cottage_west, cottage_east, farmhouse)
  other    S  start   R  return point by the cave   D  cave portal
           d  gateway frame (walkable)
"""
import math
import os
import sys
import random

VALLEY_KIT, VALLEY_ROCKS = {}, {}     # T116: the mill (render_buildings.py --kit mill) and its weir (render_rocks.py weir), province tiles
MOUTHS = {}     # T107: the dungeons' mouths, render_rocks.py tall_cave (T107c: in a hill, the tall land set and crags): footprint top-left tile -> piece (written into ROCKS)

PASS_GAP = range(130, 133)                   # T129a: the columns cleared through the rockfall (y 0-2)
PROVINCE = "--province" in sys.argv       # T64: draw the 256x256 province on paper, change no data file
N = 80
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "world_saltmere.gd")
rnd = random.Random(1987)
G = [["." for _ in range(N)] for _ in range(N)]


def get(x, y):
    return G[y][x] if 0 <= x < N and 0 <= y < N else "^"


def put(x, y, c):
    if 0 <= x < N and 0 <= y < N:
        G[y][x] = c


def rect(x0, y0, x1, y1, c):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            put(x, y, c)


def ring(x0, y0, x1, y1, c, gaps=()):
    for x in range(x0, x1 + 1):
        for y in (y0, y1):
            if (x, y) not in gaps:
                put(x, y, c)
    for y in range(y0, y1 + 1):
        for x in (x0, x1):
            if (x, y) not in gaps:
                put(x, y, c)


def road(points, c=",", r=1.3, only_on=None):
    for (ax, ay), (bx, by) in zip(points, points[1:]):
        steps = int(max(abs(bx - ax), abs(by - ay)) * 3) + 1
        for i in range(steps + 1):
            t = i / steps
            px, py = ax + (bx - ax) * t, ay + (by - ay) * t
            for y in range(int(py - r - 1), int(py + r + 2)):
                for x in range(int(px - r - 1), int(px + r + 2)):
                    if (x - px) ** 2 + (y - py) ** 2 <= r * r:
                        if only_on is None or get(x, y) in only_on:
                            put(x, y, c)


def free_near(x, y, ok=".,:_="):
    for r in range(0, 5):
        for dy in range(-r, r + 1):
            for dx in range(-r, r + 1):
                if get(x + dx, y + dy) in ok:
                    return x + dx, y + dy
    return x, y


# ------------------------------------------------------------------ coast and borders
shore = {}
for x in range(N):
    shore[x] = 68 if 5 <= x <= 58 else 69 + round(1.6 * math.sin(x / 6.0) + rnd.random())
for x in range(N):
    for y in range(N):
        if y >= shore[x]:
            put(x, y, "~")
        elif y >= shore[x] - 3 and not (5 <= x <= 58):
            put(x, y, "_")
        elif x < 2 or y < 2 or x > N - 3:
            put(x, y, "^")

# ------------------------------------------------------------------ roads
road([(19, 43), (19, 32), (20, 25), (24, 20), (40, 19), (52, 21), (62, 17), (62, 9), (62, 3)])
road([(58, 55), (60, 52), (61, 44), (62, 33), (62, 18)])

# ------------------------------------------------------------------ farm (outside the north gate)
FIELDS = [(5, 26, 15, 33, "e"), (24, 26, 34, 33, "w"), (5, 36, 15, 41, "e"), (24, 36, 29, 41, "w")]
for x0, y0, x1, y1, side in FIELDS:
    rect(x0, y0, x1, y1, "=")
    gx = x1 + 1 if side == "e" else x0 - 1
    my = (y0 + y1) // 2
    ring(x0 - 1, y0 - 1, x1 + 1, y1 + 1, "h", gaps={(gx, my), (gx, my + 1)})
put(10, 29, "c")
put(29, 30, "c")
put(10, 38, "c")
rect(33, 36, 38, 41, "N")                       # the farmhouse: a cottage, 6 x 6, one tile clear of the wall
put(35, 41, "V")
for x, y in [(31, 40), (31, 37), (37, 34), (40, 34)]:
    put(x, y, "y")
# farm boundary hedge with guarded gaps
for x in range(2, 42):
    if get(x, 22) not in ",":
        put(x, 22, "h")
for y in range(22, 43):
    if get(41, y) not in "," and y not in (31, 32):
        put(41, y, "h")
for x, y in [(17, 30), (22, 38), (36, 41)]:
    put(*free_near(x, y, ".,"), "u")

# ------------------------------------------------------------------ town (walled, harbour to the south)
# T26: Saltmere at true size: fewer, larger buildings; the wall runs out to x 57.
rect(7, 44, 56, 67, ".")
ring(6, 43, 57, 70, "W")
rect(7, 68, 56, 70, "~")                       # walls stop at the water
for y in range(68, 71):
    put(6, y, "~")
    put(57, y, "~")
for x in range(18, 21):
    put(x, 43, "d")                           # north gate
for y in range(54, 57):
    put(57, y, "d")                           # east gate
rect(18, 44, 20, 67, ":")                     # main street
rect(7, 54, 56, 56, ":")                      # cross street
rect(31, 57, 32, 65, ",")                     # dirt lane to the boardwalk
rect(14, 57, 29, 65, ":")                     # plaza
rect(7, 66, 56, 67, "+")                      # boardwalk
for px in (12, 25, 44):
    rect(px, 68, px + 1, 76, "+")             # piers
# body char, door char, x0, y0, x1, y1, door tile (None: open-fronted smithy); the inn is placed at the end
BUILDINGS = [
    ("X", "x", 8, 45, 14, 52, (11, 52)),      # north row: townhouse, smithy, (inn), warehouse
    ("O", None, 22, 46, 28, 52, None),
    ("B", "w", 45, 45, 54, 52, (49, 52)),
    ("N", "V", 8, 58, 13, 64, (10, 64)),      # south row: cottage, townhouse, cottage, warehouse
    ("X", "x", 34, 58, 40, 65, (37, 65)),     # both townhouses become L-shaped further down (T89)
    ("N", "V", 43, 58, 48, 64, (45, 64)),
    ("B", "w", 51, 57, 55, 64, (53, 64)),
]
for body, dch, x0, y0, x1, y1, door in BUILDINGS:
    rect(x0, y0, x1, y1, body)
    if door:
        put(*door, dch)
put(19, 61, "o")
put(19, 63, "S")
# market stalls, three tiles each: two along the plaza's north side, one on the south, one on the west
for x0, y0, dx, dy in [(15, 58, 1, 0), (21, 58, 1, 0), (22, 63, 1, 0), (15, 61, 0, 1)]:
    for i in range(3):
        put(x0 + i * dx, y0 + i * dy, "m")
put(18, 58, "M")                              # the merchant, at the near end of the north-west stall
put(*free_near(26, 60, ":"), "Q")                # Warden Hale, the quest-giver, in the plaza
put(*free_near(27, 64, ":"), "q")                # Tolvar the Gravedigger (4+ tiles from Hale and Odric)
for x, y in [(17, 47), (21, 47), (17, 52), (21, 52), (15, 53), (31, 53), (33, 53), (44, 53), (10, 57), (30, 57), (38, 57),
             (46, 57), (17, 60), (22, 60), (17, 64), (21, 64)]:
    put(x, y, "l")
for x, y in [(14, 58), (24, 58), (21, 63), (25, 63), (21, 50), (29, 51), (44, 50), (55, 48), (47, 53), (52, 53),
             (50, 60), (56, 60), (51, 65), (9, 66), (30, 66), (46, 66), (24, 65), (15, 65)]:
    if get(x, y) in ".:+":
        put(x, y, "k")
for x, y in [(16, 55), (40, 55), (22, 62), (10, 56), (46, 56), (28, 66), (36, 55)]:
    put(*free_near(x, y, ".:+"), "v")
put(9, 73, "Z")
put(30, 74, "Z")
put(50, 73, "Z")

# sentries: town gates (2 tiles outside), farm edge
for x, y in [(17, 41), (21, 41), (59, 53), (59, 57), (17, 23), (23, 23), (42, 30), (42, 33)]:
    put(*free_near(x, y, "."), "G")

# ------------------------------------------------------------------ cave in the north cliffs
put(61, 1, "C")
put(62, 1, "^")
rect(60, 2, 63, 3, ",")
put(61, 2, "D")
put(62, 5, "R")

# ------------------------------------------------------------------ wilds: forests, rocks, scatter
FORESTS = [(54, 34, 11), (31, 9, 9), (70, 58, 9), (9, 11, 7), (71, 14, 7)]
in_safe = lambda x, y: x <= 58 and y >= 22        # farm + town
wild_ok = lambda x, y: get(x, y) == "." and not in_safe(x, y)
near_road = lambda x, y: any(get(x + dx, y + dy) in ",:" for dx in (-1, 0, 1) for dy in (-1, 0, 1))
for y in range(N):
    for x in range(N):
        if not wild_ok(x, y) or near_road(x, y):
            continue
        dens = 0.02
        forest = False
        for fx, fy, r in FORESTS:
            d = math.hypot(x - fx, y - fy)
            if d < r:
                dens = max(dens, 0.42 * (1 - d / r) + 0.12)
                forest = True
        roll = rnd.random()
        if roll < dens:
            put(x, y, "P" if forest and rnd.random() < 0.5 else "T")
        elif roll < dens + 0.02:
            put(x, y, "b")
for _ in range(7):
    x, y = rnd.randrange(44, 76), rnd.randrange(4, 64)
    if all(wild_ok(x + dx, y + dy) for dx in (0, 1) for dy in (0, 1)):
        rect(x, y, x + 1, y + 1, "^")
# a few trees inside the farm and town for life
for x, y in [(3, 24), (3, 30), (3, 38), (38, 25), (39, 42), (23, 42), (15, 42)]:
    if get(x, y) == ".":
        put(x, y, "T")

# ------------------------------------------------------------------ monsters
sentries = [(x, y) for y in range(N) for x in range(N) if get(x, y) == "G"]
spawned = []


def place(c, n, test):
    tries = 0
    while n > 0 and tries < 5000:
        tries += 1
        x, y = rnd.randrange(2, N - 2), rnd.randrange(2, N - 2)
        if get(x, y) != "." or in_safe(x, y) or not test(x, y):
            continue
        if any(max(abs(x - sx), abs(y - sy)) < 9 for sx, sy in sentries):
            continue
        if any(max(abs(x - sx), abs(y - sy)) < 3 for sx, sy in spawned):
            continue
        put(x, y, c)
        spawned.append((x, y))
        n -= 1


in_forest = lambda x, y: any(math.hypot(x - fx, y - fy) < r for fx, fy, r in FORESTS)
near_cave = lambda x, y: math.hypot(x - 62, y - 5) < 12
place("a", 5, near_cave)
place("g", 10, lambda x, y: in_forest(x, y) and not near_cave(x, y))
place("f", 16, lambda x, y: not in_forest(x, y) and not near_cave(x, y))
# added after the others so the earlier placements stay where they were
place("s", 6, lambda x, y: math.hypot(x - 14, y - 10) < 12)        # north-west woods
place("z", 6, lambda x, y: x >= 60 and y >= 56 and not (57 <= x <= 65 and 60 <= y <= 68))   # the eastern shore

# ------------------------------------------------------------------ lighthouse on the shore east of town
pass                                           # moved to the beach east of the wall (end of file)

# ------------------------------------------------------------------ rocks and stumps in the wilds
# Own random sequence, placed last, so everything above stays where it was.
rnd2 = random.Random(2026)
for _ in range(3000):
    x, y = rnd2.randrange(2, N - 2), rnd2.randrange(2, N - 2)
    if not wild_ok(x, y) or near_road(x, y):
        continue
    if any(get(x + dx, y + dy) in "fgasz" for dx in (-1, 0, 1) for dy in (-1, 0, 1)):
        continue   # keep spawn points clear
    forest = in_forest(x, y)
    roll = rnd2.random()
    if roll < (0.10 if forest else 0.05):
        put(x, y, "j" if forest and rnd2.random() < 0.6 else "r")

# ------------------------------------------------------------------ thin the trees
# Trees are life-size now (6-8 m, crowns several tiles wide): keep only trees at
# least TREE_GAP tiles apart, so the forests are glades with light between the
# crowns rather than one roof. Done last, with its own random sequence, so
# everything placed above (monsters included) stays exactly where it was. Most
# of the removed trees leave bare ground; some leave a bush, a stump or a rock.
TREE_GAP = 4.0
rnd3 = random.Random(77)
trees = [(x, y) for y in range(N) for x in range(N) if get(x, y) in "TP"]
rnd3.shuffle(trees)
kept = []
for x, y in trees:
    if all(math.hypot(x - kx, y - ky) >= TREE_GAP for kx, ky in kept):
        kept.append((x, y))
        continue
    roll = rnd3.random()
    put(x, y, "b" if roll < 0.12 else "j" if roll < 0.17 else "r" if roll < 0.2 else ".")

# ------------------------------------------------------------------ second cave (far north-west)
# Added after everything else (and cleared by hand) so earlier placements stay put.
rect(3, 2, 7, 6, ",")
put(5, 1, "C")
put(6, 1, "^")
put(5, 2, "F")
put(5, 5, "E")

# ------------------------------------------------------------------ the inn (true-size pilot, T22)
# The Tarred Gull: 7 x 9 tiles, just outside the east gate, north of the east road. The door
# ('i') is in the middle of the south (camera-facing) face, with a short dirt path down to the road.
# Only trees, bushes and clutter were cleared; the sentry at (34, 53) stands two tiles away now.
INN = (35, 44, 41, 52)
for y in range(INN[1] - 2, INN[3] + 2):
    for x in range(INN[0] - 2, INN[2] + 3):
        if get(x, y) in "TPbjrk":
            put(x, y, ".")
rect(*INN, "I")
put(38, 52, "i")
put(38, 53, "J")   # portal into the inn (T23): the step in front of the door
put(38, 54, "K")   # where the hero comes out again

# ------------------------------------------------------------------ lighthouse on the beach east of the wall (T26)
for y in range(61, 68):
    for x in range(58, 65):
        if get(x, y) in "TPbjrk":
            put(x, y, ".")
rect(60, 63, 62, 65, "L")

# ------------------------------------------------------------------ cottage doors (T27)
# The step one tile south of each cottage door is a portal into its interior (data/interiors.gd).
# The farmer who stood on the farmhouse step moves two tiles east.
if get(35, 42) == "u":
    put(35, 42, ".")
    put(37, 42, "u")
put(10, 65, "1")   # cottage_west
put(45, 65, "2")   # cottage_east
put(35, 42, "3")   # farmhouse

# ------------------------------------------------------------------ townhouse and warehouse doors (T28)
put(11, 53, "4")   # townhouse_north
put(37, 66, "5")   # townhouse_south
put(49, 53, "6")   # warehouse_north
put(53, 65, "7")   # warehouse_south

# ------------------------------------------------------------------ farmhouse gate (T30)
# The town wall stood between the farmhouse step (35, 42) and the town; a one-tile gate lets the
# hero reach it. Not (35, 43): (35, 44) is the inn corner.
put(34, 43, "d")

# T58: no invaders in the north-east wood (x 64-78, y 4-21): its two brambles become grass and
# two are placed again elsewhere. Last, so nothing earlier moves.
for bx, by in [(76, 16), (73, 18)]:
    if get(bx, by) == "g":
        put(bx, by, ".")
place("g", 2, lambda x, y: not (64 <= x <= 78 and 4 <= y <= 21) and in_forest(x, y) and not near_cave(x, y))

# ------------------------------------------------------------------ ragged borders (T82b)
# Ground characters only, inside the slice (the plaza, the main street, the wilds outside the north
# gate), with their own random sequence after every placement above. Blocks, buildings, props, NPCs
# and portals are never touched: only cells holding '.', ',' or ':' change.
rnd4 = random.Random(1212)
RX0, RX1, RY0, RY1 = 7, 30, 33, 67
in_slice = lambda x, y: RX0 <= x <= RX1 and RY0 <= y <= RY1
GR = ".,:"
N4 = [(1, 0), (-1, 0), (0, 1), (0, -1)]
snap = [row[:] for row in G]
# frayed cobble edges: a quarter of the border cobbles drop out, and tongues reach in
for y in range(RY0, RY1 + 1):
    for x in range(RX0, RX1 + 1):
        c = snap[y][x]
        if c == ":":
            soft = [snap[y + dy][x + dx] for dx, dy in N4 if snap[y + dy][x + dx] in ".,"]
            if soft and rnd4.random() < 0.25:
                put(x, y, rnd4.choice(soft))
        elif c in ".,":
            for dx, dy in N4:
                if snap[y + dy][x + dx] == ":" and rnd4.random() < 0.12:
                    for i in range(1, rnd4.randint(1, 3) + 1):
                        tx, ty = x + dx * i, y + dy * i
                        if in_slice(tx, ty) and get(tx, ty) == ":":
                            put(tx, ty, c)
                        else:
                            break
                    break
# a worn dirt apron, one tile and ragged, round each house and stall
for y in range(RY0, RY1 + 1):
    for x in range(RX0, RX1 + 1):
        if snap[y][x] in "XOBNHIm":
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    tx, ty = x + dx, y + dy
                    if in_slice(tx, ty) and get(tx, ty) in ".:" and rnd4.random() < 0.7:
                        put(tx, ty, ",")
# dirt paths worn across the greens: each door to the nearest cobbled street, one tile wide, wandering
streets = [(x, y) for y in range(RY0, RY1 + 1) for x in range(RX0, RX1 + 1) if snap[y][x] == ":"]
for y in range(RY0, RY1 + 1):
    for x in range(RX0, RX1 + 1):
        if snap[y][x] in "xVwi" and in_slice(x, y):
            px, py = x, y + 1
            for _ in range(30):
                tx, ty = min(streets, key=lambda t: abs(t[0] - px) + abs(t[1] - py))
                if get(px, py) == ":" or abs(tx - px) + abs(ty - py) <= 1:
                    break
                dx, dy = (tx > px) - (tx < px), (ty > py) - (ty < py)
                if dx and dy:
                    dx, dy = (dx, 0) if rnd4.random() < 0.5 else (0, dy)
                if rnd4.random() < 0.2:                    # wander
                    dx, dy = (0, rnd4.choice((-1, 1))) if dx else (rnd4.choice((-1, 1)), 0)
                nx, ny = px + dx, py + dy
                if not in_slice(nx, ny) or get(nx, ny) not in GR:
                    continue
                px, py = nx, ny
                if get(px, py) == ".":
                    put(px, py, ",")


# ------------------------------------------------------------------ the townhouses L-shaped (T89)
# Chandler's (8, 45) and Ropewalker's (34, 58): the main range across the back (7 x 4) and a cross wing at the front
# left (4 x 4), its gable end to the street with the door in its middle, one tile left of where it was (the step
# portal with it); the notch at the front right (3 x 4) is open ground, the dirt apron. Done here, after the
# others, so what was placed round the houses before (the aprons, the ragged borders) stays where it was.
for x0, y0, portal in ((8, 45, "4"), (34, 58, "5")):
    rect(x0 + 4, y0 + 4, x0 + 6, y0 + 7, ",")
    put(x0 + 3, y0 + 7, "X")
    put(x0 + 2, y0 + 7, "x")
    put(x0 + 3, y0 + 8, get(x0 + 2, y0 + 8))
    put(x0 + 2, y0 + 8, portal)

# ------------------------------------------------------------------ walking checks (the things round the houses
# are tools/town.py's since T92)
PASS = set(".,:_=+123456789JDFRfgasz") | set("GvuMQqS09;")
SOLID_NEAR = set("XxNVOIiBwHnLh^TPbolkyZcrjmAUptY~C|")      # T98: '|' under the rampart's pieces (no 'W' left)


EXTRA_PASS = ""                  # T64c: "d" too, so the houses outside the new rampart are reached through its gates


def passable(x, y):
    return 0 <= x < N and 0 <= y < N and (get(x, y) in PASS or get(x, y) in EXTRA_PASS)


def reach(start):
    seen, todo = {start}, [start]
    while todo:
        x, y = todo.pop()
        for dx, dy in N4:
            q = (x + dx, y + dy)
            if q not in seen and passable(*q):
                seen.add(q)
                todo.append(q)
    return seen


# ------------------------------------------------------------------ output: at the end of the file (T92: the town
# is laid out again from tools/town.py below before the rows are written)
GAME = True              # T115: --province runs it all too (the picture is drawn from the game's rows) and writes no data
WRITE = not PROVINCE
rows = ["".join(r) for r in G]


# ================================================================== T64: the province on paper
#   python3 tools/gen_world.py --province tools/mockups/province.png
# 256x256, the town above pasted at TOWN on the south coast, the new land from random.Random(2026).
# The picture (--province) pastes the old 80x80 town; the default run (T65) builds the same land and pastes T64c's town
# instead, then writes data/world_saltmere.gd (see the end of this file).
if PROVINCE or GAME:
    import heapq
    PN, TOWN = 256, (88, 176)
    pr = random.Random(2026)
    GD = [["." for _ in range(PN)] for _ in range(PN)]      # ground
    OB = [[""] * PN for _ in range(PN)]                      # object / block ("" none)
    NEWSOLID = {"oak", "burnt", "fpine", "barrow", "stone", "pool", "shrine", "rockfall", "landmark"}
    ground_of = lambda x, y: GD[y][x] if 0 <= x < PN and 0 <= y < PN else "~"
    inb = lambda x, y: 0 <= x < PN and 0 <= y < PN
    in_town = lambda x, y: TOWN[0] <= x < TOWN[0] + N and TOWN[1] <= y < TOWN[1] + N

    def sg(x, y, g=None, o=None):
        if inb(x, y):
            if g is not None:
                GD[y][x] = g
            if o is not None:
                OB[y][x] = o

    def nz(x, y, s=0.0):
        return (math.sin(x / 8.3 + s) + math.sin(y / 6.7 + 2 * s) + math.sin((x + y) / 11.7 + 3 * s)
                + math.sin((x - y) / 9.1 - s))

    def disc(cx, cy, r, g=None, o=None, only=None):
        for y in range(int(cy - r - 1), int(cy + r + 2)):
            for x in range(int(cx - r - 1), int(cx + r + 2)):
                if (x - cx) ** 2 + (y - cy) ** 2 <= r * r and inb(x, y) and (only is None or only(x, y)):
                    sg(x, y, g, o)

    def line(pts, fn):
        for (ax, ay), (bx, by) in zip(pts, pts[1:]):
            n = int(max(abs(bx - ax), abs(by - ay)) * 2) + 1
            for i in range(n + 1):
                fn(ax + (bx - ax) * i / n, ay + (by - ay) * i / n)

    # ---- T166: the land is tools/province_base.py's base (owner, 2026-12-21: "Lets work out a good base to put all of
    # our set pieces on rather than retrofit upgrades into a grid like map"): relief first, the water down it from real
    # sources, the countries by the land, the sites by hand (PB.SITES, each with its reason). Its G is the game's ground
    # characters already, its O T64's object names, its H the heights written below. T64's bands went with it: SHORE's
    # beach strip, RY's river, SCARP, the ridge and its passes, the Cold Wall, T115's FLOOR and its band of crags, the
    # old LM, ROADS and scatters. The town (tools/town.py) is stamped first, so the base sees its sea and its gates.
    import numpy as np
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import province_base as PB
    import town as TOWN_LIST
    T = [row[:] for row in G] + [["~"] * N for _ in range(TOWN_LIST.SOUTH)]   # T100: the sea the province grew south
    BLD, KIT = TOWN_LIST.stamp(T)
    BASE = PB.build(["".join(r) for r in T])
    BG, BO, BH = BASE["G"], BASE["O"], BASE["H"]
    SHORE = lambda x: int(PB.shore(x))
    for y in range(PN):
        for x in range(PN):
            g = BG[y, x]
            if g == "^":
                sg(x, y, "$", "^")                           # a face: a crag block on scree
            elif g != "T":                                   # (the town's stamp is pasted below)
                sg(x, y, g, BO[y, x] or "")
    for (bx, by) in zip(*np.nonzero(BO == "barrow")[::-1]):  # barrows and shrines are 2x2 structures
        for a in (0, 1):
            for b in (0, 1):
                if GD[by + b][bx + a] not in "~#,^" and OB[by + b][bx + a] in ("", "barrow"):
                    sg(bx + a, by + b, None, "barrow")
    for (sx_, sy_) in PB.SHRINES:
        disc(sx_, sy_, 2, None, "", only=lambda a, b: GD[b][a] != "~")
        for a in (0, 1):
            for b in (0, 1):
                if GD[sy_ + b][sx_ + a] not in "~#":
                    sg(sx_ + a, sy_ + b, None, "shrine")
    for x in range(128, 135):                                # the rockfall across the pass's saddle, north of its site
        for y in (0, 1):
            if GD[y][x] not in "~" and OB[y][x] != "^":
                sg(x, y, None, "rockfall")
    # ---- T115/T116 at the base's site: the mill on the Millburn below its fall through the Ember scarp (PB.MILL_R,
    # PB.MILL_HY: the fall's foot, the weir). The burn runs three wide past the weir; the race leaves it above the weir and
    # runs down the mill's east side under the wheel, back into the burn at a pool under the weir; the yard faces the mill
    # lane (PB's ROADS), which comes up the Millburn's combe from the gibbet's crossroads.
    HX, HY = PB.MILL_R, PB.MILL_HY
    for y in range(HY - 2, HY + 5):                          # (T172: from the lower fall's foot, the mill pond, to past the weir)
        for x in (HX - 1, HX, HX + 1):
            sg(x, y, "~", "")
    disc(HX + 0.5, HY + 9.5, 2.3, "~", "", only=lambda x, y: x >= HX - 1)   # the pool under the weir and the race
    MILL = (HX - 12, HY + 2, HX - 5, HY + 9)                 # the mill's site (x0, y0, x1, y1): T116's mill on it
    YARD = (HX - 14, HY + 11, HX - 2, HY + 16)               # its yard, open, the lane into it
    MILLC = (HX - 8, HY + 12)                                # the walks' end: the yard, before the mill's door
    for y in range(HY + 3, HY + 11):                         # the mill race: T180: what the wheel lets go runs off down it; its water
        sg(HX - 4, y, "~", ""); sg(HX - 3, y, "~", "")       # comes by the launder, over the bank that parts it from the pond
    sg(HX - 2, HY + 10, "~", "")
    for y in range(MILL[1], YARD[3] + 1):                    # the site and its yard: packed earth, nothing standing
        for x in range(YARD[0], YARD[2] + 1):
            if GD[y][x] not in "~#" and not (x >= HX - 4 and HY + 2 <= y <= HY + 10):
                sg(x, y, "," if y >= YARD[1] else ".", "")
    for y in range(YARD[3] + 1, YARD[3] + 4):                # the lane's end joins the yard
        for x in range(YARD[0] + 2, YARD[0] + 7):
            if GD[y][x] not in "~#":
                sg(x, y, ",", "")
    # ---- the mouths and the landmarks on their sites (PB.SITES)
    WARR, HOLL = PB.SITE["warrens"], PB.SITE["hollow"]
    GATE = (TOWN[0] + 19, TOWN[1] + 42)
    LMN = {"tower": "Ruined watchtower", "lone_oak": "The Lone Oak", "grey": "Wreck of the Grey Margaret",
           "cairn": "Cairn on the Downs", "gibbet": "Gibbet at the crossroads", "stones": "Ring of standing stones",
           "burntmill": "The burnt mill", "shrine": "Great seal shrine", "pass": "Rockfall pass", "ford": "Ford stone",
           "fisher": "Fisher's cairn", "last": "Last light (east wreck)"}
    LM = []
    for k, (x, y), _n, _why in PB.SITES:
        if k not in LMN:
            continue
        dry = lambda u, v: GD[v][u] not in "~#,_" and OB[v][u] != "^" and all(
            GD[v + b][u + a] not in "~#" and OB[v + b][u + a] != "^" for a in (-1, 0, 1) for b in (-1, 0, 1))
        if k not in ("grey", "last") and not dry(x, y):    # (the ford stone and the gibbet stand beside the way, on a pad)
            x, y = min(((u, v) for u in range(x - 5, x + 6) for v in range(y - 5, y + 6) if dry(u, v)),
                       key=lambda q: (q[0] - x) ** 2 + (q[1] - y) ** 2)
        LM.append((LMN[k], x, y))
    for _, x, y in LM:
        disc(x, y, 1.2, None, "", only=lambda a, b: GD[b][a] not in "~" and OB[b][a] != "^")
        if GD[y][x] not in "~":
            sg(x, y, None, "landmark")
    for (x, y) in (WARR, HOLL):                              # keep both mouths clear
        disc(x, y, 2.5, None, "", only=lambda a, b: GD[b][a] != "~")
        sg(x, y, None, "mouth")
    print("T166: the base's checks", BASE["checks"])



# T92: the town is tools/town.py's hand-written list (T64b's six layers went); T166 stamps it before the land (above)


if GAME:
    import re as _re
    try:
        before = _re.findall(r'^\t"([^"]*)",$', open(OUT).read(), _re.M)
    except OSError:
        before = []
    if len(before) == N:
        print("today's map rebuilt unchanged before the town is laid again:", before == rows)
    for y in range(N):
        G[y] = T[y][:]
    EXTRA_PASS = "d"
    # checks on the rows written: from the start, every portal step and the tile its interior leaves you on, the
    # north gate and the cave
    got = reach(next((x, y) for y in range(N) for x in range(N) if get(x, y) == "S"))
    fails = []
    for c in "124567J3D":
        at = [(x, y) for y in range(N) for x in range(N) if get(x, y) == c]
        if len(at) != 1 or at[0] not in got:
            fails.append("portal %s %s" % (c, at))
        elif c in "124567" and (at[0][0], at[0][1] + 1) not in got:
            fails.append("the tile below step %s %s" % (c, at[0]))
    if (23, 22) not in got:                  # T98: the north gate on the farm's north side
        fails.append("north gate")
    if any("W" in "".join(r) for r in G):     # T98: "No blocks whatsoever": the rampart is all rendered pieces
        fails.append("a 'W' block left")
    if any("h" in "".join(r) for r in G):     # T105: the hedges are rendered pieces too
        fails.append("an 'h' block left")
    print("game checks:", "all good" if not fails else fails)
    for b in BLD:
        if b["interior"]:
            x0, y0, x1, y1 = b["box"]
            print('  interior %s: "x0": %d, "y0": %d, "x1": %d, "y1": %d, door %s, step %s' % (
                b["interior"], x0, y0, x1, y1, b["door"], (b["door"][0], b["door"][1] + 1)))
    print("  buildings:", [(b["name"], b["piece"], b["box"]) for b in BLD])
    assert not fails
    # ================================================================ T65: the province in the game
    # The land is T64's (above, same random sequences): ground by name -> today's ground chars, objects -> today's props.
    # Then T64c's town is pasted at TOWN, the old mouths go (D F E R C), the new mouths are cut into the crags at WARR
    # and HOLL, and monsters are scattered by country from their own Random(2065).
    GCH = {".": ".", ",": ",", ":": ":", "_": "_", "=": "=", "+": "+", "~": "~", "#": "+", "f": "_",
           "meadow": ".", "heath": "%", "moor": "-", "frost": "_", "marsh": "&",    # T67: heath, mud, frost grass
           "-": "-", "%": "%", "$": "$", "&": "&"}                                   # T166: the base's own characters
    OCH = {"^": "^", "oak": "T", "burnt": "{", "fpine": "P", "barrow": "z", "stone": "?", "shrine": "f",
           "rockfall": "r", "landmark": "r", "earth": "a", "gorse": "b"}       # T166: gorse where the heath meets meadow
    base = [[GCH.get(GD[y][x], ".") for x in range(PN)] for y in range(PN)]
    big = [r[:] for r in base]
    for y in range(PN):
        for x in range(PN):
            o = OB[y][x]
            if o == "pool":
                base[y][x] = big[y][x] = "~"
            elif o in OCH:
                big[y][x] = OCH[o]
    for n, x, y in LM:
        if big[y][x] == "r":
            big[y][x] = "Z" if n.startswith(("Wreck", "Last light")) else ("T" if n == "The Lone Oak" else "r")
        if n == "Ruined watchtower":     # T67: a 2x2 tower on the nearest open ground (its map point is in the crags)
            spots = sorted(((u, v) for u in range(x - 14, x + 15) for v in range(y - 14, y + 15)
                            if all(big[v + b][u + a] in ".%-" for a in (-1, 0, 1, 2) for b in (-1, 0, 1, 2))),
                           key=lambda q: (q[0] - x) ** 2 + (q[1] - y) ** 2)
            if spots:
                for a in (0, 1):
                    for b in (0, 1):
                        big[spots[0][1] + b][spots[0][0] + a] = ">"
                print("watchtower at", spots[0])
        elif "airn" in n and big[y][x] == "r":
            big[y][x] = "<"
    # the trees are life-size: no two nearer than TREE_GAP (the woods were drawn at 0.3 a tile)
    kept = set()
    for y in range(PN):
        for x in range(PN):
            if big[y][x] in "TP":
                if any((x + a, y + b) in kept for a in range(-3, 4) for b in range(-3, 4) if a * a + b * b < TREE_GAP ** 2):
                    big[y][x] = base[y][x]
                else:
                    kept.add((x, y))
    kept = set()                                  # the burnt copses' stumps and the gorse: 3 tiles apart at least (T166:
    for y in range(PN):                           # each on its own flat pad, T161)
        for x in range(PN):
            if big[y][x] in "{b" and not in_town(x, y):
                if any((x + a, y + b) in kept for a in (-2, -1, 0, 1, 2) for b in (-2, -1, 0)):
                    big[y][x] = base[y][x]
                else:
                    kept.add((x, y))
    # T67: scree under the crags' feet, burnt earth round the burnt copses, bare trees on the barrow moor
    r67 = random.Random(2067)
    for y in range(2, PN - 2):
        for x in range(2, PN - 2):
            b = big[y][x]
            if base[y][x] in "%-" and b in "%-.":
                if any(big[y + v][x + u] == "^" for u in range(-2, 3) for v in range(-2, 3)) and nz(x, y, 5) > -0.2:
                    big[y][x] = base[y][x] = "$"
                elif any(big[y + v][x + u] == "{" for u in range(-2, 3) for v in range(-2, 3)) and base[y][x] == "%":
                    big[y][x] = base[y][x] = "*"
            if base[y][x] in "-_" and b == base[y][x] and r67.random() < 0.012 and not any(
                    big[y + v][x + u] in "!P" for u in range(-3, 4) for v in range(-3, 4)):
                big[y][x] = "!"
    # T129a: the rockfall is cleared to a cart-wide gap, the valley road running on through it to the map's edge (v0.2's
    # next zone). Laid here, after T67's scatter, so that scatter's random sequence (and every bare tree) stays as it was.
    for y in range(3):
        for x in PASS_GAP:
            base[y][x] = big[y][x] = ","
    for x in (PASS_GAP[0] - 1, PASS_GAP[-1] + 1):            # a fallen stone each side at its mouth (the Surveyor, draft 1:
        big[2][x] = "r"                                      # "stones flank both sides of a clear strip of road")
    # the two mouths: a rock face with the cave in it, dirt in front, the return point three tiles south. T107: the face
    # is render_rocks.py's tall_cave (8 tiles, the opening over its frame tile 4, one row up from the portal).
    # T107c (owner: "The cave door itself looks great but the piece is out in the open and looks unnatural"): the cave
    # is a door in a long tall face, HILL chained by render_rocks.chain with the tall land set either side and turning
    # north at its east end (the Hollow Deep's, by the map's west edge, has no run west of the cave). The land behind the
    # face (up-screen) is the hill's top: the map's own ground (heath, frost grass), not walkable (`'`/`}`, the map's
    # "impassable_ground"), no tree or prop on it and no crag block within HILL_CLEAR rows of the face (it would stand on
    # the turf); crags (render_rocks.py CRAGS, by the cave's frame: HILL_CRAGS) stand past both free ends, and the
    # Warrens' top, out in the heath, gets the province's crag blocks along its open back (the Hollow Deep's runs into
    # the crags of the map's north edge). The road to the burnt mill, which ran up the hill, goes round its east face.
    feet = TOWN_LIST.rock_feet()
    RRm = TOWN_LIST.RR
    HILL_CLEAR = 5
    for (wx, wy), mouth, back, top, west, crags in (
            (WARR, "D", "R", "'", 1, [("crag_d", (-11, -3)), ("crag_c", (10, -10)), ("crag_b", (-9, -7))]),
            (HOLL, "F", "E", "}", 1, [("crag_c", (-10, -3)), ("crag_d", (12, -11))])):
        ids = ["tall_end_l"] + ["tall_run_x4"] * west + ["tall_cave", "tall_run_x4", "tall_corner_out", "tall_run_y4", "tall_end_r"]
        rel = RRm.chain((0, 0), ids)
        cx, cy = rel[ids.index("tall_cave")][1]
        fx0, fy0 = wx - 4, wy - 1                     # the cave's frame
        hill = [(pid, (fx - cx + fx0, fy - cy + fy0)) for pid, (fx, fy) in rel]
        x0, x1, y0, y1 = hill[0][1][0], hill[-2][1][0], hill[-1][1][1], fy0
        for y in range(max(0, y0 - 1), y1 + 1):      # the top
            for x in range(max(0, x0), x1 + 1):
                if not (big[y][x] == "^" and y < y1 - HILL_CLEAR):
                    big[y][x] = top
        for y in range(y1 + 1, y1 + 4):              # nothing standing before the faces
            for x in range(max(0, x0 - 1), x1 + 3):
                if big[y][x] in "^TPrjZ{!bc?<":
                    big[y][x] = base[y][x] if base[y][x] not in "^" else "-"
        for y in range(max(0, y0 - 1), y1 + 1):
            for x in range(x1 + 1, x1 + 3):
                if big[y][x] in "^TPrjZ{!bc?<":
                    big[y][x] = base[y][x] if base[y][x] not in "^" else "-"
        if False:                                    # (T166: the mill road went south; the heath rises behind the hill)
            for y in range(y0 - 4, y0 - 1):
                for x in range(x0 - 2, x1 - 3):
                    big[y][x] = "^"
            way, new = [(wx + 1, wy + 2), (x1 + 3, wy + 2), (x1 + 3, y0 - 6), (wx + 7, y0 - 14)], set()
            for (ax, ay), (bx, by) in zip(way, way[1:]):
                for k in range(max(abs(bx - ax), abs(by - ay)) + 1):
                    t = k / max(1, max(abs(bx - ax), abs(by - ay)))
                    px, py = round(ax + (bx - ax) * t), round(ay + (by - ay) * t)
                    for qx, qy in ((px, py), (px + 1, py), (px, py + 1)):
                        if big[qy][qx] not in "^" + top:
                            big[qy][qx] = ","
                            new.add((qx, qy))
            for y in range(y0 - 12, y0 - 4):         # the old road's end, cut off by the crags, goes back to heath
                for x in range(x0, x1 + 1):
                    if big[y][x] == "," and (x, y) not in new:
                        big[y][x] = "%"
        lay = hill + [(cid, (fx0 + dx, fy0 + dy)) for cid, (dx, dy) in crags]
        for pid, (fx, fy) in lay:
            w, d, mask, ox, oy = feet[pid]
            for k, c in enumerate(mask):
                x, y = fx + ox + k % w, fy + oy + k // w
                if c != "." and 0 <= x < PN and 0 <= y < PN and big[y][x] not in ",DFRE" + top:
                    big[y][x] = base[y][x] if base[y][x] not in "^" else "-"
            assert fx + ox >= 0 and fy + oy >= 0, ("a hill piece off the map", pid, fx + ox, fy + oy)
            MOUTHS[(fx + ox, fy + oy)] = pid
        for dy in range(0, 4):
            for dx in range(-1, 2):
                big[wy + dy][wx + dx] = ","
        big[wy][wx], big[wy + 3][wx] = mouth, back
        print("  hill at", (wx, wy), "top", (x0, y0), (x1, y1), "pieces", len(lay))
    # the town, as T64c wrote it; its old mouths and rims go
    for y in range(N):
        for x in range(N):
            c = G[y][x]
            if y in (0, 1) and 60 <= x <= 64:
                c = ","
            elif y in (0, 1) and c == "^":           # T166: the old north rim's crag rows open; the land runs on
                c = "."
            elif c in "DFER":
                c = ","
            elif c == "C":
                c = "^"
            elif y >= 2 and x in (0, 1, N - 2, N - 1) and c == "^":
                c = "." if y < 60 else "_"
            elif 2 <= y <= 6 and 3 <= x <= 7:
                c = "."
            big[TOWN[1] + y][TOWN[0] + x] = c
    # T100: the province grows south (the owner: the island further out to sea): SOUTH rows of sea under its edge, like
    # its last row (the sea and the border's rock), the town's stamp (the island, its jetty) over the town's columns
    for row in T[N:]:
        r = big[PN - 1][:]
        r[TOWN[0]:TOWN[0] + N] = row
        big.append(r)
    PH = len(big)
    for ox, oy, oc, _why in TOWN_LIST.OUT_BOATS:      # T100c: past the town's columns, over open sea
        assert big[TOWN[1] + oy][TOWN[0] + ox] == "~", ("a boat on", big[TOWN[1] + oy][TOWN[0] + ox], (ox, oy))
        big[TOWN[1] + oy][TOWN[0] + ox] = oc
    # T116: the mill at T115's site: its footprint (body B, door w, town.py PIECES' way) 7 x 8 at the site's east side, the
    # race down its east wall under the wheel, its door on the yard; the weir across the river where the race leaves it
    # (its stones over the river's water: ROCKS, footprint from data/props.gd); round the yard the props, placed by hand
    MX, MY = MILL[0] + 1, MILL[1]
    for y in range(MY, MY + 8):
        for x in range(MX, MX + 7):
            assert big[y][x] not in "~#", ("the mill on", big[y][x], (x, y))
            big[y][x] = "B"
    big[MY + 7][MX + 3] = "w"
    VALLEY_KIT[(MX, MY)] = "mill"
    wf = TOWN_LIST.rock_feet().get("weir")
    if wf:
        VALLEY_ROCKS[(HX - 1 + wf[3], HY + 2 + wf[4])] = "weir"
    else:
        print("warning: no rockfoot_weir in data/props.gd yet (render_rocks.py weir): the weir is not laid")
    MILL_PROPS = [(MX + 1, MY + 8, "/", "the old millstone, leaning against the wall west of the door"),
                  (MX, MY + 9, "U", "the handcart by the door, its back to the millstone"),
                  (MX + 5, MY + 8, "k", "sacks of meal against the wall under the wheel's end"),
                  (MX + 5, MY + 9, "k", "and crates and a barrel before them, on the yard (T180: they stood in the race)"),
                  (MX + 7, MY + 10, "l", "a lamp at the yard's corner by the race: the way in at night, the wheel in its light")]
    for px, py, pc, _why in MILL_PROPS:
        assert big[py][px] not in "~#B" and (px, py) != MILLC, ("a mill prop on", big[py][px], (px, py))
        big[py][px] = pc
    # T66: monsters are spawn lists (data/spawns.gd), not row characters. The town stamp's foxes become lists where they
    # stood; the province's lists come by walking distance from the north gate and by country, from Random(2066).
    SP = "fgasz"
    kinds = {"f": "fox", "g": "bramble", "a": "ashen", "s": "skeleton", "z": "drowned"}
    stood = {}
    for y in range(PH):
        for x in range(PN):
            in_town_ = TOWN[0] <= x < TOWN[0] + N and TOWN[1] <= y < TOWN[1] + N
            if big[y][x] in SP and (in_town_ or big[y][x] in "gas"):    # outside the town f and z are T67's shrine and barrow
                if in_town_:   # the stamp's; the heath's fox earths ("a") are lists' work now
                    stood.setdefault((x // 20, y // 20, big[y][x]), []).append((x, y))
                big[y][x] = "."
    for x, y in TOWN_LIST.KEEP_Z:          # T93c: the drowned marks the point covered keep their list where it was
        stood.setdefault(((x + TOWN[0]) // 20, (y + TOWN[1]) // 20, "z"), []).append((x + TOWN[0], y + TOWN[1]))
    for x, y, c in TOWN_LIST.KEEP_M:       # T129b: and the foxes' marks under the barracks' yard and its road
        stood.setdefault(((x + TOWN[0]) // 20, (y + TOWN[1]) // 20, c), []).append((x + TOWN[0], y + TOWN[1]))
    lists = []
    for (_gx, _gy, ch), pts in sorted(stood.items()):
        mx, my = sum(p[0] for p in pts) // len(pts), sum(p[1] for p in pts) // len(pts)
        lists.append({"at": (mx, my), "r": 6, "kind": kinds[ch], "count": len(pts), "respawn": 25.0, "elite": 0.06})
    walk = set(".,:_=+%&$*-123456789JDFREK") | set("GvuMQqSd09;")
    gate = (GATE[0], GATE[1] - 1)
    dist = {gate: 0}
    todo = [gate]
    for cx, cy in todo:
        for ddx in (-1, 0, 1):
            for ddy in (-1, 0, 1):
                n_ = (cx + ddx, cy + ddy)
                if n_ not in dist and 0 <= n_[0] < PN and 0 <= n_[1] < PH and big[n_[1]][n_[0]] in walk:
                    dist[n_] = dist[(cx, cy)] + 1
                    todo.append(n_)
    for l in lists:          # T98: the rampart closes the farm too; a fox list inside it moves out past the north wall
        tx, ty = l["at"][0] - TOWN[0], l["at"][1] - TOWN[1]
        if l["kind"] in ("fox", "bramble") and 4 <= tx <= 67 and 22 <= ty <= 66:
            l["at"] = (l["at"][0], TOWN[1] + 22 - l["r"] - 4)
    gates = [(TOWN[0] + x, TOWN[1] + y) for y in range(N) for x in range(N) if G[y][x] == "d" and (x, y) not in TOWN_LIST.YARD_GATE]
    gates.append(GATE)
    for l in lists:          # T92: the stamp's own lists step away from the town's gates (the east gate moved to x 58)
        for _ in range(30):
            near_g = [q for q in gates if math.hypot(l["at"][0] - q[0], l["at"][1] - q[1]) < 12.5 + l["r"]]
            if not near_g:
                break
            dx = l["at"][0] - near_g[0][0]
            dy = l["at"][1] - near_g[0][1]
            l["at"] = (l["at"][0] + (1 if dx > 0 else -1), l["at"][1]) if dx else (l["at"][0], l["at"][1] + (1 if dy >= 0 else -1))
    spr = random.Random(2066)
    def country(x, y):       # T166: by the land (the base's grounds): the marsh's mud, the Downs' moor, the heath east
        g_ = GD[y][x] if y < PN else "~"                 # of the Salt, the meadows (the valley's floor, the lowland, combes)
        if g_ == "&" and y > 190:
            return "marsh"
        if g_ == "-":
            return "moor"
        if g_ in "%*" or (g_ == "$" and not BASE["info"]["salt"]["d"][y, x] < 9 and x > BASE["info"]["salt"]["smp"][BASE["info"]["salt"]["idx"][y, x], 0]):
            return "heath"
        return "meadow"
    def band(x, y):
        d = dist.get((x, y), 0)
        c_ = country(x, y)
        if d <= 60 or c_ == "meadow":                    # the foxes on the meadows
            return ["fox", "bramble"], 6 if d <= 60 else 7, 25.0, 0.06 if d <= 60 else 0.08
        if c_ == "marsh":
            return ["drowned"], 8, 30.0, 0.10
        if c_ == "moor":
            return ["skeleton", "gloom", "barrow"], 9, 35.0, 0.15
        return ["ashen", "skeleton"], 8, 30.0, 0.10
    def lone(x, y, r):    # every tile of the area is floor, walkable, 12 clear of every town gate and off the town (T92)
        return dist.get((x, y)) is not None and not (TOWN[0] - r <= x < TOWN[0] + 60 + r and TOWN[1] + 40 - r <= y) and all(math.hypot(x - gx_, y - gy_) >= 12 + r for gx_, gy_ in gates) \
            and all(math.hypot(x - mx, y - my) >= 12 for mx, my in (WARR, HOLL)) and big[y][x] in ".,=_:%&$*-" \
            and math.hypot(x - MILLC[0], y - MILLC[1]) >= 16 + r and open_round(x, y, r)     # T115: the mill's site stays a place, not a hunting ground
    def open_round(x, y, r):      # T172: none half on a ledge or over a river no one can cross
        if y - r <= PB.rim(x):                                                  # (the north crags: scenery)
            return False
        a = [(u, v) for v in range(max(0, y - r), min(PN, y + r + 1)) for u in range(max(0, x - r), min(PN, x + r + 1)) if big[v][u] in ".,=_:%&$*-"]
        return sum(dist.get(t) is not None for t in a) >= 0.9 * len(a)
    # the lists round each mouth are the densest (Mir's mouths were busy)
    for (mx, my), kk in ((WARR, ["ashen", "skeleton"]), (HOLL, ["gloom", "barrow", "skeleton"])):
        for i in range(3):
            for _try in range(400):
                x, y = mx + spr.randint(-16, 16), my + spr.randint(2, 20)
                if 0 <= x < PN and 0 <= y < PN and dist.get((x, y)) is not None and big[y][x] in ".,=_:%&$*-" \
                        and math.hypot(x - mx, y - my) >= 7 and all(math.hypot(x - l["at"][0], y - l["at"][1]) >= 11 for l in lists):
                    lists.append({"at": (x, y), "r": 6, "kind": kk[i % len(kk)], "count": 12, "respawn": 30.0, "elite": 0.15})
                    break
    vx, vy = min((q for q in dist if 150 <= q[0] <= 166 and 56 <= q[1] <= 74 and big[q[1]][q[0]] in "."),   # T166: a list on
                 key=lambda q: (q[0] - 158) ** 2 + (q[1] - 64) ** 2)        # the valley's floor between the two mouths
    kk, cnt, resp, el = ["ashen", "skeleton"], 8, 30.0, 0.10
    lists.append({"at": (vx, vy), "r": 6, "kind": kk[0], "count": cnt, "respawn": resp, "elite": el})
    for want, test in ((8, lambda d, g_: d <= 60), (14, lambda d, g_: d > 60 and g_ in ("meadow", "heath")),
                       (6, lambda d, g_: d > 60 and g_ == "marsh"), (8, lambda d, g_: d > 60 and g_ == "moor")):
        n_ = 0
        for _try in range(20000):
            if n_ >= want:
                break
            x, y = spr.randrange(8, PN - 8), spr.randrange(8, 244)
            if not test(dist.get((x, y), 0), country(x, y)) or not lone(x, y, 6):
                continue
            if any(math.hypot(x - l["at"][0], y - l["at"][1]) < 16 for l in lists):
                continue
            kk, cnt, resp, el = band(x, y)
            lists.append({"at": (x, y), "r": 6, "kind": kk[len(lists) % len(kk)], "count": cnt, "respawn": resp, "elite": el})
            n_ += 1
    # T129b: the four lists where the barracks' yard stands now go out into the meadow west and north of it (last, by hand,
    # so every other list stays where the draws above put it). T205: and the headland's foxes inland, off the chapel's cove
    yx0, yy0, yx1, yy1 = (v + TOWN[k % 2] for k, v in enumerate(TOWN_LIST.YARD))
    for l in lists:
        l["at"] = {(131, 189): (117, 179), (126, 185): (129, 171), (135, 185): (138, 171), (133, 188): (143, 172),
                   (74, 241): (80, 210)}.get(l["at"], l["at"])
        assert not (yx0 - l["r"] - 2 <= l["at"][0] <= yx1 + l["r"] + 2 and yy0 - l["r"] - 2 <= l["at"][1] <= yy1), ("T129b: a list over the yard", l)
    with open(os.path.join(os.path.dirname(OUT), "spawns.gd") if WRITE else os.devnull, "w") as f:
        f.write("# Generated by tools/gen_world.py (T66): Saltmere's spawn lists. Each puts `count` monsters on free tiles within\n")
        f.write("# `r` of `at`; a dead one returns after `respawn` s on another free tile of its area, 12+ tiles from the hero.\n")
        f.write("const LISTS := {\n\t\"saltmere\": [\n")
        for l in lists:
            f.write('\t\t{"at": Vector2i(%d, %d), "r": %d, "kind": "%s", "count": %d, "respawn": %.1f, "elite": %.2f},\n'
                    % (l["at"][0], l["at"][1], l["r"], l["kind"], l["count"], l["respawn"], l["elite"]))
        f.write("\t],\n}\n")
    print("spawn lists:", len(lists), "monsters:", sum(l["count"] for l in lists))
    # T108 (owner: "where a cliff or any texture meets salt water the texture cannot be grass"): grass, frost grass and
    # heath that touch the sea (the water joined to the map's south edge) turn to sand
    sea, todo = set(), [(x, PH - 1) for x in range(PN) if big[PH - 1][x] == "~"]
    sea.update(todo)
    while todo:
        cx, cy = todo.pop()
        for nx, ny in ((cx + 1, cy), (cx - 1, cy), (cx, cy + 1), (cx, cy - 1)):
            if 0 <= nx < PN and 0 <= ny < PH and (nx, ny) not in sea and big[ny][nx] == "~":
                sea.add((nx, ny))
                todo.append((nx, ny))
    coast = [(x, y) for y in range(PH) for x in range(PN) if big[y][x] in ".-%" and
             any((x + i, y + j) in sea for i in (-1, 0, 1) for j in (-1, 0, 1))]
    for x, y in coast:       # T166: outside the town the cliffs' feet are scree, never sand or grass (the Geographer)
        big[y][x] = "_" if TOWN[0] <= x < TOWN[0] + N or BG[min(y, PB.HT - 1), x] == "_" else "$"
    print("coast: %d tiles of grass by the sea now sand or scree" % len(coast))
    # ================================================================ T163: a north-Cornish coast (owner, 2026-12-04)
    # Wherever the shore is a headland the sea meets cliffs of the rock kit's shore faces (render_rocks.py tall_shore_ 5.32 m,
    # shore_ 2.66 m), chained by hand along the base's coast (PB.shore), sand only in the coves: the West Burn's (the Grey
    # Margaret), the town's landing (its harbour, as it is), the Salt's mouth and the marsh's bar, Last light's. T163b: the
    # chains, the tors and the way down are tools/coast.py's, and each cliff is a real drop: the land rises to its top.
    import coast as COAST
    import numpy as _np0
    CO = COAST.Coast(PN, PH)
    COAST_ROCKS = {}
    coast_boxes = list(CO.boxes)
    COAST_ONE = COAST.ONE
    COAST_PATH = COAST.PATH
    cliff_land, cliff_sea, cliff_keep = CO.land()
    for x, y in sorted(cliff_sea):                            # and on past the foot to the old sea: no scrap of the old shore
        if CO.x_face[y, x]:                                   # left standing in the water before a face
            for y_ in range(y, min(PH, y + 9)):
                if big[y_][x] == "~" or (x, y_) in cliff_land:
                    break
                cliff_sea.add((x, y_))
    cliff_sea -= cliff_land | COAST.KEPT
    for x, y in COAST.KEPT:
        if big[y][x] == "~":
            big[y][x] = "&"
    assert not any(in_town(x, y) for x, y in cliff_land | cliff_sea), "a cliff on the town's stamp"
    near_land = lambda x, y, r: any((x + a, y + b) in cliff_land for a in range(-r, r + 1) for b in range(-r, r + 1))

    def land_ground(x, y):            # the ground of the land behind a face: the nearest turf, heath or moor
        for r in range(1, 9):
            ring_ = [(x + a, y + b) for a in range(-r, r + 1) for b in range(-r, r + 1) if max(abs(a), abs(b)) == r]
            for a, b in sorted(ring_, key=lambda q: (q[1] - y, q[0] - x)):      # up-screen first
                if 0 <= a < PN and 0 <= b < PH and (a, b) not in cliff_land and big[b][a] in ".%-":
                    return big[b][a]
        return "."
    lay = {}
    for x, y in cliff_land:
        lay[(x, y)] = land_ground(x, y)
    for y in range(PH):               # the old faces along these shores (the base's crag blocks) and their scree go:
        for x in range(PN):           # the cliffs are the faces now (the map's border of crags stays)
            if (x, y) not in cliff_land and (x, y) not in cliff_sea and big[y][x] in "^$" and near_land(x, y, 5) \
                    and not in_town(x, y) and (x, y) not in cliff_keep and 2 <= x < PN - 2 and not any(
                    (x + a, y + b) in sea for a in (-1, 0, 1) for b in (-1, 0, 1)):   # (scree at the water's edge stays)
                lay[(x, y)] = land_ground(x, y)
    for (x, y), c in lay.items():
        big[y][x] = c
    for x, y in cliff_sea:
        big[y][x] = "~"
    for x, y in cliff_keep:           # a cove's beach in front of a wall: no crag block on it
        if big[y][x] == "^":
            big[y][x] = "_"
    for x, y1 in COAST.COVE.items():          # T205: the chapel's cove: sand from the cliff's foot to the sea
        for y in range(236, y1 + 1):
            if (x, y) not in cliff_land:
                big[y][x] = "_"
                cliff_sea.discard((x, y))
    for x in (76, 77, 81, 84):                # and blown in among the heath along that foot, or the two meet along a ruled line
        big[238][x] = "_"
    for (fx, fy), pid, _why in COAST_ONE:     # nothing standing on a tor's pad, no tree or bush within two of it
        w, d, mask, ox, oy = feet[pid.split(":")[0]]
        if not pid.startswith("shore_"):
            for y in range(fy + oy - 3, fy + oy + d + 3):
                for x in range(fx + ox - 3, fx + ox + w + 3):
                    near_pad = fx + ox - 1 <= x <= fx + ox + w and fy + oy - 1 <= y <= fy + oy + d
                    if not 2 <= x < PN - 2:
                        continue
                    if (near_pad and big[y][x] not in ".%-,$") or big[y][x] in "TPbj!{":
                        big[y][x] = land_ground(x, y)
    for y in range(PH):               # land the new sea touches (a zawn's back, a free end's side): scree, never turf
        for x in range(PN):
            if big[y][x] in ".%-" and (x, y) not in cliff_land and near_land(x, y, 3) and any(
                    (x + a, y + b) in cliff_sea for a in (-1, 0, 1) for b in (-1, 0, 1)):
                big[y][x] = "$"
    for (ax, ay), (bx_, by_) in list(zip(COAST_PATH, COAST_PATH[1:])) + list(zip(COAST.PATH_EAST, COAST.PATH_EAST[1:])):
        n_ = int(max(abs(bx_ - ax), abs(by_ - ay)) * 3) + 1
        for i in range(n_ + 1):
            px, py = ax + (bx_ - ax) * i / n_, ay + (by_ - ay) * i / n_
            for y in range(int(py) - 2, int(py) + 3):
                for x in range(int(px) - 2, int(px) + 3):
                    if (x - px) ** 2 + (y - py) ** 2 <= COAST.PATH_R ** 2 and not in_town(x, y) and big[y][x] in ".%-$TPbj!{":
                        big[y][x] = ","
    CLIFF = cliff_land
    sea, todo = set(), [(x, PH - 1) for x in range(PN) if big[PH - 1][x] == "~"]     # the sea again, with the cliffs
    sea.update(todo)
    while todo:
        cx, cy = todo.pop()
        for nx, ny in ((cx + 1, cy), (cx - 1, cy), (cx, cy + 1), (cx, cy - 1)):
            if 0 <= nx < PN and 0 <= ny < PH and (nx, ny) not in sea and big[ny][nx] == "~":
                sea.add((nx, ny))
                todo.append((nx, ny))
    print("T163: %d cliff pieces in %d chains, %d tiles under their faces, %d of land now sea, %d old crag and scree "
          "tiles re-laid" % (len(CO.faces), len(COAST.CHAINS), len(cliff_land), len(cliff_sea), len(lay) - len(cliff_land)))
    # T104b: each wreck lies on a wide beach at the water's edge (owner, draft 1: "Extend the sand so the beach area is much
    # larger... Boat cant shipwreck on an area that isnt regularly underwater. Its almost on the grass"): the coast's sand
    # (above) runs deeper round her, ~11 tiles inland at her, tapering along the shore back to the coast's own, its top
    # ragged, so ground.gdshader's borders run it into the grass as they do everywhere (the ship's sprite keeps only its
    # wet sand against the hull). Under her hull the seaward half is sea (she lies in the swash) and the landward half
    # ']' (sand, not walkable: data/maps.gd), so no one walks through her. The hull's plan is render_props3d.py
    # build_ship's (12 m by 3.8 m, turned -30 degrees, heeled 14 degrees away from the camera, its top ~0.4 m further
    # out on the far side); seen from the render's camera grid +x lies at world -45 degrees and +y at -135, a tile ~1.05 m.
    tile_m = 96 / (2 ** 0.5 * 88 / (1.83 * math.cos(math.asin(64 / 96))))
    wrng = random.Random(1104)

    def ship_local(dx, dy):
        wx, wy = (dx - dy) * tile_m / 2 ** 0.5, (-dx - dy) * tile_m / 2 ** 0.5
        a = math.radians(30)
        return wx * math.cos(a) - wy * math.sin(a), wx * math.sin(a) + wy * math.cos(a)

    def under_hull(dx, dy, pad=0.2):
        """None, or which side of her keel the tile lies: 'sea' (local -y, toward the camera and the water) or 'land'."""
        lx, ly = ship_local(dx, dy)
        u = (abs(lx) - pad) / 6.0
        if u >= 1:
            return None
        half = 1.9 * max(0.0, 1 - max(0.0, u) ** 2.4) ** 0.55
        if not -half - pad <= ly <= half + 0.4 + pad:
            return None
        return "sea" if ly < -0.3 * half else "land"

    HULLS = {}                          # T163b: each wreck's own tiles (world.gd sorts her by them; sand is banked on them)
    BEACH_R, BEACH_DEEP = 24, 10.0      # how far along the shore the beach widens either side of her; how much deeper at her
    BEACH_H = 2.5                       # T163: and only on the cove's low ground (the base's height), never up its sides
    for n, zx, zy in LM:
        if not n.startswith(("Wreck", "Last light")) or big[zy][zx] != "Z":
            continue
        ph = [wrng.uniform(0, math.tau) for _ in range(3)]
        box = [(zx + dx, zy + dy) for dy in range(-BEACH_R, BEACH_R + 1) for dx in range(-BEACH_R, BEACH_R + 1)
               if 0 <= zx + dx < PN and 0 <= zy + dy < PH]
        d_sea = {t: 0 for t in box if t in sea}
        todo = list(d_sea)
        while todo:                          # tiles from the sea (8 neighbours), inside the box
            nxt = []
            for cx, cy in todo:
                for i in (-1, 0, 1):
                    for j in (-1, 0, 1):
                        t = (cx + i, cy + j)
                        if t not in d_sea and abs(t[0] - zx) <= BEACH_R and abs(t[1] - zy) <= BEACH_R and \
                                0 <= t[0] < PN and 0 <= t[1] < PH and t not in CLIFF:    # (T163: not over a cliff)
                            d_sea[t] = d_sea[(cx, cy)] + 1
                            nxt.append(t)
            todo = nxt
        laid = 0
        for x, y in box:
            along = abs((x - zx) - (y - zy)) / 2 ** 0.5        # along the shore (it runs across the screen here)
            taper = max(0.0, 1 - (along / BEACH_R) ** 2)
            rag = 0.5 + 0.5 * math.sin(along * 0.45 + ph[0]) * math.sin(along * 0.17 + ph[1])
            deep = 1 + BEACH_DEEP * taper * (0.75 + 0.5 * rag) + wrng.uniform(-0.7, 0.7)
            if d_sea.get((x, y), 99) <= deep and big[y][x] in ".%-&TPbj!{" and BASE["cove"][y, x] < BEACH_H:
                big[y][x] = "_"
                laid += 1
        hull = {"sea": 0, "land": 0}
        for dy in range(-8, 9):
            for dx in range(-8, 9):
                side = under_hull(dx, dy)
                if side and (dx, dy) != (0, 0) and 0 <= zx + dx < PN and 0 <= zy + dy < PH:
                    big[zy + dy][zx + dx] = "~" if side == "sea" else "]"
                    hull[side] += 1
                    HULLS.setdefault((zx, zy), [(zx, zy)]).append((zx + dx, zy + dy))
        print("%s (%d, %d): %d tiles of beach laid; under her hull %d tiles of sea, %d of sand" %
              (n, zx, zy, laid, hull["sea"], hull["land"]))
    # T166, the reviewers' draft 1 (rung 1, the grounds the map has): heath between turf and the coves' sand and along the
    # Downs' frost where it meets the meadow, ragged; mud with no water in 8 tiles dirt; no crag block within 2 tiles of a
    # road (the Surveyor: the ways read, no wall of blocks down-screen of an approach)
    instamp_ = lambda x, y: TOWN[0] <= x < TOWN[0] + N and y >= TOWN[1]
    # T163b: the wrecks' coves: no scrap of shore a tile or two wide standing in the swash, and shingle and small rocks between
    # the sand and the turf, not dune heath (the reviewers: "no rust-red heath round the wrecks")
    in_cove = lambda x, y: not instamp_(x, y) and y > 224 and (44 <= x <= 73 or 203 <= x <= 243)
    scraps, met_ = 0, set()
    for _ in range(3):
        thin = [(x, y) for y in range(236, PH - 1) for x in range(1, PN - 1) if in_cove(x, y) and big[y][x] in "_$%.&" and (x, y) not in CLIFF
                and sum(big[y + b][x + a] == "~" for a in (-1, 0, 1) for b in (-1, 0, 1)) >= 5]
        for x, y in thin:
            big[y][x] = "~"
            cliff_sea.add((x, y))
        scraps += len(thin)
    for y in range(230, PH):
        for x in range(PN):
            if (x, y) in met_ or big[y][x] == "~" or not in_cove(x, y):
                continue
            clump = [(x, y)]
            met_.add((x, y))
            for cx, cy in clump:
                for t in [(cx + 1, cy), (cx - 1, cy), (cx, cy + 1), (cx, cy - 1)]:
                    if 0 <= t[0] < PN and 0 <= t[1] < PH and t not in met_ and big[t[1]][t[0]] != "~":
                        met_.add(t)
                        clump.append(t)
            if len(clump) <= 12:
                scraps += len(clump)
                for cx, cy in clump:
                    big[cy][cx] = "~"
                    cliff_sea.add((cx, cy))
    rockc = _np0.zeros((PH, PN), bool)
    for pid, _f, (ax, ay) in CO.faces + CO.edge + [(p, None, b[:2]) for p, b in CO.boxes]:
        fw, mask = feet[pid.split(":")[0]][0], feet[pid.split(":")[0]][2]
        for k, c in enumerate(mask):
            if c in "#s" and 0 <= ay + k // fw < PH and 0 <= ax + k % fw < PN:
                rockc[ay + k // fw, ax + k % fw] = True
    for t, pid in COAST.shingle(big, lambda x, y: in_cove(x, y) and (x, y) not in CLIFF, rockc, PN, PH).items():
        fw, fd, mask = feet[pid.split(":")[0]][:3]
        CO.boxes.append((pid, (t[0], t[1], t[0] + fw - 1, t[1] + fd - 1)))
    coast_boxes = list(CO.boxes)
    for pid, _f, at in CO.faces:
        COAST_ROCKS[at] = pid
    for pid, b in CO.boxes:
        assert b[:2] not in COAST_ROCKS, ("two coast pieces at one tile", pid, b)
        COAST_ROCKS[b[:2]] = pid
    print("T163b: %d tiles of thin shore gone from the coves; %d stones in their shingle" % (scraps, len(CO.boxes) - len(COAST_ONE)))
    rag_ = lambda x, y: (x * 7 + y * 13 + (x * y) % 5) % 3 != 0
    on_face = lambda x, y: y < PB.HT and bool(BASE["face"][y, x])     # T172: a step's face, solid right up to its road's ramp
    near_ = lambda x, y, r, cs: any(0 <= x + a < PN and 0 <= y + b < PH and big[y + b][x + a] in cs
                                    for a in range(-r, r + 1) for b in range(-r, r + 1))
    swaps = []
    for y in range(1, PH - 1):
        for x in range(1, PN - 1):
            c = big[y][x]
            if instamp_(x, y):
                continue
            if in_cove(x, y) and c in ".$":
                continue
            if c == "." and (near_(x, y, 1, "_") or (near_(x, y, 2, "_") and rag_(x, y))):
                swaps.append((x, y, "%"))
            elif c == "-" and any(big[y + b][x + a] == "." for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                swaps.append((x, y, "%"))
            elif c == "-" and near_(x, y, 2, ".") and rag_(x, y):
                swaps.append((x, y, "%"))
            elif c == "&" and not near_(x, y, 8, "~"):
                swaps.append((x, y, ","))
            elif c == "^" and near_(x, y, 2, ",") and not on_face(x, y):
                swaps.append((x, y, base[y][x] if base[y][x] not in "^" else "$"))
    for x, y, c in swaps:
        big[y][x] = c
    print("T166 draft 2: %d tiles re-laid (dune and frost edges, dry mud, crags by the roads)" % len(swaps))
    # ---- T164, the Geographer's fixes: what tools/geo_check.py still flagged after T166 and T163, each on the ladder's
    # lowest rung (.claude/rules/world.md): the grounds the map has, re-laid; the town's stamp too where it was flagged
    # (only turf: the dune band, the bank by the east river, a ragged edge). Rock is read as the Geographer reads it: the
    # crag blocks and every rock piece's footprint (data/props.gd rockfoot_; a piece with none, its top-left 2x2).
    import json as _json, re as _re4, numpy as _np
    import geo_check as GEO
    _feet = dict(_re4.findall(r'"saltmere/rockfoot_(\w+)":\s*(\[[^\]]*\])',
                              open(os.path.join(os.path.dirname(OUT), "props.gd")).read()))
    rockm = _np.array([[c in "^C" for c in r] for r in big])
    for (kx, ky), pid in [((a + TOWN[0], b + TOWN[1]), p) for (a, b), p in TOWN_LIST.ROCKS.items()] + \
            list(MOUTHS.items()) + list(VALLEY_ROCKS.items()) + list(COAST_ROCKS.items()):
        if pid.startswith(("hedge", "rampart")):
            continue
        pid = pid.split(":")[0]
        fw, fd, mask = _json.loads(_feet[pid])[:3] if pid in _feet else (2, 2, "####")
        for k, c in enumerate(mask):
            if c in "#s" and 0 <= ky + k // fw < PH and 0 <= kx + k % fw < PN:
                rockm[ky + k // fw, kx + k % fw] = True
    # The seam sweep (owner, 2026-12-22; plan/seam_sweep.md): crag clumps of STRAY tiles or fewer stood as lone cubes, five
    # of them round the town. Each goes back to the turf round it, and so does its scree where no rock is left within 3
    # tiles (before T164, which would make that scree mud near water; the heights are laid after this and follow).
    STRAY, met, strays = 6, set(), []
    for y in range(PH):
        for x in range(PN):
            if big[y][x] != "^" or (x, y) in met:
                continue
            clump = [(x, y)]
            met.add((x, y))
            for cx, cy in clump:                              # (grows as it goes)
                for t in [(cx + a, cy + b) for a in (-1, 0, 1) for b in (-1, 0, 1)]:
                    if 0 <= t[0] < PN and 0 <= t[1] < PH and t not in met and big[t[1]][t[0]] == "^":
                        met.add(t)
                        clump.append(t)
            if len(clump) <= STRAY and not any(on_face(*t) for t in clump):
                strays.append(clump)
    bare = {c for clump in strays for c in clump}
    for x, y in bare:
        big[y][x], rockm[y, x] = "$", False
    rock_d = GEO.dist_to(rockm, 3)
    bare = {(x + a, y + b) for x, y in bare for a in range(-4, 5) for b in range(-4, 5) if 0 <= x + a < PN and 0 <= y + b < PH
            and big[y + b][x + a] == "$" and rock_d[y + b, x + a] > 3}
    while bare:                                               # from its rim inward
        ring = {(x, y): [big[y + b][x + a] for a in (-1, 0, 1) for b in (-1, 0, 1) if 0 <= x + a < PN and 0 <= y + b < PH
                         and big[y + b][x + a] in ".%-*_"] for x, y in bare}
        done = {c: max(".%-*_", key=r.count) for c, r in ring.items() if r}
        if not done:
            break
        for (x, y), c in done.items():
            big[y][x] = c
        bare -= set(done)
    print("seam sweep: %d stray crag clumps (%d tiles) taken out" % (len(strays), sum(map(len, strays))))

    # ---- T174: the rock kit along the land's steps (tools/scarps.py), in place of every inland `^`: after the spawn lists are
    # drawn (so none re-rolls), before the scree and mud are re-laid by what rock stands. The heights below start from its land.
    import scarps as SCARPS
    keep_ = _np.zeros((PH, PN), bool)
    keep_[TOWN[1]:, TOWN[0]:TOWN[0] + N] = True
    keep_[:7, PASS_GAP[0] - 4:PASS_GAP[1] + 8] = True         # the pass's rockfall
    keep_[MILL[1] - 2:YARD[3] + 3, YARD[0] - 2:HX + 3] = True
    for k_, v_ in list(MOUTHS.items()) + list(VALLEY_ROCKS.items()):
        fw, fd = _json.loads(_feet[v_])[:2]
        keep_[max(0, k_[1] - 1):k_[1] + fd + 2, max(0, k_[0] - 1):k_[0] + fw + 2] = True
    keep_ |= CO.d < 9
    for x, y in cliff_sea:
        keep_[y, x] = True
    cube_ = _np.array([[c == "^" for c in r] for r in big])
    behind_ = _np.zeros((PH, PN), bool)                       # the Warrens' hill: the step runs on behind it, and its east
    behind_[70:80, 158:194] = True                            # side dies into that face (its loose end and crag go)
    behind_[42:64, 210:YARD[0]] = True                        # and the step round the back of the mill's yard
    for k_ in [k for k, v in MOUTHS.items() if v in ("tall_end_r", "crag_c") and 180 < k[0] < 190 and 70 < k[1] < 80]:
        del MOUTHS[k_]
    BH, S_ = BH.copy(), _np.vstack([BASE["S"], _np.repeat(BASE["S"][-1:], max(0, PH - BASE["S"].shape[0]), axis=0)])[:PH]
    for mx_, my_, own in [(a, b + 2, [(k, _json.loads(_feet[v])) for k, v in MOUTHS.items() if abs(k[0] - a) < 30 and abs(k[1] - b) < 30])
                          for a, b in (WARR, HOLL)] + [(HX, HY, [((YARD[0] - 1, MILL[1] - 1), (HX - YARD[0], YARD[3] + 3 - MILL[1]))])]:
        # the ground under the steps by a mouth's hill, or by the mill, at its own pad's level, so
        x0, y0 = min(k[0] for k, _ in own), min(k[1] for k, _ in own)          # the faces behind it stand where it stands
        x1, y1 = max(k[0] + f[0] for k, f in own), max(k[1] + f[1] for k, f in own)
        base_h = BH[my_, mx_] - S_[my_, mx_]
        for y in range(max(0, y0 - 22), min(PH, y1 + 22)):
            for x in range(max(0, x0 - 22), min(PN, x1 + 22)):
                if big[y][x] not in "~+":
                    BH[y, x] += (base_h - BH[y, x] + S_[y, x]) * (1.0 - PB.ss(8, 22, math.hypot(max(x0 - x, x - x1, 0), max(y0 - y, y - y1, 0))))
    SCARP = SCARPS.install(big, BASE, BH, rockm & ~cube_, keep_, behind_,
                           {(187, 77): float(BH[WARR[1] + 2, WARR[0]] - S_[WARR[1] + 2, WARR[0]])},
                           {(x, y): float(BH[y, x]) for y in range(HY - 2, YARD[3] + 3) for x in range(HX - 5, HX + 6) if big[y][x] == "~"})
    BH = SCARP["H"]
    ox_, oy_ = _json.loads(_feet["tall_pitch_y4"])[3:5]        # the Warrens' hill: its east side's last four tiles, into the face
    fw, fd, mask = _json.loads(_feet["tall_pitch_y4"])[:3]
    SCARP["rocks"][(186 + ox_, 77 + oy_)].append(("tall_pitch_y4", int(round(BH[79, 188] * 100))))
    SCARP["solid"] |= {(x, y) for k, c in enumerate(mask) for x, y in [(186 + ox_ + k % fw, 77 + oy_ + k // fw)] if c == "#" and
                       BH[y, x] < BH[79, 188] + SCARPS.CLIFF}
    rockm &= ~cube_ | _np.array([[c == "^" for c in r] for r in big])
    for x, y in SCARP["solid"]:
        rockm[y, x] = True
    print("T174: %d chains, %d pieces of the kit along the steps; %d dressings and outcrops; %d short lines eased %s; %d tiles solid" % (
        len(SCARP["chains"]), sum(map(len, SCARP["chains"])), len(SCARP["boxes"]), len(SCARP["left"]),
        [(t["path"][0], t["path"][-1]) for t in SCARP["left"]], len(SCARP["solid"])))
    laid_ = {at: p for ps_ in [SCARP["chains"]] for ch in ps_ for p, at, _q in ch if "fall_x" in p or "rapids" in p}
    for w_ in BASE["falls"]:                                  # T192: a piece at every fall, both its banks joined
        assert (w_["x"][0] - 1, w_["foot"] - 1) in laid_, ("T192: no piece at a fall", w_)
        print("  T192: %-14s y %3d %-14s banks %s" % (w_["river"], w_["foot"], laid_[(w_["x"][0] - 1, w_["foot"] - 1)], w_["banks"]))
    print("  T192: the water over each lip and in each pool, m:", SCARP["rivers"])
    inland_ = [(x, y) for y in range(SCARPS.EDGE, PH - SCARPS.EDGE) for x in range(SCARPS.EDGE, PN - SCARPS.EDGE) if big[y][x] == "^"]
    assert not inland_, ("T174: a cube of rock inland", inland_[:9])
    walled_ = SCARP["solid"]
    TURFS_ = ".%-"
    # ---- T175: the map's border of `^` goes, and each face that reaches an edge runs on past it (tools/past.py)
    import past as PAST
    FACES_ON = PAST.rim(big, SCARP, BH, rockm) + PAST.coast(big, SCARP, COAST.WEST, COAST.EAST)
    # T163b: the coast's land made to stand over its faces (they are real drops: ROCK_FEET 0, the sea), sand banked on the wrecks
    wet_c = _np.array([[c == "~" for c in r] for r in big])
    BSEA = BASE["sea"]
    BSEA = _np.vstack([BSEA, _np.repeat(BSEA[-1:], max(0, PH - BSEA.shape[0]), axis=0)])[:PH].copy()
    for x, y in cliff_sea:
        BSEA[y, x] = True
    for hull_ in HULLS.values():
        for x, y in hull_:
            BSEA[y, x] |= wet_c[y, x]
    for y, x in zip(*_np.nonzero(wet_c)):                     # (the coves' water is the sea's, but the West Burn's own)
        BSEA[y, x] |= y > 240 and in_cove(int(x), int(y)) and not 44 <= x <= 50
    sea_c = BSEA & wet_c
    hold_ = _np.zeros((PH, PN), bool)
    hold_[TOWN[1]:, TOWN[0]:TOWN[0] + N] = True
    BH = _np.vstack([BH, _np.repeat(BH[-1:], max(0, PH - BH.shape[0]), axis=0)])[:PH].copy()
    COAST_H = CO.rise(BH, wet_c, sea_c, hold_, [(x, y, x, y) for y in range(200, PH) for x in range(PN) if big[y][x] in "olkycZr?<AUpYte@(/)[`"
                                                and not hold_[y, x]])
    cove_ = _np.array([[in_cove(x, y) for x in range(PN)] for y in range(PH)])
    COAST.beach(COAST_H, CO.sets, cove_ & ~CO.hi, wet_c, sea_c)
    BANKED = {}
    for mark_, hull_ in HULLS.items():
        BANKED.update(COAST.bank(COAST_H, hull_, mark_, wet_c, sea_c))
    walled_ |= CO.solid()
    top_ = _np.random.default_rng(1631).random((PH, PN))      # thin turf along the tops: scree in clumps by the lip, never a lawn to it
    top_ = sum(_np.roll(top_, (a, b), (0, 1)) for a in (0, 1) for b in (0, 1)) / 4
    for y, x in zip(*_np.nonzero(CO.hi & ~CO.past & (CO.d < 4.2))):
        if big[y][x] in TURFS_ and top_[y, x] > 0.40 + 0.075 * CO.d[y, x]:
            big[y][x] = "$"
    for y, x in zip(*_np.nonzero(CO.hidden)):
        if big[y][x] in TURFS_ + "$TPbj!{":
            big[y][x] = "'"
    for at, pid in list(COAST_ROCKS.items()):                 # written with the scarps', each with its foot
        SCARP["rocks"][at].append((pid, 0 if any(pid == p and at == q for p, _f, q in CO.faces) else -1))
    if "--coast" in sys.argv:                                 # (its heights by eye)
        for x0_, x1_ in ((0, 46), (62, 90), (230, 256)):
            print("      " + " ".join("%3d" % x for x in range(x0_, x1_)))
            for y in range(226, 247):
                print("  %d " % y + " ".join("%3.1f" % COAST_H[y, x] if big[y][x] != "~" else "  ~" for x in range(x0_, x1_)))
    print("T163b: the coast's land up to %.1f m, %d tiles hidden behind a face" % (COAST_H[CO.sets].max(), CO.hidden.sum()))

    def t164_relay(water_too):
        """The re-lay; water_too: bars into a river (before the heights; not after them)."""
        okt_ = lambda x, y: 0 <= x < PN and 0 <= y < PH
        TURF = ".%-*"                                             # grass, heath, frost grass, burnt: the plain grounds
        walled = lambda x, y: TOWN[0] + 5 <= x <= TOWN[0] + 66 and TOWN[1] <= y < TOWN[1] + 72    # inside the rampart
        wat = lambda: _np.array([[c == "~" for c in r] for r in big])
        t164 = {"scree": 0, "bank": 0, "dune": 0, "frost": 0, "rag": 0, "bar": 0}
        CAN = {".": "grass", "_": "sand", "]": "sand", "%": "heath", "'": "heath", "&": "mud", "$": "scree", "*": "burnt",
               "-": "frostgrass", "}": "frostgrass", "~": "water", ",": "dirt", ":": "cobble", "=": "soil", "+": "planks"}
        # causes: scree is rock fallen from a face; the base's river banks and the crags cut by the roads left it with none
        # within 3 tiles: by water it is the bank's mud, inland the turf round it
        near_rock, near_w = GEO.dist_to(rockm, 3), GEO.dist_to(wat(), 8)
        for y in range(PH):
            for x in range(PN):
                if big[y][x] == "$" and near_rock[y, x] > 3:
                    if near_w[y, x] <= 8:
                        big[y][x] = "&"
                    else:
                        ring_ = [big[y + b][x + a] for a in range(-2, 3) for b in range(-2, 3) if okt_(x + a, y + b)
                                 and big[y + b][x + a] in TURF]
                        big[y][x] = max(TURF, key=ring_.count) if ring_ else "."
                    t164["scree"] += 1
        for y in range(PH):           # a prop on scree's last tile takes it for its ground: that scree the turf round it
            for x in range(PN):
                if big[y][x] not in CAN and big[y][x] not in "^CHnLIi|" and near_rock[y, x] > 3:
                    for a, b in [(a, b) for a in (-1, 0, 1) for b in (-1, 0, 1) if okt_(x + a, y + b)]:
                        if big[y + b][x + a] == "$" and near_rock[y + b, x + a] == 3:
                            big[y + b][x + a] = max(TURF, key=[big[y + d][x + c] for c in (-2, -1, 0, 1, 2)
                                                               for d in (-2, -1, 0, 1, 2) if okt_(x + c, y + d)].count)
                            t164["scree"] += 1
        # bank: turf straight into a river (the town's east column by the east river): the bank's mud
        for y in range(PH):
            for x in range(PN):
                if big[y][x] in ".%-" and not rockm[y, x] and any(okt_(x + a, y + b) and big[y + b][x + a] == "~"
                                                                   for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                    big[y][x] = "&"
                    t164["bank"] += 1
        # beach: green turf meets bare sand only where it is mown: dune turf (heath) between, ragged, as T166 laid it outside
        # the stamp; trodden earth inside the rampart (the landing); frost grass meeting grass: heath between
        CANON_ = set("._,:=+~%&$*-'}]^CHnLIi|")                 # grounds, rock and built: the rest are props on a ground
        sandy = lambda x, y, r: any(okt_(x + a, y + b) and big[y + b][x + a] in "_]" for a in range(-r, r + 1)
                                    for b in range(-r, r + 1) if r > 1 or a == 0 or b == 0)
        swaps = []
        for y in range(PH):
            for x in range(PN):
                if in_cove(x, y) and big[y][x] == ".":
                    if sandy(x, y, 1):                        # T163b: shingle where its rocks are, dry mud on the burn's own bank
                        swaps.append((x, y, "$" if near_rock[y, x] <= 3 else "&", "dune"))
                elif big[y][x] == "." and (sandy(x, y, 1) or (sandy(x, y, 2) and rag_(x, y))):
                    swaps.append((x, y, "," if walled(x, y) else "%", "dune"))
                elif big[y][x] == "-" and any(okt_(x + a, y + b) and big[y + b][x + a] == "."
                                              for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                    swaps.append((x, y, "%", "frost"))
                elif big[y][x] == "." and any(okt_(x + a, y + b) and big[y + b][x + a] == "}"
                                              for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                    swaps.append((x, y, "%", "frost"))      # grass by a mouth hill's frosted top (not walkable, left)
                elif big[y][x] not in CANON_ and sandy(x, y, 1):
                    swaps += [(x + a, y + b, "," if walled(x + a, y + b) else "%", "dune") for a in (-1, 0, 1)
                              for b in (-1, 0, 1) if okt_(x + a, y + b) and big[y + b][x + a] == "."]
        for x, y, c, k in swaps:
            big[y][x] = c
            t164[k] += 1
        t164["cove"] = COAST.lone(big, lambda x, y: in_cove(x, y) and y > 236, PN, PH)      # T163b
        # straight: a border between two natural grounds dead straight 10+ tiles reads drawn (a prop takes the ground most
        # common round it, as the Geographer reads it). Each run is jogged a tile along it (3 tiles one way, 1 not, 2 the
        # other way, 1 not; the other way where a way is barred): never new scree away from rock, mud away from water or sand
        # away from the sea, no heath or mud band thinned, no sand moved, no pair that needs a band made; a river's straight
        # edge gets a bar of its bank's ground where it stays 2+ wide past it (never widened). The sea's edge is left as it is: the cliffs' line
        # (T163, held for Gate 17 with its jogged east cliff), the landing's and the island's (the town, passed at Gate 13d).
        CH = {"grass": ".", "sand": "_", "heath": "%", "mud": "&", "scree": "$", "burnt": "*", "frostgrass": "-", "water": "~"}
        PART = {".": "_]-}", "_": ".-=*", "-": "._", "*": "_"}    # geo_check BAND's pairs
        river = GEO.window_share(wat(), 7) < GEO.RIVER_OPEN
        near_w, near_s, near_rock = GEO.dist_to(wat(), 10), GEO.dist_to(wat() & ~river, 10), GEO.dist_to(rockm, 3)

        def resolved():
            R = [[CAN.get(c) for c in r] for r in big]
            for y in range(PH):
                for x in range(PN):
                    if R[y][x] is None and big[y][x] not in "^CHnLIi|":
                        n = [CAN[big[y + b][x + a]] for a in (-1, 0, 1) for b in (-1, 0, 1)
                             if okt_(x + a, y + b) and big[y + b][x + a] in CAN]
                        R[y][x] = max(sorted(set(n)), key=n.count) if n else "grass"
            return [[CH.get(g, "") for g in r] for r in R]

        def flip_ok(x, y, new, beyond):      # beyond: the tile past this one, away from the ground taking it
            old = big[y][x]
            if old == new or old not in "._%&$*-~":
                return False
            if new == "~":                   # never widened (the Geographer, draft 1: the burn cut into blobs)
                return False
            if old == "~":                   # a bar into a river only where it stays 2+ wide past it
                return water_too and river[y, x] and new in ".%&$*-" and beyond == "~~"
            if old == "_" or (old in "%&" and new not in "%&_") or (new == "$" and near_rock[y, x] > 3) or \
                    (new == "&" and near_w[y, x] > 8) or (new == "_" and near_s[y, x] > 10):
                return False
            return not any(okt_(x + a, y + b) and big[y + b][x + a] in PART.get(new, "")
                           for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))
        NAT = set("._%&$*-~")
        for axis in (0, 1):
            R = resolved()
            A = R if axis == 0 else [list(c) for c in zip(*R)]
            at = (lambda i, t: (t, i)) if axis == 0 else (lambda i, t: (i, t))     # (x, y) of row i, place t
            for i in range(len(A) - 1):
                j = 0
                while j < len(A[i]):
                    a, b = A[i][j], A[i + 1][j]
                    k = j
                    while k < len(A[i]) and A[i][k] == a and A[i + 1][k] == b:
                        k += 1
                    sea_ = "~" in (a, b) and not river[at(i if a == "~" else i + 1, j)[::-1]]
                    if a != b and a in NAT and b in NAT and k - j >= GEO.STRAIGHT and not sea_:
                        for t in range(j, k):
                            ph = (t + 3 * i) % 7
                            if ph in (3, 6):
                                continue
                            ways = [(i, i + 1), (i + 1, i)] if ph < 3 else [(i + 1, i), (i, i + 1)]
                            for src, dst in ways:
                                x, y = at(dst, t)
                                past = [at(dst + (dst - src) * q, t) for q in (1, 2)]
                                if flip_ok(x, y, A[src][t], "".join(big[fy][fx] for fx, fy in past if okt_(fx, fy))):
                                    t164["bar" if "~" in (big[y][x], A[src][t]) else "rag"] += 1
                                    big[y][x] = A[dst][t] = A[src][t]
                                    break
                    j = max(k, j + 1)
        return t164
    import crossings as CROSS                                 # T178: the small bridges, over running water
    CROSS.cut(big, base, lambda x, y: TOWN[0] <= x < TOWN[0] + N and y >= TOWN[1], "TPb!{jr?<a")
    print("T164: %s" % ", ".join("%s %d" % kv for kv in t164_relay(True).items()))

    def rejoin():            # T172: no stream met only at a corner (the lower dry tile between the two becomes water)
        wet = _np.array([[c in "~+" for c in r] for r in big])
        HB = _np.vstack([BH, _np.repeat(BH[-1:], max(0, PH - BH.shape[0]), axis=0)])[:PH]
        keep = _np.array([[c not in ".,_%&$*-TPb!{" or (TOWN[0] <= x < TOWN[0] + N and y >= TOWN[1]) for x, c in enumerate(r)]
                          for y, r in enumerate(big)])
        new = PB.joined(wet, HB, keep) & ~wet
        for y, x in zip(*_np.nonzero(new)):
            big[y][x] = "~"
        return int(new.sum())
    print("T172: %d tiles joined to the streams" % rejoin())
    # checks: from the start every mouth and return point can be walked to (4 neighbours, so corners can't hide a gap)
    sx, sy = next((x, y) for y in range(PN) for x in range(PN) if big[y][x] == "S")
    okc = set(".,:_=+123456789JDFREK") | set("GvuMQqSd09;")
    seen, todo = {(sx, sy)}, [(sx, sy)]
    while todo:
        cx, cy = todo.pop()
        for nx, ny in ((cx + 1, cy), (cx - 1, cy), (cx, cy + 1), (cx, cy - 1)):
            if 0 <= nx < PN and 0 <= ny < PH and (nx, ny) not in seen and big[ny][nx] in okc and (nx, ny) not in walled_:
                seen.add((nx, ny))
                todo.append((nx, ny))
    for c in "DFRE":
        at = [(x, y) for y in range(PH) for x in range(PN) if big[y][x] == c]
        if not (len(at) == 1 and at[0] in seen):
            for yy in range(at[0][1] - 6, at[0][1] + 16):
                print("   %3d " % yy + "".join(("@" if (xx, yy) in seen else big[yy][xx]) for xx in range(at[0][0] - 20, at[0][0] + 30)))
        assert len(at) == 1 and at[0] in seen, "marker %s %s not reachable from the start" % (c, at)
        print("  marker", c, at[0])
    # T172: what no one can walk to: the crags' tops and ledges (scenery), no more; and no monsters' ground there
    okw_ = okc | set("%&$*-")
    seen, todo = {(sx, sy)}, [(sx, sy)]
    while todo:
        cx, cy = todo.pop()
        for nx, ny in ((cx + 1, cy), (cx - 1, cy), (cx, cy + 1), (cx, cy - 1)):
            if 0 <= nx < PN and 0 <= ny < PH and (nx, ny) not in seen and big[ny][nx] in okw_ and (nx, ny) not in walled_:
                seen.add((nx, ny))
                todo.append((nx, ny))
    shut = [(x, y) for y in range(PH) for x in range(PN) if big[y][x] in okw_ and (x, y) not in seen and (x, y) not in walled_]
    print("shut in: %d of %d walkable tiles; south of the crags %d" % (len(shut), len(shut) + len(seen), sum(y > 42 for x, y in shut)))
    for l in lists:
        near_l = [(x, y) for y in range(l["at"][1] - l["r"], l["at"][1] + l["r"] + 1) for x in range(l["at"][0] - l["r"], l["at"][0] + l["r"] + 1)
                  if 0 <= x < PN and 0 <= y < PH and big[y][x] in okw_ and (x, y) not in walled_]
        assert sum(t in seen for t in near_l) >= 0.85 * len(near_l) > 0, ("a spawn list no one can walk to", l)
    print("trees kept:", sum(r.count("T") + r.count("P") for r in big))
    # ================================================================ T166: the heights (elevation.gd), the base's H
    # The base's relief (province_base.build: the tilt from the north crags to the coast, the Downs, the Ember scarp, the
    # rivers' beds cut below their banks, the town and the sea's edge at 0 m), then what the game's rows put on it: water
    # they added (the burn by the weir, the race, the pool, the sea under the wrecks' hulls) at the water beside it; a flat
    # pad (T161) under every piece (the mouths' hills at the floor before each cave, the land behind higher; the mill, its
    # yard and race and the weir at one level, the burn above the weir held up to it; each prop, tree, barrow, shrine and
    # the tower at the mean of its ring); no fold (elevation.gd: no rise toward +x or +y over CAP_M a tile); the crag blocks
    # at the floor in front of them (world.gd front_lift), the land behind them skirted down to them (T161).
    from gym_hills import ALPHA, CAP_M
    nb8 = [(a, b) for a in (-1, 0, 1) for b in (-1, 0, 1) if a or b]
    okt = lambda x, y: 0 <= x < PN and 0 <= y < PH
    in_stamp = lambda x, y: TOWN[0] <= x < TOWN[0] + N and y >= TOWN[1]
    BLOCKCH = set("Hn^CLIi")                                  # data/maps.gd "blocks"
    PROPCH = set("TPbolkycZrj!{?<AUpYte@(/)[`")                  # its "props"
    STRUCTCH = set("mzf>")                                    # and its "structures"
    H = [[float(BH[y, x]) for x in range(PN)] for y in range(PH)]
    water = {(x, y) for y in range(PH) for x in range(PN) if big[y][x] == "~"}
    bw = BASE["water"]
    for x, y in water:                                        # water the rows added: the level of the base's beside it
        if not bw[y, x]:
            near_w = [H[y + b][x + a] for a in range(-3, 4) for b in range(-3, 4) if okt(x + a, y + b) and bw[y + b, x + a]]
            H[y][x] = min(near_w) if near_w else max(0.0, H[y][x] - 0.4)
    bsea = BASE["sea"]       # the sea (the base's: the rivers joined to it are not; the water under a wreck's hull is)
    sea = {(x, y) for (x, y) in water if bsea[y, x] or (not bw[y, x] and any(
        bsea[min(PH - 1, max(0, y + b)), min(PN - 1, max(0, x + a))] for a in range(-3, 4) for b in range(-3, 4)))}
    sea |= {c for c in water if sea_c[c[1], c[0]]}          # T163: the sea in front of the cliffs and in the zawn
    fixed = set(sea) | {(x, y) for y in range(PH) for x in range(PN) if in_stamp(x, y)}
    for y in range(PH):
        for x in range(PN):
            if (x, y) in fixed or ((x, y) not in water and any((x + a, y + b) in sea for a, b in nb8)):
                H[y][x] = 0.0
                fixed.add((x, y))

    for y, x in zip(*_np.nonzero(CO.sets)):                   # T163b: the headlands over their cliffs, the coves' floors before them
        if (x, y) not in water and not in_stamp(x, y):
            H[y][x] = float(COAST_H[y, x])
            fixed.add((int(x), int(y)))
    for (x, y), h_ in BANKED.items():
        H[y][x] = max(H[y][x], h_)
        fixed.add((x, y))
    face_ = {(int(x), int(y)) for y, x in zip(*_np.nonzero(SCARP["exact"])) if (x, y) not in fixed}     # T174: the tiles by a
    fixed |= face_                                            # face, at exactly its foot's or its lip's height
    edge_fixed = set(fixed)

    def setpad(cells, h):
        for c in cells:
            if okt(*c) and c not in fixed:
                H[c[1]][c[0]] = h
        fixed.update(c for c in cells if okt(*c))
    feet_ = TOWN_LIST.rock_feet()
    boxes = []
    for (mx_, my_) in (WARR, HOLL):                           # the mouths' hills: one pad at the floor before the cave
        own = [(k, v) for k, v in MOUTHS.items() if abs(k[0] - mx_) < 30 and abs(k[1] - my_) < 30]
        x0 = min(k[0] for k, v in own); y0 = min(k[1] for k, v in own)
        x1 = max(k[0] + feet_[v][0] - 1 for k, v in own); y1 = max(k[1] + feet_[v][1] - 1 for k, v in own)
        hp = H[my_ + 2][mx_]
        for y in range(y0 - 9, y1 + 10):                      # the land round it eased onto it over 8 tiles (T172: its own
            for x in range(x0 - 9, x1 + 10):                  # bench; never a step's top or foot: PB.FLATS keeps those level)
                if okt(x, y) and (x, y) not in fixed and big[y][x] != "~" and abs(H[y][x] - hp) < 1.3:
                    e = max(x0 - x, x - x1, y0 - y, y - y1, 0)
                    if y >= y0 or H[y][x] < hp:               # (behind the hill the land stays higher)
                        H[y][x] += (hp - H[y][x]) * (1.0 - PB.ss(3, 11, e))
        setpad([(x, y) for y in range(y0 - 1, y1 + 3) for x in range(x0 - 1, x1 + 3) if (x, y) not in water], hp)
        boxes += [("mouth " + v, (k[0], k[1], k[0] + feet_[v][0] - 1, k[1] + feet_[v][1] - 1)) for k, v in own]
    hp = H[HY][HX]                                            # the mill, its yard and race, the weir: the mill pond's level
    #                                                           (T172: the fall into it is the step's own height)
    wb = [k for k, v in VALLEY_ROCKS.items() if v == "weir"]
    mill_cells = [(x, y) for y in range(MILL[1] - 1, YARD[3] + 2) for x in range(YARD[0] - 1, HX - 1)]
    if wb:
        (wx0, wy0) = wb[0]
        ww, wd = feet_["weir"][0], feet_["weir"][1]
        mill_cells += [(x, y) for y in range(wy0 - 1, wy0 + wd + 1) for x in range(wx0 - 1, wx0 + ww + 1)]
        boxes.append(("weir", (wx0, wy0, wx0 + ww - 1, wy0 + wd - 1)))
        for y in range(HY - 2, wy0 - 1):                      # the burn above the weir held up to it (a mill pond, from the
            # lower fall's foot: T172)
            for x in (HX - 1, HX, HX + 1):
                if (x, y) in water:
                    H[y][x] = max(H[y][x], hp)
    # T180 (owner: "the weir looks like paving"): the pond stands MILL_HEAD over the race and the stream below the weir, which is
    # cut down into its combe and comes back to its old bed before the rapids (y 96); the banks hold the pond in and part the race
    # from the stream, none rising toward the camera faster than CAP_M a tile. The mill's pictures are built to these numbers
    # (tools/mill.py reads them back from data/world_saltmere.gd).
    pond_, low_ = hp + 0.20, hp - 0.85
    was_ = {(x, y): H[y][x] for x, y in water if HY - 2 <= y <= 95 and HX - 25 <= x <= HX + 4}      # (the rivers' rocks are drawn below on
    was_.update({(x, HY + 2): hp for x in (HX - 4, HX - 3, HX - 2)})                               # the land as it was, or every river's re-roll)
    for x, y in water:
        if HY - 2 <= y <= HY + 2 and HX - 3 <= x <= HX + 3:
            H[y][x] = pond_
        elif HY + 3 <= y <= HY + 11 and HX - 4 <= x <= HX + 4:
            H[y][x] = low_
        elif HY + 11 < y <= 95 and HX - 25 <= x <= HX + 4:
            H[y][x] = min(H[y][x], low_ - 0.09 * (y - HY - 11) / (84 - HY))
    H_mill = {(HX - 3, HY + 1): 0.17, (HX - 3, HY + 2): 0.05, (HX - 2, HY + 1): 0.32, (HX - 2, HY + 2): 0.32,
              (HX + 2, HY + 1): 0.32, (HX + 3, HY + 1): 0.35, (HX + 4, HY + 1): 0.37,
              (HX + 2, HY + 2): 0.32, (HX + 3, HY + 2): 0.34, (HX + 4, HY + 2): 0.36,
              (HX + 2, HY + 3): -0.27, (HX + 3, HY + 3): 0.10, (HX + 4, HY + 3): 0.26,
              (HX + 2, HY + 4): -0.27, (HX + 3, HY + 4): 0.08, (HX + 4, HY + 4): 0.22}
    H_mill.update({(HX - 2, y): -0.30 for y in range(HY + 3, HY + 10)})       # the islet between race and stream
    mill_cells = [c for c in mill_cells if c not in water and c not in H_mill]
    for (x, y), h_ in H_mill.items():
        was_[x, y] = hp
        assert (x, y) not in water, ("the mill's bank is water", x, y)
        H[y][x] = hp + h_
    fixed.update(H_mill)
    fixed.update(c for c in water if HY - 2 <= c[1] <= HY + 11 and HX - 4 <= c[0] <= HX + 4)
    setpad(mill_cells, hp)
    boxes.append(("mill", (MX, MY, MX + 6, MY + 7)))
    boxes += [("coast " + pid, b) for pid, b in coast_boxes]
    hard = set(fixed)
    own_ = CROSS.level(H, big, water, fixed, in_stamp, face_)        # T178: each crossing's land as its piece was built
    fixed |= own_
    edge_fixed |= own_
    planks = [(x, y) for y in range(PH) for x in range(PN) if big[y][x] == "+" and not in_stamp(x, y) and (x, y) not in own_]
    for _ in range(30):                                       # a bridge's planks ramp from one bank to the other
        for x, y in planks:
            hs = [H[y + b][x + a] for a, b in nb8 if okt(x + a, y + b) and big[y + b][x + a] not in "~" and big[y + b][x + a] not in BLOCKCH]
            if hs:
                H[y][x] = sum(hs) / len(hs)
    for y in range(1, PH - 1):                                # no tree, stump or bush on land climbing toward the camera
        for x in range(1, PN - 1):                            # near the cap (a pad there leaves no room to climb)
            if big[y][x] in "TP{b!" and not in_stamp(x, y) and max(H[y][x + 1] - H[y][x - 1], H[y + 1][x] - H[y - 1][x]) > 0.7:
                big[y][x] = base[y][x] if base[y][x] not in "^" else "$"
    for y in range(1, PH - 1):                                # T172: nor one whose pad would straddle a step
        for x in range(1, PN - 1):
            if big[y][x] in "TP{b!j" and not in_stamp(x, y):
                r_ = [H[y + b][x + a] for a in (-1, 0, 1) for b in (-1, 0, 1)]
                by_step = SCARP["sd"].d[y, x] < 3.5            # (nor one that would raise or sink a step's edge)
                if max(r_) - min(r_) > (0.25 if by_step else 1.0):
                    big[y][x] = base[y][x] if base[y][x] not in "^" else "$"
    for w_ in BASE["falls"]:                                  # T192: nor a crown over a fall (an oak hides six tiles behind it)
        fx_, fy_ = sum(w_["x"]) / 2, w_["foot"]
        for y in range(int(fy_) - 4, int(fy_) + 12):
            for x in range(int(fx_) - 8, int(fx_) + 14):
                u_, v_ = (x - y) - (fx_ - fy_), (x + y) - (fx_ + fy_)
                if okt(x, y) and big[y][x] in "TP" and not in_stamp(x, y) and -1 <= v_ <= 13 and abs(u_) <= (w_["x"][1] - w_["x"][0]) / 2 + 4:
                    big[y][x] = base[y][x] if base[y][x] not in "^" else "$"
    pieces_, seen_ = [], set()                                # props and structures outside the town: one box each
    for y in range(PH):
        for x in range(PN):
            c = big[y][x]
            if in_stamp(x, y) or (x, y) in seen_ or not (c in PROPCH or c in STRUCTCH):
                continue
            comp, todo = [(x, y)], [(x, y)]
            seen_.add((x, y))
            while todo and c in STRUCTCH:
                cx, cy = todo.pop()
                for nx, ny in ((cx + 1, cy), (cx - 1, cy), (cx, cy + 1), (cx, cy - 1)):
                    if okt(nx, ny) and big[ny][nx] == c and (nx, ny) not in seen_:
                        seen_.add((nx, ny)); comp.append((nx, ny)); todo.append((nx, ny))
            pieces_.append((min(p[0] for p in comp), min(p[1] for p in comp), max(p[0] for p in comp), max(p[1] for p in comp)))
    pre_ = [r[:] for r in H]                                  # T192: the land before the pads: a dressing that goes takes its own away
    rock_box = {b: pid for pid, b in SCARP["boxes"]}          # T174: the crests, the fallen rock, the outcrops
    pieces_ += list(rock_box)
    level_ = lambda b: (lambda m_: lambda x, y: abs(H[y][x] - m_) < SCARPS.CLIFF)(H[(b[1] + b[3]) // 2][(b[0] + b[2]) // 2])
    grp = list(range(len(pieces_)))               # pieces whose rings touch share one pad
    def root(i):
        while grp[i] != i:
            grp[i] = grp[grp[i]]; i = grp[i]
        return i
    owner = {}
    for i, b in enumerate(pieces_):
        for y in range(b[1] - 1, b[3] + 2):
            for x in range(b[0] - 1, b[2] + 2):
                if (x, y) in owner:
                    grp[root(i)] = root(owner[(x, y)])
                owner[(x, y)] = i
    groups = {}
    for i, b in enumerate(pieces_):
        groups.setdefault(root(i), []).append(b)
    for bs in groups.values():
        cells = sorted({(x, y) for b in bs for y in range(b[1] - 1, b[3] + 2) for x in range(b[0] - 1, b[2] + 2)
                        if okt(x, y) and (x, y) not in water and big[y][x] != "+" and (b not in rock_box or level_(b)(x, y))})
        hs = [H[y][x] for x, y in cells if (x, y) in fixed] or [H[y][x] for x, y in cells]
        h_ = sum(hs) / len(hs)
        wet_ = [(x, y) for b in bs for y in range(b[1] - 1, b[3] + 2) for x in range(b[0] - 1, b[2] + 2) if (x, y) in water
                and (x, y) not in sea]
        if wet_ and not any(b in rock_box for b in bs) and all(big[b[1]][b[0]] in STRUCTCH for b in bs):   # (a shrine by a marsh pool: at the pool's level)
            h_ = min(H[y][x] for x, y in wet_)
            cells = sorted(set(cells) | set(wet_))
        cs, lo, hi = set(cells), -99.0, 99.0      # held within CAP_M of the pads already laid beside it (no fold between)
        for x, y in cells:
            for a, b in ((1, 0), (0, 1)):
                for k in (1, 2, 3):                   # (a pad k tiles off leaves k - 1 tiles of land between to climb)
                    n_, m_ = (x + k * a, y + k * b), (x - k * a, y - k * b)
                    if n_ in fixed and n_ not in cs and okt(*n_):
                        lo = max(lo, H[n_[1]][n_[0]] - k * CAP_M + 0.01)
                    if m_ in fixed and m_ not in cs and okt(*m_):
                        hi = min(hi, H[m_[1]][m_[0]] + k * CAP_M - 0.01)
        setpad(cells, min(max(h_, lo), hi) if lo <= hi else h_)
        boxes += [("scarp " + rock_box[b] if b in rock_box else "prop", b) for b in bs]

    def no_fold(keep):       # rises toward +x or +y held to CAP_M (land down-screen comes down), then land up-screen of
        for y in range(PH):  # a pad too low for it raised to it (gym_hills.level's two passes)
            for x in range(PN):
                if (x, y) not in keep:
                    H[y][x] = min(H[y][x], (H[y - 1][x] + CAP_M) if y else 99.0, (H[y][x - 1] + CAP_M) if x else 99.0)
        for y in range(PH - 1, -1, -1):
            for x in range(PN - 1, -1, -1):
                if y and (x, y - 1) not in keep:
                    H[y - 1][x] = max(H[y - 1][x], H[y][x] - CAP_M)
                if x and (x - 1, y) not in keep:
                    H[y][x - 1] = max(H[y][x - 1], H[y][x] - CAP_M)
    beds = {c for c in water if bw[c[1], c[0]]}               # T174: a river's bed keeps its own fall (a level bank at a
    fixed |= beds                                             # scarp's foot would lift it)
    edge_fixed |= beds
    no_fold(fixed)
    no_fold(fixed)
    no_fold(edge_fixed)      # last, the cap kept everywhere but the sea's edge and the town (elevation.gd's rule first)

    def front(x, y):         # the floor in front of a block (world.gd front_lift)
        for k in range(10):
            for tx, ty in ((x, y + k), (x + k, y)):
                if tx < PN and ty < PH and big[ty][tx] not in BLOCKCH and big[ty][tx] != " ":
                    return H[ty][tx]
        return H[y][x]
    blocks_ = [(x, y) for y in range(PH) for x in range(PN) if big[y][x] in BLOCKCH and not in_stamp(x, y)]
    base_ = {(x, y): front(x, y) for x, y in blocks_}
    for x, y in [q for q in blocks_ if q not in fixed]:  # down to the top of the block in front or the floor there
        down = [base_[(x, y)]]
        for a, b in ((1, 0), (0, 1)):
            if okt(x + a, y + b):
                down.append(base_[(x + a, y + b)] + 2.0 if (x + a, y + b) in base_ else H[y + b][x + a])
        H[y][x] = max(0.0, min(down))
    moved_ = [c for c in face_ if abs(H[c[1]][c[0]] - BH[c[1], c[0]]) > 0.02]
    print("T174: %d tiles by the faces, %d off their height %s" % (len(face_), len(moved_), moved_[:6]))
    folds = sum(1 for y in range(PH) for x in range(PN) for a, b in ((1, 0), (0, 1))
                if okt(x + a, y + b) and H[y + b][x + a] - H[y][x] > CAP_M + 1e-6 and big[y][x] not in BLOCKCH
                and big[y + b][x + a] not in BLOCKCH)
    bad_pads = [(n_, b, round(max(hs) - min(hs), 2)) for n_, b in boxes
                for hs in [[H[y][x] for y in range(b[1] - 1, b[3] + 2) for x in range(b[0] - 1, b[2] + 2) if okt(x, y)
                            and (not n_.startswith(("scarp", "mouth")) or level_(b)(x, y))]]
                if max(hs) - min(hs) > (0.04 if n_.startswith("scarp") else 0.05)]
    import collections as _co_
    beside_ = sum(1 for y in range(PH) for x in range(PN) if (x, y) not in water and H[y][x] > 1e-6
                  and any((x + a, y + b) in sea for a, b in nb8))
    fl_ = [(x, y, a, b) for y in range(PH) for x in range(PN) for a, b in ((1, 0), (0, 1))
           if okt(x + a, y + b) and H[y + b][x + a] - H[y][x] > CAP_M + 1e-6 and big[y][x] not in BLOCKCH and big[y + b][x + a] not in BLOCKCH]
    print("  fold kinds:", _co_.Counter(("F" if (x, y) in fixed else "-") + ("F" if (x + a, y + b) in fixed else "-") + big[y][x] + big[y + b][x + a] for x, y, a, b in fl_).most_common(10))
    print("  beside the sea above 0:", [(x, y, big[y][x], round(H[y][x], 2)) for y in range(PH) for x in range(PN) if (x, y) not in water and H[y][x] > 1e-6 and any((x + a, y + b) in sea for a, b in nb8)])
    print("  folds at", [(x, y) for y in range(PH) for x in range(PN) for a, b in ((1, 0), (0, 1))
                         if okt(x + a, y + b) and H[y + b][x + a] - H[y][x] > CAP_M + 1e-6 and big[y][x] not in BLOCKCH
                         and big[y + b][x + a] not in BLOCKCH][:8])
    print("T166 heights: highest %.1f m; folds %d; land beside the sea above 0 m %d; pieces not on a flat pad %d of %d %s; "
          "crag blocks %d" % (max(max(r) for r in H), folds, beside_, len(bad_pads), len(boxes), bad_pads[:6], len(blocks_)))
    for nm, (x, y) in (("the town gate", GATE), ("the mill's yard", MILLC), ("the Warrens' mouth", WARR),
                       ("the Hollow Deep's mouth", HOLL), ("the Lone Oak", PB.SITE["lone_oak"]), ("the cairn", PB.SITE["cairn"]),
                       ("the pass", (131, 4))):
        print("  %-24s %s %.1f m" % (nm, (x, y), H[y][x]))
    for n_, b, u in bad_pads:                                 # scatter that still can't stand flat goes
        if n_ == "prop" and big[b[1]][b[0]] in "TP{b!j":
            big[b[1]][b[0]] = base[b[1]][b[0]] if base[b[1]][b[0]] not in "^" else "$"
    gone_ = set()
    for n_, b, u in bad_pads:                                 # T174: and a crest or fallen rock with it
        if n_.startswith("scarp"):
            SCARP["rocks"][(b[0], b[1])].remove((n_[6:], -1))
            walled_ -= {(b[0] + k % feet_[n_[6:].split(":")[0]][0], b[1] + k // feet_[n_[6:].split(":")[0]][0])
                        for k, c in enumerate(feet_[n_[6:].split(":")[0]][2]) if c == "#"} - SCARP["faces"]
            kept_ = {(x, y) for _m, c in boxes if c != b for y in range(c[1] - 1, c[3] + 2) for x in range(c[0] - 1, c[2] + 2)}
            for y in range(b[1] - 1, b[3] + 2):               # T192: nor leave its pad a hump and its scree without a rock
                for x in range(b[0] - 1, b[2] + 2):
                    if okt(x, y) and (x, y) not in kept_ | beds:
                        H[y][x], rockm[y, x] = pre_[y][x], (x, y) in walled_
                        gone_.add((x, y))
    SCARP["rocks"] = {k: v for k, v in SCARP["rocks"].items() if v}
    no_fold(edge_fixed | (fixed - gone_))
    bad_pads = [q for q in bad_pads if not q[0].startswith("scarp") and q[0] != "prop" or not q[0].startswith("scarp") and big[q[1][1]][q[1][0]] in PROPCH | STRUCTCH]
    print("T164, again over the props that went: %s" % ", ".join("%s %d" % kv for kv in t164_relay(False).items()))
    print("  after the scatter that could not stand flat went: %d pieces not on a flat pad %s" % (len(bad_pads), bad_pads))
    import collections as _co
    dip_ = lambda x, y: (lambda c_: SCARP["sd"].d[y, x] < 9 and any("step_" in SCARP["chains"][c_[0]][k][0] for k in range(max(0, c_[1] - 2), min(
        len(SCARP["chains"][c_[0]]), c_[1] + 3))))(SCARP["sd"].piece[y, x])
    rest_ = [(x, y, a, round(H[y + b][x + a] - H[y][x], 2), big[y][x] + big[y + b][x + a]) for x, y, a, b in fl_ if not dip_(x, y)]
    print("  T174: folds away from a dip in the crest: %d %s" % (len(rest_), rest_[:40]))
    print("  bad pads by kind:", _co.Counter(big[b[1]][b[0]] if n_ == "prop" else n_ for n_, b, _u in bad_pads).most_common(12))
    enc = lambda h: ALPHA[min(4095, max(0, int(round(h * 100)))) // 64] + ALPHA[min(4095, max(0, int(round(h * 100)))) % 64]
    # T192: the valley road beside the Salt's fall (RAMPS) in even steps, its river side a bank of scree: it stood over the pool
    # as a bare wall 2.3 to 3.8 m high, its edge ruled along the tiles (owner: "Still a few straight lines")
    for y, l_ in zip(range(26, 34), (17.4, 16.6, 15.75, 14.95, 14.1, 13.3, 12.6, 11.9)):
        for x in (135, 136, 137) if y < 33 else ():
            H[y][x] = l_
            big[y][x] = ","
        for x in (134, 133) if y < 33 else ():
            H[y][x] = min(H[y][x], H[y][x + 1] + 1.3)
        for x, h_ in zip((138, 139), ((16.8, 13.4), (15.3, 13.8), (14.4, 13.1), (13.6, 12.8), (13.2, 12.7))[y - 26]) if y <= 30 else ():
            H[y][x] = h_
            big[y][x] = "$" if (x + y) % 3 else "&"
    # T192: the rivers' own rocks, each at the height of the water it stands in: a riffle where the river draws in again below a
    # pool and one above rapids, loose stones between, two in a pool's corners, outcrops on its banks
    rs_ = random.Random(192)
    full_ = {(kx + k % feet_[q][0], ky + k // feet_[q][0]) for (kx, ky), ps in SCARP["rocks"].items() for q in [p.split(":")[0] for p, _ in ps]
             for k, c in enumerate(feet_[q][2]) if c != "."}
    count_, stones_, riffles_, rims_ = {}, [], [], []
    wet_ = lambda x, y: okt(x, y) and (big[y][x] == "~" or (x, y) in was_ and y == HY + 2 and x < HX - 1)
    H_ = lambda x, y: was_.get((x, y), H[y][x])               # (T180)

    def in_water(pid, x, y):
        n_ = count_[pid] = count_.get(pid, rs_.randrange(3)) + 1           # (its looks by turns)
        SCARP["rocks"].setdefault((x, y), []).append(("%s:%d" % (pid, n_ % 3), int(round(H[y][x] * 100))))
        full_.update((x + a, y + b) for a in range(3 if pid == "riffle_x3" else 1) for b in range(2 if pid == "riffle_x3" else 1))
        (riffles_ if pid == "riffle_x3" else stones_).append((x + (1 if pid == "riffle_x3" else 0), y))

    for w_ in BASE["falls"]:
        fy, big_, rapid_ = w_["foot"], w_["x"][0] != w_["x"][1], w_["drop"] < 4
        mid_ = sum(w_["x"]) / 2
        for x, y in [(x, y) for y in range(fy + 1, fy + 6) for x in range(int(mid_) - 5, int(mid_) + 7) if wet_(x, y) and (x, y) not in full_
                     and (wet_(x - 1, y) or big[y][x - 1] == "+") != (wet_(x + 1, y) or big[y][x + 1] == "+") and wet_(x, y - 1) != wet_(x, y + 1)][-2:]:
            in_water(rs_.choice(["stream_a", "stream_b"]), x, y)            # (a pool's corners)
        for way in (-1, 1):
            cx, row, got, rif = mid_, fy - 1 if way < 0 else fy, [], []
            for d_ in range(1, 9 if way < 0 else 20):                     # up or down the stream, following its water row by row
                y = row + way * d_
                run = [x for x in range(int(cx) - 4, int(cx) + 6) if 0 <= y < PH and wet_(x, y) and abs(x - cx) < 3.2]
                if not run:
                    break
                cx = sum(run) / len(run)
                free = [x for x in run if (x, y) not in full_]
                at_ = [x for x in free if all(wet_(x + a, y + b) and (x + a, y + b) not in full_ for a in range(3) for b in (0, 1))]
                if at_ and len(run) <= 4 and (d_ >= 4 if way > 0 else d_ >= 3) and (not rif or abs(y - rif[-1]) >= 5) and len(rif) < (2 if way > 0 else 1):
                    in_water("riffle_x3", at_[0], y)
                    rif.append(y)
                elif free and d_ >= 2 and (not got or abs(y - got[-1]) >= 2) and len(got) < ((5 if big_ else 3) if way > 0 else 2) and rs_.random() < 0.6:
                    in_water(rs_.choice(["stream_a", "stream_b"] if len(run) > 1 else ["stream_b"]), rs_.choice(free), y)
                    got.append(y)
        near_ = [(x, y) for y in range(fy + 1, fy + (7 if big_ else 4)) for x in range(int(mid_) - 6, int(mid_) + 8) if okt(x, y) and big[y][x] in ".%-&$"
                 and (x, y) not in full_ and not wet_(x, y) and abs((x - y) - (mid_ - fy)) > (4 if big_ else 3) and any(wet_(x + a, y + b) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))]
        rs_.shuffle(near_)
        for x, y in near_:                                                  # on the bank, where a way past stays open beside it
            if sum(1 for q in rims_ if q[2] is w_) >= (3 if big_ else 1):
                break
            if any(math.hypot(x - q[0], y - q[1]) < 2.5 for q in rims_):
                continue
            out_ = [(x + a, y + b) for a in (-1, 0, 1) for b in (-1, 0, 1) if (a or b) and okt(x + a, y + b) and not wet_(x + a, y + b)]
            if all(big[b][a] in ".%-&$" and (a, b) not in full_ and abs(H_(a, b) - H_(x, y)) < 0.7 for a, b in out_) and len(out_) >= 4:
                SCARP["rocks"].setdefault((x, y), []).append((rs_.choice(["outcrop_a:0", "outcrop_b:0", "outcrop_b:1"]), int(round(H[y][x] * 100))))
                full_.add((x, y))
                rims_.append((x, y, w_))
    # the same stone on the banks, thick beside the water's rocks and thinning out over five tiles, a big one here and there
    near_, banks_ = {}, 0
    for x, y in riffles_ + stones_ + [(int(sum(w_["x"]) / 2), w_["foot"] + 2) for w_ in BASE["falls"]]:
        for a in range(-7, 8):
            for b in range(-6, 7):
                if okt(x + a, y + b) and big[y + b][x + a] in ".%-&$" and (x + a, y + b) not in full_ and not wet_(x + a, y + b):
                    d_ = min(math.hypot(a, b), near_.get((x + a, y + b), 99))
                    near_[x + a, y + b] = d_
    for (x, y), d_ in sorted(near_.items()):
        shore_ = min([math.hypot(a, b) for a in range(-5, 6) for b in range(-5, 6) if wet_(x + a, y + b)] or [9])
        if rs_.random() > 0.62 * math.exp(-(shore_ - 1) / 1.6) * min(1, 3.2 / max(d_, 1)) + 0.012:
            continue
        out_ = [(x + a, y + b) for a in (-1, 0, 1) for b in (-1, 0, 1) if (a or b) and okt(x + a, y + b) and not wet_(x + a, y + b)]
        open_ = all((a, b) not in full_ and big[b][a] in ".%-&$," and abs(H_(a, b) - H_(x, y)) < 0.7 for a, b in out_) and len(out_) >= 4
        clear_ = all(abs((x - y) - (sum(w_["x"]) / 2 - w_["foot"])) > (4 if w_["x"][0] != w_["x"][1] else 3) or not 0 < y - w_["foot"] < 9 for w_ in BASE["falls"])
        roll = rs_.random()
        pid = "outcrop_a:0" if open_ and clear_ and roll < 0.05 else "bank_a" if open_ and roll < 0.42 else "bank_b"
        n_ = count_[pid] = count_.get(pid, rs_.randrange(3)) + 1
        SCARP["rocks"].setdefault((x, y), []).append((pid if ":" in pid else "%s:%d" % (pid, n_ % 3), int(round(H[y][x] * 100))))
        if pid != "bank_b":
            full_.add((x, y))
        banks_ += 1
    print("  T192: %d rocks on the banks" % banks_)
    CROSS.clear(SCARP["rocks"])
    n_ = 0                                                    # T180: none of them where the mill's works stand: the race, the launder's
    for (x, y) in list(SCARP["rocks"]):                       # way over the bank, the weir and its apron
        if HX - 4 <= x <= HX + 3 and HY + 1 <= y <= HY + 9 and (x <= HX - 3 or y <= HY + 4):
            left_ = [q for q in SCARP["rocks"][x, y] if not q[0].startswith(("bank_", "stream_", "riffle", "outcrop_"))]
            n_ += len(SCARP["rocks"][x, y]) - len(left_)
            SCARP["rocks"][x, y] = left_
            stones_ = [q for q in stones_ if q != (x, y)]
            if not left_:
                del SCARP["rocks"][x, y]
    print("  T180: %d loose stones cleared from the mill's works" % n_)
    import mill                                               # (its launder, on the ground as it lies: no pad made under it)
    VALLEY_ROCKS[mill.LAUNDER_AT] = "launder"
    CROSS.check(H, big, water, face_)
    import riverflow
    keep_ = [(x, y) for y in range(PH) for x in range(PN) if big[y][x] in "HnL"] + [(kx + k % feet_[q][0], ky + k // feet_[q][0])
             for (kx, ky), q in VALLEY_ROCKS.items() if q in feet_ for k in range(len(feet_[q][2]))]
    keep_ = [(x + a, y + b) for x, y in keep_ for a in (-1, 0, 1) for b in (-1, 0, 1) if okt(x + a, y + b)]
    if WRITE:
        wet_f = _np.array([[c == "~" for c in r] for r in big])
        for y, x in zip(*_np.nonzero(wet_f)):                 # T163b: (and the water the coves gained since)
            sea_c[y, x] |= y > 240 and in_cove(int(x), int(y)) and not 44 <= x <= 50
        riverflow.make(["".join(r) for r in big], BASE["falls"], riffles_ + [(HX, HY + 4)], stones_ + [(HX - 4, HY + 9), (HX - 3, HY + 10)], keep_, (TOWN[0], TOWN[1], TOWN[0] + 80, TOWN[1] + 80), sea_c).save(riverflow.OUT)
    print("  T192: in the rivers %d stones and %d riffles, %d outcrops on the pools' banks" % (len(stones_), len(riffles_), len(rims_)))
    out_ = CROSS.written(big)
    for y in range(HY + 3, HY + 10):                          # T180: the race's outer strip lies under its trough's wall: bank, or the stream's
        assert out_[y][HX - 3] == "~", ("not the race", HX - 3, y)      # shallows ran out from under the stone (owner: "a floating asset"). Its bed's
        out_[y][HX - 3] = "¤"                                 # height stays, and no river sees the change
    rows = ["".join(r) for r in out_]
    assert not any("^" in r for r in rows), "T175: a cube of rock left"
    LAND_ON = PAST.make(big, H, FACES_ON, feet_)
    for y in range(PH):                                       # the edge's own tiles are solid (world.gd), but the road by the pass
        for x in range(PN):
            if (x < PAST.STOP[0] or x >= PN - PAST.STOP[2] or y < PAST.STOP[1]) and big[y][x] != ",":
                walled_.add((x, y))
    walled_ |= CROSS.sides()                                  # T179: nor through a bridge's rails

    # T187: the bare trees stood one by one about the open moor and read as fence posts (the seam sweep, 13): they go, and a few
    # stand by the barrows, two or three together on one side of about half of them. Last of all, with its own random numbers: a
    # prop fewer re-rolls the rivers' rocks and re-levels the land for tiles round. Each new one levels its own ring by a hand's breadth.
    r187 = random.Random(187)
    for y in range(PH):
        for x in range(PN):
            if big[y][x] == "!" and sum(big[y + v][x + u] == "-" for u in (-1, 0, 1) for v in (-1, 0, 1)) >= 4:
                big[y][x] = out_[y][x] = "-"
    ring = [(u, v) for u in (-1, 0, 1) for v in (-1, 0, 1)]
    for bx, by in [(x, y) for y in range(1, PH) for x in range(1, PN) if big[y][x] == "z" and big[y - 1][x] != "z" and big[y][x - 1] != "z"]:
        side, n = r187.uniform(0, math.tau), r187.choice((0, 2, 2, 3, 3))
        for k in range(n):
            a, r = side + (k - (n - 1) / 2) * r187.uniform(0.5, 0.75), r187.uniform(2.9, 4.6)
            x, y = round(bx + 0.5 + r * math.cos(a)), round(by + 0.5 + r * math.sin(a))
            if not (3 <= x < PN - 3 and 3 <= y < PH - 3) or any(big[y + v][x + u] != "-" or (x + u, y + v) in full_ for u, v in ring):
                continue
            hs = [H[y + v][x + u] for u, v in ring]
            mean = sum(hs) / 9
            if max(hs) - min(hs) < 0.35 and all(abs(H[y + v][x + u] - mean) < 0.45 for u in range(-2, 3) for v in range(-2, 3)):
                for u, v in ring:
                    H[y + v][x + u] = mean
                big[y][x] = out_[y][x] = "!"
    assert big[56][2] == "%" and big[56][3] == "-"             # a notch that left one tile of heath standing out alone on the moor (the Joiner)
    big[56][3] = out_[56][3] = "%"
    assert big[242][90] == big[242][91] == "%"                 # T206: a diamond of heath the west wall's old lawn had covered, on the sand
    for x_ in (90, 91):                                        # its new end dies into
        big[242][x_] = out_[242][x_] = "_"
    import chapel                                              # T205: the salt chapel on the beach west of the wall, and its graves: last of all, so
    for (x, y), c in chapel.ground().items():                  # nothing re-rolls. Turf within the yard's wall, sand under the nave's dry end
        assert big[y][x] in "_~%$.&,T'", ("the chapel's ground on", big[y][x], x, y)
        big[y][x] = out_[y][x] = c
    for y in range(TOWN[1], PH):                               # Tolvar goes to his graves
        for x in range(TOWN[0], TOWN[0] + 80):
            if big[y][x] == "q":
                big[y][x] = out_[y][x] = big[y][x - 1]
                print("  T205: Tolvar from", (x, y), "to", chapel.TOLVAR, "leaving", repr(big[y][x]))
    big[chapel.TOLVAR[1]][chapel.TOLVAR[0]] = out_[chapel.TOLVAR[1]][chapel.TOLVAR[0]] = "q"
    CHAPEL = chapel.placed()
    assert not set(CHAPEL) & (set(SCARP["rocks"]) | set(MOUTHS) | set(VALLEY_ROCKS) | set(CROSS.ROCKS) | {(a + TOWN[0], b + TOWN[1]) for a, b in TOWN_LIST.ROCKS}), "a rock on the chapel's corner"
    import waymarks                                            # T190: a track, a fold, a barrow, hedges and oaks on the empty ground, last of all (nothing re-rolls)
    waymarks.lay(big, out_, H, SCARP["rocks"], walled_, {(kx + k % feet_[q][0], ky + k // feet_[q][0]) for (kx, ky), ps in SCARP["rocks"].items()
                 for q in [p.split(":")[0] for p, _ in ps] for k, c in enumerate(feet_[q][2]) if c != "."}, feet_, water, PB.chaikin, PB.resample)
    rows = ["".join(r) for r in out_]

    def looks(rows, pics=(("z", 3), ("f", 2))):
        """T187: each barrow's and stone ring's picture, one its near neighbours don't have: taken west to east, each gets the
        picture that is least about it (each neighbour's weighs less the farther it stands; 40 tiles is out of any screen)."""
        out = {}
        for ch, n in pics:
            at = sorted((x, y) for y in range(1, len(rows)) for x in range(1, len(rows[y])) if rows[y][x] == ch and rows[y - 1][x] != ch and rows[y][x - 1] != ch)
            mine = {}
            for x, y in at:
                near = [sum(max(0.0, 40 - math.hypot(x - u, y - v)) ** 2 for (u, v), k in mine.items() if k == i) + 0.01 * list(mine.values()).count(i) for i in range(n)]
                mine[(x, y)] = near.index(min(near))
            out.update(mine)
        return out

    with open(OUT if WRITE else os.devnull, "w", encoding="utf-8") as f:
        f.write("# Generated by tools/gen_world.py: the Saltmere province (256 wide, 280 deep: T65, T100). The town is the 80x80 at TOWN (88, 176).\n")
        f.write("# Legend: see tools/gen_world.py and the \"saltmere\" entry in data/maps.gd.\n")
        f.write("const ROWS := [\n")
        for r in rows:
            f.write('\t"%s",\n' % r)
        f.write("]\n")
        f.write("# T92: the town's buildings drawn from T91's kit (tools/town.py), and the farmhouse: top-left tile -> piece\n")
        f.write("const KIT := {\n")
        for (kx, ky), piece in sorted(list(KIT.items()) + [((33, 36), "farmhouse")], key=lambda kv: (kv[0][1], kv[0][0])):
            f.write('\tVector2i(%d, %d): "%s",\n' % (kx + TOWN[0], ky + TOWN[1], piece))
        for (kx, ky), piece in sorted(VALLEY_KIT.items()):     # T116: the mill (province tiles)
            f.write('\tVector2i(%d, %d): "%s",\n' % (kx, ky, piece))
        f.write("}\n")
        f.write("# T93c: the headland's rock pieces (tools/town.py POINT): footprint top-left tile -> piece (tools/render_rocks.py)\n")
        f.write("const ROCKS := {\n")
        for (kx, ky), pid in sorted(TOWN_LIST.ROCKS.items(), key=lambda kv: (kv[0][1], kv[0][0])):
            f.write('\tVector2i(%d, %d): "%s",\n' % (kx + TOWN[0], ky + TOWN[1], pid))
        hand_ = dict(list(MOUTHS.items()) + list(VALLEY_ROCKS.items()) + list(CROSS.ROCKS.items()))
        for (kx, ky), pid in sorted(MOUTHS.items()) + sorted(VALLEY_ROCKS.items()) + sorted(CROSS.ROCKS.items()):   # T107: the
            # dungeons' mouths; T116: the weir; T178: the bridges
            f.write('\tVector2i(%d, %d): "%s",\n' % (kx, ky, "|".join([pid] + [p for p, _ in SCARP["rocks"].get((kx, ky), [])])))
        for (kx, ky), ps in sorted(SCARP["rocks"].items()):    # T174: the inland scarps; T163b: the coast's cliffs, stacks and tors
            if (kx, ky) not in hand_:
                f.write('\tVector2i(%d, %d): "%s",\n' % (kx, ky, "|".join(p for p, _ in ps)))
        for (kx, ky), pid in sorted(CHAPEL.items()):           # T205
            f.write('\tVector2i(%d, %d): "%s",\n' % (kx, ky, pid))
        f.write("}\n")
        f.write("# T174: the scarps' pieces stand on real drops: their feet's height, centimetres, in ROCKS' order (-1: the ground's own)\n")
        f.write("const ROCK_FEET := {\n")
        for (kx, ky), ps in sorted(SCARP["rocks"].items()):
            if any(h_ >= 0 for _, h_ in ps):
                f.write("\tVector2i(%d, %d): [%s],\n" % (kx, ky, ", ".join(str(h_) for h_ in ([-1] if (kx, ky) in hand_ else []) + [h_ for _, h_ in ps])))
        for (kx, ky), pid in sorted(VALLEY_ROCKS.items()):    # T180: the weir stands in the stream below it
            assert (kx, ky) not in SCARP["rocks"], ("a rock on the weir's corner", kx, ky)
            f.write("\tVector2i(%d, %d): [%d],\n" % (kx, ky, int(round((low_ if pid == "weir" else hp) * 100))))
        f.write("}\n")
        f.write("# T163b: a wreck's own tiles from her mark (tools/render_props3d.py build_ship's plan): she sorts by them, column by column\n")
        f.write("const HULL: Array[Vector2i] = [%s]\n" % ", ".join("Vector2i(%d, %d)" % (x - 58, y - 243) for x, y in sorted(HULLS[(58, 243)])))
        f.write("# T187: which picture each barrow and stone ring is (its top-left tile -> n of prop_barrow2x2_<n>, prop_shrine2x2_<n>): no two alike near each other\n")
        f.write("const LOOKS := {%s}\n" % ", ".join("Vector2i(%d, %d): %d" % (x, y, n) for (x, y), n in sorted(looks(big).items())))
        f.write("# T166: the land's heights (elevation.gd; tools/province_base.py): two characters a tile, ALPHA's index * 64 + the next one's, centimetres\n")
        f.write("const HEIGHTS := [\n")
        for r in H:
            f.write('\t"%s",\n' % "".join(enc(h) for h in r))
        f.write("]\n")
        PAST.write(f, LAND_ON, enc, PN, PH)
    counts = {}
    for r in rows:
        for c in r:
            counts[c] = counts.get(c, 0) + 1
    print("wrote" if WRITE else "(--province: not written)", OUT, {k: counts[k] for k in sorted(counts)})


if GAME:              # T115: the walks on the game's rows from each of the town's gates (8 directions, no corner cutting)
    WK = set(".,:_=+%&$*-123456789JDFREK") | set("GvuMQqSd09;")
    okw = lambda x, y: 0 <= x < PN and 0 <= y < PH and big[y][x] in WK and (x, y) not in walled_

    def bfs(src):
        dd, prev, todo = {src: 0}, {}, [src]
        for cx, cy in todo:
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    n_ = (cx + dx, cy + dy)
                    if (dx or dy) and n_ not in dd and okw(*n_) and (not (dx and dy) or (okw(cx + dx, cy) and okw(cx, cy + dy))):
                        dd[n_] = dd[(cx, cy)] + 1
                        prev[n_] = (cx, cy)
                        todo.append(n_)
        return dd, prev
    marks = {c: next((x, y) for y in range(PH) for x in range(PN) if big[y][x] == c) for c in "DF"}
    TARGETS = [("the mill's site", MILLC), ("the Warrens' mouth", marks["D"]), ("the Hollow Deep's mouth", marks["F"]),
               ("the pass", (131, 4))]
    GATE_AT = [(g[2].split(":")[0], ((g[0][0] + g[1][0]) // 2 + TOWN[0], (g[0][1] + g[1][1]) // 2 + TOWN[1])) for g in TOWN_LIST.GATES]
    WALKS = {}
    for gname, gat in GATE_AT:
        dd, prev = bfs(gat)
        for tname, tat in TARGETS:
            path = [tat]
            while path[-1] in prev:
                path.append(prev[path[-1]])
            WALKS[(gname, tname)] = (dd.get(tat), path[::-1])
    print("walks from the town's gates (8 directions, 0.18 s a tile):")
    for gname, gat in GATE_AT:
        print("  %-16s %s: " % (gname, gat) + ", ".join("%s %s (%.0f s)" % (t, WALKS[(gname, t)][0], (WALKS[(gname, t)][0] or 0) * 0.18)
                                                     for t, _ in TARGETS))
    near_mill = min((WALKS[(g, TARGETS[0][0])][0] or 9999, g) for g, _ in GATE_AT)
    print("the mill's site %s: %d tiles (%.0f s) from the %s, the nearest gate" % (MILLC, near_mill[0], near_mill[0] * 0.18, near_mill[1]))
    assert 127 <= near_mill[0] <= 157, ("T172: the mill's site must be 142 +- 15 tiles from the nearest gate", near_mill)
    for tname, want in (("the Warrens' mouth", 112), ("the Hollow Deep's mouth", 176), ("the pass", 194)):
        got_ = min(WALKS[(g, tname)][0] or 9999 for g, _ in GATE_AT)
        print("  %s: %d tiles from the nearest gate (T166's land: %d)" % (tname, got_, want))
        assert abs(got_ - want) <= 15, ("T172: the walk to %s moved" % tname, got_, want)

if GAME:              # T129a: the trade road's routes (data/routes.gd), walked on the game's rows
    import heapq
    ROADCH = ",:+123456789"                                   # what a cart would keep to: earth, cobbles, planks
    WAREHOUSE = (TOWN[0] + 32, TOWN[1] + 52)                  # the Harbour Warehouse's step (portal 6)
    NE_GATE = next(p for n_, p in GATE_AT if n_ == "north-east gate")
    PASS_END = (PASS_GAP[1], 0)
    OUTSIDE = (NE_GATE[0], NE_GATE[1] - 4)                    # the road just outside the gate, which every trader passes
    MUSTER = (TOWN_LIST.YARD_MUSTER[0] + TOWN[0], TOWN_LIST.YARD_MUSTER[1] + TOWN[1])     # T129b: the barracks' yard, inside its
    POSTS = [(x + TOWN[0], y + TOWN[1]) for x, y in TOWN_LIST.YARD_POSTS]                 # gate, where a patrol falls in

    def way(a, b):        # the cheapest walk: the middle of the road before its edge, the road before the turf
        def cost(x, y):
            if big[y][x] not in ROADCH:
                return 3.0
            return 1.0 if all(okw(x + i, y + j) and big[y + j][x + i] in ROADCH for i in (-1, 0, 1) for j in (-1, 0, 1)) else 1.3
        best, prev, heap = {a: 0.0}, {}, [(0.0, a)]
        while heap:
            c, (cx, cy) = heapq.heappop(heap)
            if (cx, cy) == b:
                break
            if c > best[(cx, cy)]:
                continue
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    q = (cx + dx, cy + dy)
                    if not (dx or dy) or not okw(*q) or big[q[1]][q[0]] in "GvuMQqSd09;" and q not in (a, b) and big[q[1]][q[0]] != "d":
                        continue
                    if dx and dy and not (okw(cx + dx, cy) and okw(cx, cy + dy)):
                        continue
                    nc = c + cost(*q) + (0.05 if dx and dy else 0.0)
                    if nc < best.get(q, 1e9) - 1e-9:
                        best[q], prev[q] = nc, (cx, cy)
                        heapq.heappush(heap, (nc, q))
        out = [b]
        while out[-1] != a:
            out.append(prev[out[-1]])
        return out[::-1]

    def turns(path):      # a walk's turning points: the straight runs between them are the walk again
        d = lambda p, q: (q[0] - p[0], q[1] - p[1])
        return [path[0]] + [q for p, q, r in zip(path, path[1:], path[2:]) if d(p, q) != d(q, r)] + [path[-1]]
    TRADE = way(WAREHOUSE, OUTSIDE) + way(OUTSIDE, PASS_END)[1:]
    gx, gy = PB.SITE["gibbet"]
    CROSS = min(TRADE, key=lambda p: ((p[0] - gx) ** 2 + (p[1] - gy) ** 2, p))
    PATROL = way(MUSTER, CROSS)
    on_road = sum(big[y][x] in ROADCH for x, y in TRADE) / len(TRADE)
    print("T129a: the trade road %d tiles from %s to %s, %.0f%% on the road; the patrol's beat %d tiles from %s to %s" % (
        len(TRADE), TRADE[0], TRADE[-1], on_road * 100, len(PATROL), PATROL[0], PATROL[-1]))
    assert NE_GATE in [(x + i, y) for x, y in TRADE for i in (-1, 0, 1)] and on_road > 0.9, "T129a: the trade road leaves the road"
    assert all(okw(*p) and p not in PATROL for p in POSTS), ("T129a: a post in the way", POSTS)
    assert all((x + TOWN[0], y + TOWN[1]) in dict.fromkeys(PATROL) or y != TOWN_LIST.YARD_MUSTER[1] for x, y in TOWN_LIST.YARD_GATE), \
        "T129b: the patrol does not leave by the yard's gate"
    with open(os.path.join(os.path.dirname(OUT), "routes.gd") if WRITE else os.devnull, "w") as f:
        f.write("# Generated by tools/gen_world.py (T129a): who walks Saltmere's roads (trade_road.gd). Each list is a walk's\n")
        f.write("# turning points (province tiles); between two of them it runs straight, along a row, a column or a diagonal.\n")
        for nm, why, pts in (("TRADE", "the Harbour Warehouse's step, out of the north-east gate, up the valley road, through the rockfall's gap", turns(TRADE)),
                             ("PATROL", "from the barracks' yard, out of its gate and up the road north to the gibbet's crossroads (they come back along it)", turns(PATROL)),
                             ("POSTS", "where the patrol's two sentries stand between patrols, inside the yard's gate, one each side of the way out", POSTS)):
            f.write("# %s\nconst %s: Array[Vector2i] = [\n" % (why, nm))
            for i in range(0, len(pts), 8):
                f.write("\t" + " ".join("Vector2i(%d, %d)," % p for p in pts[i:i + 8]) + "\n")
            f.write("]\n")

if PROVINCE:          # T64's picture, since T115 drawn from the game's rows (3 px a tile, the legend on the right)
    from PIL import Image, ImageDraw, ImageFont
    S = 3
    CC = {".": (88, 130, 66), ",": (166, 134, 88), ":": (165, 165, 160), "_": (222, 205, 150), "=": (112, 78, 48),
          "+": (210, 165, 96), "~": (38, 86, 140), "%": (132, 92, 56), "&": (94, 108, 70), "$": (120, 110, 96),
          "*": (70, 52, 44), "-": (88, 94, 80), "'": (110, 76, 46), "}": (74, 80, 68), "^": (68, 58, 54),
          "T": (34, 90, 36), "P": (60, 96, 100), "{": (36, 28, 26), "z": (76, 60, 96), "?": (210, 210, 220),
          "f": (240, 220, 120), "r": (150, 124, 96), "!": (60, 60, 52), "<": (255, 255, 255), ">": (255, 255, 255),
          "Z": (255, 255, 255), "|": (50, 44, 40), "d": (255, 0, 255), "D": (255, 0, 0), "F": (255, 0, 0)}
    img = Image.new("RGB", (PN, PH))
    for y in range(PH):
        for x in range(PN):
            c = big[y][x]
            col = CC.get(c) or ((160, 78, 58) if c in "XxNVBwOLIiHn" else CC["."])
            hx = (H[y][min(x + 1, PN - 1)] - H[y][max(x - 1, 0)]) / 2.1        # T166: shaded by slope (elevation.gd's
            hy = (H[min(y + 1, PH - 1)][x] - H[max(y - 1, 0)][x]) / 2.1        # light), a line every 5 m
            nz_ = (-hx * 2.2, -hy * 2.2, 1.0)
            k = max(0.45, min(1.5, (nz_[0] * -0.134 + nz_[1] * 0.693 + 0.708) / math.sqrt(sum(q * q for q in nz_)) / 0.708))
            if any(int(H[y][x] // 5) != int(H[y + b][x + a] // 5) for a, b in ((1, 0), (0, 1)) if x + a < PN and y + b < PH) \
                    and c not in "^~" and H[y][x] > 0.05:
                k *= 0.72
            col = tuple(min(255, int(v * k)) for v in col)
            img.putpixel((x, y), col)
    pic = Image.new("RGB", (PN * S + 330, PH * S), (24, 22, 20))
    pic.paste(img.resize((PN * S, PH * S), Image.NEAREST), (0, 0))
    dr = ImageDraw.Draw(pic)
    try:
        f1, f2 = ImageFont.load_default(size=12), ImageFont.load_default(size=10)
    except TypeError:
        f1 = f2 = ImageFont.load_default()

    def label(x, y, t, f=f1, col=(255, 255, 255)):
        for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            dr.text((x + ox, y + oy), t, font=f, fill=(0, 0, 0))
        dr.text((x, y), t, font=f, fill=col)
    YEL, ORA, CYA = (255, 235, 60), (255, 150, 30), (60, 230, 255)
    for tname, col in ((TARGETS[1][0], ORA), (TARGETS[2][0], CYA)):
        dr.line([(x * S + 1, y * S + 1) for x, y in WALKS[("north gate", tname)][1]], fill=col, width=2)
    for gname, _ in GATE_AT:
        best = gname == near_mill[1]
        dr.line([(x * S + 1, y * S + 1) for x, y in WALKS[(gname, TARGETS[0][0])][1]], fill=YEL if best else (150, 135, 40),
                width=2 if best else 1)
    for i, (n, x, y) in enumerate(LM, 1):
        dr.ellipse((x * S - 6, y * S - 6, x * S + 6, y * S + 6), outline=(255, 255, 255), fill=(30, 30, 30))
        label(x * S - 4 if i < 10 else x * S - 7, y * S - 6, str(i), f2)
    for (x, y), t, col in ((marks["D"], "THE WARRENS", ORA), (marks["F"], "HOLLOW DEEP", CYA)):
        dr.rectangle((x * S - 5, y * S - 5, x * S + 5, y * S + 5), fill=(255, 0, 0), outline=(255, 255, 255))
        label(x * S + 8, y * S - 6, t, f1, col)
    dr.rectangle((MILL[0] * S, MILL[1] * S, MILL[2] * S + S, MILL[3] * S + S), outline=(255, 60, 60), width=2)
    label(MILL[0] * S - 70, MILL[1] * S - 16, "THE MILL'S SITE", f1, YEL)
    for gname, (x, y) in GATE_AT:
        dr.polygon([(x * S, y * S - 8), (x * S - 5, y * S), (x * S + 5, y * S)], fill=(255, 0, 255))
    label(TOWN[0] * S + 70, 250 * S, "SALTMERE", f1, (255, 230, 150))
    for t, x, y in [("THE SEA", 120, 266), ("THE DOWNS (barrow moor)", 20, 92), ("EMBER'S HEATH", 178, 30),
                    ("the lowland meadows", 100, 168), ("OLD OAK WOODS", 8, 196), ("SALT MARSH", 200, 214),
                    ("the valley", 152, 108), ("north crags", 150, 2), ("Ember scarp", 184, 64), ("Downs' scarp", 14, 124),
                    ("tarn", 24, 38), ("the Salt", 152, 150), ("the Millburn", 196, 96), ("the West Burn", 66, 90)]:
        label(x * S, y * S, t, f2, (240, 240, 200))
    lx, ly = PN * S + 12, 10
    label(lx, ly, "SALTMERE PROVINCE  256 x 280 (T64, T115, T166)", f1); ly += 20
    label(lx, ly, "the game's rows; 1 tile = 3 px, north up", f2, (200, 200, 200)); ly += 14
    label(lx, ly, "T166: on province_base.py's base; shaded by slope, a line every 5 m", f2, (200, 200, 200)); ly += 18
    for t, col in [("grass", CC["."]), ("meadow", (112, 154, 80)), ("scorched heath", CC["%"]), ("barrow moor", CC["-"]),
                   ("salt marsh mud", CC["&"]), ("sand", CC["_"]), ("road / track / river path", CC[","]),
                   ("water, sea, river, mill race", CC["~"]), ("bridge, weir (planks)", CC["+"]), ("crag / cliff / ridge", CC["^"]),
                   ("oak", CC["T"]), ("burnt copse tree", CC["{"]), ("frost-killed pine", CC["P"]), ("barrow mound", CC["z"]),
                   ("seal shrine", CC["f"]), ("Saltmere's buildings", (160, 78, 58)), ("the rampart", CC["|"]),
                   ("a town gate", CC["d"]), ("dungeon mouth", (255, 0, 0))]:
        dr.rectangle((lx, ly + 1, lx + 12, ly + 11), fill=col, outline=(0, 0, 0))
        label(lx + 20, ly, t, f2, (230, 230, 230)); ly += 16
    ly += 6
    label(lx, ly, "LANDMARKS (numbered on the map)", f1); ly += 18
    for i, (n, x, y) in enumerate(LM, 1):
        label(lx, ly, "%d  %s" % (i, n), f2, (230, 230, 230)); ly += 14
    ly += 8
    label(lx, ly, "THE MILL (T116)", f1, YEL); ly += 18
    for gname, _ in GATE_AT:
        d_ = WALKS[(gname, TARGETS[0][0])][0]
        label(lx, ly, "from the %s: %s tiles = %.0f s" % (gname, d_, (d_ or 0) * 0.18), f2, YEL if gname == near_mill[1] else (200, 190, 120))
        ly += 14
    ly += 6
    label(lx, ly, "FROM THE NORTH GATE", f1); ly += 18
    for tname, col in ((TARGETS[1][0], ORA), (TARGETS[2][0], CYA)):
        d_ = WALKS[("north gate", tname)][0]
        label(lx, ly, "%s: %s tiles = %.0f s" % (tname, d_, (d_ or 0) * 0.18), f2, col); ly += 14
    label(lx, ly, "(8 directions, 0.18 s a tile)", f2, (200, 200, 200))
    out = [a for a in sys.argv[1:] if not a.startswith("--")]
    pic.save(out[0] if out else "province.png")
    print("wrote", out[0] if out else "province.png")
