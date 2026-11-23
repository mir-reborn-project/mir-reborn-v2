extends RefCounted
# The map code, split out of main.gd (T59): loading a map and everything it builds on
# tiles (ground, blocks, props, buildings, doors, water, decals). Map state stays on
# main (`game.wall_nodes`, `game.props_by_tile`, ...) so tests that read it keep working.

const Main := preload("res://main.gd")

var game: Main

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
const Interiors := preload("res://data/interiors.gd")
const Maps := preload("res://data/maps.gd")
const Props := preload("res://data/props.gd")
const SIDE_SPAN := 4.0      # wall_side.png covers 4 tiles along a wall run
const SPLAT_MAX := 8
const TILE_H := 64
const TILE_W := 96
const TOP_SPAN := 4.0       # wall_top.png covers 4x4 tiles
const WALL_ALT_CHANCE := 0.3  # share of wall blocks using wall_side_1.png
const WaterShader := preload("res://water.gdshader")

# One raised isometric block, y-sorted with the actors so it hides what is behind it.
class WallBlock extends Node2D:
	var tile := Vector2i.ZERO
	var h := 44.0
	var top_tex: Texture2D
	var left_tex: Texture2D       # face looking down-left (+y)
	var right_tex: Texture2D      # face looking down-right (+x)
	var left_local := false       # true: texture fits this one face (a door), not the wall run
	var right_local := false
	var tint := Color.WHITE

	func _draw() -> void:
		var hw := TILE_W * 0.5
		var hh := TILE_H * 0.5
		var up := Vector2(0, -h)
		var n := Vector2(0, -hh)
		var e := Vector2(hw, 0)
		var s := Vector2(0, hh)
		var w := Vector2(-hw, 0)
		var x := float(tile.x)
		var y := float(tile.y)
		var one := PackedVector2Array([Vector2(0, 0), Vector2(1, 0), Vector2(1, 1), Vector2(0, 1)])
		# Side UVs follow the wall run, so bricks continue from block to block.
		var lu := one if left_local else PackedVector2Array([
			Vector2(x / SIDE_SPAN, 0), Vector2((x + 1) / SIDE_SPAN, 0),
			Vector2((x + 1) / SIDE_SPAN, 1), Vector2(x / SIDE_SPAN, 1)])
		var ru := one if right_local else PackedVector2Array([
			Vector2(-y / SIDE_SPAN, 0), Vector2((1 - y) / SIDE_SPAN, 0),
			Vector2((1 - y) / SIDE_SPAN, 1), Vector2(-y / SIDE_SPAN, 1)])
		var tu := PackedVector2Array([
			Vector2(x - 0.5, y - 0.5) / TOP_SPAN, Vector2(x + 0.5, y - 0.5) / TOP_SPAN,
			Vector2(x + 0.5, y + 0.5) / TOP_SPAN, Vector2(x - 0.5, y + 0.5) / TOP_SPAN])
		draw_polygon(PackedVector2Array([w + up, s + up, s, w]), PackedColorArray([tint * Color(0.82, 0.82, 0.82)]), lu, left_tex)
		draw_polygon(PackedVector2Array([s + up, e + up, e, s]), PackedColorArray([tint * Color(0.6, 0.6, 0.6)]), ru, right_tex)
		var top := PackedVector2Array([n + up, e + up, s + up, w + up])
		draw_polygon(top, PackedColorArray([tint]), tu, top_tex)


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
	var meshes: Array = []   # keeps the ground meshes alive while Godot draws them

	func _draw() -> void:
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
	game.theme = {"dir": dir, "id": theme_id, "tex": {}, "decals": {}, "glows": [], "props": {}, "avg": {}, "stem": {}, "shadow": {}}
	var files := Array(ResourceLoader.list_directory(dir))
	files.sort()
	for f: String in files:
		if not f.ends_with(".png"):
			continue
		var stem := f.get_basename()
		if f.begins_with("glow_"):
			game.theme["glows"].append(load(dir + f))
		elif f.begins_with("decal_") or f.begins_with("prop_"):
			var group: String = "decals" if f.begins_with("decal_") else "props"
			var kind := stem.substr(stem.find("_") + 1)
			kind = kind.substr(0, kind.rfind("_"))
			if not game.theme[group].has(kind):
				game.theme[group][kind] = []
			var tex: Texture2D = load(dir + f)
			game.theme[group][kind].append(tex)
			game.theme["stem"][tex] = stem
			if group == "props":     # its ground shadow, rendered with it (tools/render_props3d.py)
				var sh := game.try_tex(dir + "shadow_" + stem.substr(5) + ".png")
				if sh != null:
					game.theme["shadow"][tex] = sh
	build_decal_atlas()


