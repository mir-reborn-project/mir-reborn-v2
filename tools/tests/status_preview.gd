extends SceneTree
# T127's draft shots (not in run_all.sh; needs a display): the six statuses of SKILLS.md section 6 on a fox, a Bones
# and Old Ember in the Warrens' cavern (the dead are immune to poison and bleed, a boss never freezes: shown as the
# game has them), shock's arc between them, leech's motes and Hagstone's sigil on the hero; then each class's HUD
# with its four rings and the Training panel with every lesson learned (the new runes).
#   SHOT_DIR=/tmp/s xvfb-run -a -s "-screen 0 1920x1080x24" godot --path . --rendering-driver opengl3 \
#     --resolution 1920x1080 -s tools/tests/status_preview.gd
# writes st_<row>.png and st_ui_<class>.png.

const AT := Vector2i(20, 14)
const FOES := [["fox", Vector2i(-3, 1)], ["skeleton", Vector2i(-1, -1)], ["ember", Vector2i(1, -3)]]
const ROWS := ["poison", "scorch", "chill", "frozen", "shock", "bleed", "leech"]
const CLASSES := ["sellsword", "ashcaller", "saltbinder"]

var g
var t := 0.0
var next_at := 0.3
var step := -1
var made: Array = []
var pulse := 0.0


func _initialize() -> void:
	g = load("res://main.tscn").instantiate()
	root.add_child(g)


func shot(name: String, img: Image) -> void:
	img.save_png(OS.get_environment("SHOT_DIR").path_join(name + ".png"))


func screen_of(p: Vector2) -> Vector2:
	var vp: Viewport = g.get_viewport()
	return vp.get_final_transform() * (vp.get_canvas_transform() * p)


func crop(name: String, tall: bool) -> void:
	# the camera centres on the hero (AT + (1, 1)); the foes' middle is 2 tiles up both ways, 128 px up-screen
	var img: Image = root.get_texture().get_image()
	var k := img.get_width() / 1280.0
	var c := Vector2(img.get_width() / 2.0, img.get_height() / 2.0 - 128.0 * k)
	var r := Rect2i(int(c.x) - 480, int(c.y) - 330, 960, 540)
	r = r.intersection(Rect2i(0, 0, img.get_width(), img.get_height()))
	shot("st_" + name, img.get_region(r))


func place(row: String) -> void:
	if made.is_empty():   # the three foes stay for every row (killing Old Ember would open the way out, on screen)
		for m: Dictionary in g.monsters:
			if m["alive"] and g.cheb(m["pos"] - AT) < 12:
				g.mobs.kill_monster(m, false)
		g.player = AT + Vector2i(1, 1)
		g.draw_grid = Vector2(g.player)
		g.facing = "000"
		g.attack_target = null
		for f: Array in FOES:
			var m: Dictionary = g.spawn_monster(f[0], AT + f[1])
			m["spr"].visible = true
			m["hp"] = 100000
			m["maxhp"] = 100000
			m["engaged"] = false
			made.append(m)
	for c in g.fx.ground.get_children():   # the last row's stains
		if c.has_meta("stain"):
			c.queue_free()
	for m: Dictionary in made:
		m["dots"] = []
		g.stones.clear(m)
		m["stun_t"] = 99.0
		match row:
			"poison":
				for k in 3:
					g.stones.poison(m, 12.0)
			"scorch", "bleed":
				g.mobs.add_dot(m, row, 12.0, 60.0)
			"chill":
				m["chill"] = 0.4
				m["chill_t"] = 60.0
			"frozen":
				m["chill"] = 0.4
				m["chill_t"] = 60.0
				if g.stones.can_freeze(m):
					m["frozen_t"] = 60.0
		for d: Dictionary in m.get("dots", []):
			d["t"] = 60.0
	g.stones.barrier = 40.0 if row == "leech" else 0.0
	g.stones.barrier_t = 60.0 if row == "leech" else 0.0


func _process(delta: float) -> bool:
	t += delta
	if step >= 0 and step < ROWS.size() and not made.is_empty():   # the hero stays put (his last target would walk him off)
		g.player = AT + Vector2i(1, 1)
		g.draw_grid = Vector2(g.player)
		g.target = g.player
		g.hud.visible = false   # its bars would cover the foes
	if step >= 0 and step < ROWS.size() and ROWS[step] in ["shock", "leech"]:
		pulse -= delta
		if pulse <= 0.0:
			pulse = 0.1 if ROWS[step] == "shock" else 0.3   # an arc lives 0.3 s: often enough that the shot holds one
			var lift := Vector2(0, -48)
			for k in 3:
				var m: Dictionary = made[k]
				if ROWS[step] == "shock" and k < 2:
					g.fx.shock(g.fx.world(m) + lift, g.fx.world(made[k + 1]) + lift)
				elif ROWS[step] == "leech":
					m["mote_at"] = -9.0
					g.fx.motes(m)
	if t < next_at:
		return false
	if step == -1:
		g.god_mode = true
		g.load_map("warrens", "S")
		step = 0
		next_at = t + 1.2
		return false
	if step < ROWS.size():
		if not made.is_empty() and made[0].has("shot_row"):
			crop(ROWS[step], ROWS[step] == "leech")
			step += 1
			made[0].erase("shot_row")
			next_at = t + 0.05
			return false
		if step < ROWS.size():
			place(ROWS[step])
			made[0]["shot_row"] = true
			pulse = 0.0
			next_at = t + (2.0 if step == 0 else (0.4 if ROWS[step] in ["shock", "leech"] else 0.8))
		return false
	var k := step - ROWS.size()
	if k <= CLASSES.size():
		if k > 0:
			shot("st_ui_" + CLASSES[k - 1], root.get_texture().get_image())
			g.train_ui.close()
		if k < CLASSES.size():
			if k == 0:
				made.clear()
				g.hud.visible = true
				g.stones.barrier = 0.0
				g.load_map("saltmere", "S")
			g.inv.hero_class = CLASSES[k]
			g.inv.level = 15
			g.inv.gold = 999
			g.skills.forget()
			g.skills.learn_all()
			g.rebuild_ability_row()
			for n: Dictionary in g.npcs:   # beside his class's trainer (the panel closes away from one)
				if g.NPC_TYPES[n["kind"]].get("train", "") == CLASSES[k]:
					g.player = n["pos"] + Vector2i(1, 1)
					g.draw_grid = Vector2(g.player)
			g.train_ui.open("Trainer")
		step += 1
		next_at = t + 1.6
		return false
	g.skills.forget()
	print("PASS status_preview")
	quit(0)
	return false
