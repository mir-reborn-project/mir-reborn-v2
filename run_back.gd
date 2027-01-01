extends RefCounted
# Death, and the run back (T204, plan/cards/group_party.md "Death"). Made in main.gd as `run_back`; words and numbers: data/party.gd (`RUN`,
# `ROAD`, `RITE`) and data/chatter.gd (`PRIEST`).
# Whoever dies wakes in the salt chapel on the beach at Saltmere (the marker "chapel", data/maps.gd). The hero runs the real road. One of
# the party is not drawn on the way: their time is what he would need from the chapel to the dungeon's mouth, then down each floor to him
# if the way there is still clear, else they wait by the first stair until he fetches them.
# `m["back"]` on each of party.here says where one is, `m["t"]` for how long:
#   ""        beside the hero
#   "lies"    dead where they fell, BODY s
#   "road"    from the chapel to the mouth
#   "floors"  down the floors to him
#   "waits"   by the first stair: it had filled again

const Data := preload("res://data/party.gd")
const Chatter := preload("res://data/chatter.gd")
const BODY := 4.0           # s one lies there before they wake in the chapel
const BESIDE := 4           # tiles from the way within which a living foe shuts it
const MEET := 7             # tiles from the hero at which one who waits by the first stair falls in
const GATHER := 14          # tiles round him from which they bring him what the fight dropped, once they have won it without him
const LOOK := 0.5           # s between looks at the way (the path to him, the floors between)

var game
var ways := {}              # floor id -> {"secs": from stair to stair at the hero's pace, "foes": the tiles by it where one spawns}
var away: Array = []        # those on the road while the hero is out of their dungeon (party.here is empty then)
var wiped := ""             # the dungeon all four just died in, until he wakes
var won := false            # those who stood have won the fight he died in
var look_t := 0.0
var shut_now := false       # the floors between had filled at the last look
var leg: Array[Vector2i] = []     # this floor's way from its stair to him, at the last look
var leg_secs := 0.0


func _init(g) -> void:
	game = g


# ---------------------------------------------------------------- who is dead

# One of the party has died (party.fall).
func died(m: Dictionary) -> void:
	m["back"] = "lies"
	m["t"] = 0.0
	m["said"] = 0
	look_t = 0.0
	_judge()


# The hero has (main.damage_hero).
func hero_down() -> void:
	won = false
	_judge()


# A wipe: he is dead and so are the three; one who waits at the entrance, or is on the way down to him again, still stands.
func _judge() -> void:
	var here: Array = game.party.here
	if game.hero_dead and wiped == "" and not here.is_empty() and here.all(func(m: Dictionary) -> bool: return m["back"] in ["lies", "road"]):
		wiped = game.party.sent_to()
		game.smoulders.clear()      # the floors they left burning go out with them, or they burn a boss that is whole again
		game.show_banner("All four have fallen", true)


# Those of the party who stand on his floor and are with him.
func standing() -> Array:
	return game.party.here.filter(func(m: Dictionary) -> bool: return m["npc"] != null and m["back"] == "")


# He is dead and they still fight: he watches (main._process), and nothing wakes him but the button (hud.gd).
func fights_on() -> bool:
	return game.hero_dead and not standing().is_empty() and game.monsters.any(func(m: Dictionary) -> bool: return m["engaged"] and m["alive"] and not m["dummy"])


# He has woken in the chapel (main.respawn_hero): the priest's word, and what a wipe costs. Never a debt, and nothing that makes him weaker.
func woken() -> void:
	var d := wiped
	wiped = ""
	won = false
	if d == "":
		_priest(Chatter.PRIEST["alone"][randi() % Chatter.PRIEST["alone"].size()])
		return
	game.mobs.forget(Data.FLOORS[d])
	var price: int = Data.RITE * game.inv.level
	var paid := mini(price, game.inv.gold)
	game.inv.add_gold(-paid)
	_priest(Chatter.PRIEST["paid"] % paid if paid == price else Chatter.PRIEST["short"] % [price, paid] if paid > 0 else Chatter.PRIEST["poor"])
	game.show_banner("%s %s full again%s" % [Data.DUNGEONS[d]["name"], "are" if d == "warrens" else "is", ". The rite: %d gold" % paid if paid > 0 else ""])


