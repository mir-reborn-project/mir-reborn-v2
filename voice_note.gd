extends Button
# A spoken note while playing (owner, 2026-12-28: "If I see something that looks off I should be able record it and you know where
# I was in the game at that point"). The Note button beside Dev, in builds with the dev menu only: a tap keeps the place, the picture
# on the screen and who and what stands near, and opens the microphone; a second tap ends it. Dev -> Notes saves them all to the
# phone as one zip, and tools/voice_notes.py turns that into words and places for a session to read.
# The browser records (PAGE: its MediaRecorder); the files lie in user://voice, so a page that loads again still has them. The app
# has no recorder yet and no button. On a computer, and where the microphone is refused, a note is its place and picture alone.

const SaveFile := preload("res://savefile.gd")
const MonsterTypes := preload("res://data/monster_types.gd")
const DIR := "user://voice"
const INDEX := DIR + "/notes.json"    # {"next": the next note's number, "notes": [oldest first]}
const LONGEST := 120.0    # s: a note forgotten open ends itself
const KEEP := 40          # notes held until they are cleared (about 0.4 MB each)
const WAIT := 6.0         # s for the browser to hand over the voice once told to stop
const NEAR := 8           # tiles round the hero
const WIDEST := 1920      # px: a larger picture is made smaller
const PAGE := """
window.mirVoice = window.mirVoice || (() => {
  let rec = null, mic = null, turn = 0;
  const shut = () => { if (mic) mic.getTracks().forEach(t => t.stop()); mic = null; rec = null; };
  return {
    start(tell) {
      const mine = ++turn;
      if (!navigator.mediaDevices || !window.MediaRecorder) { tell('no', 'this browser has no recorder'); return; }
      // (no echo cancelling: with it Android plays the game as a phone call; the game is silent meanwhile instead)
      navigator.mediaDevices.getUserMedia({ audio: { channelCount: 1, echoCancellation: false, noiseSuppression: true, autoGainControl: true } }).then(s => {
        if (mine !== turn) { s.getTracks().forEach(t => t.stop()); return; }
        mic = s;
        const kind = ['audio/webm;codecs=opus', 'audio/mp4', 'audio/ogg;codecs=opus'].find(k => MediaRecorder.isTypeSupported(k));
        const bits = [];
        rec = new MediaRecorder(s, { mimeType: kind, audioBitsPerSecond: 32000 });
        rec.ondataavailable = e => { if (e.data.size) bits.push(e.data); };
        rec.onstop = () => {
          const type = (rec && rec.mimeType) || kind || '';
          shut();
          new Blob(bits).arrayBuffer().then(b => tell('kept', type.includes('mp4') ? 'm4a' : type.includes('ogg') ? 'ogg' : 'webm', b));
        };
        rec.start(1000);
        tell('on');
      }).catch(e => { if (mine === turn) { shut(); tell('no', e.name === 'NotAllowedError' ? 'the browser keeps the microphone from this page' : e.name === 'NotFoundError' ? 'there is no microphone' : String(e.name || e)); } });
    },
    stop() { turn++; if (rec && rec.state !== 'inactive') rec.stop(); else shut(); }
  };
})();
"""

var g                       # main.gd
var notes: Array = []       # place()'s keys and {n, voice, secs, why (no voice), shot, shot_end, trail: [[s, map, x, y]]}, oldest first
var next := 1
var state := ""             # "" | "asking" (for the microphone) | "on" | "ending"
var recorder                # start(tell), stop(): the page's mirVoice; a test's own; null: no voice
var tell                    # the page's way back here; it dies with its last reference
var since := 0              # ms: when this state began
var was_mute := false


func _init(game) -> void:
	g = game
	process_mode = Node.PROCESS_MODE_ALWAYS     # a panel or a door does not hold it up
	text = "Note"
	position = Vector2(1012, 8)                 # left of the Dev button
	size = Vector2(130, 64)
	focus_mode = Control.FOCUS_NONE
	add_theme_font_size_override("font_size", 24)
	pressed.connect(press)
	visible = OS.has_feature("web") or not OS.has_feature("mobile")


func _ready() -> void:
	DirAccess.make_dir_recursive_absolute(DIR)
	var kept := SaveFile.read(INDEX)
	notes = kept.get("notes", [])
	next = int(kept.get("next", 1))
	if OS.has_feature("web"):
		JavaScriptBridge.eval(PAGE, true)
		recorder = JavaScriptBridge.get_interface("mirVoice")
		tell = JavaScriptBridge.create_callback(heard)


