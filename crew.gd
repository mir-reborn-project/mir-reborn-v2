extends RefCounted
# The Drowned Captain and his crew (owner, 2026-12-03: the Binding tree becomes the familiar's; "the drowned
# captain, they can be his sailors"; EFFECTS.md 5d, first playable). Made in main._ready as `crew`.
# The Binding tree's ability (id still "bind_drowned", so saves and the HUD keep it) raises the Captain out of
# black water two tiles from the hero. While he stands, a drowned sailor rises round him every RAISE_EVERY s,
# up to five, and a new one when one falls; every TAUNT_EVERY s he roars (no effect: the owner wants the taunt
# invisible) and every foe within TAUNT_RANGE turns on him. With five sailors up and Grasping Deep, hands grab
# from the floor at every foe within 3 tiles of a sailor each second: small damage and half speed.
# Monsters can hurt the crew: a taunted one goes for the Captain, and one with a crew member beside it and the
# hero out of reach bites that one (monsters.gd update_monsters reads aim_for, resolve_tell calls bite). The Captain
# falling ends the binding: his crew sinks with him. Bone Link and stacking debuffs are the next round.
# T139b (owner, 2026-12-14): the ring has two states. He is down: a press raises him beside the hero. He is
# up: a press (no mana, its own `pool_cd`, data/skills.gd) sinks him where he trails and raises him beside the
# hero with the sailors that stood, roaring; the tile he left stays open as a pool for `pool_open` s (if within
# `pool_reach` of the hero), and a press while it is open sinks the hero and raises him there (`jump`), so the
# crew holds the fight he leaves. He and his crew follow through a stair or a portal (main.load_map: `keep`, then `follow`).
# 2027-01-01 (owner: "Skeletons and healing" for the party's Saltbinder): she raises him too (`call_for`, party_fight.gd). `whose` says for whom he stands: "" the
# hero, else one of the party by id; never both, for she comes with no hero of her class. Hers strike with her blow and no talent or stone of the hero's, wake
# nobody, are three sailors at the most, outlive the hero while she stands, sink with her and do not follow down a stair.

const Data := preload("res://data/talents.gd")
const NpcTypes := preload("res://data/npc_types.gd")
const SkillData := preload("res://data/skills.gd")   # T121: the Captain's row
const TurnedShader := preload("res://turned.gdshader")   # T130
const LEAP_RANGE := 6      # T156: sailors within this many tiles of the foe leap (T148: 3)
const LEAP_TILES := 3      # T156: a leap's reach in tiles; one 4-6 tiles off leaps twice
const LEAP_EVERY := 2.0    # s between leaps, so a flurry of strikes doesn't keep the crew in the air
const LEAP_TIME := 0.6     # T156 (owner, Gate 16b: "Hard to see"): the Leap clip's 8 frames play over this
const LEAP_LIFT := 88.0    # a man's height on screen (the 1.83 m mannequin), whatever the leap's length
const FLINCH_EVERY := 1.2  # s from one flinch of his to the next at the soonest
const CAPTAIN_GIVE := 0.6  # of a sailor's push: he is the heavier
const HIS := ["captain", "sailor", "turned"]   # the Captain's crew; "turned": T130's dead
const KINDS := ["captain", "sailor", "turned", "mate"]   # all who follow the hero; "mate": the party (T201, party.gd)
const AFTER_ALL := 10      # tiles within which a foe goes for one of the party once the hero is dead
const STICKS := 0.7        # tiles nearer the one it is on seems to a foe (T202)
const HERO := "hero"
const HANDS := 8           # foes the Grasping Deep's hands are drawn round at once, the nearest (all in reach are slowed): Vael's flood has a dozen, and four draw calls each
const THROWN := 0.5        # s before one whom a slam has thrown strikes again (T202): the clip whole
const BEAT := 1.73   # s from one blow of the Captain's to the next, however long its clip is
const MonsterTypes := preload("res://data/monster_types.gd")
const Party := preload("res://data/party.gd")

var game
var list: Array = []        # the crew standing now (refreshed on every change), for the monsters' cheap check
var raise_t := 0.0
var taunt_t := 0.0
var hands_t := 0.0
var pool_t := 0.0           # T139: seconds his pool stays open (the hero's way back to it)
var pool_tile := Vector2i.ZERO
const SAILOR_ARMS := ["cutlass", "boarding_axe", "boat_hook"]   # MonsterTypes.ARMS
var hands := 0              # sailors raised so far
var leap_cd := 0.0          # T148: the crew's one leap a 2 s
var whose := ""             # who raised them: "" the hero, or one of the party (data/party.gd MATES)
var pool_cd := 0.0          # T139b: the pool press's own cooldown while he is up
var rising: Array = []      # T130: kills waiting to rise as turned dead
var drained: ShaderMaterial   # T130: the turned's one material (turned.gdshader)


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


