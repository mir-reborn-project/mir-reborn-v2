# The dungeons' glowing crystals (owner, 2026-12-31): clusters in the walls where the torches hung, and more of them under the floors'
# near edges, lighting the broken rock from underneath. The last GAUNTLET steps before the way down and the whole of a boss chamber are
# `rich`: closer together, more of the great veins. Colours by map in data/crystals.gd; the pictures are tools/render_crystals.py's.
# A wall's crystal stands among the actors with a light of its own (game.torches, painter.gd). Everything under an edge, and every halo,
# is light: added over the lighting pass in one mesh a sector, so it costs one draw call and none of the pass's 24 lights.
extends RefCounted

const Data := preload("res://data/crystals.gd")
const Cells := preload("res://data/crystal_cells.gd")
const Air := preload("res://air.gd")
const GAUNTLET := 48          # steps back from the way down (tools/gen_dungeon.py GAUNTLET_LEN is 50)
const RUN_CHANCE := 1.45       # times a floor's own "torch_chance": a crystal keeps off a wall's ends (faces()), where a torch could hang
const RICH_CHANCE := 0.8      # share of a rich place's wall tiles that may hold one (the floor's own "torch_chance" elsewhere)
const RICH_GAP := 3           # tiles between two there (4 elsewhere, 2 in a boss chamber)
const HANG := [0.2, 4]        # under an edge: the share of its tiles that seat a clump, and how far it keeps from the next
const HANG_RICH := [0.6, 2]
const BARE := [0.42, 0.3]     # and none at all where the slow noise is under this (a run's, a rich place's): long dark stretches
const REACH := 5              # tiles along an edge a clump may light
const FAINT := 0.75           # the light under an edge with no clump near, where there is any
const COLS := 4               # a lit edge's piece is laid in this many lengths, so its light can change along it
const AIR := 0.075            # of the drop-offs' colour, added to a floor's own dark: their light in the air
const HERO := 1.25            # times the hero's own light here, so he stands out from it (the Lookout, 2026-12-31)
const STRIP := 32             # px: a wall's crystal is drawn in strips, each sorted on its wall's line (on_wall)
const WALL_PX := 118.0        # a wall piece rises this far over its foot (2.3 m), hiding what lies behind it
const SHADER := "shader_type canvas_item;
render_mode blend_add, unshaded;
varying float breath;
void vertex() { breath = 0.9 + 0.1 * sin(TIME * 0.9 + VERTEX.x * 0.006 + VERTEX.y * 0.009); }
void fragment() { COLOR.rgb *= breath; }"

var game
var looks: Dictionary = Data.LOOKS      # (a shot of a floor as it was empties it)
var look := {}                # this map's, empty where the light is not crystal
var all_rich := false
var rich := {}                # floor tiles
var sheet: Texture2D
var cells := {}
var mat: ShaderMaterial
var over: CanvasLayer         # above the lighting pass, under the HP bars
var due := {}                 # sector -> [verts, uvs, colours, indices] over the pass, then the same under the actors (a chasm's faces)
var hung := {}                # [tile, side] -> bool, as asked
var rooms := {}               # [tile, side] -> 0..1, as asked (seen())
var lit := {}                 # wall tile -> [where, [radius, strength, colour, pool]]: the lights the crystals throw, once asked (lights())


func _init(g) -> void:
	game = g


# After the lighting pass is in the tree: a layer of the same height is drawn after it.
func setup() -> void:
	over = CanvasLayer.new()
	over.layer = 1
	over.follow_viewport_enabled = true
	game.add_child(over)
	mat = ShaderMaterial.new()
	mat.shader = Shader.new()
	mat.shader.code = SHADER


# The map's look, before its lights are made.
func enter() -> void:
	look = looks.get(game.map_id, {})
	due.clear()
	hung.clear()
	rooms.clear()
	lit.clear()
	rich.clear()
	all_rich = game.map_def.has("boss_respawn")
	if look.is_empty():
		sheet = null      # (let go of, or the last dungeon's stayed in Saltmere's memory)
		return
	sheet = load("res://tiles/%s/crystals.png" % game.map_def["theme"])
	cells = Cells.CELLS[game.map_def["theme"]]


