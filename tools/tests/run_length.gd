# How long v0.1 is (T186; not in run_all.sh). A bot plays a new Sellsword with no Dev menu, the game's own gold,
# drops, potions and lessons, and times it on the game's clock: Hale's chain and Tolvar's, the Warrens to Old Ember,
# the Hollow Deep to Vael, back to town to sell, buy and learn when potions run low or a lesson is due.
# Three parts, each under ten minutes of wall time; each writes the saves the next one starts from:
#   for p in province warrens hollow; do godot --headless --path . --fixed-fps 60 -s tools/tests/run_length.gd -- $p; done
# Saves and results go to $LEN_DIR (default user://run_length); `-- report` prints the table from them. To rerun
# parts side by side, give each its own XDG_DATA_HOME and a shared LEN_DIR that already holds the saves.
# A place where the hero dies three times is finished on god mode (the game's own kill times and XP, "worked out"),
# and so is a walk that sticks (carried at STEP_TIME a tile). T203: before each dungeon he has Marta's word (the walk to the Gull is not timed, her window
# is), so he goes down as one of four. Hesketh's bounties and the stones are not played.
extends SceneTree

# A person reads what the bot does not: added per panel opened (each quest handed in or taken counts), in seconds.
const READ_SHOP := 15.0
const READ_TRAINER := 20.0
const READ_QUEST := 20.0
const READ_TALENT := 15.0
const READ_MARTA := 25.0      # and the way to her bar and back
const PERSON := 1.5            # a person is not a bot: the total is also given at this multiple

const PARTS := ["province", "warrens", "hollow"]
const SAVES := ["save.json", "quests.json", "talents.json", "skills.json"]
const BUILD := "reaper"        # talent points in this Sellsword build's order (data/builds.gd)
const POTIONS_WANTED := 10
const POTIONS_LOW := 3
const PART_CAP := 6.0 * 3600.0 # game seconds; a part past this is broken, not long
const Builds := preload("res://data/builds.gd")
const Items := preload("res://data/items.gd")
const Skills := preload("res://data/skills.gd")

var g
var dir := ""
var part := ""
var candle_gold := 0      # T211: what he paid for light this part
var rows: Array = []
var row: Dictionary = {}
var clock := 0.0               # game seconds this part
var was_dead := false
var deaths_at := {}
var worked := {}               # places carried through on god mode after three deaths


func _initialize() -> void:
	dir = OS.get_environment("LEN_DIR")
	if dir == "":
		dir = OS.get_user_data_dir() + "/run_length"
	DirAccess.make_dir_recursive_absolute(dir)
	var args := OS.get_cmdline_user_args()
	part = args[0] if not args.is_empty() else "province"
	if part == "report":
		_report()
		quit()
		return
	var from := PARTS.find(part) - 1
	for f: String in SAVES:
		DirAccess.remove_absolute(OS.get_user_data_dir() + "/" + f)
		if from >= 0:
			var src := "%s/after_%s/%s" % [dir, PARTS[from], f]
			if FileAccess.file_exists(src):
				DirAccess.copy_absolute(src, OS.get_user_data_dir() + "/" + f)
	if from >= 0 and not FileAccess.file_exists("%s/after_%s/save.json" % [dir, PARTS[from]]):
		print("FAIL run_length: no saves from '%s' in %s; run it first" % [PARTS[from], dir])
		quit(1)
		return
	g = load("res://main.tscn").instantiate()
	root.add_child(g)
	_run.call_deferred()


func _run() -> void:
	await process_frame
	if g.inv.hero_class == "":
		g.inv.hero_class = "sellsword"
		g.refresh_hero_look()
		g.rebuild_ability_row()
		g.hero_hp = g.max_hp()
		g.hero_mp = g.max_mp()
	match part:
		"province":
			await _province()
		"warrens":
			await _dungeon("hale", "warrens", "D", "Warrens")
		"hollow":
			_open("Tolvar, in town")
			await _quest_visit("tolvar")
			await _dungeon("tolvar", "hollow", "F", "Hollow")
	_close()
	_save_part()
	_report()
	print("PASS run_length %s" % part)
	quit()


# ---- the three parts ------------------------------------------------------------------------------------------

