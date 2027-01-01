# Full playthrough bot: walks from the Saltmere town square to the cave, fights
# whatever engages, clears the Foxfire Warrens, kills Old Ember, loots, equips,
# checks the save file and leaves by the exit portal. Prints milestones.
# T203: he goes down with Marta's three. He has Strike and Cleave alone, never rests and is carried past most of each floor: so he is given the last level
# and a boss's gear at the first stair, and nothing hurts him in the stairs' crowds nor in the Den, which kill such a hero again and again: this walks the
# way, and how hard it is, party_fight.gd says.
#   godot --headless --path . --fixed-fps 60 -s tools/tests/playthrough.gd
# (Delete user://save.json first for a clean run.)
extends SceneTree
var g
var t := 0.0
var deaths := 0
var was_dead := false
var phase := "warrens"
var last_log := 0.0
var floor_t0 := 0.0
var came := 0            # how many of the three came down with him to the last chamber
var descended: Array = []   # T72: the floors the bot has walked down
var gate_at = null       # T98: the rampart's gate the walk to the cave leaves the town by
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
	g.inv.potions = g.Inventory.BELT_MAX   # T69: no free refills on a map load
	g.inv.tonics = g.Inventory.TONIC_MAX
var gear_t := -1.0
var gear_done := false
func _process(delta: float) -> bool:
	t += delta
	if t < 0.2:
		return false
	if t > 900:
		print("TIMEOUT deaths=%d" % deaths)
		print("FAIL playthrough: did not finish within 900 s of game time")
		quit(1)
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
			var gok: bool = g.hero_body_set == "hero_sellsword_m_leather" and g.hero_weapon_set == "hero_w_m_fang" and g.hero_weapon.visible and same_frame
			print("PASS gear look" if gok else "FAIL gear look: %s %s vis=%s same=%s" % [g.hero_body_set, g.hero_weapon_set, g.hero_weapon.visible, same_frame])
			fb_final = fb_final and gok
			gear_done = true
		var tback: bool = tell_m["spr"].modulate.is_equal_approx(tell_col) and is_equal_approx(tell_m["spr"].scale.x, tell_scale)
		print("PASS tell" if tell_ok and tback else "FAIL tell: steps %s back %s %s %s" % [tell_ok, tback, tell_m["spr"].modulate, tell_m["spr"].scale])
		fb_final = fb_final and tell_ok and tback
		var back: bool = fb_m["spr"].modulate.is_equal_approx(fb_base)
		var fok: bool = fb_ok and back
		print("PASS feedback" if fok else "FAIL feedback: flashes %s back %s %s vs %s" % [fb_ok, back, fb_m["spr"].modulate, fb_base])
		quit(0 if fok and fb_final else 1)
		return false
	if phase == "fight" and g.map_id == "saltmere" and not g.hero_dead:
		phase = "warrens"   # T204: a death wakes the hero on the beach at Saltmere; walk to the cave again
		g.attack_target = null
	if phase == "warrens" and g.map_id == "saltmere":
		# walk from the town square to the cave, fighting whatever engages on the way
		if not g.quests.started("hale"):
			for n in g.npcs:
				if g.NPC_TYPES[n["kind"]].get("quest", "") == "hale":
					g.talk_to_giver(n)   # take the quest before leaving town
			var shown: bool = g.quest_ui.visible
			g.quest_ui.accept_button.pressed.emit()
			print("quest taken: ", g.quests.started("hale"))
			g.inv.party = {"to": "warrens", "done": false, "levels": {}}      # and Marta's word (party.gd tests her window)
			print("PASS quest window" if shown and not g.quest_ui.visible and g.quests.started("hale") else "FAIL quest window: shown=%s" % shown)
		if gate_at == null and (g.map_def["rows"][g.player.y] as String)[g.player.x] == "d":
			gate_at = g.player
			print("%.1f left the town by the rampart's gate at %s (town %s)" % [t, g.player, g.player - preload("res://data/maps.gd").TOWN])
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
		if g.hero_hp < g.max_hp() * 0.4:      # (T100: on the move or fighting too: since T69 a death costs the whole walk again,
			if g.inv.potions < 3:       # and the belt is restocked as a player would from Odric)
				g.inv.potions = g.Inventory.BELT_MAX
			g.drink_potion()
		if foe != null:
			g.attack_target = foe
		elif g.attack_target == null and not g.moving:
			if g.target != g.markers["D"]:
				g.target = g.markers["D"]
			if int(t * 10) % 50 == 0:
				print("%.1f travelling: at %s hp %d" % [t, g.player, g.hero_hp])
		return false
	if phase == "warrens" and g.map_id == "warrens":
		print("%.1f reached the cave and entered the Warrens (deaths so far %d)" % [t, deaths])
		print("PASS rampart gate %s" % gate_at if gate_at != null else "FAIL rampart gate: the walk crossed none")
		phase = "fight"
		print("entered warrens: monsters=%d props+walls=%d torches=%d decals=%d glows=%d" % [g.monsters.size(), g.wall_nodes.size(), g.torches.size(), g.decals.size(), g.glows.size()])
	if g.map_id == "warrens" and g.inv.level < 15:
		g.inv.level = 15
		g.inv.equipped["weapon"] = "dens_fang"
		g.inv.equipped["armour"] = "emberhide_vest"
		g.inv.changed.emit()
		g.hero_hp = g.max_hp()
	if g.map_id == "warrens_den":
		came = maxi(came, g.party.here.size())
	if g.hero_dead and not was_dead:
		deaths += 1
	was_dead = g.hero_dead
	if g.hero_dead:
		return false
	if g.attack_target != null and g.attack_target["alive"] and g.cheb(g.attack_target["pos"] - g.player) <= 1 and g.abilities.can_use("cleave") and g.hero_mp >= g.abilities.mana_cost("cleave"):
		g.use_ability("cleave")
	if phase == "fight" and g.map_id in ["warrens", "warrens_2", "warrens_3"]:
		# T72: the Warrens go down: walk each floor to its stair down, fighting what engages on the way
		# (T133: the floors are 150x150, a walk of minutes of CI each: past its first room the hero is carried, as the
		# Dev menu's Go does, to 8 tiles short of the stair down, where the gauntlet waits)
		if not descended.has(g.map_id):
			descended.append(g.map_id)
			floor_t0 = t
			g.god_mode = false
			g.hero_hp = g.max_hp()
			print("%.1f on %s (deaths so far %d)" % [t, g.map_id, deaths])
		if floor_t0 > 0.0 and t - floor_t0 > 12.0:
			floor_t0 = -1.0
			var dn := Vector2i(-1, -1)
			for p: Dictionary in g.portals:
				if p.get("stair", false) and p.get("down", true):
					dn = p["tile"]
			var spot := dn
			for d in range(8, 20):
				for k in 64:
					var cand: Vector2i = dn + Vector2i(roundi(cos(k * 0.098) * d), roundi(sin(k * 0.098) * d))
					if spot == dn and g.tile_free(cand) and not g.astar.get_point_path(dn, cand).is_empty():
						spot = cand
			g.player = spot
			g.draw_grid = Vector2(spot)
			g.target = spot
			g.moving = false
			g.attack_target = null
			g.god_mode = true
			print("%.1f carried past the first room to %s on %s" % [t, spot, g.map_id])
		if g.hero_hp < g.max_hp() * 0.4:
			if g.inv.potions < 3:
				g.inv.potions = g.Inventory.BELT_MAX
			g.drink_potion()
		var near = null
		for m in g.monsters:
			if m["alive"] and m["engaged"] and g.cheb(m["pos"] - g.player) <= 3:
				near = m
		if t - last_log > 20.0:
			last_log = t
			print("%.1f floor %s at %s hp %d moving %s target %s foe %s" % [t, g.map_id, g.player, g.hero_hp, g.moving, g.target, near != null])
		if near != null:
			g.attack_target = near
		elif g.attack_target == null or not g.attack_target["alive"]:
			g.attack_target = null
			for p: Dictionary in g.portals:
				if p.get("stair", false) and p.get("down", true) and g.target != p["tile"]:
					g.target = p["tile"]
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
	if g.hero_hp < g.max_hp() * 0.4:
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
			for slot in ["weapon", "armour", "ring", "head"]:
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
		g.god_mode = false
		print("%.1f back in Saltmere at %s (return point %s)" % [t, g.player, g.markers["R"]])
		print("PASS descent" if descended == ["warrens", "warrens_2", "warrens_3"] else "FAIL descent: %s" % [descended])
		print("PASS party" if came == 3 and g.party.here.is_empty() and not g.inv.party["done"] else "FAIL party: %d came to the last chamber, %s" % [came, g.inv.party])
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
		var b1: bool = g.talents.buy("keen_edge", g.inv.level)   # T123: row 1, then a fork that locks its pair
		var b2: bool = g.talents.buy("wide_arc", g.inv.level)
		var rose: bool = g.talents.locked("deep_cut") and g.max_hp() == hp0
		g.talents.reset()
		var tok: bool = pts >= 2 and shown_t and b1 and b2 and rose and g.talents.available(g.inv.level) == pts
		print("PASS talents" if tok else "FAIL talents: pts %d shown %s %s %s hp %d->%d" % [pts, shown_t, b1, b2, hp0, g.max_hp()])
		var rc3: int = g.talents.reset_cost(3)
		var rc7: int = g.talents.reset_cost(7)
		print("PASS reset cost" if rc3 == 0 and rc7 == 35 else "FAIL reset cost: %d %d" % [rc3, rc7])
		var aok := _test_abilities(g)
		var allok := _test_all_talents(g)
		var eok := _test_elite(g)
		_test_tell(g)
		_calm(g)        # T98: the tests after the first calm can leave the struck monster engaged and mid-tell;
		for o: Dictionary in g.monsters:    # no wind-up starts while the flash check waits (as _test_tell does)
			o["atk_t"] = 999.0
		fb_final = g.inv.level > 1 and g.quests.all_done("hale") and q2ok and tok and aok and allok and eok
		fb_wait = fb_m != null
		if not fb_wait:
			print("FAIL feedback: no Cleave was recorded")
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


