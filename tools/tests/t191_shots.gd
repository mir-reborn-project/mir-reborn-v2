# T191: the dungeons' seams, before and after from the same places (not in run_all.sh; xvfb-run, 1920x1080):
#   SHOT_DIR=<dir> SPOTS="<name>:<map>:<x>,<y>;..." xvfb-run -a -s "-screen 0 1920x1080x24" \
#     godot --rendering-driver opengl3 --resolution 1920x1080 --path . --fixed-fps 10 -s tools/tests/t191_shots.gd
# The hero on each tile (the nearest he can stand on), 1:1 from the game camera, no HUD, no monsters, the floor's own light.
# List a map's spots together: a map is loaded once. HUD=1 keeps the HUD (the Lookout's whole screens).
extends SceneTree
const FRAMES := 14      # at 10 fps: the flames, motes and the see-through window settled
var g
var shots: Array = []   # [name, map, tile]
var step := -1
var wait := 3
var map := ""


func _initialize() -> void:
	g = load("res://main.tscn").instantiate()
	root.add_child(g)
	for s: String in OS.get_environment("SPOTS").split(";", false):
		var p := s.split(":")
		var xy := p[2].split(",")
		shots.append([p[0], p[1], Vector2i(int(xy[0]), int(xy[1]))])


func stand(at: Vector2i) -> Vector2i:
	for r in 8:
		for j in range(-r, r + 1):
			for i in range(-r, r + 1):
				var c := at + Vector2i(i, j)
				if maxi(absi(i), absi(j)) == r and c.x > 0 and c.y > 0 and c.x < g.map_w and c.y < g.map_h and not g.is_solid(c) \
						and not g.portals.any(func(p: Dictionary) -> bool: return p["tile"] == c):
					return c
	return at


func go() -> void:
	var s: Array = shots[step]
	if s[1] != map:
		map = s[1]
		g.load_map(map, "S" if g_has_start(map) else "u")
		g.god_mode = true
	var at := stand(s[2])
	g.player = at; g.draw_grid = Vector2(at); g.target = at; g.moving = false; g.attack_target = null
	g.world.update_sectors(true)
	for m: Dictionary in g.monsters:     # the walls and the light, not a fight
		(m["spr"] as Node).queue_free()
	g.monsters.clear()
	wait = FRAMES


func g_has_start(id: String) -> bool:
	return (load("res://data/maps.gd").MAPS.get(id, load("res://data/dungeons.gd").FLOORS.get(id, {})).get("rows", []) as Array).any(func(r: String) -> bool: return r.contains("S"))


func _process(_d: float) -> bool:
	wait -= 1
	# Only the last frames before a picture are drawn (no GPU: the rest is wasted). Needs --fixed-fps; take it out if the game gets GPU particles.
	RenderingServer.render_loop_enabled = wait <= 5
	if step >= 0:
		g.camera.zoom = Vector2.ONE
		if OS.get_environment("HUD") == "":
			for c in g.get_children():       # as tools/seam_sweep/sweep.gd: the HUD, the notes button, the place's name
				if c is CanvasLayer and c.layer > 1:
					c.visible = false
			g.fx_layer.visibility_layer = 0  # the tapped tile's yellow diamond
	if wait > 0:
		return false
	if step >= 0:
		root.get_texture().get_image().save_png(OS.get_environment("SHOT_DIR").path_join(shots[step][0] + ".png"))
		print("SHOT %s %s hero %s" % [shots[step][0], map, g.player])
	step += 1
	if step == shots.size():
		print("PASS t191_shots ", step)
		return true
	go()
	return false
