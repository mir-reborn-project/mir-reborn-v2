extends Control
# Talents panel: three columns (Might, Vigor, Fortune), one button per talent showing
# its rank; tap to spend a point. Same dark look as the bag / trade panels.

const Inventory := preload("res://inventory.gd")
const Talents := preload("res://data/talents.gd")
const BG := Color(0.08, 0.065, 0.06, 0.96)
const GOLD := Color(1.0, 0.82, 0.35)
const DIM := Color(0.6, 0.56, 0.5)

var inv
var points_label: Label
var info_label: Label
var buttons := {}   # talent id -> Button


func setup(i) -> void:
	inv = i
	_build()
	inv.changed.connect(func(): if visible: refresh())


func open() -> void:
	visible = true
	refresh()


func close() -> void:
	visible = false


func _box(border: Color, bg := Color(0.16, 0.13, 0.11)) -> StyleBoxFlat:
	var b := StyleBoxFlat.new()
	b.bg_color = bg
	b.border_color = border
	b.set_border_width_all(2)
	b.set_corner_radius_all(6)
	return b


func _label(text: String, pos: Vector2, font_size := 22, col := Color(0.86, 0.82, 0.76)) -> Label:
	var l := Label.new()
	l.text = text
	l.position = pos
	l.add_theme_font_size_override("font_size", font_size)
	l.add_theme_color_override("font_color", col)
	add_child(l)
	return l


func _build() -> void:
	position = Vector2(190, 40)
	size = Vector2(900, 610)
	var bg := Panel.new()
	bg.size = size
	bg.add_theme_stylebox_override("panel", _box(Color(0.42, 0.26, 0.14), BG))
	add_child(bg)
	_label("Talents", Vector2(24, 12), 32, GOLD)
	points_label = _label("", Vector2(560, 18), 24, GOLD)
	for ti in Talents.TREES.size():
		var tree: Dictionary = Talents.TREES[ti]
		var x := 24 + ti * 290
		_label(tree["name"], Vector2(x, 66), 26, DIM)
		for i in tree["talents"].size():
			var tl: Dictionary = tree["talents"][i]
			var b := Button.new()
			b.position = Vector2(x, 106 + i * 100)
			b.size = Vector2(270, 90)
			b.focus_mode = Control.FOCUS_NONE
			b.add_theme_font_size_override("font_size", 22)
			b.pressed.connect(func(): inv.learn(tl["id"]))
			add_child(b)
			buttons[tl["id"]] = b
	info_label = _label("", Vector2(24, 420), 20)
	info_label.size = Vector2(852, 90)
	info_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	var close_b := Button.new()
	close_b.text = "Close"
	close_b.position = Vector2(24, 530)
	close_b.size = Vector2(240, 64)
	close_b.focus_mode = Control.FOCUS_NONE
	close_b.add_theme_font_size_override("font_size", 24)
	close_b.pressed.connect(close)
	add_child(close_b)


func refresh() -> void:
	points_label.text = "Points to spend: %d" % inv.talent_points()
	var lines: Array[String] = []
	for t: Dictionary in Talents.TREES:
		for tl: Dictionary in t["talents"]:
			var b: Button = buttons[tl["id"]]
			var why: String = inv.cannot_learn(tl["id"])
			b.text = "%s  %d/%d\n%s" % [tl["name"], inv.talent_rank(tl["id"]), tl["max"], tl["text"]]
			b.disabled = why != ""
			if tl["req"] > 0 and inv.tree_points(t["id"]) < int(tl["req"]):
				lines.append("%s needs %d points in %s." % [tl["name"], tl["req"], t["name"]])
	info_label.text = "One point per level. " + " ".join(lines)
