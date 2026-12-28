"""T206: the town's wall, made again (render_rocks.py's RAMPART pieces are built here; `R` is that module).

The owner, 2026-12-28: "As the rest of the game is elevated the wall is looking badly made." What T98 chose stands (the line, the
gates, the footprints, a palisade on a small earth rampart with a dry ditch outside it, low platforms at the corners, the houses'
dark timber); how it is made does not:

- Light: the ditch lay under the renderer's ground plane, so no light reached it, and the shaded walls had only a weak sky.
  `light` gives the kit a soft fill from the shaded side, and render_variant puts the plane under the ditch's floor.
- Joins: a piece was rendered alone, so its last stakes stood in sun its neighbour takes (a notch at every join, a bright square
  behind). `ghosts` stand in for the neighbours, unseen, and `share` cuts the shadow where the next piece's begins.
- The land (`Land`): bank and ditch are one surface over the tiles' own grid, its height and its picture worked out together from
  the map's photos. Near a join every field takes the join's own noise, so pieces meet; between joins it is the piece's own.
- Timber (`trunk`): each stake a split or round trunk with its own section, grain, checks and knots.
"""
import math
import os

import numpy as np
from PIL import Image

BI, BO, BH = 0.92, 0.88, 0.6      # m: the bank's half-width toward the town and toward the ditch, and its height
DW, DD = 1.12, 0.56               # m: the ditch's width and depth
SK = 0.72                         # m: how far the grass thins out past the bank's foot and the ditch's lip (half a tile)
SPAN = {"grass": 1.9, "soil": 1.9, "mud": 1.9, "sand": 3.0}      # tiles a copy, as data/maps.gd "ground_span"
TEX = 104                         # px a tile: the land's picture
STEP = 0.02                       # tiles: the land's mesh
OVER = 0.03                       # tiles: a piece runs this far on under its neighbour
STAKES = "hand"                   # the owner's pick, 2026-12-28 ("regular": T98's, every stake alike in width and height)
LOOKS = {"rampart_x2": 7, "rampart_x4": 7, "rampart_y2": 5, "rampart_y4": 4, "rampart_ey2": 5, "rampart_ey4": 4}
#          enough that no two alike share a phone's screen (tools/town.py `looks` says which stands where)
SHADOW_K = 1 / 3                  # the shadows are kept at a third of their size: a ninth of the memory, which pays for the looks


# ------------------------------------------------------------------ noise

_TAB = {}


