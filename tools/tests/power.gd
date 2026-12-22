# Kill power test (T46): five kills give 5 stacks; the marked ability then deals about
# double (fixed rolls) and the stacks go to 0; 20 s with no kill empties them; marking saves.
# T141: Cleave's power move is two strikes about 0.5 s apart, neither doubled, each with +30% crit;
# the "about double" check is Sunder's.
# T152: Salt Charm's power move is still doubled and strikes its target and every other foe within 10 tiles once.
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
	# T141: 200 power moves fired at once (tick_strikes stands in for 0.5 s), 400 strikes: crits 25-35%, none doubled
	var crits := 0
	var over := 0
	for i in 200:
		g.abilities.power = 5
		var hi: int = roundi((g.HERO_DMG_MAX + g.inv.bonus_dmg().y + g.inv.level_dmg() + g.talents.bonus_dmg()) * 1.5 * g.skills.factor("cleave"))
		cast_dmg()
		var hits := [last_hit()]
		g.tick_strikes(0.6)
		hits.append(last_hit())
		for h: String in hits:
			var crit := h.ends_with("!")
			crits += 1 if crit else 0
			if int(h.trim_prefix("-").trim_suffix("!")) > hi * (2 if crit else 1):
				over += 1
	check(crits >= 100 and crits <= 140, "power strikes crit 25-35%% of 400 (%d)" % crits)
	check(over == 0, "no power strike doubled by Fury (%d over a roll's top)" % over)
	check(g.strikes_due.is_empty(), "no strike left pending")
# Owner, 2026-12-18: "Always swing twice, just for show": a power Cleave that kills the only foe it strikes still
# swings again (the Attack clip starts over) when its second strike falls.
func swing_on_dead() -> void:
	var m: Dictionary = g.monsters[1]
	m["alive"] = true
	m["hp"] = 1
	m["pos"] = g.player + Vector2i(1, 0)
	m["stun_t"] = 99.0
	g.abilities.cd.clear()
	g.abilities.power = 5
	g.hero_mp = 100
	g.use_ability("cleave")
	var dead: bool = not m["alive"]
	g.cast_t = 0.0   # the first swing's clip over
	g.tick_strikes(0.6)
	check(dead and g.cast_clip == "Attack" and g.cast_t > 0.5 and g.strikes_due.is_empty(),
		"a power Cleave that killed its foe still swings twice (dead %s, %s, %.2f s of the clip left)" % [dead, g.cast_clip, g.cast_t])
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
		check(gap >= 0.4 and gap <= 0.65, "the second strike falls about 0.5 s later (%.3f s)" % gap)
		# owner, 2026-12-18: the second strike is a second swing (the Attack clip starts again, 19 frames at 30 fps)
		check(g.cast_clip == "Attack" and g.cast_t > 0.5, "the second strike swings again (%s, %.2f s of the clip left)" % [g.cast_clip, g.cast_t])
		step = 3
		later_checks()
		return false
	if t < 0.3 or step > 0:
		return false
	step = 1
	for k in 2 - g.monsters.size():     # two foes of its own where the spawn lists leave the start clear (T129b moved one off)
		g.spawn_monster("fox", g.player + Vector2i(2 + k, 2))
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


# T159: the ready aura. None at four stacks; at five the ghost wears the class's ramp; gone within 0.3 s of the power
# move, a stack lost and a map loaded; hidden while the hero is (Cinder Step's ash).
func aura_step(secs: float) -> void:
	for i in roundi(secs * 60.0):
		g.fx.tick(1.0 / 60.0)
func aura_checks() -> void:
	var cases := [["sellsword", "cleave", "fury"], ["ashcaller", "firebolt", "cinders"], ["saltbinder", "salt_charm", "tithe"]]
	for c: Array in cases:
		g.inv.hero_class = c[0]
		g.talents.ranks.clear()
		g.skills.forget()
		g.skills.teach([c[1]])
		g.skills.mark(c[1])
		g.abilities.clear()
		g.abilities.power = 4
		aura_step(0.3)
		check(g.fx.aura.is_empty(), "%s: no aura at four stacks" % c[0])
		g.abilities.power = 5
		aura_step(0.1)
		var mat: ShaderMaterial = null if g.fx.aura.is_empty() else (g.fx.aura["ghost"] as Sprite2D).material
		check(mat != null and mat.get_shader_parameter("c1") == g.fx.POWER[c[2]]["cols"][1], "%s: at five the aura in the %s ramp" % [c[0], c[2]])
		g.hero.self_modulate.a = 0.0
		aura_step(0.05)
		check(not g.fx.aura.is_empty() and not (g.fx.aura["ghost"] as Sprite2D).visible, "%s: hidden while he is" % c[0])
		g.hero.self_modulate.a = 1.0
		cast_dmg(c[1])
		aura_step(0.3)
		check(g.fx.aura.is_empty(), "%s: gone once the power move is cast" % c[0])
		g.abilities.power = 5
		aura_step(0.1)
		g.abilities.power_idle = g.abilities.POWER_HOLD
		g.abilities.tick(0.01)
		aura_step(0.3)
		check(g.abilities.power == 4 and g.fx.aura.is_empty(), "%s: gone when a stack is lost" % c[0])
		g.strikes_due.clear()
	g.abilities.power = 5
	aura_step(0.1)
	g.load_map("saltmere", "S")
	aura_step(0.3)
	check(g.fx.aura.is_empty(), "gone on a map load")


