# Sound test (T39, T40). T39: every SOUNDS file loads, the id fallback works, and a monster fought
# to its death plays swing, hit, a cry and a death. T40: every map's ambience is in AMBIENCES with
# beds that loop; Saltmere at midnight plays town_night inside the wall and wilds_night outside it,
# wilds_day at noon; a door plays door and its room the indoor bed; a purchase plays coins.
# sounds/ stays under 6 MB.
#   godot --headless --path . --fixed-fps 60 -s tools/tests/sound.gd
extends SceneTree
const TOWN := preload("res://data/maps.gd").TOWN    # T65: Saltmere is a province; its town stands at TOWN
var g
var t := 0.0
var started := false
var m
var stage := 0
var wait := 0.0
var fails: Array[String] = []      # T39 checks
var amb_fails: Array[String] = []  # T40 checks
var Data
func _initialize() -> void:
	g = load("res://main.tscn").instantiate()
	root.add_child(g)
	g.daynight.paused = true
	Data = load("res://data/sounds.gd")
func check(ok: bool, what: String, list := fails) -> void:
	print(("ok   " if ok else "FAIL ") + what)
	if not ok:
		list.append(what)
func amb(ok: bool, what: String) -> void:
	check(ok, what, amb_fails)
func dir_bytes(path: String) -> int:
	var n := 0
	for f in DirAccess.get_files_at(path):
		n += FileAccess.get_file_as_bytes(path + "/" + f).size()
	return n
func put(tile: Vector2i) -> void:
	g.player = tile
	g.draw_grid = Vector2(tile)
	g.target = tile
	g.moving = false
	g.attack_target = null
func fight_checks() -> void:
	var s = g.sound
	for k: String in ["swing", "hit"]:
		check(s.played.has(k), "played " + k)
	var cry := 0
	var death := 0
	for k: String in s.played:
		if k.begins_with("cry"):
			cry += 1
		if k.begins_with("death"):
			death += 1
	check(cry > 0, "played a cry")
	check(death > 0, "played a death")
	for k: String in ["cry_cave_rat", "cry_fox", "level_up"]:
		check(s.resolve(k) != "", "resolve " + k)
	check(s.resolve("cry_cave_rat") == "cry", "cry_cave_rat falls back to cry")
	check(s.resolve("nope") == "", "unknown id resolves to nothing")
# Every map's ambience ids (base, night, zones) are AMBIENCES entries whose beds loop and whose
# spot sounds exist; every emitter's id exists.
func ambience_tables() -> void:
	var Maps = load("res://data/maps.gd")
	var Interiors = load("res://data/interiors.gd")
	var defs := {}
	for id: String in Maps.MAPS:
		defs[id] = Maps.MAPS[id]
	for id: String in Interiors.LIST:
		defs[id] = Interiors.build(id)
	var bad := []
	for id: String in defs:
		var d: Dictionary = defs[id]
		var ids: Array = []
		for k: String in ["ambience", "ambience_night"]:
			if d.has(k):
				ids.append(d[k])
		for z: Dictionary in d.get("ambience_zones", []):
			ids.append(z["day"])
			ids.append(z.get("night", z["day"]))
		if ids.is_empty():
			bad.append(id + " has no ambience")
		for a: String in ids:
			if not Data.AMBIENCES.has(a):
				bad.append("%s: %s not in AMBIENCES" % [id, a])
		for e: Dictionary in d.get("sound_spots", []):
			if not Data.SOUNDS.has(e["id"]):
				bad.append("%s: emitter %s not in SOUNDS" % [id, e["id"]])
	for a: String in Data.AMBIENCES:
		for l: Array in Data.AMBIENCES[a]["layers"]:
			var ok: bool = Data.SOUNDS.has(l[0]) and Data.SOUNDS[l[0]].get("loop", false)
			var st = g.sound.loop_stream(l[0]) if ok else null
			if not (st is AudioStreamOggVorbis and st.loop and st.get_length() >= 15.0):
				bad.append("%s: bed %s does not loop" % [a, l[0]])
		for sp: Array in Data.AMBIENCES[a]["spots"]:
			if not Data.SOUNDS.has(sp[0]):
				bad.append("%s: spot %s not in SOUNDS" % [a, sp[0]])
	for b in bad:
		print("  ", b)
	amb(bad.is_empty(), "every map's ambience is known and its beds loop")
func finish() -> void:
	check(dir_bytes("res://sounds") < 6 * 1024 * 1024, "sounds/ under 6 MB")
	print("PASS sound" if fails.is_empty() else "FAIL sound: %s" % [fails])
	print("PASS ambience" if amb_fails.is_empty() else "FAIL ambience: %s" % [amb_fails])
	quit(0 if fails.is_empty() and amb_fails.is_empty() else 1)
func _process(delta: float) -> bool:
	t += delta
	if t < 0.5:
		return false
	if not started:
		started = true
		var bad := 0
		for k: String in Data.SOUNDS:
			for f: String in Data.SOUNDS[k]["files"]:
				if not (load("res://sounds/%s.ogg" % f) is AudioStream):
					bad += 1
					print("cannot load ", f)
		check(bad == 0, "every SOUNDS file loads")
		var tile: Vector2i = g.player + Vector2i(1, 0)
		for d in [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1)]:
			if not g.is_solid(g.player + d):
				tile = g.player + d
				break
		m = g.spawn_monster("fox", tile)
		g.attack_target = m
		g.target = m["pos"]
		return false
	if stage == 0:
		if m["alive"]:
			if t > 40.0:
				check(false, "monster died in time")
				stage = 1
			else:
				g.god_mode = true
			return false
		g.god_mode = false
		fight_checks()
		ambience_tables()
		put(g.markers["S"])
		g.daynight.time = 0.0   # midnight
		stage = 1
		wait = 0.3
		return false
	wait -= delta
	if wait > 0.0:
		return false
	wait = 0.3
	match stage:
		1:
			amb(g.sound.ambience_id == "town_night", "Saltmere at midnight plays town_night (%s)" % g.sound.ambience_id)
			amb(g.sound.layers.has("harbour") and g.sound.layers["harbour"]["on"], "the harbour bed is on")
			put(Vector2i(30, 8) + TOWN)   # the woods north of the fields
		2:
			amb(g.sound.ambience_id == "wilds_night", "outside the wall at midnight: wilds_night (%s)" % g.sound.ambience_id)
			g.daynight.time = 0.5  # noon
		3:
			amb(g.sound.ambience_id == "wilds_day", "outside the wall at noon: wilds_day (%s)" % g.sound.ambience_id)
			var door = null
			for p: Dictionary in g.portals:
				if p["to"] == "cottage_west":
					door = p
			amb(door != null, "found the cottage door")
			if door != null:
				put(door["tile"])
				g.check_portal()
			amb(g.sound.played.has("door") and g.map_id == "cottage_west", "going through a door plays door")
		4:
			amb(g.sound.ambience_id == "indoor", "the cottage plays indoor (%s)" % g.sound.ambience_id)
			g.inv.gold += 1000
			var before := int(g.sound.played.get("coins", 0))
			g.shop_ui.open("Test")
			g.shop_ui._select({"buy": 0})
			g.shop_ui._on_action()
			amb(int(g.sound.played.get("coins", 0)) > before, "a purchase plays coins")
			g.shop_ui.visible = false
			finish()
	stage += 1
	return false
