# Class kits (T48): each class sees only its trees, another class's ranks are refunded
# on load, Shoulder Rush dashes to a fox 3 tiles away and stuns it (a stunned monster
# does not move), basic-attack damage and HP come from the class.
#   godot --headless --path . --fixed-fps 60 -s tools/tests/classes.gd
extends SceneTree
var g
var t := 0.0
var step := 0
var fails: Array[String] = []
func _initialize() -> void:
	g = load("res://main.tscn").instantiate()
	root.add_child(g)
func check(ok: bool, what: String) -> void:
	print(("ok   " if ok else "FAIL ") + what)
	if not ok:
		fails.append(what)
func ids(trees: Array) -> Array:
	return trees.map(func(x): return x["id"])
func _process(delta: float) -> bool:
	t += delta
	if t < 0.3 or step > 0:
		return false
	step = 1
	var inv = g.inv
	var tal = g.talents
	inv.hero_class = "sellsword"
	check(ids(tal.trees()) == ["blade", "bulwark", "vanguard"], "Sellsword sees Blade, Bulwark, Vanguard: %s" % [ids(tal.trees())])
	inv.hero_class = "ashcaller"
	check(ids(tal.trees()) == ["ember", "flame", "ward"], "Ashcaller sees Ember, Flame, Ward: %s" % [ids(tal.trees())])
	check(g.max_hp() == 55 + inv.level_hp() + inv.bonus_hp() + tal.bonus_hp(), "Ashcaller base HP 55")
	check(is_equal_approx(float(g.class_data()["dmg_mult"]), 0.6), "Ashcaller basic attacks are weaker")
	# ranks in another class's trees are refunded on load
	inv.hero_class = "sellsword"
	tal.ranks = {"cleave": 1, "firebolt": 1, "kindling": 2}
	tal.marked = "firebolt"
	tal.save()
	tal.ranks = {}
	tal.load_save(10)
	check(tal.rank("cleave") == 1 and tal.rank("firebolt") == 0 and tal.rank("kindling") == 0, "Ember ranks refunded for a Sellsword")
	check(tal.available(10) == 8, "points back: %d" % tal.available(10))
	tal.reset()
	# Shoulder Rush
	inv.hero_class = "sellsword"
	tal.ranks = {"shoulder_rush": 1}
	tal.changed.emit()
	g.abilities.clear()
	g.hero_dead = false
	g.hero_mp = 30
	var spot: Vector2i = g.player
	var fox: Dictionary = {}
	for dy in range(-3, 4):
		for dx in range(-3, 4):
			var p: Vector2i = g.player + Vector2i(dx, dy)
			if fox.is_empty() and maxi(absi(dx), absi(dy)) == 3 and g.tile_free(p):
				fox = g.spawn_monster("fox", p)
	check(not fox.is_empty(), "spawned a fox in line")
	fox["hp"] = 100000
	fox["engaged"] = false
	var fpos: Vector2i = fox["pos"]
	g.attack_target = fox
	var hp0: int = fox["hp"]
	var used: bool = g.use_ability("shoulder_rush")
	check(used, "Shoulder Rush used on a fox %d tiles away" % g.cheb(fpos - spot))
	check(fox["hp"] < hp0, "the fox was struck")
	check(g.cheb(g.player - fpos) == 1, "hero landed next to the fox")
	check(float(fox["stun_t"]) > 0.9, "the fox is stunned")
	check(g.hero_mp == 24, "Shoulder Rush cost 6 mana (mp %d)" % g.hero_mp)
	var before: Vector2i = fox["pos"]
	for i in 30:
		g.update_monsters(0.1)
	check(fox["pos"] == before or float(fox["stun_t"]) <= 0.0, "a stunned fox does not move")
	# Too far: refused, nothing spent
	g.abilities.clear()
	g.player = fpos + Vector2i(0, 7) if g.tile_free(fpos + Vector2i(0, 7)) else g.player
	if g.cheb(g.player - fpos) > 4:
		g.hero_mp = 30
		g.attack_target = null
		check(not g.use_ability("shoulder_rush") and g.hero_mp == 30, "no foe within 4 tiles: refused, no mana spent")
	# T49 Ashcaller: Flashfire, Ash Ward, Burning Ward
	inv.hero_class = "ashcaller"
	check(ids(tal.trees()) == ["ember", "flame", "ward"], "Ashcaller sees Ember, Flame, Ward: %s" % [ids(tal.trees())])
	tal.ranks = {"flashfire": 1, "ash_ward": 1, "burning_ward": 1}
	tal.changed.emit()
	g.abilities.clear()
	g.hero_dead = false
	g.player = spot
	var near: Array = []
	var far: Dictionary = {}
	for dy in range(-5, 6):
		for dx in range(-5, 6):
			var p: Vector2i = spot + Vector2i(dx, dy)
			var d := maxi(absi(dx), absi(dy))
			if not g.tile_free(p):
				continue
			if d == 2 and near.size() < 2:
				near.append(g.spawn_monster("fox", p))
			elif d == 4 and far.is_empty():
				far = g.spawn_monster("fox", p)
	check(near.size() == 2 and not far.is_empty(), "spawned two foxes at 2 tiles and one at 4")
	for m in near + [far]:
		m["hp"] = 100000
		m["engaged"] = false
	g.hero_mp = 30
	var h0: Array = [near[0]["hp"], near[1]["hp"], far["hp"]]
	check(g.use_ability("flashfire"), "Flashfire used")
	check(near[0]["hp"] < h0[0] and near[1]["hp"] < h0[1], "Flashfire hit both foxes within 2 tiles")
	check(far["hp"] == h0[2], "Flashfire spared the fox 4 tiles away")
	check(g.hero_mp == 18, "Flashfire cost 12 mana (mp %d)" % g.hero_mp)
	# Ash Ward halves a hit and spends mana
	g.hero_mp = 30
	check(g.use_ability("ash_ward"), "Ash Ward used")
	check(g.hero_mp == 20, "Ash Ward cost 10 mana")
	g.god_mode = false
	g.hero_hp = 50
	g.damage_hero(10, Color.WHITE)
	check(g.hero_hp == 45 and g.hero_mp == 10, "Ash Ward: 10 hit = 5 hp, 10 mana (hp %d, mp %d)" % [g.hero_hp, g.hero_mp])
	# Burning Ward: a biting monster takes 6 fire
	var biter: Dictionary = near[0]
	biter["pos"] = g.player + Vector2i(1, 0)
	biter["hp"] = 1000
	g.monster_bite(biter)
	check(biter["hp"] <= 994, "Burning Ward burned the biter (hp %d)" % biter["hp"])
	# mana runs dry: the hit lands in full beyond what mana can pay
	g.hero_mp = 0
	g.hero_hp = 50
	g.damage_hero(10, Color.WHITE)
	check(g.hero_hp == 40, "no mana: full hit")
	# the old Firebolt still works
	tal.ranks = {"firebolt": 1}
	tal.changed.emit()
	g.abilities.clear()
	g.hero_mp = 30
	g.attack_target = near[1]
	var fh: int = near[1]["hp"]
	check(g.use_ability("firebolt") and near[1]["hp"] < fh, "Firebolt still strikes its target")
	tal.reset()
	# T50 Saltbinder: Salt Charm, Marsh Rot, Brine Mend, Salt Circle
	inv.hero_class = "saltbinder"
	check(ids(tal.trees()) == ["charms", "mending", "binding"], "Saltbinder sees Charms, Mending, Binding: %s" % [ids(tal.trees())])
	tal.ranks = {"salt_charm": 1, "marsh_rot": 1, "brine_mend": 1, "salt_circle": 1}
	tal.changed.emit()
	g.abilities.clear()
	g.hero_dead = false
	g.god_mode = false
	g.player = spot
	var cf: Dictionary = {}
	for dy in range(-6, 7):
		for dx in range(-6, 7):
			var p: Vector2i = spot + Vector2i(dx, dy)
			if cf.is_empty() and maxi(absi(dx), absi(dy)) == 6 and g.tile_free(p):
				cf = g.spawn_monster("fox", p)
	check(not cf.is_empty(), "spawned a fox 6 tiles away")
	cf["hp"] = 100000
	cf["engaged"] = false
	g.attack_target = cf
	g.hero_mp = 30
	var ch0: int = cf["hp"]
	check(g.use_ability("salt_charm"), "Salt Charm used at 6 tiles")
	check(cf["hp"] < ch0 and g.hero_mp == 25, "the charm hit and cost 5 mana (mp %d)" % g.hero_mp)
	var hit: int = ch0 - cf["hp"]
	check(float(cf["rot_t"]) > 3.9, "the foe rots")
	var total: float = float(cf["rot_dps"]) * 4.0
	check(absf(total - hit * 0.6) < 1.0, "rot total %.1f is 60%% of the hit %d" % [total, hit])
	var r0: int = cf["hp"]
	cf["engaged"] = true
	for i in 50:
		g.update_monsters(0.1)
	var rotted: int = r0 - cf["hp"]
	check(absi(rotted - roundi(total)) <= 1 and float(cf["rot_t"]) <= 0.0, "rot ticked to its total (%d of %.1f)" % [rotted, total])
	# a rot kill is the hero's
	cf["hp"] = 3
	cf["rot_t"] = 2.0
	cf["rot_dps"] = 5.0
	var xp0: int = inv.xp
	for i in 20:
		g.update_monsters(0.1)
	check(not cf["alive"] and inv.xp > xp0, "a rot kill gave XP")
	# Brine Mend heals 35% over 5 s
	g.hero_dead = false   # the engaged foxes may have bitten while the rot ticked
	g.abilities.clear()
	g.hero_hp = 10
	g.hero_mp = 30
	var maxh: int = g.max_hp()
	g.since_hit = -1000.0   # no resting regen muddying the numbers
	check(g.use_ability("brine_mend"), "Brine Mend used")
	check(g.hero_mp == 18, "Brine Mend cost 12 mana")
	for i in 25:
		g.update_hero(0.1)
	var half_heal: int = g.hero_hp - 10
	check(half_heal > maxh * 0.35 * 0.4 and half_heal < maxh * 0.35 * 0.6, "half-way heal %d" % half_heal)
	for i in 30:
		g.update_hero(0.1)
	check(absi((g.hero_hp - 10) - roundi(maxh * 0.35)) <= 1, "healed 35%% of %d (+%d)" % [maxh, g.hero_hp - 10])
	# Salt Circle: -30% while mending
	g.abilities.mend_t = 3.0
	g.hero_hp = 50
	g.damage_hero(10, Color.WHITE)
	check(g.hero_hp == 43, "Salt Circle: 10 hit = 7 (hp %d)" % g.hero_hp)
	g.abilities.mend_t = 0.0
	g.hero_hp = 50
	g.damage_hero(10, Color.WHITE)
	check(g.hero_hp == 40, "no Mend: full hit")
	tal.reset()
	if fails.is_empty():
		print("PASS saltbinder")
	# T51 Bind the Drowned: the thrall rises, follows, kills a fox, sinks after its time
	var nf := fails.size()
	tal.ranks = {"bind_drowned": 1}
	tal.changed.emit()
	g.abilities.clear()
	g.hero_dead = false
	g.player = spot
	g.target = spot
	g.hero_mp = 40
	g.hero_hp = g.max_hp()
	for m: Dictionary in g.monsters:
		m["alive"] = false
	g.npcs = g.npcs.filter(func(n): return n["kind"] != "thrall")
	check(g.use_ability("bind_drowned") and g.hero_mp == 20, "Bind the Drowned used, cost 20 mana (mp %d)" % g.hero_mp)
	var th: Array = g.npcs.filter(func(n): return n["kind"] == "thrall")
	check(th.size() == 1 and absf(float(th[0]["thrall_t"]) - 40.0) < 0.5, "one thrall rose for 40 s")
	check(not g.use_ability("bind_drowned"), "Bind is on cooldown")
	var tfar := spot
	for dist in range(5, 9):
		for dy in range(-dist, dist + 1):
			for dx in [-dist, dist]:
				var q: Vector2i = spot + Vector2i(dx, dy)
				if tfar == spot and g.tile_free(q) and g.path_to(spot, q).size() > 0 and g.path_to(spot, q).size() <= dist + 3:
					tfar = q
	check(tfar != spot, "found a tile 5+ away")
	g.player = tfar
	for i in 80:
		g.update_npcs(0.1)
	check(g.cheb(th[0]["pos"] - tfar) <= 2, "the thrall followed the hero (%s vs %s)" % [th[0]["pos"], tfar])
	var tf: Dictionary = {}
	for dy in range(-1, 2):
		for dx in range(-1, 2):
			var q2: Vector2i = th[0]["pos"] + Vector2i(dx, dy)
			if tf.is_empty() and (dx != 0 or dy != 0) and g.tile_free(q2):
				tf = g.spawn_monster("fox", q2)
	check(not tf.is_empty(), "spawned a fox beside the thrall")
	tf["hp"] = 5
	tf["engaged"] = false
	var xp1: int = inv.xp
	for i in 30:
		g.update_npcs(0.1)
	check(not tf["alive"] and inv.xp > xp1, "the thrall killed the fox, XP to the hero")
	g.hero_dead = false
	for i in 450:
		g.update_npcs(0.1)
	check(g.npcs.filter(func(n): return n["kind"] == "thrall").is_empty(), "the thrall sank after its time")
	# Two Bound, Thrall Might and Long Binding
	tal.ranks = {"bind_drowned": 1, "thrall_might": 2, "long_binding": 3, "two_bound": 1}
	tal.changed.emit()
	g.abilities.clear()
	g.player = spot
	g.hero_mp = 40
	g.use_ability("bind_drowned")
	th = g.npcs.filter(func(n): return n["kind"] == "thrall")
	check(th.size() == 2, "Two Bound: two thrall (%d)" % th.size())
	check(absf(float(th[0]["thrall_t"]) - 70.0) < 0.5 and absf(float(th[0]["mult"]) - 0.9) < 0.01, "Long Binding 70 s, Thrall Might 90%%")
	g.dismiss_thralls(true)
	tal.reset()
	if fails.size() == nf:
		print("PASS thrall")
	if fails.is_empty():
		print("PASS ashcaller")
	else:
		print("FAIL ashcaller: ", ", ".join(fails))
	if fails.is_empty():
		print("PASS classes")
		quit(0)
	else:
		print("FAIL classes: ", ", ".join(fails))
		quit(1)
	return false
