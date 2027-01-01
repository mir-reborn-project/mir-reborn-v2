# The equipment window (owner request, 2027-01-01): fourteen slots, two rings, an old save's three pieces kept, a picture of the hero for
# everything he can be and wear, a helmet on his head (T219), and the pictures let go when it shuts. With a screen and SHOT_DIR: equipment_*.png.
#   godot --headless --path . --fixed-fps 60 -s tools/tests/equipment.gd
extends SceneTree

const Inventory := preload("res://inventory.gd")
const HeroLook := preload("res://hero_look.gd")
const Items := preload("res://data/items.gd")
const Classes := preload("res://data/classes.gd")
const Sprites := preload("res://data/sprites.gd").SPRITES
var g
var fails: Array[String] = []
var shots := []
var t := 0.0
var next_at := 0.6


func check(ok: bool, what: String) -> void:
	if not ok:
		fails.append(what)


func _initialize() -> void:
	DirAccess.remove_absolute(Inventory.SAVE_PATH)
	g = load("res://main.tscn").instantiate()
	root.add_child(g)
	g.daynight.paused = true
	g.daynight.time = 0.5


func dress(c: String, gender: String, lv: int, worn: Dictionary, bag: Array) -> void:
	g.inv.hero_class = c
	g.inv.hero_gender = gender
	g.inv.level = lv
	g.inv.equipped = worn
	g.inv.clear_bag()
	for id: String in bag:
		g.inv.add(id)
	g.hero_hp = g.max_hp()
	g.hero_mp = g.max_mp()
	g.inv.changed.emit()


