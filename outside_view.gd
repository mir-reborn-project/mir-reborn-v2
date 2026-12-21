extends CanvasLayer
# T128: the town seen from inside. A still of the town is taken at the door (the building you walk into hidden, with
# its shadow and lantern, and the hero and the HUD) and drawn round the room, dimmed and still, so the hero sees where
# he is. It is placed by the footprint: the building's top-left tile falls on the room's first floor tile.
# The layer draws over the lighting pass (the still was lit when it was taken) and under the HP bars, with the room's
# outline cut out of it, so it reads as lying under the room. Leaving frees it.

const Interiors := preload("res://data/interiors.gd")

const OUTSIDE_ALPHA := 0.4      # over black (Dev menu -> Lights)
const TAKE_ZOOM := 0.7          # the still is taken from further out: the room's camera follows the hero round it
const WALL_UP := 127.0          # the far walls' height (data/interiors.gd "P"), and a pixel to spare

const CUT := "
shader_type canvas_item;
render_mode unshaded;
uniform vec2 l;      // the room's ground corners, in the still's own pixels: left, bottom, right, top
uniform vec2 b;
uniform vec2 r;
uniform vec2 t;
uniform float up;    // the walls' height
uniform vec2 cl;     // the same again, narrower one way: with the first it leaves out a tower's cut corners (T167)
uniform vec2 cb;
uniform vec2 cr;
uniform vec2 ct;
uniform vec2 dl;     // the doorway's tile, which runs on past a thin wall (T167)
uniform vec2 db;
uniform vec2 dr;
uniform vec2 dt;
varying vec2 at;
void vertex() {
	at = VERTEX;
}
float edge(vec2 p, vec2 q, float x) {
	return p.y + (q.y - p.y) * (x - p.x) / (q.x - p.x);
}
bool inside(vec2 p, vec2 pl, vec2 pb, vec2 pr, vec2 pt, float h) {
	return p.x > pl.x && p.x < pr.x
			&& p.y < (p.x < pb.x ? edge(pl, pb, p.x) : edge(pb, pr, p.x))
			&& p.y > (p.x < pt.x ? edge(pl, pt, p.x) : edge(pt, pr, p.x)) - h;
}
void fragment() {
	if (inside(at, l, b, r, t, up) || inside(at, cl, cb, cr, ct, up) || inside(at, dl, db, dr, dt, 0.0)) {
		discard;
	}
}
"

var game
var taking := false             # one frame held while the still is taken (main.gd _process)
var alpha := OUTSIDE_ALPHA:
	set(v):
		alpha = v
		if still != null:
			still.self_modulate.a = v
var still: Sprite2D = null      # the town round the room, or null
var for_id := ""                # the interior it was taken for
var foot := Rect2i()            # the building's footprint in Saltmere
var town_anchor := Vector2.ZERO # the world position of the footprint's top-left tile when it was taken
var town_pos := Vector2.ZERO    # ... and of the still's top-left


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
	game.update_lights()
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
	still = Sprite2D.new()
	still.texture = ImageTexture.create_from_image(img)
	still.centered = false
	still.scale = (to_world * size - town_pos) / Vector2(img.get_size())
	still.self_modulate.a = alpha
	add_child(still)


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
	# the room's outline (the floor and its walls, T167: as thick as they are drawn) is cut out of the still
	var mat := ShaderMaterial.new()
	mat.shader = Shader.new()
	mat.shader.code = CUT
	var room := outline()
	var door := room
	for p: Dictionary in game.portals:
		if p["to"] == "saltmere":
			door = Rect2(Vector2(p["tile"]) - Vector2(0.5, 0.5), Vector2.ONE)
	var cut := 1.0 if (game.map_def["blocks"] as Dictionary).has((game.map_def["rows"][1] as String)[1]) else 0.0
	for pair: Array in [["", room.grow_individual(0, -cut, 0, -cut)], ["c", room.grow_individual(-cut, 0, -cut, 0)], ["d", door]]:
		var r: Rect2 = pair[1]
		var corners := {"l": Vector2(r.position.x, r.end.y), "b": r.end, "r": Vector2(r.end.x, r.position.y), "t": r.position}
		for k: String in corners:
			mat.set_shader_parameter(pair[0] + k, (game.grid_to_screen(corners[k]) - still.position) / still.scale)
	mat.set_shader_parameter("up", WALL_UP / still.scale.y)
	still.material = mat


# The room to its walls' outer faces, in tiles.
func outline() -> Rect2:
	var rows: Array = game.map_def["rows"]
	var size := Vector2((rows[0] as String).length(), rows.size())
	var wall: Dictionary = game.map_def["blocks"][(rows[0] as String)[0]]
	var k: float = float(wall.get("thick", game.world.TILE_M)) / game.world.TILE_M
	return Rect2(Vector2(-0.5, -0.5), size).grow(k - 1.0)


func free_still() -> void:
	if still != null:
		still.queue_free()
		still = null
