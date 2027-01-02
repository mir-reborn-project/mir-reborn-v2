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
uniform float warp_large = 0.0;      // extra wander in big slow bulges: edges bulge and bite over several tiles
uniform float large_span = 9.0;      // T188: tiles to one copy of its noise, a bulge a sixth of it. Bulges as far out as they are wide fold
                                     // the border over itself: islands, rings and holes on every road (1.2 tiles out, 1.5 across)
// T188: grounds that grow into each other ("splat" "loose": grass, dirt, heath...). Where two of them meet the border is broken up
// at a tuft's size (tuft: tiles, about, it reaches out) and the last of it fades over loose_mix tiles, less worn dark than a hard edge;
// where paving or planks lie at the spot too, nothing changes
uniform vec4 loose_lo = vec4(0.0);
uniform vec4 loose_hi = vec4(0.0);
uniform vec4 loose_xt = vec4(0.0);
uniform float warp_mid = 0.0;        // T188: and between the two, bends of about 5 tiles (the rows of the map showed where neither reached)
uniform float loose_mix = 0.0;
uniform float tuft = 0.0;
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
// T177: fresh water's bank (the shore field's B; its A: how still): damp earth of bank_layer's photo half a tile up from the
// water, a shadow under a thin worn lip, then damp turf; a marsh's creeks (A about half) have slick mud and no lip
uniform int bank_layer = -1;
// T161 (maps with heights): the vertex colour's alpha says how far a steep face takes its photo from the side (0-0.5:
// the face's own u across the screen and its height on screen, not the plane's u and v: a bank, not stripes), or
// (1) that the triangle is a skirt under a raised edge, drawn as an upright face of face_layer's photo (rock_side)
uniform int face_layer = -1;
// T176 (maps with heights): the vertex colour is then not a colour: r the light (over BYTE_K), g the height of this side of a
// cut (over TOP_M, elevation.gd packed()), b whether a step is near. heights: the same a byte a tile, to find a step beside this spot. high_*, bare_layer:
// the map's "high" (metres; none: 0), high ground greyer and barer
uniform float heights_on = 0.0;
uniform sampler2D heights : filter_linear, repeat_disable;
// 2027-01-02: and in its G, on every map, what lies round each tile (world.gd splat_codes), so that a spot with one ground about it skips
// the blending it would come out of unchanged: bits 0-3: the one ground (+ 1) in this tile and the next ones in x and y (0: several, or
// none), 32: thinner in one of them, 64: nothing else within three tiles, further than the border can wander. In this texture because an
// eighth sampler is the last: the ninth unit is Godot's own on a phone that has sixteen.
uniform float codes_on = 0.0;
uniform float high_from = 0.0;
uniform float high_full = 0.0;
uniform int bare_layer = -1;
const float BYTE_K = 1.7;
const float TOP_M = 40.8;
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
	vec3 a = vec3(0.0);
	if (pick < 1.0) {      // (1: the second placement alone)
		a = mat_tex(i, uv).rgb;
		if (side > 0.01) a = mix(a, mat_tex(i, fs / mat_info[i].x).rgb, side);
		if (antitile <= 0.0 || pick < 0.02) return a;
	}
	vec3 b = mat_tex(i, uv + vec2(0.37, 0.71)).rgb;   // no turn: it would turn the baked light
	if (side > 0.01) b = mix(b, mat_tex(i, fs / mat_info[i].x + vec2(0.37, 0.71)).rgb, side);
	return mix(a, b, pick);
}

