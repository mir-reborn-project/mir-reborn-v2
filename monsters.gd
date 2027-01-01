extends RefCounted
# Monsters and bosses, split out of main.gd (2026-12-26): coming into the world and back, thinking and walking, the wind-up
# and the bite, being struck (the push, the flinch, dots and marks), dying, the bosses' casts, and what a floor remembers.
# The monsters themselves stay on main (`game.monsters`, one Dictionary each: spawn_monster lists its keys); main calls
# update_monsters every frame. Numbers of a kind are in data/monster_types.gd; the clips' speeds are main's *_FPS.

const MonsterTypes := preload("res://data/monster_types.gd")
const Inventory := preload("res://inventory.gd")

const GATHER := 0.7         # of a foe's wind-up, drawing back; the rest it holds, then strikes (bite_frame)
const HELD_RISE := 0.6       # s: a wind-up that is `held` (BITES) is raised in this, and sways once in HELD_BEAT till the strike
const HELD_BEAT := 0.45
const GATHER_KEYED := 0.88  # the same where the clip has its own wind-up (BITES `keyed`): it loads on almost to the strike
const DRAW_BACK := 9.0      # px its body draws back with it; then it darts, DART_MOST at the most, to HERO_NEAR px of his middle (dart)
const DRAW_LEAN := 0.17     # and leans back this far (radians), more and more until it springs (bite_lean)
const DART_MOST := 44.0
const HERO_NEAR := 16.0
const DART_BACK := 260.0    # px a second: cut short it slides back
const FLINCH_STOP := 0.13       # struck on his way he stops for this much of the clip, then hurries on to be in time
const CORPSE_TIME := 2.5
const LEASH := 10             # tiles a monster will chase from home before giving up
const FLOOR_MEMORY := 600.0   # T70: seconds a dungeon floor keeps its monsters after you leave it
const BOSS_CAST_TIME := 1.6
const BOSS_FIRST_CAST := 5.0
const BOSS_CAST_GAP := 9.0
const BOSS_CAST_GAP_ENRAGED := 6.0
const RAGE_TURN := 0.7       # T209: s in which Vael's colours turn over
const RISEN := 0.9           # ... and her dead climb up (fx.gd raise_up)
const NegativeShader := preload("res://negative.gdshader")
const BOSS_ENRAGE_SPEED := 0.7  # attack interval multiplier when enraged
var floor_memory := {}       # T70: map id -> {"t": when left, "mons": {spawn tile: the monster's state}}
var floor_skew := 0.0        # T70: seconds added to the floors' clock (tests)
var frame_t := 1.0 / 60.0      # T209: what a picture takes on this phone, evened out (flood)
var tithe_acc := 0.0   # Blood Tithe's heal, carried between blows (T123)
# Damage over time (T123): one list a monster, m["dots"] = [{kind, dps, t, acc}]: Marsh Rot's rot (T50), Deep
# Cut's bleed, Searing Mark's burn. Lingering Salt makes each last a quarter longer at the same damage a second.
const DOT_COLOURS := {"rot": Color(0.5, 0.85, 0.35), "bleed": Color(0.85, 0.2, 0.2), "burn": Color(1.0, 0.5, 0.15),
	"poison": Color(0.75, 0.9, 0.25), "scorch": Color(1.0, 0.42, 0.1)}   # T124: the stones' poison and scorch

var game      # main.gd, untyped on purpose: typed, this one file made Godot keep 26 MB more of parsed script (load_size.gd)


func spawn_monster(type_id: String, p: Vector2i, summoned := false, appear := false, force_elite := false, elite_chance := -1.0) -> Dictionary:
	var mt: Dictionary = MonsterTypes.TYPES[type_id]
	var spr := Sprite2D.new()
	spr.visible = false
	spr.scale = Vector2.ONE * float(mt["scale"])
	spr.modulate = mt["tint"]
	game.actors.add_child(spr)
	game.add_actor_shadow(spr)
	var m := {
		"type": type_id, "boss": mt.get("boss", false), "summoned": summoned,
		"pos": p, "home": p, "hp": int(mt["hp"]), "alive": true, "remove": false,
		"move_t": 0.0, "atk_t": 0.0, "respawn_t": 0.0, "corpse_t": 0.0,
		"draw": Vector2(p), "speed": 1.0 / float(mt["move"]),
		"spr": spr, "face": "180", "anim": "Idle", "anim_t": 0.0,
		"biting": false, "bite_done": false, "tell_t": 0.0, "engaged": false, "appearing": appear,
		"cast": null, "cast_cd": BOSS_FIRST_CAST, "next_cast": "slam",
		"called_cubs": false, "enraged": false,
		"elite": false, "maxhp": int(mt["hp"]), "scale": float(mt["scale"]),
		"tint": mt["tint"], "dmg_mult": 1.0, "xp_mult": 1,
		"dummy": game.map_def.get("dummy", false),
		"slam": int(mt.get("slam", 0)), "embers": int(mt.get("embers", 0)),
	}
	m["maxhp"] = roundi(int(mt["hp"]) * grown(m, "hp"))
	m["hp"] = m["maxhp"]
	if mt.has("arms"):   # T131: by its tile, so it is the same Bones each time its sector or floor is built
		m["arms"] = mt["arms"][int(game.tile_rand(p) * (mt["arms"] as Array).size())]
		m["dmg_mult"] = float(game.arms_of(m)["dmg"])
	m["dmg_mult"] = float(m["dmg_mult"]) * grown(m, "dmg")
	if elite_chance >= 0.0:
		m["elite_chance"] = elite_chance   # T66: a spawn list's own chance
	if not summoned:
		roll_elite(m, force_elite)
	game.monsters.append(m)
	return m


# T203: how many times its kind's health ("hp") or blow ("dmg") a foe has on this map: the dungeons' floors are made for four (MonsterTypes.FOR_FOUR).
# A boss stands on no other map: what its row says is what it has.
func grown(m: Dictionary, what: String) -> float:
	return 1.0 if m["boss"] else float(MonsterTypes.FOR_FOUR.get(game.map_id, {}).get(what, 1.0))


# Makes an ordinary monster an elite (see MonsterTypes.ELITE), or back to normal.
func roll_elite(m: Dictionary, force := false) -> void:
	var mt: Dictionary = MonsterTypes.TYPES[m["type"]]
	var E: Dictionary = MonsterTypes.ELITE
	var ok: bool = not m["boss"] and not m["summoned"] and not m["dummy"] and game.cheb(m["home"] - game.markers.get("S", Vector2i(-999, -999))) >= int(E["min_town"])
	var elite: bool = force or (ok and randf() < float(m.get("elite_chance", game.map_def.get("elite_chance", E["chance"]))))   # T73: a floor's own
	m["elite"] = elite
	m["maxhp"] = int(round(int(mt["hp"]) * grown(m, "hp") * (float(E["hp"]) if elite else 1.0)))
	m["hp"] = m["maxhp"]
	m["scale"] = float(mt["scale"]) * (float(E["scale"]) if elite else 1.0)
	var et: Color = Color.WHITE.lerp(E["tint"], float(E["rare_tint"])) if mt.has("elite_set") else E["tint"]   # T138: its detail shows
	m["tint"] = (mt["tint"] * et) if elite else mt["tint"]
	m["dmg_mult"] = grown(m, "dmg") * (float(E["dmg"]) if elite else 1.0) * float(game.arms_of(m).get("dmg", 1.0))
	m["xp_mult"] = int(E["xp"]) if elite else 1
	var spr: Sprite2D = m["spr"]
	spr.scale = Vector2.ONE * float(m["scale"])
	spr.modulate = m["tint"]


