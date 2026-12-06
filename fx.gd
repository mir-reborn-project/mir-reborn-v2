extends Node2D
# Strike and spell effects in motion (EFFECTS.md; the mock-ups in tools/mockups/effects_*.png).
# Made in main._ready as `fx` (fx.game = main). main.use_ability calls cast(); _process calls tick();
# update_lights calls add_lights(). Textures are the named slots in fx/: the Sellsword's and the Ashcaller's rendered
# in Blender (tools/render_fx.py, T117-T118: strips of frames, hframes), the Saltbinder's from tools/fx/gen_fx.py until T119.
# Three layers: `ground` (flat on the floor, under the actors, lit by the world's light), the
# actors' own y-sorted node (dust, water, afterimages: physical, so lit), and `glow` (above the
# lighting pass, additive: runes, sparks, fire, lightning). Each glow throws a point light.

const TEX := {
	"glow": preload("res://fx/fx_glow.png"), "spark": preload("res://fx/fx_spark.png"),
	"dust": preload("res://fx/fx_dust.png"), "grit": preload("res://fx/fx_grit.png"),
	"bolt": preload("res://fx/fx_bolt.png"), "column": preload("res://fx/fx_column.png"),
	"spikes": preload("res://fx/fx_spikes.png"), "stone": preload("res://fx/fx_stone.png"),
	"skid": preload("res://fx/fx_skid.png"),
	"fury": preload("res://fx/fx_runes_fury.png"), "cinders": preload("res://fx/fx_runes_cinders.png"),
	"tithe": preload("res://fx/fx_runes_tithe.png"), "ring": preload("res://fx/fx_ring.png"),
	"ring_outer": preload("res://fx/fx_ring_outer.png"), "sweep": preload("res://fx/fx_sweep.png"),
	"fireball": preload("res://fx/fx_fireball.png"), "burst": preload("res://fx/fx_burst.png"),
	"torch": preload("res://fx/fx_torch.png"), "pillar": preload("res://fx/fx_pillar.png"),
	"wave": preload("res://fx/fx_wave.png"), "burnt": preload("res://fx/fx_burnt.png"),
	# Flashfire's look A, the other T118 restart session's draft 4 (owner: "make it viewable via the dev window so I can
	# test which version came out best"); the Dev menu's Hero tab switches `flash_look`; the loser goes when he picks
	"fire_band": preload("res://fx/fx_fire_band.png"), "pillar_a": preload("res://fx/fx_pillar_a.png"),
	"charm": preload("res://fx/fx_charm.png"), "shards": preload("res://fx/fx_shards.png"),
	"drop": preload("res://fx/fx_drop.png"), "pool": preload("res://fx/fx_pool.png"),
	"cracks": preload("res://fx/fx_cracks.png"), "sigils": preload("res://fx/fx_sigils.png"),
	"ash_back": preload("res://fx/fx_ash_back.png"), "ash_front": preload("res://fx/fx_ash_front.png"),
	"salt_ring": preload("res://fx/fx_salt_ring.png"), "hand": preload("res://fx/fx_hand.png"),
}
const RiseShader := preload("res://rise.gdshader")
const SWEEP_R := 84.0            # the smear's radius in fx_sweep's frames (render_fx.py: the blade's point at 88 px)
const SWEEP_ARC := PI + 0.5      # the swing one strip of fx_sweep shows; Reaper turns it on round the rest
const HERO_LOOK := ["texture", "region_enabled", "region_rect", "offset", "centered", "flip_h", "hframes", "vframes", "frame", "scale"]
# Iron Skin's stone over the body (fx_stone: the stone, then its cracks alone) mapped on the hero's own frame, his
# feet at the stone's bottom edge; `lit` draws only the cracks, in `tint` (the power move's crimson).
const STONE_CODE := """shader_type canvas_item;
uniform sampler2D stone : source_color, filter_linear;
uniform float lit = 0.0;
uniform vec4 tint : source_color = vec4(1.0);
varying vec2 lp;
void vertex() { lp = VERTEX; }
void fragment() {
	float body = texture(TEXTURE, UV).a;
	vec2 q = clamp(vec2(lp.x / 128.0 + 0.5, lp.y / 120.0 + 1.0), vec2(0.004), vec2(0.996));
	vec4 s = texture(stone, vec2(q.x * 0.5, q.y));
	float c = texture(stone, vec2(0.5 + q.x * 0.5, q.y)).a;
	COLOR = lit > 0.5 ? vec4(tint.rgb, c * s.a * body * tint.a) : vec4(s.rgb, s.a * body);
}
"""
const FLAT := 2.0 / 3.0          # the floor's squash (a 96 x 64 tile)
const TX := 68.0                 # one tile's radius on screen, as the mock-ups measure it
# Colours (EFFECTS.md section 6): each class's body, its runes, and its power move one step further.
const GOLD := Color(1.0, 0.72, 0.32)
const GOLD_CORE := Color(1.0, 0.95, 0.82)
const FURY := Color(0.95, 0.24, 0.08)
const CRIMSON := Color(0.95, 0.14, 0.1)
const CRIMSON_CORE := Color(1.0, 0.82, 0.78)
const VIOLET := Color(0.62, 0.55, 0.98)      # Reaper's lightning
const EMBER := Color(1.0, 0.52, 0.16)
const EMBER_CORE := Color(1.0, 0.9, 0.6)
const GAS := Color(0.45, 0.58, 1.0)          # the Ashcaller's power move: blue at the flames' edge
const TEAL := Color(0.32, 0.86, 0.8)
const TEAL_CORE := Color(0.88, 1.0, 0.97)
const DEEP := Color(0.36, 0.44, 1.0)          # the Saltbinder's power move: deep-sea blue
const DUST := Color(0.74, 0.68, 0.58)   # pale: it is seen in the dark by the hero's light
const SALT := Color(0.92, 0.94, 0.94)
const WATER := Color(0.62, 0.78, 0.8)
const CARVED := Color(0.62, 0.48, 0.26, 0.4)

var game
var ground: Node2D
var glow: Node2D
var add_mat := CanvasItemMaterial.new()
var flash_look := "b"          # Flashfire and Wildfire: "a" the other session's draft 4, "b" this one's draft 5
var lights: Array = []           # {pos, r, s, col, t, life}
var buffs := {}                  # "iron"/"ash"/"brine" -> {node, power}
var rot_fx := {}                 # monster's sprite id -> emitter (Marsh Rot)
var made := 0                    # parts made so far (tools/tests/fx.gd)
var stone_shader: Shader


func setup(g) -> void:
	game = g
	add_mat.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
	ground = Node2D.new()
	game.add_child(ground)
	game.move_child(ground, game.actors.get_index())
	var layer := CanvasLayer.new()
	layer.layer = 2
	layer.follow_viewport_enabled = true
	game.add_child(layer)
	glow = Node2D.new()
	layer.add_child(glow)


# ---------------------------------------------------------------- small parts
func spr(tex: String, parent: Node, at: Vector2, col := Color.WHITE, additive := true) -> Sprite2D:
	made += 1
	var s := Sprite2D.new()
	s.texture = TEX[tex]
	s.position = at
	s.modulate = col
	if additive:
		s.material = add_mat
	parent.add_child(s)
	return s


func cell(tex: String, k: int, row: int, size := 64) -> Sprite2D:
	made += 1
	var s := Sprite2D.new()
	s.texture = TEX[tex]
	s.region_enabled = true
	s.region_rect = Rect2(k * size, row * size, size, size)
	return s


func flat(parent: Node, at: Vector2) -> Node2D:
	var n := Node2D.new()
	n.position = at
	n.scale = Vector2(1.0, FLAT)
	parent.add_child(n)
	return n


