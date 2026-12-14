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

Every floor is checked: all floor tiles connected, `<` to `>` within its target, nothing within 6 of `<`.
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
        self.entrance_up = None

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

    @staticmethod
    def centre(r):
        return ((r[0] + r[2]) // 2, (r[1] + r[3]) // 2)

    def stamp_entrance(self):
        ox, oy = self.spec["entrance"]
        for dy, row in enumerate(ENTRANCE):
            for dx, ch in enumerate(row):
                self.g[oy + dy][ox + dx] = ch
        self.rooms.append((ox + 1, oy + 1, ox + len(ENTRANCE[0]) - 2, oy + len(ENTRANCE) - 2))
        self.entrance_up = (ox + 3, oy + 2)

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
            self.carve_rect(*r)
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
                self.carve_rect(*r)
                self.dens.append(r)
                self.carve_run(c, spot, 2)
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
                for k in range(1, n + 1):
                    for o in (-1, 0, 1, 2):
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
        """Edges that are not ruler-straight: 2x2..3x3 bulges out of a run, and single nibbles that keep every run 2 wide."""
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
        edge = [(x, y) for y in range(3, self.h - 3) for x in range(3, self.w - 3)
                if self.g[y][x] == "." and any(self.g[y + dy][x + dx] == "#" for dx, dy in D4)]
        rng.shuffle(edge)
        for x, y in edge[: len(edge) // 4]:
            if self.g[y][x] != ".":
                continue
            self.g[y][x] = "#"
            ring = [(x + dx, y + dy) for dx, dy in D8 if self.open(x + dx, y + dy)]
            ok = all(self.in_block(a, b) for a, b in ring)
            if ok:
                # the open neighbours stay one piece round it (no run is cut)
                seq = [self.open(x + dx, y + dy) for dx, dy in ((0, -1), (1, -1), (1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1))]
                turns = sum(seq[i] != seq[(i + 1) % 8] for i in range(8))
                ok = turns <= 2
            if not ok:
                self.g[y][x] = "."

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
        x0, y0, x1, y1 = room
        best = None
        for y in range(y0, y1):
            for x in range(x0, x1):
                rim = x in (x0, x1 - 1) or y in (y0, y1 - 1) or x == x1 - 2 or y == y1 - 2
                if not rim and not (x == x0 + 1 or y == y0 + 1):
                    continue
                if all(self.g[yy][xx] == "." for xx, yy in ((x, y), (x + 1, y), (x, y + 1), (x + 1, y + 1))):
                    d = dist.get((x, y), -1)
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
        for x, y in self.path(self.up, self.down):      # the way and the gauntlet's width stay dry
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
        s, rng = self.spec, self.rng
        dist = self.bfs(self.up)
        far = max(dist.values())
        chars = list(s["kinds"].items())
        total = sum(w for _, (_, w) in chars)
        lo, hi = s["spawn"]
        self.counts = {}
        for (x, y), d in dist.items():
            if self.g[y][x] != ".":
                continue
            if max(abs(x - self.up[0]), abs(y - self.up[1])) < NO_SPAWN + 1:
                continue
            t = (d / far) ** 1.3
            if rng.random() < lo + (hi - lo) * t:
                pick = rng.uniform(0, total)
                for ch, (kind, w) in chars:
                    pick -= w
                    if pick <= 0:
                        self.g[y][x] = ch
                        self.counts[kind] = self.counts.get(kind, 0) + 1
                        break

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
            f.wander()
            f.place_stairs()
            f.start_pos = None
            f.widen_gauntlet()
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
