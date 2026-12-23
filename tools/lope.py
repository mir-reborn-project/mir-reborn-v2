"""The hero's loping jog (owner, 2026-12-23: "Loping jog?", then "make a draft"): a clip built in code on the
mannequin's rig, for tools/render_chars.py to play like any of the library's own.

Why: the library's Jog_Fwd_Loop is a sprint. Its planted foot passes under the body at 7.3 m/s, its hips bounce 23 cm
and it leans 24 degrees; the hero covers the ground at 3.75 m/s (main.gd STEP_TIME), so his feet slid. Here the planted
foot moves back at exactly the hero's speed when the clip plays at FPS, about 150 steps a minute, with 15 cm of bounce.

How: hips, back, head and arms are half the jog and half the walk at the same moment of the stride; the legs are solved
from a path for each foot (planted flat, rolled off the ball, swung through low). 22 frames, as the jog has.

    python3 tools/lope.py        # prints the clip's numbers: the feet against the ground, knees, bounce
"""
import math

import bpy      # first: it brings mathutils
import numpy as np
from mathutils import Matrix, Vector

NAME = "Lope_Loop"
FRAMES = 22
FPS = 27.0              # main.gd HERO_RUN_FPS
SPEED = 1.05 / 0.28     # m/s: a tile's edge over main.gd STEP_TIME
STEP = SPEED / FPS      # m the ground passes in one frame

LAND, OFF = 0.43, -0.30         # m ahead of the hips the ball of the foot lands, and where it leaves the ground
STANCE = (LAND - OFF) / STEP    # frames a foot is down (about 5 of 22: both feet are off the ground in between)
HIPS = 0.885                    # m: the hips' height as a foot lands and as it leaves the ground
SHOW = 1.3                      # the bounce over what gravity gives (12 cm), so it reads at 88 px (owner: "doesnt move up and down with each step")
NOD = 3.0                       # degrees the back dips as he lands, and lifts as he flies
SWAY = 0.0                      # m towards the foot that is down: from the side, sway hides every other step's bounce
WALK = 0.5                      # how much of the walk is in the back and arms
ELBOW = (78.0, 0.25)            # degrees an elbow is bent at least, and how much of any more is kept: hands low by the belt
TRACK = (0.055, 0.085)          # m from the middle line: a planted foot, a swinging one
JOG0, WALK0 = 0.7, 0.0          # the frame of each library clip where the left foot lands

BALL = (0.149, -0.089)          # from the ankle to the ball of the foot, standing (the mannequin's rest)
HEEL = (-0.05, -0.104)
GROUND = 0.015                  # the ball joint's height, standing


def _turn(v, deg):
    """`v` (forward, up) turned heel-up by deg about the ankle's side axis."""
    a = -math.radians(deg)
    return (v[0] * math.cos(a) - v[1] * math.sin(a), v[0] * math.sin(a) + v[1] * math.cos(a))


def _pitch_down(u):
    """Heel-up degrees over the stance (u 0..1): lands a little toe-up, flat by a sixth, rolls off the ball."""
    if u < 0.16:
        return -9.0 * (1.0 - u / 0.16)
    x = max(0.0, (u - 0.42) / 0.58)
    return 52.0 * x ** 1.7


def _planted(t):
    """Ankle (forward, up) and pitch, t frames after landing."""
    u = t / STANCE
    p = _pitch_down(u)
    ball = LAND - STEP * t
    if p >= 0.0:
        b = _turn(BALL, p)
        return ball - b[0], GROUND - b[1], p
    h = _turn(HEEL, p)                       # toe-up: it stands on its heel
    return ball - BALL[0] + HEEL[0] - h[0], -h[1], p


def _spline(t, v, v0, v1):
    """A cubic through (t, v) that starts and ends at the slopes v0 and v1 (numpy only: scipy is not on the render machines)."""
    n, h = len(t), np.diff(t)
    A, r = np.zeros((n, n)), np.zeros(n)
    A[0, 0] = A[-1, -1] = 1.0
    r[0], r[-1] = v0, v1
    for i in range(1, n - 1):
        A[i, i - 1:i + 2] = h[i], 2 * (h[i - 1] + h[i]), h[i - 1]
        r[i] = 3 * (h[i] * (v[i] - v[i - 1]) / h[i - 1] + h[i - 1] * (v[i + 1] - v[i]) / h[i])
    m = np.linalg.solve(A, r)

    def at(x):
        i = min(max(int(np.searchsorted(t, x)) - 1, 0), n - 2)
        q = (x - t[i]) / h[i]
        return ((1 + 2 * q) * (1 - q) ** 2 * v[i] + q * (1 - q) ** 2 * h[i] * m[i]
                + q * q * (3 - 2 * q) * v[i + 1] + q * q * (q - 1) * h[i] * m[i + 1])
    return at


