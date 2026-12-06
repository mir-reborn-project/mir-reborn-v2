extends RefCounted
# Ashcaller two (owner, 2026-12-06): two sessions made T118's draft 4 at once, and the owner asked to "render it but
# make it viewable via the dev window so I can test which version came out best. This can be ashcaller two".
# This is one session's draft 4, kept apart from the other's: fx.setup makes it as `fx.ash2`; Dev menu -> Hero ->
# "Ashcaller two" sets `on`. While on, fx.cast hands Firebolt and Flashfire here and fx.make_buff hands Ash Ward's
# buff here. Its textures are its own (fx/ash2/, tools/render_fx_ash2.py); fx.gd's helpers (life, later, light,
# flash, spray, sparks, flat, world, facing_vec) and its shared slots (glow, spark, ring, ring_outer) are borrowed.
# Whichever version the owner does not keep is deleted, this file with it.

const TEX := {
	"fireball": preload("res://fx/ash2/fx_fireball.png"), "burst": preload("res://fx/ash2/fx_burst.png"),
	"torch": preload("res://fx/ash2/fx_torch.png"), "pillar": preload("res://fx/ash2/fx_pillar.png"),
	"fire_band": preload("res://fx/ash2/fx_fire_band.png"), "burnt": preload("res://fx/ash2/fx_burnt.png"),
	"ash_back": preload("res://fx/ash2/fx_ash_back.png"), "ash_front": preload("res://fx/ash2/fx_ash_front.png"),
	"cinders": preload("res://fx/ash2/fx_runes_cinders.png"), "sigils": preload("res://fx/ash2/fx_sigils.png"),
}
const FLAT := 2.0 / 3.0          # as fx.gd
const TX := 68.0
const EMBER := Color(1.0, 0.52, 0.16)
const EMBER_CORE := Color(1.0, 0.9, 0.6)
const GAS := Color(0.45, 0.58, 1.0)
const CARVED := Color(0.62, 0.48, 0.26, 0.4)
const WAVE_REACH := 3.5          # fx_fire_band is rendered at the power move's reach, 3.5 tiles ...
const WAVE_STORED := 0.55        # ... at 0.55 of real size (render_fx_ash2.py WAVE_R, WAVE_K)

var fx                           # fx.gd
var on := false
var shared: Dictionary           # fx.gd's own TEX, for the slots both versions share


func _init(f) -> void:
	fx = f
	shared = f.get_script().get_script_constant_map()["TEX"]


func tex(name: String) -> Texture2D:
	return TEX[name] if TEX.has(name) else shared[name]


func spr(name: String, parent: Node, at: Vector2, col := Color.WHITE, additive := true) -> Sprite2D:
	fx.made += 1
	var s := Sprite2D.new()
	s.texture = tex(name)
	s.position = at
	s.modulate = col
	if additive:
		s.material = fx.add_mat
	parent.add_child(s)
	return s


func cell(name: String, k: int, row: int, size := 64) -> Sprite2D:
	fx.made += 1
	var s := Sprite2D.new()
	s.texture = tex(name)
	s.region_enabled = true
	s.region_rect = Rect2(k * size, row * size, size, size)
	return s


# fx.cast: true when the cast is this version's.
func cast(id: String, from: Vector2, hits: Array, lit: int, emp: bool) -> bool:
	match id:
		"firebolt":
			firebolt(from, hits, lit, emp)
			return true
		"flashfire":
			flashfire(from, hits, emp)
			return true
	return false


# The Cinders ring under the caster (fx.rune_ring over this version's glyphs).
func rune_ring(at: Vector2, ro: float, angles: Array, levels: Array, col: Color, core: Color, hold: float,
		spin := 0.5, outer := false) -> Node2D:
	var f: Node2D = fx.flat(fx.ground, at)
	var turn := Node2D.new()
	f.add_child(turn)
	var c := spr("ring", turn, Vector2.ZERO, Color(col, 0.75))
	c.scale = Vector2.ONE * ro / 120.0
	for k in angles.size():
		var a: float = angles[k]
		var lv: float = levels[k]
		var pos := Vector2(cos(a), sin(a)) * ro * 0.667
		var sc := ro * 0.483 / 0.76 / 64.0
		for row in ([0, 1] if lv > 0.0 else [1]):
			var g := cell("cinders", k % 5, row)
			g.position = pos
			g.rotation = a + PI / 2.0
			g.scale = Vector2.ONE * sc
			if lv <= 0.0:
				g.modulate = CARVED
			elif row == 0:
				g.modulate = Color(col, lv)
				g.material = fx.add_mat
			else:
				g.modulate = Color(core, 0.7 * clampf(lv * 2.0 - 1.0, 0.0, 1.0))
				g.material = fx.add_mat
			turn.add_child(g)
	if outer:   # the empowered cast: a second ring turning the other way
		var o := Node2D.new()
		f.add_child(o)
		var os := spr("ring_outer", o, Vector2.ZERO, Color(col, 0.8))
		os.scale = Vector2.ONE * ro * 1.12 / 120.0
		o.create_tween().tween_property(o, "rotation", -spin * 1.4, hold + 0.5)
	f.scale = Vector2(0.85, 0.85 * FLAT)
	var tw := f.create_tween().set_parallel(true)
	tw.tween_property(f, "scale", Vector2(1.0, FLAT), 0.15).set_ease(Tween.EASE_OUT)
	tw.tween_property(turn, "rotation", spin, hold + 0.5)
	fx.life(f, 0.06, hold, 0.4)
	fx.light(at, ro * 2.2, 0.5 + 0.12 * levels.reduce(func(a, b): return a + b, 0.0), col, hold + 0.4)
	return f


