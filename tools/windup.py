"""A foe's blow with a true wind-up (owner, 2026-12-26: "yes, make the new wind-ups and send me the build"): the `Attack`
clips of the mudeater and the drowned man, and since T197 of the rat, the squirrel and the crab, and the Bones' `Cut` (sword and
axe), keyed by hand for tools/render_chars.py.

Each frame starts from his stand mixed toward the model's own blow (`mix`, at that clip's frame `of`), so he leaves his
stand and comes back to it without a jump; then flinch.py's channels throw the body on top of that, and the hands go where
they are put. Curves are flinch.py's ({frame: value}). Besides its channels:
  l_f, r_f (forward), l_o, r_o (away from him), l_u, r_u (up): a hand from its shoulder, in arm's lengths
  l_on, r_on: how much of that it takes (0: where the clip has it)
  l_e, r_e: the elbow, 0 out, down and behind, 1 out, up and before him (a cocked arm: the fist behind the head)
On the beasts' rigs (`beast`) also, metres from where the throw leaves them: head_f, head_u, chest_f, chest_u (those handles alone:
a head drawn in, a back arched), paw_f, paw_o, paw_u (both fore paws), and tip (degrees: the tail's end about its own root, + over
his back, so a whip lags). There `sink` goes UP, not down (flinch.beast adds it; the clips drawn before T197 are tuned to that).
On the Boneman (`bones`) also: r_bf, r_bo, r_bu, the way the blade points, whatever the arm does.
The game holds him at frame `gather` until the blow, then plays on at 30 a second; at `land` the hand is on the hero
(monster_types.gd BITES).
"""
import math

from mathutils import Euler, Matrix, Vector

import flinch

