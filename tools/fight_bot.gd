extends RefCounted
# The bot that weighs the dungeons (T203): a hero of one build at one level in one row of gear, alone or with the party (all three at his own
# level), sent at a boss or at a floor's packs. tools/boss_try.gd runs it many times and prints the table, tools/tests/party_fight.gd a few.
#   well    0.3 to 0.6 s after a boss marks his tile he runs off the mark, the nearest way, and waits beside it till it has come down; he drinks
#           at half his health (`belt` of them), and a tonic when an ability wants more mana than he has
#   still   he strikes and uses his abilities as well as the other, but leaves no mark and drinks nothing
# A fight is won when the boss (or every foe of the pack) is dead, though he himself may have fallen: the party fights on (T204). It is lost when nobody
# stands. Each fight begins with everyone whole and rested, on a floor that remembers nothing.

const Builds := preload("res://data/builds.gd")
const Items := preload("res://data/items.gd")
const Party := preload("res://data/party.gd")
# Each class as it is best at the thing (SKILLS.md section 8, which holds the three of a row within 15% of each other): its boss build and its pack build.
const BUILDS := {
	"boss": {"sellsword": "duellist", "ashcaller": "sniper", "saltbinder": "drowned_lord"},
	"pack": {"sellsword": "reaper", "ashcaller": "pyre", "saltbinder": "blight"},
}
const GEARS := {
	"none": ["", "", ""],
	"white": ["bronze_blade", "padded_tunic", "copper_band"],
	"plain": ["bronze_blade", "padded_tunic", "copper_band"],      # the same, and the three in white with him, whatever their level has them wear
	"blue": ["ashwood_sabre", "studded_leather", "mending_ring"],
	"orange": ["dens_fang", "emberhide_vest", "cinder_ring"],
}
const DEEP := {"orange": "barrow_blade"}      # and in the Hollow Deep: the weapon its elites drop (GEAR.md)
var belt := 10               # the potions he brings
const TONICS := 5
const REACTS := Vector2(0.3, 0.6)
const CAP := 420.0           # s; a fight past this goes nowhere

var g
var build := ""
var well := true
var plain := false
var tune := {}               # a trial of numbers: {"hp", "dmg", "slam", "embers", "foe_hp", "foe_dmg", "belt"}: times what the game's data says
var boss = null
var foes: Array = []         # the pack's, or the boss and whoever stands with it
var t := 0.0
var fought := 0.0            # s since the first of them woke
var died_at := -1.0
var react := 0.0
var seen = null              # the mark he is reacting to
var least := 1.0             # the lowest his health fell, as a share
var hits := {}               # what took his health: {"bite", "slam", ...}
var result := {}


func _init(game) -> void:
	g = game
	for c: CanvasItem in [g.fx_layer, g.overlay, g.minimap, g.map_view]:      # nobody looks: a quarter of the time a frame takes
		c.visible = false


# Makes the hero: the build as data/builds.gd has it, with the talent points his level has.
func make(id: String, level: int, gear: String, party: bool, dungeon: String) -> void:
	build = id
	var none: Array[String] = []
	g.inv.bag = none
	Builds.apply(g, id, level)
	var points := level - 1
	var ranks := {}
	for row: Array in Builds.BUILDS[id]["talents"]:
		var n := mini(int(row[1]), points)
		if n > 0:
			ranks[row[0]] = n
			points -= n
	g.talents.ranks = ranks
	g.talents._changed()
	var worn: Array = (GEARS[gear] as Array).duplicate()
	if dungeon == "hollow" and DEEP.has(gear):
		worn[0] = DEEP[gear]
	plain = gear == "plain"
	g.inv.equipped = {"weapon": Items.own(worn[0], g.inv.hero_class), "armour": worn[1], "ring": worn[2]}
	g.inv.party = {"to": dungeon if party else "", "done": false, "levels": {}}
	g.refresh_hero_look()
	g.god_mode = false


