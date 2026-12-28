extends Control
# Chat window (bottom-left, like the old MMOs): the last few things people said,
# fading out when nobody talks. say() also floats the line over the speaker's head
# for a few seconds. Taps pass through it to the world.

const LINES := 5
const LINE_H := 26
const FONT := 20
const PAD := Vector2(18, 10)      # the rows stand inside the frame's gilt line (the Lookout, T204)
const BOX := Rect2(12, 434, 612, LINES * LINE_H + 32)
const ROW := 580.0         # a row holds one line: what is longer loses its end
const STAY := 10.0         # seconds the log stays after the last line, then fades
const BUBBLE_TIME := 3.5
const BUBBLE_UP := 118.0   # pixels above the speaker's feet

var log_lines: Array = []    # [{"name", "text", "col"}]
var labels: Array[RichTextLabel] = []
var bg: Panel
var box: Control             # the log; fades on its own, bubbles don't (T196: main ties it to the foot's left corner)
var idle := 99.0
var bubbles: Array = []      # [{"node": CanvasItem, "label": Label, "t": float}]
var said := 0                # lines said (for the tests)


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	box = Control.new()
	box.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(box)
	bg = Panel.new()
	bg.theme_type_variation = "ChatPanel"
	bg.position = BOX.position
	bg.size = BOX.size
	bg.mouse_filter = Control.MOUSE_FILTER_IGNORE
	box.add_child(bg)
	for i in LINES:
		var l := RichTextLabel.new()
		l.bbcode_enabled = true
		l.scroll_active = false
		l.fit_content = false
		l.position = BOX.position + PAD + Vector2(0, i * LINE_H)
		l.size = Vector2(ROW, LINE_H + 4)
		l.add_theme_font_size_override("normal_font_size", FONT)
		l.add_theme_color_override("font_outline_color", Color.BLACK)
		l.add_theme_constant_override("outline_size", 4)
		l.mouse_filter = Control.MOUSE_FILTER_IGNORE
		box.add_child(l)
		labels.append(l)
	box.modulate.a = 0.0


# `speaker` is the sprite to float the line over (null for none).
func say(who: String, text: String, col: Color, speaker: CanvasItem) -> void:
	said += 1
	log_lines.append({"name": who, "text": text, "col": col})
	while log_lines.size() > LINES:
		log_lines.pop_front()
	var first := LINES - log_lines.size()
	for i in LINES:
		var l := labels[i]
		if i < first:
			l.text = ""
		else:
			var e: Dictionary = log_lines[i - first]
			l.text = "[color=#%s]%s:[/color] %s" % [(e["col"] as Color).to_html(false), e["name"], e["text"]]
	idle = 0.0
	if speaker != null:
		for b: Dictionary in bubbles:
			if b["node"] == speaker:
				b["t"] = BUBBLE_TIME + 1.0   # replace the old line below
		var lb := Label.new()
		lb.text = text
		lb.add_theme_font_size_override("font_size", 20)
		lb.add_theme_color_override("font_color", Color(1.0, 0.97, 0.85))
		lb.add_theme_color_override("font_outline_color", Color.BLACK)
		lb.add_theme_constant_override("outline_size", 6)
		lb.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		lb.mouse_filter = Control.MOUSE_FILTER_IGNORE
		add_child(lb)
		bubbles.append({"node": speaker, "label": lb, "t": 0.0})


func clear_bubbles() -> void:
	for b: Dictionary in bubbles:
		(b["label"] as Label).queue_free()
	bubbles.clear()


func _process(delta: float) -> void:
	idle += delta
	box.modulate.a = 0.0 if log_lines.is_empty() else clampf(1.0 - (idle - STAY) / 1.5, 0.0, 1.0)
	for i in range(bubbles.size() - 1, -1, -1):
		var b: Dictionary = bubbles[i]
		b["t"] += delta
		var node = b["node"]
		var lb: Label = b["label"]
		if b["t"] > BUBBLE_TIME or not is_instance_valid(node) or not (node as CanvasItem).is_visible_in_tree():
			lb.queue_free()
			bubbles.remove_at(i)
			continue
		lb.reset_size()
		var at: Vector2 = (node as CanvasItem).get_global_transform_with_canvas().origin
		lb.position = at - Vector2(lb.size.x * 0.5, BUBBLE_UP + lb.size.y)
		lb.modulate.a = clampf((BUBBLE_TIME - b["t"]) / 0.5, 0.0, 1.0)
