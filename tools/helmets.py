"""The hero's helmets (T219), for render_chars.gear_helm: HELMS[kind] builds one on his head, in metres.

Each is a bowl on one of four heads (FITS): a man's or a woman's, bare or under the Ashcaller's cowl. A bare fit covers every
hairstyle of its sex, so one set of sheets serves the Sellsword and the Saltbinder; the cowl's own is worn over the cloth. A place
on a bowl is `on(az, el)`: az round from the brow (0) by his left (90) to the nape (180), el from the rim (0) to the crown (90).
Cloth and plates that hang from the rim are `skirt`s: az, and how far down.

The four, each stranger than the last the further it lies from town (GEAR.md): an oiled leather cap; a watchman's iron, four
plates in brass bands; burnt iron with Old Ember's brush laid over it; green bronze under a great scallop, out of the drowned halls.
"""
import math
import random

from mathutils import Vector

from hero_weapons import loft, mesh, rod, smooth, stuff

# cy: the bowl's middle, fore and aft of the head bone; a, front, back: its half-width and reach; rim, top: heights over the bone
FITS = {
    "m": dict(cy=-0.010, a=0.104, front=0.116, back=0.114, rim=0.120, top=0.262, face=-0.136, chin=-0.01, hood=False),
    "f": dict(cy=-0.052, a=0.101, front=0.114, back=0.128, rim=0.138, top=0.264, face=-0.172, chin=0.01, hood=False),
    "mh": dict(cy=-0.002, a=0.106, front=0.150, back=0.138, rim=0.150, top=0.284, face=-0.150, chin=-0.01, hood=True),
    "fh": dict(cy=-0.036, a=0.108, front=0.147, back=0.138, rim=0.162, top=0.280, face=-0.176, chin=0.01, hood=True)}


FINE = False        # drawn close (the window's pictures, the icons): at 88 px a rib of the scallop must be two pixels wide to be seen


class Head:
    def __init__(self, at, fit, peak=0.0, tilt=0.12, full=0.8):
        self.at, self.f, self.peak, self.tilt, self.full = at, FITS[fit], peak, tilt, full

    def on(self, az, el, out=0.0, drop=0.0):
        f = self.f
        a, e = math.radians(az), math.radians(el)
        r = max(0.0, math.cos(e)) ** self.full
        y = -math.cos(a) * ((f["front"] if math.cos(a) > 0 else f["back"]) + out) * r
        x = math.sin(a) * (f["a"] + out) * r
        z = f["rim"] + (f["top"] - f["rim"] + out) * math.sin(e) + self.peak * max(0.0, math.sin(e)) ** 6
        return self.at + Vector((x, f["cy"] + y, z - self.tilt * y - drop))

    def skirt(self, az, down, flare=0.0, curl=0.0):
        """A point hung `down` metres below the rim, `flare` out from it, drawn in by `curl` toward the jaw."""
        p = self.on(az, 0, flare)
        mid = self.at + Vector((0, self.f["cy"], 0))
        p.x = mid.x + (p.x - mid.x) * (1 - curl)
        p.z -= down
        return p


