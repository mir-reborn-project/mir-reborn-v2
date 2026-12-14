# Game-logic cost: map load time and per-frame wall time while the hero walks
# from the plaza into the forest (headless, so no rendering).
#   godot --headless --path . --fixed-fps 60 -s tools/tests/perf_logic.gd
extends SceneTree
const TOWN := preload("res://data/maps.gd").TOWN    # T65: Saltmere is a province; its town stands at TOWN
var g
var t := 0.0
var last_us := 0
var frames := []
var started := false
var saltmere_ms := 0.0
func _initialize() -> void:
	g = load("res://main.tscn").instantiate()
	root.add_child(g)
func _process(delta: float) -> bool:
	t += delta
	var now := Time.get_ticks_usec()
	var dt := (now - last_us) / 1000.0
	last_us = now
	if t < 1.0:
		if t > 0.3 and frames.is_empty():
			frames.append(0.0)
			var t0 := Time.get_ticks_usec()
			g.load_map("saltmere", "S")
			saltmere_ms = (Time.get_ticks_usec() - t0) / 1000.0
			print("load_map saltmere: %.1fms" % saltmere_ms)
		return false
	if not started:
		started = true
		frames.clear()
		g.target = Vector2i(55, 30) + TOWN
		return false
	frames.append(dt)
	if t > 14.0:
		var avg := 0.0
		for s in frames: avg += s
		avg /= frames.size()
		frames.sort()
		print("walking plaza->forest: avg=%.2fms p95=%.2fms worst=%.2fms over %d frames, hero ended at %s" % [avg, frames[int(frames.size()*0.95)], frames[-1], frames.size(), g.player])
		# Loose limit: shared CI machines vary a lot; this catches big regressions only.
		var ok := avg < 8.0
		# T133: a 150x150 floor loads faster than Saltmere (it builds by sector like it)
		var t1 := Time.get_ticks_usec()
		g.load_map("warrens_2", "S")
		var floor_ms := (Time.get_ticks_usec() - t1) / 1000.0
		var fast := floor_ms < saltmere_ms
		print("%s a 150x150 floor loads in %.1f ms, Saltmere in %.1f ms" % ["PASS" if fast else "FAIL", floor_ms, saltmere_ms])
		ok = ok and fast
		print("%s logic budget: average %.2f ms per frame (limit 8 ms)" % ["PASS" if ok else "FAIL", avg])
		quit(0 if ok else 1)
	return false
