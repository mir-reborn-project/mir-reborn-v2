# The jog (owner, 2026-12-23): the hero covers the ground at one speed in all eight directions, about 13 km/h; the
# monsters and the Captain's crew keep one speed every way too, all slower than he is; and every bite's wind-up still
# leaves a hero caught in the middle of his longest step the time to get clear. His turns: running, he sweeps through
# the facings between in 0.1 s, his step already the new way, a blow faces its foe at once, and no sheet loads mid-turn.
#   godot --headless --path . --fixed-fps 60 -s tools/tests/pace.gd
extends SceneTree
const Types := preload("res://data/monster_types.gd")
const TILE_M := 1.05      # a tile's edge (tools/fetch_textures.py)
const SPARE := 0.09       # s of a wind-up left after a step that began as it did
const FROM := Vector2i(116, 238)   # open cobbles west of the plaza
var g
var t := 0.0
var fails: Array[String] = []


func _initialize() -> void:
	g = load("res://main.tscn").instantiate()
	root.add_child(g)


func check(ok: bool, what: String) -> void:
	print(("ok   " if ok else "FAIL ") + what)
	if not ok:
		fails.append(what)


# km/h of one walked by hand (`think` once a frame) from its tile to where it ends, by the tiles it is drawn over.
func kmh(n: Dictionary, think: Callable) -> Array:
	var out: Array = []   # [straight, diagonal]
	for way: Vector2i in [Vector2i(5, 0), Vector2i(5, -5)]:
		n["pos"] = FROM
		n["draw"] = Vector2(FROM)
		g.player = FROM + way
		var secs := 0.0
		while (n["draw"] as Vector2).distance_to(Vector2(FROM)) < Vector2(way).length() * 0.5 and secs < 10.0:
			think.call(1.0 / 60.0)
			secs += 1.0 / 60.0
		out.append((n["draw"] as Vector2).distance_to(Vector2(FROM)) * TILE_M / secs * 3.6)
	return out


# The facings he is drawn in from the frame he turns from one to another until he faces it, 60 frames a second.
func sweep(from: String, to: String, clip: String) -> Array:
	g.anim = "Run"
	g.facing = from
	g.shown = from
	g.turn_t = 0.0
	g.facing = to
	g.anim = clip
	var out: Array = []
	for i in 30:
		var d: String = g.turn_shown(1.0 / 60.0)
		if out.is_empty() or out[-1] != d:
			out.append(d)
		if d == to:
			out.append(i)      # the frames it took
			break
	return out


# A frame seldom ends on a tile: what is left of it goes into the next step, or he hitches at every tile (2026-12-27).
func no_hitch() -> void:
	g.player = FROM
	g.draw_grid = Vector2(FROM)
	g.start_step(Vector2i(1, 0))
	g.step_tw.custom_step(g.STEP_TIME + 0.02)
	check(not g.moving and absf(g.step_over - 0.02) < 0.001, "0.02 s of the frame are left at his tile (%.3f)" % g.step_over)
	g.start_step(Vector2i(1, 0))
	var gone: float = g.draw_grid.distance_to(Vector2(FROM))
	check(absf(gone - 1.0 - 0.02 / g.STEP_TIME) < 0.01, "and the next step starts with them (%.2f tiles on)" % gone)
	g.step_tw.custom_step(5.0)
	check(g.step_over <= g.STEP_TIME * 0.5, "a frozen frame leaves him no more than half a step (%.2f s)" % g.step_over)
	g.stop_step()
	check(g.step_over == 0.0, "stopped, nothing is left over")


