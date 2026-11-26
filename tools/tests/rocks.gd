# T93b: the rock kit. Loads gym_rocks and checks: one rock structure per "rocks" table entry, each drawing its
# rock_<id> texture, and every piece of both sets used; every '#' of a footprint solid and every 's' walkable;
# each land stair climbs over its own steps from the ground in front of it to the ground above it; a hero on the
# plateau just behind a full-height face is not hidden (town_view's rule: at most 10% of his 40 x 88 px rect under
# opaque pixels of slices drawn in front of him). With a display and $SHOT_DIR set it saves the gym from the game
# camera by day (rock_kit.png).
#   godot --headless --path . --fixed-fps 60 -s tools/tests/rocks.gd
extends SceneTree
const Props := preload("res://data/props.gd")
const LIMIT := 0.10
const VIEW := Vector2i(28, 27)      # the tile the shot centres on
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
		var stairs := 0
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
			var full := not (id.contains("boulder") or id.contains("end_") or id.begins_with("shore_"))
			for k in mask.length():
				var tile: Vector2i = r.position + Vector2i(k % w, k / w)
				if mask[k] == "#":
					check(g.astar.is_point_solid(tile), "%s: face tile %s solid" % [id, tile])
					if full:
						faces.append(tile)
				elif mask[k] == "s":
					st.append(tile)
					var wet: bool = (g.map_def["rows"][tile.y] as String)[tile.x] in g.map_def.get("impassable_ground", [])
					check(wet or not g.astar.is_point_solid(tile), "%s: step %s walkable" % [id, tile])     # (a shore stair's foot is in the sea)
			if not st.is_empty() and not id.begins_with("shore_"):
				stairs += 1
				st.sort_custom(func(a: Vector2i, c: Vector2i) -> bool: return a.x + a.y < c.x + c.y)
				var below := open_of(st[-1], [Vector2i(0, 1), Vector2i(1, 0)], st)
				var above := open_of(st[0], [Vector2i(0, -1), Vector2i(-1, 0)], st)
				var path: Array = g.astar.get_id_path(below, above)
				check(path.size() > 2 and path.size() <= st.size() + 2, "%s: climbs from %s to %s in %d" % [id, below, above, path.size()])
				var on := path.filter(func(q: Vector2i) -> bool: return q in st).size()
				check(on >= 3, "%s: the way up is over its steps (%d of %d)" % [id, on, st.size()])
		check(ids.size() == 22, "every piece of both sets is used (%d of 22)" % ids.size())
		check(stairs >= 1, "the plateau has steps up")
		var plateau := {}
		for f: Vector2i in faces:
			var up := f - Vector2i.ONE
			if not g.astar.is_point_solid(up):
				plateau[up] = true
		var bad := []
		for tile: Vector2i in plateau:
			var c := covered(tile)
			if c > LIMIT:
				bad.append("%s %d%%" % [tile, roundi(c * 100)])
		check(plateau.size() >= 12 and bad.is_empty(), "the hero on the plateau is not hidden (%d tiles; %s)" % [plateau.size(), bad.slice(0, 8)])
		print("rocks: %d pieces, %d plateau tiles checked" % [rocks.size(), plateau.size()])
		g.camera.zoom = Vector2(0.55, 0.55)
		g.camera.offset = g.grid_to_screen(Vector2(VIEW)) - g.grid_to_screen(Vector2(g.player))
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
			await RenderingServer.frame_post_draw
			root.get_texture().get_image().save_png(dir.path_join("rock_kit.png"))
		if fails.is_empty():
			print("PASS rocks")
			quit(0)
		else:
			print("FAIL rocks: ", ", ".join(fails.slice(0, 12)))
			quit(1)
	return false
