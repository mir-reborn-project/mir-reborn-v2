"""The target panel of a card that makes hero weapons (T198): each weapon side on, large, and in his fist at the game's size.

  python3 tools/weapon_panel.py render <raw dir> <weapon[=name]> ...     the pictures of each weapon of render_chars.WEAPONS (~20 s each)
  python3 tools/weapon_panel.py sheet <raw dir> <out.jpg> [1|2]          the first panel or the second, from those pictures (SHEETS)

Side on: the game's own camera and sun, the blade across the screen, its cutting edge down, PPM pixels a metre. In the fist: the bare
Sellsword's stand, 2x and `shrink`ed as his sheets are, all eight ways (`<name>_<dir>.png`), and the weapon alone as his body cuts it
(`<name>_<dir>_w.png`: its outline). DIRS=135,45 renders only those; HERO=f the woman; SIDE=0 leaves the large one out.
"""
import math
import os
import sys
from types import SimpleNamespace

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
PPM, LONG, TALL = 1000, 1.3, 0.8        # px a metre, and the large picture's size in metres
GRIP = 0.24                             # the fist's middle from its left edge


def side(R, kind, out):
    import bpy
    from mathutils import Matrix, Vector
    bpy.ops.wm.read_factory_settings(use_empty=True)
    R.ZOOM[0] = 1.0
    sc = R.setup_render(int(LONG * PPM), 0)
    sc.render.resolution_y = int(TALL * PPM)
    up = Vector((0, math.sin(R.ELEV), math.cos(R.ELEV)))
    cam = sc.camera
    cam.data.shift_y, cam.data.ortho_scale = 0, LONG
    cam.location = cam.location + Vector((LONG / 2 - GRIP, 0, 0))
    z, y = Vector((1, 0, 0)), -up       # the blade to the right, its edge down
    m = Matrix((y.cross(z), y, z)).transposed()
    hand = SimpleNamespace(head_local=-y * 0.08, tail_local=y * 0.02, matrix_local=m.to_4x4())       # gear_weapon's fist, with no arm
    rig = SimpleNamespace(data=SimpleNamespace(bones={"DEF-hand.R": hand}), matrix_world=Matrix.Identity(4))
    keep, R.attach = R.attach, lambda *a: None
    try:
        R.gear_weapon(rig, kind)
    finally:
        R.attach = keep
    sc.cycles.samples = int(os.environ.get("SAMPLES", 48))
    sc.render.filepath = out
    bpy.ops.render.render(write_still=True)


def fist(R, kinds, raw, dirs, g):
    """Every weapon of `kinds` [(weapon, name)] in the stand of one hero, loaded once."""
    import bpy
    from PIL import Image
    R.ZOOM[0] = 1.0
    rig, man, src = R.setup_ue(R.CHARS["hero_sellsword_%s_bare" % g])
    off = R.facing_offset(rig, "ball_l")
    sc = bpy.context.scene
    sc.render.resolution_percentage = 200
    bare = set(bpy.data.objects)
    tmp = os.path.join(raw, "_%d.png" % os.getpid())
    for kind, name in kinds:
        rig.rotation_euler = (0, 0, 0)
        for b in rig.pose.bones:
            b.matrix_basis.identity()
        bpy.context.view_layer.update()
        R.gear_weapon(rig, kind)
        R.set_action(src, "Idle_Loop")
        for d in dirs:
            rig.rotation_euler = (0, 0, off - math.radians(d))
            sc.frame_set(0)
            R.pin_root(src)
            R.retarget(src, rig)
            for cut, tail in ((False, ""), (True, "_w")):
                for o in man:
                    o.is_holdout = cut
                R.render_frame(rig, tmp)
                R.shrink(Image.open(tmp), 2).save(os.path.join(raw, "%s%s_%03d%s.png" % (name, "" if g == "m" else "_f", d, tail)))
        for o in [o for o in bpy.data.objects if o not in bare]:
            bpy.data.objects.remove(o)
    os.remove(tmp)


# ------------------------------------------------------------------ the sheet