# Fade a node in, hold, fade out and free it.
func life(n: CanvasItem, t_in: float, hold: float, t_out: float, peak := 1.0) -> Tween:
	var a := n.modulate.a * peak
	n.modulate.a = 0.0
	var tw := n.create_tween()
	tw.tween_property(n, "modulate:a", a, maxf(0.01, t_in))
	tw.tween_interval(hold)
	tw.tween_property(n, "modulate:a", 0.0, maxf(0.01, t_out))
	tw.tween_callback(n.queue_free)
	return tw


func later(t: float, f: Callable) -> void:
	get_tree().create_timer(t, false).timeout.connect(f)


func light(pos: Vector2, r: float, s: float, col: Color, t: float) -> void:
	lights.append({"pos": pos, "r": r, "s": s, "col": col, "t": 0.0, "life": t})


func add_lights(add: Callable) -> void:
	for l: Dictionary in lights:
		add.call(l["pos"], l["r"], l["s"] * (1.0 - l["t"] / l["life"]), l["col"])
	if buffs.has("brine"):   # the drops of brine catch a faint cold light, so they read in the dark
		add.call(game.grid_to_screen(game.draw_grid) + Vector2(0, -40), 120.0, 0.45, TEAL)
	for m: Dictionary in game.monsters:   # Marsh Rot: a faint sickly glow on the rotting foe
		if rot_fx.has((m["spr"] as Object).get_instance_id()):
			add.call(world(m) + Vector2(0, -30), 90.0, 0.5, Color(0.5, 0.85, 0.3))


# A one-shot spray of particles (sparks, embers, grit, drops, salt).
func spray(parent: Node, at: Vector2, tex: String, n: int, o: Dictionary) -> CPUParticles2D:
	made += 1
	var p := CPUParticles2D.new()
	p.position = at
	p.texture = TEX[tex]
	p.amount = n
	p.one_shot = bool(o.get("one_shot", true))
	p.explosiveness = float(o.get("explode", 1.0))
	p.lifetime = float(o.get("life", 0.45))
	p.local_coords = bool(o.get("local", false))
	p.direction = o.get("dir", Vector2(0, -1))
	p.spread = float(o.get("spread", 180.0))
	p.initial_velocity_min = float(o.get("v0", 40.0))
	p.initial_velocity_max = float(o.get("v1", 140.0))
	p.gravity = o.get("gravity", Vector2(0, 120))
	p.damping_min = float(o.get("damp", 60.0))
	p.damping_max = float(o.get("damp", 60.0))
	p.scale_amount_min = float(o.get("s0", 0.12))
	p.scale_amount_max = float(o.get("s1", 0.3))
	p.emission_shape = CPUParticles2D.EMISSION_SHAPE_SPHERE
	p.emission_sphere_radius = float(o.get("radius", 4.0))
	if o.has("orbit"):
		p.orbit_velocity_min = float(o["orbit"])
		p.orbit_velocity_max = float(o["orbit"])
	var g := Gradient.new()
	var c: Color = o.get("col", Color.WHITE)
	g.set_color(0, c)
	g.set_color(1, Color(c, 0.0))
	p.color_ramp = g
	if o.has("frames"):   # a rendered strip: each particle shows one of its frames
		var mat := CanvasItemMaterial.new()
		mat.particles_animation = true
		mat.particles_anim_h_frames = int(o["frames"])
		mat.particles_anim_v_frames = int(o.get("vframes", 1))
		if bool(o.get("add", true)):
			mat.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
		p.material = mat
		p.anim_offset_max = 1.0
	elif bool(o.get("add", true)):
		p.material = add_mat
	p.particle_flag_align_y = bool(o.get("align", false))
	parent.add_child(p)
	p.emitting = true
	if p.one_shot:
		later(p.lifetime + 0.2, p.queue_free)
	return p


func sparks(at: Vector2, col: Color, n := 12, speed := 120.0) -> void:
	spray(glow, at, "spark", n, {"col": col, "v0": speed * 0.3, "v1": speed, "s0": 0.45, "s1": 0.8, "life": 0.4, "align": true})


# Grit and stone chips knocked loose (fx_grit: four rendered chips), falling among the actors.
func grit(at: Vector2, n: int, col := Color(0.86, 0.82, 0.76), dir := Vector2(0, -1), spread := 70.0) -> void:
	spray(game.actors, at, "grit", n, {"frames": 4, "add": false, "col": col, "v0": 40.0, "v1": 120.0, "dir": dir,
			"spread": spread, "gravity": Vector2(0, 340), "damp": 20.0, "s0": 0.55, "s1": 0.9, "life": 0.65})


func flash(at: Vector2, col: Color, size := 1.0, t := 0.22) -> void:
	var g := spr("glow", glow, at, col)
	g.scale = Vector2.ONE * 0.6 * size
	var tw := life(g, 0.03, 0.02, t)
	var g2 := spr("glow", glow, at, Color(1, 1, 1, 0.8))
	g2.scale = Vector2.ONE * 0.2 * size
	life(g2, 0.02, 0.02, t * 0.7)
	light(at + Vector2(0, 40), 220.0 * size, 1.2, col, t + 0.1)


func smoke_puff(at: Vector2, col: Color, size: float, t: float, drift := Vector2.ZERO, grow := 1.6) -> void:
	# a puff of dust (normal blend: it gives off no light), sorted among the actors by its foot
	var n := Node2D.new()
	n.position = at
	game.actors.add_child(n)
	var s := spr("dust", n, Vector2.ZERO, col, false)   # fx_dust: 8 frames billowing out, two variants (rows)
	s.hframes = 8
	s.vframes = 2
	var row := randi() % 2
	s.frame = row * 8
	s.centered = false
	s.offset = Vector2(-64, -104)
	s.scale = Vector2.ONE * size * 0.72
	var tw := n.create_tween().set_parallel(true)
	tw.tween_property(s, "scale", s.scale * (1.0 + (grow - 1.0) * 0.4), t).set_ease(Tween.EASE_OUT)
	tw.tween_property(s, "frame", row * 8 + 7, t)
	tw.tween_property(n, "position", at + drift, t).set_ease(Tween.EASE_OUT)
	life(s, 0.05, t * 0.3, t * 0.7)
	later(t + 0.1, n.queue_free)


# A ring of runes laid on the floor (the signature attacks; EFFECTS.md section 5). `angles` are
# top-down; `levels` per glyph: 0 carved only, up to 1 burning. Spells keep the circles.
func rune_ring(at: Vector2, set_: String, ro: float, angles: Array, levels: Array, col: Color, core: Color,
		circles: bool, hold: float, spin := 0.5, outer := false, glyph := 1.0) -> Node2D:
	var f := flat(ground, at)
	var turn := Node2D.new()
	f.add_child(turn)
	if circles:
		var c := spr("ring", turn, Vector2.ZERO, Color(col, 0.75))
		c.scale = Vector2.ONE * ro / 120.0
	for k in angles.size():
		var a: float = angles[k]
		var lv: float = levels[k]
		var pos := Vector2(cos(a), sin(a)) * ro * 0.667
		var sc := ro * 0.483 / 0.76 / 64.0 * glyph
		for row in ([0, 1] if lv > 0.0 else [1]):
			var g := cell(set_, k % 5, row)
			g.position = pos
			g.rotation = a + PI / 2.0
			g.scale = Vector2.ONE * sc
			if lv <= 0.0:
				g.modulate = CARVED
			elif row == 0:
				g.modulate = Color(col, lv)
				g.material = add_mat
			else:
				g.modulate = Color(core, 0.7 * clampf(lv * 2.0 - 1.0, 0.0, 1.0))
				g.material = add_mat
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
	life(f, 0.06, hold, 0.4)
	light(at, ro * 2.2, 0.5 + 0.12 * levels.reduce(func(a, b): return a + b, 0.0), col, hold + 0.4)
	return f


