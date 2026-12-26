shader_type canvas_item;
// Soft round window through whatever stands in front of the hero (building
// columns, tall props). Given by main.gd's update_prop_fade only to the sprites
// that cover the hero, so the rest of the world keeps batching.

uniform vec2 centre;               // hero's body centre, world px
uniform float inner = 46.0;        // fully see-through within this radius
uniform float outer = 100.0;       // back to solid at this radius
uniform float min_alpha = 0.28;
uniform float tall = 0.8;           // how much of the height counts: a little taller than wide, like a person
varying vec2 world;

void vertex() {
	world = (MODEL_MATRIX * vec4(VERTEX, 0.0, 1.0)).xy;
}

void fragment() {
	vec2 d = world - centre;
	d.y *= tall;
	float k = smoothstep(inner, outer, length(d));
	COLOR.a *= mix(min_alpha, 1.0, k);
}
