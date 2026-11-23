# T60: a map four times Saltmere's size each way loads and walks about as fast,
# because blocks, props and shadows are built only per sector round the hero.
# Loads Saltmere and walks plaza -> forest for 10 s (as perf_logic.gd), timing the
# load and the frames; then the same on Saltmere's rows tiled 4x4 (320x320), loaded
# through world.load_map_def. Rendered (not --headless) with $SHOT_DIR set, it saves
# big_map_border.png as the hero crosses a sector border on the big map.
#   godot --headless --path . --fixed-fps 60 -s tools/tests/big_map.gd
extends SceneTree
const WALK_S := 10.0
const TILES := 4
const COPY := Vector2i(80, 80)    # the big walk runs in the second copy along each way, so sectors lie all round it
# Monsters and townsfolk stay map-wide until T60b, and the province will have one town, so
# only the walked copy keeps them; the other copies' spawn and NPC tiles become plain floor.
const CROWD_ONE_COPY := true
var g
var t := 0.0
var last_us := 0
var frames: Array = []
var phase := 0
var phase_t := 0.0
var results := {}
var start := Vector2i.ZERO
var shot_done := false
var last_sector := Vector2i(-1, -1)


func _initialize() -> void:
	g = load("res://main.tscn").instantiate()
	root.add_child(g)


func big_def() -> Dictionary:
	var def: Dictionary = g.Maps.MAPS["saltmere"].duplicate()
	var crowd: Array = (def.get("npcs", {}) as Dictionary).keys() + (def.get("spawns", {}) as Dictionary).keys()
	var rows: Array = []
	for ty in TILES:
		for r: String in g.Maps.MAPS["saltmere"]["rows"]:
			var row := r.rpad(80).substr(0, 80)
			var quiet := row
			if CROWD_ONE_COPY:
				for ch: String in crowd:
					quiet = quiet.replace(ch, ".")
			var line := ""
			for tx in TILES:
				line += row if Vector2i(tx, ty) * 80 == COPY or not CROWD_ONE_COPY else quiet
			rows.append(line)
	def["rows"] = rows
	def["theme"] = def.get("theme", "saltmere")
	return def


func load_one(big: bool) -> void:
	var t0 := Time.get_ticks_usec()
	if big:
		g.world.load_map_def("saltmere_big", big_def(), start + COPY)
	else:
		g.load_map("saltmere", "S")
		start = g.player
	var ms := (Time.get_ticks_usec() - t0) / 1000.0
	results["load_big" if big else "load"] = ms
	print("load %s: %.1fms (%dx%d, sectors built %d, nodes %d)" % ["320x320" if big else "saltmere", ms, g.map_w, g.map_h, g.world.built.size(), g.wall_nodes.size()])


func _process(delta: float) -> bool:
	t += delta
	phase_t += delta
	var now := Time.get_ticks_usec()
	var dt := (now - last_us) / 1000.0
	last_us = now
	match phase:
		0:
			if t > 0.3:
				load_one(false)
				next()
		1, 4:
			if phase_t > 0.5:
				frames.clear()
				g.target = Vector2i(55, 30) + (COPY if phase == 4 else Vector2i.ZERO)
				next()
		2, 5:
			frames.append(dt)
			if phase == 5:
				shoot_border()
			if phase_t > WALK_S:
				var avg := 0.0
				for s in frames:
					avg += s
				avg /= frames.size()
				frames.sort()
				results["walk_big" if phase == 5 else "walk"] = avg
				print("walking plaza->forest on %s: avg=%.2fms p95=%.2fms worst=%.2fms over %d frames, hero at %s" % [
					"320x320" if phase == 5 else "saltmere", avg, frames[int(frames.size() * 0.95)], frames[-1], frames.size(), g.player])
				next()
		3:
			load_one(true)
			next()
		6:
			if phase_t > 0.5:    # a few frames for the last sectors
				finish()
	return false


func next() -> void:
	phase += 1
	phase_t = 0.0


# One shot the first time the hero steps into a new sector on the big map.
func shoot_border() -> void:
	var s: Vector2i = g.world.sector_of(g.player)
	if last_sector != Vector2i(-1, -1) and s != last_sector and not shot_done and DisplayServer.get_name() != "headless":
		var dir := OS.get_environment("SHOT_DIR")
		if dir != "":
			shot_done = true
			await process_frame
			await process_frame
			g.get_viewport().get_texture().get_image().save_png(dir + "/big_map_border.png")
			print("saved big_map_border at ", g.player)
	last_sector = s


func finish() -> void:
	var w = g.world
	var hs: Vector2i = w.sector_of(g.player)
	var near := 0
	for pt: Vector2i in g.props_by_tile:
		if g.cheb(pt - g.player) <= 16:
			near += 1
	var missing := 0
	var far := 0
	var last := Vector2i(g.map_w / w.CHUNK - 1, g.map_h / w.CHUNK - 1)
	for sy in range(maxi(0, hs.y - w.SECTOR_BUILD), mini(last.y, hs.y + w.SECTOR_BUILD) + 1):
		for sx in range(maxi(0, hs.x - w.SECTOR_BUILD), mini(last.x, hs.x + w.SECTOR_BUILD) + 1):
			if not w.built.has(Vector2i(sx, sy)):
				missing += 1
	for s: Vector2i in w.built:
		if g.cheb(s - hs) > w.SECTOR_FREE:
			far += 1
	var load_k: float = results["load_big"] / results["load"]
	var walk_k: float = results["walk_big"] / results["walk"]
	print("big map: load %.2fx, walk %.2fx; %d sectors built of %d, %d props within 16 tiles of the hero, %d sectors near him missing, %d built too far" % [
		load_k, walk_k, w.built.size(), (g.map_w / w.CHUNK) * (g.map_h / w.CHUNK), near, missing, far])
	var ok: bool = load_k <= 3.0 and walk_k <= 1.5 and near > 0 and missing == 0 and far == 0 and g.player == Vector2i(55, 30) + COPY
	print("%s big_map: load %.2fx (limit 3x), walk %.2fx (limit 1.5x), props round the hero %d" % ["PASS" if ok else "FAIL", load_k, walk_k, near])
	quit(0 if ok else 1)