func _priest(line: String) -> void:
	if game.chat_ui != null:
		game.chat_ui.say(Chatter.PRIEST["name"], line, Chatter.PRIEST["col"], null)


# ---------------------------------------------------------------- every frame (party.gd tick)

func tick(delta: float) -> void:
	if away.is_empty() and game.party.here.is_empty():
		return
	var runs := false
	for m: Dictionary in game.party.here:
		runs = runs or m["back"] in ["lies", "road", "floors"]
	if runs:
		look_t -= delta
		if look_t <= 0.0:
			look_t = LOOK
			_look()
	for m: Dictionary in game.party.here + away:
		if m["back"] != "":
			_go(m, delta)
	away = away.filter(func(m: Dictionary) -> bool: return m["back"] != "")
	if game.hero_dead and not won and not standing().is_empty() and not fights_on():
		won = true
		_tell(standing()[0], Data.WON[randi() % Data.WON.size()])
		_gather()


func _look() -> void:
	shut_now = shut()
	leg = game.astar.get_id_path(top(), game.player)
	leg_secs = _length(leg) * game.STEP_TIME


func _go(m: Dictionary, delta: float) -> void:
	m["t"] += delta
	match m["back"]:
		"lies":
			if m["t"] >= BODY:
				m["t"] -= BODY
				m["back"] = "road"
				_tell(m, Data.RUN[m["id"]]["wake"])
		"road":
			var all := road(m["to"])
			var lines: Array = Data.RUN[m["id"]][m["to"]]
			while int(m["said"]) < lines.size() and m["t"] >= float(lines[m["said"]][0]) * all:
				_tell(m, lines[m["said"]][1])
				m["said"] += 1
			if m["t"] >= all:
				m["t"] -= all
				_at_mouth(m)
		"floors":
			_come_down(m)
		"waits":
			var n = m["npc"]
			if n != null and not game.hero_dead and game.cheb(n["pos"] - game.player) <= MEET:
				n.erase("stays")
				m["back"] = ""
				game.party._say(m, Data.MET[randi() % Data.MET.size()])


# At the dungeon's mouth: down to him, or no further than the first stair.
func _at_mouth(m: Dictionary) -> void:
	var says: Dictionary = Data.RUN[m["id"]]
	if m.get("out", false):             # he is not in there: they are by the first stair on his next way in
		m["back"] = ""
		_tell(m, says["mouth"])
		return
	_look()
	if shut_now:
		m["back"] = "waits"
		_tell(m, says["full"])
	else:
		m["back"] = "floors"
		_tell(m, says["mouth"] if between().is_empty() else says["clear"])


# On the way from floor to floor at his pace; on his own floor they are seen once they come within sight of him.
func _come_down(m: Dictionary) -> void:
	var here: float = float(m["t"]) - down_secs()
	if here < 0.0:
		return
	var at: Vector2i = game.player
	if not leg.is_empty():
		var gone := int(here / maxf(0.01, leg_secs) * leg.size())
		if leg.size() - gone > game.party.SEEN + 2:
			return
		at = leg[clampi(gone, 0, leg.size() - 1)]
	var spots: Array = game.party.near(at, 1, 1)
	if spots.is_empty():
		spots = game.party.near(game.player, 1, 1)
	if not spots.is_empty():
		m["back"] = ""
		game.party.back_again(m, spots[0])


func _gather() -> void:
	var at := {}
	for gi: Dictionary in game.ground_items:
		if game.cheb(gi["tile"] - game.player) <= GATHER:
			at[gi["tile"]] = true
	for t: Vector2i in at:
		game.pick_up_at(t, true)


