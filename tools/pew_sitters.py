#!/usr/bin/env python3
"""T207: the drowned who sit in the salt chapel's pews by night (plan/cards/T207.md).

Seven of the village's own dead, made from render_chars.py's people (the Quaternius parts, the library's Sitting_Idle_Loop) and dressed
here by hand: a hood, a kerchief, a brimmed hat, bare wet hair, a shawl, a smock, a long-haired man. We see them from behind, so each is
told by the outline of head and shoulders. What drapes (shawl, kerchief, hair, weed) is laid on the posed body by rays cast at it, so it
clings. Each is posed two or three ways and kept as a still mesh in tools/.cache/pew_sitters/<who>.blend; `seat` puts ROWS' people
into the pews of tools/chapel.py's scene.

    python3 tools/pew_sitters.py [who ...]              # builds them (~10 s each)
    python3 tools/pew_sitters.py --sheet out.png        # each pose from behind and from the side, at twice the game's size
    GREY=1 flat grey (the target panel).

A sitter's own frame: he faces +Y, the pew's seat is z 0 under him, the pew's back is y 0.
"""
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
KEEP = os.path.join(HERE, ".cache", "pew_sitters")
GREY = os.environ.get("GREY") == "1"

M, F = "Male_Peasant", "Female_Peasant"
MR, FR = "Male_Ranger", "Female_Ranger"


def parts(kind, *more):
    return [(kind + "_Body", None), (kind + "_Arms", None), (kind + "_Legs", None),
            (kind + ("_Feet" if "Peasant" in kind else "_Feet_Boots"), None)] + [(m, None) for m in more]


# who: the parts, height, hair, what he wears (`wear`, below), how light his cloth and his hair or head-cloth are (0-1), and his poses:
# name -> degrees (bow: back, neck and head forward; side: back and head to his right; turn: the head to his right)
WHO = {
    "hood": dict(parts=parts(MR), height=1.76, hair="Hair_Buzzed", wear=["hood", "weed"], cloth=0.50, top=0.58,
                 poses={"bowed": dict(bow=(10, 12, 20)), "upright": dict(bow=(2, 4, 6), turn=8)}),
    "kerchief": dict(parts=parts(F), female=True, height=1.76, hair="Hair_Buzzed", wear=["kerchief"], cloth=0.50, top=0.84,
                     poses={"bowed": dict(bow=(8, 14, 18)), "upright": dict(bow=(3, 2, 2)), "leans": dict(bow=(6, 6, 8), side=(-9, -20))}),
    "hat": dict(parts=parts(M), height=1.72, hair="Hair_Buzzed", wear=["hat"], cloth=0.72, top=0.54,
                poses={"bowed": dict(bow=(9, 10, 14)), "upright": dict(bow=(1, 2, 0), turn=-10), "aside": dict(bow=(5, 5, 6), side=(4, 7))}),
    "wet": dict(parts=parts(F), female=True, height=1.84, hair="Hair_Buzzed", wear=["ropes"], cloth=0.80, top=0.42,
                poses={"bowed": dict(bow=(7, 14, 20)), "lifted": dict(bow=(1, -4, -10)), "leans": dict(bow=(5, 6, 8), side=(9, 20))}),
    "shawl": dict(parts=parts(F), female=True, height=1.70, hair="Hair_Buns", wear=["shawl"], cloth=0.44, top=0.74,
                  poses={"bowed": dict(bow=(13, 12, 14)), "upright": dict(bow=(5, 4, 4), turn=6)}),
    "smock": dict(parts=parts(M), height=1.80, hair="Hair_SimpleParted", wear=["smock", "weed"], cloth=0.74, top=0.60,
                  poses={"bowed": dict(bow=(12, 14, 22)), "lifted": dict(bow=(0, -2, -8)), "aside": dict(bow=(5, 6, 8), side=(-5, -9))}),
    "lank": dict(parts=parts(MR), height=1.70, hair=["Hair_Beard"], wear=["ropes", "weed"], cloth=0.66, top=0.40,
                 poses={"bowed": dict(bow=(11, 12, 16)), "upright": dict(bow=(3, 3, 4), side=(0, 5))}),
}

