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
func _initialize() -> void:
	g = load("res://main.tscn").instantiate()
	root.add_child(g)
func _process(delta: float) -> bool:
	t += delta
	if t < 0.2:
		return false
	if phase == "warrens" and g.map_id == "saltmere":
		# walk from the town square to the cave, fighting whatever engages on the way
		if not g.quests.started:
			for n in g.npcs:
				if g.NPC_TYPES[n["kind"]].get("quest", false):
					g.talk_to_giver(n)   # take the quest before leaving town
			var shown: bool = g.quest_ui.visible
			g.quest_ui.accept_button.pressed.emit()
			print("quest taken: ", g.quests.started)
			print("PASS quest window" if shown and not g.quest_ui.visible and g.quests.started else "FAIL quest window: shown=%s" % shown)
		var foe = null
		if g.quests.started and not g.quests.is_complete(0) and g.attack_target == null:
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
			if g.NPC_TYPES[n["kind"]].get("quest", false):
				g.talk_to_giver(n)   # pay out the chain through the window's button
				for i in 3:
					if g.quest_ui.complete_button.visible:
						g.quest_ui.complete_button.pressed.emit()
		print("PASS quest" if g.quests.all_done() else "FAIL quest: turned_in=%d progress=%s" % [g.quests.turned_in, g.quests.progress])
		print("PASS level" if g.inv.level > 1 else "FAIL level: still level 1 (xp %d)" % g.inv.xp)
		var tp_before: int = g.inv.talent_points()
		g.toggle_talents()
		var shown_t: bool = g.talents_ui.visible
		var dmg_before: int = g.inv.level_dmg()
		g.talents_ui.buttons["strong_arm"].pressed.emit()
		var tok: bool = tp_before == g.inv.level - 1 and shown_t and g.inv.talent_points() == tp_before - 1 \
			and g.inv.level_dmg() == dmg_before + 1
		g.inv.load_save()   # the spent point survives a reload
		tok = tok and g.inv.talent_rank("strong_arm") == 1
		print("PASS talents" if tok else "FAIL talents: points %d, shown %s, rank %d" % [tp_before, shown_t, g.inv.talent_rank("strong_arm")])
		quit(0 if g.inv.level > 1 and g.quests.all_done() and tok else 1)
	if t > 900:
		print("TIMEOUT deaths=%d" % deaths)
		print("FAIL playthrough: did not finish within 900 s of game time")
		quit(1)
	return false
