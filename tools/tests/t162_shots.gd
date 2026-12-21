# T162: Saltmere's heights from the game camera (not in run_all.sh; xvfb-run):
#   SHOT_DIR=<dir> xvfb-run -a -s "-screen 0 1920x1080x24" godot --rendering-driver opengl3 --resolution 1920x1080 --path . -s tools/tests/t162_shots.gd
# At noon, the HUD hidden: t162_gate (outside the north gate, looking up-country to the ridge), t162_pass (the ridge's
# pass above the north-east gate), t162_valley (the valley's head and the mill), t162_bank (the meadows' river's bank at
# 1:1), t162_moor (the scarp and the moor's rise, zoomed out). Prints the heights under each and FAIL if a tile beside
# the sea is not at 0 m.
extends SceneTree
# name, the hero's tile (the nearest walkable one), the camera's offset, its zoom
const SHOTS := [["t162_gate", Vector2i(112, 194), Vector2(260, -300), 0.6], ["t162_pass", Vector2i(150, 178), Vector2(0, -260), 0.6],
	["t162_valley", Vector2i(228, 140), Vector2(-60, -120), 0.6], ["t162_bank", Vector2i(120, 138), Vector2(0, 0), 1.0],
	["t162_moor", Vector2i(100, 114), Vector2(300, -420), 0.35]]
var g
var t := 0.0
var step := -1
var moved := -1


func _initialize() -> void:
	g = load("res://main.tscn").instantiate()
	root.add_child(g)


func land_near(p: Vector2i) -> Vector2i:
	for r in 12:
		for dy in range(-r, r + 1):
			for dx in range(-r, r + 1):
				var q := p + Vector2i(dx, dy)
				if g.astar.is_in_boundsv(q) and not g.astar.is_point_solid(q):
					return q
	return p


func _process(delta: float) -> bool:
	t += delta
	if step == -1 and t > 1.0:
		var bad := 0
		var rows: Array = g.map_def["rows"]
		for y in range(1, rows.size() - 1):
			for x in range(1, (rows[0] as String).length() - 1):
				if (rows[y] as String)[x] != "~" and g.elev.at(x, y) > 0.0:
					for d in [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1)]:
						if (rows[y + d.y] as String)[x + d.x] == "~" and y + d.y >= 250:
							bad += 1
		print(("FAIL t162: %d tiles beside the open sea above 0 m" % bad) if bad else "PASS t162: the shore at 0 m")
		step = 0
		t = 0.0
	if step >= 0 and step < SHOTS.size():
		if moved != step:
			moved = step
			var at := land_near(SHOTS[step][1])
			g.player = at
			g.draw_grid = Vector2(at)
			g.target = at
			g.world.update_sectors(true)
			print("  %s at %s: %.2f m" % [SHOTS[step][0], at, g.elev.at(at.x, at.y)])
		g.daynight.paused = true
		g.daynight.time = 0.5
		g.camera.zoom = Vector2.ONE * SHOTS[step][3]
		g.camera.offset = SHOTS[step][2]
		g.hud.visible = false
		if t > 3.0:
			var dir := OS.get_environment("SHOT_DIR")
			root.get_texture().get_image().save_png((dir if dir != "" else "/tmp").path_join(SHOTS[step][0] + ".png"))
			step += 1
			t = 0.0
	if step >= SHOTS.size():
		print("t162_shots done")
		quit(0)
		return true
	return false
