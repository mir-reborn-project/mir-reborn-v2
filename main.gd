extends Node2D

const VERSION := "v0.0.1"
const TILE_W := 96
const TILE_H := 64
const MAP_SIZE := 40
const STEP_TIME := 0.18

const FRAME := 180
const FEET_Y := 142
const GROUND_DROP := 4.0
const IDLE_FPS := 12.0
const RUN_FPS := 30.0
const ATTACK_FPS := 30.0
const DEATH_FPS := 20.0
const FEET_TABLE := {}

# Placeholder numbers: to be replaced with real Mir data later
const HERO_MAX_HP := 60
const HERO_DMG_MIN := 4
const HERO_DMG_MAX := 8
const MON_MAX_HP := 30
const MON_DMG_MIN := 2
const MON_DMG_MAX := 5
const MON_AGGRO := 5
const MON_MOVE_TIME := 0.55
const MON_ATTACK_TIME := 1.3
const MON_RESPAWN := 6.0
const HERO_RESPAWN := 3.0
const START_TILE := Vector2i(20, 20)

var player := START_TILE
var target := START_TILE
var moving := false
var draw_grid := Vector2.ZERO
var camera: Camera2D
var hero: Sprite2D
var hp_label: Label
var facing := "180"
var anim := "Idle"
var anim_time := 0.0
var tex_cache := {}

var hero_hp := HERO_MAX_HP
var hero_dead := false
var dead_time := 0.0
var attacking := false
var attack_hit_done := false
var attack_target = null
var monsters: Array = []
var floaters: Array = []


func grid_to_screen(g: Vector2) -> Vector2:
	return Vector2((g.x - g.y) * TILE_W * 0.5, (g.x + g.y) * TILE_H * 0.5)


func screen_to_grid(p: Vector2) -> Vector2i:
	var gx := (p.x / (TILE_W * 0.5) + p.y / (TILE_H * 0.5)) * 0.5
	var gy := (p.y / (TILE_H * 0.5) - p.x / (TILE_W * 0.5)) * 0.5
	return Vector2i(roundi(gx), roundi(gy))


func dir_name(step: Vector2i) -> String:
	var v := grid_to_screen(Vector2(step))
	var ang := rad_to_deg(atan2(v.x, -v.y))
	var idx := roundi(ang / 45.0)
	return "%03d" % (posmod(idx, 8) * 45)


func get_tex(a: String, dir: String) -> Texture2D:
	var key := a + "_" + dir
	if not tex_cache.has(key):
		var path := "res://hero_sprites/%s_Sword_Body_%s.png" % [a, dir]
		tex_cache[key] = load(path) if ResourceLoader.exists(path) else null
	return tex_cache[key]


func foot_row(a: String, dir: String) -> float:
	var key := "%s_Sword_Body_%s.png" % [a, dir]
	if FEET_TABLE.has(key):
		return float(FEET_TABLE[key])
	return float(FEET_Y)


func spawn_monster(p: Vector2i) -> void:
	monsters.append({
		"pos": p, "home": p, "hp": MON_MAX_HP, "alive": true,
		"move_t": 0.0, "atk_t": 0.0, "respawn_t": 0.0, "draw": Vector2(p)})


func tile_free(t: Vector2i) -> bool:
	if t.x < 0 or t.y < 0 or t.x >= MAP_SIZE or t.y >= MAP_SIZE:
		return false
	if t == player:
		return false
	for m: Dictionary in monsters:
		if m["alive"] and m["pos"] == t:
			return false
	return true


func add_floater(pos: Vector2, text: String, col: Color) -> void:
	floaters.append({"pos": pos, "text": text, "col": col, "age": 0.0})


func _ready() -> void:
	draw_grid = Vector2(player)
	camera = Camera2D.new()
	add_child(camera)
	camera.make_current()
	hero = Sprite2D.new()
	hero.visible = false
	add_child(hero)
	var layer := CanvasLayer.new()
	add_child(layer)
	var label := Label.new()
	label.text = "Mir Reborn " + VERSION
	label.position = Vector2(12, 8)
	label.add_theme_font_size_override("font_size", 28)
	layer.add_child(label)
	hp_label = Label.new()
	hp_label.position = Vector2(12, 46)
	hp_label.add_theme_font_size_override("font_size", 28)
	layer.add_child(hp_label)
	spawn_monster(Vector2i(23, 19))
	spawn_monster(Vector2i(24, 22))
	spawn_monster(Vector2i(18, 24))


