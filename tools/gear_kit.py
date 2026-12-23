"""The gear concepts' kit (owner request, 2026-12-23): garments, plates, mail, hair, weapons and light built in code on
gear_body.py's figure and rendered by the game's sun from photographed materials (STYLE.md). Concepts only: nothing
here goes into the game. gear_concepts.py says what each figure wears and lays out the sheets.
"""
import hashlib
import math
import os
import random

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from PIL import Image, ImageDraw, ImageFilter

from gear_body import CACHE, align, clip, loops, normals, relax, rot, unit
from polyhaven import photo

SIM = os.path.join(CACHE, "gear_sim")
TEX = os.path.join(CACHE, "gear_tex")
U = np.array([0, 0, 1.0])


def lin(c):
    return tuple(x ** 2.2 for x in c)


# ------------------------------------------------------------------ patterns (masks for bump and inlay, tiled in metres)

def pattern(name):
    """A tiling grey image: mail rings, scales, quilting or scrollwork."""
    os.makedirs(TEX, exist_ok=True)
    p = os.path.join(TEX, name + ".png")
    if os.path.exists(p):
        return p
    n = 512
    im = Image.new("L", (n, n), 0)
    d = ImageDraw.Draw(im)

    def tiled(fn):
        for ox in (-n, 0, n):
            for oy in (-n, 0, n):
                fn(ox, oy)
    if name == "mail":
        for row in range(8):
            for col in range(8):
                x, y = (col + 0.5 * (row % 2)) * 64, row * 64
                tiled(lambda ox, oy: d.ellipse([x + ox - 40, y + oy - 36, x + ox + 40, y + oy + 44], outline=255 if row % 2 else 215, width=13))
    elif name == "scale":
        for row in range(9, -2, -1):
            for col in range(-1, 9):
                x, y = (col + 0.5 * (row % 2)) * 64, row * 64
                for k in range(16):
                    s = 34 - k * 1.2
                    d.pieslice([x - s, y - 58 + k, x + s, y + 58 - k * 2.4], 0, 180, fill=60 + k * 12)
                    d.rectangle([x - s, y - 40, x + s, y + 1], fill=60 + k * 12)
    elif name == "quilt":
        for x in range(0, n, 64):
            for k in range(32):
                v = int(255 * math.sin(math.pi * k / 63.0) ** 0.6)
                d.line([x + k, 0, x + k, n], fill=v)
                d.line([x + 63 - k, 0, x + 63 - k, n], fill=v)
    elif name in ("scroll", "band"):            # `band`: one row, thicker, with plain metal between
        fat = 1.0 if name == "scroll" else 1.45

        def spiral(x, y, r, a, turn, w, deep):
            pts, w = [], w * (fat if deep else 1.0)
            for i in range(90):
                t = i / 89
                q = r * (1 - t) ** 0.8
                b = a + turn * t * 3.6 * math.pi / 2
                pts.append((x + math.cos(b) * q, y + math.sin(b) * q, w * (1 - 0.55 * t)))
            for px, py, pw in pts:
                tiled(lambda ox, oy: d.ellipse([px + ox - pw, py + oy - pw, px + ox + pw, py + oy + pw], fill=255))
            tiled(lambda ox, oy: d.ellipse([x + ox - w * 1.7, y + oy - w * 1.7, x + ox + w * 1.7, y + oy + w * 1.7], fill=255))
            if deep:
                for i, s in ((18, 0.46), (36, 0.36)):
                    px, py, _ = pts[i]
                    b = a + turn * i / 89 * 3.6 * math.pi / 2
                    spiral(px + math.cos(b) * r * s, py + math.sin(b) * r * s, r * s, b + math.pi, -turn, w * 0.72, deep - 1)
        for y0, flip in ((128, 1), (384, -1)) if name == "scroll" else ((256, 1),):
            for i in range(0, 1600):        # the stem, a wave along the tile
                x = i * n / 1600
                y = y0 + flip * 46 * math.sin(2 * math.pi * x / 256)
                tiled(lambda ox, oy: d.ellipse([x + ox - 7 * fat, y + oy - 7 * fat, x + ox + 7 * fat, y + oy + 7 * fat], fill=255))
            for i in range(4):              # a scroll in each of its bays, a leaf where it leaves the stem
                x, up = 64 + i * 128, flip * (1 if i % 2 == 0 else -1)
                spiral(x, y0 - up * 22, 50, math.pi / 2 * up + 0.9 * up, up, 7, 1)
                tiled(lambda ox, oy: d.ellipse([x + ox - 9, y0 + up * 74 + oy - 15, x + ox + 9, y0 + up * 74 + oy + 15], fill=255))
    im = im.filter(ImageFilter.GaussianBlur(2))
    im.save(p)
    return p


# ------------------------------------------------------------------ materials

class Nodes:
    def __init__(self, name):
        self.m = bpy.data.materials.new(name)
        self.m.use_nodes = True
        self.nt = self.m.node_tree
        self.b = next(n for n in self.nt.nodes if n.type == "BSDF_PRINCIPLED")

    def n(self, kind, inputs=None, out=0, **kw):
        x = self.nt.nodes.new("ShaderNode" + kind)
        for k, v in kw.items():
            setattr(x, k, v)
        for k, v in (inputs or {}).items():
            self.set(x.inputs[k], v)
        return x.outputs[out]

    def set(self, sock, v):
        if isinstance(v, bpy.types.NodeSocket):
            self.nt.links.new(v, sock)
        elif isinstance(v, (tuple, list)) and sock.type == "RGBA" and len(v) == 3:
            sock.default_value = (*v, 1)
        else:
            sock.default_value = v

    def math(self, op, a, b=0.0, clamp=True):
        return self.n("Math", {0: a, 1: b}, operation=op, use_clamp=clamp)

    def mix(self, f, a, b, how="MIX"):
        return self.n("Mix", {0: f, 6: a, 7: b}, out=2, data_type="RGBA", blend_type=how)

    def noise(self, scale, detail=5.0, rough=0.6):
        return self.n("TexNoise", {"Scale": scale, "Detail": detail, "Roughness": rough, "Vector": self.n("TexCoord", out=3)})

    def step(self, x, lo, hi):
        return self.n("MapRange", {0: x, 1: lo, 2: hi, 3: 0.0, 4: 1.0}, interpolation_type="SMOOTHSTEP")

    def photo(self, asset, scale):
        photo(asset)
        i = self.n("TexImage", {"Vector": self.n("Mapping", {"Vector": self.n("TexCoord", out=3), "Scale": (scale,) * 3})},
                   image=bpy.data.images.load(os.path.join(CACHE, "%s_diff_1k.jpg" % asset), check_existing=True), projection="BOX", projection_blend=0.35)
        return i

    def pat(self, name, size):
        uv = self.n("UVMap", uv_map="UVMap")
        im = bpy.data.images.load(pattern(name), check_existing=True)
        im.colorspace_settings.name = "Non-Color"
        return self.n("TexImage", {"Vector": self.n("Mapping", {"Vector": uv, "Scale": (1.0 / size,) * 3})}, image=im)

    def bump(self, h, strength, dist=0.004, under=None):
        return self.n("Bump", {"Height": h, "Strength": strength, "Distance": dist, **({"Normal": under} if under else {})})

    def height(self):
        return self.n("SeparateXYZ", {0: self.n("NewGeometry", out=0)}, out=2)


MATS = {}


def cached(fn):
    def go(*a, **k):
        key = (fn.__name__, repr(a), repr(sorted(k.items())))
        if key not in MATS:
            MATS[key] = fn(*a, **k)
        return MATS[key]
    return go


@cached
def cloth(rgb, asset="rough_linen", scale=3.0, wear=0.6, pat=None, size=0.3, sheen=0.0, inlay=None):
    """Dyed cloth on a photographed weave: rubbed pale on the grain, stained in patches, mud at the hem."""
    k = Nodes("cloth")
    ph = k.photo(asset, scale)
    g = k.n("RGBToBW", {0: ph})
    grain = k.math("ADD", k.math("MULTIPLY", g, 2.2, False), 0.12, False)
    col = k.mix(1.0, lin(rgb), k.n("CombineColor", {0: grain, 1: grain, 2: grain}), "MULTIPLY")
    broad, fine = k.noise(5.0, 7, 0.7), k.noise(120.0, 4, 0.6)
    col = k.mix(k.math("MULTIPLY", k.step(fine, 0.42, 0.8), 0.5 * wear), col, lin(tuple(min(1, c * 0.6 + 0.3) for c in rgb)))
    col = k.mix(k.math("MULTIPLY", k.step(broad, 0.44, 0.78), 0.9 * wear), col, lin(tuple(c * 0.42 for c in rgb)))
    mud = k.math("MULTIPLY", k.step(k.math("ADD", k.height(), k.math("MULTIPLY", k.math("SUBTRACT", fine, 0.5, False), 0.35, False), False), 0.42, 0.02), 0.9 * wear)
    col = k.mix(mud, col, lin((0.2, 0.16, 0.12)))
    h, amt = g, 0.25
    nrm = k.bump(g, 0.3)
    if pat:
        p = k.pat(pat, size)
        if inlay:
            m = k.step(p, 0.35, 0.6)
            col = k.mix(m, col, lin(inlay))
            k.set(k.b.inputs["Metallic"], k.math("MULTIPLY", m, 0.7))
            nrm = k.bump(p, 0.5, 0.004, nrm)
        else:
            col = k.mix(k.math("MULTIPLY", k.step(p, 0.5, 0.05), 0.55), col, lin(tuple(c * 0.4 for c in rgb)))
            nrm = k.bump(p, 0.9, 0.012, nrm)
    ao = k.n("AmbientOcclusion", {"Distance": 0.09}, out=1, samples=4)
    col = k.mix(k.math("MULTIPLY", k.step(ao, 0.75, 0.2), 0.55), col, lin(tuple(c * 0.25 for c in rgb)))
    k.set(k.b.inputs["Base Color"], col)
    k.set(k.b.inputs["Roughness"], 0.92)
    k.set(k.b.inputs["Normal"], nrm)
    if sheen:
        k.set(k.b.inputs["Sheen Weight"], sheen)
    return k.m


@cached
def leather(rgb=(0.32, 0.2, 0.13), wear=0.7, pat=None, size=0.2, scale=4.0):
    k = Nodes("leather")
    ph = k.photo("brown_leather", scale)
    g = k.n("RGBToBW", {0: ph})
    grain = k.math("ADD", k.math("MULTIPLY", g, 3.0, False), 0.5, False)
    col = k.mix(1.0, lin(rgb), k.n("CombineColor", {0: grain, 1: grain, 2: grain}), "MULTIPLY")
    pt = k.n("NewGeometry", out=7)
    fine = k.noise(30.0, 8)
    col = k.mix(k.math("MULTIPLY", k.step(fine, 0.5, 0.8), 0.6 * wear), col, lin(tuple(min(1, c * 0.9 + 0.16) for c in rgb)))
    col = k.mix(k.math("MULTIPLY", k.step(pt, 0.52, 0.6), wear), col, lin(tuple(min(1, c * 1.0 + 0.2) for c in rgb)))
    ao = k.n("AmbientOcclusion", {"Distance": 0.05}, out=1, samples=4)
    col = k.mix(k.math("MULTIPLY", k.step(ao, 0.8, 0.25), 0.7), col, lin(tuple(c * 0.2 for c in rgb)))
    nrm = k.bump(g, 0.5, 0.003)
    if pat:
        nrm = k.bump(k.pat(pat, size), 0.8, 0.006, nrm)
    k.set(k.b.inputs["Base Color"], col)
    k.set(k.b.inputs["Roughness"], k.math("ADD", k.math("MULTIPLY", fine, 0.35), 0.35))
    k.set(k.b.inputs["Normal"], nrm)
    return k.m


