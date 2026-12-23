"""T117: the abilities' effects rendered in Blender (PLAN's "Gate 13d fixes"; EFFECTS.md), in place of the
textures tools/fx/gen_fx.py painted in numpy. Every output is a named slot in fx/ (fx_<id>.png) played by fx.gd.

    python3 tools/render_fx.py                       # every slot in FX
    python3 tools/render_fx.py --only sweep bolt     # just these
    python3 tools/render_fx.py --draft               # the card's draft slots only (with RENDER_DRAFT=1: 8 samples)
    python3 tools/render_fx.py --sheet out.png ...   # also a contact sheet of what was rendered, on dark stone grey

Two passes (EFFECTS.md section 3):
  light  emission on black, no glare (the game's lights add the bloom): glows, the blade's sheen, lightning, sparks,
         runes, sigils. Stored as its colour at full strength with alpha = its brightness, so fx.gd adds it
         (BLEND_MODE_ADD: rgb * a) and tints it with modulate.
  solid  the physical layer with alpha, lit by the game's one sun: dust, stone, grit, the floor's cracks, skid marks.
Cameras, all orthographic at the game's scale (1.83 m = 88 px):
  game   the game's own (pitch asin(64/96)): what stands up or lies where it falls (bolts, dust, the floor's cracks);
  top    straight down: what lies flat and fx.gd turns and squashes 2:3 (the sweep, runes, rings, skid marks);
  front  level: what stands upright facing the viewer (the sigils, the stone over the body).
A slot is a strip of frames side by side (fx.gd's hframes), some with a second row (vframes: a glow under its core,
or a variant). The owner's glyphs (runes, rings, sigils) are read from tools/fx/ by parsing its source (ast: their
drawing calls are recorded, the files are never run or edited) and built as thin bevelled emissive tubes.
"""
import argparse
import ast
import math
import os
import random
import sys
import tempfile
import time
import types

import bpy
import numpy as np
from mathutils import Vector
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import render_device  # noqa: E402

ROOT = os.path.join(HERE, "..")
OUT = os.path.join(ROOT, "fx")
FXSRC = os.path.join(HERE, "fx")
ELEV = math.asin(64 / 96)
PX_PER_M = 88 / (1.83 * math.cos(ELEV))       # on the image plane; a vertical metre is 48 px on screen
VPX = PX_PER_M * math.cos(ELEV)                 # screen px per vertical metre (game camera)
SUN_AZ = math.degrees(math.atan2(0.7026, 0.479))   # as render_props3d.py: the game's one sun
SUN_EL = 45.0
TMP = tempfile.mkdtemp(prefix="fx_")
TAU = 2 * math.pi


def lin(c):
    return tuple(x ** 2.2 for x in c)


# ---------------------------------------------------------------- the scene
def scene(w, h, cam="game", light=True, samples=32, denoise=None):
    """An empty scene rendering w x h px; the world origin lands in the middle of the image."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    render_device.use(sc)
    sc.cycles.samples = render_device.samples(samples)
    sc.cycles.use_denoising = (not light) if denoise is None else denoise
    sc.cycles.transparent_max_bounces = 64
    sc.render.film_transparent = not light
    sc.render.resolution_x, sc.render.resolution_y = w, h
    sc.render.resolution_percentage = 100
    sc.view_settings.view_transform = "Standard"
    world = bpy.data.worlds.new("w")
    world.use_nodes = True
    bg = world.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value = (0, 0, 0, 1) if light else (0.32, 0.32, 0.34, 1)
    bg.inputs["Strength"].default_value = 0.0 if light else 0.6
    sc.world = world
    cd = bpy.data.cameras.new("cam")
    cd.type = "ORTHO"
    cd.ortho_scale = max(w, h) / PX_PER_M
    cd.clip_end = 200
    co = bpy.data.objects.new("cam", cd)
    if cam == "game":
        co.location = Vector((0, -math.cos(ELEV), math.sin(ELEV))) * 60
        co.rotation_euler = (math.pi / 2 - ELEV, 0, 0)
    elif cam == "top":
        co.location = (0, 0, 60)
        co.rotation_euler = (0, 0, 0)
    else:
        co.location = (0, -60, 0)
        co.rotation_euler = (math.pi / 2, 0, 0)
    sc.collection.objects.link(co)
    sc.camera = co
    if not light:
        sd = bpy.data.lights.new("sun", "SUN")
        sd.energy = 3.0
        sd.angle = math.radians(3.0)
        so = bpy.data.objects.new("sun", sd)
        az, el = math.radians(SUN_AZ), math.radians(SUN_EL)
        d = Vector((math.sin(az) * math.cos(el), math.cos(az) * math.cos(el), -math.sin(el)))
        so.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
        sc.collection.objects.link(so)
    return sc


def px_to_world(u, v, w, h, cam, depth=0.0):
    """Pixel (u, v) of a w x h image to the world point under it (on the floor for top, z for front: depth)."""
    x = (u - w / 2) / PX_PER_M
    up = (h / 2 - v) / PX_PER_M
    if cam == "top":
        return Vector((x, up, depth))
    if cam == "front":
        return Vector((x, depth, up))
    return Vector((x, up / math.sin(ELEV), 0.0))   # game camera: on the floor


def render(sc, name):
    sc.render.filepath = os.path.join(TMP, name + ".png")
    bpy.ops.render.render(write_still=True)
    return np.asarray(Image.open(sc.render.filepath).convert("RGBA"), np.float32) / 255


def as_light(a, norm=False):
    """An emission render on black -> its colour at full strength, alpha = brightness (unpremultiplied)."""
    rgb = a[..., :3]
    al = rgb.max(-1)
    if norm and al.max() > 0:
        rgb = rgb / al.max()
        al = al / al.max()
    col = rgb / np.maximum(al, 1e-4)[..., None]
    col[al < 1e-4] = 1.0
    return np.concatenate([np.clip(col, 0, 1), al[..., None]], -1)


def hstack(frames):
    return np.concatenate(frames, 1)


def save(slot, a):
    path = os.path.join(OUT, "fx_%s.png" % slot)
    Image.fromarray((np.clip(a, 0, 1) * 255 + 0.5).astype(np.uint8), "RGBA").save(path)
    print("  fx_%s.png %d x %d" % (slot, a.shape[1], a.shape[0]), flush=True)
    return path


# ---------------------------------------------------------------- materials
def nodes(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    return m, nt, nt.nodes.new("ShaderNodeOutputMaterial")


def math_node(nt, op, a, b=None, clamp=False):
    n = nt.nodes.new("ShaderNodeMath")
    n.operation = op
    n.use_clamp = clamp
    for i, x in enumerate((a, b)):
        if x is None:
            continue
        if isinstance(x, (int, float)):
            n.inputs[i].default_value = x
        else:
            nt.links.new(x, n.inputs[i])
    return n.outputs[0]


def resample(pts, step, jitter, rng):
    """Points every `step` metres along a polyline, each pushed sideways up to `jitter` (a cut, not a ruled line)."""
    out = [pts[0]]
    for p, q in zip(pts, pts[1:]):
        d = q - p
        n = max(1, int(d.length / step))
        side = Vector((-d.y, d.x, 0)).normalized() if d.length > 0 else Vector((0, 0, 0))
        for i in range(1, n + 1):
            out.append(p + d * (i / n) + (side * rng.uniform(-jitter, jitter) if i < n else Vector((0, 0, 0))))
    return out


def grain(nt, strength, scale=40.0, breaks=7.0):
    """A stroke's grain: brightness broken by noise and by the cracks of a Voronoi pattern (the floor through it)."""
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = scale
    nz.inputs["Detail"].default_value = 4.0
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    vo = nt.nodes.new("ShaderNodeTexVoronoi")
    vo.feature = "DISTANCE_TO_EDGE"
    vo.inputs["Scale"].default_value = breaks
    nt.links.new(tc.outputs["Object"], vo.inputs["Vector"])
    gaps = math_node(nt, "MULTIPLY", vo.outputs["Distance"], 1 / 0.035, clamp=True)
    g = math_node(nt, "ADD", math_node(nt, "MULTIPLY", math_node(nt, "POWER", nz.outputs["Fac"], 1.8), 1.5), 0.25)
    return math_node(nt, "MULTIPLY", math_node(nt, "MULTIPLY", g, gaps), strength)


def glow_mat(name, strength=1.0, col=(1, 1, 1), soft=0.0, see_through=False, grained=False):
    """Emission. soft > 0: brightest where the surface faces the camera, falling to nothing at a tube's edge
    (so a stroke reads bevelled and a halo feathers out). see_through: adds its light over what is behind it."""
    m, nt, out = nodes(name)
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (*lin(col), 1)
    s = strength
    if soft:
        lw = nt.nodes.new("ShaderNodeLayerWeight")
        lw.inputs["Blend"].default_value = 0.5
        f = math_node(nt, "SUBTRACT", 1.0, lw.outputs["Facing"], clamp=True)
        s = math_node(nt, "MULTIPLY", math_node(nt, "POWER", f, soft), strength)
    if grained:
        s = grain(nt, s) if isinstance(s, float) else math_node(nt, "MULTIPLY", s, grain(nt, 1.0))
    if isinstance(s, float):
        em.inputs["Strength"].default_value = s
    else:
        nt.links.new(s, em.inputs["Strength"])
    sh = em.outputs[0]
    if see_through:
        tr = nt.nodes.new("ShaderNodeBsdfTransparent")
        add = nt.nodes.new("ShaderNodeAddShader")
        nt.links.new(tr.outputs[0], add.inputs[0])
        nt.links.new(sh, add.inputs[1])
        sh = add.outputs[0]
    nt.links.new(sh, out.inputs["Surface"])
    return m


def link(ob):
    bpy.context.scene.collection.objects.link(ob)
    return ob


def tube(pts, r, mat, r_end=None, name="t", wobble=0.0, seed=0):
    """A poly curve through world points with a round section of radius r (tapering to r_end); wobble varies the
    radius point to point (a stroke's uneven weight)."""
    wr = random.Random(seed)
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = r
    cu.bevel_resolution = 3
    cu.use_fill_caps = True
    sp = cu.splines.new("POLY")
    sp.points.add(len(pts) - 1)
    re = r if r_end is None else r_end
    for i, p in enumerate(pts):
        sp.points[i].co = (p[0], p[1], p[2], 1)
        sp.points[i].radius = (1.0 + (re / r - 1.0) * i / max(1, len(pts) - 1)) * (1.0 + wobble * wr.uniform(-1, 1))
    ob = bpy.data.objects.new(name, cu)
    cu.materials.append(mat)
    return link(ob)


def ball(at, r, mat, name="b"):
    me = bpy.data.meshes.new(name)
    ob = bpy.data.objects.new(name, me)
    link(ob)
    import bmesh
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=12, v_segments=8, radius=r)
    bm.to_mesh(me)
    bm.free()
    ob.location = at
    me.materials.append(mat)
    return ob


def grid_mesh(name, xs, ys, z, col):
    """A grid of vertices over xs x ys (1-D arrays, metres) with heights z and an RGBA colour per vertex."""
    nx, ny = len(xs), len(ys)
    X, Y = np.meshgrid(xs, ys)
    verts = np.stack([X.ravel(), Y.ravel(), z.ravel()], -1)
    idx = np.arange(nx * ny).reshape(ny, nx)
    q = np.stack([idx[:-1, :-1].ravel(), idx[:-1, 1:].ravel(), idx[1:, 1:].ravel(), idx[1:, :-1].ravel()], -1)
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts.tolist(), [], q.tolist())
    ca = me.color_attributes.new("m", "FLOAT_COLOR", "POINT")
    ca.data.foreach_set("color", col.reshape(-1, 4).astype(np.float32).ravel())
    for p in me.polygons:
        p.use_smooth = True
    return link(bpy.data.objects.new(name, me))


def image_node(nt, path, coord=None, scale=1.0, extend="REPEAT"):
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(path, check_existing=True)
    tex.extension = extend
    if coord is not None:
        mp = nt.nodes.new("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = (scale, scale, scale)
        nt.links.new(coord, mp.inputs["Vector"])
        nt.links.new(mp.outputs[0], tex.inputs["Vector"])
    return tex


def masked_photo_mat(name, photo, scale, tone=None, rough=0.95):
    """The photo laid by object XY, alpha from the vertex colour's alpha (the decal's own mask), lit by the sun."""
    m, nt, out = nodes(name)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    tex = image_node(nt, photo, tc.outputs["Object"], scale)
    vc = nt.nodes.new("ShaderNodeVertexColor")
    vc.layer_name = "m"
    bs = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bs.inputs["Roughness"].default_value = rough
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.blend_type = "MULTIPLY"
    mix.inputs[0].default_value = 1.0
    nt.links.new(tex.outputs["Color"], mix.inputs[6])
    nt.links.new(vc.outputs["Color"], mix.inputs[7])
    col = mix.outputs[2]
    if tone:
        hsv = nt.nodes.new("ShaderNodeHueSaturation")
        hsv.inputs["Saturation"].default_value, hsv.inputs["Value"].default_value = tone
        nt.links.new(col, hsv.inputs["Color"])
        col = hsv.outputs[0]
    nt.links.new(col, bs.inputs["Base Color"])
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mx = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(vc.outputs["Alpha"], mx.inputs[0])
    nt.links.new(tr.outputs[0], mx.inputs[1])
    nt.links.new(bs.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs["Surface"])
    return m


def photo(asset, fallback):
    """A Poly Haven photo (tools/polyhaven.py, CC0) saved where Blender can load it, or a committed texture."""
    try:
        import polyhaven
        im = polyhaven.photo(asset)
        if im is not None:
            p = os.path.join(TMP, asset + ".png")
            im.save(p)
            return p
    except Exception as e:  # offline: the committed texture
        print("  (no %s: %s; using %s)" % (asset, e, fallback))
    return os.path.join(ROOT, fallback)


FLOOR = os.path.join(ROOT, "tiles", "warrens", "floor.png")   # the Warrens' own floor photo


# ---------------------------------------------------------------- the owner's glyphs, read from tools/fx/
class _Stop(Exception):
    pass


class _Rec:
    def __init__(self):
        self.ops = []

    def line(self, pts, fill=None, width=1, joint=None):
        self.ops.append(("line", [tuple(map(float, p)) for p in pts], float(width)))

    def ellipse(self, box, outline=None, fill=None, width=1):
        self.ops.append(("ring" if fill is None else "dot", tuple(map(float, box)), float(width)))


class _Im:
    def __init__(self, size):
        self.size = size

    def resize(self, *a, **k):
        raise _Stop

    filter = resize


def _fn(path, name):
    tree = ast.parse(open(path).read())
    for n in tree.body:
        if isinstance(n, ast.FunctionDef) and n.name == name:
            return n
        if isinstance(n, ast.Assign) and any(getattr(t, "id", None) == name for t in n.targets):
            return ast.literal_eval(n.value)
    raise KeyError(name)


def recorded(path, name, *args):
    """Runs one drawing function of tools/fx/ against a recorder: its strokes in units of its canvas (0-1)."""
    rec = _Rec()
    size = {}

    def new(mode, sz, c=0):
        size["S"] = sz[0]
        return _Im(sz)
    ns = {"math": math, "TAU": TAU, "np": np, "SS": 4,
          "Image": types.SimpleNamespace(new=new, LANCZOS=1),
          "ImageDraw": types.SimpleNamespace(Draw=lambda im: rec),
          "ImageFilter": types.SimpleNamespace(GaussianBlur=lambda r: None), "arr": lambda x: x, "blur": lambda *a: None}
    exec(compile(ast.Module([_fn(path, name)], []), path, "exec"), ns)
    try:
        ns[name](*args)
    except _Stop:
        pass
    S = size["S"]
    out = []
    for op in rec.ops:
        if op[0] == "line":
            out.append(("line", [(x / S, y / S) for x, y in op[1]], op[2] / S))
        else:
            x0, y0, x1, y1 = op[1]
            out.append((op[0], ((x0 + x1) / 2 / S, (y0 + y1) / 2 / S, (x1 - x0) / 2 / S), op[2] / S))
    return out


def rune_strokes(set_name, source="ladders2.py"):
    """A glyph set of tools/fx/ (ladders2.py's FURY, fxlib.py's GLYPHS: the Cinders), as gen_fx.py's `lines` lays them
    in a cell (box 0.12 + 0.76)."""
    glyphs = _fn(os.path.join(FXSRC, source), set_name)
    return [[("line", [(x * 0.76 + 0.12, y * 0.76 + 0.12) for x, y in st], 0.085) for st in g] for g in glyphs]


def build_strokes(ops, to_world, r, mats, scale_px, rough=False):
    """Tubes for recorded strokes; to_world maps unit (u, v) to the world; r in px; mats [(mat, r factor)]."""
    for op in ops:
        for mat, k in mats:
            rr = r * k / PX_PER_M
            rb = r * 1.5 / PX_PER_M * (1.0 if k == 1.0 else 2.2)      # a dot, and its glow
            if op[0] == "line":
                pts = [to_world(u, v) for u, v in op[1]]
                if (pts[0] - pts[-1]).length < 0.02 * scale_px / PX_PER_M and len(pts) == 2:
                    ball(pts[0], rb, mat)
                    continue
                cut = rough and k == 1.0   # the stroke cut and burnt in: uneven edges and weight; its glow stays soft
                if cut:
                    pts = resample(pts, 1.6 / PX_PER_M, 0.45 / PX_PER_M, random.Random(len(pts) * 7 + int(pts[0].x * 1e3)))
                tube(pts, rr, mat, wobble=0.4 if cut else 0.0, seed=len(pts))
            elif op[0] == "ring":
                cu, cv, rad = op[1]
                pts = [to_world(cu + math.cos(a) * rad, cv + math.sin(a) * rad) for a in np.linspace(0, TAU, 97)]
                tube(pts, rr, mat)
            else:
                cu, cv, rad = op[1]
                ball(to_world(cu, cv), max(rb, rad * scale_px / PX_PER_M * (1.0 if k == 1.0 else 2.2)), mat)


# ---------------------------------------------------------------- lightning
def jag(a, b, rough, depth, rng):
    pts = [a, b]
    for _ in range(depth):
        nxt = []
        for p, q in zip(pts, pts[1:]):
            d = q - p
            off = Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-1, 1)))
            off -= off.project(d)
            nxt += [p, (p + q) / 2 + off * rough * d.length]
        nxt.append(pts[-1])
        pts = nxt
    return pts


def bolt_tree(a, b, r, rng, branches=3, rough=0.2, depth=5, reach=(0.15, 0.35)):
    """A bolt from a to b with forks: [(points, radius at start, at end, brightness)]."""
    main = jag(a, b, rough, depth, rng)
    out = [(main, r, r * 0.4, 1.0)]
    d = b - a
    for _ in range(branches):
        k = rng.randint(len(main) // 6, len(main) * 5 // 6)
        side = Vector((rng.uniform(-1, 1), rng.uniform(-0.4, 0.4), rng.uniform(-0.5, 0.5)))
        tip = main[k] + (d.normalized() + side * 1.1).normalized() * d.length * rng.uniform(*reach)
        out.append((jag(main[k], tip, rough * 1.1, depth - 1, rng), r * 0.55, r * 0.12, 0.6))
    return out


def draw_bolts(parts, which):
    """which: "core" (white, bevelled) or "halo" (a feathered glow round it, seen through)."""
    mats = {}
    for pts, r0, r1, br in parts:
        key = round(br, 2)
        if key not in mats:
            mats[key] = (glow_mat("core%s" % key, 1.6 * br, soft=0.6) if which == "core"
                         else glow_mat("halo%s" % key, 0.16 * br, soft=2.2, see_through=True))
        if which == "core":
            tube(pts, r0, mats[key], r1, wobble=0.55, seed=len(pts))
        else:
            tube(pts, r0 * 5.0, mats[key], r1 * 5.0, wobble=0.55, seed=len(pts))


def bolt_rows(w, h, foot, make, n, seed, samples=32):
    """n variants (frames) of a lightning picture from the game camera, two rows: 0 the glow, 1 the core.
    foot: the pixel of the world origin; make(rng, k) -> parts."""
    rows = [[], []]
    for k in range(n):
        rng = random.Random(seed * 100 + k)
        parts = make(rng, k)
        for row, which in enumerate(("halo", "core")):
            sc = scene(w, h, "game", light=True, samples=samples, denoise=False)
            sc.camera.data.shift_x = (w / 2 - foot[0]) / max(w, h)
            sc.camera.data.shift_y = (foot[1] - h / 2) / max(w, h)
            draw_bolts(parts, which)
            rows[row].append(as_light(render(sc, "bolt_%d_%d" % (k, row))))
    return np.concatenate([hstack(rows[0]), hstack(rows[1])], 0)


def up(px):            # screen px above the floor -> metres (game camera)
    return px / VPX


def across(px):        # screen px sideways -> metres
    return px / PX_PER_M


def fx_bolt(samples):
    """Reaper's thunder strike: the bolt from the sky (4 variants, 80 x 440, the foot 8 px above the bottom)."""
    def make(rng, k):
        a = Vector((across(rng.uniform(-14, 14)), 0, up(428)))
        return bolt_tree(Vector((0, 0, 0)), a, across(2.3), rng, branches=6, rough=0.21, depth=6)
    return bolt_rows(80, 440, (40, 432), make, 4, 1, samples)


def fx_column(samples):
    """The column gathering round the hero through the turn: 8 frames, wide at the base, forking above the head,
    growing (96 x 208, his feet 8 px above the bottom)."""
    def make(rng, k):
        q = (k + 1) / 8
        parts = []
        for i in range(4):
            a = i * TAU / 4 + rng.uniform(-0.5, 0.5)
            base = Vector((math.cos(a) * across(30), math.sin(a) * 0.45, 0))
            top_h = up(70 + 120 * q * rng.uniform(0.85, 1.0))
            top = Vector((across(rng.uniform(-8, 8)), 0, top_h))
            parts += bolt_tree(base, top, across(0.9 + 0.6 * q), rng, branches=2, rough=0.2, depth=6, reach=(0.15, 0.35))
        return parts
    return bolt_rows(96, 208, (48, 200), make, 8, 2, samples)


def fx_spikes(samples):
    """Lightning spiking up from the floor under a foe: three jagged bolts, wide at the floor, forking above
    his head (6 variants, 64 x 144, the foot 6 px above the bottom)."""
    def make(rng, k):
        parts = []
        for i in range(3):
            base = Vector((across(rng.uniform(-12, 12)), rng.uniform(-0.15, 0.15), 0))
            top = Vector((across(rng.uniform(-20, 20)), 0, up(rng.uniform(96, 124))))
            parts += bolt_tree(base, top, across(1.5), rng, branches=2, rough=0.18, depth=6, reach=(0.12, 0.3))
        return parts
    return bolt_rows(64, 144, (32, 138), make, 6, 3, samples)


# ---------------------------------------------------------------- Cleave's swing
SWEEP_PX = 192
SWEEP_ARC = math.pi + 0.5    # fx.gd: Cleave's half moon; Reaper turns the strip on round the full turn


def blade_mesh(r0, r1, w):
    """A flat leaf blade along +x from r0 to r1 metres, w wide at its widest, a ridge down the middle."""
    n = 24
    verts, faces = [], []
    for i in range(n + 1):
        t = i / n
        x = r0 + (r1 - r0) * t
        half = w * (0.55 + 0.45 * math.sin(math.pi * min(1, t * 1.3))) * (1 - t ** 3) / 2 + 0.002
        verts += [(x, -half, 0.0), (x, 0.0, 0.006), (x, half, 0.0)]
    for i in range(n):
        a = i * 3
        faces += [(a, a + 3, a + 4, a + 1), (a + 1, a + 4, a + 5, a + 2)]
    me = bpy.data.meshes.new("blade")
    me.from_pydata(verts, [], faces)
    return me


def sheen_mat(name="bronze_sheen", gain=3.2):
    """The bronze's sheen as light (fx_sweep's, T117): bright along the edge and toward the point, streaked by its
    nicks; each copy of the blade weighs by its object colour (older steps of the shutter fainter)."""
    m, nt, out = nodes(name)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs[0])
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 22.0
    nz.inputs["Detail"].default_value = 3.0
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    info = nt.nodes.new("ShaderNodeObjectInfo")
    wsep = nt.nodes.new("ShaderNodeSeparateColor")
    nt.links.new(info.outputs["Color"], wsep.inputs[0])
    along = math_node(nt, "MULTIPLY", math_node(nt, "SUBTRACT", sep.outputs[0], 0.45), 1.0 / 0.95, clamp=True)
    edge = math_node(nt, "ABSOLUTE", sep.outputs[1])
    streak = math_node(nt, "ADD", math_node(nt, "MULTIPLY", math_node(nt, "POWER", nz.outputs["Fac"], 2.6), 1.6), 0.08)
    s = math_node(nt, "MULTIPLY", math_node(nt, "ADD", math_node(nt, "POWER", along, 1.6), 0.06), streak)
    s = math_node(nt, "MULTIPLY", s, math_node(nt, "ADD", math_node(nt, "MULTIPLY", edge, 14.0), 0.6))
    s = math_node(nt, "MULTIPLY", math_node(nt, "MULTIPLY", s, wsep.outputs[0]), gain)
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (*lin((1.0, 0.9, 0.74)), 1)
    nt.links.new(s, em.inputs["Strength"])
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    add = nt.nodes.new("ShaderNodeAddShader")
    nt.links.new(tr.outputs[0], add.inputs[0])
    nt.links.new(em.outputs[0], add.inputs[1])
    nt.links.new(add.outputs[0], out.inputs["Surface"])
    return m