# Caked and heavy: he rears up onto his back foot, one arm hauled over behind his head, the other held out at the hero, and
# clubs down through him with all his weight, a stamp of the front foot under it. The face never leaves the hero.
MUDEATER = {
    "frames": 19, "stand": "Idle.Submissive.000", "blow": "Fight.UnarmedL.Attack.000",
    "mix": {0: 0.2, 3: 0.7, 6: 1, 13: 1, 16: 0.4, 18: 0},
    "of": {0: 0, 8: 0, 11: 3, 13: 4, 18: 4},
    "twist": {0: -5, 3: -20, 6: -38, 8: -52, 9: -32, 11: 14, 12: 20, 15: 6, 18: 0},
    "bow": {0: 0, 3: -8, 6: -20, 8: -31, 9: -12, 10: 10, 11: 32, 12: 40, 13: 40, 16: 14, 18: 0},
    "h_twist": {0: 4, 3: 17, 6: 32, 8: 43, 9: 27, 11: -6, 18: 0},
    "h_bow": {0: 0, 3: 6, 6: 15, 8: 24, 11: -20, 13: -20, 16: 0, 18: 0},
    "back": {0: 0.01, 3: 0.07, 6: 0.17, 8: 0.25, 9: 0.1, 11: -0.24, 12: -0.28, 14: -0.24, 16: -0.09, 18: 0},
    "sink": {0: 0, 3: 0.08, 8: 0.2, 9: 0.1, 11: 0.18, 12: 0.27, 13: 0.27, 16: 0.09, 18: 0},
    "r_step": {0: 0, 8: 0, 9: -0.06, 11: -0.36, 14: -0.36, 16: -0.14, 18: 0},
    "r_lift": {0: 0, 2: 0.07, 4: 0.02, 6: 0.05, 8: 0.12, 9: 0.14, 10: 0.09, 11: 0, 14: 0, 15: 0.06, 16: 0.07, 17: 0.03, 18: 0},
    "r_on": {0: 0.3, 2: 1, 14: 1, 16: 0.3, 18: 0},
    "r_f": {0: 0.1, 3: 0.0, 6: -0.18, 8: -0.36, 9: 0.0, 10: 0.7, 11: 0.8, 12: 0.55, 13: 0.32, 15: 0.15, 18: 0.1},
    "r_o": {0: 0.3, 3: 0.42, 6: 0.34, 8: 0.26, 10: 0.1, 11: -0.02, 12: -0.14, 13: -0.2, 18: 0.1},
    "r_u": {0: -0.7, 3: -0.05, 5: 0.4, 8: 0.62, 9: 0.92, 10: 0.42, 11: -0.42, 12: -0.76, 13: -0.88, 18: -0.9},
    "r_e": {0: 0, 3: 0.4, 6: 1, 9: 1, 11: 0, 18: 0},
    "l_on": {0: 0.3, 2: 1, 14: 1, 16: 0.3, 18: 0},
    "l_f": {0: 0.15, 4: 0.35, 8: 0.62, 9: 0.45, 11: 0.0, 12: -0.1, 14: -0.05, 18: 0},
    "l_o": {0: 0.1, 4: 0.2, 8: 0.14, 11: 0.35, 18: 0.1},
    "l_u": {0: -0.8, 4: -0.55, 8: -0.2, 11: -0.65, 12: -0.75, 14: -0.8, 18: -0.9},
}
# Slack and waterlogged: he folds down over his legs, both arms trailing up behind him, face up at the hero; then he comes
# up and out all at once, a long step, his arms swinging down and through in one sweep to end with both hands on his throat.
DROWNED = {
    "frames": 21, "stand": "Idle_Loop", "blow": "Punch_Cross",
    "mix": {0: 0.1, 4: 0.3, 9: 0.3, 12: 0.8, 14: 0.8, 17: 0.35, 20: 0},
    "of": {0: 0, 9: 0, 12: 7, 20: 7},
    "twist": {0: -2, 4: -9, 9: -20, 10: -13, 12: 2, 13: 4, 20: 0},
    "bow": {0: 3, 4: 18, 9: 44, 10: 34, 11: 22, 12: 14, 14: 20, 17: 16, 20: 0},
    "h_twist": {0: 2, 4: 8, 9: 17, 10: 11, 12: -2, 20: 0},
    "h_bow": {0: -3, 4: -20, 9: -50, 12: -34, 14: -30, 17: -6, 20: 0},
    "back": {0: 0.02, 4: 0.08, 9: 0.22, 10: 0.03, 11: -0.16, 12: -0.32, 13: -0.34, 15: -0.24, 18: -0.06, 20: 0},
    "sink": {0: 0.02, 4: 0.15, 9: 0.36, 10: 0.27, 12: 0.1, 14: 0.17, 17: 0.12, 20: 0},
    "l_step": {0: 0, 9: 0, 10: -0.12, 12: -0.36, 15: -0.36, 17: -0.2, 19: 0, 20: 0},
    "l_lift": {0: 0, 9: 0, 10: 0.09, 11: 0.08, 12: 0, 15: 0, 16: 0.06, 17: 0.08, 18: 0.06, 19: 0, 20: 0},
    "r_on": {0: 0.3, 3: 1, 15: 1, 18: 0.4, 20: 0},
    "r_f": {0: -0.2, 4: -0.45, 9: -0.84, 10: -0.35, 11: 0.55, 12: 0.93, 14: 0.86, 16: 0.55, 18: 0.2, 20: 0},
    "r_o": {0: 0.2, 4: 0.3, 9: 0.3, 10: 0.35, 12: 0.0, 14: -0.08, 20: 0.1},
    "r_u": {0: -0.8, 4: -0.68, 9: -0.32, 10: -0.74, 11: -0.4, 12: 0.24, 14: 0.2, 16: -0.3, 18: -0.8, 20: -0.95},
    "l_on": {0: 0.3, 3: 1, 15: 1, 18: 0.4, 20: 0},
    "l_f": {0: -0.1, 4: -0.38, 9: -0.8, 10: -0.4, 11: 0.4, 12: 0.88, 14: 0.82, 16: 0.5, 18: 0.2, 20: 0},
    "l_o": {0: 0.2, 4: 0.3, 9: 0.34, 10: 0.38, 12: 0.05, 14: -0.05, 20: 0.1},
    "l_u": {0: -0.8, 4: -0.72, 9: -0.36, 10: -0.76, 11: -0.5, 12: 0.12, 14: 0.1, 16: -0.35, 18: -0.8, 20: -0.95},
}


