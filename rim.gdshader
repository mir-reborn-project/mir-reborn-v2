// The thin pale rim round the hero while a boss covers him (owner, 2026-12-26: "add the pale rim on the hero"): drawn on a
// copy of his picture just over the boss (main.gd's show_rim), along his outline and inside his own edge. It is light
// caught on his edges, not a drawn line (a hard one, as bright all round, reads as a cartoon's): it falls from above,
// feathers inwards over 3 px and keeps some of his own colours. No arrays (phone browsers' WebGL),
// and TEXTURE is never handed to a function (the engine logs an error for it): hence the macros.
shader_type canvas_item;

uniform vec4 frame;                 // his frame in the sheet, in UV: left, top, right, bottom
uniform vec4 colour : source_color = vec4(0.95, 0.91, 0.82, 1.0);
uniform float wide = 1.2;           // px of the sheet: the edge itself; it feathers in to 2.6 times that
uniform float flank = 0.5;          // how much of it his sides get, and
uniform float below = 0.08;         // his lower edges
uniform float pale = 0.6;           // how far the light covers his own colours
uniform float much = 0.0;           // 0..1, as open as the boss's window

// 1 inside his frame: the next frame of the sheet is not his
float his(vec2 p) {
	vec2 in_it = step(frame.xy, p) * step(p, frame.zw);
	return in_it.x * in_it.y;
}

// how far his picture has ended at d from here, and the brightest of that round a ring
#define GONE(d) (1.0 - smoothstep(0.1, 0.6, texture(TEXTURE, UV + (d)).a * his(UV + (d))))
#define UPPER(r) max(GONE(vec2(0.0, -(r).y)), max(GONE(vec2(-0.7071, -0.7071) * (r)), GONE(vec2(0.7071, -0.7071) * (r))))
#define FLANK(r) max(GONE(vec2(-(r).x, 0.0)), GONE(vec2((r).x, 0.0)))
#define LOWER(r) max(GONE(vec2(0.0, (r).y)), max(GONE(vec2(-0.7071, 0.7071) * (r)), GONE(vec2(0.7071, 0.7071) * (r))))
#define RING(r) max(UPPER(r), max(FLANK(r) * flank, LOWER(r) * below))

void fragment() {
	vec4 him = texture(TEXTURE, UV);
	float own = smoothstep(0.35, 0.7, him.a);
	vec2 near = TEXTURE_PIXEL_SIZE * wide;
	vec2 far = near * 2.6;
	float lit = 0.5 * RING(near) + 0.5 * RING(far);
	COLOR = vec4(mix(him.rgb * 2.5, colour.rgb, pale), colour.a * much * own * lit);
}