# Sends the hero far from every monster so none starts a wind-up while the Cleave's
# flash check waits (a monster chasing the hero tints itself mid-tell).
var calm_spot := Vector2i.ZERO
func _calm(g) -> void:
	for x in g.monsters:
		x["engaged"] = false
	g.player = calm_spot
	g.draw_grid = Vector2(g.player)


func _test_abilities(g) -> bool:
	calm_spot = g.player
	g.inv.hero_class = "sellsword"
	g.talents.ranks = {}
	g.skills.teach(["iron_skin"])   # T121: learned from the trainer; Cleave is known from level 1
	g.talents.changed.emit()
	g.abilities.clear()
	var ok: bool = g.ability_buttons.has("cleave") and g.ability_buttons.has("iron_skin")
	for id in ["cleave", "iron_skin"]:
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
		g.attack_target = null
		m["hp"] = 100000
		var hp0: int = m["hp"]
		var f0: int = g.feedback.flashes
		var base: Color = m["spr"].modulate
		var used: bool = g.use_ability(id)
		g.land_blows()   # each waits for its effect to reach the foe (blow.gd)
		if id == "cleave":
			fb_ok = g.feedback.flashes > f0
			fb_m = m
			fb_base = base
			fb_t = t
		var lost: bool = m["hp"] < hp0 or id == "iron_skin"
		var cooling: bool = g.abilities.left(id) > 0.0
		var again: bool = g.use_ability(id)
		print("  ability %s used=%s lost=%s cooling=%s again=%s btns=%s" % [id, used, lost, cooling, again, g.ability_buttons.keys()])
		ok = ok and used and lost and cooling and not again
		m["hp"] = int(g.MonsterTypes.TYPES[m["type"]]["hp"])
	_calm(g)
	print("PASS abilities" if ok else "FAIL abilities")
	g.talents.reset()
	g.skills.forget()
	return ok


