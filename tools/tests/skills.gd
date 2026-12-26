# Skills (T121, SKILLS.md sections 3-5): a lesson bought at the trainer (tapped, walked to, the Training
# panel's Learn); refused below its level, without the gold, at another class's trainer; a rank from points
# (and the level it waits for); each passive moves its number (one check each); lessons and ranks survive a
# save and load; an old talents.json holding abilities migrates.
#   godot --headless --path . --fixed-fps 60 -s tools/tests/skills.gd
extends SceneTree
var g
var t := 0.0
var step := 0
var wait := 0.0
var fails: Array[String] = []
var brennick: Dictionary = {}
var start_spot := Vector2i.ZERO   # the market, open round the start marker


func _initialize() -> void:
	g = load("res://main.tscn").instantiate()
	root.add_child(g)


func check(ok: bool, what: String) -> void:
	print(("ok   " if ok else "FAIL ") + what)
	if not ok:
		fails.append(what)


func npc(kind: String) -> Dictionary:
	for n: Dictionary in g.npcs:
		if n["kind"] == kind:
			return n
	return {}


func put(p: Vector2i) -> void:
	g.player = p
	g.draw_grid = Vector2(p)
	g.target = p
	g.moving = false


# A free tile at Chebyshev distance d from c (the hero can walk from it).
func free_at(c: Vector2i, d: int) -> Vector2i:
	for dy in range(-d, d + 1):
		for dx in range(-d, d + 1):
			var p := c + Vector2i(dx, dy)
			if maxi(absi(dx), absi(dy)) == d and g.tile_free(p) and g.path_to(p, c).size() >= 2:
				return p
	return Vector2i(-1, -1)


func fox(off: Vector2i) -> Dictionary:
	var p: Vector2i = g.player + off
	if not g.tile_free(p):
		return {}
	var m: Dictionary = g.spawn_monster("fox", p)
	m["hp"] = 100000
	m["engaged"] = false
	return m


func clear_foxes() -> void:
	for m: Dictionary in g.monsters:
		if m["type"] == "fox" and m["alive"]:
			g.mobs.kill_monster(m, false)


func class_as(cid: String, level: int) -> void:
	g.inv.hero_class = cid
	g.inv.level = level
	g.inv.xp = 0
	g.skills.forget()
	g.talents.reset()
	g.abilities.clear()
	g.hero_dead = false
	g.god_mode = false


func _process(delta: float) -> bool:
	t += delta
	if t < 0.3:
		return false
	if step == 0:
		step = 1
		var inv = g.inv
		var sk = g.skills
		start_spot = g.player
		class_as("sellsword", 1)
		check(sk.knows("cleave") and sk.ability_ids() == ["cleave"], "the signature ability is known from level 1: %s" % [sk.ability_ids()])
		inv.gold = 1000
		check(not sk.learn("heavy_hand", inv) and sk.why_not("heavy_hand", inv) == "Level 2", "Heavy Hand refused at level 1")
		inv.level = 2
		inv.gold = 10
		check(not sk.learn("heavy_hand", inv) and inv.gold == 10, "Heavy Hand refused without 40 gold")
		check(not sk.learn("firebolt", inv), "another class's lesson refused")
		var wenna := npc("trainer_ashcaller")
		check(not wenna.is_empty() and not npc("trainer_saltbinder").is_empty(), "Wenna and Elowen stand in Saltmere")
		if not wenna.is_empty():
			put(free_at(wenna["pos"], 1))
			g.open_trainer(wenna)
			check(not g.train_ui.visible and "fire" in g.banner.text, "Wenna sends a Sellsword away: %s" % g.banner.text)
		brennick = npc("trainer_sellsword")
		check(not brennick.is_empty(), "Brennick stands in Saltmere")
		if brennick.is_empty():
			step = 3
			return false
		inv.gold = 100
		put(free_at(brennick["pos"], 3))
		g.train_with = brennick
		g.target = brennick["pos"]
		return false
	if step == 1:
		wait += delta
		if not g.train_ui.visible and wait < 8.0:
			return false
		step = 2
		check(g.train_ui.visible and g.cheb(brennick["pos"] - g.player) <= 1, "walked to Brennick and his Training panel opened")
		_shot_hold()
		return false
	if step == 2:
		wait += delta
		if wait < 8.6 and shooting():
			return false
		step = 3
		var inv = g.inv
		var sk = g.skills
		# Heavy Hand is the second lesson: the row's Learn button reads it on the first tap and buys it on the second
		# (owner request, 2026-12-11: tap_tip.gd)
		var row: Dictionary = g.train_ui.rows[1]
		row["button"].pressed.emit()
		check(not sk.knows("heavy_hand") and g.train_ui.tip.visible and "Heavy Hand" in g.train_ui.tip.title_label.text,
			"the first tap on Learn shows Heavy Hand's box and buys nothing")
		row["button"].pressed.emit()
		check(sk.knows("heavy_hand") and inv.gold == 60 and not g.train_ui.tip.visible, "Heavy Hand bought at the trainer for 40 gold (gold %d)" % inv.gold)
		g.train_ui.close()
		_talent_taps()
		_ranks()
		_passives()
		_t181()
		_save_and_migrate()
		clear_foxes()
		g.skills.forget()
		g.talents.reset()
		print("PASS skills" if fails.is_empty() else "FAIL skills: %s" % [fails])
		quit(0 if fails.is_empty() else 1)
	return false


