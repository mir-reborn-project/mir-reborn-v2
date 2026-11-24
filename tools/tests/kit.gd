# T91: the town kit. Loads gym_town_kit and checks it has one building per piece (the kit table's
# entries), each drawing its own bld_kit_<id> texture. With a display and $SHOT_DIR set it also saves
# the whole gym from the game camera zoomed out (town_kit.png).
#   godot --headless --path . --fixed-fps 60 -s tools/tests/kit.gd
extends SceneTree
const Props := preload("res://data/props.gd")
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
		g.load_map("gym_town_kit", "S")
		check(g.map_id == "gym_town_kit", "gym loads")
		var kit: Dictionary = g.map_def["kit"]
		check(kit.size() >= 13, "kit table lists the new pieces, the slice's four and the one-offs (%d)" % kit.size())
		check(g.buildings.size() == kit.size(), "one building per piece (%d of %d)" % [g.buildings.size(), kit.size()])
		for b: Dictionary in g.buildings:
			var r: Rect2i = b["rect"]
			var id: String = kit.get(r.position, "")
			check(id != "", "building at %s is in the table" % r.position)
			var tex: Texture2D = g.ttex("bld_kit_" + id)
			check(tex != null and (b["slices"][0] as Sprite2D).texture == tex, "%s draws bld_kit_%s" % [r.position, id])
			check(Props.ANCHORS.has("saltmere/bldshadow_kit_" + id), "%s has its shadow anchor" % id)
		g.player = Vector2i(20, 36); g.draw_grid = Vector2(20, 36); g.target = g.player
		g.camera.zoom = Vector2(0.27, 0.27)
		g.camera.offset = Vector2(816, -560)
		t = 0.0
		return false
	if step == 1:
		if t < 1.5:
			return false
		if not has_meta("hidden"):    # hide the HUD, then let a few frames draw before the shot
			set_meta("hidden", true)
			g.hud.visible = false
			t = 0.0
			return false
		var dir := OS.get_environment("SHOT_DIR")
		if dir != "" and DisplayServer.get_name() != "headless":
			await RenderingServer.frame_post_draw
			root.get_texture().get_image().save_png(dir.path_join("town_kit.png"))
		if fails.is_empty():
			print("PASS kit")
			quit(0)
		else:
			print("FAIL kit: ", ", ".join(fails))
			quit(1)
	return false
