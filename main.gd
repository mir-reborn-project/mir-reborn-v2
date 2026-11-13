extends Node2D

const VERSION := "v0.0.1"
const TILE_W := 96
const TILE_H := 64
const STEP_TIME := 0.18
const WALL_H := 44.0

const GROUND_DROP := 4.0
const IDLE_FPS := 12.0
const RUN_FPS := 30.0
const ATTACK_FPS := 30.0
const DEATH_FPS := 20.0
const APPEAR_FPS := 24.0
const FEET_TABLE := {}

const SETS := {
	"hero": {"dir": "hero_sprites", "pattern": "%s_Sword_Body_%s.png", "frame": 180, "fallback_feet": 142},
	"fox": {"dir": "fox_sprites", "pattern": "%s_Body_%s.png", "frame": 256, "fallback_feet": 174},
}

const Maps := preload("res://data/maps.gd")
const MonsterTypes := preload("res://data/monster_types.gd")
const Items := preload("res://data/items.gd")
const Inventory := preload("res://inventory.gd")
const InventoryUI := preload("res://inventory_ui.gd")

# Placeholder numbers: tune by playing
const HERO_MAX_HP := 80
const HERO_DMG_MIN := 4
const HERO_DMG_MAX := 8
const HERO_RESPAWN := 3.0
const REGEN_DELAY := 4.0      # seconds without taking damage before regen starts
const REGEN_RATE := 6.0       # HP per second once regenerating
const POTIONS_MAX := 5
const POTION_HEAL := 25
const POTION_COOLDOWN := 1.5
const CORPSE_TIME := 2.5
const LEASH := 10             # tiles a monster will chase from home before giving up

const BOSS_CAST_TIME := 1.6
const BOSS_FIRST_CAST := 5.0
const BOSS_CAST_GAP := 9.0
const BOSS_CAST_GAP_ENRAGED := 6.0
const BOSS_SLAM_DMG := 20
const BOSS_FIREFALL_DMG := 16
const FLOOR_SPAN := 8.0     # floor.png covers 8x8 tiles
const TOP_SPAN := 4.0       # wall_top.png covers 4x4 tiles
const SIDE_SPAN := 4.0      # wall_side.png covers 4 tiles along a wall run
const MAX_LIGHTS := 24      # must match lighting.gdshader
const DOOR_H := 100.0       # height of timber doorway frames
const WALL_ALT_CHANCE := 0.3  # share of wall blocks using wall_side_1.png
const LABEL_RANGE := 7      # tiles within which ground loot shows its name
const LightingShader := preload("res://lighting.gdshader")

const BOSS_ENRAGE_SPEED := 0.7  # attack interval multiplier when enraged


# One raised isometric block, y-sorted with the actors so walls hide what is behind them.
class WallBlock extends Node2D:
	var tile := Vector2i.ZERO
	var top_tex: Texture2D
	var side_tex: Texture2D
	var tint := Color.WHITE

	func _draw() -> void:
		var hw := TILE_W * 0.5
		var hh := TILE_H * 0.5
		var up := Vector2(0, -WALL_H)
		var n := Vector2(0, -hh)
		var e := Vector2(hw, 0)
		var s := Vector2(0, hh)
		var w := Vector2(-hw, 0)
		var x := float(tile.x)
		var y := float(tile.y)
		# Side UVs follow the wall run, so bricks continue from block to block.
		var lu := PackedVector2Array([
			Vector2(x / SIDE_SPAN, 0), Vector2((x + 1) / SIDE_SPAN, 0),
			Vector2((x + 1) / SIDE_SPAN, 1), Vector2(x / SIDE_SPAN, 1)])
		var ru := PackedVector2Array([
			Vector2(-y / SIDE_SPAN, 0), Vector2((1 - y) / SIDE_SPAN, 0),
			Vector2((1 - y) / SIDE_SPAN, 1), Vector2(-y / SIDE_SPAN, 1)])
		var tu := PackedVector2Array([
			Vector2(x - 0.5, y - 0.5) / TOP_SPAN, Vector2(x + 0.5, y - 0.5) / TOP_SPAN,
			Vector2(x + 0.5, y + 0.5) / TOP_SPAN, Vector2(x - 0.5, y + 0.5) / TOP_SPAN])
		draw_polygon(PackedVector2Array([w + up, s + up, s, w]), PackedColorArray([tint * Color(0.82, 0.82, 0.82)]), lu, side_tex)
		draw_polygon(PackedVector2Array([s + up, e + up, e, s]), PackedColorArray([tint * Color(0.6, 0.6, 0.6)]), ru, side_tex)
		var top := PackedVector2Array([n + up, e + up, s + up, w + up])
		draw_polygon(top, PackedColorArray([tint]), tu, top_tex)
		top.append(top[0])
		draw_polyline(top, Color(0, 0, 0, 0.45), 1.0)


# A flickering torch on a wall face. Lights come from update_lights().
class Torch extends Node2D:
	var outward := Vector2.ZERO
	var phase := 0.0

	func _process(_delta: float) -> void:
		queue_redraw()

	func flame(at: Vector2, w: float, h: float, sway: float, c: Color) -> void:
		draw_colored_polygon(PackedVector2Array([
			at + Vector2(-w * 0.5, 0), at + Vector2(-w * 0.4 + sway * 0.5, -h * 0.45),
			at + Vector2(sway, -h), at + Vector2(w * 0.4 + sway * 0.5, -h * 0.45),
			at + Vector2(w * 0.5, 0), at + Vector2(0, w * 0.3)]), c)

	func _draw() -> void:
		var t := Time.get_ticks_msec() / 1000.0
		var base := Vector2(0, -WALL_H * 0.55)
		var tip := base + outward * 7 + Vector2(0, -12)
		draw_rect(Rect2(base + Vector2(-4, -2), Vector2(8, 10)), Color(0.1, 0.09, 0.08))
		draw_line(base + Vector2(0, 4), tip, Color(0.3, 0.2, 0.12), 4.0)
		var f := 1.0 + 0.15 * sin(t * 13.0 + phase) + 0.1 * sin(t * 7.3 + phase * 2.0)
		var sway := 2.5 * sin(t * 5.0 + phase)
		draw_circle(tip + Vector2(0, -6), 18 * f, Color(1.0, 0.5, 0.1, 0.16))
		flame(tip, 12 * f, 24 * f, sway, Color(1.0, 0.42, 0.08))
		flame(tip, 8 * f, 16 * f, sway * 0.7, Color(1.0, 0.72, 0.22))
		flame(tip, 4 * f, 9 * f, sway * 0.4, Color(1.0, 0.95, 0.7))


# Upright timber of a doorway frame.
class DoorPost extends Node2D:
	var wood: Texture2D

	func _draw() -> void:
		var w := 7.0
		var pts := PackedVector2Array([Vector2(-w, 0), Vector2(w, 0), Vector2(w, -DOOR_H), Vector2(-w, -DOOR_H)])
		var uv := PackedVector2Array([Vector2(0, DOOR_H / 128.0), Vector2(1, DOOR_H / 128.0), Vector2(1, 0), Vector2(0, 0)])
		draw_polygon(pts, PackedColorArray([Color(0.9, 0.9, 0.9)]), uv, wood)
		pts.append(pts[0])
		draw_polyline(pts, Color(0.08, 0.05, 0.03), 1.5)
		draw_rect(Rect2(Vector2(-w - 2, -DOOR_H - 6), Vector2(w * 2 + 4, 8)), Color(0.18, 0.12, 0.08))


