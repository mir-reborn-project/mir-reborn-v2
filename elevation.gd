extends RefCounted
# Heights on the flat plane (owner request, 2026-12-04; a test, gym_hills only): Ultima Online's and Age of Empires
# II's way in a 2D isometric game. A map with "heights" (rows of two characters a tile, ALPHA's index * 64 + the next
# one's, in centimetres, at each tile's centre) gets one of these as main's `elev`; main.grid_to_screen lifts every
# position by the height under it (actors, props, shadows, lights), world.draw_ground_splat lifts each ground corner
# and shades it by its slope, and main.screen_to_grid looks through the heights for the tile tapped. No map without
# "heights" changes. tools/gym_hills.py keeps every rise toward +x or +y under CAP_M a tile, so no hill folds over the
# ground behind it and screen y still grows with x and y (the actors' y-sort holds).
const ALPHA := "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz-_"
const PX_PER_M := 88.0 / 1.83          # the scale rule: 1.83 m = 88 px, upright on screen
const TILE_M := 1.05                   # a tile's edge
const CAP_M := 0.6                     # the steepest rise toward the viewer along x or y (32 px a step would fold)
# toward the light: against Props.SUN's shadow (grid -y), 45 degrees up
const LIGHT := Vector3(-0.134, 0.693, 0.708)
const RELIEF := 2.2                    # slopes shaded as if this much steeper (the Surveyor, draft 1: the valley and the
#                                        moor's rise didn't read at 1:1 or zoomed out)

var w := 0
var h := 0
var m := PackedFloat32Array()          # metres at each tile's centre


func _init(rows: Array) -> void:
	var look := PackedInt32Array()
	look.resize(128)
	for i in ALPHA.length():
		look[ALPHA.unicode_at(i)] = i
	h = rows.size()
	w = (rows[0] as String).length() / 2
	m.resize(w * h)
	for y in h:
		var r: String = rows[y]
		for x in w:
			m[y * w + x] = (look[r.unicode_at(2 * x)] * 64 + look[r.unicode_at(2 * x + 1)]) * 0.01


func at(x: int, y: int) -> float:
	return m[clampi(y, 0, h - 1) * w + clampi(x, 0, w - 1)]


# Metres at a grid position (tile centres at whole numbers), bilinear.
func metres(g: Vector2) -> float:
	var x0 := floori(g.x)
	var y0 := floori(g.y)
	var fx := g.x - x0
	var fy := g.y - y0
	return lerpf(lerpf(at(x0, y0), at(x0 + 1, y0), fx), lerpf(at(x0, y0 + 1), at(x0 + 1, y0 + 1), fx), fy)


# Screen px a position rises by.
func lift(g: Vector2) -> float:
	return metres(g) * PX_PER_M


# The light on the ground at g against flat ground's (1.0): one sun, slopes toward it brighter, away darker.
func shade(g: Vector2) -> Color:
	var dx := (metres(g + Vector2(0.5, 0)) - metres(g - Vector2(0.5, 0))) / TILE_M
	var dy := (metres(g + Vector2(0, 0.5)) - metres(g - Vector2(0, 0.5))) / TILE_M
	var n := Vector3(-dx * RELIEF, -dy * RELIEF, 1.0).normalized()
	var k := clampf(n.dot(LIGHT) / LIGHT.z, 0.3, 1.45)
	return Color(k, k, k, 1.0)
