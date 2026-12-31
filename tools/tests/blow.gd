# The blow (owner, 2026-12-25; .claude/rules/feel.md): a hit counts when the blade is there, the foe gives and comes back,
# the hold costs the swing no time, and an ability hurts when its effect arrives; the hero gives to a blow too (T195).
#   godot --headless --path . --fixed-fps 60 -s tools/tests/blow.gd
extends SceneTree
const Builds := preload("res://data/builds.gd")
const MonsterTypes := preload("res://data/monster_types.gd")
var g
var bad: Array = []
var n := 0
var sheets := {}            # path -> its picture (looks)


func check(ok: bool, what: String) -> void:
	if not ok:
		bad.append(what)
		print("FAIL ", what)
	n += 1


# The tests share one save (run_all.sh): what was there before this one's level 15 heroes is put back at the end.
const FILES := ["user://save.json", "user://talents.json", "user://quests.json", "user://skills.json"]
var was := {}
func put_back() -> void:
	for f: String in FILES:
		if was.has(f):
			FileAccess.open(f, FileAccess.WRITE).store_string(was[f])
		elif FileAccess.file_exists(f):
			DirAccess.remove_absolute(f)


func _initialize() -> void:
	for f: String in FILES:
		if FileAccess.file_exists(f):
			was[f] = FileAccess.get_file_as_string(f)
	g = load("res://main.tscn").instantiate()
	root.add_child(g)
	_run()


func foe(at: Vector2i, hp := 100000, type := "skeleton") -> Dictionary:
	var m: Dictionary = g.spawn_monster(type, at)
	m["hp"] = hp
	m["maxhp"] = maxi(hp, 100000)
	m["atk_t"] = 1.0e9
	m["stun_t"] = 1.0e9
	m["cast_cd"] = 1.0e9
	if at != g.player:
		m["face"] = g.dir_name(g.player - at)
	return m


# A foe with its back to the hero: struck, it gives and leans and does not flinch.
func turned(at: Vector2i) -> Dictionary:
	var m := foe(at)
	m["face"] = g.dir_name(at - g.player)
	return m


func clear(build := "reaper") -> void:
	Builds.apply(g, build, 15)
	for s in g.skills.settings:
		g.skills.settings[s] = []
	for m: Dictionary in g.monsters:
		(m["spr"] as Node).queue_free()
	g.monsters.clear()
	g.floaters.clear()
	g.smoulders.clear()
	g.blows_due.clear()
	g.strikes_due.clear()
	g.abilities.clear()
	g.hero_dead = false
	g.hero_hp = g.max_hp()
	g.hero_mp = g.max_mp()
	g.attack_target = null
	g.attacking = false
	g.cast_t = 0.0
	g.hit_t = 0.0
	g.steady_t = 0.0
	g.hero_give = Vector2.ZERO
	g.hero_give_from = Vector2.ZERO
	g.player = g.markers["S"]
	g.target = g.player
	g.draw_grid = Vector2(g.player)


# Frames until the foe loses health (-1: not within `most`), and the hero's clip then.
func until_hurt(m: Dictionary, most := 90) -> int:
	var hp: int = m["hp"]
	for i in most:
		await process_frame
		if int(m["hp"]) < hp:
			return i + 1
	return -1