@cached
def metal(rgb=(0.46, 0.45, 0.44), rough=0.46, rust=0.35, pat=None, size=0.16, inlay=None, glow=None, scale=3.0, grit=1.0):
    """Hammered metal: dark in its hollows, bright on its edges, rust or patina in patches; `pat` rings, scales or
    scrollwork, `inlay` its colour (gold), `glow` a colour the scrollwork burns with."""
    k = Nodes("metal")
    fine, broad, dent = k.noise(45.0, 8, 0.7), k.noise(6.0, 5), k.noise(14.0, 2)
    ph = k.n("RGBToBW", {0: k.photo("metal_plate_02", scale)})
    col = k.mix(k.math("MULTIPLY", fine, 0.6), lin(rgb), lin(tuple(c * 0.55 for c in rgb)))
    col = k.mix(0.35, col, k.n("CombineColor", {0: ph, 1: ph, 2: ph}), "MULTIPLY")
    worn = tuple(min(1, c * 1.5 + 0.16) for c in rgb)
    col = k.mix(k.math("MULTIPLY", k.step(k.noise(5.0, 6, 0.65), 0.5, 0.68), 0.55), col, lin(tuple(min(1, c * 1.45 + 0.05) for c in rgb)))      # rubbed patches
    lie = k.n("VectorMath", {0: k.n("NewGeometry", out=1), 1: k.n("Bevel", {"Radius": 0.007}, samples=4)}, out=1, operation="DOT_PRODUCT")
    edge = k.math("MULTIPLY", k.step(lie, 0.995, 0.93), k.step(k.noise(28.0, 6, 0.7), 0.34, 0.56))                                           # edges worn bright, and chipped
    cut = 0.0
    for turn, scale in (((0.3, 0.5, 0.2), (4.0, 230.0, 50.0)), ((-0.5, 0.2, 0.9), (210.0, 5.0, 60.0))):                                           # scratches, two ways
        at = k.n("Mapping", {"Vector": k.n("TexCoord", out=3), "Rotation": turn, "Scale": scale})
        cut = k.math("ADD", cut, k.step(k.n("TexNoise", {"Vector": at, "Scale": 1.0, "Detail": 1.5, "Roughness": 0.4}), 0.69, 0.76))
    cut = k.math("MULTIPLY", k.math("MULTIPLY", cut, k.step(broad, 0.46, 0.64)), 0.5 * grit)
    met, rgh = 1.0, k.math("ADD", k.math("MULTIPLY", fine, 0.55), rough - 0.12)
    soot = k.noise(9.0, 6, 0.7)
    col = k.mix(k.math("MULTIPLY", k.step(soot, 0.48, 0.72), 0.6 * grit), col, lin(tuple(c * 0.34 for c in rgb)))
    col = k.mix(k.math("MAXIMUM", k.math("MULTIPLY", edge, 0.9), cut), col, lin(worn))
    nrm = k.bump(dent, 0.55, 0.014, k.bump(fine, 0.3, 0.003))
    if pat in ("mail", "scale"):
        p = k.pat(pat, size)
        col = k.mix(k.step(p, 0.45, 0.1), col, lin((0.05, 0.045, 0.04)))
        nrm = k.bump(p, 1.0, 0.006, nrm)
    elif pat:
        p = k.pat(pat, size)
        m = k.step(p, 0.3, 0.6)
        col = k.mix(k.math("MULTIPLY", k.step(p, 0.02, 0.25), 0.6), col, lin(tuple(c * 0.3 for c in rgb)))
        col = k.mix(m, col, lin(inlay or rgb))
        rgh = k.math("SUBTRACT", rgh, k.math("MULTIPLY", m, 0.12))
        nrm = k.bump(p, 0.9, 0.005, nrm)
        if glow:
            k.set(k.b.inputs["Emission Color"], glow[0])
            k.set(k.b.inputs["Emission Strength"], k.math("MULTIPLY", m, glow[1], False))
    if rust:
        r = k.math("MULTIPLY", k.step(k.math("ADD", broad, k.math("MULTIPLY", k.math("SUBTRACT", fine, 0.5, False), 0.5, False), False), 0.66 - 0.3 * rust, 0.8 - 0.2 * rust), min(1, 0.5 + rust))
        col = k.mix(r, col, k.mix(fine, lin((0.36, 0.2, 0.12)), lin((0.2, 0.12, 0.09))))
        met = k.math("SUBTRACT", 1.0, k.math("MULTIPLY", r, 0.85))
        rgh = k.math("ADD", rgh, k.math("MULTIPLY", r, 0.4))
    ao = k.n("AmbientOcclusion", {"Distance": 0.06}, out=1, samples=4)
    col = k.mix(k.math("MULTIPLY", k.step(ao, 0.8, 0.3), 0.8), col, lin((0.06, 0.05, 0.045)))
    mud = k.math("MULTIPLY", k.step(k.math("ADD", k.height(), k.math("MULTIPLY", soot, 0.7), False), 0.86, 0.42), 0.75 * grit)                    # road dirt, up to the knee
    col = k.mix(mud, col, lin((0.25, 0.21, 0.17)))
    met = k.math("MULTIPLY", met, k.math("SUBTRACT", 1.0, mud))
    rgh = k.math("ADD", rgh, k.math("MULTIPLY", mud, 0.35))
    k.set(k.b.inputs["Base Color"], col)
    k.set(k.b.inputs["Metallic"], met)
    k.set(k.b.inputs["Roughness"], rgh)
    k.set(k.b.inputs["Normal"], nrm)
    return k.m


@cached
def plain(rgb, rough=0.6, met=0.0, emit=0.0, noise=0.4, coat=0.0):
    k = Nodes("plain")
    c = k.mix(k.math("MULTIPLY", k.noise(22.0, 6), noise * 1.6), lin(rgb), lin(tuple(x * 0.4 for x in rgb)))
    k.set(k.b.inputs["Base Color"], c)
    k.set(k.b.inputs["Roughness"], rough)
    k.set(k.b.inputs["Metallic"], met)
    k.set(k.b.inputs["Coat Weight"], coat)
    if emit:
        k.set(k.b.inputs["Emission Color"], (*lin(rgb), 1))
        k.set(k.b.inputs["Emission Strength"], emit)
    return k.m


@cached
def skin(rgb=(0.66, 0.47, 0.37), age=0.0):
    k = Nodes("skin")
    uv = k.n("UVMap", uv_map="UVMap")
    lips = bpy.data.images.load(os.path.join(CACHE, "mpfb2", "textures", "mpfb_lips.jpg"), check_existing=True)
    lips.colorspace_settings.name = "Non-Color"
    fine, broad, pore = k.noise(60.0, 6), k.noise(7.0, 4), k.noise(420.0, 3, 0.7)
    col = k.mix(k.math("MULTIPLY", k.step(broad, 0.4, 0.75), 0.5), lin(rgb), lin((rgb[0] * 0.94, rgb[1] * 0.76, rgb[2] * 0.7)))
    col = k.mix(k.math("MULTIPLY", k.step(fine, 0.5, 0.8), 0.3 + 0.3 * age), col, lin(tuple(c * 0.68 for c in rgb)))
    col = k.mix(k.math("MULTIPLY", k.n("RGBToBW", {0: k.n("TexImage", {"Vector": uv}, image=lips)}), 0.75), col, lin((rgb[0] * 0.75, rgb[1] * 0.5, rgb[2] * 0.48)))
    ao = k.n("AmbientOcclusion", {"Distance": 0.025}, out=1, samples=4)
    col = k.mix(k.math("MULTIPLY", k.step(ao, 0.7, 0.2), 0.75), col, lin(tuple(c * 0.35 for c in rgb)))
    k.set(k.b.inputs["Base Color"], col)
    col = k.mix(k.math("MULTIPLY", k.step(pore, 0.5, 0.72), 0.32), col, lin((rgb[0] * 0.62, rgb[1] * 0.5, rgb[2] * 0.46)))
    col = k.mix(k.math("MULTIPLY", k.step(k.noise(16.0, 5, 0.65), 0.5, 0.7), 0.35), col, lin((rgb[0] * 0.86, rgb[1] * 0.68, rgb[2] * 0.6)))       # weather
    k.set(k.b.inputs["Roughness"], k.math("ADD", 0.5, k.math("MULTIPLY", broad, 0.28)))
    k.set(k.b.inputs["Specular IOR Level"], 0.35)
    k.set(k.b.inputs["Subsurface Weight"], 0.12)
    k.set(k.b.inputs["Subsurface Radius"], (0.012, 0.005, 0.003))
    k.set(k.b.inputs["Subsurface Scale"], 0.6)
    k.set(k.b.inputs["Normal"], k.bump(fine, 0.2 + 0.4 * age, 0.002, k.bump(pore, 0.35, 0.0006)))
    return k.m


@cached
def hair_mat(rgb, emit=0.0):
    k = Nodes("hair")
    t = k.n("HairInfo", out=1)
    r = k.n("HairInfo", out=5)
    col = k.mix(k.math("MULTIPLY", t, 0.5), lin(tuple(c * 0.75 for c in rgb)), lin(tuple(min(1, c * 1.3 + 0.03) for c in rgb)))
    if not emit:
        col = k.mix(k.step(r, 0.55, 0.0), col, lin(tuple(c * 0.55 for c in rgb)))
        col = k.mix(k.math("MULTIPLY", k.step(r, 0.8, 1.0), 0.5), col, lin(tuple(min(1, c * 1.5 + 0.05) for c in rgb)))
    k.set(k.b.inputs["Base Color"], col)
    k.set(k.b.inputs["Roughness"], 0.55)
    k.set(k.b.inputs["Specular IOR Level"], 0.3)
    if emit:
        k.set(k.b.inputs["Emission Color"], (*lin(rgb), 1))
        k.set(k.b.inputs["Emission Strength"], k.math("MULTIPLY", k.math("SUBTRACT", 1.0, k.math("POWER", t, 0.7)), emit, False))
        k.set(k.b.inputs["Alpha"], k.math("SUBTRACT", 1.0, k.math("POWER", t, 1.6)))
    return k.m


# ------------------------------------------------------------------ meshes

def mesh(name, V, faces, mat, uv=None, thick=0.0, sub=1, bevel=0.0, smooth=True, out=1.0):
    """uv: per face, a list of (u, v) in metres, or one (u, v) per vertex."""
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in V], [], [list(f) for f in faces])
    if uv is not None:
        lay = me.uv_layers.new(name="UVMap")
        i = 0
        for f, fc in enumerate(faces):
            for j, v in enumerate(fc):
                lay.data[i].uv = uv[f][j] if len(uv) == len(faces) and hasattr(uv[f][0], "__len__") else uv[v]
                i += 1
    me.update()
    if smooth:
        me.shade_smooth()
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    if mat:
        me.materials.append(mat)
    if thick:
        s = o.modifiers.new("thick", "SOLIDIFY")
        s.thickness, s.offset = thick, out
    if bevel:
        s = o.modifiers.new("bevel", "BEVEL")
        s.width, s.segments, s.limit_method, s.angle_limit = bevel, 2, "ANGLE", 0.6
    if sub:
        s = o.modifiers.new("sub", "SUBSURF")
        s.levels = s.render_levels = sub
    return o


def tube(pts, r, mat, closed=False, name="tube", ends=None):
    """A round bar through the points; r a number or one per point."""
    c = bpy.data.curves.new(name, "CURVE")
    c.dimensions, c.bevel_resolution, c.use_fill_caps = "3D", 3, True
    s = c.splines.new("POLY")
    s.points.add(len(pts) - 1)
    rr = r if hasattr(r, "__len__") else [r] * len(pts)
    c.bevel_depth = max(rr)
    for p, v, q in zip(s.points, pts, rr):
        p.co = (*v, 1)
        p.radius = q / c.bevel_depth
    s.use_cyclic_u = closed
    s.use_smooth = True
    o = bpy.data.objects.new(name, c)
    c.materials.append(mat)
    bpy.context.scene.collection.objects.link(o)
    return o


def ball(at, r, mat, squash=(1, 1, 1), axis=None, seg=20):
    V, F = [], []
    M = align(U, axis) if axis is not None else np.eye(3)
    for i in range(seg // 2 + 1):
        a = math.pi * i / (seg // 2)
        for j in range(seg):
            b = 2 * math.pi * j / seg
            V.append(np.array(at) + M @ (np.array([math.sin(a) * math.cos(b) * squash[0], math.sin(a) * math.sin(b) * squash[1], math.cos(a) * squash[2]]) * r))
    for i in range(seg // 2):
        for j in range(seg):
            F.append([i * seg + j, (i + 1) * seg + j, (i + 1) * seg + (j + 1) % seg, i * seg + (j + 1) % seg])
    return mesh("ball", V, F, mat, sub=0)


def lathe(profile, mat, at=(0, 0, 0), axis=U, seg=28, sub=0):
    """profile: (radius, height) pairs along the axis."""
    M = align(U, axis)
    V, F = [], []
    for r, h in profile:
        for j in range(seg):
            a = 2 * math.pi * j / seg
            V.append(np.array(at) + M @ np.array([math.cos(a) * r, math.sin(a) * r, h]))
    for i in range(len(profile) - 1):
        for j in range(seg):
            F.append([i * seg + j, i * seg + (j + 1) % seg, (i + 1) * seg + (j + 1) % seg, (i + 1) * seg + j])
    return mesh("lathe", V, F, mat, sub=sub)


def spline(pts, n):
    """n points on a smooth curve through pts (Catmull-Rom)."""
    P = np.array(pts, float)
    P = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]])
    out = []
    for t in np.linspace(0, len(P) - 3 - 1e-6, n):
        i = int(t)
        t -= i
        a, b, c, d = P[i:i + 4]
        out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.array(out)


