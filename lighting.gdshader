// Full-screen post pass over the world (HP bars and UI are drawn above it):
// darkness with point lights, then a colour grade for the old-MMO look.
// One pass for the whole screen, so it stays cheap on phones.
// main.gd feeds the lights each frame and the grade from the map's "grade".
shader_type canvas_item;
render_mode unshaded;

const int MAX_LIGHTS = 24;

uniform sampler2D screen_tex : hint_screen_texture, filter_linear;
uniform vec3 ambient = vec3(1.0);
uniform vec2 view_size = vec2(1280.0, 720.0);
uniform int count = 0;
uniform vec4 lights[MAX_LIGHTS];   // x, y, radius, strength
uniform vec4 colors[MAX_LIGHTS];   // r, g, b, pool (T146: a torch's warm pool on the stone round it)

uniform float saturation = 1.0;    // 1 = unchanged, 0 = grey
uniform float contrast = 1.0;
uniform float brightness = 1.0;
uniform vec3 tint = vec3(1.0);
uniform float vignette = 0.0;      // 0 = none, 1 = strong dark corners

// T94: one 256-colour palette over the screen. palette_lut is a 32x32x32 colour cube laid out
// 1024x32 (cell x = b * 32 + r, y = g), each cell the nearest palette colour (tools/gen_palette.py).
uniform sampler2D palette_lut : filter_nearest, repeat_disable;
uniform int palette = 0;           // 0 off, 1 on, 2 on with a 4x4 ordered dither

void fragment() {
	vec3 c = texture(screen_tex, SCREEN_UV).rgb;
	vec2 p = UV * view_size;
	vec3 light = ambient;
	vec3 pool = vec3(0.0);
	for (int i = 0; i < MAX_LIGHTS; i++) {
		if (i >= count) {
			break;
		}
		vec4 l = lights[i];
		// Squash vertically so pools of light match the isometric floor.
		vec2 d = (p - l.xy) * vec2(1.0, 1.5);
		float dd = dot(d, d);
		if (dd >= l.z * l.z) {      // out of its reach, and so of its pool's (0.46 of it, squashed by 1.5 at most)
			continue;
		}
		float f = 1.0 - sqrt(dd) / l.z;
		light += colors[i].rgb * l.w * f * f;
		// T146: a pool round a torch's flame, past full light: the stone by the sconce lit warm, a tight
		// round falloff (on the wall, not squashed to the floor)
		float g = clamp(1.0 - length(p - l.xy) / (l.z * 0.46), 0.0, 1.0);
		pool += colors[i].rgb * colors[i].a * g * g;
	}
	c *= min(light, vec3(1.0)) + min(pool, vec3(0.7));

	float lum = dot(c, vec3(0.299, 0.587, 0.114));
	c = mix(vec3(lum), c, saturation);
	c = (c - 0.5) * contrast + 0.5;
	c *= tint * brightness;
	vec2 q = (UV - 0.5) * vec2(view_size.x / view_size.y, 1.0);
	c *= 1.0 - vignette * smoothstep(0.35, 1.05, length(q));
	c = clamp(c, 0.0, 1.0);
	if (palette > 0) {
		if (palette > 1) {
			// 4x4 Bayer value from the pixel's bits (no arrays), 0..15
			ivec2 f = ivec2(FRAGCOORD.xy) & ivec2(3);
			int a = f.x ^ f.y;
			int bay = ((a & 1) << 3) | ((f.y & 1) << 2) | (a & 2) | ((f.y & 2) >> 1);
			c = clamp(c + ((float(bay) + 0.5) / 16.0 - 0.5) / 20.0, 0.0, 1.0);
		}
		ivec3 q = ivec3(c * 31.0 + 0.5);
		c = texelFetch(palette_lut, ivec2(q.b * 32 + q.r, q.g), 0).rgb;
	}
	COLOR = vec4(c, 1.0);
}
