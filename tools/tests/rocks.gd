# T93b: the rock kit. Loads gym_rocks and checks: one rock structure per "rocks" table entry, each drawing its
# rock_<id> texture, and every piece of both sets used; every '#' of a footprint solid and every 's' walkable;
# each land stair climbs over its own steps from the ground in front of it to the ground above it; a hero on the
# plateau just behind a full-height face is not hidden (town_view's rule: at most 10% of his 40 x 88 px rect under
# opaque pixels of slices drawn in front of him). T93e: the tall set (tall_<id>), the step downs, crags and
# outcrops too: a hero on the tall plateau is not hidden; the step down is 4 rows deep at its tall end and 2 at its
# short end; a hero just behind the biggest crag gets the see-through window. With a display and $SHOT_DIR set it
# saves two views of the gym from the game camera by day, the tall land set with the crags above the tall shore
# set, as one sheet (rock_kit5.png, T108; rock_kit4.png at T99). T97: Saltmere's quay wall. T98: Saltmere's rampart round the town and the farm:
# every piece placed, its stake tiles solid, its gates' openings walkable and passed from outside to inside, no 'W'.
# T206: a run's two pictures alike never share a screen (1280x720), and no drawn door frame stands in a rendered gate.
# T100: the island's wooden stair, jetty and boardwalk: plank tiles walkable, from the jetty's end over the sea to the door.
# T178: the small bridges over running water: placed, walked both ways at their deck's height, a tap on a deck finds its tile.
# T105: the fields' hedges: every hedge piece placed, its hedge tiles solid, each gap walkable and passed across, no 'h'.
#   godot --headless --path . --fixed-fps 60 -s tools/tests/rocks.gd
extends SceneTree
const Props := preload("res://data/props.gd")
const LIMIT := 0.10
const VIEWS := [Vector2i(46, 23), Vector2i(43, 46)]     # the tiles the two shots centre on
const PIECES := 52                  # 22 of T93b, 18 tall, 2 step downs, 6 crags and 4 outcrops
var shots: Array[Image] = []
var g
var t := 0.0
var step := 0
var fails: Array[String] = []
var images := {}
func _initialize() -> void:
	g = load("res://main.tscn").instantiate()
	root.add_child(g)
func check(ok: bool, what: String) -> void:
	if not ok:
		print("FAIL " + what)
		fails.append(what)
func alpha_at(spr: Sprite2D, p: Vector2) -> float:
	var l: Vector2 = spr.get_global_transform().affine_inverse() * p - spr.offset
	var reg: Rect2 = spr.region_rect
	if l.x < 0.0 or l.y < 0.0 or l.x >= reg.size.x or l.y >= reg.size.y:
		return 0.0
	var path: String = spr.texture.resource_path
	if not images.has(path):
		var img := Image.load_from_file(path)
		if img == null or img.is_empty():
			img = spr.texture.get_image()
			if img.is_compressed():
				img.decompress()
		images[path] = img
	var im: Image = images[path]
	return im.get_pixel(int(reg.position.x + l.x), int(reg.position.y + l.y)).a
func covered(tile: Vector2i) -> float:
	var feet: Vector2 = g.grid_to_screen(Vector2(tile))
	var hero := Rect2(feet - Vector2(20, 88), Vector2(40, 88))
	var hit := 0
	var n := 0
	for iy in 16:
		for ix in 8:
			var p := hero.position + Vector2((ix + 0.5) * 5.0, (iy + 0.5) * 5.5)
			n += 1
			for b: Dictionary in g.buildings:
				var done := false
				for spr: Sprite2D in b["slices"]:
					if spr.position.y > feet.y and alpha_at(spr, p) > 0.5:
						hit += 1
						done = true
						break
				if done:
					break
	return hit / float(n)
func open_of(tile: Vector2i, dirs: Array, not_in: Array) -> Vector2i:
	for d: Vector2i in dirs:
		if not g.astar.is_point_solid(tile + d) and not (tile + d in not_in):
			return tile + d
	return tile + dirs[0]
