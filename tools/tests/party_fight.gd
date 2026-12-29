# T203: the dungeons are made for four. tools/fight_bot.gd fights both bosses in blue gear with the party, each class once, stepping off the marks and
# drinking: some of it is won, none of it easily, and a won fight is no matter of seconds. In white standing still it is never won, nor alone.
# The whole table, twenty fights a cell, is tools/boss_table.py's (minutes); this one says when a change to the classes, the party or the bosses has moved it far.
#   XDG_DATA_HOME=<a folder of its own> godot --headless --path . --fixed-fps 60 -s tools/tests/party_fight.gd
extends SceneTree
const Bot := preload("res://tools/fight_bot.gd")
const Monsters := preload("res://data/monster_types.gd")
const FILES := ["user://save.json", "user://quests.json", "user://talents.json", "user://skills.json"]
const BOSSES := {"ember": ["warrens_den", 8, "Old Ember"], "vael": ["hollow_chamber", 13, "Vael"]}
var g
var bot
var was := {}
var bad := 0


func check(ok: bool, what: String) -> void:
	print("%s %s" % ["PASS" if ok else "FAIL", what])
	bad += 0 if ok else 1


func _initialize() -> void:
	for f: String in FILES:      # run_all.sh's tests share one save
		if FileAccess.file_exists(f):
			was[f] = FileAccess.get_file_as_string(f)
	g = load("res://main.tscn").instantiate()
	root.add_child(g)
	_run()


func put_back() -> void:
	for f: String in FILES:
		if was.has(f):
			FileAccess.open(f, FileAccess.WRITE).store_string(was[f])
		elif FileAccess.file_exists(f):
			DirAccess.remove_absolute(f)


func _run() -> void:
	for i in 30:
		await process_frame
	Engine.time_scale = 3.0
	bot = Bot.new(g)
	numbers()
	var all: Array = []
	for b: String in BOSSES:
		for c: String in Bot.BUILDS["boss"]:
			all.append(await fight(b, c, "blue", true, true))
	var won := all.filter(func(r: Dictionary) -> bool: return r["won"])
	var left := 0.0
	var fell := 0
	var secs := 0.0
	for r: Dictionary in all:
		left += 0.0 if r["won"] else float(r["left"]) / all.size()
		fell += int(r["fell"]) + (1 if r["hero_fell"] else 0)
	for r: Dictionary in won:
		secs += float(r["secs"]) / won.size()
	check(won.size() >= 1 and left < 0.3, "a party in blue can win: %d of %d, %.0f%% of the boss left on the average" % [won.size(), all.size(), 100.0 * left])
	check(fell >= 4, "and it costs them: %d of %d fell" % [fell, 4 * all.size()])
	check(won.is_empty() or secs > 45.0 and secs < 200.0, "a won fight takes %.0f s" % secs)
	for b: String in BOSSES:
		var still: Dictionary = await fight(b, "sellsword", "white", true, false)
		check(not still["won"], "%s: four in white who stand still lose, %.0f%% of the boss left" % [BOSSES[b][2], 100.0 * float(still["left"])])
		for c: String in ["sellsword", "saltbinder"]:      # (the Captain drew the boss's bites, and a Saltbinder alone won every other fight)
			var alone: Dictionary = await fight(b, c, "blue", false, true)
			check(not alone["won"], "%s: a %s alone in blue loses, %.0f%% of the boss left" % [BOSSES[b][2], c, 100.0 * float(alone["left"])])
	Engine.time_scale = 1.0
	put_back()
	print("PASS party_fight" if bad == 0 else "FAIL party_fight: %d" % bad)
	quit(0 if bad == 0 else 1)


# What the floors do to a kind, and that the province's own stay as they were.
func numbers() -> void:
	bot.make("reaper", 3, "blue", false, "warrens")
	for map: String in ["warrens", "hollow_4"]:
		bot.enter(map)
		var by: Dictionary = Monsters.FOR_FOUR[map]
		var ok := true
		for m: Dictionary in g.monsters:
			var mt: Dictionary = Monsters.TYPES[m["type"]]
			ok = ok and int(m["maxhp"]) == roundi(int(mt["hp"]) * float(by["hp"]) * (float(Monsters.ELITE["hp"]) if m["elite"] else 1.0))
		check(ok and not g.monsters.is_empty(), "%s: each of %d foes has %.1f times its kind's health" % [map, g.monsters.size(), by["hp"]])
	check(Monsters.TYPES.values().all(func(mt: Dictionary) -> bool: return not mt.get("boss", false) or mt.has("xp")), "each boss's experience is written down (else it is half its health)")
	bot.enter("saltmere")
	check(not Monsters.FOR_FOUR.has("saltmere") and g.monsters.all(func(m: Dictionary) -> bool: return m["elite"] or int(m["maxhp"]) == int(Monsters.TYPES[m["type"]]["hp"])), "the province's foes are as they were")


func fight(b: String, c: String, gear: String, party: bool, well: bool) -> Dictionary:
	seed(hash([b, c, gear, party, well]))
	bot.make(Bot.BUILDS["boss"][c], BOSSES[b][1], gear, party, g.party.dungeon_of(BOSSES[b][0]))
	bot.at_boss(BOSSES[b][0], well)
	while true:
		await process_frame
		if bot.tick(1.0 / 60.0 * Engine.time_scale):
			break
	var r: Dictionary = bot.result
	print("  %s, %s, %s, %s, %s: %s in %.0f s, he %s, %d of the three fell, %d potions, %.0f%% of the boss left" % [BOSSES[b][2], c, gear, "party" if party else "alone", "well" if well else "still",
		"won" if r["won"] else "lost", r["secs"], "fell" if r["hero_fell"] else "stood", r["fell"], r["potions"], 100.0 * float(r["left"])])
	return r
