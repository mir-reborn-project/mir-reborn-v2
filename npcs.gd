extends RefCounted
# Everyone else on the map, split out of main.gd (2026-12-26): townsfolk and their talk, sentries, the wood's animals
# (update_wild) and how the Captain's crew walk and strike (update_thrall; what they are is crew.gd). They stay on main
# (`game.npcs`, one Dictionary each: spawn_npc lists its keys); main calls update_npcs every frame. Rows: data/npc_types.gd.

const Main := preload("res://main.gd")
const MonsterTypes := preload("res://data/monster_types.gd")
const Crew := preload("res://crew.gd")   # the Drowned Captain and his crew (owner, 2026-12-03)
const Chatter := preload("res://data/chatter.gd")

const WILD_WALK := 1.4      # T58: wild animals, tiles per second walking; running is 2.5 times that
const WILD_FLY := 5.0
const SENTRY_RANGE := 5     # tiles within which sentries strike monsters
const SENTRY_COOLDOWN := 0.9
const THRALL_SPEED := 2.9   # tiles a second: the Captain and his crew trail the hero (T139b), 0.8 of his jog
const THRALL_RUN_FPS := 19.0
var chat_quiet := 0.0       # seconds until anyone in town may speak again

var game: Main


# The one whose figure is under the screen point `p`, or null; `does`: what a tap on them does (NPC_TYPES "shop", "train", "ferry",
# "quest"), "" for those who only talk.
func npc_at(p: Vector2, does := ""):
	for n: Dictionary in game.npcs:
		if n["kind"] in Chatter.KINDS if does == "" else is_for(n, does):
			if (game.grid_to_screen(n["draw"]) + Vector2(0, -45)).distance_to(p) < 55.0:
				return n
	return null


func is_for(n: Dictionary, does: String) -> bool:
	return true if game.NPC_TYPES[n["kind"]].get(does) else false


# Whether anyone who `does` that stands within `reach` tiles of the hero.
func near(does: String, reach: int) -> bool:
	return game.npcs.any(func(n: Dictionary) -> bool: return is_for(n, does) and game.cheb(n["pos"] - game.player) <= reach)


# T182: only a figure with the greeting clip plays it (a guard's "Attack" is a blow: "beckons": false).
func beckons(n: Dictionary) -> bool:
	return game.NPC_TYPES[n["kind"]].get("beckons", true) and game.sprite_meta(n["set"], "Attack", n["face"]) != null


func spawn_npc(kind: String, p: Vector2i, rng: RandomNumberGenerator) -> void:
	var nt: Dictionary = game.NPC_TYPES[kind]
	var spr := Sprite2D.new()
	spr.visible = false
	spr.scale = Vector2.ONE * float(nt["scale"])
	var tint: Color = nt["tint"]
	if kind == "townsfolk":
		# one rendered townsperson, dyed differently per person
		tint = tint * Color(rng.randf_range(0.75, 1.15), rng.randf_range(0.75, 1.1), rng.randf_range(0.7, 1.1))
	spr.modulate = tint
	var npc_name: String = game.pick(nt["names"], rng)
	# Use the pre-rendered set if it's there, else fall back to the hero's sprites.
	var set_id: String = nt.get("set", "townsfolk")
	if kind == "townsfolk" and nt.get("women", []).has(npc_name):
		set_id = "townsfolk_f"      # T79: the Fishmonger and the Net Mender are women
	if game.get_tex(set_id, "Idle", nt.get("face", "180")) == null:
		set_id = "townsfolk"
	game.actors.add_child(spr)
	game.add_actor_shadow(spr)
	game.npcs.append({
		"kind": kind, "name": npc_name, "pos": p, "home": p, "draw": Vector2(p),
		"spr": spr, "face": nt.get("face", ["090", "135", "180", "225"][rng.randi() % 4]), "anim": "Idle",
		"anim_t": rng.randf() * 2.0, "move_t": rng.randf_range(1.0, 5.0), "path": [],
		"busy": false, "victim": null, "hit_done": false, "shot_t": 0.0, "speed": 2.0, "set": set_id,
		"greet": false, "chat_t": rng.randf_range(2.0, Chatter.GAP.y), "life": 1.0e9,
	})


