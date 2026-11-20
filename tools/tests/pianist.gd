# The inn's pianist (owner request, 2026-11-20): in the Tarred Gull a pianist sits at the piano by
# the hearth (his own sprite set, facing it), the piano stands on its two tiles, and the piano loop
# plays from it without a break: louder beside the piano than in the back room, and gone once the
# hero is back in Saltmere. Tapping Marta (drawn facing one way only) leaves her standing there.
#   godot --headless --path . --fixed-fps 60 -s tools/tests/pianist.gd
extends SceneTree
var g
var t := 0.0
var step := 0
var ok := true
var near_db := 0.0


func check(cond: bool, what: String) -> void:
	print(("ok   " if cond else "FAIL ") + what)
	ok = ok and cond


func _initialize() -> void:
	g = load("res://main.tscn").instantiate()
	root.add_child(g)


func _process(delta: float) -> bool:
	t += delta
	if t < 0.3:
		return false
	t = 0.0
	match step:
		0:
			g.load_map("inn", "S")
			g.player = Vector2i(2, 8)          # beside the piano
		1:
			var fenn = null
			for n: Dictionary in g.npcs:
				if n["kind"] == "pianist":
					fenn = n
			check(fenn != null, "the inn has a pianist")
			if fenn != null:
				check(fenn["set"] == "pianist" and fenn["pos"] == Vector2i(2, 9), "he uses his own sprites (%s) at (2, 9) (%s)" % [fenn["set"], fenn["pos"]])
				check((fenn["spr"] as Sprite2D).visible, "his figure is drawn")
			check(g.is_solid(Vector2i(1, 8)) and g.is_solid(Vector2i(1, 9)), "the piano stands on (1, 8) and (1, 9)")
			check(g.sound.loops.size() == 1, "one looping emitter in the inn (%d)" % g.sound.loops.size())
			if g.sound.loops.size() == 1:
				var p: AudioStreamPlayer2D = g.sound.loops[0]["player"]
				check(p.playing and p.stream.resource_path.ends_with("piano_1.ogg"), "it plays the piano loop")
				near_db = p.volume_db
			g.player = Vector2i(1, 1)          # the far corner of the back room, two tiles from Marta
			for n: Dictionary in g.npcs:
				if n["kind"] == "innkeeper":
					g.chat_with = n                 # as if tapped
		2:
			if g.sound.loops.size() == 1:
				var far_db: float = (g.sound.loops[0]["player"] as AudioStreamPlayer2D).volume_db
				check(far_db < near_db - 3.0, "quieter in the back room (%.1f dB) than by the piano (%.1f dB)" % [far_db, near_db])
			for n: Dictionary in g.npcs:
				if n["kind"] == "innkeeper":
					check(g.chat_with == null and n["face"] == "180" and (n["spr"] as Sprite2D).visible,
						"tapped, Marta answers and stays drawn (facing %s)" % n["face"])
			g.load_map("saltmere", "S")
		3:
			check(g.sound.loops.is_empty(), "no piano in Saltmere")
			print("PASS pianist" if ok else "FAIL pianist")
			quit(0 if ok else 1)
	step += 1
	return false
