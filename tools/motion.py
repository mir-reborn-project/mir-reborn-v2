"""Each class moves its own way (T193): a run and a stand for the Sellsword, the Ashcaller and the Saltbinder, on their own builds.
An investigation: nothing here goes into the game, no file of the game's is written.

Every source gives the same thing, how far each bone is turned from the rig's rest (`D`, 3x3, armature space: ahead is -Y, his left
+X, up +Z) and where the hips are, so they can be measured alike and drawn on the same man:
  library(rig, src, clip)  today's: Quaternius' clip; "Lope_Loop" is tools/lope.py's draft
  captured(take)           a real jog, CMU's motion capture (BVH; CMU sets no restriction on its use), looped and set to the hero's speed
  STYLES + figure()        made in code: a class's numbers -> one dict of angles, feet and hands a moment -> the body
The feet: a planted ball of the foot moves back at the ground's own speed (SPEED), the legs reach it by two-bone IK. What hangs
(a coat's skirts, charms, a belt's end) is a small cloth of points and lengths (`Hang`), run until it repeats.

    python3 tools/motion.py --measure                                   # the numbers of every source side by side (20 s, no picture)
    python3 tools/motion.py <out dir> <name,name> <Run|Idle|Start|Stop> [dirs] [samples]    # sheets laid out as sprites/ is, read by `strips`
    python3 tools/motion.py --film <out dir> <plaza.png> <to.mp4> [pictures]     # the film, or only some of its pictures
    python3 tools/motion.py --stills <out dir> <plaza.png> <to.jpg>              # one sheet of stills
    python3 tools/motion.py --strips <out dir> <name,name> <Run|Idle> [dir]      # motion_check.py's numbers and strips of them
Names: today, lope, captured, coded (the Sellsword's jog four ways, one body), sellsword, ashcaller, saltbinder, ashcaller_plain, and
<class>_old (today's clip on the same clothes). MOCAP: where CMU's data lies (github.com/una-dinosauria/cmu-mocap).
"""
import json
import math
import os
import sys

import bpy      # first: it brings mathutils
import numpy as np
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
MOCAP = os.environ.get("MOCAP", "/home/user/una-dinosauria/cmu-mocap/data")
TAKE = "35_21"              # "run/jog": 3.74 m/s, 171 steps a minute; the hero 3.75 and 164
FPS, SPEED = 30.0, 1.05 / 0.28          # main.gd HERO_RUN_FPS and STEP_TIME: pictures and metres a second
STAND_FPS = 15.0
FRAME, FEET = 200, 144      # px of a raw frame and where the feet are (trimmed when packed)
MAIN = ["pelvis", "spine_01", "spine_02", "spine_03", "neck_01", "Head"] + [b + s for s in ("_l", "_r") for b in (
    "clavicle", "upperarm", "lowerarm", "hand", "thigh", "calf", "foot", "ball")]


def rx(a): a = math.radians(a); c, s = math.cos(a), math.sin(a); return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])      # + bows ahead
def ry(a): a = math.radians(a); c, s = math.cos(a), math.sin(a); return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])      # + leans to his left
def rz(a): a = math.radians(a); c, s = math.cos(a), math.sin(a); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])      # + turns to his left
def unit(v): return v / max(np.linalg.norm(v), 1e-9)


def angles(D):
    """(yaw, lean to his left, bow ahead) of a turned body part, degrees."""
    f, u = D @ np.array([0, -1, 0]), D @ np.array([0, 0, 1])
    yaw = math.degrees(math.atan2(f[0], -f[1]))
    u = rz(-yaw) @ u
    return yaw, math.degrees(math.atan2(u[0], u[2])), math.degrees(math.atan2(-u[1], u[2]))


# ------------------------------------------------------------------ the man

class Man:
    """A hero of render_chars.setup_ue, posed by turns from his rest."""

    def __init__(self, rig):
        self.rig = rig
        self.rest_again()

    def rest_again(self):
        self.k = self.rig.scale.x
        self.bones = [b.name for b in self.rig.data.bones]          # parents first
        self.up = {b.name: b.parent.name if b.parent else None for b in self.rig.data.bones}
        self.M0 = {b.name: np.array(b.matrix_local) for b in self.rig.data.bones}
        self.at0 = {n: m[:3, 3] for n, m in self.M0.items()}
        L = lambda a, b: np.linalg.norm(self.at0[a] - self.at0[b])
        self.leg = (L("thigh_l", "calf_l"), L("calf_l", "foot_l"))
        self.sole = self.at0["ball_l"][2]

    def joints(self, D, hips):
        """Where every bone's head is, `D` filled for the bones it does not name (they follow their parent)."""
        P = {}
        for n in self.bones:
            p = self.up[n]
            if p is None:
                P[n], D[n] = self.at0[n], np.eye(3)
                continue
            D.setdefault(n, D[p])
            P[n] = np.array(hips) if n == "pelvis" else P[p] + D[p] @ (self.at0[n] - self.at0[p])
        return P

    def put(self, D, hips):
        P, M = self.joints(D, hips), {}
        for n in self.bones:
            m = np.eye(4)
            m[:3, :3], m[:3, 3] = D[n] @ self.M0[n][:3, :3], P[n]
            M[n], p = m, self.up[n]
            local = m if p is None else M[p] @ np.linalg.inv(self.M0[p]) @ self.M0[n]
            if p is None:
                local = self.M0[n]
            self.rig.pose.bones[n].matrix_basis = Matrix((np.linalg.inv(local) @ m).tolist())
        bpy.context.view_layer.update()
        return P

    def legs(self, D, hips, feet, knee=0.10):
        """Two-bone IK. `feet`: side -> (ankle, foot's D, toes' D); returns how far short a leg fell (armature units)."""
        short = 0.0
        for s, out in (("l", 1.0), ("r", -1.0)):
            ankle, Df, Dt = feet[s]
            hip = np.array(hips) + D["pelvis"] @ (self.at0["thigh_" + s] - self.at0["pelvis"])
            a, b = self.leg
            to, full = ankle - hip, (a + b) * 0.9985
            d = min(np.linalg.norm(to), full)
            short = max(short, np.linalg.norm(to) - d)
            w = unit(to)
            toes = Df @ np.array([0, -1, 0])
            pole = unit(np.array([toes[0] * 0.7, toes[1], 0])) + np.array([out * knee, 0, 0])
            pole = unit(pole - w * (pole @ w))
            c = (a * a + d * d - b * b) / (2 * a * d)
            kn = hip + w * a * c + pole * a * math.sqrt(max(0.0, 1 - c * c))
            side = np.cross(w, pole)
            for n, m, p, q in (("thigh_", "calf_", hip, kn), ("calf_", "foot_", kn, hip + w * d)):
                D[n + s] = basis(q - p, side) @ basis(self.at0[m + s] - self.at0[n + s], np.array([-1.0, 0, 0])).T
            D["foot_" + s], D["ball_" + s] = Df, Dt
        return short


def basis(d, side):
    d = unit(d)
    n = unit(side - d * (side @ d))
    return np.stack([d, n, np.cross(d, n)], 1)


# ------------------------------------------------------------------ made in code

def wave(p, mean, *amps):
    """mean + for each (k, size, where it peaks): size * cos(2 pi k (p - peak)); p and the peaks in cycles."""
    return mean + sum(a * math.cos(2 * math.pi * k * (p - q)) for k, a, q in amps)


# The left foot lands at 0, the right at half. Lengths in metres, turns in degrees. What each number does: `run` below. RUN's own are a real
# jogger's (`captured`'s first two harmonics and foot path, 2026-12-28): his hips turn WITH his chest, less and later, not against it as a walker's.
RUN = {"n": 22, "duty": 0.275, "land": 0.375, "hips": 0.925, "bounce": 0.039, "uneven": 0.05, "sway": 0.010, "track": 0.055, "toes": 5, "kick": 1.0,
       "lean": 11, "nod": 3.0, "hip_turn": 6, "hip_drop": 4, "chest_turn": 19, "chest_roll": 4.5, "curl": 3, "lag": 0.045, "look": -3, "head_nod": 2.5, "neck": 0,
       "shrug": 0, "arm": 22, "arm_back": -12, "wide": 11, "across": 20, "elbow": 94, "elbow_sw": 10, "wrist": 12, "fist": 70,
       "l": {}, "r": {}}
