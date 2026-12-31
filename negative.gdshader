shader_type canvas_item;
// T209: Vael enraged (the owner: "negative colour"): her picture as a photo-negative, cold and lit from inside: what was dark
// burns pale sea-green, what was pale goes to deep blue, and a light stands off her edge. `much` 0..1 is how far she has turned.
// The window over the hero is see_through.gdshader's, with the same names (painter.gd see_past_boss): one sprite wears one shader.
uniform float much = 1.0;
uniform vec2 centre;
uniform float inner = 22.0;
uniform float outer = 34.0;
uniform float min_alpha = 1.0;      // 1: no window
uniform float tall = 0.48;
uniform vec4 pale : source_color = vec4(0.86, 1.0, 0.95, 1.0);
uniform vec4 mid : source_color = vec4(0.30, 0.62, 0.60, 1.0);
uniform vec4 deep : source_color = vec4(0.02, 0.07, 0.15, 1.0);
varying vec2 world;
varying vec4 tint;

void vertex() {
	world = (MODEL_MATRIX * vec4(VERTEX, 0.0, 1.0)).xy;
	tint = COLOR;
}

float body(sampler2D pic, vec2 uv) {
	return texture(pic, uv).a;
}

void fragment() {
	vec4 c = texture(TEXTURE, UV);
	float l = dot(c.rgb, vec3(0.30, 0.59, 0.11));
	float n = 1.0 - smoothstep(0.0, 0.80, l);
	vec3 neg = n < 0.5 ? mix(deep.rgb, mid.rgb, n * 2.0) : mix(mid.rgb, pale.rgb, n * 2.0 - 1.0);
	neg += (vec3(l) - c.rgb) * 0.8;                      // the hues turned over too, faintly
	vec2 p = TEXTURE_PIXEL_SIZE;
	float a = body(TEXTURE, UV + p * vec2(2.0, 0.0)) + body(TEXTURE, UV - p * vec2(2.0, 0.0)) + body(TEXTURE, UV + p * vec2(0.0, 2.0)) + body(TEXTURE, UV - p * vec2(0.0, 2.0));
	float b = body(TEXTURE, UV + p * vec2(4.0, 4.0)) + body(TEXTURE, UV - p * vec2(4.0, 4.0)) + body(TEXTURE, UV + p * vec2(4.0, -4.0)) + body(TEXTURE, UV - p * vec2(4.0, -4.0));
	neg += pale.rgb * (1.0 - a * 0.25) * 0.8;            // her edge burns
	float glow = (a * 0.6 + b * 0.4) * 0.25 * (1.0 - c.a) * 0.55;
	vec4 o = vec4(mix(c.rgb, neg, much), c.a);
	o = vec4(mix(pale.rgb, o.rgb, c.a / max(c.a + glow * much, 0.001)), min(1.0, c.a + glow * much));
	vec2 d = world - centre;
	d.y *= tall;
	COLOR = o * tint;
	COLOR.a *= mix(min_alpha, 1.0, smoothstep(inner, outer, length(d)));
}