func turned() -> Array:
	return list.filter(func(n): return n["kind"] == "turned" and n.has("mtype"))   # not the lineup's bare figure


# T182: a way in or out (main.portals) is never stood on by the crew: the hero's only way off may be through it.
func is_door(t: Vector2i) -> bool:
	for p: Dictionary in game.portals:
		if p["tile"] == t:
			return true
	return false


func may_stand(t: Vector2i) -> bool:
	return game.tile_free(t) and not is_door(t)


# game.path_to for the crew: round the doors.
func path_round(from: Vector2i, to: Vector2i) -> Array[Vector2i]:
	var shut: Array[Vector2i] = []
	for p: Dictionary in game.portals:
		var t: Vector2i = p["tile"]
		if t != from and t != to and not game.astar.is_point_solid(t):
			game.astar.set_point_solid(t, true)
			shut.append(t)
	var path: Array[Vector2i] = game.path_to(from, to)
	for t: Vector2i in shut:
		game.astar.set_point_solid(t, false)
	return path


func at_tile(t: Vector2i) -> Variant:
	for n: Dictionary in list:
		if n["pos"] == t:
			return n
	return null


# T182: the next tile toward `goal` when only the crew shut the way (`path` is the hero's own, round them), else his tile.
func way_through(goal: Vector2i, path: Array[Vector2i]) -> Vector2i:
	if list.is_empty() or goal == game.player or (path.size() >= 2 and path[path.size() - 1] == goal and game.tile_free(path[1])):
		return game.player
	var through: Array[Vector2i] = game.path_to(game.player, goal, true)
	if through.size() < 2 or through[through.size() - 1] != goal or not (game.tile_free(through[1]) or at_tile(through[1]) != null):
		return game.player
	return through[1]


# The one standing on `t`, if any, takes the hero's tile as the hero steps onto his.
func give_way(t: Vector2i) -> void:
	var n = at_tile(t)
	if n == null:
		return
	n["pos"] = game.player
	n["speed"] = Vector2(game.player - t).length() / game.STEP_TIME
	n["busy"] = false
	n["victim"] = null
	n.erase("leap_t")
	n.erase("leap_foe")
	n["lift"] = 0.0
	n["flinch"] = false
	(n["path"] as Array).clear()


# T182: a Reset that takes Long Binding leaves him the time a plain call has.
func on_talents() -> void:
	refresh()
	if game.talents.has("long_binding"):
		return
	var most := float(spec()["duration"])
	for n: Dictionary in list.filter(is_his):
		n["life"] = minf(float(n["life"]), most)


# A free tile `r` tiles from `c` (that ring first, then nearer, then further), or c itself if none is.
func free_tile_near(c: Vector2i, r: int) -> Vector2i:
	for ring in [r, r - 1, r + 1, r + 2]:
		if ring < 1:
			continue
		var spots: Array[Vector2i] = []
		for dy in range(-ring, ring + 1):
			for dx in range(-ring, ring + 1):
				var t := c + Vector2i(dx, dy)
				if maxi(absi(dx), absi(dy)) == ring and t.x >= 0 and t.y >= 0 and t.x < game.map_w and t.y < game.map_h and may_stand(t):
					spots.append(t)
		if not spots.is_empty():
			return spots[randi() % spots.size()]
	return c


func call_captain(empowered: bool) -> void:
	clear()
	var s := spec()
	var at := free_tile_near(game.player, 1)    # T139: the nearest free tile (T139b: no pool opens)
	spawn("captain", at, game.talents.thrall_time(), float(s["captain_hp"]) * game.max_hp() * game.talents.crew_hp(), 1.0, empowered)
	pool_cd = 0.0
	raise_t = game.talents.raise_every() * 0.5
	taunt_t = 1.0
	hands_t = 0.0
	if empowered:   # the power move: three of his crew rise with him
		for i in 3:
			raise_sailor(true)