def aged(m, run, much=0.5, rough=0.9, tall=5.0, seed=0.0):
    """What the weather left: `run` in streaks down the metal from its seams and rim, dull where it lies; the sheen broken up between."""
    nt = m.node_tree
    bs = nt.nodes["Principled BSDF"]
    def node(kind, **put):
        n = nt.nodes.new(kind)
        for k, x in put.items():
            n.inputs[k].default_value = x
        return n
    def over(name, fac, to):
        have = bs.inputs[name]
        x = node("ShaderNodeMix")
        x.data_type = "RGBA" if name == "Base Color" else "FLOAT"
        a, b = ("A", "B")
        ia, ib = [i for i in x.inputs if i.name == a and i.enabled][0], [i for i in x.inputs if i.name == b and i.enabled][0]
        if have.links:
            nt.links.new(have.links[0].from_socket, ia)
        else:
            ia.default_value = have.default_value
        ib.default_value = to
        nt.links.new(fac, [i for i in x.inputs if i.name == "Factor" and i.enabled][0])
        nt.links.new([o for o in x.outputs if o.enabled][0], have)
    at = node("ShaderNodeTexCoord")
    mp = node("ShaderNodeMapping", Scale=(58.0, 58.0, tall), Location=(seed, seed, 0))
    nt.links.new(at.outputs["Object"], mp.inputs["Vector"])
    for vec, scale, lo, hi, rgb, dull in ((mp.outputs["Vector"], 1.0, 0.66 - 0.22 * much, 0.80 - 0.22 * much, run, rough),
                                          (at.outputs["Object"], 95.0, 0.60, 0.70, tuple(c * 0.45 for c in run), 0.95)):
        n = node("ShaderNodeTexNoise", Scale=scale, Detail=6.0)
        nt.links.new(vec, n.inputs["Vector"])
        k = node("ShaderNodeMapRange", **{"From Min": lo, "From Max": hi, "To Max": 0.85})
        nt.links.new(n.outputs["Fac"], k.inputs["Value"])
        over("Base Color", k.outputs["Result"], tuple(c ** 2.2 for c in rgb) + (1,))
        over("Roughness", k.outputs["Result"], dull)
        over("Metallic", k.outputs["Result"], 0.0)
    return m


def dents(seed, n=16, deep=0.0055, wide=(7, 17)):
    """Blows it has taken: how far in the bowl is pushed at (az, el), and now and then a nick out of its rim."""
    rng = random.Random(seed)
    hits = [(rng.uniform(0, 360), rng.uniform(4, 74), rng.uniform(*wide), deep * rng.uniform(0.35, 1.0)) for _ in range(n)]
    def at(a, e):
        k = 0.0
        for x, y, w, d in hits:
            far = (((a - x + 180) % 360 - 180) * math.cos(math.radians(e))) ** 2 + (e - y) ** 2
            k -= d * math.exp(-far / (w * w * 0.5))
        return k
    return at


def flatten(hood, at, fit):
    """The cowl pressed down under the helmet, so that its stiff peak cuts nothing out of the bowl; below the rim it hangs as it did."""
    f, w = FITS[fit], hood.matrix_world
    back = w.inverted()
    for v in hood.data.vertices:
        p = w @ v.co - at
        k = min(1.0, max(0.0, (p.z - f["rim"] + 0.02) / 0.03))
        if k > 0:
            v.co = back @ (at + Vector((p.x * (1 - 0.24 * k), f["cy"] + (p.y - f["cy"]) * (1 - 0.26 * k), p.z - 0.2 * k * max(0.0, p.z - f["rim"]))))


def _band(h, name, els, mat, out=0.004, thick=0.006, arc=(0, 360), n=72, edge=0.35, tooth=None):
    close = arc[1] - arc[0] >= 360
    az = [arc[0] + (arc[1] - arc[0]) * k / (n if close else n - 1) for k in range(n)]
    rows = [[h.on(a, e, out + (tooth(a) if tooth else 0.0)) for a in az] for e in els]
    v, f = loft(rows, close, False)
    return mesh(name, v, f, mat, edge=[edge + (0.35 if i in (0, len(els) - 1) else 0.0) for i in range(len(els)) for _ in az], solid=thick, bevel=0.0015)


def _bowl(h, name, mat, n=96, out=lambda a, e: 0.0, edge=lambda a, e: 0.0, green=None, thick=0.005):
    az = [k * 360 / n for k in range(n)]
    els = [0, 4, 9, 15, 22, 30, 38, 46, 54, 62, 70, 77, 83, 87, 89.9]
    v, f = loft([[h.on(a, e, out(a, e)) for a in az] for e in els], True, False)
    return mesh(name, v, f, mat, edge=[edge(a, e) for e in els for a in az], green=[green(a, e) for e in els for a in az] if green else None, solid=thick)


