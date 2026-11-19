extends Control
# Mock-ups of the three UI styles the owner picks from (owner request
# 2026-11-19): the start screen (title + class select) and the in-game HUD
# (health, mana, XP, skills with the kill-stack power on the chosen one).
#   ember      aged bronze and bone, ember glow; console with two orbs
#   driftwood  carved timber, brass filigree, a parchment scroll; phone layout
#   basalt     carved stone, gold filigree; classic console with one split orb
# Not wired into the game: tools/mockups/ui_options.gd lays them over the live
# world and saves screenshots. Art: ui/<style>/ from tools/gen_ui.py; fonts in
# fonts/ (OFL). Textures and fonts load from the files directly, lossless,
# without an import.

const Classes := preload("res://data/classes.gd")
const OrbShader := preload("res://ui_orb.gdshader")
const HP_COL := Color(0.62, 0.05, 0.04)
const MP_COL := Color(0.09, 0.2, 0.75)

var g                       # main.gd: its sprite sheets draw the class figures
var figures := []           # [body Sprite2D, weapon Sprite2D, class Dictionary, dir]
var t := 0.0
static var _tex := {}
static var _font := {}


func _init(game) -> void:
	g = game
	mouse_filter = Control.MOUSE_FILTER_IGNORE


func _process(delta: float) -> void:
	t += delta
	for f: Array in figures:
		var cls: Dictionary = f[2]
		g.show_frame(f[0], cls["body"], "Idle", f[3], t, 12.0, true)
		if cls["weapon"] != "":
			g.show_frame(f[1], cls["weapon"], "Idle", f[3], t, 12.0, true)
		else:
			f[1].visible = false


# ---------------------------------------------------------------- helpers
func tex(path: String) -> Texture2D:
	if not _tex.has(path):
		var img := Image.load_from_file(ProjectSettings.globalize_path("res://" + path))
		_tex[path] = ImageTexture.create_from_image(img)
	return _tex[path]


func font(file: String, weight := 0) -> Font:
	var key := "%s:%d" % [file, weight]
	if not _font.has(key):
		var f := FontFile.new()
		f.load_dynamic_font(ProjectSettings.globalize_path("res://fonts/" + file))
		if weight > 0:
			var fv := FontVariation.new()
			fv.base_font = f
			fv.variation_opentype = {TextServerManager.get_primary_interface().name_to_tag("wght"): weight}
			_font[key] = fv
		else:
			_font[key] = f
	return _font[key]


func pic(path: String, pos: Vector2, sz := Vector2.ZERO, tint := Color.WHITE, flip := false) -> TextureRect:
	var r := TextureRect.new()
	if sz != Vector2.ZERO:
		r.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		r.stretch_mode = TextureRect.STRETCH_SCALE
		r.custom_minimum_size = sz
	r.texture = tex(path)
	r.modulate = tint
	r.flip_h = flip
	r.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(r)
	r.position = pos
	if sz != Vector2.ZERO:
		r.size = sz
	return r


# A picture scaled by k, placed by its top-left corner.
func pic_k(path: String, pos: Vector2, k: float, tint := Color.WHITE, flip := false) -> TextureRect:
	return pic(path, pos, tex(path).get_size() * k, tint, flip)


func glow(pos: Vector2, sz: Vector2, col: Color) -> TextureRect:
	var r := pic("ui/glow.png", pos - sz / 2, sz, col)
	var m := CanvasItemMaterial.new()
	m.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
	r.material = m
	return r


func label(s: String, f: Font, fs: int, col: Color, pos: Vector2, box := Vector2.ZERO,
		align := HORIZONTAL_ALIGNMENT_LEFT, outline := 0) -> Label:
	var l := Label.new()
	l.text = s
	if box != Vector2.ZERO:
		l.custom_minimum_size = box
		if box.y > fs * 1.8:
			l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	l.horizontal_alignment = align
	var short := box.y > 0 and box.y <= fs * 1.8
	l.vertical_alignment = VERTICAL_ALIGNMENT_CENTER if short or align == HORIZONTAL_ALIGNMENT_CENTER else VERTICAL_ALIGNMENT_TOP
	l.add_theme_font_override("font", f)
	l.add_theme_font_size_override("font_size", fs)
	l.add_theme_color_override("font_color", col)
	l.add_theme_constant_override("line_spacing", -2)
	if outline > 0:
		l.add_theme_color_override("font_outline_color", Color(0, 0, 0, 0.9))
		l.add_theme_constant_override("outline_size", outline)
	l.add_theme_color_override("font_shadow_color", Color(0, 0, 0, 0.75))
	l.add_theme_constant_override("shadow_offset_x", 2)
	l.add_theme_constant_override("shadow_offset_y", 2)
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(l)
	l.position = pos
	if box != Vector2.ZERO:
		l.size = box
	return l