# One of the party raises him beside them (party_fight.gd): the same man, plain, by her health and her blow.
func call_for(n: Dictionary) -> void:
	clear()
	whose = n["mate"]
	var s := spec()
	var at := free_tile_near(n["pos"], 1)
	if at == n["pos"]:
		whose = ""
		return
	spawn("captain", at, float(s["duration"]), float(s["captain_hp"]) * float(n["hp_max"]), 1.0, false)
	raise_t = float(s["raise_every"]) * 0.5
	taunt_t = 1.0
	hands_t = 0.0


# The one of the party who raised them (null: the hero did, or she is not on her feet).
func her() -> Variant:
	for n: Dictionary in list:
		if whose != "" and n["kind"] == "mate" and n["mate"] == whose:
			return n
	return null


# The tile they keep to: the hero's; hers, once he is dead.
func lord() -> Vector2i:
	var n = her() if game.hero_dead else null
	return n["pos"] if n != null else game.player


# Whom they may strike, and how far from him they go for it: hers wake nobody, and fight as far off as the party does.
func prey() -> Array:
	return game.monsters if whose == "" else game.party.fight.foes()


func roams() -> int:
	return 4 if whose == "" else game.party.FIGHT_RANGE


# What a blow of hers does (npcs.gd crew_blow): the Captain's share of her own.
func her_blow(n: Dictionary) -> int:
	return maxi(1, roundi(game.party.blow({"mate": whose}) * float(spec()["mult"]) * float(n.get("mult", 1.0)) * float(game.arms_of(n).get("dmg", 1.0))))


# Hers rise and sink fainter than his (T202).
func _drawn(f: Callable) -> void:
	game.fx.by = her()
	f.call()
	game.fx.by = null


# He is up (T139b): the ring is his pool, not a new call.
func up() -> bool:
	return captain() != null and not game.hero_dead and whose == ""


# A press while he is up (T139b): he sinks where he stands and rises on the free tile nearest the hero, the
# sailors that stood sinking with him and rising round him (as many, each keeping its HP), and he roars as he
# rises. The tile he left stays open as a pool for `pool_open` s if it lies within `pool_reach` of the hero (as far
# as a lost thrall already steps out beside him); past that he still comes. No mana; `pool_cd` s before the next.
func come() -> bool:
	var cap = captain()
	if cap == null or game.hero_dead or pool_cd > 0.0:
		return false
	var s := spec()
	var old: Vector2i = cap["pos"]
	var near: bool = game.cheb(old - game.player) <= int(s["pool_reach"])
	var crew_up := sailors()
	for n: Dictionary in [cap] + crew_up:
		game.fx.sink(n)
	var at := free_tile_near(game.player, 1)
	if at == game.player:
		return false
	_move(cap, at)
	game.fx.rise(cap, true, false)
	for sl: Dictionary in crew_up:
		var st := free_tile_near(at, 1)
		if st != at:
			_move(sl, st)
			game.fx.rise(sl, false, false)
	taunt_t = 0.0    # he roars as he rises: foes within `taunt_range` turn on him (tick)
	pool_cd = float(s["pool_cd"])
	pool_t = 0.0
	if near:
		pool_tile = old
		pool_t = float(s["pool_open"])
		game.fx.hold_pool(old, pool_t)
	return true


func _move(n: Dictionary, to: Vector2i) -> void:
	n["pos"] = to
	n["draw"] = Vector2(to)
	n["busy"] = false
	n["victim"] = null
	(n["path"] as Array).clear()
	n["flinch"] = false
	n["shot_t"] = 0.9    # a moment to come up out of the water before the first blow


# A second press of the ring while the pool is open (T139, owner: "more like castling in chess"): the hero
# sinks where he stands and rises from the pool, on the nearest free tile if the Captain holds it. Free: no
# mana, no cooldown. Once a pool.
func can_jump() -> bool:
	return pool_t > 0.0 and captain() != null and not game.hero_dead


func jump() -> void:
	var to := pool_tile if game.tile_free(pool_tile) else free_tile_near(pool_tile, 1)
	if to == pool_tile and not game.tile_free(to):
		return
	pool_t = 0.0
	game.fx.sink({"draw": game.draw_grid})
	game.player = to
	game.halt_hero()   # T152: the landing ends the walk: no step, strike or visit carries on from before the jump
	game.draw_grid = Vector2(to)
	game.fx.rise({"draw": game.draw_grid, "spr": game.hero}, false, false)


