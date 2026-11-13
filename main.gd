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
const FEET_TABLE := {}

var player := Vector2i(20, 20)
var target := Vector2i(20, 20)
var moving := false
var draw_grid := Vector2.ZERO
var camera: Camera2D
var hero: Sprite2D
var facing := "180"
var anim := "Idle"
var anim_time := 0.0
var tex_cache := {}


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


func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventMouseButton and event.pressed:
		var t := screen_to_grid(get_global_mouse_position())
		target = Vector2i(clampi(t.x, 0, MAP_SIZE - 1), clampi(t.y, 0, MAP_SIZE - 1))


func update_hero(delta: float) -> void:
	var anim_name := "Run" if moving else "Idle"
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
	anim_time += delta
	var fps := RUN_FPS if moving else IDLE_FPS
	hero.frame = int(anim_time * fps) % (cols * rows)
	hero.position = grid_to_screen(draw_grid) + Vector2(0.0, FRAME * 0.5 - foot_row(anim, facing) + GROUND_DROP)


func _process(delta: float) -> void:
	if not moving and player != target:
		var step := Vector2i(signi(target.x - player.x), signi(target.y - player.y))
		facing = dir_name(step)
		player += step
		moving = true
		var tw := create_tween()
		tw.tween_property(self, "draw_grid", Vector2(player), STEP_TIME)
		tw.finished.connect(func(): moving = false)
	camera.position = grid_to_screen(draw_grid)
	update_hero(delta)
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
	draw_set_transform(centre, 0.0, Vector2(1.0, 0.5))
	draw_circle(Vector2.ZERO, 24.0, Color(0, 0, 0, 0.35))
	draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)
	if not hero.visible:
		draw_circle(centre + Vector2(0, -16), 18, Color(0.8, 0.2, 0.2))
