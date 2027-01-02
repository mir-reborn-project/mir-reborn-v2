extends RefCounted
# The map code, split out of main.gd (T59): loading a map and everything it builds on
# tiles (ground, blocks, props, buildings, doors, water, decals). Map state stays on
# main (`game.wall_nodes`, `game.props_by_tile`, ...) so tests that read it keep working.

const Air := preload("res://air.gd")   # T146: the air below ground
const Main := preload("res://main.gd")

var game: Main

# T60: everything standing on tiles is built per sector (CHUNK x CHUNK tiles) round the hero.
const SECTOR_BUILD := 2     # sectors within this many of the hero's (Chebyshev) are built
const SECTOR_FREE := 3      # sectors further than this are freed
const WORK_US := 3000       # microseconds of building a frame: a sector goes up in small steps (2026-12-26: whole ones froze the phone)
const SMALL_MAP := 96       # maps no wider or taller than this build every sector at load and keep them
var sectors := {}           # Vector2i sector -> the map's data there: tiles of blocks, props, doors, lamps, decor; building groups...
var built := {}             # Vector2i sector -> {"nodes", "decals", "glows"} for the sectors standing now
var build_queue: Array[Vector2i] = []
var jobs: Array = []        # [sector, step]: what is left to build of the sectors begun, in order
var hero_sector := Vector2i(-999, -999)
var all_built := false      # a small map: everything was built at load
const Spawns := preload("res://data/spawns.gd")
const MonsterTypes := preload("res://data/monster_types.gd")
const NO_SECTOR := Vector2i(-999, -999)   # a monster no sector keeps (summoned, dev-menu spawns)
var held: Array[Vector2i] = []   # T60b: sectors past SECTOR_FREE kept while one of their monsters is engaged
var clock := 0.0            # game seconds (main's update_monsters): a freed sector's dead count down while away
var map_chars: Array[String] = []
var door_tiles := {}        # every 'd' tile on the map (a door frame looks at its neighbours)
var torch_at := {}          # wall tile -> [offset, outward]: decided map-wide at load so torches come out the same every time
const FACE_DROP := 2.2         # T174: a drop this deep (m) is a face, and its top solid (a road's steep tile by the gorge is 1.7)
var scarp_lips := {}          # T174: the tiles over a scarp's face (place_rocks): solid, dark on the minimap...
var scarp_near := {}          # ...and those round them, whose ground is cut at the face, not folded (ground_row)
var sea_foot := {}              # T163b: the tiles of the sea cliffs' footprints: tiles_front takes them at 0 m
var prop_spots := {}        # every prop tile on the map (the minimap darkens them)
var cur: Array = []         # nodes of the sector being built (keep)
var shadow_static: Node2D   # first child of shadow_root: static shadows, binned by texture so they batch with no sorting
var shadow_bins := {}
var laid_bins := {}         # T192: the same for cobbles, in main's laid_root
var release_due := false   # T132: set by free_sector and load_map_def; update_sectors then calls release_unused
var wall_atlas: Texture2D   # T61: the map's block textures in one image (build_wall_atlas)
var wall_cells := {}        # texture name -> its cell index in wall_atlas (0: plain white)
var wall_mat: ShaderMaterial       # texture -> its bin in shadow_static
var baking := false        # T151: tools/gen_baked.gd: build everything from the lossless PNGs, never from a bake
var decal_paths := PackedStringArray()   # T151: the decal atlas's textures in the order they were packed
# T200: what a load works out from the map's tables alone, kept between visits (map id -> name -> what it made), so coming back
# through a door does not work it out again. Only what no visit, save or hour changes may go in (world.md).
const KEEP: Array[String] = ["saltmere"]
var kept := {}
var keeping := {}             # this load's: kept[map id], or on any other map (and a made-up one under a kept one's name) a passing one
var gate_tiles := {}          # T206: the ways through the town's rendered gates (they have their own posts and beam)
var rock_solid := {}          # T200: the tiles place_rocks shuts (true) and opens (false)
var shore_dist := PackedInt32Array()   # T96: per tile, half tiles from the water line through its own kind (build_shore)
var shore_wet := PackedByteArray()     # T96: per tile, 1 = water
var shore_fresh := PackedByteArray()   # T177: per tile, 0 the sea to 255 a river, a beck, the tarn, the marsh, and the land beside it (build_shore)
var flow_img: Image = null             # T177: the map's "river_flow", and the noise the banks wander by (shore_wander)
var noise_img: Image = null

const ATLAS_W := 2048         # decal/glow atlas width          # ground types ground.gdshader can blend on one map
const BLD_BOTTOM := 20      # must match BOTTOM in tools/render_buildings.py
const CHUNK := 16          # ground is built as meshes per CHUNK x CHUNK tiles, then cached by Godot
const Chatter := preload("res://data/chatter.gd")
const DOOR_H := 100.0       # height of timber doorway frames
const DayNight := preload("res://daynight.gd")
const FLOOR_SPAN := 8.0     # floor.png covers 8x8 tiles
const GROUND_LAYER_PX := 384   # ground texture size in the splat Texture2DArray
const GroundShader := preload("res://ground.gdshader")
const Gyms := preload("res://data/gyms.gd")
const Dungeons := preload("res://data/dungeons.gd")   # T71: generated floors (tools/gen_dungeon.py)
const Baked := preload("res://data/baked.gd")         # T151: baked ground arrays and atlases (tools/gen_baked.gd)
const DWalls := preload("res://data/dwalls.gd")     # T201: tools/pack_dwalls.py
const Elevation := preload("res://elevation.gd")
const CORNER := [Vector2(-0.5, -0.5), Vector2(0.5, -0.5), Vector2(0.5, 0.5), Vector2(-0.5, 0.5)]   # a diamond's, in grid units
const Interiors := preload("res://data/interiors.gd")
const Maps := preload("res://data/maps.gd")
const Props := preload("res://data/props.gd")
const SIDE_SPAN := 4.0      # wall_side.png covers 4 tiles along a wall run
const SPLAT_MAX := 12
const TILE_H := 64
const TILE_W := 96
const TOP_SPAN := 4.0       # wall_top.png covers 4x4 tiles
const WALL_ALT_CHANCE := 0.3  # share of wall blocks using wall_side_1.png
const WallShader := preload("res://wall.gdshader")
const WaterShader := preload("res://water.gdshader")
const MillWheel := preload("res://mill_wheel.gd")
const PewGhosts := preload("res://pew_ghosts.gd")      # T207
const FallsShader := preload("res://falls.gdshader")     # T192
const SEA_PAST := 64        # T96: tiles the sea runs on past a map edge that is sea (no black in the zoomed-out view)
const SEA_END := 4          # T96: a sea run this close to a corner runs on round it
const SHORE_SEA := 10.0     # T96: tiles out from the water line the shore field reaches (deeper is open sea)
const STEEP_FADE := 6         # T188: tiles over which a "shore_steep" rect's deep water comes up to the depth round it
const SHORE_LAND := 4.0     # T96: tiles inland it reaches (the wet band, the tide line)
const SHORE_CELL := 8       # T96: tiles in one cell of the openness grid
const STEPS8: Array[Vector3i] = [Vector3i(1, 0, 2), Vector3i(-1, 0, 2), Vector3i(0, 1, 2), Vector3i(0, -1, 2),
	Vector3i(1, 1, 3), Vector3i(-1, 1, 3), Vector3i(1, -1, 3), Vector3i(-1, -1, 3)]   # (dx, dy, half tiles)

# One raised isometric block, y-sorted with the actors so it hides what is behind it.
const TILE_M := 1.05         # a tile's edge in metres
const WHOLE := Rect2(-0.5, -0.5, 1.0, 1.0)

class WallBlock extends Node2D:
	var tile := Vector2i.ZERO
	var h := 44.0
	var left_local := false       # true: texture fits this one face (a door), not the wall run
	var right_local := false
	var tint := Color.WHITE
	var atlas: Texture2D          # the map's wall atlas (build_wall_atlas); cells index wall.gdshader's `cells`
	var top_cell := 0
	var left_cell := 0
	var right_cell := 0
	var parts: Array[Rect2] = [WHOLE]     # T167: what of the tile is wall, in tiles from its middle, back to front
	var mesh: ArrayMesh           # kept here: the canvas item only holds its RID

	func _draw() -> void:
		var up := Vector2(0, -h)
		var x := float(tile.x)
		var y := float(tile.y)
		var verts := PackedVector2Array()
		var uvs := PackedVector2Array()
		var cols := PackedColorArray()
		for r: Rect2 in parts:
			var p := r.position
			var q := r.end
			var n := _at(p)
			var e := _at(Vector2(q.x, p.y))
			var s := _at(q)
			var w := _at(Vector2(p.x, q.y))
			# Side UVs follow the wall run, so bricks continue from block to block.
			var l0 := p.x + 0.5 if left_local else (x + p.x + 0.5) / SIDE_SPAN
			var l1 := q.x + 0.5 if left_local else (x + q.x + 0.5) / SIDE_SPAN
			var r0 := 0.5 - q.y if right_local else (0.5 - y - q.y) / SIDE_SPAN
			var r1 := 0.5 - p.y if right_local else (0.5 - y - p.y) / SIDE_SPAN
			var lu := [Vector2(l0, 0), Vector2(l1, 0), Vector2(l1, 1), Vector2(l0, 1)]
			var ru := [Vector2(r0, 0), Vector2(r1, 0), Vector2(r1, 1), Vector2(r0, 1)]
			var tu := [
				Vector2(x + p.x, y + p.y) / TOP_SPAN, Vector2(x + q.x, y + p.y) / TOP_SPAN,
				Vector2(x + q.x, y + q.y) / TOP_SPAN, Vector2(x + p.x, y + q.y) / TOP_SPAN]
			_quad(verts, uvs, cols, [w + up, s + up, s, w], lu, tint * Color(0.82, 0.82, 0.82), left_cell)
			_quad(verts, uvs, cols, [s + up, e + up, e, s], ru, tint * Color(0.6, 0.6, 0.6), right_cell)
			_quad(verts, uvs, cols, [n + up, e + up, s + up, w + up], tu, tint, top_cell)
		var arrays := []
		arrays.resize(Mesh.ARRAY_MAX)
		arrays[Mesh.ARRAY_VERTEX] = verts
		arrays[Mesh.ARRAY_TEX_UV] = uvs
		arrays[Mesh.ARRAY_COLOR] = cols
		mesh = ArrayMesh.new()
		mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
		draw_mesh(mesh, atlas)

	static func _at(g: Vector2) -> Vector2:
		return Vector2((g.x - g.y) * TILE_W * 0.5, (g.x + g.y) * TILE_H * 0.5)

	# A quad as two triangles; the colour's alpha is the face's cell index (wall.gdshader).
	static func _quad(verts: PackedVector2Array, uvs: PackedVector2Array, cols: PackedColorArray,
			p: Array, uv: Array, c: Color, cell: int) -> void:
		c.a = cell / 255.0
		for k in [0, 1, 2, 0, 2, 3]:
			verts.append(p[k])
			uvs.append(uv[k])
			cols.append(c)


# A texture stretched over a vertical face between two ground points (e.g. a cave mouth).
class FaceDecal extends Node2D:
	var tex: Texture2D
	var a := Vector2.ZERO
	var b := Vector2.ZERO
	var h := 90.0

	func _draw() -> void:
		var up := Vector2(0, -h)
		draw_polygon(PackedVector2Array([a + up, b + up, b, a]), PackedColorArray([Color.WHITE]),
			PackedVector2Array([Vector2(0, 0), Vector2(1, 0), Vector2(1, 1), Vector2(0, 1)]), tex)


# A square of map tiles drawn once; Godot keeps the result and skips it when off screen.
class Chunk extends Node2D:
	var fn: Callable
	var rect: Rect2i
	var meshes: Array = []   # keeps the ground meshes alive while Godot draws them (made before, by ground_steps)

	func _draw() -> void:
		if not is_queued_for_deletion():    # two maps loaded in one frame: the old map's chunks must not draw the new one's data
			fn.call(self, rect)


# Upright timber of a doorway frame.
class DoorPost extends Node2D:
	var wood: Texture2D

	func _draw() -> void:
		var w := 7.0
		var pts := PackedVector2Array([Vector2(-w, 0), Vector2(w, 0), Vector2(w, -DOOR_H), Vector2(-w, -DOOR_H)])
		var uv := PackedVector2Array([Vector2(0, DOOR_H / 128.0), Vector2(1, DOOR_H / 128.0), Vector2(1, 0), Vector2(0, 0)])
		draw_polygon(pts, PackedColorArray([Color(0.9, 0.9, 0.9)]), uv, wood)
		pts.append(pts[0])
		draw_polyline(pts, Color(0.08, 0.05, 0.03), 1.5)
		draw_rect(Rect2(Vector2(-w - 2, -DOOR_H - 6), Vector2(w * 2 + 4, 8)), Color(0.18, 0.12, 0.08))


# Cross beam of a doorway frame, from a to b (local), at the top of the posts.
class DoorBeam extends Node2D:
	var wood: Texture2D
	var a := Vector2.ZERO
	var b := Vector2.ZERO

	func _draw() -> void:
		var up := Vector2(0, -DOOR_H)
		var th := Vector2(0, 12)
		var pts := PackedVector2Array([a + up, b + up, b + up + th, a + up + th])
		var l := a.distance_to(b) / 128.0
		var uv := PackedVector2Array([Vector2(0, 0), Vector2(0, l), Vector2(1, l), Vector2(1, 0)])
		draw_polygon(pts, PackedColorArray([Color(0.75, 0.75, 0.75)]), uv, wood)
		pts.append(pts[0])
		draw_polyline(pts, Color(0.08, 0.05, 0.03), 1.5)


# Textures for a map theme live in res://tiles/<theme>/ (see tools/gen_tiles.py,
# tools/gen_props.py). Named textures load on first use; decals, glows and props
# are grouped by kind from their file names (decal_<kind>_<n>.png etc.).
func load_theme(theme_id: String) -> void:
	var dir := "res://tiles/%s/" % theme_id
	game.theme = {"dir": dir, "id": theme_id, "tex": {}, "decals": {}, "glows": [], "props": {}, "avg": {}, "stem": {}, "shadow": {}, "prop_files": {}}
	var files := Array(ResourceLoader.list_directory(dir))
	files.sort()
	for f: String in files:
		if not f.ends_with(".png"):
			continue
		var stem := f.get_basename()
		if f.begins_with("glow_"):
			var gkind := stem.substr(5, stem.rfind("_") - 5)
			if not game.map_def.has("glow_kinds") or gkind in game.map_def["glow_kinds"]:   # T136: a floor's own glows
				game.theme["glows"].append(load(dir + f))
		elif f.begins_with("decal_") or f.begins_with("prop_"):
			var group: String = "decals" if f.begins_with("decal_") else "props"
			var kind := stem.substr(stem.find("_") + 1)
			kind = kind.substr(0, kind.rfind("_"))
			if not game.theme[group].has(kind):
				game.theme[group][kind] = []
			if group == "props":     # T132: loaded the first time the map builds one (theme_props)
				game.theme["prop_files"][kind] = game.theme["prop_files"].get(kind, []) + [stem]
				continue
			var tex: Texture2D = load(dir + f)
			game.theme[group][kind].append(tex)
			game.theme["stem"][tex] = stem
	game.theme["props"] = {}
	build_decal_atlas()


# T132: a prop kind's sprites and their ground shadows (rendered with them, tools/render_props3d.py),
# loaded the first time the map builds one, so a map holds only the kinds it draws (the inn not the harbour's).
func theme_props(kind: String) -> Array:
	var props: Dictionary = game.theme["props"]
	if not props.has(kind):
		var list := []
		for stem: String in game.theme["prop_files"].get(kind, []):
			var tex: Texture2D = load(game.theme["dir"] + stem + ".png")
			list.append(tex)
			game.theme["stem"][tex] = stem
			var sh := game.try_tex(game.theme["dir"] + "shadow_" + stem.substr(5) + ".png")
			if sh != null:
				game.theme["shadow"][tex] = sh
		props[kind] = list
	return props[kind]


# T61: every block texture the map names (top, side, side_alt, door) goes into one atlas, so a
# WallBlock is one draw call. Each cell sits in a 2 px border of its own wrapped pixels (the
# shader wraps UVs inside the cell and bilinear filtering reads past its edge).
func build_wall_atlas() -> void:
	const PAD := 2
	const MAX_CELLS := 16
	var names: Array[String] = []
	for def: Dictionary in game.map_def.get("blocks", {}).values():
		for key in ["top", "side", "side_alt", "door"]:
			var n: String = def.get(key, "")
			if n != "" and not names.has(n) and game.ttex(n) != null:
				names.append(n)
	if names.size() > MAX_CELLS - 1:
		push_warning("wall atlas: %d textures, %d fit" % [names.size(), MAX_CELLS - 1])
		names.resize(MAX_CELLS - 1)
	var sizes: Array[Vector2i] = [Vector2i(4, 4)]     # the plain white cell's, then each texture's
	for n in names:
		sizes.append(Vector2i(game.ttex(n).get_size()))
	var places: Array[Vector2i] = []
	var x := 0
	var y := 0
	var row_h := 0
	for sz in sizes:
		var cw := sz.x + PAD * 2
		if x + cw > ATLAS_W:
			x = 0
			y += row_h
			row_h = 0
		places.append(Vector2i(x + PAD, y + PAD))
		x += cw
		row_h = maxi(row_h, sz.y + PAD * 2)
	var size := Vector2(ATLAS_W, ceili((y + row_h) / 4.0) * 4)    # T151: whole 4x4 blocks, so a bake compresses as is
	var cells := PackedColorArray()
	cells.resize(MAX_CELLS)
	wall_cells = {}
	# T151: a bake (tools/gen_baked.gd) of these textures, VRAM-compressed (a quarter of RGBA8 or less)
	var bk: Dictionary = Baked.WALLS.get(game.map_id, {})
	var baked: Texture2D = null
	if not baking and PackedStringArray(bk.get("names", [])) == PackedStringArray(names) and ResourceLoader.exists(bk.get("path", "")):
		baked = load(bk["path"])
		if baked != null and Vector2(baked.get_size()) != size:
			baked = null
	var atlas: Image = null
	if baked == null:
		atlas = Image.create(int(size.x), int(size.y), false, Image.FORMAT_RGBA8)
	for k in sizes.size():
		var w := sizes[k].x
		var h := sizes[k].y
		cells[k] = Color(places[k].x / size.x, places[k].y / size.y, w / size.x, h / size.y)
		if k > 0:
			wall_cells[names[k - 1]] = k
		if atlas == null:
			continue
		var img: Image
		if k == 0:
			img = Image.create(4, 4, false, Image.FORMAT_RGBA8)
			img.fill(Color.WHITE)
		else:
			img = src_image(game.ttex(names[k - 1]))
			img.convert(Image.FORMAT_RGBA8)
		for j in range(-1, 2):
			for i in range(-1, 2):    # the wrapped border: neighbouring copies, clipped to this cell's padded box
				var at := places[k] + Vector2i(i * w, j * h)
				var box := Rect2i(places[k] - Vector2i.ONE * PAD, Vector2i(w, h) + Vector2i.ONE * PAD * 2)
				var vis := Rect2i(at, Vector2i(w, h)).intersection(box)
				if vis.has_area():
					atlas.blit_rect(img, Rect2i(vis.position - at, vis.size), vis.position)
	wall_atlas = baked if baked != null else ImageTexture.create_from_image(atlas)
	wall_mat = ShaderMaterial.new()
	wall_mat.shader = WallShader
	var vecs := PackedVector4Array()
	for c in cells:
		vecs.append(Vector4(c.r, c.g, c.b, c.a))
	wall_mat.set_shader_parameter("cells", vecs)


# Packs all decal and glow images into one texture, so they draw in a few batches
# instead of one draw call each. theme["region"][texture] = where it sits in the atlas.
func build_decal_atlas() -> void:
	var texs: Array = game.theme["glows"].duplicate()
	for kind in game.theme["decals"]:
		texs.append_array(game.theme["decals"][kind])
	texs.sort_custom(func(a: Texture2D, b: Texture2D) -> bool: return a.get_height() > b.get_height())   # T132: rows pack tighter
	game.theme["region"] = {}
	game.theme["atlas"] = null
	if texs.is_empty():
		return
	# shelf-pack into rows at most ATLAS_W wide (phones: textures <= 2048 px)
	var places := []
	var x := 0
	var y := 0
	var row_h := 0
	for t: Texture2D in texs:
		if x + t.get_width() > ATLAS_W:
			x = 0
			y += row_h + 2
			row_h = 0
		places.append(Vector2i(x, y))
		x += t.get_width() + 2
		row_h = maxi(row_h, t.get_height())
	var size := Vector2i(ATLAS_W, ceili((y + row_h) / 4.0) * 4)    # T151: whole 4x4 blocks, so a bake compresses as is
	decal_paths = PackedStringArray()
	for t: Texture2D in texs:
		decal_paths.append(t.resource_path)
	# T151: a bake (tools/gen_baked.gd) of these textures, VRAM-compressed (a quarter of RGBA8)
	var bk: Dictionary = Baked.DECALS.get(game.theme["id"], {})
	var baked: Texture2D = null
	if not baking and PackedStringArray(bk.get("paths", [])) == decal_paths and ResourceLoader.exists(bk.get("path", "")):
		baked = load(bk["path"])
		if baked != null and Vector2i(baked.get_size()) != size:
			baked = null
	var img: Image = null
	if baked == null:
		img = Image.create(size.x, size.y, false, Image.FORMAT_RGBA8)
	for k in texs.size():
		var t: Texture2D = texs[k]
		game.theme["region"][t] = Rect2(Vector2(places[k]), t.get_size())
		if img != null:
			var src := src_image(t)
			src.convert(Image.FORMAT_RGBA8)
			img.blit_rect(src, Rect2i(Vector2i.ZERO, src.get_size()), places[k])
	game.theme["atlas"] = baked if baked != null else ImageTexture.create_from_image(img)


# T151: a texture's pixels, decompressed; when baking, the lossless PNG it was imported from
# (a bake is compressed once, from the source, never from an already compressed import).
func src_image(t: Texture2D) -> Image:
	var img: Image = null
	if baking and t.resource_path != "":
		img = Image.load_from_file(ProjectSettings.globalize_path(t.resource_path))
	if img == null:
		img = t.get_image()
	if img != null and img.is_compressed():
		img.decompress()
	return img


func load_map(id: String, at) -> void:   # at: a marker char, or the Vector2i tile to stand on
	load_map_def(id, Maps.MAPS[id] if Maps.MAPS.has(id) else (Gyms.GYMS[id] if Gyms.GYMS.has(id) else (Dungeons.FLOORS[id] if Dungeons.FLOORS.has(id) else Interiors.build(id))), at)