func _run() -> void:
	for i in 30:
		await process_frame
	g.load_map("gym_arena", "S")
	await process_frame
	check(is_equal_approx(g.fx.BLADE_T, g.BLOW_FRAME / g.ATTACK_FPS), "fx.gd and main.gd agree on when the blade is there")
	# a plain blow: on the blade's picture, held, the foe (his back to it: no flinch) pushed away and leaning, then back
	# where he stood
	clear()
	var m := turned(g.player + Vector2i(1, -1))
	await process_frame
	var spr: Sprite2D = m["spr"]
	var stood: Vector2 = spr.position
	g.attack_target = m
	var f: int = await until_hurt(m)
	check(absi(f - 11) <= 1, "the blow counts when the blade is there, 0.17 s in (%d frames)" % f)
	await process_frame
	check(spr.position.x > stood.x + 8.0 and spr.rotation > 0.1, "the foe gives, away from him (%.1f px, %.2f rad)" % [spr.position.x - stood.x, spr.rotation])
	var at: float = g.anim_time
	var held := 0
	while g.anim_time == at and held < 30:
		held += 1
		await process_frame
	check(held >= 3 and held <= 6, "his clip holds on the blow (%d frames)" % held)
	# five more blows: the hold costs no time, a swing is 19 frames of 30 a second as before
	await until_hurt(m)
	var gaps := []
	for k in 5:
		gaps.append(await until_hurt(m))
	var mean: float = gaps.reduce(func(a, b): return a + b, 0) / 5.0
	check(absf(mean - 38.0) < 0.5, "a swing takes as long as it did before the hold, 38 frames (%.1f)" % mean)
	g.attack_target = null
	for i in 40:
		await process_frame
	check(spr.position.is_equal_approx(stood) and spr.rotation == 0.0, "and it comes back to where it stood")
	# a foe on his other side gives the other way; a boss gives less
	clear()
	m = turned(g.player + Vector2i(-1, 1))
	await process_frame
	stood = m["spr"].position
	g.attack_target = m
	await until_hurt(m)
	await process_frame
	var plain: float = stood.x - m["spr"].position.x
	check(plain > 8.0 and m["spr"].rotation < -0.1, "a foe on his left gives to the left")
	clear()
	m = turned(g.player + Vector2i(-1, 1))
	m["boss"] = true
	await process_frame
	stood = m["spr"].position
	g.mobs.give_way(m, g.draw_grid)
	await process_frame
	check(stood.x - m["spr"].position.x < plain * 0.6 and stood.x > m["spr"].position.x, "a boss barely")
	m["boss"] = false
	# the flinch: every kind of foe, and the elites with a set of their own, play their Hit clip, thrown back in the held
	# frame, weapon and all, and are home before the next blow; pushed too, and no lean on top of it
	var kinds := []
	var sets := {}
	for type: String in MonsterTypes.TYPES:
		if MonsterTypes.TYPES[type].get("boss", false):
			continue
		for elite in [false, true]:
			var id: String = g.mobs.monster_set({"type": type, "elite": elite})
			if not sets.has(id):
				sets[id] = true
				kinds.append([type, elite])
	check(kinds.size() == 12, "twelve sets of foes (%s)" % [sets.keys()])
	for kind: Array in kinds:
		clear()
		m = foe(g.player + Vector2i(1, -1), 100000, kind[0])
		m["elite"] = kind[1]
		var type: String = g.mobs.monster_set(m)
		await process_frame
		stood = m["spr"].position
		for d in 8:
			var dir := "%03d" % (d * 45)
			check(g.sprite_meta(g.mobs.monster_set(m), "Hit", dir) != null, "%s has a flinch facing %s" % [type, dir])
			if m.has("arms"):
				check(g.sprite_meta(g.arms_of(m)["set"], "Hit", dir) != null, "and his weapon with him, facing %s" % dir)
		g.attack_target = m
		await until_hurt(m)
		await process_frame
		check(m["anim"] == "Hit" and m["spr"].rotation == 0.0, "%s flinches (%s)" % [type, m["anim"]])
		check(m["spr"].position.x > stood.x + 8.0, "and is pushed as well (%.1f px)" % (m["spr"].position.x - stood.x))
		g.attack_target = null
		var t := 0
		while m["anim"] == "Hit" and t < 90:
			t += 1
			await process_frame
		check(t >= 20 and t < 34 and m["anim"] == "Idle" and m["spr"].position.is_equal_approx(stood), "and is back in his stand before the next blow (%d frames)" % t)
	# struck on his way he stops, thrown back, then hurries on and is on his tile in time
	clear()
	m = foe(g.player + Vector2i(5, 0))
	m["stun_t"] = 0.0
	m["engaged"] = true
	m["move_t"] = 0.0
	m["home"] = m["pos"]
	for i in 12:
		await process_frame
	var on: Vector2 = m["draw"]
	var to_go: float = m["move_t"]
	check(m["anim"] == "Run" and to_go > 0.4, "a foe on his way (%s, %.2f s to go)" % [m["anim"], to_go])
	var tile: Vector2i = m["pos"]
	g.mobs.give_way(m, g.draw_grid)
	for i in 8:
		await process_frame
	check(m["anim"] == "Hit" and (m["draw"] as Vector2).is_equal_approx(on), "struck, he stops")
	var ran := 0
	var most := 0.0
	while m["pos"] == tile and ran < 60:
		var was: Vector2 = m["draw"]
		await process_frame
		ran += 1
		most = maxf(most, was.distance_to(m["draw"]) * 60.0)
	check(m["anim"] == "Run" and (m["draw"] as Vector2).distance_to(Vector2(tile)) < 0.12, "then he runs on and is there in time (%.2f off)" % (m["draw"] as Vector2).distance_to(Vector2(tile)))
	check(most < 3.0, "and does not dart (%.1f tiles a second)" % most)
	# struck again as he comes up he is thrown back anew; the crew's blows, a boss and a wind-up know no flinch
	clear()
	m = foe(g.player + Vector2i(1, -1))
	await process_frame
	g.mobs.give_way(m, g.draw_grid)
	for i in 20:
		await process_frame
	var late: float = m["anim_t"]
	g.mobs.give_way(m, g.draw_grid)
	await process_frame
	check(m["anim"] == "Hit" and late > 0.15 and float(m["anim_t"]) < 0.02, "a second blow throws him back anew (%.2f, %.2f)" % [late, m["anim_t"]])
	clear()
	m = foe(g.player + Vector2i(1, -1))
	await process_frame
	g.mobs.give_way(m, g.draw_grid, 0.5, false)
	await process_frame
	check(m["anim"] == "Idle" and m["spr"].rotation != 0.0, "a sailor's blow only pushes")
	m["boss"] = true
	g.mobs.give_way(m, g.draw_grid)
	await process_frame
	check(m["anim"] == "Idle", "a boss does not flinch")
	m["boss"] = false
	# a flinch throws him backwards: struck from behind (he has turned on the crew) he only leans away
	clear()
	m = foe(g.player + Vector2i(1, -1))
	m["face"] = "090"
	await process_frame
	g.mobs.give_way(m, g.draw_grid)
	await process_frame
	check(m["anim"] == "Idle" and m["spr"].rotation > 0.1, "struck from behind he leans away")
	clear()
	m = foe(g.player + Vector2i(1, -1))
	await process_frame
	g.mobs.give_way(m, g.draw_grid)
	for i in 4:
		await process_frame
	g.mobs.give_way(m, g.draw_grid + Vector2(2, -2), 0.5, false)
	await process_frame
	check(m["anim"] == "Hit" and m["give_soft"], "the crew's push does not cut his flinch short")
	await crew_struck()
	# a killed foe stays where it was pushed, upright once down
	clear()
	m = foe(g.player + Vector2i(1, -1), 1)
	await process_frame
	stood = m["spr"].position
	g.attack_target = m
	for i in 60:
		await process_frame
	check(not m["alive"] and m["spr"].position.x > stood.x + 8.0 and m["spr"].rotation == 0.0, "a killed foe stays pushed")
	# a foe winding up goes on with it
	clear()
	m = foe(g.player + Vector2i(1, -1))
	m["stun_t"] = 0.0
	g.mobs.start_tell(m, g.player - m["pos"])
	var a0: float = m["anim_t"]
	g.mobs.give_way(m, g.draw_grid)
	for i in 3:
		await process_frame
	check(m["biting"] and m["anim"] == "Attack" and m["anim_t"] > a0 + 0.03, "a blow does not stop a wind-up")
	# the abilities: nothing the instant it is pressed, then the hurt with the effect
	var want := {"cleave": ["reaper", 1, 0.17], "sunder": ["duellist", 1, 0.2], "shoulder_rush": ["duellist", 3, 0.17], "firebolt": ["sniper", 5, 0.32],
		"flashfire": ["pyre", 1, 0.3], "salt_charm": ["blight", 5, 0.45]}
	for id: String in want:
		clear(want[id][0])
		m = foe(g.player + Vector2i(1, -1) * int(want[id][1]))
		await process_frame
		g.attack_target = m
		var hp: int = m["hp"]
		check(g.use_ability(id) and int(m["hp"]) == hp and not g.blows_due.is_empty(), "%s: nothing at the press" % id)
		var t: float = float(g.blows_due[0]["t"])
		g.attack_target = null
		f = await until_hurt(m)
		check(absf(t - float(want[id][2])) < 0.06 and absf(f / 60.0 - t) < 0.04, "%s hurts as it arrives (%.2f s, due %.2f)" % [id, f / 60.0, t])
	# Flashfire's wave: the near foe before the far one
	clear("pyre")
	var near := foe(g.player + Vector2i(1, 0))
	var far := foe(g.player + Vector2i(g.talents.flash_range(), 0))
	g.use_ability("flashfire")
	var due := {}
	for b: Dictionary in g.blows_due:
		due[b["m"]["pos"]] = b["t"]
	check(due.size() == 2 and due[near["pos"]] + 0.1 < due[far["pos"]], "the wave reaches the near foe first (%s)" % [due.values()])
	# a foe that dies first is not struck again; none lands once he is dead or gone
	clear("sniper")
	m = foe(g.player + Vector2i(4, 0))
	g.use_ability("firebolt")
	g.mobs.kill_monster(m, false)
	hp_clear(m)
	g.land_blows()
	check(int(m["hp"]) == 7 and g.blows_due.is_empty(), "a bolt at a foe already dead does nothing")
	clear("sniper")
	m = foe(g.player + Vector2i(4, 0))
	g.use_ability("firebolt")
	g.load_map("gym_arena", "S")
	check(g.blows_due.is_empty(), "a map load drops what was in the air")
	crab()
	await bites()
	await warned()
	await hero_struck()
	put_back()
	print("PASS blow: %d checks" % n if bad.is_empty() else "FAIL blow: %s" % [bad])
	quit(0 if bad.is_empty() else 1)


