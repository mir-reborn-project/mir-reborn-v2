# T146, the air below ground (owner, Gate 16: "Lighting and mood"): dust motes turning in a torch's light, drips
# falling from the roof onto the wet floors' water (a ring where each lands, and the drip sound there: the cave's
# drips come from the drips you see), a low mist over the Crypts' and the Nave's water. CPU particles and one
# sprite at a time, a few a screen; built with their sector by world.gd, so they go when it is freed.
extends RefCounted

const MOTE := preload("res://fx/fx_glow.png")
const DROP := preload("res://fx/fx_drop.png")
const RING := preload("res://fx/fx_ring.png")
const ROOF := 150.0        # px a drip falls: from the roof's dark down to the water
const GAP := Vector2(2.5, 8.0)   # seconds between drips at one spot (the cave ambience's drip gaps)


static func ramp(c: Color, peak: float) -> Gradient:
	var g := Gradient.new()
	g.set_color(0, Color(c, 0.0))
	g.set_color(1, Color(c, 0.0))
	g.add_point(0.3, Color(c, peak))
	g.add_point(0.7, Color(c, peak * 0.8))
	return g


# Motes round a torch's flame (at: the flame, in the torch's own space): a few specks drifting up and about.
static func motes(torch: Node2D, at: Vector2, col: Color) -> void:
	var p := CPUParticles2D.new()
	p.position = at + Vector2(0, 26)
	p.texture = MOTE
	p.amount = 6
	p.lifetime = 7.0
	p.preprocess = 7.0
	p.emission_shape = CPUParticles2D.EMISSION_SHAPE_RECTANGLE
	p.emission_rect_extents = Vector2(46, 34)
	p.direction = Vector2(0, -1)
	p.spread = 180.0
	p.gravity = Vector2(0, -2.5)
	p.initial_velocity_min = 2.0
	p.initial_velocity_max = 7.0
	p.scale_amount_min = 0.035
	p.scale_amount_max = 0.07
	p.color_ramp = ramp(Color(col.r, col.g * 0.95, col.b * 0.85), 0.75)
	var m := CanvasItemMaterial.new()
	m.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
	p.material = m
	torch.add_child(p)


# A low mist over standing water (at: a water tile's centre, screen px): a few wide, faint puffs drifting slowly.
static func mist(parent: Node, at: Vector2, col: Color) -> Node2D:
	var p := CPUParticles2D.new()
	p.position = at
	p.scale = Vector2(1.0, 0.42)      # squashed flat on the water
	p.texture = MOTE
	p.amount = 4
	p.lifetime = 14.0
	p.preprocess = 14.0
	p.emission_shape = CPUParticles2D.EMISSION_SHAPE_RECTANGLE
	p.emission_rect_extents = Vector2(70, 50)
	p.direction = Vector2(1, 0.2)
	p.spread = 40.0
	p.gravity = Vector2.ZERO
	p.initial_velocity_min = 3.0
	p.initial_velocity_max = 7.0
	p.scale_amount_min = 3.0
	p.scale_amount_max = 4.4
	p.color_ramp = ramp(col, 0.085)
	parent.add_child(p)
	return p


# A spot on the water where the roof drips, on its own clock (game: main, for the hero and the sound).
class Drip extends Node2D:
	var game
	var wait := 0.0
	var col := Color(0.75, 0.85, 0.9)

	func _process(delta: float) -> void:
		wait -= delta
		if wait > 0.0:
			return
		wait = randf_range(GAP.x, GAP.y)
		var drop := Sprite2D.new()
		drop.texture = DROP
		drop.modulate = Color(col, 0.75)
		drop.scale = Vector2(0.6, 1.1)
		drop.position = Vector2(0, -ROOF)
		add_child(drop)
		var tw := drop.create_tween()
		tw.tween_property(drop, "position", Vector2(0, -4), 0.5).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
		tw.tween_callback(land)
		tw.tween_callback(drop.queue_free)

	func land() -> void:
		var ring := Sprite2D.new()
		ring.texture = RING
		ring.modulate = Color(col, 0.55)
		ring.scale = Vector2(0.03, 0.015)
		add_child(ring)
		var tw := ring.create_tween().set_parallel(true)
		tw.tween_property(ring, "scale", Vector2(0.2, 0.1), 1.0).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_CUBIC)
		tw.tween_property(ring, "modulate:a", 0.0, 1.0).set_ease(Tween.EASE_IN)
		tw.chain().tween_callback(ring.queue_free)
		if game != null and global_position.distance_to(game.grid_to_screen(game.draw_grid)) < 900.0:
			game.sound.play_2d("drip", position)


static func drip(parent: Node, at: Vector2, game_ref, phase: float) -> Node2D:
	var d := Drip.new()
	d.game = game_ref
	d.position = at
	d.wait = phase * GAP.y          # the spots out of step from the start
	parent.add_child(d)
	return d