# (side, row) -> its three places from the crag's side to the open side, None an empty one (thirteen of the twenty: the owner, of the first panel: "Fewer of them"):
# (who, pose, m along the pew off his place, m forward, turned by degrees)
# Never the same one twice in a pew or straight behind himself, never all at one height, and no two pews filled alike.
ROWS = {
    ("l", 0): [("smock", "bowed", 0.0, 0.01, 3), None, ("hat", "upright", 0.0, 0.0, 0)],
    ("l", 1): [("wet", "leans", 0.06, 0.0, 0), ("hood", "upright", 0.0, 0.0, 3), None],
    ("l", 2): [("kerchief", "bowed", -0.07, 0.0, -3), ("shawl", "upright", -0.03, 0.0, 4), ("lank", "bowed", 0.06, 0.03, 0)],
    ("l", 3): [None, ("wet", "bowed", 0.06, 0.0, -3), None],
    ("r", 0): [("wet", "lifted", 0.03, 0.0, 2), None, ("hood", "bowed", 0.0, 0.0, -4)],
    ("r", 1): [None, ("smock", "aside", -0.10, 0.0, 2), ("kerchief", "leans", 0.0, 0.0, 0)],
    ("r", 3): [("hat", "aside", 0.18, 0.0, 0), None],
}


# ------------------------------------------------------------------ dressing: all of it on the posed body, in his own frame

class Body:
    """The posed body as something to lay cloth on: `hit` where a ray first meets it."""

    def __init__(self, objs):
        import bpy
        from mathutils.bvhtree import BVHTree
        V, P = [], []
        dg = bpy.context.evaluated_depsgraph_get()
        for o in objs:
            e = o.evaluated_get(dg)
            me = e.to_mesh()
            n = len(V)
            V += [o.matrix_world @ v.co for v in me.vertices]
            P += [[n + i for i in p.vertices] for p in me.polygons]
            e.to_mesh_clear()
        self.v = V
        self.tree = BVHTree.FromPolygons(V, P)

    def hit(self, at, to, far=2.0):
        d = (to - at).normalized()
        return self.tree.ray_cast(at, d, far)[0]

    def off(self, p, gap):
        """p pushed out of the body until it lies `gap` over its skin."""
        q, n, _, d = self.tree.find_nearest(p)
        if q is None:
            return p
        inside = (p - q).dot(n) < 0
        if inside or d < gap:
            return q + n * gap
        return p


def skin(name, grid, mat, thick=0.008, closed=False, smooth=2):
    """A cloth through a grid of points (rows of columns), `thick` thick."""
    import bpy
    n, m = len(grid), len(grid[0])
    F_ = [(i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j) for i in range(n - 1) for j in range(m if closed else m - 1)]
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(p) for r in grid for p in r], [], F_)
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    me.materials.append(mat)
    if smooth:
        s = o.modifiers.new("s", "SMOOTH")
        s.factor, s.iterations = 0.5, smooth
    so = o.modifiers.new("t", "SOLIDIFY")
    so.thickness, so.offset = thick, 0.0
    sub = o.modifiers.new("d", "SUBSURF")
    sub.levels = sub.render_levels = 1
    for p in me.polygons:
        p.use_smooth = True
    return o


def rope(name, pts, r0, r1, mat, sides=6):
    """A tapering strand along pts."""
    from mathutils import Vector
    grid = []
    for i, p in enumerate(pts):
        t = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        a = t.cross(Vector((0.3, 1, 0.1))).normalized()
        b = t.cross(a)
        r = r0 + (r1 - r0) * (i / (len(pts) - 1)) ** (2 if name == "neck" else 1)
        grid.append([p + a * r * math.cos(k * math.tau / sides) + b * r * (1.0 if name == "neck" else 0.7) * math.sin(k * math.tau / sides) for k in range(sides)])
    return skin(name, grid, mat, 0.002, True, 0)


