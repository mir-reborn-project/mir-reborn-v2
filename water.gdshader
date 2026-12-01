// Animated water: the whole map's water is one static mesh; this drifts the
// texture and adds a slow shimmer on the GPU, so nothing is redrawn per frame.
// T96 (maps with a clean shore, "shore_calm"): shallows lighter and clearer over a
// sand bed near land, deepening to the dark sea further out, and a foam line along
// every shore that laps in and out and breaks into pieces, strongest on the open
// sea and faint in the basin. The shore field (world.gd build_shore) holds, per
// tile, the distance to the water line and how open the sea is; it is read at the
// same wandered point ground.gdshader uses for its water line, so the two meet.
shader_type canvas_item;

uniform vec2 drift = vec2(0.018, 0.007);   // texture repeats per second
uniform float shore_on = 0.0;
uniform sampler2D shore : filter_linear, repeat_disable;   // R: tiles from the water line, -4..+10; G: open sea
uniform sampler2D noise : filter_linear, repeat_enable;
uniform sampler2D bed : filter_linear_mipmap, repeat_enable;   // what the shallows show (sand)
uniform float bed_on = 0.0;
uniform vec2 map_size = vec2(1.0);
uniform float span = 8.0;          // tiles one copy of the water texture covers (the mesh's UV is grid / span)
uniform float bed_span = 3.0;
uniform float shore_warp = 0.2;    // as ground.gdshader's, so the foam sits on its water line
uniform float calm = 0.5;          // how much of the texture's own light and dark is kept (its blotches)
uniform vec3 deep = vec3(0.11, 0.185, 0.2);    // the texture's mean: the open sea's colour as before
uniform vec3 shallow = vec3(0.2, 0.31, 0.29);
uniform vec3 foam_col = vec3(0.86, 0.9, 0.88);

varying vec2 grid;

void vertex() {
	grid = UV * span;
	UV += drift * TIME;
}

// The swash's cycle at a point: 0 as a wave breaks on the line, rising to 1 before the next.
// The same in ground.gdshader (its wet band and the swash over the sand).
float wave_cycle(vec2 g, float t) {
	float ph = texture(noise, g / 23.0 + vec2(0.31, 0.17)).b * 2.5 + texture(noise, g / 7.0).a * 0.35;
	return fract(t / 7.0 + ph);
}

void fragment() {
	// (COLOR arrives already multiplied by the texture, so sample fresh with the drifted UV)
	vec3 tex = texture(TEXTURE, UV).rgb;
	float shimmer = 0.95 + 0.06 * sin(TIME * 1.5 + UV.x * 9.0 + UV.y * 5.0);
	vec3 c = mix(deep, tex, calm) * shimmer;
	if (shore_on > 0.5) {
		vec2 g = grid;
		vec4 n = texture(noise, g / 14.0);
		vec4 n2 = texture(noise, g / 3.5 + vec2(0.5));
		vec2 off_s = ((n.rg - 0.5) * 0.65 + (n2.rg - 0.5) * 0.35) * 2.0 * shore_warp;
		vec2 sh = texture(shore, (g + off_s + 0.5) / map_size).rg;
		float d = sh.r * 14.0 - 4.0;          // tiles out from the water line
		float open = smoothstep(0.3, 0.62, sh.g);
		// the shallows: the bed shows through near land, the colour deepens further out
		float depth = smoothstep(0.0, 5.5, d);
		vec3 bed_c = bed_on > 0.5 ? texture(bed, g / bed_span).rgb * vec3(0.62, 0.78, 0.74) : shallow;
		float clear = (1.0 - smoothstep(0.0, 2.2, d)) * mix(0.55, 0.85, open);
		vec3 sh_c = mix(shallow, bed_c, clear);
		float ripple = texture(noise, g / 2.3 + vec2(TIME * 0.035, TIME * 0.02)).r - texture(noise, g / 1.7 - vec2(TIME * 0.025, -TIME * 0.03)).g;
		sh_c *= 1.0 + ripple * 0.18;
		c = mix(sh_c, c, depth);
		// the foam: a band on the line that swells as each wave breaks and ebbs before the next,
		// and the next wave's crest rolling in from about two tiles out
		float cyc = wave_cycle(g, TIME);
		float band = 0.12 + 0.32 * smoothstep(0.0, 0.08, cyc) * exp(-max(cyc - 0.08, 0.0) * 4.0);
		float crest_at = mix(2.3, 0.15, smoothstep(0.35, 1.0, cyc));
		float ck = (d - crest_at) / 0.13;
		float crest = exp(-ck * ck) * smoothstep(0.35, 0.6, cyc) * (1.0 - smoothstep(0.9, 1.0, cyc));
		vec2 flow = vec2(TIME * 0.02, -TIME * 0.013);
		float lace = texture(noise, g * 0.9 + flow).r * 0.6 + texture(noise, g * 2.6 - flow).g * 0.4;
		float pieces = smoothstep(0.42, 0.62, texture(noise, g / 2.0 + vec2(cyc * 0.4, 0.0)).b);
		float line = (1.0 - smoothstep(band * 0.55, band, d)) * smoothstep(0.32, 0.5, lace + 0.12);
		float roll = crest * pieces * smoothstep(0.38, 0.6, lace);
		float strength = mix(0.3, 1.0, open);
		c = mix(c, foam_col, clamp(line * 0.85 + roll * 0.7, 0.0, 1.0) * strength);
	}
	COLOR = vec4(c, 1.0);
}
