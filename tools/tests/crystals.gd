# The dungeons' glowing crystals (crystals.gd; owner, 2026-12-31). On every floor and in both boss chambers:
#   - the light is crystal, not torches, and every piece asked for is in the theme's sheet (a missing one is a script error);
#   - the drop-offs are lit from underneath: most edge tiles with dark in sight under them carry light;
#   - the gauntlet and the boss chambers hold more crystals than the rest of their dungeon, on the walls and under the edges;
#   - no phone's screen (2400x1080) holds more crystals' lights than the pass has room for beside the hero's and the stairs'.
extends SceneTree
const MAPS := ["warrens", "warrens_2", "warrens_3", "warrens_den", "hollow", "hollow_2", "hollow_3", "hollow_4", "hollow_chamber"]
const MOST := 20          # of lighting.gdshader's 24: the hero's, a stair's and a landmark's are the rest
var g
var bad := 0


func check(ok: bool, what: String) -> void:
	if not ok:
		bad += 1
		print("FAIL ", what)


func _initialize() -> void:
	g = load("res://main.tscn").instantiate()
	root.add_child(g)


func _process(_delta: float) -> bool:
	var plain := {}
	for id: String in MAPS:
		g.load_map(id, "S")
		var c = g.crystals
		check(not c.look.is_empty(), id + " has no crystal light")
		check(g.torches.size() > 0 and g.torches.all(func(q: Dictionary) -> bool: return q.has("light")), id + ": a torch still hangs")
		var n := {true: [0, 0, 0, 0], false: [0, 0, 0, 0]}      # rich -> wall faces, crystals on them, edges with room, clusters under them
		for y in g.map_h - 1:
			for x in g.map_w - 1:
				var t := Vector2i(x, y)
				if g.world.ground_at(t) >= 0:
					for side: String in ["x", "y"]:
						if c.is_edge(t, side) and c.room(t, side) > 60.0:
							n[c.is_rich(t)][2] += 1
							n[c.is_rich(t)][3] += int(c.hangs(t, side))
				elif g.world.ground_at(t + Vector2i(0, 1)) >= 0 or g.world.ground_at(t + Vector2i(1, 0)) >= 0:
					n[c.is_rich(t)][0] += 1
		for t: Vector2i in g.world.torch_at:
			n[c.is_rich(t)][1] += 1
		var per := func(rich: bool, a: int) -> float: return float(n[rich][a + 1]) / maxf(1.0, n[rich][a])
		var theme: String = g.map_def["theme"]
		if not c.all_rich:
			plain[theme] = [maxf(plain.get(theme, [0.0, 0.0])[0], per.call(false, 0)), maxf(plain.get(theme, [0.0, 0.0])[1], per.call(false, 2))]
		check(per.call(true, 0) > 1.2 * (plain[theme][0] if c.all_rich else per.call(false, 0)), "%s: no more crystals on the walls of its rich part" % id)
		check(per.call(true, 2) > 1.5 * (plain[theme][1] if c.all_rich else per.call(false, 2)), "%s: no more crystals under the edges of its rich part" % id)
		var most := 0
		for here: Vector2i in g.world.torch_at:      # the busiest screens are round a crystal
			var mid: Vector2 = c.heart_of(here)
			var seen := 0
			for q: Array in c.lights().values():
				seen += int(absf(q[0].x - mid.x) < 1200 + q[1][0] and absf(q[0].y - mid.y) < 540 + q[1][0] / 1.5)
			most = maxi(most, seen)
		check(most <= MOST, "%s: %d crystals light one screen (at most %d)" % [id, most, MOST])
		print("%-14s on walls %.2f a face (rich %.2f), under edges %.2f (rich %.2f), at most %d lights a screen" % [id, per.call(false, 0), per.call(true, 0),
			per.call(false, 2), per.call(true, 2), most])
	g.load_map("saltmere", "S")
	check(g.crystals.look.is_empty(), "Saltmere is lit by crystal")
	check(g.crystals.sheet == null, "a dungeon's crystals are still held in Saltmere (run 811: the browser build over its 230 MB)")
	print("PASS crystals" if bad == 0 else "FAIL crystals: %d" % bad)
	quit(1 if bad > 0 else 0)
	return true
