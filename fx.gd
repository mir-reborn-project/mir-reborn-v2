extends Node2D
# Strike and spell effects in motion (EFFECTS.md; the mock-ups in tools/mockups/effects_*.png).
# Made in main._ready as `fx` (fx.game = main). main.use_ability calls cast(); _process calls tick();
# update_lights calls add_lights(). Textures are the named slots in fx/: the Sellsword's and the Ashcaller's rendered
# in Blender (tools/render_fx.py, T117-T119: strips of frames, hframes), all three classes.
# Three layers: `ground` (flat on the floor, under the actors, lit by the world's light), the
# actors' own y-sorted node (dust, water, afterimages: physical, so lit), and `glow` (above the
# lighting pass, additive: runes, sparks, fire, lightning). Each glow throws a point light.

# T132: paths, not preloads: a strip loads the first time a cast uses it (tx), so only the hero's
# class's strips and the crew's ever take memory, never every class's on every map.
const TEX_PATH := {
	"glow": "res://fx/fx_glow.png", "spark": "res://fx/fx_spark.png",
	"dust": "res://fx/fx_dust.png", "grit": "res://fx/fx_grit.png",
	"bolt": "res://fx/fx_bolt.png", "column": "res://fx/fx_column.png",
	"spikes": "res://fx/fx_spikes.png", "stone": "res://fx/fx_stone.png",
	"skid": "res://fx/fx_skid.png",
	"fury": "res://fx/fx_runes_fury.png", "cinders": "res://fx/fx_runes_cinders.png",
	"tithe": "res://fx/fx_runes_tithe.png", "ring": "res://fx/fx_ring.png",
	"ring_outer": "res://fx/fx_ring_outer.png", "sweep": "res://fx/fx_sweep.png",
	"fireball": "res://fx/fx_fireball.png", "burst": "res://fx/fx_burst.png",
	"torch": "res://fx/fx_torch.png", "pillar": "res://fx/fx_pillar.png",
	"fire_band": "res://fx/fx_fire_band.png", "burnt": "res://fx/fx_burnt.png",
	"wildfire": "res://fx/fx_wildfire.png",
	"charm": "res://fx/fx_charm.png", "shards": "res://fx/fx_shards.png",
	"drop": "res://fx/fx_drop.png", "pool": "res://fx/fx_pool.png",
	"cracks": "res://fx/fx_cracks.png", "sigils": "res://fx/fx_sigils.png",
	"ash_back": "res://fx/fx_ash_back.png", "ash_front": "res://fx/fx_ash_front.png",
	"salt_ring": "res://fx/fx_salt_ring.png", "hand": "res://fx/fx_hand.png",
	"rot": "res://fx/fx_rot.png",
	"sunder": "res://fx/fx_sunder.png", "cleft": "res://fx/fx_cleft.png",
	"ash_burst": "res://fx/fx_ash_burst.png", "embers": "res://fx/fx_embers.png",
	"salt_glyph": "res://fx/fx_salt_glyph.png", "crust": "res://fx/fx_crust.png",
	"coats": "res://fx/fx_coats.png", "venom": "res://fx/fx_venom.png",
	"blood": "res://fx/fx_blood.png", "mote": "res://fx/fx_mote.png", "arc": "res://fx/fx_arc.png",
	"salt_wheel": "res://fx/fx_salt_wheel.png", "salt_burst": "res://fx/fx_salt_burst.png",
	"print_burnt": "res://fx/fx_print_burnt.png", "print_wet": "res://fx/fx_print_wet.png",
	"brine_thread": "res://fx/fx_brine_thread.png",
}
var tex_loaded := {}

func tx(id: String) -> Texture2D:
	if not tex_loaded.has(id):
		tex_loaded[id] = load(TEX_PATH[id])
	return tex_loaded[id]
const NOISE := preload("res://tiles/noise.png")
const RiseShader := preload("res://rise.gdshader")
const PowerShader := preload("res://power.gdshader")
# The power move's colour (T119b; EFFECTS.md section 6, tools/fx/emp.py RAMPS, AMOUNT and LIGHT): each class's element
# one step further, by the brightness of each light part: fire hotter (blue at its edges, orange body, white-gold heart),
# the blade bloodier, the sea deeper; the light it throws follows; the physical layer keeps its colours. emp.py's stops
# read the screen's summed brightness; one part here is dimmer, so fire's stops sit lower (only its faint edges go blue,
# its body stays orange) and the sea's run deeper and higher (its body blue, only the heart white); both at gain 1.0
# (their parts overlap thickly: 1.3 whited Flashfire out and paled the sea to lilac). A power part's own colour is
# the normal one where the ramp makes the power colour (fire): a blue input bleached its orange.
const POWER := {
	"fury": {"at": [0.0, 0.4, 0.8, 1.2, 2.2], "amount": 0.85, "gain": 1.3, "light": Color(1.0, 0.3, 0.24),
		"cols": [Vector3(0.55, 0.03, 0.03), Vector3(0.95, 0.15, 0.1), Vector3(1.0, 0.5, 0.42), Vector3(1.0, 0.9, 0.86), Vector3(1.0, 0.9, 0.86)]},
	"cinders": {"at": [0.0, 0.22, 0.42, 0.85, 1.35], "amount": 0.7, "gain": 1.0, "light": Color(1.0, 0.82, 0.8),
		"cols": [Vector3(0.28, 0.5, 1.0), Vector3(0.42, 0.55, 1.0), Vector3(1.0, 0.46, 0.16), Vector3(1.0, 0.64, 0.3), Vector3(1.0, 0.86, 0.62)]},
	"tithe": {"at": [0.0, 0.4, 0.85, 1.25, 1.6], "amount": 0.85, "gain": 1.0, "light": Color(0.5, 0.58, 1.0),
		"cols": [Vector3(0.1, 0.14, 0.55), Vector3(0.18, 0.3, 0.95), Vector3(0.4, 0.55, 1.0), Vector3(0.85, 0.92, 1.0), Vector3(0.96, 0.97, 1.0)]},
}
const POWER_OF := {"cleave": "fury", "shoulder_rush": "fury", "iron_skin": "fury", "firebolt": "cinders",
	"flashfire": "cinders", "ash_ward": "cinders", "salt_charm": "tithe", "brine_mend": "tithe", "bind_drowned": "tithe", "sunder": "fury", "cinder_step": "cinders", "bitter_mark": "tithe"}
const SWEEP_R := 84.0            # the smear's radius in fx_sweep's frames (render_fx.py: the blade's point at 88 px)
const SWEEP_ARC := PI + 0.5      # the swing one strip of fx_sweep shows; Reaper turns it on round the rest
const HERO_LOOK := ["texture", "region_enabled", "region_rect", "offset", "centered", "flip_h", "hframes", "vframes", "frame", "scale", "rotation"]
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
# T126: the new abilities' strips (tools/render_fx.py): fx_sunder's frame (176 px) holds the hero's foot and the point
# where the blade strikes the floor; fx_embers' (192 x 144) the patch's middle; fx_salt_glyph's cells are 96 px.
const SUNDER_FOOT := Vector2(56, 160)
const SUNDER_STRIKE := Vector2(103, 152)
const EMBER_MID := Vector2(96, 90)
const GLYPH_PX := 96
# Cinder Step: the hero's own frame crumbling into ash from the head down (cut 0 whole, 1 gone), its edge greyed.
const ASH_CODE := """shader_type canvas_item;
uniform sampler2D noise : filter_linear, repeat_enable;
uniform float cut = 0.0;
uniform vec4 ash : source_color = vec4(0.55, 0.53, 0.5, 1.0);
varying vec2 lp;
void vertex() { lp = VERTEX; }
void fragment() {
	vec4 c = texture(TEXTURE, UV);
	float h = clamp(-lp.y / 96.0, 0.0, 1.0);
	float v = (1.0 - h) * 0.62 + texture(noise, lp / 48.0).r * 0.38;
	float k = cut * 1.12 - 0.06;
	vec3 col = mix(c.rgb, ash.rgb, smoothstep(0.16, 0.0, v - k));
	COLOR = vec4(col, c.a * smoothstep(k - 0.04, k + 0.04, v));
}
"""
# Bitter Mark: fx_crust (salt grains and crystals) mapped on the foe's own frame as Iron Skin's stone is, up to
# `rise` px above his feet, its top edge ragged where the crust is thin.
const CRUST_CODE := """shader_type canvas_item;
uniform sampler2D crust : source_color, filter_linear, repeat_enable;
uniform float rise = 0.0;
varying vec2 lp;
void vertex() { lp = VERTEX; }
void fragment() {
	float body = texture(TEXTURE, UV).a;
	vec4 s = texture(crust, vec2(lp.x / 128.0 + 0.5, lp.y / 128.0));
	float edge = rise + lp.y + 14.0 * (s.a - 0.5);
	COLOR = vec4(s.rgb, s.a * body * smoothstep(0.0, 6.0, edge));
}
"""
# T127: a status's coat (fx_coats: four cells of 128 px, row 0 the solid, row 1 its light) mapped over the foe's own
# frame, his feet at the cell's bottom edge; `amount` fades it in and out (and pulses the light). %s: the blend.
const COAT_CODE := """shader_type canvas_item;
%s
uniform sampler2D coat : source_color, filter_linear;
uniform float cell = 0.0;
uniform float lit = 0.0;
uniform float amount = 1.0;
uniform vec2 foot = vec2(0.0);   // the frame's foot (bottom middle) in the sprite's own px: monsters' frames are centred
uniform vec4 tint : source_color = vec4(1.0);   // bleed wears the ooze's wet film in blood
varying vec2 lp;
void vertex() { lp = VERTEX; }
void fragment() {
	float body = texture(TEXTURE, UV).a;
	vec2 q = clamp(vec2((lp.x - foot.x) / 128.0 + 0.5, (lp.y - foot.y) / 128.0 + 1.0), vec2(0.004), vec2(0.996));
	vec4 s = texture(coat, vec2((cell + q.x) * 0.25, (q.y + lit) * 0.5));
	COLOR = vec4(s.rgb * tint.rgb, s.a * body * amount * tint.a);
}
"""
# The frozen shell: Iron Skin's stone ghost with ice (fx_coats' fourth cell) over all of him, given thickness by his
# own outline: the frame's alpha gradient is the shell's slope, lit from the sun's side (upper left) and shadowed on
# the other, thicker and paler at the edge; the light pass its cracks and the edge that faces the sun.
const ICE_CODE := """shader_type canvas_item;
%s
uniform sampler2D coat : source_color, filter_linear;
uniform float cell = 3.0;
uniform float lit = 0.0;
uniform float amount = 1.0;
uniform float rime = 0.0;   // 1: chill's rime, frost on the rims that face up and the cell's needles faint over him
uniform vec2 foot = vec2(0.0);
uniform vec4 tint : source_color = vec4(1.0);
varying vec2 lp;
void vertex() { lp = VERTEX; }
void fragment() {
	float body = texture(TEXTURE, UV).a;
	vec2 px = TEXTURE_PIXEL_SIZE * 3.0;
	vec2 n = -vec2(texture(TEXTURE, UV + vec2(px.x, 0.0)).a - texture(TEXTURE, UV - vec2(px.x, 0.0)).a,
		texture(TEXTURE, UV + vec2(0.0, px.y)).a - texture(TEXTURE, UV - vec2(0.0, px.y)).a);
	float edge = clamp(length(n), 0.0, 1.0);
	float sun = dot(n / max(length(n), 1e-4), vec2(-0.7071, -0.7071)) * edge;
	float side = clamp(-(lp.x - foot.x) / 50.0, -1.0, 1.0);
	vec2 q = clamp(vec2((lp.x - foot.x) / 128.0 + 0.5, (lp.y - foot.y) / 128.0 + 1.0), vec2(0.004), vec2(0.996));
	vec4 s = texture(coat, vec2((cell + q.x) * 0.25, (q.y + lit) * 0.5));
	float up = clamp(-n.y / max(length(n), 1e-4), 0.0, 1.0) * edge;
	if (rime > 0.5) {
		float frost = clamp(min(s.a, 0.5) * 0.6 + up * 0.9 + edge * 0.25, 0.0, 1.0);
		if (lit > 0.5) {
			COLOR = vec4(vec3(0.8, 0.9, 1.0), clamp(up * 0.35 + max(sun, 0.0) * 0.3, 0.0, 1.0) * body * amount);
		} else {
			COLOR = vec4(vec3(0.76, 0.85, 0.94) * (1.0 + 0.3 * sun), frost * 0.85 * body * amount);
		}
	} else if (lit > 0.5) {
		COLOR = vec4(s.rgb, clamp(0.1 + s.a * 0.35 + max(sun, 0.0) * 0.6, 0.0, 1.0) * body * amount);   // a glaze, the lit rim
	} else {
		vec3 c = mix(s.rgb, vec3(0.6, 0.76, 0.9), 0.4);
		c *= 1.0 + 0.55 * sun + 0.18 * side;
		c = mix(c, vec3(0.9, 0.96, 1.0), edge * 0.5);
		COLOR = vec4(c, (0.6 + 0.35 * edge) * max(s.a, 0.6) * body * amount);   // he shows through the ice
	}
}
"""
# T159: the ready aura, a ghost of the hero's frame (additive, in `glow`): a thin rim inside his outline and a fainter
# halo outside it, from the alpha of neighbouring texels (the frames are 1x, so a texel is a game px; vec4 taps, no
# arrays: phone WebGL), its colour the class's ramp read at `heat_in` on the rim and `heat_out` in the halo. `style`:
# 0 Fury's flicker, 1 Cinders' licking flame, 2 Tithe's tide and salt glitter. The quad grows by PAD round the frame.
const AURA_CODE := """shader_type canvas_item;
render_mode blend_add;
uniform sampler2D noise : filter_linear, repeat_enable;
uniform vec4 frame_uv = vec4(0.0, 0.0, 1.0, 1.0);   // the frame's corners in the sheet: x0, y0, x1, y1
uniform float pad = 9.0;
uniform float style = 0.0;
uniform float amount = 0.35;
uniform float time = 0.0;
uniform float heat_in = 0.6;
uniform float heat_out = 0.3;
uniform vec4 at = vec4(0.0, 0.32, 0.58, 0.95);
uniform float at5 = 1.35;
uniform vec3 c0 = vec3(0.0);
uniform vec3 c1 = vec3(0.0);
uniform vec3 c2 = vec3(0.0);
uniform vec3 c3 = vec3(0.0);
uniform vec3 c4 = vec3(0.0);
varying vec2 lp;
void vertex() {
	vec2 s = sign(UV - (frame_uv.xy + frame_uv.zw) * 0.5);
	VERTEX += s * pad;
	UV += s * pad * TEXTURE_PIXEL_SIZE;
	lp = VERTEX;
}
vec3 ramp(float i) {
	vec3 c = c0;
	c = mix(c, c1, clamp((i - at.x) / max(at.y - at.x, 1e-4), 0.0, 1.0));
	c = mix(c, c2, clamp((i - at.y) / max(at.z - at.y, 1e-4), 0.0, 1.0));
	c = mix(c, c3, clamp((i - at.z) / max(at.w - at.z, 1e-4), 0.0, 1.0));
	c = mix(c, c4, clamp((i - at.w) / max(at5 - at.w, 1e-4), 0.0, 1.0));
	return c;
}
float body(sampler2D tex, vec2 uv) {   // the frame's alpha, nothing outside it (the sheet's next frame)
	vec2 inside = step(frame_uv.xy, uv) * step(uv, frame_uv.zw);
	return texture(tex, uv).a * inside.x * inside.y;
}
vec4 cross_taps(sampler2D tex, vec2 uv, vec2 d) {
	return vec4(body(tex, uv + vec2(d.x, 0.0)), body(tex, uv - vec2(d.x, 0.0)),
		body(tex, uv + vec2(0.0, d.y)), body(tex, uv - vec2(0.0, d.y)));
}
float most(vec4 v) { return max(max(v.x, v.y), max(v.z, v.w)); }
void fragment() {
	vec2 px = TEXTURE_PIXEL_SIZE;
	float a = body(TEXTURE, UV);
	vec4 near = cross_taps(TEXTURE, UV, px * 2.0);
	float rim = a * (1.0 - min(min(near.x, near.y), min(near.z, near.w)));
	vec4 diag = vec4(body(TEXTURE, UV + px * 2.5), body(TEXTURE, UV - px * 2.5),
		body(TEXTURE, UV + px * vec2(2.5, -2.5)), body(TEXTURE, UV + px * vec2(-2.5, 2.5)));
	float halo = (1.0 - a) * (0.55 * max(most(near), most(diag)) + 0.35 * most(cross_taps(TEXTURE, UV, px * 4.0)));
	float k = 1.0;
	float spark = 0.0;
	if (style < 0.5) {          // Fury: steady, a quick irregular flicker like a live current
		float n = texture(noise, vec2(floor(time * 16.0) * 0.137, lp.y / 90.0)).r;
		k = 0.8 + 0.8 * smoothstep(0.55, 0.8, n);
	} else if (style < 1.5) {   // Cinders: the rim licks upward, past the halo
		float n = texture(noise, vec2(lp.x / 40.0, lp.y / 56.0 + time * 0.55)).r;
		float lick = smoothstep(0.35, 0.75, n);
		float tongue = (1.0 - a) * body(TEXTURE, UV + vec2(0.0, px.y * (2.0 + 6.0 * lick))) * lick;
		halo = max(halo, tongue * 0.8);
		k = 0.7 + 0.6 * lick;
	} else {                    // Tithe: a slow tide drifting down, salt light glittering in it
		float n = texture(noise, vec2(lp.x / 90.0, lp.y / 80.0 - time * 0.22)).r;
		k = 0.55 + 0.9 * smoothstep(0.3, 0.7, n);
		vec2 g = mod(floor((lp - vec2(0.0, time * 5.0)) / 2.0), 61.0);
		float h = fract(sin(dot(g, vec2(12.9898, 78.233)) + floor(time * 4.0 + g.x * 0.31) * 1.7) * 437.585);
		spark = step(0.93, h) * rim;
	}
	float shape = clamp(rim + halo * 0.7, 0.0, 1.0);
	float heat = mix(heat_out, heat_in, rim);
	vec3 col = mix(ramp(heat), vec3(0.9, 0.96, 1.0), spark);
	COLOR = vec4(col, clamp(shape * k * amount + spark * amount * 1.6, 0.0, 1.0));
}
"""
const AURA_STYLE := {"fury": 0.0, "cinders": 1.0, "tithe": 2.0}
const AURA_HEAT := {"fury": Vector2(0.55, 0.3), "cinders": Vector2(0.85, 0.28), "tithe": Vector2(0.8, 0.45)}   # rim, halo
const AURA_SPARK := {"fury": CRIMSON, "cinders": EMBER, "tithe": DEEP}   # the flare's colour, before the ramp
const AURA_PERIOD := 1.6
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
const BRONZE := Color(0.9, 0.74, 0.5)        # Sunder's smear: the blade's dull bronze, not Cleave's gold
const DUST := Color(0.74, 0.68, 0.58)   # pale: it is seen in the dark by the hero's light
const SALT := Color(0.92, 0.94, 0.94)
const WATER := Color(0.62, 0.78, 0.8)
const CARVED := Color(0.62, 0.48, 0.26, 0.4)

