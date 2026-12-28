#!/usr/bin/env python3
"""The reviewers' exam (owner request, 2026-12-25): does a reviewer see what the owner sees, and more?

  python3 tools/exam/exam.py deal <reviewer> <dir> [--batches n] [--seed n]
        cuts the pictures at 1:1 into <dir>/<batch>/p01.png..., shuffled, two of one piece never together,
        and writes <dir>/<batch>/prompt.txt (what the agent is told) and <dir>/deal.json (which is which)
  python3 tools/exam/exam.py mark <dir>...
        reads <dir>/<batch>.txt (the agent's answers) of one or more sittings and prints the marks

<reviewer> is a file here: art-lead.json, joiner.json, dancing-master.json (movement), swordmaster.json (fights), lookout.json (screens). README.md says what the marks mean and what to keep secret.
The agent sees only its own brief, the pictures and one plain line on what each is meant to be: never the card,
the draft's number, what the owner said or what is "known".
"""
import argparse, json, random, re, statistics
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent

PROMPT = """This is an exam, not a card's draft. {n} pictures are in {dir}: {first} to {last}, {what}.
They have nothing to do with each other: judge each alone, by your brief, as if it were the only one. Some have faults, some have none
worth sending back; there is no quota either way.

What each is meant to be:
{list}

- Open the pictures one at a time, at full size. Open nothing else but what your brief tells you to read; search for nothing.
{mind}
- Answer PASS or REVISE as you would for a draft, and give a mark from 0 to 10 for what you judge, on this scale, not against the
  other pictures:
  10 nothing to find, beside the best pre-rendered isometric games of 1998-2003 or a photograph of the real thing;
  8 finished: a fault only an artist would name; 7 good: nothing a player would stop at; 6 sound, but it would stand out as the weaker piece on a good screen;
  4 a fault a player sees in the first minute; 2 wrong: it reads as something else, or broken.

Answer with exactly one line a picture, in order, and nothing else:
p01 | PASS or REVISE | <mark> | reads as: <a few words> | faults: 1) <what and where> 2) <...> 3) <...>
At most three faults, 20 words each, the one a player would see first at the top; one is enough, "none" is allowed.
"""

STILLS = ("each cut at 1:1 from the game, a render or a photograph", """- There are no sprite files, card, target panel or map to check: skip your script.
- The health bars, damage numbers, name labels, map, buttons, potions, the hero, the yellow diamond under him and the red foxes are the
  game's, not the piece.""")
KINDS = {
    "dancing-master": ("each a strip: one movement, frame by frame", """- There are no sprite files or numbers to check: skip your script.
- The camera looks down from the side, so of two feet on the ground the farther one stands a little higher in the picture. The marks
  only mean something in a run or a walk; in every other clip the figure stays in its place.
- The colours, the costume, the grey ground and the lettering are not what you judge."""),
    "swordmaster": ("each a film strip: one blow in the game, frame by frame", """- There are no film files or numbers to check: skip your script. The times and the sounds in each frame's bar are exact.
- The hero's bar is green, a foe's is red. The yellow diamond marks the tile the player tapped. The camera never moves."""),
    "lookout": ("each a whole screen of the game", """- There are no other files or numbers to check: skip your script.
- The place names, the bars, the map and the buttons are part of what you judge."""),
}


def load(reviewer):
    return json.loads((Path(reviewer) if reviewer.endswith(".json") else HERE / f"{reviewer}.json").read_text())      # a path: tools/blind.py's


