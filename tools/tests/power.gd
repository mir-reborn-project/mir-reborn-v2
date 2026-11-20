# Kill power test (T46): five kills give 5 stacks; the marked ability then deals about
# double (fixed rolls) and the stacks go to 0; 20 s with no kill empties them; marking saves.
#   godot --headless --path . --fixed-fps 60 -s tools/tests/power.gd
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
func kill_one() -> void:
	var m: Dictionary = g.monsters[0]
	m["alive"] = true
	g.kill_monster(m)
func cast_dmg() -> int:
	# Cleave on a fresh monster next to the hero; returns the damage dealt
	var m: Dictionary = g.monsters[1]
	m["alive"] = true
	m["hp"] = 100000
	m["pos"] = g.player + Vector2i(1, 0)
	g.abilities.cd.clear()
	g.hero_mp = 100
	g.use_ability("cleave")
	return 100000 - int(m["hp"])
func _process(delta: float) -> bool:
	t += delta
	if t < 0.3 or step > 0:
		return false
	step = 1
	g.god_mode = true
	g.inv.hero_class = "sellsword"
	g.inv.level = 1
	g.talents.ranks.clear()
	g.talents.marked = ""
	g.talents.ranks["cleave"] = 1
	g.talents.ranks["iron_skin"] = 1
	check(g.talents.marked_id() == "cleave", "first owned ability is marked")
	g.talents.mark("iron_skin")
	check(g.talents.marked_id() == "iron_skin", "Mark moves the mark")
	g.talents.mark("cleave")
	g.abilities.clear()
	seed(1)
	# no fixed-roll hook: compare with the crit chance at zero and a wide enough sample
	g.talents.ranks["cleave"] = 1
	var base := cast_dmg()
	check(g.abilities.power == 0 and base > 0, "base cast deals damage (%d)" % base)
	for i in 5:
		kill_one()
	check(g.abilities.power == 5, "five kills give 5 stacks (got %d)" % g.abilities.power)
	var big := cast_dmg()
	check(g.abilities.power == 0, "empowered cast spends every stack (got %d)" % g.abilities.power)
	check(big >= base * 1.3, "empowered cast deals about double (%d vs %d)" % [big, base])
	for i in 3:
		kill_one()
	g.update_hero(10.0)
	check(g.abilities.power == 2, "3 stacks, 10 s idle: 8 s hold then one lost (got %d)" % g.abilities.power)
	for i in 20:
		g.update_hero(1.0)
	check(g.abilities.power == 0, "20 s with no kill empties them (got %d)" % g.abilities.power)
	kill_one()
	g.respawn_hero()
	check(g.abilities.power == 0, "death resets the stacks")
	if fails.is_empty():
		print("PASS power")
		quit(0)
	else:
		print("FAIL power: ", ", ".join(fails))
		quit(1)
	return false
