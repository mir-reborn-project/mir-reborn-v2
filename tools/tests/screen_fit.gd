# T196: the picture fills the phone and the HUD fits it. At four shapes (and with a camera hole at either end of a long phone):
# every piece is inside the picture and the safe area, no two overlap, the boss's bar overlaps nothing, a tap on each button
# hits it, every panel is in the middle, the land is built to the corners; and a boss before the hero wears the window.
#   godot --headless --path . --fixed-fps 60 -s tools/tests/screen_fit.gd
extends SceneTree
const Edges := preload("res://edges.gd")
const Builds := preload("res://data/builds.gd")
const PartyData := preload("res://data/party.gd")
const LONG := "Quest: The Wolves at the Warden's Door (12/12)"
const SHAPES := {"16:9": Vector2i(1280, 720), "20:9": Vector2i(1600, 720), "21:9": Vector2i(1680, 720), "4:3": Vector2i(1024, 768)}
const HOLE := 90            # px of the window a camera hole takes at one end
const ROUND := 66.0         # a phone's round corners, in the HUD's pixels (6 mm)
const SLACK := 4.0          # the art's own empty rim
var g
var bad: Array = []
var n := 0


func check(ok: bool, what: String) -> void:
	n += 1
	if not ok:
		bad.append(what)
		print("FAIL ", what)


# The tests share one save (run_all.sh): what was there before is put back at the end.
const FILES := ["user://save.json", "user://talents.json", "user://quests.json", "user://skills.json"]
var was := {}
func put_back() -> void:
	for f: String in FILES:
		if was.has(f):
			FileAccess.open(f, FileAccess.WRITE).store_string(was[f])
		elif FileAccess.file_exists(f):
			DirAccess.remove_absolute(f)


func _initialize() -> void:
	for f: String in FILES:
		if FileAccess.file_exists(f):
			was[f] = FileAccess.get_file_as_string(f)
	g = load("res://main.tscn").instantiate()
	root.add_child(g)
	_run()


func wait(frames: int) -> void:
	for i in frames:
		await process_frame


func box(c: Control) -> Rect2:     # what it and all it holds cover
	var r := Rect2()
	if c.size.x > 0.0 and c.size.y > 0.0:
		r = c.get_global_rect()
	for k in c.get_children():
		if k is Control and k.visible:
			var b := box(k)
			if b.size != Vector2.ZERO:
				r = b if r.size == Vector2.ZERO else r.merge(b)
	return r


func buttons(c: Node, out: Array) -> Array:
	for k in c.get_children():
		if k is CanvasItem and k.visible:
			if k is Button:
				out.append(k)
			buttons(k, out)
	return out


# name -> [Rect2, is it round]
func pieces() -> Dictionary:
	var h = g.hud
	var out := {"his level": [Rect2(h.level_label.global_position - Vector2(0, 4), h.level_label.size), true], "his bars": [h.hp_text.get_global_rect().merge(h.mp_text.get_global_rect()).merge(h.xp_back.get_global_rect()).grow_individual(26, 9, 26, 0), false],
		"his gold": [h.gold_label.get_global_rect(), false], "the minimap": [g.minimap.get_global_rect(), false], "the chat": [g.chat_ui.bg.get_global_rect(), false],
		"the version": [g.title_label.get_global_rect(), false]}
	if h.quest_label.text != "":
		out["the quest line"] = [h.quest_label.get_global_rect(), false]
	if h.party_box.visible:     # T201
		out["the party's bars"] = [h.party_box.get_global_rect(), false]
	if h.boss_box.visible:
		out["the boss's bar"] = [box(h.boss_box), false]
	for b: Button in buttons(g.hud.get_parent(), []):
		out["button %d %s" % [out.size(), b.text]] = [b.get_global_rect(), is_equal_approx(b.size.x, b.size.y)]
	return out


func apart(a: Array, b: Array) -> bool:
	var p: Rect2 = a[0]
	var q: Rect2 = b[0]
	if a[1] and b[1]:
		return p.get_center().distance_to(q.get_center()) >= (p.size.x + q.size.x) * 0.5 - SLACK
	if a[1] or b[1]:
		var c: Rect2 = p if a[1] else q
		var r: Rect2 = q if a[1] else p
		return c.get_center().distance_to(c.get_center().clamp(r.position, r.end)) >= c.size.x * 0.5 - SLACK
	return not p.grow(-SLACK * 0.5).intersects(q.grow(-SLACK * 0.5))