# Cross beam of a doorway frame, from a to b (local), at the top of the posts.
class DoorBeam extends Node2D:
	var wood: Texture2D
	var a := Vector2.ZERO
	var b := Vector2.ZERO

	func _draw() -> void:
		var up := Vector2(0, -DOOR_H)
		var th := Vector2(0, 12)
		var pts := PackedVector2Array([a + up, b + up, b + up + th, a + up + th])
		var l := a.distance_to(b) / 128.0
		var uv := PackedVector2Array([Vector2(0, 0), Vector2(0, l), Vector2(1, l), Vector2(1, 0)])
		draw_polygon(pts, PackedColorArray([Color(0.75, 0.75, 0.75)]), uv, wood)
		pts.append(pts[0])
		draw_polyline(pts, Color(0.08, 0.05, 0.03), 1.5)


var map_id := ""
var map_def: Dictionary = {}
var map_w := 0
var map_h := 0
var astar: AStarGrid2D
var floor_tiles: Array[Vector2i] = []
var markers := {}
var portals: Array = []
var cleared := false
var wall_nodes: Array = []   # walls and props, freed on map change
var torches: Array = []
var ground_items: Array = []
var item_icons := {}
var last_pickup_tile := Vector2i(-1, -1)
var inv = Inventory.new()
var bag_ui: Control
var bag_button: Button
var theme := {}
var decals: Array = []
var glows: Array = []
var light_rect: ColorRect
var light_mat: ShaderMaterial

var player := Vector2i.ZERO
var target := Vector2i.ZERO
var moving := false
var draw_grid := Vector2.ZERO
var camera: Camera2D
var actors: Node2D
var overlay: Node2D
var hero: Sprite2D
var hp_label: Label
var title_label: Label
var banner: Label
var banner_t := 0.0
var boss_panel: Control
var boss_name: Label
var boss_fill: ColorRect
var potion_button: Button
var facing := "180"
var anim := "Idle"
var anim_time := 0.0
var tex_cache := {}

var hero_hp := HERO_MAX_HP
var hero_dead := false
var dead_time := 0.0
var since_hit := 99.0
var regen_acc := 0.0
var potion_cd := 0.0
var attacking := false
var attack_hit_done := false
var attack_target = null
var monsters: Array = []
var floaters: Array = []
var flashes: Array = []


# ---------------------------------------------------------------- helpers

func grid_to_screen(g: Vector2) -> Vector2:
	return Vector2((g.x - g.y) * TILE_W * 0.5, (g.x + g.y) * TILE_H * 0.5)


func screen_to_grid(p: Vector2) -> Vector2i:
	var gx := (p.x / (TILE_W * 0.5) + p.y / (TILE_H * 0.5)) * 0.5
	var gy := (p.y / (TILE_H * 0.5) - p.x / (TILE_W * 0.5)) * 0.5
	return Vector2i(roundi(gx), roundi(gy))


func cheb(d: Vector2i) -> int:
	return maxi(absi(d.x), absi(d.y))


func dir_name(step: Vector2i) -> String:
	var v := grid_to_screen(Vector2(step))
	var ang := rad_to_deg(atan2(v.x, -v.y))
	var idx := roundi(ang / 45.0)
	return "%03d" % (posmod(idx, 8) * 45)


func dir_file(set_id: String, dir: String) -> String:
	if set_id == "fox" and dir == "000":
		return "0"
	return dir


func get_tex(set_id: String, a: String, dir: String) -> Texture2D:
	var ds := dir_file(set_id, dir)
	var key := set_id + "_" + a + "_" + ds
	if not tex_cache.has(key):
		var pat: String = SETS[set_id]["pattern"]
		var path := "res://%s/%s" % [SETS[set_id]["dir"], pat % [a, ds]]
		tex_cache[key] = load(path) if ResourceLoader.exists(path) else null
	return tex_cache[key]


func foot_row(set_id: String, a: String, dir: String, frame: int) -> float:
	var pat: String = SETS[set_id]["pattern"]
	var key := pat % [a, dir_file(set_id, dir)]
	if FEET_TABLE.has(key):
		var v = FEET_TABLE[key]
		if v is Array:
			return float(v[clampi(frame, 0, v.size() - 1)])
		return float(v)
	return float(SETS[set_id]["fallback_feet"])


# Shows the right frame of a sheet. Returns progress (1.0 = one full pass).
func show_frame(spr: Sprite2D, set_id: String, a: String, dir: String, t: float, fps: float, loop: bool) -> float:
	var tex := get_tex(set_id, a, dir)
	if tex == null:
		spr.visible = false
		return t * fps / 16.0  # keep timing-driven logic working without sprites
	var fs: int = SETS[set_id]["frame"]
	spr.visible = true
	spr.texture = tex
	var cols := tex.get_width() / fs
	var rows := tex.get_height() / fs
	if spr.hframes != cols:
		spr.hframes = cols
	if spr.vframes != rows:
		spr.vframes = rows
	var total := cols * rows
	var f := int(t * fps)
	var progress := float(f) / total
	if loop:
		f = f % total
	else:
		f = mini(f, total - 1)
	spr.frame = f
	spr.offset = Vector2(0.0, fs * 0.5 - foot_row(set_id, a, dir, f))
	return progress


func is_solid(t: Vector2i) -> bool:
	if t.x < 0 or t.y < 0 or t.x >= map_w or t.y >= map_h:
		return true
	return astar.is_point_solid(t)


func tile_free(t: Vector2i) -> bool:
	if is_solid(t) or t == player:
		return false
	for m: Dictionary in monsters:
		if m["alive"] and m["pos"] == t:
			return false
	return true


# A* path that treats other actors as obstacles (except the two ends).
func path_to(from: Vector2i, to: Vector2i) -> Array[Vector2i]:
	var blocked: Array[Vector2i] = []
	var occupied: Array[Vector2i] = [player]
	for m: Dictionary in monsters:
		if m["alive"]:
			occupied.append(m["pos"])
	for p in occupied:
		if p != from and p != to and not astar.is_point_solid(p):
			astar.set_point_solid(p, true)
			blocked.append(p)
	var path := astar.get_id_path(from, to, true)
	for p in blocked:
		astar.set_point_solid(p, false)
	return path


func add_floater(pos: Vector2, text: String, col: Color) -> void:
	floaters.append({"pos": pos, "text": text, "col": col, "age": 0.0})


func show_banner(text: String) -> void:
	banner.text = text
	banner_t = 2.5


func tile_rand(t: Vector2i) -> float:
	return fposmod(sin(t.x * 12.9898 + t.y * 78.233) * 43758.5453, 1.0)


func pick(list: Array, rng: RandomNumberGenerator):
	return list[rng.randi() % list.size()]


func try_tex(path: String) -> Texture2D:
	return load(path) if ResourceLoader.exists(path) else null


# Textures for a map theme live in res://tiles/<theme>/ (see tools/gen_tiles.py).
func load_theme(theme_id: String) -> void:
	var dir := "res://tiles/%s/" % theme_id
	theme = {
		"floor": try_tex(dir + "floor.png"), "top": try_tex(dir + "wall_top.png"),
		"side": try_tex(dir + "wall_side.png"), "side_alt": try_tex(dir + "wall_side_1.png"),
		"wood": try_tex(dir + "wood.png"), "decals": [], "glows": [],
	}
	var files := Array(ResourceLoader.list_directory(dir))
	files.sort()
	for f: String in files:
		if not f.ends_with(".png"):
			continue
		if f.begins_with("decal_"):
			theme["decals"].append(load(dir + f))
		elif f.begins_with("glow_"):
			theme["glows"].append(load(dir + f))


