extends CanvasLayer
# T128: the town seen from inside. A still of the town is taken at the door (the building you walk into hidden, with
# its shadow and lantern, and the hero and the HUD) and drawn round the room, dimmed and still, so the hero sees where
# he is. T183: faint, blurred and its colour half drained, so it is only a hint. It is placed by the footprint: the building's top-left tile falls on the room's first floor tile.
# The layer draws over the lighting pass (the still was lit when it was taken) and under the HP bars, with the room's
# outline cut out of it, so it reads as lying under the room. Leaving frees it.

const Interiors := preload("res://data/interiors.gd")

const OUTSIDE_ALPHA := 0.22     # over black (Dev menu -> Lights)
const OUTSIDE_BLUR := 2         # halvings of the half-size still (2: a quarter of it each way), drawn back up smooth
const BLUR_MAX := 3
const SATURATION := 0.5
const TAKE_ZOOM := 0.7          # the still is taken from further out: the room's camera follows the hero round it

var game
var taking := false             # one frame held while the still is taken (main.gd _process)
var alpha := OUTSIDE_ALPHA:
	set(v):
		alpha = v
		if still != null:
			still.self_modulate.a = v
var blur := OUTSIDE_BLUR:
	set(v):
		blur = clampi(v, 0, BLUR_MAX)
		if still != null:
			var seen := still.visible
			soften()
			place()
			still.visible = seen
var shot: Image = null               # the half-size picture the still was made from, for the Dev menu's blur
var still: MeshInstance2D = null      # the town round the room, or null
var for_id := ""                # the interior it was taken for
var foot := Rect2i()            # the building's footprint in Saltmere
var town_anchor := Vector2.ZERO # the world position of the footprint's top-left tile when it was taken
var town_pos := Vector2.ZERO    # ... and of the still's top-left
var drawn_size := Vector2.ZERO  # world pixels the still covers


func setup(g) -> void:
	game = g
	layer = 1                   # added after the lighting layer, so drawn over it
	follow_viewport_enabled = true


# A hero on portal p: into a building from Saltmere, the still is taken first; any other portal just loads.
func enter(p: Dictionary) -> void:
	var to: String = p["to"]
	var b := {}
	if game.map_id == "saltmere" and (to == "inn" or Interiors.LIST.has(to)):
		b = building_at((p["tile"] as Vector2i) + Vector2i.UP)
	if b.is_empty():
		game.load_map(to, p["at"])
		return
	for_id = to
	foot = b["rect"]
	var hidden := hide_for_still(b)
	var at: Vector2 = game.camera.position
	game.camera.position = game.grid_to_screen(Vector2(foot.position) + Vector2(foot.size - Vector2i.ONE) * 0.5)
	game.camera.zoom = Vector2.ONE * TAKE_ZOOM
	game.camera.force_update_scroll()
	game.painter.update_lights()
	var headless := DisplayServer.get_name() == "headless"    # the tests: nothing is drawn, the still is blank
	if not headless:
		taking = true
		await RenderingServer.frame_post_draw
		taking = false
	take(headless)
	game.camera.zoom = Vector2.ONE
	game.camera.position = at
	game.load_map(to, p["at"])
	for n: Node in hidden:
		if is_instance_valid(n):
			n.set("visible", true)


func building_at(t: Vector2i) -> Dictionary:
	for b: Dictionary in game.buildings:
		if (b["rect"] as Rect2i).has_point(t):
			return b
	return {}


# What must not be in the still: the building (its slices, shadow and lantern), the hero, the HP bars and the HUD.
# Returns what was hidden.
func hide_for_still(b: Dictionary) -> Array:
	for spr: Sprite2D in game.faded:      # no see-through window left round the hero
		if is_instance_valid(spr):
			spr.material = null
	game.faded.clear()
	var nodes: Array = [game.hero, game.overlay, game.fx_layer]
	for pair: Array in game.actor_shadows:
		if pair[0] == game.hero:
			nodes.append(pair[1])
	for c in game.get_children():
		if c is CanvasLayer and c.layer >= 10:
			nodes.append(c)
	nodes.append_array(b["slices"])
	if b.has("glow"):
		nodes.append(b["glow"])
	var centre: Vector2 = game.grid_to_screen(Vector2(foot.position) + Vector2(foot.size - Vector2i.ONE) * 0.5)
	for bin: Node in game.world.shadow_static.get_children():    # its ground shadow stands on the footprint's centre
		for sh: Node2D in bin.get_children():
			if sh.position.is_equal_approx(centre):
				nodes.append(sh)
	var hidden: Array = []
	for n: Node in nodes:
		if n.get("visible"):
			n.set("visible", false)
			hidden.append(n)
	return hidden