func fits(name: String) -> void:
	var view := Edges.view(g)
	var safe := Edges.safe(g)
	var all := pieces()
	check(all.size() >= 17, "%s: every piece is there (%d)" % [name, all.size()])
	for k: String in all:
		var r: Rect2 = all[k][0]
		check(view.encloses(r) and safe.encloses(r), "%s: %s is inside the picture and clear of the hole (%s in %s)" % [name, k, r, safe])
		if all[k][1]:       # a ring near a corner keeps inside the glass's own round one
			for c: Vector2 in [view.position, Vector2(view.end.x, 0), view.end, Vector2(0, view.end.y)]:
				var mid := c + (view.get_center() - c).sign() * ROUND
				var at := r.get_center()
				var by := (at - mid) * (c - mid).sign()
				check(by.x <= 0.0 or by.y <= 0.0 or by.length() + r.size.x * 0.5 <= ROUND + SLACK, "%s: %s is clear of the round corner" % [name, k])
	var ks := all.keys()
	for i in ks.size():
		for j in i:
			if ks[i].begins_with("his ") and ks[j].begins_with("his "):      # the medallion, its bars and the gold are one piece
				continue
			check(apart(all[ks[i]], all[ks[j]]), "%s: %s and %s do not overlap (%s, %s)" % [name, ks[j], ks[i], all[ks[j]][0], all[ks[i]][0]])


func tap(at: Vector2) -> void:       # in the window's own pixels, as a finger's come
	var k := Vector2(root.size) / Edges.view(g).size
	for down: bool in [true, false]:
		var e := InputEventMouseButton.new()
		e.button_index = MOUSE_BUTTON_LEFT
		e.pressed = down
		e.position = at * k
		e.global_position = at * k
		root.push_input(e)


func taps(name: String) -> void:
	for b: Button in buttons(g.hud.get_parent(), []):
		var got := [0]
		var note := func() -> void: got[0] += 1
		b.pressed.connect(note)
		tap(b.get_global_rect().get_center())
		check(got[0] == 1, "%s: a tap on the button at %s hits it" % [name, b.get_global_rect()])
		if is_instance_valid(b):
			b.pressed.disconnect(note)
		g.close_panels()
		if g.dev_menu != null:
			g.dev_menu.visible = false


func panels(name: String) -> void:
	var view := Edges.view(g)
	for p: Control in [g.bag_ui, g.talent_ui, g.shop_ui, g.train_ui, g.quest_ui, g.party_ui, g.boat, g.dev_menu]:
		var r := p.get_global_rect()
		check(absf(r.get_center().x - view.get_center().x) <= 1.0 and absf(r.get_center().y - view.get_center().y) <= 170.0 and view.encloses(r), "%s: the panel %s is in the middle (%s of %s)" % [name, p.get_script().resource_path.get_file(), r, view])
	g.toggle_map()
	check(g.map_view.get_global_rect().is_equal_approx(view), "%s: the Map covers the whole picture (%s)" % [name, g.map_view.get_global_rect()])
	g.toggle_map()


# The land stands to the corners, and a tree's height below the foot, wherever in his sector he is.
func land(name: String) -> void:
	var half := Edges.view(g).size * 0.5
	for off: Vector2i in [Vector2i(0, 0), Vector2i(15, 0), Vector2i(0, 15), Vector2i(15, 15)]:
		g.player = Vector2i(112, 96) + off
		g.draw_grid = Vector2(g.player)
		g.target = g.player
		g.world.update_sectors(true)
		var c: Vector2 = g.grid_to_screen(g.draw_grid)
		for at: Vector2 in [Vector2(-half.x, -half.y), Vector2(half.x, -half.y), Vector2(-half.x, half.y + 150), Vector2(half.x, half.y + 150)]:
			var t := Vector2i(g.flat_grid(c + at).round())
			check(g.world.built.has(g.world.sector_of(t)), "%s: the land at the picture's corner is built (%s, he is at %s)" % [name, t, g.player])


