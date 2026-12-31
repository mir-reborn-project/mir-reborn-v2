# The Swordmaster's film (owner request, 2026-12-25): short set fights, one blow each, played at 60 frames a second and
# written down frame by frame for tools/fight_check.py. Not in run_all.sh: it measures, it never fails.
#   godot --headless --path . --fixed-fps 60 -s tools/tests/fight_film.gd           the numbers only (seconds)
#   with xvfb-run -a -s "-screen 0 1280x720x24", --rendering-driver opengl3 --resolution 1280x720 instead of --headless: the pictures too
# FILM_DIR=<dir> takes <id>.json and <id>/<frame>.png (every other frame); FILMS="strike_sword,bite_fox" picks some (all).
# The hero stands on one tile of the arena, the foe on the next, held still. "strike": he is tapped, one blow lands;
# "bite": the foe winds up and strikes him; "kill": his blow kills it; "spell": the ability is used on it;
# "crew": the foe strikes the Captain or one of his sailors, who stands between it and the hero.
# T195, the hero struck: "trade" as he swings, "run" as he runs by, "mob" by six at once (bite_behind: his back to it).
extends SceneTree
const Builds := preload("res://data/builds.gd")
const FOES := ["fox", "skeleton", "drowned", "gnawer", "chitter", "crawler", "grubber", "hollow_mother"]
const LEAD := 12          # frames filmed before the tap
const LONG := {"strike": 84, "bite": 96, "slam": 150, "kill": 120, "spell": 96, "crew": 150, "trade": 84, "run": 84, "mob": 200}
const CROP := Vector2i(400, 330)
const TALLER := {"hollow_mother": 100}      # px more above him, for a foe the frame would cut off at the shoulders (T209)
const DARK := Color(0.16, 0.195, 0.235)      # the Drowned Crypts' "ambient"
var light := Color.WHITE  # the arena's own
var films: Array = []     # [id, build, weapon, foe, arms, kind, ability]
var g
var warm := 0.0
var n := -1               # the frame of the film now running
var log := {}
var foe: Dictionary
var played := {}
var dir := OS.get_environment("FILM_DIR")
var draws := DisplayServer.get_name() != "headless"


func _initialize() -> void:
	g = load("res://main.tscn").instantiate()
	root.add_child(g)
	for w: Array in [["sword", "reaper", "ashwood_sabre"], ["rusty", "reaper", "rusty_sword"], ["ash", "sniper", "rusty_sword"], ["salt", "blight", "dens_fang"]]:
		films.append(["strike_" + w[0], w[1], w[2], "skeleton", "sword", "strike", ""])
	for w: Array in [["hatchet", "reaper", "wreckers_hatchet"], ["fang", "reaper", "dens_fang"], ["cutlass", "reaper", "tidewardens_cutlass"], ["barrow", "reaper", "barrow_blade"],
			["bell", "reaper", "hollow_bell"], ["keeper", "reaper", "keepers_light"], ["rod", "sniper", "charred_rod"], ["candle", "sniper", "crypt_candle"],
			["hook", "blight", "marsh_hook"], ["tidebone", "blight", "tidebone_sceptre"]]:      # T198
		films.append(["strike_" + w[0], w[1], w[2], "skeleton", "sword", "strike", ""])
	for f: String in FOES:
		if f != "skeleton":
			films.append(["struck_" + f, "reaper", "ashwood_sabre", f, "", "strike", ""])
		films.append(["bite_" + f, "reaper", "ashwood_sabre", f, "sword", "bite", ""])
	films.append(["slam_hollow_mother", "reaper", "ashwood_sabre", "hollow_mother", "", "slam", ""])
	films.append(["bite_great", "reaper", "ashwood_sabre", "skeleton", "great", "bite", ""])
	# T196: the warning by day and in the Hollow Deep's dark (the arena is as dim as the Warrens), and a boss under a quarter of its health
	for f: Array in [["fox_day", "fox"], ["skeleton_day", "skeleton"], ["crawler_dark", "crawler"], ["enraged_dark", "hollow_mother"]]:
		films.append(["bite_" + f[0], "reaper", "ashwood_sabre", f[1], "sword", "bite", ""])
	films.append(["kill_skeleton", "reaper", "ashwood_sabre", "skeleton", "sword", "kill", ""])
	films.append(["kill_fox", "reaper", "ashwood_sabre", "fox", "", "kill", ""])
	for s: Array in [["cleave", "reaper"], ["sunder", "duellist"], ["shoulder_rush", "duellist"], ["firebolt", "sniper"], ["flashfire", "pyre"], ["salt_charm", "blight"], ["bitter_mark", "blight"]]:
		films.append(["spell_" + s[0], s[1], "", "skeleton", "sword", "spell", s[0]])
	for w: String in ["captain", "cutlass", "boarding_axe", "boat_hook"]:
		films.append(["crew_" + w, "drowned_lord", "", "skeleton", "axe", "crew", w])
	for f: Array in [["trade_fox", "fox", "trade"], ["trade_grubber", "grubber", "trade"], ["run_fox", "fox", "run"], ["mob_fox", "fox", "mob"], ["bite_behind", "fox", "bite"]]:
		films.append([f[0], "reaper", "ashwood_sabre", f[1], "", f[2], ""])
	var pick := OS.get_environment("FILMS")
	if pick != "":
		films = films.filter(func(f): return f[0] in pick.split(","))
	if dir == "":
		dir = "user://films"
	DirAccess.make_dir_recursive_absolute(dir)