def horn(pts, r, mat, rings=True, n=26, tip=0.12):
    P = spline(pts, n)
    t = np.linspace(0, 1, n)
    rr = r * ((1 - t) ** 0.75 * (1 - tip) + tip * 0.3)
    if rings:
        rr = rr * (1 + 0.06 * np.sin(t * 60) * (1 - t))
    return tube(P, list(np.maximum(rr, 0.0008)), mat, name="horn")


# ------------------------------------------------------------------ the figure

class Figure:
    def __init__(self, body, rgb=(0.66, 0.47, 0.37), age=0.0, hands=True, eyes=(0.22, 0.3, 0.32)):
        self.b, self.hard = body, []
        self.tights = body.patch("helper-tights")
        self.sleeve = 1.95
        p = body.patch("body")
        show = lambda q: np.maximum(np.maximum(q["w_head"] - 0.05, np.where(q["w_hand"] > 0.02, q["w_hand"], -1) - 0.05), -1)
        keep = [i for i, f in enumerate(p["faces"]) if (show(p)[f] > 0).all()]
        self.sk = mesh("skin", p["pos"], [p["faces"][i] for i in keep], skin(rgb, age), uv=[p["tc"][i] for i in keep], sub=1)
        for s in "lr":
            e = body.patch("helper-%s-eye" % s)
            c = e["pos"].mean(0)
            self.__dict__["eye_" + s] = c
            k = Nodes("eye")
            fwd = c + np.array([0.0, -0.0125, 0])
            d = k.n("VectorMath", {0: k.n("NewGeometry", out=0), 1: tuple(fwd)}, out=1, operation="DISTANCE")
            col = k.mix(k.step(d, 0.0068, 0.0058), lin((0.68, 0.64, 0.6)), lin(eyes))
            k.set(k.b.inputs["Base Color"], k.mix(k.step(d, 0.0034, 0.0026), col, (0.005, 0.005, 0.005)))
            k.set(k.b.inputs["Roughness"], 0.12)
            mesh("eye", e["pos"], e["faces"], k.m, sub=1)
        col = body.patch("body")
        self.coll = mesh("collider", col["pos"], col["faces"], None, sub=0)
        self.coll.hide_render = True
        self.V = np.concatenate([self.tights["pos"]])
        self.bvh = self.tree([self.coll])
        self.torso = self.tights["w_arm"] < 0.35
        self.H = body.H

    def mark(self, lines, rgb, w, seed=4):
        """A scar or paint in the skin itself: strokes (points from the eyes' middle, metres, seen from the front) with ragged edges."""
        n, wide = 768, 0.30
        im = Image.new("L", (n, n), 0)
        d = ImageDraw.Draw(im)
        rnd = random.Random(seed)
        for ln in lines:
            P = spline([(p[0], 0.0, p[1]) for p in ln], 90)
            lean = [rnd.uniform(-1, 1) for _ in range(4)]
            for i, p in enumerate(P):
                t = i / 89
                q = w * n / wide * 0.5 * (0.55 + 0.6 * math.sin(math.pi * min(1, t * 1.15 + 0.12)) + 0.22 * math.sin(9 * t + lean[0] * 3) + rnd.uniform(-0.12, 0.12))
                x, y = (p[0] / wide + 0.5) * n + lean[1] * 2, (0.5 - p[2] / wide) * n
                d.ellipse([x - q, y - q, x + q, y + q], fill=int(255 * (1 - 0.45 * max(0, t - 0.55) / 0.45)))
        os.makedirs(TEX, exist_ok=True)
        path = os.path.join(TEX, "mark_%s.png" % hashlib.md5(repr((lines, w, seed)).encode()).hexdigest()[:10])
        im.filter(ImageFilter.GaussianBlur(1.6)).save(path)
        k = Nodes.__new__(Nodes)
        k.m = self.sk.data.materials[0]
        k.nt = k.m.node_tree
        k.b = next(x for x in k.nt.nodes if x.type == "BSDF_PRINCIPLED")
        img = bpy.data.images.load(path)
        img.colorspace_settings.name = "Non-Color"
        e = (self.eye_l + self.eye_r) / 2
        xyz = k.nt.nodes.new("ShaderNodeSeparateXYZ")
        k.nt.links.new(k.n("NewGeometry", out=0), xyz.inputs[0])
        at = k.n("CombineXYZ", {0: k.math("ADD", k.math("DIVIDE", k.math("SUBTRACT", xyz.outputs[0], float(e[0]), False), wide, False), 0.5, False),
                                1: k.math("ADD", k.math("DIVIDE", k.math("SUBTRACT", xyz.outputs[2], float(e[2]), False), wide, False), 0.5, False)})
        m = k.n("RGBToBW", {0: k.n("TexImage", {"Vector": at}, image=img, extension="CLIP")})
        m = k.math("MULTIPLY", m, k.step(xyz.outputs[1], float(e[1]) + 0.07, float(e[1]) + 0.04))
        m = k.math("MULTIPLY", m, k.step(k.noise(130.0, 5, 0.7), 0.26, 0.44))
        old = k.b.inputs["Base Color"].links[0].from_socket
        k.set(k.b.inputs["Base Color"], k.mix(k.math("MULTIPLY", m, 0.88), old, lin(rgb)))

    # -- helpers
    def tree(self, objs):
        V, F = [], []
        dg = bpy.context.evaluated_depsgraph_get()
        for o in objs:
            e = o.evaluated_get(dg)
            me = e.to_mesh()
            n = len(V)
            V += [o.matrix_world @ v.co for v in me.vertices]
            F += [[i + n for i in p.vertices] for p in me.polygons]
            e.to_mesh_clear()
        return BVHTree.FromPolygons(V, F)

    def z(self, k):
        """Named heights on the posed figure."""
        h = self.b.height / 1.83
        return {"collar": 1.535, "chest": 1.36, "waist": 1.12, "belt": 1.06, "hip": 0.95, "thigh": 0.72, "knee": 0.52, "calf": 0.32, "ankle": 0.1}[k] * h

    def sup(self, z, th, arms=None, ease=0.0, axis=None):
        """The clothed body's outermost point at height z in direction th (0 front, + to its left)."""
        P, T = self.tights["pos"], self.tights
        ok = np.abs(P[:, 2] - z) < 0.035
        ok &= (T["w_arm"] < 0.35) if arms is None else (T["w_arm"] < 0.35) | (T["arm"] < arms)
        c = self.axis(z) if axis is None else axis
        d = np.array([math.sin(th), -math.cos(th)])
        Q = P[ok]
        r = ((Q[:, :2] - c) @ d).max() if len(Q) else 0.06
        return np.array([*(c + d * (r + ease)), z])

    def axis(self, z):
        H = self.H
        a, b = H["pelvis"], H["neck_01"]
        t = np.clip((z - a[2]) / (b[2] - a[2]), -0.2, 1)
        p = a + (b - a) * t
        return np.array([p[0], p[1] - 0.005])

    def side(self, s):
        return 1.0 if s == "l" else -1.0

    def uv(self, p):
        """Metres round and along each limb, from the rest pose, so a pattern sits on the cloth."""
        R = p["rest"]
        ang = np.zeros(len(R))
        v = R[:, 2].copy()
        rad = np.full(len(R), 0.16)
        arm = p["w_arm"] > 0.5
        leg = p["w_leg"] > 0.5
        ang = np.arctan2(R[:, 0], -(R[:, 1] + 0.02))
        hd = self.b.heads
        for s, m in (("l", R[:, 0] > 0), ("r", R[:, 0] <= 0)):
            for on, a, b, r in ((arm, "upperarm_", "hand_", 0.05), (leg, "thigh_", "foot_", 0.07)):
                i = on & m
                A, B = hd[a + s], hd[b + s]
                d = unit(B - A)
                e = unit(np.cross(d, [0, 1.0, 0]))
                f = np.cross(d, e)
                q = R[i] - A
                ang[i], rad[i], v[i] = np.arctan2(q @ e, q @ f), r, -(q @ d)
        out = []
        for fc in p["faces"]:
            a = ang[fc].copy()
            if a.max() - a.min() > math.pi:
                a[a < 0] += 2 * math.pi
            out.append([(x * rad[fc[0]], v[i]) for x, i in zip(a, fc)])
        return out

    # -- cloth
    def settle(self, V, faces, pin, frames=26, grow=0.05, stiff=12.0, bend=0.4, over=(), key="", gap=0.005):
        os.makedirs(SIM, exist_ok=True)
        h = hashlib.md5(np.round(np.asarray(V), 4).tobytes() + repr((faces[:40], len(faces), np.round(pin, 3).tolist(), frames, grow, stiff, bend, len(over), gap, 2)).encode()).hexdigest()
        path = os.path.join(SIM, h + ".npy")
        if os.path.exists(path):
            return np.load(path)
        sc = bpy.context.scene
        o = mesh("cloth", V, faces, None, sub=0)
        g = o.vertex_groups.new(name="pin")
        for i, w in enumerate(pin):
            if w > 0:
                g.add([i], float(min(1, w)), "REPLACE")
        cols = [self.coll] + list(over)
        mods = []
        for c in cols:
            m = c.modifiers.new("coll", "COLLISION")
            c.collision.thickness_outer = gap if c is self.coll else 0.006
            c.collision.cloth_friction = 12
            mods.append((c, m))
        m = o.modifiers.new("cloth", "CLOTH")
        s = m.settings
        s.quality, s.mass, s.air_damping = 5, 0.35, 3.0
        s.tension_stiffness = s.compression_stiffness = stiff
        s.shear_stiffness, s.bending_stiffness = stiff * 0.4, bend
        s.vertex_group_mass = "pin"
        s.use_dynamic_mesh = False
        s.shrink_min = -grow
        m.collision_settings.distance_min = 0.004
        m.collision_settings.collision_quality = 2
        m.point_cache.frame_start, m.point_cache.frame_end = 1, frames
        sc.frame_start, sc.frame_end = 1, frames
        for f in range(1, frames + 1):
            sc.frame_set(f)
        e = o.evaluated_get(bpy.context.evaluated_depsgraph_get())
        me = e.to_mesh()
        out = np.array([v.co for v in me.vertices])
        e.to_mesh_clear()
        for c, x in mods:
            c.modifiers.remove(x)
        bpy.data.objects.remove(o)
        sc.frame_set(1)
        if not np.isfinite(out).all() or np.abs(out).max() > 4:
            out = np.asarray(V)
        np.save(path, out)
        return out

    def dense(self, p, k=1):
        """Split every face of a patch into quads round its middle (keeps each vertex's data)."""
        for _ in range(k):
            keys = [x for x in p if x not in ("faces", "tc")]
            n = len(p["rest"])
            A = {x: list(p[x]) for x in keys}
            mid, F = {}, []
            for fc in p["faces"]:
                c = len(A["rest"])
                for x in keys:
                    A[x].append(p[x][fc].mean(0))
                es = []
                for i, a in enumerate(fc):
                    b = fc[(i + 1) % len(fc)]
                    e = (min(a, b), max(a, b))
                    if e not in mid:
                        mid[e] = len(A["rest"])
                        for x in keys:
                            A[x].append((p[x][a] + p[x][b]) / 2)
                    es.append(mid[e])
                for i, a in enumerate(fc):
                    F.append([a, es[i], c, es[i - 1]])
            p = {x: np.array(A[x]) for x in keys}
            p["faces"] = F
        return p

    def region(self, part, a, b, top=None, neck=None):
        """A piece of the body suit. part "torso": rest heights a..b with sleeves to `top`; "arm"/"leg": runs a..b."""
        p = self.tights
        k = self.b.height / 1.83
        if part == "torso":
            p = clip(p, lambda q: np.where(q["w_arm"] > 0.3, (top or 0.2) - q["arm"], 1.0))
            p = clip(p, lambda q: np.where(q["w_arm"] > 0.5, 1.0, q["rest"][:, 2] - a * k))
            p = clip(p, lambda q: np.where(q["w_arm"] > 0.5, 1.0, b * k - q["rest"][:, 2]) if neck is None else neck(q))
        elif part == "legs":
            p = clip(p, lambda q: 0.3 - q["w_arm"])
            p = clip(p, lambda q: b * k - q["rest"][:, 2])
            p = clip(p, lambda q: np.where(q["w_leg"] > 0.4, a - q["leg"], 1.0))
        else:
            w, t, s = "w_" + part[:-1], part[:-1], part[-1]
            p = clip(p, lambda q: q[w] - 0.3)
            p = clip(p, lambda q: q["rest"][:, 0] * (1 if s == "l" else -1) - 0.003)
            p = clip(p, lambda q: q[t] - a)
            p = clip(p, lambda q: b - q[t])
        return p

    def shirt(self, mat, hem=0.98, sleeve=1.93, collar=1.57, ease=0.012, grow=0.06, thick=0.004, bag=0.0):
        p = self.dense(self.region("torso", hem, collar, sleeve))
        N = normals(p["pos"], p["faces"])
        V = p["pos"] + N * ease
        k = self.b.height / 1.83
        arm = p["w_arm"] > 0.5
        pin = np.where(arm, np.clip((p["arm"] - (sleeve - 0.08)) * 14, 0, 1), np.maximum(np.clip((p["rest"][:, 2] / k - (collar - 0.025)) * 60, 0, 1), np.clip((hem + 0.03 - p["rest"][:, 2] / k) * 40, 0, 1)))
        V = V + N * (bag * np.where(arm, np.sin(np.clip(p["arm"] / sleeve, 0, 1) * math.pi), 0.4))[:, None]
        V = self.settle(V, p["faces"], pin, grow=grow)
        return mesh("shirt", V, p["faces"], mat, uv=self.uv(p), thick=thick, sub=1)

    def trousers(self, mat, to=1.5, top=1.08, ease=0.012, grow=0.06):
        p = self.dense(self.region("legs", to, top))
        N = normals(p["pos"], p["faces"])
        k = self.b.height / 1.83
        pin = np.maximum(np.clip((p["rest"][:, 2] / k - (top - 0.03)) * 40, 0, 1), np.where(p["w_leg"] > 0.4, np.clip((p["leg"] - to + 0.1) * 12, 0, 1), 0))
        V = self.settle(p["pos"] + N * ease, p["faces"], pin, grow=grow)
        return mesh("trousers", V, p["faces"], mat, uv=self.uv(p), thick=0.003, sub=1)

    def shell(self, p, off, mat, soft=3, thick=0.004, trim=None, trim_r=0.005, shape=None, sub=1, dense=0, hard=True, fold=0.0):
        """A piece cut from the suit, held `off` metres out; trim (a material) rolls a bead along its open edges."""
        if dense:
            p = self.dense(p, dense)
        V = relax(p["pos"], p["faces"], soft)
        N = normals(V, p["faces"])
        o = off(p) if callable(off) else off
        V = V + N * (o[:, None] if hasattr(o, "__len__") else o)
        if shape:
            V = shape(p, V, N)
        if fold:
            V = V + N * (fold * np.sin(p["rest"][:, 2] * 90 + 3 * np.sin(p["rest"][:, 0] * 25)))[:, None]
        x = mesh("shell", V, p["faces"], mat, uv=self.uv(p), thick=thick, sub=sub)
        if trim:
            for lp in loops(p["faces"]):
                tube(relax_loop(V[lp], 2) , trim_r, trim, closed=True)
        if hard:
            self.hard.append(x)
        return x

    def tubecloth(self, mat, z0, z1, a0=-180, a1=180, ease=0.015, flare=0.10, folds=9, amp=0.018, rows=26, cols=96, pinrows=1,
                  sim=True, thick=0.004, arms=None, grow=0.02, frames=30, trim=None, trim_r=0.005, hem=None, over=(), stiff=12, uvr=0.2, seed=1, out=None, bend=0.4, gap=0.024, lay=False):
        """Cloth hung round the figure from z0 to z1, over the angles a0..a1 (degrees, 0 front): skirts, coats, robes, capes."""
        full = a1 - a0 >= 359
        n = cols if full else cols + 1
        rnd = random.Random(seed)
        ph = [rnd.uniform(0, 6.28) for _ in range(4)]
        V, uv = [], []
        rmax = {}
        for i in range(rows + 1):
            t = i / rows
            for j in range(n):
                th = math.radians(a0 + (a1 - a0) * j / cols)
                zb = z1 + (hem(math.degrees(th)) if hem else 0.0)
                z = z0 + (zb - z0) * t
                q = self.sup(z, th, arms=arms if z > self.z("chest") else None)
                c = self.axis(z)
                r = np.linalg.norm(q[:2] - c) + ease
                rmax[j] = max(rmax.get(j, 0) * 0.995, r)          # hangs straight from its widest point
                w = amp * t ** 0.7 * (math.sin(folds * th + ph[0]) + 0.5 * math.sin(folds * 1.7 * th + ph[1] + 2 * t) + 0.3 * math.sin(folds * 2.9 * th + ph[2]))
                r = max(r, rmax[j] if t > 0.05 else 0) + flare * t ** 1.3 + w + (out(math.degrees(th), t) if out else 0.0)
                V.append([c[0] * (1 - t) + self.axis(z0)[0] * t + math.sin(th) * r, c[1] - math.cos(th) * r, z])
                uv.append((th * uvr, z))
        F = [[i * n + j, (i + 1) * n + j, (i + 1) * n + (j + 1) % n, i * n + (j + 1) % n] for i in range(rows) for j in range(cols)]
        V = np.array(V)
        if sim:
            pin = np.array([1.0 if i < pinrows else 0.0 for i in range(rows + 1) for _ in range(n)])
            V = self.settle(V, F, pin, frames=frames, grow=grow, stiff=stiff, over=over, bend=bend, gap=gap)
        if lay:                                  # over plate: whatever still pokes through lifts the cloth
            under = self.tree(self.hard)
            for _ in range(3):
                for i, p in enumerate(V):
                    c = np.array([*self.axis(p[2]), p[2]])
                    d = p - c
                    q = np.linalg.norm(d)
                    d /= q
                    hit = under.ray_cast(Vector(c + d * (q + 0.07)), Vector(-d), 0.13)[0]
                    if hit is not None and q < np.linalg.norm(np.array(hit) - c) + 0.012:
                        V[i] = np.array(hit) + d * 0.012
                V = relax(V, F, 1)
        fuv = [[(uv[v][0] + (2 * math.pi * uvr if full and v % n == 0 and f[0] % n == n - 1 else 0), uv[v][1]) for v in f] for f in F]
        o = mesh("tubecloth", V, F, mat, uv=fuv, thick=thick, sub=1)
        if trim:
            e = [rows * n + j for j in range(n)]
            if full:
                tube(V[e], trim_r, trim, closed=True)
            else:
                e = [i * n for i in range(rows + 1)] + e[1:] + [i * n + n - 1 for i in range(rows - 1, -1, -1)]
                tube(V[e], trim_r, trim)
        return o

    def belt(self, mat, z=None, h=0.05, ease=0.02, thick=0.006, buckle=None, tilt=0.0):
        z = z or self.z("belt")
        V, F, n = [], [], 72
        for up, tuck in ((-0.46, 0.5 * ease), (-0.5, 0.002), (-0.44, 0.0), (0.44, 0.0), (0.5, 0.002), (0.46, 0.35 * ease), (0.46, ease + 0.012)):      # its top closes on the body
            for j in range(n):
                th = 2 * math.pi * j / n
                V.append(self.sup(z, th, ease=ease - tuck) + [0, 0, up * h + 0.25 * tuck * (up > 0) + tilt * math.sin(th)])
        F = [[i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j] for i in range(6) for j in range(n)]
        o = mesh("belt", V, F, mat, uv=[[(0.2 * k / n, 0) for k in f] for f in F], thick=thick, sub=1, bevel=0)
        if buckle:
            c = self.sup(z, 0, ease=ease + thick + 0.004)
            r = h * 0.72
            P = [c + np.array([math.cos(a) * r, 0, math.sin(a) * r * 0.9]) for a in np.linspace(0, 2 * math.pi, 25)[:-1]]
            tube(P, 0.006, buckle, closed=True)
            tube([c + [-r, 0.002, 0], c + [r * 0.6, -0.004, 0]], 0.004, buckle)
        self.hard.append(o)
        return o

    def boots(self, mat, top=1.45, ease=0.012, cuff=None, sole=None, trim=None):
        for s in "lr":
            p = self.region("leg" + s, top, 9)
            k = lambda q, V, N: np.stack([V[:, 0], V[:, 1], np.maximum(V[:, 2], 0.004)], 1) + N * (np.clip((1.7 - q["leg"]) * 0.03, 0, 0.012))[:, None]
            self.shell(p, ease, mat, soft=2, shape=k, trim=trim, trim_r=0.006, dense=1, fold=0.0012)
            if cuff:
                q = self.region("leg" + s, top - 0.02, top + 0.2)
                self.shell(q, lambda x: ease + 0.012 + np.clip((top + 0.18 - x["leg"]) * 0.05, 0, 0.012), cuff, soft=3, thick=0.006)
            f = self.region("leg" + s, 2.0, 9)
            f = clip(f, lambda q: 0.035 - (q["pos"][:, 2] - q["pos"][:, 2].min()))
            V = f["pos"] + normals(f["pos"], f["faces"]) * (ease + 0.006)
            V[:, 2] = np.where(V[:, 2] < 0.022, -0.004, 0.014)
            mesh("sole", V, f["faces"], sole or leather((0.13, 0.1, 0.08)), sub=1, thick=0.004)

    def gloves(self, mat, off=0.0035):
        p = self.b.patch("body")
        p.pop("tc")
        for s in (1, -1):
            q = clip(p, lambda q: q["w_hand"] - 0.45)
            q = clip(q, lambda q: q["rest"][:, 0] * s)
            V = q["pos"] + normals(q["pos"], q["faces"]) * off
            mesh("glove", V, q["faces"], mat, uv=self.uv(q), sub=1)

    # -- plates
    def limb(self, s, a, b, t):
        A, B = self.H[a + s], self.H[b + s]
        return A + (B - A) * t, unit(B - A)

    def plate(self, part, a, b, mat, off=0.016, trim=None, ridge=0.012, front=None, flare=0.0, trim_r=0.004, soft=8):
        """A limb plate (vambrace, greave, cuisse): the suit's run a..b, held out, ridged along its front."""
        s = part[-1]
        p = self.region(part, a, b)
        t = part[:-1]
        ax = ("upperarm_", "lowerarm_", "hand_") if t == "arm" else ("thigh_", "calf_", "foot_")
        A, d = self.limb(s, ax[0] if a < 0.9 else ax[1], ax[1] if a < 0.9 else ax[2], 0.0)
        f = np.array(front if front is not None else (0, -1, 0.0))
        f = unit(f - d * (f @ d))

        def shape(q, V, N):
            r = V - A
            r = r - np.outer(r @ d, d)
            u = r / np.maximum(np.linalg.norm(r, axis=1, keepdims=True), 1e-6)
            k = np.clip(u @ f, 0, 1) ** 8
            x = (q[t] - a) / (b - a)
            return V + np.outer(k * ridge, f) + u * (flare * np.clip(1 - x * 3.2, 0, 1) ** 1.5)[:, None]
        return self.shell(p, off, mat, soft=soft, trim=trim, trim_r=trim_r, shape=shape, dense=1, thick=0.004)

    def dome(self, c, pole, rad, mat, cap=78, trim=None, trim_r=0.005, up=None, edge=None, ridge=0.0, thick=0.005, lift=None, n=40, m=12, ribs=0):
        """A bowed plate: a cap of an ellipsoid about `pole` (rad: across, along, height); edge(phi) scales its reach, ridge lifts a keel."""
        pole = unit(pole)
        e1 = unit(np.array(up if up is not None else (0, 1.0, 0)) - pole * (np.array(up if up is not None else (0, 1.0, 0)) @ pole))
        e2 = np.cross(pole, e1)
        V, uv = [], []
        for i in range(m + 1):
            for j in range(n):
                ph = 2 * math.pi * j / n
                a = math.radians(cap) * i / m * (edge(ph) if edge else 1.0)
                k = 1 + ridge * (math.exp(-(math.sin(ph) * math.sin(a) / 0.16) ** 2))
                q = e1 * math.sin(a) * math.cos(ph) * rad[0] + e2 * math.sin(a) * math.sin(ph) * rad[1] + pole * math.cos(a) * rad[2]
                if ribs:
                    k *= 1 + 0.10 * (i / m) ** 0.5 * (abs(math.cos(ph * ribs / 2)) - 0.5)
                q = q * k
                if lift:
                    q = q + lift(ph, i / m)
                V.append(np.array(c) + q)
                uv.append((math.sin(a) * math.cos(ph) * rad[0], math.sin(a) * math.sin(ph) * rad[1]))
        F = [[i * n + j, (i + 1) * n + j, (i + 1) * n + (j + 1) % n, i * n + (j + 1) % n] for i in range(m) for j in range(n)]
        o = mesh("dome", V, F, mat, uv=uv, thick=thick, sub=1)
        rim = np.array(V[m * n:])
        if trim:
            tube(rim, trim_r, trim, closed=True)
        self.hard.append(o)
        return np.array(V).reshape(m + 1, n, 3)

    def band(self, c, axis, face, r0, r1, h, span, mat, trim=None, trim_r=0.004, bow=0.01, point=0.0, thick=0.004, n=28, squash=1.0):
        """A curved strip round `axis`, centred on the direction `face`: lames, tassets, hoops. point drops its middle."""
        axis = unit(axis)
        f = unit(np.array(face) - axis * (np.array(face) @ axis))
        g = np.cross(axis, f)
        V, uv, m = [], [], 6
        for i in range(m + 1):
            t = i / m
            for j in range(n + 1):
                ph = math.radians(span) * (2 * j / n - 1)
                r = r0 + (r1 - r0) * t + bow * math.sin(math.pi * t)
                drop = point * (1 - abs(2 * j / n - 1)) * t
                V.append(np.array(c) + axis * (h * t + drop) + (f * math.cos(ph) + g * math.sin(ph) * squash) * r)
                uv.append((ph * r0, h * t + drop))
        F = [[i * (n + 1) + j, i * (n + 1) + j + 1, (i + 1) * (n + 1) + j + 1, (i + 1) * (n + 1) + j] for i in range(m) for j in range(n)]
        o = mesh("band", V, F, mat, uv=uv, thick=thick, sub=1)
        V = np.array(V).reshape(m + 1, n + 1, 3)
        if trim:
            tube(np.concatenate([V[:, 0], V[-1, 1:], V[-2::-1, -1], V[0, -2:0:-1]]), trim_r, trim, closed=True)
        self.hard.append(o)
        return V

    def breastplate(self, mat, trim=None, off=0.024, bottom=1.12, ridge=0.022, trim_r=0.005, back=True, neck=1.47, wide=0.16):
        k = self.b.height / 1.83
        p = self.region("torso", bottom, 1.6, 0.6, neck=lambda q: neck * k + 0.35 * np.abs(q["rest"][:, 0]) ** 1.25 - q["rest"][:, 2] + np.where(q["rest"][:, 1] > 0.0, 0.05, 0))
        p = clip(p, lambda q: wide * k + 0.02 - np.abs(q["rest"][:, 0]) + 0.25 * np.clip(1.32 * k - q["rest"][:, 2], 0, 1))
        p = clip(p, lambda q: 0.42 - q["w_arm"])

        def shape(q, V, N):
            x = q["rest"][:, 0]
            fr = np.clip(-N[:, 1], 0, 1)
            z = q["rest"][:, 2] / k
            V = V + np.outer(np.exp(-(x / 0.05) ** 2) * fr * ridge, (0, -1.0, 0))
            return V + np.outer(fr * 0.014 * np.exp(-((z - 1.32) / 0.09) ** 2), (0, -1.0, 0))
        return self.shell(p, off, mat, soft=14, trim=trim, trim_r=trim_r, shape=shape, dense=1, thick=0.005)

    def pauldron(self, mat, s="lr", size=1.0, lames=2, trim=None, trim_r=0.005, spikes=0, flange=0.0, ridge=0.06, lift=0.0, spike_mat=None, tiers=1, edge=None, gem=None, ribs=0):
        for q in s:
            sd = self.side(q)
            J = self.H["upperarm_" + q]
            A = unit(self.H["lowerarm_" + q] - J)
            O = np.array([sd, 0, 0.0])
            pole = unit(O * (0.62 - 0.25 * lift) + U * (0.85 + 0.3 * lift))
            r = 0.098 * (0.72 + 0.28 * size) if size < 1 else 0.098 * size ** 0.9
            c = J + np.array([sd * (-0.012 + 0.03 * (size - 1)), 0.0, -0.016 + 0.035 * (size - 1) + 0.05 * lift])
            for k in range(lames, 0, -1):
                cc = J + A * (0.035 + 0.05 * (k - 1) * size ** 0.5)
                self.band(cc, A, O + U * 0.2, r * (0.84 - 0.05 * k), r * (0.93 - 0.05 * k), 0.062 * size ** 0.5, 100, mat, trim=trim, trim_r=trim_r * 0.8, point=0.012)
            for t in range(tiers):
                f = 1 - 0.23 * t
                rim = self.dome(c + pole * (0.034 * size * t), pole, (r * 1.08 * f, r * 1.12 * f, r * 0.92 * f), mat, cap=80 - 6 * t, trim=trim, trim_r=trim_r,
                                up=(0, 1, 0) if ridge == 0 else unit(np.cross(pole, (0, 1.0, 0))), ridge=ridge, edge=edge, ribs=ribs, n=ribs * 6 if ribs else 40,
                                lift=(lambda ph, u: U * flange * max(0.0, -math.cos(ph)) ** 1.5 * u ** 3) if flange else None)
                for i in range(spikes):
                    a = (i - (spikes - 1) / 2) * 0.62
                    d = unit(pole * 0.8 + O * 0.75 + np.array([0, math.sin(a) * 1.0, 0.1 + 0.3 * (1 - t)]))
                    b = c + pole * (0.034 * size * t) + d * r * 0.86 * f
                    L = r * (1.05 - 0.22 * abs(i - (spikes - 1) / 2)) * (1 - 0.12 * t)
                    horn([b, b + d * L * 0.55 + U * L * 0.1, b + d * L * 0.85 + U * L * 0.5], r * 0.17, spike_mat or mat, rings=False)
            if gem:
                ball(c + unit(O + U * 0.7 - np.array([0, 0.9, 0])) * r * 1.0, 0.017, gem)

    def tassets(self, mat, trim=None, z=None, long=0.2, at=(-46, 46), span=30, rows=2, ease=0.03, point=0.03):
        z = z or self.z("belt") - 0.02
        for a in at:
            th = math.radians(a)
            d = np.array([math.sin(th), -math.cos(th), 0])
            for k in range(rows - 1, -1, -1):
                h = long / rows
                q = self.sup(z - h * (k + 0.6), th, ease=ease + 0.006 * (rows - k))
                c = q - d * 0.13
                c[2] = z - h * k
                self.band(c, (d[0] * 0.10, d[1] * 0.16, -1), d, 0.13, 0.135, h * 1.18, span * 1.5, mat, trim=trim, point=point if k == rows - 1 else 0.008, bow=0.006)

    def gorget(self, mat, trim=None, h=0.07, flare=0.03, trim_r=0.004):
        c, d = self.H["neck_01"], unit(self.H["head"] - self.H["neck_01"])
        V, F, n = [], [], 40
        for i in range(6):
            t = i / 5
            for j in range(n):
                a = 2 * math.pi * j / n
                r = 0.079 + flare * (1 - t) ** 1.6 + 0.012 * t ** 2
                V.append(c + d * (-0.035 + h * t + 0.012 * math.cos(a) * t) + np.array([math.sin(a) * r * 1.02, -math.cos(a) * r * 1.0, 0]) + [0, -0.008, 0])
        F = [[i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j] for i in range(5) for j in range(n)]
        self.hard.append(mesh("gorget", V, F, mat, uv=[(0.08 * (k % n) * 6.28 / n, 0.014 * (k // n)) for k in range(len(V))], thick=0.004))
        if trim:
            tube(V[-n:], trim_r, trim, closed=True)

    # -- head
    def skull(self):
        """Centre and half-sizes of the skull, posed."""
        p = self.b.patch("body")
        z0 = (self.eye_l[2] + self.eye_r[2]) / 2
        q = p["pos"][(p["w_head"] > 0.8) & (p["pos"][:, 2] > z0 + 0.02)]
        lo, hi = q.min(0), q.max(0)
        c = (lo + hi) / 2
        c[2] = z0 + 0.012
        return c, np.array([(hi[0] - lo[0]) / 2, (hi[1] - lo[1]) / 2, hi[2] - c[2]])

    def helm(self, mat, trim=None, brim=None, cheeks=0.0, nasal=False, crest=None, crest_mat=None, neck=0.0, point=0.0, grow=0.014, ridge=0.05, trim_r=0.004, mask=False, brow=0.026, wrap=0.0):
        """A skull cap down to the brow: brim (width, droop), cheek plates (length), a nasal bar, a neck guard, a crest."""
        c, h = self.skull()
        r = h + grow
        n, m, V, uv = 48, 14, [], []

        def low(ph):        # how far below the skull's middle the rim reaches: 0 front, pi back
            return -brow * 0.5 * (1 + math.cos(ph)) + (0.045 + neck) * 0.5 * (1 - math.cos(ph))
        for i in range(m + 1):
            for j in range(n):
                ph = 2 * math.pi * j / n
                zl = -low(ph)
                t = i / m
                a = t * math.pi / 2
                k = 1 + ridge * math.exp(-(math.sin(ph) / 0.12) ** 2) * math.sin(a) ** 0.3
                z = math.cos(a) * (r[2] - zl) + zl + point * (1 - t) ** 3
                s = math.sqrt(max(0.0, 1 - (max(z, 0) / (r[2] + point)) ** 2)) if point == 0 else math.sin(a) ** 0.85
                V.append(c + [math.sin(ph) * r[0] * s * k, -math.cos(ph) * r[1] * s * k * (1.02 if math.cos(ph) > 0 else 1.0 + neck * 0.8 * t ** 6), z])
                uv.append((ph * 0.09, z))
        F = [[i * n + j, (i + 1) * n + j, (i + 1) * n + (j + 1) % n, i * n + (j + 1) % n] for i in range(m) for j in range(n)]
        self.hard.append(mesh("helm", V, F, mat, uv=uv, thick=0.004, sub=1))
        rim = np.array(V[m * n:])
        if trim:
            tube(rim, trim_r, trim, closed=True)
        if brim:
            w, droop = brim
            o2 = np.array([p + unit([p[0] - c[0], p[1] - c[1], 0]) * w + [0, 0, -droop] for p in rim])
            md = (rim + o2) / 2 + [0, 0, droop * 0.18]
            mesh("brim", np.concatenate([rim, md, o2]), [[k * n + j, (k + 1) * n + j, (k + 1) * n + (j + 1) % n, k * n + (j + 1) % n] for k in range(2) for j in range(n)], mat, uv=[(0.01 * i, 0) for i in range(3 * n)], thick=0.003)
            if trim:
                tube(o2, trim_r, trim, closed=True)
        if nasal or mask:
            top = c + [0, -r[1] * 1.05, brow]
            L = 0.075 if nasal else 0.05
            for x0, x1, zz in ([(0.011, 0.014, L)] if not mask else []):
                P = [top + [-x0, 0, 0], top + [x0, 0, 0], top + [x1, -0.012, -L], top + [-x1, -0.012, -L]]
                mesh("nasal", P, [[0, 1, 2, 3]], mat, uv=[(0, 0)] * 4, thick=0.006, sub=0, bevel=0.002)
        if mask:      # a face plate with eye slots
            self._mask(mat, trim, c, r, brow)
        if cheeks:
            for s in (1, -1):
                W, n1, m1 = [], 10, 8
                for i in range(m1 + 1):
                    t = i / m1
                    for j in range(n1 + 1):
                        a = math.radians(48 + 62 * j / n1 - (6 + wrap) * t * (1 - j / n1) + 18 * t * (j / n1) * -1)
                        rr = 1.06 - 0.10 * t ** 2
                        W.append(c + [s * math.sin(a) * r[0] * rr, -math.cos(a) * r[1] * rr, brow * 0.6 - 0.02 - (cheeks + 0.02) * t * (0.75 + 0.25 * math.sin(math.pi * (1 - j / n1) ** 0.7))])
                G = [[i * (n1 + 1) + j, i * (n1 + 1) + j + 1, (i + 1) * (n1 + 1) + j + 1, (i + 1) * (n1 + 1) + j] for i in range(m1) for j in range(n1)]
                self.hard.append(mesh("cheek", W, G, mat, uv=[(0.01 * k, 0) for k in range(len(W))], thick=0.004))
                if trim:
                    for lp in loops(G):
                        tube(np.array(W)[lp], trim_r * 0.8, trim, closed=True)
        self.crown = (c, r)
        if crest:
            self.crest(crest, crest_mat or mat, c, r, trim)

    def _mask(self, mat, trim, c, r, brow):
        W, n1, m1 = [], 28, 14
        for i in range(m1 + 1):
            t = i / m1
            for j in range(n1 + 1):
                a = math.radians(-74 + 148 * j / n1)
                x = math.sin(a)
                z = brow - 0.005 - 0.145 * t
                jaw = 1.09 - 0.16 * t ** 2.2
                nose = 0.022 * math.exp(-(x / 0.16) ** 2) * math.exp(-((t - 0.45) / 0.26) ** 2)
                W.append(c + [x * r[0] * jaw, -math.cos(a) * r[1] * (jaw + 0.02) - nose, z])
        F = []
        for i in range(m1):
            for j in range(n1):
                x, t = (j + 0.5) / n1 * 2 - 1, (i + 0.5) / m1
                if 0.14 < abs(x) < 0.5 and 0.2 < t < 0.32:
                    continue
                F.append([i * (n1 + 1) + j, i * (n1 + 1) + j + 1, (i + 1) * (n1 + 1) + j + 1, (i + 1) * (n1 + 1) + j])
        self.hard.append(mesh("mask", W, F, mat, uv=[(0.012 * (k % (n1 + 1)), 0.011 * (k // (n1 + 1))) for k in range(len(W))], thick=0.004))
        if trim:
            for lp in loops(F):
                tube(np.array(W)[lp], 0.0025 if len(lp) < 24 else 0.004, trim, closed=True)

    def crest(self, kind, mat, c, r, trim=None):
        if kind == "fin":
            P = [c + [0, -math.sin(a) * (r[1] + 0.004), math.cos(a) * (r[2] + 0.004)] for a in np.linspace(1.05, -1.5, 20)]
            Q = [c + [0, -math.sin(a) * (r[1] + 0.02 + 0.05 * math.sin((1.05 - a) / 2.55 * math.pi) ** 0.8), math.cos(a) * (r[2] + 0.02 + 0.055 * math.sin((1.05 - a) / 2.55 * math.pi) ** 0.8)] for a in np.linspace(1.05, -1.5, 20)]
            mesh("fin", P + Q, [[i, i + 1, 21 + i, 20 + i] for i in range(19)], mat, uv=[(0.01 * i, 0) for i in range(40)], thick=0.006, sub=1, out=0)
            if trim:
                tube(Q, 0.004, trim)
        elif kind == "plume":
            pts = [c + [0, -math.sin(a) * (r[1] + 0.012), math.cos(a) * (r[2] + 0.012)] for a in np.linspace(0.75, -1.4, 40)]
            rnd = random.Random(3)
            roots, dirs = [], []
            for p in pts:
                for _ in range(60):
                    roots.append(p + [rnd.uniform(-0.006, 0.006), 0, 0])
                    dirs.append(unit(p - c + [rnd.uniform(-0.02, 0.02), 0.02, 0.02]))
            self.strands(roots, dirs, 0.17, mat, grav=0.10, spread=0.06, r=0.0016)
        elif kind == "horns":
            for s in (1, -1):
                b = c + [s * r[0] * 0.86, -0.01, r[2] * 0.45]
                horn([b, b + [s * 0.09, -0.01, 0.015], b + [s * 0.155, -0.03, 0.09], b + [s * 0.14, -0.05, 0.2]], 0.026, mat)
        elif kind == "great horns":
            for s in (1, -1):
                b = c + [s * r[0] * 0.86, 0.0, r[2] * 0.4]
                horn([b, b + [s * 0.14, 0.03, 0.0], b + [s * 0.25, 0.0, 0.11], b + [s * 0.24, -0.06, 0.27], b + [s * 0.16, -0.10, 0.37]], 0.04, mat, n=40)
        elif kind == "wings":           # a gull's wings, swept back off the temples
            for s in (1, -1):
                b = c + [s * (r[0] + 0.008), -0.005, 0.02]
                for k in range(6):
                    L = 0.21 - 0.022 * k
                    a = 1.15 - 0.17 * k
                    d = np.array([s * 0.25, math.cos(a), math.sin(a)])
                    P = spline([b + [0, 0.008 * k, -0.006 * k], b + d * L * 0.55 + [s * 0.02, 0, 0.01], b + d * L + [s * 0.012, 0.015, 0]], 12)
                    w = np.cross(unit(d), [1.0, 0, 0]) * 0.016
                    V = [p + w * (math.sin(math.pi * min(1, 0.25 + 0.85 * i / 11)) ** 0.6) * k2 for k2 in (1, -1) for i, p in enumerate(P)]
                    mesh("feather", V, [[i, i + 1, 13 + i, 12 + i] for i in range(11)], mat, uv=[(0.01 * i, 0) for i in range(24)], thick=0.004, sub=1, out=0)

    def hood(self, mat, peak=0.04, deep=0.05, ease=0.024, trim=None, drop=0.19, mantle=True, trim_r=0.004):
        c, h = self.skull()
        V, n, m = [], 34, 12
        for i in range(m + 1):
            s = i / m
            y = -h[1] - deep + (2 * h[1] + deep + 0.045) * s
            g = math.sqrt(max(0.0, 1 - max(0.0, (s - 0.42) / 0.60) ** 2.6))
            for j in range(n + 1):
                a = math.radians(-58 + 296 * j / n)
                rx = (h[0] + ease + 0.012) * g
                up = math.sin(a) > 0
                rz = (h[2] + ease + (peak * (1 - s) ** 0.6 + 0.012) * max(0, math.sin(a)) ** 3 if up else drop) * (g if up else 1)
                x = math.cos(a) * rx * (1.0 if up else 1 + 0.02 * abs(math.sin(a)))
                V.append(c + [x, y + (0.05 * (-math.sin(a)) if not up else 0.0) + (0.035 * (1 - s) if up else 0.02), math.sin(a) * rz])
        F = [[i * (n + 1) + j, i * (n + 1) + j + 1, (i + 1) * (n + 1) + j + 1, (i + 1) * (n + 1) + j] for i in range(m) for j in range(n)]
        V = relax(np.array(V), F, 2)
        o = mesh("hood", V, F, mat, uv=[(0.01 * (k % (n + 1)), 0.02 * (k // (n + 1))) for k in range(len(V))], thick=0.006, sub=2)
        if trim:
            tube(V[:n + 1], trim_r, trim)
        if mantle:
            self.mantle(mat, z1=1.36, trim=trim)
        return o

    def mantle(self, mat, z1=1.36, z0=1.60, trim=None, ease=0.024, a=(-180, 180), flare=0.035, over=False, hem=None):
        k = self.b.height / 1.83
        return self.tubecloth(mat, z0 * k, z1 * k, a[0], a[1], ease=ease, flare=flare, folds=6, amp=0.008, rows=14, cols=80, pinrows=2, arms=0.45, trim=trim, grow=0.03, frames=22, hem=hem, thick=0.006, over=self.hard if over else (), lay=over)

    def cape(self, mat, z1=0.35, spread=78, trim=None, flare=0.16, z0=1.55, seed=2, over=True, folds=6, amp=0.03, hem=None, trim_r=0.005, ease=0.03):
        k = self.b.height / 1.83
        return self.tubecloth(mat, z0 * k, z1 * k, 180 - spread, 180 + spread, ease=ease, flare=flare, folds=folds, amp=amp, rows=34, cols=60, pinrows=3, arms=0.35,
                              trim=trim, grow=0.02, frames=30, seed=seed, over=self.hard if over else (), trim_r=trim_r, hem=hem, stiff=15)

    # -- hair
    def strands(self, roots, dirs, L, mat, grav=0.3, spread=0.12, steps=10, r=0.0008, comb=None, hug=0.004, wave=0.0, vary=0.25, seed=5, fan=None):
        """Hair as real strands: each grows along its direction, bends to `comb` and down, and slides over what it touches."""
        rnd = np.random.default_rng(seed)
        n = len(roots)
        P = np.array(roots, float)
        D = np.array(dirs, float) + rnd.normal(0, spread, (n, 3))
        D /= np.linalg.norm(D, axis=1, keepdims=True)
        ln = (np.array(L) if hasattr(L, "__len__") else L) * (1 - vary * rnd.random(n))
        out = [P.copy()]
        clump = rnd.integers(0, max(1, n // 26), n)
        bias = rnd.normal(0, 1, (n // 26 + 1, 3))[clump]
        turn = rnd.uniform(0, 6.28, n // 26 + 1)[clump] + rnd.normal(0, 0.5, n)
        for i in range(steps):
            D = D * (1 - grav * 0.5) + np.array([0, 0, -grav]) + (comb(P, i / steps) if comb else 0) + bias * spread * 0.35
            if wave:
                D = D + bias * wave * np.sin(i * 0.9 + turn)[:, None]
            D /= np.linalg.norm(D, axis=1, keepdims=True)
            P = P + D * (ln / steps)[:, None]
            if hug:
                for j in range(n):
                    q, nn, _, d = self.bvh.find_nearest(Vector(P[j]), 0.06)
                    if q is not None:
                        v = np.array(P[j]) - np.array(q)
                        side = float(v @ np.array(nn))
                        if side < hug:
                            P[j] = np.array(q) + np.array(nn) * hug
            out.append(P.copy())
        C = bpy.data.hair_curves.new("hair")
        C.add_curves([steps + 1] * n)
        co = np.stack(out, 1).reshape(-1)
        C.attributes["position"].data.foreach_set("vector", co.astype(np.float32))
        t = np.linspace(0, 1, steps + 1)
        rad = np.tile(r * (1 - 0.7 * t ** 2), n)
        a = C.attributes.get("radius") or C.attributes.new("radius", "FLOAT", "POINT")
        a.data.foreach_set("value", rad.astype(np.float32))
        C.materials.append(mat)
        o = bpy.data.objects.new("hair", C)
        bpy.context.scene.collection.objects.link(o)
        return o

    def scalp(self, n, where, seed=1):
        """n points on the head's skin where where(x, y, z from the eyes' middle) is true, with their normals."""
        p = self.b.patch("body")
        e = (self.eye_l + self.eye_r) / 2
        T = []
        for f in p["faces"]:
            if (p["w_head"][f] > 0.45).all():
                q = p["pos"][f].mean(0) - e
                if where(*q):
                    a = p["pos"][f]
                    T.append((a, np.linalg.norm(np.cross(a[1] - a[0], a[2] - a[0])) + np.linalg.norm(np.cross(a[2] - a[0], a[3 % len(a)] - a[0]))))
        rnd = np.random.default_rng(seed)
        w = np.array([t[1] for t in T])
        P, N = [], []
        for i in rnd.choice(len(T), n, p=w / w.sum()):
            a = T[i][0]
            u, v = rnd.random(2)
            P.append((a[0] * (1 - u) + a[1] * u) * (1 - v) + (a[3 % len(a)] * (1 - u) + a[2] * u) * v)
            N.append(unit(np.cross(a[1] - a[0], a[2] - a[0])))
        return np.array(P), np.array(N)

    @staticmethod
    def crown_zone(x, y, z):
        """The hairline: above the brow, round the ears, down the nape."""
        ax = abs(x)
        front = 0.066 - 0.95 * max(0.0, ax - 0.047) + 0.004 * math.sin(x * 420) * math.sin(x * 171 + 1)
        if y < 0.02:
            return z > front
        if y < 0.075:
            return z > front - (y - 0.02) * 0.4 and not (ax > 0.07 and z < 0.02 and y < 0.11)
        if y < 0.105:
            return z > 0.02
        return z > -0.055

    def hair(self, style, rgb, n=10500):
        m = hair_mat(rgb)
        P, N = self.scalp(n, self.crown_zone)
        c, h = self.skull()
        back = np.array([0, 1.0, 0])
        if style == "cropped":
            self.strands(P, N * 0.35 + [0, -0.25, 0.15], 0.018, m, grav=0.1, spread=0.25, steps=4, hug=0.003)
        elif style == "swept":
            self.strands(P, N * 0.6 + back * 0.9 + U * 0.25, 0.085, m, grav=0.16, spread=0.12, comb=lambda q, t: back * 0.35)
        elif style in ("long", "braids", "wild"):
            fore = np.clip((0.01 - (P[:, 1] - self.eye_l[1])) / 0.05 + 1.2, 0, 1)
            part = np.stack([np.sign(P[:, 0] + 1e-6) * 0.7, 0.35 + 1.5 * fore, np.full(n, 0.12)], 1)
            ey = self.eye_l[1]

            def aside(q, t):          # off the face: back past the temples, out from the cheeks
                f = np.clip((ey + 0.055 - q[:, 1]) / 0.05, 0, 1) * (np.abs(q[:, 0]) < 0.12)
                return np.stack([np.sign(q[:, 0] + 1e-6) * 0.5 * f, 1.1 * f, 0 * f], 1)
            L = {"long": 0.42, "braids": 0.36, "wild": 0.36}[style]
            self.strands(P, N * (0.5 if style != "wild" else 1.0) + part, L, m, grav=0.55 if style != "wild" else 0.3, spread=0.06 if style != "wild" else 0.22, steps=16, wave=0.11 if style == "long" else 0.12, hug=0.007, comb=aside)
        elif style == "tail":
            k = c + [0, h[1] * 0.92, h[2] * 0.55]
            self.strands(P, N * 0.35 + (k - P) * 9, 0.15, m, grav=0.02, spread=0.05, comb=lambda q, t: (k - q) * 4.5, steps=9, vary=0.05)
            rnd = np.random.default_rng(3)
            R = k + rnd.normal(0, 0.010, (1400, 3))
            self.strands(R, np.tile(back * 0.9 + U * 0.5, (1400, 1)), 0.34, m, grav=0.3, spread=0.08, steps=14, hug=0.01)
            tube([k + [math.cos(a) * 0.016, 0.008, math.sin(a) * 0.016] for a in np.linspace(0, 6.28, 14)], 0.005, leather((0.25, 0.16, 0.1)))
        elif style == "topknot":
            k = c + [0, 0.02, h[2] + 0.012]
            self.strands(P, N * 0.3 + (k - P) * 9, 0.14, m, grav=0.0, spread=0.04, comb=lambda q, t: (k - q) * 5, steps=9, vary=0.05)
            self.strands(k + np.random.default_rng(3).normal(0, 0.010, (1500, 3)), np.tile(U * 1.0 + back * 0.4, (1500, 1)), 0.07, m, grav=0.0, spread=0.35, steps=10, comb=lambda q, t: (k + U * 0.022 - q) * 16)
            tube([k + [math.cos(a) * 0.015, math.sin(a) * 0.015, 0.008] for a in np.linspace(0, 6.28, 14)], 0.0045, leather((0.3, 0.12, 0.09)))
        elif style == "crop side":
            top = np.abs(P[:, 0]) < 0.042
            self.strands(P[~top], N[~top] * 0.3 + [0, 0.2, 0], 0.007, m, grav=0.1, spread=0.2, steps=3)
            self.strands(P[top], N[top] * 0.7 + back * 0.6, 0.12, m, grav=0.12, spread=0.1, comb=lambda q, t: back * 0.25)

    def brows(self, rgb):
        P, N = [], []
        for e in (self.eye_l, self.eye_r):
            s = 1 if e[0] > (self.eye_l[0] + self.eye_r[0]) / 2 else -1
            for t in np.linspace(-0.015, 0.023, 60):
                for dz in (0, 0.002) if t < 0.012 else (0,):
                    q, nn, _, _ = self.bvh.find_nearest(Vector(e + [s * t, -0.02, 0.0205 + dz - 0.12 * max(0, t - 0.01) + 0.1 * min(0, t)]))
                    P.append(np.array(q))
                    N.append(np.array(nn) * 0.3 + [s * 1.0, 0, 0.25])
        self.strands(P, N, 0.0085, hair_mat(rgb), grav=0.0, spread=0.12, steps=3, r=0.00045, hug=0.0006)

    def beard(self, style, rgb, n=4600):
        def zone(x, y, z):
            ax = abs(x)
            lip = -0.054 < z < -0.043 and ax < 0.024 and y < 0.02
            chin = z < -0.074 + 0.0 * ax and y < 0.075 and z > -0.145
            jaw = z < -0.040 - 0.9 * max(0, 0.066 - ax) and ax > 0.040 and y < 0.072
            mouth = -0.077 < z < -0.054 and ax < 0.029
            return (lip or chin or jaw) and not mouth if style != "moustache" else lip
        P, N = self.scalp(n if style != "moustache" else 700, zone)
        m = hair_mat(rgb)
        e = (self.eye_l + self.eye_r) / 2
        near = np.clip((P[:, 2] - e[2] + 0.078) / 0.03, 0, 1) * np.clip(1.4 - np.abs(P[:, 0] - e[0]) / 0.03, 0, 1)
        side = np.clip((P[:, 1] - e[1] - 0.02) / 0.05, 0, 1)
        cut = np.maximum(1 - 0.8 * near - 0.6 * side, 0.16)       # short on the lip and up the cheeks, long on the chin
        if style == "stubble":
            self.strands(P, N * 0.6 + [0, 0, -0.4], 0.006, m, grav=0.1, spread=0.2, steps=2, r=0.0007, hug=0.0005)
        elif style == "short":
            self.strands(P, N * 0.6 + [0, -0.1, -0.7], 0.024 * cut, m, grav=0.25, spread=0.14, steps=5, r=0.0009, hug=0.002)
        elif style == "moustache":
            self.strands(P, N * 0.5 + np.stack([np.sign(P[:, 0]) * 1.0, 0 * P[:, 0], -0.4 + 0 * P[:, 0]], 1), 0.05, m, grav=0.3, spread=0.1, steps=6, hug=0.003)
        else:
            self.strands(P, N * 0.6 + [0, -0.15, -0.8], (0.24 if style == "great" else 0.13) * cut, m, grav=0.35, spread=0.09, steps=12, hug=0.006, comb=lambda q, t: np.stack([-q[:, 0] * 2.2, 0 * q[:, 0] - 0.06, 0 * q[:, 0]], 1))

    def fur(self, rgb, z=1.50, width=0.075, L=0.06, n=5200, a=(-180, 180), ease=0.035, tips=None, puff=1.0):
        """A fur collar over the shoulders."""
        k = self.b.height / 1.83
        rnd = np.random.default_rng(4)
        P, D = [], []
        for _ in range(n):
            th = math.radians(rnd.uniform(*a))
            t = rnd.random()
            q = self.sup((z + 0.05 - width * t) * k, th, arms=0.3, ease=ease * (0.35 + 0.65 * math.sin(math.pi * t)))
            d = np.array([math.sin(th), -math.cos(th), 0])
            P.append(q)
            D.append(d * 0.8 * puff + U * (0.55 - 1.1 * t))
        self.strands(P, D, L, hair_mat(rgb), grav=0.22, spread=0.22, steps=6, r=0.0016, hug=0.01)

    # -- things carried
    def held(self, V, tilt=(0, 0, 0)):
        """Moves points made round the grip (z up the blade, y the edge that leads) into the right fist."""
        g = self.b.palm["r"]
        z = unit(g["axis"] + np.array(tilt))
        y = rot(z, math.radians(68)) @ unit(g["dir"] - z * (g["dir"] @ z))      # the flat turned to the viewer
        M = np.stack([np.cross(y, z), y, z], 1)
        return g["at"] + np.asarray(V, float) @ M.T

    def sword(self, mat, L=0.8, w=0.05, kind="straight", guard=0.18, hilt=None, grip=None, tilt=(-0.1, 0, 0), t=0.009, hand=0.2, pommel=0.022, edge=None, fuller=None, gem=None):
        hilt, grip = hilt or mat, grip or leather((0.2, 0.13, 0.09))
        n, S = 44, []
        for i in range(n + 1):
            u = i / n
            z = 0.06 + L * u
            hw = w / 2 * (1 - 0.28 * u) * min(1.0, ((1 - u) / 0.11 + 0.02) ** 0.7)
            off = 0.0
            if kind == "sabre":
                off, hw = 0.13 * L * u ** 2, w / 2 * (0.9 + 0.35 * math.sin(math.pi * u)) * min(1.0, ((1 - u) / 0.16 + 0.02) ** 0.8)
                off = -off
            elif kind == "cleaver":
                hw = w / 2 * (0.62 + 0.6 * u ** 1.3) * min(1.0, ((1 - u) / 0.09 + 0.05) ** 0.6)
            elif kind == "flame":
                off = 0.018 * math.sin(u * 22) * (1 - u * 0.5)
            elif kind == "saw":
                hw *= 1 + 0.16 * abs(((u * 9) % 1) - 0.5) * 2 * (u < 0.86)
            S.append((z, hw, off, t * (1 - 0.6 * u)))
        V, F = [], []
        for z, hw, off, tt in S:
            V += [(0, off + hw, z), (tt / 2, off + hw * 0.35, z), (tt / 2, off - hw * 0.35, z), (0, off - hw, z), (-tt / 2, off - hw * 0.35, z), (-tt / 2, off + hw * 0.35, z)]
        for i in range(n):
            for j in range(6):
                F.append([i * 6 + j, i * 6 + (j + 1) % 6, (i + 1) * 6 + (j + 1) % 6, (i + 1) * 6 + j])
        F.append([n * 6 + j for j in range(6)])
        mesh("blade", self.held(V, tilt), F, mat, uv=[(v[1], v[2]) for v in V], sub=0, smooth=False)
        if fuller:
            for sx in (1, -1):
                q = [(sx * (t / 2 + 0.0006), 0.006 * s, z) for z, _, _, _ in S[1:int(n * 0.72)] for s in (1, -1)]
                mesh("runes", self.held(q, tilt), [[2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2] for i in range(len(q) // 2 - 1)], fuller, uv=[(p[1], p[2]) for p in q], sub=0)
        if edge:
            for sgn in (1, -1):
                tube(self.held([(0, off + sgn * hw, z) for z, hw, off, _ in S], tilt), 0.0022, edge)
        g = guard / 2
        for sgn in (1, -1):
            tube(self.held(spline([(0, 0, 0.05), (0, sgn * g * 0.6, 0.052), (0, sgn * g, 0.05 + g * 0.35)], 10), tilt), list(np.linspace(0.011, 0.007, 10) * (0.7 + guard * 1.6)), hilt)
            ball(self.held([(0, sgn * g, 0.05 + g * 0.35)], tilt)[0], 0.009 * (0.7 + guard * 1.6), hilt, seg=12)
        tube(self.held([(0, 0, 0.05), (0, 0, 0.05 - hand)], tilt), 0.0125, grip)
        for i in range(int(hand / 0.014)):
            z = 0.045 - i * 0.014
            tube(self.held([(math.cos(a) * 0.0135, math.sin(a) * 0.0135, z - 0.0011 * a) for a in np.linspace(0, 6.28, 12)], tilt), 0.0022, grip)
        ball(self.held([(0, 0, 0.045 - hand)], tilt)[0], pommel, gem or hilt, seg=14)

    def staff(self, wood, up=0.75, down=1.15, r=0.013, tilt=(0.02, 0, 0), crooked=0.02, bind=None):
        rnd = random.Random(7)
        z = np.linspace(-down, up, 18)
        P = [(rnd.uniform(-1, 1) * crooked * (abs(k) > 0.1), rnd.uniform(-1, 1) * crooked * (abs(k) > 0.1), k) for k in z]
        P = spline(P, 60)
        tube(self.held(P, tilt), [r * (1 + 0.18 * math.sin(i * 0.9) * math.sin(i * 0.31)) for i in range(60)], wood)
        if bind:
            for k in (-0.10, 0.10, up - 0.06):
                for i in range(6):
                    tube(self.held([(math.cos(a) * r * 1.2, math.sin(a) * r * 1.2, k + i * 0.006) for a in np.linspace(0, 6.28, 12)], tilt), 0.0035, bind)
        return self.held([P[-1]], tilt)[0], unit(self.held([(0, 0, 1)], tilt)[0] - self.held([(0, 0, 0)], tilt)[0])

    def shield(self, mat, trim, size=0.3, kind="round", boss=None, at=None):
        A, B = self.H["lowerarm_l"], self.H["hand_l"]
        f = unit([0.62, -0.78, 0.05])
        c = A + (B - A) * 0.62 + f * 0.105 if at is None else at
        for t in (0.35, 0.8):                    # its two straps, round the forearm
            e, d = A + (B - A) * t, unit(B - A)
            g = unit(np.cross(d, f))
            tube([e + g * 0.056 * math.cos(a) + f * (0.056 * math.sin(a) + 0.012) for a in np.linspace(0, 6.28, 20)[:-1]], 0.008, leather((0.2, 0.13, 0.09)), closed=True)
        if kind == "round":
            self.dome(c - f * size * 0.75, f, (size, size, size * 0.95), mat, cap=62, trim=trim, trim_r=0.009, up=(0, 0, 1), thick=0.01)
            self.dome(c + f * 0.11 * size - f * 0.02, f, (size * 0.26, size * 0.26, size * 0.25), boss or trim, cap=85, trim=trim, trim_r=0.005)
        else:
            self.dome(c - f * size * 0.9, f, (size * 1.5, size * 1.0, size * 1.15), mat, cap=56, trim=trim, trim_r=0.010, up=(0, 0, 1), thick=0.012, ridge=0.05,
                      edge=lambda ph: 1.0 + 0.28 * max(0, -math.cos(ph)) ** 5 - 0.10 * abs(math.sin(ph * 2)))
            self.dome(c + f * size * 0.17, f, (size * 0.22, size * 0.22, size * 0.2), boss or trim, cap=85, trim=trim, trim_r=0.005)

    def strap(self, pts, w, mat, ease=0.02, trim=None, n=40, thick=0.005):
        """A ribbon of cloth or leather laid over the body along rough points: lapels, baldrics, cross straps."""
        P = spline(pts, n)
        t = np.gradient(P, axis=0)
        Q = []
        for p, d in zip(P, t):
            q, nn, _, _ = self.bvh.find_nearest(Vector(p))
            nn = np.array(nn)
            e = unit(np.cross(nn, d))
            Q += [np.array(q) + nn * ease + e * w * k for k in (-0.5, 0, 0.5)]
        Q = np.array(Q).reshape(n, 3, 3)
        for _ in range(4):
            Q[1:-1] = 0.5 * Q[1:-1] + 0.25 * (Q[:-2] + Q[2:])
        V = Q.reshape(-1, 3)
        F = [[3 * i + j, 3 * i + j + 1, 3 * i + j + 4, 3 * i + j + 3] for i in range(n - 1) for j in (0, 1)]
        self.hard.append(mesh("strap", V, F, mat, uv=[(0.02 * (k % 3), 0.02 * (k // 3)) for k in range(len(V))], thick=thick, sub=1))
        if trim:
            for j in (0, 2):
                tube(Q[:, j], 0.003, trim)

    def lapels(self, mat, w=0.05, ease=0.022, trim=None, low=1.13):
        """A crossed collar: the left side laps over the right, down to the sash."""
        k = self.b.height / 1.83
        y = self.H["spine_03"][1]
        for s, e in ((-1, 0.0), (1, 0.005)):
            self.strap([(s * 0.045, y + 0.06, 1.60 * k), (s * 0.088, y - 0.06, 1.545 * k), (s * 0.05, y - 0.2, 1.44 * k), (-s * 0.02, y - 0.25, 1.32 * k), (-s * 0.10, y - 0.22, low * k)], w, mat, ease + e, trim)

    def bell(self, mat, r=0.13, a=0.25, trim=None, s="lr", droop=0.10, trim_r=0.004):
        """Wide sleeves: a tube down the forearm that opens and hangs."""
        for q in s:
            A, B = self.H["lowerarm_" + q], self.H["hand_" + q]
            d, V, n, m = unit(B - A), [], 44, 14
            e = unit(np.cross(d, U)) if abs(d[2]) < 0.9 else unit(np.cross(d, [1.0, 0, 0]))
            g = np.cross(e, d)
            down = -U - d * (-U @ d)
            down = down if np.linalg.norm(down) > 0.35 else np.array([0, 0.5, 0.0])
            for i in range(m + 1):
                t = i / m
                c = A + (B - A) * (a + (1.02 - a) * t) + down * droop * t ** 2
                rr = 0.052 + (r - 0.052) * t ** 1.3
                for j in range(n):
                    p = 2 * math.pi * j / n
                    w = 1 + 0.10 * t * math.sin(5 * p + 1.1) + 0.05 * t * math.sin(8 * p + 3 * t)
                    x = e * math.cos(p) * rr * 0.72 * w + g * math.sin(p) * rr * w
                    V.append(c + x + (d * 0.05 * t * max(0.0, float(unit(x) @ unit(down)))))
            F = [[i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j] for i in range(m) for j in range(n)]
            mesh("bell", V, F, mat, uv=[(0.01 * (k % n), 0.02 * (k // n)) for k in range(len(V))], thick=0.005)
            if trim:
                tube(np.array(V)[-n:], trim_r, trim, closed=True)

    def pouch(self, th, mat, z=None, w=0.05, h=0.075, ease=0.04):
        z = z or self.z("belt") - 0.045
        c = self.sup(z, math.radians(th), ease=ease)
        ball(c, 1.0, mat, squash=(w * 0.62, w * 0.5, h * 0.62), seg=16)
        ball(c + [0, 0, h * 0.28], 1.0, mat, squash=(w * 0.66, w * 0.55, h * 0.3), seg=16)

    def chain(self, pts, mat, r=0.0028, link=0.017):
        P = spline(pts, 200)
        L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
        for i, s in enumerate(np.arange(link / 2, L[-1], link * 0.72)):
            c = np.array([np.interp(s, L, P[:, k]) for k in range(3)])
            d = unit(np.array([np.interp(s + 0.004, L, P[:, k]) for k in range(3)]) - c)
            e = unit(np.cross(d, [0.3, 1, 0.2]))
            if i % 2:
                e = np.cross(d, e)
            tube([c + d * math.cos(a) * link * 0.5 + e * math.sin(a) * link * 0.3 for a in np.linspace(0, 6.28, 11)[:-1]], r, mat, closed=True)

    def charms(self, ths, mats, z=None, L=0.16, r=0.012, cord=None, ease=0.045, seed=1):
        """Shells, bones and salt hung on cords from the belt."""
        rnd = random.Random(seed)
        z = z or self.z("belt")
        for th in ths:
            a = self.sup(z, math.radians(th), ease=ease)
            l = L * rnd.uniform(0.6, 1.15)
            q = self.sup(z - l, math.radians(th), ease=ease + 0.012)
            tube(spline([a, (a + q) / 2 + [0, 0, 0], q], 8), 0.0025, cord or leather((0.3, 0.22, 0.15)))
            for i in range(rnd.randint(1, 3)):
                m = rnd.choice(mats)
                ball(q + [rnd.uniform(-0.006, 0.006), 0, i * r * 1.7], r * rnd.uniform(0.8, 1.3), m, squash=(1, 0.6, rnd.uniform(0.9, 1.7)), seg=10)

    # -- light
    def motes(self, c, spread, n, mat, r=0.004, seed=3):
        rnd = random.Random(seed)
        for _ in range(n):
            p = np.array(c) + [rnd.gauss(0, s) for s in spread]
            ball(p, r * rnd.uniform(0.4, 1.4), mat, seg=6)

    def flames(self, pts, L, rgb, emit, n=1400, r=0.003, seed=2, up=1.0, spread=0.35):
        """Licks of flame rising off a line of points: strands that burn bright at the root and fade."""
        rnd = np.random.default_rng(seed)
        P = np.array(pts)[rnd.integers(0, len(pts), n)] + rnd.normal(0, 0.006, (n, 3))
        self.strands(P, np.tile(U * up, (n, 1)) + rnd.normal(0, 0.25, (n, 3)), L, hair_mat(rgb, emit), grav=-0.12, spread=spread, steps=8, r=r, hug=0, vary=0.7, wave=0.25)

    def wings(self, rgb, emit, span=1.0, n=11, r=0.0045):
        """Wings of light off the shoulder blades, each feather a sheaf of fading strands."""
        rnd = np.random.default_rng(8)
        for s in (1, -1):
            b = np.array([s * 0.06, self.H["spine_03"][1] + 0.13, 1.40 * self.b.height / 1.83])
            R, D, L = [], [], []
            arm = spline([b, b + [s * 0.22 * span, 0.12, 0.26 * span], b + [s * 0.52 * span, 0.16, 0.36 * span], b + [s * 0.74 * span, 0.12, 0.20 * span]], 60)
            for i, p in enumerate(arm):
                u = i / 59
                d = unit([s * (0.15 + 0.95 * u), 0.05, -1.0 + 0.85 * u])
                for _ in range(46):
                    R.append(p + rnd.normal(0, 0.006, 3))
                    D.append(d)
                    L.append((0.34 + 0.34 * math.sin(math.pi * min(1, 0.25 + u * 0.75))) * span * (1 - 0.25 * (i % 6) / 6))
            self.strands(R, D, np.array(L), hair_mat(rgb, emit), grav=0.03, spread=0.035, steps=9, r=r, hug=0, vary=0.2)
            tube(arm, list(np.linspace(0.012, 0.004, 60)), plain(rgb, emit=emit * 1.2, noise=0))


def relax_loop(P, k):
    for _ in range(k):
        P = 0.5 * P + 0.25 * (np.roll(P, 1, 0) + np.roll(P, -1, 0))
    return P


# ------------------------------------------------------------------ the camera and the light

def stage(w, h, tall=2.75, pitch=13.0, turn=-24.0, foot=0.10, samples=40, key=3.2, fill=0.9):
    """Empties the scene. An orthographic camera `pitch` degrees down (the game's is 41.8), the game's sun, a soft rim."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    MATS.clear()
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.samples, sc.cycles.use_denoising = samples, True
    sc.cycles.transparent_max_bounces = 48
    sc.render.film_transparent = True
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = w, h, 100
    sc.render.image_settings.file_format, sc.render.image_settings.color_mode = "PNG", "RGBA"
    sc.view_settings.view_transform = "Standard"
    sc.gravity = (0, 0, -9.8)
    wd = bpy.data.worlds.new("w")
    wd.use_nodes = True
    bg = wd.node_tree.nodes["Background"]
    bg.inputs[0].default_value, bg.inputs[1].default_value = (0.36, 0.37, 0.4, 1), fill
    sc.world = wd
    camera(w, h, tall, pitch, turn, foot)
    for name, e, rx, ry, rz, col in (("sun", key, 50, -35, -30, (1.0, 0.95, 0.87)), ("rim", 1.5, 62, 0, 150, (0.62, 0.74, 1.0))):
        l = bpy.data.lights.new(name, "SUN")
        l.energy, l.color, l.angle = e, col, 0.05
        o = bpy.data.objects.new(name, l)
        o.rotation_euler = (math.radians(rx), math.radians(ry), math.radians(rz))
        sc.collection.objects.link(o)
    return sc


def camera(w, h, tall, pitch, turn, foot):
    """The camera goes round the figure (turn degrees), so its gear is built once; the lights go with it."""
    sc = bpy.context.scene
    e, t = math.radians(pitch), math.radians(turn)
    o = sc.camera
    if o is None:
        c = bpy.data.cameras.new("cam")
        c.type = "ORTHO"
        o = bpy.data.objects.new("cam", c)
        sc.collection.objects.link(o)
        sc.camera = o
    c = o.data
    c.sensor_fit = "VERTICAL"
    c.ortho_scale = tall
    d = Vector((math.sin(t) * math.cos(e), -math.cos(t) * math.cos(e), math.sin(e)))
    o.rotation_euler = (math.pi / 2 - e, 0, t)
    up = Vector((-math.sin(t) * math.sin(e), math.cos(t) * math.sin(e), math.cos(e)))
    o.location = d * 20 + up * (tall / 2 - foot * tall)
    sc.render.resolution_x, sc.render.resolution_y = w, h


def game_light(turn):
    """render_chars.py's own light (setup_render), turned with the camera: no rim, a dimmer sky."""
    bg = bpy.context.scene.world.node_tree.nodes["Background"]
    bg.inputs[0].default_value, bg.inputs[1].default_value = (0.32, 0.32, 0.34, 1), 0.6
    s = bpy.data.objects["sun"]
    s.data.energy, s.data.color = 3.0, (1, 1, 1)
    s.rotation_euler = (math.radians(50), math.radians(-35), math.radians(-30 + turn))
    bpy.data.objects["rim"].hide_render = True


def shoot(path, glow=False):
    """Renders the frame; with glow, again with the lamps out, for the bloom (gear_concepts.py lays it over)."""
    sc = bpy.context.scene
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)
    if glow:
        keep = [(l, l.energy) for l in bpy.data.lights]
        bg = sc.world.node_tree.nodes["Background"].inputs[1]
        k, n = bg.default_value, sc.cycles.samples
        for l, _ in keep:
            l.energy = 0
        bg.default_value, sc.cycles.samples = 0, max(8, n // 3)
        sc.render.filepath = path[:-4] + "_glow.png"
        bpy.ops.render.render(write_still=True)
        for l, x in keep:
            l.energy = x
        bg.default_value, sc.cycles.samples = k, n
