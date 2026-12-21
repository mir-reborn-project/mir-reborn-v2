"""T131: what the Bones and the Captain's sailors carry and wear, as overlay sets for render_chars.py's `skeleton`.

Every look is a weapon (and a shield) and at most two worn things, built in metres round the boneman standing in his
idle's first frame (he faces +x, his left is +y, z up) and parented to his bones; the body itself is a holdout, so a
set holds only the gear, cut where the body covers it (as the hero's weapon sets, `hero_look.gd`).
The Bones hold theirs in the right hand: the pack's Attack strikes with the left arm (frames 4-7), then the right
(11-14), and their bite lands at the second. The sailors' lands at the first, and their Leap strikes with the left.
    CHAR_WHOLE=1   the body drawn too (a target panel)      CHAR_GREY=1   flat grey"""
import math
import os
import random

import bpy
from mathutils import Matrix, Vector

LOOKS = {
    # hand, arm, what is worn; data/monster_types.gd ARMS names the sets
    "bones_sword": ("Right", ["sword", "shield"], ["helm", "cuff"]),
    "bones_axe": ("Right", ["axe"], ["cap", "belt"]),
    "bones_great": ("Right", ["great"], ["cuffs", "belt"]),
    "sailor_cutlass": ("Left", ["cutlass"], ["scarf", "manacles"]),
    "sailor_axe": ("Left", ["axe"], ["manacles", "belt"]),
    "sailor_hook": ("Left", ["hook"], ["tricorn", "belt"]),
}
UP = Vector((0, 0, 1))


# ---- materials: CC0 photos (Poly Haven), graded dark and worn

def _mats(R):
    if os.environ.get("CHAR_GREY"):
        g = R.material("gear_grey", (0.62, 0.6, 0.56), 0.8, 0.0)
        return dict.fromkeys(("iron", "steel", "wood", "leather", "rag", "red", "felt"), g)
    def metal(name, rgb):           # the rust worn back to bright metal at a blade's edges
        m = _tinted(R, name, "rusty_metal_02", 5.0, rgb, 0.62, 0.2, 0.45, 0.45)
        nt = m.node_tree
        bs = nt.nodes["Principled BSDF"]
        src = bs.inputs["Base Color"].links[0].from_socket
        at = nt.nodes.new("ShaderNodeAttribute")
        at.attribute_name = "edge"
        mx = nt.nodes.new("ShaderNodeMix")
        mx.data_type = "RGBA"
        mx.inputs["B"].default_value = R._lin((0.6, 0.58, 0.55))
        nt.links.new(at.outputs["Fac"], mx.inputs["Factor"])
        nt.links.new(src, mx.inputs["A"])
        nt.links.new(mx.outputs["Result"], bs.inputs["Base Color"])
        return m
    iron, steel = metal("g_iron", (0.33, 0.3, 0.275)), metal("g_steel", (0.5, 0.455, 0.42))     # a blade in shade must still show
    return {"iron": iron, "steel": steel,
            "wood": _tinted(R, "g_wood", "weathered_brown_planks", 2.5, (0.56, 0.475, 0.38), 0.85, 0.0, 0.5, 0.4),
            "leather": _tinted(R, "g_leather", "brown_leather", 6.0, (0.27, 0.215, 0.17), 0.8, 0.0, 0.4, 0.4),
            "rag": _tinted(R, "g_rag", "hessian_230", 5.0, (0.5, 0.42, 0.33), 0.95, 0.0, 0.5, 0.6),
            "red": _tinted(R, "g_red", "poly_wool_herringbone", 5.0, (0.52, 0.34, 0.3), 0.95, 0.0, 0.4, 0.7),
            "felt": _tinted(R, "g_felt", "hessian_230", 7.0, (0.52, 0.45, 0.37), 0.95, 0.0, 0.6, 0.7)}