func later_checks() -> void:
	var both := 100000 - int(foe["hp"])
	check(both > first, "the second strike hits the same foe (%d then %d)" % [first, both - first])
	strikes()
	swing_on_dead()
	g.skills.teach(["sunder"])   # the "about double" check: Sunder's power move is still doubled
	g.skills.mark("sunder")
	g.abilities.power = 0
	seed(46)       # the same roll for both casts: two rolls of 4-8 can hide a doubling (30 after 24)
	var base := cast_dmg("sunder")
	g.abilities.power = 5
	seed(46)
	var big := cast_dmg("sunder")
	check(g.abilities.power == 0, "empowered Sunder spends every stack (got %d)" % g.abilities.power)
	check(big >= base * 1.3, "empowered Sunder deals about double (%d vs %d)" % [big, base])
	charm_checks()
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
	aura_checks()
	if fails.is_empty():
		print("PASS power")
		quit(0)
	else:
		print("FAIL power: ", ", ".join(fails))
		quit(1)


# T152: foes 2, 6, 9 and 11 tiles away (every other monster moved off for the cast). A normal charm strikes the
# nearest only; the power move strikes the first three once each for about double a normal charm's hit and not
# the fourth, spending the stacks, the mana and the banner once. With Salt Shards each foe within 10 is struck once.
func struck_at(m: Dictionary, from: int) -> int:   # damage floaters over m since floater `from`
	var at: Vector2 = g.grid_to_screen(Vector2(m["pos"])) + Vector2(0, -100)
	var k := 0
	for i in range(from, g.floaters.size()):
		if (g.floaters[i]["text"] as String).begins_with("-") and (g.floaters[i]["pos"] as Vector2).is_equal_approx(at):
			k += 1
	return k
func charm_cast(foes: Array, stacks: int) -> Array:   # [damage to each foe, floaters over each]
	for m: Dictionary in foes:
		m["hp"] = 100000
	g.abilities.cd.clear()
	g.abilities.power = stacks
	g.hero_mp = 100
	g.attack_target = null
	var f0: int = g.floaters.size()
	g.use_ability("salt_charm")
	return [foes.map(func(m): return 100000 - int(m["hp"])), foes.map(func(m): return struck_at(m, f0)), f0]
func charm_checks() -> void:
	g.inv.hero_class = "saltbinder"
	g.talents.ranks.clear()
	g.skills.forget()
	g.skills.teach(["salt_charm"])
	g.skills.mark("salt_charm")
	var away := []   # [monster, its tile] (a dict can't key a dict whose pos changes)
	for m: Dictionary in g.monsters:
		away.append([m, m["pos"]])
		m["pos"] = g.player + Vector2i(80, 80)
	var foes := []
	for off: Vector2i in [Vector2i(2, 0), Vector2i(1, 6), Vector2i(-9, 3), Vector2i(0, 11)]:
		var m: Dictionary = g.spawn_monster("skeleton", g.player + off, false, false, false, 0.0)
		m["stun_t"] = 99.0
		foes.append(m)
	var normal := 0.0
	for i in 20:
		var c := charm_cast(foes, 0)
		normal += c[0][0] / 20.0
		if i == 0:
			check(c[0][0] > 0 and c[0][1] == 0 and c[0][2] == 0 and c[0][3] == 0, "a normal charm strikes the nearest foe only (%s)" % [c[0]])
	var mult: float = g.talents.charm_mult() * g.skills.factor("salt_charm")
	var bd: Vector2i = g.inv.bonus_dmg()
	var add: int = g.inv.level_dmg() + g.talents.bonus_dmg()
	var lo: int = roundi((g.HERO_DMG_MIN + bd.x + add) * mult * 2.0)
	var hi: int = roundi((g.HERO_DMG_MAX + bd.y + add) * mult * 2.0) * 2
	var tithes: int = g.floaters.filter(func(f): return f["text"] == "Tithe!").size()
	var c := charm_cast(foes, 5)
	var dealt: Array = c[0]
	var ok := true
	for k in 3:
		ok = ok and int(dealt[k]) >= lo and int(dealt[k]) <= hi and int(c[1][k]) == 1
	check(ok, "the power move strikes the foes 2, 6 and 9 away once each, doubled (%s, %s, %d-%d)" % [dealt, c[1], lo, hi])
	var mean := (int(dealt[0]) + int(dealt[1]) + int(dealt[2])) / 3.0
	check(mean >= normal * 1.3, "about double a normal charm's hit (%.1f vs %.1f)" % [mean, normal])
	check(int(dealt[3]) == 0 and int(c[1][3]) == 0, "not the foe 11 away (%d)" % int(dealt[3]))
	check(g.abilities.power == 0 and g.hero_mp == 95, "the stacks and the mana spent once (%d, %d)" % [g.abilities.power, g.hero_mp])
	check(g.floaters.filter(func(f): return f["text"] == "Tithe!").size() == tithes + 1, "one Tithe! banner")
	g.talents.ranks["salt_shards"] = 1
	var beside: Dictionary = g.spawn_monster("skeleton", g.player + Vector2i(3, 0), false, false, false, 0.0)
	beside["stun_t"] = 99.0
	foes.append(beside)
	c = charm_cast(foes, 5)
	check(c[1] == [1, 1, 1, 0, 1] and int(c[0][4]) >= lo, "with Salt Shards each foe within 10 struck once, at the full charm (%s, %s)" % [c[1], c[0]])
	for m: Dictionary in foes:
		g.kill_monster(m, false)
	for a: Array in away:
		a[0]["pos"] = a[1]
	g.talents.ranks.clear()
