# The save files (savefile.gd): each of the four comes back as it was written; a save cut short leaves the last good one;
# a file that can't be read is a new hero, not a crash. And a map change lets go of whoever the hero was walking to.
#   godot --headless --path . --fixed-fps 60 -s tools/tests/saves.gd
extends SceneTree
const SaveFile := preload("res://savefile.gd")
var g
var t := 0.0
var fails := 0


func _initialize() -> void:
	g = load("res://main.tscn").instantiate()
	root.add_child(g)


func check(ok: bool, what: String) -> void:
	print(("ok   " if ok else "FAIL ") + what)
	fails += 0 if ok else 1


func put(path: String, text: String) -> void:
	var f := FileAccess.open(path, FileAccess.WRITE)
	f.store_string(text)
	f.close()


func _process(delta: float) -> bool:
	t += delta
	if t < 0.3:
		return false
	# each file, out and in again through its owner
	g.inv.hero_class = "sellsword"
	g.inv.gold = 321
	g.inv.save()
	g.talents.ranks = {"keen_edge": 1}
	g.talents.save()
	g.skills.teach(["shoulder_rush"])
	g.skills.save()
	g.quests.recs["hale"]["started"] = true
	g.quests.save()
	for path: String in SaveFile.FILES:
		check(not SaveFile.read(path).is_empty(), "%s is there and reads" % path)
		check(not FileAccess.file_exists(path + ".part"), "nothing is left beside it")
	g.inv.gold = 0
	g.inv.load_save()
	g.talents.ranks = {}
	g.talents.load_save(10)
	g.skills.learned.clear()
	g.skills.load_save()
	g.quests.reset()
	g.quests.load_save()
	check(g.inv.gold == 321, "the gold comes back")
	check(g.talents.rank("keen_edge") == 1, "the talents come back")
	check("shoulder_rush" in g.skills.learned, "the lessons come back")
	check(g.quests.started("hale"), "the quests come back")
	# the phone kills the game half way through writing the next one
	put("user://save.json.part", "{\"gold\": 9, \"lev")
	g.inv.load_save()
	check(g.inv.gold == 321, "a save cut short: the last good one still loads")
	g.inv.gold = 322
	g.inv.save()
	check(int(SaveFile.read("user://save.json")["gold"]) == 322, "and the next save goes through")
	check(not SaveFile.write("user://nowhere/save.json", {"gold": 1}), "a save that can't be written says so")
	# unreadable files
	for bad: String in ["", "{\"gold\": 9, \"lev", "[1, 2]"]:
		put("user://spoiled.json", bad)
		check(SaveFile.read("user://spoiled.json") == {}, "unreadable (%s): nothing, no crash" % bad)
	check(SaveFile.read("user://none.json") == {}, "no file: nothing")
	# sent to someone, then away through a door, a salt or the dev menu
	for does: String in ["quest", "shop", "train", "ferry"]:
		var who: Array = g.npcs.filter(func(n): return g.folk.is_for(n, does))
		check(not who.is_empty(), "someone in Saltmere for \"%s\"" % does)
	g.quest_with = g.npcs.filter(func(n): return g.folk.is_for(n, "quest"))[0]
	g.ferry_with = g.npcs.filter(func(n): return g.folk.is_for(n, "ferry"))[0]
	g.load_map("warrens", "S")
	check(g.quest_with == null and g.ferry_with == null, "on another map he is sent to nobody")
	print("PASS saves" if fails == 0 else "FAIL saves: %d" % fails)
	quit(0 if fails == 0 else 1)
	return true
