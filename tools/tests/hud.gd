# HUD test (T45): the HP gauge follows hp / max, a cast shows a cooldown sweep,
# tapping the potion ring drinks one.
#   godot --headless --path . --fixed-fps 60 -s tools/tests/hud.gd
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
	var h = g.hud
	g.hero_hp = g.max_hp()
	g.hero_hp -= g.max_hp() / 4
	g.update_ui(0.016)
	var fill: float = h.hp_mat.get_shader_parameter("fill")
	check(absf(fill - float(g.hero_hp) / g.max_hp()) < 0.001, "HP gauge fill is hp / max (%.3f)" % fill)
	g.talents.ranks["iron_skin"] = 1
	g.rebuild_ability_row()
	g.abilities.clear()
	g.hero_mp = g.max_mp()
	check(g.ability_buttons.has("iron_skin"), "iron_skin ring exists")
	check(g.use_ability("iron_skin"), "iron_skin casts")
	g.update_ui(0.016)
	check(h.sweeps["iron_skin"].value > 0.0, "ring shows a sweep (%.2f)" % h.sweeps["iron_skin"].value)
	g.inv.potions = 2
	g.potion_cd = 0.0
	g.hero_hp = g.max_hp() / 2
	h.potion_button.pressed.emit()
	check(g.inv.potions == 1, "potion ring drinks one (left %d)" % g.inv.potions)
	if fails.is_empty():
		print("PASS hud")
	else:
		print("FAIL hud: ", fails)
	quit(0 if fails.is_empty() else 1)
	return true
