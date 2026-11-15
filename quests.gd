extends RefCounted
# Quest chain state: which quest is next, progress counters, saved to user://quests.json.

const Data := preload("res://data/quests.gd")
const SAVE_PATH := "user://quests.json"

var started := false
var turned_in := 0                       # quests paid out so far
var progress: Array[int] = [0, 0, 0]


func all_done() -> bool:
	return turned_in >= Data.CHAIN.size()


# Index of the quest being tracked (-1 if the chain is finished).
func current() -> int:
	return -1 if all_done() else turned_in


func is_complete(i: int) -> bool:
	return progress[i] >= int(Data.CHAIN[i]["n"])


func start() -> void:
	started = true
	save()


# Records an event; returns the titles of quests that just became complete.
func note(kind: String, target: String) -> Array[String]:
	var out: Array[String] = []
	if not started:
		return out
	for i in range(turned_in, Data.CHAIN.size()):
		var q: Dictionary = Data.CHAIN[i]
		if q["kind"] == kind and q["target"] == target and not is_complete(i):
			progress[i] += 1
			if is_complete(i):
				out.append(q["title"])
	if not out.is_empty() or kind == "kill":
		save()
	return out


# One line for the HUD, "" if nothing to show.
func tracker() -> String:
	var i := current()
	if not started or i < 0:
		return ""
	var q: Dictionary = Data.CHAIN[i]
	if is_complete(i):
		return "Quest: %s - return to %s" % [q["title"], Data.GIVER]
	if q["n"] > 1:
		return "Quest: %s (%d/%d)" % [q["title"], progress[i], q["n"]]
	return "Quest: %s" % q["title"]


func save() -> void:
	var f := FileAccess.open(SAVE_PATH, FileAccess.WRITE)
	if f != null:
		f.store_string(JSON.stringify({"started": started, "turned_in": turned_in, "progress": progress}))


func load_save() -> void:
	if not FileAccess.file_exists(SAVE_PATH):
		return
	var d = JSON.parse_string(FileAccess.get_file_as_string(SAVE_PATH))
	if not d is Dictionary:
		return
	started = bool(d.get("started", false))
	turned_in = clampi(int(d.get("turned_in", 0)), 0, Data.CHAIN.size())
	var p: Array = d.get("progress", [])
	for i in mini(p.size(), progress.size()):
		progress[i] = int(p[i])
