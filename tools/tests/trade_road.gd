# T129a: the trade road (trade_road.gd, data/routes.gd): the routes are walkable and out through the rockfall's gap;
# T183: over an hour of the clock, by day never more than 140 tiles of road without a pair and never two pairs within 20
# going one way, none sets out by night and both ends send one at dawn; two pairs that meet stop, faces to each other; a
# reload puts everyone where they would be. A pair walks from the warehouse to the pass; the patrol leaves the north-east
# gate, turns at the gibbet and is back at its posts; a monster by the road dies to it as it passes, one further off
# doesn't; a trader goes round the hero, answers a tap, waits for the other of his pair, and is further on after the
# hero has been indoors. Steps the game by hand.
#   godot --headless --path . --fixed-fps 60 -s tools/tests/trade_road.gd
extends SceneTree
const Road := preload("res://trade_road.gd")
const Routes := preload("res://data/routes.gd")
const DT := 0.05
const DayNight := preload("res://daynight.gd")
var g
var road
var t := 0.0
var fails: Array[String] = []


func _initialize() -> void:
	g = load("res://main.tscn").instantiate()
	root.add_child(g)


func check(ok: bool, what: String) -> void:
	print(("ok   " if ok else "FAIL ") + what)
	if not ok:
		fails.append(what)


func _process(delta: float) -> bool:
	t += delta
	if t < 0.3:
		return false
	g.set_process(false)
	road = g.trade_road
	routes()
	hour()
	traders()
	looks()
	meeting()
	patrol()
	kills()
	gives_way()
	together()
	last_tile()
	indoors()
	print("PASS trade_road" if fails.is_empty() else "FAIL trade_road: " + ", ".join(fails))
	quit(0 if fails.is_empty() else 1)
	return true


# The game's clock at `clock`, the hero at `at`, the province loaded afresh.
func begin(clock: float, at: Vector2i, hour_of_day := 0.65) -> void:
	g.world.clock = clock
	g.daynight.time = hour_of_day
	g.load_map("saltmere", at)
	for m: Dictionary in g.monsters:
		m["alive"] = false          # only the ones a check puts there


func step(dt := DT) -> void:
	g.world.clock += dt
	g.daynight.advance(dt)
	g.folk.update_npcs(dt)


func of(kind: String) -> Array:
	return road.walkers.filter(func(n): return n["kind"] == kind)


func routes() -> void:
	begin(0.0, Vector2i(121, 232))
	var way: Array = Road.tiles(Routes.TRADE)
	var bad := way.filter(func(p): return g.is_solid(p))
	check(bad.is_empty(), "every tile of the trade road is walkable %s" % [bad])
	check(way[0] == Vector2i(120, 228) and way[-1].y == 0, "from the warehouse's step to the map's north edge")
	var cut := 0
	for i in range(1, way.size()):
		var d: Vector2i = way[i] - way[i - 1]
		if d.x != 0 and d.y != 0 and (g.is_solid(way[i - 1] + Vector2i(d.x, 0)) or g.is_solid(way[i - 1] + Vector2i(0, d.y))):
			cut += 1
	check(cut == 0, "no step cuts a solid corner")
	check(g.path_to(Vector2i(131, 5), Vector2i(131, 0)).size() == 6, "straight through the gap in the rockfall")
	check(way.size() > 200 and way.size() < 300, "%d tiles long" % way.size())


# The members of run k on the road, the leader first.
func run_of(k: int) -> Array:
	return road.walkers.filter(func(n): return n["road"]["ends"] and n["road"]["run"] == k)


# Each pair on the road: run -> how far its leading walker is from the warehouse, in tiles.
func pairs(length: int) -> Dictionary:
	var at := {}
	for n: Dictionary in road.walkers:
		if n["road"]["ends"] and not at.has(n["road"]["run"]):
			var i: int = n["road"]["i"]
			at[n["road"]["run"]] = i if posmod(n["road"]["run"], 2) == 0 else length - 1 - i
	return at


