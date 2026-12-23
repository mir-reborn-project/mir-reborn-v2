# T173: the long scarp (gym_scarp) from the game camera, before and after (not in run_all.sh; xvfb-run):
#   SHOT_DIR=<dir> SHOT_TAG=after xvfb-run -a -s "-screen 0 1920x1080x24" godot --rendering-driver opengl3 --resolution 1920x1080 --path . -s tools/tests/t173_shots.gd
# The whole length zoomed out, then its left and right halves at 1:1. tools/mockups/t173_draft.png is made from them.
extends SceneTree
# name, the camera's middle (grid tiles), its zoom
const SHOTS := [["wide", Vector2(33, 36), 0.6], ["left", Vector2(29, 44), 1.0], ["right", Vector2(41, 34), 1.0]]
var g
var t := 0.0
var step := -1


func _initialize() -> void:
	g = load("res://main.tscn").instantiate()
	root.add_child(g)


func _process(delta: float) -> bool:
	t += delta
	if step == -1 and t > 1.0:
		g.load_map("gym_scarp", "S")
		step = 0
		t = 0.0
	if step >= 0 and step < SHOTS.size():
		g.daynight.paused = true
		g.daynight.time = 0.5
		g.camera.zoom = Vector2.ONE * SHOTS[step][2]
		g.camera.offset = g.grid_to_screen(SHOTS[step][1]) - g.grid_to_screen(Vector2(g.player))
		for c in g.find_children("*", "Label", true, false):
			c.visible = false
		for c in [g.hud] + g.find_children("*", "Button", true, false):
			c.visible = false
		if t > 3.0:
			var dir := OS.get_environment("SHOT_DIR")
			root.get_texture().get_image().save_png((dir if dir != "" else "/tmp").path_join("t173_%s_%s.png" % [SHOTS[step][0], OS.get_environment("SHOT_TAG")]))
			step += 1
			t = 0.0
	if step >= SHOTS.size():
		print("t173_shots done")
		quit(0)
		return true
	return false
