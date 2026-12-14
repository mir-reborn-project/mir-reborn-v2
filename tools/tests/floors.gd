# T70 floors test: stairs down and back, floors that remember, nothing near a `<`, the gauntlet at `>`, kiting (leash 18),
# a pack in a 3-wide run leaves a way to `>`, a killed boss stays dead across a save and load until its time is up.
#   godot --headless --path . --fixed-fps 60 -s tools/tests/floors.gd
extends SceneTree
var g
var t := 0.0
var done := false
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
	if t < 0.3 or done:
		return false
	done = true
	run()
	if fails.is_empty():
		print("PASS floors")
		quit(0)
	else:
		print("FAIL floors: ", ", ".join(fails))
		quit(1)
	return false
func stair(down: bool) -> Dictionary:
	for p: Dictionary in g.portals:
		if p.get("stair", false) and p.get("down", true) == down:
			return p
	return {}
func alive_near(tile: Vector2i, r: int) -> int:
	var n := 0
	for m: Dictionary in g.monsters:
		if m["alive"] and g.cheb(m["home"] - tile) <= r:
			n += 1
	return n
func run() -> void:
	g.inv.hero_class = "sellsword"
	g.load_map("gym_floor1", "S")
	var f1_total: int = g.monsters.size()
	# the stair goes down and back
	var d := stair(true)
	check(not d.is_empty(), "floor 1 has a stair down")
	g.player = d["tile"]
	g.target = g.player
	g.check_portal()
	check(g.map_id == "gym_floor2", "the stair leads to floor 2 (%s)" % g.map_id)
	check(g.cheb(g.player - stair(false)["tile"]) == 1, "you land beside the stair up")
	# nothing within 6 of `<`
	var up: Vector2i = stair(false)["tile"]
	var near := 0
	for m: Dictionary in g.monsters:
		if g.cheb(m["home"] - up) < 6:
			near += 1
	check(near == 0 and g.monsters.size() > 0, "no spawn within 6 of the stair up (%d near, %d in all)" % [near, g.monsters.size()])
	# the guardian stands in front of `>`
	var down: Vector2i = stair(true)["tile"]
	var guard = null
	for m: Dictionary in g.monsters:
		if m["type"] == "ashen" and g.cheb(m["home"] - down) == 1 and m["elite"]:
			guard = m
	check(guard != null, "an elite guardian of the toughest kind stands beside the stair down")
	check(alive_near(down, 10) >= 7, "the densest pack is round the stair down (%d within 10)" % alive_near(down, 10))
	# kiting: a pack drawn 14 tiles from home still chases; past 18 it gives up
	var k: Dictionary = g.spawn_monster("ashen", Vector2i(18, 3), false, false, false, 0.0)
	k["dev"] = true
	g.hero_hp = g.max_hp()
	g.player = Vector2i(18 + 15, 3)
	k["pos"] = Vector2i(18 + 14, 3)
	k["engaged"] = true
	g.update_monsters(0.01)
	check(k["engaged"], "a pack 14 tiles from home still chases (leash %d)" % int(g.map_def["leash"]))
	k["tell_t"] = 0.0     # (the first call began a bite's wind-up)
	k["biting"] = false
	k["pos"] = Vector2i(18 + 19, 3)
	g.update_monsters(0.01)
	check(not k["engaged"], "it gives up past 18")
	k["remove"] = true
	g.monsters.erase(k)
	(k["spr"] as Node).queue_free()
	# a way through the 3-wide run: BFS over free tiles from the stair up to the stair down
	var seen := {up: true}
	var q: Array[Vector2i] = [up]
	var reached := false
	while not q.is_empty() and not reached:
		var c: Vector2i = q.pop_front()
		for dy in range(-1, 2):
			for dx in range(-1, 2):
				var n := c + Vector2i(dx, dy)
				if seen.has(n) or n == down and false:
					continue
				if n == down:
					reached = true
				elif g.tile_free(n) or n == g.player:
					seen[n] = true
					q.append(n)
	check(reached, "a way round the pack reaches the stair down")
	# floors remember: kill one, go down and back at once
	var victim = null
	for m: Dictionary in g.monsters:
		if m["alive"] and not m.get("dev", false) and m != guard:
			victim = m
	var vtile: Vector2i = victim["spawn_tile"]
	g.kill_monster(victim, false)
	g.player = down
	g.target = down
	g.check_portal()
	check(g.map_id == "gym_chamber", "floor 2's stair down leads to the chamber")
	g.player = stair(false)["tile"]
	g.target = g.player
	g.check_portal()
	check(g.map_id == "gym_floor2", "and the stair up leads back")
	var again = null
	for m: Dictionary in g.monsters:
		if m.get("spawn_tile", Vector2i(-1, -1)) == vtile:
			again = m
	check(again != null and not again["alive"], "a quick return finds the kill still dead")
	# after FLOOR_MEMORY the floor is fresh
	g.player = stair(false)["tile"]
	g.target = g.player
	g.check_portal()
	check(g.map_id == "gym_floor1", "up to floor 1")
	check(g.monsters.size() == f1_total, "floor 1 has all %d monsters" % f1_total)
	g.floor_skew += g.FLOOR_MEMORY + 10.0
	g.player = stair(true)["tile"]
	g.target = g.player
	g.check_portal()
	again = null
	for m: Dictionary in g.monsters:
		if m.get("spawn_tile", Vector2i(-1, -1)) == vtile:
			again = m
	check(again != null and again["alive"], "later the floor is fresh and the monster is back")
	# the chamber's boss: a kill is saved and holds across a save and load until its time is up
	g.load_map("gym_chamber", "u")
	var boss = null
	for m: Dictionary in g.monsters:
		if m["boss"]:
			boss = m
	check(boss != null and not g.cleared, "the chamber holds its boss")
	g.kill_monster(boss, false)
	check(g.cleared and g.inv.boss_kills.has("gym_chamber"), "the kill is noted and the exit opens")
	g.inv.save()
	var inv2 = g.Inventory.new()
	inv2.load_save()
	check(inv2.boss_kills.has("gym_chamber"), "the kill time is in the save")
	g.load_map("gym_chamber", "u")
	var found := false
	for m: Dictionary in g.monsters:
		found = found or m["boss"]
	check(not found and g.cleared, "the chamber stays empty and its exit open")
	g.floor_skew += 1800.0 + 10.0
	g.load_map("gym_chamber", "u")
	found = false
	for m: Dictionary in g.monsters:
		found = found or m["boss"]
	check(found and not g.cleared, "after 1800 s the boss is back")
	g.inv.boss_kills.erase("gym_chamber")
	generated_floors()

