# Stones (T124, SKILLS.md sections 6-7): each rider within 1 of section 6's numbers (poison, its five doses,
# scorch and its burst, chill and freeze, shock's arc, leech, Hagstone's barrier, kill power's double); one of a
# kind a ring; the self-buffs and the Strike; sockets by rank; the leech cap and Den Mother's Fang; a resist; no
# freeze on a boss; out of combat only; settings survive a save; forced loot rolls drop stones (bosses, an elite).
#   godot --headless --path . --fixed-fps 60 -s tools/tests/stones.gd
# With SHOT_DIR set (and a display), the talent panel with stones set beside a frozen, poisoned fox is saved as
# stones_panel.png.
extends SceneTree
var g
var t := 0.0
var step := 0
var wait := 0.0
var fails: Array[String] = []
var made: Array = []


func _initialize() -> void:
	g = load("res://main.tscn").instantiate()
	root.add_child(g)


func check(ok: bool, what: String) -> void:
	print(("ok   " if ok else "FAIL ") + what)
	if not ok:
		fails.append(what)


func near(a: float, b: float, tol := 1.0) -> bool:
	return absf(a - b) <= tol


func foe(kind: String, off: Vector2i) -> Dictionary:
	var p: Vector2i = g.player + off
	var m: Dictionary = g.spawn_monster(kind, p)
	m["spr"].visible = true
	m["hp"] = 100000
	m["maxhp"] = 100000
	m["engaged"] = false
	made.append(m)
	return m


func dot_total(m: Dictionary, kind: String) -> float:
	var s := 0.0
	for d: Dictionary in m.get("dots", []):
		if d["kind"] == kind and float(d["t"]) > 0.0:
			s += float(d["dps"]) * float(d["t"])
	return s


func bag_index(id: String) -> int:
	return g.inv.bag.find(id)


# Puts a stone in the bag and sets it into socket i of slot; returns why not ("" if set).
func set_in(slot: String, i: int, id: String) -> String:
	g.inv.add(id)
	return g.skills.set_stone(slot, i, bag_index(id), g.inv)


func clear_all() -> void:
	for m: Dictionary in made:
		if m["alive"]:
			g.mobs.kill_monster(m, false)
	made.clear()


func _process(delta: float) -> bool:
	t += delta
	if t < 0.3:
		return false
	if step == 0:
		step = 1
		_stacks()
		_rules()
		_riders()
		_leech()
		_loot()
		_picker()
		_shot()
		return false
	if step == 1:
		wait += delta
		if wait < 1.2 and shooting():
			return false
		step = 2
		if shooting():
			var img: Image = root.get_texture().get_image()
			if img != null:
				img.save_png(OS.get_environment("SHOT_DIR").path_join("stones_panel.png"))
		g.talent_ui.close()
		if shooting():   # T140: the bag with stacks
			g.inv.clear_bag()
			for id: String in ["toadstone_rough", "toadstone_rough", "toadstone_rough", "toadstone_rough", "toadstone_rough",
					"coal_garnet_cut", "coal_garnet_cut", "hagstone_rough", "ashwood_sabre", "rime_pearl_polished"]:
				g.inv.add(id)
			g.bag_ui.visible = true
			g.bag_ui.refresh()
			step = 3
			wait = 0.0
			return false
		clear_all()
		g.skills.forget()
		g.inv.clear_bag()
		g.inv.save()
		print("PASS stones" if fails.is_empty() else "FAIL stones: %s" % [fails])
		quit(0 if fails.is_empty() else 1)
	if step == 3:
		wait += delta
		if wait < 0.8:
			return false
		root.get_texture().get_image().save_png(OS.get_environment("SHOT_DIR").path_join("bag_stacks.png"))
		g.bag_ui.visible = false
		clear_all()
		g.skills.forget()
		g.inv.clear_bag()
		g.inv.save()
		print("PASS stones" if fails.is_empty() else "FAIL stones: %s" % [fails])
		quit(0 if fails.is_empty() else 1)
	return false


func shooting() -> bool:
	return OS.get_environment("SHOT_DIR") != "" and DisplayServer.get_name() != "headless"


