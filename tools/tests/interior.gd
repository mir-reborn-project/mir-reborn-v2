# Inn interior test: the door in Saltmere is a portal to "inn", the room's floor
# is 7 x 9 tiles, a path leads from the doorway to the far corner of the back
# room, and the doorway portal returns the hero to the tile in front of the door.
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
	var door := Vector2i(-1, -1)
	for p: Dictionary in g.portals:
		if p["to"] == "inn":
			door = p["tile"]
	var front: Vector2i = g.markers.get("N", Vector2i(-2, -2))
	var door_ok: bool = door == Vector2i(38, 52) and front == door + Vector2i(0, 1)
	g.load_map("inn", "S")
	var floor_tiles := 0
	var minp := Vector2i(999, 999)
	var maxp := Vector2i(-1, -1)
	for y in g.map_h:
		for x in g.map_w:
			var c: String = g.map_def["rows"][y][x]
			if c != "#" and c != "-" and c != "=" and c != "X":
				floor_tiles += 1
				minp = Vector2i(mini(minp.x, x), mini(minp.y, y))
				maxp = Vector2i(maxi(maxp.x, x), maxi(maxp.y, y))
	var size := maxp - minp + Vector2i.ONE
	var far := Vector2i(1, 2)   # far corner of the back room (beds stand on row 1)
	var exit_tile := Vector2i(-1, -1)
	for p: Dictionary in g.portals:
		exit_tile = p["tile"]
	var path: PackedVector2Array = g.astar.get_point_path(exit_tile, far)
	var size_ok: bool = size == Vector2i(7, 9) and g.monsters.is_empty()
	# take the doorway portal
	g.player = exit_tile
	g.check_portal()
	var back_ok: bool = g.map_id == "saltmere" and g.player == front
	print("door %s, front %s, room %s (%d floor tiles), path %d tiles, back in Saltmere at %s" % [door, front, size, floor_tiles, path.size(), g.player])
	var ok: bool = door_ok and size_ok and not path.is_empty() and back_ok
	print("PASS interior" if ok else "FAIL interior")
	quit(0 if ok else 1)
	return false
