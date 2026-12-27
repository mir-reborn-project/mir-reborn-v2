"""The Joiner (owner request, 2026-12-21): does anything give the tile grid away?

  python3 tools/tile_check.py                 every map, one line a rule
  python3 tools/tile_check.py saltmere inn    only those maps ("rooms" is data/interiors.gd's)
  python3 tools/tile_check.py --where <rule>  every flagged place of one rule, not just the worst three
  python3 tools/tile_check.py --against <rev> `thick` before (at that commit) and now, and how much stands where none did
  python3 tools/tile_check.py --spots         the worst places as a SHOTS string for tools/tests/tile_shots.gd

Owner: "anything that points too heavily to the tiled nature of the game. The walls of the buildings being exactly a
tile wide are a perfect example." A tile's edge is 1.05 m. The rules:
  thick   a wall drawn as a row of whole-tile blocks: 1.05 m thick with a flat top (a timbered wall is 0.1-0.3 m; only stone is massive),
          and every rock cube: land drawn as one-tile boxes, however long its row (owner, 2026-12-23: "textured Minecraft boxes")
  twin    the same picture next to itself along a run of kit pieces, or two pictures taking turns (A B A B)
  even    the same loose thing at one spacing down a line of tiles
  ruled   a cave's edge dead straight along the grid (outdoors borders are the Geographer's `straight`)
  centre  loose things (trees, bushes, stones) all standing on the exact centre of a tile
  marks   whole-tile diamonds drawn on the ground in play
It reads the maps' data and the source, never the game: the agent (.claude/agents/joiner.md) judges what only a shot
shows. Exit code is always 0 (it lists, never fails). Run from the repo root; needs neither Godot nor numpy.
"""
import argparse, json, math, os, re, subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TILE_M = 1.05
WALL_MAX_M = 0.4      # a timbered wall thicker than this reads as a row of tiles, not as a house's wall
EVEN_RUN = 5          # this many of one kind at one spacing: in a random wood 3-4 fall in line by chance
RULED_RUN = 14        # a cave wall this many tiles dead straight (a screen is ~20 tiles along an axis)
JOINED = {"hurdle_x", "hurdle_y"}                             # a fence: its pieces are meant to join
LOOSE = {"tree", "pine", "bush", "rocks", "deadtree", "burnt", "stump", "menhir", "cairn"}   # things nobody placed
CAVES = {"warrens"}   # themes that are dug or natural; the Hollow Deep's halls were built, so straight is right there
EDGE = 3              # the border's rows of rock are counted apart: he walks up to them, never among them
RULES = ["thick", "twin", "even", "ruled", "centre", "marks"]


REV = None            # --against: read the maps as they were at this commit


def read(p):
    if REV:
        return subprocess.run(["git", "show", "%s:%s" % (REV, p)], cwd=ROOT, check=True, capture_output=True, text=True).stdout
    return open(os.path.join(ROOT, p)).read()


def end_of(s, i):
    """The end of the bracket opening at s[i], skipping strings (a tile char may be a bracket) and comments."""
    d = 0
    while True:
        c = s[i]
        if c == '"':
            i = s.index('"', i + 1)
        elif c == "#":
            i = s.index("\n", i)
        elif c in "{[(":
            d += 1
        elif c in "}])":
            d -= 1
            if d == 0:
                return i + 1
        i += 1


def value(body, key, default=""):
    """The text of "key": {...} or [...] in a map's body."""
    m = re.search(r'^\t\t"%s": (?=[\[{])' % key, body, re.M)
    return body[m.end():end_of(body, m.end())] if m else default


def const(src, name):
    m = re.search(r"^const %s :?= ?" % name, src, re.M)
    return src[m.end():end_of(src, m.end())] if m else "{}"


def tiles(text):
    return {(int(x), int(y)): v for x, y, v in re.findall(r'Vector2i\((-?\d+), (-?\d+)\): "([^"]+)"', text)}


def strings(text):
    return re.findall(r'^\s*"(.*)",?\s*$', text, re.M)