func rules() -> void:
	var inv = g.inv
	check(Inventory.SLOTS.size() == 14 and g.bag_ui.slot_buttons.size() == 14, "fourteen slots")
	for slot: String in Inventory.SLOTS:
		check(g.bag_ui.SLOT_NAMES.has(slot), "%s has a name" % slot)
		check(ResourceLoader.exists(g.bag_ui.shown[g.bag_ui.slot_buttons[slot].get_node("Glyph")]), "%s has its carving" % slot)
	dress("sellsword", "m", 5, {}, ["copper_band", "cinder_ring", "mending_ring", "ashwood_sabre", "potion"])
	check(inv.bonus_dmg() == Vector2i.ZERO and inv.bonus_hp() == 0, "nothing worn gives nothing")
	inv.equip(inv.bag.find("copper_band"))
	inv.equip(inv.bag.find("cinder_ring"))
	check(inv.worn("ring") == "copper_band" and inv.worn("ring2") == "cinder_ring", "a second ring goes on the other hand")
	check(inv.bonus_dmg() == Vector2i(2, 3) and inv.bonus_hp() == 10, "both rings count (%s, %d)" % [inv.bonus_dmg(), inv.bonus_hp()])
	inv.equip(inv.bag.find("mending_ring"))
	check(inv.worn("ring") == "mending_ring" and inv.worn("ring2") == "cinder_ring" and inv.bag.has("copper_band"), "a third takes the cheaper one's place, which goes back in the bag")
	check(inv.unequip("ring2") and inv.worn("ring2") == "" and inv.bag.has("cinder_ring"), "a ring comes off")
	check(inv.slot_for("potion") == "" and inv.slot_for("toadstone_rough") == "", "a potion and a stone are not worn")
	inv.equip(inv.bag.find("ashwood_sabre"))
	inv.save()
	var again := Inventory.new()
	again.load_save()
	check(again.worn("ring") == "mending_ring" and again.worn("weapon") == "ashwood_sabre" and again.worn("head") == "", "what he wears is saved")
	var f := FileAccess.open(Inventory.SAVE_PATH, FileAccess.WRITE)
	f.store_string(JSON.stringify({"bag": [], "equipped": {"weapon": "dens_fang", "armour": "emberhide_vest", "ring": "copper_band"}}))
	f.close()
	var old := Inventory.new()
	old.load_save()
	check(old.worn("weapon") == "dens_fang" and old.worn("armour") == "emberhide_vest" and old.worn("ring") == "copper_band" and old.worn("ring2") == "" and old.bonus_hp() == 40, "a save from before the window keeps its three pieces")
	# a picture for everything he can be
	for c: Dictionary in Classes.CLASSES:
		for gender in ["m", "f"]:
			inv.hero_class = c["id"]
			inv.hero_gender = gender
			for id: String in Items.ITEMS:
				var slot: String = Items.ITEMS[id]["slot"]
				if slot in ["weapon", "armour", "head"]:
					inv.equipped = {slot: id}
					if slot == "armour":      # and under a helmet: the woman Sellsword has pictures of her own for it
						inv.equipped["head"] = "leather_cap"
					for p: String in HeroLook.picture(inv):
						check(p == "" or ResourceLoader.exists("res://ui/hero/%s.png" % p), "ui/hero/%s.png (%s)" % [p, id])
					var h := HeroLook.helm_set(inv)      # T219: and the helmet's sheets in the field, as many frames as the body's
					if slot == "head":
						check(h != "", "%s is a helmet he is seen in" % id)
						for clip: String in Sprites[HeroLook.body_set(inv)]:
							check(Sprites.has(h) and Sprites[h].has(clip) and int(Sprites[h][clip][2]) == int(Sprites[HeroLook.body_set(inv)][clip][2]), "%s's %s" % [h, clip])
	# the window itself
	dress("sellsword", "m", 8, {"weapon": "dens_fang"}, ["ashwood_sabre", "emberhide_vest", "bramble_pelt"])
	check(g.bag_ui.figure.texture == null, "shut, it holds no picture")
	g.toggle_bag()
	var ui = g.bag_ui
	check(ui.niche.texture != null and ui.figure.texture != null and ui.held.texture != null, "open, he stands in his niche with his blade")
	var bare: Texture2D = ui.figure.texture
	ui._select({"bag": inv.bag.find("ashwood_sabre")})
	check(ui.details.text.contains("In place of your Den Mother's Fang") and ui.details.text.contains("-2.5 damage") and ui.details.text.contains("-5 health"), "a worse blade says what he would lose: %s" % ui.details.text)
	ui._select({"bag": inv.bag.find("emberhide_vest")})
	check(ui.details.text.contains("slot is empty") and ui.details.text.contains("+35 health"), "a vest for an empty chest says what he would gain")
	ui._on_action()
	check(inv.worn("armour") == "emberhide_vest" and ui.figure.texture != bare, "he puts it on and the picture shows it")
	check(not ui.slot_buttons["armour"].get_node("Glyph").visible and ui.slot_buttons["head"].get_node("Glyph").visible, "a filled slot hides its carving, an empty one shows it")
	ui._select({"bag": inv.bag.find("bramble_pelt")})
	check(ui.action_button.disabled, "a pelt is not worn")
	ui._select({"slot": "head"})
	check(ui.slot_buttons["head"].get_node("Pick").visible and not ui.slot_buttons["neck"].get_node("Pick").visible, "the slot in hand has its frame, and it alone")
	check(ui.details.text.contains("Nothing worn here") and ui.action_button.disabled, "an empty slot says so")
	ui._select({"slot": "armour"})
	ui._on_action()
	check(inv.worn("armour") == "" and inv.bag.has("emberhide_vest"), "Take Off puts it in the bag")
	for id: String in Items.ITEMS:      # the longest writing stays in its box
		dress("sellsword", "m", 8, {"weapon": "dens_fang", "armour": "emberhide_vest", "ring": "cinder_ring", "ring2": "mending_ring"}, [id])
		if inv.bag.size() == 1:
			ui._select({"bag": 0})
			check(ui.details.get_content_height() <= ui.details.size.y, "%s's writing fits (%d of %d)" % [id, ui.details.get_content_height(), ui.details.size.y])
	var within := Rect2(Vector2.ZERO, ui.size)
	for c in ui.get_children():
		if c is Control and c.name != "Shade":
			check(within.encloses(Rect2(c.position, c.size)), "%s is inside the window (%s)" % [c, Rect2(c.position, c.size)])
	# T219: a helmet goes on his head, in the window and in the field, and comes off both
	dress("ashcaller", "f", 8, {"weapon": "dens_fang"}, ["emberbrush_helm", "tidewardens_helm"])
	var hp: int = g.max_hp()
	ui._select({"bag": 0})
	check(ui.details.text.contains("slot is empty") and ui.details.text.contains("+18 health"), "a helmet says what it gives: %s" % ui.details.text)
	ui._on_action()
	check(inv.worn("head") == "emberbrush_helm" and g.max_hp() == hp + 18 and ui.helm.texture != null and g.hero_helm_set == "hero_h_fh_brush", "she puts on a helmet, over her hood (%s)" % g.hero_helm_set)
	g.update_hero(0.0)
	check(g.hero_helm.visible and g.hero_helm.texture != null and g.hero_helm.get_index() < g.hero_weapon.get_index(), "it is drawn on her, under her blade")
	ui._select({"slot": "head"})
	ui._on_action()
	g.update_hero(0.0)
	check(inv.worn("head") == "" and ui.helm.texture == null and not g.hero_helm.visible and g.hero_helm_set == "", "and takes it off again")
	inv.equip(0)
	g.toggle_bag()
	check(ui.figure.texture == null and ui.helm.texture == null and ui.held.texture == null and ui.shown.keys().all(func(n): return n.texture == null), "shut again, the pictures are let go")


