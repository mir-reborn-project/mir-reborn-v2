extends SceneTree
# T92's editor loop (not in run_all.sh): Saltmere's town from the game camera, about a minute. Saves to $SHOT_DIR
# (default /tmp): town_all (zoomed out, every town sector built), town_market, town_quay and town_road at 1:1, town_point and town_point_night (T93c), town_head, town_boat (T100c: the island's boatman and his rowboat), town_jetty and town_jetty_night (T100),
# town_gate, town_west, town_east, town_farm, town_corner and town_gate_night (T98: the north gate from the road inland, the west gate from
# the lane, the east gate, the town and farm zoomed out, the north-east corner's platform), town_stall (T106: the
# market's stalls 1:1), town_roofs and town_light (T110: the board roofs, the lighthouse; zoom 0.6, 0.5); $SHOTS=a,b takes only those.
#   xvfb-run -a -s "-screen 0 1920x1080x24" <godot> --resolution 1920x1080 --rendering-driver opengl3 \
#     --path . -s tools/tests/town_preview.gd
# Place in tools/town.py, run tools/gen_world.py, run this, look, adjust.
const TOWN := preload("res://data/maps.gd").TOWN
var g
var t := 0.0
var step := -1
var next_at := 2.0
var shots := [["town_all", Vector2i(34, 54), 0.28], ["town_market", Vector2i(30, 57), 1.0],
	["town_quay", Vector2i(38, 59), 1.0], ["town_road", Vector2i(21, 50), 1.0],
	["town_point", Vector2i(62, 77), 0.48], ["town_point_night", Vector2i(62, 77), 0.48],   # T93c: the headland by day and at midnight (T100: the island from the quay's east end)
	["town_head", Vector2i(58, 72), 0.33],   # T100: the town's main view: the harbour, the island and its lighthouse
	["town_boat", Vector2i(79, 80), 1.0], ["town_jetty", Vector2i(76, 82), 1.0], ["town_jetty_night", Vector2i(76, 82), 1.0],   # T100: the stair and the jetty 1:1
	["town_gate", Vector2i(20, 28), 1.0], ["town_west", Vector2i(6, 53), 1.0], ["town_east", Vector2i(62, 52), 1.0],
	["town_farm", Vector2i(30, 38), 0.3], ["town_corner", Vector2i(62, 27), 1.0], ["town_gate_night", Vector2i(20, 28), 1.0],   # T98: the rampart round the farm
	["town_hedge", Vector2i(12, 28), 1.0], ["town_fields", Vector2i(23, 33), 0.55],   # T105: the west field's north side 1:1, the fields
	["town_stall", Vector2i(31, 55), 1.0],   # T106: the market's stalls 1:1
	["town_roofs", Vector2i(39, 48), 0.6], ["town_light", Vector2i(65, 73), 0.5]]   # T110: the board roofs (warehouse, smithy, loft) and the lighthouse
func _initialize() -> void:
	var only := OS.get_environment("SHOTS")      # T98: a comma list of names, to take only those
	if only != "":
		shots = shots.filter(func(s: Array) -> bool: return s[0] in only.split(","))
	g = load("res://main.tscn").instantiate()
	root.add_child(g)
	g.daynight.paused = true
	g.daynight.time = 0.5
func _process(delta: float) -> bool:
	t += delta
	if step >= 0 and step < shots.size():   # held every frame: the game's first frames set the camera and HUD up
		g.camera.zoom = Vector2.ONE * shots[step][2]
		g.hud.visible = shots[step][2] == 1.0
	if t < next_at:
		return false
	if step >= 0:
		var dir := OS.get_environment("SHOT_DIR")
		root.get_texture().get_image().save_png((dir if dir != "" else "/tmp").path_join(shots[step][0] + ".png"))
		print("saved ", shots[step][0], " zoom ", g.camera.zoom, " current ", g.camera.is_current(), " vpcam ", root.get_viewport().get_camera_2d(), " cam ", g.camera)
	step += 1
	if step == shots.size():
		return true
	var p: Vector2i = shots[step][1] + TOWN
	g.player = p; g.draw_grid = Vector2(p); g.target = p
	g.world.update_sectors(true)
	if shots[step][2] < 1.0:   # T96: zoomed out, every sector in view is built (the game builds those near the hero), so no black
		var hs: Vector2i = g.world.sector_of(p)
		for sy in range(hs.y - 5, hs.y + 3):
			for sx in range(hs.x - 5, hs.x + 6):
				if sx >= 0 and sy >= 0 and sx * 16 < g.map_w and sy * 16 < g.map_h and not g.world.built.has(Vector2i(sx, sy)):
					g.world.build_sector(Vector2i(sx, sy))
	g.camera.zoom = Vector2.ONE * shots[step][2]
	g.hud.visible = shots[step][2] == 1.0
	g.daynight.time = 0.0 if shots[step][0].ends_with("_night") else 0.5
	next_at = t + 1.5
	return false