# T97: the quay wall in Saltmere: every piece of the chain placed, its faces solid, the quay walkable to its edge (the
# row behind the coping), the steps walkable from the quay down to their last tread, with the water below it.
const QUAY := ["quay_end_l", "quay_steps", "quay_run4", "quay_turn", "quay_side4", "quay_end_r"]   # (T100: side2 gone)
const RAMPART := ["rampart_x2", "rampart_x4", "rampart_y2", "rampart_y4", "rampart_corner_in", "rampart_corner_out",
	"rampart_end", "rampart_gate_x", "rampart_gate_y", "rampart_ey2", "rampart_ey4", "rampart_end_e", "rampart_gate_ey"]


# T206: a run's two pictures alike never share a screen (1280x720), and no drawn door frame stands in a rendered gate.
# T100: the island's wooden stair, jetty and boardwalk: both pieces placed, every plank tile ('p') walkable, the jetty's
# end over the sea, and a way from it up the stair and along the boardwalk to the lighthouse door's step.
const HEDGE := ["hedge_x2", "hedge_x3", "hedge_x4", "hedge_y2", "hedge_y3", "hedge_y4", "hedge_end_w", "hedge_end_n",
	"hedge_end_s", "hedge_corner_ne", "hedge_corner_se", "hedge_corner_sw", "hedge_corner_nw", "hedge_gap_y"]


func check_hedges() -> void:     # T105 (with Saltmere loaded)
	var table: Dictionary = g.map_def["rocks"]
	var seen := {}
	var gaps := 0
	var solid := 0
	for at: Vector2i in table:
		var id: String = table[at]
		if not id.begins_with("hedge_"):
			continue
		seen[id] = true
		var foot: Array = Props.ANCHORS["saltmere/rockfoot_" + id]
		var w: int = foot[0]
		var mask: String = foot[2]
		var gap: Array[Vector2i] = []
		for k in mask.length():
			var tile: Vector2i = at + Vector2i(k % w, k / w)
			if mask[k] == "#":
				check(g.astar.is_point_solid(tile), "%s: hedge tile %s solid" % [id, tile])
				solid += 1
			elif mask[k] == "o":
				check(not g.astar.is_point_solid(tile), "%s: gap %s walkable" % [id, tile])
				gap.append(tile)
		if gap.size() == 2:
			gaps += 1
			var path: Array = g.astar.get_id_path(gap[0] - Vector2i(2, 0), gap[0] + Vector2i(2, 0))
			check(path.size() > 0 and path.size() <= 6 and gap[0] in path,
				"%s: across the gap at %s (%d steps)" % [id, gap[0], path.size()])
	check(seen.size() == HEDGE.size(), "the hedges' pieces all placed (%s)" % [seen.keys()])
	check(gaps == 5, "five gaps in the hedges (%d)" % gaps)
	var left := 0
	for r: String in g.map_def["rows"]:
		left += r.count("h")
	check(left == 0, "no 'h' block left in Saltmere (%d)" % left)
	print("hedges: %d pieces, %d hedge tiles, %d gaps" % [seen.size(), solid, gaps])


func check_island() -> void:     # (after check_quay, with Saltmere loaded)
	var town: Vector2i = preload("res://data/maps.gd").TOWN
	var table: Dictionary = g.map_def["rocks"]
	var planks: Array[Vector2i] = []
	var seen := {}
	for at: Vector2i in table:
		var id: String = table[at]
		if not id in ["tall_shore_jetty_y", "boardwalk_lh", "boardwalk_lh_w"]:
			continue
		seen[id] = true
		var foot: Array = Props.ANCHORS["saltmere/rockfoot_" + id]
		var w: int = foot[0]
		var mask: String = foot[2]
		for k in mask.length():
			if mask[k] == "p":
				var tile: Vector2i = at + Vector2i(k % w, k / w)
				if g.map_def["blocks"].has((g.map_def["rows"][tile.y] as String)[tile.x]):
					continue      # (a plank never opens a building's tile: the landing's corner over the tower's)
				planks.append(tile)
				check(not g.astar.is_point_solid(tile), "%s: plank tile %s walkable" % [id, tile])
	check(seen.size() == 3, "the island's stair and boardwalk placed (%s)" % [seen.keys()])
	if planks.is_empty():
		return
	var end: Vector2i = planks[0]
	for t2: Vector2i in planks:
		if t2.x > end.x:
			end = t2
	check((g.map_def["rows"][end.y] as String)[end.x] == "~", "the jetty's end %s is over the sea" % end)
	var door := Vector2i(69, 82) + town
	var path: Array = g.astar.get_id_path(end, door)
	check(path.size() > 0 and path.size() < 30, "from the jetty's end %s up the stair to the door %s (%d steps)"
		% [end - town, door - town, path.size()])
	print("island: %d plank tiles, jetty end %s to the door in %d steps" % [planks.size(), end - town, path.size()])