# T60: a map from its definition, so tests can load made-up maps (big_map.gd tiles Saltmere 4x4).
func load_map_def(id: String, def: Dictionary, at) -> void:
	game.remember_floor()    # T70
	game.smoulders.clear()
	past = def.get("past", {})        # T175 (only on the rows it was made for: a test tiles them)
	if not past.is_empty() and past["of"] != Vector2i((def["rows"][0] as String).length(), (def["rows"] as Array).size()):
		past = {}
	game.elev = Elevation.new(def["heights"], past) if def.has("heights") else null
	keeping = {}      # T200
	if id in KEEP and is_same(def, Maps.MAPS[id]) and not baking:
		if not kept.has(id):
			kept[id] = keeping
		keeping = kept[id]
	for m: Dictionary in game.monsters:
		(m["spr"] as Node).queue_free()
	game.monsters.clear()
	for n: Dictionary in game.npcs:
		(n["spr"] as Node).queue_free()
	game.npcs.clear()
	if game.chat_ui != null:
		game.chat_ui.clear_bubbles()
	for w in game.wall_nodes:      # (untyped: a freed sector's go from the list only once all are freed, sweep_walls)
		if is_instance_valid(w):
			(w as Node).queue_free()
	game.wall_nodes.clear()
	for c: Node in game.chunk_nodes:
		c.queue_free()
	game.chunk_nodes.clear()
	sectors.clear()
	built.clear()
	build_queue.clear()
	jobs.clear()
	held.clear()
	hero_sector = Vector2i(-999, -999)
	door_tiles.clear()
	torch_at.clear()
	prop_spots.clear()
	cur = []
	if shadow_static != null and is_instance_valid(shadow_static):
		shadow_static.queue_free()
	shadow_static = Node2D.new()
	game.shadow_root.add_child(shadow_static)
	game.shadow_root.move_child(shadow_static, 0)
	shadow_bins.clear()
	for c in game.laid_root.get_children():
		c.queue_free()
	laid_bins.clear()
	game.props_by_tile.clear()
	game.tall_props.clear()
	game.faded.clear()
	game.buildings.clear()
	game.floaters.clear()
	game.flashes.clear()
	game.bolts.clear()
	game.fire_rings.clear()
	if game.abilities != null:
		game.abilities.power = 0
	game.attack_target = null
	game.attacking = false
	game.chat_with = null
	game.trade_with = null
	game.train_with = null   # T121
	if game.shop_ui != null:
		game.shop_ui.visible = false
		game.train_ui.visible = false
		game.talent_ui.close()
		game.quest_ui.close()

	game.map_id = id
	game.map_def = def
	var sun_def: Dictionary = game.map_def.get("sun", {})
	game.sun = Props.SUN if game.map_def.has("sun") else Vector2.ZERO
	game.shadow_root.visible = game.sun != Vector2.ZERO
	var shade: Color = sun_def.get("colour", Color.BLACK)
	game.shadow_root.self_modulate = Color(1, 1, 1, float(sun_def.get("alpha", 0.5)))
	game.shadow_root.modulate = Color.WHITE
	game.shadow_tint = shade
	game.tex_cache.clear()   # sheets not used on the new map get freed
	game.sheet_used.clear()
	load_theme(game.map_def.get("theme", id))
	build_wall_atlas()
	game.decals.clear()
	game.glows.clear()
	game.water_tiles.clear()
	var rng := RandomNumberGenerator.new()
	rng.seed = hash(id)  # same townsfolk every visit (decals and glows are seeded by tile: build_decor)
	var rows: Array = game.map_def["rows"]
	game.map_h = rows.size()
	game.map_w = 0
	for r: String in rows:
		game.map_w = maxi(game.map_w, r.length())
	game.astar = AStarGrid2D.new()
	game.astar.region = Rect2i(0, 0, game.map_w, game.map_h)
	game.astar.diagonal_mode = AStarGrid2D.DIAGONAL_MODE_ONLY_IF_NO_OBSTACLES
	game.astar.default_compute_heuristic = AStarGrid2D.HEURISTIC_OCTILE
	game.astar.default_estimate_heuristic = AStarGrid2D.HEURISTIC_OCTILE
	game.astar.update()

	var gdefs: Dictionary = game.map_def.get("ground", {})
	var bdefs: Dictionary = game.map_def.get("blocks", {})
	var propdefs: Dictionary = game.map_def.get("props", {})
	var structdefs: Dictionary = game.map_def.get("structures", {})
	var npcdefs: Dictionary = game.map_def.get("npcs", {})
	var spawns: Dictionary = game.map_def.get("spawns", {})
	var elite_tiles: Array = game.map_def.get("elite_tiles", [])
	var pdefs: Dictionary = game.map_def.get("portals", {})
	var impassable: Array = game.map_def.get("impassable_ground", [])
	game.ground_names.clear()
	var gindex := {}
	for c: String in gdefs:
		var gname: String = gdefs[c]
		if not gindex.has(gname):
			gindex[gname] = game.ground_names.size()
			game.ground_names.append(gname)
	var default_ground: String = game.map_def.get("default_ground", "")
	if default_ground != "" and not gindex.has(default_ground):
		gindex[default_ground] = game.ground_names.size()
		game.ground_names.append(default_ground)
	game.ground_spans = PackedFloat32Array()
	var spans: Dictionary = game.map_def.get("ground_span", {})
	for gname in game.ground_names:
		game.ground_spans.append(float(spans.get(gname, FLOOR_SPAN)))
	game.ground = PackedInt32Array()
	game.ground.resize(game.map_w * game.map_h)
	game.ground.fill(-1)

	# Pass 1: what each character is.
	map_chars.clear()
	var chars := map_chars
	var inherit: Array[Vector2i] = []   # walkable markers and props take their neighbours' ground
	game.floor_tiles.clear()
	game.torches.clear()
	game.crystals.enter()
	game.rebuild_map_lights()
	for fire: Dictionary in game.map_fire_defs():
		add_fire_glow(fire)
	game.lamps.clear()
	game.door_lamps.clear()
	game.lamp_glows.clear()
	var block_tiles: Array[Vector2i] = []
	var marked: Array[Vector2i] = []     # floor tiles with a char of their own (portals, doors, spawns, townsfolk, markers)
	var bld_defs: Dictionary = game.map_def.get("buildings", {})
	var bld_tiles: Array[Vector2i] = []
	var struct_tiles: Array[Vector2i] = []
	game.markers.clear()
	game.portals.clear()
	game.cleared = false
	for y in game.map_h:
		var row: String = rows[y]
		for x in game.map_w:
			var ch := row[x] if x < row.length() else " "
			chars.append(ch)
			var t := Vector2i(x, y)
			if bld_defs.has(ch):
				bld_tiles.append(t)
			if structdefs.has(ch):
				struct_tiles.append(t)
			if ch == " ":
				game.astar.set_point_solid(t, true)
			elif bdefs.has(ch):
				game.astar.set_point_solid(t, true)
				block_tiles.append(t)
				if bld_defs.has(ch):
					inherit.append(t)   # ground under a building shows round its edges
			elif gdefs.has(ch):
				game.ground[y * game.map_w + x] = gindex[gdefs[ch]]
				if ch in impassable:
					game.astar.set_point_solid(t, true)
					game.water_tiles.append(t)
				else:
					game.floor_tiles.append(t)
			elif structdefs.has(ch):
				game.astar.set_point_solid(t, true)
				inherit.append(t)
			elif propdefs.has(ch) and str(propdefs[ch]) in ["tree", "pine"] and blown_down(t):      # T176
				chars[-1] = "."
				game.floor_tiles.append(t)
				inherit.append(t)
			elif propdefs.has(ch):
				game.astar.set_point_solid(t, true)
				sector_data(t)["props"].append(t)
				prop_spots[t] = true
				inherit.append(t)
				if str(propdefs[ch]) == "lamppost":
					var foot := game.grid_to_screen(Vector2(t))
					game.lamps.append(foot + Vector2(0, -DayNight.LAMP_FOOT_LIFT))
					sector_data(t)["lamps"].append(t)     # its glow is built with the sector
			elif bld_defs.has(ch):     # T171: a house is solid though not a block (a "blocks" row would change the baked atlas)
				game.astar.set_point_solid(t, true)
				inherit.append(t)
			else:
				game.floor_tiles.append(t)
				inherit.append(t)
				if ch != "." and ch != "*":
					game.markers[ch] = t
					marked.append(t)

	for k: String in game.map_def.get("places", {}):     # T204
		game.markers[k] = game.map_def["places"][k]

	map_chars = chars
	for t in block_tiles:     # T167: the floor runs on under a thin partition
		if bdefs[chars[t.y * game.map_w + t.x]].has("thick") and is_partition(t):
			inherit.append(t)

	# Pass 2: markers and props take the most common ground around them.
	for t in inherit:
		var counts := {}
		for dy in range(-1, 2):
			for dx in range(-1, 2):
				var n := t + Vector2i(dx, dy)
				if n.x >= 0 and n.y >= 0 and n.x < game.map_w and n.y < game.map_h:
					var g := game.ground[n.y * game.map_w + n.x]
					if g >= 0:
						counts[g] = counts.get(g, 0) + 1
		var best := gindex.get(default_ground, -1) as int
		var most := 0
		for g in counts:
			if counts[g] > most:
				most = counts[g]
				best = g
		game.ground[t.y * game.map_w + t.x] = best

	lay_past(gindex)

	# Pass 3: what stands on each floor tile. Portals and townsfolk are map-wide; monsters (T60b),
	# decals and glows are made when their sector is built (build_monsters, build_decor).
	for t in marked:
		var ch: String = chars[t.y * game.map_w + t.x]
		if pdefs.has(ch):
			var p: Dictionary = (pdefs[ch] as Dictionary).duplicate()
			p["tile"] = t
			game.portals.append(p)
			continue
		if ch == "d":
			door_tiles[t] = true
			sector_data(t)["doors"].append(t)
		if spawns.has(ch):
			sector_data(t)["spawns"].append({"type": spawns[ch], "tile": t, "guard": elite_tiles.has(t)})   # T137: a landmark's elite
		if npcdefs.has(ch):
			game.spawn_npc(npcdefs[ch], t, rng)
			if game.map_def.get("crowds", false) and npcdefs[ch] in Chatter.GROUP_KINDS:
				game.spawn_group(npcdefs[ch], t)

	# T100c: the boatmen at each end of a crossing (the map's "boatmen": tile, face, where he lands you, what he offers)
	for b: Dictionary in game.map_def.get("boatmen", []):
		game.spawn_npc("boatman", b["tile"], rng)
		var bn: Dictionary = game.npcs[game.npcs.size() - 1]
		bn["face"] = b["face"]
		bn["ferry_to"] = b["to"]
		bn["offer"] = b["offer"]

	for f: Dictionary in game.map_def.get("folk", []):      # T205: people by tile, where the rows' letters are used up
		game.spawn_npc(f["kind"], f["tile"], rng)
		game.npcs[game.npcs.size() - 1]["face"] = f["face"]

	if game.map_def.has("yard"):      # T129c: the guard's captain, inside the barracks' yard
		game.spawn_npc("guard_captain", game.map_def["yard"]["captain"], rng)

	floor_rules()

	# Decals a map places by hand (the inn's rug): 3D renders with their shadow baked in.
	for fd: Dictionary in game.map_def.get("fixed_decals", []):
		var list: Array = game.theme["decals"].get(fd["kind"], [])
		if list.is_empty():
			continue
		var fpos: Vector2 = fd["at"]
		var ft := Vector2i(fpos.round())
		var ftex: Texture2D = list[0]
		var fa = game.sprite_anchor(ftex)
		if fa != null:
			sector_data(ft)["fixed"].append({"tile": ft, "tex": ftex, "off": game.grid_to_screen(fpos) - game.grid_to_screen(Vector2(ft)),
				"flip": false, "anchor": fa})

	# Pre-rendered buildings replace their blocks (the tiles stay solid).
	var covered := place_buildings(chars, bld_tiles)
	place_structures(chars, struct_tiles)
	place_rocks()
	# T66: spawn lists (data/spawns.gd, or the map's "spawn_lists"): each puts `count` monsters on free tiles within
	# `r` of `at`, seeded by list and map so the same every load; they are filed under their sectors like row spawns.
	# T171: chosen after place_rocks, so none stands inside a cliff.
	var taken := {}
	for p: Dictionary in game.portals:
		taken[p["tile"]] = true
	var lists: Array = game.map_def.get("spawn_lists", Spawns.LISTS.get(game.map_id, []))
	for li in lists.size():
		var L: Dictionary = lists[li]
		var lrng := RandomNumberGenerator.new()
		lrng.seed = hash(Vector3i(li, L["at"].x, hash(game.map_id)))
		var placed := 0
		for _try in int(L["count"]) * 30:
			if placed >= int(L["count"]):
				break
			var r: int = L["r"]
			var t: Vector2i = L["at"] + Vector2i(lrng.randi_range(-r, r), lrng.randi_range(-r, r))
			if (t - L["at"]).length() > r or taken.has(t) or door_tiles.has(t) or game.is_solid(t):
				continue
			taken[t] = true
			sector_data(t)["spawns"].append({"type": L["kind"], "tile": t, "list": L})
			placed += 1

	# Blocks: only those touching open ground are built; the rest stays as void.
	var torch_chance: float = game.map_def.get("torch_chance", 0.0)
	game.crystals.plan()
	var torch_tiles: Array[Vector2i] = []
	for t in block_tiles:
		if covered.has(t):
			continue
		var touches := false
		for dy in range(-1, 2):
			for dx in range(-1, 2):
				if not touches and (ground_at(t + Vector2i(dx, dy)) >= 0 or not game.is_solid(t + Vector2i(dx, dy))):
					touches = true
		if touches:
			sector_data(t)["blocks"].append(t)
			if torch_chance > 0.0:
				plan_torch(t, 1.0 if game.map_def.get("torch_at", []).has(t) else game.crystals.chance(t, torch_chance), torch_tiles)   # T137: a landmark's torches

	if game.elev != null:
		check_pads()

	game.player = (at as Vector2i) if at is Vector2i else game.markers.get(at, game.markers["S"])
	game.stand_here()   # T169: no door takes him where a map sets him down
	game.draw_grid = Vector2(game.player)
	game.moving = false
	game.ground_items.clear()
	game.last_pickup_tile = game.player
	game.salt_id = ""
	if game.inv.hero_class != "":   # T69: the save notes where the hero stands (T100: not before a hero is chosen: the
		game.inv.save()             # start screen offers New hero only when a save exists)
	build_chunks()
	all_built = game.map_w <= SMALL_MAP and game.map_h <= SMALL_MAP
	if all_built:
		for sy in range(0, ceili(game.map_h / float(CHUNK))):
			for sx in range(0, ceili(game.map_w / float(CHUNK))):
				var s := Vector2i(sx, sy)
				for step: Callable in build_sector(s):
					run_step(s, step)
	else:
		update_sectors(true)
	build_minimap()
	release_due = true    # T132: the ground photos and wall faces, now in the ground array and the wall atlas
	game.title_label.text = "Mir Reborn %s  —  %s" % [game.VERSION, game.map_def["name"]]
	game.show_banner(game.map_def["name"])
	game.quest_event("reach", id)   # T170: after the name, so "Quest complete" follows it
	game.spawn_wildlife()
	game.trade_road.on_load()    # T129a
	game.guard_yard.on_load()    # T129c
	game.outside.on_load(id)     # T128
	game.outside.on_load(id)     # T128


# ---------------------------------------------------------------- past the map's edge (T175)
# A map's "past" (tools/past.py) is a band "m" tiles deep past its west, north and east edges: ground, heights, the faces of
# the steps that cross the edge and what grows and lies there, darkening over its outer half (past_fade, ground.gdshader).
# Nothing in it is solid or in a table a path or a save reads; the edge's own tiles are what stops him. It is built in
# strips with the sectors: a strip's key is a sector of -1, or one past the last column.

var past := {}                  # the map's "past", {} for none
var past_ground := {}           # tile past the edge -> its ground's index
var past_at := {}               # strip -> {"rocks": [...], "things": [...]}
var past_sheet: Texture2D       # the baked sheet of what stands there (tools/gen_baked.gd), null until one is drawn
var past_back: Node2D           # what stands past the west and north edges: behind every actor
var past_front: Node2D          # and past the east one, nearer the camera than all of them


func strip_of(t: Vector2) -> Vector2i:
	return Vector2i(-1 if t.x < 0.0 else mini(floori(t.x / CHUNK), ceili(game.map_w / float(CHUNK))), maxi(-1, floori(t.y / CHUNK)))


func lay_past(gindex: Dictionary) -> void:
	past_ground.clear()
	past_at.clear()
	for n: Node2D in [past_back, past_front]:
		if n != null:
			n.queue_free()
	past_back = null
	past_front = null
	past_sheet = null
	if past.is_empty():
		return
	past_back = Node2D.new()
	past_front = Node2D.new()
	for n: Node2D in [past_back, past_front]:
		n.y_sort_enabled = true
		n.texture_repeat = CanvasItem.TEXTURE_REPEAT_DISABLED
		game.add_child(n)
	game.move_child(past_back, game.actors.get_index())
	game.move_child(past_front, game.actors.get_index() + 1)
	var m: int = past["m"]
	var gdefs: Dictionary = game.map_def.get("ground", {})
	var of := {}
	for ch: String in gdefs:
		of[ch.unicode_at(0)] = gindex[gdefs[ch]]
	for r in game.map_h + m:
		var row: String = past["ground"][r]
		for i in row.length():
			var g: int = of.get(row.unicode_at(i), -1)
			if g >= 0:
				past_ground[Vector2i(i - m if r < m or i < m else game.map_w + i - m, r - m)] = g
	var stop: Array = past["stop"]
	var dirt: int = gindex.get("dirt", -1)
	for y in game.map_h:
		for x in game.map_w if y < stop[1] else stop[0] + stop[2]:
			var t := Vector2i(x if y < stop[1] or x < stop[0] else game.map_w - 1 - (x - stop[0]), y)
			if ground_at(t) != dirt:
				game.astar.set_point_solid(t, true)
	for kind: String in ["rocks", "things"]:
		for one: Array in past[kind]:
			var s := strip_of(Vector2(one[1], one[2]) + (Vector2(1.5, 1.5) if kind == "rocks" else Vector2.ZERO))
			if s.x >= 0 and s.y >= 0 and s.x * CHUNK < game.map_w:      # (on the edge's own solid tiles: the strip beside it)
				s = Vector2i(s.x, -1) if one[2] < stop[1] else Vector2i(-1 if one[1] < stop[0] else ceili(game.map_w / float(CHUNK)), s.y)
			if not past_at.has(s):
				past_at[s] = {"rocks": [], "things": []}
			past_at[s][kind].append(one)


# A tap past the edge, or on its solid tiles, is a tap on the nearest tile inside them (main.gd tap_world).
func inside(t: Vector2i) -> Vector2i:
	var stop: Array = past.get("stop", [0, 0, 0])
	var c := t.clamp(Vector2i.ZERO, Vector2i(game.map_w - 1, game.map_h - 1))
	if past.is_empty() or not game.is_solid(c):
		return c
	return c.clamp(Vector2i(stop[0], stop[1]), Vector2i(game.map_w - 1 - stop[2], game.map_h - 1))


# How much of its light a thing at g keeps: all of it on the map and near the edge, none by the band's end.
func past_fade(g: Vector2) -> float:
	var d := maxf(maxf(-0.5 - g.x, g.x + 0.5 - game.map_w), -0.5 - g.y)
	var m: float = past["m"]
	return 1.0 - smoothstep(m * 0.5, m - 1.0, d)


func build_strip(s: Vector2i) -> Array[Callable]:
	var steps: Array[Callable] = []
	var b := {"nodes": [], "decals": [], "glows": []}
	built[s] = b
	var m: int = past["m"]
	var r := Rect2i(s * CHUNK, Vector2i.ONE * CHUNK).intersection(Rect2i(0, 0, game.map_w, game.map_h))
	if s.x < 0 or s.x * CHUNK >= game.map_w:
		r.position.x = -m if s.x < 0 else game.map_w
		r.size.x = m
	else:
		r = Rect2i(s.x * CHUNK, 0, mini(CHUNK, game.map_w - s.x * CHUNK), 0)
	r.position.y = -m if s.y < 0 else s.y * CHUNK
	r.size.y = m if s.y < 0 else mini(CHUNK, game.map_h - r.position.y)
	steps.append(past_things.bind(s, r))
	for y in range(r.position.y, r.end.y):
		steps.append(past_decor.bind(Rect2i(r.position.x, y, r.size.x, 1), b))
	chunk_steps(r, b, steps)
	return steps


func past_things(s: Vector2i, r: Rect2i) -> void:
	var d: Dictionary = past_at.get(s, {"rocks": [], "things": []})
	var node := PastThings.new()
	for one: Array in d["rocks"]:
		past_rock(one, node.items)
	for one: Array in d["things"]:
		past_thing(one, node.items)
	if not node.items.is_empty():
		var front := s.x * CHUNK >= game.map_w
		(past_front if front else past_back).add_child(node)
		node.position.y = (r.position.x + r.position.y) * TILE_H * 0.5
		node.arrange()
		keep(node)


func past_decor(r: Rect2i, b: Dictionary) -> void:
	var m: int = past["m"]
	var rng := RandomNumberGenerator.new()
	var decal_defs: Dictionary = game.map_def.get("decals", {})
	for y in range(r.position.y, r.end.y):
		for x in range(r.position.x, r.end.x):
			var t := Vector2i(x, y)
			var g := land_at(t)
			if g >= 0 and decal_defs.has(game.ground_names[g]) and maxi(maxi(-x, x - game.map_w + 1), -y) < m * 3 / 4:
				rng.seed = hash(Vector3i(x, y, hash(game.map_id)))
				lay_decals(t, decal_defs[game.ground_names[g]], rng, b)


# A face's piece past the edge: [id:variant, its footprint's top-left tile x, y, its foot in cm]. Drawn whole but for the
# fade, half a tile's column at a time.
func past_rock(one: Array, items: Array) -> void:
	var id: String = (one[0] as String).get_slice(":", 0)
	var key := "%s/rock_%s" % [game.theme["id"], id]
	var nv := 0
	while Props.ANCHORS.has("%s_%d" % [key, nv]):
		nv += 1
	var stem := "rock_" + id
	if nv > 0:
		stem += "_%d" % (int((one[0] as String).get_slice(":", 1)) % nv if ":" in one[0] else 0)
	var a = Props.ANCHORS.get("%s/%s" % [game.theme["id"], stem])
	var foot = Props.ANCHORS.get("%s/rockfoot_%s" % [game.theme["id"], id])
	var tex := game.ttex(stem)
	if a == null or foot == null or tex == null:
		return
	var mid := Vector2(one[1], one[2]) + Vector2(foot[0] - 1, foot[1] - 1) * 0.5
	var at := Vector2((mid.x - mid.y) * TILE_W * 0.5, (mid.x + mid.y) * TILE_H * 0.5 - one[3] * 0.01 * Elevation.PX_PER_M)
	var inv := 1.0 / float(a[2])
	var tl := at - Vector2(a[0], a[1]) * inv
	var along := 0.5 if foot[0] >= foot[1] else -0.5        # (a face along x goes right with x; one along y, as y falls)
	var x := 0
	var col := TILE_W / 4
	while x < tex.get_width():
		var w := mini(int(col * float(a[2])), tex.get_width() - x)
		var u := (tl.x + (x + w * 0.5) * inv - at.x) / (TILE_W * 0.5)
		var k := past_fade(mid + (Vector2(u, 0) if along > 0.0 else Vector2(0, -u)))
		items.append({"tex": tex, "src": Rect2(x, 0, w, tex.get_height()), "dest": Rect2(tl.x + x * inv, tl.y, w * inv, tex.get_height() * inv),
			"col": Color(k, k, k), "y": at.y + one[3] * 0.01 * Elevation.PX_PER_M, "of": one})
		x += w
	past_shadow("rockshadow_" + stem.substr(5), at, 1.0, mid)


# What grows or lies past the edge: [sprite, x, y, scale], rendered with its anchor as a prop's or a rock's.
func past_thing(one: Array, items: Array) -> void:
	var a = Props.ANCHORS.get("%s/%s" % [game.theme["id"], one[0]])
	var pic := past_pic(one[0])
	if a == null or pic.is_empty():
		return
	var src: Rect2 = pic[1]
	var g := Vector2(one[1], one[2])
	var at := game.grid_to_screen(g)
	var size := float(one[3])
	if (one[0] as String).get_slice("_", 1) in ["tree", "pine", "bush"]:      # T176: as build_prop's on the tops
		var t := Vector2i(g.round())
		if high(t) > 0.0:
			if not "bush" in one[0] and blown_down(t):
				return
			size *= lerpf(1.0, float(game.map_def["high"]["lower"]), high(t))
	var k := size / (float(a[2]) if a.size() > 2 else 1.0)
	var f := past_fade(g)
	items.append({"tex": pic[0], "src": src, "dest": Rect2(at - Vector2(a[0], a[1]) * k, src.size * k),
		"col": Color(f, f, f), "y": (g.x + g.y) * TILE_H * 0.5, "of": one})
	past_shadow(past_shadow_stem(one[0]), at, size, g)


func past_shadow_stem(stem: String) -> String:
	return ("rockshadow_" if stem.begins_with("rock_") else "shadow_") + stem.substr(5)


# A picture of the "past" and its place: in the sheet tools/gen_baked.gd made of them all (one texture, so they batch), else
# its own; [] if there is none.
func past_pic(stem: String) -> Array:
	var bk: Dictionary = Baked.PAST.get(game.map_id, {})
	if not baking and bk.get("cells", {}).has(stem):
		if past_sheet == null and ResourceLoader.exists(bk["path"]):
			past_sheet = load(bk["path"])
		if past_sheet != null:
			var c: Array = bk["cells"][stem]
			return [past_sheet, Rect2(c[0], c[1], c[2], c[3])]
	var tex := game.ttex(stem)
	return [] if tex == null else [tex, Rect2(Vector2.ZERO, tex.get_size())]


func past_shadow(stem: String, at: Vector2, k: float, g: Vector2) -> void:
	var sa = Props.ANCHORS.get("%s/%s" % [game.theme["id"], stem])
	if sa != null and past_fade(g) > 0.5:
		var pic := past_pic(stem)
		if not pic.is_empty():
			add_ground_shadow(pic[0], at, Vector2(sa[0], sa[1]), k / float(sa[2]), pic[1], g)


