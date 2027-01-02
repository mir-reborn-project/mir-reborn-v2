# The party (T201, party.gd): Marta is asked, the word is saved, and three wait inside; each class's three, their clothes and level; the
# word outlives a death, a salt and the game closed, and ends with the boss dead and the hero home, or with the other dungeon asked for; they
# never leave a dungeon; every floor of both dungeons is walked with them and nobody is left behind or stands on a stair; a hero they
# shut in gets through; they wake nothing, strike his foe first, fall and stay down; an old save has no party; the HUD's bars.
# T203: a hero who goes in alone is told once at the first stair; the quests into both dungeons send him to Marta.
# T204 (run_back.gd): both roads walked again; one dies on the third floor with the way clear, and with it full; leaving while one runs; the hero
# dies first, last and alone; what a wipe costs with much gold, little and none; a boss nobody fights is whole; the game closed while one runs.
# T202 (party_fight.gd): each ability used and what it does; the foes turn to whoever shouted, else to the nearest of the four; the hurt are mended,
# the hero first; the ranged two keep off and step back; a slam strikes each of the four who stands in it, the embers fall on each in turn, and they
# leave the marks, mostly in time; one line in 10 s; fainter than the hero's; six foes in the time perf_logic.gd allows a frame.
# 2027-01-01, the rest of their abilities: the rush, Sunder, Iron Skin and Ash Ward, Cinder Step (never behind a wall), the walk in for Flashfire, Bitter Mark,
# and the Saltbinder's Captain: three sailors, nobody woken, nothing of the hero's in them, up while she stands though he is dead, gone with her and at a stair.
#   godot --headless --path . --fixed-fps 60 -s tools/tests/party.gd
#   WALK=warrens (or hollow, none) walks only that dungeon; WALK=warrens_3 that floor alone. PART=back runs T204's part alone, PART=trade T202's, PART=first the rest.
extends SceneTree
const Party := preload("res://data/party.gd")
const Chatter := preload("res://data/chatter.gd")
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
	var part := OS.get_environment("PART")
	if part in ["", "first"]:
		await asking()
		levels()
		coming()
		keeping()
		await ending()
		await shut_in()
		in_file()
		await fighting()
		await falling()
	if part in ["", "trade"]:
		await trade()
	if part in ["", "back"]:
		words()
		roads()
		await run_back_clear()
		await run_back_full()
		run_and_leave()
		await hero_first()
		await wipes()
		await runs_on()
		await shut_off()
		await boss_whole()
	if part != "trade":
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
	# T203: one who goes in alone is told so, once in each dungeon, and the word is kept
	var told := func() -> int: return g.chat_ui.labels.filter(func(l): return l.get_parsed_text().contains(Party.ALONE[1])).size()
	check(told.call() == 1 and g.inv.told == ["warrens"], "alone at the first stair he is told to go in four")
	g.load_map("saltmere", "S")
	g.load_map("warrens", "S")
	check(told.call() == 1 and SaveFile.read("user://save.json").get("told") == ["warrens"], "once, and it is in the save")
	g.load_map("saltmere", "S")
	for chain: String in ["hale", "tolvar"]:      # and both quests send him to Marta, in as many lines as their window has
		var sent: Array = g.quests.list(chain).filter(func(q): return q["kind"] == "reach" and q["text"].contains("Marta"))
		check(sent.size() == 1, "%s sends him to Marta first" % chain)
		var l: Label = g.quest_ui.text_label
		l.text = sent[0]["text"] if not sent.is_empty() else ""
		check(l.get_line_count() * l.get_line_height() <= l.size.y, "and it fits the window: %d lines of %d px in %d" % [l.get_line_count(), l.get_line_height(), l.size.y])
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
	var theirs := ["garrick", "perrin", "morwen"].map(func(id): return g.party.level_of(id))
	check(rows == ["Garrick Stroud, Sellsword, level %d" % theirs[0], "Perrin Sloe, Ashcaller, level %d" % theirs[1], "Morwen Tarr, Saltbinder, level %d" % theirs[2]], "it says who would come: %s" % [rows])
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


# Up to 2 above or below his own; in one party of ten, one of them 10 above (owner, 2026-12-28).
func levels() -> void:
	var ids: Array = g.party.who()
	var seen := {}
	var carried := 0
	var wrong := 0
	for i in 4000:
		g.inv.party = {"to": "", "done": false, "levels": {}}
		var top: bool = randf() < Party.CARRY_ODDS
		var by: Dictionary = Party.levels(ids, top)
		var high: int = by.values().count(Party.CARRY)
		carried += high
		for v: int in by.values():
			seen[v] = true
		if by.size() != 3 or high != int(top) or by.values().any(func(v): return absi(v) > 2 and v != 10):
			wrong += 1
	var kinds: Array = seen.keys()
	kinds.sort()
	check(wrong == 0 and kinds == [-2, -1, 0, 1, 2, 10], "each within 2 of him or, one at most, 10 above: %s" % [kinds])
	check(absf(carried / 4000.0 - 0.1) < 0.025, "one party of ten has such a one (%d of 4000)" % carried)
	# thrown once
	g.inv.party = {"to": "", "done": false, "levels": {}}
	g.party_ui.open("Marta")
	var first: Dictionary = g.inv.party["levels"].duplicate()
	var same := first.size() == 3
	for i in 30:
		g.party_ui.close()
		g.party_ui.open("Marta")
		same = same and g.inv.party["levels"] == first
	g.party.ask("hollow")
	same = same and g.inv.party["levels"] == first
	g.party.ask("warrens")
	g.inv.party = {"to": "", "done": false, "levels": {}}
	g.inv.load_save()
	check(same and g.inv.party == {"to": "warrens", "done": false, "levels": first}, "her window, another dungeon and a closed game throw nothing anew: %s" % [g.inv.party])
	g.party_ui.close()
	# her words stand over "Who would come", whoever it is
	for cls: String in Party.COME:
		g.inv.hero_class = cls
		for id: String in g.party.who():
			g.inv.party = {"to": "", "done": false, "levels": {id: 10}}
			for other: String in g.party.who():
				if other != id:
					g.inv.party["levels"][other] = 0
			g.party_ui.open("Marta")
			check(g.party.carries() == id and g.party_ui.text_label.get_line_count() <= 3, "%s far above him: her words take %d lines" % [id, g.party_ui.text_label.get_line_count()])
			g.party_ui.close()
	g.inv.hero_class = "sellsword"
	g.inv.party["to"] = "warrens"
	# what it does
	g.inv.party["levels"] = {"garrick": 10, "perrin": -2, "morwen": 0}
	g.inv.level = 6
	g.party_ui.open("Marta")
	check(g.party_ui.rows.map(func(r): return r[2].text) == ["level 16", "level 4", "level 6"] and g.party.carries() == "garrick", "16, 4 and 6 beside a hero of 6")
	g.party_ui.close()
	g.load_map("saltmere", "S")
	g.load_map("warrens", "S")
	var by_id := {}
	for m: Dictionary in g.party.here:
		by_id[m["id"]] = m
	check(by_id["garrick"]["hp_max"] == 80 + 12 * 15 + 20 and by_id["perrin"]["hp_max"] == 55 + 7 * 3 + 10, "their health is their own level's (%d, %d)" % [by_id["garrick"]["hp_max"], by_id["perrin"]["hp_max"]])
	var low := 999
	var top_blow := 0
	for i in 600:
		var d: int = g.party.blow(by_id["garrick"]["npc"])
		low = mini(low, d)
		top_blow = maxi(top_blow, d)
	check(low == 4 + 3 + 15 and top_blow == 8 + 5 + 15, "and their blows (%d to %d)" % [low, top_blow])
	g.party.hello_t = 0.01
	g.party.tick(0.05)
	check(Party.CARRY_HELLO.any(func(l): return l in g.chat_ui.log_lines[-1]["text"]) and g.chat_ui.log_lines[-1]["name"] == "Garrick Stroud", "the one far above greets him: %s" % [g.chat_ui.log_lines[-1]["text"]])
	g.inv.level = 7
	g.party.tick(0.05)
	check(by_id["garrick"]["npc"]["hp_max"] == 80 + 12 * 16 + 20, "he grows a level, and they stay as far from him")
	g.inv.level = 1
	check(g.party.level_of("perrin") == 1, "nobody is under level 1")
	g.inv.level = 6
	var data := SaveFile.read("user://save.json")
	for junk in [[3, {}], [{"garrick": 50, "perrin": "x", "nobody": 1, "morwen": -1}, {"morwen": -1}], [{"garrick": 10, "perrin": 10}, {"garrick": 10}]]:
		data["party"] = {"to": "warrens", "done": false, "levels": junk[0]}
		SaveFile.write("user://save.json", data)
		g.inv.load_save()
		check(g.inv.party["levels"] == junk[1], "a save that says %s gives %s" % [junk[0], g.inv.party["levels"]])
	g.inv.party = {"to": "warrens", "done": false}      # (what follows counts at his own level)
	g.inv.save()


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
	check(g.map_id == "saltmere" and g.player == g.markers["chapel"] and mates().is_empty() and g.party.sent_to() == "warrens", "he wakes in the chapel, the word holds")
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
	check(g.inv.party["to"] == "warrens" and g.inv.party["done"], "the save says so")
	g.load_map("warrens_3", "v")
	check(mates().size() == 3, "back up the stair with him")
	g.load_map("saltmere", "S")
	check(g.party.sent_to() == "" and g.inv.party["levels"].is_empty(), "home: the word is kept and done with, and so are their levels")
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
	g.inv.party["levels"] = {}      # (at his own level, to be counted)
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
	check(mates().size() == 2 and not who in names(), "nor by the first stair at once: they have the road to run (T204)")
	# all three down: he goes on alone
	for x: Dictionary in mates():
		g.crew.hurt(x, 100000)
	g.load_map("warrens_2", "u")
	check(mates().is_empty() and g.party.bars().size() == 3, "all three down: alone on the next floor")
	# the Captain and his crew beside them: his end is not theirs
	come_whole("warrens")
	g.crew.call_captain(true)
	check(g.crew.captain() != null and mates().size() == 3, "the Captain rises among them")
	g.load_map("warrens_2", "u")
	check(g.crew.captain() != null and g.crew.sailors().size() == 3 and mates().size() == 3, "all come down the stair")
	g.crew.clear()
	check(g.crew.captain() == null and g.crew.sailors().is_empty() and mates().size() == 3 and g.crew.list.size() == 3, "he sinks, they stay")
	g.crew.on_talents()
	g.folk.update_npcs(60.0)
	check(mates().size() == 3, "and no clock runs for them")


