# Merchant test: clicks Odric in the Saltmere plaza, walks over until the trade
# panel opens, buys a potion and a blade, sells loot, checks prices and refusals,
# then walks away and checks the panel closes.
#   godot --headless --path . --fixed-fps 60 -s tools/tests/shop.gd
extends SceneTree
var g
var t := 0.0
var step := "click"
var merchant
var fails: Array[String] = []
func _initialize() -> void:
	g = load("res://main.tscn").instantiate()
	root.add_child(g)
func check(ok: bool, what: String) -> void:
	print(("ok   " if ok else "FAIL ") + what)
	if not ok:
		fails.append(what)
func finish() -> void:
	if fails.is_empty():
		print("PASS shop")
		quit(0)
	else:
		print("FAIL shop: ", ", ".join(fails))
		quit(1)
func _process(delta: float) -> bool:
	t += delta
	if t < 0.3:
		return false
	if t > 120:
		check(false, "finished within 120 s (stuck at step %s)" % step)
		finish()
		return false
	match step:
		"click":
			for n in g.npcs:
				if n["kind"] == "merchant":
					merchant = n
			check(merchant != null, "merchant stands in Saltmere")
			if merchant == null:
				finish()
				return false
			print("merchant %s at %s, hero at %s" % [merchant["name"], merchant["pos"], g.player])
			# click on the merchant's figure, as a player would
			var ev := InputEventMouseButton.new()
			ev.button_index = MOUSE_BUTTON_LEFT
			ev.pressed = true
			var p: Vector2 = g.grid_to_screen(merchant["draw"]) + Vector2(0, -45)
			check(is_same(g.folk.npc_at(p, "shop"), merchant), "clicking his figure picks him")
			g.trade_with = g.folk.npc_at(p, "shop")
			g.target = merchant["pos"]
			step = "walk"
		"walk":
			if g.shop_ui.visible:
				print("%.1f trade panel opened at %s" % [t, g.player])
				check(g.cheb(merchant["pos"] - g.player) <= 1, "hero is next to the merchant")
				step = "trade"
		"trade":
			var inv = g.inv
			var I = g.Inventory
			inv.gold = 200
			inv.potions = 2
			inv.clear_bag()
			inv.add("ashwood_sabre")
			var ui = g.shop_ui
			ui._select({"buy": I.Items.ware_ids(inv.level).find("potion")})
			ui._on_action()
			check(inv.gold == 200 - I.buy_price("potion") and inv.potions == 3, "bought a potion (gold %d, potions %d)" % [inv.gold, inv.potions])
			ui._select({"buy": I.Items.ware_ids(inv.level).find("bronze_blade")})
			ui._on_action()
			check("bronze_blade" in inv.bag, "bought a Bronze Blade (gold %d)" % inv.gold)
			# stock tiers: a level-1 hero sees fewer wares than a level-7 hero
			var lv: int = inv.level
			inv.level = 1
			var n1: int = ui.wares().size()
			inv.level = 7
			var n7: int = ui.wares().size()
			inv.level = lv
			check(n1 < n7, "level 1 sees %d wares, level 7 sees %d" % [n1, n7])
			if n1 < n7:
				print("PASS stock tiers")
			var before: int = inv.gold
			ui._select({"sell": inv.bag.find("ashwood_sabre")})
			ui._on_action()
			check(not "ashwood_sabre" in inv.bag and inv.gold == before + I.sell_price("ashwood_sabre"), "sold the sabre for %d" % I.sell_price("ashwood_sabre"))
			var saved = JSON.parse_string(FileAccess.get_file_as_string("user://save.json"))
			check(saved is Dictionary and int(saved["gold"]) == inv.gold and "bronze_blade" in saved["bag"], "trades are saved")
			# buy-back: the sabre comes back for what he paid, so the gold is as it was
			var bb_ok: bool = inv.sold.size() == 1 and inv.sold[0]["item"] == "ashwood_sabre"
			ui._set_tab("sold")
			bb_ok = bb_ok and ui.sold_buttons[0].visible and not ui.stock_buttons[0].visible
			ui._select({"back": 0})
			ui._on_action()
			var tab_off: bool = inv.sold.is_empty() and ui.sold_tab.disabled and ui.tab == "wares"
			bb_ok = bb_ok and "ashwood_sabre" in inv.bag and inv.gold == before
			check(bb_ok, "bought the sabre back (gold %d, was %d before the sale)" % [inv.gold, before])
			# two tabs: what is used up and what is worn, each laid from the top; every ware is on one of them
			inv.level = 15
			var seen := 0
			for tab: String in ["wares", "gear"]:
				ui._set_tab(tab)
				var up: Array = range(ui.stock_buttons.size()).filter(func(k: int) -> bool: return ui.stock_buttons[k].visible)
				seen += up.size()
				check(up.all(func(k: int) -> bool: return (I.info(ui.wares()[k])["slot"] in I.SLOTS) == (tab == "gear")), "%s holds its own kind" % tab)
				check(ui.stock_buttons[up[0]].position == ui._ware_at(0) and up.size() <= 18, "%s: %d wares, from the top, above the text" % [tab, up.size()])
			check(seen == ui.wares().size(), "no ware is left off the tabs")
			ui._set_tab("wares")
			inv.level = lv
			# too little gold: the refusal keeps the sabre with him
			inv.sell(inv.bag.find("ashwood_sabre"))
			inv.gold = 0
			var bb_poor: bool = inv.cannot_buy_back(0) == "Not enough gold" and not inv.buy_back(0) and not "ashwood_sabre" in inv.bag
			check(bb_poor, "buy-back refused with too little gold")
			if bb_ok and bb_poor:
				print("PASS buy-back")
			if bb_ok and tab_off:
				print("PASS buy-back tab")
			inv.gold = 5
			ui._select({"buy": I.Items.ware_ids(inv.level).find("bronze_blade")})
			check(ui.action_button.disabled and inv.cannot_buy("bronze_blade") == "Not enough gold", "refuses when gold is short")
			inv.gold = 999
			inv.potions = I.BELT_MAX
			check(inv.cannot_buy("potion") != "", "refuses potions when the belt is full")
			inv.potions = 5
			inv.gold = 0
			inv.clear_bag()
			inv.save()
			g.target = g.markers["S"]
			step = "leave"
		"leave":
			if not g.shop_ui.visible:
				print("%.1f panel closed after walking away (hero at %s)" % [t, g.player])
				check(true, "panel closes when the hero walks off")
				t182()
				finish()
	return false


