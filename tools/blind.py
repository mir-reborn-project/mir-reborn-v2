#!/usr/bin/env python3
"""The blind look (owner, 2026-12-28: "Are they holding my pass in too high regards?"): approved pieces marked again, at each gate.

The town's wall was passed once and then never looked at again, while everything round it got better. A pass means "good enough to
move on", so it runs out: at a gate the approved pieces that have waited longest are photographed in the game as it is that day and
marked 0 to 10 by an art lead who is told only what each is meant to be (plan/gates.md, "The blind look").

  python3 tools/blind.py pick <dir> [-n 16]   chooses the pieces, two places each; prints the photographs to take
  python3 tools/blind.py deal <dir>           cuts them out of the photographs and deals two sittings' prompts (tools/exam/exam.py)
  python3 tools/blind.py file <dir>           reads the answers, files the marks in tools/style_ledger.json, lists the worst first

Only what stands in the open in Saltmere is here. A new kind of piece: a line in PIECES.
"""
import argparse, datetime, json, random, re, subprocess, sys
from collections import Counter
from pathlib import Path
from PIL import Image
sys.path.insert(0, str(Path(__file__).resolve().parent))
import tile_check as tc
import style_review as sr

ROOT = Path(__file__).resolve().parent.parent
MAP = "saltmere"
# name: (what stands on the map, a pattern on its id; what it is meant to be). "rock_" kit pieces, "prop_" things, "bld_" houses.
PIECES = {
    "wall": (r"rock_rampart_(e?[xy]\d|end|end_e)", "a timber palisade on an earth bank with a ditch, round a town"),
    "gate": (r"rock_rampart_gate_\w+", "a timber gate in a town's palisade"),
    "watch": (r"rock_rampart_corner_\w+", "a watch platform at the corner of a palisade"),
    "hedge": (r"rock_hedge_[xy]\d", "an old field hedge"),
    "quay": (r"rock_quay_\w+", "an old granite harbour quay"),
    "cliff": (r"rock_tall_(run|fwd|pitch)_\w+", "a rock cliff inland"),
    "low_cliff": (r"rock_(run|fwd|pitch)_\w+", "a low rock step in rough country"),
    "sea_cliff": (r"rock_tall_shore_run_\w+", "a sea cliff"),
    "outcrop": (r"rock_outcrop_\w", "a rock outcrop"),
    "crag": (r"rock_crag_\w", "a crag"),
    "bridge": (r"rock_bridge_\w+", "a small old bridge"),
    "tree": (r"prop_tree", "a broadleaf tree"),
    "pine": (r"prop_pine", "a conifer"),
    "bush": (r"prop_bush", "a wild bush"),
    "deadtree": (r"prop_deadtree", "an old post by a burial mound"),
    "burnt": (r"prop_burnt", "a burnt tree"),
    "well": (r"prop_well", "a village well"),
    "lamppost": (r"prop_lamppost", "a street lamp"),
    "haystack": (r"prop_haystack", "a straw rick"),
    "scarecrow": (r"prop_scarecrow", "a scarecrow"),
    "ship": (r"prop_ship", "an old fishing ship aground"),
    "woodpile": (r"prop_woodpile", "a woodpile"),
    "handcart": (r"prop_handcart", "a handcart"),
    "hurdle": (r"prop_hurdle_[xy]", "a wattle hurdle"),
    "rowboat": (r"prop_rowboat(_y)?", "a rowing boat on a beach"),
    "fishing_boat": (r"prop_fishing_boat", "a moored fishing boat"),
    "menhir": (r"prop_menhir", "a standing stone"),
    "cairn": (r"prop_cairn", "a cairn"),
    "goods": (r"prop_(barrel|crates|goods)", "barrels, crates and goods in a harbour town"),
    "stall": (r"prop_stall\w+", "a market stall"),
    "barrow": (r"prop_barrow\w+", "a turf burial mound"),
    "stone_ring": (r"prop_shrine\w+", "a ring of standing stones"),
    "tower": (r"prop_tower\w+", "a ruined stone tower"),
    "cottage": (r"bld_kit_cottage_\w", "a thatched cottage"),
    "townhouse": (r"bld_kit_(townhouse(_l)?|netmender|ropewalker|chandler)", "a timbered town house"),
    "farmhouse": (r"bld_kit_farmhouse", "a farmhouse"),
    "storehouse": (r"bld_kit_(warehouse|loft|shed)", "a harbour storehouse"),
    "smithy": (r"bld_kit_smithy", "a village smithy"),
    "inn": (r"bld_kit_gull", "an old harbour inn"),
    "barracks": (r"bld_kit_barracks", "a small barracks"),
    "mill": (r"bld_kit_mill", "a watermill's house"),
    "lighthouse": (r"bld_kit_lighthouse", "a stone lighthouse"),
}
CROP = (960, 760)      # px round the piece, at 1:1
HALF_W, HALF_H = 72, 48      # half a tile in a 1920x1080 photograph (the game's 96 x 64 at 1.5)
TALL = {"bld_kit_lighthouse": 14}      # tiles up the screen that a house hides behind it: 5, but for these


