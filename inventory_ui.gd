extends Control
# Bag and equipment panel, built in code. Toggle with the Bag button or the I key.
# Tap an item to see it, then Equip / Unequip / Drop.

signal drop_requested(id: String)

const Inventory := preload("res://inventory.gd")
const SLOT_NAMES := {"weapon": "Weapon", "armour": "Armour", "ring": "Ring"}
const BG := Color(0.09, 0.075, 0.07, 0.96)

var inv
var stats_text: Callable
var selected := {}            # {"bag": index} or {"slot": slot_name}
var slot_buttons := {}
var bag_buttons: Array[Button] = []
var gold_label: Label
var stats_label: Label
var details: RichTextLabel
var action_button: Button
var drop_button: Button
static var icons := {}


func setup(inventory, stats: Callable) -> void:
	inv = inventory
	stats_text = stats
	inv.changed.connect(refresh)
	_build()
	refresh()


func icon(id: String) -> Texture2D:
	return icon_of(id)


# Item icon (res://items/<id>.png), cached; null for "" or a missing file.
static func icon_of(id: String) -> Texture2D:
	if id == "":
		return null
	if not icons.has(id):
		var path := "res://items/%s.png" % id
		icons[id] = load(path) if ResourceLoader.exists(path) else null
	return icons[id]


func _box(border: Color, width := 2, bg := Color(0.16, 0.13, 0.11)) -> StyleBoxFlat:
	var b := StyleBoxFlat.new()
	b.bg_color = bg
	b.border_color = border
	b.set_border_width_all(width)
	b.set_corner_radius_all(6)
	return b


func _label(text: String, pos: Vector2, font_size := 22) -> Label:
	var l := Label.new()
	l.text = text
	l.position = pos
	l.add_theme_font_size_override("font_size", font_size)
	add_child(l)
	return l


func _button(text: String, pos: Vector2, sz: Vector2, cb: Callable) -> Button:
	var b := Button.new()
	b.text = text
	b.position = pos
	b.size = sz
	b.focus_mode = Control.FOCUS_NONE
	b.add_theme_font_size_override("font_size", 22)
	b.pressed.connect(cb)
	add_child(b)
	return b


func _slot_button(pos: Vector2, cb: Callable) -> Button:
	var b := _button("", pos, Vector2(80, 80), cb)
	b.expand_icon = true
	b.icon_alignment = HORIZONTAL_ALIGNMENT_CENTER
	b.vertical_icon_alignment = VERTICAL_ALIGNMENT_CENTER
	return b


func _build() -> void:
	position = Vector2(240, 70)
	size = Vector2(800, 560)
	var bg := Panel.new()
	bg.size = size
	bg.add_theme_stylebox_override("panel", _box(Color(0.45, 0.32, 0.2), 3, BG))
	add_child(bg)
	_label("Bag", Vector2(24, 14), 30)
	gold_label = _label("", Vector2(560, 18), 24)
	gold_label.add_theme_color_override("font_color", Color(1.0, 0.82, 0.35))
	stats_label = _label("", Vector2(24, 56), 20)

	var i := 0
	for slot in Inventory.SLOTS:
		var b := _slot_button(Vector2(24 + i * 96, 96), _select.bind({"slot": slot}))
		slot_buttons[slot] = b
		var cap := _label(SLOT_NAMES[slot], Vector2(24 + i * 96, 178), 16)
		cap.size = Vector2(80, 20)
		cap.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		i += 1

	for k in Inventory.BAG_SIZE:
		var pos := Vector2(330 + (k % 5) * 88, 96 + (k / 5) * 88)
		bag_buttons.append(_slot_button(pos, _select.bind({"bag": k})))

	details = RichTextLabel.new()
	details.bbcode_enabled = true
	details.scroll_active = false
	details.position = Vector2(24, 210)
	details.size = Vector2(296, 250)
	details.add_theme_font_size_override("normal_font_size", 18)
	details.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(details)
	action_button = _button("Equip", Vector2(24, 470), Vector2(140, 64), _on_action)
	drop_button = _button("Drop", Vector2(176, 470), Vector2(140, 64), _on_drop)
	_button("Close", Vector2(650, 470), Vector2(126, 64), func(): visible = false)


