#!/usr/bin/env python3
"""The Quartermaster (owner request, 2026-12-04): the phone budget, watched before it bites.

CLAUDE.md's limits: draw calls < 400, texture memory < 100 MB, textures <= 2048 px. `perf_render.gd`
fails a run past a limit; this warns well before it, and says how far each number moved since the last
card recorded in `tools/budget.json` (its baseline) and which recorded card moved it most.

    python3 tools/budget.py <logs ...> [--web build/web] [--md]     # report (CI: on the summary page)
    python3 tools/budget.py --run <CI run number> [--md]           # report from a CI run's job log (gh)
    python3 tools/budget.py --run <n> --record <card>              # make that run the baseline (end of a card)

A log is `test_logs/render_budget.log` and `test_logs/logic_speed.log`, or a whole CI job log (its
timestamps are skipped). Verdicts: OVER past a limit, WARN past WARN_AT of one, GREW when a number moved
more than GREW since the baseline, OK. Texture memory is also judged on a phone (2026-12-15, the review of
the reviewers): CI measures at 1280x720, and the screen buffers (~3.3 screens of RGBA8) grow with the
screen, so a 2400x1080 phone holds ~21 MB more than the log says. Logic and Saltmere's load time are GREW
only past NOISE times the baseline: the CI runner alone moved them 1.7-1.8x at T134. It never fails
(exit 0): the tests fail at the limits; a WARN or GREW is one Parking lot line for the next gate
("Reviewers" in plan/art.md), never a tuning session.
"""
import json
import os
import re
import struct
import subprocess
import sys
from datetime import date

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = os.path.join(ROOT, "tools", "budget.json")
REPO = "mir-reborn-project/mir-reborn-v2"

LIMITS = {"calls": 400, "tex": 100.0, "logic": 8.0, "side": 2048}   # CLAUDE.md; perf_render.gd, perf_logic.gd
WARN_AT = 0.8                    # warn at 80% of a limit
GREW = {"calls": 20, "tex": 5.0}  # moved this much since the baseline
HISTORY = 30                     # recorded cards kept
PHONE = (2400, 1080)             # the phone texture memory is judged on (T132: ~3.3 screens of buffers)
CI_SCREEN = (1280, 720)          # run_all.sh's --resolution, when a log gives no screen buffers line
SCREENS = 3.33                   # screens of RGBA8: the window's two and the lighting pass's copy (perf_render.gd)
NOISE = 2.0                      # logic and load time: GREW past twice the baseline (the runner: 1.7-1.8x at T134)
SKIP_DIRS = ("tools", ".git", ".godot", "android", "build", "shots", "test_logs")

AREA = re.compile(r"(?:Z |^)([a-z][a-z ]*?)\s+draw calls\s+(\d+)\s+objects drawn\s+\d+\s+nodes\s+\d+\s+"
                  r"video mem\s+[\d.]+ MB\s+texture mem\s+([\d.]+) MB", re.M)
LOGIC = re.compile(r"average ([\d.]+) ms per frame")
LOAD = re.compile(r"load_map saltmere: ([\d.]+)ms")
WEB = re.compile(r"(?:Z |^)(\d+)M\s+build/web\s*$", re.M)
SCREEN = re.compile(r"screen buffers ~ ([\d.]+)")


def parse(text):
    """Numbers from test logs or a CI job log: {"areas": {name: {"calls", "tex"}}, "logic", "load", "web"}."""
    out = {"areas": {}}
    for name, calls, tex in AREA.findall(text):
        out["areas"][name.strip()] = {"calls": int(calls), "tex": float(tex)}
    for key, pat, cast in (("logic", LOGIC, float), ("load", LOAD, float), ("web", WEB, int),
                           ("screen", SCREEN, float)):
        found = pat.findall(text)
        if found:
            out[key] = cast(found[-1])
    return out


def ci_log(run):
    """The build job's log of CI run number `run`, through `gh api`."""
    def api(path, jq):
        return subprocess.run(["gh", "api", f"repos/{REPO}/{path}", "--jq", jq],
                              capture_output=True, text=True, check=True).stdout.strip()
    run_id = api(f"actions/workflows/build.yml/runs?per_page=100",
                 f'.workflow_runs[] | select(.run_number == {int(run)}) | .id')
    if not run_id:
        sys.exit(f"no CI run numbered {run} among the last 100")
    job = api(f"actions/runs/{run_id}/jobs", '.jobs[] | select(.name == "build") | .id')
    return subprocess.run(["gh", "api", f"repos/{REPO}/actions/jobs/{job}/logs"],
                          capture_output=True, text=True, check=True).stdout


