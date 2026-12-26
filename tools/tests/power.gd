# Kill power test (T46): five kills give 5 stacks; the marked ability then deals about
# double (fixed rolls) and the stacks go to 0; 20 s with no kill empties them; marking saves.
# T141: Cleave's power move is two strikes about 0.5 s apart, neither doubled, each with +30% crit;
# the "about double" check is Sunder's.
# T160: the trail he leaves as he walks while it is ready (trail_checks).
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
	g.mobs.kill_monster(m)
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
	use_now(id)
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
		g.land_blows()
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
	use_now("cleave")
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
	g.land_blows()   # the second swing's blade is still on its way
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
	await trail_checks()
	if fails.is_empty():
		print("PASS power")
		quit(0)
	else:
		print("FAIL power: ", ", ".join(fails))
		quit(1)


# T160: the trail, walked for real (each await is a frame at --fixed-fps 60): about a mark a tile while the power move is
# ready, none at four stacks, while he stands, across a jump or once it is spent; at most 10 prints and 3 arcs at
# once; light in the class's ramp, soot and brine in none; gone within 3 s and on a map load.
var most_prints := 0
var most_arcs := 0
func frames(secs: float) -> void:
	for i in roundi(secs * 60.0):
		await process_frame
		most_prints = maxi(most_prints, g.fx.prints.size())
		most_arcs = maxi(most_arcs, g.fx.arcs.size())
func walk(step: Vector2i, tiles: int, stacks: int) -> int:   # walks there; the marks laid on the way
	var laid: int = g.fx.trail_laid
	var to: Vector2i = g.player + step * tiles
	g.abilities.power = stacks
	g.abilities.power_idle = 0.0
	g.attack_target = null
	g.target = to
	for i in 60 * 3:
		await frames(1.0 / 60.0)
		if g.player == to and not g.moving:
			break
	check(g.player == to, "he walks %d tiles (%s, %s)" % [tiles, g.player, to])
	return g.fx.trail_laid - laid
func clear_line(tiles: int) -> Vector2i:   # the start of a free line of tiles along +x, room on both sides
	for r in 30:
		for y in range(-r, r + 1):
			for x in range(-r, r + 1):
				var ok := true
				for k in range(-1, tiles + 2):
					for side in range(-1, 2):
						ok = ok and maxi(absi(x), absi(y)) == r and g.tile_free(g.player + Vector2i(x + k, y + side))
				if ok:
					return g.player + Vector2i(x, y)
	return g.player
func wrong_colour(p: String) -> int:   # trail parts not in their colours
	var bad := 0
	for s: Sprite2D in g.fx.trail_lit.find_children("*", "Sprite2D", true, false):
		bad += 0 if s.material == g.fx.power_mats[p] else 1
	for s: Sprite2D in g.fx.trail_dark.find_children("*", "Sprite2D", true, false):
		bad += 0 if s.material == null else 1
	return bad
func trail_checks() -> void:
	g.load_map("warrens", "S")   # no townsfolk to walk round
	for m: Dictionary in g.monsters.duplicate():
		g.mobs.kill_monster(m, false)
	await frames(1.0)
	for c: Array in [["sellsword", "cleave", "fury"], ["ashcaller", "firebolt", "cinders"], ["saltbinder", "salt_charm", "tithe"]]:
		g.inv.hero_class = c[0]
		g.talents.ranks.clear()
		g.skills.forget()
		g.skills.teach([c[1]])
		g.skills.mark(c[1])
		g.abilities.clear()
		var at := clear_line(6)
		g.halt_hero()
		g.player = at
		g.target = at
		g.draw_grid = Vector2(at)
		var on := Vector2i(1, 0)
		var n: int = await walk(on, 6, 4)
		check(n == 0, "%s: no trail at four stacks (%d)" % [c[0], n])
		most_prints = 0
		most_arcs = 0
		n = await walk(-on, 6, 5)
		var want := 3 if c[0] == "sellsword" else 6
		check(absi(n - want) <= 1, "%s: about %d marks in 6 tiles (%d)" % [c[0], want, n])
		var parts: int = g.fx.trail_lit.get_child_count()
		check(parts > 0 and wrong_colour(c[2]) == 0, "%s: light in the %s ramp, the rest in none (%d wrong of %d)" % [c[0], c[2], wrong_colour(c[2]), parts])
		check(g.fx.trail_dark.get_child_count() > 0, "%s: soot, brine or the lightning's own dark under it" % c[0])
		check((most_prints > 0) == (c[0] != "sellsword"), "%s: prints, none for lightning (%d)" % [c[0], most_prints])
		await walk(on, 6, 5)
		await walk(-on, 6, 5)
		check(most_prints <= 10 and most_arcs <= 3, "%s: at most 10 prints and 3 arcs at once (%d, %d)" % [c[0], most_prints, most_arcs])
		var laid: int = g.fx.trail_laid
		await frames(2.0)
		check(g.fx.trail_laid == laid, "%s: none laid while he stands" % c[0])
		g.step_to(g.player + on * 4)
		await frames(0.4)
		check(g.fx.trail_laid == laid, "%s: none across a jump" % c[0])
		await walk(on, 2, 5)
		var foe_: Dictionary = g.spawn_monster("fox", g.player + Vector2i(0, 1), false, false, false, 0.0)
		foe_["hp"] = 100000
		foe_["stun_t"] = 99.0
		g.attack_target = foe_
		g.abilities.cd.clear()
		g.hero_mp = 100
		check(g.use_ability(c[1]) and g.abilities.power == 0, "%s: the power move cast" % c[0])
		g.mobs.kill_monster(foe_, false)
		laid = g.fx.trail_laid
		await frames(0.8)
		n = await walk(-on, 4, g.abilities.power)
		check(n == 0 and g.fx.trail_laid == laid, "%s: no new marks once it is spent (%d)" % [c[0], n])
		await frames(1.4)
		var left: int = g.fx.trail_lit.get_child_count() + g.fx.trail_dark.get_child_count()
		check(left == 0, "%s: the old ones gone within 3 s (%d left)" % [c[0], left])
	await walk(Vector2i(1, 0), 3, 5)
	check(g.fx.prints.size() > 0, "a trail to clear (%d prints)" % g.fx.prints.size())
	g.load_map("warrens", "S")
	await frames(0.5)
	check(g.fx.trail_lit.get_child_count() + g.fx.trail_dark.get_child_count() == 0 and g.fx.prints.is_empty() and g.fx.arcs.is_empty(), "a map load clears the trail")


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
	use_now("salt_charm")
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
		g.mobs.kill_monster(m, false)
	for a: Array in away:
		a[0]["pos"] = a[1]
	g.talents.ranks.clear()


# The ability used and its blows landed at once (they wait for their effect to reach the foe: blow.gd).
func use_now(id: String) -> bool:
	var used: bool = g.use_ability(id)
	g.land_blows()
	return used