# The tint a monster should rest at (elite tint, boss enrage glow).
func monster_tint(m: Dictionary) -> Color:
	var own: Color = m["tint"]
	if m.get("enraged", false) and not MonsterTypes.TYPES[m["type"]].get("negative", false):
		own = own.lerp(MonsterTypes.ENRAGED["col"], float(MonsterTypes.ENRAGED["much"]))   # T196: his own colour, reddened
	return own * Color(0.7, 1.0, 0.6) if has_dot(m, "rot") else own


# A struck foe gives: pushed and tilted away from `from` (a grid place) and back, `k` how hard; a boss barely. Only its
# picture (update_monster_anim): it stays on its tile, and a wind-up under way goes on.
func give_way(m: Dictionary, from: Vector2, k := 1.0, held := true) -> void:
	if not held and m.get("flinch", false):
		return      # the crew's small push does not cut short the flinch from a blow of the hero's
	var d: Vector2 = game.grid_to_screen(m["draw"]) - game.grid_to_screen(from)
	if d.length() < 1.0:
		d = Vector2(1, 0)
	push(m, d.normalized() * k * (0.45 if m["boss"] else 1.0))
	if held and not m["biting"]:   # the crew's many small blows push but do not hold
		m["hold_t"] = game.BLOW_HOLD
		if m["alive"] and not m["boss"] and not m["appearing"] and faces(m, from) and game.sprite_meta(monster_set(m), "Hit", m["face"]) != null:
			m["flinch"] = true
			m["give_soft"] = true
			if m["anim"] == "Hit" and float(m["anim_t"]) > 0.15:   # struck again as he comes up: thrown back anew
				m["anim_t"] = 0.0


# The push itself, for a foe or one of the crew (crew.struck); `ease_push` plays it.
func push(m: Dictionary, by: Vector2) -> void:
	m["give"] = by
	m["give_t"] = 0.0
	m["flinch"] = false
	m["give_soft"] = false


# There at once, held with the blow, eased back; a killed foe stays pushed.
func ease_push(m: Dictionary, spr: Sprite2D, delta: float, alive := true) -> void:
	m["give_t"] += delta
	var back := 1.0 - smoothstep(game.BLOW_HOLD, game.GIVE_TIME, float(m["give_t"]))
	spr.position += (m["give"] as Vector2) * (game.FLINCH_PX if m["give_soft"] else game.GIVE_PX) * (back if alive else 1.0)
	spr.rotation = 0.0 if m["give_soft"] else (m["give"] as Vector2).x * game.GIVE_LEAN * back
	if back <= 0.0 and alive:
		m.erase("give")


# A foe's body draws back as it gathers and, where its claw falls short of the hero on the next tile (BITES `reach`), darts the
# rest of the way as it strikes, then settles back, its shadow with it. `f` is the frame its clip is at (-1: not striking).
# Cut short it slides back; killed, it lies where it was.
func dart(n: Dictionary, type: String, f: float, delta: float, alive := true) -> Vector2:
	var how = MonsterTypes.BITES.get(MonsterTypes.TYPES[type].get("set", "fox"))
	if how == null:
		return Vector2.ZERO
	var by: Vector2 = n.get("dart", Vector2.ZERO)
	if not alive:
		return by
	if f < 0.0:
		by = by.move_toward(Vector2.ZERO, DART_BACK * delta)
	else:
		var way := ahead(n["face"])
		var sc := float(n.get("scale", (n["spr"] as Sprite2D).scale.y))     # its own size, not the wind-up's
		var gap: float = (game.TILE_W if absf(way.x) < 0.1 or absf(way.y) < 0.1 else game.TILE_W * 0.7071) - HERO_NEAR     # a tile off on the screen, in the ground's px
		var far := clampf(gap + float(how.get("past", 0.0)) - float(how["reach"]) * sc, 0.0, DART_MOST)
		var back := float(how["gather"])
		var land := float(how["land"])
		by = way * lerpf(0.0 if how.get("keyed", false) else -DRAW_BACK * sc * smoothstep(0.0, back, f), far, smoothstep(back, land, f)) * (1.0 - smoothstep(land + 1.0, land + 8.0, f))
	n["dart"] = by
	return by


# The dark under a foe's feet. A broad, flat one (`blob`, px: the crab's shell hid the common one) has its own, which stays
# under its body wherever that goes: pushed, darting, or skidding in its Hit frames (`skid`, px back a frame).
func foot_shade(ci: CanvasItem, n: Dictionary, type: String) -> void:
	var mt: Dictionary = MonsterTypes.TYPES[type]
	var spr: Sprite2D = n["spr"]
	var sc := float(n.get("scale", spr.scale.y))
	if mt.has("blob"):
		var at := spr.position + Vector2(0, float(n.get("lift", 0.0)))
		if n["anim"] == "Hit":
			var skid: Array = mt["skid"]
			at -= ahead(n["face"]) * float(skid[mini(int(float(n["anim_t"]) * game.FLINCH_FPS), skid.size() - 1)]) * sc
		ci.draw_set_transform(at, 0.0, Vector2(1.0, 0.6))
		ci.draw_circle(Vector2.ZERO, float(mt["blob"]) * sc, Color(0, 0, 0, 0.2))
		ci.draw_circle(Vector2.ZERO, float(mt["blob"]) * 0.88 * sc, Color(0, 0, 0, 0.28))
	else:
		ci.draw_set_transform(game.grid_to_screen(n["draw"]) + n.get("dart", Vector2.ZERO), 0.0, Vector2(1.0, 0.5))
		ci.draw_circle(Vector2.ZERO, 26.0 * sc, Color(0, 0, 0, 0.35))
	ci.draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)


# One tile's way on the screen for a face ("090"), foreshortened as the ground is.
func ahead(face: String) -> Vector2:
	var a := deg_to_rad(float(face))
	return Vector2(sin(a), -cos(a) * game.TILE_H / game.TILE_W)


# Whether he has `from` before him or beside him: a flinch throws him backwards, so struck from behind he only leans.
func faces(m: Dictionary, from: Vector2) -> bool:
	var d: Vector2 = game.grid_to_screen(from) - game.grid_to_screen(m["draw"])
	return d.length() < 1.0 or d.normalized().dot(ahead(m["face"]).normalized()) > -0.2