# ---------------------------------------------------------------- T202, what each does

func mate(id: String) -> Dictionary:
	return mates().filter(func(x): return x["mate"] == id)[0]


func put(n: Dictionary, at: Vector2i) -> void:
	n["pos"] = at
	n["draw"] = Vector2(at)
	n["path"] = []
	n["busy"] = false


# The three with a hero of `cls` in the middle of an open place on the Warrens' first floor, nobody else about, and all they can do ready.
func on_open_floor(cls := "sellsword") -> void:
	g.inv.hero_class = cls
	g.inv.party = {"to": "warrens", "done": false, "levels": {}}
	come_whole("warrens")
	quiet()
	g.party.hello_t = 0.0
	var at := open_place()
	stand(at)
	for x: Dictionary in mates():
		put(x, g.party.near(at, 1, 1)[0])
		x["wait_t"] = 0.0
		x["shot_t"] = 0.0
	await wait(30)      # (those who live there come with their sectors)
	quiet()
	await wait(2)
	g.party.fight.quiet_t = 0.0
	ready()


const LATER := ["iron_skin", "shoulder_rush", "sunder", "cinder_step", "ash_ward", "bind_drowned", "bitter_mark"]
func ready(but: Array = []) -> void:      # (T202's own checks name its six; what came after them keeps still there)
	for m: Dictionary in g.party.here:
		if m["npc"] != null:
			m["npc"]["mind_t"] = 0.0
		for id: String in Party.DOES[m["id"]]:
			m["does"].cd[id] = 0.0 if not id in but and (but.is_empty() or not id in LATER) else 1.0e6


func only(who: String, id: String) -> Dictionary:      # he can do this one thing, the others nothing, nor strike
	for m: Dictionary in g.party.here:
		for other: String in Party.DOES[m["id"]]:
			m["does"].cd[other] = 0.0 if m["id"] == who and other == id else 1.0e6
		m["npc"]["shot_t"] = 0.0 if m["id"] == who else 1.0e6
		m["npc"]["mind_t"] = 0.0
		m["npc"]["back_t"] = 1.0e9
	g.party.fight.used.clear()
	g.floaters.clear()
	put(mate(who), mate(who)["pos"])
	return mate(who)


# The middle of the widest place on this floor.
var open_at := Vector2i.ZERO
func open_place() -> Vector2i:
	var wide := 0
	for y in range(6, 150):
		for x in range(6, 150):
			if open_at != Vector2i.ZERO or g.is_solid(Vector2i(x, y)):
				continue
			for r in range(1, 7):
				var ok := true
				for i in range(-r, r + 1):
					for t: Vector2i in [Vector2i(i, r), Vector2i(i, -r), Vector2i(r, i), Vector2i(-r, i)]:
						ok = ok and not g.is_solid(Vector2i(x, y) + t)
				if not ok:
					break
				if r > wide and g.astar.get_id_path(g.markers["S"], Vector2i(x, y)).size() > 1:
					wide = r
					spot = Vector2i(x, y)
	if open_at == Vector2i.ZERO:
		open_at = spot
		print("     the widest place: %s, %d tiles free every way" % [open_at, wide])
	return open_at
var spot := Vector2i.ZERO


# A foe that stands where it is and strikes nobody.
func post(at: Vector2i, awake := true) -> Dictionary:
	var m: Dictionary = g.spawn_monster("gnawer", at, false, false, false, 0.0)
	m["maxhp"] = 100000
	m["hp"] = 100000
	m["engaged"] = awake
	m["stun_t"] = 1.0e9
	return m


func trade() -> void:
	await whom_foes_choose()
	await shouted()
	await blows_of_theirs()
	await mended()
	await keeping_off()
	await sellswords()
	await ashcaller()
	await saltbinder()
	await marks()
	await pack()


func whom_foes_choose() -> void:
	await on_open_floor()
	ready(["shout", "cleave", "firebolt", "flashfire", "salt_charm", "mend"])
	var c: Vector2i = g.player
	var garrick := mate("garrick")
	put(garrick, c + Vector2i(-3, 0))
	put(mate("perrin"), c + Vector2i(5, 0))
	put(mate("morwen"), c + Vector2i(5, 1))
	var foe := post(c + Vector2i(-4, 0))
	check(is_same(g.crew.aim_for(foe), garrick), "a foe turns on whoever stands nearest: the Sellsword beside it, not the hero 4 tiles off")
	foe["pos"] = c + Vector2i(1, 0)
	check(g.crew.aim_for(foe) == null, "and on the hero when he is nearest")
	put(garrick, c + Vector2i(2, 0))
	foe["pos"] = c + Vector2i(1, 0)
	var turns := 0
	for i in 200:
		turns += 1 if g.crew.aim_for(foe) != null else 0
	check(turns == 0, "with two as near it stays on the one it is on")
	var on_him := 0
	for i in 200:
		foe.erase("on")
		on_him += 1 if g.crew.aim_for(foe) == null else 0
	check(on_him > 50 and on_him < 150, "at first either (the hero %d times in 200)" % on_him)
	foe["on"] = "hero"
	foe["aim"] = garrick
	foe["tell_t"] = 0.3
	check(is_same(g.crew.aim_for(foe), garrick), "one it has begun to strike at it strikes at")
	foe["tell_t"] = 0.0
	foe["engaged"] = false
	check(g.crew.aim_for(foe) == null, "asleep it chooses nobody of theirs")


func shouted() -> void:
	await on_open_floor()
	ready(["cleave", "firebolt", "flashfire", "salt_charm", "mend"])
	var c: Vector2i = g.player
	var garrick := mate("garrick")
	put(garrick, c + Vector2i(0, 2))
	var near: Array = [post(c + Vector2i(1, 0)), post(c + Vector2i(-1, 0)), post(c + Vector2i(0, -1))]
	var asleep := post(c + Vector2i(3, 3), false)
	await wait(4)
	check(garrick["busy"] and garrick["clip"] == "Cast", "the Sellsword shouts")
	check(near.all(func(m): return is_same(m["aim"], garrick)), "and the foes beside the hero turn on him")
	check(not asleep["engaged"] and asleep["aim"] == null, "one asleep sleeps on")
	await wait(int((float(Party.SHOUT["time"]) - 0.5) * 60.0))
	check(near.all(func(m): return is_same(m["aim"], garrick)), "for %d s" % Party.SHOUT["time"])
	for m: Dictionary in near:
		m["called_t"] = 1.0
	garrick["path"] = []
	g.crew.shout(garrick, near, 5.0)
	check(near.all(func(m): return is_same(g.crew.aim_for(m), garrick)), "whoever shouted last: him after the hero")
	for m: Dictionary in near:
		m["taunt_t"] = 0.0
		m["called_t"] = 1.0
	check(near.all(func(m): return g.crew.aim_for(m) == null), "and the hero after him (Iron Call)")
	g.crew.shout(garrick, near, 5.0)
	die(garrick)
	check(near.all(func(m): return not is_same(g.crew.aim_for(m), garrick)), "dead he holds nobody")