func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventMouseButton and event.pressed and not hero_dead:
		var p := get_global_mouse_position()
		attack_target = null
		for m: Dictionary in monsters:
			var c := grid_to_screen(m["draw"]) + Vector2(0, -30)
			if m["alive"] and c.distance_to(p) < 45.0:
				attack_target = m
				break
		if attack_target != null:
			var tm: Dictionary = attack_target
			target = tm["pos"]
		else:
			var t := screen_to_grid(p)
			target = Vector2i(clampi(t.x, 0, MAP_SIZE - 1), clampi(t.y, 0, MAP_SIZE - 1))


func start_step(step: Vector2i) -> void:
	facing = dir_name(step)
	player += step
	moving = true
	var tw := create_tween()
	tw.tween_property(self, "draw_grid", Vector2(player), STEP_TIME)
	tw.finished.connect(func(): moving = false)


func decide_hero_action() -> void:
	if attack_target != null:
		var m: Dictionary = attack_target
		if not m["alive"]:
			attack_target = null
			target = player
			return
		var d: Vector2i = m["pos"] - player
		if maxi(absi(d.x), absi(d.y)) <= 1:
			facing = dir_name(Vector2i(signi(d.x), signi(d.y)))
			attacking = true
			attack_hit_done = false
			anim_time = 0.0
			return
		target = m["pos"]
	if player != target:
		var step := Vector2i(signi(target.x - player.x), signi(target.y - player.y))
		for s: Vector2i in [step, Vector2i(step.x, 0), Vector2i(0, step.y)]:
			if s != Vector2i.ZERO and tile_free(player + s):
				start_step(s)
				return
		target = player


func hero_hit_monster() -> void:
	if attack_target == null:
		return
	var m: Dictionary = attack_target
	if not m["alive"]:
		return
	var dmg := randi_range(HERO_DMG_MIN, HERO_DMG_MAX)
	m["hp"] -= dmg
	add_floater(grid_to_screen(Vector2(m["pos"])) + Vector2(0, -80), "-%d" % dmg, Color(1.0, 0.9, 0.3))
	if m["hp"] <= 0:
		m["alive"] = false
		m["respawn_t"] = MON_RESPAWN
		attack_target = null
		target = player


func monster_hits_hero() -> void:
	var dmg := randi_range(MON_DMG_MIN, MON_DMG_MAX)
	hero_hp -= dmg
	add_floater(grid_to_screen(Vector2(player)) + Vector2(0, -120), "-%d" % dmg, Color(1.0, 0.3, 0.3))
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
	hero_hp = HERO_MAX_HP
	player = START_TILE
	target = START_TILE
	draw_grid = Vector2(player)
	moving = false
	anim_time = 0.0


func update_monsters(delta: float) -> void:
	for m: Dictionary in monsters:
		if not m["alive"]:
			m["respawn_t"] -= delta
			if m["respawn_t"] <= 0.0 and tile_free(m["home"]):
				m["alive"] = true
				m["hp"] = MON_MAX_HP
				m["pos"] = m["home"]
				m["draw"] = Vector2(m["home"])
			continue
		m["draw"] = (m["draw"] as Vector2).move_toward(Vector2(m["pos"]), delta * 1.8)
		if hero_dead:
			continue
		m["move_t"] -= delta
		m["atk_t"] -= delta
		var d: Vector2i = player - m["pos"]
		var dist := maxi(absi(d.x), absi(d.y))
		if dist <= 1:
			if m["atk_t"] <= 0.0:
				m["atk_t"] = MON_ATTACK_TIME
				monster_hits_hero()
		elif dist <= MON_AGGRO and m["move_t"] <= 0.0:
			m["move_t"] = MON_MOVE_TIME
			var step := Vector2i(signi(d.x), signi(d.y))
			for s: Vector2i in [step, Vector2i(step.x, 0), Vector2i(0, step.y)]:
				if s != Vector2i.ZERO and tile_free(m["pos"] + s):
					m["pos"] += s
					break


func update_floaters(delta: float) -> void:
	for i in range(floaters.size() - 1, -1, -1):
		floaters[i]["age"] += delta
		if floaters[i]["age"] > 1.0:
			floaters.remove_at(i)


