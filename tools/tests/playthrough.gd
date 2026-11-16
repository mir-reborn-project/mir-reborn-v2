# Full playthrough bot: walks from the Saltmere town square to the cave, fights
# whatever engages, clears the Foxfire Warrens, kills Old Ember, loots, equips,
# checks the save file and leaves by the exit portal. Prints milestones.
#   godot --headless --path . --fixed-fps 60 -s tools/tests/playthrough.gd
# (Delete user://save.json first for a clean run.)
extends SceneTree
var g
var t := 0.0
var deaths := 0
var was_dead := false
var phase := "warrens"
var fb_m = null          # monster struck by the Cleave test
var fb_base := Color.WHITE
var fb_flashes := 0
var fb_t := 0.0
var fb_ok := true
var fb_wait := false
var fb_final := false
func _initialize() -> void:
	g = load("res://main.tscn").instantiate()
	root.add_child(g)
var gear_t := -1.0
var gear_done := false
func _process(delta: float) -> bool:
	t += delta
	if t < 0.2:
		return false
	if fb_wait:
		# one second after the Cleave: the struck monster must be back at its old tint
		if t - fb_t < 1.0:
			return false
		if gear_t < 0.0:
			# equip an armour and a weapon directly; checked a frame later
			g.inv.equipped["armour"] = "studded_leather"
			g.inv.equipped["weapon"] = "dens_fang"
			g.inv.changed.emit()
			gear_t = t
			return false
		if not gear_done:
			var hb: Rect2 = g.hero.region_rect
			var wb: Rect2 = g.hero_weapon.region_rect
			var same_frame: bool = is_equal_approx(hb.position.x / hb.size.x, wb.position.x / wb.size.x) and is_equal_approx(hb.position.y / hb.size.y, wb.position.y / wb.size.y)
			var gok: bool = g.hero_body_set == "hero_leather" and g.hero_weapon_set == "hero_w_fang" and g.hero_weapon.visible and same_frame
			print("PASS gear look" if gok else "FAIL gear look: %s %s vis=%s same=%s" % [g.hero_body_set, g.hero_weapon_set, g.hero_weapon.visible, same_frame])
			fb_final = fb_final and gok
			gear_done = true
		if not _tell_step():
			return false
		fb_final = fb_final and tell_ok
		var back: bool = fb_m["spr"].modulate.is_equal_approx(fb_base)
		var fok: bool = fb_ok and back
		print("PASS feedback" if fok else "FAIL feedback: flashes %s back %s %s vs %s" % [fb_ok, back, fb_m["spr"].modulate, fb_base])
		quit(0 if fok and fb_final else 1)
		return false
	if phase == "warrens" and g.map_id == "saltmere":
		# walk from the town square to the cave, fighting whatever engages on the way
		if not g.quests.started("hale"):
			for n in g.npcs:
				if g.NPC_TYPES[n["kind"]].get("quest", "") == "hale":
					g.talk_to_giver(n)   # take the quest before leaving town
			var shown: bool = g.quest_ui.visible
			g.quest_ui.accept_button.pressed.emit()
			print("quest taken: ", g.quests.started("hale"))
			print("PASS quest window" if shown and not g.quest_ui.visible and g.quests.started("hale") else "FAIL quest window: shown=%s" % shown)
		var foe = null
		if g.quests.started("hale") and not g.quests.is_complete("hale", 0) and g.attack_target == null:
			var bd2 := 9999.0
			for m in g.monsters:
				if m["alive"] and m["type"] == "fox":
					var d2: float = Vector2(m["pos"] - g.player).length()
					if d2 < bd2:
						bd2 = d2
						foe = m
		for m in g.monsters:
			if m["alive"] and m["engaged"] and g.cheb(m["pos"] - g.player) <= 3:
				foe = m
		if foe != null:
			g.attack_target = foe
		elif g.attack_target == null and not g.moving:
			if g.hero_hp < 35:
				g.drink_potion()
			if g.target != g.markers["D"]:
				g.target = g.markers["D"]
			if int(t * 10) % 50 == 0:
				print("%.1f travelling: at %s hp %d" % [t, g.player, g.hero_hp])
		return false
	if phase == "warrens" and g.map_id == "warrens":
		print("%.1f reached the cave and entered the Warrens (deaths so far %d)" % [t, deaths])
		phase = "fight"
		print("entered warrens: monsters=%d props+walls=%d torches=%d decals=%d glows=%d" % [g.monsters.size(), g.wall_nodes.size(), g.torches.size(), g.decals.size(), g.glows.size()])
	if g.hero_dead and not was_dead:
		deaths += 1
	was_dead = g.hero_dead
	if g.hero_dead:
		return false
	var boss = null
	for m in g.monsters:
		if m["boss"]:
			boss = m
	if boss != null and boss["cast"] != null:
		var tiles = boss["cast"]["tiles"]
		if g.player in tiles or g.target in tiles:
			var best = null
			var bd := 99
			for ft in g.floor_tiles:
				if ft in tiles or not g.tile_free(ft):
					continue
				var d: int = g.cheb(ft - g.player)
				if d < bd:
					bd = d
					best = ft
			g.attack_target = null
			g.target = best
		return false
	if g.hero_hp < 35:
		g.drink_potion()
	if g.attack_target == null and not g.moving and phase in ["fight", "loot"]:
		var best = null
		var bd := 999.0
		for m in g.monsters:
			if not m["alive"]:
				continue
			var d: float = Vector2(m["pos"] - g.player).length() - (20.0 if m["engaged"] else 0.0) + (8.0 if m["boss"] else 0.0)
			if d < bd:
				bd = d
				best = m
		if best != null:
			g.attack_target = best
	if g.cleared and phase == "fight":
		phase = "loot"
		print("%.1f CLEARED deaths=%d gold=%d bag=%s" % [t, deaths, g.inv.gold, g.inv.bag])
		var names = []
		for gi in g.ground_items:
			names.append("%s%s@%s" % [gi["id"], "(%d)" % gi["gold"] if gi["id"] == "gold" else "", gi["tile"]])
		print("  on ground: ", names)
	if phase == "loot" and not g.moving and g.attack_target == null:
		var left = []
		for gi in g.ground_items:
			left.append(gi)
		if left.is_empty() or t > 400:
			print("%.1f looted: gold=%d potions=%d bag=%s" % [t, g.inv.gold, g.inv.potions, g.inv.bag])
			print("  before equip: ", g.stats_text())
			for slot in ["weapon", "armour", "ring"]:
				for i in g.inv.bag.size():
					if g.Inventory.info(g.inv.bag[i])["slot"] == slot:
						g.inv.equip(i)
						break
			print("  after equip:  ", g.stats_text(), " equipped=", g.inv.equipped)
			print("  save exists: ", FileAccess.file_exists("user://save.json"), " -> ", FileAccess.get_file_as_string("user://save.json"))
			phase = "exit"
			for p in g.portals:
				if p.get("needs_clear", false):
					g.target = p["tile"]
		elif g.player == g.target:
			g.target = left[0]["tile"]
	if phase == "exit" and g.map_id == "saltmere":
		print("%.1f back in Saltmere at %s (return point %s)" % [t, g.player, g.markers["R"]])
		print("PASS playthrough")
		for n in g.npcs:
			if g.NPC_TYPES[n["kind"]].get("quest", "") == "hale":
				g.talk_to_giver(n)   # pay out the chain through the window's button
				for i in 3:
					if g.quest_ui.complete_button.visible:
						g.quest_ui.complete_button.pressed.emit()
		print("PASS quest" if g.quests.all_done("hale") else "FAIL quest: turned_in=%d progress=%s" % [g.quests.turned_in("hale"), g.quests.recs["hale"]["progress"]])
		var q2ok := _test_chain2(g)
		print("PASS level" if g.inv.level > 1 else "FAIL level: still level 1 (xp %d)" % g.inv.xp)
		var pts: int = g.talents.available(g.inv.level)
		var hp0: int = g.max_hp()
		g.toggle_talents()
		var shown_t: bool = g.talent_ui.visible
		var b1: bool = g.talents.buy("iron_skin", g.inv.level)
		var b2: bool = g.talents.buy("toughness", g.inv.level)
		var rose: bool = g.max_hp() == hp0 + 15
		g.talents.reset()
		var tok: bool = pts >= 2 and shown_t and b1 and b2 and rose and g.talents.available(g.inv.level) == pts
		print("PASS talents" if tok else "FAIL talents: pts %d shown %s %s %s hp %d->%d" % [pts, shown_t, b1, b2, hp0, g.max_hp()])
		var rc3: int = g.talents.reset_cost(3)
		var rc7: int = g.talents.reset_cost(7)
		print("PASS reset cost" if rc3 == 0 and rc7 == 70 else "FAIL reset cost: %d %d" % [rc3, rc7])
		var aok := _test_abilities(g)
		var allok := _test_all_talents(g)
		var eok := _test_elite(g)
		fb_final = g.inv.level > 1 and g.quests.all_done("hale") and q2ok and tok and aok and allok and eok
		fb_wait = fb_m != null
		if not fb_wait:
			print("FAIL feedback: no Cleave was recorded")
			quit(1)
	if t > 900:
		print("TIMEOUT deaths=%d" % deaths)
		print("FAIL playthrough: did not finish within 900 s of game time")
		quit(1)
	return false