# Packs all decal and glow images into one texture, so they draw in a few batches
# instead of one draw call each. theme["region"][texture] = where it sits in the atlas.
func build_decal_atlas() -> void:
	var texs: Array = game.theme["glows"].duplicate()
	for kind in game.theme["decals"]:
		texs.append_array(game.theme["decals"][kind])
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
	var img := Image.create(ATLAS_W, y + row_h, false, Image.FORMAT_RGBA8)
	for k in texs.size():
		var t: Texture2D = texs[k]
		var src := t.get_image()
		if src.is_compressed():
			src.decompress()
		src.convert(Image.FORMAT_RGBA8)
		img.blit_rect(src, Rect2i(Vector2i.ZERO, src.get_size()), places[k])
		game.theme["region"][t] = Rect2(Vector2(places[k]), src.get_size())
	game.theme["atlas"] = ImageTexture.create_from_image(img)


func load_map(id: String, at) -> void:   # at: a marker char, or the Vector2i tile to stand on
	for m: Dictionary in game.monsters:
		(m["spr"] as Node).queue_free()
	game.monsters.clear()
	for n: Dictionary in game.npcs:
		(n["spr"] as Node).queue_free()
	game.npcs.clear()
	if game.chat_ui != null:
		game.chat_ui.clear_bubbles()
	for w: Node in game.wall_nodes:
		w.queue_free()
	game.wall_nodes.clear()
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
	if game.shop_ui != null:
		game.shop_ui.visible = false
		game.talent_ui.close()
		game.quest_ui.close()

	game.map_id = id
	game.quest_event("reach", id)
	game.map_def = Maps.MAPS[id] if Maps.MAPS.has(id) else (Gyms.GYMS[id] if Gyms.GYMS.has(id) else Interiors.build(id))
	var sun_def: Dictionary = game.map_def.get("sun", {})
	game.sun = Props.SUN if game.map_def.has("sun") else Vector2.ZERO
	game.shadow_root.visible = game.sun != Vector2.ZERO
	var shade: Color = sun_def.get("colour", Color.BLACK)
	game.shadow_root.self_modulate = Color(1, 1, 1, float(sun_def.get("alpha", 0.5)))
	game.shadow_root.modulate = Color.WHITE
	game.shadow_tint = shade
	game.tex_cache.clear()   # sheets not used on the new map get freed
	load_theme(game.map_def.get("theme", id))
	game.decals.clear()
	game.glows.clear()
	game.water_tiles.clear()
	var rng := RandomNumberGenerator.new()
	rng.seed = hash(id)  # same clutter every visit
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
	var chars: Array[String] = []
	var inherit: Array[Vector2i] = []   # walkable markers and props take their neighbours' ground
	game.floor_tiles.clear()
	game.torches.clear()
	game.rebuild_map_lights()
	for fire: Dictionary in game.map_fire_defs():
		add_fire_glow(fire)
	game.lamps.clear()
	game.door_lamps.clear()
	game.lamp_glows.clear()
	var lighthouse_tiles: Array[Vector2i] = []
	var door_tiles := {}
	var block_tiles: Array[Vector2i] = []
	var prop_tiles: Array[Vector2i] = []
	game.markers.clear()
	game.portals.clear()
	game.cleared = false
	for y in game.map_h:
		var row: String = rows[y]
		for x in game.map_w:
			var ch := row[x] if x < row.length() else " "
			chars.append(ch)
			var t := Vector2i(x, y)
			if ch == " ":
				game.astar.set_point_solid(t, true)
			elif bdefs.has(ch):
				game.astar.set_point_solid(t, true)
				block_tiles.append(t)
				if game.map_def.get("buildings", {}).get(ch, "") == "lighthouse":
					lighthouse_tiles.append(t)
				if game.map_def.get("buildings", {}).has(ch):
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
			elif propdefs.has(ch):
				game.astar.set_point_solid(t, true)
				prop_tiles.append(t)
				inherit.append(t)
				if str(propdefs[ch]) == "lamppost":
					var foot := game.grid_to_screen(Vector2(t))
					game.lamps.append(foot + Vector2(0, -DayNight.LAMP_FOOT_LIFT))
					var glow := DayNight.build_glow(foot)
					game.actors.add_child(glow)
					game.wall_nodes.append(glow)
					game.lamp_glows.append(glow)
			else:
				game.floor_tiles.append(t)
				inherit.append(t)
				if ch != "." and ch != "*":
					game.markers[ch] = t

	if not lighthouse_tiles.is_empty():
		var lc := Vector2.ZERO
		for t: Vector2i in lighthouse_tiles:
			lc += Vector2(t)
		game.lamps.append(game.grid_to_screen(lc / lighthouse_tiles.size()) + Vector2(0, -260))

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

	# Pass 3: things standing on tiles.
	var decal_defs: Dictionary = game.map_def.get("decals", {})
	var glow_chance: float = game.map_def.get("glow_chance", 0.0)
	for t in game.floor_tiles:
		var ch: String = chars[t.y * game.map_w + t.x]
		var gname := ground_name(t)
		var roll := rng.randf()
		if pdefs.has(ch):
			var p: Dictionary = (pdefs[ch] as Dictionary).duplicate()
			p["tile"] = t
			game.portals.append(p)
			continue
		if (ch == "*" or roll < glow_chance) and not game.theme["glows"].is_empty():
			game.glows.append({"tile": t, "tex": game.pick(game.theme["glows"], rng), "phase": rng.randf() * TAU, "vent": ch == "*"})
		elif decal_defs.has(gname) and roll >= glow_chance:
			# share = decals per tile on average: 1.4 -> one, plus a second 40% of the time.
			# An optional third value clumps them: thick patches with bare ground between.
			var dd: Array = decal_defs[gname]
			var share := float(dd[1])
			if dd.size() > 2:
				share *= lerpf(1.0, 2.4 * smoothstep(0.38, 0.72, game.patch_noise(t, 5.0)), float(dd[2]))
			var n := int(share) + (1 if rng.randf() < share - int(share) else 0)
			var spread := 1.0 if n <= 1 else 2.2
			for i in n:
				var kind: String = game.pick(dd[0], rng)
				if game.theme["decals"].has(kind):
					var dtex: Texture2D = game.pick(game.theme["decals"][kind], rng)
					var d := {"tile": t, "tex": dtex,
						"off": Vector2(rng.randf_range(-12, 12), rng.randf_range(-6, 6)) * spread,
						"flip": rng.randf() < 0.5}
					var da = game.sprite_anchor(dtex)
					if da != null:       # a 3D render with its shadow baked in: exact spot, never mirrored
						d["anchor"] = da
						d["flip"] = false
					game.decals.append(d)
		if ch == "d":
			door_tiles[t] = true
		if spawns.has(ch):
			game.spawn_monster(spawns[ch], t)
		if npcdefs.has(ch):
			game.spawn_npc(npcdefs[ch], t, rng)
			if game.map_def.get("crowds", false) and npcdefs[ch] in Chatter.GROUP_KINDS:
				game.spawn_group(npcdefs[ch], t)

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
			game.decals.append({"tile": ft, "tex": ftex, "off": game.grid_to_screen(fpos) - game.grid_to_screen(Vector2(ft)),
				"flip": false, "anchor": fa})

	# Pre-rendered buildings replace their blocks (the tiles stay solid).
	var covered := place_buildings(chars)
	place_structures(chars)
	# Blocks: only those touching open ground are built; the rest stays as void.
	for t in block_tiles:
		if covered.has(t):
			continue
		var touches := false
		for dy in range(-1, 2):
			for dx in range(-1, 2):
				if not game.is_solid(t + Vector2i(dx, dy)) or ground_at(t + Vector2i(dx, dy)) >= 0:
					touches = true
		if touches:
			build_block(t, bdefs[chars[t.y * game.map_w + t.x]])
	for t in prop_tiles:
		build_prop(t, propdefs[chars[t.y * game.map_w + t.x]])
	for t: Vector2i in door_tiles:
		build_door(t, door_tiles)
	build_block_shadows()

	game.player = (at as Vector2i) if at is Vector2i else game.markers.get(at, game.markers["S"])
	game.target = game.player
	game.draw_grid = Vector2(game.player)
	game.moving = false
	game.ground_items.clear()
	game.last_pickup_tile = game.player
	game.refill_potions()
	build_chunks()
	build_minimap()
	game.title_label.text = "Mir Reborn %s  —  %s" % [game.VERSION, game.map_def["name"]]
	game.show_banner(game.map_def["name"])
	game.spawn_wildlife()


