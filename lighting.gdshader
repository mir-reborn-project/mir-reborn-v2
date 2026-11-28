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
uniform vec4 colors[MAX_LIGHTS];   // r, g, b, unused

uniform float saturation = 1.0;    // 1 = unchanged, 0 = grey
uniform float contrast = 1.0;
uniform float brightness = 1.0;
uniform vec3 tint = vec3(1.0);
uniform float vignette = 0.0;      // 0 = none, 1 = strong dark corners

// T94: one palette over the screen. tiles/palette_lut.png is a 32x32x32 colour cube laid out
// 1024x32 (x = b*32 + r, y = g), each cell the nearest of 256 colours made from our own shots
// (tools/gen_palette.py). 0 = off, 1 = every pixel takes its palette colour, 2 = the same with a
// 4x4 ordered dither first. Nearest filtering, so no colour can appear that is not in the palette.
uniform int palette_mode = 0;
uniform sampler2D palette_lut : filter_nearest, repeat_disable;

// 4x4 Bayer value in 0..1 from the pixel's bits (no local arrays: phone WebGL rejects them).
float bayer4(vec2 fc) {
	vec2 p = mod(floor(fc), 4.0);
	vec2 lo = mod(p, 2.0);
	vec2 hi = floor(p / 2.0);
	// M4 = 4 * M2(low bits) + M2(high bits), with M2(x, y) = (2x + 3y) mod 4
	return (4.0 * mod(2.0 * lo.x + 3.0 * lo.y, 4.0) + mod(2.0 * hi.x + 3.0 * hi.y, 4.0)) / 16.0;
}

void fragment() {
	vec3 c = texture(screen_tex, SCREEN_UV).rgb;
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
	c *= min(light, vec3(1.0));

	float lum = dot(c, vec3(0.299, 0.587, 0.114));
	c = mix(vec3(lum), c, saturation);
	c = (c - 0.5) * contrast + 0.5;
	c *= tint * brightness;
	vec2 q = (UV - 0.5) * vec2(view_size.x / view_size.y, 1.0);
	c *= 1.0 - vignette * smoothstep(0.35, 1.05, length(q));
	c = clamp(c, 0.0, 1.0);
	if (palette_mode > 0) {
		if (palette_mode == 2) {
			c = clamp(c + (bayer4(FRAGCOORD.xy) - 0.46875) / 20.0, 0.0, 1.0);
		}
		vec3 i = floor(c * 31.0 + 0.5);
		c = texture(palette_lut, vec2((i.b * 32.0 + i.r + 0.5) / 1024.0, (i.g + 0.5) / 32.0)).rgb;
	}
	COLOR = vec4(c, 1.0);
}