# Firebolt: a glow at the hands, the rendered fireball turned along its flight, a burst on the hit; Wildfire.
func firebolt(from: Vector2, hits: Array, lit: int, emp: bool) -> void:
	if hits.is_empty() or not (hits[0]["m"] is Dictionary):
		return
	var col := GAS if emp else EMBER
	var core := EMBER_CORE
	var angs := []
	var lv := []
	for k in 5:
		angs.append(-PI / 2.0 + k * TAU / 5.0)
		lv.append(1.0 if k < lit else 0.0)
	if lit > 0 or emp or fx.game.talents.rank("kindling") > 0:   # EFFECTS.md 4: no ring at rank 1
		rune_ring(from, 92.0, angs, lv, col, core, 0.5, 0.5, emp)
	var tgt: Vector2 = fx.world(hits[0]["m"])
	var hand: Vector2 = from + fx.facing_vec() * 14.0 + Vector2(0, -60)
	var hg := spr("glow", fx.glow, hand, col)
	hg.scale = Vector2.ONE * 0.5
	fx.life(hg, 0.05, 0.08, 0.2)
	var aim := tgt + Vector2(0, -40)
	var t := clampf(hand.distance_to(aim) / 1400.0, 0.12, 0.32)
	var ball := spr("fireball", fx.glow, hand, Color.WHITE)
	ball.hframes = 8   # fx_fireball: 8 frames at real size, the heart 20 px under the middle, its flame streaming behind
	ball.offset = Vector2(0, -20)
	ball.rotation = atan2(hand.x - aim.x, aim.y - hand.y)
	var trail: CPUParticles2D = fx.spray(ball, Vector2.ZERO, "spark", 26, {"one_shot": false, "explode": 0.0, "life": 0.35,
			"v0": 5.0, "v1": 30.0, "gravity": Vector2(0, -20), "col": col, "s0": 0.15, "s1": 0.35})
	var tw := ball.create_tween()
	tw.tween_property(ball, "position", aim, t)
	tw.parallel().tween_property(ball, "frame", 7, t)
	tw.tween_callback(func():
		trail.emitting = false
		ball.texture = null
		fx.later(0.4, ball.queue_free)
		for i in hits.size():
			impact(fx.world(hits[i]["m"]) + Vector2(0, -40), col, i == 0)   # Wildfire's splash: smaller
		if fx.game.talents.wildfire():
			wildfire(tgt)
		if emp:
			rune_ring(tgt, 60.0, angs, [1.0, 1.0, 1.0, 1.0, 1.0], col, core, 0.35, -0.6, false))


func impact(p: Vector2, col: Color, main_hit: bool) -> void:
	var s := 1.0 if main_hit else 0.6
	var b := spr("burst", fx.glow, p, Color.WHITE if col == EMBER else Color(0.75, 0.8, 1.0))
	b.hframes = 8
	b.scale = Vector2.ONE * 0.35 * s
	var tw := b.create_tween().set_parallel(true)
	tw.tween_property(b, "scale", Vector2.ONE * 0.75 * s, 0.3).set_ease(Tween.EASE_OUT)
	tw.tween_property(b, "frame", 7, 0.35)
	fx.life(b, 0.02, 0.1, 0.25)
	fx.flash(p, col, 0.8 * s, 0.25)
	fx.sparks(p, col, int(14 * s), 140.0)


