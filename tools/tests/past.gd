# T175: the land past Saltmere's west, north and east edges (data/world_saltmere.gd PAST, world.gd lay_past): no rock cube
# is left in the rows; the edge's own tiles stop him, all but the pass's road; nothing past the edge is in a table a path or
# a save reads, and the minimap is the map's own size; its strips are built beside an edge and never in the middle; the
# light is whole for 12 tiles and gone by the band's end; a tap past each edge walks him to the nearest tile, and never
# fails; a room has no such land.
#   godot --headless --path . --fixed-fps 60 -s tools/tests/past.gd
extends SceneTree
# where he stands, the tile past the edge that is tapped, where he should stop (within 2 tiles)
const TAPS := [[Vector2i(7, 198), Vector2i(-6, 198), Vector2i(2, 198)], [Vector2i(100, 5), Vector2i(100, -7), Vector2i(100, 1)],
		[Vector2i(248, 172), Vector2i(263, 172), Vector2i(253, 172)], [Vector2i(131, 5), Vector2i(131, -8), Vector2i(131, 0)]]
var g
var t := 0.0
var n := -1
var fails: Array[String] = []


func _initialize() -> void:
	g = load("res://main.tscn").instantiate()
	root.add_child(g)


func check(ok: bool, what: String) -> void:
	print(("ok   " if ok else "FAIL ") + what)
	if not ok:
		fails.append(what)


func _process(delta: float) -> bool:
	t += delta
	if n < 0:
		if t < 0.3:
			return false
		g.load_map("saltmere", Vector2i(128, 128))
		g.god_mode = true
		still()
		next()
		return false
	g.monsters.clear()
	if t < 5.0:
		return false
	var tap: Array = TAPS[n]
	check(g.cheb(g.player - tap[2]) <= 2, "a tap on %s from %s walks him to %s (he is at %s)" % [tap[1], tap[0], tap[2], g.player])
	if n + 1 < TAPS.size():
		next()
		return false
	g.load_map("inn", g.Maps.MAPS["inn"].get("start", "S"))
	check(g.world.past.is_empty() and g.world.past_ground.is_empty() and g.world.past_back == null, "%s is black outside" % g.map_id)
	print("PASS past" if fails.is_empty() else "FAIL past: " + ", ".join(fails))
	quit(0 if fails.is_empty() else 1)
	return true


func next() -> void:
	n += 1
	t = 0.0
	g.player = TAPS[n][0]
	g.draw_grid = Vector2(g.player)
	g.target = g.player
	g.moving = false
	g.attack_target = null
	g.world.update_sectors(true)
	check(strips() > 0, "%d strips built by %s" % [strips(), g.player])
	g.tap_world(g.grid_to_screen(Vector2(TAPS[n][1])))


func strips() -> int:
	return g.world.built.keys().filter(func(s: Vector2i) -> bool: return s.x < 0 or s.y < 0 or s.x >= 16).size()


func still() -> void:
	var w = g.world
	var rows: Array = g.map_def["rows"]
	check(rows.all(func(r: String) -> bool: return not r.contains("^")), "no rock cube is left in Saltmere's rows")
	var open: Array = []
	for y in g.map_h:
		for x in g.map_w:
			if (x < 2 or x > g.map_w - 3 or y < 1) and not g.is_solid(Vector2i(x, y)):
				open.append(Vector2i(x, y))
	check(open.size() == 3 and open.all(func(o: Vector2i) -> bool: return o.y == 0 and absi(o.x - 131) < 2), "only the pass's road is open at the edge: %s" % str(open.slice(0, 6)))
	var out := func(o: Vector2i) -> bool: return o.x < 0 or o.y < 0 or o.x >= g.map_w or o.y >= g.map_h
	check(not g.props_by_tile.keys().any(out) and not w.sectors.keys().any(func(s: Vector2i) -> bool: return s.x < 0 or s.y < 0)
			and g.astar.region.size == Vector2i(g.map_w, g.map_h), "nothing past the edge is in the props, the sectors or the paths")
	check(g.ground.size() == g.map_w * g.map_h and g.map_w == 256 and g.map_h == 280, "the map is its own size still")
	check(strips() == 0, "none of it is built in the middle of the map")
	check(w.past_ground.size() == 24 * (256 + 48) + 48 * 280, "%d tiles lie past the edge" % w.past_ground.size())
	check(w.past_fade(Vector2(-12, 100)) == 1.0 and w.past_fade(Vector2(128, -24)) == 0.0 and w.past_fade(Vector2(40, 40)) == 1.0, "its light goes over the last 12")
