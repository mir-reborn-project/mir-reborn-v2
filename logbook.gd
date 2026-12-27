extends Node
# What happened when the game stopped by itself (owner, 2026-12-27: a crash on the phone left nothing to read). Every few seconds it
# writes down where the hero is, the version, the memory and the frames a second; a start that finds the last run still open knows
# that run was cut off, and keeps its last lines as a note. The newest is on the start screen once, all of them in Dev -> Notes.
# In the browser the page keeps them (mirBeat, mirNotes in export_presets.cfg's html/head_include), since it is still there when the
# engine is not; the app keeps them in two files. On a computer (the tests, the editor) nothing is kept unless `on` is set.

const SaveFile := preload("res://savefile.gd")
const RUN := "user://run.json"        # the run that is open now: its last beat
const NOTES := "user://notes.json"    # {"notes": [newest first]}
const BEAT := 5.0
const KEEP := 8
const GAP := 2.0          # s: a longer time between two frames is a load or the phone put away, not a slow game
const SLOW := 30          # frames a second: under it for SLOW_BEATS in a row, the picture is drawn lighter (pace)
const SLOW_BEATS := 3
const HIGH := 800         # px: a screen no higher has nothing to gain (the lighter picture is drawn 720 high)

var g                       # main.gd
var web := OS.has_feature("web")
var on := OS.has_feature("web") or OS.has_feature("mobile")
var notes: Array = []       # {what, when, v, map, tile, min, tex, free (the phone's memory; 0 in a browser), fps, pic}, newest first
var last := {}              # this run's last beat
var fresh := false          # the newest is from the run just before this one
var away := false           # the phone shows something else: being closed now is no crash
var t := 0.0                # s played since the last beat, by the clock: Godot cuts a slow frame's delta short
var frames := 0
var seen := Time.get_ticks_msec()    # the last frame
var up := 0.0               # s played since the start
var slow := 0               # beats in a row under SLOW
var save_cb                 # the page's way to save the hero; it dies with its last reference


func _init(game) -> void:
	g = game
	process_mode = Node.PROCESS_MODE_ALWAYS


func _ready() -> void:
	if on:
		look()


# Reads what is there, and makes a note of a run that never closed.
func look() -> void:
	if web:
		save_cb = JavaScriptBridge.create_callback(func(_args): g.inv.save())
		JavaScriptBridge.get_interface("window").mirSave = save_cb
		var said = JSON.parse_string(str(JavaScriptBridge.eval("window.mirNotes ? mirNotes() : '{}'", true)))
		if said is Dictionary:
			notes = said.get("notes", [])
			fresh = bool(said.get("fresh", false))
	else:
		notes = SaveFile.read(NOTES).get("notes", [])
		var was := SaveFile.read(RUN)
		if bool(was.get("open", false)):
			was.erase("open")
			was["what"] = "it was cut off, perhaps for want of memory"
			notes.push_front(was)
			notes.resize(mini(notes.size(), KEEP))
			SaveFile.write(NOTES, {"notes": notes})
			fresh = true
	beat()


func _process(_delta: float) -> void:
	if not on:
		return
	var gap := (Time.get_ticks_msec() - seen) / 1000.0
	seen = Time.get_ticks_msec()
	if gap > GAP:
		return
	t += gap
	frames += 1
	if t >= BEAT:
		beat()
		if not g.behind_start and not get_tree().paused:
			pace(int(last["fps"]), mini(get_window().size.x, get_window().size.y))


# The owner, 2026-12-27 ("switch to cooler automatically"): a phone that can't keep up draws the lighter picture from then on (saved
# with the hero), unless he chose one himself (Dev -> Hero -> Picture). It never goes back by itself: it would only be slow again.
func pace(fps: int, high: int) -> void:
	slow = slow + 1 if fps < SLOW else 0
	if slow < SLOW_BEATS or high <= HIGH or g.inv.light_picture or g.inv.picture_by_hand:
		return
	slow = 0
	g.inv.light_picture = true
	g.inv.save()
	g.set_picture()
	g.show_banner("The picture is softer now, to keep the game smooth")


func beat() -> void:
	up += t
	var now := {"when": Time.get_datetime_string_from_system(true).left(16), "v": g.VERSION, "map": g.map_id, "tile": "%d:%d" % [g.player.x, g.player.y],
		"min": snappedf(up / 60.0, 0.1), "tex": int(Performance.get_monitor(Performance.RENDER_TEXTURE_MEM_USED) / 1048576.0),
		"free": maxi(0, int(int(OS.get_memory_info().get("available", 0)) / 1048576.0)), "fps": roundi(frames / maxf(t, 0.001)),
		"pic": "%dx%d %s" % [get_window().size.x, get_window().size.y, "cooler" if g.inv.light_picture else "sharp"]}
	t = 0.0
	frames = 0
	last = now
	if web:
		JavaScriptBridge.eval("window.mirBeat && mirBeat(%s)" % JSON.stringify(now), true)
	else:
		now["open"] = not away
		SaveFile.write(RUN, now)


func _notification(what: int) -> void:
	if not on or web:       # (the page knows when it is put away)
		return
	if what == NOTIFICATION_APPLICATION_PAUSED or what == NOTIFICATION_APPLICATION_RESUMED:
		away = what == NOTIFICATION_APPLICATION_PAUSED
		beat()


func _exit_tree() -> void:
	if on and not web:
		away = true
		beat()


static func line(n: Dictionary) -> String:
	var free := int(n.get("free", 0))
	return "%s  %s  %s %s  after %s min, %d frames a second at %s, pictures %d MB%s\n%s" % [str(n.get("when", "?")).replace("T", " "), n.get("v", "?"), n.get("map", "?"), n.get("tile", "?"),
		n.get("min", "?"), int(n.get("fps", 0)), n.get("pic", "?"), int(n.get("tex", 0)), ", phone %d MB free" % free if free > 0 else "", n.get("what", "?")]


# For the start screen: two lines.
static func short(n: Dictionary) -> String:
	return "The game stopped last time: %s. Your hero is safe.\n%s, %s %s, after %s min, %d frames a second, %d MB of pictures" % [n.get("what", "?"), n.get("v", "?"), n.get("map", "?"),
		n.get("tile", "?"), n.get("min", "?"), int(n.get("fps", 0)), int(n.get("tex", 0))]


func text() -> String:
	var out: Array[String] = ["Now: %d frames a second at %s, %d MB of pictures, %s min played" % [int(last.get("fps", 0)), last.get("pic", "?"), int(last.get("tex", 0)), last.get("min", 0)]]
	for n in notes:
		if n is Dictionary:
			out.append(line(n))
	if notes.is_empty():
		out.append("The game has not stopped by itself since these notes began.")
	return "\n\n".join(out)