func shade(a: float) -> void:
	var r := ColorRect.new()
	r.color = Color(0, 0, 0, a)
	r.size = Vector2(1280, 720)
	r.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(r)
	pic("ui/vignette.png", Vector2.ZERO, Vector2(1280, 720))


func figure(cls: Dictionary, feet: Vector2, sc: float, tint := Color.WHITE, dir := "180") -> void:
	var holder := Node2D.new()
	holder.position = feet
	holder.scale = Vector2(sc, sc)
	add_child(holder)
	var body := Sprite2D.new()
	body.modulate = tint
	holder.add_child(body)
	var weapon := Sprite2D.new()
	body.add_child(weapon)
	figures.append([body, weapon, cls, dir])


func orb(centre: Vector2, r: float, fill: float, col: Color, split := false, fill2 := 0.0, col2 := MP_COL) -> void:
	var o := ColorRect.new()
	o.position = centre - Vector2(r, r)
	o.size = Vector2(r, r) * 2
	o.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var m := ShaderMaterial.new()
	m.shader = OrbShader
	m.set_shader_parameter("shape", 0)
	m.set_shader_parameter("split", split)
	m.set_shader_parameter("fill", fill)
	m.set_shader_parameter("fill2", fill2)
	m.set_shader_parameter("colour", col)
	m.set_shader_parameter("colour2", col2)
	o.material = m
	add_child(o)


func tube(rect: Rect2, fill: float, col: Color) -> void:
	var o := ColorRect.new()
	o.position = rect.position
	o.size = rect.size
	o.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var m := ShaderMaterial.new()
	m.shader = OrbShader
	m.set_shader_parameter("shape", 1)
	m.set_shader_parameter("fill", fill)
	m.set_shader_parameter("colour", col)
	o.material = m
	add_child(o)


func bar(rect: Rect2, fill: float, track: Color, col: Color) -> void:
	var b := ColorRect.new()
	b.position = rect.position
	b.size = rect.size
	b.color = track
	add_child(b)
	var f := ColorRect.new()
	f.position = rect.position + Vector2(1, 1)
	f.size = Vector2((rect.size.x - 2) * fill, rect.size.y - 2)
	f.color = col
	add_child(f)


func sweep(rect: Rect2, frac: float, round_shape: bool) -> void:
	var p := TextureProgressBar.new()
	p.texture_progress = tex("ui/cd_round.png" if round_shape else "ui/cd_square.png")
	p.fill_mode = TextureProgressBar.FILL_COUNTER_CLOCKWISE
	p.nine_patch_stretch = true
	p.position = rect.position
	p.size = rect.size
	p.max_value = 1.0
	p.step = 0.001
	p.value = frac
	p.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(p)


func potion(rect: Rect2, mana: bool) -> void:
	pic("items/potion.png", rect.position, rect.size, Color(0.45, 0.6, 1.6) if mana else Color.WHITE)


class Dots extends Control:
	var n := 5
	var on := 3
	var col_on := Color.BLACK
	var col_off := Color(0, 0, 0, 0.35)
	var r := 6.5
	var gap := 20.0

	func _draw() -> void:
		for i in n:
			var c := Vector2(r + i * gap, r + 1)
			if i < on:
				draw_circle(c, r, col_on)
			else:
				draw_arc(c, r - 1.0, 0, TAU, 24, col_off, 1.8, true)


func dots(pos: Vector2, on: int, col: Color) -> void:
	var d := Dots.new()
	d.position = pos
	d.on = on
	d.col_on = col
	d.col_off = Color(col, 0.45)
	d.size = Vector2(110, 16)
	add_child(d)


# ---------------------------------------------------------------- start screens
func build_select(style: String, sel: int) -> void:
	match style:
		"ember":
			_select_ember(sel)
		"driftwood":
			_select_driftwood(sel)
		"basalt":
			_select_basalt(sel)


