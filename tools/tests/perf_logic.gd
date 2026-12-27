# Game-logic cost: map load time and per-frame wall time while the hero walks
# from the plaza into the forest (headless, so no rendering).
# T200: and a second load of Saltmere, as when the hero comes back through a door, against the first.
#   godot --headless --path . --fixed-fps 60 -s tools/tests/perf_logic.gd
extends SceneTree
const TOWN := preload("res://data/maps.gd").TOWN    # T65: Saltmere is a province; its town stands at TOWN
var g
var t := 0.0
var last_us := 0
var frames := []
var salt_ms := 0.0
var again_ms := INF
var started := false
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
			g.world.kept.clear()      # (the game loaded it at its start, behind the start screen)
			var t0 := Time.get_ticks_usec()
			g.load_map("saltmere", "S")
			salt_ms = (Time.get_ticks_usec() - t0) / 1000.0
			print("load_map saltmere: %.1fms" % salt_ms)
			for _k in 2:      # (the better of two: a shared machine's hiccup is not the load's)
				g.load_map("inn", g.Maps.MAPS["inn"].get("start", "S"))
				t0 = Time.get_ticks_usec()
				g.load_map("saltmere", "S")
				again_ms = minf(again_ms, (Time.get_ticks_usec() - t0) / 1000.0)
			print("load_map saltmere again: %.1fms" % again_ms)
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
		print("%s logic budget: average %.2f ms per frame (limit 8 ms)" % ["PASS" if ok else "FAIL", avg])
		# T133: a 150x150 floor (the biggest of them) loads faster than Saltmere
		var worst := 0.0
		for id: String in g.Dungeons.FLOORS:
			var f0 := Time.get_ticks_usec()
			g.load_map(id, "S")
			var ms := (Time.get_ticks_usec() - f0) / 1000.0
			worst = maxf(worst, ms)
			print("load_map %s: %.1fms" % [id, ms])
		var fok := worst < salt_ms
		print("%s floor loads: slowest %.1f ms against Saltmere's %.1f ms" % ["PASS" if fok else "FAIL", worst, salt_ms])
		var aok := again_ms <= salt_ms * 0.5
		print("%s back in Saltmere: a second load takes %.1f ms, the first %.1f ms (limit half)" % ["PASS" if aok else "FAIL", again_ms, salt_ms])
		quit(0 if ok and fok and aok else 1)
	return false
