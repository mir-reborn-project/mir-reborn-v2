# T160: the power trails, mid-walk (not in run_all.sh; needs xvfb-run). One class a run, so three can run at once:
#   SHOT_DIR=<dir> TRAIL=ashcaller xvfb-run -a -s "-screen 0 1920x1080x24" godot --rendering-driver opengl3 --resolution 1920x1080 --fixed-fps 30 --path . -s tools/tests/t160_shots.gd
# TRAIL sellsword/ashcaller/saltbinder; PLACE warrens (the cavern) or street (Saltmere's market at night); each
# way (WAYS: right, down, up) saves t160_<class>_<place>_<way>_<0-3>.png, the hero in the middle.
extends SceneTree
const TOWN := preload("res://data/maps.gd").TOWN
const ABILITY := {"sellsword": "cleave", "ashcaller": "firebolt", "saltbinder": "salt_charm"}
const WAYS := {"right": Vector2i(1, -1), "down": Vector2i(1, 0), "up": Vector2i(-1, 0)}
const WALK := 7
var g
var t := 0.0
var who := "ashcaller"
var place := "warrens"
var ways: Array = []
var phase := 0
var shot := 0
var start := Vector2i.ZERO


func env(k: String, d: String) -> String:
	return OS.get_environment(k) if OS.get_environment(k) != "" else d


func _initialize() -> void:
	who = env("TRAIL", who)
	place = env("PLACE", place)
	ways = Array(env("WAYS", "down,right").split(","))
	g = load("res://main.tscn").instantiate()
	root.add_child(g)


func clear_run(mid: Vector2i, step: Vector2i) -> Vector2i:   # the start nearest mid of WALK + 2 free tiles in a line, room round it
	for r in 40:
		for y in range(-r, r + 1):
			for x in range(-r, r + 1):
				if maxi(absi(x), absi(y)) != r:
					continue
				var a := mid + Vector2i(x, y)
				var ok := true
				for k in range(0, WALK + 2):
					for side: Vector2i in [Vector2i.ZERO, Vector2i(1, 0)]:
						ok = ok and g.tile_free(a + step * k + side)
				if ok:
					return a
	return mid


func _process(delta: float) -> bool:
	t += delta
	if t < 0.3:
		return false
	if phase == 0:
		g.god_mode = true
		g.hud.visible = false
		g.banner.modulate.a = 0.0
		g.inv.hero_class = who
		g.talents.ranks.clear()
		g.skills.forget()
		g.skills.teach([ABILITY[who]])
		g.skills.mark(ABILITY[who])
		g.refresh_hero_look()
		if place == "warrens":
			g.load_map("warrens", "S")
		else:
			g.daynight.paused = true
			g.daynight.time = 0.0
		phase = 1
		t = 0.0
		return false
	if phase == 1:
		if ways.is_empty():
			print("PASS t160_shots")
			return true
		for m: Dictionary in g.monsters:
			if m["alive"]:
				g.mobs.kill_monster(m, false)
		g.ground_items.clear()
		var step: Vector2i = WAYS[ways[0]]
		start = clear_run(Vector2i(20, 14) if place == "warrens" else Vector2i(30, 57) + TOWN, step)
		g.halt_hero()
		g.fx.clear_trail()
		g.player = start
		g.draw_grid = Vector2(start)
		g.target = start + step * (WALK + 1)
		g.moving = false
		g.world.update_sectors(true)
		g.abilities.power = 5
		g.abilities.power_idle = 0.0
		phase = 2
		t = 0.0
		return false
	g.abilities.power = 5
	g.abilities.power_idle = 0.0
	var gone: float = maxf(absf(g.draw_grid.x - start.x), absf(g.draw_grid.y - start.y))
	if gone >= WALK - 2 + shot * 0.6 or t > 5.0:   # four moments, about a tenth of a second apart
		root.get_texture().get_image().save_png(env("SHOT_DIR", "/tmp").path_join("t160_%s_%s_%s_%d.png" % [who, place, ways[0], shot]))
		shot += 1
		if shot < 4 and t <= 5.0:
			return false
		shot = 0
		print("%s %s: %d laid, %d prints, %d arcs, from %s" % [who, ways[0], g.fx.trail_laid, g.fx.prints.size(), g.fx.arcs.size(), start])
		ways.pop_front()
		phase = 1
	return false
