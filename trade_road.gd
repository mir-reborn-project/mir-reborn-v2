extends RefCounted
# T129a: who walks the trade road (data/routes.gd, on a map with "trade_road"): pairs of traders between the Harbour
# Warehouse and the rockfall pass, and two sentries of the guard yard (T129b), who walk out to the gibbet's crossroads
# and back and kill what comes near the road. Everyone goes by one timetable on world.clock, so a pair that was half-way
# up the valley when the hero went indoors is further on when he comes out (on_load). main.update_npcs draws them and
# fights for the sentries; tick() walks them after it. Beyond main's AI_SLEEP they walk on undrawn, through anything.

const Routes := preload("res://data/routes.gd")
const TRADE_EVERY := 50.0      # T183: s between pairs of traders, out and in by turns (so ~4 are on the road at once)
const TRADE_FIRST := 15.0      # s into the game the first pair sets out
const PATROL_EVERY := 180.0    # s between patrols
const PATROL_FIRST := 120.0
# T183: by night the road is the patrol's. No pair sets out after DUSK or before DAWN (daynight.time); one due in the last
# NIGHT_WAIT s of a night waits at its end and sets out at dawn (80 s: two going one way stay 20 s apart or more).
const DAWN := 0.22
const DUSK := 0.8
const NIGHT_WAIT := 80.0
const MEET := 3                # tiles: two pairs that come this near going opposite ways stop...
const MEET_STOP := 2.0         # ... this long, faces to each other
const SIDE := 0.3              # tiles each walker is drawn to his own side of the way, so two pass side by side
const APART := Vector2(0.3, -0.3)   # the second of two pedlars, as the carrier's "nudge": climbing, two were one figure
const STEP := 0.75             # s a tile, a man's walk (a villager's stroll is Chatter.STEP_TIME, 0.95)
const WALK_FPS := 12.0         # the walk clip at that pace
const LAG := 2                 # tiles the second of a pair walks behind the first
const STRAY := LAG + 1         # tiles a trader may get ahead of the other before he waits for him
const TURN_WAIT := 6.0         # s the patrol stands at the crossroads before it turns back
const FADE := 1.2              # s to come out of the warehouse, or to go in or over the pass
const REACH := 3               # tiles from the road a patrol kills at (at his post: main.SENTRY_RANGE)
const GIVE_WAY := 0.4          # s a walker waits for whoever is in his way before he goes round
const LOOK := 8                # tiles further on he may rejoin the road at
const NEAR := 16               # T129c: tiles from the road within which a beast is one of the road's
const TRADERS := ["pedlar", "carrier"]
const PAIRS := [["pedlar", "pedlar"], ["pedlar", "carrier"], ["carrier"]]     # who makes up run k (k % 3)
const BACK_RUNS := 5           # runs that can still be on the way: a walk is under 4 intervals, and they stop on it
const POST_FACES := ["135", "225"]
# The sentry's set has no walk (render_chars.py has its spec since T129b, but the figure packs wait on itch.io; it is used
# as soon as it is there): till then a guard walks as a townsman in steel blue.
const STAND_IN := {"set": "townsfolk", "tint": Color(0.58, 0.66, 0.8)}

var game
var on := false                # this map has the road
var walkers: Array = []        # the NPCs on it; each one's "road": way, i (its tile on the way), turn, hold, away, ends...
var trade: Array[Vector2i] = []
var trade_sent := {}           # Vector2i(run, m) -> true: who of which run has set out
var patrol_sent := [0, 0]


func _init(g) -> void:
	game = g


# A walk's tiles from its turning points.
static func tiles(points: Array[Vector2i]) -> Array[Vector2i]:
	var out: Array[Vector2i] = [points[0]]
	for p in points:
		while out[-1] != p:
			out.append(out[-1] + (p - out[-1]).sign())
	return out


static func back(way: Array[Vector2i]) -> Array[Vector2i]:
	var out := way.duplicate()
	out.reverse()
	return out


