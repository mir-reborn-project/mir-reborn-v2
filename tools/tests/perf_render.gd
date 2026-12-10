# Rendered-frame cost per area: draw calls, objects, video/texture memory.
# Needs a display (e.g. xvfb-run) and a real renderer:
#   xvfb-run -s "-screen 0 1280x720x24" godot --path . --rendering-driver opengl3 --resolution 1280x720 -s tools/tests/perf_render.gd
extends SceneTree
const TOWN := preload("res://data/maps.gd").TOWN    # T65: Saltmere is a province; its town stands at TOWN
var g
var t := 0.0
var step := 0
var pending := -1
# Phone budget (see CLAUDE.md); the run fails if any area goes over.
const MAX_DRAW_CALLS := 400
const MAX_TEXTURE_MB := 100.0
var worst_calls := 0
var worst_tex := 0.0
var spots := [["town plaza", Vector2i(30, 57) + TOWN], ["forest", Vector2i(62, 34) + TOWN], ["shore", Vector2i(62, 67) + TOWN], ["heath", Vector2i(150, 40)], ["barrows", Vector2i(34, 24)], ["warrens", Vector2i(20, 14)], ["deep runs", Vector2i(-1, -1)], ["hollow", Vector2i(22, 27)], ["drowned crypts", Vector2i(50, 44)], ["vael chamber", Vector2i(9, 10)], ["night plaza", Vector2i(30, 57) + TOWN], ["inn", Vector2i(4, 6)]]
func _initialize() -> void:
	g = load("res://main.tscn").instantiate()
	root.add_child(g)
	g.daynight.paused = true
	g.daynight.time = 0.5
func _process(delta: float) -> bool:
	t += delta
	if pending >= 0 and t > 1.5 + pending * 2.0 + 1.0:
		print("%-11s draw calls %4d  objects drawn %5d  nodes %5d  video mem %4.0f MB  texture mem %4.0f MB  cached sheets %d" % [spots[pending][0],
			Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME),
			Performance.get_monitor(Performance.RENDER_TOTAL_OBJECTS_IN_FRAME),
			Performance.get_monitor(Performance.OBJECT_NODE_COUNT),
			Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED) / 1048576.0,
			Performance.get_monitor(Performance.RENDER_TEXTURE_MEM_USED) / 1048576.0, g.tex_cache.size()])
		worst_calls = maxi(worst_calls, int(Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME)))
		worst_tex = maxf(worst_tex, Performance.get_monitor(Performance.RENDER_TEXTURE_MEM_USED) / 1048576.0)
		pending = -1
		step += 1
	if step >= spots.size():
		var ok := worst_calls <= MAX_DRAW_CALLS and worst_tex <= MAX_TEXTURE_MB
		print("%s render budget: worst draw calls %d (limit %d), worst texture memory %.0f MB (limit %.0f)" % [
			"PASS" if ok else "FAIL", worst_calls, MAX_DRAW_CALLS, worst_tex, MAX_TEXTURE_MB])
		quit(0 if ok else 1)
		return false
	if pending < 0 and t > 1.5 + step * 2.0:
		if spots[step][0] == "warrens":
			g.load_map("warrens", "S")
		elif spots[step][0] == "deep runs":    # T72: floor 2's first room, from its start
			g.load_map("warrens_2", "S")
			spots[step][1] = g.player
		elif spots[step][0] == "hollow":
			g.load_map("hollow", "S")
		elif spots[step][0] == "drowned crypts":    # T73: floor 3 among its pools
			g.load_map("hollow_3", "S")
		elif spots[step][0] == "vael chamber":    # T73: the Hollow Deep's base (the old "hollow" spot's room)
			g.load_map("hollow_chamber", "S")
		elif spots[step][0] == "inn":
			g.load_map("inn", "S")
		elif spots[step][0] == "night plaza":
			g.load_map("saltmere", "S")
			g.daynight.time = 0.0   # midnight: lamps lit, shadows off
		g.player = spots[step][1]; g.draw_grid = Vector2(g.player); g.target = g.player
		pending = step
	return false