var game
var ground: Node2D
var glow: Node2D
var add_mat := CanvasItemMaterial.new()
var power := ""                   # while an empowered cast makes its parts: its class's ramp (POWER), else ""
var again := 0                    # T141: second strikes' hit marks made in the power colour (tools/tests/fx.gd)
var power_mats := {}              # ramp -> its ShaderMaterial (power.gdshader), one a class so its parts batch
var lights: Array = []           # {pos, r, s, col, t, life}
var buffs := {}                  # "iron"/"ash"/"brine" -> {node, power}
var rot_fx := {}                 # monster's sprite id -> emitter (Marsh Rot)
var made := 0                    # parts made so far (tools/tests/fx.gd)
const FAINT := 0.6               # T202: what one of the party casts is this much of the hero's, light and all
const FAINT_FIRE := 0.35         # and the Ashcaller's Flashfire again (2027-01-01, the Lookout: the brightest thing on the screen, the Captain and the foes white behind it)
const FAINT_GLOW := 0.42         # and its added light a little less: laid over itself it goes past white, and at 0.6 a pillar of fire was as bright as his
var front: Node2D                # where the physical parts go: the actors' own node
var own: Array = []              # the hero's ground, glow and front; and the party's: a fainter node inside each, made at their first cast
var faint: Array = []
var by = null:                   # T202: who casts while the parts are made: null the hero, else one of the party (an NPC of npcs.gd)
	set(n):
		by = n
		if n != null and (faint.is_empty() or not is_instance_valid(faint[2])):
			_faint_layers()
		var to: Array = own if n == null else faint
		ground = to[0]
		glow = to[1]
		front = to[2]
var stone_shader: Shader
var ash_shader: Shader
var crust_shader: Shader
var marks: Array = []            # Bitter Mark: {m, node (the glyph), ghost (the crust), t, life}
var statuses := {}               # T127: a foe's sprite id -> status kind -> {a (shown), solid, lit, low, high}
var coat_shaders := {}
var ward: Node2D                  # Hagstone's sigil over the hero while the barrier holds
var mote_live := 0
var aura_shader: Shader
var aura := {}                   # T159: {ghost, power, k (presence), t, next (the class's motion), a (shown alpha)}
var trail := {}                  # T160: the walk since the power move was ready (new_trail), {} while it is not
var prints: Array = []           # T160: the prints on the floor, oldest first: [body, light], a node each
var arcs: Array = []             # and the arcs or threads
var trail_dark: Node2D           # the trail's soot, brine and salt, under every other effect on the floor ...
var trail_lit: Node2D            # ... and its light over them: a layer each, so ten prints draw as two batches
var trail_laid := 0              # prints and strikes laid so far (tools/tests/power.gd)


func setup(g) -> void:
	game = g
	add_mat.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
	for key: String in POWER:
		var pm := ShaderMaterial.new()
		pm.shader = PowerShader
		var at: Array = POWER[key]["at"]
		pm.set_shader_parameter("at", Vector4(at[0], at[1], at[2], at[3]))
		pm.set_shader_parameter("at5", at[4])
		for k in 5:
			pm.set_shader_parameter("c%d" % k, POWER[key]["cols"][k])
		pm.set_shader_parameter("amount", POWER[key]["amount"])
		pm.set_shader_parameter("gain", POWER[key]["gain"])   # fire's parts overlap thickly: 1.0 keeps its body orange
		power_mats[key] = pm
	ground = Node2D.new()
	game.add_child(ground)
	game.move_child(ground, game.actors.get_index())
	trail_dark = Node2D.new()
	trail_lit = Node2D.new()
	for n: Node2D in [trail_dark, trail_lit]:
		game.add_child(n)
		game.move_child(n, ground.get_index())
	var layer := CanvasLayer.new()
	layer.layer = 2
	layer.follow_viewport_enabled = true
	game.add_child(layer)
	glow = Node2D.new()
	layer.add_child(glow)
	front = game.actors
	own = [ground, glow, front]


# T202: the party's three layers, each inside the hero's.
func _faint_layers() -> void:
	faint.clear()
	for over: Node2D in own:
		var n := Node2D.new()
		n.modulate.a = FAINT if over != own[1] else FAINT_GLOW
		n.y_sort_enabled = over == game.actors      # its children sort among the actors
		over.add_child(n)
		faint.append(n)


# Where the one who casts stands, what he has learned (the party next to nothing: data/party.gd TALENTS), and his sprite.
func caster_at() -> Vector2:
	return game.grid_to_screen(by["draw"] if by != null else game.draw_grid)


func learned():
	return game.party.fight.learned(by) if by != null else game.talents


func body() -> Sprite2D:
	return by["spr"] if by != null else game.hero


# ---------------------------------------------------------------- small parts
func spr(tex: String, parent: Node, at: Vector2, col := Color.WHITE, additive := true) -> Sprite2D:
	made += 1
	var s := Sprite2D.new()
	s.texture = tx(tex)
	s.position = at
	s.modulate = col
	if additive:
		s.material = addm()
	parent.add_child(s)
	return s


func cell(tex: String, k: int, row: int, size := 64) -> Sprite2D:
	made += 1
	var s := Sprite2D.new()
	s.texture = tx(tex)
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


# The material for a light part: the power move's while an empowered cast makes its parts (T119b).
func addm() -> Material:
	return power_mats[power] if power != "" else add_mat


# A callback made now and run later makes its parts as the cast that made it does (its power colour or none, the hero's or fainter).
func keep(f: Callable) -> Callable:
	var p := power
	var whose = by
	return func() -> void:
		if not f.is_valid():   # its node already freed (a timer's own connection would have dropped it)
			return
		var was := power
		var who = by
		power = p
		by = whose
		f.call()
		power = was
		by = who


func later(t: float, f: Callable) -> void:
	get_tree().create_timer(t, false).timeout.connect(keep(f))


func light(pos: Vector2, r: float, s: float, col: Color, t: float) -> void:
	if power != "":   # the light follows the power move's colour
		col = col.lerp(POWER[power]["light"], 0.8)
	lights.append({"pos": pos, "r": r, "s": s if by == null else s * FAINT, "col": col, "t": 0.0, "life": t})


func add_lights(add: Callable) -> void:
	for l: Dictionary in lights:
		add.call(l["pos"], l["r"], l["s"] * (1.0 - l["t"] / l["life"]), l["col"])
	if not aura.is_empty() and (aura["ghost"] as Sprite2D).visible:   # T159: a faint light at his feet, on a dark floor
		add.call(game.grid_to_screen(game.draw_grid) + Vector2(0, -6), 90.0, 0.55 * float(aura["a"]), POWER[aura["power"]]["light"])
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
	p.texture = tx(tex)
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
		p.material = addm()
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
	spray(front, at, "grit", n, {"frames": 4, "add": false, "col": col, "v0": 40.0, "v1": 120.0, "dir": dir,
			"spread": spread, "gravity": Vector2(0, 340), "damp": 20.0, "s0": 0.55, "s1": 0.9, "life": 0.65})


func flash(at: Vector2, col: Color, size := 1.0, t := 0.22, hold := 0.02) -> void:
	var g := spr("glow", glow, at, col)
	g.scale = Vector2.ONE * 0.6 * size
	var tw := life(g, 0.03, hold, t)
	var g2 := spr("glow", glow, at, Color(1, 1, 1, 0.8))
	g2.scale = Vector2.ONE * 0.2 * size
	life(g2, 0.02, hold, t * 0.7)
	light(at + Vector2(0, 40), 220.0 * size, 1.2, col, hold + t + 0.1)


func smoke_puff(at: Vector2, col: Color, size: float, t: float, drift := Vector2.ZERO, grow := 1.6, into: Node2D = null) -> void:
	# a puff of dust (normal blend: it gives off no light), sorted among the actors by its foot
	var n := Node2D.new()
	n.position = at
	(front if into == null else into).add_child(n)      # (into: one of several that are drawn together)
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
		circles: bool, hold: float, spin := 0.5, outer := false, glyph := 1.0, turn_t := -1.0) -> Node2D:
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
				g.material = addm()
			else:
				g.modulate = Color(core, 0.7 * clampf(lv * 2.0 - 1.0, 0.0, 1.0))
				g.material = addm()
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
	tw.tween_property(turn, "rotation", spin, turn_t if turn_t > 0.0 else hold + 0.5)   # T152: a spin turns in turn_t
	life(f, 0.06, hold, 0.4)
	light(at, ro * 2.2, 0.5 + 0.12 * levels.reduce(func(a, b): return a + b, 0.0), col, hold + 0.4)
	return f


func top_angle(v: Vector2) -> float:   # a screen direction's angle on the floor, seen from above
	return atan2(v.y / FLAT, v.x)


func facing_vec() -> Vector2:
	var a := deg_to_rad(float(by["face"] if by != null else game.facing)) - PI / 2.0
	return Vector2(cos(a), sin(a) * FLAT)


func world(m: Dictionary) -> Vector2:
	return game.grid_to_screen(m["draw"])


# ---------------------------------------------------------------- the abilities
# When each effect reaches its foe (owner, 2026-12-25; feel.md), s from the cast: written on the hits as "at"; main.gd's
# land_blow strikes the foe then, and the effects below use the same numbers.
const BLADE_T := 5.0 / 30.0      # main.gd's BLOW_FRAME at ATTACK_FPS: the swing's blade gets there
const SUNDER_T := 0.2            # fx_sunder strikes the floor at its frame 4
const PILLAR_T := 0.14           # Flashfire's pillar is down, its wave sets off ...
const WAVE_T := 0.38             # ... and is at the ring's edge this much later, slowing (measured on fx_fire_band's frames)

func arrivals(id: String, from: Vector2, hits: Array, emp: bool) -> void:
	var first := 0.0
	var aim := Vector2.ZERO
	for i in hits.size():
		var h: Dictionary = hits[i]
		if not (h["m"] is Dictionary):
			continue
		var at := world(h["m"])
		match id:
			"cleave", "shoulder_rush":
				h["at"] = BLADE_T
			"sunder":
				h["at"] = SUNDER_T
			"flashfire":
				h["at"] = PILLAR_T + wave_time(from, at)
			"firebolt", "salt_charm":
				var fire := id == "firebolt"
				if emp and spins(id):
					h["at"] = spin_at(from, hits, i) + leap_time(from + spin_rim(from, at, spin_at(from, hits, i)), at + CHEST, false)
				elif i == 0:
					aim = at + CHEST
					first = flight_time(hand_at(from), aim, fire)
					h["at"] = first
				elif bool(h.get("leap", false)) or not fire:   # Leaping Flame, Salt Shards: on from the first foe
					h["at"] = first + leap_time(aim, at + CHEST, fire)
				else:   # Wildfire's splash
					h["at"] = first