# The rat: a hunch. Its rump goes up, its chest to the floor over planted paws, its head is drawn in between its shoulders;
# then all of it goes out flat, teeth first, and the fore paws land with the bite.
RAT = {
    "frames": 20, "stand": "Idle.001", "blow": "Attack.000",
    "mix": {0: 0, 8: 0, 9: 0.6, 10: 1, 12: 1, 14: 0.6, 16: 0.2, 18: 0, 19: 0},
    "of": {0: 3, 8: 3, 9: 4, 10: 5, 12: 6, 19: 6},
    "bow": {0: 5, 2: 14, 4: 21, 6: 26, 7: 28, 8: 32, 9: 14, 10: 2, 11: 2, 13: 6, 15: 8, 17: 3, 19: 0},
    "twist": {0: -2, 4: -9, 7: -13, 8: -17, 9: -4, 10: 4, 13: 2, 19: 0},
    "h_bow": {0: -4, 2: -13, 4: -20, 6: -25, 8: -30, 9: -14, 10: -3, 12: 6, 14: 0, 17: 2, 19: 0},
    "back": {0: 0.02, 3: 0.08, 6: 0.13, 7: 0.16, 8: 0.21, 9: 0.04, 10: -0.11, 11: -0.13, 12: -0.11, 13: -0.05, 15: 0.03, 17: 0.02, 19: 0},
    "sink": {0: 0.03, 2: 0.09, 4: 0.14, 6: 0.17, 7: 0.19, 8: 0.23, 9: 0.13, 10: -0.02, 11: -0.05, 12: -0.03, 14: 0.05, 15: 0.06, 17: 0.02, 19: 0},
    "head_f": {0: 0, 3: -0.08, 8: -0.17, 9: -0.03, 10: 0.04, 12: 0.03, 14: 0, 19: 0},
    "head_u": {0: 0.02, 3: 0.12, 6: 0.19, 8: 0.25, 9: 0.10, 10: 0, 19: 0},
    "chest_u": {0: 0, 4: 0.02, 8: 0.04, 10: 0, 19: 0},
    "fore": {0: 0, 8: 0, 9: 0.6, 10: 1, 12: 1, 14: 0.8, 16: 0.2, 17: 0, 19: 0},
    "f_in": {0: 0, 8: 0, 9: -0.07, 10: -0.12, 12: -0.10, 15: 0, 19: 0},
    "paw_u": {0: 0, 8: 0, 9: 0.10, 10: 0.02, 11: 0, 13: 0, 14: 0.05, 15: 0.04, 16: 0, 19: 0},
    "t_bow": {0: 3, 4: 18, 7: 28, 8: 36, 9: 26, 11: 4, 14: -4, 19: 0},
    "tip": {0: 0, 5: 10, 8: 26, 10: 10, 12: -10, 15: 0, 19: 0},
    "end_on": {"bow": 0.35, "back": 0.3},
}
# The squirrel: it sits up as tall as it can on its haunches, claws up by its face, the tail curled over its head; then it
# throws the whole of itself at him, claws first, both hind feet off the ground, and lands on him.
SQUIRREL = {
    "frames": 20, "stand": "Idle.002", "blow": "Attack.000",
    "mix": {0: 0, 8: 0, 9: 0.3, 10: 0.75, 11: 1, 13: 1, 16: 0.45, 19: 0},
    "of": {0: 6, 9: 6, 11: 10, 14: 12, 19: 12},
    "bow": {0: -3, 3: -14, 6: -28, 7: -35, 8: -45, 9: -24, 10: 2, 11: 12, 13: 14, 16: 6, 19: 0},
    "twist": {0: 1, 4: 5, 8: 10, 9: 5, 11: -4, 14: -2, 19: 0},
    "h_bow": {0: 2, 3: 11, 6: 24, 7: 30, 8: 40, 9: 22, 11: -10, 13: -6, 19: 0},
    "back": {0: 0, 3: 0.02, 8: 0.08, 9: 0.02, 10: -0.08, 11: -0.13, 12: -0.14, 14: -0.10, 17: -0.02, 19: 0},
    "sink": {0: 0, 3: 0.02, 6: 0.05, 7: 0.07, 8: 0.11, 9: 0.13, 10: 0.17, 11: 0.10, 12: 0.0, 13: -0.03, 15: 0, 19: 0},
    "fore": {0: 0.2, 3: 0.7, 6: 1, 13: 1, 16: 0.6, 18: 0, 19: 0},
    "paw_f": {0: 0, 4: 0.01, 7: -0.02, 8: -0.05, 9: 0.12, 10: 0.46, 11: 0.62, 12: 0.54, 13: 0.34, 16: 0.06, 19: 0},
    "paw_u": {0: 0, 4: 0.07, 7: 0.15, 8: 0.21, 9: 0.26, 10: 0.34, 11: 0.30, 12: 0.12, 13: 0, 19: 0},
    "f_step": {0: 0, 8: 0, 9: -0.01, 10: -0.07, 11: -0.12, 12: -0.13, 14: -0.13, 16: -0.06, 18: 0, 19: 0},
    "f_lift": {0: 0, 8: 0, 9: 0.03, 10: 0.13, 11: 0.08, 12: 0, 14: 0, 15: 0.06, 16: 0.07, 17: 0.04, 18: 0, 19: 0},
    "t_bow": {0: 0, 4: 2, 8: 12, 9: 8, 10: 4, 11: 2, 13: 6, 16: 0, 19: 0},
    "tip": {0: 0, 4: 20, 7: 42, 8: 58, 9: 40, 10: 20, 12: -14, 15: -4, 19: 0},
    "paw_o": {0: 0, 4: 0.02, 8: 0.06, 11: 0.03, 13: 0, 19: 0},
}
# The crab: it cannot rear, so it settles: the shell goes down flat on the floor while the whip of a tail is drawn up and back
# behind it, its end hanging; then the shell heaves up and forward and the whip comes over it, the end last, onto the hero.
LIMULE = {
    "frames": 22, "stand": "Idle", "blow": "Attack.000", "shell": True,
    "mix": {0: 0, 21: 0}, "of": {0: 0, 21: 0},
    "bow": {0: 0, 5: 1, 10: 2, 11: 0, 13: 6, 14: 9, 17: 3, 21: 0},
    "lean": {0: 0, 21: 0},
    "twist": {0: 0, 5: -4, 10: -9, 11: -5, 13: 5, 16: 2, 21: 0},
    "back": {0: 0, 5: 0.03, 10: 0.08, 11: 0.03, 13: -0.10, 15: -0.10, 19: -0.02, 21: 0},
    "sink": {0: 0, 3: -0.015, 8: -0.035, 10: -0.05, 11: 0.01, 13: 0.05, 14: 0.03, 16: 0, 21: 0},
    "t_bow": {0: 4, 3: 24, 6: 48, 9: 68, 10: 80, 11: 104, 12: 142, 13: 168, 14: 172, 16: 150, 18: 90, 20: 14, 21: 0},
    "t_twist": {0: 0, 21: 0},
    "tip": {0: 0, 3: -14, 6: -20, 10: -30, 11: -52, 12: -40, 13: 14, 14: 26, 16: -14, 18: -30, 20: -8, 21: 0},
    "paw_o": {0: 0, 5: 0.05, 10: 0.10, 11: 0.06, 13: 0, 21: 0},
}
# The Bones, one hand on a sword or an axe: chest turned from the hero, the weapon cocked back behind the shoulder, the shield (or
# the empty arm) held across him and still; then the right foot steps in and the cut comes over and down across him.
BONES = {
    "frames": 20,
    "twist": {0: -3, 3: -13, 6: -25, 8: -33, 9: -40, 10: -18, 11: 8, 12: 24, 13: 34, 15: 30, 17: 12, 19: 0},
    "bow": {0: 0, 3: 1, 6: 0, 9: -4, 10: 4, 11: 14, 12: 22, 13: 27, 15: 22, 17: 8, 19: 0},
    "lean": {0: 0, 5: 4, 9: 8, 11: 0, 13: -4, 16: -2, 19: 0},
    "h_twist": {0: 3, 3: 12, 6: 24, 9: 34, 10: 16, 12: -18, 13: -26, 15: -22, 17: -8, 19: 0},
    "h_bow": {0: 0, 9: 4, 11: -10, 13: -18, 16: -10, 19: 0},
    "back": {0: 0, 3: 0.04, 6: 0.08, 8: 0.11, 9: 0.15, 10: 0.06, 11: -0.07, 12: -0.17, 13: -0.20, 15: -0.18, 17: -0.07, 19: 0},
    "sink": {0: 0, 4: 0.03, 8: 0.05, 9: 0.07, 10: 0.05, 12: 0.10, 13: 0.13, 15: 0.11, 17: 0.05, 19: 0},
    "r_step": {0: 0, 9: 0, 10: -0.12, 11: -0.28, 12: -0.38, 15: -0.38, 16: -0.28, 17: -0.12, 18: 0, 19: 0},
    "r_lift": {0: 0, 9: 0, 10: 0.09, 11: 0.08, 12: 0, 15: 0, 16: 0.06, 17: 0.07, 18: 0, 19: 0},
    "r_on": {0: 0.25, 3: 1, 15: 1, 17: 0.6, 19: 0},
    "r_f": {0: 0.05, 3: -0.12, 6: -0.30, 9: -0.44, 10: -0.05, 11: 0.55, 12: 0.86, 13: 0.66, 15: 0.42, 17: 0.2, 19: 0},
    "r_o": {0: 0.25, 3: 0.44, 6: 0.46, 9: 0.40, 10: 0.42, 11: 0.22, 12: -0.02, 13: -0.30, 15: -0.40, 17: -0.05, 19: 0.2},
    "r_u": {0: -0.85, 3: -0.40, 6: 0.10, 9: 0.40, 10: 0.52, 11: 0.36, 12: -0.02, 13: -0.44, 15: -0.66, 17: -0.8, 19: -0.95},
    "r_e": {0: 0, 4: 0.3, 9: 0.5, 11: 0.2, 13: 0, 19: 0},
    "r_bf": {0: 1, 3: 0.75, 5: 0.15, 7: -0.35, 9: -0.6, 10: -0.25, 11: 0.55, 12: 0.94, 13: 0.62, 14: 0.4, 15: 0.22, 17: 0.7, 19: 1},
    "r_bo": {0: 0.14, 3: 0.3, 6: 0.32, 9: 0.28, 10: 0.3, 11: 0.1, 12: -0.12, 13: -0.32, 15: -0.4, 17: -0.1, 19: 0.14},
    "r_bu": {0: -0.2, 3: 0.55, 5: 0.9, 7: 0.9, 9: 0.75, 10: 0.95, 11: 0.8, 12: -0.18, 13: -0.75, 15: -0.95, 17: -0.5, 19: -0.2},
    "l_on": {0: 0.25, 3: 1, 15: 1, 17: 0.6, 19: 0},
    "l_f": {0: 0.1, 3: 0.38, 6: 0.48, 9: 0.50, 12: 0.46, 15: 0.42, 17: 0.25, 19: 0},
    "l_o": {0: 0.2, 3: -0.1, 9: -0.34, 12: -0.2, 15: -0.05, 17: 0.1, 19: 0.2},
    "l_u": {0: -0.8, 3: -0.42, 6: -0.26, 9: -0.2, 12: -0.28, 15: -0.4, 17: -0.7, 19: -0.95},
}
# What a beast's extra channels move (after flinch.HANDLES' throw).
OWN = {"rat": {"head": ["IK-Head"], "chest": ["IK-Backbone"], "paw": ["IK-FrontLeg_L", "IK-FrontLeg_R"], "tail": "IK-Tail"},
       "squirrel": {"head": ["IK-Head"], "paw": ["IK-Arm_L", "IK-Arm_R"], "tail": "IK-Tail"},
       "limule": {"paw": ["IK-Leg%d_%s" % (n, s) for n in range(1, 7) for s in "LR"], "tail": "IK_tail"}, "mudeater": {}}


