extends RefCounted
# T129c: the barracks' yard is shut to the hero until the guard's captain gives leave, which comes with the end of
# Warden Hale's chain (the Warrens cleared). The map's "yard" (data/maps.gd) names its gate, the ground inside, where
# a hero turned back stands, and where the captain and the gate's sentry are. Only the hero is kept out: the patrol
# and everyone else walk the gate as before.

const LINE := "No one passes without the Captain's leave."
const CHAIN := "hale"       # leave comes with this chain's end
const SAY_GAP := 4.0        # s before the sentry says it again
const HEAR := 2             # tiles from the gate's outside at which the sentry speaks

var game
var yard: Dictionary = {}
var barred: Array[Vector2i] = []   # the gate's tiles made solid for the hero's own pathing, unmade after
var bar_map: AStarGrid2D
var turned := false                # sent to the gate, the line not yet said
var said_at := -1.0e9


func _init(g) -> void:
	game = g


func on_load() -> void:
	yard = game.map_def.get("yard", {})
	barred.clear()
	turned = false
	said_at = -1.0e9


func shut() -> bool:
	return not yard.is_empty() and not game.quests.all_done(CHAIN) and not (yard["rect"] as Rect2i).has_point(game.player)


# A tile the hero may not be put on (a rush, a blink, a salt, a pool) or walk to.
func keeps_out(t: Vector2i) -> bool:
	return shut() and ((yard["rect"] as Rect2i).has_point(t) or (yard["gate"] as Array).has(t))


# main.decide_hero_action: the gate is a wall while the hero looks for his way.
func bar(on: bool) -> void:
	if on:
		if not shut():
			return
		bar_map = game.astar
		for t: Vector2i in yard["gate"]:
			if not game.astar.is_point_solid(t):
				game.astar.set_point_solid(t, true)
				barred.append(t)
	else:
		if bar_map == game.astar:     # (a portal taken in between has made a new one)
			for t in barred:
				game.astar.set_point_solid(t, false)
		barred.clear()


# A walk, a talk or a strike that would end inside goes to the gate instead, where the sentry says why.
func turn_back() -> void:
	if not shut():
		turned = false
		return
	var step: Vector2i = yard["step"]
	if keeps_out(game.target):
		game.halt_hero_at_gate()
		game.target = step
		turned = true
	if not turned:
		return
	if game.target != step and game.target != game.player:
		turned = false           # he was sent elsewhere
	elif game.cheb(game.player - step) <= HEAR:
		turned = false
		game.target = game.player
		say()


func say() -> void:
	var now := Time.get_ticks_msec() / 1000.0
	if now - said_at < SAY_GAP or game.chat_ui == null:
		return
	said_at = now
	for n: Dictionary in game.npcs:
		if n["kind"] == "sentry" and n["pos"] == yard["sentry"]:
			var d: Vector2i = game.player - (n["pos"] as Vector2i)
			n["face"] = game.dir_name(d.sign())
			game.chat_ui.say(n["name"], LINE, game.NPC_TYPES["sentry"]["col"], n["spr"])
			return
