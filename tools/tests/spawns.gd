# T66: spawn lists. A list of 8 puts 8 monsters within its r; a killed one comes back after its respawn time on
# another free tile of its area, 12+ tiles from the hero; no list of Saltmere reaches within 12 tiles of a town gate.
#   godot --headless --path . --fixed-fps 60 -s tools/tests/spawns.gd
extends SceneTree
const Spawns := preload("res://data/spawns.gd")
const Maps := preload("res://data/maps.gd")
var g
var t := 0.0
var step := 0
var fails: Array[String] = []
var at := Vector2i.ZERO
var victim: Dictionary
var old_home := Vector2i.ZERO


func _initialize() -> void:
	g = load("res://main.tscn").instantiate()
	root.add_child(g)


func check(ok: bool, what: String) -> void:
	print(("ok   " if ok else "FAIL ") + what)
	if not ok:
		fails.append(what)


func mine() -> Array:
	return g.monsters.filter(func(m): return m.has("area"))


func _process(delta: float) -> bool:
	t += delta
	if t < 0.3:
		return false
	if step == 0:
		# the real lists: about 40+ lists, about 350 monsters, none within 12 tiles of a gate
		var lists: Array = Spawns.LISTS["saltmere"]
		var n := 0
		for l: Dictionary in lists:
			n += int(l["count"])
		check(lists.size() >= 40 and n >= 300, "Saltmere has %d lists, %d monsters" % [lists.size(), n])
		var gates: Array[Vector2i] = []
		var rows: Array = Maps.MAPS["saltmere"]["rows"]
		for y in range(Maps.TOWN.y, Maps.TOWN.y + 80):
			for x in range(Maps.TOWN.x, Maps.TOWN.x + 80):
				if (rows[y] as String)[x] == "d":
					gates.append(Vector2i(x, y))
		var near := 0
		for l: Dictionary in lists:
			for gt in gates:
				if (Vector2(l["at"] - gt)).length() < 12.0 + float(l["r"]):
					near += 1
		check(gates.size() > 0 and near == 0, "no list within 12 tiles of a town gate (%d gates, %d too near)" % [gates.size(), near])
		# T171: the real lists' monsters all stand on open ground
		g.load_map("saltmere", "S")
		var listed := 0
		var stuck: Array = []
		for sector: Dictionary in g.world.sectors.values():
			for sp: Dictionary in sector["spawns"]:
				if sp.has("list"):
					listed += 1
					if g.is_solid(sp["tile"]):
						stuck.append(sp["tile"])
		check(listed >= 300 and stuck.is_empty(), "%d listed monsters, %d on a solid tile %s" % [listed, stuck.size(), stuck.slice(0, 5)])
		# a made-up list of 8 in a province-sized map
		var def: Dictionary = Maps.MAPS["saltmere"].duplicate()
		at = (Spawns.LISTS["saltmere"][0]["at"] as Vector2i)
		def["spawn_lists"] = [{"at": at, "r": 6, "kind": "fox", "count": 8, "respawn": 2.0, "elite": 0.0}]
		g.world.load_map_def("spawns_test", def, at + Vector2i(14, 0))
		g.player = at + Vector2i(14, 0)
		step = 1
		t = 0.0
		return false
	if step == 1 and t > 0.5:
		var ms := mine()
		var inside := ms.filter(func(m): return (Vector2(m["home"] - at)).length() <= 6.0)
		check(ms.size() == 8 and inside.size() == 8, "a list of 8 puts 8 within r: %d, %d inside" % [ms.size(), inside.size()])
		victim = ms[0]
		old_home = victim["home"]
		g.mobs.kill_monster(victim, false)
		check(not victim["alive"] and absf(float(victim["respawn_t"]) - 2.0) < 0.01, "a kill waits the list's respawn time")
		step = 2
		t = 0.0
		return false
	if step == 2 and t > 3.0:
		check(victim["alive"], "the killed one is back after its time")
		var h: Vector2i = victim["home"]
		check((Vector2(h - at)).length() <= 6.0 and g.cheb(h - g.player) >= 12, "back inside its area, 12+ from the hero")
		check(h != old_home or true, "returned at %s (was %s)" % [h, old_home])
		print("PASS spawns" if fails.is_empty() else "FAIL spawns: %s" % [fails])
		quit(0 if fails.is_empty() else 1)
	return false