# With SHOT_DIR set (and a display), the Training panel beside Brennick is saved as train_panel.png.
func shooting() -> bool:
	return OS.get_environment("SHOT_DIR") != "" and DisplayServer.get_name() != "headless"


func _shot_hold() -> void:
	wait = 0.0
	if not shooting():
		return
	await process_frame
	await process_frame
	var img: Image = root.get_texture().get_image()
	if img != null:
		img.save_png(OS.get_environment("SHOT_DIR").path_join("train_panel.png"))


# Owner request (2026-12-11): a talent reads in the floating box on the first tap, even one that cannot be bought
# yet, and takes a point on the second.
func _talent_taps() -> void:
	var lv: int = g.inv.level
	g.inv.level = 2
	g.talents.reset()
	g.toggle_talents()
	var ui = g.talent_ui
	var reaper: Button = ui.buttons["reaper"]
	reaper.pressed.emit()
	reaper.pressed.emit()
	check(ui.tip.visible and "Reaper" in ui.tip.title_label.text and "full turn" in ui.tip.text_label.text
		and "row above" in ui.tip.hint_label.text and g.talents.rank("reaper") == 0,
		"a closed talent (Reaper) reads twice over and says why: %s" % ui.tip.hint_label.text)
	var keen: Button = ui.buttons["keen_edge"]
	keen.pressed.emit()
	check(ui.tip.visible and "Keen Edge" in ui.tip.title_label.text and g.talents.rank("keen_edge") == 0,
		"the first tap on Keen Edge reads it and spends nothing")
	keen.pressed.emit()
	check(g.talents.rank("keen_edge") == 1 and not ui.tip.visible, "the second tap on Keen Edge spends a point")
	ui.close()
	check(not ui.visible and not ui.tip.visible, "closing the talent panel hides its box")
	g.talents.reset()
	g.inv.level = lv


func _ranks() -> void:
	var sk = g.skills
	class_as("sellsword", 8)
	put(start_spot)
	sk.teach(["shoulder_rush"])
	g.banner.text = ""
	for i in 19:
		sk.train("cleave", 8)
	check(sk.rank("cleave") == 1 and sk.pts("cleave") == 114, "Cleave at 114 points is rank 1")
	sk.train("cleave", 8)
	check(sk.rank("cleave") == 2 and is_equal_approx(sk.factor("cleave"), 1.1) and "rank 2" in g.banner.text,
		"Cleave at 120 points is rank 2, +10%%, banner: %s" % g.banner.text)
	for i in 15:
		sk.train("shoulder_rush", 5)
	check(sk.rank("shoulder_rush") == 1, "Shoulder Rush (lesson 4) waits for level 6 at 120 points")
	sk.train("shoulder_rush", 6)
	check(sk.rank("shoulder_rush") == 2, "Shoulder Rush ranks at level 6")
	for i in 47:
		sk.train("cleave", 8)
	check(sk.rank("cleave") == 3 and is_equal_approx(sk.factor("cleave"), 1.2), "Cleave at 400 points is rank 3, +20%")
	# a cast earns its base cooldown
	g.abilities.clear()
	g.hero_mp = 100
	var p0: int = sk.pts("shoulder_rush")
	var f := fox(Vector2i(3, 0))
	g.attack_target = f
	check(use_now("shoulder_rush") and sk.pts("shoulder_rush") == p0 + 8, "a Shoulder Rush that hits earns 8 points")
	clear_foxes()


