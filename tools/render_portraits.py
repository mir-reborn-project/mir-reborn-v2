#!/usr/bin/env python3
"""The equipment window's pictures (ui/hero/): the hero at eye level, as large as a phone shows him there, and the
carved niche he stands in. Owner request, 2027-01-01: "a AAA equipment window ... an image of the hero".

    pip install bpy pillow
    python3 tools/render_portraits.py                     every picture (~12 min on 4 cores)
    python3 tools/render_portraits.py body_sellsword_m    only the names that start so
    DRAFT=1 OUT=/tmp/x python3 tools/render_portraits.py  half size, few samples, elsewhere

  niche.png                     the alcove behind him
  body_<class>_<m|f>_<look>.png him in each armour (hero_look.gd's looks), nothing in his hand
  arm_<m|f>_<look>.png          each weapon alone, cut where the hand covers it, on the same canvas as the body
  helm_<class>_<m|f>_<look>.png each helmet alone on that head (T219, helmets.py); body_sellsword_f_<look>_tucked.png is her
                                without her knots of hair, which stand out past a helmet

The bodies, outfits, dyes and weapons are render_chars.py's own, so the picture and the field never disagree: a new
armour or weapon there is a new picture here by its name. Only the camera and the lights are this file's.
"""
import math
import os
import sys
import tempfile

import bpy
from mathutils import Vector
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import render_chars as R  # noqa: E402

OUT = os.environ.get("OUT") or os.path.join(HERE, "..", "ui", "hero")
DRAFT = "DRAFT" in os.environ
W, H = 480, 720            # every picture's canvas; inventory_ui.gd lays them over each other
SEEN = 2.2                 # metres of height the canvas shows at the hero's feet
FEET = 0.075               # his soles this share of the canvas above its foot
AWAY, EYE = 6.5, 1.45      # the camera: metres in front of him, metres up
CLIP, TURN = "Idle_Loop", 207      # his stance, and which way he faces: 180 is straight at us


def camera(sc):
    sc.render.resolution_x, sc.render.resolution_y = W, H
    sc.render.resolution_percentage = 50 if DRAFT else 150      # drawn larger, brought down by LANCZOS
    sc.cycles.samples = 12 if DRAFT else 32
    for o in [o for o in sc.objects if o.type in ("CAMERA", "LIGHT")]:
        bpy.data.objects.remove(o)
    cam = bpy.data.cameras.new("eye")
    cam.sensor_fit = "VERTICAL"
    cam.angle = 2 * math.atan(SEEN / 2 / AWAY)
    at = Vector((0, 0, SEEN * (0.5 - FEET)))
    co = bpy.data.objects.new("eye", cam)
    co.location = (0, -AWAY, EYE)
    co.rotation_euler = (at - co.location).to_track_quat("-Z", "Y").to_euler()
    sc.collection.objects.link(co)
    sc.camera = co


def lamp(sc, name, at, to, watts, rgb, size):
    li = bpy.data.lights.new(name, "AREA")
    li.energy, li.color, li.size = watts, rgb, size
    o = bpy.data.objects.new(name, li)
    o.location = at
    o.rotation_euler = (Vector(to) - Vector(at)).to_track_quat("-Z", "Y").to_euler()
    sc.collection.objects.link(o)


def lights(sc, k=1.0):
    """A torch's warm light from the upper left, as every sprite's sun; cold light from behind, so dark gear has an edge."""
    sc.world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.36, 0.38, 0.44, 1)
    sc.world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.26 * k
    lamp(sc, "key", (-2.0, -3.0, 2.9), (0, 0, 1.2), 235 * k, (1.0, 0.83, 0.64), 0.9)
    lamp(sc, "fill", (2.6, -3.4, 1.3), (0, 0, 1.0), 48 * k, (0.72, 0.82, 1.0), 2.2)
    lamp(sc, "rim", (1.8, 1.7, 2.5), (0, 0, 1.2), 290 * k, (0.60, 0.76, 1.0), 0.6)
    lamp(sc, "low", (-1.5, -2.2, 0.7), (0, 0, 0.35), 34 * k, (1.0, 0.74, 0.48), 0.8)      # his legs and boots, out of the shade
    lamp(sc, "rim2", (-1.9, 1.7, 1.9), (0, 0, 1.0), 130 * k, (1.0, 0.68, 0.40), 0.5)


