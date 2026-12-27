extends RefCounted
# The save files (user://save.json, quests.json, skills.json, talents.json): inventory.gd, quests.gd, skills.gd and talents.gd
# each keep one and say what is in it; how it is written and read is here.

const FILES := ["user://save.json", "user://talents.json", "user://quests.json", "user://skills.json"]


# Written beside the old file and put in its place only once it is whole: a phone that kills the game half way through
# a save (or has no room left) keeps the last good one, not a cut-off file that reads as a new hero.
static func write(path: String, data: Dictionary) -> bool:
	var part := path + ".part"
	var f := FileAccess.open(part, FileAccess.WRITE)
	if f == null:
		return false
	var whole := f.store_string(JSON.stringify(data))
	f.close()
	return whole and DirAccess.rename_absolute(part, path) == OK


# What a file holds; {} when there is none or it can't be read.
static func read(path: String) -> Dictionary:
	if not FileAccess.file_exists(path):
		return {}
	var data = JSON.parse_string(FileAccess.get_file_as_string(path))
	return data if data is Dictionary else {}
