"""A struck foe's flinch (owner, 2026-12-25: "make the foes flinch and send me the build"): the `Hit` clip of the skeleton
and the drowned man, keyed by hand for tools/render_chars.py.

The blow is the hero's cut (tools/swing.py): from in front, down from the foe's left shoulder. So the left shoulder is
driven back and the body goes over to its right; the head is left behind a moment, then thrown; the arms trail; he
catches his weight on the right leg behind him, comes up and settles. The last frame is his stand.

A curve is {frame: value}, joined smoothly (`at`); 30 frames a second, the first held 0.08 s with the blow (main.gd's
BLOW_HOLD), so he is thrown back in it already: the held frame is the one the eye keeps. Degrees and metres, from his stand:
  twist (+ to his left), bow (+ forward), lean (+ to his right): the back; h_twist, h_bow, h_lean: the head, on top of it
  l_fore, r_fore (+ forward), l_out, r_out (away from him), l_bend, r_bend (the elbow): the arms
  back, side (+ to his right), sink: the hips; r_step, l_step (m back), r_lift, l_lift, r_heel, l_heel: the feet
"""
import math
import os
import sys

from mathutils import Matrix, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# The first frame is most of the way there (it is the one held); the head and the arms get there one to three later.
# Dry bones: light, so far and quick, and skull and arms rattle on after the rest. The sword arm falls open: a sword that
# stays levelled at the hero is a guard, or a thrust.
BONES = {
    "frames": 12,
    "twist": {0: 23, 1: 25, 2: 24, 4: 17, 6: 9, 8: 2, 10: 0, 11: 0},
    "bow": {0: -32, 1: -34, 2: -32, 4: -21, 6: -9, 8: 0, 9: 2, 11: 0},
    "lean": {0: 20, 1: 21, 2: 20, 4: 14, 6: 7, 8: 0, 9: -1, 11: 0},
    "h_twist": {0: -4, 1: 8, 2: 18, 4: 14, 7: -6, 9: 5, 11: 0},
    "h_bow": {0: 6, 1: -10, 2: -22, 3: -26, 5: -13, 7: 9, 9: -9, 10: -3, 11: 0},
    "h_lean": {0: -6, 1: 2, 2: 11, 3: 14, 5: 6, 7: -7, 9: 5, 11: 0},
    "l_fore": {0: 8, 1: 3, 3: -8, 5: -8, 7: -4, 9: -2, 11: 0},
    "l_out": {0: 38, 1: 44, 2: 46, 4: 40, 6: 29, 8: 16, 10: 4, 11: 0},
    "l_bend": {0: 18, 2: 24, 4: 28, 6: 22, 8: 13, 10: 4, 11: 0},
    "r_fore": {0: -24, 1: -30, 3: -34, 5: -22, 7: -8, 9: 1, 11: 0},
    "r_out": {0: 40, 1: 46, 3: 48, 5: 34, 7: 16, 9: 3, 11: 0},
    "r_bend": {0: -48, 1: -56, 3: -60, 5: -40, 7: -14, 9: 2, 11: 0},
    "back": {0: 0.16, 1: 0.20, 2: 0.23, 3: 0.24, 4: 0.23, 6: 0.17, 8: 0.09, 10: 0.02, 11: 0},
    "side": {0: 0.05, 2: 0.06, 4: 0.05, 8: 0.01, 11: 0},
    "sink": {0: 0.05, 2: 0.10, 3: 0.12, 5: 0.11, 7: 0.06, 9: 0.02, 11: 0},
    "r_step": {0: 0.20, 1: 0.28, 2: 0.32, 5: 0.32, 6: 0.26, 7: 0.14, 8: 0.04, 9: 0},
    "r_lift": {0: 0.07, 1: 0.05, 2: 0, 5: 0, 6: 0.07, 7: 0.07, 8: 0.02, 9: 0},
}
# A drowned man: heavy and slack. His chest is thrown back, his hips drop on the back leg, he hangs there with his arms
# adrift and drags himself up: hips, chest, head. His feet stay put (he stands astride: a step, there and back, reads as
# walking on the spot) and his arms and head never come forward (that reads as reaching for the hero).
DROWNED = {
    "frames": 13,
    "twist": {0: 26, 1: 30, 2: 30, 4: 22, 7: 11, 10: 1, 12: 0},
    "bow": {0: -30, 1: -35, 2: -33, 4: -16, 6: -5, 8: -3, 10: 0, 12: 0},
    "lean": {0: 17, 1: 20, 3: 21, 6: 16, 8: 9, 10: 2, 12: 0},
    "h_twist": {0: -8, 1: 2, 2: 13, 5: 11, 8: 2, 12: 0},
    "h_bow": {0: 10, 1: -8, 2: -24, 3: -25, 5: -4, 7: 7, 9: 9, 11: 2, 12: 0},
    "h_lean": {0: -8, 1: 2, 3: 14, 6: 15, 9: 5, 12: 0},
    "l_fore": {0: 0, 1: -7, 3: -18, 6: -12, 9: -2, 12: 0},
    "l_out": {0: 24, 1: 38, 2: 46, 4: 36, 7: 14, 10: 3, 12: 0},
    "l_bend": {0: 6, 2: 14, 4: 22, 8: 10, 12: 0},
    "r_fore": {0: 0, 1: -7, 3: -18, 6: -14, 9: -3, 12: 0},
    "r_out": {0: 12, 1: 24, 2: 34, 4: 32, 7: 14, 10: 3, 12: 0},
    "r_bend": {0: 2, 2: 12, 4: 20, 8: 10, 12: 0},
    "back": {0: 0.14, 1: 0.19, 2: 0.22, 5: 0.22, 7: 0.17, 9: 0.06, 11: 0},
    "side": {0: 0.05, 2: 0.07, 6: 0.07, 9: 0.02, 11: 0},
    "sink": {0: 0.04, 1: 0.07, 3: 0.14, 5: 0.17, 7: 0.14, 9: 0.05, 11: 0},
}


