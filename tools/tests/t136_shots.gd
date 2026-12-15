# T136: each of the seven floors at 1:1 from the game camera, where its clutter is thickest (not in run_all.sh; xvfb-run):
#   SHOT_DIR=<dir> xvfb-run -a -s "-screen 0 1920x1080x24" godot --rendering-driver opengl3 --resolution 1920x1080 --path . -s tools/tests/t136_shots.gd
# T136_ONLY=warrens,hollow_2 shoots only those floors. Saves t136_<id>.png.
extends SceneTree
const CLUTTER := "NFUKYrtjlezo%"
const IDS := ["warrens", "warrens_2", "warrens_3", "hollow", "hollow_2", "hollow_3", "hollow_4"]
var g
var t := 0.0
var step := -1
var next_at := 2.0
var ids: Array = []


func _initialize() -> void:
	g = load("res://main.tscn").instantiate()
	root.add_child(g)
	var only := OS.get_environment("T136_ONLY")
	ids = IDS.filter(func(i: String) -> bool: return only == "" or i in only.split(","))


# The walkable tile with the most clutter within 7, at least 12 from `<` (the entrance room has none).
func busiest() -> Vector2i:
	var rows: Array = g.map_def["rows"]
	var best := Vector2i(g.map_w / 2, g.map_h / 2)
	var most := -1
	var up: Vector2i = g.markers.get("<", Vector2i(-99, -99))
	for y in range(8, g.map_h - 8, 3):
		for x in range(8, g.map_w - 8, 3):
			if rows[y][x] != "." or absi(x - up.x) + absi(y - up.y) < 12:
				continue
			var n := 0
			for j in range(-7, 8):
				for i in range(-7, 8):
					if CLUTTER.contains(rows[y + j][x + i]):
						n += 1
			if n > most:
				most = n
				best = Vector2i(x, y)
	return best


func _process(delta: float) -> bool:
	t += delta
	if step >= 0 and step < ids.size():
		g.camera.zoom = Vector2.ONE
		g.hud.visible = false
	if t < next_at:
		return false
	if step >= 0:
		var dir := OS.get_environment("SHOT_DIR")
		root.get_texture().get_image().save_png((dir if dir != "" else "/tmp").path_join("t136_" + ids[step] + ".png"))
		print("saved ", ids[step])
	step += 1
	if step == ids.size():
		print("PASS t136_shots")
		return true
	g.load_map(ids[step], "S")
	var spot := busiest()
	g.player = spot; g.draw_grid = Vector2(spot); g.target = spot
	g.world.update_sectors(true)
	for m: Dictionary in g.monsters:     # the floor's look, not a fight
		(m["spr"] as Node).queue_free()
	g.monsters.clear()
	next_at = t + 3.0
	return false