func top_angle(v: Vector2) -> float:   # a screen direction's angle on the floor, seen from above
	return atan2(v.y / FLAT, v.x)


func facing_vec() -> Vector2:
	var a := deg_to_rad(float(game.facing)) - PI / 2.0
	return Vector2(cos(a), sin(a) * FLAT)


func world(m: Dictionary) -> Vector2:
	return game.grid_to_screen(m["draw"])


# ---------------------------------------------------------------- the abilities
# Called by main.use_ability once the hits are known (before the rush moves the hero).
func cast(id: String, hits: Array, stacks: int, marked: bool, empowered: bool) -> void:
	var from: Vector2 = game.grid_to_screen(game.draw_grid)
	var lit := 5 if empowered else (stacks if marked else 0)
	match id:
		"cleave":
			cleave(from, hits, lit, empowered)
		"firebolt":
			spell_bolt(from, hits, lit, empowered, "firebolt")
		"salt_charm":
			spell_bolt(from, hits, lit, empowered, "salt_charm")
		"flashfire":
			flashfire(from, hits, empowered)
		"shoulder_rush":
			rush(from, hits, empowered)
		"bind_drowned":
			pass   # the Drowned Captain and his crew come up through rise() (crew.gd)
		"iron_skin", "ash_ward", "brine_mend":
			var kind := {"iron_skin": "iron", "ash_ward": "ash", "brine_mend": "brine"}[id] as String
			if buffs.has(kind) and buffs[kind]["node"] != null:   # recast: remade next frame with its new colour
				(buffs[kind]["node"] as Node).queue_free()
			buffs[kind] = {"node": null, "power": empowered}


# Cleave: a half-moon sweep in front, a half ring of Fury runes splashing on the floor; Reaper:
# the full turn, the ring closed, lightning gathering round him, then the thunder strike.
func cleave(from: Vector2, hits: Array, lit: int, emp: bool) -> void:
	var reap: bool = game.talents.reaper()
	var fv := facing_vec()
	if not hits.is_empty() and hits[0]["m"] is Dictionary:
		fv = world(hits[0]["m"]) - from
	var face := top_angle(fv)
	var arc_col := CRIMSON if emp else GOLD
	var chest := from + Vector2(0, -38)
	var f := flat(glow, chest)
	f.scale = Vector2(1.0, 0.6)
	var sw := spr("sweep", f, Vector2.ZERO, arc_col)   # fx_sweep: the blade's smear, 8 frames through SWEEP_ARC
	sw.hframes = 8
	var r := 150.0 if reap else 104.0
	sw.scale = Vector2.ONE * r / SWEEP_R
	var turn := TAU - 0.35 if reap else SWEEP_ARC
	sw.rotation = face - (turn - SWEEP_ARC) * 0.5
	var t_swing := 0.3 if reap else 0.16
	var tw := sw.create_tween().set_parallel(true)
	tw.tween_property(sw, "frame", 7, t_swing + 0.14)
	if reap:   # the full turn: the strip turns on round the rest of it
		tw.tween_property(sw, "rotation", face + (turn - SWEEP_ARC) * 0.5, t_swing + 0.14)
	life(sw, 0.02, t_swing + 0.06, 0.12)
	later(t_swing + 0.4, f.queue_free)
	light(from, 240.0, 0.9, arc_col, t_swing + 0.2)
	var rune_col := CRIMSON if emp else FURY
	var core := CRIMSON_CORE if emp else Color(1.0, 0.8, 0.5)
	if not reap:   # the half ring: four runes in front, set between the foes
		var angs := [face - 1.25, face - 0.42, face + 0.42, face + 1.25]
		var lv := []
		for k in 4:
			lv.append(1.0 if k < lit else 0.6)
		rune_ring(from, "fury", 131.0, angs, lv, rune_col, core, false, 0.35, 0.0, false, 1.5)
	else:
		var angs := []
		var lv := []
		for k in 5:
			angs.append(face + k * TAU / 5.0)
			lv.append(1.0 if k < lit else 0.35)
		rune_ring(from, "fury", 99.0, angs, lv, rune_col, core, false, 0.6, 0.6, emp, 1.4)
	for h: Dictionary in hits:
		var m: Dictionary = h["m"]
		var p := world(m) + Vector2(0, -50)
		later(t_swing * 0.5, func(): flash(p, GOLD_CORE if not emp else CRIMSON_CORE, 0.5, 0.18); sparks(p, arc_col, 10); grit(p + Vector2(0, 12), 8); smoke_puff(p + Vector2(0, 50), DUST, 0.45, 0.5))
	if reap:
		thunder(from, fv, hits, emp)


# Reaper's thunder strike: a column of lightning gathers through the turn, then a bolt falls where
# the blow lands, runs out through the floor as a cone and spikes up under every foe it reaches.
func thunder(from: Vector2, fv: Vector2, hits: Array, emp: bool) -> void:
	var col := CRIMSON if emp else VIOLET
	var core := Color(1.0, 0.88, 0.85) if emp else Color(1.0, 0.98, 1.0)
	var cg := Node2D.new()   # the column (fx_column: 8 frames), gathering round him through the turn
	cg.position = from
	glow.add_child(cg)
	for row in 2:
		var c := spr("column", cg, Vector2.ZERO, Color(col, 0.6) if row == 0 else Color(core, 0.8))
		c.hframes = 8
		c.vframes = 2
		c.frame = row * 8
		c.centered = false
		c.offset = Vector2(-48, -200)
		c.create_tween().tween_property(c, "frame", row * 8 + 7, 0.3)
	life(cg, 0.02, 0.27, 0.1)
	light(from + Vector2(0, -60), 160.0, 0.8, col, 0.4)
	var imp := from + fv.normalized() * 62.0
	later(0.32, func():
		bolt(imp, imp + Vector2(randf_range(-40, 40), -420.0), col, core, 0.3, 1.2)
		flash(imp + Vector2(0, -10), Color(col, 1.0), 1.6, 0.35)
		grit(imp, 10)
		var dir := top_angle(fv)
		for i in 6:   # the cone, crawling over the floor
			var a := dir + randf_range(-0.68, 0.68)
			var reach := TX * randf_range(2.6, 4.0)
			var tip := imp + Vector2(cos(a), sin(a) * FLAT) * reach
			bolt(imp, tip, col, core, 0.35, 1.3)
			var under := flat(ground, imp.lerp(tip, 0.5))   # its light on the floor along it
			var gl := spr("glow", under, Vector2.ZERO, Color(col, 0.45))
			gl.rotation = top_angle(tip - imp)
			gl.scale = Vector2(reach / 40.0, 0.7)
			life(under, 0.01, 0.12, 0.25)
			later(0.05, func(): sparks(tip, col, 5, 90.0))   # where it runs out, it spits sparks
		for h: Dictionary in hits:   # spikes from the ground under each foe struck
			var p := world(h["m"])
			later(randf_range(0.04, 0.14), func():
				spikes(p, col, core, 0.25)
				light(p, 150.0, 1.0, col, 0.35)))


# One bolt (fx_bolt: four shapes, a glow row over a core row), drawn up from `foot`, turned and stretched to reach
# `tip`; it jumps to another shape halfway, as lightning flickers.
func bolt(foot: Vector2, tip: Vector2, col: Color, core: Color, t: float, thin := 1.0) -> void:
	var d := tip - foot
	var n := Node2D.new()
	n.position = foot
	n.rotation = atan2(d.y, d.x) + PI / 2.0
	var stretch := d.length() / 432.0
	n.scale = Vector2(clampf(stretch * 1.5, 0.85, 1.0) * thin, stretch)
	glow.add_child(n)
	strip_flicker(n, "bolt", 4, Vector2(-40, -432), col, core, t)
	life(n, 0.01, t * 0.4, t * 0.6)


