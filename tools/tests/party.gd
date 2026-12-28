# The party (T201, party.gd): Marta is asked, the word is saved, and three wait inside; each class's three, their clothes and level; the
# word outlives a death, a salt and the game closed, and ends with the boss dead and the hero home, or with the other dungeon asked for; they
# never leave a dungeon; every floor of both dungeons is walked with them and nobody is left behind or stands on a stair; a hero they
# shut in gets through; they wake nothing, strike his foe first, fall and stay down; an old save has no party; the HUD's bars.
#   godot --headless --path . --fixed-fps 60 -s tools/tests/party.gd
#   WALK=warrens (or hollow, none) walks only that dungeon; WALK=warrens_3 that floor alone.
extends SceneTree
const Party := preload("res://data/party.gd")
const SaveFile := preload("res://savefile.gd")
const FILES := ["user://save.json", "user://talents.json", "user://quests.json", "user://skills.json"]
const FLOORS := {"warrens": ["warrens", "warrens_2", "warrens_3", "warrens_den"], "hollow": ["hollow", "hollow_2", "hollow_3", "hollow_4", "hollow_chamber"]}
var g
var was := {}
var bad := 0
var n := 0


func check(ok: bool, what: String) -> void:
	n += 1
	print(("ok   " if ok else "FAIL ") + what)
	bad += 0 if ok else 1


# The tests share one save (run_all.sh): what was there before is put back at the end.
func put_back() -> void:
	for f: String in FILES:
		if was.has(f):
			FileAccess.open(f, FileAccess.WRITE).store_string(was[f])
		elif FileAccess.file_exists(f):
			DirAccess.remove_absolute(f)


func _initialize() -> void:
	for f: String in FILES:
		if FileAccess.file_exists(f):
			was[f] = FileAccess.get_file_as_string(f)
			DirAccess.remove_absolute(f)
	seed(11)
	g = load("res://main.tscn").instantiate()
	root.add_child(g)
	_run()


func wait(frames: int) -> void:
	for i in frames:
		await process_frame


func mates() -> Array:
	return g.npcs.filter(func(x): return x["kind"] == "mate")


func names() -> Array:
	var out := mates().map(func(x): return x["mate"])
	out.sort()
	return out


func on_door() -> bool:
	return mates().any(func(x): return g.crew.is_door(x["pos"]))


func quiet() -> void:      # nobody else on the floor
	for m: Dictionary in g.monsters:
		m["alive"] = false
		m["corpse_t"] = 0.0
		m["respawn_t"] = 1.0e9
		m["remove"] = true


func stand(at: Vector2i) -> void:
	g.halt_hero()
	g.player = at
	g.draw_grid = Vector2(at)
	g.stand_here()


func tapped(at: Vector2) -> void:
	g.tap_world(at + Vector2(0, -45))


func _run() -> void:
	await wait(20)
	g.god_mode = true
	g.inv.hero_class = "sellsword"
	g.inv.level = 6
	await asking()
	coming()
	keeping()
	await ending()
	await shut_in()
	in_file()
	await fighting()
	await falling()
	old_save()
	Engine.time_scale = 3.0      # (a frame is then a slow phone's, 20 a second)
	var only := OS.get_environment("WALK")
	for d: String in FLOORS:
		if only == "" or only.begins_with(d):
			await walked(d, only if only in FLOORS[d] and only != d else "")
	print("%s party (%d checks)%s" % ["PASS" if bad == 0 else "FAIL", n, "" if bad == 0 else ": %d bad" % bad])
	put_back()
	quit(0 if bad == 0 else 1)