def fx_sweep(samples):
    """Cleave: the blade's arc smeared by its motion (8 frames, top-down; fx.gd lays it flat 2:3 and turns it to face
    the swing). Each frame integrates the swing over 96 steps of the shutter, the older ones fainter (a rolling
    shutter's curve): Cycles' own motion blur moves an object along a straight chord between frames, so a turning
    blade came out as grain. The bronze's sheen is the light: bright along the edge and toward the point, streaked by
    its nicks; the head moves clockwise on screen through SWEEP_ARC, centred on +x, then runs on and fades."""
    W = SWEEP_PX
    plan = [(0.2, 1.0), (0.39, 1.0), (0.56, 1.0), (0.72, 1.0), (0.87, 1.0), (1.0, 0.85), (1.1, 0.5), (1.16, 0.22)]
    frames = []
    for k, (t, fd) in enumerate(plan):
        sc = scene(W, W, "top", light=True, samples=samples, denoise=False)
        m = sheen_mat()
        me = blade_mesh(0.5, 1.36, 0.11)
        me.materials.append(m)
        head = SWEEP_ARC / 2 - SWEEP_ARC * t
        trail = min(2.1, (t + 0.06) * SWEEP_ARC)
        n = 96
        for i in range(n):
            q = i / (n - 1)
            ob = link(bpy.data.objects.new("b%d" % i, me))
            ob.rotation_euler = (0.25, 0, head + q * trail)
            w = (1 - q) ** 1.8 * fd
            ob.color = (w, w, w, 1)
        frames.append(as_light(render(sc, "sweep_%d" % k)))
    return hstack(frames)


# ---------------------------------------------------------------- runes, rings, sigils
def flat_glyphs(cells, cell_px, strokes_of, r_px, samples, glow_row=True, rough=False):
    """Glyphs laid on the floor, one per cell of cell_px, top-down: row 0 the glyph in its feathered glow (tint it),
    row 1 the stroke alone (its white core); as gen_fx.py's layout."""
    W, H = cell_px * cells, cell_px
    rows = []
    for row in ((0, 1) if glow_row else (1,)):
        sc = scene(W, H, "top", light=True, samples=samples, denoise=False)
        mats = [(glow_mat("stroke", 1.6 if rough else 1.3, soft=0.7, grained=rough), 1.0)]
        if row == 0:   # the heat bloom round it
            mats.append((glow_mat("halo", 0.42 if rough else 0.3, soft=2.0, see_through=True, grained=rough), 7.5 if rough else 4.5))
        for k in range(cells):
            def to_world(u, v, k=k):
                return px_to_world(k * cell_px + u * cell_px, v * cell_px, W, H, "top", 0.0)
            build_strokes(strokes_of(k), to_world, r_px, mats, cell_px, rough)
        rows.append(as_light(render(sc, "glyphs_%d" % row)))
    return np.concatenate(rows, 0)


def fx_runes_fury(samples):
    """The Fury runes (ladders2.py's FURY): five 64 px cells, row 0 with its glow, row 1 the core."""
    strokes = rune_strokes("FURY")
    return flat_glyphs(5, 64, lambda k: strokes[k], 1.9, samples, rough=True)


def fx_ring(samples):
    """The spell ring's circles (gen_fx.py's `ring`), top-down, 256 px, their light on the floor."""
    ops = recorded(os.path.join(FXSRC, "gen_fx.py"), "ring", 256)
    return flat_glyphs(1, 256, lambda k: ops, 1.2, samples)[:256]


def fx_ring_outer(samples):
    """The counter-turning outer ring (fxlib.py's `outer_ring`): a band of small cut marks."""
    ops = recorded(os.path.join(FXSRC, "fxlib.py"), "outer_ring", 256)
    return flat_glyphs(1, 256, lambda k: ops, 1.0, samples)[:256]


def fx_sigils(samples):
    """The self-buffs' sigils (others.py's `sigil`), plain (52 px) and with the capstone (66 px), upright, in 96 px
    cells: row 0 Iron Skin's shield (T117), row 1 Ash Ward's flame (T118), row 2 Brine Mend's knot in a diamond (T119),
    row 3 Hagstone's holed stone on its cord (T127, `hag_sigil`; SIGILS=hag renders only that row)."""
    sheet = np.asarray(Image.open(os.path.join(OUT, "fx_sigils.png")).convert("RGBA"), np.float32) / 255
    if sheet.shape[0] < 96 * len(SIGIL_ROWS):   # T127: room for Hagstone's row
        sheet = np.concatenate([sheet, np.zeros((96 * len(SIGIL_ROWS) - sheet.shape[0],) + sheet.shape[1:], np.float32)], 0)
    only = os.environ.get("SIGILS", "").split()
    for i, kind in SIGIL_ROWS:
        if only and kind not in only:
            continue
        for j, (rich, size) in enumerate(((False, 52), (True, 66))):
            ops = hag_sigil(rich) if kind == "hag" else recorded(os.path.join(FXSRC, "others.py"), "sigil", kind, size, rich)
            sc = scene(96, 96, "front", light=True, samples=samples, denoise=False)
            core = glow_mat("sig", 1.3, soft=0.7, grained=kind == "hag")   # Hagstone's worn like stone
            halo = glow_mat("sig_halo", 0.2, soft=2.0, see_through=True)

            def to_world(u, v, size=size):
                return px_to_world(48 + (u - 0.5) * size, 48 + (v - 0.5) * size, 96, 96, "front", 0.0)
            build_strokes(ops, to_world, 0.9, [(core, 1.0), (halo, 3.5)], size)
            sheet[i * 96:(i + 1) * 96, j * 96:(j + 1) * 96] = as_light(render(sc, "sigil_%s_%d" % (kind, j)))
    return sheet


SIGIL_ROWS = ((0, "iron"), (1, "ash"), (2, "brine"), (3, "hag"))   # row 3: Hagstone's ward (T127)


# ---------------------------------------------------------------- the hit: glow, spark, grit
def fx_glow(samples):
    """A soft round glow: a ball of glowing haze (volume emission, densest at its heart), 64 px."""
    sc = scene(64, 64, "front", light=True, samples=max(samples, 32), denoise=True)
    m, nt, out = nodes("haze")
    gr = nt.nodes.new("ShaderNodeTexGradient")
    gr.gradient_type = "SPHERICAL"
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nt.links.new(tc.outputs["Object"], gr.inputs["Vector"])
    vol = nt.nodes.new("ShaderNodeEmission")
    nt.links.new(math_node(nt, "MULTIPLY", math_node(nt, "POWER", gr.outputs["Fac"], 2.0), 4.0), vol.inputs["Strength"])
    nt.links.new(vol.outputs[0], out.inputs["Volume"])
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1.0, segments=48, ring_count=24)
    o = bpy.context.active_object
    o.scale = (0.49, 0.49, 0.49)
    o.data.materials.append(m)
    return as_light(render(sc, "glow"), norm=True)


def fx_spark(samples):
    """A hot fleck flying: a tiny white ball smeared by motion blur, its head at the bottom (fx.gd aligns a spark's
    y axis with its flight), 32 px."""
    sc = scene(32, 32, "front", light=True, samples=samples, denoise=False)
    sc.render.use_motion_blur = True
    sc.render.motion_blur_shutter = 1.0
    for host in (sc.render, sc.cycles):
        if hasattr(host, "motion_blur_position"):
            host.motion_blur_position = "END"
    b = ball(Vector((0, 0, 0)), across(2.2), glow_mat("hot", 3.0, col=(1.0, 0.96, 0.88), soft=0.4))
    for f, z in ((1, across(13)), (2, across(-11))):
        b.location = (0, 0, z)
        b.keyframe_insert("location", frame=f)
    sc.frame_set(2)
    return as_light(render(sc, "spark"))


def chip_mesh(rng, r):
    import bmesh
    me = bpy.data.meshes.new("chip")
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=1, radius=r)
    for v in bm.verts:
        v.co = Vector((v.co.x * rng.uniform(0.6, 1.3), v.co.y * rng.uniform(0.6, 1.3), v.co.z * rng.uniform(0.4, 0.9)))
    bm.to_mesh(me)
    bm.free()
    return me


def stone_mat(name, path, tone=(0.35, 1.15)):
    m, nt, out = nodes(name)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    tex = image_node(nt, path, tc.outputs["Object"], 1.6)
    hsv = nt.nodes.new("ShaderNodeHueSaturation")
    hsv.inputs["Saturation"].default_value, hsv.inputs["Value"].default_value = tone
    nt.links.new(tex.outputs["Color"], hsv.inputs["Color"])
    bs = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bs.inputs["Roughness"].default_value = 0.9
    nt.links.new(hsv.outputs[0], bs.inputs["Base Color"])
    nt.links.new(bs.outputs[0], out.inputs["Surface"])
    return m


ROCK_PHOTO = []


def rock_photo():
    if not ROCK_PHOTO:
        ROCK_PHOTO.append(photo("boulder_01", os.path.join("tiles", "warrens", "wall_side.png")))
    return ROCK_PHOTO[0]


def fx_grit(samples):
    """Grit and stone chips knocked loose (four variants of 16 px, the sun on them; fx.gd's sprays pick one)."""
    frames = []
    for k in range(4):
        sc = scene(16, 16, "game", light=False, samples=samples)
        rng = random.Random(40 + k)
        ob = link(bpy.data.objects.new("chip", chip_mesh(rng, across(6.2))))
        ob.rotation_euler = (rng.uniform(0, 3), rng.uniform(0, 3), rng.uniform(0, 3))
        ob.location = (0, 0, 0)
        ob.data.materials.append(stone_mat("chip", rock_photo(), (0.5, 1.2)))
        frames.append(render(sc, "grit_%d" % k))
    return hstack(frames)


# ---------------------------------------------------------------- Iron Skin's stone
def fx_stone(samples):
    """Iron Skin: pale, weathered stone over about 60% of the body, cracked (128 x 128 over the hero's frame:
    fx.gd maps it on his sprite, his feet at the bottom edge), and beside it the cracks alone as light (the power
    move's crimson). The rock library's scan (boulder_01's photo), lit by the sun, seen level."""
    W = 128
    n = 129
    xs = np.linspace(-W / 2, W / 2, n) / PX_PER_M
    zs = np.linspace(-W / 2, W / 2, n) / PX_PER_M
    rng = np.random.default_rng(7)
    # plates: cells round seeds, each raised and tilted on its own, bevelled down into the seams between them; the
    # plates kept (about 60%) chosen by a smooth noise, their outer edges chipped; dust in the seams, moss in a few
    X, Z = np.meshgrid(xs, zs)
    NP = 13
    seeds = rng.uniform(-1, 1, (NP, 2)) * (W / 2 / PX_PER_M)
    dist = np.stack([np.hypot(X - sx, Z - sz) for sx, sz in seeds], -1)
    order = np.argsort(dist, -1)
    cell = order[..., 0]
    d = np.take_along_axis(dist, order[..., :2], -1)
    edge = d[..., 1] - d[..., 0]
    seam = np.clip(1 - edge / 0.022, 0, 1)
    bevel = np.clip(edge / 0.035, 0, 1) ** 0.6
    lift = rng.uniform(0.016, 0.03, NP)[cell]
    tx, tz = rng.uniform(-0.12, 0.12, (2, NP))
    tilt = tx[cell] * (X - seeds[cell, 0]) + tz[cell] * (Z - seeds[cell, 1])
    fine = sum(np.sin(X * a + Z * b + c) for a, b, c in rng.uniform(-60, 60, (8, 3))) / 8
    kept = (np.sin(seeds[:, 0] * 7.1 + 1.3) + np.cos(seeds[:, 1] * 6.3 - 0.4) + rng.uniform(-0.6, 0.6, NP)) > -0.5
    cover = np.where(kept[cell], 1.0, 0.0)
    cover = np.clip(cover * (1.0 - 0.9 * seam * (fine > 0.1)), 0, 1)   # chipped where a kept plate meets a lost one
    crack = np.clip(1 - edge / 0.011, 0, 1)
    depth = (lift + tilt) * bevel - crack * 0.014
    gz = np.gradient(depth, axis=0) / (zs[1] - zs[0])        # rising toward the top of the frame: a lit top edge
    edge_light = 1 + 0.55 * np.clip(-gz * 1.6, 0, 1) - 0.45 * np.clip(gz * 1.6, 0, 1)
    feet = 0.68 + 0.32 * np.clip((Z - Z.min()) / (Z.max() - Z.min()) * 1.6, 0, 1)   # darker and damper at the feet
    moss = (np.sin(X * 23 + 2) * np.cos(Z * 19) > 0.55) * seam
    col = np.ones((n, n, 4))
    tint = np.array((1.0, 1.0, 1.0)) * (1 - seam[..., None]) + np.array((1.0, 0.86, 0.68)) * seam[..., None]
    tint = tint * (1 - moss[..., None]) + np.array((0.55, 0.64, 0.42)) * moss[..., None]
    col[..., :3] = tint * ((1 - 0.88 * crack) * (1 - 0.35 * seam) * edge_light * feet)[..., None]
    col[..., 3] = cover
    out = []
    for mode in ("stone", "cracks"):
        sc = scene(W, W, "front", light=mode == "cracks", samples=samples)
        ob = grid_mesh("skin", xs, zs, depth, col if mode == "stone" else
                       np.dstack([np.ones((n, n, 3)), (crack * cover)[..., None]]))
        ob.rotation_euler = (math.pi / 2, 0, 0)    # the grid's y is up, its z toward the camera
        if mode == "stone":
            ob.data.materials.append(masked_photo_mat("pale", rock_photo(), 1.4, (0.22, 1.7)))
        else:
            m, nt, o = nodes("crackglow")
            vc = nt.nodes.new("ShaderNodeVertexColor")
            vc.layer_name = "m"
            em = nt.nodes.new("ShaderNodeEmission")
            nt.links.new(math_node(nt, "MULTIPLY", vc.outputs["Alpha"], 1.4), em.inputs["Strength"])
            nt.links.new(em.outputs[0], o.inputs["Surface"])
            ob.data.materials.append(m)
        a = render(sc, "stone_" + mode)
        out.append(a if mode == "stone" else as_light(a))
    return hstack(out)


# ---------------------------------------------------------------- dust (Shoulder Rush, Iron Skin, the ring)
def fx_dust(samples):
    """A puff of dust kicked from the floor: volume noise billowing out, settling and thinning over 8 frames, lit
    by the sun from the game's camera (128 x 128, its foot at (64, 104)); two variants (rows)."""
    rows = []
    for var in range(2):
        frames = []
        for k in range(8):
            q = k / 7
            sc = scene(128, 128, "game", light=False, samples=samples)
            sc.camera.data.shift_y = (104 - 64) / 128
            R = 0.26 + 0.52 * q ** 0.6
            bpy.ops.mesh.primitive_cube_add(size=2.0)
            dom = bpy.context.active_object
            dom.scale = (R * 1.25, R * 1.25, R * 0.95)
            dom.location = (0, 0, R * 0.62 + 0.06 * q)
            m, nt, out = nodes("dust")
            tc = nt.nodes.new("ShaderNodeTexCoord")
            nz = nt.nodes.new("ShaderNodeTexNoise")
            nz.noise_dimensions = "4D"
            nz.inputs["Scale"].default_value = 2.2
            nz.inputs["Detail"].default_value = 5.0
            nz.inputs["Roughness"].default_value = 0.6
            nz.inputs["W"].default_value = var * 7.3 + q * 0.9
            nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
            ln = nt.nodes.new("ShaderNodeVectorMath")
            ln.operation = "LENGTH"
            nt.links.new(tc.outputs["Object"], ln.inputs[0])
            fall = math_node(nt, "SUBTRACT", 1.0, ln.outputs["Value"])
            dens = math_node(nt, "ADD", math_node(nt, "MULTIPLY", math_node(nt, "SUBTRACT", nz.outputs["Fac"], 0.5), 2.2),
                             math_node(nt, "MULTIPLY", fall, 1.3))
            dens = math_node(nt, "MULTIPLY", math_node(nt, "SUBTRACT", dens, 0.25, clamp=True), 26.0 * (1 - q) ** 1.3 + 1.5)
            vol = nt.nodes.new("ShaderNodeVolumePrincipled")
            vol.inputs["Color"].default_value = (*lin((0.86, 0.82, 0.76)), 1)
            vol.inputs["Anisotropy"].default_value = 0.25
            nt.links.new(dens, vol.inputs["Density"])
            nt.links.new(vol.outputs[0], out.inputs["Volume"])
            dom.data.materials.append(m)
            frames.append(render(sc, "dust_%d_%d" % (var, k)))
        rows.append(hstack(frames))
    return np.concatenate(rows, 0)


# ---------------------------------------------------------------- the floor: cracks, skid marks
def crack_field(X, Y, rng, arms=7, reach=1.15):
    """Cracks running out from the middle (wandering, forking): distance to the nearest crack, in metres."""
    segs = []
    for i in range(arms):
        a = i * TAU / arms + rng.uniform(-0.3, 0.3)
        p = np.array((0.0, 0.0))
        L = reach * rng.uniform(0.55, 1.0)
        for s in range(10):
            a += rng.uniform(-0.45, 0.45)
            q = p + np.array((math.cos(a), math.sin(a))) * L / 10
            segs.append((p, q))
            if rng.random() < 0.22:
                b = a + rng.choice((-1, 1)) * rng.uniform(0.6, 1.1)
                pp = p
                for _ in range(rng.integers(2, 5)):
                    b += rng.uniform(-0.4, 0.4)
                    qq = pp + np.array((math.cos(b), math.sin(b))) * L / 12
                    segs.append((pp, qq))
                    pp = qq
            p = q
    d = np.full(X.shape, 9.0)
    for p, q in segs:
        v = q - p
        t = np.clip(((X - p[0]) * v[0] + (Y - p[1]) * v[1]) / (v @ v + 1e-9), 0, 1)
        d = np.minimum(d, np.hypot(X - (p[0] + t * v[0]), Y - (p[1] + t * v[1])))
    return d


def fx_cracks(samples):
    """Battering Ram's floor cracking: the Warrens' own floor photo split by cracks running out a tile, their lips
    broken and lifted, grit in them; from the game's camera (192 x 128, the impact in the middle). Frame 0 the stone
    (sun-lit, alpha), frame 1 the cracks alone as light (the power move: burning crimson from inside)."""
    W, H = 192, 128
    rng = np.random.default_rng(11)
    xs = np.linspace(-1.55, 1.55, 220)
    ys = np.linspace(-1.55, 1.55, 220)
    X, Y = np.meshgrid(xs, ys)
    d = crack_field(X, Y, rng)
    r = np.hypot(X, Y)
    width = 0.022 * np.clip(1.25 - r / 1.2, 0.35, 1.25)
    inside = np.clip(1 - d / width, 0, 1)
    lip = np.exp(-((d - width * 1.4) / (width * 0.9)) ** 2)
    plates = np.sin(X * 9.3 + 1.7) * np.sin(Y * 8.1 - 0.4)
    z = -inside * 0.035 + lip * 0.006 * (1 + 0.6 * plates) + np.where(r < 0.45, -0.012 * (1 - r / 0.45), 0)
    near = np.clip(1 - d / (width * 4.5), 0, 1)
    alpha = np.clip(near * 1.3 + np.clip(1 - r / 0.55, 0, 1) * 0.7, 0, 1) * np.clip((1.3 - r) / 0.35, 0, 1)
    col = np.ones(X.shape + (4,))
    col[..., :3] = (1 - 0.82 * inside)[..., None]
    col[..., 3] = alpha
    out = []
    for mode in ("stone", "glow"):
        sc = scene(W, H, "game", light=mode == "glow", samples=samples)
        if mode == "stone":
            ob = grid_mesh("crack", xs, ys, z, col)
            ob.data.materials.append(masked_photo_mat("floor", FLOOR, 1 / 2.1, (0.9, 1.0)))
            prng = random.Random(5)
            chipm = stone_mat("grit", FLOOR, (0.8, 0.9))
            for i in range(40):     # grit thrown up along the cracks
                a, rr = prng.uniform(0, TAU), prng.uniform(0.15, 1.0)
                c = link(bpy.data.objects.new("g", chip_mesh(prng, prng.uniform(0.012, 0.03))))
                c.location = (math.cos(a) * rr, math.sin(a) * rr, 0.005)
                c.rotation_euler = (prng.uniform(0, 3), prng.uniform(0, 3), prng.uniform(0, 3))
                c.data.materials.append(chipm)
        else:
            glow = np.dstack([np.ones(X.shape + (3,)), (inside ** 0.7 * np.clip(1.2 - r / 1.1, 0, 1))[..., None]])
            ob = grid_mesh("crack", xs, ys, z + 0.002, glow)
            m, nt, o = nodes("crackglow")
            vc = nt.nodes.new("ShaderNodeVertexColor")
            vc.layer_name = "m"
            em = nt.nodes.new("ShaderNodeEmission")
            nt.links.new(math_node(nt, "MULTIPLY", vc.outputs["Alpha"], 1.6), em.inputs["Strength"])
            nt.links.new(em.outputs[0], o.inputs["Surface"])
            ob.data.materials.append(m)
        a = render(sc, "cracks_" + mode)
        out.append(a if mode == "stone" else as_light(a))
    return hstack(out)


def fx_skid(samples):
    """Shoulder Rush: two skid marks scuffed into the floor where he plants his feet, grit pushed up at their ends;
    top-down, along +x (fx.gd lays it flat 2:3 and turns it to the rush), 128 x 64."""
    W, H = 128, 64
    xs = np.linspace(-W / 2, W / 2, 200) / PX_PER_M
    ys = np.linspace(-H / 2, H / 2, 100) / PX_PER_M
    X, Y = np.meshgrid(xs, ys)
    rng = np.random.default_rng(3)
    z = np.zeros(X.shape)
    a = np.zeros(X.shape)
    shade = np.ones(X.shape)
    for k, (y0, x0, x1) in enumerate(((-0.13, -0.78, 0.62), (0.12, -0.62, 0.78))):
        t = np.clip((X - x0) / (x1 - x0), 0, 1)
        yc = y0 + 0.03 * np.sin(t * 3 + k)
        w = 0.05 * (0.4 + 0.6 * t)
        on = (X > x0) & (X < x1)
        g = np.exp(-((Y - yc) / w) ** 2) * on * np.clip(t * 4, 0, 1)
        scratch = 0.6 + 0.4 * np.sin(Y * 260 + rng.uniform(0, 6))
        z -= g * 0.008 * scratch
        heap = np.exp(-(((X - x1 - 0.04) / 0.07) ** 2 + ((Y - yc) / (w * 1.4)) ** 2))
        z += heap * 0.02
        shade *= 1 - 0.35 * g * scratch
        a = np.maximum(a, np.clip(g * 1.6 + heap * 1.5, 0, 1))
    col = np.ones(X.shape + (4,))
    col[..., :3] = np.clip(shade, 0, 1)[..., None] * np.array((1.05, 1.0, 0.95))
    col[..., 3] = np.clip(a, 0, 0.92)
    sc = scene(W, H, "top", light=False, samples=samples)
    ob = grid_mesh("skid", xs, ys, z, col)
    ob.data.materials.append(masked_photo_mat("floor", FLOOR, 1 / 2.1, (0.8, 1.15)))
    return render(sc, "skid")


