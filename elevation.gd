extends RefCounted
# Heights on the flat plane (owner request, 2026-12-04; a test: gym_hills, gym_blend, gym_slope; T161 their open points): Ultima Online's and Age of Empires
# II's way in a 2D isometric game. A map with "heights" (rows of two characters a tile, ALPHA's index * 64 + the next
# one's, in centimetres, at each tile's centre) gets one of these as main's `elev`; main.grid_to_screen lifts every
# position by the height under it (actors, props, shadows, lights), world.ground_row lifts each ground corner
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
const FLOOR := 0.62                    # T161: the darkest an upright face turns (0.3 left soft dark patches on steep ground)
const BANK := 0.72                     # T176: and a slope (at FLOOR a 2.6 m bank on the Downs was a stain with a hard edge, not a slope)
const LIT := 0.6                       # T176: the share of the light's gain a slope toward the sun takes (all of it burnt the turf out)
const BYTE_K := 1.7                    # T176: a mesh keeps its colours as bytes and cuts them at 1.0 (no slope was ever brighter than
#                                        flat ground): the light goes in as k / BYTE_K (1.0 is 150 of 255 exactly), ground.gdshader's BYTE_K
const TOP_M := 40.8                    # T176: metres at a full byte of height (0.16 m a step), in the vertex colour and the height texture
const SUN_FALL := 0.477                # T176: metres a tile the light comes down at (45 degrees, RELIEF times shallower, as the slopes are lit)
const SHADOWED := 0.72                 # T176: the light left behind a hill
const STEEP_LO := 0.7                  # T161: metres a tile where a face starts to take its photo from the side (below,
const STEEP_HI := 1.3                  # the plane's photo stretches less), and where it has turned all the way
const PAD_TOL := 0.05                  # T161: metres a piece's pad may vary and still be flat

var w := 0
var h := 0
var m := PackedFloat32Array()          # metres at each tile's centre
var past := 0                          # T175: tiles the land runs on past the west, north and east edges...
var wide := PackedFloat32Array()       # ... and the heights of both, the map and what lies past it, a row w + 2 * past long
var dark := PackedFloat32Array()       # T176: how far each tile is in a hill's shadow (0-1)
var steps := PackedByteArray()         # T176: cells of CELL tiles (the past's too), 1 within two cells of a step: only there does
var steps_w := 0                       # ground.gdshader look round it for one
const CELL := 4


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
	cast()
	if on.is_empty():
		find_steps()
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
	find_steps()


func find_steps() -> void:
	var of := wide if past > 0 else m
	var ow := w + 2 * past
	var oh := h + past
	steps_w = ceili(ow / float(CELL))
	var rows := ceili(oh / float(CELL))
	var on := {}
	for y in oh - 1:
		var i := y * ow
		for x in ow - 1:
			if of[i] - of[i + 1] > 1.3 or of[i] - of[i + ow] > 1.3:
				on[Vector2i(x / CELL, y / CELL)] = true
			i += 1
	steps.resize(steps_w * rows)
	for c: Vector2i in on:
		for y in range(maxi(c.y - 2, 0), mini(c.y + 3, rows)):
			for x in range(maxi(c.x - 2, 0), mini(c.x + 3, steps_w)):
				steps[y * steps_w + x] = 1


func by_step(g: Vector2) -> float:
	var i := (clampi(floori(g.y) + past, 0, h + past - 1) / CELL) * steps_w + clampi(floori(g.x) + past, 0, w + 2 * past - 1) / CELL
	return float(steps[i])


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


# T178: a small bridge's deck (world.gd place_rocks): the heights and the rows under it stay the river's, and whoever is on one
# of its tiles stands `top` metres over its rims; the tile past each end is the step up from the land. along: its road's way.
# T179: a humped one ("hump") has its height over the rims every half tile along it, from its first tile's far edge to its last's near one.
var decks: Array = []                  # {"rect", "along", "m", "id", "rim", "hump"}
var deck_at := {}                      # tile -> its deck, the tile past each end too


func add_deck(id: String, rect: Rect2i, along: Vector2i, top: float, hump: Array = []) -> void:
	var rim := 0.0
	for y in range(rect.position.y, rect.end.y):
		for x in range(rect.position.x, rect.end.x):
			rim = maxf(rim, at(x, y))
	var d := {"id": id, "rect": rect, "along": along, "m": rim + top, "rim": rim, "hump": PackedFloat32Array(hump)}
	decks.append(d)
	for y in range(rect.position.y - along.y, rect.end.y + along.y):
		for x in range(rect.position.x - along.x, rect.end.x + along.x):
			deck_at[Vector2i(x, y)] = d