# The gauntlet: every open tile within GAUNTLET steps of the way down. After the map's rock is in place.
func plan() -> void:
	if look.is_empty() or all_rich:
		return
	var edge: Array[Vector2i] = []
	for p: Dictionary in game.portals:
		if p.get("stair", false) and p.get("down", true):
			edge.append(p["tile"])
			rich[p["tile"]] = true
	for _step in GAUNTLET:
		var next: Array[Vector2i] = []
		for t in edge:
			for d: Vector2i in [Vector2i.LEFT, Vector2i.RIGHT, Vector2i.UP, Vector2i.DOWN]:
				if not rich.has(t + d) and not game.is_solid(t + d):
					rich[t + d] = true
					next.append(t + d)
		edge = next


func is_rich(t: Vector2i) -> bool:
	return all_rich or rich.has(t) or rich.has(t + Vector2i(0, 1)) or rich.has(t + Vector2i(1, 0))


# world.gd plan_torch: the chance of one on this wall tile, and how far it keeps from the others.
func chance(t: Vector2i, floors_own: float) -> float:
	if look.is_empty():
		return floors_own
	return maxf(RICH_CHANCE, floors_own) if is_rich(t) else floors_own * RUN_CHANCE


func gap(t: Vector2i) -> int:
	if look.is_empty() or not is_rich(t):
		return 4
	return 2 if all_rich else RICH_GAP


# The faces of wall tile t a crystal may grow on: where the wall runs on either side of it (at a wall's end the next wall's columns
# cut it off upright). A landmark's (`must`) keeps its face, and gets a small one.
func faces(t: Vector2i, both: Array, must: bool) -> Array:
	if look.is_empty():
		return both
	var good := both.filter(func(f: Array) -> bool: return runs_on(t, f[1]))
	return both if good.is_empty() and must else good


func runs_on(t: Vector2i, outward: Vector2) -> bool:
	var front := Vector2i(0, 1) if outward.x < 0.0 else Vector2i(1, 0)
	var by := Vector2i(front.y, front.x)
	for o: Vector2i in [t - by, t + by]:
		if game.world.ground_at(o) >= 0 or game.world.ground_at(o + front) < 0:
			return false
	return true


# A floor's dark with the crystals' light in its air (painter.gd).
func air(dark: Color) -> Color:
	return dark if look.is_empty() else dark + (look["under"] as Color) * AIR


# The light's slow breathing, as the shader's: a wave passing over the floor.
func breath(at: Vector2, now: float) -> float:
	return 0.9 + 0.1 * sin(now * 0.9 + at.x * 0.006 + at.y * 0.009)


# A crystal's heart: where its light comes from.
func is_great(t: Vector2i) -> bool:
	return game.tile_rand(t + Vector2i(5, 71)) < (0.6 if is_rich(t) else 0.25) and runs_on(t, game.world.torch_at[t][1])


# How far along its wall (tiles) and up it (px) a crystal stands from where the torch hung, so they keep no beat.
func shift_of(t: Vector2i) -> Vector2:
	if not runs_on(t, game.world.torch_at[t][1]):
		return Vector2.ZERO
	return Vector2(1.1 * game.tile_rand(t + Vector2i(83, 19)) - 0.55, 0.0 if is_great(t) else 26.0 * game.tile_rand(t + Vector2i(27, 91)) - 14.0)


func along(outward: Vector2) -> Vector2:
	return Vector2(48, 32) if outward.x < 0.0 else Vector2(-48, 32)


func heart_of(t: Vector2i) -> Vector2:
	var face: Array = game.world.torch_at[t]
	var by := shift_of(t)
	return game.grid_to_screen(Vector2(t)) + face[0] + face[1] * 17.0 + along(face[1]) * by.x + Vector2(0, (-31.0 if is_great(t) else -49.0) - by.y)