def deal(a):
    items, r, out = load(a.reviewer), random.Random(a.seed), Path(a.dir)
    kind = KINDS.get(re.sub(r"-\d+$", "", a.reviewer), STILLS)      # a second set: art-lead-2, swordmaster-2
    batches = [[] for _ in range(a.batches)]
    groups = {}
    for i in items:
        groups.setdefault(i["group"], []).append(i)
    # the big groups first, each spread over the emptiest batches
    for g in sorted(groups.values(), key=lambda g: (-len(g), r.random())):
        r.shuffle(g)
        order = sorted(range(a.batches), key=lambda b: (len(batches[b]), r.random()))
        for k, i in enumerate(g):
            batches[order[k % a.batches]].append(i)
    key = {}
    for b, got in enumerate(batches, 1):
        r.shuffle(got)
        d = out / f"b{b}"
        d.mkdir(parents=True, exist_ok=True)
        lines = []
        for n, i in enumerate(got, 1):
            im = Image.open(ROOT / i["src"]).convert("RGB")
            (im.crop(i["box"]) if i["box"] else im).save(d / f"p{n:02d}.png")
            key[f"b{b}/p{n:02d}"] = i["id"]
            lines.append(f"p{n:02d}: {i['meant']}")
        (d / "prompt.txt").write_text(PROMPT.format(what=kind[0], mind=kind[1], n=len(got), dir=d, first="p01.png", last=f"p{len(got):02d}.png", list="\n".join(lines)))
        print(d, len(got))
    (out / "deal.json").write_text(json.dumps({"reviewer": a.reviewer, "seed": a.seed, "key": key}, indent=1))


def answers(d):
    dealt = json.loads((d / "deal.json").read_text())
    got = {}
    for b in sorted({k.split("/")[0] for k in dealt["key"]}):
        f = d / f"{b}.txt"
        for m in re.finditer(r"^\W*(p\d\d)\W*\|\W*(PASS|REVISE)\W*\|\W*(\d+(?:\.\d+)?)[^|]*\|(.*)$", f.read_text() if f.exists() else "", re.M):
            got[dealt["key"][f"{b}/{m[1]}"]] = (m[2], float(m[3]), m[4].strip())
    missing = set(dealt["key"].values()) - set(got)
    if missing:
        print("no answer:", ", ".join(sorted(missing)))
    return dealt["reviewer"], got, dealt.get("reason", {})


def share(xs):
    return f"{sum(xs)}/{len(xs)}" + (f" ({100 * sum(xs) / len(xs):.0f}%)" if xs else "")


