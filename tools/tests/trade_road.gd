# T129a: the trade road (trade_road.gd, data/routes.gd): the routes are walkable and out through the rockfall's gap; a
# pair of traders walks from the warehouse to the pass and the next one comes in; the patrol leaves the north-east gate,
# turns at the gibbet and is back at its posts; a monster by the road dies to it as it passes, one further off doesn't;
# a trader goes round the hero, answers a tap, waits for the other of his pair, and is further on after the hero has
# been indoors. Steps the game by hand.
#   godot --headless --path . --fixed-fps 60 -s tools/tests/trade_road.gd
extends SceneTree
const Road := preload("res://trade_road.gd")
const Routes := preload("res://data/routes.gd")
const DT := 0.05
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
	apart()
	traders()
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
func begin(clock: float, at: Vector2i) -> void:
	g.world.clock = clock
	g.load_map("saltmere", at)
	for m: Dictionary in g.monsters:
		m["alive"] = false          # only the ones a check puts there


func step() -> void:
	g.world.clock += DT
	g.update_npcs(DT)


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


# No patrol sets out as a pair goes by the north-east gate: over the timetable's 12 minutes, 20 s apart at least.
func apart() -> void:
	var way: Array = Road.tiles(Routes.TRADE)
	var gate := way.find(Vector2i(150, 198)) * Road.STEP
	var least := 999.0
	for a in 6:
		var pass_at: float = Road.TRADE_FIRST + a * Road.TRADE_EVERY + (gate if a % 2 == 0 else (way.size() - 1) * Road.STEP - gate)
		for b in 5:
			least = minf(least, absf(Road.PATROL_FIRST + b * Road.PATROL_EVERY - pass_at))
	check(least >= 20.0, "a patrol leaves %.0f s or more from any pair at the gate" % least)


# A pair out (the hero far off, then met on the way) and the next pair in.
func traders() -> void:
	begin(0.0, Vector2i(121, 232))
	check(of("pedlar").is_empty() and of("carrier").is_empty(), "nobody on the road at the start")
	while g.world.clock < Road.TRADE_FIRST + 4.0:
		step()
	check(of("pedlar").size() == 1 and of("carrier").size() == 1, "a pedlar and a carrier have set out")
	var p: Dictionary = of("pedlar")[0]
	var c: Dictionary = of("carrier")[0]
	check(p["spr"].visible and p["set"] == "townsfolk" and p["anim"] == "Run", "the pedlar is seen walking")
	var seen := {}
	var gap := 0
	var stop: float = g.world.clock + 260.0
	while not road.walkers.filter(func(n): return n["kind"] in Road.TRADERS).is_empty() and g.world.clock < stop:
		step()
		if road.walkers.has(p):
			seen[p["pos"]] = true
			if road.walkers.has(c) and g.cheb(p["pos"] - c["pos"]) > gap:
				gap = g.cheb(p["pos"] - c["pos"])
	check(g.world.clock < stop, "both reach the pass and are gone (%.0f s after setting out)" % (g.world.clock - Road.TRADE_FIRST))
	check(seen.has(Routes.TRADE[-1]) and seen.has(Vector2i(150, 198)), "through the north-east gate, over the pass")
	check(gap <= 5, "never more than %d tiles apart" % gap)
	check(not g.npcs.has(p) and not is_instance_valid(p["spr"]) or p["spr"].is_queued_for_deletion(), "nothing of them is left")
	while g.world.clock < Road.TRADE_FIRST + Road.TRADE_EVERY + 4.0:
		step()
	check(of("pedlar").size() == 1 and of("pedlar")[0]["pos"].y < 8, "the next pair comes in over the pass")
	check(not of("pedlar")[0]["spr"].visible, "and walks on undrawn, far from the hero")


func patrol() -> void:
	begin(0.0, Vector2i(147, 200))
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
		walked = walked or of("sentry")[0]["set"] == "townsfolk" or of("sentry")[0]["anim"] == "Run"
	check(walked, "the patrol walks past")
	check(not by["alive"], "a fox 2 tiles from the road dies to it")
	check(off["alive"], "a fox 5 tiles off is let be")
	check(of("sentry")[0]["pos"].y < 176, "and it goes on up the road")


# The hero in the middle of the road: a trader goes round him, answers a tap and walks on.
func gives_way() -> void:
	begin(Road.TRADE_FIRST + 40.0, Vector2i(150, 184))
	var p: Dictionary = of("pedlar")[0]
	check(p["pos"].y > 184, "a pair is on its way to the hero (%s)" % p["pos"])
	var hit := false
	var talked := false
	while g.world.clock < Road.TRADE_FIRST + 75.0:
		step()
		hit = hit or p["pos"] == g.player
		if not talked and g.cheb(p["pos"] - g.player) <= 2:
			talked = true
			check(is_same(g.chat_npc_at(g.grid_to_screen(p["draw"]) + Vector2(0, -45)), p) or is_same(g.chat_npc_at(g.grid_to_screen(p["draw"]) + Vector2(0, -45)), of("carrier")[0]), "a tap picks a trader")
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
	for late: String in Road.TRADERS:
		begin(Road.TRADE_FIRST + 40.0, Vector2i(146, 180))
		var p: Dictionary = of("pedlar")[0]
		var c: Dictionary = of("carrier")[0]
		(p if late == "pedlar" else c)["move_t"] = 10.0
		var from: int = p["road"]["i"]
		var gap := 0
		while g.world.clock < Road.TRADE_FIRST + 65.0:
			step()
			gap = maxi(gap, g.cheb(p["pos"] - c["pos"]))
		check(gap <= 5, "the %s held up, the other waits for him (%d tiles at most)" % [late, gap])
		check(p["road"]["i"] > from + 12 and c["road"]["i"] > from + 9, "and they walk on together")


# The hero on the pass's last tile: a pair still goes over, and nobody is left there unseen.
func last_tile() -> void:
	begin(Road.TRADE_FIRST + 180.0, Routes.TRADE[-1])
	check(of("pedlar").size() == 1, "a pair is near the pass")
	while g.world.clock < Road.TRADE_FIRST + 215.0:
		step()
	check(of("pedlar").is_empty() and of("carrier").is_empty(), "both go over with the hero in the gap")


# The timetable runs while the hero is indoors.
func indoors() -> void:
	begin(Road.TRADE_FIRST + 60.0, Vector2i(121, 232))
	var before: int = of("pedlar")[0]["road"]["i"]
	g.load_map("inn", "S")
	check(road.walkers.is_empty(), "nobody walks the road indoors")
	begin(Road.TRADE_FIRST + 90.0, Vector2i(121, 232))
	var after: int = of("pedlar")[0]["road"]["i"]
	check(after == before + 40, "30 s indoors, 40 tiles on (%d to %d)" % [before, after])
	begin(Road.PATROL_FIRST + 30.0, Vector2i(121, 232))
	check(of("sentry")[0]["pos"] == Road.beat(0)[40], "the patrol's too (%s)" % of("sentry")[0]["pos"])
