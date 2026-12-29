# Inn interior test: the "inn" map loads, its floor is 7 x 9 tiles, a path leads from the doorway
# to the far corner of the back room, and the doorway portal returns the hero to Saltmere in front
# of the inn door (and the door portal leads in). T89: both L-shaped townhouses are walked into and out
# of through their moved doors, and a hero on a notch tile has no slice of the house faded or in front of him. T100b: the
# lighthouse, from the boat's landing in, up its stair to the light room, down through the hatch and out. T168: a tap on a door or a room's doorway targets it.
#   godot --headless --path . --fixed-fps 60 -s tools/tests/interior.gd
extends SceneTree
const TOWN := preload("res://data/maps.gd").TOWN    # T65: Saltmere is a province; its town stands at TOWN
const Interiors := preload("res://data/interiors.gd")
var g
var t := 0.0
func _initialize() -> void:
	g = load("res://main.tscn").instantiate()
	root.add_child(g)
func _process(delta: float) -> bool:
	t += delta
	if t < 0.5:
		return false
	var door := false
	for p: Dictionary in g.portals:
		if p["to"] == "inn":
			door = true
	var outside: Vector2i = g.markers.get("K", Vector2i(-1, -1))
	g.load_map("inn", "S")
	# interior: the rows inside the ring of walls (x 1..7, y 1..9) hold no void
	var rows: Array = g.map_def["rows"]
	var size_ok: bool = rows.size() == 11 and (rows[0] as String).length() == 9
	for y in range(1, 10):
		for x in range(1, 8):
			if rows[y][x] == " ":
				size_ok = false
	var corner := Vector2i(1, 1)
	var path: PackedVector2Array = g.astar.get_point_path(g.player, corner)
	var exit_tile := Vector2i(-1, -1)
	for p: Dictionary in g.portals:
		if p["to"] == "saltmere":
			exit_tile = p["tile"]
	var path_door: PackedVector2Array = g.astar.get_point_path(corner, exit_tile) if exit_tile.x >= 0 else PackedVector2Array()
	var lit: bool = g.map_lights.size() == 3 and g.npcs.size() == 8     # Marta, the pianist and six regulars
	g.player = exit_tile
	g.check_portal()
	var back: bool = g.map_id == "saltmere" and g.player == outside and outside.x >= 0
	var ok: bool = door and size_ok and not path.is_empty() and not path_door.is_empty() and lit and back
	print("door portal: %s, floor 7x9: %s, path to corner: %d, path to doorway: %d, lights+npc: %s, back outside at %s: %s" % [door, size_ok, path.size(), path_door.size(), lit, outside, back])
	print("PASS interior" if ok else "FAIL interior")
	var all_ok := ok and template_checks()
	var doors_ok := door_walk_checks()
	print("PASS interior doors" if doors_ok else "FAIL interior doors")
	all_ok = all_ok and doors_ok
	var l_ok := l_house_checks()
	print("PASS interior L houses" if l_ok else "FAIL interior L houses")
	all_ok = all_ok and l_ok
	var tap_ok := tap_checks()
	print("PASS interior door taps" if tap_ok else "FAIL interior door taps")
	all_ok = all_ok and tap_ok
	var lamp_ok := door_lamp_checks()
	print("PASS interior door lamps" if lamp_ok else "FAIL interior door lamps")
	all_ok = all_ok and lamp_ok
	var lh_ok := lighthouse_checks()
	print("PASS interior lighthouse" if lh_ok else "FAIL interior lighthouse")
	all_ok = all_ok and lh_ok
	var solid_ok := house_checks()
	print("PASS interior solid houses" if solid_ok else "FAIL interior solid houses")
	all_ok = all_ok and solid_ok
	print("PASS interior template" if all_ok else "FAIL interior template")
	quit(0 if all_ok else 1)
	return false


