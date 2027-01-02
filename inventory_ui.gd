extends Control
# The equipment window (owner request, 2027-01-01): the hero in his niche as he is dressed now, the fourteen slots
# round him, what he is worth in numbers, and his bag. Built in code. Toggle with the Bag button or the I key.
# Tap a thing to read it against what he wears, then Equip / Take off / Drop. An empty slot shows what it is for. A pack of potions
# opens at a second tap (or Open): its six go on the belt.

signal drop_requested(id: String)

const UITheme := preload("res://ui_theme.gd")
const Inventory := preload("res://inventory.gd")
const HeroLook := preload("res://hero_look.gd")
const Classes := preload("res://data/classes.gd")
const SLOT_NAMES := {"head": "Head", "neck": "Neck", "shoulders": "Shoulders", "cloak": "Cloak", "armour": "Chest", "wrists": "Wrists",
	"hands": "Hands", "belt": "Belt", "legs": "Legs", "feet": "Feet", "ring": "Ring", "ring2": "Ring", "weapon": "Weapon", "offhand": "Off Hand"}
const SIZE := Vector2(1216, 680)
const SLOT := 84.0
const CELL := 72.0                                   # the bag's
const NICHE := Rect2(130, 66, 400, 586)              # its frame; the pictures lie 14 inside it, 2 wide to 3 high
const SIDE := 654.0                                  # where the right half begins
const WIDE := 538.0                                  # and how wide it is
const DIM := "#b9b0a0"
const MORE := "#8fc46a"
const LESS := "#d9705a"
# COLOR comes in with the texture already in it, so it is set, never multiplied. Both pictures breathe together: the chest and what is above it rise a little, his boots stay where they are.
const BREATH := "shader_type canvas_item;
void fragment() {
	float up = smoothstep(0.38, 0.72, 1.0 - UV.y);
	vec2 at = UV + vec2(sin(TIME * 0.7) * 0.0012, (0.5 + 0.5 * sin(TIME * 1.6)) * 0.0034) * up;
	COLOR = texture(TEXTURE, at);
}"

var inv
var numbers: Callable         # main.hero_numbers: [[name, value], ...]
var selected := {}            # {"bag": index} or {"slot": slot_name}
var note := ""                # what came out of the pack just opened, until the next tap
var sound: Node               # main.gd's sound player
var slot_buttons := {}
var bag_buttons: Array[Button] = []
var title: Label
var level_label: Label
var bag_label: Label
var gold_label: Label
var number_labels: Array[Label] = []
var details: RichTextLabel
var action_button: Button
var drop_button: Button
var niche: TextureRect
var figure: TextureRect       # his body, in the chest's armour
var held: TextureRect         # his weapon, on the same canvas
var torch: TextureRect
var shown := {}               # picture node -> its file, for all that is this window's alone: in memory only while it is open
var wearing: Array[String] = ["", ""]    # the pictures up now; ["", ""] while the window is shut (they are let go)
var clock := 0.0
static var icons := {}


func setup(inventory, hero_numbers: Callable) -> void:
	inv = inventory
	numbers = hero_numbers
	inv.changed.connect(refresh)
	visibility_changed.connect(func() -> void: note = "")
	visibility_changed.connect(_dress)
	_build()
	refresh()


func icon(id: String) -> Texture2D:
	return icon_of(id)


# How much of its square a size fills: the three sizes of a bottle, and of a pack, are one picture (the browser build keeps every
# picture raw, and it has no room for three of each).
const SHARE := {"potion": {"S": 0.78, "M": 0.89}, "tonic": {"S": 0.78, "M": 0.89}, "pack": {"S": 0.88, "M": 0.94}}


