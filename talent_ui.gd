extends Control
# Talents panel (bag-panel position and size): three columns, one per tree, four rows; tap a
# talent to spend a point. Description of the last talent tapped along the bottom. T121: abilities are
# learned from the trainer and marked in the Training panel (train_ui.gd). T123: row 2 is a fork, its two
# talents side by side; buying one dims the other until a Reset. T124: the top row holds the stones' settings,
# the known abilities' rings and the Strike's (skills.gd sockets); tap a socket, then a stone from the bag (or
# Take out); out of combat only. Owner request (2026-12-11): a talent, a stone in the picker and Reset show their
# text in a floating box on the first tap (tap_tip.gd) and act on the second; a talent that cannot be bought
# still reads, and the box says why.

const Data := preload("res://data/talents.gd")
const GOLD := Color(1.0, 0.82, 0.35)
const DIM := Color(0.6, 0.56, 0.5)
const StoneData := preload("res://data/stones.gd")
const Items := preload("res://data/items.gd")
const OY := 84   # T124: the trees sit under the stones' row
const TapTip := preload("res://tap_tip.gd")

var talents
var inv
var points_label: Label
var info_label: Label
var reset_button: Button
var tree_nodes := {}  # tree id -> its header, buttons and Mark toggles
var buttons := {}   # talent id -> Button
var stone_row: Control      # T124: the settings, rebuilt on every change
var picker: Control         # the bag's stones for the socket tapped
var picking := []           # [slot, socket] being set, or []
var tip: Control            # the floating description box (tap_tip.gd)


func setup(t, i) -> void:
	talents = t
	inv = i
	_build()
	talents.changed.connect(func(): if visible: refresh())
	talents.skills.changed.connect(func(): if visible: refresh())
	inv.changed.connect(func(): if visible: refresh())


func open() -> void:
	visible = true
	refresh()


func close() -> void:
	visible = false
	_pick_done()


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
	if cb.is_valid():
		b.pressed.connect(cb)
	add_child(b)
	return b


func _build() -> void:
	position = Vector2(240, 40)
	size = Vector2(800, 640)
	var bg := Panel.new()
	bg.size = size
	bg.gui_input.connect(_back_tapped)
	add_child(bg)
	_label("Talents", Vector2(20, 10), 30, GOLD)
	points_label = _label("", Vector2(300, 14), 24, GOLD)
	for ti in Data.TREES.size():
		var tree: Dictionary = Data.TREES[ti]
		var x := 20 + (ti % 3) * 260
		var head := _label(tree["name"], Vector2(x, 56 + OY), 26, GOLD)
		tree_nodes[tree["id"]] = [head]
		var forked := 0
		for i in tree["talents"].size():
			var tl: Dictionary = tree["talents"][i]
			var pos := Vector2(x, 96 + OY + (int(tl["row"]) - 1) * 72)
			var sz := Vector2(240, 64)
			if tl.get("fork", false):   # the two halves of a fork side by side (T130: a second fork in row 4)
				pos.x += (forked % 2) * 124   # pairs: row 2, and the Binding tree's row 4
				sz.x = 116
				forked += 1
			var tb := _button("", pos, sz, _talent.bind(tl))
			if tl.get("fork", false):
				tb.add_theme_font_size_override("font_size", 16)
				tb.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
			buttons[tl["id"]] = tb
			tree_nodes[tree["id"]].append(tb)
	stone_row = Control.new()
	add_child(stone_row)
	picker = Control.new()
	add_child(picker)
	info_label = _label("Tap a talent to read it, again to spend a point; tap a socket to set a stone.", Vector2(20, 466), 20)
	info_label.size = Vector2(760, 60)
	info_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	reset_button = _button("Reset", Vector2(20, 560), Vector2(240, 64), _reset)
	_button("Close", Vector2(280, 560), Vector2(240, 64), close)
	tip = TapTip.new()
	add_child(tip)


func _back_tapped(e: InputEvent) -> void:
	if e is InputEventMouseButton and e.pressed:
		tip.dismiss()


# Why a talent can't take a point now ("" when it can).
func why_not(tl: Dictionary) -> String:
	var id: String = tl["id"]
	if talents.rank(id) >= int(tl["max"]):
		return "Every rank is bought."
	if talents.locked(id):
		return "The other half of this fork is taken; a Reset frees it."
	if not talents.opened(id):
		return "Needs a rank in a talent of the row above."
	if talents.available(inv.level) <= 0:
		return "No points left: you earn one a level."
	return ""


# A talent tapped: the first tap reads it in the floating box, the second spends a point (when it can).
func _talent(tl: Dictionary) -> void:
	var id: String = tl["id"]
	var title := "%s  %d/%d" % [tl["name"], talents.rank(id), tl["max"]]
	var why := why_not(tl)
	if why != "":
		tip.show_for(id, buttons[id], title, tl["text"], why)
		return
	if not tip.tap(id, buttons[id], title, tl["text"], "Tap again to spend a point."):
		return
	if talents.buy(id, inv.level):
		info_label.text = "%s: rank %d of %d." % [tl["name"], talents.rank(id), tl["max"]]
	refresh()


# Takes the reset price in gold (through inventory's add_gold), then clears the talents (the second tap).
func _reset() -> void:
	var cost: int = talents.reset_cost(inv.level)
	if talents.spent() == 0 or inv.gold < cost:
		return
	if not tip.tap("reset", reset_button, "Reset", "Takes back every talent point you have spent%s, so you can spend them again." %
			(" for %d gold" % cost if cost > 0 else ""), "Tap again to reset."):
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
			# never disabled, so it can still be read (owner, 2026-12-11): dimmed like a disabled button instead
			var shut: bool = not talents.can_buy(tl["id"], inv.level) and talents.rank(tl["id"]) == 0
			b.modulate = Color(0.45, 0.43, 0.4) if talents.locked(tl["id"]) else (Color(0.62, 0.6, 0.58) if shut else Color.WHITE)   # the fork not taken
	_stones()


