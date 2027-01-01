extends Control
# Phone dev menu (T34): teleport, set the time of day, change level/gold, spawn monsters, tune
# lights, hear every sound (T40). Opened by the small "Dev" button in main.gd (const DEV_MENU).
# Tabs of big buttons; no polish. Not part of the game proper: it only pokes main.gd's variables.

const Maps := preload("res://data/maps.gd")
const Dungeons := preload("res://data/dungeons.gd")   # T71
const Interiors := preload("res://data/interiors.gd")
const MonsterTypes := preload("res://data/monster_types.gd")
const Sounds := preload("res://data/sounds.gd")
const Builds := preload("res://data/builds.gd")   # T125
const BTN_H := 64
const RUN_LEGS := [22, 26, 30]   # pictures a second of his run (owner, 2026-12-27: 22 was "a little uncanny")

var g                       # main.gd
var tab := "go"
var god := false
var go_entries: Array = []  # {"label", "map", "ch", "dist"}
var tabs := {}              # tab id -> ScrollContainer
var tab_buttons := {}
var info: Label
var time_slider: HSlider
var pause_button: Button
var time_note: Label
var elite_button: Button
var palette_button: Button
var picture_button: Button
var legs_button: Button
var god_button: Button
var outside_button: Button   # T128
var blur_button: Button      # T183
var build_level := 15       # T125: the level Hero -> Build loads at (8 or 15)
var build_level_button: Button
var light_box: VBoxContainer
var light_note: Label
var copy_text: TextEdit
var light_rows := 0
var notes_text: Label       # logbook.gd's
var voice_text: Label       # voice_note.gd's
var voice_send: Button
var voice_clear: Button
var sound_buttons := {}     # SOUNDS id -> its button (shows the file it last played)


func setup(game) -> void:
	g = game
	position = Vector2(120, 70)
	size = Vector2(1040, 570)
	var bg := Panel.new()
	bg.size = size
	add_child(bg)
	var x := 12.0
	for id: String in ["go", "time", "hero", "lights", "sound", "notes"]:
		var b := _button(id.capitalize(), Vector2(x, 10), Vector2(100, BTN_H), show_tab.bind(id))
		tab_buttons[id] = b
		x += 106.0
	_button("Close", Vector2(size.x - 162, 10), Vector2(150, BTN_H), func() -> void: visible = false)
	info = Label.new()
	info.position = Vector2(656, 20)
	info.add_theme_font_size_override("font_size", 18)
	add_child(info)
	_build_go()
	_build_time()
	_build_hero()
	_build_notes()
	_build_lights()
	_build_sound()
	show_tab("go")


func toggle() -> void:
	visible = not visible
	if visible:
		show_tab(tab)


func show_tab(id: String) -> void:
	tab = id
	for k: String in tabs:
		(tabs[k] as Control).visible = (k == id)
	if id == "time":
		time_slider.set_value_no_signal(g.daynight.time)
		pause_button.button_pressed = g.daynight.paused
		var dn: bool = g.map_def.get("day_night", false)
		time_note.text = "" if dn else "This map has no day and night."
	if id == "hero":
		palette_button.text = "Palette: " + ["off", "on", "on + dither"][g.inv.palette]
		picture_button.text = picture_text()
	if id == "lights":
		refresh_lights()
	if id == "notes":
		notes_text.text = g.logbook.text() if g.logbook != null else ""
		refresh_voice()
	var dev_info := "%s %s  L%d" % [g.map_id, g.player, g.inv.level]
	if id == "sound":
		dev_info = "%s %s\n%s" % [g.map_id, g.player, g.sound.ambience_id]
	info.text = dev_info


func _button(text: String, pos: Vector2, sz: Vector2, cb: Callable, parent: Node = self) -> Button:
	var b := Button.new()
	b.text = text
	b.position = pos
	b.custom_minimum_size = Vector2(0, BTN_H)
	b.size = sz
	b.focus_mode = Control.FOCUS_NONE
	b.add_theme_font_size_override("font_size", 22)
	b.pressed.connect(cb)
	parent.add_child(b)
	return b


