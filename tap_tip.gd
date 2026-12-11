extends PanelContainer
# The floating description box (owner request, 2026-12-11: "the first press bring up a floating description
# box and the second press activate it"; before it a talent could not be read until it was bought). A panel
# adds one as its last child and calls `tap(key, anchor, title, text, hint)` from an option's pressed handler:
# the first tap shows the option's name and text in a stone-and-gold box above the option (below it when there
# is no room) and returns false; a second tap of the same option while the box shows hides it and returns true:
# the panel then does what the option does. Another option's tap moves the box to it; `dismiss()` hides it
# (a panel closing, a tap on the panel's back). Combat buttons (the HUD's rings, potions) act at once.

const GOLD := Color(1.0, 0.82, 0.35)
const CREAM := Color(0.88, 0.83, 0.74)
const DIM := Color(0.62, 0.58, 0.52)
const WIDTH := 420.0
const GAP := 6.0
const PAD := Vector2(30, 24)   # inside the frame, clear of its corner scrolls (panel.png's 40 px corners)

var key = null           # the option shown, or null
var anchor: Control
var title_label: Label
var text_label: Label
var hint_label: Label


func _init() -> void:
	visible = false
	mouse_filter = Control.MOUSE_FILTER_IGNORE   # a tap through the box reaches what lies under it
	z_index = 50
	var sb := StyleBoxTexture.new()
	sb.texture = load("res://ui/panel.png")
	sb.set_texture_margin_all(40)
	sb.content_margin_left = PAD.x
	sb.content_margin_right = PAD.x
	sb.content_margin_top = PAD.y
	sb.content_margin_bottom = PAD.y
	add_theme_stylebox_override("panel", sb)
	var col := VBoxContainer.new()
	col.mouse_filter = Control.MOUSE_FILTER_IGNORE
	col.add_theme_constant_override("separation", 4)
	add_child(col)
	title_label = _line(col, "res://fonts/MarcellusSC.ttf", 22, GOLD)
	text_label = _line(col, "res://fonts/Spectral-Medium.ttf", 18, CREAM)
	hint_label = _line(col, "res://fonts/Spectral-Medium.ttf", 16, DIM)


func _line(col: Control, font: String, fs: int, c: Color) -> Label:
	var l := Label.new()
	l.add_theme_font_override("font", load(font))
	l.add_theme_font_size_override("font_size", fs)
	l.add_theme_color_override("font_color", c)
	l.add_theme_color_override("font_shadow_color", Color(0, 0, 0, 0.7))
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	l.custom_minimum_size.x = WIDTH - 2.0 * PAD.x
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	col.add_child(l)
	return l


# True on the second tap of the same option while the box shows it (act); otherwise shows the box and false.
func tap(k, at: Control, title: String, text: String, hint := "Tap again to choose.") -> bool:
	if visible and key == k:
		dismiss()
		return true
	show_for(k, at, title, text, hint)
	return false


func show_for(k, at: Control, title: String, text: String, hint := "") -> void:
	key = k
	anchor = at
	title_label.text = title
	title_label.visible = title != ""
	text_label.text = text
	text_label.visible = text != ""
	hint_label.text = hint
	hint_label.visible = hint != ""
	visible = true
	_place()
	_place.call_deferred()   # the wrapped labels settle their height a frame later


func dismiss() -> void:
	key = null
	anchor = null
	visible = false


func shows(k) -> bool:
	return visible and key == k


func _place() -> void:
	if not visible or anchor == null or not is_instance_valid(anchor):
		return
	reset_size()
	var r := anchor.get_global_rect()
	var view := get_viewport().get_visible_rect() if is_inside_tree() else Rect2(0, 0, 1280, 720)
	var p := Vector2(r.get_center().x - size.x * 0.5, r.position.y - size.y - GAP)
	if p.y < view.position.y:   # no room above: below it
		p.y = r.end.y + GAP
	p.x = clampf(p.x, view.position.x, view.end.x - size.x)
	p.y = clampf(p.y, view.position.y, view.end.y - size.y)
	global_position = p