def _swing():
    e = 1e-3
    a, a1, b, b1 = _planted(STANCE), _planted(STANCE - e), _planted(0.0), _planted(e)
    n = FRAMES - STANCE
    u = np.array([0.0, 0.2, 0.4, 0.6, 0.8, 0.92, 1.0])
    x = [a[0], -0.435, -0.26, 0.08, 0.35, 0.39, b[0]]
    z = [a[1], 0.35, 0.41, 0.335, 0.235, 0.168, b[1]]
    p = [a[2], 84.0, 84.0, 46.0, 2.0, -9.0, b[2]]
    out = []
    for k, v in enumerate((x, z, p)):
        out.append(_spline(u * n, v, (a[k] - a1[k]) / e, (b1[k] - b[k]) / e))
    return out


SWING = _swing()


def foot(t):
    """Ankle (forward, up), heel-up pitch, toe pitch and track of a foot t frames after it landed."""
    t %= FRAMES
    if t <= STANCE:
        x, z, p = _planted(t)
        return x, z, p, min(p, 0.0), TRACK[0]
    s = t - STANCE
    x, z, p = (float(c(s)) for c in SWING)
    u = s / (FRAMES - STANCE)
    ease = lambda q: q * q * (3 - 2 * q)
    loose = ease(min(1.0, u / 0.25))         # the toes straighten as the foot leaves the ground
    return x, z, p, p * loose, TRACK[0] + (TRACK[1] - TRACK[0]) * math.sin(math.pi * u)


def bounce(t):
    """Metres the hips are above HIPS, t frames after a foot landed: they sink on the leg and are thrown up off it, then fall
    freely until the other foot lands (so the time with both feet off the ground sets the height)."""
    t %= FRAMES / 2
    fly = (FRAMES / 2 - STANCE) / FPS
    v = 9.81 * fly / 2
    if t <= STANCE:
        return -SHOW * v * (STANCE / FPS) / math.pi * math.sin(math.pi * t / STANCE)
    s = (t - STANCE) / FPS
    return SHOW * (v * s - 9.81 * s * s / 2)


def _basis(d, side):
    """Axes from a bone's direction and the leg's side axis."""
    d = d.normalized()
    n = (side - d * side.dot(d)).normalized()
    return Matrix((d, n, d.cross(n))).transposed()