# T140: stones of one id share a slot.
func _stacks() -> void:
	var sk = g.skills
	var inv = g.inv
	inv.hero_class = "sellsword"
	inv.level = 15
	inv.clear_bag()
	sk.forget()
	g.talents.reset()
	sk.learn_all()
	g.since_hit = 99.0
	for _i in 5:
		inv.add("toadstone_rough")
	inv.add("ashwood_sabre")
	check(inv.bag.size() == 2 and inv.count_of("toadstone_rough") == 5 and inv.count_at(0) == 5, "five rough Toadstones in one slot")
	check(sk.set_stone("cleave", 0, bag_index("toadstone_rough"), inv) == "" and inv.count_of("toadstone_rough") == 4 and bag_index("toadstone_rough") >= 0, "set one, four are left")
	check(sk.take_out("cleave", 0, inv) and inv.count_of("toadstone_rough") == 5 and inv.bag.size() == 2, "taken out, five again")
	var gold: int = inv.gold
	inv.sell(bag_index("toadstone_rough"))
	check(inv.count_of("toadstone_rough") == 4 and inv.gold == gold + inv.sell_price("toadstone_rough"), "sell one at a time")
	check(inv.buy_back(0) and inv.count_of("toadstone_rough") == 5 and inv.bag.size() == 2, "buy back joins the stack")
	check(inv.remove(bag_index("toadstone_rough")) == "toadstone_rough" and inv.count_of("toadstone_rough") == 4, "remove takes one")
	inv.save()
	inv.clear_bag()
	inv.load_save()
	check(inv.count_of("toadstone_rough") == 4 and inv.bag.size() == 2, "counts survive a save")
	var f := FileAccess.open("user://save.json", FileAccess.WRITE)
	f.store_string(JSON.stringify({"bag": ["toadstone_rough", "ashwood_sabre", "toadstone_rough", "toadstone_rough"], "equipped": {}}))
	f.close()
	inv.load_save()
	check(inv.bag.size() == 2 and inv.count_of("toadstone_rough") == 3, "an old save's loose stones load as a stack")
	inv.clear_bag()
	for k in inv.BAG_SIZE:
		inv.bag.append("ashwood_sabre")
	check(not inv.add("hagstone_rough") and inv.has_room("ashwood_sabre") == false, "a full bag takes no new stack")
	inv.clear_bag()
	inv.save()


func _rules() -> void:
	var sk = g.skills
	var inv = g.inv
	inv.hero_class = "sellsword"
	inv.level = 1
	sk.forget()
	g.talents.reset()
	inv.clear_bag()
	g.since_hit = 99.0
	check(sk.sockets("cleave") == 1 and sk.sockets("strike") == 1 and sk.sockets("sunder") == 0,
		"sockets: one at rank 1, one on the Strike, none in an unknown ability")
	inv.level = 15
	sk.learn_all()
	check(sk.sockets("cleave") == 2 and sk.sockets("iron_skin") == 2 and sk.sockets("strike") == 1, "two sockets at rank 3")
	check(set_in("cleave", 0, "toadstone_rough") == "" and sk.stones_in("cleave") == ["toadstone_rough"]
		and bag_index("toadstone_rough") < 0, "a stone set leaves the bag")
	var why := set_in("cleave", 1, "toadstone_cut")
	check(why.begins_with("One Toadstone"), "one of a kind a ring: %s" % why)
	check(set_in("cleave", 1, "coal_garnet_cut") == "" and sk.stones_in("cleave").size() == 2, "a second kind in the second socket")
	check(set_in("iron_skin", 0, "bloodstone_rough") == "Only a Hagstone" and set_in("iron_skin", 0, "hagstone_cut") == "",
		"a self-buff takes only a Hagstone")
	check(set_in("strike", 0, "hagstone_rough") == "Not on the Strike", "the Strike takes no Hagstone")
	check(set_in("strike", 0, "toadstone_polished") == "" and set_in("strike", 0, "rime_pearl_cut") == ""
		and bag_index("toadstone_polished") >= 0 and sk.stones_in("strike") == ["rime_pearl_cut"], "a stone set over another sends it back to the bag")
	g.since_hit = 0.0
	check(set_in("strike", 0, "thunder_egg_rough") == "Not in a fight" and not sk.take_out("strike", 0, inv), "nothing set or taken out in a fight")
	g.since_hit = 99.0
	sk.save()
	var s2 = load("res://skills.gd").new()
	s2.class_of = func() -> String: return "sellsword"
	s2.load_save()
	check(s2.settings == sk.settings and s2.stones_in("cleave") == ["toadstone_rough", "coal_garnet_cut"], "settings survive a save and load")
	check(sk.take_out("strike", 0, inv) and bag_index("rime_pearl_cut") >= 0 and sk.stones_in("strike").is_empty(), "taken out, back to the bag")
	check(g.Items.ITEMS["toadstone_polished"]["value"] == 300 and g.inv.sell_price("hagstone_rough") == 12
		and not "toadstone_rough" in g.Items.SHOP_STOCK.map(func(w): return w["id"]), "stones are items Odric buys and never sells")
	g.rebuild_ability_row()
	var cabs := 0
	for c in g.hud.rings["cleave"].get_children():
		if c is TextureRect and c.texture != null and c.texture.resource_path.begins_with("res://items/"):
			cabs += 1
	check(cabs == 2, "the HUD's Cleave ring shows its two stones (%d)" % cabs)