func check_rampart() -> void:     # T98 (after check_quay, with Saltmere loaded)
	var table: Dictionary = g.map_def["rocks"]
	var seen := {}
	var looks := {}                # T206: a run's look -> where each stands, on the screen
	var gates := 0
	var solid := 0
	for at: Vector2i in table:
		if not (table[at] as String).begins_with("rampart_"):
			continue
		var id: String = table[at].get_slice(":", 0)            # (T206: ":n" after a run says which of its looks stands here)
		seen[id] = true
		check(ResourceLoader.exists("res://tiles/saltmere/rock_%s.png" % (table[at] if ":" in table[at] else table[at] + ":0").replace(":", "_")),
			"%s has a picture" % table[at])
		var here := Vector2(at.x - at.y, at.x + at.y) * Vector2(48, 32)
		for other: Vector2 in looks.get(table[at], []):
			check(absf(here.x - other.x) > 1280 or absf(here.y - other.y) > 720, "%s at %s: its twin is on the same screen" % [table[at], at])
		looks[table[at]] = looks.get(table[at], []) + [here]
		var foot: Array = Props.ANCHORS["saltmere/rockfoot_" + id]
		var w: int = foot[0]
		var mask: String = foot[2]
		var gate: Array[Vector2i] = []
		for k in mask.length():
			var tile: Vector2i = at + Vector2i(k % w, k / w)
			if mask[k] == "#":
				check(g.astar.is_point_solid(tile), "%s: stake tile %s solid" % [id, tile])
				solid += 1
			elif mask[k] == "o":
				check(not g.astar.is_point_solid(tile), "%s: opening %s walkable" % [id, tile])
				gate.append(tile)
		if gate.size() == 3:
			gates += 1
			for t in gate:
				check(g.world.gate_tiles.has(t), "%s: no drawn door frame inside the rendered gate at %s (T206)" % [id, t])
			var mid: Vector2i = gate[1]
			var across := Vector2i(0, 1) if gate[0].y == gate[1].y else Vector2i(1, 0)
			var path: Array = g.astar.get_id_path(mid - across * 3, mid + across * 3)
			check(path.size() > 0 and path.size() <= 8 and mid in path,
				"%s: through the gate %s from outside to inside (%d steps)" % [id, mid, path.size()])
	check(seen.size() == RAMPART.size(), "the rampart's pieces all placed (%s)" % [seen.keys()])
	check(gates == 5, "the rampart's four gates and the guard yard's (T129b) (%d)" % gates)
	var left := 0
	for r: String in g.map_def["rows"]:
		left += r.count("W")
	check(left == 0, "no 'W' block left in Saltmere (%d)" % left)
	print("rampart: %d pieces, %d stake tiles, %d gates" % [seen.size(), solid, gates])


