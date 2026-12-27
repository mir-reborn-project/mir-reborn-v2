# Dev menu test (T34): every Go entry puts the hero on a free tile of the named map, Midnight
# lights the lamps, Level +1 raises level and max HP, every Spawn adds one monster, god mode
# stops damage.
#   godot --headless --path . --fixed-fps 60 -s tools/tests/dev_menu.gd
extends SceneTree
var g
var t := 0.0
var done := false
var gym_t := -1.0
var before := []
var fails: Array[String] = []
func _initialize() -> void:
	g = load("res://main.tscn").instantiate()
	root.add_child(g)
	g.daynight.paused = true
func check(ok: bool, what: String) -> void:
	print(("ok   " if ok else "FAIL ") + what)
	if not ok:
		fails.append(what)
func _process(delta: float) -> bool:
	t += delta
	if gym_t == -2.0:
		start_lineup()
		return false
	if gym_t >= 0.0:
		gym_t += delta
		if gym_t > 5.0:
			finish_gyms()
		return false
	if t < 0.5 or done:
		return false
	done = true
	var d = g.dev_menu
	check(d != null and not d.visible, "dev menu exists and starts closed")
	d.toggle()
	check(d.visible, "Dev button opens the panel")
	d.toggle()
	for e: Dictionary in d.go_entries:
		d.go_to(e)
		var ok: bool = g.map_id == e["map"] and not g.is_solid(g.player) and g.player == g.target
		check(ok, "Go '%s' -> %s %s" % [e["label"], g.map_id, g.player])
	d.go_to(d.go_entries[0])
	check(g.map_id == "saltmere", "back in Saltmere")
	d.set_time(0.0)
	check(g.daynight.lamps_on(), "Midnight: lamps on")
	d.set_time(0.5)
	check(not g.daynight.lamps_on(), "Noon: lamps off")
	var lv: int = g.inv.level
	var hp: int = g.max_hp()
	d.level_change(1)
	check(g.inv.level == lv + 1 and g.max_hp() > hp, "Level +1 raises level and max HP")
	d.level_change(-1)
	check(g.inv.level == lv, "Level -1 returns")
	var legs: Array = []
	for i in 3:
		d.cycle_legs()
		legs.append(int(g.hero_run_fps))
	check(legs == [22, 26, 30] and g.hero_run_fps == g.HERO_RUN_FPS, "Run legs goes round to the game's own (%s)" % [legs])
	var f = g.fps_label
	f.t = 0.0
	f.frames = 0
	f.longest = 0.0
	for i in 45:
		f.count(0.02)
	f.count(5.0)       # a load: not counted
	f.count(0.1)
	check(f.text == "46 fps, low 10", "the frames a second, and the longest frame's (%s)" % f.text)
	check(f.is_visible_in_tree() and g.edges.view(f).encloses(f.get_global_rect()), "they stand on the screen")
	var gold: int = g.inv.gold
	d.add_gold(1000)
	check(g.inv.gold == gold + 1000, "Gold +1000")
	for id: String in d.MonsterTypes.TYPES:
		var n: int = g.monsters.size()
		d.spawn(id)
		check(g.monsters.size() == n + 1, "Spawn " + id)
	# T38: a killed dev spawn stays dead; Clear removes the rest and nothing else
	var own: int = g.monsters.filter(func(m: Dictionary) -> bool: return not m.get("dev", false)).size()
	var devs: Array = g.monsters.filter(func(m: Dictionary) -> bool: return m.get("dev", false))
	check(devs.size() >= 2, "spawns are marked dev")
	var dead: Dictionary = devs[0]
	g.god_mode = true
	g.mobs.kill_monster(dead)
	var wait: float = maxf(float(d.MonsterTypes.TYPES[dead["type"]]["respawn"]), g.mobs.CORPSE_TIME) + 1.0
	for i in int(wait / 0.1):
		g.mobs.update_monsters(0.1)
	check(not g.monsters.any(func(m: Dictionary) -> bool: return is_same(m, dead)), "killed dev spawn does not come back")
	d.clear_spawns()
	g.mobs.update_monsters(0.0)
	var left: int = g.monsters.filter(func(m: Dictionary) -> bool: return m.get("dev", false)).size()
	var own2: int = g.monsters.filter(func(m: Dictionary) -> bool: return not m.get("dev", false)).size()
	check(left == 0 and own2 == own, "Clear removes dev spawns only (%d own before, %d after)" % [own, own2])
	g.god_mode = false
	if fails.is_empty():
		print("PASS dev clear")
	# T35 lights tab
	d.set_time(0.0)
	var nl: int = g.map_lights.size()
	d.add_light()
	check(g.map_lights.size() == nl + 1, "add light: map_lights grows")
	var added: Dictionary = g.dev_overrides["saltmere"]["lights"].back()
	d.set_light_value(added, "strength", 2.0)
	g.rebuild_map_lights()
	check(is_equal_approx(g.map_lights.back()["strength"], 2.0), "light strength edit reaches map_lights")
	d.add_fire()
	var nf: int = g.dev_overrides["saltmere"]["fires"].size()
	g.load_map("saltmere", g.player)
	check(g.dev_overrides["saltmere"]["fires"].size() == nf and g.map_fire_defs().size() == nf, "added fire survives reload")
	d.refresh_lights()
	var lines: PackedStringArray = d.lights_text().split("\n")
	var lv2 = str_to_var("[" + lines[0].trim_prefix('"lights": [').trim_suffix("],") + "]")
	var fv2 = str_to_var("[" + lines[1].trim_prefix('"fires": [').trim_suffix("],") + "]")
	var ov: Dictionary = g.dev_overrides["saltmere"]
	var same: bool = lv2 is Array and fv2 is Array and lv2.size() == ov["lights"].size() and fv2.size() == ov["fires"].size()
	if same:
		for i in lv2.size():
			var a: Dictionary = lv2[i]
			var b: Dictionary = ov["lights"][i]
			same = same and a["tile"] == b["tile"] and a["lift"] == b["lift"] and is_equal_approx(a["radius"], b["radius"]) and is_equal_approx(a["strength"], b["strength"])
		for i in fv2.size():
			var a: Dictionary = fv2[i]
			var b: Dictionary = ov["fires"][i]
			same = same and a["at"].is_equal_approx(b["at"]) and a["lift"] == b["lift"] and is_equal_approx(a["size"], b["size"])
	check(same, "Copy text reads back to the same values")
	if fails.is_empty():
		print("PASS dev lights")
	g.god_mode = true
	g.hero_hp = g.max_hp()
	g.damage_hero(50, Color.WHITE)
	check(g.hero_hp == g.max_hp(), "god mode blocks damage")
	if fails.is_empty():
		print("PASS dev menu")
	gym_t = -2.0   # T36: the gyms start next frame (chunks of a map freed this frame still draw once)
	return false