# One scrolling page: returns the grid that holds its buttons.
func _page(id: String, cols := 4) -> GridContainer:
	var sc := ScrollContainer.new()
	sc.position = Vector2(12, 84)
	sc.size = Vector2(size.x - 24, size.y - 96)
	sc.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	add_child(sc)
	var grid := GridContainer.new()
	grid.columns = cols
	grid.add_theme_constant_override("h_separation", 8)
	grid.add_theme_constant_override("v_separation", 8)
	grid.custom_minimum_size = Vector2(size.x - 40, 0)
	sc.add_child(grid)
	tabs[id] = sc
	return grid


func _cell(grid: Container, text: String, cb: Callable) -> Button:
	var b := _button(text, Vector2.ZERO, Vector2(0, BTN_H), cb, grid)
	b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	b.clip_text = true
	return b


# ---------------------------------------------------------------- Go

func _build_go() -> void:
	var grid := _page("go")
	go_entries = [
		{"label": "Saltmere start", "map": "saltmere", "ch": "S", "dist": 0},
		{"label": "Warrens start", "map": "warrens", "ch": "S", "dist": 0},
		{"label": "Hollow Deep start", "map": "hollow", "ch": "S", "dist": 0},
		{"label": "Gym: Lineup", "map": "gym_lineup", "ch": "S", "dist": 0},
		{"label": "Gym: Town kit", "map": "gym_town_kit", "ch": "S", "dist": 0},
		{"label": "Gym: Arena", "map": "gym_arena", "ch": "S", "dist": 0},
		{"label": "Gym: Rocks", "map": "gym_rocks", "ch": "S", "dist": 0},
		{"label": "Gym: Scarp", "map": "gym_scarp", "ch": "S", "dist": 0},
		{"label": "Gym: Cove (scale)", "map": "gym_cove", "ch": "S", "dist": 0},
		{"label": "Gym: Hills (heights)", "map": "gym_hills", "ch": "S", "dist": 0},
		{"label": "Gym: Blend (heights + rocks)", "map": "gym_blend", "ch": "S", "dist": 0},
		{"label": "Gym: Slope (heights in a dungeon)", "map": "gym_slope", "ch": "S", "dist": 0},
		{"label": "Floor: Deep Runs", "map": "warrens_2", "ch": "S", "dist": 0},
		{"label": "Floor: Cinder Galleries", "map": "warrens_3", "ch": "S", "dist": 0},
		{"label": "Floor: Ossuary", "map": "hollow_2", "ch": "S", "dist": 0},
		{"label": "Floor: Drowned Crypts", "map": "hollow_3", "ch": "S", "dist": 0},
		{"label": "Floor: Sunken Nave", "map": "hollow_4", "ch": "S", "dist": 0},
		{"label": "Upper Runs gauntlet", "map": "warrens", "ch": ">", "dist": 6},
		{"label": "Deep Runs gauntlet", "map": "warrens_2", "ch": ">", "dist": 6},
		{"label": "Galleries gauntlet", "map": "warrens_3", "ch": ">", "dist": 6},
		{"label": "Barrow Passage gauntlet", "map": "hollow", "ch": ">", "dist": 6},
		{"label": "Ossuary gauntlet", "map": "hollow_2", "ch": ">", "dist": 6},
		{"label": "Crypts gauntlet", "map": "hollow_3", "ch": ">", "dist": 6},
		{"label": "Nave gauntlet", "map": "hollow_4", "ch": ">", "dist": 6},
		{"label": "Odric", "map": "saltmere", "ch": "M", "dist": 1},
		{"label": "Warden Hale", "map": "saltmere", "ch": "Q", "dist": 1},
		{"label": "Tolvar", "map": "saltmere", "ch": "q", "dist": 1},
		{"label": "Warrens boss", "map": "warrens_den", "ch": "B", "dist": 2},
		{"label": "Hollow Deep boss", "map": "hollow_chamber", "ch": "B", "dist": 2},
	]
	var portals: Dictionary = Maps.MAPS["saltmere"]["portals"]
	for ch: String in portals:
		go_entries.append({"label": "→ " + str(portals[ch]["to"]), "map": "saltmere", "ch": ch, "dist": 1})
	for e: Dictionary in go_entries:
		_cell(grid, e["label"], go_to.bind(e))


