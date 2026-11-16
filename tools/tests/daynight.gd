# Day and night test: at midnight Saltmere is darker, lamps are lit and shadows
# are off; at noon the lighting pass has no lights.
#   godot --headless --path . --fixed-fps 60 -s tools/tests/daynight.gd
extends SceneTree
var g
var t := 0.0
var step := 0
var glow_ok := false
var fails: Array[String] = []
func _initialize() -> void:
	g = load("res://main.tscn").instantiate()
	root.add_child(g)
	g.daynight.paused = true
func check(ok: bool, what: String) -> void:
	print(("ok   " if ok else "FAIL ") + what)
	if not ok:
		fails.append(what)
func _process(delta: float) -> bool:
	t += delta
	if t < 0.5:
		return false
	match step:
		0:
			g.daynight.time = 0.5
			step = 1
			t = 0.0
		1:
			if t < 0.2:
				return false
			var mat: ShaderMaterial = g.light_mat
			check(g.daynight.ambient().r >= 0.99, "noon ambient is white")
			check(int(mat.get_shader_parameter("count")) == 0, "no lights at noon")
			check(absf(g.daynight.shadow_strength() - 1.0) < 0.001, "shadows full at noon")
			check(g.lamps.size() > 0, "lamps found in Saltmere (%d)" % g.lamps.size())
			var vis := 0
			for h: Node2D in g.lamp_glows:
				if h.visible:
					vis += 1
			glow_ok = vis == 0 and g.lamp_glows.size() > 0
			g.daynight.time = 0.0
			step = 2
			t = 0.0
		2:
			if t < 0.2:
				return false
			var mat: ShaderMaterial = g.light_mat
			var night: Color = g.daynight.ambient()
			check(night.r < 0.5, "midnight is darker than noon")
			check(g.daynight.shadow_strength() == 0.0, "shadow strength 0 at midnight")
			check(g.daynight.lamps_on(), "lamps on at midnight")
			check(g.shadow_root.modulate.a < 0.01, "shadow_root faded at midnight")
			# park the hero at a lamp so one is on screen
			var lp: Vector2 = g.lamps[0]
			var tile: Vector2i = g.screen_to_grid(lp + Vector2(0, DayNight.LAMP_FOOT_LIFT))
			g.player = tile
			g.draw_grid = Vector2(tile)
			g.target = tile
			step = 3
			t = 0.0
		3:
			if t < 0.2:
				return false
			var mat: ShaderMaterial = g.light_mat
			check(int(mat.get_shader_parameter("count")) >= 2, "lamp lights in the list (count %d)" % int(mat.get_shader_parameter("count")))
			var vis := 0
			for h: Node2D in g.lamp_glows:
				if h.visible:
					vis += 1
			check(glow_ok and vis == g.lamp_glows.size(), "lamp glow (%d lit at midnight, none at noon)" % vis)
			if fails.is_empty():
				print("PASS daynight")
				print("PASS lamp glow")
				quit(0)
			else:
				print("FAIL daynight: ", ", ".join(fails))
				quit(1)
	return false
