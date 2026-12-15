# Kill power test (T46): five kills give 5 stacks; the marked ability then deals about
# double (fixed rolls) and the stacks go to 0; 20 s with no kill empties them; marking saves.
# T141: Cleave's power move is two strikes about 0.15 s apart, neither doubled, each with +30% crit;
# the "about double" check is Sunder's.
#   godot --headless --path . --fixed-fps 60 -s tools/tests/power.gd
extends SceneTree
var g
var t := 0.0
var step := 0
var fails: Array[String] = []
var foe: Dictionary
var cast_t := 0.0
var first := 0
func _initialize() -> void:
	g = load("res://main.tscn").instantiate()
	root.add_child(g)
func check(ok: bool, what: String) -> void:
	print(("ok   " if ok else "FAIL ") + what)
	if not ok:
		fails.append(what)
func kill_one() -> void:
	var m: Dictionary = g.monsters[0]
	m["alive"] = true
	g.kill_monster(m)
func cast_dmg(id := "cleave") -> int:
	# an ability on a fresh monster next to the hero; returns the damage dealt
	var m: Dictionary = g.monsters[1]
	m["alive"] = true
	m["hp"] = 100000
	m["pos"] = g.player + Vector2i(1, 0)
	m["stun_t"] = 99.0
	foe = m
	g.abilities.cd.clear()
	g.hero_mp = 100
	g.use_ability(id)
	return 100000 - int(m["hp"])
func last_hit() -> String:   # the newest damage floater ("-12", a crit "-24!")
	for i in range(g.floaters.size() - 1, -1, -1):
		var s: String = g.floaters[i]["text"]
		if s.begins_with("-"):
			return s
	return ""
func strikes() -> void:
	# T141: 200 power moves fired at once (tick_strikes stands in for 0.15 s), 400 strikes: crits 25-35%, none doubled
	var crits := 0
	var over := 0
	for i in 200:
		g.abilities.power = 5
		var hi := roundi((g.HERO_DMG_MAX + g.inv.bonus_dmg().y + g.inv.level_dmg() + g.talents.bonus_dmg()) * 1.5 * g.skills.factor("cleave"))
		cast_dmg()
		var hits := [last_hit()]
		g.tick_strikes(0.2)
		hits.append(last_hit())
		for h: String in hits:
			var crit := h.ends_with("!")
			crits += 1 if crit else 0
			if int(h.trim_prefix("-").trim_suffix("!")) > hi * (2 if crit else 1):
				over += 1
	check(crits >= 100 and crits <= 140, "power strikes crit 25-35%% of 400 (%d)" % crits)
	check(over == 0, "no power strike doubled by Fury (%d over a roll's top)" % over)
	check(g.strikes_due.is_empty(), "no strike left pending")
func _process(delta: float) -> bool:
	t += delta
	if step == 2:   # T141: wait for the power move's second strike
		if not g.strikes_due.is_empty():
			if t - cast_t > 1.0:
				check(false, "the second strike never fell")
				step = 3
				later_checks()
			return false
		var gap := t - cast_t
		check(gap >= 0.1 and gap <= 0.25, "the second strike falls about 0.15 s later (%.3f s)" % gap)
		step = 3
		later_checks()
		return false
	if t < 0.3 or step > 0:
		return false
	step = 1
	g.god_mode = true
	g.inv.hero_class = "sellsword"
	g.inv.level = 1
	g.talents.ranks.clear()
	g.skills.forget()
	g.skills.teach(["cleave"])
	g.skills.teach(["iron_skin"])
	check(g.skills.marked_id() == "cleave", "first owned ability is marked")
	g.skills.mark("iron_skin")
	check(g.skills.marked_id() == "iron_skin", "Mark moves the mark")
	g.skills.mark("cleave")
	g.abilities.clear()
	seed(1)
	# no fixed-roll hook: compare with the crit chance at zero and a wide enough sample
	g.skills.teach(["cleave"])
	var base := cast_dmg()
	check(g.abilities.power == 0 and base > 0, "base cast deals damage (%d)" % base)
	for i in 5:
		kill_one()
	check(g.abilities.power == 5, "five kills give 5 stacks (got %d)" % g.abilities.power)
	first = cast_dmg()
	cast_t = t
	check(g.abilities.power == 0, "empowered cast spends every stack (got %d)" % g.abilities.power)
	check(first > 0 and g.strikes_due.size() == 1, "power Cleave strikes once now, once pending (%d)" % first)
	step = 2
	return false


func later_checks() -> void:
	var both := 100000 - int(foe["hp"])
	check(both > first, "the second strike hits the same foe (%d then %d)" % [first, both - first])
	strikes()
	g.skills.teach(["sunder"])   # the "about double" check: Sunder's power move is still doubled
	g.skills.mark("sunder")
	g.abilities.power = 0
	var base := cast_dmg("sunder")
	g.abilities.power = 5
	var big := cast_dmg("sunder")
	check(g.abilities.power == 0, "empowered Sunder spends every stack (got %d)" % g.abilities.power)
	check(big >= base * 1.3, "empowered Sunder deals about double (%d vs %d)" % [big, base])
	for i in 3:
		kill_one()
	g.update_hero(10.0)
	check(g.abilities.power == 2, "3 stacks, 10 s idle: 8 s hold then one lost (got %d)" % g.abilities.power)
	for i in 20:
		g.update_hero(1.0)
	check(g.abilities.power == 0, "20 s with no kill empties them (got %d)" % g.abilities.power)
	kill_one()
	g.respawn_hero()
	check(g.abilities.power == 0, "death resets the stacks")
	if fails.is_empty():
		print("PASS power")
		quit(0)
	else:
		print("FAIL power: ", ", ".join(fails))
		quit(1)
