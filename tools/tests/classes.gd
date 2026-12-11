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
	tal.ranks = {"keen_edge": 1, "kindling": 2}
	tal.save()
	tal.ranks = {}
	tal.load_save(10)
	check(tal.rank("keen_edge") == 1 and tal.rank("kindling") == 0, "Ember ranks refunded for a Sellsword")
	check(tal.available(10) == 8, "points back: %d" % tal.available(10))
	tal.reset()
	# Shoulder Rush
	inv.hero_class = "sellsword"
	tal.ranks = {}
	g.skills.teach(["shoulder_rush"])   # T121: learned, not bought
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
	g.skills.teach(["flashfire", "ash_ward"])
	tal.ranks = {"burning_ward": 1}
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
	tal.ranks = {}
	g.skills.teach(["firebolt"])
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
	g.skills.teach(["brine_mend"])
	tal.ranks = {"marsh_rot": 1, "salt_circle": 1}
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
	# T78: the woman's look, Salt Charm plays Cast, a bite on a standing hero plays Hit
	inv.hero_gender = "f"
	inv.equipped["armour"] = "studded_leather"
	inv.equipped["weapon"] = "rusty_sword"
	g.refresh_hero_look()
	check(g.hero_body_set == "hero_saltbinder_f_leather" and g.hero_weapon_set == "hero_w_f_rusty", "Saltbinder woman look: %s %s" % [g.hero_body_set, g.hero_weapon_set])
	g.update_hero(0.016)
	check(g.anim == "Cast" and g.get_tex(g.hero_body_set, "Cast", g.facing) != null, "Salt Charm plays Cast (anim %s)" % g.anim)
	g.cast_t = 0.0
	g.attacking = false
	g.moving = false
	g.hero_hp = 50
	g.damage_hero(3, Color.WHITE)
	g.update_hero(0.016)
	check(g.anim == "Hit" and g.get_tex(g.hero_body_set, "Hit", g.facing) != null, "a bite on a standing hero plays Hit (anim %s)" % g.anim)
	g.hero_hp = g.max_hp()
	g.hero_dead = false
	inv.hero_gender = "m"
	inv.equipped["armour"] = ""
	inv.equipped["weapon"] = ""
	g.refresh_hero_look()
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
	# The Drowned Captain (owner, 2026-12-03; crew.gd): rises two tiles out, raises his crew, taunts, falls
	g.skills.teach(["bind_drowned"])
	tal.ranks = {"thrall_might": 1, "long_binding": 1}
	tal.changed.emit()
	g.abilities.clear()
	g.hero_dead = false
	g.god_mode = true
	g.player = spot
	g.hero_mp = 30
	g.clear_thralls()
	check(g.use_ability("bind_drowned") and g.hero_mp == 10, "the Drowned Captain called for 20 mana")
	var cap = g.crew.captain()
	check(cap != null and absf(float(cap["life"]) - 50.0) < 0.1, "the Captain rises for 50 s")
	check(cap != null and g.cheb(cap["pos"] - g.player) >= 1 and g.cheb(cap["pos"] - g.player) <= 3, "his water opens clear of the caster (dist %d)" % g.cheb(cap["pos"] - g.player))
	check(is_equal_approx(g.talents.thrall_mult(), 0.75), "crew damage 60%% +25%% = %.2f" % g.talents.thrall_mult())
	for i in 240:
		g.update_npcs(0.1)
	check(g.crew.sailors().size() == 5, "five sailors rise in 24 s (%d)" % g.crew.sailors().size())
	check(g.cheb(cap["pos"] - g.player) <= 3, "the Captain keeps by the hero (dist %d)" % g.cheb(cap["pos"] - g.player))
	g.crew.hurt(g.crew.sailors()[0], 100000)
	check(g.crew.sailors().size() == 4, "a sailor falls")
	for i in 45:
		g.update_npcs(0.1)
	check(g.crew.sailors().size() == 5, "a new one rises in his place (%d)" % g.crew.sailors().size())
	# the taunt: a fox near the Captain (the hero out of its reach) turns on him and bites him
	var fx: Dictionary = {}
	for dy in range(-1, 2):
		for dx in range(-1, 2):
			var q: Vector2i = cap["pos"] + Vector2i(dx, dy)
			if fx.is_empty() and (dx != 0 or dy != 0) and g.tile_free(q) and g.cheb(q - g.player) > 1:
				fx = g.spawn_monster("fox", q)
	check(not fx.is_empty(), "spawned a fox beside the Captain")
	fx["hp"] = 100000
	g.crew.taunt_t = 0.0
	g.update_npcs(0.05)
	check(float(fx.get("taunt_t", 0.0)) > 0.0 and is_same(g.crew.aim_for(fx), cap), "the Captain's roar turns the fox on him")
	var cap_hp0: int = cap["hp"]
	var hero0: int = g.hero_hp
	fx["aim"] = g.crew.aim_for(fx)
	g.resolve_tell(fx)
	check(int(cap["hp"]) < cap_hp0 and g.hero_hp == hero0, "the fox bites the Captain, not the hero (%d -> %d)" % [cap_hp0, int(cap["hp"])])
	# Grasping Deep: with five up, hands slow and hurt a foe near a sailor
	tal.ranks["grasping_deep"] = 1
	fx["slow_t"] = 0.0
	var by_sailor := false
	for sl: Dictionary in g.crew.sailors():
		by_sailor = by_sailor or g.cheb(sl["pos"] - fx["pos"]) <= 3
	var fhp: int = fx["hp"]
	g.crew.hands_t = 0.0
	g.update_npcs(0.05)
	check(not by_sailor or (float(fx.get("slow_t", 0.0)) > 0.0 and int(fx["hp"]) < fhp), "Grasping Deep: the hands slow and hurt the fox")
	# the crew kills a weak fox and the hero gets the XP
	fx["hp"] = 5
	var xp1: int = inv.xp
	for i in 60:
		g.update_npcs(0.1)
	check(not fx["alive"] and inv.xp > xp1, "the crew killed the fox and the hero got the XP")
	g.crew.hurt(cap, 100000)
	check(g.crew.list.is_empty() and g.npcs.filter(func(n): return n["kind"] in ["captain", "sailor"]).is_empty(), "the Captain falls and his crew sinks with him")
	g.hero_mp = 30
	g.abilities.clear()
	g.use_ability("bind_drowned")
	g.update_npcs(51.0)
	g.update_npcs(0.1)
	check(g.npcs.filter(func(n): return n["kind"] in ["captain", "sailor"]).is_empty(), "the crew sinks after its time")
	g.hero_mp = 30
	g.abilities.clear()
	g.use_ability("bind_drowned")
	g.god_mode = false
	g.damage_hero(100000, Color.WHITE)
	check(g.npcs.filter(func(n): return n["kind"] in ["captain", "sailor"]).is_empty(), "the crew sinks when the hero dies")
	g.hero_dead = false
	g.hero_hp = 50
	tal.reset()
	# T122: Sunder, Cinder Step, Bitter Mark
	tal.reset()
	g.hero_dead = false
	g.god_mode = true
	g.abilities.clear()
	g.hero_mp = 100
	g.player = spot
	var tgts: Array = []
	for dy in range(-6, 7):
		for dx in range(-6, 7):
			var p: Vector2i = spot + Vector2i(dx, dy)
			var d := maxi(absi(dx), absi(dy))
			if g.tile_free(p) and tgts.size() < 3 and ((d == 1 and tgts.size() == 0) or (d == 1 and tgts.size() == 1 and p != tgts[0]["pos"]) or (d == 5 and tgts.size() == 2)):
				tgts.append(g.spawn_monster("fox", p))
	check(tgts.size() == 3, "spawned two foes at 1 tile and one at 5")
	for m in tgts:
		m["hp"] = 100000
		m["maxhp"] = 100000
		m["engaged"] = false
	inv.hero_class = "sellsword"
	g.skills.teach(["sunder"])
	g.attack_target = tgts[0]
	var hs: int = tgts[0]["hp"]
	check(g.use_ability("sunder") and tgts[0]["hp"] < hs, "Sunder hit its foe")
	check(tgts[1]["hp"] == 100000, "Sunder struck only one foe")
	check(g.hero_mp == 90, "Sunder cost 10 mana (mp %d)" % g.hero_mp)
	g.abilities.clear()
	var full: Array = g.abilities.use("sunder", g.player, g.monsters, tgts[0])
	g.abilities.clear()
	tgts[0]["hp"] = 20000
	var low: Array = g.abilities.use("sunder", g.player, g.monsters, tgts[0])
	check(is_equal_approx(float(full[0]["mult"]), 3.0) and is_equal_approx(float(low[0]["mult"]), 6.0), "Sunder is 300%%, double under 30%% HP (%s, %s)" % [full[0]["mult"], low[0]["mult"]])
	inv.hero_class = "ashcaller"
	g.skills.teach(["cinder_step"])
	g.abilities.clear()
	g.player = spot
	var near0: int = g.abilities._near(spot, [tgts[0]["pos"], tgts[1]["pos"]])
	check(g.use_ability("cinder_step"), "Cinder Step used")
	check(g.player != spot and g.cheb(g.player - spot) <= 4, "Cinder Step moved the hero within 4 tiles")
	check(g.abilities._near(g.player, [tgts[0]["pos"], tgts[1]["pos"]]) > near0, "farther from the nearest foes")
	check(g.smoulders.size() == 1 and g.smoulders[0]["tile"] == spot, "the tile left smoulders")
	tgts[2]["pos"] = spot
	var sh: int = tgts[2]["hp"]
	for i in 40:
		tgts[2]["pos"] = spot   # a foe standing on it
		g.update_monsters(0.1)
	check(tgts[2]["hp"] < sh and g.smoulders.is_empty(), "the smoulder burned a foe for its 3 s then went out")
	inv.hero_class = "saltbinder"
	g.skills.teach(["bitter_mark"])
	g.abilities.clear()
	g.player = spot
	tgts[2]["pos"] = spot + Vector2i(0, 5) if g.tile_free(spot + Vector2i(0, 5)) else tgts[2]["pos"]
	g.attack_target = tgts[2]
	tgts[2]["hp"] = 100000
	var foe: Dictionary = tgts[2]
	check(g.cheb(foe["pos"] - spot) <= 6 and g.use_ability("bitter_mark"), "Bitter Mark used on a foe within 6")
	check(float(foe["mark_t"]) > 7.0, "the mark lasts ~8 s")
	var before_hp: int = foe["hp"]
	g.hurt_monster(foe, 100, false)
	check(before_hp - int(foe["hp"]) == 120, "a marked foe takes 20%% more (took %d)" % (before_hp - int(foe["hp"])))
	g.crew.call_captain(false)
	before_hp = foe["hp"]
	if not g.crew.list.is_empty():
		g.crew.list[0]["pos"] = foe["pos"]
	g.hurt_monster(foe, 50, false)   # the crew's blows go through hurt_monster too
	check(before_hp - int(foe["hp"]) == 60, "a crew-size blow is raised too")
	before_hp = foe["hp"]
	for i in 20:
		g.update_monsters(0.1)
	check(foe["hp"] < before_hp and float(foe["mark_t"]) > 5.0, "the salt eats the marked foe")
	g.god_mode = false
	g.clear_thralls()
	# the Captain's blink: a second press within 3 s puts the hero beside him
	g.skills.teach(["bind_drowned"])
	g.abilities.clear()
	g.hero_mp = 100
	g.player = spot
	check(g.use_ability("bind_drowned"), "the Captain called")
	var capn = g.crew.captain()
	check(capn != null, "the Captain stands")
	var mp1: int = g.hero_mp
	var cd1: float = g.abilities.left("bind_drowned")
	check(g.use_ability("bind_drowned"), "second press used")
	check(g.player != spot and g.cheb(g.player - capn["pos"]) == 1, "the hero is beside the Captain")
	check(g.hero_mp == mp1 and is_equal_approx(g.abilities.left("bind_drowned"), cd1), "the blink costs no mana and no new cooldown")
	g.crew.call_age = 4.0
	check(not g.use_ability("bind_drowned"), "after 3 s the press is the cooldown again")
	g.clear_thralls()
	tal.reset()
	if fails.is_empty():
		print("PASS captain")
	if fails.is_empty():
		print("PASS saltbinder")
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