# The lights of every crystal on the map's walls, worked out the first time one is built: one each in a boss
# chamber, on a floor one between two near neighbours, three where they crowd.
func lights() -> Dictionary:
	if not lit.is_empty():
		return lit
	var groups: Array = []      # [where, how many, the tile that keeps it]
	for t: Vector2i in game.world.torch_at:
		var heart := heart_of(t)
		var mate := -1
		if not all_rich:
			var near := 360.0
			for i in groups.size():
				var far: float = heart.distance_to(groups[i][0])
				if far < (near if groups[i][1] == 1 else minf(near, 310.0)) and groups[i][1] < (3 if is_rich(t) else 2):
					near = far
					mate = i
		if mate < 0:
			groups.append([heart, 1, t])
			continue
		var n: int = groups[mate][1]
		groups[mate][0] = (groups[mate][0] * n + heart) / (n + 1.0)
		groups[mate][1] = n + 1
	for q: Array in groups:
		var great := is_great(q[2])
		lit[q[2]] = [q[0], [[390.0 if great else 350.0, 1.2 if great else 1.1], [450.0, 1.4], [490.0, 1.45]][q[1] - 1] + [look["light"], 0.6 if great or q[1] > 1 else 0.5]]
	return lit


# A crystal on wall tile t's face (world.gd place_torch): `at` the face's foot, `outward` the way it looks. Often a lesser one by it.
func on_wall(t: Vector2i, at: Vector2, outward: Vector2) -> void:
	var r: float = game.tile_rand(t + Vector2i(5, 71))
	var great := is_great(t)
	var by := shift_of(t)
	var foot := at + along(outward) * by.x
	stand("vein" if great else "wall", int(r * 97.0), foot, outward, by.y, 0.9 + 0.2 * game.tile_rand(t + Vector2i(9, 9)))
	var q: float = game.tile_rand(t + Vector2i(47, 3))
	if by != Vector2.ZERO and q < (0.65 if is_rich(t) else 0.4):
		var off: float = by.x - signf(by.x) * (0.65 + 0.4 * game.tile_rand(t + Vector2i(1, 57)))
		stand("wall", int(q * 991.0), at + along(outward) * off, outward, 24.0 * fposmod(q * 37.0, 1.0) - 22.0, 0.5 + 0.35 * fposmod(q * 53.0, 1.0))
	var motes := Node2D.new()
	motes.position = foot + outward * 5.0
	var heart := Vector2(0, (-34.0 if great else -52.0) - by.y) + outward * 12.0
	Air.motes(motes, heart, look["light"])
	game.actors.add_child(motes)
	game.world.keep(motes)
	var mine: Array = lights().get(t, [])
	if not mine.is_empty():
		game.torches.append({"tile": t, "pos": mine[0], "phase": r * TAU, "light": mine[1]})
	halo(t, motes.position + heart, Vector2(210, 190) if great else Vector2(150, 140), 0.26, false)


# One picture of it, `up` px over its place on the wall. Either face's pictures serve, the other's mirrored.
# The wall stands in columns sorted by where its line meets the floor, so whole it was cut off upright by the columns down the
# line. In strips each is in front of its own stretch of wall, and still behind whoever stands on the tile before it (32 px).
func stand(kind: String, pick: int, at: Vector2, outward: Vector2, up: float, size: float) -> void:
	var face := 0 if outward.x < 0.0 else 1
	var flip := pick % 2 == 1
	var c: Array = cells["%s_%d_%d" % [kind, 1 - face if flip else face, (pick / 2) % (2 if kind == "vein" else 4)]]
	var foot := at + outward * 5.0
	var wide := float(c[2]) * size
	var left := foot.x - (float(c[2]) - float(c[4]) if flip else float(c[4])) * size
	var slope := 2.0 / 3.0 if face == 0 else -2.0 / 3.0
	var x0 := left
	while x0 < left + wide - 0.01:
		var x1 := minf((floorf(x0 / STRIP + 0.001) + 1.0) * STRIP, left + wide)
		var from := (left + wide - x1 if flip else x0 - left) / size
		var spr := Sprite2D.new()
		spr.texture = sheet
		spr.region_enabled = true
		spr.region_rect = Rect2(c[0] + from, c[1], (x1 - x0) / size, c[3])
		spr.centered = false
		spr.flip_h = flip
		spr.scale = Vector2(size, size)
		spr.position = Vector2(x0, at.y + ((x1 if slope > 0.0 else x0) - at.x) * slope + 2.0)
		spr.offset = Vector2(0, (foot.y - up - spr.position.y) / size - float(c[5]))
		spr.modulate = (look["tint"] as Color) * Color.WHITE.lerp(game.map_def.get("rock_tint", Color.WHITE), 0.6)      # (the wall's rock at its root is as light as the wall)
		game.actors.add_child(spr)
		game.world.keep(spr)
		x0 = x1