# The set a monster draws (T138: an elite its kind's rare render, where it has one).
func monster_set(m: Dictionary) -> String:
	var mt: Dictionary = MonsterTypes.TYPES[m["type"]]
	return mt.get("elite_set", mt.get("set", "fox")) if m["elite"] else mt.get("set", "fox")


func hurt_monster(m: Dictionary, dmg: int, crit: bool, col := Color(1.0, 0.9, 0.3), pop := false, small := false) -> int:
	if not m["alive"]:
		return 0
	if float(m.get("mark_t", 0.0)) > 0.0 and not m.get("raw", false):   # Bitter Mark (T122): more from every source
		dmg = maxi(1, roundi(dmg * (1.0 + float(m["mark_more"]))))
	if float(m.get("mark_t", 0.0)) > 0.0 and game.talents.blood_tithe() and not game.hero_dead:   # T123: the marked foe's blood heals you
		tithe_acc += dmg * float(game.talents.Data.find("blood_tithe")["heal"]) * game.skills.heal_factor()
		var healed := int(tithe_acc)
		if healed > 0:
			tithe_acc -= healed
			game.hero_hp = mini(game.max_hp(), game.hero_hp + healed)
	m["hp"] -= dmg
	m["engaged"] = true
	game.add_floater(game.grid_to_screen(Vector2(m["pos"])) + Vector2(0, -float(MonsterTypes.TYPES[m["type"]].get("tall", 100.0))), "-%d%s" % [dmg, "!" if crit else ""],
		Color(1.0, 0.55, 0.2) if crit else col, pop or crit, small)
	if m["hp"] <= 0:
		kill_monster(m)
		if is_same(game.attack_target, m):
			game.attack_target = null
			game.stand_here()
	return dmg   # what was dealt (T124: the stones ride it)


# Backdraft (T123): a foe Flashfire hits is thrown a tile away from the hero (if that tile is free) and dazed.
func throw_back(m: Dictionary) -> void:
	var d: Vector2i = m["pos"] - game.player
	var to: Vector2i = m["pos"] + Vector2i(signi(d.x), signi(d.y))
	if d != Vector2i.ZERO and game.tile_free(to):
		m["pos"] = to
	m["stun_t"] = maxf(float(m.get("stun_t", 0.0)), float(game.talents.Data.find("backdraft")["stun"]))


func kill_monster(m: Dictionary, loot := true) -> void:
	var mt: Dictionary = MonsterTypes.TYPES[m["type"]]
	game.sound.play("death_" + str(mt.get("sound", m["type"])), m["pos"])     # T138: "sound" reuses another kind's
	m["alive"] = false
	game.stones.clear(m)   # T124: no chill or tint on a corpse
	if loot and not game.hero_dead:
		game.abilities.add_power(int(game.class_data()["power_max"]))
		if game.skills.knows("spoils_of_war"):   # T121: a kill heals 4% of max HP
			game.hero_hp = mini(game.max_hp(), game.hero_hp + roundi(game.max_hp() * float(game.skills.Data.find("spoils_of_war")["heal"])))
		if game.talents.creeping_blight() and has_dot(m):   # T123: what was left of its dots creeps on
			creep(m)
		game.stones.burst(m)   # T124: a scorched foe bursts
		if game.skills.knows("tithe_of_the_dead") and (m.get("dot_kill", false) or has_dot(m) or float(m.get("salt_t", 0.0)) > 0.0):
			var tod: Dictionary = game.skills.Data.find("tithe_of_the_dead")   # T121: dead under rot or the mark
			game.hero_hp = mini(game.max_hp(), game.hero_hp + roundi(game.max_hp() * float(tod["hp"])))
			game.hero_mp = mini(game.max_mp(), game.hero_mp + int(tod["mp"]))
	m["biting"] = false
	m["cast"] = null
	m["engaged"] = false
	m["respawn_t"] = respawn_secs(m)
	m["corpse_t"] = CORPSE_TIME
	if is_same(game.attack_target, m):
		game.attack_target = null
		game.stand_here()
	if loot:
		game.drop_loot(m)
		var base_xp := int(mt.get("xp", int(mt["hp"]) / 2))
		var xp_gain := maxi(1, roundi(base_xp * Inventory.xp_factor(game.inv.level, int(mt["level"]))))
		var gained: int = game.inv.add_xp(xp_gain * int(m["xp_mult"]))
		if gained > 0:
			if not game.hero_dead:      # (T204: the party won it over his body)
				game.hero_hp = game.max_hp()
				game.hero_mp = game.max_mp()
			game.show_banner("Level %d! +1 talent point" % game.inv.level)
			game.add_floater(game.grid_to_screen(Vector2(game.player)) + Vector2(0, -120), "LEVEL UP", Color(1.0, 0.85, 0.2))
			game.sound.play("level_up")
	if m["boss"]:
		game.cleared = true
		game.door_shut = game.player   # T169: the exit may open under him
		if game.map_def.has("boss_respawn"):    # T70: the kill time is saved; the chamber stays empty until it is up
			game.inv.boss_kills[game.map_id] = floor_clock()
			game.inv.save()
		game.party.boss_down()    # T201
		if mt.has("waves"):      # T209: her dead fall with her
			m.erase("coming")
			for o: Dictionary in game.monsters:
				if o["summoned"] and o["alive"]:
					kill_monster(o, false)
		game.show_banner("%s has fallen! A way out opens." % mt["name"].get_slice(",", 0))
	if loot:   # T170: after the banners above, so "Quest complete" follows them
		game.quest_event("kill", m["type"])
		if m["boss"]:
			game.quest_event("boss", m["type"])


# T70: seconds until a killed monster returns: a listed one its list's; a boss never (-1); a floor's own number
# ("floor_respawn": 180 s underground) for the rest; else its kind's.
func respawn_secs(m: Dictionary) -> float:
	var mt: Dictionary = MonsterTypes.TYPES[m["type"]]
	if m.has("area"):
		return float((m["area"] as Dictionary)["respawn"])
	if m["boss"]:
		return -1.0
	return float(game.map_def.get("floor_respawn", mt["respawn"]))


# T70: the clock the floors and boss chambers keep (real seconds; `floor_skew` moves it in tests).
func floor_clock() -> float:
	return Time.get_unix_time_from_system() + floor_skew


