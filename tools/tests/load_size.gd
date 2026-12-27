# What the scripts alone weigh in memory once main.gd and all it names are loaded (2026-12-27). Splitting main.gd made it 26 MB
# more (59 for 33; ~10 in a release build) with nothing to see: Godot kept parsed script twice over when monsters.gd held
# `game` typed as main.gd. A new part that pushes this over the limit: hold `game` untyped in it, and type its locals.
#   godot --headless --path . -s tools/tests/load_size.gd
extends SceneTree
const LIMIT := 45.0      # MB


func _initialize() -> void:
	var before := OS.get_static_memory_usage()
	root.set_meta("main", load("res://main.gd"))
	var mb := (OS.get_static_memory_usage() - before) / 1048576.0
	print("%s load size: main.gd and all it names take %.1f MB (limit %d)" % ["PASS" if mb < LIMIT else "FAIL", mb, LIMIT])
	quit(0 if mb < LIMIT else 1)