# Does edge tile t seat a clump under its near edge (side "x": the void at +y, "y": at +x)? Its own number is under the share
# and the lowest of its neighbours' along the edge, so two never crowd.
func hangs(t: Vector2i, side: String) -> bool:
	var key := [t, side]
	if hung.has(key):
		return hung[key]
	var by := Vector2i(1, 0) if side == "x" else Vector2i(0, 1)
	var rule: Array = HANG_RICH if is_rich(t) else HANG
	var salt := salt_of(side)
	var r: float = game.tile_rand(t + salt)
	var yes: bool = r < float(rule[0]) and is_edge(t, side) and game.patch_noise(t + salt, 6.0) > float(BARE[int(is_rich(t))])
	for d in range(1, int(rule[1]) + 1):
		yes = yes and not (is_edge(t + by * d, side) and game.tile_rand(t + by * d + salt) < r) and not (is_edge(t - by * d, side) and game.tile_rand(t - by * d + salt) < r)
	hung[key] = yes
	return yes


func salt_of(side: String) -> Vector2i:
	return Vector2i(43, 11) if side == "x" else Vector2i(17, 59)


func is_edge(t: Vector2i, side: String) -> bool:
	return game.world.ground_at(t) >= 0 and game.world.ground_at(t + (Vector2i(0, 1) if side == "x" else Vector2i(1, 0))) < 0


# The edge followed both ways from t's: [[tile, side, how far along], ...], then how far it runs on each way (REACH + 1: past asking).
# At an outer corner it goes on round the tile's other side; anywhere else it stops at rock.
func walk(t: Vector2i, side: String) -> Array:
	var got := [[t, side, 0]]
	var ends := [REACH + 1, REACH + 1]
	for way: int in [-1, 1]:
		var at := t
		var on := side
		var go := way
		for d in range(1, REACH + 1):
			var other := "y" if on == "x" else "x"
			if go > 0 and is_edge(at, other):
				on = other
				go = -1
			else:
				at += (Vector2i(1, 0) if on == "x" else Vector2i(0, 1)) * go
				if not is_edge(at, on):
					ends[int(way > 0)] = d - 1
					break
			got.append([at, on, d * way])
	return [got, ends[0], ends[1]]