# T70: leaving a floor files its monsters by map id (alive or dead, time left) for FLOOR_MEMORY seconds.
func remember_floor() -> void:
	if not game.map_def.has("floor_respawn"):
		return
	var mons := {}
	# T170: what was remembered of sectors not walked into this visit still stands, its timers run on
	var old: Dictionary = floor_memory.get(game.map_id, {})
	if not old.is_empty() and floor_clock() - float(old["t"]) <= FLOOR_MEMORY:
		for tile: Vector2i in old["mons"]:
			mons[tile] = aged(old["mons"][tile], floor_clock() - float(old["t"]))
	# and those put aside with their sectors (world.gd free_sector), healed as they would come back
	for sec: Dictionary in game.world.sectors.values():
		for sp: Dictionary in sec.get("spawns", []):
			var m = sp.get("m")
			if m != null and m.has("spawn_tile") and not m["summoned"]:
				mons[m["spawn_tile"]] = aged(m, game.world.clock - float(sp["at"]))
				if m["alive"]:
					mons[m["spawn_tile"]]["hp"] = m["maxhp"]
	for m: Dictionary in game.monsters:
		if m.has("spawn_tile") and not m["summoned"]:
			mons[m["spawn_tile"]] = aged(m, 0.0)
	floor_memory[game.map_id] = {"t": floor_clock(), "mons": mons}


# T204: whether the foe that spawns at `tile` of a floor he is not on lives now, by what the floor remembers (nothing: it does).
func lives(map: String, tile: Vector2i) -> bool:
	var mem: Dictionary = floor_memory.get(map, {})
	if mem.is_empty() or not (mem["mons"] as Dictionary).has(tile):
		return true
	var away: float = floor_clock() - float(mem["t"])
	var old: Dictionary = mem["mons"][tile]
	return away > FLOOR_MEMORY or old["alive"] or float(old["respawn_t"]) <= away


# T204, a wipe: these floors are full again.
func forget(maps: Array) -> void:
	for id: String in maps:
		floor_memory.erase(id)


# A monster's state as a floor keeps it: no sprite, its timers `gone` seconds on.
func aged(m: Dictionary, gone: float) -> Dictionary:
	var c := m.duplicate()
	c.erase("spr")
	c["respawn_t"] = float(c["respawn_t"]) - gone
	c["corpse_t"] = float(c["corpse_t"]) - gone
	return c


# T70: a monster made at its spawn tile takes what the floor remembered of it (world.gd build_monsters).
func recall_monster(m: Dictionary, tile: Vector2i) -> void:
	var mem: Dictionary = floor_memory.get(game.map_id, {})
	if mem.is_empty():
		return
	var away: float = floor_clock() - float(mem["t"])
	if away > FLOOR_MEMORY:
		floor_memory.erase(game.map_id)
		return
	if not (mem["mons"] as Dictionary).has(tile):
		return
	var old: Dictionary = mem["mons"][tile]
	for k in ["elite", "maxhp", "hp", "tint", "scale", "xp_mult", "dmg_mult", "alive"]:
		m[k] = old[k]
	m["respawn_t"] = float(old["respawn_t"]) - away
	m["corpse_t"] = float(old["corpse_t"]) - away
	var spr: Sprite2D = m["spr"]
	spr.scale = Vector2.ONE * float(m["scale"])
	spr.modulate = m["tint"]


func revive_monster(m: Dictionary) -> void:
	var mt: Dictionary = MonsterTypes.TYPES[m["type"]]
	if m.has("area"):   # T66: a listed monster returns on another free tile of its area, away from the hero
		var t: Vector2i = game.world.pick_area_tile(m)
		if t == game.world.NO_SECTOR:
			m["respawn_t"] = 2.0
			return
		m["home"] = t
	m["alive"] = true
	m["homing"] = false
	m["dots"] = []
	m["mark_t"] = 0.0
	m["salt_t"] = 0.0
	game.stones.clear(m)
	m.erase("give")
	m.erase("dart")
	roll_elite(m)
	m["pos"] = m["home"]
	m["draw"] = Vector2(m["home"])
	m["biting"] = false
	m["tell_t"] = 0.0
	m["atk_t"] = 1.0
	m["appearing"] = true


# Gives up the chase: walk home and heal up. Bosses also reset their fight.
# `homing` (update_monsters) keeps it from turning back until it is within half its leash of home: re-engaged at
# once (the hero beside it, a hit, the Captain's roar), a foe past its leash healed to full every frame and could
# not be killed (builds.gd's Drowned Lord, the boss dragged across the arena by the Captain's taunt).
func disengage(m: Dictionary) -> void:
	m["engaged"] = false
	m["homing"] = true
	m["hp"] = m["maxhp"]
	if m["boss"]:
		m["cast"] = null
		m["biting"] = false
		m["cast_cd"] = BOSS_FIRST_CAST
		m["next_cast"] = "slam"
		m["called_cubs"] = false
		m["wave"] = 0
		m.erase("coming")
		m["enraged"] = false
		m["dots"] = []          # and what still ate at it: the Saltbinder's mark bit it awake again with everyone dead
		m["mark_t"] = 0.0
		m["salt_t"] = 0.0
		turn_over(m)
		(m["spr"] as Sprite2D).modulate = MonsterTypes.TYPES[m["type"]]["tint"]
		for c: Dictionary in game.monsters:
			if c["summoned"]:
				c["remove"] = true


# Starts the wind-up before a bite; the bite itself lands in resolve_tell.
func start_tell(m: Dictionary, d: Vector2i) -> void:
	var T: Dictionary = MonsterTypes.TELL
	var mt: Dictionary = MonsterTypes.TYPES[m["type"]]
	var time := float(game.arms_of(m)["tell"]) if game.arms_of(m).has("tell") else float(mt.get("tell", T["boss_time"] if m["boss"] else T["time"]))
	m["swing"] = time / (time + float(T["longer"]))   # the clip slows with it, so the blow still lands at the wind-up's end
	time += float(T["longer"])
	gather(m, time)
	m["tell_t"] = time
	m["biting"] = true
	m["bite_done"] = true   # the animation plays from the wind-up; the bite comes at its end
	m["anim_t"] = 0.0
	m["face"] = game.dir_name(Vector2i(signi(d.x), signi(d.y)))
	m["tell_for"] = time
	game.feedback.tells += 1
	show_tell(m)


# T196: the warning, at its moment of the wind-up: a warm glow over the foe's own colour that rises until the blow, and a
# little growth with it (feedback.gd). Faint for a foe whose body says it (BITES "keyed"), stronger for the rest;
# an enraged boss, red already, has his own (ENRAGED).
func show_tell(m: Dictionary) -> void:
	var T: Dictionary = MonsterTypes.TELL
	var keyed: bool = (m.get("bite", {}) as Dictionary).get("keyed", false)
	var glow: Color = MonsterTypes.TYPES[m["type"]].get("rage_glow", MonsterTypes.ENRAGED["glow"]) if m.get("enraged", false) else T["faint"] if keyed else T["strong"]
	game.feedback.tell(m["spr"], 1.0 - float(m["tell_t"]) / float(m["tell_for"]), monster_tint(m), glow, float(m["scale"]), float(T["scale"]))


