# The wood's animals (T58): all twelve stand in the north-east wood, a hind runs from the
# hero and drifts home, a fox beside a boar never bites it, and no monster spawns in the wood.
#   godot --headless --path . --fixed-fps 60 -s tools/tests/wildlife.gd
extends SceneTree
const TOWN := preload("res://data/maps.gd").TOWN    # T65: Saltmere is a province; its town stands at TOWN
var g
var t := 0.0
var step := 0
var fails: Array[String] = []
var hind: Dictionary
var fox: Dictionary
var boar: Dictionary
var mark := 0.0
func _initialize() -> void:
	g = load("res://main.tscn").instantiate()
	root.add_child(g)
func check(ok: bool, what: String) -> void:
	print(("ok   " if ok else "FAIL ") + what)
	if not ok:
		fails.append(what)
func wild() -> Array:
	return g.npcs.filter(func(n): return g.NPC_TYPES[n["kind"]].get("wild", false))
func _process(delta: float) -> bool:
	t += delta
	if t < 0.3:
		return false
	if step == 0:
		var w := wild()
		check(w.size() == 12, "twelve animals: %d" % w.size())
		var inwood := w.filter(func(n): return n["pos"].x >= 64 + TOWN.x and n["pos"].x <= 78 + TOWN.x and n["pos"].y >= 4 + TOWN.y and n["pos"].y <= 21 + TOWN.y)
		check(inwood.size() == 12, "all in the wood")
		var bad := 0
		for m: Dictionary in g.monsters:
			var p: Vector2i = m["pos"]
			if p.x >= 64 + TOWN.x and p.x <= 78 + TOWN.x and p.y >= 4 + TOWN.y and p.y <= 21 + TOWN.y and m["type"] != "ashen":
				bad += 1
		check(bad == 0, "no invaders in the wood (%d)" % bad)
		for n: Dictionary in w:
			if n["kind"] == "hind" and hind.is_empty():
				hind = n
			if n["kind"] == "boar" and boar.is_empty():
				boar = n
		# the hero walks up to the hind
		var hp: Vector2i = hind["pos"]
		g.player = hp + Vector2i(3, 0)
		g.target = g.player
		g.draw_grid = Vector2(g.player)
		fox = g.spawn_monster("fox", (boar["pos"] as Vector2i) + Vector2i(1, 0))
		fox["engaged"] = false
		mark = t
		step = 1
		return false
	# Gate 13d: measure once the hind stops fleeing (its goal is 6-8 tiles away by a random path of up to 18 steps,
	# so a long run is still going at 3 s: CI run 430), at most 8 s after the hero came.
	if step == 1 and t - mark > 3.0 and (hind.get("w_state") != "flee" or t - mark > 8.0):
		var d: int = g.cheb((hind["pos"] as Vector2i) - g.player)
		check(d >= 6, "the hind ran from the hero: %d tiles away, state %s pos %s hero %s path %s" % [d, hind.get("w_state"), hind["pos"], g.player, hind["path"]])
		check(boar["alive"] if boar.has("alive") else true, "boar still there")
		g.player = (hind["home"] as Vector2i) + Vector2i(-10, 8)    # the hero leaves (in bounds, within AI range)
		g.target = g.player
		g.draw_grid = Vector2(g.player)
		mark = t
		step = 2
		return false
	if step == 2 and t - mark > 20.0:
		var dh: int = g.cheb((hind["pos"] as Vector2i) - (hind["home"] as Vector2i))
		check(dh <= 4, "the hind is back near home: %d tiles" % dh)
		check(g.npcs.has(boar), "the boar was never harmed")
		mark = t
		step = 3
		return false
	if step == 3 and t - mark > 6.0:
		for n: Dictionary in wild():
			pass
		print(("PASS wildlife" if fails.is_empty() else "FAIL wildlife: %s" % [fails]))
		quit(0 if fails.is_empty() else 1)
	return false