# The crab's shell is over its tile, and its shadow (owner, 2026-12-26).
func crab() -> void:
	for id: String in ["limule", "limule_rare"]:
		var west: Array = g.Sprites.SPRITES[id]["Idle_270"]
		var east: Array = g.Sprites.SPRITES[id]["Idle_090"]
		check(west[4] > -34 and west[4] < -20 and absf(west[4] + east[4] + east[0]) <= 4.0, "%s: its shell is over its tile" % id)


# The frame of its sheet a foe shows.
func shown(m: Dictionary) -> int:
	var spr: Sprite2D = m["spr"]
	var own := str((m.get("bite", {}) as Dictionary).get("clip", ""))      # T209: a boss's cast may have a clip of its own
	var meta: Array = g.sprite_meta(g.mobs.monster_set(m), own if own != "" else str(g.arms_of(m).get("clip", "Attack")), m["face"])
	return int(spr.region_rect.position.y) / int(meta[1]) * int(meta[3]) + int(spr.region_rect.position.x) / int(meta[0])


func shown_crew(n: Dictionary) -> int:
	var spr: Sprite2D = n["spr"]
	var meta: Array = g.sprite_meta(n["set"], "Attack", n["face"])
	return int(spr.region_rect.position.y) / int(meta[1]) * int(meta[3]) + int(spr.region_rect.position.x) / int(meta[0])


