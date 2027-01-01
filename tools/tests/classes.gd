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
# T198: every weapon can be worn and seen (a man's and a woman's sheets, every clip the bare hero has, eight sides, an icon), and
# what is found is the finder's own class's.
func weapons() -> void:
	var I: GDScript = load("res://data/items.gd")
	var clips: Array = g.Sprites.SPRITES["hero_sellsword_m_bare"].keys()
	for id: String in I.ITEMS:
		if I.ITEMS[id]["slot"] != "weapon":
			continue
		var lacks := []
		for gender: String in ["m", "f"]:
			var set_id := "hero_w_%s_%s" % [gender, I.ITEMS[id].get("look", "")]
			for clip: String in clips:
				if not g.Sprites.SPRITES.get(set_id, {}).has(clip) or not ResourceLoader.exists("res://sprites/%s/%s.png" % [set_id, clip]):
					lacks.append(set_id + "/" + clip)
				elif g.Sprites.SPRITES[set_id][clip][2] != g.Sprites.SPRITES["hero_sellsword_m_bare"][clip][2]:
					lacks.append(set_id + "/" + clip + " (frames)")
		check(lacks.is_empty() and ResourceLoader.exists("res://items/%s.png" % id), "%s has its sheets and its icon %s" % [id, lacks.slice(0, 4)])
	var others := {"sellsword": ["charred_rod", "marsh_hook", "crypt_candle", "tidebone_sceptre"],
		"ashcaller": ["ashwood_sabre", "marsh_hook", "barrow_blade", "tidebone_sceptre"], "saltbinder": ["ashwood_sabre", "charred_rod", "barrow_blade", "crypt_candle"]}
	var was: String = g.inv.hero_class
	var kept: Array = g.ground_items.duplicate()
	for c: String in others:
		g.inv.hero_class = c
		g.ground_items.clear()
		for i in 450:      # (the Hollow Deep's give a barrow blade 75 times in 1000: of 150 chests, half of them its own, one run in 115 found none: CI run 820)
			g.landmarks.open_chest(g.player, "warrens" if i % 2 == 0 else "hollow")
		var found := {}
		for it: Dictionary in g.ground_items:
			found[it["id"]] = true
		var wrong: Array = others[c].filter(func(id: String): return found.has(id))
		check(wrong.is_empty() and found.has(I.own("ashwood_sabre", c)) and found.has(I.own("barrow_blade", c)), "450 chests give a %s their own weapons and nobody else's %s" % [c, wrong])
	g.inv.hero_class = was
	g.ground_items.assign(kept)
	for far: String in ["tidewardens_cutlass", "barrow_blade", "hollow_bell", "keepers_light"]:
		check(not I.elite_pool("rare", false).has(far), "no elite of the first dungeon or the wilds drops %s" % far)
	check(not I.elite_pool("rare", true).has("hollow_bell") and not I.elite_pool("rare", true).has("keepers_light"), "the Bell is Vael's alone, and no elite has the Keeper's Light")