# The beasts and the mudeater (owner, 2026-12-26: "now do the other foes"): the same blow on CDmir's rigs, moved by their
# handles (`HANDLES`, `beast`). Also: t_bow, t_twist (the whole tail about its root; + forward over his back, + to his left),
# fore (how much of the body's throw the fore feet take: 0 planted), f_in (they are drawn in under him, m), f_step, f_lift.
# A beast that rears with its head and paws at the hero looks ready to spring (the Swordmaster on draft 1): so it is shoved
# rump first, its head knocked aside, its paws drawn in. The rat lands on its paws and dips; the tail cracks up behind it.
RAT = {
    "frames": 12,
    "twist": {0: 32, 1: 37, 2: 35, 4: 22, 6: 8, 8: 0, 9: -2, 11: 0},
    "bow": {0: -20, 1: -25, 2: -24, 4: -13, 5: -4, 6: 5, 7: 9, 8: 7, 10: 1, 11: 0},
    "lean": {0: 24, 1: 29, 2: 28, 4: 17, 6: 5, 8: -3, 10: 0, 11: 0},
    "h_twist": {0: 10, 1: 26, 2: 38, 3: 38, 5: 20, 7: 2, 8: -5, 10: 0, 11: 0},
    "h_bow": {0: 12, 1: 6, 2: -2, 4: 0, 6: 8, 7: 13, 8: 10, 10: 1, 11: 0},
    "h_lean": {0: 0, 2: 18, 4: 14, 7: -3, 9: 0, 11: 0},
    "back": {0: 0.16, 1: 0.23, 2: 0.27, 3: 0.28, 5: 0.22, 7: 0.10, 9: 0.02, 10: 0, 11: 0},
    "side": {0: 0.06, 2: 0.10, 4: 0.08, 7: 0.02, 9: 0, 11: 0},
    "sink": {0: 0, 3: 0, 5: 0.03, 6: 0.06, 7: 0.07, 9: 0.02, 10: 0, 11: 0},
    "fore": {0: 0.9, 2: 1.0, 4: 0.8, 6: 0.3, 7: 0.15, 9: 0, 11: 0},
    "f_in": {0: 0.05, 2: 0.10, 4: 0.06, 6: 0, 11: 0},
    "t_bow": {0: 2, 1: 14, 2: 27, 3: 31, 5: 16, 7: 0, 8: -2, 9: 4, 11: 0},
    "t_twist": {0: -6, 2: 8, 4: 20, 6: 12, 9: -3, 11: 0},
}
# The squirrel weighs nothing: knocked sprawling to its right, low, on its haunches; the bare tail whips over after it.
SQUIRREL = {
    "frames": 12,
    "twist": {0: 34, 1: 40, 2: 38, 4: 23, 6: 8, 8: -2, 10: 0, 11: 0},
    "bow": {0: -14, 1: -18, 2: -17, 4: -8, 6: 4, 7: 8, 8: 6, 10: 1, 11: 0},
    "lean": {0: 34, 1: 42, 2: 41, 4: 26, 6: 9, 8: -3, 10: 0, 11: 0},
    "h_twist": {0: 8, 1: 22, 2: 34, 4: 24, 6: 6, 8: -6, 10: 0, 11: 0},
    "h_bow": {0: 12, 1: 6, 2: -4, 4: 0, 6: 10, 7: 12, 9: 3, 11: 0},
    "h_lean": {0: 0, 2: 20, 4: 14, 7: -5, 9: 0, 11: 0},
    "back": {0: 0.14, 1: 0.20, 2: 0.24, 3: 0.24, 5: 0.17, 7: 0.07, 9: 0.01, 10: 0, 11: 0},
    "side": {0: 0.08, 2: 0.14, 4: 0.11, 7: 0.03, 9: 0, 11: 0},
    "sink": {0: 0.05, 2: 0.11, 4: 0.10, 6: 0.08, 7: 0.07, 9: 0.02, 10: 0, 11: 0},
    "fore": {0: 0.9, 2: 1.0, 4: 0.8, 6: 0.3, 8: 0, 11: 0},
    "f_in": {0: 0.12, 2: 0.20, 4: 0.14, 6: 0.04, 8: 0, 11: 0},
    "t_bow": {0: 4, 1: -4, 2: -14, 3: -20, 5: -12, 7: 4, 9: 2, 11: 0},
    "t_twist": {0: -8, 2: 6, 3: 16, 5: 12, 7: 0, 9: -4, 11: 0},
}
# The crab is a great shell that cannot bend: its front is knocked up while the back rim and the tail's root stay on the
# floor, it skids back heavily, slams down and bounces once; the spike of a tail stays straight and sweeps. Lifted whole,
# it was "a smaller, floating creature": it must never be seen on edge (`facing`, "shell").
LIMULE = {
    "frames": 13, "shell": True,
    "twist": {0: 11, 1: 15, 2: 17, 4: 13, 6: 7, 8: 2, 10: 0, 12: 0},
    "bow": {0: -17, 1: -24, 2: -26, 3: -24, 4: -16, 5: -6, 6: 0, 7: -4, 8: -6, 9: -4, 10: 0, 12: 0},
    "lean": {0: 15, 1: 20, 2: 20, 3: 18, 5: 5, 6: 0, 7: 3, 8: 4, 10: 0, 12: 0},
    "back": {0: 0.08, 1: 0.14, 2: 0.18, 4: 0.21, 6: 0.17, 8: 0.09, 10: 0.02, 12: 0},
    "side": {0: 0.04, 2: 0.08, 5: 0.08, 8: 0.03, 10: 0, 12: 0},
    "fore": {0: 0.6, 2: 0.8, 4: 0.5, 6: 0, 12: 0},
    "t_bow": {0: 1, 2: 5, 4: 7, 6: 1, 7: 0, 8: 2, 10: 0, 12: 0},
    "t_twist": {0: -5, 2: 5, 4: 14, 6: 11, 8: 2, 10: -2, 12: 0},
}
# The mudeater is hunched and caked: the blow stands him up straight and throws him back, his arms swing out after him,
# and he folds forward again slowly under his own load.
MUDEATER = {
    "frames": 13,
    "twist": {0: 24, 1: 28, 2: 28, 4: 21, 7: 10, 10: 1, 12: 0},
    "bow": {0: -34, 1: -40, 2: -39, 4: -26, 6: -12, 8: -4, 10: 1, 12: 0},
    "lean": {0: 16, 1: 19, 3: 19, 6: 12, 9: 3, 12: 0},
    "h_twist": {0: -8, 1: 2, 2: 14, 5: 11, 8: 2, 12: 0},
    "h_bow": {0: 10, 1: -6, 2: -20, 3: -22, 5: -6, 7: 6, 9: 7, 11: 1, 12: 0},
    "h_lean": {0: -6, 1: 2, 3: 12, 6: 10, 9: 3, 12: 0},
    "l_fore": {0: -4, 1: -14, 3: -30, 5: -26, 8: -8, 10: -1, 12: 0},
    "l_out": {0: -4, 1: 2, 2: 8, 4: 12, 7: 8, 10: 2, 12: 0},
    "r_fore": {0: 0, 1: -8, 3: -22, 6: -17, 9: -4, 12: 0},
    "r_out": {0: 14, 1: 26, 2: 36, 4: 32, 7: 14, 10: 2, 12: 0},
    "back": {0: 0.12, 1: 0.17, 2: 0.20, 5: 0.20, 7: 0.15, 9: 0.05, 11: 0, 12: 0},
    "side": {0: 0.04, 2: 0.06, 6: 0.06, 9: 0.02, 11: 0, 12: 0},
    "sink": {0: 0.02, 2: 0.04, 5: 0.05, 7: 0.03, 9: 0.01, 11: 0, 12: 0},
    "r_step": {0: 0.16, 1: 0.22, 2: 0.25, 5: 0.25, 7: 0.13, 9: 0.01, 10: 0, 12: 0},
    "r_lift": {0: 0.06, 1: 0.04, 2: 0, 5: 0, 6: 0.05, 7: 0.06, 9: 0.01, 10: 0, 12: 0},
}
# The handles of each rig, by what they do. All face -Y, their left at +X. "hips" takes the shift and `k` of the turn, "body"
# the whole throw about the hips (or "about", a place in the rig).
HANDLES = {
    "rat": {"hips": ("IK-Hip", 0.9), "body": ["IK-Backbone", "IK-Head"], "head": "IK-Head", "tail": ("IK-Tail", "Tail"),
            "fore": ["IK-FrontLeg_L", "IK-FrontLeg_R"], "knees": ["IK-FrontLegT_L", "IK-FrontLegT_R"], "feet": {}},
    "squirrel": {"hips": ("IK-Pan", 0.6), "body": ["IK-Head"], "head": "IK-Head", "tail": ("IK-Tail", "Tail"),
                 "fore": ["IK-Arm_L", "IK-Arm_R"], "knees": [], "feet": {"f": ["IK-Leg_L", "IK-Leg_R"]}},
    "limule": {"hips": ("Root", 1.0), "about": (0, 1.9, 0.1), "body": [], "head": None, "tail": ("IK_tail", "Back.003"),
               "fore": ["IK-Leg1_L", "IK-Leg1_R", "IK-Leg2_L", "IK-Leg2_R", "IK-Leg3_L", "IK-Leg4_L"], "knees": [], "feet": {}},
    "mudeater": {"hips": ("spine1", 0.25), "body": ["IK-spine", "IK-Head"], "head": "IK-Head", "tail": None, "fore": [], "knees": [],
                 "hands": {"l": ("IK-Hand_L", "ell_L", "upperarm_L"), "r": ("IK-Hand_R", "ell_R", "upperarm_R")},
                 "feet": {"r": ["leg_R"], "l": ["leg_L"]}},
}


