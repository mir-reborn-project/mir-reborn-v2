# T146: light and mood below ground, the draft's shots (not in run_all.sh; xvfb-run, 1920x1080):
#   SHOT_DIR=<dir> xvfb-run -a -s "-screen 0 1920x1080x24" godot --rendering-driver opengl3 --resolution 1920x1080 --path . -s tools/tests/t146_shots.gd
# On each floor of T146_ONLY (default: each dungeon's first and last), two shots 1:1 from the game camera: "way", the
# hero a few tiles down-screen of the way down (`>`: its light), and "run", the hero where the most torches stand
# within 9 (the sconces, their pools, the motes; on the wet floors the shimmer, drips and mist). Saves t146_<id>_<way|run>.png.
extends SceneTree
const IDS := ["warrens", "warrens_3", "hollow", "hollow_4"]
var g
var t := 0.0
var step := -1
var next_at := 2.0
var shots: Array = []   # [floor id, "way" | "run"]


func _initialize() -> void:
	g = load("res://main.tscn").instantiate()
	root.add_child(g)
	var only := OS.get_environment("T146_ONLY")
	for id: String in IDS if only == "" else Array(only.split(",")):
		shots.append([id, "way"])
		shots.append([id, "run"])


func walkable_near(at: Vector2i) -> Vector2i:
	for r in range(0, 6):
		for j in range(-r, r + 1):
			for i in range(-r, r + 1):
				var c := at + Vector2i(i, j)
				if c.x > 0 and c.y > 0 and c.x < g.map_w and c.y < g.map_h and not g.is_solid(c) and g.map_def["rows"][c.y][c.x] == ".":
					return c
	return at


func spot(kind: String) -> Vector2i:
	var down: Vector2i = g.markers.get(">", Vector2i(g.map_w / 2, g.map_h / 2))
	if kind == "way":
		return walkable_near(down + Vector2i(2, 2))
	var up: Vector2i = g.markers.get("<", Vector2i(-99, -99))
	var best := Vector2i(g.map_w / 2, g.map_h / 2)
	var most := -1
	for tt: Vector2i in g.world.torch_at:
		if g.cheb(tt - up) < 16 or g.cheb(tt - down) < 16:
			continue
		var n := 0
		for o: Vector2i in g.world.torch_at:
			if g.cheb(o - tt) <= 9:
				n += 10
		if g.map_def.has("air"):     # a wet floor: by its water (the shimmer, drips and mist)
			for j in range(-6, 7):
				for i in range(-6, 7):
					var c := tt + Vector2i(i, j)
					if c.x >= 0 and c.y >= 0 and c.x < g.map_w and c.y < g.map_h and g.map_def["rows"][c.y][c.x] == "~":
						n += 1
		if n > most:
			most = n
			best = tt
	return walkable_near(best + Vector2i(3, 3))


func _process(delta: float) -> bool:
	t += delta
	if step >= 0 and step < shots.size():
		g.camera.zoom = Vector2.ONE
		g.hud.visible = false
	if t < next_at:
		return false
	if step >= 0:
		var dir := OS.get_environment("SHOT_DIR")
		var name: String = "t146_%s_%s.png" % shots[step]
		root.get_texture().get_image().save_png((dir if dir != "" else "/tmp").path_join(name))
		print("saved ", name)
	step += 1
	if step == shots.size():
		print("PASS t146_shots")
		return true
	if step == 0 or shots[step][0] != shots[step - 1][0]:
		g.load_map(shots[step][0], "S")
	var at := spot(shots[step][1])
	g.player = at; g.draw_grid = Vector2(at); g.target = at
	g.world.update_sectors(true)
	for m: Dictionary in g.monsters:     # the floor's light, not a fight
		(m["spr"] as Node).queue_free()
	g.monsters.clear()
	next_at = t + 3.0
	return false