def _rib(h, name, az, mat, wide=0.011, out=0.006, els=(2, 87), over=False, thick=0.006, edge=0.45):
    """A strap from the rim at `az` to the crown, and on down the far side with `over`."""
    line = [(az, els[0] + (els[1] - els[0]) * k / 12) for k in range(13)]
    if over:
        line += [(az + 180, e) for _, e in reversed(line)]
    rows = []
    for i, (a, e) in enumerate(line):
        p, q = h.on(*line[max(0, i - 1)], out), h.on(*line[min(len(line) - 1, i + 1)], out)
        at = h.on(a, e, out)
        mid = h.at + Vector((0, h.f["cy"], h.f["rim"]))
        side = (q - p).cross(at - mid).normalized()
        rows.append([at - side * wide, at - side * wide * 0.3 + (at - mid).normalized() * 0.002, at + side * wide * 0.3 + (at - mid).normalized() * 0.002, at + side * wide])
    v, f = loft(rows, False, False)
    return mesh(name, v, f, mat, edge=[edge + 0.3, edge, edge, edge + 0.3] * len(rows), solid=thick, bevel=0.0015)


def _studs(h, name, places, mat, r=0.0045, out=0.009):
    v, f = [], []
    mid = h.at + Vector((0, h.f["cy"], h.f["rim"]))
    for p in places:
        up = (p - mid).normalized()
        a = up.cross(Vector((0.3, 0.1, 1))).normalized()
        b = up.cross(a)
        n0 = len(v)
        for k, (s, t) in enumerate(((1.0, 0.0), (0.85, 0.5), (0.45, 0.85))):
            v += [p + (a * math.cos(j * math.pi / 4) + b * math.sin(j * math.pi / 4)) * r * s + up * r * t for j in range(8)]
        v.append(p + up * r)
        for k in range(2):
            f += [(n0 + k * 8 + j, n0 + k * 8 + (j + 1) % 8, n0 + k * 8 + 8 + (j + 1) % 8, n0 + k * 8 + 8 + j) for j in range(8)]
        f += [(n0 + 16 + j, n0 + 16 + (j + 1) % 8, n0 + 24) for j in range(8)]
    return mesh(name, v, f, mat, edge=[0.8] * len(v))


def _cheek(h, name, side, mat, span=(52, 112), long=0.11, curl=0.1, flare=0.004, point=0.35, edge=0.3, thick=0.005, out=None, chip=None):
    """A plate hung from the rim over his ear, its lower edge rounded to a tongue toward the jaw; `chip`: a bite out of it, at this share of its width."""
    rows, n = [], 29
    for i in range(12):
        t = i / 11
        row = []
        for k in range(n):
            u = k / (n - 1)
            a = span[0] + (span[1] - span[0]) * u
            off = (u - point) / (point if u < point else 1 - point)
            low = long * (0.30 + 0.70 * max(0.0, 1 - abs(off) ** 2.1) ** 0.6)
            if chip is not None:
                low -= 0.022 * max(0.0, 1 - abs(u - chip) / 0.09) ** 0.7
            row.append(h.skirt(side * a, t * low - 0.004, flare * (1 + t * (1.5 if h.f["hood"] else 0.0)) + (out(u, t) if out else 0.0), (0.35 if h.f["hood"] else 1.0) * curl * t * t))
        rows.append(row)
    v, f = loft(rows, False, False)
    return mesh(name, v, f, mat, edge=[edge + (0.45 if k in (0, n - 1) or i == 11 else 0.0) for i in range(12) for k in range(n)], solid=thick, bevel=0.0015)


