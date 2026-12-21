# T164: the Geographer's fixes from the game camera, before and after (not in run_all.sh; xvfb-run):
#   SHOT_DIR=<dir> SHOT_TAG=after xvfb-run -a -s "-screen 0 1920x1080x24" godot --rendering-driver opengl3 --resolution 1920x1080 --path . -s tools/tests/t164_shots.gd
# At noon, the HUD hidden: a beach's top (the town's east shore, the island), a bank (the Downs' burns), the moor's tarn,
# the marsh, a border that ran ruled (grass and heath north of the valley). tools/mockups/t164_draft.png is made from them.
extends SceneTree
# name, the hero's tile (the nearest walkable one), the camera's offset, its zoom
const SHOTS := [["beach", Vector2i(161, 232), Vector2(0, 40), 0.5], ["island", Vector2i(156, 256), Vector2(0, 0), 0.5],
	["bank", Vector2i(63, 132), Vector2(0, -40), 0.5], ["moor", Vector2i(32, 58), Vector2(0, -200), 0.45],
	["marsh", Vector2i(186, 224), Vector2(0, -20), 0.4], ["border", Vector2i(149, 19), Vector2(0, 0), 0.45]]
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
			root.get_texture().get_image().save_png((dir if dir != "" else "/tmp").path_join("t164_%s_%s.png" % [SHOTS[step][0], OS.get_environment("SHOT_TAG")]))
			step += 1
			t = 0.0
	if step >= SHOTS.size():
		print("t164_shots done")
		quit(0)
		return true
	return false