# First tile of char ch in the map rows, or (-1, -1).
func find_char(map: String, ch: String) -> Vector2i:
	var rows: Array = Maps.MAPS[map]["rows"] if Maps.MAPS.has(map) else Dungeons.FLOORS[map]["rows"]
	for y in rows.size():
		var x: int = (rows[y] as String).find(ch)
		if x >= 0:
			return Vector2i(x, y)
	return Vector2i(-1, -1)


# Nearest free, reachable tile at least `dist` from base that is not a portal.
func near_tile(base: Vector2i, dist: int) -> Vector2i:
	var start: Vector2i = g.markers["S"]
	var portal_tiles := []
	for p: Dictionary in g.portals:
		portal_tiles.append(p["tile"])
	for d in range(dist, dist + 10):
		for dy in range(-d, d + 1):
			for dx in range(-d, d + 1):
				if maxi(absi(dx), absi(dy)) != d:
					continue
				var t := base + Vector2i(dx, dy)
				if g.is_solid(t) or portal_tiles.has(t):
					continue
				if t == start or not g.astar.get_point_path(start, t).is_empty():
					return t
	return start


func put(t: Vector2i) -> void:
	g.player = t
	g.draw_grid = Vector2(t)
	g.target = t
	g.moving = false
	g.attack_target = null
	g.trade_with = null


func go_to(e: Dictionary) -> void:
	if g.map_id != e["map"]:
		g.load_map(e["map"], "S")
	if e["dist"] == 0:
		put(g.markers["S"])
	else:
		var base := find_char(e["map"], e["ch"])
		put(near_tile(base, e["dist"]) if base.x >= 0 else g.markers["S"])
	visible = false


# ---------------------------------------------------------------- Time

func _build_time() -> void:
	var grid := _page("time", 4)
	var holder := Control.new()
	holder.custom_minimum_size = Vector2(size.x - 40, 80)
	grid.add_child(holder)
	time_slider = HSlider.new()
	time_slider.position = Vector2(0, 10)
	time_slider.size = Vector2(size.x - 60, 60)
	time_slider.min_value = 0.0
	time_slider.max_value = 1.0
	time_slider.step = 0.01
	time_slider.value_changed.connect(set_time)
	holder.add_child(time_slider)
	for _i in 3:
		grid.add_child(Control.new())   # the slider row fills its own row
	pause_button = _cell(grid, "Pause time", func() -> void: g.daynight.paused = pause_button.button_pressed)
	pause_button.toggle_mode = true
	_cell(grid, "Dawn", set_time.bind(0.24))
	_cell(grid, "Noon", set_time.bind(0.5))
	_cell(grid, "Dusk", set_time.bind(0.78))
	_cell(grid, "Midnight", set_time.bind(0.0))
	time_note = Label.new()
	time_note.add_theme_font_size_override("font_size", 22)
	grid.add_child(time_note)


func set_time(v: float) -> void:
	g.daynight.time = clampf(v, 0.0, 1.0)
	if time_slider != null:
		time_slider.set_value_no_signal(g.daynight.time)


# ---------------------------------------------------------------- Hero