// The same for a spot with one ground: how fast g and fs change is handed in, worked out before any branch (a pixel beside one that took
// the other way would be given a blurred copy of the photo).
vec3 mat_alone(int i, vec2 g, float pick, float side, vec2 fs, vec4 dg, vec4 dfs) {
	float k = 0.70710678 / mat_info[i].x;      // (mat_tex's half step sharper)
	vec2 uv = g / mat_info[i].x;
	vec2 uf = fs / mat_info[i].x;
	float l = float(i);
	vec3 a = vec3(0.0);
	if (pick < 1.0) {
		a = textureGrad(grounds, vec3(uv, l), dg.xy * k, dg.zw * k).rgb;
		if (side > 0.01) a = mix(a, textureGrad(grounds, vec3(uf, l), dfs.xy * k, dfs.zw * k).rgb, side);
		if (antitile <= 0.0 || pick < 0.02) return a;
	}
	vec3 b = textureGrad(grounds, vec3(uv + vec2(0.37, 0.71), l), dg.xy * k, dg.zw * k).rgb;
	if (side > 0.01) b = mix(b, textureGrad(grounds, vec3(uf + vec2(0.37, 0.71), l), dfs.xy * k, dfs.zw * k).rgb, side);
	return mix(a, b, pick);
}

// What lies round a tile of the weight textures (see heights).
int code_at(vec2 t) {
	return int(texelFetch(heights, clamp(ivec2(floor(t)), ivec2(0), ivec2(weights_size) - 1), 0).g * 255.0 + 0.5);
}

// T176: metres of land at grid point g, off the height texture.
float land(vec2 g) {
	return texture(heights, (g + 0.5 + weights_at) / weights_size).r * TOP_M;
}

// As water.gdshader's: 0 as a wave breaks on the line, rising to 1 before the next.
float wave_cycle(vec2 g, float t) {
	float ph = texture(noise, g / 23.0 + vec2(0.31, 0.17)).b * 2.5 + texture(noise, g / 7.0).a * 0.35;
	return fract(t / 7.0 + ph);
}

