"""The gear ladder (T198, owner 2026-12-27: "get them ordered in a sheet and focus on coverage"): every weapon in the order it is
found, what each level has to offer in each slot, and the places with nothing in them. GEAR.md, "Loot and looks", is its text.

  python3 tools/gear_ladder.py <raw dir> <out.jpg>        the raw dir is weapon_panel.py's: render rusty bronze hatchet sabre2 fang2 cutlass bell first
"""
import os
import sys

from PIL import Image, ImageDraw, ImageFont, ImageStat

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
W, PAD, PPM = 1400, 20, 1000
INK, DIM, PAPER, BACK = (245, 235, 205), (190, 182, 160), (104, 104, 107), (22, 22, 24)
MADE, DRAWN, NONE = (120, 160, 110), (214, 168, 84), (196, 92, 74)
WORD = {"made": ("In the game", MADE), "turn": ("In the game, turned round here", DRAWN), "drawn": ("Drawn, waits for your yes", DRAWN)}

# raw picture, name, level, where, damage, state: in the order they are found
LADDER = [
    ("rusty", "Rusty Shortsword", 1, "Everyday: Odric, foxes", "1 to 2", "made"),
    ("bronze", "Bronze Blade", 2, "Everyday: Odric, monsters", "2 to 3", "made"),
    ("hatchet", "Wrecker's Hatchet", 3, "Everyday: Odric, monsters", "3 to 4", "drawn"),
    ("sabre2", "Ashwood Sabre", 5, "Prize: the Warrens' chests", "3 to 5", "turn"),
    ("fang2", "Den Mother's Fang", 6, "Boss's own: Old Ember", "5 to 8", "turn"),
    ("cutlass", "Tidewarden's Cutlass", 9, "Prize: the Hollow Deep's chests", "6 to 9", "drawn"),
    ("bell", "The Hollow Bell", 12, "Boss's own: Vael", "8 to 12", "drawn"),
]
SLOTS = [("Weapons", [(1, "rusty", 1), (2, "bronze", 1), (3, "hatchet", 0), (5, "sabre2", 1), (6, "fang2", 1), (9, "cutlass", 0), (12, "bell", 0)]),
         ("Armour", [(1, "padded_tunic", 1), (5, "studded_leather", 1), (6, "emberhide_vest", 1)]),
         ("Rings", [(1, "copper_band", 1), (4, "mending_ring", 1), (6, "cinder_ring", 1)])]
# each class's own: (where, [per class: a picture of LADDER, or (what it is, two lines)])
CLASSES = ["Sellsword", "Ashcaller", "Saltbinder"]
OWN = [("The Warrens, level 5", ["sabre2", ("Charred Rod", "burnt wood in iron", "bands, a dead coal"), ("Marsh Hook", "a bone hook hung", "with salt charms")]),
       ("The Hollow Deep, level 10", [("Barrow Blade", "a buried king's", "broad black sword"), ("Crypt Candle", "a bronze sceptre", "thick with old wax"),
                                      ("Tidebone Sceptre", "whale rib, shell", "and one dull pearl")])]


def font(n, bold=True):
    return ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf" % ("-Bold" if bold else ""), n)


def dashed(d, box, col, step=22, wide=4):
    x0, y0, x1, y1 = box
    for x in range(x0, x1, step):
        for y in (y0, y1 - wide):
            d.rectangle((x, y, min(x + step * 0.6, x1), y + wide), fill=col)
    for y in range(y0, y1, step):
        for x in (x0, x1 - wide):
            d.rectangle((x, y, x + wide, min(y + step * 0.6, y1)), fill=col)


