# T209: Vael, the barrow queen, in her chamber, beside the hero (not in run_all.sh; xvfb-run):
#   SHOT_DIR=<dir> SHOTS=stand,rage xvfb-run -a -s "-screen 0 1920x1080x24" \
#     godot --fixed-fps 60 --rendering-driver opengl3 --resolution 1920x1080 --path . -s tools/tests/t209_shots.gd
# "stand": her four sides round the hero. "rage": enraged, her colours turned over, beside herself as she is. "cast": her arms raised, the marks on
# the floor. "calls": her dead climbing up round her. "heap": fallen, the empty gown and the crown. "over": she stands before the hero, enraged and not
# (the window). The target panel's own shots, from single pictures, are in this file's history.
extends SceneTree
const SIDES := {"135": Vector2i(-2, 2), "180": Vector2i(-1, 1), "090": Vector2i(1, -1), "000": Vector2i(2, -2)}
const WAIT := {"cast": 1.35, "calls": 0.75, "heap": 2.5}      # s from the shot's act to its picture
var g
var t := 0.0
var step := -1
var next_at := 2.0
var acted := true
var shots: PackedStringArray


func _initialize() -> void:
	shots = (OS.get_environment("SHOTS") if OS.get_environment("SHOTS") != "" else "stand,rage,cast,calls,heap,over").split(",")
	g = load("res://main.tscn").instantiate()
	root.add_child(g)


func put(at: Vector2i, face: String, enraged := false) -> Dictionary:
	var m: Dictionary = g.spawn_monster("hollow_mother", at, false, false, false, 0.0)
	m["stun_t"] = 999.0
	m["face"] = face
	m["enraged"] = enraged
	g.mobs.turn_over(m)
	return m


func act(what: String) -> void:
	var spot: Vector2i = g.player
	match what:
		"stand":
			for face: String in SIDES:
				put(spot + SIDES[face], face)
		"rage":
			put(spot + Vector2i(-2, 2), "135")
			put(spot + Vector2i(0, -1), "180", true)
			put(spot + Vector2i(3, -3), "000", true)
		"cast":
			var m := put(spot + Vector2i(1, -2), "180")
			m["engaged"] = true
			m["called_cubs"] = true
			m["stun_t"] = 0.0
			g.mobs.start_cast(m)
		"calls":
			var her := put(spot + Vector2i(1, -2), "180")
			her["engaged"] = true
			her["stun_t"] = 0.0
			her["cast_cd"] = 99.0
			her["hp"] = int(float(her["maxhp"]) * 0.8)
		"heap":
			g.mobs.kill_monster(put(spot + Vector2i(1, -2), "180"), false)
			g.mobs.kill_monster(put(spot + Vector2i(-2, 1), "090"), false)
		"over":
			put(spot + Vector2i(0, 1), "315", OS.get_environment("OVER") != "plain")


func _process(delta: float) -> bool:
	t += delta
	if step >= 0:
		g.camera.zoom = Vector2.ONE
		g.hud.visible = false
	if not acted and t >= next_at - float(WAIT.get(shots[step], 1.0)):
		acted = true
		act(shots[step])
	RenderingServer.render_loop_enabled = t > next_at - 0.2     # needs --fixed-fps; only the last frames before a shot are drawn
	if t < next_at:
		return false
	if step >= 0:
		root.get_texture().get_image().save_png(OS.get_environment("SHOT_DIR").path_join("t209_%s.png" % shots[step]))
		print("saved ", shots[step])
	step += 1
	if step == shots.size():
		print("PASS t209_shots")
		return true
	g.god_mode = true
	g.load_map("hollow_chamber", "S")
	for m: Dictionary in g.monsters:
		(m["spr"] as Node).queue_free()
	g.monsters.clear()
	g.player = Vector2i(9, 10); g.draw_grid = Vector2(g.player); g.target = g.player
	acted = false
	next_at = t + 6.0      # the map's name has faded
	return false
