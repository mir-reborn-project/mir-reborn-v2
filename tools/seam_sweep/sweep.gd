# The whole of a map from the game camera, at noon, no HUD: overlapping shots on a grid laid over the lifted ground.
extends SceneTree
const VIEW := Vector2(1280, 720)   # the project's base size; the window scales it 1.5x
var g
var shots: Array = []   # [name, tile, zoom]
var step := -1
var wait := 0
var out := ""
func env(k: String, d: String) -> String:
	var v := OS.get_environment(k)
	return v if v != "" else d
func _initialize() -> void:
	out = env("SHOT_DIR", "/tmp")
	g = load("res://main.tscn").instantiate()
	root.add_child(g)
func plan() -> void:
	var map := env("MAP", "saltmere")
	g.load_map(map, "S")
	g.god_mode = true
	g.daynight.paused = true
	g.daynight.time = float(env("TIME", "0.5"))
	var rows: Array = g.map_def["rows"]
	var f := FileAccess.open(out.path_join("lift_%s.json" % map), FileAccess.WRITE)
	var lift: Array = []
	var lo := Vector2(1e9, 1e9)
	var hi := -lo
	var pos: Array = []
	for y in g.map_h:
		var l: Array = []
		for x in g.map_w:
			var p: Vector2 = g.grid_to_screen(Vector2(x, y))
			l.append(snappedf((x + y) * 32.0 - p.y, 0.1))
			if (rows[y] as String)[x] != "~":
				lo = lo.min(p); hi = hi.max(p); pos.append(p)
		lift.append(l)
	f.store_string(JSON.stringify({"w": g.map_w, "h": g.map_h, "lift": lift, "rows": rows}))
	f.close()
	if env("LIST", "") != "":     # name:x,y@zoom;...
		for s: String in env("LIST", "").split(";", false):
			var z := float(s.get_slice("@", 1)) if "@" in s else 1.0
			var a := s.get_slice("@", 0)
			var xy := a.get_slice(":", 1).split(",")
			shots.append([a.get_slice(":", 0), Vector2i(int(xy[0]), int(xy[1])), z])
		return
	var zoom := float(env("ZOOM", "0.6667"))
	var st := Vector2(float(env("STEPX", "1160")), float(env("STEPY", "627"))) / zoom
	var half := VIEW / zoom * 0.5
	var ny := ceili((hi.y - lo.y) / st.y)
	var nx := ceili((hi.x - lo.x) / st.x)
	var n := 0
	for j in ny:
		for i in nx + 1:
			var c := lo + Vector2((i + (0.5 if j % 2 == 0 else 0.0)) * st.x, (j + 0.5) * st.y)
			var land := 0
			var mean := Vector2.ZERO
			for p: Vector2 in pos:
				if absf(p.x - c.x) < half.x and absf(p.y - c.y) < half.y:
					land += 1
			if land < 12:
				continue
			var tile: Vector2i = g.screen_to_grid(c)
			tile = tile.clamp(Vector2i.ZERO, Vector2i(g.map_w - 1, g.map_h - 1))
			shots.append(["s%03d_r%02d" % [n, j], tile, zoom])
			n += 1
	print("planned ", shots.size(), " shots; screen ", lo, " to ", hi)
func _process(_d: float) -> bool:
	if step == -1:
		wait += 1
		if wait < 5:
			return false
		plan()
		if env("PLAN_ONLY", "") != "":
			for s in shots: print(s)
			return true
		var sh := int(env("SHARD", "0")); var of := int(env("OF", "1"))
		var keep: Array = []
		for i in shots.size():
			if i * of / shots.size() == sh: keep.append(shots[i])     # contiguous: sectors are reused
		shots = keep
		step = 0
		go()
		return false
	g.camera.zoom = Vector2.ONE * shots[step][2]
	g.daynight.time = float(env("TIME", "0.5"))
	for c in g.get_children():
		if c is CanvasLayer and c.layer > 1:
			c.visible = false
	if env("ALONE", "") != "":      # tools/blind.py: the piece alone, no hero, no window cut round him
		alone()
	wait -= 1
	if wait > 0:
		return false
	if g.map_id != env("MAP", "saltmere"):   # he stood on a door
		print("DOOR ", shots[step])
		shots[step][1] += Vector2i(2, 2)
		g.load_map(env("MAP", "saltmere"), "S")
		go()
		return false
	var p: Vector2 = g.camera.position
	root.get_texture().get_image().save_png(out.path_join(shots[step][0] + ".png"))
	print("SHOT %s %d %d %.1f %.1f %s" % [shots[step][0], g.player.x, g.player.y, p.x, p.y, shots[step][2]])
	step += 1
	if step >= shots.size():
		return true
	go()
	return false
func alone() -> void:
	var off: Array = [g.hero, g.painter.hero_rim, g.fx_layer]      # him, the rim round him, the tapped tile's yellow diamond
	for a: Array in g.actor_shadows:
		if a[0] == g.hero:
			off.append(a[1])
	for c in off:
		if c != null:
			c.visibility_layer = 0      # not `visible`: the game sets that every frame
	if g.painter.see_through_mat != null:
		g.painter.see_through_mat.set_shader_parameter("min_alpha", 1.0)
func go() -> void:
	var p: Vector2i = shots[step][1]
	g.player = p; g.draw_grid = Vector2(p); g.target = p; g.moving = false; g.attack_target = null
	g.world.update_sectors(true)
	wait = int(env("FRAMES", "12"))
