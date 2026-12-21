# T128, the town seen from inside: walking into a cottage and into the inn takes a still of the town, places the
# building's top-left tile on the room's first floor tile, leaves the building, the hero and the HUD as they should be,
# and frees the still on leaving. The lighthouse's still hides in the light room and comes back down the stair. A map
# loaded any other way has none. (Headless: the still is blank, only its place and life are checked.)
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
	# T167: the cut's corners stand on the outer faces of the walls as drawn (0.35 m, the lighthouse 0.6; a tile is 1.05)
	var k := (0.6 if id == "lighthouse" else 0.35) / 1.05
	var size := Vector2((g.map_def["rows"][0] as String).length(), g.map_def["rows"].size())
	var c1 := Vector2(0, 1) if id == "lighthouse" else Vector2.ZERO     # its corners are cut a tile
	var ends := {"t": Vector2(0.5 - k, 0.5 - k) + c1, "b": size - Vector2(1.5 - k, 1.5 - k) - c1}
	for c: String in ends:
		var cut: Vector2 = o.still.material.get_shader_parameter(c) * o.still.scale + o.still.position
		check("%s cut at the walls (%s)" % [id, c], cut.distance_to(g.grid_to_screen(ends[c])) < 0.1)
	var north: Array = g.world.thin_parts(Vector2i(3, 0), k)      # a far wall's tile: one strip against the floor
	check(id + " far wall thin", north.size() == 1 and (north[0] as Rect2).is_equal_approx(Rect2(-0.5, 0.5 - k, 1.0, k)))
	check(id + " walls still solid", g.is_solid(Vector2i(3, 0)))
	check(id + " dimmed", is_equal_approx(o.still.self_modulate.a, o.OUTSIDE_ALPHA))
	check(id + " the camera's zoom is back", g.camera.zoom == Vector2.ONE)
	check(id + " the hero and HP bars are back", g.hero.visible and g.overlay.visible and g.fx_layer.visible)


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
	walk("lighthouse")
	placed("lighthouse")
	walk("lighthouse_top")
	check("the light room is black", g.outside.still != null and not g.outside.still.visible)
	walk("lighthouse")
	placed("lighthouse")
	g.load_map("cottage_east", "S")
	check("another room frees it", g.outside.still == null)
	print("PASS inside view" if ok else "FAIL inside view")
	quit(0 if ok else 1)
	return false