STYLES = {
    # the Sellsword's jog in code: the same man and pace as today's clip, its causes of stiffness mended
    "coded": {"run": {"l": {"arm": 27}, "r": {"arm": 19, "elbow": 84, "steady": 0.75}}},
    # heavy and planted: low, wide, shoulders rolling over each foot, the blade low and out behind him
    "sellsword": {
        "run": {"duty": 0.315, "land": 0.40, "hips": 0.888, "bounce": 0.031, "uneven": 0.05, "sway": 0.034, "track": 0.105, "toes": 10, "kick": 0.88,
                "lean": 12, "nod": 3.6, "hip_turn": 7, "hip_drop": 5.5, "chest_turn": 21, "chest_roll": 8.0, "curl": 6, "lag": 0.06, "head_nod": 3.6, "neck": 4,
                "l": {"arm": 28, "arm_back": -6, "wide": 24, "across": 26, "elbow": 80, "elbow_sw": 18, "wrist": 14},
                "r": {"arm": 10, "arm_back": -20, "wide": 22, "across": -10, "elbow": 30, "elbow_sw": 7, "wrist": 6, "twist": -175, "cock": 14, "steady": 0.86}},
        "stand": {"hips": 0.875, "apart": 0.205, "toes": 20, "stagger": 0.07, "shift": 0.030, "breath": 2.6, "lean": 6, "turn": -9, "curl": 5, "neck": 3, "shrug": 3,
                  "l": {"arm": 4, "wide": 26, "across": 30, "elbow": 38}, "r": {"arm": 4, "wide": 24, "across": -10, "elbow": 20, "twist": -28, "cock": 42}}},
    # upright and light: short quick steps, the left hand held out before him as if it burned
    "ashcaller": {
        "run": {"n": 18, "duty": 0.27, "land": 0.30, "hips": 0.94, "bounce": 0.038, "uneven": 0.04, "sway": 0.006, "track": 0.035, "toes": 3, "kick": 1.08,
                "lean": 3, "nod": 3.0, "hip_turn": 6, "hip_drop": 3, "chest_turn": 14, "chest_roll": 4, "curl": -2, "lag": 0.06, "look": -1, "head_nod": 3.2, "chest_yaw": -10,
                "l": {"arm": 9, "arm_back": 9, "wide": 26, "across": -6, "elbow": 90, "elbow_sw": 11, "wrist": 15, "twist": -88, "cock": 0, "fist": 18, "bend": -34},
                "r": {"arm": 22, "arm_back": -14, "wide": 12, "across": 18, "elbow": 72, "elbow_sw": 16, "wrist": 16, "fist": 40}},
        "stand": {"hips": 0.93, "apart": 0.095, "toes": 12, "stagger": 0.08, "shift": 0.034, "breath": 2.4, "lean": -1, "turn": -14, "curl": -3, "neck": 0, "hip_out": 0.03,
                  "l": {"arm": 14, "wide": 26, "across": -6, "elbow": 86, "twist": -88, "fist": 14, "bend": -30, "float": 6, "stir": 9}, "r": {"arm": -5, "wide": 13, "across": 12, "elbow": 20, "fist": 40}}},
    # stooped and smooth: the head forward and level, hardly rising, the hands kept in, the blade held low before him
    "saltbinder": {
        "run": {"n": 19, "duty": 0.365, "land": 0.41, "hips": 0.855, "bounce": 0.017, "uneven": 0.0, "sway": 0.012, "track": 0.055, "toes": 9, "kick": 0.58,
                "lean": 14, "nod": 1.5, "hip_turn": -8, "hip_drop": 3, "chest_turn": 14, "chest_roll": 4, "curl": 17, "lag": 0.07, "look": -4, "head_nod": 1.5, "neck": 14, "shrug": 9,
                "l": {"arm": 13, "arm_back": 8, "wide": 10, "across": 40, "elbow": 88, "elbow_sw": 9, "wrist": 12, "fist": 50},
                "r": {"arm": 13, "arm_back": 2, "wide": 19, "across": 2, "elbow": 38, "elbow_sw": 8, "wrist": 6, "cock": 26, "steady": 0.86}},
        "stand": {"hips": 0.86, "apart": 0.125, "toes": 16, "stagger": 0.06, "shift": 0.032, "breath": 2.4, "lean": 15, "turn": 6, "curl": 24, "neck": 15, "shrug": 9,
                  "l": {"arm": 20, "wide": 12, "across": 44, "elbow": 86, "fist": 50, "float": 3}, "r": {"arm": 8, "wide": 16, "across": 4, "elbow": 30, "cock": 52}}},
}
STYLES["ashcaller_plain"] = STYLES["ashcaller"]
STAND = {"n": 36, "hips": 0.90, "apart": 0.12, "toes": 10, "stagger": 0.05, "shift": 0.02, "breath": 2, "lean": 2, "turn": 0, "curl": 0, "neck": 0, "shrug": 0, "hip_out": 0.0, "look": 0}
ARM = {"arm": 0, "arm_back": 0, "wide": 10, "across": 10, "elbow": 20, "elbow_sw": 0, "wrist": 0, "twist": 0, "cock": 0, "fist": 72, "bend": 0, "float": 4, "stir": 0, "steady": 0}


def look_up(name, clip):
    s = dict(RUN if clip == "Run" else STAND)
    own = STYLES[name].get("run" if clip == "Run" else "stand", {})
    s.update({k: v for k, v in own.items() if k not in "lr"})
    for side in "lr":
        s[side] = {**ARM, **{k: s[k] for k in ARM if k in s}, **own.get(side, {})}
    return s


def foot_path(s, p, man):
    """The ankle (ahead, up; metres) from under the hips, the heel's lift and the toes' (degrees), at `p` after the foot lands."""
    n, duty = s["n"], s["duty"]
    stride = SPEED * n / FPS
    ball = man.at0["ball_l"] - man.at0["foot_l"]
    ball, low = np.array([-ball[1], ball[2]]) * man.k, man.sole * man.k
    heel = np.array([-0.05, -0.104]) * 0.9

    def turn(v, deg):
        a = -math.radians(deg)
        return np.array([v[0] * math.cos(a) - v[1] * math.sin(a), v[0] * math.sin(a) + v[1] * math.cos(a)])

    def down(q):        # planted: lands on the heel, flat by a fifth, rolls off the ball
        u = q / duty
        pitch = -11.0 * (1 - u / 0.18) if u < 0.18 else 50.0 * max(0.0, (u - 0.45) / 0.55) ** 1.6
        at = s["land"] - stride * q
        if pitch >= 0:
            b = turn(ball, pitch)
            return np.array([at - b[0], low - b[1], pitch])
        h = turn(heel, pitch)
        return np.array([at - ball[0] + heel[0] - h[0], low - ball[1] + heel[1] - h[1], pitch])
    p %= 1.0
    if p <= duty:
        x, z, pitch = down(p)
        return x, z, pitch, min(pitch, 0.0)
    e, up = 1e-4, 1.0 - duty
    a, b = down(duty), down(0.0)
    va, vb = (a - down(duty - e)) / e, (down(e) - b) / e
    k, stand_z = s["kick"], man.at0["foot_l"][2] * man.k        # the way of a real jogger's ankle through the air, higher or lower by `kick`
    ts = np.array([0, 0.1, 0.22, 0.345, 0.47, 0.595, 0.72, 0.845, 0.93, 1.0])
    xs = [a[0], a[0] * 1.20, a[0] * 1.35, a[0] * 1.13, a[0] * 0.67, a[0] * 0.2, b[0] * 0.4, b[0] * 1.02, b[0] * 1.10, b[0]]
    zs = [a[1]] + [stand_z + v * k for v in (0.15 / k ** 0.5, 0.265, 0.355, 0.335, 0.25, 0.135)] + [stand_z + 0.062, stand_z + 0.04, b[1]]
    ps = [a[2], 67, 75 * k ** 0.5, 72 * k ** 0.5, 78 * k ** 0.5, 63 * k, 30 * k, 1, -8, b[2]]
    u = (p - duty) / up
    x, z, pitch = (spline(ts, v, va[i] * up, vb[i] * up, u) for i, v in enumerate((xs, zs, ps)))
    return x, z, pitch, pitch * min(1.0, u / 0.25)


def spline(t, v, v0, v1, x):
    n, h = len(t), np.diff(t)
    A, r = np.eye(n), np.zeros(n)
    r[0], r[-1] = v0, v1
    for i in range(1, n - 1):
        A[i, i - 1:i + 2] = h[i], 2 * (h[i - 1] + h[i]), h[i - 1]
        r[i] = 3 * (h[i] * (v[i] - v[i - 1]) / h[i - 1] + h[i - 1] * (v[i + 1] - v[i]) / h[i])
    m = np.linalg.solve(A, r)
    i = min(max(int(np.searchsorted(t, x)) - 1, 0), n - 2)
    q = (x - t[i]) / h[i]
    return ((1 + 2 * q) * (1 - q) ** 2 * v[i] + q * (1 - q) ** 2 * h[i] * m[i] + q * q * (3 - 2 * q) * v[i + 1] + q * q * (q - 1) * h[i] * m[i + 1])