func _process(delta: float) -> bool:
	t += delta
	if step == 2:   # T152: the pool's landing, played over frames
		_t152_tick(delta)
		return false
	if t < 0.3 or step > 0:
		return false
	step = 1
	var inv = g.inv
	var tal = g.talents
	inv.hero_class = "sellsword"
	check(ids(tal.trees()) == ["blade", "bulwark", "vanguard"], "Sellsword sees Blade, Bulwark, Vanguard: %s" % [ids(tal.trees())])
	inv.hero_class = "ashcaller"
	check(ids(tal.trees()) == ["ember", "flame", "ward"], "Ashcaller sees Ember, Flame, Ward: %s" % [ids(tal.trees())])
	check(g.max_hp() == 55 + 7 * (inv.level - 1) + inv.bonus_hp() + tal.bonus_hp(), "Ashcaller base HP 55, +7 a level (T123)")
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
	var used: bool = use_now("shoulder_rush")
	check(used, "Shoulder Rush used on a fox %d tiles away" % g.cheb(fpos - spot))
	check(fox["hp"] < hp0, "the fox was struck")
	check(g.cheb(g.player - fpos) == 1, "hero landed next to the fox")
	check(float(fox["stun_t"]) > 0.9, "the fox is stunned")
	check(g.hero_mp == 24, "Shoulder Rush cost 6 mana (mp %d)" % g.hero_mp)
	var before: Vector2i = fox["pos"]
	for i in 30:
		g.mobs.update_monsters(0.1)
	check(fox["pos"] == before or float(fox["stun_t"]) <= 0.0, "a stunned fox does not move")
	# Too far: refused, nothing spent
	g.abilities.clear()
	g.player = fpos + Vector2i(0, 7) if g.tile_free(fpos + Vector2i(0, 7)) else g.player
	if g.cheb(g.player - fpos) > 4:
		g.hero_mp = 30
		g.attack_target = null
		check(not use_now("shoulder_rush") and g.hero_mp == 30, "no foe within 4 tiles: refused, no mana spent")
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
	check(use_now("flashfire"), "Flashfire used")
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
	# Burning Ward: a biting monster takes 30% of a hit as fire (T123)
	var biter: Dictionary = near[0]
	biter["pos"] = g.player + Vector2i(1, 0)
	biter["hp"] = 1000
	g.mobs.monster_bite(biter)
	check(biter["hp"] < 1000, "Burning Ward burned the biter (hp %d)" % biter["hp"])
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
	check(use_now("firebolt") and near[1]["hp"] < fh, "Firebolt still strikes its target")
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
	check(use_now("salt_charm"), "Salt Charm used at 6 tiles")
	check(cf["hp"] < ch0 and g.hero_mp == 25, "the charm hit and cost 5 mana (mp %d)" % g.hero_mp)
	weapons()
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
	g.steady_t = 0.0   # T195: struck twice above, and he recoils once in 1.2 s at most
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
	check(g.mobs.has_dot(cf, "rot") and float(cf["dots"][0]["t"]) > 3.9, "the foe rots")
	var total: float = float(cf["dots"][0]["dps"]) * 4.0
	check(absf(total - hit * 0.25) < 1.0, "rot total %.1f is 25%% of the hit %d" % [total, hit])
	var r0: int = cf["hp"]
	cf["engaged"] = true
	for i in 50:
		g.mobs.update_monsters(0.1)
	var rotted: int = r0 - cf["hp"]
	check(absi(rotted - roundi(total)) <= 1 and not g.mobs.has_dot(cf), "rot ticked to its total (%d of %.1f)" % [rotted, total])
	# a rot kill is the hero's
	cf["hp"] = 3
	cf["dots"] = [{"kind": "rot", "dps": 5.0, "t": 2.0, "acc": 0.0}]
	var xp0: int = inv.xp
	for i in 20:
		g.mobs.update_monsters(0.1)
	check(not cf["alive"] and inv.xp > xp0, "a rot kill gave XP")
	# Brine Mend heals 25% over 5 s (T123)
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
	check(half_heal > maxh * 0.25 * 0.4 and half_heal < maxh * 0.25 * 0.6, "half-way heal %d" % half_heal)
	for i in 30:
		g.update_hero(0.1)
	check(absi((g.hero_hp - 10) - roundi(maxh * 0.25)) <= 1, "healed 25%% of %d (+%d)" % [maxh, g.hero_hp - 10])
	# Salt Circle: -40% while mending (T123)
	g.abilities.mend_t = 3.0
	g.hero_hp = 50
	g.damage_hero(10, Color.WHITE)
	check(g.hero_hp == 44, "Salt Circle: 10 hit = 6 (hp %d)" % g.hero_hp)
	g.abilities.mend_t = 0.0
	g.hero_hp = 50
	g.damage_hero(10, Color.WHITE)
	check(g.hero_hp == 40, "no Mend: full hit")
	tal.reset()
	# The Drowned Captain (owner, 2026-12-03; crew.gd): rises two tiles out, raises his crew, taunts, falls
	g.skills.teach(["bind_drowned"])
	tal.ranks = {"crews_might": 1, "long_binding": 1}
	tal.changed.emit()
	g.abilities.clear()
	g.hero_dead = false
	g.god_mode = true
	g.player = spot
	g.hero_mp = 30
	g.clear_thralls()
	check(g.use_ability("bind_drowned") and g.hero_mp == 10, "the Drowned Captain called for 20 mana")
	var cap = g.crew.captain()
	check(cap != null and float(cap["life"]) > 1.0e8, "the Captain stays until he falls (Long Binding, T139b)")
	check(cap != null and g.cheb(cap["pos"] - g.player) >= 1 and g.cheb(cap["pos"] - g.player) <= 3, "his water opens clear of the caster (dist %d)" % g.cheb(cap["pos"] - g.player))
	check(is_equal_approx(g.talents.thrall_mult(), 0.55), "crew damage 50%% +10%% = %.2f" % g.talents.thrall_mult())
	for i in 240:
		g.folk.update_npcs(0.1)
	check(g.crew.sailors().size() == 5, "five sailors rise in 24 s (%d)" % g.crew.sailors().size())
	check(g.cheb(cap["pos"] - g.player) <= 3, "the Captain keeps by the hero (dist %d)" % g.cheb(cap["pos"] - g.player))
	g.crew.hurt(g.crew.sailors()[0], 100000)
	check(g.crew.sailors().size() == 4, "a sailor falls")
	for i in 45:
		g.folk.update_npcs(0.1)
	check(g.crew.sailors().size() == 5, "a new one rises in his place (%d)" % g.crew.sailors().size())
	# the taunt: a fox near the Captain (the hero out of its reach) turns on him and bites him
	var fx: Dictionary = {}
	for dy in range(-1, 2):
		for dx in range(-1, 2):
			var q: Vector2i = cap["pos"] + Vector2i(dx, dy)
			if fx.is_empty() and (dx != 0 or dy != 0) and g.tile_free(q) and g.cheb(q - g.player) > 1:
				fx = g.spawn_monster("fox", q)
	# the crew may stand on every tile there (chance; it failed CI run 744): one sailor makes room, still up and near
	for sl: Dictionary in g.crew.sailors():
		var held: Vector2i = sl["pos"]
		if fx.is_empty() and g.cheb(held - cap["pos"]) == 1 and g.cheb(held - g.player) > 1:
			for r in range(2, 6):
				for k in 8 * r:
					var to: Vector2i = held + Vector2i(roundi(cos(TAU * k / (8 * r)) * r), roundi(sin(TAU * k / (8 * r)) * r))
					if sl["pos"] == held and g.tile_free(to):
						sl["pos"] = to
						sl["draw"] = Vector2(to)
			if g.tile_free(held):
				fx = g.spawn_monster("fox", held)
	check(not fx.is_empty(), "spawned a fox beside the Captain")
	fx["hp"] = 100000
	g.crew.taunt_t = 0.0
	g.folk.update_npcs(0.05)
	check(float(fx.get("taunt_t", 0.0)) > 0.0 and is_same(g.crew.aim_for(fx), cap), "the Captain's roar turns the fox on him")
	var cap_hp0: int = cap["hp"]
	var hero0: int = g.hero_hp
	fx["aim"] = g.crew.aim_for(fx)
	g.mobs.resolve_tell(fx)
	check(int(cap["hp"]) < cap_hp0 and g.hero_hp == hero0, "the fox bites the Captain, not the hero (%d -> %d)" % [cap_hp0, int(cap["hp"])])
	# Grasping Deep: with five up, hands slow and hurt a foe near a sailor
	tal.ranks["grasping_deep"] = 1
	fx["slow_t"] = 0.0
	var by_sailor := false
	for sl: Dictionary in g.crew.sailors():
		by_sailor = by_sailor or g.cheb(sl["pos"] - fx["pos"]) <= 3
	var fhp: int = fx["hp"]
	g.crew.hands_t = 0.0
	g.folk.update_npcs(0.05)
	check(not by_sailor or (float(fx.get("slow_t", 0.0)) > 0.0 and int(fx["hp"]) < fhp), "Grasping Deep: the hands slow and hurt the fox")
	# the crew kills a weak fox and the hero gets the XP
	fx["hp"] = 5
	var xp1: int = inv.xp
	for i in 60:
		g.folk.update_npcs(0.1)
	check(not fx["alive"] and inv.xp > xp1, "the crew killed the fox and the hero got the XP")
	g.crew.hurt(cap, 100000)
	check(g.crew.list.is_empty() and g.npcs.filter(func(n): return n["kind"] in ["captain", "sailor"]).is_empty(), "the Captain falls and his crew sinks with him")
	g.hero_mp = 30
	g.abilities.clear()
	tal.ranks.erase("long_binding")
	g.use_ability("bind_drowned")
	g.folk.update_npcs(41.0)
	g.folk.update_npcs(0.1)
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
	check(use_now("sunder") and tgts[0]["hp"] < hs, "Sunder hit its foe")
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
	g.start_step(Vector2i(0, 0))   # T158: cast mid-step: the step's tween must be killed, not draw him on to its end
	var live_tw: Tween = g.step_tw
	check(live_tw != null and live_tw.is_valid(), "mid-step: a step tween is running")
	g.attack_target = tgts[0]   # T170 (2.1): tapped, and a swing under way
	g.attacking = true
	check(g.use_ability("cinder_step"), "Cinder Step used")
	check(not live_tw.is_valid() and g.step_tw == null, "Cinder Step mid-step: the step's tween is killed")
	check(g.player != spot and g.cheb(g.player - spot) <= 4, "Cinder Step moved the hero within 4 tiles")
	check(g.abilities._near(g.player, [tgts[0]["pos"], tgts[1]["pos"]]) > near0, "farther from the nearest foes")
	var stepped: Vector2i = g.player
	check(g.attack_target == null and not g.attacking, "Cinder Step lets go of the tapped foe")
	for i in 20:
		g.moving = false
		g.decide_hero_action()
	check(g.player == stepped, "and he stays where it put him (%s, %s)" % [stepped, g.player])
	check(g.smoulders.size() == 1 and g.smoulders[0]["tile"] == spot, "the tile left smoulders")
	tgts[2]["pos"] = spot
	var sh: int = tgts[2]["hp"]
	for i in 40:
		tgts[2]["pos"] = spot   # a foe standing on it
		g.mobs.update_monsters(0.1)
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
	g.mobs.hurt_monster(foe, 100, false)
	check(before_hp - int(foe["hp"]) == 120, "a marked foe takes 20%% more (took %d)" % (before_hp - int(foe["hp"])))
	g.crew.call_captain(false)
	before_hp = foe["hp"]
	if not g.crew.list.is_empty():
		g.crew.list[0]["pos"] = foe["pos"]
	g.mobs.hurt_monster(foe, 50, false)   # the crew's blows go through hurt_monster too
	check(before_hp - int(foe["hp"]) == 60, "a crew-size blow is raised too")
	before_hp = foe["hp"]
	for i in 20:
		g.mobs.update_monsters(0.1)
	check(foe["hp"] < before_hp and float(foe["mark_t"]) > 5.0, "the salt eats the marked foe")
	g.god_mode = false
	g.clear_thralls()
	_t139(spot)
	tal.reset()
	_t123(spot)
	_t139b_stair()
	_t148(spot)
	_t155()
	_t130()
	_t182()
	_t152_start(0)
	step = 2
	return false