# A foe's bite hurts as it reaches him (owner, 2026-12-26: "fix the foes' bites"): it draws back, holds, strikes; its claw, teeth or
# tail (or blade) is on him in the frame he is hurt, from every side; the warning is as long as it was and it goes home on its tile.
func bites() -> void:
	var T: Dictionary = MonsterTypes.TELL
	for type: String in ["fox", "cub", "gnawer", "chitter", "crawler", "grubber", "drowned", "skeleton sword", "skeleton axe", "skeleton great", "ember"]:
		var arm := type.get_slice(" ", 1) if " " in type else ""
		type = type.get_slice(" ", 0)
		var mt: Dictionary = MonsterTypes.TYPES[type]
		var how: Dictionary = MonsterTypes.ARMS[arm] if arm != "" else MonsterTypes.BITES[mt.get("set", "fox")]
		for side: Vector2i in [Vector2i(1, -1), Vector2i(1, 0), Vector2i(1, 1), Vector2i(0, 1), Vector2i(-1, 1), Vector2i(-1, 0), Vector2i(-1, -1), Vector2i(0, -1)]:
			clear()
			g.hero_hp = g.max_hp()
			var m := foe(g.player + side, 100000, type)
			var who := "%s %s at %s" % [type, arm, side]
			m["stun_t"] = 0.0
			if m.has("arms"):
				m["arms"] = arm
			await process_frame
			var full: int = g.hero_hp
			var home: Vector2 = g.grid_to_screen(m["draw"]) + Vector2(0, g.GROUND_DROP)
			var way: Vector2 = g.mobs.ahead(g.dir_name(-side))
			g.mobs.start_tell(m, -side)
			var wait := float(how.get("tell", mt.get("tell", T["boss_time"] if m["boss"] else T["time"]))) + float(T["longer"])
			var hurt := -1
			var held := 0
			var early := false
			var slid := 0.0     # how far the picture has moved or tilted before it strikes: not at all where the clip has its own wind-up
			for i in 90:
				await process_frame
				if g.hero_hp < full:
					hurt = i + 1
					break
				held += 1 if shown(m) == int(how["gather"]) or (how.get("keyed", false) and shown(m) == int(how["gather"]) - 1) else 0
				if shown(m) < int(how["gather"]):
					var spr: Sprite2D = m["spr"]
					slid = maxf(slid, spr.position.distance_to(home) + absf(spr.rotation) * 100.0)
				early = early or (shown(m) >= int(how["land"]) and wait - (i + 1) / 60.0 > 0.05)
			check(absf(hurt / 60.0 - wait) < 0.04, "%s: the warning is as long as it was (%.2f s, not %.2f)" % [who, hurt / 60.0, wait])
			check(absi(shown(m) - int(how["land"])) <= 1 and not early, "%s: hurt as it lands (frame %d of %d)" % [who, shown(m), how["land"]])
			check(held >= 6, "%s: it holds drawn back before it strikes (%d frames)" % [who, held])
			if how.get("keyed", false):
				check(slid < 0.5, "%s: its feet stay put while it winds up (%.1f px)" % [who, slid])
			if how.has("reach"):
				var off: Vector2 = (m["spr"] as Sprite2D).position - home
				var gone: float = off.length() / way.length() + float(how["reach"]) * float(m["scale"])
				var far: float = (g.grid_to_screen(m["draw"]) - g.grid_to_screen(g.draw_grid)).length() / way.length()
				check(gone > far - g.mobs.HERO_NEAR - 4.0, "%s: it reaches him (%.0f px of %.0f)" % [who, gone, far])
				check(off.length() <= g.mobs.DART_MOST + 1.0 and (off.length() < 1.0 or off.normalized().dot(way.normalized()) > 0.99), "%s: it darts at him, not aside" % who)
			for i in roundi(float(how["home"]) * 60.0) + 4:
				await process_frame
			check(not m["biting"] and ((m["spr"] as Sprite2D).position - home).length() < 0.5, "%s: it goes home on its tile" % who)
	clear()
	var d := foe(g.player + Vector2i(1, -1), 100000, "crawler")
	d["stun_t"] = 0.0
	g.mobs.start_tell(d, Vector2i(-1, 1))
	for i in 39:
		await process_frame
	var out: Vector2 = d.get("dart", Vector2.ZERO)
	g.mobs.kill_monster(d, false)
	for i in 20:
		await process_frame
	check(out.length() > 20.0 and (d["dart"] as Vector2).distance_to(out) < 6.0, "one killed in its dart lies where it was (%.0f px)" % out.length())
	g.mobs.revive_monster(d)
	check(not d.has("dart"), "one come back stands on its tile")
	clear()      # a boss's slam: she draws back over the whole warning and lands as it hurts
	g.hero_hp = g.max_hp()
	var b := foe(g.player + Vector2i(1, -1), 100000, "hollow_mother")
	b["stun_t"] = 0.0
	b["engaged"] = true
	b["called_cubs"] = true
	b["next_cast"] = "slam"
	await process_frame
	g.mobs.start_cast(b)
	var took := 0
	while g.hero_hp == g.max_hp() and took < 200:
		await process_frame
		took += 1
	check(absf(took / 60.0 - g.mobs.BOSS_CAST_TIME) < 0.05 and absi(shown(b) - int(MonsterTypes.BITES["vael"]["cast"]["land"])) <= 1, "a boss's slam lands as it hurts (%.2f s, frame %d)" % [took / 60.0, shown(b)])
	for i in 40:
		await process_frame
	check(not b["biting"], "and she gets up from it")


