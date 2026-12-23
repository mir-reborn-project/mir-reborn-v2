"""Lays out the gear concepts' sheets from gear_concepts.py's renders (tools/.cache/gear_out) as tools/mockups/gear_*.jpg."""
import json
import os
import re

from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, ".cache", "gear_out")
MOCK = os.path.join(HERE, "mockups")
PAPER, INK, DIM, GOLD, CARD = (24, 22, 20), (226, 215, 190), (164, 153, 132), (205, 163, 88), (45, 42, 38)


def font(size, head=False):
    return ImageFont.truetype(os.path.join(HERE, "..", "fonts", "MarcellusSC.ttf" if head else "Spectral-Medium.ttf"), size)


def backdrop(w, h):
    """A dim wall with a lighter middle, so dark iron reads against it."""
    im = Image.new("L", (w // 4, h // 4), 0)
    d = ImageDraw.Draw(im)
    d.ellipse([w * 0.02, h * 0.02, w * 0.23, h * 0.20], fill=150)
    im = im.filter(ImageFilter.GaussianBlur(w // 14)).resize((w, h))
    a, b = Image.new("RGB", (w, h), (50, 47, 43)), Image.new("RGB", (w, h), (118, 110, 99))
    return Image.composite(b, a, im)


def bloom(img, name, k=1.0):
    """Adds the light that name_glow.png holds, spread out as a lens spreads it."""
    p = os.path.join(OUT, name + "_glow.png")
    if not os.path.exists(p):
        return img
    g = Image.open(p).convert("RGBA")
    base = Image.new("RGB", g.size)
    base.paste(g.convert("RGB"), (0, 0), g)
    base = base.resize(img.size)
    for r, q in ((img.width // 90, 0.7), (img.width // 24, 0.75), (img.width // 9, 0.55)):
        img = ImageChops.screen(img, ImageEnhance.Brightness(base.filter(ImageFilter.GaussianBlur(max(1, r)))).enhance(q * k * 1.5))
    return img


def big(name, w=440, h=640):
    im = backdrop(w, h)
    p = os.path.join(OUT, name + ".png")
    if not os.path.exists(p):
        return im
    a = Image.open(p).convert("RGBA").resize((w, h), Image.LANCZOS)
    d = Image.new("L", (w, h), 0)          # the figure's contact shadow
    ImageDraw.Draw(d).ellipse([w * 0.24, h * 0.868, w * 0.80, h * 0.93], fill=170)
    im.paste((14, 13, 12), (0, 0), d.filter(ImageFilter.GaussianBlur(12)))
    im.paste(a, (0, 0), a)
    return bloom(im, name)


Z = 3             # sheet pixels to the game's: a 2200 px sheet across an upright 1080 px phone shows the small figures at their size in the game
_ground = {}


def ground(w, h, dark=0.6):
    """The game's cobbles (tiles/saltmere/cobble.png, four tiles across) as its camera sees them, at the game's pixels."""
    if "g" not in _ground:
        c = Image.open(os.path.join(HERE, "..", "tiles", "saltmere", "cobble.png")).convert("RGB")
        t = Image.new("RGB", (c.width * 6, c.height * 6))
        for i in range(36):
            t.paste(c, (i % 6 * c.width, i // 6 * c.height))
        t = t.rotate(45, Image.BICUBIC, expand=True)
        k = 384 / (384 * 2 ** 0.5)
        t = t.resize((int(t.width * k), int(t.height * k * 64 / 96)), Image.LANCZOS)
        _ground["g"] = t.crop((t.width // 2 - 700, t.height // 2 - 200, t.width // 2 + 700, t.height // 2 + 200))
    g = _ground["g"]
    im = g.crop((60, 60, 60 + w // Z + 1, 60 + h // Z + 1)).resize((w, h), Image.BICUBIC)
    return ImageEnhance.Color(ImageEnhance.Brightness(im).enhance(dark)).enhance(0.8)


def put(im, a, cx, feet, glow=None):
    """A figure of the game's own resolution (88 px to a man), Z to the pixel."""
    w = a.width * Z
    a = a.resize((w, a.height * Z), Image.BICUBIC)
    x, y = cx - w // 2, feet - int(a.height * 0.8)
    s = a.split()[3].point(lambda v: int(v * 0.6)).resize((w, a.height // 2)).transform((w, a.height // 2), Image.AFFINE, (1, 0.9, -0.9 * a.height * 0.4, 0, 1, 0))
    im.paste((8, 7, 6), (x, y + int(a.height * 0.8) - int(a.height * 0.4)), s.filter(ImageFilter.GaussianBlur(4)))
    im.paste(a, (x, y), a)
    if glow:
        g = glow.resize(a.size, Image.BILINEAR)
        full = Image.new("RGB", im.size)
        full.paste(g.convert("RGB"), (x, y), g)
        for r, q in ((3, 0.8), (12, 0.9), (36, 0.7)):
            im = ImageChops.screen(im, ImageEnhance.Brightness(full.filter(ImageFilter.GaussianBlur(r))).enhance(q * 1.4))
    return im


def small(names, w=440, h=400):
    im = ground(w, h)
    names = [names] if isinstance(names, str) else names
    for i, n in enumerate(names):
        p = os.path.join(OUT, n + "_game.png")
        if os.path.exists(p):
            g = p[:-4] + "_glow.png"
            sh = lambda q: Image.open(q).convert("RGBA").resize((200, 200), Image.LANCZOS)
            im = put(im, sh(p), int(w * (i + 0.5) / len(names)), h - 78 if h > 340 else h - 34, sh(g) if os.path.exists(g) else None)
    return im


def today(body="hero_sellsword_m_leather", weapon="hero_w_m_sabre", w=300, h=390):
    """The hero as the game draws him now, from sprites/."""
    d = json.loads(re.search(r"const SPRITES := (\{.*\})", open(os.path.join(HERE, "..", "data", "sprites.gd")).read()).group(1))
    a = Image.new("RGBA", (200, 200))
    for s in (body, weapon):
        fw, fh, _, _, ox, oy = d[s]["Idle_180"][:6]
        f = Image.open(os.path.join(HERE, "..", "sprites", s, "Idle_180.png")).convert("RGBA").crop((0, 0, fw, fh))
        a.alpha_composite(f, (100 + ox, 160 + oy))
    return put(ground(w, h), a, w // 2, h - 60)


def contact(names, path, cols=5, w=440, h=640, sm=False):
    rows = (len(names) + cols - 1) // cols
    H = h + (230 if sm else 0)
    o = Image.new("RGB", (cols * w, rows * H), PAPER)
    for i, n in enumerate(names):
        o.paste(big(n, w, h), (i % cols * w, i // cols * H))
        if sm:
            o.paste(small(n, w), (i % cols * w, i // cols * H + h))
    o.save(path)
    return o


def wrap(d, text, f, w):
    out, line = [], ""
    for t in text.split():
        if d.textlength((line + " " + t).strip(), font=f) > w:
            out.append(line)
            line = t
        else:
            line = (line + " " + t).strip()
    return out + [line]


def tag(d, x, y, text, fill, ink=(20, 18, 16)):
    f = font(30)
    w = d.textlength(text, font=f)
    d.rounded_rectangle([x - w - 26, y, x, y + 44], 8, fill=fill)
    d.text((x - w - 13, y + 1), text, font=f, fill=ink)


def header(d, o, W, title, ask, notes, now=False):
    d.text((40, 22), title, font=font(84, True), fill=GOLD)
    y = 124
    for text, ink in [(ask, INK)] + [(n, DIM) for n in notes if n]:
        for l in wrap(d, text, font(41), W - (420 if now else 80)):
            d.text((42, y), l, font=font(41), fill=ink)
            y += 50
        y += 6
    if now:
        o.paste(today(), (W - 340, 20))
        d.rectangle([W - 340, 20, W - 40, 410], outline=DIM, width=2)
        d.text((W - 328, 24), "Today, in the game", font=font(30), fill=INK)
    return max(y + 14, 430 if now else 0)


def ladder(path, title, ask, steps, games, now=0, pick=(), note=None):
    """steps: (figure, or one a class, name, what it means)."""
    cw, W, sh = 440, 440 * 5, 400
    per = [s[0] if isinstance(s[0], (list, tuple)) else [s[0]] for s in steps]
    bh = 640 if len(per[0]) == 1 else 590
    f1, f2 = font(54, True), font(37)
    o = Image.new("RGB", (W, 6000), PAPER)
    d = ImageDraw.Draw(o)
    y = header(d, o, W, title, ask, [games, note], True)
    for i, (figs, name, what) in enumerate(steps):          # names on top, so they stay in sight of a tall sheet's first row
        x = i * cw
        d.text((x + 16, y), "%d  %s" % (i + 1, name), font=f1, fill=GOLD if i + 1 in pick else INK)
        for k, l in enumerate(wrap(d, what, f2, cw - 30)):
            d.text((x + 16, y + 66 + k * 44), l, font=f2, fill=DIM)
    y += 66 + 44 * max(len(wrap(d, s[2], f2, cw - 30)) for s in steps) + 18
    for i, (figs, name, what) in enumerate(steps):
        x, yy = i * cw, y
        for n in per[i]:
            g = big(n)
            o.paste(g if bh == 640 else g.crop((0, 40, 440, 630)), (x, yy))
            o.paste(small(n, cw, sh), (x, yy + bh))
            yy += bh + sh + 10
        ty = y + 14
        for on, text, col in ((i + 1 == now, "today", (150, 170, 180)), (i + 1 in pick, "my pick", GOLD)):
            if on:
                tag(d, x + cw - 14, ty, text, col)
                ty += 52
        if i:
            d.line([x, y, x, yy], fill=PAPER, width=5)
    o.crop((0, 0, W, yy)).save(path, quality=86)
    return path


def people(path, title, ask, steps, games, now, pick, note):
    bw, lab, sw = 330, 430, 610
    W = lab + 4 * bw + sw
    o = Image.new("RGB", (W, 4000), PAPER)
    d = ImageDraw.Draw(o)
    y = header(d, o, W, title, ask, [games, note]) + 10
    for i, (key, name, what) in enumerate(steps):
        for j in range(4):
            b = backdrop(bw, bw)
            p = os.path.join(OUT, "%s_%d_bust.png" % (key, j))
            if key == "you5":        # a build is the whole figure
                a = Image.open(p.replace("_bust", "")).convert("RGBA").crop((0, 110, 440, 625))
                a = a.resize((int(440 * bw / 515), bw), Image.LANCZOS)
                b.paste(a, ((bw - a.width) // 2, 0), a)
            elif os.path.exists(p):
                a = Image.open(p).convert("RGBA").resize((bw, bw), Image.LANCZOS)
                b.paste(a, (0, 0), a)
            o.paste(b, (lab + j * bw, y))
        o.paste(small(["%s_%d" % (key, j) for j in range(4)], sw, bw), (lab + 4 * bw, y))
        d.text((24, y + 6), str(i + 1), font=font(72, True), fill=GOLD)
        ty = y + 14
        for on, text, col in ((i + 1 == now, "today", (150, 170, 180)), (i + 1 in pick, "my pick", GOLD)):
            if on:
                tag(d, lab - 16, ty, text, col)
                ty += 52
        d.text((24, y + 100), name, font=font(50, True), fill=INK)
        for k, l in enumerate(wrap(d, what, font(36), lab - 44)):
            d.text((24, y + 166 + k * 44), l, font=font(36), fill=DIM)
        y += bw + 8
    o.crop((0, 0, W, y)).save(path, quality=86)
    return path


SEL = ["way%d_sellsword" % i for i in range(1, 6)]
CLS = ("sellsword", "ashcaller", "saltbinder")


def all_sheets(only=None):
    M = lambda n: os.path.join(MOCK, "gear_%s.jpg" % n)
    todo = {
        "0_ways": lambda: ladder(M("0_ways"), "Five whole ways", "Every choice on the other seven sheets, turned up together. Sellsword, Ashcaller and Saltbinder at each strength.", [
            ([("way1_" + c) for c in CLS], "Working folk", "Clothes, not costumes. A stick and an old blade."),
            ([("way2_" + c) for c in CLS], "Old guard", "Mir's way: a body, a weapon, and the cut tells you the class."),
            ([("way3_" + c) for c in CLS], "The middle", "Head, shoulders and cloak join in. One small light each."),
            ([("way4_" + c) for c in CLS], "Raid heroes", "Warcraft's way: big shoulders, crests, burning weapons."),
            ([("way5_" + c) for c in CLS], "Mythic", "Late Mir and mobile games: wings, gold, light over everything.")],
            "Pick a column for a new hero, and another for the best gear in the game: the distance between them is what a player climbs.", now=1, pick=(3,)),
        "1_shape": lambda: ladder(M("1_shape"), "1. Shape", "How far may gear leave the body? This is what you see first at the game's size.", [
            (SEL[0], "Clothes", "Nothing stands off the body."), (SEL[1], "Close", "Leather and padding. The body's own outline."), (SEL[2], "Built up", "Plates, a helm, a short cloak. Real armour."),
            ("shape4", "Broad", "Wide shoulders, a crest, a full cloak."), ("shape5", "Huge", "Shoulders wider than a door, horns, a slab of a sword.")],
            "Roughly: Mir 2 sits at 2, Diablo II at 3, World of Warcraft at 4 to 5.", now=1, pick=(3, 4)),
        "2_finish": lambda: ladder(M("2_finish"), "2. Finish", "The same armour from five smiths: how rich may it get?", [
            ("finish1", "Black iron", "Rust, no edging. Found in a ditch."), ("finish2", "Steel", "Clean plates, plain edges."), ("finish3", "Bronze edges", "A warm line round every plate."),
            ("finish4", "Gold scrolls", "Scrollwork let into dark plate, one gem."), ("finish5", "All gold", "Gold on gold, gems, chains.")],
            "The game's panels are already dark stone with gold scrolls, so 4 would match them.", now=1, pick=(3, 4)),
        "3_colour": lambda: ladder(M("3_colour"), "3. Colour", "One outfit from five dye vats: how strong may colour get?", [
            ("colour1", "Undyed", "Linen, wool, leather."), ("colour2", "Faded", "Old dye, washed out."), ("colour3", "One dye", "Strong: deep red on dark cloth."),
            ("colour4", "Two dyes", "Teal and ochre, gold hems."), ("colour5", "Bright", "New, clean, seen across the map.")],
            "STYLE.md holds the world to faded colour, so 5 breaks our own rule. Dyeing is cheap: it can be a tint, with no new renders.", now=2, pick=(3,)),
        "4_light": lambda: ladder(M("4_light"), "4. Light", "How much may gear glow?", [
            ("light1", "None", "Iron is iron."), ("light2", "One rune", "A thin line of light in the blade."), ("light3", "Burning blade", "Only the weapon burns."),
            ("light4", "Lit armour", "The seams glow, sparks rise."), ("light5", "Wings", "Wings of fire and a burning ring.")],
            "Mir 2 added glowing weapons, then wings. Spells must stay brighter than gear, or fights turn to soup.", now=1, pick=(2, 3)),
        "5_pieces": lambda: ladder(M("5_pieces"), "5. Pieces", "How many things you wear should show on the hero? Each new piece here comes from another set, to test the mix.", [
            ("pieces1", "Two", "Body and weapon, as Mir and today."), ("pieces2", "Three", "And the head."), ("pieces3", "Five", "And shoulders and cloak."),
            ("pieces4", "Eight", "And hands, feet and waist."), ("pieces5", "Twelve", "And off hand, neck, tabard, charms.")],
            "Look at the small figures: from 3 to 4 little changes at the game's size. Gloves, boots and belts could still give stats without being drawn.", now=1, pick=(3,)),
        "6_classes": lambda: ladder(M("6_classes"), "6. Classes", "How different should the three classes look in gear of the same worth?", [
            ([("class1_" + c) for c in CLS], "Same coat", "One armour fits all."), ([("class2_" + c) for c in CLS], "Own dye", "One cut, each class its colour."),
            ([("way2_" + c) for c in CLS], "Own cut", "Plate or leather, hooded robe, wrapped robe."), ([("way3_" + c) for c in CLS], "Own trade", "And each its own metal, headgear and charms."),
            ([("way5_" + c) for c in CLS], "Own legend", "No mistaking them at any distance.")],
            "Own cut means armour is made three times over, once a class. A cloak or a ring can still be shared.", now=2, pick=(4,)),
        "7_you": lambda: people(M("7_you"), "7. You", "Before any gear: how much of the hero is yours to choose? Right: the same four as the game draws them.", [
            ("you1", "Man or woman", "Mir, and today."), ("you2", "And hair", "Style and colour."), ("you3", "And skin, beard", "And a mark: a scar, salt or ash paint."),
            ("you4", "And face and age", "A set of faces to pick from."), ("you5", "And build", "Tall, slight, broad, heavy.")],
            "Hair, skin and beards show in the game. Faces do not: at this size they only live on the start screen and in a portrait.", 1, (3,),
            "Build shows well, but every armour must then be rendered again for every build."),
    }
    for k, fn in todo.items():
        if not only or any(k.startswith(x) or k[2:].startswith(x) for x in only):
            print(fn())
