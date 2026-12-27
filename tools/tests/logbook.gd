# The notes of a run that was cut off (logbook.gd), as the app keeps them: a run left open makes one note at the next start, a run put
# away or closed makes none, and the start screen and Dev -> Notes say it. And the lighter picture a slow phone gets by itself (pace). (The browser's side: web/play.js.)
extends SceneTree
const Logbook := preload("res://logbook.gd")
const SaveFile := preload("res://savefile.gd")
var g
var failed := false


func check(ok: bool, what: String) -> void:
	print("%s %s" % ["ok  " if ok else "FAIL", what])
	failed = failed or not ok


func _initialize() -> void:
	for f in [Logbook.RUN, Logbook.NOTES]:
		if FileAccess.file_exists(f):
			DirAccess.remove_absolute(f)
	g = load("res://main.tscn").instantiate()
	root.add_child(g)


func run() -> Logbook:
	var b := Logbook.new(g)
	b.on = true
	g.add_child(b)
	return b


func _process(_d: float) -> bool:
	if g.get("hud") == null:
		return false
	check(g.logbook == null, "the tests' own runs keep no notes")
	var a := run()
	check(a.notes.is_empty() and not a.fresh, "a first start: no notes")
	a.up = 750.0
	a.beat()
	a.on = false                 # cut off: nothing closes it
	a.free()
	var b := run()
	check(b.fresh and b.notes.size() == 1, "a run cut off makes one note (%d)" % b.notes.size())
	var said: String = b.line(b.notes[0]) if not b.notes.is_empty() else ""
	check(g.VERSION in said and "saltmere" in said and "%d:%d" % [g.player.x, g.player.y] in said and "12.5 min" in said, "it says where and when: %s" % said.replace("\n", " / "))
	b.notification(Node.NOTIFICATION_APPLICATION_PAUSED)
	b.on = false                 # closed by the phone while put away
	b.free()
	var c := run()
	check(not c.fresh and c.notes.size() == 1, "closed while put away: no new note")
	c.free()                     # closed as it should be
	var d := run()
	check(not d.fresh and d.notes.size() == 1, "closed: no new note")
	for i in 12:
		SaveFile.write(Logbook.RUN, {"open": true, "v": "v%d" % i})
		d.look()
	check(d.notes.size() == Logbook.KEEP and d.notes[0]["v"] == "v11", "the newest %d are kept" % Logbook.KEEP)
	# a phone that can't keep up: the lighter picture by itself, once, and never against a choice made by hand
	var inv = g.inv
	for i in 2:
		d.pace(24, 1080)
	check(not inv.light_picture, "ten slow seconds: still sharp")
	d.pace(45, 1080)
	d.pace(24, 1080)
	d.pace(24, 1080)
	check(not inv.light_picture, "a slow spell broken off: still sharp")
	d.pace(24, 1080)
	check(inv.light_picture and root.content_scale_mode == Window.CONTENT_SCALE_MODE_VIEWPORT, "fifteen slow seconds in a row: cooler")
	check("softer" in g.banner.text + " ".join(g.banner_queue), "and it says so")
	check(SaveFile.read("user://save.json").get("light_picture", false) == true, "it is kept")
	g.dev_menu.show_tab("hero")
	var words: Array[String] = [g.dev_menu.picture_button.text]
	for i in 3:
		g.dev_menu.picture_button.pressed.emit()
		words.append(g.dev_menu.picture_button.text)
		for k in 4:
			if i < 2:
				d.pace(10, 1080)
		check(inv.light_picture == (i == 1), "%s: slow or not, it stays" % words[-1])
	check(words == (["Picture: auto (cooler)", "Picture: sharp", "Picture: cooler", "Picture: auto (sharp)"] as Array[String]), "auto, sharp, cooler, auto (%s)" % ", ".join(words))
	for i in 4:
		d.pace(10, 720)
	check(not inv.light_picture, "a small screen: nothing to gain, still sharp")
	g.logbook = d
	var screen: Control = g.show_start_screen()
	var told := false
	for l: Label in screen.find_children("*", "Label", true, false):
		told = told or "The game stopped last time" in l.text
	check(told, "the start screen says so")
	g.dev_menu.show_tab("notes")
	check("Now: " in g.dev_menu.notes_text.text and "v11" in g.dev_menu.notes_text.text and "v4" in g.dev_menu.notes_text.text, "Dev -> Notes lists them")
	paused = false
	print("%s logbook" % ("FAIL" if failed else "PASS"))
	quit(1 if failed else 0)
	return true