def _mail(R, name, rgb, worn):
    """Small rings in rows: light where a ring stands up, dark between."""
    m = stuff(R, name, "rusty_metal_02", 6.0, rgb, 0.78, 0.35, 0.2, stain=(0.085, 0.06, 0.046), patches=0.4, worn=worn, shine=0.5, plain=0.5)
    nt = m.node_tree
    bs = nt.nodes["Principled BSDF"]
    uv = nt.nodes.new("ShaderNodeAttribute")
    uv.attribute_name = "ring"
    k = nt.nodes.new("ShaderNodeMapRange")
    k.inputs["To Min"].default_value, k.inputs["To Max"].default_value = 0.03, 2.3
    nt.links.new(uv.outputs["Fac"], k.inputs["Value"])
    mul = nt.nodes.new("ShaderNodeMix")
    mul.data_type, mul.blend_type, mul.clamp_result = "RGBA", "MULTIPLY", False
    mul.inputs["Factor"].default_value = 1.0
    nt.links.new(bs.inputs["Base Color"].links[0].from_socket, mul.inputs["A"])
    nt.links.new(k.outputs["Result"], mul.inputs["B"])
    nt.links.new(mul.outputs["Result"], bs.inputs["Base Color"])
    return m


def _curtain(h, name, mat, arc=(78, 282), long=0.15, seed=3):
    """Mail from the rim: in along the neck, out again where it breaks on the shoulders."""
    import bpy
    rng = random.Random(seed)
    ph = [rng.uniform(0, 6.28) for _ in range(3)]
    n, m = (66, 27) if FINE else (40, 16)
    rows, ring = [], []
    torn = [rng.choice((0.0, 0.0, 0.03, 0.06, 0.13)) for _ in range(n)]
    for i in range(m):
        t = i / (m - 1)
        row = []
        for k in range(n):
            a = arc[0] + (arc[1] - arc[0]) * k / (n - 1)
            fold = math.sin(math.radians(a) * 7 + ph[0]) + 0.6 * math.sin(math.radians(a) * 11 + ph[1])
            p = h.skirt(a, t * long * (1 + 0.06 * math.sin(math.radians(a) * 4 + ph[2]) - torn[k] * t ** 6) - 0.006, -0.006 + 0.004 * fold * t)
            pull = 0.20 * math.sin(min(1.0, t / 0.62) * math.pi * 0.5) - 0.26 * max(0.0, (t - 0.62) / 0.38) ** 1.4      # the neck, then the shoulders
            mid = h.at + Vector((0, h.f["cy"] + 0.02, 0))
            p.x, p.y = mid.x + (p.x - mid.x) * (1 - pull * 0.55), mid.y + (p.y - mid.y) * (1 - pull)
            row.append(p)
            ring.append(1.0 if (k + i) % 2 else 0.0)
        rows.append(row)
    v, f = loft(rows, False, False)
    o = mesh(name, v, f, mat, edge=[0.15 + (0.5 if i > m - 3 else 0.0) for i in range(m) for _ in range(n)], solid=0.004, sharp=80)
    o.data.attributes.new("ring", "FLOAT", "POINT").data.foreach_set("value", ring)
    return o


def _nasal(h, name, mat, wide=0.011, long=0.075, edge=0.4, spread=1.0):
    f = h.f
    top = h.on(0, 10, 0.006)
    low = h.on(0, 0, 0.006)
    rows = []
    for i in range(9):
        t = i / 8
        p = top.lerp(low, min(1.0, t * 4))
        k = max(0.0, (t - 0.25) / 0.75)
        y = low.y + (h.at.y + f["face"] - 0.006 - low.y) * min(1.0, k * 1.1) ** 0.8 if t > 0.25 else p.y
        z = low.z - k * long if t > 0.25 else p.z
        w = wide * (1.5 - 0.7 * math.sin(min(1.0, t * 1.3) * math.pi) + 0.25 * k * spread)
        rows.append([Vector((h.at.x - w, y + 0.005, z)), Vector((h.at.x, y - 0.003, z)), Vector((h.at.x + w, y + 0.005, z))])
    v, fc = loft(rows, False, False)
    return mesh(name, v, fc, mat, edge=[edge + 0.3, edge + 0.1, edge + 0.3] * 9, sharp=20, solid=0.005, bevel=0.0015)


