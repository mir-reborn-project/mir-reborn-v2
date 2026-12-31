# The dungeons' crystals (crystals.gd): shots 1:1 from the game camera (not in run_all.sh; xvfb-run, 1920x1080):
#   SHOT_DIR=<dir> xvfb-run -a -s "-screen 0 1920x1080x24" godot --fixed-fps 60 --rendering-driver opengl3 --resolution 1920x1080 --path . -s tools/tests/crystal_shots.gd
# CRYSTAL_ONLY "<map>:<what>,...": `run` the most drop-offs in sight away from the gauntlet, `gauntlet` the most crystals inside it,
# `chasm` beside a chasm, `room` the middle of a boss chamber. CRYSTAL_OFF=1: the same places with the torches they had.
# CRYSTAL_AS=<map>: in that map's colours. CRYSTAL_HUD=1: the whole screen, with its bars and buttons.
extends SceneTree
const ALL := "warrens:run,warrens:gauntlet,warrens_3:chasm,warrens_den:room,hollow:run,hollow_3:gauntlet,hollow_4:run,hollow_chamber:room"
var g
var t := 0.0
var step := -1
var next_at := 2.0
var shots: Array = []


func _initialize() -> void:
	g = load("res://main.tscn").instantiate()
	root.add_child(g)
	var only := OS.get_environment("CRYSTAL_ONLY")
	for q: String in (ALL if only == "" else only).split(","):
		shots.append(Array(q.split(":")))


func open_near(at: Vector2i) -> Vector2i:
	for r in range(0, 8):
		for j in range(-r, r + 1):
			for i in range(-r, r + 1):
				var c := at + Vector2i(i, j)
				if not g.is_solid(c) and g.world.ground_at(c) >= 0:
					return c
	return at


func spot(what: String) -> Vector2i:
	if what == "room":
		return open_near(Vector2i(g.map_w / 2, g.map_h / 2))
	var best := Vector2i.ZERO
	var most := -1
	for y in range(8, g.map_h - 8, 3):
		for x in range(8, g.map_w - 8, 3):
			var c := Vector2i(x, y)
			if g.is_solid(c) or g.world.ground_at(c) < 0 or (what != "chasm" and g.crystals.rich.has(c) != (what == "gauntlet")):
				continue
			var n := 0
			if what == "gauntlet":
				for o: Vector2i in g.world.torch_at:
					n += 3 if g.cheb(o - c) <= 8 else 0
			for j in range(-7, 8):
				for i in range(-7, 8):
					var o := c + Vector2i(i, j)
					if o.x < 0 or o.y < 0 or o.x >= g.map_w - 1 or o.y >= g.map_h - 1 or g.world.ground_at(o) < 0:
						continue
					if what == "chasm":
						n += 9 if g.world.map_chars[o.y * g.map_w + o.x + 1] == " " else 0
					else:
						n += int(g.crystals.is_edge(o, "x")) + int(g.crystals.is_edge(o, "y"))
			if n > most:
				most = n
				best = c
	return best


func _process(delta: float) -> bool:
	t += delta
	if step >= 0 and step < shots.size():
		g.camera.zoom = Vector2.ONE
		for c in g.get_children():      # the picture alone: no bars, buttons or chat
			if c is CanvasLayer and c.layer >= 2 and OS.get_environment("CRYSTAL_HUD") == "":
				c.visible = false
	RenderingServer.render_loop_enabled = t > next_at - 0.2      # (--fixed-fps: only the frames before a shot are drawn)
	if t < next_at:
		return false
	if step >= 0:
		var file := "crystal%s_%s_%s.png" % ["_off" if OS.get_environment("CRYSTAL_OFF") != "" else "", shots[step][0], shots[step][1]]
		root.get_texture().get_image().save_png(OS.get_environment("SHOT_DIR").path_join(file))
		print("saved %s at %s: %d lights in the pass, %d draw calls" % [file, g.player, g.light_mat.get_shader_parameter("count"),
			RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME)])
	step += 1
	if step == shots.size():
		print("PASS crystal_shots")
		return true
	if step == 0 or shots[step][0] != shots[step - 1][0] or OS.get_environment("CRYSTAL_OFF") != "":
		g.load_map(shots[step][0], "S")
	if OS.get_environment("CRYSTAL_AS") != "":
		g.crystals.looks = {shots[step][0]: g.crystals.Data.LOOKS[OS.get_environment("CRYSTAL_AS")]}
		g.load_map(shots[step][0], "S")
	var at := spot(shots[step][1])      # (chosen with the crystals planned, so both looks stand in one place)
	if OS.get_environment("CRYSTAL_OFF") != "":
		g.crystals.looks = {}
		g.load_map(shots[step][0], "S")
		g.crystals.looks = g.crystals.Data.LOOKS
	g.player = at; g.draw_grid = Vector2(at); g.target = at
	g.world.update_sectors(true)
	for m: Dictionary in g.monsters:
		(m["spr"] as Node).queue_free()
	g.monsters.clear()
	next_at = t + 3.0
	return false
