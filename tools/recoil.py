"""The hero's recoil (T195, drawn again in T199): his `Hit` clip, keyed by hand for tools/render_chars.py, whose heroes' and
weapons' `"Hit"` is `("recoil", 1)`. The library's Hit_Chest leaned his chest back a little over planted feet: at 88 px nobody saw it.

A bite or a claw from in front, on the shoulder he leads with (the left): he is thrown back over that foot, which stays where it
is, and catches himself on the leg behind him, lifted and set down once; then hips, chest and blade come home, a little past his
stand and back. The clip holds the whole throw: main.gd does not push his picture while it plays, or his feet would slide. 0.4 s
with the hold (main.gd's HIT_FPS, BLOW_HOLD): the first frame is the one held, so it has most of it, the second the rest.
The body's channels are flinch.py's (degrees and metres off his stand, by frame), on swing.py's legs; the hands are put
(windup.py's l_f, l_o, l_u, r_...: arm's lengths from the shoulder, forward, out, up; `_on` how much of it), the free one two
frames behind the chest. The fist turns by itself: `yaw` (+ out, to his right) and `tip` (+ up), degrees off the way the blade
points as he stands, so that it swings out and home on one path from every side.

    python3 tools/recoil.py <out.png> [dirs, "90,180"] [weapon] [m|f] [frames, "0,2,5"]      # a look, twice the game's size
    python3 tools/recoil.py --measure [weapon]      # by frame: how far his front foot is off its place, his back foot, the head's way, the wrist, the blade
"""
import math
import os
import sys

import bpy      # first: it brings mathutils
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import flinch  # noqa: E402
import swing  # noqa: E402
import windup  # noqa: E402

# Shoulder first, then the head, the hips last: they are still going back as the chest comes up, sink onto the leg behind (4) and
# push off it, so the way home is not the way out played backwards. The blade's point is left behind, whips up after him, drops and settles.
HERO = {
    "frames": 12,
    "twist": {0: 24, 1: 28, 2: 24, 3: 18, 4: 13, 6: 5, 8: -2, 9: -4, 10: -2, 11: 0},
    "bow": {0: -36, 1: -41, 2: -38, 3: -31, 4: -24, 5: -20, 6: -14, 7: -6, 8: 1, 9: 6, 10: 4, 11: 0},
    "lean": {0: 16, 1: 20, 2: 19, 4: 12, 6: 5, 8: -1, 9: -3, 10: -1, 11: 0},
    "h_twist": {0: -20, 1: -14, 2: 0, 3: 8, 4: 6, 6: 0, 8: -3, 11: 0},
    "h_bow": {0: 26, 1: 16, 2: -4, 3: -18, 4: -20, 5: -12, 6: -2, 7: 6, 8: 11, 9: 9, 10: 4, 11: 0},
    "h_lean": {0: -12, 1: -6, 2: 5, 3: 11, 4: 10, 6: 3, 8: -3, 11: 0},
    "back": {0: 0.22, 1: 0.29, 2: 0.33, 3: 0.35, 4: 0.35, 5: 0.31, 6: 0.24, 7: 0.15, 8: 0.07, 9: 0.01, 10: -0.025, 11: 0},
    "side": {0: 0.04, 2: 0.06, 5: 0.04, 8: 0, 11: 0},
    "sink": {0: 0.07, 1: 0.11, 2: 0.14, 3: 0.16, 4: 0.17, 5: 0.14, 6: 0.09, 7: 0.045, 8: 0.02, 9: 0.03, 10: 0.025, 11: 0},
    "r_step": {0: 0.12, 1: 0.28, 2: 0.36, 6: 0.36, 7: 0.23, 8: 0.07, 9: 0, 11: 0},
    "r_wide": {0: 0.04, 1: 0.09, 2: 0.11, 6: 0.11, 7: 0.07, 8: 0.02, 9: 0, 11: 0},        # and out to his right
    "r_lift": {0: 0.10, 1: 0.16, 2: 0.02, 3: 0, 5: 0, 6: 0.03, 7: 0.15, 8: 0.10, 9: 0, 11: 0},
    "r_heel": {0: 20, 1: 26, 2: 14, 3: 2, 4: 0, 5: 8, 6: 26, 7: 30, 8: 12, 9: 0, 11: 0},
    "l_f": {0: 0.55, 1: 0.52, 2: 0.36, 3: 0.14, 4: -0.06, 5: -0.18, 6: -0.20, 7: -0.10, 8: 0.02, 9: 0.13, 10: 0.13, 11: 0.06},
    "l_o": {0: 0.34, 1: 0.46, 2: 0.58, 3: 0.64, 4: 0.62, 5: 0.54, 6: 0.44, 8: 0.32, 11: 0.26},
    "l_u": {0: -0.52, 1: -0.42, 2: -0.36, 3: -0.34, 4: -0.42, 5: -0.56, 6: -0.68, 8: -0.86, 11: -0.90},
    "l_on": {0: 1, 9: 1, 11: 0},
    "l_out_e": {0: 0.4, 1: 0.7, 2: 0.9, 4: 0.9, 7: 0.3, 9: 0, 11: 0},       # its elbow: as he stands (0) or out and down (1)
    "r_f": {0: 0.16, 1: 0.18, 2: 0.12, 4: 0, 6: -0.08, 7: -0.10, 9: -0.04, 11: -0.075},
    "r_o": {0: 0.28, 1: 0.35, 2: 0.41, 3: 0.42, 5: 0.35, 8: 0.24, 11: 0.22},
    "r_u": {0: -0.80, 2: -0.74, 4: -0.75, 7: -0.83, 11: -0.87},
    "r_on": {0: 1, 9: 1, 11: 0},
    "r_out_e": {0: 0},
    "yaw": {0: 2, 1: 8, 2: 14, 3: 17, 4: 17, 6: 10, 8: 2, 9: -1, 10: -2, 11: 0},
    "tip": {0: -8, 1: 4, 2: 18, 3: 24, 4: 20, 5: 8, 6: -6, 7: -13, 8: -10, 9: -2, 10: 3, 11: 0},
}
# Facing right his free arm is the far one, and its shoulder is up the screen behind his head: swung wide it waves over it. There
# the hand is left before him, toward the foe, where the floor is behind it, and drops from there.
FAR_HAND = {
    "l_f": {0: 0.74, 1: 0.76, 2: 0.68, 3: 0.52, 4: 0.34, 5: 0.16, 6: 0.02, 7: -0.06, 8: -0.02, 9: 0.10, 10: 0.12, 11: 0.06},
    "l_o": {0: 0, 1: 0, 2: 0.04, 4: 0.10, 6: 0.18, 11: 0.26},
    "l_u": {0: -0.26, 1: -0.20, 2: -0.28, 3: -0.46, 4: -0.64, 5: -0.78, 6: -0.86, 8: -0.90, 11: -0.90},
    "l_out_e": {0: 0},
}