# One node draws a strip's things: back to front, but whatever overlaps nothing between is drawn with the last of its own
# picture, so a strip is a draw call or so for each picture in it, not one a thing.
class PastThings extends Node2D:
	var items: Array = []

	func arrange() -> void:
		items.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return a["y"] < b["y"])
		var groups: Array = []      # a rock's columns stay together: [texture, rect, items]
		for it: Dictionary in items:
			if not groups.is_empty() and is_same(groups[-1][3], it["of"]):
				groups[-1][1] = (groups[-1][1] as Rect2).merge(it["dest"])
				groups[-1][2].append(it)
			else:
				groups.append([it["tex"], it["dest"], [it], it["of"]])
		items = []
		while not groups.is_empty():
			var tex: Texture2D = groups[0][0]
			var left: Array = []
			for g: Array in groups:
				var free: bool = g[0] == tex
				if free:
					for o: Array in left:
						if (o[1] as Rect2).grow(-6.0).intersects(g[1]):
							free = false
							break
				if free:
					items.append_array(g[2])
				else:
					left.append(g)
			groups = left

	func _draw() -> void:
		for it: Dictionary in items:
			var r: Rect2 = it["dest"]
			r.position.y -= position.y
			draw_texture_rect_region(it["tex"], r, it["src"], it["col"])


# ---------------------------------------------------------------- sectors (T60)

func sector_of(t: Vector2i) -> Vector2i:
	return Vector2i(floori(t.x / float(CHUNK)), floori(t.y / float(CHUNK)))


# The map's data in t's sector (made on first use).
func sector_data(t: Vector2i) -> Dictionary:
	var s := sector_of(t)
	if not sectors.has(s):
		sectors[s] = {"blocks": [], "props": [], "doors": [], "lamps": [], "fixed": [], "blds": [], "structs": [], "rocks": [], "spawns": []}
	return sectors[s]


# Keeps a node built for the current sector: freed with it (and with the map).
func keep(n: Node) -> void:
	game.wall_nodes.append(n)
	cur.append(n)


# Builds the sectors within SECTOR_BUILD of the hero's, nearest first, and frees those beyond SECTOR_FREE. Called from main's
# _process. A frame frees one sector or builds for WORK_US, never both (2026-12-26: a border crossed froze the phone for as
# long as nine whole sectors took). What is built is two sectors off, 16 tiles and more out of sight, so it has the time; a
# sector the hero is in or beside is finished at once, and so is everything when now.
# A sector with an engaged monster isn't freed: it is held and tried again every frame.
func update_sectors(now := false) -> void:
	if all_built or game.map_w == 0:
		if release_due:
			release_unused()
		return
	var hs := sector_of(game.player)
	if hs != hero_sector:
		hero_sector = hs
		held.clear()
		for s: Vector2i in built.keys():
			if game.cheb(s - hs) > SECTOR_FREE:
				held.append(s)
		build_queue.clear()
		var last := Vector2i(ceili(game.map_w / float(CHUNK)) - 1, ceili(game.map_h / float(CHUNK)) - 1)
		var on := 0 if past.is_empty() else 1      # T175: a strip of what lies past the edge is a sector -1, or one past the last
		for sy in range(maxi(-on, hs.y - SECTOR_BUILD), mini(last.y, hs.y + SECTOR_BUILD) + 1):
			for sx in range(maxi(-on, hs.x - SECTOR_BUILD), mini(last.x + on, hs.x + SECTOR_BUILD) + 1):
				if not built.has(Vector2i(sx, sy)):
					build_queue.append(Vector2i(sx, sy))
		build_queue.sort_custom(func(a: Vector2i, b: Vector2i) -> bool: return (a - hs).length_squared() < (b - hs).length_squared())
	var freed := false
	for i in range(held.size() - 1, -1, -1):
		if not sector_engaged(held[i]):
			free_sector(held[i])
			held.remove_at(i)
			freed = true
			if not now:
				break
	if release_due and not freed:
		release_unused()
	if freed and not now and not beside(hs):
		return
	var t0 := Time.get_ticks_usec()
	while not (jobs.is_empty() and build_queue.is_empty()):
		if not now and Time.get_ticks_usec() - t0 > WORK_US and not beside(hs):
			break
		if jobs.is_empty():
			var s: Vector2i = build_queue.pop_front()
			if not built.has(s):
				var past_edge: bool = s.x < 0 or s.y < 0 or s.x * CHUNK >= game.map_w
				for step in (build_strip(s) if past_edge else build_sector(s)):
					jobs.append([s, step])
				jobs.reverse()      # (taken from the end)
			continue
		var job: Array = jobs.pop_back()
		run_step(job[0], job[1])


func run_step(s: Vector2i, step: Callable) -> void:
	cur = built[s]["nodes"]
	step.call()
	cur = []


# Is what is to be built next the hero's own sector or one beside it?
func beside(hs: Vector2i) -> bool:
	if not jobs.is_empty():
		return game.cheb(jobs[-1][0] - hs) <= 1
	return not build_queue.is_empty() and game.cheb(build_queue[0] - hs) <= 1


# Everything standing on the sector's tiles, in the order load_map used to build it map-wide: the steps, each a small part of it.
func build_sector(s: Vector2i) -> Array[Callable]:
	var steps: Array[Callable] = []
	var d: Dictionary = sectors.get(s, {})
	var b := {"nodes": [], "decals": [], "glows": []}
	built[s] = b
	var bdefs: Dictionary = game.map_def.get("blocks", {})
	var propdefs: Dictionary = game.map_def.get("props", {})
	for t: Vector2i in d.get("lamps", []):
		steps.append(build_lamp.bind(t))
	for g: Dictionary in d.get("blds", []):
		steps.append(build_building.bind(g))
	for g: Dictionary in d.get("structs", []):
		steps.append(build_structure.bind(g))
	for g: Dictionary in d.get("rocks", []):
		steps.append(build_rock.bind(g))
	var blocks: Array = []
	for t: Vector2i in d.get("blocks", []):
		steps.append(build_block_at.bind(t, bdefs[map_chars[t.y * game.map_w + t.x]], blocks))
	for t: Vector2i in d.get("props", []):
		steps.append(build_prop.bind(t, propdefs[map_chars[t.y * game.map_w + t.x]]))
	for t: Vector2i in d.get("doors", []):
		steps.append(build_door.bind(t, door_tiles))
	steps.append(build_block_shadows.bind(blocks))
	var r := Rect2i(s * CHUNK, Vector2i.ONE * CHUNK).intersection(Rect2i(0, 0, game.map_w, game.map_h))
	for y in range(r.position.y, r.end.y):
		steps.append(decor_row.bind(Rect2i(r.position.x, y, r.size.x, 1), b))
	steps.append(func() -> void:
		b["decals"].append_array(d.get("fixed", []))
		game.decals.append_array(b["decals"])
		game.glows.append_array(b["glows"]))
	steps.append(game.crystals.build.bind(s))
	chunk_steps(r, b, steps)
	steps.append(build_monsters.bind(s, d))
	return steps


func build_lamp(t: Vector2i) -> void:
	var glow := DayNight.build_glow(game.grid_to_screen(Vector2(t)))
	game.actors.add_child(glow)
	keep(glow)
	game.lamp_glows.append(glow)


func build_block_at(t: Vector2i, bdef: Dictionary, blocks: Array) -> void:
	if bdef.get("void", false):     # T135: rock drawn by the wall pieces, the void black; its torches stay
		place_torch(t, VOID_TORCH_LIFT)
		return
	blocks.append(build_block(t, bdef))


# decals and glows on its floor tiles (as load_map's floor_tiles: not solid, not a portal)
func decor_row(r: Rect2i, b: Dictionary) -> void:
	var gdefs: Dictionary = game.map_def.get("ground", {})
	var bdefs: Dictionary = game.map_def.get("blocks", {})
	var propdefs: Dictionary = game.map_def.get("props", {})
	var impassable: Array = game.map_def.get("impassable_ground", [])
	var structdefs: Dictionary = game.map_def.get("structures", {})
	var pdefs: Dictionary = game.map_def.get("portals", {})
	var rng := RandomNumberGenerator.new()
	for y in range(r.position.y, r.end.y):
		for x in range(r.position.x, r.end.x):
			var ch: String = map_chars[y * game.map_w + x]
			if ch == " " or bdefs.has(ch) or structdefs.has(ch) or propdefs.has(ch) or pdefs.has(ch) or (gdefs.has(ch) and ch in impassable):
				if pdefs.has(ch) or propdefs.has(ch):
					game.crystals.bare(Vector2i(x, y))
				continue
			build_decor(Vector2i(x, y), rng, b)


# The sector's ground and its decals, two nodes drawn once: their numbers a row of tiles at a time first, then the nodes.
func chunk_steps(r: Rect2i, b: Dictionary, steps: Array[Callable]) -> void:
	var made := {"verts": PackedVector2Array(), "uvs": PackedVector2Array(), "shades": PackedColorArray(), "skirts": [], "corners": {}}
	if not game.ground.is_empty() and game.splat_mat != null:
		for y in range(r.position.y, r.end.y):
			steps.append(ground_row.bind(Rect2i(r.position.x, y, r.size.x, 1), made))
	if game.elev != null or not past.is_empty():
		for part in 8:
			steps.append(light_decals.bind(b["decals"], part, 8))
	for ground: bool in [true, false]:
		steps.append(func() -> void:
			var ch := Chunk.new()
			ch.rect = r
			if ground:
				ch.fn = draw_ground
				ch.material = game.splat_mat
				var m := ground_mesh(made)
				if m != null:
					ch.meshes = [m]
			else:
				ch.fn = draw_decals.bind(b["decals"])
			(game.ground_root if ground else game.decal_root).add_child(ch)
			game.chunk_nodes.append(ch)
			cur.append(ch))


# T60b: the sector's spawns become monsters. One its last freeing kept comes back at home with its
# state (alive or dead, elite, the respawn time left, less the time it was away); the rest are new.
func build_monsters(s: Vector2i, d: Dictionary) -> void:
	var list: Array = d.get("spawns", [])
	for i in list.size():
		var sp: Dictionary = list[i]
		var m = sp.get("m")
		if m == null:
			m = game.spawn_monster(sp["type"], sp["tile"], false, false, sp.get("guard", false), float(sp["list"]["elite"]) if sp.has("list") else -1.0)
			if sp.has("list"):
				m["area"] = sp["list"]
			m["spawn_tile"] = sp["tile"]
			game.recall_monster(m, sp["tile"])
		else:
			sp["m"] = null
			var gone := clock - float(sp["at"])
			m["respawn_t"] = float(m["respawn_t"]) - gone
			m["corpse_t"] = float(m["corpse_t"]) - gone
			if m["alive"]:
				m["hp"] = m["maxhp"]
			m["pos"] = m["home"]
			m["draw"] = Vector2(m["home"])
			m["engaged"] = false
			m["biting"] = false
			m["tell_t"] = 0.0
			m["stun_t"] = 0.0
			m["dots"] = []
			m["cast"] = null
			var spr := Sprite2D.new()
			spr.visible = false
			spr.scale = Vector2.ONE * float(m["scale"])
			spr.modulate = m["tint"]
			game.actors.add_child(spr)
			game.add_actor_shadow(spr)
			m["spr"] = spr
			game.monsters.append(m)
		m["sector"] = s
		m["spawn_i"] = i


# T70: the rules of a dungeon floor, applied to the spawns filed at load: nothing within 6 tiles of a `<` (you never
# arrive into a crowd); the map's "gauntlet" {"kinds", "count"} puts that many more monsters within 10 tiles of `>` and
# a guardian (the toughest kind, always an elite) on the free tile in front of it; a boss chamber ("boss_respawn")
# keeps its boss away, and its exit open, until the saved kill is that old.
func floor_rules() -> void:
	var ups: Array[Vector2i] = []
	var downs: Array[Vector2i] = []
	for p: Dictionary in game.portals:
		if p.get("stair", false):
			(downs if p.get("down", true) else ups).append(p["tile"])
	if ups.is_empty() and downs.is_empty() and not game.map_def.has("boss_respawn"):
		return
	var boss_gone := false
	if game.map_def.has("boss_respawn"):
		var at: float = float(game.inv.boss_kills.get(game.map_id, -1e12))
		boss_gone = game.floor_clock() - at < float(game.map_def["boss_respawn"])
		game.cleared = boss_gone
	for s: Vector2i in sectors.keys():
		var kept: Array = []
		for sp: Dictionary in sectors[s]["spawns"]:
			var near := false
			for u in ups:
				near = near or game.cheb(sp["tile"] - u) < 6
			var is_boss: bool = MonsterTypes.TYPES[sp["type"]].get("boss", false)
			if not near and not (boss_gone and is_boss):
				kept.append(sp)
		sectors[s]["spawns"] = kept
	var gaunt: Dictionary = game.map_def.get("gauntlet", {})
	if gaunt.is_empty() or downs.is_empty():
		return
	var kinds: Array = gaunt["kinds"]
	var gt: Vector2i = downs[0]
	var grng := RandomNumberGenerator.new()
	grng.seed = hash(game.map_id)
	var taken := {}
	for p: Dictionary in game.portals:
		taken[p["tile"]] = true
	for s: Vector2i in sectors.keys():
		for sp: Dictionary in sectors[s]["spawns"]:
			taken[sp["tile"]] = true
	var placed := 0
	for _try in int(gaunt["count"]) * 40:
		if placed >= int(gaunt["count"]):
			break
		var t := gt + Vector2i(grng.randi_range(-10, 10), grng.randi_range(-10, 10))
		var near_up := false
		for u in ups:
			near_up = near_up or game.cheb(t - u) < 6
		if game.cheb(t - gt) < 3 or near_up or taken.has(t) or door_tiles.has(t) or game.is_solid(t):
			continue
		taken[t] = true
		sector_data(t)["spawns"].append({"type": kinds[placed % kinds.size()], "tile": t})
		placed += 1
	var toughest: String = kinds[0]
	for k: String in kinds:
		if int(MonsterTypes.TYPES[k]["hp"]) > int(MonsterTypes.TYPES[toughest]["hp"]):
			toughest = k
	var front := Vector2i(-1, -1)
	var best := 1 << 30
	for dy in range(-1, 2):
		for dx in range(-1, 2):
			var t := gt + Vector2i(dx, dy)
			if t == gt or taken.has(t) or game.is_solid(t):
				continue
			var far := 0 if ups.is_empty() else game.cheb(t - ups[0])
			if front.x < 0 or far < best:     # the side you come from
				front = t
				best = far
	if front.x >= 0:
		sector_data(front)["spawns"].append({"type": toughest, "tile": front, "guard": true})


# T66: a free tile in a listed monster's area for its return, 12 or more tiles from the hero; NO_SECTOR if none.
func pick_area_tile(m: Dictionary) -> Vector2i:
	var L: Dictionary = m["area"]
	var r: int = L["r"]
	for _try in 16:
		var t: Vector2i = L["at"] + Vector2i(randi_range(-r, r), randi_range(-r, r))
		if (t - L["at"]).length() <= r and game.tile_free(t) and game.cheb(t - game.player) >= 12 and not door_tiles.has(t):
			return t
	return NO_SECTOR


func sector_engaged(s: Vector2i) -> bool:
	for m: Dictionary in game.monsters:
		if m["engaged"] and m.get("sector", NO_SECTOR) == s:
			return true
	return false


# T132: textures nothing draws any more, a frame after they were left (queue_free has run): the shadow
# bins a freed sector emptied, then ttex's entries nothing else holds (a freed sector's buildings, rocks
# and shadows; the ground photos and wall faces once copied into the ground array and the wall atlas).
# ttex loads one again if a sector needs it; anything kept elsewhere (a dictionary key) is never dropped.
func release_unused() -> void:
	release_due = false
	game.wall_nodes = game.wall_nodes.filter(func(n) -> bool: return is_instance_valid(n))
	for bins: Dictionary in [shadow_bins, laid_bins]:
		for tex in bins.keys():
			var bin: Node2D = bins[tex]
			if bin.get_child_count() == 0:
				bin.queue_free()
				bins.erase(tex)
	release_cache.call_deferred()


func release_cache() -> void:
	var cache: Dictionary = game.theme["tex"]
	for k: String in cache.keys():
		var t = cache[k]
		if t != null and t.get_reference_count() <= 2:    # the cache's and t's (T151: a cast `as` holds a third: nothing was released)
			cache.erase(k)


func free_sector(s: Vector2i) -> void:
	release_due = true
	var b: Dictionary = built[s]
	built.erase(s)
	jobs = jobs.filter(func(j: Array) -> bool: return j[0] != s)      # (left before it was all built)
	for n: Node in b["nodes"]:
		if is_instance_valid(n):
			n.queue_free()
	var stays := func(n) -> bool: return is_instance_valid(n) and not (n as Node).is_queued_for_deletion()
	game.chunk_nodes = game.chunk_nodes.filter(stays)
	game.lamp_glows = game.lamp_glows.filter(stays)
	game.tall_props = game.tall_props.filter(func(tp: Array) -> bool: return stays.call(tp[0]))
	game.buildings = game.buildings.filter(func(bd: Dictionary) -> bool: return stays.call(bd["slices"][0]))
	game.torches = game.torches.filter(func(tc: Dictionary) -> bool: return sector_of(tc["tile"]) != s)
	game.glows = game.glows.filter(func(g: Dictionary) -> bool: return sector_of(g["tile"]) != s)
	game.decals = game.decals.filter(func(dc: Dictionary) -> bool: return sector_of(dc["tile"]) != s)
	for t: Vector2i in sectors.get(s, {}).get("props", []):
		game.props_by_tile.erase(t)
	# its monsters go, each kept on its spawn as it was (build_monsters brings it back)
	var list: Array = sectors.get(s, {}).get("spawns", [])
	for i in range(game.monsters.size() - 1, -1, -1):
		var m: Dictionary = game.monsters[i]
		if m.get("sector", NO_SECTOR) != s:
			continue
		var sp: Dictionary = list[m["spawn_i"]]
		sp["m"] = m
		sp["at"] = clock
		(m["spr"] as Node).queue_free()
		m["spr"] = null
		if is_same(game.attack_target, m):
			game.attack_target = null
		game.monsters.remove_at(i)


# A floor tile's glow or decals, seeded by the tile so they come out the same every time it is built.
func build_decor(t: Vector2i, rng: RandomNumberGenerator, b: Dictionary) -> void:
	rng.seed = hash(Vector3i(t.x, t.y, hash(game.map_id)))
	var ch: String = map_chars[t.y * game.map_w + t.x]
	var gname := ground_name(t)
	var roll := rng.randf()
	if game.map_def.get("lips", false) and ground_at(t) >= 0:    # T143: a floor's near edges broken into the black, a
		for side: Array in [[Vector2i(0, 1), "x"], [Vector2i(1, 0), "y"]]:    # chasm's (" ") falling away in a face
			var nt: Vector2i = t + side[0]
			if nt.x >= game.map_w or nt.y >= game.map_h or ground_at(nt) >= 0:
				continue
			var lkind: String = ("drop_" if map_chars[nt.y * game.map_w + nt.x] == " " else "lip_") + side[1]
			if game.theme["decals"].has(lkind):
				var ltex: Texture2D = game.pick(game.theme["decals"][lkind], rng)
				var ld := {"tile": t, "tex": ltex, "off": Vector2.ZERO, "flip": false}
				var la = game.sprite_anchor(ltex)
				if la != null:
					ld["anchor"] = la
				b["decals"].append(ld)
				game.crystals.under(t, side[1], (game.theme["stem"][ltex] as String).trim_prefix("decal_"))
	var clutter: Dictionary = game.map_def.get("clutter", {})    # T136: ground clutter by char (gen_dungeon.py CLUTTER_DECALS)
	if clutter.has(ch) and game.theme["decals"].has(clutter[ch]):
		var ctex: Texture2D = game.pick(game.theme["decals"][clutter[ch]], rng)
		var cd := {"tile": t, "tex": ctex, "off": Vector2.ZERO, "flip": false}
		var ca = game.sprite_anchor(ctex)
		if ca != null:
			cd["anchor"] = ca
		b["decals"].append(cd)
	if gname == "water" and game.map_def.has("air"):     # T146: the wet floors' water: its shimmer, drips and mist
		var wr: float = game.tile_rand(t + Vector2i(7, 3))
		var at: Vector2 = game.grid_to_screen(Vector2(t))
		if wr < 0.035:
			b["glows"].append({"tile": t, "phase": wr * 180.0, "vent": false, "shim": true})
		elif wr < 0.055:
			keep(Air.drip(game.actors, at, game, fmod(wr * 50.0, 1.0)))
		elif wr < 0.072:
			keep(Air.mist(game.actors, at, game.map_def["air"]))
	var decal_defs: Dictionary = game.map_def.get("decals", {})
	var glow_chance: float = game.map_def.get("glow_chance", 0.0)
	if (ch == "*" or roll < glow_chance) and not game.theme["glows"].is_empty():
		b["glows"].append({"tile": t, "tex": game.pick(game.theme["glows"], rng), "phase": rng.randf() * TAU, "vent": ch == "*"})
	elif decal_defs.has(gname) and roll >= glow_chance and not (game.elev != null and game.elev.on_deck(t)):
		lay_decals(t, decal_defs[gname], rng, b)
	tide_line(t, gname, rng, b)
	beach_edge(t, gname, rng, b)
	bank_edge(t, gname, rng, b)
	road_edge(t, gname, rng, b)


# T176: how high tile t lies on a map with "high" (0 low down, 1 on the tops), as ground.gdshader's "up".
func high(t: Vector2i) -> float:
	var hi: Dictionary = game.map_def.get("high", {})
	if hi.is_empty() or game.elev == null:
		return 0.0
	return pow(clampf((game.elev.at(t.x, t.y) - float(hi["from"])) / (float(hi["full"]) - float(hi["from"])), 0.0, 1.0), 0.6)


# T176: a wood thins out as it climbs: is the tree at t one the wind took?
func blown_down(t: Vector2i) -> bool:
	return game.tile_rand(t + Vector2i(11, 4)) < high(t) * float(game.map_def.get("high", {}).get("fewer", 0.0))


# T187: how near a tree tile t is, 1 at its foot to 0 past the "reach" of the map's "litter": sticks lie only there.
func near_tree(t: Vector2i) -> float:
	var litter: Dictionary = game.map_def["litter"]
	var reach: int = litter["reach"]
	var best := float(reach) + 1.0
	for y in range(maxi(t.y - reach, 0), mini(t.y + reach + 1, game.map_h)):
		for x in range(maxi(t.x - reach, 0), mini(t.x + reach + 1, game.map_w)):
			if map_chars[y * int(game.map_w) + x] in litter["trees"]:
				best = minf(best, Vector2(t).distance_to(Vector2(x, y)))
	return clampf((float(reach) + 1.0 - best) / (float(reach) - 1.0), 0.0, 1.0)


# A tile's decals by its ground: dd is the map's "decals" entry for it.
func lay_decals(t: Vector2i, dd: Array, rng: RandomNumberGenerator, b: Dictionary) -> void:
	# share = decals per tile on average: 1.4 -> one, plus a second 40% of the time.
	# An optional third value clumps them: thick patches with bare ground between.
	var share := float(dd[1])
	var litter: Dictionary = game.map_def.get("litter", {})
	var drift: Dictionary = litter.get("drift", {}) if dd.size() > 3 else {}
	if dd.size() > 2:
		var thick := 2.4 * smoothstep(0.38, 0.72, game.patch_noise(t, 5.0))
		if dd.size() > 3:      # T187: drifts dd[3] tiles across, wide bare ground between
			thick = 3.6 * smoothstep(0.52, 0.74, game.patch_noise(t, float(dd[3])))
			thick *= 0.2 + 2.0 * smoothstep(0.4, 0.68, game.patch_noise(t + Vector2i(19, 83), float(drift["knot"])))
		share *= lerpf(1.0, thick, lerpf(float(dd[2]), 1.0, high(t)))
	var up := high(t)      # T176: thinner the higher it lies, and what is lush only low down
	if up > 0.0:
		share *= lerpf(1.0, float(game.map_def["high"]["thin"]), up)
	var n := int(share) + (1 if rng.randf() < share - int(share) else 0)
	var spread: float = drift.get("spread", 1.0 if n <= 1 else 2.2)
	var sown: Dictionary = game.map_def.get("sown", {}).get(ground_name(t), {})      # T189: a crop: its clumps cross the tiles' joins
	if not sown.is_empty():
		spread = sown["spread"]
	for i in n:
		var kind: String = game.pick(dd[0], rng)
		if dd.size() > 3 and rng.randf() < 0.7:      # (a drift is mostly one thing: its place in the list)
			var lead: String = dd[0][int(clampf((game.patch_noise(t + Vector2i(131, 7), 6.0) - 0.25) * 2.0, 0.0, 0.999) * dd[0].size())]
			if not lead in litter.get("kinds", []):       # (never a drift of fallen branches: they lay round a tree like bones)
				kind = lead
		if up > 0.0 and kind in game.map_def["high"]["low"] and rng.randf() < up * 1.6:
			kind = game.pick(game.map_def["high"]["instead"], rng)
		if kind in litter.get("kinds", []) and rng.randf() > near_tree(t):      # T187
			continue
		if game.theme["decals"].has(kind):
			var dtex: Texture2D = game.pick(game.theme["decals"][kind], rng)
			var dc := {"tile": t, "tex": dtex,
				"off": Vector2(rng.randf_range(-12, 12), rng.randf_range(-6, 6)) * spread,
				"flip": rng.randf() < 0.5}
			var da = game.sprite_anchor(dtex)
			if up > 0.0 or litter.has("sizes"):
				var sizes: Array = drift.get("sizes", litter.get("sizes", [1.0, 1.0]))
				dc["size"] = lerpf(rng.randf_range(sizes[0], sizes[1]), rng.randf_range(0.55, 1.1), up)
			if not sown.is_empty():
				dc["size"] = rng.randf_range(sown["sizes"][0], sown["sizes"][1])
			if drift.has("stain") and drift["stain"].has(kind):
				dc["stain"] = drift["stain"][kind]
			if up > 0.0 and game.map_def["high"]["stain"].has(kind):
				dc["stain"] = Color.WHITE.lerp(game.map_def["high"]["stain"][kind], up)
			if da != null:       # a 3D render with its shadow baked in: exact spot, never mirrored
				dc["anchor"] = da
				dc["flip"] = false
			b["decals"].append(dc)