func _process(delta: float) -> bool:
	t += delta
	if t < next_at:
		return false
	if shots.is_empty() and not has_meta("ruled"):
		set_meta("ruled", true)
		rules()
		if OS.get_environment("SHOT_DIR") != "" and DisplayServer.get_name() != "headless":
			var full := ["ashwood_sabre", "padded_tunic", "mending_ring", "toadstone_rough", "toadstone_rough", "toadstone_rough", "coal_garnet_cut", "bramble_pelt", "wreckers_hatchet", "hagstone_polished"]
			shots = [["equipment_worn", "sellsword", "m", 9, {"weapon": "dens_fang", "armour": "emberhide_vest", "head": "emberbrush_helm", "ring": "cinder_ring"}, full, {"bag": 0}],
				["equipment_new", "ashcaller", "f", 1, {"weapon": "rusty_sword"}, ["padded_tunic", "leather_cap"], {"bag": 1}],
				["equipment_salt", "saltbinder", "m", 13, {"weapon": "tidebone_sceptre", "armour": "studded_leather", "head": "tidewardens_helm", "ring": "mending_ring", "ring2": "cinder_ring"}, full, {"slot": "head"}],
				["equipment_watch", "sellsword", "f", 6, {"weapon": "ashwood_sabre", "armour": "padded_tunic", "head": "watchmans_helm"}, full, {"bag": 0}]]
			g.inv.gold = 1284
			g.close_panels()
			g.toggle_bag()
	if not shots.is_empty():
		var s: Array = shots[0]
		if not has_meta(s[0]):
			set_meta(s[0], true)
			dress(s[1], s[2], s[3], s[4], s[5])
			g.bag_ui._select(s[6])
			next_at = t + 1.0
			return false
		root.get_texture().get_image().save_png(OS.get_environment("SHOT_DIR").path_join(s[0] + ".png"))
		shots.pop_front()
		if not shots.is_empty():
			return false
	DirAccess.remove_absolute(Inventory.SAVE_PATH)
	print("PASS equipment" if fails.is_empty() else "FAIL equipment: %s" % [fails])
	quit(0 if fails.is_empty() else 1)
	return true
