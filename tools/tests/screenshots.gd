# Screenshot tour of Saltmere, then the Warrens. Saves PNGs into $SHOT_DIR (default /tmp).
#   SHOT_DIR=/tmp/shots xvfb-run -s "-screen 0 1280x720x24" godot --path . --rendering-driver opengl3 --resolution 1280x720 -s tools/tests/screenshots.gd
extends SceneTree
const TOWN := preload("res://data/maps.gd").TOWN    # T65: Saltmere is a province; its town stands at TOWN
var g
var t := 0.0
var step := 0
var spots := [["w_plaza", Vector2i(22, 55) + TOWN], ["w_market", Vector2i(20, 49) + TOWN], ["w_docks", Vector2i(30, 67) + TOWN], ["w_lighthouse", Vector2i(60, 61) + TOWN], ["w_behind", Vector2i(12, 58) + TOWN], ["w_shore", Vector2i(62, 67) + TOWN], ["w_woods", Vector2i(12, 9) + TOWN], ["w_merchant", Vector2i(26, 55) + TOWN], ["w_behind_house", Vector2i(30, 45) + TOWN], ["w_gear", Vector2i(21, 56) + TOWN], ["w_street", Vector2i(49, 54) + TOWN], ["w_inn", Vector2i(38, 53) + TOWN], ["h_8_59", Vector2i(14, 66) + TOWN], ["h_48_44", Vector2i(55, 52) + TOWN], ["h_11_44", Vector2i(18, 52) + TOWN], ["h_27_46", Vector2i(34, 53) + TOWN], ["hn_8_59", Vector2i(14, 66) + TOWN], ["hn_48_44", Vector2i(55, 52) + TOWN], ["hn_11_44", Vector2i(18, 52) + TOWN], ["hn_27_46", Vector2i(34, 53) + TOWN]]   # h_*: T88, the plaza's houses 1:1 (hero past the front corner, HUD hidden, camera lifted 230 px)
var next_at := 1.0
var start_screen: Control
func _initialize() -> void:
	g = load("res://main.tscn").instantiate()
	root.add_child(g)
	g.daynight.paused = true
	g.daynight.time = 0.5   # noon, so the shots stay the same
func snap(name: String) -> void:
	var dir := OS.get_environment("SHOT_DIR")
	if dir.is_empty():
		dir = "/tmp"
	root.get_texture().get_image().save_png(dir.path_join(name + ".png"))
	print("saved ", name, " npcs=", g.npcs.size(), " monsters=", g.monsters.size(), " walls+props=", g.wall_nodes.size(), " fps=", Engine.get_frames_per_second())
func put(p: Vector2i) -> void:
	g.player = p; g.draw_grid = Vector2(p); g.target = p
func _process(delta: float) -> bool:
	t += delta
	if t < next_at:
		return false
	if start_screen == null and step == 0 and not has_meta("s_start"):
		set_meta("s_start", true)   # s_start: the start screen over the wood
		start_screen = g.show_start_screen()
		next_at = t + 0.6
		return false
	if start_screen != null:
		snap("s_start")
		start_screen.done.emit("")   # Begin without touching the save
		start_screen = null
		next_at = t + 0.3
		return false
	if step < spots.size():
		if g.player != spots[step][1]:
			if spots[step][0] == "w_gear":
				# set directly, so the save file is untouched
				g.inv.equipped["armour"] = "studded_leather"
				g.inv.equipped["weapon"] = "ashwood_sabre"
				g.inv.changed.emit()
			if spots[step][0].begins_with("h") and g.map_id != "saltmere":
				g.load_map("saltmere", "S")   # w_inn leaves the hero on the inn's step
			put(spots[step][1])
			g.daynight.time = 0.0 if spots[step][0].begins_with("hn_") else 0.5   # T90: hn_* are the houses at midnight
			if spots[step][0].begins_with("h"):
				g.hud.visible = false
				g.camera.offset = Vector2(0, -230)
			next_at = t + 1.2
			return false
		snap(spots[step][0])
		if spots[step][0].begins_with("h"):
			g.hud.visible = true
			g.camera.offset = Vector2.ZERO
		step += 1
		next_at = t + 0.1
		return false
	if step == spots.size():
		# the trade panel, as it opens next to the merchant (w_inn stands on the inn's portal step: come back out)
		if g.map_id != "saltmere":
			g.load_map("saltmere", "S")
		put(Vector2i(27, 54) + TOWN)
		for n in g.npcs:
			if n["kind"] == "merchant":
				g.open_shop(n)
		# sample loot to show (set directly, so the save file is untouched)
		g.inv.gold = 137
		g.inv.bag.assign(["studded_leather", "dens_fang", "rusty_sword", "emberhide_vest", "mending_ring", "padded_tunic"])
		g.shop_ui._select({"sell": 0})
		step += 1
		next_at = t + 1.2
		return false
	if step == spots.size() + 1:
		snap("w_shop")
		step += 1
		next_at = t + 0.1
		return false
	if step == spots.size() + 2:
		# the quest window on the offer
		g.shop_ui.visible = false
		g.quests.reset()
		for n in g.npcs:
			if g.NPC_TYPES[n["kind"]].get("quest", "") == "hale":
				put(n["pos"] + Vector2i(1, 1))
				g.talk_to_giver(n)
		step += 1
		next_at = t + 0.8
		return false
	if step == spots.size() + 3:
		snap("w_quest")
		g.quest_ui.close()
		step += 1
		g.load_map("warrens", "S")
		next_at = t + 1.2
		return false
	# the Warrens: entrance hall, central cavern, boss chamber
	var dungeon := [["d_entrance", Vector2i(5, 3)], ["d_cavern", Vector2i(20, 14)], ["d_boss_room", Vector2i(20, 27)]]
	var k: int = step - spots.size() - 4
	if k < dungeon.size():
		if g.player != dungeon[k][1]:
			put(dungeon[k][1])
			next_at = t + 1.2
			return false
		snap(dungeon[k][0])
		step += 1
		next_at = t + 0.1
		return false
	if step == spots.size() + 4 + dungeon.size():
		# midnight in Saltmere, next to the lamppost nearest the plaza
		g.load_map("saltmere", "S")
		g.daynight.time = 0.0
		var best := Vector2i(22, 55) + TOWN
		var bd := 1e9
		for y in g.map_h:
			for x in g.map_w:
				if g.map_def["rows"][y][x] == "l" and Vector2(x - 22 - TOWN.x, y - 55 - TOWN.y).length() < bd:
					bd = Vector2(x - 22 - TOWN.x, y - 55 - TOWN.y).length()
					best = Vector2i(x + 1, y + 1)
		put(best)
		step += 1
		next_at = t + 1.5
		return false
	if step == spots.size() + 5 + dungeon.size():
		snap("w_night")
		step += 1
		g.load_map("inn", "S")
		put(Vector2i(4, 6))
		next_at = t + 1.5
		return false
	if step == spots.size() + 6 + dungeon.size():
		snap("i_inn")
		step += 1
		g.load_map("cottage_west", "S")
		put(Vector2i(3, 5))
		next_at = t + 1.5
		return false
	if step == spots.size() + 7 + dungeon.size():
		snap("i_cottage")
		step += 1
		g.load_map("townhouse_north", "S")
		put(Vector2i(4, 6))
		next_at = t + 1.5
		return false
	if step == spots.size() + 8 + dungeon.size():
		snap("i_townhouse")
		step += 1
		next_at = t + 0.1
		return false
	quit()
	return false