func _province() -> void:
	_open("Hale and the foxes")
	await _quest_visit("hale")
	while not g.quests.is_complete("hale", 0):
		if g.map_id != "saltmere":
			await _tick()
			continue
		await _town_if_due()
		var fox = _nearest_monster("fox")
		if fox == null:
			await _walk(g.markers["S"], 2)
			await _wait(5.0)
			continue
		await _fight_one(fox)
	await _quest_visit("hale")   # paid, and "Into the Warrens" taken


# Goes down until the dungeon's boss is dead and the chain is paid. A death (or a trip to town) starts again at the mouth.
func _dungeon(chain: String, mouth: String, marker: String, title: String) -> void:
	var done := false
	while not done:
		if clock > PART_CAP:
			print("FAIL run_length: the %s did not end in %.0f h of game time" % [title, PART_CAP / 3600.0])
			quit(1)
			return
		if g.map_id == "saltmere":
			await _town_if_due()
			_open("Walk to the %s" % title, row.get("name", "") != "Walk to the %s" % title)
			if g.party.sent_to() != mouth:
				g.party.meet()
				g.inv.party["to"] = mouth
				g.inv.party["done"] = false
				row["read"] += READ_MARTA
			await _walk_into(g.markers[marker], mouth)
			continue
		if not g.map_id.begins_with(mouth):
			await _tick()
			continue
		var floor_id: String = g.map_id
		if _boss() == null and _trip_due() and g.inv.salts.get("salt_home", 0) > 0:
			await _salt_home()   # decided on the stair, before this floor's row opens
			continue
		var floor_row := "%s: %s" % [title, g.map_def.get("name", floor_id)]
		_open(floor_row, str(row.get("name", "")).trim_suffix(" (again)") != floor_row)
		g.god_mode = worked.has(floor_id)
		if worked.has(floor_id):
			row["worked"] = true
		var boss = _boss()
		if boss != null:
			done = await _boss_fight(boss)
		else:
			var down := _stair_down()
			if down.x < 0:
				print("FAIL run_length: no stair down and no boss on %s" % floor_id)
				quit(1)
				return
			await _hunt_quest(chain)
			if g.map_id == floor_id:
				await _walk_into(down, "")
		g.god_mode = false
	_open("Home from the %s" % title)
	await _town_visit()
	for i in 3:
		await _quest_visit(chain)


# A kill quest that wants a kind on this floor: hunt it before going down.
func _hunt_quest(chain: String) -> void:
	var here: String = g.map_id
	while g.map_id == here and g.quests.started(chain):
		var i: int = g.quests.current(chain)
		if i < 0:
			return
		var want := ""
		for k in range(i, g.quests.list(chain).size()):
			var q: Dictionary = g.quests.list(chain)[k]
			if q["kind"] == "kill" and not g.quests.is_complete(chain, k):
				want = q["target"]
		var m = null if want == "" else _nearest_monster(want)
		if m == null:
			return
		await _fight_one(m)


func _boss_fight(boss: Dictionary) -> bool:
	var here: String = g.map_id
	while g.map_id == here and boss["alive"]:
		if g.attack_target == null or not g.attack_target["alive"]:
			g.attack_target = _engaged(3)
			if g.attack_target == null:
				g.attack_target = boss
		await _tick()
	if boss["alive"]:
		return false
	while g.map_id == here and not g.ground_items.is_empty():
		var items: int = g.ground_items.size()
		if not await _walk(g.ground_items[0]["tile"], 0) or g.ground_items.size() == items:
			break
	_equip_best()
	for p: Dictionary in g.portals:
		if p.get("needs_clear", false) and g.map_id == here:
			await _walk_into(p["tile"], "")
	return true


# ---- town ----------------------------------------------------------------------------------------------------

func _npc(kind: String):
	for n: Dictionary in g.npcs:
		if n["kind"] == kind:
			return n
	return null