func on_deck(t: Vector2i) -> bool:
	return deck_at.has(t) and (deck_at[t]["rect"] as Rect2i).has_point(t)


func deck_long(d: Dictionary) -> int:
	return d["rect"].size.x if d["along"].x > 0 else d["rect"].size.y


# T179: metres deck d stands at, s tiles along it from its first tile's middle.
func deck_metres(d: Dictionary, s: float) -> float:
	var hump: PackedFloat32Array = d["hump"]
	if hump.is_empty():
		return d["m"]
	var k := clampf((s + 0.5) * 2.0, 0.0, hump.size() - 1.0)
	var i := mini(int(k), hump.size() - 2)
	return float(d["rim"]) + lerpf(hump[i], hump[i + 1], k - i)


# Screen px whoever or whatever stands at a position rises by: lift, or a deck's height.
func over(g: Vector2) -> float:
	var d = deck_at.get(Vector2i(roundi(g.x), roundi(g.y))) if not deck_at.is_empty() else null
	if d == null:
		return lift(g)
	var s := (g - Vector2((d["rect"] as Rect2i).position)).dot(Vector2(d["along"]))      # tiles along it from its first tile's middle
	var out := maxf(maxf(-0.5 - s, s - deck_long(d) + 0.5), 0.0)
	return lerpf(deck_metres(d, s), metres(g), minf(out, 1.0)) * PX_PER_M


# The deck tile drawn at screen point p (main.flat_grid of it moved down by the deck's height there), if any.
func deck_tile(flat: Callable, p: Vector2):
	if decks.is_empty():
		return null
	var at_0: Vector2 = flat.call(p)
	var by: Vector2 = (flat.call(p + Vector2(0, PX_PER_M)) as Vector2) - at_0      # tiles a metre of height moves it
	for d: Dictionary in decks:
		var r: Rect2i = d["rect"]
		var along := Vector2(d["along"])
		var from := at_0 - Vector2(r.position)
		var lo := -0.5      # the place along it whose height puts p there: the one root, since no deck climbs faster than CAP_M
		var hi := deck_long(d) - 0.5
		if (from + by * deck_metres(d, lo)).dot(along) < lo or (from + by * deck_metres(d, hi)).dot(along) > hi:
			continue
		for _i in 12 if not (d["hump"] as PackedFloat32Array).is_empty() else 0:
			var mid := (lo + hi) * 0.5
			if (from + by * deck_metres(d, mid)).dot(along) > mid:
				lo = mid
			else:
				hi = mid
		var g := at_0 + by * deck_metres(d, (lo + hi) * 0.5)
		var t := Vector2i(roundi(g.x), roundi(g.y))
		if r.has_point(t):
			return t
	return null


# T176: the long shadow behind a hill, only where the land falls away from the sun (grid +y, a little -x) faster than
# SUN_FALL a tile: each row takes the height the light passes over it at from the row nearer the sun.
func cast() -> void:
	dark.resize(w * h)
	var over := m.slice((h - 1) * w)
	for y in range(h - 2, -1, -1):
		var row := y * w
		var next := over.duplicate()
		for x in w:
			var here := m[row + x]
			var s := maxf(here, over[x] * 0.81 + over[maxi(x - 1, 0)] * 0.19 - SUN_FALL)
			next[x] = s
			if s - here > 0.05:
				dark[row + x] = minf((s - here) / 1.2, 1.0)
		over = next


func dark_at(g: Vector2) -> float:
	var x0 := clampi(floori(g.x), 0, w - 2)
	var y0 := clampi(floori(g.y), 0, h - 2)
	var f := (g - Vector2(x0, y0)).clamp(Vector2.ZERO, Vector2.ONE)
	var i := y0 * w + x0
	return lerpf(lerpf(dark[i], dark[i + 1], f.x), lerpf(dark[i + w], dark[i + w + 1], f.x), f.y)


# T176: what a ground vertex carries: the light k and the height in metres of its own side of a cut, as bytes; whether a step
# is near; a, the face's side.
func packed(k: float, metre: float, near: float, a: float) -> Color:
	return Color(k / BYTE_K, metre / TOP_M, near, a)