# ---------------------------------------------------------------- setup

func _ready() -> void:
	RenderingServer.set_default_clear_color(Color(0.03, 0.025, 0.025))
	texture_repeat = CanvasItem.TEXTURE_REPEAT_ENABLED  # floor textures wrap across tiles
	camera = Camera2D.new()
	add_child(camera)
	camera.make_current()
	actors = Node2D.new()
	actors.y_sort_enabled = true
	actors.texture_repeat = CanvasItem.TEXTURE_REPEAT_DISABLED  # sprite sheets must not wrap
	add_child(actors)
	hero = Sprite2D.new()
	hero.visible = false
	actors.add_child(hero)
	# Darkness and lights: one full-screen pass multiplied over the world.
	var light_layer := CanvasLayer.new()
	light_layer.layer = 1
	add_child(light_layer)
	light_rect = ColorRect.new()
	light_rect.set_anchors_preset(Control.PRESET_FULL_RECT)
	light_rect.mouse_filter = Control.MOUSE_FILTER_IGNORE
	light_mat = ShaderMaterial.new()
	light_mat.shader = LightingShader
	light_rect.material = light_mat
	light_layer.add_child(light_rect)
	# HP bars and damage numbers: above sprites and darkness, but still in world space
	var overlay_layer := CanvasLayer.new()
	overlay_layer.layer = 2
	overlay_layer.follow_viewport_enabled = true
	add_child(overlay_layer)
	overlay = Node2D.new()
	overlay_layer.add_child(overlay)
	overlay.draw.connect(_draw_overlay)
	inv.load_save()
	inv.changed.connect(func(): hero_hp = mini(hero_hp, max_hp()))
	hero_hp = max_hp()
	build_ui()
	load_map("field", "S")


func make_label(pos: Vector2, size: int) -> Label:
	var l := Label.new()
	l.position = pos
	l.add_theme_font_size_override("font_size", size)
	l.add_theme_color_override("font_outline_color", Color.BLACK)
	l.add_theme_constant_override("outline_size", 6)
	return l


func build_ui() -> void:
	var layer := CanvasLayer.new()
	layer.layer = 10
	add_child(layer)
	title_label = make_label(Vector2(12, 8), 28)
	layer.add_child(title_label)
	hp_label = make_label(Vector2(12, 46), 28)
	layer.add_child(hp_label)

	banner = make_label(Vector2(0, 150), 40)
	banner.size = Vector2(1280, 60)
	banner.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	layer.add_child(banner)

	boss_panel = Control.new()
	boss_panel.position = Vector2(340, 70)
	boss_panel.visible = false
	layer.add_child(boss_panel)
	boss_name = make_label(Vector2(0, 0), 26)
	boss_name.size = Vector2(600, 34)
	boss_name.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	boss_panel.add_child(boss_name)
	var bg := ColorRect.new()
	bg.color = Color(0.08, 0.05, 0.05, 0.85)
	bg.position = Vector2(0, 38)
	bg.size = Vector2(600, 18)
	boss_panel.add_child(bg)
	boss_fill = ColorRect.new()
	boss_fill.color = Color(0.85, 0.3, 0.1)
	boss_fill.position = Vector2(2, 40)
	boss_fill.size = Vector2(596, 14)
	boss_panel.add_child(boss_fill)

	potion_button = Button.new()
	potion_button.position = Vector2(1090, 610)
	potion_button.size = Vector2(170, 90)
	potion_button.add_theme_font_size_override("font_size", 26)
	potion_button.focus_mode = Control.FOCUS_NONE
	potion_button.pressed.connect(drink_potion)
	layer.add_child(potion_button)

	bag_button = Button.new()
	bag_button.position = Vector2(905, 610)
	bag_button.size = Vector2(170, 90)
	bag_button.add_theme_font_size_override("font_size", 26)
	bag_button.focus_mode = Control.FOCUS_NONE
	bag_button.text = "Bag"
	bag_button.pressed.connect(toggle_bag)
	layer.add_child(bag_button)

	bag_ui = InventoryUI.new()
	bag_ui.visible = false
	layer.add_child(bag_ui)
	bag_ui.setup(inv, stats_text)
	bag_ui.drop_requested.connect(func(id: String) -> void:
		ground_items.append({"tile": player, "id": id, "gold": 0, "age": 0.0})
		last_pickup_tile = player)


func toggle_bag() -> void:
	bag_ui.visible = not bag_ui.visible
	if bag_ui.visible:
		bag_ui.refresh()


func stats_text() -> String:
	var d: Vector2i = inv.bonus_dmg()
	return "HP %d / %d    Damage %d-%d    Regen %.1f/s" % [
		hero_hp, max_hp(), HERO_DMG_MIN + d.x, HERO_DMG_MAX + d.y, inv.bonus_regen()]


func max_hp() -> int:
	return HERO_MAX_HP + inv.bonus_hp()


func load_map(id: String, at: String) -> void:
	for m: Dictionary in monsters:
		(m["spr"] as Node).queue_free()
	monsters.clear()
	for w: Node in wall_nodes:
		w.queue_free()
	wall_nodes.clear()
	floaters.clear()
	flashes.clear()
	attack_target = null
	attacking = false

	map_id = id
	map_def = Maps.MAPS[id]
	load_theme(map_def.get("theme", id))
	decals.clear()
	glows.clear()
	var rng := RandomNumberGenerator.new()
	rng.seed = hash(id)  # same clutter every visit
	var decal_chance: float = map_def.get("decal_chance", 0.0)
	var glow_chance: float = map_def.get("glow_chance", 0.0)
	var rows: Array = map_def["rows"]
	map_h = rows.size()
	map_w = 0
	for r: String in rows:
		map_w = maxi(map_w, r.length())
	astar = AStarGrid2D.new()
	astar.region = Rect2i(0, 0, map_w, map_h)
	astar.diagonal_mode = AStarGrid2D.DIAGONAL_MODE_ONLY_IF_NO_OBSTACLES
	astar.default_compute_heuristic = AStarGrid2D.HEURISTIC_OCTILE
	astar.default_estimate_heuristic = AStarGrid2D.HEURISTIC_OCTILE
	astar.update()

	floor_tiles.clear()
	torches.clear()
	var door_tiles := {}
	markers.clear()
	portals.clear()
	cleared = false
	var spawns: Dictionary = map_def.get("spawns", {})
	var pdefs: Dictionary = map_def.get("portals", {})
	for y in map_h:
		var row: String = rows[y]
		for x in map_w:
			var ch := row[x] if x < row.length() else " "
			var t := Vector2i(x, y)
			if ch == "#" or ch == " ":
				astar.set_point_solid(t, true)
				continue
			floor_tiles.append(t)
			if ch != ".":
				markers[ch] = t
			var roll := rng.randf()
			if not pdefs.has(ch):
				if (ch == "*" or roll < glow_chance) and not theme["glows"].is_empty():
					glows.append({"tile": t, "tex": pick(theme["glows"], rng), "phase": rng.randf() * TAU, "vent": ch == "*"})
				elif roll < glow_chance + decal_chance and not theme["decals"].is_empty():
					decals.append({"tile": t, "tex": pick(theme["decals"], rng),
						"off": Vector2(rng.randf_range(-12, 12), rng.randf_range(-6, 6)),
						"flip": rng.randf() < 0.5})
			if ch == "d":
				door_tiles[t] = true
			if spawns.has(ch):
				spawn_monster(spawns[ch], t)
			if pdefs.has(ch):
				var p: Dictionary = (pdefs[ch] as Dictionary).duplicate()
				p["tile"] = t
				portals.append(p)

	# Only build walls that touch floor; the rest stays as dark void.
	for y in map_h:
		for x in map_w:
			var t := Vector2i(x, y)
			if not astar.is_point_solid(t):
				continue
			var touches := false
			for dy in range(-1, 2):
				for dx in range(-1, 2):
					var n := t + Vector2i(dx, dy)
					if not is_solid(n):
						touches = true
			if touches:
				var wb := WallBlock.new()
				wb.tile = t
				wb.top_tex = theme["top"]
				wb.side_tex = theme["side"]
				if theme["side_alt"] != null and tile_rand(t + Vector2i(7, 3)) < WALL_ALT_CHANCE:
					wb.side_tex = theme["side_alt"]
				var v := 0.9 + 0.12 * tile_rand(t)
				wb.tint = Color(v, v, v) if theme["side"] != null else (map_def["wall"] as Color)
				wb.texture_repeat = CanvasItem.TEXTURE_REPEAT_ENABLED
				wb.position = grid_to_screen(Vector2(t))
				actors.add_child(wb)
				wall_nodes.append(wb)
				place_torch(t)
	for t: Vector2i in door_tiles:
		build_door(t, door_tiles)

	player = markers.get(at, markers["S"])
	target = player
	draw_grid = Vector2(player)
	moving = false
	ground_items.clear()
	last_pickup_tile = player
	refill_potions()
	title_label.text = "Mir Reborn %s  —  %s" % [VERSION, map_def["name"]]
	show_banner(map_def["name"])


