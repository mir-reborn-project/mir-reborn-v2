extends RefCounted
# The hero's gold, potion belt, bag and equipped gear, saved to user://save.json.

signal changed

const Items := preload("res://data/items.gd")
const Monsters := preload("res://data/monster_types.gd")
const SaveFile := preload("res://savefile.gd")
const Party := preload("res://data/party.gd")
const Lights := preload("res://data/lights.gd")
const SAVE_PATH := "user://save.json"
const BAG_SIZE := 20
const BELT_MAX := 20    # T69: the belt holds 20 potions and 20 tonics, whatever their sizes
const TONIC_MAX := 20
const DRINKS := {"potion": ["potion", "potion_medium", "potion_large"], "tonic": ["tonic", "tonic_medium", "tonic_large"]}   # smallest first
const SALT_MAX := 20    # of each salt
const SALT_IDS := ["salt_home", "salt_day", "salt_drift"]
# What he can wear, as the equipment window lays it out (inventory_ui.gd): down its left, down its right, at his feet. A slot's name is
# an item's "slot"; the two rings share "ring" (`fits`). "armour" is the chest: old saves and the sprite sets call it so.
const SLOTS := ["head", "neck", "shoulders", "cloak", "armour", "wrists", "hands", "belt", "legs", "feet", "ring", "ring2", "weapon", "offhand"]

const BUYBACK_MAX := 4   # what Odric keeps of this session's sales (not saved)

const LEVEL_MAX := 15
const HP_PER_LEVEL := 10
const DMG_PER_LEVEL := 1

var hero_gender := "m"   # "m" or "f", chosen on the start screen; an old save loads as "m"
var hero_class := ""   # class id from data/classes.gd; "" until chosen on the start screen
var gold := 0
var level := 1
var xp := 0
var potions := 5         # the small ones; `on_belt` counts every size
var tonics := 5
var bigger := {"potion_medium": 0, "potion_large": 0, "tonic_medium": 0, "tonic_large": 0}
var salts := {"salt_home": 0, "salt_day": 0, "salt_drift": 0}   # T69: counts on the belt
var lights: Dictionary = Lights.START.duplicate()   # T211: how many of each he carries, the one begun among them
var light_left := {"candle": 0.0, "glim": 0.0, "deep": 0.0}   # seconds left of the one begun (0: none begun)
var light_kind := "candle"   # the one he last chose
var light_out := false       # put out by hand: holds until he lights one
var told_dark := false       # the banner for a dungeon with nothing to see by, once
var saved_map := ""                 # T69: where the save was made (set by `where`, read by main.resume_position)
var saved_tile := Vector2i.ZERO
var where: Callable                 # returns [map id, tile]; main sets it
var told: Array = []      # T203: the dungeons whose first stair has told him not to come alone (party.gd arrive)
var boss_kills := {}     # T70: map id -> floor_clock() of its boss's death (a chamber's "boss_respawn" runs from it)
var party := {"to": "", "done": false, "levels": {}}   # T201: Marta's word: the dungeon they wait in, whether its boss is dead, how far each is from his level (party.gd)
var palette := 0         # T94 dev-menu test: 0 off, 1 one 256-colour palette, 2 with dither (saved)
var picture_by_hand := false  # chosen in the dev menu (saved): logbook.gd's pace leaves it alone
var light_picture := false   # dev menu (saved): the picture drawn 720 high and scaled up to the phone's screen (main.set_picture)
var bag: Array[String] = []
var counts: Array[int] = []   # T140: how many are in bag[i]'s slot (1 for gear); stones, pelts and packs of one id share a slot
var equipped := bare()   # slot -> item id, "" for an empty one; read it through `worn`, since a test may set only a few
var sold: Array = []   # [{item, price}], newest first, at most BUYBACK_MAX; not saved


static func bare() -> Dictionary:
	var out := {}
	for slot: String in SLOTS:
		out[slot] = ""
	return out


static func stackable(id: String) -> bool:
	return info(id).get("slot", "") in ["stone", "trophy", "pack"]


func count_at(i: int) -> int:
	return counts[i] if i < counts.size() else 1


func count_of(id: String) -> int:
	var n := 0
	for i in bag.size():
		if bag[i] == id:
			n += count_at(i)
	return n


# Takes n of id out of the bag (T129c: a bounty handed in).
func take(id: String, n: int) -> void:
	for _i in n:
		var k := bag.find(id)
		if k < 0:
			break
		_take(k)
	_changed()


