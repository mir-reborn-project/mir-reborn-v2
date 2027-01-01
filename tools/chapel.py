#!/usr/bin/env python3
"""T205: the salt chapel on the tide line and its graves, west of the town's wall (plan/cards/T205.md).

Two scenes, each built whole and lit once by the shared sun, then photographed layer by layer (the other layers cast their shade and
bounce their light but are not seen), so the game can sort people between the layers:

    chapel: floor (laid flat), shell (gable, bell arch, jaw-bone door, the crag's side wall, its half of the roof), altar, font,
            pews_l, pews_r, front (the fallen wall's stumps, the seaward end, the bare rafters)
    yard:   graves (laid flat: the open grave, the salt line, flags), dykes and clusters of slates

    python3 tools/chapel.py chapel|yard [layer ...] --work <dir>      # renders to <dir>, touches nothing in the game
    python3 tools/chapel.py --file <dir>                              # tiles/saltmere/rocksheet_chapel.png, rock_laid_*, shadows, anchors, footprints
    CHAPEL_K=1.0 a quicker look; RENDER_DRAFT=1 8 samples.

Plan coordinates are province tiles (gx, gy); inside a scene metres: X along grid x, Y up-screen along grid -y, Z up, z 0 the sea.
What lies under z 0 is seen through the game's own water: it fades with its depth (`drown`).
"""
import json
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
OUT = os.path.join(HERE, "..", "tiles", "saltmere")
T = 48 / (88 / (1.83 * math.cos(math.asin(64 / 96)))) * math.sqrt(2)      # a tile's edge, m
K = float(os.environ.get("CHAPEL_K", "1.5"))                              # stored scale (the slice's houses': 1:1 on a phone)
SHADOW = 0.4
BAY = 1500.0                                                              # W: the open side's sky on the inside
WATER_K = 3.0                                                             # how fast a thing goes from sight under water, per m

SCENES = {"chapel": dict(at=(88.5, 249.5), canvas=(1240, 940, 500, 560)),
          "yard": dict(at=(88.0, 239.5), canvas=(900, 700, 430, 380)),
          "wall": dict(at=(90.0, 241.0), canvas=(900, 980, 440, 460))}
# piece -> (scene, top-left tile, w, d, mask): '#' solid, 'p' walkable over the sea, 'o' an opening (walkable, sorted as the piece)
PIECES = {
    "laid_chapel": ("chapel", (85, 246), 8, 9, "........" "..###..." ".pppppp." "..ppppp." "...pp..." "...pp..." "........" "........" "........"),
    "chapel_shell": ("chapel", (85, 245), 7, 9, "#####o#" + "#......" * 8),
    "chapel_altar": ("chapel", (87, 246), 3, 1, "###"),
    "chapel_glow": ("chapel", (89, 246), 1, 1, "#"),               # T212: the great crystal with the light in it, over the altar's own picture of it
    "chapel_font": ("chapel", (86, 249), 1, 1, "#"),
    "chapel_pews_l": ("chapel", (86, 250), 2, 4, "########"),
    "chapel_pews_r": ("chapel", (88, 250), 4, 4, "..##" "..##" "####" "####"),
    "chapel_dead_l": ("chapel", (86, 250), 2, 4, "########"),       # T207: on the pews' own tiles
    "chapel_dead_r": ("chapel", (88, 250), 4, 4, "..##" "..##" "####" "####"),
    "chapel_front": ("chapel", (85, 246), 8, 9, "........" "........" ".......#" ".......#" ".......#" ".......#" ".......#" ".......#" "########"),
    "laid_graves": ("yard", (87, 238), 4, 7, ".#.." ".#.." "...." "...." "...." "...." "...."),
    "grave_a": ("yard", (88, 237), 1, 1, "#"),
    "grave_b": ("yard", (90, 237), 1, 1, "#"),
    "grave_d": ("yard", (87, 237), 1, 1, "#"),
    "grave_e": ("yard", (88, 241), 1, 2, "##"),
    "grave_f": ("yard", (87, 238), 1, 2, "##"),
    # the wall (owner, 2026-12-28: "climb out of the sea and transition into the palisade near the thatched roof then all the way over to the cliffs"): out of
    # the sea to a gateway (the two tiles at (92, 243) stay open: the way along the shore), a pier the stakes die into, and from them up into the cliff
    "stone_wall_n": ("wall", (86, 236), 6, 1, "###o##"),
    "stone_pier": ("wall", (93, 242), 1, 1, "#"),                  # (a tile before the palisade's own end, or its columns take turns with these)
    "stone_wall_s": ("wall", (93, 244), 2, 6, "#." "#." "##" ".#" ".#" ".#"),
}
GLASS = {"chapel_altar": (-1.36, 3.68, 1.74)}
LAID = ("laid_chapel", "laid_graves")
TOLVAR = (88, 240)                 # by the open grave
HIDDEN_BY = {"chapel_front": ("chapel_shell",), "chapel_shell": ("laid_chapel",), "chapel_altar": ("laid_chapel",), "chapel_glow": ("laid_chapel", "chapel_altar"), "chapel_font": ("laid_chapel",)}      # where a layer is buried in another: cut there (the floor and the ground cut all)


def placed():
    """The map's rock table: top-left tile -> piece, two on one tile joined (tools/gen_world.py)."""
    out = {}
    for name, (_, at, *_r) in PIECES.items():
        out[at] = out[at] + "|" + name if at in out else name
    return out


def ground():
    """The ground's letters under it: turf under the cliff, sand down through the graves (owner: "not random earth on the beach"), trodden earth at the
    wall's opening, sand under the nave's dry end."""
    g = {(x, y): "." if y < 237 or (x < 89 and x + y < 327) else "_" for x in range(86, 92) for y in range(234, 246)}
    g.update({(89, 232): ",", (89, 233): ",", (89, 234): ",", (89, 235): ",", (89, 236): "_"})
    g.update({(x, y): "_" for x in range(86, 92) for y in (246, 247)})
    del g[TOLVAR]
    return g


def floor_z(X, Y):
    """The nave's floor: level by the altar, then down into the sea and a little toward the fallen side."""
    s = 1.75 - Y
    return 0.05 + (0 if s <= 0 else -0.115 * s * min(1.0, s / 0.8)) - 0.03 * max(0.0, X) * min(1.0, max(0.0, s))


# ------------------------------------------------------------------ building

def setup(scene):
    import bpy
    import render_props3d as P3
    sp = SCENES[scene]
    w, h, gx, gy = sp["canvas"]
    sc = P3.new_scene(w, h, gx, gy, K)
    root = P3.prop_root(scene, -45)
    return bpy, P3, sc, root


PLAIN = "rock_face_03"              # the photo for single stones: slabs, slates, the altar, the font, the graves


def mean_of(asset, grey):
    """A photo's mean colour, linear, once `grey` has been taken out of it as node_mat does."""
    import numpy as np
    from PIL import Image
    a = np.asarray(Image.open(os.path.join(HERE, ".cache", "%s_diff_1k.jpg" % asset)).convert("RGB").resize((128, 128))) / 255.0
    m = (a ** 2.2).reshape(-1, 3).mean(0)
    return m.max() - (m.max() - m) * (1 - grey)


