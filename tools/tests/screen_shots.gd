# The Lookout's screens (owner request, 2026-12-25; not in run_all.sh): whole game screens in a 20:9 window, HUD and all, for
# tools/screen_check.py and its agent (.claude/agents/lookout.md). Each scene is taken three times with the game held still: as it is
# (<id>.png), without the HUD (<id>_bare.png) and without the hero too (<id>_gone.png); <id>.json says where things are.
#   SCENES="plaza_day,boss" SHOT_DIR=<dir> xvfb-run -a -s "-screen 0 1600x720x24" <godot> --resolution 1600x720 \
#     --rendering-driver opengl3 --path . -s tools/tests/screen_shots.gd
extends SceneTree
const Builds := preload("res://data/builds.gd")
# id -> [map, tile (S: its start), time of day, foes round him, build]
const SCENES := {
	"plaza_day": ["saltmere", "S", 0.5, [], "reaper"],
	"plaza_night": ["saltmere", "S", 0.0, [], "reaper"],
	"moor": ["saltmere", Vector2i(92, 50), 0.5, ["fox", "fox", "bramble"], "sniper"],
	"moor_night": ["saltmere", Vector2i(110, 37), 0.0, ["skeleton", "skeleton"], "blight"],
	"coast": ["saltmere", Vector2i(94, 241), 0.5, [], "blight"],
	"bridge": ["saltmere", Vector2i(164, 166), 0.7, [], "reaper"],
	"inn": ["inn", "S", 0.5, [], "blight"],
	"warrens": ["warrens", "", 0.5, ["gnawer", "gnawer", "cinder_gnawer"], "reaper"],
	"crypts": ["hollow_3", "", 0.5, ["crawler", "crawler", "grubber"], "pyre"],
	"den": ["warrens_den", "boss", 0.5, [], "reaper"],
	"boss": ["hollow_chamber", "boss", 0.5, [], "sniper"],
	# T201: with the Tarred Gull's three: where they wait, on the run, in a fight, at Vael
	"party_wait": ["warrens", "S", 0.5, [], "reaper"],
	"party_run": ["warrens_2", "", 0.5, [], "reaper"],
	"party_fight": ["warrens", "", 0.5, ["gnawer", "gnawer", "cinder_gnawer", "gnawer", "gnawer"], "reaper"],
	"party_boss": ["hollow_chamber", "boss", 0.5, [], "blight"],
	# T204: the same fight with one of them dead and half way back, the seconds in place of a bar and their words in the chat
	"party_back": ["warrens", "", 0.5, ["gnawer", "gnawer", "cinder_gnawer", "gnawer", "gnawer"], "reaper"],
}
var g
var ids: Array = []
var t := 0.0
var stage := -1
var shot: Image


func _initialize() -> void:
	var pick := OS.get_environment("SCENES")
	ids = Array(pick.split(",", false)) if pick != "" else SCENES.keys()
	g = load("res://main.tscn").instantiate()
	root.add_child(g)
	g.daynight.paused = true


func open_spot(s: Vector2i, least: int, clear: int) -> Vector2i:      # the nearest tile to s, least or more away, with clear tiles of open floor round it
	for r in range(least, 60):
		for y in range(maxi(4, s.y - r), mini(g.map_h - 4, s.y + r)):
			for x in range(maxi(4, s.x - r), mini(g.map_w - 4, s.x + r)):
				var p := Vector2i(x, y)
				if g.cheb(p - s) != r:
					continue
				var ok := true
				for j in range(-clear, clear + 1):
					for i in range(-clear, clear + 1):
						ok = ok and not g.is_solid(p + Vector2i(i, j))
				if ok:
					return p
	return s


