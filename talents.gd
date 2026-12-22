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
	return opened(id) and not locked(id)


# One rank in a talent of the row above (T123).
func opened(id: String) -> bool:
	var up := Data.row_above(id)
	if up.is_empty():
		return true
	for tl: Dictionary in up:
		if rank(tl["id"]) >= 1:
			return true
	return false


# A row-2 fork whose other half is bought: locked until a Reset (T123).
func locked(id: String) -> bool:
	var other := Data.fork_of(id)
	return other != "" and rank(other) > 0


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
	if spent() > maxi(0, level - 1) or not valid():
		ranks.clear()   # T123: ranks from the old trees that no longer fit the rows and forks come back as points
	return false


# Every ranked talent has its row above opened and no fork holds both halves.
func valid() -> bool:
	for id in ranks:
		if rank(id) > 0 and (not opened(id) or locked(id)):
			return false
	return true


# Ranks in another class's trees are refunded (the points come back).
func refund_other_classes() -> void:
	var mine := []
	for t: Dictionary in trees():
		for tl: Dictionary in t["talents"]:
			mine.append(tl["id"])
	for id in ranks.keys():
		if not id in mine:
			ranks.erase(id)


# ---- getters for abilities (numbers from data/skills.gd and data/talents.gd; T123: SKILLS.md section 5)
# An ability is known from the trainer (skills.gd); a talent by its rank here.
func has(id: String) -> bool:
	if SkillData.is_ability(id):
		return skills != null and skills.knows(id)
	return rank(id) > 0


func num(id: String, key: String) -> float:
	return float(Data.find(id)[key])


func spell_crit() -> float:   # Spark Eye
	return total("spell_crit") / 100.0


# Sellsword
func reaper() -> bool:
	return has("reaper")


func cleave_all() -> bool:   # Wide Arc or Reaper: every foe in reach, not the three in front
	return has("wide_arc") or reaper()


func cleave_range() -> int:
	return int(num("reaper", "range")) if reaper() else int(SkillData.find("cleave")["range"])


func cleave_mult() -> float:
	var base: float = num("reaper", "mult") if reaper() else float(SkillData.find("cleave")["mult"])
	return base * (1.0 + total("cleave_dmg") / 100.0)


func cleave_cooldown() -> float:
	var base: float = num("reaper", "cooldown") if reaper() else float(SkillData.find("cleave")["cooldown"])
	return maxf(0.5, base - total("cleave_cd"))


func deep_cut() -> bool:
	return has("deep_cut")


func skin_time() -> float:
	return float(SkillData.find("iron_skin")["duration"]) + total("skin_time")


func unbroken() -> bool:
	return has("unbroken")


func thorned_skin() -> bool:
	return has("thorned_skin")


func hold_per() -> float:   # Hold the Line's share a foe, with Hold Fast
	return float(SkillData.find("hold_the_line")["per_foe"]) + num("hold_fast", "per_foe") * rank("hold_fast")


func hold_cap() -> float:
	return float(SkillData.find("hold_the_line")["cap"]) + num("hold_fast", "cap") * rank("hold_fast")


func iron_call() -> bool:
	return has("iron_call")


func rush_mult() -> float:
	return float(SkillData.find("shoulder_rush")["mult"]) * (1.0 + total("rush_dmg") / 100.0)


func rush_range() -> int:
	return int(num("long_charge", "range")) if has("long_charge") else int(SkillData.find("shoulder_rush")["range"])


func rush_stun() -> float:
	return num("long_charge", "stun") if has("long_charge") else float(SkillData.find("shoulder_rush")["stun"])


func battering_ram() -> bool:
	return has("battering_ram")


func sunder_low() -> float:   # Headsman
	return float(SkillData.find("sunder")["low"]) + total("sunder_low") / 100.0


func relentless() -> bool:
	return has("relentless")


# Ashcaller
func firebolt_mult() -> float:
	return float(SkillData.find("firebolt")["mult"]) * (1.0 + total("firebolt_dmg") / 100.0)


func firebolt_cooldown() -> float:
	return maxf(0.5, float(SkillData.find("firebolt")["cooldown"]) - total("firebolt_cd"))


func wildfire() -> bool:
	return has("wildfire")


func searing_mark() -> bool:
	return has("searing_mark")


func leaping_flame() -> bool:
	return has("leaping_flame")


func flash_mult() -> float:
	return float(SkillData.find("flashfire")["mult"]) * (1.0 + total("flash_dmg") / 100.0)


func flash_range() -> int:
	return int(Data.find("wide_ring")["range"]) if has("wide_ring") else int(SkillData.find("flashfire")["range"])


func burning_ground() -> bool:
	return has("burning_ground")


func backdraft() -> bool:
	return has("backdraft")


func ward_per_mana() -> float:   # Dense Ash
	return float(SkillData.find("ash_ward")["per_mana"]) - total("ward_mana")


func burning_ward() -> bool:
	return has("burning_ward")


func cinder_veil() -> bool:
	return has("cinder_veil")


func rekindle() -> bool:
	return has("rekindle")


# Saltbinder
func charm_mult() -> float:
	return float(SkillData.find("salt_charm")["mult"]) * (1.0 + total("charm_dmg") / 100.0)


func charm_cooldown() -> float:
	return maxf(0.5, float(SkillData.find("salt_charm")["cooldown"]) - total("charm_cd"))


func marsh_rot() -> bool:
	return has("marsh_rot")


func salt_shards() -> bool:
	return has("salt_shards")


func creeping_blight() -> bool:
	return has("creeping_blight")


func mend_heal() -> float:   # Deep Brine
	return float(SkillData.find("brine_mend")["heal"]) + total("mend_heal") / 100.0


func mend_time() -> float:   # Quick Mend
	return num("quick_mend", "duration") if has("quick_mend") else float(SkillData.find("brine_mend")["duration"])


func mend_cooldown() -> float:
	return float(SkillData.find("brine_mend")["cooldown"]) - (num("quick_mend", "cooldown") if has("quick_mend") else 0.0)


func salt_circle() -> bool:
	return has("salt_circle")


func mark_more() -> float:   # Bitterness
	return float(SkillData.find("bitter_mark")["more"]) + total("mark_more") / 100.0


func blood_tithe() -> bool:
	return has("blood_tithe")


func thrall_mult() -> float:
	var rf: float = skills.factor("bind_drowned") if skills != null else 1.0   # the Captain's share by rank
	return float(SkillData.find("bind_drowned")["mult"]) * (1.0 + total("thrall_dmg") / 100.0) * rf


const FOREVER := 1.0e9   # T139b: Long Binding keeps the Captain up until he falls (spawn_npc's own "life" for the town's folk)


func thrall_time() -> float:   # Long Binding (T139b: no end)
	return FOREVER if has("long_binding") else float(SkillData.find("bind_drowned")["duration"])


func crew_hp() -> float:   # Hard Crew
	return num("hard_crew", "hp") if has("hard_crew") else 1.0


func taunt_every() -> float:
	return num("hard_crew", "taunt_every") if has("hard_crew") else float(SkillData.find("bind_drowned")["taunt_every"])


func raise_every() -> float:   # Swift Tide
	return maxf(1.0, float(SkillData.find("bind_drowned")["raise_every"]) - total("raise_sooner"))


func press_gang() -> bool:   # T130: the crew's kills rise (crew.gd)
	return has("press_gang")


func grasping_deep() -> bool:   # the Drowned Captain's capstone (crew.gd)
	return has("grasping_deep")