def group(rows, chars):
    """Connected tiles of one character -> (char, x, y, w, d)."""
    seen, out = set(), []
    for y, row in enumerate(rows):
        for x, c in enumerate(row):
            if c not in chars or (x, y) in seen: continue
            todo, got = [(x, y)], []
            seen.add((x, y))
            while todo:
                a, b = todo.pop(); got.append((a, b))
                for p in ((a + 1, b), (a - 1, b), (a, b + 1), (a, b - 1)):
                    if p not in seen and 0 <= p[1] < len(rows) and 0 <= p[0] < len(rows[p[1]]) and rows[p[1]][p[0]] == c:
                        seen.add(p); todo.append(p)
            xs, ys = [p[0] for p in got], [p[1] for p in got]
            out.append((c, min(xs), min(ys), max(xs) - min(xs) + 1, max(ys) - min(ys) + 1))
    return out


def standing():
    """Every piece in the open: (id as its file is named, without the variant; x, y, w, d in tiles)."""
    m, props, maps = tc.load()[MAP], tc.read("data/props.gd"), tc.read("data/maps.gd")
    foot = {k: (int(w), int(d)) for k, w, d in re.findall(r'"%s/rockfoot_(\w+)":\[(\d+),(\d+)' % MAP, props)}
    out = [(f"rock_{v.split(':')[0]}", x, y, *foot.get(v.split(":")[0], (1, 1))) for (x, y), v in m["rocks"].items()]
    for y, row in enumerate(m["rows"]):
        out += [(f"prop_{m['props'][c][0]}", x, y, 1, 1) for x, c in enumerate(row) if c in m["props"]]
    body = maps[maps.index('\t"%s": {' % MAP):]
    kinds = dict(re.findall(r'"(.)": "(\w+)"', tc.value(body, "structures")))
    out += [(f"prop_{kinds[c]}{w}x{d}", x, y, w, d) for c, x, y, w, d in group(m["rows"], kinds)]
    kit = tc.tiles(tc.const(tc.read("data/world_saltmere.gd"), "KIT"))
    out += [(f"bld_kit_{kit[(x, y)]}", x, y, w, d) for c, x, y, w, d in group(m["rows"], m["built"]) if (x, y) in kit]
    return out


def hidden(p, houses):
    """How many houses and trees stand before a piece, on the screen."""
    cx, cy, n = p[1] + (p[3] - 1) / 2, p[2] + (p[4] - 1) / 2, 0
    for h in houses:
        if h[:3] == p[:3]: continue
        dx, dy = h[1] + (h[3] - 1) / 2 - cx, h[2] + (h[4] - 1) / 2 - cy
        n += abs(dx - dy) < (h[3] + h[4] + p[3] + p[4]) / 2 and 0 < dx + dy < (h[3] + h[4]) / 2 + 2 * TALL.get(h[0], 5)
    return n


def keys(name, assets):
    """The ledger's assets of one kind of piece."""
    pat = re.compile(r"tiles/%s/(%s)\.png" % (MAP, PIECES[name][0]))
    return [k for k in assets if pat.fullmatch(k)]


