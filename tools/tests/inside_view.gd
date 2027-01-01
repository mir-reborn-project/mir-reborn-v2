# T128, the town seen from inside: walking into a cottage and into the inn takes a still of the town, places the
# building's top-left tile on the room's first floor tile, leaves the building, the hero and the HUD as they should be,
# and frees the still on leaving. The lighthouse's light room has a still of its own, its lamp on the lantern's glass, and
# the storey's comes back down the stair. A map loaded any other way has none. (Headless: the still is blank, only its place and life are checked.)
#   godot --headless --path . --fixed-fps 60 -s tools/tests/inside_view.gd
extends SceneTree
const Interiors := preload("res://data/interiors.gd")
var g
var t := 0.0
var ok := true


func _initialize() -> void:
	g = load("res://main.tscn").instantiate()
	root.add_child(g)


func check(what: String, pass_: bool) -> void:
	if not pass_:
		ok = false
		print("  failed: ", what)


func portal(to: String) -> Dictionary:
	for p: Dictionary in g.portals:
		if p["to"] == to:
			return p
	return {}


# Stands the hero on the portal to `to` and takes it.
func walk(to: String) -> void:
	var p := portal(to)
	check("a portal to " + to, not p.is_empty())
	if p.is_empty():
		return
	g.player = p["tile"]
	g.draw_grid = Vector2(g.player)
	g.target = g.player
	g.world.update_sectors(true)
	g.check_portal()


# The footprint the still was taken for stands on the room's floor.
func placed(id: String) -> void:
	var o = g.outside
	check(id + " loaded", g.map_id == id)
	check(id + " has a still", o.still != null and o.still.visible)
	if o.still == null:
		return
	if Interiors.LIST.has(id):
		var e: Dictionary = Interiors.LIST[id]
		check(id + " footprint", o.foot == Rect2i(e["x0"], e["y0"], e["x1"] - e["x0"] + 1, e["y1"] - e["y0"] + 1))
	check(id + " floor is the footprint's size", g.map_def["rows"].size() == o.foot.size.y + 2)
	var on_room: Vector2 = o.still.position + (o.town_anchor - o.town_pos)
	check(id + " placed by the footprint", on_room.is_equal_approx(g.grid_to_screen(Vector2.ONE)))
	# T167: the cut's corners stand on the outer faces of the walls as drawn (each building its own; a tile is 1.05 m)
	var k: float = float(g.map_def["blocks"]["P"]["thick"]) / 1.05
	var size := Vector2((g.map_def["rows"][0] as String).length(), g.map_def["rows"].size())
	var c1 := Vector2(0, 1) if id == "lighthouse" else Vector2.ZERO     # its corners are cut a tile
	var t0 := Time.get_ticks_usec()
	var room: PackedVector2Array = o.outline()
	print("  %s: the outline in %.1f ms, %d corners" % [id, (Time.get_ticks_usec() - t0) / 1000.0, room.size()])
	var low := size - Vector2(1.5 - k, 1.5 - k) - c1        # the near walls' outer corner, just inside it and out
	check(id + " cut to the near walls", Geometry2D.is_point_in_polygon(g.grid_to_screen(low - Vector2(0.05, 0.05)), room)
			and not Geometry2D.is_point_in_polygon(g.grid_to_screen(low + Vector2(0.05, 0.05)), room))
	var far: Vector2 = g.grid_to_screen(Vector2(0.5 - k, 0.5 - k) + c1) - Vector2(0, 125)    # the far walls' top
	check(id + " cut to the far walls", Geometry2D.is_point_in_polygon(far + Vector2(0, 4), room)
			and not Geometry2D.is_point_in_polygon(far - Vector2(0, 4), room))
	var pic: float = o.still.texture.get_size().x * o.still.texture.get_size().y
	var tris: PackedVector3Array = o.still.mesh.surface_get_arrays(0)[Mesh.ARRAY_VERTEX]
	var drawn := 0.0
	for n in range(0, tris.size(), 3):
		drawn += absf((tris[n + 1] - tris[n]).cross(tris[n + 2] - tris[n]).z) * 0.5
	check(id + " the town drawn round it", drawn > pic * 0.3 and drawn < pic * 0.98)
	var north: Array = g.world.thin_parts(Vector2i(3, 0), k)      # a far wall's tile: one strip against the floor
	check(id + " far wall thin", north.size() == 1 and (north[0] as Rect2).is_equal_approx(Rect2(-0.5, 0.5 - k, 1.0, k)))
	check(id + " walls still solid", g.is_solid(Vector2i(3, 0)))
	check(id + " dimmed", is_equal_approx(o.still.self_modulate.a, o.OUTSIDE_ALPHA))
	# T183: the still an eighth of the screen each way, drawn back up to the same ground
	var full: Vector2 = g.get_viewport().get_visible_rect().size
	var small: Vector2 = o.still.texture.get_size()
	check(id + " blurred", absf(small.x * 8 - full.x) <= 8 and absf(small.y * 8 - full.y) <= 8)
	check(id + " covers what it did", (small * o.still.scale).is_equal_approx(o.drawn_size))
	o.blur = 0
	check(id + " sharper on request", o.still.texture.get_size().x > small.x * 3 and o.still.mesh.get_surface_count() > 0)
	o.blur = o.OUTSIDE_BLUR
	check(id + " the camera's zoom is back", g.camera.zoom == Vector2.ONE)
	check(id + " the hero and HP bars are back", g.hero.visible and g.overlay.visible and g.fx_layer.visible)


