extends RefCounted
# The party (T201, plan/cards/group_party.md): three of the Tarred Gull's regulars who wait for the hero inside a dungeon, follow
# him down to its boss and fight beside him with the Strike. Made in main.gd as `party`; the rows are data/party.gd, Marta's window
# party_ui.gd. The word given is in the save (`inv.party`: {"to": the dungeon, "done": its boss is dead}).
# Each is an NPC of the kind "mate" in the crew's list (crew.gd): npcs.gd update_thrall walks them and crew_blow strikes for them,
# as for the Captain's sailors; monsters.gd hits them through crew.aim_for and crew.bite. What is only theirs is here: who comes,
# what they wear, whom they strike, how hard, how they fall. They are in a dungeon only, never in the town or the province.

const Data := preload("res://data/party.gd")
const Classes := preload("res://data/classes.gd")
const Items := preload("res://data/items.gd")
const Fight := preload("res://party_fight.gd")
# Kept loaded, every facing, as the hero's own are (load_turns). Attack, Hit and Death are two thirds of the 40 MB the three would
# hold with all five: those load as a foe's do, a facing at a time, and go BRIEF s after they were last shown (a foe's after 30): in a
# long fight three men strike every way in turn.
const CLIPS := ["Run", "Idle"]
const BRIEF := 5.0
const LOAD_US := 2500       # microseconds of sheets a frame, once the floor stands (T200: no freeze)
const WARM := 4             # tiles from his foe at which one's blow that way is loaded, so that his first swing waits for no file
const FIGHT_RANGE := 7      # tiles from the hero: a foe awake further off is left be, they stay with him
const BREAK_OFF := 7        # tiles from the hero at which one leaves his foe and runs to him, until he is beside him again
const KEEP := 2             # tiles from the hero they keep within
const PATH_MAX := 60        # steps; no way round shorter than this, and they are lost
const ROUND := 6            # steps more than the straight way that one goes to pass whoever stands in it
const ASIDE := 2            # steps more that a step aside and back costs: he passes one of his own so without waiting
const WAIT := 0.08          # s one waits for another of them who stands right before him, and looks again
const WAITS := 12           # so often in a row; then he goes the long way round after all (they may be in each other's way)
const LOST := 11            # tiles from the hero past which one who has no way to him steps out beside him: 12 (owner, 2027-01-02; it was 15)
const REST := 0.15          # s between the end of one swing and the next: a blow every 0.8 s, the hero's take 0.63
const HURRY := 1.4          # times the hero's pace when they have fallen behind
const RUNS := 1.7           # and when they were left at the edge of the screen
const SEEN := 10            # tiles from the hero: further off one is at the edge of the screen or past it
const UNSEEN := 2.4         # and there he makes up the way faster still
const NUMBERS := Color(0.62, 0.6, 0.54)    # their damage: fainter than his

var game
var fight                   # what they do in a fight (T202, party_fight.gd)
var here: Array = []        # who came: {"id", "name", "class", "hp", "hp_max", "npc": the NPC or null, "to": the dungeon, "back": "" or where on the run back (run_back.gd)}
var fallen: Array = []      # their bodies: {"spr", "set", "weapon", "face", "t"}
var due: Array = []         # sheets still to load: [set, clip, facing]
var sheets := {}            # and those loaded, held so that the next floor loads none again
var from := ""              # the map he is leaving
var level := 0              # the hero's, that theirs are counted from (level_of)
var sweep_t := 1.0          # s until _let_go looks again
var hello_t := 0.0          # s until one of them greets him


func _init(g) -> void:
	game = g
	fight = Fight.new(g)


# "warrens" on any of its floors, "hollow" on any of the Deep's, else "".
static func dungeon_of(map: String) -> String:
	var d := map.get_slice("_", 0)
	return d if Data.DUNGEONS.has(d) else ""


# The three who come with a hero of this class.
func who() -> Array:
	return Data.COME.get(game.inv.hero_class, Data.COME["sellsword"])


# Whom he finds at the Gull: their levels are thrown once, and hold until they have been out with him and gone home. Shutting her window,
# the game, or sending them elsewhere throws nothing anew.
func meet() -> void:
	var known: Dictionary = game.inv.party.get("levels", {})
	if sent_to() == "" and not who().all(func(id: String) -> bool: return known.has(id)):
		throw_levels(randf() < Data.CARRY_ODDS)


func throw_levels(carry: bool) -> void:
	game.inv.party["levels"] = Data.levels(who(), carry)
	game.inv.save()


func level_of(id: String) -> int:
	return maxi(1, game.inv.level + int(game.inv.party.get("levels", {}).get(id, 0)))


