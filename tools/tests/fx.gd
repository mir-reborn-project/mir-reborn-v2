# Effects in motion (fx.gd): every ability cast in the Warrens' cavern, with its capstone or its
# power move, two moments of each saved into one sheet; checks every cast leaves its effect and
# that the effects clear away afterwards.
#   SHOT_DIR=/tmp/shots xvfb-run -s "-screen 0 1280x720x24" godot --path . --rendering-driver opengl3 --resolution 1280x720 -s tools/tests/fx.gd
extends SceneTree
var g
var t := 0.0
var next_at := 1.0
var step := -1
var phase := 0
var shots: Array = []        # [label, Image]
var fails: Array[String] = []
var made := 0
const AT := Vector2i(20, 14)
# class, ability, extra talents, stacks (5 = the power move), foes (offsets from the hero), label
const CASES := [
	["sellsword", "cleave", [], 3, [Vector2i(1, -1), Vector2i(1, 0), Vector2i(0, -1), Vector2i(-1, 1)], "Cleave, Fury 3"],
	["sellsword", "cleave", ["reaper"], 5, [Vector2i(1, -1), Vector2i(1, 0), Vector2i(0, -1), Vector2i(-1, 0)], "Reaper, power move"],
	["sellsword", "shoulder_rush", [], 0, [Vector2i(3, 0)], "Shoulder Rush"],   # T119b: on the floor, so the Ram's cracks show
	["sellsword", "shoulder_rush", ["battering_ram"], 5, [Vector2i(3, 0), Vector2i(4, 0), Vector2i(3, 1)], "Battering Ram, power move"],
	["sellsword", "iron_skin", ["unbroken"], 0, [], "Iron Skin, Unbroken"],
	["ashcaller", "firebolt", ["wildfire"], 3, [Vector2i(5, 0), Vector2i(6, 0), Vector2i(5, 1)], "Firebolt, Wildfire, Cinders 3"],   # T118b: on the floor, so the splash lands on it
	["ashcaller", "flashfire", ["wide_ring"], 5, [Vector2i(2, -2), Vector2i(-2, 1), Vector2i(1, 2), Vector2i(0, -3)], "Flashfire, Wide Ring, power move"],
	["ashcaller", "ash_ward", ["burning_ward"], 0, [], "Ash Ward, Burning Ward"],
	["saltbinder", "salt_charm", ["marsh_rot"], 5, [Vector2i(5, 0)], "Salt Charm, power move"],   # T119: on the floor, so the burst shows
	["saltbinder", "brine_mend", ["salt_circle"], 0, [], "Brine Mend, Salt Circle"],
	["saltbinder", "bind_drowned", ["grasping_deep"], 5, [], "Drowned Captain, power move"],
	# T119b: each power move beside its normal cast (the power colour only on the empowered cast)
	["sellsword", "cleave", ["reaper"], 3, [Vector2i(1, -1), Vector2i(1, 0), Vector2i(0, -1), Vector2i(-1, 0)], "Reaper"],
	["sellsword", "shoulder_rush", ["battering_ram"], 3, [Vector2i(3, 0), Vector2i(4, 0), Vector2i(3, 1)], "Battering Ram"],
	["sellsword", "iron_skin", ["unbroken"], 5, [], "Iron Skin, Unbroken, power move"],
	["ashcaller", "firebolt", ["wildfire"], 5, [Vector2i(5, 0), Vector2i(6, 0), Vector2i(5, 1)], "Firebolt, Wildfire, power move"],
	["ashcaller", "flashfire", ["wide_ring"], 3, [Vector2i(2, -2), Vector2i(-2, 1), Vector2i(1, 2), Vector2i(0, -3)], "Flashfire, Wide Ring"],
	["ashcaller", "ash_ward", ["burning_ward"], 5, [], "Ash Ward, Burning Ward, power move"],
	["saltbinder", "salt_charm", ["marsh_rot"], 3, [Vector2i(5, 0)], "Salt Charm"],
	["saltbinder", "brine_mend", ["salt_circle"], 5, [], "Brine Mend, Salt Circle, power move"],
	["saltbinder", "bind_drowned", ["grasping_deep"], 0, [], "Drowned Captain"],
	# T119: Grasping Deep's hands (crew.gd grabs once five sailors are up; here fx.hands is called on each foe)
	["saltbinder", "hands", ["grasping_deep"], 0, [Vector2i(2, 0), Vector2i(3, 1)], "Grasping Deep's hands"],
]
const MOMENTS := [0.1, 0.32]
var pw_seen := 0               # parts in the power colour at the first moment
var moments: Array = MOMENTS     # FX_MOMENTS=0.45,0.7 shoots two other moments (a wave at its reach)


func _initialize() -> void:
	if not OS.get_environment("FX_MOMENTS").is_empty():
		moments = Array(OS.get_environment("FX_MOMENTS").split(",")).map(func(v: String) -> float: return float(v))
	g = load("res://main.tscn").instantiate()
	root.add_child(g)


