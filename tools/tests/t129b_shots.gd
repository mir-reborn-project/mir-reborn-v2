# T129b's shots (not in run_all.sh; xvfb-run): the barracks' yard from the game camera at noon, the HUD hidden.
#   SHOT_DIR=<dir> xvfb-run -a -s "-screen 0 1920x1080x24" godot --rendering-driver opengl3 --resolution 1920x1080 --path . -s tools/tests/t129b_shots.gd
# SHOT_ONLY=<name> takes one of them. The whole yard and the road round it, the drill yard at the game's own zoom, the gate from
# the road north as the patrol comes out, the patrol and a pair of traders on the road. tools/mockups/t129b_draft*.jpg are made from them.
extends SceneTree
const Road := preload("res://trade_road.gd")
# name, the clock (s) at the shot, the hero's tile, the camera's offset, its zoom
const SHOTS := [["yard", 60.0, Vector2i(141, 193), Vector2(-60, -60), 0.62],
	["drill", 62.0, Vector2i(138, 193), Vector2(60, -120), 1.0],
	["gate", Road.PATROL_FIRST + 5.0, Vector2i(150, 195), Vector2(-150, -110), 1.0],
	["patrol", Road.PATROL_FIRST + 13.0, Vector2i(147, 183), Vector2(100, 0), 1.0],
	["wide", 70.0, Vector2i(147, 191), Vector2(0, -60), 0.34]]
const LEAD := 2.5      # s the world runs before each shot (sectors build, walkers walk)
var g
var t := 0.0
var step := -1
var moved := -1


func _initialize() -> void:
	g = load("res://main.tscn").instantiate()
	root.add_child(g)


func _process(delta: float) -> bool:
	t += delta
	if step == -1 and t > 1.0:
		step = 0
		t = 0.0
	var only := OS.get_environment("SHOT_ONLY")
	while step >= 0 and step < SHOTS.size() and only != "" and SHOTS[step][0] != only:
		step += 1
	if step >= 0 and step < SHOTS.size():
		var s: Array = SHOTS[step]
		if moved != step:
			moved = step
			g.world.clock = s[1] - LEAD
			assert(not g.is_solid(s[2]))
			g.load_map("saltmere", s[2])
			t = 0.0
		g.daynight.paused = true
		g.daynight.time = 0.5
		g.camera.zoom = Vector2.ONE * s[4]
		g.camera.offset = s[3]
		g.hud.visible = false
		g.hero_hp = g.max_hp()
		if g.world.clock >= s[1]:
			var dir := OS.get_environment("SHOT_DIR")
			root.get_texture().get_image().save_png((dir if dir != "" else "/tmp").path_join("t129b_%s.png" % s[0]))
			step += 1
	if step >= SHOTS.size():
		print("t129b_shots done")
		quit(0)
		return true
	return false