# T209: Vael enraged is her own negative (negative.gdshader), turned over in `RAGE_TURN` s and back at once. Her sprite keeps the shader (`mat`), which has
# the hero's window in it (painter.gd see_past_boss).
func turn_over(m: Dictionary) -> void:
	var spr: Sprite2D = m["spr"]
	if not MonsterTypes.TYPES[m["type"]].get("negative", false) or m["enraged"] == spr.has_meta(&"mat"):
		return
	if not m["enraged"]:
		spr.remove_meta(&"mat")
		spr.material = null
		return
	var mat := ShaderMaterial.new()
	mat.shader = NegativeShader
	mat.set_shader_parameter("much", 0.0)
	spr.set_meta(&"mat", mat)
	spr.material = mat
	spr.create_tween().tween_method(func(u: float) -> void: mat.set_shader_parameter("much", u), 0.0, 1.0, RAGE_TURN)


# A blow that lands in `time` seconds: how the foe's clip is to be played for it (BITES; the Bones' by their weapon's row in ARMS).
# `cast`: a boss's slam or fall, which may have a clip of its own.
func gather(m: Dictionary, time: float, cast := false) -> void:
	var how: Dictionary = game.arms_of(m) if m.has("arms") else MonsterTypes.BITES.get(MonsterTypes.TYPES[m["type"]].get("set", "fox"), {})
	if cast:
		how = how.get("cast", how)
	if not how.has("gather"):
		m.erase("bite")
	else:
		m["bite"] = {"clip": how.get("clip", "") if cast else "", "gather": float(how["gather"]), "land": float(how["land"]), "home": float(how.get("home", 0.4)), "time": time, "keyed": how.get("keyed", false), "held": float(how.get("held", 0.0))}


# The frame of its clip a foe is at, `t` seconds after it began to gather: drawn back and held, then the strike, landing as it hurts.
func bite_frame(b: Dictionary, t: float, total: int) -> float:
	var wind: float = b["time"] - (b["land"] - b["gather"]) / game.ATTACK_FPS
	if t < wind:
		if b["held"] > 0.0:      # T209: a long one is raised at its own pace and held, never still: through its last frames and back
			var up := minf(HELD_RISE, wind * 0.7)
			var goes := roundf(maxf(1.0, (wind - up) / HELD_BEAT))
			return b["gather"] * t / up if t < up else b["gather"] - b["held"] * (0.5 - 0.5 * cos(TAU * goes * (t - up) / (wind - up)))
		if b["keyed"]:
			return b["gather"] * minf(1.0, t / (wind * GATHER_KEYED))
		var u := minf(1.0, t / (wind * GATHER))
		return b["gather"] * (1.0 - (1.0 - u) * (1.0 - u))
	if t < b["time"]:
		return b["gather"] + (t - wind) * game.ATTACK_FPS
	return b["land"] + (t - b["time"]) / b["home"] * (total - b["land"])


# How far it leans, seen from the side: back over the whole wind-up, so the held pose still loads; a little past upright as it lands.
func bite_lean(m: Dictionary) -> float:
	var b: Dictionary = m["bite"]
	if b["keyed"]:
		return 0.0
	var t: float = m["anim_t"]
	var wind: float = b["time"] - (b["land"] - b["gather"]) / game.ATTACK_FPS
	var back := smoothstep(0.0, wind, t) if t < wind else lerpf(1.0, -0.4, smoothstep(wind, b["time"], t)) if t < b["time"] else -0.4 * (1.0 - smoothstep(0.0, b["home"], t - b["time"]))
	return -ahead(m["face"]).x * DRAW_LEAN * back


func resolve_tell(m: Dictionary) -> void:
	var mt: Dictionary = MonsterTypes.TYPES[m["type"]]
	m["atk_t"] = float(mt["attack"]) * float(game.arms_of(m).get("attack", 1.0)) * (BOSS_ENRAGE_SPEED if m["enraged"] else 1.0) * game.stones.slow(m)   # T124: chill
	if m.get("aim") != null:
		game.crew.bite(m)     # a crew member took the blow (crew.gd)
		return
	if not game.hero_dead and game.cheb(game.player - m["pos"]) <= 1:
		monster_bite(m)
	elif not game.hero_dead:
		game.add_floater(game.grid_to_screen(Vector2(game.player)) + Vector2(0, -100), "miss", Color(0.7, 0.7, 0.7))


func monster_bite(m: Dictionary) -> void:
	if game.hero_dead or game.cheb(game.player - m["pos"]) > 1:
		return
	var dmg: Array = MonsterTypes.TYPES[m["type"]]["dmg"]
	var bite := int(round(randi_range(dmg[0], dmg[1]) * float(m["dmg_mult"])))
	game.damage_hero(bite, Color(1.0, 0.3, 0.3), m["draw"])
	if game.abilities.skin_active() and game.talents.thorned_skin() and m["alive"]:   # T123: half the bite back
		game.feedback.flash(m["spr"], Color(1.6, 1.6, 1.8), monster_tint(m))
		game.fx.thorns(m)   # T126
		hurt_monster(m, maxi(1, roundi(bite * float(game.talents.Data.find("thorned_skin")["back"]))), false, Color(0.75, 0.8, 0.9))
	if game.abilities.ward_active() and game.talents.burning_ward() and m["alive"]:
		var fire := int(game.hero_roll(float(game.talents.Data.find("burning_ward")["fire"]))[0])   # T123: 30% of a hit
		game.feedback.flash(m["spr"], Color(1.6, 0.8, 0.3), monster_tint(m))
		hurt_monster(m, fire, false, Color(1.0, 0.5, 0.15))


# Bitter Mark's salt (T122): a quarter of a hit a second while the mark lasts (Lingering Salt: a quarter longer,
# T181: m["salt_t"]); its blows are not marked twice.
func tick_mark(m: Dictionary, delta: float) -> void:
	var dt := clampf(float(m.get("salt_t", 0.0)), 0.0, delta)
	m["mark_t"] = float(m.get("mark_t", 0.0)) - delta
	m["salt_t"] = float(m.get("salt_t", 0.0)) - delta
	m["mark_acc"] = float(m.get("mark_acc", 0.0)) + float(m["mark_dps"]) * dt
	var whole := int(m["mark_acc"])
	m["mark_acc"] -= whole
	if whole > 0:
		m["raw"] = true
		var hers: bool = m.get("mark_by", "") != ""      # the party's Saltbinder marked it: her numbers, and no stone of the hero's rides it
		var dealt := hurt_monster(m, whole, false, game.party.NUMBERS if hers else Color(0.5, 0.75, 1.0), false, hers)
		m["salt_ride"] = int(m.get("salt_ride", 0)) + (0 if hers else dealt)
		m["raw"] = false
	m["salt_ride_t"] = float(m.get("salt_ride_t", 0.0)) + delta
	if float(m["salt_ride_t"]) >= 1.0:   # T124: the ring's stones ride the salt once a second
		m["salt_ride_t"] = 0.0
		var ride := int(m.get("salt_ride", 0))
		m["salt_ride"] = 0
		if m.get("mark_by", "") == "":
			game.stones.on_hit("bitter_mark", m, ride)


