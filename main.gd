extends Node2D

const VERSION := "v0.0.1"
const TILE_W := 96
const TILE_H := 64
const MAP_SIZE := 40
const STEP_TIME := 0.18

const GROUND_DROP := 4.0
const IDLE_FPS := 12.0
const RUN_FPS := 30.0
const ATTACK_FPS := 30.0
const DEATH_FPS := 20.0
const FEET_TABLE := {}

const SETS := {
	"hero": {"dir": "hero_sprites", "pattern": "%s_Sword_Body_%s.png", "frame": 180, "fallback_feet": 142},
	"fox": {"dir": "fox_sprites", "pattern": "%s_Body_%s.png", "frame": 256, "fallback_feet": 174},
}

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
const MON_CORPSE := 2.5
const HERO_RESPAWN := 3.0
const START_TILE := Vector2i(20, 20)

var player := START_TILE
var target := START_TILE
var moving := false
var draw_grid := Vector2.ZERO
var camera: Camera2D
var actors: Node2D
var overlay: Node2D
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
		return 0.0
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


func spawn_monster(p: Vector2i) -> void:
	var spr := Sprite2D.new()
	spr.visible = false
	actors.add_child(spr)
	monsters.append({
		"pos": p, "home": p, "hp": MON_MAX_HP, "alive": true,
		"move_t": 0.0, "atk_t": 0.0, "respawn_t": 0.0, "draw": Vector2(p), "speed": 1.0 / MON_MOVE_TIME,
		"spr": spr, "face": "180", "anim": "Idle", "anim_t": 0.0,
		"biting": false, "bite_done": false})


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
	actors = Node2D.new()
	actors.y_sort_enabled = true
	add_child(actors)
	hero = Sprite2D.new()
	hero.visible = false
	actors.add_child(hero)
	# Drawn after the actors so HP bars and damage numbers sit on top of sprites
	overlay = Node2D.new()
	add_child(overlay)
	overlay.draw.connect(_draw_overlay)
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
			var c := grid_to_screen(m["draw"]) + Vector2(0, -40)
			if m["alive"] and c.distance_to(p) < 55.0:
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
	add_floater(grid_to_screen(Vector2(m["pos"])) + Vector2(0, -100), "-%d" % dmg, Color(1.0, 0.9, 0.3))
	if m["hp"] <= 0:
		m["alive"] = false
		m["biting"] = false
		m["respawn_t"] = MON_RESPAWN
		attack_target = null
		target = player


func monster_hits_hero(m: Dictionary) -> void:
	if hero_dead:
		return
	var d: Vector2i = player - m["pos"]
	if maxi(absi(d.x), absi(d.y)) > 1:
		return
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
				m["biting"] = false
				m["atk_t"] = 1.0
			update_monster_anim(m, delta)
			continue
		m["draw"] = (m["draw"] as Vector2).move_toward(Vector2(m["pos"]), delta * float(m["speed"]))
		if not hero_dead:
			m["move_t"] -= delta
			m["atk_t"] -= delta
			var d: Vector2i = player - m["pos"]
			var dist := maxi(absi(d.x), absi(d.y))
			if dist <= 1:
				if m["atk_t"] <= 0.0 and not m["biting"]:
					m["atk_t"] = MON_ATTACK_TIME
					m["biting"] = true
					m["bite_done"] = false
					m["anim_t"] = 0.0
					m["face"] = dir_name(Vector2i(signi(d.x), signi(d.y)))
			elif dist <= MON_AGGRO and m["move_t"] <= 0.0 and not m["biting"]:
				m["move_t"] = MON_MOVE_TIME
				var step := Vector2i(signi(d.x), signi(d.y))
				for s: Vector2i in [step, Vector2i(step.x, 0), Vector2i(0, step.y)]:
					if s != Vector2i.ZERO and tile_free(m["pos"] + s):
						m["face"] = dir_name(s)
						# Diagonal steps are ~1.41 tiles; scale speed so every step takes MON_MOVE_TIME
						m["speed"] = Vector2(s).length() / MON_MOVE_TIME
						m["pos"] += s
						break
		update_monster_anim(m, delta)


func update_monster_anim(m: Dictionary, delta: float) -> void:
	var spr: Sprite2D = m["spr"]
	var a := "Idle"
	var loop := true
	var fps := IDLE_FPS
	if not m["alive"]:
		a = "Death"
		loop = false
		fps = DEATH_FPS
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
	if a == "Attack":
		if not m["bite_done"] and prog >= 0.5:
			m["bite_done"] = true
			monster_hits_hero(m)
		if prog >= 1.0:
			m["biting"] = false
	spr.position = grid_to_screen(m["draw"]) + Vector2(0, GROUND_DROP)
	if not m["alive"] and m["respawn_t"] < MON_RESPAWN - MON_CORPSE:
		spr.visible = false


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
	overlay.queue_redraw()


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
		var mspr: Sprite2D = m["spr"]
		if not m["alive"] and not mspr.visible:
			continue
		var mc := grid_to_screen(m["draw"])
		draw_set_transform(mc, 0.0, Vector2(1.0, 0.5))
		draw_circle(Vector2.ZERO, 26.0, Color(0, 0, 0, 0.35))
		draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)
		if not m["alive"]:
			continue
		if not mspr.visible:
			draw_circle(mc + Vector2(0, -28), 24.0, Color(0.9, 0.5, 0.1))
	draw_set_transform(centre, 0.0, Vector2(1.0, 0.5))
	draw_circle(Vector2.ZERO, 24.0, Color(0, 0, 0, 0.35))
	draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)
	if not hero.visible:
		draw_circle(centre + Vector2(0, -16), 18, Color(0.8, 0.2, 0.2))


func _draw_overlay() -> void:
	for m: Dictionary in monsters:
		if not m["alive"]:
			continue
		var mc := grid_to_screen(m["draw"])
		var frac := float(m["hp"]) / MON_MAX_HP
		overlay.draw_rect(Rect2(mc + Vector2(-28, -110), Vector2(56, 7)), Color(0.1, 0.1, 0.1))
		overlay.draw_rect(Rect2(mc + Vector2(-28, -110), Vector2(56 * frac, 7)), Color(0.8, 0.15, 0.15))
	if not hero_dead:
		var centre := grid_to_screen(draw_grid)
		var hf := float(hero_hp) / HERO_MAX_HP
		overlay.draw_rect(Rect2(centre + Vector2(-28, -108), Vector2(56, 7)), Color(0.1, 0.1, 0.1))
		overlay.draw_rect(Rect2(centre + Vector2(-28, -108), Vector2(56 * hf, 7)), Color(0.2, 0.75, 0.2))
	for fl: Dictionary in floaters:
		var rise: float = fl["age"] * 40.0
		var col: Color = fl["col"]
		col.a = 1.0 - fl["age"]
		overlay.draw_string(ThemeDB.fallback_font, fl["pos"] + Vector2(-20, -rise), fl["text"], HORIZONTAL_ALIGNMENT_LEFT, -1, 30, col)
