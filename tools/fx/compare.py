# Before / after: each power move in its normal colours, then in its power colour (emp.py).
# usage: python3 -I compare.py <repo> <downloads dir> <out dir>
import sys, os, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import emp
import ladder            # Firebolt
import fxlib as F
import ladders2 as L2    # Cleave, Salt Charm
import flash             # Flashfire
import cleave2           # Cleave, reworked
import others2           # Battering Ram, Two Bound

OUT = sys.argv[3]
def img(a): return Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))

def fire():  return ladder.panel(5, random.Random(7 + 5))
def cleave(): return cleave2.panel(5, random.Random(16))
def charm():
    F.HERO_X = 120; return L2.charm_panel(5, random.Random(16))
def flashfire(): return flash.flash_panel("reach", "power", 22)
def ram(): return others2.rush(2, random.Random(6))
def bound(): return others2.bind(2, random.Random(10))

ROWS = [
    ("Firebolt", "Ashcaller: hotter. Like a gas flame, blue at its edges; the body stays orange.", fire, (40, 270)),
    ("Flashfire", "The same fire for the Ashcaller's other power move.", flashfire, (40, 470)),
    ("Cleave", "Sellsword: bloodier. The gold arcs and red-gold runes turn crimson.", cleave, (60, 320)),
    ("Battering Ram", "The charge: cracks, glyphs and sparks crimson; the dust stays dust.", ram, (70, 290)),
    ("Salt Charm", "Saltbinder: deeper. The teal turns to deep-sea blue, a white salt core.", charm, (40, 270)),
    ("Two Bound", "The Drowned: the black water turns deep blue; the salt stays white.", bound, (100, 300)),
]
fH = ImageFont.truetype(F.REPO + "/fonts/MarcellusSC.ttf", 24)
fT = ImageFont.truetype(F.REPO + "/fonts/Spectral-Medium.ttf", 17)
fL = ImageFont.truetype(F.REPO + "/fonts/MarcellusSC.ttf", 18)
blocks = []
head = Image.new("RGB", (600, 74), L2.BG); d = ImageDraw.Draw(head)
d.text((14, 10), "The power move's colour", font=ImageFont.truetype(F.REPO + "/fonts/MarcellusSC.ttf", 30), fill=L2.INK)
d.text((14, 48), "EFFECTS.md section 6. Each pair: normal colours above, the power move below.", font=L2.fS, fill=(176, 158, 128))
blocks.append(head)
for (name, text, fn, (y0, y1)) in ROWS:
    cap = Image.new("RGB", (600, 58), L2.BG); d = ImageDraw.Draw(cap)
    d.text((14, 6), name, font=fH, fill=L2.INK); d.text((14, 34), text, font=fT, fill=L2.TEXT)
    blocks.append(cap)
    for on, label in ((False, "Normal"), (True, "Power move")):
        emp.ON = on
        p = img(fn()).crop((0, y0, 600, y1))
        d = ImageDraw.Draw(p); d.text((12, 8), label, font=fL, fill=(236, 214, 160))
        blocks.append(p)
        blocks.append(Image.new("RGB", (600, 4), L2.BG))
emp.ON = True
out = Image.new("RGB", (600, sum(b.height for b in blocks)), L2.BG); y = 0
for b in blocks: out.paste(b, (0, y)); y += b.height
out.save(os.path.join(OUT, "effects_power_colours.png")); print(out.size)