func _select_ember(sel: int) -> void:
	var C: Array = Classes.CLASSES
	var head := font("Cinzel-VF.ttf", 700)
	var head_r := font("Cinzel-VF.ttf", 500)
	var body := font("Alegreya-VF.ttf", 500)
	var ember := Color(1.0, 0.68, 0.32)
	shade(0.28)
	pic_k("ui/ember/logo.png", Vector2(640 - 380, -14), 760.0 / 1149.0)
	label("CHOOSE YOUR CALLING", head_r, 19, Color(0.82, 0.72, 0.6), Vector2(0, 136), Vector2(1280, 28), HORIZONTAL_ALIGNMENT_CENTER, 4)
	var xs := [330.0, 640.0, 950.0]
	for i in 3:
		var x: float = xs[i]
		var lit := i == sel
		pic("ui/glow.png", Vector2(x - 120, 436), Vector2(240, 46), Color(0, 0, 0, 0.75))
		if lit:
			glow(Vector2(x, 440), Vector2(420, 120), Color(1.0, 0.5, 0.15, 0.55))
			glow(Vector2(x, 330), Vector2(300, 330), Color(1.0, 0.45, 0.12, 0.22))
		figure(C[i], Vector2(x, 448), 2.05 if lit else 1.85, Color(1.45, 1.3, 1.15) if lit else Color(0.55, 0.52, 0.5))
		pic("ui/ember/plate_lit.png" if lit else "ui/ember/plate.png", Vector2(x - 122, 456))
		label(C[i]["name"].to_upper(), head, 21, ember if lit else Color(0.72, 0.68, 0.62),
			Vector2(x - 122, 462), Vector2(244, 56), HORIZONTAL_ALIGNMENT_CENTER, 3)
	var c: Dictionary = C[sel]
	pic("ui/ember/bar.png", Vector2(0, 520))
	label(c["name"].to_upper(), head, 32, ember, Vector2(40, 544), Vector2(560, 40), HORIZONTAL_ALIGNMENT_LEFT, 4)
	label("%s  ·  %s" % [c["role"], c["tagline"]], body, 21, Color(0.8, 0.7, 0.58), Vector2(40, 584))
	label(c["text"], body, 19, Color(0.88, 0.84, 0.78), Vector2(40, 614), Vector2(570, 96))
	var y := 548.0
	for k: String in c["bars"]:
		label(k.to_upper(), head_r, 16, Color(0.82, 0.74, 0.64), Vector2(668, y - 4), Vector2(110, 30))
		for j in 5:
			pic("ui/ember/pip_on.png" if j < int(c["bars"][k]) else "ui/ember/pip_off.png", Vector2(782 + j * 28, y - 1))
		y += 40.0
	label("KILL POWER · %s" % c["power"].to_upper(), head, 16, ember, Vector2(974, 542))
	label(c["power_text"], body, 17, Color(0.86, 0.8, 0.72), Vector2(974, 566), Vector2(280, 56))
	pic("ui/ember/button_lit.png", Vector2(964, 622))
	label("ENTER SALTMERE", head, 21, Color(1.0, 0.86, 0.66), Vector2(964, 624), Vector2(300, 86), HORIZONTAL_ALIGNMENT_CENTER, 4)