def run(s, p, man):
    """The run at `p`: one flat dict. The hips turn with the chest and drop on the side in the air; the chest rolls the other way, later;
    the arms later still, then the forearms and the fists. `uneven`: how much more he drops on the left foot than on the right."""
    lag, mid = s["lag"], s["duty"] / 2
    q = {"hip_x": s["sway"] * math.cos(2 * math.pi * (p - mid)), "hip_y": 0.0,
         "hip_z": s["hips"] - s["bounce"] * (math.cos(4 * math.pi * (p - mid)) + s["uneven"] * math.cos(2 * math.pi * (p - mid))),
         "hip_yaw": s["hip_turn"] * math.cos(2 * math.pi * (p - 0.04)), "hip_roll": -s["hip_drop"] * math.cos(2 * math.pi * (p - mid)),
         "hip_bow": s["lean"] * 0.45,
         "yaw": s.get("chest_yaw", 0) + s["chest_turn"] * math.cos(2 * math.pi * (p - lag)), "roll": s["chest_roll"] * math.cos(2 * math.pi * (p - mid - lag)),
         "bow": s["lean"] + s["curl"] + s["nod"] * (math.cos(4 * math.pi * (p - mid - lag * 1.5)) + s["uneven"] * math.cos(2 * math.pi * (p - mid - lag * 1.5)))}
    q["head_yaw"] = 0.18 * q["yaw"] * (1 if "chest_yaw" not in s else 0.5)
    q["head_roll"] = 0.25 * s["chest_roll"] * math.cos(2 * math.pi * (p - mid - 2 * lag))
    q["head_bow"] = s["look"] + s["head_nod"] * math.cos(4 * math.pi * (p - mid - lag * 2.6))
    q["neck"], q["shrug"] = s["neck"], s["shrug"]
    for side, sign, at in (("l", 1.0, 0.0), ("r", -1.0, 0.5)):
        x, z, pitch, toe = foot_path(s, p - at, man)
        air = max(0.0, q["hip_z"] - s["hips"]) if (p - at) % 1.0 > s["duty"] else 0.0
        q.update({"f_%s_x" % side: sign * s["track"], "f_%s_y" % side: -x, "f_%s_z" % side: z + 0.7 * air, "f_%s_pitch" % side: pitch, "f_%s_toe" % side: toe,
                  "f_%s_yaw" % side: sign * s["toes"]})
        a, half = s[side], 0.5 + at        # an arm is furthest ahead as the other foot lands
        sw = lambda late: math.cos(2 * math.pi * (p - half - late))
        q.update({"a_%s_sw" % side: a["arm_back"] + a["arm"] * sw(lag), "a_%s_wide" % side: a["wide"] - 0.12 * a["arm"] * sw(lag),
                  "a_%s_across" % side: a["across"] * (1 + 0.35 * sw(lag * 1.6)), "a_%s_elbow" % side: a["elbow"] + a["elbow_sw"] * sw(lag * 2.2),
                  "a_%s_wrist" % side: a["bend"] + a["wrist"] * sw(lag * 4.5 + 0.12), "a_%s_twist" % side: a["twist"], "a_%s_cock" % side: a["cock"] + 0.7 * a["wrist"] * sw(lag * 4.5 + 0.12),
                  "a_%s_fist" % side: a["fist"], "a_%s_up" % side: s["shrug"] + 4 * math.cos(4 * math.pi * (p - mid - lag * 2))})
    return q


def stand(s, p, man):
    """The stand: a breath a loop (in faster than out), the weight carried slowly from one foot to the other, the head and hands after."""
    breath = lambda late=0.0: math.cos(2 * math.pi * (p - 0.36 - late) + 0.45 * math.sin(2 * math.pi * (p - 0.36 - late)))
    side = lambda late=0.0: math.cos(2 * math.pi * (p - 0.05 - late))
    b, w = s["breath"], s["shift"]
    q = {"hip_x": w * side() + s["hip_out"], "hip_y": 0.0, "hip_z": s["hips"] + 0.0035 * b * breath(-0.05) - 0.006 * side() ** 2, "hip_yaw": s["turn"] * 0.6 + 1.2 * side(0.1),
         "hip_roll": -60 * (w * side() + s["hip_out"]), "hip_bow": s["lean"] * 0.4, "yaw": s["turn"] + 2.2 * side(0.16), "roll": 45 * (w * side(0.10) + s["hip_out"]),
         "bow": s["lean"] + s["curl"] - b * breath(), "head_yaw": 0.25 * s["turn"] + 2.5 * side(0.25), "head_roll": 1.5 * side(0.2), "head_bow": s["look"] + 0.8 * b * breath(0.12),
         "neck": s["neck"], "shrug": s["shrug"]}
    foot = man.at0["foot_l"][2] * man.k
    for sd, sign in (("l", 1.0), ("r", -1.0)):
        a = s[sd]
        q.update({"f_%s_x" % sd: sign * s["apart"], "f_%s_y" % sd: -sign * s["stagger"], "f_%s_z" % sd: foot, "f_%s_pitch" % sd: 0.0, "f_%s_toe" % sd: 0.0, "f_%s_yaw" % sd: sign * s["toes"],
                  "a_%s_sw" % sd: a["arm"] + 0.7 * b * breath(0.1) + a["float"] * side(0.27), "a_%s_wide" % sd: a["wide"] + 0.8 * b * breath(0.06), "a_%s_across" % sd: a["across"],
                  "a_%s_elbow" % sd: a["elbow"] + b * breath(0.18) + a["float"] * breath(0.3), "a_%s_wrist" % sd: a["bend"] + 1.8 * b * breath(0.28) + a["stir"] * math.cos(4 * math.pi * (p - 0.1)), "a_%s_twist" % sd: a["twist"],
                  "a_%s_cock" % sd: a["cock"] + 1.6 * b * breath(0.3), "a_%s_fist" % sd: a["fist"] + a["stir"] * (1 + math.cos(4 * math.pi * (p - 0.22))), "a_%s_up" % sd: s["shrug"] + 1.6 * b * breath(0.02)})
    return q


def change(name, clip, man):
    """From the stand into the run (Start, 5 frames) and out of it (Stop, 9): the body goes before the feet, and comes back a little past
    his stand. One foot at a time leaves the ground. It ends where the other clip begins: the run at the left foot's landing, the stand at 0."""
    r, st, stop = look_up(name, "Run"), look_up(name, "Idle"), clip == "Stop"
    ease = lambda u: (lambda v: v * v * (3 - 2 * v))(min(1.0, max(0.0, u)))
    n, out = 9 if stop else 5, []
    for i in range(n):
        u = (i + 1) / (n + 1)
        a, b = (run(r, 0.0, man), stand(st, 0.0, man)) if stop else (stand(st, 0.0, man), run(r, -(1 - u) * 0.12, man))
        q = {}
        for k in a:
            w = ease(u * 1.35) if not k.startswith("f_") else ease((u - 0.42) / 0.55) if k[2] == ("l" if stop else "r") else ease(u / 0.55)
            q[k] = a[k] * (1 - w) + b[k] * w
        hump = math.sin(math.pi * u)
        for s, late in (("l", stop), ("r", not stop)):
            v = min(1.0, max(0.0, (u - 0.42) / 0.55 if late else u / 0.55))
            q["f_%s_z" % s] += (0.07 if stop else 0.03) * math.sin(math.pi * v)
        q["bow"] += (-9 if stop else 7) * hump
        q["hip_z"] -= (0.045 if stop else 0.025) * hump
        q["hip_y"] -= (0.07 if stop else 0.05) * hump
        out.append(figure(man, q))
    return out


def figure(man, q):
    """A dict of `run` or `stand` -> (D, hips): the spine shares out the way from the hips to the chest, the head looks where he goes."""
    k = man.k
    D = {"pelvis": rz(q["hip_yaw"]) @ ry(q["hip_roll"]) @ rx(q["hip_bow"])}
    for n, u in (("spine_01", 0.3), ("spine_02", 0.7), ("spine_03", 1.0)):
        y, r, b = (q["hip_" + c] * (1 - u) + q[c] * u for c in ("yaw", "roll", "bow"))
        D[n] = rz(y) @ ry(r) @ rx(b)
    D["Head"] = rz(q["head_yaw"]) @ ry(q["head_roll"]) @ rx(q["head_bow"])
    D["neck_01"] = rz((q["yaw"] + q["head_yaw"]) / 2) @ ry((q["roll"] + q["head_roll"]) / 2) @ rx((q["bow"] + q["head_bow"]) / 2 + q["neck"])
    chest = D["spine_03"]
    for s, m in (("l", 1.0), ("r", -1.0)):
        g = lambda c: q["a_%s_%s" % (s, c)]
        D["clavicle_" + s] = chest @ ry(-m * g("up"))
        hang = ry(m * 90)                                       # from the rest's arm held out to an arm hung down, the palm in
        arm = rx(-g("sw")) @ ry(-m * g("wide")) @ rz(-m * g("across"))
        D["upperarm_" + s] = chest @ arm @ hang
        D["lowerarm_" + s] = D["upperarm_" + s] @ rz(-m * g("elbow"))
        half = D["lowerarm_" + s] @ rx(g("twist") * 0.5)        # the forearm carries half of the fist's turn
        D["lowerarm_" + s] = half
        D["hand_" + s] = half @ rx(g("twist") * 0.5) @ rz(m * g("cock")) @ ry(m * g("wrist"))
        fist(man, D, s, m, g("fist"))
    hips = np.array([q["hip_x"], q["hip_y"], q["hip_z"]]) / k
    hips = hips + np.array([0, man.at0["pelvis"][1], man.at0["pelvis"][2] - man.at0["thigh_l"][2]])
    feet = {}
    for s in "lr":
        g = lambda c: q["f_%s_%s" % (s, c)]
        turn = rz(g("yaw"))
        ball = man.at0["ball_" + s] - man.at0["foot_" + s]
        at = np.array([g("x"), g("y"), g("z")]) / k + (turn @ ball - ball) * -1.0       # turned out about the ball: it stays on its line
        feet[s] = (at, turn @ rx(g("pitch")), turn @ rx(g("toe")))
    q["short"] = man.legs(D, hips, feet) * k
    return D, hips


def fist(man, D, s, m, deg):
    for n in man.bones:
        if n.endswith("_" + s) and n.split("_")[0] in ("index", "middle", "ring", "pinky"):
            D[n] = D["hand_" + s] @ ry(m * deg * {"01": 0.8, "02": 1.9, "03": 2.4}.get(n.split("_")[1], 2.4))
        elif n.startswith("thumb_") and n.endswith("_" + s):
            D[n] = D["hand_" + s] @ ry(m * deg * 0.5)


# ------------------------------------------------------------------ taken from elsewhere

