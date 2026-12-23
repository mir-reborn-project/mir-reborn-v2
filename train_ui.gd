extends Control
# The trainer's Training panel (T121, SKILLS.md section 4), built in code like the trade panel (shop_ui.gd):
# the class's lessons in level order. Learned: an ability's rank and a bar of its training points toward the
# next rank, and "Mark for <power>" (the ability kill power feeds); a passive "Learned". Learnable: its price
# and Learn. Locked: the level it needs. Tap a lesson's name to read it. Owner request (2026-12-11): the name,
# Learn and Mark show the lesson in a floating box on the first tap (tap_tip.gd); Learn and Mark act on the second.

const Classes := preload("res://data/classes.gd")
const GOLD := Color(1.0, 0.82, 0.35)
const CREAM := Color(0.86, 0.82, 0.76)
const DIM := Color(0.6, 0.56, 0.5)
const ROWS := 7          # T122 adds the level-10 ability
const ROW_Y := 60
const ROW_STEP := 62
const BAR_W := 190.0
const RING := preload("res://ui/skill_ring.png")
const ICON_BOX := 56.0   # T127: an ability's rune in the HUD's ring at 56 px; a passive's in a smaller one (44 px)
const TapTip := preload("res://tap_tip.gd")

var skills
var inv
var sound: Node
var title_label: Label
var gold_label: Label
var info_label: Label
var rows := []      # per row: {"lv", "frame", "icon", "name", "state", "bar_bg", "bar", "button"}
var tip: Control    # the floating description box


func setup(s, i) -> void:
	skills = s
	inv = i
	_build()
	skills.changed.connect(func(): if visible: refresh())
	inv.changed.connect(func(): if visible: refresh())


func open(trainer_name: String) -> void:
	title_label.text = trainer_name
	info_label.text = "Tap a lesson to read it; tap Learn twice to learn it."
	tip.dismiss()
	visible = true
	refresh()


func close() -> void:
	visible = false
	if tip != null:
		tip.dismiss()


func _label(text: String, pos: Vector2, font_size := 22, col := CREAM) -> Label:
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


func _rect(pos: Vector2, sz: Vector2, col: Color) -> ColorRect:
	var r := ColorRect.new()
	r.position = pos
	r.size = sz
	r.color = col
	r.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(r)
	return r


func _build() -> void:
	position = Vector2(240, 70)
	size = Vector2(800, 560)
	var bg := Panel.new()
	bg.size = size
	bg.gui_input.connect(func(e: InputEvent) -> void:
		if e is InputEventMouseButton and e.pressed:
			tip.dismiss())
	add_child(bg)
	title_label = _label("", Vector2(24, 12), 30, GOLD)
	gold_label = _label("", Vector2(560, 18), 24, GOLD)
	for k in ROWS:
		var y := ROW_Y + k * ROW_STEP
		var row := {}
		row["lv"] = _label("", Vector2(24, y + 14), 20, DIM)
		for key in ["frame", "icon"]:   # T127: the lesson's rune (tools/render_icons.py) in its round frame
			var tr := TextureRect.new()
			tr.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
			tr.stretch_mode = TextureRect.STRETCH_SCALE
			tr.mouse_filter = Control.MOUSE_FILTER_IGNORE
			if key == "frame":
				tr.texture = RING
			add_child(tr)
			row[key] = tr
		var nb := _button("", Vector2(150, y), Vector2(214, 56), _read.bind(k))
		nb.flat = true
		nb.alignment = HORIZONTAL_ALIGNMENT_LEFT
		nb.add_theme_font_size_override("font_size", 24)
		row["name"] = nb
		row["state"] = _label("", Vector2(366, y + 4), 18, CREAM)
		row["bar_bg"] = _rect(Vector2(366, y + 34), Vector2(BAR_W, 10), Color(0.12, 0.1, 0.08))
		row["bar"] = _rect(Vector2(366, y + 34), Vector2(0, 10), GOLD.darkened(0.15))
		row["button"] = _button("", Vector2(576, y + 4), Vector2(200, 50), _act.bind(k))
		rows.append(row)
	info_label = _label("", Vector2(24, ROW_Y + ROWS * ROW_STEP + 2), 18, CREAM)
	info_label.size = Vector2(560, 60)
	info_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_button("Close", Vector2(596, 496), Vector2(180, 52), close)
	tip = TapTip.new()
	add_child(tip)


func _lesson(k: int) -> Dictionary:
	var ls: Array = skills.lessons()
	return ls[k] if k < ls.size() else {}