func _select_driftwood(sel: int) -> void:
	var C: Array = Classes.CLASSES
	var head := font("IMFellEnglishSC.ttf")
	var body := font("IMFellEnglish.ttf")
	var cream := Color(0.94, 0.88, 0.75)
	var ink := Color(0.15, 0.1, 0.06)
	shade(0.22)
	pic_k("ui/driftwood/logo.png", Vector2(640 - 290, -6), 580.0 / 960.0)
	for i in 3:
		var lit := i == sel
		var p := Vector2(34 if lit else 18, 132 + i * 144)
		pic("ui/driftwood/sign_lit.png" if lit else "ui/driftwood/sign.png", p)
		label(C[i]["name"], head, 32, cream if lit else Color(0.76, 0.71, 0.63), p + Vector2(6, 42), Vector2(264, 40), HORIZONTAL_ALIGNMENT_CENTER, 4)
		label(C[i]["role"], body, 19, Color(0.88, 0.8, 0.66) if lit else Color(0.68, 0.63, 0.56), p + Vector2(6, 82), Vector2(264, 30), HORIZONTAL_ALIGNMENT_CENTER, 3)
	var c: Dictionary = C[sel]
	pic("ui/glow.png", Vector2(548 - 150, 498), Vector2(300, 56), Color(0, 0, 0, 0.7))
	glow(Vector2(548, 400), Vector2(460, 460), Color(1.0, 0.62, 0.3, 0.38))
	figure(c, Vector2(548, 520), 2.6, Color(1.45, 1.32, 1.18))
	pic("ui/driftwood/page.png", Vector2(800, 106))
	var px := 856.0
	var w := 358.0
	label(c["name"], head, 42, ink, Vector2(px, 160), Vector2(w, 50), HORIZONTAL_ALIGNMENT_CENTER)
	label("%s · %s" % [c["role"], c["tagline"]], body, 20, Color(0.36, 0.22, 0.12), Vector2(px, 208), Vector2(w, 28), HORIZONTAL_ALIGNMENT_CENTER)
	var rule := ColorRect.new()
	rule.color = Color(ink, 0.55)
	rule.position = Vector2(px + 80, 244)
	rule.size = Vector2(w - 160, 2)
	add_child(rule)
	label(c["text"], body, 20, ink, Vector2(px + 4, 254), Vector2(w - 8, 130))
	var y := 394.0
	for k: String in c["bars"]:
		label(k, head, 21, ink, Vector2(px + 34, y - 8), Vector2(140, 30))
		dots(Vector2(px + 180, y), int(c["bars"][k]), Color(0.3, 0.13, 0.06))
		y += 33.0
	label("Kill power: %s" % c["power"], head, 22, Color(0.5, 0.12, 0.05), Vector2(px, 534), Vector2(w, 30), HORIZONTAL_ALIGNMENT_CENTER)
	label(c["power_text"], body, 18, ink, Vector2(px + 8, 564), Vector2(w - 16, 70))
	pic("ui/driftwood/button_lit.png", Vector2(407, 610))
	label("Begin", head, 36, cream, Vector2(407, 610), Vector2(282, 90), HORIZONTAL_ALIGNMENT_CENTER, 5)


func _select_basalt(sel: int) -> void:
	var C: Array = Classes.CLASSES
	var head := font("MarcellusSC.ttf")
	var body := font("Spectral-Medium.ttf")
	var gold := Color(0.95, 0.78, 0.45)
	var k := 0.9
	shade(0.6)
	pic_k("ui/basalt/logo.png", Vector2(640 - 320, -10), 640.0 / 1027.0)
	for i in 3:
		var lit := i == sel
		var x0 := 185.0 + i * 320.0
		var y0 := 136.0 if lit else 148.0
		pic_k("ui/basalt/card_lit.png" if lit else "ui/basalt/card.png", Vector2(x0 - 18 * k, y0 - 30 * k), k)
		var feet := Vector2(x0 + 135, y0 + 276)
		if lit:
			glow(Vector2(x0 + 135, y0 + 180), Vector2(230, 280), Color(1.0, 0.75, 0.35, 0.22))
		pic("ui/glow.png", feet - Vector2(72, 12), Vector2(144, 24), Color(0, 0, 0, 0.8))
		figure(C[i], feet, 2.1, Color(1.45, 1.32, 1.18) if lit else Color(0.5, 0.48, 0.48))
		label(C[i]["name"].to_upper(), head, 28, gold if lit else Color(0.62, 0.55, 0.42),
			Vector2(x0, y0 + 312), Vector2(270, 36), HORIZONTAL_ALIGNMENT_CENTER, 3)
		label(C[i]["role"] + " · " + C[i]["tagline"], body, 15, Color(0.8, 0.77, 0.72) if lit else Color(0.56, 0.54, 0.5),
			Vector2(x0 + 10, y0 + 348), Vector2(250, 38), HORIZONTAL_ALIGNMENT_CENTER)
	var c: Dictionary = C[sel]
	pic("ui/basalt/band.png", Vector2(135, 550))
	label(c["text"], body, 17, Color(0.88, 0.85, 0.8), Vector2(175, 556), Vector2(930, 28), HORIZONTAL_ALIGNMENT_CENTER)
	label("Kill power — %s: %s" % [c["power"], c["power_text"]], body, 16, gold, Vector2(175, 582), Vector2(930, 26), HORIZONTAL_ALIGNMENT_CENTER)
	pic("ui/basalt/button_lit.png", Vector2(640 - 162, 626))
	label("BEGIN", head, 28, gold, Vector2(640 - 162, 628), Vector2(324, 90), HORIZONTAL_ALIGNMENT_CENTER, 4)


