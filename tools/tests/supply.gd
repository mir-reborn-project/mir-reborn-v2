# T69 supply test: potions are carried (no refill on a map load or a death, belt of 20),
# the three salts (Homeward, Daylight, Drifting), death wakes you on Saltmere's plaza,
# and a save made out in the heath loads there.
#   godot --headless --path . --fixed-fps 60 -s tools/tests/supply.gd
extends SceneTree
var g
var t := 0.0
var done := false
var fails: Array[String] = []
func _initialize() -> void:
	g = load("res://main.tscn").instantiate()
	root.add_child(g)
func check(ok: bool, what: String) -> void:
	print(("ok   " if ok else "FAIL ") + what)
	if not ok:
		fails.append(what)
func _process(delta: float) -> bool:
	t += delta
	if t < 0.3 or done:
		return false
	done = true
	run()
	if fails.is_empty():
		print("PASS supply")
		quit(0)
	else:
		print("FAIL supply: ", ", ".join(fails))
		quit(1)
	return false
func read(id: String, secs: float) -> void:
	g.use_salt(id)
	g.tick_salt(secs)
func run() -> void:
	var inv = g.inv
	var I = g.Inventory
	inv.hero_class = "sellsword"     # (T100: a map load saves only once a hero is chosen, as at the start screen)
	inv.potions = 2
	inv.tonics = 1
	g.load_map("warrens", "S")
	g.load_map("saltmere", "S")
	check(inv.potions == 2 and inv.tonics == 1, "a map load refills nothing (%d, %d)" % [inv.potions, inv.tonics])
	# the belt
	inv.potions = I.BELT_MAX - 1
	check(I.BELT_MAX == 20 and I.TONIC_MAX == 20, "the belt holds 20 of each")
	check(inv.add("potion") and inv.potions == 20, "the 20th potion goes on the belt")
	check(not inv.add("potion") and inv.cannot_buy("potion") != "", "the 21st potion is refused")
	inv.potions = 3
	# salts are for sale
	inv.gold = 100
	check("salt_home" in I.Items.ware_ids(1) and "salt_day" in I.Items.ware_ids(1) and "salt_drift" in I.Items.ware_ids(1), "Odric stocks the three salts")
	check(inv.buy("salt_home") and inv.salts["salt_home"] == 1 and inv.gold == 75, "bought a Homeward Salt for 25")
	for id in I.SALT_IDS:
		inv.salts[id] = 2
	# Homeward Salt from the heath; a hit breaks it
	var heath: Vector2i = g.drift_tile()
	g.load_map("saltmere", heath)
	check(g.player == heath and g.cheb(heath - g.markers["S"]) >= 25, "standing on the heath %s" % heath)
	check(g.use_salt("salt_home") and g.salt_id == "salt_home", "reading begins")
	g.tick_salt(1.0)
	g.damage_hero(1, Color.WHITE)
	check(g.salt_id == "" and inv.salts["salt_home"] == 2 and g.player == heath, "a hit breaks the cast and spends nothing")
	g.hero_hp = g.max_hp()
	read("salt_home", 0.5)
	check(g.player == heath, "not home after half a second")
	g.tick_salt(2.0)
	check(g.map_id == "saltmere" and g.player == g.markers["S"] and inv.salts["salt_home"] == 1, "Homeward Salt lands on the plaza")
	# Drifting Salt on the heath, refused underground
	g.load_map("saltmere", "S")
	var from: Vector2i = g.player
	read("salt_drift", 3.0)
	check((g.player - from).length() >= 30.0 and g.tile_free(g.player) == false and inv.salts["salt_drift"] == 1, "Drifting Salt carries you 30+ tiles (%s -> %s)" % [from, g.player])
	g.load_map("warrens", "S")
	check(not g.use_salt("salt_drift") and inv.salts["salt_drift"] == 1, "Drifting Salt is refused underground")
	g.salt_id = ""
	# Daylight Salt from the Warrens
	check(g.use_salt("salt_day"), "Daylight Salt can be read in the Warrens")
	g.tick_salt(3.0)
	check(g.map_id == "saltmere" and g.player == g.markers["R"] and inv.salts["salt_day"] == 1, "Daylight Salt lands at the Warrens' mouth")
	check(not g.use_salt("salt_day"), "Daylight Salt is refused above ground")
	# death in the Hollow Deep
	g.load_map("hollow", "S")
	inv.potions = 3
	g.damage_hero(99999, Color.WHITE)
	check(g.hero_dead, "the hero falls")
	g.respawn_hero()
	check(g.map_id == "saltmere" and g.player == g.markers["S"] and not g.hero_dead, "dying in the Hollow Deep wakes you in Saltmere")
	check(inv.potions == 3, "death refills nothing (%d)" % inv.potions)
	# a save on the heath loads on the heath
	var spot: Vector2i = g.drift_tile()
	g.load_map("saltmere", spot)
	var other = I.new()
	other.load_save()
	check(other.saved_map == "saltmere" and other.saved_tile == spot and other.salts["salt_day"] == 1, "the save notes the heath tile %s" % spot)
	g.load_map("saltmere", "S")
	inv.saved_map = other.saved_map
	inv.saved_tile = other.saved_tile
	g.resume_position()
	check(g.map_id == "saltmere" and g.player == spot, "the save loads on the heath")
	inv.saved_map = "warrens"
	g.resume_position()
	check(g.map_id == "warrens" and g.player == g.markers["<"], "a save in a dungeon loads at its stair")
	# leave the game as the other tests expect it
	g.load_map("saltmere", "S")
	inv.potions = 5
	inv.tonics = 5
	inv.gold = 0
	for id in I.SALT_IDS:
		inv.salts[id] = 0
	inv.save()
