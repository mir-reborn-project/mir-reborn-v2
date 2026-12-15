# T138: the dungeons' own monsters at 1:1 in the game beside the hero, on their floors (not in run_all.sh; xvfb-run):
#   SHOT_DIR=<dir> xvfb-run -a -s "-screen 0 1920x1080x24" godot --rendering-driver opengl3 --resolution 1920x1080 --path . -s tools/tests/t138_shots.gd
# Each floor's new kinds stand round the hero, held still (stunned) and facing four ways, a rare one (an elite: its own
# render, `elite_set`) beside the normal; the floor's own monsters are cleared. Saves t138_<floor>.png.
extends SceneTree
const SHOTS := [
	["warrens_2", ["gnawer", "gnawer!", "ashen", "gnawer"]],     # "!" an elite
	["warrens_3", ["cinder_gnawer", "cinder_gnawer!", "gnawer", "gnawer!"]],
	["hollow_2", ["chitter", "chitter!", "barrow", "chitter"]],
	["hollow_4", ["grubber", "grubber!", "crawler", "crawler!"]],
]
const AROUND := [Vector2i(2, -1), Vector2i(-1, 2), Vector2i(-2, 1), Vector2i(1, -2)]   # in the hero's light
const FACES := ["135", "045", "315", "225"]
var g
var t := 0.0
var step := -1
var next_at := 2.0


func _initialize() -> void:
	g = load("res://main.tscn").instantiate()
	root.add_child(g)


# A floor tile with 4 tiles of open floor all round, at least 14 from `<`.
func open_spot() -> Vector2i:
	var up: Vector2i = g.markers.get("<", Vector2i(-99, -99))
	for y in range(10, g.map_h - 10, 2):
		for x in range(10, g.map_w - 10, 2):
			var p := Vector2i(x, y)
			if g.cheb(p - up) < 14:
				continue
			var ok := true
			for j in range(-4, 5):
				for i in range(-4, 5):
					ok = ok and not g.is_solid(p + Vector2i(i, j))
			if ok:
				return p
	return Vector2i(g.map_w / 2, g.map_h / 2)


func _process(delta: float) -> bool:
	t += delta
	if step >= 0 and step < SHOTS.size():
		g.camera.zoom = Vector2.ONE
		g.hud.visible = false
	if t < next_at:
		return false
	if step >= 0:
		var dir := OS.get_environment("SHOT_DIR")
		root.get_texture().get_image().save_png((dir if dir != "" else "/tmp").path_join("t138_" + SHOTS[step][0] + ".png"))
		print("saved ", SHOTS[step][0])
	step += 1
	if step == SHOTS.size():
		print("PASS t138_shots")
		return true
	g.god_mode = true
	g.load_map(SHOTS[step][0], "S")
	var spot := open_spot()
	g.player = spot; g.draw_grid = Vector2(spot); g.target = spot
	g.world.update_sectors(true)
	for m: Dictionary in g.monsters:
		(m["spr"] as Node).queue_free()
	g.monsters.clear()
	for i in 4:
		var kind: String = SHOTS[step][1][i]
		var m: Dictionary = g.spawn_monster(kind.trim_suffix("!"), spot + AROUND[i], false, false, kind.ends_with("!"), 0.0)
		m["stun_t"] = 99.0
		m["face"] = FACES[i]
	next_at = t + 3.0
	return false
