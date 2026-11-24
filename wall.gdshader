shader_type canvas_item;
// Wall blocks (T61): every WallBlock is one mesh (top and two sides) drawn from one atlas of
// the map's block textures, so a block costs one draw call and neighbours batch. Each vertex
// carries its running UV (bricks run on from block to block), its shade in rgb and, in alpha,
// the index of its texture's cell in `cells` (x, y, w, h in atlas UV). fract() wraps the
// running UV inside that cell. Uniform arrays are fine on phone WebGL; local ones are not.

uniform vec4 cells[16];
varying vec4 cell;
varying vec3 shade;

void vertex() {
	cell = cells[int(COLOR.a * 255.0 + 0.5)];
	shade = COLOR.rgb;
}

void fragment() {
	vec4 c = texture(TEXTURE, cell.xy + fract(UV) * cell.zw);
	COLOR = vec4(c.rgb * shade, c.a);
}
