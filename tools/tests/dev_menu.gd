# Dev menu test (T34): every Go entry puts the hero on a free tile of the named map, Midnight
# lights the lamps, Level +1 raises level and max HP, every Spawn adds one monster, god mode
# stops damage.
#   godot --headless --path . --fixed-fps 60 -s tools/tests/dev_menu.gd
extends SceneTree
var g
var t := 0.0
var done := false
var fails: Array[String] = []
func _initialize() -> void:
	g = load("res://main.tscn").instantiate()
	root.add_child(g)
	g.daynight.paused = true
func check(ok: bool, what: String) -> void:
	print(("ok   " if ok else "FAIL ") + what)
	if not ok:
		fails.append(what)
func _process(delta: float) -> bool:
	t += delta
	if t < 0.5 or done:
		return false
	done = true
	var d = g.dev_menu
	check(d != null and not d.visible, "dev menu exists and starts closed")
	d.toggle()
	check(d.visible, "Dev button opens the panel")
	d.toggle()
	for e: Dictionary in d.go_entries:
		d.go_to(e)
		var ok: bool = g.map_id == e["map"] and not g.is_solid(g.player) and g.player == g.target
		check(ok, "Go '%s' -> %s %s" % [e["label"], g.map_id, g.player])
	d.go_to(d.go_entries[0])
	check(g.map_id == "saltmere", "back in Saltmere")
	d.set_time(0.0)
	check(g.daynight.lamps_on(), "Midnight: lamps on")
	d.set_time(0.5)
	check(not g.daynight.lamps_on(), "Noon: lamps off")
	var lv: int = g.inv.level
	var hp: int = g.max_hp()
	d.level_change(1)
	check(g.inv.level == lv + 1 and g.max_hp() > hp, "Level +1 raises level and max HP")
	d.level_change(-1)
	check(g.inv.level == lv, "Level -1 returns")
	var gold: int = g.inv.gold
	d.add_gold(1000)
	check(g.inv.gold == gold + 1000, "Gold +1000")
	for id: String in d.MonsterTypes.TYPES:
		var n: int = g.monsters.size()
		d.spawn(id)
		check(g.monsters.size() == n + 1, "Spawn " + id)
	g.god_mode = true
	g.hero_hp = g.max_hp()
	g.damage_hero(50, Color.WHITE)
	check(g.hero_hp == g.max_hp(), "god mode blocks damage")
	if fails.is_empty():
		print("PASS dev menu")
		quit(0)
	else:
		print("FAIL dev menu: ", ", ".join(fails))
		quit(1)
	return false