func finish() -> void:
	if fails.is_empty():
		print("PASS captain")
		print("PASS press gang")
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


# T182: the crew keep off the doors and give way, never sleep, and a Reset ends Long Binding's Captain.
func _t182() -> void:
	var tal = g.talents
	g.inv.hero_class = "saltbinder"
	g.skills.teach(["bind_drowned"])
	g.hero_dead = false
	g.god_mode = true
	tal.ranks = {"long_binding": 1}
	var Interiors = load("res://data/interiors.gd")
	g.load_map("saltmere", "S")
	g.player = Interiors.exit_tile("cottage_west")    # beside the Netmender's door
	g.draw_grid = Vector2(g.player)
	g.world.update_sectors(true)
	var doors: Array = g.portals.map(func(p): return p["tile"])
	var on_door := 0
	for i in 60:
		g.crew.call_captain(false)
		on_door += 1 if g.crew.captain()["pos"] in doors else 0
	check(on_door == 0, "T182 1.10: he never rises on a door's tile (%d of 60)" % on_door)
	# the only way off is the tile he holds: they change places
	g.load_map("gym_arena", "S")
	g.clear_thralls()
	g.player = Vector2i(3, 9)
	g.draw_grid = Vector2(g.player)
	g.abilities.clear()
	g.hero_mp = 100
	g.use_ability("bind_drowned")
	var cap = g.crew.captain()
	var way := Vector2i(3, 8)
	cap["pos"] = way
	cap["draw"] = Vector2(way)
	var shut: Array = []
	for dy in range(-1, 2):
		for dx in range(-1, 2):
			var t: Vector2i = g.player + Vector2i(dx, dy)
			if t != g.player and t != way and not g.astar.is_point_solid(t):
				g.astar.set_point_solid(t, true)
				shut.append(t)
	g.stop_step()
	g.attack_target = null
	g.target = Vector2i(3, 5)
	g._hero_action()
	check(g.player == way and cap["pos"] == Vector2i(3, 9), "T182 1.10: blocking the only way, he changes places (hero %s, Captain %s)" % [g.player, cap["pos"]])
	for t: Vector2i in shut:
		g.astar.set_point_solid(t, false)
	g.stop_step()
	g.target = g.player
	# 2.11: far from the hero he is not put to sleep
	g.load_map("saltmere", "S")
	g.clear_thralls()
	g.abilities.clear()
	g.hero_mp = 100
	tal.ranks = {}
	g.use_ability("bind_drowned")
	cap = g.crew.captain()
	var far: Vector2i = g.player + Vector2i(30, 0)
	cap["pos"] = far
	cap["draw"] = Vector2(far)
	for i in 10:
		g.folk.update_npcs(0.1)
	check(g.cheb(cap["pos"] - g.player) <= 4 and float(cap["life"]) < 39.5,
		"T182 2.11: 30 tiles off he arrives and his time runs (dist %d, life %.1f)" % [g.cheb(cap["pos"] - g.player), float(cap["life"])])
	# 2.12: a Reset takes Long Binding's endless time back
	g.clear_thralls()
	g.abilities.clear()
	g.hero_mp = 100
	tal.ranks = {"long_binding": 1}
	g.use_ability("bind_drowned")
	g.crew.raise_sailor(false)
	tal.reset()
	check(crew_up().all(func(n): return float(n["life"]) <= 40.0) and g.crew.captain() != null,
		"T182 2.12: after a Reset he has 40 s (%.0f)" % float(g.crew.captain()["life"]))
	g.clear_thralls()
	g.god_mode = false


