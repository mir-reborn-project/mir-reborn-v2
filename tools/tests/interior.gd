# Inn interior test: the "inn" map loads, its floor is 7 x 9 tiles, a path leads from the doorway
# to the far corner of the back room, and the doorway portal returns the hero to Saltmere in front
# of the inn door (and the door portal leads in).
#   godot --headless --path . --fixed-fps 60 -s tools/tests/interior.gd
extends SceneTree
const Interiors := preload("res://data/interiors.gd")
var g
var t := 0.0
func _initialize() -> void:
	g = load("res://main.tscn").instantiate()
	root.add_child(g)
func _process(delta: float) -> bool:
	t += delta
	if t < 0.5:
		return false
	var door := false
	for p: Dictionary in g.portals:
		if p["to"] == "inn":
			door = true
	var outside: Vector2i = g.markers.get("K", Vector2i(-1, -1))
	g.load_map("inn", "S")
	# interior: the rows inside the ring of walls (x 1..7, y 1..9) hold no void
	var rows: Array = g.map_def["rows"]
	var size_ok: bool = rows.size() == 11 and (rows[0] as String).length() == 9
	for y in range(1, 10):
		for x in range(1, 8):
			if rows[y][x] == " ":
				size_ok = false
	var corner := Vector2i(1, 1)
	var path: PackedVector2Array = g.astar.get_point_path(g.player, corner)
	var exit_tile := Vector2i(-1, -1)
	for p: Dictionary in g.portals:
		if p["to"] == "saltmere":
			exit_tile = p["tile"]
	var path_door: PackedVector2Array = g.astar.get_point_path(corner, exit_tile) if exit_tile.x >= 0 else PackedVector2Array()
	var lit: bool = g.map_lights.size() == 3 and g.npcs.size() == 8     # Marta, the pianist and six regulars
	g.player = exit_tile
	g.check_portal()
	var back: bool = g.map_id == "saltmere" and g.player == outside and outside.x >= 0
	var ok: bool = door and size_ok and not path.is_empty() and not path_door.is_empty() and lit and back
	print("door portal: %s, floor 7x9: %s, path to corner: %d, path to doorway: %d, lights+npc: %s, back outside at %s: %s" % [door, size_ok, path.size(), path_door.size(), lit, outside, back])
	print("PASS interior" if ok else "FAIL interior")
	var all_ok := ok and template_checks()
	var doors_ok := door_walk_checks()
	print("PASS interior doors" if doors_ok else "FAIL interior doors")
	all_ok = all_ok and doors_ok
	print("PASS interior template" if all_ok else "FAIL interior template")
	quit(0 if all_ok else 1)
	return false


# T27: every Interiors.LIST door: Saltmere portal at its step, the map loads, floor = footprint,
# S reaches the far corner, at least 40% of the floor is free, and the exit returns the hero.
func template_checks() -> bool:
	var all_ok := true
	for id: String in Interiors.LIST:
		var e: Dictionary = Interiors.LIST[id]
		g.load_map("saltmere", "S")
		var portal := false
		for p: Dictionary in g.portals:
			if p["to"] == id and p["tile"] == e["step"]:
				portal = true
		g.load_map(id, "S")
		var w: int = e["x1"] - e["x0"] + 1
		var d: int = e["y1"] - e["y0"] + 1
		var rows: Array = g.map_def["rows"]
		var floor_ok: bool = rows.size() == d + 2 and (rows[0] as String).length() == w + 2
		var free := 0
		for y in range(1, d + 1):
			for x in range(1, w + 1):
				if rows[y][x] == " ":
					floor_ok = false
				if not g.astar.is_point_solid(Vector2i(x, y)):
					free += 1
		var path: PackedVector2Array = g.astar.get_point_path(g.player, Vector2i(1, 1))
		var exit_tile := Vector2i(-1, -1)
		for p: Dictionary in g.portals:
			if p["to"] == "saltmere":
				exit_tile = p["tile"]
		g.player = exit_tile
		g.check_portal()
		var back: bool = g.map_id == "saltmere" and g.player == Interiors.exit_tile(id)
		var enough: bool = free * 100 >= w * d * 40
		var good: bool = portal and floor_ok and not path.is_empty() and enough and back
		print("%s: portal %s, floor %dx%d %s, path %d, free %d/%d, exit %s" % [id, portal, w, d, floor_ok, path.size(), free, w * d, back])
		all_ok = all_ok and good
	return all_ok


# T30: every door step is reachable on foot from Saltmere's start tile in at most 40 tiles.
func door_walk_checks() -> bool:
	var all_ok := true
	g.load_map("saltmere", "S")
	var start: Vector2i = g.markers["S"]
	for id: String in Interiors.LIST:
		var step: Vector2i = Interiors.LIST[id]["step"]
		var n: int = g.path_to(start, step).size()
		print("walk S -> %s step: %d tiles" % [id, n])
		all_ok = all_ok and n > 0 and n <= 40
	return all_ok
