#!/usr/bin/env python3
"""The dungeons' table (T203): tools/boss_try.gd's cases side by side, one Godot a core, as markdown.

    GODOT=<binary> python3 tools/boss_table.py [bosses] [white] [floors] [stairs] [alone] [--fights 20] [--tune hp:4,dmg:2] [--at ember,vael] [--class sellsword]

bosses  both bosses, each class with the party that comes to it, white, blue and orange gear, played well and standing still
white   the hero in white and the three in white with him (from his level 5 the game has them in blue: data/party.gd KIT)
floors  every floor's packs, spread over it, with the party in blue, played well
stairs  the crowd round each floor's stair down, in white and in blue
alone   blue gear without a party: the Warrens' first floor and its stair, and both bosses
None named: all five. The levels are those a player has there (AT). Each Godot has a data folder of its own, removed again."""
import argparse
import os
import re
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CLASSES = ["sellsword", "ashcaller", "saltbinder"]
AT = {"warrens": 3, "warrens_2": 5, "warrens_3": 7, "ember": 8, "hollow": 9, "hollow_2": 10, "hollow_3": 11, "hollow_4": 12, "vael": 13}
FLOORS = [f for f in AT if f not in ("ember", "vael")]
LINE = re.compile(r"RES (\S+)\s+L(\d+)\s+(\S+)\s+(\S+)\s+(\S+)\s+(\S+)\s+won\s+(\d+) of\s+(\d+)\s+([\d.]+) s \(lost\s+([\d.]+)\)\s+hero fell\s+(\d+)%\s+"
                  r"lowest\s+\d+%\s+of the three ([\d.]+)\s+potions\s+(-?[\d.]+)\s+boss left\s+(\d+)%\s+stuck (\d+)")


def run(cases, tune):
    home = tempfile.mkdtemp(prefix="boss_try_")
    try:
        out = subprocess.run([os.environ["GODOT"], "--headless", "--path", ROOT, "--fixed-fps", "60", "-s", ROOT + "/tools/boss_try.gd"],
                             env=dict(os.environ, CASE=";".join(cases), TUNE=tune, XDG_DATA_HOME=home), capture_output=True, text=True, timeout=3600).stdout
    finally:
        shutil.rmtree(home, ignore_errors=True)
    got = LINE.findall(out)
    if len(got) < sum(1 + c.count("+") for c in cases):
        print("a result is missing of", cases, "\n", out[-1500:], file=sys.stderr)
    return got


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("what", nargs="*", default=[])
    ap.add_argument("--fights", type=int, default=20)
    ap.add_argument("--tune", default="")
    ap.add_argument("--at", default="ember,vael")
    ap.add_argument("--class", dest="classes", default=",".join(CLASSES))
    a = ap.parse_args()
    what = a.what or ["bosses", "white", "floors", "stairs", "alone"]
    classes = a.classes.split(",")
    cases = []
    if "bosses" in what:
        for boss in a.at.split(","):
            for c in classes:
                for gear in ("white", "blue", "orange"):
                    for way in ("well", "still"):
                        cases.append("%s,%d,%s,party,%s,%s,%d" % (boss, AT[boss], c, gear, way, a.fights))
    if "white" in what:
        for boss in a.at.split(","):
            cases += ["%s,%d,%s,party,plain,well,%d" % (boss, AT[boss], c, a.fights) for c in classes]
    if "floors" in what:
        cases += ["%s,%d,%s,party,blue,well,%d" % (f, AT[f], c, a.fights) for f in FLOORS for c in classes]
    if "stairs" in what:
        cases += ["%s>,%d,%s,party,%s,well,%d" % (f, AT[f], c, gear, a.fights) for f in FLOORS for gear in ("white", "blue") for c in classes]
    if "alone" in what:
        for f in ("warrens", "warrens>", "ember", "vael"):
            cases += ["%s,%d,%s,alone,blue,well,%d" % (f, AT[f.rstrip(">")], c, a.fights) for c in classes]
    rows = {}
    with ThreadPoolExecutor(os.cpu_count()) as pool:
        for got in pool.map(lambda c: run([c], a.tune), cases):
            for r in got:
                rows[(r[0], r[3], r[4], r[5], r[2])] = r
    print("| Where, level | Who | Gear | How | " + " | ".join(c.capitalize() for c in classes) + " |")
    print("|---|---|---|---|" + "---|" * len(classes))
    seen = []
    for c in cases:
        c = c.split(",")
        if (c[0], c[3], c[4], c[5]) not in seen:
            seen.append((c[0], c[3], c[4], c[5]))
    for k in seen:
        cells = []
        for c in classes:
            r = rows.get(k + (c,))
            if r is None:
                cells.append("?")
                continue
            won, n = int(r[6]), int(r[7])
            cell = "%d of %d" % (won, n) + (", %d s" % round(float(r[8])) if won else "")
            if won < n:
                cell += "; lost after %d s, %s%% left" % (round(float(r[9])), r[13])
            cell += " (he fell %s%%, of the three %s, potions %s%s)" % (r[10], r[11], r[12], ", STUCK " + r[14] if r[14] != "0" else "")
            cells.append(cell)
        print("| %s, %d | %s | %s | %s | %s |" % (k[0], AT[k[0].rstrip(">")], k[1], k[2], k[3], " | ".join(cells)))


if __name__ == "__main__":
    main()
