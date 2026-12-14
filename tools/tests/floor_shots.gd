# T71: each generated floor (data/dungeons.gd) from the game camera, zoomed out over its middle (not in run_all.sh; needs xvfb-run).
#   SHOT_DIR=<dir> xvfb-run -a -s "-screen 0 1920x1080x24" godot --rendering-driver opengl3 --resolution 1920x1080 --path . -s tools/tests/floor_shots.gd
extends SceneTree
var g
var t := 0.0
var step := -1
var next_at := 2.0
var ids: Array = []
var route_t := 0.0
var route := -1          # T133: three routes at 1:1 on the Deep Runs: its start, a run 60 steps on, the gauntlet at `>`
var route_wait := 0.0
func _initialize() -> void:
	g = load("res://main.tscn").instantiate()
	root.add_child(g)
	ids = g.world.Dungeons.FLOORS.keys()
func _process(delta: float) -> bool:
	t += delta
	if step >= 0 and step < ids.size():
		g.camera.zoom = Vector2.ONE * 0.5
		g.hud.visible = false
	elif step >= ids.size():
		g.camera.zoom = Vector2.ONE
	if t < next_at:
		return false
	if step >= ids.size():
		return route_shots()
	if step >= 0:
		var dir := OS.get_environment("SHOT_DIR")
		root.get_texture().get_image().save_png((dir if dir != "" else "/tmp").path_join("floor_game_" + ids[step] + ".png"))
		print("saved ", ids[step])
	step += 1
	if step == ids.size():
		return route_shots()
	g.load_map(ids[step], "S")
	var mid := Vector2i(g.map_w / 2, g.map_h / 2)
	g.player = mid; g.draw_grid = Vector2(mid); g.target = mid
	g.camera.zoom = Vector2.ONE * 0.5
	next_at = t + 2.0
	return false


func route_shots() -> bool:
	if route >= 0:
		var dir := OS.get_environment("SHOT_DIR")
		root.get_texture().get_image().save_png((dir if dir != "" else "/tmp").path_join("floor_route_%d.png" % route))
		print("saved route ", route)
	route += 1
	if route == 3:
		return true
	g.load_map("warrens_2", "S")
	g.camera.zoom = Vector2.ONE
	g.hud.visible = false
	var down := Vector2i(-1, -1)
	for p: Dictionary in g.portals:
		if p.get("stair", false) and p.get("down", true):
			down = p["tile"]
	var path: PackedVector2Array = g.astar.get_point_path(g.markers["S"], down)
	var spot: Vector2i = [g.markers["S"], Vector2i(path[mini(70, path.size() - 1)]), Vector2i(path[maxi(path.size() - 30, 0)])][route]
	g.player = spot; g.draw_grid = Vector2(spot); g.target = spot
	next_at = t + 2.5
	return false