# Villagers walk in twos and threes: 0-2 companions (1 on average) stand next to
# each placed villager and follow them around. Own RNG, so the map's stays stable.
func spawn_group(kind: String, t: Vector2i) -> void:
	var grng := RandomNumberGenerator.new()
	grng.seed = hash(t) + 7
	var leader: Dictionary = game.npcs[game.npcs.size() - 1]
	var roll := grng.randf()
	var extra := 0 if roll < Chatter.ALONE else (2 if roll > 1.0 - Chatter.THREES else 1)
	var spots: Array[Vector2i] = [Vector2i(1, 0), Vector2i(0, 1), Vector2i(-1, 0), Vector2i(0, -1), Vector2i(1, 1), Vector2i(-1, -1), Vector2i(1, -1), Vector2i(-1, 1)]
	for d: Vector2i in spots:
		if extra <= 0:
			break
		var q := t + d
		if q.x < 0 or q.y < 0 or q.x >= game.map_w or q.y >= game.map_h or not game.tile_free(q):
			continue
		spawn_npc(kind, q, grng)
		game.npcs[game.npcs.size() - 1]["leader"] = leader
		extra -= 1


func update_npcs(delta: float) -> void:
	chat_quiet -= delta
	game.crew.tick(delta)
	game.party.tick(delta)     # T201
	for n: Dictionary in game.npcs:
		var pos: Vector2i = n["pos"]
		if game.cheb(pos - game.player) > game.AI_SLEEP and not n["kind"] in Crew.KINDS:   # T182: the crew never sleeps
			continue
		var nt: Dictionary = game.NPC_TYPES[n["kind"]]
		if n["kind"] == "mate":      # what is left of the frame when he reaches his tile is the next step's (the hero's step_over), or he is slower than his pace
			var short := delta - (n["draw"] as Vector2).distance_to(Vector2(pos)) / maxf(0.01, float(n["speed"]))
			n["over"] = clampf(short, 0.0, game.STEP_TIME * 0.5) if n["draw"] != Vector2(pos) else 0.0
		n["draw"] = (n["draw"] as Vector2).move_toward(Vector2(pos), delta * float(n["speed"]))
		var a := "Idle"
		var fps: float = nt.get("idle_fps", game.IDLE_FPS)
		var loop := true
		talk(n, nt, delta)
		if n["kind"] in Crew.KINDS:
			n["life"] -= delta if n["kind"] != "mate" else 0.0
			if n["life"] <= 0.0 or (game.hero_dead and n["kind"] != "mate" and game.crew.whose == ""):
				remove_npc(n)
				continue
			var spr_t: Sprite2D = n["spr"]
			spr_t.modulate.a = clampf(n["life"] / 1.5, 0.0, 1.0) * 0.9 + 0.1 if n["life"] < 1.5 else 1.0
			a = "Hit" if game.crew.reels(n, delta) else update_thrall(n, delta)
			if a == "Hit":
				fps = game.FLINCH_FPS
				loop = false
			elif a == "Attack":
				fps = game.ATTACK_FPS * float(game.arms_of(n).get("swing", 1.0))
				loop = false
			elif a == "Cast":      # T202
				fps = game.CAST_FPS
				loop = false
			elif a == "Run":
				fps = game.RUN_FPS if n["kind"] == "turned" else game.hero_run_fps * float(n["speed"]) * game.STEP_TIME if n["kind"] == "mate" else THRALL_RUN_FPS
			elif a == "Leap":      # T156: T155's 8 frames over the leap's time, once
				fps = 8.0 / Crew.LEAP_TIME
				loop = false
		elif n["kind"] == "sentry":
			n["shot_t"] -= delta
			watch(n)
			if n["busy"]:
				a = "Attack"
				fps = game.ATTACK_FPS
				loop = false
		elif nt.get("wild", false):
			a = update_wild(n, delta)
			fps = float(n["w_fps"])
		elif n["greet"]:
			a = "Attack"      # the merchant's beckoning gesture
			fps = game.IDLE_FPS * 1.5
			loop = false
		elif int(nt["wander"]) > 0:
			if stroll(n, int(nt["wander"]), delta):
				a = "Run"
				fps = game.RUN_FPS * Chatter.WALK_ANIM
		if n.has("road"):     # T129a
			a = game.trade_road.dress(n, a)
			if a == "Run":
				fps = game.trade_road.WALK_FPS
		if a != n["anim"]:
			n["anim"] = a
			n["anim_t"] = 0.0
		var held := minf(float(n.get("hold_t", 0.0)), delta) if a == "Hit" else 0.0
		if held > 0.0:
			n["hold_t"] -= held
		n["anim_t"] += delta - held
		var spr: Sprite2D = n["spr"]
		var clip: String = game.arms_of(n).get("clip", a) if a == "Attack" and n["kind"] == "turned" else game.crew.hit_clip(n) if a == "Hit" else a
		var prog := game.show_frame(spr, n["set"], clip, n["face"], n["anim_t"], fps, loop)
		if n.has("arms"):
			game.show_arms(spr, n["arms"], nt["tint"], clip, n["face"], n["anim_t"], fps, loop)
		elif n.has("weapon"):     # T201
			game.show_over(spr, n["weapon"], clip, n["face"], n["anim_t"], fps, loop)
		var nudge: Vector2 = nt.get("nudge", Vector2.ZERO)
		if n.has("road"):
			nudge += n["road"]["side"]     # T183: each way its own side of the road
		if nudge != Vector2.ZERO:
			spr.offset += (game.grid_to_screen(n["draw"] + nudge) - game.grid_to_screen(n["draw"])) / spr.scale
		if n["greet"] and prog >= 1.0:
			n["greet"] = false
		if a == "Hit" and prog >= 1.0:
			n["flinch"] = false
		if n["busy"] and n["kind"] in Crew.KINDS:
			crew_blow(n, prog)
		elif n["busy"]:
			sentry_shot(n, prog)
		spr.position = game.grid_to_screen(n["draw"]) + Vector2(0, game.GROUND_DROP - float(n.get("lift", 0.0)))
		if n["kind"] in Crew.KINDS:
			spr.set_meta("lift", float(n.get("lift", 0.0)))      # T156: the crew's shadow stays on the floor
			if n.has("mtype"):
				spr.position += game.mobs.dart(n, n["mtype"], float(n["anim_t"]) * fps if a == "Attack" else -1.0, delta)
			if n.has("give"):
				game.mobs.ease_push(n, spr, delta)
	game.trade_road.tick(delta)


