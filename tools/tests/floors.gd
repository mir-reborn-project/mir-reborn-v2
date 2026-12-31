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
# T201: a floor's walls are drawn from one picture (tools/pack_dwalls.py): it holds what the pieces' own pictures do.
func walls_in_step() -> void:
	var n := 0
	for theme: String in ["warrens", "hollow"]:
		var sheet := Image.load_from_file("res://tiles/%s/dwalls.png" % theme)
		for f: String in DirAccess.get_files_at("res://tiles/%s" % theme):
			if not f.begins_with("rock_dwall_") or not f.ends_with(".png"):
				continue
			var own := Image.load_from_file("res://tiles/%s/%s" % [theme, f])
			own.convert(Image.FORMAT_RGBA8)
			var c: Array = DWalls.CELLS.get(f.get_basename(), [0, 0, 0, 0])
			n += 1
			if Vector2i(c[2], c[3]) != own.get_size() or sheet.get_region(Rect2i(c[0], c[1], c[2], c[3])).get_data() != own.get_data():
				check(false, "tiles/%s/dwalls.png holds %s as it is now (run tools/pack_dwalls.py)" % [theme, f])
	check(n == DWalls.CELLS.size() and n > 0, "the dungeons' two wall sheets hold their %d pieces (%d)" % [n, DWalls.CELLS.size()])


func run() -> void:
	walls_in_step()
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
	g.mobs.update_monsters(0.01)
	check(k["engaged"], "a pack 14 tiles from home still chases (leash %d)" % int(g.map_def["leash"]))
	k["tell_t"] = 0.0     # (the first call began a bite's wind-up)
	k["biting"] = false
	k["pos"] = Vector2i(18 + 19, 3)
	g.mobs.update_monsters(0.01)
	check(not k["engaged"], "it gives up past 18")
	# it walks home, healed once: the hero beside it and his blows don't turn it back (each frame they did, it healed
	# to full again and could not be killed), until it is within half its leash of home
	g.player = k["pos"] + Vector2i(-1, 0)
	g.mobs.hurt_monster(k, 5, false)
	g.mobs.update_monsters(0.01)
	check(not k["engaged"] and k["tell_t"] <= 0.0 and int(k["hp"]) == int(k["maxhp"]) - 5,
		"homing, it stays hurt and won't bite the hero beside it (engaged %s, hp %d of %d)" % [k["engaged"], k["hp"], k["maxhp"]])
	var leash := int(g.map_def["leash"])
	for i in 200:
		g.player = Vector2i(38, 1)   # out of its way
		g.mobs.update_monsters(0.1)
		if not k.get("homing", false):
			break
	check(not k.get("homing", false) and g.cheb(k["pos"] - k["home"]) <= leash / 2,
		"it walks home until within %d of it (%s, home %s)" % [leash / 2, k["pos"], k["home"]])
	g.player = k["pos"] + Vector2i(1, 0)
	g.mobs.update_monsters(0.01)
	check(k["engaged"], "then it turns on the hero again")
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
	g.mobs.kill_monster(victim, false)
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
	g.mobs.floor_skew += g.mobs.FLOOR_MEMORY + 10.0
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
	g.mobs.kill_monster(boss, false)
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
	g.mobs.floor_skew += 1800.0 + 10.0
	g.load_map("gym_chamber", "u")
	found = false
	for m: Dictionary in g.monsters:
		found = found or m["boss"]
	check(found and not g.cleared, "after 1800 s the boss is back")
	g.inv.boss_kills.erase("gym_chamber")
	generated_floors()
	landmarks_placed()
	floor_kinds()
	sloped_floors()
	letters()
	doors()
	loot_spots()
	put_aside()
	den_leash()
	refill()