# Cleave and Firebolt, each used once on a monster: it lost HP, the ability went on
# cooldown, a second press during cooldown did nothing.
# Tolvar's chain: window, accept, a "reach hollow" note, Hale's record untouched, old-format save.
func _test_chain2(g) -> bool:
	var hale_before: String = JSON.stringify(g.quests.recs["hale"])
	for n in g.npcs:
		if g.NPC_TYPES[n["kind"]].get("quest", "") == "tolvar":
			g.talk_to_giver(n)
	var shown: bool = g.quest_ui.visible and g.quest_ui.chain == "tolvar"
	g.quest_ui.accept_button.pressed.emit()
	g.quests.note("reach", "hollow")
	var done: bool = g.quests.started("tolvar") and g.quests.is_complete("tolvar", 0)
	var same: bool = JSON.stringify(g.quests.recs["hale"]) == hale_before
	var old := preload("res://quests.gd").new()
	old.load_dict({"started": true, "turned_in": 2, "progress": [3, 1, 0]})
	var oldok: bool = old.started("hale") and old.turned_in("hale") == 2 and not old.started("tolvar")
	var ok: bool = shown and done and same and oldok
	print("PASS quest chain 2" if ok else "FAIL quest chain 2: shown %s done %s same %s old %s" % [shown, done, same, oldok])
	return ok