def head_dome(body, H, az, el, gap, reach=0.4):
    """A point on the head, `gap` over it: az degrees round from his right through his back, el up from level; H his head's frame."""
    from mathutils import Vector
    a, e = math.radians(az), math.radians(el)
    c = H @ Vector((0, 0, 0))
    d = (H.to_3x3() @ Vector((math.cos(a) * math.cos(e), -math.sin(a) * math.cos(e), math.sin(e)))).normalized()
    p = body.hit(c + d * reach, c)
    r = min((p - c).length, 0.16) if p else 0.1
    return c + d * (r + gap)


def wear_kerchief(body, H, k, rng):
    """A cloth tied at the nape, its corner hanging down between the shoulders."""
    from mathutils import Vector
    grid = []
    for el in (86, 66, 46, 28, 10, -8, -24):
        row = []
        for az in range(-30, 211, 15):
            low = max(-0.0, abs(az - 90) - 70) / 50.0                          # (it runs up to the brow at the sides)
            e = max(el, -24 + 34 * low)
            bun = 0.045 * math.exp(-((az - 90) / 34) ** 2 - ((e - 6) / 22) ** 2)      # (her knot of hair under it)
            p = head_dome(body, H, az, e, 0.024 + bun + 0.022 * max(0, (4 - el) / 28) + 0.007 * math.sin(abs(az - 90) * 0.19 + el * 0.09))
            row.append(p)
        grid.append(row)
    skin("kerchief", grid, k["top"], 0.008, False, 1)
    nape = head_dome(body, H, 90, -24, 0.03)
    tail = []
    for i in range(7):
        t = i / 6
        w = 0.165 * (1 - t) ** 0.8 + 0.008
        c = nape + Vector((0.012 * math.sin(3 * t), -0.035 * min(1, 2 * t), -0.24 * t))
        tail.append([body.off(c + Vector((w * s, 0.03 * abs(s), 0.02 * abs(s) * (1 - t))), 0.014) for s in (-1, -0.5, 0, 0.5, 1)])
    skin("kerchief_tail", tail, k["top"], 0.008, False, 1)
    kn = [head_dome(body, H, 90 + s, -26, 0.03) for s in (-14, 0, 14)]
    rope("knot", kn, 0.026, 0.024, k["top"])
    for s in (-1, 1):
        rope("end", [kn[1] + Vector((s * 0.09 * t, -0.03 - 0.04 * t, 0.015 * t - 0.09 * t * t)) for t in (0, 0.35, 0.7, 1.0)], 0.022, 0.03, k["top"])


def wear_hood(body, H, k, rng):
    """A deep hood gone limp: close over the skull, its peak slumped back, its skirt lying on the shoulders."""
    from mathutils import Vector
    grid, lop, ph = [], rng.choice((-16, 14)), rng.uniform(0, 6)
    AZ = list(range(-42, 223, 9))
    for el in (87, 68, 48, 30, 12, -6, -22):
        grid.append([head_dome(body, H, az, el, 0.024 + 0.10 * math.exp(-((az - 90 - lop) / 30) ** 2 - ((el - 40) / 20) ** 2) + 0.009 * math.sin(az * 0.16 + ph) * (1 - el / 90)) for az in AZ])
    nk = H @ Vector((0, -0.01, -0.13))
    for t, r in ((0.0, 0.095), (0.35, 0.125), (0.7, 0.175), (1.0, 0.225)):
        row = []
        for az in AZ:
            a = math.radians(az)
            q = nk + Vector((r * 1.12 * math.cos(a), -r * math.sin(a), 0.03 - 0.13 * t * t - 0.03 * max(0, math.sin(a)) * t))
            row.append(body.off(q, 0.03 + (0.008 + 0.014 * t) * math.sin(az * 0.16 + ph)))
        grid.append(row)
    skin("hood", grid, k["top"], 0.014, False, 1)