# Each of their blows by itself: who is hit, how hard, how it looks.
func blows_of_theirs() -> void:
	for how: Array in [["garrick", "cleave", 1.5, Vector2i(1, 0), 2], ["perrin", "flashfire", 1.5, Vector2i(1, 1), 3], ["perrin", "firebolt", 2.0, Vector2i(5, 0), 1], ["morwen", "salt_charm", 1.2, Vector2i(5, 0), 1]]:
		await on_open_floor()
		ready(["shout", "cleave", "flashfire", "firebolt", "salt_charm", "mend"])
		var n := mate(how[0])
		var c: Vector2i = g.player + Vector2i(0, 1)
		put(n, c)
		for x: Dictionary in mates():
			x["shot_t"] = 1.0e6 if not is_same(x, n) else 0.0      # (nobody else strikes)
		var foes: Array = [post(c + how[3])]
		for k in int(how[4]) - 1:
			foes.append(post(c + [Vector2i(1, 1), Vector2i(-1, 1)][k] if how[1] == "cleave" or k == 1 else c + Vector2i(1, 0)))
		var asleep := post(c + Vector2i(1, -1), false)
		n["back_t"] = 1.0e9      # (he stays where the test puts him)
		g.floaters.clear()
		g.banner_queue.clear()
		g.banner.text = ""
		var row: Dictionary = g.party.of(n)
		row["does"].cd[how[1]] = 0.0
		n["mind_t"] = 0.0
		var made: int = g.fx.made
		for i in 60:
			await process_frame
			n["shot_t"] = 1.0e6 if n["busy"] else n["shot_t"]
			if foes.all(func(m): return m["hp"] < 100000):
				break
		var hurt: Array = foes.map(func(m): return 100000 - int(m["hp"]))
		var arm: Array = g.Items.ITEMS[row["weapon"]]["dmg"]
		var share := float(g.Classes.find(row["class"])["dmg_mult"]) * float(how[2])
		var low := floori((4 + int(arm[0]) + 5) * share) - 1
		var high := ceili((8 + int(arm[1]) + 5) * share) + 1
		check(hurt.size() == int(how[4]) and hurt.all(func(h): return h >= low and h <= high), "%s: %s strikes %d for %s (%d to %d)" % [how[0], how[1], how[4], hurt, low, high])
		check(asleep["hp"] == 100000 and not asleep["engaged"], "and nobody asleep")
		check(g.fx.made > made and g.fx.by == null and g.fx.faint.all(func(l): return l.modulate.a < 0.61) and g.fx.faint[1].get_child_count() > 0 and g.fx.glow == g.fx.own[1], "its light is fainter than the hero's")
		check(g.floaters.size() > 0 and g.floaters.all(func(f): return f["small"] and f["col"] == g.party.NUMBERS), "its numbers small and grey")
		check(g.banner.text == "" and g.banner_queue.is_empty(), "and no banner")
		check(row["does"].left(how[1]) > 3.0 * float(how[2]) / 2.0 - 1.0 and row["does"].left(how[1]) > float(g.skills.Data.find(how[1])["cooldown"]) - 1.0, "%.1f s until the next, the hero's is %.1f" % [row["does"].left(how[1]), g.skills.Data.find(how[1])["cooldown"]])


func mended() -> void:
	await on_open_floor()
	ready(["shout", "cleave", "flashfire", "firebolt", "salt_charm"])
	var morwen := mate("morwen")
	var garrick := mate("garrick")
	var perrin := mate("perrin")
	garrick["hp"] = int(garrick["hp_max"] * 0.5)
	perrin["hp"] = int(perrin["hp_max"] * 0.3)
	g.hero_hp = int(g.max_hp() * 0.55)
	g.since_hit = 0.0
	check(g.party.fight.worst(morwen) == [null], "the hero first, though two are worse off")
	g.hero_hp = int(g.max_hp() * 0.8)
	var worst: Array = g.party.fight.worst(morwen)
	check(worst.size() == 1 and is_same(worst[0], perrin), "then the worst hurt")
	perrin["hp"] = perrin["hp_max"]
	garrick["hp"] = int(garrick["hp_max"] * (float(Party.MEND["under"]) + 0.05))
	check(g.party.fight.worst(morwen).is_empty(), "nobody over %d%%" % roundi(100.0 * float(Party.MEND["under"])))
	g.hero_hp = int(g.max_hp() * 0.4)
	var was: int = g.hero_hp
	for i in 360:
		g.since_hit = 0.0      # (no mending of his own)
		await process_frame
	var quarter := roundi(g.max_hp() * 0.25)
	check(absi(g.hero_hp - was - quarter) <= 1, "the hero is mended of a quarter in 5 s (%d, %d of %d)" % [quarter, g.hero_hp - was, g.max_hp()])
	check(g.chat_ui.log_lines[-1]["text"] in Chatter.PARTY["mends"], "with a word: %s" % g.chat_ui.log_lines[-1]["text"])
	ready(["shout", "cleave", "flashfire", "firebolt", "salt_charm"])
	g.party.fight.quiet_t = 0.0
	g.hero_hp = g.max_hp()
	garrick["hp"] = int(garrick["hp_max"] * 0.4)
	was = garrick["hp"]
	for i in 360:
		garrick["since"] = 0.0
		await process_frame
	check(absi(int(garrick["hp"]) - was - roundi(garrick["hp_max"] * 0.25)) <= 1, "and so is the Sellsword (%d of %d)" % [int(garrick["hp"]) - was, garrick["hp_max"]])
	check(g.chat_ui.log_lines[-1]["text"] in Chatter.PARTY["mended"] and g.chat_ui.log_lines[-1]["name"] == "Garrick Stroud", "who says thank you")


# The ranged two: how far from a foe that stands, and from one that follows.
func keeping_off() -> void:
	await on_open_floor()
	ready(["shout", "cleave", "mend"])
	var c: Vector2i = g.player
	for k in 3:
		put(mates()[k], c + Vector2i(-1, k - 1))
	var foe := post(c + Vector2i(1, 0))
	g.attack_target = null
	await wait(180)
	var near := {"perrin": 0, "morwen": 0}
	for i in 600:
		await process_frame
		for id: String in near:
			var d: int = g.cheb(mate(id)["pos"] - foe["pos"])
			near[id] += 1 if d >= 4 and d <= 6 else 0
	check(near.values().all(func(k): return k >= 540), "they keep 4 to 6 tiles from it (%d and %d frames of 600)" % [near["perrin"], near["morwen"]])
	check(g.cheb(mate("garrick")["pos"] - foe["pos"]) == 1, "the Sellsword stands beside it (%s, it %s, the hero %s)" % [mate("garrick")["pos"], foe["pos"], g.player])
	# one that comes for them: back, and again
	foe["stun_t"] = 0.0
	var perrin := mate("perrin")
	var backs := 0
	var held := false
	var most := 0
	for i in 900:
		foe["taunt_t"] = 5.0
		foe["taunt_by"] = perrin
		perrin["hp"] = perrin["hp_max"]
		await process_frame
		backs += 1 if perrin.get("backs", false) and not held else 0
		held = perrin.get("backs", false)
		most = maxi(most, g.cheb(perrin["pos"] - g.player))
	check(backs >= 3 and backs <= 8, "followed, the Ashcaller steps back, %d times in 15 s" % backs)
	check(most <= 7, "and never far from the hero (%d)" % most)


func lost(m: Dictionary) -> int:
	return int(m["maxhp"]) - int(m["hp"])