# Walks up to the NPC the way a tap does, until the panel is open. False if he can't (the hero died on the way, say).
func _visit(kind: String, field: String, panel: String) -> bool:
	if g.map_id != "saltmere":
		return false
	if _npc(kind) == null:
		await _walk(g.markers["S"], 2)
	var n = _npc(kind)
	if n == null:
		print("FAIL run_length: no %s in Saltmere" % kind)
		return false
	var t0 := clock
	while not g.get(panel).visible:
		if clock - t0 > 300.0 or g.hero_dead or g.map_id != "saltmere":
			return false
		var foe = _engaged(3)
		if foe != null:
			g.attack_target = foe
		elif g.get(field) == null:
			g.set(field, n)
		await _tick()
	return true


func _quest_visit(chain: String) -> void:
	var kind := "questgiver" if chain == "hale" else "gravedigger"
	for i in 20:
		if await _visit(kind, "quest_with", "quest_ui"):
			break
		await _wait(5.0)
	if not g.quest_ui.visible:
		return
	while g.quest_ui.complete_button.visible:
		row["read"] += READ_QUEST
		g.quest_ui.complete_button.pressed.emit()
		await _tick()
	if g.quest_ui.accept_button.visible:
		row["read"] += READ_QUEST
		g.quest_ui.accept_button.pressed.emit()
	g.quest_ui.close()
	_spend_talents()


func _lesson_due() -> String:
	for l: Dictionary in g.skills.lessons():
		if g.skills.why_not(l["id"], g.inv) == "":
			return l["id"]
	return ""


func _trip_due() -> bool:
	return _lesson_due() != "" or (g.inv.lights["candle"] < 2 and g.inv.gold >= 2 * g.Inventory.buy_price("light_candle")) or (g.inv.on_belt("potion") < POTIONS_LOW and g.inv.gold >= 3 * g.Inventory.buy_price("potion"))


func _town_if_due() -> void:
	if g.map_id == "saltmere" and (_trip_due() or g.inv.bag.size() >= 12):
		var back := row
		_open("Town: sell, buy, learn")
		await _town_visit()
		if not back.is_empty():
			_open(back["name"])


func _town_visit() -> void:
	row["trips"] += 1
	_equip_best()
	if await _visit("merchant", "trade_with", "shop_ui"):
		row["read"] += READ_SHOP
		for i in range(g.inv.bag.size() - 1, -1, -1):
			while i < g.inv.bag.size():
				g.inv.sell(i)
		# a lesson's price is put by first, then salts to get home on, potions, then any better gear
		var keep := 0
		for l: Dictionary in g.skills.lessons():
			if not g.skills.knows(l["id"]) and int(l["level"]) <= g.inv.level:
				keep = int(l["gold"])
				break
		while g.inv.salts.get("salt_home", 0) < 2 and g.inv.gold - keep >= g.Inventory.buy_price("salt_home"):
			g.inv.buy("salt_home")
		while g.inv.lights["candle"] < 10 and g.inv.gold - keep >= g.Inventory.buy_price("light_candle"):   # T211
			g.inv.buy("light_candle")
			candle_gold += g.Inventory.buy_price("light_candle")
		while g.inv.on_belt("potion") < POTIONS_WANTED and g.inv.gold - keep >= g.Inventory.buy_price("potion"):
			g.inv.buy("potion")
		while g.inv.on_belt("tonic") < 5 and g.inv.gold - keep >= g.Inventory.buy_price("tonic"):
			g.inv.buy("tonic")
		for id: String in Items.ware_ids(g.inv.level):
			var slot: String = Items.ITEMS[id]["slot"]
			if slot in g.Inventory.SLOTS and _score(id) > _score(g.inv.equipped[slot]) * 1.2 and g.inv.gold - keep >= g.Inventory.buy_price(id):
				g.inv.buy(id)
				_equip_best()
		g.shop_ui.visible = false
	if _lesson_due() != "" and await _visit("trainer_sellsword", "train_with", "train_ui"):
		row["read"] += READ_TRAINER
		while _lesson_due() != "":
			g.skills.learn(_lesson_due(), g.inv)
		g.train_ui.close()
	_spend_talents()


func _salt_home() -> void:
	var t0 := clock
	while g.map_id != "saltmere" and clock - t0 < 30.0 and not g.hero_dead:
		if g.salt_id == "":
			g.attack_target = null
			g.stand_here()
			g.use_salt("salt_home")
		await _tick()


