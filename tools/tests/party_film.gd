# The party's films (T202; not in run_all.sh): a pack in the Warrens, Old Ember and Vael, each fought by the four as it goes (a plain bot plays the
# hero: he strikes, uses what he has, and walks off a marked tile), whole screens, HUD and all, 15 a second; what each did and when in <id>.json.
#   FILMS=ember FILM_DIR=<dir> xvfb-run -a -s "-screen 0 1600x720x24" <godot> --rendering-driver opengl3 --resolution 1600x720 \
#     --path . --fixed-fps 60 -s tools/tests/party_film.gd
# One film a run, so that several can run beside each other. tools/party_strips.py cuts the strips the Swordmaster is given.
extends SceneTree
const Builds := preload("res://data/builds.gd")
const EACH := 4            # frames of the game to one picture
# id -> [map, build, his level, seconds, foes (for a pack)]
const FILMS := {
	"pack": ["warrens", "reaper", 6, 17.0, ["gnawer", "gnawer", "cinder_gnawer", "gnawer", "cinder_gnawer", "gnawer", "gnawer"]],
	"ember": ["warrens_den", "reaper", 8, 34.0, []],
	"vael": ["hollow_chamber", "blight", 13, 34.0, []],
}
var g
var id := OS.get_environment("FILMS")
var dir := OS.get_environment("FILM_DIR")
var n := 0
var warm := 0.0
var foe: Dictionary = {}
var events: Array = []
var used := {}
var cast = null
var over := -1             # the frame the last foe died in
var draws := DisplayServer.get_name() != "headless"


func _initialize() -> void:
	if not FILMS.has(id):
		id = "ember"
	DirAccess.make_dir_recursive_absolute(dir.path_join(id))
	seed(int(OS.get_environment("SEED")) if OS.has_environment("SEED") else 4)
	g = load("res://main.tscn").instantiate()
	root.add_child(g)
	g.daynight.paused = true


func begin() -> void:
	var f: Array = FILMS[id]
	g.title_label.visible = false
	for b in g.find_children("*", "Button", true, false):
		if b.text == "Dev":
			b.modulate.a = 0.0
	Builds.apply(g, f[1], f[2])
	g.inv.party = {"to": (f[0] as String).get_slice("_", 0), "done": false, "levels": {}}
	if id == "pack":
		g.load_map(f[0], "S")
	else:
		g.load_map(f[0], "u")
	g.hero_hp = g.max_hp()


func find_boss() -> void:
	for m: Dictionary in g.monsters:
		if m["boss"] and id != "pack":
			foe = m
	if foe.is_empty() and id != "pack":
		print("FAIL party_film: no boss on ", g.map_id, " ", g.monsters.map(func(m): return m["type"]))
		quit(1)


func place() -> void:      # near the fight, the four together
	var at: Vector2i = g.player
	if foe.is_empty():
		at = _wide(g.player, 8, 3)
	else:
		at = _wide(foe["pos"], 6, 1)
	g.halt_hero()
	g.player = at
	g.draw_grid = Vector2(at)
	g.stand_here()
	var spots: Array = g.party.near(at, 1, 3)
	for x: Dictionary in g.npcs:
		if x["kind"] == "mate":
			x["pos"] = spots.pop_front()
			x["draw"] = Vector2(x["pos"])
			x["path"] = []
			x["wait_t"] = 0.0
	g.party.hello_t = 0.0


func _wide(s: Vector2i, least: int, clear: int) -> Vector2i:
	for r in range(least, 60):
		for y in range(maxi(4, s.y - r), mini(g.map_h - 4, s.y + r)):
			for x in range(maxi(4, s.x - r), mini(g.map_w - 4, s.x + r)):
				var p := Vector2i(x, y)
				if g.cheb(p - s) == r and g.astar.get_id_path(s, p).size() in range(2, 3 * r):
					var ok := true
					for j in range(-clear, clear + 1):
						for i in range(-clear, clear + 1):
							ok = ok and not g.is_solid(p + Vector2i(i, j))
					if ok:
						return p
	return s