class Kit:
    """The scene's builders: metres in the scene's frame, every new mesh tagged with the current layer."""

    def __init__(self, scene):
        self.bpy, self.P, self.sc, self.root = setup(scene)
        self.scene, self.at = scene, SCENES[scene]["at"]
        self.seen = set()
        self.layer = None
        self.mats = {}

    def g(self, gx, gy, z=0.0):
        return ((gx - self.at[0]) * T, -(gy - self.at[1]) * T, z)

    def on(self, layer):
        self.tag()
        self.layer = layer

    def tag(self):
        for o in self.bpy.data.objects:
            if o.name not in self.seen:
                self.seen.add(o.name)
                o["layer"] = self.layer or "none"

    # -------- materials
    def node_mat(self, name, asset, tint, grey=0.4, rough=0.92, tex=1.2, tide=0.0, moss=0.0, lichen=0.0, vary=0.0, damp=0.25, bump=0.02, stain=0.4, calm=None):
        """A CC0 photo laid by the place in the world (box-projected), worn: stained in patches, damp at the foot, a green tide mark under
        `tide` m, moss and pale lichen on what faces up; `vary` each object's own shade. Attributes, where a mesh has them: "tone" a
        stone's own shade, "joint" the dark between stones, "lime" the limewash over all."""
        if name in self.mats:
            return self.mats[name]
        import bpy
        from polyhaven import photo
        own = asset.endswith(".png")                                # (the game's own ground, so what lies on it is the same)
        if asset == PLAIN:                                          # one stone's face, as light as the wall's photo (which is a whole coursed wall: on a slab it is tiny brickwork)
            photo(asset), photo("rock_wall_08")
            tint = tuple(t * a / b for t, a, b in zip(tint, mean_of("rock_wall_08", grey), mean_of(asset, grey)))
        elif not own:
            photo(asset)
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        nt = m.node_tree
        N, L = nt.nodes, nt.links
        bs = N["Principled BSDF"]
        bs.inputs["Roughness"].default_value = rough
        if "Specular IOR Level" in bs.inputs:
            bs.inputs["Specular IOR Level"].default_value = 0.25
        geo = N.new("ShaderNodeNewGeometry")
        mp = N.new("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = (1 / tex,) * 3
        L.new(geo.outputs["Position"], mp.inputs["Vector"])
        im = N.new("ShaderNodeTexImage")
        im.image = bpy.data.images.load(os.path.join(OUT, asset) if own else os.path.join(HERE, ".cache", "%s_diff_1k.jpg" % asset))
        n = max(96, int(tex / 0.0045))                              # at the size it is seen: Cycles has no mipmaps, and a photo a dozen times finer than a pixel came out as a woven hatch
        if im.image.size[0] > n:
            im.image.scale(n, max(1, round(n * im.image.size[1] / im.image.size[0])))
        im.projection, im.projection_blend = "BOX", 0.35
        L.new(mp.outputs[0], im.inputs[0])

        def mix(a, b, f, blend="MIX"):
            n = N.new("ShaderNodeMix")
            n.data_type, n.blend_type, n.clamp_result = "RGBA", blend, False
            n.inputs[0].default_value = f if isinstance(f, float) else 0
            if not isinstance(f, float):
                L.new(f, n.inputs[0])
            L.new(a, n.inputs[6])
            if isinstance(b, tuple):
                n.inputs[7].default_value = (*b, 1)
            else:
                L.new(b, n.inputs[7])
            return n.outputs[2]

        def mat(op, a, b=None, c=None):
            n = N.new("ShaderNodeMath")
            n.operation = op
            for i, v in enumerate((a, b, c)):
                if v is None:
                    continue
                if isinstance(v, (int, float)):
                    n.inputs[i].default_value = v
                else:
                    L.new(v, n.inputs[i])
            return n.outputs[0]

        def ramp(v, a, b, lo=0.0, hi=1.0):
            n = N.new("ShaderNodeMapRange")
            n.clamp = True
            n.inputs["From Min"].default_value, n.inputs["From Max"].default_value = a, b
            n.inputs["To Min"].default_value, n.inputs["To Max"].default_value = lo, hi
            L.new(v, n.inputs["Value"])
            return n.outputs[0]

        def noise(scale, detail=5.0, off=0.0):
            n = N.new("ShaderNodeTexNoise")
            n.inputs["Scale"].default_value, n.inputs["Detail"].default_value, n.inputs["Roughness"].default_value = scale, detail, 0.62
            v = N.new("ShaderNodeVectorMath")
            v.operation = "ADD"
            v.inputs[1].default_value = (off, off * 1.7, off * 0.6)
            L.new(geo.outputs["Position"], v.inputs[0])
            L.new(v.outputs[0], n.inputs["Vector"])
            return n.outputs["Fac"]
        hs = N.new("ShaderNodeHueSaturation")
        hs.inputs["Saturation"].default_value = 1 - grey
        L.new(im.outputs["Color"], hs.inputs["Color"])
        col = hs.outputs["Color"]
        if calm:                                                     # (colour, how far): a photo whose marks are louder than the thing's own
            col = mix(col, calm[0], calm[1])
        col = mix(col, tuple(tint), 1.0, "MULTIPLY")
        if vary:
            oi = N.new("ShaderNodeObjectInfo")
            v = ramp(oi.outputs["Random"], 0, 1, 1 - vary, 1 + vary)
            cc = N.new("ShaderNodeCombineColor")
            for i in range(3):
                L.new(v, cc.inputs[i])
            col = mix(col, cc.outputs[0], 1.0, "MULTIPLY")
        if name.startswith("masonry"):
            def attr(n):
                a = N.new("ShaderNodeAttribute")
                a.attribute_name = n
                return a.outputs["Fac"]
            cc = N.new("ShaderNodeCombineColor")
            tn = attr("tone")
            for i, k in enumerate((1.03, 1.0, 0.95)):
                L.new(mat("MULTIPLY", tn, k), cc.inputs[i])
            col = mix(col, cc.outputs[0], 1.0, "MULTIPLY")
            col = mix(col, (0.42, 0.40, 0.36), attr("joint"), "MULTIPLY")
            photo("white_rough_plaster")
            pl = N.new("ShaderNodeTexImage")
            pl.image = bpy.data.images.load(os.path.join(HERE, ".cache", "white_rough_plaster_diff_1k.jpg"))
            pl.projection, pl.projection_blend = "BOX", 0.35
            L.new(mp.outputs[0], pl.inputs[0])
            wash = mix(pl.outputs["Color"], (0.78, 0.75, 0.70), 1.0, "MULTIPLY")
            wash = mix(wash, (0.55, 0.52, 0.44), ramp(noise(2.1, 7, 3.1), 0.42, 0.72, 0, 0.8), "MULTIPLY")      # streaks and grime on what is left
            lf = ramp(mat("ADD", attr("lime"), mat("MULTIPLY", mat("SUBTRACT", noise(9.0, 6, 9.0), 0.5), 0.9)), 0.42, 0.58)
            col = mix(col, wash, lf)
        if stain:
            col = mix(col, (1 - stain, 1 - stain * 0.94, 1 - stain * 0.84), ramp(noise(3.3, 8), 0.4, 0.7), "MULTIPLY")
        sep = N.new("ShaderNodeSeparateXYZ")
        L.new(geo.outputs["Position"], sep.inputs[0])
        z = mat("ADD", sep.outputs["Z"], mat("MULTIPLY", mat("SUBTRACT", noise(2.7, 6, 5.0), 0.5), 0.3))
        nz = N.new("ShaderNodeSeparateXYZ")
        L.new(geo.outputs["Normal"], nz.inputs[0])
        if damp:
            col = mix(col, (0.5, 0.48, 0.42), ramp(z, damp, damp * 0.25), "MULTIPLY")
        if tide:                                                    # where high water stands: a green line, dark and slimed below it
            col = mix(col, (0.45, 0.5, 0.36), ramp(z, tide, tide - 0.12, 0, 0.85), "MULTIPLY")
            line = mat("MULTIPLY", ramp(z, tide + 0.04, tide - 0.02), ramp(z, tide - 0.34, tide - 0.12))
            col = mix(col, (0.062, 0.075, 0.03), mat("MULTIPLY", line, ramp(noise(8.0, 6, 2.0), 0.36, 0.6, 0.1, 0.7)))
        if moss:
            col = mix(col, (0.075, 0.072, 0.03), mat("MULTIPLY", ramp(nz.outputs["Z"], 0.3, 0.8), ramp(noise(5.5, 7, 7.0), 0.58 - 0.16 * moss, 0.70 - 0.16 * moss)))
        if lichen:
            f = mat("MULTIPLY", ramp(nz.outputs["Z"], 0.0, 0.7, 0.25, 1), ramp(noise(6.0, 6, 11.0), 0.66 - 0.10 * lichen, 0.70 - 0.10 * lichen))
            col = mix(col, (0.36, 0.34, 0.24), mat("MULTIPLY", f, 0.75))
            f = mat("MULTIPLY", ramp(nz.outputs["Z"], 0.1, 0.7, 0.1, 1), ramp(noise(5.0, 6, 17.0), 0.70 - 0.08 * lichen, 0.73 - 0.08 * lichen))
            col = mix(col, (0.36, 0.2, 0.06), mat("MULTIPLY", f, 0.6))
        L.new(col, bs.inputs["Base Color"])
        if bump:
            bp = N.new("ShaderNodeBump")
            bp.inputs["Distance"].default_value = bump
            bp.inputs["Strength"].default_value = 0.8
            bw = N.new("ShaderNodeRGBToBW")
            L.new(im.outputs["Color"], bw.inputs[0])
            L.new(bw.outputs[0], bp.inputs["Height"])
            L.new(bp.outputs["Normal"], bs.inputs["Normal"])
        self.mats[name] = m
        return m

    def stone(self):
        return self.node_mat("stone", "rock_wall_08", (1.60, 1.50, 1.28), 0.4, vary=0.22, tide=0.55, moss=0.25, lichen=0.3)

    def dressed(self):
        return self.node_mat("dressed", PLAIN, (1.85, 1.76, 1.58), 0.5, vary=0.14, tide=0.5, moss=0.2, lichen=0.45, stain=0.4)

    def slab_mat(self):
        return self.node_mat("slabs", PLAIN, (2.05, 1.98, 1.80), 0.5, vary=0.2, moss=0.2, damp=0.12, stain=0.45, bump=0.04)

    def oak(self):
        return self.node_mat("oak", "weathered_brown_planks", (0.44, 0.39, 0.345), 0.45, vary=0.2, damp=0.5, tex=1.6, moss=0.25, stain=0.5, bump=0.015)

    def grey_oak(self):
        return self.node_mat("greyoak", "weathered_brown_planks", (0.72, 0.67, 0.60), 0.6, vary=0.2, damp=0.0, tex=1.6, stain=0.5, bump=0.02, lichen=0.3)

    # -------- shapes
    def curve_solid(self, name, outline, holes, thick, place, mat, voxel=0.05, relief=0.03, cell=(0.30, 0.30, 0.17), lime=None, soft=0.012, seed=0, courses=True):
        """A wall: its face's outline (s, z) with holes, `thick` deep, turned to a skin of small quads and given a rubble relief: every
        stone its own swell and shade, the joints sunk. place(s, d, z) -> (X, Y, Z), d 0 the middle of its thickness; lime(s, z) 0-1."""
        import bmesh
        import numpy as np
        from mathutils import Vector, noise as mn
        bpy = self.bpy
        cu = bpy.data.curves.new(name, "CURVE")
        cu.dimensions, cu.fill_mode, cu.extrude = "2D", "BOTH", thick / 2
        for pts in [outline] + list(holes):
            sp = cu.splines.new("POLY")
            sp.points.add(len(pts) - 1)
            for p, (s, z) in zip(sp.points, pts):
                p.co = (s, z, 0, 1)
            sp.use_cyclic_u = True
        co = bpy.data.objects.new(name, cu)
        bpy.context.scene.collection.objects.link(co)
        md = co.modifiers.new("r", "REMESH") if False else None
        me = bpy.data.meshes.new_from_object(co.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        bpy.data.objects.remove(co)
        o = bpy.data.objects.new(name, me)
        bpy.context.scene.collection.objects.link(o)
        bm = bmesh.new()
        bm.from_mesh(me)
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.to_mesh(me)
        bm.free()
        md = o.modifiers.new("r", "REMESH")
        md.mode, md.voxel_size = "VOXEL", voxel
        bpy.context.view_layer.update()
        me2 = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        o.modifiers.clear()
        o.data = me2
        rng = random.Random(seed + 7)
        off = Vector((rng.uniform(0, 90), rng.uniform(0, 90), rng.uniform(0, 90)))
        n = len(me2.vertices)
        tone, joint, limes = np.ones(n), np.zeros(n), np.zeros(n)
        nor = [v.normal.copy() for v in me2.vertices]
        for i, v in enumerate(me2.vertices):
            s, z, d = v.co.x, v.co.y, v.co.z
            p = Vector((s, d, z))
            wob = Vector((mn.noise(p * 2.3 + off), mn.noise(p * 2.3 + off + Vector((5, 0, 0))), mn.noise(p * 2.3 + off + Vector((0, 5, 0))))) * 0.09
            q = p + wob
            if courses:
                row = math.floor(q.z / cell[2] / 1.0)
                q = q + Vector(((row % 2) * 0.13 + 0.05 * math.sin(row * 2.7), 0, 0))
            q = Vector((q.x / cell[0], q.y / cell[1], q.z / cell[2]))
            ds, ps = mn.voronoi(q + off, distance_metric="DISTANCE", exponent=2.5)
            edge = ds[1] - ds[0]
            jn = max(0.0, 1.0 - edge / 0.22)
            key = ps[0]
            t = mn.cell(Vector((key.x * 7.13 + 0.5, key.y * 5.31 + 0.5, key.z * 9.7 + 0.5)))
            tone[i] = 0.98 + 0.30 * t
            joint[i] = jn
            lm = lime(s, z) if lime else 0.0
            limes[i] = lm
            k = relief * (1 - 0.55 * min(1, max(0, lm)))
            h = k * (0.6 * (1 - jn * jn) + 0.5 * t - 0.55) + soft * mn.noise(p * 1.1 + off * 2)
            v.co += nor[i] * h
        for v in me2.vertices:
            v.co = Vector(place(v.co.x, v.co.z, v.co.y))
        for nm, arr in (("tone", tone), ("joint", joint), ("lime", limes)):
            at = me2.attributes.new(nm, "FLOAT", "POINT")
            at.data.foreach_set("value", arr.astype("f4"))
        me2.update()
        bm = bmesh.new()
        bm.from_mesh(me2)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.to_mesh(me2)
        bm.free()
        for p in me2.polygons:
            p.use_smooth = True
        me2.materials.clear()
        me2.materials.append(mat)
        o.parent = self.root
        return o

    def boulder(self, at, size, rng, mat, sink=0.25, squash=(1.0, 0.8, 0.6), sub=3):
        """A broken stone: a ball cut by a few planes, worn, set `sink` of its height into what it lies on."""
        import bmesh
        from mathutils import Matrix, Vector, noise as mn
        bm = bmesh.new()
        bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=0.5)
        cuts = [(Vector((rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0, 1))).normalized(), rng.uniform(0.30, 0.42)) for _ in range(9)]
        off = Vector((rng.uniform(0, 99), rng.uniform(0, 99), 0))
        sq = [squash[i] * rng.uniform(0.85, 1.15) for i in range(3)]
        R = Matrix.Rotation(rng.uniform(0, math.tau), 3, "Z") @ Matrix.Rotation(rng.uniform(-0.25, 0.25), 3, "X") @ Matrix.Rotation(rng.uniform(-0.25, 0.25), 3, "Y")
        for v in bm.verts:
            p = v.co.copy()
            for nn, d in cuts:
                e = p.dot(nn) - d
                if e > 0:
                    p -= nn * e * 0.92
            p += p.normalized() * 0.035 * mn.noise(p * 5 + off)
            v.co = R @ Vector((p.x * sq[0], p.y * sq[1], p.z * sq[2])) * size + Vector((at[0], at[1], at[2] + size * sq[2] * (0.42 - sink)))
        me = self.bpy.data.meshes.new("stone")
        bm.to_mesh(me)
        bm.free()
        o = self.bpy.data.objects.new("stone", me)
        self.bpy.context.scene.collection.objects.link(o)
        me.materials.append(mat)
        o.parent = self.root
        return o

    def block(self, c, size, mat, yaw=0.0, tilt=(0.0, 0.0), seed=1, bevel=0.02, jit=0.01, cuts=3, taper=None):
        from mathutils import Matrix
        B = Matrix.Rotation(yaw, 3, "Z") @ Matrix.Rotation(tilt[0], 3, "X") @ Matrix.Rotation(tilt[1], 3, "Y")
        return self.P.rough_block("block", c, size, mat, self.root, B, seed, bevel, jit, cuts, taper)

    def beam(self, a, b, w, d, mat, seed=1, up=(0, 0, 1), jit=0.012, bevel=0.018, cuts=5):
        return self.P.beam("beam", a, b, w, d, mat, self.root, seed, up, jit=jit, bevel=bevel, cuts=cuts)

    def bent(self, pts, w, mat, taper=None, flat=0.75, sides=8):
        """A curved timber or bone through pts (smoothed), w wide, `taper(t)` its section along the way."""
        from mathutils import Vector
        P = [Vector(p) for p in pts]
        Q = []
        for i in range(len(P) - 1):
            p0, p1, p2, p3 = P[max(0, i - 1)], P[i], P[i + 1], P[min(len(P) - 1, i + 2)]
            for k in range(8):
                t = k / 8
                Q.append(0.5 * ((2 * p1) + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3))
        Q.append(P[-1])
        n = len(Q) - 1
        r = [w / 2 * (taper(i / n) if taper else 1.0) for i in range(n + 1)]
        r[-1] *= 0.6
        o = self.P.tube("bent", Q, r, mat, self.root, sides=sides, flat=flat, floor=-9.0, tex_m=0.8)
        for p in o.data.polygons:
            p.use_smooth = True
        return o

    def weed(self, at, rng, n=5, length=0.4, hang=True, spread=0.2):
        """Bladder wrack: a clump of strands hanging (or lying) from a point."""
        for i in range(n):
            x, y, z = at[0] + rng.uniform(-spread, spread), at[1] + rng.uniform(-0.03, 0.03), at[2]
            L_, a = length * rng.uniform(0.6, 1.2), rng.uniform(0, math.tau)
            pts, ws = [], []
            for j in range(8):
                t = j / 7
                if hang:
                    pts.append((x + 0.04 * math.sin(5 * t + i), y - 0.03 - 0.05 * t + 0.02 * math.sin(7 * t + i * 2), z + 0.02 - L_ * t))
                else:
                    pts.append((x + L_ * t * math.cos(a) + 0.04 * math.sin(6 * t + i), y + L_ * t * math.sin(a) + 0.04 * math.sin(5 * t + i), z + 0.012 + 0.006 * math.sin(9 * t + i)))
                ws.append((0.045 * (1 - 0.6 * t) + 0.012) * rng.uniform(0.8, 1.2))
            self.P.ribbon("kelp", pts, ws, self.kelp(rng), self.root, rng)

    def kelp(self, rng):
        k = rng.randrange(3)
        n = "kelp%d" % k
        if n not in self.mats:
            self.mats[n] = self.P.flat_mat(n, ((0.05, 0.062, 0.02), (0.085, 0.07, 0.025), (0.038, 0.048, 0.018))[k], 0.35)
        return self.mats[n]

    # -------- pictures
    def drown(self):
        """Every material: under z 0 it takes the water's green and fades with its depth (the game's own water moves under the picture);
        a wet band and a broken pale line where the surface meets it."""
        bpy = self.bpy
        for m in bpy.data.materials:
            if not m.use_nodes or m.name.startswith(("ground", "holdout", "foam")) or m.get("drowned"):
                continue
            nt = m.node_tree
            bs = nt.nodes.get("Principled BSDF")
            out = next((n for n in nt.nodes if n.type == "OUTPUT_MATERIAL"), None)
            if bs is None or out is None:
                continue
            m["drowned"] = True
            N, L = nt.nodes, nt.links
            geo, sep = N.new("ShaderNodeNewGeometry"), N.new("ShaderNodeSeparateXYZ")
            L.new(geo.outputs["Position"], sep.inputs[0])

            def math_(op, a, b):
                n = N.new("ShaderNodeMath")
                n.operation = op
                for i, v in enumerate((a, b)):
                    if isinstance(v, (int, float)):
                        n.inputs[i].default_value = v
                    else:
                        L.new(v, n.inputs[i])
                return n.outputs[0]
            d = math_("MAXIMUM", math_("MULTIPLY", sep.outputs["Z"], -1.0), 0.0)
            see = math_("POWER", math.e, math_("MULTIPLY", d, -WATER_K))
            gone = math_("SUBTRACT", 1.0, see)
            src = bs.inputs["Base Color"]
            mx = N.new("ShaderNodeMix")
            mx.data_type, mx.blend_type = "RGBA", "MULTIPLY"
            L.new(math_("MINIMUM", math_("MULTIPLY", d, 14.0), 1.0), mx.inputs[0])
            if src.links:
                L.new(src.links[0].from_socket, mx.inputs[6])
            else:
                mx.inputs[6].default_value = src.default_value
            mx.inputs[7].default_value = (0.48, 0.64, 0.54, 1)
            L.new(mx.outputs[2], src)
            tr, ms = N.new("ShaderNodeBsdfTransparent"), N.new("ShaderNodeMixShader")
            L.new(gone, ms.inputs[0])
            L.new(out.inputs["Surface"].links[0].from_socket, ms.inputs[1])
            L.new(tr.outputs[0], ms.inputs[2])
            L.new(ms.outputs[0], out.inputs["Surface"])

    def picture(self, layer, tmp, samples=48, pad=8):
        import numpy as np
        from PIL import Image
        import render_device
        from mathutils import Vector
        sc = self.sc
        for o in sc.objects:
            if o.type == "MESH":
                lid = bool(o.get("lid"))
                hold = (lid and not (self.scene == "chapel" and layer in LAID)) or (o.get("layer") in HIDDEN_BY.get(layer, ()) and (o.get("layer") not in LAID or min((o.matrix_world @ Vector(c)).z for c in o.bound_box) > -0.03))      # (of the floor only what stands on it: the drowned slabs are half clear)
                o.visible_camera = (o.get("layer") == layer or hold) and not o.get("bounce")
                o.is_holdout = hold
                if layer in LAID and self.scene == "yard":            # (its shadow picture lies over all of it: none baked in but its own)
                    o.hide_render = o.get("layer") != layer and not o.get("lid")
        sc.cycles.samples = render_device.samples(samples)
        sc.cycles.sampling_pattern = "TABULATED_SOBOL"               # (the automatic one left a hatch in the denoised stone)
        sc.cycles.sample_clamp_direct = sc.cycles.sample_clamp_indirect = 3.0
        r = sc.render
        if layer in ("chapel_altar", "chapel_glow") and pad >= 0:    # T212: only where it is and `pad` px round it, a quarter of the time (-1: the last one's)
            from bpy_extras.object_utils import world_to_camera_view
            at = [world_to_camera_view(sc, sc.camera, o.matrix_world @ Vector(c)) for o in sc.objects if o.type == "MESH" and o.get("layer") == layer for c in o.bound_box]
            w, h = r.resolution_x * r.resolution_percentage / 100, r.resolution_y * r.resolution_percentage / 100
            r.use_crop_to_border = False
            r.border_min_x, r.border_max_x = max(0.0, min(q.x for q in at) - pad / w), min(1.0, max(q.x for q in at) + pad / w)
            r.border_min_y, r.border_max_y = max(0.0, min(q.y for q in at) - pad / h), min(1.0, max(q.y for q in at) + pad / h)
        r.use_border = layer in ("chapel_altar", "chapel_glow")
        p = os.path.join(tmp, layer + "_pass.png")
        sc.render.filepath = p
        self.bpy.ops.render.render(write_still=True)
        img = Image.open(p).convert("RGBA").copy()
        os.remove(p)
        for o in sc.objects:
            o.hide_render = False
        return img

    def sky_from_the_bay(self, layers, at, to, watts, size=10.0):
        """The open side's light: sky and sea, wide and soft, on what stands inside only (light linking)."""
        from mathutils import Vector
        bpy = self.bpy
        li = bpy.data.lights.new("bay", "AREA")
        li.energy, li.size, li.color = watts, size, (0.93, 0.98, 1.0)
        o = bpy.data.objects.new("bay", li)
        bpy.context.scene.collection.objects.link(o)
        o.parent, o.location = self.root, at
        o.rotation_euler = (Vector(to) - Vector(at)).to_track_quat("-Z", "Y").to_euler()
        c = bpy.data.collections.new("inside")
        for m in bpy.data.objects:
            if m.type == "MESH" and m.get("layer") in layers:
                c.objects.link(m)
        o.light_linking.receiver_collection = c


def masonry(k, name="masonry", tint=(1.55, 1.44, 1.20)):
    return k.node_mat(name, "rock_wall_08", tint, 0.4, tide=0.62, moss=0.3, lichen=0.3, damp=0.0, stain=0.35, bump=0.012, tex=0.9)


def lancet(c, w, z0, z1, n=6):
    """A narrow pointed window's outline: upright sides, two arcs meeting at z1."""
    h = w * 1.25
    pts = [(c - w / 2, z0), (c + w / 2, z0), (c + w / 2, z1 - h)]
    for i in range(1, n):
        a = i / n
        pts.append((c + w / 2 * math.cos(a * math.pi / 2) ** 0.8, z1 - h + h * math.sin(a * math.pi / 2)))
    pts.append((c, z1))
    for i in range(n - 1, 0, -1):
        a = i / n
        pts.append((c - w / 2 * math.cos(a * math.pi / 2) ** 0.8, z1 - h + h * math.sin(a * math.pi / 2)))
    pts.append((c - w / 2, z1 - h))
    return pts