func ground_at(t: Vector2i) -> int:
	if t.x < 0 or t.y < 0 or t.x >= game.map_w or t.y >= game.map_h:
		return -1
	return game.ground[t.y * game.map_w + t.x]


func ground_name(t: Vector2i) -> String:
	var g := ground_at(t)
	return game.ground_names[g] if g >= 0 else ""


func build_block(t: Vector2i, def: Dictionary) -> void:
	var wb := WallBlock.new()
	wb.tile = t
	wb.h = float(def.get("h", game.WALL_H))
	wb.top_tex = game.ttex(def.get("top", ""))
	var side := game.ttex(def.get("side", ""))
	if def.has("side_alt") and game.tile_rand(t + Vector2i(7, 3)) < WALL_ALT_CHANCE:
		side = game.ttex(def["side_alt"])
	wb.left_tex = side
	wb.right_tex = side
	if def.has("door"):
		# The door goes on whichever face looks onto open ground.
		if not game.is_solid(t + Vector2i(0, 1)):
			wb.left_tex = game.ttex(def["door"])
			wb.left_local = true
		elif not game.is_solid(t + Vector2i(1, 0)):
			wb.right_tex = game.ttex(def["door"])
			wb.right_local = true
	var v := 0.9 + 0.12 * game.tile_rand(t)
	wb.tint = Color(v, v, v)
	wb.texture_repeat = CanvasItem.TEXTURE_REPEAT_ENABLED
	wb.position = game.grid_to_screen(Vector2(t))
	game.actors.add_child(wb)
	game.wall_nodes.append(wb)
	if def.has("cave"):
		var fd := FaceDecal.new()
		fd.tex = game.ttex(def["cave"])
		fd.h = wb.h * 0.92
		# Sorts just after the next cliff block along, so neither block covers it.
		fd.position = game.grid_to_screen(Vector2(t) + Vector2(0.5, 0.5)) + Vector2(0, 2)
		fd.a = game.grid_to_screen(Vector2(t) + Vector2(-0.5, 0.5)) - fd.position
		fd.b = game.grid_to_screen(Vector2(t) + Vector2(1.5, 0.5)) - fd.position
		game.actors.add_child(fd)
		game.wall_nodes.append(fd)
	place_torch(t)