func torch(parent: Node, at: Vector2, height: float, t: float, col := Color.WHITE) -> Sprite2D:
	# a short torch of fire rising from the ground, its foot at `at`
	var s := spr("torch", parent, at, col)
	var k := randf_range(0.75, 1.15)   # no two alike: size, lean and pace
	height *= k
	t *= randf_range(0.85, 1.15)
	s.rotation = randf_range(-0.14, 0.14)
	s.hframes = 8
	s.vframes = 2   # fx_torch: two rendered flames (rows), either way round, so a ring of them never repeats one
	var row := randi() % 2
	s.frame = row * 8
	s.flip_h = randf() < 0.5
	s.centered = false
	s.offset = Vector2(-48, -92)
	s.scale = Vector2(height / 92.0, 0.1)
	var tw := s.create_tween().set_parallel(true)
	tw.tween_property(s, "scale", Vector2(height / 92.0, height / 92.0), 0.12).set_ease(Tween.EASE_OUT)
	tw.tween_property(s, "frame", row * 8 + 7, t)
	fx.life(s, 0.02, t * 0.5, t * 0.5)
	return s


func wildfire(tgt: Vector2) -> void:
	var b := spr("burnt", fx.ground, tgt, Color(1, 1, 1, 0.8), false)
	b.scale = Vector2(0.6, 0.6 * FLAT)
	fx.life(b, 0.1, 1.2, 1.2)
	var pn: Node2D = fx.flat(fx.glow, tgt)   # a warm pool of light on the floor under the tongues (the mock-up's)
	var pool := spr("glow", pn, Vector2.ZERO, Color(EMBER, 0.35))
	pool.scale = Vector2.ONE * TX * 2.3 / 64.0
	fx.life(pn, 0.08, 0.35, 0.5)
	for k in 18:   # small tongues round the target, ragged: no two at one distance, height or moment
		var a := (k + randf_range(-0.3, 0.3)) * TAU / 18.0
		var d := randf_range(0.72, 1.05)
		var near := 0.75 + 0.25 * sin(a)   # the near side bigger
		fx.later(randf() * 0.1, func(): torch(fx.glow, tgt + Vector2(cos(a), sin(a) * FLAT) * TX * d, randf_range(18.0, 30.0) * near, 0.6))
	fx.light(tgt, 200.0, 1.0, EMBER, 0.8)


# Flashfire: a wide, soft pillar falls from above the head and rolls out as a wave of fire, one rendered flipbook
# (fx_fire_band: a body of fire, its crest a curtain, embers on a scorched middle, dying in clumps); a torch of fire
# rises under each foe it passes.
func flashfire(from: Vector2, hits: Array, emp: bool) -> void:
	var R := float(fx.game.talents.flash_range())
	var top := 300.0 if emp else (235.0 if R >= 3.0 else 165.0)
	var w := 130.0 if emp else (112.0 if R >= 3.0 else 92.0)   # wide and soft, about 1.5x the hero (the mock-up's)
	var edge := GAS if emp else EMBER
	var pil := spr("pillar", fx.glow, Vector2(from.x - w * 0.5, from.y - top), Color.WHITE)
	pil.centered = false
	pil.hframes = 4   # fx_pillar: four frames of its flame streaming down
	pil.scale = Vector2(w / 64.0, 0.0)
	pil.create_tween().tween_property(pil, "frame", 3, 0.64)
	var tw := pil.create_tween()
	tw.tween_property(pil, "scale", Vector2(w / 64.0, (top + 20.0) / 256.0), 0.14).set_ease(Tween.EASE_IN)
	tw.tween_interval(0.15)
	tw.tween_property(pil, "modulate:a", 0.0, 0.35)
	tw.tween_callback(pil.queue_free)
	var halo := spr("glow", fx.glow, from + Vector2(0, -top * 0.45), Color(edge, 0.45))   # its soft heat round it (the power move's violet)
	halo.scale = Vector2(w * 2.6 / 64.0, (top + 40.0) / 64.0)
	fx.life(halo, 0.12, 0.17, 0.35)
	fx.light(from, 260.0, 1.4, EMBER, 0.9)
	fx.later(0.14, func():   # it lands
		fx.flash(from + Vector2(0, -10), EMBER_CORE, 1.4, 0.35)
		var full := Vector2(R * TX / 118.0, R * TX / 118.0 * FLAT)
		var b := spr("burnt", fx.ground, from, Color(1, 1, 1, 0.85), false)
		b.scale = full * 0.55
		fx.life(b, 0.1, 1.4, 1.4)
		var k := (R / WAVE_REACH) / WAVE_STORED
		wave(from, k, Color.WHITE if not emp else Color(1.25, 1.2, 1.2))   # the power move hotter, whiter
		if emp:   # and blue only at the flames' very edge, as a gas flame (the mock-up's thin violet fringe)
			var rim := wave(from, k * 1.035, Color(GAS, 0.5))
			rim.z_index = -1
		fx.light(from, maxf(260.0, R * TX * 2.0), 1.6, EMBER, 1.0)   # a wide warm glow on the floor
		if emp:   # Cinders glyphs ride the crest in place of the orbs, dim
			for j in 5:
				var a := -PI / 2.0 + j * TAU / 5.0
				var g := cell("cinders", j, 0)
				g.material = fx.add_mat
				g.modulate = Color(0.85, 0.82, 1.0, 0.6)   # pale, a violet cast (the mock-up's)
				g.scale = Vector2.ONE * 0.45
				fx.glow.add_child(g)
				var ride_g := func(q: float) -> void:
					g.position = from + Vector2(cos(a), sin(a) * FLAT) * R * TX * q + Vector2(0, -40)
				g.create_tween().tween_method(ride_g, 0.15, 1.0, 0.5)
				fx.life(g, 0.05, 0.4, 0.3)
		for h: Dictionary in hits:   # the fire from the feet up, as the wave reaches each foe
			var p: Vector2 = fx.world(h["m"])
			var d := clampf(from.distance_to(p) / (R * TX), 0.0, 1.0)
			fx.later(0.5 * d, func(): torch(fx.glow, p + Vector2(0, 6), 104.0, 0.6); fx.light(p, 140.0, 0.9, EMBER, 0.6)))