def other_hand(c):
    """The clip for one who strikes with his left (the Captain's sailors): that arm falls open instead, the other is flung wide."""
    return {{"l": "r", "r": "l"}[n[0]] + n[1:] if n[1:] in ("_fore", "_out", "_bend") else n: v for n, v in c.items()}


def at(curve, x):
    """The curve at frame x: a cubic through its points that never overshoots them."""
    k = sorted(curve)
    if x <= k[0]:
        return curve[k[0]]
    if x >= k[-1]:
        return curve[k[-1]]
    slope = [(curve[b] - curve[a]) / (b - a) for a, b in zip(k, k[1:])]
    way = [0.0] + [0.0 if a * b <= 0 else 2 * a * b / (a + b) for a, b in zip(slope, slope[1:])] + [0.0]
    i = max(j for j, f in enumerate(k) if f <= x)
    h, t = k[i + 1] - k[i], (x - k[i]) / (k[i + 1] - k[i])
    return ((2 * t ** 3 - 3 * t ** 2 + 1) * curve[k[i]] + (t ** 3 - 2 * t ** 2 + t) * h * way[i]
            + (3 * t ** 2 - 2 * t ** 3) * curve[k[i + 1]] + (t ** 3 - t ** 2) * h * way[i + 1])


def facing(c, d):
    """The clip as facing `d` has it (0: straight away from the camera). Thrown back towards a camera this high he only gets
    shorter, as if he ducked: so there he bends back less."""
    if c.get("shell"):      # the crab: tipped away from the camera it is a thin disc, so it leans toward the camera instead
        a = math.radians(d)
        tip, roll = 1 - 0.6 * max(0.0, -math.cos(a)), math.sin(a) if abs(math.sin(a)) > 0.1 else 0.6
        return dict(c, bow={f: v * tip for f, v in c["bow"].items()}, lean={f: v * roll for f, v in c["lean"].items()})
    k = 1 - 0.6 * max(0.0, math.cos(math.radians(d)))
    return {n: {f: v * k if v < 0 else v for f, v in c[n].items()} if n in ("bow", "h_bow") else c[n] for n in c}


