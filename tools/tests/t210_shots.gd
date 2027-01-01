# T210: Old Ember, the burnt vixen, tried on her den's floor in its light before she is a set of the game (not in run_all.sh; xvfb-run):
#   EMBER_DIR=<dir with small/ and large/ from `tools/ember.py stand`> SHOT_DIR=<dir> SHOTS=small,large xvfb-run -a -s "-screen 0 1920x1080x24" \
#     godot --fixed-fps 60 --rendering-driver opengl3 --resolution 1920x1080 --path . -s tools/tests/t210_shots.gd
# "small" and "large": her four sides round the hero. "sizes": both beside him, today's boss and two cubs. "rage": enraged, as the game reddens a boss.
# "cubs": her cubs and the Ashen Fox round her, as they are; "cubs2": in the duller tints tried (TINTS). "grass", "grass2": the same two on the moor.
extends SceneTree
const FRAME := Vector2(256, 320)      # her feet in ember.py's frame
const SIDES := {"135": Vector2i(-4, 1), "180": Vector2i(0, 3), "000": Vector2i(4, 0), "090": Vector2i(3, -2)}
const TINTS := {"cub": Color(0.66, 0.62, 0.52), "ashen": Color(0.5, 0.52, 0.55)}      # a tint multiplies: over 1 in green it turns their cream muzzles green
const MOOR := Vector2i(92, 50)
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
	shots = (OS.get_environment("SHOTS") if OS.get_environment("SHOTS") != "" else "small,large,sizes,rage,cubs,cubs2,grass,grass2").split(",")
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
func put(kind: String, at: Vector2i, face: String, size := "", red := 0.0, tint := Color.TRANSPARENT) -> void:
	var m: Dictionary = g.spawn_monster(kind, at, false, false, false, 0.0)
	m["stun_t"] = 999.0
	m["face"] = face
	if tint.a > 0.0:
		m["tint"] = tint
		(m["spr"] as Sprite2D).modulate = tint
	if size == "":
		return
	var s := Sprite2D.new()
	s.texture = ImageTexture.create_from_image(Image.load_from_file(OS.get_environment("EMBER_DIR").path_join("%s/ember_%s.png" % [size, face])))
	s.centered = false
	s.offset = -FRAME
	s.modulate = Color.WHITE.lerp(g.MonsterTypes.ENRAGED["col"], red)
	(m["spr"] as Node).get_parent().add_child(s)
	mine.append([s, m["spr"]])


func _process(delta: float) -> bool:
	t += delta
	if step >= 0:
		g.camera.zoom = Vector2.ONE
		g.hud.visible = false
	RenderingServer.render_loop_enabled = t > next_at - 0.2     # needs --fixed-fps; only the last frames before a shot are drawn
	if t < next_at:
		return false
	if step >= 0:
		root.get_texture().get_image().save_png(OS.get_environment("SHOT_DIR").path_join("t210_%s.png" % shots[step]))
		print("saved ", shots[step])
	step += 1
	if step == shots.size():
		print("PASS t210_shots")
		return true
	for p: Array in mine:
		(p[0] as Node).queue_free()
	mine.clear()
	g.god_mode = true
	var what := shots[step]
	var out := what.begins_with("grass")
	g.load_map("saltmere" if out else "warrens_den", "S" if out else "<")
	g.daynight.paused = true
	g.daynight.time = 0.5
	for m: Dictionary in g.monsters:
		(m["spr"] as Node).queue_free()
	g.monsters.clear()
	var spot := MOOR if out else Vector2i(20, 6)
	g.player = spot; g.draw_grid = Vector2(spot); g.target = spot
	var tint := func(k: String) -> Color: return TINTS[k] if what.ends_with("2") else Color.TRANSPARENT
	if what in ["small", "large"]:
		for face: String in SIDES:
			put("ember", spot + SIDES[face], face, what)
	elif what == "sizes":
		put("ember", spot + Vector2i(-2, 2), "135", "small")
		put("ember", spot + Vector2i(3, -2), "135", "large")
		put("ember", spot + Vector2i(3, 4), "135")
		put("cub", spot + Vector2i(5, 3), "135")
		put("cub", spot + Vector2i(5, 1), "180")
	elif what == "rage":
		put("ember", spot + Vector2i(-2, 1), "135", "large", float(g.MonsterTypes.ENRAGED["much"]))
		put("ember", spot + Vector2i(2, -2), "180", "large", float(g.MonsterTypes.ENRAGED["much"]))
	elif out:
		put("cub", spot + Vector2i(-1, 1), "135", "", 0.0, tint.call("cub"))
		put("ashen", spot + Vector2i(1, -1), "135", "", 0.0, tint.call("ashen"))
	else:
		put("ember", spot + Vector2i(0, -2), "135", "small")
		put("cub", spot + Vector2i(-2, 1), "135", "", 0.0, tint.call("cub"))
		put("cub", spot + Vector2i(1, 1), "180", "", 0.0, tint.call("cub"))
		put("ashen", spot + Vector2i(3, -1), "135", "", 0.0, tint.call("ashen"))
	next_at = t + 6.0      # the map's name has faded
	return false
