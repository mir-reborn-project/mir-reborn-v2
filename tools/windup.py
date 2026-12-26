"""A foe's blow with a true wind-up (owner, 2026-12-26: "yes, make the new wind-ups and send me the build"): the `Attack`
clips of the mudeater and the drowned man, keyed by hand for tools/render_chars.py.

Each frame starts from his stand mixed toward the model's own blow (`mix`, at that clip's frame `of`), so he leaves his
stand and comes back to it without a jump; then flinch.py's channels throw the body on top of that, and the hands go where
they are put. Curves are flinch.py's ({frame: value}). Besides its channels:
  l_f, r_f (forward), l_o, r_o (away from him), l_u, r_u (up): a hand from its shoulder, in arm's lengths
  l_on, r_on: how much of that it takes (0: where the clip has it)
  l_e, r_e: the elbow, 0 out, down and behind, 1 out, up and before him (a cocked arm: the fist behind the head)
The game holds him at frame `gather` until the blow, then plays on at 30 a second; at `land` the hand is on the hero
(monster_types.gd BITES).
"""
import math

from mathutils import Matrix, Vector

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


def beast(rig, kind, i):
    """Frame i of the blow on the mudeater's rig, by its handles (flinch.HANDLES)."""
    import bpy
    from render_chars import reset_pose, set_action
    c, h, pb = globals()[kind.upper()], flinch.HANDLES[kind], rig.pose.bones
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
    for s, (hand, elbow, arm) in h["hands"].items():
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