def facing(d):
    """The clip as facing `d` has it (flinch.facing, too: from behind he bends back less). Seen from in front or from behind what
    goes forward goes up or down the screen: from behind his free hand comes less far forward and hangs lower, and from in front
    his step is shorter and out to the side, or its foot is hidden behind the knee (from the side that step down the screen hid
    the lift: his foot slid). Facing right a lean to his right is a lean toward the camera, and shortens him: a crouch, not a
    throw (the Swordmaster), so there he leans a little the other way."""
    a = math.radians(d)
    right, away, toward = max(0.0, math.sin(a)), max(0.0, math.cos(a)), max(0.0, -math.cos(a))
    c = flinch.facing(HERO, d)
    less = lambda n, k: {f: c[n][11] + (v - c[n][11]) * (1 - k) for f, v in c[n].items()}       # `k` nearer to how he stands
    c = dict(c, l_f=less("l_f", 0.65 * away), l_u=less("l_u", 0.3 * away), r_step=less("r_step", 0.35 * toward), r_wide=less("r_wide", 1 - toward),
             yaw=less("yaw", 0.5 * right), lean=less("lean", 1.5 * right), h_lean=less("h_lean", 1.5 * right), side=less("side", 1.5 * right))
    return dict(c, **{n: {f: flinch.at(c[n], f) * (1 - right) + flinch.at(far, f) * right for f in range(12)} for n, far in FAR_HAND.items()})