func _build_hero() -> void:
	var grid := _page("hero")
	_cell(grid, "Level +1", level_change.bind(1))
	_cell(grid, "Level −1", level_change.bind(-1))
	_cell(grid, "Gold +100", add_gold.bind(100))
	_cell(grid, "Gold +1000", add_gold.bind(1000))
	_cell(grid, "Full heal", func() -> void: g.hero_hp = g.max_hp())
	_cell(grid, "Learn all", func() -> void: g.skills.learn_all())   # T121: every lesson, rank 3
	build_level_button = _cell(grid, "Build level: 15", func() -> void:   # T125: the nine builds, SKILLS.md section 8
		build_level = Builds.LEVELS[(Builds.LEVELS.find(build_level) + 1) % Builds.LEVELS.size()]
		build_level_button.text = "Build level: %d" % build_level)
	for id: String in Builds.BUILDS:
		var b: Dictionary = Builds.BUILDS[id]
		_cell(grid, "Build: %s" % b["name"], load_build.bind(id))
	god_button = _cell(grid, "God mode", func() -> void:
		god = god_button.button_pressed
		g.god_mode = god)
	god_button.toggle_mode = true
	palette_button = _cell(grid, "Palette: off", cycle_palette)   # T94
	picture_button = _cell(grid, "Picture: auto", func() -> void:   # main.set_picture; auto -> sharp -> cooler -> auto (logbook.pace)
		var was_cooler: bool = g.inv.picture_by_hand and g.inv.light_picture
		g.inv.light_picture = g.inv.picture_by_hand and not g.inv.light_picture
		g.inv.picture_by_hand = not was_cooler
		g.inv.save()
		g.set_picture()
		picture_button.text = picture_text())
	var light_cell := {"b": null}   # T211
	light_cell["b"] = _cell(grid, "Light: as it is", func() -> void:
		var modes := ["", "endless", "none"]
		g.light.dev = modes[(modes.find(g.light.dev) + 1) % modes.size()]
		(light_cell["b"] as Button).text = "Light: %s" % (g.light.dev if g.light.dev != "" else "as it is"))
	_cell(grid, "Party: one 10 above", func() -> void:     # the rare one (data/party.gd CARRY), for whoever waits or is asked next
		g.party.throw_levels(true)
		g.show_banner("%s is level %d" % [g.party.Data.MATES[g.party.carries()]["name"], g.party.level_of(g.party.carries())], true))
	legs_button = _cell(grid, "", cycle_legs)
	legs_button.text = legs_text()
	var bar_cell := {"i": 0}   # T130: the turned dead's bar and name colour
	bar_cell["b"] = _cell(grid, "Turned bar: sea-green", func() -> void:
		var cols := [["sea-green", g.NpcTypes.TURNED_BAR], ["bone", Color(0.82, 0.8, 0.68)], ["violet", Color(0.68, 0.55, 0.85)], ["sickly yellow", Color(0.8, 0.82, 0.35)]]
		bar_cell["i"] = (int(bar_cell["i"]) + 1) % cols.size()
		g.turned_bar = cols[bar_cell["i"]][1]
		(bar_cell["b"] as Button).text = "Turned bar: %s" % cols[bar_cell["i"]][0])
	elite_button = _cell(grid, "Elite spawns", func() -> void: pass)
	elite_button.toggle_mode = true
	_cell(grid, "Clear", clear_spawns)
	for id: String in MonsterTypes.TYPES:
		_cell(grid, "Spawn " + str(MonsterTypes.TYPES[id]["name"]), spawn.bind(id))


# Loads a build at the chosen level: class, level, lessons, ranks, talents and stones (data/builds.gd).
func load_build(id: String) -> void:
	var set := Builds.apply(g, id, build_level)
	show_tab(tab)
	info.text = "%s at %d: %d stones set" % [Builds.BUILDS[id]["name"], build_level, set]


func picture_text() -> String:
	var now := "cooler" if g.inv.light_picture else "sharp"
	return "Picture: %s" % now if g.inv.picture_by_hand else "Picture: auto (%s)" % now


# How fast his legs go as he runs, to choose by eye; his pace over the ground stays. Not saved.
func cycle_legs() -> void:
	g.hero_run_fps = float(RUN_LEGS[(RUN_LEGS.find(int(g.hero_run_fps)) + 1) % RUN_LEGS.size()])
	legs_button.text = legs_text()


