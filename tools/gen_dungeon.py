#!/usr/bin/env python3
"""T71: dungeon floors from a seed and a few numbers per floor.

Writes data/dungeons.gd (`FLOORS`, merged into the maps `world.gd` `load_map` knows) and a preview per floor,
tools/mockups/floor_<id>.png, plus the contact sheet tools/mockups/floors.png.

A floor is: rooms (count, sizes) joined by runs 1-3 tiles wide (Mir's narrow passages), extra links so a pack can be
led round and lost (`loops`), dead ends, side dens, `<` and `>` far apart (a path-length target), the last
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
GAUNTLET_LEN = 25      # tiles of the way before `>` that are widened
GAUNTLET_W = 5         # ... to this many tiles wide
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
ELITE_CHANCE = 0.06    # MonsterTypes.ELITE["chance"]; a floor's "elite" overrides it ("elite_chance")

FLOORS = [
    {   # T72 floor 2: tangled narrow runs, side dens, ember vents; the chamber before the boss holds `>`
        "id": "warrens_2", "name": "The Deep Runs", "look": WARRENS_LOOK, "seed": 7201,
        "size": (70, 70), "rooms": 11, "room_w": (6, 11), "room_h": (5, 9),
        "run_w": (1, 3), "loops": 0.45, "dead_ends": 7, "dens": 4, "vents": 6,
        "target": (90, 150), "spawn": (0.010, 0.050), "torch": 0.30,
        "kinds": {"a": ("ashen", 3), "c": ("cub", 2)}, "gauntlet": ["ashen", "cub"], "gauntlet_n": 8,
        "up": ("warrens", "v"), "down": ("warrens_den", "u"), "up_name": "Up", "down_name": "Down",
    },
    {   # T73 floor 2: rooms of niches and bone-lined runs
        "id": "hollow_2", "name": "The Ossuary", "look": HOLLOW_LOOK, "seed": 7301,
        "size": (80, 80), "rooms": 14, "room_w": (6, 12), "room_h": (5, 10),
        "run_w": (1, 2), "loops": 0.35, "dead_ends": 8, "dens": 6, "vents": 0,
        "target": (85, 150), "spawn": (0.010, 0.045), "torch": 0.25,
        "kinds": {"w": ("barrow", 3), "g": ("gloom", 2)}, "gauntlet": ["barrow", "gloom"], "gauntlet_n": 8,
        "up": ("hollow", "v"), "down": ("hollow_3", "u"), "up_name": "Up", "down_name": "Down",
    },
    {   # T73 floor 3: flooded galleries (`~` water to go round), the darkest, more elites at the way down
        "id": "hollow_3", "name": "The Drowned Crypts", "look": CRYPTS_LOOK, "seed": 7302, "elite": 0.15,
        "size": (80, 80), "rooms": 12, "room_w": (7, 13), "room_h": (6, 11),
        "run_w": (1, 3), "loops": 0.40, "dead_ends": 6, "dens": 5, "vents": 0, "pools": 9,
        "target": (85, 150), "spawn": (0.012, 0.055), "torch": 0.12,
        "kinds": {"w": ("barrow", 3), "g": ("gloom", 2)}, "gauntlet": ["barrow", "gloom"], "gauntlet_n": 10,
        "up": ("hollow_2", "v"), "down": ("hollow_chamber", "u"), "up_name": "Up", "down_name": "Down",
    },
]

D4 = ((1, 0), (-1, 0), (0, 1), (0, -1))


class Floor:
    def __init__(self, spec, seed):
        self.spec = spec
        self.rng = random.Random(seed)
        self.w, self.h = spec["size"]
        self.g = [["#"] * self.w for _ in range(self.h)]
        self.rooms = []      # (x0, y0, x1, y1) inclusive
        self.dens = []

    # -- carving ------------------------------------------------------------------------------------------------
    def inside(self, x, y):
        return 1 <= x < self.w - 1 and 1 <= y < self.h - 1

    def carve(self, x, y):
        if self.inside(x, y):
            self.g[y][x] = "."

    def carve_rect(self, x0, y0, x1, y1):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.carve(x, y)

    def carve_run(self, a, b, width):
        """An L-shaped run from a to b, `width` tiles wide (horizontal first or vertical first, at random)."""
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

    def room_free(self, r, pad=2):
        x0, y0, x1, y1 = r
        if x0 < 2 or y0 < 2 or x1 > self.w - 3 or y1 > self.h - 3:
            return False
        for o in self.rooms + self.dens:
            if not (x1 + pad < o[0] or o[2] + pad < x0 or y1 + pad < o[1] or o[3] + pad < y0):
                return False
        return True

    @staticmethod
    def centre(r):
        return ((r[0] + r[2]) // 2, (r[1] + r[3]) // 2)

    def build(self):
        s, rng = self.spec, self.rng
        tries = 0
        while len(self.rooms) < s["rooms"] and tries < 4000:
            tries += 1
            rw, rh = rng.randint(*s["room_w"]), rng.randint(*s["room_h"])
            x0, y0 = rng.randint(2, self.w - rw - 3), rng.randint(2, self.h - rh - 3)
            r = (x0, y0, x0 + rw - 1, y0 + rh - 1)
            if self.room_free(r):
                self.rooms.append(r)
        assert len(self.rooms) >= max(4, s["rooms"] - 2), "could not place the rooms"
        for r in self.rooms:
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
        near = [p for p in pairs if p[0] < (self.w + self.h) * 0.45]
        rng.shuffle(near)
        for _, i, j in near[:extra]:
            links.add((i, j))
        for i, j in sorted(links):
            self.carve_run(cs[i], cs[j], rng.randint(*s["run_w"]))
        # side dens: a small room off a run, one narrow link
        for _ in range(s["dens"]):
            for _try in range(200):
                rw, rh = rng.randint(3, 5), rng.randint(3, 5)
                x0, y0 = rng.randint(2, self.w - rw - 3), rng.randint(2, self.h - rh - 3)
                r = (x0, y0, x0 + rw - 1, y0 + rh - 1)
                if not self.room_free(r, 3):
                    continue
                c = self.centre(r)
                spot = self.nearest_floor(c, 14)
                if spot is None:
                    continue
                self.carve_rect(*r)
                self.dens.append(r)
                self.carve_run(c, spot, 1)
                break
        # dead ends: a 1-wide stub off a run, turning once, 4-9 tiles
        for _ in range(s["dead_ends"]):
            for _try in range(200):
                x, y = rng.randrange(2, self.w - 2), rng.randrange(2, self.h - 2)
                if self.g[y][x] != "." or not self.is_run_edge(x, y):
                    continue
                dx, dy = rng.choice(D4)
                n = rng.randint(4, 9)
                ok = all(self.inside(x + dx * k, y + dy * k) and self.walls_around(x + dx * k, y + dy * k, (dx, dy))
                         for k in range(2, n + 1))
                if ok:
                    for k in range(1, n + 1):
                        self.carve(x + dx * k, y + dy * k)
                    break

    def is_run_edge(self, x, y):
        return sum(self.g[y + dy][x + dx] == "." for dx, dy in D4) >= 3

    def walls_around(self, x, y, d):
        """The tile and its sides are solid (so a stub stays 1 wide and touches no other run)."""
        for dx, dy in ((0, 0), (d[1], d[0]), (-d[1], -d[0])):
            xx, yy = x + dx, y + dy
            if not (1 <= xx < self.w - 1 and 1 <= yy < self.h - 1) or self.g[yy][xx] != "#":
                return False
        return True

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
            dist = self.bfs(a)
            for j, b in enumerate(cs):
                if i != j and b in dist and lo <= dist[b] <= hi:
                    cands.append((dist[b], i, j))
        assert cands, "no room pair within the path target"
        cands.sort(reverse=True)
        _, i, j = cands[rng.randrange(min(4, len(cands)))]
        # `<` and `>` with a landing tile beside each (u beside `<`, v beside `>`, the gym's way) and S for the start
        self.up = self.stair_spot(self.rooms[i], "<", "u")
        self.down = self.stair_spot(self.rooms[j], ">", "v")
        # the best path may have shifted by the offset from the centres; the target is checked in `check`

    def stair_spot(self, room, ch, land):
        x0, y0, x1, y1 = room
        # against the room's north wall: the stair at a floor tile whose north is wall, its landing on the east
        for _ in range(100):
            x, y = self.rng.randint(x0 + 1, x1 - 2), self.rng.randint(y0 + 1, y1 - 1)
            if all(self.g[yy][xx] == "." for xx, yy in ((x, y), (x + 1, y), (x, y + 1), (x + 1, y + 1))):
                self.g[y][x] = ch
                self.g[y][x + 1] = land
                return (x, y)
        x, y = self.centre(room)
        self.g[y][x], self.g[y][x + 1] = ch, land
        return (x, y)

    def widen_gauntlet(self):
        full = self.path(self.up, self.down)
        # a stair marker must survive; widen with a disc round each of the last tiles
        r = GAUNTLET_W // 2
        for x, y in full[-GAUNTLET_LEN:]:
            for dy in range(-r, r + 1):
                for dx in range(-r, r + 1):
                    if self.g[y + dy][x + dx] == "#" and self.inside(x + dx, y + dy):
                        self.g[y + dy][x + dx] = "."
        self.gauntlet_path = full[-GAUNTLET_LEN:]

    def add_pools(self):
        """Flooded galleries: `~` blobs in rooms, kept only where every floor tile stays connected."""
        n = self.spec.get("pools", 0)
        rng = self.rng
        done = 0
        keep = self.path(self.up, self.down)
        keepset = set(keep)
        for _try in range(n * 40):
            if done >= n:
                break
            r = rng.choice(self.rooms)
            cx, cy = rng.randint(r[0] + 1, r[2] - 1), rng.randint(r[1] + 1, r[3] - 1)
            rad = rng.randint(1, 3)
            blob = [(x, y) for y in range(cy - rad, cy + rad + 1) for x in range(cx - rad, cx + rad + 1)
                    if (x - cx) ** 2 + (y - cy) ** 2 <= rad * rad + 1 and self.g[y][x] == "."
                    and (x, y) not in keepset and abs(x - self.up[0]) + abs(y - self.up[1]) > 4
                    and abs(x - self.down[0]) + abs(y - self.down[1]) > 4]
            if len(blob) < 2:
                continue
            for x, y in blob:
                self.g[y][x] = "~"
            tiles = self.floor_tiles()
            if len(self.bfs(self.up)) != len(tiles) or self.touches_edge_pool(blob):
                for x, y in blob:
                    self.g[y][x] = "."
            else:
                done += 1

    def touches_edge_pool(self, blob):
        return False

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
        # the last GAUNTLET_LEN tiles are wide: every one has GAUNTLET_W cells across it in x or y
        for x, y in self.gauntlet_path[:-2]:
            r = GAUNTLET_W // 2
            ok = all(self.walkable(x + dx, y + dy) or (x + dx, y + dy) == self.down
                     for dx in range(-r, r + 1) for dy in range(-r, r + 1))
            assert ok, "gauntlet not widened at %s" % ((x, y),)
        self.path_len = dist[self.down]
        self.spec_check = True

    def rows(self):
        return ["".join(r) for r in self.g]


def make(spec):
    for attempt in range(30):
        f = Floor(spec, spec["seed"] + 1000 * attempt)
        try:
            f.build()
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
    raise SystemExit("floor %s failed 30 seeds: %s" % (spec["id"], last))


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
        '\t\t\t"<": {"to": "%s", "at": "%s", "label": "%s", "color": Color(0.55, 0.75, 1.0), "stair": true, "down": false},' % (s["up"][0], s["up"][1], s["up_name"]),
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
