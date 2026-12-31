# Rendered-frame cost per area: draw calls, objects, video/texture memory.
# Needs a display (e.g. xvfb-run) and a real renderer:
#   xvfb-run -s "-screen 0 1280x720x24" godot --path . --rendering-driver opengl3 --resolution 1280x720 -s tools/tests/perf_render.gd
extends SceneTree
const TOWN := preload("res://data/maps.gd").TOWN    # T65: Saltmere is a province; its town stands at TOWN
var g
var t := 0.0
var step := 0
var pending := -1
var waits := 0      # frames waited for the land at this spot
# Phone budget (see CLAUDE.md); the run fails if any area goes over.
const MAX_DRAW_CALLS := 400
const MAX_TEXTURE_MB := 100.0
var worst_calls := 0
var worst_tex := 0.0
# T132: what fills texture memory. Every imported PNG Godot holds (ResourceLoader's cache) and every
# texture made in code that a node or material draws, sized from its image as it sits in VRAM; the
# 15 largest an area, with what loads them, and the total beside Godot's own monitor.
const TOP := 15
var pngs: Array[String] = []
var area_lines: Array[String] = []   # repeated before the verdict: CI's job log keeps a test's last 25 lines (tools/budget.py reads them)
var spots := [["town plaza", Vector2i(30, 57) + TOWN], ["forest", Vector2i(62, 34) + TOWN], ["shore", Vector2i(62, 67) + TOWN], ["heath", Vector2i(150, 40)], ["barrows", Vector2i(34, 24)], ["warrens", Vector2i(-1, -1)], ["deep runs", Vector2i(-1, -1)], ["cinder galleries", Vector2i(-1, -1)], ["hollow", Vector2i(-1, -1)], ["drowned crypts", Vector2i(-1, -1)], ["sunken nave", Vector2i(-1, -1)], ["vael chamber", Vector2i(9, 10)], ["night plaza", Vector2i(30, 57) + TOWN], ["inn", Vector2i(4, 6)],
	["party", Vector2i(-1, -1)], ["party crew", Vector2i(-1, -1)], ["party vael", Vector2i(9, 10)]]
# T201: three areas with Marta's three beside him, in a fight that goes on for FIGHT s, every sheet of theirs loaded: where "warrens"
# stands (the most draw calls), there again and at Vael with the Captain and five sailors too (a Saltbinder: the worst case). They read
# the most of the whole fight, not its last frame. SPOTS="warrens,party" measures those areas alone.
const Builds := preload("res://data/builds.gd")
const MT := preload("res://data/monster_types.gd")
const FIGHT := 8.0
const FOES := 8             # awake round them, at the least
var most := [0, 0.0]        # draw calls, texture MB
func fight_area() -> bool:
	return pending >= 0 and str(spots[pending][0]).begins_with("party")
# What he wears, before the floor is loaded, so that no sheet of an outfit he took off is counted.
func dress() -> void:
	Builds.apply(g, "drowned_lord", 15)
	g.inv.equipped["armour"] = "emberhide_vest"
	g.inv.equipped["weapon"] = "dens_fang"
	g.inv._changed()


# He stands among them, foes awake all round, and nobody can fall.
func join(crew: bool) -> void:
	g.god_mode = true
	g.party.leave()                     # beside him, not at the stair
	for n: Dictionary in g.npcs.duplicate():
		if n["kind"] == "mate":
			g.folk.remove_npc(n)
	g.party.arrive()
	if crew:
		g.crew.call_captain(false)
		for i in 5:
			g.crew.raise_sailor(false)