# Lightning spiking up from the floor under a foe (fx_spikes: six clusters of three jagged bolts).
func spikes(p: Vector2, col: Color, core: Color, t: float) -> void:
	var n := Node2D.new()
	n.position = p + Vector2(0, 2)
	glow.add_child(n)
	strip_flicker(n, "spikes", 6, Vector2(-32, -138), col, core, t)
	life(n, 0.01, t * 0.5, t * 0.5)


func strip_flicker(n: Node2D, tex: String, count: int, off: Vector2, col: Color, core: Color, t: float) -> void:
	var k := randi() % count
	var k2 := (k + 1 + randi() % (count - 1)) % count
	for row in 2:
		var b := spr(tex, n, Vector2.ZERO, Color(col, 0.85) if row == 0 else core)
		b.hframes = count
		b.vframes = 2
		b.frame = row * count + k
		b.centered = false
		b.offset = off
		var tw := b.create_tween()
		tw.tween_interval(t * 0.35)
		tw.tween_callback(func(): b.frame = row * count + k2)


# Firebolt and Salt Charm: the spell's ring under the caster lighting with kill power, a glow at
# the hand, the bolt or the thrown charm, a burst on the foe; the ring echoed under it when empowered.
func spell_bolt(from: Vector2, hits: Array, lit: int, emp: bool, id: String) -> void:
	if hits.is_empty() or not (hits[0]["m"] is Dictionary):
		return
	var fire := id == "firebolt"
	var col := (GAS if emp else EMBER) if fire else (DEEP if emp else TEAL)
	var core := EMBER_CORE if fire else (Color(0.94, 0.96, 1.0) if emp else TEAL_CORE)
	var set_ := "cinders" if fire else "tithe"
	var angs := []
	var lv := []
	for k in 5:
		angs.append(-PI / 2.0 + k * TAU / 5.0)
		lv.append(1.0 if k < lit else 0.0)
	if lit > 0 or emp or game.talents.rank("kindling" if fire else "sharp_salt") > 0:   # EFFECTS.md 4: no ring at rank 1
		rune_ring(from, set_, 92.0, angs, lv, col, core, true, 0.5, 0.5, emp)
	var tgt := world(hits[0]["m"])
	var hand := from + facing_vec() * 14.0 + Vector2(0, -60)
	var hg := spr("glow", glow, hand, col)
	hg.scale = Vector2.ONE * 0.5
	life(hg, 0.05, 0.08, 0.2)
	var aim := tgt + Vector2(0, -40)
	var t := clampf(hand.distance_to(aim) / (1400.0 if fire else 900.0), 0.12 if fire else 0.28, 0.32 if fire else 0.45)
	var ball := spr("fireball" if fire else "charm", glow, hand, Color.WHITE if fire else Color(core, 1.0))
	if fire:   # fx_fireball: 8 frames at real size, the heart 20 px under the middle, its flame streaming behind
		ball.hframes = 8
		ball.offset = Vector2(0, -20)
		ball.rotation = atan2(hand.x - aim.x, aim.y - hand.y)
	if not fire:   # the charm glints as it turns: a small star at its heart (it is the same white as the burst)
		var gl := spr("spark", ball, Vector2.ZERO, Color(1, 1, 1, 0.9))
		gl.scale = Vector2.ONE * 0.9
	var trail := spray(ball, Vector2.ZERO, "spark", 26 if fire else 34, {"one_shot": false, "explode": 0.0, "life": 0.35 if fire else 0.5,
			"v0": 5.0, "v1": 30.0, "gravity": Vector2(0, -20) if fire else Vector2(0, 30), "col": col, "s0": 0.15 if fire else 0.25,
			"s1": 0.35 if fire else 0.5})
	var tw := ball.create_tween()
	if fire:
		tw.tween_property(ball, "position", aim, t)
		tw.parallel().tween_property(ball, "frame", 7, t)
	else:   # the charm glints along an arc
		var arc := func(k: float) -> void:
			ball.position = hand.lerp(aim, k) + Vector2(0, -50.0 * sin(PI * k))
			ball.rotation = k * 9.0
		tw.tween_method(arc, 0.0, 1.0, t)
	tw.tween_callback(func():
		trail.emitting = false
		ball.texture = null
		later(0.4, ball.queue_free)
		for i in hits.size():
			impact(world(hits[i]["m"]) + Vector2(0, -40), fire, col, core, i == 0)   # Wildfire's splash: smaller
		if fire and game.talents.wildfire():
			wildfire(tgt)
		if emp:
			rune_ring(tgt, set_, 60.0, angs, [1.0, 1.0, 1.0, 1.0, 1.0], col, core, true, 0.35, -0.6, false))


func impact(p: Vector2, fire: bool, col: Color, core: Color, main_hit: bool) -> void:
	var s := 1.0 if main_hit else 0.6
	if fire:
		var b := spr("burst", glow, p, Color.WHITE if col == EMBER else Color(0.75, 0.8, 1.0))
		b.hframes = 8
		b.scale = Vector2.ONE * 0.35 * s
		var tw := b.create_tween().set_parallel(true)
		tw.tween_property(b, "scale", Vector2.ONE * 0.75 * s, 0.3).set_ease(Tween.EASE_OUT)
		tw.tween_property(b, "frame", 7, 0.35)
		life(b, 0.02, 0.1, 0.25)
	else:
		var sh := spr("shards", glow, p, Color(core, 1.0))
		sh.scale = Vector2.ONE * 0.3 * s
		sh.rotation = randf() * TAU
		sh.create_tween().tween_property(sh, "scale", Vector2.ONE * 0.75 * s, 0.25).set_ease(Tween.EASE_OUT)
		life(sh, 0.02, 0.05, 0.25)
	flash(p, col, 0.8 * s, 0.25)
	sparks(p, col, int(14 * s), 140.0)


func torch(parent: Node, at: Vector2, height: float, t: float, col := Color.WHITE) -> Sprite2D:
	# a short torch of fire rising from the ground, its foot at `at`
	var s := spr("torch", parent, at, col)
	var k := randf_range(0.75, 1.15)   # no two alike: size, lean and pace
	height *= k
	t *= randf_range(0.85, 1.15)
	s.rotation = randf_range(-0.14, 0.14)
	s.set_meta("k", k)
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
	life(s, 0.02, t * 0.5, t * 0.5)
	return s


func wildfire(tgt: Vector2) -> void:
	if flash_look == "a":
		wildfire_a(tgt)
		return
	var b := spr("burnt", ground, tgt, Color(1, 1, 1, 0.8), false)
	b.scale = Vector2(0.6, 0.6 * FLAT)
	life(b, 0.1, 1.2, 1.2)
	for k in 9:   # tongues of every size, scattered round and in, never a neat ring (T118 restart: "a stove")
		var a := (k + randf_range(-0.45, 0.45)) * TAU / 9.0
		var rr := TX * randf_range(0.3, 1.0)
		var near := 0.8 + 0.2 * sin(a)
		torch(glow, tgt + Vector2(cos(a), sin(a) * FLAT) * rr, randf_range(24.0, 58.0) * near, randf_range(0.5, 0.75))
	for k in 5:   # low, ragged licks between them
		var a := randf() * TAU
		torch(glow, tgt + Vector2(cos(a), sin(a) * FLAT) * TX * randf_range(0.2, 0.9), randf_range(12.0, 22.0), 0.45)
	light(tgt, 200.0, 1.0, EMBER, 0.8)


const WAVE_REACH := [0.2, 0.42, 0.6, 0.74, 0.85, 0.93, 0.98, 1.0, 1.02, 1.03]   # render_fx.py WAVE_LIFE: the crest per frame
const WAVE_RUN := 0.5     # the crest runs out over frames 0-6
const WAVE_DIE := 0.5     # and dies over 7-9