TITLE = "New weapons, and two swords turned"
PAIRS = [("sabre_now", "sabre2", "Ashwood Sabre"), ("fang_now", "fang2", "Den Mother's Fang")]
NEW = [("hatchet", "Wrecker's Hatchet", "everyday: Odric, ordinary monsters"), ("cutlass", "Tidewarden's Cutlass", "from the Hollow Deep"),
       ("bell", "The Hollow Bell", "from Vael, the last boss")]
# the second panel: each class's own and the rare find (tools/class_weapons.py)
OWN = [("charred_rod", "Charred Rod", "Ashcaller, the Warrens"), ("marsh_hook", "Marsh Hook", "Saltbinder, the Warrens"),
       ("barrow", "Barrow Blade", "Sellsword, the Hollow Deep"), ("candle", "Crypt Candle", "Ashcaller, the Hollow Deep"),
       ("tidebone", "Tidebone Sceptre", "Saltbinder, the Hollow Deep"), ("keeper", "The Keeper's Light", "any class, the very rare find")]
FIRST = [("sabre2", "Sabre"), ("fang2", "Fang")] + [(n, t.split()[-1]) for n, t, _ in NEW]
# title, the pairs, the new ones, the strips at the foot: (heading, [(weapon, label)], in colour too)
SHEETS = {"1": (TITLE, PAIRS, NEW, [("By outline alone, at the game's size (twice over)", FIRST, False)]),
          "2": ("Six more, after your photographs", [], OWN,
                [("At the game's size (twice over): outline, then colour", [(n, {"keeper": "Keeper's"}.get(n, t.split()[-1])) for n, t, _ in OWN], True),
                 ("Beside the five you have seen", FIRST, True)])}
FRONT, BEHIND = 135, 45
W, PAD, PAPER, FLOOR = 1400, 20, (104, 104, 107), (40, 42, 42)