# ---------------------------------------------------------------- sun shadows

# Wall blocks (town wall, hedges, cliffs) cast their box shadows as one mesh:
# each block's footprint joined to its top face moved along the sun.
func build_block_shadows() -> void:
	var polys: Array = game.shadow_polys.duplicate()
	game.shadow_polys.clear()
	if game.sun == Vector2.ZERO:
		return
	# Shadows need no drawing order (all black, faded as one), so group them by
	# texture: same-texture sprites in a row batch into one draw call.
	var still: Array = []
	for c in game.shadow_root.get_children():
		if c is Sprite2D and game.wall_nodes.has(c):
			still.append(c)
	still.sort_custom(func(a, b): return a.texture.get_rid().get_id() < b.texture.get_rid().get_id())
	for i in still.size():
		game.shadow_root.move_child(still[i], i)
	var verts := PackedVector2Array()
	for hull: PackedVector2Array in polys:
		for k in range(1, hull.size() - 2):
			verts.append_array([hull[0], hull[k], hull[k + 1]])
	for w in game.wall_nodes:
		if not w is WallBlock:
			continue
		var wb: WallBlock = w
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
	game.shadow_root.add_child(mi)
	game.wall_nodes.append(mi)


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
	game.wall_nodes.append(holder)


func build_prop(t: Vector2i, def) -> void:
	var names: Array = def if def is Array else [def]
	var kind: String = names[int(game.tile_rand(t + Vector2i(3, 9)) * names.size()) % names.size()]
	var list: Array = game.theme["props"].get(kind, [])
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
	if anchor != null:
		# rendered from a 3D model: exact ground point, real size, lit from one
		# side (so never mirrored)
		spr.centered = false
		spr.offset = -anchor
		top_left = -anchor
		spr.scale /= game.sprite_scale(tex)
	else:
		spr.offset = Vector2(0, -size.y * 0.5 + game.PROP_BASE)
		spr.flip_h = game.tile_rand(t + Vector2i(5, 1)) < 0.5 and kind != "ship"
		top_left = spr.offset - size * 0.5
	spr.position = game.grid_to_screen(Vector2(t))
	game.actors.add_child(spr)
	game.wall_nodes.append(spr)
	game.props_by_tile[t] = spr
	if size.y * spr.scale.y > 100.0:
		game.tall_props.append([spr, Rect2(spr.position + top_left * spr.scale, size * spr.scale)])
	if game.theme["shadow"].has(tex):
		add_rendered_shadow(tex, spr.position, spr.scale.x * game.sprite_scale(tex))    # true shape, touching its base
	elif kind != "ship":
		game.add_shadow(spr)


# Bakes the map into a small image for the minimap: one pixel per tile.
func build_minimap() -> void:
	var img := Image.create(game.map_w, game.map_h, false, Image.FORMAT_RGBA8)
	img.fill(Color(0, 0, 0, 0))
	var bdefs: Dictionary = game.map_def.get("blocks", {})
	var rows: Array = game.map_def["rows"]
	for y in game.map_h:
		var row: String = rows[y]
		for x in game.map_w:
			var t := Vector2i(x, y)
			var ch := row[x] if x < row.length() else " "
			var c := Color(0, 0, 0, 0)
			if bdefs.has(ch):
				if ch == "#" and not touches_open(t):
					continue
				c = game.tex_colour(bdefs[ch].get("top", "")).darkened(0.25)
			elif ground_at(t) >= 0:
				c = game.tex_colour(ground_name(t))
				if game.props_by_tile.has(t):
					c = c.darkened(0.45)
			else:
				continue
			c.a = 1.0
			img.set_pixel(x, y, c)
	game.minimap.tex = ImageTexture.create_from_image(img)
	var k := game.MINIMAP_SCALE
	game.minimap.size = Vector2((game.map_w + game.map_h) * k, (game.map_w + game.map_h) * k * 0.66)
	game.minimap.position = Vector2(1270 - game.minimap.size.x, 96)
	game.minimap.queue_redraw()