# Who of the three stands far above him ("" for nobody).
func carries() -> String:
	var known: Dictionary = game.inv.party.get("levels", {})
	for id: String in who():
		if known.get(id, 0) == Data.CARRY:
			return id
	return ""


# Marta's word (party_ui.gd): they go to dungeon `to`, and leave the other.
func ask(to: String) -> void:
	if to != sent_to():
		game.run_back.away.clear()      # T204: whoever was on the road goes there instead
	meet()
	game.inv.party = {"to": to, "done": false, "levels": game.inv.party.get("levels", {})}
	game.inv.save()


func sent_to() -> String:
	return game.inv.party["to"]


# Its boss is dead (monsters.gd kill_monster): once he has gone home they have too.
func boss_down() -> void:
	if sent_to() != "" and dungeon_of(game.map_id) == sent_to():
		game.inv.party["done"] = true
		game.inv.save()
		fight.won()


# ---------------------------------------------------------------- coming and going (main.load_map)

# Before the map goes: how each of them is.
func leave() -> void:
	from = game.map_id
	game.run_back.note_floor()      # T204
	fight.clear()
	for m: Dictionary in here:
		if m["npc"] != null:
			m["hp"] = m["npc"]["hp"]
			m["hp_max"] = m["npc"]["hp_max"]
			m["npc"] = null
	for f: Dictionary in fallen:
		if is_instance_valid(f["spr"]):
			(f["spr"] as Node).queue_free()
	fallen.clear()


# On the new map. From outside they are all by the stair he comes down, whole; from another floor those who stood step out beside him.
func arrive() -> void:
	var to := sent_to()
	var d := dungeon_of(game.map_id)
	if d == "" or d != to:
		game.run_back.part()
		here.clear()
		due.clear()
		sheets.clear()
		if to != "" and game.inv.party["done"] and dungeon_of(from) == to:
			game.inv.party = {"to": "", "done": false, "levels": {}}
			game.run_back.away.clear()
			game.inv.save()
			game.show_banner(Data.HOME)
		if d == game.map_id and dungeon_of(from) != d and not game.inv.told.has(d):      # T203: the first floor, from outside, with nobody
			game.inv.told.append(d)
			game.inv.save()
			game.chat_ui.say(Data.ALONE[0], Data.ALONE[1], game.NPC_TYPES["mate"]["col"], null)
		return
	var fresh: bool = dungeon_of(from) != d or here.is_empty()
	if fresh:
		here.clear()
		for id: String in who():
			var row: Dictionary = Data.MATES[id]
			here.append({"id": id, "name": row["name"], "class": row["class"], "hp": 0, "hp_max": 0, "npc": null, "to": d, "back": "", "t": 0.0, "said": 0})
			fight.teach(here[here.size() - 1])
			game.run_back.rejoin(here[here.size() - 1])
		game.run_back.away.clear()
		hello_t = 0.7
	dress(fresh)
	var spots := near(game.player, 2 if fresh else 1, here.size())
	for m: Dictionary in here:
		if m["back"] == "" and not spots.is_empty():
			_stand(m, spots.pop_front(), fresh)
	game.run_back.arrived()


# What each wears and can take at their level; `whole`: with all their health, else the same share of it as before.
func dress(whole: bool) -> void:
	level = game.inv.level
	due.clear()
	for m: Dictionary in here:
		var row: Dictionary = Data.MATES[m["id"]]
		var kit := Data.kit(level_of(m["id"]))
		var arm: String = kit["weapon"]
		if game.inv.worn("armour") == kit["armour"] and game.inv.worn("weapon") == arm:
			arm = kit["spare"]
		m["armour"] = kit["armour"]
		m["weapon"] = arm
		m["set"] = "hero_%s_%s_%s" % [row["class"], row["gender"], Items.ITEMS[kit["armour"]]["look"]]
		m["weapon_set"] = "hero_w_%s_%s" % [row["gender"], Items.ITEMS[arm]["look"]]
		var most := hp_of(m)
		m["hp"] = most if whole else mini(most, maxi(1, roundi(float(m["hp"]) * most / maxf(1.0, float(m["hp_max"])))))
		m["hp_max"] = most
	_want(here.filter(func(m: Dictionary) -> bool: return m["back"] == ""))


# Their sheets, to be loaded a few a frame.
func _want(who_comes: Array) -> void:
	for clip: String in CLIPS:
		for k in 8:
			for m: Dictionary in who_comes:
				due.append([m["set"], clip, "%03d" % (k * 45)])
				due.append([m["weapon_set"], clip, "%03d" % (k * 45)])