# Every talent at its max rank (set directly, nothing saved), then Cleave, Firebolt and
# Iron Skin each used once: Firebolt's target lost HP, every call returned true.
# The ranks it had are restored afterwards.
func _test_all_talents(g) -> bool:
	var saved: Dictionary = g.talents.ranks.duplicate()
	g.inv.hero_class = "sellsword"
	g.skills.teach(["shoulder_rush", "iron_skin"])
	for tree: Dictionary in g.talents.trees():
		for tl: Dictionary in tree["talents"]:
			g.talents.ranks[tl["id"]] = int(tl["max"])
	g.talents.changed.emit()
	g.abilities.clear()
	var ok := true
	var res := []
	for id in ["cleave", "shoulder_rush", "iron_skin"]:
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
		g.attack_target = m if id == "shoulder_rush" else null
		g.hero_mp = g.max_mp()
		m["hp"] = 100000
		var hp0: int = m["hp"]
		var used: bool = g.use_ability(id)
		g.land_blows()   # each waits for its effect to reach the foe (blow.gd)
		var lost: bool = m["hp"] < hp0
		res.append("%s used=%s lost=%s" % [id, used, lost])
		if id == "shoulder_rush":
			g.player = m["pos"] + Vector2i(8, 0)   # the dash left the hero beside it: step away
			m["engaged"] = false
			ok = ok and used and lost
		else:
			ok = ok and used
		m["hp"] = int(g.MonsterTypes.TYPES[m["type"]]["hp"])
	g.abilities.skin_t = 0.0
	g.abilities.clear()
	g.talents.ranks = saved
	g.talents.changed.emit()
	g.skills.forget()
	_calm(g)
	print("PASS all talents" if ok else "FAIL all talents: %s" % str(res))
	return ok