func _exit_tree() -> void:
	if state != "":
		recorder.stop()
		quiet(false)


func press() -> void:
	match state:
		"":
			begin()
		"asking":
			recorder.stop()
			end("it was stopped before the microphone opened")
		"on":
			stop()


func begin() -> void:
	if notes.size() >= KEEP:
		g.show_banner("%d notes are held: save them in Dev, Notes, then clear them" % KEEP, true)
		return
	var n := place()
	n.merge({"n": next, "voice": "", "secs": 0.0, "why": "", "shot": "", "shot_end": "", "trail": [[0, g.map_id, g.player.x, g.player.y]]})
	next += 1
	notes.append(n)
	enter("asking")
	if recorder == null:
		n["shot"] = picture("note_%02d.jpg" % n["n"])
		end("no recorder here")
		return
	recorder.start(tell)        # first, so no word is lost; the picture is still the one that was tapped on (the last one drawn)
	n["shot"] = picture("note_%02d.jpg" % n["n"])
	write()                     # the place is safe even if the page dies during the note


func stop() -> void:
	var n: Dictionary = notes[-1]
	n["secs"] = snappedf(spent(), 0.1)
	if (n["trail"] as Array).size() > 1:
		n["shot_end"] = picture("note_%02d_end.jpg" % n["n"])
	quiet(false)
	enter("ending")
	recorder.stop()


# What the recorder says: ["on"], ["no", why] or ["kept", the file's ending, its bytes].
func heard(args: Array) -> void:
	if state == "":
		return
	match str(args[0]):
		"on":
			if state == "asking":
				enter("on")
				quiet(true)
		"no":
			end(str(args[1]))
		"kept":
			if state == "on":            # the phone took the microphone away
				notes[-1]["secs"] = snappedf(spent(), 0.1)
			var bytes: PackedByteArray = args[2] if args[2] is PackedByteArray else JavaScriptBridge.js_buffer_to_packed_byte_array(args[2])
			if bytes.is_empty():
				end("the recording came out empty")
				return
			var file := "note_%02d.%s" % [notes[-1]["n"], args[1]]
			if not put(file, bytes):
				end("the phone had no room for it")
				return
			notes[-1]["voice"] = file
			end("")


func end(why: String) -> void:
	quiet(false)
	enter("")
	var n: Dictionary = notes[-1]
	n["why"] = why
	write()
	g.show_banner("Note %d kept" % n["n"] if why == "" else "Note %d kept without your voice: %s" % [n["n"], why], true)


func enter(what: String) -> void:
	state = what
	since = Time.get_ticks_msec()
	text = {"": "Note", "asking": "...", "on": "Stop 0:00", "ending": "..."}[what]
	add_theme_font_size_override("font_size", 20 if what == "on" else 24)
	self_modulate = Color(1.0, 0.35, 0.3) if what == "on" else Color.WHITE


func spent() -> float:
	return (Time.get_ticks_msec() - since) / 1000.0


# The game says nothing while it records: the phone's own microphone would hear it.
func quiet(yes: bool) -> void:
	if yes:
		was_mute = AudioServer.is_bus_mute(0)
		AudioServer.set_bus_mute(0, true)
	elif state == "on":
		AudioServer.set_bus_mute(0, was_mute)


func _process(_delta: float) -> void:
	if state == "on":
		text = "Stop " + clock(spent())
		var last: Array = notes[-1]["trail"][-1]
		if [g.map_id, g.player.x, g.player.y] != last.slice(1) and int(spent()) > int(last[0]):
			notes[-1]["trail"].append([int(spent()), g.map_id, g.player.x, g.player.y])
		if spent() >= LONGEST:
			stop()
	elif state == "ending" and spent() > WAIT:
		end("the browser never handed it over")


static func clock(secs: float) -> String:
	return "%d:%02d" % [int(secs) / 60, int(secs) % 60]


