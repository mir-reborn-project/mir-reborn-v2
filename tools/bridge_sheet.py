#!/usr/bin/env python3
"""The bridge concepts' sheet (render_bridges.py --out <dir> --sheet): each picture over its section with the sizes the
land needs, all eight at one scale, and the rules the camera sets for a gorge. Writes tools/mockups/bridges.jpg and
tools/mockups/bridge_<id>.jpg; --review adds the style board's Yes row for the art lead (into <dir>, not committed)."""
import json
import math
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

from render_bridges import BRIDGES, HIDE, PX_Z, ROOT, U

MOCK = os.path.join(ROOT, "tools", "mockups")
BG, CARD, GOLD, INK, DIM, LINE = (22, 21, 19), (32, 30, 27), (214, 178, 104), (232, 224, 206), (164, 155, 138), (120, 110, 92)
W, PAD, GUT = 1960, 40, 32
CW = (W - 2 * PAD - GUT) // 2


def font(size, title=False):
    return ImageFont.truetype(os.path.join(ROOT, "fonts", "MarcellusSC.ttf" if title else "Spectral-Medium.ttf"), size)


def grade(im):
    """The game's look over a raw render: deeper shade, a little more colour, darker toward the corners."""
    a = np.asarray(im.convert("RGB"), np.float32) / 255
    a = np.clip(a, 0, 1)
    a = a * 0.82 + 0.3 * a * a * (3 - 2 * a) - 0.012
    g = a.mean(2, keepdims=True)
    a = g + (a - g) * 1.1
    h, w = a.shape[:2]
    y, x = np.mgrid[0:h, 0:w]
    r = np.hypot((x / w - 0.5) * 1.05, (y / h - 0.5) * 1.05)[..., None]
    a *= 1 - 0.55 * np.clip(r - 0.36, 0, 1) ** 1.3
    out = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))
    return out.filter(ImageFilter.UnsharpMask(1.2, 45, 1))


def tiles(m):
    v = m / U
    return "%g" % round(v, 1)


def arrow(d, p, q, col=GOLD, w=2, head=8):
    d.line([p, q], fill=col, width=w)
    a = math.atan2(q[1] - p[1], q[0] - p[0])
    for e, s in ((p, 0), (q, math.pi)):
        d.polygon([e] + [(e[0] + head * math.cos(a + s + k), e[1] + head * math.sin(a + s + k)) for k in (-0.4, 0.4)], fill=col)


def label(d, xy, text, f, col=INK, anchor="mm", bg=None):
    if bg:
        x0, y0, x1, y1 = d.textbbox(xy, text, font=f, anchor=anchor)
        d.rectangle((x0 - 6, y0 - 3, x1 + 6, y1 + 4), fill=bg)
    d.text(xy, text, font=f, fill=col, anchor=anchor)


