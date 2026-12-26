extends RefCounted
# Stones' riders (T124, SKILLS.md sections 6-7). Made in main.gd as `stones` (`Stones.new(self)`). A stone set in
# a ring (skills.gd `settings`) rides that ring's hits: main.gd calls on_hit(<ability or "strike">, m, dmg) for
# every ability hit, the Strike, the crew's blows (the Captain's ring) and Bitter Mark's salt (once a second), and
# on_cast for every cast (Hagstone's barrier, taken first in damage_hero). The statuses: poison doses (Toadstone,
# at most 5) and scorch (Coal Garnet) are damage over time in main.gd's m["dots"]; a scorched foe that dies bursts
# (burst, from kill_monster); chill (Rime Pearl: m["chill"], m["chill_t"], slower steps and bites through slow())
# and freeze (three chills within 3 s: m["stun_t"], m["frozen_t"]; never a boss); shock (Thunder Egg) arcs; leech
# (Bloodstone, Den Mother's Fang) heals within LEECH_CAP. Monsters' "resist" (data/monster_types.gd) scales them.
# The looks are a sketch: a tint on the monster's self_modulate (tint), fx.gd's bolt for the arc.

const Data := preload("res://data/stones.gd")
const Items := preload("res://data/items.gd")
const MonsterTypes := preload("res://data/monster_types.gd")

var game
var barrier := 0.0      # Hagstone's barrier left, HP
var barrier_t := 0.0
var ward_cd := 0.0      # a barrier at most once every 6 s
var leech_bank := 0.0   # what the cap still lets leech heal (refills at the cap, holds a second's worth)
var leech_acc := 0.0
var leeched := 0        # HP healed by leech in all (tests)


func _init(g) -> void:
	game = g


func tick(delta: float) -> void:
	var cap: float = game.max_hp() * Data.LEECH_CAP
	leech_bank = minf(cap, leech_bank + cap * delta)
	if barrier_t > 0.0:
		barrier_t -= delta
		if barrier_t <= 0.0:
			barrier = 0.0
	ward_cd -= delta


# A monster's multiplier for a status (data/monster_types.gd "resist"; 1 if it has none).
func resist(m: Dictionary, what: String) -> float:
	return float(MonsterTypes.TYPES[m["type"]].get("resist", {}).get(what, 1.0))


# Every hit of a ring (an ability id or "strike"): each stone set in it adds its status. power: kill power's
# empowered cast doubles the riders (Data.POWER).
func on_hit(slot: String, m: Dictionary, dmg: int, power := 1.0) -> void:
	if dmg <= 0:
		return
	for id: String in game.skills.stones_in(slot):
		var a: float = Data.amount(id) * power
		match str(Data.STONES[Data.kind_of(id)]["status"]):
			"leech":
				leech(dmg * a)
				game.fx.motes(m)   # T127
			"poison":
				if m["alive"]:
					poison(m, dmg * a)
			"scorch":
				if m["alive"]:
					game.mobs.add_dot(m, "scorch", dmg * a, float(Data.STONES["coal_garnet"]["time"]))
			"chill":
				if m["alive"]:
					chill(m, id, power)
			"shock":
				if randf() < a:
					arc(m, dmg)


# Hagstone: a cast with one in its ring raises a barrier (not while the last one's 6 s run).
func on_cast(slot: String, empowered := false) -> void:
	for id: String in game.skills.stones_in(slot):
		if Data.kind_of(id) != "hagstone" or ward_cd > 0.0:
			continue
		var st: Dictionary = Data.STONES["hagstone"]
		barrier = game.max_hp() * Data.amount(id) * (Data.POWER if empowered else 1.0)
		barrier_t = float(st["time"])
		ward_cd = float(st["every"])
		game.add_floater(game.grid_to_screen(Vector2(game.player)) + Vector2(0, -170), "Hagstone", Color(0.8, 0.78, 0.7))