# T176: metres a metre the land rises along x and y at g, over three tiles, so a bank's light comes and goes. Only the land on
# g's own level (own, its height): read across a cliff it lit or darkened the bench behind the lip, and one way beside a cut
# and another past it left a ruled line.
func slope(g: Vector2, own: float) -> Vector2:
	return Vector2(level(g + Vector2(1.5, 0), own) - level(g - Vector2(1.5, 0), own),
		level(g + Vector2(0, 1.5), own) - level(g - Vector2(0, 1.5), own)) / (3.0 * TILE_M)


func level(p: Vector2, own: float) -> float:
	var sum := 0.0
	for y: int in [floori(p.y), ceili(p.y)]:
		for x: int in [floori(p.x), ceili(p.x)]:
			var v := at(x, y)
			sum += v if absf(v - own) < 2.5 else own
	return sum * 0.25


# T188: where the light at g is read, up to two tiles off it: benches and coast rise in planes laid along the grid, so where
# two met the turf went from bright to half as bright down one ruled line, with nothing there to cast a shade.
func stray(g: Vector2) -> Vector2:
	return Vector2(1.4 * sin(g.y * 0.47 + 1.3 * sin(g.x * 0.19 + 0.8)) + 0.6 * sin(g.y * 1.13 + g.x * 0.37 + 2.1),
		-1.4 * sin(g.x * 0.27 + 1.2 * sin(g.y * 0.17 + 2.6)) - 0.6 * sin(g.x * 0.83 - g.y * 0.21 + 0.4))


# The light on a slope rising dx, dy metres a metre along the grid (flat ground: 1.0).
func light(dx: float, dy: float) -> float:
	var k := Vector3(-dx * RELIEF, -dy * RELIEF, 1.0).normalized().dot(LIGHT) / LIGHT.z
	return maxf(k, BANK) if k < 1.0 else 1.0 + (k - 1.0) * LIT


# T176: the light on tile t's ground, for what lies on it (world.gd draw_decals).
func light_at(t: Vector2i) -> float:
	var off := stray(Vector2(t))
	var s := slope(Vector2(t) + off, at(t.x, t.y))
	return minf(light(s.x, s.y), lerpf(1.0, SHADOWED, dark_at(Vector2(t) + off)))


# The light on the ground at g against flat ground's (1.0): one sun, slopes toward it brighter, away darker.
func shade(g: Vector2) -> Color:
	var own := metres(g)
	var off := stray(g)
	var s := slope(g + off, own)
	var k := minf(light(s.x, s.y), lerpf(1.0, SHADOWED, dark_at(g + off)))
	return packed(k, own, by_step(g), 0.5 * steep(g))     # (alpha: how far ground.gdshader takes the photo from the side, 0-0.5)


# T161: 0 on flat and gentle ground, 1 on a face steeper than STEEP_HI a tile (only faces toward the camera get there:
# a rise toward +x or +y is capped at CAP_M).
func steep(g: Vector2) -> float:
	var dx := absf(metres(g + Vector2(0.5, 0)) - metres(g - Vector2(0.5, 0)))
	var dy := absf(metres(g + Vector2(0, 0.5)) - metres(g - Vector2(0, 0.5)))
	return smoothstep(STEEP_LO, STEEP_HI, maxf(dx, dy))


# T161: the light on an upright face looking along n (grid x, y), as shade's: a skirt under a raised edge.
func face_shade(n: Vector2) -> Color:
	var k := clampf(Vector3(n.x, n.y, 0.0).dot(LIGHT) / LIGHT.z, FLOOR, 1.45)
	return packed(k, 0.0, 0.0, 1.0)                # (alpha 1: ground.gdshader draws it as a face of rock_side)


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
	var off := stray(g)
	var s := slope(g + off, sum / n)
	var k := minf(light(s.x, s.y), lerpf(1.0, SHADOWED, dark_at(g + off)))
	return [sum / n * PX_PER_M, packed(k, sum / n, by_step(g), 0.5 * smoothstep(STEEP_LO, STEEP_HI, maxf(absf(dx), absf(dy))))]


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


# T176: the heights as a picture, a byte a tile, the land past the edge with them: ground.gdshader looks round it for a step.
func picture() -> Image:
	var bytes := PackedByteArray()
	var of := wide if past > 0 else m
	bytes.resize(of.size())
	for i in of.size():
		bytes[i] = clampi(roundi(of[i] / TOP_M * 255.0), 0, 255)
	return Image.create_from_data(w + 2 * past, h + past, false, Image.FORMAT_R8, bytes)