def _tinted(R, name, asset, scale, rgb, rough, metal, bump, wear):
    """A photo's grain in the colour `rgb`: the photo is brought to a mean of 1 and multiplied by it, then stained in
    patches (`wear`, 0-1: how dark), so no surface is one even colour."""
    import numpy as np
    m = R.photo_mat(name, asset, scale, (0.5, 0.45, 1.0), rough, metal, bump)
    img = np.asarray(R.photo_image(asset).pixels[:]).reshape(-1, 4)[:, :3]
    mean = float((img ** 2.2).mean())       # pixels are the file's sRGB values; the nodes work in linear
    nt = m.node_tree
    bs = nt.nodes["Principled BSDF"]
    src = bs.inputs["Base Color"].links[0].from_socket
    mul = nt.nodes.new("ShaderNodeMix")
    mul.data_type, mul.blend_type, mul.clamp_result = "RGBA", "MULTIPLY", False
    mul.inputs["Factor"].default_value = 1.0
    mul.inputs["B"].default_value = tuple(c ** 2.2 / max(mean, 0.02) for c in rgb) + (1,)
    nt.links.new(src, mul.inputs["A"])
    tc, nz, mr, st = (nt.nodes.new("ShaderNode" + n) for n in ("TexCoord", "TexNoise", "MapRange", "Mix"))
    nz.inputs["Scale"].default_value, nz.inputs["Detail"].default_value = 14.0, 4.0
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = 0.45, 0.65
    mr.inputs["To Max"].default_value = wear
    nt.links.new(nz.outputs["Fac"], mr.inputs["Value"])
    st.data_type = "RGBA"
    st.inputs["B"].default_value = tuple(c ** 2.2 * 0.22 for c in rgb) + (1,)
    nt.links.new(mr.outputs["Result"], st.inputs["Factor"])
    nt.links.new(mul.outputs["Result"], st.inputs["A"])
    nt.links.new(st.outputs["Result"], bs.inputs["Base Color"])
    return m


# ---- shapes

def _mesh(name, verts, faces, mat, smooth=True, edge=None, solid=0.0, bevel=0.0):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], faces)
    if edge is not None:
        me.attributes.new("edge", "FLOAT", "POINT").data.foreach_set("value", edge)
    me.materials.append(mat)
    me.validate()
    if smooth:
        me.shade_smooth()
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    if solid:
        m = o.modifiers.new("solid", "SOLIDIFY")
        m.thickness, m.offset = solid, 0.0
    if bevel:
        m = o.modifiers.new("bevel", "BEVEL")
        m.width, m.segments = bevel, 2
    return o


def _rings(rings, closed=True, caps=True):
    """Faces between consecutive rings of equal size (`closed` round each ring), its ends capped."""
    n, faces = len(rings[0]), []
    for r in range(len(rings) - 1):
        for j in range(n if closed else n - 1):
            k = (j + 1) % n
            faces.append((r * n + j, r * n + k, (r + 1) * n + k, (r + 1) * n + j))
    if caps and closed:
        faces += [tuple(reversed(range(n))), tuple(range((len(rings) - 1) * n, len(rings) * n))]
    return [v for r in rings for v in r], faces


def tube(name, pts, radii, mat, n=10, edge=None):
    pts = [Vector(p) for p in pts]
    rings = []
    for i, p in enumerate(pts):
        d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        a = d.cross(UP if abs(d.z) < 0.9 else Vector((1, 0, 0))).normalized()
        b = d.cross(a)
        r = radii[i] if isinstance(radii, (list, tuple)) else radii
        rings.append([p + (a * math.cos(2 * math.pi * j / n) + b * math.sin(2 * math.pi * j / n)) * r for j in range(n)])
    v, f = _rings(rings)
    return _mesh(name, v, f, mat, edge=[edge] * len(v) if edge is not None else None)


def ring(name, c, axis, r, minor, mat, squash=1.0, a0=0.0, a1=2 * math.pi, across=None):
    """A band round `axis`: a full ring or the arc a0..a1; `squash` narrows it across `across`."""
    axis = axis.normalized()
    u = (across or axis.cross(Vector((0.3, 1, 0.1)))).normalized()
    w = axis.cross(u).normalized()
    n = 28
    return tube(name, [c + (u * math.cos(t) * r * squash + w * math.sin(t) * r) for t in
                       (a0 + (a1 - a0) * i / n for i in range(n + 1))], minor, mat, 8)