# T104b (owner, draft 2: "Transitional texture needed for the grass. Some kind of bracish flora."): a map's "beach_edge"
# lays salt-tolerant tufts and rushes on its sand where it meets the grass, thick at the grass and thinning seaward.
func beach_edge(t: Vector2i, gname: String, rng: RandomNumberGenerator, b: Dictionary) -> void:
	var be: Dictionary = game.map_def.get("beach_edge", {})
	if be.is_empty() or not gname in be["ground"]:
		return
	for r: Rect2i in be.get("not_in", []):
		if r.has_point(t):
			return
	var reach: int = be["reach"]
	var d := reach + 1
	for dy in range(-reach, reach + 1):
		for dx in range(-reach, reach + 1):
			if maxi(absi(dx), absi(dy)) < d and ground_name(t + Vector2i(dx, dy)) in be["next_to"]:
				d = maxi(absi(dx), absi(dy))
	if d > reach:
		return
	var share := float(be["share"]) * pow(1.0 - float(d - 1) / reach, 1.5) * lerpf(0.5, 1.6, game.patch_noise(t, 3.0))
	var n := int(share) + (1 if rng.randf() < share - int(share) else 0)
	for i in n:
		var kind: String = game.pick(be["kinds"], rng)
		if not game.theme["decals"].has(kind):
			continue
		var dtex: Texture2D = game.pick(game.theme["decals"][kind], rng)
		var dc := {"tile": t, "tex": dtex, "off": Vector2(rng.randf_range(-26, 26), rng.randf_range(-13, 13)), "flip": rng.randf() < 0.5}
		var da = game.sprite_anchor(dtex)
		if da != null:
			dc["anchor"] = da
			dc["flip"] = false
		b["decals"].append(dc)


# T96: the tide line: wrack and shingle on a map's "tide_line" grounds, laid along the top of the wet band (its
# "at": tiles inland of the water line) on the tiles that can reach it, each nudged across the shore to it.
func tide_line(t: Vector2i, gname: String, rng: RandomNumberGenerator, b: Dictionary) -> void:
	var tide: Dictionary = game.map_def.get("tide_line", {})
	if tide.is_empty() or shore_dist.is_empty() or not gname in tide["ground"]:
		return
	var i := t.y * int(game.map_w) + t.x
	if shore_wet[i] == 1 or shore_dist[i] > 5 or (not shore_fresh.is_empty() and shore_fresh[i] > 127):      # (no tide in fresh water)
		return
	var s_t := shore_at(t.x, t.y)
	var v := to_water(t)
	if v == Vector2.ZERO:
		return
	var share := float(tide["share"])
	var count := int(share) + (1 if rng.randf() < share - int(share) else 0)
	for k in count:
		var s_goal := -float(tide["at"]) + rng.randf_range(-0.25, 0.25)
		if absf(s_goal - s_t) > 0.8:
			continue
		var kind: String = game.pick(tide["kinds"], rng)
		if not game.theme["decals"].has(kind):
			continue
		var off := v * (s_goal - s_t) + Vector2(-v.y, v.x) * rng.randf_range(-0.45, 0.45)
		b["decals"].append({"tile": t, "tex": game.pick(game.theme["decals"][kind], rng),
			"off": game.grid_to_screen(Vector2(t) + off) - game.grid_to_screen(Vector2(t)), "flip": rng.randf() < 0.5})      # (T177: from its own tile's height, not the corner's)


# Tiles from the water line at a tile: + out on the water, - inland (build_shore's distances).
func shore_at(x: int, y: int) -> float:
	var j := clampi(y, 0, game.map_h - 1) * int(game.map_w) + clampi(x, 0, game.map_w - 1)
	return float(mini(shore_dist[j], 12)) * 0.5 * (1.0 if shore_wet[j] == 1 else -1.0)


# The way to the water from a tile near the line (grid, one long); ZERO where there is none.
func to_water(t: Vector2i) -> Vector2:
	var v := Vector2(shore_at(t.x + 1, t.y) - shore_at(t.x - 1, t.y), shore_at(t.x, t.y + 1) - shore_at(t.x, t.y - 1))
	return Vector2.ZERO if v.length() < 0.01 else v.normalized()


# T177: a map's "bank_edge": what lies along its fresh water. Rushes stand in clumps on the slow side (the inside of a bend, still
# water, a spring's pool), some in the water's edge; pebbles and stones on the outside of a bend and by white water. Bare
# ground between the clumps, and where a path or a bridge comes down to it.
func bank_edge(t: Vector2i, gname: String, rng: RandomNumberGenerator, b: Dictionary) -> void:
	var be: Dictionary = game.map_def.get("bank_edge", {})
	if be.is_empty() or shore_fresh.is_empty() or not gname in be["ground"]:
		return
	var w: int = game.map_w
	var i := t.y * w + t.x
	if shore_fresh[i] < 128 or shore_dist[i] > 3:
		return
	for y in range(maxi(t.y - 2, 0), mini(t.y + 3, game.map_h)):
		for x in range(maxi(t.x - 2, 0), mini(t.x + 3, w)):
			var n := ground_name(Vector2i(x, y))
			if n == "planks" or (game.elev != null and game.elev.deck_at.has(Vector2i(x, y))) or (n == "dirt" and shore_wet[y * w + x] == 0 and shore_dist[y * w + x] > 4):
				return
	var v := to_water(t)
	if v == Vector2.ZERO:
		return
	var spring := false
	for s: Vector3 in be.get("springs", []):
		spring = spring or Vector2(t).distance_to(Vector2(s.x, s.y)) < s.z
	var white := flow_img.get_pixel(t.x, t.y).r if flow_img != null else 0.0
	var side := 1.0 if still_at(t) > 0.0 else bend(t, v)     # + the inside of a bend, - the outside
	var clump: float = game.patch_noise(t, 3.0) * 0.6 + game.patch_noise(t + Vector2i(57, 23), 7.0) * 0.4
	var beds := []      # [kinds, a tile's share, how far the line it is laid along is from the water's edge]
	if spring:
		beds = [[be["slow"], 1.8 * smoothstep(0.35, 0.65, clump), 0.05], [be["fast"], 1.5, -0.45]]
	elif white > 0.3:
		beds = [[be["fast"], 1.5, -0.4]]
	else:
		beds = [[be["slow"], 2.6 * smoothstep(0.46, 0.66, clump + 0.12 * side), 0.0],
			[be["fast"], 1.5 * smoothstep(0.42, 0.62, 1.0 - clump - 0.14 * side), -0.35]]
	beds[0][1] *= rng.randf_range(0.2, 1.5)      # (the Caulker: evenly, they stood in a row)
	var s_t := shore_at(t.x, t.y)
	for bed: Array in beds:
		var share: float = bed[1]
		for k in int(share) + (1 if rng.randf() < share - int(share) else 0):
			var s_goal: float = float(bed[2]) + rng.randf_range(-0.4, 0.25)
			if absf(s_goal - s_t) > 0.9:
				continue
			var kind: String = game.pick(bed[0], rng)
			if not game.theme["decals"].has(kind):
				continue
			var dtex: Texture2D = game.pick(game.theme["decals"][kind], rng)
			var at := Vector2(t) + v * (s_goal - s_t) + Vector2(-v.y, v.x) * rng.randf_range(-0.8, 0.8)
			at -= shore_wander(at)
			var dc := {"tile": t, "tex": dtex, "off": game.grid_to_screen(at) - game.grid_to_screen(Vector2(t)),
				"flip": rng.randf() < 0.5, "size": rng.randf_range(0.55, 1.2)}
			if be["stain"].has(kind):
				dc["stain"] = be["stain"][kind]
			var da = game.sprite_anchor(dtex)
			if da != null:
				dc["anchor"] = da
				dc["flip"] = false
			b["decals"].append(dc)


# T188: a map's "road_edge": tufts of what grows beside a road standing over its edge, in clumps with bare edge between, on the line
# as ground.gdshader draws it.
func road_edge(t: Vector2i, gname: String, rng: RandomNumberGenerator, b: Dictionary) -> void:
	var re: Dictionary = game.map_def.get("road_edge", {})
	if re.is_empty() or not gname in re["ground"] or (game.elev != null and game.elev.on_deck(t)):
		return
	for d: Vector2i in [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1)]:
		var beside := ground_name(t + d)
		if not re["kinds"].has(beside):
			continue
		var share := float(re["share"]) * smoothstep(0.42, 0.7, game.patch_noise(t * 2 + d, float(re["clump"]) * 2.0))
		for k in int(share) + (1 if rng.randf() < share - int(share) else 0):
			var kind: String = game.pick(re["kinds"][beside], rng)
			if not game.theme["decals"].has(kind):
				continue
			var dtex: Texture2D = game.pick(game.theme["decals"][kind], rng)
			var at := Vector2(t) + Vector2(d) * (0.5 + rng.randf_range(-0.22, 0.3)) + Vector2(d.y, d.x) * rng.randf_range(-0.5, 0.5)
			at -= land_wander(at - land_wander(at))
			var dc := {"tile": t, "tex": dtex, "off": game.grid_to_screen(at) - game.grid_to_screen(Vector2(t)),
				"flip": rng.randf() < 0.5, "size": rng.randf_range(0.5, 1.0)}
			var da = game.sprite_anchor(dtex)
			if da != null:
				dc["anchor"] = da
				dc["flip"] = false
			b["decals"].append(dc)


# T177: which side of its river a bank tile is on, v the way to the water: +1 the inside of a bend, -1 the outside, 0 a
# straight reach. The middle of the water six tiles round lies toward the inside from the middle of the water close by.
func bend(t: Vector2i, v: Vector2) -> float:
	var c := Vector2i((Vector2(t) + v * 1.5).round())
	var near := Vector3.ZERO
	var wide := Vector3.ZERO
	for y in range(maxi(c.y - 6, 0), mini(c.y + 7, game.map_h)):
		for x in range(maxi(c.x - 6, 0), mini(c.x + 7, game.map_w)):
			if shore_wet[y * int(game.map_w) + x] == 1:
				wide += Vector3(x, y, 1)
				if maxi(absi(x - c.x), absi(y - c.y)) <= 2:
					near += Vector3(x, y, 1)
	if near.z < 1.0:
		return 0.0
	return clampf(-(Vector2(wide.x, wide.y) / wide.z - Vector2(near.x, near.y) / near.z).dot(v) * 1.6, -1.0, 1.0)


# T177: how far the drawn water line has wandered off the tiles at g, as ground.gdshader and water.gdshader work it out.
func shore_wander(g: Vector2) -> Vector2:
	if noise_img == null:
		return Vector2.ZERO
	var off := (noise_at(g / 14.0) * 0.65 + noise_at(g / 3.5 + Vector2(0.5, 0.5)) * 0.35) * 2.0 * float(game.map_def["splat"].get("shore_warp", 0.2))
	if flow_img != null:
		var f := Vector2i(g.round()).clamp(Vector2i.ZERO, flow_img.get_size() - Vector2i.ONE)
		off += noise_at(g / 37.0 + Vector2(0.21, 0.67)) * 1.5 * flow_img.get_pixelv(f).g
	return off


# T188: the same for a border between two grounds, away from water.
func land_wander(g: Vector2) -> Vector2:
	if noise_img == null:
		return Vector2.ZERO
	var cfg: Dictionary = game.map_def["splat"]
	return (noise_at(g / 14.0) * 0.65 + noise_at(g / 3.5 + Vector2(0.5, 0.5)) * 0.35) * 2.0 * float(cfg.get("warp", 0.4)) \
		+ noise_at(g / 14.0, true) * 2.0 * float(cfg.get("warp_mid", 0.0)) \
		+ noise_at(g / float(cfg.get("large_span", 9.0)) + Vector2(0.13, 0.81)) * 2.0 * float(cfg.get("warp_large", 0.0))


# The shaders' noise at uv, its red and green (slow: blue and alpha) about zero.
func noise_at(uv: Vector2, slow := false) -> Vector2:
	var px := noise_img.get_size()
	var c := noise_img.get_pixel(posmod(floori(uv.x * px.x), px.x), posmod(floori(uv.y * px.y), px.y))
	return Vector2(c.b - 0.5, c.a - 0.5) if slow else Vector2(c.r - 0.5, c.g - 0.5)


# T177: how still the water at a tile is by the map's "still" ([Rect2i, how much]: 1 a peat pool, about half a marsh's
# creeks), coming up to it over four tiles from the rect's edge.
func still_at(t: Vector2i) -> float:
	var out := 0.0
	for s: Array in game.map_def.get("still", []):
		var r: Rect2i = s[0]
		var deep := mini(mini(t.x - r.position.x, r.end.x - 1 - t.x), mini(t.y - r.position.y, r.end.y - 1 - t.y)) + 1
		out = maxf(out, float(s[1]) * clampf(deep / 4.0, 0.0, 1.0))
	return out


# A static shadow sprite into its texture's bin, so same-texture shadows draw together and batch.
func bin_shadow(sh: Sprite2D) -> void:
	var bin: Node2D = shadow_bins.get(sh.texture)
	if bin == null:
		bin = Node2D.new()
		shadow_static.add_child(bin)
		shadow_bins[sh.texture] = bin
	if sh.get_parent() != null:
		sh.get_parent().remove_child(sh)
	bin.add_child(sh)


func ground_at(t: Vector2i) -> int:
	if t.x < 0 or t.y < 0 or t.x >= game.map_w or t.y >= game.map_h:
		return -1
	return game.ground[t.y * game.map_w + t.x]


# The ground of a tile of the map or (T175) of what lies past its edge; -1: none.
func land_at(t: Vector2i) -> int:
	if t.x >= 0 and t.y >= 0 and t.x < game.map_w and t.y < game.map_h:
		return game.ground[t.y * game.map_w + t.x]
	return past_ground.get(t, -1)


func ground_name(t: Vector2i) -> String:
	var g := ground_at(t)
	return game.ground_names[g] if g >= 0 else ""


func build_block(t: Vector2i, def: Dictionary) -> WallBlock:
	var wb := WallBlock.new()
	wb.tile = t
	wb.h = float(def.get("h", game.WALL_H))
	wb.top_cell = wall_cells.get(def.get("top", ""), 0)
	var side: int = wall_cells.get(def.get("side", ""), 0)
	if def.has("side_alt") and game.tile_rand(t + Vector2i(7, 3)) < WALL_ALT_CHANCE:
		side = wall_cells.get(def["side_alt"], 0)
	wb.left_cell = side
	wb.right_cell = side
	if def.has("door"):
		# The door goes on whichever face looks onto open ground.
		if not game.is_solid(t + Vector2i(0, 1)):
			wb.left_cell = wall_cells.get(def["door"], 0)
			wb.left_local = true
		elif not game.is_solid(t + Vector2i(1, 0)):
			wb.right_cell = wall_cells.get(def["door"], 0)
			wb.right_local = true
	var v := 0.9 + 0.12 * game.tile_rand(t)
	wb.tint = Color(v, v, v)
	wb.atlas = wall_atlas
	wb.material = wall_mat
	wb.parts = parts_of(t, def)
	wb.position = game.grid_to_screen(Vector2(t))
	if game.elev != null:      # T161: on its pad, at the height of the floor in front of it (as a rock piece, T147)
		wb.position = Vector2((t.x - t.y) * TILE_W * 0.5, (t.x + t.y) * TILE_H * 0.5 - piece_lift(Rect2i(t, Vector2i.ONE)))
	game.actors.add_child(wb)
	keep(wb)
	if def.has("cave"):
		var fd := FaceDecal.new()
		fd.tex = game.ttex(def["cave"])
		fd.h = wb.h * 0.92
		# Sorts just after the next cliff block along, so neither block covers it.
		fd.position = game.grid_to_screen(Vector2(t) + Vector2(0.5, 0.5)) + Vector2(0, 2)
		fd.a = game.grid_to_screen(Vector2(t) + Vector2(-0.5, 0.5)) - fd.position
		fd.b = game.grid_to_screen(Vector2(t) + Vector2(1.5, 0.5)) - fd.position
		game.actors.add_child(fd)
		keep(fd)
	place_torch(t)
	return wb


# T167: a room's wall thinner than its tile ("thick" in its block, k of a tile here): a strip along each edge that looks
# onto the floor, so the face toward the room stays where a whole block's was; a small square where only a corner touches
# the floor; a partition (floor on two opposite sides) one strip down its middle. The parts never overlap and come back
# to front.
func thin_parts(t: Vector2i, k: float) -> Array[Rect2]:
	var out: Array[Rect2] = []
	if is_partition(t):
		if room_open(t + Vector2i.UP) and room_open(t + Vector2i.DOWN):
			out.append(Rect2(-0.5, -k * 0.5, 1.0, k))
		else:
			out.append(Rect2(-k * 0.5, -0.5, k, 1.0))
		return out
	var open := func(dx: int, dy: int) -> bool:
		var n := t + Vector2i(dx, dy)
		return room_open(n) or is_partition(n)
	var n: bool = open.call(0, -1)
	var s: bool = open.call(0, 1)
	var w: bool = open.call(-1, 0)
	var e: bool = open.call(1, 0)
	if n:
		out.append(Rect2(-0.5, -0.5, 1.0, k))
	else:
		if not w and room_open(t + Vector2i(-1, -1)):
			out.append(Rect2(-0.5, -0.5, k, k))
		if not e and room_open(t + Vector2i(1, -1)):
			out.append(Rect2(0.5 - k, -0.5, k, k))
	var top := -0.5 + (k if n else 0.0)
	var side := 1.0 - (k if n else 0.0) - (k if s else 0.0)
	if w and side > 0.0:
		out.append(Rect2(-0.5, top, k, side))
	if e and side > 0.0:
		out.append(Rect2(0.5 - k, top, k, side))
	if s:
		out.append(Rect2(-0.5, 0.5 - k, 1.0, k))
	else:
		if not w and room_open(t + Vector2i(-1, 1)):
			out.append(Rect2(-0.5, 0.5 - k, k, k))
		if not e and room_open(t + Vector2i(1, 1)):
			out.append(Rect2(0.5 - k, 0.5 - k, k, k))
	return out


func parts_of(t: Vector2i, def: Dictionary) -> Array[Rect2]:
	if def.has("thick"):
		var m: float = def.get("partition", def["thick"]) if is_partition(t) else def["thick"]
		return thin_parts(t, m / TILE_M)
	return [WHOLE]


# The part of a floor tile that is floor: a doorway in a thin outer wall is as deep as the wall, no more.
func floor_of(t: Vector2i) -> Rect2:
	if t.x > 0 and t.y > 0 and t.x < game.map_w - 1 and t.y < game.map_h - 1:
		return WHOLE
	for def: Dictionary in (game.map_def.get("blocks", {}) as Dictionary).values():
		if def.has("thick"):
			var parts := thin_parts(t, float(def["thick"]) / TILE_M)
			return parts[0] if parts.size() == 1 else WHOLE
	return WHOLE


# The room's own floor: not a wall, and not the doorway in the outer ring (the wall ends at it, it does not turn out).
func room_open(t: Vector2i) -> bool:
	return t.x > 0 and t.y > 0 and t.x < game.map_w - 1 and t.y < game.map_h - 1 \
			and not (game.map_def["blocks"] as Dictionary).has(map_chars[t.y * game.map_w + t.x])


func is_partition(t: Vector2i) -> bool:
	if t.x <= 0 or t.y <= 0 or t.x >= game.map_w - 1 or t.y >= game.map_h - 1 or room_open(t):
		return false
	return (room_open(t + Vector2i.UP) and room_open(t + Vector2i.DOWN)) \
			or (room_open(t + Vector2i.LEFT) and room_open(t + Vector2i.RIGHT))


# ---------------------------------------------------------------- sun shadows

# Wall blocks (town wall, hedges, cliffs) cast their box shadows as one mesh:
# each block's footprint joined to its top face moved along the sun.
func build_block_shadows(blocks: Array) -> void:
	var polys: Array = game.shadow_polys.duplicate()
	game.shadow_polys.clear()
	if game.sun == Vector2.ZERO:
		return
	var verts := PackedVector2Array()
	for hull: PackedVector2Array in polys:
		for k in range(1, hull.size() - 2):
			verts.append_array([hull[0], hull[k], hull[k + 1]])
	for wb: WallBlock in blocks:
		var foot := game.diamond(game.grid_to_screen(Vector2(wb.tile)))
		var pts := PackedVector2Array(foot)
		for p in foot:
			pts.append(p + game.sun * wb.h)
		var hull := Geometry2D.convex_hull(pts)
		for k in range(1, hull.size() - 2):
			verts.append_array([hull[0], hull[k], hull[k + 1]])
	if verts.is_empty():
		return
	var cols := PackedColorArray()
	cols.resize(verts.size())
	cols.fill(game.shade_colour())
	var mi := MeshInstance2D.new()
	var uvs := PackedVector2Array()
	uvs.resize(verts.size())
	mi.mesh = make_mesh(verts, cols, uvs)
	shadow_static.add_child(mi)
	keep(mi)


# A steady firelight glow (the hearth): the shared additive glow, always on. "at" is the
# flames' grid position; the holder stands in front of the hearth so it draws over its sprite.
func add_fire_glow(fire: Dictionary) -> void:
	var flames: Vector2 = fire["at"]
	var front := game.grid_to_screen(flames + Vector2(0.75, 0.75))
	var holder := DayNight.build_glow(front - Vector2(0, 2))
	var spr := holder.get_child(0) as Sprite2D
	spr.position = game.grid_to_screen(flames) - front + Vector2(0, -float(fire["lift"]) - 2.0)
	spr.scale = Vector2.ONE * float(fire.get("size", 1.0))
	spr.modulate = Color(1.0, 0.55, 0.22, 0.55)
	holder.visible = true
	game.actors.add_child(holder)
	game.wall_nodes.append(holder)     # map-wide (a map's "lights"), not a sector's


func build_prop(t: Vector2i, def) -> void:
	var names: Array = def if def is Array else [def]
	var kind: String = names[int(game.tile_rand(t + Vector2i(3, 9)) * names.size()) % names.size()]
	var list: Array = theme_props(kind)
	if list.is_empty():
		return
	var tex: Texture2D = list[int(game.tile_rand(t) * list.size()) % list.size()]
	var spr := Sprite2D.new()
	spr.texture = tex
	var size := tex.get_size()
	var top_left := Vector2.ZERO
	var anchor = game.sprite_anchor(tex)
	if kind in ["tree", "pine", "bush"]:      # no two alike
		var k := 0.88 + 0.24 * game.tile_rand(t + Vector2i(2, 2))
		spr.scale = Vector2(k, k)
	var up := high(t) if kind in ["tree", "pine", "bush", "deadtree", "burnt"] else 0.0
	if up > 0.0:      # T176: on the tops lower, and bent over by the wind off the sea (it lies to the south: up-screen and right)
		spr.scale *= lerpf(1.0, float(game.map_def["high"]["lower"]), up)
		if kind != "bush":
			spr.skew = up * float(game.map_def["high"]["lean"]) * (0.7 + 0.6 * game.tile_rand(t + Vector2i(6, 3)))
	if anchor != null:
		# rendered from a 3D model: exact ground point, real size, lit from one
		# side (so never mirrored)
		spr.centered = false
		spr.offset = -anchor
		top_left = -anchor
		spr.scale /= game.sprite_scale(tex)
	else:
		# T104: every prop is rendered now (the haystack, scarecrow and ship were the last drawn ones); a sprite with no
		# anchor (a placeholder dropped in) stands PROP_BASE px above its bottom edge, mirrored at random
		spr.offset = Vector2(0, -size.y * 0.5 + game.PROP_BASE)
		spr.flip_h = game.tile_rand(t + Vector2i(5, 1)) < 0.5
		top_left = spr.offset - size * 0.5
	spr.position = game.grid_to_screen(Vector2(t))
	if kind == "ship" and anchor != null and game.map_def.has("hull"):      # T163b
		build_hull(t, tex, anchor, spr.position)
		spr.free()
		add_rendered_shadow(tex, game.grid_to_screen(Vector2(t)), 1.0, Vector2(t))
		return
	game.actors.add_child(spr)
	keep(spr)
	game.props_by_tile[t] = spr
	if size.y * spr.scale.y > 100.0:
		game.tall_props.append([spr, Rect2(spr.position + top_left * spr.scale, size * spr.scale)])
	if game.theme["shadow"].has(tex):
		add_rendered_shadow(tex, spr.position, spr.scale.x * game.sprite_scale(tex), Vector2(t))    # true shape, touching its base
	else:
		var sh: Sprite2D = game.add_shadow(spr)
		if sh != null:
			cur.append(sh)
			bin_shadow(sh)


