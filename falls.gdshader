// Falling and running water (T192): streaks slid down a still render of it. `flow` is the picture's other half (rockflow_*.png,
// tools/falls.py, a quarter its size): red how much water a pixel holds, green the seconds it takes to get there / 8, blue the metres
// across it / 8. The streaks slide along the seconds, so one rate runs slow on a level and fast down a drop, and each streak draws
// out as it falls. T180's weir, launder and wheel use it the same way.
shader_type canvas_item;

uniform sampler2D flow : filter_linear, repeat_disable;
uniform sampler2D noise : filter_linear, repeat_enable;
uniform float pace = 1.0;          // 1: as fast as it would be
uniform float strength = 1.0;

void fragment() {
	// (COLOR arrives already multiplied by the texture)
	vec4 f = texture(flow, UV);
	float across = f.b * 8.0;
	float when = f.g * 8.0 - TIME * pace;
	// two sheets of streaks, the finer the faster, so they never march as one. Never more than about a texel of the noise to a
	// pixel (0.19 a metre across): finer, it has no mipmaps to fall back on and breaks into bright blocks
	float broad = texture(noise, vec2(across * 0.09, when * 0.055)).r;
	float fine = texture(noise, vec2(across * 0.19 + 0.37, when * 0.085 - TIME * 0.02 * pace)).g;
	float s = smoothstep(0.22, 0.78, broad * 0.5 + fine * 0.5);
	float k = clamp(f.r, 0.0, 1.0) * strength;
	COLOR.rgb *= 1.0 + k * (0.40 * s - 0.24);
}