def blade(name, grip, d, e, length, width, mat, curve=0.0, start=0.05, tip=0.18, one_edge=False, thick=0.008):
    """A blade swept from the fist along `d`, its cutting edge toward `e`: a ridge, thin worn edges, nicks."""
    rng = random.Random(name)
    x = d.cross(e).normalized()
    n = 48
    nick = {rng.randrange(5, n - 6): rng.uniform(0.15, 0.4) * width for _ in range(6)}
    pos, rings, edge = grip + d * start, [], []
    for i in range(n + 1):
        t = i / n
        dd = (d * math.cos(curve * t) + e * math.sin(curve * t)).normalized()
        a = x.cross(dd).normalized()
        point = min(1.0, (1 - t) / tip) ** 0.75
        f = max(0.0008, width * (1 - 0.25 * t) * point - nick.get(i, 0.0))
        b = max(0.0008, width * (0.45 if one_edge else 1 - 0.25 * t) * point)
        th = thick * (1 - 0.6 * t) * max(0.15, point)
        rings.append([pos + a * f, pos + x * th, pos - a * b, pos - x * th])
        edge += [0.9, 0.12, 0.35 if one_edge else 0.9, 0.12]
        pos = pos + dd * length / n
    v, fc = _rings(rings)
    return _mesh(name, v, fc, mat, smooth=False, edge=edge)


def dome(name, c, rx, ry, rz, mat, low=0.0, dents=0.0, seed=1, thick=0.008, ragged=0.0):
    """A half-ellipsoid over the skull, open below, its rim dropped `low`, beaten out of true by `dents`."""
    rng = random.Random(seed)
    ph = [rng.uniform(0, 6.28) for _ in range(4)]
    verts, seg, rows = [], 28, 9
    for r in range(rows):
        lat = (math.pi / 2 + low) * (r + 0.35) / (rows - 0.65)
        rag = ragged * rng.random()
        for j in range(seg):
            a = 2 * math.pi * j / seg
            k = 1 + dents * (math.sin(2 * a + ph[0] + r * 0.5) + math.sin(3 * a + ph[1] - r * 0.8)) * 0.5
            hit = max(0.0, 1 - ((a - 2.2) ** 2 * 3 + (lat - 0.75) ** 2 * 6))          # one deep dent
            k -= dents * 3.2 * hit
            z = math.cos(lat) * rz - (rng.uniform(0, ragged) + rag if r == rows - 1 else 0)
            verts.append(c + Vector((math.sin(lat) * rx * k, 0, 0)) * math.cos(a) + Vector((0, math.sin(lat) * ry * k, 0)) * math.sin(a) + UP * z)
    faces = [(r * seg + j, r * seg + (j + 1) % seg, (r + 1) * seg + (j + 1) % seg, (r + 1) * seg + j)
             for r in range(rows - 1) for j in range(seg)] + [tuple(reversed(range(seg)))]
    return _mesh(name, verts, faces, mat, solid=thick)


def cloth(name, top, side, down, width, length, mat, seed=3, wave=0.02, taper=0.8, holes=True):
    """A hanging strip of cloth: folds, a torn lower edge, a few holes."""
    rng = random.Random(seed)
    nx, ny = 9, 14
    side, down = side.normalized(), down.normalized()
    nrm = side.cross(down).normalized()
    cut = [rng.uniform(0.62, 1.0) for _ in range(nx + 1)]
    verts, faces = [], []
    for y in range(ny + 1):
        t = y / ny
        for x in range(nx + 1):
            s = x / nx - 0.5
            w = width * (1 - (1 - taper) * t)
            verts.append(top + side * s * w + down * length * t * cut[x]
                         + nrm * wave * (0.3 + t) * math.sin(s * 11 + t * 2.0 + seed))
    for y in range(ny):
        for x in range(nx):
            if holes and y > 5 and rng.random() < 0.05:
                continue
            i = y * (nx + 1) + x
            faces.append((i, i + 1, i + nx + 2, i + nx + 1))
    return _mesh(name, verts, faces, mat, solid=0.006)


# ---- the pieces: each gives [(object, bone)]

