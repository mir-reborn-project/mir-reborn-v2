shader_type canvas_item;
// Splat-blended ground: one pass draws every ground type in a chunk, so borders
// are organic instead of following the tile diamonds.
//
// The mesh's UV is the grid position (tile t's centre is at UV = t). Which ground
// covers each tile is stored in two small weight textures (one texel per tile,
// RGBA = materials 0-3, 4-7 and 8-11), read with bilinear filtering so weights fall off
// smoothly between tile centres. At a border:
//   - the lookup point is nudged by noise, so the line wanders ("warp");
//   - each material's own brightness acts as its height ("relief"): cobbles rise
//     over grass, grass fills the mortar, sand fills hollows;
//   - "rigid" materials (planks) skip the warp and keep straight, crisp ends.
// Large, soft light/dark patches and a second, rotated texture placement hide
// tiling. Next to tiles with no ground at all (walls, cliffs, hedges) the floor
// darkens: a contact shadow. Water is drawn underneath (water.gdshader); here it
// is transparent.
// Set up by main.gd (build_splat); tuned per map in data/maps.gd ("splat").

uniform sampler2D weights0 : filter_linear, repeat_disable;
uniform sampler2D weights1 : filter_linear, repeat_disable;
uniform sampler2D weights2 : filter_linear, repeat_disable;
uniform sampler2D noise : filter_linear, repeat_enable;
uniform vec2 map_size = vec2(1.0);
uniform vec2 weights_at = vec2(0.0);    // T175: how far past the map's top-left tile the weight textures begin, and their size (tiles)
uniform vec2 weights_size = vec2(1.0);
uniform float past = 0.0;               // T175: tiles the land runs on past the west, north and east edges, dark by the last
uniform sampler2DArray grounds : filter_linear_mipmap, repeat_enable;   // one layer per ground
uniform vec4 mat_info[12];   // x: tiles covered by one copy, y: relief (how much its own
                            // brightness decides borders), z: rigid (1 = no warp, crisp
                            // edge: planks), w: water (1 = transparent, drawn below)
uniform float warp = 0.4;            // tiles the border may wander
uniform float warp_large = 0.0;      // extra wander in big slow bulges (noise at 1/9 a tile): edges bulge and bite over several tiles
uniform float softness = 0.14;       // width of the final cross-fade
uniform float patch_strength = 0.12; // large light/dark patches
uniform float antitile = 1.0;
uniform float edge_grime = 0.6;      // darkening along borders (worn edges, wet shore)
uniform float edge_width = 0.7;
uniform float shore_calm = 0.0;      // T93: 1 = a clean shore: the water line is decided by a lookup that hardly wanders, so no sand
                                     // islands in the water and no pools in the sand; land borders still warp as before
uniform float shore_warp = 0.2;      // tiles the clean shoreline may wander (slightly ragged)
uniform sampler2D river : filter_linear, repeat_disable;      // T192: as water.gdshader's; G: a river's banks wander further
uniform float river_on = 0.0;
uniform float wall_shadow = 0.5;     // darkening where the ground meets a wall/cliff (no ground)
// T96: the shore field (world.gd build_shore; R: tiles from the water line, -4..+10) and which grounds are a beach
// ("splat" "beach"): on a beach a wet band above the water line, darker and glossier, and the swash running up it
// as each wave breaks, its foamy edge at the reach, in step with water.gdshader's foam
uniform float shore_on = 0.0;
uniform sampler2D shore : filter_linear, repeat_disable;
uniform vec4 beach_lo = vec4(0.0);
uniform vec4 beach_hi = vec4(0.0);
uniform vec4 beach_xt = vec4(0.0);
// T161 (maps with heights): the vertex colour's alpha says how far a steep face takes its photo from the side (0-0.5:
// the face's own u across the screen and its height on screen, not the plane's u and v: a bank, not stripes), or
// (1) that the triangle is a skirt under a raised edge, drawn as an upright face of face_layer's photo (rock_side)
uniform int face_layer = -1;
varying vec2 world;   // the mesh's own position: screen px, before the camera

void vertex() {
	world = VERTEX;
}

vec4 mat_tex(int i, vec2 uv) {
	return texture(grounds, vec3(uv, float(i)), -0.5);
}

