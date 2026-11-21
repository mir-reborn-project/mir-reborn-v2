# Level curve test (T54): 15 levels, steeper XP table (T74), kills pay less the weaker they are.
#   godot --headless --path . -s tools/tests/levels.gd
extends SceneTree
const I := preload("res://inventory.gd")
const M := preload("res://data/monster_types.gd")
var fails: Array[String] = []
func check(ok: bool, what: String) -> void:
	print(("ok   " if ok else "FAIL ") + what)
	if not ok:
		fails.append(what)
func pay(base: int, hero: int, mon: int) -> int:
	return maxi(1, roundi(base * I.xp_factor(hero, mon)))
func _initialize() -> void:
	check(I.xp_to_next(1) == 55, "xp_to_next(1) is 55")
	check(I.xp_to_next(14) == 3977, "xp_to_next(14) is 3977")
	var inv := I.new()
	inv.add_xp(1000000)
	check(inv.level == 15 and inv.xp == 0, "huge add_xp stops at level 15 with 0 XP (got %d, %d)" % [inv.level, inv.xp])
	var fox: int = int(M.TYPES["fox"]["hp"]) / 2
	check(pay(fox, 2, 1) == 15, "fox pays 15 at level 2")
	check(pay(fox, 3, 1) == 11, "fox pays 11 at level 3")
	check(pay(fox, 4, 1) == 8, "fox pays 8 at level 4")
	check(pay(fox, 6, 1) == 2, "fox pays 2 at level 6")
	check(pay(fox, 15, 1) == 2, "fox pays 2 at level 15")
	check(pay(int(M.TYPES["gloom"]["xp"]), 7, int(M.TYPES["gloom"]["level"])) == 48, "Gloomfox pays 48 at level 7")
	for id in M.TYPES:
		check(M.TYPES[id].has("level"), "%s has a level" % id)
	print("PASS levels" if fails.is_empty() else "FAIL levels")
	quit(0 if fails.is_empty() else 1)
