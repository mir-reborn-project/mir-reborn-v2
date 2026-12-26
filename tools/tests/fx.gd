# Effects in motion (fx.gd): every ability cast in the Warrens' cavern, with its capstone or its
# power move, two moments of each saved into one sheet; checks every cast leaves its effect and
# that the effects clear away afterwards.
#   SHOT_DIR=/tmp/shots xvfb-run -s "-screen 0 1280x720x24" godot --path . --rendering-driver opengl3 --resolution 1280x720 -s tools/tests/fx.gd
# (run_all.sh runs it in real time, as here: T152's spin is checked frame by frame from main.gd's spin_facing, so a
# slow frame that skips directions on screen does not fail it)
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
	["sellsword", "cleave", [], 5, [Vector2i(1, -1), Vector2i(1, 0), Vector2i(0, -1), Vector2i(-1, 1)], "Cleave, power move"],   # T141: two strikes
	["sellsword", "shoulder_rush", [], 0, [Vector2i(3, 0)], "Shoulder Rush"],   # T119b: on the floor, so the Ram's cracks show
	["sellsword", "shoulder_rush", ["battering_ram"], 5, [Vector2i(3, 0), Vector2i(4, 0), Vector2i(3, 1)], "Battering Ram, power move"],
	["sellsword", "iron_skin", ["unbroken"], 0, [], "Iron Skin, Unbroken"],
	["ashcaller", "firebolt", ["wildfire"], 3, [Vector2i(5, 0), Vector2i(6, 0), Vector2i(5, 1)], "Firebolt, Wildfire, Cinders 3"],   # T118b: on the floor, so the splash lands on it
	["ashcaller", "flashfire", ["wide_ring"], 5, [Vector2i(2, -2), Vector2i(-2, 1), Vector2i(1, 2), Vector2i(0, -3)], "Flashfire, Wide Ring, power move"],
	["ashcaller", "ash_ward", ["burning_ward"], 0, [], "Ash Ward, Burning Ward"],
	# T119: on the floor, so the burst shows; T152: flung round in a spin at foes 2-9 tiles away all round him
	["saltbinder", "salt_charm", ["marsh_rot"], 5, [Vector2i(5, 0), Vector2i(3, -1), Vector2i(7, 8), Vector2i(2, 4), Vector2i(-4, 4),
		Vector2i(-6, 0), Vector2i(-7, -1), Vector2i(-9, 2)], "Salt Charm, power move"],
	# T157: cast while he fights a tapped foe beside him: the spin ends the swing and turns all seven frames before the next
	["saltbinder", "salt_charm", ["marsh_rot"], 5, [Vector2i(1, 0), Vector2i(4, 3), Vector2i(-3, 2)], "Salt Charm, power move, beside a tapped foe"],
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
	# T126: the three new abilities, each beside its power move (Cinder Step has none, T181), and the new forks and capstones
	["sellsword", "sunder", [], 0, [Vector2i(1, 0)], "Sunder"],
	["sellsword", "sunder", [], 5, [Vector2i(1, 0)], "Sunder, power move"],
	["ashcaller", "cinder_step", [], 0, [Vector2i(1, 0), Vector2i(1, 1)], "Cinder Step"],
	["saltbinder", "bitter_mark", [], 0, [Vector2i(3, 0)], "Bitter Mark"],
	["saltbinder", "bitter_mark", [], 5, [Vector2i(3, 0)], "Bitter Mark, power move"],
	["sellsword", "iron_skin", ["iron_call"], 0, [Vector2i(2, 1), Vector2i(-2, 0), Vector2i(1, -2)], "Iron Skin, Iron Call"],
	["sellsword", "cleave", ["deep_cut"], 0, [Vector2i(1, 0), Vector2i(1, -1), Vector2i(0, -1)], "Cleave, Deep Cut"],
	["sellsword", "thorns", ["thorned_skin"], 0, [Vector2i(1, 0)], "Thorned Skin"],
	["ashcaller", "firebolt", ["leaping_flame"], 0, [Vector2i(5, 0), Vector2i(6, 2), Vector2i(4, -2)], "Firebolt, Leaping Flame"],
	["ashcaller", "flashfire", ["burning_ground", "backdraft"], 0, [Vector2i(1, -1), Vector2i(-1, 1), Vector2i(1, 1)], "Flashfire, Burning Ground, Backdraft"],
	["saltbinder", "salt_charm", ["salt_shards"], 0, [Vector2i(5, 0), Vector2i(6, 0), Vector2i(5, 1), Vector2i(6, -1)], "Salt Charm, Salt Shards"],
	["saltbinder", "creep", ["creeping_blight"], 0, [Vector2i(3, 0), Vector2i(4, 1), Vector2i(4, -1)], "Creeping Blight"],
	# last: its floor burns 4 s in the power colour, past the next case's check
	["ashcaller", "flashfire", ["burning_ground", "backdraft"], 5, [Vector2i(1, -1), Vector2i(-1, 1), Vector2i(1, 1)], "Flashfire, Burning Ground, Backdraft, power move"],
]
var cases: Array = CASES       # FX_ONLY=Sunder,Cinder Step shoots only the cases whose label starts with one of them
const MOMENTS := [0.1, 0.32]
var pw_seen := 0               # parts in the power colour at the first moment
var mark_at := -1.0            # T158: when to count the crimson marks on screen (cast + strike + 0.4 s); -1 = none
var mark_n := 0
var mark_case: Array = []
var again0 := 0                # T141: fx.again when the case cast
var moments: Array = MOMENTS     # FX_MOMENTS=0.45,0.7 shoots two other moments (a wave at its reach)
var spin_case := false         # T152: Salt Charm's power move cast; its facings, each change, until the spin ends
var spin_watch := false
var spin_seen: Array = []
var spin_to := ""              # the target's direction at the cast (main.gd spin_from)
var spun0 := 0                 # fx.spun (crystals thrown) at the cast
var spin_n := 0                # foes within 10
var spin_frames: Array = []    # the facing spin_facing gives on each of the Cast clip's 7 frames, read at the cast
var wheeled0 := 0              # T157: fx.wheeled (the wheel's and the burst's light parts in the power colour) at the cast
var spin_swung := false        # T157: a swing started while the spin lasted
var spin_label := ""


