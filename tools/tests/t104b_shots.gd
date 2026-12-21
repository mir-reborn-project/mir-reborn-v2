# T104b: both wrecks on the south shore from the game camera (not in run_all.sh; xvfb-run):
#   SHOT_DIR=<dir> xvfb-run -a -s "-screen 0 1920x1080x24" godot --rendering-driver opengl3 --resolution 1920x1080 --path . -s tools/tests/t104b_shots.gd
# The hero on the sand west of each hull, the camera offset to frame the ship whole, at noon, 1:1: t104b_west.png (the Wreck
# of the Grey Margaret, (58, 243)) and t104b_east.png (Last light, (226, 243)); zoomed out to 0.5 (the beach round her): *_wide.png. Prints FAIL if a tile under a hull is walkable.
extends SceneTree
# name, the hero's tile, the camera's offset, its zoom
const SHOTS := [["t104b_west", Vector2i(52, 244), Vector2(420, 60), 1.0], ["t104b_east", Vector2i(220, 243), Vector2(372, 92), 1.0],
	["t104b_west_wide", Vector2i(52, 244), Vector2(420, -40), 0.5], ["t104b_east_wide", Vector2i(220, 243), Vector2(372, -10), 0.5]]
const WRECKS := [Vector2i(58, 243), Vector2i(226, 243)]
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
		var bad := 0
		for z in WRECKS:
			for dy in range(-3, 4):
				for dx in range(-6, 7):
					var p: Vector2i = z + Vector2i(dx, dy)
					if (g.map_def["rows"][p.y] as String)[p.x] == "]" and g.astar.is_in_boundsv(p) and not g.astar.is_point_solid(p):
						bad += 1
		print(("FAIL t104b: %d hull tiles walkable" % bad) if bad else "PASS t104b: the hulls are solid")
		step = 0
		t = 0.0
	if step >= 0 and step < SHOTS.size():
		var at: Vector2i = SHOTS[step][1]
		if moved != step:
			moved = step
			g.player = at
			g.draw_grid = Vector2(at)
			g.target = at
			g.world.update_sectors(true)
		g.daynight.paused = true
		g.daynight.time = 0.5
		g.camera.zoom = Vector2.ONE * SHOTS[step][3]
		g.camera.offset = SHOTS[step][2]
		g.hud.visible = false
		if t > 2.5:
			var dir := OS.get_environment("SHOT_DIR")
			root.get_texture().get_image().save_png((dir if dir != "" else "/tmp").path_join(SHOTS[step][0] + ".png"))
			step += 1
			t = 0.0
	if step >= SHOTS.size():
		print("t104b_shots done")
		quit(0)
		return true
	return false