# Torches go on wall faces that look onto floor, spaced out, on maps with "torch_chance".
func place_torch(t: Vector2i) -> void:
	var chance: float = map_def.get("torch_chance", 0.0)
	if chance <= 0.0 or tile_rand(t + Vector2i(31, 17)) >= chance:
		return
	var faces: Array = []
	if not is_solid(t + Vector2i(0, 1)):
		faces.append([Vector2(-24, 16), Vector2(-0.83, 0.55)])   # left face, looks down-left
	if not is_solid(t + Vector2i(1, 0)):
		faces.append([Vector2(24, 16), Vector2(0.83, 0.55)])     # right face, looks down-right
	if faces.is_empty():
		return
	for other: Dictionary in torches:
		if cheb(other["tile"] - t) < 4:
			return
	var face: Array = faces[0] if faces.size() == 1 or tile_rand(t) < 0.5 else faces[1]
	var torch := Torch.new()
	torch.position = grid_to_screen(Vector2(t)) + face[0]
	torch.outward = face[1]
	torch.phase = tile_rand(t) * TAU
	actors.add_child(torch)
	wall_nodes.append(torch)
	torches.append({"tile": t, "pos": torch.position + Vector2(0, -WALL_H * 0.55 - 20), "phase": torch.phase})


# Timber frame across a doorway: a beam over each 'd' tile, posts where the opening meets wall.
func build_door(t: Vector2i, doors: Dictionary) -> void:
	var wood: Texture2D = theme["wood"]
	var blocks := func(n: Vector2i) -> bool: return is_solid(n) or doors.has(n)
	var axis := Vector2i(1, 0) if blocks.call(t + Vector2i(1, 0)) and blocks.call(t - Vector2i(1, 0)) else Vector2i(0, 1)
	var a := Vector2(t) - Vector2(axis) * 0.5
	var b := Vector2(t) + Vector2(axis) * 0.5
	var beam := DoorBeam.new()
	beam.wood = wood
	beam.position = grid_to_screen(Vector2(t)) + Vector2(0, -2)
	beam.a = grid_to_screen(a) - beam.position
	beam.b = grid_to_screen(b) - beam.position
	beam.texture_repeat = CanvasItem.TEXTURE_REPEAT_ENABLED
	actors.add_child(beam)
	wall_nodes.append(beam)
	for end: Array in [[a, t - axis], [b, t + axis]]:
		if is_solid(end[1]):
			var post := DoorPost.new()
			post.wood = wood
			post.position = grid_to_screen(end[0])
			post.texture_repeat = CanvasItem.TEXTURE_REPEAT_ENABLED
			actors.add_child(post)
			wall_nodes.append(post)


func spawn_monster(type_id: String, p: Vector2i, summoned := false, appear := false) -> Dictionary:
	var mt: Dictionary = MonsterTypes.TYPES[type_id]
	var spr := Sprite2D.new()
	spr.visible = false
	spr.scale = Vector2.ONE * float(mt["scale"])
	spr.modulate = mt["tint"]
	actors.add_child(spr)
	var m := {
		"type": type_id, "boss": mt.get("boss", false), "summoned": summoned,
		"pos": p, "home": p, "hp": int(mt["hp"]), "alive": true, "remove": false,
		"move_t": 0.0, "atk_t": 0.0, "respawn_t": 0.0, "corpse_t": 0.0,
		"draw": Vector2(p), "speed": 1.0 / float(mt["move"]),
		"spr": spr, "face": "180", "anim": "Idle", "anim_t": 0.0,
		"biting": false, "bite_done": false, "engaged": false, "appearing": appear,
		"cast": null, "cast_cd": BOSS_FIRST_CAST, "next_cast": "slam",
		"called_cubs": false, "enraged": false,
	}
	monsters.append(m)
	return m


# ---------------------------------------------------------------- input

func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventKey and event.pressed and not event.echo:
		if event.keycode == KEY_Q:
			drink_potion()
			return
		if event.keycode == KEY_I or event.keycode == KEY_B:
			toggle_bag()
			return
	if event is InputEventMouseButton and event.pressed and not hero_dead:
		var p := get_global_mouse_position()
		attack_target = null
		var best := INF
		for m: Dictionary in monsters:
			if not m["alive"]:
				continue
			var sc: float = MonsterTypes.TYPES[m["type"]]["scale"]
			var c := grid_to_screen(m["draw"]) + Vector2(0, -40 * sc)
			var d := c.distance_to(p)
			if d < 55.0 * sc and d < best:
				best = d
				attack_target = m
		if attack_target != null:
			var tm: Dictionary = attack_target
			target = tm["pos"]
		else:
			var t := screen_to_grid(p)
			target = Vector2i(clampi(t.x, 0, map_w - 1), clampi(t.y, 0, map_h - 1))


func drink_potion() -> void:
	if hero_dead or inv.potions <= 0 or potion_cd > 0.0 or hero_hp >= max_hp():
		return
	inv.use_potion()
	potion_cd = POTION_COOLDOWN
	var healed := mini(POTION_HEAL, max_hp() - hero_hp)
	hero_hp += healed
	add_floater(grid_to_screen(Vector2(player)) + Vector2(0, -120), "+%d" % healed, Color(0.4, 1.0, 0.4))


# ---------------------------------------------------------------- hero

func start_step(step: Vector2i) -> void:
	last_pickup_tile = Vector2i(-1, -1)
	facing = dir_name(step)
	player += step
	moving = true
	var tw := create_tween()
	tw.tween_property(self, "draw_grid", Vector2(player), STEP_TIME)
	tw.finished.connect(func(): moving = false)


func check_portal() -> void:
	for p: Dictionary in portals:
		if p["tile"] == player and (cleared or not p.get("needs_clear", false)):
			load_map(p["to"], p["at"])
			return