# Bakes the map into a small image for the minimap: one pixel per tile.
# T60: colours looked up once per ground and block char, pixels written as bytes (a 320x320 map took 245 ms).
func build_minimap() -> void:
	if not keeping.has("minimap"):      # T200
		keeping["minimap"] = minimap_picture()
	game.minimap.set_map(keeping["minimap"])
	game.map_view.set_map(keeping["minimap"])
	game.map_view.visible = false


func minimap_picture() -> Image:
	var bdefs: Dictionary = game.map_def.get("blocks", {})
	var gcol: Array[Color] = []
	for gname in game.ground_names:
		gcol.append(game.tex_colour(gname))
	var bcol := {}
	for ch: String in bdefs:
		bcol[ch] = game.tex_colour(bdefs[ch].get("top", "")).darkened(0.25)
	var data := PackedByteArray()
	data.resize(game.map_w * game.map_h * 4)     # zero: transparent
	for y in game.map_h:
		for x in game.map_w:
			var k := y * game.map_w + x
			var ch: String = map_chars[k]
			var c: Color
			if bcol.has(ch):
				if ch == "#" and not touches_open(Vector2i(x, y)):
					continue
				c = bcol[ch]
			elif game.elev != null and game.elev.on_deck(Vector2i(x, y)):      # T178
				c = game.tex_colour("planks").lightened(0.15)
			elif game.ground[k] >= 0:
				c = gcol[game.ground[k]]
				if scarp_lips.has(Vector2i(x, y)):      # T174: a face's edge
					c = game.tex_colour("rock_side").darkened(0.35)
				elif prop_spots.has(Vector2i(x, y)):
					c = c.darkened(0.45)
			else:
				continue
			data[k * 4] = c.r8
			data[k * 4 + 1] = c.g8
			data[k * 4 + 2] = c.b8
			data[k * 4 + 3] = 255
	return Image.create_from_data(game.map_w, game.map_h, false, Image.FORMAT_RGBA8, data)


func touches_open(t: Vector2i) -> bool:
	for dy in range(-1, 2):
		for dx in range(-1, 2):
			if not game.is_solid(t + Vector2i(dx, dy)):
				return true
	return false


# Torches go on wall faces that look onto floor, spaced out, on maps with "torch_chance".
# Decided map-wide at load, in block order (placed: the torches so far), and built with the sector.
func plan_torch(t: Vector2i, chance: float, placed: Array[Vector2i]) -> void:
	if game.tile_rand(t + Vector2i(31, 17)) >= chance:
		return
	var faces: Array = []
	if not game.is_solid(t + Vector2i(0, 1)):
		faces.append([Vector2(-24, 16), Vector2(-0.83, 0.55)])   # left face, looks down-left
	if not game.is_solid(t + Vector2i(1, 0)):
		faces.append([Vector2(24, 16), Vector2(0.83, 0.55)])     # right face, looks down-right
	faces = game.crystals.faces(t, faces, chance >= 1.0)
	if faces.is_empty():
		return
	for other: Vector2i in placed:
		if game.cheb(other - t) < game.crystals.gap(t):
			return
	placed.append(t)
	torch_at[t] = faces[0] if faces.size() == 1 or game.tile_rand(t) < 0.5 else faces[1]


func place_torch(t: Vector2i, lift := 0.0) -> void:
	if not torch_at.has(t):
		return
	var face: Array = torch_at[t]
	if not game.crystals.look.is_empty():      # a glowing crystal in the torch's place
		game.crystals.on_wall(t, game.grid_to_screen(Vector2(t)) + face[0] + Vector2(0, lift), face[1])
		return
	var torch := game.Torch.new()
	torch.position = game.grid_to_screen(Vector2(t)) + face[0] + Vector2(0, lift)
	torch.outward = face[1]
	torch.phase = game.tile_rand(t) * TAU
	torch.height = game.map_def.get("torch_height", game.WALL_H * 0.55)   # T136: high on the 2.3 m wall pieces
	var n := 0 if face[1].x < 0.0 else 1          # T146: the rendered sconce, its arm out the way the face looks
	var sc: Texture2D = game.ttex("prop_sconce_%d" % n)
	if sc != null:
		var a = Props.ANCHORS.get("%s/prop_sconce_%d" % [game.theme["id"], n])
		torch.sconce = sc
		torch.anchor = Vector2(a[0], a[1]) if a != null else Vector2.ZERO
	if game.map_def.has("torch_pool"):            # T146: dust motes turning in its light
		Air.motes(torch, torch.flame_pos(), game.map_def["torch_light"][0])
	game.actors.add_child(torch)
	keep(torch)
	game.torches.append({"tile": t, "pos": torch.position + torch.flame_pos() + Vector2(0, -8), "phase": torch.phase})


# Timber frame across a doorway: a beam over each 'd' tile, posts where the opening meets wall.
func build_door(t: Vector2i, doors: Dictionary) -> void:
	if gate_tiles.has(t):      # T206: a drawn frame hung inside the rendered one: a brown strip under each beam, a slab by a post
		return
	var wood: Texture2D = game.ttex("wood")
	var blocks := func(n: Vector2i) -> bool: return game.is_solid(n) or doors.has(n)
	var axis := Vector2i(1, 0) if blocks.call(t + Vector2i(1, 0)) and blocks.call(t - Vector2i(1, 0)) else Vector2i(0, 1)
	var a := Vector2(t) - Vector2(axis) * 0.5
	var b := Vector2(t) + Vector2(axis) * 0.5
	var beam := DoorBeam.new()
	beam.wood = wood
	beam.position = game.grid_to_screen(Vector2(t)) + Vector2(0, -2)
	beam.a = game.grid_to_screen(a) - beam.position
	beam.b = game.grid_to_screen(b) - beam.position
	beam.texture_repeat = CanvasItem.TEXTURE_REPEAT_ENABLED
	game.actors.add_child(beam)
	keep(beam)
	for end: Array in [[a, t - axis], [b, t + axis]]:
		if game.is_solid(end[1]):
			var post := DoorPost.new()
			post.wood = wood
			post.position = game.grid_to_screen(end[0])
			post.texture_repeat = CanvasItem.TEXTURE_REPEAT_ENABLED
			game.actors.add_child(post)
			keep(post)


# ---------------------------------------------------------------- npcs

# Finds each building (connected tiles of a "buildings" char) and, if its sprite
# exists, draws it as SLICE_W-wide columns. Each column sorts at the point where it
# meets the footprint's front edge, so actors beside any wall sort correctly.
# Returns the tiles it covered, so no blocks are built there.
func place_buildings(chars: Array[String], cands: Array[Vector2i]) -> Dictionary:
	var covered := {}
	for g: Dictionary in tile_groups(chars, game.map_def.get("buildings", {}), cands):
		var r: Rect2i = g["rect"]
		# T91: a building in the map's "kit" table (top-left tile -> piece id) draws that piece's render
		var piece = (game.map_def.get("kit", {}) as Dictionary).get(r.position)
		var tag := ("kit_%s" % piece) if piece != null else "%d_%d" % [r.position.x, r.position.y]
		var stem := "bld_" + tag
		if not ResourceLoader.exists(game.theme["dir"] + stem + ".png"):
			continue
		g["tag"] = tag
		for t: Vector2i in g["tiles"]:
			covered[t] = true
		sector_data(r.position)["blds"].append(g)     # T60: built with the sector of its top-left tile
		var ba = Props.ANCHORS.get("%s/%s" % [game.theme["id"], stem])
		var la = Props.ANCHORS.get("%s/lantern_%s" % [game.theme["id"], tag])
		if la != null and ba != null:
			# T90: the door lantern's glass, lit at night: its screen point is the footprint centre's plus the anchors' difference
			var centre_s := game.grid_to_screen(Vector2(r.position) + Vector2(r.size - Vector2i.ONE) * 0.5)
			g["glass"] = centre_s + (Vector2(la[0], la[1]) - Vector2(ba[0], ba[1])) / float(ba[2])
			# T93c: the lighthouse's lantern room is a lamp (the lampposts' wider light), a door lantern otherwise
			(game.lamps if g["kind"] == "lighthouse" else game.door_lamps).append(g["glass"])
			var lb = Props.ANCHORS.get("%s/lantern2_%s" % [game.theme["id"], tag])
			if lb != null:      # T180: the one by the mill's wheel, no door's
				g["glass2"] = centre_s + (Vector2(lb[0], lb[1]) - Vector2(ba[0], ba[1])) / float(ba[2])
				game.lamps.append(g["glass2"])
	return covered


# One building (a group from place_buildings): its slices, door-lantern glow and ground shadow.
func build_building(g: Dictionary) -> void:
	var r: Rect2i = g["rect"]
	var tag: String = g["tag"]
	var stem := "bld_" + tag
	var tex := game.ttex(stem)
	var ba = Props.ANCHORS.get("%s/%s" % [game.theme["id"], stem])      # stored scale > 1: see add_building
	if ba != null:
		add_building(r, tex, Vector2(ba[0], ba[1]), float(ba[2]), g["tiles"], [], [], false, piece_lift(r))
	else:
		add_building(r, tex, null, 1.0, g["tiles"], [], [], false, piece_lift(r))
	if g.has("glass"):
		# T93c: the lighthouse's lantern is far above its footprint, so its glow sorts at the footprint's front corner
		# (at the glass's own height the tower's slices would hide it); a door lantern's sorts just below its glass
		var at: Vector2 = g["glass"] + Vector2(0, DayNight.LANTERN_HEIGHT)
		if g["kind"] == "lighthouse":
			at = game.grid_to_screen(Vector2(r.end))
		var dglow := DayNight.build_glow(at, g["glass"] - at + Vector2(0, DayNight.LANTERN_HEIGHT))
		game.actors.add_child(dglow)
		keep(dglow)
		game.lamp_glows.append(dglow)
		game.buildings[-1]["glow"] = dglow     # T128
	if tag == "kit_mill":      # T180
		var wheel: Sprite2D = MillWheel.build(game, g)
		game.actors.add_child(wheel)
		keep(wheel)
		var by := MillWheel.glow(game, g)
		game.actors.add_child(by)
		keep(by)
		game.lamp_glows.append(by)
	# its ground shadow, rendered with it on a larger canvas (tools/render_buildings.py)
	var sh := game.try_tex("%sbldshadow_%s.png" % [game.theme["dir"], tag])
	var a = Props.ANCHORS.get("%s/bldshadow_%s" % [game.theme["id"], tag])
	if sh != null and a != null:
		var mid := Vector2(r.position) + Vector2(r.size - Vector2i.ONE) * 0.5
		add_ground_shadow(sh, game.grid_to_screen(mid), Vector2(a[0], a[1]), 1.0 / float(a[2]), Rect2(), mid)
	else:
		add_building_shadow(r, tex)


# Multi-tile props ("structures" in the map): connected tiles of one character
# form one object, e.g. a market stall three tiles long. Its sprite is
# prop_<kind><w>x<d>_<n>.png for that footprint, drawn like a building (in
# depth-sorted columns) so characters pass correctly in front of and behind it.
# T60: grouped at load, built with the sector of the top-left tile (build_structure).
func place_structures(chars: Array[String], cands: Array[Vector2i]) -> void:
	for g: Dictionary in tile_groups(chars, game.map_def.get("structures", {}), cands):
		sector_data((g["rect"] as Rect2i).position)["structs"].append(g)


func build_structure(g: Dictionary) -> void:
	var r: Rect2i = g["rect"]
	var list: Array = theme_props("%s%dx%d" % [g["kind"], r.size.x, r.size.y])
	if list.is_empty():
		return
	var look: int = game.map_def.get("looks", {}).get(r.position, int(game.tile_rand(r.position) * list.size()))      # T187
	var tex: Texture2D = list[look % list.size()]
	var anchor = game.sprite_anchor(tex)
	if anchor == null:
		return
	add_building(r, tex, anchor, game.sprite_scale(tex), [], [], [], false, piece_lift(r))
	var up := high(r.position)
	if up > 0.0 and game.map_def["high"]["stain"].has(g["kind"]):      # T176
		for sl: CanvasItem in game.buildings[-1]["slices"]:
			sl.self_modulate = Color.WHITE.lerp(game.map_def["high"]["stain"][g["kind"]], up)
	if g["kind"] in game.map_def.get("free_standing", []):     # T100b: see-through only where it is over the hero
		var cells: Array = []
		for y in r.size.y:
			for x in r.size.x:
				cells.append(r.position + Vector2i(x, y))
		game.buildings[game.buildings.size() - 1]["tiles"] = cells
	if game.theme["shadow"].has(tex):
		var mid := Vector2(r.position) + Vector2(r.size - Vector2i.ONE) * 0.5
		add_rendered_shadow(tex, game.grid_to_screen(mid), 1.0, mid)


# T188: rocks with no neighbour to join, so their shadows may lean with the land (a run's would come apart at the joints)
const LONE_ROCKS := ["crag_", "outcrop_", "boulder_", "talus_", "bank_", "stream_", "riffle_", "shore_boulder_", "grave_"]
const ROCK_SPILL := 12.0     # T173: more than a column's sorting step on a face's line (SLICE_W * TILE_H / TILE_W)
# T93b: the rock kit. A map's "rocks" table (top-left tile -> piece id) places tiles/<theme>/rock_<id>.png
# (tools/render_rocks.py). Its footprint, data/props.gd rockfoot_<id> = [w, d, mask, ...] (mask: w * d chars row
# by row, '#' solid, 's' steps, 'o' a gate's opening (T98: walkable, sorted as the piece), 'p' a wooden stair or jetty
# (T100: walkable over any ground, the sea too, sorted as steps), '.' not the piece's), is
# solid except its steps and openings; the piece draws like a building,
# sliced and depth-sorted by its own tiles' front edge, and the columns over its steps sort behind whoever
# stands on them (the hero climbs them). Grouped at load, built with the sector of the top-left tile.
const VOID_TORCH_LIFT := 3.0   # T135: px down-screen, so a torch on a wall piece's face sorts in front of the piece's slice

# T200: most of the time went on the scarps' lips (scarp_lip, close_cuts: every corner round 1,151 pieces), all of it read
# from the map's tables, so a kept map's pieces are filed as the first load left them.
func place_rocks() -> void:
	gate_tiles = {}
	if not keeping.has("rocks"):
		scarp_lips = {}      # (new ones, never cleared: the last map's may be kept)
		scarp_near = {}
		sea_foot = {}
		rock_solid = {}
		var filed: Array = lay_rocks()
		keeping["rocks"] = [filed, scarp_lips, scarp_near, sea_foot, rock_solid, game.elev.decks if game.elev != null else [],
			game.elev.deck_at if game.elev != null else {}]
		return
	var was: Array = keeping["rocks"]
	scarp_lips = was[1]
	scarp_near = was[2]
	sea_foot = was[3]
	rock_solid = was[4]
	if game.elev != null:
		game.elev.decks = was[5]
		game.elev.deck_at = was[6]
	for t: Vector2i in rock_solid:
		game.astar.set_point_solid(t, rock_solid[t])
	for one: Array in was[0]:
		file_rock(one[0], one[1])


func file_rock(at: Vector2i, g: Dictionary) -> void:
	if g.has("glass"):
		game.door_lamps.append(g["glass"])
	if (g["id"] as String).begins_with("rampart_gate_"):
		for t: Vector2i in g["tiles"]:
			gate_tiles[t] = true
	sector_data(at)["rocks"].append(g)


func shut_rock(t: Vector2i, solid := true) -> void:
	rock_solid[t] = solid
	game.astar.set_point_solid(t, solid)


# The pieces' groups in order, each with the tile whose sector it is filed under.
func lay_rocks() -> Array:
	var filed: Array = []
	# T135: a dungeon chamber's pieces are generated with the floors (tools/gen_dungeon.py)
	var table: Dictionary = game.map_def.get("rocks", Dungeons.CHAMBER_ROCKS.get(game.map_id, {}))
	var trim: bool = game.map_def.get("rock_trim", false)     # T135: a piece's cells are only those on rock (" " or a block)
	var tbdefs: Dictionary = game.map_def.get("blocks", {})
	var trows: Array = game.map_def["rows"]
	var planks: Array[Vector2i] = []
	var spilling: Array = []     # T173: [piece, its rockspill_ joins], and each tile's cliff pieces
	var kit_at := {}
	var placed: Array = []       # T135: "a|b" is two pieces whose footprints share a top-left tile
	var feet: Dictionary = game.map_def.get("rock_feet", {})      # T174: a scarp's piece stands on a real drop: its foot, cm
	for one: Array in past.get("rocks", []):      # T175: the ground is cut along the faces past the edge too
		var foot: Array = Props.ANCHORS["%s/rockfoot_%s" % [game.theme["id"], (one[0] as String).get_slice(":", 0)]]
		for y in range(int(one[2]) - 1, int(one[2]) + int(foot[1]) + 1):
			for x in range(int(one[1]) - 1, int(one[1]) + int(foot[0]) + 1):
				if game.elev.split_at(x, y) < INF:
					for j in 4:
						scarp_near[Vector2i(x + j % 2, y + j / 2)] = true
	for at: Vector2i in table:
		var n := 0
		for one: String in (table[at] as String).split("|"):
			placed.append([at, one, feet[at][n] if feet.has(at) else -1])
			n += 1
	for pair: Array in placed:
		var at: Vector2i = pair[0]
		var id: String = pair[1]
		var pick := -1       # T135: "<id>:<n>" names the variant (the generator keeps a piece from standing next to itself)
		if id.contains(":"):
			pick = int(id.get_slice(":", 1))
			id = id.get_slice(":", 0)
		var foot = Props.ANCHORS.get("%s/rockfoot_%s" % [game.theme["id"], id])
		var nv := 0      # T93d: variants rock_<id>_<n>, one picked by tile, all sharing the footprint
		while Props.ANCHORS.has("%s/rock_%s_%d" % [game.theme["id"], id, nv]):
			nv += 1
		var stem := ("rock_%s_%d" % [id, (pick if pick >= 0 else int(game.tile_rand(at) * nv)) % nv]) if nv > 0 else "rock_" + id
		if foot == null or not (ResourceLoader.exists(game.theme["dir"] + stem + ".png") or Props.ANCHORS.has("%s/rockcell_%s" % [game.theme["id"], stem])):
			continue
		var w: int = foot[0]
		var mask: String = foot[2]
		var tiles: Array[Vector2i] = []
		var steps: Array[Vector2i] = []
		# T192: a fall's stones in its pool are solid, but its columns sort by the bench as its neighbours' do (nobody stands
		# between a fall and its pool; sorted by the stones, it covered the next piece's over the join)
		var fall: bool = pair[2] >= 0 and (id.contains("fall_x") or id.begins_with("rapids"))
		for k in mask.length():
			var t := at + Vector2i(k % w, k / w)
			var out := t.x < 0 or t.y < 0 or t.x >= game.map_w or t.y >= game.map_h
			if mask[k] == "." or (out and not past_ground.has(t)):      # (T175: its tiles past the edge sort it, no more)
				continue
			if pair[2] >= 0 and game.elev.at(t.x, t.y) > pair[2] * 0.01 + Elevation.CLIFF:     # (up on the bench: open ground)
				tiles.append(t)
				continue
			if trim:
				var ch: String = (trows[t.y] as String)[t.x] if t.x < (trows[t.y] as String).length() else " "
				# T144: and its set-piece floor ("_", tools/gen_dungeon.py SET_SOLID: a dressing stood out from the face), so it
				# sorts by its own front, never level with the run behind it (their columns took turns: slivers of rock)
				if ch != " " and ch != "_" and not tbdefs.has(ch):
					continue
			if not fall:
				tiles.append(t)
			if mask[k] == "s" or mask[k] == "p":
				steps.append(t)
				if mask[k] == "p":       # T100: a wooden stair or jetty's planks: walkable even over the sea
					planks.append(t)
			elif mask[k] != "o" and not out:
				shut_rock(t)
		var g := {"id": id, "stem": stem, "rect": Rect2i(at, Vector2i(w, int(foot[1]))), "tiles": tiles, "steps": steps, "fall": fall}
		var deck = Props.ANCHORS.get("%s/rockdeck_%s" % [game.theme["id"], id])
		if deck != null and game.elev != null:      # T178: a bridge over running water: he walks at its deck's height
			game.elev.add_deck(id, g["rect"], Vector2i(1, 0) if deck[0] == "x" else Vector2i(0, 1), float(deck[1]), deck[2] if deck.size() > 2 else [])
			g["deck"] = true
			if Props.ANCHORS.has("%s/%s_near" % [game.theme["id"], stem]):      # T179: no one steps on or off through its rails or parapets
				var side := Rect2i(at - (Vector2i(0, 1) if deck[0] == "x" else Vector2i(1, 0)), g["rect"].size + (Vector2i(0, 2) if deck[0] == "x" else Vector2i(2, 0)))
				for y in range(side.position.y, side.end.y):
					for x in range(side.position.x, side.end.x):
						if not (g["rect"] as Rect2i).has_point(Vector2i(x, y)) and x >= 0 and y >= 0 and x < game.map_w and y < game.map_h:
							shut_rock(Vector2i(x, y))
		elif pair[2] >= 0:           # T174
			g["lift"] = pair[2] * 0.01 * Elevation.PX_PER_M
			g["scarp"] = true
			if id.contains("shore_"):      # T163b: a sea cliff sorts by its foot in the sea, however its top falls (its neighbours cut it plumb)
				for t in tiles:
					sea_foot[t] = true
				g["tiles"] = tiles.duplicate()
				scarp_lip(g)
				g["tiles"] = tiles
			else:
				scarp_lip(g)
		elif game.elev != null:    # T147: a piece stands at the height of the floor in front of its middle tile
			g["lift"] = front_lift(g["rect"], trows, tbdefs)
		# T98: a rampart gate's lantern (rocklantern_<stem>: its glass in the image's pixels), lit at night as T90's
		var la = Props.ANCHORS.get("%s/rocklantern_%s" % [game.theme["id"], stem.substr(5)])
		var ra = Props.ANCHORS.get("%s/%s" % [game.theme["id"], stem])
		if la != null and ra != null:
			var r: Rect2i = g["rect"]
			var centre_s := game.grid_to_screen(Vector2(r.position) + Vector2(r.size - Vector2i.ONE) * 0.5)
			g["glass"] = centre_s + (Vector2(la[0], la[1]) - Vector2(ra[0], ra[1])) / float(ra[2])
		filed.append([at.clamp(Vector2i.ZERO, Vector2i(game.map_w - 1, game.map_h - 1)), g])
		file_rock(filed[-1][0], g)
		if Props.ANCHORS.has("%s/rockspill_%s" % [game.theme["id"], id]):      # T173
			var spill: Array = Props.ANCHORS["%s/rockspill_%s" % [game.theme["id"], id]]
			if not spill.is_empty():
				spilling.append([g, spill])
			for t in tiles:
				kit_at[t] = kit_at.get(t, []) + [g]
	if not scarp_near.is_empty():
		close_cuts()
	var plank_set := {}
	var bdefs: Dictionary = game.map_def.get("blocks", {})
	var rows: Array = game.map_def["rows"]
	for t: Vector2i in planks:     # (after every piece: a stair's planks win over the face behind them, never over a
		if bdefs.has((rows[t.y] as String)[t.x]):     # building's tile)
			continue
		shut_rock(t, false)
		plank_set[t] = true
	if not plank_set.is_empty():   # every piece's columns over planks sort just behind whoever stands on them
		for s: Vector2i in sectors:
			for g: Dictionary in sectors[s].get("rocks", []):
				var own: Array[Vector2i] = []
				for t: Vector2i in g["tiles"]:
					if plank_set.has(t):
						own.append(t)
				g["planks"] = own
	for pair: Array in spilling:   # T173: the pieces a piece's stones cross onto, for sort_spill
		var next: Array = []
		for j: Array in pair[1]:
			var near := {}
			var deck := []
			var at := Vector2i((Vector2((pair[0]["rect"] as Rect2i).position) + Vector2(j[0], j[1])).round())
			for k in 9:
				for o: Dictionary in kit_at.get(at + Vector2i(k % 3 - 1, k / 3 - 1), []):
					if not is_same(o, pair[0]):
						if not near.has(o["rect"]):
							deck += o.get("planks", [])
						near[o["rect"]] = o["tiles"]
			next.append({"tiles": near.values(), "deck": deck})
		pair[0]["next"] = next
	return filed


