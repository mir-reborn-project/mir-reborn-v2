#!/usr/bin/env python3
"""The dungeons' glowing crystals (owner, 2026-12-31: "the lighting for the dungeons some kind of self glowing crystal", "the drop
offs ... have some glowing lights light them from underneath"), rendered in Blender by the props' camera into one sheet a dungeon:

  tiles/<theme>/crystals.png + data/crystal_cells.gd (name -> x, y, w, h and the pixel that sits on its spot)

  wall_<f>_<n>   a cluster grown from a wall's face, where a torch hung (f 0: a face looking down-left, 1: down-right)
  vein_<f>_<n>   a crack of them from the floor to head height (the gauntlets and the boss chambers have more of these)
  hang_<a>_<n>   a cluster on the broken face under a floor's near edge (a x: the void at +y, y: at +x), on black: drawn added
  under_<a>_<n>  the lip's own rock (render_rocks.py `build_edge`, the same seed, so the same broken edge) lit from below, on black
  drop_<a>_<n>   the same of a chasm's face
  halo           a soft round light

  python3 tools/render_crystals.py [--draft] [name ...]     RENDER_GREY=1: shapes only (the target panel)

Four processes side by side, one core each; what each renders is kept in tools/.cache/crystals/ and packed at the end.
Anchors: a wall piece's is the foot of the wall's face, a hang's, under's and drop's the middle of the tile's near edge."""
import json, math, os, random, subprocess, sys, zlib
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
WORK = os.path.join(HERE, ".cache", "crystals")
sys.path.insert(0, HERE)
THEMES = ("warrens", "hollow")
# linear colours: the crystal's dark, its body, its hottest. Muted at the ends, bright only as light (STYLE.md 4).
HUES = {"warrens": ((0.045, 0.011, 0.002), (0.78, 0.3, 0.045), (1.0, 0.8, 0.44)),
        "hollow": ((0.0, 0.018, 0.026), (0.035, 0.4, 0.45), (0.6, 0.97, 1.0)),
        "salt": ((0.045, 0.088, 0.076), (0.2, 0.375, 0.325), (0.64, 0.87, 0.78))}      # T212: the salt chapel's (tools/chapel.py), paler
STONE = {"warrens": (1.25, 0.95, 0.7), "hollow": (0.95, 1.0, 0.86)}
FACES = {"0": -45, "1": 45, "x": -45, "y": 45}
NAMES = ["wall_%d_%d" % (f, n) for f in (0, 1) for n in range(4)] + ["vein_%d_%d" % (f, n) for f in (0, 1) for n in range(2)] \
    + ["hang_%s_%d" % (a, n) for a in "xy" for n in range(4)] + ["under_%s_%d" % (a, n) for a in "xy" for n in range(4)]
DROPS = ["drop_%s_%d" % (a, n) for a in "xy" for n in range(3)]      # (only the Warrens have a chasm)
UNDER_H = 2.7           # metres of face under a lip: past where its light ends
GLOW = {"under": (0.2, 1.25, 2.25), "drop": (0.5, 1.8, 2.7)}         # metres down: the light begins, is full to, is gone
# (length, radius) in metres of each cluster's great crystals, the first the one it is named by: few and thick (Weatherby, 2026-12-31:
# many thin ones read as a leaf or a flame)
WALL = [((0.86, 0.125), (0.56, 0.1), (0.42, 0.085), (0.3, 0.07)), ((0.72, 0.14), (0.6, 0.095), (0.3, 0.08)),
        ((0.95, 0.115), (0.5, 0.115), (0.46, 0.075), (0.34, 0.09), (0.22, 0.06)), ((0.62, 0.12), (0.4, 0.1), (0.3, 0.07))]
HANG = [((0.84, 0.13), (0.56, 0.1), (0.36, 0.085), (0.26, 0.07)), ((0.6, 0.115), (0.4, 0.085), (0.24, 0.075)),
        ((0.46, 0.1), (0.24, 0.07)), ((0.72, 0.1), (0.62, 0.12), (0.3, 0.08))]
VEIN = [((0.16, ((1.3, 0.175), (0.86, 0.14), (0.6, 0.12), (0.42, 0.1), (0.28, 0.08))), (1.12, ((0.66, 0.11), (0.42, 0.09), (0.26, 0.07)))),
        ((0.1, ((1.05, 0.16), (0.95, 0.13), (0.5, 0.13), (0.3, 0.09))), (0.98, ((0.8, 0.125), (0.46, 0.095), (0.3, 0.075))), (1.62, ((0.4, 0.085), (0.24, 0.065))))]