func check_quay() -> void:
	g.load_map("saltmere", "S")
	var town: Vector2i = preload("res://data/maps.gd").TOWN
	var edge_v := 99 + town.x + town.y
	var table: Dictionary = g.map_def["rocks"]
	var seen := {}
	var edge := 0
	var treads: Array[Vector2i] = []
	for at: Vector2i in table:
		var id: String = table[at]
		if not id.begins_with("quay_"):
			continue
		seen[id] = true
		var foot: Array = Props.ANCHORS["saltmere/rockfoot_" + id]
		var w: int = foot[0]
		var mask: String = foot[2]
		for k in mask.length():
			var tile: Vector2i = at + Vector2i(k % w, k / w)
			if mask[k] == "#":
				check(g.astar.is_point_solid(tile), "%s: face tile %s solid" % [id, tile])
			elif mask[k] == "s":      # (a side's water column under its coping's edge stays water)
				var wet: bool = (g.map_def["rows"][tile.y] as String)[tile.x] == "~"
				check(wet or not g.astar.is_point_solid(tile), "%s: %s walkable" % [id, tile])
				if tile.x + tile.y == edge_v:
					edge += 1
				if id == "quay_steps" and tile.x + tile.y > edge_v:
					treads.append(tile)
	check(seen.size() == QUAY.size(), "the quay wall's pieces all placed (%s)" % [seen.keys()])
	check(edge >= 9, "the quay walkable to its edge (%d tiles on the row behind the coping)" % edge)
	check(treads.size() >= 3, "the steps have treads below the lip (%d)" % treads.size())
	if treads.size() >= 3:
		treads.sort_custom(func(a: Vector2i, c: Vector2i) -> bool: return a.x + a.y < c.x + c.y)
		var last: Vector2i = treads[-1]
		var top := open_of(treads[0], [Vector2i(0, -1), Vector2i(-1, 0)], treads)
		var path: Array = g.astar.get_id_path(top, last)
		var on := path.filter(func(q: Vector2i) -> bool: return q in treads).size()
		check(path.size() >= 3 and on >= 3, "the steps go down from the quay %s to their last tread %s over %d treads" % [top, last, on])
		var wet := 0
		for d: Vector2i in [Vector2i(0, 1), Vector2i(1, 0), Vector2i(1, 1)]:
			var q: Vector2i = last + d
			if (g.map_def["rows"][q.y] as String)[q.x] == "~":
				wet += 1
		check(wet >= 1, "the water below the last tread %s" % last)
	print("quay: %d pieces, %d edge tiles, %d treads" % [seen.size(), edge, treads.size()])


# T173: the jigsaw laid out in gym_scarp: every entry has its picture; bedrock is walked on; each column past a join sorts in
# front of the piece it lies over (sort_spill), so no sliver of the neighbour shows through a stone.
# T174: Saltmere's inland scarps: no `^` cube inside the map's rim, every piece of the chains placed at its foot's height, the
# tiles over their faces solid, no walkable step across a drop, the benches behind them open ground.
func check_inland() -> void:      # (with Saltmere loaded)
	var rows: Array = g.map_def["rows"]
	var cubes := 0
	for y in range(2, g.map_h - 2):
		for x in range(2, g.map_w - 2):
			cubes += int((rows[y] as String)[x] == "^")
	check(cubes == 0, "T174: no cube of rock inland (%d)" % cubes)
	var want := 0
	for at: Vector2i in g.map_def["rock_feet"]:
		for h: int in g.map_def["rock_feet"][at]:
			want += int(h >= 0)
	var got := 0
	var open := 0
	var behind := 0
	for s: Vector2i in g.world.sectors:
		for r: Dictionary in g.world.sectors[s].get("rocks", []):
			if r.has("scarp"):
				got += 1
	check(got == want and want > 250, "T174: every scarp piece placed (%d of %d)" % [got, want])
	var through: Array = []
	for t: Vector2i in g.world.scarp_lips:
		check(g.astar.is_point_solid(t), "T174: the lip at %s is solid" % t)
		for d: Vector2i in [Vector2i(-3, 0), Vector2i(0, -3), Vector2i(-3, -3)]:
			var b := t + d
			if b.x > 2 and b.y > 2 and not g.world.scarp_lips.has(b):
				behind += 1
				open += int(not g.astar.is_point_solid(b))
	for t: Vector2i in g.world.scarp_near:
		for d: Vector2i in [Vector2i(1, 0), Vector2i(0, 1)]:
			var n := t + d
			if t.x >= 0 and t.y >= 0 and n.x < g.map_w and n.y < g.map_h and not g.astar.is_point_solid(t) and not g.astar.is_point_solid(n) \
					and absf(g.elev.at(t.x, t.y) - g.elev.at(n.x, n.y)) > g.world.FACE_DROP:
				through.append(t)
	check(through.is_empty(), "T174: no one walks through a face (%d: %s)" % [through.size(), through.slice(0, 8)])
	check(open > behind * 0.6, "T174: the benches are open ground (%d of %d)" % [open, behind])
	print("T174: %d scarp pieces, %d lip tiles, %d of %d bench tiles open" % [got, g.world.scarp_lips.size(), open, behind])


