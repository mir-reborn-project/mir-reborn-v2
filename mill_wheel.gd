# T180: the mill's wheel, turning. tiles/<theme>/mill_wheel.png is an eighth of a turn in eight pictures (tools/mill.py: the wheel
# is one eighth eight times over, so they go round for ever), FPS of them a second, slower at night when the sluice is let down;
# mill_spill.png is the water on it, its streaks slid by falls.gdshader. Drawn over the house's own columns and behind whoever
# stands before the house; kept with the house's sector, so it is freed with it. world.gd build_building makes it.
extends Sprite2D
const FallsShader := preload("res://falls.gdshader")
const FPS := 6.0
const LINE_A := Vector2(229.15, 40.7)      # the launder's line (tools/mill.py LAUNDER), province tiles
const LINE_B := Vector2(227.1, 52.0)
const NIGHT := 0.5          # of its pace by day
var game
var spill: ShaderMaterial
var clock := 0.0


# The wheel for the house g (a group of world.place_buildings), its slices just made.
static func build(game, g: Dictionary) -> Sprite2D:
	var dir: String = game.theme["dir"]
	var ids: String = "%s/" % game.theme["id"]
	var props: Dictionary = game.Props.ANCHORS
	var w: Sprite2D = load("res://mill_wheel.gd").new()
	w.game = game
	w.texture = load(dir + "mill_wheel.png")
	w.hframes = 4
	w.vframes = 2
	w.centered = false
	# where the picture's anchor, the house's middle, lies on the screen: as add_building has it
	var r: Rect2i = g["rect"]
	var mid := Vector2(r.position) + Vector2(r.size - Vector2i.ONE) * 0.5
	var up_m = game.world.piece_lift(r)      # null on a map without heights (the kit's gym)
	var lift: float = 0.0 if up_m == null else up_m
	var at := Vector2((mid.x - mid.y) * 0.5 * game.TILE_W, (mid.x + mid.y) * 0.5 * game.TILE_H - lift)
	# just behind a hero before the house's corner; the house's columns under it sort before it
	var front: float = game.grid_to_screen(Vector2(r.end) - Vector2(1, 0)).y - 2.0
	var a: Array = props[ids + "mill_wheel"]
	w.position = Vector2(at.x, front)
	w.offset = at - w.position - Vector2(a[0], a[1])
	for sl: Sprite2D in game.buildings[-1]["slices"]:
		if sl.position.x > at.x and sl.position.y > front - 1.0:
			var up: float = sl.position.y - (front - 1.0)
			sl.position.y -= up
			sl.offset.y += up / sl.scale.y
	var s := Sprite2D.new()
	var b: Array = props[ids + "mill_spill"]
	s.texture = load(dir + "mill_spill.png")
	s.centered = false
	s.offset = at - w.position - Vector2(b[0], b[1])
	w.spill = ShaderMaterial.new()
	w.spill.shader = FallsShader
	w.spill.set_shader_parameter("flow", load(dir + "rockflow_mill_0.png"))
	w.spill.set_shader_parameter("noise", load("res://tiles/noise.png"))
	s.material = w.spill
	w.add_child(s)
	return w


# The glow of the lantern on the corner by it, over the house's columns (they sort before a glow at the glass's own height).
static func glow(game, g: Dictionary) -> Node2D:
	var at := Vector2(g["glass2"].x, game.grid_to_screen(Vector2(g["rect"].end) - Vector2(1, 0)).y - 2.0)
	return game.DayNight.build_glow(at, g["glass2"] - at + Vector2(0, game.DayNight.LANTERN_HEIGHT))


# The launder's columns (the piece `launder`, just made): it comes off the cliff's top over the cliff's own columns and runs high over
# the ground, so each sorts on the ground under the trough, none behind the cliff's foot.
static func stand_launder(game, slices: Array) -> void:
	for sl: Sprite2D in slices:
		var c: float = sl.position.x / (game.TILE_W * 0.5)          # x - y of the line's point in this column
		var f: float = clampf((LINE_A.x - LINE_A.y - c) / ((LINE_A.x - LINE_A.y) - (LINE_B.x - LINE_B.y)), 0.0, 1.0)
		var p := LINE_A.lerp(LINE_B, f)
		var y: float = maxf(game.grid_to_screen(Vector2(p.x, maxf(p.y, 44.5))).y, game.grid_to_screen(Vector2(229, 45)).y + 8.0)
		sl.offset.y += (sl.position.y - y) / sl.scale.y
		sl.position.y = y


func _process(delta: float) -> void:
	clock = fposmod(clock + delta * FPS * (NIGHT if game.daynight.lamps_on() else 1.0), hframes * vframes)
	frame = int(clock)