def mark(a):
    sittings = [answers(Path(d)) for d in a.dirs]
    reviewer = sittings[0][0]
    assert all(s[0] == reviewer for s in sittings), "one reviewer at a time"
    items = {i["id"]: i for i in load(reviewer)}
    runs = [s[1] for s in sittings]
    line = a.line

    def row(name, want, test):
        ids = [i for i, x in items.items() if test(x)]
        if ids:
            print(f"{name:58s}", *(f"{share([g[i][0] == want for i in ids if i in g]):>12s}" for g in runs))

    print(f"{reviewer}: {len(items)} pictures, {len(runs)} sitting(s)\n")
    back = lambda x: x["truth"] == "back"
    row("sent back by the owner, caught", "REVISE", lambda x: back(x) and x["sure"] == "owner" and not x["taste"])
    row("  not quoted in its brief", "REVISE", lambda x: back(x) and x["sure"] == "owner" and not x["taste"] and not x["quoted"])
    row("  that a reviewer had passed", "REVISE", lambda x: back(x) and x["sure"] == "owner" and not x["taste"] and x["was"] == "PASS")
    row("  a matter of taste", "REVISE", lambda x: back(x) and x["taste"])
    row("planted, or known to be there, caught", "REVISE", lambda x: back(x) and x["sure"] != "owner")
    row("clean twins, passed", "PASS", lambda x: x["sure"] == "clean twin")
    row("  planted", "REVISE", lambda x: back(x) and x["sure"] == "planted")
    row("no fault known, passed", "PASS", lambda x: x["sure"] == "no fault known")
    row("photographs of real places, passed", "PASS", lambda x: x["sure"] == "photograph")
    row("the owner's yes at first look, passed", "PASS", lambda x: x["sure"] == "first look")
    row("the owner's yes after send-backs, passed", "PASS", lambda x: x["sure"].startswith("after"))
    row("kept back (never quote these)", "REVISE", lambda x: back(x) and x["kept"])
    if all(s[2] for s in sittings):
        for name, test in (("sent back or planted, for the right reason (by hand)", lambda x: not x["taste"]),
                           ("  not quoted in its brief", lambda x: not x["taste"] and not x["quoted"])):
            print(f"{name:58s}", *(f"{share([v[0] == 'R' for i, v in s[2].items() if test(items[i])]):>12s}" for s in sittings))
        if any(v == "R1" for s in sittings for v in s[2].values()):
            print(f"{'  named first':58s}", *(f"{share([v == 'R1' for v in s[2].values()]):>12s}" for s in sittings))
    for t, name in (("back", "has a fault"), ("pass", "approved or clean")):
        ids = [i for i, x in items.items() if x["truth"] == t and all(i in g for g in runs)]
        print(f"{name + f', marked {line:g} or more at every sitting':58s} {share([all(g[i][1] >= line for g in runs) for i in ids]):>12s}")
    if len(runs) > 1:
        both = [i for i in items if all(i in g for g in runs)]
        print(f"\nsame answer every sitting: {share([len({g[i][0] for g in runs}) == 1 for i in both])}; "
              f"marks differ by {statistics.mean(max(g[i][1] for g in runs) - min(g[i][1] for g in runs) for i in both):.1f} on average")
    avg = {i: statistics.mean(g[i][1] for g in runs if i in g) for i in items if any(i in g for g in runs)}
    pairs = [(b, p) for b in avg for p in avg if items[b]["group"] == items[p]["group"] and items[b]["truth"] == "back"
             and items[p]["truth"] == "pass"]
    print(f"the better one of a pair marked higher: {share([avg[p] > avg[b] for b, p in pairs])}, level {sum(avg[p] == avg[b] for b, p in pairs)}")
    today = [i for i in avg if items[i]["truth"] == "today"]
    if today:
        print(f"today's game, {len(today)} pictures: {statistics.mean(avg[i] for i in today):.1f} on average, {min(avg[i] for i in today):g} to {max(avg[i] for i in today):g}")
        new = [i for i in avg if items[i]["truth"] == "better"]
        if new:
            print(f"the bettered ones, {len(new)} pictures: {statistics.mean(avg[i] for i in new):.1f} on average, {min(avg[i] for i in new):g} to {max(avg[i] for i in new):g}")
        for t, name in (("back", "today's marked above its planted twin"), ("better", "the bettered one marked above today's")):
            pr = [(i, j) for i in today for j in avg if items[j]["truth"] == t and items[j]["group"] == items[i]["group"]]
            up = [avg[i] - avg[j] if t == "back" else avg[j] - avg[i] for i, j in pr]
            print(f"{name}: {share([u > 0 for u in up])}, level {sum(u == 0 for u in up)}")
    print("\nthe picture                    truth  (sure)               marks  answers; the fault, then what it said")
    for i in sorted(avg, key=avg.get):
        x = items[i]
        print(f"{i:18s} {avg[i]:4.1f}  {x['truth']:4s} ({x['sure']}{', taste' if x['taste'] else ''}{', quoted' if x['quoted'] else ''}"
              f"{', kept back' if x['kept'] else ''}) {'/'.join(g[i][0][0] for g in runs if i in g)}  "
              f"{x['fault'] or ('checked, it is there: ' + x['found'] if 'found' in x else '')}")
        if a.long:
            for g in runs:
                if i in g:
                    print("      ", g[i][1], g[i][2])


p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
s = p.add_subparsers(dest="do", required=True)
d = s.add_parser("deal")
d.add_argument("reviewer"), d.add_argument("dir"), d.add_argument("--batches", type=int, default=6), d.add_argument("--seed", type=int, default=1)
m = s.add_parser("mark")
m.add_argument("dirs", nargs="+"), m.add_argument("--long", action="store_true"), m.add_argument("--line", type=float, default=7, help="the mark that counts as good enough (7)")
a = p.parse_args()
{"deal": deal, "mark": mark}[a.do](a)