# Where the hero is and what stands there.
func place() -> Dictionary:
	var who := []
	for m: Dictionary in g.monsters:
		who.append([g.cheb(m["pos"] - g.player), "%s%s%s" % ["elite " if m["elite"] else "", MonsterTypes.TYPES[m["type"]]["name"], "" if m["alive"] else " (dead)"], m["pos"]])
	for n: Dictionary in g.npcs:
		who.append([g.cheb(n["pos"] - g.player), "%s (%s)" % [n["name"], n["kind"]], n["pos"]])
	var things := []
	for t: Vector2i in g.props_by_tile:
		var spr = g.props_by_tile[t]
		if g.cheb(t - g.player) <= NEAR and is_instance_valid(spr) and spr.texture != null:
			things.append([g.cheb(t - g.player), spr.texture.resource_path.get_file().get_basename(), t])
	return {"when": Time.get_datetime_string_from_system(true).left(16), "v": g.VERSION, "map": g.map_id, "name": g.map_def.get("name", ""),
		"tile": [g.player.x, g.player.y], "faces": g.facing, "clock": snappedf(g.daynight.time, 0.01) if g.map_def.get("day_night", false) else -1.0,
		"hero": "%s, level %d" % [g.inv.hero_class, g.inv.level], "fps": g.fps_label.text if g.fps_label != null else "",
		"pic": "%dx%d %s" % [get_window().size.x, get_window().size.y, "cooler" if g.inv.light_picture else "sharp"], "who": nearest(who, 12), "things": nearest(things, 12)}


func nearest(all: Array, most: int) -> Array:
	all = all.filter(func(a: Array) -> bool: return a[0] <= NEAR)
	all.sort_custom(func(a: Array, b: Array) -> bool: return a[0] < b[0])
	return all.slice(0, most).map(func(a: Array) -> String: return "%s %d:%d" % [a[1], a[2].x, a[2].y])


# The screen as it was last drawn; "" when there is none (the tests without a display).
func picture(file: String) -> String:
	var shot := get_viewport().get_texture()
	var im := shot.get_image() if shot != null and DisplayServer.get_name() != "headless" else null
	if im == null or im.is_empty():
		return ""
	if im.get_width() > WIDEST:
		im.resize(WIDEST, roundi(im.get_height() * float(WIDEST) / im.get_width()), Image.INTERPOLATE_BILINEAR)
	return file if put(file, im.save_jpg_to_buffer(0.85)) else ""


func put(file: String, bytes: PackedByteArray) -> bool:
	var f := FileAccess.open(DIR + "/" + file, FileAccess.WRITE)
	return f != null and f.store_buffer(bytes)


func write() -> void:
	SaveFile.write(INDEX, {"next": next, "notes": notes})


# ---------------------------------------------------------------- Dev -> Notes

# All of them in one zip: notes.json, each voice and each picture.
func pack() -> PackedByteArray:
	var path := DIR + "/send.zip"
	var z := ZIPPacker.new()
	if z.open(path) != OK:
		return PackedByteArray()
	z.start_file("notes.json")
	z.write_file(JSON.stringify({"notes": notes}, " ").to_utf8_buffer())
	z.close_file()
	for n: Dictionary in notes:
		for k: String in ["voice", "shot", "shot_end"]:
			if n[k] != "" and FileAccess.file_exists(DIR + "/" + n[k]):
				z.start_file(n[k])
				z.write_file(FileAccess.get_file_as_bytes(DIR + "/" + n[k]))
				z.close_file()
	z.close()
	var bytes := FileAccess.get_file_as_bytes(path)
	DirAccess.remove_absolute(path)
	return bytes


# To the phone's downloads. The notes stay here until clear().
func send() -> void:
	if notes.is_empty() or state != "":
		return
	var file := "mir-notes-%s.zip" % Time.get_datetime_string_from_system(true).left(16).replace("T", "-").replace(":", "")
	var bytes := pack()
	if bytes.is_empty():
		g.show_banner("The notes could not be packed: the phone may be full", true)
	elif OS.has_feature("web"):
		JavaScriptBridge.download_buffer(bytes, file, "application/zip")
		g.show_banner("%s is in your downloads" % file, true)
	else:
		put("../" + file, bytes)
		g.show_banner("%s is in %s" % [file, OS.get_user_data_dir()], true)


func clear() -> void:
	if state != "":
		return
	for n: Dictionary in notes:
		for k: String in ["voice", "shot", "shot_end"]:
			if n[k] != "":
				DirAccess.remove_absolute(DIR + "/" + n[k])
	notes = []
	write()                     # (last: in the browser it is a file written that makes the page keep the change)


func list() -> String:
	if not visible:
		return "Voice notes: only in the browser game for now."
	if notes.is_empty():
		return "No voice notes. Tap Note beside Dev, say what looks off, tap it again."
	var out: Array[String] = []
	for n: Dictionary in notes:
		out.append("%d.  %s  %s %d:%d  %s" % [n["n"], str(n["when"]).replace("T", " "), n["name"], n["tile"][0], n["tile"][1], clock(n["secs"]) if n["voice"] != "" else "no voice"])
	return "\n".join(out)