# How far through its clip a crew member's blow lands: the Captain's and a turned one's when its claw or blade does, as when it was a foe.
func lands(n: Dictionary) -> float:
	if n["kind"] == "mate":
		return float(game.BLOW_FRAME) / float(frames(n))    # the hero's own swing
	var how: Dictionary = game.arms_of(n) if n.has("arms") else MonsterTypes.BITES.get(n["set"], {})
	return float(how["land"]) / float(frames(n)) if how.has("land") else 0.5


# How many frames its blow has.
func frames(n: Dictionary) -> int:
	var meta = game.sprite_meta(n["set"], game.arms_of(n).get("clip", "Attack"), n["face"])
	return meta[2] if meta != null else 16


# T131: the pause between a crew member's blows. A sailor's whole beat (the 16-frame swing and this) is `attack` times
# the plain one, so a slower weapon's harder blow does the same over time.
func rest(n: Dictionary) -> float:
	var arms: Dictionary = game.arms_of(n)
	if n.has("mtype"):   # T130, a turned one: 1.3x the monster's attack time, the swing included
		var mt: Dictionary = MonsterTypes.TYPES[n["mtype"]]
		var every := float(mt["attack"]) * float(arms.get("attack", 1.0)) * float(Data.find("press_gang")["attack"])
		return maxf(0.2, every - frames(n) / game.ATTACK_FPS / float(arms.get("swing", 1.0)))
	if n.get("kind", "") == "mate":
		return game.party.REST
	if arms.is_empty():
		return BEAT - frames(n) / game.ATTACK_FPS
	var swing: float = 16.0 / game.ATTACK_FPS
	return (swing + game.folk.SENTRY_COOLDOWN) * float(arms["attack"]) - swing / float(arms["swing"])


func spawn(kind: String, at: Vector2i, life: float, hp: float, mult: float, empowered: bool) -> Dictionary:
	var rng := RandomNumberGenerator.new()
	rng.randomize()
	game.spawn_npc(kind, at, rng)
	var n: Dictionary = game.npcs[game.npcs.size() - 1]
	n["life"] = life
	n["hp"] = maxi(1, int(hp))
	n["hp_max"] = n["hp"]
	n["mult"] = mult
	if kind == "sailor":   # T131: each new hand the next weapon, so a crew is always a mix
		n["arms"] = SAILOR_ARMS[hands % SAILOR_ARMS.size()]
		hands += 1
	n["shot_t"] = 0.9    # a moment to come up out of the water before the first blow
	refresh()
	_drawn(func() -> void: game.fx.rise(n, kind == "captain", empowered))
	return n


func raise_sailor(empowered: bool) -> void:
	var cap = captain()
	var s := spec()
	if cap == null or sailors().size() >= (int(s["crew_max"]) if whose == "" else int(Party.CREW["most"])):
		return
	var at := free_tile_near(cap["pos"], 1)
	if at == cap["pos"]:
		return
	var n = her()
	var hp: float = game.max_hp() * game.talents.crew_hp() if n == null else float(n["hp_max"])
	spawn("sailor", at, float(cap["life"]), float(s["sailor_hp"]) * hp, float(s["sailor_mult"]), empowered)


# One of the Captain's, not of the party.
func is_his(n: Dictionary) -> bool:
	return n["kind"] in HIS


func clear() -> void:
	for n: Dictionary in game.npcs.filter(is_his):
		if n["kind"] == "turned":
			game.fx.sink(n)   # T130: they all crumble
		game.folk.remove_npc(n)
	whose = ""
	refresh()      # the party stays
	rising.clear()
	pool_t = 0.0


# T139b: through a stair or a portal (main.load_map) he and the sailors that stood come too, each keeping its HP
# and the time left. `keep` before the map goes, `follow` once the hero stands on the new one. A save keeps none.
func keep() -> Array:
	refresh()
	if captain() == null or game.hero_dead or whose != "":
		return []
	var out: Array = []
	for n: Dictionary in [captain()] + sailors():
		if n.has("hp") and n.has("mult"):    # raised by the ring (the Dev menu's spawned figures carry none)
			out.append({"kind": n["kind"], "life": n["life"], "hp": n["hp"], "hp_max": n["hp_max"], "mult": n["mult"], "arms": n.get("arms", "")})
	return out if not out.is_empty() and out[0]["kind"] == "captain" else []