func decide_hero_action() -> void:
	if attack_target != null:
		var m: Dictionary = attack_target
		if not m["alive"]:
			attack_target = null
			target = player
			return
		var d: Vector2i = m["pos"] - player
		if cheb(d) <= 1:
			facing = dir_name(Vector2i(signi(d.x), signi(d.y)))
			attacking = true
			attack_hit_done = false
			anim_time = 0.0
			return
		target = m["pos"]
	pick_up_at(player, false)   # gold is picked up just by walking over it
	if player == target:
		if last_pickup_tile != player:
			last_pickup_tile = player
			pick_up_at(player, true)
		check_portal()
		return
	var path := path_to(player, target)
	if path.size() >= 2 and tile_free(path[1]):
		start_step(path[1] - player)
	else:
		target = player


func hero_hit_monster() -> void:
	if attack_target == null:
		return
	var m: Dictionary = attack_target
	if not m["alive"]:
		return
	var bd: Vector2i = inv.bonus_dmg()
	var dmg := randi_range(HERO_DMG_MIN + bd.x, HERO_DMG_MAX + bd.y)
	m["hp"] -= dmg
	m["engaged"] = true
	add_floater(grid_to_screen(Vector2(m["pos"])) + Vector2(0, -100), "-%d" % dmg, Color(1.0, 0.9, 0.3))
	if m["hp"] <= 0:
		kill_monster(m)
		attack_target = null
		target = player


func damage_hero(dmg: int, col: Color) -> void:
	if hero_dead:
		return
	hero_hp -= dmg
	since_hit = 0.0
	add_floater(grid_to_screen(Vector2(player)) + Vector2(0, -120), "-%d" % dmg, col)
	if hero_hp <= 0:
		hero_hp = 0
		hero_dead = true
		dead_time = 0.0
		attacking = false
		attack_target = null
		target = player
		anim_time = 0.0


func respawn_hero() -> void:
	hero_dead = false
	hero_hp = max_hp()
	refill_potions()
	player = markers["S"]
	target = player
	draw_grid = Vector2(player)
	moving = false
	anim_time = 0.0


func update_hero(delta: float) -> void:
	since_hit += delta
	potion_cd = maxf(0.0, potion_cd - delta)
	var regen: float = inv.bonus_regen() + (REGEN_RATE if since_hit > REGEN_DELAY else 0.0)
	if not hero_dead and hero_hp < max_hp() and regen > 0.0:
		regen_acc += regen * delta
		var whole := int(regen_acc)
		regen_acc -= whole
		hero_hp = mini(max_hp(), hero_hp + whole)
	var anim_name := "Idle"
	if hero_dead:
		anim_name = "Death"
	elif attacking:
		anim_name = "Attack"
	elif moving:
		anim_name = "Run"
	if anim_name != anim:
		anim = anim_name
		anim_time = 0.0
	anim_time += delta
	var fps := IDLE_FPS
	if anim == "Run":
		fps = RUN_FPS
	elif anim == "Attack":
		fps = ATTACK_FPS
	elif anim == "Death":
		fps = DEATH_FPS
	var loop := anim == "Idle" or anim == "Run"
	var prog := show_frame(hero, "hero", anim, facing, anim_time, fps, loop)
	if anim == "Attack":
		if not attack_hit_done and prog >= 0.5:
			attack_hit_done = true
			hero_hit_monster()
		if prog >= 1.0:
			attacking = false
	hero.position = grid_to_screen(draw_grid) + Vector2(0, GROUND_DROP)


# ---------------------------------------------------------------- monsters

func kill_monster(m: Dictionary) -> void:
	var mt: Dictionary = MonsterTypes.TYPES[m["type"]]
	m["alive"] = false
	m["biting"] = false
	m["cast"] = null
	m["engaged"] = false
	m["respawn_t"] = float(mt["respawn"])
	m["corpse_t"] = CORPSE_TIME
	drop_loot(m)
	if m["boss"]:
		cleared = true
		show_banner("%s has fallen! A way out opens." % mt["name"].get_slice(",", 0))


# ---------------------------------------------------------------- loot

func refill_potions() -> void:
	if inv.potions < POTIONS_MAX:
		inv.potions = POTIONS_MAX
		inv.save()


func drop_loot(m: Dictionary) -> void:
	var drops: Array = []
	for e: Dictionary in Items.LOOT.get(m["type"], []):
		if randf() >= float(e["chance"]):
			continue
		if e.has("gold"):
			drops.append({"id": "gold", "gold": randi_range(e["gold"][0], e["gold"][1])})
		elif e.has("item"):
			drops.append({"id": e["item"], "gold": 0})
		elif e.has("one_of"):
			var pool: Array = e["one_of"]
			drops.append({"id": pool[randi() % pool.size()], "gold": 0})
	var spots := drop_spots(m["pos"], drops.size())
	for i in drops.size():
		var d: Dictionary = drops[i]
		d["tile"] = spots[i]
		d["age"] = 0.0
		ground_items.append(d)


# Free floor tiles near centre, closest first, one item per tile where possible.
func drop_spots(centre: Vector2i, n: int) -> Array[Vector2i]:
	var out: Array[Vector2i] = []
	for r in range(0, 4):
		for dy in range(-r, r + 1):
			for dx in range(-r, r + 1):
				if out.size() >= n or maxi(absi(dx), absi(dy)) != r:
					continue
				var t := centre + Vector2i(dx, dy)
				if is_solid(t) or t == player or t in out or item_at(t):
					continue
				out.append(t)
	while out.size() < n:
		out.append(centre)
	return out


func item_at(t: Vector2i) -> bool:
	for gi: Dictionary in ground_items:
		if gi["tile"] == t:
			return true
	return false


func item_icon(id: String) -> Texture2D:
	if not item_icons.has(id):
		var path := "res://items/%s.png" % id
		item_icons[id] = load(path) if ResourceLoader.exists(path) else null
	return item_icons[id]


func pick_up_at(t: Vector2i, everything: bool) -> void:
	var shown := 0
	var above := grid_to_screen(Vector2(t)) + Vector2(0, -140)
	for i in range(ground_items.size() - 1, -1, -1):
		var gi: Dictionary = ground_items[i]
		if gi["tile"] != t:
			continue
		if gi["id"] == "gold":
			inv.add_gold(gi["gold"])
			add_floater(above + Vector2(0, -26 * shown), "+%d gold" % gi["gold"], Color(1.0, 0.82, 0.35))
		elif not everything:
			continue
		elif inv.add(gi["id"]):
			add_floater(above + Vector2(-40, -26 * shown), Inventory.info(gi["id"])["name"], Inventory.rarity_color(gi["id"]))
		else:
			add_floater(above + Vector2(0, -26 * shown), "Bag full", Color(1.0, 0.5, 0.4))
			shown += 1
			continue
		ground_items.remove_at(i)
		shown += 1


func revive_monster(m: Dictionary) -> void:
	var mt: Dictionary = MonsterTypes.TYPES[m["type"]]
	m["alive"] = true
	m["hp"] = int(mt["hp"])
	m["pos"] = m["home"]
	m["draw"] = Vector2(m["home"])
	m["biting"] = false
	m["atk_t"] = 1.0
	m["appearing"] = true


# Gives up the chase: walk home and heal up. Bosses also reset their fight.
func disengage(m: Dictionary) -> void:
	m["engaged"] = false
	m["hp"] = int(MonsterTypes.TYPES[m["type"]]["hp"])
	if m["boss"]:
		m["cast"] = null
		m["cast_cd"] = BOSS_FIRST_CAST
		m["next_cast"] = "slam"
		m["called_cubs"] = false
		m["enraged"] = false
		(m["spr"] as Sprite2D).modulate = MonsterTypes.TYPES[m["type"]]["tint"]
		for c: Dictionary in monsters:
			if c["summoned"]:
				c["remove"] = true