func legs_text() -> String:
	return "Run legs: %d" % int(g.hero_run_fps)


func cycle_palette() -> void:
	g.inv.palette = (g.inv.palette + 1) % 3
	g.inv.save()
	palette_button.text = "Palette: " + ["off", "on", "on + dither"][g.inv.palette]


# T128: how strongly the town shows round a room (outside_view.gd).
const OUTSIDE_STEPS := [0.1, 0.16, 0.22, 0.3, 0.4, 0.6]
func cycle_outside() -> void:
	var k := 0
	while k < OUTSIDE_STEPS.size() and OUTSIDE_STEPS[k] <= g.outside.alpha + 0.001:
		k += 1
	g.outside.alpha = OUTSIDE_STEPS[k % OUTSIDE_STEPS.size()]
	outside_button.text = "Outside %.2f" % g.outside.alpha


# T183: how blurred (halvings of the still).
func cycle_blur() -> void:
	g.outside.blur = (g.outside.blur + 1) % (g.outside.BLUR_MAX + 1)
	blur_button.text = "Blur %d" % g.outside.blur


func level_change(d: int) -> void:
	g.inv.level = clampi(g.inv.level + d, 1, g.Inventory.LEVEL_MAX)
	g.inv.xp = 0
	g.inv._changed()
	g.hero_hp = g.max_hp()
	show_tab(tab)


func add_gold(n: int) -> void:
	g.inv.add_gold(n)
	show_tab(tab)


# Spawns one monster two tiles from the hero (nearest free tile outwards).
func spawn(id: String) -> void:
	for d in range(2, 8):
		for dy in range(-d, d + 1):
			for dx in range(-d, d + 1):
				if maxi(absi(dx), absi(dy)) != d:
					continue
				var t: Vector2i = g.player + Vector2i(dx, dy)
				if g.tile_free(t):
					var m: Dictionary = g.spawn_monster(id, t, false, false, elite_button.button_pressed)
					m["dev"] = true   # T38: removed after its corpse time instead of reviving
					return


# Removes every dev-menu monster on the map, alive or dead (freed in update_monsters).
func clear_spawns() -> void:
	for m: Dictionary in g.monsters:
		if m.get("dev", false):
			m["remove"] = true
			if is_same(g.attack_target, m):
				g.attack_target = null
			for n: Dictionary in g.npcs:
				if is_same(n["victim"], m):
					n["victim"] = null


# ---------------------------------------------------------------- Lights (T35)

func _build_lights() -> void:
	var grid := _page("lights", 1)
	light_note = Label.new()
	light_note.add_theme_font_size_override("font_size", 20)
	grid.add_child(light_note)
	var top := HBoxContainer.new()
	grid.add_child(top)
	for e: Array in [["Add light here", add_light], ["Add fire here", add_fire], ["Copy", copy_lights]]:
		_cell(top, e[0], e[1])
	outside_button = _cell(top, "Outside %.2f" % g.outside.alpha, cycle_outside)   # T128
	blur_button = _cell(top, "Blur %d" % g.outside.blur, cycle_blur)   # T183
	copy_text = TextEdit.new()
	copy_text.editable = false
	copy_text.custom_minimum_size = Vector2(0, 90)
	copy_text.visible = false
	grid.add_child(copy_text)
	for c: Control in [top, copy_text]:
		c.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	light_box = VBoxContainer.new()
	light_box.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	light_box.add_theme_constant_override("separation", 10)
	grid.add_child(light_box)


# Edited copies of this map's lights and fires, made on first use.
func overrides() -> Dictionary:
	if not g.dev_overrides.has(g.map_id):
		g.dev_overrides[g.map_id] = {
			"lights": (g.map_def.get("lights", []) as Array).duplicate(true),
			"fires": (g.map_def.get("fires", []) as Array).duplicate(true)}
	return g.dev_overrides[g.map_id]