# T71: every generated floor loads and `<` walks to `>` (god mode: the pathfinder over free tiles), nothing within 6 of `<`.
# T133: floors are 150x150 (a stair's far end), no run under 2 wide, each stair leads to the floor that leads back.
func generated_floors() -> void:
	g.god_mode = true
	for id: String in g.world.Dungeons.FLOORS:
		g.load_map(id, "S")
		var up: Vector2i = g.markers["<"]
		var down: Vector2i = g.markers[">"]
		var rows: Array = g.map_def["rows"]
		check(rows.size() == 150 and String(rows[0]).length() == 150, "%s: 150x150 (%d rows)" % [id, rows.size()])
		var path: Array[Vector2i] = g.path_to(g.player, down)
		check(not path.is_empty() and g.cheb(path[path.size() - 1] - down) <= 1, "%s: a way from the start to the stair down (%d steps)" % [id, path.size()])
		var near := 0
		for m: Dictionary in g.monsters:
			if g.cheb(m["home"] - up) < 6:
				near += 1
		check(near == 0 and g.monsters.size() > 0, "%s: no spawn within 6 of the stair up (%d monsters)" % [id, g.monsters.size()])
		# no run under 2 wide: every open tile lies in a 2x2 block of open tiles
		var thin := 0
		for y in range(1, rows.size() - 1):
			for x in range(1, String(rows[y]).length() - 1):
				if rows[y][x] == "#":
					continue
				var ok := false
				for o in [Vector2i(0, 0), Vector2i(-1, 0), Vector2i(0, -1), Vector2i(-1, -1)]:
					if rows[y + o.y][x + o.x] != "#" and rows[y + o.y][x + o.x + 1] != "#" and rows[y + o.y + 1][x + o.x] != "#" and rows[y + o.y + 1][x + o.x + 1] != "#":
						ok = true
				if not ok:
					thin += 1
		check(thin == 0, "%s: no run under 2 wide (%d thin tiles)" % [id, thin])
		var to_down: String = g.map_def["portals"][">"]["to"]
		var back: String = g.world.Dungeons.FLOORS[to_down]["portals"]["<"]["to"] if g.world.Dungeons.FLOORS.has(to_down) else g.world.Maps.MAPS[to_down]["portals"]["<"]["to"]
		check(back == id, "%s: the stair down leads to %s, whose stair up leads back (%s)" % [id, to_down, back])
