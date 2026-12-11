extends RefCounted
# The Drowned Captain and his crew (owner, 2026-12-03: the Binding tree becomes the familiar's; "the drowned
# captain, they can be his sailors"; EFFECTS.md 5d, first playable). Made in main._ready as `crew`.
# The Binding tree's ability (id still "bind_drowned", so saves and the HUD keep it) raises the Captain out of
# black water two tiles from the hero. While he stands, a drowned sailor rises round him every RAISE_EVERY s,
# up to five, and a new one when one falls; every TAUNT_EVERY s he roars (no effect: the owner wants the taunt
# invisible) and every foe within TAUNT_RANGE turns on him. With five sailors up and Grasping Deep, hands grab
# from the floor at every foe within 3 tiles of a sailor each second: small damage and half speed.
# Monsters can hurt the crew: a taunted one goes for the Captain, and one with a crew member beside it and the
# hero out of reach bites that one (main.update_monsters reads aim_for, resolve_tell calls bite). The Captain
# falling ends the binding: his crew sinks with him. Bone Link and stacking debuffs are the next round.

const Data := preload("res://data/talents.gd")
const SkillData := preload("res://data/skills.gd")   # T121: the Captain's row
const KINDS := ["captain", "sailor"]
const MonsterTypes := preload("res://data/monster_types.gd")

var game
var list: Array = []        # the crew standing now (refreshed on every change), for the monsters' cheap check
var raise_t := 0.0
var taunt_t := 0.0
var hands_t := 0.0
var call_age := 99.0        # seconds since the Captain was called (the blink window)
const BLINK_WINDOW := 3.0


func _init(g) -> void:
	game = g


func spec() -> Dictionary:
	return SkillData.find("bind_drowned")


func refresh() -> void:
	list = game.npcs.filter(func(n): return n["kind"] in KINDS)


func captain() -> Variant:
	for n: Dictionary in list:
		if n["kind"] == "captain":
			return n
	return null


func sailors() -> Array:
	return list.filter(func(n): return n["kind"] == "sailor")


# A free tile `r` tiles from `c` (that ring first, then nearer, then further), or c itself if none is.
func free_tile_near(c: Vector2i, r: int) -> Vector2i:
	for ring in [r, r - 1, r + 1, r + 2]:
		if ring < 1:
			continue
		var spots: Array[Vector2i] = []
		for dy in range(-ring, ring + 1):
			for dx in range(-ring, ring + 1):
				var t := c + Vector2i(dx, dy)
				if maxi(absi(dx), absi(dy)) == ring and t.x >= 0 and t.y >= 0 and t.x < game.map_w and t.y < game.map_h and game.tile_free(t):
					spots.append(t)
		if not spots.is_empty():
			return spots[randi() % spots.size()]
	return c


func call_captain(empowered: bool) -> void:
	clear()
	var s := spec()
	var at := free_tile_near(game.player, 2)    # two tiles out, so his water opens clear of the caster
	spawn("captain", at, game.talents.thrall_time(), float(s["captain_hp"]) * game.max_hp(), 1.0, empowered)
	call_age = 0.0
	raise_t = float(s["raise_every"]) * 0.5
	taunt_t = 1.0
	hands_t = 0.0
	if empowered:   # the power move: three of his crew rise with him
		for i in 3:
			raise_sailor(true)


# Pressing the ability again within BLINK_WINDOW of the call: the hero sinks where he stands and rises out of the
# floor beside the Captain (free, no cooldown). False when the window is shut or the Captain is gone.
func can_blink() -> bool:
	return call_age <= BLINK_WINDOW and captain() != null and not game.hero_dead


func blink() -> void:
	var cap = captain()
	var to := free_tile_near(cap["pos"], 1)
	if to == cap["pos"] or to == game.player:
		return
	call_age = 99.0   # once only
	game.fx.sink({"draw": game.draw_grid})
	game.player = to
	game.target = to
	game.moving = false
	game.draw_grid = Vector2(to)
	game.fx.rise({"draw": game.draw_grid, "spr": game.hero}, false, false)


