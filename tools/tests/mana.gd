# Mana test: a cast spends its cost, no mana means no cast and no cooldown spent,
# a tonic restores 30, Odric sells tonics, level-up refills.
#   godot --headless --path . --fixed-fps 60 -s tools/tests/mana.gd
extends SceneTree
var g
var t := 0.0
var step := 0
var fails: Array[String] = []
func _initialize() -> void:
	g = load("res://main.tscn").instantiate()
	root.add_child(g)
func check(ok: bool, what: String) -> void:
	print(("ok   " if ok else "FAIL ") + what)
	if not ok:
		fails.append(what)
func _process(delta: float) -> bool:
	t += delta
	if t < 0.3 or step > 0:
		return false
	step = 1
	var I = load("res://inventory.gd")
	var inv = g.inv
	# no class counts as the Sellsword
	inv.hero_class = ""
	inv.level = 1
	check(g.max_mp() == 30, "classless hero has the Sellsword's 30 mana (got %d)" % g.max_mp())
	inv.level = 3
	check(g.max_mp() == 34, "level 3 Sellsword has 34 mana (got %d)" % g.max_mp())
	inv.hero_class = "ashcaller"
	check(g.max_mp() == 90 + 12, "level 3 Ashcaller has 102 mana (got %d)" % g.max_mp())
	inv.level = 1
	inv.hero_class = "sellsword"
	# a cast spends its cost
	g.skills.forget()   # T121: Cleave is known from level 1
	g.abilities.clear()
	g.hero_mp = 30
	check(g.use_ability("iron_skin") == false, "ability not owned is refused")
	g.skills.teach(["iron_skin"])
	check(g.use_ability("iron_skin"), "Iron Skin casts with mana")
	check(g.hero_mp == 20, "Iron Skin spent 10 mana (mp %d)" % g.hero_mp)
	# short of mana: refused, no cooldown spent
	g.abilities.clear()
	g.hero_mp = 5
	check(not g.use_ability("iron_skin"), "refused at 5 mana")
	check(g.abilities.left("iron_skin") == 0.0 and g.hero_mp == 5, "no cooldown or mana spent when refused")
	g.hero_mp = 0
	check(not g.use_ability("iron_skin"), "refused at 0 mana")
	check(g.abilities.left("iron_skin") == 0.0, "no cooldown at 0 mana")
	# tonic
	g.hero_mp = 0
	g.potion_cd = 0.0
	inv.tonics = 3
	g.drink_tonic()
	check(g.hero_mp == 30 and inv.tonics == 2, "tonic restores 30 mana (mp %d, tonics %d)" % [g.hero_mp, inv.tonics])
	check(g.potion_cd > 0.0, "tonic starts the potion cooldown")
	# regen
	g.hero_mp = 0
	g.mp_acc = 0.0
	g.update_hero(1.0)
	check(g.hero_mp >= 1, "mana regenerates (mp %d)" % g.hero_mp)
	# shop
	inv.gold = 100
	inv.tonics = 1
	check("tonic" in I.Items.ware_ids(1), "Odric stocks tonics")
	check(inv.buy("tonic") and inv.tonics == 2 and inv.gold == 100 - I.buy_price("tonic"), "bought a tonic")
	inv.tonics = I.TONIC_MAX
	check(inv.cannot_buy("tonic") != "", "refuses tonics when the belt is full")
	# level up refills
	g.hero_mp = 0
	g.inv.xp = 0
	g.inv.level = 1
	g.respawn_hero()
	check(g.hero_mp == g.max_mp(), "respawn refills mana")
	if fails.is_empty():
		print("PASS mana")
		quit(0)
	else:
		print("FAIL mana: ", ", ".join(fails))
		quit(1)
	return false