def load():
    """map id -> what the rules need. The rooms of interiors.gd are made in code: see rooms()."""
    world, dung = read("data/world_saltmere.gd"), read("data/dungeons.gd")
    chambers = const(dung, "CHAMBER_ROCKS")
    out = {}
    for path in ("data/maps.gd", "data/dungeons.gd"):
        src = read(path)
        for m in re.finditer(r'^\t"(\w+)": (?=\{\n)', src, re.M):
            body = src[m.end():end_of(src, m.end())]
            rows = strings(value(body, "rows")) or (strings(const(world, "ROWS")) if "World.ROWS" in body else [])
            if not rows:
                continue
            rocks = value(body, "rocks") or (const(world, "ROCKS") if "World.ROCKS" in body else "")
            if not rocks:
                c = re.search(r'"%s": (?=\{)' % m[1], chambers)
                rocks = chambers[c.end():end_of(chambers, c.end())] if c else ""
            props = {k: re.findall(r'"(\w+)"', v) for k, v in
                     re.findall(r'"(.)": ("\w+"|\[[^\]]*\])', value(body, "props"))}
            blocks = dict(re.findall(r'"(.)": (\{[^}]*\})', value(body, "blocks")))
            built = set(re.findall(r'"(.)": "\w+"', value(body, "buildings")))
            out[m[1]] = {"rows": rows, "rocks": tiles(rocks), "props": props, "blocks": blocks, "built": built,
                         "theme": re.search(r'"theme": "(\w+)"', body)[1]}
    return out


def tile_rand(x, y):   # main.gd's
    return math.fmod(math.fmod(math.sin(x * 12.9898 + y * 78.233) * 43758.5453, 1.0) + 1.0, 1.0)


def runs(cells):
    """A set of (along, across) tiles -> its unbroken runs along the first axis: (length, along0, across)."""
    out = []
    for a, b in sorted(cells):
        if (a - 1, b) not in cells:
            n = 1
            while (a + n, b) in cells:
                n += 1
            out.append((n, a, b))
    return out


def tile_wide(block):
    """Is this wall as thick as it is only because a tile is? "thick" (metres, data/maps.gd) says how thick it is; with
    none it fills its tile. A stone wall may be massive (owner: "a massive lighthouse at its base"), a timbered one not,
    and neither a whole number of tiles."""
    m = re.search(r'"thick": ([\d.]+)', block)
    t = float(m[1]) if m else TILE_M
    return (t > WALL_MAX_M and '"side": "stone' not in block) or (t > 0.5 and abs(t / TILE_M - round(t / TILE_M)) < 0.1)


def cubes(m):
    """Every tile drawn as a cube of rock: inland, and in the map's border."""
    rows = m["rows"]
    chars = {c for c, b in m["blocks"].items() if c not in m["built"] and '"side": "rock_' in b}
    every = {(x, y) for y, r in enumerate(rows) for x, c in enumerate(r) if c in chars}
    inland = {(x, y) for x, y in every if EDGE <= x < len(rows[0]) - EDGE and EDGE <= y < len(rows) - EDGE}
    return inland, every - inland


