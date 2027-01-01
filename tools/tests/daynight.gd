# Day and night test: at midnight Saltmere is darker, lamps are lit and shadows
# are off; at noon the lighting pass has no lights. T207: the drowned in the salt chapel's pews come and go with the lanterns' glass,
# and so does the light in the great salt crystal by its altar (T212), which stands there by day too.
#   godot --headless --path . --fixed-fps 60 -s tools/tests/daynight.gd
extends SceneTree
var g
var t := 0.0
var step := 0
var glow_ok := false
var fails: Array[String] = []
const PEWS := Rect2i(86, 250, 6, 4)
# the time of day, how far in the drowned must be (-1: as far as the lanterns, and part of the way)
const HOURS := [[0.5, 0.0, "noon"], [0.795, -1.0, "dusk"], [0.0, 1.0, "midnight"], [0.205, -1.0, "dawn"], [0.5, 0.0, "noon again"]]
var hour := 0
var souls := 0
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
			souls = g.npcs.size()
			g.player = Vector2i(88, 248)      # the foot of the chapel's altar, where he wakes
			g.draw_grid = Vector2(g.player)
			g.target = g.player
			g.daynight.time = HOURS[0][0]
			step = 4
			t = 0.0
		4:
			if t < 0.5:
				return false
			the_drowned(HOURS[hour])
			hour += 1
			t = 0.0
			if hour < HOURS.size():
				g.daynight.time = HOURS[hour][0]
				return false
			if fails.is_empty():
				print("PASS daynight")
				print("PASS lamp glow")
				quit(0)
			else:
				print("FAIL daynight: ", ", ".join(fails))
				quit(1)
	return false


# T207: who sits in the pews: columns of a picture among the lamp glows, and nothing else in the game knows of them.
func the_drowned(h: Array) -> void:
	var there: Array[float] = []
	var glow: Array[float] = []      # T212: the crystal's columns
	var lamp := -1.0
	for n: Node2D in g.lamp_glows:
		var pic: Sprite2D = n.get_child(0)
		if n.get_meta(&"of", "") == "chapel_glow":
			glow.append(pic.modulate.a if n.visible else 0.0)
		elif pic.material is ShaderMaterial:
			there.append(pic.modulate.a if n.visible else 0.0)
		elif lamp < 0.0:
			lamp = pic.modulate.a if n.visible else 0.0
	check(there.size() > 0, "%s: the drowned's picture is up (%d columns)" % [h[2], there.size()])
	if there.is_empty():
		return
	var want: float = lamp if h[1] < 0.0 else h[1]
	check(absf(there.min() - want) < 0.01 and absf(there.max() - want) < 0.01, "%s: the drowned are %.2f in (%.2f to %.2f)" % [h[2], want, there.min(), there.max()])
	check(glow.size() > 0 and absf(glow.min() - want) < 0.01 and absf(glow.max() - want) < 0.01, "%s: the light in the great crystal is %.2f in (%d columns)" % [h[2], want, glow.size()])
	if h[1] < 0.0:
		check(lamp > 0.1 and lamp < 0.9, "%s: part of the way, as the lanterns' glass (%.2f)" % [h[2], lamp])
	var taken: Array = (g.npcs + g.monsters).filter(func(m: Dictionary) -> bool: return PEWS.has_point(m["pos"]))
	check(taken.is_empty() and g.npcs.size() == souls, "%s: none of them is a villager or a foe" % h[2])
	check(g.buildings.all(func(b: Dictionary) -> bool: return not (b.get("rock", "") as String).begins_with("chapel_dead")), "%s: none of them is on the list of buildings" % h[2])
	check(g.buildings.any(func(b: Dictionary) -> bool: return b.get("rock", "") == "chapel_altar") and g.buildings.all(func(b: Dictionary) -> bool: return b.get("rock", "") != "chapel_glow"),
			"%s: the crystal itself stands with the altar, its light on no list" % h[2])
	check(g.is_solid(Vector2i(89, 246)), "%s: nobody walks through it" % h[2])
