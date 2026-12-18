# T156: a sailor at the top of a leap beside its target, his shadow on the floor (not in run_all.sh; xvfb-run):
#   SHOT_DIR=<dir> xvfb-run -a -s "-screen 0 1920x1080x24" godot --rendering-driver opengl3 --resolution 1920x1080 --path . -s tools/tests/t156_shots.gd
# The Captain and a sailor 5 tiles from a fox; the hero strikes; saves t156_leap.png at the top of the first leap.
extends SceneTree
var g
var t := 0.0
var phase := 0
var sail: Dictionary


func _initialize() -> void:
	g = load("res://main.tscn").instantiate()
	root.add_child(g)


func _process(delta: float) -> bool:
	t += delta
	if t < 2.0:
		return false
	if phase == 0:
		g.load_map("hollow", "S")
		var spot := Vector2i(g.map_w / 2, g.map_h / 2)
		for r in range(8, g.map_h - 8, 2):
			var ok := true
			for y in range(-6, 7):
				for x in range(-6, 7):
					ok = ok and g.tile_free(Vector2i(g.map_w / 2 + x, r + y))
			if ok:
				spot = Vector2i(g.map_w / 2, r)
				break
		g.god_mode = true
		g.hero_mp = 100
		g.player = spot
		g.draw_grid = Vector2(spot)
		g.world.update_sectors(true)
		g.skills.teach(["bind_drowned"])
		g.hud.visible = false
		g.crew.call_captain(false)
		g.crew.raise_sailor(false)
		sail = g.crew.sailors()[0]
		var foe: Dictionary = g.spawn_monster("fox", spot + Vector2i(2, 0))
		foe["hp"] = 100000
		foe["engaged"] = false
		sail["pos"] = spot + Vector2i(-3, 0)
		sail["draw"] = Vector2(sail["pos"])
		g.crew.leap_cd = 0.0
		g.attack_target = foe
		g.hero_hit_monster()
		phase = 1
		t = 2.0
		return false
	if phase == 1 and float(sail.get("lift", 0.0)) > 84.0:
		var dir := OS.get_environment("SHOT_DIR")
		root.get_texture().get_image().save_png((dir if dir != "" else "/tmp").path_join("t156_leap.png"))
		print("PASS t156_shots")
		return true
	return t > 12.0
