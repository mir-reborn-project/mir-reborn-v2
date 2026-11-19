# Sound player (T39): a pool of 8 non-positional AudioStreamPlayers; the oldest is reused.
# play(id, at): `at` is a tile; volume falls with distance from the hero.
extends Node

const Data := preload("res://data/sounds.gd")
const POOL := 8
const MIN_GAP := 0.06       # seconds: the same id twice this fast is skipped
const NEAR := 4.0           # tiles: full volume
const FAR := 14.0           # tiles: -18 dB; silent beyond

var players: Array[AudioStreamPlayer] = []
var streams := {}           # file name -> AudioStream
var last_played := {}       # id -> time (ms)
var played := {}            # id -> count, for tests
var next_player := 0


func _ready() -> void:
	for i in POOL:
		var p := AudioStreamPlayer.new()
		add_child(p)
		players.append(p)


# Resolves an id to a SOUNDS key, dropping `_<part>` from the end until one matches ("" if none).
func resolve(id: String) -> String:
	while not Data.SOUNDS.has(id):
		var cut := id.rfind("_")
		if cut < 0:
			return ""
		id = id.substr(0, cut)
	return id


func load_stream(file: String) -> AudioStream:
	if not streams.has(file):
		streams[file] = load("res://sounds/%s.ogg" % file)
	return streams[file]


func play(id: String, at: Variant = null) -> void:
	var key := resolve(id)
	if key == "":
		return
	var now := Time.get_ticks_msec()
	if now - int(last_played.get(key, -100000)) < int(MIN_GAP * 1000.0):
		return
	var db := float(Data.SOUNDS[key]["db"])
	if at != null:
		var hero: Variant = get_parent().get("player") if get_parent() != null else null
		if hero is Vector2i:
			var d := Vector2(at as Vector2i - hero as Vector2i).length()
			if d > FAR:
				return
			if d > NEAR:
				db -= 18.0 * (d - NEAR) / (FAR - NEAR)
	last_played[key] = now
	played[key] = int(played.get(key, 0)) + 1
	var files: Array = Data.SOUNDS[key]["files"]
	var stream := load_stream(files[randi() % files.size()])
	if stream == null:
		return
	var p := players[next_player]   # round robin: the oldest sound is the one replaced
	next_player = (next_player + 1) % POOL
	p.stream = stream
	p.volume_db = db
	p.pitch_scale = randf_range(0.94, 1.06)
	p.play()