def section(out, bid, width=None, ppm=None, dims=True, height=None):
    """The land cut along the bridge, the far side on the left: earth, water, the bridge seen level, a 1.83 m hero."""
    b, j = BRIDGES[bid], json.load(open(os.path.join(out, "side_%s.json" % bid)))
    side = Image.open(os.path.join(out, "side_%s.png" % bid)).convert("RGBA")
    ppm = ppm or min(52.0, width / (2 * j["half"]))
    width = width or int(2 * j["half"] * ppm)
    R, D, bed = b["rim"] * U / 2, b["depth"], b["bed"]
    up, down = max(1.9 * ppm, (j["deck"] - D + 1.83) * ppm) + 52 if dims else 2.7 * ppm, (bed + (1.5 if dims else 0.8)) * ppm
    H = int(up + D * ppm + down)
    if height:                                                                # spare height (its row's taller section): half of it earth
        H, down = height, down + (height - H) * (0.5 if dims else 0)
    oy = H - down
    X, Y = (lambda s: width / 2 + s * ppm), (lambda z: oy - z * ppm)
    im = Image.new("RGB", (width, H), CARD)
    s, z = np.array(j["s"]), np.array(j["z"])
    hs = width / 2 / ppm + 0.1
    ok = np.abs(s) < hs
    prof = [(X(a), Y(c)) for a, c in zip(s[ok], z[ok])]
    d = ImageDraw.Draw(im)
    wm = Image.new("L", im.size, 0)                                          # the water, to its banks
    ImageDraw.Draw(wm).rectangle((X(-R), Y(0), X(R), H), fill=255)
    wat = Image.new("RGB", im.size, (42, 68, 72))
    im.paste(wat, (0, 0), wm)
    em = Image.new("L", im.size, 0)
    ImageDraw.Draw(em).polygon(prof + [(width, H), (0, H)], fill=255)
    ph = Image.open(os.path.join(ROOT, "tiles", "saltmere", "scree.png" if b["wall"] == "cliff" else "soil.png")).convert("RGB")
    ph = ph.resize((int(4.2 * ppm),) * 2, Image.LANCZOS).point(lambda v: int(v * (0.5 if b["wall"] == "cliff" else 0.62)))
    tx = Image.new("RGB", im.size)
    for yy in range(0, H, ph.height):
        for xx in range(0, width, ph.width):
            tx.paste(ph, (xx, yy))
    if dims and b["wall"] == "cliff":                                         # what the near rim hides from the game's camera
        hid = Image.new("L", im.size, 0)
        hd = ImageDraw.Draw(hid)
        q = R - HIDE * D
        poly = [(X(R), Y(D)), (X(q), Y(0)), (X(q - HIDE * bed), Y(-bed)), (X(R), Y(-bed))]
        hd.polygon(poly, fill=255)
        ht = Image.new("L", im.size, 0)
        h2 = ImageDraw.Draw(ht)
        for k in range(-H, width, 13):
            h2.line([(k, H), (k + H, 0)], fill=70, width=1)
        im.paste(Image.new("RGB", im.size, GOLD), (0, 0), Image.fromarray(np.minimum(np.asarray(hid), np.asarray(ht))))
    im.paste(tx, (0, 0), em)
    d = ImageDraw.Draw(im)
    d.line(prof, fill=(112, 104, 88), width=2, joint="curve")
    for sg in (-1, 1):                                                        # turf on both sides
        pts = [(X(a), Y(c) - 1) for a, c in zip(s, z) if abs(a) < hs and sg * a > R and c > D - 0.35]
        if len(pts) > 1:
            d.line(pts, fill=(96, 116, 62), width=max(2, int(ppm * 0.09)))
    k = ppm / j["px"]
    a = np.asarray(side.resize((max(1, int(side.width * k)), max(1, int(side.height * k))), Image.LANCZOS)).astype(np.float32)
    a[..., :3] = np.clip(a[..., :3] * 1.45 + 10, 0, 255)
    sd = Image.fromarray(a.astype(np.uint8))
    im.paste(sd, (round(width / 2 - sd.width / 2), round(Y(j["top"]))), sd)
    hero = hero_card(ppm)
    hs_ = {"packhorse": 0.0, "threearch": 1.2, "viaduct": 0.0, "rope": -1.6}.get(bid, 0.0)
    im.paste(hero, (round(X(hs_) - hero.width / 2), round(Y(deck_z(sd, hs_, ppm, j)) - hero.height)), hero)
    if not dims:
        return im
    d = ImageDraw.Draw(im)
    f, fs = font(23), font(19)
    if b["wall"] == "cliff":
        dash(d, (X(R), Y(D)), (X(R - HIDE * D), Y(0)), GOLD)
    y0 = 24                                                                   # rim to rim, along the top
    for sg in (-1, 1):
        d.line([(X(sg * R), y0 - 8), (X(sg * R), Y(D) - 4)], fill=LINE, width=1)
    arrow(d, (X(-R), y0), (X(R), y0))
    label(d, (X(0), y0), "%g tiles rim to rim (%.1f m)" % (b["rim"], b["rim"] * U), f, INK, bg=CARD)
    wl, wr = (b["off"] - b["water"] / 2) * U, (b["off"] + b["water"] / 2) * U
    yb = H - 30
    for x in (wl, wr):
        d.line([(X(x), Y(0)), (X(x), yb + 8)], fill=(214, 206, 186), width=1)
    arrow(d, (X(wl), yb), (X(wr), yb))
    t = "water %g tiles" % b["water"]
    if d.textlength(t, font=f) + 40 < (wr - wl) * ppm:
        label(d, (X((wl + wr) / 2), yb), t, f, INK, bg=(30, 27, 23))
    else:
        label(d, (X(wr) + 12, yb), t, f, INK, "lm", bg=(30, 27, 23))
    xd = X(-R) - 1.35 * ppm if b["wall"] == "bank" else X(-R) - 1.5 * ppm      # the drop, on the far side
    d.line([(xd - 8, Y(D)), (xd + 8, Y(D))], fill=GOLD, width=2)
    d.line([(xd, Y(0)), (X(wl), Y(0))], fill=(150, 176, 178), width=1)
    arrow(d, (xd, Y(D)), (xd, Y(0)), head=8 if D * ppm > 30 else 5)
    label(d, (xd - 12, (Y(D) + Y(0)) / 2), "%g m" % D, f, INK, "rm", bg=(30, 27, 23))
    if b["wall"] == "cliff":
        label(d, (X(R) + 14, Y(D * 0.17)), "hidden behind", fs, GOLD, "lm", bg=(30, 27, 23))
        label(d, (X(R) + 14, Y(D * 0.17) + 25), "the near rim", fs, GOLD, "lm", bg=(30, 27, 23))
    label(d, (12, H - 18), "far side", fs, DIM, "ls")
    label(d, (width - 12, H - 18), "near side", fs, DIM, "rs")
    return im