# Item icon (res://items/<id>.png, or its "icon"'s), cached; null for "" or a missing file.
static func icon_of(id: String) -> Texture2D:
	if id == "":
		return null
	if not icons.has(id):
		var it := Inventory.info(id)
		var path := "res://items/%s.png" % it.get("icon", id)
		var pic: Texture2D = load(path) if ResourceLoader.exists(path) else null
		var share: float = SHARE.get(it.get("slot", ""), {}).get(it.get("size", ""), 1.0)
		if pic != null and share < 1.0:
			var small := AtlasTexture.new()
			small.atlas = pic
			small.region = Rect2(Vector2.ZERO, pic.get_size())
			var air := (pic.get_size() / share).round() - pic.get_size()
			small.margin = Rect2((air * Vector2(0.5, 0.67)).round(), air)      # a little low: they stand on one shelf
			pic = small
		icons[id] = pic
	return icons[id]


func _label(text: String, pos: Vector2, font_size := 22, sz := Vector2.ZERO, side := HORIZONTAL_ALIGNMENT_LEFT) -> Label:
	var l := Label.new()
	l.text = text
	l.position = pos
	l.size = sz
	l.horizontal_alignment = side
	l.add_theme_font_size_override("font_size", font_size)
	if font_size >= 26:
		l.theme_type_variation = "Heading"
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


func _slot_button(pos: Vector2, side: float, cb: Callable) -> Button:
	var b := _button("", pos, Vector2(side, side), cb)
	b.theme_type_variation = "SlotButton"
	b.expand_icon = true
	b.icon_alignment = HORIZONTAL_ALIGNMENT_CENTER
	b.vertical_icon_alignment = VERTICAL_ALIGNMENT_CENTER
	return b


func _pic(path: String, r: Rect2, into: Node, added := false) -> TextureRect:
	var t := TextureRect.new()
	if path != "":
		shown[t] = path
	t.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	t.stretch_mode = TextureRect.STRETCH_SCALE
	t.position = r.position
	t.size = r.size
	t.mouse_filter = Control.MOUSE_FILTER_IGNORE
	if added:
		var m := CanvasItemMaterial.new()
		m.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
		t.material = m
	into.add_child(t)
	return t


func _nine(path: String, margin: int, r: Rect2) -> NinePatchRect:
	var n := NinePatchRect.new()
	shown[n] = path
	for side in ["left", "top", "right", "bottom"]:
		n.set("patch_margin_" + side, margin)
	n.position = r.position
	n.size = r.size
	n.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(n)
	return n


