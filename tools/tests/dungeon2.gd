# Second dungeon test: loads "hollow", checks the monsters and that a path
# leads from the entrance to the boss and to the exit portal.
#   godot --headless --path . --fixed-fps 60 -s tools/tests/dungeon2.gd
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
	g.load_map("saltmere", "S")
	var door := false
	for p: Dictionary in g.portals:
		if p["to"] == "hollow":
			door = true
	g.load_map("hollow", "S")
	var boss = null
	for m: Dictionary in g.monsters:
		if m["boss"]:
			boss = m
	var ok: bool = door and boss != null and g.monsters.size() > 15
	var path_boss := PackedVector2Array()
	var path_exit := PackedVector2Array()
	if boss != null:
		path_boss = g.astar.get_point_path(g.player, boss["pos"])
	for p: Dictionary in g.portals:
		if p.get("needs_clear", false):
			path_exit = g.astar.get_point_path(g.player, p["tile"])
	ok = ok and not path_boss.is_empty() and not path_exit.is_empty()
	print("saltmere portal: %s, monsters: %d, path to boss: %d tiles, to exit: %d tiles" % [door, g.monsters.size(), path_boss.size(), path_exit.size()])
	print("PASS dungeon2" if ok else "FAIL dungeon2")
	quit(0 if ok else 1)
	return false