def frame(c, i):
    """Every channel in frame i."""
    names = ("twist bow lean h_twist h_bow h_lean l_fore r_fore l_out r_out l_bend r_bend back side sink r_step l_step "
             "r_lift l_lift r_heel l_heel t_bow t_twist fore f_in f_step f_lift").split()
    return {n: at(c.get(n, {0: 0}), i) for n in names}


def md5_keys(c, unit):
    """The clip as key poses for render_chars.leap_world (the Boneman: +x forward, +y his left, z up; `unit` of his in a metre)."""
    out = []
    for i in range(c["frames"]):
        v = frame(c, i)
        out.append({
            "root": (-v["back"] * unit, -v["side"] * unit, -v["sink"] * unit),
            "rot": {"LowerSpine": (v["lean"] * 0.5, v["bow"] * 0.5, v["twist"] * 0.4),
                    "UpperSpine": (v["lean"] * 0.5, v["bow"] * 0.5, v["twist"] * 0.6),
                    "Head": (v["h_lean"], v["h_bow"], v["h_twist"]),
                    "LeftHumerus": (v["l_out"], -v["l_fore"], 0), "RightHumerus": (-v["r_out"], -v["r_fore"], 0),
                    "LeftRadius": (0, -v["l_bend"], 0), "RightRadius": (0, -v["r_bend"], 0)},
            "feet": {s: (-v[k + "_step"] * unit, 0, v[k + "_lift"] * unit) for s, k in (("L", "l"), ("R", "r"))},
            "toe": (v["l_heel"], v["r_heel"])})
    return out