func _score(id: String) -> float:
	if id == "":
		return 0.0
	var it: Dictionary = Items.ITEMS[id]
	var d: Array = it.get("dmg", [0, 0])
	return (float(d[0]) + float(d[1])) * 4.0 + float(it.get("hp", 0)) + float(it.get("regen", 0.0)) * 15.0


func _equip_best() -> void:
	for slot: String in g.Inventory.SLOTS:
		var best := -1
		var score := _score(g.inv.equipped[slot])
		for i in g.inv.bag.size():
			var id: String = g.inv.bag[i]
			if Items.ITEMS[id]["slot"] == slot and _score(id) > score:
				best = i
				score = _score(id)
		if best >= 0:
			g.inv.equip(best)


func _spend_talents() -> void:
	var spent := false
	for pair: Array in Builds.BUILDS[BUILD]["talents"]:
		while g.talents.rank(pair[0]) < int(pair[1]) and g.talents.buy(pair[0], g.inv.level):
			spent = true
	if spent:
		row["read"] += READ_TALENT


# ---- moving and fighting --------------------------------------------------------------------------------------

# One frame: the clock, the reflexes a player has (potion, tonic, abilities, stepping out of a boss's cast).
func _tick() -> void:
	await process_frame
	var d := 1.0 / 60.0
	clock += d
	if clock > PART_CAP:
		print("FAIL run_length: part past %.0f h of game time at %s %s" % [PART_CAP / 3600.0, g.map_id, g.player])
		_close()
		_report()
		quit(1)
		await create_timer(10.0).timeout
	var foe = _engaged(2)
	var kind := "wait"
	if g.hero_dead or g.salt_id != "":
		kind = "wait"
	elif g.attacking or foe != null:
		kind = "fight"
	elif g.moving:
		kind = "walk"
	row[kind] += d
	if g.hero_dead and not was_dead:
		row["deaths"] += 1
		var at: String = g.map_id
		deaths_at[at] = int(deaths_at.get(at, 0)) + 1
		print("died (%d) on %s at %s, level %d, fighting %s" % [deaths_at[at], at, g.player, g.inv.level, foe["type"] if foe != null else "?"])
		if deaths_at[at] >= 3 and not worked.has(at):
			worked[at] = true
			row["worked"] = true
			print("WORKED OUT from here: three deaths on %s" % at)
	was_dead = g.hero_dead
	if g.hero_dead:
		return
	if foe != null:
		var lv := int(g.MonsterTypes.TYPES[foe["type"]]["level"])
		row["foe_lo"] = mini(row["foe_lo"], lv)
		row["foe_hi"] = maxi(row["foe_hi"], lv)
	if g.hero_hp < g.max_hp() * 0.45:
		g.drink_potion()
	if g.hero_mp < 10 and g.inv.on_belt("tonic") > 0 and foe != null and foe["boss"]:
		g.drink_tonic()
	var t: Dictionary = g.attack_target if g.attack_target != null else {}
	if not t.is_empty() and t["alive"] and g.cheb(t["pos"] - g.player) <= 1:
		if g.hero_hp < g.max_hp() * 0.7 or t["boss"]:
			_ability("iron_skin")
		_ability("sunder") if t["boss"] or t["elite"] else false
		_ability("cleave")
	elif not t.is_empty() and t["alive"] and t["engaged"] and g.cheb(t["pos"] - g.player) <= 3:
		_ability("shoulder_rush")
	var boss = _boss()
	if boss != null and boss["alive"] and boss["cast"] != null:
		var tiles = boss["cast"]["tiles"]
		if g.player in tiles or g.target in tiles:
			var best: Vector2i = g.player
			var bd := 99
			for ft: Vector2i in g.floor_tiles:
				if not ft in tiles and g.tile_free(ft) and g.cheb(ft - g.player) < bd:
					bd = g.cheb(ft - g.player)
					best = ft
			g.attack_target = null
			g.target = best
			while g.map_id != "saltmere" and boss["alive"] and boss["cast"] != null and not g.hero_dead:
				await process_frame
				clock += d
				row["fight"] += d


func _ability(id: String) -> void:
	if g.skills.knows(id) and g.abilities.left(id) <= 0.0:
		g.use_ability(id)