# The way of the patrol's m-th sentry: from his post out and back. The second turns LAG tiles short, so both turn at once.
static func beat(m: int) -> Array[Vector2i]:
	var road := tiles(Routes.PATROL)
	var out := tiles([Routes.POSTS[m], road[0]] as Array[Vector2i])
	out.append_array(road.slice(1, road.size() - m * LAG))
	var home := back(out)
	out.append_array(home.slice(1))
	return out


# T129c: is this tile by the road (a kill here counts for the captain's bounties)?
func near_road(t: Vector2i) -> bool:
	if not on:
		return false
	for p in trade:
		if game.cheb(p - t) <= NEAR:
			return true
	return false


# When the m-th patrolman set out on its latest run, by the timetable.
static func latest(clock: float, first: float, every: float, m: int) -> int:
	return floori((clock - first - m * LAG * STEP) / every)


static func since(clock: float, first: float, every: float, m: int, run: int) -> float:
	return clock - first - m * LAG * STEP - run * every


# When run k's pair leaves its end, by world.clock: its time on the timetable, the coming dawn if that falls late in a
# night, or never (INF). The hour it was due is worked back from the hour it is now.
func leaves(k: int) -> float:
	var due := TRADE_FIRST + k * TRADE_EVERY
	var hour := fposmod(game.daynight.time - (game.world.clock - due) / DayNight.DAY_SECONDS, 1.0)
	if hour >= DAWN and hour < DUSK:
		return due
	var wait := fposmod(DAWN - hour, 1.0) * DayNight.DAY_SECONDS
	return due + wait if wait <= NIGHT_WAIT else INF


# Sends everyone of the last BACK_RUNS runs who has left and was not yet sent.
func send_due() -> void:
	var clock: float = game.world.clock
	var newest := floori((clock - TRADE_FIRST) / TRADE_EVERY)
	for k in range(newest - BACK_RUNS + 1, newest + 1):
		var left := leaves(k)
		for m in PAIRS[posmod(k, PAIRS.size())].size():
			var ago: float = clock - left - m * LAG * STEP
			if ago >= 0.0 and not trade_sent.has(Vector2i(k, m)):
				trade_sent[Vector2i(k, m)] = true
				send_trader(m, k, ago)


# world.load_map_def, last: the people who should be on the road by now are put where they would have got to.
func on_load() -> void:
	walkers.clear()
	on = game.map_def.get("trade_road", false)
	if not on:
		return
	trade = tiles(Routes.TRADE)
	var clock: float = game.world.clock
	trade_sent.clear()
	send_due()
	for m in 2:
		var way := beat(m)
		var n := add("sentry", way[0], way)
		n["face"] = POST_FACES[m]
		n["road"]["turn"] = way.size() / 2
		var run := latest(clock, PATROL_FIRST, PATROL_EVERY, m)
		patrol_sent[m] = run
		set_out(n, since(clock, PATROL_FIRST, PATROL_EVERY, m, run))


func add(kind: String, at: Vector2i, way: Array[Vector2i]) -> Dictionary:
	var rng := RandomNumberGenerator.new()
	game.spawn_npc(kind, at, rng)
	var n: Dictionary = game.npcs[-1]
	n["move_t"] = 0.0          # main's update_npcs sets it when the hero talks to him: he stands that long
	n["gait"] = "Idle"
	n["road"] = {"way": way, "i": 0, "turn": -1, "hold": 0.0, "away": false, "ends": false, "alpha": 1.0,
		"side": Vector2.ZERO, "aside": Vector2.ZERO, "met": {}, "wait": 0.0, "round": [] as Array[Vector2i], "join": 0, "shadow": game.actor_shadows[-1][1]}
	walkers.append(n)
	return n


# A trader `ago` seconds into run `run` (even runs go out, odd ones come in), unless he has got there.
func send_trader(m: int, run: int, ago: float) -> void:
	var way := trade if posmod(run, 2) == 0 else back(trade)
	if ago >= (way.size() - 1) * STEP:
		return
	var n := add(PAIRS[posmod(run, PAIRS.size())][m], way[0], way)
	n["road"]["ends"] = true
	n["road"]["run"] = run
	if m == 1 and n["kind"] == "pedlar":
		n["road"]["aside"] = APART
	n["road"]["alpha"] = 0.0
	set_out(n, ago)