# T124: the stones' row: a group a ring (the known abilities in lesson order, then the Strike), its sockets as
# buttons (the stone's icon, "+" empty, the second dimmed "R3" until rank 3).
func _stones() -> void:
	for c in stone_row.get_children():
		c.queue_free()
	var sk = talents.skills
	var slots: Array = sk.ability_ids() + ["strike"]
	for gi in slots.size():
		var slot: String = slots[gi]
		var x := 20 + gi * 152
		var nm: String = "Strike" if slot == "strike" else str(sk.Data.find(slot)["name"])
		var l := _label(nm, Vector2(x, 46), 16, GOLD)
		l.reparent(stone_row, false)
		for i in (1 if slot == "strike" else 2):
			var id: String = sk.stone_at(slot, i) if i < sk.sockets(slot) else ""
			var b := _button("", Vector2(x + i * 62, 68), Vector2(56, 56), _tap.bind(slot, i))
			b.reparent(stone_row, false)
			b.add_theme_font_size_override("font_size", 16)
			if i >= sk.sockets(slot):
				b.text = "R3"
				b.disabled = true
			elif id != "":
				b.icon = _icon(id)
				b.expand_icon = true
				if b.icon == null:
					b.text = StoneData.STONES[StoneData.kind_of(id)]["name"].left(4)
					b.add_theme_color_override("font_color", StoneData.STONES[StoneData.kind_of(id)]["colour"])
			else:
				b.text = "+"
				b.add_theme_color_override("font_color", GOLD)
			if not picking.is_empty() and picking[0] == slot and picking[1] == i:
				b.modulate = Color(1.3, 1.15, 0.7)


func _icon(id: String) -> Texture2D:
	var path := "res://items/%s.png" % id
	return load(path) if ResourceLoader.exists(path) else null


func _ring_name(slot: String) -> String:
	return "the Strike" if slot == "strike" else str(talents.skills.Data.find(slot)["name"])


# A socket tapped: the bag's stones (one button a kind and grade, with how many), Take out, Cancel.
func _tap(slot: String, i: int) -> void:
	var sk = talents.skills
	if sk.in_combat.is_valid() and sk.in_combat.call():
		info_label.text = "Not in a fight: stones are set out of combat."
		return
	_pick_done()
	picking = [slot, i]
	var held: String = sk.stone_at(slot, i)
	info_label.text = "%s, socket %d: %s" % [_ring_name(slot), i + 1,
		StoneData.describe(held) if held != "" else "pick a stone from your bag."]
	var seen := {}
	for k in inv.bag.size():
		var sid: String = inv.bag[k]
		if StoneData.kind_of(sid) != "":
			seen[sid] = int(seen.get(sid, 0)) + inv.count_at(k)
	# T170: only the stones this socket takes, else dearer ones it refuses crowd out the one it would
	var ids: Array = seen.keys().filter(func(sid: String): return sk.why_not_set(slot, i, sid) == "")
	ids.sort_custom(func(a, b): return int(Items.ITEMS[a]["value"]) > int(Items.ITEMS[b]["value"]))
	var x := 20
	for id: String in ids.slice(0, 5):
		var b := _button("%s\n%s%s" % [Items.ITEMS[id]["name"].get_slice(" ", 0), StoneData.STONES[StoneData.kind_of(id)]["name"],
			" x%d" % seen[id] if seen[id] > 1 else ""], Vector2(x, 496), Vector2(122, 56), Callable())
		b.pressed.connect(_pick.bind(id, b))
		b.reparent(picker, false)
		b.add_theme_font_size_override("font_size", 13)
		b.icon = _icon(id)
		b.expand_icon = false
		x += 128
	if ids.is_empty():
		info_label.text += " (No stones in your bag.)" if seen.is_empty() else " (None of your stones fits here.)"
	if held != "":
		var t := _button("Take out", Vector2(x, 496), Vector2(110, 56), _take_out)
		t.reparent(picker, false)
		x += 116
	var c := _button("Cancel", Vector2(x, 496), Vector2(100, 56), _pick_done)
	c.reparent(picker, false)
	_stones()


func _pick(id: String, b: Button) -> void:
	if picking.is_empty():
		return
	if not tip.tap(id, b, Items.ITEMS[id]["name"], StoneData.describe(id),
			"Tap again to set it in %s, socket %d." % [_ring_name(picking[0]), picking[1] + 1]):
		return
	var why: String = talents.skills.set_stone(picking[0], picking[1], inv.bag.find(id), inv)
	info_label.text = why if why != "" else "%s set: %s" % [Items.ITEMS[id]["name"], StoneData.describe(id)]
	if why == "":
		_pick_done()


func _take_out() -> void:
	if picking.is_empty():
		return
	if not talents.skills.take_out(picking[0], picking[1], inv):
		info_label.text = "No room in the bag." if not (talents.skills.in_combat.is_valid() and talents.skills.in_combat.call()) else "Not in a fight."
		return
	info_label.text = "Taken out."
	_pick_done()


func _pick_done() -> void:
	picking = []
	if tip != null:
		tip.dismiss()
	if picker != null:
		for c in picker.get_children():
			c.queue_free()
		_stones()