def crystal(name, base, d, L, r, mat, root, rng, snapped=None):
    """One crystal: a thick six-sided prism, no two sides alike, closed by a short blunt point off its middle, or snapped across
    (`snapped` True or False; None: one in five)."""
    from mathutils import Vector
    import render_props3d as P
    d = Vector(d).normalized()
    u = d.cross(Vector((0, 0, 1)) if abs(d.z) < 0.9 else Vector((1, 0, 0))).normalized()
    v = d.cross(u)
    a0, flat = rng.uniform(0, 1), rng.uniform(0.8, 1.0)
    ang = [a0 + k * math.tau / 6 + rng.uniform(-0.13, 0.13) for k in range(6)]
    rad = [r * rng.uniform(0.88, 1.12) for _ in range(6)]
    by_chance = rng.random() < 0.2
    snapped = by_chance if snapped is None else snapped
    tip = (rng.uniform(-0.3, 0.3), rng.uniform(-0.3, 0.3))
    point = min(0.3, 1.15 * r / L)                                       # its slopes about 45 degrees, however long it is
    V, UV = [], []
    for j, k in enumerate((0.94, 1.0, 0.95, 0.24)):
        for i in range(6):
            if j == 3:
                tt = 1.0 - (0.02 if not snapped else point * 0.8 - 0.05 * math.cos(ang[i] - a0))
                k = 0.24 if not snapped else 0.72
            else:
                tt = (-0.12, 0.45, 1.0 - point + rng.uniform(-0.05, 0.04))[j] - (0.08 if snapped and j == 2 else 0.0)
            off = (u * math.cos(ang[i]) + v * math.sin(ang[i]) * flat) * rad[i] * k
            V.append(Vector(base) + d * (L * tt) + off + ((u * tip[0] + v * tip[1]) * r if j == 3 else Vector()))
            UV.append((max(tt, 0.0), i / 6))
    F = [(j * 6 + i, j * 6 + (i + 1) % 6, j * 6 + 6 + (i + 1) % 6, j * 6 + 6 + i) for j in range(3) for i in range(6)] + [tuple(range(18, 24))]
    o = P.mesh_obj(name, V, F, UV, mat, root)
    b = o.modifiers.new("bevel", "BEVEL")
    b.width, b.segments, b.limit_method = r * 0.07, 1, "ANGLE"
    return o