class Recoil:
    """The clip on a hero of render_chars.setup_ue as he faces `d`; `blade`: the weapon's objects, if he holds one."""

    def __init__(self, rig, src, blade, d):
        c = facing(d)
        self.cut = cut = flinch.human(rig, src, c)
        turn = rig.rotation_euler.copy()
        rig.rotation_euler = (0, 0, 0)
        bpy.context.view_layer.update()
        fist = lambda: rig.pose.bones["hand_r"].matrix.to_3x3()
        cut._set(*cut.poses[-1])
        self.fist = fist()                  # as he stands, and which way his elbows point
        at = lambda n: rig.pose.bones[n].matrix.translation
        self.elbow = {s: at("lowerarm_" + s) - (at("upperarm_" + s) + at("hand_" + s)) / 2 for s in "lr"}
        poses = [self._hands(c, i) for i in range(c["frames"])]
        cut.poses = self.poses = poses
        rig.rotation_euler = turn
        bpy.context.view_layer.update()
        cut.blade = [(o, o.matrix_basis.copy()) for o in blade or []]      # so that `window` holds it

    def _hands(self, c, i):
        """Frame i with his hands put and the blade turned."""
        cut, pb, up = self.cut, self.cut.rig.pose.bones, Vector((0, 0, 1))
        cut._set(*cut.poses[i])
        left = up.cross(cut.ahead)
        v = {n: flinch.at(c[n], i) for n in ("r_step", "r_wide", "r_lift", "r_heel", "yaw", "tip")}
        cut._leg("r", (-cut.ahead * v["r_step"] - left * v["r_wide"] + up * v["r_lift"]) / cut.rig.scale.x, v["r_heel"])
        for s in "lr":
            to, on, out = windup.reach(c, i, s, cut.ahead, left)
            windup.arm(cut, s, to, on, self.elbow[s].normalized().lerp(out.normalized(), flinch.at(c[s + "_out_e"], i)))
        point = Matrix.Rotation(math.radians(-v["yaw"]), 3, up) @ Matrix.Rotation(math.radians(-v["tip"]), 3, left)
        cut._spin(pb["hand_r"], point @ self.fist @ pb["hand_r"].matrix.to_3x3().inverted())
        return {b.name: b.matrix_basis.to_quaternion() for b in pb}, cut.poses[i][1]

    def pose(self, i, fresh=False):
        self.cut._set(*self.poses[i])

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
    px = R.CHAR_PX / (1.83 * math.cos(R.ELEV))
    see = lambda v: (v.x * px, (v.y * math.sin(R.ELEV) + v.z * math.cos(R.ELEV)) * px)      # px right and up on the screen
    apart = lambda a, b: math.hypot(a[0] - b[0], a[1] - b[1])
    pb = rig.pose.bones
    at = lambda n: rig.matrix_world @ pb[n].matrix.translation
    bend = lambda: (pb["lowerarm_r"].matrix.to_3x3().inverted() @ pb["hand_r"].matrix.to_3x3()).to_quaternion()
    for d in (0, 90, 180, 270):
        _turned(R, rig, off, d)
        cut = Recoil(rig, src, blade, d)
        n = len(cut.poses)
        cut.pose(n - 1)
        home, wrist = {k: at(k) for k in ("foot_l", "foot_r", "Head")}, bend()
        for i in range(n):
            cut.pose(i)
            way = swing.Swing.along(cut.cut)[1] * R.WEAPONS[weapon]["length"]
            low = min((o.matrix_world @ v.co).z for o in blade for v in o.data.vertices)
            arm = (at("hand_l") - at("upperarm_l")).length / 0.5586
            head = [a - b for a, b in zip(see(at("Head")), see(home["Head"]))]
            print("facing %3d frame %2d: front foot %4.1f px off, back foot %5.1f px and %.2f m up; head %4d %4d px; free arm %.2f of its length; wrist %2d deg; blade %4d %4d px, its lowest %.2f m up" % (
                d, i, apart(see(at("foot_l")), see(home["foot_l"])), apart(see(at("foot_r")), see(home["foot_r"])), at("foot_r").z - home["foot_r"].z,
                *head, arm, math.degrees(wrist.rotation_difference(bend()).angle), *see(way), low))


def draft(out, dirs, weapon, g, only=None):
    from PIL import Image, ImageDraw
    R, rig, src, blade, off = _stage(weapon, g)
    bpy.context.scene.cycles.samples = 6
    bpy.context.scene.render.resolution_percentage = 200
    only = only or list(range(HERO["frames"]))
    x0, y0, W, H, cols = swing.FRAME // 2 - 74, swing.FEET - 108, 148, 132, 6
    lines = -(-len(only) // cols)
    im = Image.new("RGB", (W * 2 * cols, H * 2 * lines * len(dirs)), (92, 86, 76))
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
            x, y = n % cols * W * 2, (k * lines + n // cols) * H * 2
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