def wear_hat(body, H, k, rng):
    """A felt hat gone soft with water: a round crown and a wide brim that sags lower behind and at one side."""
    from mathutils import Vector
    tilt = 0.10
    pt = lambda x, y, z: H @ Vector((x, y, z - tilt * -y))
    ph = rng.uniform(0, 6)
    ring = [i * math.tau / 28 for i in range(28)]
    crown = [[pt((r * 1.0) * math.cos(a), r * 1.12 * math.sin(a) - 0.005, z + 0.008 * math.sin(2 * a + ph)) for a in ring]
             for r, z in ((0.118, 0.045), (0.121, 0.085), (0.116, 0.125), (0.098, 0.153), (0.06, 0.158), (0.012, 0.145))]
    skin("crown", crown, k["top"], 0.007, True, 1)
    brim = []
    for r, dz in ((0.116, 0.0), (0.150, -0.004), (0.185, -0.016), (0.215, -0.034), (0.228, -0.044)):
        t = (r - 0.116) / 0.112
        brim.append([pt(r * math.cos(a), r * 1.08 * math.sin(a), 0.05 + dz - t * t * (0.030 * max(0, -math.sin(a)) + 0.022 * math.sin(2 * a + ph) + 0.012 * math.sin(3 * a + 2 * ph))) for a in ring])
    skin("brim", brim, k["top"], 0.009, True, 0)
    band = [[pt((r) * math.cos(a), r * 1.12 * math.sin(a) - 0.005, z) for a in ring] for r, z in ((0.125, 0.052), (0.126, 0.074))]
    skin("band", band, k["dark"], 0.006, True, 0)


def fall(body, p, length, gap, rng, n=11, away=0.0):
    """How a wet strand hangs from p: straight down, lying on whatever is under it."""
    from mathutils import Vector
    out, q = [], p.copy()
    sway, f = rng.uniform(-0.012, 0.012), rng.uniform(0, 6)
    for i in range(n):
        t = i / (n - 1)
        r = Vector((p.x + sway * math.sin(5 * t + f), p.y - away * t, p.z - length * t))
        r.y = min(r.y, q.y + 0.03)
        q = body.off(r, gap)
        out.append(q)
    return out


def wear_ropes(body, H, k, rng):
    """Bare wet hair: a cap plastered to the skull, and ropes of it hanging down the back and over the shoulders."""
    cap = [[head_dome(body, H, az, el, 0.012 + 0.005 * math.sin(az * 0.35 + el)) for az in range(-28, 209, 12)] for el in (88, 68, 48, 28, 8, -10, -24, -38)]
    skin("cap", cap, k["hair"], 0.01, False, 1)
    for i in range(21):
        az = -18 + 216 * i / 20 + rng.uniform(-5, 5)
        back = 1 - min(1, abs(az - 90) / 100)
        p = head_dome(body, H, az, rng.uniform(-8, 6), 0.026)
        pts = [head_dome(body, H, az, 40, 0.014), p] + fall(body, p, rng.uniform(0.34, 0.46) + 0.14 * back, 0.012, rng)[1:]
        rope("lock", pts, rng.uniform(0.019, 0.030), 0.006, k["hair"] if i % 3 else k["lit"])


def wear_shawl(body, H, k, rng):
    """A shawl over the shoulders, its point down the back, clinging."""
    from mathutils import Vector
    nk = H @ Vector((0, 0, -0.13))
    grid = []
    for i in range(12):
        t = i / 11
        row = []
        for j in range(23):
            s = j / 11 - 1                                                      # -1 his left front, 0 the back, 1 his right front
            a = math.radians(90 + 145 * s)
            deep = 0.36 - 0.16 * abs(s)
            up = 1 - (1 - min(1, t / 0.42)) ** 2
            out = Vector((math.cos(a), -math.sin(a), 0))
            z = nk.z + 0.02 - 0.07 * up - deep * max(0.0, t - 0.22) / 0.78
            c = Vector((nk.x, nk.y - 0.02, z))
            reach = 0.07 + 0.42 * up
            p = body.hit(c + out * 0.45 + Vector((0, 0, 0.10 * (1 - t))), c)
            r = min(reach, ((p - c).length if p else 0.12)) + 0.02 + 0.012 * up * math.sin(11 * s + 2 * t)
            q = c + out * r
            row.append(body.off(q, 0.016))
        grid.append(row)
    skin("shawl", grid, k["top"], 0.014, False, 1)
    for j in range(1, 22, 1):                                                   # its fringe
        p = grid[-1][j]
        rope("fringe", fall(body, p, 0.05 + 0.02 * rng.random(), 0.012, rng, 4), 0.006, 0.003, k["top"], 4)