# Each status, set on the Strike's socket and ridden by a hit of 100.
func ride(id: String, m: Dictionary, dmg := 100, power := 1.0) -> void:
	g.skills.settings["strike"] = [id]
	g.stones.on_hit("strike", m, dmg, power)


func _riders() -> void:
	var st = g.stones
	var a := foe("fox", Vector2i(2, 0))
	ride("toadstone_polished", a)
	check(near(dot_total(a, "poison"), 50.0), "Toadstone: 50%% of a hit as poison (%.1f)" % dot_total(a, "poison"))
	for k in 6:
		ride("toadstone_rough", a)
	check(st.doses(a) == 5, "at most 5 doses (%d)" % st.doses(a))
	var hp0: int = a["hp"]
	for k in 60:
		g.mobs.tick_dots(a, 1.0 / 60.0)
	check(hp0 - int(a["hp"]) > 0, "the poison bites as it ticks (%d)" % (hp0 - int(a["hp"])))
	var b := foe("fox", Vector2i(2, 2))
	ride("toadstone_rough", b, 100, 2.0)
	check(near(dot_total(b, "poison"), 50.0), "kill power doubles a rider (%.1f)" % dot_total(b, "poison"))
	var bones := foe("skeleton", Vector2i(-2, 2))
	ride("toadstone_polished", bones)
	check(dot_total(bones, "poison") == 0.0, "the dead never poison")
	# scorch, its burst at death, fire beasts' half
	var c := foe("fox", Vector2i(4, 0))
	var n1 := foe("fox", Vector2i(5, 0))
	var n2 := foe("fox", Vector2i(4, 1))
	ride("coal_garnet_cut", c)
	check(near(dot_total(c, "scorch"), 30.0), "Coal Garnet: 30%% of a hit as scorch (%.1f)" % dot_total(c, "scorch"))
	var h1: int = n1["hp"]
	var h2: int = n2["hp"]
	c["hp"] = 1
	g.mobs.hurt_monster(c, 5, false)
	check(not c["alive"] and near(h1 - int(n1["hp"]), 30.0) and near(h2 - int(n2["hp"]), 30.0),
		"a scorched foe bursts on the two beside it (%d, %d)" % [h1 - int(n1["hp"]), h2 - int(n2["hp"])])
	var cub := foe("cub", Vector2i(-2, -2))
	ride("coal_garnet_polished", cub)
	check(near(dot_total(cub, "scorch"), 20.0), "a fire beast takes half the scorch (%.1f)" % dot_total(cub, "scorch"))
	# chill and freeze; a boss never freezes and its chill is halved
	var d := foe("fox", Vector2i(0, 3))
	ride("rime_pearl_rough", d)
	check(near(st.slow(d), 1.3, 0.01) and near(float(d["chill_t"]), 3.0, 0.01), "Rime Pearl: 30%% slower for 3 s (x%.2f)" % st.slow(d))
	ride("rime_pearl_rough", d)
	check(float(d.get("stun_t", 0.0)) <= 0.0, "two chills do not freeze")
	ride("rime_pearl_rough", d)
	check(near(float(d.get("stun_t", 0.0)), 1.0, 0.01), "three chills within 3 s freeze it for 1 s (%.2f)" % float(d.get("stun_t", 0.0)))
	var boss := foe("ember", Vector2i(-4, 0))
	for k in 4:
		ride("rime_pearl_polished", boss)
	check(float(boss.get("stun_t", 0.0)) <= 0.0 and near(st.slow(boss), 1.25, 0.01) and near(float(boss["chill_t"]), 4.5, 0.01),
		"Old Ember never freezes, its chill halved and half as long again (x%.2f, %.1f s)" % [st.slow(boss), float(boss["chill_t"])])
	# shock: 40% of hits arc 60% of themselves to another foe within 2 tiles
	clear_all()
	var e := foe("fox", Vector2i(3, 0))
	var o := foe("fox", Vector2i(3, 2))
	var arcs := 0
	for k in 400:
		var before: int = o["hp"]
		ride("thunder_egg_polished", e)
		if int(o["hp"]) < before:
			arcs += 1
			if before - int(o["hp"]) != 60:
				check(false, "an arc is 60%% of the hit (%d)" % (before - int(o["hp"])))
				break
	check(arcs >= 120 and arcs <= 200, "Thunder Egg: about 40%% of hits arc (%d of 400)" % arcs)
	# Hagstone's barrier: 8% of max HP for 5 s, at most once every 6 s, taken first
	g.hero_hp = g.max_hp()
	g.god_mode = false
	g.hero_dead = false
	st.ward_cd = 0.0
	g.stones.on_cast("iron_skin")
	var bar := float(st.barrier)
	check(near(bar, g.max_hp() * 0.08), "Hagstone: a barrier of 8%% of max HP (%.1f of %d)" % [bar, g.max_hp()])
	var hp1: int = g.hero_hp
	g.damage_hero(3, Color.RED)
	check(g.hero_hp == hp1 and near(st.barrier, bar - 3.0, 0.01), "the barrier is taken first")
	st.barrier = 0.0
	g.stones.on_cast("iron_skin")
	check(st.barrier == 0.0, "not again within 6 s")
	g.hero_hp = g.max_hp()
	g.since_hit = 99.0
	# the Strike's stone rides a real Strike
	g.skills.settings["strike"] = ["toadstone_polished"]
	var f := foe("fox", Vector2i(1, 0))
	g.attack_target = f
	var fh: int = f["hp"]
	g.hero_hit_monster()
	check(near(dot_total(f, "poison"), (fh - int(f["hp"])) * 0.5), "a Strike carries its stone (%.1f of %d)" % [dot_total(f, "poison"), fh - int(f["hp"])])
	g.attack_target = null
	clear_all()


