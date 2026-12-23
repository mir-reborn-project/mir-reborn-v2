"""The Geographer (owner request, 2026-12-21): could this land exist? A sniff test, not a survey.

  python3 tools/geo_check.py                    Saltmere's rules, one line each
  python3 tools/geo_check.py --png <out.png>    also the map, 3 px a tile in each ground's on-screen colour, every
                                                flagged tile marked in its rule's colour (the key is printed)
  python3 tools/geo_check.py --where <rule>     every flagged place of one rule, not just the worst three

Rules: beach, bank, shore, causes, straight, colour (what lies beside what), and since T172 how the land rises and the
water runs: `stream` (a stream's tiles meet along an edge, and each river runs unbroken from a pool to the sea), `uphill` (no
bed climbs downstream) and `steps` (a face is one of the rock kit's heights; its line also gives the share of soft slopes).

Owner: "It just has to pass the sniff test" (lawn-green grass straight against sand; a river with no bank, only a
change in flat texture). Hyper-realism and scale are not the target. Each rule names what real land does and how
far a map may stray from it. It reads the map's rows (data/world_saltmere.gd) and the ground photos (tiles/<theme>/),
never the game; the Geographer agent (.claude/agents/geographer.md) judges what only a shot shows.

A rule's fix comes from the ladder in .claude/rules/world.md ("The Geographer"), cheapest first: existing grounds
re-laid, shader tints from per-tile data the shader already holds, existing decals, heights; a new ground photo
last (Saltmere holds all 12 of SPLAT_MAX). Exit code is always 0 (it lists, never fails). Run from the repo root.
"""
import argparse, colorsys, json, os, re, sys
import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAPS = {"saltmere": "data/world_saltmere.gd"}   # map id -> its rows file (the outdoor maps; dungeons are rock)
TOWN = (88, 176, 80, 80)                         # data/maps.gd TOWN and the town's 80x80

# What real land does. Each table is the sniff test, kept short on purpose.
NATURAL = {"grass", "sand", "heath", "mud", "scree", "burnt", "frostgrass", "water"}   # dirt, soil, cobble, planks: people
BANK = {"mud", "sand", "scree", "dirt", "cobble", "planks"}    # what a river's or the sea's edge may be on the level
# Pairs that never meet on the level without something between (a band of another ground, a rise, a wall).
BAND = {
    ("grass", "sand"): "a beach runs sand, then dune grass (straw, sparse, tussocky), then turf: green turf meets "
                       "bare sand only where it is mown",
    ("frostgrass", "grass"): "frost lies by height and shade: a frost line on the level needs heath or scree between",
    ("frostgrass", "sand"): "frosted moor on a beach",
    ("soil", "sand"): "a ploughed field running onto bare sand",
    ("burnt", "sand"): "a burn on bare sand (nothing there to burn)",
}
NEEDS = {   # a ground that is there for a reason: the reason within so many tiles
    "sand": ("water", 10, "sand lies where water sorted it: a beach, a dune, a river's bar"),
    "mud": ("water", 8, "mud lies in wet low ground: a marsh, a bank, a ford"),
    "scree": ("rock", 3, "scree is rock fallen from a face above it"),
}
STRAIGHT = 10          # a border between two natural grounds that runs dead straight this many tiles reads drawn
RIVER_OPEN = 0.45      # water whose 15x15 round it is under this share water is a river or a creek, not the sea
BANK_RUN = 3           # this many river-edge tiles in a row of turf straight into the water: no bank
LIP_M = 0.3            # T162, T166: a map with heights: turf this much over the water beside it is a bank (a lip its slope shows)
# On-screen CIELAB chroma ceilings, from photos of the real thing in daylight: rough turf 25-35 (a watered lawn 40+),
# frosted grass and dry sand under 30, heather moor and scree well under (bracken in autumn is the rust that passes 30).
# Past them a ground reads dyed: the lawn, the rust. The decals are not counted (on 2026-12-21 they were all olive).
CHROMA = {"grass": 34, "frostgrass": 26, "heath": 30, "sand": 30, "dirt": 30, "soil": 34, "scree": 20, "mud": 18,
          "burnt": 14}

