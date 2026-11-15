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
	var old = sprite.get_meta("flash_tween", null)
	if old != null and (old as Tween).is_valid():
		(old as Tween).kill()
	sprite.modulate = col
	var tw := sprite.create_tween()
	tw.tween_property(sprite, "modulate", back_to, FLASH_TIME)
	sprite.set_meta("flash_tween", tw)
