# ground.gdshader has a short way for a spot with one ground about it (world.gd splat_codes) and the long one for where several meet.
# The same places are drawn both ways (codes_on 1 and 0) and must come out alike: a change to one way and not the other shows here.
#   xvfb-run -a -s "-screen 0 1280x720x24" godot --path . --rendering-driver opengl3 --resolution 1280x720 --fixed-fps 60 -s tools/tests/ground_same.gd
extends SceneTree
const TOWN := preload("res://data/maps.gd").TOWN
const OFF := 4            # of 255: as far as a pixel may be out (rounding), and
const STRAY := 20         # this many of the 2.8 million values may be further out (a photo's mip level chosen the other way on an edge)
const SPOTS := [["plaza", "saltmere", Vector2i(30, 57) + TOWN], ["forest", "saltmere", Vector2i(62, 34) + TOWN], ["shore", "saltmere", Vector2i(62, 67) + TOWN],
	["barrows", "saltmere", Vector2i(34, 24)], ["river", "saltmere", Vector2i(206, 99)], ["edge", "saltmere", Vector2i(6, 110)],
	["warrens_2", "warrens_2", null], ["hollow_2", "hollow_2", null], ["inn", "inn", null]]
var g
func _initialize() -> void:
	RenderingServer.render_loop_enabled = false      # (drawn only for the pictures; needs --fixed-fps)
	g = load("res://main.tscn").instantiate()
	root.add_child(g)
	go()
func picture(codes: float) -> PackedByteArray:
	g.splat_mat.set_shader_parameter("codes_on", codes)
	RenderingServer.render_loop_enabled = true
	await process_frame
	await process_frame
	await RenderingServer.frame_post_draw
	RenderingServer.render_loop_enabled = false
	var im := root.get_texture().get_image()
	im.convert(Image.FORMAT_RGB8)
	return im.get_data()
func go() -> void:
	for i in 10: await process_frame
	g.daynight.paused = true
	g.daynight.time = 0.5
	var bad := 0
	for s: Array in SPOTS:
		if g.map_id != s[1]: g.load_map(s[1], "S")
		if s[2] != null:
			g.player = s[2]; g.draw_grid = Vector2(s[2]); g.target = s[2]
		for i in 120: await process_frame
		g.set_process(false)
		Engine.time_scale = 0.0      # (the swash holds still)
		for n: Node in g.find_children("*", "CanvasLayer", true, false):
			(n as CanvasLayer).visible = false
		for n: CanvasItem in [g.actors, g.fx_layer, g.overlay, g.decal_root, g.shadow_root, g.light_rect]:
			n.visible = false
		var a: PackedByteArray = await picture(1.0)
		var b: PackedByteArray = await picture(0.0)
		var far := 0
		var most := 0
		var seen := {}
		if a != b:
			for i in a.size():
				if a[i] != b[i]:
					var d := absi(a[i] - b[i])
					most = maxi(most, d)
					if d > OFF: far += 1
		for i in range(0, a.size(), 30011): seen[a[i]] = true
		var ok := far <= STRAY and seen.size() > 4      # (and it is a picture, not a blank)
		bad += 0 if ok else 1
		print("%s ground %s: the short way and the long one differ by %d of 255 at most, %d values by more than %d" % ["PASS" if ok else "FAIL", s[0], most, far, OFF])
		for n: CanvasItem in [g.actors, g.fx_layer, g.overlay, g.decal_root, g.shadow_root, g.light_rect]:
			n.visible = true
		Engine.time_scale = 1.0
		g.set_process(true)
	quit(1 if bad > 0 else 0)