# The light under floor tile t's near edge (world.gd build_decor): `lip` the broken edge it drew ("lip_x_2", "drop_y_0"). It is worked
# out along the edge, not by the tile, so it swells at the clumps and dies between them with no step from one tile to the next.
func under(t: Vector2i, side: String, lip: String) -> void:
	if look.is_empty() or seen(t, side) <= 0.0:
		return
	var line := walk(t, side)
	var clumps := []                      # [how far along, how strong]
	var dark := {-2: 1.0, -1: 1.0, 0: 1.0, 1: 1.0, 2: 1.0}
	var slow := {}                        # three slow noises at the tile and its two neighbours: is there light, how high it starts, how deep it goes
	for q: Array in line[0]:
		if hangs(q[0], q[1]):
			clumps.append([float(q[2]), game.tile_rand(q[0] + salt_of(q[1]) + Vector2i(9, 2))])
		if absi(q[2]) <= 2:
			dark[q[2]] = seen(q[0], q[1])
		if absi(q[2]) <= 1:
			slow[q[2]] = Vector3(game.patch_noise(q[0] + Vector2i(43, 11), 3.7), game.patch_noise(q[0] + Vector2i(7, 91), 2.3), game.patch_noise(q[0] + Vector2i(61, 37), 2.9))
	for d: int in [-1, 1]:
		dark[d * 3] = minf(dark[0], minf(dark[d], dark[d * 2]))      # (as far as its darkest neighbour lets it)
	dark[0] = minf(dark[0], minf(dark[-1], dark[1]))
	var at: Vector2 = game.grid_to_screen(Vector2(t) + (Vector2(0, 0.5) if side == "x" else Vector2(0.5, 0)))
	var chasm := lip.begins_with("drop_")
	# Its picture is the lip's own rock or any other: the light starts below the lip. The other side's serve too, mirrored.
	var pick := int(game.tile_rand(t + Vector2i(33, 71)) * 997.0)
	var flip := pick % 2 == 1
	var kind := "drop" if chasm else "under"
	var c: Array = cells["%s_%s_%d" % [kind, ("y" if side == "x" else "x") if flip else side, (pick / 2) % (3 if chasm else 4)]]
	var foot := Vector2(float(c[2]) - float(c[4]) if flip else float(c[4]), c[5])
	var dir := 1.0 if side == "x" else -1.0
	var cols := []                        # along the piece: [light at its top, at its foot]
	var most := 0.0
	for i in COLS + 1:
		var u := clampf((float(c[2]) * i / COLS - foot.x) / 48.0 * dir, -0.56, 0.56)
		var much := 0.0
		for q: Array in clumps:
			much += (0.45 + 0.65 * q[1]) * pow(maxf(0.0, 1.0 - absf(q[0] - u) / (1.7 + 2.9 * q[1])), 1.4)
		var n: Vector3 = slow[0].lerp(slow.get(int(signf(u)), slow[0]), absf(u))
		much = minf(much + FAINT * smoothstep(0.42, 0.7, n.x), 1.15)
		much *= smoothstep(0.0, 0.9, line[2] + 0.5 - u) * smoothstep(0.0, 0.9, line[1] + 0.5 + u) * lerpf(dark[0], dark[3 if u > 0.0 else -3], absf(u))
		cols.append([much * lerpf(0.1, 1.1, n.y), much * lerpf(0.25, 1.5, n.z)])
		most = maxf(most, much)
	if most > 0.02:
		sheet_of(t, Rect2(at - foot, Vector2(c[2], c[3])), c, cols, 0.7 if chasm else 1.0, chasm, flip)
		halo(t, at + Vector2(0, 46.0 if not chasm else 80.0), Vector2(230, 130), 0.13 * most, false)
	if hangs(t, side):
		clump(t, side, at, chasm)


# A tile whose edge has no lip drawn on it, since something stands there (a boss chamber's way out): lit as the rest.
func bare(t: Vector2i) -> void:
	for side: String in ["x", "y"]:
		if not look.is_empty() and is_edge(t, side):
			under(t, side, "lip_%s_%d" % [side, int(game.tile_rand(t) * 4.0)])


# A clump: one great cluster and up to two lesser ones by it, at no one height.
func clump(t: Vector2i, side: String, at: Vector2, chasm: bool) -> void:
	var salt := salt_of(side)
	var by := Vector2i(1, 0) if side == "x" else Vector2i(0, 1)
	var much: float = game.tile_rand(t + salt + Vector2i(9, 2))
	var turn := 1.0 if game.tile_rand(t + salt + Vector2i(2, 5)) < 0.5 else -1.0
	var some := false
	for i in 1 + int(game.tile_rand(t + salt + Vector2i(4, 77)) * (3.0 if is_rich(t) else 2.2)):
		var r: float = game.tile_rand(t + salt + Vector2i(31 * i + 7, 13 * i + 3))
		var q := fposmod(r * 57.0, 1.0)
		var off: float = (0.8 * r - 0.4) if i == 0 else turn * (0.4 + 0.55 * r) * (1.0 if i == 1 else -1.15)
		var on := t + by * roundi(off)
		if not is_edge(on, side) or seen(on, side) < 0.7:
			continue
		some = true
		var size := lerpf(0.72, 1.12, much) if i == 0 else lerpf(0.42, 0.78, q)
		var pick := int(r * 983.0)
		var flip := pick % 2 == 1
		var c: Array = cells["hang_%s_%d" % [("y" if side == "x" else "x") if flip else side, (pick / 2) % 4]]
		var here := at + Vector2(48.0 if side == "x" else -48.0, 32.0) * off + Vector2(0, lerpf(-2.0, 34.0, q))
		var wide := Vector2(c[2], c[3]) * size
		quad(t, Rect2(here - Vector2((c[2] - c[4] if flip else c[4]) * size, c[5] * size), wide), c, (look["tint"] as Color) * (look["light"] if chasm else Color.WHITE) * lerpf(0.62, 0.9, q), chasm, flip)
		halo(t, here + Vector2(0, 26.0 * size), Vector2(130, 110) * size, 0.24, false)
	if chasm and some:      # under the actors, so in the dark of the pass: a light of its own
		game.torches.append({"tile": t, "pos": at + Vector2(0, 40), "phase": 0.0, "light": [330.0, 1.1, look["light"], 0.9]})