# T178: the small bridges (tools/crossings.py). Each stands over running water; its deck is walked both ways, straight across and
# from one bank's road to the other's; a tap on a deck tile finds that tile; the water beside it stays shut; the start reaches both ends.
func check_bridges() -> void:
	var decks: Array = g.elev.decks
	var want := 0
	for at: Vector2i in g.map_def["rocks"]:
		want += int((g.map_def["rocks"][at] as String).begins_with("bridge_"))
	check(decks.size() == want and want >= 11, "T178: every bridge placed (%d of %d)" % [decks.size(), want])
	for id: String in ["bridge_packhorse", "bridge_trestle"]:
		check(decks.any(func(d: Dictionary) -> bool: return d["id"] == id), "T179: %s stands" % id)
	var planks := 0
	for row: String in g.map_def["rows"]:
		planks += row.count("+")
	check(planks == 0, "T179: no flat planks laid over water (%d tiles)" % planks)
	var start: Vector2i = g.player
	for d: Dictionary in decks:
		var r: Rect2i = d["rect"]
		var along: Vector2i = d["along"]
		var side := Vector2i(along.y, along.x)
		var n: int = r.size.x if along.x > 0 else r.size.y
		var what := "T178: %s at %s" % [d["id"], r.position]
		var wide: int = r.size.y if along.x > 0 else r.size.x
		check(wide == 3, what + ": three tiles across, room for a cart (%d)" % wide)
		var wet := 0
		for k in n * wide:
			var t := r.position + along * (k % n) + side * (k / n)
			var over: bool = g.world.ground_name(t) == "water"
			wet += int(over)
			check(not g.is_solid(t), what + ": deck tile %s walkable" % t)
			check(g.screen_to_grid(g.grid_to_screen(Vector2(t))) == t, what + ": a tap on %s finds it" % t)
			check(absf(g.elev.over(Vector2(t)) - g.elev.deck_metres(d, k % n) * g.elev.PX_PER_M) < 0.01, what + ": he stands on the deck at %s" % t)
			for corner: Vector2 in [Vector2(-0.4, -0.4), Vector2(0.4, -0.4), Vector2(-0.4, 0.4), Vector2(0.4, 0.4)]:
				var tap: Vector2i = g.screen_to_grid(g.grid_to_screen(Vector2(t) + corner))
				check(tap == t, what + ": a tap near %s's corner %s finds it, not %s" % [t, corner, tap])
			if over and (k < n or k >= n * (wide - 1)):
				var by := t + side * (-1 if k < n else 1)
				check(g.world.ground_name(by) == "water" and g.is_solid(by), what + ": water beside it at %s" % by)
		check(wet >= 9, what + ": over running water (%d tiles)" % wet)
		if Props.ANCHORS.has("saltmere/rock_%s_0_near" % d["id"]):      # T179: rails and parapets shut its sides
			for s in n:
				for by: Vector2i in [r.position + along * s - side, r.position + along * s + side * wide]:
					check(g.is_solid(by), what + ": no way through its side at %s" % by)
		check_hump(d, n, what)
		check_rails(d, what)
		var a := r.position - along
		var b := r.position + along * n + side * (wide - 1)
		for pair: Array in [[a, b], [b, a]]:
			var path: Array = g.astar.get_id_path(pair[0], pair[1], false)
			var on := path.filter(func(t: Vector2i) -> bool: return r.has_point(t))
			check(path.size() <= n + 3 and on.size() >= n - 1, what + ": crossed from %s (%d steps)" % [pair[0], path.size()])
			check(not g.astar.get_id_path(start, pair[0], false).is_empty(), what + ": %s reached from the start" % pair[0])
		for s in range(-15, n * 10 + 6):      # the step up onto it is a ramp, no jump
			var at := Vector2(r.position) + Vector2(along) * (s * 0.1)
			check(absf(g.elev.over(at + Vector2(along) * 0.1) - g.elev.over(at)) < 6.0, what + ": no jump at %s" % at)