def wear_smock(body, H, k, rng):
    """A fisherman's smock: a short standing collar, wet and heavy."""
    from mathutils import Vector
    nk = H @ Vector((0, -0.005, -0.115))
    ring = [i * math.tau / 24 for i in range(24)]
    coll = [[nk + Vector((r * math.cos(a), r * 1.08 * math.sin(a), z)) for a in ring] for r, z in ((0.088, -0.045), (0.083, -0.01), (0.084, 0.022))]
    skin("collar", coll, k["cloth"], 0.012, True, 0)


def wear_weed(body, H, k, rng, side=1):
    """A strand of weed over one shoulder, hanging down his back."""
    from mathutils import Vector
    nk = H @ Vector((0, -0.01, -0.13))
    for i in range(4):
        x = nk.x + side * (0.085 + 0.022 * i)
        top = body.hit(Vector((x, nk.y, nk.z + 0.3)), Vector((x, nk.y, nk.z - 0.4))) or nk
        pts = [body.off(top + Vector((0, 0.09, -0.07)), 0.018), top + Vector((0, 0.0, 0.02))]
        pts += fall(body, top + Vector((side * 0.01 * i, -0.075, -0.02)), rng.uniform(0.28, 0.46), 0.02, rng, 9)
        o = rope("weed", pts, 0.026, 0.009, k["weed"], 5)
        for v in o.data.vertices:                                                # (frilled at its edge)
            v.co.x += 0.006 * math.sin(v.index * 1.7)


# ------------------------------------------------------------------ stuff

COLD = (0.70, 1.0, 0.84)                                                         # the pale's lean: grey, a little to green


HAIR = 0.44                                                                      # wet, darker than their skin; at 0.17 it was lost on the black water and left them headless


