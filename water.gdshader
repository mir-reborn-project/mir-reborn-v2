// Animated water: the whole map's water is one static mesh; this drifts the
// texture and adds a slow shimmer on the GPU, so nothing is redrawn per frame.
// T96 (maps with a clean shore, "shore_calm"): shallows lighter and clearer over a
// sand bed near land, deepening to the dark sea further out, and a foam line along
// every shore that laps in and out and breaks into pieces, strongest on the open
// sea and faint in the basin. The shore field (world.gd build_shore) holds, per
// tile, the distance to the water line and how open the sea is; it is read at the
// same wandered point ground.gdshader uses for its water line, so the two meet.
// T177: foam and sand shallows are the sea's alone: fresh water is brown over its bed, dark under its banks (ground.gdshader
// draws the bank), a tarn black with peat, a marsh's creeks thick with mud.
shader_type canvas_item;

uniform vec2 drift = vec2(0.018, 0.007);   // texture repeats per second
uniform float shore_on = 0.0;
uniform sampler2D shore : filter_linear, repeat_disable;   // R: tiles from the water line, -4..+10; G: open sea; T177: B: fresh water, A: how still (1 a peat pool, half a marsh's creek)
uniform sampler2D noise : filter_linear, repeat_enable;
uniform sampler2D bed : filter_linear_mipmap, repeat_enable;   // what the shallows show (sand)
uniform float bed_on = 0.0;
uniform vec2 map_size = vec2(1.0);
uniform float past = 0.0;          // T175: tiles the land runs on past the map's west, north and east edges: the sea darkens with it
uniform float span = 8.0;          // tiles one copy of the water texture covers (the mesh's UV is grid / span)
uniform float bed_span = 3.0;
uniform float shore_warp = 0.2;    // as ground.gdshader's, so the foam sits on its water line
uniform float calm = 0.5;          // how much of the texture's own light and dark is kept (its blotches)
uniform vec3 deep = vec3(0.11, 0.185, 0.2);    // the texture's mean: the open sea's colour as before
uniform vec3 shallow = vec3(0.2, 0.31, 0.29);
uniform vec3 foam_col = vec3(0.86, 0.9, 0.88);
// T192 (a map with "river_flow", tools/riverflow.py): R: how white a river runs (0 no river, 0.1 a still reach, 1 under a
// fall), G: how far its banks wander, B: which way it runs (0.5: +y). A river is darker in its middle over a bed of stones,
// drawn out in strands the way it runs, and boils below a fall, the froth carried off and broken up down the pool.
uniform sampler2D river : filter_linear, repeat_disable;
uniform float river_on = 0.0;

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

