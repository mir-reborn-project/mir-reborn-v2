# T137: each landmark room from the game camera at 1:1, the hero standing in it (not in run_all.sh; xvfb-run):
#   SHOT_DIR=<dir> xvfb-run -a -s "-screen 0 1920x1080x24" godot --rendering-driver opengl3 --resolution 1920x1080 --path . -s tools/tests/t137_shots.gd
# NO_BANNER=1 hides the banner, LM_ONLY=<ids> shoots only those (T145). Saves t137_<landmark id>.png (and t137_<id>_far.png at zoom 0.6; t137_<id>_chest.png beside its chest at 1.6, no banner).
extends SceneTree
var g
var t := 0.0
var shots: Array = []     # [floor id, landmark, zoom]
var step := -1
var next_at := 2.0


func _initialize() -> void:
	g = load("res://main.tscn").instantiate()
	root.add_child(g)
	for id: String in load("res://data/dungeons.gd").FLOORS:
		for mk: Dictionary in load("res://data/dungeons.gd").FLOORS[id].get("landmarks", []):
			if OS.get_environment("LM_ONLY") != "" and not mk["id"] in OS.get_environment("LM_ONLY").split(","):
				continue
			shots.append([id, mk, 1.0])
			shots.append([id, mk, 0.6])
			if not (mk["chests"] as Array).is_empty():
				shots.append([id, mk, 1.6])


func _process(delta: float) -> bool:
	t += delta
	if step >= 0 and step < shots.size():
		g.camera.zoom = Vector2.ONE * float(shots[step][2])
		g.hud.visible = false
		if shots[step][2] > 1.0 or OS.get_environment("NO_BANNER") != "":     # T145: a layout's shots without the banner
			g.banner.text = ""
	if t < next_at:
		return false
	if step >= 0:
		var dir := OS.get_environment("SHOT_DIR")
		var name: String = "t137_" + shots[step][1]["id"] + {1.0: "", 0.6: "_far", 1.6: "_chest"}[shots[step][2]] + ".png"
		root.get_texture().get_image().save_png((dir if dir != "" else "/tmp").path_join(name))
		print("saved ", name)
	step += 1
	if step == shots.size():
		print("PASS t137_shots")
		return true
	var id: String = shots[step][0]
	var r: Rect2i = shots[step][1]["rect"]
	if g.map_id != id:
		g.load_map(id, "S")
	g.god_mode = true
	var rows: Array = g.map_def["rows"]
	var spot := Vector2i(-1, -1)        # the walkable tile nearest the room's middle, a little toward its door (down-screen)
	var aim := r.get_center() + Vector2i(1, 1)
	for y in range(r.position.y, r.end.y):
		for x in range(r.position.x, r.end.x):
			if rows[y][x] == "." and (spot.x < 0 or (Vector2i(x, y) - aim).length_squared() < (spot - aim).length_squared()):
				spot = Vector2i(x, y)
	if shots[step][2] > 1.0:       # beside the chest, down-screen of it
		var c: Vector2i = shots[step][1]["chests"][0]
		for d: Vector2i in [Vector2i(1, 1), Vector2i(0, 1), Vector2i(1, 0), Vector2i(-1, 1), Vector2i(1, -1)]:
			if rows[c.y + d.y][c.x + d.x] == ".":
				spot = c + d
				break
	g.player = spot; g.draw_grid = Vector2(spot); g.target = spot
	g.world.update_sectors(true)
	next_at = t + 3.0
	return false