func _initialize() -> void:
	if not OS.get_environment("FX_MOMENTS").is_empty():
		moments = Array(OS.get_environment("FX_MOMENTS").split(",")).map(func(v: String) -> float: return float(v))
	var only := OS.get_environment("FX_ONLY")
	if not only.is_empty():
		cases = CASES.filter(func(c: Array) -> bool: return Array(only.split(",")).any(func(o: String) -> bool: return (c[5] as String).begins_with(o)))
	g = load("res://main.tscn").instantiate()
	root.add_child(g)


func check(ok: bool, what: String) -> void:
	print(("ok   " if ok else "FAIL ") + what)
	if not ok:
		fails.append(what)


func setup(c: Array) -> void:
	for m: Dictionary in g.monsters:
		if m["alive"] and g.cheb(m["pos"] - AT) < 12:   # T152: Salt Charm's power move reaches 10
			g.mobs.kill_monster(m, false)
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
		m["maxhp"] = 100000   # T185: or his bar stretches across the shot
		if g.attack_target == null:
			g.attack_target = m
	if c[1] == "salt_charm" and c[3] >= 5 and not (c[5] as String).ends_with("tapped foe"):   # T152: he stands to spin
		g.attack_target = null


func powered(n: Node) -> int:   # light parts under n that wear a power move's material (fx.gd power_mats)
	var k := 0
	for ch: Node in n.get_children():
		if ch is CanvasItem and (ch as CanvasItem).material != null and g.fx.power_mats.values().has((ch as CanvasItem).material):
			k += 1
		k += powered(ch)
	return k


