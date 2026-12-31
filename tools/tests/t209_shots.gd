# T209: Vael, the barrow queen, tried on her chamber's floor in its light before she is a set of the game (not in run_all.sh; xvfb-run):
#   VAEL_DIR=<dir with small/ and large/ from `tools/vael.py stand`> SHOT_DIR=<dir> SHOTS=small,large xvfb-run -a -s "-screen 0 1920x1080x24" \
#     godot --fixed-fps 60 --rendering-driver opengl3 --resolution 1920x1080 --path . -s tools/tests/t209_shots.gd
# "small" and "large": her four sides round the hero. "sizes": both beside him and today's fox. "bones" and "pups": who she calls, she enraged.
extends SceneTree
const FRAME := Vector2(256, 400)      # her feet in vael.py's frame
const SIDES := {"135": Vector2i(-2, 2), "180": Vector2i(-1, 1), "090": Vector2i(1, -1), "000": Vector2i(2, -2)}
var g
var t := 0.0
var step := -1
var next_at := 2.0
var shots: PackedStringArray
var mine: Array = []
var none := ImageTexture.create_from_image(Image.create_empty(1, 1, false, Image.FORMAT_RGBA8))


# Runs after the game's own nodes each frame: the fox she stands in for stays out of the picture.
class After extends Node:
	var f: Callable
	func _process(_d: float) -> void:
		f.call()


func _initialize() -> void:
	shots = (OS.get_environment("SHOTS") if OS.get_environment("SHOTS") != "" else "small,large,sizes,rage,bones,pups").split(",")
	g = load("res://main.tscn").instantiate()
	root.add_child(g)
	var a := After.new()
	a.process_priority = 1000
	a.f = dress
	root.add_child(a)


func dress() -> void:
	for p: Array in mine:
		(p[1] as Sprite2D).texture = none      # not hidden: the game draws a disc for a foe without a picture
		(p[1] as Sprite2D).region_enabled = false
		(p[0] as Sprite2D).position = (p[1] as Sprite2D).position


# A foe of the game held still; with `size`, its own picture gone and hers in its place (its shadow stays).
func put(kind: String, at: Vector2i, face: String, size := "", neg := 0.0) -> void:
	var m: Dictionary = g.spawn_monster(kind, at, false, false, false, 0.0)
	m["stun_t"] = 999.0
	m["face"] = face
	if size == "":
		return
	var s := Sprite2D.new()
	s.texture = ImageTexture.create_from_image(Image.load_from_file(OS.get_environment("VAEL_DIR").path_join("%s/vael_%s.png" % [size, face])))
	s.centered = false
	s.offset = -FRAME
	if neg > 0.0:
		s.material = ShaderMaterial.new()
		s.material.shader = load("res://negative.gdshader")
		s.material.set_shader_parameter("much", neg)
	(m["spr"] as Node).get_parent().add_child(s)
	mine.append([s, m["spr"]])


func _process(delta: float) -> bool:
	t += delta
	if step >= 0:
		g.camera.zoom = Vector2.ONE
		g.hud.visible = false
	RenderingServer.render_loop_enabled = t > next_at - 0.2     # needs --fixed-fps; only the last frames before a shot are drawn (no GPU particles here)
	if t < next_at:
		return false
	if step >= 0:
		root.get_texture().get_image().save_png(OS.get_environment("SHOT_DIR").path_join("t209_%s.png" % shots[step]))
		print("saved ", shots[step])
	step += 1
	if step == shots.size():
		print("PASS t209_shots")
		return true
	for p: Array in mine:
		(p[0] as Node).queue_free()
	mine.clear()
	g.god_mode = true
	g.load_map("hollow_chamber", "S")
	for m: Dictionary in g.monsters:
		(m["spr"] as Node).queue_free()
	g.monsters.clear()
	var spot := Vector2i(9, 10)
	g.player = spot; g.draw_grid = Vector2(spot); g.target = spot
	var what := shots[step]
	if what in ["small", "large"]:
		for face: String in SIDES:
			put("hollow_mother", spot + SIDES[face], face, what)
	elif what == "sizes":
		put("hollow_mother", spot + Vector2i(-2, 2), "135", "small")
		put("hollow_mother", spot + Vector2i(2, -2), "135", "large")
		put("hollow_mother", spot + Vector2i(-2, -2), "135")
	elif what == "rage":      # as she is, and enraged: her colours turned over (negative.gdshader)
		put("hollow_mother", spot + Vector2i(-2, 2), "135", "large")
		put("hollow_mother", spot + Vector2i(0, -1), "180", "large", 1.0)
		put("hollow_mother", spot + Vector2i(3, -3), "000", "large", 1.0)
	else:
		put("hollow_mother", spot + Vector2i(-2, 0), "135", "large", 1.0)
		var kind := "barrow" if what == "bones" else "pup"
		for at: Array in [[Vector2i(-1, 2), "045"], [Vector2i(0, -2), "225"], [Vector2i(2, 0), "315"]]:
			put(kind, spot + at[0], at[1])
	next_at = t + 6.0      # the map's name has faded
	return false