func wave_reach(t: float) -> float:   # the crest's reach (of R) after t seconds: fast, then slowing
	var u := clampf(t / WAVE_RUN, 0.0, 1.0)
	return 0.2 + 0.8 * (1.0 - (1.0 - u) * (1.0 - u))


func wave_time(d: float) -> float:    # when the crest reaches d (of R)
	return WAVE_RUN * (1.0 - sqrt(clampf(1.0 - (d - 0.2) / 0.8, 0.0, 1.0)))


# Flashfire: a straight, thick pillar falls from above the head and rolls out as a wave of fire,
# dying back behind its crest; a torch of fire rises under each foe it passes. The wave is one
# rendered strip (fx_wave, T118 restart): the crest's curtain, the band of flames behind it, embers.
func flashfire(from: Vector2, hits: Array, emp: bool) -> void:
	if flash_look == "a":
		flashfire_a(from, hits, emp)
		return
	var R := float(game.talents.flash_range())
	var top := 300.0 if emp else (235.0 if R >= 3.0 else 165.0)
	var w := 150.0 if emp else (136.0 if R >= 3.0 else 120.0)   # fx_pillar's frame: its fire ~1.5x the hero's width
	var edge := GAS if emp else EMBER
	var pil := spr("pillar", glow, Vector2(from.x - w * 0.5, from.y - top), Color.WHITE if not emp else Color(0.9, 0.93, 1.0))
	pil.centered = false
	pil.hframes = 4   # fx_pillar: four frames of its flame streaming down
	pil.scale = Vector2(w / 96.0, 0.0)
	pil.create_tween().tween_property(pil, "frame", 3, 0.64)
	var tw := pil.create_tween()
	tw.tween_property(pil, "scale", Vector2(w / 96.0, (top + 20.0) / 256.0), 0.14).set_ease(Tween.EASE_IN)
	tw.tween_interval(0.15)
	tw.tween_property(pil, "modulate:a", 0.0, 0.35)
	tw.tween_callback(pil.queue_free)
	light(from, R * TX * 1.3, 1.1, edge, 1.0)
	later(0.14, func():   # it lands
		flash(from + Vector2(0, -10), EMBER_CORE, 1.2, 0.3)
		var b := spr("burnt", ground, from, Color(1, 1, 1, 0.85), false)
		b.scale = Vector2(R * TX / 118.0, R * TX / 118.0 * FLAT) * 0.55
		life(b, 0.1, 1.4, 1.4)
		var full := R * TX / 112.0   # fx_wave's crest is 112 px out at full reach
		var waves: Array = [spr("wave", glow, from, Color(1, 1, 1, 0.9))]
		if emp:   # the power move's blue: only a thin edge outside the crest, as a gas flame
			waves.append(spr("wave", glow, from, Color(GAS, 0.32)))
		for i in waves.size():
			var wv: Sprite2D = waves[i]
			wv.centered = false
			wv.hframes = 5
			wv.vframes = 2
			wv.offset = Vector2(-144, -152)
			var grow := 1.0 if i == 0 else 1.045
			var run := func(t: float) -> void:   # the nearest frame, scaled to the crest's reach between frames
				var r := wave_reach(t)
				var k := 0
				for j in 7:
					if absf(WAVE_REACH[j] - r) < absf(WAVE_REACH[k] - r):
						k = j
				wv.frame = k
				wv.scale = Vector2.ONE * full * grow * r / WAVE_REACH[k]
			run.call(0.0)
			var wt := wv.create_tween()
			wt.tween_method(run, 0.0, WAVE_RUN, WAVE_RUN)
			wt.tween_property(wv, "frame", 9, WAVE_DIE)
			wt.parallel().tween_property(wv, "scale", Vector2.ONE * full * grow, 0.05)
			wt.parallel().tween_property(wv, "modulate:a", 0.0, WAVE_DIE).set_ease(Tween.EASE_IN).set_trans(Tween.TRANS_QUAD)
			wt.tween_callback(wv.queue_free)
		for k in 6:   # the floor lit warm as the crest passes
			var a := (k + randf_range(-0.2, 0.2)) * TAU / 6.0
			later(wave_time(0.7), func(): light(from + Vector2(cos(a), sin(a) * FLAT) * R * TX * 0.8, 110.0, 0.9, EMBER, 0.6))
		if emp:   # Cinders glyphs ride the crest in place of the orbs (dimmer, owner: T118 restart)
			for k in 5:
				var a := -PI / 2.0 + k * TAU / 5.0
				var g := cell("cinders", k, 0)
				g.material = add_mat
				g.modulate = Color(GAS, 0.55)
				g.scale = Vector2.ONE * 0.45
				glow.add_child(g)
				var ride_g := func(t: float) -> void:
					g.position = from + Vector2(cos(a), sin(a) * FLAT) * R * TX * wave_reach(t) + Vector2(0, -36)
				g.create_tween().tween_method(ride_g, 0.0, WAVE_RUN, WAVE_RUN)
				life(g, 0.05, 0.4, 0.3)
		for h: Dictionary in hits:   # the fire from the feet up, as the wave reaches each foe
			var p := world(h["m"])
			var d := clampf(from.distance_to(p) / (R * TX), 0.0, 1.0)
			later(wave_time(d), func(): torch(glow, p + Vector2(0, 6), 104.0, 0.6); light(p, 140.0, 0.9, EMBER, 0.6)))


# ---- Look A: the other T118 restart session's draft 4 (branch ccr-ad4d2e15-xlh253, commit f03c589), as it drew them
const A_WAVE_REACH := 3.5        # its fx_fire_band is rendered at the power move's reach, 3.5 tiles ...
const A_WAVE_STORED := 0.55      # ... at 0.55 of real size


func wildfire_a(tgt: Vector2) -> void:
	var b := spr("burnt", ground, tgt, Color(1, 1, 1, 0.8), false)
	b.scale = Vector2(0.6, 0.6 * FLAT)
	life(b, 0.1, 1.2, 1.2)
	var pn := flat(glow, tgt)   # a warm pool of light on the floor under the tongues
	var pool := spr("glow", pn, Vector2.ZERO, Color(EMBER, 0.35))
	pool.scale = Vector2.ONE * TX * 2.3 / 64.0
	life(pn, 0.08, 0.35, 0.5)
	for k in 18:   # small tongues round the target, ragged: no two at one distance, height or moment
		var a := (k + randf_range(-0.3, 0.3)) * TAU / 18.0
		var d := randf_range(0.72, 1.05)
		var near := 0.75 + 0.25 * sin(a)
		later(randf() * 0.1, func(): torch(glow, tgt + Vector2(cos(a), sin(a) * FLAT) * TX * d, randf_range(18.0, 30.0) * near, 0.6))
	light(tgt, 200.0, 1.0, EMBER, 0.8)