def pale(name, light, src=None, rough=0.6, cloth=False):
    """What they are made of: the cloth's own photo taken down to its lights and darks, pale cold grey-green. `src` a socket of `name`'s node tree."""
    import bpy
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bs = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    bs.inputs["Roughness"].default_value = rough
    bs.inputs["Metallic"].default_value = 0.0
    if GREY:
        for l in list(bs.inputs["Base Color"].links):
            nt.links.remove(l)
        bs.inputs["Base Color"].default_value = (0.42, 0.42, 0.42, 1)
        return m
    v = light ** 2.2
    if src is None:                                                             # (hair, weed and skin: strands and a little noise)
        g = nt.nodes.new("ShaderNodeNewGeometry")
        if cloth:
            from polyhaven import photo
            photo("hessian_230")
            mp = nt.nodes.new("ShaderNodeMapping")
            mp.inputs["Scale"].default_value = (2.6,) * 3
            n = nt.nodes.new("ShaderNodeTexImage")
            n.image = bpy.data.images.load(os.path.join(HERE, ".cache", "hessian_230_diff_1k.jpg"), check_existing=True)
            n.projection, n.projection_blend = "BOX", 0.3
            nt.links.new(g.outputs["Position"], mp.inputs["Vector"])
            nt.links.new(mp.outputs[0], n.inputs[0])
            bw = nt.nodes.new("ShaderNodeRGBToBW")
            nt.links.new(n.outputs["Color"], bw.inputs[0])
            src, lo, hi, a, b = bw.outputs[0], 0.12, 0.42, 0.86, 1.12
        else:
            n = nt.nodes.new("ShaderNodeTexNoise")
            n.inputs["Scale"].default_value, n.inputs["Detail"].default_value = 26.0, 6.0
            nt.links.new(g.outputs["Position"], n.inputs["Vector"])
            src, lo, hi, a, b = n.outputs["Fac"], 0.35, 0.7, 0.72, 1.22
    else:
        bw = nt.nodes.new("ShaderNodeRGBToBW")
        nt.links.new(src, bw.inputs[0])
        src, lo, hi, a, b = bw.outputs[0], 0.02, 0.32, 0.55, 1.35
    r = nt.nodes.new("ShaderNodeMapRange")
    r.inputs["From Min"].default_value, r.inputs["From Max"].default_value = lo, hi
    r.inputs["To Min"].default_value, r.inputs["To Max"].default_value = v * a, v * b
    nt.links.new(src, r.inputs["Value"])
    mx = nt.nodes.new("ShaderNodeMix")
    mx.data_type, mx.blend_type = "RGBA", "MULTIPLY"
    mx.inputs[0].default_value = 1.0
    cc = nt.nodes.new("ShaderNodeCombineColor")
    for i in range(3):
        nt.links.new(r.outputs[0], cc.inputs[i])
    nt.links.new(cc.outputs[0], mx.inputs[6])
    mx.inputs[7].default_value = (*COLD, 1)
    # wet through: folds that run down him, drawn as relief, and dark runs of water in them
    g = nt.nodes.new("ShaderNodeNewGeometry")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (24, 24, 2.6)
    fold = nt.nodes.new("ShaderNodeTexNoise")
    fold.inputs["Scale"].default_value, fold.inputs["Detail"].default_value, fold.inputs["Distortion"].default_value = 1.0, 1.2, 0.5
    nt.links.new(g.outputs["Position"], mp.inputs["Vector"])
    nt.links.new(mp.outputs[0], fold.inputs["Vector"])
    run = nt.nodes.new("ShaderNodeMapRange")
    run.inputs["From Min"].default_value, run.inputs["From Max"].default_value = 0.36, 0.58
    run.inputs["To Min"].default_value, run.inputs["To Max"].default_value = 0.55, 1.08
    nt.links.new(fold.outputs["Fac"], run.inputs["Value"])
    wet = nt.nodes.new("ShaderNodeMix")
    wet.data_type, wet.blend_type = "RGBA", "MULTIPLY"
    wet.inputs[0].default_value = 1.0
    c2 = nt.nodes.new("ShaderNodeCombineColor")
    for i in range(3):
        nt.links.new(run.outputs[0], c2.inputs[i])
    nt.links.new(mx.outputs[2], wet.inputs[6])
    nt.links.new(c2.outputs[0], wet.inputs[7])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = 0.75, 0.03
    nt.links.new(fold.outputs["Fac"], bp.inputs["Height"])
    for k in ("Base Color", "Normal"):
        for l in list(bs.inputs[k].links):
            nt.links.remove(l)
    nt.links.new(wet.outputs[2], bs.inputs["Base Color"])
    nt.links.new(bp.outputs["Normal"], bs.inputs["Normal"])
    return m