# T123: the talent trees. A fork locks its pair until a Reset; each row 4 does what it says (Grasping Deep above).
func _t123(spot: Vector2i) -> void:
	var tal = g.talents
	var inv = g.inv
	inv.hero_class = "sellsword"
	tal.ranks = {}
	check(not tal.can_buy("wide_arc", 10), "row 2 is shut until row 1 has a rank")
	check(tal.buy("keen_edge", 10) and tal.buy("wide_arc", 10), "Keen Edge, then Wide Arc")
	check(not tal.can_buy("deep_cut", 10) and tal.locked("deep_cut"), "Wide Arc locks Deep Cut")
	check(tal.can_buy("whirling_steel", 10), "row 3 opens")
	tal.reset()
	check(tal.can_buy("keen_edge", 10) and not tal.locked("deep_cut"), "a Reset frees the fork")
	tal.ranks = {"keen_edge": 1, "wide_arc": 1, "deep_cut": 1}
	tal.save()
	tal.load_save(10)
	check(tal.spent() == 0, "a save holding both halves of a fork comes back as points")
	# five foes: the one in front, the two beside it, one behind, one two tiles out
	for m: Dictionary in g.monsters:
		m["alive"] = false
		m["respawn_t"] = 1.0e9
	g.player = spot
	g.hero_dead = false
	var foes := []
	for d: Vector2i in [Vector2i(1, 0), Vector2i(0, 1), Vector2i(-1, 0), Vector2i(0, -1)]:
		var side := Vector2i(d.y, d.x)
		var at := [spot + d, spot + d + side, spot + d - side, spot - d, spot + d * 2]
		if at.all(func(p): return g.tile_free(p)) and g.tile_free(spot + d * 3):
			for p: Vector2i in at:
				foes.append(g.spawn_monster("fox", p))
			break
	check(foes.size() == 5, "spawned five foes round the hero")
	if foes.size() < 5:
		return
	for m: Dictionary in foes:
		m["hp"] = 100000
		m["maxhp"] = 100000
		m["engaged"] = false
	var front: Dictionary = foes[0]
	var back: Dictionary = foes[3]
	var two: Dictionary = foes[4]
	g.skills.teach(["cleave", "shoulder_rush", "iron_skin", "sunder", "hold_the_line"])
	g.abilities.clear()
	var hits: Array = g.abilities.use("cleave", spot, g.monsters, front)
	var struck := hits.map(func(h): return h["m"])
	check(hits.size() == 3 and not back in struck and not two in struck, "Cleave strikes the three in front (%d)" % hits.size())
	tal.ranks = {"keen_edge": 1, "wide_arc": 1, "whirling_steel": 1, "reaper": 1}
	g.abilities.clear()
	hits = g.abilities.use("cleave", spot, g.monsters, front)
	check(hits.size() == 5 and is_equal_approx(float(hits[0]["mult"]), 1.4 * 1.1) and is_equal_approx(g.abilities.left("cleave"), 4.2),
		"Reaper: every foe within 2 for 140%%, 4.5 s less Whirling Steel (%d, %.2f, %.2f)" % [hits.size(), float(hits[0]["mult"]), g.abilities.left("cleave")])
	# Iron Call: the foes within 3 turn on the hero; Hold the Line counts each twice while Iron Skin lasts
	tal.ranks = {"toughened": 1, "unbroken": 1, "hold_fast": 1, "iron_call": 1}
	g.abilities.clear()
	for m: Dictionary in foes:
		m["taunt_t"] = 2.0
	g.hero_mp = 100
	g.god_mode = false
	check(g.use_ability("iron_skin") and foes.all(func(m): return m["engaged"] and float(m["taunt_t"]) == 0.0), "Iron Call: every foe within 3 turns on the hero")
	g.hero_hp = 10000
	g.damage_hero(1000, Color.WHITE)   # half (Iron Skin), then four foes counted twice x 7% = 56%, capped at 30%
	check(g.hero_hp == 10000 - 350, "Iron Call: Hold the Line counts each foe twice (took %d)" % (10000 - g.hero_hp))
	# Relentless: the rush readies Sunder; a Sunder kill readies the rush
	tal.ranks = {"rush_force": 1, "battering_ram": 1, "headsman": 1, "relentless": 1}
	g.abilities.clear()
	g.abilities.cd["sunder"] = 9.0
	g.attack_target = two
	g.hero_mp = 100
	check(use_now("shoulder_rush") and g.abilities.left("sunder") == 0.0, "Relentless: the rush readies Sunder")
	two["hp"] = 1
	g.attack_target = two
	check(use_now("sunder") and not two["alive"] and g.abilities.left("shoulder_rush") == 0.0, "Relentless: a Sunder kill readies the rush")
	# Leaping Flame: Firebolt leaps on to two more foes for half
	inv.hero_class = "ashcaller"
	g.skills.teach(["firebolt", "flashfire", "cinder_step"])
	g.player = spot
	tal.ranks = {"kindling": 1, "searing_mark": 1, "quick_spark": 1, "leaping_flame": 1}
	g.abilities.clear()
	hits = g.abilities.use("firebolt", spot, g.monsters, front)
	var leaps := hits.filter(func(h): return h.get("leap", false))
	check(leaps.size() == 2 and is_equal_approx(float(leaps[0]["mult"]), float(hits[0]["mult"]) * 0.5), "Leaping Flame: two more foes for 50%% (%d)" % leaps.size())
	# Backdraft: Flashfire throws the foes a tile back and dazes them; Burning Ground's floor burns
	tal.ranks = {"searing": 1, "burning_ground": 1, "spark_eye": 1, "backdraft": 1}
	g.abilities.clear()
	g.smoulders.clear()
	g.hero_mp = 100
	check(use_now("flashfire") and front["pos"] == spot + (front["pos"] - spot).sign() * 2 and g.cheb(front["pos"] - spot) == 2 and float(front["stun_t"]) > 0.75,
		"Backdraft: the foe in front thrown a tile back and dazed (dist %d)" % g.cheb(front["pos"] - spot))
	check(not g.smoulders.is_empty(), "Burning Ground: the ring's floor burns")
	g.smoulders.clear()
	# Rekindle: a killing blow leaves 1 HP, steps away and gives back 30% mana; once every 90 s
	tal.ranks = {"dense_ash": 1, "cinder_veil": 1, "deep_well": 1, "rekindle": 1}
	g.abilities.clear()
	g.player = spot
	g.hero_hp = 10
	g.hero_mp = 0
	g.attack_target = foes[0]   # T170 (2.1)
	g.attacking = true
	g.damage_hero(1000, Color.WHITE)
	check(not g.hero_dead and g.hero_hp == 1 and g.hero_mp == roundi(g.max_mp() * 0.3) and g.player != spot, "Rekindle: 1 HP, Cinder Step, 30%% mana (hp %d, mp %d)" % [g.hero_hp, g.hero_mp])
	check(g.attack_target == null and not g.attacking, "Rekindle lets go of the foe too")
	g.damage_hero(1000, Color.WHITE)
	check(g.hero_dead, "Rekindle waits its 90 s")
	g.hero_dead = false
	g.hero_hp = 50
	g.smoulders.clear()
	# Creeping Blight: a foe dying under rot passes it to the nearest foes within 2
	inv.hero_class = "saltbinder"
	tal.ranks = {"sharp_salt": 1, "marsh_rot": 1, "quick_hand": 1, "creeping_blight": 1}
	var live := foes.filter(func(m): return m["alive"])
	for m: Dictionary in live:
		m["dots"] = []
	var dying: Dictionary = live[0]
	var by := live.filter(func(m): return not is_same(m, dying) and g.cheb(m["pos"] - dying["pos"]) <= 2)
	dying["dots"] = [{"kind": "rot", "dps": 2.0, "t": 3.0, "acc": 0.0}]
	dying["hp"] = 1
	g.mobs.kill_monster(dying)
	var caught := live.filter(func(m): return m["alive"] and g.mobs.has_dot(m, "rot"))
	check(not by.is_empty() and caught.size() == mini(2, by.size()), "Creeping Blight: the rot creeps on to %d of %d near" % [caught.size(), by.size()])
	# Blood Tithe: 10% of the damage to the marked foe heals the hero
	tal.ranks = {"deep_brine": 1, "salt_circle": 1, "bitterness": 1, "blood_tithe": 1}
	var marked: Dictionary = caught[0] if not caught.is_empty() else front
	marked["mark_t"] = 5.0
	marked["mark_more"] = 0.25
	g.hero_hp = 20
	g.mobs.tithe_acc = 0.0
	g.mobs.hurt_monster(marked, 100, false)
	check(g.hero_hp >= 32, "Blood Tithe: 125 to the marked foe heals 12 (hp %d)" % g.hero_hp)
	marked["mark_t"] = 0.0
	for m: Dictionary in foes:
		m["alive"] = false
		m["dots"] = []
	tal.reset()


