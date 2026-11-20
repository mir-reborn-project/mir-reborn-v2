# Sound player. Effects (T39): a pool of 8 non-positional AudioStreamPlayers, the oldest reused;
# play(id, at): `at` is a tile, and the volume falls with distance from the hero.
# Ambience (T40): main.gd calls follow() every frame; it picks the map's AMBIENCES entry (or the
# entry of the zone the hero stands in) by day or night. The entry's looping layers crossfade in
# over FADE seconds, BED_DB under the effects, and its spot sounds (gulls, bells, owls...) start
# at random round the listener, panned left or right. A map's "sound_spots" are fixed emitters
# (the smithy's anvil) that pan and fade with distance as the hero walks by; a "loop" spot (the
# inn's piano) plays on without a break, panned and faded the same way.
extends Node

const Data := preload("res://data/sounds.gd")
const POOL := 8
const SPOT_POOL := 6
const MIN_GAP := 0.06       # seconds: the same id twice this fast is skipped
const NEAR := 4.0           # tiles: full volume
const FAR := 14.0           # tiles: -18 dB; silent beyond
const FADE := 2.0           # seconds: ambience crossfade
const BED_DB := -14.0       # loops play this far under their SOUNDS "db"
const SPOT_REACH := Vector2(900.0, 420.0)   # px round the listener where a spot sound may start
const CENTRE_DB := 6.0      # a centred 2D player gives each ear half: this makes up for it

var players: Array[AudioStreamPlayer] = []
var spot_players: Array[AudioStreamPlayer2D] = []
var preview_player: AudioStreamPlayer
var streams := {}           # file name -> AudioStream
var last_played := {}       # id -> time (ms)
var played := {}            # id -> count, for tests
var next_player := 0
var next_spot := 0
var ambience_id := ""       # the AMBIENCES entry playing now
var pinned := ""            # dev menu: an ambience played everywhere ("" = follow the map)
var layers := {}            # bed id -> {"player", "gain", "on", "db"}
var spot_wait := {}         # spot id -> seconds until it sounds
var spot_gaps := {}         # spot id -> Vector2(shortest, longest gap)
var emitters: Array = []    # the map's "sound_spots", each with its own "wait"
var loops: Array = []       # its "loop" spots: {"player", "tile", "db"}
var emit_map := ""
var night := false
var preview_next := {}      # id -> next variant the dev menu plays


func _ready() -> void:
	for i in POOL:
		var p := AudioStreamPlayer.new()
		add_child(p)
		players.append(p)
	for i in SPOT_POOL:
		var s := AudioStreamPlayer2D.new()
		s.attenuation = 0.0          # no fall-off of its own: the volume is set here
		s.max_distance = 4000.0
		s.panning_strength = 2.0
		add_child(s)
		spot_players.append(s)
	preview_player = AudioStreamPlayer.new()
	add_child(preview_player)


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


# A bed's stream, set to loop (`.import` files are git-ignored, so it is set here).
func loop_stream(id: String, variant := 0) -> AudioStream:
	var files: Array = Data.SOUNDS[id]["files"]
	var stream := load_stream(files[variant % files.size()])
	if stream is AudioStreamOggVorbis:
		(stream as AudioStreamOggVorbis).loop = true
	return stream


func pick_stream(key: String) -> AudioStream:
	var files: Array = Data.SOUNDS[key]["files"]
	return load_stream(files[randi() % files.size()])


func pitch(key: String) -> float:
	var spread := float(Data.SOUNDS[key].get("pitch", 0.06))
	return randf_range(1.0 - spread, 1.0 + spread)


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
	var stream := pick_stream(key)
	if stream == null:
		return
	var p := players[next_player]   # round robin: the oldest sound is the one replaced
	next_player = (next_player + 1) % POOL
	p.stream = stream
	p.volume_db = db
	p.pitch_scale = pitch(key)
	p.play()


# A sound at a point in the world (px), panned by where it is on screen.
func play_2d(id: String, pos: Vector2, db_offset := 0.0) -> void:
	var key := resolve(id)
	if key == "":
		return
	var stream := pick_stream(key)
	if stream == null:
		return
	played[key] = int(played.get(key, 0)) + 1
	var p := spot_players[next_spot]
	next_spot = (next_spot + 1) % SPOT_POOL
	p.stream = stream
	p.position = pos
	p.volume_db = float(Data.SOUNDS[key]["db"]) + db_offset + CENTRE_DB
	p.pitch_scale = pitch(key)
	p.play()


func listener() -> Vector2:
	var cam := get_viewport().get_camera_2d()
	return cam.global_position if cam != null else Vector2.ZERO


# Called by main.gd every frame. The first of the map's "ambience_zones" that holds the hero's
# tile wins over the map's own "ambience"; at night the "_night" ids are used.
func follow(map_id: String, map_def: Dictionary, tile: Vector2i, is_night: bool) -> void:
	night = is_night
	if map_id != emit_map:
		emit_map = map_id
		emitters.clear()
		for l: Dictionary in loops:
			(l["player"] as Node).queue_free()
		loops.clear()
		for e: Dictionary in map_def.get("sound_spots", []):
			if e.get("loop", false):
				start_loop(e)
				continue
			var em := e.duplicate()
			em["wait"] = randf_range(0.0, float(e["every"][1]))
			emitters.append(em)
	var id: String = map_def.get("ambience", "")
	if night:
		id = map_def.get("ambience_night", id)
	for z: Dictionary in map_def.get("ambience_zones", []):
		if (z["rect"] as Rect2i).has_point(tile):
			id = z.get("night", z["day"]) if night else z["day"]
			break
	ambience(pinned if pinned != "" else id)