# T179: the packhorse is climbed: its crown over a metre above both ends, no tile rising toward the camera faster than CAP_M.
func check_hump(d: Dictionary, n: int, what: String) -> void:
	var up := []
	for s in n:
		up.append(g.elev.deck_metres(d, s) - float(d["rim"]))
	if d["id"] != "bridge_packhorse":
		check(up.max() - up.min() < 0.01, what + ": a level deck")
		return
	check(up.max() > 1.2 and up.max() < 1.6 and up[0] < 0.4 and up[-1] < 0.2, what + ": a hump (%s)" % [up])
	for s in n - 1:
		check(up[s + 1] - up[s] <= g.elev.CAP_M, what + ": no steeper than CAP_M after tile %d (%.2f m)" % [s, up[s + 1] - up[s]])


# T179: a rail's or a parapet's columns are sorted in front of (near) or behind (far) whoever stands beside them on each tile, as wide
# as the widest beast is drawn (an elite fox: 80 px either side of its feet).
func check_rails(d: Dictionary, what: String) -> void:
	var r: Rect2i = d["rect"]
	if not ResourceLoader.exists("%srock_%s_0_near.png" % [g.theme["dir"], d["id"]]):
		return
	g.player = r.position + r.size / 2
	g.draw_grid = Vector2(g.player)
	g.target = g.player
	g.world.update_sectors(true)
	var seen := {"near": 0, "far": 0}
	var wrong := []
	for spr: Node in g.actors.get_children():
		if not (spr is Sprite2D and spr.texture != null and spr.texture.resource_path.contains("rock_" + str(d["id"]))):
			continue
		if not Rect2(g.grid_to_screen(Vector2(r.get_center())) - Vector2(520, 0), Vector2(1040, 1)).has_point(Vector2(spr.position.x, g.grid_to_screen(Vector2(r.get_center())).y)):
			continue      # another bridge of the same kind
		var side := "near" if spr.texture.resource_path.contains("_near") else "far"
		seen[side] += 1
		for x in range(r.position.x, r.end.x):
			for y in range(r.position.y, r.end.y):
				var at: Vector2 = g.grid_to_screen(Vector2(x, y))
				if absf(at.x - spr.position.x - 8.0) <= 80.0 and not (spr.position.y > at.y if side == "near" else spr.position.y < at.y):
					wrong.append([side, Vector2i(x, y)])
	check(seen["near"] > 20 and seen["far"] > 20, what + ": both rails drawn (%s)" % seen)
	check(wrong.is_empty(), what + ": its rails are on the right side of everyone on it (%s)" % [wrong.slice(0, 4)])


func check_scarp() -> void:
	g.load_map("gym_scarp", "S")
	var want := 0
	var shelves := 0
	for at: Vector2i in g.map_def["rocks"]:
		for one: String in (g.map_def["rocks"][at] as String).split("|"):
			var id := one.get_slice(":", 0)
			check(ResourceLoader.exists("%srock_%s.png" % [g.theme["dir"], one.replace(":", "_")]), "scarp: %s has a picture" % one)
			if id.begins_with("shelf_"):
				shelves += 1
			else:
				want += 1
	var rocks: Array = g.buildings.filter(func(b): return b.has("rock"))
	check(rocks.size() == want, "scarp: %d standing pieces (%d)" % [want, rocks.size()])
	check(shelves > 0 and not g.astar.is_point_solid(g.player), "scarp: %d shelves, the hero stands on one" % shelves)
	var kit := {}
	for b: Dictionary in rocks:
		if b["rock"] in ["crest_x4", "crest_y4", "crest_a", "talus_x4", "talus_y4", "talus_a"]:
			continue
		if Props.ANCHORS.has("saltmere/rockspill_" + b["rock"]):
			kit[b["rect"]] = b
	var past := 0
	var under := []
	for r: Rect2i in kit:
		var b: Dictionary = kit[r]
		for j: Array in Props.ANCHORS["saltmere/rockspill_" + b["rock"]]:
			var at: Vector2 = Vector2(r.position) + Vector2(j[0], j[1])
			var x: float = g.grid_to_screen(at).x
			for o: Rect2i in kit:
				if o == r or not o.grow(1).has_point(Vector2i(at.round())):
					continue
				for a: Sprite2D in b["slices"]:
					var out: float = (a.position.x - x) * float(j[2])
					if out <= 0.0 or out > 24.0:
						continue
					for c: Sprite2D in kit[o]["slices"]:
						if is_equal_approx(c.position.x, a.position.x):
							past += 1
							if c.position.y >= a.position.y:
								under.append("%s under %s" % [b["rock"], kit[o]["rock"]])
	check(past > 10 and under.is_empty(), "scarp: %d columns past a join lie over the next piece (%s)" % [past, under.slice(0, 5)])


