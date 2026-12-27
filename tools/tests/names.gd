# Every `game.<name>` (the tests' `g.<name>`) is there. The scripts hold the game untyped, and a name that has moved to another
# file fails only when its line runs, so this reads them all: main.gd and its parts must have what is asked of them.
#   godot --headless --path . -s tools/tests/names.gd
extends SceneTree
const PARTS := {"world": "res://world.gd", "mobs": "res://monsters.gd", "folk": "res://npcs.gd", "painter": "res://painter.gd"}
const DIRS := ["res://", "res://tools/", "res://tools/tests/"]


# The functions, variables and constants of a script, and of the engine's class under it.
func names_of(path: String) -> Dictionary:
	var s: GDScript = load(path)
	var out := {"new": true}
	var base := s.get_instance_base_type()
	for list: Array in [s.get_script_method_list(), s.get_script_property_list(), s.get_script_signal_list(),
			ClassDB.class_get_method_list(base), ClassDB.class_get_property_list(base), ClassDB.class_get_signal_list(base)]:
		for d: Dictionary in list:
			out[d["name"]] = true
	for c: String in s.get_script_constant_map():
		out[c] = true
	return out


func _initialize() -> void:
	var main := names_of("res://main.gd")
	var parts := {}
	for p: String in PARTS:
		parts[p] = names_of(PARTS[p])
	var quoted := RegEx.create_from_string("\"(\\\\.|[^\"\\\\])*\"")
	var asked := RegEx.create_from_string("(?<![\\w.])(game|g)\\.(\\w+)(?:\\.(\\w+))?")
	var holds_g := RegEx.create_from_string("(?m)^var g\\b(?!:)")   # elsewhere `g` is a grid point, a group, a gradient
	var own := RegEx.create_from_string("(?<![\\w.])(world|mobs|folk|painter)\\.(\\w+)")   # main.gd's own way to its parts
	var fails := 0
	var read := 0
	for dir: String in DIRS:
		for f in DirAccess.get_files_at(dir):
			if not f.ends_with(".gd"):
				continue
			read += 1
			var text := FileAccess.get_file_as_string(dir + f)
			if dir != "res://" and not text.contains("res://main.tscn"):
				continue     # its `g` is something else
			var is_g := holds_g.search(text) != null
			var i := 0
			for line in text.split("\n"):
				i += 1
				var code := quoted.sub(line, "\"\"", true).get_slice("#", 0)
				for m in asked.search_all(code):
					if m.get_string(1) == "g" and not is_g:
						continue
					var part := m.get_string(2)
					var gone := not main.has(part)
					if parts.has(part) and m.get_string(3) != "":
						gone = not parts[part].has(m.get_string(3))
					if gone:
						fails += 1
						print("FAIL %s%s:%d asks for %s" % [dir, f, i, m.get_string()])
				if f == "main.gd":
					for m in own.search_all(code):
						if not parts[m.get_string(1)].has(m.get_string(2)):
							fails += 1
							print("FAIL %s%s:%d asks for %s" % [dir, f, i, m.get_string()])
	print("PASS names: %d scripts read" % read if fails == 0 else "FAIL names: %d" % fails)
	quit(0 if fails == 0 else 1)