def curve(c, n, i):
    return flinch.at(c[n], i) if n in c else 0.0


def reach(c, i, s, ahead, left):
    """Where hand `s` goes from its shoulder in frame i, in arm's lengths (never past a straight arm), how much of it, and which
    way its elbow points."""
    out = left * (1 if s == "l" else -1)
    to = ahead * curve(c, s + "_f", i) + out * curve(c, s + "_o", i) + Vector((0, 0, 1)) * curve(c, s + "_u", i)
    up, cock = Vector((0, 0, 1)), curve(c, s + "_e", i)
    elbow = (out * 0.7 - up * 0.5 - ahead * 0.5).lerp(out * 0.6 + up * 0.35 + ahead * 0.7, cock)
    return to * min(1.0, 0.98 / max(to.length, 1e-6)), curve(c, s + "_on", i), elbow


def facing(c, d):
    """The blow as facing `d` has it. Seen end on, back and down are one line on the screen: a deep crouch there only squashes him."""
    end = abs(math.cos(math.radians(d)))
    return dict(c, **{n: {f: v * (1 - k * end) for f, v in c[n].items()} for n, k in c.get("end_on", {}).items()})


def beast(rig, kind, i, d=90):
    """Frame i of the blow on one of CDmir's rigs, by its handles (flinch.HANDLES, then OWN)."""
    import bpy
    from render_chars import reset_pose, set_action
    c, h, pb = facing(globals()[kind.upper()], d), flinch.HANDLES[kind], rig.pose.bones
    poses = []
    for clip, f in ((c["stand"], 0.0), (c["blow"], curve(c, "of", i))):
        act = set_action(rig, clip)
        reset_pose(rig)
        f += act.frame_range[0]
        bpy.context.scene.frame_set(int(f), subframe=f - int(f))
        poses.append({b.name: b.matrix_basis.copy() for b in pb})
    rig.animation_data.action = None
    k = curve(c, "mix", i)
    for b in pb:
        b.matrix_basis = poses[0][b.name].lerp(poses[1][b.name], k)
    bpy.context.view_layer.update()
    flinch.beast(rig, kind, c, i)
    ahead, left = Vector((0, -1, 0)), Vector((1, 0, 0))
    rest = rig.data.bones
    unit, up, own = 1.0 / rig.matrix_world.to_scale().x, Vector((0, 0, 1)), OWN[kind]
    for part, names in own.items():
        for n in names if part != "tail" else []:
            out = left if n.endswith("_L") else -left if n.endswith("_R") else Vector((0, 0, 0))
            m = pb[n].matrix.copy()
            m.translation += (ahead * curve(c, part + "_f", i) + up * curve(c, part + "_u", i) + out * curve(c, part + "_o", i)) * unit
            pb[n].matrix = m
            bpy.context.view_layer.update()
    if "tail" in own:
        m = pb[own["tail"]].matrix.copy()
        pb[own["tail"]].matrix = Matrix.Translation(m.translation) @ Matrix.Rotation(math.radians(curve(c, "tip", i)), 4, left) @ Matrix.Translation(-m.translation) @ m
        bpy.context.view_layer.update()
    for s, (hand, elbow, arm) in h.get("hands", {}).items():
        at = pb[arm].matrix.translation.copy()
        long = (rest[hand].head_local - rest[arm].head_local).length
        to, on, bend = reach(c, i, s, ahead, left)
        new = pb[hand].matrix.translation.lerp(at + to * long, on)
        pole = at.lerp(new, 0.5) + bend * long
        way = (new - at).normalized()
        turn = (rest[hand].head_local - rest[arm].head_local).normalized().rotation_difference(way)
        q = pb[hand].matrix.to_quaternion().slerp(turn @ rest[hand].matrix_local.to_quaternion(), on)
        pb[hand].matrix = Matrix.Translation(new) @ q.to_matrix().to_4x4()
        m = pb[elbow].matrix.copy()
        m.translation = m.translation.lerp(pole, on)
        pb[elbow].matrix = m
        bpy.context.view_layer.update()