func update_hero(delta: float) -> void:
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
	var tex := get_tex(anim, facing)
	if tex == null:
		hero.visible = false
		return
	hero.visible = true
	hero.texture = tex
	var cols := tex.get_width() / FRAME
	var rows := tex.get_height() / FRAME
	if hero.hframes != cols:
		hero.hframes = cols
	if hero.vframes != rows:
		hero.vframes = rows
	var total := cols * rows
	anim_time += delta
	var fps := IDLE_FPS
	if anim == "Run":
		fps = RUN_FPS
	elif anim == "Attack":
		fps = ATTACK_FPS
	elif anim == "Death":
		fps = DEATH_FPS
	var f := int(anim_time * fps)
	if anim == "Attack":
		if not attack_hit_done and f >= total / 2:
			attack_hit_done = true
			hero_hit_monster()
		if f >= total:
			attacking = false
			f = total - 1
	elif anim == "Death":
		f = mini(f, total - 1)
	else:
		f = f % total
	hero.frame = f
	hero.position = grid_to_screen(draw_grid) + Vector2(0.0, FRAME * 0.5 - foot_row(anim, facing) + GROUND_DROP)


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
	hp_label.text = "HP %d / %d" % [hero_hp, HERO_MAX_HP]
	queue_redraw()


func _draw() -> void:
	var centre := grid_to_screen(draw_grid)
	var hw := TILE_W * 0.5
	var hh := TILE_H * 0.5
	for x in range(MAP_SIZE):
		for y in range(MAP_SIZE):
			var c := grid_to_screen(Vector2(x, y))
			if absf(c.x - centre.x) > 760 or absf(c.y - centre.y) > 460:
				continue
			var shade := 0.20 if (x + y) % 2 == 0 else 0.24
			var pts := PackedVector2Array([
				c + Vector2(0, -hh), c + Vector2(hw, 0),
				c + Vector2(0, hh), c + Vector2(-hw, 0)])
			draw_colored_polygon(pts, Color(shade, shade + 0.04, shade))
			pts.append(pts[0])
			draw_polyline(pts, Color(0.1, 0.1, 0.12), 1.0)
	var tc := grid_to_screen(Vector2(target))
	var tp := PackedVector2Array([
		tc + Vector2(0, -hh), tc + Vector2(hw, 0),
		tc + Vector2(0, hh), tc + Vector2(-hw, 0), tc + Vector2(0, -hh)])
	draw_polyline(tp, Color(0.9, 0.8, 0.2), 2.0)
	for m: Dictionary in monsters:
		if not m["alive"]:
			continue
		var mc := grid_to_screen(m["draw"])
		draw_set_transform(mc, 0.0, Vector2(1.0, 0.5))
		draw_circle(Vector2.ZERO, 26.0, Color(0, 0, 0, 0.35))
		draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)
		draw_circle(mc + Vector2(0, -28), 24.0, Color(0.9, 0.5, 0.1))
		var frac := float(m["hp"]) / MON_MAX_HP
		draw_rect(Rect2(mc + Vector2(-28, -70), Vector2(56, 7)), Color(0.1, 0.1, 0.1))
		draw_rect(Rect2(mc + Vector2(-28, -70), Vector2(56 * frac, 7)), Color(0.8, 0.15, 0.15))
	draw_set_transform(centre, 0.0, Vector2(1.0, 0.5))
	draw_circle(Vector2.ZERO, 24.0, Color(0, 0, 0, 0.35))
	draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)
	if not hero.visible:
		draw_circle(centre + Vector2(0, -16), 18, Color(0.8, 0.2, 0.2))
	if not hero_dead:
		var hf := float(hero_hp) / HERO_MAX_HP
		draw_rect(Rect2(centre + Vector2(-28, -108), Vector2(56, 7)), Color(0.1, 0.1, 0.1))
		draw_rect(Rect2(centre + Vector2(-28, -108), Vector2(56 * hf, 7)), Color(0.2, 0.75, 0.2))
	for fl: Dictionary in floaters:
		var rise: float = fl["age"] * 40.0
		var col: Color = fl["col"]
		col.a = 1.0 - fl["age"]
		draw_string(ThemeDB.fallback_font, fl["pos"] + Vector2(-20, -rise), fl["text"], HORIZONTAL_ALIGNMENT_LEFT, -1, 30, col)