func follow(kept: Array) -> void:
	list.clear()     # load_map freed every NPC
	whose = ""
	rising.clear()   # T130: the turned stay behind
	pool_t = 0.0
	if kept.is_empty():
		return
	var at: Vector2i = game.player
	for k: Dictionary in kept:
		var t := free_tile_near(game.player if k["kind"] == "captain" else at, 1)
		if t == game.player or (k["kind"] != "captain" and t == at):
			continue
		var n := spawn(k["kind"], t, float(k["life"]), float(k["hp"]), float(k["mult"]), false)
		n["hp_max"] = k["hp_max"]
		if k["arms"] != "":
			n["arms"] = k["arms"]    # T131
		if k["kind"] == "captain":
			at = t
	if captain() == null:
		clear()


# Called by npcs.gd update_npcs every frame.
func tick(delta: float) -> void:
	pool_t = maxf(0.0, pool_t - delta)
	pool_cd = maxf(0.0, pool_cd - delta)
	leap_cd = maxf(0.0, leap_cd - delta)
	for n: Dictionary in list:    # T148: the arc of a leap in progress
		if n.has("leap_t"):
			n["leap_t"] = float(n["leap_t"]) - delta
			n["lift"] = sin(PI * clampf(1.0 - float(n["leap_t"]) / LEAP_TIME, 0.0, 1.0)) * LEAP_LIFT
			if float(n["leap_t"]) <= 0.0:
				n.erase("leap_t")
				n["lift"] = 0.0
				_land(n)
	if list.is_empty():
		return
	refresh()
	var cap = captain()
	if cap == null or (game.hero_dead if whose == "" else her() == null):
		if list.any(is_his) or not rising.is_empty() or whose != "":
			clear()     # his crew sinks with him
		return
	# T182: left far behind (outrun, the boat, a salt), he and his sailors rise beside the hero
	for n: Dictionary in [cap] + sailors():
		if game.cheb(n["pos"] - lord()) > game.AI_SLEEP:
			var at := free_tile_near(lord(), 1)
			if at != lord():
				_move(n, at)
				_drawn(func() -> void: game.fx.rise(n, n["kind"] == "captain", false))
	_tick_turned(delta)
	var s := spec()
	raise_t -= delta
	if raise_t <= 0.0:
		raise_t = game.talents.raise_every()   # Swift Tide (T123)
		raise_sailor(false)
	taunt_t -= delta
	if taunt_t <= 0.0:
		taunt_t = game.talents.taunt_every()   # Hard Crew roars every 4 s (T123)
		shout(cap, prey().filter(func(m: Dictionary) -> bool: return m["alive"] and not m["dummy"] and game.cheb(m["pos"] - cap["pos"]) <= int(s["taunt_range"])),
			float(s["taunt_time"]))
	var crew_up := sailors()
	if whose == "" and game.talents.grasping_deep() and crew_up.size() >= int(s["crew_max"]):
		hands_t -= delta
		if hands_t <= 0.0:
			hands_t = 1.0
			var gd: Dictionary = Data.find("grasping_deep")
			var caught: Array = []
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
						caught.append(m)
					m["slow_t"] = float(gd["slow_time"])
					var r: Array = game.hero_roll(float(gd["mult"]))
					game.mobs.hurt_monster(m, r[0], false, Color(0.78, 0.82, 0.74))
			caught.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return game.cheb(a["pos"] - game.player) < game.cheb(b["pos"] - game.player))
			for m: Dictionary in caught.slice(0, HANDS):
				game.fx.hands(m)
	else:
		hands_t = 0.0


# `n` shouts: each of `foes` turns on him for `secs` s (T202: the Captain, or the party's Sellsword).
func shout(n: Dictionary, foes: Array, secs: float) -> void:
	for m: Dictionary in foes:
		m["taunt_t"] = secs
		m["taunt_by"] = n
		m["called_t"] = 0.0
		m["engaged"] = true


# Whom a monster goes for (null: the hero): whoever shouted last; else the nearest of the four, the hero and the party (T202); a member
# of the Captain's crew beside it when the hero is out of reach. One it has begun to strike at it strikes at.
func aim_for(m: Dictionary) -> Variant:
	if list.is_empty():
		return null
	if game.hero_dead:     # T204: a foe awake goes on with whoever of the party stands nearest
		var best = null
		if m["engaged"]:
			for w: Dictionary in game.run_back.standing():
				if game.cheb(w["npc"]["pos"] - m["pos"]) <= (AFTER_ALL if best == null else game.cheb(best["pos"] - m["pos"]) - 1):
					best = w["npc"]
		return best
	if float(m["tell_t"]) > 0.0 and not game.party.here.is_empty():
		return m.get("aim")
	if float(m.get("taunt_t", 0.0)) > 0.0:
		var by = m.get("taunt_by", captain())
		if by != null and _stands(by):
			return by
	if float(m.get("called_t", 0.0)) > 0.0:
		return null
	var his = null
	var near = null
	var most := _pull(m, game.player, HERO)
	for n: Dictionary in list:
		if n["kind"] != "mate":
			if his == null and game.cheb(n["pos"] - m["pos"]) <= 1 and game.cheb(game.player - m["pos"]) > 1:
				his = n
		elif m["engaged"] and not n.get("stays", false):    # T201: the party wakes nothing
			var d := _pull(m, n["pos"], n["mate"])
			if d < most:
				most = d
				near = n
	if m["engaged"] and not game.party.here.is_empty():
		m["on"] = near["mate"] if near != null else HERO
	return his if his != null and (near == null or game.cheb(near["pos"] - m["pos"]) > 1) else near