def dir_mb(path):
    total = 0
    for root, _, files in os.walk(path):
        total += sum(os.path.getsize(os.path.join(root, f)) for f in files)
    return round(total / 1048576)


def big_textures():
    """Game PNGs (not tools/) wider or taller than LIMITS["side"], read from the PNG header."""
    out = []
    for root, dirs, files in os.walk(ROOT):
        rel = os.path.relpath(root, ROOT)
        if rel.split(os.sep)[0] in SKIP_DIRS:
            dirs[:] = []
            continue
        for f in files:
            if f.endswith(".png"):
                with open(os.path.join(root, f), "rb") as h:
                    w, ht = struct.unpack(">II", h.read(24)[16:24])
                if max(w, ht) > LIMITS["side"]:
                    out.append((os.path.join(rel, f), w, ht))
    return out


def screen_mb(w, h):
    return w * h * 4 * SCREENS / 1048576


def phone_extra(nums):
    """MB a phone's screen buffers add over the log's (its "screen buffers ~" line, else CI's 1280x720)."""
    return screen_mb(*PHONE) - nums.get("screen", screen_mb(*CI_SCREEN))


def slower(now, then):
    """GREW for a time past NOISE times its baseline; the runner's own swing stays OK."""
    if now is None:
        return "—"
    return "GREW" if then and now > NOISE * then else "OK"


def worst(nums):
    a = nums["areas"].values()
    return (max((x["calls"] for x in a), default=None), max((x["tex"] for x in a), default=None))


def verdict(value, limit, moved=None, grew=None):
    if value is None:
        return "—"
    if value > limit:
        return "OVER"
    if value >= WARN_AT * limit:
        return "WARN"
    if moved is not None and grew is not None and moved > grew:
        return "GREW"
    return "OK"


def delta(now, then):
    if now is None or then is None:
        return ""
    d = now - then
    return f"{d:+.0f}" if abs(d) >= 0.5 else "±0"