# Puts a walker on his way, `ago` seconds along it. One who would be back by now stays where he is.
func set_out(n: Dictionary, ago: float) -> void:
	var r: Dictionary = n["road"]
	var turn: int = r["turn"]
	var i := maxi(0, floori(ago / STEP))
	if turn >= 0 and i >= turn:
		r["hold"] = maxf(0.0, turn * STEP + TURN_WAIT - ago)
		i = maxi(turn, floori((ago - TURN_WAIT) / STEP))
	if i >= r["way"].size() - 1:
		r["hold"] = 0.0
		return
	r["i"] = i
	r["away"] = true
	if i > 0:
		r["alpha"] = 1.0
		n["pos"] = r["way"][i]
		n["draw"] = Vector2(n["pos"])
		face_along(n, r["way"][i] - r["way"][i - 1])


# main.update_npcs, once everyone has been drawn: the timetable, then each walker's next step.
func tick(delta: float) -> void:
	if not on:
		return
	var clock: float = game.world.clock
	send_due()
	for m in 2:
		var run := latest(clock, PATROL_FIRST, PATROL_EVERY, m)
		if run > patrol_sent[m]:
			patrol_sent[m] = run
			var guards := walkers.filter(func(n): return n["kind"] == "sentry")
			if not guards[m]["road"]["away"]:      # (one still out, held up on the way, misses a turn)
				set_out(guards[m], 0.0)
	meet()
	for n: Dictionary in walkers.duplicate():
		walk(n, delta)


# Two pairs going opposite ways that come within MEET tiles stop a moment, once, faces to each other.
func meet() -> void:
	for a: Dictionary in walkers:
		if not a["road"]["ends"]:
			continue
		for b: Dictionary in walkers:
			if not b["road"]["ends"] or posmod(a["road"]["run"] - b["road"]["run"], 2) == 0:
				continue
			if a["road"]["met"].has(b["road"]["run"]) or game.cheb(b["pos"] - a["pos"]) > MEET:
				continue
			greet(a, b)
			greet(b, a)


func greet(a: Dictionary, b: Dictionary) -> void:
	a["road"]["met"][b["road"]["run"]] = true
	a["road"]["hold"] = maxf(a["road"]["hold"], MEET_STOP)
	var d: Vector2i = (b["pos"] - a["pos"]).sign()
	if d != Vector2i.ZERO:
		a["face"] = game.dir_name(d)


func walk(n: Dictionary, delta: float) -> void:
	var r: Dictionary = n["road"]
	var way: Array[Vector2i] = r["way"]
	var pos: Vector2i = n["pos"]
	var near: bool = game.cheb(pos - game.player) <= game.AI_SLEEP
	if not near:               # update_npcs passed him over
		n["draw"] = (n["draw"] as Vector2).move_toward(Vector2(pos), delta * float(n["speed"]))
		n["spr"].position = game.grid_to_screen(n["draw"])
		n["spr"].visible = false
		r["shadow"].visible = false
		n["busy"] = false
	r["alpha"] = move_toward(r["alpha"], 0.0 if r["ends"] and r["i"] >= way.size() - 2 else 1.0, delta / FADE)
	n["reach"] = REACH if r["away"] else game.SENTRY_RANGE
	if n["busy"]:
		n["gait"] = "Idle"
		return
	if (n["draw"] as Vector2).distance_to(Vector2(pos)) >= 0.05:
		n["gait"] = "Run"      # between two tiles
		return
	n["gait"] = "Idle"
	if not r["away"]:
		return
	if float(n["move_t"]) > 0.0:
		n["move_t"] -= delta
		return
	if float(r["hold"]) > 0.0:
		r["hold"] -= delta
		return
	if ahead(r):
		return
	if r["i"] >= way.size() - 1 or (r["ends"] and r["i"] == way.size() - 2 and r["alpha"] <= 0.0):
		arrive(n)              # (one step short, already unseen, if the hero stands on the last tile)
		return
	if not near:
		(r["round"] as Array).clear()
	var next: Vector2i = way[r["i"] + 1] if (r["round"] as Array).is_empty() else r["round"][0]
	if near and (game.cheb(next - pos) > 1 or not open(n, next)):
		r["wait"] += delta
		if r["wait"] >= GIVE_WAY:
			r["wait"] = 0.0
			go_round(n)
		return
	r["wait"] = 0.0
	if game.cheb(next - pos) > 1:     # he fell asleep off the road, going round someone
		n["draw"] = Vector2(next)
	else:
		face_along(n, next - pos)
	n["speed"] = Vector2(next - pos).length() / STEP
	n["pos"] = next
	n["gait"] = "Run"
	if (r["round"] as Array).is_empty():
		r["i"] += 1
	else:
		(r["round"] as Array).pop_front()
		if (r["round"] as Array).is_empty():
			r["i"] = r["join"]
	if r["i"] == r["turn"] and next == way[r["turn"]]:
		r["hold"] = TURN_WAIT


