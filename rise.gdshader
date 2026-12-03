shader_type canvas_item;
// The Drowned Captain's crew coming up out of black water (fx.gd `rise`): the sprite is drawn `sink` px lower
// and cut at the water line, so it climbs out of its pool as `sink` falls to 0. Set only while rising.
uniform float sink = 0.0;
uniform float line_y = -4.0;   // the pool's surface in the sprite's own space (its origin is GROUND_DROP below)
uniform float soft = 3.0;
varying float ly;

void vertex() {
	VERTEX.y += sink;
	ly = VERTEX.y;
}

void fragment() {
	COLOR.a *= clamp((line_y - ly) / soft, 0.0, 1.0);
}