func asking() -> void:
	check(g.party.sent_to() == "" and g.party.bars().is_empty(), "nobody comes unasked")
	g.load_map("warrens", "S")
	check(mates().is_empty() and g.party.sheets.is_empty(), "and nobody waits in the Warrens")
	g.load_map("inn", "S")
	var marta: Dictionary = g.npcs.filter(func(x): return x["kind"] == "innkeeper")[0]
	tapped(g.grid_to_screen(Vector2(marta["pos"])))
	check(g.party_with != null and is_same(g.party_with, marta), "a tap on Marta sends him to her")
	for i in 600:
		await process_frame
		if g.party_ui.visible:
			break
	check(g.party_ui.visible and g.cheb(marta["pos"] - g.player) <= 3, "her window opens across the bar (he is at %s)" % g.player)
	var rows: Array = g.party_ui.rows.map(func(r): return "%s, %s, %s" % [r[0].text, r[1].text, r[2].text])
	check(rows == ["Garrick Stroud, Sellsword, level 6", "Perrin Sloe, Ashcaller, level 6", "Morwen Tarr, Saltbinder, level 6"], "it says who would come: %s" % [rows])
	if OS.get_environment("SHOT_DIR") != "" and DisplayServer.get_name() != "headless":
		await wait(10)
		root.get_texture().get_image().save_png(OS.get_environment("SHOT_DIR").path_join("party_marta.png"))
	(g.party_ui.send["warrens"] as Button).pressed.emit()
	check(g.party.sent_to() == "warrens" and g.party_ui.text_label.text == Party.WORD, "she gives her word")
	check((g.party_ui.send["warrens"] as Button).disabled and not (g.party_ui.send["hollow"] as Button).disabled, "and can only send them elsewhere now")
	check(SaveFile.read("user://save.json").get("party", {}).get("to", "") == "warrens", "the word is in the save")
	stand(g.markers["S"])
	await wait(3)
	check(not g.party_ui.visible or g.cheb(marta["pos"] - g.player) <= g.TRADE_LEAVE, "the window shuts when he walks off")
	g.close_panels()
	check(not g.party_ui.visible and mates().is_empty(), "nobody of the party stands in the inn")


func coming() -> void:
	for cls: String in Party.COME:
		g.inv.hero_class = cls
		g.load_map("saltmere", "S")
		check(mates().is_empty(), "%s: none in the province" % cls)
		g.load_map("warrens", "S")
		var want: Array = (Party.COME[cls] as Array).duplicate()
		want.sort()
		check(names() == want, "%s: %s wait" % [cls, names()])
		var classes := {cls: true}
		for m: Dictionary in g.party.here:
			classes[m["class"]] = true
			check(g.sprite_meta(m["set"], "Idle", "180") != null and g.sprite_meta(m["weapon_set"], "Attack", "180") != null, "%s has a picture: %s, %s" % [m["name"], m["set"], m["weapon_set"]])
		check(classes.size() == 3, "%s: all three classes are there" % cls)
		check(mates().all(func(x): return g.cheb(x["pos"] - g.player) <= 5 and not g.is_solid(x["pos"])) and not on_door(), "%s: by the stair he comes down" % cls)
	g.inv.hero_class = "sellsword"
	for lv in [1, 3, 5, 9, 15]:
		g.inv.level = lv
		var k := Party.kit(lv)
		for his: Array in [["", ""], [k["armour"], k["weapon"]], [k["armour"], ""]]:
			g.inv.equipped = {"armour": his[0], "weapon": his[1], "ring": ""}
			g.load_map("saltmere", "S")
			g.load_map("warrens", "S")
			check(g.party.here.all(func(m): return not (m["armour"] == his[0] and m["weapon"] == his[1])), "level %d: none wears both his outfit and his weapon %s" % [lv, his])
			check(g.party.here.all(func(m): return m["npc"]["hp"] == g.party.hp_of(m) and m["npc"]["hp"] > 0), "level %d: all with their whole health" % lv)
	g.inv.level = 6
	g.inv.equipped = {"armour": "", "weapon": "", "ring": ""}


func keeping() -> void:
	# the game closed and opened again: the save alone brings them
	g.party.ask("warrens")
	var data := SaveFile.read("user://save.json")
	g.inv.party = {"to": "", "done": false}
	SaveFile.write("user://save.json", data)
	g.inv.load_save()
	check(g.party.sent_to() == "warrens", "the word comes back with the save")
	g.load_map("saltmere", "S")
	g.inv.saved_map = "warrens_2"
	g.resume_position()
	check(g.map_id == "warrens_2" and mates().size() == 3, "Continue on a lower floor: they are with him")
	# a death
	g.god_mode = false
	g.hero_hp = 1
	g.damage_hero(50, Color.WHITE)
	check(g.hero_dead and mates().size() == 3, "he dies, they stand")
	g.folk.update_npcs(0.1)
	check(mates().size() == 3, "and do not sink with him")
	g.respawn_hero()
	g.god_mode = true
	check(g.map_id == "saltmere" and mates().is_empty() and g.party.sent_to() == "warrens", "he wakes in Saltmere, the word holds")
	g.load_map("warrens", "S")
	check(mates().size() == 3, "they are there on his next way in")
	# a salt
	g.inv.salts["salt_home"] = 1
	check(g.use_salt("salt_home"), "a Homeward Salt")
	g.tick_salt(5.0)
	check(g.map_id == "saltmere" and mates().is_empty() and g.party.bars().is_empty(), "takes him alone")
	g.load_map("warrens", "S")
	check(mates().size() == 3, "and they wait again")
	g.load_map("hollow", "S")
	check(mates().is_empty(), "they are not in the other dungeon")