func _passives() -> void:
	var sk = g.skills
	var spot: Vector2i = start_spot
	# Heavy Hand: four Strikes restore 4 mana and stoke a Fury stack
	class_as("sellsword", 8)
	put(spot)
	sk.teach(["heavy_hand"])
	var f := fox(Vector2i(1, 0))
	g.attack_target = f
	g.hero_mp = 0
	for i in 4:
		g.hero_hit_monster()
	check(g.hero_mp == 4 and g.abilities.power == 1, "Heavy Hand: +4 mana (%d) and a Fury stack (%d)" % [g.hero_mp, g.abilities.power])
	clear_foxes()
	# Hold the Line: 5% less for each foe within 1
	sk.teach(["hold_the_line"])
	fox(Vector2i(1, 0))
	fox(Vector2i(0, 1))
	fox(Vector2i(-1, 0))
	var near := 0
	for m: Dictionary in g.monsters:
		if m["alive"] and g.cheb(m["pos"] - g.player) <= 1:
			near += 1
	g.hero_hp = 1000
	g.damage_hero(100, Color.RED)
	check(near >= 2 and 1000 - g.hero_hp == roundi(100 * (1.0 - minf(0.25, 0.05 * near))), "Hold the Line: %d foes, 100 -> %d" % [near, 1000 - g.hero_hp])
	clear_foxes()
	# Spoils of War: a kill heals 4% of max HP
	sk.teach(["spoils_of_war"])
	f = fox(Vector2i(1, 0))
	g.hero_hp = 50
	g.mobs.kill_monster(f)
	check(g.hero_hp == 50 + roundi(g.max_hp() * 0.04), "Spoils of War: 50 -> %d" % g.hero_hp)
	# Flame Script: +10% crit with spells
	class_as("ashcaller", 8)
	put(spot)
	var base := 0
	for i in 4000:
		base += 1 if g.hero_roll(1.0, true)[1] else 0
	sk.teach(["flame_script"])
	var with := 0
	for i in 4000:
		with += 1 if g.hero_roll(1.0, true)[1] else 0
	var gain := float(with - base) / 4000.0
	check(gain > 0.07 and gain < 0.13, "Flame Script: spell crits +%.3f" % gain)
	# Far Burning: +2% a tile (Firebolt at 5 tiles: +10%), averaged over many casts (the effects draw randoms too)
	sk.forget()
	f = fox(Vector2i(5, 0))
	g.attack_target = f
	var d := []
	for far in [false, true]:
		if far:
			sk.teach(["far_burning"])
		f["hp"] = 1000000
		for i in 300:
			g.abilities.clear()
			sk.points.clear()   # no rank-up between the two halves
			sk.ranks.clear()
			g.hero_mp = 100
			use_now("firebolt")
		d.append((1000000 - int(f["hp"])) / 300.0)
	check(absf(d[1] / d[0] - 1.1) < 0.035, "Far Burning: Firebolt at 5 tiles %.1f -> %.1f a cast" % [d[0], d[1]])
	clear_foxes()
	# Ashen Hide: under 30% HP Ash Ward raises itself
	sk.teach(["ashen_hide"])
	g.abilities.clear()
	g.hero_hp = g.max_hp()
	g.damage_hero(int(g.max_hp() * 0.75), Color.RED)
	check(g.abilities.ward_active() and g.abilities.ashen_t > 59.0, "Ashen Hide: Ash Ward up at %d HP" % g.hero_hp)
	# Lingering Salt: Marsh Rot lasts 4 s x 1.25
	class_as("saltbinder", 8)
	put(spot)
	g.talents.ranks["marsh_rot"] = 1
	sk.teach(["lingering_salt"])
	f = fox(Vector2i(3, 0))
	g.attack_target = f
	g.hero_mp = 100
	use_now("salt_charm")
	var rot_t: float = float(f["dots"][0]["t"]) if not f.get("dots", []).is_empty() else 0.0   # T123: m["dots"]
	check(absf(rot_t - 5.0) < 0.05, "Lingering Salt: rot for %.2f s" % rot_t)
	g.talents.ranks.clear()
	# Tithe of the Dead: a foe dying under rot gives 3% HP and 3 mana
	sk.teach(["tithe_of_the_dead"])
	g.hero_hp = 50
	g.hero_mp = 0
	f["dots"] = [{"kind": "rot", "dps": 1.0, "t": 2.0, "acc": 0.0}]
	g.mobs.kill_monster(f)
	check(g.hero_hp == 50 + roundi(g.max_hp() * 0.03) and g.hero_mp == 3, "Tithe of the Dead: HP 50 -> %d, mana %d" % [g.hero_hp, g.hero_mp])
	# Brine Blood: a potion heals 25 x 1.2
	sk.teach(["brine_blood"])
	g.hero_hp = 10
	g.inv.potions = 3
	g.potion_cd = 0.0
	g.drink_potion()
	check(g.hero_hp == 40, "Brine Blood: a potion heals %d" % (g.hero_hp - 10))
	clear_foxes()