# T71: every generated floor loads and `<` walks to `>` (god mode: the pathfinder over free tiles), nothing within 6 of `<`.
func generated_floors() -> void:
	g.god_mode = true
	for cid: String in ["warrens_den", "hollow_chamber"]:      # T135: the boss chambers' walls are pieces too
		g.load_map(cid, "S")
		walls_laid(cid, g.world.Maps.MAPS[cid]["rows"], false)
	for id: String in g.world.Dungeons.FLOORS:
		g.load_map(id, "S")
		var up: Vector2i = g.markers["<"]      # (a first floor's `<` is Saltmere's door, not a stair)
		var down: Vector2i = stair(true)["tile"]
		var path: Array[Vector2i] = g.path_to(g.player, down)
		check(not path.is_empty() and g.cheb(path[path.size() - 1] - down) <= 1, "%s: a way from the start to the stair down (%d steps)" % [id, path.size()])
		var near := 0
		for m: Dictionary in g.monsters:
			if g.cheb(m["home"] - up) < 6:
				near += 1
		check(near == 0 and g.monsters.size() > 0, "%s: no spawn within 6 of the stair up (%d monsters)" % [id, g.monsters.size()])
		# T133: 150x150, and no run under 2 wide: every open tile lies in a 2x2 block of open tiles
		var rows: Array = g.world.Dungeons.FLOORS[id]["rows"]
		var narrow := 0
		for y in rows.size():
			var row: String = rows[y]
			for x in row.length():
				if row[x] == "#" or row[x] == " ":
					continue
				var inb := false
				for by in [y - 1, y]:
					for bx in [x - 1, x]:
						var all_open := true
						for j in 2:
							for i in 2:
								var yy: int = by + j
								var xx: int = bx + i
								if yy < 0 or yy >= rows.size() or xx < 0 or xx >= (rows[yy] as String).length() or rows[yy][xx] == "#" or rows[yy][xx] == " ":
									all_open = false
						inb = inb or all_open
				if not inb:
					narrow += 1
		check(rows.size() == 150 and (rows[0] as String).length() == 150 and narrow == 0, "%s: 150x150 (%dx%d), %d tiles in a run under 2 wide" % [id, (rows[0] as String).length(), rows.size(), narrow])
		surveyor_rules(id, rows)
		walls_laid(id, rows, id == "warrens")
		set_pieces_placed(id, rows)
		if id in ["warrens", "hollow"]:      # T191: a first floor's way out is a stair with the day at its head, its portal at the foot, seen from where he arrives
			var way: Dictionary = g.portals.filter(func(p: Dictionary) -> bool: return p.get("day", false)).front() if g.portals.any(func(p: Dictionary) -> bool: return p.get("day", false)) else {}
			var foot: Vector2i = way.get("tile", Vector2i(-99, -99))
			var built := false
			for r: Dictionary in g.buildings:
				built = built or (String(r.get("rock", "")).ends_with("stair_day") and (r["rect"] as Rect2i).grow(1).has_point(foot))
			check(built and foot == up and g.cheb(g.markers["S"] - foot) <= 12 and g.map_def.has("way_light"), "%s: the way out is a lit stair by the start (%s, start %s)" % [id, foot, g.markers["S"]])
		# (its neighbours are the other floors: the stair's target is only named here)
		var off := true
		for p: Dictionary in g.portals:
			off = off and String(p["to"]) != id
		check(off, "%s: its stairs lead off the floor" % id)

# T143: each Warrens floor's set pieces placed (tools/gen_dungeon.py SET_PIECES: roots, shored runs and a fallen cap,
# chasms on bridges), every tile under a set piece's solid cells ("_") solid, each bridge's deck walkable over its chasm
# and the way across it short (the way from the start to `>`, checked above, runs over one where it crosses it).
const SET_KINDS := {"warrens": ["roots_"], "warrens_2": ["timber_", "beam_"], "warrens_3": ["bridge_"],
	"hollow": ["lintel_", "slabs_"], "hollow_2": ["niche_"], "hollow_3": [], "hollow_4": ["column", "colfall_", "pews_"]}   # T144: the Hollow Deep's