# T174: the tiles over a scarp piece's face, where the ground drops by more than elevation.gd's CLIFF: the piece's (so its
# columns sort there), solid where it is a face's (FACE_DROP), their ground and their neighbours' cut at the edge.
func scarp_lip(g: Dictionary) -> void:
	var m: int = past.get("m", 0)
	var r: Rect2i = (g["rect"] as Rect2i).grow(1).intersection(Rect2i(-m, -m, game.map_w - 1 + 2 * m, game.map_h - 1 + m))
	for y in range(r.position.y, r.end.y):
		for x in range(r.position.x, r.end.x):
			var h: float = game.elev.at(x, y) - Elevation.CLIFF
			if game.elev.at(x + 1, y) < h or game.elev.at(x, y + 1) < h or game.elev.at(x + 1, y + 1) < h:
				var t := Vector2i(x, y)
				g["tiles"].append(t)
				h = game.elev.at(x, y) - FACE_DROP
				if not scarp_lips.has(t) and x >= 0 and y >= 0 and x < game.map_w and (game.elev.at(x + 1, y) < h or game.elev.at(x, y + 1) < h or game.elev.at(x + 1, y + 1) < h):
					scarp_lips[t] = true
					shut_rock(t)
			for k in 4:      # (each corner where the ground parts: all four tiles round it are cut there, or it cracks)
				var c := Vector2i(x - k % 2, y - k / 2)
				if game.elev.split_at(c.x, c.y) < INF:
					for j in 4:
						scarp_near[c + Vector2i(j % 2, j / 2)] = true


# T174: and so on along a slope as steep as a face, until every parting corner has its four tiles; where one drops as a
# face does with no piece before it (a river's bank, the end of a kept slope), its top is solid too: no one steps off it.
func close_cuts() -> void:
	var todo: Array = scarp_near.keys()
	var m: int = past.get("m", 0)
	while not todo.is_empty():
		var t: Vector2i = todo.pop_back()
		if t.x >= 0 and t.y >= 0 and t.x < game.map_w - 1 and t.y < game.map_h - 1 and not scarp_lips.has(t):
			var h: float = game.elev.at(t.x, t.y) - FACE_DROP
			if game.elev.at(t.x + 1, t.y) < h or game.elev.at(t.x, t.y + 1) < h:
				scarp_lips[t] = true
				shut_rock(t)
		for k in 4:
			var c := t - Vector2i(k % 2, k / 2)
			if game.elev.split_at(c.x, c.y) < INF:
				for j in 4:
					var o := c + Vector2i(j % 2, j / 2)
					if not scarp_near.has(o) and o.x >= -m and o.y >= -m and o.x < game.map_w + m and o.y < game.map_h:
						scarp_near[o] = true
						todo.append(o)


# T147: the lift of the floor in front of a piece's middle tile (a map with "heights"): the nearer of the first floor
# tiles from it down +y (an x face's floor) and along +x (a y face's).
func front_lift(r: Rect2i, rows: Array, bdefs: Dictionary) -> float:
	var mid := r.position + (r.size - Vector2i.ONE) / 2
	for k in 10:
		for t: Vector2i in [mid + Vector2i(0, k), mid + Vector2i(k, 0)]:
			if t.x < game.map_w and t.y < game.map_h:
				var ch: String = (rows[t.y] as String)[t.x]
				if ch != " " and not bdefs.has(ch):
					return game.elev.lift(Vector2(t))
	return game.elev.lift(Vector2(mid))


# T161: on a map with heights, the lift a piece stands at (its pad's: the floor in front of its middle tile); else null.
func piece_lift(r: Rect2i):
	if game.elev == null:
		return null
	return front_lift(r, game.map_def["rows"], game.map_def.get("blocks", {}))


# T161: a map with heights keeps a flat pad under every piece (its footprint and a tile round it at one height: the
# pieces are rendered for flat ground). Warns at load, listing any that is not.
func check_pads() -> void:
	var bad: Array[String] = []
	var tol: float = Elevation.PAD_TOL
	for s: Vector2i in sectors:
		var d: Dictionary = sectors[s]
		var rects := []
		for g: Dictionary in d.get("rocks", []):
			if not g.has("scarp") and not g.has("deck"):       # (T174: on a real drop; its tiles' heights are gen_world.py's to check)
				rects.append([g["id"], g["rect"], g["rect"].position + (g["rect"].size - Vector2i.ONE) / 2])
		for g: Dictionary in d.get("blds", []) + d.get("structs", []):
			rects.append([g["kind"], g["rect"]])
		for t: Vector2i in d.get("blocks", []) if not game.map_def.has("rock_feet") else []:      # (T174: the map's rim, T175's)
			rects.append(["block", Rect2i(t, Vector2i.ONE)])
		for t: Vector2i in d.get("props", []):
			rects.append(["prop", Rect2i(t, Vector2i.ONE)])
		for one: Array in rects:
			var u: float = game.elev.unevenness(one[1], INF if one.size() < 3 or not game.map_def.has("rock_feet") else game.elev.at(one[2].x, one[2].y))
			if u > tol:
				bad.append("%s at %s (%.2f m)" % [one[0], (one[1] as Rect2i).position, u])
	if not bad.is_empty():
		bad.sort()
		push_warning("%s: %d pieces not on a flat pad: %s" % [game.map_id, bad.size(), ", ".join(bad.slice(0, 16))])


func build_rock(g: Dictionary) -> void:
	var r: Rect2i = g["rect"]
	var stem: String = g["stem"]
	var a = Props.ANCHORS.get("%s/%s" % [game.theme["id"], stem])
	if a == null:
		return
	if g.has("deck"):
		lay_deck(g, Vector2(a[0], a[1]), float(a[2]))
		return
	var spill = Props.ANCHORS.get("%s/rockspill_%s" % [game.theme["id"], g["id"]])      # T173: null but for the cliff kit
	if (g["id"] as String).begins_with("shelf_") or (g["id"] as String).begins_with("laid_"):      # T173: bedrock level with the turf: ground,
		# under every shadow; T205: a floor under the water, an open grave (over the decals)
		var lay := Sprite2D.new()
		lay.texture = game.ttex(stem)
		lay.centered = false
		lay.offset = -Vector2(a[0], a[1])
		lay.scale = Vector2.ONE / float(a[2])
		lay.position = game.grid_to_screen(Vector2(r.position) + Vector2(r.size - Vector2i.ONE) * 0.5)
		(game.deck_root if (g["id"] as String).begins_with("laid_") else game.decal_root).add_child(lay)
		keep(lay)
		return
	if r.size == Vector2i.ONE and ((g["id"] as String).begins_with("stream_") or (g["id"] as String).begins_with("bank_")):
		lay_stone(g, Vector2(a[0], a[1]))
	else:
		var on = Props.ANCHORS.get("%s/rockcell_%s" % [game.theme["id"], stem])      # T205: pieces of one place on one sheet: a picture each broke the batches (+190 draw calls)
		add_building(r, game.ttex(stem if on == null else on[0]), Vector2(a[0], a[1]), float(a[2]), g["tiles"], g["steps"], g.get("planks", []),
				game.map_def.get("rock_trim", false) or spill != null, g.get("lift"), on)
		game.buildings[-1]["rock"] = g["id"]
		if on != null and on[0] == PewGhosts.SHEET:      # T207: the salt chapel, and the drowned in its pews while the lamps burn
			PewGhosts.dress(game, g)
			if g["id"] in PewGhosts.NIGHT:
				return
		flow_on(game.buildings[-1]["slices"], stem)
		if g["id"] == "launder":      # T180
			MillWheel.stand_launder(game, game.buildings[-1]["slices"])
		if spill != null:
			sort_spill(g, spill)
		if game.map_def.has("rock_tint"):      # T136: a floor's tint on its dungeon's wall kit
			for sl: CanvasItem in game.buildings[-1]["slices"]:
				sl.self_modulate = game.map_def["rock_tint"]
	if g.has("glass"):      # T98: the gate lantern's glow, sorted just below its glass (as a door lantern's)
		var at: Vector2 = g["glass"] + Vector2(0, DayNight.LANTERN_HEIGHT)
		var before_wall := (g["id"] as String).ends_with("y")      # T206: here the wall stands right behind it: over every slice it
		for sl: Sprite2D in game.buildings[-1]["slices"]:          # lights (one hid half of it), and small, so the lantern shows in it
			if before_wall and absf(sl.position.x - at.x) < 24.0 + game.SLICE_W * 0.5:
				at.y = maxf(at.y, sl.position.y)
		var dglow := DayNight.build_glow(at, g["glass"] - at + Vector2(0, DayNight.LANTERN_HEIGHT))
		if before_wall:
			(dglow.get_child(0) as Sprite2D).self_modulate.a = 0.45
		game.actors.add_child(dglow)
		keep(dglow)
		game.lamp_glows.append(dglow)
	var sh := game.try_tex("%srockshadow_%s.png" % [game.theme["dir"], stem.substr(5)])
	var sa = Props.ANCHORS.get("%s/rockshadow_%s" % [game.theme["id"], stem.substr(5)])
	if sh != null and sa != null:
		var centre := game.grid_to_screen(Vector2(r.position) + Vector2(r.size - Vector2i.ONE) * 0.5)
		if g.has("scarp"):         # T174: at the foot's height, not the bench's
			centre.y += game.elev.lift(Vector2(r.position) + Vector2(r.size - Vector2i.ONE) * 0.5) - float(g["lift"])
		var alone: bool = not g.has("scarp") and LONE_ROCKS.any(func(k: String) -> bool: return (g["id"] as String).begins_with(k))      # T188
		add_ground_shadow(sh, centre, Vector2(sa[0], sa[1]), 1.0 / float(sa[2]), Rect2(),
			Vector2(r.position) + Vector2(r.size - Vector2i.ONE) * 0.5 if alone else Vector2.INF)


# T178: a small bridge (tools/render_bridges.py PIECES, placed by tools/crossings.py): its deck, with its own shadow on the water, is
# one picture under everyone's shadow; its rails or parapets are two more (<stem>_far, <stem>_near), in columns sorted on the
# deck's far and near edges, so he walks between them. Anchors: the footprint's middle, at the rims' height.
func lay_deck(g: Dictionary, anchor_px: Vector2, stored: float) -> void:
	var r: Rect2i = g["rect"]
	var d: Dictionary = game.elev.deck_at[r.position]
	var mid := Vector2(r.position) + Vector2(r.size - Vector2i.ONE) * 0.5
	var at := game.grid_to_screen(mid) + Vector2(0, game.elev.over(mid) - float(d["rim"]) * Elevation.PX_PER_M)
	var lay := Sprite2D.new()
	lay.texture = game.ttex(g["stem"])
	lay.centered = false
	lay.offset = -anchor_px
	lay.scale = Vector2.ONE / stored
	lay.position = at
	game.deck_root.add_child(lay)
	keep(lay)
	var x_way: bool = d["along"].x > 0
	for side: String in ["far", "near"]:
		var stem := "%s_%s" % [g["stem"], side]
		var a = Props.ANCHORS.get("%s/%s" % [game.theme["id"], stem])
		if a == null:
			continue
		var tex: Texture2D = game.ttex(stem)
		var line := -0.5 if side == "far" else (r.size.y if x_way else r.size.x) - 0.5
		var from := at - Vector2(a[0], a[1]) / float(a[2])
		var step := roundi(game.SLICE_W * float(a[2]))
		for tx in range(0, tex.get_width(), step):
			var spr := Sprite2D.new()
			spr.texture = tex
			spr.centered = false
			spr.region_enabled = true
			spr.region_rect = Rect2(tx, 0, mini(step, tex.get_width() - tx), tex.get_height())
			spr.scale = Vector2.ONE / float(a[2])
			var x: float = from.x + tx / float(a[2])
			var u: float = (x + game.SLICE_W * 0.5) / (TILE_W * 0.5)      # x - y of the column's middle, on the rail's line
			var v: float = u + 2.0 * (r.position.y + line) if x_way else 2.0 * (r.position.x + line) - u
			spr.position = Vector2(x, from.y)
			# T179: a column sorts past anyone whose picture it can meet: whoever walks the row beside it, up to RAIL_REACH to its left
			# or right on the screen (no one stands outside a rail: those tiles are shut).
			var first: int = r.position.x if x_way else r.position.y
			var row: int = (r.position.y if x_way else r.position.x) + (0 if side == "far" else (r.size.y if x_way else r.size.x) - 1)
			var y: float = v * TILE_H * 0.5 - game.elev.deck_metres(d, (v - row - line_off(side)) - first) * Elevation.PX_PER_M
			for k in range(-RAIL_REACH, RAIL_REACH + 1):
				var along: float = clampf(row + (u + k * 0.5) * (1.0 if x_way else -1.0), first - 1.0, first + game.elev.deck_long(d))
				var his: float = (along + row) * TILE_H * 0.5 - game.elev.over(Vector2(along, row) if x_way else Vector2(row, along))
				y = minf(y, his - 1.0) if side == "far" else maxf(y, his + 1.0)
			sort_slice(spr, y)
			game.actors.add_child(spr)
			keep(spr)


const RAIL_REACH := 4      # T179: in half tiles of 48 px: an elite fox's tail reaches 80 px from its feet (at 2 the wall cut it in a line)


func line_off(side: String) -> float:
	return -0.5 if side == "far" else 0.5


# T192: the rivers' stones, a tile each and hundreds of them: one sprite, not a stack of columns (each column with its own sorting
# line broke the batches: the cobbles alone were 137 draw calls on the heath). Cobbles ("o") lie in laid_root, binned by picture.
func lay_stone(g: Dictionary, anchor_px: Vector2) -> void:
	var r: Rect2i = g["rect"]
	var spr := Sprite2D.new()
	spr.texture = game.ttex(g["stem"])
	spr.centered = false
	spr.position = game.grid_to_screen(Vector2(r.position))
	spr.offset = -anchor_px
	keep(spr)
	if (g["id"] as String) == "bank_b":
		var bin: Node2D = laid_bins.get(spr.texture)
		if bin == null:
			bin = Node2D.new()
			game.laid_root.add_child(bin)
			laid_bins[spr.texture] = bin
		bin.add_child(spr)
		return
	spr.region_enabled = true
	spr.region_rect = Rect2(Vector2.ZERO, spr.texture.get_size())
	sort_slice(spr, spr.position.y + TILE_H * 0.25)      # before a face whose corner it stands at, behind whoever stands in front
	game.actors.add_child(spr)
	game.buildings.append({"rect": r, "slices": [spr], "top": spr.position.y + spr.offset.y, "tiles": [r.position], "rock": g["id"]})


# T192: a piece with a flow picture beside it (rockflow_<id>_<n>.png, tools/falls.py: how much water, when it gets there, where
# across) has its water running: falls.gdshader on its columns, one material a picture. main.gd's see-through window takes a
# column's "mat" off and puts it back.
func flow_on(slices: Array, stem: String) -> void:
	var tex := game.try_tex("%srockflow_%s.png" % [game.theme["dir"], stem.substr(5)])
	if tex == null:
		return
	var mat := ShaderMaterial.new()
	mat.shader = FallsShader
	mat.set_shader_parameter("flow", tex)
	mat.set_shader_parameter("noise", load("res://tiles/noise.png"))
	for sl: Sprite2D in slices:
		sl.material = mat
		sl.set_meta(&"mat", mat)


# T191: rock or the void beyond the map at `t`.
func wall_at(t: Vector2i) -> bool:
	var rows: Array = game.map_def["rows"]
	return t.y < 0 or t.y >= rows.size() or t.x < 0 or t.x >= (rows[t.y] as String).length() or (rows[t.y] as String)[t.x] in ["#", " "]


# T173: a cliff's stones and the ragged end of its sheet lie over its neighbour past the joins it owns (rockspill_, from
# tools/render_rocks.py `spills`). Out there its columns sort along its face's line run on, as far in front of it as at the
# join, or level with the neighbour's own foot (place_rocks' "next") if that is further, ROCK_SPILL more: just before it. A talus' stones past its own tiles run on down-screen: before the face.
func sort_spill(g: Dictionary, spill: Array) -> void:
	var slices: Array = game.buildings[-1]["slices"]
	var slope := float(TILE_H) / TILE_W
	var laps: Dictionary = game.map_def.get("laps", Dungeons.CHAMBER_ROCKS.get(game.map_id + "_laps", {}))
	var nook: bool = (g["id"] as String).ends_with("nook_out")
	for i in spill.size():
		var j: Array = spill[i]
		var at := game.grid_to_screen(Vector2((g["rect"] as Rect2i).position) + Vector2(j[0], j[1]))
		var side := float(j[2])
		var lap: bool = laps.get((g["rect"] as Rect2i).position, "") == ("x" if side < 0.0 else "y")
		# T191: in a dungeon's inner corner both faces own the join: the left one's stones past it go behind the right one's face, or each covered
		# the other in turn, a strip with two upright edges
		var turn := Vector2((g["rect"] as Rect2i).position) + Vector2(j[0], j[1])
		var inner: bool = side > 0.0 and game.map_def.get("rock_trim", false) and wall_at(Vector2i((turn + Vector2(0.5, -0.5)).round()))
		var by: Dictionary = g["next"][i] if g.has("next") else {}
		var front := tiles_front(g["tiles"], at.x - side * game.SLICE_W * 0.5)
		if front == -INF:
			front = at.y
		for sl: Sprite2D in slices:
			var past := (sl.position.x - at.x) * side
			if past <= 0.0 and past > -TILE_W and g.get("scarp", false) and not g.get("fall", false):     # T192: on its own side of the join a level front is its too
				for tiles: Array in by.get("tiles", []):
					var f := tiles_front(tiles, sl.position.x)
					if absf(f - sl.position.y) < 4.0:
						sort_slice(sl, f + ROCK_SPILL)
						break
			# T191: where two of a dungeon's pieces share a tile (gen_dungeon.py "laps"), the one whose stones cross that join lies over the other,
			# whose sheet is cut plumb there; and a nook over both the runs that meet at its corner
			if past <= 0.0 and past > -TILE_W * 0.5 and (lap or nook):
				sort_slice(sl, sl.position.y + ROCK_SPILL * (0.8 if nook else 0.5))
			if past <= 0.0 or planks_front(g.get("planks", []), sl.position.x) < INF:      # (its own deck: sorted by add_building)
				continue
			var deck := planks_front(by.get("deck", []), sl.position.x)
			if deck < INF:      # over the neighbour's rock, but behind whoever walks its deck (the island's jetty)
				sort_slice(sl, deck - 0.5)
				continue
			if inner:
				sort_slice(sl, front - (past + game.SLICE_W * 0.5) * slope - TILE_H)
				continue
			var y := front - (past + game.SLICE_W * 0.5) * slope
			# (not a lower tier's face, far in front; T192: a scarp's goes before even the stones fallen at its neighbour's foot, a step's drop nearer on the screen)
			var most := y + TILE_H * (6.0 if g.get("scarp", false) else 0.75)
			for tiles: Array in by.get("tiles", []):
				var f := tiles_front(tiles, sl.position.x)
				if f < most:
					y = maxf(y, f)
			sort_slice(sl, y + ROCK_SPILL)
		if g.get("fall", false):      # T192: a fall's first columns inside the join level with those just past it: its neighbour's sheet runs on there and cut the water in a line
			var past_y := -INF
			for sl: Sprite2D in slices:
				var past := (sl.position.x - at.x) * side
				if past > 0.0 and past <= game.SLICE_W:
					past_y = sl.position.y
			for sl: Sprite2D in slices:
				var past := (sl.position.x - at.x) * side
				if past <= 0.0 and past > -TILE_W * 1.5 and past_y > sl.position.y:
					sort_slice(sl, past_y)
	if (g["id"] as String).begins_with("talus_"):
		var x0 := INF
		var x1 := -INF
		for t: Vector2i in g["tiles"]:
			var sx := game.grid_to_screen(Vector2(t)).x
			x0 = minf(x0, sx - TILE_W * 0.5)
			x1 = maxf(x1, sx + TILE_W * 0.5)
		for sl: Sprite2D in slices:
			var over := maxf(x0 - sl.position.x, sl.position.x - x1)
			if over > 0.0:
				sort_slice(sl, sl.position.y + over * slope)


# Moves a column's sorting line to screen y; what it draws stays put (add_building's columns).
func sort_slice(sl: Sprite2D, y: float) -> void:
	sl.offset.y += (sl.position.y - y) / sl.scale.y
	sl.position.y = y


# Groups of connected tiles whose character is in defs (char -> kind):
# [{"kind", "tiles": [Vector2i], "rect": Rect2i}]. cands: every tile with such a char, in row order (T60: no whole-map scan).
func tile_groups(chars: Array[String], defs: Dictionary, cands: Array[Vector2i]) -> Array:
	var out := []
	if defs.is_empty():
		return out
	var seen := {}
	for c: Vector2i in cands:
		var x := c.x
		var y := c.y
		var ch: String = chars[y * game.map_w + x]
		if not defs.has(ch) or seen.has(Vector2i(x, y)):
			continue
		var kind: String = defs[ch]
		var tiles: Array[Vector2i] = []
		var stack: Array[Vector2i] = [Vector2i(x, y)]
		seen[Vector2i(x, y)] = true
		while not stack.is_empty():
			var t: Vector2i = stack.pop_back()
			tiles.append(t)
			for n in [t + Vector2i(1, 0), t - Vector2i(1, 0), t + Vector2i(0, 1), t - Vector2i(0, 1)]:
				if n.x >= 0 and n.y >= 0 and n.x < game.map_w and n.y < game.map_h and not seen.has(n):
					var nc: String = chars[n.y * game.map_w + n.x]
					if defs.has(nc) and defs[nc] == kind:
						seen[n] = true
						stack.append(n)
		var r := Rect2i(tiles[0], Vector2i.ONE)
		for t in tiles:
			r = r.expand(t).expand(t + Vector2i.ONE)
		out.append({"kind": kind, "tiles": tiles, "rect": r})
	return out