# T204: back from the chapel, whole.
func back_again(m: Dictionary, at: Vector2i) -> void:
	m["hp_max"] = hp_of(m)
	m["hp"] = m["hp_max"]
	_want([m])
	_stand(m, at, false)


func hp_of(m: Dictionary) -> int:
	var c := Classes.find(m["class"])
	return int(c["hp"]) + int(c["hp_per_level"]) * (level_of(m["id"]) - 1) + int(Items.ITEMS[m["armour"]].get("hp", 0))


func _stand(m: Dictionary, at: Vector2i, waits: bool) -> void:
	var rng := RandomNumberGenerator.new()
	rng.randomize()
	game.spawn_npc("mate", at, rng)
	var n: Dictionary = game.npcs[game.npcs.size() - 1]
	n["mate"] = m["id"]
	n["name"] = m["name"]
	n["set"] = m["set"]
	n["weapon"] = m["weapon_set"]
	n["hp"] = m["hp"]
	n["hp_max"] = m["hp_max"]
	n["since"] = 99.0
	n["mend"] = 0.0
	n["shot_t"] = 0.3
	n["wait_t"] = rng.randf_range(0.5, 1.1) if waits else 0.0
	var d: Vector2i = game.player - at
	if d != Vector2i.ZERO:
		n["face"] = game.dir_name(Vector2i(signi(d.x), signi(d.y)))
	m["npc"] = n
	game.crew.refresh()


# `count` free tiles he could walk to from `c`, the nearest first, `least` or more steps off (nearer ones if there are not enough), so
# nobody stands behind a wall or on a stair.
func near(c: Vector2i, least: int, count: int) -> Array[Vector2i]:
	var out: Array[Vector2i] = []
	var close: Array[Vector2i] = []
	var steps := {c: 0}
	var open: Array[Vector2i] = [c]
	while not open.is_empty() and out.size() < count and steps.size() < 400:
		var t: Vector2i = open.pop_front()
		for d: Vector2i in [Vector2i(1, 0), Vector2i(0, 1), Vector2i(-1, 0), Vector2i(0, -1)]:
			var q := t + d
			if steps.has(q) or game.is_solid(q):
				continue
			steps[q] = int(steps[t]) + 1
			open.append(q)
			if game.crew.may_stand(q):
				(out if int(steps[q]) >= least else close).append(q)
	while out.size() < count and not close.is_empty():
		out.append(close.pop_back())
	return out.slice(0, count)


# ---------------------------------------------------------------- every frame (npcs.gd update_npcs)

func tick(delta: float) -> void:
	game.run_back.tick(delta)
	for i in range(fallen.size() - 1, -1, -1):
		var f: Dictionary = fallen[i]
		f["t"] += delta
		if f["t"] >= game.run_back.BODY:      # T204: gone, to the chapel
			(f["spr"] as Node).queue_free()
			fallen.remove_at(i)
			continue
		(f["spr"] as Sprite2D).modulate.a = clampf((game.run_back.BODY - f["t"]) / 0.8, 0.0, 1.0)
		game.show_frame(f["spr"], f["set"], "Death", f["face"], f["t"], game.DEATH_FPS, false)
		game.show_over(f["spr"], f["weapon"], "Death", f["face"], f["t"], game.DEATH_FPS, false)
	if here.is_empty():
		return
	_load_some()
	fight.tick(delta)
	sweep_t -= delta
	if sweep_t <= 0.0:
		sweep_t = 1.0
		_let_go()
	if level != game.inv.level:     # he has grown, and they with him
		level = game.inv.level
		for m: Dictionary in here:
			m["hp_max"] = hp_of(m)
			if m["npc"] != null:
				m["npc"]["hp_max"] = m["hp_max"]
				m["npc"]["hp"] = m["hp_max"]
	for m: Dictionary in here:
		var n = m["npc"]
		if n == null:
			continue
		n["since"] += delta
		n["wait_t"] -= delta
		n["think_t"] = float(n.get("think_t", 0.0)) - delta
		if n["since"] > game.REGEN_DELAY and int(n["hp"]) < int(n["hp_max"]) and fight.on_him(n) == 0:    # as his own comes back; not while a foe is after them (the Ashcaller, alone, wore Vael out so)
			n["mend"] += game.REGEN_RATE * delta
			var whole := int(n["mend"])
			n["mend"] -= whole
			n["hp"] = mini(n["hp_max"], int(n["hp"]) + whole)
	if hello_t > 0.0:
		hello_t -= delta
		var first: Array = game.run_back.standing()
		if hello_t <= 0.0 and not first.is_empty():
			var top: Array = first.filter(func(m: Dictionary) -> bool: return m["id"] == carries())
			var lines: Array = Data.HELLO if top.is_empty() else Data.CARRY_HELLO
			_say((first if top.is_empty() else top)[0], lines[randi() % lines.size()])