# ---------------------------------------------------------------- HUDs
# s: {hp, hp_max, mp, mp_max, xp (0-1), level, potions, tonics, quest, chat,
#     skills: [{name, cd (0-1 left), power: bool}], power, stacks, stacks_max}
func build_hud(style: String, s: Dictionary) -> void:
	match style:
		"ember":
			_hud_ember(s)
		"driftwood":
			_hud_driftwood(s)
		"basalt":
			_hud_basalt(s)


func _hud_ember(s: Dictionary) -> void:
	var head := font("Cinzel-VF.ttf", 700)
	var body := font("Alegreya-VF.ttf", 500)
	var ember := Color(1.0, 0.68, 0.32)
	label(s["quest"], body, 21, Color(0.92, 0.88, 0.8), Vector2(16, 12), Vector2(520, 80), HORIZONTAL_ALIGNMENT_LEFT, 5)
	pic("ui/ember/console.png", Vector2(0, 600))
	bar(Rect2(178, 628, 924, 8), s["xp"], Color(0.04, 0.03, 0.03), Color(0.95, 0.55, 0.16))
	orb(Vector2(104, 616), 78, float(s["hp"]) / s["hp_max"], HP_COL)
	pic("ui/ember/orb_ring.png", Vector2(0, 466))
	orb(Vector2(1176, 616), 78, float(s["mp"]) / s["mp_max"], MP_COL)
	pic("ui/ember/orb_ring.png", Vector2(1176 - 196, 466), Vector2.ZERO, Color.WHITE, true)
	label("%d / %d" % [s["hp"], s["hp_max"]], head, 19, Color(1, 0.92, 0.88), Vector2(24, 602), Vector2(160, 30), HORIZONTAL_ALIGNMENT_CENTER, 5)
	label("%d / %d" % [s["mp"], s["mp_max"]], head, 19, Color(0.9, 0.94, 1), Vector2(1096, 602), Vector2(160, 30), HORIZONTAL_ALIGNMENT_CENTER, 5)
	label("LEVEL %d" % s["level"], head, 15, ember, Vector2(220, 584), Vector2(200, 24), HORIZONTAL_ALIGNMENT_LEFT, 4)
	for i in 2:
		var p := Vector2(196 + i * 96, 640)
		pic("ui/ember/socket.png", p, Vector2(88, 88))
		potion(Rect2(p + Vector2(14, 12), Vector2(60, 60)), i == 1)
		label("%d" % (s["potions"] if i == 0 else s["tonics"]), head, 18, Color(1, 0.95, 0.85), p + Vector2(50, 50), Vector2(30, 26), HORIZONTAL_ALIGNMENT_RIGHT, 4)
	var tabs := ["Bag", "Talents", "Quests"]
	for i in 3:
		var p := Vector2(396 + i * 98, 652)
		pic("ui/ember/tab.png", p, Vector2(98, 42))
		label(tabs[i].to_upper(), head, 13, Color(0.88, 0.8, 0.7), p, Vector2(98, 42), HORIZONTAL_ALIGNMENT_CENTER, 3)
	var skills: Array = s["skills"]
	for i in 4:
		var p := Vector2(704 + i * 92, 640)
		pic("ui/ember/socket.png", p, Vector2(88, 88))
		if i >= skills.size():
			continue
		var sk: Dictionary = skills[i]
		label(sk["name"].to_upper().replace(" ", "\n"), head, 13, Color(0.92, 0.84, 0.72), p + Vector2(6, 6), Vector2(76, 70), HORIZONTAL_ALIGNMENT_CENTER, 3)
		if sk["cd"] > 0.0:
			sweep(Rect2(p + Vector2(9, 9), Vector2(70, 70)), sk["cd"], false)
		if sk.get("power", false):
			glow(p + Vector2(44, 44), Vector2(150, 150), Color(1.0, 0.45, 0.1, 0.35))
			for j in int(s["stacks_max"]):
				pic("ui/ember/pip_on.png" if j < int(s["stacks"]) else "ui/ember/pip_off.png", p + Vector2(2 + j * 17, -26))
			label("%s %d" % [s["power"].to_upper(), s["stacks"]], head, 13, ember, p + Vector2(-22, -52), Vector2(132, 24), HORIZONTAL_ALIGNMENT_CENTER, 4)