# Their lines (data/chatter.gd): at once when tapped, now and then as the hero passes, never two at a time.
func talk(n: Dictionary, nt: Dictionary, delta: float) -> void:
	var pos: Vector2i = n["pos"]
	if is_same(game.chat_with, n) and game.cheb(pos - game.player) <= Chatter.TALK_RANGE and game.chat_ui != null:
		# tapped: they turn to the hero and answer at once
		game.chat_with = null
		game.stand_here()
		var dh: Vector2i = game.player - pos
		if dh != Vector2i.ZERO:
			var turn := game.dir_name(Vector2i(signi(dh.x), signi(dh.y)))
			if game.get_tex(n["set"], "Idle", turn) != null:     # figures rendered one way (the tavern's) stay put
				n["face"] = turn
		(n["path"] as Array).clear()
		n["move_t"] = 3.0
		game.chat_ui.say(n["name"], Chatter.pick(n["kind"]), nt["col"], n["spr"])
		n["chat_t"] = randf_range(Chatter.GAP.x, Chatter.GAP.y)
		chat_quiet = Chatter.QUIET
	elif n["kind"] in Chatter.KINDS and game.cheb(pos - game.player) <= Chatter.RANGE:
		n["chat_t"] -= delta
		if n["chat_t"] <= 0.0 and chat_quiet <= 0.0 and game.chat_ui != null:
			game.chat_ui.say(n["name"], Chatter.pick(n["kind"]), nt["col"], n["spr"])
			n["chat_t"] = randf_range(Chatter.GAP.x, Chatter.GAP.y)
			chat_quiet = Chatter.QUIET


# A sentry picks the nearest monster in reach to strike.
func watch(n: Dictionary) -> void:
	var pos: Vector2i = n["pos"]
	if not n["busy"] and n["shot_t"] <= 0.0 and (n["draw"] as Vector2).distance_to(Vector2(pos)) < 0.05:
		var best = null
		var bd := int(n.get("reach", SENTRY_RANGE)) + 1     # T129a: a patrol's, near the road
		for m: Dictionary in game.monsters:
			if m["alive"] and not m["boss"] and not m["dummy"]:
				var d := game.cheb(m["pos"] - pos)
				if d < bd:
					bd = d
					best = m
		if best != null:
			n["busy"] = true
			n["victim"] = best
			n["hit_done"] = false
			n["anim_t"] = 0.0
			var dv: Vector2i = best["pos"] - pos
			n["face"] = game.dir_name(Vector2i(signi(dv.x), signi(dv.y)))