def crystal_mat(theme, root=1.5, fade=1.3, core=0.4):
    """Cloudy crystal lit from inside: hottest at its root and heart, darker to its edges and point, clouded by a photographed
    marble's veins; glossy, so its faces catch the light. `root`: how
    hot it is there, `fade`: how much of that is gone at its point; `core`: how much darker its edges."""
    import bpy
    import render_props3d as P
    from polyhaven import photo
    if os.environ.get("RENDER_GREY"):
        return P.flat_mat("crystal", (0.62, 0.62, 0.62), 0.5)
    photo("marble_rock_02")
    deep, hue, hot = HUES[theme]
    m = P.flat_mat("crystal", tuple(c * 0.6 for c in deep), 0.16)
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    N, link = nt.nodes.new, nt.links.new

    def math_(op, a, c):
        n = N("ShaderNodeMath")
        n.operation = op
        for k, x in enumerate((a, c)):
            if isinstance(x, (int, float)):
                n.inputs[k].default_value = x
            else:
                link(x, n.inputs[k])
        return n.outputs[0]
    co, im, uv, sep, lw, ob = N("ShaderNodeTexCoord"), N("ShaderNodeTexImage"), N("ShaderNodeUVMap"), N("ShaderNodeSeparateXYZ"), N("ShaderNodeLayerWeight"), N("ShaderNodeObjectInfo")
    im.image = bpy.data.images.load(os.path.join(HERE, ".cache", "marble_rock_02_diff_1k.jpg"))
    im.projection, im.projection_blend = "BOX", 0.3
    mp, bw = N("ShaderNodeMapping"), N("ShaderNodeRGBToBW")
    mp.inputs["Scale"].default_value = (1.5, 1.5, 1.5)
    link(co.outputs["Object"], mp.inputs["Vector"])
    link(mp.outputs["Vector"], im.inputs["Vector"])
    link(im.outputs["Color"], bw.inputs["Color"])
    link(uv.outputs["UV"], sep.inputs["Vector"])
    nz = N("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value, nz.inputs["Detail"].default_value = 4.0, 3.0
    link(co.outputs["Object"], nz.inputs["Vector"])
    vein = N("ShaderNodeMapRange")                                       # the marble's dark cracks, drawn out: they are seen at game size
    for k, x in (("From Min", 0.2), ("From Max", 0.5), ("To Min", 0.35), ("To Max", 1.0)):
        vein.inputs[k].default_value = x
    link(bw.outputs["Val"], vein.inputs["Value"])
    veil = math_("MULTIPLY", vein.outputs["Result"], math_("ADD", 0.62, math_("MULTIPLY", nz.outputs["Fac"], 0.76)))
    along = math_("SUBTRACT", root, math_("MULTIPLY", sep.outputs["X"], fade))    # hot where it leaves the rock, its point nearly clear
    heart = math_("SUBTRACT", 1.0, math_("MULTIPLY", lw.outputs["Facing"], core))
    geo, dot = N("ShaderNodeNewGeometry"), N("ShaderNodeVectorMath")      # each face its own tone, as cut stone has
    dot.operation = "DOT_PRODUCT"
    dot.inputs[1].default_value = (0.62, -0.3, 0.72)
    link(geo.outputs["True Normal"], dot.inputs[0])
    facet = math_("ADD", 0.56, math_("MULTIPLY", dot.outputs["Value"], 0.62))
    own = math_("ADD", 0.86, math_("MULTIPLY", ob.outputs["Random"], 0.28))
    heat = math_("MULTIPLY", math_("MULTIPLY", veil, along), math_("MULTIPLY", math_("MULTIPLY", heart, facet), own))
    ramp = N("ShaderNodeValToRGB")
    e = ramp.color_ramp.elements
    e[0].position, e[0].color = 0.08, (*deep, 1)
    e[1].position, e[1].color = 0.94, (*hot, 1)
    for at, k in ((0.26, 0.3), (0.58, 0.95)):
        mid = e.new(at)
        mid.color = (*(c * k for c in hue), 1)
    link(heat, ramp.inputs["Fac"])
    link(ramp.outputs["Color"], b.inputs["Emission Color"])
    b.inputs["Emission Strength"].default_value = 1.0
    bump = N("ShaderNodeBump")
    bump.inputs["Strength"].default_value, bump.inputs["Distance"].default_value = 0.25, 0.01
    link(veil, bump.inputs["Height"])
    link(bump.outputs["Normal"], b.inputs["Normal"])
    return m


def stone_mat(name="crystal_day"):
    """T212: the same crystal with no light in it: a lump of rock salt. Cloudy and grey-white with a breath of sea-green, clearer at its edges,
    the same marble's veins in it, grains and dirt crusted on its lower half (UV x: how far along it)."""
    import bpy
    import render_props3d as P
    from polyhaven import photo
    if os.environ.get("RENDER_GREY"):
        return P.flat_mat("crystal", (0.62, 0.62, 0.62), 0.5)
    photo("marble_rock_02")
    m = P.flat_mat(name, (0.4, 0.44, 0.41), 0.3)
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    N, link = nt.nodes.new, nt.links.new

    def node(kind, **put):
        n = N(kind)
        for k, x in put.items():
            n.inputs[k.replace("_", " ")].default_value = x
        return n

    def ramp(v, a, c, lo=0.0, hi=1.0):
        n = N("ShaderNodeMapRange")
        for k, x in (("From Min", a), ("From Max", c), ("To Min", lo), ("To Max", hi)):
            n.inputs[k].default_value = x
        link(v, n.inputs["Value"])
        return n.outputs["Result"]

    def mix(a, c, f, blend="MIX"):
        n = N("ShaderNodeMix")
        n.data_type, n.blend_type = "RGBA", blend
        for sock, x in ((n.inputs[0], f), (n.inputs[6], a), (n.inputs[7], c)):
            if isinstance(x, tuple):
                sock.default_value = (*x, 1)
            elif isinstance(x, float):
                sock.default_value = x
            else:
                link(x, sock)
        return n.outputs[2]

    def math_(op, a, c):
        n = N("ShaderNodeMath")
        n.operation = op
        for k, x in enumerate((a, c)):
            if isinstance(x, (int, float)):
                n.inputs[k].default_value = x
            else:
                link(x, n.inputs[k])
        return n.outputs[0]
    co, uv, sep = N("ShaderNodeTexCoord"), N("ShaderNodeUVMap"), N("ShaderNodeSeparateXYZ")
    link(uv.outputs["UV"], sep.inputs["Vector"])
    im = N("ShaderNodeTexImage")
    im.image = bpy.data.images.load(os.path.join(HERE, ".cache", "marble_rock_02_diff_1k.jpg"))
    im.projection, im.projection_blend = "BOX", 0.3
    mp = node("ShaderNodeMapping", Scale=(1.5, 1.5, 1.5))
    link(co.outputs["Object"], mp.inputs["Vector"])
    link(mp.outputs["Vector"], im.inputs["Vector"])
    bw = N("ShaderNodeRGBToBW")
    link(im.outputs["Color"], bw.inputs["Color"])
    cloud, grit = node("ShaderNodeTexNoise", Scale=6.5, Detail=6.0), node("ShaderNodeTexNoise", Scale=38.0, Detail=4.0)
    link(co.outputs["Object"], cloud.inputs["Vector"])
    link(co.outputs["Object"], grit.inputs["Vector"])
    edge = node("ShaderNodeLayerWeight", Blend=0.4)
    vein = ramp(bw.outputs["Val"], 0.24, 0.46)
    col = mix((0.085, 0.115, 0.1), (0.5, 0.52, 0.47), ramp(cloud.outputs["Fac"], 0.42, 0.58))             # clear and milky by turns
    col = mix((0.1, 0.105, 0.085), col, vein)
    col = mix(col, (0.3, 0.37, 0.34), math_("MULTIPLY", edge.outputs["Facing"], 0.5))
    geo, dot = N("ShaderNodeNewGeometry"), N("ShaderNodeVectorMath")                                    # each face its own tone, as in `crystal_mat`
    dot.operation = "DOT_PRODUCT"
    dot.inputs[1].default_value = (0.62, -0.3, 0.72)
    link(geo.outputs["True Normal"], dot.inputs[0])
    face = N("ShaderNodeCombineColor")
    for k in range(3):
        link(ramp(dot.outputs["Value"], -0.5, 0.95, 0.5, 1.12), face.inputs[k])
    col = mix(col, face.outputs["Color"], 1.0, "MULTIPLY")
    dirt = math_("SUBTRACT", math_("ADD", sep.outputs["X"], math_("MULTIPLY", grit.outputs["Fac"], 0.55)), math_("MULTIPLY", vein, 0.06))
    foul = ramp(dirt, 0.95, 0.6)                                                                        # thick at the foot, gone by half way up
    col = mix(col, (0.4, 0.36, 0.28), math_("MULTIPLY", foul, 0.85))
    link(col, b.inputs["Base Color"])
    link(math_("ADD", 0.26, math_("MULTIPLY", foul, 0.6)), b.inputs["Roughness"])
    b.inputs["Subsurface Weight"].default_value, b.inputs["Subsurface Scale"].default_value = 0.35, 0.05
    b.inputs["Subsurface Radius"].default_value = (0.7, 1.0, 0.9)
    bump = node("ShaderNodeBump", Strength=0.45, Distance=0.014)
    link(math_("ADD", vein, math_("MULTIPLY", math_("MULTIPLY", grit.outputs["Fac"], foul), 1.6)), bump.inputs["Height"])
    link(bump.outputs["Normal"], b.inputs["Normal"])
    return m


def worn(o, r, rng, deep=0.2, chips=0):
    """T212: one seen close and alone: its edges knocked in here and there, its faces no longer quite flat, `chips` pieces struck off its edges."""
    import bmesh
    from mathutils import Vector, noise as mn
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=7, use_grid_fill=True)
    bm.verts.index_update()
    ring = {v for e in bm.edges if len(e.link_faces) == 2 and e.calc_face_angle(0.0) > 0.35 for v in e.verts}
    off, bm_n = Vector((rng.uniform(0, 99), rng.uniform(0, 99), 0)), {}
    bm.normal_update()
    for v in bm.verts:
        bm_n[v] = v.normal.copy()
    for v in bm.verts:
        q = v.co / r
        k = 0.02 * mn.noise(q * 1.6 + off)
        if v in ring:
            k += deep * max(0.0, mn.noise(q * 1.1 + off * 1.3) - 0.12) + 0.03 * max(0.0, mn.noise(q * 4.0 + off))
        v.co -= bm_n[v] * k * r
    edge = sorted(ring, key=lambda v: v.index)
    for _ in range(chips):                                               # a flat break across an edge
        c = rng.choice(edge)
        n, at = (bm_n[c] + Vector([rng.uniform(-0.35, 0.35) for _ in range(3)])).normalized(), c.co.copy()
        cut = r * rng.uniform(0.16, 0.34)
        for v in bm.verts:
            over = (v.co - at).dot(n) + cut
            if over > 0 and (v.co - at).length < r * 1.5:
                v.co -= n * over
    bm.to_mesh(o.data)
    bm.free()


