extends SceneTree
# gym_cove's shots (owner request, 2026-12-04; not in run_all.sh): a north-Cornish coast at Mir's scale, from the game
# camera. Saves to $SHOT_DIR (default /tmp): cove_all (zoomed far out), cove_bay, cove_beach, cove_valley, cove_head,
# cove_tiers, cove_moor, cove_cliffs; $SHOTS=a,b takes only those.
#   xvfb-run -a -s "-screen 0 1920x1080x24" <godot> --resolution 1920x1080 --rendering-driver opengl3 \
#     --path . -s tools/tests/cove_preview.gd
# Place in tools/gym_cove.py, run it, run this, look, adjust.
var g
var t := 0.0
var step := -1
var next_at := 2.5
var shots := [["cove_all", Vector2i(66, 66), 0.2], ["cove_bay", Vector2i(92, 78), 0.42],
	["cove_beach", Vector2i(83, 80), 1.0], ["cove_valley", Vector2i(83, 64), 1.0], ["cove_head", Vector2i(83, 51), 1.0],
	["cove_tiers", Vector2i(44, 92), 0.4], ["cove_moor", Vector2i(30, 40), 0.6], ["cove_cliffs", Vector2i(108, 74), 0.5]]
func _initialize() -> void:
	var only := OS.get_environment("SHOTS")
	if only != "":
		shots = shots.filter(func(s: Array) -> bool: return s[0] in only.split(","))
	g = load("res://main.tscn").instantiate()
	root.add_child(g)
func _process(delta: float) -> bool:
	t += delta
	if step == -1 and t > 1.0 and g.map_id != "gym_cove":
		g.daynight.paused = true
		g.daynight.time = 0.5
		g.load_map("gym_cove", "S")
		for sy in range(ceili(g.map_h / 16.0)):      # every sector, so the zoomed-out shots have no black
			for sx in range(ceili(g.map_w / 16.0)):
				if not g.world.built.has(Vector2i(sx, sy)):
					g.world.build_sector(Vector2i(sx, sy))
		g.world.all_built = true                     # and none freed while the camera moves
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
	next_at = t + 1.5
	return false