# How far off `who` on tile `t` is to a foe choosing among the four: the one it is on already seems STICKS nearer, so that it does not
# turn at every step; and the first time it may be out by a little, or it would always be the hero of two as near.
func _pull(m: Dictionary, t: Vector2i, who: String) -> float:
	return Vector2(t - m["pos"]).length() + (randf() * STICKS if not m.has("on") else -STICKS if m["on"] == who else 0.0)


# Still on the floor and on their feet.
func _stands(n: Dictionary) -> bool:
	return int(n["hp"]) > 0 and is_instance_valid(n["spr"]) and not (n["spr"] as Node).is_queued_for_deletion()


# A monster's wind-up ends on a crew member (main.resolve_tell).
func bite(m: Dictionary) -> void:
	var n = m.get("aim")
	if n == null or not game.npcs.has(n) or game.cheb(n["pos"] - m["pos"]) > 1:
		game.add_floater(game.grid_to_screen(Vector2(m["pos"])) + Vector2(0, -100), "miss", Color(0.7, 0.7, 0.7))
		return
	var dmg: Array = MonsterTypes.TYPES[m["type"]]["dmg"]
	hurt(n, int(round(randi_range(dmg[0], dmg[1]) * float(m["dmg_mult"]))), m["draw"])


func hurt(n: Dictionary, dmg: int, from = null, hard := false) -> void:
	if n["kind"] == "mate":
		dmg = game.party.fight.taken(n, dmg)      # Iron Skin, Ash Ward
	n["hp"] = int(n["hp"]) - dmg
	n["since"] = 0.0
	game.add_floater(game.grid_to_screen(n["draw"]) + Vector2(0, -110), "-%d" % dmg, Color(0.75, 0.85, 0.8), false, n["kind"] == "mate" or whose != "")
	game.feedback.flash(n["spr"], Color(1.6, 1.4, 1.4) if not hard else Color(3.2, 1.9, 1.5), (n["spr"] as Sprite2D).modulate)
	if int(n["hp"]) > 0:
		if from != null:
			struck(n, from, hard)
		return
	if n["kind"] == "mate":
		game.party.fall(n)
		return
	_drawn(func() -> void: game.fx.sink(n))
	if n["kind"] == "captain":
		clear()
	else:
		game.folk.remove_npc(n)
		refresh()


# One of the crew gives to a blow from `from` (owner, 2026-12-26: "make the crew flinch"), as a struck foe does (main.give_way).
# Several foes strike the Captain at once, so he gives to one at a time and flinches once in FLINCH_EVERY at most; not in
# a stride, a swing or a leap, nor struck from behind, nor in a set without the clip: then he is only pushed, or stays.
# `hard` (T202): a boss's slam or embers, which throw one of the party whatever he does and whichever way he faces: he is turned to it.
func struck(n: Dictionary, from: Vector2, hard := false) -> void:
	if (n.has("give") or n.get("flinch", false)) and not hard or n.has("leap_t"):
		return
	if hard:
		n["busy"] = false
		n["steady_t"] = 0.0
		n["shot_t"] = maxf(n["shot_t"], THROWN)
		var to := Vector2i((from - n["draw"]).round())
		if to != Vector2i.ZERO:
			n["face"] = game.dir_name(to)
	var d: Vector2 = game.grid_to_screen(n["draw"]) - game.grid_to_screen(from)
	var stands: bool = hard or not n["busy"] and (n["draw"] as Vector2).distance_to(Vector2(n["pos"])) < 0.05
	game.mobs.push(n, (d.normalized() if d.length() > 1.0 else Vector2(1, 0)) * (CAPTAIN_GIVE if n["kind"] == "captain" else 1.0))
	if stands and float(n.get("steady_t", 0.0)) <= 0.0 and game.mobs.faces(n, from) and game.sprite_meta(n["set"], hit_clip(n), n["face"]) != null:
		n["flinch"] = true
		n["give_soft"] = true
		n["steady_t"] = FLINCH_EVERY
		n["hold_t"] = game.BLOW_HOLD
		if n["kind"] == "mate":      # the heroes' own clip throws them back over a planted foot: pushed as well, it slides (T199)
			n.erase("give")


