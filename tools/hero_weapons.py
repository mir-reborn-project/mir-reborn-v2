"""The hero's weapons as swept meshes (T198), for render_chars.gear_weapon: a WEAPONS row with a `make` is built here.

Everything is made in the weapon's own space, in metres from the middle of the fist: `d` along it out of the fist, `e` toward its
cutting edge (his knuckles, the foe), `u` through its thickness; `place` puts it in the hand. So a photo lies along a blade the same
way in every picture. A blade's curve carries its point AWAY from the edge (`sweep`): the outside of the curve is what cuts, and
the owner saw at once that it had been the other way round (2026-12-26).

The hatchet, the cutlass and the bell are built after the owner's three photographs (2026-12-27; reference only, not in this public
repository), with two changes they agreed to: the cutlass's curve turned, the bell wider and without its loops (at the game's size
it was an arrow).
"""
import math
import random

import bpy
from mathutils import Matrix, Vector


# ------------------------------------------------------------------ materials: a photo's grain, stains, worn places

def _mix(nt, fac, a, b):
    m = nt.nodes.new("ShaderNodeMix")
    m.data_type = "RGBA"
    for v, n in ((fac, "Factor"), (a, "A"), (b, "B")):
        if isinstance(v, bpy.types.NodeSocket):
            nt.links.new(v, m.inputs[n])
        else:
            m.inputs[n].default_value = v
    return m.outputs["Result"]


def _ramp(nt, v, lo, hi, to=(0.0, 1.0)):
    m = nt.nodes.new("ShaderNodeMapRange")
    for n, x in zip(("From Min", "From Max", "To Min", "To Max"), (lo, hi, *to)):
        m.inputs[n].default_value = x
    nt.links.new(v, m.inputs["Value"])
    return m.outputs["Result"]


def _noise(nt, scale, detail=5.0):
    tc, n = nt.nodes.new("ShaderNodeTexCoord"), nt.nodes.new("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value, n.inputs["Detail"].default_value = scale, detail
    nt.links.new(tc.outputs["Object"], n.inputs["Vector"])
    return n.outputs["Fac"]


def stuff(R, name, asset, scale, rgb, rough=0.7, metal=0.0, bump=0.4, stain=None, patches=0.5, worn=None, shine=0.6, green=None, plain=0.0):
    """The photo `asset` in the colour `rgb` (its own mean brought to it; `scale` one number or one an axis; `plain` 0-1 less of its
    contrast), with patches of `stain` over it, worn to `worn` where the mesh's "edge" is (metal, `shine`) and gone `green` where its
    "green" is."""
    import numpy as np
    m = R.photo_mat(name, asset, 1.0, (0.5, 0.35, 1.0), rough, metal, bump)
    nt = m.node_tree
    bs = nt.nodes["Principled BSDF"]
    next(n for n in nt.nodes if n.type == "MAPPING").inputs["Scale"].default_value = scale if isinstance(scale, tuple) else (scale,) * 3
    px = np.asarray(R.photo_image(asset).pixels[:]).reshape(-1, 4)[:, :3]
    mean = max(0.02, float((px ** 2.2).mean()))
    col = _mix(nt, plain, bs.inputs["Base Color"].links[0].from_socket, (mean, mean, mean, 1))
    mul = nt.nodes.new("ShaderNodeMix")
    mul.data_type, mul.blend_type, mul.clamp_result = "RGBA", "MULTIPLY", False
    mul.inputs["Factor"].default_value = 1.0
    mul.inputs["B"].default_value = tuple(c ** 2.2 / mean for c in rgb) + (1,)
    nt.links.new(col, mul.inputs["A"])
    col = mul.outputs["Result"]
    if stain:
        col = _mix(nt, _ramp(nt, _noise(nt, 26.0), 0.62 - patches * 0.3, 0.72 - patches * 0.2), col, R._lin(stain))
    if green:
        at = nt.nodes.new("ShaderNodeAttribute")
        at.attribute_name = "green"
        add = nt.nodes.new("ShaderNodeMath")
        nt.links.new(at.outputs["Fac"], add.inputs[0])
        nt.links.new(_ramp(nt, _noise(nt, 40.0), 0.3, 0.7, (-0.45, 0.35)), add.inputs[1])
        col = _mix(nt, _ramp(nt, add.outputs["Value"], 0.25, 0.75), col, R._lin(green))
    if worn:
        at = nt.nodes.new("ShaderNodeAttribute")
        at.attribute_name = "edge"
        add = nt.nodes.new("ShaderNodeMath")
        nt.links.new(at.outputs["Fac"], add.inputs[0])
        nt.links.new(_ramp(nt, _noise(nt, 70.0, 8.0), 0.3, 0.7, (-0.4, 0.25)), add.inputs[1])
        k = _ramp(nt, add.outputs["Value"], 0.35, 0.7)
        col = _mix(nt, k, col, R._lin(worn))
        nt.links.new(_ramp(nt, k, 0, 1, (metal, shine)), bs.inputs["Metallic"])
        nt.links.new(_ramp(nt, k, 0, 1, (rough, 0.42)), bs.inputs["Roughness"])
    nt.links.new(col, bs.inputs["Base Color"])
    return m


# ------------------------------------------------------------------ shapes, in the weapon's own space: Vector((u, e, d))

def upright(R, asset):
    """The photo turned a quarter, so that boards laid across it run along a haft; its name."""
    import os
    name = asset + "_upright"
    path = os.path.join(R.CACHE, name + "_diff_1k.jpg")
    if not os.path.exists(path):
        from PIL import Image
        from polyhaven import photo
        photo(asset).transpose(Image.ROTATE_90).save(path, quality=95)
    return name


def P(e, d, u=0.0):
    return Vector((u, e, d))


def mesh(name, verts, faces, mat, edge=None, green=None, sharp=32, solid=0.0, bevel=0.0):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], faces)
    for n, vals in (("edge", edge), ("green", green)):
        me.attributes.new(n, "FLOAT", "POINT").data.foreach_set("value", vals if vals is not None else [0.0] * len(verts))
    me.materials.append(mat)
    me.validate()
    me.shade_smooth()
    me.set_sharp_from_angle(angle=math.radians(sharp))
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    if solid:
        s = o.modifiers.new("solid", "SOLIDIFY")
        s.thickness, s.offset = solid, 0.0
    if bevel:
        b = o.modifiers.new("bevel", "BEVEL")
        b.width, b.segments, b.limit_method = bevel, 2, "ANGLE"
    return o


