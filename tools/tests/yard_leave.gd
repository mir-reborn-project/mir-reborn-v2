# T129c: the barracks' yard is shut to the hero until the Warden's chain is done (the patrol still has its gate): no
# path, rush or blink of his ends inside, a tap inside takes him to the gate where the sentry says why; with leave he
# walks in. The captain's bounties: a pelt off a beast by the road, the bag counted, handed in for pay.
#   godot --headless --path . --fixed-fps 60 -s tools/tests/yard_leave.gd
extends SceneTree
var g
var t := 0.0
var fails: Array[String] = []


func _initialize() -> void:
	g = load("res://main.tscn").instantiate()
	root.add_child(g)


func check(ok: bool, what: String) -> void:
	print(("ok   " if ok else "FAIL ") + what)
	if not ok:
		fails.append(what)


# Calls decide_hero_action until the hero stands still, without the walk's tweens.
func walk_out(n := 60) -> void:
	for _i in n:
		g.moving = false
		g.decide_hero_action()
		if g.player == g.target and g.quest_with == null:
			return


func _process(delta: float) -> bool:
	t += delta
	if t < 0.3:
		return false
	g.set_process(false)
	g.quests.reset()
	g.inv.clear_bag()
	g.load_map("saltmere", Vector2i(152, 192))
	for m: Dictionary in g.monsters:
		m["alive"] = false
	var yard: Dictionary = g.map_def["yard"]
	var rect: Rect2i = yard["rect"]
	var step: Vector2i = yard["step"]
	var captain = null
	for n: Dictionary in g.npcs:
		if n["kind"] == "guard_captain":
			captain = n
	check(captain != null and rect.has_point(captain["pos"]) and not g.is_solid(captain["pos"]), "the captain stands in the yard")

	# shut: no way in on foot, from the road or anywhere round the fence
	var inside: Vector2i = Vector2i(rect.position.x + 6, rect.position.y + 8)
	var froms: Array[Vector2i] = [step, Vector2i(rect.position.x - 4, rect.position.y + 6), Vector2i(rect.position.x + 6, rect.position.y - 5)]
	g.guard_yard.bar(true)
	var got_in := false
	for from in froms:
		var p: Array[Vector2i] = g.astar.get_id_path(from, inside, true)
		got_in = got_in or (not p.is_empty() and rect.has_point(p[-1]))
	g.guard_yard.bar(false)
	check(not got_in, "no path into the yard without leave")
	check(yard["gate"].all(func(q): return not g.is_solid(q)), "the gate is open again for everyone else")

	# a tap on the captain: the hero goes to the gate, the sentry says why, and stays outside
	var said: int = g.chat_ui.said
	g.quest_with = captain
	g.target = captain["pos"]
	walk_out()
	check(not rect.has_point(g.player) and g.cheb(g.player - step) <= g.guard_yard.HEAR, "turned back at the gate (%s)" % g.player)
	check(g.chat_ui.said == said + 1 and g.chat_ui.log_lines[-1]["text"] == g.guard_yard.LINE, "the sentry says why")
	g.target = yard["gate"][1]
	walk_out()
	check(not rect.has_point(g.player) and not yard["gate"].has(g.player), "the gate's own tile is refused too")
	check(g.guard_yard.keeps_out(inside), "a blink or a rush may not land inside")

	# leave: the Warrens' chain done
	g.quests.recs["hale"] = {"started": true, "turned_in": g.quests.list("hale").size(), "progress": [3, 1, 1]}
	check(not g.guard_yard.keeps_out(inside), "leave with the chain's end")
	g.target = captain["pos"]
	g.quest_with = captain
	walk_out()
	check(rect.has_point(g.player) and g.quest_ui.visible and g.quest_ui.chain == "hesketh", "walks in and talks to the captain")

	# the first bounty: a pelt off a bramble fox by the road, none off one far from it
	g.quests.start("hesketh")
	g.ground_items.clear()
	var near: Vector2i = g.trade_road.trade[g.trade_road.trade.size() / 2]
	var fox := {"type": "bramble", "elite": false, "pos": near}
	seed(5)
	for _i in 40:
		g.drop_loot(fox)
	var pelts: Array = g.ground_items.filter(func(d): return d["id"] == "bramble_pelt")
	check(pelts.size() > 0, "a beast by the road drops its pelt")
	g.ground_items.clear()
	fox["pos"] = Vector2i(30, 90)
	for _i in 40:
		g.drop_loot(fox)
	check(not g.trade_road.near_road(fox["pos"]) and g.ground_items.filter(func(d): return d["id"] == "bramble_pelt").is_empty(), "none off one far from the road")
	g.ground_items.clear()
	for i in 6:
		g.ground_items.append({"tile": g.player, "id": "bramble_pelt", "gold": 0, "age": 0.0})
	g.pick_up_at(g.player, true)
	check(g.inv.count_of("bramble_pelt") == 6 and g.inv.bag.count("bramble_pelt") == 1, "pelts stack in one slot")
	check(g.quests.is_complete("hesketh", 0) and g.quests.bounties("bramble").is_empty(), "five fill the bounty")
	var gold: int = g.inv.gold
	g.complete_quest("hesketh")
	check(g.inv.count_of("bramble_pelt") == 1 and g.inv.gold == gold + 90 and g.quests.current("hesketh") == 1, "handed in: five taken, paid")
	# T170 (3.3): with a full bag a quest that gives an item stays open
	g.quests.recs["hale"] = {"started": true, "turned_in": 1, "progress": [3, 1, 0]}
	g.inv.clear_bag()
	for i in g.inv.BAG_SIZE:
		g.inv.add("rusty_sword")
	g.ground_items.clear()
	gold = g.inv.gold
	g.banner.text = ""
	g.complete_quest("hale")
	check(g.quests.current("hale") == 1 and g.inv.gold == gold and g.ground_items.is_empty(), "a full bag: the quest stays open, unpaid")
	check(g.banner.text == "Your bag is full", "and says why: %s" % g.banner.text)
	g.inv.take("rusty_sword", 1)
	g.complete_quest("hale")
	check(g.quests.current("hale") == 2 and g.inv.count_of("bloodstone_rough") == 1, "with room it pays the stone")
	# a bounty whose pelts free their own slot is paid into it
	g.quests.recs["hesketh"] = {"started": true, "turned_in": 2, "progress": [0, 0, 0]}
	g.inv.clear_bag()
	for i in g.inv.BAG_SIZE - 1:
		g.inv.add("rusty_sword")
	for i in 4:
		g.inv.add("gloom_pelt")
	g.complete_quest("hesketh")
	# T170 (3.5): one banner waits for the other
	g.banner.text = ""
	g.banner_queue.clear()
	g.show_banner("Saltmere")
	g.show_banner("Quest complete: a test")
	check(g.banner.text == "Saltmere", "the first banner stays: %s" % g.banner.text)
	for i in 30:
		g.update_ui(0.1)
	check(g.banner.text == "Quest complete: a test", "then the second shows: %s" % g.banner.text)
	g.quests.reset()
	g.quests.save()
	print("PASS yard_leave" if fails.is_empty() else "FAIL yard_leave: " + ", ".join(fails))
	quit(0 if fails.is_empty() else 1)
	return true