func set_pieces_placed(id: String, rows: Array) -> void:
	if not SET_KINDS.has(id):
		return
	var rocks: Dictionary = g.map_def.get("rocks", {})
	for kind: String in SET_KINDS[id]:
		var n := 0
		for k: Vector2i in rocks:
			n += (rocks[k] as String).count(kind)
		check(n > 0, "%s: %d set pieces %s* placed" % [id, n, kind])
	var bad := 0
	var under := 0
	for y in rows.size():
		for x in (rows[y] as String).length():
			if rows[y][x] == "_":
				under += 1
				if not g.astar.is_point_solid(Vector2i(x, y)):
					bad += 1
	check(bad == 0, "%s: %d tiles under set pieces' solid cells, %d of them walkable" % [id, under, bad])
	if id == "hollow_3":      # T144: the Drowned Crypts' coffins (structure K, 2x1 or 1x2), solid
		var ks := 0
		var open := 0
		for y in rows.size():
			for x in (rows[y] as String).length():
				if rows[y][x] == "K":
					ks += 1
					open += 0 if g.astar.is_point_solid(Vector2i(x, y)) else 1
		check(ks >= 8 and ks % 2 == 0 and open == 0, "%s: %d coffin tiles, %d of them walkable" % [id, ks, open])
	for k: Vector2i in rocks:
		if not (rocks[k] as String).contains("bridge_"):
			continue
		var shut := 0
		for i in range(1, 4):
			for j in 2:
				shut += 1 if g.astar.is_point_solid(k + Vector2i(i, j)) else 0
		var way: Array[Vector2i] = g.path_to(k, k + Vector2i(4, 0))
		check(shut == 0 and not way.is_empty() and way.size() <= 8, "%s: the bridge at %s walkable over its chasm (%d deck tiles shut, %d steps across)" % [id, k, shut, way.size()])


# T135: every wall face the camera sees (rock with open floor at +x or +y) lies under a wall piece, no walkable tile lies
# under one (tools/gen_dungeon.py lay_walls, `"rock_trim"`), no code-drawn block is built, and (see) a hero standing
# behind a wall piece gets the see-through window.
func walls_laid(id: String, rows: Array, see: bool) -> void:
	var under := {}
	var planks := {}
	var n := 0
	for s: Vector2i in g.world.sectors:
		for r: Dictionary in g.world.sectors[s].get("rocks", []):
			n += 1
			for t: Vector2i in r["tiles"]:
				under[t] = true
				if (r["id"] as String).contains("bridge_"):    # T143: a bridge's planks are walked
					planks[t] = true
	var rock := func(x: int, y: int) -> bool:
		return x < 0 or y < 0 or y >= rows.size() or x >= (rows[y] as String).length() or (rows[y] as String)[x] in ["#", " "]
	var bare := 0
	for y in rows.size():
		for x in (rows[y] as String).length():
			if rock.call(x, y) and (not rock.call(x, y + 1) or not rock.call(x + 1, y)) and not under.has(Vector2i(x, y)):
				bare += 1
	var on_floor := 0
	for t: Vector2i in under:     # (T144: a set piece's own floor "_" is its tile too, as world.gd place_rocks keeps it; solid)
		var own := t.y < rows.size() and t.x < (rows[t.y] as String).length() and (rows[t.y] as String)[t.x] == "_"
		if (not (rock.call(t.x, t.y) or own) or not g.astar.is_point_solid(t)) and not planks.has(t):
			on_floor += 1
	var blocks: int = g.actors.get_children().filter(func(c: Node) -> bool: return "top_cell" in c and not c.is_queued_for_deletion()).size()
	check(n > 8 and bare == 0 and on_floor == 0 and blocks == 0, "%s: %d wall pieces, %d faces bare, %d walkable tiles under a piece, %d code-drawn blocks" % [id, n, bare, on_floor, blocks])
	# T107d: every "=" tile (gen_dungeon.py BONE_HEAP, the floor under a bones piece's heap) is solid and lies within 2 tiles
	# of a bones piece (the heap spills 2 tiles from its face)
	var bone_tiles := []
	for s: Vector2i in g.world.sectors:
		for r: Dictionary in g.world.sectors[s].get("rocks", []):
			if "bones_" in str(r["id"]):
				bone_tiles.append_array(r["tiles"])
	var heap := 0
	var loose := 0
	for y in rows.size():
		for x in (rows[y] as String).length():
			if (rows[y] as String)[x] != "=":
				continue
			heap += 1
			var near := bone_tiles.any(func(t: Vector2i) -> bool: return maxi(absi(t.x - x), absi(t.y - y)) <= 2)
			if not g.astar.is_point_solid(Vector2i(x, y)) or not near:
				loose += 1
	check(loose == 0, "%s: %d heap tiles, %d walkable or with no bones piece beside them" % [id, heap, loose])
	if not see:
		return
	var keep: Vector2i = g.player
	var found := ""
	for b: Dictionary in g.buildings:
		if not b.has("rock") or found != "":
			continue
		var r: Rect2i = b["rect"]
		var behind := r.position
		for k in 6:
			if g.astar.is_in_boundsv(behind) and not g.astar.is_point_solid(behind):   # (T154: bounds first)
				break
			behind -= Vector2i.ONE
		if not g.astar.is_in_boundsv(behind) or g.astar.is_point_solid(behind):
			continue
		g.player = behind
		g.draw_grid = Vector2(behind)
		g.painter.update_prop_fade()
		var faded: int = (b["slices"] as Array).filter(func(spr: Sprite2D) -> bool: return spr in g.faded).size()
		if faded > 0:
			found = "%s behind %s (%d slices)" % [behind, b["rock"], faded]
	g.player = keep
	g.draw_grid = Vector2(keep)
	g.painter.update_prop_fade()
	check(found != "", "%s: a hero behind a wall piece gets the see-through window: %s" % [id, found])