PITCH = math.asin(64 / 96)       # the camera's (render_chars.ELEV)


def bones(d, unit):
    """The Bones' cut as key poses for render_chars.leap_world (+x forward, +y his left): flinch.py's body, the hands put, the blade
    pointed with its flat to the camera and the sun (edge on it is a hair), the shield's face to the hero (`guard`)."""
    c = facing(BONES, d)
    keys = flinch.md5_keys(c, unit)
    ahead, left = Vector((1, 0, 0)), Vector((0, 1, 0))
    # halfway between the camera and the sun (render_chars.setup_render), as he faces `d`: a flat turned there is seen and shines
    eye = Vector((0, -math.cos(PITCH), math.sin(PITCH)))
    sun = Euler((math.radians(50), math.radians(-35), math.radians(-30))).to_matrix() @ Vector((0, 0, 1))
    round_ = Matrix.Rotation(math.radians(d - 90), 3, "Z")
    eye, glint = round_ @ eye, round_ @ (eye + sun).normalized()
    for i, k in enumerate(keys):
        k["hands"] = {side: reach(c, i, s, ahead, left) for s, side in (("l", "Left"), ("r", "Right"))}
        way = (ahead * curve(c, "r_bf", i) - left * curve(c, "r_bo", i) + Vector((0, 0, 1)) * curve(c, "r_bu", i)).normalized()
        k["blade"] = (way - eye * way.dot(eye) * 0.85).normalized()     # pointed along the camera's line it is a stub: turned out of it
        k["glint"], k["guard"] = glint, Vector((0.8, 0.15, 0.5))
    return keys