func touches_open(t: Vector2i) -> bool:
	for dy in range(-1, 2):
		for dx in range(-1, 2):
			if not game.is_solid(t + Vector2i(dx, dy)):
				return true
	return false


# Torches go on wall faces that look onto floor, spaced out, on maps with "torch_chance".
func place_torch(t: Vector2i) -> void:
	var chance: float = game.map_def.get("torch_chance", 0.0)
	if chance <= 0.0 or game.tile_rand(t + Vector2i(31, 17)) >= chance:
		return
	var faces: Array = []
	if not game.is_solid(t + Vector2i(0, 1)):
		faces.append([Vector2(-24, 16), Vector2(-0.83, 0.55)])   # left face, looks down-left
	if not game.is_solid(t + Vector2i(1, 0)):
		faces.append([Vector2(24, 16), Vector2(0.83, 0.55)])     # right face, looks down-right
	if faces.is_empty():
		return
	for other: Dictionary in game.torches:
		if game.cheb(other["tile"] - t) < 4:
			return
	var face: Array = faces[0] if faces.size() == 1 or game.tile_rand(t) < 0.5 else faces[1]
	var torch := game.Torch.new()
	torch.position = game.grid_to_screen(Vector2(t)) + face[0]
	torch.outward = face[1]
	torch.phase = game.tile_rand(t) * TAU
	game.actors.add_child(torch)
	game.wall_nodes.append(torch)
	game.torches.append({"tile": t, "pos": torch.position + Vector2(0, -game.WALL_H * 0.55 - 20), "phase": torch.phase})


# Timber frame across a doorway: a beam over each 'd' tile, posts where the opening meets wall.
func build_door(t: Vector2i, doors: Dictionary) -> void:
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
	game.wall_nodes.append(beam)
	for end: Array in [[a, t - axis], [b, t + axis]]:
		if game.is_solid(end[1]):
			var post := DoorPost.new()
			post.wood = wood
			post.position = game.grid_to_screen(end[0])
			post.texture_repeat = CanvasItem.TEXTURE_REPEAT_ENABLED
			game.actors.add_child(post)
			game.wall_nodes.append(post)


# ---------------------------------------------------------------- npcs

# Finds each building (connected tiles of a "buildings" char) and, if its sprite
# exists, draws it as SLICE_W-wide columns. Each column sorts at the point where it
# meets the footprint's front edge, so actors beside any wall sort correctly.
# Returns the tiles it covered, so no blocks are built there.
func place_buildings(chars: Array[String]) -> Dictionary:
	var covered := {}
	for g: Dictionary in tile_groups(chars, game.map_def.get("buildings", {})):
		var r: Rect2i = g["rect"]
		var stem := "bld_%d_%d" % [r.position.x, r.position.y]
		var tex := game.ttex(stem)
		if tex == null:
			continue
		for t: Vector2i in g["tiles"]:
			covered[t] = true
		var ba = Props.ANCHORS.get("%s/%s" % [game.theme["id"], stem])      # stored scale > 1: see add_building
		if ba != null:
			add_building(r, tex, Vector2(ba[0], ba[1]), float(ba[2]), g["tiles"])
		else:
			add_building(r, tex, null, 1.0, g["tiles"])
		var la = Props.ANCHORS.get("%s/lantern_%d_%d" % [game.theme["id"], r.position.x, r.position.y])
		if la != null and ba != null:
			# T90: the door lantern's glass, lit at night: its screen point is the footprint centre's plus the anchors' difference
			var centre_s := game.grid_to_screen(Vector2(r.position) + Vector2(r.size - Vector2i.ONE) * 0.5)
			var glass := centre_s + (Vector2(la[0], la[1]) - Vector2(ba[0], ba[1])) / float(ba[2])
			game.door_lamps.append(glass)
			var dglow := DayNight.build_glow(glass + Vector2(0, DayNight.LANTERN_HEIGHT), Vector2.ZERO)
			game.actors.add_child(dglow)
			game.wall_nodes.append(dglow)
			game.lamp_glows.append(dglow)
		# its ground shadow, rendered with it on a larger canvas (tools/render_buildings.py)
		var sh := game.try_tex("%sbldshadow_%d_%d.png" % [game.theme["dir"], r.position.x, r.position.y])
		var a = Props.ANCHORS.get("%s/bldshadow_%d_%d" % [game.theme["id"], r.position.x, r.position.y])
		if sh != null and a != null:
			var centre := game.grid_to_screen(Vector2(r.position) + Vector2(r.size - Vector2i.ONE) * 0.5)
			add_ground_shadow(sh, centre, Vector2(a[0], a[1]), 1.0 / float(a[2]))
		else:
			add_building_shadow(r, tex)
	return covered