func start() -> void:
	if id == "pack":
		var ring: Array = g.party.near(g.player, 7, 14)
		var k := 0
		for t: String in FILMS[id][4]:
			var m: Dictionary = g.spawn_monster(t, ring[k * 2], false, false, false, 0.0)
			m["engaged"] = true
			m["maxhp"] = 150
			m["hp"] = 150
			k += 1
		g.hero_hp = int(g.max_hp() * 0.45)      # he comes to it hurt: the Saltbinder's first care
	else:
		foe["engaged"] = true
		foe["maxhp"] = maxi(foe["maxhp"], 2600)      # (long enough for a slam, the embers and the rest of it)
		foe["hp"] = foe["maxhp"]
		foe["cast_cd"] = 4.5


# What a player would do with one thumb.
func play() -> void:
	if g.hero_dead or n % 6 != 0:
		return
	var c = foe["cast"] if not foe.is_empty() and foe["alive"] else null
	if c != null and g.player in c["tiles"]:
		if n % 12 == 0 and float(c["t"]) < 1.1:
			for t: Vector2i in g.party.near(g.player, 1, 60):
				if not t in c["tiles"]:
					g.attacking = false
					g.attack_target = null
					g.target = t
					return
		return
	if c != null and c["kind"] == "slam":
		return
	if g.attack_target == null or not g.attack_target["alive"]:
		var best = null
		for m: Dictionary in g.monsters:
			if m["alive"] and m["engaged"] and not m["dummy"] and (best == null or g.cheb(m["pos"] - g.player) < g.cheb(best["pos"] - g.player)):
				best = m
		g.attack_target = best
	elif n % 90 == 0:
		for a: String in Builds.BUILDS[FILMS[id][1]]["prio"]:
			if g.skills.knows(a) and g.abilities.can_use(a) and g.hero_mp >= g.abilities.mana_cost(a) and g.use_ability(a):
				events.append([n, "hero", a])
				break


func _process(delta: float) -> bool:
	warm += delta
	if n == 0:
		if warm < 0.5:
			return false
		begin()
		n = 1
		return false
	n += 1
	if n < 90:      # the land there settles, their sheets load
		if n == 40:
			find_boss()
			if foe.is_empty() and id != "pack":
				return false
			place()
		if n == 89:
			start()
		g.banner_queue.clear()
		g.banner_t = 0.0
		g.banner.text = ""
		return false
	play()
	for a: String in g.party.fight.used:
		if int(g.party.fight.used[a]) > int(used.get(a, 0)):
			used[a] = g.party.fight.used[a]
			for x: Dictionary in g.npcs:
				if x["kind"] == "mate" and x["busy"] and float(x["anim_t"]) < 0.03 and a in load("res://data/party.gd").DOES[x["mate"]]:
					events.append([n, x["mate"], a, _on(x["draw"]), _on(foe["draw"] if not foe.is_empty() else Vector2(g.player))])
	if not foe.is_empty():
		if foe["cast"] != null and cast == null:
			events.append([n, "boss", foe["cast"]["kind"], _on(foe["draw"]), _on(Vector2(foe["cast"]["tiles"][foe["cast"]["tiles"].size() / 2]))])
		if foe["cast"] == null and cast != null:
			events.append([n, "boss", "lands"])
		cast = foe["cast"]
	if draws and n % EACH == 1:
		root.get_texture().get_image().save_jpg(dir.path_join(id).path_join("%04d.jpg" % n), 0.92)
	if draws:
		RenderingServer.render_loop_enabled = n % EACH == 0      # only what is kept is drawn (needs --fixed-fps)
	if over < 0 and not g.monsters.any(func(m): return m["alive"] and m["engaged"] and not m["dummy"]):
		over = n
	if n > 90 + int(float(FILMS[id][3]) * 60.0) or (over > 0 and n > over + 200):
		var o := FileAccess.open(dir.path_join(id + ".json"), FileAccess.WRITE)
		o.store_string(JSON.stringify({"each": EACH, "events": events, "frames": n, "over": over, "used": used}))
		o.close()
		print("PASS party_film %s: %d frames, over at %d, used %s, hero %d of %d, up %d" % [id, n, over, used, g.hero_hp, g.max_hp(), g.run_back.standing().size()])
		quit()
	return false


func _on(tile: Vector2) -> Array:      # where that is on the screen
	var p: Vector2 = g.get_canvas_transform() * g.grid_to_screen(tile)
	return [roundi(p.x), roundi(p.y)]