func _process(delta: float) -> bool:
	t += delta
	if t < 0.3:
		return false
	if step == 0:
		step = 1
		g.daynight.paused = true
		g.daynight.time = 0.5
		g.load_map("gym_rocks", "S")
		check(g.map_id == "gym_rocks", "gym loads")
		var table: Dictionary = g.map_def["rocks"]
		var rocks: Array = g.buildings.filter(func(b): return b.has("rock"))
		check(rocks.size() == table.size(), "one structure per table entry (%d of %d)" % [rocks.size(), table.size()])
		var ids := {}
		var faces: Array[Vector2i] = []
		var tall_faces: Array[Vector2i] = []
		var crag: Dictionary = {}
		var stairs := 0
		var treads := {}         # T99: every stair tile (a flight along the face; checked by its climb, not as plateau)
		for b: Dictionary in rocks:
			var r: Rect2i = b["rect"]
			var id: String = table.get(r.position, "")
			ids[id] = true
			check(id == b["rock"], "%s holds the table's piece %s" % [r.position, id])
			var file: String = (b["slices"][0] as Sprite2D).texture.resource_path.get_file()
			check(file.begins_with("rock_%s_" % id) and file.trim_suffix(".png").get_slice("_", file.get_slice_count("_") - 1).is_valid_int(), "%s draws a variant of rock_%s (%s)" % [r.position, id, file])
			check(Props.ANCHORS.has("saltmere/rockshadow_%s_0" % id), "%s has its shadow anchor" % id)
			if id.contains("run_"):
				check(Props.ANCHORS.has("saltmere/rock_%s_2" % id), "%s has three variants" % id)
			var foot: Array = Props.ANCHORS["saltmere/rockfoot_" + id]
			var w: int = foot[0]
			var mask: String = foot[2]
			var st: Array[Vector2i] = []
			var full := not (id.contains("boulder") or id.contains("end_") or id.contains("shore_") or id.begins_with("crag") or id.begins_with("outcrop"))
			for k in mask.length():
				var tile: Vector2i = r.position + Vector2i(k % w, k / w)
				if mask[k] == "#":
					check(g.astar.is_point_solid(tile), "%s: face tile %s solid" % [id, tile])
					if full:
						faces.append(tile)
						if id.begins_with("tall_"):
							tall_faces.append(tile)
				elif mask[k] == "s":
					st.append(tile)
					treads[tile] = true
					var wet: bool = (g.map_def["rows"][tile.y] as String)[tile.x] in g.map_def.get("impassable_ground", [])
					check(wet or not g.astar.is_point_solid(tile), "%s: step %s walkable" % [id, tile])     # (a shore stair's foot is in the sea)
			if id.ends_with("step_down"):          # rows behind the face line: two more at its tall end
				var deep := [0, 0]
				for k in mask.length():
					if mask[k] != ".":
						var back: int = -(int(foot[4]) + k / w)
						var xf: int = int(foot[3]) + k % w + back
						if xf <= 0:
							deep[0] = maxi(deep[0], back + 1)
						elif xf >= 3:
							deep[1] = maxi(deep[1], back + 1)
				check(deep[0] >= 4 and deep[0] - deep[1] >= 2, "%s: 2 rows deeper at its tall end than at its short end (%d, %d)" % [id, deep[0], deep[1]])
			if id == "crag_f":
				crag = b
			if not st.is_empty() and not id.contains("shore_"):
				stairs += 1
				st.sort_custom(func(a: Vector2i, c: Vector2i) -> bool: return a.x + a.y < c.x + c.y)
				var below := open_of(st[-1], [Vector2i(0, 1), Vector2i(1, 0)], st)
				var above := open_of(st[0], [Vector2i(0, -1), Vector2i(-1, 0)], st)
				var path: Array = g.astar.get_id_path(below, above)
				check(path.size() > 2 and path.size() <= st.size() + 2, "%s: climbs from %s to %s in %d" % [id, below, above, path.size()])
				var on := path.filter(func(q: Vector2i) -> bool: return q in st).size()
				check(on >= 3, "%s: the way up is over its steps (%d of %d)" % [id, on, st.size()])
		check(ids.size() == PIECES, "every piece of both sets is used (%d of %d)" % [ids.size(), PIECES])
		check(stairs >= 1, "the plateau has steps up")
		var plateau := {}
		for f: Vector2i in faces:
			var up := f - Vector2i.ONE
			if not g.astar.is_point_solid(up) and not treads.has(up):
				plateau[up] = true
		var bad := []
		for tile: Vector2i in plateau:
			var c := covered(tile)
			if c > LIMIT:
				bad.append("%s %d%%" % [tile, roundi(c * 100)])
		check(plateau.size() >= 12 and bad.is_empty(), "the hero on the plateau is not hidden (%d tiles; %s)" % [plateau.size(), bad.slice(0, 8)])
		var high := tall_faces.filter(func(f: Vector2i) -> bool: return plateau.has(f - Vector2i.ONE)).size()
		check(high >= 8, "the tall plateau is checked too (%d tiles)" % high)
		check(not crag.is_empty(), "crag_f stands in the gym")
		if not crag.is_empty():          # just behind the crag (up-screen of its middle): hidden, so the window opens
			var r: Rect2i = crag["rect"]
			var behind := r.get_center() as Vector2i
			while g.astar.is_point_solid(behind) or behind in crag["tiles"]:
				behind -= Vector2i.ONE
			var keep: Vector2i = g.player
			g.player = behind
			g.draw_grid = Vector2(behind)
			var hid := covered(behind)
			g.painter.update_prop_fade()
			var see: int = (crag["slices"] as Array).filter(func(spr: Sprite2D) -> bool: return spr in g.faded).size()
			check(hid > LIMIT and see > 0, "a hero behind crag_f at %s (%d%% hidden) gets the window (%d slices)" % [behind, roundi(hid * 100), see])
			g.player = keep
			g.draw_grid = Vector2(keep)
			g.painter.update_prop_fade()
		print("rocks: %d pieces, %d plateau tiles checked (%d tall)" % [rocks.size(), plateau.size(), high])
		g.camera.zoom = Vector2(0.45, 0.45)
		g.camera.offset = g.grid_to_screen(Vector2(VIEWS[0])) - g.grid_to_screen(Vector2(g.player))
		t = 0.0
		return false
	if step == 1:
		if t < 1.5:
			return false
		if not has_meta("hidden"):    # hide the HUD, then let a few frames draw before the shot
			set_meta("hidden", true)
			g.hud.visible = false
			t = 0.0
			return false
		var dir := OS.get_environment("SHOT_DIR")
		if dir != "" and DisplayServer.get_name() != "headless":
			shots.append(root.get_texture().get_image())     # (no await: a coroutine _process ends the main loop)
			if shots.size() < VIEWS.size():
				g.camera.offset = g.grid_to_screen(Vector2(VIEWS[shots.size()])) - g.grid_to_screen(Vector2(g.player))
				t = 0.0
				return false
			var sheet := Image.create(shots[0].get_width(), shots[0].get_height() * shots.size(), false, shots[0].get_format())
			for i in shots.size():
				sheet.blit_rect(shots[i], Rect2i(Vector2i.ZERO, shots[i].get_size()), Vector2i(0, i * shots[0].get_height()))
			sheet.save_png(dir.path_join("rock_kit5.png"))
		check_scarp()
		check_quay()
		check_rampart()
		check_inland()
		check_bridges()
		check_island()
		check_hedges()
		if fails.is_empty():
			print("PASS rocks")
			quit(0)
		else:
			print("FAIL rocks: ", ", ".join(fails.slice(0, 12)))
			quit(1)
	return false