# ---------------------------------------------------------------- fire (T118): one flame shader for every flame
# Mantaflow (the card's first choice) fails inside the pip bpy 5.3 build (its embedded scripts raise in the solver), so
# every flame is volume noise, the card's fallback: a heat field (a shape broken by 4D noise rising with time) run through
# one ramp, dark red -> orange -> yellow -> white, as emission on black. The same FIRE ramp and fire_mat make the torch,
# the bolt, the burst, the pillar and the band, so every flame in the game's effects has one look.
FIRE = [(0.0, (0.0, 0.0, 0.0)), (0.1, (0.22, 0.03, 0.01)), (0.3, (0.72, 0.13, 0.02)), (0.52, (1.0, 0.34, 0.05)),
        (0.72, (1.0, 0.56, 0.15)), (0.9, (1.0, 0.8, 0.45)), (1.0, (1.0, 0.95, 0.82))]


def fnoise(nt, vec, scale, w, shift=(0, 0, 0), stretch=1.0, detail=5.0, rough=0.55, distort=0.0):
    """4D noise (W is time) over object coordinates squashed by `stretch` in z (< 1: tall tongues), moved by shift."""
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Location"].default_value = shift
    mp.inputs["Scale"].default_value = (1.0, 1.0, stretch)
    nt.links.new(vec, mp.inputs["Vector"])
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.noise_dimensions = "4D"
    nz.inputs["Scale"].default_value = scale
    nz.inputs["Detail"].default_value = detail
    nz.inputs["Roughness"].default_value = rough
    nz.inputs["Distortion"].default_value = distort
    nz.inputs["W"].default_value = w
    nt.links.new(mp.outputs[0], nz.inputs["Vector"])
    return nz.outputs["Fac"]


def fire_mat(name, field, strength):
    """field(nt, M, p, x, y, z) -> the heat socket (0 cold, 1 white-hot) over the domain's object coordinates."""
    m, nt, out = nodes(name)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs[0])

    def M(op, a, b=None, clamp=False):
        return math_node(nt, op, a, b, clamp)
    heat = M("MAXIMUM", field(nt, M, tc.outputs["Object"], *sep.outputs[:3]), 0.0)
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    els = ramp.color_ramp.elements
    els[0].position, els[0].color = FIRE[0][0], (*FIRE[0][1], 1)
    els[1].position, els[1].color = FIRE[-1][0], (*lin(FIRE[-1][1]), 1)
    for pos, c in FIRE[1:-1]:
        e = els.new(pos)
        e.color = (*lin(c), 1)
    nt.links.new(heat, ramp.inputs["Fac"])
    em = nt.nodes.new("ShaderNodeEmission")
    nt.links.new(ramp.outputs["Color"], em.inputs["Color"])
    nt.links.new(M("MULTIPLY", M("POWER", heat, 1.6), strength), em.inputs["Strength"])
    nt.links.new(em.outputs[0], out.inputs["Volume"])
    return m


def fire_domain(mat, half, at=(0, 0, 0), metres=False):
    """A box of volume (half sizes in metres); its object coordinates run -1..1 across it, or are metres."""
    bpy.ops.mesh.primitive_cube_add(size=2.0, location=at)
    o = bpy.context.active_object
    o.scale = half
    if metres:
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    o.data.materials.append(mat)
    return o


def as_fire(frames, peak=0.995):
    """Frames of emission -> light (colour at full strength, alpha = brightness), the strip scaled as one so its
    brightest pixels just reach 1 (the frames keep their brightness relative to each other)."""
    a = np.stack(frames)
    b = a[..., :3].max(-1)
    top = np.quantile(b[b > 0.02], peak) if (b > 0.02).any() else 1.0
    a[..., :3] = a[..., :3] / max(top, 1e-3)
    return hstack([as_light(np.clip(f, 0, 1)) for f in a])


def radial(M, x, y, cx=0.0, cy=0.0):
    return M("SQRT", M("ADD", M("POWER", M("SUBTRACT", x, cx), 2.0), M("POWER", M("SUBTRACT", y, cy), 2.0)))


TORCH_LIFE = [(0.45, 0.85, 0.0), (0.8, 1.0, 0.0), (1.0, 1.0, 0.0), (1.0, 0.95, 0.0), (0.95, 0.9, 0.08),
              (0.9, 0.8, 0.22), (0.82, 0.62, 0.42), (0.7, 0.4, 0.62)]   # per frame: height, heat, lift off the floor


def fx_torch(samples):
    """A torch of fire rising from the floor (Wildfire's tongues, Flashfire's crest and the fire under each foe):
    8 frames of 96 px from the game's camera, its foot at (48, 92); it leaps up, burns and lifts off as it dies.
    Two variants (rows), so a ring of them is never one flame repeated."""
    frames = []
    for var in range(2):
        for k, (hq, iq, lift) in enumerate(TORCH_LIFE):
            q = k / 7

            def field(nt, M, p, x, y, z, hq=hq, iq=iq, lift=lift, q=q, sd=var * 13.7):
                h = M("MULTIPLY", M("ADD", z, 1.0), 0.5)                     # 0 at the floor, 1 at the domain's top
                he = M("DIVIDE", h, hq)
                n1 = fnoise(nt, p, 1.5, 3.1 + sd + q * 1.3, (0, 0, -q * 2.2), 0.5, 4.0)
                n2 = fnoise(nt, p, 4.2, 7.7 + sd + q * 2.1, (0, 0, -q * 3.6), 0.6, 5.0, 0.6)
                sway = M("MULTIPLY", M("SUBTRACT", n1, 0.5), M("ADD", M("MULTIPLY", he, 1.5), 0.3))
                r = M("ADD", radial(M, x, y), sway)
                w = M("MAXIMUM", M("MULTIPLY", M("POWER", M("SUBTRACT", 1.0, he, clamp=True), 0.5), 0.9), 0.02)
                f = M("ADD", M("SUBTRACT", 1.0, M("DIVIDE", r, w)), M("MULTIPLY", M("SUBTRACT", n2, 0.5), M("MULTIPLY", he, 2.6)))
                f = M("SUBTRACT", f, M("MULTIPLY", M("SUBTRACT", 1.0, h, clamp=True), lift * 2.2))   # dying: it leaves the floor
                cool = M("SUBTRACT", 1.0, M("MULTIPLY", he, 0.78), clamp=True)
                return M("MULTIPLY", M("MULTIPLY", M("MINIMUM", M("MULTIPLY", f, 1.3), 1.0), cool), iq * 0.95)
            sc = scene(96, 96, "game", light=True, samples=samples, denoise=False)
            sc.camera.data.shift_y = (92 - 48) / 96
            fire_domain(fire_mat("torch", field, 9.0), (0.42, 0.42, 0.95), (0, 0, 0.95))
            frames.append(render(sc, "torch_%d_%d" % (var, k)))
    a = as_fire(frames, 0.999)
    return np.concatenate([a[:, :96 * 8], a[:, 96 * 8:]], 0)


def fx_fireball(samples):
    """Firebolt's bolt: a ball of fire with its flame streaming behind it, 8 frames of 128 px seen level; its heart at
    (64, 84), the flame trailing up (fx.gd turns the tail against the flight and plays the frames on the way)."""
    frames = []
    hz = -20 / PX_PER_M
    for k in range(8):
        q = k / 8

        def field(nt, M, p, x, y, z, q=q):
            zz = M("SUBTRACT", z, hz)
            hn = M("DIVIDE", M("ADD", zz, 0.26), 0.9)                   # 0 under the ball, 1 at the flame's tip
            n1 = fnoise(nt, p, 2.2, 1.7 + q * 1.6, (0, 0, -q * 2.6), 0.45, 4.0)
            n2 = fnoise(nt, p, 6.0, 5.3 + q * 2.4, (0, 0, -q * 4.0), 0.5, 5.0, 0.6)
            w = M("MINIMUM", M("SQRT", M("DIVIDE", M("MAXIMUM", hn, 0.0), 0.3)),
                  M("POWER", M("DIVIDE", M("SUBTRACT", 1.0, hn, clamp=True), 0.7), 0.75))
            w = M("MAXIMUM", M("MULTIPLY", w, 0.27), 0.01)
            r = M("ADD", radial(M, x, y), M("MULTIPLY", M("SUBTRACT", n1, 0.5), M("ADD", M("MULTIPLY", hn, 0.5), 0.06)))
            f = M("ADD", M("SUBTRACT", 1.0, M("DIVIDE", r, w)), M("MULTIPLY", M("SUBTRACT", n2, 0.5), M("MULTIPLY", hn, 1.6)))
            f = M("SUBTRACT", f, M("MULTIPLY", M("MAXIMUM", M("MULTIPLY", hn, -1.0), 0.0), 40.0))   # nothing under the ball
            heart = M("SUBTRACT", 1.0, M("DIVIDE", M("SQRT", M("ADD", M("POWER", x, 2.0), M("ADD", M("POWER", y, 2.0),
                      M("POWER", zz, 2.0)))), 0.16), clamp=True)
            cool = M("SUBTRACT", 1.0, M("MULTIPLY", M("MAXIMUM", hn, 0.0), 0.6), clamp=True)
            return M("ADD", M("MULTIPLY", M("MINIMUM", M("MULTIPLY", f, 1.5), 1.0), cool), M("MULTIPLY", heart, 0.2))
        sc = scene(128, 128, "front", light=True, samples=samples, denoise=False)
        fire_domain(fire_mat("bolt", field, 6.0), (0.45, 0.45, 0.99), (0, 0, 0), metres=True)
        frames.append(render(sc, "fireball_%d" % k))
    return as_fire(frames, 0.9)


def fx_burst(samples):
    """Firebolt's hit: a ball of fire bursting in the air, white-hot, then orange, then dark red tatters rising and
    gone; 8 frames of 128 px seen level, the burst's heart in the middle."""
    frames = []
    for k in range(8):
        q = k / 7
        R = 0.3 + 0.55 * q ** 0.5

        def field(nt, M, p, x, y, z, q=q, R=R):
            cz = 0.28 * q ** 1.3
            n1 = fnoise(nt, p, 2.4, 2.3 + q * 1.4, (0, 0, -q * 1.4), 0.8 - 0.3 * q, 4.0)
            n2 = fnoise(nt, p, 5.5, 9.1 + q * 2.0, (0, 0, -q * 2.4), 0.7, 5.0, 0.5)
            r = M("SQRT", M("ADD", M("POWER", x, 2.0), M("ADD", M("POWER", y, 2.0), M("POWER", M("SUBTRACT", z, cz), 2.0))))
            f = M("SUBTRACT", 1.0, M("DIVIDE", r, R))
            f = M("ADD", f, M("MULTIPLY", M("SUBTRACT", n1, 0.5), 0.7 + 1.3 * q))
            f = M("SUBTRACT", f, M("MULTIPLY", n2, 0.15 + 1.05 * q))     # it breaks into tatters as it cools
            n3 = fnoise(nt, p, 3.2, 4.4 + q * 1.8, (0, 0, -q * 3.0), 0.4, 4.0, 0.5)
            f = M("ADD", f, M("MULTIPLY", M("SUBTRACT", n3, 0.45), M("MULTIPLY", M("MAXIMUM", z, 0.0), 1.4 * q)))
            return M("MULTIPLY", M("MINIMUM", M("MULTIPLY", f, 1.6), 1.0), max(0.12, 1.35 - 1.15 * q ** 0.8))
        sc = scene(128, 128, "front", light=True, samples=samples, denoise=False)
        fire_domain(fire_mat("burst", field, 9.0), (0.99, 0.6, 0.99), (0, 0, 0))
        frames.append(render(sc, "burst_%d" % k))
    return as_fire(frames, 0.97)


def fx_pillar(samples):
    """Flashfire's pillar: a straight, thick column of fire falling (its grain streaming down), a white-hot core,
    dissolving at the top; 4 frames of 64 x 256 seen level (fx.gd stretches it from above the head to the feet)."""
    frames = []
    top, bot = 128 / PX_PER_M, -128 / PX_PER_M
    for k in range(4):
        q = k / 4

        def field(nt, M, p, x, y, z, q=q):   # draft 4: a wide, smooth beam, white at its heart (the mock-up's)
            n1 = fnoise(nt, p, 2.6, 4.1 + q * 0.8, (0, 0, q * 1.8), 0.22, 4.0)
            n2 = fnoise(nt, p, 6.5, 8.3 + q * 1.1, (0, 0, q * 2.6), 0.3, 5.0, 0.4)
            cap = M("ADD", M("MULTIPLY", M("SQRT", M("MULTIPLY", M("SUBTRACT", top - 0.05, z), 1 / 0.5, clamp=True)), 0.44), 0.005)
            r = M("ADD", M("DIVIDE", radial(M, x, y), cap), M("MULTIPLY", M("SUBTRACT", n1, 0.5), 0.35))   # a rounded cap
            f = M("ADD", M("SUBTRACT", 1.0, r), M("MULTIPLY", M("SUBTRACT", n2, 0.5), 0.5))
            f = M("MULTIPLY", f, M("ADD", M("MULTIPLY", M("POWER", n2, 2.0), 0.6), 0.8))   # faint streaks down it
            ends = M("MINIMUM", M("MULTIPLY", M("SUBTRACT", z, bot), 6.0), 1.0)
            core = M("SUBTRACT", 1.0, M("DIVIDE", radial(M, x, y), M("MULTIPLY", cap, 0.64)), clamp=True)
            base = M("ADD", M("MULTIPLY", M("SUBTRACT", 1.0, M("DIVIDE", M("SUBTRACT", z, bot), 0.8), clamp=True), 0.5), 1.0)
            ends = M("MULTIPLY", ends, M("MULTIPLY", M("SUBTRACT", 0.5, M("ABSOLUTE", x)), 7.0, clamp=True))
            heat = M("ADD", M("MINIMUM", M("MULTIPLY", f, 0.95), 1.0), M("MULTIPLY", core, 0.9))
            return M("MULTIPLY", M("MULTIPLY", heat, base), M("MAXIMUM", ends, 0.0))
        sc = scene(64, 256, "front", light=True, samples=samples, denoise=False)
        fire_domain(fire_mat("pillar", field, 6.0), (0.5, 0.5, 2.0), (0, 0, 0), metres=True)
        frames.append(render(sc, "pillar_%d" % k))
    return as_fire(frames, 0.99)


WAVE_R = 3.5 * 68 / PX_PER_M      # the wave's reach in the power move, 3.5 tiles (fx.gd TX = 68 px); fx.gd scales it to R
WAVE_K = 0.55                     # stored at 0.55 of real size: fx.gd draws it at R / 3.5 / 0.55
WAVE_W, WAVE_H, WAVE_Y = 320, 248, 140   # a frame, and the ring's middle in it


def wave_stages():
    """(crest radius, band depth, crest height, life) for each frame: it rolls out over 7 frames, a mass of fire round
    the hero at first, then a band a third of the radius deep, the crest lower the further it runs; then it dies back
    over 3 (EFFECTS.md 5c)."""
    out = []
    for k in range(7):
        t = k / 6
        rc = WAVE_R * (0.18 + 0.82 * (1 - (1 - t) ** 2))
        out.append((rc, rc * (1.0 - 0.62 * t), 1.5 - 0.55 * t, 1.0))   # filled round the hero at first
    for dk, hk, lf in ((0.9, 0.7, 0.85), (0.75, 0.45, 0.6), (0.6, 0.25, 0.35)):
        out.append((WAVE_R, WAVE_R * 0.35 * dk, 0.95 * hk, lf))
    return out


def wave_frame(k, stage, samples):
    """One frame of the wave: flames in columns over the band (a column's height from 2D noise, so heights vary along
    the crest and gaps open between tongues), tallest at the crest, its lip curling out, turbulence rising through
    them; the crest's foot white-hot on the floor; embers left on the scorched middle."""
    rc, depth, hc, lf = stage
    q = k / 9

    def field(nt, M, p, x, y, z):
        r = radial(M, x, y)
        nw = fnoise(nt, p, 0.9, 21.0 + q * 0.4, (0, 0, 0), 0.0, 2.0)          # the band wanders: no even hoop
        rr = M("SUBTRACT", M("ADD", r, M("MULTIPLY", M("SUBTRACT", nw, 0.5), 0.7)), M("MULTIPLY", z, 0.4))   # the lip leans out
        s = M("DIVIDE", M("SUBTRACT", rr, rc - depth), depth)              # 0 the band's inner edge, 1 the crest
        sc = M("MINIMUM", M("MAXIMUM", s, 0.0), 1.0)
        cols = fnoise(nt, p, 2.2, 2.0 + q * 0.7, (0, 0, 0), 0.0, 2.0, 0.5)   # tongues: 2D, a column's height
        tall = M("MULTIPLY", M("SUBTRACT", cols, 0.36), 1 / 0.34, clamp=True)
        cols3 = fnoise(nt, p, 1.1, 31.0 + q * 0.5, (0, 0, 0), 0.0, 2.0, 0.5)
        big = M("MULTIPLY", M("SUBTRACT", cols3, 0.64), 1 / 0.1, clamp=True)   # a few tongues twice the rest
        h = M("MULTIPLY", M("ADD", M("MULTIPLY", M("POWER", sc, 1.6), 0.85), 0.12),
              M("ADD", M("ADD", M("MULTIPLY", tall, 0.9), M("MULTIPLY", big, 1.1)), 0.4))   # over a curtain: no gaps to the floor
        h = M("MAXIMUM", M("MULTIPLY", M("MULTIPLY", h, hc), M("MULTIPLY", M("SUBTRACT", 1.05, s), 1 / 0.07, clamp=True)), 0.01)
        zh = M("DIVIDE", z, h)
        n2 = fnoise(nt, p, 5.0, 7.1 + q * 2.0, (0, 0, -q * 5.0), 0.55, 5.0, 0.55)
        n1 = fnoise(nt, p, 1.6, 3.3 + q * 1.5, (0, 0, -q * 3.0), 0.5, 3.0)
        f = M("ADD", M("SUBTRACT", 1.0, zh), M("MULTIPLY", M("SUBTRACT", n2, 0.5), M("ADD", M("MULTIPLY", zh, 2.2), 0.3)))
        f = M("ADD", f, M("MULTIPLY", M("SUBTRACT", n1, 0.5), 0.5))
        heat = M("MULTIPLY", M("MINIMUM", M("MAXIMUM", f, 0.0), 1.0), M("ADD", M("MULTIPLY", M("POWER", sc, 1.5), 0.6), 0.4))
        heat = M("MULTIPLY", heat, M("MULTIPLY", M("GREATER_THAN", s, 0.0), M("LESS_THAN", s, 1.05)))
        foot = M("MULTIPLY", M("EXPONENT", M("MULTIPLY", M("POWER", M("DIVIDE", M("SUBTRACT", s, 0.88), 0.18), 2.0), -1.0)),
                 M("SUBTRACT", 1.0, M("DIVIDE", z, 0.3), clamp=True))      # white-hot where the crest is thick, soft,
        foot = M("MULTIPLY", foot, M("ADD", M("MULTIPLY", M("SUBTRACT", n1, 0.5), 1.6), 0.75))   # and broken: no line
        cols2 = fnoise(nt, p, 3.6, 5.0 + q * 0.9, (0, 0, 0), 0.0, 2.0, 0.5)   # small flames all through the band,
        dense = M("MULTIPLY", M("ADD", s, 0.35), 1 / 0.75, clamp=True)        # sparser toward the scorched middle
        small = M("MULTIPLY", M("SUBTRACT", cols2, M("SUBTRACT", 0.72, M("MULTIPLY", dense, 0.22))), 1 / 0.2, clamp=True)
        h2 = M("MAXIMUM", M("MULTIPLY", M("MULTIPLY", small, dense), 0.6 * hc), 0.01)
        f2 = M("ADD", M("SUBTRACT", 1.0, M("DIVIDE", z, h2)), M("MULTIPLY", M("SUBTRACT", n2, 0.5), 0.6))
        f2 = M("MULTIPLY", M("MINIMUM", M("MAXIMUM", f2, 0.0), 1.0), M("MULTIPLY", M("LESS_THAN", s, 1.0), 1.1))
        inside = M("LESS_THAN", rr, rc)
        heat = M("MAXIMUM", heat, M("MULTIPLY", f2, inside))
        heat = M("MAXIMUM", heat, M("MULTIPLY", foot, 1.45 * lf * lf))    # past 1: white, brighter; gone as it dies
        cl = fnoise(nt, p, 2.0, 41.0, (0, 0, 0), 0.0, 2.0, 0.5)               # dying, it breaks into clumps
        heat = M("MULTIPLY", heat, M("MULTIPLY", M("SUBTRACT", cl, 0.2 + (1 - lf) * 0.6), 1 / 0.18, clamp=True))
        # the scorched middle: embers thinning toward the centre, sparks over them, a dull red glow on the floor
        out_r = M("DIVIDE", r, rc)
        n4 = fnoise(nt, p, 5.0, 11.0 + q, (0, 0, 0), 0.0, 1.0)
        thr = M("ADD", M("MULTIPLY", M("SUBTRACT", 1.0, out_r, clamp=True), 0.16), 0.6 - (1 - lf) * 0.12)
        ember = M("MULTIPLY", M("MULTIPLY", M("SUBTRACT", n4, thr), 8.0, clamp=True),
                  M("SUBTRACT", 1.0, M("DIVIDE", z, 0.07), clamp=True))
        n5 = fnoise(nt, p, 7.0, 13.0 + q * 3.0, (0, 0, -q * 2.0), 1.0, 1.0)
        spark = M("MULTIPLY", M("MULTIPLY", M("SUBTRACT", n5, 0.74), 1 / 0.05, clamp=True),
                  M("SUBTRACT", 1.0, M("DIVIDE", z, 0.7), clamp=True))
        bed = M("MULTIPLY", M("MULTIPLY", M("POWER", M("MINIMUM", out_r, 1.0), 2.0), 0.42 * lf * lf),
                M("SUBTRACT", 1.0, M("DIVIDE", z, 0.12), clamp=True))
        bed = M("MULTIPLY", bed, inside)
        # thin, so their heat goes past 1 to be seen at all: fire_by_brightness gives them their colour after
        mid = M("MAXIMUM", M("MAXIMUM", M("MULTIPLY", ember, 3.2), M("MULTIPLY", spark, M("MULTIPLY", out_r, 2.2))), bed)
        heat = M("MAXIMUM", heat, M("MULTIPLY", mid, M("LESS_THAN", r, rc)))
        return M("MULTIPLY", M("MULTIPLY", heat, lf), M("MULTIPLY", z, 60.0, clamp=True))
    sc = scene(WAVE_W, WAVE_H, "game", light=True, samples=samples, denoise=False)
    sc.camera.data.ortho_scale = max(WAVE_W, WAVE_H) / (PX_PER_M * WAVE_K)
    sc.camera.data.shift_y = (WAVE_Y - WAVE_H / 2) / max(WAVE_W, WAVE_H)
    fire_domain(fire_mat("wave", field, 1.2), (WAVE_R + 1.0, WAVE_R + 1.0, 1.2), (0, 0, 0), metres=True)
    return render(sc, "wave_%d" % k)


def fx_fire_band(samples):
    """Flashfire's wave, whole, from the game's camera (owner after T118's draft 3: "it looks like a ring burner on a
    stove"; the mock-up's wave is a body of fire): a band of flames of every size, tallest at the crest, its lip curling
    out, scattering to embers on a scorched middle; 10 frames of 320 x 248 in a 5 x 2 grid at 0.55 of real size, the
    ring's middle at (160, 140)."""
    frames = [wave_frame(k, st, samples * 2) for k, st in enumerate(wave_stages())]   # twice: its grain shows, drawn 1.8x
    a = fire_by_brightness(as_fire(frames, 0.999))
    return np.concatenate([a[:, :WAVE_W * 5], a[:, WAVE_W * 5:]], 0)


