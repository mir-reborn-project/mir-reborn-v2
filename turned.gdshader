shader_type canvas_item;
// T130: a turned one (crew.gd) drained of its own colour to grey-green. A modulate alone can't drain a red fox.
uniform vec3 tint : source_color = vec3(0.55, 0.68, 0.52);

void fragment() {
	float grey = dot(COLOR.rgb, vec3(0.299, 0.587, 0.114));
	COLOR.rgb = mix(COLOR.rgb, vec3(grey), 0.9) * tint * 1.6;
}
