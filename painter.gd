extends RefCounted
# What is drawn over the map each frame, split out of main.gd (2026-12-26): the lighting pass's lights (update_lights), the
# window through what hides the hero (update_prop_fade), the ground's effects (draw_fx: loot, portals, telegraphs, foot
# shadows) and the labels, bars and numbers (draw_overlay). It decides nothing: it reads the game's state on main.

const Main := preload("res://main.gd")
const MonsterTypes := preload("res://data/monster_types.gd")
const Inventory := preload("res://inventory.gd")
const Fx := preload("res://fx.gd")   # strike and spell effects in motion (EFFECTS.md)
const Edges := preload("res://edges.gd")     # T196: the picture's shape
const DayNight := preload("res://daynight.gd")
const Lights := preload("res://data/lights.gd")

const STAIR_LABEL := 3        # T70: a stair's label shows only within this many tiles
const MAX_LIGHTS := 24      # must match lighting.gdshader
const LABEL_RANGE := 7      # tiles within which ground loot shows its name
const SeeThroughShader := preload("res://see_through.gdshader")
const RimShader := preload("res://rim.gdshader")
const SEE_THROUGH_R := 100.0  # px: radius of the window through things in front of the hero
# T196: through a boss: clear within "inner" px, solid from "outer", and the shape of a man, so that the hero is whole in it and
# the boss whole round it (a wider, fainter one made ghosts of both); "min_alpha" of the boss is left in the middle, "ease" s to open
const SEE_BOSS := {"inner": 22.0, "outer": 34.0, "tall": 0.48, "min_alpha": 0.08, "ease": 0.15}
var see_through_mat: ShaderMaterial  # see_through.gdshader, shared by everything faded this frame
var boss_mat: ShaderMaterial    # T196: the same window through a boss, no bigger than the hero
var boss_veil := 0.0            # 0..1: how open it is
var hero_rim: Sprite2D          # and the pale rim round him while it is
# T201: with the party beside him he has the rim too, faint while one of them is within "near" tiles (four in the same dark leather: which is
# he?), whole while they or a foe stand over him. No window through them: they stay solid.
const CROWD := {"near": 4, "over": 2, "faint": 0.5, "fight": 0.85}      # "fight": with foes awake that near (T202: a pack buried him)
var crowd_rim := 0.0            # 0..1: how plain it is

var game: Main


# Props and building columns in front of the hero get a soft round window
# (see_through.gdshader) centred on the hero, so the hero stays visible.
func update_prop_fade() -> void:
	for spr: Sprite2D in game.faded:
		if is_instance_valid(spr):
			spr.material = spr.get_meta(&"mat") if spr.has_meta(&"mat") else null      # (T192: a fall's own)
	game.faded.clear()
	if see_through_mat == null:
		see_through_mat = ShaderMaterial.new()
		see_through_mat.shader = SeeThroughShader
		see_through_mat.set_shader_parameter("outer", SEE_THROUGH_R)
	var hc := game.grid_to_screen(game.draw_grid)
	see_through_mat.set_shader_parameter("centre", hc + Vector2(0, game.GROUND_DROP - 44))
	var feet := hc.y + game.GROUND_DROP
	var body := hc + Vector2(0, game.GROUND_DROP - 44)
	var half := Edges.view(game).size * 0.5 + Vector2(160, 160)
	var view := Rect2(game.camera.position - half, half * 2.0)
	for tp: Array in game.tall_props:
		var rect: Rect2 = tp[1]
		if not rect.intersects(view):
			continue
		var spr: Sprite2D = tp[0]
		# in front of the hero and over them: the round window
		if spr.position.y > feet and rect.grow(SEE_THROUGH_R * 0.5).has_point(body):
			spr.material = see_through_mat
			game.faded.append(spr)
	# Building columns in front of the hero (sorted after them, covering them).
	var wall_near: Array = []      # T206: the town's wall is one thing in many pieces: judged piece by piece, one he stood in front of
	var wall_covers := false       # went to glass behind him and its neighbour did not, a gap a tile wide
	for b: Dictionary in game.buildings:
		var r: Rect2i = b["rect"]
		if game.player.x > r.end.x + 1 or game.player.y > r.end.y + 1 or game.player.x < r.position.x - 12 or game.player.y < r.position.y - 12:
			continue
		if b["top"] >= feet - 60:
			continue
		# if any column near the hero covers them, the whole circle goes see-through
		# (columns behind the hero too), so the window is never cut off at a corner
		var near: Array = []
		var covers := false
		# T89: round a footprint that isn't a rectangle only the columns over the hero's body count, so a hero in
		# an L's notch (in front of both inner walls) gets no window from the wing's front further along
		var wall := (b.get("rock", "") as String).begins_with("rampart_")
		var over := SEE_THROUGH_R + game.SLICE_W if (b.get("tiles", []) as Array).is_empty() else game.SLICE_W * 0.5 + 24.0
		if wall:
			over = game.SLICE_W * 0.5 + 14.0      # (his shoulders: at 24 the end of the next piece's bank counted)
		for spr: Sprite2D in b["slices"]:
			var dx := absf(spr.position.x - hc.x)
			if dx < SEE_THROUGH_R + game.SLICE_W:
				near.append(spr)
				covers = covers or (spr.position.y > feet and dx < over)
		if wall:
			wall_near += near
			wall_covers = wall_covers or covers
		elif covers:
			for spr: Sprite2D in near:
				spr.material = see_through_mat
				game.faded.append(spr)
	for spr: Sprite2D in wall_near if wall_covers else []:
		spr.material = see_through_mat
		game.faded.append(spr)
	see_past_boss(body, feet)