func monster_bite(m: Dictionary) -> void:
	if hero_dead or cheb(player - m["pos"]) > 1:
		return
	var dmg: Array = MonsterTypes.TYPES[m["type"]]["dmg"]
	damage_hero(randi_range(dmg[0], dmg[1]), Color(1.0, 0.3, 0.3))


func update_monsters(delta: float) -> void:
	for m: Dictionary in monsters:
		var mt: Dictionary = MonsterTypes.TYPES[m["type"]]
		if not m["alive"]:
			m["corpse_t"] -= delta
			m["respawn_t"] -= delta
			if m["summoned"]:
				if m["corpse_t"] <= 0.0:
					m["remove"] = true
			elif map_def.get("respawns", true) and mt["respawn"] >= 0.0 and m["respawn_t"] <= 0.0 and tile_free(m["home"]):
				revive_monster(m)
			update_monster_anim(m, delta)
			continue
		m["draw"] = (m["draw"] as Vector2).move_toward(Vector2(m["pos"]), delta * float(m["speed"]))
		if m["appearing"]:
			update_monster_anim(m, delta)
			continue
		m["move_t"] -= delta
		m["atk_t"] -= delta
		var pos: Vector2i = m["pos"]
		var d: Vector2i = player - pos
		var dist := cheb(d)
		if m["engaged"] and (hero_dead or cheb(pos - m["home"]) > LEASH or dist > int(mt["aggro"]) + 6):
			disengage(m)
		if m["boss"] and update_boss(m, delta):
			update_monster_anim(m, delta)
			continue
		if not hero_dead and dist <= 1:
			m["engaged"] = true
			if m["atk_t"] <= 0.0 and not m["biting"]:
				m["atk_t"] = float(mt["attack"]) * (BOSS_ENRAGE_SPEED if m["enraged"] else 1.0)
				m["biting"] = true
				m["bite_done"] = false
				m["anim_t"] = 0.0
				m["face"] = dir_name(Vector2i(signi(d.x), signi(d.y)))
		elif not m["biting"]:
			if not m["engaged"] and not hero_dead and dist <= int(mt["aggro"]):
				var p := path_to(pos, player)
				if p.size() >= 2 and p.size() - 1 <= int(mt["aggro"]) + 4:
					m["engaged"] = true
			var goal: Vector2i = player if m["engaged"] else m["home"]
			if m["move_t"] <= 0.0 and pos != goal:
				m["move_t"] = float(mt["move"])
				var path := path_to(pos, goal)
				if path.size() >= 2 and tile_free(path[1]):
					var s: Vector2i = path[1] - pos
					m["face"] = dir_name(s)
					m["pos"] = path[1]
					# Diagonal steps are ~1.41 tiles; scale speed so every step takes the same time
					m["speed"] = Vector2(s).length() / float(mt["move"])
		update_monster_anim(m, delta)
	for i in range(monsters.size() - 1, -1, -1):
		if monsters[i]["remove"]:
			(monsters[i]["spr"] as Node).queue_free()
			if is_same(attack_target, monsters[i]):
				attack_target = null
			monsters.remove_at(i)


# Boss phases and telegraphed attacks. Returns true while the boss is busy casting.
func update_boss(m: Dictionary, delta: float) -> bool:
	if hero_dead or not m["engaged"]:
		return false
	var mt: Dictionary = MonsterTypes.TYPES[m["type"]]
	var frac := float(m["hp"]) / float(mt["hp"])
	if not m["called_cubs"] and frac <= 0.5:
		m["called_cubs"] = true
		summon_cubs(m)
		show_banner("Old Ember calls her cubs!")
	if not m["enraged"] and frac <= 0.25:
		m["enraged"] = true
		(m["spr"] as Sprite2D).modulate = Color(1.4, 0.55, 0.25)
		show_banner("Old Ember is enraged!")
	if m["cast"] != null:
		var c: Dictionary = m["cast"]
		c["t"] -= delta
		if c["t"] <= 0.0:
			resolve_cast(m, c)
		return true
	m["cast_cd"] -= delta
	if m["cast_cd"] <= 0.0 and not m["biting"]:
		start_cast(m)
		return true
	return false


func start_cast(m: Dictionary) -> void:
	var kind: String = m["next_cast"]
	var centre: Vector2i = m["pos"] if kind == "slam" else player
	var radius := 2 if kind == "slam" else 1
	var tiles: Array[Vector2i] = []
	for dy in range(-radius, radius + 1):
		for dx in range(-radius, radius + 1):
			var t := centre + Vector2i(dx, dy)
			if not is_solid(t) and not (kind == "slam" and t == m["pos"]):
				tiles.append(t)
	m["cast"] = {"kind": kind, "tiles": tiles, "t": BOSS_CAST_TIME}
	m["next_cast"] = "firefall" if kind == "slam" else "slam"
	m["cast_cd"] = BOSS_CAST_GAP_ENRAGED if m["enraged"] else BOSS_CAST_GAP
	var d: Vector2i = player - m["pos"]
	if d != Vector2i.ZERO:
		m["face"] = dir_name(Vector2i(signi(d.x), signi(d.y)))
	show_banner("Old Ember rears up — get clear!" if kind == "slam" else "Embers rain down — move!")


func resolve_cast(m: Dictionary, c: Dictionary) -> void:
	m["cast"] = null
	m["biting"] = true
	m["bite_done"] = true  # play the attack animation without an extra bite
	m["anim_t"] = 0.0
	var tiles: Array[Vector2i] = c["tiles"]
	flashes.append({"tiles": tiles, "age": 0.0})
	if player in tiles:
		damage_hero(BOSS_SLAM_DMG if c["kind"] == "slam" else BOSS_FIREFALL_DMG, Color(1.0, 0.55, 0.1))


func summon_cubs(boss: Dictionary) -> void:
	var placed := 0
	for r in range(2, 4):
		for dy in range(-r, r + 1):
			for dx in range(-r, r + 1):
				if placed >= 3 or maxi(absi(dx), absi(dy)) != r:
					continue
				var t: Vector2i = boss["pos"] + Vector2i(dx, dy)
				if (dx + dy) % 2 == 0 and tile_free(t):
					var cub := spawn_monster("cub", t, true, true)
					cub["engaged"] = true
					placed += 1


func update_monster_anim(m: Dictionary, delta: float) -> void:
	var spr: Sprite2D = m["spr"]
	var a := "Idle"
	var loop := true
	var fps := IDLE_FPS
	if not m["alive"]:
		a = "Death"
		loop = false
		fps = DEATH_FPS
	elif m["appearing"]:
		a = "Appear"
		loop = false
		fps = APPEAR_FPS
	elif m["biting"]:
		a = "Attack"
		loop = false
		fps = ATTACK_FPS
	elif (m["draw"] as Vector2).distance_to(Vector2(m["pos"])) > 0.05:
		a = "Run"
		fps = RUN_FPS
	if a != m["anim"]:
		m["anim"] = a
		m["anim_t"] = 0.0
	m["anim_t"] += delta
	var prog := show_frame(spr, "fox", a, m["face"], m["anim_t"], fps, loop)
	if a == "Appear" and prog >= 1.0:
		m["appearing"] = false
	if a == "Attack":
		if not m["bite_done"] and prog >= 0.5:
			m["bite_done"] = true
			monster_bite(m)
		if prog >= 1.0:
			m["biting"] = false
	spr.position = grid_to_screen(m["draw"]) + Vector2(0, GROUND_DROP)
	if not m["alive"] and m["corpse_t"] <= 0.0:
		spr.visible = false


