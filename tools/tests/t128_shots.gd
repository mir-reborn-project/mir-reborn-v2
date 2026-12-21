# T128: inside the Netmender's Cottage by day, the town dimmed round it, walked in by the door (not in run_all.sh):
#   SHOT_DIR=<dir> xvfb-run -a -s "-screen 0 1920x1080x24" godot --rendering-driver opengl3 --resolution 1920x1080 --path . -s tools/tests/t128_shots.gd
# SHOT_ID picks another room (an Interiors.LIST id, or "inn").
extends SceneTree
var g
var t := 0.0
var step := 0


func _initialize() -> void:
	g = load("res://main.tscn").instantiate()
	root.add_child(g)


func _process(delta: float) -> bool:
	t += delta
	g.daynight.paused = true
	g.daynight.time = 0.5
	var id := OS.get_environment("SHOT_ID")
	id = id if id != "" else "cottage_west"
	if step == 0 and t > 2.0:
		for p: Dictionary in g.portals:
			if p["to"] == id:
				g.player = p["tile"] + Vector2i(0, 1)
				g.draw_grid = Vector2(g.player)
				g.target = g.player
				g.camera.position = g.grid_to_screen(g.draw_grid)
				g.world.update_sectors(true)
		step = 1
		t = 0.0
	elif step == 1 and t > 2.0:
		for p: Dictionary in g.portals:
			if p["to"] == id:
				g.target = p["tile"]     # the last step walked, so the door takes the still
		step = 2
		t = 0.0
	elif step == 2 and t > 3.0:
		var dir := OS.get_environment("SHOT_DIR")
		root.get_texture().get_image().save_png((dir if dir != "" else "/tmp").path_join("t128_%s.png" % id))
		print("t128_shots done: ", g.map_id)
		quit(0)
		return true
	return false