def shoot(name):
    with tempfile.TemporaryDirectory() as tmp:
        p = os.path.join(tmp, "f.png")
        bpy.context.scene.render.filepath = p
        bpy.ops.render.render(write_still=True)
        im = Image.open(p).convert("RGBA")
        if not DRAFT:
            im = im.convert("RGBa").resize((W, H), Image.Resampling.LANCZOS).convert("RGBA")
        os.makedirs(OUT, exist_ok=True)
        im.save(os.path.join(OUT, name + ".png"), optimize=True)
        print(name, flush=True)


def wear_close(nt, col):
    """render_chars.wear_nodes for a figure this large: the field's rubbing and stains are drawn for 88 px and read as a
    leopard's spots here. The same dye, rub, stain and mud, finer and quieter, over a photographed hide's grain."""
    def node(kind, **kw):
        n = nt.nodes.new(kind)
        for k, v in kw.items():
            setattr(n, k, v)
        return n

    def math_(op, a, b):
        n = node("ShaderNodeMath", operation=op, use_clamp=True)
        for i, x in enumerate((a, b)):
            if isinstance(x, (int, float)):
                n.inputs[i].default_value = x
            else:
                nt.links.new(x, n.inputs[i])
        return n.outputs[0]

    def mix(fac, a, b, how="MIX"):
        n = node("ShaderNodeMix", data_type="RGBA", blend_type=how)
        for i, x in ((0, fac), (6, a), (7, b)):
            if isinstance(x, (int, float, tuple)):
                n.inputs[i].default_value = x
            else:
                nt.links.new(x, n.inputs[i])
        return n.outputs[2]

    gen = node("ShaderNodeTexCoord").outputs["Generated"]

    def noise(scale, detail):
        n = node("ShaderNodeTexNoise")
        n.inputs["Scale"].default_value, n.inputs["Detail"].default_value = scale, detail
        nt.links.new(gen, n.inputs["Vector"])
        return n.outputs["Fac"]

    mp = node("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (2.4, 2.4, 2.4)
    nt.links.new(gen, mp.inputs["Vector"])
    hide = node("ShaderNodeTexImage", image=R.photo_image("brown_leather"), projection="BOX", projection_blend=0.35)
    nt.links.new(mp.outputs["Vector"], hide.inputs["Vector"])
    grain = node("ShaderNodeRGBToBW")
    nt.links.new(hide.outputs["Color"], grain.inputs["Color"])
    lift = node("ShaderNodeMapRange")           # its light and dark as a multiplier round 1
    lift.inputs["From Min"].default_value, lift.inputs["From Max"].default_value = 0.02, 0.20
    lift.inputs["To Min"].default_value, lift.inputs["To Max"].default_value = 0.45, 1.25
    nt.links.new(grain.outputs["Val"], lift.inputs["Value"])
    col = mix(0.8, col, lift.outputs["Result"], "MULTIPLY")
    broad, fine = noise(4.0, 5.0), noise(150.0, 6.0)
    col = mix(math_("MULTIPLY", math_("SUBTRACT", fine, 0.55), 0.6), col, (0.34, 0.29, 0.22, 1.0))
    col = mix(math_("MULTIPLY", math_("SUBTRACT", broad, 0.52), 2.6), col, (0.018, 0.014, 0.011, 1.0))
    crease = node("ShaderNodeMapRange")         # cloth and hide are never one tone: soft lights and darks a hand across
    crease.inputs["From Min"].default_value, crease.inputs["From Max"].default_value = 0.35, 0.65
    crease.inputs["To Min"].default_value, crease.inputs["To Max"].default_value = 0.62, 1.18
    nt.links.new(noise(9.0, 3.0), crease.inputs["Value"])
    col = mix(1.0, col, crease.outputs["Result"], "MULTIPLY")
    mud = node("ShaderNodeAttribute", attribute_type="GEOMETRY", attribute_name="grime")
    col = mix(math_("MULTIPLY", math_("ADD", math_("MULTIPLY", mud.outputs["Fac"], 0.8), math_("SUBTRACT", broad, 0.62)), 0.85), col, (0.036, 0.025, 0.017, 1.0))
    return col, grain.outputs["Val"]


def dim_by(nt, rgb):
    to = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED").inputs["Base Color"]
    if to.links:
        mx = nt.nodes.new("ShaderNodeMix")
        mx.data_type, mx.blend_type, mx.inputs[0].default_value, mx.inputs[7].default_value = "RGBA", "MULTIPLY", 1.0, rgb
        nt.links.new(to.links[0].from_socket, mx.inputs[6])
        nt.links.new(mx.outputs[2], to)


def weather(nt):
    """Skin that has been outdoors: darker, blotched, dirt in patches; the pack's is clean and even."""
    to = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED").inputs["Base Color"]
    if not to.links:
        return
    at, last = nt.nodes.new("ShaderNodeTexCoord"), to.links[0].from_socket
    for scale, lo, hi, rgb, most in ((26.0, 0.40, 0.72, (0.42, 0.17, 0.10, 1.0), 0.34), (9.0, 0.44, 0.70, (0.10, 0.065, 0.042, 1.0), 0.58)):
        n, k, mx = nt.nodes.new("ShaderNodeTexNoise"), nt.nodes.new("ShaderNodeMapRange"), nt.nodes.new("ShaderNodeMix")
        n.inputs["Scale"].default_value, n.inputs["Detail"].default_value = scale, 6.0
        nt.links.new(at.outputs["Object"], n.inputs["Vector"])
        k.inputs["From Min"].default_value, k.inputs["From Max"].default_value = lo, hi
        k.inputs["To Min"].default_value, k.inputs["To Max"].default_value = 0.14, most
        nt.links.new(n.outputs["Fac"], k.inputs["Value"])
        mx.data_type, mx.inputs[7].default_value = "RGBA", rgb
        nt.links.new(k.outputs["Result"], mx.inputs[0])
        nt.links.new(last, mx.inputs[6])
        last = mx.outputs[2]
    nt.links.new(last, to)
    dim_by(nt, (0.74, 0.62, 0.55, 1.0))


def relief(man):
    """The outfit's own seams and buckles (its normal map) under the grain, and leather that shines a little."""
    boots = {sl.material for o in man if "Feet" in o.name for sl in o.material_slots}
    sleeves = {sl.material for o in man if "Arms" in o.name for sl in o.material_slots}
    for m in {sl.material for o in man for sl in o.material_slots if sl.material}:
        nt = m.node_tree
        if m in sleeves:        # the field's sleeves are dark with wear: dyed as bright as the chest they read as bare arms
            to = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED").inputs["Base Color"]
            if to.links:
                dim = nt.nodes.new("ShaderNodeMix")
                dim.data_type, dim.inputs[0].default_value, dim.inputs[7].default_value = "RGBA", 0.66, (0.03, 0.023, 0.018, 1.0)
                nt.links.new(to.links[0].from_socket, dim.inputs[6])
                nt.links.new(dim.outputs[2], to)
        if "Superhero" in m.name or "Regular" in m.name:
            weather(nt)
        if m in boots:
            dim_by(nt, (0.42, 0.32, 0.24, 1.0))
        bump = next((n for n in nt.nodes if n.type == "BUMP"), None)
        seams = next((n for n in nt.nodes if n.type == "NORMAL_MAP"), None)
        if bump:
            bump.inputs["Strength"].default_value, bump.inputs["Distance"].default_value = 0.35, 0.006
            if seams:
                nt.links.new(seams.outputs["Normal"], bump.inputs["Normal"])
            next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED").inputs["Roughness"].default_value = 0.6


def true_maps():
    """The pack's Legacy parts name maps that lie elsewhere in it: a missing one reads as metal, which the field's small
    figures were passed with (render_chars.py, T184) and a large one shows as wet black plastic."""
    found = {f: os.path.join(d, f) for d, _, fs in os.walk(R.Q_TEX) if "Unreal" not in d for f in fs}
    for im in bpy.data.images:
        f = os.path.basename(im.filepath.replace("\\", "/"))
        if f in found and not os.path.exists(bpy.path.abspath(im.filepath)):
            im.filepath = found[f]
            im.reload()


def close_hand(rig, s="r", bend=(62, 82, 48), thumb_bend=(24, 30)):
    """A hand closed (the clips leave the fingers open): each joint turned about the way a blade would point. The right is
    round its hilt, the left only easy."""
    hand = rig.pose.bones["hand_" + s]
    m = (rig.matrix_world @ hand.matrix).to_3x3()
    along, blade = m.col[1].normalized(), m.col[2].normalized()
    thumb = rig.matrix_world @ rig.pose.bones["thumb_02_" + s].head - rig.matrix_world @ hand.head
    palm = blade.cross(along)
    if palm.dot(thumb) < 0:
        palm = -palm
    way = 1 if blade.cross(along).dot(palm) > 0 else -1
    for f in ("index", "middle", "ring", "pinky"):
        for k, deg in zip((1, 2, 3), bend):
            R.turn_bone(rig, "%s_0%d_%s" % (f, k, s), blade, way * math.radians(deg))
    for k, deg in zip((2, 3), thumb_bend):
        R.turn_bone(rig, "thumb_0%d_%s" % (k, s), blade, way * math.radians(deg))


def hero(name, spec):
    R.wear_nodes = wear_close
    spec = dict(spec, ue=dict(spec["ue"], fit=True))
    rig, man, src = R.setup_ue(spec)
    for o in [o for o in bpy.data.objects if o.type == "MESH" and not o.hide_render and o not in man]:
        if o.name.startswith("Eyebrows"):       # the base body's own brows, undyed, lie over the dyed pair
            bpy.data.objects.remove(o)
        else:
            man.append(o)                       # its eyes: cut out of a weapon's picture like the rest of him
    if spec.get("helm") or spec.get("tucked"):      # the hair only after the body was brought to its height with it, as the other pictures
        for o in [o for o in man if o.name.startswith("Hair")]:
            man.remove(o)
            bpy.data.objects.remove(o)
    true_maps()
    relief(man)
    if spec.get("holdout"):
        for o in man:
            o.is_holdout = True
    if spec.get("weapon"):
        R.gear_weapon(rig, spec["weapon"])
    if spec.get("helm"):
        import helmets
        helmets.FINE = True
        R.gear_helm(rig, *spec["helm"])
    sc = bpy.context.scene
    camera(sc)
    lights(sc)
    if not spec.get("holdout"):                 # his shadow on the niche's step, in his own picture
        bpy.ops.mesh.primitive_plane_add(size=6)
        ground = bpy.context.object
        ground.is_shadow_catcher = True
        ground.visible_diffuse = ground.visible_glossy = False      # white and unseen, it lit his boots from below
    off = R.facing_offset(rig, "ball_l")
    for clip, turn in [v.split(":") for v in os.environ["TRY"].split(",")] if "TRY" in os.environ else [(CLIP, TURN)]:
        act = R.set_action(src, clip)
        sc.frame_set(int(act.frame_range[0]))
        rig.rotation_euler = (0, 0, off - math.radians(float(turn)))
        R.pin_root(src)
        R.retarget(src, rig)
        close_hand(rig)
        close_hand(rig, "l", (20, 28, 18), (6, 8))
        shoot(name + ("_%s_%s" % (clip, turn) if "TRY" in os.environ else ""))


def niche():
    """The alcove: an arched recess in a wall of old masonry, a worn step to stand on, a torch's light from each side."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = R.setup_render(H, H // 2)
    sc.render.film_transparent = False
    camera(sc)
    wall = R.photo_mat("wall", "castle_wall_slates", 0.42, (0.5, 0.55, 0.62), 0.9, 0.0, 0.7)
    dress = R.photo_mat("dressed", "rock_wall_08", 0.5, (0.5, 0.45, 0.72), 0.85, 0.0, 0.5)
    floor = R.photo_mat("floor", "monastery_stone_floor", 0.5, (0.5, 0.5, 0.6), 0.75, 0.0, 0.6)

    def box(name, at, size, m, bevel=0.02):
        bpy.ops.mesh.primitive_cube_add(size=1, location=at)
        o = bpy.context.object
        o.name, o.scale = name, size
        bpy.ops.object.transform_apply(location=True, rotation=False, scale=True)      # each stone its own part of the photo
        b = o.modifiers.new("b", "BEVEL")
        b.width, b.segments = bevel, 3
        o.data.materials.append(m)
        return o

    half, spring, deep = 0.60, 1.52, 0.75       # the recess: half its width, where its arch begins, how far back it goes
    front = 0.34
    face = box("face", (0, front + 0.6, 1.5), (4, 1.2, 4), wall, 0.0)
    cut = [box("c", (0, front, spring / 2 - 0.5), (half * 2, deep * 2, spring + 1), wall, 0.0)]
    bpy.ops.mesh.primitive_cylinder_add(vertices=96, radius=half, depth=deep * 2, location=(0, front, spring), rotation=(math.pi / 2, 0, 0))
    cut.append(bpy.context.object)
    for c in cut:
        m = face.modifiers.new("cut", "BOOLEAN")
        m.operation, m.object, m.solver = "DIFFERENCE", c, "EXACT"
        c.hide_render = True
    for side in (-1, 1):                        # the dressed stones round it: jambs, then the arch's wedges
        z = 0.0
        for k, tall in enumerate((0.44, 0.27, 0.36, 0.45) if side < 0 else (0.31, 0.42, 0.29, 0.50)):       # quoins, no two alike
            wide = (0.13, 0.17, 0.12, 0.155)[(k + (side > 0)) % 4]
            box("jamb", (side * (half + wide / 2), front - 0.03 - 0.012 * (k % 2), z + tall / 2), (wide, 0.2, tall - 0.012), dress, 0.02)
            z += tall
    for k in range(11):
        a = math.pi * (k + 0.5) / 11
        big = 1.25 if k == 5 else 1.0
        o = box("wedge", (0, 0, k * 0.4), (0.13 * big, 0.2 * big, 0.172), dress, 0.018)
        o.rotation_euler = (0, -a, 0)
        o.location = (math.cos(a) * (half + 0.065 * big), front - 0.03 * big, spring + math.sin(a) * (half + 0.065 * big))
        o.location -= o.rotation_euler.to_matrix() @ Vector((0, 0, k * 0.4))
    box("step", (0, -0.15, -0.06), (1.5, 1.75, 0.12), floor, 0.03)
    box("ground", (0, -1.5, -0.2), (6, 6, 0.1), floor, 0.0)
    w = sc.world.node_tree.nodes["Background"].inputs
    w["Color"].default_value, w["Strength"].default_value = (0.30, 0.36, 0.48, 1), 0.10
    lamp(sc, "left", (-1.5, -1.7, 2.3), (0, 0.6, 1.0), 62, (1.0, 0.66, 0.36), 0.35)
    lamp(sc, "right", (1.5, -1.7, 2.3), (0, 0.6, 1.0), 30, (1.0, 0.66, 0.36), 0.35)
    lamp(sc, "back", (0, 0.55, 1.95), (0, 1.0, 0.9), 9, (1.0, 0.74, 0.48), 0.4)
    shoot("niche")


def names():
    out = {}
    for c in R.HERO_CLASSES:
        for g in "mf":
            for look in R.HERO_ARMOUR:
                out["body_%s_%s_%s" % (c, g, look)] = R.CHARS["hero_%s_%s_%s" % (c, g, look)]
                if (c, g) == ("sellsword", "f"):
                    out["body_%s_%s_%s_tucked" % (c, g, look)] = dict(R.CHARS["hero_%s_%s_%s" % (c, g, look)], tucked=True)
            for look in R.HELM_LOOKS:
                out["helm_%s_%s_%s" % (c, g, look)] = dict(R.CHARS["hero_%s_%s_bare" % (c, g)], holdout=True,
                                                           helm=(look, g + ("h" if R.HERO_CLASSES[c].get("hood") else "")))
    if "TRY" in os.environ:     # a look at stances ("clip:turn,..."): him with a sword in his hand, in one picture
        out["try"] = dict(R.CHARS["hero_sellsword_m_leather"], weapon="sabre")
        out["tryf"] = dict(R.CHARS["hero_ashcaller_f_ember"], weapon="charred_rod")
    for n in R.CHARS:
        if n.startswith("hero_w_"):
            out["arm_" + n[len("hero_w_"):]] = R.CHARS[n]
    return out


if __name__ == "__main__":
    R.fetch_ual()
    R.fetch_quaternius()
    want = sys.argv[1:]
    if not want or "niche" in want:
        niche()
    for n, spec in names().items():
        if not want or any(n.startswith(w) for w in want):
            hero(n, spec)
