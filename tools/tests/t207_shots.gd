# T207's shots (not in run_all.sh; xvfb-run): the salt chapel from the game camera by day, at dusk and by night, the HUD hidden, and the
# draw calls of each (T207: the drowned in the pews may cost 15 more by night, none by day).
#   SHOT_DIR=<dir> SHOT_TAG=<name> xvfb-run -a -s "-screen 0 1920x1080x24" godot --rendering-driver opengl3 --resolution 1920x1080 --fixed-fps 10 --path . -s tools/tests/t207_shots.gd
# SHOT_ONLY=night,dusk takes those; SHOT_HUD=1 leaves the buttons and the writing on; SHOT_FILM=<n> saves n frames of "night", one after another (the sway is judged moving);
# SHOT_LIGHT=1 lays draft B's cold light over the pews.
extends SceneTree
# name, the time of day, the hero's tile
const SHOTS := [["noon", 0.5, Vector2i(88, 248)], ["dusk", 0.795, Vector2i(88, 248)], ["night", 0.0, Vector2i(88, 248)],
	["aisle", 0.0, Vector2i(88, 251)], ["dawn", 0.205, Vector2i(88, 248)]]
const WAIT := 0.5
var g
var t := 0.0
var step := 0
var film := 0
var only: PackedStringArray = OS.get_environment("SHOT_ONLY").split(",", false)


func _initialize() -> void:
	g = load("res://main.tscn").instantiate()
	root.add_child(g)
	g.daynight.paused = true


func _process(delta: float) -> bool:
	t += delta
	g.hero_hp = g.max_hp()
	while step < SHOTS.size() and not only.is_empty() and not only.has(SHOTS[step][0]):
		step += 1
	if step >= SHOTS.size():
		quit()
		return true
	var s: Array = SHOTS[step]
	g.daynight.time = s[1]
	if g.player != s[2]:
		g.player = s[2]
		g.draw_grid = Vector2(s[2])
		g.target = s[2]
		g.facing = "180"
		if OS.get_environment("SHOT_LIGHT") == "1" and g.map_lights.size() < 3:
			g.map_lights.append(LIGHT(g))
		t = minf(t, 0.0)
	if OS.get_environment("SHOT_HUD") == "":
		for c in g.get_children():      # the whole screen's writing and buttons
			if c is CanvasLayer and c != g.hud and c.layer > 1:
				c.visible = false
		g.hud.visible = false
	if t < (WAIT if step > 0 else 1.2):
		return false
	var dir := OS.get_environment("SHOT_DIR")
	var tag := OS.get_environment("SHOT_TAG")
	if s[0] == "night" and film < int(OS.get_environment("SHOT_FILM")):
		root.get_texture().get_image().get_region(Rect2i(480, 340, 900, 740)).save_png(dir.path_join("%s_film_%03d.png" % [tag, film]))
		film += 1
		return false
	root.get_texture().get_image().save_png(dir.path_join("%s_%s.png" % [tag, s[0]]))
	print("%s %s: %d draw calls" % [tag, s[0], int(Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME))])
	step += 1
	t = 0.0
	return false


func LIGHT(game) -> Dictionary:
	return {"pos": game.grid_to_screen(Vector2(88.0, 252.0)) + Vector2(0, -30), "radius": 420.0, "strength": 0.62, "phase": 1.0, "colour": Color(0.5, 0.8, 0.78)}