const CHEST := Vector2(0, -40)
func hand_at(from: Vector2) -> Vector2:
	return from + facing_vec() * 14.0 + Vector2(0, -60)


func flight_time(a: Vector2, b: Vector2, fire: bool) -> float:
	return clampf(a.distance_to(b) / (1400.0 if fire else 900.0), 0.12 if fire else 0.28, 0.32 if fire else 0.45)


func leap_time(a: Vector2, b: Vector2, fire: bool) -> float:
	return clampf(a.distance_to(b) / (900.0 if fire else 700.0), 0.12, 0.3)


func wave_time(from: Vector2, p: Vector2) -> float:   # Flashfire's wave: from the pillar's landing to the place `p`
	return WAVE_T * pow(clampf(from.distance_to(p) / (float(learned().flash_range()) * TX), 0.0, 1.0), 2.2)


func spins(id: String) -> bool:   # T152: Salt Charm's power move is flung round in a spin
	return id == "salt_charm" and bool(game.skills.Data.find(id).get("power", {}).get("spin", false))


# Called by main.use_ability once the hits are known (before the rush moves the hero).
func cast(id: String, hits: Array, stacks: int, marked: bool, empowered: bool) -> void:
	var from := caster_at()
	arrivals(id, from, hits, empowered)
	var lit := 5 if empowered else (stacks if marked else 0)
	power = POWER_OF.get(id, "") if empowered else ""   # every light part this cast makes takes its class's ramp
	match id:
		"cleave":
			cleave(from, hits, lit, empowered)
		"firebolt":
			spell_bolt(from, hits, lit, empowered, "firebolt")
		"salt_charm":
			if empowered and spins(id):
				salt_spin(from, hits)   # T152: the power move flung round in a spin
			else:
				spell_bolt(from, hits, lit, empowered, "salt_charm")
		"flashfire":
			flashfire(from, hits, empowered)
		"shoulder_rush":
			rush(from, hits, empowered)
		"sunder":
			sunder(from, hits, empowered)
		"cinder_step":
			cinder_step(from, hits, empowered)
		"bitter_mark":
			bitter_mark(hits, empowered)
		"bind_drowned":
			pass   # the Drowned Captain and his crew come up through rise() (crew.gd)
		"iron_skin", "ash_ward", "brine_mend":
			if id == "iron_skin" and game.talents.iron_call():
				roar(from, empowered)
			var kind := {"iron_skin": "iron", "ash_ward": "ash", "brine_mend": "brine"}[id] as String
			if buffs.has(kind) and buffs[kind]["node"] != null:   # recast: remade next frame with its new colour
				(buffs[kind]["node"] as Node).queue_free()
			buffs[kind] = {"node": null, "power": empowered}
	power = ""


# T202: the same from one of the party (party_fight.gd): plain, and fainter.
func cast_by(n: Dictionary, id: String, hits: Array) -> void:
	by = n
	cast(id, hits, 0, false, false)
	by = null


# The Sellsword's shout: a ring of pale dust, close set, driven out along the floor to the foes it reaches (SHOUT_PACE s a tile), the light at his mouth.
const SHOUT_PACE := 0.05
func shout(n: Dictionary, tiles: int) -> void:
	by = n
	var from := caster_at()
	flash(from + Vector2(0, -74), GOLD_CORE, 1.1, 0.25)
	for k in 30:
		var a := k * TAU / 30.0
		var off := Vector2(cos(a), sin(a) * FLAT)
		smoke_puff(from + off * TX * 0.4, Color(0.95, 0.88, 0.76, 0.95), 0.62, tiles * SHOUT_PACE + 0.2, off * (tiles * TX * 0.8), 1.0)
	grit(from + Vector2(0, -6), 16, Color(0.85, 0.8, 0.72), Vector2(0, -1), 170.0)
	light(from, 260.0, 1.1, GOLD, 0.35)
	by = null


# The Saltbinder's mend: a light flies from her hand to whoever is mended (`who`; null: the hero) in MEND_FLIES s, bursts on them, and drops of
# brine rise round them wherever they go. The mending and its number begin as it arrives (party_fight.gd).
const MEND_DROPS := 9
const MEND_FLIES := 0.24
func mend(n: Dictionary, who) -> void:
	by = n
	var hand := spr("glow", glow, hand_at(caster_at()), TEAL)
	hand.scale = Vector2.ONE * 0.5
	life(hand, 0.05, 0.12, 0.25)
	var at := func() -> Vector2: return game.grid_to_screen(who["draw"] if who != null else game.draw_grid) + Vector2(0, 2)
	var mote := spr("glow", glow, hand.position, TEAL)
	mote.scale = Vector2.ONE * 0.45
	var left_from := hand.position
	mote.create_tween().tween_method(func(u: float) -> void: mote.position = left_from.lerp(at.call() + Vector2(0, -44), u) - Vector2(0, 30.0 * sin(u * PI)), 0.0, 1.0, MEND_FLIES)
	later(MEND_FLIES, func():
		by = n
		mote.queue_free()
		var burst := spr("glow", glow, at.call() + Vector2(0, -44), TEAL)      # it goes with them, and is soon gone
		burst.scale = Vector2.ONE * 0.8
		life(burst, 0.03, 0.06, 0.2)
		burst.create_tween().tween_method(func(_u: float) -> void: burst.position = at.call() + Vector2(0, -44), 0.0, 1.0, 0.28)
		light(at.call(), 170.0, 0.9, TEAL, 0.3)
		by = null)
	var round_him := Node2D.new()
	round_him.position = at.call()
	front.add_child(round_him)
	var goes := func(_u: float) -> void: round_him.position = at.call()
	round_him.create_tween().tween_method(goes, 0.0, 1.0, MEND_FLIES + 0.18 * MEND_DROPS + 1.6)
	for k in MEND_DROPS:
		later(MEND_FLIES + 0.18 * k, func():
			if is_instance_valid(round_him):
				brine_drop(round_him, Color(0.8, 0.94, 1.0)))
	later(MEND_FLIES + 0.18 * MEND_DROPS + 1.7, round_him.queue_free)
	by = null


# Iron Skin or Ash Ward on one of the party for `secs` s: the hero's sigil, small, over their head, and grit off the stone or the strands of ash
# at the waist. It goes where they go, and with them.
func guard(n: Dictionary, kind: String, secs: float) -> void:
	by = n
	var col := GOLD if kind == "iron" else EMBER
	var at := caster_at()
	var sig := spr("sigils", glow, at, col)
	sig.region_enabled = true
	sig.region_rect = Rect2(0, 0 if kind == "iron" else 96, 96, 96)
	sig.scale = Vector2.ONE * 0.62
	life(sig, 0.15, maxf(0.1, secs - 0.9), 0.6)
	var round_him := Node2D.new()
	round_him.position = at
	front.add_child(round_him)
	if kind == "ash":
		spr("ash_front", round_him, Vector2(0, -46), Color(0.9, 0.88, 0.85, 0.9), false)
	life(round_him, 0.15, maxf(0.1, secs - 0.9), 0.6)
	var goes := func(_u: float) -> void:
		if not is_instance_valid(n["spr"]) or int(n["hp"]) <= 0:   # fallen, or the map has changed
			sig.visible = false
			round_him.visible = false
			return
		var here: Vector2 = game.grid_to_screen(n["draw"])
		sig.position = here + Vector2(0, -124)
		round_him.position = here + Vector2(0, 1)
	goes.call(0.0)
	round_him.create_tween().tween_method(goes, 0.0, 1.0, secs)
	flash(at + Vector2(0, -50), GOLD_CORE if kind == "iron" else EMBER_CORE, 0.7, 0.25)
	if kind == "iron":
		grit(at + Vector2(0, -50), 14, Color(0.9, 0.88, 0.84), Vector2(0, 1), 90.0)
	light(at, 150.0, 0.7, col, 0.4)
	by = null


# Sunder (T126): a two-handed blow straight down (fx_sunder: the blade's arc smeared, in the plane of the swing seen
# side on, flipped for a foe to the left, squashed across for one up or down the screen), its point striking the
# floor at the foe's feet, and the floor breaking under it (fx_cleft: the crater and the cracks running out; the
# power move's burn crimson from inside).
func sunder(from: Vector2, hits: Array, emp: bool) -> void:
	if hits.is_empty() or not (hits[0]["m"] is Dictionary):
		return
	var tgt := world(hits[0]["m"])
	var col := CRIMSON if emp else GOLD
	var sx := clampf((tgt.x - from.x) / (SUNDER_STRIKE.x - SUNDER_FOOT.x), -1.15, 1.15)
	if absf(sx) < 0.4:
		sx = 0.4 if sx >= 0.0 else -0.4
	var sw := spr("sunder", glow, tgt + Vector2(0, -4), CRIMSON if emp else BRONZE)
	sw.hframes = 8
	sw.centered = false
	sw.offset = -SUNDER_STRIKE
	sw.scale = Vector2(sx, 1.0)
	sw.create_tween().tween_property(sw, "frame", 7, 0.36)   # strikes at frame 4, ~0.2 s
	life(sw, 0.02, 0.24, 0.12)
	light(from, 200.0, 0.8, col, 0.4)
	later(SUNDER_T, func():
		flash(tgt + Vector2(0, -24), CRIMSON_CORE if emp else GOLD_CORE, 0.9, 0.25)
		sparks(tgt + Vector2(0, -12), col, 20, 190.0)
		grit(tgt + Vector2(0, -6), 14, Color(0.86, 0.82, 0.76), Vector2(0, -1), 110.0)
		smoke_puff(tgt + Vector2(0, 4), DUST, 0.9, 0.7, Vector2(0, -6))
		var cl := spr("cleft", ground, tgt + Vector2(0, 2), Color(0.85, 0.83, 0.8), false)   # frames 0-3 the stone breaking
		cl.hframes = 5
		cl.scale = Vector2.ONE * 1.35
		cl.create_tween().tween_property(cl, "frame", 3, 0.14)
		life(cl, 0.02, 2.6, 1.2)   # the break stays
		if emp:   # frame 4: the cracks alone, burning from inside
			var cg := spr("cleft", ground, tgt + Vector2(0, 2), Color(CRIMSON, 0.9))
			cg.hframes = 5
			cg.frame = 4
			cg.scale = Vector2.ONE * 1.35
			life(cg, 0.08, 0.9, 1.0)
		light(tgt, 200.0, 1.1, col, 0.5))


# Cinder Step (T126): he breaks into ash where he stood (his own frame crumbling from the head down, fx_ash_burst
# billowing out, Ash Ward's strands) and gathers out of it where he steps (the burst played backward, his frame
# coming back from the feet up); the floor he left smoulders (fx_burnt under fx_embers) as long as main.gd's does.
func cinder_step(from: Vector2, hits: Array, emp: bool) -> void:
	var to: Vector2 = game.grid_to_screen(Vector2(hits[0]["to"]))
	var hero := body()
	var off: Vector2 = hero.global_position - from
	var gone := ash_ghost(from + off, 0.0)
	var tw := gone.create_tween()
	tw.tween_method(func(c: float): (gone.material as ShaderMaterial).set_shader_parameter("cut", c), 0.0, 1.0, 0.32)
	tw.tween_callback(gone.queue_free)
	ash_burst(from, false)
	var a := spr("ash_front", front, from + Vector2(0, -46), Color(0.9, 0.88, 0.85, 0.9), false)
	life(a, 0.05, 0.25, 0.5)
	spray(front, from + Vector2(0, -40), "spark", 12, {"col": EMBER, "v0": 30.0, "v1": 90.0, "s0": 0.2, "s1": 0.4, "life": 0.6})
	var back := hero.create_tween()   # hidden where he lands until the ash closes on him
	if by == null:
		hero.self_modulate.a = 0.0
		back.tween_interval(0.62)
		back.tween_property(hero, "self_modulate:a", 1.0, 0.01)
	else:   # one of the party, his weapon with him
		var all: Array = [hero] + hero.get_children()
		for part: CanvasItem in all:
			part.self_modulate.a = 0.0
		back.tween_interval(0.62)
		back.tween_callback(func():
			for part: CanvasItem in all:
				part.self_modulate.a = 1.0)
	later(0.12, func(): ash_burst(to, true))
	later(0.34, func():
		if not is_instance_valid(hero):   # the map has changed
			return
		var come := ash_ghost(to + off, 1.0)
		var tc := come.create_tween()
		tc.tween_method(func(c: float): (come.material as ShaderMaterial).set_shader_parameter("cut", c), 1.0, 0.0, 0.28)
		tc.tween_callback(come.queue_free)
		spray(front, to + Vector2(0, -30), "spark", 8, {"col": EMBER, "v0": 20.0, "v1": 60.0, "s0": 0.2, "s1": 0.35, "life": 0.5}))
	var b := spr("burnt", ground, from, Color(1, 1, 1, 0.95), false)   # a soot stain wider than the embers on it
	b.scale = Vector2(0.95, 0.95 * FLAT)
	life(b, 0.1, 2.8, 0.8)
	var e := embers(from, 0.85, 3.0, 0.7)
	e.scale.y *= 0.8   # low, smouldering
	e.modulate = Color(0.9, 0.55, 0.42, 0.7)
	light(from, 160.0, 0.6, EMBER, 1.0)


# The frame of whoever casts as it is now, under ASH_CODE (`cut` 0 whole, 1 crumbled away).
func ash_ghost(at: Vector2, cut: float) -> Sprite2D:
	if ash_shader == null:
		ash_shader = Shader.new()
		ash_shader.code = ASH_CODE
	made += 1
	var g := Sprite2D.new()
	for prop in HERO_LOOK:
		g.set(prop, body().get(prop))
	var mat := ShaderMaterial.new()
	mat.shader = ash_shader
	mat.set_shader_parameter("noise", NOISE)
	mat.set_shader_parameter("cut", cut)
	g.material = mat
	front.add_child(g)
	g.global_position = at + Vector2(0, 0.01)
	return g


# fx_ash_burst (8 frames of 128 px, the foot at (64, 104)) at a foot: billowing out, or backward, gathering in.
func ash_burst(at: Vector2, back: bool) -> void:
	var n := Node2D.new()
	n.position = at + Vector2(0, 2)   # sorted just in front of him
	front.add_child(n)
	var s := spr("ash_burst", n, Vector2.ZERO, Color(0.95, 0.93, 0.9), false)
	s.hframes = 8
	s.centered = false
	s.offset = Vector2(-64, -104)
	s.scale = Vector2.ONE * 1.15
	s.frame = 7 if back else 0
	var t := 0.36 if back else 0.6
	s.create_tween().tween_property(s, "frame", 0 if back else 7, t)
	if back:
		life(s, 0.12, t - 0.1, 0.18)
	else:
		life(s, 0.02, t * 0.5, t * 0.5)
	later(t + 0.3, n.queue_free)