def cluster(root, at, axis, sizes, mat, stone, hue, rng, tag="c", collar=1.0):
    """A few great crystals out of one root, the first the greatest and along the axis, the rest leaning away from it, their feet
    touching; round them a collar of the wall's own rock, split and lifted, and lit by them."""
    import bpy
    from mathutils import Vector
    import render_props3d as P
    at, axis = Vector(at), Vector(axis).normalized()
    side = axis.cross(Vector((0, 0, 1))).normalized()
    up = side.cross(axis)
    r0, a = sizes[0][1], rng.uniform(0, math.tau)
    for i, (L, r) in enumerate(sizes):
        if i == 0:
            crystal(tag + "0", at, axis, L, r, mat, root, rng)
            continue
        a += math.tau / max(len(sizes) - 1, 2) * rng.uniform(0.7, 1.25)
        way = side * math.cos(a) + up * math.sin(a) * 0.8
        crystal("%s%d" % (tag, i), at + way * (r0 + r) * rng.uniform(0.62, 0.9), axis + way * rng.uniform(0.28, 0.75), L, r, mat, root, rng)
    swell(tag, at, r0 * 4.0 * collar, stone, root, rng)
    for i in range(3):                                                   # shards of it lifted against the crystals' feet
        b, s = rng.uniform(0, math.tau), r0 * rng.uniform(1.2, 1.9) * collar
        q = at + (side * math.cos(b) + up * math.sin(b)) * (r0 * rng.uniform(1.3, 1.7)) - axis * s * 0.25
        P.scan(rng.choice(P.STONES[:2]), (s * rng.uniform(1.0, 1.5), s * rng.uniform(0.7, 1.0), s * rng.uniform(0.5, 0.75)), q, root, rng.uniform(0, 360),
               (rng.uniform(-35, 35), rng.uniform(-35, 35)), stone, sink=s * 0.3)
    li = bpy.data.lights.new("own", "POINT")                             # its own light on that rock
    li.energy, li.shadow_soft_size, li.color = 260.0 * r0 * r0, 0.12, hue
    lo = bpy.data.objects.new("own", li)
    lo.parent, lo.location = root, at + axis * sizes[0][0] * 0.55 + side * r0 * 1.8 + up * r0 * 1.6
    bpy.context.scene.collection.objects.link(lo)