func clear_bag() -> void:
	bag.clear()
	counts.clear()


# Keeps counts as long as bag (a caller may have changed bag alone).
func _sync() -> void:
	while counts.size() < bag.size():
		counts.append(1)
	counts.resize(bag.size())


# Puts one of id in the bag: onto its stack if it is a stone, else a new slot.
func _stow(id: String, at: int = -1) -> void:
	_sync()
	if stackable(id):
		var k := bag.find(id)
		if k >= 0:
			counts[k] += 1
			return
	if at < 0 or at > bag.size():
		at = bag.size()
	bag.insert(at, id)
	counts.insert(at, 1)


# Takes one of bag[index] out: a stone from its stack (the slot goes with the last), gear whole.
func _take(index: int) -> void:
	_sync()
	if counts[index] > 1:
		counts[index] -= 1
	else:
		bag.remove_at(index)
		counts.remove_at(index)


# Room for one more of id.
func has_room(id: String) -> bool:
	return bag.size() < BAG_SIZE or (stackable(id) and bag.has(id))


static func info(id: String) -> Dictionary:
	return Items.ITEMS.get(id, {})


static func rarity_color(id: String) -> Color:
	return Items.RARITY[info(id).get("rarity", "common")]["color"]


# Puts an item in the bag (or a potion on the belt). Returns false if there is no room.
func add(id: String) -> bool:
	var kind: String = info(id).get("slot", "")
	if DRINKS.has(kind):
		if belt_room(kind) <= 0:
			return false
		_pour(id, 1)
	elif info(id).get("slot", "") == "salt":
		if salts[id] >= SALT_MAX:
			return false
		salts[id] += 1
	elif info(id).get("slot", "") == "light":
		var k: String = info(id)["light"]
		if int(lights[k]) >= int(Lights.MAX[k]):
			return false
		lights[k] = int(lights[k]) + 1
	else:
		if not has_room(id):
			return false
		_stow(id)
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
		return "Potion belt is full" if belt_room("potion") <= 0 else ""
	if info(id).get("slot", "") == "tonic":
		return "Tonic belt is full" if belt_room("tonic") <= 0 else ""
	if info(id).get("slot", "") == "salt":
		return "Belt is full of that salt" if salts[id] >= SALT_MAX else ""
	if info(id).get("slot", "") == "light":
		var k: String = info(id)["light"]
		return "You carry all of those you can" if int(lights[k]) >= int(Lights.MAX[k]) else ""
	return "" if has_room(id) else "Bag is full"


func buy(id: String) -> bool:
	if cannot_buy(id) != "":
		return false
	gold -= buy_price(id)
	return add(id)   # add() saves and signals


# Sells bag[index] to the merchant. Returns the gold paid (0 if nothing sold).
func sell(index: int) -> int:
	if index < 0 or index >= bag.size():
		return 0
	var id := bag[index]
	var price := sell_price(id)
	_take(index)
	gold += price
	sold.push_front({"item": id, "price": price})
	if sold.size() > BUYBACK_MAX:
		sold.resize(BUYBACK_MAX)
	_changed()
	return price


# Why buying back sold[index] would fail ("" if it can be bought back).
func cannot_buy_back(index: int) -> String:
	if index < 0 or index >= sold.size():
		return "Nothing to buy back"
	if gold < int(sold[index]["price"]):
		return "Not enough gold"
	return "" if has_room(str(sold[index]["item"])) else "Bag is full"


# Buys sold[index] back for what he paid. Returns false if it cannot be bought back.
func buy_back(index: int) -> bool:
	if cannot_buy_back(index) != "":
		return false
	var entry: Dictionary = sold[index]
	gold -= int(entry["price"])
	sold.remove_at(index)
	_stow(entry["item"])
	_changed()
	return true


func add_gold(amount: int) -> void:
	gold += amount
	_changed()


# XP needed to go from this level to the next.
const XP_TABLE := [55, 76, 106, 148, 205, 285, 397, 551, 766, 1065, 1481, 2058, 2861, 3977]


static func xp_to_next(lv: int) -> int:
	return int(XP_TABLE[clampi(lv, 1, XP_TABLE.size()) - 1])


# Share of a kill's XP a monster of level `mon_lv` pays a hero of level `hero_lv` (T54).
static func xp_factor(hero_lv: int, mon_lv: int) -> float:
	var X: Dictionary = Monsters.XP_LEVEL
	var d := hero_lv - mon_lv
	if d > int(X["free"]):
		return maxf(float(X["floor"]), 1.0 - float(X["drop"]) * float(d - int(X["free"])))
	if d < 0:
		return 1.0 + minf(float(X["rise_max"]), float(X["rise"]) * float(-d))
	return 1.0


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
	return (level - 1) * HP_PER_LEVEL


