extends Control
# Phone dev menu (T34): teleport, set the time of day, change level/gold, spawn monsters.
# Opened by the small "Dev" button in main.gd (const DEV_MENU). Three tabs, rows of big
# buttons; no polish. Not part of the game proper: it only pokes main.gd's variables.

const Maps := preload("res://data/maps.gd")
const Interiors := preload("res://data/interiors.gd")
const MonsterTypes := preload("res://data/monster_types.gd")
const BG := Color(0.08, 0.065, 0.06, 0.96)
const BTN_H := 64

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
var god_button: Button


func setup(game) -> void:
	g = game
	position = Vector2(120, 70)
	size = Vector2(1040, 570)
	var bg := Panel.new()
	bg.size = size
	bg.add_theme_stylebox_override("panel", _box(Color(0.5, 0.4, 0.25)))
	add_child(bg)
	var x := 12.0
	for id: String in ["go", "time", "hero"]:
		var b := _button(id.capitalize(), Vector2(x, 10), Vector2(150, BTN_H), show_tab.bind(id))
		tab_buttons[id] = b
		x += 160.0
	_button("Close", Vector2(size.x - 162, 10), Vector2(150, BTN_H), func() -> void: visible = false)
	info = Label.new()
	info.position = Vector2(500, 26)
	info.add_theme_font_size_override("font_size", 20)
	add_child(info)
	_build_go()
	_build_time()
	_build_hero()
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
	var dev_info := "%s  tile %s  L%d  gold %d" % [g.map_id, g.player, g.inv.level, g.inv.gold]
	info.text = dev_info


func _box(border: Color, width := 2, bgc := BG) -> StyleBoxFlat:
	var b := StyleBoxFlat.new()
	b.bg_color = bgc
	b.border_color = border
	b.set_border_width_all(width)
	b.set_corner_radius_all(6)
	return b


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


func _cell(grid: GridContainer, text: String, cb: Callable) -> Button:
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
		{"label": "Odric", "map": "saltmere", "ch": "M", "dist": 1},
		{"label": "Warden Hale", "map": "saltmere", "ch": "Q", "dist": 1},
		{"label": "Tolvar", "map": "saltmere", "ch": "q", "dist": 1},
		{"label": "Warrens boss", "map": "warrens", "ch": "B", "dist": 2},
		{"label": "Hollow Deep boss", "map": "hollow", "ch": "B", "dist": 2},
	]
	var portals: Dictionary = Maps.MAPS["saltmere"]["portals"]
	for ch: String in portals:
		go_entries.append({"label": "→ " + str(portals[ch]["to"]), "map": "saltmere", "ch": ch, "dist": 1})
	for e: Dictionary in go_entries:
		_cell(grid, e["label"], go_to.bind(e))


# First tile of char ch in the map rows, or (-1, -1).
func find_char(map: String, ch: String) -> Vector2i:
	var rows: Array = Maps.MAPS[map]["rows"]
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
	god_button = _cell(grid, "God mode", func() -> void:
		god = god_button.button_pressed
		g.god_mode = god)
	god_button.toggle_mode = true
	elite_button = _cell(grid, "Elite spawns", func() -> void: pass)
	elite_button.toggle_mode = true
	_cell(grid, "", func() -> void: pass).disabled = true
	for id: String in MonsterTypes.TYPES:
		_cell(grid, "Spawn " + str(MonsterTypes.TYPES[id]["name"]), spawn.bind(id))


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
					g.spawn_monster(id, t, false, false, elite_button.button_pressed)
					return