# Crossfades to an AMBIENCES entry ("" = silence). Layers both entries share play on unbroken.
func ambience(id: String) -> void:
	if id == ambience_id:
		return
	ambience_id = id
	var def: Dictionary = Data.AMBIENCES.get(id, {})
	var want := {}
	for l: Array in def.get("layers", []):
		want[l[0]] = float(l[1])
	for k: String in layers:
		layers[k]["on"] = want.has(k)
	for k: String in want:
		if not layers.has(k):
			var stream := loop_stream(k)
			if stream == null:
				continue
			var p := AudioStreamPlayer.new()
			add_child(p)
			p.stream = stream
			p.volume_db = -80.0
			p.play(randf() * stream.get_length())   # a visit never starts the loop at the same spot
			layers[k] = {"player": p, "gain": 0.0}
		layers[k]["on"] = true
		layers[k]["db"] = float(Data.SOUNDS[k]["db"]) + BED_DB + float(want[k])
	spot_wait.clear()
	spot_gaps.clear()
	for s: Array in def.get("spots", []):
		spot_gaps[s[0]] = Vector2(s[1], s[2])
		spot_wait[s[0]] = randf_range(float(s[1]) * 0.3, float(s[2]))   # the first comes sooner


func _process(delta: float) -> void:
	for k: String in layers.keys():
		var l: Dictionary = layers[k]
		l["gain"] = move_toward(l["gain"], 1.0 if l["on"] else 0.0, delta / FADE)
		var p: AudioStreamPlayer = l["player"]
		if l["gain"] <= 0.0 and not l["on"]:
			p.queue_free()
			layers.erase(k)
		else:
			p.volume_db = l["db"] + linear_to_db(maxf(sqrt(l["gain"]), 0.0001))   # equal power
	for k: String in spot_wait:
		spot_wait[k] -= delta
		if spot_wait[k] <= 0.0:
			var gap: Vector2 = spot_gaps[k]
			spot_wait[k] = randf_range(gap.x, gap.y)
			var off := Vector2(randf_range(-1.0, 1.0) * SPOT_REACH.x, randf_range(-1.0, 1.0) * SPOT_REACH.y)
			play_2d(k, listener() + off, randf_range(-6.0, 0.0))
	var main := get_parent()
	if main != null and main.has_method("grid_to_screen"):
		for l: Dictionary in loops:
			var p: AudioStreamPlayer2D = l["player"]
			var d := Vector2((l["tile"] as Vector2i) - (main.player as Vector2i)).length()
			p.position = main.grid_to_screen(Vector2(l["tile"]))
			p.volume_db = l["db"] + CENTRE_DB - 18.0 * clampf((d - NEAR) / (FAR - NEAR), 0.0, 1.0)
	for e: Dictionary in emitters:
		e["wait"] -= delta
		if e["wait"] <= 0.0:
			e["wait"] = randf_range(float(e["every"][0]), float(e["every"][1]))
			if not (night and e.get("day_only", false)):
				emit(e)


# A "loop" spot: its own player, started at a random point of the loop (the hero walks in on a
# tune already playing); _process sets its volume by distance, like emit(), and its position.
func start_loop(e: Dictionary) -> void:
	var stream := loop_stream(e["id"])
	if stream == null:
		return
	var p := AudioStreamPlayer2D.new()
	p.attenuation = 0.0
	p.max_distance = 4000.0
	p.stream = stream
	p.volume_db = -80.0
	add_child(p)
	p.play(randf() * stream.get_length())
	played[e["id"]] = int(played.get(e["id"], 0)) + 1
	loops.append({"player": p, "tile": e["tile"], "db": float(Data.SOUNDS[e["id"]]["db"])})


# A fixed emitter: full volume within NEAR tiles of the hero, -18 dB at FAR, silent beyond.
func emit(e: Dictionary) -> void:
	var main := get_parent()
	if main == null or not main.has_method("grid_to_screen"):
		return
	var d := Vector2((e["tile"] as Vector2i) - (main.player as Vector2i)).length()
	if d > FAR:
		return
	var db := 0.0 if d <= NEAR else -18.0 * (d - NEAR) / (FAR - NEAR)
	play_2d(e["id"], main.grid_to_screen(Vector2(e["tile"])), db)


# Dev menu: plays an id's next variant and returns its file name. A bed loops until stop_preview.
func preview(id: String) -> String:
	var files: Array = Data.SOUNDS[id]["files"]
	var i: int = int(preview_next.get(id, 0)) % files.size()
	preview_next[id] = i + 1
	var bed: bool = Data.SOUNDS[id].get("loop", false)
	preview_player.stream = loop_stream(id, i) if bed else load_stream(files[i])
	preview_player.volume_db = float(Data.SOUNDS[id]["db"]) + (BED_DB if bed else 0.0)
	preview_player.play()
	return files[i]


func stop_preview() -> void:
	preview_player.stop()
