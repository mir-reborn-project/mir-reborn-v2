# T131: the Bones' arms. Each kind's arms do its own damage over time within 5% (by the card's measure, mean damage over
# attack time, and by the real beat with the wind-up and whole-number bites); a floor spawns a mix, the same Bones on the
# same tile after a reload; the overlay sets are packed frame for frame with the body and drawn on it; the sailors' too.
#   godot --headless --path . --fixed-fps 60 -s tools/tests/arms.gd
extends SceneTree
const Types := preload("res://data/monster_types.gd")
const DIRS := ["000", "045", "090", "135", "180", "225", "270", "315"]
var g
var t := 0.0
var step := 0
var fails: Array[String] = []
var was := {}


func _initialize() -> void:
	g = load("res://main.tscn").instantiate()
	root.add_child(g)


func check(ok: bool, what: String) -> void:
	print(("ok   " if ok else "FAIL ") + what)
	if not ok:
		fails.append(what)


func near(a: float, b: float) -> bool:
	return absf(a / b - 1.0) <= 0.05


# Damage a second as the game deals it: whole-number bites, the wait and the wind-up.
func dps(mt: Dictionary, arm: Dictionary, elite: float) -> float:
	var sum := 0.0
	var n := 0
	for d in range(int(mt["dmg"][0]), int(mt["dmg"][1]) + 1):
		sum += round(d * elite * float(arm.get("dmg", 1.0)))
		n += 1
	return sum / n / (float(mt["attack"]) * float(arm.get("attack", 1.0)) + float(arm.get("tell", mt.get("tell", Types.TELL["time"]))) + float(Types.TELL["longer"]))


func packed(kind: String, set_id: String, clips: Array) -> void:
	var bad: Array = []
	for c: String in clips:
		for d: String in DIRS:
			var body = g.sprite_meta("skeleton", c, d)
			var over = g.sprite_meta(set_id, c, d)
			if over == null or int(over[2]) != int(body[2]) or g.get_tex(set_id, c, d) == null:
				bad.append(c + "_" + d)
	check(bad.is_empty(), "%s: %s has every clip, frame for frame (bad: %s)" % [kind, set_id, ", ".join(bad)])


func bones() -> Dictionary:     # every armed monster of the map's spawns by tile (all sectors, built or not)
	var out := {}
	for m: Dictionary in g.monsters:
		if m.has("arms") and m.has("spawn_tile"):
			out[m["spawn_tile"]] = m["arms"]
	return out


func _process(delta: float) -> bool:
	t += delta
	if t < 0.5:
		return false
	if step == 0:
		var users := 0
		for id: String in Types.TYPES:
			var mt: Dictionary = Types.TYPES[id]
			if mt.get("set", "") == "skeleton":
				check(mt.has("arms"), id + " carries arms")
			if not mt.has("arms"):
				continue
			users += 1
			for a: String in mt["arms"]:
				var arm: Dictionary = Types.ARMS[a]
				check(near(float(arm["dmg"]) / float(arm["attack"]), 1.0), "%s %s: damage over attack time holds" % [id, a])
				for e in [1.0, float(Types.ELITE["dmg"])]:
					check(near(dps(mt, arm, e), dps(mt, {}, e)), "%s %s x%.1f: %.2f a second, the kind's %.2f" % [id, a, e, dps(mt, arm, e), dps(mt, {}, e)])
				packed(id, arm["set"], ["Idle", "Run", arm.get("clip", "Attack"), "Death"])
				if arm.has("clip") and mt.has("elite_set"):
					check(g.get_tex(mt["elite_set"], arm["clip"], "135") != null, "%s: its elite's body has the %s clip" % [id, arm["clip"]])
		check(users == 5, "five kinds of Bones carry arms, three of them Vael's (T209): %d" % users)
		var plain: float = 16.0 / g.ATTACK_FPS + g.folk.SENTRY_COOLDOWN
		for a: String in g.crew.SAILOR_ARMS:
			var arm: Dictionary = Types.ARMS[a]
			var beat: float = 16.0 / g.ATTACK_FPS / float(arm["swing"]) + g.crew.rest({"arms": a})
			check(near(float(arm["dmg"]) / beat, 1.0 / plain) and g.crew.rest({"arms": a}) > 0.2, "sailor %s: a blow of x%.1f every %.2f s" % [a, arm["dmg"], beat])
			packed("sailor", arm["set"], ["Idle", "Run", "Attack", "Death", "Leap"])
		g.god_mode = true
		g.load_map("hollow_2", "S")
		# every spawn tile of the floor, by the rule spawn_monster uses
		var all := {}
		var n := 0
		for s in g.world.sectors.values():
			for sp: Dictionary in s.get("spawns", []):
				if Types.TYPES[sp["type"]].has("arms"):
					var m: Dictionary = sp["m"] if sp.get("m") != null else {}
					var a: String = m.get("arms", Types.TYPES[sp["type"]]["arms"][int(g.tile_rand(sp["tile"]) * 3)])
					all[a] = int(all.get(a, 0)) + 1
					n += 1
		var least := 999
		for a in ["sword", "axe", "great"]:
			least = mini(least, int(all.get(a, 0)))
		check(n >= 10 and least >= n / 6, "the Ossuary's %d Bones are a mix %s" % [n, all])
		# one built with the floor, and again after leaving it
		var tile: Vector2i = g.player + Vector2i(1, 0)
		for s in g.world.sectors.values():
			for sp: Dictionary in s.get("spawns", []):
				if Types.TYPES[sp["type"]].has("arms"):
					tile = sp["tile"]
		g.player = tile
		g.draw_grid = Vector2(tile)
		g.target = tile
		g.world.update_sectors(true)
		was = bones()
		step = 1
		t = 0.4
	elif step == 1:
		var shown := 0
		for m: Dictionary in g.monsters:
			if m.has("arms") and m["spr"] != null:
				var over = (m["spr"] as Node).get_node_or_null("Arms")
				if over != null and (over as Sprite2D).texture == g.get_tex(Types.ARMS[m["arms"]]["set"], m["anim"], m["face"]):
					shown += 1
		check(shown > 0, "the arms are drawn on %d Bones near the hero" % shown)
		var at: Vector2i = g.player
		g.load_map("saltmere", "S")
		g.load_map("hollow_2", "S")
		g.player = at
		g.draw_grid = Vector2(at)
		g.target = at
		g.world.update_sectors(true)
		var now := bones()
		var same := not was.is_empty()
		for k in was:
			same = same and now.get(k, "") == was[k]
		check(same, "%d Bones keep their arms when the floor is built again" % was.size())
		var m: Dictionary = g.spawn_monster("skeleton", g.player, false, false, true)
		check(is_equal_approx(float(m["dmg_mult"]), float(Types.ELITE["dmg"]) * float(Types.ARMS[m["arms"]]["dmg"]) * g.mobs.grown(m, "dmg")), "an elite's bite keeps its weapon's weight")
		print("PASS arms" if fails.is_empty() else "FAIL arms: " + "; ".join(fails))
		quit(0 if fails.is_empty() else 1)
		return true
	return false
