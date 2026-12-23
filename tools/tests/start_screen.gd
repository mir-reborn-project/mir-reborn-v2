# Start screen (T43): from no save, pick the Ashcaller and Begin; the class is
# saved; the screen then offers Continue; New hero + confirm deletes the saves.
#   godot --headless --path . --fixed-fps 60 -s tools/tests/start_screen.gd
extends SceneTree

const FILES := ["user://save.json", "user://talents.json", "user://quests.json"]
var g
var failed := false


func check(ok: bool, what: String) -> void:
	if not ok:
		failed = true
		print("FAIL start screen: ", what)


func wait(sec: float) -> void:
	await create_timer(sec, true, false, true).timeout


func _initialize() -> void:
	run.call_deferred()


func run() -> void:
	for f: String in FILES:
		DirAccess.remove_absolute(f)
	g = load("res://main.tscn").instantiate()
	root.add_child(g)
	await wait(0.3)
	check(g.inv.hero_class == "", "no class before choosing")
	var s: Control = g.show_start_screen()
	await wait(0.2)
	check(paused, "tree paused while the screen shows")
	check(not g.hero.visible, "hero hidden")
	var want: Vector2 = g.grid_to_screen(Vector2(g.map_def["start_view"]))
	check(g.camera.position.distance_to(want) < 1.0, "camera on the start view")
	check(not s.has_class, "no Continue without a class")
	check(s.new_button == null, "no New hero without a save")
	s.plaque_buttons[1].pressed.emit()   # the Ashcaller
	s.gender_buttons[1].pressed.emit()   # Woman
	await wait(0.2)
	await wait(0.2)
	check(s.sel == 1, "Ashcaller chosen")
	s.begin_button.pressed.emit()
	await wait(0.9)
	check(g.inv.hero_class == "ashcaller", "hero_class is ashcaller")
	check(g.hero_body_set == "hero_ashcaller_f_bare", "the hero wears hero_ashcaller_f_bare: %s" % g.hero_body_set)
	var saved = JSON.parse_string(FileAccess.get_file_as_string("user://save.json"))
	check(saved is Dictionary and saved.get("hero_class") == "ashcaller" and saved.get("hero_gender") == "f", "class and gender saved")
	check(not paused and g.hero.visible, "game runs again after Begin")
	await wait(1.0)
	check(g.camera.position.distance_to(g.grid_to_screen(g.draw_grid)) < 1.0, "camera back on the hero after Begin")

	# T181 (1.5): a saved hero's class and body are locked
	var s3: Control = g.show_start_screen()
	await wait(0.2)
	s3.plaque_buttons[0].pressed.emit()
	await wait(0.2)
	var note = s3.get("notice")
	check(s3.sel == 1 and note != null and note.visible and note.text == "New hero to change class",
		"another class's plaque says so and does nothing (sel %d)" % s3.sel)
	s3.gender_buttons[0].pressed.emit()
	await wait(0.2)
	check(s3.gender == "f", "the man or woman choice is locked (%s)" % s3.gender)
	s3.sel = 0
	s3.gender = "m"
	s3.begin_button.pressed.emit()
	await wait(0.9)
	check(g.inv.hero_class == "ashcaller" and g.inv.hero_gender == "f", "Continue never writes another class over a saved hero (%s %s)" % [g.inv.hero_class, g.inv.hero_gender])

	var s2: Control = g.show_start_screen()
	await wait(0.2)
	check(s2.has_class and s2.sel == 1, "Continue offered with the class lit")
	check(s2.new_button != null, "New hero offered")
	s2.new_button.pressed.emit()
	await wait(0.2)
	check(s2.confirm != null, "confirm shown")
	s2.no_button.pressed.emit()
	await wait(0.2)
	check(s2.confirm == null and FileAccess.file_exists("user://save.json"), "Keep leaves the save")
	s2.new_button.pressed.emit()
	await wait(0.2)
	s2.yes_button.pressed.emit()
	await wait(0.2)
	for f: String in FILES:
		check(not FileAccess.file_exists(f), "%s deleted" % f)
	for i in 3:
		await new_hero(i)
	print("PASS start screen" if not failed else "FAIL start screen")
	quit(1 if failed else 0)


# T169 (bug hunt 1.3): a new hero of each class begins with their own rings, and health and mana full.
func new_hero(i: int) -> void:
	g.queue_free()
	await wait(0.1)
	for f: String in FILES + ["user://skills.json"]:
		DirAccess.remove_absolute(f)
	g = load("res://main.tscn").instantiate()
	root.add_child(g)
	await wait(0.3)
	var s: Control = g.show_start_screen()
	await wait(0.2)
	s.plaque_buttons[i].pressed.emit()
	await wait(0.2)
	s.begin_button.pressed.emit()
	await wait(0.7)
	var own: Array = g.skills.ability_ids()
	check(not own.is_empty() and g.hud.ability_buttons.keys() == own, "%s begins with their own rings: %s, not %s" % [g.inv.hero_class, own, g.hud.ability_buttons.keys()])
	check(g.hero_hp == g.max_hp() and g.hero_mp == g.max_mp(), "%s begins whole: health %d of %d, mana %d of %d" % [g.inv.hero_class, g.hero_hp, g.max_hp(), g.hero_mp, g.max_mp()])
	check(g.map_id == "saltmere" and g.player == g.markers["S"], "%s begins on the plaza: %s" % [g.inv.hero_class, g.player])