func _hud_driftwood(s: Dictionary) -> void:
	var head := font("IMFellEnglishSC.ttf")
	var body := font("IMFellEnglish.ttf")
	var cream := Color(0.95, 0.9, 0.78)
	var amber := Color(1.0, 0.78, 0.42)
	orb(Vector2(82, 80), 53, 1.0, Color(0.035, 0.03, 0.03))
	pic("ui/driftwood/medallion.png", Vector2(8, 6))
	label(str(s["level"]), head, 46, cream, Vector2(8, 6), Vector2(148, 148), HORIZONTAL_ALIGNMENT_CENTER, 5)
	tube(Rect2(176, 31, 284, 30), float(s["hp"]) / s["hp_max"], HP_COL * 1.15)
	pic("ui/driftwood/tube.png", Vector2(150, 22))
	tube(Rect2(176, 79, 284, 30), float(s["mp"]) / s["mp_max"], MP_COL * 1.15)
	pic("ui/driftwood/tube.png", Vector2(150, 70))
	label("%d / %d" % [s["hp"], s["hp_max"]], head, 19, cream, Vector2(176, 30), Vector2(284, 32), HORIZONTAL_ALIGNMENT_CENTER, 5)
	label("%d / %d" % [s["mp"], s["mp_max"]], head, 19, cream, Vector2(176, 78), Vector2(284, 32), HORIZONTAL_ALIGNMENT_CENTER, 5)
	bar(Rect2(180, 124, 276, 7), s["xp"], Color(0.05, 0.04, 0.03, 0.85), Color(0.86, 0.66, 0.3))
	label(s["quest"], body, 21, Color(0.94, 0.9, 0.82), Vector2(16, 152), Vector2(520, 80), HORIZONTAL_ALIGNMENT_LEFT, 5)
	var tabs := ["Bag", "Talents", "Quests"]
	for i in 3:
		var p := Vector2(1144, 232 + i * 60)
		pic("ui/driftwood/tab.png", p)
		label(tabs[i], head, 21, cream, p, Vector2(128, 56), HORIZONTAL_ALIGNMENT_CENTER, 4)
	for i in 2:
		var p := Vector2(12 + i * 110, 602)
		pic("ui/driftwood/flask_ring.png", p)
		potion(Rect2(p + Vector2(21, 19), Vector2(64, 64)), i == 1)
		label("%d" % (s["potions"] if i == 0 else s["tonics"]), head, 22, cream, p + Vector2(64, 68), Vector2(30, 30), HORIZONTAL_ALIGNMENT_RIGHT, 5)
	var skills: Array = s["skills"]
	var main := Vector2(1186, 628)
	var spots := [main, main + Vector2(-138, 18), main + Vector2(-106, -102), main + Vector2(4, -144)]
	for i in 4:
		var big := i == 0
		var sz := 150.0 if big else 104.0
		var p: Vector2 = spots[i] - Vector2(sz, sz) / 2
		if big:
			glow(spots[i], Vector2(240, 240), Color(1.0, 0.65, 0.3, 0.3))
		pic("ui/driftwood/skill_ring.png", p, Vector2(sz, sz))
		if i >= skills.size():
			continue
		var sk: Dictionary = skills[i]
		label(sk["name"].replace(" ", "\n"), head, 19 if big else 15, cream, p + Vector2(10, 10), Vector2(sz - 20, sz - 20), HORIZONTAL_ALIGNMENT_CENTER, 4)
		if sk["cd"] > 0.0:
			sweep(Rect2(p + Vector2(sz, sz) * 0.12, Vector2(sz, sz) * 0.76), sk["cd"], true)
	for j in int(s["stacks_max"]):
		var a := deg_to_rad(198.0 + j * 21.0)
		var c := main + Vector2(cos(a), sin(a)) * 93.0
		pic("ui/driftwood/notch_on.png" if j < int(s["stacks"]) else "ui/driftwood/notch_off.png", c - Vector2(12, 12))
	label("%s %d" % [s["power"], s["stacks"]], head, 19, amber, main + Vector2(-196, -86), Vector2(110, 26), HORIZONTAL_ALIGNMENT_CENTER, 4)