func flashfire_a(from: Vector2, hits: Array, emp: bool) -> void:
	var R := float(game.talents.flash_range())
	var top := 300.0 if emp else (235.0 if R >= 3.0 else 165.0)
	var w := 130.0 if emp else (112.0 if R >= 3.0 else 92.0)
	var edge := GAS if emp else EMBER
	var pil := spr("pillar_a", glow, Vector2(from.x - w * 0.5, from.y - top), Color.WHITE)
	pil.centered = false
	pil.hframes = 4
	pil.scale = Vector2(w / 64.0, 0.0)
	pil.create_tween().tween_property(pil, "frame", 3, 0.64)
	var tw := pil.create_tween()
	tw.tween_property(pil, "scale", Vector2(w / 64.0, (top + 20.0) / 256.0), 0.14).set_ease(Tween.EASE_IN)
	tw.tween_interval(0.15)
	tw.tween_property(pil, "modulate:a", 0.0, 0.35)
	tw.tween_callback(pil.queue_free)
	var halo := spr("glow", glow, from + Vector2(0, -top * 0.45), Color(edge, 0.45))
	halo.scale = Vector2(w * 2.6 / 64.0, (top + 40.0) / 64.0)
	life(halo, 0.12, 0.17, 0.35)
	light(from, 260.0, 1.4, EMBER, 0.9)
	later(0.14, func():
		flash(from + Vector2(0, -10), EMBER_CORE, 1.4, 0.35)
		var full := Vector2(R * TX / 118.0, R * TX / 118.0 * FLAT)
		var b := spr("burnt", ground, from, Color(1, 1, 1, 0.85), false)
		b.scale = full * 0.55
		life(b, 0.1, 1.4, 1.4)
		var k := (R / A_WAVE_REACH) / A_WAVE_STORED
		wave_sprite_a(from, k, Color.WHITE if not emp else Color(1.25, 1.2, 1.2))
		if emp:
			var rim := wave_sprite_a(from, k * 1.035, Color(GAS, 0.5))
			rim.z_index = -1
		light(from, maxf(260.0, R * TX * 2.0), 1.6, EMBER, 1.0)
		if emp:
			for j in 5:
				var a := -PI / 2.0 + j * TAU / 5.0
				var g := cell("cinders", j, 0)
				g.material = add_mat
				g.modulate = Color(0.85, 0.82, 1.0, 0.6)
				g.scale = Vector2.ONE * 0.45
				glow.add_child(g)
				var ride_g := func(q: float) -> void:
					g.position = from + Vector2(cos(a), sin(a) * FLAT) * R * TX * q + Vector2(0, -40)
				g.create_tween().tween_method(ride_g, 0.15, 1.0, 0.5)
				life(g, 0.05, 0.4, 0.3)
		for h: Dictionary in hits:
			var p := world(h["m"])
			var d := clampf(from.distance_to(p) / (R * TX), 0.0, 1.0)
			later(0.5 * d, func(): torch(glow, p + Vector2(0, 6), 104.0, 0.6); light(p, 140.0, 0.9, EMBER, 0.6)))


func wave_sprite_a(at: Vector2, k: float, col: Color) -> Sprite2D:
	# its fx_fire_band played through: 7 frames rolling out over 0.5 s, 3 dying back over 0.45 s
	var s := spr("fire_band", glow, at, col)
	s.hframes = 5
	s.vframes = 2
	s.offset = Vector2(0, -16)
	s.scale = Vector2.ONE * k
	var tw := s.create_tween()
	tw.tween_property(s, "frame", 6, 0.5)
	tw.tween_property(s, "frame", 9, 0.45)
	tw.tween_property(s, "modulate:a", 0.0, 0.15)
	tw.tween_callback(s.queue_free)
	return s


# Shoulder Rush (EFFECTS.md 5c, second pass): blurred afterimages, a dust wake, skid marks; a
# flash, sparks and dust on the hit. Battering Ram: a ring of dust rolls out a tile, the floor
# cracks, the foes beside struck. Power move: the cracks burn crimson, Fury glyphs seared in.
func rush(from: Vector2, hits: Array, emp: bool) -> void:
	if hits.is_empty() or not (hits[0]["m"] is Dictionary):
		return
	var m: Dictionary = hits[0]["m"]
	var tgt := world(m)
	var dir := (tgt - from).normalized()
	var land := tgt - dir * 60.0
	var hero: Sprite2D = game.hero
	for k in 3:   # afterimages: the stride copied along the path, fading (no tint, no glow)
		var q := 0.2 + 0.22 * k
		var ghost := Sprite2D.new()
		for prop in ["texture", "region_enabled", "region_rect", "offset", "centered", "flip_h", "hframes", "vframes", "frame"]:
			ghost.set(prop, hero.get(prop))
		ghost.position = from.lerp(land, q)
		ghost.modulate = Color(1, 1, 1, 0.16 + 0.08 * k)
		game.actors.add_child(ghost)
		life(ghost, 0.01, 0.05 + 0.03 * k, 0.3)
	for k in 6:   # the dust wake, kicked from his heels
		var q := k / 6.0
		later(0.025 * k, func(): smoke_puff(from.lerp(land, q) + Vector2(0, -2), DUST, 0.9 - 0.3 * q, 0.7, -dir * 10.0))
	grit(land + Vector2(0, -4), 10, Color(0.8, 0.76, 0.7), -dir + Vector2(0, -1), 50.0)
	var sk := flat(ground, land - dir * 40.0)   # two skid marks where he plants his feet (fx_skid, laid along +x)
	var skid := spr("skid", sk, Vector2.ZERO, Color.WHITE, false)
	skid.rotation = top_angle(dir)
	life(sk, 0.03, 1.0, 0.8)
	var ram: bool = game.talents.battering_ram()
	var col := CRIMSON if emp else GOLD
	later(0.15, func():   # the hit
		var hit := tgt + Vector2(-dir.x * 16.0, -54.0)
		flash(hit, GOLD_CORE if not emp else CRIMSON_CORE, 0.55 if not ram else 0.75, 0.22)
		sparks(hit, col, 16 if ram else 10, 150.0)
		grit(hit + Vector2(0, 30), 8 if ram else 5)
		smoke_puff(tgt + Vector2(0, -2), DUST, 0.7, 0.6, dir * 12.0)
		if ram:
			var cr := spr("cracks", ground, tgt, Color(1, 1, 1, 0.95), false)   # fx_cracks: the stone, then its glow
			cr.hframes = 2
			life(cr, 0.02, 1.2, 0.8)
			if emp:   # the cracks burn from inside; Fury glyphs seared into the floor
				var cg := spr("cracks", ground, tgt, Color(CRIMSON, 0.9))
				cg.hframes = 2
				cg.frame = 1
				life(cg, 0.05, 0.7, 0.8)
				var f := flat(ground, tgt)
				for k in 5:
					var a := -2.2 + k * 1.25
					var g := cell("fury", k, 0)
					g.position = Vector2(cos(a), sin(a)) * TX * 0.6
					g.rotation = a + PI / 2.0
					g.scale = Vector2.ONE * 0.9
					g.modulate = CRIMSON
					g.material = add_mat
					f.add_child(g)
				life(f, 0.05, 0.6, 0.8)
			for k in 14:   # the ring of dust rolling out over the floor
				var a := k * TAU / 14.0
				var off := Vector2(cos(a), sin(a) * FLAT) * TX
				smoke_puff(tgt + off * 0.35, DUST, 0.9, 0.55, off * 0.75, 1.3)
			for h: Dictionary in hits.slice(1):   # the foes beside it struck
				var p := world(h["m"])
				flash(p + Vector2(0, -48), Color(col, 1.0), 0.35, 0.2)
				sparks(p + Vector2(0, -46), col, 8)
		light(tgt, 160.0 if not ram else 220.0, 1.0, col, 0.5))