def noise2(seed, x, y):
    """Smooth value noise, about -1..1, one lattice cell a unit."""
    if seed not in _TAB:
        _TAB[seed] = np.random.default_rng(seed).random((256, 256)) * 2 - 1
    t = _TAB[seed]
    x, y = np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float))
    xi, yi = np.floor(x).astype(int), np.floor(y).astype(int)
    fx, fy = x - xi, y - yi
    fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
    a, b = t[xi & 255, yi & 255], t[(xi + 1) & 255, yi & 255]
    c, d = t[xi & 255, (yi + 1) & 255], t[(xi + 1) & 255, (yi + 1) & 255]
    return (a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy


def fbm(seed, x, y, octaves=4, gain=0.55):
    out, amp, tot = 0.0, 1.0, 0.0
    for k in range(octaves):
        out = out + amp * noise2(seed * 31 + k, np.asarray(x) * 2 ** k + 7.3 * k, np.asarray(y) * 2 ** k + 3.1 * k)
        tot += amp
        amp *= gain
    return out / tot * 1.6


def ss(x, a=0.0, b=1.0):
    x = np.clip((np.asarray(x, float) - a) / (b - a), 0.0, 1.0)
    return x * x * (3 - 2 * x)


_PHOTO = {}


def photo_at(R, name, gx, gy):
    """The map's ground photo at a tile position, at the size the map lays it, averaged down to the land picture's own pixels."""
    if name not in _PHOTO:
        im = Image.open(os.path.join(R.HERE, "..", "tiles", "saltmere", name + ".png")).convert("RGB")
        n = int(round(SPAN[name] * TEX))
        _PHOTO[name] = np.asarray(im.resize((n, n), Image.LANCZOS), float) / 255.0
    a = _PHOTO[name]
    n = a.shape[0]
    u, v = np.asarray(gx) / SPAN[name] * n, np.asarray(gy) / SPAN[name] * n
    x0, y0 = np.floor(u).astype(int), np.floor(v).astype(int)
    fx, fy = (u - x0)[..., None], (v - y0)[..., None]
    g = lambda i, j: a[j % n, i % n]
    return (g(x0, y0) * (1 - fx) + g(x0 + 1, y0) * fx) * (1 - fy) + (g(x0, y0 + 1) * (1 - fx) + g(x0 + 1, y0 + 1) * fx) * fy


# ------------------------------------------------------------------ the bank and the ditch

class Land:
    def __init__(self, R, pid, spec, seed):
        self.R, self.spec, self.seed = R, spec, seed & 0xFFFF
        self.U = R.TILE_M * math.sqrt(2)                      # m a tile
        G = np.array(spec["line"], float)
        d = spec.get("ditch", -1)
        d = d if isinstance(d, list) else [d] * (len(G) - 1)
        self.free = bool(spec.get("free"))
        self.segs, along = [], 0.0
        for k, (a, b) in enumerate(zip(G[:-1], G[1:])):
            L = float(np.abs(b - a).sum())
            ax = 0 if a[1] == b[1] else 1
            out = np.array([0.0, float(d[k])]) if ax == 0 else np.array([float(d[k]), 0.0])
            self.segs.append(dict(a=a, t=(b - a) / L, L=L, s0=along, out=out, ax=ax, ditch=d[k]))
            along += L
        self.L = along                                        # tiles
        first, last = self.segs[0], self.segs[-1]
        self.joins = [] if self.free else [dict(ax=first["ax"], at=first["a"][first["ax"]], into=first["t"][first["ax"]], s=0.0, ditch=first["ditch"], line=first["a"][1 - first["ax"]])]
        e = last["a"] + last["t"] * last["L"]
        self.joins.append(dict(ax=last["ax"], at=e[last["ax"]], into=-last["t"][last["ax"]], s=self.L, ditch=last["ditch"], line=e[1 - last["ax"]]))
        self.gate = spec.get("gate")

    def where(self, gx, gy):
        """Metres from the line, along it (tiles) and which side (+1 the ditch's)."""
        gx, gy = np.asarray(gx, float), np.asarray(gy, float)
        best = np.full(gx.shape, 1e9)
        s, side = np.zeros(gx.shape), np.ones(gx.shape)
        for k, q in enumerate(self.segs):
            f = (gx - q["a"][0]) * q["t"][0] + (gy - q["a"][1]) * q["t"][1]
            lo = 0.0 if (k > 0 or self.free) else -9.0
            hi = q["L"] if k < len(self.segs) - 1 else q["L"] + 9.0
            f = np.clip(f, lo, hi)
            dx, dy = gx - q["a"][0] - q["t"][0] * f, gy - q["a"][1] - q["t"][1] * f
            r = np.hypot(dx, dy) * self.U
            take = r < best - 1e-9
            best = np.where(take, r, best)
            s = np.where(take, q["s0"] + f, s)
            side = np.where(take, np.sign(dx * q["out"][0] + dy * q["out"][1] + 1e-9), side)
        return best, s, side

    def near(self, gx, gy):
        """For each join: its share (1 at the join, 0 from 0.45 tile off), the position past it along the axis, its noise's number
        and the metres from its own line (in a corner the nearest wall is the other one: its picture ran out into stripes)."""
        out = []
        for j in self.joins:
            a = (np.asarray(gx, float) if j["ax"] == 0 else np.asarray(gy, float)) - j["at"]
            o = ((np.asarray(gy, float) if j["ax"] == 0 else np.asarray(gx, float)) - j["line"]) * self.U * (1 if j["ditch"] > 0 else -1)
            out.append((1 - ss(np.abs(a), 0.05, 0.45), a, 900 + j["ax"] * 2 + (j["ditch"] > 0), o))
        return out

    def field(self, n, gx, gy, across, scale, octaves=4):
        """Noise number n: the piece's own, and each join's own near it (drawn out `across` the wall 1 / across times). scale: cells
        a metre."""
        v = fbm(self.seed + 977 * n, np.asarray(gx) * self.U * scale + 40, np.asarray(gy) * self.U * scale + 40, octaves)
        for w, a, key, o in self.near(gx, gy):
            v = v * (1 - w) + w * fbm(key + 57 * n, a * self.U * scale + 40, o * across * scale + 40, octaves)
        return v

    def photo(self, name, gx, gy):
        rng = np.random.default_rng(self.seed + 5)
        ox, oy = rng.uniform(0, 8, 2)
        c = photo_at(self.R, name, np.asarray(gx) + ox, np.asarray(gy) + oy)
        for w, a, key, o in self.near(gx, gy):
            k = ss(w + 0.25 * noise2(77, np.asarray(gx) * 9, np.asarray(gy) * 9) * (w > 0) * (w < 1), 0.35, 0.65)[..., None]
            c = c * (1 - k) + k * photo_at(self.R, name, a + (key % 7), o / self.U)
        return c

    def shape(self, gx, gy):
        """The surface: a dict of z (m), dist, s (tiles), side, dig (m), foot (the bank's half-width here), lip (the ditch's outer
        lip, m from the line), cover (how much there is of a bank or ditch at all: 0 in a gate and past a free end)."""
        d, s, side = self.where(gx, gy)
        o = d * side
        env = np.ones(d.shape)                                # 0 at a join: every piece's bank is one shape there
        for w, a, _, _ in self.near(gx, gy):
            env = env * ss(np.abs(a), 0.0, 0.5)
        W = lambda n, sc: noise2(self.seed + 311 * n, s * self.U * sc + 9, np.full(d.shape, 0.5))
        wide = np.where(side < 0, BI * (1 + 0.36 * W(1, 0.62) * env + 0.12 * W(2, 1.9) * env), BO * (1 + 0.14 * W(3, 0.7) * env))
        high = BH * (1 + 0.16 * W(4, 0.5) * env)
        t = d / wide
        lump = self.field(1, gx, gy, 1.0, 0.9, 3)
        tuss = self.field(2, gx, gy, 1.0, 4.2, 3)
        bank = high * (1 - ss(t + 0.13 * lump, 0.2, 1.0)) ** 1.1
        rough = (0.035 * lump + 0.032 * tuss) * ss(1.45 - t) * ss(d, 0.08, 0.3)
        w = DW * (1 + 0.16 * W(5, 0.8) * env)
        c = BO + 0.1 + DW / 2 + 0.1 * W(6, 0.6) * env
        c = c + 0.13 * self.field(8, gx, gy, 0.2, 0.8, 2)
        x = np.abs(o - c + 0.085 * self.field(3, gx, gy, 1.0, 2.0, 3)) / (w / 2)
        deep = DD * (1 + 0.2 * W(7, 0.7) * env)
        dig = deep * (1 - ss(x, 0.42, 1.0)) * (o > 0)
        cover, bcover = np.ones(d.shape), np.ones(d.shape)
        wob = 0.1 * noise2(self.seed + 8, np.asarray(gx) * 5, np.asarray(gy) * 5)
        if self.gate:
            g0, g1 = self.gate
            m = np.maximum(ss(g0 + 0.02 + wob * 0.3 - s, 0.0, 0.5), ss(s - g1 + 0.02 + wob * 0.3, 0.0, 0.5))
            bcover = m
            cover = np.maximum(ss(g0 - 0.15 + wob - s, 0.0, 1.15), ss(s - g1 - 0.15 + wob, 0.0, 1.15))
        sand = np.zeros(d.shape)
        if self.free:                                         # a shore end: the bank comes down, the ditch fills with sand
            r = s - np.where(s <= 0.001, d / self.U, 0.0)     # (tiles from the end, on round past it)
            bcover = 0.1 + 0.9 * ss(r + wob, 0.15, 1.75)
            cover = ss(r + wob, 0.35, 2.0)              # (stopping short it was a dark hook cut in the sand)
            sand = 1 - ss(r + 1.6 * wob + 0.16 * lump, 0.7, 1.5)
        rim = 0.075 * np.exp(-((o - c - w / 2 - 0.1) / 0.17) ** 2) * (1 + 0.6 * tuss)       # what was thrown out over the far lip
        z = np.maximum((bank + rough) * bcover, -0.02) - dig * cover + rim * cover
        return dict(z=z, d=d, s=s, side=side, o=o, dig=dig * cover, foot=wide, lip=c + w / 2, t=t, sand=sand, lump=lump, tuss=tuss,
                    bcover=bcover, cover=cover, deep=deep)

    def height(self, gx, gy):
        return self.shape(np.atleast_1d(np.asarray(gx, float)), np.atleast_1d(np.asarray(gy, float)))["z"]

    def paint(self, gx, gy, q=None):
        """The land's colour (sRGB), how much of it covers the map's own ground, how wet it is, and how much is grass."""
        q = q or self.shape(gx, gy)
        o, d = q["o"], q["d"]
        fine = self.field(4, gx, gy, 1.0, 7.0, 4)
        mid = self.field(5, gx, gy, 1.0, 1.5, 4)
        grass = self.photo("grass", gx, gy)
        soil = self.photo("soil", gx, gy)
        soil = soil * 0.55 + soil.mean(-1, keepdims=True) * np.array([1.2, 0.98, 0.74]) * 0.45
        mud = self.photo("mud", gx, gy)
        m = grass.mean(-1, keepdims=True)
        grass = np.clip(m + (grass - m) * np.array([1.0, 1.0, 1.25]), 0, 1)
        gm = _PHOTO["grass"].mean((0, 1))
        grass = np.clip(gm + (grass - gm) * GRAIN, 0.01, 1)
        grass = np.where(grass > gm * 1.25, gm * 1.25 + (grass - gm * 1.25) * 0.5, grass)      # (the slope faces the sun: its pale blades glared)
        grass = grass * (0.98 + 0.1 * mid[..., None] + 0.05 * q["lump"][..., None])
        # worn bare on the slopes in places, trodden and damp along the stakes' feet
        worn = ss(mid + 0.35 * fine - 0.15 * np.abs(q["t"] - 0.6), 0.42, 0.62) * ss(1.15 - q["t"], 0, 0.3) * (o < BO)
        crest = 1 - ss(d + 0.07 * fine, 0.12, 0.3)
        earth = np.clip(np.maximum(worn * 0.92, crest * 0.8), 0, 1)
        dirt = soil * (1.12 + 0.18 * fine[..., None]) * (1 - 0.3 * crest[..., None])
        col = grass * (1 - earth[..., None]) + dirt * earth[..., None]
        # the ditch: cut earth, darker with depth, its beds showing in the walls; its floor mud, wet where it lies lowest
        k = q["dig"] / DD
        cut = ss(k + 0.2 * fine + 0.1 * mid, 0.16, 0.34)
        beds = 1 + 0.16 * np.sin(k * 17 + 2.2 * q["lump"]) * ss(k, 0.1, 0.3) * (1 - ss(k, 0.7, 0.95))
        wall = soil * (1.32 + 0.3 * fine + 0.12 * mid)[..., None] * beds[..., None] * (1 - 0.34 * k[..., None])
        wall = wall * (1 - 0.4 * np.exp(-((k - 0.2) / 0.11) ** 2) * ss(mid + 0.6, 0.2, 0.7))[..., None]       # the turf hangs over the cut
        floor = ss(k + 0.06 * fine, 0.72, 0.95)
        wet = floor * ss(self.field(6, gx, gy, 1.0, 0.55, 3) + 0.25 * fine, -0.05, 0.4)
        bed = mud * (1.12 + 0.2 * fine[..., None]) * (1 - 0.42 * wet[..., None])
        inside = wall * (1 - floor[..., None]) + bed * floor[..., None]
        moss = ss(mid - 0.4 * fine, 0.3, 0.8) * (1 - floor) * 0.45            # weeds take back a cut's walls in patches
        inside = inside * (1 - moss[..., None]) + grass * 0.72 * moss[..., None]
        col = col * (1 - cut[..., None]) + inside * cut[..., None]
        green = (1 - earth) * (1 - cut)
        # past the foot and past the lip the grass thins into the meadow, broken by its own tussocks
        reach = np.where(o > 0, q["lip"] + SK, q["foot"] + SK)
        e = (reach - d) / SK
        al = ss(e * 1.25 - 0.12 + (0.42 * fine + 0.3 * mid) * ss(2.2 - e, 0, 1.2), 0.0, 0.85)
        al = np.where(d < reach + 0.2, al, 0.0)
        if self.gate:                                          # nothing of the bank lies in the way through
            al = al * ss(q["bcover"] + 0.25 * fine, 0.02, 0.35)
        if self.free:                                          # sand blown over the end, and the beach's own past it
            sand = self.photo("sand", gx, gy) * (1 + 0.08 * fine[..., None])
            silt = ss(o - BO, 0, 0.2) * (1 - ss(q["s"] + 0.3 * mid + 0.12 * fine, 1.3, 1.95))      # and washed into the ditch's mouth
            sand = sand * (1 + 0.22 * ss(q["dig"], 0.02, 0.2))[..., None]      # (the hollow lies in the wall's shade)
            sd = ss(np.maximum(q["sand"], silt) + 0.22 * fine, 0.25, 0.75)
            col = col * (1 - sd[..., None]) + sand * sd[..., None]
            edge = ss(1 - e + 0.45 * fine + 0.5 * ss(o - BO, 0.5, 1.2), 0.3, 0.8) * (1 - ss(q["s"] + 0.2 * mid, 1.15, 1.95)) * 0.9      # the grass gives out into the sand, not at a line
            col = col * (1 - edge[..., None]) + sand * edge[..., None]
            green = green * (1 - sd) * (1 - 0.7 * edge)
            held = np.maximum(ss(0.95 - d + 0.35 * fine, 0.0, 0.6), ss(q["dig"] + 0.03 * fine, 0.01, 0.12))      # (clear over the cut, the
            al = np.maximum(al, ss(q["dig"], 0.03, 0.14)) * (1 - sd * (1 - held))                        # ditch ended at the join in a dark notch)
        return np.clip(col, 0, 1), np.clip(al, 0, 1), np.clip(wet, 0, 1), np.clip(green * al, 0, 1)

    def grid(self, step):
        G = np.array(self.spec["line"], float)
        r = (max(BO + 0.1 + DW * 1.2, BI * 1.5) + SK + 0.2) / self.U
        lo, hi = G.min(0) - r, G.max(0) + r
        for j in self.joins:                                  # cut at a join, a hair under the neighbour
            if j["into"] > 0:
                lo[j["ax"]] = j["at"] - OVER
            else:
                hi[j["ax"]] = j["at"] + OVER
        n = [max(2, int(round((hi[k] - lo[k]) / step)) + 1) for k in (0, 1)]
        return lo, hi, np.linspace(lo[0], hi[0], n[0]), np.linspace(lo[1], hi[1], n[1])

    def mesh(self, parts, tmp_png):
        R = self.R
        lo, hi, xs, ys = self.grid(1.0 / TEX)
        X, Y = np.meshgrid(xs, ys)                            # rows: gy
        col, al, wet, green = self.paint(X, Y)
        rgba = np.concatenate([col, al[..., None]], -1)
        Image.fromarray((np.clip(rgba, 0, 1) * 255 + 0.5).astype(np.uint8), "RGBA").save(tmp_png)
        Image.fromarray((wet * 255).astype(np.uint8), "L").save(tmp_png[:-4] + "_wet.png")
        parts.land_png = tmp_png
        parts.green = (xs, ys, green, al)
        lo, hi, xs, ys = self.grid(STEP)
        X, Y = np.meshgrid(xs, ys, indexing="ij")
        q = self.shape(X, Y)
        _, a, _, _ = self.paint(X, Y, q)
        V = R.world(X, Y, q["z"] + 0.004, R.TILE_M)
        n, m = X.shape
        keep = 0.35 if os.environ.get("RENDER_GREY") else 0.004
        i, j = np.meshgrid(np.arange(n - 1), np.arange(m - 1), indexing="ij")
        on = np.maximum(np.maximum(a[:-1, :-1], a[1:, 1:]), np.maximum(a[1:, :-1], a[:-1, 1:])) > keep
        k = (i * m + j)[on]
        F = np.stack([k, k + 1, k + m + 1, k + m], 1)          # (world's y falls as gx and gy grow: this way up)
        uv = np.stack([(X - lo[0]) / (hi[0] - lo[0]), 1 - (Y - lo[1]) / (hi[1] - lo[1])], -1)
        parts.add("bank", V.reshape(-1, 3), F.tolist(), "land", uv=uv.reshape(-1, 2), cls="body")

    def point(self, s, o=0.0):
        """Grid position s tiles along the line and o metres off it, toward the ditch."""
        for q in self.segs:
            if s <= q["s0"] + q["L"] + 1e-9 or q is self.segs[-1]:
                return q["a"] + q["t"] * (s - q["s0"]) + q["out"] * o / self.U
        return None


def land_material(parts):
    """The land's picture on its mesh: its alpha, its wet floor's shine, its own relief from its light and dark."""
    import bpy
    m = bpy.data.materials.new("land")
    m.use_nodes = True
    nt = m.node_tree
    b, out = nt.nodes["Principled BSDF"], nt.nodes["Material Output"]
    im = nt.nodes.new("ShaderNodeTexImage")
    im.image = bpy.data.images.load(parts.land_png)
    im.extension = "EXTEND"
    we = nt.nodes.new("ShaderNodeTexImage")
    we.image = bpy.data.images.load(parts.land_png[:-4] + "_wet.png")
    we.image.colorspace_settings.name = "Non-Color"
    we.extension = "EXTEND"
    fl = nt.nodes.new("ShaderNodeMix")                         # `flat`: lit as the map's own ground is
    fl.data_type, fl.blend_type = "RGBA", "MULTIPLY"
    s = parts.R.sock
    s(fl.inputs, "Factor_Float").default_value = 1.0
    k = parts.flat * GRASS_K
    s(fl.inputs, "B_Color").default_value = (k, k, k, 1)
    nt.links.new(im.outputs["Color"], s(fl.inputs, "A_Color"))
    nt.links.new(s(fl.outputs, "Result_Color"), b.inputs["Base Color"])
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = 0.95, 0.24
    nt.links.new(we.outputs["Color"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], b.inputs["Roughness"])
    bw = nt.nodes.new("ShaderNodeRGBToBW")
    nt.links.new(im.outputs["Color"], bw.inputs["Color"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = 0.5, 0.05
    nt.links.new(bw.outputs["Val"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    tr, ms = nt.nodes.new("ShaderNodeBsdfTransparent"), nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(im.outputs["Alpha"], ms.inputs["Fac"])
    nt.links.new(tr.outputs["BSDF"], ms.inputs[1])
    nt.links.new(b.outputs["BSDF"], ms.inputs[2])
    nt.links.new(ms.outputs["Shader"], out.inputs["Surface"])
    return m


GRAIN = 1.45                      # the photo's own contrast, which the render's light and blades wash out
GRASS_K = 0.9                     # the land's tone over the map's photo (matched in the game's own shots)
BLADES = 620                      # grass blades to a square metre of the bank


def grass(parts, land, rng):
    """Blades over the bank in tussocks, coloured from the grass photo itself; long along the stakes' feet and over the ditch's lip."""
    R = parts.R
    xs, ys, green, al = parts.green
    area = (xs[-1] - xs[0]) * (ys[-1] - ys[0]) * land.U ** 2
    n = int(area * BLADES / 24)
    cx, cy = rng.uniform(xs[0], xs[-1], n), rng.uniform(ys[0], ys[-1], n)
    look = lambda A, x, y: A[np.clip(((y - ys[0]) / (ys[-1] - ys[0]) * (len(ys) - 1)).astype(int), 0, len(ys) - 1),
                             np.clip(((x - xs[0]) / (xs[-1] - xs[0]) * (len(xs) - 1)).astype(int), 0, len(xs) - 1)]
    q = land.shape(cx, cy)
    lush = 0.35 + 0.65 * ss(q["lump"], -0.5, 0.6) + 0.5 * (np.abs(q["d"] - 0.24) < 0.12) + 0.45 * (np.abs(q["o"] - BO - 0.08) < 0.16) + 0.6 * (np.abs(q["o"] - q["lip"] + 0.02) < 0.16)
    keep = rng.random(n) < look(green, cx, cy) * np.clip(lush, 0, 1)
    cx, cy, lush = cx[keep], cy[keep], lush[keep]
    per = rng.integers(14, 36, len(cx))
    k = np.repeat(np.arange(len(cx)), per)
    bx = cx[k] + rng.normal(0, 0.05, len(k)) / land.U
    by = cy[k] + rng.normal(0, 0.05, len(k)) / land.U
    q = land.shape(bx, by)
    for j in land.joins:                                       # (a tussock at a join leans over it, it does not stand past it)
        b = (bx if j["ax"] == 0 else by) - j["at"]
        np.copyto(b, b)
    B = R.world(bx, by, q["z"], R.TILE_M)
    tall = rng.uniform(0.045, 0.13, len(k)) * (0.75 + 0.5 * lush[k]) * np.where(rng.random(len(k)) < 0.05, 2.1, 1.0)
    a = rng.uniform(0, 2 * math.pi, len(k))
    wide = np.stack([np.cos(a), np.sin(a), np.zeros(len(k))], 1) * rng.uniform(0.006, 0.012, len(k))[:, None]
    lean = np.stack([rng.normal(0, 0.45, len(k)), rng.normal(0, 0.45, len(k)), np.ones(len(k))], 1) * tall[:, None]
    V = np.stack([B - wide, B + wide, B + lean], 1).reshape(-1, 3)
    F = np.arange(len(V)).reshape(-1, 3)
    src = _PHOTO["grass"].reshape(-1, 3)
    c = src[rng.integers(0, len(src), len(k))] ** 2.2
    c = c * 0.6 + (src.mean(0) ** 2.2) * 0.4
    c = c * (parts.flat * GRASS_K * 1.12 * np.exp(rng.normal(0, 0.3, (len(k), 1))) * np.array([1.0, 1.0, 0.8]))
    dry = (tall > 0.19)[:, None]
    c = np.where(dry, c * np.array([1.5, 1.25, 1.0]), c)
    C = np.repeat(c[:, None], 3, 1) * np.array([0.72, 0.72, 1.12])[None, :, None]
    parts.add("tufts", V, F.tolist(), "plant", tint=np.concatenate([C.reshape(-1, 3), np.zeros((len(V), 1))], 1))


# ------------------------------------------------------------------ timber

def tube(parts, P, r, tint, mat="timber", sides=7, name="limb", grain=0.0, rng=None):
    """A round limb along the points P (n, 3), its radius r a number or one a point; its ends closed."""
    P = np.asarray(P, float)
    n = len(P)
    r = np.broadcast_to(np.asarray(r, float), (n,))
    T = np.gradient(P, axis=0)
    T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-9
    up = np.array([0, 0, 1.0]) if abs(T[0][2]) < 0.9 else np.array([1.0, 0, 0])
    e1 = np.cross(T, up)
    e1 /= np.linalg.norm(e1, axis=1, keepdims=True) + 1e-9
    e2 = np.cross(e1, T)
    a = np.linspace(0, 2 * math.pi, sides + 1)
    run = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    V = P[:, None] + (np.cos(a)[None, :, None] * e1[:, None] + np.sin(a)[None, :, None] * e2[:, None]) * r[:, None, None]
    u0, v0 = (rng.uniform(0, 1, 2) if rng is not None else (0.0, 0.0))
    uv = np.stack(np.broadcast_arrays(u0 + run[:, None] / 1.8, v0 + 0.08 * a[None] / (2 * math.pi)), -1)
    C = np.ones((n, sides + 1, 1)) * np.asarray(tint[:3], float)
    if grain and rng is not None:
        sd = int(rng.integers(1, 9999))
        C = C * (1 + grain * fbm(sd, a[None] * 1.4 + 20, run[:, None] * 1.1 + 5, 3))[..., None]
    F = parts.R.grid_faces(n, sides + 1)
    F += [[(n - 1) * (sides + 1) + i for i in range(sides)], [i for i in range(sides)][::-1]]
    T4 = np.concatenate([C.reshape(-1, 3), np.zeros((n * (sides + 1), 1))], 1)
    parts.add(name, V.reshape(-1, 3), F, mat, uv=uv.reshape(-1, 2), tint=T4)


def trunk(parts, rng, p, t, n, h, w, d, tone, lean=(0.0, 0.0), pt=0.28, foot=-0.3, face=None, broken=False, name="stake"):
    """One stake: a young trunk split down its length, h metres over p (world, on the bank). t along the wall, n toward the face
    seen. face: "split" (its flat heart toward us), "round" (its back), None: either. Its own section, grain, checks and knots,
    axe-cut to a point; damp and dark at the foot, silvered toward the point."""
    M = 20
    th = np.linspace(0, 2 * math.pi, M, endpoint=False) + rng.uniform(0, 0.3)
    sd = int(rng.integers(1, 60000))
    face = face or ("split" if rng.random() < 0.45 else "round")
    body = h - pt
    zs = np.concatenate([np.arange(foot, body - 0.02, 0.05), [body]])
    rows = [(z, 1.0, 0.0) for z in zs]
    tip = np.array([rng.uniform(-0.22, 0.22) * w, rng.uniform(-0.2, 0.2) * d])
    end = 0.5 if broken else 0.1
    rows += [(body + pt * f, 1 - (1 - end) * f ** 1.08, f) for f in (0.02, 0.34, 0.67, 1.0)]
    Z = np.array([r[0] for r in rows])
    Sc = np.array([r[1] for r in rows])
    Fp = np.array([r[2] for r in rows])
    lob = 1 + 0.05 * np.sin(2 * th + rng.uniform(0, 6)) + 0.035 * np.sin(3 * th + rng.uniform(0, 6))
    x, y = np.cos(th) * w / 2 * lob, np.sin(th) * d / 2 * lob
    x, y = np.tile(x, (len(Z), 1)), np.tile(y, (len(Z), 1))
    ridg = fbm(sd, th[None] * 2.6 + 11, Z[:, None] * 0.9 + 30, 3)                        # the grain: long ridges
    grow = 1 + 0.07 * ridg - 0.05 * np.clip(Z, 0, None)[:, None] / h
    x, y = x * grow, y * grow
    planes = [(0.0, 0.47 * w), (math.pi, 0.47 * w)]                                       # its neighbours' sides, dressed to meet
    if face == "split":
        planes.append((math.pi / 2 + rng.uniform(-0.3, 0.3), d * rng.uniform(0.16, 0.26)))
    for phi, c in planes:
        cx, cy = math.cos(phi), math.sin(phi)
        over = np.maximum(x * cx + y * cy - c * (1 + 0.05 * ridg), 0)
        x, y = x - over * cx, y - over * cy
    C = np.ones((len(Z), M, 3)) * np.asarray(tone, float)
    streak = fbm(sd + 1, th[None] * 3.4 + 5, Z[:, None] * 0.7 + 3, 3)
    C *= (1 + 0.42 * streak)[..., None]
    C *= np.clip(1 + 0.3 * noise2(sd + 7, th[None] * 9 + 2, Z[:, None] * 0.8 + 4), 0.5, 1.5)[..., None]      # the grain's own lines
    C *= (1 + 0.16 * noise2(sd + 2, th[None] * 0.6 + 9, Z[:, None] * 2.1 + 9))[..., None]
    for _ in range(rng.integers(1, 4)):                        # checks: dark splits along the grain
        a0, z0, ln = rng.uniform(0.1, 0.9) * math.pi, rng.uniform(0.1, max(0.15, body * 0.75)), rng.uniform(0.35, 1.1)
        k = np.exp(-((np.angle(np.exp(1j * (th - a0 - 0.05 * ridg)))) / 0.16) ** 2) * ss(Z[:, None], z0, z0 + 0.12) * (1 - ss(Z[:, None], z0 + ln - 0.12, z0 + ln))
        x, y = x * (1 - 0.13 * k), y * (1 - 0.13 * k)
        C *= (1 - 0.62 * k)[..., None]
    for _ in range(rng.poisson(1.1)):                          # knots
        a0, z0 = rng.uniform(0.15, 0.85) * math.pi, rng.uniform(0.2, max(0.25, body * 0.95))
        r = np.hypot(np.angle(np.exp(1j * (th - a0))) * w / 2, (Z[:, None] - z0) * 0.8) / rng.uniform(0.022, 0.036)
        x, y = x * (1 + 0.09 * np.exp(-(r / 1.4) ** 2)), y * (1 + 0.09 * np.exp(-(r / 1.4) ** 2))
        C *= (1 - 0.55 * np.exp(-r ** 2) + 0.16 * np.exp(-((r - 1.7) / 0.6) ** 2))[..., None]
    hz = Z[:, None]
    edge = 0.1 * noise2(sd + 3, th[None] * 1.5, 0.5 + 0 * hz)
    damp = 0.6 + 0.4 * ss(hz + edge, 0.02, 0.5)
    C *= damp[..., None]
    moss = ss(noise2(sd + 4, th[None] * 1.2 + 3, hz * 2.5) + 0.5 - hz * 1.5, 0.35, 0.9)[..., None] * 0.5
    C = C * (1 - moss) + C.mean(-1, keepdims=True) * np.array([0.92, 1.12, 0.62]) * moss
    silver = (0.42 * ss(hz + 2 * edge, 0.75, h) * rng.uniform(0.5, 1.2))[..., None]
    C = C * (1 - silver) + C.mean(-1, keepdims=True) * np.array([1.5, 1.52, 1.5]) * silver
    # the point: three or four axe cuts, paler wood, their edges kept
    nf = int(rng.integers(3, 5))
    turn = rng.uniform(0, 2 * math.pi)
    fac = np.cos(math.pi / nf) / np.cos((th - turn) % (2 * math.pi / nf) - math.pi / nf)
    f = Fp[:, None]
    q = np.clip(f * 1.6, 0, 1)
    x = x * Sc[:, None] * (1 - q + q * fac) + tip[0] * f
    y = y * Sc[:, None] * (1 - q + q * fac) + tip[1] * f
    C *= (1 + 0.32 * (f > 0.01) * rng.uniform(0.6, 1.1))[..., None]
    zz = np.broadcast_to(hz, x.shape).copy()
    if broken:                                                 # snapped: long splinters, dark in the break
        zz += np.where(f > 0.3, rng.uniform(-0.16, 0.1, (1, M)), 0)
        C *= np.where(f > 0.6, 0.7, 1.0)[..., None]
    sway = 0.006 * noise2(sd + 5, hz * 1.3, 0.5 + 0 * hz)
    P = (p + np.asarray(t) * (x + sway + lean[0] * hz)[..., None] + np.asarray(n) * (y + lean[1] * hz)[..., None]
         + np.array([0, 0, 1.0]) * zz[..., None])
    u0, v0 = rng.uniform(0, 1, 2)
    uv = np.stack(np.broadcast_arrays(u0 + hz / 1.8, v0 + 0.1 * th[None] / (2 * math.pi)), -1)
    flip = np.dot(np.cross(t, n), np.array([0, 0, 1.0])) < 0

    def put(a, b, mat, cap):
        m = b - a
        V = np.concatenate([P[a:b].reshape(-1, 3), P[b - 1].mean(0, keepdims=True)])
        T = np.concatenate([C[a:b].reshape(-1, 3), C[b - 1].mean(0, keepdims=True) * (0.55 if broken else 1.0)])
        UV = np.concatenate([uv[a:b].reshape(-1, 2), uv[b - 1].mean(0, keepdims=True)])
        i, j = np.meshgrid(np.arange(m - 1), np.arange(M), indexing="ij")
        Fq = np.stack([i * M + j, i * M + (j + 1) % M, (i + 1) * M + (j + 1) % M, (i + 1) * M + j], -1).reshape(-1, 4).tolist()
        if cap:
            Fq += [[(m - 1) * M + j, (m - 1) * M + (j + 1) % M, m * M] for j in range(M)]
        if flip:
            Fq = [g[::-1] for g in Fq]
        parts.add(name, V, Fq, mat, uv=UV, tint=np.concatenate([T, np.zeros((len(T), 1))], 1), cls="body")
    put(0, len(zs), "timber", False)
    put(len(zs) - 1, len(Z), "wood", True)


def rope(parts, rng, q, t, n, r, back):
    """Withies round a rail and the stake behind it: q the rail's centre, r its radius, back how deep the stake is. Two or three
    turns seen from the front, slack and worn, going in between the stakes on either side."""
    up = np.array([0, 0, 1.0])
    col = np.array([0.15, 0.112, 0.066]) * rng.uniform(0.65, 1.2)
    slant = rng.uniform(-0.35, 0.35)
    for k in range(int(rng.integers(2, 4))):
        c = (k - 1) * rng.uniform(0.022, 0.03)
        a = np.linspace(-0.95, 0.95, 7) * math.pi / 2 * 1.15
        rr = r + 0.012
        P = q + t * (c + slant * 0.05) + (np.cos(a)[:, None] * n + np.sin(a)[:, None] * up) * rr + t * (np.sin(a) * slant * 0.045)[:, None]
        P = np.concatenate([P[:1] - n * back * 0.4 - t * 0.01, P, P[-1:] - n * back * 0.4 + t * 0.01])
        tube(parts, P, 0.0115, list(col * rng.uniform(0.8, 1.2)), mat="plant", sides=5, name="lashing")
    if rng.random() < 0.3:                                     # a loose end
        P = q + n * (r + 0.02) + t * np.linspace(0, 0.03, 4)[:, None] - up * (np.linspace(0, 1, 4) ** 1.2 * rng.uniform(0.08, 0.17))[:, None]
        tube(parts, P, 0.008, list(col), mat="plant", sides=4, name="lashing")


def rail(parts, rng, A, B, tone, r=0.047, fixed=(True, True), crook=0.055, sag=0.012):
    """A pole from A to B, a little crooked and tapering between; at a join (fixed) it leaves straight and at one size."""
    L = float(np.linalg.norm(B - A))
    m = max(4, int(L / 0.12) + 1)
    f = np.linspace(0, 1, m)
    e = np.ones(m)
    e *= ss(f * L, 0, 0.5) if fixed[0] else 1
    e *= ss((1 - f) * L, 0, 0.5) if fixed[1] else 1
    sd = int(rng.integers(1, 60000))
    P = A + (B - A) * f[:, None]
    P[:, 2] += crook * noise2(sd, f * L * 0.8 + 3, 0.5) * e - sag * np.sin(math.pi * f) * L * e
    R_ = r * (1 + 0.16 * noise2(sd + 1, f * L * 1.7 + 2, 0.5) * e)
    tube(parts, P, R_, [tone * k for k in (1.0, 0.97, 0.9)], sides=9, name="rail", grain=0.35, rng=rng)
    for _ in range(rng.poisson(L * 0.6)):                      # stubs of cut branches
        i = int(rng.integers(1, m - 1))
        a = rng.uniform(0, 2 * math.pi)
        v = np.array([math.cos(a) * 0.4, -abs(math.sin(a)), rng.uniform(-0.3, 0.8)])
        tube(parts, [P[i], P[i] + v / np.linalg.norm(v) * (R_[i] + 0.022)], [0.02, 0.014], [tone * 1.2] * 3, sides=6, name="stub", rng=rng)


TONE = (3.7, 3.1, 2.35)            # the stakes' tone over the houses' dark timber photo


def tone_of(rng, k=1.0):
    """A stake's own colour: older or newer, browner or greyer than the next."""
    g = k * math.exp(rng.normal(0, 0.17))
    h = rng.normal(0, 0.05)
    return np.array(TONE) * g * np.array([1 + h, 1.0, 1 - 1.3 * h])


def stake_line(rng, a, b, unit):
    """[(middle, width)] filling a..b (m): alike (regular), or each its own."""
    n = max(1, int(round((b - a) / unit)))
    if STAKES == "regular":
        w = np.full(n, 1.0)
    else:
        w = np.clip(rng.lognormal(0, 0.3, n), 0.58, 1.7)
    w = w / w.sum() * (b - a)
    e = a + np.concatenate([[0], np.cumsum(w)])
    return [((e[i] + e[i + 1]) / 2, w[i]) for i in range(n)]


# ------------------------------------------------------------------ a piece

def stone_at(parts, rng, land, g, r, z=None, tint=None, squash=(1, 0.85, 0.6)):
    R = parts.R
    R.rock_lump(parts, rng, "stone", np.array(g), r, squash)
    e = parts.list[-1]
    e[1][:, 2] += (float(land.height(g[0], g[1])[0]) if z is None else z) - r * 0.18
    e[5][:, :3] *= np.array(tint if tint is not None else (1.25, 1.2, 1.1)) * rng.uniform(0.8, 1.15)


def broken_stone(parts, rng, land, g, r, tint):
    """A sharp-cornered stone bedded in the shore's sand (rock_lump's are scree, soft as clods at this size)."""
    R = parts.R
    V0, F = R.ico(3)
    V = R.facets(V0 * (1 + rng.uniform(-0.03, 0.03, (len(V0), 1))), rng, 13, (0.5, 0.82)) * np.array([1, rng.uniform(0.65, 0.95), rng.uniform(0.6, 0.85)]) * r
    a, b = rng.uniform(0, 2 * math.pi), rng.normal(0, 0.3)
    V = V @ np.array([[1, 0, 0], [0, math.cos(b), math.sin(b)], [0, -math.sin(b), math.cos(b)]])
    V = V @ np.array([[math.cos(a), math.sin(a), 0], [-math.sin(a), math.cos(a), 0], [0, 0, 1]])
    z = float(land.height(g[0], g[1])[0])
    up = ss(V[:, 2] / r, -0.25, 0.15)[:, None]                 # damp where it meets the sand
    V = V + R.world(np.array(g[0]), np.array(g[1]), np.array(z), R.TILE_M) + np.array([0, 0, r * rng.uniform(0.0, 0.3)])
    parts.add("stone", V, F, "box", tint=np.concatenate([np.asarray(tint) * (0.55 + 0.45 * up), np.zeros((len(V), 1))], 1))


def ghosts(parts, land, geo):
    """The neighbours' stakes past each join, unseen: their shade and their shadow. Three metres: as far as a stake's shadow falls."""
    R = parts.R
    W, cum, at = geo
    rng = np.random.default_rng(3)
    n0 = len(parts.list)
    LT = land.U
    for k, j in enumerate(land.joins):
        s = 0.02 if j["s"] == 0.0 else cum[-1] - 0.02
        p, t, n = at(s)
        d = -t if j["s"] == 0.0 else t
        base = at(0.0)[0] if j["s"] == 0.0 else W[-1]
        for i in range(int(3.2 / (LT / 6))):
            q = base + d * ((i + 0.5) * LT / 6 + 0.045)            # (clear of the last stake's side: it went black)
            q = np.array([q[0], q[1], 0.0])
            R.stake(parts, rng, q, t, n, R.RAMP_H + BH, [1, 1, 1], w=0.3, d=0.16, foot=-0.05)
    for i in range(n0, len(parts.list)):
        parts.list[i] = ("ghost",) + parts.list[i][1:]


def leaf(parts, rng, land, hinge, u, m, wl, h):
    """A gate's leaf hung at `hinge` (its stile's foot): a squared stile that takes the hinges, split boards on two ledges, a
    brace up from the hinge's foot. u along it from the stile, m the face that carries the ledges."""
    R = parts.R
    up = np.array([0, 0, 1.0])
    k = 1.0
    R.hewn_post(parts, rng, hinge, u, h + 0.02, 0.13, 0.12, list(tone_of(rng, k)), foot=0.0, point=0.06, name="stile", chamf=0.02, bleach=0.3)
    for s, w in stake_line(rng, 0.075, wl, 0.225):
        g = tone_of(rng, k)
        hh = h - 0.12 + (rng.uniform(-0.05, 0.05) if STAKES != "regular" else 0) - 0.05 * s / wl
        trunk(parts, rng, hinge + u * s, u, m, hh, w * 1.02, 0.1, g, pt=0.2, foot=rng.uniform(0.0, 0.04), face="split", name="board")
    for z in (0.42, 1.2):
        R.block(parts, rng, "ledge", hinge + up * z + m * 0.075, u, up, m, -0.04, wl - 0.03, -0.055, 0.055, -0.03, 0.03,
                list(tone_of(rng, 0.95)), chamf=0.012, chip=0.015, cracks=(1,), step=0.1)
        for s in np.arange(0.2, wl, 0.42):                     # its clenched nails
            q = hinge + u * s + up * (z + rng.uniform(-0.02, 0.02)) + m * 0.105
            R.wbox(parts, "nail", q, u, up, m, (0.022, 0.022, 0.012), [0.05, 0.04, 0.035, 0.0], mat="plant")
        iron = [0.07, 0.055, 0.045, 0.0]                       # the strap that holds it to the post, round the stile
        R.block(parts, rng, "strap", hinge + up * (z + 0.13) + m * 0.085, u, up, m, -0.2, 0.5, -0.024, 0.024, -0.005, 0.005, iron,
                mat="plant", chamf=0.002, chip=0.004, rough=0.001, ends=0.004, step=0.1)
    a, b = hinge + u * 0.1 + up * 0.44 + m * 0.085, hinge + u * (wl * 0.93) + up * 1.16 + m * 0.085
    d = (b - a) / np.linalg.norm(b - a)
    R.block(parts, rng, "brace", a, d, np.cross(m, d), m, 0, float(np.linalg.norm(b - a)), -0.045, 0.045, -0.022, 0.022,
            list(tone_of(rng, 0.95)), chamf=0.01, chip=0.012, cracks=(1,), step=0.1)


def gateway(parts, rng, land, geo, op, spec):
    """The posts, the beam, the two leaves and the lantern."""
    R = parts.R
    W, cum, at = geo
    LT = land.U
    up = np.array([0, 0, 1.0])
    s0, s1 = op[0] * LT, op[1] * LT
    pw = 0.14
    for ps in (s0, s1):
        p, t, n = at(ps)
        R.hewn_post(parts, rng, p, t, R.GATE_H, 2 * pw * rng.uniform(0.98, 1.1), 2 * pw, list(tone_of(rng, 1.02)), foot=-0.2, point=0.2,
                    lean=t * rng.uniform(0.02, 0.04) * rng.choice([-1, 1]), name="gatepost", chamf=0.045, cracks=(0, 1), bleach=0.35)
        for a in np.linspace(0, 2 * math.pi, 7)[:-1] + rng.uniform(0, 1):       # packing stones round its foot
            q = p + np.array([math.cos(a), math.sin(a), 0]) * rng.uniform(0.2, 0.3)
            g = ((q[0] / R.TILE_M - q[1] / R.TILE_M) / 2, (-q[0] / R.TILE_M - q[1] / R.TILE_M) / 2)
            stone_at(parts, rng, land, g, rng.uniform(0.05, 0.1), tint=(1.1, 1.0, 0.85))
    p, t, n = at((s0 + s1) / 2)
    zl = R.GATE_H - 0.42
    l0, l1 = -(s1 - s0) / 2 - 0.33, (s1 - s0) / 2 + 0.29
    R.block(parts, rng, "lintel", p + up * zl, t, n, up, l0, l1, -0.11, 0.11, -0.12, 0.12, list(tone_of(rng, 1.05)), chamf=0.035, chip=0.035,
            rough=0.006, sag=0.04, cracks=(0, 1), ends=0.03, step=0.08)
    for ps in (s0, s1):
        f = (ps - (s0 + s1) / 2 - l0) / (l1 - l0)
        dz = zl - 0.04 * 4 * f * (1 - f)
        for k in (-1, 0, 1):                                   # the beam lashed to its post, over a peg
            a = np.linspace(-0.95, 0.95, 9) * math.pi / 2
            P = at(ps)[0] + n * 0.02 + t * k * 0.05 + (np.cos(a)[:, None] * n * 0.13 + np.sin(a)[:, None] * up * 0.15) + up * dz
            tube(parts, P, 0.016, [0.15, 0.112, 0.066], mat="plant", sides=5, name="lashing")
    wl = (s1 - s0) / 2 - 0.2
    for ps, sg in ((s0, -1), (s1, 1)):                         # hung on the posts' face, swung open into the face seen
        ang = math.radians(72 + rng.uniform(-5, 5))
        pp, tt, nn = at(ps)
        u = tt * sg * math.cos(ang) + nn * math.sin(ang)
        m = np.cross(up, u)
        m = m if np.dot(m, nn) > 0 else -m
        hinge = pp + nn * (pw + 0.055) - tt * sg * 0.02 + up * 0.07
        leaf(parts, rng, land, hinge, u, m, wl, R.RAMP_H - 0.05)
        b = u + tt * sg                                        # the wedge between the open leaf and the wall
        parts.bounce.append(hinge + b / np.linalg.norm(b) * 0.85 + up * 0.95)
    parts.glass = R.lantern(parts, at(s1)[0], n, t, 2.12)


def build(R, pid, spec, seed, n=0, tmp=None):
    parts = R.Parts(R.TILE_M)
    parts.R = R
    rng = np.random.default_rng(seed)
    geo = R.ramp_geom(spec)
    W, cum, at = geo
    land = Land(R, pid, spec, seed)
    parts.land = land
    parts.bounce = []                                          # where the light the ground would throw back never comes (`light`)
    parts.flat = 1.0                                           # (render_variant sets it from the lights before the materials)
    LT, L = land.U, cum[-1]
    up = np.array([0, 0, 1.0])
    op = spec.get("gate")
    corners = list(cum[1:-1])
    land.mesh(parts, os.path.join(tmp, "land_%s_%d.png" % (pid, n)))

    def on_bank(s):
        p, t, nn = at(s)
        g = land.point(s / LT)
        return np.array([p[0], p[1], float(land.height(g[0], g[1])[0])]), t, nn
    # the stakes: whole lengths between the joins, the corners and the posts
    stops = [(0.0, L)]
    if op:
        stops = [(0.0, op[0] * LT - 0.17), (op[1] * LT + 0.17, L)]
    for c in corners:
        stops = [q for a, b in stops for q in ([(a, c - 0.16), (c + 0.16, b)] if a < c < b else [(a, b)])]
    k_free = spec.get("free")
    lines = []
    for a, b in stops:
        if k_free:
            a += 0.12
        old = rng.uniform(0, 1)                                # here and there one is newer, or snapped, or leans
        row = stake_line(rng, a, b, LT / 6)
        if k_free:                                             # its last ones stand apart, thick, the rest of them gone
            far, x = 1.0 * LT, a + 0.05
            row = [q for q in row if q[0] > far]
            while x < far - 0.08:
                row.append((x, rng.uniform(0.15, 0.23)))
                x += rng.uniform(0.2, 0.36)
            row.sort()
        odd = set(rng.choice(len(row), max(0, int(len(row) / 9 + old)), replace=False).tolist()) if STAKES != "regular" and len(row) > 4 else set()
        for i, (s, w) in enumerate(row):
            p, t, nn = on_bank(s)
            edge = min(s, L - s) < 0.3 and not (k_free and s < 1)
            h = R.RAMP_H
            lean = (0.0, 0.0)
            tone = tone_of(rng)
            broken = False
            if STAKES != "regular":
                h += float(np.clip(rng.normal(-0.01, 0.085 if not edge else 0.05), -0.24, 0.17))
                lean = (float(rng.normal(0, 0.004 if edge else 0.012)), float(rng.normal(0, 0.012)))
            if i in odd and not edge:
                kind = rng.random()
                if kind < 0.4:
                    tone = tone * np.array([1.42, 1.3, 1.12])
                elif kind < 0.7:
                    h -= rng.uniform(0.16, 0.34)
                    broken = True
                else:
                    lean = (float(rng.choice([-1, 1]) * rng.uniform(0.02, 0.035)), float(rng.uniform(0.02, 0.06)))
            if k_free:                                         # the shore end: lower, looser, the last ones stumps in the sand
                f = float(ss(s / LT, 0.05, 1.45))
                h = h * (0.2 + 0.8 * f) * rng.uniform(1 - 0.32 * (1 - f), 1.0)
                lean = (lean[0] + float(rng.normal(-0.04, 0.16)) * (1 - f), lean[1] + float(rng.normal(0.03, 0.14)) * (1 - f))
                broken = rng.random() < 0.75 * (1 - f)
                tone = tone * (1 - f) * np.array([0.95, 1.0, 1.04]) + tone * f
            trunk(parts, rng, p, t, nn, h, w * 1.04, rng.uniform(0.15, 0.2), tone, lean=lean, pt=rng.uniform(0.17, 0.42) if not broken else 0.12,
                  broken=broken)
            lines.append((s, w, i))
    # the rails on the face seen, lashed on
    for a, b in stops:
        fa, fb = a < 0.01 and not k_free, b > L - 0.01
        for z, r in zip(R.RAILS, (0.05, 0.045)):
            a_ = a if fa else a + (0.0 if not k_free else rng.uniform(0.75, 1.15) * LT)
            pa, t, nn = at(max(a_, 0.001))
            pb = at(min(b, L - 0.001))[0]
            off = nn * 0.12 + up * (z + BH)
            fall = up * (rng.uniform(0.2, 0.35) if k_free else 0)
            ea, eb = pa + off - fall - t * (0.03 if fa else 0.0), pb + off + t * (0.03 if fb else 0.0)
            gone = None
            sag = rng.uniform(0.008, 0.026)
            if b - a_ > 2.0 and STAKES != "regular" and rng.random() < 0.3:      # snapped, and never mended: a length of it gone
                x0 = rng.uniform(0.25, 0.6) * (b - a_)
                gone = (x0, x0 + rng.uniform(0.3, 0.6))
                q0, q1 = pa + t * gone[0] + off, pa + t * gone[1] + off
                rail(parts, rng, ea, q0 - up * rng.uniform(0.02, 0.08), 1.35, r, (fa, False), sag=sag)
                rail(parts, rng, q1 - up * rng.uniform(0.02, 0.1), eb, 1.45, r * 0.95, (False, fb), sag=sag)
            elif b - a_ > 3.2:                                 # two poles, their ends side by side where they meet
                mid = pa + (pb - pa) * rng.uniform(0.35, 0.65) + off
                dz = up * r * rng.choice([-1, 1]) * 0.9
                rail(parts, rng, ea, mid + t * 0.22 + dz, 1.35, r, (fa, False), sag=sag)
                rail(parts, rng, mid - t * 0.22 - dz, eb, 1.45, r * 0.95, (False, fb), sag=sag)
                for x in (-0.12, 0.12):
                    rope(parts, rng, mid + t * x, t, nn, r * 1.75, 0.14)
            else:
                rail(parts, rng, ea, eb, 1.4 * rng.uniform(0.93, 1.07), r, (fa, fb), sag=sag)
            step = 2 if STAKES == "regular" else 1
            last = -9.0
            for s, w, i in lines:
                if not a_ + 0.08 < s < b - 0.03 or (gone and gone[0] - 0.1 < s - a_ < gone[1] + 0.1):
                    continue
                if (STAKES == "regular" and i % step) or (STAKES != "regular" and (s - last < rng.uniform(0.3, 0.9) or rng.random() < 0.2)):
                    continue
                last = s
                f = (s - a_) / max(1e-6, b - a_)
                rope(parts, rng, ea + (eb - ea) * f - up * sag * math.sin(math.pi * f) * (b - a_), t, nn, r, 0.15)
    for c in corners:
        k0 = len(parts.list)
        R.platform(parts, rng, W, at, c, 3.6, lambda X, Y: (land.height((X / R.TILE_M - Y / R.TILE_M) / 2, (-X / R.TILE_M - Y / R.TILE_M) / 2),),
                   ladder=(0.62, 0.37))                        # (at 0.2 it stood in the next wall)
        pc = at(c)[0] + at(c + 0.3)[2] * 0.45 + at(c - 0.3)[2] * 0.45
        parts.bounce.append(np.array([pc[0], pc[1], 1.1]))     # (under its floor)
        for e in parts.list[k0:]:
            if e[3] != "plant":
                e[5][:, :3] *= np.array([1.06, 0.93, 0.74])    # the stakes' brown
    if op:
        gateway(parts, rng, land, geo, op, spec)
    # what lies and grows on it: each look its own places (n turns them round the piece's length)
    grass(parts, land, rng)
    nl = LOOKS.get(pid, 1)
    span = land.L

    def spots(count, salt):
        """`count` places along the piece no other look of it uses: the length in slots, each look its own share of every one."""
        r = np.random.default_rng(salt * 101 + 7)
        order = r.permutation(nl)[n % nl]
        out = [(i + (order + rng.uniform(0.15, 0.85)) / nl) * span / count for i in range(count)]
        return [s for s in out if not op or not op[0] - 0.4 < s < op[1] + 0.4]
    n_ = max(1, int(round(span * 0.5)))
    for s in spots(n_, 1):                                     # nettles at the bank's foot, toward the town
        g = land.point(s, -rng.uniform(0.75, 1.15))
        q = R.world(np.array(g[0]), np.array(g[1]), land.height(g[0], g[1])[0], R.TILE_M)
        n0 = len(parts.list)
        R.nettles(parts, rng, q, int(rng.integers(4, 11)))
        for e in parts.list[n0:]:
            e[5][:, :3] *= np.array([1.9, 1.55, 1.5]) * rng.uniform(0.85, 1.15)
    for s in spots(max(1, int(round(span * 0.8))), 2):         # stones along either foot
        side = rng.choice([-1, 1], p=[0.65, 0.35])
        g = land.point(s, rng.uniform(0.6, 1.25) * side)
        for _ in range(rng.integers(1, 4)):
            stone_at(parts, rng, land, g + rng.normal(0, 0.09, 2), rng.uniform(0.045, 0.13))
    if not op or True:
        for s in spots(max(2, int(round(span * 1.6))), 3):     # stones fallen in the ditch and bedded in its walls
            o = BO + 0.1 + DW * rng.uniform(0.12, 0.85)
            g = land.point(s, o)
            if float(land.shape(np.atleast_1d(g[0]), np.atleast_1d(g[1]))["cover"][0]) > 0.6:
                for _ in range(rng.integers(1, 4)):
                    stone_at(parts, rng, land, g + rng.normal(0, 0.07, 2), rng.uniform(0.04, 0.12), tint=(1.1, 0.95, 0.76))
        for s in spots(max(1, int(round(span * 0.4))), 4):     # roots torn out of its walls: a clump here and there, long bare
            if rng.random() < 0.35:                            # stretches between (evenly set and pale they read as cable)
                continue
            thick = rng.uniform(0.6, 1.0)
            for _ in range(rng.integers(3, 8)):
                s_, m = s + rng.normal(0, 0.07), 14
                g = land.point(s_, BO + 0.3)
                if float(land.shape(np.atleast_1d(g[0]), np.atleast_1d(g[1]))["cover"][0]) < 0.7:
                    continue
                long, way, f = rng.uniform(0.06, 0.26) * thick, rng.normal(0, 0.8), np.linspace(0, 1, 14)
                o = BO + rng.uniform(0.2, 0.34) + long * f
                w = way * long * f + np.cumsum(rng.normal(0, 0.008, m)) * f
                if min(s_, (s_ + w).min()) < 0.08 or max(s_, (s_ + w).max()) > land.L - 0.08:
                    continue                                   # (past a join the ground is the next piece's)
                Q = np.array([land.point(s_ + w[i], o[i]) for i in range(m)])
                z = land.height(Q[:, 0], Q[:, 1]) - 0.03 + 0.055 * np.sin(f * math.pi * 0.62)      # out of the earth, and lying on it
                P = R.world(Q[:, 0], Q[:, 1], z, R.TILE_M)
                tube(parts, P, rng.uniform(0.01, 0.024) * thick * (1 - f) ** 0.7 + 0.002,
                     list(np.array([0.085, 0.058, 0.038]) * rng.uniform(0.7, 1.5)), mat="plant", sides=5, name="root", grain=0.5, rng=rng)
    if k_free:                                                 # the shore end's stones: broken ones, sharp-cornered, bedded in the sand
        for k in range(64):
            r = 0.03 + 0.2 * rng.random() ** 3.2 if k > 6 else rng.uniform(0.13, 0.24)
            g = land.point(0.0) + land.segs[0]["t"] * rng.normal(0.1, 0.45) + land.segs[0]["out"] * rng.normal(0, 0.62) / LT
            warm = rng.uniform(0, 1)
            broken_stone(parts, rng, land, g, r, (np.array([2.3, 2.25, 2.15]) * (1 - warm) + np.array([1.9, 1.7, 1.45]) * warm) * rng.uniform(0.75, 1.1))
    ghosts(parts, land, geo)
    parts.ramp_cells = R.ramp_cells(spec)
    return parts


# ------------------------------------------------------------------ light and shadow

BOUNCE = 9.0                      # W
SUN, SKY, FILL = 3.5, 0.95, 1.15  # the sun, the sky, and the soft light on the side the sun leaves (it runs along the y walls)


def light(sc, parts):
    """The kit's sun, a fuller sky and a soft, wide fill from the shaded side; returns the light on level ground."""
    import bpy
    from mathutils import Vector
    bpy.data.objects["sun"].data.energy = SUN
    sc.world.node_tree.nodes["Background"].inputs["Strength"].default_value = SKY
    f = bpy.data.lights.new("fill", "SUN")
    f.energy, f.angle = FILL, math.radians(70)
    to = Vector((0.72, -0.5, 0.48)).normalized()               # toward the light: right, near, up
    o = bpy.data.objects.new("fill", f)
    o.rotation_euler = (-to).to_track_quat("-Z", "Y").to_euler()
    sc.collection.objects.link(o)
    for k, q in enumerate(parts.bounce):                       # behind a gate's leaf and under a platform: four walls and no bounce
        b = bpy.data.lights.new("bounce", "POINT")
        b.energy, b.shadow_soft_size = BOUNCE, 0.3
        o = bpy.data.objects.new("bounce", b)
        o.location = tuple(q)
        sc.collection.objects.link(o)
    return SUN * 0.707 + SKY + FILL * to.z


def share(land, shadow, left, top):
    """The shadow is cut where the next piece's begins (its own ghosts cast ours there), over a soft pixel or two that add up."""
    h, w = shadow.shape
    X, Y = np.meshgrid((np.arange(w) + 0.5 - left) / 48.0, (np.arange(h) + 0.5 - top) / 32.0)
    gx, gy = (Y + X) / 2, (Y - X) / 2
    for j in land.joins:
        b = ((gx if j["ax"] == 0 else gy) - j["at"]) * j["into"] * 68.0
        shadow = shadow * np.clip(0.66 + b / 3.5, 0, 1)
    return shadow