# An hour of the clock from a new game's morning.
func hour() -> void:
	var length: int = Road.tiles(Routes.TRADE).size()
	begin(0.0, Vector2i(121, 232), DayNight.START_TIME)
	var bare := 0
	var close := 999
	var night_sent: Array = []
	var seen := {}
	for k: int in pairs(length):
		seen[k] = true
	var since_dawn := (DayNight.START_TIME - Road.DAWN) * DayNight.DAY_SECONDS
	var at_dawn := [99, 0]        # fewest and most pairs setting out in the second after a dawn
	var dawn_runs := -1
	while g.world.clock < 3700.0:
		var before: float = g.daynight.time
		step(0.25)
		var time: float = g.daynight.time
		if before < Road.DAWN and time >= Road.DAWN:
			since_dawn = 0.0
			dawn_runs = 0
		since_dawn += 0.25
		var at := pairs(length)
		for k: int in at:
			if not seen.has(k):
				seen[k] = true
				if time < Road.DAWN or time >= Road.DUSK + 0.002:
					night_sent.append([k, time])
				if dawn_runs >= 0 and since_dawn <= 1.0:
					dawn_runs += 1
		if dawn_runs >= 0 and since_dawn > 1.0:
			at_dawn = [mini(at_dawn[0], dawn_runs), maxi(at_dawn[1], dawn_runs)]
			dawn_runs = -1
		for k: int in at:
			for j: int in at:
				if j > k and posmod(j - k, 2) == 0:
					close = mini(close, absi(at[j] - at[k]))
		# (the first 150 s after a dawn the pairs that waited for it are still walking in)
		if time >= Road.DAWN and time < Road.DUSK and since_dawn > 150.0:
			var marks: Array = at.values()
			marks.append_array([0, length - 1])
			marks.sort()
			for i in range(1, marks.size()):
				if marks[i] - marks[i - 1] > bare:
					bare = marks[i] - marks[i - 1]
	check(bare <= 140, "by day never more than 140 tiles without a pair (%d at most)" % bare)
	check(close >= 20, "never two pairs within 20 tiles going one way (%d at least)" % close)
	check(night_sent.is_empty(), "no pair sets out by night %s" % [night_sent])
	check(at_dawn[0] >= 1 and at_dawn[1] <= 2, "pairs wait at the ends for dawn %s" % [at_dawn])
	var live := pairs(length)
	var time_now: float = g.daynight.time
	begin(g.world.clock, Vector2i(121, 232), time_now)
	var again := pairs(length)
	var off := 0
	for k: int in live:
		off = maxi(off, absi(live[k] - again.get(k, 999)))
	check(live.size() >= 3 and off <= 12, "a reload puts everyone where they would be (%d pairs, %d tiles out at most)" % [live.size(), off])


# A pair out (two pedlars, met on the way), with the next one in over the pass.
func traders() -> void:
	begin(0.0, Vector2i(121, 232))
	check(run_of(0).is_empty() and pairs(Road.tiles(Routes.TRADE).size()).size() >= 2, "people on the road from the start")
	while g.world.clock < Road.TRADE_FIRST + 4.0:
		step()
	check(run_of(0).size() == 2, "a pair has set out")
	var p: Dictionary = run_of(0)[0]
	var c: Dictionary = run_of(0)[1]
	var by: float = g.world.clock + 30.0      # (he may stand just now, 8 s at the longest seen: a villager is right before him, or he waits for the other, who goes round one)
	while p["anim"] != "Run" and g.world.clock < by:
		step()
	check(p["spr"].visible and p["set"] == "pedlar" and p["anim"] == "Run", "the pedlar is seen walking")
	var seen := {}
	var gap := 0
	var stop: float = g.world.clock + 260.0
	while not run_of(0).is_empty() and g.world.clock < stop:
		step()
		if road.walkers.has(p):
			seen[p["pos"]] = true
			if road.walkers.has(c) and g.cheb(p["pos"] - c["pos"]) > gap:
				gap = g.cheb(p["pos"] - c["pos"])
	check(g.world.clock < stop, "both reach the pass and are gone (%.0f s after setting out)" % (g.world.clock - Road.TRADE_FIRST))
	check(seen.has(Routes.TRADE[-1]) and seen.has(Vector2i(150, 198)), "through the north-east gate, over the pass")
	check(gap <= 5, "never more than %d tiles apart" % gap)
	check(not g.npcs.has(p) and not is_instance_valid(p["spr"]) or p["spr"].is_queued_for_deletion(), "nothing of them is left")
	begin(Road.TRADE_FIRST + Road.TRADE_EVERY + 4.0, Vector2i(121, 232))
	check(run_of(1).size() == 2 and run_of(1)[0]["pos"].y < 8, "the next pair comes in over the pass")
	check(not run_of(1)[0]["spr"].visible, "and walks on undrawn, far from the hero")
	begin(Road.TRADE_FIRST + 2 * Road.TRADE_EVERY + 4.0, Vector2i(121, 232))
	check(run_of(2).size() == 1 and run_of(2)[0]["kind"] == "carrier", "a carrier alone")