# T196: a boss standing in front of the hero and over him wears the window too (a small, man-shaped one: he must still read
# as solid). Bosses only. It opens and shuts over SEE_BOSS["ease"], as his picture sways on and off the hero.
func see_past_boss(body: Vector2, feet: float) -> void:
	var over: Array = []
	var covers := false
	for m: Dictionary in game.monsters:
		var spr: Sprite2D = m["spr"]
		if m["boss"] and spr.has_meta(&"mat"):      # T209: Vael enraged has the window in her own shader, shut until she stands over him
			(spr.get_meta(&"mat") as ShaderMaterial).set_shader_parameter("min_alpha", 1.0)
		if not m["boss"] or not spr.visible or spr.position.y <= feet:
			continue
		over.append(spr)
		var pic := Rect2(spr.position + spr.offset * spr.scale, spr.region_rect.size * spr.scale)
		covers = covers or (m["alive"] and pic.intersects(Rect2(body - Vector2(14, 34), Vector2(28, 68))))
	var ease_by: float = game.get_process_delta_time() / float(SEE_BOSS["ease"])
	boss_veil = move_toward(boss_veil, 1.0 if covers and not over.is_empty() else 0.0, ease_by)
	var crowd := in_the_crowd(body, feet)
	crowd_rim = move_toward(crowd_rim, float(crowd[0]), ease_by)
	show_rim(over + crowd[1], maxf(boss_veil, crowd_rim))
	if over.is_empty() or boss_veil <= 0.0:
		return
	if boss_mat == null:
		boss_mat = ShaderMaterial.new()
		boss_mat.shader = SeeThroughShader
		boss_mat.set_shader_parameter("inner", SEE_BOSS["inner"])
		boss_mat.set_shader_parameter("outer", SEE_BOSS["outer"])
		boss_mat.set_shader_parameter("tall", SEE_BOSS["tall"])
	boss_mat.set_shader_parameter("centre", body)
	boss_mat.set_shader_parameter("min_alpha", lerpf(1.0, SEE_BOSS["min_alpha"], boss_veil))
	for spr: Sprite2D in over:
		if spr.has_meta(&"mat"):
			for key: String in ["centre", "min_alpha", "inner", "outer", "tall"]:
				(spr.get_meta(&"mat") as ShaderMaterial).set_shader_parameter(key, boss_mat.get_shader_parameter(key))
			continue
		spr.material = boss_mat
		game.faded.append(spr)