func sellswords() -> void:
	await on_open_floor()
	var c: Vector2i = g.player
	var garrick := only("garrick", "shoulder_rush")
	put(garrick, c + Vector2i(-1, 0))
	var foe := post(c + Vector2i(3, 0))
	foe["stun_t"] = 0.1
	foe["atk_t"] = 1.0e9
	await wait(25)
	check(g.party.fight.used.get("shoulder_rush", 0) == 1 and g.cheb(garrick["pos"] - foe["pos"]) == 1 and (garrick["draw"] as Vector2).distance_to(Vector2(garrick["pos"])) < 0.05, "the Sellsword rushes a foe 4 tiles off and is beside it")
	check(lost(foe) > 0 and float(foe["stun_t"]) > 0.4, "strikes it (%d) and it stands stunned (%.1f s)" % [lost(foe), foe["stun_t"]])
	check(g.hero.visible and g.hero.self_modulate.a == 1.0 and g.player == c, "the hero stays as he was")
	# Sunder: on one worth it
	garrick = only("garrick", "sunder")
	foe["stun_t"] = 1.0e9
	foe["maxhp"] = 40
	foe["hp"] = 30
	await wait(30)
	check(not g.party.fight.used.has("sunder"), "no Sunder for a foe that falls to a blow or two")
	foe["maxhp"] = 100000
	foe["hp"] = 100000
	garrick = only("garrick", "sunder")
	for i in 40:
		await process_frame
		garrick["shot_t"] = 1.0e6 if garrick["busy"] else garrick["shot_t"]
	check(g.party.fight.used.get("sunder", 0) == 1 and lost(foe) >= 2 * g.party.blow(garrick), "one for a strong one: %d" % lost(foe))
	# Iron Skin: three on him, and half of each blow
	for k in 2:
		post(c + Vector2i(3, -1 + 2 * k))
	garrick = only("garrick", "iron_skin")
	g.crew.shout(garrick, g.monsters.filter(func(m): return m["alive"]), 5.0)
	await wait(4)
	check(garrick["busy"] and g.party.of(garrick)["does"].skin_active(), "with three foes on him he wears Iron Skin")
	var was: int = garrick["hp"]
	g.crew.hurt(garrick, 40)
	check(was - int(garrick["hp"]) == 20, "and takes half a blow (%d of 40)" % (was - int(garrick["hp"])))
	check(not g.fx.buffs.has("iron"), "the hero wears none of it")
	await wait(int(60 * 5.2))
	was = garrick["hp"]
	g.crew.hurt(garrick, 40)
	check(was - int(garrick["hp"]) == 40, "for 5 s")


func ashcaller() -> void:
	await on_open_floor()
	var c: Vector2i = g.player
	# three foes close together on the Sellsword, five tiles from him: in he goes
	var perrin := only("perrin", "flashfire")
	put(mate("garrick"), c + Vector2i(2, 0))
	put(mate("morwen"), c + Vector2i(-3, 3))
	put(perrin, c + Vector2i(-2, 0))
	var foes: Array = [post(c + Vector2i(3, 0)), post(c + Vector2i(3, 1)), post(c + Vector2i(3, -1))]
	for i in 240:
		g.crew.shout(mate("garrick"), foes, 5.0)
		await process_frame
		if foes.all(func(m): return lost(m) > 0):
			break
	check(foes.all(func(m): return lost(m) > 0), "three foes stand close, and the Ashcaller walks in and burns them all (%s, from %s)" % [foes.map(lost), perrin["pos"] - c])
	# out again by Cinder Step
	perrin = only("perrin", "cinder_step")
	var near := post(perrin["pos"] + Vector2i(0, 1)) if not g.is_solid(perrin["pos"] + Vector2i(0, 1)) and g.tile_free(perrin["pos"] + Vector2i(0, 1)) else post(g.party.near(perrin["pos"], 1, 1)[0])
	var at: Vector2i = perrin["pos"]
	g.smoulders.clear()
	for i in 60:
		await process_frame
		if perrin["pos"] != at:
			break
	var hid: bool = (perrin["spr"] as Sprite2D).self_modulate.a == 0.0
	var nearest := 99
	for m: Dictionary in g.party.fight.foes():
		nearest = mini(nearest, g.cheb(m["pos"] - perrin["pos"]))
	check(perrin["pos"] != at and nearest >= 2 and g.cheb(perrin["pos"] - at) <= 4 and g.party.fight.open(at, perrin["pos"]), "a foe beside him, he is gone in ash, %d tiles from the nearest" % nearest)
	check(g.smoulders.size() == 1 and g.smoulders[0]["tile"] == at and g.smoulders[0].has("hit"), "the floor he left smoulders with his own fire")
	check(hid and g.hero.self_modulate.a == 1.0, "he is hidden on his way, the hero is not")
	await wait(60)
	check((perrin["spr"] as Sprite2D).self_modulate.a == 1.0 and (perrin["draw"] as Vector2).distance_to(Vector2(perrin["pos"])) < 0.05, "and stands there again")
	# never to the far side of a wall, wherever he is pressed
	var tried := 0
	var through := 0
	for k in 400:
		var t: Vector2i = g.monsters[0]["pos"] + Vector2i(randi_range(-20, 20), randi_range(-20, 20)) if k % 2 == 0 else c + Vector2i(randi_range(-16, 16), randi_range(-16, 16))
		if not g.crew.may_stand(t) or g.cheb(t - c) > 30:
			continue
		put(perrin, t)
		near["pos"] = t + [Vector2i(1, 0), Vector2i(0, 1), Vector2i(-1, 0), Vector2i(0, -1)][k % 4]
		g.player = t
		var to: Vector2i = g.party.fight._far_tile(perrin)
		tried += 1
		through += 1 if to != t and not (g.party.fight.open(t, to) and not g.is_solid(to)) else 0
	g.player = c
	check(tried > 40 and through == 0, "from %d places he never steps through a wall" % tried)
	# Ash Ward
	await on_open_floor()
	perrin = only("perrin", "ash_ward")
	put(perrin, g.player + Vector2i(3, 0))
	post(g.player + Vector2i(4, 0))
	await wait(4)
	var was: int = perrin["hp"]
	g.crew.hurt(perrin, 40)
	check(g.party.of(perrin)["does"].ward_active() and was - int(perrin["hp"]) == 20, "a foe on him, he wears Ash Ward and takes half (%d of 40)" % (was - int(perrin["hp"])))
	# and his Firebolt burns whoever stands beside its target
	await on_open_floor()
	perrin = only("perrin", "firebolt")
	c = g.player
	put(perrin, c + Vector2i(-2, 0))
	foes = [post(c + Vector2i(2, 0)), post(c + Vector2i(3, 0))]
	g.attack_target = foes[0]
	await wait(60)
	check(lost(foes[0]) > lost(foes[1]) and lost(foes[1]) > 0, "his Firebolt burns the foe beside its target for half (%d, %d)" % [lost(foes[0]), lost(foes[1])])


func saltbinder() -> void:
	await on_open_floor()
	var c: Vector2i = g.player
	var morwen := only("morwen", "bitter_mark")
	put(morwen, c + Vector2i(-2, 0))
	var foe := post(c + Vector2i(3, 0))
	var other := post(c + Vector2i(3, 2))
	await wait(6)
	check(float(foe.get("mark_t", 0.0)) > 7.0 or float(other.get("mark_t", 0.0)) > 7.0, "the Saltbinder marks a strong foe")
	var marked: Dictionary = foe if float(foe.get("mark_t", 0.0)) > 0.0 else other
	var was: int = marked["hp"]
	g.mobs.hurt_monster(marked, 100, false)
	check(was - int(marked["hp"]) == 120, "it takes a fifth more of any blow (%d for 100)" % (was - int(marked["hp"])))
	g.floaters.clear()
	was = marked["hp"]
	await wait(120)
	check(int(marked["hp"]) < was and g.floaters.size() > 0 and g.floaters.all(func(f): return f["small"]), "and the salt eats it, in small numbers (%d in 2 s)" % (was - int(marked["hp"])))
	# her Captain
	morwen = only("morwen", "bind_drowned")
	var asleep := post(c + Vector2i(0, 3), false)
	await wait(4)
	var cap = g.crew.captain()
	check(cap != null and g.crew.whose == "morwen" and g.cheb(cap["pos"] - morwen["pos"]) <= 2, "two foes awake, she raises the Drowned Captain beside her")
	if cap == null:
		return
	check(not g.crew.up() and not g.crew.can_jump() and g.crew.keep().is_empty(), "he is no ring of the hero's")
	check(g.fx.by == null and absi(int(cap["hp_max"]) - int(0.6 * morwen["hp_max"])) <= 1, "his health is a share of hers")
	var most := 0
	g.floaters.clear()
	was = foe["hp"] + other["hp"]
	foe["mark_t"] = 0.0
	foe["salt_t"] = 0.0
	other["mark_t"] = 0.0
	other["salt_t"] = 0.0
	var big := 0
	for i in 1200:
		await process_frame
		most = maxi(most, g.crew.sailors().size())
		big += g.floaters.filter(func(f): return not f["small"]).size()
	check(most == int(Party.CREW["most"]), "%d sailors rise round him" % most)
	check(foe["hp"] + other["hp"] < was and big == 0, "they strike (%d in 20 s), in small grey numbers" % (was - foe["hp"] - other["hp"]))
	check(not asleep["engaged"] and lost(asleep) == 0, "and wake nobody")
	g.hero_dead = true
	await wait(30)
	check(g.crew.captain() != null, "the hero dead, they fight on with her")
	g.hero_dead = false
	die(morwen)
	await wait(3)
	check(g.crew.captain() == null and g.crew.sailors().is_empty() and g.crew.whose == "", "she falls, and they sink with her")
	# and a stair
	await on_open_floor()
	morwen = only("morwen", "bind_drowned")
	post(g.player + Vector2i(3, 0))
	post(g.player + Vector2i(3, 1))
	await wait(4)
	check(g.crew.captain() != null, "raised again")
	g.load_map("warrens_2", "u")
	await wait(3)
	check(g.crew.captain() == null and g.crew.whose == "" and mates().size() == 3, "they stay behind at a stair")
	check(g.party.here.filter(func(m): return m["id"] == "morwen")[0]["does"].left("bind_drowned") <= 2.0, "and she can raise them on the next floor")
	# the hero's own Captain is as he was
	g.inv.hero_class = "saltbinder"
	g.crew.call_captain(false)
	check(g.crew.up() and g.crew.whose == "", "the hero's own answers to him")
	g.crew.clear()
	g.inv.hero_class = "sellsword"


