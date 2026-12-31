#!/usr/bin/env python3
"""The dungeons' glowing crystals (owner, 2026-12-31: "the lighting for the dungeons some kind of self glowing crystal", "the drop
offs ... have some glowing lights light them from underneath"), rendered in Blender by the props' camera into one sheet a dungeon:

  tiles/<theme>/crystals.png + data/crystal_cells.gd (name -> x, y, w, h and the pixel that sits on its spot)

  wall_<f>_<n>   a cluster burst from a wall's face, where a torch hung (f 0: a face looking down-left, 1: down-right)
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
HUES = {"warrens": ((0.05, 0.012, 0.002), (0.85, 0.3, 0.05), (1.0, 0.8, 0.42)),
        "hollow": ((0.0, 0.022, 0.028), (0.05, 0.5, 0.42), (0.62, 1.0, 0.88))}
STONE = {"warrens": (0.62, 0.47, 0.34), "hollow": (0.34, 0.4, 0.39)}
FACES = {"0": -45, "1": 45, "x": -45, "y": 45}
NAMES = ["wall_%d_%d" % (f, n) for f in (0, 1) for n in range(3)] + ["vein_%d_%d" % (f, n) for f in (0, 1) for n in range(2)] \
    + ["hang_%s_%d" % (a, n) for a in "xy" for n in range(3)] + ["under_%s_%d" % (a, n) for a in "xy" for n in range(4)]
DROPS = ["drop_%s_%d" % (a, n) for a in "xy" for n in range(3)]      # (only the Warrens have a chasm)
UNDER_H = 1.9           # metres of face under a lip: past where its light ends
GLOW = {"under": (0.12, 0.75, 1.3), "drop": (0.3, 1.5, 2.3)}         # metres down: the light begins, is full to, is gone


def crystal(name, base, d, L, r, mat, root, rng):
    """One crystal: a six-sided prism, no two sides alike, its shoulders uneven, its point off its middle or snapped."""
    from mathutils import Vector
    import render_props3d as P
    d = Vector(d).normalized()
    u = d.cross(Vector((0, 0, 1)) if abs(d.z) < 0.9 else Vector((1, 0, 0))).normalized()
    v = d.cross(u)
    a0, flat = rng.uniform(0, 1), rng.uniform(0.68, 1.0)
    ang = [a0 + k * math.tau / 6 + rng.uniform(-0.2, 0.2) for k in range(6)]
    rad = [r * rng.uniform(0.8, 1.18) for _ in range(6)]
    snapped = rng.random() < 0.18
    lean = (rng.uniform(-0.3, 0.3), rng.uniform(-0.3, 0.3))
    V, UV = [], []
    for j, (t, k) in enumerate(((-0.08, 0.9), (0.4, 1.0), (0.78, 0.86))):
        for i in range(6):
            tt = t + (rng.uniform(-0.1, 0.08) if j == 2 else 0.0)
            if snapped and j == 2:
                tt = 0.66 + 0.16 * math.cos(ang[i] - a0) + rng.uniform(-0.03, 0.03)
            p = Vector(base) + d * (L * tt) + (u * math.cos(ang[i]) + v * math.sin(ang[i]) * flat) * rad[i] * k
            V.append(p)
            UV.append((max(tt, 0.0), i / 6))
    V.append(Vector(base) + d * L * (0.7 if snapped else 1.0) + (u * lean[0] + v * lean[1]) * r)
    UV.append((0.7 if snapped else 1.0, 0.5))
    F = [(j * 6 + i, j * 6 + (i + 1) % 6, j * 6 + 6 + (i + 1) % 6, j * 6 + 6 + i) for j in range(2) for i in range(6)]
    F += [(12 + i, 12 + (i + 1) % 6, 18) for i in range(6)]
    o = P.mesh_obj(name, V, F, UV, mat, root)
    b = o.modifiers.new("bevel", "BEVEL")
    b.width, b.segments, b.limit_method = r * 0.09, 1, "ANGLE"
    return o


def crystal_mat(theme):
    """Cloudy crystal lit from inside: hottest at its root and heart, darker to its edges and point, clouded by a photographed
    marble's veins; glossy, so its faces catch the light."""
    import bpy
    import render_props3d as P
    from polyhaven import photo
    if os.environ.get("RENDER_GREY"):
        return P.flat_mat("crystal", (0.62, 0.62, 0.62), 0.5)
    photo("marble_01")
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
    im.image = bpy.data.images.load(os.path.join(HERE, ".cache", "marble_01_diff_1k.jpg"))
    im.projection, im.projection_blend = "BOX", 0.3
    mp, bw = N("ShaderNodeMapping"), N("ShaderNodeRGBToBW")
    mp.inputs["Scale"].default_value = (2.6, 2.6, 2.6)
    link(co.outputs["Object"], mp.inputs["Vector"])
    link(mp.outputs["Vector"], im.inputs["Vector"])
    link(im.outputs["Color"], bw.inputs["Color"])
    link(uv.outputs["UV"], sep.inputs["Vector"])
    nz = N("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value, nz.inputs["Detail"].default_value = 7.0, 5.0
    link(co.outputs["Object"], nz.inputs["Vector"])
    veil = math_("ADD", math_("MULTIPLY", bw.outputs["Val"], 0.55), math_("MULTIPLY", nz.outputs["Fac"], 0.75))
    along = math_("SUBTRACT", 1.02, math_("MULTIPLY", sep.outputs["X"], 0.62))
    heart = math_("SUBTRACT", 1.0, math_("MULTIPLY", lw.outputs["Facing"], 0.62))
    own = math_("ADD", 0.82, math_("MULTIPLY", ob.outputs["Random"], 0.36))
    heat = math_("MULTIPLY", math_("MULTIPLY", veil, along), math_("MULTIPLY", heart, own))
    ramp = N("ShaderNodeValToRGB")
    e = ramp.color_ramp.elements
    e[0].position, e[0].color = 0.12, (*deep, 1)
    e[1].position, e[1].color = 0.86, (*hot, 1)
    mid = e.new(0.46)
    mid.color = (*hue, 1)
    link(heat, ramp.inputs["Fac"])
    link(ramp.outputs["Color"], b.inputs["Emission Color"])
    b.inputs["Emission Strength"].default_value = 1.0
    bump = N("ShaderNodeBump")
    bump.inputs["Strength"].default_value, bump.inputs["Distance"].default_value = 0.25, 0.01
    link(veil, bump.inputs["Height"])
    link(bump.outputs["Normal"], b.inputs["Normal"])
    return m


def cluster(root, at, axis, n, L, r, mat, stone, rng, spread=0.75, tag="c"):
    """n crystals out of one root: the longest along the axis, the rest leaning away and shorter, small ones round their feet and
    broken stone where they split the rock."""
    from mathutils import Vector
    import render_props3d as P
    axis = Vector(axis).normalized()
    side = axis.cross(Vector((0, 0, 1))).normalized()
    up = side.cross(axis)
    for i in range(n + n * 2):
        small = i >= n
        a, k = rng.uniform(0, math.tau), (0.0 if i == 0 else rng.uniform(0.3, 1.0)) * spread
        d = axis + (side * math.cos(a) + up * math.sin(a)) * k * (1.5 if small else 1.0)
        off = (side * math.cos(a) + up * math.sin(a)) * r * (rng.uniform(1.4, 3.2) if small else (0 if i == 0 else rng.uniform(0.7, 1.7)))
        ll = L * (rng.uniform(0.14, 0.34) if small else 1.0 if i == 0 else rng.uniform(0.42, 0.86) * (1 - 0.3 * k))
        crystal("%s%d" % (tag, i), Vector(at) + off, d, ll, r * (rng.uniform(0.25, 0.5) if small else 1.0 if i == 0 else rng.uniform(0.5, 0.9)), mat, root, rng)
    for i in range(7):
        a, q = rng.uniform(0, math.tau), r * rng.uniform(1.2, 3.4)
        s = r * rng.uniform(1.1, 2.6)
        p = Vector(at) + (side * math.cos(a) + up * math.sin(a)) * q - axis * s * 0.25
        P.scan(rng.choice(P.STONES[:2]), (s, s * rng.uniform(0.7, 1.1), s * rng.uniform(0.5, 0.8)), p, root, rng.uniform(0, 360),
               (rng.uniform(-40, 40), rng.uniform(-40, 40)), stone, sink=s * 0.3)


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
        P.mesh_obj("face", V, [tuple(int(i) for i in f) for f in F], UV, mat, None)
        bpy.data.objects["sun"].data.energy = 0.0
        sc.world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.0
        out = np.array([-1.0, -1.0] if face == "x" else [1.0, -1.0]) / math.sqrt(2)      # from the face into the void
        deep = GLOW[kind][1] + 0.55
        for k in range(-3, 4):                                           # a row of lights along the void, so tile meets tile evenly
            li = bpy.data.lights.new("deep", "POINT")
            li.energy, li.shadow_soft_size = 11.0 if kind == "under" else 19.0, 0.2
            lo = bpy.data.objects.new("deep", li)
            q = out * 0.8 + al * k * 0.8
            lo.location = (q[0], q[1], -deep)
            sc.collection.objects.link(lo)
    else:
        P.overhead(sc)
        bpy.data.objects["sun"].data.energy = 2.2 if grey else 0.9       # the rock round it is lit mostly by its own glow
        sc.world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.6 if grey else 0.3
        root = P.prop_root("crystal", FACES[face])
        mat = crystal_mat(theme)
        stone = P.flat_mat("stone", (0.3, 0.3, 0.3), 0.9) if grey else P.tinted_mat("host", "rock_wall_08", STONE[theme], 0.92, stain=0.5, stain_scale=9.0)
        if kind == "wall":
            cluster(root, (0, 0.02, 0.95 + rng.uniform(-0.1, 0.15)), (rng.uniform(-0.35, 0.35), -1.0, 0.62), 6 + n % 2, 0.66, 0.085, mat, stone, rng)
        elif kind == "hang":
            cluster(root, (rng.uniform(-0.08, 0.08), -0.08, -0.62), (rng.uniform(-0.4, 0.4), -1.0, 0.75), 6, 0.62, 0.085, mat, stone, rng)
        else:                                                            # a crack climbing the wall, its great ones at the foot
            x = rng.uniform(-0.12, 0.12)
            for k, (z, L, r) in enumerate(((0.12, 0.95, 0.125), (0.55, 0.6, 0.085), (0.98, 0.46, 0.065), (1.4, 0.34, 0.05))):
                cluster(root, (x, 0.0, z), (rng.uniform(-0.5, 0.5) + (0.25 if k % 2 else -0.25), -1.0, 0.95 if k == 0 else 0.6), 6 - k, L, r, mat, stone, rng, tag="v%d" % k)
                x += rng.uniform(-0.2, 0.2)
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
            sm = lambda q: np.clip(q, 0, 1) ** 2 * (3 - 2 * np.clip(q, 0, 1))
            win = np.clip((0.56 - np.abs(along)) / 0.12, 0, 1) * (0.25 + 0.75 * sm((down - t0) / (t1 - t0))) * (1 - sm((down - t1) / (t2 - t1)))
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
        for a in ("rock_wall_08", "marble_01"):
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
