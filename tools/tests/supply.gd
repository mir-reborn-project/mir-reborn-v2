# T69 supply test: potions are carried (no refill on a map load or a death, belt of 20),
# the three salts (Homeward, Daylight, Drifting), death wakes you in the salt chapel (T204),
# and a save made out in the heath loads there. T169: Continue through a real save, a fresh game and the start screen;
# three sizes of potion and tonic on one belt, and packs of six that stack in the bag and open there at a second tap;
# no Drifting Salt into shut-in ground; Daylight Salt from every floor; a salt, the boat and a rush in the middle of a step.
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
	finish()
	return false
func finish() -> void:
	run()
	sizes()
	packs()
	drift()
	mouths()
	await on_the_run()
	await continues()
	if fails.is_empty():
		print("PASS supply")
		quit(0)
	else:
		print("FAIL supply: ", ", ".join(fails))
		quit(1)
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
	check(g.map_id == "saltmere" and g.player == g.markers["chapel"] and not g.hero_dead, "dying in the Hollow Deep wakes you in the salt chapel by Saltmere")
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
	check(g.map_id == "warrens" and g.player == g.markers["S"], "a save on a dungeon's first floor loads at its start")
	# leave the game as the other tests expect it
	g.load_map("saltmere", "S")
	inv.potions = 5
	inv.tonics = 5
	inv.gold = 0
	for id in I.SALT_IDS:
		inv.salts[id] = 0
	inv.save()

func empty_belt() -> void:
	g.inv.potions = 0
	g.inv.tonics = 0
	for id: String in g.inv.bigger:
		g.inv.bigger[id] = 0

# Owner request, 2027-01-02: small, medium and large, sharing the belt; the ring drinks the one that fits
func sizes() -> void:
	var inv = g.inv
	var I = g.Inventory
	for kind: String in I.DRINKS:
		var small: String = I.DRINKS[kind][0]
		for id: String in I.DRINKS[kind]:
			check(I.info(id)["slot"] == kind and I.buy_price(id) * I.gives(small) == I.buy_price(small) * I.gives(id), "%s: a gold buys as much in any size" % id)
			var pack := id + "_pack"
			check(I.info(pack)["holds"] == id and I.info(pack)["count"] == 6 and I.buy_price(pack) == 6 * I.buy_price(id), "%s holds six and costs six" % pack)
			for it: String in [id, pack]:
				check(g.item_icon(it) != null and g.item_icon(it).get_width() >= 96, "%s has its picture" % it)
				check(it in I.Items.ware_ids(15), "Odric stocks %s" % it)
	check(g.item_icon("potion").atlas == g.item_icon("potion_large") and g.item_icon("potion").get_width() > g.item_icon("potion_medium").get_width(), "three sizes, one picture, the small one with the most air round it")
	check(not "potion_medium" in I.Items.ware_ids(4) and "potion_medium" in I.Items.ware_ids(5) and "potion_large_pack" in I.Items.ware_ids(9), "the bigger ones come with the levels")
	for rarity: String in I.Items.RARITY:
		check(not I.Items.elite_pool(rarity, true).any(func(id: String) -> bool: return I.info(id)["slot"] in ["pack", "potion", "tonic"]), "no elite's %s find is a bottle" % rarity)
	check(I.Items.ware_ids(15).all(func(id: String) -> bool: return g.item_icon(id) != null), "nothing Odric sells is a blank slot")
	g.hud.salt_button.pressed.emit()
	check(g.hud.salt_panel.visible and g.hud.salt_rows["salt_day"].icon == g.item_icon("salt_day"), "the Salts ring's list shows them")
	g.close_panels()
	empty_belt()
	inv.potions = 10
	inv.bigger["potion_medium"] = 9
	check(inv.add("potion_large") and inv.on_belt("potion") == 20, "the sizes share the belt")
	check(not inv.add("potion") and not inv.add("potion_medium") and inv.cannot_buy("potion_large") != "" and inv.add("tonic"), "20 in all is full, and the tonics have their own 20")
	check([10, 25, 49, 50, 99, 100, 300].map(func(n: int) -> String: return inv.next_drink("potion", n)) == ["potion", "potion", "potion", "potion_medium", "potion_medium", "potion_large", "potion_large"], "he drinks the largest that all goes in")
	check(inv.next_drink("potion", 55, 1.2) == "potion" and inv.next_drink("potion", 60, 1.2) == "potion_medium", "Brine Blood counts in it")
	empty_belt()
	check(inv.next_drink("potion", 50) == "", "an empty belt pours nothing")
	inv.bigger["potion_large"] = 2
	check(inv.next_drink("potion", 5) == "potion_large", "with large ones alone he drinks a large one")
	inv.level = 12
	g.hero_dead = false
	g.hero_hp = g.max_hp() - 120
	g.potion_cd = 0.0
	g.update_ui(0.016)
	check(g.hud.potion_count.text == "2" and g.hud.potion_art.texture == g.item_icon("potion_large"), "the ring counts every size and shows the one he would drink")
	g.drink_potion()
	check(g.hero_hp == g.max_hp() - 20 and inv.held("potion_large") == 1, "a large potion heals 100 (%d of %d)" % [g.hero_hp, g.max_hp()])
	inv.bigger["tonic_medium"] = 1
	g.hero_mp = 0
	g.potion_cd = 0.0
	var full: int = g.max_mp()
	g.drink_tonic()
	check(g.hero_mp == mini(60, full) and inv.on_belt("tonic") == 0, "a medium tonic restores 60 mana (%d of %d)" % [g.hero_mp, full])
	inv.level = 1
	g.hero_hp = g.max_hp()
	g.hero_mp = g.max_mp()

