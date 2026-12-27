extends Node
# Plays the browser build by itself (play.js puts this in a copy of it as an autoload, zz_bot.gd; the published build never holds it):
# walks the province for some four minutes of the game's time, then goes down every floor and into both chambers, fighting. A line a
# stop with what is in memory, "WEBBOT DONE" at the end; play.js judges them.
const LEGS: Array[Vector2i] = [Vector2i(158, 181), Vector2i(200, 176), Vector2i(175, 120), Vector2i(148, 64), Vector2i(60, 42), Vector2i(60, 120), Vector2i(121, 200)]
const FLOORS: Array[String] = ["warrens", "warrens_2", "warrens_3", "warrens_den", "hollow", "hollow_2", "hollow_3", "hollow_4", "hollow_chamber", "inn", "saltmere"]
const FIGHT := 6.0        # game seconds on a floor
const FAST := 3.0         # the walk's speed
const LEG_TIME := 60.0    # game seconds before a leg is given up (a wall, a foe)
var g
var began := false
var leg := 0
var stop := -1
var lost := 0             # walks that ended in a door: begun again, three at most
var t := 0.0              # game seconds in this leg or on this floor
var beat := 0.0
var shown := 0            # frames still to draw: the picture is drawn at each stop only, or this would take ten times as long


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS      # the start screen pauses the game


func say(what: String) -> void:
	print("WEBBOT %s | %s %s | textures %d MB | sheets %d | things %d | hud %s" % [what, g.map_id, g.player,
		Performance.get_monitor(Performance.RENDER_TEXTURE_MEM_USED) / 1048576, g.tex_cache.size(),
		Performance.get_monitor(Performance.OBJECT_COUNT), g.hud.is_visible_in_tree()])
	RenderingServer.render_loop_enabled = true
	shown = 4


func near(to: Vector2i, far := 20) -> Vector2i:
	for r in far:
		for dy in range(-r, r + 1):
			for dx in range(-r, r + 1):
				var q := to + Vector2i(dx, dy)
				if maxi(absi(dx), absi(dy)) == r and g.tile_free(q) and g.way_between(q, g.player):
					return q
	return g.player


func _process(delta: float) -> void:
	g = get_tree().current_scene
	if g == null or g.get("hud") == null or (began and get_tree().paused):
		return
	if not began:
		for c in g.get_children():
			if c is CanvasLayer and c.layer == 30 and c.get_child_count() > 0:
				seed(7)
				began = true
				c.get_child(0).begin()
		return
	if g.behind_start:
		return
	if shown > 0:
		shown -= 1
		if shown == 0:
			RenderingServer.render_loop_enabled = false
	t += delta
	g.hero_hp = g.max_hp()
	if leg < LEGS.size():
		Engine.time_scale = FAST
		g.attack_target = null
		if g.map_id != "saltmere":
			lost += 1
			print("WEBBOT %s: the walk left Saltmere for %s" % ["LOST" if lost == 3 else "begins again", g.map_id])
			leg = LEGS.size() if lost == 3 else 0
			t = 0.0
			if lost < 3:
				g.load_map("saltmere", "S")
			return
		if t > LEG_TIME or g.cheb(LEGS[leg] - g.player) <= 6:
			say("walk %d of %d" % [leg + 1, LEGS.size()])
			leg += 1
			t = 0.0
		elif not g.moving or g.target == g.player:
			g.target = near(LEGS[leg])
		return
	if stop < 0 or t > FIGHT:
		Engine.time_scale = 1.0
		if stop >= 0:
			say("fought")
		stop += 1
		t = 0.0
		if stop == FLOORS.size():
			g.inv.save()
			print("WEBBOT DONE")
			set_process(false)
			return
		if stop == 0:
			g.inv.level = 20
			g.skills.learn_all()
			g.inv.changed.emit()
		g.load_map(FLOORS[stop], "S")
		return
	beat -= delta
	if beat > 0.0 or g.hero_dead:
		return
	beat = 0.3
	g.hero_mp = g.max_mp()
	var foe = null
	for m: Dictionary in g.monsters:
		if m["alive"] and (foe == null or g.cheb(m["pos"] - g.player) < g.cheb(foe["pos"] - g.player)):
			foe = m
	if foe != null:
		g.attack_target = foe
	var known: Array = g.skills.learned
	if not known.is_empty():
		g.use_ability(str(known[randi() % known.size()]))