# The Drowned Captain and his crew (crew.gd; EFFECTS.md 5c's black water and 5d's raising): each comes up out
# of a pool of black water the size of a tile (the Captain's a little bigger), cut at the water line by
# rise.gdshader as he climbs, water running off him, foam at the line. Power move: the water deep blue, and
# round the Captain's a crust of white salt and Tithe glyphs in salt.
func rise(n: Dictionary, big: bool, emp: bool) -> void:
	var at: Vector2 = game.grid_to_screen(n["draw"])
	var size := 0.52 if big else 0.42
	var pool := spr("pool", ground, at, Color(0.86, 0.75, 1.6) if emp else Color.WHITE, false)
	pool.scale = Vector2.ONE * size * 0.4
	pool.create_tween().tween_property(pool, "scale", Vector2.ONE * size, 0.25).set_ease(Tween.EASE_OUT)
	life(pool, 0.05, 1.5 if big else 1.2, 0.7)
	var deep := spr("glow", ground, at, Color(DEEP if emp else TEAL, 0.25))
	deep.scale = Vector2(size * 1.6, size * 1.6 * FLAT)
	life(deep, 0.2, 1.1, 0.7)
	light(at, 140.0, 0.45, DEEP if emp else TEAL, 2.0)
	var body: Sprite2D = n["spr"]   # cut at the water line, climbing out as `sink` falls to 0
	var mat := ShaderMaterial.new()
	mat.shader = RiseShader
	var depth := 110.0 if big else 90.0
	mat.set_shader_parameter("sink", depth)
	body.material = mat
	var climb := func(v: float) -> void:
		mat.set_shader_parameter("sink", v)
	var tw := body.create_tween()
	tw.tween_interval(0.15)
	tw.tween_method(climb, depth, 0.0, 0.9 if big else 0.75).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_SINE)
	tw.tween_callback(func(): body.material = null)   # back to the plain sprite, so it batches again
	var water := Color(0.42, 0.52, 0.9, 0.75) if emp else Color(WATER, 0.75)
	for k in 3:   # water running off him as he climbs, falling back into the pool
		later(0.25 + 0.2 * k, func():
			spray(game.actors, at + Vector2(0, -40 - 14 * k), "drop", 10, {"col": water, "add": false, "explode": 0.3, "life": 0.7,
					"v0": 4.0, "v1": 22.0, "gravity": Vector2(0, 200), "radius": 10.0, "s0": 1.0, "s1": 1.4}))
	spray(game.actors, at + Vector2(0, 2), "glow", 26, {"col": Color(0.82, 0.88, 0.88, 0.85), "add": false, "life": 0.7,
			"v0": 8.0, "v1": 36.0, "dir": Vector2(0, -1), "spread": 90.0, "gravity": Vector2(0, 150), "radius": 14.0, "s0": 0.03, "s1": 0.05})
	if emp and big:
		var crust := spr("salt_ring", ground, at, SALT, false)
		crust.scale = Vector2.ONE * size * 1.3
		life(crust, 0.2, 1.3, 0.7)
		var f := flat(ground, at)
		for k in 3:
			var a := -2.35 + k * 1.25
			for row in [0, 1]:
				var g := cell("tithe", k + 1, row)
				g.position = Vector2(cos(a), sin(a)) * 66.0
				g.rotation = a + PI / 2.0
				g.scale = Vector2.ONE * 0.5
				if row == 0:
					g.modulate = Color(DEEP, 0.6)
					g.material = add_mat
				else:
					g.modulate = SALT
				f.add_child(g)
		life(f, 0.2, 1.3, 0.7)


# A crew member falls: he goes down in a splash of dark water and grave dust, bone chips scattering.
func sink(n: Dictionary) -> void:
	var at: Vector2 = game.grid_to_screen(n["draw"])
	smoke_puff(at, Color(0.5, 0.52, 0.48), 0.9, 0.8, Vector2(0, -6))
	spray(game.actors, at + Vector2(0, -30), "glow", 14, {"col": Color(0.86, 0.82, 0.72, 0.9), "add": false, "life": 0.6,
			"v0": 30.0, "v1": 90.0, "dir": Vector2(0, -1), "spread": 70.0, "gravity": Vector2(0, 300), "radius": 10.0, "s0": 0.03, "s1": 0.06})
	spray(game.actors, at + Vector2(0, -20), "drop", 10, {"col": Color(WATER, 0.7), "add": false, "life": 0.6,
			"v0": 20.0, "v1": 60.0, "dir": Vector2(0, -1), "spread": 80.0, "gravity": Vector2(0, 260), "radius": 8.0, "s0": 1.0, "s1": 1.3})


# Grasping Deep: pale bony hands reach out of small dark holes round the foe, a cold grey mist round its
# legs (the slow), at 75% opacity, no glow and no light (EFFECTS.md 5d, the owner: ghostly, no fluorescence).
func hands(m: Dictionary) -> void:
	var at := world(m)
	var n := Node2D.new()
	n.position = at + Vector2(0, 3)
	n.modulate.a = 0.75
	game.actors.add_child(n)
	for k in 3:
		var off := Vector2(randf_range(-22, 22), randf_range(-7, 9))
		var hole := spr("glow", n, off, Color(0.02, 0.02, 0.02, 0.9), false)
		hole.scale = Vector2(0.42, 0.42 * FLAT)
		var h := spr("hand", n, off + Vector2(0, -2), Color(1, 1, 1), false)
		h.centered = false
		h.offset = Vector2(-22, -43)
		h.flip_h = k % 2 == 1
		h.scale = Vector2(0.9, 0.05)
		h.create_tween().tween_property(h, "scale", Vector2(0.9, 0.9), 0.3).set_delay(0.06 * k).set_ease(Tween.EASE_OUT)
	for k in 3:
		smoke_puff(at + Vector2(randf_range(-16, 16), randf_range(-4, 4)), Color(0.62, 0.68, 0.7), 0.7, 1.0, Vector2(0, -8), 1.3)
	life(n, 0.05, 0.7, 0.4, 0.75)


# ---------------------------------------------------------------- every frame
func tick(delta: float) -> void:
	for l: Dictionary in lights:
		l["t"] += delta
	lights = lights.filter(func(l): return l["t"] < l["life"])
	var ab = game.abilities
	var hero_at: Vector2 = game.grid_to_screen(game.draw_grid)
	var state := {"iron": ab.skin_t, "ash": ab.ward_t, "brine": ab.mend_t}
	for kind: String in state:
		var left: float = state[kind]
		if left <= 0.0 or game.hero_dead:
			if buffs.has(kind):
				if buffs[kind]["node"] != null:
					(buffs[kind]["node"] as Node).queue_free()
				buffs.erase(kind)
			continue
		if not buffs.has(kind):
			buffs[kind] = {"node": null, "power": false}
		if buffs[kind]["node"] == null:
			buffs[kind]["node"] = make_buff(kind, bool(buffs[kind]["power"]))
		var b: Dictionary = buffs[kind]["node"].get_meta("parts")
		var flick := 1.0
		if left < 1.5:   # running out: the sigil flickers and dims
			flick = (0.35 + 0.65 * left / 1.5) * (0.6 + 0.4 * absf(sin(left * 18.0)))
		var bob := sin(Time.get_ticks_msec() / 1000.0 * 2.0) * 2.0
		var sg: Node2D = b["sigil"]
		sg.position = hero_at + Vector2(0, -128 + bob)
		sg.modulate.a = flick
		for key in ["front", "back", "body", "over"]:
			if b.has(key):
				var part: Node2D = b[key]
				part.position = hero_at + Vector2(0, 1 if key in ["front", "over"] else -1)
		for key in ["stone", "stone_glow"]:
			if b.has(key):
				var ghost: Sprite2D = b[key]
				for prop in HERO_LOOK:
					ghost.set(prop, game.hero.get(prop))
				ghost.global_position = game.hero.global_position + Vector2(0, 0.01)   # sorted just after him
				ghost.modulate.a = flick if key == "stone_glow" else 1.0
		if b.has("over"):   # Brine Mend: a drop every 0.09 s on the spiral up the body
			buffs[kind]["drop_t"] = float(buffs[kind].get("drop_t", 0.0)) - delta
			if buffs[kind]["drop_t"] <= 0.0:
				buffs[kind]["drop_t"] = 0.09
				brine_drop(b["over"], b["water"])
	for m: Dictionary in game.monsters:   # Marsh Rot: green rot drifting on the foe
		var key: int = (m["spr"] as Object).get_instance_id()
		var on: bool = m["alive"] and float(m.get("rot_t", 0.0)) > 0.0
		if on and not rot_fx.has(key):
			var holder := Node2D.new()   # at the foe's feet + a little, so the rot sorts in front of him
			holder.position = world(m) + Vector2(0, 6)
			game.actors.add_child(holder)
			spray(holder, Vector2(0, -34), "dust", 10, {"one_shot": false, "explode": 0.0, "life": 1.6, "add": false, "frames": 8, "vframes": 2,
					"col": Color(0.5, 0.78, 0.3, 0.6), "v0": 4.0, "v1": 12.0, "gravity": Vector2(0, -14), "radius": 16.0, "s0": 0.25, "s1": 0.45})
			rot_fx[key] = holder
		if rot_fx.has(key):
			var e: Node2D = rot_fx[key]
			if on:
				e.position = world(m) + Vector2(0, 6)
			else:
				(e.get_child(0) as CPUParticles2D).emitting = false
				later(1.7, e.queue_free)
				rot_fx.erase(key)