# A free tile exactly `r` tiles from `c` (Vector2i(-1, -1) if none).
func inv_saltbinder() -> void:
	g.inv.hero_class = "saltbinder"


func ring_tile(c: Vector2i, r: int) -> Vector2i:
	for dy in range(-r, r + 1):
		for dx in range(-r, r + 1):
			var t := c + Vector2i(dx, dy)
			if maxi(absi(dx), absi(dy)) == r and t.x >= 0 and t.y >= 0 and t.x < g.map_w and t.y < g.map_h and g.tile_free(t):
				return t
	return Vector2i(-1, -1)


func roomy_tile(c: Vector2i, r: int) -> Vector2i:   # the free tile `r` from c with the most free tiles within 2 of it
	var best := Vector2i(-1, -1)
	var most := -1
	for dy in range(-r, r + 1):
		for dx in range(-r, r + 1):
			var t := c + Vector2i(dx, dy)
			if maxi(absi(dx), absi(dy)) != r or t.x < 2 or t.y < 2 or t.x >= g.map_w - 2 or t.y >= g.map_h - 2 or not g.tile_free(t):
				continue
			var n := 0
			for v in range(-2, 3):
				for u in range(-2, 3):
					n += 1 if g.tile_free(t + Vector2i(u, v)) else 0
			if n > most:
				most = n
				best = t
	return best


func free_dist(c: Vector2i) -> int:   # how far the nearest free tile is (crew.gd free_tile_near looks as far as 3)
	for r in [1, 2, 3]:
		if ring_tile(c, r).x >= 0:
			return r
	return -1


func crew_up() -> Array:
	return g.npcs.filter(func(n): return n["kind"] in ["captain", "sailor"])