# The light room's own still: the lantern's glass in it on the room's lamp, far up the tower from the storey's, all round the room.
func on_top(glass: Vector2) -> void:
	var o = g.outside
	check("the light room loaded", g.map_id == "lighthouse_top")
	check("the light room is not black", o.still != null and o.still.visible and o.still.mesh.get_surface_count() > 0)
	if o.still == null:
		return
	check("taken at the lantern", o.town_anchor.is_equal_approx(glass))
	check("high above the door", g.grid_to_screen(Vector2(o.foot.get_center())).y - glass.y > 900.0)
	var lamp: Vector2 = g.grid_to_screen(Vector2(3, 3)) - Vector2(0, 80)
	check("the glass on the lamp", (o.still.position + glass - o.town_pos).is_equal_approx(lamp))
	var view: Vector2 = g.get_viewport().get_visible_rect().size
	var drawn := Rect2(o.still.position, o.drawn_size)
	for y in g.map_h:      # wherever he stands, the screen is covered
		for x in g.map_w:
			if not g.is_solid(Vector2i(x, y)):
				check("covers the screen from (%d, %d)" % [x, y], drawn.encloses(Rect2(g.grid_to_screen(Vector2(x, y)) - view * 0.5, view)))


func _process(delta: float) -> bool:
	t += delta
	if t < 0.5:
		return false
	g.load_map("saltmere", "S")
	g.hero.visible = true
	for id: String in ["cottage_west", "inn"]:
		walk(id)
		placed(id)
		walk("saltmere")
		check(id + " still freed on leaving", g.outside.still == null and g.map_id == "saltmere")
	g.load_map("lighthouse", "S")
	check("no still without the door", g.outside.still == null)
	g.load_map("saltmere", "S")
	var tower: Dictionary = g.outside.building_at(portal("lighthouse")["tile"] + Vector2i.UP)
	var glass: Vector2 = tower["glass"]
	walk("lighthouse")
	placed("lighthouse")
	walk("lighthouse_top")
	on_top(glass)
	walk("lighthouse")
	placed("lighthouse")
	g.load_map("cottage_east", "S")
	check("another room frees it", g.outside.still == null)
	print("PASS inside view" if ok else "FAIL inside view")
	quit(0 if ok else 1)
	return false
