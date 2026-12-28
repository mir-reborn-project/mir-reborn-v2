# How hard a boss is, by the hero's gear (owner, 2026-12-27: "playable but hard with a blue weapon"; GEAR.md, "How hard the bosses
# are"). A bot fights the boss alone on gym_arena's floor; it stands still, dodges nothing and drinks nothing, so a boss it beats is
# too easy. CASE=<kind>,<level>,<strike|build>: only the Strike, or the build's abilities, talents and stones (data/builds.gd).
#   CASE=hollow_mother,12,build XDG_DATA_HOME=<a folder of its own> godot --headless --path . --fixed-fps 60 -s "$PWD/tools/boss_try.gd"
# WEAPONS=dens_fang,hollow_bell (T198): instead of the four gears, those weapons in turn, each with the best armour and ring.
# About a minute a case; run several side by side, each with its own XDG_DATA_HOME (they save).
extends SceneTree
const Builds := preload("res://data/builds.gd")
var gears := {"none": ["", "", ""], "white": ["bronze_blade", "padded_tunic", "copper_band"], "blue": ["ashwood_sabre", "studded_leather", "mending_ring"], "orange": ["dens_fang", "emberhide_vest", "cinder_ring"]}
var g
var started := false
var warm := 0.0
var queue: Array = []
var cur: Array = []
var boss = null
var t := 0.0
var lost := 0.0
var last_hp := 0
var out := {}
func _initialize() -> void:
	g = load("res://main.tscn").instantiate()
	root.add_child(g)
func _process(delta: float) -> bool:
	if not started:
		warm += delta
		if warm < 0.3:
			return false
		started = true
		g.load_map("gym_arena", "S")
		g.god_mode = false
		Engine.time_scale = 2.0
		var a := OS.get_environment("CASE").split(",")   # kind, level, mode
		if OS.get_environment("WEAPONS") != "":
			gears.clear()
			for w: String in OS.get_environment("WEAPONS").split(","):
				gears[w] = [w, "emberhide_vest", "cinder_ring"]
		for id: String in ["reaper", "sniper", "tidewarden"]:
			for gear: String in gears:
				for k in 4:
					queue.append([id, int(a[1]), gear, a[0], a[2]])
		return false
	if cur.is_empty():
		if queue.is_empty():
			for k: String in out:
				var r: Array = out[k]
				var s := 0.0
				var l := 0.0
				var d := 0
				for x: Array in r:
					s += x[0]; l += x[1]; d += int(x[2])
				print("RES %-44s %5.1f s  lost %4.0f%% of health  died %d of %d" % [k, s / r.size(), 100.0 * l / r.size(), d, r.size()])
			quit(0)
			return false
		cur = queue.pop_front()
		_begin()
		return false
	t += delta
	if g.hero_hp < last_hp:
		lost += last_hp - g.hero_hp
	last_hp = g.hero_hp
	if g.hero_dead or g.hero_hp <= 0 or not boss["alive"] or t > 200.0:
		var key := "%s L%d %s %s %s" % [cur[3], cur[1], cur[4], cur[0], cur[2]]
		if not out.has(key):
			out[key] = []
		out[key].append([t, lost / float(g.max_hp()), g.hero_dead or g.hero_hp <= 0])
		cur = []
		return false
	g.attack_target = boss
	if cur[4] == "build" and g.cast_t <= 0.0:
		for ab: String in Builds.BUILDS[cur[0]]["prio"]:
			if ab == "bind_drowned" and g.crew.up():
				continue
			if g.skills.knows(ab) and g.abilities.can_use(ab) and g.hero_mp >= g.abilities.mana_cost(ab) and g.use_ability(ab):
				break
	return false
func _begin() -> void:
	Builds.apply(g, cur[0], cur[1])
	var gear: Array = gears[cur[2]]
	g.inv.equipped = {"weapon": gear[0], "armour": gear[1], "ring": gear[2]}
	if cur[4] == "strike":
		g.skills.settings.clear()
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
	g.since_hit = 99.0
	boss = g.spawn_monster(cur[3], g.player + Vector2i(1, 0))
	boss["spr"].visible = true
	boss["engaged"] = true
	boss["dev"] = true
	t = 0.0
	lost = 0.0
	last_hp = g.hero_hp
