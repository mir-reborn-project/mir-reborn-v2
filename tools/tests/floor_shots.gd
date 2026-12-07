# T71: each generated floor (data/dungeons.gd) from the game camera, zoomed out over its middle (not in run_all.sh; needs xvfb-run).
#   SHOT_DIR=<dir> xvfb-run -a -s "-screen 0 1920x1080x24" godot --rendering-driver opengl3 --resolution 1920x1080 --path . -s tools/tests/floor_shots.gd
extends SceneTree
var g
var t := 0.0
var step := -1
var next_at := 2.0
var ids: Array = []
func _initialize() -> void:
	g = load("res://main.tscn").instantiate()
	root.add_child(g)
	ids = g.world.Dungeons.FLOORS.keys()
func _process(delta: float) -> bool:
	t += delta
	if step >= 0 and step < ids.size():
		g.camera.zoom = Vector2.ONE * 0.5
		g.hud.visible = false
	if t < next_at:
		return false
	if step >= 0:
		var dir := OS.get_environment("SHOT_DIR")
		root.get_texture().get_image().save_png((dir if dir != "" else "/tmp").path_join("floor_game_" + ids[step] + ".png"))
		print("saved ", ids[step])
	step += 1
	if step == ids.size():
		return true
	g.load_map(ids[step], "S")
	var mid := Vector2i(g.map_w / 2, g.map_h / 2)
	g.player = mid; g.draw_grid = Vector2(mid); g.target = mid
	g.camera.zoom = Vector2.ONE * 0.5
	next_at = t + 2.0
	return false