def swell(name, at, wide, stone, root, rng):
    """The wall's rock swollen and cracked round a cluster's root: a low broken dome on the face (out is -y), broken off at its rim
    (`faded`), so the picture has no edge where it meets the wall."""
    import render_props3d as P
    rings, n, V, UV, F = 9, 22, [], [], []
    lump = [(rng.uniform(0, math.tau), rng.uniform(0.25, 0.8), rng.uniform(0.12, 0.32)) for _ in range(9)]
    for j in range(rings + 1):
        q = j / rings
        for i in range(n):
            a = i / n * math.tau + (j % 2) * math.pi / n
            x, z = q * math.cos(a), q * math.sin(a)
            h = 0.42 * (1 - q * q)
            for la, lr, lw in lump:                                      # flat-topped blocks, as the wall's own are
                h += 0.17 * max(0.0, min(1.0, (lw + 0.12 - math.hypot(x - lr * math.cos(la), z - lr * math.sin(la))) / 0.1))
            h += rng.uniform(-0.035, 0.035)
            V.append((x * wide, -h * wide * (1 - q ** 4), z * wide))
            UV.append((x * wide / 1.4 + at.x, z * wide / 1.4 + at.z))
    F = [(j * n + i, j * n + n + i, j * n + n + (i + 1) % n, j * n + (i + 1) % n) for j in range(rings) for i in range(n)]
    o = P.mesh_obj(name + "_swell", V, F, UV, faded(stone, wide), root)
    o.location = at
    return o