func stage_scene(id: String) -> void:
	var sc: Array = SCENES[id]
	seed(5)
	g.daynight.time = sc[2]
	g.title_label.visible = false      # the version line and the Dev button are the test build's own
	for b in g.find_children("*", "Button", true, false):
		if b.text == "Dev":
			b.modulate.a = 0.0
			b.set_meta("dev", true)
	g.inv.party = {"to": (sc[0] as String).get_slice("_", 0) if id.begins_with("party") else "", "done": false}
	g.load_map(sc[0], "S")
	Builds.apply(g, sc[4], 8)
	g.god_mode = true
	if not (sc[1] is String and sc[1] == "S"):
		var p: Vector2i
		var boss: Dictionary = {}
		for m: Dictionary in g.monsters:
			if sc[1] is String and sc[1] == "boss" and (boss.is_empty() or m["maxhp"] > boss["maxhp"]):
				boss = m
		if not boss.is_empty():
			p = open_spot(boss["pos"], 2, 1)
			boss["engaged"] = true
			g.attack_target = boss
		elif sc[1] is Vector2i:
			p = open_spot(sc[1], 0, 1)
		else:
			p = open_spot(g.markers.get("S", g.markers.get("<", Vector2i(g.map_w / 2, g.map_h / 2))), 8, 3)
		g.player = p
		g.draw_grid = Vector2(p)
		g.target = p
		if id.begins_with("party"):      # beside him, not at the stair he was put down by
			g.party.leave()
			for n: Dictionary in g.npcs.duplicate():
				if n["kind"] == "mate":
					g.folk.remove_npc(n)
			g.party.here.clear()      # (those who come with this class)
			g.party.arrive()
			g.party.hello_t = 0.0
	if id == "party_run":
		for m: Dictionary in g.monsters:      # nobody in the way
			m["alive"] = false
			m["corpse_t"] = 0.0
			m["respawn_t"] = 1.0e9
			m["remove"] = true
		for p: Dictionary in g.portals:
			if p.get("stair", false) and p.get("down", true):
				g.target = p["tile"]
	g.facing = "135"
	var ring := [Vector2i(1, 0), Vector2i(0, 1), Vector2i(-1, 0), Vector2i(1, 1), Vector2i(2, -1)]
	var k := 0
	for f: String in sc[3]:
		var at: Vector2i = g.player + ring[k] * (2 if f == "hollow_mother" else 1)
		var m: Dictionary = g.spawn_monster(f, at)
		m["spr"].visible = true
		m["dev"] = true
		m["engaged"] = true
		m["maxhp"] = 900
		m["hp"] = 700 - 90 * k
		m["cast_cd"] = 1.0e9
		if k == 0:
			g.attack_target = m
		k += 1
	g.world.update_sectors(true)
	if id == "party_back":
		g.crew.hurt(g.npcs.filter(func(n: Dictionary) -> bool: return n["kind"] == "mate")[1], 1000000)
		for i in 300:
			g.run_back.tick(0.1)
		for f: Dictionary in g.party.fallen:      # (the body has gone by then)
			f["t"] = 99.0


func texts(n: Node, out: Array) -> void:     # every label and button now on the screen: [text, letters' px, rect]
	if n is CanvasItem and (n.has_meta("dev") or not (n as CanvasItem).is_visible_in_tree()):
		return
	if (n is Label or n is Button or n is RichTextLabel) and str(n.get("text")).strip_edges() != "":
		var c := n as Control
		out.append(["text", str(n.get("text")).left(24), c.get_theme_font_size("font_size"), c.get_global_rect().size.x, c.get_global_rect().size.y])
	if n is BaseButton and (n as Control).mouse_filter != Control.MOUSE_FILTER_IGNORE:
		var r := (n as Control).get_global_rect()
		out.append(["button", (str(n.text) if n is Button and n.text != "" else str(n.name)).left(24), 0, r.size.x, r.size.y])
	for c in n.get_children():
		texts(c, out)


func _process(delta: float) -> bool:
	t += delta
	var dir := OS.get_environment("SHOT_DIR")
	match stage:
		-1:
			if t > 0.6:
				stage_scene(ids[0])
				t = 0.0
				stage = 0
		0:
			g.banner_queue.clear()      # the place's name has gone by
			g.banner_t = 0.0
			g.banner.text = ""
			if t > 2.2:      # the light, the crowd and a blow or two under way
				paused = true
				stage = 1
				t = 0.0
		1, 2, 3:
			if t < 0.25:
				return false
			t = 0.0
			var id: String = ids[0]
			root.get_texture().get_image().save_png(dir.path_join(id + ["", "", "_bare", "_gone"][stage] + ".png"))
			if stage == 1:
				var ui: Array = []
				for c in g.get_children():
					if c is CanvasLayer and c.layer > 1 and c.visible:
						texts(c, ui)
						c.set_meta("lookout", true)
						c.visible = false
				var o := FileAccess.open(dir.path_join(id + ".json"), FileAccess.WRITE)
				o.store_string(JSON.stringify({"id": id, "map": g.map_id, "hero": [g.hero.get_global_transform_with_canvas().origin.x, g.hero.get_global_transform_with_canvas().origin.y],
					"view": [root.get_visible_rect().size.x, root.get_visible_rect().size.y], "window": [root.size.x, root.size.y], "ui": ui}))
				o.close()
			elif stage == 2:
				g.hero.visible = false
				g.hero_weapon.visible = false
				g.hero_helm.visible = false
				if g.painter.hero_rim != null:      # (the game is held: nothing else hides it)
					g.painter.hero_rim.visible = false
			else:
				print("saved ", id, " at ", g.player)
				g.hero.visible = true
				for c in g.get_children():
					if c.has_meta("lookout"):
						c.visible = true
						c.remove_meta("lookout")
				paused = false
				ids.pop_front()
				if ids.is_empty():
					print("PASS screen_shots")
					return true
				stage_scene(ids[0])
				stage = 0
				return false
			stage += 1
	return false