def library(man, src, clip, n, stop=None):
    """A clip of the first library on the man, as render_chars.retarget puts it there: n moments of one loop."""
    from render_chars import Q_BONES, pin_root, set_action
    act = set_action(src, clip)
    f0, f1 = act.frame_range
    rest = {b.name: np.array(b.matrix_local) for b in src.data.bones}
    tall = man.at0["pelvis"][2] / rest["DEF-hips"][2, 3]
    out = []
    for i in range(n):
        t = f0 + (f1 - f0) * i / n
        bpy.context.scene.frame_set(int(t), subframe=t - int(t))
        pin_root(src)
        D = {q: np.array(src.pose.bones[d].matrix)[:3, :3] @ rest[d][:3, :3].T for d, q in Q_BONES.items()}
        D = {q: v / np.cbrt(np.linalg.det(v)) for q, v in D.items()}
        hips = man.at0["pelvis"] + (np.array(src.pose.bones["DEF-hips"].matrix)[:3, 3] - rest["DEF-hips"][:3, 3]) * tall
        out.append((D, hips))
    return out


BVH_BONES = {"pelvis": "Hips", "spine_01": "LowerBack", "spine_02": "Spine", "spine_03": "Spine1", "neck_01": "Neck", "Head": "Head"}
for _s, _n in (("_l", "Left"), ("_r", "Right")):
    BVH_BONES.update({a + _s: _n + b for a, b in (("clavicle", "Shoulder"), ("upperarm", "Arm"), ("lowerarm", "ForeArm"), ("hand", "Hand"), ("thigh", "UpLeg"),
                                                 ("calf", "Leg"), ("foot", "Foot"), ("ball", "ToeBase"))})


def bvh(path):
    """A BVH file: joint names, each joint's turn (joint, frame, 3, 3) and place, seconds a frame."""
    lines = open(path).read().split("\n")
    names, par, off, ch, st, end = [], [], [], [], [], False
    for i, ln in enumerate(lines):
        w = ln.split()
        if not w:
            continue
        if w[0] in ("ROOT", "JOINT"):
            names.append(w[1]), par.append(st[-1] if st else -1), st.append(len(names) - 1), off.append(None), ch.append([])
        elif w[0] == "End":
            st.append(-9)
        elif w[0] == "OFFSET" and st[-1] != -9:
            off[st[-1]] = [float(v) for v in w[1:4]]
        elif w[0] == "CHANNELS":
            ch[st[-1]] = w[2:]
        elif w[0] == "}":
            st.pop()
        elif w[0] == "MOTION":
            break
    n, dt = int(lines[i + 1].split()[1]), float(lines[i + 2].split()[2])
    X = np.array([[float(v) for v in ln.split()] for ln in lines[i + 3:i + 3 + n]])

    def rot(ax, a):
        a = np.radians(a)
        c, s, o, e = np.cos(a), np.sin(a), np.zeros_like(a), np.ones_like(a)
        m = {"X": [[e, o, o], [o, c, -s], [o, s, c]], "Y": [[c, o, s], [o, e, o], [-s, o, c]], "Z": [[c, -s, o], [s, c, o], [o, o, e]]}[ax]
        return np.moveaxis(np.array(m), 2, 0)
    G, P, k = [], [], 0
    for j in range(len(names)):
        R, T = np.tile(np.eye(3), (n, 1, 1)), np.tile(np.array(off[j]), (n, 1))
        for c in ch[j]:
            if c.endswith("position"):
                T[:, "XYZ".index(c[0])] = X[:, k]
            else:
                R = R @ rot(c[0], X[:, k])
            k += 1
        G.append(R if par[j] < 0 else G[par[j]] @ R)
        P.append(T if par[j] < 0 else P[par[j]] + np.einsum("nij,j->ni", G[par[j]], np.array(off[j])))
    return names, np.array(G), np.array(P), dt


def near(R):
    """The turn nearest to a mix of turns."""
    u, _, v = np.linalg.svd(R)
    return u @ np.diag([1, 1, np.linalg.det(u @ v)]) @ v


def captured(man, take=TAKE, n=22):
    """One stride of a real jog, closed into a loop, his feet kept on the ground at the hero's speed; n moments from the left foot's landing."""
    names, G, P, dt = bvh(os.path.join(MOCAP, "0" + take[:2], take + ".bvh"))
    ix = {a: i for i, a in enumerate(names)}
    C = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0]], float)         # its y up, facing +z; ours z up, facing -y
    D = {b: C @ G[ix[j]] @ G[ix[j]][0].T @ C.T for b, j in BVH_BONES.items()}       # frame 0 is its T pose, as our rest is
    pos = {b: P[ix[j]] @ C.T for b, j in BVH_BONES.items()}
    size = (sum(man.leg)) * man.k / sum(np.linalg.norm(pos[a][0] - pos[b][0]) for a, b in (("thigh_l", "calf_l"), ("calf_l", "foot_l")))
    go = pos["pelvis"][-20] - pos["pelvis"][20]
    head = rz(-math.degrees(math.atan2(go[0], -go[1])))             # he runs straight ahead
    D = {b: head @ v for b, v in D.items()}
    pos = {b: v @ head.T * size for b, v in pos.items()}
    F = len(pos["pelvis"])
    # the stride: from one landing of the left foot to the next (where its ankle is furthest ahead of the hips, less the reach back)
    ahead = -(pos["ball_l"] - pos["pelvis"])[:, 1]
    peaks = [i for i in range(8, F - 8) if ahead[i] == ahead[i - 8:i + 9].max()]
    a, b = peaks[0], peaks[1]
    if a + (b - a) * 1.2 > F - 2:
        a = max(1, a - 6)
    N, blend = b - a, int((b - a) * 0.18)
    v = np.array([0, (pos["pelvis"][b] - pos["pelvis"][a])[1] / N, 0])     # what the ground passes in a frame
    side = pos["pelvis"][a:b, 0].mean()

    def moment(t):
        t = t % N
        i, u = int(t), t - int(t)

        def raw(j, w):
            j = min(j, F - 2)
            return ({c: m[j] * (1 - w) + m[j + 1] * w for c, m in D.items()},
                    {c: m[j] * (1 - w) + m[j + 1] * w - v * (j + w - a) for c, m in pos.items()})
        d, p = raw(a + i, u)
        if t < blend and a + N + i + 1 < F:         # the end runs on into the start
            w = 0.5 - 0.5 * math.cos(math.pi * t / blend)
            d2, p2 = raw(a + N + i, u)
            d, p = {c: d2[c] * (1 - w) + d[c] * w for c in d}, {c: p2[c] * (1 - w) + p[c] * w for c in p}
        base = pos["pelvis"][a, 1]
        return {c: near(m) for c, m in d.items()}, {c: x - np.array([side, base, 0]) for c, x in p.items()}

    raw = [moment(N * i / n) for i in range(n)]
    floor = min(p["ball_" + s][2] for _, p in raw for s in "lr")
    fit = SPEED * n / FPS / (np.linalg.norm(v) * N)         # his stride against ours
    out, path = [], {s: np.array([(-(p["ball_" + s] - p["pelvis"] * np.array([0, 1, 0]))[1] * fit, p["ball_" + s][2] - floor) for _, p in raw]) for s in "lr"}
    step = SPEED / FPS
    for s in "lr":          # a planted foot keeps to the ground's pace exactly
        x, z = path[s].T
        down = np.array([z[i] < 0.045 and abs((x[i - 1] - x[(i + 1) % n]) / 2 - step) < 0.5 * step for i in range(n)])
        runs = [i for i in range(n) if down[i] and not down[i - 1]]
        i0 = max(runs, key=lambda i: next(j for j in range(1, n + 1) if not down[(i + j) % n]))
        m = next(j for j in range(1, n + 1) if not down[(i0 + j) % n])
        idx = [(i0 + j) % n for j in range(m)]
        mid = np.mean([x[i] + step * j for j, i in enumerate(idx)])
        off = [mid - step * j - x[i] for j, i in enumerate(idx)]
        path[s][idx, 0] += off
        rest = n - m
        for j in range(rest):
            w = 0.5 - 0.5 * math.cos(math.pi * (j + 1) / (rest + 1))
            path[s][(i0 + m + j) % n, 0] += off[-1] * (1 - w) + off[0] * w
        path[s][idx, 1] = np.minimum(path[s][idx, 1], 0.012)
    for i, (d, p) in enumerate(raw):
        socket = (p["thigh_l"] + p["thigh_r"]) / 2          # CMU's hip joint lies well above the legs' sockets: ours are told by the sockets
        hips = np.array([socket[0], 0.0, socket[2] - floor + man.sole * man.k]) / man.k
        hips[2] += man.at0["pelvis"][2] - man.at0["thigh_l"][2]
        feet = {}
        for s in "lr":
            ball = np.array([p["ball_" + s][0], -path[s][i, 0], path[s][i, 1] + man.sole * man.k]) / man.k
            feet[s] = (ball - d["foot_" + s] @ (man.at0["ball_" + s] - man.at0["foot_" + s]), d["foot_" + s], d["ball_" + s])
        D1 = {c: m for c, m in d.items() if not c.startswith(("thigh", "calf", "foot", "ball"))}
        man.legs(D1, hips, feet)
        for s, m in (("l", 1.0), ("r", -1.0)):
            fist(man, D1, s, m, 60)
        out.append((D1, hips))
    return out


