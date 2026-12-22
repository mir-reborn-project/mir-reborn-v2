extends SceneTree
var g
var n := 0
func _initialize() -> void:
	g = load("res://main.tscn").instantiate()
	root.add_child(g)
func _process(_d: float) -> bool:
	n += 1
	if n < 4: return false
	g.load_map("saltmere", "S")
	var out: Array = []
	for y in g.map_h:
		var s := ""
		for x in g.map_w: s += "#" if g.astar.is_point_solid(Vector2i(x, y)) else "."
		out.append(s)
	var f := FileAccess.open(OS.get_environment("SHOT_DIR") + "/solid.json", FileAccess.WRITE)
	f.store_string(JSON.stringify({"solid": out, "start": [g.player.x, g.player.y], "diag": g.astar.diagonal_mode}))
	f.close()
	return true