# Everyone whole, nothing remembered, on `map` at its stair.
func enter(map: String) -> void:
	g.hero_dead = false
	g.mobs.floor_memory.clear()
	g.inv.boss_kills.clear()
	g.party.here.clear()
	g.run_back.away.clear()
	g.run_back.wiped = ""
	g.party.from = ""
	g.map_id = ""
	g.load_map(map, "u")
	g.party.hello_t = 0.0
	if plain:
		for m: Dictionary in g.party.here:
			m["armour"] = GEARS["white"][1]
			m["weapon"] = GEARS["white"][0]
			m["hp_max"] = g.party.hp_of(m)
			m["hp"] = m["hp_max"]
			if m["npc"] != null:
				m["npc"]["hp_max"] = m["hp_max"]
				m["npc"]["hp"] = m["hp_max"]
	whole()


func whole() -> void:
	g.hero_dead = false
	g.hero_hp = g.max_hp()
	g.hero_mp = g.max_mp()
	g.abilities.clear()
	g.clear_thralls()
	g.stones.barrier = 0.0
	g.since_hit = 99.0
	g.inv.potions = belt
	g.inv.tonics = TONICS
	g.attack_target = null
	g.stand_here()
	t = 0.0
	fought = 0.0
	died_at = -1.0
	seen = null
	least = 1.0
	result = {}


func at_boss(map: String, plays_well: bool) -> void:
	well = plays_well
	enter(map)
	foes = g.monsters.duplicate()
	boss = foes.filter(func(m: Dictionary) -> bool: return m["boss"])[0]
	for m: Dictionary in foes:
		scale(m)


# The packs of the floor he is on: arrays of the spawns' tiles, those within 4 of each other together, the stair's own crowd last.
func packs() -> Array:
	var left: Array[Vector2i] = []
	for s: Dictionary in g.world.sectors.values():
		for sp: Dictionary in s.get("spawns", []):
			left.append(sp["tile"])
	left.sort()
	var down := Vector2i(-999, -999)
	for p: Dictionary in g.portals:
		if p.get("stair", false) and p.get("down", true):
			down = p["tile"]
	var crowd: Array = left.filter(func(q: Vector2i) -> bool: return g.cheb(q - down) <= 10)
	left = left.filter(func(q: Vector2i) -> bool: return g.cheb(q - down) > 10)
	var out: Array = []
	while not left.is_empty():
		var one: Array = [left.pop_back()]
		var i := 0
		while i < one.size():
			for q: Vector2i in left.duplicate():
				if g.cheb(q - one[i]) <= 4:
					one.append(q)
					left.erase(q)
			i += 1
		out.append(one)
	out.append(crowd)
	return out


# Eight tiles from a pack, on the way to it from the stair he came by, the party with him, all of them rested.
func at_pack(tiles: Array, plays_well: bool) -> void:
	well = plays_well
	boss = null
	var start: Vector2i = g.markers.get("u", g.markers["S"])
	var way: Array[Vector2i] = g.astar.get_id_path(start, tiles[0], true)      # (as if nobody stood there: the party round the stair would shut it)
	var at := start
	for q: Vector2i in way:
		if tiles.any(func(x: Vector2i) -> bool: return g.cheb(x - q) <= 7):
			break
		at = q
	g.stop_step()
	g.player = at
	g.draw_grid = Vector2(at)
	g.world.update_sectors(true)
	whole()
	var spots: Array = g.party.near(at, 1, g.party.here.size())
	for m: Dictionary in g.party.here:
		if m["npc"] == null:
			if m["back"] == "" or spots.is_empty():
				continue
			m["back"] = ""
			g.party.back_again(m, spots.pop_front())
			continue
		if spots.is_empty():
			continue
		var n: Dictionary = m["npc"]
		n["pos"] = spots.pop_front()
		n["draw"] = Vector2(n["pos"])
		n["hp"] = n["hp_max"]
		(n["path"] as Array).clear()
	foes = g.monsters.filter(func(m: Dictionary) -> bool: return m["alive"] and m.get("spawn_tile", Vector2i.MAX) in tiles)
	for m: Dictionary in g.monsters:
		scale(m)