# A few sheets a frame, once the land there stands: a set and its weapon are 80 of them.
func _load_some() -> void:
	if due.is_empty() or not game.world.jobs.is_empty():
		return
	var began := Time.get_ticks_usec()
	while not due.is_empty() and Time.get_ticks_usec() - began < LOAD_US:
		var s: Array = due.pop_front()
		var tex: Texture2D = game.get_tex(s[0], s[1], s[2])
		if s[1] in CLIPS:
			sheets["%s_%s_%s" % s] = tex


# Their blows, flinches and falls that nothing has shown for BRIEF s; not what the hero wears too.
func _let_go() -> void:
	for m: Dictionary in here:
		for set_id: String in [m["set"], m["weapon_set"]]:
			if set_id == game.hero_body_set or set_id == game.hero_weapon_set:
				continue
			for clip: String in ["Attack", "Cast", "Hit", "Death"]:
				for k in 8:
					var key := "%s_%s_%03d" % [set_id, clip, k * 45]
					if game.tex_cache.has(key) and game.sheet_clock - float(game.sheet_used.get(key, 0.0)) > BRIEF:
						game.tex_cache.erase(key)
						game.sheet_used.erase(key)


# He nears a foe: his blow from there, or his spell, before he strikes it.
func _warm(n: Dictionary, foe: Dictionary) -> void:
	var d: Vector2i = foe["pos"] - n["pos"]
	var far: bool = fight.far_off(n)
	if d == Vector2i.ZERO or game.cheb(d) > (WARM if not far else SEEN):
		return
	for set_id: String in [n["set"], n["weapon"]]:
		var s := [set_id, "Cast" if far else "Attack", game.dir_name(Vector2i(signi(d.x), signi(d.y)))]
		if not game.tex_cache.has("%s_%s_%s" % s) and not due.has(s):
			due.push_front(s)


func _say(m: Dictionary, line: String, over_him := true) -> void:      # not over him: in the chat alone
	if game.chat_ui != null and m["npc"] != null:
		fight.quiet_t = fight.Chatter.PARTY_QUIET
		game.chat_ui.say(m["name"], line, game.NPC_TYPES["mate"]["col"], m["npc"]["spr"] if over_him else null)


# ---------------------------------------------------------------- the fight

func of(n: Dictionary) -> Variant:
	for m: Dictionary in here:
		if m["id"] == n.get("mate", ""):
			return m
	return null


static func fair(m: Dictionary) -> bool:
	return m["alive"] and not m["dummy"] and not m.get("homing", false) and m["spr"] != null


# Whom one of them goes for: the hero's foe (once it is awake, or he stands beside it), else the nearest awake. They wake nothing.
# One who found no way to the hero's foe takes another for a moment.
func foe_for(n: Dictionary) -> Variant:
	var foe = _pick(n)
	if foe != null:
		_warm(n, foe)
	return foe


func _pick(n: Dictionary) -> Variant:
	if game.hero_dead:      # T204: they fight on
		n["runs"] = false
		return _awake(n, 1 << 30)
	var off: int = game.cheb(n["pos"] - game.player)
	n["runs"] = off > BREAK_OFF or (n.get("runs", false) and off > KEEP + 1)
	if n["runs"]:      # shut in by them on his way: through them
		return _awake(n, 1) if float(n.get("think_t", 0.0)) > 0.0 else null
	var his = game.attack_target
	if fight.far_off(n):      # T202: whoever has come up to him first; and one in his reach before he walks to the hero's
		var on_him = _awake(n, 1)
		if on_him == null and his != null and game.cheb(his["pos"] - n["pos"]) > int(Data.OFF[of(n)["class"]][1]):
			on_him = _awake(n, int(Data.OFF[of(n)["class"]][1]))
		if on_him != null:
			return on_him
	if his != null and float(n.get("think_t", 0.0)) <= 0.0 and fair(his) and (his["engaged"] or game.cheb(his["pos"] - game.player) <= 1):
		return his
	return _awake(n, 1 << 30)


# The nearest foe awake, `most` tiles off or less.
func _awake(n: Dictionary, most: int) -> Variant:
	var best = null
	var bd := most + 1
	for m: Dictionary in game.monsters:
		if m["engaged"] and fair(m) and (most == 1 or game.hero_dead or game.cheb(m["pos"] - game.player) <= FIGHT_RANGE):
			var d: int = game.cheb(m["pos"] - n["pos"])
			if d < bd:
				bd = d
				best = m
	return best


