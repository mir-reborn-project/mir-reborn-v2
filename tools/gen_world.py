#!/usr/bin/env python3
"""Builds the Saltmere overworld layout and writes data/world_saltmere.gd.

The map is composed from shapes (sea, roads, town, fields, forests) so it is
easy to rearrange. Either tweak this script and re-run it, or hand-edit the
rows in data/world_saltmere.gd directly (re-running overwrites that file).

    python3 tools/gen_world.py            # writes the map
    python3 tools/gen_world.py preview.png  # also writes a top-down preview

Map legend (also see the "saltmere" entry in data/maps.gd):
  ground   .  grass   ,  dirt road   :  cobblestone   _  sand
           =  tilled soil   +  wooden planks   ~  water (impassable)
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

    # ---- zones and ground
    SHORE = lambda x: 245 + round(1.6 * math.sin(x / 6.0) + 1.0 * math.sin(x / 2.3))
    RY = lambda x: round(138 + 8 * math.sin(x / 23) + 3 * math.sin(x / 9 + 1))          # the river's line
    SCARP = lambda x: round(100 + 3 * math.sin(x / 13))
    RIDGE_C = lambda x: 165 + 3.5 * math.sin(x / 19) + 1.5 * math.sin(x / 7)
    RIDGE_H = lambda x: 4.5 + 1.5 * math.sin(x / 11 + 2)
    for y in range(PN):
        for x in range(PN):
            if y >= SHORE(x):
                g = "~"
            elif y >= SHORE(x) - 3:
                g = "_"
            elif y < 100:
                g = "heath" if x >= 112 else ("frost" if math.hypot(x - 30, y - 45) < 17 else "moor")
            elif y < 160:
                g = "meadow"
            elif y >= 196 and 168 <= x <= 222:
                g = "marsh"
            elif y >= 178 and x < 88:
                g = "meadow" if nz(x, y, 4) > -0.6 else "."
            else:
                g = "."
            GD[y][x] = g
    # ---- the ridge (the old north cliff) with three passes
    PASSES = [45, 150]                                       # T115: 208 went (the valley is shut off)
    for x in range(PN):
        for y in range(int(RIDGE_C(x) - RIDGE_H(x)), min(177, int(RIDGE_C(x) + RIDGE_H(x))) + 1):
            sg(x, y, ".", "^")
    # ---- the meadows' river, west to east along RY (T115: a tributary now, joining the river at the gorge's head; its old
    # way south to the sea at x 220, and the ford, went)
    GX = 178                                                 # T115: the river's line down the gorge (below)
    pts = [(x, RY(x)) for x in range(0, GX - 3, 2)]
    for (px, py) in pts:
        disc(px, py, 1.7, "~", "")
    line([pts[-1], (GX - 1, RIDGE_C(GX) - RIDGE_H(GX) - 9)], lambda px, py: disc(px, py, 1.7, "~", ""))
    # ---- the old Saltmere pasted at TOWN (the town on the south coast, sea along the whole south edge)
    for y in range(N):
        for x in range(N):
            c = G[y][x]
            gx, gy = TOWN[0] + x, TOWN[1] + y
            if c in ".,:_=+~":
                sg(gx, gy, c, "")
            else:
                sg(gx, gy, "." if c not in "L" else "_", c)
    for y in range(2, N):                                    # the old east and west rims open: the land runs on
        for x in (0, 1, N - 2, N - 1):
            if G[y][x] == "^":
                sg(TOWN[0] + x, TOWN[1] + y, "." if y < 60 else "_", "")
    for cx, cy in [(61, 2), (62, 5), (5, 2), (5, 5)]:        # the old cave bits: the dungeon mouths move north
        sg(TOWN[0] + cx, TOWN[1] + cy, ",", "")
    for y in range(2, 7):
        for x in range(3, 8):
            sg(TOWN[0] + x, TOWN[1] + y, ".", "")
    # ---- passes: open the ridge, a track through each
    for px in PASSES:
        for y in range(140, 178):
            for x in range(px - 3, px + 4):
                if inb(x, y) and OB[y][x] == "^" and not (in_town(x, y) and y > 177):
                    sg(x, y, ",", "")
    for y in (176, 177):
        for x in range(148, 153):
            sg(x, y, ",", "")
    # ---- the scarp (a crag line north of the river), with the Gap at x 188-194; and the Cold Wall
    GAPX = (188, 194)
    for x in range(PN):
        if GAPX[0] <= x <= GAPX[1]:
            continue
        for y in range(SCARP(x) - 2, SCARP(x) + 2):
            sg(x, y, "moor" if x < 112 else "heath", "^")
    for y in range(0, 100):
        if 88 <= y <= 96:
            continue
        cx = round(58 + 2 * math.sin(y / 9))
        sg(cx, y, "moor", "^"); sg(cx - 1, y, "moor", "^")
    # ---- map border, north crags with a pass blocked by a rockfall, sea cliffs at the far west and east
    for y in range(PN):
        for x in range(PN):
            if x < 2 or x > PN - 3:
                sg(x, y, None, "^")
            elif y < 5 + 2.5 * (1 + math.sin(x / 7) * 0.5 + math.sin(x / 3.1) * 0.5):
                sg(x, y, None, "^")
    for y in range(0, 12):
        for x in range(124, 133):
            if OB[y][x] == "^" or y < 9:
                sg(x, y, "moor", "rockfall" if y < 8 and 126 <= x <= 130 else "")
    for x in list(range(2, 22)) + list(range(233, PN - 2)):
        for y in range(SHORE(x) - 9, SHORE(x)):
            if not in_town(x, y):
                sg(x, y, ".", "^")
    # ---- T115: the river valley (owner, 2026-12-04: "a tiled roof mill further up a river valley ... about 30 seconds walk
    # up stream from the town"; anything beyond the town may change). One river: it rises at the valley's head (HY) in the
    # east, runs south down the valley's east end and west along the ridge's north foot, south through a gorge in the
    # ridge (GX) and down the town's east side into the sea past the east gate, where the coast road crosses it on a
    # bridge. The valley's floor (FLOOR) is walled by the ridge, the map's east edge and a band of crags round the rest,
    # so the only way to the head is up the river's east bank from the bridge and through the gorge: the river hugs the
    # floor's west and north edges (down the gorge's west side, so its west bank, the town's side, ends at the gorge's
    # foot). At the head, the mill's site (T116) west of the river: a weir, a mill race along the mill's down-screen
    # (east) side, a footbridge from the river path into its yard.
    HX, HY = 232, 119                                        # the river's line down the valley's east end; the head's row
    RT = lambda x: int(RIDGE_C(x) - RIDGE_H(x))              # the ridge's top row (its north face) at x
    RB = lambda x: min(177, int(RIDGE_C(x) + RIDGE_H(x)))    # and its bottom row
    RYF = lambda x: RT(x) - 9 + round(0.8 * math.sin(x / 7.3))                       # the river along the ridge's foot
    RXE = lambda y: HX + (round(0.8 * math.sin(y / 6.1)) if y > HY + 20 else 0)     # and down the east end
    VEND = PN - 3                                            # the map's east edge (its crags from x 254)
    FLOOR = set()
    for x in range(GX - 1, VEND + 1):
        for y in range(HY, RB(x) + 1):
            if (x <= GX + 8 and y >= RYF(x) - 1) or (GX + 8 < x < HX and RYF(x) - 1 <= y <= RT(x)) \
                    or (x >= RXE(y) - 1 and y <= RT(x)) or (HX - 15 <= x <= HX - 2 and y <= HY + 19):
                FLOOR.add((x, y))
    for (x, y) in FLOOR:
        if GD[y][x] != "~":
            sg(x, y, "meadow" if y < 160 else ".", "")
    RIVER = ([(HX, HY - 1)] + [(RXE(y), y) for y in range(HY + 1, RYF(HX), 2)] + [(x, RYF(x)) for x in range(HX, GX, -2)]
             + [(GX, y) for y in range(RYF(GX), RB(GX) + 2, 2)]
             + [(GX - 2, 185), (GX - 4, 198), (GX - 6, 212), (171, 224), (171, 234), (171, SHORE(171) + 3)])
    line(RIVER, lambda px, py: disc(px, py, 1.7, "~", ""))
    for y in range(HY - 4, 178):                             # the band of crags round the floor (the ridge's own below)
        for x in range(GX - 5, VEND + 1):
            if (x, y) not in FLOOR and y <= RB(x) and GD[y][x] != "~" and \
                    any((x + a, y + b) in FLOOR for a in range(-3, 4) for b in range(-3, 4)):
                sg(x, y, None, "^")
    for y in range(227, 230):                                # the coast road's bridge (town.py EAST_ROAD's rows)
        for x in range(168, 180):
            if GD[y][x] == "~":
                sg(x, y, "#", "")
    for y in range(HY + 2, HY + 11):                         # the mill race: off the river at the weir, down the mill's
        sg(HX - 4, y, "~", ""); sg(HX - 3, y, "~", "")       # east side, back into the river before the yard
    sg(HX - 2, HY + 2, "~", ""); sg(HX - 2, HY + 10, "~", "")
    # (T116: the weir across the river where the race leaves it is render_rocks.py's weir over the water: VALLEY_ROCKS)
    for y in range(HY + 12, HY + 15):                        # the footbridge from the river path into the yard
        for x in range(HX - 2, HX + 3):
            if GD[y][x] == "~":
                sg(x, y, "#", "")
    MILL = (HX - 12, HY + 2, HX - 5, HY + 9)                 # the mill's site (x0, y0, x1, y1): T116 builds the mill on it
    YARD = (HX - 14, HY + 11, HX - 2, HY + 16)               # its yard, open, the path through it
    MILLC = (HX - 8, HY + 12)                                # the walks' end: the yard, before the mill's door
    PATH = ([(174, 228), (175, 216), (177, 202), (180, 188), (GX + 5, RB(GX) + 2), (GX + 5, RT(GX) - 3)]
            + [(x, RT(x) - 3) for x in range(GX + 9, HX + 5, 4)] + [(HX + 5, y) for y in range(RT(HX + 5) - 5, HY + 14, -4)]
            + [(HX + 5, HY + 14), (HX + 2, HY + 13), (HX - 9, HY + 13)])
    line(PATH, lambda px, py: disc(px, py, 1.4, ",", "", only=lambda x, y: GD[y][x] not in "~#"))     # ~3 tiles wide
    for y in range(YARD[1], YARD[3] + 1):                    # the yard: packed earth, a cleared pad before the site
        for x in range(YARD[0], YARD[2] + 1):
            if GD[y][x] not in "~#":
                sg(x, y, ",", "")
    # ---- features, scattered outside the town
    def free(x, y):
        return inb(x, y) and 4 < x < PN - 4 and OB[y][x] == "" and GD[y][x] not in "~,#f_" and not in_town(x, y)
    # roads and tracks first (so scatter keeps off them), bridges after the river
    def stamp(px, py, r=1.0):
        disc(px, py, r, ",", "", only=lambda x, y: GD[y][x] not in "~#f" and OB[y][x] in ("", "tree"))
    B1, B2 = 150, 48
    for bx, kind in ((B1, "#"), (B2, "#")):
        for x in range(bx - 1, bx + 2):
            for y in range(RY(bx) - 4, RY(bx) + 5):
                if GD[y][x] == "~":
                    sg(x, y, kind, "")
    GATE = (TOWN[0] + 19, TOWN[1] + 42)
    WARR, HOLL = (198, 82), (12, 12)                   # dungeon mouths (tuned below for the walks)
    ROADS = [
        [(150, 179), (150, 160), (150, RY(150)), (158, 118), (172, 110), (191, 101), (194, 92), (197, 86), WARR],     # the road
        [(191, 97), (150, 94), (110, 92), (80, 93), (60, 92), (40, 70), (22, 40), (14, 22), HOLL],                    # Hollow track
        [(90, 200), (70, 190), (50, 178), (45, 168), (46, 150), (B2, RY(B2)), (52, 120), (56, 108)],                  # west track
        [(TOWN[0] + 57, TOWN[1] + 55), (174, 228), (190, 222), (205, 205), (208, 188), (206, 176)],                      # east track (T115: to the watchtower)
        [(198, 82), (205, 62), (212, 46), (206, 40)],                                                                    # to the burnt mill
        [(130, 91), (128, 60), (127, 30), (128, 12)],                                                                    # to the rockfall
        [(92, 92), (84, 75), (82, 66)],                                                                                  # to the cairn
    ]
    for pts in ROADS:
        line(pts, stamp)
    # Ember's country: burnt copses and fox earths
    for y in range(8, 98):
        for x in range(112, 250):
            if free(x, y) and nz(x, y, 1) > 1.2 and pr.random() < 0.34:
                sg(x, y, None, "burnt")
    for _ in range(18):
        for t in range(200):
            x, y = pr.randrange(120, 240), pr.randrange(18, 90)
            if free(x, y) and math.hypot(x - WARR[0], y - WARR[1]) < 55 and not any(OB[y + b][x + a] for a in (-1, 0, 1) for b in (-1, 0, 1)):
                sg(x, y, None, "earth"); break
    # Hollow's country: pine wood, barrows, standing stones
    for y in range(8, 98):
        for x in range(4, 112):
            if free(x, y) and GD[y][x] == "frost" and pr.random() < 0.28:
                sg(x, y, None, "fpine")
    barrows = []
    for _ in range(600):
        x, y = pr.randrange(6, 110), pr.randrange(10, 96)
        if all(free(x + a, y + b) for a in (0, 1) for b in (0, 1)) and GD[y][x] == "moor" and all(math.hypot(x - u, y - v) > 8 for u, v in barrows):
            barrows.append((x, y))
            for a in (0, 1):
                for b in (0, 1):
                    sg(x + a, y + b, None, "barrow")
    for cx, cy in [(34, 24), (86, 40), (20, 70)]:
        for k in range(7):
            a = k / 7 * 2 * math.pi
            x, y = round(cx + 4 * math.cos(a)), round(cy + 4 * math.sin(a))
            if free(x, y):
                sg(x, y, None, "stone")
    # the salt marsh: pools and the Saltbinders' seal shrines
    for y in range(196, 244):
        for x in range(168, 222):
            if free(x, y) and GD[y][x] == "marsh" and nz(x, y, 2) > 1.0 and pr.random() < 0.5:
                sg(x, y, None, "pool")
    SHRINES = [(182, 214), (196, 224), (190, 206), (210, 220), (200, 236)]
    for x, y in SHRINES:
        disc(x, y, 2, None, "", only=lambda a, b: GD[b][a] != "~")
        for a in (0, 1):
            for b in (0, 1):
                sg(x + a, y + b, None, "shrine")
    # oak woods (west) and sparse trees elsewhere
    for y in range(8, 244):
        for x in range(4, 250):
            if not free(x, y) or y < 100 and x >= 112 or y < 100:
                continue
            if x < 88 and y > 178 and nz(x, y, 7) > 0.4:
                dens = 0.30
            elif 100 <= y < 160 and nz(x, y, 5) > 1.6:
                dens = 0.2
            else:
                dens = 0.006
            if pr.random() < dens:
                sg(x, y, None, "oak")
    # landmarks (about every 40 tiles): numbered on the picture
    LM = [("Ruined watchtower", 206, 170), ("The Lone Oak", 72, 148), ("Wreck of the Grey Margaret", 58, 243),
          ("Cairn on the Downs", 82, 66), ("Gibbet at the crossroads", 164, 114), ("Ring of standing stones", 34, 24),
          ("The burnt mill", 206, 40), ("Great seal shrine", 190, 220), ("Rockfall pass", 128, 10),
          ("Ford stone", 205, RY(205) - 6), ("Fisher's cairn", 120, 240), ("Last light (east wreck)", 226, 243)]
    for _, x, y in LM:
        disc(x, y, 1.2, None, "", only=lambda a, b: GD[b][a] not in "~")
        if GD[y][x] not in "~":
            sg(x, y, None, "landmark")
    # keep both mouths and the gate clear
    for (x, y) in (WARR, HOLL):
        disc(x, y, 2.5, None, "", only=lambda a, b: GD[b][a] != "~")
        sg(x, y, None, "mouth")
    for y in range(MILL[1], YARD[3] + 1):                    # T115: the mill's site and its yard stay open (T116)
        for x in range(YARD[0], YARD[2] + 1):
            if GD[y][x] not in "~#":
                sg(x, y, None, "")

    # ---- A*: walking distance from the north gate (8 directions, one step a tile, no corner cutting)
    def walk(x, y):
        if not inb(x, y) or GD[y][x] == "~":
            return False
        o = OB[y][x]
        return o == "" or (o not in NEWSOLID and o not in SOLID_NEAR)
    def astar(a, b):
        h = lambda p: max(abs(p[0] - b[0]), abs(p[1] - b[1]))
        pq, g, prev = [(h(a), 0, a)], {a: 0}, {}
        while pq:
            _, d, cur = heapq.heappop(pq)
            if cur == b:
                path = [cur]
                while cur in prev:
                    cur = prev[cur]; path.append(cur)
                return d, path[::-1]
            if d > g.get(cur, 1e9):
                continue
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    n = (cur[0] + dx, cur[1] + dy)
                    if (dx or dy) and walk(*n) and (not (dx and dy) or (walk(cur[0] + dx, cur[1]) and walk(cur[0], cur[1] + dy))):
                        if d + 1 < g.get(n, 1e9):
                            g[n] = d + 1; prev[n] = cur
                            heapq.heappush(pq, (d + 1 + h(n), d + 1, n))
        return None, []
    nearest = lambda p: min(((x, y) for y in range(p[1] - 6, p[1] + 7) for x in range(p[0] - 6, p[0] + 7) if walk(x, y)),
                            key=lambda q: abs(q[0] - p[0]) + abs(q[1] - p[1]))
    start = nearest((GATE[0], GATE[1] - 1))
    dW, pathW = astar(start, nearest(WARR))
    dH, pathH = astar(start, nearest(HOLL))
    print("walk from the north gate %s: Warrens mouth %s = %s tiles (%.0f s), Hollow Deep mouth %s = %s tiles (%.0f s)"
          % (start, WARR, dW, (dW or 0) * 0.18, HOLL, dH, (dH or 0) * 0.18))



if GAME:                                  # T92: the town is tools/town.py's hand-written list (T64b's six layers went)
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import town as TOWN_LIST
    T = [row[:] for row in G] + [["~"] * N for _ in range(TOWN_LIST.SOUTH)]   # T100: the sea the province grew south
    BLD, KIT = TOWN_LIST.stamp(T)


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
           "meadow": ".", "heath": "%", "moor": "-", "frost": "_", "marsh": "&"}   # T67: heath, mud, frost grass
    OCH = {"^": "^", "oak": "T", "burnt": "{", "fpine": "P", "barrow": "z", "stone": "?", "shrine": "f",
           "rockfall": "r", "landmark": "r", "earth": "a"}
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
    kept = set()                                  # the burnt copses' stumps: 2 tiles apart at least
    for y in range(PN):
        for x in range(PN):
            if big[y][x] == "{":
                if (x - 1, y) in kept or (x, y - 1) in kept or (x - 1, y - 1) in kept or (x + 1, y - 1) in kept:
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
            (HOLL, "F", "E", "}", 0, [("crag_c", (-6, -3)), ("crag_d", (12, -11))])):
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
        if mouth == "D":                             # the mill road round the east face, and the crags along the top's back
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
                  (MX + 6, MY + 8, "k", "and crates and a barrel beside them, by the race"),
                  (MX + 8, MY + 9, "l", "a lamp where the footbridge lands: the way in at night, the wheel in its light")]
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
    gates = [(TOWN[0] + x, TOWN[1] + y) for y in range(N) for x in range(N) if G[y][x] == "d"]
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
    def band(x, y):
        d = dist.get((x, y), 0)
        g_ = GD[y][x]
        if d <= 60:
            return ["fox", "bramble"], 6, 25.0, 0.06
        if g_ == "marsh":
            return ["drowned"], 8, 30.0, 0.10
        if g_ in ("moor", "frost"):
            return ["skeleton", "gloom", "barrow"], 9, 35.0, 0.15
        return ["ashen", "skeleton"], 8, 30.0, 0.10
    def lone(x, y, r):    # every tile of the area is floor, walkable, 12 clear of every town gate and off the town (T92)
        return dist.get((x, y)) is not None and not (TOWN[0] - r <= x < TOWN[0] + 60 + r and TOWN[1] + 40 - r <= y) and all(math.hypot(x - gx_, y - gy_) >= 12 + r for gx_, gy_ in gates) \
            and all(math.hypot(x - mx, y - my) >= 12 for mx, my in (WARR, HOLL)) and big[y][x] in ".,=_:%&$*-" \
            and math.hypot(x - MILLC[0], y - MILLC[1]) >= 16 + r     # T115: the mill's site stays a place, not a hunting ground
    # the lists round each mouth are the densest (Mir's mouths were busy)
    for (mx, my), kk in ((WARR, ["ashen", "skeleton"]), (HOLL, ["gloom", "barrow", "skeleton"])):
        for i in range(3):
            for _try in range(400):
                x, y = mx + spr.randint(-16, 16), my + spr.randint(2, 20)
                if 0 <= x < PN and 0 <= y < PN and dist.get((x, y)) is not None and big[y][x] in ".,=_:%&$*-" \
                        and math.hypot(x - mx, y - my) >= 7 and all(math.hypot(x - l["at"][0], y - l["at"][1]) >= 11 for l in lists):
                    lists.append({"at": (x, y), "r": 6, "kind": kk[i % len(kk)], "count": 12, "respawn": 30.0, "elite": 0.15})
                    break
    vx, vy = HX + 12, RT(HX + 12) - 18        # T115: a list in the valley, like the meadows', in its broad east end (room to fight)
    kk, cnt, resp, el = band(vx, vy)
    lists.append({"at": (vx, vy), "r": 6, "kind": kk[0], "count": cnt, "respawn": resp, "elite": el})
    for want, test in ((8, lambda d, g_: d <= 60), (14, lambda d, g_: d > 60 and g_ in ("meadow", "heath")),
                       (6, lambda d, g_: d > 60 and g_ == "marsh"), (8, lambda d, g_: d > 60 and g_ in ("moor", "frost"))):
        n_ = 0
        for _try in range(20000):
            if n_ >= want:
                break
            x, y = spr.randrange(8, PN - 8), spr.randrange(8, 244)
            if not test(dist.get((x, y), 0), GD[y][x]) or not lone(x, y, 6):
                continue
            if any(math.hypot(x - l["at"][0], y - l["at"][1]) < 16 for l in lists):
                continue
            kk, cnt, resp, el = band(x, y)
            lists.append({"at": (x, y), "r": 6, "kind": kk[len(lists) % len(kk)], "count": cnt, "respawn": resp, "elite": el})
            n_ += 1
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
    for x, y in coast:
        big[y][x] = "_"
    print("coast: %d tiles of grass by the sea now sand" % len(coast))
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

    BEACH_R, BEACH_DEEP = 24, 10.0      # how far along the shore the beach widens either side of her; how much deeper at her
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
                                0 <= t[0] < PN and 0 <= t[1] < PH:
                            d_sea[t] = d_sea[(cx, cy)] + 1
                            nxt.append(t)
            todo = nxt
        laid = 0
        for x, y in box:
            along = abs((x - zx) - (y - zy)) / 2 ** 0.5        # along the shore (it runs across the screen here)
            taper = max(0.0, 1 - (along / BEACH_R) ** 2)
            rag = 0.5 + 0.5 * math.sin(along * 0.45 + ph[0]) * math.sin(along * 0.17 + ph[1])
            deep = 1 + BEACH_DEEP * taper * (0.75 + 0.5 * rag) + wrng.uniform(-0.7, 0.7)
            if d_sea.get((x, y), 99) <= deep and big[y][x] in ".%-&TPbj!{":
                big[y][x] = "_"
                laid += 1
        hull = {"sea": 0, "land": 0}
        for dy in range(-8, 9):
            for dx in range(-8, 9):
                side = under_hull(dx, dy)
                if side and (dx, dy) != (0, 0) and 0 <= zx + dx < PN and 0 <= zy + dy < PH:
                    big[zy + dy][zx + dx] = "~" if side == "sea" else "]"
                    hull[side] += 1
        print("%s (%d, %d): %d tiles of beach laid; under her hull %d tiles of sea, %d of sand" %
              (n, zx, zy, laid, hull["sea"], hull["land"]))
    # checks: from the start every mouth and return point can be walked to (4 neighbours, so corners can't hide a gap)
    sx, sy = next((x, y) for y in range(PN) for x in range(PN) if big[y][x] == "S")
    okc = set(".,:_=+123456789JDFREK") | set("GvuMQqSd09;")
    seen, todo = {(sx, sy)}, [(sx, sy)]
    while todo:
        cx, cy = todo.pop()
        for nx, ny in ((cx + 1, cy), (cx - 1, cy), (cx, cy + 1), (cx, cy - 1)):
            if 0 <= nx < PN and 0 <= ny < PH and (nx, ny) not in seen and big[ny][nx] in okc:
                seen.add((nx, ny))
                todo.append((nx, ny))
    for c in "DFRE":
        at = [(x, y) for y in range(PH) for x in range(PN) if big[y][x] == c]
        assert len(at) == 1 and at[0] in seen, "marker %s %s not reachable from the start" % (c, at)
        print("  marker", c, at[0])
    print("trees kept:", sum(r.count("T") + r.count("P") for r in big))
    # ================================================================ T162: Saltmere's heights (elevation.gd)
    # The land rises inland in tiers (owner, 2026-12-21: the heights first, so nothing laid on the land is laid twice): the
    # coast's lowland and the town 0-2 m; behind the ridge the meadows and, cut below them, the valley's floor, a few
    # metres up; behind the scarp the barrow moor and Ember's heath, ~25 m at the north edge. Each band of '^' is the step
    # between two tiers: its blocks stand at the floor in front of them (world.gd front_lift), 2 m high, the land behind
    # them higher (a face toward the camera: the blocks, a bank of the land's own ground over them); between the steps the
    # land rolls. Water runs downhill: each river's level falls from its source to the sea (never rising) and lies LIP under
    # its banks, the weir a step of WEIR_M; the marsh's pools in hollows. The town's stamp is flat at 0 m, the land rising
    # from it; every piece (the mill and its yard, the weir, the mouths' hills, barrows, shrines, the tower, every tree and
    # prop) on a flat pad (T161). elevation.gd's rules: tiles beside the sea at 0 m, no rise toward +x or +y over CAP_M a tile.
    from gym_hills import ss, ALPHA, CAP_M
    LIP, WEIR_M, CUT = 0.4, 0.5, 2.0
    BLOCKCH = set("Hn^CLIi")                                  # data/maps.gd "blocks" (front_lift passes over them)
    PROPCH = set("TPbolkycZrj!{?<AUpYte@(/")                  # its "props"
    STRUCTCH = set("mzf>")                                    # and its "structures"
    nb8 = [(a, b) for a in (-1, 0, 1) for b in (-1, 0, 1) if a or b]
    okt = lambda x, y: 0 <= x < PN and 0 <= y < PH
    in_stamp = lambda x, y: TOWN[0] <= x < TOWN[0] + N and y >= TOWN[1]
    stamp_d = lambda x, y: max(TOWN[0] - x, x - (TOWN[0] + N - 1), TOWN[1] - y, 0)
    FLOORS = set(FLOOR)

    def ramp(y, front, back):                                 # 0 at a band's front (south) and before it, 1 at its back
        return min(1.0, max(0.0, (front - y) / max(1, front - back)))

    def terrain(x, y):
        yy = min(y, PN - 1)
        d = SHORE(x) - yy                                     # tiles inland of the water line
        rt, rb, sc = RT(x), RB(x), SCARP(x)
        kr, ks = ramp(y, rb + 1, rt), ramp(y, sc + 3, sc - 3)   # (the scarp's over 6 rows: the Gap's road)
        h = 1.2 * ss(0, 55, d)                                # the lowland
        h += 2.2 * kr                                         # the ridge's step
        h += 4.0 * min(1.0, max(0.0, (rt - y) / max(1, rt - sc - 2)))      # the meadows, rising to the scarp's foot
        h += 3.0 * ks                                         # the scarp's step
        h += 14.0 * ss(sc - 2, 8, y)                          # the moor and the heath, rising to the north edge
        if (x, y) in FLOORS:
            h -= CUT * kr                                     # the valley's floor, cut below the meadows round it
        u, v = x - y, x + y                                   # the land rolls (gym_hills' noise), more on the tops
        roll = math.sin(u / 15 + 0.7) * math.sin(v / 11 + 1.3) + 0.5 * math.sin(x / 23 + 2.1) * math.sin(y / 17)
        amp = (0.5 + 1.0 * kr + 1.5 * ks) * (0.4 if ground_of(x, yy) == "marsh" else 1.0)
        h += amp * roll * ss(2, 22, d)
        return max(0.0, h) * ss(0, 10, stamp_d(x, y))         # the town's stamp at 0 m, the land rising from it

    T_ = [[terrain(x, y) for x in range(PN)] for y in range(PH)]
    H = [r[:] for r in T_]
    ch_ = lambda x, y: big[y][x]
    water = {(x, y) for y in range(PH) for x in range(PN) if big[y][x] == "~"}
    sea, todo = set(), [(x, PH - 1) for x in range(PN) if (x, PH - 1) in water]
    sea.update(todo)
    while todo:                                               # the sea: the water joined to the map's south edge
        cx, cy = todo.pop()
        for nx, ny in ((cx + 1, cy), (cx - 1, cy), (cx, cy + 1), (cx, cy - 1)):
            if (nx, ny) in water and (nx, ny) not in sea:
                sea.add((nx, ny)); todo.append((nx, ny))
    is_land = lambda x, y: okt(x, y) and big[y][x] not in BLOCKCH and big[y][x] != "~" and big[y][x] != "+"
    # ---- the rivers: flow distance from the sea through the water and the bridges' planks
    flow = (water - sea) | {(x, y) for y in range(PH) for x in range(PN) if big[y][x] == "+" and not in_stamp(x, y)}
    fd, todo = {}, [w for w in sea if any((w[0] + a, w[1] + b) in flow for a, b in nb8)]
    for w in todo:
        fd[w] = 0
    while todo:
        nxt = []
        for cx, cy in todo:
            for a, b in nb8:
                n_ = (cx + a, cy + b)
                if n_ in flow and n_ not in fd:
                    fd[n_] = fd[(cx, cy)] + 1; nxt.append(n_)
        todo = nxt
    river = {w for w in flow if w in fd}
    lvl = {}
    for w in sorted(river, key=lambda q: -fd[q]):            # from the sources down: never above the banks less LIP,
        tg = [T_[w[1] + b][w[0] + a] - LIP for a in range(-3, 4) for b in range(-3, 4)   # never above the water upstream
              if is_land(w[0] + a, w[1] + b) and big[w[1]][w[0]] != "+"]
        up = [lvl[n_] for n_ in ((w[0] + a, w[1] + b) for a, b in nb8) if n_ in lvl and fd[n_] > fd[w]]
        cand = ([min(tg)] if tg else []) + up
        lvl[w] = min(cand) if cand else None
    for w in sorted(river, key=lambda q: fd[q]):              # a source with no bank in reach takes the water below it
        if lvl[w] is None:
            lvl[w] = max([lvl[n_] for n_ in ((w[0] + a, w[1] + b) for a, b in nb8) if lvl.get(n_) is not None] or [0.0])
    wb = [(k, v) for k, v in VALLEY_ROCKS.items() if v == "weir"]
    feet_ = TOWN_LIST.rock_feet()
    if wb:                                                    # the weir: the water below it WEIR_M under the water above
        (wx0, wy0), _ = wb[0]
        ww, wd = feet_["weir"][0], feet_["weir"][1]
        box = [(x, y) for y in range(wy0, wy0 + wd) for x in range(wx0, wx0 + ww) if (x, y) in river]
        up_l, fw = min(lvl[w] for w in box), min(fd[w] for w in box)
        for w in sorted(river, key=lambda q: -fd[q]):
            if fd[w] < fw:
                lvl[w] = min(lvl[w], up_l - WEIR_M,
                             *[lvl[n_] for n_ in ((w[0] + a, w[1] + b) for a, b in nb8) if n_ in lvl and fd[n_] > fd[w]])
    for w in river:
        lvl[w] = max(0.0, lvl[w])
        H[w[1]][w[0]] = lvl[w]
    # ---- the marsh's pools (water the sea and the rivers don't reach): in hollows, under the lowest land round them
    pools = water - sea - river
    for x, y in pools:
        ring_ = [T_[y + b][x + a] for a, b in nb8 if is_land(x + a, y + b)]
        H[y][x] = max(0.0, (min(ring_) if ring_ else T_[y][x]) - 0.3)
    # ---- the banks: the land by a river LIP over its water, rising from it as a valley's sides to the land's own height
    dr, srcl, todo = {}, {}, []
    for w in river:
        for a, b in nb8:
            n_ = (w[0] + a, w[1] + b)
            if (is_land(*n_) or n_ in flow) and n_ not in river and not in_stamp(*n_) and n_ not in water:
                if n_ not in dr or lvl[w] < srcl[n_]:
                    dr[n_], srcl[n_] = 1, lvl[w]
                    todo.append(n_)
    while todo:
        nxt = []
        for cx, cy in todo:
            if dr[(cx, cy)] >= 24:
                continue
            for a, b in nb8:
                n_ = (cx + a, cy + b)
                if is_land(*n_) and n_ not in dr and not in_stamp(*n_):
                    dr[n_], srcl[n_] = dr[(cx, cy)] + 1, srcl[(cx, cy)]
                    nxt.append(n_)
        todo = nxt
    for (x, y), k in dr.items():
        lv = srcl[(x, y)]
        rise = 0.3 * (k - 1) + 0.04 * (k - 1) ** 2
        if T_[y][x] >= lv + LIP:
            H[y][x] = lv + LIP + min(T_[y][x] - lv - LIP, rise)
        elif k == 1:                                          # (only the bank itself is raised to it; land that falls
            H[y][x] = lv + LIP                                # away from a river, as a pass down the ridge, keeps its own)
    # ---- the sea's edge and the town at 0 m
    fixed = set(sea) | {(x, y) for y in range(PH) for x in range(PN) if in_stamp(x, y)}
    for x, y in list(fixed):
        H[y][x] = 0.0
    for y in range(PH):
        for x in range(PN):
            if (x, y) not in water and any((x + a, y + b) in sea for a, b in nb8):
                H[y][x] = 0.0
                fixed.add((x, y))
    # ---- pads (T161): each piece's footprint and a tile round it at one height. The mouths' hills (their pieces, the
    # top behind the faces) at the floor before the cave, blended into the land over 8 tiles; the weir at the water
    # above it; the mill with its race and yard at the yard's height (the river beside them keeps its own); every prop,
    # barrow, shrine and the tower at the mean of its ring (rings that touch share one pad)
    def setpad(cells, h):
        for c in cells:
            if okt(*c) and c not in fixed:
                H[c[1]][c[0]] = h
        fixed.update(c for c in cells if okt(*c))
    boxes = []
    for (mx_, my_) in (WARR, HOLL):
        own = [(k, v) for k, v in MOUTHS.items() if abs(k[0] - mx_) < 30 and abs(k[1] - my_) < 30]
        x0 = min(k[0] for k, v in own); y0 = min(k[1] for k, v in own)
        x1 = max(k[0] + feet_[v][0] - 1 for k, v in own); y1 = max(k[1] + feet_[v][1] - 1 for k, v in own)
        hp = H[my_ + 2][mx_]
        for y in range(y0 - 9, y1 + 10):
            for x in range(x0 - 9, x1 + 10):
                if okt(x, y) and (x, y) not in fixed and big[y][x] != "~":
                    e = max(x0 - x, x - x1, y0 - y, y - y1, 0)
                    H[y][x] += (hp - H[y][x]) * (1.0 - ss(3, 11, e))
        setpad([(x, y) for y in range(y0 - 3, y1 + 4) for x in range(x0 - 3, x1 + 4)], hp)   # (the road round its face on it)
        boxes += [("mouth " + v, (k[0], k[1], k[0] + feet_[v][0] - 1, k[1] + feet_[v][1] - 1)) for k, v in own]
    if wb:
        setpad([(x, y) for y in range(wy0 - 1, wy0 + wd + 1) for x in range(wx0 - 1, wx0 + ww + 1)], up_l)
        for y in range(wy0 - 1, wy0 + wd + 1):            # (its pad leaves no lip: dirt where turf met the water there,
            for x in range(wx0 - 1, wx0 + ww + 1):        # the Geographer, draft 1)
                if big[y][x] == "." and any((x + a, y + b) in water for a, b in nb8):
                    big[y][x] = ","
        boxes.append(("weir", (wx0, wy0, wx0 + ww - 1, wy0 + wd - 1)))
    mb = (YARD[0], MILL[1] - 1, YARD[2], YARD[3])
    hp = H[MILLC[1]][MILLC[0]]
    setpad([(x, y) for y in range(mb[1] - 1, mb[3] + 2) for x in range(mb[0] - 1, mb[2] + 2)
            if (mb[0] <= x <= mb[2] and mb[1] <= y <= mb[3] and big[y][x] != "+") or (x, y) not in river], hp)
    boxes.append(("mill", (MX, MY, MX + 6, MY + 7)))
    hard = set(fixed)                                         # the town, the sea's edge, the mouths, the weir, the mill
    planks = [(x, y) for y in range(PH) for x in range(PN) if big[y][x] == "+" and not in_stamp(x, y)]
    for _ in range(40):                                       # a bridge's planks ramp from one bank to the other
        for x, y in planks:
            hs = [H[y + b][x + a] for a, b in nb8 if okt(x + a, y + b) and big[y + b][x + a] not in "~" and big[y + b][x + a] not in BLOCKCH]
            if hs:
                H[y][x] = sum(hs) / len(hs)
    pieces_ = []                                            # props and structures outside the town: one box each
    seen_ = set()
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
    for b in pieces_:                                         # (one pad each, its own height: a pad shared by a burnt
        cells = [(x, y) for y in range(b[1] - 1, b[3] + 2) for x in range(b[0] - 1, b[2] + 2)   # copse's stumps, 2 apart,
                 if okt(x, y) and (x, y) not in water and big[y][x] != ","]   # sat a metre or two off the slope and
                                                              # the road beside it; a road keeps the land's own)
        hs = [H[y][x] for x, y in cells if (x, y) in fixed] or [H[y][x] for x, y in cells]
        setpad(cells, sum(hs) / len(hs))
        boxes.append(("prop", b))
    # ---- no fold: a rise toward +x or +y of CAP_M a tile at most (land down-screen of a pad comes down to it), then
    # land up-screen of a pad too low for it raised to it (gym_hills.level's two passes)
    def no_fold(keep):
        for y in range(PH):
            for x in range(PN):
                if (x, y) not in keep:
                    H[y][x] = min(H[y][x], (H[y - 1][x] + CAP_M) if y else 99.0, (H[y][x - 1] + CAP_M) if x else 99.0)
        for y in range(PH - 1, -1, -1):
            for x in range(PN - 1, -1, -1):
                if y and (x, y - 1) not in keep:
                    H[y - 1][x] = max(H[y - 1][x], H[y][x] - CAP_M)
                if x and (x - 1, y) not in keep:
                    H[y][x - 1] = max(H[y][x - 1], H[y][x] - CAP_M)
    no_fold(fixed)
    no_fold(hard)            # where two props' pads meet on a slope, the fold goes before the pad's last centimetres
    # ---- the blocks: each at the floor in front of it (world.gd front_lift: the first floor down +y or along +x), raised
    # no more than its own 2 m where a floor behind it would otherwise fold (a block's height only bends the ground's
    # corners round it and ends the skirt of the land behind it, world.gd skirt)
    def front(x, y):
        for k in range(10):
            for tx, ty in ((x, y + k), (x + k, y)):
                if tx < PN and ty < PH and big[ty][tx] not in BLOCKCH and big[ty][tx] != " ":
                    return H[ty][tx]
        return H[y][x]
    blocks_ = [(x, y) for y in range(PH) for x in range(PN) if big[y][x] in BLOCKCH and not in_stamp(x, y)]
    base_ = {}
    for x, y in blocks_:
        base_[(x, y)] = front(x, y)
    for x, y in blocks_:     # its face runs down (world.gd build_block) to the top of the box in front of it or the floor
        down = [base_[(x, y)]]                                # there, whichever is lower: no gap under a box on a step
        for a, b in ((1, 0), (0, 1)):
            if okt(x + a, y + b):
                down.append(base_[(x + a, y + b)] + 2.0 if (x + a, y + b) in base_ else H[y + b][x + a])
        H[y][x] = max(0.0, min(down))
    # ---- what it came to
    folds = sum(1 for y in range(PH) for x in range(PN) for a, b in ((1, 0), (0, 1))
                if okt(x + a, y + b) and H[y + b][x + a] - H[y][x] > CAP_M + 1e-6 and big[y][x] not in BLOCKCH
                and big[y + b][x + a] not in BLOCKCH)        # (between grounds: a crag tile is low on purpose, above)
    rise_w = sum(1 for w in river for n_ in ((w[0] + a, w[1] + b) for a, b in nb8)
                 if n_ in river and fd[n_] < fd[w] and H[n_[1]][n_[0]] > H[w[1]][w[0]] + 1e-6 and big[n_[1]][n_[0]] == "~"
                 and big[w[1]][w[0]] == "~" and n_ not in fixed and w not in fixed)
    lips = [H[y][x] - min(H[w[1]][w[0]] for w in ((x + a, y + b) for a, b in nb8) if w in river)
            for (x, y), k in dr.items() if k == 1 and big[y][x] not in "+" and (x, y) not in fixed]
    roads = [abs(H[y + b][x + a] - H[y][x]) for y in range(PH) for x in range(PN) if big[y][x] == "," and not in_stamp(x, y)
             for a, b in ((1, 0), (0, 1)) if okt(x + a, y + b) and big[y + b][x + a] in ",+"]
    bad_pads = [(n_, b, round(max(hs) - min(hs), 2)) for n_, b in boxes
                for hs in [[H[y][x] for y in range(b[1] - 1, b[3] + 2) for x in range(b[0] - 1, b[2] + 2) if okt(x, y)]]
                if max(hs) - min(hs) > 0.05]
    print("T162 heights: highest %.1f m; folds %d; water rising downstream %d; banks %d, lip %.2f-%.2f m (%d under 0.3); "
          "roads' steepest step %.2f m a tile; pieces not on a flat pad %d of %d %s"
          % (max(max(r) for r in H), folds, rise_w, len(lips), min(lips), max(lips), sum(1 for l in lips if l < 0.3),
             max(roads), len(bad_pads), len(boxes), bad_pads[:6]))
    for nm, (x, y) in (("the town gate", GATE), ("the mill's yard", MILLC), ("the Warrens' mouth", WARR),
                       ("the Hollow Deep's mouth", HOLL), ("the meadows (Lone Oak)", (72, 148)), ("the cairn", (82, 66))):
        print("  %-24s %s %.1f m" % (nm, (x, y), H[y][x]))
    enc = lambda h: ALPHA[min(4095, max(0, int(round(h * 100)))) // 64] + ALPHA[min(4095, max(0, int(round(h * 100)))) % 64]
    rows = ["".join(r) for r in big]
    with open(OUT if WRITE else os.devnull, "w") as f:
        f.write("# Generated by tools/gen_world.py: the Saltmere province (256 wide, 280 deep: T65, T100). The town is the 80x80 at TOWN (88, 176).\n")
        f.write("# Legend: see tools/gen_world.py and the \"saltmere\" entry in data/maps.gd.\n")
        f.write("const ROWS := [\n")
        for r in rows:
            f.write('\t"%s",\n' % r)
        f.write("]\n")
        f.write("# T162: the land's heights (elevation.gd): two characters a tile, ALPHA's index * 64 + the next one's, centimetres\n")
        f.write("const HEIGHTS := [\n")
        for r in H:
            f.write('\t"%s",\n' % "".join(enc(h) for h in r))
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
        for (kx, ky), pid in sorted(MOUTHS.items()) + sorted(VALLEY_ROCKS.items()):   # T107: the dungeons' mouths; T116: the weir
            f.write('\tVector2i(%d, %d): "%s",\n' % (kx, ky, pid))
        f.write("}\n")
    counts = {}
    for r in rows:
        for c in r:
            counts[c] = counts.get(c, 0) + 1
    print("wrote" if WRITE else "(--province: not written)", OUT, {k: counts[k] for k in sorted(counts)})


if GAME:              # T115: the walks on the game's rows from each of the town's gates (8 directions, no corner cutting)
    WK = set(".,:_=+%&$*-123456789JDFREK") | set("GvuMQqSd09;")
    okw = lambda x, y: 0 <= x < PN and 0 <= y < PH and big[y][x] in WK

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
    TARGETS = [("the mill's site", MILLC), ("the Warrens' mouth", marks["D"]), ("the Hollow Deep's mouth", marks["F"])]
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
    assert 150 <= near_mill[0] <= 180, ("T115: the mill's site must be 165 +- 15 tiles from every gate", near_mill)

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
            if c == "." and y < PN and GD[y][x] == "meadow":
                col = (112, 154, 80)
            else:
                col = CC.get(c) or ((160, 78, 58) if c in "XxNVBwOLIiHn" else CC["."])
            hx = (H[y][min(x + 1, PN - 1)] - H[y][max(x - 1, 0)]) / 2.1        # T162: shaded by slope (elevation.gd's
            hy = (H[min(y + 1, PH - 1)][x] - H[max(y - 1, 0)][x]) / 2.1        # light, RELIEF 2.2), a line every 2 m
            nz_ = (-hx * 2.2, -hy * 2.2, 1.0)
            k = max(0.45, min(1.5, (nz_[0] * -0.134 + nz_[1] * 0.693 + 0.708) / math.sqrt(sum(q * q for q in nz_)) / 0.708))
            k *= 0.8 + 0.2 * min(1.0, H[y][x] / 25.0)
            if any(int(H[y][x] // 2) != int(H[y + b][x + a] // 2) for a, b in ((1, 0), (0, 1)) if x + a < PN and y + b < PH) \
                    and c not in "^~" and H[y][x] > 0.05:
                k *= 0.7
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
    for t, x, y in [("THE SEA", 120, 266), ("the ridge (2 passes)", 20, 172), ("the meadows' river (a tributary)", 40, 122),
                    ("the scarp", 14, 96), ("EMBER'S COUNTRY (heath)", 150, 20), ("THE HOLLOW'S COUNTRY (barrows)", 8, 8),
                    ("the Downs", 66, 60), ("cold wall", 40, 52), ("OLD OAK WOODS", 10, 200), ("SALT MARSH", 190, 200),
                    ("river meadows", 90, 112), ("sea cliffs", 4, 232), ("sea cliffs", 234, 232), ("the Gap", 172, 94),
                    ("north crags", 150, 1), ("THE RIVER VALLEY", 200, 142), ("the gorge", 188, 164), ("the river", 150, 210)]:
        label(x * S, y * S, t, f2, (240, 240, 200))
    for x, y in ((B1, RY(B1) + 4), (B2, RY(B2) + 4), (176, 231)):
        label(x * S - 10, y * S, "bridge", f2, (255, 220, 150))
    lx, ly = PN * S + 12, 10
    label(lx, ly, "SALTMERE PROVINCE  256 x 280 (T64, T115)", f1); ly += 20
    label(lx, ly, "the game's rows; 1 tile = 3 px, north up", f2, (200, 200, 200)); ly += 14
    label(lx, ly, "T162: shaded by slope, a line every 2 m; 0-%.0f m" % max(max(r) for r in H), f2, (200, 200, 200)); ly += 18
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
    label(lx, ly, "THE MILL'S SITE (T116 builds it)", f1, YEL); ly += 18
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