func add_light() -> void:
	overrides()["lights"].append({"tile": g.player, "lift": 40, "radius": 300.0, "strength": 1.0})
	g.rebuild_map_lights()
	refresh_lights()


func add_fire() -> void:
	overrides()["fires"].append({"at": Vector2(g.player), "lift": 0, "size": 1.7})
	reload_fires()


# Fires are built by load_map, so an edit reloads the map on the hero's tile.
func reload_fires() -> void:
	g.load_map(g.map_id, g.player)
	refresh_lights()


func refresh_lights() -> void:
	for c in light_box.get_children():
		light_box.remove_child(c)
		c.queue_free()
	var dn: bool = g.daynight.lamps_on()
	light_note.text = "" if dn else "Set the time to night to see lights."
	var ov := overrides()
	var items: Array = []
	for l: Dictionary in ov["lights"]:
		items.append({"fire": false, "d": l, "dist": Vector2(l["tile"]).distance_to(Vector2(g.player))})
	for f: Dictionary in ov["fires"]:
		items.append({"fire": true, "d": f, "dist": (f["at"] as Vector2).distance_to(Vector2(g.player))})
	items.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return a["dist"] < b["dist"])
	for it: Dictionary in items.slice(0, 6):
		_light_row(it)


func _light_row(it: Dictionary) -> void:
	var d: Dictionary = it["d"]
	var fire: bool = it["fire"]
	var box := VBoxContainer.new()
	light_box.add_child(box)
	var pos = d["at"] if fire else d["tile"]
	var title := Label.new()
	title.text = "%s at %s  (%.0f tiles away)" % ["Fire" if fire else "Light", pos, it["dist"]]
	title.add_theme_font_size_override("font_size", 20)
	box.add_child(title)
	var sl := HBoxContainer.new()
	box.add_child(sl)
	if fire:
		_slider(sl, "size", d, "size", 0.5, 4.0, 0.1, true)
		_slider(sl, "lift", d, "lift", 0, 120, 1, true)
	else:
		_slider(sl, "strength", d, "strength", 0.0, 3.0, 0.05, false)
		_slider(sl, "radius", d, "radius", 50.0, 600.0, 1.0, false)
		_slider(sl, "lift", d, "lift", 0, 120, 1, false)
	var bt := HBoxContainer.new()
	box.add_child(bt)
	for m: Array in [["←", Vector2i(-1, 0)], ["→", Vector2i(1, 0)], ["↑", Vector2i(0, -1)], ["↓", Vector2i(0, 1)]]:
		_cell(bt, m[0], move_light.bind(it, m[1]))
	_cell(bt, "Remove", remove_light.bind(it))


func _slider(parent: Control, label: String, d: Dictionary, key: String, lo: float, hi: float, step: float, fire: bool) -> void:
	var v := VBoxContainer.new()
	v.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	parent.add_child(v)
	var l := Label.new()
	l.add_theme_font_size_override("font_size", 18)
	v.add_child(l)
	var s := HSlider.new()
	s.custom_minimum_size = Vector2(0, 40)
	s.min_value = lo
	s.max_value = hi
	s.step = step
	s.value = float(d[key])
	l.text = "%s %s" % [label, s.value]
	v.add_child(s)
	s.value_changed.connect(func(x: float) -> void:
		set_light_value(d, key, x)
		l.text = "%s %s" % [label, x]
		if not fire:
			g.rebuild_map_lights())
	if fire:
		s.drag_ended.connect(func(_changed: bool) -> void: reload_fires.call_deferred())


# Whole-number keys stay ints, as data/maps.gd has them.
func set_light_value(d: Dictionary, key: String, x: float) -> void:
	d[key] = int(x) if key == "lift" else snappedf(x, 0.01)


func move_light(it: Dictionary, dir: Vector2i) -> void:
	var d: Dictionary = it["d"]
	if it["fire"]:
		var a: Vector2 = d["at"] + Vector2(dir) * 0.1
		d["at"] = Vector2(snappedf(a.x, 0.1), snappedf(a.y, 0.1))
		reload_fires()
	else:
		d["tile"] = (d["tile"] as Vector2i) + dir
		g.rebuild_map_lights()
		refresh_lights()