func brawl() -> void:
	var awake := 0
	var kinds := {}
	for m: Dictionary in g.monsters:
		if not m["alive"]:
			continue
		kinds[m["type"]] = true
		if g.cheb(m["pos"] - g.player) <= 8:
			m["engaged"] = true
			m["hp"] = m["maxhp"]
			awake += 1
	for k: String in kinds:
		if awake < FOES and g.map_id != "hollow_chamber":
			g.spawn_monster(k, g.crew.free_tile_near(g.player, 3))["engaged"] = true
			awake += 1
	for m: Dictionary in g.monsters:      # T209: her flood about them, all that may stand at once, and none of them falls
		if m["type"] == "her_thrall":
			m["maxhp"] = 1000000
			m["hp"] = m["maxhp"]
		if m["boss"] and m["alive"] and MT.TYPES[m["type"]].has("waves") and waits > 0:
			var W: Dictionary = MT.WAVES["flood"]
			if not m.has("coming") and g.mobs.standing(W["type"]) < int(W["most"]):
				m["coming"] = {"kind": "flood", "left": int(W["count"]), "t": 0.0}
			m["wave"] = 99
			g.mobs.frame_t = 0.001
	for n: Dictionary in g.npcs:
		if n.has("hp_max"):
			n["hp"] = n["hp_max"]
	if g.attack_target == null or not g.attack_target["alive"]:
		for m: Dictionary in g.monsters:
			if g.party.fair(m) and g.cheb(m["pos"] - g.player) <= 2:
				g.attack_target = m
func _initialize() -> void:
	var only := OS.get_environment("SPOTS")
	if only != "":
		spots = spots.filter(func(s): return s[0] in only.split(","))
	g = load("res://main.tscn").instantiate()
	root.add_child(g)
	g.daynight.paused = true
	g.daynight.time = 0.5
	list_pngs("res://")
func list_pngs(dir: String) -> void:
	for f: String in ResourceLoader.list_directory(dir):
		if f.ends_with("/"):
			if f != "tools/" and not f.begins_with("."):
				list_pngs(dir + f)
		elif f.ends_with(".png"):
			pngs.append(dir + f)
func tex_bytes(t: Texture) -> int:
	if t is TextureLayered:    # T151: from its format (a bake, a CompressedTexture2DArray, reads its layers back decompressed)
		var tl := t as TextureLayered
		return Image.create_empty(tl.get_width(), tl.get_height(), tl.has_mipmaps(), tl.get_format()).get_data_size() * tl.get_layers()
	var img := (t as Texture2D).get_image() if t is Texture2D else null
	return img.get_data_size() if img != null else 0
# Who loads a texture, from its path.
func loader_of(path: String) -> String:
	var parts := path.trim_prefix("res://").split("/")
	var f := parts[-1]
	match parts[0]:
		"fx": return "fx.gd TEX"
		"sprites": return "sheet " + parts[1]
		"ui": return "ui"
		"items": return "item icons"
		"tiles":
			if parts.size() < 3:
				return "tiles/"
			if parts[1] == "baked":    # T151: tools/gen_baked.gd's ground arrays and atlases
				return "baked " + f.get_basename().split("_")[-1]
			for k in ["prop_", "decal_", "glow_", "shadow_"]:
				if f.begins_with(k):
					return "load_theme %s %s" % [parts[1], k.trim_suffix("_")]
			return "ttex %s %s" % [parts[1], f.get_basename().split("_")[0]]
	return parts[0]
func add_tex(found: Dictionary, t, label: String) -> void:
	if t is Texture and not found.has(t.get_rid()):
		found[t.get_rid()] = [t, label]
func scan(n: Node, found: Dictionary) -> void:
	if "texture" in n:
		add_tex(found, n.get("texture"), "node " + n.get_class())
	if n is Control:    # textures in style boxes and icons a panel overrides
		for p in n.get_property_list():
			var pn: String = p["name"]
			if pn.begins_with("theme_override_"):
				var v = n.get(pn)
				add_tex(found, v, "node %s %s" % [n.get_class(), pn])
				if v is StyleBoxTexture:
					add_tex(found, (v as StyleBoxTexture).texture, "node %s %s" % [n.get_class(), pn])
	if n is CanvasItem and (n as CanvasItem).material is ShaderMaterial:
		var m: ShaderMaterial = (n as CanvasItem).material
		if m.shader != null:
			for u in m.shader.get_shader_uniform_list():
				add_tex(found, m.get_shader_parameter(u["name"]), "%s %s" % [m.shader.resource_path.get_file(), u["name"]])
	for c in n.get_children():
		scan(c, found)
