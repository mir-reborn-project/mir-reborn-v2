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
	g.skills.teach(["iron_skin"])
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
	_t182()
	if fails.is_empty():
		print("PASS hud")
	else:
		print("FAIL hud: ", fails)
	quit(0 if fails.is_empty() else 1)
	return true


# T182: opening a panel closes the others; a stone cannot be worn.
func _t182() -> void:
	g.load_map("saltmere", "S")
	var open := func() -> Array:
		var out: Array = []
		var all := {"bag": g.bag_ui, "talents": g.talent_ui, "map": g.map_view, "shop": g.shop_ui, "trainer": g.train_ui,
			"quest": g.quest_ui, "boat": g.boat, "salts": g.hud.salt_panel}
		for k: String in all:
			if all[k].visible:
				out.append(k)
		return out
	var boatman: Dictionary = g.npcs.filter(func(n): return n["kind"] == "boatman")[0]
	g.boat.open(boatman)
	g.toggle_bag()
	check(open.call() == ["bag"], "T182 3.8: the Bag closes the boat's offer (%s)" % [open.call()])
	g.toggle_bag()
	g.hud.salt_button.pressed.emit()
	g.toggle_bag()
	check(open.call() == ["bag"], "T182 3.8: the Bag closes the salts (%s)" % [open.call()])
	g.toggle_map()
	g.open_shop(g.npcs.filter(func(n): return n["kind"] == "merchant")[0])
	check(open.call() == ["shop"], "T182 3.8: the shop closes the map (%s)" % [open.call()])
	g.hud.salt_button.pressed.emit()
	check(open.call() == ["salts"], "T182 3.8: the salts close the shop (%s)" % [open.call()])
	g.boat.open(boatman)
	check(open.call() == ["boat"], "T182 3.8: the boat's offer closes the salts (%s)" % [open.call()])
	g.toggle_talents()
	check(open.call() == ["talents"], "T182 3.8: Talents closes the boat's offer (%s)" % [open.call()])
	g.toggle_talents()
	g.inv.clear_bag()
	g.inv.add("toadstone_rough")
	g.inv.add("ashwood_sabre")
	g.toggle_bag()
	g.bag_ui._select({"bag": g.inv.bag.find("toadstone_rough")})
	check(g.bag_ui.action_button.disabled and g.bag_ui.details.text.contains("Set it in Talents"), "T182 3.10: a stone's Equip is off and says where it goes")
	g.bag_ui._select({"bag": g.inv.bag.find("ashwood_sabre")})
	check(not g.bag_ui.action_button.disabled, "T182 3.10: a sword's Equip is on")
	g.toggle_bag()
	g.inv.clear_bag()