# T201: how much of the rim he wears among the party, and the pictures that stand over his. [0, []] without them.
func in_the_crowd(body: Vector2, feet: float) -> Array:
	var over: Array = []
	var near := false
	if game.party.here.is_empty():
		return [0.0, over]
	for list: Array in [game.npcs, game.monsters]:
		for n: Dictionary in list:
			var off: int = game.cheb(n["pos"] - game.player)
			near = near or (n.get("kind", "") == "mate" and off <= int(CROWD["near"]))
			var spr: Sprite2D = n["spr"]
			if off > int(CROWD["over"]) or not n.get("alive", true) or n.get("boss", false) or not spr.visible or spr.position.y <= feet:
				continue
			if Rect2(spr.position + spr.offset * spr.scale, spr.region_rect.size * spr.scale).intersects(Rect2(body - Vector2(14, 34), Vector2(28, 68))):
				over.append(spr)
	if not over.is_empty():
		return [1.0, over]
	if near and game.party.fight.foes().any(func(m: Dictionary) -> bool: return game.cheb(m["pos"] - game.player) <= int(CROWD["near"])):
		return [float(CROWD["fight"]), over]
	return [float(CROWD["faint"]) if near else 0.0, over]


# The thin pale rim round the hero while a boss covers him (rim.gdshader; owner, 2026-12-26), as open as the window: a copy of his picture that sorts just in
# front of the bosses over him, so his whole outline is seen, also where their fur is solid.
func show_rim(over: Array, much: float) -> void:
	var on := much > 0.0 and (not over.is_empty() or crowd_rim > 0.0) and game.hero.visible and game.hero.texture != null and game.hero.self_modulate.a > 0.01 and not game.hero_dead
	if hero_rim == null:
		if not on:
			return
		hero_rim = Sprite2D.new()
		hero_rim.material = ShaderMaterial.new()
		(hero_rim.material as ShaderMaterial).shader = RimShader
		game.actors.add_child(hero_rim)
	hero_rim.visible = on
	if not on:
		return
	for prop: String in Fx.HERO_LOOK:
		hero_rim.set(prop, game.hero.get(prop))
	var y := game.hero.position.y
	for spr: Sprite2D in over:
		y = maxf(y, spr.position.y + 0.5)
	hero_rim.position = Vector2(game.hero.position.x, y)
	hero_rim.offset = game.hero.offset + (game.hero.position - hero_rim.position).rotated(-game.hero.rotation) / game.hero.scale
	var size := game.hero.texture.get_size()
	var r := game.hero.region_rect
	var mat := hero_rim.material as ShaderMaterial
	mat.set_shader_parameter("frame", Vector4(r.position.x / size.x, r.position.y / size.y, r.end.x / size.x, r.end.y / size.y))
	mat.set_shader_parameter("much", much)


func update_floaters(delta: float) -> void:
	for i in range(game.floaters.size() - 1, -1, -1):
		game.floaters[i]["age"] += delta
		if game.floaters[i]["age"] > 1.0:
			game.floaters.remove_at(i)
	for gi: Dictionary in game.ground_items:
		gi["age"] += delta
	for i in range(game.fire_rings.size() - 1, -1, -1):
		game.fire_rings[i]["age"] += delta
		if game.fire_rings[i]["age"] > 0.5:
			game.fire_rings.remove_at(i)
	for i in range(game.bolts.size() - 1, -1, -1):
		game.bolts[i]["age"] += delta
		if game.bolts[i]["age"] > 0.25:
			game.bolts.remove_at(i)
	for i in range(game.flashes.size() - 1, -1, -1):
		game.flashes[i]["age"] += delta
		if game.flashes[i]["age"] > 0.4:
			game.flashes.remove_at(i)