# Multi-tile props ("structures" in the map): connected tiles of one character
# form one object, e.g. a market stall three tiles long. Its sprite is
# prop_<kind><w>x<d>_<n>.png for that footprint, drawn like a building (in
# depth-sorted columns) so characters pass correctly in front of and behind it.
func place_structures(chars: Array[String]) -> void:
	for g: Dictionary in tile_groups(chars, game.map_def.get("structures", {})):
		var r: Rect2i = g["rect"]
		var list: Array = game.theme["props"].get("%s%dx%d" % [g["kind"], r.size.x, r.size.y], [])
		if list.is_empty():
			continue
		var tex: Texture2D = list[int(game.tile_rand(r.position) * list.size()) % list.size()]
		var anchor = game.sprite_anchor(tex)
		if anchor == null:
			continue
		add_building(r, tex, anchor, game.sprite_scale(tex))
		if game.theme["shadow"].has(tex):
			add_rendered_shadow(tex, game.grid_to_screen(Vector2(r.position) + Vector2(r.size - Vector2i.ONE) * 0.5))


# Groups of connected tiles whose character is in defs (char -> kind):
# [{"kind", "tiles": [Vector2i], "rect": Rect2i}].
func tile_groups(chars: Array[String], defs: Dictionary) -> Array:
	var out := []
	if defs.is_empty():
		return out
	var seen := {}
	for y in game.map_h:
		for x in game.map_w:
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
func add_building(r: Rect2i, tex: Texture2D, anchor_px = null, stored_scale := 1.0, tiles: Array = []) -> void:
	var x0 := r.position.x
	var y0 := r.position.y
	var x1 := r.end.x - 1
	var y1 := r.end.y - 1
	var w := r.size.x
	var d := r.size.y
	var centre := game.grid_to_screen(Vector2((x0 + x1) * 0.5, (y0 + y1) * 0.5))
	var anchor := Vector2(tex.get_width() * 0.5, tex.get_height() - BLD_BOTTOM - 16 * (w + d))
	if anchor_px != null:
		anchor = anchor_px
	var inv := 1.0 / stored_scale
	var origin := centre - anchor * inv        # world position of the image's top-left (screen px)
	# The footprint's front edge: left corner -> bottom corner -> right corner.
	var lc := game.grid_to_screen(Vector2(x0 - 0.5, y1 + 0.5))
	var bc := game.grid_to_screen(Vector2(x1 + 0.5, y1 + 0.5))
	var rc := game.grid_to_screen(Vector2(x1 + 0.5, y0 - 0.5))
	var own: Array = tiles if tiles.size() < w * d else []     # empty for a rectangle: it sorts as before
	var edge := func(sx: float) -> float:
		if sx <= lc.x:
			return lc.y
		if not own.is_empty() and sx < rc.x:
			return tiles_front(own, sx)
		if sx <= bc.x:
			return lerpf(lc.y, bc.y, (sx - lc.x) / (bc.x - lc.x))
		if sx <= rc.x:
			return lerpf(bc.y, rc.y, (sx - bc.x) / (rc.x - bc.x))
		return rc.y
	var slices: Array = []
	var step := roundi(game.SLICE_W * stored_scale)       # texture px per slice: SLICE_W screen px
	for tx in range(0, tex.get_width(), step):
		var sx := tx * inv
		var spr := Sprite2D.new()
		spr.texture = tex
		spr.centered = false
		spr.region_enabled = true
		spr.region_rect = Rect2(tx, 0, mini(step, tex.get_width() - tx), tex.get_height())
		spr.scale = Vector2.ONE * inv
		var cx := origin.x + sx + game.SLICE_W * 0.5
		spr.position = Vector2(cx, edge.call(cx) - 1.0)
		spr.offset = (Vector2(origin.x + sx, origin.y) - spr.position) / inv
		game.actors.add_child(spr)
		game.wall_nodes.append(spr)
		slices.append(spr)
	game.buildings.append({"rect": r, "slices": slices, "top": origin.y, "tiles": own})