# T196: the warning is a glow over the foe's own colour that rises until the blow and is gone after it, bite or dodge; faint
# where its clip has its own wind-up (an enraged boss has a glow of his own); a flash in the middle of it goes back to the glow.
func warned() -> void:
	var T: Dictionary = MonsterTypes.TELL
	for type: String in ["fox", "gnawer", "chitter", "crawler", "grubber", "drowned", "skeleton", "hollow_mother"]:
		for how: String in ["bite", "dodge", "struck", "enraged", "killed"]:
			if how == "enraged" and type != "hollow_mother":
				continue
			clear()
			g.hero_hp = g.max_hp()
			var stood: Vector2i = g.player
			var m := foe(g.player + Vector2i(1, -1), 100000, type)
			var spr: Sprite2D = m["spr"]
			var who := "%s, %s" % [type, how]
			m["stun_t"] = 0.0
			m["enraged"] = how == "enraged"
			if m.has("arms"):
				m["arms"] = "axe"
			var own: Color = g.mobs.monster_tint(m)
			var keyed: bool = (g.arms_of(m) if m.has("arms") else MonsterTypes.BITES[MonsterTypes.TYPES[type].get("set", "fox")]).get("keyed", false)
			var glow: Color = own * (MonsterTypes.TYPES[type].get("rage_glow", MonsterTypes.ENRAGED["glow"]) if how == "enraged" else T["faint"] if keyed else T["strong"])
			spr.modulate = own
			await process_frame
			g.mobs.start_tell(m, Vector2i(-1, 1))
			var first: float = (spr.modulate.r - own.r) / (glow.r - own.r)
			check(absf(first - 0.3) < 0.01 and is_equal_approx(spr.scale.x, m["scale"]), "%s: it shows from the first frame, at its own size (%.2f of the glow)" % [who, first])
			if how == "dodge":
				g.player += Vector2i(-3, 3)
			var seen: Array[Color] = []
			var sizes: Array[float] = []
			var f := 0
			while m["tell_t"] > 0.0 and f < 120:
				seen.append(spr.modulate)
				sizes.append(spr.scale.x)
				f += 1
				if f == 12 and how == "struck":
					g.feedback.flash(spr, Color(1.8, 1.8, 1.8), own)
				if f == 20 and how == "killed":
					g.mobs.kill_monster(m, false)
				await process_frame
			var rises := true
			for i in range(1, seen.size()):
				rises = rises and (seen[i].r >= seen[i - 1].r - 0.001 or (how == "struck" and i > 11 and i < 23)) and sizes[i] >= sizes[i - 1] - 0.0001
			check(rises, "%s: the glow and the size only rise" % who)
			if how == "struck":
				var k: float = (seen[23].r - own.r) / (glow.r - own.r)      # 0.18 s after the blow: far up the glow again, not plain
				check(k > 0.4, "%s: a blow's flash goes back to the glow (%.2f of it)" % [who, k])
			if how != "killed":
				var last: Color = seen[-1]
				check(absf(last.r - glow.r) + absf(last.g - glow.g) + absf(last.b - glow.b) < 0.03 and absf(sizes[-1] - float(m["scale"]) * float(T["scale"])) < 0.003, "%s: they are at their height just before the blow (%s of %s)" % [who, last, glow])
				var half: Color = seen[seen.size() / 2]
				check(half.r > own.r + 0.6 * (glow.r - own.r), "%s: and well up by the middle of it" % who)
			await process_frame
			await process_frame
			for i in 9 if how == "killed" else 0:
				await process_frame
			check(spr.modulate.is_equal_approx(own) and is_equal_approx(spr.scale.x, m["scale"]) and not spr.has_meta(&"glow"), "%s: and gone after it (%s, %.2f)" % [who, spr.modulate, spr.scale.x])
			g.player = stood
	clear()


# Where the hero's picture stands off his tile, px.
func off_tile() -> Vector2:
	return g.hero.position - g.grid_to_screen(g.draw_grid) - Vector2(0, g.GROUND_DROP)


