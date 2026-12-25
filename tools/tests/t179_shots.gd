# T179's shots (not in run_all.sh; xvfb-run, --rendering-driver opengl3): the hero on every tile of the packhorse and the trestle,
# and one step off each end, cut out round him into one sheet a bridge ($SHOT_DIR/t179_<id>.png; a row of the deck a row, far rim
# to the left), to see at one look that no parapet or rail is ever drawn through him. TIME (0.5 is noon).
extends SceneTree
const BOX := Vector2i(200, 190)
var g
var at := -1
var wait := 8
var spots: Array = []      # [bridge, column, row, tile]
var sheets := {}


func _initialize() -> void:
	g = load("res://main.tscn").instantiate()
	root.add_child(g)


func go() -> void:
	var t: Vector2i = spots[at][3]
	g.player = t; g.draw_grid = Vector2(t); g.target = t
	g.world.update_sectors(true)
	wait = 3


func _process(_d: float) -> bool:
	wait -= 1
	if wait > 0:
		return false
	if at < 0:
		g.load_map("saltmere", "S")
		g.god_mode = true
		g.daynight.paused = true
		for d: Dictionary in g.elev.decks:
			if d["id"] in ["bridge_packhorse", "bridge_trestle"]:
				var r: Rect2i = d["rect"]
				sheets[d["id"]] = Image.create_empty(BOX.x * (r.size.x + 2), BOX.y * r.size.y, false, Image.FORMAT_RGB8)
				for x in range(-1, r.size.x + 1):
					for y in r.size.y:
						spots.append([d["id"], x + 1, y, r.position + Vector2i(x, y)])
	else:
		var im := root.get_texture().get_image()
		im.convert(Image.FORMAT_RGB8)
		var mid: Vector2 = g.get_viewport().get_canvas_transform() * g.grid_to_screen(Vector2(spots[at][3]))
		mid *= Vector2(im.get_size()) / g.get_viewport().get_visible_rect().size
		(sheets[spots[at][0]] as Image).blit_rect(im, Rect2i(Vector2i(mid) - Vector2i(BOX.x / 2, 125), BOX), Vector2i(spots[at][1], spots[at][2]) * BOX)
	at += 1
	if at >= spots.size():
		for id: String in sheets:
			(sheets[id] as Image).save_png(OS.get_environment("SHOT_DIR").path_join("t179_%s.png" % id))
		print("PASS t179_shots: %d tiles" % spots.size())
		return true
	for c in g.get_children():
		if c is CanvasLayer and c.layer > 1:
			c.visible = false
	var hour := OS.get_environment("TIME")
	g.daynight.time = float(hour) if hour != "" else 0.5
	go()
	return false
