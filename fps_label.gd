extends Label
# The frames a second, under the Dev button (owner, 2026-12-27: "a fps on the screen while playing in dev mode"): only in builds
# with the dev menu (main.DEV_MENU). "58 fps, low 31": the last second's average, and the pace its longest frame alone would make,
# so a hitch the average hides is seen too. 60 is the most it can say (project.godot, run/max_fps).

const EVERY := 1.0        # s between two readings
const GAP := 2.0          # s: a longer frame is a load or the phone put away, not a slow game (logbook.gd's)

var t := 0.0
var frames := 0
var longest := 0.0
var seen := Time.get_ticks_usec()    # by the clock: Godot cuts a slow frame's delta short


func _init() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS     # it goes on counting while a panel or the start screen holds the game
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	position = Vector2(1060, 72)                # between the Dev button and the minimap
	size = Vector2(210, 22)
	horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	add_theme_font_size_override("font_size", 16)
	add_theme_constant_override("outline_size", 5)
	add_theme_color_override("font_outline_color", Color.BLACK)


func _process(_delta: float) -> void:
	var now := Time.get_ticks_usec()
	count((now - seen) / 1000000.0)
	seen = now


# One frame that took `secs`.
func count(secs: float) -> void:
	if secs > GAP:
		return
	t += secs
	frames += 1
	longest = maxf(longest, secs)
	if t >= EVERY:
		text = "%d fps, low %d" % [roundi(frames / t), roundi(1.0 / longest)]
		t = 0.0
		frames = 0
		longest = 0.0
