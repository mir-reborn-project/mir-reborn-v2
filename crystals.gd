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
const RICH_CHANCE := 0.6      # share of a rich place's wall tiles that may hold one (the floor's own "torch_chance" elsewhere)
const RICH_GAP := 3           # tiles between two there (4 elsewhere)
const HANG := [0.14, 3]       # under an edge: the share of its tiles with a cluster, and how far it keeps from the next
const HANG_RICH := [0.55, 1]
const REACH := 4              # tiles along an edge a cluster lights
const FAINT := 0.22           # the light under an edge with no cluster near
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
var due := {}                 # sector -> [verts, uvs, colours] over the pass, then the same under the actors (a chasm's faces)
var hung := {}                # [tile, side] -> bool, as asked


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
	rich.clear()
	all_rich = game.map_def.has("boss_respawn")
	if look.is_empty():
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
	return maxf(RICH_CHANCE, floors_own) if not look.is_empty() and is_rich(t) else floors_own


func gap(t: Vector2i) -> int:
	return RICH_GAP if not look.is_empty() and is_rich(t) else 4


# The light's slow breathing, as the shader's: a wave passing over the floor.
func breath(at: Vector2, now: float) -> float:
	return 0.9 + 0.1 * sin(now * 0.9 + at.x * 0.006 + at.y * 0.009)


# A crystal on wall tile t's face (world.gd place_torch): `at` the face's foot, `outward` the way it looks.
func on_wall(t: Vector2i, at: Vector2, outward: Vector2) -> void:
	var r: float = game.tile_rand(t + Vector2i(5, 71))
	var great := r < (0.6 if is_rich(t) else 0.25)
	var c: Array = cells["%s_%d_%d" % ["vein" if great else "wall", 0 if outward.x < 0.0 else 1, int(r * 97.0) % (2 if great else 3)]]
	var spr := Sprite2D.new()
	spr.texture = sheet
	spr.region_enabled = true
	spr.region_rect = Rect2(c[0], c[1], c[2], c[3])
	spr.centered = false
	spr.position = at + outward * 5.0
	spr.offset = -Vector2(c[4], c[5])
	spr.modulate = look["tint"]
	game.actors.add_child(spr)
	game.world.keep(spr)
	var heart := Vector2(0, -34.0 if great else -52.0) + outward * 12.0
	Air.motes(spr, heart, look["light"])
	game.torches.append({"tile": t, "pos": spr.position + heart, "phase": r * TAU,
		"light": [370.0 if great else 310.0, 1.1 if great else 0.95, look["light"], 0.6 if great else 0.5]})
	halo(t, spr.position + heart, Vector2(210, 190) if great else Vector2(150, 140), 0.3, false)


# Does edge tile t hold a cluster under its near edge (side "x": the void at +y, "y": at +x)? Its own number is under the share
# and the lowest of its neighbours' along the edge, so two never crowd.
func hangs(t: Vector2i, side: String) -> bool:
	var key := [t, side]
	if hung.has(key):
		return hung[key]
	var by := Vector2i(1, 0) if side == "x" else Vector2i(0, 1)
	var rule: Array = HANG_RICH if is_rich(t) else HANG
	var salt := Vector2i(43, 11) if side == "x" else Vector2i(17, 59)
	var r: float = game.tile_rand(t + salt)
	var yes: bool = r < float(rule[0]) and is_edge(t, side)
	for d in range(1, int(rule[1]) + 1):
		yes = yes and not (is_edge(t + by * d, side) and game.tile_rand(t + by * d + salt) < r) and not (is_edge(t - by * d, side) and game.tile_rand(t - by * d + salt) < r)
	hung[key] = yes
	return yes


func is_edge(t: Vector2i, side: String) -> bool:
	return game.world.ground_at(t) >= 0 and game.world.ground_at(t + (Vector2i(0, 1) if side == "x" else Vector2i(1, 0))) < 0


# The light under floor tile t's near edge (world.gd build_decor): `lip` the broken edge it drew ("lip_x_2", "drop_y_0").
func under(t: Vector2i, side: String, lip: String) -> void:
	if look.is_empty():
		return
	var by := Vector2i(1, 0) if side == "x" else Vector2i(0, 1)
	var seen := clampf((room(t, side) - 14.0) / 62.0, 0.0, 1.0)
	if seen <= 0.0:
		return
	var much := FAINT
	for d in range(-REACH, REACH + 1):
		if hangs(t + by * d, side):
			much += 0.95 * pow(1.0 - absf(d) / (REACH + 0.5), 1.6)
	much = minf(much, 1.35) * seen
	var at: Vector2 = game.grid_to_screen(Vector2(t) + (Vector2(0, 0.5) if side == "x" else Vector2(0.5, 0)))
	var chasm := lip.begins_with("drop_")
	var col: Color = look["under"]
	put(t, lip.replace("lip_", "under_"), at, col * much, chasm)
	halo(t, at + Vector2(0, 40.0 if not chasm else 80.0), Vector2(230, 130), 0.17 * much, false)
	if seen > 0.7 and hangs(t, side):
		put(t, "hang_%s_%d" % [side, int(game.tile_rand(t + Vector2i(3, 29)) * 3.0) % 3], at, look["tint"], chasm)
		halo(t, at + Vector2(0, 26), Vector2(130, 110), 0.34, false)
		if chasm:      # under the actors, so in the dark of the pass: a light of its own
			game.torches.append({"tile": t, "pos": at + Vector2(0, 40), "phase": 0.0, "light": [330.0, 1.1, look["light"], 0.9]})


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


func put(t: Vector2i, piece: String, at: Vector2, col: Color, below: bool) -> void:
	var c: Array = cells[piece]
	quad(t, Rect2(at - Vector2(c[4], c[5]), Vector2(c[2], c[3])), c, col, below)


func quad(t: Vector2i, r: Rect2, c: Array, col: Color, below: bool) -> void:
	var s: Vector2i = game.world.sector_of(t)
	if not due.has(s):
		due[s] = [PackedVector2Array(), PackedVector2Array(), PackedColorArray(), PackedVector2Array(), PackedVector2Array(), PackedColorArray()]
	var k := 3 if below else 0
	var uv := Rect2(Vector2(c[0], c[1]) / sheet.get_size(), Vector2(c[2], c[3]) / sheet.get_size())
	col.a = 1.0
	for q: Vector2 in [Vector2(0, 0), Vector2(1, 0), Vector2(1, 1), Vector2(0, 0), Vector2(1, 1), Vector2(0, 1)]:
		due[s][k].append(r.position + r.size * q)
		due[s][k + 1].append(uv.position + uv.size * q)
		due[s][k + 2].append(col)


# A sector's light, once everything on it stands (world.gd build_sector).
func build(s: Vector2i) -> void:
	if not due.has(s):
		return
	var d: Array = due[s]
	due.erase(s)
	for k: int in [0, 3]:
		if d[k].is_empty():
			continue
		var arrays := []
		arrays.resize(Mesh.ARRAY_MAX)
		arrays[Mesh.ARRAY_VERTEX] = d[k]
		arrays[Mesh.ARRAY_TEX_UV] = d[k + 1]
		arrays[Mesh.ARRAY_COLOR] = d[k + 2]
		var m := ArrayMesh.new()
		m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
		var node := MeshInstance2D.new()
		node.mesh = m
		node.texture = sheet
		node.material = mat
		(over if k == 0 else game.laid_root).add_child(node)
		game.world.keep(node)