HEIGHTS_M = (2.66, 5.32, 10.64)     # T172: the rock kit's faces (render_rocks.py), so the only heights a step may have
STEP_TOL = 0.45       # metres a step's height may be out by (the benches roll 0.1 m a tile across a face and its foot)
FACE_M = 1.3          # a drop of this much in a tile is a face, not a slope (elevation.gd STEEP_HI)
POOL_N = 14           # water tiles within 5 of a river's source: the pool it rises in (its own line is about 10)
UP_TOL = 0.05         # metres a stream's bed may rise over a reach upstream of it
KEY = {"stream": (0, 255, 160), "uphill": (120, 160, 255), "steps": (255, 255, 255), "beach": (255, 0, 255), "bank": (255, 40, 40), "shore": (255, 150, 0), "causes": (0, 220, 255),
       "straight": (255, 255, 0)}


def rock_pieces(src):
    """[(x, y, id)] of a rows file's ROCKS: "id", "id:n" (its variant) or "a|b" (two at one tile)."""
    return [(int(x), int(y), one.split(":")[0]) for x, y, ids in
            re.findall(r'Vector2i\((-?\d+), (-?\d+)\): "([^"]+)"', src.split("const ROCKS := {")[-1].split("\n}")[0]) for one in ids.split("|")]


def parse_map(map_id):
    """The map's legend from data/maps.gd: ground chars, block chars (rock or built), grade, steep shores."""
    src = open(os.path.join(ROOT, "data/maps.gd")).read()

    def match(text, i):
        """The end of the dict opening at text[i], by brace depth, skipping strings ("}" is a tile char) and comments."""
        d = 0
        while True:
            c = text[i]
            if c == '"':
                i = text.index('"', i + 1)
            elif c == "#":
                i = text.index("\n", i)
            elif c in "{}":
                d += 1 if c == "{" else -1
                if d == 0:
                    return i + 1
            i += 1
    start = src.index('"%s": {' % map_id)
    body = src[start:match(src, src.index("{", start))]

    def block(key):
        j = body.index('"%s": {' % key) + len(key) + 4
        return body[j:match(body, j)]
    ground = dict(re.findall(r'"(.)": "(\w+)"', block("ground")))
    blocks = block("blocks")
    rock = set(re.findall(r'"(.)": \{"top": "rock_top"', blocks))
    built = set(re.findall(r'"(.)": \{', blocks)) - rock
    built |= set(re.findall(r'"(.)": "\w+"', block("buildings")))
    grade = {k: float(v) for k, v in re.findall(r'"(saturation|contrast|brightness)": ([\d.]+)', block("grade"))}
    tint = re.search(r'"tint": Color\(([\d.]+), ([\d.]+), ([\d.]+)\)', block("grade"))
    grade["tint"] = np.array([float(t) for t in tint.groups()]) if tint else np.ones(3)
    steep = []
    for m in re.finditer(r'Rect2i\(Vector2i\((\d+), (\d+)\)( \+ TOWN)?, Vector2i\((\d+), (\d+)\)\)',
                         body[body.index('"shore_steep"'):].split("\n")[0] if '"shore_steep"' in body else ""):
        x, y, w, h = int(m[1]), int(m[2]), int(m[4]), int(m[5])
        if m[3]:
            x, y = x + TOWN[0], y + TOWN[1]
        steep.append((x, y, w, h))
    theme = re.search(r'"theme": "(\w+)"', body)[1]
    default = re.search(r'"default_ground": "(\w+)"', body)
    return ground, rock, built, grade, steep, theme, default[1] if default else "grass"