# A sailor strikes with his left, so his flinch lets that arm fall: flung up, his blade is a threat.
func hit_clip(n: Dictionary) -> String:
	return "HitL" if n["kind"] == "sailor" else "Hit"


# Whether his flinch goes on this frame; his next blow, once due, cuts it short, so the crew strike as often as before.
func reels(n: Dictionary, delta: float) -> bool:
	n["steady_t"] = float(n.get("steady_t", 0.0)) - delta
	if not n.get("flinch", false):
		return false
	if float(n["shot_t"]) <= delta:
		n["flinch"] = false
		return false
	n["shot_t"] -= delta
	return true


# T148 (owner, Gate 16: "I would like the sailors to leap at a target I attack", only nearby ones): when the hero
# strikes or casts at foe `m`, each standing sailor within LEAP_RANGE of it leaps onto the nearest free tile
# beside it and strikes next (update_thrall); one already beside it turns to it. At most one leap every LEAP_EVERY s. `by`: who cast, for they leap
# only for whoever raised them.
func leap_at(m: Dictionary, by := "") -> int:
	if by != whose or leap_cd > 0.0 or not m.get("alive", false) or not m.has("pos") or list.is_empty():
		return 0
	var jumped := 0
	var mp: Vector2i = m["pos"]
	for n: Dictionary in sailors():
		var pos: Vector2i = n["pos"]
		if game.cheb(mp - pos) > LEAP_RANGE or n.has("leap_t"):
			continue
		if game.cheb(mp - pos) <= 1:
			var dv: Vector2i = mp - pos
			n["face"] = game.dir_name(Vector2i(signi(dv.x), signi(dv.y)))
			continue
		var best := pos
		if game.cheb(mp - pos) <= LEAP_TILES:
			best = _beside(mp, pos)
		else:    # T156: 3 tiles toward the foe first (the free tile nearest that point), then beside it on landing
			var step := Vector2(mp - pos)
			var aim := Vector2(pos) + step / maxf(absf(step.x), absf(step.y)) * float(LEAP_TILES)
			var bd := 999.0
			for dy in range(-1, 2):
				for dx in range(-1, 2):
					var t := Vector2i(aim.round()) + Vector2i(dx, dy)
					if t != pos and game.cheb(t - pos) <= LEAP_TILES and may_stand(t) and Vector2(t).distance_to(aim) < bd:
						bd = Vector2(t).distance_to(aim)
						best = t
			if best != pos:
				n["leap_foe"] = m
		if best == pos:
			continue
		_launch(n, best)
		jumped += 1
	if jumped > 0:
		leap_cd = LEAP_EVERY
	return jumped


# T156: the free tile beside `foe_pos` nearest `from`; `from` itself if none.
func _beside(foe_pos: Vector2i, from: Vector2i) -> Vector2i:
	var best := from
	var bd := 999
	for dy in range(-1, 2):
		for dx in range(-1, 2):
			var t := foe_pos + Vector2i(dx, dy)
			if (dx != 0 or dy != 0) and may_stand(t) and game.cheb(t - from) < bd:
				bd = game.cheb(t - from)
				best = t
	return best


# T156: one leap of `n` to tile `to`: the Leap clip over LEAP_TIME, dust where he springs from and a bigger puff where he lands.
func _launch(n: Dictionary, to: Vector2i) -> void:
	var pos: Vector2i = n["pos"]
	(n["path"] as Array).clear()
	n["busy"] = false
	n["victim"] = null
	n["face"] = game.dir_name(Vector2i(signi(to.x - pos.x), signi(to.y - pos.y)))
	n["pos"] = to
	n["speed"] = Vector2(to - pos).length() / LEAP_TIME
	n["flinch"] = false
	n["shot_t"] = LEAP_TIME
	n["leap_t"] = LEAP_TIME
	n["anim_t"] = 0.0
	game.fx.smoke_puff(game.grid_to_screen(Vector2(pos)), Color(0.6, 0.6, 0.55, 0.5), 0.5, 0.5)
	game.fx.smoke_puff(game.grid_to_screen(Vector2(to)), Color(0.6, 0.6, 0.55, 0.7), 0.8, 0.6)


