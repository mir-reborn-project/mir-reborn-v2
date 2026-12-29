// T207: the drowned in the salt chapel's pews. Their still picture sways as weed does under water: about 2 px at the crown, nothing at
// the pew's rail, so nobody leaves his seat; and each comes and goes a little, out of step with the next.
// All of it hangs on the place in the world, never on the picture: that is cut in columns, which would tear. The sheet keeps the
// sway's width of each column's neighbours round it (tools/chapel.py SWAY).
shader_type canvas_item;

uniform float under = 1e6;      // the sheet's row (px) where the sitters' columns begin: all above it is the chapel, left alone
uniform vec2 middle;            // the chapel scene's middle, world px
uniform vec4 rails;             // the four rows' rails, from the altar down: y - x * 2/3 from there, one number all along a pew
uniform float stored = 1.5;     // the picture's px to one of the world's
uniform float sway = 2.0;       // px at the crown
uniform float faint = 0.62;     // how much of them there is where they are clearest (here, not in self_modulate: any but white is a draw call a column, 18 at the chapel)
uniform float breath = 0.22;    // how much of him comes and goes
varying vec2 at;
varying vec4 tone;              // modulate: how far in the night has brought them, and how faint they are

void vertex() {
	at = (MODEL_MATRIX * vec4(VERTEX, 0.0, 1.0)).xy - middle;
	tone = COLOR;
}

void fragment() {
	if (UV.y < under * TEXTURE_PIXEL_SIZE.y) {
		COLOR = texture(TEXTURE, UV) * tone;
	} else {
		float down = at.y - at.x * 2.0 / 3.0;
		float rail = down < rails.x ? rails.x : (down < rails.y ? rails.y : (down < rails.z ? rails.z : rails.w));
		float over = rail - down;      // px over the rail of the pew he sits in
		float free = smoothstep(4.0, 34.0, over) * (1.0 - smoothstep(48.0, 56.0, over));      // (higher is the row before's foot)
		float own = at.x * 0.047 + rail * 0.031;      // about a radian from one place to the next, and another from row to row
		float s = 0.7 * sin(TIME * 0.8 + own) + 0.3 * sin(TIME * 1.37 + own * 1.9);
		vec4 c = texture(TEXTURE, UV + vec2(s * free * sway * stored * TEXTURE_PIXEL_SIZE.x, 0.0));
		c.a *= faint * (1.0 - breath * (0.5 + 0.5 * sin(TIME * 0.45 + own * 1.7)));
		COLOR = c * tone;
	}
}
