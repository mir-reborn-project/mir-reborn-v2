extends RefCounted
# T207: the drowned who sit in the salt chapel's pews by night (tools/pew_sitters.py, tools/chapel.py `sitters`). Scenery: each column of
# their picture hangs in a holder among game.lamp_glows, so daynight.gd's fade_glows brings them in as the lanterns are lit and takes them
# off at dawn. No clock of their own; nobody in game.npcs, game.monsters or game.buildings. T212: so does the great salt crystal's picture with
# the light in it, over the altar's own of it by day; it keeps still.
const PewShader := preload("res://pew_ghosts.gdshader")
const Props := preload("res://data/props.gd")
const MIDDLE := Vector2(88.5, 249.5)    # tools/chapel.py SCENES["chapel"]["at"]
const SHEET := "rocksheet_chapel"
const SITTERS := ["chapel_dead_l", "chapel_dead_r"]
const NIGHT := SITTERS + ["chapel_glow"]      # what hangs among the lamp glows
static var _mat: ShaderMaterial


# The piece of the chapel build_rock has just built. All of it wears the one material (which leaves stone and wood alone), or every column
# of a pew and of who sits in it would be a draw call to itself: 18 more by night instead of a few. The sitters' own columns come off the
# list of buildings (the pews' entry has the same tiles) and into their holders.
static func dress(game, g: Dictionary) -> void:
	var slices: Array = game.buildings[-1]["slices"]
	if _mat == null:
		_mat = ShaderMaterial.new()
		_mat.shader = PewShader
		var r: Array = Props.ANCHORS["saltmere/pewrails_chapel"]
		_mat.set_shader_parameter("rails", Vector4(r[0], r[1], r[2], r[3]))
		var top := INF                      # their columns lie under all the others on the sheet
		for id: String in SITTERS:
			for c: Array in Props.ANCHORS["saltmere/rockcell_rock_" + id][3]:
				if c[3] > 0:
					top = minf(top, c[1])
		_mat.set_shader_parameter("under", top - 6.0)
	if not g["id"] in NIGHT:
		for spr: Sprite2D in slices:
			spr.material = _mat
			spr.set_meta(&"mat", _mat)      # (painter.gd puts it back after the see-through window)
		return
	game.buildings.pop_back()
	_mat.set_shader_parameter("middle", Vector2((MIDDLE.x - MIDDLE.y) * 48.0, (MIDDLE.x + MIDDLE.y) * 32.0 - float(g.get("lift", 0.0))))
	for spr: Sprite2D in slices:
		var holder := Node2D.new()
		holder.position = spr.position + Vector2(0, 0.25)      # a hair in front of the pews' own column
		holder.visible = false
		holder.set_meta(&"of", g["id"])
		game.actors.remove_child(spr)
		holder.add_child(spr)
		spr.position = Vector2(0, -0.25)
		spr.material = _mat
		spr.modulate.a = 0.0
		game.actors.add_child(holder)
		game.world.keep(holder)
		game.lamp_glows.append(holder)
