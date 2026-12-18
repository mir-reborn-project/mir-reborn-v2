extends SceneTree
# T147's shots (not in run_all.sh; xvfb-run, 1920x1080): gym_slope (a ramp between two rooms, the test before the floor)
# and the Deep Runs falling 5 m from `<` to `>` (tools/gen_dungeon.py floor_heights): the floor zoomed out (lit up, its
# ambient raised so its shape reads), a ramp half way along the way at 0.5, and the way down at 1:1. Also "PASS taps":
# a tap finds the floor tile under it on both maps (screen_to_grid through the heights).
#   SHOT_DIR=<dir> xvfb-run -a -s "-screen 0 1920x1080x24" godot --rendering-driver opengl3 --resolution 1920x1080 \
#     --path . -s tools/tests/t147_shots.gd        (T147_ONLY=t147_gym,t147_down takes only those)
var g
var t := 0.0
var step := -1
var next_at := 2.0
# name, map, where (a tile; "mid" the map's middle; "way:<share>" that far along the way from the start to `>`), zoom, lit
# (draft 2, the Surveyor: the floor zoomed out as played too, a ramp's wall at 1:1, the way down lit up to judge its meeting)
var shots: Array = [["t147_gym", "gym_slope", Vector2i(24, 10), 0.55, false], ["t147_all", "warrens_2", "mid", 0.15, true],
	["t147_all_played", "warrens_2", "mid", 0.15, false], ["t147_ramp", "warrens_2", "way:0.5", 0.5, false],
	["t147_wall", "warrens_2", Vector2i(112, 110), 1.0, false], ["t147_down", "warrens_2", "way:0.87", 1.0, true]]


func _initialize() -> void:
	var only := OS.get_environment("T147_ONLY")
	if only != "":
		shots = shots.filter(func(s: Array) -> bool: return s[0] in only.split(","))
	g = load("res://main.tscn").instantiate()
	root.add_child(g)
	g.god_mode = true      # (the gauntlet stands round the way down)


func _process(delta: float) -> bool:
	t += delta
	if step >= 0 and step < shots.size():   # held every frame: the game's first frames set the camera and HUD up
		g.camera.zoom = Vector2.ONE * shots[step][3]
		g.hud.visible = false
	if t < next_at:
		return false
	if step >= 0:
		var dir := OS.get_environment("SHOT_DIR")
		root.get_texture().get_image().save_png((dir if dir != "" else "/tmp").path_join(shots[step][0] + ".png"))
		print("saved ", shots[step][0])
	step += 1
	if step == shots.size():
		print("PASS t147_shots")
		return true
	var s: Array = shots[step]
	if g.map_id != s[1]:
		g.load_map(s[1], "S")
		taps()
	g.map_def = g.map_def.duplicate()
	g.map_def["ambient"] = Color(0.8, 0.74, 0.7) if s[4] else (g.world.Dungeons.FLOORS[s[1]] if g.world.Dungeons.FLOORS.has(s[1]) else g.world.Gyms.GYMS[s[1]])["ambient"]
	if s[3] < 0.3:
		for sy in range(ceili(g.map_h / 16.0)):      # every sector, so the zoomed-out shot has no black
			for sx in range(ceili(g.map_w / 16.0)):
				if not g.world.built.has(Vector2i(sx, sy)):
					g.world.build_sector(Vector2i(sx, sy))
		g.world.all_built = true
	var p: Vector2i
	if s[2] is Vector2i:
		p = s[2]
	elif s[2] == "mid":
		p = Vector2i(g.map_w / 2, g.map_h / 2)
	else:
		var down := Vector2i(-1, -1)
		for q: Dictionary in g.portals:
			if q.get("stair", false) and q.get("down", true):
				down = q["tile"]
		var path: PackedVector2Array = g.astar.get_point_path(g.markers["S"], down)
		p = Vector2i(path[clampi(int(path.size() * float(String(s[2]).get_slice(":", 1))), 0, path.size() - 1)])
	g.player = p; g.draw_grid = Vector2(p); g.target = p
	next_at = t + 3.0
	return false


func taps() -> void:
	var bad := 0
	var rows: Array = g.map_def["rows"]
	for y in range(1, g.map_h - 1, 2):
		for x in range(1, g.map_w - 1, 2):
			var ch: String = (rows[y] as String)[x]
			if ch != "#" and ch != " " and g.screen_to_grid(g.grid_to_screen(Vector2(x, y))) != Vector2i(x, y):
				bad += 1
	print(("PASS taps " if bad == 0 else "FAIL taps: %d tiles on " % bad) + g.map_id)
