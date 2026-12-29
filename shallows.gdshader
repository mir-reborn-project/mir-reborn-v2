// T205: someone standing in still water (shallows.gd): the whole picture `deep` lower, what is under the surface dimmed to the
// water's green and gone within a few pixels, a thin pale line where it meets him. Lengths in the sprite's own pixels.
shader_type canvas_item;

uniform float deep = 0.0;
uniform float px = 1.0;             // the sprite's own pixels to one of the screen's
varying float down;                 // below the surface

void vertex() {
	VERTEX.y += deep;
	down = VERTEX.y;
}

void fragment() {
	float w = down / px + sin(UV.x * 300.0 + TIME * 2.0) * 0.4;
	float under = smoothstep(-0.5, 1.0, w);
	COLOR.rgb = mix(COLOR.rgb, COLOR.rgb * vec3(0.5, 0.7, 0.6), under);
	COLOR.a *= mix(1.0, 0.8 * exp(-max(w, 0.0) * 0.06), under);
	COLOR.rgb = mix(COLOR.rgb, vec3(0.66, 0.72, 0.66), 0.2 * (1.0 - smoothstep(0.5, 1.6, abs(w))));
}
