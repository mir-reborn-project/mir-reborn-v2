extends RefCounted
# Quest state, one record per chain (data/quests.gd CHAINS): started, quests paid out,
# progress counters. Saved to user://quests.json.

const Data := preload("res://data/quests.gd")
const SAVE_PATH := "user://quests.json"

var have := Callable()   # T129c: how many of an item the hero carries ("bring" quests count the bag)
var recs := {}    # chain id -> {"started": bool, "turned_in": int, "progress": Array[int]}


func _init() -> void:
	reset()


func reset() -> void:
	recs = {}
	for c: String in Data.CHAINS:
		recs[c] = {"started": false, "turned_in": 0, "progress": _zeros(c)}


func _zeros(c: String) -> Array:
	var a := []
	a.resize(Data.CHAINS[c]["quests"].size())
	a.fill(0)
	return a


func list(c: String) -> Array:
	return Data.CHAINS[c]["quests"]


func giver(c: String) -> String:
	return Data.CHAINS[c]["giver"]


func started(c: String) -> bool:
	return recs[c]["started"]


func turned_in(c: String) -> int:
	return recs[c]["turned_in"]


func progress(c: String, i: int) -> int:
	var q: Dictionary = list(c)[i]
	if q["kind"] == "bring":
		return mini(have.call(q["target"]), int(q["n"])) if have.is_valid() and started(c) and i == current(c) else 0
	return recs[c]["progress"][i]


func all_done(c: String) -> bool:
	return turned_in(c) >= list(c).size()


# Index of the quest being tracked (-1 if the chain is finished).
func current(c: String) -> int:
	return -1 if all_done(c) else turned_in(c)


func is_complete(c: String, i: int) -> bool:
	return progress(c, i) >= int(list(c)[i]["n"])


func start(c: String) -> void:
	recs[c]["started"] = true
	save()


func pay_out(c: String) -> void:
	recs[c]["turned_in"] += 1
	save()


# T129c: the current "bring" quests still short of pelts that this monster type gives.
func bounties(kind: String) -> Array[Dictionary]:
	var out: Array[Dictionary] = []
	for c: String in Data.CHAINS:
		var i := current(c)
		if started(c) and i >= 0 and list(c)[i].get("from", "") == kind and not is_complete(c, i):
			out.append(list(c)[i])
	return out


# T129c: {"title", "giver"} if picking up this item has just filled a "bring" quest, else empty.
func filled(id: String) -> Dictionary:
	for c: String in Data.CHAINS:
		var i := current(c)
		if started(c) and i >= 0 and list(c)[i]["kind"] == "bring" and list(c)[i]["target"] == id \
				and have.call(id) == int(list(c)[i]["n"]):
			return {"title": list(c)[i]["title"], "giver": giver(c)}
	return {}


# Records an event for every started chain; returns {"title", "giver"} of quests that just became complete.
func note(kind: String, target: String) -> Array[Dictionary]:
	var out: Array[Dictionary] = []
	for c: String in Data.CHAINS:
		if not started(c):
			continue
		var qs := list(c)
		for i in range(turned_in(c), qs.size()):
			var q: Dictionary = qs[i]
			if q["kind"] == kind and q["target"] == target and not is_complete(c, i):
				recs[c]["progress"][i] += 1
				if is_complete(c, i):
					out.append({"title": q["title"], "giver": giver(c)})
	if not out.is_empty() or kind == "kill":
		save()
	return out


# One line for the HUD for the first started, unfinished chain, "" if nothing to show.
func tracker() -> String:
	for c: String in Data.CHAINS:
		var i := current(c)
		if not started(c) or i < 0:
			continue
		var q: Dictionary = list(c)[i]
		if is_complete(c, i):
			return "Quest: %s - return to %s" % [q["title"], giver(c)]
		if q["n"] > 1:
			return "Quest: %s (%d/%d)" % [q["title"], progress(c, i), q["n"]]
		return "Quest: %s" % q["title"]
	return ""


func to_dict() -> Dictionary:
	return {"chains": recs}


func save() -> void:
	var f := FileAccess.open(SAVE_PATH, FileAccess.WRITE)
	if f != null:
		f.store_string(JSON.stringify(to_dict()))


# Loads a save dictionary: {"chains": {...}} or the old single-chain format (-> "hale").
func load_dict(d: Dictionary) -> void:
	reset()
	var src := {}
	if d.has("chains") and d["chains"] is Dictionary:
		src = d["chains"]
	else:
		src = {"hale": d}
	for c: String in Data.CHAINS:
		if not src.has(c) or not src[c] is Dictionary:
			continue
		var r: Dictionary = src[c]
		var n: int = list(c).size()
		recs[c]["started"] = bool(r.get("started", false))
		recs[c]["turned_in"] = clampi(int(r.get("turned_in", 0)), 0, n)
		var p: Array = r.get("progress", [])
		for i in mini(p.size(), n):
			recs[c]["progress"][i] = int(p[i])


func load_save() -> void:
	if not FileAccess.file_exists(SAVE_PATH):
		return
	var d = JSON.parse_string(FileAccess.get_file_as_string(SAVE_PATH))
	if d is Dictionary:
		load_dict(d)
