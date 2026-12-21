# T131: the Bones' and the sailors' arms at 1:1 in the game (not in run_all.sh; xvfb-run):
#   SHOT_DIR=<dir> xvfb-run -a -s "-screen 0 1920x1080x24" godot --rendering-driver opengl3 --resolution 1920x1080 --path . -s tools/tests/t131_shots.gd
# In the hero's light, held still: above him today's bare Bones and the three with arms standing, below him the three
# striking. Restless Bones, Barrow Bones, then the Captain's sailors (sea-green, 0.95). Saves t131_<kind>.png.
extends SceneTree
const SHOTS := [["saltmere", "skeleton"], ["hollow_2", "barrow"], ["hollow_2", "sailor"]]
const Types := preload("res://data/monster_types.gd")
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
				if g.cheb(p - up) < 14 or g.cheb(p - g.markers.get(">", Vector2i(-99, -99))) < 14:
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


func figure(look: Dictionary, arms: String, anim: String, dir: String, f: int, at: Vector2) -> void:
	var spr := Sprite2D.new()
	spr.scale = Vector2.ONE * float(look["scale"])
	spr.modulate = look["tint"]
	g.actors.add_child(spr)
	g.add_actor_shadow(spr)
	g.show_frame(spr, "skeleton", anim, dir, f + 0.5, 1.0, false)
	if arms != "":
		g.show_arms(spr, arms, look["tint"], anim, dir, f + 0.5, 1.0, false)
	spr.position = at
	sprites.append(spr)


func _process(delta: float) -> bool:
	t += delta
	if step >= 0 and step < SHOTS.size():
		g.camera.zoom = Vector2.ONE
		g.hud.visible = false
	if t < next_at:
		return false
	if step >= 0:
		var dir := OS.get_environment("SHOT_DIR")
		root.get_texture().get_image().save_png((dir if dir != "" else "/tmp").path_join("t131_" + SHOTS[step][1] + ".png"))
		print("saved ", SHOTS[step][0])
		for s in sprites:
			s.queue_free()
		sprites.clear()
	step += 1
	if step == SHOTS.size():
		print("PASS t131_shots")
		return true
	g.god_mode = true
	g.load_map(SHOTS[step][0], "S")
	var spot := Vector2i(110, 37) if SHOTS[step][0] == "saltmere" else open_spot()   # a spawn list of Restless Bones
	g.player = spot; g.draw_grid = Vector2(spot); g.target = spot
	g.world.update_sectors(true)
	for m: Dictionary in g.monsters:
		(m["spr"] as Node).queue_free()
	g.monsters.clear()
	var c: Vector2 = g.grid_to_screen(Vector2(spot)) + Vector2(0, 14)
	var kind: String = SHOTS[step][1]
	var sailor := kind == "sailor"
	var look: Dictionary = g.NPC_TYPES["sailor"] if sailor else Types.TYPES[kind]
	var arms: Array = [""] + (g.crew.SAILOR_ARMS if sailor else look["arms"])
	for i in 4:
		figure(look, arms[i], "Idle", "225" if i % 2 == 0 else "135", 0, c + Vector2([-265, -150, 105, 225][i], -35))
		if i > 0:
			figure(look, arms[i], Types.ARMS[arms[i]].get("clip", "Attack"), ("135" if i != 2 else "225") if sailor else "225", 5 if sailor else (8 if arms[i] == "great" else 12), c + Vector2(-340 + 180 * i, 95))
	next_at = t + 2.5
	return false