func _build() -> void:
	position = Vector2((1280 - SIZE.x) / 2, (720 - SIZE.y) / 2)
	size = SIZE
	# the world and the HUD go dark behind it; a tap out there shuts it, and never walks him off
	var shade := ColorRect.new()
	shade.name = "Shade"
	shade.color = Color(0, 0, 0, 0.62)
	shade.position = -Vector2(1200, 1200)
	shade.size = SIZE + Vector2(2400, 2400)
	shade.gui_input.connect(func(e: InputEvent) -> void:
		if e is InputEventMouseButton and e.pressed:
			visible = false)
	add_child(shade)
	var bg := Panel.new()
	bg.size = size
	add_child(bg)
	title = _label("", Vector2(34, 16), 32)
	level_label = _label("", Vector2(SIDE + 2, 25), 20)     # its right is left clear: the Dev and Note buttons of a test build lie over it at 16:9
	_build_hero()
	for i in Inventory.SLOTS.size():
		var slot: String = Inventory.SLOTS[i]
		var at := Vector2(30.0 if i < 6 else NICHE.end.x + 16.0, NICHE.position.y + (i % 6) * 100.4)
		if i >= 12:      # his hands', at his feet: his right is our left
			at = Vector2(NICHE.position.x + 24.0 if i == 12 else NICHE.end.x - 24.0 - SLOT, NICHE.end.y - 24.0 - SLOT)
		var b := _slot_button(at, SLOT, _select.bind({"slot": slot}))
		slot_buttons[slot] = b
		var g := _pic("res://ui/glyph_%s.png" % ("ring" if slot == "ring2" else slot), Rect2(Vector2.ZERO, b.size), b)
		g.name = "Glyph"
		g.modulate = Color(0.95, 0.92, 0.86)      # faint: what he wears must stand out from what he could

	for i in 4:
		var r := Rect2(SIDE + i * 136.0, 66, 130, 62)
		_nine("res://ui/well9.png", 12, r)
		var n := _label("", r.position + Vector2(0, 3), 18, Vector2(r.size.x, 24), HORIZONTAL_ALIGNMENT_CENTER)
		n.add_theme_color_override("font_color", Color(DIM))
		var v := _label("", r.position + Vector2(0, 27), 23, Vector2(r.size.x, 30), HORIZONTAL_ALIGNMENT_CENTER)
		number_labels.append_array([n, v])
	_nine("res://ui/well9.png", 12, Rect2(SIDE, 138, WIDE, 238))
	details = RichTextLabel.new()
	details.bbcode_enabled = true
	details.scroll_active = false
	details.position = Vector2(SIDE + 16, 146)
	details.size = Vector2(WIDE - 182, 222)
	details.add_theme_font_size_override("normal_font_size", 20)
	details.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(details)
	action_button = _button("Equip", Vector2(SIDE + WIDE - 154, 152), Vector2(140, 64), _on_action)
	drop_button = _button("Drop", Vector2(SIDE + WIDE - 154, 226), Vector2(140, 64), _on_drop)
	_button("Close", Vector2(SIDE + WIDE - 154, 300), Vector2(140, 64), func(): visible = false)

	bag_label = _label("", Vector2(SIDE, 382), 26)
	var purse := Rect2(SIDE + 6 * 77.6, 424 + 2 * 77.6, CELL, CELL)      # the bag's twenty leave the last of three sevens for his gold
	_nine("res://ui/well9.png", 12, purse)
	_pic("res://items/gold.png", Rect2(purse.position + Vector2(17, 4), Vector2(38, 38)), self)
	gold_label = _label("", purse.position + Vector2(0, 40), 19, Vector2(CELL, 28), HORIZONTAL_ALIGNMENT_CENTER)
	gold_label.add_theme_color_override("font_color", UITheme.GOLD)
	for k in Inventory.BAG_SIZE:
		var pos := Vector2(SIDE + (k % 7) * 77.6, 424 + (k / 7) * 77.6)
		bag_buttons.append(_slot_button(pos, CELL, _tap_bag.bind(k)))


# The niche, from the wall forward: stone, a torch's light, the shade under his boots, him, what he holds, dust in the light, the frame.
func _build_hero() -> void:
	var box := Control.new()
	box.position = NICHE.position + Vector2(14, 14)
	box.size = NICHE.size - Vector2(28, 28)
	box.clip_contents = true
	box.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(box)
	var all := Rect2(Vector2.ZERO, box.size)
	niche = _pic("res://ui/hero/niche.png", all, box)
	niche.modulate = Color(0.66, 0.63, 0.62)
	_pic("res://ui/vignette.png", all, box).modulate = Color(1, 1, 1, 0.8)
	torch = _pic("res://ui/glow.png", Rect2(all.get_center() - Vector2(230, 290), Vector2(460, 500)), box, true)
	var foot := Vector2(box.size.x * 0.49, box.size.y * 0.925)
	_pic("res://ui/glow.png", Rect2(foot - Vector2(120, 30), Vector2(240, 60)), box).modulate = Color(0, 0, 0, 0.5)     # under the shadow in his own picture
	figure = _pic("", all, box)
	held = _pic("", all, box)
	var shader := Shader.new()
	shader.code = BREATH
	var breath := ShaderMaterial.new()
	breath.shader = shader
	figure.material = breath
	held.material = breath
	var dust := CPUParticles2D.new()
	shown[dust] = "res://ui/glow.png"
	dust.amount = 14
	dust.lifetime = 9.0
	dust.preprocess = 9.0
	dust.position = box.size * Vector2(0.5, 0.45)
	dust.emission_shape = CPUParticles2D.EMISSION_SHAPE_RECTANGLE
	dust.emission_rect_extents = box.size * Vector2(0.42, 0.4)
	dust.gravity = Vector2(0.6, -1.2)
	dust.direction = Vector2(1, -0.4)
	dust.initial_velocity_min = 2.0
	dust.initial_velocity_max = 6.0
	var px := 1.0 / 256.0      # glow.png's width
	dust.scale_amount_min = 4.0 * px
	dust.scale_amount_max = 9.0 * px
	var fade := Gradient.new()
	fade.colors = PackedColorArray([Color(1, 0.8, 0.5, 0), Color(1, 0.8, 0.5, 0.5), Color(1, 0.8, 0.5, 0)])
	fade.offsets = PackedFloat32Array([0.0, 0.5, 1.0])
	dust.color_ramp = fade
	dust.material = torch.material
	box.add_child(dust)
	_nine("res://ui/frame9.png", 62, NICHE)