# One picture of a clip: where its head is and how far its toes reach `way` (-1 left, 1 right; what is seen in the lowest 20 px), px off his feet.
func looks(set_id: String, clip: String, dir: String, f: int, way := 1) -> Array:
	var meta = g.sprite_meta(set_id, clip, dir)
	var path := "res://sprites/%s/%s_%s.png" % [set_id, clip, dir]
	if not sheets.has(path):
		sheets[path] = Image.load_from_file(ProjectSettings.globalize_path(path))
	var im: Image = sheets[path]
	var w: int = meta[0]
	var h: int = meta[1]
	var k := float(im.get_width()) / (w * int(meta[3]))      # drawn at twice the size
	var one := im.get_region(Rect2i(Vector2i(Vector2(f % int(meta[3]) * w, f / int(meta[3]) * h) * k), Vector2i(Vector2(w, h) * k)))
	var at := Vector2(meta[4], meta[5][f] if meta[5] is Array else meta[5])
	var top := one.get_used_rect().position.y
	var xs := []
	for y in range(top, top + int(8 * k)):
		for x in one.get_width():
			if one.get_pixel(x, y).a > 0.5:
				xs.append(x)
	var toes := -INF
	for y in range(int((-at.y - 20) * k), one.get_height()):
		for x in one.get_width():
			if one.get_pixel(x, y).a > 0.5:
				toes = maxf(toes, (x / k + at.x) * way)
	return [Vector2(xs.reduce(func(a, b): return a + b, 0) / float(xs.size()) / k, top / k) + at, toes]


# How far the recoil's first picture has his head from where he stands (T199: the clip holds the throw, his place does not move).
func thrown(dir: String) -> Vector2:
	return (looks(g.hero_body_set, "Hit", dir, 0)[0] as Vector2) - (looks(g.hero_body_set, "Idle", dir, 0)[0] as Vector2)