# fx_embers (6 frames looping, the patch's middle at EMBER_MID): a patch of low flames over embers, burning t s.
func embers(at: Vector2, k: float, t: float, a := 1.0) -> Sprite2D:
	var s := spr("embers", glow, at, Color(1, 1, 1, a))
	s.hframes = 6
	s.centered = false
	s.offset = -EMBER_MID
	s.scale = Vector2.ONE * k
	s.flip_h = randf() < 0.5
	s.frame = randi() % 6
	var loop := s.create_tween().set_loops(int(ceil(t / 0.1)) + 4)
	loop.tween_callback(func(): s.frame = (s.frame + 1) % 6).set_delay(0.1)
	life(s, 0.2, maxf(0.0, t - 0.6), 0.4)
	return s


# Bitter Mark (T126): a Tithe glyph written in salt standing over the foe (fx_salt_glyph: the salt over its faint
# cold light), and a crust of salt creeping up him from the feet (fx_crust on his own frame), while the mark lasts.
func bitter_mark(hits: Array, emp: bool) -> void:
	if hits.is_empty() or not (hits[0]["m"] is Dictionary):
		return
	var m: Dictionary = hits[0]["m"]
	var t: float = float(game.skills.Data.find("bitter_mark")["duration"])
	var n := Node2D.new()
	glow.add_child(n)
	n.position = world(m) + Vector2(0, -104)
	var lit := cell("salt_glyph", 0, 1, GLYPH_PX)   # a weak cold glow under the salt (the art lead: no icon)
	lit.material = addm()
	lit.modulate = Color(DEEP if emp else TEAL, 0.3)
	n.add_child(lit)
	var salt := cell("salt_glyph", 0, 0, GLYPH_PX)   # pale grey salt, sun-lit on its upper left
	salt.modulate = Color(0.78, 0.8, 0.82)
	n.add_child(salt)
	n.scale = Vector2.ONE * 0.3
	n.create_tween().tween_property(n, "scale", Vector2.ONE * 0.9, 0.25).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_BACK)
	flash(world(m) + Vector2(0, -50), TEAL_CORE, 0.6, 0.25)
	var tw := n.create_tween().set_loops()
	tw.tween_property(n, "rotation", 0.18, 0.8).set_trans(Tween.TRANS_SINE)
	tw.tween_property(n, "rotation", -0.18, 0.8).set_trans(Tween.TRANS_SINE)
	if crust_shader == null:
		crust_shader = Shader.new()
		crust_shader.code = CRUST_CODE
	made += 1
	var gh := Sprite2D.new()
	var mat := ShaderMaterial.new()
	mat.shader = crust_shader
	mat.set_shader_parameter("crust", tx("crust"))
	gh.material = mat
	front.add_child(gh)
	for mk: Dictionary in marks:   # a mark cast again on the same foe replaces the old one
		if is_same(mk["m"], m):
			mk["t"] = mk["life"]
	marks.append({"m": m, "node": n, "ghost": gh, "t": 0.0, "life": t})
	tick_marks(0.0)


func tick_marks(delta: float) -> void:
	for k in range(marks.size() - 1, -1, -1):
		var mk: Dictionary = marks[k]
		var m: Dictionary = mk["m"]
		mk["t"] += delta
		var n: Node2D = mk["node"]
		var gh: Sprite2D = mk["ghost"]
		var src = m["spr"]
		if not m["alive"] or mk["t"] >= mk["life"] or not is_instance_valid(src) or not is_instance_valid(gh):
			if is_instance_valid(n):
				n.queue_free()
			if is_instance_valid(gh):
				gh.queue_free()
			marks.remove_at(k)
			continue
		var left: float = mk["life"] - mk["t"]
		var fade := clampf(left / 0.8, 0.0, 1.0)
		n.position = world(m) + Vector2(0, -104)   # over his head, under the "Marked" label
		n.modulate.a = fade
		for prop in HERO_LOOK:
			gh.set(prop, (src as Sprite2D).get(prop))
		gh.global_position = (src as Sprite2D).global_position + Vector2(0, 0.01)   # sorted just after him
		gh.modulate = Color(0.86, 0.93, 1.0, fade)   # cold salt, so it reads on pale bone too
		var tall: float = -(src as Sprite2D).get_rect().position.y
		(gh.material as ShaderMaterial).set_shader_parameter("rise", tall * 0.75 * clampf(mk["t"] / (mk["life"] * 0.3), 0.12, 1.0))


# Iron Call (T126): Iron Skin roars: a flash at his chest and Battering Ram's ring of dust, bigger, rolling out to the
# foes he calls (3 tiles).
func roar(from: Vector2, emp: bool) -> void:
	var col := CRIMSON if emp else GOLD
	flash(from + Vector2(0, -60), CRIMSON_CORE if emp else GOLD_CORE, 1.0, 0.3)
	sparks(from + Vector2(0, -60), col, 16, 160.0)
	var reach := float(game.talents.Data.find("iron_call").get("range", 3)) * TX
	for k in 22:
		var a := k * TAU / 22.0
		var off := Vector2(cos(a), sin(a) * FLAT)
		later(0.02 * (k % 3), func(): smoke_puff(from + off * TX * 0.5, DUST, 1.1, 0.8, off * (reach - TX * 0.5), 1.4))
	grit(from + Vector2(0, -8), 12, Color(0.8, 0.76, 0.7), Vector2(0, -1), 160.0)
	light(from, 300.0, 1.2, col, 0.6)


# Deep Cut (T126): blood thrown from the cut (fx_drop, darkened), among the actors at the foe's feet.
func bleed(p: Vector2, dir: Vector2) -> void:
	var holder := Node2D.new()
	holder.position = p + Vector2(0, 2)
	game.actors.add_child(holder)
	spray(holder, Vector2(0, -46), "blood", 10, {"add": false, "frames": 4, "col": Color.WHITE, "v0": 50.0, "v1": 130.0,
			"dir": (dir + Vector2(0, -0.7)).normalized(), "spread": 40.0, "gravity": Vector2(0, 420), "damp": 10.0, "s0": 1.1,
			"s1": 1.7, "life": 0.55, "align": true})
	later(0.8, holder.queue_free)


# Thorned Skin (T126): the biter's blow thrown back off the stone: grit off the hero's skin toward it, sparks at it.
func thorns(m: Dictionary) -> void:
	var p := world(m)
	var hero_at: Vector2 = game.grid_to_screen(game.draw_grid)
	var dir := (p - hero_at).normalized()
	flash(p + Vector2(0, -46), GOLD_CORE, 0.45, 0.16)
	sparks(p + Vector2(0, -46), GOLD, 10, 150.0)
	grit(hero_at + dir * 20.0 + Vector2(0, -44), 8, Color(0.8, 0.8, 0.78), (dir + Vector2(0, -0.4)).normalized(), 30.0)


# Leaping Flame and Salt Shards (T126): from the target the bolt leaps on (a smaller fireball) or the charm bursts
# (its crystal flung on) to each further foe, which takes its own smaller impact.
func leap(a: Vector2, b: Vector2, fire: bool, col: Color, core: Color, big := false) -> void:
	var s := spr("fireball" if fire else "charm", glow, a, Color.WHITE if fire else Color(core, 1.0))
	s.hframes = 8
	if fire:
		s.offset = Vector2(0, -20)
		s.scale = Vector2.ONE * 0.6
		s.rotation = atan2(a.x - b.x, b.y - a.y)
	else:
		s.scale = Vector2.ONE * 0.8
	var t := leap_time(a, b, fire)
	var hop := func(k: float) -> void:
		s.position = a.lerp(b, k) + Vector2(0, -(40.0 if fire else 30.0) * sin(PI * k))
		s.frame = int(k * (7.0 if fire else 16.0)) % 8
	var tw := s.create_tween()
	tw.tween_method(hop, 0.0, 1.0, t)
	tw.tween_callback(keep(func(): s.queue_free(); impact(b, fire, col, core, big)))


# Backdraft (T126): the foe thrown a tile back from the blast: a gust of flame at it, a skid and dust behind it.
func backdraft(from: Vector2, p: Vector2) -> void:
	var dir := (p - from).normalized()
	var sk := flat(ground, p + dir * 30.0)
	var skid := spr("skid", sk, Vector2.ZERO, Color(0.8, 0.75, 0.7), false)
	skid.rotation = top_angle(dir)
	life(sk, 0.03, 0.9, 0.7)
	smoke_puff(p + Vector2(0, -2), DUST, 0.8, 0.6, dir * 30.0)
	grit(p + Vector2(0, -6), 6, Color(0.8, 0.76, 0.7), (dir + Vector2(0, -1)).normalized(), 50.0)
	var b := spr("burst", glow, p + Vector2(0, -36) - dir * 10.0, Color.WHITE)
	b.hframes = 8
	b.scale = Vector2.ONE * 0.45
	b.create_tween().tween_property(b, "frame", 7, 0.3)
	life(b, 0.02, 0.08, 0.22)


# Burning Ground (T126): the ring's floor burns on as long as main.gd's smoulders do: fx_embers' patches over the
# whole of it (each its own frame and side; none on a wall or under the hero), lit as the wave reaches them, over a
# scorch as wide as the ring.
func burning_ground(at: Vector2, r: int) -> void:
	var t := float(game.talents.Data.find("burning_ground")["time"])
	var b := spr("burnt", ground, at, Color(1, 1, 1, 0.8), false)
	var w := (2 * r + 1) * 96.0 / 256.0   # fx_burnt is 256 px: as wide as the ring
	b.scale = Vector2(w, w * FLAT)
	life(b, 0.1, t - 0.5, 0.6)
	var tile: Vector2i = game.player
	for gy in range(-r, r + 1, 2):
		for gx in range(-r, r + 1, 2):
			if (gx == 0 and gy == 0) or game.is_solid(tile + Vector2i(gx, gy)):
				continue
			var j := Vector2(randf_range(-0.3, 0.3), randf_range(-0.3, 0.3))
			var p := at + Vector2((gx - gy + j.x - j.y) * 48.0, (gx + gy + j.x + j.y) * 32.0)
			var d := clampf(Vector2(gx, gy).length() / float(r), 0.0, 1.0)
			later(0.35 * d, func():   # cooled and low, as Cinder Step's smoulder (the art lead: no hot blobs)
				var e := embers(p, randf_range(1.05, 1.25), t - 0.35 * d, 0.75)
				e.scale.y *= 0.85
				e.modulate = Color(1.0, 0.68, 0.52, 0.75))
	light(at, (r + 1) * 96.0, 1.1, EMBER, t)


# Creeping Blight (T126): what was left of the dead foe's rot creeps along the floor to each foe it passes on to.
func creep(m: Dictionary, to: Array) -> void:
	var a := world(m)
	for o: Dictionary in to:
		var b := world(o)
		var holder := Node2D.new()
		holder.position = a + Vector2(0, 4)
		game.actors.add_child(holder)
		var e := spray(holder, Vector2(0, -12), "rot", 14, {"one_shot": false, "explode": 0.0, "life": 0.9, "add": false, "frames": 8,
				"col": Color(0.85, 1.0, 0.75, 0.85), "v0": 3.0, "v1": 10.0, "gravity": Vector2(0, -10), "radius": 8.0, "s0": 0.4, "s1": 0.7})
		var tw := holder.create_tween()
		tw.tween_property(holder, "position", b + Vector2(0, 4), clampf(a.distance_to(b) / 160.0, 0.35, 0.9)).set_trans(Tween.TRANS_SINE)
		tw.tween_callback(func(): e.emitting = false)
		tw.tween_interval(1.0)
		tw.tween_callback(holder.queue_free)


# Cleave: a half-moon sweep in front, a half ring of Fury runes splashing on the floor; Reaper:
# the full turn, the ring closed, lightning gathering round him, then the thunder strike.
func cleave(from: Vector2, hits: Array, lit: int, emp: bool, second := false) -> void:
	var reap: bool = learned().reaper()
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
	sw.scale = Vector2(1.0, -1.0) * r / SWEEP_R   # the strip turned over: his cut goes from his right to his left (tools/swing.py)
	var turn := TAU - 0.35 if reap else SWEEP_ARC
	sw.rotation = face + (turn - SWEEP_ARC) * 0.5
	var t_swing := 0.3 if reap else 0.16
	var tw := sw.create_tween().set_parallel(true)
	tw.tween_property(sw, "frame", 7, t_swing + 0.14)
	if reap:   # the full turn: the strip turns on round the rest of it
		tw.tween_property(sw, "rotation", face - (turn - SWEEP_ARC) * 0.5, t_swing + 0.14)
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
		later(BLADE_T, func():   # T158: the power move's mark holds ~0.5 s (0.03 in, 0.15 held, 0.32 out)
			if emp:
				flash(p, CRIMSON_CORE, 0.5, 0.32, 0.15)
				sparks(p, arc_col, 10, 90.0)
				if second and power != "":
					again += 1
			else:
				flash(p, GOLD_CORE, 0.5, 0.18)
				sparks(p, arc_col, 10)
			grit(p + Vector2(0, 12), 8)
			smoke_puff(p + Vector2(0, 50), DUST, 0.45, 0.5))
		if learned().deep_cut():
			var dir := (world(m) - from).normalized()
			later(BLADE_T, func(): bleed(world(m), dir))
	if reap:
		thunder(from, fv, hits, emp)