func update_lights() -> void:
	var amb: Color = game.daynight.ambient() if game.map_def.get("day_night", false) else game.crystals.air(game.map_def.get("ambient", Color.WHITE))
	var grade: Dictionary = game.map_def.get("grade", {})
	game.light_mat.set_shader_parameter("saturation", grade.get("saturation", 1.0))
	game.light_mat.set_shader_parameter("contrast", grade.get("contrast", 1.0))
	game.light_mat.set_shader_parameter("brightness", grade.get("brightness", 1.0))
	var gt: Color = grade.get("tint", Color.WHITE)
	game.light_mat.set_shader_parameter("tint", Vector3(gt.r, gt.g, gt.b))
	game.light_mat.set_shader_parameter("vignette", grade.get("vignette", 0.0))
	game.light_mat.set_shader_parameter("palette", game.inv.palette)
	game.daynight.fade_glows(game.lamp_glows if game.map_def.get("day_night", false) else [])
	var daylight := amb.r >= 0.99 and amb.g >= 0.99 and amb.b >= 0.99
	var xf := game.get_viewport().get_canvas_transform()
	var vs := game.get_viewport().get_visible_rect().size
	var now := Time.get_ticks_msec() / 1000.0
	var ls := PackedVector4Array()
	var cs := PackedVector4Array()
	var pool := [0.0]   # T146: a light's warm pool on the stone round it (lighting.gdshader: colors[i].a), set round a call
	var add := func(world: Vector2, radius: float, strength: float, col: Color) -> void:
		var p: Vector2 = xf * world
		radius *= game.camera.zoom.x     # T128: the still is taken zoomed out
		var high := radius / 1.5         # (the shader squashes a light to this: one past it lights nothing on the screen, and took a place)
		if daylight or ls.size() >= MAX_LIGHTS or p.x < -radius or p.y < -high or p.x > vs.x + radius or p.y > vs.y + high:
			return
		ls.append(Vector4(p.x, p.y, radius, strength))
		cs.append(Vector4(col.r, col.g, col.b, pool[0]))
	if not daylight:      # (2027-01-02: by day every one of them was worked out and none kept)
		gather_lights(add, pool, now)
	var count := ls.size()
	while ls.size() < MAX_LIGHTS:
		ls.append(Vector4.ZERO)
		cs.append(Vector4.ZERO)
	game.light_mat.set_shader_parameter("ambient", Vector3(amb.r, amb.g, amb.b))
	game.light_mat.set_shader_parameter("view_size", vs)
	game.light_mat.set_shader_parameter("count", count)
	game.light_mat.set_shader_parameter("lights", ls)
	game.light_mat.set_shader_parameter("colors", cs)


