"""Systematic art review (STYLE.md, PLAN's "Style"): every art asset gets the art lead's verdict, and the
ledger (tools/style_ledger.json) remembers which, so nothing is skipped and a changed file is reviewed again.

  python3 tools/style_review.py --status              counts, and the assets with no verdict or changed since
  python3 tools/style_review.py --sheets <dir> [--only] contact sheets of every asset (--only: just the unreviewed),
                                                      each under the board's Yes row, with the art check's verdict
  python3 tools/style_review.py --record PASS|REVISE <key ...> [-- note]   file the art lead's verdict for assets
  python3 tools/style_review.py --record HELD <key ...> -- "<the owner's words>"   the owner keeps a piece the art
                                                      lead sent back (listed apart; it goes round again if it changes)
  python3 tools/style_review.py --record PASS|REVISE --sheet <dir>/<sheet>.png   ... for every asset on a sheet

An asset is a `style_check.py` key (a piece with its variants, a character set). Its hash covers all its files.
Run from the repository root. `--status` exits 1 when assets are unreviewed and `--strict` is given.
"""
import glob, hashlib, json, os, sys, datetime, warnings
warnings.filterwarnings("ignore")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import style_check as sc
from style_board import YES, path as board_path
from PIL import Image, ImageDraw, ImageFont

LEDGER = "tools/style_ledger.json"
PER_SHEET, COLS, CW, CH = 20, 5, 300, 250


def load():
    return json.load(open(LEDGER)) if os.path.exists(LEDGER) else {}


def save(d):
    json.dump(d, open(LEDGER, "w"), indent=1, sort_keys=True); open(LEDGER, "a").write("\n")


def assets():
    return sc.group(glob.glob("**/*.png", recursive=True))


def digest(files):
    h = hashlib.sha1()
    for f in sorted(files): h.update(open(f, "rb").read())
    return h.hexdigest()[:12]


def state(key, files, ledger):
    e = ledger.get(key)
    if not e: return "new"
    return "changed" if e["hash"] != digest(files) else e["verdict"]


def status(strict=False):
    led, a = load(), assets()
    st = {k: state(k, f, led) for k, f in a.items()}
    counts = {}
    for v in st.values(): counts[v] = counts.get(v, 0) + 1
    print(f"{len(a)} assets: " + ", ".join(f"{v} {n}" for v, n in sorted(counts.items())))
    todo = sorted(k for k, v in st.items() if v in ("new", "changed"))
    for k in todo: print(f"  {st[k].upper():8} {k}")
    for k, v in sorted(st.items()):
        if v in ("REVISE", "HELD"): print(f"  {v:8} {k}  ({led[k].get('note', '')})")
    if strict and todo: sys.exit(1)


_LAYOUT = None


def sprite_layout():
    global _LAYOUT
    if _LAYOUT is None:
        t = open("data/sprites.gd").read()
        _LAYOUT = json.loads(t[t.index(":=") + 2:].strip().split("\n")[0])
    return _LAYOUT


def cell(files, label, verdict):
    pick = next((f for f in files if "Idle_180" in f or "Idle_135" in f), files[0])
    im = Image.open(pick).convert("RGBA")
    if "hedge" in pick: im = im.crop((0, 0, 128, 64))
    if pick.startswith("sprites/"):  # a strip of frames: show the first, at up to 2x (data/sprites.gd's frame size)
        lay = sprite_layout().get(pick.split("/")[1], {}).get(os.path.basename(pick)[:-4])
        if lay: im = im.crop((0, 0, lay[0], lay[1]))
    k = min((CW - 16) / im.width, (CH - 52) / im.height, 2.0)
    im = im.resize((max(1, int(im.width * k)), max(1, int(im.height * k))), Image.LANCZOS)
    bg = Image.new("RGBA", (CW, CH), (58, 54, 46, 255))
    bg.alpha_composite(im, ((CW - im.width) // 2, 8 + (CH - 52 - im.height) // 2))
    d = ImageDraw.Draw(bg)
    f = ImageFont.load_default()
    d.text((8, CH - 40), label[-44:], fill=(225, 216, 198), font=f)
    d.text((8, CH - 24), verdict, fill=(230, 120, 100) if verdict.startswith("OUT") else (170, 200, 150), font=f)
    return bg.convert("RGB")


def sheets(outdir, only):
    os.makedirs(outdir, exist_ok=True)
    led, a = load(), assets()
    items = []
    for key, files in sorted(a.items()):
        if only and state(key, files, led) not in ("new", "changed"): continue
        files = sorted(files)
        m = sc.measure(files)
        v, why = sc.verdict(key, sc.kind_of(files[0]), m) if m else ("not measured", "(too thin)")
        items.append((sc.kind_of(files[0]), key, files, v + (" " + why if why else "")))
    made = []
    for kind in sorted({i[0] for i in items}):
        mine = [i for i in items if i[0] == kind]
        for n in range(0, len(mine), PER_SHEET):
            chunk = mine[n:n + PER_SHEET]
            rows = (len(chunk) + COLS - 1) // COLS
            yes = [Image.open(board_path(p)).convert("RGBA") for _, p in YES]
            W = COLS * CW
            sheet = Image.new("RGB", (W, 150 + rows * CH), (24, 22, 20))
            d = ImageDraw.Draw(sheet); f = ImageFont.load_default()
            d.text((8, 4), f"YES row (the board): hold every piece below to it.  {kind} sheet {n // PER_SHEET + 1}", fill=(214, 190, 130), font=f)
            for i, y in enumerate(yes):
                k = min(140 / y.width, 130 / y.height)
                y = y.resize((max(1, int(y.width * k)), max(1, int(y.height * k))), Image.LANCZOS)
                bg = Image.new("RGBA", (190, 140), (58, 54, 46, 255)); bg.alpha_composite(y, ((190 - y.width) // 2, (140 - y.height) // 2))
                sheet.paste(bg.convert("RGB"), (8 + i * 196, 18))
            for i, (_, key, files, v) in enumerate(chunk):
                sheet.paste(cell(files, key, v), ((i % COLS) * CW, 150 + (i // COLS) * CH))
            out = f"{outdir}/review_{kind.replace(' ', '_')}_{n // PER_SHEET + 1}.png"
            sheet.save(out)
            json.dump([i[1] for i in chunk], open(out + ".json", "w"))
            made.append(out)
    print("\n".join(made) or "nothing to review")


def record(verdict, keys, note):
    led, a = load(), assets()
    for k in keys:
        if k not in a: print(f"unknown asset {k}", file=sys.stderr); continue
        led[k] = dict(hash=digest(a[k]), verdict=verdict, note=note, date=datetime.date.today().isoformat())
    save(led); print(f"{len(keys)} recorded {verdict}")


def main(av):
    if not av or av[0] == "--status": return status("--strict" in av)
    if av[0] == "--sheets": return sheets(av[1], "--only" in av)
    if av[0] == "--record":
        verdict, rest = av[1], av[2:]
        note = ""
        if "--" in rest: i = rest.index("--"); note = " ".join(rest[i + 1:]); rest = rest[:i]
        if rest and rest[0] == "--sheet": rest = json.load(open(rest[1] + ".json"))
        return record(verdict, rest, note)
    print(__doc__)


if __name__ == "__main__":
    try: main(sys.argv[1:])
    except BrokenPipeError: pass