# T171: no tile of any Saltmere building is walkable; every door but the island's (lighthouse_checks) is reached from the
# plaza and walks in; a save made inside a house's walls stands him beside it.
func house_checks() -> bool:
	g.load_map("saltmere", "S")
	var defs: Dictionary = g.map_def["buildings"]
	var inside: Array[Vector2i] = []
	var walkable := 0
	for y in g.map_h:
		for x in g.map_w:
			if defs.has(g.world.map_chars[y * g.map_w + x]):
				inside.append(Vector2i(x, y))
				if not g.is_solid(inside[-1]):
					walkable += 1
	print("building tiles %d, walkable %d" % [inside.size(), walkable])
	var doors: Array = g.portals.filter(func(p): return p["to"] == "inn" or (Interiors.LIST.has(p["to"]) and not Interiors.LIST[p["to"]].get("island", false)))
	var shut: Array = []
	for p: Dictionary in doors:
		g.load_map("saltmere", "S")
		var path: Array = g.path_to(g.player, p["tile"])
		var reached: bool = not path.is_empty() and path[-1] == p["tile"]
		g.player = p["tile"]
		g.check_portal()
		if not reached or g.map_id != p["to"]:
			shut.append(p["to"])
	print("doors reached from the plaza and walked in: %d of %d %s" % [doors.size() - shut.size(), doors.size(), shut])
	g.load_map("saltmere", "S")
	var house: Vector2i = Interiors.LIST["cottage_west"]["step"] + Vector2i(0, -2)
	g.inv.saved_map = "saltmere"
	g.inv.saved_tile = house
	g.resume_position()
	var beside: bool = defs.has(g.world.map_chars[house.y * g.map_w + house.x]) and not defs.has(g.world.map_chars[g.player.y * g.map_w + g.player.x]) \
		and not g.is_solid(g.player) and g.cheb(g.player - house) <= 4
	print("a save inside a house at %s wakes him at %s: %s" % [house, g.player, beside])
	return inside.size() > 0 and walkable == 0 and doors.size() > 5 and shut.is_empty() and beside


# T27: every Interiors.LIST door: Saltmere portal at its step, the map loads, floor = footprint,
# S reaches the far corner, at least 40% of the floor is free, and the exit returns the hero.
func template_checks() -> bool:
	var all_ok := true
	for id: String in Interiors.LIST:
		var e: Dictionary = Interiors.LIST[id]
		g.load_map("saltmere", "S")
		var portal := false
		for p: Dictionary in g.portals:
			if p["to"] == id and p["tile"] == e["step"]:
				portal = true
		g.load_map(id, "S")
		var w: int = e["x1"] - e["x0"] + 1
		var d: int = e["y1"] - e["y0"] + 1
		var rows: Array = g.map_def["rows"]
		var floor_ok: bool = rows.size() == d + 2 and (rows[0] as String).length() == w + 2
		var free := 0
		for y in range(1, d + 1):
			for x in range(1, w + 1):
				if rows[y][x] == " ":
					floor_ok = false
				if not g.astar.is_point_solid(Vector2i(x, y)):
					free += 1
		var far := Vector2i(1, 1)      # T100b: the back row's first free tile (the lighthouse's corner is cut, a cask beside it)
		while far.x < w and g.astar.is_point_solid(far):
			far.x += 1
		var path: PackedVector2Array = g.astar.get_point_path(g.player, far)
		var exit_tile := Vector2i(-1, -1)
		for p: Dictionary in g.portals:
			if p["to"] == "saltmere":
				exit_tile = p["tile"]
		g.player = exit_tile
		g.check_portal()
		var back: bool = g.map_id == "saltmere" and g.player == Interiors.exit_tile(id)
		var enough: bool = free * 100 >= w * d * 40
		var good: bool = portal and floor_ok and not path.is_empty() and enough and back
		print("%s: portal %s, floor %dx%d %s, path %d, free %d/%d, exit %s" % [id, portal, w, d, floor_ok, path.size(), free, w * d, back])
		all_ok = all_ok and good
	return all_ok


# T30: every door step is reachable on foot from Saltmere's start tile in at most 40 tiles.
func door_walk_checks() -> bool:
	var all_ok := true
	g.load_map("saltmere", "S")
	var start: Vector2i = g.markers["S"]
	for id: String in Interiors.LIST:
		if Interiors.LIST[id].get("island", false):     # T100b: the lighthouse is reached by boat (lighthouse_checks)
			continue
		var step: Vector2i = Interiors.LIST[id]["step"]
		var n: int = g.path_to(start, step).size()
		print("walk S -> %s step: %d tiles" % [id, n])
		all_ok = all_ok and n > 0 and n <= 40
	return all_ok