# T195: the hero gives to every blow, away from the foe, whatever he is doing, and loses nothing by it: not his tile, his step,
# his swing or the camera. Standing with the foe before him he recoils, cut short by any tap; of many foes' blows one in 1.2 s.
func hero_struck() -> void:
	for set_id: String in g.Sprites.SPRITES:
		if set_id.begins_with("hero_"):
			for d in 8:
				var meta = g.sprite_meta(set_id, "Hit", "%03d" % (d * 45))
				check(meta != null and meta[2] / g.HIT_FPS <= 0.401 and meta[2] >= 10, "%s has the recoil facing %d, 0.4 s at the most" % [set_id, d * 45])
	# T199: the front foot, seen from the side, stays where it is from his stand to the clip's end
	for set_id: String in ["hero_sellsword_m_bare", "hero_sellsword_f_ember", "hero_ashcaller_m_padded", "hero_saltbinder_f_leather"]:
		for side: Array in [["090", 1], ["270", -1]]:
			var stands: float = looks(set_id, "Idle", side[0], 0, side[1])[1]
			var slid := 0.0
			for f in 12:
				slid = maxf(slid, absf(float(looks(set_id, "Hit", side[0], f, side[1])[1]) - stands))
			check(slid <= 3.0, "%s facing %s: his front foot is planted (%.1f px)" % [set_id, side[0], slid])
	# standing, the foe before him, from each side: thrown back at once, held, home in 0.4 s; the blow itself is a bite
	for side: Vector2i in [Vector2i(1, -1), Vector2i(0, 1), Vector2i(-1, 1), Vector2i(-1, -1)]:
		clear()
		var m := foe(g.player + side)
		g.facing = g.dir_name(side)
		var away: Vector2 = -g.grid_to_screen(Vector2(side)).normalized()
		for i in 3:
			await process_frame
		var cam: Vector2 = g.camera.position
		g.mobs.monster_bite(m)
		await process_frame
		check(g.anim == "Hit" and thrown(g.facing).dot(away) > 10.0, "bitten from %s he is thrown back at once (%s, %s)" % [side, g.anim, thrown(g.facing)])
		var c: Color = g.hero.modulate
		check(minf(c.r, minf(c.g, c.b)) >= 1.0 and c.r > 1.8 and c.r > c.g * 1.4, "and lights up red, none of his own colours taken away (%s)" % c)
		await process_frame
		check(g.anim == "Hit" and g.hero.rotation == 0.0 and off_tile() == Vector2.ZERO, "bitten from %s he recoils over his planted foot (%s, %s)" % [side, g.anim, off_tile()])
		check(g.camera.position == cam and g.draw_grid == Vector2(g.player), "and the camera and his tile stay")
		var at: float = g.anim_time
		var held := 0
		while g.anim_time == at and held < 30:
			held += 1
			await process_frame
		check(held >= 2 and held <= 5, "the first frame is held with the blow (%d frames)" % held)
		var t := held + 1
		while g.anim == "Hit" and t < 60:
			t += 1
			await process_frame
		check(t >= 20 and t <= 25 and off_tile().length() < 0.1, "and he is home in 0.4 s (%d frames, %s)" % [t, off_tile()])
	# a slam and a firefall push him from the boss; a hurt that comes from no place does not
	clear()
	var b := foe(g.player + Vector2i(-2, 2), 100000, "hollow_mother")
	var here: Array[Vector2i] = [g.player]
	g.facing = "270"
	g.mobs.resolve_cast(b, {"kind": "firefall", "tiles": here, "t": 0.0})
	await process_frame
	await process_frame
	check(thrown("270").x > 10.0 and off_tile() == Vector2.ZERO and g.anim == "Hit", "a firefall throws him back from the boss (%s)" % thrown("270"))
	clear()
	for i in 40:
		await process_frame
	b = foe(g.player + Vector2i(-2, 2), 100000, "hollow_mother")
	g.facing = "090"
	g.mobs.resolve_cast(b, {"kind": "firefall", "tiles": here, "t": 0.0})
	await process_frame
	await process_frame
	check(off_tile().x > 10.0 and g.anim == "Idle", "his back to it, it pushes him from the boss (%s)" % off_tile())
	clear()
	for i in 40:
		await process_frame
	g.damage_hero(1, Color.WHITE)
	await process_frame
	check(off_tile() == Vector2.ZERO, "a burn pushes nothing")
	# from behind: the push and the lean, no recoil
	clear()
	var m := foe(g.player + Vector2i(1, -1))
	g.facing = "270"
	g.mobs.monster_bite(m)
	await process_frame
	await process_frame
	check(g.anim == "Idle" and off_tile().x < -10.0 and g.hero.rotation < -0.1, "bitten from behind he is only pushed (%s, %s)" % [g.anim, off_tile()])
	# in his swing: pushed, and it lands on the same frame, as hard to the clock as without
	for bitten: bool in [false, true]:
		clear()
		for i in 40:
			await process_frame
		m = foe(g.player + Vector2i(1, -1))
		await process_frame
		g.attack_target = m
		var full: int = m["hp"]
		var hit := -1
		for i in 60:
			await process_frame
			if i == 4:
				check(g.anim == "Attack", "he swings")
				if bitten:
					g.mobs.monster_bite(m)
			if i == 6 and bitten:
				check(g.anim == "Attack" and off_tile().x < -10.0 and g.hero.rotation < -0.1, "bitten in his swing he is pushed and it goes on (%s, %s)" % [g.anim, off_tile()])
			if m["hp"] < full:
				hit = i + 1
				break
		check(absi(hit - 11) <= 1 and int(g.anim_time * g.ATTACK_FPS) == g.BLOW_FRAME, "his blow lands when it would%s (%d frames)" % [", bitten" if bitten else "", hit])
		g.attack_target = null
		for i in 40:
			await process_frame
		check(off_tile() == Vector2.ZERO and g.hero.rotation == 0.0, "and he is home again")
	# running: pushed off his path in the picture only, his legs held with the blow and hurried after it, and on every tile, and there, as soon
	var took := []
	var strides := []
	for bitten: bool in [false, true]:
		clear()
		for i in 40:
			await process_frame
		m = foe(g.player + Vector2i(2, -1))
		var goal: Vector2i = g.player + Vector2i(4, 0)
		g.target = goal
		var f := 0
		var tiles := []
		var was: Vector2i = g.player
		var stood := 0
		var picture := -1.0
		while (g.player != goal or g.moving) and f < 200:
			f += 1
			if f == 20 and bitten:
				picture = g.anim_time
				g.damage_hero(1, Color.WHITE, m["draw"])
			await process_frame
			if g.player != was:
				was = g.player
				tiles.append(f)
			if bitten and f >= 20 and g.anim_time == picture:
				stood += 1
			if f == 21 and bitten:
				check(g.anim == "Run" and off_tile().length() > 12.0, "bitten as he runs he is pushed and runs on (%s, %s)" % [g.anim, off_tile()])
			if f == 45:
				strides.append(g.anim_time)
		took.append(tiles + [f])
		if bitten:
			check(stood >= 3 and stood <= 5, "his legs hold with the blow (%d frames)" % stood)
	check(took[0] == took[1] and took[0][-1] < 200, "and he is on every tile as soon (%s)" % [took])
	check(absf(strides[0] - strides[1]) < 0.01, "and his stride has made it up (%s)" % [strides])
	# any tap cuts his recoil short in its frame, and it does not start again when he stops
	for how: String in ["step", "swing", "cast"]:
		clear()
		m = foe(g.player + Vector2i(1, -1))
		g.facing = "090"
		await process_frame
		g.mobs.monster_bite(m)
		await process_frame
		check(g.anim == "Hit", "he recoils")
		if how == "step":
			g.target = g.player + Vector2i(-1, 1)
		elif how == "swing":
			g.attack_target = m
		else:
			g.hero_cast("salt_charm", [])
		var from: Vector2 = g.draw_grid
		await process_frame
		check(g.anim == {"step": "Run", "swing": "Attack", "cast": "Cast"}[how], "a %s the frame after a blow is at once (%s)" % [how, g.anim])
		if how == "step":
			check(g.draw_grid != from, "and he is on his way")
			while g.moving:
				await process_frame
			await process_frame
			check(g.anim == "Idle", "and stands, his recoil over (%s)" % g.anim)
	# six foes at once: one recoil in 1.2 s, and between the blows felt in full only nudges
	clear()
	g.hero_hp = 100000
	g.facing = "090"
	var six: Array[Dictionary] = []
	for side: Vector2i in [Vector2i(1, -1), Vector2i(1, 1), Vector2i(-1, 1), Vector2i(-1, -1), Vector2i(0, 1), Vector2i(1, 0)]:
		six.append(foe(g.player + side))
	await process_frame
	var recoils := 0
	var far := 0.0
	var last := off_tile()
	var was := ""
	for i in 72 * 3:
		if i % 9 == 0:
			g.mobs.monster_bite(six[i / 9 % 6])
		await process_frame
		recoils += 1 if g.anim == "Hit" and was != "Hit" else 0
		was = g.anim
		if i % 72 > 1:
			far = maxf(far, last.distance_to(off_tile()))
		last = off_tile()
		check(last.length() <= g.GIVE_PX + 0.1, "never farther than one push")
	check(recoils >= 1 and recoils <= 3, "six foes, 24 bites in 3.6 s: a recoil in 1.2 s at the most (%d)" % recoils)
	check(far < 9.0, "between them he is only nudged (%.1f px)" % far)
	# the killing blow is his death's, not a push
	clear()
	for i in 40:
		await process_frame
	m = foe(g.player + Vector2i(1, -1))
	g.hero_hp = 1
	g.damage_hero(100000, Color.WHITE, m["draw"])
	await process_frame
	check(g.hero_dead and g.anim == "Death" and off_tile() == Vector2.ZERO, "killed, he falls where he stands")
	clear()