# T184: packs on the traders' backs, the pairs told apart, the sentry's own walk: every clip there from all eight sides.
func looks() -> void:
	for id: String in ["pedlar", "carrier", "carrier_load", "sentry"]:
		var short := 0
		for a: String in ["Idle", "Run"]:
			for d in range(0, 360, 45):
				if g.get_tex(id, a, "%03d" % d) == null:
					short += 1
		check(short == 0, "%s stands and walks from all eight sides (%d missing)" % [id, short])
	begin(Road.TRADE_FIRST + 40.0, Vector2i(150, 184))
	step()
	var two := run_of(0)
	check(two[0]["set"] == "pedlar" and two[1]["set"] == "carrier_load", "two pedlars, the second in another dye under a bigger load")
	begin(Road.TRADE_FIRST + Road.TRADE_EVERY + 40.0, Vector2i(131, 60))
	step()
	check(run_of(1)[1]["set"] == "carrier", "a carrier in his hat beside a pedlar")
	begin(Road.TRADE_FIRST + 2 * Road.TRADE_EVERY + 4.0, Vector2i(121, 232))
	step()
	check(run_of(2)[0]["set"] == "carrier_load", "and the carrier who walks alone")


# Run 0 going out and run 1 coming in cross at about t = 137 s: both stop, faces to each other.
func meeting() -> void:
	var way: Array = Road.tiles(Routes.TRADE)
	begin(125.0, way[162] + Vector2i(-3, 0))
	var a: Dictionary = run_of(0)[0]
	var b: Dictionary = run_of(1)[0]
	var still := 0.0
	var longest := 0.0
	var faced := false
	while g.world.clock < 160.0:
		step()
		if a["road"]["met"].has(1) and b["road"]["met"].has(0):
			longest = maxf(longest, a["road"]["hold"])
			if a["road"]["hold"] > 0.0:
				still += DT
			if not faced and a["road"]["hold"] > 0.5 and a["gait"] == "Idle":
				faced = a["face"] == g.dir_name((b["pos"] - a["pos"]).sign())
	# (a chat on the way adds to the time he stands, so the stop itself is read off the hold set)
	check(still >= Road.MEET_STOP - 0.1 and longest <= Road.MEET_STOP, "two pairs that meet stop a moment (%.1f s)" % still)
	check(faced, "faces to each other")
	check(g.cheb(a["pos"] - b["pos"]) > Road.MEET + 4, "and go on")


func patrol() -> void:
	begin(Road.PATROL_FIRST - 20.0, Vector2i(147, 200))
	var guards := of("sentry")
	check(guards.size() == 2 and guards[0]["pos"] == Routes.POSTS[0] and guards[1]["pos"] == Routes.POSTS[1], "two sentries at their posts")
	while g.world.clock < Road.PATROL_FIRST - 1.0:
		step()
	check(guards[0]["pos"] == Routes.POSTS[0], "they stand there till the patrol is due")
	var far := [999, 999]
	var home := 0.0
	var cross: Vector2i = Routes.PATROL[-1]
	while home == 0.0 and g.world.clock < Road.PATROL_FIRST + 200.0:
		step()
		for m in 2:
			far[m] = mini(far[m], g.cheb(guards[m]["pos"] - cross))
		if g.world.clock > Road.PATROL_FIRST + 10.0 and not guards[0]["road"]["away"] and not guards[1]["road"]["away"]:
			home = g.world.clock - Road.PATROL_FIRST
	check(far[0] == 0 and far[1] <= Road.LAG, "both reach the gibbet's crossroads %s" % [far])
	check(home > 0.0 and guards[0]["pos"] == Routes.POSTS[0] and guards[1]["pos"] == Routes.POSTS[1], "and are back at their posts after %.0f s" % home)
	while g.world.clock < Road.PATROL_FIRST + Road.PATROL_EVERY + 8.0:
		step()
	check(guards[0]["road"]["away"] and guards[1]["road"]["away"], "the next patrol sets out on time")


