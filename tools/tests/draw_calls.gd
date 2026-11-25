# Draw-call breakdown in the town square: hides one layer at a time and prints
# what each was costing. Run like perf_render.gd.
extends SceneTree
const TOWN := preload("res://data/maps.gd").TOWN    # T65: Saltmere is a province; its town stands at TOWN
# Hides one layer at a time at the shore and reports how many draw calls it was costing.
var g
var t := 0.0
var phase := 0
var base := 0
var tests := []
func _initialize() -> void:
	g = load("res://main.tscn").instantiate()
	root.add_child(g)
func dc() -> int:
	return int(Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME))
func show_layer(name: String, vis: bool) -> void:
	match name:
		"water": g.water_root.visible = vis
		"ground": g.ground_root.visible = vis
		"decals": g.decal_root.visible = vis
		"fx": g.fx_layer.visible = vis
		"overlay": g.overlay.visible = vis
		"post": g.light_rect.visible = vis
		_:
			for c in g.actors.get_children():
				var kind := "other"
				if c.get_script() != null and str(c.get_script().resource_path).is_empty():
					kind = "wall" if c.has_method("_draw") and "h" in c else "other"
				if c is Sprite2D:
					kind = "slice" if c.region_enabled else ("prop" if g.props_by_tile.values().has(c) else "character")
				elif "top_cell" in c:
					kind = "wall"
				if kind == name:
					c.visible = vis
func _process(delta: float) -> bool:
	t += delta
	if phase == 0 and t > 1.0:
		g.player = Vector2i(30, 57) + TOWN; g.draw_grid = Vector2(g.player); g.target = g.player
		tests = ["water", "ground", "decals", "fx", "wall", "prop", "slice", "character", "overlay", "post"]
		phase = 1
	elif phase == 1 and t > 2.5:
		base = dc(); print("town plaza total: ", base); phase = 2
	elif phase >= 2:
		var i := phase - 2
		if i >= tests.size() * 2:
			quit(); return false
		var name: String = tests[i / 2]
		if i % 2 == 0:
			show_layer(name, false)
		else:
			print("  %-10s %4d" % [name, base - dc()])
			show_layer(name, true)
		phase += 1
	return false