# ---------------------------------------------------------------- frame

func update_floaters(delta: float) -> void:
	for i in range(floaters.size() - 1, -1, -1):
		floaters[i]["age"] += delta
		if floaters[i]["age"] > 1.0:
			floaters.remove_at(i)
	for gi: Dictionary in ground_items:
		gi["age"] += delta
	for i in range(flashes.size() - 1, -1, -1):
		flashes[i]["age"] += delta
		if flashes[i]["age"] > 0.4:
			flashes.remove_at(i)


func update_ui(delta: float) -> void:
	var bd: Vector2i = inv.bonus_dmg()
	hp_label.text = "HP %d / %d    DMG %d-%d    Gold %d" % [
		hero_hp, max_hp(), HERO_DMG_MIN + bd.x, HERO_DMG_MAX + bd.y, inv.gold]
	potion_button.text = "Potion x%d" % inv.potions
	potion_button.disabled = inv.potions <= 0 or potion_cd > 0.0
	banner_t = maxf(0.0, banner_t - delta)
	banner.modulate.a = clampf(banner_t, 0.0, 1.0)
	boss_panel.visible = false
	for m: Dictionary in monsters:
		if m["boss"] and m["alive"] and m["engaged"]:
			var mt: Dictionary = MonsterTypes.TYPES[m["type"]]
			boss_panel.visible = true
			boss_name.text = mt["name"] + ("  (enraged)" if m["enraged"] else "")
			boss_fill.size.x = 596.0 * float(m["hp"]) / float(mt["hp"])


func _process(delta: float) -> void:
	update_monsters(delta)
	update_floaters(delta)
	if hero_dead:
		dead_time += delta
		if dead_time > HERO_RESPAWN:
			respawn_hero()
	elif not attacking and not moving:
		decide_hero_action()
	camera.position = grid_to_screen(draw_grid)
	update_hero(delta)
	update_ui(delta)
	update_lights()
	queue_redraw()
	overlay.queue_redraw()


func update_lights() -> void:
	var amb: Color = map_def.get("ambient", Color.WHITE)
	light_rect.visible = amb.r < 0.99 or amb.g < 0.99 or amb.b < 0.99
	if not light_rect.visible:
		return
	var xf := get_viewport().get_canvas_transform()
	var vs := get_viewport().get_visible_rect().size
	var now := Time.get_ticks_msec() / 1000.0
	var ls := PackedVector4Array()
	var cs := PackedVector4Array()
	var add := func(world: Vector2, radius: float, strength: float, col: Color) -> void:
		var p: Vector2 = xf * world
		if ls.size() >= MAX_LIGHTS or p.x < -radius or p.y < -radius or p.x > vs.x + radius or p.y > vs.y + radius:
			return
		ls.append(Vector4(p.x, p.y, radius, strength))
		cs.append(Vector4(col.r, col.g, col.b, 0.0))
	# The hero's light first so it is never dropped.
	add.call(grid_to_screen(draw_grid) + Vector2(0, -20), 360.0, 1.0, Color(1.0, 0.88, 0.7))
	for m: Dictionary in monsters:
		if m["cast"] != null:
			var c: Dictionary = m["cast"]
			var k: float = 1.0 - c["t"] / BOSS_CAST_TIME
			var mid := Vector2.ZERO
			for t: Vector2i in c["tiles"]:
				mid += Vector2(t)
			mid /= maxf(1.0, c["tiles"].size())
			add.call(grid_to_screen(mid), 260.0, 0.4 + 0.6 * k, Color(1.0, 0.4, 0.1))
	for f: Dictionary in flashes:
		var mid := Vector2.ZERO
		for t: Vector2i in f["tiles"]:
			mid += Vector2(t)
		mid /= maxf(1.0, f["tiles"].size())
		add.call(grid_to_screen(mid), 300.0, 1.5 * (1.0 - f["age"] / 0.4), Color(1.0, 0.7, 0.3))
	for p: Dictionary in portals:
		if not p.get("needs_clear", false) or cleared:
			add.call(grid_to_screen(Vector2(p["tile"])), 200.0, 0.9, p["color"])
	for tc: Dictionary in torches:
		var tf := 0.85 + 0.1 * sin(now * 13.0 + tc["phase"]) + 0.05 * sin(now * 7.3 + tc["phase"] * 2.0)
		add.call(tc["pos"], 280.0, 0.95 * tf, Color(1.0, 0.7, 0.4))
	for gi: Dictionary in ground_items:
		var r: String = Inventory.info(gi["id"]).get("rarity", "common")
		if r != "common":
			add.call(grid_to_screen(Vector2(gi["tile"])), 120.0 if r == "rare" else 80.0, 0.7, Inventory.rarity_color(gi["id"]))
	for g: Dictionary in glows:
		var fl := 0.8 + 0.2 * sin(now * 7.0 + g["phase"]) * sin(now * 2.3 + g["phase"])
		var big: bool = g["vent"]
		add.call(grid_to_screen(Vector2(g["tile"])), 220.0 if big else 120.0, (0.9 if big else 0.55) * fl, Color(1.0, 0.45, 0.12))
	var count := ls.size()
	while ls.size() < MAX_LIGHTS:
		ls.append(Vector4.ZERO)
		cs.append(Vector4.ZERO)
	light_mat.set_shader_parameter("ambient", Vector3(amb.r, amb.g, amb.b))
	light_mat.set_shader_parameter("view_size", vs)
	light_mat.set_shader_parameter("count", count)
	light_mat.set_shader_parameter("lights", ls)
	light_mat.set_shader_parameter("colors", cs)


func diamond(c: Vector2, k := 1.0) -> PackedVector2Array:
	var hw := TILE_W * 0.5 * k
	var hh := TILE_H * 0.5 * k
	return PackedVector2Array([c + Vector2(0, -hh), c + Vector2(hw, 0), c + Vector2(0, hh), c + Vector2(-hw, 0)])