# The Captain's crew flinch as the foes do (owner, 2026-12-26), without striking any less often for it.
func crew_struck() -> void:
	clear("drowned_lord")
	g.use_ability("bind_drowned")
	g.crew.raise_t = 1.0e9
	for i in 3:
		g.crew.raise_sailor(false)
	check(g.crew.sailors().size() == 3, "the Captain and three sailors stand")
	for i in 60:
		await process_frame
	var left := Vector2(-1, 1)      # one tile to the left on the screen
	for who: Dictionary in [g.crew.captain()] + g.crew.sailors():
		var called := "the Captain" if who["kind"] == "captain" else "the sailor's " + str(who["arms"])
		for d in 8:
			var dir := "%03d" % (d * 45)
			var clip: String = g.crew.hit_clip(who)
			check(g.sprite_meta(who["set"], clip, dir) != null and (not who.has("arms") or g.sprite_meta(g.arms_of(who)["set"], clip, dir) != null), "%s: a flinch facing %s" % [called, dir])
		who["shot_t"] = 1.0e9
		who["face"] = "270"
		var spr: Sprite2D = who["spr"]
		await process_frame
		var stood := spr.position
		g.crew.hurt(who, 1, who["draw"] + left)
		await process_frame
		check(who["anim"] == "Hit" and spr.rotation == 0.0 and spr.position.x > stood.x + (6.0 if who["kind"] == "captain" else 10.0), "%s flinches (%s, %.1f px)" % [called, who["anim"], spr.position.x - stood.x])
		var t := 0
		while who["anim"] == "Hit" and t < 90:
			t += 1
			if t == 25:
				g.crew.hurt(who, 1, who["draw"] + left)      # one of the many blows he takes: it does not cut him short
			await process_frame
		check(t >= 20 and t < 34 and spr.position.is_equal_approx(stood), "and stands again (%d frames)" % t)
		g.crew.hurt(who, 1, who["draw"] + left)
		await process_frame
		check(who["anim"] == "Idle" and spr.rotation > 0.06, "struck again so soon he is only pushed")
		for i in 80:
			await process_frame
		g.crew.hurt(who, 1, who["draw"] - left)
		await process_frame
		check(who["anim"] == "Idle" and spr.rotation < -0.06, "and struck from behind")
		for i in 40:
			await process_frame
		check(spr.position.is_equal_approx(stood) and spr.rotation == 0.0, "and is back where he stood")
	# his own next blow cuts the flinch short, and comes when it was due
	var cap: Dictionary = g.crew.captain()
	var m := foe(g.crew.free_tile_near(cap["pos"], 1))
	cap["face"] = g.dir_name(m["pos"] - cap["pos"])
	cap["steady_t"] = 0.0
	cap["shot_t"] = 0.25
	g.crew.hurt(cap, 1, m["draw"])
	var f := 0
	while cap["anim"] != "Attack" and f < 60:
		f += 1
		await process_frame
	check(f >= 14 and f <= 17, "his next blow comes when it was due (%d frames)" % f)
	m["stun_t"] = 1.0e9
	m["hp"] = 100000
	var at: Array[int] = []      # and one follows another every 1.73 s, whatever his clip, each felt as his hands arrive
	var was: int = m["hp"]
	for i in 260:
		await process_frame
		if m["hp"] < was:
			at.append(i)
			check(absi(shown_crew(cap) - int(MonsterTypes.BITES["drowned"]["land"])) <= 1, "his blow is felt as it lands (frame %d)" % shown_crew(cap))
		was = m["hp"]
	check(at.size() >= 2 and absf((at[1] - at[0]) / 60.0 - 1.73) < 0.06, "the Captain strikes as often as he did (%s)" % [at])
	g.crew.clear()


func hp_clear(m: Dictionary) -> void:
	m["hp"] = 7