# The lesson's name and what it does, for the floating box.
func _about(id: String) -> Array:
	var row: Dictionary = skills.Data.find(id)
	return ["%s (%s)" % [row["name"], "ability" if skills.Data.is_ability(id) else "passive"], skills.text_of(id)]


# The name tapped: the box reads the lesson (a second tap hides it).
func _read(k: int) -> void:
	var l := _lesson(k)
	if l.is_empty():
		return
	var a := _about(l["id"])
	tip.tap("read%d" % k, rows[k]["name"], a[0], a[1], "")


# The row's button: Learn a lesson, or Mark a learned ability for kill power. The first tap reads it in the
# floating box, the second acts.
func _act(k: int) -> void:
	var l := _lesson(k)
	if l.is_empty():
		return
	var id: String = l["id"]
	var b: Button = rows[k]["button"]
	var a := _about(id)
	var hint := "Tap again to learn it for %d gold." % int(l["gold"])
	if skills.knows(id):
		var cls: Dictionary = Classes.find(skills.cls())
		a = ["Mark for %s" % cls.get("power", "power"), "%s It feeds %s." % [cls.get("power_text", ""), a[0].get_slice(" (", 0)]]
		hint = "Tap again to mark it." if skills.marked_id() != id else "It is marked now."
	if not tip.tap("act%d" % k, b, a[0], a[1], hint):
		refresh()   # a Mark toggle's look follows the mark, not the tap
		return
	if skills.knows(id):
		skills.mark(id)
	elif skills.learn(id, inv):
		if sound != null:
			sound.play("coins")
		info_label.text = "Learned %s." % skills.Data.find(id)["name"]
	refresh()


func refresh() -> void:
	gold_label.text = "Gold: %d" % inv.gold
	var power: String = str(Classes.find(skills.cls()).get("power", "power"))
	var marked: String = skills.marked_id()
	for k in ROWS:
		var row: Dictionary = rows[k]
		var l := _lesson(k)
		for key in row:
			row[key].visible = not l.is_empty()
		if l.is_empty():
			continue
		var id: String = l["id"]
		var is_ab: bool = skills.Data.is_ability(id)
		var known: bool = skills.knows(id)
		var b: Button = row["button"]
		row["lv"].text = "Lv %d" % int(l["level"])
		row["name"].text = str(skills.Data.find(id)["name"])
		var big := ICON_BOX if is_ab else 44.0   # a passive: the smaller frame (never on the HUD)
		var at := Vector2(86.0, ROW_Y + k * ROW_STEP) + Vector2.ONE * (ICON_BOX - big) * 0.5
		row["frame"].position = at
		row["frame"].size = Vector2(big, big)
		var path := "res://ui/icon_%s.png" % id
		row["icon"].texture = load(path) if ResourceLoader.exists(path) else null
		row["icon"].position = at + Vector2(big, big) * 0.13
		row["icon"].size = Vector2(big, big) * 0.74
		row["icon"].modulate = Color.WHITE if known else Color(0.5, 0.48, 0.46)
		row["name"].add_theme_color_override("font_color", GOLD if known else (CREAM if inv.level >= int(l["level"]) else DIM))
		row["bar_bg"].visible = known and is_ab
		row["bar"].visible = known and is_ab
		b.toggle_mode = known and is_ab
		if known and is_ab:
			var nr: Dictionary = skills.next_rank(id)
			var p: int = skills.pts(id)
			if nr.is_empty():
				row["state"].text = "Rank %d   %d points" % [skills.rank(id), p]
				row["bar"].size.x = BAR_W
			else:
				var need := int(nr["points"])
				row["state"].text = "Rank %d   %d / %d" % [skills.rank(id), mini(p, need), need]
				if p >= need:
					row["state"].text += "  (level %d)" % skills.next_level(id)
				row["bar"].size.x = BAR_W * clampf(float(p) / need, 0.0, 1.0)
			b.visible = skills.markable(id)
			b.disabled = false
			b.text = "Mark for %s" % power
			b.set_pressed_no_signal(marked == id)
		elif known:
			row["state"].text = "Learned"
			b.visible = false
		else:
			var why: String = skills.why_not(id, inv)
			b.visible = true
			b.set_pressed_no_signal(false)
			if inv.level < int(l["level"]):
				row["state"].text = "Locked"
				b.text = "Level %d" % int(l["level"])
				b.disabled = true
			else:
				row["state"].text = "%d gold" % int(l["gold"])
				b.text = "Learn (%d g)" % int(l["gold"])
				b.disabled = why != ""