def fire_by_brightness(a, mix=0.75, lift=2.2):
    """Colour each pixel of a light strip by its own brightness through the FIRE ramp, as a fire's colour follows its
    heat: dim fire deep orange, bright fire white. A thin wisp of white-hot heat otherwise renders dim and pale, grey
    on the floor (T118 draft 4's small flames)."""
    xs = np.array([p for p, _ in FIRE])
    cs = np.array([c for _, c in FIRE])
    out = a.copy()
    out[..., 3] = (1 - np.exp(-lift * a[..., 3])) / (1 - np.exp(-lift))   # mid-tones lifted: a fire is bright through
    t = out[..., 3]
    ramp = np.stack([np.interp(t, xs, cs[:, i]) for i in range(3)], -1)
    ramp = ramp / np.maximum(ramp.max(-1, keepdims=True), 1e-4)
    out[..., :3] = np.clip(a[..., :3] * (1 - mix) + ramp * mix, 0, 1)
    return out



WILD_R = 1.25 * 68 / PX_PER_M     # Wildfire's splash at its widest: 1.25 tiles round the target (fx.gd TX = 68 px)
WILD_W, WILD_H, WILD_Y = 224, 200, 136   # a frame, and the target's point in it (real size)


def wild_stages():
    """(radius, flame height, life) for each frame: the fireball's fire splashes out over the first three frames and
    stands up tallest at its heart, then sinks over the rest, breaking into clumps and embers (T118b)."""
    out = []
    for k in range(10):
        t = k / 9
        u = min(t / 0.3, 1.0)
        rad = WILD_R * (0.35 + 0.65 * (1 - (1 - u) ** 2))
        hgt = 1.35 * min(1.0, 0.45 + t * 2.4) * (1.0 if t < 0.4 else max(0.18, 1 - (t - 0.4) * 1.45))
        lf = 1.0 if t < 0.5 else max(0.15, 1 - (t - 0.5) * 1.7)
        out.append((rad, hgt, lf))
    return out


def wild_frame(k, stage, samples):
    """One frame of Wildfire: a filled patch of flames of every size round the target (no ring): a mass at its heart,
    columns of uneven height (2D noise) thinning to small scattered licks toward a ragged edge, turbulence rising
    through them; embers and sparks on the scorched floor as it dies."""
    rad, hgt, lf = stage
    q = k / 9

    def field(nt, M, p, x, y, z):
        r = radial(M, x, y)
        nw = fnoise(nt, p, 1.4, 17.0 + q * 0.3, (0, 0, 0), 0.0, 2.0)            # the edge wanders: no circle
        s = M("DIVIDE", M("ADD", r, M("MULTIPLY", M("SUBTRACT", nw, 0.5), 0.55 * rad)), rad)   # 0 the heart, 1 the edge
        sc = M("SUBTRACT", 1.0, s, clamp=True)                                  # 1 at the heart, 0 past the edge
        cols = fnoise(nt, p, 1.9, 2.0 + q * 0.8, (0, 0, 0), 0.0, 2.0, 0.5)     # tongues: a column's height
        tall = M("MULTIPLY", M("SUBTRACT", cols, 0.45), 1 / 0.3, clamp=True)
        cols3 = fnoise(nt, p, 1.2, 31.0 + q * 0.5, (0, 0, 0), 0.0, 2.0, 0.5)
        big = M("MULTIPLY", M("SUBTRACT", cols3, 0.6), 1 / 0.12, clamp=True)   # a few tongues much taller
        # separate tongues with dark gaps between them (a filled disc seen from this high reads as a cloud): a column
        # burns only where its noise beats a threshold that rises outward, so the edge is scattered licks, never a rim
        m = M("SUBTRACT", cols, M("SUBTRACT", 0.56, M("MULTIPLY", sc, 0.14)))   # > 0 inside a tongue, most at its middle
        keep = M("MULTIPLY", m, 1 / 0.05, clamp=True)
        h = M("MULTIPLY", M("ADD", M("MULTIPLY", M("POWER", sc, 1.2), 0.75), 0.25),
              M("ADD", M("ADD", M("MULTIPLY", tall, 1.1), M("MULTIPLY", big, 0.7)), 0.25))
        h = M("MAXIMUM", M("MULTIPLY", M("MULTIPLY", h, hgt), keep), 0.01)
        zh = M("DIVIDE", z, h)
        taper = M("MULTIPLY", M("SUBTRACT", m, M("MULTIPLY", zh, 0.1)), 1 / 0.025, clamp=True)   # narrowing to a tip
        n2 = fnoise(nt, p, 6.0, 7.1 + q * 2.0, (0, 0, -q * 5.0), 0.55, 5.0, 0.55)
        n1 = fnoise(nt, p, 2.0, 3.3 + q * 1.5, (0, 0, -q * 3.0), 0.5, 3.0)
        f = M("ADD", M("SUBTRACT", 1.0, zh), M("MULTIPLY", M("SUBTRACT", n2, 0.5), M("ADD", M("MULTIPLY", zh, 2.2), 0.3)))
        f = M("ADD", f, M("MULTIPLY", M("SUBTRACT", n1, 0.5), 0.5))
        heat = M("MULTIPLY", M("MINIMUM", M("MAXIMUM", f, 0.0), 1.0), M("ADD", M("MULTIPLY", M("POWER", sc, 1.2), 0.7), 0.3))
        heat = M("MULTIPLY", heat, M("MULTIPLY", M("GREATER_THAN", sc, 0.0), taper))
        core = M("MULTIPLY", M("EXPONENT", M("MULTIPLY", M("POWER", M("DIVIDE", s, 0.3), 2.0), -1.0)),
                 M("SUBTRACT", 1.0, M("DIVIDE", z, 0.2 * hgt + 0.04), clamp=True))   # white-hot low at the heart, soft
        core = M("MULTIPLY", core, M("ADD", M("MULTIPLY", M("SUBTRACT", n1, 0.5), 1.4), 0.8))
        heat = M("MAXIMUM", heat, M("MULTIPLY", M("MULTIPLY", core, keep), 0.45 * lf * lf))
        npatch = fnoise(nt, p, 3.2, 53.0 + q * 0.6, (0, 0, -q * 2.0), 0.3, 2.0, 0.5)   # darker red-brown patches in the body
        heat = M("MULTIPLY", heat, M("ADD", M("MULTIPLY", M("MULTIPLY", M("SUBTRACT", npatch, 0.35), 1 / 0.3, clamp=True), 0.35), 0.65))
        cl = fnoise(nt, p, 2.6, 41.0, (0, 0, 0), 0.0, 2.0, 0.5)                 # dying, it breaks into clumps
        heat = M("MULTIPLY", heat, M("MULTIPLY", M("SUBTRACT", cl, 0.18 + (1 - lf) * 0.62), 1 / 0.18, clamp=True))
        # embers and sparks on the scorched floor, more as it dies
        n4 = fnoise(nt, p, 6.0, 11.0 + q, (0, 0, 0), 0.0, 1.0)
        ember = M("MULTIPLY", M("MULTIPLY", M("SUBTRACT", n4, 0.62 - (1 - lf) * 0.1), 8.0, clamp=True),
                  M("SUBTRACT", 1.0, M("DIVIDE", z, 0.06), clamp=True))
        n5 = fnoise(nt, p, 8.0, 13.0 + q * 3.0, (0, 0, -q * 2.0), 1.0, 1.0)
        spark = M("MULTIPLY", M("MULTIPLY", M("SUBTRACT", n5, 0.75), 1 / 0.05, clamp=True),
                  M("SUBTRACT", 1.0, M("DIVIDE", z, 0.6 * hgt + 0.2), clamp=True))
        bed = M("MULTIPLY", M("MULTIPLY", sc, 0.2), M("SUBTRACT", 1.0, M("DIVIDE", z, 0.1), clamp=True))
        mid = M("MAXIMUM", M("MAXIMUM", M("MULTIPLY", ember, 4.0), M("MULTIPLY", spark, 1.4 * lf)), bed)
        mid = M("MULTIPLY", mid, M("MULTIPLY", M("MULTIPLY", M("GREATER_THAN", sc, 0.0), M("ADD", M("MULTIPLY", sc, 0.75), 0.25)),
                                   0.55 + 0.45 * lf))   # thicker toward the heart, never an even oval of specks
        heat = M("MAXIMUM", M("MULTIPLY", heat, lf), mid)
        return M("MULTIPLY", heat, M("MULTIPLY", z, 60.0, clamp=True))
    sc = scene(WILD_W, WILD_H, "game", light=True, samples=samples, denoise=False)
    sc.camera.data.shift_y = (WILD_Y - WILD_H / 2) / max(WILD_W, WILD_H)
    fire_domain(fire_mat("wildfire", field, 1.3), (WILD_R * 1.5 + 0.3, WILD_R * 1.5 + 0.3, 1.6), (0, 0, 0), metres=True)
    return render(sc, "wildfire_%d" % k)


def fx_wildfire(samples):
    """Wildfire, Firebolt's splash (T118b; owner: "It needs to lose the ring burner look for its aoe"): rendered whole
    from the game's camera like Flashfire's wave, a body of fire filling the ground round the target, tallest at its
    heart, scattered and ragged toward its edge, sinking to embers; 10 frames of 224 x 200 in a 5 x 2 grid at real
    size, the target at (112, 136)."""
    frames = [wild_frame(k, st, samples * 2) for k, st in enumerate(wild_stages())]
    a = fire_by_brightness(as_fire(frames, 0.999))
    return np.concatenate([a[:, :WILD_W * 5], a[:, WILD_W * 5:]], 0)


def blur_noise(shape, sigma, rng):
    from PIL import ImageFilter
    im = Image.fromarray((rng.random(shape) * 255).astype(np.uint8))
    a = np.asarray(im.filter(ImageFilter.GaussianBlur(sigma)), np.float32)
    return (a - a.mean()) / max(a.std(), 1e-3)


def fx_burnt(samples):
    """The scorch Wildfire and Flashfire leave: soot burnt into the floor, crazed charcoal at its heart, a ring of
    pale ash and a scatter of charred lumps with their shadows, lit by the sun; 256 px top-down, alpha (it darkens
    whatever floor it lies on; fx.gd lays it 2:3)."""
    rng = np.random.default_rng(7)
    n = 200
    xs = np.linspace(-128 / PX_PER_M, 128 / PX_PER_M, n)
    X, Y = np.meshgrid(xs, xs)
    r = np.hypot(X, Y) / (118 / PX_PER_M)
    th = np.arctan2(Y, X)
    lump = blur_noise((n, n), 9, rng)
    fine = blur_noise((n, n), 2.5, rng)
    edge = 1 + 0.16 * lump + 0.05 * np.sin(th * 3 + 1.1)
    rr = r / edge
    soot = np.clip(1.15 - rr ** 2.2, 0, 1)
    alpha = np.clip(soot * (0.88 + 0.12 * fine), 0, 1) * np.clip((1.02 - rr) / 0.3, 0, 1)
    ash = np.exp(-((rr - 0.8) / 0.09) ** 2) * np.clip(0.2 + 0.7 * fine, 0, 1) * 0.6
    col = np.zeros(X.shape + (4,))
    col[..., 0] = ash
    col[..., 1] = np.clip(1 - rr, 0, 1)
    col[..., 3] = alpha
    sc = scene(256, 256, "top", light=False, samples=samples)
    ob = grid_mesh("scorch", xs, xs, 0.004 * fine * (rr < 1), col)
    m, nt, out = nodes("soot")
    vc = nt.nodes.new("ShaderNodeVertexColor")
    vc.layer_name = "m"
    sv = nt.nodes.new("ShaderNodeSeparateColor")
    nt.links.new(vc.outputs["Color"], sv.inputs[0])
    tc = nt.nodes.new("ShaderNodeTexCoord")
    vo = nt.nodes.new("ShaderNodeTexVoronoi")
    vo.feature = "DISTANCE_TO_EDGE"
    vo.inputs["Scale"].default_value = 9.0
    nt.links.new(tc.outputs["Object"], vo.inputs["Vector"])
    craze = math_node(nt, "MULTIPLY", math_node(nt, "SUBTRACT", 1.0, math_node(nt, "MULTIPLY", vo.outputs["Distance"], 1 / 0.05,
                                                                               clamp=True)), sv.outputs[1])
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 60.0
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.inputs[6].default_value = (*lin((0.014, 0.012, 0.011)), 1)    # soot
    mix.inputs[7].default_value = (*lin((0.34, 0.32, 0.3)), 1)        # ash
    nt.links.new(math_node(nt, "MULTIPLY", sv.outputs[0], math_node(nt, "ADD", nz.outputs["Fac"], 0.3)), mix.inputs[0])
    dark = nt.nodes.new("ShaderNodeMix")
    dark.data_type = "RGBA"
    dark.blend_type = "MULTIPLY"
    nt.links.new(math_node(nt, "MULTIPLY", craze, 0.8), dark.inputs[0])
    nt.links.new(mix.outputs[2], dark.inputs[6])
    dark.inputs[7].default_value = (0.25, 0.22, 0.2, 1)
    bs = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bs.inputs["Roughness"].default_value = 0.8
    nt.links.new(dark.outputs[2], bs.inputs["Base Color"])
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mx = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(vc.outputs["Alpha"], mx.inputs[0])
    nt.links.new(tr.outputs[0], mx.inputs[1])
    nt.links.new(bs.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs["Surface"])
    ob.data.materials.append(m)
    char = stone_mat("char", rock_photo(), (0.1, 0.14))
    prng = random.Random(9)
    for i in range(34):     # charred lumps, thickest at the heart
        a, d = prng.uniform(0, TAU), (prng.random() ** 0.7) * 0.75 * 118 / PX_PER_M
        c = link(bpy.data.objects.new("c", chip_mesh(prng, prng.uniform(0.012, 0.035))))
        c.location = (math.cos(a) * d, math.sin(a) * d, 0.01)
        c.rotation_euler = (prng.uniform(0, 3), prng.uniform(0, 3), prng.uniform(0, 3))
        c.data.materials.append(char)
    return render(sc, "burnt")


def fx_ash(front, samples):
    """Ash Ward's silky strands of ash circling the waist: thin curls of grey smoke, feathered at their edges, braided
    round a ring, lit by the sun from the game's camera; the near half (front) or the far half (back), 128 x 64."""
    sc = scene(128, 64, "game", light=False, samples=samples)
    rng = random.Random(2)
    mats = {}
    for k in range(36):
        a0, span = rng.uniform(0, TAU), rng.uniform(2.6, 4.6)
        A, fq, ph = rng.uniform(0.02, 0.07), rng.uniform(1.2, 2.2), rng.uniform(0, TAU)
        rr, wid, al = rng.uniform(0.58, 0.74), rng.uniform(0.012, 0.03), round(rng.uniform(0.6, 1.0), 1)
        if al not in mats:
            m, nt, out = nodes("ash%.1f" % al)
            bs = nt.nodes.new("ShaderNodeBsdfPrincipled")
            bs.inputs["Base Color"].default_value = (*lin((0.6, 0.58, 0.55)), 1)
            bs.inputs["Roughness"].default_value = 1.0
            lw = nt.nodes.new("ShaderNodeLayerWeight")
            lw.inputs["Blend"].default_value = 0.5
            soft = math_node(nt, "MULTIPLY", math_node(nt, "POWER", math_node(nt, "SUBTRACT", 1.0, lw.outputs["Facing"], clamp=True), 1.5), al)
            tc = nt.nodes.new("ShaderNodeTexCoord")
            gz = nt.nodes.new("ShaderNodeTexNoise")       # grit: the strand broken into flakes
            gz.inputs["Scale"].default_value = 90.0
            gz.inputs["Detail"].default_value = 2.0
            nt.links.new(tc.outputs["Object"], gz.inputs["Vector"])
            soft = math_node(nt, "MULTIPLY", soft, math_node(nt, "MULTIPLY", math_node(nt, "SUBTRACT", gz.outputs["Fac"], 0.3), 2.5, clamp=True))
            tr = nt.nodes.new("ShaderNodeBsdfTransparent")
            mx = nt.nodes.new("ShaderNodeMixShader")
            nt.links.new(soft, mx.inputs[0])
            nt.links.new(tr.outputs[0], mx.inputs[1])
            nt.links.new(bs.outputs[0], mx.inputs[2])
            nt.links.new(mx.outputs[0], out.inputs["Surface"])
            mats[al] = m
        seg = []
        for i in range(90):
            t = i / 89
            th = a0 + span * t
            p = (math.cos(th) * rr, math.sin(th) * rr, A * math.sin(fq * th + ph) + 0.04 * t)
            if (p[1] < 0) == front:      # the camera looks from -y: y < 0 is the near half
                seg.append((p, math.sin(math.pi * t)))
            elif len(seg) > 2:
                strand(seg, wid, mats[al])
                seg = []
            else:
                seg = []
        if len(seg) > 2:
            strand(seg, wid, mats[al])
    return render(sc, "ash_%s" % ("front" if front else "back"))


def strand(seg, r, mat):
    t = tube([Vector(p) for p, _ in seg], r, mat, name="ash")
    for sp in t.data.splines:
        for pt, (_, s) in zip(sp.points, seg):
            pt.radius = max(0.05, s)
    return t


def fx_ash_front(samples):
    return fx_ash(True, samples)


def fx_ash_back(samples):
    return fx_ash(False, samples)


def fx_runes_cinders(samples):
    """The Cinders runes (fxlib.py's GLYPHS): five 64 px cells, row 0 with its glow, row 1 the core (as Fury's)."""
    strokes = rune_strokes("GLYPHS", "fxlib.py")
    return flat_glyphs(5, 64, lambda k: strokes[k], 1.9, samples, rough=True)


# ---------------------------------------------------------------- the Saltbinder (T119)
SALT_COL = (0.9, 0.91, 0.88)     # plain salt: the pool's rim, the frost
PALE_SALT = (0.85, 0.915, 0.885)   # T185, his shards, ring, glyph and crust: a quarter of the way to WHEEL_SALT (owner: "B: a hint")


def principled(nt, base, rough, **k):
    """A Principled BSDF node with its inputs set by name where this Blender has them (coat, subsurface, ...)."""
    bs = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bs.inputs["Base Color"].default_value = (*lin(base), 1)
    bs.inputs["Roughness"].default_value = rough
    for name, v in k.items():
        name = name.replace("_", " ")
        if name in bs.inputs:
            bs.inputs[name].default_value = v
    return bs


def salt_mat(name="salt", tone=1.0, col=SALT_COL):
    m, nt, out = nodes(name)
    bs = principled(nt, tuple(c * tone for c in col), 0.32, Subsurface_Weight=0.1, Subsurface_Scale=0.004)
    nt.links.new(bs.outputs[0], out.inputs["Surface"])
    return m


def water_mat(name="water", base=(0.55, 0.68, 0.72), clear=0.6):
    """Water seen against nothing: clear in its middle, its rim and the sun's point bright (Fresnel decides)."""
    m, nt, out = nodes(name)
    bs = principled(nt, base, 0.04, IOR=1.33)
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.35
    fac = math_node(nt, "ADD", math_node(nt, "MULTIPLY", lw.outputs["Fresnel"], clear), 1.0 - clear, clamp=True)
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mx = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(fac, mx.inputs[0])
    nt.links.new(tr.outputs[0], mx.inputs[1])
    nt.links.new(bs.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs["Surface"])
    return m


def turned(rng):
    from mathutils import Euler
    return np.array(Euler(tuple(rng.uniform(0, TAU, 3))).to_matrix())


CUBE_V = np.array([[x, y, z] for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)], float)
CUBE_F = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]


def grains(name, pts, sizes, rng, mat, rots=None, stretch=(0.7, 1.25)):
    """Grains of salt in one mesh: salt is cubic (halite), each grain a cube a little uneven, turned its own way."""
    verts, faces = [], []
    for i, (p, s) in enumerate(zip(pts, sizes)):
        R = rots[i] if rots is not None else turned(rng)
        v = (CUBE_V * rng.uniform(*stretch, 3) * s) @ R.T + np.asarray(p)
        b = len(verts)
        verts.extend(v.tolist())
        faces.extend([tuple(b + j for j in f) for f in CUBE_F])
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.materials.append(mat)
    return link(bpy.data.objects.new(name, me))


def shadow_floor(size=8.0):
    """A floor that shows only the shadows cast on it (Cycles' shadow catcher: written to alpha on a clear film)."""
    bpy.ops.mesh.primitive_plane_add(size=size)
    fl = bpy.context.active_object
    fl.is_shadow_catcher = True
    return fl


def holdout_floor(size=8.0):
    """A floor that hides what is under it and leaves nothing of itself (alpha 0): things rise through it."""
    bpy.ops.mesh.primitive_plane_add(size=size)
    fl = bpy.context.active_object
    m, nt, out = nodes("holdout")
    nt.links.new(nt.nodes.new("ShaderNodeHoldout").outputs[0], out.inputs["Surface"])
    fl.data.materials.append(m)
    return fl


def shrink(a, size):
    """Bring a render down to `size` (w, h) premultiplied, so its edge keeps no fringe."""
    pm = np.concatenate([a[..., :3] * a[..., 3:], a[..., 3:]], -1)
    chans = [np.asarray(Image.fromarray(pm[..., c].astype(np.float32), "F").resize(size, Image.LANCZOS)) for c in range(4)]
    out = np.stack(chans, -1)
    al = np.clip(out[..., 3:], 0, 1)
    rgb = np.where(al > 1e-4, out[..., :3] / np.maximum(al, 1e-4), 1.0)
    return np.concatenate([np.clip(rgb, 0, 1), al], -1)


