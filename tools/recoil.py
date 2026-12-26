"""The hero's recoil (T195): his `Hit` clip, keyed by hand for tools/render_chars.py, whose heroes' and weapons' `"Hit"` is
`("recoil", 1)`. The library's Hit_Chest leaned his chest back a little over planted feet: at 88 px nobody saw it.

A bite or a claw from in front, on the shoulder he leads with (the left): he is thrown back from the hips and catches
himself on the leg behind him, the free arm flung out, the sword falling open and dragged after; then hips, chest, blade
come home to his stand. 0.4 s with the hold (main.gd's HIT_FPS, BLOW_HOLD): the first frame is the one held, so it has
most of the throw. The channels are flinch.py's (degrees and metres off his stand, by frame), on swing.py's legs.

    python3 tools/recoil.py <out.png> [dirs, "90,180"] [weapon] [m|f] [frames, "0,2,5"]      # a look, twice the game's size
    python3 tools/recoil.py --measure [weapon]                                                # how high the blade's tip and his feet are
"""
import math
import os
import sys

import bpy      # first: it brings mathutils
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import flinch  # noqa: E402
import swing  # noqa: E402

HERO = {
    "frames": 12,
    "twist": {0: 16, 1: 22, 2: 26, 3: 25, 5: 13, 7: 2, 8: -3, 9: -3, 11: 0},
    "bow": {0: -27, 1: -34, 2: -38, 3: -36, 5: -18, 6: -7, 7: 1, 8: 5, 9: 5, 11: 0},
    "lean": {0: 12, 1: 17, 2: 20, 3: 19, 5: 9, 7: 0, 8: -2, 9: -2, 11: 0},
    "h_twist": {0: -14, 1: -8, 2: 0, 4: -4, 7: -3, 9: 0, 11: 0},
    "h_bow": {0: 18, 1: 10, 2: -6, 3: -18, 4: -18, 6: -5, 7: 3, 8: 7, 9: 5, 11: 0},
    "h_lean": {0: -8, 1: 0, 2: 9, 4: 6, 7: -2, 9: 0, 11: 0},
    "l_fore": {0: 30, 1: 34, 2: 26, 4: -4, 6: -16, 8: -8, 10: 0, 11: 0},
    "l_out": {0: 26, 1: 36, 2: 42, 4: 38, 6: 24, 8: 10, 10: 1, 11: 0},
    "l_bend": {0: 26, 1: 20, 2: 18, 4: 26, 6: 24, 8: 12, 10: 2, 11: 0},
    "r_fore": {0: 4, 1: -2, 2: -9, 4: -20, 6: -15, 8: -4, 9: 2, 11: 0},
    "r_out": {0: 14, 1: 24, 2: 32, 4: 30, 6: 16, 8: 4, 9: 1, 11: 0},
    "r_bend": {0: -40, 1: -54, 2: -60, 4: -56, 6: -36, 8: -12, 9: -4, 11: 0},
    "back": {0: 0.15, 1: 0.23, 2: 0.29, 3: 0.32, 4: 0.31, 6: 0.20, 7: 0.11, 8: 0.04, 9: 0, 11: 0},
    "side": {0: 0.04, 2: 0.05, 5: 0.03, 8: 0, 11: 0},
    "sink": {0: 0, 1: 0.02, 2: 0.06, 3: 0.10, 4: 0.12, 5: 0.10, 7: 0.03, 8: 0.01, 9: 0.02, 11: 0},
    "r_step": {0: 0.12, 1: 0.25, 2: 0.36, 3: 0.40, 5: 0.40, 6: 0.32, 7: 0.18, 8: 0.05, 9: 0, 11: 0},
    "r_heel": {0: 20, 1: 24, 2: 14, 3: 4, 5: 10, 6: 24, 7: 20, 8: 8, 9: 0, 11: 0},
    "r_lift": {0: 0.10, 1: 0.12, 2: 0.06, 3: 0, 5: 0, 6: 0.07, 7: 0.10, 8: 0.04, 9: 0, 11: 0},
}