# T139b: the Captain's pool, the right way round. He is down: a press raises him beside the hero, no pool. He is
# up: a press (no mana, 10 s) brings him and the sailors that stood to the hero, roaring, and leaves his old tile
# open 3 s; a press then jumps the hero back there. Long Binding keeps him up until he falls.
func _t139(spot: Vector2i) -> void:
	var tal = g.talents
	tal.ranks = {}
	g.skills.teach(["bind_drowned"])
	g.abilities.clear()
	g.hero_dead = false
	g.god_mode = true
	g.hero_mp = 100
	g.player = spot
	g.draw_grid = Vector2(spot)
	g.clear_thralls()
	check(g.use_ability("bind_drowned") and g.hero_mp == 80, "the Captain called for 20 mana")
	var cap = g.crew.captain()
	check(cap != null and g.cheb(cap["pos"] - spot) == 1 and g.crew.pool_t == 0.0, "he rises beside the hero; no pool opens")
	g.crew.raise_sailor(false)
	g.crew.raise_sailor(false)
	var hps: Array = []
	for sl: Dictionary in g.crew.sailors():
		sl["hp"] = int(sl["hp"]) - 3 - hps.size()    # hurt, so a fresh sailor would show
		hps.append(sl["hp"])
	hps.sort()
	check(hps.size() == 2, "two sailors up")
	var old: Vector2i = cap["pos"]
	var far := roomy_tile(old, 6)      # (T172: the first free one could be a full corner of the plaza, no room for three)
	check(far.x >= 0, "a free tile 6 from him")
	g.player = far
	g.draw_grid = Vector2(far)
	var foe: Dictionary = {}
	var ft := ring_tile(far, 2)
	if ft.x >= 0:
		foe = g.spawn_monster("fox", ft)
	check(not foe.is_empty(), "a fox 2 from the hero")
	foe["hp"] = 100000
	foe["engaged"] = false
	foe["taunt_t"] = 0.0
	check(g.use_ability("bind_drowned") and g.hero_mp == 80, "he is up: a press is his pool, no mana")
	check(g.cheb(cap["pos"] - g.player) == 1, "he stands beside the hero (dist %d)" % g.cheb(cap["pos"] - g.player))
	var now: Array = []
	var round_him := true
	for sl: Dictionary in g.crew.sailors():
		now.append(sl["hp"])
		round_him = round_him and g.cheb(sl["pos"] - cap["pos"]) <= 2
	now.sort()
	check(now == hps and round_him, "the sailors that stood rise round him, their HP kept (%s, %s)" % [now, hps])
	check(g.crew.pool_t > 2.9 and g.crew.pool_tile == old, "his old tile open as a pool")
	g.folk.update_npcs(0.05)
	check(float(foe["taunt_t"]) > 0.0 and is_same(g.crew.aim_for(foe), cap), "he roars as he rises: the fox within 3 turns on him")
	var cap_at: Vector2i = cap["pos"]
	check(g.use_ability("bind_drowned") and g.player == old, "a second press within 3 s: the hero on the old tile")
	check(cap["pos"] == cap_at, "the Captain unmoved")
	check(g.hero_mp == 80, "the jump is free")
	check(not g.use_ability("bind_drowned"), "a third press does nothing")
	for i in 101:
		g.folk.update_npcs(0.1)
	var nearest := free_dist(g.player)    # 2 when his crew and the fox have filled all eight tiles round the hero
	check(g.use_ability("bind_drowned") and g.crew.pool_cd > 9.0 and g.cheb(cap["pos"] - g.player) == nearest, "after 10 s a press moves him again")
	g.crew.pool_cd = 0.0
	g.crew.pool_t = 0.0     # that press opened a pool: let it close
	var away := ring_tile(g.player, 13)
	check(away.x >= 0, "a free tile 13 from the hero")
	cap["pos"] = away
	cap["draw"] = Vector2(away)
	nearest = free_dist(g.player)
	check(g.use_ability("bind_drowned") and g.cheb(cap["pos"] - g.player) == nearest and g.crew.pool_t == 0.0, "13 tiles away: he comes, no pool opens")
	g.mobs.kill_monster(foe, false)
	# Long Binding: no end
	g.clear_thralls()
	g.abilities.clear()
	g.hero_mp = 100
	tal.ranks = {"long_binding": 1}
	g.use_ability("bind_drowned")
	g.folk.update_npcs(120.0)
	g.folk.update_npcs(0.1)
	check(g.crew.captain() != null, "with Long Binding he still stands after 120 s")
	g.clear_thralls()
	g.abilities.clear()
	g.hero_mp = 100
	tal.ranks = {}
	g.use_ability("bind_drowned")
	g.folk.update_npcs(40.1)
	g.folk.update_npcs(0.1)
	check(crew_up().is_empty(), "without it he is gone after 40 s")
	g.clear_thralls()
	g.god_mode = false


# T139b: he and the sailors that stood come down a stair (the Warrens' `>` to warrens_2), each keeping its HP.
# T148, T156: the sailors within 6 tiles of the foe the hero strikes leap (once within 3, twice from 4-6); farther ones, and the Captain, stay.
func _t148(_spot: Vector2i) -> void:
	var spot := Vector2i(-1, -1)    # the middle of an open 13x13 patch of the loaded map
	for y in range(8, g.map_h - 8):
		for x in range(8, g.map_w - 8):
			var open := true
			for dy in range(-6, 7):
				for dx in range(-6, 7):
					open = open and g.tile_free(Vector2i(x + dx, y + dy))
				if not open:
					break
			if open:
				spot = Vector2i(x, y)
				break
		if spot.x >= 0:
			break
	check(spot.x >= 0, "T148: an open patch to fight on")
	g.skills.teach(["bind_drowned"])
	g.abilities.clear()
	g.hero_dead = false
	g.god_mode = true
	g.hero_mp = 100
	g.player = spot
	g.draw_grid = Vector2(spot)
	g.clear_thralls()
	g.crew.call_captain(false)
	g.crew.raise_sailor(false)
	g.crew.raise_sailor(false)
	g.crew.raise_sailor(false)
	var cap = g.crew.captain()
	var ft := ring_tile(spot, 2)
	var foe: Dictionary = g.spawn_monster("fox", ft)
	foe["hp"] = 100000
	foe["engaged"] = false
	var near_t := ring_tile(ft, 2)
	var mid_t := ring_tile(ft, 5)
	var far_t := ring_tile(ft, 8)
	check(not foe.is_empty() and near_t.x >= 0 and far_t.x >= 0, "T148: a fox with free tiles 2, 5 and 8 from it")
	var sl: Array = g.crew.sailors()
	check(sl.size() == 3, "T148: three sailors up")
	var near: Dictionary = sl[0]
	var mid: Dictionary = sl[1]
	var far: Dictionary = sl[2]
	for pair: Array in [[near, near_t], [mid, mid_t], [far, far_t]]:
		pair[0]["pos"] = pair[1]
		pair[0]["draw"] = Vector2(pair[1])
		(pair[0]["path"] as Array).clear()
	var cap_at: Vector2i = cap["pos"]
	g.crew.leap_cd = 0.0
	g.attack_target = foe
	g.hero_hit_monster()
	check(g.cheb(near["pos"] - foe["pos"]) == 1, "T148: the sailor 2 tiles from the foe leaps beside it (dist %d)" % g.cheb(near["pos"] - foe["pos"]))
	check(far["pos"] == far_t, "T148: the sailor 8 tiles off stays")
	check(mid.has("leap_t") and g.cheb(mid["pos"] - mid_t) == 3, "T156: the sailor 5 tiles off leaps 3 tiles first")
	check(cap["pos"] == cap_at, "T148: the Captain does not move")
	check(g.crew.leap_cd > 1.9, "T148: the crew's leap waits 2 s")
	var landed: Vector2i = near["pos"]
	var peak := 0.0
	var clip := false
	var shadow_ok := true
	var mspr: Sprite2D = mid["spr"]
	var second := false
	for _i in 40:
		g.folk.update_npcs(0.05)
		peak = maxf(peak, float(mid.get("lift", 0.0)))
		clip = clip or (mid.has("leap_t") and mid["anim"] == "Leap")
		var sh_y: float = g.shadow_xform(mspr).origin.y - g.GROUND_DROP
		shadow_ok = shadow_ok and absf(sh_y - g.grid_to_screen(Vector2(mid["draw"])).y) < 2.0
		second = second or (g.cheb(mid["pos"] - foe["pos"]) <= 1 and mid.has("leap_t"))
	check(peak >= 80.0, "T156: the lift reaches a man's height (%.0f px)" % peak)
	check(clip, "T156: the Leap clip plays in the air")
	check(shadow_ok, "T156: the shadow stays on the floor")
	check(second and g.cheb(mid["pos"] - foe["pos"]) == 1, "T156: the sailor 5 off ends beside the foe in a second leap")
	g.crew.leap_cd = 1.5
	near["pos"] = near_t
	near["draw"] = Vector2(near_t)
	near.erase("leap_t")
	g.hero_hit_monster()
	check(near["pos"] == near_t and landed != near_t, "T148: a second strike within 2 s leaps no one")
	g.crew.leap_cd = 0.0
	g.hero_hit_monster()
	check(g.cheb(near["pos"] - foe["pos"]) == 1, "T148: after 2 s he leaps again")
	# T170 (2.4): a spell at a foe he has not tapped is leapt at too
	inv_saltbinder()
	for id: String in ["salt_charm", "bitter_mark"]:
		g.skills.teach([id])
		g.abilities.clear()
		g.hero_mp = 100
		g.attack_target = null
		g.crew.leap_cd = 0.0
		near["pos"] = near_t
		near["draw"] = Vector2(near_t)
		near.erase("leap_t")
		check(g.use_ability(id) and g.cheb(near["pos"] - foe["pos"]) == 1, "T170: %s at an untapped foe, the sailor leaps to it" % id)
	g.attack_target = null
	g.god_mode = false
	g.clear_thralls()
	g.monsters.erase(foe)