# One drop of brine on the spiral up the body: round and up from the feet, shrinking as it rises, dimmer on the
# body's far side (Brine Mend, EFFECTS.md 5b).
func brine_drop(parent: Node2D, col: Color) -> void:
	var d := spr("drop", parent, Vector2(0, -6), col, false)
	var a0 := randf() * TAU
	var spin := func(q: float) -> void:
		var a := a0 + q * TAU * 1.3
		var r := lerpf(24.0, 12.0, q)
		d.position = Vector2(cos(a) * r, -6.0 - q * 104.0 + sin(a) * r * 0.35)
		d.modulate.a = (0.95 if sin(a) > 0.0 else 0.35) * (1.0 - q * 0.5)
		d.scale = Vector2.ONE * lerpf(2.2, 1.0, q)
	d.create_tween().tween_method(spin, 0.0, 1.0, 1.5)
	later(1.55, d.queue_free)


# A self-buff's lasting parts: the sigil above the head (glowing), the body effect (physical).
func make_buff(kind: String, emp: bool) -> Node2D:
	var root := Node2D.new()
	glow.add_child(root)
	var parts := {}
	var rich: bool = {"iron": game.talents.unbroken(), "ash": game.talents.burning_ward(), "brine": game.talents.salt_circle()}[kind]
	var col: Color = {"iron": GOLD, "ash": EMBER, "brine": TEAL}[kind]
	if emp:
		col = {"iron": CRIMSON, "ash": Color(0.62, 0.74, 1.0), "brine": DEEP}[kind]
	var sig := Node2D.new()
	root.add_child(sig)
	var s := Sprite2D.new()
	s.texture = TEX["sigils"]
	s.region_enabled = true
	s.region_rect = Rect2(96 if rich else 0, {"iron": 0, "ash": 96, "brine": 192}[kind], 96, 96)
	s.modulate = col
	s.material = add_mat
	sig.add_child(s)
	spray(sig, Vector2(0, 20), "glow", 8, {"one_shot": false, "explode": 0.0, "life": 0.6, "v0": 10.0, "v1": 25.0, "dir": Vector2(0, 1),
			"spread": 10.0, "gravity": Vector2.ZERO, "col": Color(col, 0.6), "s0": 0.03, "s1": 0.05})
	parts["sigil"] = sig
	var body := Node2D.new()   # physical parts, among the actors
	game.actors.add_child(body)
	root.tree_exiting.connect(body.queue_free)
	parts["body"] = body
	match kind:
		"iron":   # pale cracked stone over the body, shedding grit and dust; Unbroken: healing motes rising
			var st := stone_ghost(false, Color.WHITE)
			game.actors.add_child(st)
			root.tree_exiting.connect(st.queue_free)
			parts["stone"] = st
			if emp:   # the power move: the cracks burn crimson
				var sg := stone_ghost(true, CRIMSON)
				glow.add_child(sg)
				parts["stone_glow"] = sg
			spray(body, Vector2(0, -50), "grit", 8, {"one_shot": false, "explode": 0.0, "life": 0.8, "add": false, "frames": 4,
					"radius": 16.0, "v0": 0.0, "v1": 10.0, "gravity": Vector2(0, 90), "col": Color(0.9, 0.88, 0.84), "s0": 0.35, "s1": 0.55})
			spray(body, Vector2(0, -24), "dust", 5, {"one_shot": false, "explode": 0.0, "life": 1.2, "add": false, "frames": 8,
					"vframes": 2, "radius": 14.0, "v0": 2.0, "v1": 8.0, "gravity": Vector2(0, 6), "col": Color(0.8, 0.76, 0.7, 0.75),
					"s0": 0.25, "s1": 0.4})
			if rich:
				spray(sig, Vector2(0, 128), "glow", 14, {"one_shot": false, "explode": 0.0, "life": 1.2, "radius": 18.0, "v0": 10.0,
						"v1": 30.0, "gravity": Vector2(0, -20), "col": Color(0.8, 0.9, 0.6, 0.7), "s0": 0.03, "s1": 0.05})
		"ash":   # silky strands of ash at the waist, the far half behind him; Burning Ward: embers
			var bk := Node2D.new()
			game.actors.add_child(bk)
			root.tree_exiting.connect(bk.queue_free)
			var bs := spr("ash_back", bk, Vector2(0, -44), Color(0.9, 0.88, 0.85, 0.9), false)   # rendered grey, lit by the sun
			var fr := Node2D.new()
			game.actors.add_child(fr)
			root.tree_exiting.connect(fr.queue_free)
			var fs := spr("ash_front", fr, Vector2(0, -46), Color(0.9, 0.88, 0.85, 0.9), false)
			for sp in [bs, fs]:
				var tw := (sp as Node).create_tween().set_loops()
				tw.tween_property(sp, "scale", Vector2(1.06, 0.94), 0.8).set_trans(Tween.TRANS_SINE)
				tw.tween_property(sp, "scale", Vector2(0.95, 1.05), 0.8).set_trans(Tween.TRANS_SINE)
			parts["back"] = bk
			parts["front"] = fr
			spray(fr, Vector2(0, -46), "glow", 8, {"one_shot": false, "explode": 0.0, "life": 1.0, "add": false, "radius": 30.0,
					"v0": 4.0, "v1": 12.0, "gravity": Vector2(0, -6), "col": Color(0.7, 0.68, 0.64, 0.7), "s0": 0.02, "s1": 0.04})
			if rich:
				spray(sig, Vector2(0, 82), "spark", 10, {"one_shot": false, "explode": 0.0, "life": 0.9, "radius": 34.0, "v0": 6.0,
						"v1": 20.0, "gravity": Vector2(0, -12), "col": col if emp else EMBER, "s0": 0.15, "s1": 0.3})
		"brine":   # drops of brine spiralling up the body; Salt Circle: plain white salt on the floor
			var over := Node2D.new()   # the drops pass in front of the body (dimmer on its far side)
			game.actors.add_child(over)
			root.tree_exiting.connect(over.queue_free)
			parts["over"] = over
			parts["water"] = Color(0.5, 0.62, 1.0) if emp else Color(0.8, 0.94, 1.0)
			if rich:
				var salt := Node2D.new()
				ground.add_child(salt)
				root.tree_exiting.connect(salt.queue_free)
				var sr := spr("salt_ring", salt, Vector2.ZERO, SALT, false)
				sr.scale = Vector2(0.85, 0.85)
				parts["front"] = salt
	root.set_meta("parts", parts)
	return root


func stone_ghost(lit: bool, tint: Color) -> Sprite2D:
	if stone_shader == null:
		stone_shader = Shader.new()
		stone_shader.code = STONE_CODE
	made += 1
	var g := Sprite2D.new()
	var mat := ShaderMaterial.new()
	mat.shader = stone_shader
	mat.set_shader_parameter("stone", TEX["stone"])
	mat.set_shader_parameter("lit", 1.0 if lit else 0.0)
	mat.set_shader_parameter("tint", tint)
	g.material = mat
	return g