# anchor: the pixel of tex at the centre of the footprint, on the ground
# (default: where tools/render_buildings.py puts it).
# stored_scale s: the texture is s times the screen size (drawn at 1/s); anchor_px is in texture px.
# tiles: the footprint's own tiles (place_buildings). One that doesn't fill its rectangle (T89's L-shaped
# townhouses) sorts each slice by the front edge of its own tiles there, not the rectangle's.
# steps (T93b, a rock piece's step tiles): the slices over them sort behind the footprint, so whoever stands on them is drawn in front.
# grid (T144, a generated floor's wall pieces): the columns fall on one SLICE_W grid across the screen and each sorts at its
# column's middle, so two pieces that overlap (a run and its neighbour, a dressing and the run behind) are weighed at the same
# x in every column; on grids of their own their columns took turns in front, slivers of one over the other ("bars").
func add_building(r: Rect2i, tex: Texture2D, anchor_px = null, stored_scale := 1.0, tiles: Array = [], steps: Array = [],
		planks: Array = [], grid := false, lift = null, on_sheet = null) -> void:      # on_sheet: T205, [sheet, w, h, its columns' places in `tex` [x, y, top, height]]
	var stone_steps := steps.filter(func(t: Vector2i) -> bool: return not planks.has(t)) if not planks.is_empty() else []
	var x0 := r.position.x
	var y0 := r.position.y
	var x1 := r.end.x - 1
	var y1 := r.end.y - 1
	var w := r.size.x
	var d := r.size.y
	var centre := game.grid_to_screen(Vector2((x0 + x1) * 0.5, (y0 + y1) * 0.5))
	if lift != null:      # T147: one height for the whole piece (place_rocks' front_lift), not the heights under its middle
		centre = Vector2((x0 + x1 - y0 - y1) * 0.25 * TILE_W, ((x0 + x1 + y0 + y1) * 0.25) * TILE_H - float(lift))
	var tw_all: int = tex.get_width() if on_sheet == null else int(on_sheet[1])
	var th_all: int = tex.get_height() if on_sheet == null else int(on_sheet[2])
	var anchor := Vector2(tw_all * 0.5, th_all - BLD_BOTTOM - 16 * (w + d))
	if anchor_px != null:
		anchor = anchor_px
	var inv := 1.0 / stored_scale
	var origin := centre - anchor * inv        # world position of the image's top-left (screen px)
	if on_sheet != null:      # (whole pixels of its picture: its wide columns met on a half pixel, a hairline between them)
		origin.x = roundf(origin.x * stored_scale) * inv
	# The footprint's front edge: left corner -> bottom corner -> right corner.
	var lc := game.grid_to_screen(Vector2(x0 - 0.5, y1 + 0.5))
	var bc := game.grid_to_screen(Vector2(x1 + 0.5, y1 + 0.5))
	var rc := game.grid_to_screen(Vector2(x1 + 0.5, y0 - 0.5))
	var own: Array = tiles if tiles.size() < w * d else []     # empty for a rectangle: it sorts as before
	var edge := func(sx: float) -> float:
		if sx <= lc.x:
			return lc.y
		if not own.is_empty() and sx < rc.x:
			var f := tiles_front(own, sx)
			if f > -INF:      # (a rock's footprint can leave columns with none of its tiles)
				return f
		if sx <= bc.x:
			return lerpf(lc.y, bc.y, (sx - lc.x) / (bc.x - lc.x))
		if sx <= rc.x:
			return lerpf(bc.y, rc.y, (sx - bc.x) / (rc.x - bc.x))
		return rc.y
	var back := game.grid_to_screen(Vector2(x0 - 0.5, y0 - 0.5)).y       # the footprint's top corner
	var slices: Array = []
	var wide: float = game.SLICE_W if on_sheet == null else TILE_W * 0.5      # T205: half a tile, its edges on the tiles' own: a third of the draw calls
	var step := roundi(wide * stored_scale)       # texture px per slice: SLICE_W screen px
	var sheet := tex
	var cuts: Array = range(0, tw_all, step)
	var cell := Vector2.ZERO
	if grid:
		var at: Array = DWalls.CELLS.get(tex.resource_path.get_file().get_basename(), [])
		if not at.is_empty() and Vector2(at[2], at[3]) == tex.get_size() and game.ttex("dwalls") != null:     # T201: all the walls from one picture
			sheet = game.ttex("dwalls")
			cell = Vector2(at[0], at[1])
		var first := roundi(fposmod(-origin.x, float(game.SLICE_W)) * stored_scale)
		cuts = [0] + range(first if first > 0 else step, tw_all, step)
	if on_sheet != null:
		var lead := roundi(fposmod(-origin.x, wide) * stored_scale)
		cuts = [0] + range(lead if lead > 0 else step, tw_all, step)
	for i in cuts.size():
		var tx: int = cuts[i]
		var tw: int = (cuts[i + 1] if i + 1 < cuts.size() else tw_all) - tx
		var sx := tx * inv
		var top := 0.0
		if on_sheet != null and int(on_sheet[3][i][3]) == 0:      # T205: nothing painted in this column
			continue
		var spr := Sprite2D.new()
		spr.texture = sheet
		spr.centered = false
		spr.region_enabled = true
		spr.region_rect = Rect2(cell.x + tx, cell.y, mini(tw, tw_all - tx), th_all)
		spr.scale = Vector2.ONE * inv
		if on_sheet != null:
			var c: Array = on_sheet[3][i]
			spr.region_rect = Rect2(c[0], c[1], tw, c[3])
			top = float(c[2]) * inv
			# (a hair wide: two columns that met on a pixel's middle left it to neither)
			spr.scale.x = inv * (1.0 + 0.04 / maxf(tw, 1.0))
		var cx := origin.x + sx + wide * 0.5
		if on_sheet != null:
			cx = (floorf((origin.x + sx + 0.5) / wide) + 0.5) * wide
		elif grid:
			cx = (floorf((origin.x + sx + 0.5) / game.SLICE_W) + 0.5) * game.SLICE_W
		var sy: float = back if over_tiles(steps, cx) else edge.call(cx)
		var py := planks_front(planks, cx)     # T100: over planks, just behind whoever stands on the nearest of them in
		if py < INF and not over_tiles(stone_steps, cx):      # this column (not the piece's back: a tower behind them sorts before them;
			# T189: but behind its own stone steps, or the quay's stair hid whoever stood a step above the plank at its foot)
			sy = py
		spr.position = Vector2(cx, sy - 1.0)
		spr.offset = (Vector2(origin.x + sx, origin.y + top) - spr.position) / spr.scale
		game.actors.add_child(spr)
		keep(spr)
		slices.append(spr)
	game.buildings.append({"rect": r, "slices": slices, "top": origin.y, "tiles": own})


# The front edge of a footprint that isn't a rectangle at screen x: the lowest point there of its tiles' diamonds.
func tiles_front(tiles: Array, sx: float) -> float:
	var y := -INF
	for t: Vector2i in tiles:
		var c := game.grid_to_screen(Vector2(t))
		if sea_foot.has(t):
			c.y += game.elev.lift(Vector2(t))
		var dx := absf(sx - c.x)
		if dx <= TILE_W * 0.5:
			y = maxf(y, c.y + TILE_H * 0.5 * (1.0 - dx / (TILE_W * 0.5)))
	return y


# T100: the screen y of the highest plank tile's centre (a hero's feet on it) under screen x; INF if none.
func planks_front(tiles: Array, sx: float) -> float:
	var y := INF
	for t: Vector2i in tiles:
		var c := game.grid_to_screen(Vector2(t))
		if absf(sx - c.x) < TILE_W * 0.5:
			y = minf(y, c.y)
	return y


# T93b: whether screen x lies over one of these tiles' diamonds.
func over_tiles(tiles: Array, sx: float) -> bool:
	for t: Vector2i in tiles:
		if absf(sx - game.grid_to_screen(Vector2(t)).x) < TILE_W * 0.5:
			return true
	return false


# Stand-in shadow for a building with no rendered one: its footprint, eaves and
# roof top laid over along the sun, as one solid shape.
# T163b: a wreck lies over 40 tiles: cut in columns like a building, each sorted by the hull's own near side there (the map's
# "hull": her tiles from her mark), so whoever stands up-screen of her is behind her, not on her deck.
func build_hull(t: Vector2i, tex: Texture2D, anchor: Vector2, pos: Vector2) -> void:
	var tiles: Array = []
	var r := Rect2i(t, Vector2i.ONE)
	for o: Vector2i in game.map_def["hull"]:
		tiles.append(t + o)
		r = r.merge(Rect2i(t + o, Vector2i.ONE))
	var lift: float = game.elev.lift(Vector2(t)) if game.elev != null else 0.0
	var mid := Vector2(r.position) + Vector2(r.size - Vector2i.ONE) * 0.5
	var centre := Vector2((mid.x - mid.y) * 0.5 * TILE_W, (mid.x + mid.y) * 0.5 * TILE_H - lift)
	add_building(r, tex, anchor + centre - pos, game.sprite_scale(tex), tiles, [], [], false, lift)


func add_building_shadow(r: Rect2i, tex: Texture2D) -> void:
	if game.sun == Vector2.ZERO:
		return
	var x1 := r.end.x - 1
	var y1 := r.end.y - 1
	var tc := game.grid_to_screen(Vector2(r.position.x - 0.5, r.position.y - 0.5))
	var lc := game.grid_to_screen(Vector2(r.position.x - 0.5, y1 + 0.5))
	var bc := game.grid_to_screen(Vector2(x1 + 0.5, y1 + 0.5))
	var rc := game.grid_to_screen(Vector2(x1 + 0.5, r.position.y - 0.5))
	var tall := maxf(40.0, tex.get_height() - BLD_BOTTOM - 32.0 * (r.size.x + r.size.y))
	var foot := PackedVector2Array([tc, rc, bc, lc])
	var mid := (tc + bc) * 0.5
	var pts := PackedVector2Array(foot)
	for p in foot:
		pts.append(p + game.sun * tall * 0.55)                          # eaves
		pts.append(mid + (p - mid) * 0.35 + game.sun * tall * 0.95)     # roof top
	game.shadow_polys.append(Geometry2D.convex_hull(pts))


# The shadow sprite rendered with prop texture tex (shadow_<kind>_<n>.png; its
# anchor and stored scale are in data/props.gd), under a prop standing at pos.
func add_rendered_shadow(tex: Texture2D, pos: Vector2, prop_scale := 1.0, on := Vector2.INF) -> void:
	var stem: String = game.theme["stem"][tex]
	var a = Props.ANCHORS.get("%s/shadow_%s" % [game.theme["id"], stem.substr(5)])
	if a != null:
		add_ground_shadow(game.theme["shadow"][tex], pos, Vector2(a[0], a[1]), prop_scale / float(a[2]), Rect2(), on)


# T188 (T176 read the land under its tip only): the plane nearest the land under a shadow, r its picture's rect round its thing's ground
# point g, in px on flat ground: how far it must climb a px to the right and a px down, so it lies on the slope and keeps one
# picture and one draw call with its like. Land past a face's drop is left out.
func shadow_climb(g: Vector2, r: Rect2) -> Vector2:
	if game.elev == null or g == Vector2.INF or r.size.x < TILE_W * 0.5:
		return Vector2.ZERO
	var own: float = game.elev.metres(g)
	var xx := 400.0      # (a little stiff, or a shadow one tile deep turns on a few cm)
	var yy := 400.0
	var xy := 0.0
	var xh := 0.0
	var yh := 0.0
	for j in 4:
		for i in 6:
			var p := r.position + r.size * Vector2((i + 0.5) / 6.0, (j + 0.5) / 4.0)
			var rise: float = game.elev.metres(g + Vector2(p.x / TILE_W + p.y / TILE_H, p.y / TILE_H - p.x / TILE_W)) - own
			if absf(rise) < Elevation.CLIFF:
				rise *= Elevation.PX_PER_M
				xx += p.x * p.x
				yy += p.y * p.y
				xy += p.x * p.y
				xh += p.x * rise
				yh += p.y * rise
	var det := xx * yy - xy * xy
	return Vector2(clampf((xh * yy - yh * xy) / det, -0.6, 0.6), clampf((yh * xx - xh * xy) / det, -0.6, 0.6))


# A rendered ground shadow (black, alpha = darkness) in the shadow layer.
# anchor_px: the pixel of tex that sits on pos; scale: screen px per texture px.
func add_ground_shadow(tex: Texture2D, pos: Vector2, anchor_px: Vector2, scale_k := 1.0, region := Rect2(), on := Vector2.INF) -> void:
	if game.sun == Vector2.ZERO:
		return
	var sh := Sprite2D.new()
	sh.texture = tex
	if region.has_area():      # (T175: a picture in a sheet)
		sh.region_enabled = true
		sh.region_rect = region
	sh.centered = false
	sh.offset = -anchor_px
	sh.scale = Vector2(scale_k, scale_k)
	sh.position = pos
	var climb := shadow_climb(on, Rect2(-anchor_px * scale_k, (region.size if region.has_area() else tex.get_size()) * scale_k))
	if climb != Vector2.ZERO:
		sh.transform = Transform2D(Vector2(scale_k, -climb.x * scale_k), Vector2(0, (1.0 - climb.y) * scale_k), pos)
	sh.modulate = Color(game.shadow_tint.r, game.shadow_tint.g, game.shadow_tint.b)
	keep(sh)
	bin_shadow(sh)


# Each ground texture covers "ground_span" tiles (data/maps.gd), so real-world
# photos keep a believable scale; FLOOR_SPAN is the default.
func uv_of(p: Vector2, g := -1) -> Vector2:
	return p / (game.ground_spans[g] if g >= 0 else FLOOR_SPAN)


func ground_corners(t: Vector2i) -> PackedVector2Array:
	var x := float(t.x)
	var y := float(t.y)
	return PackedVector2Array([Vector2(x - 0.5, y - 0.5), Vector2(x + 0.5, y - 0.5), Vector2(x + 0.5, y + 0.5), Vector2(x - 0.5, y + 0.5)])


# All water as one static mesh; water.gdshader animates it on the GPU. T96: the shallows, the foam and the
# sea past the map's edge (where an edge is sea, the mesh runs on SEA_PAST tiles beyond it).
func build_water() -> void:
	for c in game.water_root.get_children():
		c.queue_free()
	shore_dist = PackedInt32Array()
	shore_fresh = PackedByteArray()
	flow_img = null
	noise_img = null
	var g := game.ground_names.find("water")
	if g < 0 or game.water_tiles.is_empty():
		return
	if not keeping.has("water"):      # T200
		keeping["water"] = water_mesh(g)
	var mi := MeshInstance2D.new()
	mi.mesh = keeping["water"]
	mi.texture = game.ttex("water")
	var mat := ShaderMaterial.new()
	mat.shader = WaterShader
	mi.material = mat
	game.water_root.add_child(mi)
	var cfg: Dictionary = game.map_def.get("splat", {})
	if float(cfg.get("shore_calm", 0.0)) <= 0.0:
		return     # the shallows and foam follow the clean shore line ground.gdshader draws with shore_calm
	var flow: String = game.map_def.get("river_flow", "")      # T192
	if not keeping.has("shore"):      # T200: the shore field, and what the tide line and the banks read of it
		if flow != "" and ResourceLoader.exists(flow):
			flow_img = src_image(load(flow))
			if game.map_def.has("bank_edge"):
				noise_img = src_image(load("res://tiles/noise.png"))
		keeping["shore"] = [build_shore(g), shore_dist, shore_wet, shore_fresh, flow_img, noise_img]
	var was: Array = keeping["shore"]
	var shore: ImageTexture = was[0]
	shore_dist = was[1]
	shore_wet = was[2]
	shore_fresh = was[3]
	flow_img = was[4]
	noise_img = was[5]
	mat.set_shader_parameter("shore", shore)
	mat.set_shader_parameter("noise", load("res://tiles/noise.png"))
	mat.set_shader_parameter("map_size", Vector2(game.map_w, game.map_h))
	mat.set_shader_parameter("past", float(past.get("m", 0)))
	mat.set_shader_parameter("span", float(game.ground_spans[g]))
	mat.set_shader_parameter("shore_warp", float(cfg.get("shore_warp", 0.2)))
	mat.set_shader_parameter("shore_on", 1.0)
	if flow != "" and ResourceLoader.exists(flow):
		for m: ShaderMaterial in [mat, game.splat_mat]:
			if m != null:
				m.set_shader_parameter("river", load(flow))
				m.set_shader_parameter("river_on", 1.0)
	var bed := game.ground_names.find("sand")
	if bed >= 0 and game.ttex("sand") != null:
		mat.set_shader_parameter("bed", game.ttex("sand"))
		mat.set_shader_parameter("bed_span", float(game.ground_spans[bed]))
		mat.set_shader_parameter("bed_on", 1.0)
	if game.splat_mat != null:
		var beach := [Vector4.ZERO, Vector4.ZERO, Vector4.ZERO]
		for gname in cfg.get("beach", []):
			var i := game.ground_names.find(gname)
			if i >= 0:
				beach[i / 4][i % 4] = 1.0
		game.splat_mat.set_shader_parameter("shore", shore)
		game.splat_mat.set_shader_parameter("shore_on", 1.0)
		game.splat_mat.set_shader_parameter("bank_layer", game.ground_names.find("mud"))      # T177: what a river's bank is cut in
		game.splat_mat.set_shader_parameter("beach_lo", beach[0])
		game.splat_mat.set_shader_parameter("beach_hi", beach[1])
		game.splat_mat.set_shader_parameter("beach_xt", beach[2])


# T200: a corner is four tiles', so its height is worked out once (but where the ground is cut: there each tile has its own).
func water_mesh(g: int) -> ArrayMesh:
	var verts := PackedVector2Array()
	var uvs := PackedVector2Array()
	var under: Array[Vector2i] = game.water_tiles.duplicate()
	if game.splat_mat != null:
		# the ground's soft shore edge lets water show through: lay water under it too
		var seen := {}
		for t in game.water_tiles:
			seen[t] = true
		for t in game.water_tiles:
			for dy in range(-1, 2):
				for dx in range(-1, 2):
					var n := t + Vector2i(dx, dy)
					if not seen.has(n) and ground_at(n) >= 0:
						seen[n] = true
						under.append(n)
	var lifts := {}      # corner -> its lift
	for t in under:
		var pts := game.diamond(game.grid_to_screen(Vector2(t)))
		var gc := ground_corners(t)
		var own: float = game.elev.over(Vector2(t)) if game.elev != null else 0.0
		for k in [0, 1, 2, 0, 2, 3]:
			if game.elev == null:
				verts.append(pts[k])
			else:      # T192: cut at a fall, as the ground is by a face: a level sheet above and one below, none on the drop
				var up: float
				if scarp_near.has(t):
					up = game.elev.cut_corner(t, gc[k])[0]
				else:
					if not lifts.has(gc[k]):
						lifts[gc[k]] = game.elev.lift(gc[k])
					up = lifts[gc[k]]
				verts.append(pts[k] + Vector2(0, own - up))
			uvs.append(uv_of(gc[k], g))
	for r: Rect2 in sea_past(g):
		var gc := PackedVector2Array([r.position, Vector2(r.end.x, r.position.y), r.end, Vector2(r.position.x, r.end.y)])
		for k in [0, 1, 2, 0, 2, 3]:      # T163b: the sea lies at 0 m, however high the land at the map's edge stands
			verts.append(game.grid_to_screen(gc[k]) + Vector2(0, game.elev.over(gc[k]) if game.elev != null else 0.0))
			uvs.append(uv_of(gc[k], g))
	var white := PackedColorArray()
	white.resize(verts.size())
	white.fill(Color.WHITE)   # meshes without vertex colours come through as transparent black
	return make_mesh(verts, white, uvs)


# T96: grid rects past the map's edges where the edge is sea, so the sea runs on instead of stopping at black.
# A run that comes within SEA_END tiles of a corner runs on round it.
func sea_past(water: int) -> Array:
	var out := []
	var w: int = game.map_w
	var h: int = game.map_h
	var e := float(SEA_PAST)
	for side in 4:
		var length := w if side < 2 else h
		var a := -1
		for i in length + 1:
			var t := Vector2i(i, 0 if side == 0 else h - 1) if side < 2 else Vector2i(0 if side == 2 else w - 1, i)
			var wet := i < length and ground_at(t) == water
			if wet and a < 0:
				a = i
			elif not wet and a >= 0:
				var lo := float(a) - (0.5 if past.is_empty() or side < 2 else 2.5)      # (T175: and under the shore past the edge)
				var hi := float(i) - 0.5
				if a <= SEA_END:
					lo = -e - 0.5
				if i >= length - SEA_END:
					hi = float(length) - 0.5 + e
				match side:
					0: out.append(Rect2(lo, -0.5 - e, hi - lo, e))
					1: out.append(Rect2(lo, float(h) - 0.5, hi - lo, e))
					2: out.append(Rect2(-0.5 - e, lo, e, hi - lo))
					3: out.append(Rect2(float(w) - 0.5, lo, e, hi - lo))
				a = -1
	return out


# T96: the shore field water.gdshader and ground.gdshader read: per tile, R = how far it is from the water line
# (+ out to sea, - inland, a chamfer distance through its own kind from SHORE_LAND inland to SHORE_SEA out) and
# G = how open the sea round it is (the share of water within about 24 tiles; foam is strongest on the open sea).
# T177: B = fresh water and the land beside it (0 the sea), A = how still it is (still_at).
# Kept in shore_dist (half tiles), shore_wet and shore_fresh for the tide line and the banks (build_decor).
func build_shore(water: int) -> ImageTexture:
	var w: int = game.map_w
	var h: int = game.map_h
	var n := w * h
	var cap_sea := int(SHORE_SEA * 2.0)
	var cap_land := int(SHORE_LAND * 2.0)
	var cw := (w + SHORE_CELL - 1) / SHORE_CELL
	var ch := (h + SHORE_CELL - 1) / SHORE_CELL
	var cells := PackedFloat32Array()
	cells.resize(cw * ch)
	shore_wet = PackedByteArray()
	shore_wet.resize(n)
	var data := PackedByteArray()
	data.resize(n * 4)
	for y in h:
		var row := (y / SHORE_CELL) * cw
		for x in w:
			var i := y * w + x
			if game.ground[i] == water:
				shore_wet[i] = 1
				cells[row + x / SHORE_CELL] += 1.0
				data[i * 4] = 255
				data[i * 4 + 1] = 255
	for c in cells.size():   # a cell cut short by the map's edge counts what lies past it as sea
		var cx := c % cw
		var cy := c / cw
		var inside := (mini(w, (cx + 1) * SHORE_CELL) - cx * SHORE_CELL) * (mini(h, (cy + 1) * SHORE_CELL) - cy * SHORE_CELL)
		cells[c] = (cells[c] + float(SHORE_CELL * SHORE_CELL - inside)) / float(SHORE_CELL * SHORE_CELL)
	# seeds: tiles beside the other kind (straight or diagonal), half a tile from the line
	shore_dist = PackedInt32Array()
	shore_dist.resize(n)
	shore_dist.fill(1 << 20)
	var buckets := []
	for k in cap_sea + 4:
		buckets.append([])
	for y in h:
		for x in w:
			var i := y * w + x
			var me := shore_wet[i]
			if (x + 1 < w and shore_wet[i + 1] != me) or (y + 1 < h and (shore_wet[i + w] != me
					or (x + 1 < w and shore_wet[i + w + 1] != me) or (x > 0 and shore_wet[i + w - 1] != me))):
				for j in [i, i + 1 if x + 1 < w else i, i + w if y + 1 < h else i, i + w + 1 if x + 1 < w and y + 1 < h else i,
						i + w - 1 if x > 0 and y + 1 < h else i]:
					if shore_wet[j] != me or j == i:
						if shore_dist[j] > 1:
							shore_dist[j] = 1
							buckets[1].append(j)
	var visited := PackedInt32Array()
	for b in range(1, buckets.size()):
		for i: int in buckets[b]:
			if shore_dist[i] != b:
				continue
			visited.append(i)
			var me := shore_wet[i]
			var cap := cap_sea if me == 1 else cap_land
			var x := i % w
			var y := i / w
			for d: Vector3i in STEPS8:
				var nx := x + d.x
				var ny := y + d.y
				if nx < 0 or ny < 0 or nx >= w or ny >= h:
					continue
				var j := ny * w + nx
				var nd := b + d.z
				if shore_wet[j] == me and nd < shore_dist[j] and nd <= cap:
					shore_dist[j] = nd
					buckets[nd].append(j)
	var span := SHORE_SEA + SHORE_LAND
	for i in visited:
		var x := i % w
		var y := i / w
		var s := float(shore_dist[i]) * 0.5 * (1.0 if shore_wet[i] == 1 else -1.0)
		data[i * 4] = int(clampf((s + SHORE_LAND) / span, 0.0, 1.0) * 255.0 + 0.5)
		# openness: the cells' shares, bilinear, each cell averaged with its eight neighbours (past the edge: sea)
		var fx := (float(x) + 0.5) / SHORE_CELL - 0.5
		var fy := (float(y) + 0.5) / SHORE_CELL - 0.5
		var x0 := int(floor(fx))
		var y0 := int(floor(fy))
		var o := 0.0
		for k in 4:
			var cxk := x0 + (k & 1)
			var cyk := y0 + (k >> 1)
			var wk := (fx - x0 if (k & 1) == 1 else 1.0 - (fx - x0)) * (fy - y0 if k >= 2 else 1.0 - (fy - y0))
			var sum := 0.0
			for dy in range(-1, 2):
				for dx in range(-1, 2):
					var ax := cxk + dx
					var ay := cyk + dy
					sum += cells[ay * cw + ax] if ax >= 0 and ay >= 0 and ax < cw and ay < ch else 1.0
			o += wk * sum / 9.0
		data[i * 4 + 1] = int(clampf(o, 0.0, 1.0) * 255.0 + 0.5)
	# T100: water under a high shore no face shows (the island's back, map "shore_steep" rects): deep from its edge,
	# no shallows and no foam, as under a cliff
	for r: Rect2i in game.map_def.get("shore_steep", []):
		for y in range(maxi(r.position.y - STEEP_FADE, 0), mini(r.end.y + STEEP_FADE, h)):
			for x in range(maxi(r.position.x - STEEP_FADE, 0), mini(r.end.x + STEEP_FADE, w)):
				var i := y * w + x
				if shore_wet[i] == 1:      # T188: rising to the depth round it over a few ragged tiles (ruled, the deep read as a square shadow on the sea)
					var out := Vector2(maxi(maxi(r.position.x - x, x - r.end.x + 1), 0), maxi(maxi(r.position.y - y, y - r.end.y + 1), 0)).length()
					var k := 1.0 - smoothstep(0.0, float(STEEP_FADE), out * lerpf(0.75, 1.6, game.patch_noise(Vector2i(x, y), 3.0)))
					if out > 0.0:
						k *= smoothstep(1.0, 4.0, shore_dist[i] * 0.5)      # a shore outside the rect keeps its shallows and its foam
					data[i * 4] = maxi(data[i * 4], int(lerpf(data[i * 4], 255.0, k)))
	# T180: a reach dug deeper than its width says (the map's "deeps"), its bed dark from a tile out
	for s: Array in game.map_def.get("deeps", []):
		var r: Rect2i = (s[0] as Rect2i).intersection(Rect2i(0, 0, w, h))
		for y in range(r.position.y, r.end.y):
			for x in range(r.position.x, r.end.x):
				var i := y * w + x
				if shore_wet[i] == 1:
					var more: float = float(s[1]) * clampf(mini(y - r.position.y, r.end.y - 1 - y) / 3.0, 0.0, 1.0) * clampf(shore_dist[i] * 0.5 - 0.5, 0.2, 1.0)
					data[i * 4] = mini(255, data[i * 4] + int(more / span * 255.0))
	find_fresh(visited)
	if not shore_fresh.is_empty():
		for i in n:
			if shore_fresh[i] > 0:
				data[i * 4 + 2] = shore_fresh[i]
				data[i * 4 + 3] = int(still_at(Vector2i(i % w, i / w)) * 255.0 + 0.5)
	return ImageTexture.create_from_image(Image.create_from_data(w, h, false, Image.FORMAT_RGBA8, data))