def build(who):
    """All of one sitter's poses, each one still mesh, to KEEP/<who>.blend."""
    import bpy
    import render_chars as R
    from mathutils import Matrix, Vector
    w = WHO[who]
    tex = {"MI_Peasant": "Peasant/T_Peasant_BaseColor.png", "MI_Ranger": "Ranger/T_Ranger_BaseColor.png"}
    ue = {"parts": w["parts"], "tex": tex, "hair": w["hair"], "height": w["height"]}
    if w.get("female"):
        ue["body"] = "female"
    rig, meshes, src = R.setup_ue({"ue": ue, "mute": (0.8, 0.9)})
    meshes = [o for o in meshes if not o.name.startswith(("Icosphere", "Sphere"))]      # (the pack's own handle for a bone)
    seen = set()
    for o in meshes:                                                            # everything on him: pale
        for sl in o.material_slots:
            m = sl.material
            if m is None or m.name in seen:
                continue
            seen.add(m.name)
            bs = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
            lk = bs.inputs["Base Color"].links if bs else []
            light = 0.88 if "Regular_" in m.name or "Superhero" in m.name.title() else (HAIR if "Hair" in m.name and "kerchief" not in w["wear"] else w["top"] if "Hood" in o.name else w["cloth"])
            pale(m.name, light, lk[0].from_socket if lk else None)
    k = {"flesh": pale("p_flesh", 0.88), "cloth": pale("p_cloth", w["cloth"], cloth=True), "top": pale("p_top", w["top"], cloth="ropes" not in w["wear"]), "mid": pale("p_mid", w["top"] * 0.6), "hair": pale("p_hair", HAIR, rough=0.3), "lit": pale("p_lit", HAIR * 1.5, rough=0.3), "dark": pale("p_dark", 0.3), "weed": pale("p_weed", 0.10, rough=0.3)}
    act = R.set_action(src, "Sitting_Idle_Loop")
    off = R.facing_offset(rig, "ball_l")
    rig.rotation_euler = (0, 0, off)
    X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))
    rad = math.radians
    done = []
    for n, (pose, p) in enumerate(w["poses"].items()):
        rng = random.Random("%s %s" % (who, pose))
        bpy.context.scene.frame_set(int(act.frame_range[0]) + 9 * n)
        R.pin_root(src)
        R.retarget(src, rig)
        b, s = p.get("bow", (0, 0, 0)), p.get("side", (0, 0))
        for bone, f in (("spine_01", 0.3), ("spine_02", 0.4), ("spine_03", 0.3)):
            R.turn_bone(rig, bone, X, -rad(b[0]) * f)
            R.turn_bone(rig, bone, Y, rad(s[0]) * f)
        R.turn_bone(rig, "neck_01", X, -rad(b[1]))
        R.turn_bone(rig, "Head", X, -rad(b[2]))
        R.turn_bone(rig, "neck_01", Y, rad(s[1]) * 0.5)
        R.turn_bone(rig, "Head", Y, rad(s[1]) * 0.5)
        R.turn_bone(rig, "Head", Z, -rad(p.get("turn", 0)))
        bpy.context.view_layer.update()
        body = Body(meshes)
        # his head's frame: the middle of the skull, up along the head, forward out of the face
        hb = rig.pose.bones["Head"]
        rest = rig.data.bones["Head"]
        D = (rig.matrix_world @ hb.matrix) @ (rig.matrix_world @ rest.matrix_local).inverted()
        c = D @ (R.head_centre(rig) + Vector((0, -0.005, 0.02)))
        H = Matrix.Translation(c) @ D.to_3x3().to_4x4()
        before = set(bpy.data.objects)
        s3 = rig.matrix_world @ rig.pose.bones["spine_03"].matrix.translation
        nk, nb = H @ Vector((0, -0.012, -0.03)), rig.matrix_world @ rig.pose.bones["neck_01"].matrix.translation
        rope("neck", [nk, nk.lerp(nb, 0.5), nb, nb.lerp(s3, 0.35) + Vector((0, 0, -0.01))], 0.056, 0.085, k["flesh"], 14)
        for g in w["wear"]:
            globals()["wear_" + g](body, H, k, rng)
        worn = [o for o in bpy.data.objects if o not in before]
        # his seat: z 0 under him, y 0 at his back
        hips = rig.matrix_world @ rig.pose.bones["pelvis"].matrix.translation
        under = min(v.z for v in body.v if abs(v.x - hips.x) < 0.17 and -0.12 < v.y - hips.y < 0.10)
        behind = min(v.y for v in body.v if abs(v.x - hips.x) < 0.2 and 0.12 < v.z - under < 0.46)
        shift = Matrix.Translation(-Vector((hips.x, behind, under)))
        dg = bpy.context.evaluated_depsgraph_get()
        still = []
        for o in meshes + worn:
            me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
            me.transform(shift @ o.matrix_world)
            q = bpy.data.objects.new("still", me)
            bpy.context.scene.collection.objects.link(q)
            still.append(q)
        for o in worn:
            bpy.data.objects.remove(o)
        bpy.ops.object.select_all(action="DESELECT")
        for q in still:
            q.select_set(True)
        bpy.context.view_layer.objects.active = still[0]
        bpy.ops.object.join()
        q = bpy.context.view_layer.objects.active
        q.name = q.data.name = "%s_%s" % (who, pose)
        q.data.shade_smooth()
        done.append(q)
        zs = [v.co.z for v in q.data.vertices]
        print(who, pose, "crown %.2f m over the seat, feet %.2f" % (max(zs), min(zs)), flush=True)
    os.makedirs(KEEP, exist_ok=True)
    for im in bpy.data.images:
        if im.source == "FILE" and im.filepath:
            im.filepath = bpy.path.abspath(im.filepath)
    bpy.data.libraries.write(os.path.join(KEEP, who + ("_grey" if GREY else "") + ".blend"), set(done), fake_user=True)