# damage_hero: the barrier takes what it can of a blow; returns what is left.
func absorb(dmg: int) -> int:
	if barrier < 1.0:
		return dmg
	var took := mini(dmg, floori(barrier))
	barrier -= took
	return dmg - took


# Poison: one dose a hit, over 5 s; at most 5 doses on a foe (a sixth replaces the one nearest its end).
func poison(m: Dictionary, total: float) -> void:
	var st: Dictionary = Data.STONES["toadstone"]
	var doses: Array = (m.get("dots", []) as Array).filter(func(d): return d["kind"] == "poison" and float(d["t"]) > 0.0)
	if doses.size() >= int(st["doses"]):
		doses.sort_custom(func(a, b): return float(a["t"]) < float(b["t"]))
		m["dots"].erase(doses[0])
	game.mobs.add_dot(m, "poison", total, float(st["time"]))


func doses(m: Dictionary) -> int:
	return (m.get("dots", []) as Array).filter(func(d): return d["kind"] == "poison" and float(d["t"]) > 0.0).size()


# Chill: steps and bites slower for 3 s; three chills within 3 s freeze it (never a boss; a boss's chill is halved).
func chill(m: Dictionary, id: String, power := 1.0) -> void:
	var st: Dictionary = Data.STONES["rime_pearl"]
	var slow := Data.amount(id) * resist(m, "chill")
	if m["boss"] and not MonsterTypes.TYPES[m["type"]].get("resist", {}).has("chill"):
		slow *= 0.5
	if float(m.get("chill_t", 0.0)) <= 0.0:
		m["chill"] = 0.0
	m["chill"] = maxf(float(m["chill"]), slow)
	m["chill_t"] = maxf(float(m.get("chill_t", 0.0)), float(st["time"]) * resist(m, "chill_time"))
	var now: float = game.world.clock
	var times: Array = (m.get("chills", []) as Array).filter(func(t): return now - float(t) < float(st["window"]))
	times.append(now)
	if power > 1.0:
		times.append(now)   # kill power: it counts twice
	if times.size() >= int(st["count"]) and can_freeze(m):
		var fz := float(st["freeze"][Data.grade_of(id)])
		m["stun_t"] = maxf(float(m.get("stun_t", 0.0)), fz)
		m["frozen_t"] = fz
		times.clear()
		game.add_floater(game.grid_to_screen(Vector2(m["pos"])) + Vector2(0, -130), "Frozen", Color(0.75, 0.9, 1.0), true)
	m["chills"] = times


func can_freeze(m: Dictionary) -> bool:
	return not m["boss"] and resist(m, "freeze") > 0.0


# How much longer a chilled foe's steps and bites take (1 = not chilled).
func slow(m: Dictionary) -> float:
	return 1.0 + float(m.get("chill", 0.0)) if float(m.get("chill_t", 0.0)) > 0.0 else 1.0


# Shock: 60% of the hit to the nearest other foe within 2 tiles.
func arc(m: Dictionary, dmg: int) -> void:
	var st: Dictionary = Data.STONES["thunder_egg"]
	var best = null
	for o: Dictionary in game.monsters:
		if o["alive"] and not is_same(o, m) and game.cheb(o["pos"] - m["pos"]) <= int(st["range"]):
			if best == null or game.cheb(o["pos"] - m["pos"]) < game.cheb(best["pos"] - m["pos"]):
				best = o
	if best == null:
		return
	var lift := Vector2(0, -48)
	game.fx.shock(game.grid_to_screen(Vector2(m["pos"])) + lift, game.grid_to_screen(Vector2(best["pos"])) + lift)   # T127
	game.mobs.hurt_monster(best, maxi(1, roundi(dmg * float(st["arc"]))), false, Color(0.72, 0.6, 1.0))


# Leech (Bloodstones, Den Mother's Fang): heals, all of it together at most LEECH_CAP of max HP a second.
func leech(amount: float) -> void:
	if amount <= 0.0 or game.hero_dead:
		return
	var take := minf(amount * game.skills.heal_factor(), leech_bank)   # Brine Blood (T181)
	leech_bank -= take
	leech_acc += take
	var whole := int(leech_acc)
	if whole > 0:
		leech_acc -= whole
		game.hero_hp = mini(game.max_hp(), game.hero_hp + whole)
		leeched += whole