func _test_abilities(g) -> bool:
	g.talents.ranks = {"cleave": 1, "firebolt": 1}
	g.talents.changed.emit()
	g.abilities.clear()
	var ok: bool = g.ability_buttons.has("cleave") and g.ability_buttons.has("firebolt")
	for id in ["cleave", "firebolt"]:
		var m: Dictionary = {}
		for x in g.monsters:
			if x["alive"] and not x["boss"]:
				m = x
				break
		if m.is_empty():
			print("FAIL abilities: no monster to test on")
			return false
		g.player = m["pos"] + Vector2i(1, 0) if id == "cleave" else m["pos"] + Vector2i(3, 0)
		g.hero_dead = false
		g.attack_target = m if id == "firebolt" else null
		m["hp"] = 100000
		var hp0: int = m["hp"]
		var f0: int = g.feedback.flashes
		var base: Color = m["spr"].modulate
		var used: bool = g.use_ability(id)
		if id == "cleave":
			fb_ok = g.feedback.flashes > f0
			fb_m = m
			fb_base = base
			fb_t = t
		var lost: bool = m["hp"] < hp0
		var cooling: bool = g.abilities.left(id) > 0.0
		var again: bool = g.use_ability(id)
		print("  ability %s used=%s lost=%s cooling=%s again=%s btns=%s" % [id, used, lost, cooling, again, g.ability_buttons.keys()])
		ok = ok and used and lost and cooling and not again
		m["hp"] = int(g.MonsterTypes.TYPES[m["type"]]["hp"])
	print("PASS abilities" if ok else "FAIL abilities")
	g.talents.reset()
	return ok


# Every talent at its max rank (set directly, nothing saved), then Cleave, Firebolt and
# Iron Skin each used once: Firebolt's target lost HP, every call returned true.
# The ranks it had are restored afterwards.
func _test_all_talents(g) -> bool:
	var saved: Dictionary = g.talents.ranks.duplicate()
	for tree: Dictionary in g.talents.Data.TREES:
		for tl: Dictionary in tree["talents"]:
			g.talents.ranks[tl["id"]] = int(tl["max"])
	g.talents.changed.emit()
	g.abilities.clear()
	var ok := true
	var res := []
	for id in ["cleave", "firebolt", "iron_skin"]:
		var m: Dictionary = {}
		for x in g.monsters:
			if x["alive"] and not x["boss"]:
				m = x
				break
		if m.is_empty():
			print("FAIL all talents: no monster to test on")
			ok = false
			break
		g.player = m["pos"] + Vector2i(1, 0) if id == "cleave" else m["pos"] + Vector2i(3, 0)
		g.hero_dead = false
		g.attack_target = m if id == "firebolt" else null
		m["hp"] = 100000
		var hp0: int = m["hp"]
		var used: bool = g.use_ability(id)
		var lost: bool = m["hp"] < hp0
		res.append("%s used=%s lost=%s" % [id, used, lost])
		if id == "firebolt":
			ok = ok and used and lost
		else:
			ok = ok and used
		m["hp"] = int(g.MonsterTypes.TYPES[m["type"]]["hp"])
	g.abilities.skin_t = 0.0
	g.abilities.clear()
	g.talents.ranks = saved
	g.talents.changed.emit()
	print("PASS all talents" if ok else "FAIL all talents: %s" % str(res))
	return ok