# The bosses' marks.
func marks() -> void:
	for d: String in FLOORS:
		g.inv.hero_class = "sellsword"
		g.inv.party = {"to": d, "done": false, "levels": {}}
		come_whole(d)
		g.load_map(FLOORS[d][-1], "u")
		g.party.hello_t = 0.0
		var boss: Dictionary = g.monsters.filter(func(m): return m["boss"])[0]
		boss["maxhp"] = 10000000
		boss["hp"] = 10000000
		boss["engaged"] = true
		boss["stun_t"] = 1.0e9
		boss["cast_cd"] = 1.0e9
		g.god_mode = false
		# each of the four on a marked tile, then none
		for on: bool in [true, false]:
			var spots: Array = g.party.near(boss["pos"], 1 if on else 5, 4)
			stand(spots[0])
			for k in 3:
				put(mates()[k], spots[k + 1])
				mates()[k]["flinch"] = false
				mates()[k]["hp"] = mates()[k]["hp_max"]
			g.hero_hp = g.max_hp()
			boss["next_cast"] = "slam"
			g.mobs.start_cast(boss)
			var c: Dictionary = boss["cast"]
			g.mobs.resolve_cast(boss, c)
			var lost: Array = mates().map(func(x): return x["hp_max"] - x["hp"])
			check(lost.size() == 3 and lost.all(func(l): return l == (int(boss["slam"]) if on else 0)) and (g.hero_hp < g.max_hp()) == on, "%s: a slam strikes %s (the hero %d, they %s)" % [FLOORS[d][-1], "each of the four who stands in it" if on else "nobody out of it", g.max_hp() - g.hero_hp, lost])
			check(mates().all(func(x): return x.get("flinch", false) == on), "and throws them" if on else "nor thrown")
		g.god_mode = true
		# the embers: on each as often
		var on_whom := {}
		for i in 400:
			boss["next_cast"] = "firefall"
			g.mobs.start_cast(boss)
			var mid := Vector2i(boss["cast"]["tiles"][boss["cast"]["tiles"].size() / 2])
			var who := "nobody"
			for x: Dictionary in mates() + [{"mate": "hero", "pos": g.player}]:
				if x["pos"] in boss["cast"]["tiles"] and (who == "nobody" or g.cheb(x["pos"] - mid) == 0):
					who = x["mate"]
			on_whom[who] = int(on_whom.get(who, 0)) + 1
			boss["cast"] = null
			boss["biting"] = false
		check(not on_whom.has("nobody") and on_whom.size() == 4 and on_whom.values().all(func(k): return k > 60 and k < 145), "%s: the embers fall on each of the four (%s)" % [FLOORS[d][-1], on_whom])
		# they leave a slam's tiles, mostly
		if d == "warrens":
			await leaving(boss)
			await quiet_words(boss)


func leaving(boss: Dictionary) -> void:
	var off := 0
	var late := 0
	var in_it := 0
	stand(g.party.near(boss["pos"], 5, 1)[0])
	for round in 24:
		for k in mates().size():
			put(mates()[k], g.party.near(boss["pos"], 1, 1)[0])
			mates()[k]["hp"] = mates()[k]["hp_max"]
		await wait(20)
		boss["next_cast"] = "slam"
		boss["biting"] = false
		boss["stun_t"] = 0.0
		g.mobs.start_cast(boss)
		boss["cast_cd"] = 1.0e9
		boss["atk_t"] = 1.0e9      # (no bite between)
		var tiles: Array = boss["cast"]["tiles"]
		var stood := mates().map(func(x): return x["pos"] in tiles)
		for i in 300:
			if boss["cast"] == null:
				break
			await process_frame
		boss["stun_t"] = 1.0e9
		for k in stood.size():
			if stood[k]:
				if mates()[k]["hp"] < mates()[k]["hp_max"]:
					late += 1
				else:
					off += 1
		await wait(10)
	check(off + late >= 40 and off >= (off + late) * 6 / 10 and late >= 1, "of %d who stood in a slam's marks %d got off in time, %d too late" % [off + late, off, late])


# A long fight: never two lines within 10 s.
func quiet_words(boss: Dictionary) -> void:
	var at: Array[float] = []
	var t := 0.0
	var said: int = g.chat_ui.said
	g.party.fight.quiet_t = 0.0
	boss["stun_t"] = 0.0
	boss["atk_t"] = 0.0
	boss["cast_cd"] = 1.0
	boss["next_cast"] = "slam"
	for i in 3600:
		if i >= 1800 and i % 30 == 0:      # (now there is something to say twice a second)
			g.party.fight.speak(g.party.of(mates()[i % 3]), Chatter.PARTY["slam"][0])
		await process_frame
		t += 1.0 / 60.0
		if g.chat_ui.said > said:
			at.append(t)
			said = g.chat_ui.said
		for x: Dictionary in mates():
			x["hp"] = maxi(x["hp"], x["hp_max"] / 2)
	var least := 1.0e9
	for i in range(1, at.size()):
		least = minf(least, at[i] - at[i - 1])
	check(at.size() >= 3 and at.size() <= 6 and least >= 9.9, "in a minute they speak %d times, at least %.1f s apart" % [at.size(), least])
	# and the last word waits its turn
	g.party.fight.quiet_t = 3.0
	boss["hp"] = 1
	g.mobs.hurt_monster(boss, 10, false)
	await wait(260)
	check(g.chat_ui.log_lines[-1]["text"] in Chatter.PARTY["won"], "and once it is dead: %s" % g.chat_ui.log_lines[-1]["text"])


# Six foes awake on them for half a minute: each uses all he has, and a frame costs what perf_logic.gd allows.
func pack() -> void:
	for cls: String in ["sellsword", "saltbinder"]:
		await on_open_floor(cls)
		ready()
		g.party.fight.used.clear()
		var c: Vector2i = g.player
		for k in 6:
			var m: Dictionary = g.spawn_monster(["gnawer", "cinder_gnawer"][k % 2], g.party.near(c, 3, 6)[k] if k > 1 else g.party.near(mate("perrin")["pos"], 1, 2)[k], false, false, false, 0.0)
			m["maxhp"] = 100000
			m["hp"] = 100000
			m["engaged"] = true
			if k == 0:
				g.attack_target = m
		var spent := 0
		var worst := 0
		var frames := 0
		for i in 1500:
			if i % 300 == 0:
				g.hero_hp = int(g.max_hp() * 0.5)
			for x: Dictionary in mates():
				x["hp"] = maxi(x["hp"], x["hp_max"] / 3)
			var t0 := Time.get_ticks_usec()
			g._process(1.0 / 60.0)
			var us := Time.get_ticks_usec() - t0
			spent += us
			worst = maxi(worst, us)
			frames += 1
			if i % 30 == 0:
				await process_frame      # (tweens, timers)
		var wants := {}
		for m: Dictionary in g.party.here:
			for id: String in Party.DOES[m["id"]]:
				wants[id] = true
		wants.erase("shoulder_rush")      # (six foes close in at once and leave no room for it: sellswords())
		check(mates().size() == 3 and wants.keys().all(func(id): return int(g.party.fight.used.get(id, 0)) > 0), "beside a %s, six foes: each ability is used (%s)" % [cls, g.party.fight.used])
		check(spent / 1000.0 / frames < 8.0, "in %.2f ms a frame, %.1f at the worst (perf_logic.gd: 8)" % [spent / 1000.0 / frames, worst / 1000.0])
	g.inv.hero_class = "sellsword"