# T182: a figure with no greeting clip stays on screen; a tap lets go of the last; a tile gives up its oldest item first.
func t182() -> void:
	g.god_mode = true
	g.load_map("saltmere", "S")
	var seen := 0
	var gone: Array = []
	for kind: String in ["questgiver", "trainer_sellsword", "trainer_ashcaller", "trainer_saltbinder", "merchant"]:
		var there: Array = g.npcs.filter(func(n): return n["kind"] == kind)
		var n: Dictionary
		if there.is_empty():
			g.spawn_npc(kind, g.markers["S"] + Vector2i(seen + 2, 0), RandomNumberGenerator.new())
			n = g.npcs.back()
		else:
			n = there[0]
		seen += 1
		g.player = n["pos"] + Vector2i(-1, 1)
		g.draw_grid = Vector2(g.player)
		if kind == "questgiver":
			g.talk_to_giver(n)
		elif kind == "merchant":
			g.open_shop(n)
			check(n["greet"], "T182 2.9: the merchant still beckons")
		else:
			g.open_trainer(n)
		g.folk.update_npcs(0.1)
		if not (n["spr"] as Sprite2D).visible:
			gone.append(kind)
	check(gone.is_empty(), "T182 2.9: greeted, nobody vanishes (%s)" % [gone])
	var giver: Dictionary = g.npcs.filter(func(n): return n["kind"] == "questgiver")[0]
	var odric: Dictionary = g.npcs.filter(func(n): return n["kind"] == "merchant")[0]
	g.tap_world(g.grid_to_screen(giver["draw"]) + Vector2(0, -45))
	g.tap_world(g.grid_to_screen(odric["draw"]) + Vector2(0, -45))
	check(g.quest_with == null and g.trade_with != null, "T182 3.6: tapping Odric lets go of Warden Hale")
	g.trade_with = null
	var inv = g.inv
	inv.clear_bag()
	for i in g.Inventory.BAG_SIZE - 1:
		inv.add("bronze_blade")
	var tile: Vector2i = g.player
	g.ground_items.clear()
	g.ground_items.append({"tile": tile, "id": "ashwood_sabre", "gold": 0, "age": 0.0})
	g.ground_items.append({"tile": tile, "id": "bronze_blade", "gold": 0, "age": 0.0})    # dropped after it
	g.pick_up_at(tile, true)
	check("ashwood_sabre" in inv.bag, "T182 3.9: the oldest item on the tile is picked up first (%s)" % inv.bag.back())
	g.ground_items.clear()
	inv.clear_bag()
	inv.save()
