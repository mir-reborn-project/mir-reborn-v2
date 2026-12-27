# The creatures' sprite sheets are let go again (main.release_sheets, 2026-12-27): one nothing shows is freed after SHEET_KEEP, one in
# use and the hero's own stay, a creature asleep holds none and has one again when he comes near, and none on the screen is ever
# without. Then a long walk through the province: what is kept stays bounded (it grew without end).
#   godot --headless --path . --fixed-fps 60 -s tools/tests/sheets.gd
extends SceneTree
const LEGS: Array[Vector2i] = [Vector2i(121, 200), Vector2i(158, 181), Vector2i(200, 176), Vector2i(175, 120), Vector2i(148, 64), Vector2i(60, 42), Vector2i(60, 120), Vector2i(121, 200)]
const KEPT := 70.0       # MB as the browser holds them, 4 bytes a pixel, at most at any time on the walk
var g
var ok := true
var f := 0
var leg := -1
var since := 0
var first: WeakRef
var most := 0.0
var bare := 0
var far_kept := 0
var seen := {}
var again := {}          # a creature that slept without a sheet -> had one again near him


func check(good: bool, what: String) -> void:
	if not good:
		ok = false
		print("FAIL ", what)


func held() -> float:
	var sum := 0.0
	for key: String in g.tex_cache:
		if g.tex_cache[key] != null:
			sum += g.tex_cache[key].get_width() * g.tex_cache[key].get_height() * 4 / 1048576.0
	return sum


func _initialize() -> void:
	seed(11)
	g = load("res://main.tscn").instantiate()
	root.add_child(g)


func go(to: Vector2i) -> void:
	for r in 30:
		for dy in range(-r, r + 1):
			for dx in range(-r, r + 1):
				var q := to + Vector2i(dx, dy)
				if maxi(absi(dx), absi(dy)) == r and g.tile_free(q) and g.way_between(q, g.markers["S"]):
					g.target = q
					return


func _process(_delta: float) -> bool:
	f += 1
	if f == 5:
		var t: Texture2D = g.get_tex("drowned", "Idle", "090")     # nobody on the plaza wears it
		check(t != null, "the drowned's sheet loads")
		first = weakref(t)
	elif f == 60 * 20:
		check(first.get_ref() != null, "a sheet is kept 20 s after it was last shown")
	elif f == 60 * 36:
		check(first.get_ref() == null, "a sheet nothing shows is freed after %d s" % g.SHEET_KEEP)
		for k in 8:
			for a: String in ["Run", "Idle"]:
				check(g.tex_cache.get("%s_%s_%03d" % [g.hero_body_set, a, k * 45]) != null, "the hero's own %s %03d stays" % [a, k * 45])
		leg = 0
	if leg < 0:
		return false
	g.hero_hp = g.max_hp()
	g.attack_target = null
	since += 1
	if since == 1 or not g.moving:
		go(LEGS[leg])
	if g.map_id != "saltmere":
		check(false, "the walk left Saltmere for %s" % g.map_id)
		quit(1)
		return false
	if g.cheb(LEGS[leg] - g.player) <= 6 or since > 60 * 40:
		leg += 1
		since = 0
	for list: Array in [g.monsters, g.npcs]:
		for n: Dictionary in list:
			var spr: Sprite2D = n["spr"]
			var d: int = g.cheb(n["pos"] - g.player)
			if d <= 15 and spr.visible and spr.texture == null and n.get("alive", true):
				bare += 1
			if d <= 15 and spr.texture != null and seen.has(spr.get_instance_id()):
				again[spr.get_instance_id()] = true
			if d > g.AI_SLEEP + 4 and spr.texture == null and spr.visible:
				seen[spr.get_instance_id()] = true
	if f % 60 == 0:
		most = maxf(most, held())
	if leg == LEGS.size():
		check(bare == 0, "a creature on the screen had no picture on %d frames" % bare)
		check(again.size() > 0, "creatures that slept have their pictures again when he comes near")
		check(most < KEPT, "%.0f MB of sheets at once on the walk, over %d" % [most, KEPT])
		print("%s sheets: at most %.0f MB at once (limit %d) on a walk of %.0f s, %.0f at its end; %d creatures slept without and woke with one" % ["PASS" if ok else "FAIL", most, KEPT, (f - 60 * 36) / 60.0, held(), again.size()])
		quit(0 if ok else 1)
	return false
