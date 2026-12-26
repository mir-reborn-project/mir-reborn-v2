extends Node
# T196: the one place that knows the picture's shape. The picture fills the screen (project.godot, aspect "expand"): 1280 x 720
# at least, wider on a long phone (1600 at 20:9), taller on a tablet (960 at 4:3), the size of everything the same.
# Everything on the screen is placed by hand on SHEET, a page of 1280 x 720; `corner` gives a holder that keeps its children
# at that page's place from one side of the picture (what stands on the left stays at the left edge), `hold` ties one Control
# the same way. Left, right, top and foot are counted inside the phone's safe area (its camera hole), the middle is the
# picture's own. It follows a resize; `changed` tells who draws to the edges itself.

signal changed

const SHEET := Vector2(1280, 720)
const TL := Vector2(0, 0)
const TR := Vector2(1, 0)
const BL := Vector2(0, 1)
const BR := Vector2(1, 1)
const TOP := Vector2(0.5, 0)
const FOOT := Vector2(0.5, 1)
const MID := Vector2(0.5, 0.5)
const LOOK := 0.5           # s between looks at the safe area: Android tells it only some time after the start, and says nothing

static var pretend := Rect2i()   # the tests: a safe area in window pixels, as a phone would tell it

var held: Array = []        # [Control, side, its place on the sheet]
var last := Rect2()
var look_t := 0.0


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS     # behind the start screen the tree is paused
	get_viewport().size_changed.connect(lay)


func _process(delta: float) -> void:
	look_t += delta
	if look_t >= LOOK:
		look_t = 0.0
		if safe(self) != last:
			lay()


# The whole picture, in the HUD's pixels.
static func view(n: Node) -> Rect2:
	return n.get_viewport().get_visible_rect() if n.is_inside_tree() else Rect2(Vector2.ZERO, SHEET)


# The part of it clear of the phone's camera hole. Only an app is told one: a browser keeps its page clear itself.
static func safe(n: Node) -> Rect2:
	var v := view(n)
	if not n.is_inside_tree():
		return v
	var px := pretend
	if px.size == Vector2i.ZERO and OS.has_feature("mobile") and not OS.has_feature("web"):
		px = DisplayServer.get_display_safe_area()
	var win := Vector2(n.get_tree().root.size)
	if px.size.x <= 0 or px.size.y <= 0 or win.x <= 0.0 or win.y <= 0.0:
		return v
	var k := v.size / win
	var s := Rect2(Vector2(px.position) * k, Vector2(px.size) * k).intersection(v)
	return s if s.size.x >= SHEET.x * 0.5 and s.size.y >= SHEET.y * 0.5 else v     # (nonsense from a phone hides nothing)


# How far the sheet is moved for what stands on `side`.
func shift(side: Vector2) -> Vector2:
	var v := view(self)
	var s := safe(self)
	var out := v.position + (v.size - SHEET) * 0.5
	for a in 2:
		if side[a] == 0.0:
			out[a] = s.position[a]
		elif side[a] == 1.0:
			out[a] = s.end[a] - SHEET[a]
	return out.round()


func hold(c: Control, side: Vector2) -> Control:
	held.append([c, side, c.position])
	c.position += shift(side)
	last = safe(self)
	return c


func corner(parent: Node, side: Vector2) -> Control:
	var c := Control.new()
	c.mouse_filter = Control.MOUSE_FILTER_IGNORE
	parent.add_child(c)
	return hold(c, side)


func lay() -> void:
	last = safe(self)
	held = held.filter(func(h: Array) -> bool: return is_instance_valid(h[0]))
	for h: Array in held:
		(h[0] as Control).position = (h[2] as Vector2) + shift(h[1])
	changed.emit()