# The front edge of a footprint that isn't a rectangle at screen x: the lowest point there of its tiles' diamonds.
func tiles_front(tiles: Array, sx: float) -> float:
	var y := -INF
	for t: Vector2i in tiles:
		var c := game.grid_to_screen(Vector2(t))
		var dx := absf(sx - c.x)
		if dx <= TILE_W * 0.5:
			y = maxf(y, c.y + TILE_H * 0.5 * (1.0 - dx / (TILE_W * 0.5)))
	return y


# Stand-in shadow for a building with no rendered one: its footprint, eaves and
# roof top laid over along the sun, as one solid shape.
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
func add_rendered_shadow(tex: Texture2D, pos: Vector2, prop_scale := 1.0) -> void:
	var stem: String = game.theme["stem"][tex]
	var a = Props.ANCHORS.get("%s/shadow_%s" % [game.theme["id"], stem.substr(5)])
	if a != null:
		add_ground_shadow(game.theme["shadow"][tex], pos, Vector2(a[0], a[1]), prop_scale / float(a[2]))


# A rendered ground shadow (black, alpha = darkness) in the shadow layer.
# anchor_px: the pixel of tex that sits on pos; scale: screen px per texture px.
func add_ground_shadow(tex: Texture2D, pos: Vector2, anchor_px: Vector2, scale_k := 1.0) -> void:
	if game.sun == Vector2.ZERO:
		return
	var sh := Sprite2D.new()
	sh.texture = tex
	sh.centered = false
	sh.offset = -anchor_px
	sh.scale = Vector2(scale_k, scale_k)
	sh.position = pos
	sh.modulate = Color(game.shadow_tint.r, game.shadow_tint.g, game.shadow_tint.b)
	game.shadow_root.add_child(sh)
	game.wall_nodes.append(sh)


# Each ground texture covers "ground_span" tiles (data/maps.gd), so real-world
# photos keep a believable scale; FLOOR_SPAN is the default.
func uv_of(p: Vector2, g := -1) -> Vector2:
	return p / (game.ground_spans[g] if g >= 0 else FLOOR_SPAN)


func ground_corners(t: Vector2i) -> PackedVector2Array:
	var x := float(t.x)
	var y := float(t.y)
	return PackedVector2Array([Vector2(x - 0.5, y - 0.5), Vector2(x + 0.5, y - 0.5), Vector2(x + 0.5, y + 0.5), Vector2(x - 0.5, y + 0.5)])


# All water as one static mesh; water.gdshader animates it on the GPU.
func build_water() -> void:
	for c in game.water_root.get_children():
		c.queue_free()
	var g := game.ground_names.find("water")
	if g < 0 or game.water_tiles.is_empty():
		return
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
	for t in under:
		var pts := game.diamond(game.grid_to_screen(Vector2(t)))
		var gc := ground_corners(t)
		for k in [0, 1, 2, 0, 2, 3]:
			verts.append(pts[k])
			uvs.append(uv_of(gc[k], g))
	var mi := MeshInstance2D.new()
	var white := PackedColorArray()
	white.resize(verts.size())
	white.fill(Color.WHITE)   # meshes without vertex colours come through as transparent black
	mi.mesh = make_mesh(verts, white, uvs)
	mi.texture = game.ttex("water")
	var mat := ShaderMaterial.new()
	mat.shader = WaterShader
	mi.material = mat
	game.water_root.add_child(mi)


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


func build_chunks() -> void:
	for c: Node in game.chunk_nodes:
		c.queue_free()
	game.chunk_nodes.clear()
	build_splat()
	build_water()
	for cy in range(0, game.map_h, CHUNK):
		for cx in range(0, game.map_w, CHUNK):
			var r := Rect2i(cx, cy, mini(CHUNK, game.map_w - cx), mini(CHUNK, game.map_h - cy))
			for pair in [[game.ground_root, draw_ground], [game.decal_root, draw_decals]]:
				var ch := Chunk.new()
				ch.rect = r
				ch.fn = pair[1]
				if pair[0] == game.ground_root and game.splat_mat != null:
					ch.material = game.splat_mat
				(pair[0] as Node).add_child(ch)
				game.chunk_nodes.append(ch)


