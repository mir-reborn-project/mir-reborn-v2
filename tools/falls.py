"""T192: the rivers' falls and rapids, pieces of the rock kit (render_rocks.py imports this; nothing here runs by itself).

  tall_fall_x5   5.32 m, water three tiles wide, a tile of the cliff each side     look 0 drops clear, 1 breaks on a ledge
  tall_fall_x3   5.32 m, a beck's: one tile of water in a slot worn into the rock   look 0 one drop, 1 on two ledges
  rapids_x5      2.66 m, water three tiles wide down three or four steps between boulders (two looks)
  rapids_end_x5  the same, its right bank running out into the ground (the Salt under the pass: no face stands there)
  stream_a, _b   a stone or two standing in a stream's water, one tile

A piece's z 0 is its neighbours' foot, so they join as any two runs do; the pool lies CUT below it and the water at the lip CUT
below the bench (tools/scarps.py sets the river so). The rock is build_cliff's own, lower and set back where the water runs, with
`ledges` standing out of it. The water is not drawn: `run_down` lets each column of it go over the rock as built (rays straight
down at the stones), so it leaps, lands on whatever stands out, breaks white there and goes on.

Beside a piece's picture goes rockflow_<id>_<n>.png, a quarter its size: red how much water, green when it gets there (seconds from
the piece's top / FLOW_T), blue where across it (metres / FLOW_U). falls.gdshader slides its streaks along the green, so one rate
is slow on a tread and fast down a drop. Anything with such a picture can move the same way (T180: the weir, the launder, the wheel)."""
import math

import numpy as np

CUT = {"fall_x5": 0.35, "fall_x3": 0.35, "rapids_x5": 0.45}      # m: the pool under the piece's foot, the stream under its lip
FLOW_T, FLOW_U = 8.0, 8.0
SINK = 0.14                                                      # m: the rock goes on this far under the water
# water: the columns it runs down (tiles along the face). looks: each a list of ledges (its height over the foot, how far the rock
# below it stands out, m), the speed at the lip (m/s), how far back the slot is worn (m) and `poke`, wet stones standing out through
# the sheet (tiles along, m up, m tall)
FALLS = {
    "fall_x5": dict(n=5, water=(1.0, 4.0), looks=[
        dict(ledges=[(0.7, 0.3)], v=1.0, slot=0.3, poke=[(1.45, 4.35, 0.8), (3.5, 3.5, 0.95), (2.35, 1.9, 0.9), (2.75, 4.9, 0.55), (3.75, 1.2, 0.8)]),
        dict(ledges=[(2.75, 1.25), (0.5, 0.25)], v=0.8, slot=0.15, poke=[(1.7, 4.85, 0.6), (3.3, 2.95, 0.8), (1.35, 1.0, 0.8)])]),
    "fall_x3": dict(n=3, water=(1.0, 2.0), looks=[dict(ledges=[(0.9, 0.3)], v=0.7, slot=0.6), dict(ledges=[(3.5, 0.35), (1.55, 0.5)], v=0.6, slot=0.6)]),
    "rapids_x5": dict(n=5, water=(1.0, 4.0), looks=[dict(ledges=[(1.75, 0.7), (1.25, 0.85), (0.7, 0.75), (0.2, 0.8)], v=1.1, slot=0.0),
                                                    dict(ledges=[(1.85, 0.5), (1.4, 0.8), (0.85, 0.95), (0.3, 0.75)], v=1.1, slot=0.0)]),
}
FALLS["rapids_end_x5"] = dict(FALLS["rapids_x5"], looks=[dict(ledges=[(1.8, 0.6), (1.3, 0.75), (0.8, 0.8), (0.25, 0.8)], v=1.1, slot=0.0)], free=True)
CUT["rapids_end_x5"] = CUT["rapids_x5"]
# loose stones in a river: variants, tiles across, how many, the tallest and the least (m over the water), tiles along it
STREAM = {"stream_a": dict(n=3, w=1, many=(2, 4), size=(0.5, 0.2), long=0.5), "stream_b": dict(n=3, w=1, many=(2, 5), size=(0.32, 0.14), long=0.6),
          "riffle_x3": dict(n=3, w=3, many=(13, 17), size=(0.62, 0.13), long=1.9),
          # and on the banks beside them (owner: "if there are rocks in the river there should also be some rocks in the surrounding area")
          "bank_a": dict(n=3, w=1, many=(3, 6), size=(0.68, 0.14), long=0.7, dry=True), "bank_b": dict(n=3, w=1, many=(4, 8), size=(0.27, 0.09), long=1.0, dry=True, flat=True)}