def loft(rings, closed=True, caps=True):
    n, f = len(rings[0]), []
    for r in range(len(rings) - 1):
        for j in range(n if closed else n - 1):
            k = (j + 1) % n
            f.append((r * n + j, r * n + k, (r + 1) * n + k, (r + 1) * n + j))
    if caps and closed:
        f += [tuple(reversed(range(n))), tuple(range((len(rings) - 1) * n, len(rings) * n))]
    return [v for r in rings for v in r], f


def rod(name, pts, radii, mat, n=14, edge=0.0, oval=1.0, wob=0.0, seed=1):
    """A tube through `pts`; `oval` squashes it across u; `wob` beats it out of round."""
    rng = random.Random(seed)
    rings, m = [], len(pts)
    ph = [rng.uniform(0, 6.28) for _ in range(3)]
    for i, p in enumerate(pts):
        way = (pts[min(i + 1, m - 1)] - pts[max(i - 1, 0)]).normalized()
        a = way.cross(Vector((1, 0, 0)))
        a = (a if a.length > 0.1 else way.cross(Vector((0, 1, 0)))).normalized()
        b = way.cross(a).normalized()
        r = radii[i] if isinstance(radii, (list, tuple)) else radii
        ring = []
        for j in range(n):
            t = 2 * math.pi * j / n
            k = 1 + wob * (math.sin(2 * t + ph[0] + i * 0.35) + math.sin(3 * t + ph[1] - i * 0.5) + math.sin(i * 1.3 + ph[2]))
            ring.append(p + (a * math.cos(t) + b * math.sin(t) * oval) * r * k)
        rings.append(ring)
    v, f = loft(rings)
    return mesh(name, v, f, mat, edge=[edge] * len(v))


def smooth(pts, n):
    """A Catmull-Rom line of `n` points through `pts` (Vectors or numbers)."""
    out, m = [], len(pts) - 1
    for i in range(n):
        x = i / (n - 1) * m
        k = min(int(x), m - 1)
        t = x - k
        a, b, c, d = (pts[max(0, min(m, k + j))] for j in (-1, 0, 1, 2))
        out.append((b * 2 + (c - a) * t + (a * 2 - b * 5 + c * 4 - d) * t * t + (b * 3 - a - c * 3 + d) * t * t * t) * 0.5)
    return out


def turned(name, rows, mat, n=26, edge=None, sharp=48):
    """A thing turned round the weapon's own line: `rows` of (radius, d), rounded between them."""
    if len(rows) > 4:
        m = (len(rows) - 1) * 3 + 1
        near = [edge[int(round(i / 3))] for i in range(m)] if edge else None
        rows, edge = [(max(0.002, v.x), v.y) for v in smooth([Vector((r, d)) for r, d in rows], m)], near
    rings = [[P(r * math.cos(2 * math.pi * j / n), d, r * math.sin(2 * math.pi * j / n)) for j in range(n)] for r, d in rows]
    v, f = loft(rings)
    return mesh(name, v, f, mat, edge=[(edge[i] if edge else 0.0) for i in range(len(rows)) for _ in range(n)], sharp=sharp)