void fragment() {
	vec2 g = UV;
	vec3 lit = heights_on > 0.5 ? vec3(COLOR.r * BYTE_K) : COLOR.rgb;
	// u across the screen and the height up it, in tiles (48 px each way): the photo laid flat on the screen (the
	// Surveyor, draft 1: laid by the land's own height it followed each tile's step and zig-zagged)
	vec2 fs = vec2(g.x - g.y, -world.y / 48.0);
	// and its copies' rows wandering slowly up and down across the face, so the photo's repeat reads as soft strata, not
	// level shelves (the Surveyor, draft 1) nor teeth (draft 2: a quick wander broke every band into spikes; owner: soften)
	fs.y += 1.1 * sin(fs.x * 0.29) + 0.8 * sin(fs.x * 0.11 + 1.7);   // (two slow waves: the noise texture's grain made teeth)
	float side = COLOR.a > 0.75 ? 1.0 : clamp(COLOR.a * 2.0, 0.0, 1.0);
	vec4 dg = vec4(dFdx(g), dFdy(g));
	vec4 dfs = vec4(dFdx(fs), dFdy(fs));
	if (COLOR.a > 0.75 && face_layer >= 0) {     // a skirt: rock_side upright, lit as a face
		int fl = face_layer;
		vec3 fc = mix(mat_tex(fl, fs / mat_info[fl].x).rgb, mat_tex(fl, fs / mat_info[fl].x + vec2(0.37, 0.71)).rgb,
			smoothstep(0.35, 0.65, texture(noise, fs / 40.0 + vec2(0.25, 0.6)).b) * antitile);
		float pf = (texture(noise, fs / 22.0 + vec2(0.13, 0.41)).a - 0.5) * 2.0;
		COLOR = vec4(fc * lit * (1.0 + pf * patch_strength), 1.0);
	} else {
		int here = codes_on > 0.5 ? code_at(g + 0.5 + weights_at) : 0;
		bool inside = g.x > 2.0 && g.y > 2.0 && g.x < map_size.x - 3.0 && g.y < map_size.y - 3.0;
		bool wide = here >= 64 && (inside || shore_on < 0.5);      // (past the map's edge the shore field says nothing)
		int only = wide ? (here & 15) - 1 : -1;      // the one ground here, or -1: several to weigh
		bool thin = false;
		if (wide && mat_info[only].w > 0.5) discard;      // open water, drawn below
		float own = COLOR.g * TOP_M;
		vec4 slow = vec4(0.0);
		float up = 0.0;                              // how far up the high ground (below)
		if (heights_on > 0.5) {
			slow = texture(noise, g / 17.0 + vec2(0.62, 0.35));
			if (high_full > 0.0) up = pow(clamp((own + (slow.r - 0.5) * 3.0 - high_from) / (high_full - high_from), 0.0, 1.0), 0.6);
		}
		bool fine = !wide || up > 0.0 || COLOR.b > 0.0;      // (else nothing below asks for the wander or the grain)
		vec4 n = texture(noise, g / 14.0);
		vec4 n2 = vec4(0.5);
		vec2 off = vec2(0.0);
		float grit = 0.5;
		if (fine) {
			n2 = texture(noise, g / 3.5 + vec2(0.5));
			off = ((n.rg - 0.5) * 0.65 + (n2.rg - 0.5) * 0.35) * 2.0 * warp;
			if (warp_large > 0.0) off += (texture(noise, g / large_span + vec2(0.13, 0.81)).rg - 0.5) * 2.0 * warp_large;
			off += (n.ba - 0.5) * 2.0 * warp_mid;
			grit = texture(noise, g / 1.7).r;
		}
		vec2 uv_w = (g + off + 0.5 + weights_at) / weights_size;
		vec2 uv_s = (g + 0.5 + weights_at) / weights_size;
		// No local arrays: some phone browsers' WebGL compilers reject float[8]
		// ("no default precision"), so per-material values live in vec4 groups (lo 0-3, hi 4-7, xt 8-11).
		float pick = smoothstep(0.35, 0.65, texture(noise, g / 40.0 + vec2(0.25, 0.6)).b) * antitile;

		float wat_c = 0.0;
		vec2 uv_c = uv_s;
		// No water within four tiles (the shore field is 0 there; the wander above is under 1.7): nothing below about water can show, so it is
		// not read: five of the ~24 lookups of a pixel, on most of the land. Past the map's edge the field says nothing.
		bool dry = wide || shore_on > 0.5 && inside && texture(shore, (g + 0.5) / map_size).r < 0.001;
		if (only < 0 && codes_on > 0.5 && (dry || (shore_on < 0.5 && shore_calm <= 0.0))) {
			int cw = code_at(g + off + weights_at);
			int cs = code_at(g + weights_at);
			if ((cw & 15) > 0 && (cw & 15) == (cs & 15)) {
				only = (cw & 15) - 1;
				thin = ((cw | cs) & 32) > 0;
			}
		}
		vec4 rz0 = vec4(mat_info[0].z, mat_info[1].z, mat_info[2].z, mat_info[3].z);
		vec4 rz1 = vec4(mat_info[4].z, mat_info[5].z, mat_info[6].z, mat_info[7].z);
		vec4 rz2 = vec4(mat_info[8].z, mat_info[9].z, mat_info[10].z, mat_info[11].z);
		vec3 c;
		float present = 1.0;         // how much ground there is at all
		float solid = 1.0;           // the pixel's alpha
		vec4 by = vec4(0.0);
		vec4 f_lo = vec4(0.0), f_hi = vec4(0.0), f_xt = vec4(0.0);
		float total = 1.0;
		if (only >= 0) {
			float w = 1.0;
			if (thin) {      // beside a wall or a hole: its weight alone, as below
				int k = only - (only / 4) * 4;
				float w_w = only >= 8 ? texture(weights2, uv_w)[k] : (only >= 4 ? texture(weights1, uv_w)[k] : texture(weights0, uv_w)[k]);
				float w_s = only >= 8 ? texture(weights2, uv_s)[k] : (only >= 4 ? texture(weights1, uv_s)[k] : texture(weights0, uv_s)[k]);
				if (w_w * (1.0 - mat_info[only].z) < 0.5) w_w = w_s;
				present = w_s * 0.6 + w_w * 0.4;
				w = mix(w_w, w_s, mat_info[only].z);
				if (mat_info[only].z > 0.5) w = step(0.5, w) * 1.2 * w;
			}
			if (w <= 0.003 || mat_info[only].w > 0.5) discard;
			c = mat_alone(only, g, pick, side, fs, dg, dfs);
		} else {
		vec4 wa = texture(weights0, uv_w);
		vec4 wb = texture(weights1, uv_w);
		vec4 wc = texture(weights2, uv_w);
		vec4 sa = texture(weights0, uv_s);
		vec4 sb = texture(weights1, uv_s);
		vec4 sc4 = texture(weights2, uv_s);
		if (shore_calm > 0.0 && !dry) {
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
		float got = dot(wa, 1.0 - rz0) + dot(wb, 1.0 - rz1) + dot(wc, 1.0 - rz2);      // land the wander found: none in planks, none under a block
		if (got < 0.5) { wa = sa; wb = sb; wc = sc4; }
		// T188: all loose here (1) or something hard too (0); and how far each ground's tufts reach at this spot, in ragged stretches
		// and tighter ones: two noises, one for every other ground, so no two neighbours share one
		float grown = 0.0;
		vec2 reach_t = vec2(0.0);
		if (loose_mix > 0.0) {
			grown = 1.0 - smoothstep(0.02, 0.3, dot(wa, 1.0 - loose_lo) + dot(wb, 1.0 - loose_hi) + dot(wc, 1.0 - loose_xt));
			vec2 gt = vec2(g.x * 0.8 - g.y * 0.6, g.x * 0.6 + g.y * 0.8);      // (turned: its repeat ran along the tiles)
			reach_t = ((n2.ba - 0.5) * 0.45 + (texture(noise, gt / 2.9 + vec2(0.3, 0.1)).rg - 0.5) * 0.3 + (texture(noise, gt / 1.3).gr - 0.5) * 0.25)      // (three sizes: one alone made blots a tile apart)
				* 4.0 * tuft * grown * smoothstep(0.25, 0.75, n.b) * 1.8;
		}
		vec4 sc_lo = vec4(-10.0), sc_hi = vec4(-10.0), sc_xt = vec4(-10.0);          // score per material
		vec4 cr_lo = vec4(0.0), cr_hi = vec4(0.0), cr_xt = vec4(0.0);              // colour, one channel per pair
		vec4 cg_lo = vec4(0.0), cg_hi = vec4(0.0), cg_xt = vec4(0.0);
		vec4 cb_lo = vec4(0.0), cb_hi = vec4(0.0), cb_xt = vec4(0.0);
		float top = -10.0;
		for (int q = 0; q < 3; q++) {      // four grounds at a time: most spots have none of two of the fours, which are passed over whole
			vec4 wq = q == 0 ? wa : (q == 1 ? wb : wc);
			vec4 sq = q == 0 ? sa : (q == 1 ? sb : sc4);
			vec4 most = max(wq, sq);
			if (max(max(most.x, most.y), max(most.z, most.w)) <= 0.003) continue;
			vec4 score = vec4(-10.0), cr = vec4(0.0), cg = vec4(0.0), cb = vec4(0.0);
			for (int k = 0; k < 4; k++) {
				int i = q * 4 + k;
				vec4 mi = mat_info[i];
				float w = mix(wq[k], sq[k], mi.z);
				if (shore_calm > 0.0 && mi.w > 0.5) w = 0.;     // water never competes with the land: the shore line is above
				if (mi.z > 0.5) w = step(0.5, w) * 1.2 * w;   // crisp: only where it really is
				if (w > 0.003) {
					float sc;
					vec3 m = vec3(0.0);
					if (mi.w > 0.5) {
						sc = w + 0.25 * mi.y;
					} else {
						m = mat_colour(i, g, pick, side, fs);
						float h = dot(m, vec3(0.3, 0.55, 0.15));
						sc = w + (h - 0.5) * mi.y + (k == 0 || k == 2 ? reach_t.x : reach_t.y);
					}
					score[k] = sc; cr[k] = m.r; cg[k] = m.g; cb[k] = m.b;
					top = max(top, sc);
				}
			}
			if (q == 0) { sc_lo = score; cr_lo = cr; cg_lo = cg; cb_lo = cb; }
			else if (q == 1) { sc_hi = score; cr_hi = cr; cg_hi = cg; cb_hi = cb; }
			else { sc_xt = score; cr_xt = cr; cg_xt = cg; cb_xt = cb; }
		}
		float second = -10.0;
		for (int i = 0; i < 4; i++) {
			if (sc_lo[i] < top) second = max(second, sc_lo[i]);
			if (sc_hi[i] < top) second = max(second, sc_hi[i]);
			if (sc_xt[i] < top) second = max(second, sc_xt[i]);
		}
		float fade = mix(softness, loose_mix, grown);
		f_lo = max(sc_lo - top + fade, 0.0);
		f_hi = max(sc_hi - top + fade, 0.0);
		f_xt = max(sc_xt - top + fade, 0.0);
		vec3 sum = vec3(dot(cr_lo, f_lo) + dot(cr_hi, f_hi) + dot(cr_xt, f_xt), dot(cg_lo, f_lo) + dot(cg_hi, f_hi) + dot(cg_xt, f_xt), dot(cb_lo, f_lo) + dot(cb_hi, f_hi) + dot(cb_xt, f_xt));
		total = dot(f_lo, vec4(1.0)) + dot(f_hi, vec4(1.0)) + dot(f_xt, vec4(1.0));
		float alpha = 0.0;
		for (int i = 0; i < 4; i++) {
			alpha += f_lo[i] * (1.0 - mat_info[i].w) + f_hi[i] * (1.0 - mat_info[i + 4].w) + f_xt[i] * (1.0 - mat_info[i + 8].w);
		}
		if (total <= 0.0) discard;
		c = sum / total;
		solid = alpha / total;
		// grime where two grounds meet: trodden mud, moss, wet sand at the waterline
		float border = 1.0 - smoothstep(0.0, edge_width, top - second);
		c = mix(c, c * vec3(0.62, 0.58, 0.52), border * edge_grime * (1.0 - 0.75 * grown) * (0.6 + 0.8 * grit));
		by = shore_on > 0.5 && !dry ? texture(shore, uv_c) : vec4(0.0);
		float beach = shore_on > 0.5 && !dry ? (1.0 - by.b) * clamp((dot(f_lo, beach_lo) + dot(f_hi, beach_hi) + dot(f_xt, beach_xt)) / total, 0.0, 1.0) : 0.0;
		c *= 1.0 - 0.28 * shore_calm * smoothstep(0.04, 0.45, wat_c) * (0.7 + 0.6 * grit) * (1.0 - beach) * (1.0 - by.b);   // wet edge along the water
		if (beach > 0.0) {
			float inland = 4.0 - by.r * 14.0;   // tiles up the beach from the water line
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
		present = dot(sa + sb + sc4, vec4(1.0)) * 0.6 + dot(wa + wb + wc, vec4(1.0)) * 0.4;
		}
		c *= 1.0 - wall_shadow * (1.0 - smoothstep(0.45, 1.0, present)) * (0.75 + 0.5 * grit);
		// large damp/dry patches: darker and slightly greener, or paler and warmer
		float p = (texture(noise, g / 22.0 + vec2(0.13, 0.41)).a - 0.5) * 2.0;
		c *= 1.0 + p * patch_strength;
		c = mix(c, c * vec3(0.94, 1.0, 0.9), clamp(-p, 0.0, 1.0) * 0.5);
		if (heights_on > 0.5) {
			lit = 1.0 + (lit - 1.0) * (0.65 + 0.7 * mix(slow.b, n.a, 0.5));      // the slope's light broken a little: no ruled edge to a bank
			if (up > 0.0) {      // high ground: green goes to straw, then grey; all of it drains and pales; stones show
				float lum = dot(c, vec3(0.3, 0.55, 0.15));
				float green = clamp((c.g - max(c.r, c.b)) * 14.0, 0.0, 1.0);
				vec3 dry = lum * mix(vec3(1.17, 1.02, 0.68), vec3(1.05, 1.0, 0.85), smoothstep(0.5, 1.0, up));
				c = mix(c, dry, green * smoothstep(0.0, 0.5, up) * 0.8);
				c = mix(c, lum * vec3(1.04, 1.0, 0.92), 0.33 * up);
				c *= pow(max(lum, 0.06) / 0.5, -0.5 * up);      // paler by its darks: bleached, and the photo's speckle softer
				// broad dun patches, damp and peat, so a top is not one pale sheet
				vec2 gp = g + off * 2.2 + (n2.rg - 0.5) * 1.6;
				float peat = texture(noise, gp / 53.0 + vec2(0.1, 0.44)).r * 0.4 + texture(noise, gp / 19.0 + vec2(0.4, 0.9)).g * 0.35 + grit * 0.1 + (0.5 - lum) * 0.3;
				c *= mix(vec3(1.0), vec3(0.72, 0.66, 0.58), smoothstep(0.38, 0.78, peat) * up * 0.62);
				if (bare_layer >= 0 && up > 0.15) {      // the stones through it, in ragged patches (by the photo's own shapes: slanted bars)
					vec3 b = mat_colour(bare_layer, g, pick, side, fs);
					float bl = dot(b, vec3(0.3, 0.55, 0.15));
					float spot = texture(noise, (g + off * 1.5) / 9.0 + vec2(0.55, 0.15)).b * 0.45 + n2.b * 0.35 + grit * 0.2 + (bl - 0.4) * 0.25;
					c = mix(c, mix(b, vec3(bl), 0.6) + 0.05 * up, smoothstep(0.0, 0.16, spot - mix(0.82, 0.68, up)) * 0.7);
				}
			}
			if (COLOR.b > 0.0) {
				// a step's foot: land that stands well above this spot to its north or west (the only ways a face can stand) darkens
				// it, near, two tiles off and faintly four, both ways at once in a turn; its lip: ground that drops away in front is
				// worn pale, here and there
				vec2 gw = g + off * 0.6;
				vec4 over = vec4(land(gw - vec2(0.7, 0.0)), land(gw - vec2(0.0, 0.7)), land(gw - vec2(1.9, 0.0)), land(gw - vec2(0.0, 1.9))) - own;
				vec4 foot = clamp((over - vec4(1.3, 1.3, 1.8, 1.8)) / 4.0, 0.0, 1.0);
				float fx = foot.x * 0.5 + foot.z * 0.5;
				float fy = foot.y * 0.5 + foot.w * 0.5;
				float far = max(land(gw - vec2(4.2, 0.0)), land(gw - vec2(0.0, 4.2))) - own;
				c *= (1.0 - 0.5 * (1.0 - (1.0 - fx) * (1.0 - fy)) * (1.0 - side)) * (1.0 - 0.2 * clamp((far - 1.8) / 2.5, 0.0, 1.0) * (1.0 - side));
				float drop = own - min(land(gw + vec2(0.9, 0.0)), land(gw + vec2(0.0, 0.9)));
				float lip = smoothstep(1.2, 2.4, drop) * smoothstep(0.3, 0.62, n2.a * 0.6 + grit * 0.4);
				c = mix(c, dot(c, vec3(0.3, 0.55, 0.15)) * vec3(1.3, 1.2, 0.98) + 0.02, lip * 0.7 * (1.0 - side));
			}
		}
		if (by.b > 0.0 && by.r > 0.11) {      // T177: within two and a half tiles of fresh water
			float up_b = 4.0 - by.r * 14.0;      // tiles up from the water line
			float marsh = smoothstep(0.1, 0.35, by.a) * (1.0 - smoothstep(0.6, 0.9, by.a));
			vec2 e = vec2(0.5, 0.0) / map_size;
			float gx = (texture(shore, uv_c + e.xy).r - texture(shore, uv_c - e.xy).r) * 14.0;      // + the bank faces +x, in shade
			float gy = (texture(shore, uv_c + e.yx).r - texture(shore, uv_c - e.yx).r) * 14.0;      // + it faces +y, the sun
			float face = clamp(max(gx, gy), 0.0, 1.0);      // the camera sees its side; one that faces away shows its lip and little else
			float wob = texture(noise, g / 5.0 + vec2(0.15, 0.55)).g * 0.65 + n2.b * 0.35;
			float rim = mix(0.16, 0.5, face) * (0.6 + 0.8 * wob);
			vec3 earth = bank_layer >= 0 ? mat_colour(bank_layer, g, pick, side, fs) : c * 0.6;
			earth = earth * mix(0.62, 1.05, clamp(up_b / rim, 0.0, 1.0)) * mix(0.85, 1.25, clamp(gy, 0.0, 1.0));
			float cut = (1.0 - smoothstep(rim - 0.05, rim + 0.02, up_b)) * (1.0 - marsh);
			float dark = smoothstep(rim - 0.2, rim - 0.04, up_b) * cut * (0.35 + 0.65 * face);
			float lk = (up_b - rim - 0.07) / 0.07;
			float lip = exp(-lk * lk) * (1.0 - marsh) * (0.45 + 0.55 * smoothstep(0.35, 0.6, grit)) * mix(0.55, 1.0, clamp(gy, 0.0, 1.0));
			float damp = 1.0 - smoothstep(rim, rim + 0.35 + 0.6 * wob, up_b);
			vec3 b = c * mix(vec3(1.0), vec3(0.66, 0.63, 0.58), damp * (1.0 - marsh));
			b = mix(b, mix(b, earth, 0.8), cut) * (1.0 - 0.42 * dark);
			vec3 worn = c * 1.55 + vec3(0.085, 0.077, 0.058);
			worn *= min(1.0, 0.36 / max(dot(worn, vec3(0.3, 0.55, 0.15)), 0.01));      // (never pale: over the light earth it was the old torn rim again)
			b = mix(b, worn, lip * 0.9);
			float slick = marsh * (1.0 - smoothstep(0.1, 0.5 + 0.9 * wob, up_b));
			float sheen = smoothstep(0.45, 0.8, texture(noise, g * 1.3 + vec2(0.2, 0.9)).r);
			b = mix(b, b * vec3(0.66, 0.62, 0.56) + vec3(0.035, 0.04, 0.04) * sheen, slick);
			c = mix(c, b, by.b * (1.0 - clamp((dot(f_lo, rz0) + dot(f_hi, rz1) + dot(f_xt, rz2)) / total, 0.0, 1.0)));      // (no bank on a bridge's planks)
		}
		COLOR = vec4(c * lit, solid);   // (T161: the vertex alpha is the face's side, not the ground's)
	}
	if (past > 0.0) {      // T175: as world.gd past_fade, its edge ragged
		float out_d = max(max(-0.5 - g.x, g.x + 0.5 - map_size.x), -0.5 - g.y);
		if (out_d > 0.0) {
			out_d += (texture(noise, g / 11.0 + vec2(0.4, 0.1)).r - 0.5) * 5.0 * smoothstep(3.0, 10.0, out_d);
			COLOR.rgb *= 1.0 - smoothstep(past * 0.5, past - 1.0, out_d);
		}
	}
}
