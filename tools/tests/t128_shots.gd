# T128: inside the Netmender's Cottage by day, the town dimmed round it, walked in by the door (not in run_all.sh):
#   SHOT_DIR=<dir> xvfb-run -a -s "-screen 0 1920x1080x24" godot --rendering-driver opengl3 --resolution 1920x1080 --fixed-fps 60 --path . -s tools/tests/t128_shots.gd
# SHOT_ID picks another room (an Interiors.LIST id, "inn", or "lighthouse_top": in by the door and up the stair).
# SHOT_TIME is the hour as day_night.gd counts it (0.5 midday, the default; 0.0 midnight).
extends SceneTree
var g
var step := 0
var wait := 30      # frames to the next step
var shot := OS.get_environment("SHOT_ID")


func _initialize() -> void:
	shot = shot if shot != "" else "cottage_west"
	# Nothing is drawn while it waits (needs --fixed-fps; take this out if the game gets GPU particles, which only move on
	# drawn frames). On again for the door, whose still is a drawn frame, and for the last frames before the shot.
	RenderingServer.render_loop_enabled = false
	g = load("res://main.tscn").instantiate()
	root.add_child(g)


func portal(to: String) -> Vector2i:
	for p: Dictionary in g.portals:
		if p["to"] == to:
			return p["tile"]
	return Vector2i(-1, -1)


func stand(at: Vector2i) -> void:
	g.player = at
	g.draw_grid = Vector2(at)
	g.target = at
	g.camera.position = g.grid_to_screen(g.draw_grid)


func _process(_delta: float) -> bool:
	g.daynight.paused = true
	var hour := OS.get_environment("SHOT_TIME")
	g.daynight.time = float(hour) if hour != "" else 0.5
	wait -= 1
	if wait > 0:
		return false
	var id := "lighthouse" if shot == "lighthouse_top" else shot      # the door walked in by
	match step:
		0:
			stand(portal(id) + Vector2i(0, 1))
			g.world.update_sectors(true)
			wait = 30
		1:
			RenderingServer.render_loop_enabled = true
			g.target = portal(id)     # the last step walked, so the door takes the still
		2:
			if g.map_id != id:
				if wait < -120:
					print("t128_shots: the door to ", id, " never opened")
					quit(1)
				return false
			RenderingServer.render_loop_enabled = false
			if shot != id:
				stand(portal(shot))
				g.check_portal()
			wait = 30
		3:
			if g.banner_t > 0.0 or not g.banner_queue.is_empty():     # the place's name has faded
				return false
			RenderingServer.render_loop_enabled = true
			wait = 5
		4:
			var dir := OS.get_environment("SHOT_DIR")
			var hr := "" if hour == "" else "_" + hour
			root.get_texture().get_image().save_png((dir if dir != "" else "/tmp").path_join("t128_%s%s.png" % [shot, hr]))
			print("t128_shots done: ", g.map_id)
			quit(0)
			return true
	step += 1
	return false
