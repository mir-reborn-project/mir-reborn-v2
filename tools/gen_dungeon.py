#!/usr/bin/env python3
"""T71: dungeon floors from a seed and a few numbers per floor.

Writes data/dungeons.gd (`FLOORS`, merged into the maps `world.gd` `load_map` knows) and a preview per floor,
tools/mockups/floor_<id>.png, plus the contact sheet tools/mockups/floors.png.

T133 (owner: "150x150 another floor and corridors twice as wide"): every floor is ~150x150, its runs 2-6 tiles wide, its
rooms larger in step, the path from `<` to `>` about twice as long; the edges wander (bulges and nibbles that keep every
run 2 wide); the first floors (`warrens`, `hollow`) are generated too, each from a hand-made entrance room stamped in
(`entrance`), and each dungeon has a floor more (`warrens_3`, `hollow_4`).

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

# --- the floors (T72, T73): first-draft numbers; every look is the existing dungeon's ---------------------------------
WARRENS_LOOK = {
    "ambience": "cave", "theme": "warrens", "ambient": (0.22, 0.19, 0.22),
    "grade": '{"saturation": 0.85, "contrast": 1.05, "brightness": 1.0, "tint": Color(1.02, 0.97, 0.92), "vignette": 0.55}',
    "glow_chance": 0.03,
}
HOLLOW_LOOK = {
    "ambience": "cave", "theme": "warrens", "ambient": (0.17, 0.2, 0.25),
    "grade": '{"saturation": 0.8, "contrast": 1.08, "brightness": 1.0, "tint": Color(0.88, 1.0, 1.02), "vignette": 0.58}',
    "glow_chance": 0.02,
}
CRYPTS_LOOK = dict(HOLLOW_LOOK, ambient=(0.12, 0.14, 0.19), glow_chance=0.012)   # T73: the darkest floor
CINDER_LOOK = dict(WARRENS_LOOK, ambient=(0.26, 0.18, 0.17), glow_chance=0.045,
                   grade='{"saturation": 0.9, "contrast": 1.06, "brightness": 1.0, "tint": Color(1.06, 0.95, 0.88), "vignette": 0.55}')
NAVE_LOOK = dict(HOLLOW_LOOK, ambient=(0.08, 0.11, 0.16), glow_chance=0.01)   # T133: the deepest, darker than the Crypts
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
        "id": "warrens", "name": "The Upper Runs", "look": dict(WARRENS_LOOK, glow_chance=0.025), "seed": 7101,
        "size": (150, 150), "rooms": 22, "room_w": (9, 19), "room_h": (8, 15),
        "run_w": (2, 6), "loops": 0.45, "dead_ends": 12, "dens": 8, "vents": 14,
        "target": (170, 330), "spawn": (0.006, 0.030), "torch": 0.20,
        "entrance": (10, 12),
        "kinds": {"a": ("ashen", 3), "c": ("cub", 2)}, "gauntlet": ["ashen", "cub"], "gauntlet_n": 8,
        "mouth": ("saltmere", "R"), "up": ("saltmere", "R"), "up_stair": False, "down": ("warrens_2", "u"),
        "up_name": "Saltmere", "down_name": "Down",
    },
    {   # floor 2: tangled runs, side dens, ember vents
        "id": "warrens_2", "name": "The Deep Runs", "look": WARRENS_LOOK, "seed": 7201,
        "size": (150, 150), "rooms": 24, "room_w": (9, 20), "room_h": (8, 16),
        "run_w": (2, 6), "loops": 0.50, "dead_ends": 14, "dens": 10, "vents": 30,
        "target": (180, 340), "spawn": (0.006, 0.032), "torch": 0.20,
        "kinds": {"a": ("ashen", 3), "c": ("cub", 2)}, "gauntlet": ["ashen", "cub"], "gauntlet_n": 8,
        "up": ("warrens", "v"), "down": ("warrens_3", "u"), "up_name": "Up", "down_name": "Down",
    },
    {   # T133 floor 3: the warmest floor, ember vents everywhere, more elites
        "id": "warrens_3", "name": "The Cinder Galleries", "look": CINDER_LOOK, "seed": 7401, "elite": 0.12,
        "size": (150, 150), "rooms": 22, "room_w": (10, 21), "room_h": (9, 17),
        "run_w": (2, 6), "loops": 0.45, "dead_ends": 12, "dens": 9, "vents": 70,
        "target": (180, 340), "spawn": (0.007, 0.035), "torch": 0.25,
        "kinds": {"a": ("ashen", 3), "c": ("cub", 2)}, "gauntlet": ["ashen", "cub"], "gauntlet_n": 10,
        "up": ("warrens_2", "v"), "down": ("warrens_den", "u"), "up_name": "Up", "down_name": "Down",
    },
    {   # floor 1 of the Hollow Deep: the Barrow Passage (was hand-made); its door is Saltmere's `E`
        "id": "hollow", "name": "The Barrow Passage", "look": dict(HOLLOW_LOOK, glow_chance=0.025), "seed": 7001,
        "size": (150, 150), "rooms": 22, "room_w": (9, 19), "room_h": (8, 15),
        "run_w": (2, 6), "loops": 0.40, "dead_ends": 12, "dens": 8, "vents": 0,
        "target": (170, 330), "spawn": (0.006, 0.030), "torch": 0.18,
        "entrance": (12, 120),
        "kinds": {"g": ("gloom", 3), "p": ("pup", 2)}, "gauntlet": ["gloom", "pup"], "gauntlet_n": 8,
        "mouth": ("saltmere", "E"), "up": ("saltmere", "E"), "up_stair": False, "down": ("hollow_2", "u"),
        "up_name": "Saltmere", "down_name": "Down",
    },
    {   # floor 2: rooms of niches and bone-lined runs
        "id": "hollow_2", "name": "The Ossuary", "look": HOLLOW_LOOK, "seed": 7301,
        "size": (150, 150), "rooms": 26, "room_w": (9, 20), "room_h": (8, 16),
        "run_w": (2, 5), "loops": 0.35, "dead_ends": 14, "dens": 10, "vents": 0,
        "target": (180, 340), "spawn": (0.006, 0.030), "torch": 0.17,
        "kinds": {"w": ("barrow", 3), "g": ("gloom", 2)}, "gauntlet": ["barrow", "gloom"], "gauntlet_n": 8,
        "up": ("hollow", "v"), "down": ("hollow_3", "u"), "up_name": "Up", "down_name": "Down",
    },
    {   # floor 3: flooded galleries (`~` water to go round), the darkest, more elites at the way down
        "id": "hollow_3", "name": "The Drowned Crypts", "look": CRYPTS_LOOK, "seed": 7302, "elite": 0.15,
        "size": (150, 150), "rooms": 24, "room_w": (10, 21), "room_h": (9, 17),
        "run_w": (2, 6), "loops": 0.40, "dead_ends": 12, "dens": 9, "vents": 0, "pools": 30,
        "target": (180, 340), "spawn": (0.007, 0.034), "torch": 0.08,
        "kinds": {"w": ("barrow", 3), "g": ("gloom", 2)}, "gauntlet": ["barrow", "gloom"], "gauntlet_n": 10,
        "up": ("hollow_2", "v"), "down": ("hollow_4", "u"), "up_name": "Up", "down_name": "Down",
    },
    {   # T133 floor 4: flooded galleries under a drowned church, the deepest and darkest
        "id": "hollow_4", "name": "The Sunken Nave", "look": NAVE_LOOK, "seed": 7501, "elite": 0.18,
        "size": (150, 150), "rooms": 22, "room_w": (11, 22), "room_h": (10, 18),
        "run_w": (2, 6), "loops": 0.40, "dead_ends": 10, "dens": 8, "vents": 0, "pools": 44,
        "target": (180, 340), "spawn": (0.007, 0.036), "torch": 0.06,
        "kinds": {"w": ("barrow", 3), "g": ("gloom", 2)}, "gauntlet": ["barrow", "gloom"], "gauntlet_n": 12,
        "up": ("hollow_3", "v"), "down": ("hollow_chamber", "u"), "up_name": "Up", "down_name": "Down",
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

    def carve_leg(self, a, b, width):
        """An L-shaped leg from a to b, `width` tiles wide (horizontal first or vertical first, at random)."""
        (ax, ay), (bx, by) = a, b
        lo, hi = -((width - 1) // 2), width // 2
        pts = []
        if self.rng.random() < 0.5:
            pts += [(x, ay) for x in range(min(ax, bx), max(ax, bx) + 1)]
            pts += [(bx, y) for y in range(min(ay, by), max(ay, by) + 1)]
        else:
            pts += [(ax, y) for y in range(min(ay, by), max(ay, by) + 1)]
            pts += [(x, by) for x in range(min(ax, bx), max(ax, bx) + 1)]
        for x, y in pts:
            self.carve_rect(x + lo, y + lo, x + hi, y + hi)

    def carve_run(self, a, b, width):
        """A run from a to b: a long one jogs through a wandering midpoint so it is no ruler-straight L."""
        if abs(a[0] - b[0]) + abs(a[1] - b[1]) > 36:
            mx = (a[0] + b[0]) // 2 + self.rng.randint(-9, 9)
            my = (a[1] + b[1]) // 2 + self.rng.randint(-9, 9)
            m = (min(max(mx, 8), self.w - 9), min(max(my, 8), self.h - 9))
            self.carve_leg(a, m, width)
            self.carve_leg(m, b, width)
        else:
            self.carve_leg(a, b, width)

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

    def carve_room(self, r):
        """The Surveyor ("the main cavern is a near-mirrored diamond": a plain rectangle is one from the camera): a core
        rectangle set off-centre in r, with three lobes overlapping it, each of its own size and place, all inside r.
        Runs meet the room at the core's middle (`hub`)."""
        x0, y0, x1, y1 = r
        w, h = x1 - x0 + 1, y1 - y0 + 1
        rng = self.rng
        cw, ch = max(4, round(w * rng.uniform(0.6, 0.8))), max(4, round(h * rng.uniform(0.6, 0.8)))
        cx0, cy0 = x0 + rng.randint(0, w - cw), y0 + rng.randint(0, h - ch)
        self.carve_rect(cx0, cy0, cx0 + cw - 1, cy0 + ch - 1)
        self.hub[r] = (cx0 + cw // 2, cy0 + ch // 2)
        for _ in range(3):
            lw, lh = max(4, round(w * rng.uniform(0.35, 0.7))), max(4, round(h * rng.uniform(0.35, 0.7)))
            lx0 = rng.randint(max(x0, cx0 - lw + 2), min(x1 - lw + 1, cx0 + cw - 2))     # overlapping the core by 2 or more
            ly0 = rng.randint(max(y0, cy0 - lh + 2), min(y1 - lh + 1, cy0 + ch - 2))
            self.carve_rect(lx0, ly0, lx0 + lw - 1, ly0 + lh - 1)

    def stamp_entrance(self):
        ox, oy = self.spec["entrance"]
        for dy, row in enumerate(ENTRANCE):
            for dx, ch in enumerate(row):
                self.g[oy + dy][ox + dx] = ch
        self.rooms.append((ox + 1, oy + 1, ox + len(ENTRANCE[0]) - 2, oy + len(ENTRANCE) - 2))
        self.entrance_up = (ox + 3, oy + 2)
        self.entrance_box = (ox, oy, ox + len(ENTRANCE[0]) - 1, oy + len(ENTRANCE) - 1)

    def build(self):
        s, rng = self.spec, self.rng
        if "entrance" in s:
            self.stamp_entrance()
        tries = 0
        while len(self.rooms) < s["rooms"] and tries < 6000:
            tries += 1
            rw, rh = rng.randint(*s["room_w"]), rng.randint(*s["room_h"])
            x0, y0 = rng.randint(3, self.w - rw - 4), rng.randint(3, self.h - rh - 4)
            r = (x0, y0, x0 + rw - 1, y0 + rh - 1)
            if self.room_free(r):
                self.rooms.append(r)
        assert len(self.rooms) >= max(4, s["rooms"] - 3), "could not place the rooms"
        for r in self.rooms[1 if "entrance" in s else 0:]:
            self.carve_room(r)
        # a spanning tree (nearest first), then loops
        cs = [self.centre(r) for r in self.rooms]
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
        extra = int(len(links) * s["loops"])
        near = [p for p in pairs if p[0] < (self.w + self.h) * 0.4]
        rng.shuffle(near)
        for _, i, j in near[:extra]:
            links.add((i, j))
        wides = [w for w in range(s["run_w"][0], s["run_w"][1] + 1)]
        weights = [1.0 + (1.5 if w in (3, 4) else 0.0) for w in wides]
        for i, j in sorted(links):
            self.carve_run(cs[i], cs[j], rng.choices(wides, weights)[0])
        # side dens: a small room off a run, one 2-wide link
        for _ in range(s["dens"]):
            for _try in range(300):
                rw, rh = rng.randint(5, 8), rng.randint(5, 8)
                x0, y0 = rng.randint(3, self.w - rw - 4), rng.randint(3, self.h - rh - 4)
                r = (x0, y0, x0 + rw - 1, y0 + rh - 1)
                if not self.room_free(r, 4):
                    continue
                c = self.centre(r)
                spot = self.nearest_floor(c, 22)
                if spot is None:
                    continue
                self.carve_room(r)
                self.dens.append(r)
                self.carve_run(self.centre(r), spot, 2)
                break
        # dead ends: a 2-wide stub off a run, 8-18 tiles
        for _ in range(s["dead_ends"]):
            for _try in range(300):
                x, y = rng.randrange(3, self.w - 3), rng.randrange(3, self.h - 3)
                if self.g[y][x] != ".":
                    continue
                dx, dy = rng.choice(D4)
                px, py = dy, dx
                n = rng.randint(8, 18)
                if self.g[y + dy][x + dx] != "#":
                    continue
                ok = True
                for k in range(1, n + 1 + MIN_WALL):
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
                    for k in range(1, n + 1):
                        for o in (0, 1):
                            self.carve(x + dx * k + px * o, y + dy * k + py * o)
                    break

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
        3-5 long and 1-2 deep stood out from a wall where every run stays 2 wide and whole and no wall thinner than MIN_WALL."""
        rng = self.rng
        edge = [(x, y) for y in range(2, self.h - 2) for x in range(2, self.w - 2)
                if self.g[y][x] == "." and any(self.g[y + dy][x + dx] == "#" for dx, dy in D4)]
        rng.shuffle(edge)
        n = len(edge)
        for x, y in edge[: n // 5]:
            dx, dy = rng.choice(D4)
            if self.g[y + dy][x + dx] != "#":
                continue
            bw, bh = rng.randint(2, 3), rng.randint(2, 3)
            x0 = x + dx - (bw - 1 if dx < 0 else 0) + (rng.randint(-1, 0) if dx == 0 else 0)
            y0 = y + dy - (bh - 1 if dy < 0 else 0) + (rng.randint(-1, 0) if dy == 0 else 0)
            if x0 < 3 or y0 < 3 or x0 + bw > self.w - 3 or y0 + bh > self.h - 3:
                continue
            self.carve_rect(x0, y0, x0 + bw - 1, y0 + bh - 1)
        self.thicken()
        edge = [(x, y) for y in range(4, self.h - 4) for x in range(4, self.w - 4)
                if self.g[y][x] == "." and any(self.g[y + dy][x + dx] == "#" for dx, dy in D4)]
        rng.shuffle(edge)
        for x, y in edge[: len(edge) // 10]:
            if self.g[y][x] != ".":
                continue
            dx, dy = rng.choice([d for d in D4 if self.g[y + d[1]][x + d[0]] == "#"])
            px, py = dy, dx
            n, deep = rng.randint(3, 5), rng.randint(1, 2)
            off = rng.randint(1 - n, 0)
            cells = [(x - dx * k + px * (off + i), y - dy * k + py * (off + i)) for k in range(deep) for i in range(n)]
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
                    if self.g[y][x] == "#" and not keep[y][x]:
                        self.g[y][x] = "."
                        changed = True
            for part in self.islands():
                for x, y in part:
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
                        if self.g[cy][cx] == "#":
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
        return 0 <= x < self.w and 0 <= y < self.h and self.g[y][x] not in "#~ "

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
                    if self.g[y + dy][x + dx] == "#" and self.inside(x + dx, y + dy):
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
                    and (x, y) not in keepset and abs(x - self.up[0]) + abs(y - self.up[1]) > 8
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

    def add_vents(self):
        n = self.spec.get("vents", 0)
        tiles = [t for t in self.floor_tiles() if self.g[t[1]][t[0]] == "."]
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
            return self.g[y][x] == "." and max(abs(x - self.up[0]), abs(y - self.up[1])) >= NO_SPAWN + 1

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

    def rows(self):
        return ["".join(r) for r in self.g]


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
            f.add_pools()
            f.add_vents()
            f.start()
            f.spawn()
            f.check()
            f.attempt = attempt
            return f
        except (AssertionError, ValueError, IndexError, KeyError) as e:
            last = e
    raise SystemExit("floor %s failed 40 seeds: %s" % (spec["id"], last))


# --- output -----------------------------------------------------------------------------------------------------------
def gd_floor(f):
    s, look = f.spec, f.spec["look"]
    a = look["ambient"]
    spawns = ", ".join('"%s": "%s"' % (ch, kind) for ch, (kind, _) in s["kinds"].items())
    pool = '\t\t"impassable_ground": ["~"],\n' if s.get("pools") else ""
    ground = '{".": "floor", "~": "water"}' if s.get("pools") else '{".": "floor"}'
    span = '{"floor": 3.0, "water": 8.0}' if s.get("pools") else '{"floor": 3.0}'
    lines = [
        '\t"%s": {' % s["id"],
        '\t\t"name": "%s",' % s["name"],
        '\t\t"ambience": "%s",' % look["ambience"],
        '\t\t"theme": "%s",' % look["theme"],
        ('\t\t"mouth": ["%s", "%s"],' % s["mouth"]) if s.get("mouth") else None,
        '\t\t"ambient": Color(%s, %s, %s),' % a,
        '\t\t"respawns": false,',
        '\t\t"default_ground": "floor",',
        '\t\t"ground": %s,' % ground,
        pool.rstrip("\n") if pool else None,
        '\t\t"ground_span": %s,' % span,
        '\t\t"splat": {"relief": {"floor": 0.3}, "patch_strength": 0.18, "wall_shadow": 0.65},',
        '\t\t"grade": %s,' % look["grade"],
        '\t\t"decals": {"floor": [["crack", "bones", "ash"], 0.14]},',
        '\t\t"glow_chance": %s,' % look["glow_chance"],
        '\t\t"torch_chance": %s,' % s["torch"],
        '\t\t"blocks": {"#": {"top": "wall_top", "side": "wall_side", "side_alt": "wall_side_1", "h": 44}},',
        '\t\t"minimap": "explored",',
        '\t\t"floor_respawn": 180.0,',
        '\t\t"leash": 18,',
        ('\t\t"elite_chance": %s,' % s["elite"]) if s.get("elite", ELITE_CHANCE) != ELITE_CHANCE else None,
        '\t\t"spawns": {%s},' % spawns,
        '\t\t"gauntlet": {"kinds": [%s], "count": %d},' % (", ".join('"%s"' % k for k in s["gauntlet"]), s["gauntlet_n"]),
        '\t\t"portals": {',
        ('\t\t\t"<": {"to": "%s", "at": "%s", "label": "%s", "color": Color(0.55, 0.75, 1.0), "stair": true, "down": false},' % (s["up"][0], s["up"][1], s["up_name"]))
        if s.get("up_stair", True) else
        ('\t\t\t"<": {"to": "%s", "at": "%s", "label": "%s", "color": Color(0.4, 0.7, 1.0)},' % (s["up"][0], s["up"][1], s["up_name"])),
        '\t\t\t">": {"to": "%s", "at": "%s", "label": "%s", "color": Color(1.0, 0.8, 0.45), "stair": true, "down": true},' % (s["down"][0], s["down"][1], s["down_name"]),
        '\t\t},',
        '\t\t"rows": [',
    ]
    lines = [ln for ln in lines if ln is not None]
    lines += ['\t\t\t"%s",' % r for r in f.rows()]
    lines += ['\t\t],', '\t},']
    return "\n".join(lines)


def write_gd(floors):
    head = (
        "# Generated by tools/gen_dungeon.py (T71): do not edit by hand. Dungeon floors, merged into the maps world.gd `load_map` knows.\n"
        "# Each floor: `<` (stair up) with `u` beside it where a stair down from the floor above lands you, `>` with `v` beside it\n"
        "# where a stair up from the floor below does, `S` a start tile, `~` water (the Drowned Crypts). T72/T73 hook the floors up\n"
        "# to the hand-made ones (`warrens`, `warrens_den`, `hollow`, `hollow_chamber`, whose maps must carry `u` and `v`).\n"
        "extends RefCounted\n\nconst FLOORS := {\n")
    body = "\n".join(gd_floor(f) for f in floors)
    with open(os.path.join(ROOT, "data", "dungeons.gd"), "w") as fh:
        fh.write(head + body + "\n}\n")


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
        print("%-10s %dx%d rooms %d path %d (target %s) spawns %s seed try %d" % (
            f.spec["id"], f.w, f.h, len(f.rooms), f.path_len, f.spec["target"], f.counts, f.attempt))
    if "--check" in sys.argv:
        return
    write_gd(floors)
    mock = os.path.join(ROOT, "tools", "mockups")
    for f in floors:
        preview(f).save(os.path.join(mock, "floor_%s.png" % f.spec["id"]))
    sheet(floors).save(os.path.join(mock, "floors.png"))


if __name__ == "__main__":
    main()
