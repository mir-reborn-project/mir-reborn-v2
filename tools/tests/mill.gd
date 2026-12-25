# T180: the mill's works at Saltmere's mill: the wheel's node turns (every one of its pictures shown), its water runs (falls.gdshader),
# it is slower at midnight than at noon, it sorts behind a hero before the house's corner and in front of the house's own columns
# under it, and it goes with the house's sector when the hero walks away and comes back with him; the weir and the launder are
# placed, their water runs, and nobody can stand in the launder; the lantern by the wheel is a lamp; the race's wall stands on
# bank, not on the stream (its water ran out from under the stone), and nobody can stand there.
#   godot --headless --path . --fixed-fps 60 -s tools/tests/mill.gd
extends SceneTree
const Wheel := preload("res://mill_wheel.gd")
const YARD := Vector2i(224, 57)
const LAUNDER: Array[Vector2i] = [Vector2i(228, 45), Vector2i(228, 46), Vector2i(228, 47)]
var g
var t := 0.0
var step := 0
var seen := {}
var from := 0.0
var fails := 0


func _initialize() -> void:
	g = load("res://main.tscn").instantiate()
	root.add_child(g)


func check(ok: bool, what: String) -> void:
	print(("PASS " if ok else "FAIL ") + what)
	if not ok:
		fails += 1


func wheels() -> Array:
	return g.actors.get_children().filter(func(n): return n.get_script() == Wheel and not n.is_queued_for_deletion())


func stand(at: Vector2i) -> void:
	g.player = at
	g.draw_grid = Vector2(at)
	g.target = at
	g.world.update_sectors(true)


func _process(delta: float) -> bool:
	t += delta
	match step:
		0:
			if t < 1.0:
				return false
			g.daynight.paused = true
			g.daynight.time = 0.5
			stand(YARD)
			step = 1
			t = 0.0
		1:
			for w in wheels():
				seen[w.frame] = true
			if t < 2.0:
				return false
			var all := wheels()
			check(all.size() == 1 and seen.size() == 8, "one wheel, turning through its 8 pictures (%d wheels, %d pictures)" % [all.size(), seen.size()])
			if all.is_empty():
				quit(1)
				return true
			var w: Sprite2D = all[0]
			check(w.get_child_count() == 1 and (w.get_child(0).material as ShaderMaterial).get_shader_parameter("flow") != null, "the water on it runs")
			var hero: float = g.grid_to_screen(Vector2(226, 55)).y
			var mill: Array = g.buildings.filter(func(b): return b["rect"].has_point(Vector2i(223, 50)))[0]["slices"]
			var span := w.get_rect()
			var over := mill.filter(func(sl): return sl.position.x > w.position.x + span.position.x and sl.position.x < w.position.x + span.end.x and sl.position.y >= w.position.y)
			check(w.position.y < hero and over.is_empty(), "it sorts behind a hero at the house's corner, before the house (%d columns over it)" % over.size())
			for id in ["weir", "launder"]:
				var bs: Array = g.buildings.filter(func(b): return b.get("rock", "") == id)
				check(bs.size() == 1 and bs[0]["slices"][0].material != null, "the %s stands and its water runs" % id)
			check(LAUNDER.all(func(c): return g.astar.is_point_solid(c)), "nobody stands in the launder")
			var foot := range(48, 55).map(func(y): return Vector2i(228, y))
			check(foot.all(func(c): return g.world.ground_at(c) == g.ground_names.find("mud") and g.astar.is_point_solid(c)), "the race's wall stands on bank, and nobody in it")
			check(g.lamps.size() > 0 and g.lamps.any(func(p): return p.distance_to(w.position + span.get_center()) < 260.0), "a lamp by the wheel")
			g.daynight.time = 0.0
			from = w.clock
			step = 2
			t = 0.0
		2:
			if t < 1.0:
				return false
			var ran := fposmod(wheels()[0].clock - from, 8.0)
			check(ran > 1.0 and ran < 5.0, "slower at midnight (%.1f pictures a second, %.0f by day)" % [ran / t, Wheel.FPS])
			stand(Vector2i(130, 220))
			step = 3
			t = 0.0
		3:
			if t < 0.5:
				return false
			check(wheels().is_empty(), "it goes with its sector")
			stand(YARD)
			step = 4
			t = 0.0
		4:
			if t < 0.5:
				return false
			check(wheels().size() == 1, "and comes back with it")
			print("mill: %s" % ("PASS" if fails == 0 else "%d FAILED" % fails))
			quit(1 if fails else 0)
			return true
	return false