# Every light near the screen, to `add`; pool[0] is set round a call for the warm pool on the stone beside it.
func gather_lights(add: Callable, pool: Array, now: float) -> void:
	# The hero's light first so it is never dropped.
	var own: Dictionary = game.light.now()      # T211: what he carries (light.gd)
	add.call(game.grid_to_screen(game.draw_grid) + Vector2(0, -20), float(own["reach"]), float(own["strength"]) * (1.0 if game.crystals.look.is_empty() else game.crystals.HERO), own["colour"])
	game.fx.add_lights(add)
	for m: Dictionary in game.monsters:
		if m["cast"] != null:
			var c: Dictionary = m["cast"]
			var k: float = 1.0 - c["t"] / game.mobs.BOSS_CAST_TIME
			var mid := Vector2.ZERO
			for t: Vector2i in c["tiles"]:
				mid += Vector2(t)
			mid /= maxf(1.0, c["tiles"].size())
			add.call(game.grid_to_screen(mid), 260.0, 0.4 + 0.6 * k, Color(1.0, 0.4, 0.1))
	for f: Dictionary in game.flashes:
		var mid := Vector2.ZERO
		for t: Vector2i in f["tiles"]:
			mid += Vector2(t)
		mid /= maxf(1.0, f["tiles"].size())
		add.call(game.grid_to_screen(mid), 300.0, 1.5 * (1.0 - f["age"] / 0.4), Color(1.0, 0.7, 0.3))
	var stair: Array = game.map_def.get("stair_light", [])   # T146: the way down lit: [colour, radius, strength, pool]
	var day: Array = game.map_def.get("way_light", [])      # T191: the daylight down the way out's steps, on a first floor
	for p: Dictionary in game.portals:
		if p.get("day", false) and not day.is_empty():
			pool[0] = float(day[3])
			add.call(game.grid_to_screen(Vector2(p["tile"]) + Vector2(0, -0.5)) + Vector2(0, -34), float(day[1]), float(day[2]), day[0])
			pool[0] = 0.0
		if game.portal_marked(p) and (game.cleared or not p.get("needs_clear", false)):
			if stair.is_empty():
				add.call(game.grid_to_screen(Vector2(p["tile"])), 200.0, 0.9, p["color"])
			else:   # on the door's arch, up-screen of the stair's floor tile
				pool[0] = float(stair[3])
				add.call(game.grid_to_screen(Vector2(p["tile"])) + Vector2(0, -56), float(stair[1]), float(stair[2]), stair[0])
				pool[0] = 0.0
	var tl: Array = game.map_def.get("torch_light", [Color(1.0, 0.7, 0.4), 280.0, 0.95])   # T136: a floor's own torchlight
	for tc: Dictionary in game.torches:
		if tc.has("light"):      # crystals.gd: a steady light, slowly breathing: [radius, strength, colour, pool]
			var cl: Array = tc["light"]
			var br: float = game.crystals.breath(tc["pos"], now)
			pool[0] = float(cl[3]) * br
			add.call(tc["pos"], float(cl[0]), float(cl[1]) * br, cl[2])
			pool[0] = 0.0
			continue
		var tf := 0.85 + 0.1 * sin(now * 13.0 + tc["phase"]) + 0.05 * sin(now * 7.3 + tc["phase"] * 2.0)
		pool[0] = float(game.map_def.get("torch_pool", 0.0)) * tf   # T146: the stone round the sconce lit warm
		add.call(tc["pos"], float(tl[1]), float(tl[2]) * tf, tl[0])
		pool[0] = 0.0
	for ml: Dictionary in game.map_lights:
		var mf := 0.9 + 0.07 * sin(now * 9.0 + ml["phase"]) + 0.03 * sin(now * 5.1 + ml["phase"] * 2.0)
		if ml["night"]:      # T207: as far in as the lanterns' glass (daynight.gd fade_glows), and not a flame
			mf = 1.0 - game.daynight.shadow_strength()
			if mf <= 0.01:
				continue
		add.call(ml["pos"], ml["radius"], ml["strength"] * mf, ml["colour"])
	if game.map_def.get("day_night", false) and game.daynight.lamps_on():
		for lp: Vector2 in game.lamps:
			add.call(lp, 300.0, 0.9, Color(1.0, 0.75, 0.42))
		for dl: Vector2 in game.door_lamps:
			add.call(dl + Vector2(0, 40), 200.0, 0.7, DayNight.LAMP_COLOUR)
	for gi: Dictionary in game.ground_items:
		var r: String = Inventory.info(gi["id"]).get("rarity", "common")
		if r != "common":
			add.call(game.grid_to_screen(Vector2(gi["tile"])), 120.0 if r == "rare" else 80.0, 0.7, Inventory.rarity_color(gi["id"]))
	var gc: Color = game.map_def.get("glow_light", Color(1.0, 0.45, 0.12))
	var gp: float = game.map_def.get("glow_power", 1.0)       # T146: the Cinder Galleries' seams red through the dark
	var sh: Array = game.map_def.get("shimmer", [Color(0.55, 0.8, 0.85), 0.3])
	for g: Dictionary in game.glows:
		var ph: float = g["phase"]
		if g.get("shim", false):   # T146: the water throwing a faint moving shimmer on the stone round it
			var w := 0.55 + 0.45 * sin(now * 2.1 + ph) * sin(now * 1.3 + ph * 1.7)
			add.call(game.grid_to_screen(Vector2(g["tile"])) + Vector2(14.0 * sin(now * 0.9 + ph), 6.0 * cos(now * 0.7 + ph)), 150.0, float(sh[1]) * w, sh[0])
			continue
		var fl := 0.8 + 0.2 * sin(now * 7.0 + ph) * sin(now * 2.3 + ph)
		var big: bool = g["vent"]
		add.call(game.grid_to_screen(Vector2(g["tile"])), 220.0 if big else 120.0, (0.9 if big else 0.55) * fl * gp, gc)
	for n: Dictionary in game.npcs:      # T211: the party's candle ends, last, so the first to be dropped
		if n.get("kind", "") == "mate" and n.get("alive", true) and (n["spr"] as Sprite2D).visible:
			add.call((n["spr"] as Sprite2D).position + Vector2(0, -20), float(Lights.MATE["reach"]), float(Lights.MATE["strength"]), Lights.MATE["colour"])