def crystal_mesh(name, length, r, sides=6):
    """A long crystal, six-sided, pointed at both ends (its points a third of its length each)."""
    import bmesh
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    tip_a = bm.verts.new((0, 0, length / 2))
    tip_b = bm.verts.new((0, 0, -length / 2))
    rings = []
    for z in (length / 6, -length / 6):
        rings.append([bm.verts.new((math.cos(k * TAU / sides) * r, math.sin(k * TAU / sides) * r, z)) for k in range(sides)])
    for k in range(sides):
        j = (k + 1) % sides
        bm.faces.new((rings[0][k], rings[0][j], tip_a))
        bm.faces.new((rings[1][j], rings[1][k], tip_b))
        bm.faces.new((rings[0][j], rings[0][k], rings[1][k], rings[1][j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    return me


CHARM_FRAMES = 8


def fx_charm(samples):
    """Salt Charm's charm: a long crystal of salt bound at its waist with a dark cord, thrown, turning about its
    length through one turn of its six facets (8 frames, so the strip loops), each facet flashing as it meets a
    hard light, a faint glow in the stone; light pass, level, 32 px a frame (fx.gd tints it its core colour)."""
    frames = []
    for k in range(CHARM_FRAMES):
        sc = scene(32, 32, "front", light=True, samples=samples, denoise=False)
        m, nt, out = nodes("crystal")
        gl = nt.nodes.new("ShaderNodeBsdfGlossy")
        gl.inputs["Roughness"].default_value = 0.05
        em = nt.nodes.new("ShaderNodeEmission")
        lw = nt.nodes.new("ShaderNodeLayerWeight")
        lw.inputs["Blend"].default_value = 0.4
        nt.links.new(math_node(nt, "ADD", math_node(nt, "MULTIPLY", lw.outputs["Facing"], 0.35), 0.08), em.inputs["Strength"])
        add = nt.nodes.new("ShaderNodeAddShader")
        nt.links.new(gl.outputs[0], add.inputs[0])
        nt.links.new(em.outputs[0], add.inputs[1])
        nt.links.new(add.outputs[0], out.inputs["Surface"])
        ob = link(bpy.data.objects.new("charm", crystal_mesh("charm", across(19), across(4.2))))
        ob.data.materials.append(m)
        ob.rotation_mode = "XYZ"
        ob.rotation_euler = (0.9, 0.62, k / CHARM_FRAMES * TAU / 6)
        cord, ct, co = nodes("cord")
        ct.links.new(principled(ct, (0.05, 0.04, 0.03), 0.8).outputs[0], co.inputs["Surface"])
        for dz in (-0.006, 0.006):    # two turns of cord at its waist, following the stone round
            ring = [Vector((math.cos(a) * across(4.6), math.sin(a) * across(4.6), dz)) for a in np.linspace(0, TAU, 19)]
            t = tube([ob.matrix_basis @ p for p in ring], across(0.8), cord, name="cord")
        for at, e, size in (((-1.2, -2.0, 1.4), 90.0, 0.25), ((1.4, -1.6, -0.4), 40.0, 0.15)):   # a key and a rim
            ld = bpy.data.lights.new("l", "AREA")
            ld.energy, ld.size = e, size
            lo = link(bpy.data.objects.new("l", ld))
            lo.location = at
            lo.rotation_euler = (-Vector(at)).to_track_quat("-Z", "Y").to_euler()
        frames.append(as_light(render(sc, "charm_%d" % k)))
    return hstack(frames)


SHARD_FRAMES = 8


def fx_shards(samples):
    """Salt Charm's burst: crystals of salt flung out from the hit and falling, tumbling, a spray of finer grains
    beyond them, lit by the sun (the physical layer: fx.gd draws it among the actors); motion blur along each one's
    flight; 8 frames of 96 px from the game's camera, the hit in the middle."""
    rng = np.random.default_rng(23)
    n_big, n_fine = 26, 70
    dirs = rng.normal(0, 1, (n_big + n_fine, 3))
    dirs[:, 2] = np.abs(dirs[:, 2]) * 0.8 + 0.15
    dirs /= np.linalg.norm(dirs, axis=1, keepdims=True)
    speed = np.concatenate([rng.uniform(0.25, 0.55, n_big), rng.uniform(0.45, 0.8, n_fine)])
    size = np.concatenate([rng.uniform(across(1.1), across(2.4), n_big), rng.uniform(across(0.45), across(0.8), n_fine)])
    rot0 = [turned(rng) for _ in range(n_big + n_fine)]
    spin = rng.uniform(-6, 6, (n_big + n_fine, 3))

    def at(q):
        d = 1 - (1 - q) ** 2.2
        return dirs * (speed * d)[:, None] + np.array((0, 0, -0.32)) * q ** 2

    def rots(q):
        from mathutils import Euler
        return [R @ np.array(Euler(tuple(w * q)).to_matrix()) for R, w in zip(rot0, spin)]
    frames = []
    for k in range(SHARD_FRAMES):
        q1 = (k + 1) / SHARD_FRAMES
        q0 = max(0.0, q1 - 0.6 / SHARD_FRAMES)
        sc = scene(96, 96, "game", light=False, samples=samples)
        sc.render.use_motion_blur = True
        sc.render.motion_blur_shutter = 1.0
        for host in (sc.render, sc.cycles):
            if hasattr(host, "motion_blur_position"):
                host.motion_blur_position = "END"
        mat = salt_mat("salt", 1.05, PALE_SALT)
        objs = []
        for i, p in enumerate(at(q1)):   # one object a crystal, so each blurs along its own flight
            o = grains("s%d" % i, [(0, 0, 0)], [size[i]], rng, mat, rots=[rots(q1)[i]],
                       stretch=(0.8, 1.2) if i < n_big else (0.9, 1.1))
            objs.append(o)
        p0, p1 = at(q0), at(q1)
        for o, a, b in zip(objs, p0, p1):
            o.location = Vector(a)
            o.keyframe_insert("location", frame=1)
            o.location = Vector(b)
            o.keyframe_insert("location", frame=2)
        sc.frame_set(2)
        frames.append(render(sc, "shards_%d" % k))
    return hstack(frames)


def fx_drop(samples):
    """A drop of brine (Brine Mend's spiral, the water off the Drowned): a teardrop of water, clear in its middle,
    its rim and the sun's point bright; rendered at 4x, brought down to 8 x 12."""
    sc = scene(32, 48, "front", light=False, samples=samples)
    import bmesh
    me = bpy.data.meshes.new("drop")
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=16, radius=1.0)
    for v in bm.verts:
        if v.co.z > 0:   # drawn up to a point
            z = v.co.z
            v.co.x *= (1 - z) ** 0.9
            v.co.y *= (1 - z) ** 0.9
            v.co.z = z * 1.9
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    ob = link(bpy.data.objects.new("drop", me))
    ob.scale = (across(13),) * 3
    ob.location = (0, 0, -across(8))
    me.materials.append(water_mat())
    return shrink(render(sc, "drop"), (8, 12))


def fx_salt_ring(samples):
    """Salt Circle: a ring of white salt with a hint of turquoise (T185) laid on the floor, no glyphs: grains of salt
    thickest along the ring and in the floor photo's joints, in clumps, a few strays, their shadows on the floor (a shadow catcher), lit by
    the sun, from the game's camera (so already 2:3), 160 x 107."""
    W, H = 160, 107
    sc = scene(W, H, "game", light=False, samples=samples)
    rng = np.random.default_rng(11)
    floor = np.asarray(Image.open(FLOOR).convert("L"), np.float32) / 255
    per_m = floor.shape[1] / 1.05              # the photo covers one tile
    R = 0.86 * (W / 2) / PX_PER_M
    clump = rng.uniform(0, TAU, 3)
    pts, sizes = [], []
    while len(pts) < 2400:
        a = rng.uniform(0, TAU)
        stray = rng.random() < 0.08
        r = R * (1 + rng.normal(0, 0.09 if stray else 0.035) + 0.015 * math.sin(3 * a + 1))
        x, y = math.cos(a) * r, math.sin(a) * r
        f = floor[int(y * per_m) % floor.shape[0], int(x * per_m) % floor.shape[1]]
        dense = 0.55 + 0.45 * math.cos(2 * a + clump[0]) * math.sin(3 * a + clump[1])
        if rng.random() > np.clip((1.25 - f) * dense, 0.12, 1.0):
            continue
        pts.append((x, y, 0.0))
        sizes.append(rng.uniform(0.004, 0.011) * (0.7 if stray else 1.0))
    pts = np.array(pts)
    pts[:, 2] = np.array(sizes) * 0.8
    grains("salt", pts, sizes, rng, salt_mat(col=PALE_SALT))
    shadow_floor()
    return render(sc, "salt_ring")


POOL_FRAMES = 6


def fx_pool(samples):
    """The black water the Drowned rise from (EFFECTS.md 5c): a pool with an uneven edge in a ring of damp floor
    (the Warrens' photo, wet and dark), its far half a sheen broken by ripples spreading from the middle, a faint
    cold teal glow far down in it, a few grains of salt on its rim; from the game's camera (already 2:3), 6 frames of
    192 x 128 as the ripples spread (fx.gd plays them as he climbs out)."""
    W, H = 192, 128
    R = 0.36 * W / PX_PER_M
    rng = np.random.default_rng(5)
    n = 181
    xs = np.linspace(-1.42 * R, 1.42 * R, n)
    X, Y = np.meshgrid(xs, xs)
    rho = np.hypot(X, Y)
    th = np.arctan2(Y, X)
    lump = blur_noise((n, n), 7, rng)
    edge = R * (1 + 0.04 * np.sin(3 * th + 1.3) + 0.03 * np.sin(7 * th + 2.6) + 0.025 * lump)
    rr = rho / edge
    inside = np.clip((1 - rr) / 0.04, 0, 1)
    damp = np.clip((1.38 - rr) / 0.36, 0, 1) ** 0.8 * np.clip(0.6 + 0.35 * blur_noise((n, n), 3, rng), 0, 1)
    a_s = rng.uniform(0, TAU, 260)
    ex = 1 + 0.04 * np.sin(3 * a_s + 1.3) + 0.03 * np.sin(7 * a_s + 2.6)
    rs = R * ex * rng.normal(1.04, 0.035, a_s.size)
    s_sizes = rng.uniform(0.004, 0.009, a_s.size)
    s_pts = np.stack([np.cos(a_s) * rs, np.sin(a_s) * rs, s_sizes * 0.8], -1)
    s_rots = [turned(rng) for _ in a_s]
    frames = []
    for k in range(POOL_FRAMES):
        q = k / (POOL_FRAMES - 1)
        sc = scene(W, H, "game", light=False, samples=samples)
        lam = 0.11
        front = R * (0.3 + 0.75 * q)
        env = np.clip((front - rho) / (0.25 * R), 0, 1) * np.exp(-rho / (0.9 * R)) * (1 - 0.5 * q)
        z = 0.0032 * np.sin(TAU * (rho / lam - q * 2.2) + 0.8 * lump) * env * inside
        col = np.zeros((n, n, 4))
        col[..., 0] = np.clip(1 - rr * 1.15, 0, 1) ** 2.6 * (0.7 + 0.3 * lump.clip(-1, 1))   # the glow far down
        col[..., 3] = inside
        wo = grid_mesh("water", xs, xs, z, col)
        m, nt, out = nodes("blackwater")
        vc = nt.nodes.new("ShaderNodeVertexColor")
        vc.layer_name = "m"
        sv = nt.nodes.new("ShaderNodeSeparateColor")
        nt.links.new(vc.outputs["Color"], sv.inputs[0])
        bs = principled(nt, (0.012, 0.018, 0.02), 0.04, IOR=1.33)
        em = nt.nodes.new("ShaderNodeEmission")
        em.inputs["Color"].default_value = (*lin((0.3, 0.78, 0.74)), 1)
        nt.links.new(math_node(nt, "MULTIPLY", sv.outputs[0], 0.07), em.inputs["Strength"])
        add = nt.nodes.new("ShaderNodeAddShader")
        nt.links.new(bs.outputs[0], add.inputs[0])
        nt.links.new(em.outputs[0], add.inputs[1])
        tr = nt.nodes.new("ShaderNodeBsdfTransparent")
        mx = nt.nodes.new("ShaderNodeMixShader")
        nt.links.new(vc.outputs["Alpha"], mx.inputs[0])
        nt.links.new(tr.outputs[0], mx.inputs[1])
        nt.links.new(add.outputs[0], mx.inputs[2])
        nt.links.new(mx.outputs[0], out.inputs["Surface"])
        wo.data.materials.append(m)
        dc = np.zeros((n, n, 4))
        dc[..., :3] = 0.55
        dc[..., 3] = damp * (1 - inside) * 0.85
        do = grid_mesh("damp", xs, xs, np.full((n, n), -0.002), dc)
        do.data.materials.append(masked_photo_mat("wet", FLOOR, 1 / 1.05, (0.55, 0.32), rough=0.45))
        grains("rim", s_pts, s_sizes, rng, salt_mat("salt", 0.92), rots=s_rots)
        sky, st, so = nodes("sky")      # the cave's light seen in the water's far half (glossy rays only)
        e = st.nodes.new("ShaderNodeEmission")
        e.inputs["Color"].default_value = (*lin((0.78, 0.82, 0.84)), 1)
        gc = st.nodes.new("ShaderNodeTexCoord")
        gs = st.nodes.new("ShaderNodeSeparateXYZ")
        st.links.new(gc.outputs["Generated"], gs.inputs[0])
        d = math_node(st, "MULTIPLY", math_node(st, "SUBTRACT", 1.0, gs.outputs["Y"]), 4.0 / (1.2 * R), clamp=True)
        sheen = math_node(st, "ADD", math_node(st, "MULTIPLY", math_node(st, "POWER", d, 1.6), 0.9), 0.33)   # the world's grey at its edge
        st.links.new(sheen, e.inputs["Strength"])   # so the near half shows no edge
        st.links.new(e.outputs[0], so.inputs["Surface"])
        bpy.ops.mesh.primitive_plane_add(size=1.0)
        sp = bpy.context.active_object
        sp.scale = (8, 4, 1)
        sp.location = (0, 2.0 / math.tan(ELEV) + 2.0, 2.0)
        sp.rotation_euler = (math.pi, 0, 0)
        sp.data.materials.append(sky)
        sp.visible_camera = sp.visible_diffuse = sp.visible_shadow = False
        frames.append(render(sc, "pool_%d" % k))
    return hstack(frames)


HAND_FRAMES = 6
HAND_FOOT = (32, 58)                 # where the hand leaves the floor in its 64 px frame
HAND_S = 1.7                         # the deep's hands are larger than a man's


def skin_mat():
    """A drowned man's skin, grey-green and mottled, wet: a film of water over it, streaked where it runs down."""
    m, nt, out = nodes("drowned")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 22.0
    nz.inputs["Detail"].default_value = 4.0
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    nt.links.new(math_node(nt, "MULTIPLY", math_node(nt, "SUBTRACT", nz.outputs["Fac"], 0.35, clamp=True), 2.2), mix.inputs[0])
    mix.inputs[6].default_value = (*lin((0.58, 0.63, 0.55)), 1)   # pale, bloodless
    mix.inputs[7].default_value = (*lin((0.36, 0.42, 0.36)), 1)   # grey-green in the folds
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (70, 70, 6)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    st = nt.nodes.new("ShaderNodeTexNoise")
    st.inputs["Scale"].default_value = 1.0
    nt.links.new(mp.outputs[0], st.inputs["Vector"])
    rough = math_node(nt, "ADD", math_node(nt, "MULTIPLY", st.outputs["Fac"], 0.5), -0.1, clamp=True)
    bs = principled(nt, (0.3, 0.35, 0.3), 0.2, Coat_Weight=0.7, Coat_Roughness=0.04, Specular_IOR_Level=0.6)
    nt.links.new(mix.outputs[2], bs.inputs["Base Color"])
    nt.links.new(rough, bs.inputs["Roughness"])
    nt.links.new(bs.outputs[0], out.inputs["Surface"])
    return m


def hand_parts(curl, rng):
    """A gaunt hand and forearm (metres, the wrist at the origin, the palm toward the camera, -y): its tubes as
    (points, radius at the start, at the end), the knuckles as (point, radius)."""
    S = HAND_S
    tubes, knobs = [], []
    tubes.append(([Vector((0, 0.05, -0.5)) * S, Vector((0, 0.01, -0.16)) * S, Vector((0, 0, 0))], 0.026 * S, 0.02 * S))
    tubes.append(([Vector((0, 0, 0)), Vector((0, -0.004, 0.05)) * S, Vector((0, -0.004, 0.085)) * S], 0.026 * S, 0.03 * S))
    for i, (x, sp, ln) in enumerate(((-0.03, -0.34, 1.0), (-0.011, -0.11, 1.12), (0.011, 0.11, 1.08), (0.03, 0.34, 0.9))):
        p = Vector((x * S, -0.004 * S, 0.09 * S))
        d = Vector((math.sin(sp), 0, math.cos(sp)))
        pts = [p.copy()]
        bend = 0.0
        for j, seg in enumerate((0.05, 0.034, 0.027)):
            bend += curl * (0.5, 0.62, 0.5)[j] * math.pi / 2 + rng.uniform(-0.06, 0.06)
            dj = Vector((d.x, -math.sin(bend), d.z * math.cos(bend))).normalized()
            p = p + dj * seg * ln * S
            pts.append(p.copy())
            if j < 2:
                knobs.append((p.copy(), 0.0082 * S))
        tubes.append((pts, 0.0085 * S, 0.0055 * S))
    p = Vector((0.03, -0.008, 0.028)) * S       # the thumb, out to the side and folding across the palm
    pts = [p.copy()]
    for j, seg in enumerate((0.04, 0.03)):
        a = 0.7 - curl * (0.5 + 0.4 * j)
        p = p + Vector((math.cos(a) * 0.8, -0.45 - 0.3 * curl, math.sin(a) * 0.8)).normalized() * seg * S
        pts.append(p.copy())
    tubes.append((pts, 0.0105 * S, 0.0065 * S))
    return tubes, knobs


def fx_hand(samples):
    """Grasping Deep's hands (EFFECTS.md 5d; the card's grey-green and wet): a gaunt drowned hand and forearm rising
    out of the floor (a holdout floor cuts it at the floor), fingers wide as it comes, closing to grab; water
    streaming down the arm and falling in drops; lit by the sun from the game's camera; 6 frames of 64 px, where it
    leaves the floor at HAND_FOOT. Half again a man's hand (HAND_S): these are the deep's."""
    rise = (0.18, 0.48, 0.76, 0.94, 1.0, 1.0)
    curl = (0.38, 0.22, 0.12, 0.2, 0.55, 0.92)
    tilt = -0.32                                   # the arm leans toward the camera as it reaches
    frames = []
    for k in range(HAND_FRAMES):
        rng = random.Random(3)                     # the same hand every frame
        sc = scene(64, 64, "game", light=False, samples=samples)
        sc.camera.data.shift_y = (HAND_FOOT[1] - 32) / 64
        skin, wet = skin_mat(), water_mat("stream", clear=0.45)
        from mathutils import Matrix
        top = 0.12 * HAND_S
        M = Matrix.Translation((0, 0, top - (1 - rise[k]) * (top + 0.2 * HAND_S))) @ Matrix.Rotation(tilt, 4, "X")
        tubes, knobs = hand_parts(curl[k], rng)
        for i, (pts, r0, r1) in enumerate(tubes):
            tube([M @ p for p in pts], r0, skin, r_end=r1, name="h%d" % i, wobble=0.12, seed=i)
        for i, (p, r) in enumerate(knobs):
            ball(M @ p, r, skin, name="k%d" % i)
        for i, x in enumerate((-0.014, 0.016)):    # streams of water running down the arm
            pts = [M @ Vector(((x + 0.006 * math.sin(z * 40 + i)) * HAND_S, -0.03 * HAND_S, z * HAND_S))
                   for z in np.linspace(0.05, -0.5, 14)]
            tube(pts, 0.0022 * HAND_S, wet, r_end=0.0014 * HAND_S, name="w%d" % i)
        drng = random.Random(10 + k)
        for i in range(4):                          # drops falling off it
            p = M @ Vector((drng.uniform(-0.04, 0.04) * HAND_S, -0.04 * HAND_S, drng.uniform(-0.25, 0.08) * HAND_S))
            if p.z > 0.01:
                ball(p, 0.006 * HAND_S, wet, name="d%d" % i)
        holdout_floor()
        frames.append(render(sc, "hand_%d" % k))
    return hstack(frames)


def fx_rot(samples):
    """Marsh Rot: a thin, dull green-grey wisp drifting up off the rotting foe (volume noise stretched upward,
    curling and thinning over 8 frames), lit by the sun from the game's camera; 64 px, its foot at (32, 52)."""
    frames = []
    for k in range(8):
        q = k / 7
        sc = scene(64, 64, "game", light=False, samples=samples)
        sc.camera.data.shift_y = (52 - 32) / 64
        R = 0.22 + 0.14 * q
        bpy.ops.mesh.primitive_cube_add(size=2.0)
        dom = bpy.context.active_object
        dom.scale = (R, R, R * 2.0)
        dom.location = (0, 0, R * 1.6 + 0.12 * q)
        m, nt, out = nodes("rot")
        tc = nt.nodes.new("ShaderNodeTexCoord")
        mp = nt.nodes.new("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = (1.0, 1.0, 0.45)
        mp.inputs["Rotation"].default_value = (0, 0, q * 1.2)
        nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
        nz = nt.nodes.new("ShaderNodeTexNoise")
        nz.noise_dimensions = "4D"
        nz.inputs["Scale"].default_value = 2.6
        nz.inputs["Detail"].default_value = 6.0
        nz.inputs["Roughness"].default_value = 0.62
        nz.inputs["Distortion"].default_value = 0.6
        nz.inputs["W"].default_value = 3.1 + q * 0.8
        nt.links.new(mp.outputs[0], nz.inputs["Vector"])
        ln = nt.nodes.new("ShaderNodeVectorMath")
        ln.operation = "LENGTH"
        nt.links.new(tc.outputs["Object"], ln.inputs[0])
        fall = math_node(nt, "SUBTRACT", 1.0, ln.outputs["Value"])
        dens = math_node(nt, "ADD", math_node(nt, "MULTIPLY", math_node(nt, "SUBTRACT", nz.outputs["Fac"], 0.52), 3.0),
                         math_node(nt, "MULTIPLY", fall, 0.9))
        dens = math_node(nt, "MULTIPLY", math_node(nt, "SUBTRACT", dens, 0.15, clamp=True), 30.0 * (1 - q) ** 1.2 + 4.0)
        vol = nt.nodes.new("ShaderNodeVolumePrincipled")
        vol.inputs["Color"].default_value = (*lin((0.3, 0.42, 0.2)), 1)   # a wet marsh green, dull
        vol.inputs["Anisotropy"].default_value = 0.2
        nt.links.new(dens, vol.inputs["Density"])
        nt.links.new(vol.outputs[0], out.inputs["Volume"])
        dom.data.materials.append(m)
        frames.append(render(sc, "rot_%d" % k))
    return hstack(frames)


def fx_runes_tithe(samples):
    """The Tithe runes (ladders2.py's TITHE: crystals and knots): five 64 px cells, row 0 with its glow, row 1 the
    core (as Fury's), the stroke clean (no grain: salt, not heat)."""
    strokes = rune_strokes("TITHE")
    return flat_glyphs(5, 64, lambda k: strokes[k], 1.9, samples)

# ---------------------------------------------------------------- the new abilities (T126)
SUNDER_W = 176
SUNDER_FOOT = (56, 160)                                  # the hero's foot in the frame (fx.gd SUNDER_FOOT)
SUNDER_PIVOT = (0.05, 1.45)                              # the shoulders: forward, up (metres)
SUNDER_ARC = (math.radians(105), math.radians(-62))      # overhead, a little behind -> into the floor before him
SUNDER_LEN = 1.45                                        # arms and a two-handed blade


def fx_sunder(samples):
    """Sunder: a two-handed blow straight down, heavier than Cleave's sweep: the blade's arc from overhead into the
    floor, smeared by its motion as fx_sweep's is (each frame integrates the swing, older steps fainter), in the plane
    of the swing seen side-on from the game's camera; fx.gd flips it for a blow to the left and squashes it across for
    one up or down the screen. 8 frames of 176 px: falling faster and faster, striking at frame 4, fading. The hero's
    foot at SUNDER_FOOT; the point strikes the floor at (103, 152)."""
    W = SUNDER_W
    a0, a1 = SUNDER_ARC
    plan = [(0.12, 1.0), (0.32, 1.0), (0.55, 1.0), (0.78, 1.0), (1.0, 1.0), (1.0, 0.72), (1.0, 0.42), (1.0, 0.18)]
    frames = []
    for k, (t, fd) in enumerate(plan):
        sc = scene(W, W, "game", light=True, samples=samples, denoise=False)
        sc.camera.data.shift_x = (W / 2 - SUNDER_FOOT[0]) / W
        sc.camera.data.shift_y = (SUNDER_FOOT[1] - W / 2) / W
        m = sheen_mat("sunder_sheen", 1.1)
        me = blade_mesh(0.42, SUNDER_LEN, 0.17)
        me.materials.append(m)
        head = a0 + (a1 - a0) * t ** 1.5
        trail = min(a0 - head, 1.7) + 0.06
        n = 120
        for i in range(n):
            q = i / (n - 1)
            ob = link(bpy.data.objects.new("b%d" % i, me))
            ob.location = (SUNDER_PIVOT[0], 0.0, SUNDER_PIVOT[1])
            ob.rotation_euler = (math.pi / 2, -(head + q * trail), 0)
            w = ((1 - q) ** 3.4 + 1.4 * max(0.0, 1 - q / 0.08)) * fd   # a hot core at the blade, the tail falling away
            ob.color = (w, w, w, 1)
        frames.append(as_light(render(sc, "sunder_%d" % k)))
    return hstack(frames)


def fx_cleft(samples):
    """Sunder's floor breaking under the blow, deeper than fx_cracks: the Warrens' floor photo sunk in a crater at the
    blow, split by wide cracks running out from it, their lips heaved up in tilted plates, broken slabs and grit
    thrown round it, from the game's camera (192 x 128, the blow in the middle). Frames 0-3 the stone as the breaking
    runs out (sun-lit, alpha); frame 4 the cracks alone as light (the power move: burning from inside)."""
    W, H = 192, 128
    rng = np.random.default_rng(23)
    xs = np.linspace(-1.55, 1.55, 260)
    X, Y = np.meshgrid(xs, xs)
    d = crack_field(X, Y, rng, arms=6, reach=1.3)
    r = np.hypot(X, Y)
    width = 0.044 * np.clip(1.5 - r, 0.45, 1.5)
    inside = np.clip(1 - d / width, 0, 1)
    lip = np.exp(-((d - width * 1.5) / width) ** 2)
    plates = np.sin(X * 7.1 + 0.6) * np.sin(Y * 6.3 - 1.1) + 0.5 * np.sin(X * 13.7 - Y * 11.3)
    crater = np.clip(1 - r / 0.42, 0, 1)
    z = (-inside * 0.09 + lip * 0.014 * (1 + 0.8 * plates) - 0.05 * crater ** 1.5
         + 0.012 * np.exp(-((r - 0.46) / 0.08) ** 2))
    near = np.clip(1 - d / (width * 5.0), 0, 1)
    base = np.clip(near * 1.3 + np.clip(1 - r / 0.62, 0, 1) * 0.85, 0, 1) * np.clip((1.45 - r) / 0.35, 0, 1)
    shade = 1 - 0.92 * inside - 0.42 * crater - 0.25 * np.clip(1 - d / (width * 3.0), 0, 1)   # soot-dark breaks
    prng = random.Random(9)
    pieces = []          # (x, y, size, flat, tilt): slabs lifted round the crater, grit along the cracks
    for i in range(16):
        a, rr = prng.uniform(0, TAU), prng.uniform(0.28, 0.85)
        pieces.append((math.cos(a) * rr, math.sin(a) * rr, prng.uniform(0.045, 0.095), 0.45, prng.uniform(0.25, 0.7)))
    for i in range(60):
        a, rr = prng.uniform(0, TAU), prng.uniform(0.1, 1.25)
        pieces.append((math.cos(a) * rr, math.sin(a) * rr, prng.uniform(0.012, 0.032), 1.0, prng.uniform(0, 3)))
    out = []
    for k, R in enumerate((0.5, 0.85, 1.15, 1.7, None)):
        lit = R is None
        sc = scene(W, H, "game", light=lit, samples=samples)
        if not lit:
            col = np.ones(X.shape + (4,))
            col[..., :3] = shade[..., None]
            col[..., 3] = base * np.clip((R - r) / 0.18, 0, 1)
            ob = grid_mesh("cleft", xs, xs, z, col)
            ob.data.materials.append(masked_photo_mat("floor", FLOOR, 1 / 2.1, (0.9, 1.0)))
            chipm = stone_mat("grit", FLOOR, (0.8, 0.85))
            for i, (x, y, sz, fl, tilt) in enumerate(pieces):
                if math.hypot(x, y) > R * 0.95:
                    continue
                cr = random.Random(1000 + i)      # each piece its own shape, the same in every frame
                c = link(bpy.data.objects.new("g", chip_mesh(cr, sz)))
                c.location = (x, y, sz * 0.25)
                c.scale = (1, 1, fl)
                c.rotation_euler = (tilt, cr.uniform(-0.4, 0.4), cr.uniform(0, TAU))
                c.data.materials.append(chipm)
            out.append(render(sc, "cleft_%d" % k))
        else:
            glow = np.dstack([np.ones(X.shape + (3,)),
                              (np.maximum(inside ** 0.7, crater * 0.4) * np.clip(1.3 - r / 1.2, 0, 1))[..., None]])
            ob = grid_mesh("cleft", xs, xs, z + 0.002, glow)
            m, nt, o = nodes("cleftglow")
            vc = nt.nodes.new("ShaderNodeVertexColor")
            vc.layer_name = "m"
            em = nt.nodes.new("ShaderNodeEmission")
            nt.links.new(math_node(nt, "MULTIPLY", vc.outputs["Alpha"], 1.6), em.inputs["Strength"])
            nt.links.new(em.outputs[0], o.inputs["Surface"])
            ob.data.materials.append(m)
            out.append(as_light(render(sc, "cleft_glow")))
    return hstack(out)


def flakes(name, pts, sizes, rng, mat):
    """Flakes of ash in one mesh: thin uneven plates, each turned its own way."""
    verts, faces = [], []
    for p, s in zip(pts, sizes):
        v = (CUBE_V * np.array([rng.uniform(0.7, 1.3), rng.uniform(0.5, 1.0), 0.12]) * s) @ turned(rng).T + np.asarray(p)
        b = len(verts)
        verts.extend(v.tolist())
        faces.extend([tuple(b + j for j in f) for f in CUBE_F])
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.materials.append(mat)
    return link(bpy.data.objects.new(name, me))


ASH_COL = (0.72, 0.69, 0.65)


def fx_ash_burst(samples):
    """Cinder Step: the hero breaking into ash (fx.gd plays it backward where he gathers out of it): a column of pale
    ash a man's height billowing out, sinking and thinning, flakes of ash flung out and drifting down; volume noise
    and flakes lit by the sun from the game's camera, 8 frames of 128 x 128, the foot at (64, 104)."""
    rng = np.random.default_rng(31)
    nf = 460
    a = rng.uniform(0, TAU, nf)
    rr = rng.uniform(0.0, 0.22, nf)
    p0 = np.stack([np.cos(a) * rr, np.sin(a) * rr, rng.uniform(0.15, 1.75, nf)], -1)
    v = np.stack([np.cos(a), np.sin(a), np.zeros(nf)], -1) * rng.uniform(0.4, 1.4, nf)[:, None]
    v[:, 2] = rng.uniform(-0.1, 0.8, nf)
    fsz = rng.uniform(0.016, 0.034, nf)
    keep = rng.random(nf)
    frames = []
    for k in range(8):
        q = k / 7
        sc = scene(128, 128, "game", light=False, samples=samples)
        sc.camera.data.shift_y = (104 - 64) / 128
        R, Hh = 0.3 + 0.48 * q ** 0.7, 0.95 + 0.15 * q
        bpy.ops.mesh.primitive_cube_add(size=2.0)
        dom = bpy.context.active_object
        dom.scale = (R, R, Hh)
        dom.location = (0, 0, Hh - 0.05 - 0.3 * q)
        m, nt, out = nodes("ash")
        tc = nt.nodes.new("ShaderNodeTexCoord")
        nz = nt.nodes.new("ShaderNodeTexNoise")
        nz.noise_dimensions = "4D"
        nz.inputs["Scale"].default_value = 2.6
        nz.inputs["Detail"].default_value = 5.0
        nz.inputs["Roughness"].default_value = 0.62
        nz.inputs["W"].default_value = 3.1 + q * 0.9
        nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
        ln = nt.nodes.new("ShaderNodeVectorMath")
        ln.operation = "LENGTH"
        nt.links.new(tc.outputs["Object"], ln.inputs[0])
        fall = math_node(nt, "SUBTRACT", 1.0, ln.outputs["Value"])
        dens = math_node(nt, "ADD", math_node(nt, "MULTIPLY", math_node(nt, "SUBTRACT", nz.outputs["Fac"], 0.5), 2.4),
                         math_node(nt, "MULTIPLY", fall, 1.2))
        dens = math_node(nt, "MULTIPLY", math_node(nt, "SUBTRACT", dens, 0.2, clamp=True), 42.0 * (1 - q) ** 1.4 + 2.0)
        vol = nt.nodes.new("ShaderNodeVolumePrincipled")
        vol.inputs["Color"].default_value = (*lin(ASH_COL), 1)
        vol.inputs["Anisotropy"].default_value = 0.2
        nt.links.new(dens, vol.inputs["Density"])
        nt.links.new(vol.outputs[0], out.inputs["Volume"])
        dom.data.materials.append(m)
        T = q * 0.75
        p = p0 + v * T
        p[:, 2] = np.maximum(p[:, 2] - 0.9 * T * T, 0.004)
        on = keep > q * 0.55
        fm, fnt, fout = nodes("flake")
        fnt.links.new(principled(fnt, (0.66, 0.63, 0.59), 1.0).outputs[0], fout.inputs["Surface"])
        flakes("flakes", p[on], fsz[on], rng, fm)
        frames.append(render(sc, "ash_burst_%d" % k))
    return hstack(frames)


EMBER_W, EMBER_H = 192, 144
EMBER_MID = (96, 90)                     # the patch's middle on the floor (fx.gd EMBER_MID)


def fx_embers(samples):
    """A floor of fire (Burning Ground's, and the patch Cinder Step leaves smouldering): low tongues of flame licking
    over a bed of embers about a tile and a half across, from the game's camera, 6 frames of 192 x 144 that loop (the
    noise travels one closed circle), the patch's middle at EMBER_MID; T118's flame shader (fire_mat), light."""
    frames = []
    half = 1.15
    for k in range(6):
        ang = k / 6 * TAU

        def field(nt, M, p, x, y, z, ang=ang):
            h = M("MULTIPLY", M("ADD", z, 1.0), 0.5)                    # 0 at the floor, 1 at the domain's top
            r = radial(M, x, y)
            n1 = fnoise(nt, p, 2.4, 3.0 + 0.45 * math.sin(ang), (0.32 * math.cos(ang), 0.32 * math.sin(ang), 0.0), 0.4, 4.0)
            n2 = fnoise(nt, p, 7.0, 9.0 + 0.45 * math.cos(ang), (0.22 * math.sin(ang), 0.22 * math.cos(ang), 0.0), 1.0, 5.0, 0.6)
            n3 = fnoise(nt, p, 1.3, 21.0, (0, 0, 0), 1.0, 2.0)          # where the bed burns thick or thin (still)
            edge = M("MULTIPLY", M("ADD", M("SUBTRACT", 0.92, r), M("MULTIPLY", M("SUBTRACT", n3, 0.5), 0.5)), 3.0, clamp=True)
            tongue = M("SUBTRACT", M("MULTIPLY", n1, 2.5), M("ADD", 0.9, M("MULTIPLY", h, 1.9)))
            tongue = M("ADD", tongue, M("MULTIPLY", M("SUBTRACT", n2, 0.5), 0.6))
            bed = M("MULTIPLY", M("SUBTRACT", 1.0, M("MULTIPLY", h, 14.0), clamp=True),
                    M("MULTIPLY", M("SUBTRACT", n2, 0.42), 2.6, clamp=True))
            heat = M("ADD", M("MINIMUM", M("MAXIMUM", tongue, 0.0), 0.6), M("MULTIPLY", bed, 0.5))
            return M("MULTIPLY", heat, edge)
        sc = scene(EMBER_W, EMBER_H, "game", light=True, samples=samples, denoise=False)
        sc.camera.data.shift_x = (EMBER_W / 2 - EMBER_MID[0]) / EMBER_W
        sc.camera.data.shift_y = (EMBER_MID[1] - EMBER_H / 2) / EMBER_W
        fire_domain(fire_mat("embers", field, 7.0), (half, half, 0.4), (0, 0, 0.4))
        frames.append(render(sc, "embers_%d" % k))
    return as_fire(frames, 0.999)


GLYPH_PX = 96


def fx_salt_glyph(samples):
    """Bitter Mark: a Tithe glyph (ladders2.py's TITHE, its first, as T122's sketch) written in grains of salt that
    stand over the foe facing the viewer: row 0 the salt (sun-lit, alpha, the level camera), row 1 its strokes as a
    faint cold light that fx.gd adds under the salt, so it reads in the dark; 96 px."""
    C = GLYPH_PX
    ops = rune_strokes("TITHE")[0]

    def to_world(u, v):
        return px_to_world(u * C, v * C, C, C, "front", 0.0)
    sc = scene(C, C, "front", light=False, samples=samples)
    rng = np.random.default_rng(41)
    pts, sizes = [], []
    for op in ops:
        P = [to_world(u, v) for u, v in op[1]]
        for a, b in zip(P, P[1:]):
            for i in range(max(2, int((b - a).length * 1100))):
                c = a.lerp(b, rng.random())
                o = rng.normal(0, (0.02, 0.01, 0.02))
                pts.append((c.x + o[0], c.y + o[1], c.z + o[2]))
                sizes.append(rng.uniform(0.009, 0.02))
    for i in range(len(pts) // 25):     # a few grains falling from it
        c = pts[rng.integers(len(pts))]
        pts.append((c[0] + rng.normal(0, 0.02), c[1], c[2] - rng.uniform(0.03, 0.25)))
        sizes.append(rng.uniform(0.005, 0.01))
    grains("salt", pts, sizes, rng, salt_mat(col=PALE_SALT))
    rows = [render(sc, "glyph_salt")]
    sc = scene(C, C, "front", light=True, samples=samples, denoise=False)
    mats = [(glow_mat("stroke", 0.9, soft=0.7), 1.0), (glow_mat("halo", 0.25, soft=2.0, see_through=True), 4.5)]
    build_strokes(ops, to_world, 2.0, mats, C)
    rows.append(as_light(render(sc, "glyph_glow")))
    return np.concatenate(rows, 0)


def fx_crust(samples):
    """Bitter Mark's salt crust creeping over the foe: grains of salt and small crystals in clumps, the gaps between
    them open, facing the viewer, lit by the sun (128 px, alpha); fx.gd maps it over the foe's own frame as Iron
    Skin's stone is, rising from the feet while the mark lasts."""
    C = 128
    sc = scene(C, C, "front", light=False, samples=samples)
    rng = np.random.default_rng(43)
    half = C / 2 / PX_PER_M
    blobs = rng.uniform(-half, half, (26, 2))
    bw = rng.uniform(0.08, 0.22, 26)

    def dense(x, z):
        return 0.45 + sum(math.exp(-((x - bx) ** 2 + (z - bz) ** 2) / (w * w)) for (bx, bz), w in zip(blobs, bw))
    pts, sizes = [], []
    while len(pts) < 9000:
        x, z = rng.uniform(-half * 1.05, half * 1.05, 2)
        if rng.random() < min(1.0, dense(x, z)):
            pts.append((x, rng.normal(0, 0.006), z))
            sizes.append(rng.uniform(0.007, 0.016))
    salt = salt_mat(col=PALE_SALT)
    grains("crust", pts, sizes, rng, salt)
    for (bx, bz), w in zip(blobs, bw):     # small crystals where the crust is thick
        for i in range(rng.integers(1, 4)):
            c = link(bpy.data.objects.new("x", crystal_mesh("x", rng.uniform(0.035, 0.075), rng.uniform(0.008, 0.016))))
            c.location = (bx + rng.normal(0, w * 0.4), -0.01, bz + rng.normal(0, w * 0.4))
            c.rotation_euler = tuple(rng.uniform(0, TAU, 3))
            c.data.materials.append(salt)
    return render(sc, "crust")


# ---------------------------------------------------------------- T127: the statuses (SKILLS.md section 6)
COAT = 128                               # fx_coats' cells: mapped over a foe's own frame, his feet at the bottom edge


def vnoise(n, cells, rng, aspect=(1, 1)):
    """Smooth value noise over n x n, about `cells` blobs across (aspect stretches it: (1, 4) runs down)."""
    cx, cy = max(2, int(cells * aspect[0])), max(2, int(cells * aspect[1]))
    g = rng.uniform(0, 1, (cy + 1, cx + 1)).astype(np.float32)
    return np.asarray(Image.fromarray(g, "F").resize((n, n), Image.BICUBIC))


def fbm(n, rng, cells=4, octaves=4, aspect=(1, 1)):
    f = sum(vnoise(n, cells * 2 ** o, rng, aspect) * 0.5 ** o for o in range(octaves))
    f = (f - f.min()) / max(1e-6, f.max() - f.min())
    return f


def sstep(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1)
    return t * t * (3 - 2 * t)


def vc_mat(name, rough, coat=0.0, sss=0.0, emit=None):
    """A Principled lit by the sun: base colour and alpha from the vertex colour (`m`); emit (r, g, b, strength)."""
    m, nt, out = nodes(name)
    vc = nt.nodes.new("ShaderNodeVertexColor")
    vc.layer_name = "m"
    bs = principled(nt, (1, 1, 1), rough, Coat_Weight=coat, Subsurface_Weight=sss, Subsurface_Scale=0.003)
    nt.links.new(vc.outputs["Color"], bs.inputs["Base Color"])
    nt.links.new(vc.outputs["Alpha"], bs.inputs["Alpha"])
    nt.links.new(bs.outputs[0], out.inputs["Surface"])
    return m


def glow_vc_mat(name, strength):
    """Emission on black from the vertex colour: its rgb the light, its alpha how much."""
    m, nt, out = nodes(name)
    vc = nt.nodes.new("ShaderNodeVertexColor")
    vc.layer_name = "m"
    em = nt.nodes.new("ShaderNodeEmission")
    nt.links.new(vc.outputs["Color"], em.inputs["Color"])
    nt.links.new(math_node(nt, "MULTIPLY", vc.outputs["Alpha"], strength), em.inputs["Strength"])
    nt.links.new(em.outputs[0], out.inputs["Surface"])
    return m


def plates(X, Z, rng, count, half):
    """Voronoi plates: (cell index, distance to the seam, seeds)."""
    seeds = rng.uniform(-1, 1, (count, 2)) * half
    dist = np.stack([np.hypot(X - sx, Z - sz) for sx, sz in seeds], -1)
    order = np.argsort(dist, -1)
    d = np.take_along_axis(dist, order[..., :2], -1)
    return order[..., 0], d[..., 1] - d[..., 0], seeds


def needles(name, segs, mat):
    """Thin square rods (frost's needles) in one mesh: segs [(p0, p1, r)]."""
    verts, faces = [], []
    for p0, p1, r in segs:
        p0, p1 = np.asarray(p0, float), np.asarray(p1, float)
        d = p1 - p0
        d /= max(1e-9, np.linalg.norm(d))
        a = np.cross(d, (0, 1, 0))
        a /= max(1e-9, np.linalg.norm(a))
        b = np.cross(d, a)
        b0 = len(verts)
        for p, k in ((p0, 1.0), (p1, 0.35)):          # tapering to the tip
            for sa, sb in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                verts.append((p + (a * sa + b * sb) * r * k).tolist())
        faces += [(b0, b0 + 1, b0 + 2, b0 + 3), (b0 + 4, b0 + 7, b0 + 6, b0 + 5)]
        faces += [(b0 + i, b0 + 4 + i, b0 + 4 + (i + 1) % 4, b0 + (i + 1) % 4) for i in range(4)]
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.materials.append(mat)
    return link(bpy.data.objects.new(name, me))


def coat_cell(kind, samples):
    """One status over the body, level (front camera), 128 px: (solid lit by the sun, its light on black)."""
    n = COAT + 1
    half = COAT / 2 / PX_PER_M
    xs = np.linspace(-half, half, n)
    X, Z = np.meshgrid(xs, xs[::-1])                 # row 0 the top of the frame
    rng = np.random.default_rng({"poison": 11, "scorch": 12, "rime": 13, "ice": 14}[kind])
    up_ = (Z - Z.min()) / (Z.max() - Z.min())        # 0 at the feet, 1 at the top
    col = np.zeros((n, n, 4))
    glow = np.zeros((n, n, 4))
    depth = np.zeros((n, n))
    extra = []
    if kind == "poison":       # a wet film of yellow-green ooze, pooled low, running down in rivulets, bubbles in it
        f = fbm(n, rng, 3)
        runs = fbm(n, rng, 5, 3, (1, 0.25))
        f = fbm(n, rng, 7)
        cover = np.clip(sstep(0.45, 0.58, f + 0.15 * (1 - up_)) + sstep(0.62, 0.72, runs) * 0.8, 0, 1)
        tone = fbm(n, rng, 6)
        base = np.array((0.045, 0.06, 0.008)) * (0.6 + 0.5 * tone[..., None]) + np.array((0.015, 0.008, 0.0)) * (1 - up_[..., None])
        # (linear: Blender's sun lifts it; a dark wet olive whose gloss, not its colour, reads)
        col[..., :3] = base
        col[..., 3] = cover * 0.45
        depth = cover * 0.004 + sstep(0.7, 0.9, fbm(n, rng, 14, 2)) * cover * 0.006
        glow[..., :3] = (0.8, 0.95, 0.45)
        glow[..., 3] = cover * sstep(0.72, 0.92, fbm(n, rng, 16, 2)) * 0.7   # the wet film's glints
        for _ in range(26):                          # bubbles standing on the film
            i, j = rng.integers(6, n - 6, 2)
            if cover[i, j] > 0.6:
                extra.append((Vector((X[i, j], -0.003, Z[i, j])), rng.uniform(0.006, 0.014)))
        mat = lambda: vc_mat("ooze", 0.12, coat=0.7, sss=0.2)
    elif kind == "scorch":     # charred patches, blistered and cracked, ash in their hollows; embers in the cracks
        f = fbm(n, rng, 3)
        cover = sstep(0.4, 0.52, f)
        cell, edge, _ = plates(X, Z, rng, 22, half)
        crack = np.clip(1 - edge / 0.016, 0, 1) * sstep(0.45, 0.6, f)
        ash = sstep(0.62, 0.8, fbm(n, rng, 9))
        rim = cover * (1 - sstep(0.45, 0.6, f))     # the scorched brown round a patch
        c = np.array((0.035, 0.028, 0.022)) * (1 - ash[..., None]) + np.array((0.3, 0.28, 0.26)) * ash[..., None]
        c = c * (1 - rim[..., None]) + np.array((0.26, 0.13, 0.05)) * rim[..., None]
        col[..., :3] = c * (1 - 0.7 * crack[..., None])
        col[..., 3] = cover
        depth = cover * 0.003 + fbm(n, rng, 10, 2) * cover * 0.004 - crack * 0.003
        heat = fbm(n, rng, 4)
        glow[..., :3] = np.array((1.0, 0.42, 0.08)) * (0.8 + 0.2 * heat[..., None])
        glow[..., 3] = np.clip(crack * (0.3 + 0.7 * sstep(0.4, 0.8, heat)), 0, 1)   # embers along the cracks, hottest in some
        mat = lambda: vc_mat("char", 0.85)
    elif kind == "rime":       # frost feathers: needles branching from seeds, densest low and at the sides
        segs = []
        r0 = random.Random(13)
        for _ in range(110):
            x, z = r0.uniform(-half, half), r0.uniform(-half, half * 0.7)
            ang = r0.uniform(0, TAU)
            ln = r0.uniform(5, 13) / PX_PER_M
            d = np.array((math.cos(ang), 0.0, math.sin(ang)))
            p0 = np.array((x, -0.004, z))
            segs.append((p0, p0 + d * ln, 0.007))
            for t in np.linspace(0.15, 0.85, 4):     # the side needles, both ways, shorter toward the tip
                for s in (-1, 1):
                    a2 = ang + s * math.radians(55)
                    d2 = np.array((math.cos(a2), 0.0, math.sin(a2)))
                    q = p0 + d * ln * t
                    segs.append((q, q + d2 * ln * 0.4 * (1 - t * 0.7), 0.005))
        pts, sizes = [], []
        for _ in range(1600):                       # fine hoar between them
            x, z = rng.uniform(-half, half, 2)
            if rng.random() < 0.25 + 0.6 * (1 - (z + half) / (2 * half)):
                pts.append((x, -0.003, z))
                sizes.append(rng.uniform(0.003, 0.007))

        def rime():
            frost = salt_mat("frost")
            frost.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*lin((0.74, 0.84, 0.94)), 1)
            needles("rime", segs, frost)
            grains("hoar", pts, sizes, np.random.default_rng(5), frost)
        glow[..., :3] = (0.75, 0.9, 1.0)
        glow[..., 3] = sstep(0.82, 0.95, fbm(n, rng, 20, 2)) * 0.5
        mat = None
    else:                      # ice: faceted plates (each a flat facet catching the sun its own way), cracks white
        cell, edge, seeds = plates(X, Z, rng, 11, half)
        tx, tz = rng.uniform(-0.35, 0.35, (2, 11))
        tilt = tx[cell] * (X - seeds[cell, 0]) + tz[cell] * (Z - seeds[cell, 1])
        crack = np.clip(1 - edge / 0.006, 0, 1)
        fine = fbm(n, rng, 8)
        shade = rng.uniform(0.82, 1.1, 11)[cell]
        c = np.array((0.72, 0.85, 0.95)) * shade[..., None] * (0.9 + 0.2 * fine[..., None])
        c = c * (1 - crack[..., None]) + np.array((0.92, 0.96, 1.0)) * crack[..., None]
        col[..., :3] = c
        col[..., 3] = np.clip(0.96 - 0.5 * sstep(0.75, 0.95, fbm(n, rng, 5)) * (1 - up_), 0, 1)
        depth = 0.012 + tilt * 0.12 - crack * 0.003
        glow[..., :3] = (0.82, 0.94, 1.0)
        glow[..., 3] = np.clip(crack * 0.9 + sstep(0.85, 1.0, fine) * 0.3, 0, 1)
        mat = lambda: vc_mat("ice", 0.22, coat=0.5, sss=0.25)
    out = []
    for mode in ("solid", "light"):
        sc = scene(COAT, COAT, "front", light=mode == "light", samples=samples)
        if mode == "solid":
            if kind == "rime":
                rime()
            else:
                m_ = mat()
                ob = grid_mesh("coat", xs, xs[::-1], depth, col)
                ob.rotation_euler = (math.pi / 2, 0, 0)
                ob.data.materials.append(m_)
                for at, r in extra:
                    ball(at, r, m_)
            a = render(sc, "coat_%s" % kind)
        else:
            ob = grid_mesh("coat_glow", xs, xs[::-1], depth, glow)
            ob.rotation_euler = (math.pi / 2, 0, 0)
            ob.data.materials.append(glow_vc_mat("coat_glow", 1.4))
            a = as_light(render(sc, "coat_%s_light" % kind))
        out.append(a)
    return out


def fx_coats(samples):
    """The statuses over a foe's body, 4 cells of 128 px (fx.gd maps a cell over his own frame, his feet at its
    bottom edge): poison's wet sheen, scorch's char, chill's rime, the frozen shell's ice (ICE_CODE); row 0 the
    solid (lit by the sun, alpha), row 1 its light (alpha = brightness: the ooze's sickly glow, embers in the char,
    glints of frost, the ice's cracks)."""
    cells = [coat_cell(k, samples) for k in ("poison", "scorch", "rime", "ice")]
    return np.concatenate([hstack([c[0] for c in cells]), hstack([c[1] for c in cells])], 0)


def drop_frames(mat_fn, seed, samples):
    """Four drops at 4x, brought down to 16 x 24: hanging (a bead on its neck), drawn long, falling round, a droplet."""
    import bmesh
    frames = []
    for k, (stretch, neck, size) in enumerate(((1.2, 0.5, 1.0), (2.4, 0.0, 0.8), (1.35, 0.0, 0.85), (1.15, 0.0, 0.5))):
        sc = scene(64, 96, "front", light=False, samples=samples)
        me = bpy.data.meshes.new("drop")
        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=16, radius=1.0)
        for v in bm.verts:
            if v.co.z > 0:
                z = v.co.z
                v.co.x *= (1 - z) ** 0.9 * (1 - neck * z)
                v.co.y *= (1 - z) ** 0.9 * (1 - neck * z)
                v.co.z = z * stretch
        bm.to_mesh(me)
        bm.free()
        for p in me.polygons:
            p.use_smooth = True
        ob = link(bpy.data.objects.new("drop", me))
        ob.scale = (across(20 * size),) * 3
        ob.location = (0, 0, -across(14))
        me.materials.append(mat_fn())
        frames.append(shrink(render(sc, "drop_%d_%d" % (seed, k)), (16, 24)))
    return hstack(frames)


def fx_venom(samples):
    """Poison's drips (Toadstone): thick yellow-green ooze, glossy, 4 frames of 16 x 24."""
    def mat():
        m, nt, out = nodes("venom")
        bs = principled(nt, (0.5, 0.6, 0.1), 0.1, Coat_Weight=0.8, Subsurface_Weight=0.35, Subsurface_Scale=0.004)
        nt.links.new(bs.outputs[0], out.inputs["Surface"])
        return m
    return drop_frames(mat, 1, samples)


def fx_blood(samples):
    """Bleed's drops (Deep Cut): dark blood, a wet sheen, 4 frames of 16 x 24."""
    def mat():
        m, nt, out = nodes("blood")
        bs = principled(nt, (0.3, 0.02, 0.02), 0.12, Coat_Weight=0.6, Subsurface_Weight=0.2, Subsurface_Scale=0.002)
        nt.links.new(bs.outputs[0], out.inputs["Surface"])
        return m
    return drop_frames(mat, 2, samples)


def fx_mote(samples):
    """Leech's motes (Bloodstone, Den Mother's Fang): a bead of blood-light drawn to the hero, smeared by its
    flight, its head at the bottom (fx.gd turns it along its flight); 4 frames of 32 px, light on black: a muted core in
    a soft falloff, its trail fading behind it."""
    frames = []
    for k, (tail, r) in enumerate(((13, 2.4), (16, 2.0), (10, 2.8), (14, 2.2))):
        sc = scene(32, 32, "front", light=True, samples=samples, denoise=False)
        sc.render.use_motion_blur = True
        sc.render.motion_blur_shutter = 1.0
        for host in (sc.render, sc.cycles):
            if hasattr(host, "motion_blur_position"):
                host.motion_blur_position = "END"
        b = ball(Vector((0, 0, 0)), across(r), glow_mat("blood_light", 1.8, col=(0.95, 0.32, 0.24), soft=0.9))
        h = ball(Vector((0, 0, 0)), across(r * 3.2), glow_mat("blood_halo", 0.3, col=(0.7, 0.12, 0.08), soft=3.0, see_through=True))
        for o in (b, h):
            for f, z in ((1, across(tail)), (2, across(-7))):
                o.location = (0, 0, z)
                o.keyframe_insert("location", frame=f)
        sc.frame_set(2)
        frames.append(as_light(render(sc, "mote_%d" % k)))
    return hstack(frames)


def fx_arc(samples):
    """Thunder Egg's shock: the arc leaping from foe to foe, jagged and forking, 4 variants of 112 x 192 (glow row,
    core row as fx_bolt; fx.gd stretches it foot to tip, so it lies between any two foes)."""
    def make(rng, k):
        a = Vector((across(rng.uniform(-6, 6)), 0, up(176)))
        return bolt_tree(Vector((0, 0, 0)), a, across(1.6), rng, branches=6, rough=0.22, depth=6, reach=(0.05, 0.13))
    return bolt_rows(112, 192, (56, 184), make, 4, 7, samples)


def hag_sigil(rich):
    """Hagstone's ward (EFFECTS.md 5b): a holed stone hung on its cord, a second pit in it; rich: a ring round it.
    Strokes in the cell's units (0-1), as recorded() gives them."""
    pts = []
    for t in np.linspace(0, TAU, 60):
        r = 0.31 + 0.025 * math.sin(3 * t + 0.6) + 0.018 * math.sin(5 * t + 2.0)
        pts.append((0.5 + r * math.cos(t) * 1.05, 0.56 + r * math.sin(t) * 0.92))
    ops = [("line", pts, 0.055), ("ring", (0.56, 0.5, 0.085), 0.045),   # thick, worn (the art lead, draft 2)
           ("line", [(0.56, 0.415), (0.535, 0.3), (0.5, 0.17), (0.47, 0.08)], 0.03),
           ("line", [(0.56, 0.415), (0.6, 0.3), (0.56, 0.17), (0.47, 0.08)], 0.03),
           ("ellipse", (0.38, 0.68, 0.03), 0.03)]
    if rich:
        ops.append(("ring", (0.5, 0.52, 0.46), 0.035))
    return ops


STATUS = ["coats", "venom", "blood", "mote", "arc", "sigils"]   # T127


# ---------------------------------------------------------------- T157: Salt Charm's power move
# A Catherine wheel of salt (owner, Gate 16b: "Option one with a cathrin wheel effect for the salt that spreads out"):
# as he turns once (fx.gd SPIN_TIME) salt is flung off both hands; each grain flies straight on from where it left him
# and falls, so at any moment the grains lie along two arms that wind once round him and spread wider as the turn goes
# on, bright where they leave his hands, falling as grains further out. At the turn's end a deep-blue burst rolls out
# over the floor to about 4 tiles and dies (EFFECTS.md 5c).
WHEEL_T = 0.5                     # one turn (fx.gd SPIN_TIME)
WHEEL_HUB = (0.42, 1.2)           # his hands: out from his middle, up (metres)
WHEEL_V = (3.3, 2.6, 0.8)         # a grain's throw: out, on along the turn, up (m/s)
WHEEL_A0 = 135.0                  # the leading hand's direction as the spin starts (clockwise from screen-up; fx.gd's case
                                  # faces 090, so his first Cast frame shows 135)
WHEEL_RATE = 1100                 # grains a second off each hand
WHEEL_LIT = 0.36                  # how long a grain's light lasts (s): bright near him, salt further out
GRAV = 9.81
BURST_R = 4.0 * 68 / PX_PER_M     # the burst's reach, 4 tiles (fx.gd TX = 68 px)
GREY = []                         # [True] while the target's grey shape renders are made (no materials: shape and mass)
WHEEL_SALT = (0.7, 0.93, 0.9)     # owner, T157's target: "Make the salt pale turquoise"
WHEEL_W, WHEEL_H, WHEEL_FOOT = 360, 300, (180, 180)   # a frame of fx_salt_wheel, his feet in it (fx.gd WHEEL_FOOT)
BURST_W, BURST_H, BURST_FOOT = 304, 224, (152, 116)   # a frame of fx_salt_burst, his feet in it (fx.gd BURST_FOOT) ...
BURST_K = 0.5                                         # ... stored at half size (fx.gd BURST_STORED): soft light


def grey_mat(name="grey"):
    m, nt, out = nodes(name)
    nt.links.new(principled(nt, (0.6, 0.6, 0.6), 0.8).outputs[0], out.inputs["Surface"])
    return m


def wheel_grains(t, seed=157):
    """Every grain off the wheel by time t of the turn: (places, velocities, sizes, ages), metres and m/s. The same
    seed gives the same grains at every t, so a strip's frames follow each grain."""
    rng = np.random.default_rng(seed)
    n = int(WHEEL_RATE * WHEEL_T)
    P, V, S, A = [], [], [], []
    for arm in range(2):
        te = rng.uniform(0, WHEEL_T, n)
        d = np.radians(WHEEL_A0 + 360 * te / WHEEL_T + 180 * arm + rng.normal(0, 2.5, n))
        u = np.stack([np.sin(d), np.cos(d)], -1)
        tau = np.stack([np.cos(d), -np.sin(d)], -1)          # on round the turn: clockwise seen from above
        vr = WHEEL_V[0] * (1 + rng.normal(0, 0.08, n))     # a trail spreads as it goes, but stays a trail
        vt = WHEEL_V[1] * (1 + rng.normal(0, 0.08, n))
        vz = WHEEL_V[2] + rng.normal(0, 0.3, n)
        size = rng.uniform(across(0.55), across(1.25), n)
        a = t - te
        keep = a >= 0
        land = (vz + np.sqrt(vz ** 2 + 2 * GRAV * WHEEL_HUB[1])) / GRAV
        ae = np.minimum(np.maximum(a, 0), land)
        vh = vr[:, None] * u + vt[:, None] * tau
        xy = WHEEL_HUB[0] * u + ae[:, None] * vh
        z = np.maximum(WHEEL_HUB[1] + vz * ae - GRAV / 2 * ae ** 2, 0) + size * 0.8
        vel = np.concatenate([vh, (vz - GRAV * ae)[:, None]], -1) * (a < land)[:, None]
        P.append(np.concatenate([xy, z[:, None]], -1)[keep])
        V.append(vel[keep])
        S.append(size[keep])
        A.append(a[keep])
    return np.concatenate(P), np.concatenate(V), np.concatenate(S), np.concatenate(A)


def streaks(name, pts, vels, sizes, rng, mat, shutter=1 / 40):
    """Grains of salt drawn out along their flight (as a shutter open about 1/40 s would see them, each a little
    longer or shorter: no even dashes), one mesh: a grain in the air is a streak, one on the floor a cube."""
    verts, faces = [], []
    for p, v, s in zip(pts, vels, sizes):
        v = v * rng.uniform(0.35, 1.5)
        sp = float(np.linalg.norm(v))
        if sp > 1e-3:
            x = v / sp
            y = np.cross(x, rng.normal(0, 1, 3))
            y /= max(np.linalg.norm(y), 1e-6)
            R = np.stack([x, y, np.cross(x, y)], -1)
            half = np.array((s + sp * shutter / 2, s * 0.8, s * 0.8))
            c = np.asarray(p) - v * shutter / 2          # the streak trails behind the grain
        else:
            R, half, c = turned(rng), rng.uniform(0.75, 1.2, 3) * s, np.asarray(p)
        b = len(verts)
        verts.extend(((CUBE_V * half) @ R.T + c).tolist())
        faces.extend([tuple(b + j for j in f) for f in CUBE_F])
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.materials.append(mat)
    return link(bpy.data.objects.new(name, me))


def wheel_spines(t, n=28):
    """The two arms' light: where an unjittered grain thrown at each moment of the last WHEEL_LIT seconds is now, from
    his hand out (age 0 first)."""
    out = []
    for arm in range(2):
        pts = []
        for a in np.linspace(0, min(t, WHEEL_LIT), n):
            d = math.radians(WHEEL_A0 + 360 * (t - a) / WHEEL_T + 180 * arm)
            u, tau = np.array((math.sin(d), math.cos(d))), np.array((math.cos(d), -math.sin(d)))
            xy = WHEEL_HUB[0] * u + a * (WHEEL_V[0] * u + WHEEL_V[1] * tau)
            z = max(WHEEL_HUB[1] + WHEEL_V[2] * a - GRAV / 2 * a * a, 0.02)
            pts.append((Vector((xy[0], xy[1], z)), a))
        out.append(pts)
    return out


def wheel_light(t, w, h, samples, shift=(0.0, 0.0)):
    """The wheel's light at time t: each arm a bright ribbon at his hand thinning and dimming along its trail (in
    pieces, each dimmer), a soft halo round it, and glints on the youngest grains."""
    sc = scene(w, h, "game", light=True, samples=samples, denoise=False)
    sc.camera.data.shift_x, sc.camera.data.shift_y = shift
    for arm, spine in enumerate(wheel_spines(t)):
        cuts = 6
        for c in range(cuts):
            seg = spine[c * (len(spine) - 1) // cuts:(c + 1) * (len(spine) - 1) // cuts + 1]
            if len(seg) < 2:
                continue
            k = seg[0][1] / WHEEL_LIT        # dimmer by its age (the art lead, draft 1: both arms show early in the turn)
            pts = [p for p, _ in seg]
            tube(pts, across(1.1 + 2.2 * k), glow_mat("core%d%d" % (arm, c), 2.4 * (1 - k) ** 1.6, soft=0.8),
                 r_end=across(1.1 + 2.2 * seg[-1][1] / WHEEL_LIT), name="arm")
            tube(pts, across(4 + 7 * k), glow_mat("halo%d%d" % (arm, c), 0.35 * (1 - k) ** 1.4, soft=2.5, see_through=True),
                 name="halo")
    P, V, S, A = wheel_grains(t)
    young = A < WHEEL_LIT * 0.5
    rng = np.random.default_rng(5)
    pick = np.where(young & (rng.random(len(A)) < 0.25))[0]
    for i in pick:
        ball(Vector(P[i]), across(0.9), glow_mat("glint", 1.6 * (1 - A[i] / (WHEEL_LIT * 0.5))), name="glint")
    return render(sc, "wheel_light_%.3f" % t)


def wheel_solid(t, w, h, samples, shift=(0.0, 0.0)):
    """The wheel's salt at time t: every grain thrown so far, lit by the sun, streaked along its flight, with its shadow
    on the floor (a shadow catcher)."""
    sc = scene(w, h, "game", light=False, samples=samples)
    sc.camera.data.shift_x, sc.camera.data.shift_y = shift
    P, V, S, A = wheel_grains(t)
    keep = np.random.default_rng(9).random(len(A)) > np.clip((A - 0.12) * 1.6, 0, 0.45)   # thinning as it spreads
    P, V, S = P[keep], V[keep], S[keep]
    streaks("salt", P, V, S, np.random.default_rng(3), grey_mat() if GREY else salt_mat("salt", 1.0, WHEEL_SALT))
    shadow_floor(12.0)
    return render(sc, "wheel_solid_%.3f" % t)


def burst_stages():
    """(crest radius, crest height, life) of each frame: it rolls out over 5 frames, then dies over 3."""
    out = []
    for k in range(5):
        u = k / 4
        out.append((BURST_R * (0.22 + 0.78 * (1 - (1 - u) ** 2)), 0.55 - 0.15 * u, 1.0))
    for k, lf in enumerate((0.7, 0.42, 0.18)):
        out.append((BURST_R * (1.02 + 0.03 * k), 0.4 * (0.8 - 0.2 * k), lf))
    return out


def burst_light(stage, w, h, samples, scale=1.0, flash=0.0, shift=(0.0, 0.0)):
    """One frame of the burst: a low wave of light rolling out over the floor, its crest a ragged band, tongues of spray
    thrown up and out from it, a sheen on the floor behind it fading toward him; dying, it breaks into clumps. A volume
    (fire_mat's machinery, white: fx.gd's power material colours it by brightness). flash: a soft light at his feet."""
    rc, hc, lf = stage

    def field(nt, M, p, x, y, z):
        r = radial(M, x, y)
        wob = fnoise(nt, p, 0.6, 3.0, (0, 0, 0), 0.0, 2.0)
        rr = M("ADD", M("SUBTRACT", r, M("MULTIPLY", M("SUBTRACT", wob, 0.5), 0.35)), M("MULTIPLY", z, -0.5))   # leans out
        s = M("DIVIDE", M("SUBTRACT", rr, rc), 0.4)                        # 0 the crest, -1 a band's width behind it
        tongues = fnoise(nt, p, 1.8, 7.0, (0, 0, 0), 0.0, 2.0, 0.5)
        hgt = M("MULTIPLY", hc, M("ADD", M("MULTIPLY", M("MULTIPLY", M("SUBTRACT", tongues, 0.38), 1 / 0.3, clamp=True), 1.3), 0.35))
        band = M("MULTIPLY", M("SUBTRACT", 1.0, M("DIVIDE", M("ABSOLUTE", M("ADD", s, 0.2)), 0.5), clamp=True),
                 M("LESS_THAN", s, 0.18))
        n1 = fnoise(nt, p, 4.5, 11.0 + rc, (0, 0, -rc), 0.6, 4.0, 0.6)
        f = M("ADD", M("SUBTRACT", 1.0, M("DIVIDE", z, M("MAXIMUM", hgt, 0.02))), M("MULTIPLY", M("SUBTRACT", n1, 0.5), 1.1))
        crest = M("MULTIPLY", M("MINIMUM", M("MAXIMUM", f, 0.0), 1.0), M("POWER", band, 0.7))
        sheen = M("MULTIPLY", M("MULTIPLY", M("POWER", M("DIVIDE", r, rc), 3.0), M("LESS_THAN", rr, rc)),
                  M("SUBTRACT", 1.0, M("DIVIDE", z, 0.06), clamp=True))
        heat = M("MAXIMUM", crest, M("MULTIPLY", sheen, M("MULTIPLY", M("ADD", n1, 0.2), 0.3)))
        cl = fnoise(nt, p, 1.4, 23.0, (0, 0, 0), 0.0, 2.0, 0.5)               # dying, it breaks into clumps
        heat = M("MULTIPLY", heat, M("MULTIPLY", M("SUBTRACT", cl, (1 - lf) * 0.75), 1 / 0.2, clamp=True))
        return M("MULTIPLY", M("MULTIPLY", heat, lf), M("MULTIPLY", z, 60.0, clamp=True))
    sc = scene(w, h, "game", light=True, samples=samples, denoise=False)
    sc.camera.data.ortho_scale = max(w, h) / (PX_PER_M * scale)
    sc.camera.data.shift_x, sc.camera.data.shift_y = shift
    m = fire_mat("burst", field, 1.4)
    ramp = next(nd for nd in m.node_tree.nodes if nd.type == "VALTORGB")   # white: brightness only
    for e in ramp.color_ramp.elements:
        e.color = (e.position, e.position, e.position, 1)
    fire_domain(m, (BURST_R * 1.15, BURST_R * 1.15, 1.0), (0, 0, 0), metres=True)
    if flash:
        fl = ball(Vector((0, 0, 0.1)), 0.8, glow_mat("flash", flash, soft=3.5, see_through=True), name="flash")
        fl.scale = (1.0, 1.0, 0.25)     # a flash on the floor at his feet, not a ball of light
        for pg in fl.data.polygons:
            pg.use_smooth = True
    return render(sc, "burst_%.2f" % rc)


def t157_target(out_dir, samples=8):
    """T157's target panel's grey shape renders (PLAN "Art cards"): the wheel at a quarter turn and at the full turn
    (its light and its salt), the burst 0.15 s after the turn (its third frame) with the flash at his feet; each at real
    size, the hero's feet in the middle of the image. tools/mockups/t157_target.png is made from them."""
    GREY.append(True)
    os.makedirs(out_dir, exist_ok=True)
    W = 480
    for t in (0.125, 0.5):
        Image.fromarray((np.clip(as_light(wheel_light(t, W, W, samples)), 0, 1) * 255).astype(np.uint8)).save(
            os.path.join(out_dir, "wheel_light_%.3f.png" % t))
        Image.fromarray((np.clip(wheel_solid(t, W, W, samples), 0, 1) * 255).astype(np.uint8)).save(
            os.path.join(out_dir, "wheel_solid_%.3f.png" % t))
    Image.fromarray((np.clip(wheel_solid(0.65, W, W, samples), 0, 1) * 255).astype(np.uint8)).save(
        os.path.join(out_dir, "wheel_solid_0.650.png"))   # the salt fallen, under the burst
    b = burst_light(burst_stages()[2], 640, 640, samples, flash=0.6)
    Image.fromarray((np.clip(as_fire([b]), 0, 1) * 255).astype(np.uint8)).save(os.path.join(out_dir, "burst.png"))
    GREY.clear()


def fx_salt_wheel(samples):
    """Salt Charm's power move, the wheel (T157): 8 frames through his one turn (each at the end of its eighth), from
    the game's camera at real size, 360 x 300, his feet at WHEEL_FOOT; a 4 x 4 grid: rows 0-1 the light (the arms'
    glow at his hands, glints; fx.gd adds it in the power colour), rows 2-3 the salt (pale turquoise grains streaked
    along their flight, sun-lit, their shadows on the floor; fx.gd draws it among the actors)."""
    shift = ((WHEEL_FOOT[0] - WHEEL_W / 2) / -max(WHEEL_W, WHEEL_H), (WHEEL_FOOT[1] - WHEEL_H / 2) / max(WHEEL_W, WHEEL_H))
    lit, salt = [], []
    for k in range(8):
        t = (k + 1) / 8 * WHEEL_T
        lit.append(as_light(wheel_light(t, WHEEL_W, WHEEL_H, samples, shift)))
        salt.append(wheel_solid(t, WHEEL_W, WHEEL_H, samples, shift))
    rows = [hstack(fr[i:i + 4]) for fr in (lit, salt) for i in (0, 4)]
    return np.concatenate(rows, 0)


def fx_salt_burst(samples):
    """Salt Charm's power move, the burst (T157): a low wave of light rolling out over the floor to 4 tiles in 5 frames
    and dying in 3 (burst_stages), from the game's camera at half size, 304 x 224, his feet at BURST_FOOT; 4 x 2."""
    shift = (0.0, (BURST_FOOT[1] - BURST_H / 2) / max(BURST_W, BURST_H))
    frames = [burst_light(st, BURST_W, BURST_H, samples * 2, BURST_K, shift=shift) for st in burst_stages()]
    a = as_fire(frames, 0.998)
    return np.concatenate([a[:, :BURST_W * 4], a[:, BURST_W * 4:]], 0)


# ---------------------------------------------------------------- T160: the power trails
# While the power move is ready the hero leaves a trail as he walks (fx.gd tick_trail): the Ashcaller's prints burn, the
# Saltbinder's are brine drying to salt. A boot print is 0.3 m, so 19 px along on the floor: drawn at twice the game's
# scale (fx.gd PRINT_STORED), top-down along +x (the toe), so it stays sharp turned any way.
PRINT_W, PRINT_H = 96, 64         # a print's frame, stored at 2x: 0.74 x 0.5 m of floor
PRINT_K = 2.0                     # ... (fx.gd PRINT_STORED)
SOLE = 0.3                        # the boot's sole, heel to toe (metres)


def sole_field(X, Y):
    """A boot's sole from above, its toe toward +x, middle at 0, the right foot (fx.gd mirrors it for the left): (d,
    press) where d is the distance outside its edge in metres (negative inside) and press how hard it bore on the floor.
    Broad at the ball, a small round heel, the instep pinched on its inner side only: a foot, not a bone."""
    t = X / SOLE + 0.5
    k = np.clip(t, 0, 1)
    at = [0.0, 0.05, 0.13, 0.24, 0.34, 0.48, 0.62, 0.76, 0.88, 0.96, 1.0]
    outer = np.interp(k, at, [0.006, 0.022, 0.029, 0.028, 0.026, 0.034, 0.047, 0.050, 0.039, 0.020, 0.002])
    inner = np.interp(k, at, [0.006, 0.022, 0.029, 0.022, 0.002, 0.002, 0.034, 0.056, 0.054, 0.036, 0.014])
    over = np.maximum(np.abs(t - 0.5) - 0.5, 0) * SOLE
    out = np.maximum(-Y - outer, Y - inner)               # -y is the outer side
    d = np.where(over > 0, np.hypot(np.maximum(out, 0), over), out)
    press = np.interp(k, [0.0, 0.12, 0.24, 0.34, 0.5, 0.64, 0.8, 1.0], [0.9, 1.0, 0.8, 0.2, 0.25, 0.95, 1.0, 0.75])
    return d, press


def print_grid(n=192):
    xs = np.linspace(-PRINT_W / 2, PRINT_W / 2, n) / PX_PER_M / PRINT_K
    ys = np.linspace(-PRINT_H / 2, PRINT_H / 2, n * PRINT_H // PRINT_W) / PX_PER_M / PRINT_K
    return (xs, ys) + tuple(np.meshgrid(xs, ys))


def print_scene(light, samples):
    sc = scene(PRINT_W, PRINT_H, "top", light=light, samples=samples)
    sc.camera.data.ortho_scale /= PRINT_K
    return sc


def print_light(name, xs, ys, glow, samples):
    """A field of light (0-1 a vertex) lying on the floor, as light."""
    sc = print_scene(True, samples)
    col = np.ones(glow.shape + (4,))
    col[..., :3] = np.clip(glow, 0, 1)[..., None]
    ob = grid_mesh(name, xs, ys, np.zeros(glow.shape), col)
    m, nt, out = nodes(name)
    vc = nt.nodes.new("ShaderNodeVertexColor")
    vc.layer_name = "m"
    em = nt.nodes.new("ShaderNodeEmission")
    nt.links.new(vc.outputs["Color"], em.inputs["Color"])
    nt.links.new(em.outputs[0], out.inputs["Surface"])
    ob.data.materials.append(m)
    return render(sc, name)


def cell_edges(X, Y, rng, count, half):
    """Distance (metres) to the nearest edge between irregular plates: the crazing of charcoal."""
    px = rng.uniform(-half, half, count)
    py = rng.uniform(-half * 0.6, half * 0.6, count)
    dd = np.sort(np.stack([np.hypot(X - a, Y - b) for a, b in zip(px, py)]), 0)
    return (dd[1] - dd[0]) / 2


def print_grey(name, xs, ys, z, alpha, samples, tone=0.6):
    """T160's target: a print's shape alone, grey (no materials), sun-lit."""
    sc = print_scene(False, samples)
    col = np.ones(z.shape + (4,))
    col[..., 3] = np.clip(alpha, 0, 1)
    ob = grid_mesh(name, xs, ys, z, col)
    m, nt, out = nodes(name)
    vc = nt.nodes.new("ShaderNodeVertexColor")
    vc.layer_name = "m"
    mx = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(vc.outputs["Alpha"], mx.inputs[0])
    nt.links.new(nt.nodes.new("ShaderNodeBsdfTransparent").outputs[0], mx.inputs[1])
    nt.links.new(principled(nt, (tone,) * 3, 0.8).outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs["Surface"])
    ob.data.materials.append(m)
    return render(sc, name)


def burnt_fields(k):
    """A burnt print's fields, variant k: the grid, the distance past its ragged edge, how hard each part bore on the
    floor, the crazing of its charcoal (0 on a crack, 1 on a plate) and the noise that breaks it."""
    rng = np.random.default_rng(160 + k)
    xs, ys, X, Y = print_grid()
    d, press = sole_field(X, Y)
    lump = blur_noise(X.shape, 7, rng)
    fine = blur_noise(X.shape, 2.2, rng)
    edge = d - 0.003 * lump - 0.002 * fine                  # the scorch eats out unevenly past the sole
    plate = np.clip(cell_edges(X, Y, rng, 46, 0.2) / 0.006, 0, 1)
    return rng, xs, ys, X, Y, edge, press, plate, lump, fine


def fx_print_burnt(samples):
    """The Ashcaller's burning footprints (T160): 3 variants side by side; row 0 the print charred into the floor (the
    Warrens' floor photo burnt black and crazed, a rim of pale ash, soot spreading thin past it, charred crumbs),
    sun-lit; row 1 it burning, as light: hottest under the ball and the heel; row 2 what is left as it chars: a few
    embers in the charcoal's cracks and along its edge, as light."""
    solid, lit, last = [], [], []
    for k in range(3):
        rng, xs, ys, X, Y, edge, press, plate, lump, fine = burnt_fields(k)
        inside = np.clip(-edge / 0.005 + 0.5, 0, 1)
        soot = np.clip(1 - np.maximum(edge, 0) / 0.05, 0, 1) ** 1.6
        rim = np.exp(-((edge - 0.006) / 0.009) ** 2) * np.clip(0.1 + 0.55 * fine + 0.5 * lump, 0, 1)      # ash in drifts, no outline
        if GREY:
            z = -0.012 * inside * press + 0.004 * rim
            solid.append(print_grey("burnt_%d" % k, xs, ys, z, inside * 0.9 + soot * 0.45, samples, 0.2))
        else:
            z = -0.010 * inside * press * (0.6 + 0.4 * plate) + 0.005 * rim * (1 + 0.5 * fine)
            black = 0.02 + 0.05 * plate * np.clip(0.6 + 0.4 * fine, 0, 1)      # a plate's face a little greyer than its cracks
            col = np.ones(X.shape + (4,))
            shade = black * (1 - rim) + 1.3 * rim                             # the ash: the photo burnt pale
            col[..., :3] = shade[..., None] * np.array((1.04, 1.0, 0.96))
            col[..., 3] = np.clip(np.maximum(np.maximum(inside * 0.97, rim * 0.7), soot * 0.72), 0, 1)
            sc = print_scene(False, samples)
            ob = grid_mesh("char", xs, ys, z, col)
            ob.data.materials.append(masked_photo_mat("char", FLOOR, 1 / 1.05, (0.3, 1.0)))
            prng = random.Random(1660 + k)
            crumb = stone_mat("crumb", rock_photo(), (0.1, 0.16))
            on = np.argwhere((edge < 0.012) & (edge > -0.03))
            for i in range(16):      # charred crumbs, most at the edge the boot pushed up
                j = on[prng.randrange(len(on))]
                c = link(bpy.data.objects.new("c", chip_mesh(prng, prng.uniform(0.003, 0.008))))
                c.location = (xs[j[1]], ys[j[0]], 0.003)
                c.rotation_euler = (prng.uniform(0, 3), prng.uniform(0, 3), prng.uniform(0, 3))
                c.data.materials.append(crumb)
            solid.append(render(sc, "burnt_%d" % k))
        heart = np.clip(-edge / 0.032, 0, 1) * press                            # hottest under the ball and the heel
        coal = 0.42 + 0.58 * (1 - plate) + 0.3 * fine.clip(-1, 1) * plate       # the cracks burn, the plates crust over
        glow = inside * (0.08 + 0.2 * press + 0.66 * heart ** 1.7) * np.clip(coal + 0.3 * heart, 0.1, 1.4)
        edge_lit = np.exp(-(edge / 0.004) ** 2) * np.clip(0.6 + 0.6 * fine, 0, 1)                         # the edge creeps
        glow = np.clip(np.maximum(glow, 0.36 * edge_lit), 0, 1)
        lit.append(fire_by_brightness(as_light(print_light("ember_%d" % k, xs, ys, glow, samples)), 0.85, 1.2))
        few = np.clip(blur_noise(X.shape, 5, rng) * 0.9 - 0.25, 0, 1)            # in patches
        crack = np.clip(1 - plate, 0, 1) ** 1.5 * inside
        left = np.clip((crack * 0.95 + 0.5 * edge_lit) * few, 0, 1)
        last.append(fire_by_brightness(as_light(print_light("last_%d" % k, xs, ys, left, samples)), 0.9, 1.6))
    return np.concatenate([hstack(solid), hstack(lit)] + ([] if GREY else [hstack(last)]), 0)


WET_FRAMES = 4
PRINT_SALT = (0.72, 0.88, 0.86)    # T157's pale turquoise as it comes out in fx_salt_wheel: a grain lying still takes more sun


def wet_fields():
    """The brine print's fields that every frame shares: the grid, d and press, and the noise that breaks its edge."""
    rng = np.random.default_rng(1600)
    xs, ys, X, Y = print_grid()
    d, press = sole_field(X, Y)
    lump = blur_noise(X.shape, 8, rng)
    fine = blur_noise(X.shape, 2.4, rng)
    return xs, ys, X, Y, d - 0.006 - 0.004 * lump, press, lump, fine      # brine soaks a little past the sole


def wet_glint(k):
    """The light in the wet, frame k: a seam wandering down the print, its brine faintly lit, dying as it dries."""
    xs, ys, X, Y, edge, press, lump, fine = wet_fields()
    q = k / (WET_FRAMES - 1)
    seam = np.exp(-((Y - 0.010 * np.sin(X * 26 + k * 1.3) - 0.004 * lump) / 0.008) ** 2)
    body = np.clip(-edge / 0.02, 0, 1)
    return xs, ys, body * (0.34 * press + 0.75 * seam * press) * (1 - q) ** 0.8


def ripple_glow():
    """A drop's ripple in the brine: two soft rings, the outer weaker, broken by the floor under them (fx.gd widens it)."""
    rng = np.random.default_rng(1601)
    xs, ys, X, Y = print_grid()
    r = np.hypot(X, Y) * (1 + 0.03 * blur_noise(X.shape, 9, rng))
    rings = np.exp(-((r - 0.17) / 0.014) ** 2) * 0.8 + np.exp(-((r - 0.105) / 0.012) ** 2) * 0.55
    side = 0.6 + 0.4 * np.cos(np.arctan2(Y, X) - math.radians(125))         # brighter on the side away from the sun's
    return xs, ys, rings * side * np.clip(0.75 + 0.3 * blur_noise(X.shape, 4, rng), 0.2, 1)


def fx_print_wet(samples):
    """The Saltbinder's brine prints (T160): 4 frames as one dries and a fifth, a drop's ripple. Row 0: the Warrens' floor
    photo soaked dark under a skin of brine that catches the sun, then drying while a crust of salt (grains, and the
    bloom under them; T157's pale turquoise) grows in from its rim, sun-lit. Row 1: the light in the wet."""
    rng = np.random.default_rng(1602)
    xs, ys, X, Y, edge, press, lump, fine = wet_fields()
    band = np.exp(-((edge + 0.004) / 0.013) ** 2)                               # where the salt grows: just inside the rim
    drift = np.clip(0.35 + 0.75 * blur_noise(X.shape, 11, np.random.default_rng(1604)) + 0.25 * fine, 0, 1.4)     # thick here, bare there
    p = (band * (0.05 + drift) + 0.06 * (edge < 0.012)).ravel()
    n = 560
    at = rng.choice(p.size, n, p=p / p.sum())
    sizes = rng.uniform(0.0024, 0.0062, n)
    pts = np.stack([X.ravel()[at] + rng.normal(0, 0.0012, n), Y.ravel()[at] + rng.normal(0, 0.0012, n), sizes * 0.8], -1)
    rots = [turned(rng) for _ in range(n)]
    solid, lit = [], []
    for k in range(WET_FRAMES):
        q = k / (WET_FRAMES - 1)
        inside = np.clip(-edge / 0.006 + 0.5, 0, 1)
        if GREY:
            wet = inside * (1 - 0.6 * q)
            crust = band * np.clip(0.7 + 0.5 * fine, 0, 1) * q
            z = -0.006 * wet * press + 0.01 * crust
            solid.append(print_grey("wet_%d" % k, xs, ys, z, np.maximum(wet * 0.75, crust), samples, 0.25 + 0.6 * q))
        else:
            sc = print_scene(False, samples)
            soak = np.clip(1 - np.maximum(edge, 0) / 0.022, 0, 1) ** 1.5       # damp creeping past the brine
            wet = np.maximum(inside * (0.94 - 0.42 * q), soak * (0.55 - 0.4 * q))
            col = np.ones(X.shape + (4,))
            col[..., :3] = np.array((0.06, 0.078, 0.09)) * (1 + 2.6 * q)
            col[..., 3] = np.clip(wet, 0, 1)
            skin = 0.0016 * (1 - 0.8 * q) * (blur_noise(X.shape, 5, np.random.default_rng(1603)) + 0.5 * fine) * inside
            ob = grid_mesh("brine", xs, ys, -0.006 * inside * press + 0.004 * np.exp(-((edge + 0.004) / 0.004) ** 2) + skin, col)
            m = masked_photo_mat("brine", FLOOR, 1 / 1.05, (0.55, 1.0), rough=0.35 + 0.5 * q)
            bs = next(x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED")
            for name, v in (("Coat Weight", 1.0 - 0.9 * q), ("Coat Roughness", 0.08), ("Coat IOR", 1.33)):
                if name in bs.inputs:
                    bs.inputs[name].default_value = v
            ob.data.materials.append(m)
            if k:
                bloom = np.ones(X.shape + (4,))                                  # the film of salt the grains stand in
                bloom[..., 3] = np.clip(band * drift * (0.8 + 0.2 * fine) * q * 0.62, 0, 0.62)
                bo = grid_mesh("bloom", xs, ys, np.full(X.shape, 0.0035) + 0.002 * band * fine, bloom)
                bm, nt, out = nodes("bloom")
                vc = nt.nodes.new("ShaderNodeVertexColor")
                vc.layer_name = "m"
                mx = nt.nodes.new("ShaderNodeMixShader")
                nt.links.new(vc.outputs["Alpha"], mx.inputs[0])
                nt.links.new(nt.nodes.new("ShaderNodeBsdfTransparent").outputs[0], mx.inputs[1])
                nt.links.new(principled(nt, PRINT_SALT, 0.6).outputs[0], mx.inputs[2])
                nt.links.new(mx.outputs[0], out.inputs["Surface"])
                bo.data.materials.append(bm)
                m_ = int(n * q ** 1.3)
                grains("salt", pts[:m_], sizes[:m_] * (0.6 + 0.4 * q), rng, salt_mat("salt", 1.0, PRINT_SALT), rots=rots[:m_])
            solid.append(render(sc, "wet_%d" % k))
        xs, ys, glow = wet_glint(k)
        lit.append(as_light(print_light("glint_%d" % k, xs, ys, glow, samples)))
    xs, ys, glow = ripple_glow()
    solid.append(np.zeros((PRINT_H, PRINT_W, 4), np.float32))
    lit.append(as_light(print_light("ripple", xs, ys, glow, samples)))
    return np.concatenate([hstack(solid), hstack(lit)], 0)


THREAD_W, THREAD_H = 40, 96       # fx_brine_thread's frame: the thread runs up it, from (20, 92) to (20, 4) (fx.gd THREAD_*)


def fx_brine_thread(samples):
    """The light that runs through the brine from one print to the next (T160): a seam of cold light in a thread of
    water, 4 frames, light: it wanders as water does (slow bends, two strands parting and meeting), never jagged:
    fx_arc read as lightning. Top-down, up the frame; fx.gd lays it from print to print."""
    frames = []
    xs = np.linspace(-THREAD_W / 2, THREAD_W / 2, 100) / PX_PER_M
    ys = np.linspace(-THREAD_H / 2, THREAD_H / 2, 240) / PX_PER_M
    X, Y = np.meshgrid(xs, ys)
    t = np.clip((ys * PX_PER_M + 44) / 88, 0, 1)
    px = 1 / PX_PER_M
    for k in range(4):
        rng = np.random.default_rng(1610 + k)
        ends = np.sin(np.pi * t) ** 0.7
        walk = np.cumsum(np.interp(t, np.linspace(0, 1, 9), rng.normal(0, 1, 9)))           # it finds its own way, no even wave
        bend = (walk - np.linspace(walk[0], walk[-1], walk.size)) / max(np.ptp(walk), 1e-3) * 8 + 0.5 * np.sin(TAU * 5 * t + rng.uniform(0, TAU))
        part = 1.0 + 2.4 * np.clip(np.sin(TAU * 1.4 * t + rng.uniform(0, TAU)), 0, 1)
        flow = np.clip(np.interp(t, np.linspace(0, 1, 9), rng.uniform(-0.3, 1.2, 9)), 0.03, 1)   # bright here, nearly gone there
        thick = np.interp(t, np.linspace(0, 1, 7), rng.uniform(0.36, 0.85, 7))[:, None] * px
        a = (bend * ends)[:, None] * px
        b = ((bend + part * 1.6) * ends)[:, None] * px
        on = np.where((ys * PX_PER_M > -44) & (ys * PX_PER_M < 44), 1.0, 0.0)[:, None]
        core = np.exp(-((X - a) / thick) ** 2) + 0.45 * np.exp(-((X - b) / (0.7 * thick)) ** 2)
        haze = np.exp(-((X - a) / (2.6 * px)) ** 2) * 0.1 * (0.1 + flow[:, None])
        sc = scene(THREAD_W, THREAD_H, "top", light=True, samples=samples)
        glow = np.clip((core * flow[:, None] + haze) * on * np.clip(np.sin(np.pi * t) * 4, 0, 1)[:, None], 0, 1)
        col = np.ones(glow.shape + (4,))
        col[..., :3] = glow[..., None]
        ob = grid_mesh("thread", xs, ys, np.zeros(glow.shape), col)
        m, nt, out = nodes("thread")
        vc = nt.nodes.new("ShaderNodeVertexColor")
        vc.layer_name = "m"
        em = nt.nodes.new("ShaderNodeEmission")
        nt.links.new(vc.outputs["Color"], em.inputs["Color"])
        nt.links.new(em.outputs[0], out.inputs["Surface"])
        ob.data.materials.append(m)
        frames.append(as_light(render(sc, "thread_%d" % k)))
    return hstack(frames)


# ---------------------------------------------------------------- the slots
FX = {   # slot -> (builder, in the card's draft)
    "sweep": (fx_sweep, True),
    "runes_fury": (fx_runes_fury, True),
    "bolt": (fx_bolt, True),
    "column": (fx_column, True),
    "spikes": (fx_spikes, True),
    "glow": (fx_glow, True),
    "spark": (fx_spark, True),
    "grit": (fx_grit, True),
    "sigils": (fx_sigils, True),
    "stone": (fx_stone, True),
    "dust": (fx_dust, True),
    "ring": (fx_ring, False),
    "ring_outer": (fx_ring_outer, False),
    "cracks": (fx_cracks, False),
    "skid": (fx_skid, False),
    # the Ashcaller (T118); the draft: Firebolt with its burst, Flashfire's fall and wave, Ash Ward
    "fireball": (fx_fireball, True),
    "burst": (fx_burst, True),
    "torch": (fx_torch, True),
    "pillar": (fx_pillar, True),
    "fire_band": (fx_fire_band, True),
    "wildfire": (fx_wildfire, True),
    "burnt": (fx_burnt, True),
    "ash_front": (fx_ash_front, True),
    "ash_back": (fx_ash_back, True),
    "runes_cinders": (fx_runes_cinders, True),
    # the Saltbinder (T119); the draft: Salt Charm with its burst, the Captain rising, the hands (all of them)
    "charm": (fx_charm, True),
    "shards": (fx_shards, True),
    "runes_tithe": (fx_runes_tithe, True),
    "rot": (fx_rot, True),
    "drop": (fx_drop, True),
    "salt_ring": (fx_salt_ring, True),
    "pool": (fx_pool, True),
    "hand": (fx_hand, True),
    # the new abilities (T126); the draft: Sunder, Cinder Step, Bitter Mark (all six)
    "sunder": (fx_sunder, True),
    "cleft": (fx_cleft, True),
    "ash_burst": (fx_ash_burst, True),
    "embers": (fx_embers, True),
    "salt_glyph": (fx_salt_glyph, True),
    "crust": (fx_crust, True),
    "coats": (fx_coats, True),
    "venom": (fx_venom, True),
    "blood": (fx_blood, True),
    "mote": (fx_mote, True),
    "arc": (fx_arc, True),
    "salt_wheel": (fx_salt_wheel, True),
    "salt_burst": (fx_salt_burst, True),
    "print_burnt": (fx_print_burnt, True),
    "print_wet": (fx_print_wet, True),
    "brine_thread": (fx_brine_thread, True),
}
LIGHT = {"sweep", "runes_fury", "bolt", "column", "spikes", "glow", "spark", "sigils", "ring", "ring_outer",
         "fireball", "burst", "torch", "pillar", "fire_band", "wildfire", "runes_cinders", "charm", "runes_tithe",
         "sunder", "embers", "mote", "arc", "salt_burst", "brine_thread"}
NEW = ["sunder", "cleft", "ash_burst", "embers", "salt_glyph", "crust"]   # T126
SPIN = ["salt_wheel", "salt_burst"]   # T157: Salt Charm's power move
TRAIL = ["print_burnt", "print_wet", "brine_thread"]   # T160: the power trails
ASHCALLER = ["fireball", "burst", "torch", "pillar", "fire_band", "wildfire", "burnt", "ash_front", "ash_back", "runes_cinders", "sigils"]
SALTBINDER = ["charm", "shards", "runes_tithe", "rot", "drop", "salt_ring", "pool", "hand", "sigils"]


def contact_sheet(paths, out):
    ims = [Image.open(p).convert("RGBA") for p in paths]
    W = max(im.width for im in ims) + 16
    Hs = sum(im.height + 22 for im in ims) + 8
    sheet = Image.new("RGBA", (W, Hs), (34, 32, 30, 255))
    y = 8
    from PIL import ImageDraw
    d = ImageDraw.Draw(sheet)
    for p, im in zip(paths, ims):
        d.text((8, y), os.path.basename(p), fill=(200, 190, 170, 255))
        y += 14
        a = np.asarray(im, np.float32) / 255
        bg = np.asarray(sheet.crop((8, y, 8 + im.width, y + im.height)), np.float32) / 255
        slot = os.path.basename(p)[3:-4]
        if slot in LIGHT:
            rgb = bg[..., :3] + a[..., :3] * a[..., 3:]
        else:
            rgb = bg[..., :3] * (1 - a[..., 3:]) + a[..., :3] * a[..., 3:]
        sheet.paste(Image.fromarray((np.clip(rgb, 0, 1) * 255).astype(np.uint8)).convert("RGBA"), (8, y))
        y += im.height + 8
    sheet.save(out)
    print("sheet:", out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", nargs="*")
    ap.add_argument("--draft", action="store_true")
    ap.add_argument("--sheet")
    ap.add_argument("--samples", type=int, default=32)
    ap.add_argument("--grey", action="store_true", help="T160's target: the prints' shapes alone, no materials")
    ap.add_argument("--t157-target", help="T157's target: its grey shape renders into this folder (8 samples)")
    a = ap.parse_args()
    if a.grey:
        GREY.append(True)
    if a.t157_target:
        t157_target(a.t157_target)
        return
    todo = [k for k, (fn, dr) in FX.items() if (not a.only or k in a.only) and (not a.draft or dr)]
    paths = []
    t_all = time.time()
    for slot in todo:
        t0 = time.time()
        print("fx_%s ..." % slot, flush=True)
        paths.append(save(slot, FX[slot][0](a.samples)))
        print("  %.1f s" % (time.time() - t0), flush=True)
    print("all: %.1f s" % (time.time() - t_all))
    if a.sheet:
        contact_sheet(paths, a.sheet)


if __name__ == "__main__":
    main()