func _wait(secs: float) -> void:
	var t0 := clock
	while clock - t0 < secs:
		await _tick()


func _engaged(reach: int):
	var best = null
	var bd := 9999
	for m: Dictionary in g.monsters:
		if m["alive"] and m["engaged"] and g.cheb(m["pos"] - g.player) <= reach and g.cheb(m["pos"] - g.player) < bd:
			bd = g.cheb(m["pos"] - g.player)
			best = m
	return best


func _nearest_monster(kind: String):
	var best = null
	var bd := 1e9
	for m: Dictionary in g.monsters:
		var d := Vector2(m["pos"] - g.player).length()
		if m["alive"] and m["type"] == kind and d < bd:
			bd = d
			best = m
	return best


func _boss():
	for m: Dictionary in g.monsters:
		if m["boss"] and m["alive"]:
			return m
	return null


func _stair_down() -> Vector2i:
	for p: Dictionary in g.portals:
		if p.get("stair", false) and p.get("down", true):
			return p["tile"]
	return Vector2i(-1, -1)


# Hurt and nobody after him: a player stands until he has mended.
func _rest() -> void:
	if g.hero_hp < g.max_hp() * 0.55 and _engaged(6) == null:
		var here: String = g.map_id
		var t0 := clock
		while g.hero_hp < g.max_hp() * 0.85 and _engaged(3) == null and not g.hero_dead and g.map_id == here and clock - t0 < 30.0:
			g.attack_target = null
			g.stand_here()
			await _tick()


func _fight_one(m: Dictionary) -> void:
	var here: String = g.map_id
	var t0 := clock
	await _rest()
	while m["alive"] and g.map_id == here and not g.hero_dead and clock - t0 < 240.0:
		var near = _engaged(2)
		if g.attack_target == null or not g.attack_target["alive"]:
			g.attack_target = near if near != null else m
		await _tick()
	while g.hero_dead:
		await _tick()
	g.attack_target = null


# Walks to a tile (within `near` of it), fighting what engages. False if he died or left the map.
func _walk(goal: Vector2i, near: int) -> bool:
	var here: String = g.map_id
	var last: Vector2i = g.player
	var still := 0.0
	while g.map_id == here and g.cheb(g.player - goal) > near:
		if g.hero_dead:
			while g.hero_dead:
				await _tick()
			return false
		var foe = _engaged(3)
		if foe != null:
			g.attack_target = foe
			still = 0.0
		elif g.attack_target == null:
			await _rest()
			if g.map_id != here:
				return false
			if g.target != goal and not g.moving:
				g.target = goal
		await _tick()
		if g.player != last or g.attacking:
			last = g.player
			still = 0.0
		else:
			still += 1.0 / 60.0
		if still > 20.0:
			# he can't get there: carried, at the walk's own pace, and the row says so
			var path: Array = g.path_to(g.player, goal)
			var steps: int = path.size() if not path.is_empty() else g.cheb(goal - g.player)
			print("carried %s -> %s on %s (%d tiles)" % [g.player, goal, g.map_id, steps])
			row["walk"] += steps * g.STEP_TIME
			row["worked"] = true
			g.attack_target = null
			g.stop_step()
			g.player = goal if near == 0 else g.beside(goal)
			g.draw_grid = Vector2(g.player)
			g.stand_here()
			g.world.update_sectors(true)
			return true
	return true


# Walks onto a door or stair and through it.
func _walk_into(tile: Vector2i, want: String) -> void:
	var here: String = g.map_id
	if not await _walk(tile, 0):
		return
	for i in 120:
		if g.map_id != here:
			return
		if g.player != tile:
			if not await _walk(tile, 0):
				return
		g.target = tile
		await _tick()
	if g.map_id == here:
		print("FAIL run_length: standing on %s of %s, no way through to %s" % [tile, here, want])
		quit(1)


# ---- rows and the table ---------------------------------------------------------------------------------------