def stream_stones(rng, spec):
    """(height over the water, tiles across, tiles along) of each stone: the biggest first, the small ones lying near them, a
    riffle's in a ragged bar slanting over the river, never a row."""
    many, (big, small), w = int(rng.integers(spec["many"][0], spec["many"][1] + 1)), spec["size"], spec["w"]
    out, slant = [], rng.choice([-1, 1]) * rng.uniform(0.35, 0.8)
    for q in range(many):
        hgt = small + (big - small) * (1 - q / many) ** 1.6 * rng.uniform(0.8, 1.1)
        for _ in range(60):
            x = rng.uniform(-0.42, w - 0.58) if w > 1 else rng.uniform(-0.36, 0.36)
            y = rng.uniform(-0.2, spec["long"] - 0.2)
            if w > 1:
                y = np.clip(spec["long"] / 2 - 0.2 + slant * (x - 1) * 0.6 + rng.normal(0, 0.38), -0.3, spec["long"])
            if all(math.hypot(x - a, y - b) > (0.62 if w > 1 else 0.45) * (hgt + c) + 0.03 for c, a, b in out):
                out.append((hgt, x, float(y)))
                break
    return out


def wake(parts, world, tile_m, x, y, r, rng):
    """White round a stone's waterline (r: its half-width, m), piled up-stream, drawn out in a tail down-stream (+y)."""
    na, rr = 48, np.linspace(0.45, 1.5, 11)
    a = np.linspace(0, 2 * math.pi, na, endpoint=False)
    lx, ly = np.cos(a)[:, None] * rr[None] * r * 1.05, np.sin(a)[:, None] * rr[None] * r
    down = np.clip(np.sin(a), 0, 1)[:, None]
    ly = ly * (1 + rng.uniform(1.4, 2.6) * down)
    lx = lx * (1 - 0.35 * down * (rr[None] - 0.45))
    V = world(x + lx / parts.unit, y + ly / parts.unit, 0.012 + 0 * lx, tile_m).reshape(-1, 3)
    nr = len(rr)
    F = [[i * nr + j, (i + 1) % na * nr + j, (i + 1) % na * nr + j + 1, i * nr + j + 1] for i in range(na) for j in range(nr - 1)]
    al = (np.clip(1.35 - rr[None], 0, 1) * (1 - 0.25 * down)).reshape(-1, 1)
    parts.add("foam", V, F, "foam", V[:, :2] / (2 * parts.unit), np.concatenate([np.ones((len(V), 3)) * 0.85, al], 1))