# ---------------------------------------------------------------- T204, the run back

# The three by the first stair of `d`, whole, nobody on the road.
func come_whole(d: String) -> void:
	g.load_map("saltmere", "S")
	g.run_back.away.clear()
	g.party.ask(d)
	g.load_map(d, "S")


# The hero goes down to floor `i` of `d` (0: the first), each floor's foes by the way dead behind him.
func go_down(d: String, i: int) -> void:
	come_whole(d)
	for k in range(1, i + 1):
		quiet()
		g.load_map(FLOORS[d][k], "u")
		clear(FLOORS[d][k - 1])
	quiet()


func clear(id: String) -> void:      # as the floor remembers it when he has killed whatever stood by its way
	for t: Vector2i in g.run_back.ways[id]["foes"]:
		g.mobs.floor_memory[id]["mons"][t] = {"alive": false, "respawn_t": 180.0, "corpse_t": 0.0, "elite": false, "maxhp": 1, "hp": 0,
			"tint": Color.WHITE, "scale": 1.0, "xp_mult": 1, "dmg_mult": 1.0}


func die(n: Dictionary) -> Dictionary:      # one of the party; their row
	var m: Dictionary = g.party.of(n)
	g.crew.hurt(n, 1000000)
	return m


# Lets the run go on for `secs`, 0.1 s at a time; what is said meanwhile, [when, who, line].
func run(secs: float, until := Callable()) -> Array:
	var out: Array = []
	var said: int = g.chat_ui.said
	for i in roundi(secs * 10.0):
		g.run_back.tick(0.1)
		while said < g.chat_ui.said:
			var e: Dictionary = g.chat_ui.log_lines[g.chat_ui.log_lines.size() - (g.chat_ui.said - said)]
			out.append([(i + 1) * 0.1, e["name"], e["text"]])
			said += 1
		if until.is_valid() and until.call():
			break
	return out


# A chat row holds one line: a longer one would lose its end, and the priest's gold with it.
func words() -> void:
	var said: Array = []
	for id: String in Party.RUN:
		var called: String = Party.MATES[id]["name"]
		var r: Dictionary = Party.RUN[id]
		for l: String in [r["wake"], r["mouth"], r["clear"], r["full"]] + Party.WON + Party.MET + Party.CARRY_HELLO:
			said.append([called, l])
		for d: String in Party.ROAD:
			for l: Array in r[d]:
				said.append([called, l[1]])
	for id: String in Party.MATES:      # T202
		for what: String in Chatter.PARTY:
			for l: String in Chatter.PARTY[what]:
				said.append([Party.MATES[id]["name"], l])
	said.append(Party.ALONE)      # T203
	var priest: Dictionary = Chatter.PRIEST
	for l: String in priest["alone"] + [priest["paid"] % 200, priest["short"] % [200, 199], priest["poor"]]:
		said.append([priest["name"], l])
	for s: Array in said:
		g.chat_ui.say(s[0], s[1], Color.WHITE, null)
		var row: RichTextLabel = g.chat_ui.labels[-1]
		check(row.get_line_count() == 1, "one row of chat holds '%s: %s' (%d)" % [s[0], s[1], row.get_content_width()])


func roads() -> void:
	g.load_map("saltmere", "S")
	var from: Vector2i = g.markers["chapel"]
	check(not g.is_solid(from) and g.way_between(from, g.markers["S"]), "the waking place %s is open ground with a way to the town" % from)
	for d: String in Party.DUNGEONS:
		var way: Array[Vector2i] = g.astar.get_id_path(from, g.markers["D" if d == "warrens" else "F"])
		var tiles: float = g.run_back._length(way)
		check(absf(tiles - float(Party.ROAD[d])) <= 0.1 * tiles, "%s: the road is %.0f tiles, %.0f s (data/party.gd says %.0f)" % [d, tiles, tiles * g.STEP_TIME, Party.ROAD[d]])
		check(absf(g.run_back.road(d) - {"warrens": 63.0, "hollow": 70.0}[d]) < 1.0, "%s: the run takes %.0f s" % [d, g.run_back.road(d)])
	for id: String in Party.MATES:
		check(Party.RUN.has(id) and Party.DUNGEONS.keys().all(func(d): return Party.RUN[id][d].size() >= 1), "%s has words for the run" % id)
	check(Party.FLOORS == FLOORS, "the floors in order")


func run_back_clear() -> void:
	# a floor remembers who is dead by its way, and for how long
	come_whole("warrens")
	await wait(2)
	var foe: Dictionary = g.monsters.filter(func(m): return m["alive"] and m.has("spawn_tile"))[0]
	var tile: Vector2i = foe["spawn_tile"]
	g.mobs.kill_monster(foe, false)
	g.load_map("warrens_2", "u")
	check(not g.mobs.lives("warrens", tile), "a foe killed on the floor above is dead there")
	g.mobs.floor_skew += 181.0
	check(g.mobs.lives("warrens", tile), "and back after 181 s")
	g.mobs.floor_skew -= 181.0
	check(g.run_back.shut(), "a floor run through and not cleared is shut")
	# the third floor, the way clear
	go_down("warrens", 2)
	check(g.map_id == "warrens_3" and mates().size() == 3 and not g.run_back.shut(), "on the third floor with three, the way behind them clear")
	var road: float = g.run_back.road("warrens")
	var floors: float = g.run_back.down_secs()
	check(floors > 80.0 and floors < 200.0, "two floors to run besides: %.0f s" % floors)
	var one: Dictionary = mates()[1]
	var m := die(one)
	check(m["back"] == "lies" and g.party.bars()[1][3] == "" and g.party.fallen.size() == 1, "one dies and lies there")
	for i in 45:
		g.party.tick(0.1)
	check(g.party.fallen.is_empty() and m["back"] == "road", "a few seconds, and is gone")
	var note: String = g.party.bars()[1][3]
	check(note.ends_with(" s") and absf(note.to_int() - (road + floors - 0.5)) < 5.0, "the bar shows the seconds until they are here: %s" % note)
	var said := run(road + 5.0)
	print("     the run: ", said)
	var words: Dictionary = Party.RUN[m["id"]]
	check(said.map(func(s): return s[2]) == [words["warrens"][0][1], words["warrens"][1][1], words["clear"]], "the chat follows them up the road, and the way is still clear")
	check(absf(float(said[2][0]) - (road - 0.5)) < 0.5, "at the mouth when he would be (%.1f s)" % said[2][0])
	check(m["back"] == "floors" and mates().size() == 2, "and on down the floors")
	run(floors - 10.0)
	check(mates().size() == 2, "not here before the floors are run")
	run(30.0, func(): return m["back"] == "")
	check(m["back"] == "" and mates().size() == 3 and m["npc"]["hp"] == g.party.hp_of(m), "then down the stair to him, whole")
	check(g.cheb(m["npc"]["pos"] - g.player) <= g.party.SEEN + 4 and g.party.bars()[1] == ["Perrin Sloe", 1.0, true, ""], "beside him, the bar full again")
	# he has gone far from the stair: they come up from it, within sight, not onto him
	m = die(m["npc"])
	stand(g.run_back.leg[mini(60, g.run_back.leg.size() - 1)] if g.run_back.leg.size() > 60 else g.party.near(g.player, 40, 1)[0])
	run(500.0, func(): return m["back"] == "")
	check(m["back"] == "" and g.cheb(m["npc"]["pos"] - g.player) >= 4, "far from the stair they come running into sight (%d tiles off)" % g.cheb(m["npc"]["pos"] - g.player))
	# on the first floor there is nothing between
	come_whole("warrens")
	quiet()
	m = die(mates()[0])
	said = run(road + 10.0, func(): return m["back"] == "")
	check(m["back"] == "" and said[said.size() - 1][2] == Party.RUN[m["id"]]["mouth"] and g.cheb(m["npc"]["pos"] - g.markers["S"]) <= 3, "on the first floor they come in by its stair")