# Forces one elite, kills it: 3x XP, boosted stats, and it dropped loot.
func _test_elite(g) -> bool:
	var m: Dictionary = g.spawn_monster("fox", g.player + Vector2i(2, 0), false, false, true)
	var E = g.MonsterTypes.ELITE
	var fox: Dictionary = g.MonsterTypes.TYPES["fox"]
	var stats: bool = m["elite"] and m["maxhp"] == int(round(int(fox["hp"]) * float(E["hp"]))) and is_equal_approx(m["scale"], float(fox["scale"]) * float(E["scale"])) and is_equal_approx(m["dmg_mult"], float(E["dmg"]))
	var xp0: int = g.inv.xp
	var lv0: int = g.inv.level
	var items0: int = g.ground_items.size()
	g.hurt_monster(m, 100000, false)
	var gained: int = (g.inv.xp - xp0) if g.inv.level == lv0 else -1
	var want: int = int(fox["hp"]) / 2 * int(E["xp"])
	var loot: bool = g.ground_items.size() > items0
	var ok: bool = stats and not m["alive"] and loot and (gained == want or gained == -1)
	print("PASS elite" if ok else "FAIL elite: stats %s xp %d want %d loot %s" % [stats, gained, want, loot])
	return ok


# Attack tell, one frame at a time. Stage 0/2: place a fox next to the hero; stage 1/3:
# watch it (wind-up began, no damage before it ended; the one the hero stayed beside
# bit, the one he left (moved 3 tiles) did not); stage 4: a second after, tint and
# scale are back to normal. Returns true when finished.
var tell_stage := 0
var tell_ok := true
var tell_m = null
var tell_hp := 0
var tell_pos := Vector2i.ZERO
var tell_began := false
var tell_early := false
var tell_base := Color.WHITE
var tell_scale := Vector2.ONE
var tell_t0 := 0.0
func _tell_step() -> bool:
	if tell_stage == 5:
		return true
	if tell_stage < 4:
		if tell_stage % 2 == 1:
			g.player = tell_pos   # the bot's hero must not wander off during the test
		for o in g.monsters:   # nobody else may bite during the test
			if not is_same(o, tell_m):
				o["atk_t"] = 99.0
	if tell_stage == 0 or tell_stage == 2:
		for o in g.monsters:   # cancel any wind-up already running
			o["tell_t"] = -1.0
			o["atk_t"] = 99.0
		g.hero_dead = false
		g.hero_hp = g.max_hp()
		g.attack_target = null
		var spot: Vector2i = g.player + Vector2i(1, 0)
		if not g.tile_free(spot):
			spot = g.player + Vector2i(-1, 0)
		tell_m = g.spawn_monster("fox", spot, false, false, false)
		tell_m["engaged"] = true
		tell_m["atk_t"] = 0.0
		tell_m["dmg_mult"] = 1.0
		tell_hp = g.hero_hp
		tell_pos = g.player
		tell_began = false
		tell_early = false
		tell_base = tell_m["spr"].modulate
		tell_scale = tell_m["spr"].scale
		tell_t0 = t
		tell_stage += 1
		return false
	if tell_stage == 1 or tell_stage == 3:
		if not tell_began and tell_m["tell_t"] >= 0.0:
			tell_began = true
			if tell_stage == 3:
				tell_pos += Vector2i(3, 0)   # step away as the wind-up starts
		if tell_began and tell_m["tell_t"] >= 0.0 and g.hero_hp < tell_hp:
			tell_early = true
		if tell_began and tell_m["tell_t"] < 0.0:
			var lost: bool = g.hero_hp < tell_hp
			var ok: bool = not tell_early and (lost if tell_stage == 1 else not lost)
			tell_ok = tell_ok and ok
			print("  tell %s: began %s early %s lost %s hp %d/%d m %s p %s" % ["stay" if tell_stage == 1 else "leave", tell_began, tell_early, lost, g.hero_hp, tell_hp, tell_m["pos"], g.player])
			tell_t0 = t
			if tell_stage == 1:
				g.hurt_monster(tell_m, 100000, false)
				tell_stage = 2
			else:
				tell_stage = 4
			return false
		if t - tell_t0 > 5.0:
			tell_ok = false
			print("FAIL tell: no wind-up began")
			tell_stage = 5
			return true
		return false
	if tell_stage == 4:
		if t - tell_t0 < 1.0:
			return false
		var back: bool = tell_m["spr"].modulate.is_equal_approx(tell_base) and tell_m["spr"].scale.is_equal_approx(tell_scale)
		tell_ok = tell_ok and back
		print("PASS tell" if tell_ok else "FAIL tell: back to normal %s" % back)
		g.hurt_monster(tell_m, 100000, false)
		tell_stage = 5
		return true
	return true
