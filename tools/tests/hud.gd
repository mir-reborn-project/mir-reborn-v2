# HUD test (T45): the HP gauge follows hp / max, a cast shows a cooldown sweep,
# tapping the potion ring drinks one.
#   godot --headless --path . --fixed-fps 60 -s tools/tests/hud.gd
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
	if t < 0.3 or step > 0:
		return false
	step = 1
	var h = g.hud
	g.hero_hp = g.max_hp()
	g.hero_hp -= g.max_hp() / 4
	g.update_ui(0.016)
	var fill: float = h.hp_mat.get_shader_parameter("fill")
	check(absf(fill - float(g.hero_hp) / g.max_hp()) < 0.001, "HP gauge fill is hp / max (%.3f)" % fill)
	g.talents.ranks["iron_skin"] = 1
	g.rebuild_ability_row()
	g.abilities.clear()
	g.hero_mp = g.max_mp()
	check(g.ability_buttons.has("iron_skin"), "iron_skin ring exists")
	check(g.use_ability("iron_skin"), "iron_skin casts")
	g.update_ui(0.016)
	check(h.sweeps["iron_skin"].value > 0.0, "ring shows a sweep (%.2f)" % h.sweeps["iron_skin"].value)
	g.inv.potions = 2
	g.potion_cd = 0.0
	g.hero_hp = g.max_hp() / 2
	h.potion_button.pressed.emit()
	check(g.inv.potions == 1, "potion ring drinks one (left %d)" % g.inv.potions)
	# T63: the minimap on a 320x320 map
	var big: Dictionary = g.Maps.MAPS["saltmere"].duplicate()
	var rows: Array = []
	for ty in 4:
		for r: String in (g.Maps.MAPS["saltmere"]["rows"] as Array).slice(g.Maps.TOWN.y, g.Maps.TOWN.y + 80):
			var row := r.rpad(256).substr(g.Maps.TOWN.x, 80).replace("S", ".")
			rows.append(row.repeat(4))
	big["rows"] = rows
	g.load_map("saltmere", "S")
	var start: Vector2i = g.player
	g.world.load_map_def("big", big, start - g.Maps.TOWN + Vector2i(80, 80))
	var mm = g.minimap
	check(g.map_w == 320 and mm.windowed(), "320x320 map gets the window minimap")
	check(mm.view().size == Vector2(64, 64), "window is 64x64 tiles")
	var v0: Rect2 = mm.view()
	var p0: Vector2i = g.player
	check(v0.has_point(Vector2(p0)), "window holds the hero")
	g.player = p0 + Vector2i(20, 12)
	g.draw_grid = Vector2(g.player)
	var v1: Rect2 = mm.view()
	check(v1.position == v0.position + Vector2(20, 12) and v1.has_point(Vector2(g.player)), "window follows the hero (%s -> %s)" % [v0.position, v1.position])
	check(mm.coords_text() == "Saltmere %d:%d" % [g.player.x, g.player.y], "coordinates read the hero's tile: " + mm.coords_text())
	check(mm.dsize.x < 190.0, "window minimap is about today's size (%.0f px)" % mm.dsize.x)
	check(not g.map_view.visible, "Map tab starts closed")
	g.toggle_map()
	check(g.map_view.visible, "Map tab opens")
	var click := InputEventMouseButton.new()
	click.button_index = MOUSE_BUTTON_LEFT
	click.pressed = true
	g.map_view._gui_input(click)
	check(not g.map_view.visible, "a tap closes the Map tab")
	# explored maps show only tiles walked near
	var ex: Dictionary = big.duplicate()
	ex["minimap"] = "explored"
	g.world.load_map_def("big_explored", ex, start - g.Maps.TOWN + Vector2i(80, 80))
	mm = g.minimap
	mm.track(g.player)
	var at: Vector2i = g.player
	var far := Vector2i(at.x + 30, at.y)
	check(mm.show_tile(at) and mm.show_tile(at + Vector2i(5, 0)), "tiles near the hero are shown")
	check(not mm.show_tile(at + Vector2i(7, 0)) and not mm.show_tile(far), "tiles not walked near are hidden")
	check(mm.shown.get_pixel(far.x, far.y).a == 0.0, "an unwalked pixel is still blank")
	g.player = at + Vector2i(0, 6)
	mm.track(g.player)
	check(mm.show_tile(at + Vector2i(0, 11)), "walking on reveals more")
	if fails.is_empty():
		print("PASS hud")
	else:
		print("FAIL hud: ", fails)
	quit(0 if fails.is_empty() else 1)
	return true