# A villager's walk: now and then to a tile within `r` of home, or beside the one he keeps company with. Whether he is walking.
func stroll(n: Dictionary, r: int, delta: float) -> bool:
	var pos: Vector2i = n["pos"]
	var path: Array = n["path"]
	var arrived := (n["draw"] as Vector2).distance_to(Vector2(pos)) < 0.05
	var walks := not path.is_empty()
	if walks:
		if arrived:
			var next: Vector2i = path[0]
			if game.tile_free(next):
				path.remove_at(0)
				n["face"] = game.dir_name(next - pos)
				n["speed"] = Vector2(next - pos).length() / Chatter.STEP_TIME
				n["pos"] = next
			else:
				path.clear()
	elif arrived:
		n["move_t"] -= delta
		if n["move_t"] <= 0.0:
			var goal: Vector2i = n["home"] + Vector2i(randi_range(-r, r), randi_range(-r, r))
			n["move_t"] = randf_range(Chatter.PAUSE.x, Chatter.PAUSE.y)
			var ld = n.get("leader")
			if ld != null:
				# companions drift to a spot beside their leader, soon after the leader moves
				var lg: Vector2i = ld["path"].back() if not (ld["path"] as Array).is_empty() else ld["pos"]
				goal = lg + Vector2i(randi_range(-1, 1), randi_range(-1, 1))
				n["move_t"] = randf_range(0.6, 2.0)
				if goal == lg or game.cheb(lg - pos) <= 2:
					goal = pos      # already beside them: stand and chat
			if not game.is_solid(goal):
				var p := game.path_to(pos, goal)
				if p.size() >= 2 and p.size() <= r * 3:
					n["path"] = p.slice(1)
	return walks


# The blow of the Captain, a sailor or a turned one, as its clip lands it.
func crew_blow(n: Dictionary, prog: float) -> void:
	var tv = n["victim"]
	if not n["hit_done"] and prog >= game.crew.lands(n):
		n["hit_done"] = true
		if tv != null and tv["alive"] and n["kind"] == "turned":   # T130: the monster's own blows
			game.feedback.flash(tv["spr"], Color(1.2, 1.8, 1.4), game.mobs.monster_tint(tv))
			game.mobs.give_way(tv, n["draw"], 0.5, false)
			game.mobs.hurt_monster(tv, game.crew.turned_blow(n), false, game.turned_bar)
			game.crew.on_kill(tv)
		elif tv != null and tv["alive"] and n["kind"] == "mate":     # T201: the Strike, and nothing of the hero's in it
			if tv["spr"] != null:       # (not gone with its sector)
				game.feedback.flash(tv["spr"], Color(1.5, 1.5, 1.5), game.mobs.monster_tint(tv))
				game.mobs.give_way(tv, n["draw"], 0.5, false)
				game.mobs.hurt_monster(tv, game.party.blow(n), false, game.party.NUMBERS, false, true)
		elif tv != null and tv["alive"] and game.crew.whose != "":     # the party's Saltbinder raised him: her blow, and nothing of the hero's
			if tv["spr"] != null:
				game.feedback.flash(tv["spr"], Color(1.2, 1.5, 1.35), game.mobs.monster_tint(tv))
				game.mobs.give_way(tv, n["draw"], 0.5, false)
				game.mobs.hurt_monster(tv, game.crew.her_blow(n), false, game.party.NUMBERS, false, true)
		elif tv != null and tv["alive"]:
			var r := game.hero_roll(game.talents.thrall_mult() * float(n.get("mult", 1.0)) * float(game.arms_of(n).get("dmg", 1.0)))
			game.feedback.flash(tv["spr"], Color(1.2, 1.8, 1.4), game.mobs.monster_tint(tv))
			game.mobs.give_way(tv, n["draw"], 0.5, false)
			game.stones.on_hit("bind_drowned", tv, game.mobs.hurt_monster(tv, r[0], r[1], Color(0.6, 0.95, 0.8)))   # T124: the Captain's ring
			game.crew.on_kill(tv)   # T130
	if prog >= 1.0:
		n["busy"] = false
		n["victim"] = null
		n["shot_t"] = game.crew.rest(n)