func foe(at: Vector2i) -> Dictionary:
	check(not g.is_solid(at), "a fox can stand at %s" % at)
	return g.spawn_monster("fox", at)


# On the straight north of the guard yard (x 150), the hero looking on from the verge.
func kills() -> void:
	begin(Road.PATROL_FIRST - 0.5, Vector2i(146, 180))
	var by := foe(Vector2i(152, 184))
	var off := foe(Vector2i(155, 186))
	var walked := false
	while g.world.clock < Road.PATROL_FIRST + 25.0:
		step()
		walked = walked or (of("sentry")[0]["set"] == "sentry" and of("sentry")[0]["anim"] == "Run")
	check(walked, "the patrol walks past in the sentry's own walk")
	check(not by["alive"], "a fox 2 tiles from the road dies to it")
	check(off["alive"], "a fox 5 tiles off is let be")
	check(of("sentry")[0]["pos"].y < 176, "and it goes on up the road")


# The hero in the middle of the road: a trader goes round him, answers a tap and walks on.
func gives_way() -> void:
	begin(Road.TRADE_FIRST + 40.0, Vector2i(150, 184))
	var p: Dictionary = run_of(0)[0]
	var c: Dictionary = run_of(0)[1]
	check(p["pos"].y > 184, "a pair is on its way to the hero (%s)" % p["pos"])
	var hit := false
	var talked := false
	while g.world.clock < Road.TRADE_FIRST + 75.0:
		step()
		hit = hit or p["pos"] == g.player
		if not talked and g.cheb(p["pos"] - g.player) <= 2:
			talked = true
			check(is_same(g.folk.npc_at(g.grid_to_screen(p["draw"]) + Vector2(0, -45)), p) or is_same(g.folk.npc_at(g.grid_to_screen(p["draw"]) + Vector2(0, -45)), c), "a tap picks a trader")
			var said: int = g.chat_ui.said
			g.chat_with = p
			step()
			check(g.chat_ui.said == said + 1 and g.chat_with == null, "he answers")
			var at: Vector2i = p["pos"]
			for i in 20:
				step()
			check(p["pos"] == at, "and stands a moment")
	check(not hit and p["pos"].y < 178, "round the hero and on up the road (%s)" % p["pos"])


# One of the pair held up for 10 s, as by the hero's talk: the other waits for him, and they walk on together.
func together() -> void:
	for late: int in 2:
		begin(Road.TRADE_FIRST + 40.0, Vector2i(146, 180))
		var p: Dictionary = run_of(0)[0]
		var c: Dictionary = run_of(0)[1]
		(p if late == 0 else c)["move_t"] = 10.0
		var from: int = p["road"]["i"]
		var gap := 0
		while g.world.clock < Road.TRADE_FIRST + 65.0:
			step()
			gap = maxi(gap, g.cheb(p["pos"] - c["pos"]))
		check(gap <= 5, "walker %d held up, the other waits for him (%d tiles at most)" % [late, gap])
		check(p["road"]["i"] > from + 12 and c["road"]["i"] > from + 9, "and they walk on together")


# The hero on the pass's last tile: a pair still goes over, and nobody is left there unseen.
func last_tile() -> void:
	begin(Road.TRADE_FIRST + 180.0, Routes.TRADE[-1])
	check(run_of(0).size() == 2, "a pair is near the pass")
	while g.world.clock < Road.TRADE_FIRST + 215.0:
		step()
	check(run_of(0).is_empty(), "both go over with the hero in the gap")


# The timetable runs while the hero is indoors.
func indoors() -> void:
	begin(Road.TRADE_FIRST + 60.0, Vector2i(121, 232))
	var before: int = run_of(0)[0]["road"]["i"]
	g.load_map("inn", "S")
	check(road.walkers.is_empty(), "nobody walks the road indoors")
	begin(Road.TRADE_FIRST + 90.0, Vector2i(121, 232))
	var after: int = run_of(0)[0]["road"]["i"]
	check(after == before + 40, "30 s indoors, 40 tiles on (%d to %d)" % [before, after])
	begin(Road.PATROL_FIRST + 30.0, Vector2i(121, 232))
	check(of("sentry")[0]["pos"] == Road.beat(0)[40], "the patrol's too (%s)" % of("sentry")[0]["pos"])