func level_dmg() -> int:
	return (level - 1) * DMG_PER_LEVEL


# How many of this one potion or tonic he has.
func held(id: String) -> int:
	return potions if id == "potion" else tonics if id == "tonic" else int(bigger.get(id, 0))


func _pour(id: String, n: int) -> void:
	if id == "potion":
		potions += n
	elif id == "tonic":
		tonics += n
	else:
		bigger[id] = held(id) + n


# How many he has of a kind ("potion" or "tonic"), every size: they share its places on the belt.
func on_belt(kind: String) -> int:
	var n := 0
	for id: String in DRINKS[kind]:
		n += held(id)
	return n


static func belt_max(kind: String) -> int:
	return TONIC_MAX if kind == "tonic" else BELT_MAX


func belt_room(kind: String) -> int:
	return maxi(0, belt_max(kind) - on_belt(kind))


# Which size he drinks when `missing` health or mana is gone: the largest he has that all goes in, else the smallest. `factor`: what
# his passives make of it. "" if he has none.
func next_drink(kind: String, missing: int, factor := 1.0) -> String:
	var best := ""
	for id: String in DRINKS[kind]:     # smallest first
		if held(id) > 0 and (best == "" or roundi(gives(id) * factor) <= missing):
			best = id
	return best


static func gives(id: String) -> int:
	return int(info(id).get("heal", info(id).get("restore_mp", 0)))


func drink(id: String) -> bool:
	if held(id) <= 0:
		return false
	_pour(id, -1)
	_changed()
	return true


# Why the pack id would not open ("" if it would). It goes on the belt whole or stays shut, so nothing is lost.
func cannot_open(id: String) -> String:
	var it := info(id)
	if it.get("slot", "") != "pack":
		return "It does not open"
	var room := belt_room(info(it["holds"])["slot"])
	return "" if room >= int(it["count"]) else "Your belt is full" if room == 0 else "Your belt has room for only %d more" % room


# Opens one pack of bag[index] onto the belt. Returns how many came out of it (0: it stays shut).
func open_pack(index: int) -> int:
	if index < 0 or index >= bag.size() or cannot_open(bag[index]) != "":
		return 0
	var it := info(bag[index])
	_take(index)
	_pour(it["holds"], int(it["count"]))
	_changed()
	return int(it["count"])


func use_salt(id: String) -> bool:
	if not salts.has(id) or salts[id] <= 0:
		return false
	salts[id] -= 1
	_changed()
	return true


func salt_total() -> int:
	var n := 0
	for id: String in SALT_IDS:
		n += int(salts[id])
	return n


# The slots an item can go in: none for what is not worn.
static func fits(id: String) -> Array:
	var slot: String = info(id).get("slot", "")
	if slot == "ring":
		return ["ring", "ring2"]
	return [slot] if slot in SLOTS else []


func worn(slot: String) -> String:
	return equipped.get(slot, "")


# Where id would go: a free slot it fits, else the one holding the cheaper thing. "" if it is not worn.
func slot_for(id: String) -> String:
	var best := ""
	for slot: String in fits(id):
		if worn(slot) == "":
			return slot
		if best == "" or buy_price(worn(slot)) < buy_price(worn(best)):
			best = slot
	return best


# Equips bag[index]; whatever was in that slot goes back into the bag in its place.
func equip(index: int) -> void:
	if index < 0 or index >= bag.size():
		return
	var id := bag[index]
	var slot := slot_for(id)
	if slot == "":
		return
	var old := worn(slot)
	_take(index)
	if old != "":
		_stow(old, index)
	equipped[slot] = id
	_changed()


func unequip(slot: String) -> bool:
	if worn(slot) == "" or bag.size() >= BAG_SIZE:
		return false
	_stow(equipped[slot])
	equipped[slot] = ""
	_changed()
	return true


func remove(index: int) -> String:
	if index < 0 or index >= bag.size():
		return ""
	var id := bag[index]
	_take(index)
	_changed()
	return id


func bonus_dmg() -> Vector2i:
	var d := Vector2i.ZERO
	for slot: String in SLOTS:
		var dmg: Array = info(worn(slot)).get("dmg", [0, 0])
		d += Vector2i(dmg[0], dmg[1])
	return d