func ending() -> void:
	g.load_map("saltmere", "S")
	g.party.ask("hollow")
	g.load_map("warrens", "S")
	check(mates().is_empty(), "asked for the Deep, they left the Warrens")
	g.load_map("hollow", "S")
	check(mates().size() == 3, "and wait there")
	g.load_map("saltmere", "S")
	g.party.ask("warrens")
	g.inv.boss_kills = {}
	g.load_map("warrens_den", "S")
	check(mates().size() == 3, "in Old Ember's den")
	var boss: Dictionary = g.monsters.filter(func(m): return m["boss"])[0]
	boss["hp"] = 1
	g.mobs.hurt_monster(boss, 5, false)
	check(not boss["alive"] and g.inv.party["done"] and mates().size() == 3, "she is dead and they are still with him")
	g.inv.load_save()
	check(g.inv.party == {"to": "warrens", "done": true}, "the save says so")
	g.load_map("warrens_3", "v")
	check(mates().size() == 3, "back up the stair with him")
	g.load_map("saltmere", "S")
	check(g.party.sent_to() == "", "home: the word is kept and done with")
	g.load_map("warrens", "S")
	check(mates().is_empty(), "nobody waits after that")
	g.inv.boss_kills = {}


func shut_in() -> void:
	g.load_map("saltmere", "S")
	g.party.ask("warrens")
	g.load_map("warrens", "S")
	quiet()
	await wait(2)
	# a corridor's end: everything round him solid but one tile, and one of them on it
	var at: Vector2i = g.party.near(g.player, 8, 1)[0]
	stand(at)
	var way := Vector2i.ZERO
	for d: Vector2i in [Vector2i(1, 0), Vector2i(0, 1), Vector2i(-1, 0), Vector2i(0, -1)]:
		if way == Vector2i.ZERO and not g.is_solid(at + d) and not g.is_solid(at + d * 2) and not g.is_solid(at + d * 3):
			way = d
	var shut: Array = []
	for dy in range(-1, 2):
		for dx in range(-1, 2):
			var t := at + Vector2i(dx, dy)
			if t != at and t != at + way and not g.is_solid(t):
				g.astar.set_point_solid(t, true)
				shut.append(t)
	var one: Dictionary = mates()[0]
	one["pos"] = at + way
	one["draw"] = Vector2(at + way)
	(one["path"] as Array).clear()
	g.target = at + way * 3
	for i in 90:
		await process_frame
	check(g.player == at + way * 3, "a hero shut in by one of them gets through (%s to %s, at %s)" % [at, at + way * 3, g.player])
	for t: Vector2i in shut:
		g.astar.set_point_solid(t, false)


# One right behind the others in a passage two wide: he waits for them, and does not run off the other way (2026-12-27).
func in_file() -> void:
	g.inv.level = 12
	g.load_map("saltmere", "S")
	g.party.ask("hollow")
	g.load_map("hollow_2", "u")
	quiet()
	stand(Vector2i(97, 11))
	var m := mates()
	for i in 3:
		m[i]["pos"] = [Vector2i(105, 10), Vector2i(105, 11), Vector2i(106, 11)][i]
		m[i]["draw"] = Vector2(m[i]["pos"])
	var long: int = g.crew.path_round(m[2]["pos"], g.player).size()
	var short: int = g.astar.get_id_path(m[2]["pos"], g.player).size()
	check(long > short + g.party.ROUND and long <= g.party.PATH_MAX, "the place still has a long way round (%d steps for %d)" % [long, short])
	var waits := 0
	var went: Array = []
	while went.is_empty() and waits < 50:
		went = g.party.way(m[2], g.player, g.party.KEEP)
		waits += int(went.is_empty())
	check(waits == g.party.WAITS and went[0] == Vector2i(107, 11), "he waits for those before him, but not for ever (%d looks, then %s)" % [waits, went])
	g.party.way(m[2], g.player, g.party.KEEP)
	m[1]["pos"] = Vector2i(104, 11)
	went = g.party.way(m[2], g.player, g.party.KEEP)
	check(not went.is_empty() and went[0] == Vector2i(105, 11), "and follows as one moves on (%s)" % [went])
	m[1]["pos"] = Vector2i(105, 11)
	m[0]["pos"] = Vector2i(98, 11)
	went = g.party.way(m[2], g.player, g.party.KEEP)
	check(not went.is_empty() and (went[0] as Vector2i).x <= 106, "past one alone he steps aside at once (%s)" % [went])
	g.inv.level = 6
	g.load_map("saltmere", "S")
	g.party.ask("warrens")


