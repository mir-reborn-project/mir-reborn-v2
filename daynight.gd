extends RefCounted
class_name DayNight
# Day and night for maps with "day_night": true (Saltmere). Not saved.
# time: 0 = midnight, 0.5 = noon. main.gd calls advance() every frame.

const DAY_SECONDS := 600.0
const START_TIME := 0.3
const NIGHT := Color(0.34, 0.36, 0.5)       # moonlit but readable
const TWILIGHT := Color(0.78, 0.6, 0.5)     # warm grey-orange
const DAY := Color(1, 1, 1)
# Keyframes: [time, colour]. Day is white from 0.27 to 0.73.
const KEYS := [
	[0.0, NIGHT], [0.18, NIGHT], [0.22, TWILIGHT], [0.27, DAY],
	[0.73, DAY], [0.78, TWILIGHT], [0.82, NIGHT], [1.0, NIGHT],
]

var time := START_TIME
var paused := false   # tests pin the time


func advance(delta: float) -> void:
	if not paused:
		time = fposmod(time + delta / DAY_SECONDS, 1.0)


func ambient() -> Color:
	for i in range(1, KEYS.size()):
		var a: Array = KEYS[i - 1]
		var b: Array = KEYS[i]
		if time <= b[0]:
			var k: float = (time - a[0]) / maxf(0.0001, b[0] - a[0])
			return (a[1] as Color).lerp(b[1], k)
	return NIGHT


# 1 by day, 0 at night: the fraction of the way from night to day white.
func shadow_strength() -> float:
	var a := ambient()
	return clampf((a.r - NIGHT.r) / (1.0 - NIGHT.r), 0.0, 1.0)


func lamps_on() -> bool:
	var a := ambient()
	return a.r < 0.99 or a.g < 0.99 or a.b < 0.99


# ---- lamp glass glow (T15)
# Lantern glass: 2.1 m above the post's foot (the lantern hangs about 1.88-2.38 m
# in build_lamppost); 1 m is 48 px on screen.
const LANTERN_HEIGHT := 100.0
# The lantern hangs off the arm, right of and below the post top on screen (checked on w_night.png).
const LANTERN_OFFSET := Vector2(22, 16)
const LAMP_FOOT_LIFT := 16.0   # pool of light centre above the tile centre
const LAMP_COLOUR := Color(1.0, 0.75, 0.42)
static var _glow_tex: GradientTexture2D
static var _glow_mat: CanvasItemMaterial


# One small additive glow, shared texture and material. A holder just in front
# of the post (so y-sorting draws it over the post) carries the sprite up to the glass.
static func build_glow(tile_pos: Vector2, offset := LANTERN_OFFSET) -> Node2D:
	if _glow_tex == null:
		var grad := Gradient.new()
		grad.set_color(0, Color(1, 1, 1, 1))
		grad.set_color(1, Color(1, 1, 1, 0))
		_glow_tex = GradientTexture2D.new()
		_glow_tex.gradient = grad
		_glow_tex.fill = GradientTexture2D.FILL_RADIAL
		_glow_tex.fill_from = Vector2(0.5, 0.5)
		_glow_tex.fill_to = Vector2(1.0, 0.5)
		_glow_tex.width = 48
		_glow_tex.height = 48
		_glow_mat = CanvasItemMaterial.new()
		_glow_mat.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
	var holder := Node2D.new()
	holder.position = tile_pos + Vector2(0, 2)
	var spr := Sprite2D.new()
	spr.texture = _glow_tex
	spr.material = _glow_mat
	spr.modulate = Color(LAMP_COLOUR.r, LAMP_COLOUR.g, LAMP_COLOUR.b, 0.0)
	spr.position = offset + Vector2(0, -LANTERN_HEIGHT - 2.0)
	holder.add_child(spr)
	holder.visible = false
	return holder


# Fade every glow in: hidden by day, full at night.
func fade_glows(glows: Array) -> void:
	var k := 1.0 - shadow_strength()
	for h: Node2D in glows:
		h.visible = k > 0.01
		(h.get_child(0) as Sprite2D).modulate.a = k