# A sentry's bolt kills outright, and leaves nothing.
func sentry_shot(n: Dictionary, prog: float) -> void:
	var v = n["victim"]
	if not n["hit_done"] and prog >= 0.5:
		n["hit_done"] = true
		if v != null and v["alive"]:
			game.bolts.append({"from": game.grid_to_screen(n["draw"]) + Vector2(0, -60), "to": game.grid_to_screen(v["draw"]) + Vector2(0, -30), "age": 0.0})
			game.add_floater(game.grid_to_screen(Vector2(v["pos"])) + Vector2(0, -100), "-%d" % int(v["hp"]), Color(0.7, 0.85, 1.0))
			v["hp"] = 0
			game.mobs.kill_monster(v, false)
	if prog >= 1.0:
		n["busy"] = false
		n["victim"] = null
		n["shot_t"] = SENTRY_COOLDOWN


# T58: places the map's "wildlife" ({kind: [tiles]}) after everything else, own RNG.
func spawn_wildlife() -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = 58
	var wl: Dictionary = game.map_def.get("wildlife", {})
	for kind: String in wl:
		for t: Vector2i in wl[kind]:
			if game.tile_free(t):
				spawn_npc(kind, t, rng)
				game.npcs[game.npcs.size() - 1]["w_t"] = rng.randf_range(0.5, 6.0)


# One step of a wild animal's thinking; returns the animation and sets n["w_fps"].
# States: idle/eat (3-8 s), walk (1-3 tiles, within 4 of home), flee (run from the hero),
# settle (4 s), home (drift back). Rooks fly their flee in a straight line, 30 px up.
func update_wild(n: Dictionary, delta: float) -> String:
	var nt: Dictionary = game.NPC_TYPES[n["kind"]]
	var pos: Vector2i = n["pos"]
	var st: String = n.get("w_state", "idle")
	var flies: bool = nt.get("flies", false)
	var arrived := (n["draw"] as Vector2).distance_to(Vector2(pos)) < 0.05
	var path: Array = n["path"]
	n["w_fps"] = game.IDLE_FPS
	var lift: float = n.get("lift", 0.0)
	var want_lift := 30.0 if st == "fly" else 0.0
	n["lift"] = move_toward(lift, want_lift, delta * 120.0)
	# alarm: the hero comes close
	var alert: int = int(nt.get("alert", 4))
	if not game.hero_dead and st != "flee" and st != "fly" and st != "settle" and game.cheb(pos - game.player) <= alert:
		var goal := wild_flee_goal(n, flies)
		if goal != pos:
			if flies:
				n["face"] = game.dir_name(Vector2i(signi(goal.x - pos.x), signi(goal.y - pos.y)))
				n["pos"] = goal
				n["speed"] = WILD_FLY
				n["w_state"] = "fly"
				return "Run"
			var p := game.path_to(pos, goal)
			if p.size() >= 2:
				n["path"] = p.slice(1)
				n["w_state"] = "flee"
				st = "flee"
				path = n["path"]
	match st:
		"fly":
			n["speed"] = WILD_FLY
			n["w_fps"] = game.RUN_FPS
			if arrived:
				n["w_state"] = "settle"
				n["w_t"] = 4.0
			return "Run"
		"flee", "walk", "home":
			var running := st == "flee"
			n["speed"] = WILD_WALK * (2.5 if running else 1.0)
			n["w_fps"] = game.RUN_FPS if running else game.RUN_FPS * 0.6
			if arrived:
				if path.is_empty():
					# a run that ended within reach of the hero (cut short, or followed): run on
					if running and not game.hero_dead and game.cheb(pos - game.player) < 6:
						var goal := wild_flee_goal(n, false)
						var pf := game.path_to(pos, goal) if goal != pos else ([] as Array[Vector2i])
						if pf.size() >= 2:
							n["path"] = pf.slice(1)
							return "Run"
					n["w_state"] = "settle" if running else "idle"
					n["w_t"] = 4.0 if running else randf_range(3.0, 8.0)
					return "Idle"
				var next: Vector2i = path[0]
				if not game.tile_free(next) and path.size() > 1:
					# another animal stepped into the way: go round it to the same end
					var pr := game.path_to(pos, path.back())
					path.clear()
					path.append_array(pr.slice(1))
					if not path.is_empty():
						next = path[0]
				if game.tile_free(next):
					path.remove_at(0)
					n["face"] = game.dir_name(next - pos)
					n["pos"] = next
				else:
					path.clear()
			return "Run" if running else "Walk"
		"settle":
			n["w_t"] -= delta
			if n["w_t"] <= 0.0:
				var h: Vector2i = n["home"]
				var p2 := game.path_to(pos, h) if game.cheb(pos - h) > 2 else ([] as Array[Vector2i])
				if p2.size() >= 2 and p2.size() <= 40:
					n["path"] = p2.slice(1)
					n["w_state"] = "home"
				else:
					n["w_state"] = "idle"
					n["w_t"] = randf_range(3.0, 8.0)
			return "Idle"
		_:   # "idle" or "eat"
			n["w_t"] = float(n.get("w_t", 1.0)) - delta
			if n["w_t"] <= 0.0:
				if randf() < 0.55:
					var r := randi_range(1, 3)
					var goal := pos + Vector2i(randi_range(-r, r), randi_range(-r, r))
					if goal != pos and game.cheb(goal - (n["home"] as Vector2i)) <= 4 and game.tile_free(goal):
						var p3 := game.path_to(pos, goal)
						if p3.size() >= 2 and p3.size() <= 6:
							n["path"] = p3.slice(1)
							n["w_state"] = "walk"
							return "Idle"
				n["w_state"] = "eat" if randf() < 0.5 else "idle"
				n["w_t"] = randf_range(3.0, 8.0)
			return "Eat" if st == "eat" else "Idle"