# T181: Cinder Step takes no mark and its ranks reach 4, 5 and 6; Bitter Mark's salt lasts longer with Lingering Salt.
func _t181() -> void:
	var sk = g.skills
	class_as("ashcaller", 15)
	put(start_spot)
	sk.teach(["cinder_step"])
	g.abilities.power = 3
	sk.mark("cinder_step")
	check(sk.marked_id() != "cinder_step", "Cinder Step can't be marked (%s)" % sk.marked_id())
	sk.marked = "cinder_step"   # an older save's
	check(sk.marked_id() == "firebolt" and g.abilities.power == 3, "a saved mark on it counts as none, the kills kept (%s, %d)" % [sk.marked_id(), g.abilities.power])
	g.train_ui.open("Wenna")
	for k in sk.lessons().size():
		if sk.lessons()[k]["id"] == "cinder_step":
			check(not g.train_ui.rows[k]["button"].visible, "its row has no Mark button")
	var was: Callable = g.abilities.free_tile
	g.abilities.free_tile = func(_t: Vector2i) -> bool: return true
	var foes := [{"alive": true, "pos": start_spot + Vector2i(1, 0)}]
	for r in [1, 2, 3]:
		sk.ranks["cinder_step"] = r
		var d: int = g.cheb(g.abilities.cinder_tile(start_spot, foes) - start_spot)
		var said: String = g.train_ui._about("cinder_step")[1]
		check(d == r + 3 and ("up to %d tiles" % (r + 3)) in said, "rank %d steps %d tiles (%d), and says so" % [r, r + 3, d])
	g.abilities.free_tile = was
	g.train_ui.close()
	class_as("saltbinder", 15)
	put(start_spot)
	sk.teach(["bitter_mark", "lingering_salt"])
	var f := fox(Vector2i(3, 0))
	f["hp"] = 1000000
	g.attack_target = f
	g.hero_mp = 100
	g.god_mode = true
	check(g.use_ability("bitter_mark"), "Bitter Mark used")
	var last := 0.0
	for i in 130:
		var hp: int = f["hp"]
		g.mobs.update_monsters(0.1)
		if int(f["hp"]) < hp:
			last = (i + 1) * 0.1
	check(last > 9.0 and last <= 10.1, "Lingering Salt: the mark's salt runs 10 s (last bite %.1f)" % last)
	var hp0: int = f["hp"]
	g.mobs.hurt_monster(f, 100, false)
	check(hp0 - int(f["hp"]) == 100, "and the mark's +20%% ends at 8 s (100 dealt %d)" % (hp0 - int(f["hp"])))
	g.god_mode = false
	g.attack_target = null
	clear_foxes()


func _save_and_migrate() -> void:
	var sk = g.skills
	class_as("sellsword", 8)
	sk.teach(["shoulder_rush", "heavy_hand"])
	for i in 20:
		sk.train("cleave", 8)
	sk.mark("shoulder_rush")
	sk.save()
	var s2 = load("res://skills.gd").new()
	s2.class_of = func() -> String: return "sellsword"
	s2.load_save()
	check(s2.knows("heavy_hand") and s2.knows("shoulder_rush") and s2.rank("cleave") == 2 and s2.pts("cleave") == 120
		and s2.marked_id() == "shoulder_rush", "lessons, points, ranks and the mark survive a save and load")
	# an old talents.json (an ability bought with a point) refunds every point and learns the lessons free
	sk.forget()
	var f := FileAccess.open("user://talents.json", FileAccess.WRITE)
	f.store_string(JSON.stringify({"ranks": {"cleave": 1, "iron_skin": 1, "toughness": 2}, "marked": "iron_skin"}))
	f.close()
	g.talents.ranks = {}
	var mig: bool = g.talents.load_save(8)
	if mig:
		sk.learn_free(8)
	check(mig and g.talents.spent() == 0 and g.talents.available(8) == 7, "an old talents.json refunds its points")
	check(sk.knows("shoulder_rush") and sk.knows("iron_skin") and sk.knows("hold_the_line") and not sk.knows("spoils_of_war"),
		"its lessons up to level 8 are learned free: %s" % [sk.learned])
	g.talents.ranks = {}
	check(not g.talents.load_save(8), "a migrated talents.json migrates once")


# The ability used and its blows landed at once (they wait for their effect to reach the foe: blow.gd).
func use_now(id: String) -> bool:
	var used: bool = g.use_ability(id)
	g.land_blows()
	return used