def main(raw, out):
    f1, f2, f3, f4 = font(48), font(38), font(31, False), font(28)
    im = Image.new("RGB", (W, 7000), BACK)
    d = ImageDraw.Draw(im)
    flags = Image.open(os.path.join(ROOT, "tiles", "hollow", "flags.png")).convert("RGB").resize((150, 150), Image.LANCZOS)
    mean = ImageStat.Stat(flags.convert("L")).mean[0]
    flags = flags.point(lambda v: int(min(255, v * 40 / mean)))

    def side(name, w, h, most):
        p = Image.open(os.path.join(raw, name + "_side.png"))
        p = p.crop(p.getbbox())
        k = min(most, (w - 30) / p.size[0] * PPM, (h - 30) / p.size[1] * PPM) / PPM
        return p.convert("RGBa").resize((round(p.size[0] * k), round(p.size[1] * k)), Image.LANCZOS).convert("RGBA")

    def put(p, x, y, w, h):
        im.paste(p, (x + (w - p.size[0]) // 2, y + (h - p.size[1]) // 2), p)

    y = 18
    d.text((PAD, y), "What there is to find, level by level", font=f1, fill=INK)
    y += 76
    left, cell = 190, (W - PAD * 2 - 190) // 15
    for i in range(15):
        t = str(i + 1)
        d.text((PAD + left + i * cell + cell // 2 - d.textlength(t, font=f3) / 2, y), t, font=f3, fill=DIM)
    y += 44
    for slot, has in SLOTS:
        d.text((PAD, y + 20), slot, font=f3, fill=INK)
        at = {lv: (name, made) for lv, name, made in has}
        for i in range(15):
            x, box = PAD + left + i * cell, None
            box = (x + 2, y, x + cell - 2, y + cell)
            if i + 1 not in at:
                d.rectangle(box, fill=(34, 34, 37))
                continue
            name, made = at[i + 1]
            d.rectangle(box, fill=PAPER)
            icon = os.path.join(ROOT, "items", name + ".png")
            if os.path.exists(icon):
                p = Image.open(icon).convert("RGBA").resize((cell - 12, cell - 12), Image.LANCZOS)
            else:
                p = side(name, 1000, 1000, 110)
                p = p.rotate(45, expand=True, resample=Image.BICUBIC)
                p.thumbnail((cell - 10, cell - 10), Image.LANCZOS)
            put(p, x, y, cell, cell)
            if not made:
                dashed(d, tuple(int(v) for v in box), DRAWN, 16, 4)
        y += cell + 8
    y += 6
    d.text((PAD, y), "Dashed: drawn, not in the game yet. Dark: nothing new.", font=f3, fill=DIM)
    y += 42
    d.text((PAD, y), "After level 7 there is nothing better in the game today.", font=f3, fill=(232, 150, 120))
    y += 74

    d.text((PAD, y), "The weapons, in order", font=f1, fill=INK)
    y += 76
    for name, title, lv, where, dmg, state in LADDER:
        h, w0, w1 = 330, 282, 520
        c = flags.crop((0, 0, 94, 110)).convert("RGBA")
        c.alpha_composite(Image.open(os.path.join(raw, name + "_135.png")).crop((27, 11, 121, 121)))
        im.paste(c.resize((w0, h), Image.NEAREST).convert("RGB"), (PAD, y))
        x = PAD + w0 + 8
        d.rectangle((x, y, x + w1 - 1, y + h - 1), fill=PAPER)
        put(side(name, w1, h, 520), x, y, w1, h)
        x += w1 + 22
        d.text((x, y + 4), "Level %d" % lv, font=f3, fill=DIM)
        d.text((x, y + 48), title, font=f2, fill=INK)
        kind, place = where.split(": ")
        d.text((x, y + 112), kind, font=f4, fill=INK)
        d.text((x, y + 150), place, font=f3, fill=DIM)
        d.text((x, y + 200), "%s damage" % dmg, font=f3, fill=DIM)
        word, col = WORD[state]
        d.rectangle((x, y + 268, x + 16, y + 300), fill=col)
        d.text((x + 28, y + 266), word, font=f3, fill=col)
        y += h + 18
    y += 26

    d.text((PAD, y), "Each class's own: five to draw", font=f1, fill=INK)
    y += 76
    w = (W - PAD * 2 - 24) // 3
    for i, c in enumerate(CLASSES):
        d.text((PAD + i * (w + 12) + w / 2 - d.textlength(c, font=f2) / 2, y), c, font=f2, fill=INK)
    y += 58
    for place, row in OWN:
        d.text((PAD, y), place, font=f3, fill=DIM)
        y += 46
        for i, it in enumerate(row):
            x = PAD + i * (w + 12)
            if isinstance(it, str):
                d.rectangle((x, y, x + w, y + 210), fill=PAPER)
                put(side(it, w, 210, 420), x, y, w, 180)
                t = [r[1] for r in LADDER if r[0] == it][0]
                d.text((x + w / 2 - d.textlength(t, font=f4) / 2, y + 170), t, font=f4, fill=INK)
                continue
            dashed(d, (x, y, x + w, y + 210), NONE)
            for j, (t, f, col) in enumerate(((it[0], f2, INK), (it[1], f3, DIM), (it[2], f3, DIM))):
                d.text((x + w / 2 - d.textlength(t, font=f) / 2, y + 38 + j * 46 + (10 if j else 0)), t, font=f, fill=col)
        y += 210 + 24
    d.text((PAD, y), "Levels 13 to 15", font=f3, fill=DIM)
    y += 46
    dashed(d, (PAD, y, W - PAD, y + 150), NONE)
    for j, (t, f, col) in enumerate((("One very rare find", f2, INK), ("so scarce that most players only hear of it", f3, DIM))):
        d.text((W / 2 - d.textlength(t, font=f) / 2, y + 28 + j * 54), t, font=f, fill=col)
    y += 150 + PAD
    im.crop((0, 0, W, y)).save(out, quality=90)


if __name__ == "__main__":
    main(*sys.argv[1:3])
