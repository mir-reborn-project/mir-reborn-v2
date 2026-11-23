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
TOWN = "--town" in sys.argv               # T64b: draw the re-laid town on paper, change no data file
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
rnd5 = random.Random(1213)
HOUSES = [("N", 8, 58), ("X", 8, 45), ("X", 34, 58), ("O", 22, 46)]       # char, top-left tile
PASS = set(".,:_=+123456789JDFRfgasz") | set("GvuMQqS")
SOLID_NEAR = set("XxNVOIiBwHnLWh^TPbolkyZcrjmAUptY~C")


def passable(x, y):
    return 0 <= x < N and 0 <= y < N and get(x, y) in PASS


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
    xs = [x for y in range(N) for x in range(N) if get(x, y) in ch and abs(x - x0) < 9 and abs(y - y0) < 9]
    ys = [y for y in range(N) for x in range(N) if get(x, y) in ch and abs(x - x0) < 9 and abs(y - y0) < 9]
    return min(xs), min(ys), max(xs), max(ys)


PLAZA = (18, 56)
for ch, hx, hy in HOUSES:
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
    base = reach(PLAZA)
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
            after = reach(PLAZA)
            # nothing the street reached may be cut off, and the way round the house stays open
            ok = (base - {(x, y)}) <= after
            if ok:
                around = [(a, b) for b in range(y0 - 2, y1 + 3) for a in range(x0 - 2, x1 + 3)
                          if not (x0 <= a <= x1 and y0 <= b <= y1) and (a, b) in after]
                seen, todo = {around[0]}, [around[0]]
                while todo:
                    a, b = todo.pop()
                    for dx, dy in N4:
                        q = (a + dx, b + dy)
                        if q in around and q not in seen:
                            seen.add(q)
                            todo.append(q)
                ok = len(seen) == len(around)
            if ok:
                placed += 1
                base = after
            else:
                put(x, y, old)
        print("round the house at", (x0, y0), "(in the notch)" if cand is notch else "", ":", placed, "things")

# ------------------------------------------------------------------ output
rows = ["".join(r) for r in G]
if not (PROVINCE or TOWN):
  with open(OUT, "w") as f:
    f.write("# Generated by tools/gen_world.py: the Saltmere overworld (80x80).\n")
    f.write("# Legend: see tools/gen_world.py and the \"saltmere\" entry in data/maps.gd.\n")
    f.write("const ROWS := [\n")
    for r in rows:
        f.write('\t"%s",\n' % r)
    f.write("]\n")
counts = {}
for r in rows:
    for c in r:
        counts[c] = counts.get(c, 0) + 1
print("picture only: old town 80x80 built" if PROVINCE or TOWN else "wrote", OUT, {k: counts[k] for k in sorted(counts)})

if len(sys.argv) > 1 and not (PROVINCE or TOWN):
    from PIL import Image
    COL = {".": (90, 140, 70), ",": (150, 120, 80), ":": (160, 160, 160), "_": (220, 200, 140), "=": (110, 75, 45),
           "+": (170, 120, 70), "~": (40, 90, 140), "W": (90, 90, 90), "H": (190, 80, 60), "n": (230, 150, 60),
           "h": (40, 90, 40), "^": (70, 60, 55), "C": (0, 0, 0), "T": (30, 100, 30), "P": (20, 70, 40),
           "b": (60, 120, 50), "G": (80, 160, 255), "v": (255, 255, 255), "u": (255, 230, 150), "M": (255, 200, 0), "Q": (200, 120, 255),
           "f": (255, 120, 40), "g": (200, 255, 80), "a": (255, 60, 60), "S": (255, 0, 255), "D": (255, 0, 0),
           "R": (255, 180, 255), "d": (200, 180, 140), "Z": (120, 70, 30), "r": (120, 120, 110), "j": (90, 60, 30)}
    img = Image.new("RGB", (N, N))
    for y, r in enumerate(rows):
        for x, c in enumerate(r):
            img.putpixel((x, y), COL.get(c, (255, 255, 0)))
    img.resize((N * 8, N * 8), Image.NEAREST).save(sys.argv[1])