func _process(delta: float) -> void:
	if not visible:
		return
	clock += delta
	torch.modulate = Color(1.0, 0.62, 0.3, 0.3 + 0.035 * sin(clock * 7.3) + 0.03 * sin(clock * 3.1 + 1.0))


# Puts him in what he wears. The pictures are held only while the window is open: 6 MB a phone need not carry through a fight.
func _dress() -> void:
	if not is_visible_in_tree():
		wearing = ["", ""]
		for n: Node in shown.keys() + [figure, held]:
			n.texture = null
		return
	if niche.texture == null:
		for n: Node in shown:
			n.texture = load(shown[n])
	var now := HeroLook.picture(inv)
	if now == wearing:
		return
	var opened := wearing[0] == ""
	wearing = now
	for i in 2:
		var path := "res://ui/hero/%s.png" % now[i]
		[figure, held][i].texture = load(path) if now[i] != "" and ResourceLoader.exists(path) else null
	if not opened:      # the change catches the light
		for p: TextureRect in [figure, held]:
			p.modulate = Color(1.9, 1.7, 1.4)
			create_tween().tween_property(p, "modulate", Color.WHITE, 0.45)


func _select(sel: Dictionary) -> void:
	selected = sel
	note = ""
	refresh()


# A first tap reads what is in the bag; a second tap on the same pack opens it.
func _tap_bag(k: int) -> void:
	if selected.get("bag", -1) == k and Inventory.info(selected_id()).get("slot", "") == "pack":
		_on_action()
	else:
		_select({"bag": k})


# "Healing Potions", for what a pack holds.
static func many(id: String) -> String:
	return str(Inventory.info(id)["name"]) + "s"


func selected_id() -> String:
	if selected.has("bag"):
		var k: int = selected["bag"]
		return inv.bag[k] if k < inv.bag.size() else ""
	if selected.has("slot"):
		return inv.worn(selected["slot"])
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
	if it.has("leech"):
		lines.append("%d%% life from strikes" % roundi(it["leech"] * 100.0))
	if it.has("restore_mp"):
		lines.append("Restores %d mana" % it["restore_mp"])
	if it.has("heal"):
		lines.append("Heals %d" % it["heal"])
	if it.has("holds"):
		lines.append("Holds %d %s" % [it["count"], many(it["holds"])])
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


# What he would gain and lose by wearing id instead of `old` ("" for an empty slot), a line for each number that moves.
static func against(id: String, old: String) -> String:
	var a := Inventory.info(id)
	var b := Inventory.info(old)
	var moved: Array[String] = []
	var say := func(d: float, text: String) -> void:
		if not is_zero_approx(d):
			moved.append("[color=%s]%s[/color]" % [MORE if d > 0.0 else LESS, text % [("+" if d > 0.0 else "-") + String.num(absf(d), 1).trim_suffix(".0")]])
	var hit := func(it: Dictionary) -> float:
		var d: Array = it.get("dmg", [0, 0])
		return (d[0] + d[1]) / 2.0
	say.call(hit.call(a) - hit.call(b), "%s damage")
	say.call(float(a.get("hp", 0)) - float(b.get("hp", 0)), "%s health")
	say.call(float(a.get("regen", 0.0)) - float(b.get("regen", 0.0)), "%s healing a second")
	say.call((float(a.get("leech", 0.0)) - float(b.get("leech", 0.0))) * 100.0, "%s%% life from strikes")
	return "No better and no worse" if moved.is_empty() else ", ".join(moved)


