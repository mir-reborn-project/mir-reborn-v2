# The Joiner's shots (owner request, 2026-12-21; not in run_all.sh): places from the game camera at noon, no HUD, for
# tools/tile_check.py's agent (.claude/agents/joiner.md). Saves <map>_<n>.png to $SHOT_DIR (default /tmp).
#   SHOTS="inn;saltmere:30,57;hollow_2" xvfb-run -a -s "-screen 0 1920x1080x24" <godot> --resolution 1920x1080 \
#     --rendering-driver opengl3 --path . -s tools/tests/tile_shots.gd
# A shot is a map id (the hero at its start S) or map:x,y (a tile), and @zoom after either (cottage_west@0.8).
# Each run is one process: several maps go faster as several runs side by side.
extends SceneTree
const DEFAULT := "cottage_west;townhouse_north;inn"
var g
var shots: Array = []
var step := -1
var next_at := 1.0
var t := 0.0
func _initialize() -> void:
	var s := OS.get_environment("SHOTS")
	shots = Array((s if s != "" else DEFAULT).split(";", false))
	g = load("res://main.tscn").instantiate()
	root.add_child(g)
	g.daynight.paused = true
	g.daynight.time = 0.5
func zoom_of(shot: String) -> float:
	return float(shot.get_slice("@", 1)) if "@" in shot else 1.0
func _process(delta: float) -> bool:
	t += delta
	if step >= 0 and step < shots.size():   # held every frame: the game sets the camera and the HUD too
		g.camera.zoom = Vector2.ONE * zoom_of(shots[step])
		for c in g.get_children():            # layer 1 is the light; names, bars and the HUD are above it
			if c is CanvasLayer and c.layer > 1:
				c.visible = false
	if t < next_at:
		return false
	if step >= 0:
		var id: String = shots[step].get_slice("@", 0).get_slice(":", 0)
		var dir := OS.get_environment("SHOT_DIR")
		var path := (dir if dir != "" else "/tmp").path_join("%s_%d.png" % [id, step])
		root.get_texture().get_image().save_png(path)
		print("saved ", path, " map=", g.map_id, " hero=", g.player)
	step += 1
	if step >= shots.size():
		return true
	var place: String = shots[step].get_slice("@", 0)
	var map := place.get_slice(":", 0)
	if g.map_id != map or not ":" in place:
		g.load_map(map, "S")
	if ":" in place:
		var xy := place.get_slice(":", 1).split(",")
		var p := Vector2i(int(xy[0]), int(xy[1]))
		g.player = p; g.draw_grid = Vector2(p); g.target = p
		g.world.update_sectors(true)
	next_at = t + 1.5
	return false
