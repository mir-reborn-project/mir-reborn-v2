extends RefCounted
# Talent state: ranks by talent id, saved to user://talents.json. Points are never
# stored: available = level - 1 - spent.

const Data := preload("res://data/talents.gd")
const SkillData := preload("res://data/skills.gd")   # T121: the abilities are learned (skills.gd)
const SAVE_PATH := "user://talents.json"

signal changed

var ranks := {}
var class_of := Callable()   # returns the hero's class id; set by main.gd
var skills   # skills.gd (set by main.gd): has(<ability>) asks it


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
	if t.is_empty() or not t.has("max") or rank(id) >= int(t["max"]) or available(level) <= 0:
		return false
	var up := Data.above(id)
	return up.is_empty() or rank(up["id"]) >= 1


func buy(id: String, level: int) -> bool:
	if not can_buy(id, level):
		return false
	ranks[id] = rank(id) + 1
	_changed()
	return true


func reset() -> void:
	ranks.clear()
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
		f.store_string(JSON.stringify({"ranks": ranks}))


# Loads ranks; if more points are spent than the level allows, resets. A save from before T121 (it holds an
# ability, bought with a point then) refunds every point: returns true, and main.gd learns the lessons free.
func load_save(level: int) -> bool:
	if not FileAccess.file_exists(SAVE_PATH):
		return false
	var d = JSON.parse_string(FileAccess.get_file_as_string(SAVE_PATH))
	if not d is Dictionary or not d.get("ranks") is Dictionary:
		return false
	ranks.clear()
	for id in d["ranks"]:
		if SkillData.is_ability(str(id)):
			save()
			return true
	for id in d["ranks"]:
		var t := Data.find(str(id))
		if not t.is_empty():
			ranks[str(id)] = clampi(int(d["ranks"][id]), 0, int(t["max"]))
	refund_other_classes()
	if spent() > maxi(0, level - 1):
		ranks.clear()
	return false


# Ranks in another class's trees are refunded (the points come back).
func refund_other_classes() -> void:
	var mine := []
	for t: Dictionary in trees():
		for tl: Dictionary in t["talents"]:
			mine.append(tl["id"])
	for id in ranks.keys():
		if not id in mine:
			ranks.erase(id)


# ---- T9 getters for abilities (numbers from data/skills.gd and data/talents.gd)
# An ability is known from the trainer (skills.gd); a talent by its rank here.
func has(id: String) -> bool:
	if SkillData.is_ability(id):
		return skills != null and skills.knows(id)
	return rank(id) > 0


func reaper() -> bool:
	return has("reaper")


func unbroken() -> bool:
	return has("unbroken")


func wildfire() -> bool:
	return has("wildfire")


func firebolt_mult() -> float:
	return float(SkillData.find("firebolt")["mult"]) * (1.0 + total("firebolt_dmg") / 100.0)


func firebolt_cooldown() -> float:
	return maxf(0.5, float(SkillData.find("firebolt")["cooldown"]) - total("firebolt_cd"))


func rush_mult() -> float:
	return float(SkillData.find("shoulder_rush")["mult"]) * (1.0 + total("rush_dmg") / 100.0)


func battering_ram() -> bool:
	return has("battering_ram")


func flash_mult() -> float:
	return float(SkillData.find("flashfire")["mult"]) * (1.0 + total("flash_dmg") / 100.0)


func flash_range() -> int:
	return int(Data.find("wide_ring")["range"]) if has("wide_ring") else int(SkillData.find("flashfire")["range"])


func burning_ward() -> bool:
	return has("burning_ward")


func charm_mult() -> float:
	return float(SkillData.find("salt_charm")["mult"]) * (1.0 + total("charm_dmg") / 100.0)


func charm_cooldown() -> float:
	return maxf(0.5, float(SkillData.find("salt_charm")["cooldown"]) - total("charm_cd"))


func thrall_mult() -> float:
	var rf: float = skills.factor("bind_drowned") if skills != null else 1.0   # the Captain's share by rank
	return float(SkillData.find("bind_drowned")["mult"]) * (1.0 + total("thrall_dmg") / 100.0) * rf


func thrall_time() -> float:
	return float(SkillData.find("bind_drowned")["duration"]) + total("thrall_time")


func grasping_deep() -> bool:   # the Drowned Captain's capstone (crew.gd)
	return has("grasping_deep")


func marsh_rot() -> bool:
	return has("marsh_rot")


func salt_circle() -> bool:
	return has("salt_circle")