def poses(man, src, name, clip):
    """The frames of a name's clip: [(D, hips)], and its pictures a second."""
    if clip in ("Start", "Stop"):
        return change(name, clip, man), FPS
    if name in STYLES and not (name == "coded" and clip == "Idle"):
        s = look_up(name, clip)
        out = [figure(man, (run if clip == "Run" else stand)(s, i / s["n"], man)) for i in range(s["n"])]
        for side, m in (("l", 1.0), ("r", -1.0)):
            if s[side]["steady"]:
                turns, hold = [D["hand_" + side] for D, _ in out], s[side]["steady"]
                mean = near(sum(turns))
                for i, (D, _) in enumerate(out):
                    D["hand_" + side] = near(mean * hold + turns[i - 2] * (1 - hold))
                    fist(man, D, side, m, s[side]["fist"])
        return out, FPS if clip == "Run" else STAND_FPS
    if clip == "Idle":
        return library(man, src, "Idle_Loop", 15), 12.0
    if name == "captured":
        return captured(man), FPS
    if name == "lope":
        import lope
        if lope.NAME not in bpy.data.actions:
            lope.lope_action(src)
        return library(man, src, lope.NAME, 22), 27.0
    return library(man, src, "Jog_Fwd_Loop", 22), FPS


# ------------------------------------------------------------------ why it looks wooden: the same numbers for every source

def swap(n):
    return n[:-1] + ("r" if n.endswith("_l") else "l") if n.endswith(("_l", "_r")) else n


def apart(A, B):
    return math.degrees(math.acos(max(-1, min(1, (np.trace(A.T @ B) - 1) / 2))))


def describe(man, frames, fps):
    n, S = len(frames), np.diag([-1.0, 1, 1])
    P = [man.joints(dict(D), h) for D, h in frames]
    rng = lambda v: max(v) - min(v)
    hip, chest, head = (np.array([angles(D[b]) for D, _ in frames]) for b in ("pelvis", "spine_03", "Head"))
    bow, late = chest[:, 2] - chest[:, 2].mean(), hip[:, 0]
    z = np.array([p["pelvis"][2] for p in P]) * man.k
    c = lambda sig, k: np.angle(np.sum((sig - sig.mean()) * np.exp(-2j * np.pi * k * np.arange(n) / n)))
    beh = lambda a, b, k: ((c(a, k) - c(b, k) + np.pi) % (2 * np.pi) - np.pi) / (2 * np.pi * k) * -n / fps * 1000       # ms that a is behind b
    half = n // 2
    twin = np.mean([apart(D[b], S @ frames[(i + half) % n][0][swap(b)] @ S) for i, (D, _) in enumerate(frames) for b in ("spine_03", "upperarm_l", "lowerarm_l", "Head")])
    wrist = np.mean([rng([apart(D["lowerarm_" + s], D["hand_" + s]) for D, _ in frames]) for s in "lr"])
    elbow = [[apart(D["upperarm_" + s], D["lowerarm_" + s]) for D, _ in frames] for s in "lr"]
    slip = []
    for s in "lr":
        x = np.array([-p["ball_" + s][1] for p in P]) * man.k
        h = np.array([p["ball_" + s][2] for p in P]) * man.k
        slip += [(x[i] - x[(i + 1) % n]) * fps for i in range(n) if h[i] < h.min() + 0.035 and h[(i + 1) % n] < h.min() + 0.035]
    return {"steps a minute": 120 * fps / n, "foot down, % of a stride": 100 * len(slip) / 2 / n, "planted foot, m/s (ground 3.75)": np.median(slip), "bounce, cm": 100 * rng(z),
            "lean ahead": chest[:, 2].mean(), "hips turn, degrees": rng(hip[:, 0]), "chest turn": rng(chest[:, 0]), "chest against hips": rng(chest[:, 0] - hip[:, 0]),
            "hips tilt side to side": rng(hip[:, 1]), "chest rolls": rng(chest[:, 1]), "chest nods": rng(chest[:, 2]), "head nods": rng(head[:, 2]),
            "head behind the hips' fall, ms": beh(head[:, 2], -z, 2), "chest behind the hips' turn, ms": beh(chest[:, 0], -hip[:, 0], 1),
            "one step from the other's mirror": twin, "elbow opens and shuts": np.mean([rng(e) for e in elbow]), "wrist moves": wrist}


def measure():
    import render_chars as R
    R.fetch_ual()
    rig, _, src = R.setup_ue(dict(R.CHARS["hero_sellsword_m_bare"], frame=FRAME, feet=FEET))
    man = Man(rig)
    names = ["today", "lope", "captured", "coded", "sellsword", "ashcaller", "saltbinder"]
    rows = {n: describe(man, *poses(man, src, n, "Run")) for n in names}
    print("%-36s" % "" + "".join("%11s" % n for n in names))
    for k in rows["today"]:
        print("%-36s" % k + "".join("%11.1f" % rows[n][k] for n in names))
    for n in ("coded", "sellsword", "ashcaller", "saltbinder"):
        s = look_up(n, "Run")
        got = []
        for i in range(s["n"]):
            q = run(s, i / s["n"], man)
            figure(man, q)
            got.append(q["short"])
        if n != "ashcaller":
            z, size = man.M0["hand_r"][:3, 2], R.WEAPONS["fang" if n == "saltbinder" else "sabre"]["length"] + 0.07
            tip = [man.joints(D, h)["hand_r"][2] * man.k + (D["hand_r"] @ z)[2] * size for D, h in poses(man, src, n, "Run")[0]]
            print(n, "the blade's tip %.2f to %.2f m off the ground" % (min(tip), max(tip)))
        print(n, "a leg short of its foot by at most %.1f cm, in %d frames" % (100 * max(got), sum(g > 0.004 for g in got)))


# ------------------------------------------------------------------ what hangs

class Hang:
    """Points on lengths: a sheet (rows down, columns across; the first row held) or strings. World space, metres; `pins(t)` where the
    held row is, `body(t)` capsules it may not enter [(a, b, radius)], t in frames of the loop; `wind` metres a second past him."""

    def __init__(self, grid, rows, cols, n, fps, pins, body, wind, sheet=True, drag=2.2, stiff=0.5, round_=8):
        self.r, self.c, self.sheet = rows, cols, sheet
        x = grid.copy().reshape(rows * cols, 3)
        idx = np.arange(rows * cols).reshape(rows, cols)
        links = []
        for k in (0, 1):
            links.append((idx[k:-1:2].ravel(), idx[k + 1::2].ravel()[:idx[k:-1:2].size], 1.0))
            if sheet:
                links.append((idx[:, k:-1:2].ravel(), idx[:, k + 1::2][:, :idx[:, k:-1:2].shape[1]].ravel(), 1.0))
        if sheet:
            for k in (0, 1):
                links.append((idx[k:-1:2, :-1].ravel(), idx[k + 1::2, 1:][:idx[k:-1:2].shape[0]].ravel(), 0.5))
                links.append((idx[k:-1:2, 1:].ravel(), idx[k + 1::2, :-1][:idx[k:-1:2].shape[0]].ravel(), 0.5))
        for k in range(4):                      # it does not fold sharp
            a = idx[k:-2:4]
            links.append((a.ravel(), idx[k + 2::4][:a.shape[0]].ravel(), stiff))
        links = [(a, b, w, np.linalg.norm(x[a] - x[b], axis=1)) for a, b, w in links if len(a)]
        old, sub = x.copy(), 8
        dt = 1.0 / fps / sub
        self.frames = []
        free = np.ones(len(x), bool)
        free[idx[0]] = False
        for i in range(n * round_):
            for j in range(sub):
                t = (i + (j + 1) / sub) % n
                v = (x - old) / dt
                acc = np.array([0, 0, -9.81]) + drag * (np.array([0, wind, 0]) - v)
                new = x + (x - old) * 0.982 + acc * dt * dt
                old = x
                x = new
                x[idx[0]] = pins(t)
                caps = body(t)
                for _ in range(10):
                    for a, b, w, L in links:
                        d = x[b] - x[a]
                        ln = np.linalg.norm(d, axis=1)
                        f = (d * (w * (ln - L) / np.maximum(ln, 1e-6))[:, None])
                        fa, fb = free[a], free[b]
                        s = np.maximum(fa.astype(float) + fb, 1.0)
                        np.add.at(x, a, f * (fa / s)[:, None])
                        np.add.at(x, b, -f * (fb / s)[:, None])
                    for p, q, r in caps:
                        u = np.clip(((x - p) @ (q - p)) / max((q - p) @ (q - p), 1e-9), 0, 1)
                        d = x - (p + u[:, None] * (q - p))
                        ln = np.linalg.norm(d, axis=1)
                        hit = (ln < r) & free
                        x[hit] += d[hit] / np.maximum(ln[hit], 1e-6)[:, None] * (r - ln[hit])[:, None]
            if i >= n * (round_ - 3):
                self.frames.append(x.copy())
        a, b, c = (np.array(self.frames[n * m:n * (m + 1)]) for m in range(3))
        two, was = (b + c) / 2, (a + b) / 2             # what swings once in two strides closes as the mean of two
        gap = was[-1] - two[-1]
        self.seam = float(np.abs(gap).max())
        self.swing = float(np.linalg.norm(two[:, -cols:] - two[:, -cols:].mean(0), axis=-1).max())
        self.frames = []
        for i, f in enumerate(two):
            f = f + gap * ((i + 1) / n)
            for r in range(1, rows):                    # and the mean is shorter: each length made whole from the top
                up, lo = idx[r - 1], idx[r]
                d = f[lo] - f[up]
                ln = np.linalg.norm(grid.reshape(-1, 3)[lo] - grid.reshape(-1, 3)[up], axis=1)
                f[lo] = f[up] + d * (ln / np.maximum(np.linalg.norm(d, axis=1), 1e-6))[:, None]
            self.frames.append(f)
        self.frames = self.frames[-1:] + self.frames[:-1]       # the state at the end of a frame's time is the next frame's picture


def between(P, t, n):
    i, u = int(t) % n, t - int(t)
    return i, (i + 1) % n, u