# ------------------------------------------------------------------ the four

def cap(R, at, fit):
    """Oiled leather in six gores gone soft and creased, a stitched brim turned up round it, flaps that hang over the ears."""
    h = Head(at, fit, tilt=0.16, full=0.76)
    h.f = dict(h.f, top=h.f["top"] - 0.012)
    hide = stuff(R, "cap_hide", "brown_leather", 5.0, (0.232, 0.190, 0.142), 0.88, 0.0, 0.9, stain=(0.155, 0.117, 0.08) if FINE else None, patches=0.30, worn=(0.37, 0.295, 0.205), shine=0.0, green=(0.055, 0.04, 0.03), plain=0.25 if FINE else 0.85)      # (at 88 px stains and grain read as curly hair)
    trim = stuff(R, "cap_trim", "brown_leather", 9.0, (0.305, 0.262, 0.200), 0.9, 0.0, 0.8, stain=(0.21, 0.165, 0.115), patches=0.35, worn=(0.44, 0.37, 0.265), shine=0.0)
    thread = stuff(R, "cap_thread", "rough_linen", 30.0, (0.13, 0.10, 0.07), 0.95, 0.0, 0.3)
    for m in (hide, trim):
        m.node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.18
    sag = dents(11, 26, 0.0095, (9, 24))
    def seam(a):        # 0 on a seam, 1 in the middle of a gore
        return abs(math.sin(math.radians(a * 3)))
    def puff(a, e):     # each gore bulges between its seams, pulled into creases beside them, and the crown has sunk
        c = math.cos(math.radians(e)) ** 0.5
        crease = 0.0022 * math.sin(math.radians(e * 11 + 40 * math.sin(math.radians(a * 2)))) * (1 - seam(a)) ** 0.7
        return (0.010 * seam(a) ** 0.6 + crease) * c + sag(a, e) * (0.35 + 0.65 * seam(a))
    o = [_bowl(h, "cap", hide, n=180, out=puff, edge=lambda a, e: 0.5 * max(0.0, seam(a) - 0.75) * 2, green=lambda a, e: (1.15 if FINE else 0.8) * (1 - seam(a)) ** 1.6, thick=0.006)]
    lean = lambda a: 0.0035 * math.sin(math.radians(a * 2 + 30)) + 0.0025 * math.sin(math.radians(a * 5))      # the brim is not true any more
    o.append(_band(h, "brim", (-5, 1, 7, 13, 17), trim, 0.008, 0.007, edge=0.1, tooth=lean, n=96))
    for e in (-2.5, 14):
        for k in range(64):
            a = k * 360 / 64
            o.append(rod("stitch", [h.on(a + d, e, 0.0125 + lean(a)) for d in (-1.5, 0, 1.5)], 0.0011, thread, n=5))
    for side in (1, -1):
        o.append(_cheek(h, "flap", side, hide, (60, 120), 0.10 if side > 0 else 0.108, -0.04, 0.016, 0.45, 0.1, 0.006,
                        out=lambda u, t: 0.010 * t * math.sin(u * 5.2 + side) + 0.004 * math.sin(t * 7 + u * 3)))
        tip = h.skirt(side * 87, 0.098, 0.012)
        o.append(rod("lace", smooth([tip, tip + Vector((side * 0.004, -0.004, -0.018)), tip + Vector((side * 0.001, -0.010, -0.034)), tip + Vector((side * 0.006, -0.012, -0.052))], 9), 0.0022, trim, n=6, wob=0.1))
    top = h.on(0, 89.9, puff(0, 89.9))
    o.append(rod("knob", [top + Vector((0, 0, z)) for z in (-0.004, 0.003, 0.007, 0.009)], [0.012, 0.011, 0.008, 0.002], trim, edge=0.3))
    return o