func fighting() -> void:
	g.load_map("saltmere", "S")
	g.load_map("warrens", "S")
	quiet()
	await wait(80)      # the greeting over
	check(g.chat_ui.log_lines.any(func(l): return l["text"] in Party.HELLO), "one of them greets him")
	stand(g.party.near(g.player, 12, 1)[0])
	await wait(200)
	check(mates().all(func(x): return g.cheb(x["pos"] - g.player) <= 3), "they come up to him")
	check(g.party.due.is_empty() or DisplayServer.get_name() != "headless", "their sheets are loaded")
	# a foe asleep beside them sleeps on
	var spots: Array = g.party.near(g.player, 3, 40)
	var asleep: Dictionary = g.spawn_monster("gnawer", spots[0])
	asleep["maxhp"] = 100000
	asleep["hp"] = 100000
	asleep["engaged"] = false
	asleep["stun_t"] = 1.0e9     # (he would smell the hero himself)
	await wait(90)
	check(asleep["hp"] == 100000 and not asleep["engaged"] and g.crew.aim_for(asleep) == null, "they wake nothing")
	# an awake one is struck, the hero's own before it
	var other: Dictionary = g.spawn_monster("gnawer", spots[spots.size() - 1])
	for m: Dictionary in [other]:
		m["maxhp"] = 100000
		m["hp"] = 100000
		m["stun_t"] = 1.0e9
		m["engaged"] = true
	await wait(150)
	check(other["hp"] < 100000 and asleep["hp"] == 100000, "an awake foe is struck by them alone (%d)" % (100000 - int(other["hp"])))
	var one: Dictionary = mates()[0]
	g.attack_target = null
	check(is_same(g.party.foe_for(one), other), "the nearest awake")
	asleep["engaged"] = true
	g.attack_target = asleep
	check(is_same(g.party.foe_for(one), asleep), "the hero's foe first")
	g.attack_target = null
	# how hard: the Strike of each class, its share of the same roll
	for m: Dictionary in g.party.here:
		var low := 1 << 30
		var high := 0
		for i in 400:
			var b: int = g.party.blow(m["npc"])
			low = mini(low, b)
			high = maxi(high, b)
		var arm: Array = g.Items.ITEMS[m["weapon"]]["dmg"]
		var share := float(g.Classes.find(m["class"])["dmg_mult"])
		check(low == maxi(1, roundi((4 + int(arm[0]) + 5) * share)) and high == roundi((8 + int(arm[1]) + 5) * share), "%s strikes for %d to %d at level 6" % [m["name"], low, high])
	# a foe out of the hero's reach bites the one beside it; gold and experience are the hero's
	other["pos"] = one["pos"] + Vector2i(1, 0)
	g.player = one["pos"] + Vector2i(-6, 0)
	check(g.crew.aim_for(other) != null, "a foe awake turns on one beside it when he is out of reach")
	var xp: int = g.inv.xp + g.inv.level * 100000
	other["hp"] = 1
	one["victim"] = other
	one["hit_done"] = false
	g.folk.crew_blow(one, 0.6)
	check(not other["alive"] and g.inv.xp + g.inv.level * 100000 > xp, "a kill of theirs is the hero's experience")
	one["busy"] = false


func rim() -> void:      # among them he wears the pale rim (painter.gd CROWD)
	var r: Sprite2D = g.painter.hero_rim
	check(r != null and r.visible and float(r.material.get_shader_parameter("much")) >= 0.49, "with one of them near he has the pale rim")