# T155: the sailors' Leap clip is in Bones' set in all eight directions; Barrow Bones' rare set has none (only the
# sailors leap).
# T130 Press Gang: the Captain at the edge of floor 2's gauntlet, five sailors up. The wave takes the room
# (all but its guardian) inside his 40 s, touches nothing far off, never strays 6 tiles, sinks with him.
func _t130() -> void:
	g.inv.hero_class = "saltbinder"
	g.inv.level = 15
	g.talents.ranks = {"crews_might": 3, "swift_tide": 3, "press_gang": 1}
	g.skills.teach(["bind_drowned"])
	g.hero_dead = false
	g.god_mode = true
	g.load_map("gym_floor2", "u")
	var gate := Vector2i(-1, -1)
	for p: Dictionary in g.portals:
		if p.get("stair", false) and p.get("down", true):
			gate = p["tile"]
	g.player = Vector2i(gate.x - 8, gate.y)     # the room's edge
	g.draw_grid = Vector2(g.player)
	var guard = null
	var room: Array = []
	var far: Array = []
	for m: Dictionary in g.monsters:
		if m["elite"] and g.cheb(m["home"] - gate) <= 1:
			guard = m
			continue
		if m["elite"]:
			m["elite_chance"] = 0.0
			g.mobs.roll_elite(m)
		if g.cheb(m["home"] - gate) <= 10:
			room.append(m)
		elif g.cheb(m["home"] - gate) > 16:
			far.append(m)
	check(guard != null and room.size() >= 6 and not far.is_empty(), "T130: the gauntlet, its guardian and monsters far off (%d, %d)" % [room.size(), far.size()])
	g.hero_mp = 100
	g.abilities.clear()
	g.use_ability("bind_drowned")
	for i in 5:
		g.crew.raise_sailor(false)
	check(g.crew.sailors().size() == 5, "T130: called with five sailors up")
	var died := {}
	var most := 0
	var strayed := 0
	var cleared_at := -1.0
	var t_now := 0.0
	var dt := 0.05
	while t_now < 39.5 and g.crew.captain() != null:
		g.mobs.update_monsters(dt)
		g.folk.update_npcs(dt)
		t_now += dt
		var cap = g.crew.captain()
		for n: Dictionary in g.crew.turned():
			most = maxi(most, g.crew.turned().size())
			if cap != null:
				strayed = maxi(strayed, g.cheb(n["pos"] - cap["pos"]))
		for m: Dictionary in room:
			if not m["alive"] and not died.has(m["home"]):
				died[m["home"]] = t_now
		if cleared_at < 0.0 and died.size() == room.size():
			cleared_at = t_now
	print("T130: cleared %d of %d at %.1f s, %d turned at most, strayed %d" % [died.size(), room.size(), cleared_at, most, strayed])
	check(cleared_at >= 0.0, "T130: the gauntlet goes inside his 40 s (%d of %d)" % [died.size(), room.size()])
	check(most >= 3 and most <= 6, "T130: a wave of turned, six at most (%d)" % most)
	check(strayed <= 6, "T130: none more than 6 tiles from him (%d)" % strayed)
	check(far.all(func(m): return m["alive"] and m["hp"] == m["maxhp"]), "T130: nothing 16 tiles off is touched")
	var timers := true
	for m: Dictionary in room:
		if died.has(m["home"]) and g.mobs.respawn_secs(m) >= 0.0:
			timers = timers and absf(float(m["respawn_t"]) - (g.mobs.respawn_secs(m) - (t_now - float(died[m["home"]])))) < 0.2
	check(timers, "T130: the respawn timers run from the first deaths")
	g.crew.hurt(g.crew.captain(), 1000000) if g.crew.captain() != null else null
	for i in 40:
		g.folk.update_npcs(dt)
	check(g.npcs.filter(func(n): return n["kind"] == "turned").is_empty() and g.crew.rising.is_empty(), "T130: none stand once he sinks")
	g.talents.ranks = {}
	g.clear_thralls()
	g.god_mode = false


