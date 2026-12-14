# T71: each generated floor (data/dungeons.gd) from the game camera, zoomed out over its middle (not in run_all.sh; needs xvfb-run).
# T133: then three routes on the Deep Runs at 1:1, `route_<n>.png` (its start, the middle of the way to `>`, the
# gauntlet's start): the game no longer overrides the zoom, so the camera is set here once a map has loaded.
#   SHOT_DIR=<dir> xvfb-run -a -s "-screen 0 1920x1080x24" godot --rendering-driver opengl3 --resolution 1920x1080 --path . -s tools/tests/floor_shots.gd
extends SceneTree
var g
var t := 0.0
var step := -1
var next_at := 2.0
var ids: Array = []
var routes: Array[Vector2i] = []
var route_step := -1
const ZOOM := 0.3
func _initialize() -> void:
	g = load("res://main.tscn").instantiate()
	root.add_child(g)
	ids = g.world.Dungeons.FLOORS.keys()
func _process(delta: float) -> bool:
	t += delta
	if step >= 0 and step < ids.size():
		g.camera.zoom = Vector2.ONE * ZOOM
		g.hud.visible = false
	elif route_step >= 0:
		g.camera.zoom = Vector2.ONE
		g.hud.visible = false
	if t < next_at:
		return false
	var dir := OS.get_environment("SHOT_DIR")
	dir = dir if dir != "" else "/tmp"
	if route_step >= 0:
		root.get_texture().get_image().save_png(dir.path_join("route_%d.png" % route_step))
		print("saved route ", route_step)
		route_step += 1
		if route_step == routes.size():
			return true
		g.player = routes[route_step]; g.draw_grid = Vector2(g.player); g.target = g.player
		next_at = t + 1.5
		return false
	if step >= 0:
		root.get_texture().get_image().save_png(dir.path_join("floor_game_" + ids[step] + ".png"))
		print("saved ", ids[step])
	step += 1
	if step == ids.size():
		g.load_map("warrens_2", "S")
		g.god_mode = true
		var path: Array[Vector2i] = g.path_to(g.player, g.markers[">"])
		routes = [path[0], path[path.size() * 2 / 5], path[maxi(path.size() - 50, 0)]]
		route_step = 0
		g.player = routes[0]; g.draw_grid = Vector2(g.player); g.target = g.player
		next_at = t + 2.0
		return false
	g.load_map(ids[step], "S")
	var mid := Vector2i(g.map_w / 2, g.map_h / 2)
	g.player = mid; g.draw_grid = Vector2(mid); g.target = mid
	g.camera.zoom = Vector2.ONE * ZOOM
	next_at = t + 2.0
	return false