def bring(who):
    """who's still meshes, brought into the open scene: pose -> mesh."""
    import bpy
    f = os.path.join(KEEP, who + ("_grey" if GREY else "") + ".blend")
    with bpy.data.libraries.load(f, link=False) as (a, b):
        b.objects = list(a.objects)
    out = {o.name.split(".")[0][len(who) + 1:]: o.data for o in b.objects}
    for o in b.objects:
        bpy.data.objects.remove(o)
    return out


def seat(k, side, rows):
    """Seats ROWS' people of one side ("l", "r") in the open chapel scene; rows: row -> the pew's (root, length)."""
    import bpy
    kept = {}
    out = []
    for (s, row), people in ROWS.items():
        if s != side:
            continue
        root, length = rows[row]
        n = len(people)
        for i, one in enumerate(people):
            if one is None:
                continue
            who, pose, dx, dy, turn = one
            if who not in kept:
                kept[who] = bring(who)
            o = bpy.data.objects.new("sitter_%s%d_%d" % (side, row, i), kept[who][pose])
            bpy.context.scene.collection.objects.link(o)
            o.parent = root
            room = length - 0.12
            o.location = (-room / 2 + room * (i + 0.5) / n + dx, -0.17 + dy, 0.455)
            o.rotation_euler = (0, 0, -math.radians(turn))
            o["sitter"] = True
            o["row"] = row
            out.append(o)
    return out


def sheet(path):
    """Every pose from behind, as the pews turn them, and from his right: twice the game's size."""
    import bpy
    import render_props3d as P3
    from PIL import Image, ImageDraw
    import tempfile
    names = [(w, p) for w in WHO for p in WHO[w]["poses"]]
    W, H = 100, 100
    out = Image.new("RGB", (W * 2 * len(names), H * 4 + 20), (58, 62, 60))
    with tempfile.TemporaryDirectory() as tmp:
        sc = P3.new_scene(W * len(names), H, W // 2, 74, 2.0)
        sc.cycles.samples = 6
        kept = {w: bring(w) for w in WHO}
        objs = []
        px = 1 / 64.5
        for i, (w, p) in enumerate(names):
            o = bpy.data.objects.new("s", kept[w][p])
            sc.collection.objects.link(o)
            o.location = (i * W * px, 0, 0.3)
            objs.append(o)
        for r, ang in enumerate((-45, 45)):
            for o in objs:
                o.rotation_euler = (0, 0, math.radians(ang))
            sc.render.filepath = os.path.join(tmp, "s.png")
            bpy.ops.render.render(write_still=True)
            im = Image.open(sc.render.filepath).convert("RGBA")
            out.paste(im, (0, r * H * 2), im)
    d = ImageDraw.Draw(out)
    for i, (w, p) in enumerate(names):
        d.text((i * W * 2 + 6, H * 4 + 4), "%s, %s" % (w, p), fill=(220, 220, 210))
    out.save(path)


if __name__ == "__main__":
    a = sys.argv[1:]
    if a and a[0] == "--sheet":
        sheet(a[1])
    else:
        for w in a or WHO:
            build(w)