# Ground for one chunk: see draw_ground_splat (ground.gdshader does the blending).
func draw_ground(ci: CanvasItem, rect: Rect2i) -> void:
	if not game.ground.is_empty() and game.splat_mat != null:
		draw_ground_splat(ci, rect)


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
	var imgs := [Image.create(game.map_w, game.map_h, false, Image.FORMAT_RGBA8), Image.create(game.map_w, game.map_h, false, Image.FORMAT_RGBA8)]
	for y in game.map_h:
		for x in game.map_w:
			var g := game.ground[y * game.map_w + x]
			if g >= 0:
				var c := Color(0, 0, 0, 0)
				c[g % 4] = 1.0
				(imgs[g / 4] as Image).set_pixel(x, y, c)
	game.splat_mat = ShaderMaterial.new()
	game.splat_mat.shader = GroundShader
	game.splat_mat.set_shader_parameter("weights0", ImageTexture.create_from_image(imgs[0]))
	game.splat_mat.set_shader_parameter("weights1", ImageTexture.create_from_image(imgs[1]))
	game.splat_mat.set_shader_parameter("noise", load("res://tiles/noise.png"))
	game.splat_mat.set_shader_parameter("map_size", Vector2(game.map_w, game.map_h))
	var relief: Dictionary = cfg.get("relief", {})
	var rigid: Array = cfg.get("rigid", [])
	# One Texture2DArray holds every ground (phone browsers' WebGL ran out of
	# samplers with one sampler2D per ground): RGBA8, 384 px, mipmapped. Water
	# and unused slots repeat layer 0 and are never sampled.
	var layers: Array[Image] = []
	var info := PackedVector4Array()
	for i in SPLAT_MAX:
		var gname: String = game.ground_names[i] if i < game.ground_names.size() else ""
		info.append(Vector4(game.ground_spans[i] if gname != "" else 1.0, float(relief.get(gname, 0.3)),
			1.0 if gname in rigid else 0.0, 1.0 if gname == "water" else 0.0))
		var img: Image = null
		if gname != "" and gname != "water":
			var t := game.ttex(gname)
			if t != null:
				img = t.get_image()
				if img != null and img.is_compressed():
					img.decompress()
		if img != null and not img.is_compressed():
			img = img.duplicate()
			img.clear_mipmaps()
			img.convert(Image.FORMAT_RGBA8)
			img.resize(GROUND_LAYER_PX, GROUND_LAYER_PX, Image.INTERPOLATE_LANCZOS)
			img.generate_mipmaps()
		else:
			img = null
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
	var grounds := Texture2DArray.new()
	grounds.create_from_images(layers)
	game.splat_mat.set_shader_parameter("grounds", grounds)
	game.splat_mat.set_shader_parameter("mat_info", info)
	for k in ["warp", "warp_large", "softness", "patch_strength", "antitile", "edge_grime", "wall_shadow"]:
		if cfg.has(k):
			game.splat_mat.set_shader_parameter(k, float(cfg[k]))


# True for water tiles out of reach of any shore (the ground pass can skip them).
func open_water(t: Vector2i) -> bool:
	var water := game.ground_names.find("water")
	for dy in range(-1, 2):
		for dx in range(-1, 2):
			var n := ground_at(t + Vector2i(dx, dy))
			if n >= 0 and n != water:
				return false
	return true


# Splat ground for one chunk: a single mesh of tile diamonds whose UV is the grid
# position; ground.gdshader works out what to draw at each pixel.
func draw_ground_splat(ci: CanvasItem, rect: Rect2i) -> void:
	var water := game.ground_names.find("water")
	var verts := PackedVector2Array()
	var uvs := PackedVector2Array()
	for y in range(rect.position.y, rect.end.y):
		for x in range(rect.position.x, rect.end.x):
			var t := Vector2i(x, y)
			var g := game.ground[y * game.map_w + x]
			if g < 0 or (g == water and open_water(t)):
				continue
			var pts := game.diamond(game.grid_to_screen(Vector2(t)))
			var gc := ground_corners(t)
			for k in [0, 1, 2, 0, 2, 3]:
				verts.append(pts[k])
				uvs.append(gc[k])
	if verts.is_empty():
		return
	var white := PackedColorArray()
	white.resize(verts.size())
	white.fill(Color.WHITE)
	var m := make_mesh(verts, white, uvs)
	var chunk := ci as Chunk
	chunk.meshes = [m]
	ci.draw_mesh(m, null)   # no texture: COLOR is just the vertex colour, the shader does the rest


# Decals for one chunk, in their own layer so neighbouring chunks' ground never covers them.
func draw_decals(ci: CanvasItem, rect: Rect2i) -> void:
	for d: Dictionary in game.decals:
		if not rect.has_point(d["tile"]):
			continue
		var c: Vector2 = game.grid_to_screen(Vector2(d["tile"])) + d["off"]
		var src: Rect2 = game.theme["region"][d["tex"]]
		var dest := Rect2(c - src.size * 0.5, src.size)
		if d.has("anchor"):
			dest = Rect2(c - (d["anchor"] as Vector2), src.size)
		elif d["flip"]:   # a negative width mirrors it
			dest = Rect2(c.x + src.size.x * 0.5, c.y - src.size.y * 0.5, -src.size.x, src.size.y)
		ci.draw_texture_rect_region(game.theme["atlas"], dest, src)
