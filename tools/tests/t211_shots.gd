# T211's sheet (not in run_all.sh; xvfb-run, 1920x1080): the Drowned Crypts and the heath road by night with no light, a candle
# and a Salt Glim. SHOT_DIR=<dir>
extends SceneTree

const SPOTS := [["hollow_3", "<", "crypts"], ["saltmere", Vector2i(170, 100), "heath"]]
const ONLY := "ONLY"      # ONLY=crypts shoots one spot
const MODES := ["none", "candle", "glim"]
var g
var frames := 0
var spot := 0
var mode := 0


func _initialize() -> void:
	g = load("res://main.tscn").instantiate()
	root.add_child(g)


func _process(_delta: float) -> bool:
	frames += 1
	RenderingServer.render_loop_enabled = frames < 5 or (frames - 5) % 90 >= 72      # (needs --fixed-fps)
	g.banner_t = 0.0
	g.banner_queue.clear()
	for m: Dictionary in g.monsters:      # the light alone: no crowd round him
		m["pos"] = m["pos"] if g.cheb(m["pos"] - g.player) > 6 else m["pos"] + Vector2i(40, 40)
	if frames == 5:
		g.inv.hero_class = "sellsword"
		g.daynight.paused = true
		g.daynight.time = 0.0
		go()
	if frames < 5 or (frames - 5) % 90 != 80:
		return false
	root.get_texture().get_image().save_png("%s/%s_%s.png" % [OS.get_environment("SHOT_DIR"), SPOTS[spot][2], MODES[mode]])
	mode += 1
	if mode >= MODES.size():
		mode = 0
		spot += 1
		if spot >= SPOTS.size() or OS.get_environment(ONLY) != "":
			quit(0)
			return true
	go()
	return false


func go() -> void:
	var s: Array = SPOTS[spot]
	g.inv.lights = {"candle": 5, "glim": 2, "deep": 0}
	g.inv.light_kind = "glim" if MODES[mode] == "glim" else "candle"
	g.inv.light_out = MODES[mode] == "none"
	if mode == 0:
		g.load_map(s[0], s[1])
		if s[2] == "crypts":
			g.load_map(s[0], darkest())
	g.god_mode = true
	g.light.snap()
	g.banner.modulate.a = 0.0


# A floor tile in the crypts with no light of the floor's near it: what his own light does is all that is seen.
func darkest() -> Vector2i:
	var best: Vector2i = g.player
	var far := 0.0
	var lit: Array = g.torches.map(func(t: Dictionary) -> Vector2: return t["pos"])
	for p: Dictionary in g.portals:
		lit.append(g.grid_to_screen(Vector2(p["tile"])))
	for y in range(8, g.map_h - 8):
		for x in range(8, g.map_w - 8):
			var c := Vector2i(x, y)
			if not g.tile_free(c) or not g.tile_free(c + Vector2i(1, 1)) or not g.tile_free(c - Vector2i(1, 1)) or not g.tile_free(c + Vector2i(2, -2)) or not g.tile_free(c + Vector2i(-2, 2)):
				continue
			var near := 1e9
			for l: Vector2 in lit:
				near = minf(near, l.distance_to(g.grid_to_screen(Vector2(c))))
			if near > far and near < 900.0:
				far = near
				best = c
	return best
