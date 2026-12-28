"""The art check (T101; STYLE.md): measure art against the style guide's ranges.

  python3 tools/style_check.py <png ...>        the named files (a set or a piece's variants together)
  python3 tools/style_check.py --changed [base] PNGs added or changed since base (default origin/main)
  python3 tools/style_check.py --all            every art file in the repository

One line per asset, not per frame: a character set's frames (sprites/<set>/) are measured together,
as are a piece's variants (name_0, name_1, ...). Prints kind, saturation, flat, pure colour, black and PASS,
or OUT with the range broken. Exit code is always 0 (CI lists, never fails). Run from the repo root.
"""
import glob, os, re, subprocess, sys, warnings
warnings.filterwarnings("ignore")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from style_board import stats

# kind -> (saturation <=, flat <=, pure colour <=, black <=); None = not limited. STYLE.md's table.
# Black (owner, 2026-12-28: the town's wall, up to 42% of it, passed every check for four weeks): shade that shows no material.
RANGES = {
    "building":  (0.32, 0.35, 0.01, 0.10),
    "kit piece": (0.40, 0.45, 0.02, 0.10),
    "prop":      (0.45, 0.35, 0.06, 0.10),
    "decal":     (None, 0.30, 0.10, None),
    "block":     (0.45, 0.35, 0.01, 0.10),
    "character": (0.45, None, 0.20, 0.10),
}
DARK_ON_PURPOSE = "/rock_dwall_"   # the dungeons' walls: their mouths and drops are meant to be black. Measured, never OUT for it

# Art passed at a gate AND by the art lead (T102 review) whose numbers fall outside its kind's range:
# (path pattern, why). A piece the art lead sends back is not excepted: its OUT line stays until it is fixed.
EXCEPT = [
    (r"prop_crates", "passed at Gate 12b; scrubbed deal boards read warm"),
    (r"sprites/hero_w_[fm]_rusty", "the rusty blade: dull rust passed by the art lead (T102 review)"),
]

# Not measured: light, photos graded by the shader, water, UI, items (STYLE.md "Not measured").
SKIP = re.compile(r"(^|/)(shadow_|rockshadow_|bldshadow_|lantern|rocklantern|glow_|fx/|ui/|items/|"
                  r"(grass|soil|sand|dirt|mud|heath|frostgrass|burnt|scree|cobble|stone|wood|planks|plaster|roof|door|glazing|water|floor|noise)[_.0-9a-z]*\.png$)")
SKIP_DIRS = ("fx/", "ui/", "items/", "sounds/", "fonts/", "tools/", "tiles/palette",
             "tiles/baked/")          # (T187: gen_baked.gd's sheets of pieces measured where they are made)


def kind_of(p):
    n = os.path.basename(p)
    if p.startswith("sprites/"): return "character"
    if n.startswith("bld_"): return "building"
    if re.match(r"rock_(side|top)\.png$", n): return "block"
    if n.startswith("rock_"): return "kit piece"
    if n.startswith(("prop_", "cave_mouth")): return "prop"
    if n.startswith("decal_"): return "decal"
    if re.match(r"(hedge_|.*_(side|top)\.png$)", n): return "block"
    return None


def asset_key(p):
    if p.startswith("sprites/"): return os.path.dirname(p)
    return re.sub(r"_\d+(\.png)$", r"\1", p)


def measured(p):
    if not p.endswith(".png") or p.startswith(SKIP_DIRS) or SKIP.search(p): return False
    return kind_of(p) is not None


def group(paths):
    g = {}
    for p in paths:
        p = os.path.relpath(p) if os.path.isabs(p) else p
        if measured(p): g.setdefault(asset_key(p), []).append(p)
    return g


def measure(files):
    if len(files) > 16:  # a character set: sixteen frames spread over it
        files = [files[int(i * len(files) / 16)] for i in range(16)]
    rows = [s for s in (stats(f) for f in files) if s and s["flat"] == s["flat"]]
    if not rows: return None
    return {k: sum(r[k] for r in rows) / len(rows) for k in ("sat", "flat", "candy", "black")}


def verdict(path, kind, m):
    why = []
    for name, v, lim in zip(("saturation", "flat", "pure colour", "black"), (m["sat"], m["flat"], m["candy"], m["black"]), RANGES[kind]):
        if name == "black" and DARK_ON_PURPOSE in path: continue
        if lim is not None and v > lim: why.append(f"{name} {v:.2f} > {lim:.2f}")
    if why:
        for pat, reason in EXCEPT:
            if re.search(pat, path): return "PASS", f"excepted: {reason}"
        return "OUT", "; ".join(why)
    return "PASS", ""


def check(paths, quiet_pass=False):
    out = 0
    for key, files in sorted(group(paths).items()):
        m = measure(sorted(files))
        if not m: continue
        kind = kind_of(files[0])
        v, why = verdict(key, kind, m)
        out += v == "OUT"
        if quiet_pass and v == "PASS": continue
        print(f"{v:4} {key}  [{kind}] sat {m['sat']:.2f} flat {m['flat']*100:.0f}% pure {m['candy']*100:.0f}% black {m['black']*100:.0f}%" + (f"  {why}" if why else ""))
    return out


def changed(base):
    r = subprocess.run(["git", "diff", "--name-only", "--diff-filter=AM", base + "...HEAD", "--", "*.png"],
                       capture_output=True, text=True)
    if r.returncode: r = subprocess.run(["git", "diff", "--name-only", "--diff-filter=AM", base, "HEAD", "--", "*.png"],
                                        capture_output=True, text=True)
    return [p for p in r.stdout.split("\n") if p]


def main(a):
    if not a: print(__doc__); return
    if a[0] == "--all":
        paths = [p for p in glob.glob("**/*.png", recursive=True)]
        out = check(paths)
    elif a[0] == "--changed":
        paths = changed(a[1] if len(a) > 1 else "origin/main")
        out = check(paths, quiet_pass=True)
        if not out: print("all in range")
    else:
        out = check(a)
    print(f"{out} out of range", file=sys.stderr)


if __name__ == "__main__":
    main(sys.argv[1:])