def hung(man, frames, fps, clip, name):
    """The class's hanging things for a clip: [(kind, rows, columns, points by frame)], points in armature space."""
    n, k = len(frames), man.k
    P = [man.joints(D, h) for D, h in frames]
    D = [f[0] for f in frames]

    def spot(bone, at, t):          # a place on a bone (its rest place, armature units), metres
        i, j, u = between(P, t, n)
        a, b = (P[m][bone] + D[m][bone] @ (at - man.at0[bone]) for m in (i, j))
        return (a * (1 - u) + b * u) * k

    def cap(a, b, r, t):
        i, j, u = between(P, t, n)
        return (P[i][a] * (1 - u) + P[j][a] * u) * k, (P[i][b] * (1 - u) + P[j][b] * u) * k, r

    wide = BUILDS.get(name, {}).get("legs", 1.0)
    body = lambda t: [cap("thigh_" + s, "calf_" + s, 0.122 * wide, t) for s in "lr"] + [cap("calf_" + s, "foot_" + s, 0.088 * wide, t) for s in "lr"] + [
        cap("pelvis", "spine_01", 0.15 * wide, t)]
    wind = SPEED if clip == "Run" else 0.0
    out = []
    pel = man.at0["pelvis"]
    if name == "ashcaller":         # a long coat's skirts, open before him, to the middle of the shin
        rows, cols, long = 11, 34, 0.58 / k
        turn = np.radians(np.linspace(24, 336, cols))
        ring = lambda z, grow: np.stack([np.sin(turn) * (0.165 + grow) / k, -np.cos(turn) * (0.128 + grow) / k + pel[1], np.full(cols, z)], 1)
        top = pel[2] + 0.075 / k
        grid = np.array([ring(top - long * r / (rows - 1), 0.11 * (r / (rows - 1))) for r in range(rows)])
        out.append(("skirt", rows, cols, Hang(grid * k, rows, cols, n, fps, lambda t: np.array([spot("pelvis", p, t) for p in grid[0]]), body, wind, drag=2.6)))
    strings = {"saltbinder": [(-0.13, -0.075, 0.27), (-0.085, -0.115, 0.20), (0.05, -0.125, 0.30), (0.115, -0.09, 0.22), (0.15, 0.0, 0.31), (-0.155, 0.02, 0.24)],
               "ashcaller": [(0.07, -0.125, 0.34)], "sellsword": [(0.09, -0.135, 0.30), (0.135, -0.105, 0.22)]}.get(name.split("_")[0], [])
    for x, y, ln in strings:
        rows = 7
        root = np.array([x * wide / k, y * wide / k + pel[1], pel[2] + 0.055 / k])
        grid = np.array([[root - np.array([0, 0, ln / k * r / (rows - 1)])] for r in range(rows)])
        out.append(("string", rows, 1, Hang(grid * k, rows, 1, n, fps, lambda t, root=root: spot("pelvis", root, t)[None], body, wind, sheet=False, drag=1.5, stiff=0.0, round_=14)))
    return out


# ------------------------------------------------------------------ the builds

# How much wider the shoulders are, the trunk (wide, deep), the arms' and legs' thickness, the neck's; the height, metres.
BUILDS = {"sellsword": dict(shoulders=1.17, wide=1.13, deep=1.12, arms=1.17, legs=1.10, neck=1.14, height=1.85),
          "ashcaller": dict(shoulders=0.89, wide=0.88, deep=0.90, arms=0.88, legs=0.90, neck=0.93, height=1.80),
          "saltbinder": dict(shoulders=0.97, wide=0.98, deep=1.06, arms=0.95, legs=0.96, neck=1.0, height=1.77)}
BUILDS["ashcaller_plain"] = BUILDS["ashcaller"]


def build(rig, meshes, b):
    """Gives the man a build of his own: his rest pose (arms out, so every limb lies along an axis) stretched bone by bone, the
    joints with it, the clothes by the weights they already have."""
    rest = {x.name: np.array(x.head_local) for x in rig.data.bones}
    tail = {x.name: np.array(x.tail_local) for x in rig.data.bones}
    up = {x.name: x.parent.name if x.parent else None for x in rig.data.bones}
    S = {}
    for n in rest:
        c = n.split("_")[0]
        S[n] = {"pelvis": (b["wide"] * 0.5 + 0.5, b["deep"], 1), "spine": (b["wide"], b["deep"], 1), "neck": (b["neck"], b["neck"], 1), "Head": (1, 1, 1), "clavicle": (b["shoulders"], b["deep"], b["deep"]),
                "upperarm": (1, b["arms"], b["arms"]), "lowerarm": (1, b["arms"], b["arms"]), "thigh": (b["legs"], b["legs"], 1), "calf": (b["legs"], b["legs"], 1)}.get(c, (1, 1, 1))
        S[n] = np.array(S[n], float)
    new = {}
    for n in rest:
        p = up[n]
        new[n] = rest[n] if p is None else new[p] + (rest[n] - rest[p]) * (S[p] if p != "spine_03" or not n.startswith("clavicle") else np.array([b["shoulders"], 1, 1]))
    R = np.array(rig.matrix_world.inverted())
    for o in meshes:
        M = R @ np.array(o.matrix_world)
        co = np.empty(len(o.data.vertices) * 3)
        o.data.vertices.foreach_get("co", co)
        co = co.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]
        name = {g.index: g.name for g in o.vertex_groups}
        out, tot = np.zeros_like(co), np.zeros(len(co))
        for i, v in enumerate(o.data.vertices):
            for g in v.groups:
                n = name.get(g.group)
                if n in rest and g.weight > 0:
                    out[i] += g.weight * (new[n] + (co[i] - rest[n]) * S[n])
                    tot[i] += g.weight
        ok = tot > 1e-6
        out[ok] /= tot[ok, None]
        out[~ok] = co[~ok]
        I = np.linalg.inv(M)
        o.data.vertices.foreach_set("co", (out @ I[:3, :3].T + I[:3, 3]).ravel())
        o.data.update()
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode="EDIT")
    for e in rig.data.edit_bones:
        e.use_connect = False
    roll = {e.name: e.roll for e in rig.data.edit_bones}
    for e in rig.data.edit_bones:
        e.head, e.tail = Vector(new[e.name]), Vector(new[e.name] + (tail[e.name] - rest[e.name]))
        e.roll = roll[e.name]
    bpy.ops.object.mode_set(mode="OBJECT")
    rig.scale = [v * b["height"] / 1.83 for v in rig.scale]
    bpy.context.view_layer.update()


# ------------------------------------------------------------------ on the man, drawn

WEARS = {"sellsword": ("hero_sellsword_m_bare", "sabre"), "ashcaller": ("hero_ashcaller_m_bare", None), "saltbinder": ("hero_saltbinder_m_bare", "fang")}


def cloth(R, name, rgb):
    m = R.photo_mat("hang_" + name, "hessian_230", 6.0, (0.5, 0.35, 1.0), 0.95, 0.0, 0.35)
    nt = m.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    src = bsdf.inputs["Base Color"].links[0].from_socket
    mul = nt.nodes.new("ShaderNodeMix")
    mul.data_type, mul.blend_type = "RGBA", "MULTIPLY"
    mul.inputs[0].default_value = 1.0
    nt.links.new(src, mul.inputs[6])
    mul.inputs[7].default_value = (*rgb, 1.0)
    nt.links.new(mul.outputs[2], bsdf.inputs["Base Color"])
    return m


def hang_meshes(R, rig, name, things):
    """Meshes for what hangs, children of the rig; returns a function that puts them in frame i."""
    puts = []
    dye = {"skirt": (0.16, 0.135, 0.125)}
    for t, (kind, rows, cols, h) in enumerate(things):
        me = bpy.data.meshes.new("hang%d" % t)
        if kind == "skirt":
            faces = [(r * cols + c, r * cols + c + 1, (r + 1) * cols + c + 1, (r + 1) * cols + c) for r in range(rows - 1) for c in range(cols - 1)]
            me.from_pydata([tuple(v) for v in h.frames[0]], [], faces)
            me.materials.append(cloth(R, "skirt", dye["skirt"]))
            for p in me.polygons:
                p.use_smooth = True
            o = bpy.data.objects.new("hang%d" % t, me)
            bpy.context.scene.collection.objects.link(o)
            o.modifiers.new("sub", "SUBSURF").render_levels = 1
            th = o.modifiers.new("thick", "SOLIDIFY")
            th.thickness, th.offset = 0.012, 1.0
            o.parent = rig
            puts.append(lambda i, me=me, h=h: (me.vertices.foreach_set("co", (h.frames[i] / rig.scale.x).ravel()), me.update()))
        else:
            belt = name.startswith("sellsword") or name.startswith("ashcaller")
            cu = bpy.data.curves.new("hang%d" % t, "CURVE")
            cu.dimensions, cu.bevel_depth, cu.bevel_resolution = "3D", (0.016 if belt else 0.006) / rig.scale.x, 1
            sp = cu.splines.new("POLY")
            sp.points.add(rows - 1)
            cu.materials.append(R.photo_mat("cord%d" % t, "brown_leather", 14.0, (0.5, 0.6, 0.45 if belt else 0.7), 0.8, 0.0, 0.2))
            o = bpy.data.objects.new("hang%d" % t, cu)
            bpy.context.scene.collection.objects.link(o)
            o.parent = rig
            beads = []
            for r, size in (() if belt else ((rows - 3, 0.020), (rows - 1, 0.034))):       # salt-white shells and bones on the cord
                bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=size)
                b = bpy.context.object
                b.scale = (0.75, 0.6, 1.25)
                bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
                b.data.materials.append(R.photo_mat("charm%d_%d" % (t, r), "lambis_shell", 9.0, (0.5, 0.35, 0.55), 0.7, 0.0, 0.2))
                b.parent, b.rotation_mode = rig, "QUATERNION"
                beads.append((b, r))

            def put(i, sp=sp, h=h, beads=beads, cu=cu):
                x = h.frames[i] / rig.scale.x
                for p, v in zip(sp.points, x):
                    p.co = (*v, 1.0)
                for b, r in beads:
                    b.location = Vector(x[r])
                    b.scale = (1 / rig.scale.x,) * 3
                    b.rotation_quaternion = Vector(x[r - 1] - x[r]).to_track_quat("Z", "Y")
            puts.append(put)
    return lambda i: [p(i) for p in puts]