# Coal Garnet: a scorched foe that dies bursts; the two nearest beside it take what was left of its scorch.
func burst(m: Dictionary) -> void:
	var left := 0.0
	for d: Dictionary in m.get("dots", []):
		if d["kind"] == "scorch" and float(d["t"]) > 0.0:
			left += float(d["dps"]) * float(d["t"])
	if left < 1.0:
		return
	var st: Dictionary = Data.STONES["coal_garnet"]
	var near: Array = game.monsters.filter(func(o): return o["alive"] and not is_same(o, m) and game.cheb(o["pos"] - m["pos"]) <= int(st["burst_range"]))
	near.sort_custom(func(a, b): return game.cheb(a["pos"] - m["pos"]) < game.cheb(b["pos"] - m["pos"]))
	game.fx.sparks(game.grid_to_screen(Vector2(m["pos"])) + Vector2(0, -30), Color(1.0, 0.5, 0.15), 16, 160.0)
	for o: Dictionary in near.slice(0, int(st["burst"])):
		game.mobs.hurt_monster(o, maxi(1, roundi(left * resist(o, "scorch"))), false, Color(1.0, 0.45, 0.1))


# The statuses' tint (a sketch until T127 renders them), on the sprite's self_modulate so feedback's flashes
# (modulate) keep working; and the chill and freeze clocks.
func tick_monster(m: Dictionary, delta: float) -> void:
	if not (m.has("chill_t") or m.has("dots")):
		return
	if float(m.get("chill_t", 0.0)) > 0.0:
		m["chill_t"] -= delta
	if float(m.get("frozen_t", 0.0)) > 0.0:
		m["frozen_t"] -= delta
	(m["spr"] as CanvasItem).self_modulate = tint(m)


# Death and revival: no chill, freeze or tint left on it.
func clear(m: Dictionary) -> void:
	for k in ["chill", "chill_t", "frozen_t", "chills", "salt_ride", "salt_ride_t"]:
		m.erase(k)
	if m.has("spr") and is_instance_valid(m["spr"]):
		(m["spr"] as CanvasItem).self_modulate = Color.WHITE


func tint(m: Dictionary) -> Color:
	var c := Color.WHITE
	if not m["alive"]:
		return c
	if float(m.get("frozen_t", 0.0)) > 0.0:
		c *= Color(0.7, 0.9, 1.55)
	elif float(m.get("chill_t", 0.0)) > 0.0:
		c *= Color(0.78, 0.9, 1.3)
	if game.mobs.has_dot(m, "poison"):
		c *= Color(0.86, 1.02, 0.62)   # T127: the whole body sickly; the sheen, its glints and the drips are rendered (fx.gd)
	if game.mobs.has_dot(m, "scorch"):
		c *= Color(0.9, 0.55, 0.4)
	return c


# Stones are set out of combat only: hit lately, or a living foe set on the hero.
func in_combat() -> bool:
	if game.hero_dead:
		return false
	if game.since_hit < game.REGEN_DELAY:
		return true
	for m: Dictionary in game.monsters:
		if m["alive"] and m["engaged"] and not m["dummy"]:
			return true
	return false


# Drops: a random one of the six at that grade.
func roll(grade: String) -> String:
	var kinds: Array = Data.STONES.keys()
	return "%s_%s" % [kinds[randi() % kinds.size()], grade]


# An elite's extra roll may be a stone one grade up from its kind's lowest (-1 if its kind drops none).
func elite_grade(type_id: String) -> int:
	var low := 9
	for e: Dictionary in Items.LOOT.get(type_id, []):
		if e.has("stone"):
			low = mini(low, Data.GRADES.find(str(e["stone"])))
	return -1 if low == 9 else mini(low + 1, Data.GRADES.size() - 1)
