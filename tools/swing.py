"""The heroes' swing (owner, 2026-12-25: "make the new swing and send me the build"): the sabre goes up high behind the
shoulder, where it is seen, and comes down through the foe. For tools/render_chars.py, whose heroes' and weapons'
`"Attack"` is `("swing", 1)`.

Why: the library's Sword_Attack thrusts. Side on, its blade pointed at the camera from the moment it hit (15 px of dark
edge) and shone only as he drew it back, so the hit looked to come before the cut (feel.md).

How: the last chop of Sword_Regular_C, from Quaternius' second Universal Animation Library (CC0, OpenGameArt), taken
frame by frame at our own times (KEYS): the hips kept over his own tile, the legs our own (one step
in with the cut, one back, the other foot planted), the ends eased into his stand. The blade is then rolled in the fist,
as little as it takes, so that its flat and not its edge is to the camera, and shines while it cuts (`_roll`, GLINT; only
the weapon turns and is lit so, not the hand).

    python3 tools/swing.py <out.png> [dirs, "90,180"] [weapon] [m|f]     # a draft strip beside a stand-in foe
    python3 tools/swing.py --measure [weapon]                            # px of blade seen, by frame and direction
"""
import math
import os
import sys
import urllib.request
import zipfile

import bpy      # first: it brings mathutils
from mathutils import Matrix, Quaternion, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(HERE, ".cache")
UAL2_URL = "https://opengameart.org/sites/default/files/universal_animation_library_2standard.zip"
UAL2_GLB = os.path.join(CACHE, "ual2", "Universal Animation Library 2 [Standard]", "Unreal-Godot", "UAL2_Standard.glb")
FRAME, FEET = 256, 164      # px of a raw frame and where the feet are in it: the raised blade needs the room (packed, it is trimmed)
BLOW = 5                    # the frame the blade is in the foe: main.gd's BLOW_FRAME