func _leech() -> void:
	var st = g.stones
	var m := foe("fox", Vector2i(2, 0))
	g.hero_hp = 10
	st.leech_bank = 1000.0
	st.leech_acc = 0.0
	ride("bloodstone_polished", m)
	check(g.hero_hp == 28, "Bloodstone: 18%% of a hit of 100 heals 18 (%d)" % (g.hero_hp - 10))
	# T181 (2.6): Brine Blood raises leech by 20%
	g.skills.learned.append("brine_blood")
	g.hero_hp = 10
	st.leech_bank = 1000.0
	st.leech_acc = 0.0
	ride("bloodstone_polished", m)
	check(g.hero_hp == 31, "Brine Blood: 18 leeched becomes 21 (%d)" % (g.hero_hp - 10))
	g.skills.learned.erase("brine_blood")
	_creep()
	# the cap: 3% of max HP a second, all leech together, however much is dealt
	g.hero_hp = 1
	st.leech_bank = 0.0
	st.leech_acc = 0.0
	var before: int = st.leeched
	for k in 300:
		st.tick(1.0 / 60.0)
		ride("bloodstone_polished", m, 400)
	var cap: float = g.max_hp() * 0.03 * 5.0
	check(near(st.leeched - before, cap, 1.5), "the leech cap: %d healed in 5 s (cap %.1f)" % [st.leeched - before, cap])
	# Den Mother's Fang: 4% of the Strike's damage
	g.inv.equipped["weapon"] = "dens_fang"
	g.skills.settings["strike"] = []
	g.hero_hp = 10
	st.leech_bank = 1000.0
	st.leech_acc = 0.0
	g.attack_target = m
	var mh: int = m["hp"]
	g.hero_hit_monster()
	var dealt: int = mh - int(m["hp"])
	check(near(g.hero_hp - 10, dealt * 0.04), "Den Mother's Fang leeches 4%% of a Strike (%d of %d)" % [g.hero_hp - 10, dealt])
	g.attack_target = null
	g.inv.equipped["weapon"] = ""
	g.hero_hp = g.max_hp()
	clear_all()