// One material at grid point g, mixing two placements of its texture by coarse noise; on a steep face (side > 0) the
// same photo laid from the side, at fs: the face's u and its height in tiles.
vec3 mat_colour(int i, vec2 g, float pick, float side, vec2 fs) {
	vec2 uv = g / mat_info[i].x;
	vec3 a = mat_tex(i, uv).rgb;
	if (side > 0.01) a = mix(a, mat_tex(i, fs / mat_info[i].x).rgb, side);
	if (antitile <= 0.0 || pick < 0.02) return a;
	vec3 b = mat_tex(i, uv + vec2(0.37, 0.71)).rgb;   // no turn: it would turn the baked light
	if (side > 0.01) b = mix(b, mat_tex(i, fs / mat_info[i].x + vec2(0.37, 0.71)).rgb, side);
	return mix(a, b, pick);
}

// As water.gdshader's: 0 as a wave breaks on the line, rising to 1 before the next.
float wave_cycle(vec2 g, float t) {
	float ph = texture(noise, g / 23.0 + vec2(0.31, 0.17)).b * 2.5 + texture(noise, g / 7.0).a * 0.35;
	return fract(t / 7.0 + ph);
}

void fragment() {
	vec2 g = UV;
	// u across the screen and the height up it, in tiles (48 px each way): the photo laid flat on the screen (the
	// Surveyor, draft 1: laid by the land's own height it followed each tile's step and zig-zagged)
	vec2 fs = vec2(g.x - g.y, -world.y / 48.0);
	// and its copies' rows wandering slowly up and down across the face, so the photo's repeat reads as soft strata, not
	// level shelves (the Surveyor, draft 1) nor teeth (draft 2: a quick wander broke every band into spikes; owner: soften)
	fs.y += 1.1 * sin(fs.x * 0.29) + 0.8 * sin(fs.x * 0.11 + 1.7);   // (two slow waves: the noise texture's grain made teeth)
	float side = COLOR.a > 0.75 ? 1.0 : clamp(COLOR.a * 2.0, 0.0, 1.0);
	if (COLOR.a > 0.75 && face_layer >= 0) {     // a skirt: rock_side upright, lit as a face
		int fl = face_layer;
		vec3 fc = mix(mat_tex(fl, fs / mat_info[fl].x).rgb, mat_tex(fl, fs / mat_info[fl].x + vec2(0.37, 0.71)).rgb,
			smoothstep(0.35, 0.65, texture(noise, fs / 40.0 + vec2(0.25, 0.6)).b) * antitile);
		float pf = (texture(noise, fs / 22.0 + vec2(0.13, 0.41)).a - 0.5) * 2.0;
		COLOR = vec4(fc * COLOR.rgb * (1.0 + pf * patch_strength), 1.0);
	} else {
		vec4 n = texture(noise, g / 14.0);
		vec4 n2 = texture(noise, g / 3.5 + vec2(0.5));
		vec2 off = ((n.rg - 0.5) * 0.65 + (n2.rg - 0.5) * 0.35) * 2.0 * warp;
		off += (texture(noise, g / 9.0 + vec2(0.13, 0.81)).rg - 0.5) * 2.0 * warp_large;
		vec2 uv_w = (g + off + 0.5 + weights_at) / weights_size;
		vec2 uv_s = (g + 0.5 + weights_at) / weights_size;
		vec4 wa = texture(weights0, uv_w);
		vec4 wb = texture(weights1, uv_w);
		vec4 wc = texture(weights2, uv_w);
		vec4 sa = texture(weights0, uv_s);
		vec4 sb = texture(weights1, uv_s);
		vec4 sc4 = texture(weights2, uv_s);
		// No local arrays: some phone browsers' WebGL compilers reject float[8]
		// ("no default precision"), so per-material values live in vec4 groups (lo 0-3, hi 4-7, xt 8-11).
		float pick = smoothstep(0.35, 0.65, texture(noise, g / 40.0 + vec2(0.25, 0.6)).b) * antitile;

		float wat_c = 0.0;
		vec2 uv_c = uv_s;
		if (shore_calm > 0.0) {
			vec2 off_s = ((n.rg - 0.5) * 0.65 + (n2.rg - 0.5) * 0.35) * 2.0 * shore_warp;
			if (river_on > 0.5) off_s += (texture(noise, g / 37.0 + vec2(0.21, 0.67)).rg - 0.5) * 1.5 * texture(river, (g + 0.5) / map_size).g;
			uv_c = (g + off_s + 0.5) / map_size;
			vec2 uv_l = (g + off_s + 0.5 + weights_at) / weights_size;
			vec4 ca = texture(weights0, uv_l);
			vec4 cb = texture(weights1, uv_l);
			vec4 cc = texture(weights2, uv_l);
			vec4 mw0 = vec4(mat_info[0].w, mat_info[1].w, mat_info[2].w, mat_info[3].w);
			vec4 mw1 = vec4(mat_info[4].w, mat_info[5].w, mat_info[6].w, mat_info[7].w);
			vec4 mw2 = vec4(mat_info[8].w, mat_info[9].w, mat_info[10].w, mat_info[11].w);
			wat_c = dot(ca, mw0) + dot(cb, mw1) + dot(cc, mw2);
			if (wat_c > 0.5) discard;                       // water, drawn below
			if (dot(wa, mw0) + dot(wb, mw1) + dot(wc, mw2) > 0.25) { wa = ca; wb = cb; wc = cc; }   // the wander landed in water: use the shore's own lookup
		}
		vec4 rz0 = vec4(mat_info[0].z, mat_info[1].z, mat_info[2].z, mat_info[3].z);
		vec4 rz1 = vec4(mat_info[4].z, mat_info[5].z, mat_info[6].z, mat_info[7].z);
		vec4 rz2 = vec4(mat_info[8].z, mat_info[9].z, mat_info[10].z, mat_info[11].z);
		float got = dot(wa, 1.0 - rz0) + dot(wb, 1.0 - rz1) + dot(wc, 1.0 - rz2);      // land the wander found: none in planks, none under a block
		if (got < 0.5) { wa = sa; wb = sb; wc = sc4; }
		vec4 sc_lo = vec4(-10.0), sc_hi = vec4(-10.0), sc_xt = vec4(-10.0);          // score per material
		vec4 cr_lo = vec4(0.0), cr_hi = vec4(0.0), cr_xt = vec4(0.0);              // colour, one channel per pair
		vec4 cg_lo = vec4(0.0), cg_hi = vec4(0.0), cg_xt = vec4(0.0);
		vec4 cb_lo = vec4(0.0), cb_hi = vec4(0.0), cb_xt = vec4(0.0);
		float top = -10.0;
		for (int i = 0; i < 12; i++) {
			int k = i - (i / 4) * 4;
			bool hi = i >= 4 && i < 8;
			bool xt = i >= 8;
			vec4 mi = mat_info[i];
			float w_w = xt ? wc[k] : (hi ? wb[k] : wa[k]);
			float w_s = xt ? sc4[k] : (hi ? sb[k] : sa[k]);
			float w = mix(w_w, w_s, mi.z);
			if (shore_calm > 0.0 && mi.w > 0.5) w = 0.;     // water never competes with the land: the shore line is above
			if (mi.z > 0.5) w = step(0.5, w) * 1.2 * w;   // crisp: only where it really is
			if (w > 0.003) {
				float sc;
				vec3 c = vec3(0.0);
				if (mi.w > 0.5) {
					sc = w + 0.25 * mi.y;
				} else {
					c = mat_colour(i, g, pick, side, fs);
					float h = dot(c, vec3(0.3, 0.55, 0.15));
					sc = w + (h - 0.5) * mi.y;
				}
				if (xt) { sc_xt[k] = sc; cr_xt[k] = c.r; cg_xt[k] = c.g; cb_xt[k] = c.b; }
				else if (hi) { sc_hi[k] = sc; cr_hi[k] = c.r; cg_hi[k] = c.g; cb_hi[k] = c.b; }
				else { sc_lo[k] = sc; cr_lo[k] = c.r; cg_lo[k] = c.g; cb_lo[k] = c.b; }
				top = max(top, sc);
			}
		}
		float second = -10.0;
		for (int i = 0; i < 4; i++) {
			if (sc_lo[i] < top) second = max(second, sc_lo[i]);
			if (sc_hi[i] < top) second = max(second, sc_hi[i]);
			if (sc_xt[i] < top) second = max(second, sc_xt[i]);
		}
		vec4 f_lo = max(sc_lo - top + softness, 0.0);
		vec4 f_hi = max(sc_hi - top + softness, 0.0);
		vec4 f_xt = max(sc_xt - top + softness, 0.0);
		vec3 sum = vec3(dot(cr_lo, f_lo) + dot(cr_hi, f_hi) + dot(cr_xt, f_xt), dot(cg_lo, f_lo) + dot(cg_hi, f_hi) + dot(cg_xt, f_xt), dot(cb_lo, f_lo) + dot(cb_hi, f_hi) + dot(cb_xt, f_xt));
		float total = dot(f_lo, vec4(1.0)) + dot(f_hi, vec4(1.0)) + dot(f_xt, vec4(1.0));
		float alpha = 0.0;
		for (int i = 0; i < 4; i++) {
			alpha += f_lo[i] * (1.0 - mat_info[i].w) + f_hi[i] * (1.0 - mat_info[i + 4].w) + f_xt[i] * (1.0 - mat_info[i + 8].w);
		}
		if (total <= 0.0) discard;
		vec3 c = sum / total;
		// grime where two grounds meet: trodden mud, moss, wet sand at the waterline
		float border = 1.0 - smoothstep(0.0, edge_width, top - second);
		float grit = texture(noise, g / 1.7).r;
		c = mix(c, c * vec3(0.62, 0.58, 0.52), border * edge_grime * (0.6 + 0.8 * grit));
		float beach = shore_on > 0.5 ? clamp((dot(f_lo, beach_lo) + dot(f_hi, beach_hi) + dot(f_xt, beach_xt)) / total, 0.0, 1.0) : 0.0;
		c *= 1.0 - 0.28 * shore_calm * smoothstep(0.04, 0.45, wat_c) * (0.7 + 0.6 * grit) * (1.0 - beach);   // wet edge along the water
		if (beach > 0.0) {
			float inland = 4.0 - texture(shore, uv_c).r * 14.0;   // tiles up the beach from the water line
			float cyc = wave_cycle(g, TIME);
			float reach = 0.06 + 0.62 * smoothstep(0.0, 0.12, cyc) * exp(-max(cyc - 0.12, 0.0) * 3.0);
			float top = 0.8 + (texture(noise, g / 4.0 + vec2(0.7, 0.2)).r - 0.5) * 0.35;   // the wet band's top: the highest reach, give or take
			float wet = (1.0 - smoothstep(top - 0.25, top, inland)) * beach;
			float gloss = smoothstep(0.35, 0.75, texture(noise, g * 1.3 + vec2(0.2, 0.9)).r);
			c = mix(c, c * vec3(0.6, 0.6, 0.62) + vec3(0.05, 0.065, 0.075) * (0.5 + gloss), wet);
			float film = (1.0 - smoothstep(reach - 0.06, reach, inland)) * beach;   // the swash: a thin sheet of sea over the sand
			c = mix(c, c * vec3(0.78, 0.88, 0.9) + vec3(0.02, 0.04, 0.045), film * 0.7);
			float lace = texture(noise, g * 0.9 + vec2(TIME * 0.02, 0.0)).r * 0.6 + texture(noise, g * 2.6).g * 0.4;
			float fk = (inland - reach) / 0.06;
			float fringe = exp(-fk * fk) * smoothstep(0.3, 0.5, lace + 0.1) * beach * (1.0 - smoothstep(0.75, 1.0, cyc));
			c = mix(c, vec3(0.84, 0.88, 0.86), fringe * 0.75);
		}
		// contact shadow: total ground weight drops from 1 to 0.5 across the half tile
		// next to a wall; the warped lookup makes the edge grimy rather than ruled
		float present = dot(sa + sb + sc4, vec4(1.0)) * 0.6 + dot(wa + wb + wc, vec4(1.0)) * 0.4;
		c *= 1.0 - wall_shadow * (1.0 - smoothstep(0.45, 1.0, present)) * (0.75 + 0.5 * grit);
		// large damp/dry patches: darker and slightly greener, or paler and warmer
		float p = (texture(noise, g / 22.0 + vec2(0.13, 0.41)).a - 0.5) * 2.0;
		c *= 1.0 + p * patch_strength;
		c = mix(c, c * vec3(0.94, 1.0, 0.9), clamp(-p, 0.0, 1.0) * 0.5);
		COLOR = vec4(c * COLOR.rgb, alpha / total);   // (T161: the vertex alpha is the face's side, not the ground's)
	}
	if (past > 0.0) {      // T175: as world.gd past_fade, its edge ragged
		float out_d = max(max(-0.5 - g.x, g.x + 0.5 - map_size.x), -0.5 - g.y);
		if (out_d > 0.0) {
			out_d += (texture(noise, g / 11.0 + vec2(0.4, 0.1)).r - 0.5) * 5.0 * smoothstep(3.0, 10.0, out_d);
			COLOR.rgb *= 1.0 - smoothstep(past * 0.5, past - 1.0, out_d);
		}
	}
}
