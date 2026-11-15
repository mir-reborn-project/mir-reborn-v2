shader_type canvas_item;
// Splat-blended ground: one pass draws every ground type in a chunk, so borders
// are organic instead of following the tile diamonds.
//
// The mesh's UV is the grid position (tile t's centre is at UV = t). Which ground
// covers each tile is stored in two small weight textures (one texel per tile,
// RGBA = materials 0-3 and 4-7), read with bilinear filtering so weights fall off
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
uniform sampler2D noise : filter_linear, repeat_enable;
uniform vec2 map_size = vec2(1.0);
uniform sampler2D ground0 : filter_linear, repeat_enable;
uniform sampler2D ground1 : filter_linear, repeat_enable;
uniform sampler2D ground2 : filter_linear, repeat_enable;
uniform sampler2D ground3 : filter_linear, repeat_enable;
uniform sampler2D ground4 : filter_linear, repeat_enable;
uniform sampler2D ground5 : filter_linear, repeat_enable;
uniform sampler2D ground6 : filter_linear, repeat_enable;
uniform sampler2D ground7 : filter_linear, repeat_enable;
uniform float span[8];       // tiles covered by one copy of each texture
uniform float relief[8];     // how much each material's own brightness decides borders
uniform float rigid[8];      // 1 = no warp, crisp edge (planks)
uniform float is_water[8];   // 1 = transparent (water.gdshader draws it below)
uniform float warp = 0.4;            // tiles the border may wander
uniform float softness = 0.14;       // width of the final cross-fade
uniform float patch_strength = 0.12; // large light/dark patches
uniform float antitile = 1.0;
uniform float edge_grime = 0.6;      // darkening along borders (worn edges, wet shore)
uniform float edge_width = 0.7;
uniform float wall_shadow = 0.5;     // darkening where the ground meets a wall/cliff (no ground)

vec4 mat_tex(int i, vec2 uv) {
	if (i == 0) return texture(ground0, uv);
	if (i == 1) return texture(ground1, uv);
	if (i == 2) return texture(ground2, uv);
	if (i == 3) return texture(ground3, uv);
	if (i == 4) return texture(ground4, uv);
	if (i == 5) return texture(ground5, uv);
	if (i == 6) return texture(ground6, uv);
	return texture(ground7, uv);
}

// One material at grid point g, mixing two placements of its texture by coarse noise.
vec3 mat_colour(int i, vec2 g, float pick) {
	vec2 uv = g / span[i];
	vec3 a = mat_tex(i, uv).rgb;
	if (antitile <= 0.0 || pick < 0.02) return a;
	mat2 rot = mat2(vec2(0.799, 0.602), vec2(-0.602, 0.799));   // ~37 degrees
	vec3 b = mat_tex(i, rot * uv + vec2(0.37, 0.71)).rgb;
	return mix(a, b, pick);
}

void fragment() {
	vec2 g = UV;
	vec4 n = texture(noise, g / 14.0);
	vec4 n2 = texture(noise, g / 3.5 + vec2(0.5));
	vec2 off = ((n.rg - 0.5) * 0.65 + (n2.rg - 0.5) * 0.35) * 2.0 * warp;
	vec2 uv_w = (g + off + 0.5) / map_size;
	vec2 uv_s = (g + 0.5) / map_size;
	vec4 wa = texture(weights0, uv_w);
	vec4 wb = texture(weights1, uv_w);
	vec4 sa = texture(weights0, uv_s);
	vec4 sb = texture(weights1, uv_s);
	float ww[8] = float[8](wa.r, wa.g, wa.b, wa.a, wb.r, wb.g, wb.b, wb.a);
	float ws[8] = float[8](sa.r, sa.g, sa.b, sa.a, sb.r, sb.g, sb.b, sb.a);
	float pick = smoothstep(0.35, 0.65, texture(noise, g / 40.0 + vec2(0.25, 0.6)).b) * antitile;

	vec3 col[8];
	float score[8];
	float top = -10.0;
	for (int i = 0; i < 8; i++) {
		float w = mix(ww[i], ws[i], rigid[i]);
		if (rigid[i] > 0.5) w = step(0.5, w) * 1.2 * w;   // crisp: only where it really is
		score[i] = -10.0;
		if (w > 0.003) {
			if (is_water[i] > 0.5) {
				col[i] = vec3(0.0);
				score[i] = w + 0.25 * relief[i];
			} else {
				col[i] = mat_colour(i, g, pick);
				float h = dot(col[i], vec3(0.3, 0.55, 0.15));
				score[i] = w + (h - 0.5) * relief[i];
			}
			top = max(top, score[i]);
		}
	}
	float second = -10.0;
	for (int i = 0; i < 8; i++) {
		if (score[i] < top) second = max(second, score[i]);
	}
	vec3 sum = vec3(0.0);
	float total = 0.0;
	float alpha = 0.0;
	for (int i = 0; i < 8; i++) {
		float f = max(score[i] - top + softness, 0.0);
		sum += col[i] * f;
		total += f;
		alpha += f * (1.0 - is_water[i]);
	}
	if (total <= 0.0) discard;
	vec3 c = sum / total;
	// grime where two grounds meet: trodden mud, moss, wet sand at the waterline
	float border = 1.0 - smoothstep(0.0, edge_width, top - second);
	float grit = texture(noise, g / 1.7).r;
	c = mix(c, c * vec3(0.62, 0.58, 0.52), border * edge_grime * (0.6 + 0.8 * grit));
	// contact shadow: total ground weight drops from 1 to 0.5 across the half tile
	// next to a wall; the warped lookup makes the edge grimy rather than ruled
	float present = dot(sa + sb, vec4(1.0)) * 0.6 + dot(wa + wb, vec4(1.0)) * 0.4;
	c *= 1.0 - wall_shadow * (1.0 - smoothstep(0.45, 1.0, present)) * (0.75 + 0.5 * grit);
	// large damp/dry patches: darker and slightly greener, or paler and warmer
	float p = (texture(noise, g / 22.0 + vec2(0.13, 0.41)).a - 0.5) * 2.0;
	c *= 1.0 + p * patch_strength;
	c = mix(c, c * vec3(0.94, 1.0, 0.9), clamp(-p, 0.0, 1.0) * 0.5);
	COLOR = vec4(c, alpha / total) * COLOR;
}