func _loot() -> void:
	var at: Vector2i = g.player + Vector2i(0, 3)
	var n0: int = g.ground_items.size()
	g.drop_loot({"type": "ember", "elite": false, "pos": at})
	g.drop_loot({"type": "hollow_mother", "elite": false, "pos": at})
	var got := []
	for gi: Dictionary in g.ground_items.slice(n0):
		if g.stones.Data.kind_of(str(gi["id"])) != "":
			got.append(gi["id"])
	check(got.size() == 2 and str(got[0]).ends_with("_cut") and str(got[1]).ends_with("_polished"),
		"Old Ember drops a cut stone, Vael a polished one: %s" % [got])
	var n1: int = g.ground_items.size()
	for k in 40:
		g.drop_loot({"type": "skeleton", "elite": true, "pos": at})
	var grades := {}
	for gi: Dictionary in g.ground_items.slice(n1):
		var gr: int = g.stones.Data.grade_of(str(gi["id"]))
		if gr >= 0:
			grades[gr] = true
	check(grades.has(1), "an elite's extra roll may be a stone one grade up (grades %s)" % [grades.keys()])
	g.ground_items = g.ground_items.slice(0, n0)
	var q: Dictionary = load("res://data/quests.gd").CHAINS
	check(q["hale"]["quests"][1].get("item", "") == "bloodstone_rough" and q["tolvar"]["quests"][0].get("item", "") == "rime_pearl_rough",
		"Into the Warrens gives a rough Bloodstone, Cold Lights a rough Rime Pearl")


# T170 (3.4): a socket's picker offers only what the socket takes, so a Hagstone is not lost behind dearer stones.
func _picker() -> void:
	var sk = g.skills
	sk.teach(["iron_skin"])
	g.inv.clear_bag()
	for id: String in ["toadstone_polished", "coal_garnet_polished", "rime_pearl_polished", "bloodstone_polished", "thunder_egg_polished", "hagstone_rough"]:
		g.inv.add(id)
	g.toggle_talents()
	g.talent_ui._tap("iron_skin", 0)
	var offered: Array = g.talent_ui.picker.get_children().filter(func(c): return c is Button and not c.is_queued_for_deletion()).map(func(c): return c.text).filter(func(x): return x != "Take out")
	check(offered.size() == 2 and "Hagstone" in str(offered[0]) and str(offered[1]) == "Cancel", "Iron Skin's socket offers the Hagstone alone: %s" % [offered])
	g.talent_ui.close()
	g.inv.clear_bag()


# The talent panel with stones set (Cleave: a Toadstone and a Coal Garnet; the Strike: a Rime Pearl), beside a
# frozen, poisoned fox left of the panel.
func _shot() -> void:
	var sk = g.skills
	sk.settings["strike"] = ["rime_pearl_polished"]
	var m := foe("fox", Vector2i(-5, 5))
	for k in 3:
		g.stones.on_hit("strike", m, 40)
	g.skills.settings["strike"] = ["toadstone_polished"]
	g.stones.on_hit("strike", m, 40)
	g.skills.settings["strike"] = ["rime_pearl_polished"]
	check(float(m.get("frozen_t", 0.0)) > 0.0 and g.mobs.has_dot(m, "poison"), "the fox for the picture is frozen and poisoned")
	m["frozen_t"] = 60.0
	m["stun_t"] = 60.0
	m["chill_t"] = 60.0
	for d: Dictionary in m["dots"]:
		d["t"] = 60.0
	g.stones.tick_monster(m, 0.0)
	g.toggle_talents()
	check(g.talent_ui.visible, "the talent panel opens")


# T181 (2.7): Creeping Blight gives the dead no poison and no foe a sixth dose.
func _creep() -> void:
	clear_all()
	var dying := foe("fox", Vector2i(2, 0))
	var bones := foe("skeleton", Vector2i(3, 0))
	var full := foe("fox", Vector2i(2, 1))
	for i in 5:
		g.stones.poison(full, 10.0)
	g.stones.poison(dying, 10.0)
	g.mobs.creep(dying)
	check(g.stones.doses(bones) == 0, "Creeping Blight: Restless Bones takes no poison (%d doses)" % g.stones.doses(bones))
	check(g.stones.doses(full) == 5, "and a foe stays at five doses (%d)" % g.stones.doses(full))
	clear_all()
