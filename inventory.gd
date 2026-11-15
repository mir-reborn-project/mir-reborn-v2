extends RefCounted
# The hero's gold, potion belt, bag and equipped gear, saved to user://save.json.

signal changed

const Items := preload("res://data/items.gd")
const Talents := preload("res://data/talents.gd")
const SAVE_PATH := "user://save.json"
const BAG_SIZE := 20
const BELT_MAX := 9
const SLOTS := ["weapon", "armour", "ring"]

const LEVEL_MAX := 20
const HP_PER_LEVEL := 10
const DMG_PER_LEVEL := 1

var gold := 0
var level := 1
var xp := 0
var potions := 5
var talents := {}   # talent id -> rank
var bag: Array[String] = []
var equipped := {"weapon": "", "armour": "", "ring": ""}


static func info(id: String) -> Dictionary:
	return Items.ITEMS.get(id, {})


static func rarity_color(id: String) -> Color:
	return Items.RARITY[info(id).get("rarity", "common")]["color"]


# Puts an item in the bag (or a potion on the belt). Returns false if there is no room.
func add(id: String) -> bool:
	if info(id).get("slot", "") == "potion":
		if potions >= BELT_MAX:
			return false
		potions += 1
	else:
		if bag.size() >= BAG_SIZE:
			return false
		bag.append(id)
	_changed()
	return true


static func buy_price(id: String) -> int:
	return int(info(id).get("value", 0))


static func sell_price(id: String) -> int:
	return maxi(1, int(buy_price(id) * Items.SELL_RATE))


# Why buying id would fail ("" if it can be bought).
func cannot_buy(id: String) -> String:
	if gold < buy_price(id):
		return "Not enough gold"
	if info(id).get("slot", "") == "potion":
		return "Potion belt is full" if potions >= BELT_MAX else ""
	return "Bag is full" if bag.size() >= BAG_SIZE else ""


func buy(id: String) -> bool:
	if cannot_buy(id) != "":
		return false
	gold -= buy_price(id)
	return add(id)   # add() saves and signals


# Sells bag[index] to the merchant. Returns the gold paid (0 if nothing sold).
func sell(index: int) -> int:
	if index < 0 or index >= bag.size():
		return 0
	var price := sell_price(bag[index])
	bag.remove_at(index)
	gold += price
	_changed()
	return price


func add_gold(amount: int) -> void:
	gold += amount
	_changed()


# XP needed to go from this level to the next.
static func xp_to_next(lv: int) -> int:
	return 30 * lv


# Adds XP and returns how many levels were gained.
func add_xp(amount: int) -> int:
	var gained := 0
	xp += amount
	while level < LEVEL_MAX and xp >= xp_to_next(level):
		xp -= xp_to_next(level)
		level += 1
		gained += 1
	if level >= LEVEL_MAX:
		xp = 0
	_changed()
	return gained


func level_hp() -> int:
	return (level - 1) * HP_PER_LEVEL + int(talent_total("hp"))


func level_dmg() -> int:
	return (level - 1) * DMG_PER_LEVEL + int(talent_total("dmg"))


# ---- talents: one point per level above 1
func talent_rank(id: String) -> int:
	return int(talents.get(id, 0))


func talent_points_spent() -> int:
	var n := 0
	for id in talents:
		n += int(talents[id])
	return n


func talent_points() -> int:
	return maxi(0, level - 1 - talent_points_spent())


func tree_points(tree_id: String) -> int:
	var n := 0
	for t: Dictionary in Talents.TREES:
		if t["id"] == tree_id:
			for tl: Dictionary in t["talents"]:
				n += talent_rank(tl["id"])
	return n


# Why a point can't go into this talent ("" if it can).
func cannot_learn(id: String) -> String:
	var tl := Talents.find(id)
	if tl.is_empty():
		return "Unknown talent"
	if talent_rank(id) >= int(tl["max"]):
		return "Maxed"
	if talent_points() <= 0:
		return "No points"
	var tree := Talents.tree_of(id)
	if tree_points(tree["id"]) < int(tl["req"]):
		return "Needs %d points in %s" % [tl["req"], tree["name"]]
	return ""


func learn(id: String) -> bool:
	if cannot_learn(id) != "":
		return false
	talents[id] = talent_rank(id) + 1
	_changed()
	return true


# Sum of one stat over all learned talents (see data/talents.gd).
func talent_total(stat: String) -> float:
	var v := 0.0
	for t: Dictionary in Talents.TREES:
		for tl: Dictionary in t["talents"]:
			if tl["stat"] == stat:
				v += float(tl["per"]) * talent_rank(tl["id"])
	return v


func use_potion() -> bool:
	if potions <= 0:
		return false
	potions -= 1
	_changed()
	return true


# Equips bag[index]; whatever was in that slot goes back into the bag in its place.
func equip(index: int) -> void:
	if index < 0 or index >= bag.size():
		return
	var id := bag[index]
	var slot: String = info(id).get("slot", "")
	if slot not in SLOTS:
		return
	var old: String = equipped[slot]
	bag.remove_at(index)
	if old != "":
		bag.insert(index, old)
	equipped[slot] = id
	_changed()


func unequip(slot: String) -> bool:
	if equipped.get(slot, "") == "" or bag.size() >= BAG_SIZE:
		return false
	bag.append(equipped[slot])
	equipped[slot] = ""
	_changed()
	return true


func remove(index: int) -> String:
	if index < 0 or index >= bag.size():
		return ""
	var id := bag[index]
	bag.remove_at(index)
	_changed()
	return id


func bonus_dmg() -> Vector2i:
	var d := Vector2i.ZERO
	for slot in SLOTS:
		var dmg: Array = info(equipped[slot]).get("dmg", [0, 0])
		d += Vector2i(dmg[0], dmg[1])
	return d


func bonus_hp() -> int:
	var hp := 0
	for slot in SLOTS:
		hp += int(info(equipped[slot]).get("hp", 0))
	return hp


func bonus_regen() -> float:
	var r := 0.0
	for slot in SLOTS:
		r += float(info(equipped[slot]).get("regen", 0.0))
	return r + talent_total("regen")


func _changed() -> void:
	save()
	changed.emit()


func save() -> void:
	var f := FileAccess.open(SAVE_PATH, FileAccess.WRITE)
	if f == null:
		return
	f.store_string(JSON.stringify({"level": level, "xp": xp, "gold": gold, "potions": potions, "talents": talents, "bag": bag, "equipped": equipped}))


func load_save() -> void:
	if not FileAccess.file_exists(SAVE_PATH):
		return
	var data = JSON.parse_string(FileAccess.get_file_as_string(SAVE_PATH))
	if not data is Dictionary:
		return
	gold = int(data.get("gold", 0))
	level = clampi(int(data.get("level", 1)), 1, LEVEL_MAX)
	xp = maxi(0, int(data.get("xp", 0)))
	potions = int(data.get("potions", potions))
	talents.clear()
	var tsave = data.get("talents", {})
	if tsave is Dictionary:
		for id in tsave:
			var tl := Talents.find(str(id))
			if not tl.is_empty():
				talents[str(id)] = clampi(int(tsave[id]), 0, int(tl["max"]))
	bag.clear()
	for id in data.get("bag", []):
		if Items.ITEMS.has(id):   # skip items removed from the game since saving
			bag.append(id)
	var eq: Dictionary = data.get("equipped", {})
	for slot in SLOTS:
		var id: String = str(eq.get(slot, ""))
		equipped[slot] = id if Items.ITEMS.has(id) else ""