func refresh() -> void:
	if inv == null:
		return
	var id := selected_id()
	if id == "" and selected.has("bag"):
		selected = {}
	var cls: Dictionary = Classes.find(inv.hero_class)
	title.text = cls.get("name", "Sellsword")
	level_label.text = "Level %d" % inv.level if inv.level >= Inventory.LEVEL_MAX else "Level %d   ·   %d of %d to the next" % [inv.level, inv.xp, Inventory.xp_to_next(inv.level)]
	gold_label.text = str(inv.gold)
	bag_label.text = "Bag   %d / %d" % [inv.bag.size(), Inventory.BAG_SIZE]
	var row: Array = numbers.call()
	for i in 4:
		number_labels[i * 2].text = row[i][0]
		number_labels[i * 2 + 1].text = row[i][1]
	var open_slot: String = selected.get("slot", "")
	var goes: String = inv.slot_for(id) if selected.has("bag") else ""      # where the thing in hand would go
	for slot: String in Inventory.SLOTS:
		var it: String = inv.worn(slot)
		_style(slot_buttons[slot], it, open_slot == slot)
		slot_buttons[slot].get_node("Glyph").visible = it == ""
		slot_buttons[slot].modulate = Color(1.45, 1.3, 0.95) if goes == slot else Color.WHITE
	for k in bag_buttons.size():
		var it: String = inv.bag[k] if k < inv.bag.size() else ""
		_style(bag_buttons[k], it, selected.has("bag") and selected["bag"] == k, inv.count_at(k) if it != "" else 1)
		bag_buttons[k].modulate = Color(1, 1, 1, 0.45) if open_slot != "" and it != "" and open_slot not in Inventory.fits(it) else Color.WHITE
	_read(id)
	_dress()


# The writing and the two buttons for what is selected.
func _read(id: String) -> void:
	action_button.text = "Equip"
	action_button.disabled = true
	drop_button.disabled = true
	if id == "":
		if selected.has("slot"):
			var slot: String = selected["slot"]
			var fit: int = inv.bag.filter(func(it: String) -> bool: return slot in Inventory.fits(it)).size()
			details.text = "[font_size=24]%s[/font_size]\n[color=%s]Nothing worn here.\n%s[/color]" % [SLOT_NAMES[slot], DIM,
				"Nothing in your bag fits it." if fit == 0 else "%d in your bag would fit." % fit]
		else:
			details.text = note if note != "" else "[color=%s]Tap what you wear, or what you carry, to read it.[/color]" % DIM
		return
	# its name, what it is and fetches, what it gives: three lines, so the comparison under them always fits
	var it := Inventory.info(id)
	var kind := "%s %s" % [Inventory.Items.RARITY[it["rarity"]]["name"], "Chest" if it["slot"] == "armour" else str(it["slot"]).capitalize()]
	var text := "[font_size=25][color=#%s]%s[/color][/font_size]\n[color=%s]%s  ·  sells for %d gold[/color]" % [Inventory.rarity_color(id).to_html(false), it["name"], DIM, kind, Inventory.sell_price(id)]
	if not stat_lines(id).is_empty():
		text += "\n" + ", ".join(stat_lines(id))
	if selected.has("bag"):
		var goes: String = inv.slot_for(id)
		var slot: String = Inventory.info(id)["slot"]
		if goes != "":
			var old: String = inv.worn(goes)
			text += "\n[color=%s]%s[/color]\n%s" % [DIM, "In place of your %s:" % Inventory.info(old)["name"] if old != "" else "Your %s slot is empty:" % SLOT_NAMES[goes].to_lower(), against(id, old)]
		elif slot == "stone":     # T182: a stone goes into a ring in the Talents panel, not on the hero
			text += "\n[color=%s]Set it in Talents.[/color]" % DIM
		action_button.disabled = goes == ""
		if slot == "pack":
			var why: String = inv.cannot_open(id)
			text += "\n[color=%s]%s[/color]\n%s" % [DIM, belt_line(inv, it["holds"]), "Tap it again to open it." if why == "" else "[color=%s]%s.[/color]" % [LESS, why]]
			action_button.text = "Open"
			action_button.disabled = why != ""
		drop_button.disabled = false
	else:
		action_button.text = "Take Off"
		action_button.disabled = not inv.has_room(id)
		if action_button.disabled:
			text += "\n[color=%s]Your bag is full.[/color]" % DIM
	details.text = text


