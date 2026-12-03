# Mock-up beside the game: each cast of tools/tests/fx.gd (run with FX_EACH=1, two moments each) next to
# the mock-up panel it was built from, so a gap between the design and the game shows before a pull request
# (owner, 2026-12-03: the Saltbinder's effects "did not work as we planned").
# usage: python3 -I tools/fx/vs_game.py <repo> <shot dir holding fx_00.png ...> <out.png>
import sys, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont

REPO, SHOTS, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
BG, INK, TEXT = (16, 13, 11), (226, 190, 112), (196, 178, 146)
H = 300   # every picture in a row is scaled to this height

# tools/tests/fx.gd's CASES, in order -> (mock-up sheet, panel index)
CASES = [
    ("Cleave, Fury 3 (nearest mock-up: Keen Edge, step 2)", "effects_ladder_cleave", 2),
    ("Reaper, power move", "effects_ladder_cleave", 8),
    ("Shoulder Rush", "effects_others", 0),
    ("Battering Ram, power move", "effects_others", 2),
    ("Iron Skin, Unbroken", "effects_buffs", 0),
    ("Firebolt, Wildfire, Cinders 3", "effects_ladder", 4),
    ("Flashfire, Wide Ring, power move", "effects_flashfire", 8),
    ("Ash Ward, Burning Ward", "effects_buffs", 1),
    ("Salt Charm, power move", "effects_ladder_salt_charm", 5),
    ("Brine Mend, Salt Circle", "effects_buffs", 2),
    ("Drowned Captain, power move (nearest mock-up: Two Bound's)", "effects_others", 7),
]

def panels(name):
    """A sheet's panels: caption rows are plain background at both side margins, panel rows never are."""
    im = Image.open(os.path.join(REPO, "tools/mockups", name + ".png")).convert("RGB")
    a = np.asarray(im).astype(int)
    edge = np.concatenate([a[:, :8], a[:, -8:]], 1)
    cap = (np.abs(edge - np.array(BG)).max(-1) <= 2).all(1)
    runs, start = [], None
    for y, c in enumerate(list(cap) + [True]):
        if not c and start is None:
            start = y
        if c and start is not None:
            if runs and start - runs[-1][1] < 10:   # a dark row inside a panel, not a caption
                runs[-1] = (runs[-1][0], y)
            else:
                runs.append((start, y))
            start = None
    return im, [r for r in runs if r[1] - r[0] > 100]

def fit(im):
    return im.resize((int(im.width * H / im.height), H), Image.LANCZOS)

font = ImageFont.truetype(os.path.join(REPO, "fonts/MarcellusSC.ttf"), 22)
small = ImageFont.truetype(os.path.join(REPO, "fonts/Spectral-Medium.ttf"), 16)
rows, cache = [], {}
for i, (label, sheet, k) in enumerate(CASES):
    if sheet not in cache:
        cache[sheet] = panels(sheet)
    im, runs = cache[sheet]
    y0, y1 = runs[k]
    parts = [fit(im.crop((0, y0, im.width, y1)))]
    for m in (0, 1):
        p = os.path.join(SHOTS, "fx_%02d.png" % (2 * i + m))
        parts.append(fit(Image.open(p).convert("RGB")) if os.path.exists(p) else Image.new("RGB", (600, H), BG))
    w = sum(p.width for p in parts) + 12 * (len(parts) - 1)
    row = Image.new("RGB", (w, H + 34), BG)
    d = ImageDraw.Draw(row)
    d.text((8, 4), label, font=font, fill=INK)
    d.text((parts[0].width + 20, 8), "the game, 0.1 s and 0.32 s after the cast", font=small, fill=TEXT)
    x = 0
    for p in parts:
        row.paste(p, (x, 34))
        x += p.width + 12
    rows.append(row)
W = max(r.width for r in rows)
out = Image.new("RGB", (W, sum(r.height for r in rows) + 8 * len(rows)), BG)
y = 0
for r in rows:
    out.paste(r, (0, y))
    y += r.height + 8
out.save(OUT)
print(OUT, out.size)