func run_back_full() -> void:
	go_down("warrens", 2)
	var m := die(mates()[2])
	run(30.0)
	g.mobs.floor_skew += 200.0      # the dead come back after 180 s
	run(1.0)
	check(g.party.bars()[2][3].to_int() in range(1, 41), "it has filled meanwhile: the bar counts to the mouth only (%s)" % g.party.bars()[2][3])
	var said := run(60.0)
	check(m["back"] == "waits" and said[said.size() - 1][2] == Party.RUN[m["id"]]["full"], "it has filled again: %s" % [said[said.size() - 1]])
	check(g.party.bars()[2] == ["Morwen Tarr", 0.0, false, "at the entrance"] and mates().size() == 2, "the bar says where")
	g.mobs.forget(FLOORS["warrens"])
	g.load_map("warrens_2", "v")
	check(mates().size() == 2 and g.party.bars()[2][3] == "at the entrance", "not on the floor between")
	g.load_map("warrens", "v")
	check(mates().size() == 3 and g.cheb(m["npc"]["pos"] - g.markers["S"]) <= 4, "by the first stair")
	quiet()
	var at: Vector2i = m["npc"]["pos"]
	await wait(60)
	check(m["back"] == "waits" and m["npc"]["pos"] == at, "where they stay until he comes")
	stand(g.party.near(at, 4, 1)[0])
	await wait(5)
	check(m["back"] == "" and g.party.bars()[2] == ["Morwen Tarr", 1.0, true, ""], "and fall in")
	stand(g.party.near(at, 14, 1)[0])
	await wait(200)
	check(g.cheb(m["npc"]["pos"] - g.player) <= 4, "and follow")
	g.mobs.floor_skew -= 200.0
	# he goes on without: down again, they wait on
	go_down("warrens", 1)
	m = die(mates()[0])
	g.mobs.floor_skew += 200.0
	run(80.0)
	g.load_map("warrens_3", "u")
	check(m["back"] == "waits" and mates().size() == 2, "or he goes on without")
	g.mobs.floor_skew -= 200.0


# A Daylight Salt, or the mouth: those who stood are by the first stair, whoever runs is still on the road.
func run_and_leave() -> void:
	go_down("warrens", 1)
	var m := die(mates()[0])
	run(20.0)
	g.inv.salts["salt_day"] = 1
	check(g.use_salt("salt_day"), "a Daylight Salt")
	g.tick_salt(5.0)
	check(g.map_id == "saltmere" and g.player == g.markers["R"] and g.party.bars().is_empty(), "takes him to the mouth")
	run(5.0)
	g.load_map("warrens", "S")
	check(mates().size() == 2 and not m["id"] in names() and absf(g.party.bars()[0][3].to_int() - (g.run_back.road("warrens") - 21.0)) < 3.0, "the two are by the first stair, the third still on the road: %s" % [g.party.bars()[0]])
	g.load_map("saltmere", "R")
	var said := run(60.0)
	check(g.run_back.away.is_empty() and said[said.size() - 1][2] == Party.RUN[m["id"]]["mouth"], "at the mouth while he is outside")
	g.load_map("warrens", "S")
	check(mates().size() == 3, "all three by the stair then")
	# the game closed while one runs
	die(mates()[1])
	run(10.0)
	var data := SaveFile.read("user://save.json")
	g.load_map("saltmere", "S")
	g.run_back = load("res://run_back.gd").new(g)      # a new run of the game knows only the save
	SaveFile.write("user://save.json", data)
	g.inv.load_save()
	g.load_map("warrens", "S")
	check(mates().size() == 3, "closed while one runs: by the first stair on the next way in")
	# sent to the other dungeon meanwhile
	die(mates()[1])
	g.load_map("saltmere", "S")
	check(g.run_back.away.size() == 1, "one on the road")
	g.party.ask("hollow")
	g.load_map("hollow", "S")
	check(mates().size() == 3, "asked for the Deep, all three are there")


func kill_hero() -> void:
	g.god_mode = false
	g.hero_hp = 1
	g.damage_hero(1000, Color.WHITE)
	g.god_mode = true


# A foe awake beside the hero that cannot be killed (or, `hp`, can).
func awake_foe(kind: String, hp := 100000) -> Dictionary:
	var foe: Dictionary = g.spawn_monster(kind, g.party.near(g.player, 1, 1)[0])
	foe["maxhp"] = hp
	foe["hp"] = hp
	foe["engaged"] = true
	return foe


func hero_first() -> void:
	come_whole("warrens")
	quiet()
	g.inv.gold = 500
	await wait(80)
	stand(g.party.near(g.player, 12, 1)[0])
	await wait(150)
	var foe := awake_foe("gnawer")
	await wait(30)
	var before: int = foe["hp"]
	kill_hero()
	check(g.hero_dead and g.run_back.wiped == "", "he dies first: no wipe while they stand")
	for x: Dictionary in mates():
		x["hp"] = 100000
	await wait(400)
	check(g.hero_dead and g.map_id == "warrens" and foe["engaged"] and int(foe["hp"]) < before, "they fight on and he watches (%d off it)" % (before - int(foe["hp"])))
	check(mates().any(func(x): return x["hp"] < 100000), "and it bites them")
	check(g.hud.wake_button.visible, "with a button to wake in the chapel")
	# they win: what it dropped is his, and he wakes by himself a little later
	g.ground_items.append({"tile": g.party.near(g.player, 2, 1)[0], "id": "gold", "gold": 77, "age": 0.0})
	foe["hp"] = 1
	for i in 200:
		await process_frame
		if not foe["alive"]:
			break
	await wait(5)
	check(not foe["alive"] and g.run_back.won and g.chat_ui.log_lines[-1]["text"] in Party.WON, "they win it")
	check(g.inv.gold >= 577 and g.ground_items.filter(func(i): return i["id"] == "gold").is_empty(), "and bring him what lies there (%d gold)" % g.inv.gold)
	check(g.hero_dead, "he lies there a moment more")
	var gold: int = g.inv.gold
	await wait(int(g.HERO_RESPAWN * 60.0) + 30)
	check(not g.hero_dead and g.map_id == "saltmere" and g.cheb(g.player - g.markers["chapel"]) <= 1 and g.hero_hp == g.max_hp(), "then wakes in the chapel, whole")
	check(g.inv.gold == gold and g.chat_ui.log_lines.any(func(l): return l["text"] in g.Chatter.PRIEST["alone"]), "with the priest's word, and nothing to pay")
	g.load_map("warrens", "S")
	check(mates().size() == 3, "they wait by the first stair")
	# the button
	quiet()
	foe = awake_foe("gnawer")
	await wait(10)
	kill_hero()
	await wait(10)
	check(g.hud.wake_button.visible and g.map_id == "warrens", "or he does not stay to watch")
	g.hud.wake_button.pressed.emit()
	check(not g.hero_dead and g.player == g.markers["chapel"], "and wakes at once")
	await wait(2)
	check(not g.hud.wake_button.visible, "the button goes")
	g.load_map("warrens", "S")
	check(mates().size() == 3, "those who still stood wait by the first stair")
	# alone: in a dungeon and in the province
	g.party.ask("hollow")
	g.load_map("warrens", "S")
	gold = g.inv.gold
	kill_hero()
	check(not g.hud.wake_button.visible, "alone there is nothing to watch")
	await wait(int(g.HERO_RESPAWN * 60.0) + 30)
	check(not g.hero_dead and g.cheb(g.player - g.markers["chapel"]) <= 1 and g.inv.gold == gold, "alone he wakes in the chapel after 3 s and pays nothing")
	g.load_map("saltmere", "R")
	kill_hero()
	g.respawn_hero()
	check(g.player == g.markers["chapel"] and g.draw_grid == Vector2(g.player) and g.inv.gold == gold, "from the province too")


# All four dead: hero last, then hero first; much gold, little, none.
func wipes() -> void:
	g.inv.level = 6
	for how: Array in [["last", 1000, 60], ["first", 25, 25], ["last", 0, 0]]:
		go_down("warrens", 1)
		await wait(2)
		g.inv.gold = how[1]
		var was_him := [g.inv.level, g.inv.xp, g.inv.equipped.duplicate(), g.max_hp(), g.inv.bag.duplicate()]
		check(g.mobs.floor_memory.has("warrens"), "the first floor remembers its dead")
		var foe := awake_foe("gnawer")
		if how[0] == "first":
			kill_hero()
			check(g.run_back.wiped == "", "he is dead, they are not")
		for x: Dictionary in mates():
			die(x)
		if how[0] == "last":
			check(g.run_back.wiped == "", "they are dead, he is not")
			kill_hero()
		check(g.run_back.wiped == "warrens", "all four dead, the hero %s: a wipe" % how[0])
		await wait(20)
		check(not foe["engaged"] and foe["hp"] == foe["maxhp"], "nobody left: the foe goes home and is whole")
		await wait(int(g.HERO_RESPAWN * 60.0) + 30)
		check(not g.hero_dead and g.map_id == "saltmere", "he wakes")
		check(g.inv.gold == int(how[1]) - int(how[2]) and g.inv.gold >= 0, "%d gold: the rite takes %d (%d left)" % [how[1], how[2], g.inv.gold])
		check(SaveFile.read("user://save.json").get("gold", -1) == g.inv.gold, "and it is saved")
		check(was_him == [g.inv.level, g.inv.xp, g.inv.equipped, g.max_hp(), g.inv.bag], "he is no weaker for it")
		check(FLOORS["warrens"].all(func(id): return not g.mobs.floor_memory.has(id)), "every floor is full again")
		check(g.run_back.away.size() == 3 and g.run_back.wiped == "", "and all three have the road to run")
		var said: String = g.chat_ui.log_lines.filter(func(l): return l["name"] == g.Chatter.PRIEST["name"])[-1]["text"]
		check(said == (g.Chatter.PRIEST["poor"] if how[2] == 0 else g.Chatter.PRIEST["paid"] % 60 if how[2] == 60 else g.Chatter.PRIEST["short"] % [60, 25]), "the priest says so: %s" % said)
	g.load_map("warrens", "S")
	check(mates().is_empty() and g.party.bars().all(func(b): return not b[2]), "in again at once: nobody there yet")
	quiet()
	run(80.0)
	check(mates().size() == 3, "a minute later they are")


