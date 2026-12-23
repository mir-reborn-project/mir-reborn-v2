extends RefCounted
# Skill state (T121, SKILLS.md sections 3-4): the lessons learned from the class's trainer, training points
# and rank per ability (ranks by use, Mir's training), and the ability kill power feeds. Saved to
# user://skills.json. The class's level-1 lesson is always known. Content is data/skills.gd.

const Data := preload("res://data/skills.gd")
const StoneData := preload("res://data/stones.gd")   # T124
const SAVE_PATH := "user://skills.json"
const SAVE_EVERY_MS := 10000   # points are saved at most this often (and at every rank and lesson)

signal changed
signal ranked(id: String, rank: int)

var learned: Array = []     # lesson ids (abilities and passives)
var points := {}            # ability id -> training points in all
var ranks := {}             # ability id -> rank (1-3)
var marked := ""            # the ability kill power feeds (T46); "" = the first known
var class_of := Callable()  # returns the hero's class id; set by main.gd
var settings := {}          # T124: ability id or "strike" -> stone item ids by socket ("" = empty); saved
var in_combat := Callable() # T124: true while fighting (stones are set out of combat only); set by main.gd
var _saved_ms := 0


func cls() -> String:
	if class_of.is_valid() and str(class_of.call()) != "":
		return str(class_of.call())
	return "sellsword"


# The hero's class's lessons, in level order.
func lessons() -> Array:
	return Data.LESSONS.get(cls(), [])


# The lesson that teaches id, in its own class's list ({} if none).
func lesson_of(id: String) -> Dictionary:
	var row := Data.find(id)
	return Data.lesson(str(row.get("class", "")), id) if not row.is_empty() else {}


func knows(id: String) -> bool:
	if id in learned:
		return true
	var l := Data.lesson(cls(), id)
	return not l.is_empty() and int(l["level"]) <= 1


# The known abilities of the hero's class, in lesson order (the HUD's rings).
func ability_ids() -> Array:
	var out := []
	for l: Dictionary in lessons():
		if Data.is_ability(l["id"]) and knows(l["id"]):
			out.append(l["id"])
	return out


# Can kill power feed it? (T181: not Cinder Step, which deals no blow.)
func markable(id: String) -> bool:
	return not Data.find(id).get("no_mark", false)


# The marked ability if known, else the first known one that takes a mark, else "".
func marked_id() -> String:
	var own := ability_ids().filter(markable)
	if marked in own:
		return marked
	return str(own[0]) if not own.is_empty() else ""


func mark(id: String) -> void:
	if id in ability_ids() and markable(id):
		marked = id
		_changed()


func rank(id: String) -> int:
	if not knows(id) or not Data.is_ability(id):
		return 0
	return maxi(1, int(ranks.get(id, 1)))


func pts(id: String) -> int:
	return int(points.get(id, 0))


# The ability's main number (damage, duration, heal, the Captain's share) at its rank.
func factor(id: String) -> float:
	var r := rank(id)
	return 1.0 + float(Data.RANKS[r - 1]["bonus"]) if r > 0 else 1.0


# Cinder Step's reach in tiles (T181): 4, 5 and 6 by rank.
func step_reach() -> int:
	return int(Data.find("cinder_step")["reach"]) + maxi(1, rank("cinder_step")) - 1


# The ability's text, with the numbers its rank moves.
func text_of(id: String) -> String:
	var row := Data.find(id)
	var s := str(row["text"])
	if id == "cinder_step":
		s = s.replace("up to %d tiles" % int(row["reach"]), "up to %d tiles" % step_reach())
	return s


# The next rank's row ({} at rank 3) and the level it needs.
func next_rank(id: String) -> Dictionary:
	var r := rank(id)
	return Data.RANKS[r] if r > 0 and r < Data.RANKS.size() else {}


func next_level(id: String) -> int:
	var nr := next_rank(id)
	return int(lesson_of(id).get("level", 1)) + int(nr["level"]) if not nr.is_empty() else 0


# Why a lesson can't be learned now ("" = it can): learned, wrong class, level, gold.
func why_not(id: String, inv) -> String:
	if knows(id):
		return "Learned"
	var l := Data.lesson(cls(), id)
	if l.is_empty():
		return "Not your lesson"
	if inv.level < int(l["level"]):
		return "Level %d" % int(l["level"])
	if inv.gold < int(l["gold"]):
		return "%d gold" % int(l["gold"])
	return ""


# Buys a lesson for gold (through inventory's add_gold). True if learned.
func learn(id: String, inv) -> bool:
	if why_not(id, inv) != "":
		return false
	var price := int(Data.lesson(cls(), id)["gold"])
	if price > 0:
		inv.add_gold(-price)
	learned.append(id)
	_changed()
	return true


# A cast that hit or took effect: its base cooldown in points; ranks up when points and level allow.
func train(id: String, level: int) -> void:
	if not knows(id) or not Data.is_ability(id):
		return
	points[id] = pts(id) + int(round(float(Data.find(id)["cooldown"])))
	var up := false
	while true:
		var nr := next_rank(id)
		if nr.is_empty() or pts(id) < int(nr["points"]) or level < next_level(id):
			break
		ranks[id] = int(nr["rank"])
		up = true
		ranked.emit(id, int(nr["rank"]))
	if up:
		_changed()
	elif Time.get_ticks_msec() - _saved_ms > SAVE_EVERY_MS:
		save()