func _hud_basalt(s: Dictionary) -> void:
	var head := font("MarcellusSC.ttf")
	var body := font("Spectral-Medium.ttf")
	var gold := Color(0.95, 0.78, 0.45)
	label(s["quest"], body, 20, Color(0.9, 0.88, 0.84), Vector2(16, 12), Vector2(520, 80), HORIZONTAL_ALIGNMENT_LEFT, 5)
	pic("ui/basalt/console.png", Vector2(0, 570))
	# split orb in its winged socket
	orb(Vector2(130, 604), 95, float(s["hp"]) / s["hp_max"], HP_COL, true, float(s["mp"]) / s["mp_max"], MP_COL)
	pic("ui/basalt/orb_socket.png", Vector2(130 - 170, 604 - 160))
	label(str(s["hp"]), head, 22, Color(1, 0.9, 0.86), Vector2(48, 556), Vector2(76, 30), HORIZONTAL_ALIGNMENT_CENTER, 5)
	label(str(s["mp"]), head, 22, Color(0.88, 0.92, 1), Vector2(136, 556), Vector2(76, 30), HORIZONTAL_ALIGNMENT_CENTER, 5)
	# belt of six on the console's crown
	for i in 6:
		var p := Vector2(357 + i * 78, 572)
		pic("ui/basalt/belt.png", p)
		if i < 4:
			potion(Rect2(p + Vector2(9, 8), Vector2(48, 48)), i >= 2)
		label(str(i + 1), body, 12, Color(0.8, 0.75, 0.62), p + Vector2(10, 6), Vector2(14, 14), HORIZONTAL_ALIGNMENT_LEFT, 3)
	var lines: Array = s["chat"]
	for i in lines.size():
		label(lines[i][0], body, 15, lines[i][1], Vector2(346, 642 + i * 18), Vector2(470, 18), HORIZONTAL_ALIGNMENT_LEFT, 2)
	# right panel: level and XP, three skills, the day/night dial, round buttons
	label("LV %d" % s["level"], head, 15, gold, Vector2(862, 698), Vector2(60, 20), HORIZONTAL_ALIGNMENT_LEFT, 4)
	bar(Rect2(916, 706, 222, 6), s["xp"], Color(0.03, 0.03, 0.035, 0.9), Color(0.88, 0.7, 0.36))
	var skills: Array = s["skills"]
	for i in 3:
		var p := Vector2(862 + i * 92, 614)
		if skills[i].get("power", false):
			glow(p + Vector2(40, 40), Vector2(150, 150), Color(1.0, 0.75, 0.35, 0.3))
		pic("ui/basalt/slot.png", p, Vector2(80, 80))
		var sk: Dictionary = skills[i]
		label(sk["name"].to_upper().replace(" ", "\n"), head, 13, gold, p + Vector2(6, 6), Vector2(68, 68), HORIZONTAL_ALIGNMENT_CENTER, 3)
		if sk["cd"] > 0.0:
			sweep(Rect2(p + Vector2(9, 9), Vector2(62, 62)), sk["cd"], false)
		if sk.get("power", false):
			for j in int(s["stacks_max"]):
				pic("ui/basalt/rune_on.png" if j < int(s["stacks"]) else "ui/basalt/rune_off.png", p + Vector2(-2 + j * 18, -24))
			label("%s %d" % [s["power"].to_upper(), s["stacks"]], head, 14, gold, p + Vector2(-24, -48), Vector2(132, 22), HORIZONTAL_ALIGNMENT_CENTER, 4)
	pic("ui/basalt/dial.png", Vector2(1150, 588))
	var rounds := ["Bag", "Talents", "Quests"]
	for i in 3:
		var p := Vector2(1206, 366 + i * 74)
		pic("ui/basalt/round.png", p)
		label(rounds[i].to_upper(), head, 11 if rounds[i].length() > 4 else 13, gold, p, Vector2(70, 70), HORIZONTAL_ALIGNMENT_CENTER, 3)