def wrap(name, d0, d1, radius, turns, thick, mat, line=None, seed=1, loose=0.0):
    """A cord or a strap wound round the haft from d0 to d1, not quite evenly; `line(d)`: the haft's middle there."""
    rng = random.Random(seed)
    ph, n, pts = rng.uniform(0, 6.28), int(abs(turns) * 18), []
    for i in range(n + 1):
        k = i / n
        d = d0 + (d1 - d0) * k + 0.006 * loose * math.sin(k * 21 + ph)
        t = 2 * math.pi * turns * k + ph
        r = (radius(d) if callable(radius) else radius) + thick * 0.55 + thick * 0.35 * loose * math.sin(k * 37 + ph)
        c = line(d) if line else P(0, d)
        pts.append(c + P(r * math.cos(t), loose * 0.012 * math.sin(t + ph), r * math.sin(t)))
    return rod(name, pts, thick, mat, 7)


def sweep(name, mat, length, start, front, back, thick, curve, bend=1.0, grind=0.014, nicks=5, n=120, root=None):
    """A blade: from `start` out of the fist, its half-widths toward the edge and the back at `t` (0 to 1) `front(t)`, `back(t)`,
    `thick(t)` half its thickness. Its line turns `curve` radians away from the edge, later along it the greater `bend`; `grind` is
    how wide the ground edge is, which the material wears bright; `root(t)` the share of the material's `green` there. Returns the object and the line."""
    rng = random.Random(name)
    nick = {}
    for _ in range(nicks):
        at, deep = rng.randrange(n // 10, n - n // 8), rng.uniform(0.002, 0.0045)
        for j, k in ((-1, 0.45), (0, 1.0), (1, 0.3)):
            nick[at + j] = deep * k
    pos, rings, edge, line = P(0, start), [], [], []
    for i in range(n + 1):
        t = i / n
        a = curve * t ** bend
        way, across = P(-math.sin(a), math.cos(a)), P(math.cos(a), math.sin(a))
        f, b, th = front(t), back(t), thick(t)
        w = max(f + b, 0.0006)
        g = f - min(grind, w * 0.45)                          # where the ground edge starts
        lip = f - min(nick.get(i, 0.0), w * 0.3)
        at = lambda e, u: pos + across * e + Vector((u, 0, 0))
        mid = g - w * 0.02
        rings.append([at(lip, 0), at(g, th * 0.86), at(mid, th), at(-b, th * 0.7),
                      at(-b, -th * 0.7), at(mid, -th), at(g, -th * 0.86)])
        edge += [1.0, 0.55, 0.0, 0.25, 0.25, 0.0, 0.55]
        line.append((pos.copy(), way, across))
        pos = pos + way * length / n
    v, f = loft(rings)
    return mesh(name, v, f, mat, edge=edge, green=[root(i / n) if root else 0.0 for i in range(n + 1) for _ in range(7)], sharp=22), line


def taper(t, at, power=0.6):
    """1 until `at`, then down to 0 at the point."""
    return 1.0 if t <= at else max(0.0, (1 - t) / (1 - at)) ** power


def quillons(name, reach, mat, d=0.05, r=0.011, droop=0.0, end=1.5):
    """A cross guard: a bar through the hilt, thicker in the middle and at its ends."""
    ts = [-1, -0.94, -0.8, -0.45, -0.15, 0, 0.15, 0.45, 0.8, 0.94, 1]
    rs = [0.5, end, end * 0.95, 0.85, 1.25, 1.5, 1.25, 0.85, end * 0.95, end, 0.5]
    return rod(name, [P(reach * t, d + droop * t * t) for t in ts], [r * k for k in rs], mat, 12, edge=0.12)


# ------------------------------------------------------------------ the two turned swords

def rusty(R):
    """The Rusty Shortsword as it was (0.55 m, straight, a short bar guard), one eaten blade in place of six slabs."""
    rust = stuff(R, "w_rust", "rusty_metal_02", 9.0, (0.35, 0.235, 0.16), 0.85, 0.2, 0.8, (0.24, 0.15, 0.1), 0.55, (0.5, 0.43, 0.37), 0.4, plain=0.15)
    bar = stuff(R, "w_rustbar", "rusty_metal_02", 9.0, (0.29, 0.19, 0.13), 0.85, 0.2, 0.7, (0.19, 0.12, 0.085), 0.5, (0.42, 0.34, 0.28), 0.4, plain=0.2)
    hide = stuff(R, "w_oldhide", "brown_leather", 14.0, (0.17, 0.12, 0.085), 0.8, 0.0, 0.5, (0.1, 0.07, 0.05), 0.5)
    half = lambda t: 0.031 * (1 - 0.22 * t) * max(0.0, min(1.0, (1 - t) / 0.2)) ** 0.75
    blade, _ = sweep("rusty", rust, 0.55, 0.05, half, half, lambda t: 0.0068 * (1 - 0.5 * t) * max(0.15, taper(t, 0.88)), 0.0, 1.0, 0.012, 11)
    return [blade, quillons("guard", 0.06, bar, 0.05, 0.0105),
            turned("grip", [(0.0145, 0.045), (0.0165, 0.0), (0.0155, -0.078)], hide, 14),
            wrap("strap", 0.036, -0.07, 0.0158, 7, 0.003, hide, seed=9, loose=0.6),
            turned("pommel", [(0.012, -0.074), (0.022, -0.082), (0.026, -0.098), (0.021, -0.113), (0.007, -0.121)], bar, 28, [0, 0.3, 0.5, 0.3, 0.1])]


def sabre(R):
    """The Ashwood Sabre as it was (0.95 m, a bar guard, pale ash in the grip), one blade in place of six slabs, its edge outside the curve."""
    steel = stuff(R, "w_steel", "rusty_metal_02", (14.0, 14.0, 3.0), (0.56, 0.57, 0.6), 0.42, 0.55, 0.12, (0.47, 0.465, 0.48), 0.2, (0.74, 0.745, 0.76), 0.9, plain=0.75)
    brass = stuff(R, "w_guard", "rusty_metal_02", 9.0, (0.46, 0.36, 0.23), 0.6, 0.35, 0.25, (0.27, 0.21, 0.14), 0.4, (0.66, 0.54, 0.36), 0.7, plain=0.4)
    ash = stuff(R, "w_ash", upright(R, "weathered_brown_planks"), (9.0, 9.0, 2.0), (0.52, 0.42, 0.29), 0.75, 0.0, 0.5, (0.3, 0.22, 0.14), 0.45, plain=0.2)
    blade, _ = sweep("sabre", steel, 0.95, 0.055, lambda t: 0.031 * (1 - 0.18 * t) - 0.0444 * max(0.0, (t - 0.68) / 0.32) ** 2.4,
                     lambda t: 0.022 * (1 - 0.12 * t), lambda t: 0.0062 * (1 - 0.55 * t) * max(0.12, taper(t, 0.9)), 0.55, 1.0, 0.014)
    return [blade, quillons("guard", 0.085, brass),
            turned("grip", [(0.0145, 0.05), (0.0165, 0.03), (0.0175, 0.0), (0.0165, -0.03), (0.0175, -0.06), (0.0185, -0.078)], ash, 16),
            wrap("wire", 0.04, -0.07, 0.0165, 6.5, 0.0016, brass),
            turned("pommel", [(0.012, -0.074), (0.021, -0.08), (0.027, -0.094), (0.026, -0.108), (0.016, -0.12), (0.004, -0.124)], brass, 28, [0, 0.2, 0.5, 0.5, 0.2, 0])]


def fang(R):
    """The Den Mother's Fang: one great tooth, its smooth edge outside the curve, the teeth of its back grown out of it."""
    bone = stuff(R, "w_bone", "lambis_shell", 5.0, (0.6, 0.55, 0.45), 0.3, 0.0, 0.12, (0.5, 0.43, 0.32), 0.35, (0.82, 0.79, 0.71), 0.0, green=(0.29, 0.2, 0.125), plain=0.9)
    horn = stuff(R, "w_horn", "lambis_shell", (12.0, 12.0, 5.0), (0.17, 0.125, 0.1), 0.5, 0.0, 0.4, (0.09, 0.065, 0.05), 0.5, (0.36, 0.29, 0.23), 0.0, plain=0.5)
    hide = stuff(R, "w_hide", "brown_leather", 14.0, (0.21, 0.13, 0.1), 0.75, 0.0, 0.5, (0.11, 0.07, 0.055), 0.5)
    teeth = [(0.1, 0.27, 0.05), (0.28, 0.37, 0.026), (0.38, 0.56, 0.056), (0.575, 0.66, 0.024), (0.67, 0.79, 0.034)]       # from, to, how high: no two alike
    def back(t):
        b = 0.036 * (1 - t) ** 0.62
        for a, z, h in teeth:
            if a <= t < z:      # it leans to the point: a slow rise from its root, a hollow fall
                k = (t - a) / (z - a)
                b += h * (k / 0.82) ** 2.1 if k < 0.82 else h * ((1 - k) / 0.18) ** 1.7
        return b
    blade, _ = sweep("fang", bone, 0.86, 0.045, lambda t: 0.05 * (1 - t) ** 0.55, back, lambda t: 0.019 * (1 - t) ** 0.7 + 0.0008, 0.46, 1.0, 0.015, 4, 220,
                     lambda t: max(0.0, 1.15 - t / 0.17))
    return [blade, quillons("guard", 0.082, horn, 0.045, 0.0115, 0.02, 1.0),
            turned("collar", [(0.019, 0.03), (0.026, 0.04), (0.027, 0.055), (0.023, 0.07)], horn, 16),
            turned("grip", [(0.016, 0.045), (0.0175, 0.0), (0.0165, -0.07)], hide, 14),
            wrap("strap", 0.035, -0.07, 0.0168, 7, 0.0036, hide, seed=4, loose=0.5),
            turned("pommel", [(0.014, -0.066), (0.024, -0.076), (0.028, -0.092), (0.021, -0.11), (0.007, -0.12)], horn, 28, [0, 0.4, 0.6, 0.4, 0.2])]


# ------------------------------------------------------------------ the owner's three

def hatchet(R):
    """The Wrecker's Hatchet: a crooked ash haft in tarred cord, a black pitted head whose beard hooks down and back, its edge worn bare."""
    iron = stuff(R, "w_iron", "rusty_metal_02", 7.0, (0.235, 0.225, 0.22), 0.6, 0.3, 0.8, (0.265, 0.18, 0.125), 0.25, (0.8, 0.76, 0.71), 0.55)
    ash = stuff(R, "w_haft", upright(R, "weathered_brown_planks"), (8.0, 8.0, 1.6), (0.43, 0.34, 0.25), 0.85, 0.0, 0.7, (0.21, 0.165, 0.13), 0.5, plain=0.1)
    cord = stuff(R, "w_cord", "hessian_230", 9.0, (0.13, 0.12, 0.11), 0.7, 0.0, 0.6, (0.07, 0.065, 0.06), 0.5)
    mid = smooth([-0.012, -0.004, 0.006, 0.006, 0.0, -0.004, 0.0, 0.003], 40)
    lo, hi = -0.115, 0.46
    line = lambda d: P(mid[max(0, min(39, int(round((d - lo) / (hi - lo) * 39))))], d)
    rad = smooth([0.0195, 0.0215, 0.0185, 0.0165, 0.017, 0.0185, 0.0195, 0.0185], 40)
    rr = lambda d: rad[max(0, min(39, int(round((d - lo) / (hi - lo) * 39))))]
    pts = [line(lo + (hi - lo) * i / 39) for i in range(40)]
    o = [rod("haft", [pts[0] - P(0.001, 0.007), pts[0] - P(0.0005, 0.005)] + pts + [pts[-1] + P(0, 0.003), pts[-1] + P(0, 0.005)], [0.012, 0.017] + rad + [0.0165, 0.012], ash, 14, wob=0.02, seed=5)]
    for i, (a, b, n) in enumerate(((0.06, 0.37, 21), (0.09, 0.365, -15), (0.055, 0.1, 5), (0.27, 0.375, 9))):
        o.append(wrap("cord%d" % i, a, b, lambda d, i=i: rr(d) + 0.0012 * i, n, 0.0034, cord, line, seed=11 + i, loose=1.0))
    top, S = 0.445, 1.2                 # the head: `S` over the photograph's size
    back_ = [P(-0.004, 0.0), P(-0.004, -0.024), P(0.012, -0.047), P(0.046, -0.05), P(0.078, -0.062), P(0.104, -0.086), P(0.118, -0.112), P(0.118, -0.134), P(0.110, -0.158)]
    edge_ = [P(0.166, 0.012), P(0.1715, -0.012), P(0.1735, -0.036), P(0.1725, -0.06), P(0.168, -0.084), P(0.159, -0.108), P(0.147, -0.13), P(0.130, -0.149), P(0.111, -0.1605)]
    B_, E_ = smooth(back_, 44), smooth(edge_, 44)
    rng, ks = random.Random(3), (0.0, 0.2, 0.42, 0.62, 0.78, 0.86, 0.92, 0.97, 1.0)
    nick = {rng.randrange(3, 40): rng.uniform(0.003, 0.006) for _ in range(5)}
    rings, edge = [], []
    for i, (b, e) in enumerate(zip(B_, E_)):
        root = max(0.0, 1 - i / 15.0)           # thick where it leaves the eye, a plate below
        e = e - (e - b).normalized() * nick.get(i, 0.0)
        row = []
        for k in ks:
            p = b.lerp(e, k)
            if i < 10:          # its top a little hollow; let go slowly, or the rows fold over each other
                p = p + P(0, -0.009 * math.sin(math.pi * k) * (1 - i / 10))
            w = (0.0065 + 0.0105 * root * (1 - k) ** 1.5) * (1 - k ** 3.0) + 0.0004
            row.append((p, w, k))
        ring = [P(p.y, p.z, w) for p, w, _ in row] + [P(p.y, p.z, -w) for p, w, _ in reversed(row)]
        rings.append([P(v.y * S, top + v.z * S, v.x * S) for v in ring])
        wear = [max(0.0, (k - 0.82) / 0.14) for _, _, k in row]
        edge += [max(x, 0.25 if i in (0, 43) else 0) for x in wear + wear[::-1]]
    v, f = loft(rings, caps=False)
    m, last = 2 * len(ks), (len(rings) - 1) * 2 * len(ks)          # its ends in strips: one flat face would bridge the hollow
    for j in range(len(ks) - 1):
        f += [(j + 1, j, m - 1 - j, m - 2 - j), (last + j, last + j + 1, last + m - 2 - j, last + m - 1 - j)]
    o.append(mesh("head", v, f, iron, edge, sharp=30))
    eye = []                                                       # and the eye it hangs by, forged round the haft
    for d, k in ((-0.052, 0.86), (-0.05, 0.97), (-0.03, 1.02), (-0.012, 1.0), (0.004, 0.97), (0.007, 0.88)):
        eye.append([P((-0.001 + 0.030 * k * math.copysign(abs(math.cos(t)) ** 0.7, math.cos(t))) * S, top + d * S,
                      0.0265 * k * math.copysign(abs(math.sin(t)) ** 0.8, math.sin(t)) * S) for t in (2 * math.pi * j / 24 for j in range(24))])
    v, f = loft(eye)
    o.append(mesh("eye", v, f, iron, [0.3 if r in (0, 5) else 0.05 for r in range(6) for _ in range(24)], sharp=40))
    return o


def scallop(name, mat, s, tilt=0.62, reach=0.084, ribs=9):
    """One valve of the cutlass's guard, on side `s` (1 or -1): a fan of ribs from the hilt, dished, leaning out from the blade."""
    na, nr, wide = ribs * 8, 12, math.radians(108)
    v, edge, green = [], [], []
    for i in range(na + 1):
        a = -wide + 2 * wide * i / na
        rib = abs(math.cos(math.pi * ribs * i / na / 1.0))            # 1 on a rib's back, 0 in the groove
        far = reach * (0.76 + 0.24 * math.cos(a)) * (0.955 + 0.045 * rib)
        for j in range(nr + 1):
            r = far * (0.1 + 0.9 * j / nr)
            q = r / reach
            out = s * (0.011 + r * math.sin(tilt) * (1 - 0.5 * q) + 0.0055 * rib * q)
            v.append(P(r * math.sin(a), 0.046 + r * math.cos(a) * math.cos(tilt * 0.7), out))
            edge.append(min(1.0, 0.55 * rib * q + (0.3 if j == nr else 0)))
            green.append(1 - rib)
    f = [(i * (nr + 1) + j, i * (nr + 1) + j + 1, (i + 1) * (nr + 1) + j + 1, (i + 1) * (nr + 1) + j) for i in range(na) for j in range(nr)]
    return mesh(name, v, f, mat, edge, green, sharp=60, solid=0.0042)


def cutlass(R):
    """The Tidewarden's Cutlass: bronze gone sea-green, short and broad, the edge worn back to the metal, a scallop on each side of
    the hilt, a bow over the knuckles."""
    blade_m = stuff(R, "w_sea", "rusty_metal_02", 4.0, (0.28, 0.36, 0.305), 0.64, 0.2, 0.8, (0.245, 0.265, 0.2), 0.45, (0.86, 0.78, 0.61), 0.55)
    cast = stuff(R, "w_cast", "rusty_metal_02", 9.0, (0.34, 0.3, 0.19), 0.6, 0.3, 0.45, (0.25, 0.3, 0.24), 0.5, (0.56, 0.49, 0.33), 0.6, green=(0.22, 0.31, 0.255))
    grip = stuff(R, "w_wet", "brown_leather", 14.0, (0.17, 0.125, 0.105), 0.5, 0.0, 0.5, (0.09, 0.07, 0.06), 0.5)
    shell = stuff(R, "w_barnacle", "lambis_shell", 20.0, (0.6, 0.58, 0.52), 0.8, 0.0, 0.5, (0.36, 0.35, 0.3), 0.5, plain=0.4)
    def front(t):
        f = 0.027 + 0.018 * math.sin(math.pi * min(1.0, t / 0.74) * 0.5) ** 2
        if t > 0.7:         # the edge sweeps up to the point, which lies on the back's line
            k = (t - 0.7) / 0.3
            f = f * (1 - k ** 2.2) - 0.0395 * k ** 2.2
        return f
    back = lambda t: 0.027 + 0.013 * min(1.0, t / 0.6) - 0.004 * math.sin(math.pi * max(0.0, (t - 0.72) / 0.28))
    o, line = sweep("cutlass", blade_m, 0.68, 0.05, front, back, lambda t: 0.0072 * (1 - 0.45 * t) * max(0.12, taper(t, 0.93)), 0.56, 1.5, 0.011, 6)
    o = [o, scallop("shell1", cast, 1), scallop("shell2", cast, -1),
         turned("neck", [(0.017, 0.028), (0.021, 0.034), (0.022, 0.045), (0.017, 0.055)], cast, 16, [0.4, 0.5, 0.4, 0]),
         turned("grip", [(0.0155, 0.035), (0.0175, 0.0), (0.0165, -0.062)], grip, 14), wrap("binding", 0.03, -0.06, 0.0165, 6.5, 0.0042, grip, seed=2, loose=0.3),
         turned("pommel", [(0.018, -0.056), (0.02, -0.062), (0.015, -0.068), (0.025, -0.077), (0.031, -0.093), (0.027, -0.11), (0.013, -0.121), (0.003, -0.124)], cast, 28, [.3, .4, 0, .3, .5, .4, .3, 0])]
    bow = smooth([P(0.05, 0.078), P(0.075, 0.058), P(0.087, 0.02), P(0.084, -0.024), P(0.066, -0.064), P(0.036, -0.09), P(0.012, -0.095)], 28)
    o.append(rod("bow", bow, smooth([0.0075, 0.009, 0.0105, 0.0105, 0.0095, 0.0085, 0.009], 28), cast, 10, 0.25, 0.8))
    rng = random.Random(7)
    for t, e0, m in ((0.84, -0.004, 4), (0.47, -0.017, 5), (0.12, -0.002, 4)):         # barnacles, in three clumps, most to the back
        p, way, across = line[int(t * 120)]
        for s in (1, -1):
            for i in range(m):
                q = p + across * (e0 + rng.uniform(-0.011, 0.011)) + way * rng.uniform(-0.016, 0.016)
                r = rng.uniform(0.0035, 0.0068)
                rows = [(1.0, 0.0), (0.86, 0.45), (0.6, 0.85), (0.42, 0.9), (0.3, 0.55)]
                rings = [[q + across * (k * r * math.cos(a)) + way * (k * r * math.sin(a)) + Vector((s * (0.005 + h * r * 1.2), 0, 0))
                          for a in (2 * math.pi * j / 10 for j in range(10))] for k, h in rows]
                v, f = loft(rings)
                o.append(mesh("barnacle", v, f, shell, sharp=50))
    return o


def bell(R):
    """The Hollow Bell: a squat church bell, cracked, on an oak haft that stands in it where the clapper hung."""
    bronze = stuff(R, "w_bell", "rusty_metal_02", 6.0, (0.27, 0.23, 0.18), 0.5, 0.45, 0.35, (0.2, 0.17, 0.135), 0.2, (0.6, 0.49, 0.34), 0.7, green=(0.31, 0.375, 0.315), plain=0.3)
    oak = stuff(R, "w_oak", upright(R, "weathered_brown_planks"), (9.0, 9.0, 1.6), (0.27, 0.2, 0.15), 0.8, 0.0, 0.7, (0.13, 0.1, 0.08), 0.5, plain=0.1)
    iron = stuff(R, "w_band", "rusty_metal_02", 8.0, (0.23, 0.21, 0.2), 0.65, 0.3, 0.6, (0.24, 0.17, 0.12), 0.25, (0.5, 0.47, 0.44), 0.55)
    o = [rod("haft", [P(0, d) for d in (-0.13, -0.125, -0.1, -0.03, 0.05, 0.15, 0.25, 0.35, 0.45, 0.55)], [0.013, 0.021, 0.0225, 0.0195, 0.019, 0.0195, 0.0195, 0.02, 0.02, 0.02], oak, 14, wob=0.012, seed=8)]
    for i, d in enumerate((-0.088, 0.085, 0.235, 0.335)):
        w, r = 0.0125, 0.0235
        o.append(turned("band%d" % i, [(r - 0.004, d - w), (r, d - w + 0.002), (r + 0.001, d), (r, d + w - 0.002), (r - 0.004, d + w)], iron, 18, [0.4, 0.45, 0.1, 0.45, 0.4]))
        for a in (0.4, 2.5, 4.6):
            c = P(r * math.cos(a), d, r * math.sin(a))
            n = c - P(0, d)
            o.append(rod("nail", [c, c + n * 0.13, c + n * 0.2], [0.0045, 0.004, 0.0015], iron, 8, 0.4))
    W, H, D = 0.125, 0.185, 0.385        # the bell: half its mouth, its height, where its mouth is
    prof = [(1.0, 0.0), (1.015, 0.03), (0.985, 0.07), (0.93, 0.1), (0.935, 0.115), (0.92, 0.13), (0.83, 0.17), (0.745, 0.23), (0.68, 0.32), (0.65, 0.44),
            (0.635, 0.57), (0.63, 0.69), (0.655, 0.715), (0.655, 0.74), (0.625, 0.76), (0.62, 0.83), (0.58, 0.9), (0.48, 0.955), (0.34, 0.985), (0.2, 1.0)]     # it flares
    # late, from an upright waist under a full shoulder: drawn in as a cone it was an arrow's head in the dark
    fine = []                           # rows close enough together that a break in them is not a flight of steps
    for (r0, h0), (r1, h1) in zip(prof, prof[1:]):
        m = max(1, round(math.hypot(r1 - r0, (h1 - h0) * H / W) / 0.022))
        fine += [(r0 + (r1 - r0) * k / m, h0 + (h1 - h0) * k / m) for k in range(m)]
    fine.append(prof[-1])
    n, rng, C = 360, random.Random(21), CRACK
    turns, h, x = [], 0.0, 0.0          # the crack (degrees off its line, by height): it wanders up to the crown, no two reaches alike
    while h < 1.0:
        turns.append((h, x))
        h += rng.choice((0.05, 0.09, 0.2))
        x += rng.uniform(-5.0, 5.0) - x * 0.25
    turns.append((1.01, 0.0))
    def crack(h):
        for (h0, x0), (h1, x1) in zip(turns, turns[1:]):
            if h <= h1:
                return x0 + (x1 - x0) * (h - h0) / (h1 - h0)
        return 0.0
    bite = lambda j: 0.17 * max(0.0, 1 - ((j - C - 21) / 17.0) ** 2) ** 0.6 + 0.012 * math.sin(j * 0.9) + 0.008 * math.sin(j * 2.3)     # the piece gone from the rim
    v, edge, green, shine = [], [], [], {0: 0.5, 1: 0.55, 3: 0.35, 4: 0.6, 5: 0.35, 12: 0.55, 13: 0.55}
    for i, (r, h) in enumerate(fine):
        near = min(range(len(prof)), key=lambda q: abs(prof[q][1] - h) + abs(prof[q][0] - r))
        for j in range(n):
            a, off = 2 * math.pi * j / n, abs((j - C - crack(h) + 180) % 360 - 180)
            dent = 1 + 0.012 * math.sin(2 * a + 1) + 0.008 * math.sin(5 * a + h * 4)
            v.append(P(W * r * dent * math.cos(a), D + H * h, W * r * dent * math.sin(a)))
            edge.append(shine.get(near, 0.24 if 14 <= near <= 18 else 0.0))
            chip = max(0.0, 1 - abs(h - bite(j)) / 0.05) if abs(j - C - 21) < 17 else 0
            green.append(max(0.0, 1 - off / 20.0) * 1.15 + chip + (0.6 if h < 0.1 else 0.3 if h < 0.15 else 0))
    f = []
    for i in range(len(fine) - 1):
        h = (fine[i][1] + fine[i + 1][1]) / 2
        for j in range(n):
            wide = 2.4 * (1 - h) + 0.8 + 0.5 * math.sin(h * 47 + (1 if j > C + crack(h) else 4))
            if abs(j + 0.5 - C - crack(h)) < wide or (abs(j - C - 21) < 17 and h < bite(j)):
                continue
            k = (j + 1) % n
            f.append((i * n + j, i * n + k, (i + 1) * n + k, (i + 1) * n + j))
    f.append(tuple(range((len(fine) - 1) * n, len(fine) * n)))
    o.append(mesh("bell", v, f, bronze, edge, green, sharp=50, solid=0.009))
    import bmesh
    bm = bmesh.new()                    # the break follows the grid in tiny steps: drawn smooth along itself
    bm.from_mesh(o[-1].data)
    rim = {q: [e.other_vert(q) for e in q.link_edges if e.is_boundary] for q in bm.verts if q.is_boundary}
    for _ in range(5):
        to = {q: q.co * 0.4 + (a.co + b.co) * 0.3 for q, (a, b) in ((q, w) for q, w in rim.items() if len(w) == 2)}
        for q, co in to.items():
            q.co = co
    bm.to_mesh(o[-1].data)
    bm.free()
    o.append(turned("boss", [(0.032, D + H * 0.985), (0.03, D + H * 1.015), (0.03, D + H * 1.03), (0.034, D + H * 1.045), (0.033, D + H * 1.07), (0.024, D + H * 1.09), (0.008, D + H * 1.095)], bronze, 20, [0.1, 0.1, 0.1, 0.5, 0.6, 0.5, 0.3]))
    return o


CRACK = 75      # degrees round the bell from his knuckles: the side he carries away from himself
MAKE = {"rusty": rusty, "sabre": sabre, "fang": fang, "hatchet": hatchet, "cutlass": cutlass, "bell": bell}


def place(R, kind, grip, z, y):
    """The weapon's objects, its fist at `grip`, `z` the way it points, `y` the way its edge faces."""
    if kind not in MAKE:
        import class_weapons        # each class's own, and the rare find
        MAKE.update(class_weapons.MAKE)
    objs = MAKE[kind](R)
    m = Matrix((y.cross(z), y, z)).transposed().to_4x4()
    m.translation = grip
    for o in objs:
        o.rotation_mode = "QUATERNION"
        o.matrix_world = m
    bpy.context.view_layer.update()
    return objs