# T177: shore_fresh, on a map with "river_flow" (without one every water keeps the sea's look). The sea is the water that
# reaches the map's edge without going up a river; the rest is fresh, coming up to it over four tiles at a mouth. Land takes
# after the water it is nearest (near: build_shore's tiles, nearest the line first).
func find_fresh(near: PackedInt32Array) -> void:
	if flow_img == null:
		return
	var w: int = game.map_w
	var h: int = game.map_h
	shore_fresh = shore_wet.duplicate()
	for i in w * h:
		if shore_fresh[i] == 1:
			shore_fresh[i] = 255
	var line: Array[int] = []
	for x in w:
		line.append_array([x, (h - 1) * w + x])
	for y in h:
		line.append_array([y * w, y * w + w - 1])
	var front: Array[int] = []
	for i in line:
		if shore_fresh[i] == 255:
			shore_fresh[i] = 0
			front.append(i)
	var mouth: Array[int] = []
	while not front.is_empty():
		var i: int = front.pop_back()
		for d: Vector2i in [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1)]:
			var x := i % w + d.x
			var y := i / w + d.y
			if x < 0 or y < 0 or x >= w or y >= h or shore_fresh[y * w + x] != 255:
				continue
			if flow_img.get_pixel(x, y).r > 0.03:
				mouth.append(y * w + x)
			else:
				shore_fresh[y * w + x] = 0
				front.append(y * w + x)
	for k in 3:
		var on: Array[int] = []
		for i in mouth:
			if shore_fresh[i] != 255:
				continue
			shore_fresh[i] = 64 * (k + 1)
			for d: Vector2i in [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1)]:
				var x := i % w + d.x
				var y := i / w + d.y
				if x >= 0 and y >= 0 and x < w and y < h and shore_fresh[y * w + x] == 255:
					on.append(y * w + x)
		mouth = on
	for i in near:
		if shore_wet[i] == 1:
			continue
		var top := 0
		for d: Vector3i in STEPS8:
			var x := i % w + d.x
			var y := i / w + d.y
			if x >= 0 and y >= 0 and x < w and y < h and (shore_wet[y * w + x] == 1 or shore_dist[y * w + x] < shore_dist[i]):
				top = maxi(top, shore_fresh[y * w + x])
		shore_fresh[i] = top


# A 2D triangle-list mesh; colors may be empty.
func make_mesh(verts: PackedVector2Array, cols: PackedColorArray, uvs: PackedVector2Array) -> ArrayMesh:
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = verts
	arrays[Mesh.ARRAY_TEX_UV] = uvs
	if not cols.is_empty():
		arrays[Mesh.ARRAY_COLOR] = cols
	var m := ArrayMesh.new()
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	return m


# The map-wide ground passes: splat weights and water. The ground and decal chunks
# themselves are built with their sector (build_sector).
func build_chunks() -> void:
	build_splat()
	build_water()


# Ground for one chunk: see ground_row (ground.gdshader does the blending).
func draw_ground(ci: CanvasItem, _rect: Rect2i) -> void:
	for m: ArrayMesh in (ci as Chunk).meshes:
		ci.draw_mesh(m, null)   # no texture: COLOR is just the vertex colour, the shader does the rest


# ground.gdshader blends all of a map's ground types in one pass; the map's
# "splat" entry tunes it. Builds the per-tile weight textures and the shared material.
func build_splat() -> void:
	game.splat_mat = null
	var cfg: Dictionary = game.map_def.get("splat", {})
	if game.ground_names.is_empty():
		return
	if game.ground_names.size() > SPLAT_MAX:
		push_error("%s has %d ground types; ground.gdshader blends at most %d" % [game.map_id, game.ground_names.size(), SPLAT_MAX])
		return
	var m: int = past.get("m", 0)
	var ws := Vector2i(game.map_w + 2 * m, game.map_h + m)
	if not keeping.has("weights"):      # T200
		keeping["weights"] = splat_weights(m, ws)
	var made: Array = keeping["weights"]
	game.splat_mat = ShaderMaterial.new()
	game.splat_mat.shader = GroundShader
	game.splat_mat.set_shader_parameter("weights0", made[0])
	game.splat_mat.set_shader_parameter("weights1", made[1])
	game.splat_mat.set_shader_parameter("weights2", made[2])
	game.splat_mat.set_shader_parameter("noise", load("res://tiles/noise.png"))
	game.splat_mat.set_shader_parameter("map_size", Vector2(game.map_w, game.map_h))
	game.splat_mat.set_shader_parameter("weights_at", Vector2(m, m))
	game.splat_mat.set_shader_parameter("weights_size", Vector2(ws))
	game.splat_mat.set_shader_parameter("past", float(m))
	game.splat_mat.set_shader_parameter("heights", made[3])
	game.splat_mat.set_shader_parameter("codes_on", 1.0)
	if game.elev != null:      # T176: the heights, a byte a tile, for the dark at a step's foot and the worn turf on its lip
		game.splat_mat.set_shader_parameter("heights_on", 1.0)
	var hi: Dictionary = game.map_def.get("high", {})      # ... and, where the map says, the colour of high ground
	if game.elev != null and not hi.is_empty():
		game.splat_mat.set_shader_parameter("high_from", float(hi["from"]))
		game.splat_mat.set_shader_parameter("high_full", float(hi["full"]))
		game.splat_mat.set_shader_parameter("bare_layer", game.ground_names.find(hi.get("bare", "")))
	var relief: Dictionary = cfg.get("relief", {})
	var rigid: Array = cfg.get("rigid", [])
	var info := PackedVector4Array()
	for i in SPLAT_MAX:
		var gname: String = game.ground_names[i] if i < game.ground_names.size() else ""
		info.append(Vector4(game.ground_spans[i] if gname != "" else 1.0, float(relief.get(gname, 0.3)),
			1.0 if gname in rigid else 0.0, 1.0 if gname == "water" else 0.0))
	# T151: a map's bake (tools/gen_baked.gd: VRAM-compressed, an eighth of RGBA8) when it holds these grounds
	var grounds: TextureLayered = null     # an imported bake is a CompressedTexture2DArray, not a Texture2DArray
	var bk: Dictionary = Baked.GROUNDS.get(game.map_id, {})
	if not baking and PackedStringArray(bk.get("names", [])) == PackedStringArray(game.ground_names) and ResourceLoader.exists(bk.get("path", "")):
		grounds = load(bk["path"]) as TextureLayered
	if grounds == null:
		var array := Texture2DArray.new()
		array.create_from_images(splat_layers())
		grounds = array
	game.splat_mat.set_shader_parameter("grounds", grounds)
	game.splat_mat.set_shader_parameter("mat_info", info)
	game.splat_mat.set_shader_parameter("face_layer", game.ground_names.find("rock_side"))   # T161: the skirts' photo
	var loose := [Vector4.ZERO, Vector4.ZERO, Vector4.ZERO]      # T188
	for gname in cfg.get("loose", []) + (["water"] if cfg.has("loose") else []):      # (the shore's line is drawn before the grounds are weighed)
		var i := game.ground_names.find(gname)
		if i >= 0:
			loose[i / 4][i % 4] = 1.0
	game.splat_mat.set_shader_parameter("loose_lo", loose[0])
	game.splat_mat.set_shader_parameter("loose_hi", loose[1])
	game.splat_mat.set_shader_parameter("loose_xt", loose[2])
	for k in ["warp", "warp_large", "large_span", "warp_mid", "loose_mix", "tuft", "softness", "patch_strength", "antitile", "edge_grime", "wall_shadow", "shore_calm", "shore_warp"]:
		if cfg.has(k):
			game.splat_mat.set_shader_parameter(k, float(cfg[k]))


# The weight textures, a texel a tile (m: the tiles past the edge, ws: the size with them), and the heights as a picture if any.
func splat_weights(m: int, ws: Vector2i) -> Array:
	var imgs := []
	for _k in 3:
		imgs.append(Image.create(ws.x, ws.y, false, Image.FORMAT_RGBA8))
	for y in game.map_h:
		for x in game.map_w:
			var g := game.ground[y * game.map_w + x]
			if g >= 0:
				var c := Color(0, 0, 0, 0)
				c[g % 4] = 1.0
				(imgs[g / 4] as Image).set_pixel(x + m, y + m, c)
	for t: Vector2i in past_ground:      # T175
		var c := Color(0, 0, 0, 0)
		c[past_ground[t] % 4] = 1.0
		(imgs[past_ground[t] / 4] as Image).set_pixel(t.x + m, t.y + m, c)
	smooth_weights(imgs, m)
	var out := []
	for img: Image in imgs:
		out.append(ImageTexture.create_from_image(img))
	out.append(ImageTexture.create_from_image(splat_codes(imgs, ws)))
	return out


# 2027-01-02: what ground.gdshader asks of a tile before it blends anything, in G beside the heights (R; 0 on a flat map): bits 0-3: the one
# ground (+ 1) in this tile and its next ones in x and y, 32: one of them thinner than whole or bare, 64: the same ground, whole, in every
# tile within reach: further than a border can wander (warp + warp_large + warp_mid: 2.3 tiles in Saltmere) from anywhere in the tile (0.5),
# with the tile the texture blends over (1).
func splat_codes(imgs: Array, ws: Vector2i) -> Image:
	var w := ws.x
	var size := w * ws.y
	var a := (imgs[0] as Image).get_data().to_int32_array()
	var b := (imgs[1] as Image).get_data().to_int32_array()
	var c := (imgs[2] as Image).get_data().to_int32_array()
	var whole := [{}, {}, {}]      # a texel's four bytes -> its ground + 1, where that is all there is
	for k in 3:
		for j in 4:
			whole[k][PackedByteArray([255 if j == 0 else 0, 255 if j == 1 else 0, 255 if j == 2 else 0, 255 if j == 3 else 0]).decode_u32(0)] = k * 4 + j + 1
	var what := PackedByteArray()      # 0 bare, 1-12 one ground, + 32 thinner than whole, 15 several
	what.resize(size)
	var some := [a, b, c]
	for i in size:
		var k := 0 if a[i] != 0 else (1 if b[i] != 0 else 2)
		var v: int = (some[k] as PackedInt32Array)[i] & 0xFFFFFFFF
		if v == 0:
			continue
		if (k == 0 and (b[i] != 0 or c[i] != 0)) or (k == 1 and c[i] != 0):
			what[i] = 15
			continue
		var g: int = whole[k].get(v, 0)
		if g == 0:
			g = 15
			for j in 4:
				if v & ~(255 << (8 * j)) == 0:
					g = (k * 4 + j + 1) | 32
		what[i] = g
	var bytes := PackedByteArray()
	bytes.resize(size * 2)
	if game.elev != null:
		var pic: Image = game.elev.picture()
		pic.crop(ws.x, ws.y)      # (a test's map may be bigger than the heights it borrows)
		var hs := pic.get_data()
		for i in size:
			bytes[i * 2] = hs[i]
	var square := PackedInt32Array()      # the side of the biggest square of one whole ground that ends at a tile
	square.resize(size)
	var cfg: Dictionary = game.map_def.get("splat", {})
	var reach := floori(1.5 + float(cfg.get("warp", 0.4)) + float(cfg.get("warp_large", 0.0)) + float(cfg.get("warp_mid", 0.0)))
	if "water" in game.ground_names:
		reach = maxi(reach, 3)      # (a bank and a beach's wet band: 2.5 tiles)
	var span := reach * 2 + 1
	for y in range(1, ws.y):
		for x in range(1, w):
			var i := y * w + x
			var g := what[i]
			var l := what[i - 1]
			var u := what[i - w]
			var d := what[i - w - 1]
			if g == l and g == u and g == d:      # most of a map
				if g == 0 or g == 15:
					continue
				if g > 32:
					bytes[(i - w - 1) * 2 + 1] |= g
					continue
				bytes[(i - w - 1) * 2 + 1] |= g
				var s := mini(mini(square[i - 1], square[i - w]), square[i - w - 1]) + 1
				square[i] = maxi(s, 2)
				if square[i] >= span:
					bytes[(i - reach * (w + 1)) * 2 + 1] |= 64
				continue
			var one := 0
			for v: int in [g, l, u, d]:
				if v == 0:
					continue
				if one == 0:
					one = v & 15
				elif one != v & 15:
					one = 15
			if one != 15 and one != 0:
				bytes[(i - w - 1) * 2 + 1] |= one | 32
	return Image.create_from_data(w, ws.y, false, Image.FORMAT_RG8, bytes)


# T188: where two loose grounds ("splat" "loose") meet, each tile takes a share of its eight neighbours', so the border runs smooth
# through the map's steps and corners (a ruled row or a square corner showed the grid through any wander). A tile beside
# water, paving, planks or a block keeps its own.
func smooth_weights(imgs: Array, m: int) -> void:
	var soft := PackedByteArray()
	soft.resize(256)
	for gname in game.map_def.get("splat", {}).get("loose", []):
		var i := game.ground_names.find(gname)
		if i >= 0:
			soft[i] = 1
	if soft.count(1) == 0:
		return
	var w := game.map_w
	var gr := game.ground
	for y in range(1, game.map_h - 1):
		for x in range(1, w - 1):
			var i := y * w + x
			var g := gr[i]
			if g < 0 or soft[g] == 0:
				continue
			var a := gr[i - w - 1]
			var b := gr[i - w]
			var c := gr[i - w + 1]
			var d := gr[i - 1]
			var e := gr[i + 1]
			var f := gr[i + w - 1]
			var h := gr[i + w]
			var k := gr[i + w + 1]
			if a == g and b == g and c == g and d == g and e == g and f == g and h == g and k == g:
				continue
			if mini(mini(mini(a, b), mini(c, d)), mini(mini(e, f), mini(h, k))) < 0 \
					or soft[a] + soft[b] + soft[c] + soft[d] + soft[e] + soft[f] + soft[h] + soft[k] < 8:
				continue
			var sum := [Color(0, 0, 0, 0), Color(0, 0, 0, 0), Color(0, 0, 0, 0)]
			for s: Array in [[g, 0.25], [b, 0.125], [d, 0.125], [e, 0.125], [h, 0.125], [a, 0.0625], [c, 0.0625], [f, 0.0625], [k, 0.0625]]:
				sum[s[0] / 4][s[0] % 4] += s[1]
			for n in 3:
				(imgs[n] as Image).set_pixel(x + m, y + m, sum[n])


# One Texture2DArray holds every ground (phone browsers' WebGL ran out of
# samplers with one sampler2D per ground): RGBA8, 384 px, mipmapped. Water
# and unused slots repeat layer 0 and are never sampled. T151: also what gen_baked.gd bakes.
func splat_layers() -> Array[Image]:
	var layers: Array[Image] = []
	for i in SPLAT_MAX:
		var gname: String = game.ground_names[i] if i < game.ground_names.size() else ""
		var img: Image = null
		if gname != "" and gname != "water":
			var t := game.ttex(gname)
			if t != null:
				img = src_image(t)
		if img != null and not img.is_compressed():
			img = img.duplicate()
			img.clear_mipmaps()
			img.convert(Image.FORMAT_RGBA8)
			img.resize(GROUND_LAYER_PX, GROUND_LAYER_PX, Image.INTERPOLATE_LANCZOS)
			img.generate_mipmaps()
		else:
			img = null
		if i < game.ground_names.size():    # T132: no layers past the map's grounds (never sampled: weight 0)
			layers.append(img)
	var fallback: Image = null
	for img in layers:
		if img != null:
			fallback = img
			break
	if fallback == null:
		fallback = Image.create(GROUND_LAYER_PX, GROUND_LAYER_PX, true, Image.FORMAT_RGBA8)
	for i in layers.size():
		if layers[i] == null:
			layers[i] = fallback
	return layers


# True for water tiles out of reach of any shore (the ground pass can skip them).
func open_water(t: Vector2i) -> bool:
	var water := game.ground_names.find("water")
	for dy in range(-1, 2):
		for dx in range(-1, 2):
			var n := land_at(t + Vector2i(dx, dy))
			if n >= 0 and n != water:
				return false
	return true


# Splat ground for one chunk: a single mesh of tile diamonds whose UV is the grid
# position; ground.gdshader works out what to draw at each pixel.
# Some of a sector's tiles, added to made (chunk_steps). "corners": each corner's light and lift, shared by the four tiles round it
# (worked out four times over it was the longest part of a new sector).
func ground_row(rect: Rect2i, made: Dictionary) -> void:
	var water := game.ground_names.find("water")
	var verts := PackedVector2Array()
	var uvs := PackedVector2Array()
	var shades := PackedColorArray()
	var skirts: Array = made["skirts"]
	var corners: Dictionary = made["corners"]
	for y in range(rect.position.y, rect.end.y):
		for x in range(rect.position.x, rect.end.x):
			var t := Vector2i(x, y)
			var g := land_at(t)
			if g < 0 or (g == water and open_water(t)):
				continue
			var pts := game.diamond(game.grid_to_screen(Vector2(t)))
			var gc := ground_corners(t)
			if game.elev != null:      # each corner at its own height, shaded by its slope (elevation.gd)
				var c0: float = game.elev.over(Vector2(t))      # (what grid_to_screen lifted it by: the ground stays under a deck)
				if scarp_near.has(t):      # T174: beside a cliff's edge, cut there
					var cut := []
					for k in 4:
						cut.append(game.elev.cut_corner(t, gc[k]))
					for k in [0, 1, 2, 0, 2, 3]:
						verts.append(pts[k] + Vector2(0, c0 - cut[k][0]))
						uvs.append(gc[k])
						shades.append(cut[k][1])
					skirt_cut(t, gc, cut, skirts)
					continue
				var lit := []
				for k in 4:
					if not corners.has(gc[k]):
						corners[gc[k]] = [game.elev.shade(gc[k]), game.elev.lift(gc[k])]
					lit.append(corners[gc[k]])
				for k in [0, 1, 2, 0, 2, 3]:
					verts.append(pts[k] + Vector2(0, c0 - lit[k][1]))
					uvs.append(gc[k])
					shades.append(lit[k][0])
				skirt(t, gc, skirts)
				continue
			var fl := floor_of(t)
			if fl != WHOLE:
				for k in 4:
					gc[k] = Vector2(t) + fl.get_center() + (CORNER[k] as Vector2) * fl.size
					pts[k] = game.grid_to_screen(gc[k])
			for k in [0, 1, 2, 0, 2, 3]:
				verts.append(pts[k])
				uvs.append(gc[k])
	# (no "as" here: it hands over a copy, and the ground stays empty)
	made["verts"].append_array(verts)
	made["uvs"].append_array(uvs)
	made["shades"].append_array(shades)


func ground_mesh(made: Dictionary) -> ArrayMesh:
	var verts: PackedVector2Array = made["verts"]
	var uvs: PackedVector2Array = made["uvs"]
	if verts.is_empty():
		return null
	var white: PackedColorArray = made["shades"]
	if white.is_empty():
		white.resize(verts.size())
		white.fill(Color(1, 1, 1, 0))    # (alpha 0: no face, ground.gdshader's T161)
	for v: Array in made["skirts"]:            # after the tiles: a skirt is nearer the camera than the ground behind its edge
		verts.append(v[0])
		uvs.append(v[1])
		white.append(v[2])
	return make_mesh(verts, white, uvs)


# T161: where a raised tile's near edge (+x or +y) meets no ground (the map's edge, a block), a skirt from the edge
# down to the plane (0 m past the map's edge) or to the height of the tile beyond (a block's, which stands on its pad:
# to 0 m it would hang over the ground past the block), drawn by ground.gdshader as an upright face of rock_side.
# Appends [vertex, uv, colour] for each of its triangles' corners to skirts.
func skirt(t: Vector2i, gc: PackedVector2Array, skirts: Array) -> void:
	for side in 2:
		var n := t + (Vector2i(1, 0) if side == 0 else Vector2i(0, 1))
		var inside: bool = n.x < game.map_w and n.y < game.map_h
		if land_at(n) >= 0 or (not inside and not past.is_empty()):      # (T175: past the band's own end it is dark)
			continue
		var a: Vector2 = gc[1] if side == 0 else gc[2]      # the edge's two corners
		var b: Vector2 = gc[2] if side == 0 else gc[3]
		var lo: float = game.elev.lift(Vector2(n)) if inside else 0.0
		if inside and game.map_def.get("blocks", {}).has((game.map_def["rows"][n.y] as String)[n.x]):
			lo = piece_lift(Rect2i(n, Vector2i.ONE))
		var la: float = game.elev.lift(a)
		var lb: float = game.elev.lift(b)
		if maxf(la, lb) - lo < 0.5:
			continue
		var col: Color = game.elev.face_shade(Vector2(n - t))
		var fa: Vector2 = game.grid_to_screen(a) + Vector2(0, la)     # the flat plane's screen points
		var fb: Vector2 = game.grid_to_screen(b) + Vector2(0, lb)
		var q := [fa - Vector2(0, la), fb - Vector2(0, lb), fb - Vector2(0, minf(lo, lb)), fa - Vector2(0, minf(lo, la))]
		var qg := [a, b, b, a]
		for k in [0, 1, 2, 0, 2, 3]:
			skirts.append([q[k], qg[k], col])


# T174: the upright face between a tile at a cliff's edge and the one below it (its piece's picture stands before it; this
# fills what the picture's ragged edges leave open).
func skirt_cut(t: Vector2i, gc: PackedVector2Array, cut: Array, skirts: Array) -> void:
	for side in 2:
		var n := t + (Vector2i(1, 0) if side == 0 else Vector2i(0, 1))
		if (n.x >= game.map_w or n.y >= game.map_h) and land_at(n) < 0:
			continue
		var ks := [1, 2] if side == 0 else [2, 3]
		var col: Color = game.elev.face_shade(Vector2(n - t))
		var top := []
		var foot := []
		var gap := 0.0
		for k: int in ks:
			gap = maxf(gap, cut[k][0] - game.elev.cut_corner(n, gc[k])[0])
			var flat: Vector2 = game.grid_to_screen(gc[k]) + Vector2(0, game.elev.over(gc[k]))
			top.append(flat - Vector2(0, cut[k][0]))
			foot.append(flat - Vector2(0, game.elev.cut_corner(n, gc[k])[0]))
		if gap < 1.0:
			continue
		var q := [top[0], top[1], foot[1], foot[0]]
		var qg := [gc[ks[0]], gc[ks[1]], gc[ks[1]], gc[ks[0]]]
		for k in [0, 1, 2, 0, 2, 3]:
			skirts.append([q[k], qg[k], col])


# One part of a chunk's decals gets its light: as the ground it lies on (T176), and fading out past the map's edge (T175).
func light_decals(list: Array, part: int, parts: int) -> void:
	for i in range(list.size() * part / parts, list.size() * (part + 1) / parts):
		var d: Dictionary = list[i]
		var k := 1.0 if past.is_empty() else past_fade(Vector2(d["tile"]))
		if game.elev != null:
			k *= game.elev.light_at(d["tile"])
		d["lit"] = k


# Decals for one chunk, in their own layer so neighbouring chunks' ground never covers them.
func draw_decals(ci: CanvasItem, _rect: Rect2i, list: Array) -> void:
	for d: Dictionary in list:
		var c: Vector2 = game.grid_to_screen(Vector2(d["tile"])) + d["off"]
		var src: Rect2 = game.theme["region"][d["tex"]]
		var size: Vector2 = src.size * float(d.get("size", 1.0))      # T176: no two tufts on the tops alike
		var dest := Rect2(c - size * 0.5, size)
		if d.has("anchor"):
			dest = Rect2(c - (d["anchor"] as Vector2) * float(d.get("size", 1.0)), size)
		elif d["flip"]:   # a negative width mirrors it
			dest = Rect2(c.x + size.x * 0.5, c.y - size.y * 0.5, -size.x, size.y)
		var k: float = d.get("lit", 1.0)      # (light_decals)
		ci.draw_texture_rect_region(game.theme["atlas"], dest, src, Color(k, k, k) * (d.get("stain", Color.WHITE) as Color))
