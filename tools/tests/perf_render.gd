# Rendered-frame cost per area: draw calls, objects, video/texture memory.
# Needs a display (e.g. xvfb-run) and a real renderer:
#   xvfb-run -s "-screen 0 1280x720x24" godot --path . --rendering-driver opengl3 --resolution 1280x720 -s tools/tests/perf_render.gd
extends SceneTree
var g
var t := 0.0
var step := 0
var pending := -1
var spots := [["town plaza", Vector2i(19, 57)], ["forest", Vector2i(52, 34)], ["shore", Vector2i(58, 62)], ["warrens", Vector2i(20, 25)]]
func _initialize() -> void:
	g = load("res://main.tscn").instantiate()
	root.add_child(g)
func _process(delta: float) -> bool:
	t += delta
	if pending >= 0 and t > 1.5 + pending * 2.0 + 1.0:
		print("%-11s draw calls %4d  objects drawn %5d  nodes %5d  video mem %4.0f MB  texture mem %4.0f MB  cached sheets %d" % [spots[pending][0],
			Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME),
			Performance.get_monitor(Performance.RENDER_TOTAL_OBJECTS_IN_FRAME),
			Performance.get_monitor(Performance.OBJECT_NODE_COUNT),
			Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED) / 1048576.0,
			Performance.get_monitor(Performance.RENDER_TEXTURE_MEM_USED) / 1048576.0, g.tex_cache.size()])
		pending = -1
		step += 1
	if step >= spots.size():
		quit()
		return false
	if pending < 0 and t > 1.5 + step * 2.0:
		if spots[step][0] == "warrens":
			g.load_map("warrens", "S")
		g.player = spots[step][1]; g.draw_grid = Vector2(g.player); g.target = g.player
		pending = step
	return false