# A free tile 6-8 tiles from the hero for an animal to run (or fly) to; pos if none.
# One on the far side from the hero, so it never runs at or past them; a cornered animal
# (no far-side tile) takes any.
func wild_flee_goal(n: Dictionary, flies: bool) -> Vector2i:
	var pos: Vector2i = n["pos"]
	var away := Vector2(pos - game.player)
	var best := pos
	for i in 24:
		var q := pos + Vector2i(randi_range(-9, 9), randi_range(-9, 9))
		var dh := game.cheb(q - game.player)
		if dh < 6 or dh > 8 or not game.tile_free(q):
			continue
		var far_side := Vector2(q - pos).dot(away) > 0.0
		if not far_side and best != pos:
			continue      # a fallback is already found; only a far-side tile beats it
		if not flies:
			var p := game.path_to(pos, q)
			if p.size() < 2 or p.size() > 18:
				continue
		if far_side:
			return q
		best = q
	return best


# One step of a thrall's thinking: strike a monster beside it, else keep within 2 tiles of the hero.
# Returns the animation to play.
func update_thrall(n: Dictionary, delta: float) -> String:
	var pos: Vector2i = n["pos"]
	n["shot_t"] -= delta
	if n.has("leap_t"):
		return "Leap"
	var mate: bool = n["kind"] == "mate"     # T201: one of the party
	if n["busy"] and mate and game.party.fight.breaks_off(n):     # T202: off a boss's marked tiles
		n["busy"] = false
	if n["busy"] and mate and n["hit_done"] and n["victim"] != null and game.party.left(n):     # his Strike has landed and the hero is far off: he
		n["busy"] = false                                                              # runs on, and strikes again no sooner than if he had stood it out
		n["victim"] = null
		n["shot_t"] = maxf(0.0, game.crew.frames(n) / game.ATTACK_FPS - float(n["anim_t"])) + game.crew.rest(n)
	if n["busy"]:
		return n.get("clip", "Attack")
	if n.get("stays", false):     # T204: one who waits by the first stair for the hero to come (run_back.gd)
		return "Idle"
	var arrived := (n["draw"] as Vector2).distance_to(Vector2(pos)) < 0.05
	var foe = game.party.foe_for(n) if mate and arrived else null
	var does: String = game.party.fight.act(n, foe) if mate and arrived else ""     # T202: an ability, or a better place to stand
	if does == "Cast" or does == "Attack":
		return does
	if arrived and n["shot_t"] <= 0.0 and does == "":
		var best = null
		var bd := 2
		if mate:
			best = foe if foe != null and game.cheb(foe["pos"] - pos) < bd else null
		for m: Dictionary in ([] if mate else game.crew.prey()):
			if m["alive"] and not m["dummy"]:
				var d := game.cheb(m["pos"] - pos)
				if d < bd:
					bd = d
					best = m
		if best != null:
			n["busy"] = true
			n["clip"] = "Attack"
			n["victim"] = best
			n["hit_done"] = false
			n["anim_t"] = 0.0
			(n["path"] as Array).clear()
			var dv: Vector2i = best["pos"] - pos
			n["face"] = game.dir_name(Vector2i(signi(dv.x), signi(dv.y)))
			return "Attack"
	var path: Array = n["path"]
	if arrived and path.is_empty() and game.crew.is_door(pos):   # T182: he gave way onto a door's tile: off it again
		var off: Vector2i = game.crew.free_tile_near(pos, 1)
		if off != pos:
			path.append(off)
	var cap = game.crew.captain() if n["kind"] == "turned" else null
	var leash := int(game.talents.Data.find("press_gang")["leash"])
	if arrived:
		if path.is_empty() and does == "" and not (mate and float(n.get("wait_t", 0.0)) > 0.0):     # (the party waits a moment by its stair)
			var anchor: Vector2i = game.player if mate else game.crew.lord()      # the Captain keeps by the hero; his sailors go for the foes near him
			var keep := 2
			if foe != null:
				anchor = foe["pos"]
				keep = game.party.fight.keep(n, foe)
			if cap != null:           # T130: the turned go for foes within their leash of him
				anchor = cap["pos"]
				if game.cheb(pos - anchor) <= leash:
					var td := 99
					for m: Dictionary in game.monsters:
						if m["alive"] and not m["dummy"] and game.cheb(m["pos"] - cap["pos"]) <= leash + 1 and game.cheb(m["pos"] - pos) < td:
							td = game.cheb(m["pos"] - pos)
							anchor = m["pos"]
							keep = 1
			if n["kind"] == "sailor":
				var fd := 99
				for m: Dictionary in game.crew.prey():
					if m["alive"] and not m["dummy"] and game.cheb(m["pos"] - game.crew.lord()) <= game.crew.roams() and game.cheb(m["pos"] - pos) < fd:
						fd = game.cheb(m["pos"] - pos)
						anchor = m["pos"]
						keep = 1
			if mate and game.cheb(anchor - pos) > keep:
				path.assign(game.party.way(n, anchor, keep))
			elif game.cheb(anchor - pos) > keep:
				var goal := anchor
				var bd := 999
				for dy in range(-1, 2):
					for dx in range(-1, 2):
						var t := anchor + Vector2i(dx, dy)
						if (dx != 0 or dy != 0) and game.crew.may_stand(t) and game.cheb(t - pos) < bd:
							bd = game.cheb(t - pos)
							goal = t
				if goal != anchor:
					var p: Array[Vector2i] = game.crew.path_round(pos, goal)
					if p.size() >= 2 and p.size() <= 40:
						path.assign(p.slice(1))
					elif game.cheb(game.crew.lord() - pos) > 12:
						n["pos"] = goal      # lost: step out of the water beside the hero
						n["draw"] = Vector2(goal)
		if not path.is_empty():
			var next: Vector2i = path[0]
			# T130: a turned one never steps past its leash, and walks at half the monster's pace
			var strays: bool = cap != null and game.cheb(next - cap["pos"]) > leash and game.cheb(next - cap["pos"]) >= game.cheb(pos - cap["pos"])
			if game.crew.may_stand(next) and not strays and not (mate and game.party.fight.shuns(n, next)):
				path.remove_at(0)
				n["face"] = game.dir_name(next - pos)
				var pace: float = THRALL_SPEED if not mate else game.party.pace(n)
				if n.has("mtype"):
					pace = 1.0 / (float(MonsterTypes.TYPES[n["mtype"]]["move"]) * float(game.talents.Data.find("press_gang")["step"]))
				n["speed"] = pace
				n["pos"] = next
				if mate:
					n["draw"] = (n["draw"] as Vector2).move_toward(Vector2(next), float(n.get("over", 0.0)) * pace)
			else:
				path.clear()
	return "Run" if not (n["draw"] as Vector2).distance_to(Vector2(n["pos"])) < 0.05 or not path.is_empty() else "Idle"


func remove_npc(n: Dictionary) -> void:
	(n["spr"] as Node).queue_free()
	game.npcs.erase(n)