def watch(R, at, fit):
    """Four iron plates in a cage of brass: brow band, two straps over the crown, a nasal; mail round the neck."""
    h = Head(at, fit, peak=0.016, tilt=0.12)
    iron = stuff(R, "watch_iron", "rusty_metal_02", 5.0, (0.235, 0.24, 0.25), 0.6, 0.7, 0.5, stain=(0.125, 0.085, 0.06), patches=0.36, worn=(0.50, 0.50, 0.51), shine=0.85, plain=0.3)
    aged(iron, (0.20, 0.105, 0.055), 0.45)
    brass = stuff(R, "watch_brass", "rusty_metal_02", 8.0, (0.155, 0.112, 0.06), 0.62, 0.6, 0.5, stain=(0.07, 0.054, 0.038), patches=0.5, worn=(0.40, 0.30, 0.165), shine=0.8, plain=0.3)
    aged(brass, (0.085, 0.10, 0.075), 0.3, seed=3.0)
    rings = _mail(R, "watch_mail", (0.155, 0.155, 0.16), (0.30, 0.30, 0.30))
    o = [_bowl(h, "plates", iron, n=144, out=lambda a, e, hit=dents(21): 0.0035 * abs(math.sin(math.radians(a * 2))) ** 0.5 + hit(a, e), edge=lambda a, e: 0.1)]
    o += [_rib(h, "strap", a, brass, 0.0135 if FINE else 0.0165, 0.007, over=True) for a in (0, 90)]
    o.append(_band(h, "brow", (-2, 3, 10, 15), brass, 0.007, 0.006))
    o.append(_nasal(h, "nasal", brass, 0.0095 if FINE else 0.013, 0.086 if not h.f["hood"] else 0.088))
    o.append(_studs(h, "studs", [h.on(a, 6.5, 0.011) for a in range(15, 360, 30)] + [h.on(a + s * 4, e, 0.008) for a in (0, 90, 180, 270) for e in (28, 48, 66) for s in (0,)], iron))
    top = h.on(0, 89.9, 0.006)
    o.append(rod("finial", [top + Vector((0, 0, z)) for z in (-0.006, 0.004, 0.011, 0.015, 0.018)], [0.021, 0.019, 0.012, 0.008, 0.001], brass, edge=0.6))
    if not h.f["hood"]:
        o.append(_curtain(h, "neck", rings, (70, 290), 0.165))
    return o


