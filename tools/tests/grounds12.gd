# T62: ground.gdshader blends up to 12 grounds a map. Loads gym_grounds12 (twelve stripes of
# ground) and checks the splat material holds all twelve (three weight textures, 12 layers).
# With a display and $SHOT_DIR set it also saves the gym's shot (grounds12.png).
#   godot --headless --path . --fixed-fps 60 -s tools/tests/grounds12.gd
extends SceneTree
var g
var t := 0.0
var step := 0
var fails: Array[String] = []
func _initialize() -> void:
	g = load("res://main.tscn").instantiate()
	root.add_child(g)
func check(ok: bool, what: String) -> void:
	print(("ok   " if ok else "FAIL ") + what)
	if not ok:
		fails.append(what)
func _process(delta: float) -> bool:
	t += delta
	if t < 0.3:
		return false
	if step == 0:
		step = 1
		g.daynight.paused = true
		g.daynight.time = 0.5
		g.load_map("gym_grounds12", "S")
		check(g.map_id == "gym_grounds12", "gym loads")
		check(g.ground_names.size() == 12, "twelve grounds (%d)" % g.ground_names.size())
		var m: ShaderMaterial = g.splat_mat
		check(m != null, "splat material built (no 'blends at most' error)")
		if m != null:
			check(m.get_shader_parameter("weights2") != null, "third weights texture set")
			check((m.get_shader_parameter("mat_info") as PackedVector4Array).size() == 12, "mat_info has 12 entries")
			var arr: Texture2DArray = m.get_shader_parameter("grounds")
			check(arr != null and arr.get_layers() == 12, "grounds array has 12 layers")
		# every ground index 0..11 is used by some tile
		var seen := {}
		for v in g.ground:
			seen[v] = true
		check(seen.size() == 12 and not seen.has(-1), "all twelve grounds painted, no gaps (%d)" % seen.size())
		g.player = Vector2i(6, 5); g.draw_grid = Vector2(6, 5); g.target = g.player
		t = 0.0
		return false
	if step == 1:
		if t < 1.0:
			return false
		var dir := OS.get_environment("SHOT_DIR")
		if dir != "" and DisplayServer.get_name() != "headless":
			root.get_texture().get_image().save_png(dir.path_join("grounds12.png"))
		if fails.is_empty():
			print("PASS grounds12")
			quit(0)
		else:
			print("FAIL grounds12: ", ", ".join(fails))
			quit(1)
	return false