def load(map_id):
    ground, rock, built, grade, steep, theme, default = parse_map(map_id)
    src = open(os.path.join(ROOT, MAPS[map_id])).read()
    rows = re.findall(r'^\t"(.*)",?$', src.split("const ROWS := [")[1].split("\n]")[0], re.M)
    h, w = len(rows), len(rows[0])
    names = sorted(set(ground.values()) | {default})
    gi = {n: i for i, n in enumerate(names)}
    G = np.full((h, w), -1, int)          # ground index; -1 none (rock, built)
    ROCK = np.zeros((h, w), bool)
    WALL = np.zeros((h, w), bool)         # built: houses, the rampart's and the rock pieces' feet ('|')
    inherit = []
    for y, row in enumerate(rows):
        for x, c in enumerate(row):
            if c in ground:
                G[y, x] = gi[ground[c]]
            elif c in rock:
                ROCK[y, x] = True
            elif c in built or c == "|":
                WALL[y, x] = True
            else:
                inherit.append((x, y))
    for x, y in inherit:   # props and markers take the most common ground round them (world.gd's pass 2)
        n = G[max(0, y - 1):y + 2, max(0, x - 1):x + 2].ravel()
        n = n[n >= 0]
        G[y, x] = np.bincount(n).argmax() if n.size else gi[default]
    # the rock pieces (the headland's tall runs, crags, boulders, the weir, T163's cliffs): rock for scree and a shore,
    # by their footprints (data/props.gd rockfoot_<id>: '#' solid, 's' a stair); a piece with none, its top-left 2x2
    anchors = open(os.path.join(ROOT, "data/props.gd")).read()
    feet = {k: v for k, v in re.findall(r'"%s/rockfoot_(\w+)":\s*(\[[^\]]*\])' % theme, anchors)}
    for x, y, piece in rock_pieces(src):
        if piece.startswith(("hedge", "rampart")):
            continue
        if piece in feet:
            fw, fd, mask = json.loads(feet[piece])[:3]
            for k, c in enumerate(mask):
                if c in "#s" and 0 <= y + k // fw < h and 0 <= x + k % fw < w:
                    ROCK[y + k // fw, x + k % fw] = True
        else:
            ROCK[y:y + 2, x:x + 2] |= True
    # T162: the land's heights, if the rows' file has them (elevation.gd's two characters a tile, centimetres)
    HM = None
    if "const HEIGHTS := [" in src:
        alpha = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz-_"
        hrows = re.findall(r'^\t"(.*)",?$', src.split("const HEIGHTS := [")[1].split("\n]")[0], re.M)
        HM = np.array([[(alpha.index(r[2 * i]) * 64 + alpha.index(r[2 * i + 1])) * 0.01 for i in range(w)] for r in hrows])
    return names, G, ROCK, WALL, grade, steep, theme, HM


def screen_colour(path, grade):
    """A ground photo's mean colour as the screen shows it in daylight (lighting.gdshader's grade)."""
    c = np.asarray(Image.open(path).convert("RGB"), float).reshape(-1, 3).mean(0) / 255
    lum = c @ np.array([0.299, 0.587, 0.114])
    c = lum + (c - lum) * grade.get("saturation", 1)
    c = (c - 0.5) * grade.get("contrast", 1) + 0.5
    return np.clip(c * grade["tint"] * grade.get("brightness", 1), 0, 1)


def lab(c):
    c = np.where(c > 0.04045, ((c + 0.055) / 1.055) ** 2.4, c / 12.92)
    xyz = np.array([[0.4124, 0.3576, 0.1805], [0.2126, 0.7152, 0.0722], [0.0193, 0.1192, 0.9505]]) @ c
    xyz /= np.array([0.9505, 1.0, 1.089])
    f = np.where(xyz > 0.008856, np.cbrt(xyz), 7.787 * xyz + 16 / 116)
    return np.array([116 * f[1] - 16, 500 * (f[0] - f[1]), 200 * (f[1] - f[2])])


def dist_to(mask, cap):
    """Chebyshev distance in tiles to the nearest True tile, capped (cap+1 past it)."""
    d = np.where(mask, 0, cap + 1)
    for k in range(1, cap + 1):
        grown = np.zeros_like(mask)
        p = np.pad(d <= k - 1, 1)
        for dy in (0, 1, 2):
            for dx in (0, 1, 2):
                grown |= p[dy:dy + mask.shape[0], dx:dx + mask.shape[1]]
        d = np.where((d > k) & grown, k, d)
    return d


def window_share(mask, r):
    """The share of True in the (2r+1)^2 round each tile; past the map's edge counts as True (open sea runs on)."""
    p = np.pad(mask.astype(float), r, constant_values=1.0)
    s = p.cumsum(0).cumsum(1)
    s = np.pad(s, ((1, 0), (1, 0)))
    n = 2 * r + 1
    tot = s[n:, n:] - s[:-n, n:] - s[n:, :-n] + s[:-n, :-n]
    return tot / (n * n)


def clusters(mask):
    """8-connected groups of True tiles, biggest first: (size, x0, y0, x1, y1)."""
    seen = np.zeros_like(mask)
    out = []
    h, w = mask.shape
    for y, x in zip(*np.nonzero(mask)):
        if seen[y, x]:
            continue
        stack, xs, ys = [(y, x)], [], []
        seen[y, x] = True
        while stack:
            cy, cx = stack.pop()
            xs.append(cx); ys.append(cy)
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    ny, nx = cy + dy, cx + dx
                    if 0 <= ny < h and 0 <= nx < w and mask[ny, nx] and not seen[ny, nx]:
                        seen[ny, nx] = True
                        stack.append((ny, nx))
        out.append((len(xs), min(xs), min(ys), max(xs), max(ys)))
    return sorted(out, reverse=True)


def where(x, y):
    tx, ty, tw, th = TOWN
    if tx <= x < tx + tw and ty <= y < ty + th:
        return "the town (%d, %d)+TOWN" % (x - tx, y - ty)
    dx, dy = x - (tx + tw // 2), y - (ty + th // 2)
    ang = (np.degrees(np.arctan2(dx, -dy)) + 360 + 22.5) % 360
    side = ["N", "NE", "E", "SE", "S", "SW", "W", "NW"][int(ang // 45)]
    return "%s of the town" % side


def places(cl, n=3):
    return "; ".join("%d tiles at x %d-%d, y %d-%d (%s)" % (s, x0, x1, y0, y1, where((x0 + x1) // 2, (y0 + y1) // 2))
                     for s, x0, y0, x1, y1 in cl[:n])


def check(map_id, png=None, only=None):
    names, G, ROCK, WALL, grade, steep, theme, HM = load(map_id)
    h, w = G.shape
    idx = {n: i for i, n in enumerate(names)}
    is_ = lambda n: G == idx[n] if n in idx else np.zeros_like(ROCK)
    water = is_("water")
    flags = {k: np.zeros((h, w), bool) for k in KEY}
    lines = []

    def neighbours(a):   # True where a 4-neighbour is True
        p = np.pad(a, 1)
        return p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:]

    # beach: pairs that need a band between them
    rows = []
    for (a, b), why in BAND.items():
        if a in idx and b in idx:
            touch = (is_(a) & neighbours(is_(b))) | (is_(b) & neighbours(is_(a)))
            if touch.any():
                flags["beach"] |= touch
                cl = clusters(touch)
                rows.append((touch.sum(), "%s|%s on %d tiles (%s): %s" % (a, b, touch.sum(), why, places(cl, 9 if only == "beach" else 2))))
    rows.sort(reverse=True)
    lines.append(("beach", not rows, "no pair that needs a band meets on the level" if not rows else
                  "  ".join(r for _, r in rows) if only == "beach" else "; ".join(r for _, r in rows[:2])
                  + ("; and %d more pairs" % (len(rows) - 2) if len(rows) > 2 else "")))

    # bank and shore: what the water's edge is made of
    river = water & (window_share(water, 7) < RIVER_OPEN)
    river = river | (water & neighbours(river) & (window_share(water, 7) < RIVER_OPEN + 0.1))
    sea = water & ~river
    soft = np.zeros((h, w), bool)
    for n in names:
        if n not in BANK and n != "water":
            soft |= is_(n)
    soft &= ~WALL & ~ROCK
    steep_m = np.zeros((h, w), bool)
    for x, y, sw, sh in steep:
        steep_m[y:y + sh, x:x + sw] = True
    hard = dist_to(ROCK | WALL, 1) <= 1          # a rock face, a quay or a wall at the water: a bank of its own
    if HM is not None:                           # T162: turf LIP_M or more over the lowest water beside it: a lip
        wh = np.pad(np.where(water, HM, np.inf), 1, constant_values=np.inf)
        low = np.min([wh[1 + b:h + 1 + b, 1 + a:w + 1 + a] for a in (-1, 0, 1) for b in (-1, 0, 1) if a or b], axis=0)
        hard = hard | (HM - low >= LIP_M - 1e-6)
    for kind, wet in (("bank", river), ("shore", sea)):
        edge = neighbours(wet) & ~water & ~ROCK & ~WALL
        bare = edge & soft & ~hard & ~steep_m
        # runs: a bare tile counts when BANK_RUN or more bare tiles lie in a row along the edge (8-connected group)
        cl = [c for c in clusters(bare) if c[0] >= BANK_RUN]
        keep = np.zeros_like(bare)
        for s, x0, y0, x1, y1 in cl:
            keep[y0:y1 + 1, x0:x1 + 1] |= bare[y0:y1 + 1, x0:x1 + 1]
        flags[kind] = keep
        share = 100.0 * (1 - keep.sum() / max(1, edge.sum()))
        what = "the river's" if kind == "bank" else "the sea's"
        lines.append((kind, not cl, "%s edge %d tiles, %.0f%% a bank (mud, sand, scree, dirt, a quay, rock, a steep shore, a lip)%s"
                      % (what, edge.sum(), share, "" if not cl else "; %d runs of turf straight into the water: %s"
                         % (len(cl), places(cl, 99 if only == kind else 3)))))

    # stream (T172): running water that meets the next of it only at a corner is a string of puddles
    town = np.zeros((h, w), bool)
    town[TOWN[1]:TOWN[1] + TOWN[3] + 24, TOWN[0]:TOWN[0] + TOWN[2]] = True
    wet = water | (is_("planks") & ~town)                 # (it runs on under a bridge's planks)
    for a, b, c, d in (((0, 0), (1, 1), (0, 1), (1, 0)), ((0, 1), (1, 0), (0, 0), (1, 1))):
        at = lambda q, A: A[q[0]:h - 1 + q[0], q[1]:w - 1 + q[1]]
        hit = at(a, wet) & at(b, wet) & ~at(c, wet) & ~at(d, wet) & ~(at(c, town) & at(d, town))
        for q in (a, b):
            at(q, flags["stream"])[...] |= hit
    n_c = flags["stream"].sum()
    broken = []
    if HM is not None and map_id == "saltmere":               # each river runs unbroken from a pool to the sea
        import province_base as PB
        sea_, todo = np.zeros((h, w), bool), [(h - 1, x) for x in range(w) if wet[h - 1, x]]
        while todo:                                            # (what the sea reaches by the tiles' edges)
            y, x = todo.pop()
            if 0 <= y < h and 0 <= x < w and wet[y, x] and not sea_[y, x]:
                sea_[y, x] = True
                todo += [(y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)]
        for R in PB.RIVERS.values():
            sx, sy = (int(round(v)) for v in R["pts"][0])
            if not sea_[max(0, sy - 1):sy + 2, sx - 1:sx + 2].any():
                broken.append("%s does not run from its source (%d, %d) to the sea" % (R["name"], sx, sy))
            elif sea_[max(0, sy - 5):sy + 6, sx - 5:sx + 6].sum() < POOL_N:
                broken.append("%s rises at (%d, %d) in no pool" % (R["name"], sx, sy))
    lines.append(("stream", not n_c and not broken, "; ".join(
        (["%d water tiles meet the next only at a corner: %s" % (n_c, places(clusters(flags["stream"]), 99 if only == "stream" else 3))] if n_c else [])
        + broken) or "every stream's tiles meet along an edge, each river from its pool to the sea"))

    if HM is not None and map_id == "saltmere":
        # uphill (T172): each river's bed from its source down (province_base.py RIVERS), at its lowest across the stream
        import province_base as PB
        rows, falls = [], []
        for key, R in PB.RIVERS.items():
            smp, _ = PB.resample(PB.chaikin(R["pts"]), 1.0)
            low, at_low = np.inf, None
            for px, py in smp:
                x0, y0 = int(round(px)), int(round(py))
                near = [(HM[y, x], x, y) for y in range(y0 - 1, y0 + 2) for x in range(x0 - 1, x0 + 2)
                        if 0 <= x < w and 0 <= y < h and water[y, x]]
                if not near:
                    continue
                bed, x, y = min(near)
                if bed > low + UP_TOL:
                    flags["uphill"][y, x] = True
                    rows.append((bed - low, "%s at (%d, %d): %.2f m over its bed at (%d, %d)" % (R["name"], x, y, bed - low, *at_low)))
                if bed < low:
                    low, at_low = bed, (x, y)
        rows.sort(reverse=True)
        lines.append(("uphill", not rows, "every river's bed falls all the way from its source" if not rows else
                      "%d places where a bed rises downstream: %s" % (len(rows), "; ".join(r for _, r in rows[:99 if only == "uphill" else 3]))))

        # steps (T172): every face, dry or a fall, at one of the kit's heights. Read down a column or along a row: from the
        # bench over a face to the floor before it, over the block tiles standing in it. Left out: the kit's own pieces
        # (drawn on flat ground), the map's border, a road's ramp and its bank, and where the bench over a face, or the floor under it,
        # comes down along it (a step's end, SLOPE)
        dry_rock = ROCK & ~WALL
        kit = np.zeros((h, w), bool)
        src_ = open(os.path.join(ROOT, MAPS[map_id])).read()
        real = {(int(a), int(b)) for a, b in re.findall(r"Vector2i\((-?\d+), (-?\d+)\)", src_.split("const ROCK_FEET := {")[-1].split("\n}")[0])} \
            if "const ROCK_FEET" in src_ else set()           # T174: the scarps' pieces stand on real drops: the drop is read under them
        for a, b, piece in rock_pieces(src_):
            small = piece.startswith(("crest", "talus", "shelf", "outcrop", "boulder", "crag"))
            if (a, b) in real or small:
                dry_rock[max(0, b):b + 9, max(0, a):a + 9] &= WALL[max(0, b):b + 9, max(0, a):a + 9]
            else:
                kit[max(0, b - 1):b + 9, max(0, a - 1):a + 9] = True
        road = dist_to(is_("dirt") & ~town, 3) <= 2
        ramp = np.zeros((h, w), bool)
        for r in getattr(PB, "RAMPS", []):
            x0, x1, y0, y1 = PB.ramp_box(r)
            ramp[y0:y1, x0:x1] = True
        odd, tall = [], {k: 0 for k in HEIGHTS_M}
        lo_b, hi_b = 3, 4
        for axis in (0, 1):                                    # 0: a face looking south, 1: east
            A, Rk = (HM, dry_rock) if axis == 0 else (HM.T, dry_rock.T)
            for j in range(lo_b, A.shape[1] - hi_b):
                i = 1
                while i < A.shape[0] - hi_b:
                    if Rk[i, j]:
                        i += 1
                        continue
                    k = i + 1
                    while k < i + 4 and Rk[k, j]:
                        k += 1
                    drop = A[i, j] - A[k, j]
                    if drop <= FACE_M or Rk[k, j]:
                        i += 1
                        continue
                    x, y = (j, i) if axis == 0 else (i, j)
                    fx, fy = (j, k) if axis == 0 else (k, j)
                    along = 2 * max([abs(A[r_, j + d_] - A[r_, j]) for r_ in (i, k) for d_ in (-1, 1) if not Rk[r_, j + d_]] or [0.0])
                    if axis == 1 and water[y, x]:
                        i = k
                        continue                               # (a fall's own lip, read from its side)
                    if not town[y, x] and not kit[y, x] and not kit[fy, fx] and not ramp[y, x] and not (along >= 0.6 and not water[y, x] and drop < max(HEIGHTS_M)):
                        best = min(HEIGHTS_M, key=lambda q: abs(q - drop))
                        if abs(best - drop) > STEP_TOL + (LIP_M * 2 if water[y, x] != water[fy, fx] else 0.0):   # (a bank over water)
                            flags["steps"][y, x] = True
                            odd.append((abs(best - drop), "%.1f m at (%d, %d)" % (drop, x, y)))
                        else:
                            tall[best] += 1
                    i = k
        odd.sort(reverse=True)
        g = np.maximum(np.abs(np.diff(HM, axis=1, append=HM[:, -1:])), np.abs(np.diff(HM, axis=0, append=HM[-1:])))
        soft_ = 100.0 * ((g >= 0.15) & (g <= FACE_M) & ~water).mean()
        lines.append(("steps", not odd, "%s; %.0f%% of the map slopes 0.15-1.3 m a tile%s" % (
            ", ".join("%d faces of %.2f m" % (n, k) for k, n in tall.items() if n), soft_,
            "" if not odd else "; %d of %d faces are none of the three: %s; %s" % (len(odd), len(odd) + sum(tall.values()),
                ", ".join(t for _, t in odd[:99 if only == "steps" else 4]), places(clusters(flags["steps"]), 99 if only == "steps" else 3)))))

    # causes: grounds that are there for a reason
    rows = []
    for g, (need, r, why) in NEEDS.items():
        if g not in idx:
            continue
        near = dist_to(water if need == "water" else ROCK, r) <= r
        far = is_(g) & ~near
        if far.any():
            flags["causes"] |= far
            cl = clusters(far)
            rows.append("%s with no %s within %d tiles: %d tiles in %d patches (%s): %s"
                        % (g, need, r, far.sum(), len(cl), why, places(cl, 99 if only == "causes" else 2)))
    lines.append(("causes", not rows, "every sand, mud and scree tile has its cause near" if not rows else "; ".join(rows)))

    # straight: natural borders drawn with a ruler
    runs = []
    for axis in (0, 1):
        A = G if axis == 0 else G.T
        nat = np.isin(A, [idx[n] for n in NATURAL if n in idx])
        diff = (A[:-1] != A[1:]) & nat[:-1] & nat[1:]
        for i, row in enumerate(diff):
            j = 0
            while j < len(row):
                if row[j]:
                    k = j
                    while k < len(row) and row[k] and A[i, k] == A[i, j] and A[i + 1, k] == A[i + 1, j]:
                        k += 1
                    if k - j >= STRAIGHT:
                        a, b = names[A[i, j]], names[A[i + 1, j]]
                        x0, y0, x1, y1 = (j, i, k - 1, i + 1) if axis == 0 else (i, j, i + 1, k - 1)
                        runs.append((k - j, x0, y0, x1, y1, a, b))
                        flags["straight"][y0:y1 + 1, x0:x1 + 1] = True
                    j = max(k, j + 1)
                else:
                    j += 1
    runs.sort(reverse=True)
    lines.append(("straight", not runs, "no natural border runs straight %d tiles" % STRAIGHT if not runs else
                  "%d borders between natural grounds run dead straight %d+ tiles: %s" % (len(runs), STRAIGHT, "; ".join(
                      "%s|%s %d tiles at x %d-%d, y %d-%d (%s)" % (a, b, n, x0, x1, y0, y1, where(x0, y0))
                      for n, x0, y0, x1, y1, a, b in runs[:99 if only == "straight" else 3]))))

    # colour: each ground as the screen shows it
    cols, outs = {}, []
    for n in names:
        p = os.path.join(ROOT, "tiles", theme, n + ".png")
        if not os.path.exists(p):
            continue
        cols[n] = screen_colour(p, grade)
        L, a, b = lab(cols[n])
        ch = float(np.hypot(a, b))
        if n in CHROMA and ch > CHROMA[n]:
            hue = colorsys.rgb_to_hsv(*cols[n])[0] * 360
            outs.append("%s C* %.0f (ceiling %d, hue %.0f)" % (n, ch, CHROMA[n], hue))
    lines.append(("colour", not outs, "every ground's on-screen chroma is under its ceiling" if not outs else
                  "reads dyed on screen (photo mean through the map's grade): " + "; ".join(outs)))

    print("The Geographer: %s (%dx%d), grounds %s" % (map_id, w, h, ", ".join(names)))
    for k, ok, text in lines:
        if only and k != only:
            continue
        print("%-9s %s  %s" % (k, "PASS" if ok else "OUT ", text))

    if png:
        img = np.zeros((h, w, 3), float)
        for n, c in cols.items():
            img[G == idx[n]] = c * 255
        img[ROCK] = (70, 66, 62)
        img[WALL] = (120, 60, 50)
        img = img.astype(np.uint8)
        for k in ("straight", "causes", "shore", "bank", "beach", "steps", "uphill", "stream"):
            img[flags[k]] = KEY[k]
        Image.fromarray(img).resize((w * 3, h * 3), Image.NEAREST).save(png)
        print("map: %s (%s)" % (png, ", ".join("%s %s" % (k, "#%02x%02x%02x" % v) for k, v in KEY.items())))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("map", nargs="?", default="saltmere", choices=sorted(MAPS))
    ap.add_argument("--png")
    ap.add_argument("--where", choices=sorted(KEY) + ["colour"])
    a = ap.parse_args()
    check(a.map, a.png, a.where)
