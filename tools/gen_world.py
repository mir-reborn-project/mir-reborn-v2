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

PROVINCE = "--province" in sys.argv       # T64: draw the 256x256 province on paper, change no data file
TOWNPLAN = "--town" in sys.argv           # T64b: draw the town re-laid as a fishing village that grew, change no data file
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

# ------------------------------------------------------------------ things round the houses (T87)
# Own random sequence after T82b's, ground and prop characters only: A woodpile, U handcart, p hurdle
# along x, t hurdle along y, Y bench, and today's k (barrels, crates, goods), on the dirt apron tiles
# touching each of the four houses.
HOUSES = [("N", 8, 58), ("X", 8, 45), ("X", 34, 58), ("O", 22, 46)]       # char, top-left tile
PASS = set(".,:_=+123456789JDFRfgasz") | set("GvuMQqS")
SOLID_NEAR = set("XxNVOIiBwHnLWh^TPbolkyZcrjmAUptY~C")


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


def house_box(ch, x0, y0):
    """The box round the house whose top-left tile is (x0, y0): its own tiles, flooded (T64c: a neighbour of the same
    kind, as in the new town, is not counted; for today's four the same box as before)."""
    seen, todo = {(x0, y0)}, [(x0, y0)]
    while todo:
        x, y = todo.pop()
        for dx, dy in N4:
            q = (x + dx, y + dy)
            if q not in seen and get(*q) in ch:
                seen.add(q)
                todo.append(q)
    return min(p[0] for p in seen), min(p[1] for p in seen), max(p[0] for p in seen), max(p[1] for p in seen)


def pieces(tiles):
    """How many 4-connected pieces a set of tiles makes."""
    left, n = set(tiles), 0
    while left:
        todo = [left.pop()]
        n += 1
        while todo:
            x, y = todo.pop()
            for dx, dy in N4:
                if (x + dx, y + dy) in left:
                    left.discard((x + dx, y + dy))
                    todo.append((x + dx, y + dy))
    return n


def round_houses(houses, plaza):
    """T87's things round each house (char, top-left tile) by its Random(1213); plaza: where reach() starts."""
    rnd5 = random.Random(1213)
    for ch, hx, hy in houses:
        chars = {"N": "NV", "X": "Xx", "O": "O"}[ch]
        x0, y0, x1, y1 = house_box(chars, hx, hy)
        body = {(x, y) for y in range(y0, y1 + 1) for x in range(x0, x1 + 1) if get(x, y) in chars}     # T89: an L too
        doors = [(x, y) for y in range(y0, y1 + 1) for x in range(x0, x1 + 1) if get(x, y) in "Vx"]
        keep = set()                 # a door's tile, the portal in front of it and the tiles either side
        for dx_, dy_ in doors:
            for ox in (-1, 0, 1):
                for oy in (1, 2):
                    keep.add((dx_ + ox, dy_ + oy))
        if ch == "O":                # the smithy's open front stays clear
            for x in range(x0 + 1, x1):
                keep.update({(x, y1 + 1), (x, y1 + 2)})
        touch = lambda x, y: any((x + a, y + b) in body for a in (-1, 0, 1) for b in (-1, 0, 1))
        cand = [(x, y) for y in range(y0 - 1, y1 + 2) for x in range(x0 - 1, x1 + 2)
                if get(x, y) in ",." and not (x0 <= x <= x1 and y0 <= y <= y1) and (x, y) not in keep and touch(x, y)]
        # T89: an L's notch (inside its box, not the house): 1-2 things against its two inner walls
        notch = [(x, y) for y in range(y0, y1 + 1) for x in range(x0, x1 + 1)
                 if (x, y) not in body and get(x, y) in ",." and ((x, y - 1) in body or (x - 1, y) in body)]
        base = reach(plaza)
        for cand, lo, hi in ((cand, 3, 5), (notch, 1, 2)):
            if not cand:
                continue
            want = rnd5.randint(lo, hi)
            placed = 0
            rnd5.shuffle(cand)
            for x, y in cand:
                if placed >= want:
                    break
                # against a front (+v) wall, a back wall, a -u wall, a +u wall: the house's own tiles, so an L's notch too
                south, north = (x, y - 1) in body, (x, y + 1) in body
                west, east = (x + 1, y) in body, (x - 1, y) in body
                opts = ["k", "A", "A", "U"]
                if south and not west and not east:
                    opts += ["Y"]
                if north and not west and not east:
                    opts += ["p", "p"]
                if (west or east) and not north and not south:
                    opts += ["t"]
                c = rnd5.choice(opts)
                old = get(x, y)
                put(x, y, c)
                after = reach(plaza)
                # nothing the street reached may be cut off, and the way round the house stays open
                ok = (base - {(x, y)}) <= after
                if ok:      # T64c: the ring round the house in no more pieces than before (today's four: one piece)
                    ring_of = lambda got: {(a, b) for b in range(y0 - 2, y1 + 3) for a in range(x0 - 2, x1 + 3)
                                           if not (x0 <= a <= x1 and y0 <= b <= y1) and (a, b) in got}
                    ok = pieces(ring_of(after)) <= pieces(ring_of(base))
                if ok:
                    placed += 1
                    base = after
                else:
                    put(x, y, old)
            print("round the house at", (x0, y0), "(in the notch)" if cand is notch else "", ":", placed, "things")


round_houses(HOUSES, (18, 56))