CHOP, STAND = "Sword_Regular_C", "Idle_Loop"
# A frame each, 30 a second. The chop's time (24 a second); how much is his stand of the sword arm and head, of the off
# arm (which runs a frame behind), of the back; then our own: how far his hips and chest turn on past the clip's (degrees, + to
# his left) and bows into the cut, how far the sword arm is lifted past the clip's (degrees, - down), how far the off arm
# swings back from where it hangs; how far the hips go forward and sink (m); how far the front foot has stepped (0 to 1),
# how high it is off the floor (m); how far the back heel is up (degrees; the ball of that foot stays where it stands).
# After the blow the blade must go on DOWN: from our camera, facing right, a cut that goes as much to his left as down
# stands still on the screen.
KEYS = [
    (14.6, 0.78, 0.74, 0.74, -9, -3, 4, 0, -0.03, 0.012, 0.08, 0.07, 0),          # 0  the sword comes up over his shoulder, the front foot off the floor
    (14.7, 0.38, 0.36, 0.5, -20, -6, 18, 0, -0.06, 0.03, 0.3, 0.14, 0),           # 1  his weight on the back foot, his hips and chest turning away
    (14.8, 0.06, 0.1, 0.38, -26, -6, 32, 0, -0.03, 0.045, 0.62, 0.16, 3),         # 2  cocked, once, the fist above his head: from here one arc
    (15.2, 0, 0.25, 0.32, -18, -2, 28, 0, 0.07, 0.05, 0.9, 0.1, 11),              # 3  the hips go first
    (15.9, 0, 0.5, 0.28, -4, 4, 6, 14, 0.18, 0.065, 1, 0.01, 24),                 # 4  down
    (16.8, 0, 0.75, 0.28, 4, 9, -9, 32, 0.27, 0.095, 1, 0, 34),                   # 5  in the foe, slanting down, the foot planted before it
    (17.2, 0, 0.92, 0.28, 10, 16, -21, 46, 0.32, 0.14, 1, 0, 41),                 # 6  through him and down: his arm and his chest go with it
    (17.5, 0.02, 1, 0.28, 15, 22, -28, 52, 0.34, 0.17, 1, 0, 43),                 # 7  the knee takes it
    (17.7, 0.07, 1, 0.31, 18, 21, -26, 48, 0.32, 0.155, 1, 0, 41),                # 8  the blade is on its way up, his shoulders still turning
    (17.9, 0.16, 1, 0.38, 17, 16, -20, 38, 0.275, 0.115, 1, 0, 35),               # 9  he comes up off the knee
    (18.1, 0.28, 1, 0.47, 13, 10.5, -13, 25, 0.215, 0.08, 0.97, 0.04, 27),        # 10  the front foot leaves the floor
    (18.4, 0.42, 1, 0.58, 8, 6, -7, 12, 0.15, 0.055, 0.8, 0.13, 19),              # 11  and steps back, the hips first
    (18.7, 0.56, 1, 0.69, 3.5, 3, -3, 2, 0.095, 0.045, 0.5, 0.16, 12),            # 12
    (19, 0.68, 1, 0.79, 0, 0.5, -1, -5, 0.05, 0.04, 0.21, 0.12, 7),               # 13
    (19.3, 0.78, 1, 0.87, -3, -1.5, 0, -8, 0.02, 0.043, 0.04, 0.03, 3),           # 14  down, his weight into it
    (19.6, 0.86, 1, 0.93, -4, -2, 0, -6, 0.003, 0.042, 0, 0, 0),                  # 15
    (20, 0.92, 1, 0.96, -3, -1.3, 0, -3, 0, 0.03, 0, 0, 0),                       # 16  the sword last
    (20.4, 0.96, 1, 0.98, -1.3, -0.5, 0, -1, 0, 0.014, 0, 0, 0),                  # 17
    (20.8, 0.99, 1, 0.99, 0, 0, 0, 0, 0, 0.004, 0, 0, 0),                         # 18
]
BACK = ("pelvis", "spine_")
LEG = ("thigh", "calf", "foot", "ball")
ELBOW = 45                  # degrees the off arm is bent past the clip's, which holds it out as straight as a signpost
STEP = 0.36                 # m the front (left) foot goes forward
FLAT = 0.8                  # of the blade's width, what the camera sees at least, but for
EASE = {0: 0.1, 1: 0.6, 13: 0.85, 14: 0.65, 15: 0.45, 16: 0.25, 17: 0.1, 18: 0.0}      # the frames that meet his stand (the share of the turn it takes)
# When he faces straight away from the camera his back hides a short blade as it hits: there his sword arm goes on round to
# his left, and is held up by (degrees each).
AWAY = {5: (36, 10), 6: (47, 32), 7: (52, 50), 8: (50, 49), 9: (45, 39), 10: (36, 25), 11: (25, 14), 12: (14, 6), 13: (5, 1)}
GLINT = {3: 0.12, 4: 0.28, 5: 0.45, 6: 0.33, 7: 0.18}      # how hard it shines, by frame: a light of its own that only throws off its flat


def fetch():
    if os.path.exists(UAL2_GLB):
        return
    os.makedirs(CACHE, exist_ok=True)
    z = os.path.join(CACHE, "ual2.zip")
    req = urllib.request.Request(UAL2_URL, headers={"User-Agent": "game-asset-fetch/1.0"})
    with urllib.request.urlopen(req, timeout=300) as r, open(z, "wb") as f:
        f.write(r.read())
    with zipfile.ZipFile(z) as zf:
        zf.extractall(os.path.join(CACHE, "ual2"))


def _copy(src, trg):
    """render_chars.retarget between two rigs with the same (Unreal) bone names."""
    s_rest = {b.name: b.matrix_local for b in src.data.bones}
    t_rest = {b.name: b.matrix_local for b in trg.data.bones}
    tall = t_rest["pelvis"].translation.z / s_rest["pelvis"].translation.z
    for pb in trg.pose.bones:
        if pb.name not in s_rest or pb.name == "root":
            pb.matrix_basis = Matrix.Identity(4)
            continue
        sm = src.pose.bones[pb.name].matrix
        turn = sm.to_3x3() @ s_rest[pb.name].to_3x3().inverted()
        m = (turn @ t_rest[pb.name].to_3x3()).to_4x4()
        if pb.name == "pelvis":
            m.translation = t_rest["pelvis"].translation + (sm.translation - s_rest["pelvis"].translation) * tall
        else:
            m.translation = pb.parent.matrix @ (t_rest[pb.parent.name].inverted() @ t_rest[pb.name]).translation
        pb.matrix = m
        bpy.context.view_layer.update()


