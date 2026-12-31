# Second dungeon test (T73: the Hollow Deep goes down; T133: 150x150 floors, a fourth, the Sunken Nave): Saltmere's door leads to floor 1, the Barrow Passage
# (`hollow`); each floor's `>` leads to the next floor's `u` and its `<` back to the floor above's `v`; a path runs
# from where you land to the stair down on every floor: the Ossuary (`hollow_2`), the Drowned Crypts (`hollow_3`:
# water, the fewest torches, the darkest, more elites), then Vael's Chamber (`hollow_chamber`): the boss, a path to
# him and to the exit, which leads back to Saltmere. Each floor holds only the kinds the card gives it.
#   godot --headless --path . --fixed-fps 60 -s tools/tests/dungeon2.gd
extends SceneTree
var g
var t := 0.0
const FLOORS := [
	["hollow", ["gloom", "pup"]],
	["hollow_2", ["chitter", "barrow"]],
	["hollow_3", ["crawler", "grubber"]],
	["hollow_4", ["grubber", "crawler"]],
	["hollow_chamber", ["barrow", "her_dead", "hollow_mother"]],
]
var fails: Array[String] = []


func check(ok: bool, what: String) -> void:
	if not ok:
		fails.append(what)
	print("%s %s" % ["ok  " if ok else "FAIL", what])


func stair(down: bool) -> Dictionary:
	for p: Dictionary in g.portals:
		if p.get("stair", false) and p.get("down", true) == down:
			return p
	return {}


func _initialize() -> void:
	g = load("res://main.tscn").instantiate()
	root.add_child(g)


func _process(delta: float) -> bool:
	t += delta
	if t < 0.5:
		return false
	var door := false
	for p: Dictionary in g.portals:
		if p["to"] == "hollow":
			door = true
	check(door, "Saltmere has a door to the Barrow Passage")
	var at := "S"
	var above := ""
	var elites := {}
	for i in FLOORS.size():
		var id: String = FLOORS[i][0]
		g.load_map(id, at)
		check(g.map_id == id, "%s loads (landed at %s on %s)" % [id, at, g.player])
		var kinds := {}
		var n := 0
		var elite := 0
		for m: Dictionary in g.monsters:
			kinds[m["type"]] = true
			n += 1
			elite += 1 if m["elite"] else 0
		elites[id] = [elite, n]
		var only := true
		for k in kinds:
			only = only and (FLOORS[i][1] as Array).has(k)
		check(only and n > 3, "%s: %d monsters, kinds %s" % [id, n, kinds.keys()])
		var up := stair(false)
		if above != "":
			check(not up.is_empty() and up["to"] == above and up["at"] == "v", "%s: `<` leads up to %s's `v`" % [id, above])
		if i < FLOORS.size() - 1:
			var down := stair(true)
			var nxt: String = FLOORS[i + 1][0]
			check(not down.is_empty() and down["to"] == nxt and down["at"] == "u", "%s: `>` leads down to %s's `u`" % [id, nxt])
			if not down.is_empty():
				var path: PackedVector2Array = g.astar.get_point_path(g.player, down["tile"])
				check(not path.is_empty(), "%s: a path of %d tiles to `>`" % [id, path.size()])
		else:
			var boss = null
			for m: Dictionary in g.monsters:
				if m["boss"]:
					boss = m
			check(boss != null and g.cheb(boss["pos"] - up["tile"]) >= 6, "%s: the boss stands, not within 6 of `<`" % id)
			if boss != null:
				check(not g.astar.get_point_path(g.player, boss["pos"]).is_empty(), "%s: a path to the boss" % id)
			var out := {}
			for p: Dictionary in g.portals:
				if p.get("needs_clear", false):
					out = p
			check(not out.is_empty() and out["to"] == "saltmere" and not g.astar.get_point_path(g.player, out["tile"]).is_empty(),
				"%s: a path to the exit, back to Saltmere" % id)
			check(g.map_def.get("boss_respawn", 0) == 1800, "%s: boss_respawn 1800" % id)
		above = id
		at = "u"
	var crypts: Dictionary = load("res://data/dungeons.gd").FLOORS["hollow_3"]
	var ossuary: Dictionary = load("res://data/dungeons.gd").FLOORS["hollow_2"]
	check(float(crypts["torch_chance"]) < float(ossuary["torch_chance"]) and crypts["ambient"].v < ossuary["ambient"].v,
		"the Drowned Crypts: fewer torches and darker than the Ossuary")
	check(float(crypts.get("elite_chance", 0.0)) > float(load("res://data/monster_types.gd").ELITE["chance"]),
		"the Drowned Crypts: more elites (%s of %s rolled elite here)" % elites["hollow_3"])
	var water := 0
	for row: String in crypts["rows"]:
		water += row.count("~")
	check(water > 20, "the Drowned Crypts: %d water tiles" % water)
	var nave: Dictionary = load("res://data/dungeons.gd").FLOORS["hollow_4"]
	var nave_water := 0
	for row: String in nave["rows"]:
		nave_water += row.count("~")
	check(float(nave["torch_chance"]) < float(crypts["torch_chance"]) and nave["ambient"].v < crypts["ambient"].v and nave_water > water,
		"the Sunken Nave: darker than the Crypts and wetter (%d water tiles)" % nave_water)
	# T181 (2.8): Vael's lines take her own name and she calls her dead (T209)
	g.load_map(FLOORS[FLOORS.size() - 1][0], "u")
	g.god_mode = true
	for m: Dictionary in g.monsters.duplicate():
		if not m["boss"]:
			continue
		m["engaged"] = true
		m["hp"] = int(m["maxhp"]) * 0.4
		var n0: int = g.monsters.size()
		g.mobs.update_boss(m, 0.01)
		var young: Array = g.monsters.slice(n0)
		check(g.banner.text == "Vael calls up her dead!" and young.size() == 3 and young.all(func(c): return c["type"] == "her_dead"),
			"Vael calls three of her dead (T209): %s, %s" % [g.banner.text, young.map(func(c): return c["type"])])
		m["hp"] = int(m["maxhp"]) * 0.2
		g.mobs.update_boss(m, 0.01)
		check(g.banner.text == "Vael is enraged!", "her own name when enraged: %s" % g.banner.text)
		check(m["spr"].material != null and m["spr"].material.shader == g.mobs.NegativeShader and g.mobs.monster_tint(m) == Color.WHITE, "and her colours turn over, not red")
		m["next_cast"] = "slam"
		g.mobs.start_cast(m)
		check(g.banner.text == "Vael lifts her hands — get clear!", "and when she lifts her hands: %s" % g.banner.text)
	print("PASS dungeon2" if fails.is_empty() else "FAIL dungeon2: %s" % [fails])
	quit(0 if fails.is_empty() else 1)
	return false