func remove_light(it: Dictionary) -> void:
	var ov := overrides()
	if it["fire"]:
		ov["fires"].erase(it["d"])
		reload_fires()
	else:
		ov["lights"].erase(it["d"])
		g.rebuild_map_lights()
		refresh_lights()


# The two lines exactly as data/maps.gd has them.
func lights_text() -> String:
	var ov := overrides()
	var ls: Array[String] = []
	for l: Dictionary in ov["lights"]:
		ls.append('{"tile": Vector2i(%d, %d), "lift": %d, "radius": %s, "strength": %s}' % [
			l["tile"].x, l["tile"].y, int(l["lift"]), str(float(l["radius"])), str(snappedf(float(l["strength"]), 0.01))])
	var fs: Array[String] = []
	for f: Dictionary in ov["fires"]:
		fs.append('{"at": Vector2(%s, %s), "lift": %d, "size": %s}' % [
			str(snappedf(f["at"].x, 0.1)), str(snappedf(f["at"].y, 0.1)), int(f["lift"]), str(snappedf(float(f["size"]), 0.1))])
	return '"lights": [%s],\n"fires": [%s],\n# outside_view.gd: OUTSIDE_ALPHA %.2f, OUTSIDE_BLUR %d' % [
			", ".join(ls), ", ".join(fs), g.outside.alpha, g.outside.blur]


func copy_lights() -> void:
	var t := lights_text()
	DisplayServer.clipboard_set(t)
	copy_text.text = t
	copy_text.visible = true


# ---------------------------------------------------------------- Notes: the player's (voice_note.gd), then the game's (logbook.gd)

func _build_notes() -> void:
	var grid := _page("notes", 1)
	var top := HBoxContainer.new()
	top.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	grid.add_child(top)
	voice_send = _cell(top, "", func() -> void: g.voice_note.send())
	voice_clear = _cell(top, "", func() -> void:       # a second tap clears
		if voice_clear.text == "Clear them":
			voice_clear.text = "Sure? Tap again"
			return
		g.voice_note.clear()
		refresh_voice())
	voice_text = Label.new()
	voice_text.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	voice_text.add_theme_font_size_override("font_size", 20)
	grid.add_child(voice_text)
	grid.add_child(HSeparator.new())
	notes_text = Label.new()
	notes_text.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	notes_text.custom_minimum_size = Vector2(size.x - 60, 0)
	notes_text.add_theme_font_size_override("font_size", 20)
	grid.add_child(notes_text)


func refresh_voice() -> void:
	var n: int = g.voice_note.notes.size()
	voice_text.text = g.voice_note.list()
	voice_send.text = "Save %d voice note%s to the phone" % [n, "" if n == 1 else "s"]
	voice_clear.text = "Clear them"
	voice_send.disabled = n == 0
	voice_clear.disabled = n == 0


# ---------------------------------------------------------------- Sound (T40)

# "Amb" buttons play an ambience everywhere until "Amb: follow map". Then a button per SOUNDS
# id: each tap plays its next variant and shows that file's name, so swaps can be named by slot.
func _build_sound() -> void:
	var grid := _page("sound")
	_cell(grid, "Stop", func() -> void: g.sound.stop_preview())
	_cell(grid, "Amb: follow map", pin_ambience.bind(""))
	for id: String in Sounds.AMBIENCES:
		_cell(grid, "Amb: " + id, pin_ambience.bind(id))
	for id: String in Sounds.SOUNDS:
		sound_buttons[id] = _cell(grid, id, preview_sound.bind(id))


func pin_ambience(id: String) -> void:
	g.sound.pinned = id
	info.text = "%s %s\n%s" % [g.map_id, g.player, id if id != "" else "follow map"]


func preview_sound(id: String) -> void:
	(sound_buttons[id] as Button).text = g.sound.preview(id)