# T141: a Cleave power move's second strike marks each foe the first struck once more, in the power colour; a
# normal Cleave never does. Checked when the next case starts (Reaper's marks land after the second moment).
func check_again() -> void:
	if step == 0 or step > cases.size():
		return
	var pc: Array = cases[step - 1]
	if pc[1] != "cleave":
		return
	var n: int = g.fx.again - again0
	if pc[3] < 5:
		check(n == 0, "%s: no second strike (%d marks)" % [pc[5], n])
		return
	var struck := 0
	for m: Dictionary in g.monsters:
		if m["alive"] and g.cheb(m["pos"] - AT) < 9 and int(m["hp"]) < 100000:
			struck += 1
	check(n > 0 and n == struck, "%s: second strike's marks in the power colour (%d on %d struck)" % [pc[5], n, struck])


# T152: Salt Charm's power move: the hero's facing steps clockwise through the eight directions from the one after
# the target's and ends on the target's, one turn; a crystal is thrown to each foe. Checked when the next case starts.
# The clip's frames (spin_frames, read from spin_facing at the cast) must be the seven others in clockwise order, so
# with the target's at the end all eight show. What the screen showed (spin_seen) depends on the frame rate: run_all.sh
# runs this in real time under xvfb (5-10 frames a second on CI, so a 0.5 s spin shows 3-5 of them), so it must only
# step clockwise, at least twice, and come round once to the target's.
func check_spin() -> void:
	if not spin_case:
		return
	spin_case = false
	var want := []
	for k in 7:
		want.append("%03d" % posmod(int(spin_to) + 45 * (k + 1), 360))
	check(spin_to != "" and spin_frames == want,
		"Salt Charm, power move: the clip's frames step clockwise through the seven other directions (%s from %s)" % [spin_frames, spin_to])
	var seen := spin_seen.duplicate()
	if not seen.is_empty() and seen[0] == spin_to:   # the target's, set by hero_cast before the first step
		seen.pop_front()
	var turn := 0
	var was := int(spin_to)
	var clockwise := true
	for f: String in seen:
		var d := posmod(int(f) - was, 360)
		clockwise = clockwise and d > 0
		turn += d
		was = int(f)
	check(spin_to != "" and clockwise and turn == 360 and seen.size() >= 2 and seen.back() == spin_to,
		"Salt Charm, power move: on screen he turns clockwise once, ending on the target (%s from %s)" % [spin_seen, spin_to])
	check(g.fx.spun - spun0 == spin_n, "Salt Charm, power move: a crystal to each foe (%d for %d)" % [g.fx.spun - spun0, spin_n])
	check(g.fx.wheeled - wheeled0 == 2, "%s: the wheel and the burst, in the power colour (%d)" % [spin_label, g.fx.wheeled - wheeled0])
	check(not spin_swung, "%s: no swing before the spin ends" % spin_label)


func snap(label: String) -> void:
	var img: Image = root.get_texture().get_image()
	var c := Vector2i(img.get_width() / 2, img.get_height() / 2)
	var r := Rect2i(c.x - 420, c.y - 300, 840, 420)
	shots.append([label, img.get_region(r)])


