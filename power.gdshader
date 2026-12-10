// The power move's colour (T119b; EFFECTS.md section 6, the owner's "a slight colour change for the special
// version"): the empowered cast's light parts (the glow layer's additive sprites and particles) take their colour from
// their own brightness through the class's power ramp, normalised to keep that brightness, mixed with their own colour
// by `amount`, as the mock-ups' tools/fx/emp.py `recolor` does: dim edges deep, bright hearts white. fx.gd hands one
// material a class to every light part an empowered cast makes (`power_mats`), so they batch.
shader_type canvas_item;
render_mode blend_add;

uniform vec4 at = vec4(0.0, 0.32, 0.58, 0.95);   // the ramp's stops (brightness), the fifth in at5
uniform float at5 = 1.35;
uniform vec3 c0 = vec3(0.28, 0.5, 1.0);
uniform vec3 c1 = vec3(0.42, 0.55, 1.0);
uniform vec3 c2 = vec3(1.0, 0.46, 0.16);
uniform vec3 c3 = vec3(1.0, 0.64, 0.3);
uniform vec3 c4 = vec3(1.0, 0.86, 0.62);
uniform float amount = 0.7;   // how much of the ramp's colour: fire keeps 30% of its own, the blade and the sea 15%
uniform float gain = 1.3;     // set per class (fx.gd POWER): 1.3 lets one part reach the white top; fire and the sea 1.0

vec3 ramp(float i) {   // piecewise linear through the five stops (no arrays: phone WebGL)
	vec3 c = c0;
	c = mix(c, c1, clamp((i - at.x) / max(at.y - at.x, 1e-4), 0.0, 1.0));
	c = mix(c, c2, clamp((i - at.y) / max(at.z - at.y, 1e-4), 0.0, 1.0));
	c = mix(c, c3, clamp((i - at.z) / max(at.w - at.z, 1e-4), 0.0, 1.0));
	c = mix(c, c4, clamp((i - at.w) / max(at5 - at.w, 1e-4), 0.0, 1.0));
	return c;
}

void fragment() {
	vec4 c = COLOR;   // the texture times the part's modulate (a particle's colour)
	float i = max(c.r, max(c.g, c.b)) * c.a;   // what it adds to the screen
	vec3 r = ramp(i * gain);
	r = r / max(max(r.r, max(r.g, r.b)), 1e-4) * i;
	COLOR = vec4(mix(c.rgb * c.a, r, amount), 1.0);   // additive: the screen gains exactly this
}
