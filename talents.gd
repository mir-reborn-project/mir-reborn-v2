extends RefCounted
# Talent state: ranks by talent id, saved to user://talents.json. Points are never
# stored: available = level - 1 - spent.

const Data := preload("res://data/talents.gd")
const SAVE_PATH := "user://talents.json"

signal changed

var ranks := {}
var class_of := Callable()   # returns the hero's class id; set by main.gd
var marked := ""    # the ability kill power feeds (T46); "" = the first owned


# The trees of the hero's class (the Sellsword's until a class is chosen).
func trees() -> Array:
	var cid := "sellsword"
	if class_of.is_valid() and str(class_of.call()) != "":
		cid = str(class_of.call())
	var out := []
	for t: Dictionary in Data.TREES:
		if t.get("class", "") == cid:
			out.append(t)
	return out


func rank(id: String) -> int:
	return int(ranks.get(id, 0))


func spent() -> int:
	var n := 0
	for id in ranks:
		n += int(ranks[id])
	return n


func available(level: int) -> int:
	return maxi(0, level - 1 - spent())


func can_buy(id: String, level: int) -> bool:
	var t := Data.find(id)
	if t.is_empty() or rank(id) >= int(t["max"]) or available(level) <= 0:
		return false
	var up := Data.above(id)
	return up.is_empty() or rank(up["id"]) >= 1


func buy(id: String, level: int) -> bool:
	if not can_buy(id, level):
		return false
	ranks[id] = rank(id) + 1
	if marked == "" and Data.find(id).get("ability", false):
		marked = id
	_changed()
	return true


func reset() -> void:
	ranks.clear()
	marked = ""
	_changed()


# Gold the talent Reset costs at this level (0 = free).
func reset_cost(level: int) -> int:
	if level < Data.RESET_FREE_BELOW:
		return 0
	return Data.RESET_COST_PER_LEVEL * level


func total(stat: String) -> float:
	var v := 0.0
	for t: Dictionary in trees():
		for tl: Dictionary in t["talents"]:
			if tl.get("stat", "") == stat:
				v += float(tl["per"]) * rank(tl["id"])
	return v


func bonus_dmg() -> int:
	return int(total("dmg"))


func bonus_hp() -> int:
	return int(total("hp"))


func bonus_regen() -> float:
	return total("regen")


func crit_chance() -> float:
	return total("crit") / 100.0


func _changed() -> void:
	save()
	changed.emit()


func save() -> void:
	var f := FileAccess.open(SAVE_PATH, FileAccess.WRITE)
	if f != null:
		f.store_string(JSON.stringify({"ranks": ranks, "marked": marked}))


# Loads ranks; if more points are spent than the level allows, resets.
func load_save(level: int) -> void:
	if not FileAccess.file_exists(SAVE_PATH):
		return
	var d = JSON.parse_string(FileAccess.get_file_as_string(SAVE_PATH))
	if not d is Dictionary or not d.get("ranks") is Dictionary:
		return
	ranks.clear()
	for id in d["ranks"]:
		var t := Data.find(str(id))
		if not t.is_empty():
			ranks[str(id)] = clampi(int(d["ranks"][id]), 0, int(t["max"]))
	marked = str(d.get("marked", ""))
	refund_other_classes()
	if spent() > maxi(0, level - 1):
		ranks.clear()
		marked = ""


# Ranks in another class's trees are refunded (the points come back).
func refund_other_classes() -> void:
	var mine := []
	for t: Dictionary in trees():
		for tl: Dictionary in t["talents"]:
			mine.append(tl["id"])
	for id in ranks.keys():
		if not id in mine:
			ranks.erase(id)
	if marked != "" and not marked in mine:
		marked = ""


# ---- T9 getters for abilities (all numbers come from data/talents.gd)
func has(id: String) -> bool:
	return rank(id) > 0


func ability_ids() -> Array:
	var out := []
	for t: Dictionary in trees():
		for tl: Dictionary in t["talents"]:
			if tl.get("ability", false) and has(tl["id"]):
				out.append(tl["id"])
	return out


# The marked ability if owned, else the first owned one, else "".
func marked_id() -> String:
	var own := ability_ids()
	if marked in own:
		return marked
	return str(own[0]) if not own.is_empty() else ""


func mark(id: String) -> void:
	if has(id) and Data.find(id).get("ability", false):
		marked = id
		_changed()


func reaper() -> bool:
	return has("reaper")


func unbroken() -> bool:
	return has("unbroken")


func wildfire() -> bool:
	return has("wildfire")


func firebolt_mult() -> float:
	return float(Data.find("firebolt")["mult"]) * (1.0 + total("firebolt_dmg") / 100.0)


func firebolt_cooldown() -> float:
	return maxf(0.5, float(Data.find("firebolt")["cooldown"]) - total("firebolt_cd"))


func rush_mult() -> float:
	return float(Data.find("shoulder_rush")["mult"]) * (1.0 + total("rush_dmg") / 100.0)


func battering_ram() -> bool:
	return has("battering_ram")


func flash_mult() -> float:
	return float(Data.find("flashfire")["mult"]) * (1.0 + total("flash_dmg") / 100.0)


func flash_range() -> int:
	return int(Data.find("wide_ring" if has("wide_ring") else "flashfire")["range"])


func burning_ward() -> bool:
	return has("burning_ward")


func charm_mult() -> float:
	return float(Data.find("salt_charm")["mult"]) * (1.0 + total("charm_dmg") / 100.0)


func charm_cooldown() -> float:
	return maxf(0.5, float(Data.find("salt_charm")["cooldown"]) - total("charm_cd"))


func marsh_rot() -> bool:
	return has("marsh_rot")


func salt_circle() -> bool:
	return has("salt_circle")


# T51: a thrall's damage factor (of the hero's roll) and how long it stays.
func thrall_mult() -> float:
	return float(Data.find("bind_drowned")["mult"]) * (1.0 + total("thrall_dmg") / 100.0)


func thrall_time() -> float:
	return float(Data.find("bind_drowned")["duration"]) + total("thrall_time")


func thrall_count() -> int:
	return 2 if has("two_bound") else 1