def smooth(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


def env(ts, spec, grow=0.0, soft=0.3):
    """1 over the water's columns, 0 on the shoulders (ts: tiles along the face)."""
    a, b = spec["water"]
    return smooth((np.asarray(ts, float) - (a - grow)) / soft + 0.5) * smooth(((b + grow) - np.asarray(ts, float)) / soft + 0.5)


def slope_of(spec, look, seed, rapids):
    """slope(t, z): m the rock stands out of the plain face at t tiles along it, z m up (build_cliff's and rock_layout's)."""
    L = spec["looks"][look]
    rg = np.random.default_rng(seed + 401)
    ph = rg.uniform(0, 6.3, (len(L["ledges"]), 6))

    def slope(t, z):
        t, z = np.asarray(t, float), np.asarray(z, float)
        out = -L["slot"] * env(t, spec, 0.0, 0.5) * smooth(z / 1.2)
        for i, (zl, o) in enumerate(L["ledges"]):            # (no ledge level, nor as deep all along)
            p = ph[i]
            zz = zl + (0.16 if rapids else 0.26) * (np.sin(t * 2.1 + p[0]) + 0.6 * np.sin(t * 4.7 + p[1]))
            oo = o * np.clip(0.95 + 0.4 * np.sin(t * 1.7 + p[2]) + 0.25 * np.sin(t * 5.1 + p[3]), 0.35, 1.6)
            out = out + oo * env(t, spec, 0.25 if rapids else -0.05, 0.9 if rapids else 0.6) * smooth((zz - z) / 0.12 + 0.5)
        return out
    return slope


def foot_stones(parts, rng, spec, dims, P, N, ts, T, slope, stood, cut, rapids, H):
    """Boulders half in the pool below the shoulders and before the fall; in rapids standing on every step between the water."""
    names = [q for q in sorted(dims) if "boulder" in q] or sorted(dims)     # (the round scan: slabs lay on the water as if dropped)

    def put(t, out, hgt, z, sunk):
        nm = names[int(rng.integers(len(names)))]
        k, r, dep, tilt, up = stood(dims, nm, hgt, rng, 0.6)
        i = min(len(ts) - 1, int(np.searchsorted(ts, t)))
        parts.rocks.append((nm, P[i] + N[i] * out / parts.unit, z + up * (0.5 - sunk), k, rng.uniform(0, 2 * math.pi), [], tilt, 1.0))
    a, b = spec["water"]
    reach = float(slope((a + b) / 2, 0.0))
    for t0, t1 in ((0.25, a - 0.05), (b + 0.05, T - 0.35)):
        for _ in range(3):
            put(rng.uniform(t0, t1), rng.uniform(0.15, 0.75) + (0.35 * reach if rapids else 0.0), rng.uniform(0.55, 1.15), -cut, rng.uniform(0.2, 0.4))
    for q in range(int(round((b - a) * (1.0 if rapids else 1.2)))):       # before the water, a few, never in a row
        put(rng.uniform(a - 0.1, b + 0.1), reach + rng.uniform(0.35, 1.25), rng.uniform(0.35, 0.75), -cut, rng.uniform(0.35, 0.5))
    for t, z, hgt in spec["looks"][parts.look].get("poke", []):
        put(t, float(slope(t, z)) + 0.12, hgt, z, 0.5)
    if rapids:
        zs = [H - cut] + [z for z, _ in spec["looks"][parts.look]["ledges"]]
        for q, z in enumerate(zs):                                          # a knot of two or three to a step, by turns left and right
            at, t = float(slope((a + b) / 2, z + 0.25)), a + (b - a) * ((0.24, 0.72)[(q + parts.look) % 2] + rng.uniform(-0.1, 0.1))
            for k in range(3 if q else 2):
                put(t + (0.0, 0.42, -0.38)[k] + rng.uniform(-0.06, 0.06), at + (0.12, 0.28, 0.0)[k], (0.95, 0.65, 0.55)[k] * rng.uniform(0.9, 1.15), z, rng.uniform(0.3, 0.42))
        for t0, t1 in ((a - 0.55, a - 0.1), (b + 0.1, b + 0.55)):          # its banks
            for z in zs:
                put(rng.uniform(t0, t1), float(slope((t0 + t1) / 2, z + 0.1)) + rng.uniform(0, 0.4), rng.uniform(0.6, 1.1), z, rng.uniform(0.25, 0.4))


def run_down(parts, spec, H, cut, rng, world, tile_m, rapids):
    """The water, column by column: dict of arrays (columns, rows): s (tiles along), out (m from the base line), z, t (s), white, cover."""
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    Vs, Fs, k = [], [], 0
    for V, F, c in [(V, F, c) for _, V, F, _, _, _, _, c in parts.list] + parts.extra:
        if c in ("body", "rock"):
            Vs += V.tolist()
            Fs += [[i + k for i in f] for f in F]
            k += len(V)
    tree = BVHTree.FromPolygons(Vs, Fs)
    U = parts.unit
    L = spec["looks"][parts.look]
    a, b = spec["water"]
    S = np.arange(a - 0.22, b + 0.221, 0.035)
    O = np.arange(-1.5, 5.0 if rapids else 3.8, 0.03)
    floor = np.full((len(S), len(O)), -cut)
    for i, s in enumerate(S):
        for j, o in enumerate(O):
            p = world(np.array(s - 0.5), np.array(0.5 + o / U), np.array(H + 2.0), tile_m)
            loc, *_ = tree.ray_cast(Vector(p.tolist()), Vector((0, 0, -1)), H + 4.0)
            if loc is not None:
                floor[i, j] = max(-cut, loc.z + 0.035)
    top = H - cut
    lip = np.array([O[min(len(O) - 1, np.argmax((O > -1.1) & (f < top - 0.25) & (O > O[np.argmax(f > top - 0.4)] if (f > top - 0.4).any() else True)))] for f in floor])
    ker = np.exp(-0.5 * (np.arange(-4, 5) / 1.6) ** 2)
    ker /= ker.sum()

    def across(A, times=1):
        for _ in range(times):
            Q = np.pad(A, ((4, 4), (0, 0)), mode="edge")
            A = sum(ker[q] * Q[q:q + len(A)] for q in range(9))
        return A
    lip = across(lip[:, None])[:, 0]
    n = len(S)
    x, z, vz = np.full(n, -1.4), np.full(n, top), np.zeros(n)
    v, white, tm = L["v"] * (1 + 0.12 * np.sin(S * 3.1 + rng.uniform(0, 6))), np.full(n, 0.08), np.zeros(n)
    rows, dt, v0 = [(x.copy(), z.copy(), tm.copy(), white.copy())], 0.0125, L["v"]
    done = np.zeros(n, bool)
    for _ in range(900):
        x1 = x + v * dt
        fz = np.array([np.interp(x1[i], O, floor[i]) for i in range(n)])
        fz = np.where(x1 < lip, top, np.minimum(fz, z))                  # (never uphill: through a stone, which hides it)
        z1 = z - vz * dt
        vz = vz + 9.8 * dt
        hit = z1 <= fz
        blow = np.where(hit, vz, 0.0)
        white = np.clip(np.where(hit, white * (1 - (2.6 if rapids else 0.7) * dt) + np.minimum(blow * 0.16, 0.5) * (blow > 0.6), white + dt * (0.75 if not rapids else 1.5)), 0, 1)
        v = np.where(hit, np.clip(np.where(blow > 1.5, 0.45 * v + 0.12 * blow, v + (v0 - v) * 0.05), 0.35, 1.7), v)
        vz = np.where(hit, 0.0, vz)
        z1 = np.where(hit, fz, z1)
        x, z, tm = np.where(done, x, x1), np.where(done, z, z1), np.where(done, tm, tm + dt)
        rows.append((x.copy(), z.copy(), tm.copy(), white.copy()))
        done |= (z <= -cut + 0.02) | (x > O[-1] - 0.2)
        if done.all():
            break
    X, Z, TM, WH = (np.stack([r[q] for r in rows], 1) for q in range(4))
    arc = np.concatenate([np.zeros((n, 1)), np.cumsum(np.hypot(np.diff(X), np.diff(Z)), 1)], 1)
    K = 110
    fr = np.linspace(0, 1, K)
    get = lambda A: across(np.stack([np.interp(fr * arc[i, -1], arc[i] + 1e-6 * np.arange(arc.shape[1]), A[i]) for i in range(n)]))
    X, Z, TM, WH = get(X), get(Z), across(get(TM), 2), get(WH)
    # white round every stone the sheet meets, and drawn out below it
    stone = np.stack([np.interp(X[i], O, floor[i]) for i in range(n)]) > Z + 0.05
    foam = across(stone.astype(float), 2)
    for k in range(1, K):
        foam[:, k] = np.maximum(foam[:, k], foam[:, k - 1] * 0.93)
    WH = np.clip(WH + 0.75 * across(np.clip(foam * 1.6, 0, 1)) * (X > lip[:, None] - 0.3), 0, 1)
    fallen = np.clip((top - Z) / H, 0, 1)
    mid = (a + b) / 2
    wob = 0.05 * np.sin(S * 7 + rng.uniform(0, 6))[:, None] * fallen
    SS = mid + (S[:, None] - mid) * (1 + (0.1 if b - a > 1.5 else 0.3) * fallen ** 0.7) + wob
    edge = np.minimum(S - S[0], S[-1] - S)[:, None]
    cover = smooth((edge - 0.02 + 0.06 * np.sin(Z * 5 + rng.uniform(0, 6)) + 0.04 * np.sin(Z * 13 + S[:, None] * 5)) / 0.2)
    cover = cover * smooth((X + 1.4) / 0.75)                             # (the stream above comes on out of the map's own water)
    return dict(s=SS, out=X, z=Z, t=TM, white=WH, cover=cover, arc=fr[None, :] * arc[:, -1:], S=S)


def water_mat(name, deep, pale, across=6.0, along=0.75, thin=0.0):
    """Falling water: strands of noise drawn out down its UV (metres across, metres along); white where the vertex says it is broken."""
    import bpy
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf, out = nt.nodes["Principled BSDF"], nt.nodes["Material Output"]
    N, lk = nt.nodes.new, nt.links.new

    def op(o, a, b=None, c=None, clamp=False):
        n = N("ShaderNodeMath")
        n.operation, n.use_clamp = o, clamp
        for i, v in enumerate((a, b, c)):
            if v is not None:
                if isinstance(v, (int, float)):
                    n.inputs[i].default_value = v
                else:
                    lk(v, n.inputs[i])
        return n.outputs[0]
    at = N("ShaderNodeAttribute")
    at.attribute_name = "tint"
    sp = N("ShaderNodeSeparateColor")
    lk(at.outputs["Color"], sp.inputs[0])
    uv = N("ShaderNodeUVMap")
    uv.uv_map = "UVMap"
    ns = []
    for sx, sy, det in ((across, along, 7.0), (across * 3.3, along * 1.9, 4.0)):
        mp = N("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = (sx, sy, 1.0)
        mp.inputs["Location"].default_value = (sx * 1.7, sy * 3.1, 0.0)
        lk(uv.outputs["UV"], mp.inputs["Vector"])
        nz = N("ShaderNodeTexNoise")
        nz.inputs["Scale"].default_value, nz.inputs["Detail"].default_value, nz.inputs["Distortion"].default_value = 1.0, det, 0.35
        lk(mp.outputs["Vector"], nz.inputs["Vector"])
        ns.append(nz.outputs["Fac"])
    n_ = op("ADD", op("MULTIPLY", ns[0], 0.62), op("MULTIPLY", ns[1], 0.38))
    s_ = op("MULTIPLY", op("SUBTRACT", n_, 0.5), 3.4)                     # about -1 to 1
    white = op("ADD", op("MULTIPLY", s_, 1.15), op("MULTIPLY_ADD", sp.outputs[0], 1.05, -0.3), clamp=True)
    mx = N("ShaderNodeMix")
    mx.data_type = "RGBA"
    from render_rocks import sock
    lk(white, sock(mx.inputs, "Factor_Float"))
    sock(mx.inputs, "A_Color").default_value, sock(mx.inputs, "B_Color").default_value = (*deep, 1), (*pale, 1)
    lk(sock(mx.outputs, "Result_Color"), bsdf.inputs["Base Color"])
    rg = op("MULTIPLY_ADD", white, 0.3, 0.4)            # (smoother, the sun drew a hard white line along every lip)
    lk(rg, bsdf.inputs["Roughness"])
    bp = N("ShaderNodeBump")
    bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = 0.55, 0.05
    lk(n_, bp.inputs["Height"])
    lk(bp.outputs["Normal"], bsdf.inputs["Normal"])
    # its body lets the wet rock show between the strands where it is thin (green: how whole the sheet is)
    al = op("ADD", op("MULTIPLY", s_, 1.2), op("MULTIPLY_ADD", sp.outputs[1], 1.5, -0.02 - thin), clamp=True)
    al = op("MULTIPLY", al, at.outputs["Alpha"])
    tr, ms = N("ShaderNodeBsdfTransparent"), N("ShaderNodeMixShader")
    lk(al, ms.inputs["Fac"])
    lk(tr.outputs[0], ms.inputs[1])
    lk(bsdf.outputs[0], ms.inputs[2])
    lk(ms.outputs[0], out.inputs["Surface"])
    return m


def mesh(name, V, F, mat, uv=None, tint=None, flow=None):
    import bpy
    me = bpy.data.meshes.new(name)
    me.from_pydata(np.asarray(V).tolist(), [], F)
    me.update()
    if uv is not None:
        ul = me.uv_layers.new(name="UVMap")
        li = np.zeros(len(me.loops), dtype=np.int32)
        me.loops.foreach_get("vertex_index", li)
        ul.data.foreach_set("uv", np.asarray(uv, dtype=np.float32)[li].ravel())
    for nm, A in (("tint", tint), ("flow", flow)):
        if A is not None:
            me.color_attributes.new(nm, "FLOAT_COLOR", "POINT").data.foreach_set("color", np.asarray(A, dtype=np.float32).ravel())
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    me.materials.append(mat)
    o.visible_shadow = o.visible_diffuse = o.visible_glossy = o.visible_transmission = False
    o["model_only"] = True               # (render_passes: out of the two shadow passes, which it made four times as long)
    return o


def grid(n, m):
    return [[i * m + j, (i + 1) * m + j, (i + 1) * m + j + 1, i * m + j + 1] for i in range(n - 1) for j in range(m - 1)]


DEEP, PALE = (0.026, 0.056, 0.054), (0.47, 0.525, 0.52)          # the map's water (water.gdshader's shallows) and its broken white


def make_water(parts, spec, H, cut, seed, world, tile_m, mats, rapids):
    """The water in the scene, over the finished rock: the sheet, loose strands before it, the froth and the spray at its foot."""
    rng = np.random.default_rng(seed + 409)
    W = run_down(parts, spec, H, cut, rng, world, tile_m, rapids)
    U, n, K = parts.unit, *W["s"].shape
    F, wide = grid(n, K), spec["water"][1] - spec["water"][0] > 1.5
    pos = lambda s, o, z: world(s - 0.5, 0.5 + o / U, z, tile_m).reshape(-1, 3)
    uv = np.stack([W["s"] * U, W["arc"]], -1).reshape(-1, 2)
    fl = lambda c, t, s: np.stack([np.clip(c, 0, 1), np.clip(t / FLOW_T, 0, 1), np.clip(s * U / FLOW_U, 0, 1), np.ones_like(c)], -1).reshape(-1, 4)
    whole = 1 - 0.74 * smooth((W["white"] - 0.2) / 0.6) * (1 if not rapids else 0.6)
    ob = [mesh("fallwater", pos(W["s"], W["out"], W["z"]), F, water_mat("fallwater", spec.get("deep", DEEP), PALE), uv,
               np.stack([W["white"], whole, 0 * whole, W["cover"]], -1).reshape(-1, 4), fl(W["cover"] * (spec.get("calm", 1.0) + (1 - spec.get("calm", 1.0)) * smooth((H - cut - W["z"]) / (0.1 * H))), W["t"], W["s"]))]
    air = smooth((W["white"] - 0.12) / 0.3)
    for q in range(2):                                          # strands thrown clear of it, thinner the further out
        o2 = W["out"] + (0.05 + 0.09 * q) * air + 0.02
        ob.append(mesh("fallstrand%d" % q, pos(W["s"], o2, W["z"] + 0.02), F, water_mat("fallstrand%d" % q, DEEP, PALE, 7.5 + 2 * q, 0.6, 0.0),
                       uv + np.array([3.7 * (q + 1), 1.9]), np.stack([np.clip(W["white"] + 0.35, 0, 1), 0.12 + 0 * whole - 0.08 * q, 0 * whole, W["cover"] * air], -1).reshape(-1, 4)))
    # the froth: over the pool from where the water comes down, thinning as the stream carries it off, wider than the fall
    a, b = spec["water"]
    past = spec.get("froth", 0.75 if wide else 0.7)              # (T180: a weir's stays between its wings)
    s = np.linspace(a - past, b + past, 60)
    land = np.interp(s, W["S"], W["out"][:, -1])
    d = np.linspace(-0.5, 2.1 if wide else 1.6, 44)
    Sg, D = np.meshgrid(s, d, indexing="ij")
    side = smooth((np.minimum(Sg - s[0], s[-1] - Sg)) / min(0.7, past * 1.6))
    wav = 0.25 * np.sin(Sg * 3.3 + rng.uniform(0, 6)) + 0.18 * np.sin(Sg * 7.9 + rng.uniform(0, 6))
    al = np.clip(1.25 - np.maximum(D, 0) / ((0.95 if rapids else 1.15) * (1 + wav)), 0, 1.0) * side
    hump = 0.16 * np.exp(-(D / 0.33) ** 2) * side * (0.6 + 0.4 * np.sin(Sg * 9 + rng.uniform(0, 6))) * (0.6 if rapids else 1.0)
    out = land[:, None] + D
    t1 = float(W["t"][:, -1].mean())
    ob.append(mesh("froth", pos(Sg, out, -cut + 0.02 + hump), grid(60, 44), mats["froth"], None,
                   np.stack([0 * D + 0.52, 0 * D + 0.58, 0 * D + 0.575, al], -1).reshape(-1, 4), fl(al * 0.8, t1 + np.maximum(D, 0) / 0.7, Sg)))
    # the spray: soft billows standing off the pool where the water strikes it
    for q in range(0 if rapids else 3):
        zz = np.linspace(0, 1, 16)
        Sq, Zq = np.meshgrid(s, zz, indexing="ij")
        hq = (0.55, 0.85, 1.2)[q]
        env_ = smooth(np.minimum(Sg[:, :1] - s[0], s[-1] - Sg[:, :1]) / 0.8) * smooth(Zq / 0.12) * (1 - Zq) ** 1.5
        ob.append(mesh("spray%d" % q, pos(Sq, land[:, None] + (0.35 - 0.15 * q) + 0.25 * Zq, -cut + 0.03 + hq * Zq), grid(60, 16), mats["spray"], None,
                       np.stack([0 * Zq + 0.54, 0 * Zq + 0.6, 0 * Zq + 0.6, env_], -1).reshape(-1, 4)))
    parts.water = ob
    return W


def wet_rock(m, spec, parts, H, cut, world, tile_m, rapids):
    """The stone's own material made wet: near black and shining behind and beside the water and in the splash at the foot, moss
    in a band above and beside the spray."""
    import bpy
    if not m.use_nodes or m.name.startswith(("fall", "froth", "spray", "foam", "grass", "soil", "skirt", "moss", "plant", "holdout", "wood", "sand", "shallows")):
        return
    nt = m.node_tree
    from render_rocks import sock
    bsdf = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
    if bsdf is None or not bsdf.inputs["Base Color"].links or m.get("wetted"):
        return
    m["wetted"] = True
    N, lk = nt.nodes.new, nt.links.new

    def op(o, a, b=None, c=None, clamp=False):
        n = N("ShaderNodeMath")
        n.operation, n.use_clamp = o, clamp
        for i, v in enumerate((a, b, c)):
            if v is not None:
                if isinstance(v, (int, float)):
                    n.inputs[i].default_value = v
                else:
                    lk(v, n.inputs[i])
        return n.outputs[0]

    def ramp(v, a, b):
        mr = N("ShaderNodeMapRange")
        mr.interpolation_type = "SMOOTHSTEP"
        mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = min(a, b), max(a, b)
        mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = (0.0, 1.0) if a < b else (1.0, 0.0)
        lk(v, mr.inputs["Value"])
        return mr.outputs["Result"]
    o0 = world(np.array(-0.5), np.array(0.5), np.array(0.0), tile_m)
    t0 = world(np.array(0.5), np.array(0.5), np.array(0.0), tile_m) - o0
    U = float(np.linalg.norm(t0))
    t0 = t0 / U
    ge = N("ShaderNodeNewGeometry")
    dt = N("ShaderNodeVectorMath")
    dt.operation = "DOT_PRODUCT"
    lk(ge.outputs["Position"], dt.inputs[0])
    dt.inputs[1].default_value = tuple(t0)
    s = op("SUBTRACT", dt.outputs["Value"], float(o0 @ t0))
    sx = N("ShaderNodeSeparateXYZ")
    lk(ge.outputs["Position"], sx.inputs[0])
    nz = N("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value, nz.inputs["Detail"].default_value = 2.2, 5.0
    lk(ge.outputs["Position"], nz.inputs["Vector"])
    j = op("MULTIPLY", op("SUBTRACT", nz.outputs["Fac"], 0.5), 1.1)
    a, b = spec["water"][0] * U, spec["water"][1] * U
    off = op("ADD", op("MAXIMUM", op("SUBTRACT", a, s), op("SUBTRACT", s, b)), j)          # m outside the water, ragged
    wet = op("MAXIMUM", ramp(off, 0.5, -0.1), ramp(op("ADD", sx.outputs["Z"], j), 0.75 - cut, 0.15 - cut))
    nu = N("ShaderNodeSeparateXYZ")
    lk(ge.outputs["Normal"], nu.inputs[0])
    moss = op("MULTIPLY", op("MULTIPLY", ramp(off, -0.05, 0.3), ramp(off, 1.0, 0.45)), ramp(op("ADD", nu.outputs["Z"], op("MULTIPLY", j, 1.5)), 0.2, 0.95))
    src = bsdf.inputs["Base Color"].links[0].from_socket

    def mix(a_, b_, fac, mode):
        x = N("ShaderNodeMix")
        x.data_type, x.blend_type = "RGBA", mode
        lk(fac, sock(x.inputs, "Factor_Float"))
        lk(a_, sock(x.inputs, "A_Color"))
        sock(x.inputs, "B_Color").default_value = (*b_, 1)
        return sock(x.outputs, "Result_Color")
    col = mix(src, (0.27, 0.29, 0.29), wet, "MULTIPLY")
    col = mix(col, (0.036, 0.050, 0.017), op("MULTIPLY", moss, 0.72), "MIX")
    lk(col, bsdf.inputs["Base Color"])
    ro = bsdf.inputs["Roughness"]
    r0 = ro.links[0].from_socket if ro.links else ro.default_value
    lk(op("ADD", op("MAXIMUM", op("MULTIPLY", r0, op("SUBTRACT", 1.0, op("MULTIPLY", wet, 0.5))), 0.42), op("MULTIPLY", moss, 0.4), clamp=True), ro)


def soft_white(name, scale, amp, gain, bias, amax, rough=0.6):
    """Froth and spray: a pale surface whose edge is broken by noise at every pixel (render_rocks.BREAKUP's way)."""
    import bpy
    import render_rocks as RR
    RR.BREAKUP[name] = (None, scale, 10, amp, gain, bias, amax)
    m = RR.material(name, {})
    m.name = name
    return m


def quartered(im):
    """A half-size flow picture halved again (it is never compressed: at half size it weighed nearly what the fall does), its green and
    blue the water's own, not mixed with what lies dry beside it."""
    from PIL import Image
    A = np.asarray(im.convert("RGB"), dtype=np.float32) / 255.0
    size = (round(im.width / 2), round(im.height / 2))
    small = lambda a: np.asarray(Image.fromarray(a.astype(np.float32), "F").resize(size, Image.BOX), dtype=np.float32)
    w = A[..., 0] + 0.004
    sw = small(w)
    out = np.stack([small(A[..., 0]), small(A[..., 1] * w) / sw, small(A[..., 2] * w) / sw], axis=2)
    return Image.fromarray((np.clip(out, 0, 1) * 255.0 + 0.5).astype(np.uint8), "RGB")


def flow_pass(sc, tmp, objs, box):
    """The half-size flow picture over crop `box` of the piece's (even numbers), its green and blue run on past the water's edge."""
    import os
    import bpy
    from PIL import Image
    hold = bpy.data.materials.new("flowhold")
    hold.use_nodes = True
    nt = hold.node_tree
    nt.links.new(nt.nodes.new("ShaderNodeHoldout").outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    em = bpy.data.materials.new("flowlight")
    em.use_nodes = True
    nt = em.node_tree
    at, e = nt.nodes.new("ShaderNodeAttribute"), nt.nodes.new("ShaderNodeEmission")
    at.attribute_name = "flow"
    nt.links.new(at.outputs["Color"], e.inputs["Color"])
    nt.links.new(e.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    for o in [o for o in sc.objects if o.type == "MESH"]:
        water = o in objs and "flow" in o.data.color_attributes
        o.hide_render = (o in objs and not water) or o.name.startswith(("ghost", "Plane", "holdout"))
        o.visible_camera = True
        for i in range(len(o.data.materials)):
            o.data.materials[i] = em if water else hold
    sc.view_settings.view_transform = "Raw"
    sc.cycles.use_denoising, sc.cycles.samples = False, 16
    sc.render.resolution_percentage = 50
    sc.render.filepath = os.path.join(tmp, "flow.png")
    bpy.ops.render.render(write_still=True)
    A = np.asarray(Image.open(sc.render.filepath).convert("RGBA"), dtype=np.float32) / 255.0
    sc.render.resolution_percentage = 100
    x0, y0, x1, y1 = [q // 2 for q in box]
    A = A[y0:y1, x0:x1]
    full = np.zeros((y1 - y0, x1 - x0, 4), np.float32)
    full[:A.shape[0], :A.shape[1]] = A
    rgb, ok = full[..., :3].copy(), full[..., 3] > 0.5
    rgb[..., 0] *= full[..., 3]
    while not ok.all() and ok.any():
        num, den = np.zeros(rgb[..., 1:].shape, np.float32), np.zeros(ok.shape, np.float32)
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            r_ = np.roll(np.roll(ok, dy, 0), dx, 1)
            num += np.roll(np.roll(rgb[..., 1:], dy, 0), dx, 1) * r_[..., None]
            den += r_
        new = ~ok & (den > 0)
        rgb[..., 1:][new] = num[new] / den[new][:, None]
        ok = ok | new
    return Image.fromarray((np.clip(rgb, 0, 1) * 255 + 0.5).astype(np.uint8), "RGB")