func packs() -> void:
	var inv = g.inv
	var I = g.Inventory
	var ui = g.bag_ui
	empty_belt()
	inv.clear_bag()
	inv.gold = 1000
	inv.potions = 3
	check(inv.buy("potion_pack") and inv.buy("potion_pack") and inv.gold == 280, "two packs bought for 720")
	inv.add("ashwood_sabre")
	check(inv.bag == ["potion_pack", "ashwood_sabre"] and inv.count_of("potion_pack") == 2 and inv.potions == 3, "they stack in one slot of the bag, still shut")
	var other = I.new()
	inv.bigger["tonic_large"] = 4
	inv.save()
	other.load_save()
	check(other.count_of("potion_pack") == 2 and other.held("tonic_large") == 4 and other.potions == 3, "the stack and the sizes are saved")
	g.toggle_bag()
	ui.bag_buttons[0].pressed.emit()
	check(inv.potions == 3 and ui.action_button.text == "Open" and not ui.action_button.disabled, "a first tap reads the pack")
	ui.bag_buttons[1].pressed.emit()
	ui.bag_buttons[0].pressed.emit()
	check(inv.potions == 3, "a tap elsewhere between the two opens nothing")
	ui.bag_buttons[0].pressed.emit()
	check(inv.potions == 9 and inv.count_of("potion_pack") == 1 and ui.details.text.contains("6 Small Healing Potions"), "a second tap opens one: six on the belt (%d)" % inv.potions)
	ui.bag_buttons[0].pressed.emit()
	check(inv.potions == 9 and ui.selected == {"bag": 0}, "a third tap only reads the next")
	inv.potions = 15
	ui.refresh()
	check(ui.action_button.disabled and ui.details.text.contains("room for only 5 more"), "with room for five it says so")
	ui.bag_buttons[0].pressed.emit()
	check(inv.potions == 15 and inv.count_of("potion_pack") == 1, "and stays shut: nothing is lost")
	inv.potions = 14
	ui.refresh()
	ui._on_action()
	check(inv.potions == 20 and inv.bag == ["ashwood_sabre"], "Open does the same, and the last pack frees its slot")
	ui.bag_buttons[0].pressed.emit()
	ui.bag_buttons[0].pressed.emit()
	check(inv.bag == ["ashwood_sabre"] and inv.worn("weapon") != "ashwood_sabre", "a second tap on a sword does nothing")
	g.toggle_bag()
	# an old save, from before the sizes
	var f := FileAccess.open(I.SAVE_PATH, FileAccess.WRITE)
	f.store_string(JSON.stringify({"potions": 7, "tonics": 2, "bag": []}))
	f.close()
	other = I.new()
	other.load_save()
	check(other.potions == 7 and other.on_belt("potion") == 7 and other.on_belt("tonic") == 2, "an old save's potions are small ones")
	empty_belt()
	inv.clear_bag()
	inv.potions = 5
	inv.tonics = 5
	inv.gold = 0
	inv.save()

# T169 (1.2): open ground with no way out. T172: found, not typed (the crags' tops and ledges; it moves with the land)
var POCKET := Vector2i(-1, -1)
func pocket() -> Vector2i:
	var seen := {g.markers["S"]: true}
	var todo: Array[Vector2i] = [g.markers["S"]]
	while not todo.is_empty():
		var c: Vector2i = todo.pop_back()
		for d: Vector2i in [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1), Vector2i(1, 1), Vector2i(-1, 1), Vector2i(1, -1), Vector2i(-1, -1)]:
			var n := c + d
			if n.x >= 0 and n.y >= 0 and n.x < g.map_w and n.y < g.map_h and not seen.has(n) and not g.is_solid(n):
				seen[n] = true
				todo.append(n)
	for y in range(8, g.map_h - 8):
		for x in range(8, g.map_w - 8):
			if not seen.has(Vector2i(x, y)) and g.tile_free(Vector2i(x, y)):
				return Vector2i(x, y)
	return Vector2i(-1, -1)

func drift() -> void:
	g.load_map("saltmere", "S")
	POCKET = pocket()
	var home: Vector2i = g.markers["S"]
	check(g.tile_free(POCKET) and g.astar.get_id_path(POCKET, home).is_empty(), "the pocket at %s is free ground with no way to the plaza" % POCKET)
	if g.has_method("drift_ok"):
		check(not g.drift_ok(POCKET), "Drifting Salt offered %s refuses it" % POCKET)
	var stuck := 0
	for i in int(OS.get_environment("DRIFTS")) if OS.has_environment("DRIFTS") else 200:
		var t: Vector2i = g.drift_tile()
		if g.astar.get_id_path(t, home).is_empty():
			stuck += 1
	check(stuck == 0, "every tile the Drifting Salt picks has a way to the plaza (%d without)" % stuck)