func scale(m: Dictionary) -> void:
	if tune.is_empty() or m.has("tuned"):
		return
	m["tuned"] = true
	var by := "" if m["boss"] or boss == null else "foe_"      # whoever stands with a boss, or comes at its call, can be tried apart from it
	m["maxhp"] = roundi(float(m["maxhp"]) * float(tune.get(by + "hp", tune.get("hp", 1.0))))
	m["hp"] = m["maxhp"]
	m["dmg_mult"] = float(m["dmg_mult"]) * float(tune.get(by + "dmg", tune.get("dmg", 1.0)))
	for k: String in ["slam", "embers"]:
		if m.has(k):
			m[k] = roundi(float(m[k]) * float(tune.get(k, 1.0)))


# One frame. True once it is over: `result` then says how.
func tick(delta: float) -> bool:
	t += delta
	for m: Dictionary in g.monsters:
		if m["summoned"]:
			scale(m)
	var left: Array = foes.filter(func(m: Dictionary) -> bool: return m["alive"])
	if boss != null and boss["engaged"] or boss == null and left.any(func(m: Dictionary) -> bool: return m["engaged"]):
		fought += delta
	elif fought > 0.0:
		fought += delta
	if g.hero_dead and died_at < 0.0:
		died_at = fought
	least = minf(least, maxf(0.0, float(g.hero_hp) / g.max_hp()))
	var won: bool = not boss["alive"] if boss != null else left.is_empty()
	var lost: bool = g.map_id == "saltmere" or g.hero_dead and g.run_back.standing().is_empty()
	if won or lost or t > CAP:
		result = {"won": won, "stuck": not won and not lost, "secs": fought, "hero_fell": died_at >= 0.0, "fell": g.party.here.filter(func(m: Dictionary) -> bool: return m["back"] != "").size(),
			"potions": belt - g.inv.potions, "least": least, "died_at": died_at,
			"left": clampf(float(boss["hp"]) / float(boss["maxhp"]), 0.0, 1.0) if boss != null else float(left.size()) / maxf(1.0, foes.size())}
		return true
	if not g.hero_dead:
		_play(delta, left)
	return false


func _play(delta: float, left: Array) -> void:
	if well:
		if g.hero_hp < g.max_hp() * 0.5:
			g.drink_potion()
		if _dodge(delta):
			return
	var foe = _nearest(g.monsters.filter(func(m: Dictionary) -> bool: return m["alive"] and m["engaged"] and not m["boss"] and g.cheb(m["pos"] - g.player) <= 3))
	if foe == null:
		foe = boss if boss != null and (boss["engaged"] or left.size() == 1) else _nearest(left)
	if foe == null:
		return
	g.attack_target = foe
	if g.cast_t > 0.0 or not (foe["engaged"] or g.cheb(foe["pos"] - g.player) <= 1):
		return
	for id: String in Builds.BUILDS[build]["prio"]:
		if not g.skills.knows(id) or not g.abilities.can_use(id) or id == "bind_drowned" and g.crew.up():
			continue
		if id == "brine_mend" and g.hero_hp > g.max_hp() * 0.75:
			continue
		if g.hero_mp < g.abilities.mana_cost(id):
			if well:
				g.drink_tonic()
			continue
		if g.use_ability(id):
			break


# Off a boss's mark, or not onto one. True while he is about it.
func _dodge(delta: float) -> bool:
	var c = boss["cast"] if boss != null and boss["alive"] else null
	if c == null:
		seen = null
		return false
	if not is_same(seen, c):
		seen = c
		react = randf_range(REACTS.x, REACTS.y)
	react -= delta
	if react > 0.0:
		return false
	var tiles: Array = c["tiles"]
	g.attack_target = null
	if g.player in tiles:
		if g.target == g.player or g.target in tiles:
			var best: Vector2i = g.player
			var least_way := 99.0
			for dy in range(-4, 5):
				for dx in range(-4, 5):
					var q: Vector2i = g.player + Vector2i(dx, dy)
					if q in tiles or not g.tile_free(q) or Vector2(dx, dy).length() >= least_way:
						continue
					if g.path_to(g.player, q).size() <= g.cheb(q - g.player) + 2:
						best = q
						least_way = Vector2(dx, dy).length()
			g.target = best
	elif not g.moving:
		g.target = g.player
	return true


func _nearest(list: Array) -> Variant:
	var best = null
	var bd := 1.0e9
	for m: Dictionary in list:
		var d := Vector2(m["pos"] - g.player).length()
		if d < bd:
			bd = d
			best = m
	return best