func add_dot(m: Dictionary, kind: String, total: float, secs: float) -> void:
	total *= game.stones.resist(m, kind)   # T124: the dead never poison or bleed; fire beasts scorch half
	if total <= 0.0:
		return
	if not m.has("dots"):
		m["dots"] = []
	m["dots"].append({"kind": kind, "dps": total / secs, "t": secs * game.skills.dot_factor(), "acc": 0.0})


func has_dot(m: Dictionary, kind := "") -> bool:
	for d: Dictionary in m.get("dots", []):
		if float(d["t"]) > 0.0 and (kind == "" or d["kind"] == kind):
			return true
	return false


# A dot kill is the hero's (hurt_monster -> kill_monster).
func tick_dots(m: Dictionary, delta: float) -> void:
	var dots: Array = m["dots"]
	for d: Dictionary in dots.duplicate():
		if not m["alive"]:
			break
		var dt := minf(delta, float(d["t"]))
		d["t"] = float(d["t"]) - delta
		d["acc"] = float(d["acc"]) + float(d["dps"]) * dt
		var whole := int(d["acc"])
		d["acc"] = float(d["acc"]) - whole
		if whole > 0:
			m["dot_kill"] = true    # Tithe of the Dead reads it in kill_monster (T121)
			hurt_monster(m, whole, false, DOT_COLOURS.get(d["kind"], DOT_COLOURS["rot"]))
			m["dot_kill"] = false
	if m["alive"]:
		m["dots"] = dots.filter(func(d): return float(d["t"]) > 0.0)
		m["spr"].modulate = monster_tint(m)


# Creeping Blight (T123): a foe dying under your damage over time passes what was left of it to the two nearest
# foes within 2 tiles.
func creep(m: Dictionary) -> void:
	var cb: Dictionary = game.talents.Data.find("creeping_blight")
	var near: Array = game.monsters.filter(func(o): return o["alive"] and not is_same(o, m) and game.cheb(o["pos"] - m["pos"]) <= int(cb["range"]))
	near.sort_custom(func(a, b): return game.cheb(a["pos"] - m["pos"]) < game.cheb(b["pos"] - m["pos"]))
	game.fx.creep(m, near.slice(0, int(cb["count"])))   # T126: the rot creeping on
	for o: Dictionary in near.slice(0, int(cb["count"])):
		if not o.has("dots"):
			o["dots"] = []
		for d: Dictionary in m["dots"]:
			# T181: the dead take no poison or bleed, and poison keeps to its five doses
			if float(d["t"]) > 0.0 and game.stones.resist(o, d["kind"]) > 0.0 \
					and (d["kind"] != "poison" or game.stones.doses(o) < int(game.stones.Data.STONES["toadstone"]["doses"])):
				o["dots"].append({"kind": d["kind"], "dps": d["dps"], "t": d["t"], "acc": 0.0})
		o["engaged"] = true


func update_monsters(delta: float) -> void:
	frame_t = lerpf(frame_t, delta / maxf(Engine.time_scale, 0.01), 0.05)
	game.tick_smoulders(delta)
	game.tick_strikes(delta)   # T141
	game.tick_blows(delta)
	game.stones.tick(delta)   # T124: the barrier, the leech cap
	game.world.clock += delta    # T60b: a freed sector's dead count down by it
	for m: Dictionary in game.monsters:
		var mt: Dictionary = MonsterTypes.TYPES[m["type"]]
		if not m["alive"]:
			m["corpse_t"] -= delta
			m["respawn_t"] -= delta
			if m["summoned"] or m.get("dev", false):   # dev-menu spawns (T38) never revive
				if m["corpse_t"] <= 0.0:
					m["remove"] = true
			# T181: nothing comes back within 8 tiles of the hero, it waits (a listed one picks its own tile away from him)
			elif game.map_def.get("respawns", true) and respawn_secs(m) >= 0.0 and m["respawn_t"] <= 0.0 and game.tile_free(m["home"]) \
					and (m.has("area") or game.cheb(m["home"] - game.player) > 8):
				revive_monster(m)
			if m["tell_t"] > 0.0:      # killed in the middle of it
				m["tell_t"] = 0.0
				game.feedback.tell_over(m["spr"], monster_tint(m), float(m["scale"]))
			update_monster_anim(m, delta)
			continue
		game.stones.tick_monster(m, delta)   # T124: chill and freeze clocks, the statuses' tint
		if m["dummy"]:
			update_monster_anim(m, delta)   # gym dummies only stand
			continue
		if not (m.get("dots", []) as Array).is_empty():
			tick_dots(m, delta)
			if not m["alive"]:
				continue
		if float(m.get("mark_t", 0.0)) > 0.0 or float(m.get("salt_t", 0.0)) > 0.0:
			tick_mark(m, delta)
			if not m["alive"]:
				continue
		if not m["engaged"] and game.cheb(m["pos"] - game.player) > game.AI_SLEEP:
			continue   # far away: don't think until the hero comes near
		if m.get("flinch", false) and (m["anim"] != "Hit" or float(m["anim_t"]) < FLINCH_STOP):
			m["speed"] = maxf(float(m["speed"]), (m["draw"] as Vector2).distance_to(Vector2(m["pos"])) / maxf(float(m["move_t"]), 0.1))
		else:
			m["draw"] = (m["draw"] as Vector2).move_toward(Vector2(m["pos"]), delta * float(m["speed"]))
		if m["appearing"]:
			update_monster_anim(m, delta)
			continue
		m["move_t"] -= delta
		m["atk_t"] -= delta
		if float(m.get("taunt_t", 0.0)) > 0.0:
			m["taunt_t"] -= delta
		if float(m.get("called_t", 0.0)) > 0.0:
			m["called_t"] -= delta
		if float(m.get("slow_t", 0.0)) > 0.0:
			m["slow_t"] -= delta
		var pos: Vector2i = m["pos"]
		m["aim"] = game.crew.aim_for(m)    # whoever shouted, else the nearest of the four, or a crew member in reach (crew.gd); null: the hero
		var lost: bool = game.hero_dead and m["aim"] == null     # T204: nobody left to fight (the hero dead, the party goes on)
		var at: Vector2i = game.player if m["aim"] == null else m["aim"]["pos"]
		var d: Vector2i = at - pos
		var dist: int = game.cheb(d)
		if m["tell_t"] > 0.0:
			m["tell_t"] -= delta
			if m["tell_t"] > 0.0:
				show_tell(m)
			else:
				game.feedback.tell_over(m["spr"], monster_tint(m), float(m["scale"]))
				resolve_tell(m)
			update_monster_anim(m, delta)
			continue
		if float(m.get("stun_t", 0.0)) > 0.0:
			m["stun_t"] -= delta   # stunned (a wind-up already begun finishes)
			update_monster_anim(m, delta)
			continue
		var leash := int(game.map_def.get("leash", LEASH))
		if m.get("homing", false):   # gave up the chase (disengage): home first, whoever hits it or stands by
			m["engaged"] = false
			m["taunt_t"] = 0.0
			if game.cheb(pos - m["home"]) <= leash / 2:
				m["homing"] = false
		if m["engaged"] and (lost or game.cheb(pos - m["home"]) > leash or dist > int(mt["aggro"]) + 6):
			disengage(m)
		if m["boss"] and update_boss(m, delta):
			update_monster_anim(m, delta)
			continue
		var homing: bool = m.get("homing", false)
		if not lost and dist <= 1 and not homing:
			if not m["engaged"]:
				game.sound.play("cry_" + str(mt.get("sound", m["type"])), pos)
			m["engaged"] = true
			if m["atk_t"] <= 0.0 and not m["biting"]:
				start_tell(m, d)
		elif not m["biting"]:
			if not m["engaged"] and not game.hero_dead and not homing and dist <= int(mt["aggro"]):
				var p: Array[Vector2i] = game.path_to(pos, game.player)
				if p.size() >= 2 and p.size() - 1 <= int(mt["aggro"]) + 4:
					m["engaged"] = true
					game.sound.play("cry_" + str(mt.get("sound", m["type"])), pos)
			var goal: Vector2i = at if m["engaged"] else m["home"]
			if m["move_t"] <= 0.0 and pos != goal:
				var mv: float = float(mt["move"]) * (2.0 if float(m.get("slow_t", 0.0)) > 0.0 else 1.0) * game.stones.slow(m)   # the hands' slow; chill (T124)
				m["move_t"] = mv
				var path: Array[Vector2i] = game.path_to(pos, goal)
				if path.size() >= 2 and game.tile_free(path[1]):
					var s: Vector2i = path[1] - pos
					m["face"] = game.dir_name(s)
					m["pos"] = path[1]
					m["speed"] = 1.0 / mv
					m["move_t"] = mv * Vector2(s).length()   # a diagonal is 1.41 tiles and takes as much longer, as the hero's does
		update_monster_anim(m, delta)
	for i in range(game.monsters.size() - 1, -1, -1):
		if game.monsters[i]["remove"]:
			(game.monsters[i]["spr"] as Node).queue_free()
			if is_same(game.attack_target, game.monsters[i]):
				game.attack_target = null
			game.monsters.remove_at(i)


