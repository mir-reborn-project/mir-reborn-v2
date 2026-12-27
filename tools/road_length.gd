# How long a run is in Saltmere: tiles and seconds by the way the hero can really go, from one tile to the dungeons' mouths, the plaza and any other.
# `godot --headless --path . --fixed-fps 60 -s tools/road_length.gd -- 88,242 [x,y ...]` (T204, T205). Also prints the ground round the first tile and the nearest monster.
extends SceneTree
const DIAG := 1.41
var g
var t := 0.0


func _initialize() -> void:
	g = load("res://main.tscn").instantiate()
	root.add_child(g)


func tile_of(s: String) -> Vector2i:
	return Vector2i(int(s.get_slice(",", 0)), int(s.get_slice(",", 1)))


# Shortest way over the open tiles from `a` to every tile, steps on the slant at DIAG and never past a corner (the pathfinder's rule).
func ways(a: Vector2i) -> Dictionary:
	var dist := {a: 0.0}
	var buckets := {0: [a]}
	var top := 0
	var b := 0
	while b <= top:
		for q: Vector2i in buckets.get(b, []):
			if float(dist[q]) * 2.0 < float(b) - 1.01:
				continue
			for d: Vector2i in [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1), Vector2i(1, 1), Vector2i(1, -1), Vector2i(-1, 1), Vector2i(-1, -1)]:
				var r := q + d
				if g.is_solid(r):
					continue
				var slant: bool = d.x != 0 and d.y != 0
				if slant and (g.is_solid(q + Vector2i(d.x, 0)) or g.is_solid(q + Vector2i(0, d.y))):
					continue
				var nd: float = float(dist[q]) + (DIAG if slant else 1.0)
				if nd < float(dist.get(r, 1e9)) - 0.001:
					dist[r] = nd
					var nb := int(ceil(nd * 2.0))
					if not buckets.has(nb):
						buckets[nb] = []
					buckets[nb].append(r)
					top = maxi(top, nb)
		b += 1
	return dist


func _process(d: float) -> bool:
	t += d
	if t < 0.5:
		return false
	g.load_map("saltmere", "S")
	var args := OS.get_cmdline_user_args()
	var from := tile_of(args[0]) if args.size() > 0 else g.markers["S"] as Vector2i
	var to := {"plaza": g.markers["S"], "the Warrens": g.markers["D"], "the Hollow Deep": g.markers["F"]}
	for i in range(1, args.size()):
		to[args[i]] = tile_of(args[i])
	var dist := ways(from)
	for k: String in to:
		var n: float = float(dist.get(to[k], -1.0))
		print("ROAD %s -> %s: %s" % [from, k, "no way" if n < 0.0 else "%.0f tiles, %.0f s" % [n, n * g.STEP_TIME]])
	var near := 1e9
	var who := {}
	for m: Dictionary in g.monsters:
		var far: float = Vector2(m["pos"] - from).length()
		if far < near:
			near = far
			who = m
	if not who.is_empty():
		print("ROAD nearest monster: %s at %s, %.0f tiles" % [who.get("kind", who.get("type", "?")), who["pos"], near])
	print("ROAD ground round it (# solid, . open, @ the tile), x %d-%d" % [from.x - 14, from.x + 14])
	for y in range(from.y - 12, from.y + 9):
		var row := ""
		for x in range(from.x - 14, from.x + 15):
			row += "@" if Vector2i(x, y) == from else ("#" if g.is_solid(Vector2i(x, y)) else ".")
		print("ROAD %d %s" % [y, row])
	quit()
	return true