# The hero has run on without him.
func left(n: Dictionary) -> bool:
	return not game.hero_dead and game.cheb(n["pos"] - game.player) > BREAK_OFF


# Tiles a second: the hero's pace, a little more when they have fallen behind.
func pace(n: Dictionary) -> float:
	var off: int = game.cheb(n["pos"] - game.player)
	return (UNSEEN if off > SEEN else RUNS if n.get("runs", false) else HURRY if off > KEEP + 1 or n.get("flees", false) else 1.0) / game.STEP_TIME


# The next few steps toward `to` (the hero's tile or a foe's), stopping `keep` tiles short: only a few, for the fight moves. (To the
# tile itself, not to a free one beside it: the nearest of those may lie behind a wall.) If somebody stands in a narrow place on the
# way he goes up to them, for they will move, and does not set out on a long way round, away from the hero. Right behind one of his own he
# waits a moment: for one who only walks before more than a step aside, for one who fights before a long one. Far behind with no way at all, he
# steps out beside the hero.
func way(n: Dictionary, to: Vector2i, keep: int) -> Array:
	var p: Array[Vector2i] = game.crew.path_round(n["pos"], to)
	var whole: bool = p.size() >= 2 and p[p.size() - 1] == to and p.size() <= PATH_MAX
	var bare: Array[Vector2i] = game.astar.get_id_path(n["pos"], to)     # as if nobody stood there
	var before = game.crew.at_tile(bare[1]) if bare.size() > 1 else null      # one of his own, right before him
	var waited := int(n.get("waits", 0))
	n["waits"] = 0
	if whole and before != null and waited < WAITS and p.size() > bare.size() + (ASIDE if not before["busy"] else ROUND):
		n["waits"] = waited + 1
		n["wait_t"] = WAIT
		return []
	if whole and p.size() <= bare.size() + ROUND:
		return p.slice(1, clampi(p.size() - keep, 2, 5))
	if not whole:
		n["think_t"] = 0.5
		if to == game.player and game.cheb(to - n["pos"]) > LOST:
			var at := near(to, 1, 1)
			if not at.is_empty():
				n["pos"] = at[0]
				n["draw"] = Vector2(at[0])
				return []
	var out: Array = []
	if bare.size() <= PATH_MAX:
		for t: Vector2i in bare.slice(1, clampi(bare.size() - keep, 1, 5)):
			if not game.crew.may_stand(t):
				break
			out.append(t)
	return p.slice(1, clampi(p.size() - keep, 2, 5)) if whole and out.is_empty() else out


# The Strike of their class at their level, with what he carries. No talents, stones or crits: those are the hero's.
func blow(n: Dictionary) -> int:
	var m = of(n)
	if m == null:
		return 1
	var arm: Array = Items.ITEMS[m["weapon"]]["dmg"]
	var more: int = (level_of(m["id"]) - 1) * game.Inventory.DMG_PER_LEVEL
	var dmg := randi_range(game.HERO_DMG_MIN + int(arm[0]) + more, game.HERO_DMG_MAX + int(arm[1]) + more)
	return maxi(1, roundi(dmg * float(Classes.find(m["class"])["dmg_mult"])))


# At no health (crew.hurt) one dies where they stand and stays down. The body blocks nobody.
func fall(n: Dictionary) -> void:
	var m = of(n)
	if m != null:
		fight.speak(m, Data.FALLS[randi() % Data.FALLS.size()])
		m["hp"] = 0
		m["npc"] = null
		game.run_back.died(m)
	var spr: Sprite2D = n["spr"]
	spr.rotation = 0.0
	fallen.append({"spr": spr, "set": n["set"], "weapon": n.get("weapon", ""), "face": n["face"], "t": 0.0})
	game.npcs.erase(n)
	game.crew.refresh()


# ---------------------------------------------------------------- the HUD's bars (hud.gd)

# One row each: [name, share of health, whether they stand, what is said in place of the bar (T204)]. Empty outside their dungeon.
func bars() -> Array:
	var out: Array = []
	for m: Dictionary in here:
		var n = m["npc"]
		var hp: int = n["hp"] if n != null else m["hp"]
		out.append([m["name"], clampf(float(hp) / maxf(1.0, float(m["hp_max"])), 0.0, 1.0) if m["back"] == "" else 0.0, m["back"] == "", game.run_back.note(m)])
	return out
