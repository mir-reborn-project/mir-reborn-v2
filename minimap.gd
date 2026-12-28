extends Control
# Overview in the corner, drawn in the same diamond orientation as the world. Maps wider than
# WINDOW_FROM tiles show a WINDOW-tile square round the hero (T63); `full` is the Map tab's
# whole map fitted to the screen. A map with "minimap": "explored" shows only tiles within
# EXPLORE_R of where the hero has walked this visit.

const Maps := preload("res://data/maps.gd")
const Dungeons := preload("res://data/dungeons.gd")   # T133: the first floors are generated too
const Crew := preload("res://crew.gd")   # the Drowned Captain and his crew (owner, 2026-12-03)
const Edges := preload("res://edges.gd")     # T196: the picture's shape
const NpcTypes := preload("res://data/npc_types.gd")
const MINIMAP_SCALE := 1.15
const WINDOW_FROM := 96      # T63: maps wider than this show a window round the hero
const WINDOW := 64
const EXPLORE_R := 6

var game
var tex: Texture2D
var disc := make_disc()
var full := false
var base: Image                 # the baked map; `tex` shows it (all of it, or what is explored)
var shown: Image
var seen := PackedByteArray()   # explored maps: 1 = walked near
var last_tile := Vector2i(-9999, -9999)
var k := MINIMAP_SCALE
var off := Vector2.ZERO         # where the diamond sits inside the control
var dsize := Vector2.ZERO       # the diamond's size


func windowed() -> bool:
	return not full and maxi(game.map_w, game.map_h) > WINDOW_FROM


func explored() -> bool:
	return game.map_def.get("minimap", "") == "explored"

# The tiles on show: the whole map, or the window round the hero (kept inside the map).

func view() -> Rect2:
	var w: int = game.map_w
	var h: int = game.map_h
	if not windowed():
		return Rect2(0, 0, w, h)
	var vw := mini(WINDOW, w)
	var vh := mini(WINDOW, h)
	var hero: Vector2 = game.draw_grid
	return Rect2(clampi(int(floor(hero.x)) - vw / 2, 0, w - vw), clampi(int(floor(hero.y)) - vh / 2, 0, h - vh), vw, vh)

# Sizes and scale for the map just loaded (build_minimap calls it).

func configure() -> void:
	var v := view()
	if full:
		var span: float = v.size.x + v.size.y
		k = minf(1180.0 / span, 590.0 / (span * 0.66))
		size = Edges.view(self).size
		position = Vector2.ZERO
		dsize = Vector2(span * k, span * k * 0.66)
		off = (size - dsize) * 0.5
		return
	k = MINIMAP_SCALE * 80.0 / WINDOW if windowed() else MINIMAP_SCALE
	var span: float = v.size.x + v.size.y
	dsize = Vector2(span * k, span * k * 0.66)
	size = Vector2(maxf(dsize.x, 170.0), dsize.y + 16.0)
	off = Vector2((size.x - dsize.x) * 0.5, 0)
	position = Vector2(1270 - size.x, 96)


func grid_to_mini(g: Vector2) -> Vector2:
	var v := view()
	var r := g - v.position
	return Vector2((r.x - r.y) * k + v.size.y * k, (r.x + r.y) * k * 0.66) + off


func show_tile(t: Vector2i) -> bool:
	if not explored():
		return true
	return t.x >= 0 and t.y >= 0 and t.x < game.map_w and t.y < game.map_h and seen[t.y * game.map_w + t.x] == 1

# Explored maps: reveal what lies within EXPLORE_R of the hero's tile when it changes.

func track(t: Vector2i) -> void:
	if t == last_tile or base == null:
		return
	last_tile = t
	if not explored():
		return
	var w: int = game.map_w
	var h: int = game.map_h
	for y in range(maxi(0, t.y - EXPLORE_R), mini(h, t.y + EXPLORE_R + 1)):
		for x in range(maxi(0, t.x - EXPLORE_R), mini(w, t.x + EXPLORE_R + 1)):
			if (x - t.x) * (x - t.x) + (y - t.y) * (y - t.y) <= EXPLORE_R * EXPLORE_R and seen[y * w + x] == 0:
				seen[y * w + x] = 1
				shown.set_pixel(x, y, base.get_pixel(x, y))
	(tex as ImageTexture).update(shown)

# A new map: `img` is the baked tiles. Explored maps start with none showing.

func set_map(img: Image) -> void:
	base = img
	last_tile = Vector2i(-9999, -9999)
	if explored():
		seen = PackedByteArray()
		seen.resize(game.map_w * game.map_h)
		shown = Image.create(game.map_w, game.map_h, false, Image.FORMAT_RGBA8)
		tex = ImageTexture.create_from_image(shown)
	else:
		tex = ImageTexture.create_from_image(img)
	configure()
	queue_redraw()


func coords_text() -> String:
	return "%s %d:%d" % [game.map_def.get("name", ""), game.player.x, game.player.y]


