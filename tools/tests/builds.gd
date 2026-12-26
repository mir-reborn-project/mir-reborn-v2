# Builds (T125, SKILLS.md section 8): a bot plays each of the nine builds at level 8 and 15 in gym_arena (data/gyms.gd
# FIGHT): a boss of 200 H that bites, then six foes of 12 H round it (H = the build's own average basic hit). It casts in the
# build's order (data/builds.gd) when an ability is ready and swings between. Prints Boss s, Pack s and HP lost for each; fails if a
# build dies, a fight stalls, or a fight takes three times the median of its kind. Loading goes through the same
# Builds.apply as Dev menu -> Hero -> Build, and is checked (class, level, ranks, talents, stones set).
#   godot --headless --path . --fixed-fps 60 -s tools/tests/builds.gd
extends SceneTree
const Builds := preload("res://data/builds.gd")
const Gyms := preload("res://data/gyms.gd")
var g
var fails: Array[String] = []
var started := false
var queue: Array = []   # [build id, level, "boss"/"pack"]
var cur: Array = []
var foes: Array = []
var t := 0.0
var lost := 0.0
var last_hp := 0
var H := 1.0
var results := {}       # "id@level" -> {"boss": s, "pack": s, "lost_boss": n, "lost_pack": n}
var warm := 0.0
var apart := 0.0


func _initialize() -> void:
	g = load("res://main.tscn").instantiate()
	root.add_child(g)


func check(ok: bool, what: String) -> void:
	if not ok:
		print("FAIL " + what)
		fails.append(what)


func _process(delta: float) -> bool:
	if not started:
		warm += delta
		if warm < 0.3:
			return false
		started = true
		g.load_map("gym_arena", "S")
		g.god_mode = false
		Engine.time_scale = float(Gyms.FIGHT["scale"])
		for lv: int in Builds.LEVELS:
			for id: String in Builds.BUILDS:
				queue.append([id, lv, "boss"])
				queue.append([id, lv, "pack"])
		return false
	if cur.is_empty():
		if queue.is_empty():
			_finish()
			return false
		cur = queue.pop_front()
		_begin()
		return false
	_play(delta)
	return false


# Loads the build (once per build and level, on its boss fight) and sets the fight up.
func _begin() -> void:
	var id: String = cur[0]
	var lv: int = cur[1]
	if cur[2] == "boss":
		var set := Builds.apply(g, id, lv)
		var b: Dictionary = Builds.BUILDS[id]
		check(g.inv.hero_class == b["class"] and g.inv.level == lv, "%s %d: class and level" % [id, lv])
		check(g.talents.spent() == (14 if lv >= 15 else 7) and g.talents.valid(), "%s %d: talents %d, valid" % [id, lv, g.talents.spent()])
		var held := 0
		for slot in g.skills.settings:
			held += g.skills.stones_in(slot).size()
		check(held == set and set >= 1, "%s %d: %d stones set, %d in the sockets" % [id, lv, set, held])
		check(g.skills.marked_id() == b["mark"] or not g.skills.knows(b["mark"]), "%s %d: the marked ability" % [id, lv])
		var s := 0.0
		for k in 400:
			s += float(g.hero_roll(1.0)[0])
		H = s / 400.0
	g.clear_thralls()
	for m: Dictionary in g.monsters:
		if m["alive"]:
			g.mobs.kill_monster(m, false)
	g.monsters.clear()
	g.hero_dead = false
	g.hero_hp = g.max_hp()
	g.hero_mp = g.max_mp()
	g.abilities.clear()
	g.stones.barrier = 0.0
	g.stones.ward_cd = 0.0
	g.since_hit = 99.0
	g.attack_target = null
	foes.clear()
	var F: Dictionary = Gyms.FIGHT
	if cur[2] == "boss":
		foes.append(_foe(Vector2i(1, 0), float(F["boss_hp"]) * H, float(F["boss_bite"]) * H, true))
	else:
		var ring := [Vector2i(1, 0), Vector2i(1, 1), Vector2i(0, 1), Vector2i(-1, 1), Vector2i(-1, 0), Vector2i(-1, -1)]
		for i in int(F["pack_n"]):
			foes.append(_foe(ring[i], float(F["pack_hp"]) * H, float(F["pack_bite"]) * H, false))
	t = 0.0
	lost = 0.0
	last_hp = g.hero_hp