func start(name: String) -> void:
	g.inv.hero_class = ""      # nobody chosen yet
	var s: Control = g.show_start_screen()
	var view := Edges.view(g)
	check(s.get_child(0).get_global_rect().is_equal_approx(view) and s.get_child(1).get_global_rect().is_equal_approx(view), "%s: the start screen's shade covers the picture (%s)" % [name, s.get_child(0).get_global_rect()])
	check((s.page.global_position + Edges.SHEET * 0.5 - view.get_center()).length() <= 1.0, "%s: its page is in the middle" % name)
	for b: Button in buttons(s, []):
		check(view.encloses(b.get_global_rect()), "%s: the start screen's buttons are inside (%s)" % [name, b.get_global_rect()])
	s.pick(1)
	await wait(2)
	var old: Control = s.page
	tap(s.plaque_buttons[2].get_global_rect().get_center())
	await wait(2)
	check(s.sel == 2 and s.page != old, "%s: a tap chooses a class" % name)
	s.begin()
	await create_timer(0.7).timeout
	await wait(2)
	check(not paused and g.hud.is_visible_in_tree(), "%s: and Begin begins" % name)


func window() -> void:
	g.load_map("hollow_chamber", "S")
	g.god_mode = true
	var vael: Dictionary = g.monsters.filter(func(m): return m["boss"])[0]
	vael["stun_t"] = 1.0e9
	vael["cast_cd"] = 1.0e9
	vael["atk_t"] = 1.0e9
	vael["engaged"] = false
	var stand := func(at: Vector2i) -> void:
		g.player = at
		g.draw_grid = Vector2(at)
		g.target = at
	var home: Vector2i = vael["pos"]
	stand.call(home + Vector2i(-1, -1))      # up-screen of her: she is in front of him
	await wait(20)
	var spr: Sprite2D = vael["spr"]
	check(spr.material == g.painter.boss_mat and g.painter.boss_mat != null and absf(float(g.painter.boss_mat.get_shader_parameter("min_alpha")) - float(g.painter.SEE_BOSS["min_alpha"])) < 0.01, "a boss in front of the hero wears the window")
	check(g.hud.boss_box.visible == vael["engaged"], "(her bar shows when she fights)")
	var rim: Sprite2D = g.painter.hero_rim
	check(rim != null and rim.visible and absf(float(rim.material.get_shader_parameter("much")) - 1.0) < 0.01, "and he has the pale rim")
	if rim != null:
		var h: Sprite2D = g.hero
		check(rim.texture == h.texture and rim.region_rect == h.region_rect and (rim.global_transform * rim.offset).distance_to(h.global_transform * h.offset) < 0.01, "the rim is his own picture, where he stands")
		check(rim.position.y > spr.position.y and rim.position.y < spr.position.y + 1.0, "drawn just in front of her")
		check(h.material == null, "and his own look is left alone")
	stand.call(home + Vector2i(1, 1))
	await wait(20)
	check(spr.material == null and not rim.visible, "and takes it off when he stands before her, and the rim goes")
	stand.call(home + Vector2i(-1, -1))
	await wait(20)
	check(spr.material == g.painter.boss_mat and rim.visible, "and wears it again")
	g.hero_dead = true
	await wait(2)
	check(not rim.visible, "no rim on a fallen hero")
	g.hero_dead = false
	stand.call(home + Vector2i(-6, 6))
	await wait(20)
	check(spr.material == null and not rim.visible, "and takes it off when he is beside her")
	var small: Dictionary = g.spawn_monster("grubber", g.player + Vector2i(1, 1))
	small["stun_t"] = 1.0e9
	small["atk_t"] = 1.0e9
	await wait(20)
	check((small["spr"] as Sprite2D).visible and (small["spr"] as Sprite2D).material == null and not rim.visible, "an ordinary foe in front of him stays whole, and gives no rim")