func _t155() -> void:
	var missing: Array = []
	var rare: Array = []
	for d in ["000", "045", "090", "135", "180", "225", "270", "315"]:
		if g.sprite_meta("skeleton", "Leap", d) == null or g.get_tex("skeleton", "Leap", d) == null:
			missing.append(d)
		if g.sprite_meta("skeleton_rare", "Leap", d) != null:
			rare.append(d)
	check(missing.is_empty(), "T155: Bones' set has Leap_000-Leap_315 (missing %s)" % ", ".join(missing))
	check(rare.is_empty(), "T155: skeleton_rare has no Leap (has %s)" % ", ".join(rare))
	var meta = g.sprite_meta("skeleton", "Leap", "045")
	check(meta != null and int(meta[2]) == 8, "T155: the Leap is 8 frames")

func _t139b_stair() -> void:
	g.inv.hero_class = "saltbinder"
	g.talents.ranks = {"long_binding": 1}
	g.skills.teach(["bind_drowned"])
	g.hero_dead = false
	g.god_mode = true
	g.load_map("warrens", ">")
	g.abilities.clear()
	g.hero_mp = 100
	g.use_ability("bind_drowned")
	g.crew.raise_sailor(false)
	g.crew.raise_sailor(false)
	var was: Array = []
	for n: Dictionary in crew_up():
		n["hp"] = int(n["hp"]) - 2
		was.append(n["kind"] + str(n["hp"]))
	was.sort()
	var p: Dictionary = g.map_def["portals"][">"]
	g.load_map(p["to"], p["at"])     # what the stair does (main.gd's portal step)
	var now: Array = []
	var by := true
	for n: Dictionary in crew_up():
		now.append(n["kind"] + str(n["hp"]))
		by = by and g.cheb(n["pos"] - g.player) <= 3
	now.sort()
	check(g.map_id == "warrens_2" and was.size() == 3 and now == was and by, "he and his crew come down the stair, their HP kept (%s, %s)" % [now, was])
	check(g.crew.captain() != null and float(g.crew.captain()["life"]) > 1.0e8, "his time comes with him")
	g.clear_thralls()
	g.god_mode = false


# T152: the pool's landing ends the walk (owner: "Movement needs to be re-selected after rising from the pool"), in
# gym_arena (a bare 14 x 14 floor). Run 0: the hero walks to a tile 8 away; run 1: he walks to strike a fox 6 away.
# He jumps to the Captain's pool (4 tiles up) mid-step; after 1 s he stands on the pool's tile, with draw_grid and
# target on it and attack_target null; then a tap walks him as usual.
const HOME := Vector2i(3, 9)
const POOL := Vector2i(3, 5)
var p152 := {}
func _t152_start(run: int) -> void:
	if run == 0:
		g.load_map("gym_arena", "S")
	g.hero_dead = false
	g.god_mode = true
	g.talents.ranks = {}
	g.clear_thralls()
	g.halt_hero()
	g.abilities.clear()
	g.hero_mp = 100
	g.crew.pool_cd = 0.0
	g.crew.pool_t = 0.0
	g.player = HOME
	g.draw_grid = Vector2(HOME)
	g.target = HOME
	g.use_ability("bind_drowned")
	var cap = g.crew.captain()
	check(cap != null, "T152 run %d: the Captain up" % run)
	cap["pos"] = POOL
	cap["draw"] = Vector2(POOL)
	g.use_ability("bind_drowned")   # he comes to the hero; his old tile stays open as a pool
	check(g.crew.pool_t > 0.0 and g.crew.pool_tile == POOL, "T152 run %d: the pool open" % run)
	p152 = {"run": run, "jump_t": -1.0, "steps": 0, "last": HOME, "waited": 0.0, "tap": Vector2i(-1, -1), "tap_t": 0.0}
	if run == 0:
		g.target = HOME + Vector2i(8, 0)
	else:
		var foe: Dictionary = g.spawn_monster("fox", HOME + Vector2i(6, 0), false, false, false, 0.0)
		foe["hp"] = 100000
		foe["stun_t"] = 99.0
		p152["foe"] = foe
		g.attack_target = foe


func _t152_tick(delta: float) -> void:
	if float(p152["jump_t"]) < 0.0:   # walking: jump once he is two steps on and mid-way through the next
		p152["waited"] = float(p152["waited"]) + delta
		if g.player != p152["last"]:
			p152["steps"] = int(p152["steps"]) + 1
			p152["last"] = g.player
		if int(p152["steps"]) >= 2 and g.moving and not g.draw_grid.is_equal_approx(Vector2(g.player)):
			check(g.use_ability("bind_drowned"), "T152 run %d: the jump mid-step" % p152["run"])
			p152["jump_t"] = 0.0
		elif g.attacking or float(p152["waited"]) > 3.0:
			check(false, "T152 run %d: never caught him mid-step" % p152["run"])
			p152["jump_t"] = 0.0
		return
	if p152["tap"] == Vector2i(-1, -1):
		p152["jump_t"] = float(p152["jump_t"]) + delta
		if float(p152["jump_t"]) < 1.0:
			return
		check(g.player == POOL and g.draw_grid.is_equal_approx(Vector2(POOL)) and g.target == POOL and g.attack_target == null,
			"T152 run %d: 1 s after the jump he stands on the pool's tile (at %s, drawn %s, target %s, aim %s)"
			% [p152["run"], g.player, g.draw_grid, g.target, g.attack_target != null])
		p152["tap"] = POOL + Vector2i(3, -2)
		g.target = p152["tap"]   # a tap on the ground (main.gd's input sets the target)
		return
	p152["tap_t"] = float(p152["tap_t"]) + delta
	if g.player != p152["tap"] and float(p152["tap_t"]) < 2.0:
		return
	check(g.player == p152["tap"], "T152 run %d: a tap afterwards walks him as usual (at %s)" % [p152["run"], g.player])
	if p152.has("foe"):
		g.mobs.kill_monster(p152["foe"], false)
	if int(p152["run"]) == 0:
		_t152_start(1)
		return
	g.clear_thralls()
	g.god_mode = false
	step = 3
	finish()


# The ability used and its blows landed at once (they wait for their effect to reach the foe: blow.gd).
func use_now(id: String) -> bool:
	var used: bool = g.use_ability(id)
	g.land_blows()
	return used