def human(rig, src, c):
    """The blow on a figure of render_chars.setup_ue: flinch.py's struck man, from a mixed pose, with his hands put."""
    import bpy
    import swing

    class Blow(type(flinch.human(rig, src, c))):
        def __init__(self):
            super().__init__()
            turn = rig.rotation_euler.copy()
            rig.rotation_euler = (0, 0, 0)
            bpy.context.view_layer.update()
            stand = self._take(src, c["stand"], 0.0)
            self.poses = [self._blow(stand, i) for i in range(c["frames"])]
            rig.rotation_euler = turn

        def _blow(self, stand, i):
            pb, k = self.rig.pose.bones, curve(c, "mix", i)
            blow = self._take(src, c["blow"], curve(c, "of", i))
            base = {n: swing._mix(stand[0][n], q, k) for n, q in blow[0].items()}, stand[1].lerp(blow[1], k)
            self._set(*base)
            self.feet = {s: {b: pb[b + s].matrix.copy() for b in ("foot_", "ball_")} for s in "lr"}
            turns, hips = self._struck(base, flinch.frame(c, i))
            self._set(turns, hips)
            up = Vector((0, 0, 1))
            for s in "lr":
                self._arm(s, *reach(c, i, s, self.ahead, up.cross(self.ahead)))
            return {b.name: b.matrix_basis.to_quaternion() for b in pb}, hips

        def _arm(self, s, to, on, pole):
            """Two-bone: the hand to `to` from the shoulder, the elbow toward `pole`."""
            pb, a = self.rig.pose.bones, self.rig.data.bones
            upper, fore, hand = pb["upperarm_" + s], pb["lowerarm_" + s], pb["hand_" + s]
            u, l = ((a[n.name].head_local - a[m.name].head_local).length for n, m in ((fore, upper), (hand, fore)))
            at = upper.matrix.translation.copy()
            new = hand.matrix.translation.lerp(at + to * (u + l), on)
            d = min((new - at).length, (u + l) * 0.995)
            way = (new - at).normalized()
            pole = (pole - way * pole.dot(way)).normalized()
            along = (u * u - l * l + d * d) / (2 * d)
            elbow = at + way * along + pole * math.sqrt(max(0.0, u * u - along * along))
            if on > 0:
                for bone, child, end in ((upper, fore, elbow), (fore, hand, at + way * d)):
                    head = bone.matrix.translation.copy()
                    self._spin(bone, (child.matrix.translation - head).rotation_difference(end - head).to_matrix())

    return Blow()