# ================================================================== T64: the province on paper
#   python3 tools/gen_world.py --province tools/mockups/province.png
# 256x256, the town above pasted at TOWN on the south coast, the new land from random.Random(2026).
# Picture only: nothing here writes data/world_saltmere.gd (T65 builds the real map).
if PROVINCE:
    import heapq
    from PIL import Image, ImageDraw, ImageFont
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
#   python3 tools/gen_world.py --town tools/mockups/town.png        (also writes town_growth.png beside it)
# Saltmere re-laid the way a fishing village grows, in six layers on the 80x80 grid: the landing, the road inland,
# the crossroads market, the harbour, infill, the wall. Picture only: nothing here writes data/world_saltmere.gd
# (T64c writes the approved town). Outside the town everything is as built above.
if TOWN:
    import heapq
    from PIL import Image, ImageDraw, ImageFont
    T = [row[:] for row in G]
    x_lo, x_hi, y_lo, y_hi = 5, 58, 43, 78
    for y in range(y_lo, y_hi + 1):
        for x in range(x_lo, x_hi + 1):
            T[y][x] = "." if y < 68 else "~"
    for y in range(61, 68):                              # the beach east of the wall: as built (lighthouse stays)
        for x in range(58, 65):
            pass

    def tput(x, y, c):
        if 0 <= x < N and 0 <= y < N:
            T[y][x] = c

    def trect(x0, y0, x1, y1, c):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                tput(x, y, c)

    BLD = []                  # name, kind, box, door, interior portal char (or "") for the picture

    def building(name, kind, x0, y0, x1, y1, door, portal="", note=""):
        body, dch = {"cottage": ("N", "V"), "townhouse": ("X", "x"), "warehouse": ("B", "w"), "smithy": ("O", None)}[kind]
        trect(x0, y0, x1, y1, body)
        if kind == "townhouse":                          # T89's L: back range across the top, cross wing at the front left
            trect(x0 + 4, y0 + 4, x1, y1, ",")
        if door:
            tput(door[0], door[1], dch)
            if portal:
                tput(door[0], door[1] + 1, portal)
        BLD.append((name, kind, (x0, y0, x1, y1), door, portal, note))

    SNAPS = []

    def snap_layer(title):
        SNAPS.append((title, [r[:] for r in T]))

    # ---- 1. the landing: a cove and beach where the boats were drawn up, the first cottages tight along it
    trect(15, 66, 22, 68, "~")                           # the cove (water from y 66 between x 15 and 22)
    for y in range(66, 70):
        for x in range(23, 30):
            tput(x, y, "_" if y < 68 else "~") if x < 24 + (y - 66) else None
    trect(7, 62, 14, 67, "_")                            # west beach
    trect(15, 64, 23, 65, "_")                           # the landing's sand round the head of the cove
    trect(23, 62, 29, 68, "_")                           # east beach, running out to the quay
    trect(30, 66, 51, 69, ".")                           # (the quay is laid in layer 4)
    trect(7, 68, 14, 68, "~")
    building("cottage_west (landing)", "cottage", 8, 58, 13, 64, (10, 64), "1")
    building("fish cellar", "cottage", 24, 61, 28, 65, (26, 65), "", "no interior")
    tput(12, 66, "Z"); tput(28, 67, "Z")                 # boats drawn up on the sand
    snap_layer("1 the landing")

    # ---- 2. the road inland, landing to the north gate (18-20, 3 wide), houses on narrow plots
    trect(18, 44, 20, 65, ",")
    building("Chandler's (townhouse)", "townhouse", 11, 45, 17, 52, (13, 52), "4")
    building("smithy", "smithy", 23, 46, 29, 52, None)
    trect(23, 53, 29, 53, ",")
    snap_layer("2 the road inland")

    # ---- 3. the crossroads: the coast road meets the road inland and the way widens into the market (a funnel,
    #         one side long: it runs out east to x 31 and only to x 14 west of the road, widest at the crossing)
    trect(7, 54, 56, 56, ",")                            # the coast road
    XMIN = {57: 14, 58: 14, 59: 15, 60: 15, 61: 16, 62: 17, 63: 18, 64: 18}
    XMAX = {57: 31, 58: 30, 59: 28, 60: 27, 61: 25, 62: 23, 63: 21, 64: 20}
    for y in range(54, 65):
        lo, hi = XMIN.get(y, 12), XMAX.get(y, 33)
        if y < 57:
            lo, hi = 12, 33
        for x in range(lo, hi + 1):
            if T[y][x] in ".,_":
                tput(x, y, ":")
    for x in range(18, 21):
        tput(x, 64, ":"); tput(x, 65, ":")               # the landing ramp
    for x0, y0, dx, dy in [(24, 57, 1, 0), (22, 60, 1, 0), (29, 57, 0, 1), (15, 58, 1, 0)]:       # four stalls, uneven
        for i in range(3):
            tput(x0 + i * dx, y0 + i * dy, "m")
    tput(18, 58, "M"); tput(19, 62, "S")
    tput(23, 62, "o")                                    # the well, low on the east side
    # the farm lane from the gate at (34, 43) down to the coast road, and the Gull's own step
    trect(33, 44, 34, 53, ",")
    INN = (35, 44, 41, 52)
    trect(*INN, "I"); tput(38, 52, "i"); tput(38, 53, "J"); tput(38, 54, "K")
    trect(36, 53, 40, 53, ",")
    snap_layer("3 the crossroads market")

    # ---- 4. the harbour: a stone quay built out, piers, warehouses and net lofts, the saltcooper beside them
    trect(30, 66, 51, 69, ":")
    for y in range(66, 70):
        for x in range(23, 30):
            if T[y][x] in "_.":
                tput(x, y, ":" if x >= 26 else "_")
    trect(22, 63, 25, 64, ",")                           # landing road joins the harbour front
    for px in (35, 44, 50):
        trect(px, 70, px + 1, 75, "+")                   # piers
    for x, y in ((31, 73), (40, 74), (48, 77)):
        tput(x, y, "Z")
    building("Ropewalker's (townhouse)", "townhouse", 31, 58, 37, 65, (33, 65), "5")
    building("warehouse (saltcooper)", "warehouse", 40, 59, 47, 64, (44, 64), "7")
    building("cottage_east", "cottage", 49, 57, 54, 63, (51, 63), "2")
    building("warehouse (net loft)", "warehouse", 43, 46, 50, 52, (46, 52), "6")
    # the ropewalk: a long strip with posts on the north side of the town, open at both ends
    trect(42, 44, 56, 45, ",")
    for x in range(44, 56, 3):
        tput(x, 44, "p")
    trect(55, 46, 56, 53, ",")                           # its east end comes down to the coast road
    trect(42, 46, 42, 53, ",")                           # its west end: the 1-wide lane beside the Gull
    snap_layer("4 the harbour")

    # ---- 5. infill: yards, outbuildings, lanes stepping across the grid down to the shore
    trect(38, 57, 39, 65, ",")                           # the lane to the quay between the Ropewalker and the salting house
    trect(48, 57, 48, 65, ",")                           # the lane between the salting house and the east cottage
    trect(30, 53, 32, 53, ",")
    trect(8, 53, 12, 53, ",")
    trect(7, 57, 7, 61, ",")
    trect(24, 63, 24, 65, ",")
    trect(25, 66, 25, 68, ",")
    trect(35, 62, 37, 65, ",")                           # the Ropewalker's notch
    for x, y, c in [(14, 49, "A"), (16, 53, "U"), (30, 48, "A"), (31, 51, "k"), (29, 54, "k"), (22, 49, "k"), (41, 55, "k"),
                    (52, 54, "k"), (45, 55, "A"), (51, 56, "k"), (46, 65, "k"), (53, 64, "A"), (10, 55, "k"), (26, 63, "k"),
                    (29, 66, "k"), (9, 63, "Y"), (13, 60, "t"), (36, 59, "t"), (55, 47, "k")]:
        if T[y][x] in ".,:_":
            tput(x, y, c)
    for x, y in [(21, 47), (13, 54), (32, 52), (42, 54), (27, 57), (17, 61), (38, 66), (48, 66), (55, 54), (22, 44), (24, 62)]:
        if T[y][x] in ".,:_":
            tput(x, y, "l")
    snap_layer("5 infill and lanes")

    # ---- 6. the wall, built later round the old core (the north gate on the road inland), newer houses outside
    ring(6, 43, 57, 67, "W", gaps={(x, 43) for x in range(18, 21)} | {(34, 43)} | {(57, y) for y in range(54, 57)})
    for x, y in ((6, 66), (6, 67), (57, 66), (57, 67)):
        tput(x, y, "~" if get(x, y) == "~" else "_")
    for x in range(18, 21):
        tput(x, 43, "d")
    tput(34, 43, "d")
    for y in range(54, 57):
        tput(57, y, "d")
    trect(58, 54, 60, 56, ",")
    for x0, y0, x1, y1, nm, door in [(59, 57, 63, 61, "newer cottage", (61, 61)), (65, 57, 69, 61, "newer cottage", (67, 61))]:
        for y in range(y0 - 1, y1 + 2):
            for x in range(x0 - 1, x1 + 2):
                if T[y][x] in "TPbjrk^":
                    tput(x, y, ".")
        building(nm, "cottage", x0, y0, x1, y1, door, "", "outside the wall")
    trect(58, 57, 58, 62, ",")                           # their paths back to the east gate, round the front
    trect(58, 62, 69, 62, ",")
    snap_layer("6 the wall and the newer houses")

    # ---- checks
    WALKABLE = set(".,:_=+") | set("123456789JKDFREfgasz") | set("SGvuMQqdp")
    def walkable(x, y):
        return 0 <= x < N and 0 <= y < N and T[y][x] in WALKABLE
    def dists(src):
        dist, q = {src: 0}, [src]
        for cur in q:
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    n = (cur[0] + dx, cur[1] + dy)
                    if (dx or dy) and n not in dist and walkable(*n) and (not (dx and dy) or (walkable(cur[0] + dx, cur[1]) and walkable(cur[0], cur[1] + dy))):
                        dist[n] = dist[cur] + 1
                        q.append(n)
        return dist
    def path(dist, a, b):
        pth, cur = [b], b
        while cur != a:
            cur = min(((cur[0] + dx, cur[1] + dy) for dx in (-1, 0, 1) for dy in (-1, 0, 1) if (cur[0] + dx, cur[1] + dy) in dist),
                      key=lambda n: dist[n])
            pth.append(cur)
        return pth[::-1]
    MARKET, QUAY, GATEN = (22, 58), (36, 67), (19, 44)
    dm = dists(MARKET)
    d_gate, d_quay = dm.get(GATEN), dm.get(QUAY)
    steps = []
    for name, kind, (x0, y0, x1, y1), door, portal, note in BLD:
        if door:
            steps.append((name, (door[0], door[1] + 1)))
        elif kind == "smithy":
            steps.append((name, (x0 + 3, y1 + 1)))
    steps.append(("The Tarred Gull", (38, 53)))
    unreachable = [n for n, p in steps if p not in dm]
    far = max(((dm.get(p, 0), n) for n, p in steps))
    # dead ends: prune 1-wide stubs (a walkable tile with at most one walkable neighbour), count the longest
    live = {(x, y) for y in range(43, 69) for x in range(6, 58) if walkable(x, y) and (x, y) in dm}
    stub, longest = set(live), 0
    changed = True
    while changed:
        changed = False
        for t in list(stub):
            if sum(((t[0] + a, t[1] + b) in stub) for a, b in N4) <= 1 and t != MARKET:
                stub.discard(t); changed = True
    removed = live - stub
    # longest chain among the removed tiles
    for t in removed:
        seen, todo = {t}, [t]
        while todo:
            c = todo.pop()
            for a, b in N4:
                q = (c[0] + a, c[1] + b)
                if q in removed and q not in seen:
                    seen.add(q); todo.append(q)
        longest = max(longest, len(seen))
    # building overlap or touching
    owner = {}
    for i, (name, kind, (x0, y0, x1, y1), door, portal, note) in enumerate(BLD):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                owner[(x, y)] = i
    owner_inn = {(x, y): -1 for y in range(INN[1], INN[3] + 1) for x in range(INN[0], INN[2] + 1)}
    owner.update(owner_inn)
    touching = {tuple(sorted((a, owner[(x + dx, y + dy)]))) for (x, y), a in owner.items()
                for dx in (-1, 0, 1) for dy in (-1, 0, 1) if (x + dx, y + dy) in owner and owner[(x + dx, y + dy)] != a}
    print("market -> north gate %s tiles, market -> quay %s tiles, farthest door -> market: %s (%s tiles)" % (d_gate, d_quay, far[1], far[0]))
    print("buildings:", len(BLD) + 1, "(with the inn); unreachable doors:", unreachable or "none", "; longest dead end:", longest, "tiles",
          "; touching pairs:", [(BLD[a][0] if a >= 0 else "inn", BLD[b][0] if b >= 0 else "inn") for a, b in touching] or "none")

    # ---- the pictures
    TC = {".": (88, 130, 66), ",": (166, 134, 88), ":": (165, 165, 160), "_": (222, 205, 150), "=": (112, 78, 48), "+": (170, 120, 70),
          "~": (38, 86, 140), "W": (95, 95, 95), "d": (210, 190, 150), "h": (40, 90, 40), "^": (68, 58, 54), "T": (30, 100, 30),
          "P": (20, 70, 40), "b": (60, 120, 50), "m": (230, 160, 40), "o": (80, 190, 230), "l": (255, 245, 130), "Z": (120, 70, 30),
          "k": (190, 130, 90), "A": (150, 100, 60), "U": (150, 100, 60), "p": (230, 230, 230), "t": (230, 230, 230), "Y": (150, 100, 60),
          "M": (255, 200, 0), "S": (255, 0, 255), "I": (190, 70, 60), "i": (255, 220, 120), "J": (255, 180, 255), "K": (255, 180, 255),
          "L": (230, 230, 200), "r": (120, 120, 110), "j": (90, 60, 30), "C": (0, 0, 0), "D": (255, 0, 0)}
    for ch in "NXOB":
        TC[ch] = (170, 82, 62)
    for ch in "VxwG":
        TC[ch] = (255, 220, 120) if ch != "G" else (80, 160, 255)
    for ch in "1234567":
        TC[ch] = (255, 180, 255)
    def paint(grid, scale, box=(0, 30, 80, 80)):
        bx0, by0, bx1, by1 = box
        im = Image.new("RGB", ((bx1 - bx0) * scale, (by1 - by0) * scale))
        px = im.load()
        for y in range(by0, by1):
            for x in range(bx0, bx1):
                col = TC.get(grid[y][x], (255, 255, 0))
                for a in range(scale):
                    for b in range(scale):
                        px[(x - bx0) * scale + a, (y - by0) * scale + b] = col
        return im
    try:
        f1, f2 = ImageFont.load_default(size=13), ImageFont.load_default(size=11)
    except TypeError:
        f1 = f2 = ImageFont.load_default()
    def label(dr, x, y, t, f=f1, col=(255, 255, 255)):
        for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            dr.text((x + ox, y + oy), t, font=f, fill=(0, 0, 0))
        dr.text((x, y), t, font=f, fill=col)
    SC, BOX = 8, (0, 38, 76, 80)
    pic = paint(T, SC, BOX)
    dr = ImageDraw.Draw(pic)
    P = lambda x, y: ((x - BOX[0]) * SC + SC // 2, (y - BOX[1]) * SC + SC // 2)
    for (a, b), col in (((MARKET, GATEN), (255, 150, 30)), ((MARKET, QUAY), (60, 230, 255))):
        dr.line([P(*t) for t in path(dm, MARKET, b)], fill=col, width=3)
    wall = [(6, 43), (57, 43), (57, 67), (6, 67), (6, 43)]
    dr.line([P(*t) for t in wall], fill=(255, 255, 255), width=1)
    for name, kind, (x0, y0, x1, y1), door, portal, note in BLD:
        dr.rectangle((P(x0, y0)[0] - SC // 2, P(x0, y0)[1] - SC // 2, P(x1, y1)[0] + SC // 2, P(x1, y1)[1] + SC // 2), outline=(255, 255, 255))
        label(dr, P(x0, y0)[0] - 2, P(x0, y0)[1] + SC // 2 + 1 if y1 - y0 < 3 else P(x0, y0)[1] - 4, name.split(" (")[0], f2, (255, 235, 200))
    label(dr, P(INN[0], INN[1])[0], P(INN[0], INN[1])[1] + 6, "The Tarred Gull (inn)", f2, (255, 235, 200))
    label(dr, P(*MARKET)[0] - 20, P(*MARKET)[1] - 40, "MARKET", f1, (255, 230, 120))
    label(dr, P(19, 44)[0] + 8, P(19, 44)[1] - 18, "north gate", f2, (255, 150, 255))
    label(dr, P(34, 43)[0] + 4, P(34, 43)[1] - 16, "farm gate", f2, (255, 150, 255))
    label(dr, P(57, 55)[0] - 28, P(57, 55)[1] + 12, "east gate", f2, (255, 150, 255))
    label(dr, P(12, 66)[0] - 10, P(12, 66)[1] + 14, "the landing / cove", f2, (255, 230, 120))
    label(dr, P(36, 68)[0] - 14, P(36, 68)[1] + 14, "the harbour (quay)", f2, (255, 230, 120))
    label(dr, P(44, 44)[0], P(44, 44)[1] - 14, "ropewalk", f2, (255, 230, 120))
    label(dr, P(60, 64)[0], P(60, 64)[1] + 10, "lighthouse", f2, (255, 230, 120))
    out = [a for a in sys.argv[1:] if not a.startswith("--")]
    out_png = out[0] if out else "town.png"
    bar = Image.new("RGB", (pic.width, 150), (24, 22, 20))
    d2 = ImageDraw.Draw(bar)
    label(d2, 10, 6, "SALTMERE, THE TOWN ON PAPER (T64b)  1 tile = 8 px, north is up", f1)
    L = [("orange: market -> north gate %s tiles (%.0f s)   cyan: market -> quay %s tiles (%.0f s)" % (d_gate, (d_gate or 0) * 0.18, d_quay, (d_quay or 0) * 0.18), (255, 200, 120)),
         ("farthest door -> market: %s, %s tiles   every door reached from the market: %s" % (far[1], far[0], "yes" if not unreachable else "NO: %s" % unreachable), (230, 230, 230)),
         ("longest dead end: %s tiles   touching building pairs: %s   buildings: %s (with the inn)" % (longest, len(touching), len(BLD) + 1), (230, 230, 230)),
         ("white line: the later wall. Boxes: buildings (L townhouses show the notch as dirt)", (200, 200, 200)),
         ("grey cobble, brown dirt, sand beach, blue sea, planks piers, gold stalls (4, uneven), pale blue well, yellow lamps", (200, 200, 200)),
         ("roads inland and harbour front 3+ wide, lanes 1-2; two newer houses outside the east gate", (200, 200, 200))]
    for i, (t, col) in enumerate(L):
        label(d2, 10, 28 + i * 16, t, f2, col)
    full = Image.new("RGB", (pic.width, pic.height + bar.height))
    full.paste(bar, (0, 0)); full.paste(pic, (0, bar.height))
    full.save(out_png)
    print("wrote", out_png)
    # six small panels: the town after each layer (4 px a tile)
    S4, B4 = 4, (0, 38, 76, 80)
    pw, ph = (B4[2] - B4[0]) * S4, (B4[3] - B4[1]) * S4
    sheet = Image.new("RGB", (pw * 3 + 40, (ph + 24) * 2 + 10), (24, 22, 20))
    sd = ImageDraw.Draw(sheet)
    for i, (title, grid) in enumerate(SNAPS):
        ox, oy = 10 + (i % 3) * (pw + 10), 6 + (i // 3) * (ph + 24)
        label(sd, ox, oy, title, f1, (255, 230, 150))
        sheet.paste(paint(grid, S4, B4), (ox, oy + 20))
    gp = os.path.join(os.path.dirname(os.path.abspath(out_png)), "town_growth.png")
    sheet.save(gp)
    print("wrote", gp)
