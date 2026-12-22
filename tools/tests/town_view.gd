extends SceneTree
# T92: no tile of the town's main routes is hidden. For every cobbled tile of the market, the quay and the road
# inland (rects below, the town's own coordinates), and every walkable tile of the way up from the island's jetty (T100:
# the jetty, the stair, its landing, the boardwalk before the door and the ledge), a hero standing there (his rect 40 x 88 px, feet on the tile)
# has at most 10% of his rect under opaque pixels of a building or structure slice drawn in front of him.
const TOWN := preload("res://data/maps.gd").TOWN
const ROUTES := {"market": Rect2i(22, 52, 17, 12), "quay": Rect2i(29, 52, 17, 16), "road inland": Rect2i(18, 44, 10, 10),
	"to the tower": Rect2i(66, 82, 8, 3), "the stair": Rect2i(73, 77, 10, 9)}   # T100 (town.py WAY_OUT; the causeway gone)
# T116: the way to the mill, province tiles: its yard and the footbridge into it, and the river path down the east bank
# past the mill (path and plank tiles, ',' and '#')
const PROVINCE := {"to the mill": Rect2i(217, 56, 13, 9), "the mill lane": Rect2i(206, 64, 14, 34),   # T166: the yard, the lane up the combe
	"the guard yard": Rect2i(132, 191, 12, 5), "the yard gate": Rect2i(145, 191, 4, 3)}   # T129b (town.py YARD): before the hall and the drill yard; the gate and before it (the tile behind its leaf is hidden, as at every gate)
const LIMIT := 0.10
var g
var t := 0.0
var images := {}
func _initialize() -> void:
	g = load("res://main.tscn").instantiate()
	root.add_child(g)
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
func _process(delta: float) -> bool:
	t += delta
	if t < 1.0:
		return false
	var rows: Array = g.map_def["rows"]
	var bad := []
	var count := 0
	for name: String in ROUTES.keys() + PROVINCE.keys():
		var prov: bool = PROVINCE.has(name)
		var r: Rect2i = PROVINCE[name] if prov else ROUTES[name]
		var off: Vector2i = Vector2i.ZERO if prov else TOWN
		var p: Vector2i = r.get_center() + off     # T100: the sectors round each route built (the island is far out)
		g.player = p; g.draw_grid = Vector2(p); g.target = p
		g.world.update_sectors(true)
		for y in range(r.position.y, r.end.y):
			for x in range(r.position.x, r.end.x):
				var tile := Vector2i(x, y) + off
				var ch: String = (rows[tile.y] as String)[tile.x]
				var walked: bool = (ch == "," or ch == "#") if prov else (ch == ":" or name in ["to the tower", "the stair"])
				if not walked or g.astar.is_point_solid(tile):
					continue       # (T97: the cobbles under the quay wall's face are never stood on)
				count += 1
				var c := covered(tile)
				if c > LIMIT:
					bad.append("%s %s %d%%" % [name, Vector2i(x, y), roundi(c * 100)])
	print("town_view: %d route tiles, %d hidden more than %d%%: %s" % [count, bad.size(), roundi(LIMIT * 100), bad.slice(0, 12)])
	print(("PASS" if bad.is_empty() and count > 150 else "FAIL") + " town_view")
	quit(0 if bad.is_empty() and count > 150 else 1)
	return true