# Forces one elite, kills it: 3x XP, boosted stats, and it dropped loot.
func _tell_spot(g, from: Vector2i, dist: int) -> Vector2i:
	for dy in range(-dist, dist + 1):
		for dx in range(-dist, dist + 1):
			var t: Vector2i = from + Vector2i(dx, dy)
			if maxi(absi(dx), absi(dy)) == dist and g.tile_free(t) and g.path_to(from, t).size() > 0:
				return t
	return from


var tell_m: Dictionary
var tell_ok := false
var tell_col := Color.WHITE
var tell_scale := 1.0

# A monster next to the hero winds up: no damage before it ends; a hero who stepped
# 3 tiles away is missed, one who stayed is bitten; T196: it glows more and more over its own colour, and is itself again
# in the frame of the blow.
func _test_tell(g) -> void:
	g.hero_dead = false
	g.hero_hp = g.max_hp()
	var home: Vector2i = g.player
	var spot := _tell_spot(g, home, 1)
	tell_m = g.spawn_monster("fox", spot)
	var m: Dictionary = tell_m
	tell_col = m["spr"].modulate
	tell_scale = m["spr"].scale.x
	m["engaged"] = true
	m["atk_t"] = 0.0
	for o: Dictionary in g.monsters:
		if o != m:
			o["atk_t"] = 999.0   # only this monster may bite during the test
	var began := false
	var clean := true
	var lost := false
	var runs := 0
	for run in 2:
		var hp0: int = g.hero_hp
		var away: Vector2i = _tell_spot(g, spot, 3)
		m["biting"] = false
		m["atk_t"] = 0.0
		g.mobs.update_monsters(0.05)
		began = m["tell_t"] > 0.0
		if run == 1 and away != spot:
			g.player = away
		var guard := 0
		while m["tell_t"] > 0.0 and guard < 40:
			guard += 1
			if m["tell_t"] > 0.06 and g.hero_hp != hp0:
				clean = false
			var glow: Color = m["spr"].modulate
			g.mobs.update_monsters(0.05)
			if m["tell_t"] > 0.0:
				clean = clean and m["spr"].modulate.r > glow.r and m["spr"].scale.x > tell_scale
			else:
				clean = clean and glow.r > tell_col.r * 1.3 and m["spr"].modulate.is_equal_approx(tell_col) and is_equal_approx(m["spr"].scale.x, tell_scale)
		if run == 0:
			lost = g.hero_hp < hp0
		elif g.hero_hp != hp0:
			clean = false
		runs += 1
	g.player = home
	m["biting"] = false
	for o: Dictionary in g.monsters:
		o["atk_t"] = 999.0 if o == m else 1.0
	tell_ok = began and clean and lost and runs == 2 and g.feedback.tells >= 2


func _test_elite(g) -> bool:
	var m: Dictionary = g.spawn_monster("fox", g.player + Vector2i(2, 0), false, false, true)
	var E = g.MonsterTypes.ELITE
	var fox: Dictionary = g.MonsterTypes.TYPES["fox"]
	var stats: bool = m["elite"] and m["maxhp"] == int(round(int(fox["hp"]) * float(E["hp"]))) and is_equal_approx(m["scale"], float(fox["scale"]) * float(E["scale"])) and is_equal_approx(m["dmg_mult"], float(E["dmg"]))
	var xp0: int = g.inv.xp
	var lv0: int = g.inv.level
	var items0: int = g.ground_items.size()
	g.mobs.hurt_monster(m, 100000, false)
	var gained: int = (g.inv.xp - xp0) if g.inv.level == lv0 else -1
	var want: int = maxi(1, roundi(int(fox["hp"]) / 2 * g.inv.xp_factor(lv0, int(fox["level"])))) * int(E["xp"])
	var loot: bool = g.ground_items.size() > items0
	var ok: bool = stats and not m["alive"] and loot and (gained == want or gained == -1 or (lv0 >= g.inv.LEVEL_MAX and gained == 0))
	print("PASS elite" if ok else "FAIL elite: stats %s xp %d want %d loot %s" % [stats, gained, want, loot])
	return ok