# The hero runs off while one is in a blow: he stands it out with the hero near, and until it has landed; then he is free to run, and
# strikes again no sooner than if he had stood.
func runs_on() -> void:
	await on_open_floor()
	var n := mate("garrick")
	var foe := awake_foe("fox")
	put(n, g.party.near(foe["pos"], 1, 1)[0])
	var here: Vector2i = g.player
	var away: Vector2i = g.party.near(n["pos"], 9, 1)[0]
	for how: Array in [[here, true, true, "near"], [away, false, true, "far off, before it has landed"], [away, true, false, "far off, once it has"]]:
		stand(how[0])
		n["victim"] = foe
		n["busy"] = true
		n["clip"] = "Attack"
		n["anim"] = "Attack"
		n["anim_t"] = 0.2 if how[1] else 0.0
		n["hit_done"] = how[1]
		n["shot_t"] = 0.0
		await wait(1)
		check(n["busy"] == how[2], "the hero %s: he %s" % [how[3], "stands out his blow" if how[2] else "runs on"])
	check(n["victim"] == null and float(n["shot_t"]) > g.party.REST + 0.1, "and strikes no sooner for it (%.2f s)" % float(n["shot_t"]))


# One with no way at all to the hero steps out beside him from 12 tiles off, and from 11 he stays where he is and looks for one.
func shut_off() -> void:
	await on_open_floor()
	var n := mate("garrick")
	for off: int in [11, 12]:
		var at: Vector2i = g.party.near(g.player, off, 1)[0]
		put(n, at)
		var shut: Array = []
		for dy in range(-1, 2):
			for dx in range(-1, 2):
				var t := at + Vector2i(dx, dy)
				if t != at and not g.astar.is_point_solid(t):
					g.astar.set_point_solid(t, true)
					shut.append(t)
		g.party.way(n, g.player, g.party.KEEP)
		var now: int = g.cheb(n["pos"] - g.player)
		check(g.cheb(at - g.player) == off and (now <= 2 if off == 12 else n["pos"] == at), "shut in %d tiles off he %s (%d)" % [off, "steps out beside the hero" if off == 12 else "stays", now])
		for t: Vector2i in shut:
			g.astar.set_point_solid(t, false)


# A boss nobody fights is whole again: he leaves the chamber, or all are dead; not while the party fights on over his body.
func boss_whole() -> void:
	g.inv.boss_kills = {}
	for d: String in FLOORS:
		var room: String = FLOORS[d][-1]
		come_whole(d)
		g.load_map(room, "u")
		var boss: Dictionary = g.monsters.filter(func(m): return m["boss"])[0]
		boss["hp"] = 50
		boss["engaged"] = true
		g.load_map(FLOORS[d][-2], "v")
		g.load_map(room, "u")
		boss = g.monsters.filter(func(m): return m["boss"])[0]
		check(boss["hp"] == boss["maxhp"], "%s: he leaves the wounded boss, and it is whole when he comes back" % room)
		var at: Vector2i = g.party.near(boss["pos"], 1, 1)[0]
		stand(at)
		for x: Dictionary in mates():
			x["pos"] = g.party.near(boss["pos"], 1, 1)[0]
			x["draw"] = Vector2(x["pos"])
			x["hp"] = 100000
			x["hp_max"] = 100000
		boss["maxhp"] = 100000       # (they must not have killed it before the test has looked)
		boss["hp"] = 100000 - 60
		boss["engaged"] = true
		boss["cast_cd"] = 0.2
		for i in 240:
			await process_frame
			if boss["cast"] != null:
				break
		check(boss["cast"] != null, "%s: a slam is on its way" % room)
		kill_hero()
		await wait(300)
		check(boss["engaged"] and int(boss["hp"]) < int(boss["maxhp"]) - 60, "%s: he is dead, they fight it on (%d of %d)" % [room, boss["hp"], boss["maxhp"]])
		check(boss["cast"] == null or boss["called_cubs"] == false, "nor is he struck again")
		boss["mark_t"] = 6.0       # the Saltbinder's mark is on it as she falls: it goes with the fight
		boss["salt_t"] = 6.0
		boss["mark_dps"] = 40.0
		boss["mark_more"] = 0.2
		boss["mark_by"] = "morwen"
		for x: Dictionary in mates():
			die(x)
		for i in 60:      # (a bite it has begun it finishes first)
			await wait(1)
			if not boss["engaged"] and i > 18:
				break
		check(not boss["engaged"] and boss["hp"] == boss["maxhp"], "%s: all four dead, it is whole again (%s, %d of %d)" % [room, "awake" if boss["engaged"] else "at rest", boss["hp"], boss["maxhp"]])
		await wait(60)
		check(boss["hp"] == boss["maxhp"] and not boss["engaged"], "%s: and stays so, whatever still ate at it" % room)
		g.respawn_hero()
	g.inv.gold = 0
	g.load_map("saltmere", "S")
	g.run_back.away.clear()
	g.party.ask("warrens")


func old_save() -> void:
	var data := SaveFile.read("user://save.json")
	data.erase("party")
	SaveFile.write("user://save.json", data)
	g.inv.load_save()
	check(g.inv.party == {"to": "", "done": false, "levels": {}}, "an old save has no party")
	for junk in ["warrens", {"to": "saltmere", "done": 3}, 7, {"to": null}]:
		data["party"] = junk
		SaveFile.write("user://save.json", data)
		g.inv.load_save()
		check(g.inv.party["to"] == "", "nor one that says %s" % [junk])


# A foe beside him holds him: he is in a blow at it, or has found no way past.
func held(x: Dictionary) -> bool:
	if not x["busy"] and float(x.get("think_t", 0.0)) <= 0.0:
		return false
	return g.monsters.any(func(m: Dictionary) -> bool: return m["alive"] and m["engaged"] and g.cheb(m["pos"] - x["pos"]) <= 1)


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
		var apart := {}        # one of them -> frames in a row that he is a long way behind with no foe holding him (3 s is 60)
		var most := 0
		var gone := {}         # ... and held or not: foes that run after the hero shut a narrow way behind him, and he cuts through
		var longest := 0
		var stood := 0         # and on a stair's tile, standing
		var door := 0
		var frames := 0
		while g.map_id == id and frames < 20000:
			if frames % 20 == 0:
				g.attack_target = null
				g.target = down
				for x: Dictionary in mates():
					x["hp"] = x["hp_max"]
				for m: Dictionary in g.monsters:      # T203: how they follow, not how long a foe can hold them: each has its kind's own health here, as when this was measured
					if m["engaged"]:
						m["hp"] = mini(m["hp"], int(g.MonsterTypes.TYPES[m["type"]]["hp"]))
			await process_frame
			frames += 1
			if g.map_id != id:
				break
			var worst := 0
			for x: Dictionary in mates():
				var off: int = g.cheb(x["pos"] - g.player)
				var who: String = g.party.of(x)["id"]
				worst = maxi(worst, off)
				gone[who] = int(gone.get(who, 0)) + 1 if off > 10 else 0
				apart[who] = int(apart.get(who, 0)) + 1 if off > 10 and not held(x) else 0
				most = maxi(most, apart[who])
				longest = maxi(longest, gone[who])
			far = maxi(far, worst)
			stood = stood + 1 if on_door() else 0
			door = maxi(door, stood)
		check(g.map_id != id, "%s: the stair is reached in %d frames" % [id, frames])
		check(most < 60 and longest < 160 and door < 30, "%s: nobody left behind (%d tiles at most, over 10 for %d frames free to run, %d with foes in the way), nobody stands on a stair (%d)" % [id, far, most, longest, door])
	g.load_map("saltmere", "S")
	check(mates().is_empty(), "%s: they stay behind at its mouth" % d)