# The Surveyor on T133's draft (tools/gen_dungeon.py MIN_WALL, ISLAND_MIN, PACK): no rock thinner than 3 (every rock tile
# lies in a 3x3 block of rock, off the map counting as rock), no island of rock under 40 tiles standing alone in the floor,
# and no crowd (at most 5 monsters within 4 tiles of any monster).
func surveyor_rules(id: String, rows: Array) -> void:
	var h := rows.size()
	var w := (rows[0] as String).length()
	var rock := func(x: int, y: int) -> bool:
		return x < 0 or y < 0 or x >= w or y >= h or (rows[y] as String)[x] == "#"
	var thin := 0
	for y in h:
		for x in w:
			if (rows[y] as String)[x] != "#":
				continue
			var held := false
			for by in range(y - 2, y + 1):
				for bx in range(x - 2, x + 1):
					var all_rock := true
					for j in 3:
						for i in 3:
							all_rock = all_rock and rock.call(bx + i, by + j)
					held = held or all_rock
			if not held:
				thin += 1
	var seen := {}
	var islands := 0
	for y in h:
		for x in w:
			if seen.has(Vector2i(x, y)) or (rows[y] as String)[x] != "#":
				continue
			var part := 0
			var edge := false
			var todo: Array[Vector2i] = [Vector2i(x, y)]
			seen[Vector2i(x, y)] = true
			while not todo.is_empty():
				var c: Vector2i = todo.pop_back()
				part += 1
				edge = edge or c.x == 0 or c.y == 0 or c.x == w - 1 or c.y == h - 1
				for dy in range(-1, 2):
					for dx in range(-1, 2):
						var n := c + Vector2i(dx, dy)
						if n.x >= 0 and n.y >= 0 and n.x < w and n.y < h and not seen.has(n) and (rows[n.y] as String)[n.x] == "#":
							seen[n] = true
							todo.append(n)
			if not edge and part < 40:
				islands += 1
	var kinds: Dictionary = g.world.Dungeons.FLOORS[id]["spawns"]
	var crowd := 0
	for y in h:
		for x in w:
			if not kinds.has((rows[y] as String)[x]):
				continue
			var n := 0
			for j in range(maxi(y - 4, 0), mini(y + 5, h)):
				for i in range(maxi(x - 4, 0), mini(x + 5, w)):
					if kinds.has((rows[j] as String)[i]):
						n += 1
			crowd = maxi(crowd, n)
	check(thin == 0 and islands == 0 and crowd <= 5, "%s: no rock thinner than 3 (%d tiles), no island under 40 tiles (%d), no crowd (at most %d within 4 of a monster)" % [id, thin, islands, crowd])


# T138: each floor's kinds (the first floors keep theirs; the dungeons' own below them), every kind on a floor with a
# packed set (Idle, Run, Attack, Death in 8 directions), and the last floor of each dungeon led by its toughest kind.
const KINDS := {
	"warrens": ["ashen", "cub"], "warrens_2": ["ashen", "gnawer"], "warrens_3": ["cinder_gnawer", "gnawer"],
	"hollow": ["gloom", "pup"], "hollow_2": ["chitter", "barrow"], "hollow_3": ["crawler", "grubber"],
	"hollow_4": ["grubber", "crawler"],
}