def report(nums, base, md):
    b_areas = base.get("areas", {})
    since = f"{base.get('card', '?')} (run {base.get('run', '?')})"
    order = ["—", "OK", "GREW", "WARN", "OVER"].index
    more = phone_extra(nums)
    rows = []
    for name, x in nums["areas"].items():
        b = b_areas.get(name, {})
        v = max([verdict(x["calls"], LIMITS["calls"], x["calls"] - b.get("calls", x["calls"]), GREW["calls"]),
                 verdict(x["tex"], LIMITS["tex"], x["tex"] - b.get("tex", x["tex"]), GREW["tex"]),
                 verdict(x["tex"] + more, LIMITS["tex"])], key=order)
        rows.append((name, f"{x['calls']} ({delta(x['calls'], b.get('calls'))})",
                     f"{x['tex']:.0f} MB ({delta(x['tex'], b.get('tex'))})", f"~{x['tex'] + more:.0f} MB", v))
    wc, wt = worst(nums)
    lines = []
    flags = [r for r in rows if r[4] in ("OVER", "WARN", "GREW")]
    head = "### Budget (the Quartermaster)"
    phone = f"{PHONE[0]}x{PHONE[1]}"
    if md:
        lines += [head, "", f"Limits: {LIMITS['calls']} draw calls, {LIMITS['tex']:.0f} MB texture memory "
                  f"(also judged on a {phone} phone: +{more:.0f} MB of screen buffers over this log's), "
                  f"{LIMITS['logic']:.0f} ms logic a frame, {LIMITS['side']} px a texture; WARN at "
                  f"{WARN_AT:.0%}; change since {since}.", "",
                  "| Area | Draw calls | Texture memory | On a phone | Verdict |", "|---|---|---|---|---|"]
        lines += [f"| {a} | {c} | {t} | {p} | {v} |" for a, c, t, p, v in rows]
        lines.append("")
    else:
        lines += [head, f"change since {since}; texture memory also on a {phone} phone (+{more:.0f} MB)"]
        lines += [f"  {v:4}  {a:12} draw calls {c:12} texture {t:12} phone {p}" for a, c, t, p, v in rows]
    if wc is not None:
        lines.append(f"Worst: {wc} draw calls ({wc / LIMITS['calls']:.0%} of the limit), "
                     f"{wt:.0f} MB texture memory ({wt / LIMITS['tex']:.0%}), "
                     f"~{wt + more:.0f} MB on a phone ({(wt + more) / LIMITS['tex']:.0%}).")
    extra = []
    if "logic" in nums:
        v = max(verdict(nums["logic"], LIMITS["logic"]), slower(nums["logic"], base.get("logic")), key=order)
        flags += [v] if v != "OK" else []
        extra.append(f"logic {nums['logic']:.2f} ms a frame ({delta(nums['logic'], base.get('logic'))}) {v}")
    if "load" in nums:
        v = slower(nums["load"], base.get("load"))
        flags += [v] if v != "OK" else []
        extra.append(f"Saltmere loads in {nums['load']:.0f} ms ({delta(nums['load'], base.get('load'))}) {v}")
    if "logic" in nums or "load" in nums:
        extra.append(f"times GREW past {NOISE:.0f}x the baseline (the runner alone moves them up to ~1.8x)")
    if "web" in nums:
        extra.append(f"web build {nums['web']} MB ({delta(nums['web'], base.get('web'))})")
    if extra:
        lines.append("; ".join(extra) + ".")
    big = big_textures()
    lines.append(f"Textures over {LIMITS['side']} px: " +
                 (", ".join(f"{p} {w}x{h}" for p, w, h in big) + " OVER" if big else "none."))
    hist = base.get("history", [])
    if len(hist) >= 2:
        steps = [(hist[i]["card"], hist[i]["tex"] - hist[i - 1]["tex"]) for i in range(1, len(hist))
                 if hist[i].get("tex") is not None and hist[i - 1].get("tex") is not None]
        if steps:
            card, most = max(steps, key=lambda s: s[1])
            lines.append(f"Texture memory {hist[0]['tex']:.0f} → {hist[-1]['tex']:.0f} MB over the last "
                         f"{len(hist)} records ({hist[0]['card']} → {hist[-1]['card']}); the biggest step: "
                         f"{card} (+{most:.0f} MB).")
    if flags or big:
        lines.append("To do: one Parking lot line for the next gate (\"Reviewers\" in plan/art.md); no tuning in a card.")
    return "\n".join(lines) + "\n"


def record(nums, base, card, run):
    wc, wt = worst(nums)
    new = {"card": card, "run": run, "date": date.today().isoformat(), "areas": nums["areas"]}
    for key in ("logic", "load", "web"):
        if key in nums:
            new[key] = nums[key]
    hist = base.get("history", []) + [{"card": card, "run": run, "date": new["date"], "calls": wc, "tex": wt}]
    new["history"] = hist[-HISTORY:]
    with open(BASE, "w") as f:
        json.dump(new, f, indent=1)
        f.write("\n")
    print(f"recorded {card} (run {run}) as the baseline: worst {wc} draw calls, {wt:.0f} MB")


def main(argv):
    md = "--md" in argv
    argv = [a for a in argv if a != "--md"]
    opts = {}
    for key in ("--run", "--record", "--web"):
        if key in argv:
            i = argv.index(key)
            opts[key] = argv[i + 1]
            del argv[i:i + 2]
    text = ""
    if "--run" in opts:
        text += ci_log(opts["--run"])
    for path in argv:
        if os.path.exists(path):
            with open(path, errors="replace") as f:
                text += f.read() + "\n"
    nums = parse(text)
    if "--web" in opts and os.path.isdir(opts["--web"]):
        nums["web"] = dir_mb(opts["--web"])
    base = {}
    if os.path.exists(BASE):
        with open(BASE) as f:
            base = json.load(f)
    if "--record" in opts:
        if not nums["areas"]:
            sys.exit("no render_budget lines found: nothing recorded")
        record(nums, base, opts["--record"], int(opts["--run"]) if "--run" in opts else None)
        return
    if not nums["areas"]:
        print("### Budget (the Quartermaster)\nno render_budget lines found (did the test run?)")
        return
    sys.stdout.write(report(nums, base, md))


if __name__ == "__main__":
    main(sys.argv[1:])