def pick(a):
    d = Path(a.dir); d.mkdir(parents=True, exist_ok=True)
    led, assets, at = sr.load(), sr.assets(), standing()
    day, rows, houses = datetime.date.today().isoformat(), [], [p for p in at if p[0].startswith(("bld_", "prop_tree", "prop_pine"))]
    for name, (pat, _) in PIECES.items():
        places = [p for p in at if re.fullmatch(pat, p[0])]
        passed = [k for k in keys(name, assets) if sr.state(k, assets[k], led) in ("PASS", "HELD")]
        if places and passed:      # sent back (REVISE) or new: a card or the next review has it already
            looks = [led[k].get("blind", {}).get("date", "") for k in passed]
            rows.append((max(looks), min(led[k]["date"] for k in passed), -len(places), name, places))
    rows.sort(key=lambda r: r[:4])      # never looked at first, then the oldest pass, then what there is most of
    got, r = {}, random.Random(day)
    for _, date, n, name, places in rows[:a.n]:
        r.shuffle(places)
        places.sort(key=lambda p: hidden(p, houses))      # those in plain sight first
        first = places[0]        # two places, and two of its pictures where it has two; only one in plain sight: that one twice
        clear = [p for p in places[1:] if hidden(p, houses) == hidden(first, houses)]
        second = next((p for p in clear if p[0] != first[0]), (clear or [first])[0])
        for i, one in enumerate((first, second)):
            hero = (one[1] + (one[3] - 1) // 2, one[2] + (one[4] - 1) // 2)      # where the camera looks; ALONE takes him out
            got[f"{name}_{i + 1}"] = {"piece": name, "id": one[0], "at": one[1:], "hero": hero}
        print(f"{name:13s} passed {date}, {-n} of them")
    (d / "places.json").write_text(json.dumps(got, indent=1))
    names = list(got)
    print("\nThe photographs (GODOT set, the game imported; both at once):")
    for i, half in enumerate((names[::2], names[1::2]), 1):
        spots = ";".join("%s:%d,%d@1" % (n, *got[n]["hero"]) for n in half)
        print(f'ALONE=1 WORK={d.resolve()} FRAMES=5 tools/seam_sweep/shoot.sh shots{i} "{spots}"')


def deal(a):
    d, items = Path(a.dir).resolve(), []
    for name, p in json.loads((d / "places.json").read_text()).items():
        src = next(iter(d.glob(f"shots?/{name}.png")), None)
        if not src: print("no photograph:", name); continue
        x, y, w, dep = p["at"]
        dx, dy = x + (w - 1) / 2 - p["hero"][0], y + (dep - 1) / 2 - p["hero"][1]
        W, H = Image.open(src).size
        cx, cy = W / 2 + (dx - dy) * HALF_W, H / 2 + (dx + dy) * HALF_H - 80      # a piece stands up from its tiles
        cw, ch = min(CROP[0] + HALF_W * (w + dep - 2), W), min(CROP[1] + HALF_H * (w + dep - 2), H)
        l, t = min(max(cx - cw / 2, 0), W - cw), min(max(cy - ch / 2, 0), H - ch)
        items.append({"id": name, "src": str(src), "box": [int(l), int(t), int(l + cw), int(t + ch)], "group": p["piece"], "meant": PIECES[p["piece"]][1],
                      "truth": "today", "sure": "", "fault": "", "taste": False, "quoted": False, "kept": False, "was": ""})
    (d / "today.json").write_text(json.dumps(items, indent=1))
    subprocess.run([sys.executable, str(ROOT / "tools/exam/exam.py"), "deal", str(d / "today.json"), str(d / "sitting"), "--batches", "2"], check=True)
    (d / "sitting/deal.json").rename(d / "deal.json")      # out of the reviewer's sight
    print(f"\nTwo fresh art-lead agents, one a batch, told only: do what {d}/sitting/b<n>/prompt.txt says. Save each one's lines as "
          f"{d}/sitting/b<n>.txt, then: python3 tools/blind.py file {d}")


def file(a):
    d = Path(a.dir).resolve()
    dealt, places = json.loads((d / "deal.json").read_text())["key"], json.loads((d / "places.json").read_text())
    marks, said = {}, {}
    for b in ("b1", "b2"):
        f = d / f"sitting/{b}.txt"
        for m in re.finditer(r"^\W*(p\d\d)\W*\|\W*(?:PASS|REVISE)\W*\|\W*(\d+(?:\.\d+)?)[^|]*\|(.*)$", f.read_text() if f.exists() else "", re.M):
            i = dealt[f"{b}/{m[1]}"]
            marks.setdefault(places[i]["piece"], []).append(float(m[2])); said.setdefault(places[i]["piece"], []).append(f"{i} {m[3].strip()}")
    short = [n for n in dict.fromkeys(p["piece"] for p in places.values()) if len(marks.get(n, [])) < 2]
    if short: sys.exit("fewer than two marks, nothing filed: " + ", ".join(short))
    led, assets, day = sr.load(), sr.assets(), datetime.date.today().isoformat()
    for name, got in marks.items():
        for k in keys(name, assets):
            if k in led: led[k]["blind"] = {"date": day, "marks": got}
    sr.save(led)
    worst = sorted(marks, key=lambda n: sum(marks[n]) / len(marks[n]))
    under = [n for n in worst if sum(marks[n]) / len(marks[n]) < 7]
    print(f"{len(worst)} pieces filed; {len(under)} under 7, worst first. The owner sees the worst five, in the game:")
    for n in worst:
        print(f"{sum(marks[n]) / len(marks[n]):4.1f}  {n}  " + "/".join("%g" % m for m in marks[n]))
        for s in said[n]: print("       ", s)


p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
s = p.add_subparsers(dest="do", required=True)
for n in ("pick", "deal", "file"):
    q = s.add_parser(n); q.add_argument("dir")
    if n == "pick": q.add_argument("-n", type=int, default=16)
if __name__ == "__main__":
    a = p.parse_args()
    {"pick": pick, "deal": deal, "file": file}[a.do](a)
