extends Node2D

const VERSION := "v0.0.1"
const TILE := 64
const COLS := 20
const ROWS := 11
const STEP_TIME := 0.18

var player := Vector2i(5, 5)
var target := Vector2i(5, 5)
var moving := false
var draw_pos := Vector2.ZERO


func _ready() -> void:
	draw_pos = Vector2(player * TILE)
	var label := Label.new()
	label.text = "Mir Reborn " + VERSION
	label.position = Vector2(12, 8)
	label.add_theme_font_size_override("font_size", 28)
	add_child(label)


func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventMouseButton and event.pressed:
		var p := get_global_mouse_position()
		target = Vector2i(
			clampi(int(p.x / TILE), 0, COLS - 1),
			clampi(int(p.y / TILE), 0, ROWS - 1)
		)


func _process(_delta: float) -> void:
	if not moving and player != target:
		var step := Vector2i(signi(target.x - player.x), signi(target.y - player.y))
		player += step
		moving = true
		var tw := create_tween()
		tw.tween_property(self, "draw_pos", Vector2(player * TILE), STEP_TIME)
		tw.finished.connect(func(): moving = false)
	queue_redraw()


func _draw() -> void:
	for x in range(COLS + 1):
		draw_line(Vector2(x * TILE, 0), Vector2(x * TILE, ROWS * TILE), Color(0.25, 0.25, 0.3))
	for y in range(ROWS + 1):
		draw_line(Vector2(0, y * TILE), Vector2(COLS * TILE, y * TILE), Color(0.25, 0.25, 0.3))
	draw_rect(Rect2(draw_pos + Vector2(8, 8), Vector2(TILE - 16, TILE - 16)), Color(0.8, 0.2, 0.2))
