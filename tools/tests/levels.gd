# Level curve test (T54): 15 levels, 50 x level XP, kills pay less the weaker they are.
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
	check(I.xp_to_next(1) == 50, "xp_to_next(1) is 50")
	var inv := I.new()
	inv.add_xp(1000000)
	check(inv.level == 15 and inv.xp == 0, "huge add_xp stops at level 15 with 0 XP (got %d, %d)" % [inv.level, inv.xp])
	var fox: int = int(M.TYPES["fox"]["hp"]) / 2
	check(pay(fox, 1, int(M.TYPES["fox"]["level"])) == 15, "fox pays 15 at level 1")
	check(pay(fox, 6, 1) == 6, "fox pays 6 at level 6")
	check(pay(fox, 15, 1) == 2, "fox pays 2 at level 15")
	check(pay(int(M.TYPES["gloom"]["xp"]), 7, int(M.TYPES["gloom"]["level"])) == 48, "Gloomfox pays 48 at level 7")
	for id in M.TYPES:
		check(M.TYPES[id].has("level"), "%s has a level" % id)
	print("PASS levels" if fails.is_empty() else "FAIL levels")
	quit(0 if fails.is_empty() else 1)