def brush(R, at, fit):
    """Iron burnt black, cheek plates, and the vixen's brush laid over the crown and forward over his left shoulder, its black band and pale tip in front."""
    h = Head(at, fit, peak=0.0, tilt=0.14, full=0.78)
    iron = stuff(R, "burnt", "rusty_metal_02", 5.0, (0.105, 0.098, 0.093), 0.86, 0.3, 0.7, stain=(0.045, 0.040, 0.037), patches=0.5, worn=(0.36, 0.33, 0.31), shine=0.75, plain=0.3)
    aged(iron, (0.20, 0.085, 0.040), 0.35, 0.95, 9.0)
    trim = stuff(R, "burnt_trim", "rusty_metal_02", 8.0, (0.15, 0.092, 0.055), 0.7, 0.5, 0.5, stain=(0.055, 0.042, 0.035), patches=0.5, worn=(0.38, 0.25, 0.145), shine=0.8, plain=0.3)
    fur = stuff(R, "brush_fur", "brown_leather", 20.0, (0.30, 0.160, 0.080), 0.9, 0.0, 0.2, worn=(0.50, 0.45, 0.36), shine=0.0, green=(0.045, 0.032, 0.027), plain=0.3)
    o = [_bowl(h, "bowl", iron, n=144, out=dents(31, 20, 0.006), edge=lambda a, e: 0.05)]
    o.append(_band(h, "brow", (-3, 3, 9), trim, 0.006, 0.006))
    o += [_cheek(h, "cheek", s, iron, (46, 114), 0.125 if not h.f["hood"] else 0.105, 0.24, 0.005, 0.38, 0.2, 0.006, out=lambda u, t: 0.003 * math.sin(u * 9 + t * 7)) for s in (1, -1)]
    o.append(_studs(h, "studs", [h.on(s * (52 + 14 * k), 3, 0.009) for s in (1, -1) for k in range(5)], trim, 0.005))
    off = 0.034 if h.f["hood"] else 0.0
    line = [h.on(0, e, 0.004) for e in (24, 46, 68)] + [h.on(*x) for x in ((170, 84, 0.006), (158, 64, 0.014), (142, 42, 0.022), (126, 18, 0.030 + off * 0.5))]
    low = h.skirt(112, 0, 0.032 + off)
    line += [low + Vector((0.006, -0.010, -0.050)), low + Vector((0.010, -0.034, -0.105)), low + Vector((0.004, -0.064, -0.155)), low + Vector((-0.008, -0.088, -0.190))]
    line = smooth(line, 70)
    o.append(rod("bone", line[:-4], 0.006, trim))
    rng = random.Random(7)
    full = (0.016, 0.026, 0.034, 0.040, 0.046, 0.051, 0.054, 0.054, 0.050, 0.042, 0.018)        # how far the hair stands off it, root to tip
    mid = h.at + Vector((0, h.f["cy"], h.f["rim"]))
    v, f, edge, green = [], [], [], []
    for _ in range(8600):
        u = rng.random() ** 0.9
        i = min(67, int(u * 68))
        p, way = line[i], (line[i + 2] - line[i]).normalized()
        side = way.cross(Vector((1, 0, 0) if abs(way.x) < 0.9 else (0, 1, 0))).normalized()
        turn = rng.uniform(0, 6.283)
        out = way.cross(side) * math.cos(turn) + side * math.sin(turn)
        k = u * (len(full) - 1)
        r = full[int(k)] + (full[min(len(full) - 1, int(k) + 1)] - full[int(k)]) * (k - int(k))
        up = (p - mid).normalized()
        if u < 0.62:        # where it lies on the iron it is flat: wide to the sides, low on top
            r *= 1.0 - 0.42 * max(0.0, out.dot(up))
        r *= rng.uniform(0.7, 1.1)
        n0 = len(v)
        for j in range(5):
            t = j / 4
            q = p + out * r * math.sin(t * 1.5) * 0.92 + way * r * (0.2 + 1.5 * t ** 1.5) + Vector((rng.gauss(0, 0.0014), rng.gauss(0, 0.0014), -0.012 * t * t))
            w = (0.0019 if FINE else 0.0030) * (1.0 - 0.72 * t)
            along = u + 0.11 * t + rng.gauss(0, 0.008)       # its colour: rust, a black band, a pale tip, and dark at the skin
            for c in range(3):
                v.append(q + (out * math.cos(c * 2.094) + way.cross(out) * math.sin(c * 2.094)) * w)
                edge.append(1.5 if along > 0.86 else 0.0)
                green.append(1.5 if 0.70 < along <= 0.86 else max(0.0, 0.55 - 1.6 * t))
        f += [(n0 + j * 3 + c, n0 + j * 3 + (c + 1) % 3, n0 + j * 3 + 3 + (c + 1) % 3, n0 + j * 3 + 3 + c) for j in range(4) for c in range(3)]
    o.append(mesh("brush", v, f, fur, edge=edge, green=green))
    return o