def faded(stone, wide):
    """The stone's material, a copy that ends in a broken edge short of `wide` metres from its object's middle: a soft one read as smoke."""
    m = stone.copy()
    nt = m.node_tree
    N, link = nt.nodes.new, nt.links.new
    out = next(q for q in nt.nodes if q.type == "OUTPUT_MATERIAL")
    was = out.inputs["Surface"].links[0].from_socket
    co, ln, nz, ad, mr, clear, mix = N("ShaderNodeTexCoord"), N("ShaderNodeVectorMath"), N("ShaderNodeTexNoise"), N("ShaderNodeMath"), N("ShaderNodeMapRange"), N("ShaderNodeBsdfTransparent"), N("ShaderNodeMixShader")
    ln.operation, ad.operation = "LENGTH", "MULTIPLY_ADD"
    nz.inputs["Scale"].default_value, nz.inputs["Detail"].default_value, nz.inputs["Roughness"].default_value = 2.2 / wide, 2.0, 0.5
    link(co.outputs["Object"], ln.inputs[0])
    link(co.outputs["Object"], nz.inputs["Vector"])
    link(nz.outputs["Fac"], ad.inputs[0])
    ad.inputs[1].default_value = wide * 0.9
    link(ln.outputs["Value"], ad.inputs[2])
    for k, x in (("From Min", wide * 1.16), ("From Max", wide * 1.22), ("To Min", 0.0), ("To Max", 1.0)):
        mr.inputs[k].default_value = x
    mr.interpolation_type = "SMOOTHSTEP"
    link(ad.outputs["Value"], mr.inputs["Value"])
    link(mr.outputs["Result"], mix.inputs["Fac"])
    link(was, mix.inputs[1])
    link(clear.outputs["BSDF"], mix.inputs[2])
    link(mix.outputs["Shader"], out.inputs["Surface"])
    return m