func _tell(m: Dictionary, line: String) -> void:
	if game.chat_ui != null:
		var n = m["npc"]
		game.chat_ui.say(m["name"], line, game.NPC_TYPES["mate"]["col"], n["spr"] if n != null else null)


# ---------------------------------------------------------------- the way

# Seconds from the chapel to a dungeon's mouth.
func road(d: String) -> float:
	return float(Data.ROAD[d]) * game.STEP_TIME


# The floors above the hero's.
func between() -> Array:
	var all: Array = Data.FLOORS.get(game.party.sent_to(), [])
	return all.slice(0, maxi(0, all.find(game.map_id)))


# Seconds from the mouth to the stair of his floor.
func down_secs() -> float:
	var s := 0.0
	for id: String in between():
		s += float(ways.get(id, {"secs": 0.0})["secs"])
	return s


# Whether a foe lives by the way on any floor above his. One he has not walked this time is as he never saw it: full.
func shut() -> bool:
	for id: String in between():
		if not ways.has(id) or (ways[id]["foes"] as Array).any(func(t: Vector2i) -> bool: return game.mobs.lives(id, t)):
			return true
	return false


# Where one comes onto this floor.
func top() -> Vector2i:
	var first: bool = game.map_id in Data.DUNGEONS
	return game.markers["S"] if first else game.markers.get("u", game.markers["S"])


# He leaves a floor: its way from stair to stair, and where on it foes stand. The floors never change, so once is enough.
func note_floor() -> void:
	var id: String = game.map_id
	if ways.has(id) or game.party.dungeon_of(id) == "":
		return
	var way: Array[Vector2i] = []
	for p: Dictionary in game.portals:
		if p.get("stair", false) and p.get("down", true):
			way = game.astar.get_id_path(top(), p["tile"])
	if way.is_empty():
		return
	var foes: Array[Vector2i] = []
	for s: Dictionary in game.world.sectors.values():
		for sp: Dictionary in s["spawns"]:
			for t: Vector2i in way:
				if game.cheb(t - sp["tile"]) <= BESIDE:
					foes.append(sp["tile"])
					break
	ways[id] = {"secs": _length(way) * game.STEP_TIME, "foes": foes}


func _length(way: Array[Vector2i]) -> float:
	var n := 0.0
	for i in range(1, way.size()):
		n += Vector2(way[i] - way[i - 1]).length()
	return n


# ---------------------------------------------------------------- coming and going (party.gd leave, arrive)

# He leaves their dungeon: those on the road run on; the rest go back to the first stair.
func part() -> void:
	for m: Dictionary in game.party.here:
		if m["back"] in ["lies", "road"]:
			m["out"] = true
			away.append(m)


# He comes in again: one still on the road is not there yet.
func rejoin(m: Dictionary) -> void:
	for a: Dictionary in away:
		if a["id"] == m["id"]:
			for k: String in ["back", "t", "said"]:
				m[k] = a[k]


# On the first floor again: those who wait stand by its stair until he comes to them.
func arrived() -> void:
	look_t = 0.0
	if not game.map_id in Data.DUNGEONS:
		return
	for m: Dictionary in game.party.here:
		if m["back"] == "waits":
			var spots: Array = game.party.near(top(), 2, 1)
			if not spots.is_empty():
				game.party.back_again(m, spots[0])
				m["npc"]["stays"] = true


# ---------------------------------------------------------------- the HUD's bars

# What stands in place of one's bar: the seconds until they are with him (to the mouth only, if it has filled), or where they wait.
func note(m: Dictionary) -> String:
	if m["back"] == "waits":
		return "at the entrance"
	if not m["back"] in ["road", "floors"]:
		return ""
	var left := -float(m["t"])
	if m["back"] == "road":
		left += road(m["to"])
	if m["back"] == "floors" or not shut_now:
		left += down_secs() + leg_secs * maxf(0.0, 1.0 - (game.party.SEEN + 2.0) / maxf(1.0, leg.size()))
	return "back in %d s" % maxi(1, ceili(left))