# Boss phases and telegraphed attacks. Returns true while the boss is busy casting.
func update_boss(m: Dictionary, delta: float) -> bool:
	if not m["engaged"]:      # (T204: the hero dead and nobody else there, it has given up already)
		return false
	var mt: Dictionary = MonsterTypes.TYPES[m["type"]]
	var frac := float(m["hp"]) / float(m["maxhp"])
	var who := str(mt["name"]).get_slice(",", 0)   # T181: each boss's own name in its lines
	if mt.has("waves"):
		if not m["called_cubs"]:      # (true: a test wants none)
			tick_waves(m, mt, frac, delta)
	elif not m["called_cubs"] and frac <= 0.5:
		m["called_cubs"] = true
		summon_cubs(m)
		game.show_banner("%s calls her cubs!" % who, true)
	if not m["enraged"] and frac <= 0.25:
		m["enraged"] = true
		(m["spr"] as Sprite2D).modulate = monster_tint(m)
		turn_over(m)
		game.show_banner("%s is enraged!" % who, true)
	if m["cast"] != null:
		var c: Dictionary = m["cast"]
		c["t"] -= delta
		if c["t"] <= 0.0:
			resolve_cast(m, c)
		return true
	m["cast_cd"] -= delta
	if m["cast_cd"] <= 0.0 and not m["biting"]:
		start_cast(m)
		return true
	return false


func start_cast(m: Dictionary) -> void:
	game.sound.play("boss_cast", m["pos"])
	var kind: String = m["next_cast"]
	var on = game.party.fight.one_of_four() if kind == "firefall" else m.get("aim")      # T202: the embers fall on one of the four
	var at: Vector2i = game.player if on == null else on["pos"]
	var centre: Vector2i = m["pos"] if kind == "slam" else at
	var radius := 2 if kind == "slam" else 1
	var tiles: Array[Vector2i] = []
	for dy in range(-radius, radius + 1):
		for dx in range(-radius, radius + 1):
			var t := centre + Vector2i(dx, dy)
			if not game.is_solid(t) and not (kind == "slam" and t == m["pos"]):
				tiles.append(t)
	m["cast"] = {"kind": kind, "tiles": tiles, "t": BOSS_CAST_TIME}
	m["biting"] = true
	m["bite_done"] = true  # play the attack animation without an extra bite
	m["swing"] = 1.0
	m["anim_t"] = 0.0
	gather(m, BOSS_CAST_TIME, true)
	m["bite"]["home"] = 16.0 / game.ATTACK_FPS   # slow to rise from it
	m["next_cast"] = "firefall" if kind == "slam" else "slam"
	m["cast_cd"] = BOSS_CAST_GAP_ENRAGED if m["enraged"] else BOSS_CAST_GAP
	var d: Vector2i = at - m["pos"]
	if d != Vector2i.ZERO:
		m["face"] = game.dir_name(Vector2i(signi(d.x), signi(d.y)))
	game.party.fight.on_cast(m)
	var mt: Dictionary = MonsterTypes.TYPES[m["type"]]
	var said := "%s rears up — get clear!" % str(mt["name"]).get_slice(",", 0) if kind == "slam" else "Embers rain down — move!"
	game.show_banner((mt.get("says", {}) as Dictionary).get(kind, said), true)


func resolve_cast(m: Dictionary, c: Dictionary) -> void:
	m["cast"] = null
	var tiles: Array[Vector2i] = c["tiles"]
	game.flashes.append({"tiles": tiles, "age": 0.0})
	var dmg: int = m["slam"] if c["kind"] == "slam" else m["embers"]
	if game.player in tiles:
		game.damage_hero(dmg, MonsterTypes.TYPES[m["type"]].get("burn", Color(1.0, 0.55, 0.1)), m["draw"])
	for w: Dictionary in game.run_back.standing():      # T202: and whoever of the party stands there
		if w["npc"]["pos"] in tiles:
			game.crew.hurt(w["npc"], dmg, m["draw"], true)
	for n: Dictionary in game.crew.list.duplicate():      # T203: and the Captain and his sailors, who stood in it unhurt: he alone beat both bosses
		if game.crew.is_his(n) and n["pos"] in tiles:
			game.crew.hurt(n, dmg, m["draw"], true)