func _process(delta: float) -> bool:
	t += delta
	if spin_watch:   # T152: every change of facing while the spin lasts
		if spin_seen.is_empty() or spin_seen.back() != g.facing:
			spin_seen.append(g.facing)
		if g.attacking:
			spin_swung = true
		if g.spin_from == "":
			spin_watch = false
	if mark_at > 0.0 and t >= mark_at:   # T158: the crimson marks (glow sprites still lit) 0.4 s after each strike
		mark_at = -1.0
		mark_n = 0
		for ch: Node in g.fx.glow.get_children():
			if ch is Sprite2D and (ch as Sprite2D).modulate.a > 0.1 and absf((ch as Sprite2D).scale.x - 0.3) < 0.001:
				mark_n += 1
		var pcase: Array = mark_case
		if not pcase.is_empty():
			if pcase[3] >= 5:
				check(mark_n > 0, "%s: a crimson mark still lit 0.3 s after the strike (%d)" % [pcase[5], mark_n])
			else:
				check(mark_n == 0, "%s: a normal strike's mark is gone by 0.4 s (%d)" % [pcase[5], mark_n])
	if t < next_at:
		return false
	if step == -1:
		g.god_mode = true
		g.load_map("warrens", "S")
		step = 0
		phase = 0
		next_at = t + 1.0
		return false
	if step < cases.size():
		var c: Array = cases[step]
		if phase == 0:
			check_again()
			check_spin()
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
			elif c[1] == "thorns":   # T126: Thorned Skin's blow back on a biter (main.gd calls it from the bite)
				g.use_ability("iron_skin")
				g.fx.thorns(g.attack_target)
			elif c[1] == "creep":    # T126: Creeping Blight's rot creeping from a dead foe to the two nearest
				var near: Array = g.monsters.filter(func(o): return o["alive"] and o != g.attack_target and g.cheb(o["pos"] - AT) <= 6)
				g.fx.creep(g.attack_target, near)
			else:
				again0 = g.fx.again
				spun0 = g.fx.spun
				wheeled0 = g.fx.wheeled
				ok = g.use_ability(c[1])
				if c[1] == "salt_charm" and c[3] >= 5:
					spin_case = true
					spin_watch = true
					spin_swung = g.attacking   # hero_cast ended the swing under way
					spin_label = c[5]
					spin_seen = [g.facing]
					spin_to = g.spin_from
					spin_frames = []
					var at: float = g.anim_time
					for k in 7:   # the middle of each Cast frame (main.gd CAST_FPS)
						g.anim_time = (k + 0.5) / g.CAST_FPS
						spin_frames.append(g.spin_facing())
					g.anim_time = at
					spin_n = g.monsters.filter(func(o): return o["alive"] and g.cheb(o["pos"] - g.player) <= 10).size()
			check(ok, "%s: cast" % c[5])
			if c[1] == "cleave":
				mark_case = c
				# strike at half a swing (0.08 s, Reaper 0.15 s) after the cast
				mark_at = t + (0.15 if g.talents.reaper() else 0.08) + (0.3 if c[3] >= 5 else 0.4)   # CI's frames are coarse: the mark lasts to 0.5, so look at 0.3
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
			if c[1] == "salt_charm" and c[3] < 5:   # T157: a normal charm has no wheel and no burst
				check(g.fx.wheeled == wheeled0, "%s: no wheel, no burst" % c[5])
			if c[3] >= 5:
				check(pw > 0, "%s: in the power colour (%d parts)" % [c[5], pw])
			else:
				check(pw == 0, "%s: in its own colour (%d parts in the power colour)" % [c[5], pw])
			snap("%s  %.2f s" % [c[5], moments[1]])
			step += 1
			phase = 0
			next_at = t + 2.6
		return false
	# all cast: the effects clear away (buffs last their time, so drop them first; Bitter Mark's with its foe)
	if phase == 0:
		check_again()
		check_spin()
	for m: Dictionary in g.monsters:
		if m["alive"] and g.cheb(m["pos"] - AT) < 12:
			g.mobs.kill_monster(m, false)
	g.abilities.clear()
	g.clear_thralls()
	if phase == 0:
		phase = 1
		next_at = t + 2.5
		return false
	var left: int = g.fx.glow.get_child_count() + g.fx.ground.get_child_count()
	check(left <= 2, "effects clear away (%d left)" % left)
	# T182 3.7: Marsh Rot's cloud goes with a map that takes its foe away
	g.load_map("warrens", "S")
	var rotten: Dictionary = g.spawn_monster("fox", g.player + Vector2i(2, 0))
	g.mobs.add_dot(rotten, "rot", 10.0, 4.0)
	g.fx.tick(0.02)
	var clouds: Array = g.fx.rot_fx.values()
	check(clouds.size() == 1, "Marsh Rot's cloud is up (%d)" % clouds.size())
	g.load_map("warrens_2", "<")
	g.fx.tick(0.02)
	check(g.fx.rot_fx.is_empty() and clouds.all(func(c): return not is_instance_valid(c) or c.is_queued_for_deletion()),
		"T182 3.7: the cloud goes with a new map (%d left)" % g.fx.rot_fx.size())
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