func spawn(kind: String, at: Vector2i, life: float, hp: float, mult: float, empowered: bool) -> Dictionary:
	var rng := RandomNumberGenerator.new()
	rng.randomize()
	game.spawn_npc(kind, at, rng)
	var n: Dictionary = game.npcs[game.npcs.size() - 1]
	n["life"] = life
	n["hp"] = maxi(1, int(hp))
	n["hp_max"] = n["hp"]
	n["mult"] = mult
	n["shot_t"] = 0.9    # a moment to come up out of the water before the first blow
	refresh()
	game.fx.rise(n, kind == "captain", empowered)
	return n


func raise_sailor(empowered: bool) -> void:
	var cap = captain()
	var s := spec()
	if cap == null or sailors().size() >= int(s["crew_max"]):
		return
	var at := free_tile_near(cap["pos"], 1)
	if at == cap["pos"]:
		return
	spawn("sailor", at, float(cap["life"]), float(s["sailor_hp"]) * game.max_hp(), float(s["sailor_mult"]), empowered)


func clear() -> void:
	for n: Dictionary in game.npcs.filter(func(x): return x["kind"] in KINDS):
		game.remove_npc(n)
	list.clear()


# Called by main.update_npcs every frame.
func tick(delta: float) -> void:
	call_age += delta
	if list.is_empty():
		return
	refresh()
	var cap = captain()
	if cap == null or game.hero_dead:
		clear()     # his crew sinks with him
		return
	var s := spec()
	raise_t -= delta
	if raise_t <= 0.0:
		raise_t = float(s["raise_every"])
		raise_sailor(false)
	taunt_t -= delta
	if taunt_t <= 0.0:
		taunt_t = float(s["taunt_every"])
		for m: Dictionary in game.monsters:
			if m["alive"] and not m["dummy"] and game.cheb(m["pos"] - cap["pos"]) <= int(s["taunt_range"]):
				m["taunt_t"] = float(s["taunt_time"])
				m["engaged"] = true
	var crew_up := sailors()
	if game.talents.grasping_deep() and crew_up.size() >= int(s["crew_max"]):
		hands_t -= delta
		if hands_t <= 0.0:
			hands_t = 1.0
			var gd: Dictionary = Data.find("grasping_deep")
			for m: Dictionary in game.monsters:
				if not m["alive"] or m["dummy"]:
					continue
				var near := false
				for sl: Dictionary in crew_up:
					if game.cheb(m["pos"] - sl["pos"]) <= int(gd["range"]):
						near = true
						break
				if near:
					if float(m.get("slow_t", 0.0)) <= 0.0:
						game.fx.hands(m)
					m["slow_t"] = float(gd["slow_time"])
					var r: Array = game.hero_roll(float(gd["mult"]))
					game.hurt_monster(m, r[0], false, Color(0.78, 0.82, 0.74))
	else:
		hands_t = 0.0


# Whom a monster goes for: the Captain while it is taunted; a crew member beside it when the hero is out
# of reach; else the hero (null).
func aim_for(m: Dictionary) -> Variant:
	if list.is_empty():
		return null
	if float(m.get("taunt_t", 0.0)) > 0.0:
		var cap = captain()
		if cap != null:
			return cap
	if game.cheb(game.player - m["pos"]) <= 1:
		return null
	for n: Dictionary in list:
		if game.cheb(n["pos"] - m["pos"]) <= 1:
			return n
	return null


# A monster's wind-up ends on a crew member (main.resolve_tell).
func bite(m: Dictionary) -> void:
	var n = m.get("aim")
	if n == null or not game.npcs.has(n) or game.cheb(n["pos"] - m["pos"]) > 1:
		game.add_floater(game.grid_to_screen(Vector2(m["pos"])) + Vector2(0, -100), "miss", Color(0.7, 0.7, 0.7))
		return
	var dmg: Array = MonsterTypes.TYPES[m["type"]]["dmg"]
	hurt(n, int(round(randi_range(dmg[0], dmg[1]) * float(m["dmg_mult"]))))


func hurt(n: Dictionary, dmg: int) -> void:
	n["hp"] = int(n["hp"]) - dmg
	game.add_floater(game.grid_to_screen(n["draw"]) + Vector2(0, -110), "-%d" % dmg, Color(0.75, 0.85, 0.8))
	game.feedback.flash(n["spr"], Color(1.6, 1.4, 1.4), (n["spr"] as Sprite2D).modulate)
	if int(n["hp"]) > 0:
		return
	game.fx.sink(n)
	if n["kind"] == "captain":
		clear()
	else:
		game.remove_npc(n)
		refresh()
