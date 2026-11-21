extends Control
# Talents panel (bag-panel position and size): three columns, one per tree; tap a
# talent to spend a point. Description of the last talent tapped along the bottom.

const Data := preload("res://data/talents.gd")
const GOLD := Color(1.0, 0.82, 0.35)
const DIM := Color(0.6, 0.56, 0.5)

var talents
var inv
var points_label: Label
var info_label: Label
var reset_button: Button
var marks := {}     # ability talent id -> its Mark toggle
var tree_nodes := {}  # tree id -> its header, buttons and Mark toggles
var buttons := {}   # talent id -> Button


func setup(t, i) -> void:
	talents = t
	inv = i
	_build()
	talents.changed.connect(func(): if visible: refresh())
	inv.changed.connect(func(): if visible: refresh())


func open() -> void:
	visible = true
	refresh()


func close() -> void:
	visible = false


func _label(text: String, pos: Vector2, font_size := 22, col := Color(0.86, 0.82, 0.76)) -> Label:
	var l := Label.new()
	l.text = text
	l.position = pos
	l.add_theme_font_size_override("font_size", font_size)
	if font_size >= 26:
		l.theme_type_variation = "Heading"
	l.add_theme_color_override("font_color", col)
	add_child(l)
	return l


func _button(text: String, pos: Vector2, sz: Vector2, cb: Callable) -> Button:
	var b := Button.new()
	b.text = text
	b.position = pos
	b.size = sz
	b.focus_mode = Control.FOCUS_NONE
	b.add_theme_font_size_override("font_size", 20)
	b.pressed.connect(cb)
	add_child(b)
	return b


func _build() -> void:
	position = Vector2(240, 70)
	size = Vector2(800, 560)
	var bg := Panel.new()
	bg.size = size
	add_child(bg)
	_label("Talents", Vector2(20, 10), 30, GOLD)
	points_label = _label("", Vector2(300, 14), 24, GOLD)
	for ti in Data.TREES.size():
		var tree: Dictionary = Data.TREES[ti]
		var x := 20 + (ti % 3) * 260
		var head := _label(tree["name"], Vector2(x, 56), 26, GOLD)
		tree_nodes[tree["id"]] = [head]
		for i in tree["talents"].size():
			var tl: Dictionary = tree["talents"][i]
			var tb := _button("", Vector2(x, 96 + i * 76), Vector2(240, 68), func() -> void:
				info_label.text = "%s: %s" % [tl["name"], tl["text"]]
				talents.buy(tl["id"], inv.level)
				refresh())
			buttons[tl["id"]] = tb
			tree_nodes[tree["id"]].append(tb)
			if tl.get("ability", false):
				var mb := Button.new()
				mb.toggle_mode = true
				mb.text = "Mark"
				mb.position = Vector2(x + 170, 96 + i * 76 + 38)
				mb.size = Vector2(70, 30)
				mb.add_theme_font_size_override("font_size", 16)
				mb.add_theme_color_override("font_color", GOLD)
				mb.pressed.connect(func() -> void:
					talents.mark(tl["id"])
					refresh())
				add_child(mb)
				marks[tl["id"]] = mb
				tree_nodes[tree["id"]].append(mb)
	info_label = _label("Tap a talent to spend a point.", Vector2(20, 410), 20)
	info_label.size = Vector2(760, 60)
	info_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	reset_button = _button("Reset", Vector2(20, 480), Vector2(240, 64), _reset)
	_button("Close", Vector2(280, 480), Vector2(240, 64), close)


# Takes the reset price in gold (through inventory's add_gold), then clears the talents.
func _reset() -> void:
	var cost: int = talents.reset_cost(inv.level)
	if talents.spent() == 0 or inv.gold < cost:
		return
	if cost > 0:
		inv.add_gold(-cost)
	talents.reset()


func refresh() -> void:
	points_label.text = "Points: %d" % talents.available(inv.level)
	var cost: int = talents.reset_cost(inv.level)
	reset_button.text = "Reset (%d g)" % cost if cost > 0 else "Reset"
	reset_button.disabled = talents.spent() == 0 or inv.gold < cost
	var shown: Array = talents.trees()
	for t: Dictionary in Data.TREES:
		var mine: bool = t in shown
		if not mine:
			for n in tree_nodes[t["id"]]:
				n.visible = false
			continue
		for n in tree_nodes[t["id"]]:
			n.visible = true
		for tl: Dictionary in t["talents"]:
			var b: Button = buttons[tl["id"]]
			b.text = "%s %d/%d" % [tl["name"], talents.rank(tl["id"]), tl["max"]]
			b.disabled = not talents.can_buy(tl["id"], inv.level) and talents.rank(tl["id"]) == 0
			if marks.has(tl["id"]):
				var mb: Button = marks[tl["id"]]
				mb.visible = talents.has(tl["id"])
				mb.set_pressed_no_signal(talents.marked_id() == tl["id"])