# A fox with hp and a bite of its own (a fox bites 2-5, 3.5 on average; dmg_mult scales it).
func _foe(off: Vector2i, hp: float, bite: float, boss: bool) -> Dictionary:
	var m: Dictionary = g.spawn_monster("fox", g.player + off)
	m["spr"].visible = true
	m["hp"] = roundi(hp)
	m["maxhp"] = roundi(hp)
	m["dmg_mult"] = bite / 3.5
	m["xp_mult"] = 0
	m["elite"] = false
	m["dev"] = true
	m["engaged"] = true
	if boss:
		m["boss"] = true       # no freeze, chill halved; its casts are off
		m["cast_cd"] = 1.0e9
		m["called_cubs"] = true
	return m


func _play(delta: float) -> void:
	t += delta
	if g.hero_hp < last_hp:
		lost += last_hp - g.hero_hp
	last_hp = g.hero_hp
	var id: String = cur[0]
	var key := "%s@%d" % [id, cur[1]]
	var alive: Array = foes.filter(func(m): return m["alive"])
	if g.hero_dead or g.hero_hp <= 0 or alive.is_empty() or t > float(Gyms.FIGHT["limit"]):
		var r: Dictionary = results.get(key, {})
		r[cur[2]] = t
		r["lost_" + cur[2]] = lost / float(g.max_hp())
		results[key] = r
		check(not g.hero_dead and g.hero_hp > 0, "%s %d died in the %s fight" % [id, cur[1], cur[2]])
		if not alive.is_empty() and not g.hero_dead:
			check(false, "%s %d: the %s fight stalled (%d foes left)" % [id, cur[1], cur[2], alive.size()])
		cur = []
		return
	alive.sort_custom(func(a, b): return Vector2(a["pos"] - g.player).length() < Vector2(b["pos"] - g.player).length())
	g.attack_target = alive[0]
	if g.cheb(alive[0]["pos"] - g.player) > 1:   # shut out by the crew: step in beside it (a bot has no patience)
		apart += delta
		if apart > 2.0:
			apart = 0.0
			for d: Vector2i in [Vector2i(-1, 0), Vector2i(0, -1), Vector2i(1, 0), Vector2i(0, 1), Vector2i(-1, -1), Vector2i(1, 1), Vector2i(1, -1), Vector2i(-1, 1)]:
				if g.tile_free(alive[0]["pos"] + d):
					g.player = alive[0]["pos"] + d
					g.draw_grid = Vector2(g.player)
					g.target = g.player
					g.moving = false
					break
	else:
		apart = 0.0
	if g.cast_t <= 0.0:
		for ab: String in Builds.BUILDS[id]["prio"]:
			if ab == "bind_drowned" and g.crew.up():
				continue    # T139b: while he is up the ring is his pool (movement): the bot leaves it, as balance.py does
			if g.skills.knows(ab) and g.abilities.can_use(ab) and g.hero_mp >= g.abilities.mana_cost(ab) and g.use_ability(ab):
				break


func _finish() -> void:
	Engine.time_scale = 1.0
	var names: Array = []
	for lv: int in Builds.LEVELS:
		var bs := []
		var ps := []
		for id: String in Builds.BUILDS:
			bs.append(float(results["%s@%d" % [id, lv]]["boss"]))
			ps.append(float(results["%s@%d" % [id, lv]]["pack"]))
		bs.sort()
		ps.sort()
		var mb: float = bs[bs.size() / 2]
		var mp: float = ps[ps.size() / 2]
		print("Level %d (median boss %.1f s, pack %.1f s)" % [lv, mb, mp])
		print("%-13s %7s %7s %9s %9s" % ["Build", "Boss s", "Pack s", "Lost boss", "Lost pack"])
		for id: String in Builds.BUILDS:
			var r: Dictionary = results["%s@%d" % [id, lv]]
			print("%-13s %7.1f %7.1f %8.0f%% %8.0f%%" % [Builds.BUILDS[id]["name"], r["boss"], r["pack"], 100.0 * r["lost_boss"], 100.0 * r["lost_pack"]])
			check(float(r["boss"]) < 3.0 * mb, "%s %d: the boss fight took three times the median" % [id, lv])
			check(float(r["pack"]) < 3.0 * mp, "%s %d: the pack fight took three times the median" % [id, lv])
	g.skills.forget()
	g.talents.reset()
	g.inv.clear_bag()
	g.inv.level = 1
	g.inv.xp = 0
	g.inv.hero_class = ""
	g.inv.save()
	print("PASS builds" if fails.is_empty() else "FAIL builds: %s" % [fails])
	quit(0 if fails.is_empty() else 1)