class Fit:
    """Where things sit on the posed body, in world metres."""

    def __init__(self, rig, body, joints):
        self.J = joints
        dg = bpy.context.evaluated_depsgraph_get()
        names = {g.index: g.name for g in body.vertex_groups}
        ev = body.evaluated_get(dg)
        me = ev.to_mesh()
        self.at = {}
        for v, src in zip(me.vertices, body.data.vertices):
            g = max(src.groups, key=lambda g: g.weight, default=None)
            if g:
                self.at.setdefault(names[g.group], []).append(ev.matrix_world @ v.co)
        ev.to_mesh_clear()

    def box(self, bones):
        p = [v for b in bones for v in self.at.get(b, [])]
        return Vector([min(v[i] for v in p) for i in range(3)]), Vector([max(v[i] for v in p) for i in range(3)])

    def hand(self, s, pitch, out=0.0):
        """The fist's middle, the way a thing held in it points (degrees below level, `out` to his side), its edge."""
        w, e = self.J[s + "Hand"], self.J[s + "Radius"]
        f = (w - e).normalized()
        o = math.radians(out) * (1 if s == "Left" else -1)
        d = Vector((math.cos(math.radians(pitch)) * math.cos(o), math.cos(math.radians(pitch)) * math.sin(o), -math.sin(math.radians(pitch))))
        ed = (f - d * f.dot(d)).normalized()
        return w + f * 0.085, d, ed


