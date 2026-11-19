# Sound test (T39): every SOUNDS file loads, the id fallback works, a monster fought to its
# death plays swing, hit, a cry and a death, and sounds/ stays under 3 MB.
#   godot --headless --path . --fixed-fps 60 -s tools/tests/sound.gd
extends SceneTree
var g
var t := 0.0
var started := false
var m
var fails: Array[String] = []
func _initialize() -> void:
	g = load("res://main.tscn").instantiate()
	root.add_child(g)
	g.daynight.paused = true
func check(ok: bool, what: String) -> void:
	print(("ok   " if ok else "FAIL ") + what)
	if not ok:
		fails.append(what)
func dir_bytes(path: String) -> int:
	var n := 0
	for f in DirAccess.get_files_at(path):
		n += FileAccess.get_file_as_bytes(path + "/" + f).size()
	return n
func finish() -> void:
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
	check(dir_bytes("res://sounds") < 3 * 1024 * 1024, "sounds/ under 3 MB")
	if fails.is_empty():
		print("PASS sound")
	else:
		print("FAIL sound: ", fails)
	quit(0 if fails.is_empty() else 1)
func _process(delta: float) -> bool:
	t += delta
	if t < 0.5:
		return false
	if not started:
		started = true
		var Data = load("res://data/sounds.gd")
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
	if m["alive"]:
		if t > 40.0:
			check(false, "monster died in time")
			finish()
		else:
			g.god_mode = true
		return false
	if t > 0.0:
		g.god_mode = false
		finish()
		t = -1000.0
	return false
