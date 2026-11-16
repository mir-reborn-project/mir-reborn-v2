extends RefCounted
# Hit feedback: colour flashes on sprites. Not saved. `flashes` counts the flashes
# started (for the tests).

const FLASH_TIME := 0.12

var flashes := 0


# Sets the sprite's modulate to `col` and tweens it back to `back_to`.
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
	tw.tween_property(sprite, "modulate", back_to, FLASH_TIME)
	sprite.set_meta("flash_tween", tw)


# Attack wind-up: tints and enlarges the sprite for `time`, then sets `back_col` and
# `back_scale` (absolute scale). `tells` counts the wind-ups started (for the tests).
var tells := 0

func tell(sprite: Sprite2D, col: Color, scale: float, time: float, back_col: Color, back_scale: float) -> void:
	if sprite == null or not is_instance_valid(sprite):
		return
	tells += 1
	for key in ["flash_tween", "tell_tween"]:
		if sprite.has_meta(key):
			var old = sprite.get_meta(key)
			if old != null and (old as Tween).is_valid():
				(old as Tween).kill()
	sprite.modulate = col
	sprite.scale = Vector2.ONE * scale
	var tw := sprite.create_tween()
	tw.tween_interval(time)
	tw.tween_callback(func() -> void:
		sprite.modulate = back_col
		sprite.scale = Vector2.ONE * back_scale)
	sprite.set_meta("tell_tween", tw)
