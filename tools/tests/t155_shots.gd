# T155: the sailors' Leap at 1:1 in the game, in the Barrow Passage (not in run_all.sh; xvfb-run):
#   SHOT_DIR=<dir> xvfb-run -a -s "-screen 0 1920x1080x24" godot --rendering-driver opengl3 --resolution 1920x1080 --path . -s tools/tests/t155_shots.gd
# One shot a direction (045, 225): the hero in the middle; above him the clip frame by frame on the floor, today's
# sailor running first; below him the same frames over T148's lift (sin over the clip, LEAP_LIFT px), today's sailor
# standing first. Each a sailor as the game draws one (sea-green, 0.95, its shadow). Saves t155_<dir>.png.
extends SceneTree
const DIRS := ["045", "225"]
const STEP := 92.0         # px between frames (all in the hero's light)
var g
var t := 0.0
var step := -1
var next_at := 2.0
var sprites: Array = []


func _initialize() -> void:
	g = load("res://main.tscn").instantiate()
	root.add_child(g)


# A floor tile with 6 tiles of open floor all round (fewer if none has), at least 14 from `<`.
func open_spot() -> Vector2i:
	var up: Vector2i = g.markers.get("<", Vector2i(-99, -99))
	for r in [7, 6, 5, 4]:
		for y in range(10, g.map_h - 10):
			for x in range(10, g.map_w - 10):
				var p := Vector2i(x, y)
				if g.cheb(p - up) < 14:
					continue
				var ok := true
				for j in range(-r, r + 1):
					for i in range(-r, r + 1):
						ok = ok and not g.is_solid(p + Vector2i(i, j))
					if not ok:
						break
				if ok:
					return p
	return Vector2i(g.map_w / 2, g.map_h / 2)


func sailor(anim: String, dir: String, f: int, at: Vector2) -> void:
	var nt: Dictionary = g.NPC_TYPES["sailor"]
	var spr := Sprite2D.new()
	spr.scale = Vector2.ONE * float(nt["scale"])
	spr.modulate = nt["tint"]
	g.actors.add_child(spr)
	g.add_actor_shadow(spr)
	g.show_frame(spr, "skeleton", anim, dir, f + 0.5, 1.0, false)
	spr.position = at
	sprites.append(spr)


func _process(delta: float) -> bool:
	t += delta
	if step >= 0 and step < DIRS.size():
		g.camera.zoom = Vector2.ONE
		g.hud.visible = false
	if t < next_at:
		return false
	if step >= 0:
		var dir := OS.get_environment("SHOT_DIR")
		root.get_texture().get_image().save_png((dir if dir != "" else "/tmp").path_join("t155_" + DIRS[step] + ".png"))
		print("saved ", DIRS[step])
	step += 1
	if step == DIRS.size():
		print("PASS t155_shots")
		return true
	g.god_mode = true
	if step == 0:
		g.load_map("hollow", "S")
		var spot := open_spot()
		g.player = spot; g.draw_grid = Vector2(spot); g.target = spot
		g.world.update_sectors(true)
	for m: Dictionary in g.monsters:      # the floor's own, cleared again (one comes back)
		(m["spr"] as Node).queue_free()
	g.monsters.clear()
	for s in sprites:
		(s as Node).queue_free()
	sprites.clear()
	var d: String = DIRS[step]
	var h: Vector2 = g.grid_to_screen(g.draw_grid) + Vector2(0, g.GROUND_DROP)
	var n := 8
	var lift: float = g.crew.LEAP_LIFT
	sailor("Run", d, 3, h + Vector2(-4.6 * STEP, -125))
	sailor("Idle", d, 0, h + Vector2(-4.6 * STEP, 175))
	for k in n:
		var x := (k - 3.5) * STEP
		sailor("Leap", d, k, h + Vector2(x, -125))
		sailor("Leap", d, k, h + Vector2(x, 175 - sin(PI * (k + 0.5) / n) * lift))
	next_at = t + 3.0
	return false