# ------------------------------------------------------------------ output: at the end of the file (T64c: the town
# is laid out again by the T64b plan below before the rows are written)
GAME = not (PROVINCE or TOWNPLAN)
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
    PASSES = [45, 150, 208]
    for x in range(PN):
        for y in range(int(RIDGE_C(x) - RIDGE_H(x)), min(177, int(RIDGE_C(x) + RIDGE_H(x))) + 1):
            sg(x, y, ".", "^")
    # ---- river: west to east along RY, then south to the sea at x 220
    pts = [(x, RY(x)) for x in range(0, 221, 2)] + [(220 + 2 * math.sin(y / 9), y) for y in range(RY(220), SHORE(220) + 2, 2)]
    for (px, py) in pts:
        disc(px, py, 1.7, "~", "")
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
    # ---- features, scattered outside the town
    def free(x, y):
        return inb(x, y) and 4 < x < PN - 4 and OB[y][x] == "" and GD[y][x] not in "~,#f_" and not in_town(x, y)
    # roads and tracks first (so scatter keeps off them), bridges after the river
    def stamp(px, py, r=1.0):
        disc(px, py, r, ",", "", only=lambda x, y: GD[y][x] not in "~#f" and OB[y][x] in ("", "tree"))
    B1, B2, FORD = 150, 48, 205
    for bx, kind in ((B1, "#"), (B2, "#"), (FORD, "f")):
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
        [(TOWN[0] + 57, TOWN[1] + 55), (172, 228), (190, 222), (205, 205), (208, 188), (208, 170), (207, 150),
         (FORD, RY(FORD)), (200, 118), (191, 102)],                                                                      # east track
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
    LM = [("Ruined watchtower", 186, 166), ("The Lone Oak", 72, 148), ("Wreck of the Grey Margaret", 58, 243),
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

    if PROVINCE:
        from PIL import Image, ImageDraw, ImageFont
        # ---- the picture: 3 px a tile, legend on the right
        GC = {".": (88, 130, 66), ",": (166, 134, 88), ":": (165, 165, 160), "_": (222, 205, 150), "=": (112, 78, 48),
              "+": (170, 120, 70), "~": (38, 86, 140), "meadow": (112, 154, 80), "heath": (132, 92, 56), "moor": (88, 94, 80),
              "frost": (150, 172, 172), "marsh": (94, 108, 70), "#": (200, 160, 96), "f": (96, 150, 176)}
        OC = {"^": (68, 58, 54), "oak": (34, 90, 36), "burnt": (36, 28, 26), "fpine": (60, 96, 100), "barrow": (76, 60, 96),
              "stone": (210, 210, 220), "pool": (58, 100, 124), "shrine": (240, 220, 120), "rockfall": (130, 104, 80),
              "landmark": (255, 255, 255), "earth": (70, 34, 22), "mouth": (255, 0, 0),
              "W": (95, 95, 95), "h": (40, 90, 40), "T": (30, 100, 30), "P": (20, 70, 40)}
        for ch in "XOBNHIxVwinL":
            OC[ch] = (160, 78, 58)
        S = 3
        img = Image.new("RGB", (PN, PN))
        for y in range(PN):
            for x in range(PN):
                img.putpixel((x, y), OC.get(OB[y][x]) or GC.get(GD[y][x], (255, 0, 255)))
        W = PN * S + 330
        pic = Image.new("RGB", (W, PN * S), (24, 22, 20))
        pic.paste(img.resize((PN * S, PN * S), Image.NEAREST), (0, 0))
        dr = ImageDraw.Draw(pic)
        try:
            f1, f2 = ImageFont.load_default(size=12), ImageFont.load_default(size=10)
        except TypeError:
            f1 = f2 = ImageFont.load_default()
        def label(x, y, t, f=f1, col=(255, 255, 255)):
            for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                dr.text((x + ox, y + oy), t, font=f, fill=(0, 0, 0))
            dr.text((x, y), t, font=f, fill=col)
        for path, col in ((pathW, (255, 150, 30)), (pathH, (60, 230, 255))):
            dr.line([(x * S + 1, y * S + 1) for x, y in path], fill=col, width=2)
        for i, (n, x, y) in enumerate(LM, 1):
            dr.ellipse((x * S - 6, y * S - 6, x * S + 6, y * S + 6), outline=(255, 255, 255), fill=(30, 30, 30))
            label(x * S - 4 if i < 10 else x * S - 7, y * S - 6, str(i), f2)
        for (x, y), t, col in ((WARR, "THE WARRENS  %s tiles" % dW, (255, 150, 30)), (HOLL, "HOLLOW DEEP  %s tiles" % dH, (60, 230, 255))):
            dr.rectangle((x * S - 5, y * S - 5, x * S + 5, y * S + 5), fill=(255, 0, 0), outline=(255, 255, 255))
            label(x * S + 8, y * S - 6, t, f1, col)
        dr.polygon([(GATE[0] * S, GATE[1] * S - 8), (GATE[0] * S - 5, GATE[1] * S), (GATE[0] * S + 5, GATE[1] * S)], fill=(255, 0, 255))
        label(GATE[0] * S + 8, GATE[1] * S - 14, "north gate", f1, (255, 150, 255))
        label(TOWN[0] * S + 80, 236 * S, "SALTMERE", f1, (255, 230, 150))
        for t, x, y in [("THE SEA", 120, 252), ("the ridge (3 passes)", 20, 172), ("the river", 52, 128), ("the scarp", 14, 96),
                        ("EMBER'S COUNTRY (heath)", 150, 20), ("THE HOLLOW'S COUNTRY (barrows)", 8, 8), ("the Downs", 66, 60),
                        ("cold wall", 40, 52), ("OLD OAK WOODS", 10, 200), ("SALT MARSH", 176, 198), ("river meadows", 90, 112),
                        ("sea cliffs", 4, 232), ("sea cliffs", 234, 232), ("the Gap", 172, 94), ("north crags", 150, 1)]:
            label(x * S, y * S, t, f2, (240, 240, 200))
        for t, x, y in [("bridge", B1, RY(B1) + 4), ("bridge", B2, RY(B2) + 4), ("ford", FORD, RY(FORD) + 4)]:
            label(x * S - 10, y * S, t, f2, (255, 220, 150))
        lx, ly = PN * S + 12, 10
        label(lx, ly, "SALTMERE PROVINCE  256 x 256 tiles (T64)", f1); ly += 20
        label(lx, ly, "1 tile = 3 px; sun, north is up", f2, (200, 200, 200)); ly += 18
        for t, col in [("grass", GC["."]), ("meadow", GC["meadow"]), ("scorched heath", GC["heath"]), ("barrow moor", GC["moor"]),
                       ("frost-killed ground", GC["frost"]), ("salt marsh soil", GC["marsh"]), ("sand", GC["_"]), ("road / track", GC[","]),
                       ("water, sea, river", GC["~"]), ("bridge", GC["#"]), ("ford", GC["f"]), ("crag / cliff / ridge", OC["^"]),
                       ("oak", OC["oak"]), ("burnt copse tree", OC["burnt"]), ("frost-killed pine", OC["fpine"]),
                       ("barrow mound", OC["barrow"]), ("standing stone", OC["stone"]), ("marsh pool", OC["pool"]),
                       ("seal shrine", OC["shrine"]), ("fox earth", OC["earth"]), ("rockfall", OC["rockfall"]),
                       ("Saltmere town (as built)", OC["W"]), ("dungeon mouth", (255, 0, 0))]:
            dr.rectangle((lx, ly + 1, lx + 12, ly + 11), fill=col, outline=(0, 0, 0))
            label(lx + 20, ly, t, f2, (230, 230, 230)); ly += 16
        ly += 6
        label(lx, ly, "LANDMARKS (numbered on the map)", f1); ly += 18
        for i, (n, x, y) in enumerate(LM, 1):
            label(lx, ly, "%d  %s" % (i, n), f2, (230, 230, 230)); ly += 14
        ly += 8
        label(lx, ly, "WALK FROM THE NORTH GATE", f1); ly += 18
        label(lx, ly, "orange: Warrens %s tiles = %.0f s" % (dW, (dW or 0) * 0.18), f2, (255, 150, 30)); ly += 14
        label(lx, ly, "cyan: Hollow Deep %s tiles = %.0f s" % (dH, (dH or 0) * 0.18), f2, (60, 230, 255)); ly += 14
        label(lx, ly, "(8 directions, 0.18 s a tile)", f2, (200, 200, 200))
        out = [a for a in sys.argv[1:] if not a.startswith("--")]
        pic.save(out[0] if out else "province.png")
        print("wrote", out[0] if out else "province.png")


# ================================================================== T64b: the town on paper
#   python3 tools/gen_world.py --town tools/mockups/town.png     (writes town_growth.png beside it)
# Everything outside the town is today's map (above). The town is cleared and laid out again in the order a
# fishing village grows, each layer on the last: 1 the landing, 2 the road inland, 3 the crossroads market,
# 4 the harbour, 5 infill, 6 a small wooden rampart and the newer houses outside it. Picture only: data/world_saltmere.gd
# stays as it is (T64c writes the approved plan). Every door is on its building's south face (+y), as today's
# renders and interiors need; buildings stay on the grid and never touch.
if TOWNPLAN or GAME:                      # T64c: the default run builds the plan too, and writes it
    T = [row[:] for row in G]
    tg = lambda x, y: T[y][x] if 0 <= x < N and 0 <= y < N else "^"

    def tp(x, y, c, only=None):
        if 0 <= x < N and 0 <= y < N and (only is None or T[y][x] in only):
            T[y][x] = c

    def trect(x0, y0, x1, y1, c, only=None):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                tp(x, y, c, only)

    def street(pts, ws, c=":", only=".,_"):
        """Paint a street along a polyline; ws: its width at each point (it widens and narrows between them)."""
        for (a, wa), (b, wb) in zip(zip(pts, ws), zip(pts[1:], ws[1:])):
            n = int(math.hypot(b[0] - a[0], b[1] - a[1]) * 4) + 1
            for i in range(n + 1):
                t = i / n
                px, py, r = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, (wa + (wb - wa) * t) / 2
                for y in range(int(py - r - 1), int(py + r + 2)):
                    for x in range(int(px - r - 1), int(px + r + 2)):
                        if (x - px) ** 2 + (y - py) ** 2 <= r * r + 0.01:
                            tp(x, y, c, only)

    def inside(px, py, poly):
        hit = False
        for (ax, ay), (bx, by) in zip(poly, poly[1:] + poly[:1]):
            if (ay > py) != (by > py) and px < ax + (py - ay) * (bx - ax) / (by - ay):
                hit = not hit
        return hit

    BLD = []                    # every building of the plan, in the order it was built
    KINDS = {"cottage": ("N", "V"), "townhouse": ("X", "x"), "warehouse": ("B", "w"), "smithy": ("O", None),
             "inn": ("I", "i"), "lighthouse": ("L", None)}

    def house(name, kind, x0, y0, w, d, door=None, interior=None, ell=False, note=""):
        """A building, w x d tiles from (x0, y0); door: its column counted from x0 (on the south face).
        ell: T89's L (the range across the back w x 4, the wing at the front left 4 wide, the notch open)."""
        body, dch = KINDS[kind]
        x1, y1 = x0 + w - 1, y0 + d - 1
        trect(x0, y0, x1, y1, body)
        if ell:
            trect(x0 + 4, y0 + 4, x1, y1, ",")
        dt = None
        if dch:
            dt = (x0 + (door if door is not None else (w - 1) // 2), y1)
            tp(*dt, dch)
        BLD.append(dict(name=name, kind=kind, box=(x0, y0, x1, y1), door=dt, interior=interior, note=note,
                        layer=len(SNAP) + 1))

    def wing(name, x0, y0, x1, y1):
        """Infill: a lean-to or wing grown onto a building already built (same body char: it stays one building)."""
        b = next(b for b in BLD if b["name"] == name)
        trect(x0, y0, x1, y1, KINDS[b["kind"]][0])
        bx0, by0, bx1, by1 = b["box"]
        b["box"] = (min(bx0, x0), min(by0, y0), max(bx1, x1), max(by1, y1))
        b["note"] = (b["note"] + "; " if b["note"] else "") + "wing grown on (layer 5)"

    SNAP = []                   # the town after each layer: (title, rows)

    def snap(title):
        SNAP.append((title, [r[:] for r in T]))

    # ---- the ground before the village: grass to the strand, sea from y 68 (today's piers, ships and wall gone)
    trect(6, 43, 57, 64, ".")
    trect(6, 65, 57, 67, "_")
    trect(5, 68, 58, 79, "~")
    trect(60, 63, 62, 65, "_")                       # the lighthouse comes with the harbour (layer 4)
    COVE = (20.5, 68.5, 4.8, 6.6)                    # the landing: a cove cut into the strand (centre, half-axes)
    cove = lambda x, y, k=1.0: ((x - COVE[0]) / COVE[2]) ** 2 + ((y - COVE[1]) / COVE[3]) ** 2 <= k * k
    for y in range(56, 68):
        for x in range(6, 40):
            if cove(x, y):
                tp(x, y, "~")
            elif cove(x, y, 1.55):
                tp(x, y, "_")

    # ---- 1. the landing: boats drawn up on the beach, the first cottages and fish cellars tight round it, gable end
    # to the sea (deeper than wide, door on the sea side)
    for x, y in ((17, 63), (24, 63), (22, 61)):
        tp(x, y, "Z", "_")                           # boats drawn up (picture: the ship marks)
    house("Netmender's Cottage", "cottage", 8, 59, 6, 7, door=2, interior="cottage_west", note="slice house, moved")
    house("Fish cellar", "cottage", 15, 57, 4, 5, door=1, note="fish cellar (a cottage by another name)")
    house("Cellar by the cove", "cottage", 24, 57, 4, 5, door=1, note="fish cellar (a cottage by another name)")
    house("Cove Cottage", "cottage", 29, 59, 5, 6, door=2, note="the oldest house on the east side")
    snap("1  the landing")

    # ---- 2. the road inland: from the beach up to the north gate (where it is today), swinging east of its line as it
    # climbs, with houses along it on narrow plots
    ROAD_IN = [(21, 61), (22.6, 58), (23.6, 55), (22.6, 51.6), (20.4, 49), (19.6, 46.5), (19, 44.2)]
    street(ROAD_IN, [3, 4, 4.6, 4, 3.2, 3, 3])
    house("Chandler's Townhouse", "townhouse", 11, 44, 7, 8, door=2, interior="townhouse_north", ell=True,
          note="slice house, moved; T89's L, its notch to the road")
    house("Pilot's Cottage", "cottage", 22, 44, 4, 6, door=1, note="a narrow plot by the gate")
    house("The smithy", "smithy", 27, 46, 7, 7, note="slice house, moved; open front to the market")
    snap("2  the road inland")

    # ---- 3. the crossroads: the coast road (east and west along the shore) meets the road inland and the way
    # widens into the market, an uneven funnel: short west side, long east side, widest along the coast road
    COAST_E = [(21, 56.2), (27, 56.8), (33, 56.2), (38, 54.7), (42.5, 53.6), (46, 53), (50, 53.2), (54, 54.4), (57.6, 55.2)]
    COAST_W = [(16, 56.4), (11, 56.8), (6, 57.2)]
    street(COAST_E, [4.6, 4, 3.6, 3.4, 3, 3, 3, 3, 3])
    street(COAST_W, [4, 3.2, 3])
    MARKET = [(22.6, 49.4), (12.4, 55.6), (16.2, 58.4), (23.8, 59.4), (34.6, 55.8), (34, 53.2), (27, 52.2)]
    for y in range(44, 62):
        for x in range(8, 40):
            if inside(x, y, MARKET):
                tp(x, y, ":", ".,_")
    house("The Tarred Gull", "inn", 35, 44, 7, 9, door=3, note="the inn keeps its tiles")
    tp(38, 53, ":"); tp(38, 54, ":")                 # its step and return tile stay open
    STALLS = [((23, 53), (1, 0)), ((31, 55), (1, 0)), ((18, 53), (0, 1)), ((25, 56), (1, 0))]
    for (sx, sy), (dx, dy) in STALLS:                # today's four (3x1 and 1x3), clustered on the busy east side
        for i in range(3):
            tp(sx + dx * i, sy + dy * i, "m")
    tp(26, 53, "M")                                  # Odric at the near end of his stall
    tp(19, 57, "o")                                  # the well, off centre towards the south-west corner
    for x, y in ((18, 51), (35, 53), (12, 54), (20, 59), (33, 57)):
        tp(x, y, "l")                                # lamps where a road or lane comes in, one each, never in pairs
    snap("3  the crossroads market")

    # ---- 4. the harbour: a stone front along the strand, a quay built out into the sea with the Harbour Warehouse
    # on it and a timber jetty, a salting house with the saltcooper beside it, the lighthouse on the point (where it
    # is), and the ropewalk along the town's east edge (open ground with posts; the coast road crosses it)
    street([(26.6, 66), (33, 66), (37.5, 65.6), (41.5, 65.6), (47, 66), (52, 65.6), (57.6, 66)], [3, 3.4, 4.6, 4.6, 3.4, 3, 3])
    trect(33, 68, 46, 77, ":")                       # the quay
    trect(28, 68, 29, 73, "+")                       # the jetty
    house("Harbour Warehouse", "warehouse", 35, 68, 10, 8, door=4, interior="warehouse_north", note="on the quay")
    house("Salting House", "warehouse", 35, 58, 4, 5, door=1, note="a warehouse by another name")
    house("Saltcooper's Cottage", "cottage", 40, 57, 6, 7, door=2, interior="cottage_east", note="beside the salting house")
    house("The lighthouse", "lighthouse", 60, 63, 3, 3, note="where it is today, on the point")
    trect(56, 44, 57, 63, ",", ".")                  # the ropewalk
    for y in range(45, 64, 3):
        tp(57, y, "|", ",")                          # its posts (picture mark), along the outer side
    tp(31, 75, "Z", "~"); tp(48, 74, "Z", "~")       # boats moored
    snap("4  the harbour")

    # ---- 5. infill: yards and outbuildings behind the frontages, wings grown on, narrow lanes down to the shore
    for x, y0, y1 in ((14, 57, 64), (28, 57, 64), (34, 57, 64), (39, 59, 64), (7, 58, 64)):
        trect(x, y0, x, y1, ",", "._")              # lanes between the houses, down to the strand and the front
    if TOWNPLAN:                                     # T64c: not in the game yet (an L with its wing at the back left
        wing("Cove Cottage", 29, 57, 31, 58)         # needs Later's village-look render): a back wing, Cove Cottage an L
    house("Net Loft", "warehouse", 7, 48, 3, 5, door=1, note="against the town wall; a warehouse by another name")
    for x0, y0, x1, y1 in ((35, 57, 38, 57), (42, 45, 45, 51), (27, 44, 33, 45)):   # yards: the salt yard, the inn's, ...
        for x in range(x0, x1 + 1):
            for y in range(y0, y1 + 1):
                if tg(x, y) in "._":
                    tp(x, y, ",")
    trect(35, 57, 38, 57, "p", ",")                  # the salt yard's hurdle along the coast road
    trect(45, 45, 45, 51, "t", ",")                  # the inn yard's hurdle
    tp(10, 49, "t")                                  # Chandler's back yard, fenced off the lane beside the Net Loft
    snap("5  infill")

    # ---- 6. a small wooden rampart (owner, 2026-11-23: a timber palisade on a low bank, not a stone wall; 'W' tiles,
    # drawn as timber), built later round the old core (its gates on the road inland, the coast road both ways, the
    # farmhouse path and the harbour front), and newer houses outside it along the coast road east
    WALL = [(6, 67), (6, 48), (10, 44), (10, 43), (42, 43), (46, 47), (46, 61), (49, 64), (49, 67)]
    for (ax, ay), (bx, by) in zip(WALL, WALL[1:]):
        x, y = ax, ay
        while True:
            if tg(x, y) not in "NXBOIVxwi":
                tp(x, y, "W")
            if (x, y) == (bx, by):
                break
            if x != bx and (y == by or abs(bx - x) >= abs(by - y)):
                x += 1 if bx > x else -1
            else:
                y += 1 if by > y else -1
            if tg(x, y) not in "NXBOIVxwi":     # a staircase stays closed: fill the corner too
                tp(x, y, "W")
    GATES = {"north gate": [(18, 43), (19, 43), (20, 43)], "farmhouse gate": [(34, 43)],
             "west gate": [(6, 56), (6, 57), (6, 58)], "east gate": [(46, 52), (46, 53), (46, 54)],
             "harbour gate": [(49, 65), (49, 66), (49, 67)]}
    for tiles in GATES.values():
        for x, y in tiles:
            tp(x, y, "d")
    house("Ropewalker's Townhouse", "townhouse", 48, 44, 7, 8, door=2, interior="townhouse_south", ell=True,
          note="slice house, moved; newer, outside the wall by the ropewalk")
    house("Gate Cottage", "cottage", 47, 56, 4, 5, door=1, note="newer, against the wall outside the east gate")
    house("Tallow Store", "warehouse", 52, 57, 4, 8, door=1, interior="warehouse_south", note="newer, outside the wall")
    snap("6  the wooden rampart and the newer houses")

    # ---- checks (printed, and on the picture): every door reachable from the market, the road inland and the
    # harbour front 3 wide end to end, the longest dead end, no two buildings touching
    import heapq
    WALKABLE = set(".,:_+d=")
    walk = lambda x, y: 0 <= x < N and 0 <= y < N and T[y][x] in WALKABLE
    MKT = (22, 55)                                   # the market's middle, where the distances are measured from
    N8 = [(a, b) for a in (-1, 0, 1) for b in (-1, 0, 1) if a or b]

    def astar(a, b):
        h = lambda p: max(abs(p[0] - b[0]), abs(p[1] - b[1]))
        pq, gd, prev = [(h(a), 0, a)], {a: 0}, {}
        while pq:
            _, d, cur = heapq.heappop(pq)
            if cur == b:
                path = [cur]
                while cur in prev:
                    cur = prev[cur]; path.append(cur)
                return d, path[::-1]
            if d > gd.get(cur, 1e9):
                continue
            for dx, dy in N8:
                n = (cur[0] + dx, cur[1] + dy)
                if walk(*n) and (not (dx and dy) or (walk(cur[0] + dx, cur[1]) and walk(cur[0], cur[1] + dy))):
                    if d + 1 < gd.get(n, 1e9):
                        gd[n] = d + 1; prev[n] = cur
                        heapq.heappush(pq, (d + 1 + h(n), d + 1, n))
        return None, []

    def flood(start, ok):
        seen, todo = {start}, [start]
        while todo:
            x, y = todo.pop()
            for dx, dy in N4:
                q = (x + dx, y + dy)
                if q not in seen and ok(*q):
                    seen.add(q); todo.append(q)
        return seen

    reach_m = flood(MKT, walk)
    for b in BLD:                                    # the tile in front of each door (the smithy: its open front)
        x0, y0, x1, y1 = b["box"]
        b["front"] = [(b["door"][0], b["door"][1] + 1)] if b["door"] else [(x, y1 + 1) for x in range(x0 + 1, x1)]
        b["front"] = [f for f in b["front"] if walk(*f)][:1] or b["front"][:1]
    unreached = [b["name"] for b in BLD if b["kind"] != "lighthouse" and b["front"][0] not in reach_m]
    wide = lambda x, y: all(walk(x + a, y + b) for a in (-1, 0, 1) for b in (-1, 0, 1))
    wide_m = flood(MKT, wide) if wide(*MKT) else set()
    road_ok = (19, 44) in wide_m
    front_ok = (28, 66) in flood((56, 66), wide)
    deg = lambda x, y: sum(walk(x + a, y + b) for a, b in N4)
    longest_dead = (0, None)
    for y in range(43, 68):
        for x in range(6, 58):
            if walk(x, y) and deg(x, y) == 1:        # walk back from a lane's blind end to the first junction
                n, cur, last = 1, (x, y), None
                while True:
                    nxt = [(cur[0] + a, cur[1] + b) for a, b in N4 if walk(cur[0] + a, cur[1] + b) and (cur[0] + a, cur[1] + b) != last]
                    if len(nxt) != 1 or deg(*nxt[0]) > 2:
                        break
                    last, cur, n = cur, nxt[0], n + 1
                longest_dead = max(longest_dead, (n, (x, y)))
    owner = {}
    for i, b in enumerate(BLD):
        x0, y0, x1, y1 = b["box"]
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if T[y][x] in "NXBOILVxwi":
                    owner[(x, y)] = i
    touching = sorted({(BLD[i]["name"], BLD[owner[(x + a, y + b)]]["name"]) for (x, y), i in owner.items()
                       for a, b in N8 if owner.get((x + a, y + b), i) != i})
    GATE_T, QUAY_T = (19, 43), (40, 77)
    d_gate, p_gate = astar(MKT, GATE_T)
    d_quay, p_quay = astar(MKT, QUAY_T)
    far = max(((astar(b["front"][0], MKT)[0] or 0, b["name"], b["front"][0]) for b in BLD if b["kind"] != "lighthouse"))
    d_far, p_far = astar(far[2], MKT)
    CHECKS = ["market -> north gate: %d tiles (%.1f s)" % (d_gate, d_gate * 0.18),
              "market -> quay: %d tiles (%.1f s)" % (d_quay, d_quay * 0.18),
              "farthest door -> market: %d tiles (%s)" % (d_far, far[1]),
              "doors reachable from the market: %s" % ("all %d" % len(BLD) if not unreached else "NOT " + ", ".join(unreached)),
              "road inland 3 wide end to end: %s" % ("yes" if road_ok else "NO"),
              "harbour front 3 wide end to end: %s" % ("yes" if front_ok else "NO"),
              "longest dead end: %d tiles (from %s)" % longest_dead,
              "buildings touching: %s" % ("none" if not touching else touching)]
    print("\n".join(CHECKS))

if TOWNPLAN:
    # ---- the pictures: town.png (8 px a tile, names, routes, wall, distances) and town_growth.png (the six layers)
    from PIL import Image, ImageDraw, ImageFont
    GCOL = {".": (88, 130, 66), ",": (166, 134, 88), ":": (172, 170, 160), "_": (222, 205, 150), "=": (112, 78, 48),
            "+": (176, 124, 72), "~": (38, 86, 140), "W": (124, 116, 72), "d": (214, 190, 140), "h": (40, 90, 40),
            "^": (68, 58, 54), "C": (0, 0, 0), "T": (30, 100, 30), "P": (20, 70, 40), "b": (60, 120, 50),
            "j": (90, 60, 30), "r": (120, 120, 110), "y": (200, 170, 80), "c": (120, 90, 40), "m": (236, 186, 70),
            "M": (255, 236, 0), "o": (70, 160, 230), "l": (255, 244, 150), "|": (70, 44, 26), "Z": (110, 64, 30),
            "p": (120, 86, 44), "t": (120, 86, 44), "k": (150, 110, 60)}
    KCOL = {"cottage": (196, 120, 78), "townhouse": (172, 82, 62), "warehouse": (126, 98, 74), "smithy": (84, 72, 70),
            "inn": (148, 64, 96), "lighthouse": (236, 236, 236)}
    BODY = {"N": "cottage", "V": "cottage", "X": "townhouse", "x": "townhouse", "B": "warehouse", "w": "warehouse",
            "O": "smithy", "I": "inn", "i": "inn", "L": "lighthouse"}

    def tile_col(c):
        if c in BODY:
            k = KCOL[BODY[c]]
            return tuple(v // 2 for v in k) if c in "Vxwi" else k
        return GCOL.get(c, (88, 130, 66))

    def draw_grid(rows, S, x0=0, y0=0, x1=N, y1=N):
        img = Image.new("RGB", (x1 - x0, y1 - y0))
        for y in range(y0, y1):
            for x in range(x0, x1):
                img.putpixel((x - x0, y - y0), tile_col(rows[y][x]))
        img = img.resize(((x1 - x0) * S, (y1 - y0) * S), Image.NEAREST)
        d = ImageDraw.Draw(img)                       # the rampart: a line of timber stakes along its low bank
        ramp = lambda x, y: x0 <= x < x1 and y0 <= y < y1 and rows[y][x] in "Wd"
        for y in range(y0, y1):
            for x in range(x0, x1):
                if rows[y][x] == "W":
                    cx, cy = (x - x0) * S + S // 2, (y - y0) * S + S // 2
                    for a, b in ((1, 0), (0, 1)):
                        if ramp(x + a, y + b) and rows[y + b][x + a] == "W":
                            d.line([(cx, cy), (cx + a * S, cy + b * S)], fill=(84, 54, 28), width=max(2, S // 3))
                    d.ellipse((cx - S // 4, cy - S // 4, cx + S // 4, cy + S // 4), fill=(66, 42, 22))
        return img

    try:
        F = {n: ImageFont.load_default(size=n) for n in (9, 10, 11, 13)}
    except TypeError:
        F = {n: ImageFont.load_default() for n in (9, 10, 11, 13)}

    def text(dr, x, y, t, f=10, col=(255, 255, 255)):
        for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            dr.text((x + ox, y + oy), t, font=F[f], fill=(0, 0, 0))
        dr.text((x, y), t, font=F[f], fill=col)

    S = 8
    out = [a for a in sys.argv[1:] if not a.startswith("--")]
    town_png = out[0] if out else "town.png"
    LW = 430
    pic = Image.new("RGB", (N * S + LW, N * S + 200), (24, 22, 20))
    pic.paste(draw_grid(T, S), (0, 0))
    dr = ImageDraw.Draw(pic)
    for path, col, w in ((p_far, (255, 90, 220), 2), (p_gate, (255, 150, 30), 3), (p_quay, (60, 230, 255), 3)):
        dr.line([(x * S + S // 2, y * S + S // 2) for x, y in path], fill=col, width=w)
    dr.ellipse((MKT[0] * S - 5, MKT[1] * S - 5, MKT[0] * S + S + 5, MKT[1] * S + S + 5), outline=(255, 255, 255), width=2)
    SLICE = {"Netmender's Cottage", "Chandler's Townhouse", "Ropewalker's Townhouse", "The smithy"}
    for i, b in enumerate(BLD, 1):
        x0, y0, x1, y1 = b["box"]
        col = (255, 214, 80) if b["name"] in SLICE else (120, 220, 255) if "where it is" in b["note"] or "keeps" in b["note"] else (245, 245, 245)
        cells = {(x, y) for (x, y), j in owner.items() if j == i - 1}
        for (x, y) in cells:                          # outline the footprint (an L too)
            for a, bb, seg in ((0, -1, ((0, 0), (1, 0))), (0, 1, ((0, 1), (1, 1))), (-1, 0, ((0, 0), (0, 1))), (1, 0, ((1, 0), (1, 1)))):
                if (x + a, y + bb) not in cells:
                    (u0, v0), (u1, v1) = seg
                    dr.line([((x + u0) * S, (y + v0) * S), ((x + u1) * S, (y + v1) * S)], fill=col, width=2)
        words, lines = ("%d %s" % (i, b["name"])).split(), []
        for wd in words:                              # wrap the name to the footprint's width
            if lines and dr.textlength(lines[-1] + " " + wd, font=F[9]) <= (x1 - x0 + 1) * S + 6:
                lines[-1] += " " + wd
            else:
                lines.append(wd)
        for k, ln in enumerate(lines):
            text(dr, x0 * S + 2, y0 * S + 2 + k * 10, ln, 9, col)
    for t, (x, y) in (("north gate", (21, 41.6)), ("farmhouse gate", (30, 41.6)), ("west gate", (0.2, 59)),
                      ("east gate", (42.5, 56.6)), ("harbour gate", (45.5, 68.2)), ("THE MARKET", (12.6, 52.6)),
                      ("road inland", (11.4, 41.7)), ("coast road", (51, 55.4)), ("coast road", (6.6, 53.2)),
                      ("harbour front", (52, 67.9)), ("the landing", (16.6, 64.6)), ("the quay", (34.2, 76.2)),
                      ("jetty", (25.4, 72)), ("ropewalk", (56.6, 40.6)), ("lane", (13.2, 60.2)), ("salt yard", (34.6, 56.4)),
                      ("inn yard", (41.6, 48.6)), ("THE SEA", (8, 72)), ("the farm (as today)", (24, 37)),
                      ("the wilds (as today)", (60, 47)), ("the point", (61, 67))):
        text(dr, int(x * S), int(y * S), t, 10, (255, 246, 210))
    lx, ly = N * S + 14, 10
    text(dr, lx, ly, "SALTMERE RE-LAID: A FISHING VILLAGE THAT GREW (T64b)", 11); ly += 18
    text(dr, lx, ly, "80 x 80 tiles, 8 px a tile, north up; outside the town as today", 9, (200, 200, 200)); ly += 16
    ky = ly                                           # grounds and marks on the left, building kinds on the right
    for t, c in (("grass", "."), ("dirt: lanes, yards, the ropewalk", ","), ("cobbles: streets, market, quay", ":"),
                 ("sand: the strand and the landing", "_"), ("timber jetty", "+"), ("water", "~"), ("wooden rampart, low bank", "W"),
                 ("rampart gate", "d"), ("market stall (3 x 1, 1 x 3)", "m"), ("Odric", "M"), ("well", "o"), ("lamp", "l"),
                 ("ropewalk post", "|"), ("boat", "Z"), ("hurdle", "t")):
        dr.rectangle((lx, ly + 1, lx + 11, ly + 10), fill=GCOL[c], outline=(0, 0, 0))
        text(dr, lx + 18, ly, t, 9, (230, 230, 230)); ly += 13
    for k, col in KCOL.items():
        dr.rectangle((lx + 215, ky + 1, lx + 226, ky + 10), fill=col, outline=(0, 0, 0))
        text(dr, lx + 233, ky, k, 9, (230, 230, 230)); ky += 26
    text(dr, lx + 215, ky, "outline: gold slice house (moved),", 9, (255, 214, 80))
    text(dr, lx + 215, ky + 13, "blue where it is, white new/moved", 9, (120, 220, 255))
    ly += 6
    text(dr, lx, ly, "BUILDINGS (layer built; size; interior)", 11); ly += 16
    for i, b in enumerate(BLD, 1):
        x0, y0, x1, y1 = b["box"]
        text(dr, lx, ly, "%2d %s: %s %dx%d, L%d, %s" % (i, b["name"], b["kind"], x1 - x0 + 1, y1 - y0 + 1, b["layer"],
                                                       b["interior"] or ("its own" if b["kind"] == "inn" else "none")), 9, (230, 230, 230)); ly += 12
    ly += 6
    text(dr, lx, ly, "WALKING (A*, 8 directions, 0.18 s a tile)", 11); ly += 16
    for t, col in ((CHECKS[0], (255, 150, 30)), (CHECKS[1], (60, 230, 255)), (CHECKS[2], (255, 90, 220))):
        text(dr, lx, ly, t, 9, col); ly += 12
    ly += 4
    text(dr, lx, ly, "RULES", 11); ly += 16
    for t in CHECKS[3:]:
        text(dr, lx, ly, t, 9, (230, 230, 230)); ly += 12
    pic = pic.crop((0, 0, pic.width, max(N * S, ly + 10)))
    pic.save(town_png)

    # the six layers, the town's part of the map (y 38-79) at 4 px a tile, what each layer added outlined in yellow
    PS, PY0 = 4, 38
    PW, PH = N * PS, (N - PY0) * PS
    grow = Image.new("RGB", (2 * PW + 24, 3 * (PH + 22) + 12), (24, 22, 20))
    gd = ImageDraw.Draw(grow)
    for k, (title, rows) in enumerate(SNAP):
        ox, oy = 8 + (k % 2) * (PW + 8), 8 + (k // 2) * (PH + 22)
        text(gd, ox, oy, title, 11, (255, 236, 180))
        grow.paste(draw_grid(rows, PS, 0, PY0, N, N), (ox, oy + 16))
        for b in BLD:
            if b["layer"] == k + 1:
                x0, y0, x1, y1 = b["box"]
                gd.rectangle((ox + x0 * PS, oy + 16 + (y0 - PY0) * PS, ox + (x1 + 1) * PS - 1, oy + 16 + (y1 + 1 - PY0) * PS - 1),
                             outline=(255, 240, 0), width=1)
    growth_png = os.path.join(os.path.dirname(town_png) or ".", "town_growth.png")
    grow.save(growth_png)
    print("wrote", town_png, "and", growth_png)


# ================================================================== T64c: the town in the game
#   python3 tools/gen_world.py            (writes data/world_saltmere.gd: the T64b plan above, with what the game needs)
# Outside the town everything is today's map from the same random sequences (checked against the old file before it is
# overwritten). Into the plan go the portal steps of the interiors (data/interiors.gd), the inn's step and return tile,
# the start, Warden Hale, Tolvar, the townsfolk, a few barrels and crates on the quay, the ropewalk's posts as hurdles
# across the walk (its trestles), and T87's things round the four slice houses where they stand now, by its Random(1213).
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
    for y in range(N):
        for x in range(N):
            if get(x, y) == "|":
                put(x, y, "p")                       # the ropewalk's posts: hurdles across the walk, like its trestles
    STEP_CH = {"cottage_west": "1", "cottage_east": "2", "townhouse_north": "4", "townhouse_south": "5",
               "warehouse_north": "6", "warehouse_south": "7"}
    for b in BLD:
        if b["interior"]:
            put(b["door"][0], b["door"][1] + 1, STEP_CH[b["interior"]])
    put(38, 53, "J")                                 # the inn's step and return tile, where they were
    put(38, 54, "K")
    put(*free_near(22, 57, ":"), "S")                # the start, in the market south of Odric's stall
    put(*free_near(21, 52, ":"), "Q")                # Warden Hale, by the road inland's mouth
    put(*free_near(30, 58, ":"), "q")                # Tolvar, 4+ tiles from Hale and Odric, by the lane to the cove
    for x, y in [(21, 59), (14, 55), (34, 54), (21, 47), (41, 55), (44, 66), (31, 66)]:
        put(*free_near(x, y, ":,"), "v")
    for x, y in [(33, 70), (46, 69), (46, 74), (36, 77), (33, 73)]:
        if get(x, y) in ":+":
            put(x, y, "k")                           # barrels and crates on the quay
    EXTRA_PASS = "d"
    NEW_HOUSES = [("N", 8, 59), ("X", 11, 44), ("X", 48, 44), ("O", 27, 46)]     # the slice's four, in T87's order
    round_houses(NEW_HOUSES, MKT)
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
    if (19, 43) not in got:
        fails.append("north gate")
    print("game checks:", "all good" if not fails else fails)
    for b in BLD:
        if b["interior"]:
            x0, y0, x1, y1 = b["box"]
            print('  interior %s: "x0": %d, "y0": %d, "x1": %d, "y1": %d, door %s, step %s' % (
                b["interior"], x0, y0, x1, y1, b["door"], (b["door"][0], b["door"][1] + 1)))
    print("  buildings:", [(b["name"], b["kind"], b["box"]) for b in BLD])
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
    # the two mouths: a rock face of four tiles with the cave in it, dirt in front, the return point three tiles south
    for (wx, wy), mouth, back in ((WARR, "D", "R"), (HOLL, "F", "E")):
        for dx in range(-3, 5):
            for dy in range(-3, 4):
                if (wx + dx, wy + dy) != (wx, wy) and big[wy + dy][wx + dx] in "^TPrjZ" and dy > -1:
                    big[wy + dy][wx + dx] = base[wy + dy][wx + dx]
        for dx in range(-1, 3):
            big[wy - 1][wx + dx] = "^"
        big[wy - 1][wx] = "C"
        for dy in range(0, 4):
            for dx in range(-1, 2):
                big[wy + dy][wx + dx] = ","
        big[wy][wx], big[wy + 3][wx] = mouth, back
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
    # T66: monsters are spawn lists (data/spawns.gd), not row characters. The town stamp's foxes become lists where they
    # stood; the province's lists come by walking distance from the north gate and by country, from Random(2066).
    SP = "fgasz"
    kinds = {"f": "fox", "g": "bramble", "a": "ashen", "s": "skeleton", "z": "drowned"}
    stood = {}
    for y in range(PN):
        for x in range(PN):
            in_town_ = TOWN[0] <= x < TOWN[0] + N and TOWN[1] <= y < TOWN[1] + N
            if big[y][x] in SP and (in_town_ or big[y][x] in "gas"):    # outside the town f and z are T67's shrine and barrow
                if in_town_:   # the stamp's; the heath's fox earths ("a") are lists' work now
                    stood.setdefault((x // 20, y // 20, big[y][x]), []).append((x, y))
                big[y][x] = "."
    lists = []
    for (_gx, _gy, ch), pts in sorted(stood.items()):
        mx, my = sum(p[0] for p in pts) // len(pts), sum(p[1] for p in pts) // len(pts)
        lists.append({"at": (mx, my), "r": 6, "kind": kinds[ch], "count": len(pts), "respawn": 25.0, "elite": 0.06})
    walk = set(".,:_=+%&$*-123456789JDFREK") | set("GvuMQqSd")
    gate = (GATE[0], GATE[1] - 1)
    dist = {gate: 0}
    todo = [gate]
    for cx, cy in todo:
        for ddx in (-1, 0, 1):
            for ddy in (-1, 0, 1):
                n_ = (cx + ddx, cy + ddy)
                if n_ not in dist and 0 <= n_[0] < PN and 0 <= n_[1] < PN and big[n_[1]][n_[0]] in walk:
                    dist[n_] = dist[(cx, cy)] + 1
                    todo.append(n_)
    gates = [(TOWN[0] + x, TOWN[1] + y) for y in range(N) for x in range(N) if G[y][x] == "d"]
    gates.append(GATE)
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
    def lone(x, y, r):    # every tile of the area is floor, walkable, and 12 clear of every town gate
        return dist.get((x, y)) is not None and all(math.hypot(x - gx_, y - gy_) >= 12 + r for gx_, gy_ in gates) \
            and all(math.hypot(x - mx, y - my) >= 12 for mx, my in (WARR, HOLL)) and big[y][x] in ".,=_:%&$*-"
    # the lists round each mouth are the densest (Mir's mouths were busy)
    for (mx, my), kk in ((WARR, ["ashen", "skeleton"]), (HOLL, ["gloom", "barrow", "skeleton"])):
        for i in range(3):
            for _try in range(400):
                x, y = mx + spr.randint(-16, 16), my + spr.randint(2, 20)
                if 0 <= x < PN and 0 <= y < PN and dist.get((x, y)) is not None and big[y][x] in ".,=_:%&$*-" \
                        and math.hypot(x - mx, y - my) >= 7 and all(math.hypot(x - l["at"][0], y - l["at"][1]) >= 11 for l in lists):
                    lists.append({"at": (x, y), "r": 6, "kind": kk[i % len(kk)], "count": 12, "respawn": 30.0, "elite": 0.15})
                    break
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
    with open(os.path.join(os.path.dirname(OUT), "spawns.gd"), "w") as f:
        f.write("# Generated by tools/gen_world.py (T66): Saltmere's spawn lists. Each puts `count` monsters on free tiles within\n")
        f.write("# `r` of `at`; a dead one returns after `respawn` s on another free tile of its area, 12+ tiles from the hero.\n")
        f.write("const LISTS := {\n\t\"saltmere\": [\n")
        for l in lists:
            f.write('\t\t{"at": Vector2i(%d, %d), "r": %d, "kind": "%s", "count": %d, "respawn": %.1f, "elite": %.2f},\n'
                    % (l["at"][0], l["at"][1], l["r"], l["kind"], l["count"], l["respawn"], l["elite"]))
        f.write("\t],\n}\n")
    print("spawn lists:", len(lists), "monsters:", sum(l["count"] for l in lists))
    # checks: from the start every mouth and return point can be walked to (4 neighbours, so corners can't hide a gap)
    sx, sy = next((x, y) for y in range(PN) for x in range(PN) if big[y][x] == "S")
    okc = set(".,:_=+123456789JDFREK") | set("GvuMQqSd")
    seen, todo = {(sx, sy)}, [(sx, sy)]
    while todo:
        cx, cy = todo.pop()
        for nx, ny in ((cx + 1, cy), (cx - 1, cy), (cx, cy + 1), (cx, cy - 1)):
            if 0 <= nx < PN and 0 <= ny < PN and (nx, ny) not in seen and big[ny][nx] in okc:
                seen.add((nx, ny))
                todo.append((nx, ny))
    for c in "DFRE":
        at = [(x, y) for y in range(PN) for x in range(PN) if big[y][x] == c]
        assert len(at) == 1 and at[0] in seen, "marker %s %s not reachable from the start" % (c, at)
        print("  marker", c, at[0])
    print("trees kept:", sum(r.count("T") + r.count("P") for r in big))
    rows = ["".join(r) for r in big]
    with open(OUT, "w") as f:
        f.write("# Generated by tools/gen_world.py: the Saltmere province (256x256; T65). The town is the 80x80 at TOWN (88, 176).\n")
        f.write("# Legend: see tools/gen_world.py and the \"saltmere\" entry in data/maps.gd.\n")
        f.write("const ROWS := [\n")
        for r in rows:
            f.write('\t"%s",\n' % r)
        f.write("]\n")
    counts = {}
    for r in rows:
        for c in r:
            counts[c] = counts.get(c, 0) + 1
    print("wrote", OUT, {k: counts[k] for k in sorted(counts)})
