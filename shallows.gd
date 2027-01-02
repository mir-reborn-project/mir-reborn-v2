extends RefCounted
# T205: wading. Where a map's "shallows" say the floor lies under still water (the salt chapel's nave), whoever stands there is drawn as
# deep as the floor is: his picture lower by the depth, his legs under the surface dim and green and soon gone from sight, a pale line
# where the water meets him and a ring round him that spreads as he walks (shallows.gdshader). A material and a ring each: two draw calls.
# "shallows": [{"rect": tiles, "from": the grid y where the water begins, "fall": metres deeper a tile}]

const Wade := preload("res://shallows.gdshader")
const Elevation := preload("res://elevation.gd")
const RING := Vector2i(72, 40)      # px: the ring's picture, twice as wide as it is drawn

var game
var wet := {}            # an actor's sprite -> its ring
var ring_tex: Texture2D
var ring_mat: CanvasItemMaterial


func _init(g) -> void:
	game = g


# Metres of water over the floor at a grid point; 0 on dry ground.
func depth(at: Vector2) -> float:
	for s: Dictionary in game.map_def.get("shallows", []):
		var r: Rect2i = s["rect"]
		if Rect2(Vector2(r.position) - Vector2(0.5, 0.5), Vector2(r.size)).has_point(at):
			return maxf(0.0, (at.y - float(s["from"])) * float(s["fall"]))
	return 0.0


# Is any of the water near enough for someone awake to stand in it? (2027-01-02: everyone in Saltmere was asked every frame.)
func near() -> bool:
	for s: Dictionary in game.map_def.get("shallows", []):
		if (s["rect"] as Rect2i).grow(game.AI_SLEEP + 4).has_point(game.player):
			return true
	return false


# After everyone is drawn for the frame (main.gd _process).
func tick() -> void:
	if not game.map_def.has("shallows") and wet.is_empty():
		return
	var now := {}
	if near():
		wade(game.hero, game.draw_grid, now)
		for n: Dictionary in game.npcs:
			wade(n["spr"], n["draw"], now)
		for m: Dictionary in game.monsters:
			wade(m["spr"], m["draw"], now)
	for spr in wet:
		if now.has(spr):
			continue
		if is_instance_valid(wet[spr]):
			(wet[spr] as Node).queue_free()
		if is_instance_valid(spr) and (spr as Sprite2D).material is ShaderMaterial and ((spr as Sprite2D).material as ShaderMaterial).shader == Wade:
			(spr as Sprite2D).material = null
	wet = now


func wade(spr: Sprite2D, at: Vector2, now: Dictionary) -> void:
	var deep := depth(at)
	if deep < 0.02 or not is_instance_valid(spr) or not spr.visible:
		return
	var mat := spr.material as ShaderMaterial
	if mat == null:
		mat = ShaderMaterial.new()
		mat.shader = Wade
		spr.material = mat
		for over: Node in [spr.get_node_or_null("Arms"), game.hero_weapon if spr == game.hero else null]:
			if over != null:
				(over as Sprite2D).use_parent_material = true
	elif mat.shader != Wade:      # (rising from the ground, a boss's own: left to it)
		return
	mat.set_shader_parameter("deep", deep * Elevation.PX_PER_M / spr.scale.y)
	mat.set_shader_parameter("px", 1.0 / spr.scale.y)
	var ring = wet.get(spr)
	if ring == null or not is_instance_valid(ring):
		ring = Sprite2D.new()
		ring.texture = ring_picture()
		game.deck_root.add_child(ring)
	now[spr] = ring
	var t := fposmod(Time.get_ticks_msec() * 0.001 * 0.45 + spr.get_instance_id() % 7 * 0.13, 1.0)
	ring.position = spr.position
	ring.scale = Vector2.ONE * (0.42 + 0.26 * t)
	ring.modulate = Color(1, 1, 1, clampf(deep * 6.0, 0.0, 1.0) * 1.3 * minf(1.0, (1.0 - t) * 2.0))


# Two broken pale rings on the water, foreshortened as the ground is.
func ring_picture() -> Texture2D:
	if ring_tex != null:
		return ring_tex
	var im := Image.create(RING.x, RING.y, false, Image.FORMAT_RGBA8)
	for y in RING.y:
		for x in RING.x:
			var p := (Vector2(x + 0.5, y + 0.5) / Vector2(RING) - Vector2(0.5, 0.5)) * 2.0
			var r := p.length()
			var a := p.angle()
			var part := 0.55 + 0.45 * sin(a * 3.0 + 0.8) * sin(a * 2.0 + r * 4.0)
			var line := exp(-pow((r - 0.86) / 0.055, 2.0)) * 0.8 + exp(-pow((r - 0.62) / 0.05, 2.0)) * 0.5
			im.set_pixel(x, y, Color(0.72, 0.78, 0.72, line * part * 0.55))
	ring_tex = ImageTexture.create_from_image(im)
	return ring_tex