def _mix(a, b, k):
    if a.dot(b) < 0:
        b = -b
    return a.slerp(b, k)


class Swing:
    """The clip on `rig` (a hero of render_chars.setup_ue, whose `src` is the first library's mannequin); `blade`: the
    weapon's objects, if it holds one."""

    def __init__(self, rig, src, blade=None):
        fetch()
        self.rig = rig
        before = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=UAL2_GLB)
        new = [o for o in bpy.data.objects if o not in before]
        for o in new:
            o.hide_render = True
        lib = next(o for o in new if o.type == "ARMATURE")
        turn = rig.rotation_euler.copy()
        rig.rotation_euler = (0, 0, 0)
        bpy.context.view_layer.update()
        stand = self._take(src, STAND, 0.0)
        toe = rig.data.bones["ball_l"]
        ahead = toe.tail_local - toe.head_local
        self.ahead = Vector((ahead.x, ahead.y, 0)).normalized()
        self._set(*stand)
        self.feet = {s: {b: rig.pose.bones[b + s].matrix.copy() for b in ("foot_", "ball_")} for s in "lr"}     # as he stands
        chops = [self._take(lib, CHOP, key[0]) for key in KEYS]
        self.poses = [self._pose(c, chops[max(0, i - 1)], stand, *key[1:]) for i, (c, key) in enumerate(zip(chops, KEYS))]
        rig.rotation_euler = turn
        self.blade = [(o, o.matrix_basis.copy()) for o in blade or []]
        self.turned, self.rolls = 0.0, []
        self.glint, self.shine = None, 1.0      # `shine`: how many times GLINT, for a weapon of dark iron or of glass (render_chars.WEAPONS)
        if blade:
            self.glint = bpy.data.objects.new("glint", bpy.data.lights.new("glint", "SUN"))
            self.glint.data.angle = math.radians(12)
            self.glint.rotation_mode = "QUATERNION"
            bpy.context.scene.collection.objects.link(self.glint)

    def _take(self, lib, clip, t):
        """A library's clip at a time, on the hero: each bone's own turn, and where the hips are."""
        from render_chars import pin_root, retarget, set_action
        set_action(lib, clip)
        bpy.context.scene.frame_set(int(t), subframe=t - int(t))
        pin_root(lib)
        (_copy if "pelvis" in lib.pose.bones else retarget)(lib, self.rig)
        out = {pb.name: pb.matrix_basis.to_quaternion() for pb in self.rig.pose.bones}
        return out, self.rig.pose.bones["pelvis"].matrix.translation.copy()

    def _set(self, turns, hips):
        for pb in self.rig.pose.bones:
            pb.matrix_basis = turns[pb.name].to_matrix().to_4x4()
        p = self.rig.pose.bones["pelvis"]
        bpy.context.view_layer.update()
        m = p.matrix.copy()
        m.translation = hips
        p.matrix = m
        bpy.context.view_layer.update()

    def _pose(self, chop, last, stand, k, off, back, twist, bow, up, trail, forward, sink, step, lift, heel):
        turns = {}
        for n, q in chop[0].items():
            if n.endswith("_l") and not n.startswith(LEG):
                turns[n] = _mix(last[0][n], stand[0][n], off)
            else:
                turns[n] = _mix(q, stand[0][n], back if n.startswith(BACK) else k)
        hips = stand[1] + self.ahead * forward - Vector((0, 0, sink))
        self._set(turns, hips)
        for n, share in (("pelvis", 0.34), ("spine_01", 0.22), ("spine_02", 0.22), ("spine_03", 0.22), ("neck_01", -0.85)):   # the hips lead, the face stays on the foe
            b = self.rig.pose.bones[n]
            self._spin(b, Matrix.Rotation(math.radians(twist * share), 3, "Z") @
                       Matrix.Rotation(math.radians(bow * share), 3, Vector((0, 0, 1)).cross(self.ahead)))
        at = lambda n: self.rig.pose.bones[n].matrix.translation.copy()
        arm = at("hand_r") - at("upperarm_r")
        self._spin(self.rig.pose.bones["upperarm_r"], Matrix.Rotation(math.radians(up), 3, arm.cross(Vector((0, 0, 1))).normalized()))
        arm, fore, hand = (at(n) for n in ("upperarm_l", "lowerarm_l", "hand_l"))
        bend = ELBOW * max(1 - off, abs(trail) / 50.0)
        self._spin(self.rig.pose.bones["lowerarm_l"], Matrix.Rotation(math.radians(bend), 3, (fore - arm).cross(hand - fore).normalized()))
        self._spin(self.rig.pose.bones["upperarm_l"], Matrix.Rotation(math.radians(trail), 3, Vector((0, 0, 1)).cross(self.ahead)))
        self._leg("l", self.ahead * STEP * step + Vector((0, 0, lift)), -60.0 * lift)
        self._leg("r", Vector(), heel)
        turns = {pb.name: pb.matrix_basis.to_quaternion() for pb in self.rig.pose.bones}
        return turns, hips

    def _spin(self, bone, turn):
        """Turns a bone, and all that hangs on it, about its own joint."""
        m = (turn @ bone.matrix.to_3x3()).to_4x4()
        m.translation = bone.matrix.translation
        bone.matrix = m
        bpy.context.view_layer.update()

    def _leg(self, side, move, heel):
        """Bends a leg so that its foot stands where it does in his stand, moved by `move`, its heel turned up about the
        ball (and the foot in, toward the foe, as the heel comes up)."""
        pb = self.rig.pose.bones
        across = self.ahead.cross(Vector((0, 0, 1)))
        foot, ball = self.feet[side]["foot_"], self.feet[side]["ball_"].translation
        toes = ball - foot.translation
        toes = Vector((toes.x, toes.y, 0)).normalized()
        turn = math.atan2(toes.cross(self.ahead).z, toes.dot(self.ahead)) * max(0.0, min(1.0, heel / 42.0)) * 0.7
        toes = Matrix.Rotation(turn, 3, "Z") @ toes
        about = lambda m: Matrix.Translation(ball) @ m @ Matrix.Translation(-ball)
        flat = about(Matrix.Rotation(turn, 4, "Z"))
        foot = Matrix.Translation(move) @ about(Matrix.Rotation(-math.radians(heel), 4, toes.cross(Vector((0, 0, 1))))) @ flat @ foot
        thigh, calf = pb["thigh_" + side], pb["calf_" + side]
        a = self.rig.data.bones
        up, low = ((a[n].head_local - a[m].head_local).length for n, m in ((calf.name, thigh.name), ("foot_" + side, calf.name)))
        hip, to = thigh.matrix.translation.copy(), foot.translation
        d = min((to - hip).length, (up + low) * 0.995)
        way = (to - hip).normalized()
        along = (up * up - low * low + d * d) / (2 * d)
        out = self.ahead * 0.5 + toes * 0.5 if side == "r" else self.ahead - across * 0.12       # the knee over the toes
        out = (out - way * out.dot(way)).normalized()
        knee = hip + way * along + out * math.sqrt(max(0.0, up * up - along * along))
        for bone, child, end in ((thigh, calf, knee), (calf, pb["foot_" + side], hip + way * d)):
            head = bone.matrix.translation.copy()
            q = (child.matrix.translation - head).rotation_difference(end - head)
            self._spin(bone, q.to_matrix())
        m = foot.to_3x3().to_4x4()
        m.translation = pb["foot_" + side].matrix.translation
        pb["foot_" + side].matrix = m
        bpy.context.view_layer.update()
        toe = (flat @ self.feet[side]["ball_"]).to_3x3().to_4x4()       # the toes lie flat
        toe.translation = pb["ball_" + side].matrix.translation
        pb["ball_" + side].matrix = toe
        bpy.context.view_layer.update()

    def _put(self, i):
        """The hero in frame i, as this facing has it (AWAY: the swing's alone, not that of a clip built on it: T199, the
        drowned man's arm stuck out sideways as he flinched and wound up)."""
        self._set(*self.poses[i])
        if type(self) is not Swing:
            return
        ahead = (self.rig.matrix_world.to_3x3() @ self.ahead).normalized()
        if i in AWAY and ahead.dot(-Vector((self._eye().x, self._eye().y, 0)).normalized()) > 0.99:
            upper = self.rig.pose.bones["upperarm_r"]
            arm = self.rig.pose.bones["hand_r"].matrix.translation - upper.matrix.translation
            self._spin(upper, Matrix.Rotation(math.radians(AWAY[i][0]), 3, "Z") @
                       Matrix.Rotation(math.radians(AWAY[i][1]), 3, arm.cross(Vector((0, 0, 1))).normalized()))

    def pose(self, i, new_turn=False):
        """Puts the hero in frame i; `new_turn` when he has been turned another way since the last."""
        self._put(i)
        if self.blade:
            self._roll(i, new_turn or i == 0)

    def window(self):
        """Renders only the part of the frame he and his blade fill (a third of it, in half the time)."""
        from bpy_extras.object_utils import world_to_camera_view
        sc, rig = bpy.context.scene, self.rig
        at = [rig.matrix_world @ v for pb in rig.pose.bones if pb.name != "root" for v in (pb.head, pb.tail)]
        at += [o.matrix_world @ Vector(c) for o, _ in self.blade for c in o.bound_box]
        seen = [world_to_camera_view(sc, sc.camera, v) for v in at]
        room = 20.0 / FRAME         # the flesh and cloth round the bones
        r = sc.render
        r.use_border, r.use_crop_to_border = True, False
        r.border_min_x, r.border_max_x = max(0.0, min(v.x for v in seen) - room), min(1.0, max(v.x for v in seen) + room)
        r.border_min_y, r.border_max_y = max(0.0, min(v.y for v in seen) - room), min(1.0, max(v.y for v in seen) + room)

    def along(self):
        """The blade in the world: its grip, the way it points, its flat's normal (render_chars.gear_weapon's axes)."""
        b, pb = self.rig.data.bones["hand_r"], self.rig.pose.bones["hand_r"]
        m = self.rig.matrix_world @ pb.matrix @ b.matrix_local.inverted()
        m3 = b.matrix_local.to_3x3()
        z, y = (m3 @ Vector((0, 0, 1))).normalized(), (m3 @ Vector((0, 1, 0))).normalized()
        grip = b.head_local + (b.tail_local - b.head_local).normalized() * 0.08 / self.rig.scale.x
        return m @ grip, (m.to_3x3() @ z).normalized(), (m.to_3x3() @ z.cross(y)).normalized()

    def _eye(self):
        return (bpy.context.scene.camera.matrix_world.to_3x3() @ Vector((0, 0, 1))).normalized()

    def _rolls(self):
        """How far the blade is turned about its own length in each frame (radians), so that the camera sees its flat. It has
        two sides, so there are two ways each time: those that together turn it least, in his own grip as he starts and ends."""
        eye = self._eye()
        ways = []
        for i in range(len(self.poses)):
            self._put(i)
            _, way, flat = self.along()
            want = eye - way * eye.dot(way)
            if want.length < 0.05:      # it points at the camera: there is no flat to show
                ways.append(ways[-1] if ways else [0.0])
                continue
            at = math.atan2(way.dot(flat.cross(want.normalized())), flat.dot(want.normalized()))      # from the flat to where it should face
            both = [at, at - math.copysign(math.pi, at)]
            ways.append([math.copysign(max(0.0, abs(a) - math.acos(FLAT)), a) * EASE.get(i, 1.0) for a in both])
        ends = lambda i: 4.0 if i in (0, len(ways) - 1) else 0.3
        best = [(ends(0) * abs(a), [a]) for a in ways[0]]
        for i, w in enumerate(ways[1:], 1):
            best = [min(((c + abs(a - path[-1]) + ends(i) * abs(a), path + [a]) for c, path in best), key=lambda v: v[0]) for a in w]
        return min(best, key=lambda v: v[0])[1]

    def _roll(self, i, fresh):
        """Turns the blade so, and shines on its flat (GLINT)."""
        if fresh:
            self.rolls = self._rolls()
            self._put(i)
        self.turned = self.rolls[i]
        for o, m in self.blade:
            o.matrix_basis = m
        bpy.context.view_layer.update()
        eye = self._eye()
        grip, way, flat = self.along()
        r = Matrix.Translation(grip) @ Matrix.Rotation(self.turned, 4, way) @ Matrix.Translation(-grip)
        for o, _ in self.blade:
            o.matrix_world = r @ o.matrix_world
        n = Matrix.Rotation(self.turned, 3, way) @ flat
        self.glint.data.energy = GLINT.get(i, 0.0) * self.shine
        self.glint.rotation_quaternion = (n * 2 * n.dot(eye) - eye).to_track_quat("Z", "Y")     # from where the flat mirrors it to us
        bpy.context.view_layer.update()


