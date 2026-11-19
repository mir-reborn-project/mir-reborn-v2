shader_type canvas_item;
// Liquid gauge for health and mana (UI style mock-ups, tools/mockups/).
// shape 0: round orb filled from the bottom; with split, the left half shows
// `fill` in `colour` and the right half `fill2` in `colour2`.
// shape 1: horizontal glass tube filled from the left.

uniform int shape = 0;
uniform bool split = false;
uniform float fill : hint_range(0.0, 1.0) = 0.7;
uniform float fill2 : hint_range(0.0, 1.0) = 0.5;
uniform vec4 colour : source_color = vec4(0.62, 0.05, 0.04, 1.0);
uniform vec4 colour2 : source_color = vec4(0.10, 0.20, 0.72, 1.0);

float wave(float x, float t) {
	return sin(x * 7.0 + t * 2.1) * 0.025 + sin(x * 13.0 - t * 3.3) * 0.012;
}

void fragment() {
	vec2 p = UV * 2.0 - 1.0;
	float t = TIME;
	vec3 c;
	float a = 1.0;
	if (shape == 0) {
		float r = length(p);
		bool right = split && p.x > 0.0;
		float f = right ? fill2 : fill;
		vec3 col = right ? colour2.rgb : colour.rgb;
		float surf = 1.0 - 2.0 * f + wave(p.x, t);
		float liquid = smoothstep(surf - 0.015, surf + 0.015, p.y);
		float sphere = sqrt(max(0.0, 1.0 - r * r));
		float swirl = 0.5 + 0.5 * sin(p.x * 5.0 + sin(p.y * 4.0 + t * 0.7) * 1.8 + t * 0.5);
		vec3 liq = col * (0.22 + 1.1 * sphere) * (0.78 + 0.38 * swirl);
		liq += mix(col, vec3(1.0), 0.35) * smoothstep(0.07, 0.0, abs(p.y - surf)) * 0.8;
		vec3 glass = vec3(0.022, 0.02, 0.026) * (0.6 + sphere);
		c = mix(glass, liq, liquid);
		c += vec3(1.0) * smoothstep(0.45, 0.0, length(p - vec2(-0.3, -0.42))) * 0.28;
		c += vec3(1.0) * smoothstep(0.1, 0.0, abs(r - 0.86)) * smoothstep(0.2, -0.6, p.y) * 0.06;
		c *= mix(0.4, 1.0, smoothstep(1.0, 0.72, r));
		if (split) {
			c *= mix(0.3, 1.0, smoothstep(0.0, 0.04, abs(p.x)));
		}
		a = smoothstep(1.0, 0.98, r);
	} else {
		float edge = -1.0 + 2.0 * fill + wave(p.y * 0.4, t) * 0.5;
		float liquid = smoothstep(edge + 0.012, edge - 0.012, p.x);
		float cyl = sqrt(max(0.0, 1.0 - p.y * p.y * 0.92));
		float swirl = 0.5 + 0.5 * sin(p.x * 9.0 + t * 1.3 + sin(p.y * 3.0 + t) * 2.0);
		vec3 liq = colour.rgb * (0.28 + 1.0 * cyl) * (0.82 + 0.3 * swirl);
		liq += mix(colour.rgb, vec3(1.0), 0.4) * smoothstep(0.03, 0.0, abs(p.x - edge)) * 0.7;
		vec3 glass = vec3(0.022, 0.02, 0.026) * (0.6 + cyl);
		c = mix(glass, liq, liquid);
		c += vec3(1.0) * smoothstep(0.32, 0.0, abs(p.y + 0.48)) * 0.2;
		c *= mix(0.55, 1.0, cyl);
	}
	COLOR = vec4(c, a * COLOR.a);
}
