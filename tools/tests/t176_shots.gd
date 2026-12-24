# T176: high ground and low, from the game camera (not in run_all.sh; xvfb-run):
#   SHOT_DIR=<dir> xvfb-run -a -s "-screen 0 1920x1080x24" godot --rendering-driver opengl3 --resolution 1920x1080 --path . --fixed-fps 10 -s tools/tests/t176_shots.gd
# The HUD hidden, each view at noon and at midnight (_n): the long view up the valley from the town's gate to the moor, a low
# meadow, the Ember scarp from below, the Downs' top, Ember's heath, and two of the hills (T161's dark patches). $SHOTS=a,b
# takes only those; $DAY=1 no nights.
extends SceneTree
# name, map, the hero's tile (the nearest walkable one), the camera's offset, its zoom
const SHOTS := [["valley", "saltmere", Vector2i(140, 98), Vector2.ZERO, 0.13], ["meadow", "saltmere", Vector2i(122, 160), Vector2.ZERO, 0.8],
	["scarp", "saltmere", Vector2i(121, 114), Vector2(0, -120), 0.8], ["downs", "saltmere", Vector2i(66, 90), Vector2.ZERO, 0.8],
	["ember", "saltmere", Vector2i(200, 40), Vector2.ZERO, 0.8], ["pines", "saltmere", Vector2i(70, 12), Vector2.ZERO, 0.6],
	["hills", "gym_hills", Vector2i(30, 30), Vector2.ZERO, 0.6]]
var g
var step := -1
var wait := 8
var shots := []


func _initialize() -> void:
	var only := OS.get_environment("SHOTS")
	for s: Array in SHOTS:
		if only == "" or s[0] in only.split(","):
			shots.append(s + [0.5])
			if OS.get_environment("DAY") == "":
				shots.append(s + [0.0])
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


func go() -> void:
	var s: Array = shots[step]
	if g.map_id != s[1]:
		g.load_map(s[1], "S")
	g.god_mode = true
	g.daynight.paused = true
	g.daynight.time = s[5]
	var p := land_near(s[2])
	g.player = p
	g.draw_grid = Vector2(p)
	g.target = p
	g.moving = false
	g.world.update_sectors(true)
	if s[4] < 0.5:      # every sector the picture reaches, not only those round him
		g.world.all_built = true
		for sy in range(-1, ceili(g.map_h / 16.0)):
			for sx in range(-1, ceili(g.map_w / 16.0) + 1):
				var k := Vector2i(sx, sy)
				var far: Vector2 = (g.grid_to_screen(Vector2(k * 16 + Vector2i(8, 8))) - g.grid_to_screen(Vector2(p)) - s[3]).abs()
				if far.x < 640.0 / s[4] + 900.0 and far.y < 360.0 / s[4] + 900.0 and not g.world.built.has(k):
					if k.x >= 0 and k.y >= 0 and k.x * 16 < g.map_w:
						g.world.build_sector(k)
	print("  %s at %s: %.2f m" % [s[0], p, g.elev.at(p.x, p.y) if g.elev != null else 0.0])
	wait = 12


func _process(_d: float) -> bool:
	if step >= 0:
		g.camera.zoom = Vector2.ONE * shots[step][4]
		g.camera.offset = shots[step][3]
		g.daynight.time = shots[step][5]
	for c in g.get_children():
		if c is CanvasLayer and c.layer > 1:
			c.visible = false
	wait -= 1
	if wait > 0:
		return false
	if step >= 0:
		var dir := OS.get_environment("SHOT_DIR")
		root.get_texture().get_image().save_png((dir if dir != "" else "/tmp").path_join(shots[step][0] + ("" if shots[step][5] == 0.5 else "_n") + ".png"))
	step += 1
	if step >= shots.size():
		return true
	go()
	return false