def human(rig, src, c):
    """The clip on a figure of render_chars.setup_ue: swing.py's Swing with these poses in place of the cut's."""
    import bpy
    import swing

    class Flinch(swing.Swing):
        def __init__(self):
            self.rig, self.blade = rig, []
            turn = rig.rotation_euler.copy()
            rig.rotation_euler = (0, 0, 0)
            bpy.context.view_layer.update()
            stand = self._take(src, swing.STAND, 0.0)
            toe = rig.data.bones["ball_l"]
            ahead = toe.tail_local - toe.head_local
            self.ahead = Vector((ahead.x, ahead.y, 0)).normalized()
            self._set(*stand)
            self.feet = {s: {b: rig.pose.bones[b + s].matrix.copy() for b in ("foot_", "ball_")} for s in "lr"}
            self.poses = [self._struck(stand, frame(c, i)) for i in range(c["frames"])]
            rig.rotation_euler = turn

        def _struck(self, stand, v):
            up, ahead = Vector((0, 0, 1)), self.ahead
            left = up.cross(ahead)
            pb = self.rig.pose.bones
            unit = 1.0 / self.rig.scale.x
            turn = lambda twist, bow, lean: (Matrix.Rotation(math.radians(twist), 3, up) @ Matrix.Rotation(math.radians(bow), 3, left)
                                             @ Matrix.Rotation(math.radians(lean), 3, ahead))
            hips = stand[1] + (-ahead * v["back"] - left * v["side"] - up * v["sink"]) * unit
            self._set(stand[0], hips)
            for n, k in (("pelvis", 0.2), ("spine_01", 0.25), ("spine_02", 0.3), ("spine_03", 0.25)):
                self._spin(pb[n], turn(v["twist"] * k, v["bow"] * k, v["lean"] * k))
            for n, k in (("neck_01", 0.45), ("Head" if "Head" in pb else "head", 0.55)):
                self._spin(pb[n], turn(v["h_twist"] * k, v["h_bow"] * k, v["h_lean"] * k))
            for s, out in (("l", 1), ("r", -1)):
                self._spin(pb["upperarm_" + s], turn(0, -v[s + "_fore"], out * v[s + "_out"]))
                self._spin(pb["lowerarm_" + s], turn(0, -v[s + "_bend"], 0))
            for s in "lr":
                self._leg(s, (-ahead * v[s + "_step"] + up * v[s + "_lift"]) * unit, v[s + "_heel"])
            return {b.name: b.matrix_basis.to_quaternion() for b in pb}, hips

    return Flinch()