# "On your belt: 5 S, 2 M, 1 L  (8 of 20)", for a potion's or a tonic's kind.
static func belt_line(from, id: String) -> String:
	var kind: String = Inventory.info(id)["slot"]
	var has: Array = Inventory.DRINKS[kind].filter(func(d: String) -> bool: return from.held(d) > 0).map(func(d: String) -> String: return "%d %s" % [from.held(d), Inventory.info(d)["size"]])
	return "On your belt: %s  (%d of %d)" % [", ".join(has) if not has.is_empty() else "none", from.on_belt(kind), Inventory.belt_max(kind)]


# Small, medium or large: its letter in the slot's top-left corner.
static func size_mark(b: Button, id: String) -> void:
	var l: Label = b.get_node_or_null("Size")
	var letter: String = Inventory.info(id).get("size", "")
	if l == null:
		if letter == "":
			return
		l = Label.new()
		l.name = "Size"
		l.mouse_filter = Control.MOUSE_FILTER_IGNORE
		var wee := b.size.x < 60.0      # the shop's: clear of the bottle's cap
		l.position = Vector2(4, -2) if wee else Vector2(6, 1)
		l.add_theme_font_size_override("font_size", 12 if wee else 16)
		l.add_theme_color_override("font_color", Color(0.93, 0.89, 0.8))
		l.add_theme_color_override("font_outline_color", Color(0, 0, 0))
		l.add_theme_constant_override("outline_size", 5)
		b.add_child(l)
	l.visible = letter != ""
	l.text = letter


# T140: a stack's count in the slot's bottom-right corner (hidden for 1).
static func count_mark(b: Button, n: int) -> void:
	var l: Label = b.get_node_or_null("Count")
	if l == null:
		if n <= 1:
			return
		l = Label.new()
		l.name = "Count"
		l.mouse_filter = Control.MOUSE_FILTER_IGNORE
		l.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		l.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
		l.vertical_alignment = VERTICAL_ALIGNMENT_BOTTOM
		l.add_theme_font_size_override("font_size", 16)
		l.add_theme_color_override("font_color", Color(0.9, 0.78, 0.45))
		l.add_theme_color_override("font_outline_color", Color(0, 0, 0))
		l.add_theme_constant_override("outline_size", 4)
		b.add_child(l)
	l.visible = n > 1
	l.text = str(n)


func _style(b: Button, id: String, is_selected: bool, n: int = 1) -> void:
	count_mark(b, n)
	size_mark(b, id)
	b.icon = icon(id)
	var col := Inventory.rarity_color(id) if id != "" else Color(0.3, 0.26, 0.22)
	if is_selected:
		col = Color.WHITE
	for state in ["normal", "hover", "pressed", "disabled"]:
		b.add_theme_stylebox_override(state, UITheme.slot_style(col, is_selected))
	UITheme.rarity_rim(b, id)
	var pick: NinePatchRect = b.get_node_or_null("Pick")
	if pick == null:
		pick = NinePatchRect.new()
		pick.name = "Pick"
		pick.texture = load("res://ui/slot_pick.png")
		for side in ["left", "top", "right", "bottom"]:
			pick.set("patch_margin_" + side, 24)
		pick.position = Vector2(-10, -10)
		pick.size = b.size + Vector2(20, 20)
		pick.mouse_filter = Control.MOUSE_FILTER_IGNORE
		b.add_child(pick)
	pick.visible = is_selected


func _on_action() -> void:
	var it := Inventory.info(selected_id())
	if selected.has("bag") and it.get("slot", "") == "pack":
		var n: int = inv.open_pack(selected["bag"])
		if n > 0:      # let go of it, so a third tap reads the next pack and never opens it
			_select({})
			note = "[font_size=25]%d %s[/font_size]\n[color=%s]%s[/color]" % [n, many(it["holds"]), DIM, belt_line(inv, it["holds"])]
			refresh()
			if sound != null:
				sound.play("pickup")
		return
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
