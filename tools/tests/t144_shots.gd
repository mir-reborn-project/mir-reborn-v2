# T144: the Hollow Deep's set pieces from the game camera at 1:1, each where gen_dungeon.py set it (not in run_all.sh; xvfb-run):
#   SHOT_DIR=<dir> xvfb-run -a -s "-screen 0 1920x1080x24" godot --rendering-driver opengl3 --resolution 1920x1080 --path . -s tools/tests/t144_shots.gd
# Saves t144_<n>_<floor>_<piece>.png: the hero beside the first piece of each kind (a one-letter kind is a structure in the
# rows: the Crypts' coffins), and the Sunken Nave zoomed out.
extends SceneTree
const SHOTS := [["hollow", "lintel_", Vector2i(1, 2), 1.0], ["hollow", "slabs_", Vector2i(2, 3), 1.0],
	["hollow_2", "niche_", Vector2i(2, 3), 1.0], ["hollow_3", "K", Vector2i(1, 2), 1.0],
	["hollow_4", "column", Vector2i(2, 0), 1.0], ["hollow_4", "colfall_", Vector2i(1, -3), 1.0],
	["hollow_4", "pews_", Vector2i(1, 4), 1.0], ["hollow_4", "pews_", Vector2i(1, 4), 0.5]]
var g
var t := 0.0
var step := -1
var next_at := 2.0


func _initialize() -> void:
	g = load("res://main.tscn").instantiate()
	root.add_child(g)


# The top-left tile of the first piece whose id holds `kind`.
func piece_at(kind: String) -> Vector2i:
	if kind.length() == 1:
		var rows: Array = g.map_def.get("rows", [])
		for y in rows.size():
			var x := (rows[y] as String).find(kind)
			if x >= 0:
				return Vector2i(x, y)
	var rocks: Dictionary = g.map_def.get("rocks", {})
	var keys := rocks.keys()
	keys.sort()
	for k: Vector2i in keys:
		if (rocks[k] as String).contains(kind):
			return k
	return Vector2i(g.map_w / 2, g.map_h / 2)


# The walkable tile nearest `want`.
func walkable_near(want: Vector2i) -> Vector2i:
	for r in range(0, 11):
		for j in range(-r, r + 1):
			for i in range(-r, r + 1):
				var c := want + Vector2i(i, j)
				if g.astar.is_in_boundsv(c) and not g.astar.is_point_solid(c):
					return c
	return want


func _process(delta: float) -> bool:
	t += delta
	if step >= 0 and step < SHOTS.size():
		g.camera.zoom = Vector2.ONE * float(SHOTS[step][3])
		g.hud.visible = false
	if t < next_at:
		return false
	if step >= 0:
		var dir := OS.get_environment("SHOT_DIR")
		var name := "t144_%d_%s_%s.png" % [step, SHOTS[step][0], (SHOTS[step][1] as String).trim_suffix("_")]
		root.get_texture().get_image().save_png((dir if dir != "" else "/tmp").path_join(name))
		print("saved ", name)
	step += 1
	if step == SHOTS.size():
		print("PASS t144_shots")
		return true
	if step == 0 or SHOTS[step][0] != SHOTS[step - 1][0]:
		g.load_map(SHOTS[step][0], "S")
	var spot := walkable_near(piece_at(SHOTS[step][1]) + SHOTS[step][2])
	g.player = spot; g.draw_grid = Vector2(spot); g.target = spot
	g.world.update_sectors(true)
	next_at = t + 2.5
	return false
