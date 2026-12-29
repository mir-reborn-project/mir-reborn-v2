# How hard the dungeons are, by the hero's gear (owner, 2026-12-27: "playable but hard with a blue weapon"; T203, whose table this makes; GEAR.md
# "How hard the bosses are"). The bot is tools/fight_bot.gd: what "well" and "still" mean stands there.
#   CASE=<place>,<level>,<class>,<party|alone>,<gears by +>,<well|still>[,<fights>]   place: ember, vael, a floor's map id (its packs, spread over the floor), or that with a ">" (the crowd at its stair down)
#        (for <class>, the name of a build of data/builds.gd weighs that build)
#   CASE=vael,13,sellsword,party,white+blue+orange,well,20 XDG_DATA_HOME=<a folder of its own> godot --headless --path . --fixed-fps 60 -s "$PWD/tools/boss_try.gd"
# Several cases with ";" between them run one after another: starting the game costs more than a case.
# One line a gear: fights won, how long, how often the hero fell, how many of the three, potions drunk, what was left of the boss when lost.
# TUNE=hp:4,dmg:2,slam:3,embers:3 tries numbers before they are written into the data: times what is there.
# WEAPONS=dens_fang,hollow_bell (T198): those weapons in turn in place of the gears, with the best armour and ring.
# Tens of seconds a case. Several side by side, never more than the computer has cores, each with its own XDG_DATA_HOME (they save): tools/boss_table.py runs the whole table so.
extends SceneTree
const Bot := preload("res://tools/fight_bot.gd")
const PLACES := {"ember": "warrens_den", "vael": "hollow_chamber"}
var g
var bot
var warm := 0.0
var cases: PackedStringArray
var queue: Array = []       # [gear, which fight or pack]
var cur: Array = []
var case: PackedStringArray
var out := {}
var packs: Array = []
var weapons := {}


func _initialize() -> void:
	cases = OS.get_environment("CASE").split(";", false)
	g = load("res://main.tscn").instantiate()
	root.add_child(g)


func _begin_all() -> void:
	Engine.time_scale = float(OS.get_environment("SPEED")) if OS.get_environment("SPEED") != "" else 3.0      # (2 and 3 gave the same table)
	bot = Bot.new(g)
	for one: String in OS.get_environment("TUNE").split(",", false):
		bot.tune[one.get_slice(":", 0)] = float(one.get_slice(":", 1))
	bot.belt = int(bot.tune.get("belt", bot.belt))
	_next_case()


func _next_case() -> void:
	case = cases[0].split(",")
	cases.remove_at(0)
	out.clear()
	var gears: Array = case[4].split("+")
	if OS.get_environment("WEAPONS") != "":
		gears = Array(OS.get_environment("WEAPONS").split(","))
		for w: String in gears:
			weapons[w] = true
	var fights := int(case[6]) if case.size() > 6 else 20
	for gear: String in gears:
		for k in fights:
			queue.append([gear, k])


func _begin() -> void:
	var stair := case[0].ends_with(">")
	var place: String = PLACES.get(case[0], case[0].trim_suffix(">"))
	var gear: String = cur[0]
	var build: String = Bot.BUILDS["boss" if PLACES.has(case[0]) else "pack"].get(case[2], case[2])
	bot.make(build, int(case[1]), "orange" if weapons.has(gear) else gear, case[3] == "party", g.party.dungeon_of(place))
	if weapons.has(gear):
		g.inv.equipped["weapon"] = gear
	seed(hash([case[0], case[2], cur[1]]))      # the same throws for each gear, so that the gear is what differs
	if PLACES.has(case[0]):
		bot.at_boss(place, case[5] == "well")
		return
	if stair or int(cur[1]) == 0:      # a gear's packs are all different ones, so the floor is loaded once
		bot.enter(place)
		packs = bot.packs()
	var fights := int(case[6]) if case.size() > 6 else 20
	bot.at_pack(packs[-1] if stair else packs[int(cur[1]) * (packs.size() - 2) / maxi(1, fights - 1)], case[5] == "well")


func _process(delta: float) -> bool:
	if bot == null:
		warm += delta
		if warm > 0.3:
			_begin_all()
		return false
	if cur.is_empty():
		if queue.is_empty():
			_say()
			if cases.is_empty():
				quit(0)
			else:
				_next_case()
			return false
		cur = queue.pop_front()
		_begin()
		return false
	if bot.tick(delta):
		if not out.has(cur[0]):
			out[cur[0]] = []
		out[cur[0]].append(bot.result)
		if OS.get_environment("EACH") != "":
			print("  %s %s" % [cur, bot.result])
		cur = []
	return false


func _say() -> void:
	for gear: String in out:
		var r: Array = out[gear]
		var n := float(r.size())
		var mean := func(key: String, of: Array) -> float:
			var s := 0.0
			for x: Dictionary in of:
				s += float(x[key])
			return s / maxf(1.0, of.size())
		var won := r.filter(func(x: Dictionary) -> bool: return x["won"])
		var lost := r.filter(func(x: Dictionary) -> bool: return not x["won"])
		print("RES %-9s L%-2s %-10s %-5s %-6s %-5s won %2d of %2d  %5.1f s (lost %5.1f)  hero fell %3.0f%%  lowest %3.0f%%  of the three %.1f  potions %4.1f  boss left %3.0f%%  stuck %d" % [case[0], case[1], case[2], case[3], gear, case[5],
			won.size(), r.size(), mean.call("secs", won), mean.call("secs", lost), 100.0 * mean.call("hero_fell", r), 100.0 * mean.call("least", r), mean.call("fell", r), mean.call("potions", r), 100.0 * mean.call("left", lost),
			r.filter(func(x: Dictionary) -> bool: return x["stuck"]).size()])