# Textures a script holds in its variables (dictionaries and arrays too, keys included), drawn
# with draw_texture or kept for later.
func held(v, label: String, found: Dictionary, objs: Dictionary, depth: int) -> void:
	if depth > 4 or (typeof(v) == TYPE_OBJECT and not is_instance_valid(v)):
		return
	if v is Texture:
		add_tex(found, v, label)
	elif v is Dictionary:
		for k in v:
			held(k, label, found, objs, depth + 1)
			held(v[k], label + "[]", found, objs, depth + 1)
	elif v is Array:
		for e in v:
			held(e, label + "[]", found, objs, depth + 1)
	elif v is Object and is_instance_valid(v) and v.get_script() != null and not objs.has(v.get_instance_id()):
		objs[v.get_instance_id()] = true
		var stem: String = (v.get_script() as Script).resource_path.get_file().get_basename()
		for p in v.get_property_list():
			if p["usage"] & PROPERTY_USAGE_SCRIPT_VARIABLE:
				held(v.get(p["name"]), stem + "." + p["name"], found, objs, depth + 1)
func held_in_tree(n: Node, found: Dictionary, objs: Dictionary) -> void:
	held(n, "", found, objs, 0)
	for c in n.get_children():
		held_in_tree(c, found, objs)
# Glyph caches of the fonts in use (textures the text server makes).
func font_bytes() -> int:
	var n := 0
	for f in ResourceLoader.list_directory("res://fonts/"):
		var p: String = "res://fonts/" + f
		if not ResourceLoader.has_cached(p) or not ResourceLoader.get_cached_ref(p) is FontFile:
			continue
		var font: FontFile = ResourceLoader.get_cached_ref(p)
		for ci in font.get_cache_count():
			for sz in font.get_size_cache_list(ci):
				for ti in font.get_texture_count(ci, sz):
					n += font.get_texture_image(ci, sz, ti).get_data_size()
	return n
func top_textures(area: String) -> void:
	var drawn := {}
	scan(root, drawn)
	var kept := {}
	held_in_tree(root, kept, {})
	if g.theme.get("atlas") != null:
		add_tex(drawn, g.theme["atlas"], "decal atlas %s" % g.theme["id"])
	if g.world.wall_atlas != null:
		add_tex(drawn, g.world.wall_atlas, "wall atlas")
	var rows := []
	var seen := {}
	var by_loader := {}
	var total := 0
	for p in pngs:
		if not ResourceLoader.has_cached(p):
			continue
		var t = ResourceLoader.get_cached_ref(p)
		if not t is Texture:
			continue
		seen[t.get_rid()] = true
		var b := tex_bytes(t)
		var who := loader_of(p)
		rows.append([b, p.trim_prefix("res://"), who + ("" if drawn.has(t.get_rid()) else ", not on a node")])
		var key := "sheets" if who.begins_with("sheet") else who
		if not drawn.has(t.get_rid()):
			key += " (not drawn)"
		by_loader[key] = by_loader.get(key, 0) + b
		total += b
	for rid in drawn:
		if seen.has(rid):
			continue
		seen[rid] = true
		var b := tex_bytes(drawn[rid][0])
		rows.append([b, "(made in code)", drawn[rid][1]])
		by_loader["made in code"] = by_loader.get("made in code", 0) + b
		total += b
	for rid in kept:
		if seen.has(rid):
			continue
		var b := tex_bytes(kept[rid][0])
		rows.append([b, "(made in code)", "held by " + kept[rid][1] + ", not on a node"])
		by_loader["made in code"] = by_loader.get("made in code", 0) + b
		total += b
	var fb := font_bytes()
	by_loader["font glyphs"] = fb
	total += fb
	var vp := root.get_visible_rect().size
	by_loader["screen buffers ~"] = int(vp.x * vp.y * 4 * 3.33)    # the window's two and the lighting pass's screen copy (mipmapped)
	total += by_loader["screen buffers ~"]
	rows.sort_custom(func(a, b): return a[0] > b[0])
	print("%s: %d textures, %.1f MB counted (the monitor %.1f MB); the %d largest:" % [area, rows.size(), total / 1048576.0,
		Performance.get_monitor(Performance.RENDER_TEXTURE_MEM_USED) / 1048576.0, TOP])
	for r in rows.slice(0, TOP):
		print("  %6.2f MB  %-48s %s" % [r[0] / 1048576.0, r[1], r[2]])
	var keys := by_loader.keys()
	keys.sort_custom(func(a, b): return by_loader[a] > by_loader[b])
	var line := "  by loader:"
	for k in keys:
		line += "  %s %.1f" % [k.strip_edges(), by_loader[k] / 1048576.0]
	print(line)