def facing(d):
    """The clip as facing `d` has it (flinch.facing, too: from behind he bends back less). Facing right his free arm is the far
    one, and swung wide it points up the screen, a wave of the hand: there it is only left behind, toward the foe."""
    side = max(0.0, math.sin(math.radians(d)))
    c = flinch.facing(HERO, d)
    return dict(c, l_out={f: v * (1 - 0.9 * side) for f, v in c["l_out"].items()})


class Recoil:
    """The clip on a hero of render_chars.setup_ue as he faces `d`; `blade`: the weapon's objects, if he holds one."""

    def __init__(self, rig, src, blade, d):
        self.cut = flinch.human(rig, src, facing(d))
        self.poses = self.cut.poses
        self.cut.blade = [(o, o.matrix_basis.copy()) for o in blade or []]      # so that `window` holds it

    def pose(self, i, fresh=False):
        self.cut._set(*self.cut.poses[i])

    def window(self):
        self.cut.window()


# ------------------------------------------------------------------ a look at it

def _stage(weapon, g):
    import render_chars as R
    R.fetch_ual()
    rig, _, src = R.setup_ue(dict(R.CHARS["hero_sellsword_%s_bare" % g], frame=swing.FRAME, feet=swing.FEET))
    before = set(bpy.data.objects)
    if weapon != "none":
        R.gear_weapon(rig, weapon)
    return R, rig, src, [o for o in bpy.data.objects if o not in before], R.facing_offset(rig, "ball_l")


def _turned(R, rig, off, d):
    rig.rotation_euler = (0, 0, off - math.radians(d))
    bpy.context.view_layer.update()


def measure(weapon):
    R, rig, src, blade, off = _stage(weapon, "m")
    for d in (90, 0):
        _turned(R, rig, off, d)
        cut = Recoil(rig, src, blade, d)
        for i in range(len(cut.poses)):
            cut.pose(i)
            low = min((o.matrix_world @ v.co).z for o in blade for v in o.data.vertices)
            foot = lambda n: rig.matrix_world @ rig.pose.bones[n].matrix.translation
            print("facing %3d frame %2d: the blade's lowest %.2f m up; ankles l %.2f r %.2f, r %.2f m from the l" % (
                d, i, low, foot("foot_l").z, foot("foot_r").z, (foot("foot_r") - foot("foot_l")).length))


def draft(out, dirs, weapon, g, only=None):
    from PIL import Image, ImageDraw
    R, rig, src, blade, off = _stage(weapon, g)
    bpy.context.scene.cycles.samples = 6
    bpy.context.scene.render.resolution_percentage = 200
    only = only or list(range(HERO["frames"]))
    x0, y0, W, H = swing.FRAME // 2 - 74, swing.FEET - 112, 158, 132
    im = Image.new("RGB", (W * 2 * len(only), H * 2 * len(dirs)), (92, 86, 76))
    dr = ImageDraw.Draw(im)
    tmp = out + ".frame.png"
    for k, d in enumerate(dirs):
        _turned(R, rig, off, d)
        cut = Recoil(rig, src, blade, d)
        for n, i in enumerate(only):
            cut.pose(i)
            cut.window()
            R.render_frame(rig, tmp)
            c = Image.open(tmp).crop((x0 * 2, y0 * 2, (x0 + W) * 2, (y0 + H) * 2))
            x, y = n * W * 2, k * H * 2
            fx, fy = x + (swing.FRAME // 2 - x0) * 2, y + (swing.FEET - y0) * 2
            dr.ellipse((fx - 28, fy - 13, fx + 28, fy + 13), fill=(70, 64, 56))
            im.paste(c, (x, y), c)
            dr.text((x + 4, y + 3), "%d  frame %d" % (d, i), fill=(255, 255, 255))
    os.remove(tmp)
    im.save(out)


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "--measure":
        measure(a[1] if len(a) > 1 else "sabre")
    else:
        draft(a[0], [int(v) for v in (a[1] if len(a) > 1 else "90,180").split(",")], a[2] if len(a) > 2 else "sabre", a[3] if len(a) > 3 else "m",
              [int(v) for v in a[4].split(",")] if len(a) > 4 else None)