# Per-frame effects on the ground: embers, loot, portals, telegraphs, shadows, target.
func draw_fx(ci: CanvasItem) -> void:
	if game.ground.is_empty():
		return
	var centre := game.grid_to_screen(game.draw_grid)
	var now_s := Time.get_ticks_msec() / 1000.0
	for g: Dictionary in game.glows:
		if g.get("shim", false):
			continue
		var c := game.grid_to_screen(Vector2(g["tile"]))
		if absf(c.x - centre.x) > 760 or absf(c.y - centre.y) > 460:
			continue
		var src: Rect2 = game.theme["region"][g["tex"]]
		var fl := 0.75 + 0.25 * sin(now_s * 7.0 + g["phase"])
		var size: Vector2 = src.size * (1.4 if g["vent"] else 1.0)
		ci.draw_texture_rect_region(game.theme["atlas"], Rect2(c - size * 0.5, size), src, Color(1.0, 1.0, 1.0, fl))

	for gi: Dictionary in game.ground_items:
		var c := game.grid_to_screen(Vector2(gi["tile"]))
		if absf(c.x - centre.x) > 760 or absf(c.y - centre.y) > 460:
			continue
		var age: float = gi["age"]
		var hop := -sin(clampf(age / 0.35, 0.0, 1.0) * PI) * 30.0
		var r: String = Inventory.info(gi["id"]).get("rarity", "common")
		if r != "common":
			var col := Inventory.rarity_color(gi["id"])
			col.a = 0.3 + 0.15 * sin(now_s * 4.0)
			ci.draw_colored_polygon(game.diamond(c, 0.6), col)
		var tex := game.item_icon(gi["id"])
		if tex != null:
			ci.draw_texture_rect(tex, Rect2(c + Vector2(-22, -34 + hop), Vector2(44, 44)), false)
		else:
			ci.draw_circle(c + Vector2(0, -12 + hop), 10, Inventory.rarity_color(gi["id"]))

	var now := Time.get_ticks_msec() / 1000.0
	for p: Dictionary in game.portals:
		if not game.portal_marked(p) or (p.get("needs_clear", false) and not game.cleared):
			continue
		var pc := game.grid_to_screen(Vector2(p["tile"]))
		if absf(pc.x - centre.x) > 760 or absf(pc.y - centre.y) > 460:
			continue     # T60: only portals on screen
		var col: Color = p["color"]
		if p.get("stair", false):    # T70: no ring; a flight of steps going down (>) or up (<)
			for i in 4:
				var sp := game.diamond(pc + Vector2(0, (6 * i - 10) * (1 if p.get("down", true) else -1)), 0.5 - 0.09 * i)
				ci.draw_colored_polygon(sp, Color(col, 0.30 + 0.12 * i))
			continue
		for i in 3:
			var k := fmod(now * 0.8 + i / 3.0, 1.0)
			var ring := col
			ring.a = 1.0 - k
			var pts := game.diamond(pc, 0.25 + 0.75 * k)
			pts.append(pts[0])
			ci.draw_polyline(pts, ring, 3.0)
		ci.draw_colored_polygon(game.diamond(pc, 0.35), Color(col, 0.6))

	for m: Dictionary in game.monsters:
		if m["cast"] == null:
			continue
		var c: Dictionary = m["cast"]
		var pulse: float = 0.25 + 0.2 * sin(now * 14.0) + 0.35 * (1.0 - c["t"] / game.mobs.BOSS_CAST_TIME)
		for t: Vector2i in c["tiles"]:
			var pts := game.diamond(game.grid_to_screen(Vector2(t)), 0.92)
			ci.draw_colored_polygon(pts, Color(0.95, 0.25, 0.05, pulse))
			pts.append(pts[0])
			ci.draw_polyline(pts, Color(1.0, 0.6, 0.2, 0.9), 2.0)
	for f: Dictionary in game.flashes:
		var a: float = 0.8 * (1.0 - f["age"] / 0.4)
		for t: Vector2i in f["tiles"]:
			ci.draw_colored_polygon(game.diamond(game.grid_to_screen(Vector2(t))), Color(1.0, 0.75, 0.3, a))

	var tp := game.diamond(game.grid_to_screen(Vector2(game.target)))
	tp.append(tp[0])
	ci.draw_polyline(tp, Color(0.9, 0.8, 0.2), 2.0)

	for fr: Dictionary in game.fire_rings:
		var k: float = fr["age"] / 0.5
		var pts := game.diamond(game.grid_to_screen(game.draw_grid), (float(fr["range"]) * 2.0 + 1.0) * k)
		pts.append(pts[0])
		ci.draw_polyline(pts, Color(1.0, 0.55, 0.15, 1.0 - k), 6.0)
		ci.draw_polyline(pts, Color(1.0, 0.9, 0.5, 1.0 - k), 2.0)
	for b: Dictionary in game.bolts:
		var a: float = 1.0 - b["age"] / 0.25
		var bc: Color = b.get("col", Color(0.8, 0.9, 1.0))
		ci.draw_line(b["from"], b["to"], Color(bc.r, bc.g, bc.b, a), 4.0)
		ci.draw_line(b["from"], b["to"], Color(1, 1, 1, a), 1.5)
	for n: Dictionary in game.npcs:
		if game.cheb(n["pos"] - game.player) > 16:
			continue
		var nudge: Vector2 = game.NPC_TYPES[n["kind"]].get("nudge", Vector2.ZERO)    # under the pianist's bench
		if n.has("mtype"):     # T130: a turned one, as the foe it was
			game.mobs.foot_shade(ci, n, n["mtype"])
			continue
		ci.draw_set_transform(game.grid_to_screen(n["draw"] + nudge), 0.0, Vector2(1.0, 0.5))
		ci.draw_circle(Vector2.ZERO, float(game.NPC_TYPES[n["kind"]].get("blob", 22.0)), Color(0, 0, 0, 0.3))
	ci.draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)
	for m: Dictionary in game.monsters:
		var mspr: Sprite2D = m["spr"]
		if not m["alive"] and not mspr.visible:
			continue
		if game.cheb(m["pos"] - game.player) > 16:
			continue
		var sc: float = m["scale"]
		var mc := game.grid_to_screen(m["draw"])
		game.mobs.foot_shade(ci, m, m["type"])
		ci.draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)
		if m["alive"] and not mspr.visible:
			ci.draw_circle(mc + Vector2(0, -28 * sc), 24.0 * sc, (MonsterTypes.TYPES[m["type"]]["tint"] as Color) * Color(0.9, 0.5, 0.1))
	ci.draw_set_transform(centre, 0.0, Vector2(1.0, 0.5))
	ci.draw_circle(Vector2.ZERO, 24.0, Color(0, 0, 0, 0.35))
	ci.draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)
	if not game.hero.visible:
		ci.draw_circle(centre + Vector2(0, -16), 18, Color(0.8, 0.2, 0.2))