func floor_kinds() -> void:
	var MT = load("res://data/monster_types.gd")
	var SP = load("res://data/sprites.gd")
	for id: String in KINDS:
		var have: Array = g.world.Dungeons.FLOORS[id]["spawns"].values()
		have.sort()
		var want: Array = (KINDS[id] as Array).duplicate()
		want.sort()
		check(have == want, "%s: its kinds %s" % [id, have])
		for k: String in have:
			for key in ["set", "elite_set"]:     # T138: the rare render an elite of the kind draws
				if key == "elite_set" and not MT.TYPES[k].has(key):
					continue
				var set_id: String = MT.TYPES[k].get(key, "fox")
				var miss := 0
				for a in ["Idle", "Run", "Attack", "Death"]:
					for d in 8:
						if not SP.SPRITES.get(set_id, {}).has("%s_%03d" % [a, d * 45]):
							miss += 1
				check(miss == 0, "%s: %s's %s %s packed (%d sheets missing)" % [id, k, key, set_id, miss])
	for last: String in ["warrens_3", "hollow_4"]:
		var dungeon: String = last.split("_")[0]
		var toughest := ""
		for id: String in KINDS:
			if id.begins_with(dungeon):
				for k: String in KINDS[id]:
					if toughest == "" or int(MT.TYPES[k]["hp"]) > int(MT.TYPES[toughest]["hp"]):
						toughest = k
		var lead: String = g.world.Dungeons.FLOORS[last]["gauntlet"]["kinds"][0]
		check(lead == toughest and KINDS[last][0] == toughest, "%s is led by the %s's toughest kind, %s" % [last, dungeon, toughest])


# T137: every landmark (gen_dungeon.py LANDMARKS) placed and reached from the start, two or more on every floor (T145); walking
# in shows its name; its elite an elite; standing beside its chest opens it (loot on the floor) once and shows its lid up.
func landmarks_placed() -> void:
	var per := {"warrens": 0, "hollow": 0}
	for id: String in g.world.Dungeons.FLOORS:
		var marks: Array = g.world.Dungeons.FLOORS[id].get("landmarks", [])
		if marks.is_empty():
			continue
		g.load_map(id, "S")
		var rows: Array = g.map_def["rows"]
		var start: Vector2i = g.player
		for mk: Dictionary in marks:
			per["hollow" if id.begins_with("hollow") else "warrens"] += 1
			var r: Rect2i = mk["rect"]
			var inside := Vector2i(-1, -1)
			for y in range(r.position.y, r.end.y):
				for x in range(r.position.x, r.end.x):
					if rows[y][x] == "." and (inside.x < 0 or g.cheb(Vector2i(x, y) - r.get_center()) < g.cheb(inside - r.get_center())):
						inside = Vector2i(x, y)
			var path: Array[Vector2i] = g.path_to(start, inside)
			check(inside.x >= 0 and not path.is_empty() and g.cheb(path[path.size() - 1] - inside) <= 1, "%s: %s reached from the start (%d steps)" % [id, mk["id"], path.size()])
			g.player = inside; g.draw_grid = Vector2(inside); g.target = inside
			g.world.update_sectors(true)
			g.banner.text = ""     # T170: banners queue; this one is read at once
			g.landmarks.tick()
			check(String(g.banner.text).begins_with(mk["name"]), "%s: walking in shows %s" % [id, mk["name"]])
			for t: Vector2i in g.map_def.get("elite_tiles", []):
				if r.has_point(t):
					var elite := false
					for m: Dictionary in g.monsters:
						elite = elite or (m["spawn_tile"] == t and m["elite"])
					check(elite, "%s: %s's elite at %s" % [id, mk["id"], t])
			for c: Vector2i in mk["chests"]:
				check(rows[c.y][c.x] == "C", "%s: %s's chest at %s" % [id, mk["id"], c])
				var side := Vector2i(-1, -1)
				for d: Vector2i in [Vector2i(0, 1), Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, -1), Vector2i(1, 1), Vector2i(-1, 1)]:
					if side.x < 0 and rows[c.y + d.y][c.x + d.x] == ".":
						side = c + d
				g.player = side
				var before: int = g.ground_items.size()
				g.landmarks.tick()
				var got: int = g.ground_items.size() - before
				g.landmarks.tick()
				check(got >= 2 and g.ground_items.size() - before == got, "%s: %s's chest opens once (%d drops)" % [id, mk["id"], got])
				var spr: Sprite2D = g.props_by_tile.get(c)      # T145: and shows its lid up
				check(spr != null and String(g.theme["stem"].get(spr.texture, "")).begins_with("prop_coffer_open"), "%s: %s's chest shows open" % [id, mk["id"]])
	check(per["warrens"] >= 2 and per["hollow"] >= 2, "landmarks: two or more in each dungeon (%s)" % per)
	for id: String in g.world.Dungeons.FLOORS:     # T145 (owner, Gate 16): at least two landmark rooms on every floor
		var n: int = (g.world.Dungeons.FLOORS[id].get("landmarks", []) as Array).size()
		check(n >= 2, "%s: two or more landmark rooms (%d)" % [id, n])


