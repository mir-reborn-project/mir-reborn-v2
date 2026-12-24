# T163: Saltmere's coast from the game camera (not in run_all.sh; xvfb-run):
#   SHOT_DIR=<dir> xvfb-run -a -s "-screen 0 1920x1080x24" godot --rendering-driver opengl3 --resolution 1920x1080 --path . -s tools/tests/t163_shots.gd
# At noon, the HUD hidden (t166_shots.gd's way): the west coast and the east coast zoomed out, then west of the town (the
# fisher's cliffs and the town's landing), the Grey Margaret's cove and the way down to it, the Salt's mouth, the west
# headland and its zawn, Last light's cove under the east cliffs, and the Grey Margaret's cove 1:1. Each view is centred
# on a tile (the hero stands on the nearest walkable one). Prints FAIL if a tile beside the open sea is over 0 m with no face
# before it, or if a coast piece that stands on a pad (T163b: the cliffs are real drops, their foot in "rock_feet") lies off it.
extends SceneTree
const Props := preload("res://data/props.gd")
const Elevation := preload("res://elevation.gd")
# name, the tile the view is centred on, the hero's tile (the nearest walkable one), its zoom
const SHOTS := [["t163_west_all", Vector2i(45, 236), Vector2i(60, 232), 0.2], ["t163_east_all", Vector2i(222, 234), Vector2i(222, 232), 0.2],
	["t163_west", Vector2i(74, 238), Vector2i(76, 233), 0.5], ["t163_cove", Vector2i(52, 238), Vector2i(62, 237), 0.5],
	["t163_mouth", Vector2i(172, 238), Vector2i(166, 234), 0.5], ["t163_headland", Vector2i(16, 238), Vector2i(14, 234), 0.5],
	["t163_east", Vector2i(236, 238), Vector2i(229, 236), 0.5], ["t163_cove_1x", Vector2i(60, 240), Vector2i(62, 238), 1.0]]
var g
var t := 0.0
var step := -1
var moved := -1


func _initialize() -> void:
	g = load("res://main.tscn").instantiate()
	root.add_child(g)


func land_near(p: Vector2i) -> Vector2i:
	for r in 12:
		for dy in range(-r, r + 1):
			for dx in range(-r, r + 1):
				var q := p + Vector2i(dx, dy)
				if g.astar.is_in_boundsv(q) and not g.astar.is_point_solid(q):
					return q
	return p


func _process(delta: float) -> bool:
	t += delta
	if step == -1 and t > 1.0:
		var bad := 0
		var rows: Array = g.map_def["rows"]
		var feet: Dictionary = g.map_def.get("rock_feet", {})
		var faced := {}      # T163b: the tiles of the coast's cliffs, their lips over the sea
		var pads := []        # [tile, id]: the coast's pieces that stand on a pad
		for at: Vector2i in g.map_def["rocks"]:
			var ids := (g.map_def["rocks"][at] as String).split("|")
			for i in ids.size():
				var id := ids[i].get_slice(":", 0)
				if not (id.begins_with("tall_shore") or id.begins_with("shore_") or id.begins_with("crag_") or id.begins_with("outcrop_")):
					continue
				if int((feet.get(at, []) as Array)[i]) < 0 if feet.has(at) else true:
					pads.append([at, id])
					continue
				var foot = Props.ANCHORS.get("%s/rockfoot_%s" % [g.theme["id"], id])
				for k in int(foot[0]) * int(foot[1]):
					faced[at + Vector2i(k % int(foot[0]), k / int(foot[0]))] = true
		for y in range(1, rows.size() - 1):
			for x in range(1, (rows[0] as String).length() - 1):
				if (rows[y] as String)[x] != "~" and g.elev.at(x, y) > 0.0 and not faced.has(Vector2i(x, y)):
					for d in [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1)]:
						if (rows[y + d.y] as String)[x + d.x] == "~" and y + d.y >= 250:
							bad += 1
		print(("FAIL t163: %d tiles beside the open sea above 0 m" % bad) if bad else "PASS t163: the shore at 0 m")
		var uneven := 0
		var n := 0
		for one: Array in pads:
			var foot = Props.ANCHORS.get("%s/rockfoot_%s" % [g.theme["id"], one[1]])
			if foot != null:
				n += 1
				if g.elev.unevenness(Rect2i(one[0], Vector2i(foot[0], foot[1]))) > Elevation.PAD_TOL:
					uneven += 1
		print(("FAIL t163: %d of %d coast pieces off a flat pad" % [uneven, n]) if uneven else "PASS t163: %d rock pieces on flat pads" % n)
		step = 0
		t = 0.0
	if step >= 0 and step < SHOTS.size():
		if moved != step:
			moved = step
			var at := land_near(SHOTS[step][2])
			g.player = at
			g.draw_grid = Vector2(at)
			g.target = at
			g.world.update_sectors(true)
			print("  %s: the hero at %s (%.2f m)" % [SHOTS[step][0], at, g.elev.at(at.x, at.y)])
		g.daynight.paused = true
		g.daynight.time = 0.5
		g.camera.zoom = Vector2.ONE * SHOTS[step][3]
		g.camera.offset = g.grid_to_screen(Vector2(SHOTS[step][1])) - g.grid_to_screen(Vector2(g.player))
		g.hud.visible = false
		if t > 3.0:
			var dir := OS.get_environment("SHOT_DIR")
			root.get_texture().get_image().save_png((dir if dir != "" else "/tmp").path_join(SHOTS[step][0] + ".png"))
			step += 1
			t = 0.0
	if step >= SHOTS.size():
		print("t163_shots done")
		quit(0)
		return true
	return false
