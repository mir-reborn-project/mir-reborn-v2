# T209: Vael moving, for the owner (not in run_all.sh; it checks nothing): short scenes of her fight in her chamber, 30 pictures a second.
#   SEG=claw|slam|cold|flood|pair|rage|death FILM_DIR=<dir> xvfb-run -a -s "-screen 0 1280x720x24" godot --fixed-fps 60 --rendering-driver opengl3 \
#     --resolution 1280x720 --path . -s tools/tests/t209_film.gd        one scene a process; ffmpeg joins them
extends SceneTree
const Builds := preload("res://data/builds.gd")
const LONG := {"claw": 6.0, "slam": 3.6, "cold": 3.6, "flood": 8.0, "pair": 7.0, "rage": 4.5, "death": 3.6}
var g
var m: Dictionary
var t := 0.0
var n := 0
var seg := OS.get_environment("SEG")
var acted := {}


func _initialize() -> void:
	g = load("res://main.tscn").instantiate()
	root.add_child(g)


func once(at: float, what: String) -> bool:
	if t < at or acted.has(what):
		return false
	acted[what] = true
	return true


func _process(delta: float) -> bool:
	t += delta
	if m.is_empty():
		if t < 1.0:
			return false
		seed(5)
		Builds.apply(g, "reaper", 13)
		g.god_mode = true
		g.load_map("hollow_chamber", "S")
		for o: Dictionary in g.monsters:
			(o["spr"] as Node).queue_free()
		g.monsters.clear()
		g.player = Vector2i(8, 10); g.draw_grid = Vector2(g.player); g.target = g.player
		m = g.spawn_monster("hollow_mother", g.player + (Vector2i(3, -3) if seg == "claw" else Vector2i(1, -1) if seg != "death" else Vector2i(1, 0)), false, false, false, 0.0)
		m["face"] = "270" if seg != "death" else "225"
		m["stun_t"] = 3.6
		t = -3.5          # the map's name goes, the light comes
		return false
	g.camera.zoom = Vector2.ONE
	g.hud.visible = false
	if once(0.0, "begin"):
		m["stun_t"] = 0.0
		m["engaged"] = true
		m["cast_cd"] = 99.0
		m["called_cubs"] = seg not in ["flood", "pair"]
		m["wave"] = 1 if seg == "pair" else 0
		if seg != "death":
			g.attack_target = m
	if seg == "slam" and once(0.3, "cast"):
		m["next_cast"] = "slam"
		m["cast_cd"] = 0.0
	if seg == "cold" and once(0.3, "cast"):
		m["next_cast"] = "firefall"
		m["cast_cd"] = 0.0
	if seg in ["flood", "pair"]:
		if once(0.4, "calls"):
			m["hp"] = int(float(m["maxhp"]) * (0.8 if seg == "flood" else 0.6))
		var foe = null          # whoever of them stands nearest him, then the next
		for o: Dictionary in g.monsters:
			if o["alive"] and o["summoned"] and (foe == null or (o["pos"] - g.player).length() < (foe["pos"] - g.player).length()):
				foe = o
		if foe != null and (g.attack_target == null or not g.attack_target["alive"] or g.attack_target["boss"]):
			g.attack_target = foe
	if seg == "rage" and once(0.6, "rage"):
		m["hp"] = int(float(m["maxhp"]) * 0.24)
	if seg == "death" and once(0.6, "dies"):
		g.mobs.kill_monster(m, false)
	n += 1
	RenderingServer.render_loop_enabled = n % 2 == 1 or t < 0.0 and t > -0.2     # needs --fixed-fps: only the pictures kept are drawn
	if t >= 0.0 and n % 2 == 0:
		DirAccess.make_dir_recursive_absolute(OS.get_environment("FILM_DIR").path_join(seg))
		root.get_texture().get_image().save_jpg(OS.get_environment("FILM_DIR").path_join(seg).path_join("%04d.jpg" % (n / 2)), 0.92)
	if t > float(LONG[seg]):
		print("PASS t209_film ", seg)
		return true
	return false