# ------------------------------------------------------------------ a look at it

def _stage(weapon, g):
    import render_chars as R
    R.fetch_ual()
    spec = dict(R.CHARS["hero_sellsword_%s_bare" % g], frame=FRAME, feet=FEET)
    rig, _, src = R.setup_ue(spec)
    before = set(bpy.data.objects)
    R.gear_weapon(rig, weapon)
    sw = Swing(rig, src, [o for o in bpy.data.objects if o not in before])
    sw.shine = R.WEAPONS[weapon].get("shine", 1.0)
    return R, rig, sw, R.facing_offset(rig, "ball_l")


def measure(weapon):
    R, rig, sw, off = _stage(weapon, "m")
    w = R.WEAPONS[weapon]
    px = R.CHAR_PX / (1.83 * math.cos(R.ELEV))
    eye = Vector((0, -math.cos(R.ELEV), math.sin(R.ELEV)))
    print("frame: px of blade / share of its flat, degrees it is turned, facing " + " ".join("%6d" % d for d in R.DIRS))
    rows, tip = [[] for _ in KEYS], [0.0] * len(KEYS)
    for d in R.DIRS:
        rig.rotation_euler = (0, 0, off - math.radians(d))
        bpy.context.view_layer.update()
        for i in range(len(KEYS)):
            sw.pose(i)
            _, way, flat = sw.along()
            flat = Matrix.Rotation(sw.turned, 3, way) @ flat
            seen = (way - eye * way.dot(eye)).length * w["length"] * px
            rows[i].append("%3d/%.1f %4d" % (seen, abs(flat.dot(eye)), math.degrees(sw.turned)))
            tip[i] = (sw.along()[0] + way * w["length"]).z
    for i, r in enumerate(rows):
        r.append("  tip %.2f m up" % tip[i])
        print("%2d%s %s" % (i, " blow" if i == BLOW else "     ", " ".join(r)))


