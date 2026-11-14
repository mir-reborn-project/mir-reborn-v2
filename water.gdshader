// Animated water: the whole map's water is one static mesh; this drifts the
// texture and adds a slow shimmer on the GPU, so nothing is redrawn per frame.
shader_type canvas_item;

uniform vec2 drift = vec2(0.018, 0.007);   // texture repeats per second

void vertex() {
	UV += drift * TIME;
}

void fragment() {
	// (COLOR arrives already multiplied by the texture, so sample fresh with the drifted UV)
	float shimmer = 0.95 + 0.06 * sin(TIME * 1.5 + UV.x * 9.0 + UV.y * 5.0);
	COLOR = texture(TEXTURE, UV) * vec4(vec3(shimmer), 1.0);
}
