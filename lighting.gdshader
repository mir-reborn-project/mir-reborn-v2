// Full-screen darkness with point lights, multiplied over the world.
// One pass for the whole screen, so it stays cheap on phones.
// main.gd feeds the lights each frame (screen position, radius, strength, colour).
shader_type canvas_item;
render_mode blend_mul, unshaded;

const int MAX_LIGHTS = 24;

uniform vec3 ambient = vec3(1.0);
uniform vec2 view_size = vec2(1280.0, 720.0);
uniform int count = 0;
uniform vec4 lights[MAX_LIGHTS];   // x, y, radius, strength
uniform vec4 colors[MAX_LIGHTS];   // r, g, b, unused

void fragment() {
	vec2 p = UV * view_size;
	vec3 light = ambient;
	for (int i = 0; i < MAX_LIGHTS; i++) {
		if (i >= count) {
			break;
		}
		vec4 l = lights[i];
		// Squash vertically so pools of light match the isometric floor.
		vec2 d = (p - l.xy) * vec2(1.0, 1.5);
		float f = clamp(1.0 - length(d) / l.z, 0.0, 1.0);
		light += colors[i].rgb * l.w * f * f;
	}
	COLOR = vec4(min(light, vec3(1.0)), 1.0);
}