def draft(out, dirs, weapon, g):
    from PIL import Image, ImageDraw
    R, rig, sw, off = _stage(weapon, g)
    bpy.context.scene.cycles.samples = 6
    W, H, X, Y, cols = 220, 170, FRAME // 2 - 90, FEET - 125, 7
    lines = -(-len(KEYS) // cols)
    im = Image.new("RGB", (W * cols, H * lines * len(dirs)), (70, 62, 55))
    dr = ImageDraw.Draw(im)
    tmp = out + ".frame.png"
    for k, d in enumerate(dirs):
        rig.rotation_euler = (0, 0, off - math.radians(d))
        foe = [(0, -64), (48, -32), (96, 0), (48, 32), (0, 64), (-48, 32), (-96, 0), (-48, -32)][d // 45]
        for i in range(len(KEYS)):
            sw.pose(i)
            sw.window()
            R.render_frame(rig, tmp)
            c = Image.open(tmp).crop((X, Y, X + W, Y + H))
            x, y = i % cols * W, (k * lines + i // cols) * H
            fx, fy = x + FRAME // 2 - X, y + FEET - Y
            body = lambda: dr.rectangle((fx + foe[0] - 9, fy + foe[1] - 78, fx + foe[0] + 9, fy + foe[1] - 3), fill=(104, 95, 84))
            for q in ((0, 0), foe):
                dr.ellipse((fx + q[0] - 14, fy + q[1] - 6, fx + q[0] + 14, fy + q[1] + 6), fill=(42, 36, 31))
            if foe[1] <= 0:
                body()
            im.paste(c, (x, y), c)
            if foe[1] > 0:
                body()
            dr.text((x + 3, y + 2), "%d  %d%s" % (d, i, " BLOW" if i == BLOW else ""), fill=(230, 220, 200))
    os.remove(tmp)
    im.save(out)


if __name__ == "__main__":
    sys.path.insert(0, HERE)
    a = sys.argv[1:]
    if a[0] == "--measure":
        measure(a[1] if len(a) > 1 else "sabre")
    else:
        draft(a[0], [int(v) for v in (a[1] if len(a) > 1 else "90,180").split(",")], a[2] if len(a) > 2 else "sabre", a[3] if len(a) > 3 else "m")