# T141: Cleave's power move strikes again 0.5 s after the cast (main.gd tick_strikes). Owner, 2026-12-18 ("Cleave
# still doesn't do a second animation"): the second strike is a second swing, Cleave's whole effect again from where
# the hero stands, in the power colour: the crimson sweep, the half ring (Reaper: the full turn, the ring, the column
# and the thunder), each live foe's crimson mark (held ~0.5 s, T158; counted in `again`). With no foe left alive
# (owner: "Always swing twice, just for show") it swings the way he faces, marking nothing.
func strike_again(hits: Array) -> void:
	var from: Vector2 = game.grid_to_screen(game.draw_grid)
	power = POWER_OF["cleave"]
	cleave(from, hits, 5, true, true)
	power = ""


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
		bolt(imp, imp + Vector2(randf_range(-40, 40), -420.0), col, core, 0.5 if emp else 0.3, 1.2)   # T158: held ~0.5 s on the power move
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
	var col := EMBER if fire else (DEEP if emp else TEAL)   # fire's power colour is the ramp's (an input in blue bleached it)
	var core := EMBER_CORE if fire else (Color(0.94, 0.96, 1.0) if emp else TEAL_CORE)
	var set_ := "cinders" if fire else "tithe"
	var angs := []
	var lv := []
	for k in 5:
		angs.append(-PI / 2.0 + k * TAU / 5.0)
		lv.append(1.0 if k < lit else 0.0)
	if lit > 0 or emp or learned().rank("kindling" if fire else "sharp_salt") > 0:   # EFFECTS.md 4: no ring at rank 1
		rune_ring(from, set_, 92.0, angs, lv, col, core, true, 0.5, 0.5, emp)
	var tgt := world(hits[0]["m"])
	var foe: Dictionary = hits[0]["m"]
	var hand := hand_at(from)
	var hg := spr("glow", glow, hand, col)
	hg.scale = Vector2.ONE * 0.5
	life(hg, 0.05, 0.08, 0.2)
	var aim := tgt + CHEST
	var t := flight_time(hand, aim, fire)
	var ball := spr("fireball" if fire else "charm", glow, hand, Color.WHITE if fire else Color(core, 1.0))
	if fire:   # fx_fireball: 8 frames at real size, the heart 20 px under the middle, its flame streaming behind
		ball.hframes = 8
		ball.offset = Vector2(0, -20)
		ball.rotation = atan2(hand.x - aim.x, aim.y - hand.y)
	if not fire:   # fx_charm: 8 frames of the salt crystal turning through one turn of its facets, glinting (T119)
		ball.hframes = 8
		ball.scale = Vector2.ONE * 1.3
	var trail := spray(ball, Vector2.ZERO, "spark", 26 if fire else 34, {"one_shot": false, "explode": 0.0, "life": 0.35 if fire else 0.5,
			"v0": 5.0, "v1": 30.0, "gravity": Vector2(0, -20) if fire else Vector2(0, 30), "col": col, "s0": 0.15 if fire else 0.25,
			"s1": 0.35 if fire else 0.5})
	var tw := ball.create_tween()
	if fire:
		var fly := func(k: float) -> void:   # after him if he moves: the blow counts where he is
			var to := world(foe) + CHEST
			ball.position = hand.lerp(to, k)
			ball.rotation = atan2(hand.x - to.x, to.y - hand.y)
		tw.tween_method(fly, 0.0, 1.0, t)
		tw.parallel().tween_property(ball, "frame", 7, t)
	else:   # the charm glints along an arc
		var arc := func(k: float) -> void:
			ball.position = hand.lerp(world(foe) + CHEST, k) + Vector2(0, -50.0 * sin(PI * k))
			ball.frame = int(k * 24.0) % 8   # three turns on the way, its facets flashing
			ball.rotation = k * 2.5          # and tumbling end over end
		tw.tween_method(arc, 0.0, 1.0, t)
	tw.tween_callback(keep(func():
		trail.emitting = false
		ball.texture = null
		later(0.4, ball.queue_free)
		var struck := world(foe)
		for i in hits.size():
			var hp := world(hits[i]["m"]) + CHEST
			if bool(hits[i].get("leap", false)) or (not fire and i > 0):   # T126: Leaping Flame, Salt Shards
				leap(struck + CHEST, hp, fire, col, core)
			else:
				impact(hp, fire, col, core, i == 0)   # Wildfire's splash: smaller
		if fire and learned().wildfire():
			wildfire(struck)
		if emp:
			rune_ring(struck, set_, 60.0, angs, [1.0, 1.0, 1.0, 1.0, 1.0], col, core, true, 0.35, -0.6, false)))


# T152: Salt Charm's power move flung round in a spin (main.gd hero_cast turns the hero clockwise through his eight
# directions over the Cast clip, SPIN_TIME): the Tithe ring under him, every rune lit, turns once with him, then holds
# and fades. T157 (owner, Gate 16b: "a cathrin wheel effect for the salt that spreads out"): a Catherine wheel of salt
# turns with him (fx_salt_wheel: its light in glow, its pale turquoise salt among the actors, in front of him), spreading
# as it turns; as his hand sweeps past each struck foe's direction a charm crystal leaves the wheel's rim for that foe
# and bursts (the target full size, the rest at 0.6); at the spin's end a deep-blue burst rolls out over the floor to
# 4 tiles (fx_salt_burst, played out then down as fx_fire_band is) with a flash at his feet and salt thrown out. The
# light parts wear Tithe's power colour (addm); the salt stays physical. `spun` counts the crystals, `wheeled` the
# wheel's and the burst's light parts made in the power colour (tools/tests/fx.gd).
const SPIN_TIME := 0.5
const WHEEL_FOOT := Vector2(180, 180)    # render_fx.py: his feet in fx_salt_wheel's 360 x 300 frames (4 x 4: light, salt)
const WHEEL_RIM := Vector2(27.0, 270.0)  # the wheel's rim from his middle: px at the start, px a second (WHEEL_HUB, WHEEL_V)
const BURST_FOOT := Vector2(152, 116)    # his feet in fx_salt_burst's 304 x 224 frames (4 x 2) ...
const BURST_STORED := 0.5                # ... stored at half size
const SALT_TURQ := Color(0.72, 0.94, 0.9)   # owner, T157's target: "Make the salt pale turquoise"
var spun := 0
var wheeled := 0
func salt_spin(from: Vector2, hits: Array) -> void:
	if hits.is_empty() or not (hits[0]["m"] is Dictionary):
		return
	var col := DEEP
	var core := Color(0.94, 0.96, 1.0)
	var angs := []
	for k in 5:
		angs.append(-PI / 2.0 + k * TAU / 5.0)
	rune_ring(from, "tithe", 92.0, angs, [1.0, 1.0, 1.0, 1.0, 1.0], col, core, true, 0.7, TAU, true, 1.0, SPIN_TIME)
	salt_wheel(from, col)
	for i in hits.size():
		var m: Dictionary = hits[i]["m"]
		var at := spin_at(from, hits, i)
		var big := i == 0
		later(at, func() -> void:
			var p := world(m) + CHEST
			var rim := from + spin_rim(from, world(m), at)
			var hg := spr("glow", glow, rim, col)
			hg.scale = Vector2.ONE * 0.45
			life(hg, 0.03, 0.06, 0.18)
			spun += 1
			leap(rim, p, false, col, core, big))
	later(SPIN_TIME, func() -> void:   # the spin's end: the burst rolls out, a flash at his feet, salt thrown out
		var b := spr("salt_burst", glow, from, col)
		if power != "":
			wheeled += 1
		b.hframes = 4
		b.vframes = 2
		b.centered = false
		b.offset = -BURST_FOOT
		b.scale = Vector2.ONE / BURST_STORED
		var bt := b.create_tween()
		bt.tween_property(b, "frame", 4, 0.3)
		bt.tween_property(b, "frame", 7, 0.3)
		bt.tween_property(b, "modulate:a", 0.0, 0.15)
		bt.tween_callback(b.queue_free)
		flash(from + Vector2(0, -8), core, 2.6, 0.45, 0.1)   # bright at his feet (the art lead, draft 1)
		grit(from + Vector2(0, -50), 40, SALT_TURQ, Vector2(0, -1), 180.0)
		spray(glow, from + Vector2(0, -50), "spark", 30, {"col": col, "v0": 80.0, "v1": 220.0, "s0": 0.2, "s1": 0.45,
				"life": 0.5, "gravity": Vector2(0, 60), "align": true})
		light(from, 340.0, 1.3, col, 0.6))


# When the crystal for foe `i` leaves the wheel, and from where on its rim (from his feet).
func spin_at(from: Vector2, hits: Array, i: int) -> float:
	var tgt := world(hits[0]["m"]) - from
	var a0: float = float(game.spin_from) if game.spin_from != "" else rad_to_deg(atan2(tgt.x, -tgt.y))
	var v := world(hits[i]["m"]) - from
	var o := fposmod(rad_to_deg(atan2(v.x, -v.y)) - a0, 360.0)   # clockwise from the target's direction
	# he shows a0 + 45 on the clip's first frame and turns 45 a frame (14 a second): about 630 degrees a second
	return SPIN_TIME if o < 22.5 else clampf((o - 45.0) / 630.0, 0.0, SPIN_TIME)


func spin_rim(from: Vector2, foot: Vector2, at: float) -> Vector2:
	var a := top_angle(foot + CHEST - from)
	return Vector2(cos(a), sin(a) * FLAT) * (WHEEL_RIM.x + WHEEL_RIM.y * at) + Vector2(0, -56)


# T157: the wheel through his turn: its light (glow, additive) over its salt (among the actors, just in front of him),
# stepping fx_salt_wheel's 8 frames over SPIN_TIME and scaled out a little as it spreads; the light fades as the turn
# ends, the salt a little after (most of it has fallen by then).
func salt_wheel(from: Vector2, col: Color) -> void:
	var lit := spr("salt_wheel", glow, from, col)
	if power != "":
		wheeled += 1
	var holder := Node2D.new()
	holder.position = from + Vector2(0, 2)
	game.actors.add_child(holder)
	var salt := spr("salt_wheel", holder, Vector2(0, -2), Color.WHITE, false)
	for s: Sprite2D in [lit, salt]:
		s.hframes = 4
		s.vframes = 4
		s.centered = false
		s.offset = -WHEEL_FOOT
	salt.frame = 8
	var turn := func(q: float) -> void:
		var k := mini(int(q * 8.0), 7)
		lit.frame = k
		salt.frame = 8 + k
		lit.scale = Vector2.ONE * lerpf(0.94, 1.04, q)
		salt.scale = lit.scale
	lit.create_tween().tween_method(turn, 0.0, 1.0, SPIN_TIME)
	life(lit, 0.03, SPIN_TIME - 0.08, 0.25)
	life(salt, 0.02, SPIN_TIME + 0.05, 0.35)
	later(SPIN_TIME + 0.6, holder.queue_free)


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
	else:   # fx_shards: 8 frames of salt crystals flung out and falling, sun-lit: physical, among the actors (T119)
		var holder := Node2D.new()
		holder.position = p + Vector2(0, 44)   # at the foe's feet, so it sorts in front of him
		front.add_child(holder)
		var sh := spr("shards", holder, Vector2(0, -44), Color.WHITE, false)
		sh.hframes = 8
		sh.scale = Vector2.ONE * 1.1 * s
		sh.flip_h = randf() < 0.5
		sh.create_tween().tween_property(sh, "frame", 7, 0.42)
		life(sh, 0.02, 0.22, 0.24)
		later(0.6, holder.queue_free)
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


const WAVE_REACH := 3.5          # fx_fire_band is rendered at the power move's reach, 3.5 tiles ...
const WAVE_STORED := 0.55        # ... at 0.55 of real size


const WILD_H := 200.0             # fx_wildfire's frame is 224 x 200 (render_fx.py WILD_*), the target at (112, 136)
const WILD_Y := 136.0


# Wildfire, Firebolt's splash (T118b; owner: "It needs to lose the ring burner look for its aoe"): one rendered strip
# (fx_wildfire), a body of fire filling the ground round the target, tallest at its heart, scattered toward a ragged
# edge: out over frames 0-4, sinking to embers over 5-9; the scorch it leaves, a warm pool of light under it.
func wildfire(tgt: Vector2) -> void:
	var b := spr("burnt", ground, tgt, Color.WHITE, false)   # a scorch that stays (EFFECTS.md), as wide as the fire
	b.scale = Vector2(0.8, 0.8 * FLAT)
	b.flip_h = randf() < 0.5
	life(b, 0.15, 2.0, 1.5)
	var pn := flat(glow, tgt)
	var pool := spr("glow", pn, Vector2.ZERO, Color(EMBER, 0.35))
	pool.scale = Vector2.ONE * TX * 2.3 / 64.0
	life(pn, 0.08, 0.35, 0.5)
	var s := spr("wildfire", glow, tgt, Color.WHITE)
	s.hframes = 5
	s.vframes = 2
	s.offset = Vector2(0, WILD_H * 0.5 - WILD_Y)
	s.flip_h = randf() < 0.5   # never the same splash twice in a row
	var tw := s.create_tween()
	tw.tween_property(s, "frame", 4, 0.3)
	tw.tween_property(s, "frame", 9, 0.9)   # the ember bed holds as the flames sink
	tw.tween_property(s, "modulate:a", 0.0, 0.4)
	tw.tween_callback(s.queue_free)
	light(tgt, 200.0, 1.0, EMBER, 0.8)


# Flashfire: a straight, thick pillar falls from above the head and rolls out as a wave of fire, dying back behind
# its crest; a torch of fire rises under each foe it reaches. The wave is one rendered strip (fx_fire_band, T118): a
# band of flames over a curtain at the crest, a few tall tongues, embers to a scorched middle, dying in clumps.
func flashfire(from: Vector2, hits: Array, emp: bool) -> void:
	var R := float(learned().flash_range())
	var was := hits.map(func(h): return world(h["m"]))   # where the foes stood (Backdraft throws them back)
	var top := 300.0 if emp else (235.0 if R >= 3.0 else 165.0)
	var w := 130.0 if emp else (112.0 if R >= 3.0 else 92.0)
	var edge := GAS if emp else EMBER
	var pil := spr("pillar", glow, Vector2(from.x - w * 0.5, from.y - top), Color.WHITE)
	pil.centered = false
	pil.hframes = 4
	var dim := 1.0 if by == null else FAINT_FIRE
	pil.self_modulate.a = dim
	pil.scale = Vector2(w / 64.0, 0.0)
	pil.create_tween().tween_property(pil, "frame", 3, 0.64)
	var tw := pil.create_tween()
	tw.tween_property(pil, "scale", Vector2(w / 64.0, (top + 20.0) / 256.0), 0.14).set_ease(Tween.EASE_IN)
	tw.tween_interval(0.15)
	tw.tween_property(pil, "modulate:a", 0.0, 0.35)
	tw.tween_callback(pil.queue_free)
	var halo := spr("glow", glow, from + Vector2(0, -top * 0.45), Color(edge, (0.25 if emp else 0.45) * dim))   # dim enough for the ramp's blue
	halo.scale = Vector2(w * 2.6 / 64.0, (top + 40.0) / 64.0)
	life(halo, 0.12, 0.17, 0.35)
	light(from, 260.0, 1.4, EMBER, 0.9)
	later(PILLAR_T, func():
		flash(from + Vector2(0, -10), EMBER_CORE, 1.4 if dim == 1.0 else 0.7, 0.35)
		var full := Vector2(R * TX / 118.0, R * TX / 118.0 * FLAT)
		var b := spr("burnt", ground, from, Color(1, 1, 1, 0.85), false)
		b.scale = full * 0.55
		life(b, 0.1, 1.4, 1.4)
		var k := (R / WAVE_REACH) / WAVE_STORED
		wave_sprite(from, k, Color(1, 1, 1, 1.0 if dim == 1.0 else 0.75))
		if emp:   # the power move: a faint, wider copy, dim enough that the ramp turns it blue: the gas flame's edge
			var rim := wave_sprite(from, k * 1.05, Color(1, 1, 1, 0.25))
			rim.z_index = -1
		light(from, maxf(260.0, R * TX * 2.0), 1.6, EMBER, 1.0)
		if emp:
			for j in 5:
				var a := -PI / 2.0 + j * TAU / 5.0
				var g := cell("cinders", j, 0)
				g.material = addm()
				g.modulate = Color(0.85, 0.82, 1.0, 0.6)
				g.scale = Vector2.ONE * 0.45
				glow.add_child(g)
				var ride_g := func(q: float) -> void:
					g.position = from + Vector2(cos(a), sin(a) * FLAT) * R * TX * q + Vector2(0, -40)
				g.create_tween().tween_method(ride_g, 0.15, 1.0, 0.5)
				life(g, 0.05, 0.4, 0.3)
		for h: Dictionary in hits:
			var p := world(h["m"])
			later(wave_time(from, p), func(): torch(glow, p + Vector2(0, 6), 104.0, 0.6); light(p, 140.0, 0.9, EMBER, 0.6))
		if learned().backdraft():
			for p: Vector2 in was:   # thrown as the wave reaches it (main.gd throw_back)
				later(wave_time(from, p), func(): backdraft(from, p))
		if learned().burning_ground():
			burning_ground(from, int(R)))