def held(kind, fit, s, M):
    b = s + "Hand"
    if kind in ("sword", "cutlass", "great"):
        g, d, e = fit.hand(s, {"sword": 12, "cutlass": 12, "great": 13}[kind], 8)
        x = d.cross(e)
        if kind == "sword":
            o = [blade("sword", g, d, e, 0.76, 0.042, M["steel"]),
                 tube("guard", [g + d * 0.05 + e * t for t in (-0.1, -0.05, 0.05, 0.1)], [0.013, 0.01, 0.01, 0.013], M["iron"], edge=0.1),
                 tube("grip", [g - d * 0.09, g + d * 0.05], 0.015, M["leather"]),
                 tube("pommel", [g - d * 0.13, g - d * 0.115, g - d * 0.095, g - d * 0.08], [0.012, 0.026, 0.026, 0.012], M["iron"], edge=0.1)]
        elif kind == "great":
            o = [blade("great", g, d, e, 1.18, 0.06, M["steel"], start=0.1, tip=0.13, thick=0.011),
                 tube("guard", [g + d * 0.1 + e * t + d * abs(t) * 0.25 for t in (-0.18, -0.09, 0, 0.09, 0.18)], [0.017, 0.012, 0.016, 0.012, 0.017], M["iron"], edge=0.1),
                 tube("grip", [g - d * 0.24, g - d * 0.08, g + d * 0.1], [0.015, 0.018, 0.016], M["leather"]),
                 tube("pommel", [g - d * 0.295, g - d * 0.275, g - d * 0.25, g - d * 0.235], [0.014, 0.033, 0.033, 0.014], M["iron"], edge=0.1)]
        else:       # broad, bent back, a knuckle bow
            o = [blade("cutlass", g, d, e, 0.68, 0.064, M["steel"], curve=-0.5, one_edge=True, tip=0.25),
                 tube("grip", [g - d * 0.08, g + d * 0.05], 0.016, M["leather"]),
                 tube("bow", [g + d * 0.05 - e * 0.05, g + d * 0.05 + e * 0.03, g + d * 0.03 + e * 0.065, g - d * 0.04 + e * 0.062, g - d * 0.09 + e * 0.01], 0.011, M["iron"], edge=0.1)]
        return [(q, b) for q in o]
    if kind == "axe":
        g, d, e = fit.hand(s, 8, 8)
        x = d.cross(e).normalized()
        haft = [g + d * t + e * 0.015 * math.sin(t * 6) for t in (-0.16, 0.0, 0.2, 0.4, 0.56, 0.62)]
        o = [tube("haft", haft, [0.018, 0.016, 0.017, 0.016, 0.018, 0.014], M["wood"])]
        c, rings, edge = g + d * 0.53, [], []       # a bearded head: thick at the haft, flared to a worn edge
        for t, up, dn, th in ((-0.075, 0.045, 0.045, 0.026), (0.02, 0.048, 0.048, 0.03), (0.1, 0.065, 0.09, 0.016), (0.19, 0.11, 0.165, 0.008), (0.265, 0.14, 0.225, 0.001)):
            m = c + e * t
            rings.append([m + d * up + x * th, m - d * dn + x * th, m - d * dn - x * th, m + d * up - x * th])
            edge += [0.9 if t > 0.25 else 0.1] * 4
        v, f = _rings(rings)
        o.append(_mesh("axehead", v, f, M["steel"], smooth=False, edge=edge, bevel=0.002))
        return [(q, b) for q in o]
    if kind == "hook":      # a boat hook: a long pole, an iron spike and a hook turned back from it
        g, d, e = fit.hand(s, 4, 6)
        o = [tube("pole", [g + d * t + UP * 0.012 * math.sin(t * 4) for t in (-0.6, -0.25, 0.1, 0.45, 0.8, 1.0)], [0.017, 0.019, 0.019, 0.018, 0.017, 0.016], M["wood"]),
             tube("socket", [g + d * 0.92, g + d * 1.04], [0.024, 0.018], M["iron"], edge=0.1),
             tube("spike", [g + d * 1.03, g + d * 1.12, g + d * 1.24], [0.017, 0.013, 0.002], M["iron"], edge=0.4),
             tube("barb", [g + d * 1.03 + (d * math.sin(t) * 0.075 + e * (1 - math.cos(t)) * 0.065) for t in (0, 0.6, 1.2, 1.9, 2.6, 3.2)],
                  [0.015, 0.015, 0.014, 0.012, 0.009, 0.003], M["iron"], edge=0.4)]
        return [(q, b) for q in o]
    # the shield, on the other forearm: five warped boards, one rotted short, what is left of an iron rim, a boss
    s = "Left" if s == "Right" else "Right"
    sg = 1 if s == "Left" else -1
    w, el = fit.J[s + "Hand"], fit.J[s + "Radius"]
    n = Vector((0.5, 0.85 * sg, 0.12)).normalized()
    c = el.lerp(w, 0.62) + n * 0.055
    v = (UP - n * UP.dot(n)).normalized()
    u = v.cross(n).normalized()
    rng, R0, out = random.Random(131), 0.27, []
    for i in range(5):
        a, z = -R0 + i * 2 * R0 / 5 + 0.004, -R0 + (i + 1) * 2 * R0 / 5 - 0.004
        cols = [a + (z - a) * k / 5 for k in range(6)]
        hi = [math.sqrt(max(0.004, R0 * R0 - q * q)) * rng.uniform(0.93, 1.0) for q in cols]
        lo = [-math.sqrt(max(0.004, R0 * R0 - q * q)) * rng.uniform(0.93, 1.0) for q in cols]
        if i == 3:
            hi = [h * rng.uniform(0.5, 0.72) for h in hi]
        lift, vs = rng.uniform(-0.004, 0.006), []
        for depth in (0.0, 0.018):
            for edge_ in (hi, lo):
                vs += [c + u * q + v * h + n * (depth + lift - 0.25 * (q * q + h * h)) for q, h in zip(cols, edge_)]
        k = len(cols)
        f = [(2 * k + j, 2 * k + j + 1, 3 * k + j + 1, 3 * k + j) for j in range(k - 1)] + [(j + 1, j, k + j, k + j + 1) for j in range(k - 1)]
        f += [(j, j + 1, 2 * k + j + 1, 2 * k + j) for j in range(k - 1)] + [(k + j + 1, k + j, 3 * k + j, 3 * k + j + 1) for j in range(k - 1)]
        f += [(k, 0, 2 * k, 3 * k), (k - 1, 2 * k - 1, 4 * k - 1, 3 * k - 1)]
        out.append(_mesh("board%d" % i, vs, f, M["wood"], smooth=False, bevel=0.003))
    for a0, a1 in ((-3.0, 0.35), (1.5, 2.4)):
        pts = [c + (u * math.cos(t) + v * math.sin(t)) * R0 * 0.985 + n * (0.009 - 0.25 * R0 * R0) for t in (a0 + (a1 - a0) * i / 18 for i in range(19))]
        out.append(tube("rim", pts, 0.013, M["iron"], 8, edge=0.12))
    out.append(tube("boss", [c + n * t for t in (0.012, 0.02, 0.045, 0.062, 0.07)], [0.085, 0.07, 0.058, 0.034, 0.006], M["iron"], 18, edge=0.18))
    return [(o, s + "Radius") for o in out]


def cuff(fit, s, M, iron=True, r=0.056):
    w, e = fit.J[s + "Hand"], fit.J[s + "Radius"]
    a = e.lerp(w, 0.62)
    f = (w - e).normalized()
    L = 0.14 if iron else 0.07
    o = [tube("cuff", [a, a + f * L * 0.15, a + f * L * 0.85, a + f * L], [r * 1.12, r, r * 0.9, r], M["iron"], 14, edge=0.1)]
    if not iron:        # a manacle: a thick band with a few links of broken chain
        p = a + f * 0.03 + Vector((0.045, 0, 0))
        for i in range(4):
            q = p - UP * (0.043 * i)
            o.append(ring("link", q, Vector((1, 0, 0)) if i % 2 else Vector((0, 1, 0)), 0.028, 0.009, M["iron"]))
    return [(q, s + "Radius") for q in o]