# T89: the L-shaped townhouses. In from the step in front of the moved door and out again; then the hero on every
# free tile of the notch (x0+4..x0+6, y0+4..y0+7): no slice of the house is faded, and none over him (his body
# and a slice's width) is sorted in front of him.
func l_house_checks() -> bool:
	var all_ok := true
	for id: String in ["townhouse_north", "townhouse_south"]:
		var e: Dictionary = Interiors.LIST[id]
		g.load_map("saltmere", "S")
		g.player = e["step"]
		g.check_portal()
		var inside: bool = g.map_id == id
		var exit_tile := Vector2i(-1, -1)
		for p: Dictionary in g.portals:
			if p["to"] == "saltmere":
				exit_tile = p["tile"]
		g.player = exit_tile
		g.check_portal()
		var out: bool = g.map_id == "saltmere" and g.player == Interiors.exit_tile(id)
		var x0: int = e["x0"]
		var y0: int = e["y0"]
		var house := {}
		for b: Dictionary in g.buildings:
			if b["rect"] == Rect2i(x0, y0, 7, 8):
				house = b
		var notch_ok: bool = not house.is_empty() and not (house["tiles"] as Array).is_empty()
		var tried := 0
		for y in range(y0 + 4, y0 + 8):
			for x in range(x0 + 4, x0 + 7):
				var t := Vector2i(x, y)
				if not notch_ok or g.astar.is_point_solid(t):
					continue
				tried += 1
				g.player = t
				g.draw_grid = Vector2(t)
				g.hero.position = g.grid_to_screen(Vector2(t)) + Vector2(0, 4.0)      # main.gd's GROUND_DROP
				g.painter.update_prop_fade()
				for spr: Sprite2D in house["slices"]:
					var over: bool = absf(spr.position.x - g.hero.position.x) < 8.0 + 24.0
					if g.faded.has(spr) or (over and spr.position.y >= g.hero.position.y):
						notch_ok = false
						print("  %s: slice at %s faded %s / in front of the hero at %s" % [id, spr.position, g.faded.has(spr), t])
		var good: bool = inside and out and notch_ok and tried >= 8
		print("%s: in from %s %s, out %s, notch tiles %d, none faded or in front %s" % [id, e["step"], inside, out, tried, notch_ok])
		all_ok = all_ok and good
	return all_ok


# T168: from three tiles off, a tap on the Netmender's door (40 px up its face) sends the hero to its step, and a tap on
# the room's doorway to the doorway's tile; a tap on the floor behind the doorway stays where it was tapped.
func tap_checks() -> bool:
	var e: Dictionary = Interiors.LIST["cottage_west"]
	g.load_map("saltmere", "S")
	var step: Vector2i = e["step"]
	var door := tap_from(step + Vector2i(0, 3), g.grid_to_screen(Vector2(step)) + Vector2(24, -56))
	g.load_map("cottage_west", "S")
	var exit_tile := Vector2i(-1, -1)
	for p: Dictionary in g.portals:
		if p["to"] == "saltmere":
			exit_tile = p["tile"]
	var from := exit_tile + Vector2i(0, -3)
	var doorway := tap_from(from, g.grid_to_screen(Vector2(exit_tile)) + Vector2(24, -24))
	var behind := exit_tile + Vector2i(0, -1)
	var floor_tap := tap_from(from, g.grid_to_screen(Vector2(behind)))
	print("tap on the door: %s (step %s), on the doorway: %s (%s), on the floor behind it: %s (%s)" % [door, step, doorway, exit_tile, floor_tap, behind])
	return door == step and doorway == exit_tile and floor_tap == behind


# The target a tap at the world point `at` sets (main.gd tap_world) with the hero on `tile`.
func tap_from(tile: Vector2i, at: Vector2) -> Vector2i:
	g.player = tile
	g.draw_grid = Vector2(tile)
	g.target = tile
	g.tap_world(at)
	return g.target


# T90: Saltmere has five door lamps (T116 the mill's the fourth, T129b the barracks' the fifth), each within 150 px of its house's door tile, and one lamp more, T205's candles on the salt chapel's altar; at midnight with the hero on
# Chandler's step update_lights sends a light at Chandler's lamp (within 2 px of its screen point), at noon none.
func door_lamp_checks() -> bool:
	g.load_map("saltmere", "S")
	var rows: Array = g.map_def["rows"]
	var near := 0
	var chandler := Vector2.ZERO
	var door_tile := Vector2i(-1, -1)
	var houses := 0
	var candles := 0
	for lamp: Vector2 in g.door_lamps:
		var best := 1e9
		var bt := Vector2i.ZERO
		var gate := 1e9
		for y in rows.size():
			for x in (rows[y] as String).length():
				if "xVwin".contains(rows[y][x]):
					var d: float = g.grid_to_screen(Vector2(x, y)).distance_to(lamp)
					if d < best:
						best = d
						bt = Vector2i(x, y)
				elif rows[y][x] == "d":
					gate = minf(gate, g.grid_to_screen(Vector2(x, y)).distance_to(lamp))
		if gate < best and gate <= 150.0:     # T98: a rampart gate's lantern, not a house's
			print("gate lamp at %s: %.0f px from its gate" % [lamp, gate])
			continue
		var altar: float = g.grid_to_screen(Vector2(g.markers["chapel"])).distance_to(lamp)
		if altar < best and altar <= 200.0:     # T205: the salt chapel's candles, over the altar he wakes at
			print("the chapel's candles at %s: %.0f px from where he wakes" % [lamp, altar])
			candles += 1
			continue
		houses += 1
		print("door lamp at %s: nearest door tile %s, %.0f px" % [lamp, bt, best])
		if best <= 150.0:
			near += 1
		if absi(bt.x - 8 - TOWN.x) <= 8 and absi(bt.y - 45 - TOWN.y) <= 8:
			chandler = lamp
			door_tile = bt
	var count_ok: bool = houses == 5 and near == 5 and candles == 1 and door_tile.x >= 0
	if not count_ok:
		return false
	g.daynight.paused = true
	g.player = door_tile
	g.draw_grid = Vector2(door_tile)
	g.camera.position = chandler
	g.camera.force_update_scroll()
	var found := {}
	for tm: float in [0.0, 0.5]:
		g.daynight.time = tm
		g.painter.update_lights()
		var xf: Transform2D = g.get_viewport().get_canvas_transform()
		var want: Vector2 = xf * (chandler + Vector2(0, 40))
		var hit := false
		for l: Vector4 in g.light_mat.get_shader_parameter("lights"):
			if l.z == 200.0 and Vector2(l.x, l.y).distance_to(want) <= 2.0:
				hit = true
		found[tm] = hit
	print("Chandler's lamp light at midnight: %s, at noon: %s" % [found[0.0], found[0.5]])
	return found[0.0] and not found[0.5]