def dash(d, p, q, col, n=9):
    L = math.hypot(q[0] - p[0], q[1] - p[1])
    k = max(1, int(L / (2 * n)))
    for i in range(k):
        a, b = i / k, (i + 0.55) / k
        d.line([(p[0] + (q[0] - p[0]) * a, p[1] + (q[1] - p[1]) * a), (p[0] + (q[0] - p[0]) * b, p[1] + (q[1] - p[1]) * b)], fill=col, width=2)


def hero_card(ppm):
    """The hero standing, 1.83 m tall, seen from the game's camera (a size mark, not a level view)."""
    from render_bridges import sprite_data
    sp = sprite_data()[0]["hero_sellsword_m_leather"]["Idle_135"]
    im = Image.open(os.path.join(ROOT, "sprites", "hero_sellsword_m_leather", "Idle_135.png")).convert("RGBA")
    up = im.width / (min(sp[2], sp[3]) * sp[0])
    im = im.crop((0, 0, round(sp[0] * up), round(sp[1] * up)))
    im = im.crop(im.getbbox())
    h = 1.83 * ppm
    im = im.resize((max(1, round(im.width * h / im.height)), round(h)), Image.LANCZOS)
    a = np.asarray(im).astype(np.float32)
    a[..., :3] = np.clip(a[..., :3] * 1.6 + 14, 0, 255)
    return Image.fromarray(a.astype(np.uint8))


def deck_z(sd, s, ppm, j):
    """The deck's height at s, off the side view: the lowest of what stands over it is a rail, so take render_bridges' own."""
    return j["deck"]


def wrap(d, text, f, width):
    out, line = [], ""
    for w in text.split():
        if d.textlength(line + " " + w, font=f) > width and line:
            out.append(line)
            line = w
        else:
            line = (line + " " + w).strip()
    return out + [line]


NOTES = {                                    # what it is; what the map holds at that spot today (`render_bridges.py --sites`)
    "clapper": ("Unhewn slabs, one whole and the rest split, on stacked piers. No rail.", "1 tile of water, banks 0.2 m"),
    "logs": ("Three trees in their bark, a deck of split logs, pole rails.", "2.5 tiles of water, banks level with it"),
    "packhorse": ("One humped arch, low parapets: the crown stands 1.3 m over the banks.", "4 tiles of water, banks 0.2 m"),
    "trestle": ("A cart-wide timber road on five rows of piles.", "6 tiles of water, banks level with it"),
    "threearch": ("Cart-wide stone on two piers with pointed noses to the stream.", "6 tiles of water, banks 0.6 m at most"),
    "mended": ("The crown fell into the stream; logs and rope carry the way over.", "2 tiles of water, banks under 1 m"),
    "rope": ("Planks on rope between two pairs of posts, sagging 1.2 m.", "2 tiles of water, 5 to 10 m of rise 12 tiles back; turn the bridge to cross"),
    "viaduct": ("Two arches on one tall pier, wide enough for carts.", "3 tiles of water, 2 to 3 m of rise at the rims"),
}