func wave(at: Vector2, k: float, col: Color) -> Sprite2D:
	# fx_fire_band played through: 7 frames rolling out over 0.5 s, 3 dying back over 0.45 s
	var s := spr("fire_band", fx.glow, at, col)
	s.hframes = 5
	s.vframes = 2
	s.offset = Vector2(0, -16)   # the ring's middle sits 16 px under the frame's (render_fx_ash2.py WAVE_Y)
	s.scale = Vector2.ONE * k
	var tw := s.create_tween()
	tw.tween_property(s, "frame", 6, 0.5)
	tw.tween_property(s, "frame", 9, 0.45)
	tw.tween_property(s, "modulate:a", 0.0, 0.15)
	tw.tween_callback(s.queue_free)
	return s


# Ash Ward's buff (fx.make_buff's "ash", over this version's sigil and strands): the parts fx.tick moves each frame.
func make_buff(emp: bool) -> Node2D:
	var root := Node2D.new()
	fx.glow.add_child(root)
	var parts := {}
	var rich: bool = fx.game.talents.burning_ward()
	var col := Color(0.62, 0.74, 1.0) if emp else EMBER
	var sig := Node2D.new()
	root.add_child(sig)
	var s := Sprite2D.new()
	s.texture = tex("sigils")
	s.region_enabled = true
	s.region_rect = Rect2(96 if rich else 0, 96, 96, 96)
	s.modulate = col
	s.material = fx.add_mat
	sig.add_child(s)
	fx.spray(sig, Vector2(0, 20), "glow", 8, {"one_shot": false, "explode": 0.0, "life": 0.6, "v0": 10.0, "v1": 25.0,
			"dir": Vector2(0, 1), "spread": 10.0, "gravity": Vector2.ZERO, "col": Color(col, 0.6), "s0": 0.03, "s1": 0.05})
	parts["sigil"] = sig
	var body := Node2D.new()   # physical parts, among the actors
	fx.game.actors.add_child(body)
	root.tree_exiting.connect(body.queue_free)
	parts["body"] = body
	var bk := Node2D.new()   # silky strands of ash at the waist, the far half behind him; Burning Ward: embers
	fx.game.actors.add_child(bk)
	root.tree_exiting.connect(bk.queue_free)
	var bs := spr("ash_back", bk, Vector2(0, -44), Color(0.9, 0.88, 0.85, 0.9), false)   # rendered grey, lit by the sun
	var fr := Node2D.new()
	fx.game.actors.add_child(fr)
	root.tree_exiting.connect(fr.queue_free)
	var fs := spr("ash_front", fr, Vector2(0, -46), Color(0.9, 0.88, 0.85, 0.9), false)
	for sp in [bs, fs]:
		var tw := (sp as Node).create_tween().set_loops()
		tw.tween_property(sp, "scale", Vector2(1.06, 0.94), 0.8).set_trans(Tween.TRANS_SINE)
		tw.tween_property(sp, "scale", Vector2(0.95, 1.05), 0.8).set_trans(Tween.TRANS_SINE)
	parts["back"] = bk
	parts["front"] = fr
	fx.spray(fr, Vector2(0, -46), "glow", 8, {"one_shot": false, "explode": 0.0, "life": 1.0, "add": false, "radius": 30.0,
			"v0": 4.0, "v1": 12.0, "gravity": Vector2(0, -6), "col": Color(0.7, 0.68, 0.64, 0.7), "s0": 0.02, "s1": 0.04})
	if rich:
		fx.spray(sig, Vector2(0, 82), "spark", 10, {"one_shot": false, "explode": 0.0, "life": 0.9, "radius": 34.0, "v0": 6.0,
				"v1": 20.0, "gravity": Vector2(0, -12), "col": col if emp else EMBER, "s0": 0.15, "s1": 0.3})
	root.set_meta("parts", parts)
	return root
