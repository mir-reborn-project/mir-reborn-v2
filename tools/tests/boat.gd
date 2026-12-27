# T100c: the boat out to the island. Taps the boatman at the quay's steps, walks to him, takes the offer, lands on
# the island's jetty beside the moored rowboat, taps the boatman there and comes back to the quay.
#   godot --headless --path . --fixed-fps 60 -s tools/tests/boat.gd
extends SceneTree
var g
var t := 0.0
var step := "tap_quay"
var town: Vector2i
var quay_man
var isle_man
var fails: Array[String] = []
func _initialize() -> void:
	g = load("res://main.tscn").instantiate()
	root.add_child(g)
func check(ok: bool, what: String) -> void:
	print(("ok   " if ok else "FAIL ") + what)
	if not ok:
		fails.append(what)
func finish() -> void:
	if fails.is_empty():
		print("PASS boat")
		quit(0)
	else:
		print("FAIL boat: ", ", ".join(fails))
		quit(1)
# The island's rowboat lies on open water, across the jetty: its tile is sea, its length (along y, about 5 tiles
# across the jetty's end) clear of every walkable tile, and it is the rowboat_y piece.
func check_rowboat() -> void:
	var rows: Array = g.map_def["rows"]
	var boat_tile := Vector2i(82, 80) + town
	check((rows[boat_tile.y] as String)[boat_tile.x] == "(", "the island's rowboat (rowboat_y) is at (82, 80)")
	check(g.map_def["props"]["("] == "rowboat_y", "its kind is rowboat_y, lying across the jetty")
	var dry := []
	for y in range(77, 84):
		for x in range(82, 84):
			var tl := Vector2i(x, y) + town
			if not g.astar.is_point_solid(tl) or (rows[tl.y] as String)[tl.x] not in "~(":
				dry.append(tl - town)
	check(dry.is_empty(), "the rowboat's length is over open water, no jetty or land under it (%s)" % [dry])
func tap(n) -> void:
	var p: Vector2 = g.grid_to_screen(n["draw"]) + Vector2(0, -45)
	check(is_same(g.folk.npc_at(p, "ferry"), n), "tapping %s's figure picks him" % n["name"])
	g.ferry_with = g.folk.npc_at(p, "ferry")      # (what the click handler does; the headless mouse has no position)
	g.target = n["pos"]
func _process(delta: float) -> bool:
	t += delta
	if t < 0.3:
		return false
	if t > 150:
		check(false, "finished within 150 s (stuck at step %s, hero at %s)" % [step, g.player - town])
		finish()
		return false
	match step:
		"tap_quay":
			town = preload("res://data/maps.gd").TOWN
			for n in g.npcs:
				if n["kind"] == "boatman":
					if n["pos"].x < town.x + 60:
						quay_man = n
					else:
						isle_man = n
			check(quay_man != null and isle_man != null, "a boatman at the quay and one on the island")
			if quay_man == null or isle_man == null:
				finish()
				return false
			check(quay_man["pos"] == Vector2i(37, 66) + town, "the quay's boatman stands on the steps' last tread")
			check_rowboat()
			check(not g.boat.visible, "no offer yet")
			tap(quay_man)
			step = "walk_quay"
		"walk_quay":
			if g.boat.visible:
				print("%.1f the offer opened at %s" % [t, g.player - town])
				check(g.cheb(quay_man["pos"] - g.player) <= 1, "hero is next to the boatman")
				check(g.boat.npc == quay_man, "the offer is the quay boatman's")
				check(g.boat.row(), "Row out is accepted")
				step = "out"
		"out":
			if not g.boat.crossing and g.cheb(g.player - isle_man["pos"]) <= 1:
				print("%.1f landed at %s" % [t, g.player - town])
				check(g.player != Vector2i.ZERO and not g.is_solid(g.player), "hero stands on a walkable jetty tile")
				check(g.boat.veil.color.a < 0.05, "the screen is clear again")
				check(not g.boat.visible, "the offer is closed")
				tap(isle_man)
				step = "walk_isle"
		"walk_isle":
			if g.boat.visible:
				check(g.cheb(isle_man["pos"] - g.player) <= 1, "hero is next to the island's boatman")
				check(g.boat.row(), "Row back is accepted")
				step = "back"
		"back":
			if not g.boat.crossing and g.cheb(g.player - quay_man["pos"]) <= 1:
				print("%.1f back at %s" % [t, g.player - town])
				check(not g.boat.row(), "no second crossing without an offer")
				finish()
	return false
