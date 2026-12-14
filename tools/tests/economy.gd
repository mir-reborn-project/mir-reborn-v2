# Economy check: reads only data files and inventory/talents functions (no map).
# Prints gold and XP per kill, the gold earned per level, and checks three targets.
#   godot --headless --path . -s tools/tests/economy.gd
extends SceneTree
const Inventory := preload("res://inventory.gd")
const Items := preload("res://data/items.gd")
const Monsters := preload("res://data/monster_types.gd")
const Maps := preload("res://data/maps.gd")
const Dungeons := preload("res://data/dungeons.gd")   # T133: the first floors are generated
const Quests := preload("res://data/quests.gd")
const Talents := preload("res://talents.gd")

# Quest gold a hero has banked on reaching this level (Hale's chain by 5, Tolvar's by 9).
const QUEST_BY_LEVEL := {5: ["hale"], 9: ["tolvar"]}


func sell_value(id: String) -> float:
	return float(Inventory.sell_price(id))


func gold_per_kill(type: String) -> float:
	var g := 0.0
	for e: Dictionary in Items.LOOT.get(type, []):
		var p: float = e["chance"]
		if e.has("gold"):
			g += p * (e["gold"][0] + e["gold"][1]) / 2.0
		elif e.has("item"):
			g += p * sell_value(e["item"])
		elif e.has("one_of"):
			var s := 0.0
			for id in e["one_of"]:
				s += sell_value(id)
			g += p * s / e["one_of"].size()
	return g


func xp_per_kill(type: String) -> float:
	var mt: Dictionary = Monsters.TYPES[type]
	return float(mt.get("xp", int(mt["hp"]) / 2))


# Average of the ordinary (non-boss) types on a map's spawn legend: [gold, xp].
func tier(map_id: String) -> Array:
	var types := []
	var def: Dictionary = Maps.MAPS[map_id] if Maps.MAPS.has(map_id) else Dungeons.FLOORS[map_id]
	for ch in def["spawns"]:
		var ty: String = def["spawns"][ch]
		if not Monsters.TYPES[ty].get("boss", false):
			types.append(ty)
	var g := 0.0
	var x := 0.0
	for ty in types:
		g += gold_per_kill(ty)
		x += xp_per_kill(ty)
	return [g / types.size(), x / types.size()]


func quest_gold(giver: String) -> int:
	var s := 0
	for q: Dictionary in Quests.CHAINS[giver]["quests"]:
		s += int(q.get("gold", 0))
	return s


func _initialize() -> void:
	print("type            gold/kill   xp/kill")
	for ty in Monsters.TYPES:
		print("%-14s %9.1f %9.1f" % [ty, gold_per_kill(ty), xp_per_kill(ty)])
	var tiers := {"wilds": tier("saltmere"), "warrens": tier("warrens"), "hollow": tier("hollow")}
	# earned[L] = total gold when the hero reaches level L
	var earned := {1: 0.0}
	print("level  tier     kills  gold_on_way  gold_total")
	for lv in range(2, 11):
		var tn := "wilds" if lv - 1 < 4 else ("warrens" if lv - 1 < 7 else "hollow")
		var kills: float = Inventory.xp_to_next(lv - 1) / maxf(0.01, tiers[tn][1])
		var way: float = kills * tiers[tn][0]
		earned[lv] = earned[lv - 1] + way
		for giver in QUEST_BY_LEVEL.get(lv, []):
			way += quest_gold(giver)
			earned[lv] += quest_gold(giver)
		print("%5d  %-8s %5.1f  %11.1f  %10.1f" % [lv, tn, kills, way, earned[lv]])
	var fails: Array[String] = []
	# Target 1: a potion costs 3 to 6 wilds kills
	var kills_per_potion: float = float(Inventory.buy_price("potion")) / maxf(0.01, tiers["wilds"][0])
	print("potion = %.1f wilds kills (target 3-6)" % kills_per_potion)
	if kills_per_potion < 3.0 or kills_per_potion > 6.0:
		fails.append("potion price")
	# Target 2: wares unlocked at 3, 5, 7 cost 35-100% of the gold earned by then
	for w in Items.SHOP_STOCK:
		var lv: int = int(w.get("lv", 1))
		if lv in [3, 5, 7]:
			var share: float = float(Inventory.buy_price(w["id"])) / maxf(1.0, earned[lv])
			print("%s (lv %d) = %.0f%% of gold earned (target 35-100%%)" % [w["id"], lv, share * 100.0])
			if share < 0.35 or share > 1.0:
				fails.append("ware " + w["id"])
	# Target 3: Reset at level 10 costs 5-25% (T74: levels take longer, gold per level rose) of the gold earned from level 9 to 10
	var between: float = earned[10] - earned[9]
	var share3: float = float(Talents.new().reset_cost(10)) / maxf(1.0, between)
	print("reset at 10 = %.0f%% of gold earned 9 to 10 (target 5-25%%)" % (share3 * 100.0))
	if share3 < 0.05 or share3 > 0.25:
		fails.append("reset price")
	print("PASS economy" if fails.is_empty() else "FAIL economy: " + ", ".join(fails))
	quit(0 if fails.is_empty() else 1)