# T100b: the lighthouse. Its step and the tile you leave on are walked to from where the boat lands you on the island's
# jetty (maps.gd "boatmen"); in through the door, the stair (the 3x3 structure) stands in the storey and its foot is a
# walk away; up to the light room, the lens on its middle tile, the hatch a walk away; down, beside the stair's foot
# ("Q"); out through the door to the tile in front of it, walkable.
func lighthouse_checks() -> bool:
	var e: Dictionary = Interiors.LIST["lighthouse"]
	g.load_map("saltmere", "S")
	var landing: Vector2i = Vector2i(80, 80) + TOWN
	var walk: int = g.path_to(landing, e["step"]).size()
	var walk_out: int = g.path_to(landing, Interiors.exit_tile("lighthouse")).size()
	var portal := false
	for p: Dictionary in g.portals:
		portal = portal or (p["to"] == "lighthouse" and p["tile"] == e["step"])
	g.player = e["step"]
	g.check_portal()
	var inside: bool = g.map_id == "lighthouse"
	var up := Vector2i(-1, -1)
	var door := Vector2i(-1, -1)
	for p: Dictionary in g.portals:
		if p["to"] == "lighthouse_top":
			up = p["tile"]
		elif p["to"] == "saltmere":
			door = p["tile"]
	var stair := false
	for b: Dictionary in g.buildings:
		stair = stair or b["rect"] == Rect2i(2, 2, 3, 3)
	var to_stair: int = g.path_to(g.player, up).size() if up.x >= 0 else 0
	# T182: a tap on the stair itself (its column, a man's height up) sends him to its foot
	var on_stair := tap_from(g.player, g.grid_to_screen(Vector2(3, 3)) + Vector2(0, -60))
	var on_floor := tap_from(g.player, g.grid_to_screen(Vector2(3, 6)))
	g.player = up
	g.check_portal()
	var top: bool = g.map_id == "lighthouse_top"
	var lens: bool = top and g.props_by_tile.has(Vector2i(3, 3))
	var down := Vector2i(-1, -1)
	for p: Dictionary in g.portals:
		if p["to"] == "lighthouse":
			down = p["tile"]
	var to_hatch: int = g.path_to(g.player, down).size() if down.x >= 0 else 0
	g.player = down
	g.check_portal()
	var back_down: bool = g.map_id == "lighthouse" and g.player == g.markers.get("Q", Vector2i(-2, -2))
	var to_door: int = g.path_to(g.player, door).size() if door.x >= 0 else 0
	g.player = door
	g.check_portal()
	var out: bool = g.map_id == "saltmere" and g.player == Interiors.exit_tile("lighthouse") and not g.astar.is_point_solid(g.player)
	print("lighthouse: from the landing to its step %d, to the tile out %d, portal %s, in %s, stair %s, to its foot %d, "
		% [walk, walk_out, portal, inside, stair, to_stair]
		+ "up %s, lens %s, to the hatch %d, down beside the stair %s, to the door %d, out at %s %s" % [top, lens, to_hatch,
		back_down, to_door, g.player, out])
	print("a tap on the stair: %s (foot %s), on the floor before it: %s" % [on_stair, up, on_floor])
	return on_stair == up and on_floor == Vector2i(3, 6) and walk > 0 and walk_out > 0 and portal and inside and stair and to_stair > 0 and top and lens and to_hatch > 0 \
		and back_down and to_door > 0 and out