func _select(sel: Dictionary) -> void:
	selected = sel
	refresh()


func selected_id() -> String:
	if selected.has("bag"):
		var k: int = selected["bag"]
		return inv.bag[k] if k < inv.bag.size() else ""
	if selected.has("slot"):
		return inv.equipped[selected["slot"]]
	return ""


static func stat_lines(id: String) -> Array[String]:
	var it := Inventory.info(id)
	var lines: Array[String] = []
	if it.has("dmg"):
		lines.append("+%d-%d damage" % [it["dmg"][0], it["dmg"][1]])
	if it.has("hp"):
		lines.append("+%d max HP" % it["hp"])
	if it.has("regen"):
		lines.append("+%.1f HP per second" % it["regen"])
	if it.has("restore_mp"):
		lines.append("Restores %d mana" % it["restore_mp"])
	return lines


# BBCode: name in its rarity colour, then rarity/slot and stats.
static func describe(id: String, compact := false) -> String:
	var it := Inventory.info(id)
	var col := Inventory.rarity_color(id).to_html(false)
	var head := "[color=#%s]%s[/color]" % [col, it["name"]]
	if compact:
		return head + "\n[color=#b8b0a4]" + ", ".join(stat_lines(id)) + "[/color]"
	var kind := "%s %s" % [Inventory.Items.RARITY[it["rarity"]]["name"], str(it["slot"]).capitalize()]
	return head + "\n[color=#9a9288]" + kind + "[/color]\n" + "\n".join(stat_lines(id))


func refresh() -> void:
	if inv == null:
		return
	gold_label.text = "Gold: %d" % inv.gold
	stats_label.text = stats_text.call()
	for slot in Inventory.SLOTS:
		var id: String = inv.equipped[slot]
		_style(slot_buttons[slot], id, selected.get("slot", "") == slot)
	for k in bag_buttons.size():
		var id: String = inv.bag[k] if k < inv.bag.size() else ""
		_style(bag_buttons[k], id, selected.has("bag") and selected["bag"] == k)
	var id := selected_id()
	if id == "":
		selected = {}
		details.text = "Tap an item."
		action_button.disabled = true
		drop_button.disabled = true
		return
	var text := describe(id)
	if selected.has("bag"):
		var slot: String = Inventory.info(id)["slot"]
		var worn: String = inv.equipped.get(slot, "")
		if worn != "":
			text += "\n\n[color=#9a9288]Wearing:[/color]\n" + describe(worn, true)
		text += "\n[color=#9a9288]A merchant pays %d gold for it.[/color]" % Inventory.sell_price(id)
		action_button.text = "Equip"
		action_button.disabled = false
		drop_button.disabled = false
	else:
		action_button.text = "Unequip"
		action_button.disabled = inv.bag.size() >= Inventory.BAG_SIZE
		drop_button.disabled = true
	details.text = text


func _style(b: Button, id: String, is_selected: bool) -> void:
	b.icon = icon(id)
	var col := Inventory.rarity_color(id) if id != "" else Color(0.3, 0.26, 0.22)
	if is_selected:
		col = Color.WHITE
	for state in ["normal", "hover", "pressed", "disabled"]:
		b.add_theme_stylebox_override(state, _box(col, 4 if is_selected else 2))


func _on_action() -> void:
	if selected.has("bag"):
		inv.equip(selected["bag"])
	elif selected.has("slot"):
		inv.unequip(selected["slot"])
	selected = {}
	refresh()


func _on_drop() -> void:
	if selected.has("bag"):
		var id: String = inv.remove(selected["bag"])
		selected = {}
		if id != "":
			drop_requested.emit(id)
		refresh()