func _draw() -> void:
	var centre := grid_to_screen(draw_grid)
	var fa: Color = map_def["floor"]
	var fb: Color = map_def["floor_alt"]
	var ftex: Texture2D = theme["floor"]
	for t in floor_tiles:
		var c := grid_to_screen(Vector2(t))
		if absf(c.x - centre.x) > 760 or absf(c.y - centre.y) > 460:
			continue
		var pts := diamond(c)
		if ftex == null:
			draw_colored_polygon(pts, fa if (t.x + t.y) % 2 == 0 else fb)
			continue
		# World-aligned UVs: one texture spans several tiles, so no per-tile repeats show.
		var x := float(t.x)
		var y := float(t.y)
		var uv := PackedVector2Array([
			Vector2(x - 0.5, y - 0.5) / FLOOR_SPAN, Vector2(x + 0.5, y - 0.5) / FLOOR_SPAN,
			Vector2(x + 0.5, y + 0.5) / FLOOR_SPAN, Vector2(x - 0.5, y + 0.5) / FLOOR_SPAN])
		var v := 0.92 + 0.1 * tile_rand(t)
		draw_polygon(pts, PackedColorArray([Color(v, v, v)]), uv, ftex)

	var now_s := Time.get_ticks_msec() / 1000.0
	for d: Dictionary in decals:
		var c: Vector2 = grid_to_screen(Vector2(d["tile"])) + d["off"]
		if absf(c.x - centre.x) > 760 or absf(c.y - centre.y) > 460:
			continue
		var tex: Texture2D = d["tex"]
		draw_set_transform(c, 0.0, Vector2(-1.0 if d["flip"] else 1.0, 1.0))
		draw_texture(tex, -tex.get_size() * 0.5)
	for g: Dictionary in glows:
		var c := grid_to_screen(Vector2(g["tile"]))
		if absf(c.x - centre.x) > 760 or absf(c.y - centre.y) > 460:
			continue
		var tex: Texture2D = g["tex"]
		var fl := 0.75 + 0.25 * sin(now_s * 7.0 + g["phase"])
		var sc := 1.4 if g["vent"] else 1.0
		draw_set_transform(c, 0.0, Vector2(sc, sc))
		draw_texture(tex, -tex.get_size() * 0.5, Color(1.0, 1.0, 1.0, fl))
	draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)

	for gi: Dictionary in ground_items:
		var c := grid_to_screen(Vector2(gi["tile"]))
		if absf(c.x - centre.x) > 760 or absf(c.y - centre.y) > 460:
			continue
		var age: float = gi["age"]
		var hop := -sin(clampf(age / 0.35, 0.0, 1.0) * PI) * 30.0
		var r: String = Inventory.info(gi["id"]).get("rarity", "common")
		if r != "common":
			var col := Inventory.rarity_color(gi["id"])
			col.a = 0.3 + 0.15 * sin(now_s * 4.0)
			draw_colored_polygon(diamond(c, 0.6), col)
		var tex := item_icon(gi["id"])
		if tex != null:
			draw_texture_rect(tex, Rect2(c + Vector2(-22, -34 + hop), Vector2(44, 44)), false)
		else:
			draw_circle(c + Vector2(0, -12 + hop), 10, Inventory.rarity_color(gi["id"]))

	var now := Time.get_ticks_msec() / 1000.0
	for p: Dictionary in portals:
		if p.get("needs_clear", false) and not cleared:
			continue
		var pc := grid_to_screen(Vector2(p["tile"]))
		var col: Color = p["color"]
		for i in 3:
			var k := fmod(now * 0.8 + i / 3.0, 1.0)
			var ring := col
			ring.a = 1.0 - k
			var pts := diamond(pc, 0.25 + 0.75 * k)
			pts.append(pts[0])
			draw_polyline(pts, ring, 3.0)
		draw_colored_polygon(diamond(pc, 0.35), Color(col, 0.6))

	for m: Dictionary in monsters:
		if m["cast"] == null:
			continue
		var c: Dictionary = m["cast"]
		var pulse: float = 0.25 + 0.2 * sin(now * 14.0) + 0.35 * (1.0 - c["t"] / BOSS_CAST_TIME)
		for t: Vector2i in c["tiles"]:
			var pts := diamond(grid_to_screen(Vector2(t)), 0.92)
			draw_colored_polygon(pts, Color(0.95, 0.25, 0.05, pulse))
			pts.append(pts[0])
			draw_polyline(pts, Color(1.0, 0.6, 0.2, 0.9), 2.0)
	for f: Dictionary in flashes:
		var a: float = 0.8 * (1.0 - f["age"] / 0.4)
		for t: Vector2i in f["tiles"]:
			draw_colored_polygon(diamond(grid_to_screen(Vector2(t))), Color(1.0, 0.75, 0.3, a))

	var tp := diamond(grid_to_screen(Vector2(target)))
	tp.append(tp[0])
	draw_polyline(tp, Color(0.9, 0.8, 0.2), 2.0)

	for m: Dictionary in monsters:
		var mspr: Sprite2D = m["spr"]
		if not m["alive"] and not mspr.visible:
			continue
		var sc: float = MonsterTypes.TYPES[m["type"]]["scale"]
		var mc := grid_to_screen(m["draw"])
		draw_set_transform(mc, 0.0, Vector2(1.0, 0.5))
		draw_circle(Vector2.ZERO, 26.0 * sc, Color(0, 0, 0, 0.35))
		draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)
		if m["alive"] and not mspr.visible:
			draw_circle(mc + Vector2(0, -28 * sc), 24.0 * sc, (MonsterTypes.TYPES[m["type"]]["tint"] as Color) * Color(0.9, 0.5, 0.1))
	draw_set_transform(centre, 0.0, Vector2(1.0, 0.5))
	draw_circle(Vector2.ZERO, 24.0, Color(0, 0, 0, 0.35))
	draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)
	if not hero.visible:
		draw_circle(centre + Vector2(0, -16), 18, Color(0.8, 0.2, 0.2))


func _draw_overlay() -> void:
	var font := ThemeDB.fallback_font
	for p: Dictionary in portals:
		if p.get("needs_clear", false) and not cleared:
			continue
		var pc := grid_to_screen(Vector2(p["tile"])) + Vector2(-120, -70)
		overlay.draw_string_outline(font, pc, p["label"], HORIZONTAL_ALIGNMENT_CENTER, 240, 22, 6, Color.BLACK)
		overlay.draw_string(font, pc, p["label"], HORIZONTAL_ALIGNMENT_CENTER, 240, 22, p["color"])
	# Loot names; labels that would overlap are stacked upwards.
	var placed: Array[Rect2] = []
	for gi: Dictionary in ground_items:
		if cheb(gi["tile"] - player) > LABEL_RANGE:
			continue
		var gold: bool = gi["id"] == "gold"
		var text: String = "%d gold" % gi["gold"] if gold else Inventory.info(gi["id"])["name"]
		var col := Color(1.0, 0.82, 0.35) if gold else Inventory.rarity_color(gi["id"])
		var w := font.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, 17).x + 8
		var r := Rect2(grid_to_screen(Vector2(gi["tile"])) + Vector2(-w * 0.5, -56), Vector2(w, 21))
		var moved := true
		while moved:
			moved = false
			for other in placed:
				if other.intersects(r):
					r.position.y = other.position.y - 22
					moved = true
		placed.append(r)
		overlay.draw_rect(r, Color(0, 0, 0, 0.45))
		var lp := r.position + Vector2(4, 16)
		overlay.draw_string_outline(font, lp, text, HORIZONTAL_ALIGNMENT_LEFT, -1, 17, 4, Color.BLACK)
		overlay.draw_string(font, lp, text, HORIZONTAL_ALIGNMENT_LEFT, -1, 17, col)
	for m: Dictionary in monsters:
		if not m["alive"] or m["boss"]:
			continue
		var sc: float = MonsterTypes.TYPES[m["type"]]["scale"]
		var mc := grid_to_screen(m["draw"]) + Vector2(0, -110 * sc)
		var frac := float(m["hp"]) / float(MonsterTypes.TYPES[m["type"]]["hp"])
		overlay.draw_rect(Rect2(mc + Vector2(-28, 0), Vector2(56, 7)), Color(0.1, 0.1, 0.1))
		overlay.draw_rect(Rect2(mc + Vector2(-28, 0), Vector2(56 * frac, 7)), Color(0.8, 0.15, 0.15))
	if not hero_dead:
		var centre := grid_to_screen(draw_grid)
		var hf := float(hero_hp) / max_hp()
		overlay.draw_rect(Rect2(centre + Vector2(-28, -108), Vector2(56, 7)), Color(0.1, 0.1, 0.1))
		overlay.draw_rect(Rect2(centre + Vector2(-28, -108), Vector2(56 * hf, 7)), Color(0.2, 0.75, 0.2))
	for fl: Dictionary in floaters:
		var rise: float = fl["age"] * 40.0
		var col: Color = fl["col"]
		col.a = 1.0 - fl["age"]
		overlay.draw_string(font, fl["pos"] + Vector2(-20, -rise), fl["text"], HORIZONTAL_ALIGNMENT_LEFT, -1, 30, col)
