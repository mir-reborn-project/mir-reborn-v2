# New land goes up in small steps as he walks (world.gd update_sectors; 2026-12-26, the owner: "Game is freezing and
# unplayable": whole sectors, nine at a border, each in one frame). Over a walk across four borders: a frame frees at most one
# sector; the hero's own sector and those beside it are always whole; once he stands, every sector round him is, and each has
# its ground (a chunk whose mesh came out empty showed black land, and no other headless test saw it). And the frame cap.
#   godot --headless --path . --fixed-fps 60 -s tools/tests/sectors.gd
extends SceneTree
var g
var fails := 0


func check(ok: bool, what: String) -> void:
	if not ok:
		fails += 1
		print("FAIL sectors: ", what)


func _initialize() -> void:
	g = load("res://main.tscn").instantiate()
	root.add_child(g)
	_run.call_deferred()


# Sectors within `far` of the hero's that are not whole: not begun, or with steps left.
func missing(far: int) -> Array:
	var w = g.world
	var hs: Vector2i = w.sector_of(g.player)
	var out := []
	for y in range(maxi(hs.y - far, 0), mini(hs.y + far, (g.map_h - 1) / w.CHUNK) + 1):
		for x in range(maxi(hs.x - far, 0), mini(hs.x + far, (g.map_w - 1) / w.CHUNK) + 1):
			var s := Vector2i(x, y)
			if not w.built.has(s) or w.jobs.any(func(j: Array) -> bool: return j[0] == s):
				out.append(s)
	return out


func _run() -> void:
	await process_frame
	check(Engine.max_fps == 60, "the frame cap is %d, not 60: a 120 Hz phone draws twice for nothing and runs hot" % Engine.max_fps)
	g.load_map("saltmere", "S")
	var w = g.world
	g.player = Vector2i(118, 233)
	g.draw_grid = Vector2(g.player)
	g.target = g.player
	w.update_sectors(true)
	check(missing(w.SECTOR_BUILD).is_empty(), "everything is built at once when asked for")
	g.target = Vector2i(150, 210)
	var borders := 0
	var most_freed := 0
	var at: Vector2i = w.sector_of(g.player)
	for i in 1500:
		var was: Array = w.built.keys()
		g.hero_hp = g.max_hp()
		await process_frame
		most_freed = maxi(most_freed, was.filter(func(s: Vector2i) -> bool: return not w.built.has(s)).size())
		if w.sector_of(g.player) != at:
			at = w.sector_of(g.player)
			borders += 1
		if w.hero_sector == at and not missing(1).is_empty():
			check(false, "at %s the land beside him is not whole: %s" % [g.player, missing(1)])
			break
		if g.player == g.target:
			break
	check(borders >= 3, "he crossed %d borders" % borders)
	check(most_freed == 1, "a frame freed %d sectors" % most_freed)
	for i in 600:
		if w.jobs.is_empty() and w.build_queue.is_empty():
			break
		await process_frame
	check(missing(w.SECTOR_BUILD).is_empty(), "%s not whole though he stood still" % [missing(w.SECTOR_BUILD)])
	var chunks := 0
	var water: int = g.ground_names.find("water")
	for c in g.ground_root.get_children():
		if c.is_queued_for_deletion() or not "meshes" in c:
			continue
		var land := 0
		for y in range(c.rect.position.y, c.rect.end.y):
			for x in range(c.rect.position.x, c.rect.end.x):
				land += int(w.land_at(Vector2i(x, y)) >= 0 and w.land_at(Vector2i(x, y)) != water)
		if land == 0:
			continue
		chunks += 1
		var n: int = 0 if c.meshes.is_empty() else (c.meshes[0] as ArrayMesh).surface_get_array_len(0)
		check(n >= land * 6, "the ground at %s has %d corners for %d tiles of land" % [c.rect, n, land])
	check(chunks >= 15, "%d sectors with land round him" % chunks)
	if fails == 0:
		print("PASS sectors: %d borders, one sector freed a frame, %d grounds whole" % [borders, chunks])
	quit(mini(fails, 1))