func begin(f: Array) -> void:
	seed(7)
	Builds.apply(g, f[1], 15)
	for s in g.skills.settings:       # plain blows: no stone's, power's or second swing's extras
		g.skills.settings[s] = []
	g.inv.equipped["weapon"] = f[2] if f[2] != "" else g.inv.equipped["weapon"]
	g.inv.changed.emit()
	for m: Dictionary in g.monsters:
		(m["spr"] as Node).queue_free()
	g.monsters.clear()
	g.floaters.clear()
	g.ground_items.clear()    # the gold of a kill before
	g.smoulders.clear()       # Burning Ground of the film before
	g.blows_due.clear()
	g.abilities.clear()
	g.god_mode = false
	g.hero_dead = false
	g.hero_hp = g.max_hp()
	g.hero_mp = g.max_mp()
	g.attacking = false
	g.moving = false
	g.attack_target = null
	g.cast_t = 0.0
	g.hit_t = 0.0
	g.facing = "090"
	g.player = g.markers["S"] + Vector2i(0, 0)
	if f[5] == "run":
		g.player -= Vector2i(1, 0)
	g.target = g.player
	g.draw_grid = Vector2(g.player)
	if f[0] == "bite_behind":
		g.facing = "270"
	g.crew.clear()
	if f[5] == "crew":
		var who: Dictionary = g.crew.spawn("captain" if f[6] == "captain" else "sailor", g.player + Vector2i(1, -1), 1.0e9, 5000, 1.0, false)
		if f[6] != "captain":
			who["arms"] = f[6]
			g.crew.spawn("captain", g.player + Vector2i(-6, 6), 1.0e9, 5000, 1.0, false)     # they sink without him
		who["face"] = "090"
		who["shot_t"] = 1.0e9
		g.crew.raise_t = 1.0e9
	if f[5] == "mob":
		g.hero_hp = 100000
		for k in 5:
			var m: Dictionary = g.spawn_monster(f[3], g.player + [Vector2i(1, 1), Vector2i(-1, 1), Vector2i(-1, -1), Vector2i(0, 1), Vector2i(1, 0)][k])
			m["engaged"] = true
			m["maxhp"] = 5000
			m["hp"] = 5000
			m["face"] = g.dir_name(g.player - m["pos"])
			m["atk_t"] = (LEAD + 14.0 * (k + 1)) / 60.0
	foe = g.spawn_monster(f[3], g.player + (Vector2i(2, -2) if f[5] == "crew" else Vector2i(3, -1) if f[5] == "run" else Vector2i(1, -1)))
	foe["spr"].visible = true
	foe["dev"] = true
	foe["engaged"] = true
	foe["face"] = "270"
	foe["xp_mult"] = 0
	if foe.has("arms") and f[4] != "":
		foe["arms"] = f[4]
	foe["hp"] = 1 if f[5] == "kill" else 5000
	foe["maxhp"] = 5000
	foe["atk_t"] = 1.0e9
	foe["cast_cd"] = 1.0e9
	foe["called_cubs"] = true
	foe["enraged"] = "enraged" in f[0]
	(foe["spr"] as Sprite2D).modulate = g.mobs.monster_tint(foe)
	g.map_def = g.map_def.duplicate()
	g.map_def["ambient"] = DARK if "dark" in f[0] else Color.WHITE if "day" in f[0] else light
	played = g.sound.played.duplicate()
	log = {"id": f[0], "class": g.inv.hero_class, "weapon": g.hero_weapon_set, "foe": f[3], "arms": str(foe.get("arms", "")), "set": g.mobs.monster_set(foe), "arms_set": str(g.arms_of(foe).get("set", "")), "kind": f[5], "ability": f[6], "lead": LEAD + (60 if f[5] == "crew" else 0), "frames": []}
	n = 0
	print("film ", f[0])