def draw_piece(theme, name, samples):
    """Renders one piece: (picture, anchor)."""
    import bpy
    import render_props3d as P
    import render_buildings as B
    import render_rocks as R
    R.TILE_M, R.PX_PER_M, R.ELEV, R.OUT = B.TILE_M, B.PX_PER_M, B.ELEV, B.OUT      # (its main() sets them)
    kind, face, n = name.split("_")
    n, grey = int(n), bool(os.environ.get("RENDER_GREY"))
    rng = random.Random(zlib.crc32(("%s %s" % (theme, name)).encode()))
    lit = kind in ("under", "drop")
    w, h, gx, gy = (256, 288, 128, 80) if lit or kind == "hang" else (256, 256, 128, 200)
    sc = P.new_scene(w, h, gx, gy)
    sc.render.threads_mode, sc.render.threads = "FIXED", 1
    sc.cycles.samples = samples
    if lit:
        ax = "lip" if kind == "under" else "drop"
        base = "%s_%s" % (ax, face)
        pid = "dwall_%s_%s" % (theme, base)
        seed = (zlib.crc32(pid.encode()) + 7919 * n) & 0xFFFF           # render_rocks.py's: the lip's own broken edge
        spec = dict(R.EDGES[base], h=UNDER_H if kind == "under" else R.EDGES[base]["h"])
        _, V, F, *_ = next(q for q in R.build_edge(base, spec, seed).list if q[0] == "face")
        al = np.array([1.0, -1.0] if face == "x" else [1.0, 1.0]) / math.sqrt(2)
        mid = R.world(0.0 if face == "x" else 0.5, 0.5 if face == "x" else 0.0, 0.0, B.TILE_M)
        V = np.asarray(V) - mid
        mat = P.flat_mat("rock", (0.5, 0.5, 0.5), 0.9) if grey else P.rock_mat("rock")
        if not grey:                                                     # the photo's own relief
            nt = mat.node_tree
            tex = next(q for q in nt.nodes if q.type == "TEX_IMAGE")
            bump = nt.nodes.new("ShaderNodeBump")
            bump.inputs["Strength"].default_value, bump.inputs["Distance"].default_value = 0.7, 0.03
            nt.links.new(tex.outputs["Color"], bump.inputs["Height"])
            nt.links.new(bump.outputs["Normal"], nt.nodes["Principled BSDF"].inputs["Normal"])
        UV = [((float(p[:2] @ al) + n * 0.37) / 1.4, float(p[2]) / 1.4) for p in V]
        for k in (0, -1, 1):                                             # its like on either side a little behind, or a dark slit stood where tiles met
            by = np.append(al * B.TILE_M * k, 0.0) - np.append(np.array([-1.0, -1.0] if face == "x" else [1.0, -1.0]) * 0.05 * abs(k), 0.0)
            P.mesh_obj("face%d" % k, V + by, [tuple(int(i) for i in f) for f in F], UV, mat, None)
        bpy.data.objects["sun"].data.energy = 0.0
        sc.world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.0
        out = np.array([-1.0, -1.0] if face == "x" else [1.0, -1.0]) / math.sqrt(2)      # from the face into the void
        deep = GLOW[kind][1] + 0.55
        for k in range(-3, 4):                                           # a row of lights along the void, so tile meets tile evenly
            li = bpy.data.lights.new("deep", "POINT")
            li.energy, li.shadow_soft_size = (26.0 if kind == "under" else 30.0) * (1.0 if grey else 3.6), 0.7     # wide: a narrow one lit the rock in steps
            lo = bpy.data.objects.new("deep", li)
            q = out * 1.3 + al * k * 0.8
            lo.location = (q[0], q[1], -deep)
            sc.collection.objects.link(lo)
    else:
        P.overhead(sc)
        bpy.data.objects["sun"].data.energy = 2.2 if grey else 1.7       # the rock round it is lit mostly by its own glow
        sc.world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.6 if grey else 1.5      # much sky: the undersides of the rock at its root were black scraps on a lit wall
        root = P.prop_root("crystal", FACES[face])
        mat = crystal_mat(theme)
        stone = P.flat_mat("stone", (0.3, 0.3, 0.3), 0.9) if grey else P.tinted_mat("host", "rock_wall_08", tuple(1.5 * c for c in STONE[theme]), 0.92, stain=0.5, stain_scale=9.0)
        hue = HUES[theme][1]
        if kind == "wall":
            cluster(root, (0, 0.0, 0.9 + rng.uniform(-0.1, 0.15)), (rng.choice((-1, 1)) * rng.uniform(0.1, 0.5), -1.0, rng.uniform(1.0, 1.7)), WALL[n], mat, stone, hue, rng)
        elif kind == "hang":
            cluster(root, (0, -0.06, -0.75), (rng.choice((-1, 1)) * rng.uniform(0.1, 0.6), -1.0, rng.uniform(0.7, 1.6)), HANG[n], mat, stone, hue, rng, collar=0.9)
        else:                                                            # two or three of them up a crack, the rock quiet between
            x = rng.uniform(-0.1, 0.1)
            for k, (z, sizes) in enumerate(VEIN[n]):
                cluster(root, (x, 0.0, z), ((0.3 if k % 2 else -0.3) + rng.uniform(-0.15, 0.15), -1.0, 1.7 if k == 0 else 1.1), sizes, mat, stone, hue, rng, tag="v%d" % k)
                x += rng.choice((-1, 1)) * rng.uniform(0.12, 0.26)
    path = os.path.join(WORK, "%s__%s.raw.png" % (theme, name))
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)
    a = np.asarray(Image.open(path).convert("RGBA"), np.float32) / 255
    os.remove(path)
    if lit or kind == "hang":
        a[..., :3] *= a[..., 3:]                                         # on black: the game adds it to the dark
        if lit:                                                          # its light over the tile's length (neighbours cross over) and down it
            yy, xx = np.mgrid[0:h, 0:w]
            along = (xx + 0.5 - gx) / 48.0 * (1 if face == "x" else -1)
            down = (yy + 0.5 - gy - 32.0 * along) / (P.PX_PER_M * math.cos(P.ELEV))
            t0, t1, t2 = GLOW[kind]
            sway = np.cos(np.clip(along, -0.5, 0.5) * math.pi) ** 2     # it starts and ends at no one depth; at the tile's ends every piece's is the same
            down = down - sway * rng.uniform(-0.35, 0.35) * (1.0 + 0.5 * np.sin(along * 9.0 + n * 2.1))
            sm = lambda q: np.clip(q, 0, 1) ** 2 * (3 - 2 * np.clip(q, 0, 1))
            win = np.clip((0.56 - np.abs(along)) / 0.12, 0, 1) * (0.03 + 0.97 * sm((down - t0) / (t1 - t0))) * (1 - sm((down - t1) / (t2 - t1)))
            a[..., :3] *= win[..., None]
        a[..., 3] = 1.0
        seen = a[..., :3].max(-1) > 0.012
    else:
        seen = a[..., 3] > 0.02
    ys, xs = np.nonzero(seen)
    y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    return Image.fromarray((np.clip(a[y0:y1, x0:x1], 0, 1) * 255 + 0.5).astype(np.uint8)), [round(float(gx - x0), 1), round(float(gy - y0), 1)]