// The noise drawn out along the current: four looks at it down the stream, moved on by `t` tiles.
// x: broad strands, y: finer ones, z: the grain that tears froth to lace.
vec3 strands(vec2 g, vec2 dir, float t) {
	vec2 q = g - dir * t;
	float a = 1.0 - abs(2.0 * textureLod(noise, q * 0.85 + vec2(0.37, 0.11), 0.0).b - 1.0);
	float b = 1.0 - abs(2.0 * textureLod(noise, q * 2.3, 0.0).a - 1.0);
	vec3 s = vec3(0.0, 0.0, 4.0 * (a * 0.55 + b * 0.45));
	for (int i = 0; i < 4; i++) {
		s.x += textureLod(noise, (g + dir * (float(i) * 0.17 - t)) / 4.6, 0.0).r;
		s.y += textureLod(noise, (g + dir * (float(i) * 0.07 - t)) / 1.7, 0.0).g;
	}
	return s * 0.25;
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
		vec3 fl = river_on > 0.5 ? texture(river, (g + 0.5) / map_size).rgb : vec3(0.0);
		vec2 off_s = ((n.rg - 0.5) * 0.65 + (n2.rg - 0.5) * 0.35) * 2.0 * shore_warp;
		if (fl.g > 0.0) off_s += (texture(noise, g / 37.0 + vec2(0.21, 0.67)).rg - 0.5) * 1.5 * fl.g;      // (as ground.gdshader)
		vec2 uv_c = (g + off_s + 0.5) / map_size;
		vec4 sh = texture(shore, uv_c);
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
		float runs = smoothstep(0.02, 0.09, fl.r);
		float rv = max(runs, sh.b);
		if (rv > 0.0) {
			float churn = clamp((fl.r - 0.1) / 0.9, 0.0, 1.0);
			float th = (fl.b - 0.5) * 3.14159 * runs;
			float still = sh.a;
			vec2 dir = vec2(sin(th), cos(th));
			// (two turns of the same drift, each fading out before it starts again, or a bend would shear it to threads)
			float p0 = fract(TIME * 0.36);
			float p1 = fract(p0 + 0.5);
			vec3 st = mix(strands(g, dir, p0 * 2.6 * (1.0 - still)), strands(g + vec2(1.7, 0.9), dir, p1 * 2.6 * (1.0 - still)), abs(1.0 - 2.0 * p0));
			float s = clamp((st.x - 0.5) * 2.1 + 0.5, 0.0, 1.0);
			float fine = clamp((st.y - 0.5) * 2.0 + 0.5, 0.0, 1.0);
			float stones = smoothstep(0.4, 0.72, texture(noise, g / 5.0 + vec2(0.3, 0.7)).b);
			vec3 low = bed_c * mix(vec3(0.66, 0.68, 0.62), vec3(0.68, 0.59, 0.5), sh.b) * mix(mix(1.12, 1.04, sh.b), mix(0.62, 0.74, sh.b), stones);
			vec3 mid = mix(vec3(0.105, 0.18, 0.18), vec3(0.118, 0.143, 0.122), sh.b);
			vec3 rc = mix(low, mid, smoothstep(0.15, mix(1.5, 2.3, sh.b), d)) * mix(0.78 + 0.44 * s, 0.86 + 0.2 * s + 0.12 * fine, sh.b);
			rc = mix(rc, mid * 0.72, 0.6 * smoothstep(1.6, 3.4, d));      // the hole a fall digs
			// (T180: hardly any over deep water: on the dark each strand's pale crest stood out as a floating sliver)
			rc += foam_col * mix(0.09, 0.05 + 0.05 * fine, sh.b) * smoothstep(0.7, 0.95, s) * (1.0 - 0.92 * smoothstep(1.4, 2.3, d) * sh.b);
			rc = mix(rc, vec3(0.25, 0.345, 0.335), 0.75 * churn);         // (green and cloudy with air)
			if (still > 0.0) {
				float tarn = smoothstep(0.55, 0.95, still);
				vec3 peat = mix(mix(vec3(0.205, 0.19, 0.142), vec3(0.158, 0.174, 0.142), smoothstep(0.0, 1.6, d)),
					mix(vec3(0.135, 0.112, 0.082), vec3(0.088, 0.1, 0.105), smoothstep(0.0, 1.7, d)), tarn);
				peat += vec3(0.045, 0.054, 0.06) * mix(0.55, 0.85, tarn) * smoothstep(0.35, 0.95, s) * smoothstep(0.3, 1.6, d);      // (the sky in it)
				rc = mix(rc, peat * (0.9 + 0.2 * fine), smoothstep(0.0, 0.4, still));
			}
			if (sh.b > 0.0) {      // the bank over it: its shadow falls away from the sun (+y), a face turned from the sun darkens it too
				vec2 e = vec2(0.5, 0.0) / map_size;
				float gx = (texture(shore, uv_c + e.xy).r - texture(shore, uv_c - e.xy).r) * 14.0;
				float gy = (texture(shore, uv_c + e.yx).r - texture(shore, uv_c - e.yx).r) * 14.0;
				float under = 0.3 + 0.7 * clamp(max(-gy, gx * 0.8), 0.0, 1.0);
				rc *= 1.0 - 0.48 * under * (1.0 - smoothstep(0.05, 0.6, d)) * sh.b * (1.0 - 0.7 * smoothstep(0.1, 0.35, still) * (1.0 - smoothstep(0.6, 0.9, still)));
			}
			float froth = churn * (0.12 + 0.55 * s + 0.35 * fine);
			rc = mix(rc, vec3(0.66, 0.71, 0.69), 0.8 * smoothstep(0.98 - froth, 1.3 - froth, st.z));
			c = mix(c, rc, rv);
			strength *= (1.0 - 0.72 * runs) * (1.0 - sh.b);
		}
		c = mix(c, foam_col, clamp(line * 0.85 + roll * 0.7, 0.0, 1.0) * strength);
	}
	if (past > 0.0) {
		float out_d = max(max(-0.5 - grid.x, grid.x + 0.5 - map_size.x), -0.5 - grid.y);
		if (out_d > 0.0) {
			out_d += (texture(noise, grid / 11.0 + vec2(0.4, 0.1)).r - 0.5) * 5.0 * smoothstep(3.0, 10.0, out_d);
			c *= 1.0 - smoothstep(past * 0.5, past - 1.0, out_d);
		}
	}
	COLOR = vec4(c, 1.0);
}
