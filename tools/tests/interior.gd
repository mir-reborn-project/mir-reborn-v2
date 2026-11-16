# Inn interior test: the "inn" map loads, its floor is 7 x 9 tiles, a path leads from the doorway
# to the far corner of the back room, and the doorway portal returns the hero to Saltmere in front
# of the inn door (and the door portal leads in).
#   godot --headless --path . --fixed-fps 60 -s tools/tests/interior.gd
extends SceneTree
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
	var lit: bool = g.map_lights.size() == 3 and g.npcs.size() == 1
	g.player = exit_tile
	g.check_portal()
	var back: bool = g.map_id == "saltmere" and g.player == outside and outside.x >= 0
	var ok: bool = door and size_ok and not path.is_empty() and not path_door.is_empty() and lit and back
	print("door portal: %s, floor 7x9: %s, path to corner: %d, path to doorway: %d, lights+npc: %s, back outside at %s: %s" % [door, size_ok, path.size(), path_door.size(), lit, outside, back])
	print("PASS interior" if ok else "FAIL interior")
	quit(0 if ok else 1)
	return false
