# T184's shots (not in run_all.sh; xvfb-run): the trade road's walkers from the game camera at noon, the HUD hidden.
#   SHOT_DIR=<dir> xvfb-run -a -s "-screen 0 1920x1080x24" godot --rendering-driver opengl3 --resolution 1920x1080 --fixed-fps 15 --path . -s tools/tests/t184_shots.gd
# SHOT_ONLY=<name> takes one. "row": a townsman and each look side by side on the road, standing still in mid stride, away
# from the camera, toward it and down to the right. The others are the timetable's own walkers; with SHOT_FILM=<n> each
# saves n frames, one after another, to be made into a film (a walk is judged moving).
extends SceneTree
const Road := preload("res://trade_road.gd")
# name, the clock (s) at the shot, the hero's tile
const SHOTS := [["row", 60.0, Vector2i(147, 183)],
	["patrol", Road.PATROL_FIRST + 12.5, Vector2i(147, 183)],
	["pair", 68.0, Vector2i(147, 183)],
	["lone", 0.0, Vector2i(147, 183)]]
const LEAD := 4.0      # s the world runs before each shot (sectors build, walkers walk)
const LOOKS := ["townsfolk", "pedlar", "carrier", "carrier_load", "sentry"]
const SIDES := ["000", "135", "180"]
var g
var t := 0.0
var step := -1
var moved := -1
var film := 0


func _initialize() -> void:
	g = load("res://main.tscn").instantiate()
	root.add_child(g)


# The clock at which the first carrier alone (run 2, going out) comes by the hero.
func lone_clock(at: Vector2i) -> float:
	var way: Array = Road.tiles(load("res://data/routes.gd").TRADE)
	for i in way.size():
		if g.cheb(way[i] - at) <= 3:
			return Road.TRADE_FIRST + 2 * Road.TRADE_EVERY + (i + 2) * Road.STEP
	return 0.0


func save(name: String) -> void:
	root.get_texture().get_image().save_png(OS.get_environment("SHOT_DIR").path_join("t184_%s.png" % name))


# Everyone of LOOKS in a row across the screen, once for each of SIDES, drawn in mid stride.
func row() -> void:
	g.set_process(false)
	g.hero.visible = false
	g.overlay.visible = false
	for n: Dictionary in g.npcs:
		n["spr"].visible = false
	for s: Array in g.actor_shadows:
		s[1].visible = false
	for r in SIDES.size():
		for k in LOOKS.size():
			var spr := Sprite2D.new()
			g.actors.add_child(spr)
			spr.scale = Vector2.ONE * (1.05 if LOOKS[k] == "sentry" else 0.97)     # as main.NPC_TYPES has them
			spr.position = g.grid_to_screen(Vector2(149.6, 181.8) + Vector2(1.1, -1.1) * (k - 1.8) + Vector2(1.7, 1.7) * (r - 1.0))
			g.add_actor_shadow(spr)
			g.show_frame(spr, LOOKS[k], "Run", SIDES[r], (0.0 if r != 1 else 4.0) / Road.WALK_FPS, Road.WALK_FPS, true)
	g.sync_actor_shadows()


func _process(delta: float) -> bool:
	t += delta
	g.daynight.paused = true
	g.daynight.time = 0.5
	g.hero_hp = g.max_hp()
	if step == -1 and t > 1.0:
		step = 0
	var only := OS.get_environment("SHOT_ONLY")
	while step >= 0 and step < SHOTS.size() and only != "" and SHOTS[step][0] != only:
		step += 1
	if step < 0:
		return false
	if step >= SHOTS.size():
		print("t184_shots done")
		quit(0)
		return true
	var s: Array = SHOTS[step]
	if moved != step:
		moved = step
		film = 0
		g.world.clock = (s[1] if s[0] != "lone" else lone_clock(s[2])) - LEAD
		g.load_map("saltmere", s[2])
		g.hud.visible = false
		t = 0.0
		return false
	for m: Dictionary in g.monsters:
		m["alive"] = false
		m["spr"].visible = false
	if t < LEAD:
		return false
	if s[0] == "row":
		if film == 0:
			row()
			film = 1
			t = LEAD
		elif t > LEAD + 0.2:
			save("row")
			g.set_process(true)
			step += 1
		return false
	save("%s_%03d" % [s[0], film])
	film += 1
	if film >= maxi(1, int(OS.get_environment("SHOT_FILM"))):
		step += 1
	return false
