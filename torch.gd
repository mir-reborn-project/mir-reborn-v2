extends Node2D
# A flickering torch on a wall face. Lights come from update_lights().

const WALL_H := 44.0           # main.gd's
var outward := Vector2.ZERO
var phase := 0.0
var height := WALL_H * 0.55    # px above the face's foot (T136: a map's "torch_height")
const FLAME := preload("res://fx/fx_torch.png")
var sconce: Texture2D = null   # T146: the rendered iron sconce (a theme's prop_sconce_0/_1), its anchor on the face
var anchor := Vector2.ZERO

# the flame's foot, from the face's foot: on the sconce's pitch head, ~0.38 m out and ~0.44 m up its cage

func flame_pos() -> Vector2:
	if sconce != null:
		return Vector2(0, -height) + outward * 19 + Vector2(0, -22)
	return Vector2(0, -height) + outward * 7 + Vector2(0, -12)


func _process(_delta: float) -> void:
	queue_redraw()


func flame(at: Vector2, w: float, h: float, sway: float, c: Color) -> void:
	draw_colored_polygon(PackedVector2Array([
		at + Vector2(-w * 0.5, 0), at + Vector2(-w * 0.4 + sway * 0.5, -h * 0.45),
		at + Vector2(sway, -h), at + Vector2(w * 0.4 + sway * 0.5, -h * 0.45),
		at + Vector2(w * 0.5, 0), at + Vector2(0, w * 0.3)]), c)


func _draw() -> void:
	var t := Time.get_ticks_msec() / 1000.0
	var base := Vector2(0, -height)
	var tip := flame_pos()
	if sconce != null:
		draw_texture(sconce, base - anchor)
	else:
		draw_rect(Rect2(base + Vector2(-4, -2), Vector2(8, 10)), Color(0.1, 0.09, 0.08))
		draw_line(base + Vector2(0, 4), tip, Color(0.3, 0.2, 0.12), 4.0)
	if sconce != null:   # T146: the rendered flame (fx_torch's steady frames, either row), the glow left to the light
		var fr: int = [2, 3, 4, 3][int(t * 9.0 + phase * 3.0) % 4]
		var row := int(phase * 10.0) % 2
		var s := 0.44 * (1.0 + 0.07 * sin(t * 13.0 + phase) + 0.04 * sin(t * 7.3 + phase * 2.0))
		draw_texture_rect_region(FLAME, Rect2(tip + Vector2(-48, -92) * s, Vector2(96, 96) * s), Rect2(fr * 96, row * 96, 96, 96))
		return
	var f := 1.0 + 0.15 * sin(t * 13.0 + phase) + 0.1 * sin(t * 7.3 + phase * 2.0)
	var sway := 2.5 * sin(t * 5.0 + phase)
	draw_circle(tip + Vector2(0, -6), 18 * f, Color(1.0, 0.5, 0.1, 0.16))
	flame(tip, 12 * f, 24 * f, sway, Color(1.0, 0.42, 0.08))
	flame(tip, 8 * f, 16 * f, sway * 0.7, Color(1.0, 0.72, 0.22))
	flame(tip, 4 * f, 9 * f, sway * 0.4, Color(1.0, 0.95, 0.7))