# T147: a floor that falls to its way down (a test): every map with "heights" (tools/gen_dungeon.py floor_heights: the Deep
# Runs falling 5 m from `<` to `>`, gym_slope's ramp 2 m) loads with them, falls 4-6 m from `<` to `>` (gym_slope: its
# east room above its west one), has no rise toward +x or +y past CAP_M a tile beside the floor (it would fold over the
# ground behind it), each wall piece stands at the height of the floor in front of it, and a tap finds every floor tile.
const DWalls := preload("res://data/dwalls.gd")
const Elev := preload("res://elevation.gd")
func sloped_floors() -> void:
	var maps := {"gym_slope": g.world.Gyms.GYMS["gym_slope"]}
	for id: String in g.world.Dungeons.FLOORS:      # T154: heights wait for v0.2; no generated floor has them
		check(not g.world.Dungeons.FLOORS[id].has("heights"), "%s: flat (no heights)" % id)
	for id: String in maps:
		g.load_map(id, "S")
		check(g.elev != null, "%s: loads with its heights" % id)
		if g.elev == null:
			continue
		var rows: Array = maps[id]["rows"]
		var fall: float
		if id == "gym_slope":
			fall = g.elev.at(38, 9) - g.elev.at(8, 9)
			check(fall > 1.5, "%s: the east room stands above the west one (%.2f m)" % [id, fall])
		else:
			var down: Vector2i = stair(true)["tile"]
			fall = g.elev.at(g.markers["<"].x, g.markers["<"].y) - g.elev.at(down.x, down.y)
			check(fall >= 4.0 and fall <= 6.0, "%s: falls 4-6 m from < to > (%.2f m)" % [id, fall])
		var folds := 0
		var bad := 0
		for y in rows.size():
			for x in (rows[y] as String).length():
				var open: bool = not (rows[y][x] in ["#", " "])
				for n: Vector2i in [Vector2i(x + 1, y), Vector2i(x, y + 1)]:
					if n.x < g.map_w and n.y < g.map_h and (open or not (rows[n.y][n.x] in ["#", " "])):
						if g.elev.at(n.x, n.y) - g.elev.at(x, y) > Elev.CAP_M + 0.01:
							folds += 1
				if open and x % 2 == 0 and y % 2 == 0 and g.screen_to_grid(g.grid_to_screen(Vector2(x, y))) != Vector2i(x, y):
					bad += 1
		check(folds == 0, "%s: no rise past CAP_M beside the floor (%d)" % [id, folds])
		check(bad == 0, "%s: a tap finds the floor tile under it (%d missed)" % [id, bad])
		var lifted := 0
		var pieces := 0
		for s: Vector2i in g.world.sectors:
			for r: Dictionary in g.world.sectors[s].get("rocks", []):
				pieces += 1
				lifted += int(r.has("lift"))
		check(pieces > 0 and lifted == pieces, "%s: every wall piece stands at its floor's height (%d of %d)" % [id, lifted, pieces])

# T169 (1.11): every character of every dungeon map's rows is one its map explains, so nothing drawn there is passed over.
func letters() -> void:
	var ids: Array = g.world.Dungeons.FLOORS.keys() + ["warrens_den", "hollow_chamber"]
	for id: String in ids:
		var def: Dictionary = g.Maps.MAPS.get(id, g.world.Dungeons.FLOORS.get(id, {}))
		var known := {" ": true, ".": true, "S": true, "u": true, "v": true, "*": true}
		for key: String in ["ground", "blocks", "props", "structures", "clutter", "spawns", "portals", "npcs"]:
			for ch: String in def.get(key, {}):
				known[ch] = true
		var odd := {}
		for y in (def["rows"] as Array).size():
			for x in String(def["rows"][y]).length():
				var ch := String(def["rows"][y])[x]
				if not known.has(ch):
					odd[ch] = odd.get(ch, []) + ["%d:%d" % [x, y]]
		check(odd.is_empty(), "%s: no letter nothing explains (%s)" % [id, odd])

func put(t: Vector2i) -> void:
	g.player = t
	g.draw_grid = Vector2(t)
	g.moving = false
	g.target = t

