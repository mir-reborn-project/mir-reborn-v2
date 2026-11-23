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
print("wrote", OUT, {k: counts[k] for k in sorted(counts)})

if len(sys.argv) > 1:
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
