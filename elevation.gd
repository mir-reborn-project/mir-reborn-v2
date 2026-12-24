extends RefCounted
# Heights on the flat plane (owner request, 2026-12-04; a test: gym_hills, gym_blend, gym_slope; T161 their open points): Ultima Online's and Age of Empires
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
const FLOOR := 0.62                    # T161: the darkest a slope turns (0.3 left soft dark patches on steep ground)
const STEEP_LO := 0.7                  # T161: metres a tile where a face starts to take its photo from the side (below,
const STEEP_HI := 1.3                  # the plane's photo stretches less), and where it has turned all the way
const PAD_TOL := 0.05                  # T161: metres a piece's pad may vary and still be flat

var w := 0
var h := 0
var m := PackedFloat32Array()          # metres at each tile's centre
var past := 0                          # T175: tiles the land runs on past the west, north and east edges...
var wide := PackedFloat32Array()       # ... and the heights of both, the map and what lies past it, a row w + 2 * past long


func _init(rows: Array, on := {}) -> void:     # on: a map's "past"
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
	if on.is_empty():
		return
	past = on["m"]
	for y in h + past:
		var r: String = on["heights"][y]
		var row := PackedFloat32Array()
		row.resize(r.length() / 2)
		for x in row.size():
			row[x] = (look[r.unicode_at(2 * x)] * 64 + look[r.unicode_at(2 * x + 1)]) * 0.01
		if y < past:
			wide.append_array(row)
		else:
			wide.append_array(row.slice(0, past))
			wide.append_array(m.slice((y - past) * w, (y - past + 1) * w))
			wide.append_array(row.slice(past))


func at(x: int, y: int) -> float:
	if past > 0 and (x < 0 or y < 0 or x >= w):
		return wide[(clampi(y, -past, h - 1) + past) * (w + 2 * past) + clampi(x, -past, w - 1 + past) + past]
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
	var k := clampf(n.dot(LIGHT) / LIGHT.z, FLOOR, 1.45)
	return Color(k, k, k, 0.5 * steep(g))     # (alpha: how far ground.gdshader takes the photo from the side, 0-0.5)


# T161: 0 on flat and gentle ground, 1 on a face steeper than STEEP_HI a tile (only faces toward the camera get there:
# a rise toward +x or +y is capped at CAP_M).
func steep(g: Vector2) -> float:
	var dx := absf(metres(g + Vector2(0.5, 0)) - metres(g - Vector2(0.5, 0)))
	var dy := absf(metres(g + Vector2(0, 0.5)) - metres(g - Vector2(0, 0.5)))
	return smoothstep(STEEP_LO, STEEP_HI, maxf(dx, dy))


# T161: the light on an upright face looking along n (grid x, y), as shade's: a skirt under a raised edge.
func face_shade(n: Vector2) -> Color:
	var k := clampf(Vector3(n.x, n.y, 0.0).dot(LIGHT) / LIGHT.z, FLOOR, 1.45)
	return Color(k, k, k, 1.0)                # (alpha 1: ground.gdshader draws it as a face of rock_side)


# T174: by a cliff (world.gd scarp_near) the ground is cut, not folded: where the four tiles round a corner fall into two levels
# more than CLIFF apart, tile t's corner takes the height and light of its own level's only. Elsewhere it is lift(g), shade(g).
const CLIFF := 1.6


func split_at(x0: int, y0: int) -> float:      # the height parting the four tiles from (x0, y0) into two levels; INF: one level
	var hs := [at(x0, y0), at(x0 + 1, y0), at(x0, y0 + 1), at(x0 + 1, y0 + 1)]
	hs.sort()
	if hs[3] - hs[0] <= CLIFF:
		return INF
	var k := 0
	for i in 3:
		if hs[i + 1] - hs[i] > hs[k + 1] - hs[k]:
			k = i
	return (hs[k] + hs[k + 1]) * 0.5 if hs[k + 1] - hs[k] > CLIFF else INF


func cut_corner(t: Vector2i, g: Vector2) -> Array:     # [lift in px, shade]
	var x0 := floori(g.x)
	var y0 := floori(g.y)
	var part := split_at(x0, y0)
	var up := at(t.x, t.y) > part
	var hs := [at(x0, y0), at(x0 + 1, y0), at(x0, y0 + 1), at(x0 + 1, y0 + 1)]
	var sum := 0.0
	var n := 0
	for h: float in hs:
		if (h > part) == up:
			sum += h
			n += 1
	for i in 4:
		if (hs[i] > part) != up:
			hs[i] = sum / n
	var dx: float = (hs[1] + hs[3] - hs[0] - hs[2]) * 0.5
	var dy: float = (hs[2] + hs[3] - hs[0] - hs[1]) * 0.5
	var k := clampf(Vector3(-dx / TILE_M * RELIEF, -dy / TILE_M * RELIEF, 1.0).normalized().dot(LIGHT) / LIGHT.z, FLOOR, 1.45)
	return [sum / n * PX_PER_M, Color(k, k, k, 0.5 * smoothstep(STEEP_LO, STEEP_HI, maxf(absf(dx), absf(dy))))]


# T161: metres between the highest and lowest tile centre of rect r and a tile round it (0 on a flat pad).
func unevenness(r: Rect2i, level := INF) -> float:     # T174: level: only the tiles on this one (a rock at a cliff's foot)
	var lo := INF
	var hi := -INF
	for y in range(r.position.y - 1, r.end.y + 1):
		for x in range(r.position.x - 1, r.end.x + 1):
			if x >= 0 and y >= 0 and x < w and y < h and (level == INF or absf(at(x, y) - level) < CLIFF):
				lo = minf(lo, at(x, y))
				hi = maxf(hi, at(x, y))
	return hi - lo
