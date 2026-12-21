# T166: Saltmere on the base, from the game camera (not in run_all.sh; xvfb-run):
#   SHOT_DIR=<dir> xvfb-run -a -s "-screen 0 1920x1080x24" godot --rendering-driver opengl3 --resolution 1920x1080 --path . -s tools/tests/t166_shots.gd
# At noon, the HUD hidden (T162's script, its views T166's draft): the valley from outside the north-east gate up toward
# the pass, the Warrens' mouth, the Hollow Deep's, the mill below the Millburn's fall, the Downs' south scarp, the marsh
# and the Salt's mouth, the town zoomed out, and the valley with both mouths. Prints the heights under each and FAIL if
# a tile beside the open sea is not at 0 m.
extends SceneTree
# name, the hero's tile (the nearest walkable one), the camera's offset, its zoom
const SHOTS := [["t166_valley_up", Vector2i(152, 170), Vector2(-200, -330), 0.4], ["t166_warrens", Vector2i(177, 91), Vector2(0, -140), 0.6],
	["t166_hollow", Vector2i(121, 26), Vector2(0, -140), 0.6], ["t166_mill", Vector2i(222, 64), Vector2(250, -250), 0.5],
	["t166_downs", Vector2i(62, 140), Vector2(0, -260), 0.45], ["t166_marsh", Vector2i(186, 224), Vector2(0, -20), 0.4],
	["t166_town", Vector2i(128, 205), Vector2(0, -150), 0.2], ["t166_mouths", Vector2i(150, 60), Vector2(-150, 0), 0.22]]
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
		print(("FAIL t166: %d tiles beside the open sea above 0 m" % bad) if bad else "PASS t166: the shore at 0 m")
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
		print("t166_shots done")
		quit(0)
		return true
	return false