func draw_overlay() -> void:
	var font := ThemeDB.fallback_font
	var view_c := game.grid_to_screen(game.draw_grid)
	var half := Edges.view(game).size * 0.5
	for p: Dictionary in game.portals:
		if not game.portal_marked(p) or (p.get("needs_clear", false) and not game.cleared):
			continue
		if p.get("stair", false) and game.cheb(p["tile"] - game.player) > STAIR_LABEL:
			continue     # T70: a stair names itself only close by
		var pc := game.grid_to_screen(Vector2(p["tile"])) + Vector2(-120, -70)
		if absf(pc.x + 120 - view_c.x) > half.x + 160 or absf(pc.y + 70 - view_c.y) > half.y + 140:
			continue     # T60: only labels on screen
		game.overlay.draw_string_outline(font, pc, p["label"], HORIZONTAL_ALIGNMENT_CENTER, 240, 22, 6, Color.BLACK)
		game.overlay.draw_string(font, pc, p["label"], HORIZONTAL_ALIGNMENT_CENTER, 240, 22, p["color"])
	# Loot names; labels that would overlap are stacked upwards.
	var placed: Array[Rect2] = []
	for gi: Dictionary in game.ground_items:
		if game.cheb(gi["tile"] - game.player) > LABEL_RANGE:
			continue
		var gold: bool = gi["id"] == "gold"
		var text: String = "%d gold" % gi["gold"] if gold else Inventory.info(gi["id"])["name"]
		var col := Color(1.0, 0.82, 0.35) if gold else Inventory.rarity_color(gi["id"])
		var w := font.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, 17).x + 8
		var r := Rect2(game.grid_to_screen(Vector2(gi["tile"])) + Vector2(-w * 0.5, -56), Vector2(w, 21))
		var moved := true
		while moved:
			moved = false
			for other in placed:
				if other.intersects(r):
					r.position.y = other.position.y - 22
					moved = true
		placed.append(r)
		game.overlay.draw_rect(r, Color(0, 0, 0, 0.45))
		var lp := r.position + Vector2(4, 16)
		game.overlay.draw_string_outline(font, lp, text, HORIZONTAL_ALIGNMENT_LEFT, -1, 17, 4, Color.BLACK)
		game.overlay.draw_string(font, lp, text, HORIZONTAL_ALIGNMENT_LEFT, -1, 17, col)
	for n: Dictionary in game.npcs:
		if game.cheb(n["pos"] - game.player) > 9 or not game.NPC_TYPES[n["kind"]].get("label", true) or (n["kind"] == "captain" and game.crew.whose != ""):      # (no names over the party's heads, nor over her Captain's)
			continue
		var nc := game.grid_to_screen(n["draw"] + game.NPC_TYPES[n["kind"]].get("nudge", Vector2.ZERO)) + Vector2(-80, -150)
		var ncol: Color = game.NPC_TYPES[n["kind"]]["col"]
		game.overlay.draw_string_outline(font, nc, n["name"], HORIZONTAL_ALIGNMENT_CENTER, 160, 17, 5, Color.BLACK)
		game.overlay.draw_string(font, nc, n["name"], HORIZONTAL_ALIGNMENT_CENTER, 160, 17, ncol)
	for n: Dictionary in game.crew.turned():   # T130: a turned one's draining bar, its name in the same colour
		var tc := game.grid_to_screen(n["draw"]) + Vector2(0, -110 * float((n["spr"] as Sprite2D).scale.y))
		game.overlay.draw_string_outline(font, tc + Vector2(-80, -6), n["name"], HORIZONTAL_ALIGNMENT_CENTER, 160, 15, 4, Color.BLACK)
		game.overlay.draw_string(font, tc + Vector2(-80, -6), n["name"], HORIZONTAL_ALIGNMENT_CENTER, 160, 15, game.turned_bar)
		game.overlay.draw_rect(Rect2(tc + Vector2(-28, 0), Vector2(56, 7)), Color(0.1, 0.1, 0.1))
		game.overlay.draw_rect(Rect2(tc + Vector2(-28, 0), Vector2(56 * clampf(float(n["hp"]) / float(n["hp_max"]), 0.0, 1.0), 7)), game.turned_bar)
	for m: Dictionary in game.monsters:
		if not m["alive"] or m["boss"] or game.cheb(m["pos"] - game.player) > 18:
			continue
		var sc: float = m["scale"]
		var mc := game.grid_to_screen(m["draw"]) + Vector2(0, -110 * sc)
		var frac := float(m["hp"]) / float(m["maxhp"])
		if frac >= 1.0 and MonsterTypes.TYPES[m["type"]].get("bare", false):      # T209: the flood falls at a blow: a dozen full bars hid it
			continue
		if m["elite"]:
			var en: String = "%s %s" % [MonsterTypes.ELITE["prefix"], MonsterTypes.TYPES[m["type"]]["name"]]
			game.overlay.draw_string_outline(font, mc + Vector2(-80, -6), en, HORIZONTAL_ALIGNMENT_CENTER, 160, 15, 4, Color.BLACK)
			game.overlay.draw_string(font, mc + Vector2(-80, -6), en, HORIZONTAL_ALIGNMENT_CENTER, 160, 15, Color(1.0, 0.8, 0.4))
		game.overlay.draw_rect(Rect2(mc + Vector2(-28, 0), Vector2(56, 7)), Color(0.1, 0.1, 0.1))
		game.overlay.draw_rect(Rect2(mc + Vector2(-28, 0), Vector2(56 * frac, 7)), Color(0.8, 0.15, 0.15))
	if not game.hero_dead:
		var centre := game.grid_to_screen(game.draw_grid)
		var hf := float(game.hero_hp) / game.max_hp()
		game.overlay.draw_rect(Rect2(centre + Vector2(-28, -108), Vector2(56, 7)), Color(0.1, 0.1, 0.1))
		game.overlay.draw_rect(Rect2(centre + Vector2(-28, -108), Vector2(56 * hf, 7)), Color(0.2, 0.75, 0.2))
	for fl: Dictionary in game.floaters:
		var rise: float = fl["age"] * 40.0
		var col: Color = fl["col"]
		col.a = 1.0 - fl["age"]
		var fsize := 20 if fl.get("small", false) else 30
		if fl.get("small", false):      # T202: solid, then gone: half faded, a small grey number reads as dirt
			col.a = 1.0 - smoothstep(0.6, 0.85, float(fl["age"]))
		if fl.get("pop", false):
			fsize = roundi(30.0 * lerpf(1.6, 1.0, clampf(fl["age"] / 0.15, 0.0, 1.0)))
		game.overlay.draw_string(font, fl["pos"] + Vector2(fl["aside"] - 20.0, -rise), fl["text"], HORIZONTAL_ALIGNMENT_LEFT, -1, fsize, col)