def draw(out, name, clip, dirs, samples=6, sup=2):
    """Renders a name's clip into <out>/sprites/<name>/<clip>_<dir>.png, frames in a row, and its layout into <out>/<name>_<clip>.json."""
    from PIL import Image
    import render_chars as R
    R.fetch_ual()
    cls = name.split("_")[0]
    old = name.endswith("_old") or cls not in WEARS
    wear, weapon = WEARS.get(cls, WEARS["sellsword"])
    rig, meshes, src = R.setup_ue(dict(R.CHARS[wear], frame=FRAME, feet=FEET))
    if not old:
        build(rig, meshes, BUILDS[name])
    if weapon:
        R.gear_weapon(rig, weapon)
    man = Man(rig)
    frames, fps = poses(man, src, name if name in STYLES or name in ("captured", "lope") else "today", clip)
    if clip in ("Start", "Stop") and not old:       # what hangs comes from the clip before: that clip's frames first, and only the last are drawn
        before = poses(man, src, name, "Run" if clip == "Stop" else "Idle")[0]
        things = hung(man, before + frames, fps, "Run" if clip == "Stop" else "Idle", name)
        for _, _, _, h in things:
            h.frames = h.frames[len(before):]
    else:
        things = [] if old else hung(man, frames, fps, clip, name)
    put = hang_meshes(R, rig, name, things)
    for kind, _, _, h in things:
        print(name, clip, kind, "swings %.0f mm, seam before it is spread %.1f mm" % (h.swing * 1000, h.seam * 1000), flush=True)
    sc = bpy.context.scene
    sc.cycles.samples = samples
    sc.render.resolution_percentage = 100 * sup
    R.frame_size(FRAME, FEET)
    off = R.facing_offset(rig, "ball_l")
    folder = os.path.join(out, "sprites", name)
    os.makedirs(folder, exist_ok=True)
    tmp = os.path.join(out, ".%s_%s_%d.png" % (name, clip, os.getpid()))
    for d in dirs:
        rig.rotation_euler = (0, 0, off - math.radians(d))
        strip = Image.new("RGBA", (FRAME * len(frames), FRAME))
        for i, (D, hips) in enumerate(frames):
            man.put(D, hips)
            put(i)
            bpy.context.view_layer.update()
            R.render_frame(rig, tmp)
            strip.paste(R.shrink(Image.open(tmp), sup), (i * FRAME, 0))
        strip.save(os.path.join(folder, "%s_%03d.png" % (clip, d)))
    if os.path.exists(tmp):
        os.remove(tmp)
    with open(os.path.join(out, "%s_%s.json" % (name, clip)), "w") as f:
        json.dump({"n": len(frames), "fps": fps}, f)
    print(name, clip, len(frames), "frames", dirs, flush=True)