# The hero's own choices, step by step, without the clock.
func walk(n := 30) -> void:
	var id: String = g.map_id
	for i in n:
		g.decide_hero_action()
		if g.map_id != id:
			return
		if g.step_tw != null and g.step_tw.is_valid():
			g.step_tw.kill()
		g.moving = false
		g.draw_grid = Vector2(g.player)

func beside(t: Vector2i, r := 1) -> Vector2i:
	for dy in range(-r, r + 1):
		for dx in range(-r, r + 1):
			var n := t + Vector2i(dx, dy)
			if g.cheb(n - t) == r and g.tile_free(n) and not g.astar.get_id_path(n, t).is_empty():
				return n
	return Vector2i(-1, -1)

# T170 (1.6): a floor remembers the dead its sectors put aside, not only the ones still near the hero.
func put_aside() -> void:
	g.mobs.floor_memory.clear()
	g.load_map("warrens_2", "S")
	var killed: Array[Vector2i] = []
	var s0: Vector2i = g.player
	for m: Dictionary in g.monsters:
		if killed.size() < 4 and m["alive"] and g.cheb(m["home"] - s0) <= 30:
			killed.append(m["spawn_tile"])
			g.mobs.kill_monster(m, false)
	put(stair(true)["tile"])
	g.world.update_sectors(true)
	var far: bool = g.monsters.filter(func(m: Dictionary): return killed.has(m.get("spawn_tile"))).is_empty()
	check(killed.size() == 4 and far, "4 kills by the start, put aside from the stair down (%s)" % far)
	g.load_map("warrens_3", "S")
	g.load_map("warrens_2", "v")
	g.load_map("warrens_3", "S")     # and once more, without having walked back to them
	g.load_map("warrens_2", "v")
	put(s0)
	g.world.update_sectors(true)
	var back: Array = g.monsters.filter(func(m: Dictionary): return killed.has(m.get("spawn_tile")))
	check(back.size() == 4 and back.all(func(m: Dictionary): return not m["alive"]), "after two trips down the 4 are still dead (%d of %d alive)" % [back.filter(func(m: Dictionary): return m["alive"]).size(), back.size()])
	g.mobs.floor_memory.clear()

# T170 (2.2): Old Ember does not give up beside a hero against her den's east wall.
func den_leash() -> void:
	g.inv.boss_kills.clear()
	g.load_map("warrens_den", "S")
	var boss: Dictionary = {}
	for m: Dictionary in g.monsters:
		if m["boss"]:
			boss = m
	for y in range(2, 10):
		var t := Vector2i(32, y)
		if g.tile_free(t) and g.tile_free(t + Vector2i(-1, 0)):
			put(t)
			boss["pos"] = t + Vector2i(-1, 0)
			boss["engaged"] = true
			boss["hp"] = 10
			break
	g.god_mode = true
	g.mobs.update_monsters(0.01)
	check(g.cheb(boss["pos"] - boss["home"]) > 10 and boss["engaged"] and int(boss["hp"]) == 10,
		"at x = 32 Old Ember fights on, %d from home (hp %d)" % [g.cheb(boss["pos"] - boss["home"]), int(boss["hp"])])
	g.god_mode = false

func kill_on(t: Vector2i) -> void:
	put(t)
	var foe: Dictionary = g.spawn_monster("ashen", beside(t), false, false, false, 0.0)
	g.attack_target = foe
	g.mobs.kill_monster(foe)