func wave_sprite(at: Vector2, k: float, col: Color) -> Sprite2D:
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
	var hero := body()
	for k in 3:   # afterimages: the stride copied along the path, fading (no tint, no glow)
		var q := 0.2 + 0.22 * k
		var ghost := Sprite2D.new()
		for prop in ["texture", "region_enabled", "region_rect", "offset", "centered", "flip_h", "hframes", "vframes", "frame"]:
			ghost.set(prop, hero.get(prop))
		ghost.position = from.lerp(land, q)
		ghost.modulate = Color(1, 1, 1, 0.16 + 0.08 * k)
		front.add_child(ghost)
		life(ghost, 0.01, 0.05 + 0.03 * k, 0.3)
	for k in 6:   # the dust wake, kicked from his heels
		var q := k / 6.0
		later(0.025 * k, func(): smoke_puff(from.lerp(land, q) + Vector2(0, -2), DUST, 0.9 - 0.3 * q, 0.7, -dir * 10.0))
	grit(land + Vector2(0, -4), 10, Color(0.8, 0.76, 0.7), -dir + Vector2(0, -1), 50.0)
	var sk := flat(ground, land - dir * 40.0)   # two skid marks where he plants his feet (fx_skid, laid along +x)
	var skid := spr("skid", sk, Vector2.ZERO, Color.WHITE, false)
	skid.rotation = top_angle(dir)
	life(sk, 0.03, 1.0, 0.8)
	var ram: bool = learned().battering_ram()
	var col := CRIMSON if emp else GOLD
	later(BLADE_T, func():   # the hit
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
					g.material = addm()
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
	var was := power
	power = "tithe" if emp else ""   # the Drowned's power move: the sea deeper (T119b)
	raise_up(n, big, emp)
	power = was


func raise_up(n: Dictionary, big: bool, emp: bool) -> void:
	var at: Vector2 = game.grid_to_screen(n["draw"])
	var size := 0.52 if big else 0.42
	var pool := spr("pool", ground, at, Color(0.86, 0.75, 1.6) if emp else Color.WHITE, false)
	pool.hframes = 6   # fx_pool: the ripples spreading from where he climbs out (T119)
	pool.create_tween().tween_property(pool, "frame", 5, 1.7 if big else 1.4)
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
	tw.tween_callback(func(): body.material = body.get_meta("rest_mat") if body.has_meta("rest_mat") else null)   # back to the plain sprite (T130: a turned one's drain)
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
					g.material = addm()
				else:
					g.modulate = SALT
				f.add_child(g)
		life(f, 0.2, 1.3, 0.7)


# The Captain's pool held open (T139): the last frame of fx_pool lies on his tile for `t` s, then closes.
func hold_pool(tile: Vector2i, t: float) -> void:
	var at: Vector2 = game.grid_to_screen(Vector2(tile))
	var pool := spr("pool", ground, at, Color(0.8, 0.9, 1.1, 0.9), false)
	pool.hframes = 6
	pool.frame = 5
	pool.scale = Vector2.ONE * 0.42
	life(pool, 1.0, maxf(0.1, t - 1.4), 0.4)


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
	# The holes first, then the hands, then the mist, all in the one node: each kind is one draw call, not one a piece (nine a foe: with Vael's flood about
	# him, seventeen foes, they were 200 of the 500 calls of CI run 828).
	var offs: Array = range(3).map(func(_k: int) -> Vector2: return Vector2(randf_range(-22, 22), randf_range(-7, 9)))
	for off: Vector2 in offs:
		var hole := spr("glow", n, off, Color(0.02, 0.02, 0.02, 0.9), false)
		hole.scale = Vector2(0.42, 0.42 * FLAT)
	for k in 3:
		var off: Vector2 = offs[k]
		var h := spr("hand", n, off + Vector2(0, -2), Color(1, 1, 1), false)
		h.hframes = 6   # fx_hand: 6 frames rising out of the floor, streaming, closing to grab (T119)
		h.centered = false
		h.offset = Vector2(-32, -58)
		h.scale = Vector2.ONE * 1.2
		h.flip_h = k % 2 == 1
		h.create_tween().tween_property(h, "frame", 5, 0.42).set_delay(0.06 * k)
	later(0.16, func():   # the water running off them as they come up
		spray(n, Vector2(0, -17), "drop", 15, {"col": Color(WATER, 0.7), "add": false, "life": 0.5, "v0": 4.0,
				"v1": 16.0, "gravity": Vector2(0, 220), "radius": 22.0, "s0": 0.8, "s1": 1.1}))
	for k in 3:
		smoke_puff(Vector2(randf_range(-16, 16), randf_range(-7, 1)), Color(0.62, 0.68, 0.7), 0.7, 1.0, Vector2(0, -8), 1.3, n)
	life(n, 0.05, 0.7, 0.4, 0.75)


# ---------------------------------------------------------------- every frame
func tick(delta: float) -> void:
	tick_marks(delta)
	tick_statuses(delta)
	tick_aura(delta)
	tick_trail()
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
	var here := {}    # T182: a cloud whose foe is gone (a new map, a sector put aside) goes with it
	for m: Dictionary in game.monsters:   # Marsh Rot: green rot drifting on the foe
		var key: int = (m["spr"] as Object).get_instance_id()
		var on: bool = m["alive"] and game.mobs.has_dot(m, "rot")   # T123: rot is in m["dots"]
		if on and not rot_fx.has(key):
			var holder := Node2D.new()   # at the foe's feet + a little, so the rot sorts in front of him
			holder.position = world(m) + Vector2(0, 6)
			game.actors.add_child(holder)
			spray(holder, Vector2(0, -30), "rot", 9, {"one_shot": false, "explode": 0.0, "life": 1.6, "add": false, "frames": 8,
					"col": Color(0.85, 1.0, 0.75, 0.85), "v0": 4.0, "v1": 12.0, "gravity": Vector2(0, -14), "radius": 14.0, "s0": 0.55, "s1": 0.9})
			rot_fx[key] = holder
		if rot_fx.has(key):
			var e: Node2D = rot_fx[key]
			if on:
				e.position = world(m) + Vector2(0, 6)
			else:
				(e.get_child(0) as CPUParticles2D).emitting = false
				later(1.7, e.queue_free)
				rot_fx.erase(key)
		here[key] = true
	for key: int in rot_fx.keys():
		if not here.has(key):
			(rot_fx[key] as Node2D).queue_free()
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
	var was := power
	power = {"iron": "fury", "ash": "cinders", "brine": "tithe"}[kind] if emp else ""   # T119b
	var root := build_buff(kind, emp)
	power = was
	return root


func build_buff(kind: String, emp: bool) -> Node2D:
	var root := Node2D.new()
	glow.add_child(root)
	var parts := {}
	var rich: bool = {"iron": game.talents.unbroken(), "ash": game.talents.burning_ward(), "brine": game.talents.salt_circle()}[kind]
	var col: Color = {"iron": GOLD, "ash": EMBER, "brine": TEAL}[kind]
	if emp:
		col = {"iron": CRIMSON, "ash": EMBER, "brine": DEEP}[kind]   # the ash ward's power colour is the ramp's
	var sig := Node2D.new()
	root.add_child(sig)
	if emp and kind == "ash":   # the power move: a dim halo the ramp keeps blue, the gas flame's edge (T119b)
		var halo := spr("glow", sig, Vector2.ZERO, Color(GAS, 0.22))
		halo.scale = Vector2.ONE * 2.4
	var s := Sprite2D.new()
	s.texture = tx("sigils")
	s.region_enabled = true
	s.region_rect = Rect2(96 if rich else 0, {"iron": 0, "ash": 96, "brine": 192}[kind], 96, 96)
	s.modulate = col
	s.material = addm()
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


# ---------------------------------------------------------------- T159: the power move is ready
# The power's ramp while the power move is ready (the stacks full, an ability marked, the hero alive), else "".
func aura_ready() -> String:
	var id: String = game.skills.marked_id()
	if game.hero_dead or id == "" or game.abilities.power < int(game.class_data()["power_max"]):
		return ""
	return POWER_OF.get(id, "")


func aura_ghost(p: String) -> Sprite2D:
	if aura_shader == null:
		aura_shader = Shader.new()
		aura_shader.code = AURA_CODE
	made += 1
	var g := Sprite2D.new()
	var mat := ShaderMaterial.new()
	mat.shader = aura_shader
	var at: Array = POWER[p]["at"]
	mat.set_shader_parameter("noise", NOISE)
	mat.set_shader_parameter("style", AURA_STYLE[p])
	mat.set_shader_parameter("heat_in", AURA_HEAT[p].x)
	mat.set_shader_parameter("heat_out", AURA_HEAT[p].y)
	mat.set_shader_parameter("at", Vector4(at[0], at[1], at[2], at[3]))
	mat.set_shader_parameter("at5", at[4])
	for k in 5:
		mat.set_shader_parameter("c%d" % k, POWER[p]["cols"][k])
	g.material = mat
	glow.add_child(g)
	return g


func tick_aura(delta: float) -> void:
	var p := aura_ready()
	if not aura.is_empty() and (not is_instance_valid(aura["ghost"]) or (p != "" and p != aura["power"])):
		drop_aura()
	if aura.is_empty():
		if p == "":
			return
		aura = {"ghost": aura_ghost(p), "power": p, "k": 1.0, "t": 0.0, "next": 0.8, "a": 0.0}
		var was := power   # the fifth stack: a flare, and a small flash at his feet in the power colour
		power = p
		flash(game.grid_to_screen(game.draw_grid) + Vector2(0, -4), AURA_SPARK[p], 0.4, 0.3, 0.08)
		power = was
	var ab = game.abilities
	aura["t"] += delta
	aura["k"] = minf(1.0, aura["k"] + delta / 0.15) if p != "" else aura["k"] - delta / 0.15
	if aura["k"] <= 0.0:   # spent, lost or gone
		drop_aura()
		return
	var t: float = aura["t"]
	var a := 0.35 + 0.1 * sin(TAU * t / AURA_PERIOD)
	a = lerpf(1.0, a, clampf((t - 0.3) / 0.25, 0.0, 1.0))
	var left: float = ab.POWER_HOLD - ab.power_idle
	if p != "" and left < 1.5:   # a stack about to be lost: it flickers and dims as a buff's sigil does
		a *= (0.35 + 0.65 * maxf(0.0, left) / 1.5) * (0.6 + 0.4 * absf(sin(left * 18.0)))
	aura["a"] = a * aura["k"]
	var g: Sprite2D = aura["ghost"]
	var hero: Sprite2D = game.hero
	# hidden when he is: not shown, in the Captain's pool (rise.gdshader), Cinder Step's ash, dead
	g.visible = hero.visible and hero.material == null and hero.self_modulate.a > 0.01 and not game.hero_dead \
			and hero.texture != null
	if not g.visible:
		return
	for prop in HERO_LOOK:
		g.set(prop, hero.get(prop))
	g.global_position = hero.global_position + Vector2(0, 0.01)
	var size: Vector2 = hero.texture.get_size()
	var r: Rect2 = hero.region_rect
	var mat: ShaderMaterial = g.material
	mat.set_shader_parameter("frame_uv", Vector4(r.position.x / size.x, r.position.y / size.y, r.end.x / size.x, r.end.y / size.y))
	mat.set_shader_parameter("amount", float(aura["a"]) * hero.self_modulate.a)
	mat.set_shader_parameter("time", t)
	if p == "":
		return
	aura["next"] -= delta
	if aura["next"] <= 0.0:
		aura_motion(p)


func drop_aura() -> void:
	if is_instance_valid(aura["ghost"]):
		(aura["ghost"] as Node).queue_free()
	aura = {}


# The class's own motion, in the power colour: a crackle along the Sellsword's blade arm, an ember off the Ashcaller's
# shoulders, a drop of brine from the Saltbinder's hand.
func aura_motion(p: String) -> void:
	var at: Vector2 = game.grid_to_screen(game.draw_grid) + Vector2(0, game.GROUND_DROP)
	var hand := Vector2(cos(deg_to_rad(float(int(game.facing)))) * 13.0, -46.0)   # his right hand, as he faces
	var was := power
	power = p
	if p == "fury":
		aura["next"] = randf_range(0.9, 1.5)
		var n := Node2D.new()
		n.position = at + hand + Vector2(0, -14)
		n.rotation = PI + randf_range(-0.2, 0.2)
		n.scale = Vector2(0.2, 0.16)
		glow.add_child(n)
		strip_flicker(n, "arc", 4, Vector2(-56, -184), CRIMSON, CRIMSON_CORE, 0.25)
		n.create_tween().tween_property(n, "position", n.position + Vector2(0, 8), 0.25)
		life(n, 0.02, 0.1, 0.13)
	elif p == "cinders":
		aura["next"] = randf_range(0.5, 0.9)
		var side := -1.0 if randf() < 0.5 else 1.0
		spray(glow, at + Vector2(side * randf_range(7.0, 13.0), -62), "spark", 1, {"col": EMBER, "v0": 10.0, "v1": 22.0,
				"spread": 30.0, "gravity": Vector2(0, -22), "damp": 0.0, "s0": 0.3, "s1": 0.45, "life": 0.9})
	else:
		aura["next"] = randf_range(1.3, 2.1)
		var n := Node2D.new()
		n.position = at + Vector2(hand.x, 2)
		game.actors.add_child(n)
		var d := spr("drop", n, Vector2(0, hand.y + 6.0), Color(0.6, 0.72, 1.25), false)
		d.scale = Vector2.ONE * 1.3
		var tw := d.create_tween()
		tw.tween_property(d, "position", Vector2(0, -2), 0.45).set_ease(Tween.EASE_IN).set_trans(Tween.TRANS_QUAD)
		tw.tween_callback(n.queue_free)
	power = was


# ---------------------------------------------------------------- T160: what he leaves behind him while it is ready
# Laid only as he walks, a mark a tile, the feet alternating: the Ashcaller's prints burn (print_burnt), the
# Sellsword's lightning strikes the floor where he stepped (strike_back), the Saltbinder's brine prints dry to salt with
# a thread of cold light from each to the next (print_wet). Light parts wear the class's ramp, soot, brine and salt the
# sun's light. When the aura goes out nothing new is laid; what is there fades as it would.
const PRINT_STORED := 2.0        # fx_print_burnt and fx_print_wet are drawn at twice the game's scale (render_fx.py)
const PRINT_SIZE := 1.5          # of a real boot, 0.3 m (owner, the target: 1.5x)
const FOOT_APART := 12.0         # px on the floor from his path to a foot
const PRINTS_MAX := 10
const ARCS_MAX := 3
const BLOOD_CORE := Color(1.0, 0.3, 0.26, 0.38)   # the arcs' thin heart: his light is on them too, so CRIMSON_CORE burnt white
const BLOOD_DARK := Color(0.2, 0.0, 0.01, 0.6)    # ... and a dark copy under them: red light on pale cobbles is orange
const STEP_FADE := 0.25          # the oldest mark goes in just under a step, before the next is laid


func new_trail(p: String) -> Dictionary:
	return {"power": p, "tile": game.player, "was": game.draw_grid, "walked": 0.5, "foot": 1.0, "path": [], "n": 0, "struck": null}


func tick_trail() -> void:
	prints = prints.filter(func(n): return is_instance_valid(n[0]) or is_instance_valid(n[1]))
	arcs = arcs.filter(func(n): return is_instance_valid(n))
	var p := aura_ready()
	if p == "":
		trail = {}
		return
	if trail.is_empty() or trail["power"] != p or game.cheb(game.player - trail["tile"]) > 1:   # a jump: Cinder Step, a rush, the pool
		trail = new_trail(p)
	trail["tile"] = game.player
	var was: Vector2 = trail["was"]
	var now: Vector2 = game.draw_grid
	trail["was"] = now
	var gone := now - was
	var far := maxf(absf(gone.x), absf(gone.y))
	var behind: Vector2 = (Vector2(game.player) - now).abs()
	if not game.moving or far <= 0.0 or maxf(behind.x, behind.y) > 1.01:   # standing, or still sliding to where he jumped
		return
	var from: float = trail["walked"]
	trail["walked"] = from + far
	var set_power := power
	power = p
	for k in range(floori(from) + 1, floori(from + far) + 1):   # a mark at each tile walked (a slow frame may cross two)
		trail_mark(was.lerp(now, (k - from) / far), gone)
	power = set_power


func trail_mark(at: Vector2, step: Vector2) -> void:
	var here: Vector2 = game.grid_to_screen(at) + Vector2(0, game.GROUND_DROP)
	var ahead: Vector2 = game.grid_to_screen(at + step.normalized() * 0.5) + Vector2(0, game.GROUND_DROP) - here
	var turn := top_angle(ahead)
	var foot: float = trail["foot"]
	trail["foot"] = -foot
	trail["n"] += 1
	var side := Vector2(-sin(turn), cos(turn) * FLAT) * FOOT_APART * foot
	var path: Array = trail["path"]
	path.append(here + side)
	if path.size() > 4:
		path.pop_front()
	match trail["power"]:
		"cinders":
			print_burnt(here + side, turn, foot)
		"tithe":
			print_wet(here + side, turn, foot)
		"fury":
			if int(trail["n"]) % 2 == 0:
				strike_back(here)


func trail_print(tex: String, cols: int, rows: int, at: Vector2, turn: float, foot: float) -> Array:   # its body, then its lights
	trail_laid += 1
	trim(prints, PRINTS_MAX)
	var out := []
	var body := flat(trail_dark, at)
	var lit := flat(trail_lit, at)
	for row in rows:
		var s := spr(tex, body if row == 0 else lit, Vector2.ZERO, Color.WHITE, row > 0)
		s.hframes = cols
		s.vframes = rows
		s.frame = row * cols
		s.rotation = turn
		s.scale = Vector2(1.0, foot) * PRINT_SIZE / PRINT_STORED
		out.append(s)
	prints.append([body, lit])
	return out


# The oldest marks fade in the last moments before the cap would be passed, so none is ever cut.
func trim(marks_: Array, most: int) -> void:
	while marks_.size() >= most:
		for n in (marks_[0] if marks_[0] is Array else [marks_[0]]):   # untyped: one of the two may be gone already
			if is_instance_valid(n):
				n.queue_free()
		marks_.pop_front()
	if marks_.size() == most - 1:
		for n in (marks_[0] if marks_[0] is Array else [marks_[0]]):
			if is_instance_valid(n):
				var tw: Tween = n.create_tween()
				tw.tween_property(n, "modulate:a", 0.0, STEP_FADE)
				tw.tween_callback(n.hide)   # its own life still runs: it must not come back


# Parts of one texture drawn together batch: the glows and threads go under the prints, not one between each two.
func under(n: Node) -> void:
	n.get_parent().move_child(n, 0)


func print_burnt(at: Vector2, turn: float, foot: float) -> void:
	var s := trail_print("print_burnt", 3, 3, at, turn, foot)   # rows: the char, it burning, its last embers
	var k := randi() % 3
	for row in 3:
		(s[row] as Sprite2D).frame = row * 3 + k
	var hot: Sprite2D = s[1]
	var last: Sprite2D = s[2]
	var lit: Node2D = hot.get_parent()
	life((s[0] as Node).get_parent(), 0.05, 1.15, 0.9)   # owner, on the target: "Brighter and short lived"
	var halo := spr("glow", trail_lit, at, Color(EMBER, 0.3))   # its heat on the stone round it
	halo.scale = Vector2(1.0, FLAT) * 0.3 * PRINT_SIZE
	under(halo)
	life(halo, 0.02, 0.05, 0.4)
	hot.modulate = Color(1.15, 0.95, 0.75, 0.0)
	last.modulate = Color(1.5, 1.2, 0.9, 1.0)
	var tw := hot.create_tween().set_parallel(true)
	tw.tween_property(hot, "modulate:a", 1.0, 0.04)
	tw.tween_property(hot, "modulate", Color(1.0, 0.72, 0.45, 0.55), 0.35).set_delay(0.12)   # it cools: its orange holds, then
	tw.tween_property(hot, "modulate:a", 0.0, 0.14).set_delay(0.47)                           # it goes, and the char shows,
	tw.tween_property(last, "modulate:a", 0.0, 0.35).set_delay(0.8)                           # its last embers through the ramp's blue
	tw.chain().tween_callback(lit.queue_free)
	light(at + Vector2(0, -4), 100.0, 0.95, EMBER, 0.95)
	if int(trail["n"]) % 2 == 0:
		later(0.1, func(): smoke_puff(at, Color(0.55, 0.52, 0.5, 0.5), 0.2, 0.8, Vector2(randf_range(-3.0, 3.0), -18.0), 1.8))


func print_wet(at: Vector2, turn: float, foot: float) -> void:
	var s := trail_print("print_wet", 5, 2, at, turn, foot)
	var brine: Sprite2D = s[0]
	var glint: Sprite2D = s[1]
	brine.create_tween().tween_property(brine, "frame", 3, 0.35).from(0).set_delay(0.1)
	brine.create_tween().tween_property(brine, "modulate", Color(1.25, 1.3, 1.3), 0.35).set_delay(0.12)   # the salt catches what light there is
	life(brine.get_parent(), 0.05, 1.15, 0.7)
	later(0.3, func() -> void:   # pale, not the power's blue: the salt reads as salt on a dark floor
		lights.append({"pos": at + Vector2(0, -4), "r": 70.0, "s": 0.5, "col": SALT_TURQ, "t": 0.0, "life": 0.9}))
	glint.create_tween().tween_property(glint, "frame", 8, 0.45).from(5).set_delay(0.1)
	glint.modulate = Color(0.7, 0.9, 1.7)
	life(glint.get_parent(), 0.04, 0.25, 0.3)
	var path: Array = trail["path"]
	if path.size() > 1:
		trim(arcs, ARCS_MAX)
		var toe := (at - path[-2] as Vector2).normalized() * 11.0   # from one print's toe to the next one's heel
		arcs.append(brine_thread(path[-2] + toe, at - toe))
		light(at + Vector2(0, -4), 95.0, 0.9, DEEP, 0.4)
	if int(trail["n"]) % 4 == 0:
		drop_ring(at)


# A drop off his hand into the newest print, which rings (fx_drop; a small ripple of the power's light).
func drop_ring(at: Vector2) -> void:
	var hand: float = -46.0
	var on := trail
	var n := Node2D.new()
	n.position = at
	game.actors.add_child(n)
	var d := spr("drop", n, Vector2(0, hand), Color(0.6, 0.72, 1.25), false)
	d.scale = Vector2.ONE * 1.3
	var tw := d.create_tween()
	tw.tween_property(d, "position", Vector2(0, -2), 0.32).set_ease(Tween.EASE_IN).set_trans(Tween.TRANS_QUAD)
	tw.tween_callback(keep(func() -> void:
		n.queue_free()
		if not is_same(trail, on):   # another map, or the power spent: nothing new
			return
		var f := flat(trail_lit, at)
		var r := spr("print_wet", f, Vector2.ZERO, Color(DEEP, 1.0))
		r.hframes = 5
		r.vframes = 2
		r.frame = 9
		r.scale = Vector2.ONE * 0.2
		r.create_tween().tween_property(r, "scale", Vector2.ONE * 0.8, 0.45).set_ease(Tween.EASE_OUT)
		life(f, 0.03, 0.1, 0.35)))


# The light running through the brine from one print to the next (fx_brine_thread): slow, wandering, never lightning.
func brine_thread(a: Vector2, b: Vector2) -> Node2D:
	var n := Node2D.new()
	n.position = a
	n.rotation = (b - a).angle() + PI / 2.0
	n.scale = Vector2(1.0, (b - a).length() / 88.0)
	var wet: Node2D = n.duplicate()   # the brine it runs in, dark under it (else blue light on a brown floor is mauve)
	trail_lit.add_child(n)
	trail_dark.add_child(wet)
	under(n)
	under(wet)
	var rows := [spr("brine_thread", n, Vector2.ZERO, Color(0.24, 0.38, 1.3)),
			spr("brine_thread", wet, Vector2.ZERO, Color(0.02, 0.035, 0.05, 0.5), false)]
	for s: Sprite2D in rows:
		s.hframes = 4
		s.centered = false
		s.offset = Vector2(-20, -92)
	var flip := -1.0 if randf() < 0.5 else 1.0
	rows[0].scale.x = flip
	rows[1].scale.x = flip
	var shape := func() -> void:
		var k: int = (rows[0].frame + 1 + randi() % 3) % 4
		for s: Sprite2D in rows:
			s.frame = k
	shape.call()
	var tw := n.create_tween().set_loops(3)
	tw.tween_interval(0.25)
	tw.tween_callback(shape)
	life(n, 0.06, 0.25, 0.3)
	life(wet, 0.05, 0.35, 0.6)
	return n


# An arc from a to b (fx_arc, as shock draws it), lying along the floor or, given a parent, leaping to it.
func floor_arc(a: Vector2, b: Vector2, wide: float, col: Color, core: Color, every: float, t: float, peak := 1.0,
		parent: Node = null) -> Node2D:
	var d := b - a
	var n := Node2D.new()
	n.position = a
	n.rotation = atan2(d.y, d.x) + PI / 2.0
	n.scale = Vector2(wide, d.length() / 176.0)
	var shade: Node2D = n.duplicate()   # the dark under it
	(trail_dark if parent == null else parent).add_child(shade)
	(trail_lit if parent == null else parent).add_child(n)
	var rows := []
	for row in [0, 0, 1]:   # its dark, its body, its heart
		var dark := rows.is_empty()
		var s := spr("arc", shade if dark else n, Vector2.ZERO, BLOOD_DARK if dark else (Color(col, 0.7) if row == 0 else core), not dark)
		s.hframes = 4
		s.vframes = 2
		s.centered = false
		s.offset = Vector2(-56, -184)
		rows.append(s)
	var shape := func() -> void:
		var k := randi() % 4
		for i in 3:
			rows[i].frame = (4 if i == 2 else 0) + k
	shape.call()
	var tw := n.create_tween().set_loops(maxi(1, ceili(t / every)))
	tw.tween_interval(every)
	tw.tween_callback(shape)
	life(n, 0.03, t * 0.5, t * 0.5, peak)
	life(shade, 0.03, t * 0.5, t * 0.5, peak)
	return n


# The Sellsword: a fork leaps from his heels to the floor about a tile and a half behind him, where he stepped; a hairline
# crack of light there, a pinch of sparks, and a low arc along the floor from the last strike to this one.
func strike_back(here: Vector2) -> void:
	var path: Array = trail["path"]
	if path.size() < 2:
		return
	trail_laid += 1
	var to: Vector2 = path[-2]
	if path.size() > 2:
		to = to.lerp(path[-3], randf_range(0.0, 0.5))
	trim(arcs, ARCS_MAX)
	var holder := Node2D.new()   # sorted by where it strikes, so it passes behind him as he walks toward the camera
	holder.position = to
	game.actors.add_child(holder)
	floor_arc(here + Vector2(0, -7) - to, Vector2.ZERO, 0.52, CRIMSON, BLOOD_CORE, 0.07, 0.2, 1.0, holder)
	arcs.append(holder)
	later(0.26, holder.queue_free)
	var way := Vector2(-1.0 if randf() < 0.5 else 1.0, 1.0) * 0.34
	for dark in [true, false]:
		var cr := spr("cracks", trail_dark if dark else trail_lit, to, BLOOD_DARK if dark else Color(CRIMSON, 0.55), not dark)
		cr.hframes = 2
		cr.frame = 1
		cr.scale = way
		life(cr, 0.02, 0.15, 0.33)
	var hit := spr("glow", trail_lit, to, Color(CRIMSON, 0.25))
	hit.scale = Vector2(0.36, 0.36 * FLAT)
	under(hit)
	life(hit, 0.02, 0.03, 0.2)
	sparks(to, CRIMSON, 6, 80.0)
	light(to, 130.0, 1.1, CRIMSON, 0.35)
	if trail["struck"] != null:
		var was: Vector2 = trail["struck"]
		var on := trail
		later(0.12, func() -> void:   # after the fork, so the path is never dark between strikes
			if not is_same(trail, on):
				return
			trim(arcs, ARCS_MAX)
			arcs.append(floor_arc(was, to, 0.4, CRIMSON, BLOOD_CORE, 0.06, 0.2, 0.9)))
	trail["struck"] = to


func clear_trail() -> void:   # main.load_map: nothing of the last map's floor
	trail = {}
	for n: Node in trail_dark.get_children() + trail_lit.get_children():
		n.queue_free()
	for a in arcs:
		if is_instance_valid(a):
			(a as Node).queue_free()
	prints.clear()
	arcs.clear()


func stone_ghost(lit: bool, tint: Color) -> Sprite2D:
	if stone_shader == null:
		stone_shader = Shader.new()
		stone_shader.code = STONE_CODE
	made += 1
	var g := Sprite2D.new()
	var mat := ShaderMaterial.new()
	mat.shader = stone_shader
	mat.set_shader_parameter("stone", tx("stone"))
	mat.set_shader_parameter("lit", 1.0 if lit else 0.0)
	mat.set_shader_parameter("tint", tint)
	g.material = mat
	return g


# ---------------------------------------------------------------- T127: the statuses (SKILLS.md section 6)
# Each lasts on the foe while it does: a coat of fx_coats mapped over his own frame (as Iron Skin's stone is), its
# light above the lighting pass, and what falls or rises off him. Poison: a wet yellow-green sheen, pulsing, and
# drips (fx_venom); scorch: char, embers glowing in its cracks, sparks rising; chill: rime (the sprite's pale tint
# stays, stones.gd); frozen: an ice shell (ICE_CODE, fx_coats' fourth cell, its rim thickest at his outline); bleed:
# dark drops (fx_blood). On the hero: leech's motes drawn to him (motes), Hagstone's holed stone over his head
# (fx_sigils' fourth row) while the barrier holds; shock's arc between two foes (shock, fx_arc).
func status_of(m: Dictionary) -> Dictionary:
	var on := {}
	if not m["alive"]:
		return on
	if float(m.get("frozen_t", 0.0)) > 0.0:
		on["frozen"] = 1.0
	elif float(m.get("chill_t", 0.0)) > 0.0:
		on["chill"] = clampf(0.55 + float(m.get("chill", 0.3)), 0.0, 1.0)
	if m.has("dots"):
		if game.mobs.has_dot(m, "poison"):
			on["poison"] = clampf(0.5 + 0.1 * game.stones.doses(m), 0.0, 1.0)
		if game.mobs.has_dot(m, "scorch"):
			on["scorch"] = 1.0
		if game.mobs.has_dot(m, "bleed"):
			on["bleed"] = 1.0
	return on


func coat_ghost(cell: int, lit: bool, ice := false) -> Sprite2D:
	var key := ("ice" if ice else "coat") + ("_add" if lit else "")
	if not coat_shaders.has(key):
		var sh := Shader.new()
		sh.code = (ICE_CODE if ice else COAT_CODE) % ("render_mode blend_add;" if lit else "")
		coat_shaders[key] = sh
	made += 1
	var g := Sprite2D.new()
	var mat := ShaderMaterial.new()
	mat.shader = coat_shaders[key]
	mat.set_shader_parameter("coat", tx("coats"))
	mat.set_shader_parameter("cell", float(cell))
	mat.set_shader_parameter("lit", 1.0 if lit else 0.0)
	g.material = mat
	(glow if lit else game.actors).add_child(g)
	return g


func status_parts(kind: String, m: Dictionary) -> Dictionary:
	var p := {"a": 0.0}
	var src: Sprite2D = m["spr"]
	var w: float = src.get_rect().size.x * absf(src.scale.x)
	match kind:
		"poison":
			p["solid"] = coat_ghost(0, false)
			p["lit"] = coat_ghost(0, true)
			p["drip"] = "venom"
		"scorch":
			p["solid"] = coat_ghost(1, false)
			p["lit"] = coat_ghost(1, true)
			p["high"] = spray(Node2D.new(), Vector2.ZERO, "spark", 5, {"one_shot": false, "explode": 0.0, "life": 0.9,
					"v0": 8.0, "v1": 26.0, "spread": 25.0, "gravity": Vector2(0, -30), "damp": 4.0, "radius": w * 0.3,
					"col": EMBER, "s0": 0.22, "s1": 0.4, "align": true})
		"chill":   # the rime: the ice shell's shader in its frost mode over the rime cell
			p["solid"] = coat_ghost(2, false, true)
			p["lit"] = coat_ghost(2, true, true)
			for part in ["solid", "lit"]:
				(p[part].material as ShaderMaterial).set_shader_parameter("rime", 1.0)
		"frozen":
			p["solid"] = coat_ghost(3, false, true)
			p["lit"] = coat_ghost(3, true, true)
		"bleed":
			p["drip"] = "blood"
			p["solid"] = coat_ghost(0, false)
			(p["solid"].material as ShaderMaterial).set_shader_parameter("tint", Color(2.3, 0.32, 0.26, 0.95))
			p["lit"] = coat_ghost(0, true)   # the wet film's glints, so the blood reads on a red coat (the art lead)
			(p["lit"].material as ShaderMaterial).set_shader_parameter("tint", Color(1.0, 0.36, 0.3, 1.0))
	if p.has("drip"):   # the drops hang off him and fall to his feet: drawn in a holder there, so in front of him
		p["holder"] = Node2D.new()
		game.actors.add_child(p["holder"])
	for key in ["low", "high"]:   # the particles' holders: drips sort in front of him, sparks glow
		if p.has(key):
			var e: CPUParticles2D = p[key]
			var holder: Node2D = e.get_parent()
			(game.actors if key == "low" else glow).add_child(holder)
	return p


func free_parts(p: Dictionary) -> void:
	for key in ["solid", "lit"]:
		if p.has(key) and is_instance_valid(p[key]):
			(p[key] as Node).queue_free()
	if p.has("holder") and is_instance_valid(p["holder"]):
		var hd: Node2D = p["holder"]
		later(0.9, func(): if is_instance_valid(hd): hd.queue_free())
	for key in ["low", "high"]:
		if p.has(key) and is_instance_valid(p[key]):
			var e: CPUParticles2D = p[key]
			e.emitting = false
			var holder := e.get_parent()
			later(1.0, func(): if is_instance_valid(holder): holder.queue_free())


func tick_statuses(delta: float) -> void:
	var seen := {}
	for m: Dictionary in game.monsters:
		var src = m.get("spr")
		if src == null or not is_instance_valid(src):
			continue
		var key: int = (src as Object).get_instance_id()
		var on := status_of(m)
		if on.is_empty() and not statuses.has(key):
			continue
		seen[key] = true
		if not statuses.has(key):
			statuses[key] = {}
		var have: Dictionary = statuses[key]
		var sp: Sprite2D = src
		var tall: float = sp.get_rect().size.y * absf(sp.scale.y)
		var feet := world(m)
		for kind: String in on.keys() + have.keys():
			if on.has(kind) and not have.has(kind):
				have[kind] = status_parts(kind, m)
			if not have.has(kind):
				continue
			var p: Dictionary = have[kind]
			var want: float = on.get(kind, 0.0)
			p["a"] = move_toward(float(p["a"]), want, delta * 4.0)
			if p["a"] <= 0.0 and want <= 0.0:
				free_parts(p)
				have.erase(kind)
				continue
			var pulse := 1.0
			if kind == "poison":   # the sickly pulse
				pulse = 0.55 + 0.45 * sin(Time.get_ticks_msec() / 1000.0 * 4.2)
			elif kind == "scorch":
				pulse = 0.8 + 0.35 * sin(Time.get_ticks_msec() / 1000.0 * 9.0 + key)
			for part in ["solid", "lit"]:
				if p.has(part):
					var gh: Sprite2D = p[part]
					for prop in HERO_LOOK:
						gh.set(prop, sp.get(prop))
					gh.global_position = sp.global_position + Vector2(0, 0.01)   # sorted just after him
					var rc := sp.get_rect()
					var sm := gh.material as ShaderMaterial
					sm.set_shader_parameter("amount", float(p["a"]) * (pulse if part == "lit" else 1.0))
					sm.set_shader_parameter("foot", Vector2(rc.get_center().x, rc.end.y))
			if p.has("drip"):
				(p["holder"] as Node2D).position = feet + Vector2(0, 3)
				p["drip_t"] = float(p.get("drip_t", 0.0)) - delta
				if p["drip_t"] <= 0.0 and float(p["a"]) > 0.5:
					p["drip_t"] = randf_range(0.08, 0.2) if kind == "bleed" else randf_range(0.2, 0.45)
					drip(p["holder"], p["drip"], sp.get_rect().size.x * absf(sp.scale.x), tall)
			if p.has("high"):
				(p["high"] as CPUParticles2D).get_parent().position = feet
				(p["high"] as CPUParticles2D).position = Vector2(0, -tall * 0.55)
	for key: int in statuses.keys():
		if not seen.has(key):
			for p: Dictionary in (statuses[key] as Dictionary).values():
				free_parts(p)
			statuses.erase(key)
	tick_ward(delta)


# One drop (fx_venom, fx_blood: hanging, drawn long, round, a droplet) swelling on him, falling to the floor at his feet
# and splashing there; both are lifted (modulate over 1), since a wet drop is seen by the hero's light on a dark floor.
func drip(hold: Node2D, tex: String, w: float, tall: float) -> void:
	var at := Vector2(randf_range(-0.2, 0.2) * w, -tall * randf_range(0.25, 0.5))
	var d := spr(tex, hold, at, Color(2.8, 1.6, 1.6) if tex == "blood" else Color(2.2, 2.2, 1.7), false)
	d.hframes = 4
	d.frame = 0
	d.scale = Vector2.ONE * (randf_range(2.2, 2.8) if tex == "blood" else randf_range(1.9, 2.5))
	var fall := -at.y
	var tw := d.create_tween()
	tw.tween_interval(randf_range(0.12, 0.3))
	tw.tween_callback(func(): d.frame = 1)
	tw.tween_property(d, "position:y", 0.0, sqrt(fall / 400.0)).set_ease(Tween.EASE_IN).set_trans(Tween.TRANS_QUAD)
	tw.tween_callback(func(): d.frame = 3; d.scale = Vector2(d.scale.x * 1.4, d.scale.y * 0.45); stain(d, tex))
	tw.tween_property(d, "modulate:a", 0.0, 0.4)
	tw.tween_callback(d.queue_free)


# Where a drop lands it leaves a stain on the floor that lingers and fades: a bleeding or poisoned foe stands in a
# spatter of his own blood or venom.
func stain(d: Sprite2D, tex: String) -> void:
	var st := spr(tex, ground, ground.to_local(d.global_position) + Vector2(randf_range(-6, 6), randf_range(-3, 3)),
			Color(1.7, 0.95, 0.95, 0.95) if tex == "blood" else Color(1.3, 1.3, 1.05, 0.7), false)
	st.hframes = 4
	st.frame = 3
	st.set_meta("stain", true)
	st.scale = Vector2(d.scale.x * randf_range(1.0, 1.4), d.scale.y * randf_range(0.8, 1.1))
	var tw := st.create_tween()
	tw.tween_interval(randf_range(2.5, 4.0))
	tw.tween_property(st, "modulate:a", 0.0, 2.0)
	tw.tween_callback(st.queue_free)


# Hagstone's barrier: its holed stone hung over the hero's head while the barrier holds, dimming as it is spent.
func tick_ward(_delta: float) -> void:
	var st = game.stones
	var up: bool = st.barrier >= 1.0 and st.barrier_t > 0.0 and not game.hero_dead
	if not up:
		if ward != null:
			ward.queue_free()
			ward = null
		return
	if ward == null:
		ward = Node2D.new()
		glow.add_child(ward)
		var s := Sprite2D.new()
		s.texture = tx("sigils")
		s.region_enabled = true
		s.region_rect = Rect2(0, 288, 96, 96)
		s.modulate = Color(0.86, 0.82, 0.72)
		s.material = add_mat
		ward.add_child(s)
		ward.set_meta("full", st.barrier)
		ward.scale = Vector2.ONE * 0.4
		ward.create_tween().tween_property(ward, "scale", Vector2.ONE, 0.25).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	ward.set_meta("full", maxf(float(ward.get_meta("full")), st.barrier))
	var bob := sin(Time.get_ticks_msec() / 1000.0 * 1.6) * 2.0
	var high := -176.0 if not buffs.is_empty() else -128.0   # above a self-buff's sigil
	ward.position = game.grid_to_screen(game.draw_grid) + Vector2(0, high + bob)
	ward.modulate.a = (0.35 + 0.65 * st.barrier / maxf(1.0, float(ward.get_meta("full")))) * clampf(st.barrier_t / 0.8, 0.0, 1.0)


# Leech (stones.gd): beads of blood-light drawn off the foe to the hero, at most a few at once.
func motes(m: Dictionary) -> void:
	var now := Time.get_ticks_msec() / 1000.0
	if now - float(m.get("mote_at", -9.0)) < 0.3 or mote_live >= 24 or game.hero_dead:
		return
	m["mote_at"] = now
	var sp = m.get("spr")
	var tall := 40.0
	if sp != null and is_instance_valid(sp):
		tall = (sp as Sprite2D).get_rect().size.y * absf((sp as Sprite2D).scale.y)
	var a: Vector2 = world(m) + Vector2(0, -tall * 0.55)
	for k in 2:
		var s := spr("mote", glow, a, Color(0.95, 0.4, 0.32, 0.9))
		s.hframes = 4
		s.frame = randi() % 4
		var halo := spr("glow", s, Vector2(0, 4), Color(0.75, 0.16, 0.1, 0.3))   # its light falling off round it
		halo.scale = Vector2.ONE * 0.45
		mote_live += 1
		var side := Vector2(randf_range(-40.0, 40.0), randf_range(-50.0, -20.0))
		var t := randf_range(0.45, 0.6)
		var fly := func(q: float) -> void:
			var b: Vector2 = game.grid_to_screen(game.draw_grid) + Vector2(0, -52)
			var c := (a + b) * 0.5 + side
			var p := a.lerp(c, q).lerp(c.lerp(b, q), q)
			var v := (c.lerp(b, q) - a.lerp(c, q))
			s.position = p
			s.rotation = atan2(v.y, v.x) - PI / 2.0   # its head at the bottom of the frame leads
			s.scale = Vector2.ONE * lerpf(1.0, 0.6, q)
		var tw := s.create_tween()
		tw.tween_interval(0.06 * k)
		tw.tween_method(fly, 0.0, 1.0, t).set_ease(Tween.EASE_IN).set_trans(Tween.TRANS_SINE)
		tw.tween_callback(func(): mote_live -= 1; s.queue_free())


# Thunder Egg: the arc from the foe hit to the next (fx_arc, stretched foot to tip), a crackle where it lands.
func shock(a: Vector2, b: Vector2) -> void:
	var col := Color(0.6, 0.45, 1.0)
	var d := b - a
	var n := Node2D.new()
	n.position = a
	n.rotation = atan2(d.y, d.x) + PI / 2.0
	var stretch := d.length() / 176.0
	n.scale = Vector2(clampf(stretch, 0.7, 1.1), stretch)
	glow.add_child(n)
	strip_flicker(n, "arc", 4, Vector2(-56, -184), col, Color(0.92, 0.88, 1.0), 0.3)
	life(n, 0.01, 0.12, 0.18)
	flash(b, Color(0.85, 0.8, 1.0), 0.35, 0.18)
	sparks(b, col, 8, 110.0)
	light(b, 140.0, 0.9, col, 0.3)