func start_lineup() -> void:
	var d = g.dev_menu
	d.go_to({"map": "gym_lineup", "ch": "S", "dist": 0, "label": "lineup"})
	d.set_time(0.5)
	check(g.map_id == "gym_lineup", "lineup loads")
	var kinds := {}
	for n: Dictionary in g.npcs:
		kinds[n["kind"]] = true
	check(kinds.size() == g.NPC_TYPES.size() and g.npcs.size() == g.NPC_TYPES.size(), "lineup: one NPC per kind")
	var types := {}
	for m: Dictionary in g.monsters:
		types[m["type"]] = true
	check(types.size() == d.MonsterTypes.TYPES.size() and g.monsters.size() == types.size(), "lineup: one dummy per monster type")
	for m: Dictionary in g.monsters:
		before.append(m["pos"])
	g.player = g.markers["S"] + Vector2i(5, -4)   # stand among them to wake the AI
	gym_t = 0.0


func finish_gyms() -> void:
	gym_t = -1.0
	var moved := false
	for i in g.monsters.size():
		moved = moved or g.monsters[i]["pos"] != before[i] or g.monsters[i]["biting"] or g.monsters[i]["engaged"]
	check(not moved, "lineup: no dummy moves or attacks in 5 s")
	g.load_map("gym_arena", "S")
	check(g.map_id == "gym_arena" and g.monsters.is_empty(), "arena loads, no spawns")
	var ok := true
	for c: Vector2i in [Vector2i(1, 1), Vector2i(14, 1), Vector2i(1, 14), Vector2i(14, 14)]:
		ok = ok and not g.is_solid(c) and not g.astar.get_point_path(g.player, c).is_empty()
	check(ok, "arena: path to all four inner corners")
	if fails.is_empty():
		print("PASS gyms")
		quit(0)
	else:
		print("FAIL dev menu: ", ", ".join(fails))
		quit(1)