func face_along(n: Dictionary, d: Vector2i) -> void:
	n["face"] = game.dir_name(d)
	n["road"]["side"] = Vector2(-d.y, d.x).normalized() * SIDE + n["road"]["aside"]


# main.tile_free, but a trader may step past one going the other way: on one road they would circle each other for ever.
func open(n: Dictionary, t: Vector2i) -> bool:
	if game.tile_free(t):
		return true
	if not n["road"]["ends"] or game.is_solid(t) or t == game.player:
		return false
	for m: Dictionary in game.monsters:
		if m["alive"] and m["pos"] == t:
			return false
	for o: Dictionary in game.npcs:
		if o["pos"] == t and not (o.has("road") and o["road"]["ends"] and posmod(o["road"]["run"] - n["road"]["run"], 2) == 1):
			return false
	return true


# The other of his pair was held up (villagers in the way, the hero talking to him) and is more than STRAY tiles back.
func ahead(r: Dictionary) -> bool:
	if r["ends"]:
		for o: Dictionary in walkers:
			if o["road"]["ends"] and o["road"]["run"] == r["run"] and int(r["i"]) - int(o["road"]["i"]) > STRAY:
				return true
	return false


# A way round whoever stands on the next tile, back to the road at the first free tile beyond (never past the turn).
func go_round(n: Dictionary) -> void:
	var r: Dictionary = n["road"]
	var way: Array[Vector2i] = r["way"]
	var last := way.size() - 1
	if int(r["turn"]) > int(r["i"]):
		last = r["turn"]
	(r["round"] as Array).clear()
	for j in range(r["i"] + 1, mini(r["i"] + LOOK, last) + 1):
		if not game.tile_free(way[j]):
			continue
		var p: Array[Vector2i] = game.path_to(n["pos"], way[j])
		if p.size() >= 2 and p[-1] == way[j] and p.size() <= j - int(r["i"]) + 6:
			r["round"] = p.slice(1)
			r["join"] = j
			return


# At his way's end: a trader is gone (into the warehouse, over the pass), a sentry is back at his post.
func arrive(n: Dictionary) -> void:
	if n["road"]["ends"]:
		walkers.erase(n)
		if is_same(game.chat_with, n):
			game.chat_with = null
		game.remove_npc(n)
		return
	n["road"]["i"] = 0
	n["road"]["away"] = false
	n["face"] = POST_FACES[Routes.POSTS.find(n["pos"])]


# main.update_npcs, before it shows the frame: the clip he should be in, in a set that has it.
func dress(n: Dictionary, a: String) -> String:
	if a == "Idle":
		a = n["gait"]
	var nt: Dictionary = game.NPC_TYPES[n["kind"]]
	var tint: Color = nt["tint"]
	n["set"] = nt["set"]
	if game.get_tex(n["set"], a, n["face"]) == null:
		n["set"] = STAND_IN["set"]
		tint = STAND_IN["tint"]
	n["spr"].modulate = Color(tint, n["road"]["alpha"])
	return a