# T156: a leap ends; one from afar leaps again onto the free tile beside its foe (or stays where he landed).
func _land(n: Dictionary) -> void:
	var foe = n.get("leap_foe")
	n.erase("leap_foe")
	if foe == null or not foe.get("alive", false):
		return
	var pos: Vector2i = n["pos"]
	var fp: Vector2i = foe["pos"]
	if game.cheb(fp - pos) <= 1:
		return
	var best := _beside(fp, pos)
	if best != pos and game.cheb(best - pos) <= LEAP_TILES:
		_launch(n, best)


# T130 Press Gang: a crew member's blow (npcs.gd update_npcs) killed `m`. Unless it is an elite, a boss or a dummy, or
# fell past the leash, it rises as a turned one `rise_after` s later. Its loot, XP and respawn ran at this death.
func on_kill(m: Dictionary) -> void:
	if not game.talents.press_gang() or m["alive"] or m["boss"] or m["elite"] or m["dummy"]:
		return
	var cap = captain()
	if cap == null or game.cheb(m["pos"] - cap["pos"]) > int(Data.find("press_gang")["leash"]):
		return
	rising.append({"m": m, "t": float(Data.find("press_gang")["rise_after"])})


func _tick_turned(delta: float) -> void:
	for n: Dictionary in turned():   # its sliver of life drains to nothing over `life` s
		n["drain"] += float(n["hp_max"]) / float(Data.find("press_gang")["life"]) * delta
		var whole := int(n["drain"])
		n["drain"] -= whole
		n["hp"] = int(n["hp"]) - whole
		if int(n["hp"]) <= 0:
			_crumble(n)
	for i in range(rising.size() - 1, -1, -1):
		rising[i]["t"] -= delta
		if rising[i]["t"] <= 0.0:
			var m: Dictionary = rising[i]["m"]
			rising.remove_at(i)
			if not m["alive"]:
				_rise(m)


func _rise(m: Dictionary) -> void:
	var d: Dictionary = Data.find("press_gang")
	var cap = captain()
	var at: Vector2i = m["pos"]
	if not may_stand(at):
		at = free_tile_near(at, 1)
	if cap == null or not may_stand(at) or game.cheb(at - cap["pos"]) > int(d["leash"]):
		return
	var up := turned()
	if up.size() >= int(d["max_up"]):
		_crumble(up[0])   # the oldest
	var rng := RandomNumberGenerator.new()
	rng.randomize()
	game.spawn_npc("turned", at, rng)
	var n: Dictionary = game.npcs[game.npcs.size() - 1]
	var mt: Dictionary = MonsterTypes.TYPES[m["type"]]
	n["mtype"] = m["type"]
	n["set"] = mt.get("set", "fox")
	n["name"] = "Turned " + str(mt["name"])
	n["face"] = m["face"]
	n["life"] = float(d["life"])
	n["hp_max"] = maxi(1, roundi(float(m["maxhp"]) * float(d["hp"])))
	n["hp"] = n["hp_max"]
	n["drain"] = 0.0
	n["dmg_mult"] = m["dmg_mult"]
	if m.has("arms"):   # T131: a turned Bones keeps its blade
		n["arms"] = m["arms"]
	var spr: Sprite2D = n["spr"]
	spr.scale = Vector2.ONE * float(m["scale"])
	if drained == null:
		drained = ShaderMaterial.new()
		drained.shader = TurnedShader
		drained.set_shader_parameter("tint", NpcTypes.TURNED_TINT)
	spr.modulate = Color.WHITE      # the shader tints
	spr.set_meta("rest_mat", drained)
	n["shot_t"] = 0.9
	m["corpse_t"] = 0.0   # the body got up
	refresh()
	game.fx.rise(n, false, false)


func _crumble(n: Dictionary) -> void:
	game.fx.sink(n)
	game.folk.remove_npc(n)
	refresh()


# A turned one's blow: `mult` of its own kind's damage.
func turned_blow(n: Dictionary) -> int:
	var dmg: Array = MonsterTypes.TYPES[n["mtype"]]["dmg"]
	return maxi(1, roundi(randi_range(dmg[0], dmg[1]) * float(n["dmg_mult"]) * float(Data.find("press_gang")["mult"])))