# Every lesson the level allows, free (old saves: talents.json held abilities). Returns how many.
func learn_free(level: int) -> int:
	var n := 0
	for l: Dictionary in lessons():
		if int(l["level"]) <= level and not l["id"] in learned:
			learned.append(l["id"])
			n += 1
	_changed()
	return n


# Dev menu: every lesson of the class at rank 3.
func learn_all() -> void:
	for l: Dictionary in lessons():
		if not l["id"] in learned:
			learned.append(l["id"])
		if Data.is_ability(l["id"]):
			points[l["id"]] = maxi(pts(l["id"]), int(Data.RANKS[2]["points"]))
			ranks[l["id"]] = 3
	_changed()


# Tests: learn these without the trainer.
func teach(ids: Array) -> void:
	for id in ids:
		if not id in learned:
			learned.append(id)
	_changed()


func forget() -> void:
	learned.clear()
	points.clear()
	ranks.clear()
	marked = ""
	settings.clear()
	_changed()


# Stones' settings (T124, SKILLS.md section 6) --------------------------------
# Sockets: one in every known ability at ranks 1-2, two at rank 3; one on the Strike from level 1.
func sockets(slot: String) -> int:
	if slot == "strike":
		return 1
	var r := rank(slot)
	return 0 if r == 0 else (2 if r >= 3 else 1)


func stone_at(slot: String, i: int) -> String:
	var row: Array = settings.get(slot, [])
	return str(row[i]) if i >= 0 and i < row.size() else ""


# The stones that ride a ring now (its sockets' worth, empties skipped).
func stones_in(slot: String) -> Array:
	var out := []
	for i in sockets(slot):
		if stone_at(slot, i) != "":
			out.append(stone_at(slot, i))
	return out


# Why item_id can't go into socket i of slot ("" = it can).
func why_not_set(slot: String, i: int, item_id: String) -> String:
	var k := StoneData.kind_of(item_id)
	if k == "":
		return "Not a stone"
	if in_combat.is_valid() and in_combat.call():
		return "Not in a fight"
	if i < 0 or i >= sockets(slot):
		return "No socket"
	if slot in StoneData.SELF_BUFFS and not k in StoneData.ONLY_HAGSTONE:
		return "Only a Hagstone"
	if slot == "strike" and k in StoneData.ONLY_HAGSTONE:
		return "Not on the Strike"
	for j in sockets(slot):
		if j != i and StoneData.kind_of(stone_at(slot, j)) == k:
			return "One %s a ring" % StoneData.STONES[k]["name"]
	return ""


# Sets the bag's stone at index into socket i of slot; what was there goes back to the bag. "" if set, else why not.
func set_stone(slot: String, i: int, index: int, inv) -> String:
	if index < 0 or index >= inv.bag.size():
		return "Nothing there"
	var id: String = inv.bag[index]
	var why := why_not_set(slot, i, id)
	if why != "":
		return why
	var row: Array = (settings.get(slot, []) as Array).duplicate()
	while row.size() <= i:
		row.append("")
	var old := str(row[i])
	if old != "" and inv.count_at(index) > 1 and not inv.has_room(old):
		return "Bag is full"   # the stack keeps its slot, so the old stone has none
	inv.remove(index)
	if old != "":
		inv.add(old)   # the stone just taken out of the bag left room
	row[i] = id
	settings[slot] = row
	_changed()
	return ""


# Takes the stone in socket i of slot back to the bag (out of combat, with room). True if taken.
func take_out(slot: String, i: int, inv) -> bool:
	var id := stone_at(slot, i)
	if id == "" or (in_combat.is_valid() and in_combat.call()) or not inv.add(id):
		return false
	settings[slot][i] = ""
	_changed()
	return true


# Passive numbers ----------------------------------------------------------
func heal_factor() -> float:   # Brine Blood
	return float(Data.find("brine_blood")["healing"]) if knows("brine_blood") else 1.0


func dot_factor() -> float:    # Lingering Salt
	return float(Data.find("lingering_salt")["longer"]) if knows("lingering_salt") else 1.0


func _changed() -> void:
	save()
	changed.emit()


func save() -> void:
	_saved_ms = Time.get_ticks_msec()
	var f := FileAccess.open(SAVE_PATH, FileAccess.WRITE)
	if f != null:
		f.store_string(JSON.stringify({"learned": learned, "points": points, "ranks": ranks, "marked": marked, "settings": settings}))


func load_save() -> void:
	learned.clear()
	points.clear()
	ranks.clear()
	marked = ""
	settings.clear()
	if not FileAccess.file_exists(SAVE_PATH):
		return
	var d = JSON.parse_string(FileAccess.get_file_as_string(SAVE_PATH))
	if not d is Dictionary:
		return
	for id in d.get("learned", []):
		if not Data.find(str(id)).is_empty() and not str(id) in learned:
			learned.append(str(id))
	for id in d.get("points", {}):
		points[str(id)] = int(d["points"][id])
	for id in d.get("ranks", {}):
		ranks[str(id)] = clampi(int(d["ranks"][id]), 1, Data.RANKS.size())
	marked = str(d.get("marked", ""))
	var st = d.get("settings", {})
	if st is Dictionary:
		for slot in st:
			if st[slot] is Array:
				settings[str(slot)] = (st[slot] as Array).map(func(x): return str(x) if StoneData.kind_of(str(x)) != "" else "")