def sheet(out, review=False):
    d0 = ImageDraw.Draw(Image.new("RGB", (8, 8)))
    ids = list(BRIDGES)
    ft, fh, fb, fs = font(64, True), font(38, True), font(25), font(22)
    cards = []
    for r in range(0, len(ids), 2):
        pair = ids[r:r + 2]
        asp = np.mean([BRIDGES[i]["size"][0] / BRIDGES[i]["size"][1] for i in pair])
        ph = int(CW / asp)
        secs = [section(out, i, CW) for i in pair]
        sh = max(s.height for s in secs)
        secs = [section(out, i, CW, height=sh) for i in pair]
        row = []
        for i, sec in zip(pair, secs):
            b = BRIDGES[i]
            c = Image.new("RGB", (CW, 66 + ph + sh + 128), CARD)
            d = ImageDraw.Draw(c)
            d.text((18, 10), b["name"], font=fh, fill=GOLD)
            d.text((CW - 18, 20), "%s  ·  deck %d tiles wide" % (b["kind"], b["deck"]), font=fb, fill=INK, anchor="ra")
            pic = grade(Image.open(os.path.join(out, "raw_%s.png" % i)))
            if not review:
                pic.save(os.path.join(MOCK, "bridge_%s.jpg" % i), quality=90)
            k = max(CW / pic.width, ph / pic.height)
            pic = pic.resize((math.ceil(pic.width * k), math.ceil(pic.height * k)), Image.LANCZOS)
            x, y = (pic.width - CW) // 2, (pic.height - ph) // 2
            c.paste(pic.crop((x, y, x + CW, y + ph)), (0, 66))
            c.paste(sec, (0, 66 + ph))
            y = 66 + ph + sh + 12
            d.text((18, y), NOTES[i][0], font=fb, fill=INK)
            d.text((18, y + 36), "Could stand at %s." % b["at"], font=fs, fill=DIM)
            d.text((18, y + 66), "The map there today: %s." % NOTES[i][1], font=fs, fill=DIM)
            row.append(c)
        cards.append(row)
    ppm = (W - 2 * PAD - 7 * 12) / sum(BRIDGES[i]["rim"] * U + 3 * U for i in ids)
    mini = [section(out, i, int((BRIDGES[i]["rim"] + 3) * U * ppm), ppm, False, int(17.0 * ppm)) for i in ids]
    rules = [
        ("Depth hides water.", "The camera looks over the near rim: every metre of depth hides 0.75 tile of floor behind it. A 5.5 m ravine hides 4 tiles, "
         "a 9 m gorge 7, a 12 m gorge 9. So a gorge must be wider than that, with its river under the far wall."),
        ("Both rims level.", "The two ends stand at one height, flat for 3 tiles back from each rim and 1 tile wider than the deck on both sides."),
        ("Straight banks at the bridge.", "Rim and water run straight across for the deck's width plus 1 tile each side; they can wander again 3 tiles away."),
        ("The near wall is a piece, not a slope.", "The ground's own heights may not climb toward the camera by more than 0.6 m a tile, so a gorge's near side "
         "needs its own edge piece. The far wall can be the rock kit's faces."),
        ("12 m is about the limit.", "A phone shows 720 px of the game from top to bottom, and a metre of drop takes 48. A 9 m gorge fills 60% of the screen, "
         "a 12 m gorge 80%. Much deeper and the river is off the screen while you stand on the bridge."),
    ]
    rh = sum(38 + 31 * len(wrap(d0, t, fb, W - 2 * PAD - 60)) + 12 for _, t in rules) + 84
    H = 196 + mini[0].height + 52 + sum(r[0].height + GUT for r in cards) + rh + PAD
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)
    d.text((PAD, 26), "Bridges: eight crossings to cut the land for", font=ft, fill=GOLD)
    d.text((PAD, 108), "Concepts, not game art. Real size, the game's camera and sun, our own stone, timber, rock and ground. A tile is 1.05 m.", font=fb, fill=INK)
    d.text((PAD, 150), "All eight at one scale: tiles from rim to rim, metres down to the water", font=fb, fill=DIM)
    x = PAD
    for i, m in zip(ids, mini):
        im.paste(m, (x, 190))
        d.text((x + m.width / 2, 190 + m.height + 8), "%g tiles, %g m" % (BRIDGES[i]["rim"], BRIDGES[i]["depth"]), font=fs, fill=INK, anchor="ma")
        x += m.width + 12
    y = 190 + mini[0].height + 58
    for row in cards:
        for k, c in enumerate(row):
            im.paste(c, (PAD + k * (CW + GUT), y))
        y += row[0].height + GUT
    d.rectangle((PAD, y, W - PAD, y + rh), fill=CARD)
    d.text((PAD + 24, y + 14), "What the land needs", font=fh, fill=GOLD)
    y += 74
    for h, t in rules:
        d.text((PAD + 24, y), h, font=font(27), fill=GOLD)
        y += 38
        for ln in wrap(d, t, fb, W - 2 * PAD - 60):
            d.text((PAD + 24, y), ln, font=fb, fill=INK)
            y += 31
        y += 12
    if review:                                                                 # the art lead's copy: the board's Yes row above it
        yes = Image.open(os.path.join(MOCK, "style_board.png")).convert("RGB").crop((0, 112, 1880, 460))
        full = Image.new("RGB", (W, H + yes.height + 20), BG)
        full.paste(yes, (PAD, 10))
        full.paste(im, (0, yes.height + 20))
        full.save(os.path.join(out, "review.png"))
        print("wrote", os.path.join(out, "review.png"), full.size)
        return
    im.save(os.path.join(MOCK, "bridges.jpg"), quality=90)
    print("wrote", os.path.join(MOCK, "bridges.jpg"), im.size)