func falling() -> void:
	g.load_map("saltmere", "S")
	await wait(20)
	check(g.painter.hero_rim == null or not g.painter.hero_rim.visible, "alone he has no rim")
	g.load_map("warrens", "S")
	quiet()
	await wait(20)
	rim()
	var one: Dictionary = mates()[1]
	var who: String = one["mate"]
	var at: Vector2i = one["pos"]
	var spr: Sprite2D = one["spr"]
	g.crew.hurt(one, 10, Vector2(at + Vector2i(1, 0)))
	check(mates().size() == 3 and g.party.bars()[1][1] < 1.0, "struck, one stands, and the bar shows it")
	var hp: int = one["hp"]
	for i in 100:
		g.folk.update_npcs(0.1)
	check(one["hp"] > hp, "left alone they mend, as he does")
	g.crew.hurt(one, 100000, Vector2(at + Vector2i(1, 0)))
	check(mates().size() == 2 and is_instance_valid(spr) and not spr.is_queued_for_deletion(), "at no health one falls and lies there")
	check(g.tile_free(one["pos"]), "and is in nobody's way")
	check(g.party.bars()[1][1] == 0.0 and not g.party.bars()[1][2], "the bar is empty")
	await wait(120)
	check(mates().size() == 2, "nobody gets up on the spot")
	check(spr.region_rect.position != Vector2.ZERO or not spr.visible, "the fall is played")
	g.load_map("warrens_2", "u")
	check(mates().size() == 2 and not who in names() and not is_instance_valid(spr) or spr.is_queued_for_deletion(), "nor on the next floor")
	g.load_map("saltmere", "S")
	g.load_map("warrens", "S")
	check(mates().size() == 3, "but is by the first stair on his next way in")
	# all three down: he goes on alone
	for x: Dictionary in mates():
		g.crew.hurt(x, 100000)
	g.load_map("warrens_2", "u")
	check(mates().is_empty() and g.party.bars().size() == 3, "all three down: alone on the next floor")
	# the Captain and his crew beside them: his end is not theirs
	g.load_map("saltmere", "S")
	g.load_map("warrens", "S")
	g.crew.call_captain(true)
	check(g.crew.captain() != null and mates().size() == 3, "the Captain rises among them")
	g.load_map("warrens_2", "u")
	check(g.crew.captain() != null and g.crew.sailors().size() == 3 and mates().size() == 3, "all come down the stair")
	g.crew.clear()
	check(g.crew.captain() == null and g.crew.sailors().is_empty() and mates().size() == 3 and g.crew.list.size() == 3, "he sinks, they stay")
	g.crew.on_talents()
	g.folk.update_npcs(60.0)
	check(mates().size() == 3, "and no clock runs for them")


func old_save() -> void:
	var data := SaveFile.read("user://save.json")
	data.erase("party")
	SaveFile.write("user://save.json", data)
	g.inv.load_save()
	check(g.inv.party == {"to": "", "done": false}, "an old save has no party")
	for junk in ["warrens", {"to": "saltmere", "done": 3}, 7, {"to": null}]:
		data["party"] = junk
		SaveFile.write("user://save.json", data)
		g.inv.load_save()
		check(g.inv.party["to"] == "", "nor one that says %s" % [junk])


# Down every stair with them, everything awake that wakes, to the boss's chamber.
func walked(d: String, alone := "") -> void:
	g.inv.level = 12 if d == "hollow" else 6
	g.load_map("saltmere", "S")
	g.party.ask(d)
	g.load_map(d if alone == "" else alone, "S" if alone == "" else "u")
	for i in FLOORS[d].size():
		var id: String = FLOORS[d][i]
		if alone != "" and i < FLOORS[d].find(alone):
			continue
		check(g.map_id == id and mates().size() == 3, "%s: he comes with three (%s, %d)" % [id, g.map_id, mates().size()])
		if g.map_id != id:
			return
		if i == FLOORS[d].size() - 1:
			break
		var down := Vector2i.ZERO
		for p: Dictionary in g.portals:
			if p.get("stair", false) and p.get("down", true):
				down = p["tile"]
		var far := 0
		var apart := 0         # frames in a row that one of them is a long way behind, and the most
		var most := 0
		var stood := 0         # and on a stair's tile, standing
		var door := 0
		var frames := 0
		while g.map_id == id and frames < 20000:
			if frames % 20 == 0:
				g.attack_target = null
				g.target = down
				for x: Dictionary in mates():
					x["hp"] = x["hp_max"]
			await process_frame
			frames += 1
			if g.map_id != id:
				break
			var worst := 0
			for x: Dictionary in mates():
				worst = maxi(worst, g.cheb(x["pos"] - g.player))
			far = maxi(far, worst)
			apart = apart + 1 if worst > 10 else 0
			most = maxi(most, apart)
			stood = stood + 1 if on_door() else 0
			door = maxi(door, stood)
		check(g.map_id != id, "%s: the stair is reached in %d frames" % [id, frames])
		check(most < 60 and door < 30, "%s: nobody left behind (%d tiles at most, over 10 for %d frames), nobody stands on a stair (%d)" % [id, far, most, door])
	g.load_map("saltmere", "S")
	check(mates().is_empty(), "%s: they stay behind at its mouth" % d)