# T201: the Tarred Gull's three beside him in the Warrens: their names and bars under his own, the quest line under those, at every
# shape and with a hole at either end; and each of the four's name ends before their bar begins.
func party() -> void:
	g.inv.party = {"to": "warrens", "done": false}
	g.load_map("warrens", "S")
	Builds.apply(g, "reaper", 15)
	g.inv.gold = 12345
	await wait(5)
	check(g.party.bars().size() == 3 and g.hud.party_box.visible, "the three are there, and their bars")
	var f: Font = g.hud.head()
	for id: String in PartyData.MATES:
		var called: String = PartyData.MATES[id]["name"]
		var wide := f.get_string_size(called, HORIZONTAL_ALIGNMENT_LEFT, -1, g.hud.PARTY_FS).x
		check(wide <= g.hud.PARTY_NAME - 4.0, "%s's name ends before the bar (%.0f of %.0f)" % [called, wide, g.hud.PARTY_NAME])
	for note: String in ["back in 188 s", "at the entrance"]:      # T204: in place of a bar, inside the box the pieces are measured by
		var wide := f.get_string_size(note, HORIZONTAL_ALIGNMENT_LEFT, -1, g.hud.PARTY_FS).x
		check(wide <= g.hud.PARTY_NOTE, "'%s' fits beside a name (%.0f of %.0f)" % [note, wide, g.hud.PARTY_NOTE])
	for name: String in SHAPES:
		root.size = SHAPES[name]
		await wait(2)
		for hole: Rect2i in holes(name):
			Edges.pretend = hole
			g.edges.lay()
			for quest in ["", LONG]:
				for boss in [false, true]:
					g.set_process(false)
					g.hud.refresh()
					g.hud.quest_label.text = quest
					g.hud.boss_box.visible = boss
					await wait(1)
					check(pieces().has("the party's bars"), "their bars are looked at")
					fits("%s%s, a party%s%s" % [name, "" if hole.size == Vector2i.ZERO else ", a hole at %s" % ("the left" if hole.position.x > 0 else "the right"), ", a quest" if quest != "" else "", ", a boss" if boss else ""])
					# T204: he is dead and one of them fights on: the button to wake, clear of all the rest
					g.hero_dead = true
					g.hud.refresh()
					g.hud.quest_label.text = quest
					g.hud.boss_box.visible = boss
					await wait(1)
					check(g.hud.wake_button.is_visible_in_tree(), "the button to wake is there")
					fits("%s, he is dead%s" % [name, ", a boss" if boss else ""])
					g.hero_dead = false
					g.hud.refresh()
					check(not g.hud.wake_button.visible, "and gone when he is up")
					g.set_process(true)
	g.hud.boss_box.visible = false
	Edges.pretend = Rect2i()
	g.edges.lay()
	g.inv.party = {"to": "", "done": false}
	g.load_map("saltmere", "S")
	await wait(2)
	check(not g.hud.party_box.visible, "and gone with them")


func holes(name: String) -> Array:
	var s: Vector2i = SHAPES[name]
	return [Rect2i()] + ([Rect2i(HOLE, 0, s.x - HOLE, s.y), Rect2i(0, 0, s.x - HOLE, s.y)] if name in ["20:9", "21:9"] else [])


func _run() -> void:
	await wait(20)
	g.god_mode = true
	for name: String in SHAPES:
		root.size = SHAPES[name]
		Builds.apply(g, "reaper", 15)      # four rings (the start screen below chooses another class)
		g.inv.gold = 12345
		await wait(2)
		var view := Edges.view(g)
		var want: Vector2 = Vector2(SHAPES[name]) * maxf(1280.0 / SHAPES[name].x, 720.0 / SHAPES[name].y)
		check(view.size.is_equal_approx(want), "%s: the picture fills the window (%s, not %s)" % [name, view.size, want])
		check(g.light_rect.get_global_rect().size.is_equal_approx(view.size) and (g.light_mat.get_shader_parameter("view_size") as Vector2).is_equal_approx(view.size), "%s: so does the light" % name)
		for hole: Rect2i in holes(name):
			Edges.pretend = hole
			g.edges.lay()
			var called := name + ("" if hole.size == Vector2i.ZERO else ", a hole on the left" if hole.position.x > 0 else ", a hole on the right")
			for quest in ["", LONG]:
				for boss in [false, true]:
					g.set_process(false)       # what the HUD shows is set by hand here
					g.hud.quest_label.text = quest
					g.hud.boss_box.visible = boss
					await wait(1)
					fits(called + (", a quest" if quest != "" else "") + (", a boss" if boss else ""))
					g.set_process(true)
			g.hud.boss_box.visible = true
			taps(called)
			panels(called)
			g.hud.boss_box.visible = false
		Edges.pretend = Rect2i()
		g.edges.lay()
		land(name)
		g.load_map("saltmere", "S")
		await wait(2)
		await start(name)
		g.load_map("saltmere", "S")
	await party()
	await window()
	print("%s screen_fit (%d checks)%s" % ["PASS" if bad.is_empty() else "FAIL", n, "" if bad.is_empty() else ": %d bad" % bad.size()])
	put_back()
	quit(0 if bad.is_empty() else 1)