def shell(R, at, fit):
    """Bronze gone green: a great scallop laid back from the brow over a close bowl, its edge standing proud; barnacles where it lay."""
    h = Head(at, fit, peak=0.0, tilt=0.15, full=0.78)
    bronze = stuff(R, "tide_bronze", "rusty_metal_02", 5.0, (0.17, 0.125, 0.075), 0.66, 0.5, 0.6, stain=(0.07, 0.062, 0.05), patches=0.4, worn=(0.47, 0.455, 0.35), shine=0.3, green=(0.095, 0.185, 0.155) if FINE else (0.05, 0.155, 0.125), plain=0.3)
    aged(bronze, (0.20, 0.315, 0.265), 0.5, 0.95, 7.0)
    rings = _mail(R, "tide_mail", (0.10, 0.135, 0.12), (0.24, 0.27, 0.22))
    lime = stuff(R, "barnacle", "rusty_metal_02", 14.0, (0.40, 0.385, 0.34), 0.85, 0.0, 0.5, stain=(0.3, 0.32, 0.27), patches=0.5, plain=0.7)
    o = [_bowl(h, "bowl", bronze, n=144, out=dents(41, 18, 0.006), edge=lambda a, e: 0.05, green=lambda a, e: 0.72)]
    o.append(_band(h, "brow", (-3, 3, 9), bronze, 0.006, 0.006, edge=0.4))
    ribs, n, m = 11 if FINE else 7, 176, 26        # the scallop: from its hinge at the brow (t 0) out to its edge (t 1), u across its fan
    mid = h.at + Vector((0, h.f["cy"], h.f["rim"]))
    rows, edge, green = [], [], []
    for i in range(m):
        t = i / (m - 1)
        row = []
        for k in range(n):
            u = k / (n - 1) * 2 - 1
            w = abs(math.cos((u + 1) * 0.5 * math.pi * ribs)) ** 0.8          # 1 on a rib
            th = u * math.radians(82)
            far = t * (1.0 - 0.20 * abs(u) ** 2.4 + (0.085 if FINE else 0.13) * (w - 0.5))
            base = h.on(96 * far * math.sin(th), 7 + 66 * far * math.cos(th))      # up to the crown in the middle, round to the temples at the sides
            up = (base - mid).normalized()
            lift = 0.007 + (0.074 if FINE else 0.096) * t ** 1.6 + 0.0095 * w * min(1.0, t * 3)
            row.append(base + up * lift)
            edge.append(0.55 * w ** 3 + (0.9 if t > 0.9 else 0.45 * max(0.0, t - 0.6)))
            green.append((1.3 - 1.25 * w) if t <= 0.9 else 0.0)
        rows.append(row)
    v, f = loft(rows, False, False)
    o.append(mesh("scallop", v, f, bronze, edge=edge, green=green, solid=0.005, sharp=50))
    o.append(_studs(h, "hinge", [h.on(0, 6, 0.006)], bronze, 0.017))
    o += [_cheek(h, "cheek", s, bronze, (38, 112), 0.145 if not h.f["hood"] else 0.115, 0.30, 0.006, 0.36, 0.3, 0.006, chip=0.62 if s > 0 else None) for s in (1, -1)]
    if not h.f["hood"]:        # (over the cowl the bowl stands so far forward that it would hang across an eye)
        o.append(_nasal(h, "nasal", bronze, 0.0115, 0.07))
    if not h.f["hood"]:
        o.append(_curtain(h, "neck", rings, (74, 286), 0.16, 8))
    rng = random.Random(4)
    for k in range(24):     # barnacles in two crusts, low on his left and behind
        a, e = (rng.gauss(124, 11), rng.uniform(2, 30)) if k < 15 else (rng.gauss(208, 9), rng.uniform(3, 22))
        p = h.on(a, e, 0.001)
        up = (p - mid).normalized()
        r = rng.uniform(0.004, 0.0088)
        o.append(rod("barnacle", [p - up * 0.002, p + up * r * 0.9, p + up * r * 1.1, p + up * r * 0.5], [r, r * 0.55, r * 0.42, r * 0.28], lime, n=9, wob=0.06, seed=k))
    return o


HELMS = {"cap": cap, "watch": watch, "brush": brush, "shell": shell}
