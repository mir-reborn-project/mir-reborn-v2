extends Control
# T100c: the boat out to the island. A boatman stands at each end of the crossing (a map's "boatmen": the quay's
# steps and the island's jetty; `main.gd` NPC_TYPES "boatman"). Tapped, the hero walks to him and this small window
# offers the trip; "Row out" fades the screen, stands the hero beside the boatman at the other end and fades back:
# Mir's way, no voyage on screen. Built in code like quest_ui.gd.

const FADE := 0.45
const GOLD := Color(1.0, 0.82, 0.35)

var game
var npc = null                 # the boatman who made the offer
var crossing := false
var title_label: Label
var text_label: Label
var veil: ColorRect


func setup(g, layer: Node) -> void:
	game = g
	position = Vector2(380, 70)     # T196: in the middle, as every panel
	size = Vector2(520, 250)
	visible = false
	var bg := Panel.new()
	bg.size = size
	add_child(bg)
	title_label = _label("", Vector2(24, 14), 30, GOLD)
	text_label = _label("", Vector2(24, 70), 22, Color(0.86, 0.82, 0.76))
	text_label.size = Vector2(472, 90)
	text_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_button("Row out", Vector2(24, 170), row)
	_button("Not now", Vector2(264, 170), close)
	layer.add_child(self)
	veil = ColorRect.new()          # the fade: over everything, never takes a tap
	veil.color = Color(0, 0, 0, 0)
	veil.size = Vector2(4096, 4096)
	veil.mouse_filter = Control.MOUSE_FILTER_IGNORE
	layer.add_child(veil)


func _label(text: String, pos: Vector2, font_size: int, col: Color) -> Label:
	var l := Label.new()
	l.text = text
	l.position = pos
	l.add_theme_font_size_override("font_size", font_size)
	if font_size >= 26:
		l.theme_type_variation = "Heading"
	l.add_theme_color_override("font_color", col)
	add_child(l)
	return l


func _button(text: String, pos: Vector2, cb: Callable) -> Button:
	var b := Button.new()
	b.text = text
	b.position = pos
	b.size = Vector2(220, 64)
	b.focus_mode = Control.FOCUS_NONE
	b.add_theme_font_size_override("font_size", 24)
	b.pressed.connect(cb)
	add_child(b)
	return b


# The boatman n offers the trip to where his own `ferry_to` says.
func open(n: Dictionary) -> void:
	if not n.has("ferry_to"):      # (a boatman of the dev lineup, standing on no shore)
		return
	game.close_panels()     # T182
	npc = n
	title_label.text = n["name"]
	text_label.text = n["offer"]
	visible = true


func close() -> void:
	visible = false
	npc = null


# "Row out" / "Row back": fade, land the hero beside the boatman at the far end, fade back. False if refused.
func row() -> bool:
	if npc == null or crossing or game.hero_dead:
		return false
	var dest := landing(npc["ferry_to"])
	if dest == game.world.NO_SECTOR:
		game.show_banner("The boat is not at the landing")
		return false
	crossing = true
	visible = false
	npc = null
	game.target = game.player
	game.attack_target = null
	var tw := create_tween()
	tw.tween_property(veil, "color:a", 1.0, FADE)
	tw.tween_callback(func() -> void: land(dest))
	tw.tween_interval(0.15)
	tw.tween_property(veil, "color:a", 0.0, FADE)
	tw.tween_callback(func() -> void: crossing = false)
	return true


# The free tile nearest `near` (a boatman's neighbour), or NO_SECTOR.
func landing(near: Vector2i) -> Vector2i:
	var best: Vector2i = game.world.NO_SECTOR
	var bd := 99
	for dy in range(-2, 3):
		for dx in range(-2, 3):
			var t := near + Vector2i(dx, dy)
			var d := maxi(absi(dx), absi(dy))
			if d < bd and game.tile_free(t):
				best = t
				bd = d
	return best


func land(t: Vector2i) -> void:
	game.stop_step()   # T169: a tap while the screen fades sets him walking
	game.player = t
	game.target = t
	game.draw_grid = Vector2(t)
	game.attack_target = null
	game.world.update_sectors(true)
	game.sound.play("door")
