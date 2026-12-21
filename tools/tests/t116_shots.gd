# T116: the mill at T115's site from the game camera (not in run_all.sh; xvfb-run):
#   SHOT_DIR=<dir> xvfb-run -a -s "-screen 0 1920x1080x24" godot --rendering-driver opengl3 --resolution 1920x1080 --path . -s tools/tests/t116_shots.gd
# The hero in the mill's yard, the camera offset up to frame the mill whole. Saves t116_day.png (noon), t116_night.png (midnight: the door's lantern lit) and
# t116_wide.png (noon, zoomed out to 0.5: the mill, its wheel over the race, the weir, the yard and the river path).
extends SceneTree
const SHOTS := [["t116_day", 0.5, 1.0], ["t116_night", 0.0, 1.0], ["t116_wide", 0.5, 0.5]]
const AT := Vector2i(224, 57)     # T166: the yard on the base (gen_world.py MILLC + (1, 0))
var g
var t := 0.0
var step := -1


func _initialize() -> void:
	g = load("res://main.tscn").instantiate()
	root.add_child(g)


func _process(delta: float) -> bool:
	t += delta
	if step == -1 and t > 1.0:
		g.player = AT
		g.draw_grid = Vector2(AT)
		g.target = AT
		g.world.update_sectors(true)
		step = 0
		t = 0.0
	if step >= 0 and step < SHOTS.size():
		g.daynight.paused = true
		g.daynight.time = SHOTS[step][1]
		g.camera.zoom = Vector2.ONE * SHOTS[step][2]
		g.camera.offset = Vector2(300, -380)      # the mill framed whole, the hero in the yard below it
		g.hud.visible = false
		if t > 2.5:
			var dir := OS.get_environment("SHOT_DIR")
			root.get_texture().get_image().save_png((dir if dir != "" else "/tmp").path_join(SHOTS[step][0] + ".png"))
			step += 1
			t = 0.0
	if step >= SHOTS.size():
		print("t116_shots done")
		quit(0)
		return true
	return false
