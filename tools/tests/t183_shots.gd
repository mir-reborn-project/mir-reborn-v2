# T183's shots (not in run_all.sh; xvfb-run): the trade road at noon with two pairs meeting on it, then the Tarred Gull
# and the Netmender's Cottage, walked in by the door, with the fainter, blurred town round them.
#   SHOT_DIR=<dir> xvfb-run -a -s "-screen 0 1920x1080x24" godot --rendering-driver opengl3 --resolution 1920x1080 --path . -s tools/tests/t183_shots.gd
extends SceneTree
const Road := preload("res://trade_road.gd")
const ROOMS := ["inn", "cottage_west"]
var g
var t := 0.0
var step := 0
var room := 0


func _initialize() -> void:
	g = load("res://main.tscn").instantiate()
	root.add_child(g)


func save(name: String) -> void:
	var dir := OS.get_environment("SHOT_DIR")
	root.get_texture().get_image().save_png((dir if dir != "" else "/tmp").path_join("t183_%s.png" % name))


func _process(delta: float) -> bool:
	t += delta
	g.daynight.paused = true
	g.daynight.time = 0.5
	g.hero_hp = g.max_hp()
	if step == 0 and t > 1.0:
		g.world.clock = 133.0      # run 0 going out and run 1 coming in, about to cross
		g.load_map("saltmere", Road.tiles(load("res://data/routes.gd").TRADE)[162] + Vector2i(-3, 0))
		g.hud.visible = false
		g.camera.offset = Vector2(120, 0)
		step = 1
	elif step == 1:
		for m: Dictionary in g.monsters:
			m["alive"] = false
			m["spr"].visible = false
		if g.world.clock >= 136.5:
			save("road")
			g.hud.visible = true
			g.camera.offset = Vector2.ZERO
			step = 2
			t = 0.0
	elif step == 2:
		g.load_map("saltmere", "S")
		for p: Dictionary in g.portals:
			if p["to"] == ROOMS[room]:
				g.player = p["tile"] + Vector2i(0, 1)
				g.draw_grid = Vector2(g.player)
				g.target = g.player
				g.camera.position = g.grid_to_screen(g.draw_grid)
				g.world.update_sectors(true)
		step = 3
		t = 0.0
	elif step == 3 and t > 2.0:
		for p: Dictionary in g.portals:
			if p["to"] == ROOMS[room]:
				g.target = p["tile"]     # the last step walked, so the door takes the still
		step = 4
		t = 0.0
	elif step == 4 and t > 3.0:
		save(ROOMS[room])
		room += 1
		step = 2
		if room >= ROOMS.size():
			print("t183_shots done")
			quit(0)
			return true
	return false