# 0..1: is there dark enough under t's near edge for its light to be drawn in?
func seen(t: Vector2i, side: String) -> float:
	var key := [t, side]
	if not rooms.has(key):
		rooms[key] = clampf((room(t, side) - 14.0) / 62.0, 0.0, 1.0)
	return rooms[key]


# How many px of dark show under t's near edge before the next wall's crown stands in front of it (this light is drawn over the
# actors, so over a thin rock it would lie on the wall's top).
func room(t: Vector2i, side: String) -> float:
	var least := 999.0
	for a: float in [-0.45, 0.0, 0.45]:
		var from := Vector2(t) + (Vector2(a, 0.55) if side == "x" else Vector2(0.55, a))
		for k in range(1, 15):
			var q := from + Vector2.ONE * (k * 0.25)
			if game.world.ground_at(Vector2i(q.round())) >= 0:
				least = minf(least, k * 0.25 * 64.0 - WALL_PX)
				break
	return least


func halo(t: Vector2i, at: Vector2, size: Vector2, much: float, below: bool) -> void:
	quad(t, Rect2(at - size * 0.5, size), cells["halo"], (look["under"] as Color) * much, below)


func quad(t: Vector2i, r: Rect2, c: Array, col: Color, below: bool, flip := false) -> void:
	lay(t, r, c, 1, 1, [col, col, col, col], below, flip)


# A piece whose light changes along it and down it: `cols` its light at the top and the foot of COLS + 1 places along it.
func sheet_of(t: Vector2i, r: Rect2, c: Array, cols: Array, much: float, below: bool, flip: bool) -> void:
	var at := []
	for k in 2:
		for q: Array in cols:
			at.append((look["under"] as Color) * float(q[k]) * much)
	lay(t, r, c, cols.size() - 1, 1, at, below, flip)


# A grid of `wide` by `high` cells of the piece `c` into its sector's mesh, a colour at each of its points.
func lay(t: Vector2i, r: Rect2, c: Array, wide: int, high: int, at: Array, below: bool, flip: bool) -> void:
	var s: Vector2i = game.world.sector_of(t)
	if not due.has(s):
		due[s] = []
		for _k in 2:
			due[s].append_array([PackedVector2Array(), PackedVector2Array(), PackedColorArray(), PackedInt32Array()])
	var k := 4 if below else 0
	var first: int = due[s][k].size()
	var size := sheet.get_size()
	for j in high + 1:
		for i in wide + 1:
			var q := Vector2(float(i) / wide, float(j) / high)
			var col: Color = at[j * (wide + 1) + i]
			col.a = 1.0
			due[s][k].append(r.position + r.size * q)
			due[s][k + 1].append((Vector2(c[0], c[1]) + Vector2(c[2], c[3]) * Vector2(1.0 - q.x if flip else q.x, q.y)) / size)
			due[s][k + 2].append(col)
	for j in high:
		for i in wide:
			var p := first + j * (wide + 1) + i
			due[s][k + 3].append_array(PackedInt32Array([p, p + 1, p + wide + 2, p, p + wide + 2, p + wide + 1]))


# A sector's light, once everything on it stands (world.gd build_sector).
func build(s: Vector2i) -> void:
	if not due.has(s):
		return
	var d: Array = due[s]
	due.erase(s)
	for k: int in [0, 4]:
		if d[k].is_empty():
			continue
		var arrays := []
		arrays.resize(Mesh.ARRAY_MAX)
		arrays[Mesh.ARRAY_VERTEX] = d[k]
		arrays[Mesh.ARRAY_TEX_UV] = d[k + 1]
		arrays[Mesh.ARRAY_COLOR] = d[k + 2]
		arrays[Mesh.ARRAY_INDEX] = d[k + 3]
		var m := ArrayMesh.new()
		m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
		var node := MeshInstance2D.new()
		node.mesh = m
		node.texture = sheet
		node.material = mat
		(over if k == 0 else game.laid_root).add_child(node)
		game.world.keep(node)
