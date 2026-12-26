extends RefCounted
# Hit feedback: colour flashes on sprites, and the glow of a foe about to strike. Not saved. `flashes` counts the
# flashes started, `tells` the wind-ups (for the tests).

const FLASH_TIME := 0.12
const GLOW_START := 0.3      # T196: a wind-up's glow is seen from its first frame (a rat's took 0.2 s to show), then rises

var flashes := 0
var tells := 0


# Sets the sprite's modulate to `col` and fades it back to `back_to`, or in the middle of a wind-up to its glow.
func flash(sprite: CanvasItem, col: Color, back_to: Color) -> void:
	if sprite == null or not is_instance_valid(sprite):
		return
	flashes += 1
	if sprite.has_meta("flash_tween"):
		var old = sprite.get_meta("flash_tween")
		if old != null and (old as Tween).is_valid():
			(old as Tween).kill()
	sprite.modulate = col
	var tw := sprite.create_tween()
	tw.tween_method(func(u: float) -> void: sprite.modulate = col.lerp(sprite.get_meta(&"glow", back_to), u), 0.0, 1.0, FLASH_TIME)
	sprite.set_meta("flash_tween", tw)


func flashing(sprite: CanvasItem) -> bool:
	var tw = sprite.get_meta("flash_tween") if sprite.has_meta("flash_tween") else null
	return tw != null and (tw as Tween).is_valid() and (tw as Tween).is_running()


# How far a wind-up has risen, `u` of the way (0..1) through it: quickly at first, and still rising as the blow comes.
static func risen(u: float) -> float:
	return 1.0 - pow(1.0 - clampf(u, 0.0, 1.0), 1.6)


# T196: the wind-up, `u` of the way through (main.gd calls it every frame): `glow` over the sprite's own `tint`, not in place
# of it, so its fur, bone and shell are still seen, and the sprite `grow` times its own `scale` as the glow is full.
func tell(sprite: Sprite2D, u: float, tint: Color, glow: Color, scale: float, grow: float) -> void:
	var k := risen(u)
	var col := tint * Color.WHITE.lerp(glow, lerpf(GLOW_START, 1.0, k))
	sprite.set_meta(&"glow", col)
	sprite.scale = Vector2.ONE * scale * lerpf(1.0, grow, k)
	if not flashing(sprite):
		sprite.modulate = col


# The blow has come (bite or dodge), or the foe is dead: plain again.
func tell_over(sprite: Sprite2D, tint: Color, scale: float) -> void:
	sprite.remove_meta(&"glow")
	sprite.scale = Vector2.ONE * scale
	if not flashing(sprite):
		sprite.modulate = tint