def thick(m):
    rows, bad, out = m["rows"], set(), []
    inland, border = cubes(m)
    if inland:       # shown at the middle of its longest row
        n, a, b, flip = max([r + (0,) for r in runs(inland)] + [r + (1,) for r in runs({(y, x) for x, y in inland})])
        out.append((len(inland), "%d rock cubes inland, the longest row %d" % (len(inland), n), (b, a + n // 2) if flip else (a + n // 2, b)))
    if border:
        out.append((len(border), "%d rock cubes in the border" % len(border), min(border)))
    chars = {c for c, b in m["blocks"].items() if c not in m["built"] and "rock_" not in b
             and '"side"' in b and "wall_side" not in b and tile_wide(b)}
    solid = {(x, y) for y, r in enumerate(rows) for x, c in enumerate(r) if c in m["blocks"]}
    for x, y in solid:
        if rows[y][x] in chars:
            across = (x - 1, y) in solid and (x + 1, y) in solid
            down = (x, y - 1) in solid and (x, y + 1) in solid
            if not (across and down):          # not the middle of a solid mass
                bad.add((x, y))
    return ([(len(bad), "%d wall tiles %.2f m thick" % (len(bad), TILE_M), min(bad))] if bad else []) + out


def against(rev, only):
    """What a card did to the rock cubes: a total can fall while they spread to land that had none (T172's did)."""
    global REV
    now = {k: cubes(m) for k, m in load().items()}
    REV = rev
    was = {k: cubes(m) for k, m in load().items()}
    REV = None
    print("Rock cubes at %s, and now:" % rev)
    for mid in sorted(set(now) | set(was)):
        a, b = was.get(mid, (set(), set())), now.get(mid, (set(), set()))
        if any(a + b) and (not only or mid in only):
            for name, x, y in (("inland", a[0], b[0]), ("border", a[1], b[1])):
                print("    %-14s %s %d before, %d now, %d of them on tiles that had none" % (mid, name, len(x), len(y), len(y - x)))


def rooms():
    """data/interiors.gd: every room is a ring of blocks round its floor (interior_rows), its walls by kind in WALLS."""
    src = read("data/interiors.gd")
    walls = dict(re.findall(r'^\t"(\w+)": (\{[^}]*\}),', const(src, "WALLS"), re.M))
    out = []
    for name, kind, x0, y0, x1, y1 in re.findall(
            r'^\t"(\w+)": \{"kind": "(\w+)".*?"x0": (\d+).*?"y0": (\d+).*?"x1": (\d+).*?"y1": (\d+)', src, re.M):
        if tile_wide(walls.get(kind, "")):
            w, d = int(x1) - int(x0) + 1, int(y1) - int(y0) + 1
            n = 2 * (w + d) + 4
            out.append((n, "%s: a ring of %d wall tiles as thick as a tile round a %dx%d floor" % (name, n, w, d), None))
    return sorted(out, key=lambda f: -f[0])


def twin(m, anchors):
    feet = {k: json.loads(v) for k, v in re.findall(r'"%s/rockfoot_(\w+)": ?(\[[^\]]*\])' % m["theme"], anchors)}
    nvar = {}
    for k, n in re.findall(r'"%s/rock_(\w+)_(\d+)":' % m["theme"], anchors):
        nvar[k] = max(nvar.get(k, 0), int(n) + 1)
    placed = {}
    for (x, y), ids in m["rocks"].items():
        for one in ids.split("|"):
            pid, _, pick = one.partition(":")
            if pid in feet and "_end" not in pid:       # two hedges or walls that end side by side are no run
                nv = nvar.get(pid, 0)
                v = (int(pick) if pick else int(tile_rand(x, y) * nv)) % nv if nv else 0
                w, d = feet[pid][:2]
                placed[(x, y)] = (pid + ("_%d" % v if nv else ""), w, d)
    out = []
    for axis in (0, 1):       # the runs of pieces standing end to end along x, then y
        def after(at):
            _, w, d = placed[at]
            for k in range((w, d)[axis], 0, -1):      # the generator may overlap the last piece of a run
                n = (at[0] + k, at[1]) if axis == 0 else (at[0], at[1] + k)
                if n in placed and placed[n][2 - axis] == placed[at][2 - axis]:
                    return n
        nxt = {at: after(at) for at in placed}
        heads = set(placed) - {n for n in nxt.values() if n}
        for at in heads:
            chain = [at]
            while nxt[chain[-1]]:
                chain.append(nxt[chain[-1]])
            names = [placed[c][0] for c in chain]
            i = 0
            while i < len(names) - 1:
                for period, least in ((1, 2), (2, 4)):
                    j = i + period
                    while j < len(names) and names[j] == names[j - period]:
                        j += 1
                    if j - i >= least and len(set(names[i:j])) == period:
                        out.append((j - i, "%d pieces of %s in a row" % (j - i, " / ".join(names[i:i + period])), chain[i]))
                        i = j - 1
                        break
                i += 1
    return sorted(out, key=lambda f: -f[0])


def even(m):
    at = {}
    for y, r in enumerate(m["rows"]):
        for x, c in enumerate(r):
            if c in m["props"] and not set(m["props"][c]) & JOINED:
                at.setdefault(c, set()).add((x, y))
    out = []
    for c, spots in at.items():
        for dx, dy in ((1, 0), (0, 1), (1, 1), (1, -1)):
            for x, y in spots:
                for step in range(2, 9):
                    sx, sy = dx * step, dy * step
                    if (x - sx, y - sy) in spots:
                        continue
                    n = 1
                    while (x + n * sx, y + n * sy) in spots and not any(
                            (x + (n - 1) * sx + k * dx, y + (n - 1) * sy + k * dy) in spots for k in range(1, step)):
                        n += 1
                    if n >= EVEN_RUN:
                        out.append((n, "%d %s every %d tiles" % (n, "/".join(m["props"][c]), step), (x, y)))
    return sorted(out, key=lambda f: -f[0])


def ruled(m):
    if m["theme"] not in CAVES:
        return []
    rows = m["rows"]
    rock = lambda x, y: not (0 <= y < len(rows) and 0 <= x < len(rows[y])) or rows[y][x] in " #" or rows[y][x] in m["blocks"]
    floor = [(x, y) for y, r in enumerate(rows) for x in range(len(r)) if not rock(x, y)]
    out = []
    for dx, dy in ((0, -1), (-1, 0)):         # the faces the camera sees: up-screen of the floor
        edge = {((x, y) if dy else (y, x)) for x, y in floor if rock(x + dx, y + dy)}
        for n, a, b in runs(edge):
            if n >= RULED_RUN:
                out.append((n, "%d tiles straight along %s" % (n, "x" if dy else "y"), (a, b) if dy else (b, a)))
    return sorted(out, key=lambda f: -f[0])


def centre(m):
    src = read("world.gd")
    body = src[src.index("func build_prop("):]
    body = body[:body.index("\nfunc ")]
    if "spr.position = game.grid_to_screen(Vector2(t))\n" not in body:     # a nudge off the centre changes this line
        return []
    kinds = {c for c, k in m["props"].items() if set(k) & LOOSE}
    spots = [(x, y) for y, r in enumerate(m["rows"]) for x, c in enumerate(r) if c in kinds]
    return [(len(spots), "%d trees, bushes and stones each on its tile's exact centre" % len(spots), None)] if spots else []


def marks():
    out = []
    for i, line in enumerate(read("painter.gd").split("\n"), 1):
        for size in re.findall(r"diamond\(game\.grid_to_screen\(Vector2\([\w.]+\)\)(?:, ([\d.]+))?\)", line):
            if float(size or 1) >= 0.9:
                out.append((1, "painter.gd:%d %s" % (i, line.strip()[:90]), None))
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("maps", nargs="*")
    ap.add_argument("--where", choices=RULES)
    ap.add_argument("--spots", action="store_true")
    ap.add_argument("--against", metavar="REV")
    a = ap.parse_args()
    if a.against:
        return against(a.against, a.maps)
    maps, anchors = load(), read("data/props.gd")
    known = list(maps) + ["rooms", "game"]
    if set(a.maps) - set(known):
        ap.error("unknown map; one of: " + " ".join(known))
    found = {}
    for mid, m in maps.items():
        found[mid] = {"thick": thick(m), "twin": twin(m, anchors), "even": even(m), "ruled": ruled(m), "centre": centre(m)}
    found["rooms"] = {"thick": rooms()}
    found["game"] = {"marks": marks()}
    found = {k: v for k, v in found.items() if not a.maps or k in a.maps}
    if a.spots:
        spots = []
        for mid, rules in found.items():
            if mid == "rooms":
                spots += [f[1].split(":")[0] for f in rules["thick"][:2]]
            for r in ("thick", "twin", "even", "ruled"):
                if mid != "rooms" and rules.get(r) and rules[r][0][2]:
                    spots.append(mid if r == "thick" and "rock" not in rules[r][0][1] else "%s:%d,%d" % ((mid,) + rules[r][0][2]))
        print(";".join(spots))
        return
    print("The Joiner: what gives the grid away (a tile is %.2f m)" % TILE_M)
    for rule in RULES:
        if a.where and rule != a.where:
            continue
        hits = [(mid, r[rule]) for mid, r in found.items() if r.get(rule)]
        print("%-7s %s" % (rule, "OUT" if hits else "PASS"))
        for mid, fs in hits:
            show = fs if a.where else fs[:3]
            print("    %-14s %3d: %s%s" % (mid, len(fs), "; ".join(
                f[1] + (" at (%d, %d)" % f[2] if f[2] else "") for f in show), "; ..." if len(fs) > len(show) else ""))


if __name__ == "__main__":
    main()