func take(blank: bool) -> void:
	free_still()
	var vp := game.get_viewport() as Viewport
	var size := vp.get_visible_rect().size
	var img: Image
	if blank:
		img = Image.create(int(size.x) / 2, int(size.y) / 2, false, Image.FORMAT_RGB8)
	else:
		img = vp.get_texture().get_image()
		img.resize(img.get_width() / 2, img.get_height() / 2, Image.INTERPOLATE_BILINEAR)
	var to_world := vp.get_canvas_transform().affine_inverse()
	town_pos = to_world * Vector2.ZERO
	town_anchor = game.grid_to_screen(Vector2(foot.position))
	still = MeshInstance2D.new()      # its mesh is the picture less the room: place()
	shot = img
	drawn_size = to_world * size - town_pos
	still.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR
	soften()
	still.self_modulate.a = alpha
	add_child(still)


# The still's texture from the shot: shrunk (each halving a box filter) and half drained of colour.
func soften() -> void:
	var img: Image = shot.duplicate()
	for n in blur:
		img.shrink_x2()
	img.adjust_bcs(1.0, 1.0, SATURATION)
	still.texture = ImageTexture.create_from_image(img)
	still.scale = drawn_size / Vector2(img.get_size())


# world.gd load_map_def: keep the still in its own room (and hidden in the light room above the lighthouse's storey,
# to come back with it); anywhere else frees it.
func on_load(id: String) -> void:
	if still == null:
		return
	if id == "lighthouse_top" and for_id == "lighthouse":
		still.visible = false
	elif id == for_id:
		place()
	else:
		free_still()


func place() -> void:
	still.visible = true
	still.position = town_pos - town_anchor + game.grid_to_screen(Vector2.ONE)
	# the room as it is drawn is cut out of the still, in two halves so that neither has a hole in it
	var room := outline()
	var size := still.texture.get_size()
	var mid := 0.0
	for k in room.size():
		room[k] = (room[k] - still.position) / still.scale
		mid += room[k].x / room.size()
	mid = clampf(mid, 1.0, size.x - 1.0)
	var verts := PackedVector3Array()
	var uvs := PackedVector2Array()
	for half: Rect2 in [Rect2(0, 0, mid, size.y), Rect2(mid, 0, size.x - mid, size.y)]:
		var box := PackedVector2Array([half.position, Vector2(half.end.x, 0), half.end, Vector2(half.position.x, size.y)])
		for piece: PackedVector2Array in Geometry2D.clip_polygons(box, room):
			for at: int in Geometry2D.triangulate_polygon(piece):
				verts.append(Vector3(piece[at].x, piece[at].y, 0))
				uvs.append(piece[at] / size)
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = verts
	arrays[Mesh.ARRAY_TEX_UV] = uvs
	var mesh := ArrayMesh.new()
	if not verts.is_empty():
		mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	still.mesh = mesh


# T167: the outline of the room as it is drawn, in world pixels: its floor and every wall at its own thickness and
# height (world.gd thin_parts), so nothing is cut that the room does not cover.
func outline() -> PackedVector2Array:
	var walls: Array = []
	var room := PackedVector2Array()
	for y in game.map_h:
		for x in game.map_w:
			var t := Vector2i(x, y)
			var def = (game.map_def["blocks"] as Dictionary).get(game.world.map_chars[y * game.map_w + x])
			if def != null:
				for r: Rect2 in game.world.parts_of(t, def):
					walls.append(prism(t, r, float(def["h"])))
			if def == null or game.world.is_partition(t):
				room = joined(room, prism(t, game.world.floor_of(t), 0.0))
	for w: PackedVector2Array in walls:
		room = joined(room, w)
	return room


# What an upright block over `r` (tiles from t's middle) covers on screen, a hair over so that neighbours join.
func prism(t: Vector2i, r: Rect2, h: float) -> PackedVector2Array:
	var pts := PackedVector2Array()
	var b := r.grow(0.004)
	for c: Vector2 in [b.position, Vector2(b.end.x, b.position.y), b.end, Vector2(b.position.x, b.end.y)]:
		var p: Vector2 = game.grid_to_screen(Vector2(t) + c)
		pts.append(p)
		pts.append(p - Vector2(0, h))
	return Geometry2D.convex_hull(pts).slice(1)      # (the hull repeats its first point)


func joined(a: PackedVector2Array, b: PackedVector2Array) -> PackedVector2Array:
	if a.is_empty():
		return b
	var best := a
	for p: PackedVector2Array in Geometry2D.merge_polygons(a, b):
		if not Geometry2D.is_polygon_clockwise(p) and p.size() > 2 and area(p) > area(best):
			best = p
	return best


func area(p: PackedVector2Array) -> float:
	var sum := 0.0
	for k in p.size():
		sum += p[k].cross(p[(k + 1) % p.size()])
	return absf(sum) * 0.5


func free_still() -> void:
	if still != null:
		still.queue_free()
		still = null
		shot = null