func check(ok: bool, what: String) -> void:
	print(("ok   " if ok else "FAIL ") + what)
	if not ok:
		fails.append(what)


func setup(c: Array) -> void:
	for m: Dictionary in g.monsters:
		if m["alive"] and g.cheb(m["pos"] - AT) < 9:
			g.kill_monster(m, false)
	g.clear_thralls()
	g.abilities.clear()
	g.player = AT
	g.draw_grid = Vector2(AT)
	g.target = AT
	g.facing = "090"
	g.inv.hero_class = c[0]
	g.talents.ranks.clear()
	g.skills.forget()
	g.skills.teach([c[1]])   # T121: abilities are learned
	for x in c[2]:
		g.talents.ranks[x] = 1
	g.skills.mark(c[1])
	g.abilities.power = c[3]
	g.hero_mp = 999
	g.hero_hp = g.max_hp()
	g.attack_target = null
	for off: Vector2i in c[4]:
		var m: Dictionary = g.spawn_monster("skeleton", AT + off)
		m["stun_t"] = 99.0
		m["hp"] = 100000
		if g.attack_target == null:
			g.attack_target = m


func powered(n: Node) -> int:   # light parts under n that wear a power move's material (fx.gd power_mats)
	var k := 0
	for ch: Node in n.get_children():
		if ch is CanvasItem and (ch as CanvasItem).material != null and g.fx.power_mats.values().has((ch as CanvasItem).material):
			k += 1
		k += powered(ch)
	return k


func snap(label: String) -> void:
	var img: Image = root.get_texture().get_image()
	var c := Vector2i(img.get_width() / 2, img.get_height() / 2)
	var r := Rect2i(c.x - 420, c.y - 300, 840, 420)
	shots.append([label, img.get_region(r)])


func _process(delta: float) -> bool:
	t += delta
	if t < next_at:
		return false
	if step == -1:
		g.god_mode = true
		g.load_map("warrens", "S")
		step = 0
		phase = 0
		next_at = t + 1.0
		return false
	if step < CASES.size():
		var c: Array = CASES[step]
		if phase == 0:
			setup(c)
			phase = 1
			next_at = t + 0.4
		elif phase == 1:
			made = g.fx.made
			var ok: bool = true
			if c[1] == "hands":
				for m: Dictionary in g.monsters:
					if m["alive"] and g.cheb(m["pos"] - AT) <= 4:
						g.fx.hands(m)
			else:
				ok = g.use_ability(c[1])
			check(ok, "%s: cast" % c[5])
			phase = 2
			next_at = t + moments[0]
		elif phase == 2:
			check(g.fx.made > made, "%s: effect made (%d parts)" % [c[5], g.fx.made - made])
			pw_seen = powered(g.fx.glow) + powered(g.fx.ground)   # T119b: the power colour on the power move only
			snap("%s  %.2f s" % [c[5], moments[0]])
			phase = 3
			next_at = t + moments[1] - moments[0]
		else:
			var pw: int = maxi(pw_seen, powered(g.fx.glow) + powered(g.fx.ground))   # at either moment (a rush hits late)
			if c[3] >= 5:
				check(pw > 0, "%s: in the power colour (%d parts)" % [c[5], pw])
			else:
				check(pw == 0, "%s: in its own colour (%d parts in the power colour)" % [c[5], pw])
			snap("%s  %.2f s" % [c[5], moments[1]])
			step += 1
			phase = 0
			next_at = t + 2.6
		return false
	# all cast: the effects clear away (buffs last their time, so drop them first)
	g.abilities.clear()
	g.clear_thralls()
	if phase == 0:
		phase = 1
		next_at = t + 2.5
		return false
	var left: int = g.fx.glow.get_child_count() + g.fx.ground.get_child_count()
	check(left <= 2, "effects clear away (%d left)" % left)
	var dir := OS.get_environment("SHOT_DIR")
	if not dir.is_empty() and not shots.is_empty():
		var w: int = shots[0][1].get_width() / 2
		var h: int = shots[0][1].get_height() / 2
		var sheet := Image.create(w * 2, h * ((shots.size() + 1) / 2), false, Image.FORMAT_RGBA8)
		for i in shots.size():
			var im: Image = shots[i][1].duplicate()
			im.resize(w, h)
			sheet.blit_rect(im, Rect2i(0, 0, w, h), Vector2i((i % 2) * w, (i / 2) * h))
		sheet.save_png(dir.path_join("fx_sheet.png"))
		for i in shots.size():
			if OS.get_environment("FX_EACH") == "1":
				shots[i][1].save_png(dir.path_join("fx_%02d.png" % i))
			print("shot %d: %s" % [i, shots[i][0]])
	if fails.is_empty():
		print("PASS fx")
		quit(0)
	else:
		print("FAIL fx: ", ", ".join(fails))
		quit(1)
	return false