# Is the land round the hero all built, and what was left behind all freed? (world.gd does both a little a frame: read any
# sooner, a jump across the province counts two places at once.)
func settled() -> bool:
	return g.world.held.is_empty() and g.world.build_queue.is_empty() and g.world.jobs.is_empty() and g.party.due.is_empty()
func _process(delta: float) -> bool:
	if pending >= 0 and waits < 3000 and not settled():
		waits += 1
		RenderingServer.render_loop_enabled = false    # (undrawn frames are quick; the second below is drawn)
		return false
	RenderingServer.render_loop_enabled = true
	t += delta
	var calls := int(Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME))
	var tex := Performance.get_monitor(Performance.RENDER_TEXTURE_MEM_USED) / 1048576.0
	if fight_area():
		brawl()
		if waits > 0 and t > 1.5 + pending * 2.0 + 0.2:      # (the first frames still hold the place before)
			most = [maxi(most[0], calls), maxf(most[1], tex)]
	else:
		most = [calls, tex]
	if pending >= 0 and t > 1.5 + pending * 2.0 + (FIGHT if fight_area() else 1.0):
		if spots[pending][0] == "party vael":
			print("party vael: %d of her flood stand" % g.mobs.standing("her_thrall"))
		area_lines.append("%-11s draw calls %4d  objects drawn %5d  nodes %5d  video mem %4.0f MB  texture mem %4.0f MB  cached sheets %d" % [spots[pending][0],
			most[0],
			Performance.get_monitor(Performance.RENDER_TOTAL_OBJECTS_IN_FRAME),
			Performance.get_monitor(Performance.OBJECT_NODE_COUNT),
			Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED) / 1048576.0,
			most[1], g.tex_cache.size()])
		print(area_lines[-1])
		top_textures(spots[pending][0])
		worst_calls = maxi(worst_calls, most[0])
		worst_tex = maxf(worst_tex, most[1])
		most = [0, 0.0]
		t = 2.5 + pending * 2.0    # T132: the count above takes a while; keep the next area's second to settle
		pending = -1
		step += 1
	if step >= spots.size():
		for line in area_lines:
			print(line)
		var ok := worst_calls <= MAX_DRAW_CALLS and worst_tex <= MAX_TEXTURE_MB
		print("%s render budget: worst draw calls %d (limit %d), worst texture memory %.0f MB (limit %.0f)" % [
			"PASS" if ok else "FAIL", worst_calls, MAX_DRAW_CALLS, worst_tex, MAX_TEXTURE_MB])
		quit(0 if ok else 1)
		return false
	if pending < 0 and t > 1.5 + step * 2.0:
		# T133: the floors are 150x150: each spot is 45 steps along the walk from its start to its stair down
		var floors := {"warrens": "warrens", "deep runs": "warrens_2", "cinder galleries": "warrens_3", "party": "warrens", "party crew": "warrens", "hollow": "hollow", "drowned crypts": "hollow_3", "sunken nave": "hollow_4"}
		if str(spots[step][0]).begins_with("party"):
			g.inv.party = {"to": "hollow" if spots[step][0] == "party vael" else "warrens", "done": false}
			dress()
		if floors.has(spots[step][0]):
			g.load_map(floors[spots[step][0]], "S")
			for p: Dictionary in g.portals:
				if p.get("stair", false) and p.get("down", true):
					var path: PackedVector2Array = g.astar.get_point_path(g.markers["S"], p["tile"])
					spots[step][1] = Vector2i(path[mini(45, path.size() - 1)])
		if spots[step][0] in ["vael chamber", "party vael"]:    # T73: the Hollow Deep's base (the old "hollow" spot's room)
			g.load_map("hollow_chamber", "S")
		elif spots[step][0] == "inn":
			g.load_map("inn", "S")
		elif spots[step][0] == "night plaza":
			g.load_map("saltmere", "S")
			g.daynight.time = 0.0   # midnight: lamps lit, shadows off
		g.player = spots[step][1]; g.draw_grid = Vector2(g.player); g.target = g.player
		if str(spots[step][0]).begins_with("party"):
			join(spots[step][0] != "party")
		pending = step
		waits = 0
	return false
