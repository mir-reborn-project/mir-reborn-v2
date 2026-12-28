# The spoken notes (voice_note.gd) with a stand-in for the browser's recorder: a tap keeps where the hero is, the game is silent while
# it records and not after, his way is followed, a second tap keeps the voice; a microphone refused, stopped early, forgotten open or
# never answering still leaves the place; the notes outlive the game, go into one zip and are cleared at the second tap.
# (The real recorder, picture and download: web/play.js. The words: tools/voice_notes.py.)
#   godot --headless --path . --fixed-fps 60 -s tools/tests/voice_note.gd
extends SceneTree
const VoiceNote := preload("res://voice_note.gd")
const VOICE := "not really opus"
var g
var failed := false


class Page:
	var note
	var says := "on"        # what it answers a start with; "" nothing yet
	var gives := true       # it hands the voice over when stopped
	func start(_tell) -> void:
		if says == "on":
			note.heard(["on"])
		elif says == "no":
			note.heard(["no", "the browser keeps the microphone from this page"])
	func stop() -> void:
		if gives and note.state == "ending":
			note.heard(["kept", "webm", VOICE.to_utf8_buffer()])


func check(ok: bool, what: String) -> void:
	print("%s %s" % ["ok  " if ok else "FAIL", what])
	failed = failed or not ok


func empty() -> void:
	DirAccess.make_dir_recursive_absolute(VoiceNote.DIR)
	for f in DirAccess.get_files_at(VoiceNote.DIR):
		DirAccess.remove_absolute(VoiceNote.DIR + "/" + f)


func _initialize() -> void:
	empty()
	g = load("res://main.tscn").instantiate()
	root.add_child(g)


func _process(_d: float) -> bool:
	if g.get("voice_note") == null:
		return false
	var v = g.voice_note
	var page := Page.new()
	page.note = v
	v.recorder = page
	check(v.visible and v.text == "Note" and v.notes.is_empty(), "the button is there, no notes")
	var at: Vector2i = g.player
	v.pressed.emit()
	check(v.state == "on" and AudioServer.is_bus_mute(0), "a tap: it records, and the game is silent")
	check(VoiceNote.SaveFile.read(VoiceNote.INDEX).get("notes", []).size() == 1, "the place is on the disk while it still records")
	g.player = at + Vector2i(2, 1)
	v.since -= 3000
	v._process(0.0)
	check(v.text == "Stop 0:03" and v.size.x == 130.0, "the button counts (%s)" % v.text)
	v.pressed.emit()
	g.player = at
	var n: Dictionary = v.notes[0]
	check(v.state == "" and v.text == "Note" and not AudioServer.is_bus_mute(0), "a second tap: ended, and the game is heard again")
	check(n["map"] == "saltmere" and n["tile"] == [at.x, at.y] and n["v"] == g.VERSION and n["name"] == "Saltmere", "it says where: %s %s" % [n["map"], n["tile"]])
	check(n["trail"] == [[0, "saltmere", at.x, at.y], [3, "saltmere", at.x + 2, at.y + 1]], "and where he walked (%s)" % [n["trail"]])
	check(n["who"].size() > 0 and n["things"].size() > 0, "and what stands near: %s; %s" % [", ".join(n["who"].slice(0, 3)), ", ".join(n["things"].slice(0, 3))])
	check(n["voice"] == "note_01.webm" and FileAccess.get_file_as_string(VoiceNote.DIR + "/note_01.webm") == VOICE, "the voice is kept")
	page.says = "no"
	v.press()
	check(v.state == "" and v.notes.size() == 2 and v.notes[1]["voice"] == "" and "microphone" in v.notes[1]["why"] and "microphone" in g.banner.text, "refused: the place is kept, and it says why (%s)" % g.banner.text)
	page.says = ""
	v.press()
	check(v.state == "asking" and not AudioServer.is_bus_mute(0), "waiting for the microphone")
	v.press()
	check(v.state == "" and v.notes.size() == 3, "stopped before it opened: the place is kept")
	page.says = "on"
	v.press()
	v.since -= int(VoiceNote.LONGEST * 1000.0)
	v._process(0.0)
	check(v.state == "" and v.notes[3]["voice"] != "" and v.notes[3]["secs"] >= VoiceNote.LONGEST, "forgotten open: it ends itself")
	page.gives = false
	v.press()
	v.press()
	check(v.state == "ending", "told to stop, no voice yet")
	v.since -= int(VoiceNote.WAIT * 1000.0) + 100
	v._process(0.0)
	check(v.state == "" and v.notes[4]["voice"] == "", "it never came: the place is kept")
	page.gives = true
	AudioServer.set_bus_mute(0, true)
	v.press()
	v.press()
	check(AudioServer.is_bus_mute(0), "a game silent before stays silent")
	AudioServer.set_bus_mute(0, false)
	var again = VoiceNote.new(g)
	root.add_child(again)
	check(again.notes.size() == 6 and again.next == 7, "the next run still has them (%d)" % again.notes.size())
	again.free()
	var zip := VoiceNote.DIR + "/test.zip"
	FileAccess.open(zip, FileAccess.WRITE).store_buffer(v.pack())
	var z := ZIPReader.new()
	check(z.open(zip) == OK and Array(z.get_files()) == ["notes.json", "note_01.webm", "note_04.webm", "note_06.webm"], "one zip: %s" % ", ".join(z.get_files()))
	check(JSON.parse_string(z.read_file("notes.json").get_string_from_utf8())["notes"].size() == 6 and z.read_file("note_01.webm").get_string_from_utf8() == VOICE, "whole")
	z.close()
	DirAccess.remove_absolute(zip)
	var d = g.dev_menu
	d.show_tab("notes")
	check(d.voice_send.text == "Save 6 voice notes to the phone" and "Saltmere %d:%d  0:03" % [at.x, at.y] in d.voice_text.text, "Dev -> Notes lists them")
	d.voice_clear.pressed.emit()
	check(v.notes.size() == 6, "one tap on Clear only asks")
	d.voice_clear.pressed.emit()
	check(v.notes.is_empty() and Array(DirAccess.get_files_at(VoiceNote.DIR)) == ["notes.json"] and d.voice_send.disabled, "the second clears them")
	v.press()
	v.press()
	check(v.notes[0]["n"] == 7, "the numbers go on")
	while v.notes.size() < VoiceNote.KEEP:
		v.notes.append(v.notes[0])
	v.press()
	check(v.state == "" and v.notes.size() == VoiceNote.KEEP and "Dev" in g.banner.text, "no more than %d" % VoiceNote.KEEP)
	empty()
	print("%s voice_note" % ("FAIL" if failed else "PASS"))
	quit(1 if failed else 0)
	return true
