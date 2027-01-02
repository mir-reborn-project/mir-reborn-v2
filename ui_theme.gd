extends RefCounted
# The one Theme for every panel (bag, talents, trade, quests, dev menu, chat log):
# carved dark stone, gold rules, Marcellus SC headings and Spectral text. Nine-patch
# art comes from tools/gen_ui.py (panel.png, button9*.png, slot.png).
# Main sets it as `theme` on each panel; panels just add Panels, Buttons and Labels.
# Variations: Button/"SlotButton" (item slots), Label/"Heading", Panel/"ChatPanel".

const TEXT := Color(0.88, 0.83, 0.74)
const GOLD := Color(1.0, 0.82, 0.35)
const DIM := Color(0.62, 0.58, 0.52)
const Inventory := preload("res://inventory.gd")


static func _tex(file: String, margin: int, tint := Color.WHITE) -> StyleBoxTexture:
	var sb := StyleBoxTexture.new()
	sb.texture = load("res://ui/" + file)
	sb.set_texture_margin_all(margin)
	sb.modulate_color = tint
	return sb


static func _pad(sb: StyleBoxTexture, p: float) -> StyleBoxTexture:
	sb.set_content_margin_all(p)
	return sb


static func build() -> Theme:
	var t := Theme.new()
	var body: Font = load("res://fonts/Spectral-Medium.ttf")
	var head: Font = load("res://fonts/MarcellusSC.ttf")
	t.default_font = body
	t.default_font_size = 20

	t.set_stylebox("panel", "Panel", _tex("panel.png", 40))
	t.set_type_variation("ChatPanel", "Panel")
	t.set_stylebox("panel", "ChatPanel", _tex("panel.png", 40, Color(1, 1, 1, 0.78)))

	t.set_font("font", "Label", body)
	t.set_color("font_color", "Label", TEXT)
	t.set_color("font_shadow_color", "Label", Color(0, 0, 0, 0.7))
	t.set_constant("shadow_offset_x", "Label", 1)
	t.set_constant("shadow_offset_y", "Label", 1)
	t.set_type_variation("Heading", "Label")
	t.set_font("font", "Heading", head)
	t.set_color("font_color", "Heading", GOLD)

	t.set_font("normal_font", "RichTextLabel", body)
	t.set_font("bold_font", "RichTextLabel", head)
	t.set_color("default_color", "RichTextLabel", TEXT)

	t.set_font("font", "Button", head)
	for c in ["font_color", "font_hover_color", "font_pressed_color", "font_focus_color"]:
		t.set_color(c, "Button", Color(0.95, 0.86, 0.6))
	t.set_color("font_hover_color", "Button", Color(1.0, 0.95, 0.75))
	t.set_color("font_disabled_color", "Button", Color(0.5, 0.46, 0.4))
	t.set_stylebox("normal", "Button", _pad(_tex("button9.png", 16), 6))
	t.set_stylebox("hover", "Button", _pad(_tex("button9.png", 16, Color(1.25, 1.2, 1.1)), 6))
	t.set_stylebox("pressed", "Button", _pad(_tex("button9_down.png", 16), 6))
	t.set_stylebox("disabled", "Button", _pad(_tex("button9.png", 16, Color(0.55, 0.55, 0.55)), 6))
	t.set_stylebox("focus", "Button", StyleBoxEmpty.new())

	# item slots: the recess stays, its rarity colour comes from modulate_color
	t.set_type_variation("SlotButton", "Button")
	for s in ["normal", "hover", "pressed", "disabled"]:
		t.set_stylebox(s, "SlotButton", _slot())
	t.set_stylebox("hover", "SlotButton", _slot(Color(1.3, 1.25, 1.15)))
	return t


# The recess, and how near its edge a picture comes (owner, 2027-01-02: "fill the icon frame a little more"; it was the recess's own
# 14 px, which left a picture 22 of a shop slot's 50).
const SLOT_AIR := 7.0


static func _slot(tint := Color.WHITE) -> StyleBoxTexture:
	var sb := _tex("slot.png", 14, tint)
	sb.set_content_margin_all(SLOT_AIR)
	return sb


# A slot's look: the stone recess (brighter when selected). Rarity shows in `rarity_rim`.
static func slot_style(_col: Color, selected: bool) -> StyleBoxTexture:
	var sb := _slot()
	if selected:
		sb.modulate_color = Color(1.6, 1.5, 1.2)
	return sb


# A glowing rim in the item's rarity colour: a child NinePatchRect "Rim" of the slot button,
# added on first use, hidden for empty slots and commons (T53).
static func rarity_rim(b: Button, id: String) -> void:
	var rim := b.get_node_or_null("Rim") as NinePatchRect
	if rim == null:
		rim = NinePatchRect.new()
		rim.name = "Rim"
		rim.texture = load("res://ui/slot_rim.png")
		for side in ["left", "top", "right", "bottom"]:
			rim.set("patch_margin_" + side, 14)
		rim.set_anchors_preset(Control.PRESET_FULL_RECT)
		rim.mouse_filter = Control.MOUSE_FILTER_IGNORE
		var mat := CanvasItemMaterial.new()
		mat.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
		rim.material = mat
		b.add_child(rim)
	var shown: bool = id != "" and Inventory.info(id).get("rarity", "common") != "common"
	rim.visible = shown
	if shown:
		rim.modulate = Inventory.rarity_color(id)