def load(out, names, clip, dirs):
    """motion_check.py, reading <out>'s sheets instead of the game's."""
    import motion_check as mc
    from pathlib import Path
    mc.ROOT, mc.SPRITES, speed = Path(out), {}, {}
    for n in names:
        meta = json.load(open(os.path.join(out, "%s_%s.json" % (n, clip))))
        mc.SPRITES[n] = {"%s_%03d" % (clip, d): [FRAME, FRAME, meta["n"], meta["n"], -FRAME // 2, -FEET] for d in dirs}
        speed[n] = meta["fps"]
    mc.ground_speed = lambda s: (96 / (mc.STEP * 2 ** 0.5), speed[s])
    return mc, speed


def strips(out, names, clip, d):
    mc, speed = load(out, names, clip, [90, 270] if clip == "Run" and os.path.exists(os.path.join(out, "sprites", names[0], "Run_270.png")) else [d])
    for n in names:
        F, at = mc.frames(n, clip, "%03d" % d)
        s = mc.steps(F)
        line = "%-16s seam %.1f" % (n, s[0] / max(np.median(s[1:]), 1))
        if clip == "Run":
            v = mc.slide(n)
            line += "  planted foot %s of the ground's speed" % ("%.0f%%" % v if v else "?")
        print(line, mc.strip(F, at, os.path.join(out, "strip_%s_%s_%03d.png" % (n, clip, d)), speed[n], 96 / (mc.STEP * 2 ** 0.5) if clip == "Run" and d == 90 else None))


# ------------------------------------------------------------------ the film

LIGHT, SUN = (0.98, 0.90, 0.72), (1.109, -0.504)          # how the plaza's noon draws him (measured on a shot), main.gd's sun; his shadow is his picture laid over (main.gd shadow_xform)
CLASSES = ("sellsword", "ashcaller", "saltbinder")
WAYS = (("today", "Today"), ("lope", "The loping draft"), ("captured", "A real man's jog (CMU)"), ("coded", "Made in code"))


class Reel:
    """Pictures of a name's clips from <out>'s sheets, or of today's hero from the game's own: (picture, feet) at a time."""

    def __init__(self, out):
        self.out, self.kept = out, {}

    def strip(self, name, clip, d):
        key = name, clip, d
        if key not in self.kept:
            from PIL import Image
            if name.startswith("game_"):
                import motion_check as mc
                wear, weapon = WEARS[name[5:]]
                F, _ = mc.clip_frames(wear, clip, "%03d" % d, "hero_w_m_" + weapon if weapon else None)
                F = F.copy()
                a = np.maximum(F[..., 3:], 1) / 255
                F[..., :3] = np.minimum(F[..., :3] / a, 255)
                pics = [Image.fromarray(f[250 - FEET:250 - FEET + FRAME, 180 - FRAME // 2:180 + FRAME // 2].astype(np.uint8)) for f in F]
                self.kept[key] = pics, FPS if clip == "Run" else 12.0
            else:
                im = Image.open(os.path.join(self.out, "sprites", name, "%s_%03d.png" % (clip, d))).convert("RGBA")
                meta = json.load(open(os.path.join(self.out, "%s_%s.json" % (name, clip))))
                self.kept[key] = [im.crop((i * FRAME, 0, (i + 1) * FRAME, FRAME)) for i in range(meta["n"])], meta["fps"]
        return self.kept[key]

    def put(self, base, name, clip, d, t, at, once=False):
        """Draws him on `base` with his feet at `at`, his shadow under him."""
        from PIL import Image
        pics, fps = self.strip(name, clip, d)
        i = int(t * fps + 1e-6)
        pic = pics[min(i, len(pics) - 1) if once else i % len(pics)]
        key = "lit", name, clip, d, i % len(pics)
        if key not in self.kept:
            a = pic.getchannel("A")
            sx, sy, w = SUN[0], -SUN[1], FRAME + 160
            laid = a.transform((w, FRAME), Image.AFFINE, (1, sx / sy, -(sx / sy) * FEET, 0, 1 / sy, FEET - FEET / sy), Image.BILINEAR).point(lambda v: int(v * 0.45))
            shade = Image.merge("RGBA", (*(Image.new("L", (w, FRAME), c) for c in (8, 10, 25)), laid))
            rgb = [c.point(lambda v, k=k: int(v * k)) for c, k in zip(pic.convert("RGB").split(), LIGHT)]
            self.kept[key] = shade, Image.merge("RGBA", (*rgb, a))
        shade, lit = self.kept[key]
        x, y = round(at[0]) - FRAME // 2, round(at[1]) - FEET
        base.paste(shade, (x, y), shade)
        base.paste(lit, (x, y), lit)


def lap(s, box):
    """Where a runner is `s` seconds round a lap of `box` (screen px), and the way he faces, swept through the turns as the game does."""
    x0, y0, x1, y1 = box
    legs = [((x0, y0), (x1, y0), 90), ((x1, y0), (x1, y1), 180), ((x1, y1), (x0, y1), 270), ((x0, y1), (x0, y0), 0)]
    pace = 96 / (0.28 * 2 ** 0.5)
    left = s
    for i, (a, b, d) in enumerate(legs):
        long = (abs(b[0] - a[0]) + abs(b[1] - a[1]) * 1.5) / pace
        if left < long or i == 3:
            u = min(1.0, left / long)
            return (a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u), (d - 45) % 360 if left < 0.034 else d
        left -= long


def film_frame(job):
    out, plaza, k, path = job
    from PIL import Image, ImageDraw, ImageFilter, ImageFont
    reel = film_frame.__dict__.setdefault("reel", Reel(out))
    ground = film_frame.__dict__.setdefault("ground", Image.open(plaza).convert("RGB"))
    soft = film_frame.__dict__.setdefault("soft", ground.filter(ImageFilter.GaussianBlur(0.9)).point(lambda v: int(v * 0.72)))
    face = lambda n: film_frame.__dict__.setdefault("f%d" % n, ImageFont.truetype(os.path.join(HERE, "..", "fonts", FONT), n))
    t, W, H = k / 60.0, 1280, 720
    pace = 96 / (0.28 * 2 ** 0.5)
    im = None

    def write(at, s, n=26, mid=True):
        dr = ImageDraw.Draw(im)
        w = dr.textlength(s, font=face(n))
        x = at[0] - w / 2 if mid else at[0]
        dr.text((x + 2, at[1] + 2), s, font=face(n), fill=(0, 0, 0))
        dr.text((x, at[1]), s, font=face(n), fill=(232, 214, 170))

    def cell(name, clip, d, s, size, zoom, at, once=False, foot=26):
        """A window on him running on the spot, the plaza going by under him, dimmed and softened: he is what is looked at."""
        w, h = math.ceil(size[0] / zoom), math.ceil(size[1] / zoom)
        go = s * pace if clip == "Run" else 0.0
        dx, dy = {90: (1, 0), 180: (0, 1 / 1.5), 270: (-1, 0)}[d]
        bx, by = 200 + (go * dx) % 400 if dx >= 0 else 600 - (-go * dx) % 400, 250 + (go * dy) % 180
        c = soft.crop((round(bx), round(by), round(bx) + w, round(by) + h))
        reel.put(c, name, clip, d, s, (w / 2, h - foot), once)
        im.paste(c.resize((round(w * zoom), round(h * zoom)), Image.LANCZOS).crop((0, 0, size[0], size[1])), at)

    t0 = 0.0
    for kind, long in SCENES:
        if t < t0 + long:
            break
        t0 += long
    s = t - t0
    if kind[0] == "ways":
        _, slow, d = kind
        im = Image.new("RGB", (W, H), (14, 12, 10))
        for i, (n, label) in enumerate(WAYS):
            cell(n, "Run", d, s / slow, (316, 520), 3, (i * 320 + 2, 110))
            write((i * 320 + 160, 640), label, 25)
        write((W / 2, 22), "One man's jog, four ways", 38)
        write((W / 2, 68), "at the game's speed" if slow == 1 else "slowed to a quarter", 22)
    elif kind[0] == "lap":
        im = ground.copy()
        cast = []
        for row, box in (("", (190, 235, 700, 335)), ("game_", (190, 490, 700, 590))):
            whole = 2 * ((box[2] - box[0]) + (box[3] - box[1]) * 1.5) / pace
            for i, n in enumerate(CLASSES):
                home = (box[2] - 120 - 170 * i, box[3])         # each sets off from his own place on the near side, and comes back to it
                near = (whole * pace / 2 + box[2] - home[0]) / pace
                go = s - 1.0 - 0.35 * i
                if go < 0:
                    cast.append((home, row + n, "Idle", 180, s, False))
                elif go < whole:
                    pos, d = lap((near + go) % whole, box)
                    off = 5 / FPS if row == "" else 0.0                      # the new ones have a first step of their own
                    cast.append((pos, n, "Start", 270, go, True) if go < off else (pos, row + n, "Run", d, go - off, False))
                elif row == "" and go - whole < 9 / FPS:
                    cast.append((home, n, "Stop", 180, go - whole, True))
                else:
                    cast.append((home, row + n, "Idle", 180, go - whole - (9 / FPS if row == "" else 0), False))
        for pos, n, clip, d, at, once in sorted(cast, key=lambda c: c[0][1]):
            reel.put(im, n, clip, d, at, pos, once)
        write((60, 24), "Each his own way", 34, False)
        write((60, 392), "Today", 34, False)
    else:
        _, clip, slow, d = kind
        im = Image.new("RGB", (W, H), (14, 12, 10))
        for i, n in enumerate(CLASSES):
            cell(n, clip, d, s / slow, (424, 330), 2.5, (i * 427 + 2, 40), foot=23)
            cell("game_" + n, clip, d, s / slow, (424, 330), 2.5, (i * 427 + 2, 388), foot=23)
            write((i * 427 + 214, 6), n.capitalize(), 25)
        write((12, 330), "Each his own way" + (", slowed to a quarter" if slow > 1 else ""), 24, False)
        write((12, 680), "Today", 24, False)
    im.save(path)


FONT = "Spectral-Medium.ttf"
SCENES = ((("ways", 1, 90), 3.0), (("ways", 4, 90), 5.9), (("ways", 1, 180), 2.2), (("lap",), 11.5), (("close", "Run", 1, 90), 3.0), (("close", "Run", 4, 90), 5.9),
          (("close", "Run", 1, 180), 2.2), (("close", "Run", 4, 180), 5.9), (("close", "Idle", 1, 180), 4.8), (("close", "Idle", 1, 90), 2.4))


def film(out, plaza, to, only=None):
    """<to>.mp4 at 60 pictures a second; `plaza`: a 1280x720 shot of the empty plaza (tools/tests/screen_shots.gd's `_gone` at that size)."""
    import subprocess
    from multiprocessing import Pool
    folder = os.path.join(out, "film")
    os.makedirs(folder, exist_ok=True)
    n = round(60 * sum(v for _, v in SCENES))
    jobs = [(out, plaza, k, os.path.join(folder, "%05d.jpg" % k)) for k in (only or range(n))]
    with Pool() as pool:
        pool.map(film_frame, jobs, 40)
    if not only:
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-framerate", "60", "-i", os.path.join(folder, "%05d.jpg"), "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "29",
                        "-preset", "slow", "-movflags", "+faststart", to], check=True)
        print(to, n / 60.0, "s", os.path.getsize(to) // 1000, "kB")


def stills(out, plaza, to):
    """One sheet: the three classes standing and running beside today's, at the game's size and twice it, the coat's detail, the board's Yes row."""
    from PIL import Image, ImageDraw, ImageFilter, ImageFont
    reel, ground = Reel(out), Image.open(plaza).convert("RGB")
    soft = ground.filter(ImageFilter.GaussianBlur(0.9)).point(lambda v: int(v * 0.72))      # as the film's close-ups
    W, font = 1560, ImageFont.truetype(os.path.join(HERE, "..", "fonts", FONT), 22)
    im = Image.new("RGB", (W, 1910), (24, 21, 18))
    dr = ImageDraw.Draw(im)

    def row(y, label, names, poses, zoom, w, h, foot=20, gap=0, x=0):
        dr.text((x + 8, y), label, font=font, fill=(232, 214, 170))
        c, clean = Image.new("RGB", (round(w * len(names) * len(poses)), h)), (ground if zoom == 1 else soft).crop((230, 392, 1030, 392 + h))    # the plaza's open part
        for i in range(0, c.width, clean.width):
            c.paste(clean, (i, 0))
        cast = [(n, p) for n in names for p in poses] if gap == 0 else [(n, p) for p in poses for n in names]
        for i, (n, (clip, d, u)) in enumerate(cast):
            pics, fps = reel.strip(n, clip, d)
            reel.put(c, n, clip, d, (round(u * len(pics)) % len(pics) + 0.01) / fps, (w * (i + 0.5), h - foot))
        im.paste(c.resize((round(c.width * zoom), round(c.height * zoom)), Image.LANCZOS), (x, y + 32))

    new, old = list(CLASSES), ["game_" + n for n in CLASSES]
    row(0, "Today, standing and running, twice the game's size", old, [("Idle", 180, 0), ("Run", 90, 0.18), ("Run", 180, 0.5)], 2, 86, 132)
    row(300, "Each his own build, stand and run: the Sellsword, the Ashcaller, the Saltbinder", new, [("Idle", 180, 0), ("Run", 90, 0.18), ("Run", 180, 0.5)], 2, 86, 132)
    row(600, "The new three at the game's size (a phone draws it half as big again)", new, [("Idle", 180, 0), ("Run", 135, 0.3), ("Run", 90, 0.6), ("Run", 225, 0.8), ("Run", 315, 0.4)], 1, 104, 126)
    row(764, "One stride, every third or fourth picture: the Sellsword", ["sellsword"], [("Run", 90, k / 6) for k in range(6)], 2, 130, 132)
    row(1064, "The Ashcaller", ["ashcaller"], [("Run", 90, k / 6) for k in range(6)], 1.5, 87, 132)
    row(1064, "The Saltbinder", ["saltbinder"], [("Run", 90, k / 6) for k in range(6)], 1.5, 87, 132, x=784)
    row(1300, "More detail or less: the coat's skirts and the belt's end, with and without", ["ashcaller_plain", "ashcaller"], [("Run", 90, k / 3) for k in range(3)] + [("Run", 180, 0.3)], 2, 97, 128)
    board = Image.open(os.path.join(HERE, "mockups", "style_board.png")).convert("RGB")
    top = board.crop((0, *BOARD))
    dr.text((8, 1590), "The style board's Yes row", font=font, fill=(232, 214, 170))
    top = top.resize((W, round(top.height * W / top.width)), Image.LANCZOS)
    im.paste(top, (0, 1622))
    im.save(to, quality=90)


BOARD = 116, 1880, 450         # the part of the style board that holds its Yes row


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "--measure":
        measure()
    elif a[0] == "--strips":
        strips(a[1], a[2].split(","), a[3], int(a[4]) if len(a) > 4 else 90)
    elif a[0] == "--stills":
        stills(a[1], a[2], a[3])
    elif a[0] == "--film":
        film(a[1], a[2], a[3], [int(v) for v in a[4].split(",")] if len(a) > 4 else None)
    else:
        for nm in a[1].split(","):
            draw(a[0], nm, a[2], [int(v) for v in (a[3] if len(a) > 3 else "90").split(",")], int(a[4]) if len(a) > 4 else 6)