# A dungeon floor or a walk taken a second time has its own "again" row, so what a trip to town costs shows.
func _open(row_name: String, again := false) -> void:
	if again and rows.any(func(r): return r["name"] == row_name):
		row_name += " (again)"
	if not row.is_empty() and row["name"] == row_name:
		return
	_close()
	for r: Dictionary in rows:
		if r["name"] == row_name:
			row = r
			return
	row = {"part": part, "name": row_name, "walk": 0.0, "fight": 0.0, "wait": 0.0, "read": 0.0, "deaths": 0,
		"lv": g.inv.level, "lv_end": g.inv.level, "foe_lo": 99, "foe_hi": 0, "gold": 0, "worked": false, "trips": 0}
	rows.append(row)


func _close() -> void:
	if row.is_empty():
		return
	row["lv_end"] = g.inv.level
	row["gold"] = g.inv.gold
	print("row %s: %.0f s (walk %.0f fight %.0f wait %.0f read %.0f) level %d->%d gold %d potions %d deaths %d" % [row["name"],
		_total(row), row["walk"], row["fight"], row["wait"], row["read"], row["lv"], row["lv_end"], row["gold"], g.inv.potions, row["deaths"]])


func _total(r: Dictionary) -> float:
	return float(r["walk"]) + float(r["fight"]) + float(r["wait"]) + float(r["read"])


func _save_part() -> void:
	g.inv.save()
	g.quests.save()
	g.talents.save()
	g.skills.save()
	var out := "%s/after_%s" % [dir, part]
	DirAccess.make_dir_recursive_absolute(out)
	for f: String in SAVES:
		DirAccess.copy_absolute(OS.get_user_data_dir() + "/" + f, out + "/" + f)
	var file := FileAccess.open("%s/%s.json" % [dir, part], FileAccess.WRITE)
	file.store_string(JSON.stringify(rows))
	FileAccess.open("%s/%s_candles.txt" % [dir, part], FileAccess.WRITE).store_string(str(candle_gold))
	print("level %d, gold %d, gear %s, lessons %s, hale %d/3, tolvar %d/3" % [g.inv.level, g.inv.gold, g.inv.equipped, g.skills.learned,
		g.quests.turned_in("hale"), g.quests.turned_in("tolvar")])


func _mm(s: float) -> String:
	return "%d:%02d" % [int(s) / 60, int(s) % 60]


func _report() -> void:
	print("| Stage | Time | walk | fight | wait | read | Level | Foes' level | Deaths | Gold |")
	print("|---|---|---|---|---|---|---|---|---|---|")
	var sum := {"walk": 0.0, "fight": 0.0, "wait": 0.0, "read": 0.0, "deaths": 0}
	for p: String in PARTS:
		var path := "%s/%s.json" % [dir, p]
		if not FileAccess.file_exists(path):
			continue
		var list: Array = JSON.parse_string(FileAccess.get_file_as_string(path))
		var part_total := 0.0
		for r: Dictionary in list:
			var foes := "-" if int(r["foe_hi"]) == 0 else ("%d" % r["foe_lo"] if r["foe_lo"] == r["foe_hi"] else "%d-%d" % [r["foe_lo"], r["foe_hi"]])
			var label: String = r["name"]
			if label.begins_with("Town:"):
				label += " (trips: %d)" % r["trips"]
			print("| %s%s | %s | %s | %s | %s | %s | %d→%d | %s | %d | %d |" % [label, " (worked out)" if r["worked"] else "",
				_mm(_total(r)), _mm(r["walk"]), _mm(r["fight"]), _mm(r["wait"]), _mm(r["read"]), r["lv"], r["lv_end"], foes, r["deaths"], r["gold"]])
			part_total += _total(r)
			for k: String in sum:
				sum[k] += r[k]
		print("| **%s** | **%s** |  |  |  |  |  |  |  |  |" % [p, _mm(part_total)])
	var lit := 0
	for p: String in PARTS:
		lit += int(FileAccess.get_file_as_string("%s/%s_candles.txt" % [dir, p]))
	print("Candles (T211): %d gold" % lit)
	var total: float = sum["walk"] + sum["fight"] + sum["wait"] + sum["read"]
	print("Total x1.0 %s, x%.1f %s (walk %s, fight %s, wait %s, read %s, deaths %d)" % [_mm(total), PERSON, _mm(total * PERSON),
		_mm(sum["walk"]), _mm(sum["fight"]), _mm(sum["wait"]), _mm(sum["read"]), int(sum["deaths"])])