def dress_window(k, c, w, z0, z1, face, seed, sill=True):
    """The window's worked stones on the wall's inner face: jambs of long and short, an arch of wedges, a thick sill. face(s, z, out)."""
    rng = random.Random(seed)
    m = k.dressed()
    z = z0
    h = w * 1.25
    i = 0
    while z < z1 - h - 0.02:
        hh = min(rng.uniform(0.2, 0.3), z1 - h - z)
        for s in (-1, 1):
            ln = 0.2 if (i + (s > 0)) % 2 else 0.11
            p, yaw = face(c + s * (w / 2 + ln / 2), z + hh / 2, 0.012)
            k.block(p, (ln, 0.14, hh - 0.012), m, yaw, seed=seed * 50 + i * 2 + (s > 0), bevel=0.016, jit=0.007, cuts=2)
        z += hh
        i += 1
    out = lancet(c, w + 0.15, z0, z1 + 0.1)
    arc = out[2:-1]
    for a, b in zip(arc[::2], arc[2::2]):
        p, yaw = face((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, 0.012)
        ang = math.atan2(b[1] - a[1], b[0] - a[0])
        L_ = math.dist(a, b)
        from mathutils import Matrix
        B = Matrix.Rotation(yaw, 3, "Z") @ Matrix.Rotation(-ang, 3, "Y")
        k.P.rough_block("vouss", p, (L_ - 0.012, 0.14, 0.14), m, k.root, B, seed * 50 + 30 + int(a[0] * 90), 0.016, 0.006, 2)
    if sill:
        p, yaw = face(c, z0 - 0.06, 0.05)
        k.block(p, (w + 0.34, 0.24, 0.12), m, yaw, seed=seed * 50 + 49, bevel=0.02, jit=0.01, cuts=3)


def candle(k, at, h, r, rng, lit=True):
    """A stub of tallow in its own wax, burning."""
    P = k.P
    if "wax" not in k.mats:
        k.mats["wax"] = P.tinted_mat("wax", "marble_rock_02", (0.92, 0.80, 0.55), 0.5, grey=0.2, stain=0.35, stain_scale=30)
        k.mats["flame"] = P.flat_mat("flame", (1.0, 0.62, 0.2), 0.5, glow=None)
        nt = k.mats["flame"].node_tree
        bs = nt.nodes["Principled BSDF"]
        bs.inputs["Emission Color"].default_value = (1.0, 0.55, 0.16, 1)
        bs.inputs["Emission Strength"].default_value = 5.0
    wax = k.mats["wax"]
    k.boulder((at[0], at[1], at[2] + 0.004), r * 5.2, rng, wax, sink=0.4, squash=(1, 0.8, 0.16), sub=2)
    P.lathe("tallow", [(r * 1.25, 0.0), (r * 1.12, h * 0.2), (r, h * 0.55), (r * 0.94, h * 0.93), (r * 0.6, h), (r * 0.3, h - 0.012)], wax, k.root, at=at, seg=9, rng=rng)
    for _ in range(3):                                      # runs down its side
        a, l = rng.uniform(0, math.tau), h * rng.uniform(0.35, 0.8)
        c, s = math.cos(a) * r * 1.02, math.sin(a) * r * 1.02
        P.spar("run", (at[0] + c, at[1] + s, at[2] + h * 0.96), (at[0] + c * 1.15, at[1] + s * 1.15, at[2] + h - l), r * 0.2, r * 0.3, wax, k.root, 5)
    if lit:
        P.lathe("flame", [(0.004, 0.0), (0.013, 0.016), (0.012, 0.035), (0.005, 0.06), (0.001, 0.078)], k.mats["flame"], k.root, at=(at[0], at[1], at[2] + h + 0.004), seg=7, rng=rng)


# ------------------------------------------------------------------ the chapel

IN_X, OUT_X = 2.75, 3.38           # the nave's inner half width and the walls' outer faces
Y_G, Y_GO = 4.46, 5.10             # the altar's gable: its inner and outer face
Y_E, Y_EO = -4.62, -5.22           # the seaward end
EAVE, RIDGE = 2.5, 5.2
DOOR_X = 1.60                      # tile 90: the way in from the graves
ALTAR_X = -0.75


def shell(k):
    P, rng = k.P, random.Random(205)
    from mathutils import noise as mn, Vector
    mas = masonry(k)
    # --- the gable. Its west half stands to the ridge under its coping, the east half, with no roof on it, has come down to over the door
    prof = [(-OUT_X, -0.5), (OUT_X, -0.5), (OUT_X, 1.7), (3.05, 2.05), (2.8, 2.0), (2.62, 2.42), (2.3, 2.5), (2.1, 2.86), (1.5, 2.95), (1.28, 3.3), (1.0, 3.38),
            (0.86, 3.95), (0.62, 4.05), (0.56, 4.7), (0.55, 5.55), (0.42, 5.98), (0.0, 6.5), (-0.42, 6.0), (-0.55, 5.55), (-0.56, 4.92), (-OUT_X, 2.42)]
    door = [(DOOR_X - 0.5, -0.4), (DOOR_X + 0.5, -0.4), (DOOR_X + 0.5, 2.02), (DOOR_X - 0.5, 2.02)]
    bell = lancet(0.0, 0.5, 4.95, 5.95)
    wins = [(-1.42, 0.36, 1.55, 3.05), (0.32, 0.36, 1.55, 3.05)]

    def lime_g(s, z):
        n = 0.62 + 0.75 * mn.noise(Vector((s * 0.8, 3.3, z * 0.7))) + 0.35 * mn.noise(Vector((s * 2.4, 1.3, z * 2.1)))
        n -= max(0.0, 0.95 - z) * 1.6                                             # worst at the foot: bare up to over half a metre
        n -= max(0.0, 0.5 - abs(s - DOOR_X) + 0.35) * 0.5 * (z < 2.4)
        n -= max(0.0, z - 4.3) * 0.5 + (0.25 if s > 0.9 else 0.0)
        return n
    mid = (Y_G + Y_GO) / 2
    k.curve_solid("gable", prof, [door, bell] + [lancet(*w) for w in wins], Y_GO - Y_G, lambda s, d, z: (s, mid - d, z), mas, lime=lime_g, seed=1)
    face = lambda s, z, out: ((s, Y_G - out + 0.05, z), 0.0)
    for i, w in enumerate(wins):
        dress_window(k, *w, face, 11 + i)
    dress_window(k, 0.0, 0.5, 4.95, 5.95, face, 14, sill=True)
    lit = k.grey_oak()
    k.beam((DOOR_X - 0.78, Y_G + 0.04, 2.13), (DOOR_X + 0.8, Y_G + 0.04, 2.1), 0.3, 0.2, lit, 31)      # the door's lintel, a ship's timber
    for i in range(9):                                                                            # the door's jambs, and the corner's quoins
        for s in (-1, 1):
            ln = 0.22 if (i + (s > 0)) % 2 else 0.13
            k.block((DOOR_X + s * (0.5 + ln / 2 - 0.02), Y_G + 0.03, 0.12 + i * 0.225), (ln, 0.16, 0.21), k.dressed(), seed=60 + i * 2 + (s > 0), bevel=0.018, jit=0.008, cuts=2)
    # stones lying loose along the broken top, coping where it still stands
    broken = [(3.2, 1.75), (2.95, 2.05), (2.55, 2.45), (2.35, 2.52), (2.0, 2.88), (1.75, 2.92), (1.35, 3.1), (1.12, 3.4), (0.95, 3.5), (0.72, 4.05)]
    for s, z in broken:
        k.boulder((s + rng.uniform(-0.05, 0.05), mid + rng.uniform(-0.18, 0.1), z), rng.uniform(0.24, 0.4), rng, k.stone(), sink=0.2)
    sl = math.atan2(RIDGE - EAVE, OUT_X)
    n = 9
    for i in range(n):                                                                             # the west coping: long stones up the slope
        t = (i + 0.5) / n
        s, z = -OUT_X + t * (OUT_X - 0.5), 2.42 + t * 2.52
        k.block((s, mid, z + 0.08), (0.40, 0.78, 0.15), k.dressed(), tilt=(rng.uniform(-0.02, 0.02), -sl + rng.uniform(-0.03, 0.03)), seed=90 + i, bevel=0.03, jit=0.012)
    for s, z, a in ((-0.3, 6.22, 0.88), (0.3, 6.22, -0.88)):
        k.block((s, mid, z), (0.62, 0.74, 0.12), k.dressed(), tilt=(0, -a), seed=int(100 + s * 10), bevel=0.03, jit=0.012)
    for zz in (4.86,):
        k.block((0.0, mid, zz), (1.26, 0.8, 0.13), k.dressed(), seed=104, bevel=0.03, jit=0.012, cuts=5)
    k.beam((-0.36, mid, 5.72), (0.34, mid, 5.72), 0.07, 0.07, lit, 34)                       # the beam the bell hung from
    # a buttress against the gable's east corner, in two stages
    k.curve_solid("buttress", [(0, -0.5), (0.85, -0.5), (0.8, 0.95), (0.5, 1.3), (0.46, 1.62), (0.1, 2.0), (0, 2.0)], [], 0.7,
                  lambda s, d, z: (OUT_X - 0.05 + s, mid - d - 0.05, z), mas, lime=lambda s, z: -1.0, seed=2)
    k.block((OUT_X + 0.62, mid - 0.05, 1.13), (0.52, 0.78, 0.1), k.dressed(), tilt=(0, 0.75), seed=107, bevel=0.025, jit=0.012)
    k.curve_solid("stump", [(3.85, -0.9), (4.6, -0.9), (4.6, 1.15), (4.42, 0.95), (4.3, 0.5), (4.05, 0.32), (3.85, 0.1)], [], OUT_X - IN_X, lambda s, d, z: ((IN_X + OUT_X) / 2 - d, s, z), mas, lime=lambda s, z: -1.0, seed=29)
    # --- the jaw bones: set through the wall round the door, crossing over the lintel, their tips above the broken top
    bone = k.node_mat("jawbone", "sand.png", (0.94, 0.84, 0.64), 0.55, tex=0.7, damp=0.0, stain=0.55, bump=0.010, calm=((0.268, 0.235, 0.195), 0.62))      # old bone: smooth, blotched yellow-grey, no grain to it
    yb = Y_G - 0.13
    for s in (-1, 1):
        x = lambda o: DOOR_X + s * o
        k.bent([(x(0.94), yb - 0.16, -0.15), (x(1.00), yb - 0.15, 0.6), (x(1.02), yb - 0.08, 1.35), (x(0.86), yb + 0.02, 2.05), (x(0.58), yb + 0.03 + 0.03 * s, 2.7),
                (x(0.24), yb + 0.05 + 0.06 * s, 3.2), (x(0.0), yb + 0.05 + 0.07 * s, 3.52), (x(-0.16), yb + 0.05 + 0.08 * s, 3.80), (x(-0.24), yb + 0.05 + 0.08 * s, 3.93)], 0.45, bone, lambda t: 1.0 - 0.62 * t ** 1.3 + 0.26 * math.exp(-(t / 0.055) ** 2) if t < 0.97 else 0.12, flat=0.52, sides=14)
        for q, (o_, dy, z_, r) in enumerate(((0.93, -0.17, 0.17, (0.325, 0.21, 0.24)), (1.09, -0.21, 0.10, (0.20, 0.18, 0.17)))):      # the knuckle it swung on, two worn lobes
            V = []
            for a in range(17):
                for b in range(28):
                    u, v = math.pi * a / 16, math.tau * b / 28
                    d = Vector((math.sin(u) * math.cos(v), math.sin(u) * math.sin(v), math.cos(u)))
                    f = 1.0 + 0.10 * mn.noise(d * 1.6 + Vector((q * 3.0, s * 5.0, 0.0))) + 0.03 * mn.noise(d * 6.0)
                    V.append((x(o_) + d.x * r[0] * f, yb + dy + d.y * r[1] * f, z_ + d.z * r[2] * f))
            ob = P.mesh_obj("knuckle", V, [(a * 28 + b, (a + 1) * 28 + b, (a + 1) * 28 + (b + 1) % 28, a * 28 + (b + 1) % 28) for a in range(16) for b in range(28)], [(v[0], v[2]) for v in V], bone, k.root)
            for fc in ob.data.polygons:
                fc.use_smooth = True
    rope = P.tinted_mat("rope", "weathered_brown_planks", (0.75, 0.65, 0.48), 0.95, grey=0.4)
    for i in range(5):
        a = i * 0.045
        P.rope_line("lash", [(DOOR_X + 0.135 * math.cos(q), yb + 0.05 + 0.15 * math.sin(q), 3.40 + a + 0.05 * math.sin(q * 2)) for q in [j * math.tau / 12 for j in range(12)]], 0.02, rope, k.root, True)
    # --- the long wall on the crag's side
    L0, L1 = Y_E - 0.62, Y_G + 0.1
    ws = [(-3.2, 0.36, 0.95, 2.15), (-0.75, 0.36, 0.95, 2.15), (1.75, 0.36, 0.95, 2.15)]
    top = [(L1, 2.5), (1.0, 2.46), (-1.5, 2.5), (-3.0, 2.44), (-3.8, 2.4), (-4.2, 1.9), (-4.6, 1.75), (-4.9, 1.2), (L0, 1.0)]

    def lime_w(s, z):
        return 0.6 + 0.8 * mn.noise(Vector((s * 0.7, 7.3, z * 0.8))) + 0.35 * mn.noise(Vector((s * 2.1, 4.3, z * 2.4))) - max(0.0, 0.85 - z) * 1.5 - max(0.0, -3.4 - s) * 0.5
    xm = -(IN_X + OUT_X) / 2
    k.curve_solid("long", [(L0, -0.9), (L1, -0.9)] + top, [lancet(*w) for w in ws], OUT_X - IN_X, lambda s, d, z: (xm - d, s, z), mas, lime=lime_w, seed=3)
    facew = lambda s, z, out: ((-IN_X + out - 0.05, s, z), math.pi / 2)
    for i, w in enumerate(ws):
        dress_window(k, *w, facew, 21 + i)
    for s, z in ((-4.1, 2.1), (-4.45, 1.85), (-4.75, 1.5), (-5.05, 1.1)):
        k.boulder((xm + rng.uniform(-0.1, 0.1), s, z), rng.uniform(0.28, 0.4), rng, k.stone(), sink=0.2)
    roof(k, rng)


def roof(k, rng):
    """The slope over the crag's side: rafters, battens, heavy slates in courses that shorten toward the ridge, a stone ridge; stripped at its seaward end."""
    slate = k.node_mat("roofslate", PLAIN, (1.32, 1.36, 1.40), 0.75, vary=0.34, moss=0.3, lichen=0.5, damp=0.0, stain=0.35, tex=0.9, bump=0.035)
    oak = k.grey_oak()
    ye = -4.45                                                  # its seaward end
    ex, ez = -OUT_X - 0.22, EAVE - 0.2                          # the eave
    dx, dz = -ex, RIDGE - ez
    L_ = math.hypot(dx, dz)
    ux, uz = dx / L_, dz / L_
    nx, nz = -uz, ux
    sl = math.atan2(dz, dx)
    y = ye + 0.2
    i = 0
    while y < Y_G + 0.05:                                       # rafters
        k.beam((ex + 0.1, y, ez - 0.02), (0.0, y, RIDGE - 0.12), 0.11, 0.13, oak, 200 + i, jit=0.012)
        y += rng.uniform(0.62, 0.74)
        i += 1
    s = 0.0
    c = 0
    while s < L_ - 0.05:
        ex_ = 0.44 - 0.19 * (s / L_)
        y = ye + rng.uniform(-0.1, 0.12) + 0.5 * max(0.0, math.sin(c * 1.9)) * (0.4 + s / L_)
        while y < Y_G + 0.04:
            w = rng.uniform(0.36, 0.72) * (1.0 - 0.3 * s / L_)
            gone = (y < ye + 1.0 and rng.random() < 0.38) or rng.random() < 0.018
            if not gone:
                sag = 0.07 * math.sin((y - ye) / (Y_G - ye) * math.pi) * math.sin(s / L_ * math.pi) + 0.05 * math.sin((y - ye) * 0.7) * s / L_
                q = s + ex_ * 0.62 + rng.uniform(-0.025, 0.025)
                h = 0.085 - sag + rng.uniform(-0.008, 0.008)
                k.block((ex + ux * q + nx * h, y + w / 2, ez + uz * q + nz * h), (ex_ * 1.4, w - rng.uniform(0.012, 0.03), 0.052), slate, yaw=rng.gauss(0, 0.025),
                        tilt=(rng.gauss(0, 0.012), -sl + 0.095 + rng.gauss(0, 0.018)), seed=300 + c * 60 + int(y * 7), bevel=0.012, jit=0.009, cuts=1)
            y += w
        if y > 0 and c % 2 == 0:                                # battens where the slates are gone
            k.beam((ex + ux * (s + 0.1), ye - 0.12, ez + uz * (s + 0.1) + 0.03), (ex + ux * (s + 0.1), ye + 1.5, ez + uz * (s + 0.1) + 0.03), 0.05, 0.025, oak, 260 + c)
        s += ex_
        c += 1
    k.beam((0.02, ye - 0.35, RIDGE - 0.2), (0.0, Y_G, RIDGE - 0.12), 0.17, 0.22, oak, 290, cuts=9)                  # the ridge beam
    y = ye + 0.35
    i = 0
    while y < Y_G - 0.1:                                        # ridge stones, two of them gone
        w = rng.uniform(0.42, 0.6)
        if i not in (1, 5):
            z = RIDGE + 0.05 - 0.05 * math.sin((y - ye) * 0.7)
            k.block((-0.05, y + w / 2, z), (0.3, w - 0.02, 0.15), k.dressed(), yaw=rng.gauss(0, 0.03), tilt=(rng.gauss(0, 0.02), rng.gauss(-0.12, 0.05)), seed=320 + i, bevel=0.05, jit=0.013)
        y += w
        i += 1
    dark = k.oak()
    k.bent([(-IN_X + 0.12, ye + 0.35, -0.5), (-IN_X + 0.2, ye + 0.35, 1.3), (-2.05, ye + 0.35, 2.75), (-1.0, ye + 0.35, 4.1), (0.0, ye + 0.35, 5.0)], 0.27, dark, flat=0.7)      # a crook of oak from the wall's foot to the ridge


def altar(k):
    P, rng = k.P, random.Random(41)
    from mathutils import Matrix, Vector
    st, sm = k.dressed(), k.slab_mat()
    X0 = ALTAR_X
    k.on("laid_chapel")
    n = 0
    for (hw, y0, z0) in ((1.36, 2.12, 0.02), (1.14, 2.48, 0.18), (0.88, 2.84, 0.34)):         # three steps, each of worn slabs, dished where feet go
        x = X0 - hw
        while x < X0 + hw - 0.1:
            w = min(rng.uniform(0.55, 0.95), X0 + hw - x)
            if X0 + hw - x - w < 0.25:
                w = X0 + hw - x
            wear = 0.018 * math.exp(-((x + w / 2 - X0) / 0.5) ** 2)
            k.block((x + w / 2, y0 + 0.26, z0 + 0.075 - wear), (w - 0.012, 0.54, 0.165), st, yaw=rng.gauss(0, 0.012), tilt=(rng.gauss(0.01, 0.01), rng.gauss(0, 0.012)), seed=400 + n, bevel=0.035, jit=0.014, cuts=4)
            n += 1
            x += w
        k.block((X0, (y0 + 0.5 + Y_G - 0.02) / 2, z0 + 0.07), (hw * 2 - 0.02, Y_G - 0.02 - y0 - 0.5, 0.15), sm, seed=430 + n, bevel=0.03, jit=0.012, cuts=6)
    for x, y, zz, h in ((-1.18, 2.98, 0.35, 0.2), (-1.28, 3.16, 0.35, 0.12), (-1.06, 3.25, 0.35, 0.28), (0.98 - 0.35, 2.66, 0.345, 0.16), (-1.62, 2.40, 0.19, 0.14)):
        candle(k, (X0 + 0.0 + x if x > 0 else x, y, zz), h, 0.042, rng)
    k.on("chapel_altar")
    z = 0.50
    ay = 3.62
    k.block((X0, ay, z + 0.4), (1.42, 0.68, 0.84), st, seed=441, bevel=0.05, jit=0.02, cuts=7)                          # the altar: one block, a panel cut in its face,
    k.block((X0 - 0.42, ay - 0.36, z + 0.42), (0.5, 0.07, 0.6), st, seed=442, bevel=0.02, jit=0.01)
    k.block((X0 + 0.3, ay - 0.36, z + 0.42), (0.78, 0.07, 0.6), st, seed=443, bevel=0.02, jit=0.01)
    dark = P.flat_mat("cut", (0.05, 0.05, 0.045), 1.0)
    for a in range(16):                                                                                                 # a holed stone's ring cut in it
        q = a * math.tau / 16
        for r, w in ((0.19, 0.022), (0.065, 0.03)):
            b = P.box("ring", (X0 + 0.02 + r * math.cos(q), ay - 0.40, z + 0.44 + r * math.sin(q)), (r * 0.45, 0.014, w), dark, k.root)
            b.rotation_euler = (0, -q + math.pi / 2, 0)
    k.block((X0 + 0.02, ay - 0.03, z + 0.87), (1.74, 0.92, 0.13), st, tilt=(0.0, 0.012), seed=444, bevel=0.035, jit=0.016, cuts=7)      # its table
    top = z + 0.935
    for x, y, h, r in ((-0.72, 0.12, 0.26, 0.042), (-0.60, -0.02, 0.15, 0.05), (-0.48, 0.17, 0.33, 0.036), (-0.36, 0.04, 0.10, 0.045), (0.44, 0.14, 0.30, 0.04), (0.57, -0.03, 0.17, 0.05), (0.68, 0.14, 0.23, 0.036), (0.76, -0.12, 0.09, 0.042)):
        candle(k, (X0 + x, ay + y, top), h, r, rng, lit=h != 0.10)
    # the salt: a grey heap spilling from the altar's foot, a wooden scoop in it
    salt = P.salt_mat()
    P.tint_mat(salt, (0.55, 0.57, 0.60))
    salt = k.node_mat("saltgrain", "sand.png", (1.34, 1.22, 1.02), 0.90, tex=1.1, damp=0.0, stain=0.34, bump=0.06)
    k.mats["salt_heap"] = salt
    k.on("laid_chapel")
    from mathutils import noise as mn

    def under(x, y):                                       # what it lies on: a step's top or the floor
        for hw, y0, top_ in ((0.88, 2.84, 0.49), (1.14, 2.48, 0.33), (1.36, 2.12, 0.17)):
            if abs(x - X0) < hw and y > y0:
                return top_
        return floor_z(x, y)
    px, py, pz, step = X0 + 0.94, 3.14, 0.80, 0.012         # poured at the altar's corner, lying at its own slope down over the steps
    n_ = 130
    poured = lambda x, y: pz - 0.92 * math.hypot(x - px, (y - py) * 1.08) * (1 + 0.24 * mn.noise((x * 2.6, y * 2.6, 3.0))) - 0.10 * math.exp(-math.hypot(x - px, y - py) / 0.12) + 0.02 * mn.noise((x * 5, y * 5, 5.0)) + 0.022 * mn.noise((x * 16, y * 16, 1.0)) + 0.012 * mn.noise((x * 38, y * 38, 2.0))
    def pile(x, y):                                        # T212: and heaped up again round the crystals that grew in it
        return poured(x, y) + 0.15 * math.exp(-((x - 0.42) ** 2 + (y - 3.10) ** 2) / 0.09) + 0.085 * max(math.exp(-((x - c[0]) ** 2 + (y - c[1]) ** 2) / (r * 1.7) ** 2) for c, _, _, r in GREAT)
    k.heap = lambda x, y: max(under(x, y), pile(x, y))
    V = [(px + (i - n_ / 2) * step, py + (j - n_ / 2) * step) for i in range(n_ + 1) for j in range(n_ + 1)]
    Z = [pile(x, y) for x, y in V]
    F = [(i * (n_ + 1) + j, (i + 1) * (n_ + 1) + j, (i + 1) * (n_ + 1) + j + 1, i * (n_ + 1) + j + 1) for i in range(n_) for j in range(n_)]
    F = [f for f in F if any(Z[q] > under(*V[q]) for q in f)]
    used = sorted({q for f in F for q in f})
    ix = {q: i for i, q in enumerate(used)}
    o = P.mesh_obj("salt", [(*V[q], Z[q]) for q in used], [tuple(ix[q] for q in f) for f in F], [V[q] for q in used], salt, k.root)
    for f in o.data.polygons:
        f.use_smooth = True
    for i in range(820):
        a, r = rng.uniform(math.pi * 0.9, math.tau * 1.05), 0.60 + rng.expovariate(1 / 0.15) * (1.0 + 0.8 * mn.noise((i * 0.37, 1.0, 2.0))) - rng.random() * 0.12
        x, y = px + r * math.cos(a), py + r * math.sin(a)
        if y < 3.2:
            k.boulder((x, y, max(under(x, y), pile(x, y))), 0.014 + 0.05 * rng.random() ** 2.2, rng, salt, sink=0.1, squash=(1, 0.9, 0.8), sub=1)
    k.beam((0.10, 2.80, k.heap(0.10, 2.80) - 0.10), (-0.20, 2.60, k.heap(0.10, 2.80) + 0.25), 0.05, 0.036, k.grey_oak(), 460, cuts=2)      # (across the screen: pointed at the camera it was a hole in the salt)
    k.on("chapel_altar")
    # over it, where another faith would hang its sign: an old ship's rib stood on end, a holed stone hung from it
    rib = k.node_mat("rib", "weathered_brown_planks", (0.85, 0.75, 0.63), 0.5, tex=1.4, damp=0.0, stain=0.55, bump=0.03)
    yr = Y_G - 0.2
    k.bent([(X0 - 1.02, yr, 0.02), (X0 - 1.10, yr, 1.2), (X0 - 0.98, yr - 0.02, 2.2), (X0 - 0.60, yr - 0.06, 3.02), (X0 - 0.10, yr - 0.12, 3.44), (X0 + 0.20, yr - 0.14, 3.58)], 0.25, rib, lambda t: 1.0 - 0.38 * t, flat=0.8)
    for z_, x_ in ((0.75, -1.07), (1.6, -1.08), (2.5, -0.9)):                                                          # the pegs its planks hung on
        P.spar("peg", (X0 + x_, yr - 0.06, z_), (X0 + x_ - 0.02, yr - 0.2, z_ + 0.01), 0.018, 0.014, rib, k.root, 6)
    rope = k.mats.setdefault("altar_rope", P.tinted_mat("rope2", "weathered_brown_planks", (1.15, 1.0, 0.74), 0.95, grey=0.4))
    hx, hy, hz = X0 + 0.02, yr - 0.14, 2.52
    hang = [(hx - 0.03, hy, 3.62), (hx, hy, 3.1), (hx + 0.03, hy, hz + 0.34), (hx + 0.03, hy - 0.10, hz + 0.16), (hx + 0.045, hy - 0.04, hz + 0.03), (hx + 0.045, hy + 0.04, hz + 0.03), (hx + 0.03, hy + 0.10, hz + 0.16), (hx + 0.03, hy, hz + 0.34)]
    run = []
    for a, b in zip(hang, hang[1:]):
        m = max(2, int((Vector(b) - Vector(a)).length / 0.012))
        run += [Vector(a).lerp(Vector(b), i / m) for i in range(m)]
    for e in range(3):                                                                                                  # three strands laid round each other
        P.rope_line("hang%d" % e, [tuple(p + 0.017 * Vector((math.cos(i * 0.55 + e * math.tau / 3), math.sin(i * 0.55 + e * math.tau / 3), 0))) for i, p in enumerate(run)], 0.017, rope, k.root)
    for i in range(5):                                                                                                  # whipped where the two ends meet
        P.rope_line("whip", [(hx + 0.03 + 0.045 * math.cos(q), hy + 0.045 * math.sin(q), hz + 0.30 + i * 0.022) for q in [j * math.tau / 10 for j in range(10)]], 0.012, rope, k.root, True)
    hag = k.node_mat("hagstone", PLAIN, (1.08, 1.12, 1.15), 0.9, damp=0.0, stain=0.5, lichen=0.35, vary=0.1, tex=0.45, bump=0.03)
    rings = []
    from mathutils import noise as mn_
    for i in range(49):                                                                                                 # a beach stone the sea wore a hole through, nearer one side
        a = (i % 48) / 48 * math.tau
        d = Vector((math.cos(a), 0, math.sin(a)))
        ro = 0.33 * (1 + 0.13 * math.sin(a + 3.9) + 0.09 * math.sin(2 * a + 0.8) + 0.05 * math.sin(3 * a + 2.0) + 0.03 * math.sin(5 * a))
        ri = 0.128 * (1 + 0.16 * math.sin(2 * a + 1.1) + 0.08 * math.sin(3 * a))
        out_, in_ = Vector((hx, hy, hz - 0.14)) + d * ro, Vector((hx + 0.045, hy, hz - 0.115)) + d * ri
        c, w = (out_ + in_) / 2, (out_ - in_).length / 2
        rad = (out_ - in_).normalized()
        ring_ = []
        for b in [j * math.tau / 18 for j in range(18)]:
            v = c + rad * (w * math.copysign(abs(math.cos(b)) ** 0.8, math.cos(b))) + Vector((0, 1, 0)) * ((0.060 + 0.012 * math.sin(a + 1)) * math.copysign(abs(math.sin(b)) ** 0.8, math.sin(b)))
            n3 = 0.020 * mn_.noise(v * 9.0) + 0.012 * mn_.noise(v * 26.0) - 0.022 * max(0.0, mn_.noise(v * 17.0 + Vector((4, 1, 2))) - 0.28)      # lumps, grain and pits
            ring_.append(v + (rad * math.cos(b) + Vector((0, 1, 0)) * math.sin(b)) * n3)
        rings.append(ring_)
    o = P.loft("hagstone", rings, hag, k.root, tex_m=0.5)
    for p in o.data.polygons:
        p.use_smooth = True


# T212: metres: where each stands in the salt, which way it leans, its length and half its thickness; the first is the great one, its point broken.
# None leans at the camera (+x -y): seen along its length it is a slab lying down.
GREAT = [((0.40, 3.20, 0.36), (0.25, 0.09, 1.0), 1.50, 0.158), ((0.57, 3.19, 0.34), (0.50, 0.34, 0.9), 0.68, 0.105), ((0.24, 3.07, 0.46), (-0.30, -0.36, 1.0), 0.54, 0.095),
         ((0.47, 3.00, 0.38), (0.12, -0.10, 1.0), 0.42, 0.088), ((0.12, 3.14, 0.60), (-0.62, -0.38, 0.8), 0.36, 0.074), ((0.60, 3.06, 0.32), (0.52, 0.02, 0.9), 0.36, 0.07), ((0.33, 2.90, 0.42), (-0.22, -0.16, 1.0), 0.26, 0.062)]


def great_crystal(k):
    """T212: the great salt crystal out of the heap at the altar's corner, smaller ones round its foot, by the dungeons' builder
    (tools/render_crystals.py), salt crusted on their lower halves. It stands on the altar's layer; `render` takes its picture once more
    with the light in it ("chapel_glow")."""
    import render_crystals as C
    from mathutils import Vector
    rng = random.Random(212)
    k.on("chapel_altar")
    day, salt = C.stone_mat(), k.mats["salt_heap"]
    for i, (at, lean, length, r) in enumerate(GREAT):
        o = C.crystal("great%d" % i, at, lean, length, r, day, k.root, rng, snapped=i in (0, 3))
        C.worn(o, r, rng, 0.5 if i == 0 else 0.35, chips=3 if i == 0 else 1)
        o["crystal"] = True
        d = Vector(lean).normalized()
        if i == 0:                                         # thickest at its foot
            for w in o.data.vertices:
                t = (w.co - Vector(at)).dot(d)
                on = Vector(at) + d * t
                w.co = on + (w.co - on) * (1.0 + 0.24 * max(0.0, 1.0 - t / length))
        u = d.cross(Vector((0, 0, 1))).normalized()
        v = d.cross(u)
        for _ in range(round(300 * length * r / (1.50 * 0.158))):      # salt crusted on it, thick at the foot, thin a third of the way up
            t, a = 0.2 + min(0.5, rng.expovariate(1 / 0.11)), rng.uniform(0, math.tau)
            c = k.boulder(Vector(at) + d * length * t + (u * math.cos(a) + v * math.sin(a)) * r * (0.9 + (0.16 * (1 - t) if i == 0 else 0)), 0.018 + 0.055 * rng.random() ** 2, rng, salt, sink=0.42, squash=(1, 0.9, 0.7), sub=1)
            c["crust"] = True
    k.on("laid_chapel")                                    # what broke off it, flat on the steps, most of it by the heap
    for i in range(34):
        a, far = rng.uniform(math.pi * 0.95, math.tau * 0.93), 0.56 + min(0.6, rng.expovariate(1 / 0.16))
        x, y = 0.19 + far * math.cos(a), 3.14 + far * math.sin(a)
        if i % 4:
            k.boulder((x, y, k.heap(x, y)), 0.035 + 0.075 * rng.random() ** 2, rng, day, sink=0.2, squash=(1, 0.6, 0.35), sub=1)
        else:
            b, r = rng.uniform(0, math.tau), rng.uniform(0.022, 0.042)
            C.worn(C.crystal("shard%d" % i, (x, y, k.heap(x, y) + r * 0.5), (math.cos(b), math.sin(b), rng.uniform(-0.03, 0.03)), r * rng.uniform(2.6, 4.2), r, day, k.root, rng), r, rng, 0.5, chips=1)
    k.on("chapel_altar")
    k.tag()


def light_up(k):
    """The crystals of `great_crystal` with the light in them, on a layer of their own."""
    import render_crystals as C
    lit = C.crystal_mat("salt", root=1.8, fade=1.5, core=0.5)      # (its light low down inside, its points dim)
    for o in k.sc.objects:
        if o.get("crust"):
            o["layer"] = "chapel_glow"
        if o.get("crystal"):
            o["layer"] = "chapel_glow"
            o.data.materials.clear()
            o.data.materials.append(lit)


LIT_AT, LIT_R = (0.42, 3.10, 0.60), 1.15                                  # m: the middle of its light on what stands round it, and how far that reaches


def lit_picture(k, tmp):
    """The crystals with the light in them, and that light on the salt, the steps and the altar's side: the same stones in the same place, so the
    picture lies over the floor's and the altar's and dies away into them. (The candles light that corner as far as the game's own lighting
    goes, so a light there shows no colour.)"""
    import numpy as np
    from PIL import Image
    light_up(k)
    alone = np.asarray(k.picture("chapel_glow", tmp, pad=LIT_R * 97)).astype(float) / 255
    stones = k.bpy.data.collections.new("lit_by_it")                          # (not the crystals: a lamp on their faces burnt them white)
    for o in k.sc.objects:
        if o.get("layer") in ("laid_chapel", "chapel_altar") or o.get("crust"):
            stones.objects.link(o)
    for o in k.sc.objects:                                                    # (by night most of what light there is comes from it)
        if o.type == "LIGHT":
            o.data.energy *= 0.42
    for at, watts in (((0.52, 2.98, 0.98), 4.5), ((0.13, 3.02, 0.92), 2.6)):      # before it and to the altar's side of it
        li = k.bpy.data.lights.new("own", "POINT")
        li.energy, li.shadow_soft_size, li.color = watts, 0.16, (0.42, 1.0, 0.8)
        o = k.bpy.data.objects.new("own", li)
        o.parent, o.location = k.root, at
        k.sc.collection.objects.link(o)
        o.light_linking.receiver_collection = stones
    for o in k.sc.objects:
        if o.get("layer") in ("laid_chapel", "chapel_altar"):
            o["layer"] = "chapel_glow"
    both = np.asarray(k.picture("chapel_glow", tmp, pad=-1)).astype(float) / 255      # (the same window)
    _, _, gx, gy = SCENES["chapel"]["canvas"]
    X, Y, Z = LIT_AT
    yy, xx = np.mgrid[0:alone.shape[0], 0:alone.shape[1]]
    d = np.hypot(xx / K - gx - (X + Y) / T * 48, (yy / K - gy - (X - Y) / T * 32 + Z * 48.1) * 1.3) / (LIT_R * 64.5)
    near = np.clip(1 - d, 0, 1)
    near = near * near * (3 - 2 * near) * both[..., 3]
    near[near < 0.03] = 0
    both[..., 3] = alone[..., 3] + (1 - alone[..., 3]) * near
    return Image.fromarray((both * 255 + 0.5).astype("uint8"))


def font(k):
    P, rng = k.P, random.Random(51)
    x, y = -2.08, 0.52
    z = floor_z(x, y)
    st = k.dressed()
    k.block((x, y, z + 0.06), (0.86, 0.86, 0.2), st, yaw=0.05, seed=501, bevel=0.04, jit=0.016, cuts=5)
    prof = [(0.23, 0.12), (0.17, 0.22), (0.165, 0.46), (0.22, 0.54), (0.40, 0.68), (0.415, 0.99), (0.33, 1.0), (0.30, 0.93)]
    o = P.lathe("font", prof, st, k.root, at=(x, y, z), seg=8, rng=rng)
    dark = P.flat_mat("fontwater", (0.03, 0.05, 0.048), 0.05)
    P.lathe("brim", [(0.325, 0.985), (0.2, 0.985), (0.001, 0.985)], dark, k.root, at=(x, y, z), seg=16, rng=rng)
    for i in range(3):
        k.weed((x + 0.25 * math.cos(i * 1.4 - 1.9), y - 0.3, z + 0.99), rng, 2, 0.34, True, 0.06)


def pew(k, x0, x1, y, z, seed, yaw=0.0, tilt=(0.0, 0.0), weeds=0, broken=False):
    """A black oak pew facing the altar: two ends with worn round shoulders, a seat, two boards of back, a rail."""
    from mathutils import Matrix, Vector
    P, rng = k.P, random.Random(seed)
    oak = k.oak()
    before = set(k.bpy.data.objects)
    root = P.sub_root("pew", k.root, ((x0 + x1) / 2, y, z))
    root.rotation_euler = (tilt[0], tilt[1], yaw)
    L_ = x1 - x0
    keep = k.root
    k.root = root
    for s in (-1, 1):                                             # its ends, cut from a plank: a scooped arm and a round head
        pts = [(-0.24, 0.0), (0.22, 0.0), (0.22, 0.52), (0.1, 0.56), (-0.02, 0.64), (-0.08, 0.86), (-0.06, 0.97), (-0.13, 1.05), (-0.22, 1.02), (-0.255, 0.92)]
        k.curve_solid("end", pts, [], 0.075, lambda a, d, h, s=s: (s * (L_ / 2 - 0.035) + d, a, h), oak, voxel=0.026, relief=0.0, soft=0.006, seed=seed + s, courses=False)
    if not (broken and rng.random() < 2):
        k.block((0, 0.03, 0.44), (L_ - 0.09, 0.36, 0.045), oak, seed=seed * 7 + 1, bevel=0.012, jit=0.006)
    k.block((0, -0.19, 0.64), (L_ - 0.09, 0.03, 0.20), oak, tilt=(0.1, 0), seed=seed * 7 + 2, bevel=0.008, jit=0.006)
    k.block((0.0, -0.215, 0.83), (L_ - 0.09, 0.03, 0.15), oak, tilt=(0.1, 0), seed=seed * 7 + 3, bevel=0.008, jit=0.006)
    k.block((0, -0.23, 0.935), (L_ - 0.06, 0.075, 0.05), oak, seed=seed * 7 + 4, bevel=0.014, jit=0.006)
    k.block((0, -0.17, 0.22), (L_ - 0.09, 0.03, 0.12), oak, seed=seed * 7 + 5, bevel=0.008, jit=0.006)
    for i in range(weeds):
        k.weed((rng.uniform(-L_ / 2, L_ / 2) * 0.85, -0.245, 0.96), rng, 3, 0.42, True, 0.13)
    k.root = keep


def pew_places():
    """The seven pews that stand in rows: (side, row) -> x0, x1, y, z, seed, yaw, tilt, weeds."""
    a, b = (-2.68, -1.12), (1.14, 2.66)
    out = {}
    for i, y in enumerate([-0.53, -1.59, -2.66, -3.72]):
        out["l", i] = (a[0], a[1], y, floor_z(-1.9, y) - (0, 0, 0.02, 0.1)[i], 610 + i, (0.0, 0.02, -0.06, 0.13)[i], ((0.0, 0.0), (0.015, 0.0), (-0.03, 0.05), (0.16, -0.10))[i], (0, 1, 3, 4)[i])
        if i != 2:
            out["r", i] = (b[0], b[1], y + (0, 0.05, 0, -0.06)[i], floor_z(1.9, y) - (0, 0.02, 0, 0.13)[i], 620 + i, (-0.02, 0.07, 0, -0.24)[i],
                           ((0.0, 0.0), (0.02, 0.035), (0, 0), (-0.2, 0.17))[i], (1, 2, 0, 4)[i])
    return out


def pews(k):
    for side in "lr":
        k.on("chapel_pews_" + side)
        for (s, _), (x0, x1, y, z, seed, yaw, tilt, weeds) in pew_places().items():
            if s == side:
                pew(k, x0, x1, y, z, seed, yaw=yaw, tilt=tilt, weeds=weeds)
    pew(k, -0.55, 1.0, -2.78, -0.42, 624, yaw=0.62, tilt=(-0.62, 0.10), weeds=2)               # the one afloat, across the aisle: as far as he can go


# ------------------------------------------------------------------ T207: the drowned who sit in them by night

SITTERS = ("chapel_dead_l", "chapel_dead_r")
SWAY = 6                                                                  # px of their picture left clear round them: pew_ghosts.gdshader draws them that far aside


def sitters(k):
    """tools/pew_sitters.py's people in the pews. Built for their own pictures only: they cast no shade on the chapel's."""
    import pew_sitters
    for side in "lr":
        k.on("chapel_dead_" + side)
        rows = {}
        for (s, row), (x0, x1, y, z, _, yaw, tilt, _) in pew_places().items():
            if s == side:
                root = k.P.sub_root("pew_seat", k.root, ((x0 + x1) / 2, y, z))
                root.rotation_euler = (tilt[0], tilt[1], yaw)
                rows[row] = (root, x1 - x0)
        for o in pew_sitters.seat(k, side, rows):
            for m in o.data.materials:
                m["drowned"] = True                                       # (how they go from sight is in `clear`)


def rails():
    """Where each row's rail lies on the screen, for the sway: y - x * 2/3 from the scene's middle, px, which is one number all along a pew."""
    import bpy  # noqa: F401 (mathutils comes with it)
    from mathutils import Euler, Vector
    out = [[], [], [], []]
    for (_, row), (x0, x1, y, z, _, yaw, tilt, _) in pew_places().items():
        for end in (-0.7, 0.0, 0.7):
            p = Vector(((x0 + x1) / 2, y, z)) + Euler((tilt[0], tilt[1], yaw)).to_matrix() @ Vector((end, -0.23, 0.96))
            sx, sy = (p.x + p.y) / T * 48, (p.x - p.y) / T * 32 - p.z * 48.1
            out[row].append(round(sy - sx * 2 / 3, 1))
    return out


def clear(k):
    """A material that shows, as light, how much of a sitter is there: all of his head and shoulders, less down his back, nothing at his feet;
    and what is under water goes from sight as the pews do."""
    m = k.bpy.data.materials.new("holdout_clear")
    m.use_nodes = True
    nt = m.node_tree
    N, L = nt.nodes, nt.links
    N.clear()
    tc, geo = N.new("ShaderNodeTexCoord"), N.new("ShaderNodeNewGeometry")
    zs = []
    for src in (tc.outputs["Object"], geo.outputs["Position"]):
        sp = N.new("ShaderNodeSeparateXYZ")
        L.new(src, sp.inputs[0])
        zs.append(sp.outputs["Z"])
    up = N.new("ShaderNodeMapRange")
    up.interpolation_type = "SMOOTHSTEP"
    up.inputs["From Min"].default_value, up.inputs["From Max"].default_value = -0.10, 0.60
    L.new(zs[0], up.inputs["Value"])

    def math_(op, a, b):
        n = N.new("ShaderNodeMath")
        n.operation = op
        for i, v in enumerate((a, b)):
            if isinstance(v, (int, float)):
                n.inputs[i].default_value = v
            else:
                L.new(v, n.inputs[i])
        return n.outputs[0]
    see = math_("POWER", math.e, math_("MULTIPLY", math_("MAXIMUM", math_("MULTIPLY", zs[1], -1.0), 0.0), -WATER_K))
    em, out = N.new("ShaderNodeEmission"), N.new("ShaderNodeOutputMaterial")
    rim = N.new("ShaderNodeLayerWeight")                                     # most of him at his edges, the least where one looks straight through
    rim.inputs["Blend"].default_value = 0.42
    thin = math_("ADD", math_("MULTIPLY", rim.outputs["Facing"], 0.52), 0.50)
    L.new(math_("MULTIPLY", math_("MULTIPLY", up.outputs[0], see), math_("MINIMUM", thin, 1.0)), em.inputs["Strength"])
    L.new(em.outputs[0], out.inputs["Surface"])
    return m


def picture_of_sitters(k, layer, tmp, samples=48):
    """One side's sitters, a row at a time from the altar down (so whoever sits nearer covers the one before him, but shows him through where he
    thins): their look, and how clear each part is. The pews, the floor and the shell cut them."""
    import numpy as np
    import render_device
    from bpy_extras.object_utils import world_to_camera_view
    from mathutils import Vector
    from PIL import Image
    sc = k.sc
    r = sc.render
    veil = clear(k)
    whole = None
    for o in sc.objects:
        if o.type == "MESH" and o.get("layer") == "chapel_shell":
            o.visible_shadow = False                                      # (the roof's shade left half of them black: they are lit as one company)
    for row in range(4):
        mine = [o for o in sc.objects if o.get("sitter") and o.get("layer") == layer and o["row"] == row]
        if not mine:
            continue
        for o in sc.objects:
            if o.type == "MESH":
                hold = bool(o.get("lid")) or o.get("layer") in ("chapel_pews_l", "chapel_pews_r", "chapel_shell")
                o.is_holdout = hold
                o.visible_camera = (hold or o in mine) and not o.get("bounce")
                o.hide_render = bool(o.get("sitter")) and o not in mine
        at = [world_to_camera_view(sc, sc.camera, o.matrix_world @ Vector(c)) for o in mine for c in o.bound_box]
        r.use_border, r.use_crop_to_border = True, False
        r.border_min_x, r.border_max_x = min(p.x for p in at) - 0.005, max(p.x for p in at) + 0.005
        r.border_min_y, r.border_max_y = min(p.y for p in at) - 0.005, max(p.y for p in at) + 0.005
        shots = []
        for veiled in (False, True):
            sc.cycles.samples = 16 if veiled else render_device.samples(samples)
            sc.cycles.use_denoising = not veiled
            sc.view_settings.view_transform = "Raw" if veiled else "Standard"
            k.bpy.context.view_layer.material_override = None
            slots = [(sl, sl.material) for o in mine for sl in o.material_slots]
            if veiled:
                for sl, _ in slots:
                    sl.material = veil
            r.filepath = os.path.join(tmp, "sit.png")
            k.bpy.ops.render.render(write_still=True)
            if veiled:
                for sl, m in slots:
                    sl.material = m
            shots.append(np.asarray(Image.open(r.filepath).convert("RGBA")).astype(float) / 255)
        a = shots[0][..., 3] * np.clip(shots[1][..., 0], 0, 1)
        c = shots[0][..., :3]
        if whole is None:
            whole = np.zeros((*a.shape, 4))
        under = whole[..., 3] * (1 - a)
        t = a + under
        whole[..., :3] = np.where(t[..., None] > 0, (c * a[..., None] + whole[..., :3] * under[..., None]) / np.maximum(t, 1e-6)[..., None], c)
        whole[..., 3] = t
    r.use_border = False
    sc.view_settings.view_transform = "Standard"
    return Image.fromarray((np.clip(whole, 0, 1) * 255 + 0.5).astype("uint8"))


def front(k):
    """The wall toward the bay: a stump by the gable, then only its footing at the dry end (the way in), then stumps the waves break on; the
    seaward end knee high; and over it all the few rafters still hanging from the ridge."""
    P, rng = k.P, random.Random(71)
    mas = masonry(k)
    xm = (IN_X + OUT_X) / 2
    for i, (y0, y1, prof) in enumerate((
                        (-1.35, 0.35, [(0.0, 0.35), (0.3, 0.72), (0.7, 0.8), (0.95, 0.5), (1.3, 0.42), (1.7, 0.1)]),
            (-3.55, -2.1, [(0.0, -0.05), (0.3, 0.16), (0.7, 0.30), (1.0, 0.22), (1.2, 0.05), (1.45, -0.1)]),
            (-5.2, -4.35, [(0.0, 1.30), (0.22, 1.42), (0.42, 1.05), (0.6, 0.62), (0.85, 0.2)]))):
        out = [(y0, -0.9), (y1, -0.9)] + [(y0 + s, z) for s, z in reversed(prof)]
        k.curve_solid("stump%d" % i, out, [], OUT_X - IN_X, lambda s, d, z: (xm - d, s, z), mas, lime=lambda s, z: 0.25 + 0.7 * __import__("mathutils").noise.noise((s, 2.2, z * 1.4)) - max(0, 0.8 - z), seed=30 + i)
        for s, z in prof[1:-1]:
            k.boulder((xm + rng.uniform(-0.12, 0.12), y0 + s, z), rng.uniform(0.24, 0.38), rng, k.stone(), sink=0.25)
    prof = [(-OUT_X, 0.95), (-2.95, 0.85), (-2.6, 0.55), (-2.1, 0.50), (-1.75, 0.22), (-1.2, 0.28), (-0.8, 0.02), (-0.3, -0.14), (0.35, -0.10), (0.75, 0.14), (1.2, 0.40), (1.75, 0.46), (2.05, 0.2), (2.6, 0.34), (2.95, 0.7), (OUT_X, 0.85)]
    ym = (Y_E + Y_EO) / 2
    k.curve_solid("end", [(-OUT_X, -1.1), (OUT_X, -1.1)] + list(reversed(prof)), [], Y_E - Y_EO, lambda s, d, z: (s, ym - d, z), mas, lime=lambda s, z: -1.0, seed=40)
    for s, z in prof:
        for _ in range(rng.choice((0, 1, 1, 2))):
            k.boulder((max(-3.15, min(3.15, s + rng.uniform(-0.2, 0.2))), ym + rng.uniform(-0.14, 0.14), z), rng.uniform(0.2, 0.46), rng, k.stone(), sink=0.32)
    for i in range(16):
        k.boulder((rng.gauss(0.0, 0.9), Y_EO - abs(rng.gauss(0.0, 0.5)), -0.62), rng.uniform(0.25, 0.6), rng, k.stone(), sink=0.2)
    for i, x in enumerate((-2.9, 2.95)):                                # the end's two buttresses, broken off
        k.curve_solid("butt%d" % i, [(0, -1.1), (0.8, -1.1), (0.72, 0.1), (0.4, 0.42), (0, 0.55)], [], 0.66, lambda s, d, z, x=x: (x + d, Y_EO + 0.05 - s, z), mas, lime=lambda s, z: -1.0, seed=50 + i)
    # the bare rafters: pegged at the ridge, most broken short, one down with its foot in the water
    oak = k.grey_oak()
    ex, ez = OUT_X + 0.1, EAVE - 0.15
    for i, (y, t, sag) in enumerate(((1.5, 0.17, 0.0), (0.3, 0.29, 0.02), (-0.7, 0.12, 0.0), (-1.9, 0.10, 0.0), (-3.0, 0.34, 0.03), (-4.1, 0.20, 0.0))):
        a = (0.02, y, RIDGE - 0.16)
        b = (ex * t, y + 0.03 * math.sin(i * 3), RIDGE - 0.16 + (ez - RIDGE) * t - sag)
        k.beam(a, b, 0.11, 0.14, oak, 700 + i, jit=0.016, cuts=7)
        for q in range(3):                                              # the splintered end
            k.beam((b[0] - 0.05, b[1] + (q - 1) * 0.03, b[2] + 0.02), (b[0] + rng.uniform(0.06, 0.2), b[1] + (q - 1) * 0.035, b[2] - rng.uniform(0.02, 0.12)), 0.025, 0.05, oak, 720 + i * 3 + q, cuts=1, bevel=0.004)
    k.beam((0.55, -2.75, 0.62), (2.35, -1.35, -0.42), 0.11, 0.14, oak, 742, jit=0.018, cuts=7)      # the longest, snapped: its foot in the water
    k.beam((1.35, -4.35, 2.9 - 2.4), (3.6, -1.9, -0.35), 0.12, 0.14, oak, 741, jit=0.018, cuts=7)
    # what fell: along the footing, more of it outside, thinning into the sea; the dry end trodden clear
    for i in range(74):
        y = rng.uniform(-5.4, 4.3)
        x = IN_X + 0.32 + rng.gauss(0.15, 0.42)
        if 1.2 < y < 3.45 and x < 3.9:                                  # (the way in)
            continue
        s = rng.uniform(0.14, 0.42)
        wet = k.node_mat("wetstone", "rock_wall_08", (1.35, 1.27, 1.10), 0.4, vary=0.2, damp=0.0, moss=0.1, stain=0.35)
        k.boulder((x, y, floor_z(x, y) - 0.03 if y > 0.6 else -0.05 - 0.10 * max(0, 1.4 - y) * 0.7), s, rng, wet if s < 0.3 else k.stone(), sink=0.2)


def foam_mat(k):
    """Broken froth: the photo of nothing, only the light on it: pale where a noise lets it through (`amt` the vertex envelope)."""
    if "foam" in k.mats:
        return k.mats["foam"]
    bpy = k.bpy
    m = bpy.data.materials.new("foam")
    m.use_nodes = True
    nt = m.node_tree
    N, L = nt.nodes, nt.links
    bs = N["Principled BSDF"]
    bs.inputs["Base Color"].default_value = (0.56, 0.60, 0.56, 1)
    bs.inputs["Roughness"].default_value = 0.6
    a, geo = N.new("ShaderNodeAttribute"), N.new("ShaderNodeNewGeometry")
    a.attribute_name = "amt"
    n1 = N.new("ShaderNodeTexNoise")
    n1.inputs["Scale"].default_value, n1.inputs["Detail"].default_value, n1.inputs["Roughness"].default_value, n1.inputs["Distortion"].default_value = 5.0, 8.0, 0.68, 1.4
    L.new(geo.outputs["Position"], n1.inputs["Vector"])
    s = N.new("ShaderNodeMath")
    s.operation = "ADD"
    L.new(a.outputs["Fac"], s.inputs[0])
    L.new(n1.outputs["Fac"], s.inputs[1])
    r = N.new("ShaderNodeMapRange")
    r.clamp = True
    r.inputs["From Min"].default_value, r.inputs["From Max"].default_value, r.inputs["To Max"].default_value = 1.02, 1.16, 0.85
    L.new(s.outputs[0], r.inputs["Value"])
    L.new(r.outputs[0], bs.inputs["Alpha"])
    k.mats["foam"] = m
    return m


def froth(k, name, x0, x1, y0, y1, amount, z=0.012, step=0.06):
    """A sheet at the water's surface, its froth where amount(x, y) says."""
    import numpy as np
    nx, ny = int((x1 - x0) / step) + 1, int((y1 - y0) / step) + 1
    V = [(x0 + i * step, y0 + j * step, z) for i in range(nx) for j in range(ny)]
    F = [(i * ny + j, (i + 1) * ny + j, (i + 1) * ny + j + 1, i * ny + j + 1) for i in range(nx - 1) for j in range(ny - 1)]
    o = k.P.mesh_obj(name, V, F, [(v[0], v[1]) for v in V], foam_mat(k), k.root)
    at = o.data.attributes.new("amt", "FLOAT", "POINT")
    at.data.foreach_set("value", np.array([amount(v[0], v[1]) for v in V], "f4"))
    o.visible_shadow = False
    return o


def nave_floor(k):
    P, rng = k.P, random.Random(81)
    from mathutils import noise as mn
    sm = k.slab_mat()
    x_lo, x_hi, y_lo, y_hi = -IN_X - 0.1, IN_X + 0.5, Y_E - 0.1, Y_G + 0.7
    sand = P.tinted_mat("bed", "rock_wall_08", (0.50, 0.44, 0.34), 1.0, grey=0.3, stain=0.5, stain_scale=6.0)
    import numpy as np
    nx, ny = 60, 100
    V = []
    for i in range(nx + 1):
        for j in range(ny + 1):
            x, y = x_lo + (x_hi - x_lo) * i / nx, y_lo + (y_hi - y_lo) * j / ny
            V.append((x, y, floor_z(x, y) - 0.035 + 0.02 * mn.noise((x * 2, y * 2, 1.0)) - (0.10 if y > 1.2 else 2.2) * max(0.0, x - IN_X - 0.1)))
    F = [(i * (ny + 1) + j, (i + 1) * (ny + 1) + j, (i + 1) * (ny + 1) + j + 1, i * (ny + 1) + j + 1) for i in range(nx) for j in range(ny)]
    P.mesh_obj("bed", V, F, [(v[0] / 1.5, v[1] / 1.5) for v in V], sand, k.root)
    y, r = y_hi - 0.05, 0
    lay = lambda cx, cy, w, d, sunk, yaw: k.block((cx, cy, floor_z(cx, cy) - 0.03 - 0.014 * math.exp(-(cx / 0.7) ** 2) - sunk + rng.uniform(-0.012, 0.012)), (w - rng.uniform(0.012, 0.05), d - rng.uniform(0.012, 0.05), 0.09), sm, yaw=yaw,
                tilt=(math.atan((floor_z(cx, cy + 0.2) - floor_z(cx, cy - 0.2)) / 0.4) + rng.gauss(0, 0.012 + sunk * 0.6), -math.atan((floor_z(cx + 0.2, cy) - floor_z(cx - 0.2, cy)) / 0.4) + rng.gauss(0, 0.012 + sunk * 0.6)),
                seed=800 + r * 20 + int(cx * 3), bevel=0.024, jit=0.014, cuts=3)
    while y > y_lo + 0.1:                                                # flags in uneven courses across the nave, long and short, no two joints in line
        d = rng.choice((0.30, 0.38, 0.52, 0.66, 0.92))
        x = x_lo + rng.uniform(-0.6, 0.0)
        while x < x_hi - 0.05:
            w = rng.choice((0.34, 0.5, 0.62, 0.9, 1.25, 1.5)) * rng.uniform(0.88, 1.12)
            cx, cy = x + w / 2, y - d / 2
            if not (cx > IN_X + 0.1 and (cy < 1.0 or rng.random() < 0.45)) and rng.random() > 0.05 and not (cy > Y_G and abs(cx - DOOR_X) > 0.6):
                sunk = rng.uniform(0.02, 0.05) if rng.random() < 0.16 else 0.0
                if w > 0.8 and rng.random() < 0.4:                       # cracked across, its halves gone their own ways
                    q = w * rng.uniform(0.35, 0.65)
                    lay(x + q / 2, cy, q, d, sunk, rng.gauss(0, 0.03))
                    lay(x + q + (w - q) / 2, cy, w - q, d, rng.uniform(0.0, 0.035), rng.gauss(0, 0.03))
                elif d > 0.8 and rng.random() < 0.7:                     # two short ones in a deep course
                    lay(cx, y - d * 0.27, w, d * 0.54, sunk, rng.gauss(0, 0.02))
                    lay(cx, y - d * 0.77, w, d * 0.46, 0.0, rng.gauss(0, 0.02))
                else:
                    lay(cx, cy, w, d, sunk, rng.gauss(0, 0.022))
            x += w
        y -= d
        r += 1
    blown = k.node_mat("blown_sand", "sand.png", (0.86, 0.80, 0.71), 0.1, damp=0.0, stain=0.3, tex=3.15)
    def drift(x, y):
        lo = 1.55 + 0.75 * mn.noise((x * 1.1, 4.0, 1.0)) + 0.25 * mn.noise((x * 3.7, 9.0, 1.0))      # where the last tide left off
        a = math.exp(-max(0.0, IN_X + 0.35 - x) / 0.62) + 0.9 * math.exp(-((x - DOOR_X - 0.25 * math.sin(y * 2)) / 0.5) ** 2 - ((y - Y_G) / 1.0) ** 2)
        a += 0.62 * mn.noise((x * 1.25, y * 0.9, 11.0)) + 0.22 * mn.noise((x * 3.4, y * 3.0, 5.0))
        rim = IN_X + 0.16 + 0.34 * mn.noise((y * 1.5, 2.0, 7.0)) + 0.10 * mn.noise((y * 5.0, 3.0, 7.0))      # and ragged where the wall stood
        return max(0.0, a) / (1.0 + math.exp(-(y - lo) / 0.09)) / (1.0 + math.exp((x - rim) / 0.05))
    V = [(x_lo + 0.05 * i, 0.9 + 0.05 * j) for i in range(int((x_hi - x_lo) / 0.05) + 1) for j in range(int((y_hi - 0.9) / 0.05) + 1)]
    nj = int((y_hi - 0.9) / 0.05) + 1
    ni = len(V) // nj
    H_ = [max(0.0, min(1.0, (drift(x, y) - 0.34) / 0.30)) for x, y in V]      # drifts that lie over whole flags, feathered at their edge
    o = P.mesh_obj("blown", [(x, y, floor_z(x, y) - 0.030 + 0.078 * h * h * (3 - 2 * h) + 0.007 * mn.noise((x * 9, y * 9, 1.0))) for (x, y), h in zip(V, H_)],
                   [(i * nj + j, (i + 1) * nj + j, (i + 1) * nj + j + 1, i * nj + j + 1) for i in range(ni - 1) for j in range(nj - 1)
                    if max(H_[i * nj + j], H_[(i + 1) * nj + j], H_[(i + 1) * nj + j + 1], H_[i * nj + j + 1]) > 0.02], V, blown, k.root)
    for f in o.data.polygons:
        f.use_smooth = True
    wk = [(-2.2, 1.35), (-1.5, 1.15), (-0.7, 1.0), (0.2, 0.95), (1.0, 0.75), (1.8, 0.72), (2.5, 0.45), (0.5, 0.1), (-0.4, -1.1), (2.9, 1.0)]
    for x, y in wk:                                                      # wrack along the water's edge
        k.weed((x, y, floor_z(x, y)), rng, 4, 0.34, False, 0.2)
    for i in range(26):                                                  # shells, pebbles and chips washed up on the slabs
        x, y = rng.uniform(-2.5, 3.2), rng.uniform(0.5, 2.6)
        k.boulder((x, y, floor_z(x, y)), rng.uniform(0.03, 0.09), rng, k.stone(), sink=0.1, sub=2)

    def line(x, y):                                                      # the water's own edge on the slabs
        z = floor_z(x, y) - 0.012 + 0.02 * mn.noise((x * 1.3, y * 1.3, 4.0))
        return 0.50 * math.exp(-(z / 0.012) ** 2) if -IN_X + 0.05 < x < IN_X + 0.4 else 0.0
    froth(k, "edge", -IN_X, IN_X + 0.6, 0.2, 2.2, line, z=0.02, step=0.03)

    def swell(x, y):                                                     # the swell on the fallen wall and the seaward end
        a = 0.0
        dx = x - (IN_X + 0.45)
        if -5.6 < y < 1.0:
            a = 0.56 * math.exp(-((dx - 0.35) / 0.40) ** 2) + 0.18 * math.exp(-((dx + 0.5) / 0.35) ** 2)
            a *= 0.72 + 0.5 * mn.noise((x * 0.6, y * 0.9, 2.0))
        dy = Y_EO - y
        if -3.6 < x < 3.9:
            a = max(a, 0.56 * math.exp(-((dy - 0.28) / 0.34) ** 2) * (0.75 + 0.5 * mn.noise((x * 0.9, y * 0.6, 6.0))))
        return a
    froth(k, "swell", -4.3, 4.9, -6.6, 1.2, swell, z=0.014, step=0.07)


def chapel(k, dead=False):
    if not dead:
        k.on("laid_chapel")
        nave_floor(k)
        k.on("chapel_altar")
        altar(k)
        great_crystal(k)
        k.on("chapel_font")
        font(k)
        k.on("chapel_front")
        front(k)
    k.on("chapel_shell")
    shell(k)
    pews(k)
    if dead:                                                       # (only what cuts them, and the ground sheet below)
        sitters(k)
    k.tag()
    n = 72                                                         # the floor again, the sand and the deep round it, as one plain sheet: it cuts what stands below them
    V = [(x, y, floor_z(x, y) - 0.02 if abs(x) < IN_X and Y_E < y < Y_G else (0.0 if y > 1.8 else -1.4)) for x in [i * 0.25 - 9 for i in range(n + 1)] for y in [j * 0.25 - 9 for j in range(n + 1)]]
    lid = k.P.mesh_obj("lid", V, [(i * (n + 1) + j, (i + 1) * (n + 1) + j, (i + 1) * (n + 1) + j + 1, i * (n + 1) + j + 1) for i in range(n) for j in range(n)], [(v[0], v[1]) for v in V], k.P.flat_mat("holdout", k.P.GROUND_RGB, 1.0), k.root)
    lid["lid"] = True
    lid.visible_shadow = lid.visible_diffuse = lid.visible_glossy = lid.visible_transmission = False
    b = k.P.box("bounce", (0, 0, -1.6), (90, 90, 0.1), k.P.flat_mat("holdout", k.P.GROUND_RGB, 1.0), k.root)      # the sand and the sea throw light up
    b["bounce"] = True
    k.sky_from_the_bay(("laid_chapel", "chapel_shell", "chapel_altar", "chapel_font", "chapel_pews_l", "chapel_pews_r"), (6.5, -6.5, 6.5), (-0.8, 1.2, 1.0), BAY)
    k.sky_from_the_bay(("laid_chapel", "chapel_shell"), (3.5, -2.0, 7.5), (0.6, 4.2, 0.3), 420.0, 6.0)      # and down over the altar, or the wall behind it goes black
    k.sky_from_the_bay(("laid_chapel",), (1.0, -1.5, 8.0), (-1.2, 0.8, 0.0), 520.0, 8.0)      # the floor's shade still shows its stone
    k.drown()


# ------------------------------------------------------------------ the yard

def dyke(k, name, s0, s1, line, prof, seed, caps=True, thick=0.54, foot=-0.12, tide=0.0, loose=3.5):
    """Dry-stone wall from s0 to s1 along line(s) -> (x, y, yaw): flat stones in no courses, battered, rounder capstones, some of it down."""
    rng = random.Random(seed)
    from mathutils import noise as mn
    mat = k.node_mat("masonry_dry", "rock_wall_08", (1.45, 1.35, 1.12), 0.45, moss=0.45, lichen=0.35, damp=0.35, stain=0.35, bump=0.012, tex=0.8) if not tide else \
        k.node_mat("masonry_sea", "rock_wall_08", (1.45, 1.35, 1.12), 0.45, moss=0.15, lichen=0.2, damp=0.5, stain=0.4, bump=0.012, tex=0.8, tide=tide)
    cap = k.node_mat("capsea" if tide else "capstone", "rock_wall_08", (1.60, 1.50, 1.30), 0.45, vary=0.2, tide=tide, moss=0.4, lichen=0.4, damp=0.0, stain=0.35)

    def put(s, d, z):
        x, y, a = line(s)
        d *= 1.0 - 0.28 * max(0.0, z)
        return (x - math.sin(a) * d, y + math.cos(a) * d, z)
    k.curve_solid(name, [(s0, foot), (s1, foot)] + [(s, z) for s, z in reversed(prof)], [], thick, put, mat, voxel=0.045, relief=0.075, cell=(0.36, 0.34, 0.15), soft=0.03, seed=seed, courses=False)
    if caps:
        s = s0 + 0.1
        top = lambda s: next((a[1] + (b[1] - a[1]) * (s - a[0]) / max(0.01, b[0] - a[0]) for a, b in zip(prof, prof[1:]) if a[0] <= s <= b[0]), 0.0)
        while s < s1 - 0.05:
            w = rng.uniform(0.22, 0.42)
            z = top(s + w / 2)
            if rng.random() < 0.93:
                k.boulder(put(s + w / 2, rng.uniform(-0.08, 0.08), z - 0.02), w * 1.22, rng, cap, sink=0.2, squash=(1.0, 0.95, 0.62))
            s += w * rng.uniform(0.8, 1.0)
    for i in range(int((s1 - s0) * loose)):                         # what has rolled off it
        s = rng.uniform(s0, s1)
        k.boulder(put(s, rng.choice((-1, 1)) * (0.34 + abs(rng.gauss(0, 0.2))), 0.0), rng.uniform(0.1, 0.3), rng, cap, sink=0.25)
    return cap


def slate(k, at, w, h, kind, seed, yaw=0.0, lean=0.0, side=0.0, pale=False):
    """A grave slate, no two alike: round, shouldered, notched, pointed or a broken stump, set in the turf and leaning."""
    rng = random.Random(seed)
    from mathutils import Matrix, Vector
    mat = k.node_mat("slatepale" if pale else "slatedark", PLAIN, (1.70, 1.68, 1.62) if pale else (0.95, 0.93, 0.84), 0.65, vary=0.12, moss=0.2, lichen=0.55, damp=0.2, stain=0.4, tex=0.7, bump=0.012)
    a = w / 2
    if kind == "round":
        top = [(a * math.cos(q), h - a * 0.8 + a * 0.8 * math.sin(q)) for q in [i * math.pi / 10 for i in range(11)]]
    elif kind == "shoulder":
        top = [(a, h * 0.78), (a * 0.68, h * 0.80)] + [(a * 0.66 * math.cos(q), h * 0.80 + h * 0.2 * math.sin(q)) for q in [i * math.pi / 8 for i in range(9)]] + [(-a * 0.68, h * 0.80), (-a, h * 0.78)]
    elif kind == "notch":
        top = [(a, h * 0.92), (a * 0.7, h), (a * 0.25, h * 0.98), (0.0, h * 0.86), (-a * 0.3, h * 0.97), (-a * 0.75, h * 0.99), (-a, h * 0.9)]
    elif kind == "point":
        top = [(a, h * 0.72), (a * 0.5, h * 0.9), (a * 0.05, h), (-a * 0.5, h * 0.88), (-a, h * 0.7)]
    else:
        top = [(a, h * 0.55), (a * 0.45, h * 0.8), (a * 0.1, h * 0.66), (-a * 0.3, h), (-a * 0.7, h * 0.74), (-a, h * 0.9)]
    pts = [(-a * 0.96, -0.2), (a * 0.96, -0.2)] + top
    R_ = Matrix.Rotation(yaw, 3, "Z") @ Matrix.Rotation(lean, 3, "X") @ Matrix.Rotation(side, 3, "Y")
    o0 = Vector(at)
    k.curve_solid("slate", pts, [], rng.uniform(0.06, 0.09), lambda s, d, z: tuple(o0 + R_ @ Vector((s, d, z))), mat, voxel=0.02, relief=0.0, soft=0.014, seed=seed, courses=False)
    if kind in ("round", "shoulder") and rng.random() < 0.6:      # a holed stone's ring, cut long ago
        dark = k.P.flat_mat("cut", (0.035, 0.034, 0.03), 1.0)
        for i in range(12):
            q = i * math.tau / 12
            p = o0 + R_ @ Vector((0.09 * math.cos(q), -0.045, h * 0.68 + 0.09 * math.sin(q)))
            k.P.rough_block("ring", p, (0.05, 0.012, 0.014), dark, k.root, R_ @ Matrix.Rotation(-q + math.pi / 2, 3, "Y"), i, 0.002, 0.0, 1)
    for i in range(7):                                             # turf grown up round its foot
        q = rng.uniform(0, math.tau)
        tuft(k, (at[0] + a * 1.05 * math.cos(q), at[1] + 0.09 * math.sin(q) - 0.02, 0.0), rng)


def tuft(k, at, rng, h=0.16, n=9):
    """Beach grass, a few blades."""
    m = "grass%d" % rng.randrange(3)
    if m not in k.mats:
        k.mats[m] = k.P.flat_mat(m, ((0.12, 0.125, 0.045), (0.18, 0.155, 0.07), (0.085, 0.10, 0.035))[int(m[-1])], 0.9)
    V, F = [], []
    for i in range(n):
        q, r = rng.uniform(0, math.tau), rng.uniform(0, 0.05)
        l, b = h * rng.uniform(0.5, 1.2), rng.uniform(0.02, 0.10)
        x, y = at[0] + r * math.cos(q), at[1] + r * math.sin(q)
        c, s = math.cos(q + 1.57) * 0.007, math.sin(q + 1.57) * 0.007
        j = len(V)
        V += [(x - c, y - s, at[2]), (x + c, y + s, at[2]), (x + b * 0.45 * math.cos(q), y + b * 0.45 * math.sin(q), at[2] + l * 0.7), (x + b * math.cos(q), y + b * math.sin(q), at[2] + l)]
        F += [(j, j + 1, j + 2), (j + 2, j + 3, j)]
    k.P.mesh_obj("tuft", V, F, [(v[0], v[1]) for v in V], k.mats[m], k.root)


def sheet(k, name, mat, box, amount, z=0.004, step=0.05, edge=(0.95, 1.12), scale=4.0):
    """A stain or a skin of something on the ground: the material, its edge broken by noise where amount(x, y) falls."""
    import numpy as np
    x0, x1, y0, y1 = box
    nx, ny = int((x1 - x0) / step) + 1, int((y1 - y0) / step) + 1
    V = [(x0 + i * step, y0 + j * step, z) for i in range(nx) for j in range(ny)]
    F = [(i * ny + j, (i + 1) * ny + j, (i + 1) * ny + j + 1, i * ny + j + 1) for i in range(nx - 1) for j in range(ny - 1)]
    o = k.P.mesh_obj(name, V, F, [(v[0], v[1]) for v in V], mat, k.root)
    at = o.data.attributes.new("amt", "FLOAT", "POINT")
    at.data.foreach_set("value", np.array([amount(v[0], v[1]) for v in V], "f4"))
    o.visible_shadow = False
    if mat.get("sheet"):
        return o
    mat["sheet"] = True
    nt = mat.node_tree
    N, L = nt.nodes, nt.links
    a, geo, n1, s, r = N.new("ShaderNodeAttribute"), N.new("ShaderNodeNewGeometry"), N.new("ShaderNodeTexNoise"), N.new("ShaderNodeMath"), N.new("ShaderNodeMapRange")
    a.attribute_name = "amt"
    n1.inputs["Scale"].default_value, n1.inputs["Detail"].default_value, n1.inputs["Roughness"].default_value = scale, 8.0, 0.65
    L.new(geo.outputs["Position"], n1.inputs["Vector"])
    s.operation = "ADD"
    L.new(a.outputs["Fac"], s.inputs[0])
    L.new(n1.outputs["Fac"], s.inputs[1])
    r.clamp = True
    r.inputs["From Min"].default_value, r.inputs["From Max"].default_value = edge
    L.new(s.outputs[0], r.inputs["Value"])
    L.new(r.outputs[0], N["Principled BSDF"].inputs["Alpha"])
    return o


def yard(k):
    import numpy as np
    from mathutils import noise as mn
    P, rng = k.P, random.Random(95)
    G = lambda gx, gy, z=0.0: k.g(gx, gy, z)
    # ---- the slates: twos and threes, no rows
    def clump(layer, stones):
        k.on(layer)
        for i, (gx, gy, w, h, kind, yaw, lean, side, pale) in enumerate(stones):
            x, y, _ = G(gx, gy)
            slate(k, (x, y, 0.0), w, h, kind, int(gx * 100 + gy * 10), yaw, lean, side, pale)
    clump("grave_a", [(87.92, 237.46, 0.46, 0.80, "shoulder", 0.1, 0.12, 0.10, False), (88.36, 237.12, 0.40, 0.60, "round", -0.12, -0.10, -0.06, True), (87.70, 237.02, 0.36, 0.46, "broken", 0.22, 0.12, -0.10, False)])
    clump("grave_d", [(86.72, 237.36, 0.44, 0.74, "round", 0.2, -0.14, 0.12, False), (87.12, 237.68, 0.36, 0.50, "broken", -0.1, 0.08, -0.05, True), (87.06, 237.10, 0.38, 0.62, "shoulder", -0.16, 0.10, 0.08, False)])
    clump("grave_b", [(89.70, 236.95, 0.50, 0.88, "round", -0.06, -0.16, -0.10, False), (89.80, 237.58, 0.38, 0.56, "point", 0.16, 0.10, 0.12, False), (90.06, 237.24, 0.34, 0.48, "notch", 0.05, -0.12, 0.09, True)])      # (further along, the palisade's bank hides them)
    # ---- the newest grave: a mound, its slate still clean
    # (owner, 2026-12-28: "Make sure the dug out mound is sandy and not random earth on the beach": all of it the game's own sand, damp where it was dug)
    earth = k.node_mat("grave_sand", "sand.png", (0.98, 0.93, 0.86), 0.05, damp=0.0, stain=0.34, tex=3.15, bump=0.02)
    k.on("grave_e")
    ex, ey, _ = G(88.16, 241.62)

    def heap(name, x, y, a, b, h, seed, p=2.0):
        nx, ny = 30, 44
        V = []
        for i in range(nx + 1):
            for j in range(ny + 1):
                u, v = i / nx * 2 - 1, j / ny * 2 - 1
                r = (abs(u) ** p + abs(v) ** p) ** (1 / p)
                q = max(0.0, 1 - r ** 2.2)
                V.append((x + u * a, y + v * b, h * q ** 0.75 * (0.88 + 0.36 * mn.noise((u * a * 3.4, v * b * 3.4, seed))) + 0.018 * q * mn.noise((u * a * 14, v * b * 14, seed)) - 0.012))
        F = [(i * (ny + 1) + j, (i + 1) * (ny + 1) + j, (i + 1) * (ny + 1) + j + 1, i * (ny + 1) + j + 1) for i in range(nx) for j in range(ny)]
        o = P.mesh_obj(name, V, F, [(v[0], v[1]) for v in V], earth, k.root)
        for f in o.data.polygons:
            f.use_smooth = True
        for _ in range(int(16 * a * b * 4)):
            u, v = rng.uniform(-0.95, 0.95), rng.uniform(-0.95, 0.95)
            r = (abs(u) ** p + abs(v) ** p) ** (1 / p)
            if r < 1.02:
                k.boulder((x + u * a, y + v * b, h * max(0, 1 - r ** 2.2) ** 0.75 * 0.9 - 0.01), rng.uniform(0.03, 0.085), rng, earth, sink=0.3, squash=(1.0, 0.9, 0.6), sub=2)
    heap("mound", ex, ey, 0.42, 0.95, 0.22, 3.0, 3.2)
    slate(k, (ex + 0.02, ey + 1.05, 0), 0.44, 0.72, "round", 951, 0.04, 0.05, 0.02, True)
    slate(k, (ex - 0.78, ey + 1.02, 0), 0.38, 0.50, "point", 952, -0.12, -0.10, 0.11, False)
    # ---- the open one's spoil, a board under it, a mattock laid on it
    k.on("grave_f")
    hx, hy, _ = G(87.32, 238.88)
    heap("spoil", hx, hy, 0.37, 0.88, 0.42, 9.0)
    oak = k.grey_oak()
    k.beam((hx - 0.1, hy - 0.62, 0.20), (hx + 0.24, hy + 0.40, 0.46), 0.035, 0.035, oak, 961, jit=0.004)
    iron = P.worn_iron() if hasattr(P, "worn_iron") else P.flat_mat("iron", (0.03, 0.03, 0.03), 0.5)
    k.beam((hx + 0.23, hy + 0.37, 0.455), (hx + 0.33, hy + 0.67, 0.50), 0.19, 0.02, iron, 962, jit=0.004)      # his spade, its blade in line with it (a mattock's head made a cross)
    # ---- laid flat: the pit, the salt, the worn way
    k.on("laid_graves")
    px, py, _ = G(88.14, 238.92)
    A, B, D = 0.36, 0.95, 1.15
    pit = k.node_mat("pit_sand", "sand.png", (0.74, 0.67, 0.57), 0.05, damp=0.0, stain=0.4, tex=3.15, bump=0.03)
    V, F, n = [], [], 48
    ring = []
    for i in range(n):
        q = i * math.tau / n
        c, s = math.cos(q), math.sin(q)
        w = 1.0 / max(abs(c) ** 5 + abs(s) ** 5, 1e-6) ** 0.2
        ring.append((A * c * w * (1 + 0.05 * mn.noise((c * 3, s * 3, 1.0))), B * s * w * (1 + 0.03 * mn.noise((c * 3, s * 3, 5.0)))))
    levels = 9
    for l in range(levels):
        t = l / (levels - 1)
        for i, (x, y) in enumerate(ring):
            f = 1.0 - 0.10 * t + 0.05 * mn.noise((x * 6, y * 6, t * 4))
            V.append((px + x * f, py + y * f, 0.012 - D * t))
    for l in range(levels - 1):
        for i in range(n):
            j = (i + 1) % n
            F.append((l * n + i, l * n + j, (l + 1) * n + j, (l + 1) * n + i))
    F.append(tuple((levels - 1) * n + i for i in range(n)))
    P.mesh_obj("pit", V, F, [(v[0], v[1]) for v in V], pit, k.root)
    lid_v = [(px + x * 1.0, py + y * 1.0, 0.0) for x, y in ring] + [(px + 60 * math.cos(i * math.tau / n), py + 60 * math.sin(i * math.tau / n), 0.0) for i in range(n)]
    lid = P.mesh_obj("lid", lid_v, [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], [(v[0], v[1]) for v in lid_v], P.flat_mat("holdout", P.GROUND_RGB, 1.0), k.root)      # the ground, unseen but for its bounce: the pit shows only through its hole
    lid["lid"] = True
    way = k.node_mat("way_sand", "sand.png", (0.80, 0.74, 0.66), 0.1, damp=0.0, stain=0.25, tex=3.15)
    spill = lambda x, y: 0.80 * math.exp(-max(0.0, max(abs(x - px) - A, abs(y - py) - B)) / 0.34) if not (abs(x - px) < A * 0.9 and abs(y - py) < B * 0.9) else 0.0
    sheet(k, "rim", earth2(k), (px - 1.6, px + 1.2, py - 1.9, py + 1.9), spill)
    for x, y, a_, b_ in ((hx, hy, 0.40, 0.86), (ex, ey, 0.42, 0.95)):      # and what ran from the heaps, thinning over the turf
        sheet(k, "ran", earth2(k), (x - 1.2, x + 1.2, y - 1.7, y + 1.7), lambda u, v, x=x, y=y, a_=a_, b_=b_: 0.80 * math.exp(-max(0.0, math.hypot((u - x) / a_, (v - y) / b_) - 1.0) / 0.32))
    path = [G(89.0, 236.2), G(89.15, 237.4), G(89.25, 238.8), G(89.6, 240.3), G(89.9, 241.9), G(90.05, 243.4), G(90.0, 244.9)]

    def way_(x, y):
        d = 9.0
        for a, b in zip(path, path[1:]):
            vx, vy = b[0] - a[0], b[1] - a[1]
            t = max(0.0, min(1.0, ((x - a[0]) * vx + (y - a[1]) * vy) / (vx * vx + vy * vy)))
            d = min(d, math.hypot(x - a[0] - vx * t, y - a[1] - vy * t))
        return 0.66 * math.exp(-(d / 0.42) ** 2)
    sheet(k, "way", way, (G(87.2, 0)[0], G(91.2, 0)[0], G(0, 245.0)[1], G(0, 236.1)[1]), way_)
    x, y, _ = G(87.25, 240.30)                                     # one slate fallen flat
    k.block((x, y, 0.01), (0.42, 0.74, 0.07), k.mats["slatedark"], yaw=0.5, tilt=(0.03, 0.02), seed=985, bevel=0.03, jit=0.02, cuts=4)
    salt = P.salt_mat()
    P.tint_mat(salt, (0.80, 0.80, 0.78))
    a, b = 0.60, 1.16                                              # the line of salt round the newest

    def line(x, y):
        q = math.atan2((y - ey) / b, (x - ex) / a)
        c, s = math.cos(q), math.sin(q)
        w = 1.0 / max(abs(c) ** 3 + abs(s) ** 3, 1e-6) ** (1 / 3)
        R_ = math.hypot(a * c * w, b * s * w)
        return 0.68 * math.exp(-((math.hypot(x - ex, y - ey) - R_ - 0.03 * math.sin(q * 5)) / 0.055) ** 2)
    sheet(k, "salt", salt, (ex - 0.9, ex + 0.9, ey - 1.5, ey + 1.5), line, z=0.012, step=0.03, edge=(0.92, 1.05), scale=14.0)
    for i in range(170):
        q = rng.uniform(0, math.tau)
        c, s = math.cos(q), math.sin(q)
        w = 1.0 / max(abs(c) ** 3 + abs(s) ** 3, 1e-6) ** (1 / 3)
        k.boulder((ex + a * c * w + rng.gauss(0, 0.035), ey + b * s * w + rng.gauss(0, 0.035), 0.0), rng.uniform(0.015, 0.045), rng, salt, sink=0.1, squash=(1, 0.9, 0.7), sub=1)
    for i in range(120):                                           # dune grass where the turf thins into the sand, and between the stones
        t = rng.random()
        gx, gy = rng.choice(((88.75 + rng.gauss(0, 0.2), 236.6 + 1.8 * t), (88.6 - 2.7 * t + rng.gauss(0, 0.25), 238.5 + 2.7 * t + rng.gauss(0, 0.25)), (rng.uniform(85.8, 88.4), rng.uniform(236.6, 241.2))))
        x, y, _ = G(gx + rng.gauss(0, 0.05), gy + rng.gauss(0, 0.05))
        if (abs(x - px) > A + 0.1 or abs(y - py) > B + 0.1) and all(math.hypot((x - u) / a_, (y - v) / b_) > 1.12 for u, v, a_, b_ in ((hx, hy, 0.40, 0.90), (ex, ey, 0.62, 1.2))):
            tuft(k, (x, y, 0), rng, 0.2, 12)
    k.tag()


def earth2(k):
    return k.node_mat("rim_sand", "sand.png", (0.94, 0.88, 0.80), 0.05, damp=0.0, stain=0.3, tex=3.15, bump=0.02)


def wall(k):
    """The stone wall: out of the sea, the gateway, the pier the palisade dies into; and from the palisade up into the cliff."""
    from mathutils import noise as mn
    P, rng = k.P, random.Random(205)
    # ---- north: from the palisade's bank to the cliff, climbing it in steps as it was built up against the rock; one way through
    k.on("stone_wall_n")
    y0 = k.g(0, 236.05)[1]
    X = lambda gx: k.g(gx, 0)[0]
    line = lambda s: (s, y0 + 0.09 * math.sin(s * 1.1), 0.0)
    prof = [(X(84.2), 3.1), (X(84.8), 2.85), (X(85.3), 2.4), (X(85.8), 2.0), (X(86.3), 1.6), (X(86.75), 1.3), (X(87.2), 1.10), (X(87.55), 0.92), (X(87.8), 0.62), (X(88.1), 0.40), (X(88.3), 0.16), (X(88.46), 0.02)]
    cap = dyke(k, "north", X(84.2), X(88.46), line, prof, 71, thick=0.6)
    dyke(k, "north2", X(89.54), X(92.1), line, [(X(89.54), 0.02), (X(89.7), 0.22), (X(89.95), 0.52), (X(90.2), 0.72), (X(90.45), 1.12), (X(90.9), 1.34), (X(91.2), 1.72), (X(92.1), 2.05)], 72, thick=0.6)
    for i in range(56):                                            # broken through where the way goes: what came down lies at both ends, the way itself trodden clear
        e = i % 2
        x, y, _ = k.g((88.36 - abs(rng.gauss(0, 0.42))) if e else (89.64 + abs(rng.gauss(0, 0.42))), 236.12 + rng.gauss(0.1, 0.26))
        k.boulder((x, y, 0), rng.uniform(0.13, 0.42), rng, cap, sink=0.28, squash=(1, 0.9, 0.6))
    for i in range(34):                                            # the cliff's own fallen blocks, that it is footed on and wedged among, the biggest at the rock
        a = abs(rng.gauss(0, 0.8))
        x, y, _ = k.g(84.7 + a, 236.42 + rng.gauss(0, 0.2))
        k.boulder((x, y, max(0.0, 1.1 - a) * rng.uniform(0.0, 1.1)), rng.uniform(0.35, 0.95) * (1.0 - 0.3 * min(1.0, a)), rng, cap, sink=0.25, squash=(1, 0.85, 0.75))
    # ---- the pier: battered, as high as the last stakes, falling to the gateway
    k.on("stone_pier")
    xp = k.g(92.46, 0)[0]
    S_ = lambda gy: -k.g(0, gy)[1]
    down = lambda s: (xp + 0.04 * math.sin(s * 2), -s, -math.pi / 2)
    capn = dyke(k, "pier", S_(240.8), S_(242.5), down, [(S_(240.8), 1.72), (S_(241.2), 1.66), (S_(241.42), 1.22), (S_(241.7), 1.08), (S_(241.95), 0.66), (S_(242.2), 0.42), (S_(242.5), 0.05)], 73, thick=0.7, loose=4.0)
    for i in range(34):                                            # broken through where the way goes: what came down lies at its end
        x, y, _ = k.g(92.5 + rng.gauss(0, 0.36), 242.05 + rng.gauss(0.1, 0.3))
        k.boulder((x, y, 0), rng.uniform(0.14, 0.42), rng, capn, sink=0.28, squash=(1, 0.9, 0.6))
    # ---- the sea wall: its landward end a pier on the tide line, then down into the sea, each year shorter
    k.on("stone_wall_s")
    (xa, ya, _), (xb, yb, _) = k.g(93.28, 244.62), k.g(94.35, 249.5)
    L_ = math.hypot(xb - xa, yb - ya)
    an = math.atan2(yb - ya, xb - xa)
    run = lambda s: (xa + (xb - xa) * s / L_ + 0.10 * math.sin(s * 1.3) * math.sin(an), ya + (yb - ya) * s / L_ - 0.10 * math.sin(s * 1.3) * math.cos(an), an)
    prof = [(0.0, 0.1), (0.2, 0.42), (0.42, 0.62), (0.6, 1.08), (0.95, 1.26), (1.5, 1.12), (2.1, 0.98), (2.5, 0.72), (2.9, 0.78), (3.4, 0.66), (3.8, 0.40), (4.2, 0.34), (4.6, 0.12), (L_, -0.1)]
    capw = dyke(k, "sea", 0.0, L_, run, prof, 74, thick=0.78, foot=-0.75, tide=0.42, loose=6.0)
    for i in range(20):
        x, y, _ = run(rng.gauss(0.1, 0.3))
        k.boulder((x + rng.gauss(0, 0.4), y, -0.02), rng.uniform(0.16, 0.44), rng, capw, sink=0.25, squash=(1, 0.9, 0.6))
    for i in range(26):                                            # what the winters have taken off its end
        s = L_ - 1.6 + abs(rng.gauss(0, 1.1))
        x, y, _ = run(s)
        k.boulder((x + rng.gauss(0, 0.42), y + rng.gauss(0, 0.3), -0.12 - 0.12 * max(0, s - L_ + 0.6)), rng.uniform(0.2, 0.52), rng, capw, sink=0.15, squash=(1, 0.9, 0.62))
    for i in range(12):
        s = rng.uniform(0.8, L_)
        x, y, _ = run(s)
        k.weed((x + 0.42, y, 0.22 + rng.uniform(-0.1, 0.12)), rng, n=4, length=0.3)
    def swash(x, y):
        s = ((x - xa) * math.cos(an) + (y - ya) * math.sin(an))
        d = abs(-(x - xa) * math.sin(an) + (y - ya) * math.cos(an))
        if s < 0.6 or s > L_ + 0.7:
            return 0.0
        return 0.85 * math.exp(-((d - 0.5 - 0.12 * mn.noise((s * 1.7, d, 2.0))) / 0.13) ** 2) * (0.55 + 0.6 * mn.noise((s * 1.1, d * 2, 7.0)))
    k.tag()
    b = P.box("bounce", (0, 0, -1.6), (90, 90, 0.1), P.flat_mat("holdout", P.GROUND_RGB, 1.0), k.root)
    b["bounce"] = True
    k.sky_from_the_bay(("stone_wall_n", "stone_pier", "stone_wall_s"), (9.0, -5.0, 6.0), (1.5, -1.5, 0.6), 850.0)
    froth(k, "swell", min(xa, xb) - 1.2, max(xa, xb) + 1.2, yb - 1.0, ya + 0.3, swash)
    k.drown()
    k.tag()


# ------------------------------------------------------------------ out

def render(scene, layers, work):
    import tempfile
    import numpy as np
    from PIL import Image, ImageDraw
    k = Kit(scene)
    if scene == "chapel" and set(layers) & set(SITTERS):
        assert not set(layers) - set(SITTERS), "the sitters' pictures by themselves: they would shade the others"
        chapel(k, True)
    else:
        {"chapel": chapel, "yard": yard, "wall": wall}[scene](k)
    os.makedirs(work, exist_ok=True)
    layers = sorted(layers, key=lambda n: (n == "chapel_glow") + 2 * (n == "shadow"))      # (lit crystals would light the other pictures)
    w, h, gx, gy = SCENES[scene]["canvas"]
    with tempfile.TemporaryDirectory() as tmp:
        for name in layers:
            if name == "shadow":
                shadow(k, tmp, work, scene)
                continue
            img = picture_of_sitters(k, name, tmp) if name in SITTERS else lit_picture(k, tmp) if name == "chapel_glow" else k.picture(name, tmp)
            if name in ("chapel_altar", "chapel_font"):            # what slips past the floor's holdout beside the piece: off
                a = np.asarray(img).copy()
                on = Image.fromarray(((a[..., 3] > 5) * 255).astype(np.uint8)).copy()
                bits = []
                while np.asarray(on).max() == 255 and len(bits) < 250:
                    y, x = np.argwhere(np.asarray(on) == 255)[0]
                    was = np.asarray(on) == 255
                    ImageDraw.floodfill(on, (int(x), int(y)), 0)
                    bits.append(was & (np.asarray(on) == 0))
                most = max(int(b.sum()) for b in bits)
                for b in bits:                                     # (the altar's crystals stand clear of it: all that is big enough to be one stays)
                    if b.sum() < (most if name == "chapel_font" else 45):
                        a[b] = 0
                print(name, "in bits of", sorted(int(b.sum()) for b in bits)[-9:], flush=True)
                img = Image.fromarray(a)
            box = img.getchannel("A").point(lambda a: 255 if a > 5 else 0).getbbox()
            m = SWAY + 2 if name in SITTERS else 1
            box = (max(0, box[0] - m), max(0, box[1] - m), min(img.width, box[2] + m), min(img.height, box[3] + m))
            img.crop(box).save(os.path.join(work, name + ".png"))
            _, at, fw, fd, _ = PIECES[name]
            cx, cy = at[0] + (fw - 1) / 2 - SCENES[scene]["at"][0], at[1] + (fd - 1) / 2 - SCENES[scene]["at"][1]
            ax, ay = (gx + (cx - cy) * 48) * K - box[0], (gy + (cx + cy) * 32) * K - box[1]
            json.dump([round(ax, 2), round(ay, 2), K], open(os.path.join(work, name + ".json"), "w"))
            if name in GLASS:                                      # where its candles burn, in its picture's pixels (world.gd's lamps)
                X, Y, Z = GLASS[name]
                json.dump([round((gx + (X + Y) / T * 48) * K - box[0], 1), round((gy + (X - Y) / T * 32 - Z * 48.1) * K - box[1], 1)], open(os.path.join(work, name + "__glass.json"), "w"))
            print(name, img.crop(box).size, flush=True)


def shadow(k, tmp, work, scene):
    """The scene's own shadow on the sand and the sea round it (what falls inside is in the floor's picture)."""
    import numpy as np
    from PIL import Image
    for o in list(k.sc.objects):
        o.is_holdout = False
        if o.type == "LIGHT" and o.name.startswith("bay"):
            k.bpy.data.objects.remove(o)
            continue
        if o.type == "MESH" and (o.get("layer") in LAID or o.get("bounce") or o.get("lid") or o.name.startswith(("edge", "swell"))):
            o.hide_render = True
        elif o.type == "MESH":
            o.visible_camera = True
    k.sc.render.resolution_percentage = round(100 * SHADOW / K * 2)
    img, sh = k.P.render_passes(k.sc, tmp, 16, ao_floor=0.1, soft=0.3)
    w, h, gx, gy = SCENES[scene]["canvas"]
    if scene == "chapel":                                          # the floor's picture holds its own shade
        n = sh.shape
        sx = w / n[1]
        yy, xx = np.mgrid[0:n[0], 0:n[1]]
        u, v = (xx * sx - gx) / 48, (yy * sx - gy) / 32
        X, Y = (u + v) / 2 * T, -(v - u) / 2 * T
        sh = np.where((X > -3.0) & (X < 3.2) & (Y > -4.9) & (Y < Y_GO - 0.1), 0, sh)
    im = Image.fromarray((np.clip(sh, 0, 1) * 255).astype("uint8")).resize((round(w * SHADOW), round(h * SHADOW)), Image.BOX)
    im.save(os.path.join(work, scene + "__shadow.png"))
    print("shadow", im.size, flush=True)


def file_work(work):
    """Files a work folder's pictures: the laid ones as rock_<piece>.png, the rest on rocksheet_chapel.png, one shadow a scene, their anchors and footprints; prints the map's table."""
    import numpy as np
    import render_props3d as P3
    from PIL import Image, ImageFilter
    anchors, out, up = P3.load_data(), os.path.normpath(OUT), []

    def cuts_of(name, width):
        """Where world.gd's add_building cuts a piece's picture into columns: it hangs on the footprint and the anchor only, not on where the piece stands."""
        (_, at, fw, fd, _), (ax, _, k) = PIECES[name], anchors["saltmere/rock_" + name]
        step = round(48 * k)
        left = math.floor(((at[0] + (fw - 1) / 2) - (at[1] + (fd - 1) / 2)) * 48 * k - ax + 0.5)
        return [0] + list(range(-left % step or step, width, step)) + [width]

    def from_sheet(name):
        """T207: a piece not rendered this time, put together again from its columns on the sheet as it is."""
        cell = anchors.get("saltmere/rockcell_rock_" + name)
        if cell is None:
            return None
        im = Image.new("RGBA", (cell[1], cell[2]), (0, 0, 0, 0))
        cuts = cuts_of(name, cell[1])
        for (x, y, top, h), x0, x1 in zip(cell[3], cuts, cuts[1:]):
            if h:
                im.paste(old.crop((x, y, x + x1 - x0, y + h)), (x0, top))
        return im
    old = Image.open(os.path.join(out, "rocksheet_chapel.png")).convert("RGBA")
    for name, (scene, at, fw, fd, mask) in PIECES.items():
        src = os.path.join(work, name + ".png")
        if not os.path.exists(src):
            im = None if name in LAID else from_sheet(name)
            if im is not None:
                up.append((name, im))
            continue
        if name in LAID:
            im = Image.open(src).convert("RGBA")
            if name == "laid_chapel":                                    # the floor under the walls and the altar is black, and no one sees it: cut away, all but a margin
                a = np.asarray(im).copy()
                dark = Image.fromarray((((a[..., :3].max(2) < 10) & (a[..., 3] > 200)) * 255).astype(np.uint8))
                a[np.asarray(dark.filter(ImageFilter.MinFilter(13)).filter(ImageFilter.MaxFilter(13)).filter(ImageFilter.MinFilter(15))) > 0] = 0
                im = Image.fromarray(a)
            im.save(os.path.join(out, "rock_%s.png" % name), optimize=True)
        else:
            up.append((name, Image.open(src).convert("RGBA")))
        anchors["saltmere/rock_" + name] = json.load(open(src[:-4] + ".json"))
        anchors["saltmere/rockfoot_" + name] = [fw, fd, mask, 0, 0]
        assert len(mask) == fw * fd, name
        glass = os.path.join(work, name + "__glass.json")
        if os.path.exists(glass):
            anchors["saltmere/rocklantern_" + name] = json.load(open(glass))
    # The standing pieces on one sheet (a picture each broke the game's batches), each cut into the columns world.gd's add_building
    # draws it in and every column cut to what is painted in it: whole, 77% of the sheet was air, 15 MB of it in the browser build.
    # T207: the sitters' columns lie under all the others, with more of their neighbours round each (SWAY): the shader reads that far aside.
    strips, sat = [], []
    for name, im in up:
        GUT = SWAY if name in SITTERS else 2
        cuts = cuts_of(name, im.width)
        alpha, cols = im.getchannel("A"), [[0, 0, 0, 0] for _ in cuts[1:]]
        anchors["saltmere/rockcell_rock_" + name] = ["rocksheet_chapel", im.width, im.height, cols]
        for i, (x0, x1) in enumerate(zip(cuts, cuts[1:])):
            box = alpha.crop((x0, 0, x1, im.height)).getbbox()
            if box:                                                      # (with two pixels of its neighbours round it, for the filter)
                (sat if name in SITTERS else strips).append((im.crop((x0 - GUT, box[1] - GUT, x1 + GUT, box[3] + GUT)), cols[i], box[1]))
    foot = 0
    for some, wide, bins, GUT in ((strips, 76, 26, 2), (sat, 84, 23, SWAY)):
        some.sort(key=lambda q: -q[0].height)
        tall = [foot] * bins
        for im, col, top in some:
            b = tall.index(min(tall))
            col[:] = [b * wide + GUT, tall[b] + GUT, top, im.height - 2 * GUT]
            tall[b] += (im.height + 3) // 4 * 4
        foot = max(tall)
    sheet_ = Image.new("RGBA", (76 * 26, foot), (0, 0, 0, 0))
    for some, GUT in ((strips, 2), (sat, SWAY)):
        for im, col, _ in some:
            sheet_.paste(im, (col[0] - GUT, col[1] - GUT))
    if sat:                                                              # where each row's rail lies on the screen (pew_ghosts.gd)
        anchors["saltmere/pewrails_chapel"] = [round(sum(r) / len(r), 1) for r in rails()]
    sheet_.save(os.path.join(out, "rocksheet_chapel.png"), optimize=True)
    print("sheet", sheet_.size)
    for scene, carrier in (("chapel", "chapel_shell"), ("yard", "grave_a"), ("wall", "stone_wall_n")):
        src = os.path.join(work, scene + "__shadow.png")
        if not os.path.exists(src):
            continue
        a = Image.open(src).convert("L")
        box = a.getbbox()
        sh = Image.new("RGBA", a.crop(box).size, (0, 0, 0, 0))
        sh.putalpha(a.crop(box))
        sh.save(os.path.join(out, "rockshadow_%s.png" % carrier), optimize=True)
        w, h, gx, gy = SCENES[scene]["canvas"]
        _, at, fw, fd, _ = PIECES[carrier]
        cx, cy = at[0] + (fw - 1) / 2 - SCENES[scene]["at"][0], at[1] + (fd - 1) / 2 - SCENES[scene]["at"][1]
        anchors["saltmere/rockshadow_" + carrier] = [round((gx + (cx - cy) * 48) * SHADOW - box[0], 1), round((gy + (cx + cy) * 32) * SHADOW - box[1], 1), SHADOW]
    P3.save_data(anchors)


def main():
    a = sys.argv[1:]
    if a[0] == "--file":
        return file_work(a[1])
    work = a[a.index("--work") + 1]
    a = a[:a.index("--work")]
    scene = a[0]
    render(scene, a[1:] or [p for p in PIECES if PIECES[p][0] == scene and p not in SITTERS] + ["shadow"], work)


if __name__ == "__main__":
    main()