# T169 (1.8)
func mouths() -> void:
	var want := {"warrens": ["saltmere", "R"], "hollow": ["saltmere", "E"]}
	var ids: Array = g.world.Dungeons.FLOORS.keys() + ["warrens_den", "hollow_chamber"]
	for id: String in ids:
		var def: Dictionary = g.Maps.MAPS.get(id, g.world.Dungeons.FLOORS.get(id, {}))
		check(def.get("mouth", []) == want["hollow" if id.begins_with("hollow") else "warrens"], "%s knows its dungeon's mouth" % id)
	g.load_map("hollow_2", "u")
	g.inv.salts["salt_day"] = 1
	g.salt_id = ""
	read("salt_day", 3.0)
	check(g.map_id == "saltmere" and g.player == g.markers["E"], "Daylight Salt from the Ossuary lands at the Hollow Deep's mouth (%s %s)" % [g.map_id, g.player])

func frames(n: int) -> void:
	for i in n:
		await process_frame

# Sets the hero walking to a tile `off` from where he stands and returns once he is in the middle of a step.
func mid_step(off: Vector2i) -> void:
	g.target = g.player + off
	for i in 30:
		await process_frame
		if g.moving:
			break
	check(g.moving, "he is on the move")

# T169 (1.9): what ends a walk in the middle of a step leaves the view on the hero
func on_the_run() -> void:
	g.load_map("warrens", "S")
	g.inv.salts["salt_home"] = 1
	var far: Vector2i = g.player
	for d: Vector2i in [Vector2i(4, 0), Vector2i(-4, 0), Vector2i(0, 4), Vector2i(0, -4)]:
		if g.tile_free(g.player + d):
			far = d
	await mid_step(far)
	read("salt_home", 3.0)
	await frames(40)
	check(g.map_id == "saltmere" and g.draw_grid.distance_to(Vector2(g.player)) < 0.01, "a Homeward Salt read on the run: the view is on the hero (drawn at %s, he is at %s)" % [g.draw_grid, g.player])
	g.load_map("saltmere", "S")
	await mid_step(Vector2i(3, 0))
	var quay: Vector2i = g.boat.landing(g.map_def["boatmen"][0]["to"])
	g.boat.land(quay)
	await frames(40)
	check(g.player == quay and g.draw_grid.distance_to(Vector2(quay)) < 0.01, "the boat lands him in the middle of a step: the view is on the hero (%s, %s)" % [g.draw_grid, g.player])
	g.load_map("warrens", "S")
	var at: Vector2i = g.player
	var m: Dictionary = g.spawn_monster("ashen", at + far, false, false, false, 0.0)
	await mid_step(-far.sign() if g.tile_free(at - far.sign()) else Vector2i(far.y, far.x).sign())
	g.rush_to(m)
	await frames(40)
	check(g.cheb(g.player - m["pos"]) <= 1 and g.draw_grid.distance_to(Vector2(g.player)) < 0.01, "Shoulder Rush in the middle of a step: the view is on the hero (%s, %s)" % [g.draw_grid, g.player])

# T169 (1.1): he stands at `at` of `map`, the game is closed and opened again, and Continue is pressed.
func continued(map: String, at) -> void:
	g.inv.hero_class = "sellsword"
	g.load_map(map, at)      # (a map load saves)
	g.queue_free()
	await frames(3)
	g = load("res://main.tscn").instantiate()
	root.add_child(g)
	await frames(3)
	var s: Control = g.show_start_screen()
	await frames(3)
	check(s.has_class, "Continue is offered")
	s.begin_button.pressed.emit()
	await frames(50)         # the fade (30), and a while for a door to take him

func continues() -> void:
	g.load_map("saltmere", "S")
	var spot: Vector2i = g.drift_tile()
	while g.astar.get_id_path(spot, g.markers["S"]).is_empty():
		spot = g.drift_tile()
	await continued("saltmere", spot)
	check(g.map_id == "saltmere" and g.player == spot, "Continue on the heath: %s, saved at %s" % [g.player, spot])
	await continued("saltmere", POCKET)
	check(g.map_id == "saltmere" and g.player == g.markers["S"], "Continue in the shut-in pocket: the plaza (%s)" % g.player)
	for e: Array in [["warrens", "S"], ["warrens_2", "u"], ["warrens_den", "u"]]:
		await continued(e[0], ">" if e[0] != "warrens_den" else "S")
		check(g.map_id == e[0] and g.player == g.markers.get(e[1], Vector2i(-1, -1)), "Continue in %s: at its %s (%s %s)" % [e[0], e[1], g.map_id, g.player])
	g.load_map("saltmere", "S")
	g.inv.hero_class = "sellsword"
	g.inv.save()