func _gui_input(event: InputEvent) -> void:
	if full and event is InputEventMouseButton and event.pressed:
		visible = false
		accept_event()


# T201: a dot is a picture of a disc, not a circle: those never batch, and each of the crew, the party and the foes awake was a draw call.
func dot(at: Vector2, r: float, col: Color) -> void:
	draw_texture_rect(disc, Rect2(at - Vector2(r, r), Vector2(r, r) * 2.0), false, col)


static func make_disc() -> Texture2D:
	var im := Image.create_empty(16, 16, false, Image.FORMAT_RGBA8)
	for y in 16:
		for x in 16:
			im.set_pixel(x, y, Color(1, 1, 1, clampf(8.0 - Vector2(x - 7.5, y - 7.5).length(), 0.0, 1.0)))
	return ImageTexture.create_from_image(im)


func _draw() -> void:
	if tex == null:
		return
	var v := view()
	var o := Vector2(v.size.y * k, 0) + off
	var corners := PackedVector2Array([grid_to_mini(v.position), grid_to_mini(v.position + Vector2(v.size.x, 0)),
		grid_to_mini(v.end), grid_to_mini(v.position + Vector2(0, v.size.y))])
	var frame := PackedVector2Array()
	var mid := off + dsize * 0.5
	if full:
		draw_rect(Rect2(Vector2.ZERO, size), Color(0, 0, 0, 0.72))
	for c in corners:
		frame.append(c + (c - mid).normalized() * 4.0)
	draw_colored_polygon(frame, Color(0.05, 0.04, 0.03, 0.8 if not full else 0.95))
	draw_set_transform_matrix(Transform2D(Vector2(k, k * 0.66), Vector2(-k, k * 0.66), o))
	draw_texture_rect_region(tex, Rect2(Vector2.ZERO, v.size), v, Color(1, 1, 1, 0.92))
	draw_set_transform_matrix(Transform2D.IDENTITY)
	var font := ThemeDB.fallback_font
	for p: Dictionary in game.portals:
		if not p.get("needs_clear", false) or game.cleared:
			var pt: Vector2i = p["tile"]
			if not v.has_point(Vector2(pt) + Vector2(0.5, 0.5)) or not show_tile(pt):
				continue
			var pp := grid_to_mini(Vector2(pt) + Vector2(0.5, 0.5))
			dot(pp, 3.5, p["color"])
			if full and (Maps.MAPS.has(p["to"]) or Dungeons.FLOORS.has(p["to"])) and (Maps.MAPS[p["to"]] if Maps.MAPS.has(p["to"]) else Dungeons.FLOORS[p["to"]]).get("theme") != "saltmere":    # dungeon mouths and stairs, not house doors (T92: nor the inn)
				var lbl: String = p["label"]
				var lw := font.get_string_size(lbl, HORIZONTAL_ALIGNMENT_LEFT, -1, 16).x
				var lp := pp + Vector2(-lw * 0.5, -9)
				draw_string_outline(font, lp, lbl, HORIZONTAL_ALIGNMENT_LEFT, -1, 16, 4, Color.BLACK)
				draw_string(font, lp, lbl, HORIZONTAL_ALIGNMENT_LEFT, -1, 16, p["color"].lightened(0.3))
	for n: Dictionary in game.npcs:
		var nt: Vector2 = n["draw"]
		if not v.has_point(nt + Vector2(0.5, 0.5)) or not show_tile(Vector2i(nt)):
			continue
		if n["kind"] == "sentry" or n["kind"] in Crew.KINDS:
			dot(grid_to_mini(nt + Vector2(0.5, 0.5)), 1.8, Color(0.5, 0.75, 1.0))
		elif NpcTypes.NPC_TYPES[n["kind"]].get("shop", false):
			dot(grid_to_mini(nt + Vector2(0.5, 0.5)), 3.0, Color(1.0, 0.78, 0.35))
	for m: Dictionary in game.monsters:
		var mt: Vector2 = m["draw"]
		if m["alive"] and v.has_point(mt + Vector2(0.5, 0.5)) and show_tile(Vector2i(mt)):
			dot(grid_to_mini(mt + Vector2(0.5, 0.5)), 1.6, Color(1.0, 0.3, 0.2))
	var hp := grid_to_mini(game.draw_grid + Vector2(0.5, 0.5))
	dot(hp, 3.5, Color.BLACK)
	dot(hp, 2.5, Color.WHITE)
	var txt := coords_text()
	var tw := font.get_string_size(txt, HORIZONTAL_ALIGNMENT_LEFT, -1, 14).x
	var tp := Vector2((size.x - tw) * 0.5, off.y + dsize.y + 13) if not full else Vector2((size.x - tw) * 0.5, 50)
	draw_string_outline(font, tp, txt, HORIZONTAL_ALIGNMENT_LEFT, -1, 14 if not full else 14, 4, Color.BLACK)
	draw_string(font, tp, txt, HORIZONTAL_ALIGNMENT_LEFT, -1, 14, Color(0.95, 0.78, 0.45))