def lope_action(rig):
    """Makes the clip on the mannequin's rig (render_chars.setup_scene) and returns its action."""
    from render_chars import pin_root, set_action
    sc = bpy.context.scene
    bones = rig.pose.bones
    rest = {b.name: b.matrix_local.copy() for b in rig.data.bones}
    toe = rig.data.bones["DEF-toe.L"]
    fwd = toe.tail_local - toe.head_local
    up = rig.matrix_world.to_3x3().inverted() @ Vector((0, 0, 1))
    up.normalize()
    fwd = (fwd - up * fwd.dot(up)).normalized()
    right = fwd.cross(up)
    legs = [p + s for s in (".L", ".R") for p in ("DEF-thigh", "DEF-shin", "DEF-foot", "DEF-toe")]

    def sample(clip, frame):
        set_action(rig, clip)
        n = bpy.data.actions[clip].frame_range[1]
        frame %= n
        sc.frame_set(int(frame), subframe=frame - int(frame))
        pin_root(rig)
        return {b.name: b.matrix_basis.decompose() for b in bones}

    jog = [sample("Jog_Fwd_Loop", JOG0 + 22.0 * i / FRAMES) for i in range(FRAMES)]
    walk = [sample("Walk_Loop", WALK0 + 32.0 * i / FRAMES) for i in range(FRAMES)]
    act = bpy.data.actions.new(NAME)
    act.use_fake_user = True
    rig.animation_data.action = None
    prev = {}
    report = []
    for i in range(FRAMES + 1):
        k = i % FRAMES
        for b in bones:
            b.rotation_mode = "QUATERNION"
            b.matrix_basis = Matrix.LocRotScale(jog[k][b.name][0].lerp(walk[k][b.name][0], WALK),
                                                jog[k][b.name][1].slerp(walk[k][b.name][1], WALK), None)
        bpy.context.view_layer.update()
        mid = STANCE / 2
        hips = bones["DEF-hips"]
        m = hips.matrix.copy()
        rise = bounce(k)
        x = -SWAY * math.cos(2 * math.pi * (k - mid) / FRAMES)       # left foot down: to the left
        m.translation = up * (HIPS + rise) + right * x
        hips.matrix = m
        bpy.context.view_layer.update()
        low = rig.pose.bones["DEF-spine.001"]
        m = low.matrix.copy()
        at = m.translation.copy()
        m = Matrix.Rotation(math.radians(NOD * -rise / 0.08), 4, up.cross(fwd)) @ m
        m.translation = at
        low.matrix = m
        bpy.context.view_layer.update()
        for s in (".L", ".R"):
            arm, fore = bones["DEF-upper_arm" + s], bones["DEF-forearm" + s]
            a, b = arm.y_axis.normalized(), fore.y_axis.normalized()
            bent = math.degrees(a.angle(b))
            more = ELBOW[0] + ELBOW[1] * bent - bent
            if more > 0.0:
                m = fore.matrix.copy()
                at = m.translation.copy()
                m = Matrix.Rotation(math.radians(more), 4, a.cross(b).normalized()) @ m
                m.translation = at
                fore.matrix = m
                bpy.context.view_layer.update()
        row = [k]
        for s, side, t in ((".L", -1.0, k), (".R", 1.0, k + FRAMES / 2)):
            ax, az, pitch, tpitch, track = foot(t)
            if t % FRAMES > STANCE:
                az += max(0.0, rise) * 0.9       # in the air the feet go up with him
            ankle = fwd * ax + up * az + right * side * track
            hip = bones["DEF-thigh" + s].matrix.translation.copy()
            l1, l2 = rig.data.bones["DEF-thigh" + s].length, rig.data.bones["DEF-shin" + s].length
            to = ankle - hip
            d = min(to.length, (l1 + l2) * 0.998)
            to.normalize()
            ankle = hip + to * d
            bend = (fwd + right * side * 0.08)                      # knees forward, a little out
            bend = (bend - to * bend.dot(to)).normalized()
            c = (l1 * l1 + d * d - l2 * l2) / (2 * l1 * d)
            knee = hip + to * (l1 * c) + bend * (l1 * math.sqrt(max(0.0, 1 - c * c)))
            hinge = right
            flat = lambda deg: (fwd * math.cos(math.radians(deg)) - up * math.sin(math.radians(deg)))
            rest_dir = {n: (rig.data.bones[n + s].tail_local - rig.data.bones[n + s].head_local)
                        for n in ("DEF-thigh", "DEF-shin", "DEF-foot", "DEF-toe")}
            fdir = rest_dir["DEF-foot"].normalized()
            rest_foot = math.degrees(math.atan2(-fdir.dot(up), fdir.dot(fwd)))
            for n, at, dr in (("DEF-thigh", hip, knee - hip), ("DEF-shin", knee, ankle - knee),
                              ("DEF-foot", ankle, flat(rest_foot + pitch)), ("DEF-toe", None, flat(tpitch))):
                b = bones[n + s]
                rot = _basis(dr, hinge) @ _basis(rest_dir[n], hinge).inverted() @ rest[n + s].to_3x3()
                mm = rot.to_4x4()
                mm.translation = b.matrix.translation if at is None else at
                b.matrix = mm
                bpy.context.view_layer.update()
            ball = bones["DEF-foot" + s].tail
            row += [ax, az, ball.dot(fwd), ball.dot(up), math.degrees(math.pi - math.acos(max(-1, min(1, (l1 * l1 + l2 * l2 - d * d) / (2 * l1 * l2)))))]
        rig.animation_data.action = act
        for b in bones:
            q = b.rotation_quaternion
            if b.name in prev and prev[b.name].dot(q) < 0:
                b.rotation_quaternion = -q
            prev[b.name] = b.rotation_quaternion.copy()
            b.keyframe_insert("rotation_quaternion", frame=i)
            b.keyframe_insert("location", frame=i)
        rig.animation_data.action = None
        report.append(row)
    set_action(rig, NAME)
    act["report"] = [float(v) for r in report for v in r]
    return act


if __name__ == "__main__":
    import os
    import sys
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import render_chars as rc
    rc.fetch_ual()
    rig, _ = rc.setup_scene()
    act = lope_action(rig)
    r = np.array(list(act["report"])).reshape(-1, 11)
    print("%.2f m/s at %g fps: %.0f steps a minute, a foot down %.1f of %d frames, %.3f m a frame" % (
        SPEED, FPS, 120.0 * FPS / FRAMES, STANCE, FRAMES, STEP))
    print(" f | left ankle x z, ball x z, knee bent | right the same")
    for row in r:
        print("%2d | %+.3f %.3f  %+.3f %.3f  %4.0f | %+.3f %.3f  %+.3f %.3f  %4.0f" % tuple(row))