def sheet(raw, out, which="1"):
    import numpy as np
    from PIL import Image, ImageDraw, ImageFont
    title_, pairs, new_, strips = SHEETS[which]
    font = lambda n, bold=True: ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf" % ("-Bold" if bold else ""), n)
    F1, F2, F3 = font(44), font(34), font(26, False)
    half = (W - PAD * 3) // 2
    im = Image.new("RGB", (W, 7000), (22, 22, 24))
    dr = ImageDraw.Draw(im)
    flags = Image.open(os.path.join(HERE, "..", "tiles", "hollow", "flags.png")).convert("RGB").resize((150, 150), Image.LANCZOS)
    dark = np.asarray(flags).astype(float)
    dark = Image.fromarray((dark * (40 / dark.mean())).clip(0, 255).astype("uint8"))

    def large(name, x, y, w, scale, h, foe=""):
        """Side on, `scale` px a metre, with a hand's length under it."""
        p = Image.open(os.path.join(raw, name + "_side.png"))
        x0, y0, x1, y1 = p.getbbox()
        p = p.crop((x0, y0, x1, y1))
        scale = min(scale, (w - 30) * PPM / (x1 - x0))
        p = p.convert("RGBa").resize((round((x1 - x0) * scale / PPM), round((y1 - y0) * scale / PPM)), Image.LANCZOS).convert("RGBA")
        card = Image.new("RGBA", (w, h), PAPER + (255,))
        card.alpha_composite(p, ((w - p.size[0]) // 2, max(8, (h - 40 - p.size[1]) // 2)))
        d, n = ImageDraw.Draw(card), round(0.19 * scale)
        d.line((14, h - 18, 14 + n, h - 18), fill=(235, 225, 200), width=4)
        d.text((24 + n, h - 36), "a hand's length", font=F3, fill=(235, 225, 200))
        if foe:
            d.text((w - 12 - d.textlength(foe, font=F3), h - 36), foe, font=F3, fill=(235, 225, 200))
        im.paste(card.convert("RGB"), (x, y))

    def stand(name, d, x, y, w, k, label, box=(26, 10, 122, 122)):
        """In his fist, the game's pixels `k` times over."""
        p = Image.open(os.path.join(raw, "%s_%03d.png" % (name, d)))
        c = dark.crop((0, 0, box[2] - box[0], box[3] - box[1])).convert("RGBA")
        c.alpha_composite(p.crop(box))
        c = c.resize((c.size[0] * k, c.size[1] * k), Image.NEAREST).convert("RGB")
        c = c.crop(((c.size[0] - w) // 2, 0, (c.size[0] - w) // 2 + w, c.size[1]))
        im.paste(c, (x, y))
        dr.text((x + 10, y + 6), label, font=F3, fill=(235, 225, 200))
        return c.size[1]

    y = 18
    dr.text((PAD, y), title_, font=F1, fill=(245, 235, 205))
    y += 74
    for now, new, title in pairs:
        dr.text((PAD, y), title, font=F2, fill=(245, 235, 205))
        y += 50
        for i, (name, word) in enumerate(((now, "Now"), (new, "Turned"))):
            x = PAD + i * (half + PAD)
            large(name, x, y, half, 570, 300, "lower side to the foe")
            dr.text((x + 12, y + 8), word, font=F2, fill=(255, 255, 255))
            w = (half - 8) // 2
            h = stand(name, FRONT, x, y + 308, w, 4, "from the front")
            stand(name, BEHIND, x + w + 8, y + 308, w, 4, "from behind")
        y += 308 + h + 26
    for name, title, where in new_:
        dr.text((PAD, y), title, font=F2, fill=(245, 235, 205))
        dr.text((PAD + dr.textlength(title, font=F2) + 18, y + 8), where, font=F3, fill=(190, 182, 160))
        y += 50
        w = (half - 8) // 2
        h = stand(name, FRONT, PAD * 2 + half, y, w, 4, "from the front")
        stand(name, BEHIND, PAD * 2 + half + w + 8, y, w, 4, "from behind")
        large(name, PAD, y, half, 780, h)
        y += h + 26
    for head, names, colour in strips:
        dr.text((PAD, y), head, font=F2, fill=(245, 235, 205))
        y += 50
        w, tall = (W - PAD * 2) // len(names), 390 if colour else 250
        strip = Image.new("RGB", (W - PAD * 2, tall), (10, 10, 12))
        if colour:
            for x in range(0, strip.size[0], 150):
                strip.paste(dark, (x, 190))
        for i, (n, t) in enumerate(names):
            for j, d in enumerate((FRONT, BEHIND)):
                p = Image.open(os.path.join(raw, "%s_%03d_w.png" % (n, d)))
                a = p.getchannel("A").point(lambda v: 0 if v < 110 else v)      # not the hairline his collar leaves
                b = a.getbbox()
                big = lambda q: q.crop(b).resize(((b[2] - b[0]) * 2, (b[3] - b[1]) * 2), Image.NEAREST)
                x, a = i * w + w * (2 * j + 1) // 4, big(a)
                strip.paste((225, 220, 205), (x - a.size[0] // 2, (95 if colour else 105) - a.size[1] // 2), a)
                if colour:
                    p = big(p)
                    strip.paste(p.convert("RGB"), (x - p.size[0] // 2, 265 - p.size[1] // 2), p)
            ImageDraw.Draw(strip).text((i * w + w // 2 - dr.textlength(t, font=F3) // 2, tall - 42), t, font=F3, fill=(190, 182, 160))
        im.paste(strip, (PAD, y))
        y += tall + PAD
    im.crop((0, 0, W, y)).save(out, quality=90)


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "render":
        import bpy  # noqa: F401  first: it brings mathutils
        import render_chars as R
        os.makedirs(a[1], exist_ok=True)
        kinds = [tuple((k + "=" + k).split("=")[:2]) for k in a[2:]]
        if os.environ.get("SIDE", "1") != "0":
            for kind, name in kinds:
                side(R, kind, os.path.join(a[1], name + "_side.png"))
        dirs = [int(v) for v in os.environ["DIRS"].split(",") if v] if "DIRS" in os.environ else R.DIRS
        if dirs:
            R.fetch_ual()
            R.fetch_quaternius()
            fist(R, kinds, a[1], dirs, os.environ.get("HERO", "m"))
    elif a[0] == "sheet":
        sheet(*a[1:4])
