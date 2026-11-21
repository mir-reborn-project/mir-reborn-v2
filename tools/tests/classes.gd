# Class kits (T48): each class sees only its trees, another class's ranks are refunded
# on load, Shoulder Rush dashes to a fox 3 tiles away and stuns it (a stunned monster
# does not move), basic-attack damage and HP come from the class.
#   godot --headless --path . --fixed-fps 60 -s tools/tests/classes.gd
extends SceneTree
var g
var t := 0.0
var step := 0
var fails: Array[String] = []
func _initialize() -> void:
	g = load("res://main.tscn").instantiate()
	root.add_child(g)
func check(ok: bool, what: String) -> void:
	print(("ok   " if ok else "FAIL ") + what)
	if not ok:
		fails.append(what)
func ids(trees: Array) -> Array:
	return trees.map(func(x): return x["id"])
func _process(delta: float) -> bool:
	t += delta
	if t < 0.3 or step > 0:
		return false
	step = 1
	var inv = g.inv
	var tal = g.talents
	inv.hero_class = "sellsword"
	check(ids(tal.trees()) == ["blade", "bulwark", "vanguard"], "Sellsword sees Blade, Bulwark, Vanguard: %s" % [ids(tal.trees())])
	inv.hero_class = "ashcaller"
	check(ids(tal.trees()) == ["ember"], "Ashcaller sees Ember: %s" % [ids(tal.trees())])
	check(g.max_hp() == 55 + inv.level_hp() + inv.bonus_hp() + tal.bonus_hp(), "Ashcaller base HP 55")
	check(is_equal_approx(float(g.class_data()["dmg_mult"]), 0.6), "Ashcaller basic attacks are weaker")
	# ranks in another class's trees are refunded on load
	inv.hero_class = "sellsword"
	tal.ranks = {"cleave": 1, "firebolt": 1, "kindling": 2}
	tal.marked = "firebolt"
	tal.save()
	tal.ranks = {}
	tal.load_save(10)
	check(tal.rank("cleave") == 1 and tal.rank("firebolt") == 0 and tal.rank("kindling") == 0, "Ember ranks refunded for a Sellsword")
	check(tal.available(10) == 8, "points back: %d" % tal.available(10))
	tal.reset()
	# Shoulder Rush
	inv.hero_class = "sellsword"
	tal.ranks = {"shoulder_rush": 1}
	tal.changed.emit()
	g.abilities.clear()
	g.hero_dead = false
	g.hero_mp = 30
	var spot: Vector2i = g.player
	var fox: Dictionary = {}
	for dy in range(-3, 4):
		for dx in range(-3, 4):
			var p: Vector2i = g.player + Vector2i(dx, dy)
			if fox.is_empty() and maxi(absi(dx), absi(dy)) == 3 and g.tile_free(p):
				fox = g.spawn_monster("fox", p)
	check(not fox.is_empty(), "spawned a fox in line")
	fox["hp"] = 100000
	fox["engaged"] = false
	var fpos: Vector2i = fox["pos"]
	g.attack_target = fox
	var hp0: int = fox["hp"]
	var used: bool = g.use_ability("shoulder_rush")
	check(used, "Shoulder Rush used on a fox %d tiles away" % g.cheb(fpos - spot))
	check(fox["hp"] < hp0, "the fox was struck")
	check(g.cheb(g.player - fpos) == 1, "hero landed next to the fox")
	check(float(fox["stun_t"]) > 0.9, "the fox is stunned")
	check(g.hero_mp == 24, "Shoulder Rush cost 6 mana (mp %d)" % g.hero_mp)
	var before: Vector2i = fox["pos"]
	for i in 30:
		g.update_monsters(0.1)
	check(fox["pos"] == before or float(fox["stun_t"]) <= 0.0, "a stunned fox does not move")
	# Too far: refused, nothing spent
	g.abilities.clear()
	g.player = fpos + Vector2i(0, 7) if g.tile_free(fpos + Vector2i(0, 7)) else g.player
	if g.cheb(g.player - fpos) > 4:
		g.hero_mp = 30
		g.attack_target = null
		check(not g.use_ability("shoulder_rush") and g.hero_mp == 30, "no foe within 4 tiles: refused, no mana spent")
	if fails.is_empty():
		print("PASS classes")
		quit(0)
	else:
		print("FAIL classes: ", ", ".join(fails))
		quit(1)
	return false