# T169 (1.4): a door he did not choose does not take him; one he taps, walks to or steps back onto does.
func doors() -> void:
	g.load_map("warrens_2", "u")
	var up: Vector2i = stair(false)["tile"]
	kill_on(up)
	walk(3)
	check(g.map_id == "warrens_2" and g.player == up, "a kill on a stair leaves him on the floor (%s)" % g.map_id)
	g.target = up
	walk(3)
	check(g.map_id == "warrens", "then the stair chosen takes him up (%s)" % g.map_id)
	g.load_map("warrens_2", "u")
	kill_on(up)
	walk(2)
	g.target = beside(up)
	walk(3)
	g.target = up
	walk(3)
	check(g.map_id == "warrens", "or stepping off it and on again (%s)" % g.map_id)
	g.load_map("warrens_2", "u")
	put(beside(up, 3))
	g.step_to(up)
	walk(3)
	check(g.map_id == "warrens_2" and g.player == up, "a blink onto a stair leaves him on the floor (%s)" % g.map_id)
	# a tap on the rock behind the stair (its arch) still walks him in
	g.load_map("warrens_2", "u")
	put(beside(up, 3))
	var arch := up + (Vector2i(0, -1) if g.is_solid(up + Vector2i(0, -1)) else Vector2i(-1, 0))
	g.tap_world(g.grid_to_screen(Vector2(arch)))
	check(g.is_solid(arch) and g.target == arch, "the tap is on the rock of the arch (%s, target %s)" % [arch, g.target])
	walk()
	check(g.map_id == "warrens", "a tap on the stair's arch walks him in (%s %s)" % [g.map_id, g.player])
	# the exit a dead boss opens under him
	g.inv.boss_kills.erase("warrens_den")
	g.load_map("warrens_den", "u")
	var out := Vector2i(-1, -1)
	for p: Dictionary in g.portals:
		if p.get("needs_clear", false):
			out = p["tile"]
	var boss = null
	for m: Dictionary in g.monsters:
		if m["boss"]:
			boss = m
	put(out)
	boss["pos"] = beside(out)
	g.attack_target = boss
	g.mobs.kill_monster(boss)
	walk(3)
	check(g.cleared and g.map_id == "warrens_den" and not g.ground_items.is_empty(), "the exit opening under him leaves him by the loot (%s, %d on the ground)" % [g.map_id, g.ground_items.size()])
	g.target = out
	walk(3)
	check(g.map_id == "saltmere", "then the exit chosen takes him out (%s)" % g.map_id)
	g.inv.boss_kills.erase("warrens_den")

# T169 (1.4, 3.2): loot lies where he can walk to it, and on no door.
func loot_spots() -> void:
	g.load_map("warrens_den", "u")
	for p: Dictionary in g.portals:
		g.player = beside(p["tile"], 2)
		check(not p["tile"] in g.drop_spots(p["tile"], 12), "no loot on the door at %s" % p["tile"])
	g.load_map("hollow", "S")
	var shut := Vector2i(95, 139)
	put(Vector2i(97, 138))
	check(not g.is_solid(shut) and g.astar.get_id_path(shut, g.player).is_empty(), "the tile at %s is walled in" % shut)
	var spots: Array = g.drop_spots(Vector2i(96, 139), 8)
	var lost := []
	for t: Vector2i in spots:
		if g.astar.get_id_path(t, g.player).is_empty():
			lost.append(t)
	check(spots.size() == 8 and lost.is_empty(), "the Mourners' Walk chest lays all 8 where he can go (%s)" % [lost])
	g.load_map("saltmere", "S")
	var yard: Dictionary = g.guard_yard.yard
	lost.clear()
	for t: Vector2i in g.drop_spots(yard["step"], 20):
		if g.guard_yard.keeps_out(t):
			lost.append(t)
	check(g.guard_yard.shut() and lost.is_empty(), "none in the barracks' yard without leave (%s)" % [lost])

# T181 (1.7): a floor's dead come back after 180 s while you are on it, never within 8 tiles of the hero.
func refill() -> void:
	var off := []
	for id: String in load("res://data/dungeons.gd").FLOORS:
		if not load("res://data/dungeons.gd").FLOORS[id].get("respawns", true):
			off.append(id)
	check(off.is_empty(), "no floor has respawns off (%s)" % [off])
	g.mobs.floor_memory.clear()
	g.load_map("warrens_2", "S")
	var far: Dictionary = {}
	var near: Dictionary = {}
	for m: Dictionary in g.monsters:
		if m["alive"] and g.cheb(m["home"] - g.player) > 20 and far.is_empty():
			far = m
		elif m["alive"] and not far.is_empty() and g.cheb(m["home"] - far["home"]) > 20 and near.is_empty():
			near = m
	g.mobs.kill_monster(far, false)
	g.mobs.kill_monster(near, false)
	put(beside(near["home"], 8))
	far["respawn_t"] = 0.0
	near["respawn_t"] = 0.0
	g.mobs.update_monsters(0.01)
	check(far["alive"], "a monster far off is back when its time is up")
	check(not near["alive"], "one 8 tiles from the hero waits")
	put(far["home"] + Vector2i(30, 0))
	g.mobs.update_monsters(0.01)
	check(near["alive"], "and comes back once he has gone")
	g.mobs.floor_memory.clear()