def halo(px=128):
    y, x = np.mgrid[0:px, 0:px]
    r = np.hypot(x + 0.5 - px / 2, y + 0.5 - px / 2) / (px / 2 - 1)
    g = np.clip(1 - r, 0, 1) ** 2
    a = np.ones((px, px, 4), np.float32)
    a[..., :3] = g[..., None]
    return Image.fromarray((a * 255 + 0.5).astype(np.uint8)), [px / 2, px / 2]


def pack():
    cells, up4 = {}, lambda v: (v + 3) // 4 * 4
    for theme in THEMES:
        got = {"halo": halo()}
        for f in sorted(os.listdir(WORK)):
            if f.startswith(theme + "__") and f.endswith(".json"):
                nm = f[len(theme) + 2:-5]
                got[nm] = (Image.open(os.path.join(WORK, f[:-5] + ".png")), json.load(open(os.path.join(WORK, f))))
        wide, x, y, row, at = 1024, 0, 0, 0, {}
        for nm in sorted(got, key=lambda q: (-got[q][0].height, q)):     # the tallest first, in shelves
            im = got[nm][0]
            w, h = up4(im.width) + 8, up4(im.height) + 8
            if x + w > wide:
                x, y, row = 0, y + row, 0
            at[nm] = (x + 4, y + 4)
            x, row = x + w, max(row, h)
        sheet = Image.new("RGBA", (wide, y + row))
        for nm, (px, py) in at.items():
            sheet.paste(got[nm][0], (px, py))
        sheet.save(os.path.join(ROOT, "tiles", theme, "crystals.png"), optimize=True)
        cells[theme] = {nm: [*at[nm], *got[nm][0].size, *got[nm][1]] for nm in sorted(got)}
        print(theme, len(got), "pieces", sheet.size)
    with open(os.path.join(ROOT, "data", "crystal_cells.gd"), "w") as f:
        f.write("# Generated by tools/render_crystals.py: never edit by hand. Where each piece lies in its theme's crystals.png: x, y, width,\n"
                "# height, then the pixel of it that sits on its spot (the foot of a wall's face; the middle of a floor tile's near edge).\n"
                "extends RefCounted\n\nconst CELLS := {\n")
        for theme in THEMES:
            f.write('\t"%s": {\n%s\t},\n' % (theme, "".join('\t\t"%s": %s,\n' % kv for kv in cells[theme].items())))
        f.write("}\n")


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    os.makedirs(WORK, exist_ok=True)
    samples = 8 if "--draft" in sys.argv else 48
    if "--job" in sys.argv:
        for a in args:
            theme, name = a.split(":")
            im, an = draw_piece(theme, name, samples)
            im.save(os.path.join(WORK, "%s__%s.png" % (theme, name)))
            json.dump(an, open(os.path.join(WORK, "%s__%s.json" % (theme, name)), "w"))
            print("rendered", theme, name, im.size, flush=True)
        return
    if "--pack" not in sys.argv:
        import render_props3d as P                                       # what every job needs, fetched once before they start
        from polyhaven import photo
        for a in ("rock_wall_08", "marble_rock_02"):
            photo(a)
        for a in P.STONES[:2]:
            P.fetch(a)
        want = [t + ":" + nm for t in THEMES for nm in NAMES + (DROPS if t == "warrens" else []) if not args or nm in args or nm.split("_")[0] in args]
        jobs = [subprocess.Popen([sys.executable, os.path.abspath(__file__), "--job", *(["--draft"] if samples == 8 else []), *want[k::4]]) for k in range(4)]
        if any([j.wait() for j in jobs]):
            sys.exit("a render failed")
    pack()


if __name__ == "__main__":
    main()
