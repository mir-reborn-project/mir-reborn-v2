extends SceneTree
# gym_hills's shots (owner request, 2026-12-04; not in run_all.sh): heights on the flat plane (elevation.gd) from the
# game camera, the tiles in data/gym_hills.gd SHOTS. Saves to $SHOT_DIR (default /tmp); $SHOTS=a,b takes only those.
# Also checks a tap finds the tile under it on the slopes (screen_to_grid through the heights): "PASS taps".
#   xvfb-run -a -s "-screen 0 1920x1080x24" <godot> --resolution 1920x1080 --rendering-driver opengl3 \
#     --path . -s tools/tests/hills_preview.gd
# Shape the land in tools/gym_hills.py, run it, run this, look, adjust. GYM=gym_blend shoots tools/gym_blend.py's map
# (the hills with the rock kit) from its own SHOTS.
var g
var t := 0.0
var step := -1
var next_at := 2.5
var gym := OS.get_environment("GYM") if OS.get_environment("GYM") != "" else "gym_hills"
var shots: Array = load("res://data/%s.gd" % gym).SHOTS.duplicate()
func _initialize() -> void:
	var only := OS.get_environment("SHOTS")
	if only != "":
		shots = shots.filter(func(s: Array) -> bool: return s[0] in only.split(","))
	g = load("res://main.tscn").instantiate()
	root.add_child(g)
func _process(delta: float) -> bool:
	t += delta
	if step == -1 and t > 1.0 and g.map_id != gym:
		g.daynight.paused = true
		g.daynight.time = 0.5
		g.load_map(gym, "S")
		for sy in range(ceili(g.map_h / 16.0)):      # every sector, so the zoomed-out shots have no black
			for sx in range(ceili(g.map_w / 16.0)):
				if not g.world.built.has(Vector2i(sx, sy)):
					g.world.build_sector(Vector2i(sx, sy))
		g.world.all_built = true                     # and none freed while the camera moves
		var bad := 0
		for y in range(2, g.map_h - 2, 3):
			for x in range(2, g.map_w - 2, 3):
				if g.screen_to_grid(g.grid_to_screen(Vector2(x, y))) != Vector2i(x, y):
					bad += 1
		print("PASS taps" if bad == 0 else "FAIL taps: %d tiles" % bad)
	if step >= 0 and step < shots.size():   # held every frame: the game's first frames set the camera and HUD up
		g.camera.zoom = Vector2.ONE * shots[step][2]
		g.hud.visible = shots[step][2] == 1.0
	if t < next_at:
		return false
	if step >= 0:
		var dir := OS.get_environment("SHOT_DIR")
		root.get_texture().get_image().save_png((dir if dir != "" else "/tmp").path_join(shots[step][0] + ".png"))
		print("saved ", shots[step][0], " zoom ", g.camera.zoom)
	step += 1
	if step == shots.size():
		return true
	var p: Vector2i = shots[step][1]
	g.player = p; g.draw_grid = Vector2(p); g.target = p
	g.camera.zoom = Vector2.ONE * shots[step][2]
	g.hud.visible = shots[step][2] == 1.0
	next_at = t + (float(OS.get_environment("SHOT_WAIT")) if OS.get_environment("SHOT_WAIT") != "" else 1.5)   # (T134: the camera lags a long hop)
	return false