func act(f: Array) -> void:
	match f[5]:
		"strike", "kill":
			g.tap_world(g.grid_to_screen(foe["draw"]) + Vector2(0, -40 * float(foe["scale"])))
			log["tapped"] = g.attack_target != null
		"bite", "crew", "trade", "mob":
			foe["atk_t"] = 0.0
		"run":
			g.target = g.player + Vector2i(6, 0)
			foe["pos"] = g.player + Vector2i(3, -1)      # it had come to him
			foe["draw"] = Vector2(foe["pos"])
			g.mobs.start_tell(foe, Vector2i(-1, 1))
		"slam":
			g.mobs.start_cast(foe)
		"spell":
			g.attack_target = foe
			g.attacking = true          # no plain swing in the way; let go on the next line's cast
			g.attacking = false
			log["tapped"] = g.use_ability(f[6])
			g.attack_target = null


func shape(s: Sprite2D) -> Array:
	return [s.texture.resource_path.get_file().get_basename() if s.texture != null else "", int(s.region_rect.position.x), int(s.region_rect.position.y),
		snappedf(s.position.x, 0.1), snappedf(s.position.y, 0.1), snappedf(s.offset.x, 0.1), snappedf(s.offset.y, 0.1),
		snappedf(s.scale.x, 0.001), snappedf(s.scale.y, 0.001), snappedf(s.rotation, 0.001)]


func _process(delta: float) -> bool:
	if n < 0:
		warm += delta
		if warm < 0.5:
			return false
		g.load_map("gym_arena", "S")
		g.hud.visible = false
		light = g.map_def["ambient"]
		begin(films[0])
		return false
	var f: Array = films[0]
	# what the frame just drawn shows (main.gd's own _process has run before this one's next)
	var heard := []
	for k in g.sound.played:
		if int(g.sound.played[k]) > int(played.get(k, 0)):
			heard.append(k)
	played = g.sound.played.duplicate()
	var there := is_instance_valid(foe["spr"])      # a body may be cleared away
	var c: Color = (foe["spr"] as Sprite2D).modulate if there else Color.BLACK
	var hc: Color = g.hero.modulate
	(log["frames"] as Array).append({"hero": shape(g.hero), "foe": shape(foe["spr"]) if there else ["", 0, 0, 0, 0, 0, 0, 0, 0, 0], "hero_col": [snappedf(hc.r, 0.01), snappedf(hc.g, 0.01), snappedf(hc.b, 0.01)],
		"foe_col": [snappedf(c.r, 0.01), snappedf(c.g, 0.01), snappedf(c.b, 0.01)], "foe_hp": foe["hp"], "hero_hp": g.hero_hp, "heard": heard,
		"cam": [snappedf(g.camera.position.x + g.camera.offset.x, 0.1), snappedf(g.camera.position.y + g.camera.offset.y, 0.1)], "alive": foe["alive"]})
	if draws and n % 2 == 0:
		var img := root.get_texture().get_image()
		var mid := Vector2i(img.get_width() / 2 + 48, img.get_height() / 2 - 50)
		DirAccess.make_dir_recursive_absolute(dir.path_join(f[0]))
		var more := Vector2i(0, TALLER.get(f[3], 0))
		img.get_region(Rect2i(mid - CROP / 2 - more, CROP + more)).save_png(dir.path_join(f[0]).path_join("%03d.png" % n))
	if n == int(log["lead"]):
		act(f)
	g.banner_queue.clear()
	g.banner_t = 0.0
	g.banner.text = ""
	if f[5] in ["strike", "kill"] and n > LEAD + 6 and g.attacking:
		g.attack_target = foe if not g.attack_hit_done else null      # one blow, then he stands
	elif f[5] == "trade" and n == LEAD + 16:      # so that it bites him in the middle of the swing
		g.tap_world(g.grid_to_screen(foe["draw"]) + Vector2(0, -40 * float(foe["scale"])))
	if f[5] in ["bite", "crew", "trade", "run"] and n > int(log["lead"]) + 2:
		foe["atk_t"] = 1.0e9
	n += 1
	if draws:
		RenderingServer.render_loop_enabled = n % 2 == 0      # only the frames that are saved are drawn (needs --fixed-fps)
	if n >= LEAD + int(LONG[f[5]]):
		var o := FileAccess.open(dir.path_join(f[0] + ".json"), FileAccess.WRITE)
		o.store_string(JSON.stringify(log))
		o.close()
		films.pop_front()
		if films.is_empty():
			print("PASS fight_film: ", dir)
			quit()
			return false
		begin(films[0])
	return false