func bonus_hp() -> int:
	var hp := 0
	for slot: String in SLOTS:
		hp += int(info(worn(slot)).get("hp", 0))
	return hp


func bonus_regen() -> float:
	var r := 0.0
	for slot: String in SLOTS:
		r += float(info(worn(slot)).get("regen", 0.0))
	return r


func _changed() -> void:
	save()
	changed.emit()


func save() -> void:
	if where.is_valid():
		var w: Array = where.call()
		saved_map = str(w[0])
		saved_tile = w[1]
	SaveFile.write(SAVE_PATH, {"map": saved_map, "tile": [saved_tile.x, saved_tile.y], "salts": salts, "hero_class": hero_class, "hero_gender": hero_gender, "level": level, "xp": xp, "gold": gold, "potions": potions, "tonics": tonics, "bigger": bigger, "palette": palette, "light_picture": light_picture, "picture_by_hand": picture_by_hand, "boss_kills": boss_kills, "told": told, "lights": lights, "light_left": light_left, "light_kind": light_kind, "light_out": light_out, "told_dark": told_dark, "party": party, "bag": bag, "counts": counts, "equipped": equipped})


func load_save() -> void:
	var data := SaveFile.read(SAVE_PATH)
	if data.is_empty():
		return
	hero_class = str(data.get("hero_class", ""))
	var bk = data.get("boss_kills", {})
	boss_kills = bk if bk is Dictionary else {}
	var tl = data.get("told", [])
	told = tl if tl is Array else []
	var pt = data.get("party", {})     # an old save has none
	var to: String = str(pt.get("to", "")) if pt is Dictionary else ""
	var goes := Party.DUNGEONS.has(to)
	party = {"to": to if goes else "", "done": goes and bool(pt.get("done", false)), "levels": Party.levels_saved(pt.get("levels") if pt is Dictionary else null)}
	var lt = data.get("lights")        # an old save has none: it gets a new hero's
	var ll = data.get("light_left")
	for k: String in Lights.ORDER:
		lights[k] = clampi(int(lt.get(k, 0)), 0, int(Lights.MAX[k])) if lt is Dictionary else int(Lights.START[k])
		light_left[k] = clampf(float(ll.get(k, 0.0)), 0.0, float(Lights.KINDS[k]["burn"])) if ll is Dictionary else 0.0
	light_kind = str(data.get("light_kind", "candle"))
	if not Lights.KINDS.has(light_kind):
		light_kind = "candle"
	light_out = bool(data.get("light_out", false))
	told_dark = bool(data.get("told_dark", false))
	hero_gender = "f" if str(data.get("hero_gender", "m")) == "f" else "m"
	gold = int(data.get("gold", 0))
	level = clampi(int(data.get("level", 1)), 1, LEVEL_MAX)
	xp = maxi(0, int(data.get("xp", 0)))
	potions = int(data.get("potions", potions))
	tonics = int(data.get("tonics", tonics))
	var bg = data.get("bigger")        # an old save has none
	for id: String in bigger:
		bigger[id] = clampi(int(bg.get(id, 0)), 0, belt_max(info(id)["slot"])) if bg is Dictionary else 0
	var sv = data.get("salts", {})
	for id: String in SALT_IDS:
		salts[id] = clampi(int(sv.get(id, 0)) if sv is Dictionary else 0, 0, SALT_MAX)
	saved_map = str(data.get("map", ""))
	var st = data.get("tile", [0, 0])
	saved_tile = Vector2i(int(st[0]), int(st[1])) if st is Array and st.size() == 2 else Vector2i.ZERO
	palette = clampi(int(data.get("palette", 0)), 0, 2)
	light_picture = bool(data.get("light_picture", false))
	picture_by_hand = bool(data.get("picture_by_hand", false))
	clear_bag()
	var saved_counts = data.get("counts", [])
	var ids: Array = data.get("bag", [])
	for k in ids.size():
		var id: String = str(ids[k])
		if not Items.ITEMS.has(id):   # skip items removed from the game since saving
			continue
		var n := 1
		if stackable(id) and saved_counts is Array and k < saved_counts.size():
			n = maxi(1, int(saved_counts[k]))
		for _j in n:   # an old save's loose stones fold into stacks here
			_stow(id)
	var eq: Dictionary = data.get("equipped", {})
	for slot: String in SLOTS:
		var id: String = str(eq.get(slot, ""))
		equipped[slot] = id if Items.ITEMS.has(id) else ""