def worn(kind, fit, M, s):
    if kind in ("helm", "cap", "scarf", "tricorn"):
        lo, hi = fit.box(["Head"])
        c = (lo + hi) / 2
        top = [p for p in fit.at["Head"] if p.z > hi.z - (hi.z - lo.z) * 0.6]
        x0, x1, y0, y1 = min(p.x for p in top), max(p.x for p in top), min(p.y for p in top), max(p.y for p in top)
        c = Vector(((x0 + x1) / 2, (y0 + y1) / 2, 0))
        rx, ry = (x1 - x0) / 2, (y1 - y0) / 2
        brow = hi.z - (hi.z - lo.z) * 0.42
        c.z, rz = brow, hi.z - brow
        o = []
        if kind == "helm":
            k = 1.24
            o.append(dome("helm", c, rx * k, ry * k, rz * 1.22, M["iron"], 0.1, 0.05, 5))
            o.append(tube("band", [c + Vector((math.cos(t) * rx * k * 1.02, math.sin(t) * ry * k * 1.02, -0.004)) for t in (2 * math.pi * i / 28 for i in range(29))], 0.012, M["iron"], 8, edge=0.25))
            rng, rows = random.Random(8), []
            for t in (0.0, 0.5, 1.0):
                rows.append([c + Vector((math.cos(a) * (rx * k + 0.055 * t * m), math.sin(a) * (ry * k + 0.055 * t * m), -0.006 - 0.03 * t))
                             for a, m in ((2 * math.pi * j / 32, rng.uniform(0.8, 1.1) if t == 1.0 else 1.0) for j in range(32))])
            v, f = _rings(rows, caps=False)
            o.append(_mesh("brim", v, f, M["iron"], solid=0.008, edge=[e for e in (0.0, 0.1, 0.6) for _ in range(32)]))
            o.append(tube("comb", [c + Vector((math.cos(t) * rx * k * 1.02, 0, math.sin(t) * rz * 1.25)) for t in (0.05 + i * 0.3 for i in range(11))], 0.009, M["iron"], 8, edge=0.3))
            o.append(tube("nasal", [c + Vector((rx * k * 1.02, 0, 0.01)), c + Vector((rx * k * 1.08, 0, -0.045)), c + Vector((rx * k * 1.06, 0, -0.085))], [0.014, 0.012, 0.015], M["iron"], edge=0.25))
        elif kind == "cap":
            o.append(dome("cap", c, rx * 1.14, ry * 1.14, rz * 1.2, M["leather"], 0.16, 0.075, 9, 0.012, 0.03))
            o.append(tube("brim", [c + Vector((math.cos(t) * rx * 1.18, math.sin(t) * ry * 1.18, -0.012 + 0.006 * math.sin(3 * t))) for t in (2 * math.pi * i / 28 for i in range(29))], 0.014, M["leather"], 8))
            for u in (Vector((rx, 0, 0)), Vector((0, ry, 0))):
                o.append(tube("seam", [c + u * 1.18 * math.cos(t) + UP * rz * 1.23 * math.sin(t) for t in (0.1 + i * 0.294 for i in range(11))], 0.007, M["rag"], 6))
            for sg in (1, -1):
                o.append(cloth("flap", c + Vector((-rx * 0.15, sg * ry * 1.18, 0.0)), Vector((1, 0, 0)), Vector((0, sg * 0.15, -1)), 0.12, 0.17, M["leather"], 4 + sg, 0.004, 0.55, False))
        elif kind == "scarf":
            o.append(dome("scarf", c, rx * 1.11, ry * 1.12, rz * 1.1, M["red"], 0.16, 0.06, 12, 0.008))
            o.append(tube("fold", [c + Vector((math.cos(t) * rx * 1.14, math.sin(t) * ry * 1.15, -0.012 + 0.016 * math.cos(t))) for t in (2 * math.pi * i / 28 for i in range(29))], 0.013, M["red"], 8))
            k = c + Vector((-rx * 1.22, 0, -0.03))
            o.append(tube("knot", [k + Vector((0, -0.035, 0)), k + Vector((-0.005, -0.012, 0.004)), k + Vector((-0.005, 0.015, 0)), k + Vector((0, 0.036, -0.004))], [0.018, 0.034, 0.034, 0.018], M["red"]))
            for sg in (1, -1):
                o.append(cloth("tail", k + Vector((-0.01, sg * 0.016, -0.005)), Vector((0.25, 1, 0)), Vector((-0.2, sg * 0.3, -1)), 0.1, 0.32 + 0.05 * sg, M["red"], 7 + sg, 0.01, 1.3, False))
        else:
            o.append(dome("crown", c + Vector((0, 0, 0.01)), rx * 1.1, ry * 1.12, rz * 1.18, M["felt"], 0.05, 0.03, 15, 0.01))
            rng, rings = random.Random(21), []
            for i in range(6):                      # the brim: out at three corners, turned up between them
                t, row = i / 5, []
                for j in range(42):
                    a = 2 * math.pi * j / 42
                    side = 0.5 - 0.5 * math.cos(3 * a)           # 0 at a corner (one in front), 1 between two
                    reach = t * (0.12 * (1 - side) + 0.03 * side) * (rng.uniform(0.8, 1.0) if i == 5 else 1)
                    z = -0.005 + 0.015 * t * (1 - side) + 0.075 * side * t ** 1.2 * (rng.uniform(0.75, 1.0) if i == 5 else 1)
                    row.append(c + Vector((math.cos(a) * (rx * 1.12 + reach), math.sin(a) * (ry * 1.14 + reach), z)))
                rings.append(row)
            v, f = _rings(rings, caps=False)
            o.append(_mesh("brim", v, f, M["felt"], solid=0.01))
        return [(q, "Head") for q in o]
    if kind == "cuff":
        return cuff(fit, s, M)
    if kind == "cuffs":
        return cuff(fit, "Left", M, r=0.058) + cuff(fit, "Right", M, r=0.058)
    if kind == "manacles":
        return cuff(fit, "Left", M, False, 0.052) + cuff(fit, "Right", M, False, 0.052)
    lo, hi = fit.box([b for b in ("LeftPelvis", "RightPelvis", "LowerSpine") if b in fit.at])
    c = (lo + hi) / 2
    c.z = lo.z + (hi.z - lo.z) * 0.62
    rx, ry = (hi.x - lo.x) / 2 * 1.05 + 0.01, (hi.y - lo.y) / 2 * 1.05 + 0.01
    pts = [c + Vector((math.cos(t) * rx, math.sin(t) * ry, 0.03 * math.sin(t) - 0.012 * math.cos(t))) for t in (2 * math.pi * i / 30 for i in range(31))]
    o = [tube("belt", pts, 0.027, M["leather"], 8),
         ring("buckle", c + Vector((rx + 0.014, 0.0, -0.012)), Vector((1, 0, 0)), 0.03, 0.008, M["iron"]),
         cloth("rag", c + Vector((rx + 0.006, 0.055, 0.0)), Vector((0, 1, 0)), Vector((0.1, 0, -1)), 0.21, 0.56, M["rag"], 31, 0.018, 0.75),
         cloth("rag2", c + Vector((-rx - 0.004, -0.05, 0.0)), Vector((0, 1, 0)), Vector((-0.08, 0, -1)), 0.18, 0.4, M["rag"], 33, 0.015, 0.7)]
    return [(q, "LowerSpine") for q in o]


def dress(R, rig, body, look, joints):
    """Builds `look` on the posed body; returns its objects, parented to their bones."""
    s, arms, garb = LOOKS[look]
    fit, M = Fit(rig, body, joints), _mats(R)
    parts = [p for a in arms for p in held(a, fit, s, M)] + [p for g in garb for p in worn(g, fit, M, s)]
    for o, bone in parts:
        mw = o.matrix_world.copy()
        o.parent, o.parent_type, o.parent_bone = rig, "BONE", bone
        bpy.context.view_layer.update()
        o.matrix_world = mw
    if not os.environ.get("CHAR_WHOLE"):
        body.is_holdout = True
    print("gear", look, len(parts), flush=True)
    return [o for o, _ in parts]