def beast(rig, kind, c, i):
    """Frame i of the clip on one of CDmir's rigs, from the pose it stands in now (render_chars.render_animal), by its handles."""
    import bpy
    h, v = HANDLES[kind], frame(c, i)
    pb = rig.pose.bones
    unit = 1.0 / rig.matrix_world.to_scale().x
    up, ahead, left = Vector((0, 0, 1)), Vector((0, -1, 0)), Vector((1, 0, 0))
    turn = lambda k, n="": (Matrix.Rotation(math.radians(v[n + "twist"] * k), 4, up) @ Matrix.Rotation(math.radians(v[n + "bow"] * k), 4, left)
                            @ Matrix.Rotation(math.radians(v[n + "lean"] * k), 4, ahead))
    about = lambda at, m: Matrix.Translation(at) @ m @ Matrix.Translation(-at)
    stand = {b.name: b.matrix.copy() for b in pb}
    shift = Matrix.Translation((-ahead * v["back"] - left * v["side"] + up * v["sink"]) * unit)
    hips = Vector(h["about"]) if "about" in h else stand[h["hips"][0]].translation
    throw = lambda k: shift @ about(hips, turn(k))
    to = {h["hips"][0]: throw(h["hips"][1]) @ stand[h["hips"][0]]}
    for n in h["body"]:
        to[n] = throw(1.0) @ stand[n]
    if h["head"]:
        to[h["head"]] = about(to[h["head"]].translation, turn(1.0, "h_")) @ to[h["head"]]
    for n in h["fore"] + h["knees"]:        # so much of the way with the body, and never through the floor
        a, b = stand[n], throw(1.0) @ stand[n]
        m = b.copy()
        m.translation = a.translation.lerp(b.translation, v["fore"])
        m.translation -= ahead * v["f_in"] * unit
        m.translation.z = max(m.translation.z, a.translation.z)
        to[n] = m if v["fore"] > 0 else a
    if h["tail"]:       # the whole tail swung about its root, or it kinks and stretches
        n, root = h["tail"]
        sweep = Matrix.Rotation(math.radians(-v["t_twist"]), 4, up) @ Matrix.Rotation(math.radians(v["t_bow"]), 4, left)
        at = stand[root].translation
        to[n] = Matrix.Translation(throw(h["hips"][1]) @ at - at) @ about(at, sweep) @ stand[n]
    for s, (hand, elbow, arm) in h.get("hands", {}).items():
        k = 1 if s == "l" else -1
        at = throw(1.0) @ stand[arm].translation
        swing = (Matrix.Rotation(math.radians(-v[s + "_fore"]), 4, left) @ Matrix.Rotation(math.radians(k * v[s + "_out"]), 4, ahead))
        for n in (hand, elbow):
            to[n] = about(at, swing) @ throw(1.0) @ stand[n]
    for s, feet in h["feet"].items():
        for n in feet:
            to[n] = Matrix.Translation((-ahead * v[s + "_step"] + up * v[s + "_lift"]) * unit) @ stand[n]
    for n in sorted(to, key=lambda n: len(pb[n].parent_recursive)):
        pb[n].matrix = to[n]
        bpy.context.view_layer.update()