func turns() -> void:
	check(sweep("090", "270", "Run") == ["135", "180", "225", "270", 6], "an about-turn by the viewer's side in 6 frames: %s" % [sweep("090", "270", "Run")])
	check(sweep("000", "270", "Run") == ["315", "270", 2], "a quarter turn the short way round: %s" % [sweep("000", "270", "Run")])
	check(sweep("315", "000", "Run") == ["000", 0], "the slightest turn is at once: %s" % [sweep("315", "000", "Run")])
	check(sweep("090", "270", "Attack") == ["270", 0], "a blow faces its foe at once: %s" % [sweep("090", "270", "Attack")])
	g.inv.equipped["armour"] = "studded_leather"
	g.inv.equipped["weapon"] = "dens_fang"
	g.inv.equipped["head"] = "watchmans_helm"
	g.inv.changed.emit()
	for when: String in ["a change of gear", "a map load"]:
		var cold := 0
		for s: String in [g.hero_body_set, g.hero_weapon_set, g.hero_helm_set]:
			for a: String in ["Run", "Idle"]:
				for k in 8:
					cold += int(g.tex_cache.get("%s_%s_%03d" % [s, a, k * 45]) == null)
		check(cold == 0 and g.hero_weapon_set != "" and g.hero_helm_set != "", "his running and standing sheets are loaded after %s (%d missing)" % [when, cold])
		if when == "a change of gear":
			g.load_map("saltmere", "S")


func _process(delta: float) -> bool:
	t += delta
	if t < 0.3:
		return false
	g.set_process(false)
	for n: Dictionary in g.npcs.duplicate():
		g.folk.remove_npc(n)
	for m: Dictionary in g.monsters:
		m["alive"] = false

	var straight: float = TILE_M / g.STEP_TIME * 3.6
	check(straight > 12.0 and straight < 14.5, "the hero jogs at about 13 km/h (%.1f)" % straight)
	for way: Vector2i in [Vector2i(1, 0), Vector2i(1, -1)]:
		g.stop_step()
		g.player = FROM
		g.draw_grid = Vector2(FROM)
		g.start_step(way)
		g.step_tw.custom_step(g.STEP_TIME * 0.5)
		var gone: float = g.draw_grid.distance_to(Vector2(FROM))
		check(absf(gone - 0.5) < 0.01, "half a step's time takes him half a tile's edge, stepping %s (%.2f)" % [way, gone])
	g.stop_step()
	no_hitch()

	var cub: Dictionary = g.spawn_monster("cub", FROM, true)
	cub["engaged"] = true
	cub["home"] = FROM
	var c := kmh(cub, func(dt: float): g.mobs.update_monsters(dt))
	check(absf(c[0] / c[1] - 1.0) < 0.12, "a monster keeps one speed, straight and across (%.1f, %.1f km/h)" % c)
	cub["alive"] = false
	g.crew.spawn("captain", FROM, 60.0, 100.0, 1.0, false)
	var cap: Dictionary = g.crew.captain()
	cap["shot_t"] = 99.0
	cap.erase("leap_t")
	var walk := func(dt: float):
		g.folk.update_thrall(cap, dt)
		cap["draw"] = (cap["draw"] as Vector2).move_toward(Vector2(cap["pos"]), dt * float(cap["speed"]))
	var k := kmh(cap, walk)
	check(k[0] > 5.0 and k[0] < straight and k[1] < straight, "the Captain trails him, straight and across (%.1f, %.1f km/h)" % k)

	var longest: float = g.STEP_TIME * sqrt(2.0)
	for id: String in Types.TYPES:
		var mt: Dictionary = Types.TYPES[id]
		if float(mt["move"]) <= g.STEP_TIME:
			check(false, "%s outruns him" % id)
		var tells: Array = [float(mt.get("tell", Types.TELL["boss_time"] if mt.get("boss", false) else Types.TELL["time"]))]
		for a: String in mt.get("arms", []):
			tells.append(float(Types.ARMS[a].get("tell", tells[0])))
		if float(tells.min()) + float(Types.TELL["longer"]) < longest + SPARE:
			check(false, "%s bites too soon for a hero in the middle of a step (%.2f s)" % [id, tells.min() + Types.TELL["longer"]])
	turns()
	print("PASS pace" if fails.is_empty() else "FAIL pace: " + ", ".join(fails))
	quit(0 if fails.is_empty() else 1)
	return true