# T209: a boss's waves (MonsterTypes.WAVES): the next one is called when it is weak enough and the last has all climbed out.
func tick_waves(m: Dictionary, mt: Dictionary, frac: float, delta: float) -> void:
	var i: int = m.get("wave", 0)
	if not m.has("coming"):
		if i >= (mt["waves"] as Array).size() or frac > float(mt["waves"][i][0]):
			return
		var kind: String = mt["waves"][i][1]
		m["wave"] = i + 1
		m["coming"] = {"kind": kind, "left": int(MonsterTypes.WAVES[kind]["count"]), "t": 0.0}
		game.show_banner(mt["says"][kind], true)
	var c: Dictionary = m["coming"]
	c["t"] -= delta
	if c["t"] > 0.0:
		return
	var W: Dictionary = MonsterTypes.WAVES[c["kind"]]
	if standing(W["type"]) >= room_for(W):
		return
	c["t"] = float(W["every"])
	var at := risen_tile(m, int(c["left"]) if W.get("elite", false) else 0)
	if at == m["pos"]:      # no room: the next moment
		return
	var one := spawn_monster(W["type"], at, true, true)
	if W.get("elite", false):
		roll_elite(one, true)
	one["engaged"] = true
	one["face"] = game.dir_name(Vector2i(signi(game.player.x - at.x), signi(game.player.y - at.y)))
	climb_out(one)
	c["left"] -= 1
	if c["left"] <= 0:
		m.erase("coming")


# How many of a wave may stand at once, by how many pictures a second the phone draws.
func room_for(W: Dictionary) -> int:
	return roundi(clampf(remap(1.0 / frame_t, MonsterTypes.SLOW_FPS, MonsterTypes.FULL_FPS, float(W["least"]), float(W["most"])), float(W["least"]), float(W["most"])))


func standing(type_id: String) -> int:
	var n := 0
	for o: Dictionary in game.monsters:
		if o["type"] == type_id and o["alive"]:
			n += 1
	return n


# Where one of them climbs out: her guard (`flank` 1 or 2) to her left and right, the many all over the room, nobody right beside the hero. Her own tile: nowhere.
func risen_tile(boss: Dictionary, flank: int) -> Vector2i:
	var from: Vector2i = boss["pos"]
	if flank > 0:
		for off: Vector2i in [Vector2i(2, -2), Vector2i(1, -2), Vector2i(2, -1)]:
			var t := from + (off if flank == 1 else -off)
			if game.tile_free(t) and reaches(t, from):
				return t
	for tries in 40:
		var t := from + Vector2i(randi_range(-7, 7), randi_range(-7, 7))
		if game.tile_free(t) and game.cheb(t - game.player) >= 2 and reaches(t, from):
			return t
	return from


# In the same room, whoever stands between (with the party close round her a way past everybody was not to be found, and nobody came).
func reaches(t: Vector2i, to: Vector2i) -> bool:
	return not game.astar.get_id_path(t, to).is_empty()


# T209: her dead climb out of the black water, as the Captain's drowned do, and strike once they are out.
func climb_out(m: Dictionary) -> void:
	game.fx.rise(m, false, false)
	m["atk_t"] = RISEN
	m["move_t"] = RISEN


func summon_cubs(boss: Dictionary) -> void:
	var placed := 0
	for r in range(2, 4):
		for dy in range(-r, r + 1):
			for dx in range(-r, r + 1):
				if placed >= 3 or maxi(absi(dx), absi(dy)) != r:
					continue
				var t: Vector2i = boss["pos"] + Vector2i(dx, dy)
				if (dx + dy) % 2 == 0 and game.tile_free(t):
					var cub := spawn_monster("cub", t, true, true)
					cub["engaged"] = true
					placed += 1


func update_monster_anim(m: Dictionary, delta: float) -> void:
	var spr: Sprite2D = m["spr"]
	var a := "Idle"
	var loop := true
	var fps: float = game.IDLE_FPS
	var mt: Dictionary = MonsterTypes.TYPES[m["type"]]
	var going: bool = not mt.get("glides", false) and (m["draw"] as Vector2).distance_to(Vector2(m["pos"])) > 0.05
	if not m["alive"]:
		a = "Death"
		loop = false
		fps = game.DEATH_FPS
		if m.get("give_t", 1.0) == 0.0:   # killed by the blow itself: the whole push
			m["give_soft"] = false
	elif m["appearing"]:
		a = "Appear"
		loop = false
		fps = game.APPEAR_FPS
	elif m["biting"]:
		a = "Attack"
		loop = false
		fps = game.ATTACK_FPS * float(game.arms_of(m).get("swing", 1.0)) * float(m.get("swing", 1.0))
	elif m.get("flinch", false) and not (going and m["anim"] == "Hit" and float(m["anim_t"]) >= FLINCH_STOP):
		a = "Hit"
		loop = false
		fps = game.FLINCH_FPS
	elif going:
		a = "Run"
		fps = game.RUN_FPS
		m["flinch"] = false
	fps *= float((mt.get("pace", {}) as Dictionary).get(a, 1.0))
	if a != m["anim"]:
		m["anim"] = a
		m["anim_t"] = 0.0
	var held := minf(float(m.get("hold_t", 0.0)), delta) if a != "Death" and a != "Attack" else 0.0   # still on a blow
	if held > 0.0:
		m["hold_t"] -= held
	m["anim_t"] += delta - held
	var set_id := monster_set(m)
	if a == "Appear" and game.get_tex(set_id, "Appear", m["face"]) == null:
		m["appearing"] = false   # sets without a rise-from-the-ground animation just pop in
		a = "Idle"
		m["anim"] = a
	var clip: String = game.arms_of(m).get("clip", a) if a == "Attack" else a   # T131: the greatsword's own swing
	var at: float = m["anim_t"]
	var own_cast: bool = a == "Attack" and m.has("bite") and m["bite"]["clip"] != ""      # T209: both arms raised, where she stands
	if own_cast:
		clip = m["bite"]["clip"]
	if a == "Attack" and m.has("bite"):
		var meta = game.sprite_meta(set_id, clip, m["face"])
		at = (bite_frame(m["bite"], at, meta[2] if meta != null else 16) + 0.001) / fps
	var prog: float = game.show_frame(spr, set_id, clip, m["face"], at, fps, loop)
	if m.has("arms"):
		game.show_arms(spr, m["arms"], m["tint"], clip, m["face"], at, fps, loop)
	if a == "Appear" and prog >= 1.0:
		m["appearing"] = false
	if a == "Hit" and prog >= 1.0:
		m["flinch"] = false
	if a == "Attack":
		m["flinch"] = false
		if not m["bite_done"] and prog >= 0.5:
			m["bite_done"] = true
			monster_bite(m)
		if prog >= 1.0:
			m["biting"] = false
	spr.position = game.grid_to_screen(m["draw"]) + Vector2(0, game.GROUND_DROP) + dart(m, m["type"], at * fps if a == "Attack" and not own_cast else -1.0, delta, m["alive"])
	spr.rotation = bite_lean(m) if a == "Attack" and m.has("bite") else 0.0
	if m.has("give"):   # give_way
		ease_push(m, spr, delta, m["alive"])
	if not m["alive"] and m["corpse_t"] <= 0.0:
		spr.visible = false
