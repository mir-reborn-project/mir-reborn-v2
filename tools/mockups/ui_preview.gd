extends Control
# Mock-up of the chosen UI (owner, 2026-11-19): carved stone and gold (style
# A of the first round) in the phone layout (style C). It is the target the
# start-screen and HUD cards build to:
#   build_select()  title + class select: class plaques left, the chosen class
#                   large in the middle, its stele right, Begin below
#   build_hud()     level medallion + HP / mana gauges + XP top left, quest
#                   under them, potion rings bottom left, skill arc bottom
#                   right (the marked skill big, kill-power runes round it),
#                   Bag / Talents / Quests tabs on the right
# Not wired into the game: tools/mockups/ui_options.gd lays it over the live
# world and saves screenshots. Art: ui/ from tools/gen_ui.py; fonts: fonts/
# (OFL). Textures and fonts load from the files directly, lossless.

const Classes := preload("res://data/classes.gd")
const OrbShader := preload("res://ui_orb.gdshader")
const HP_COL := Color(0.62, 0.05, 0.04)
const MP_COL := Color(0.09, 0.2, 0.75)
const GOLD := Color(0.95, 0.78, 0.45)
const CREAM := Color(0.9, 0.87, 0.8)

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


func font(file: String) -> Font:
	if not _font.has(file):
		var f := FontFile.new()
		f.load_dynamic_font(ProjectSettings.globalize_path("res://fonts/" + file))
		_font[file] = f
	return _font[file]


func head() -> Font:
	return font("MarcellusSC.ttf")


func body() -> Font:
	return font("Spectral-Medium.ttf")


func pic(path: String, pos: Vector2, sz := Vector2.ZERO, tint := Color.WHITE) -> TextureRect:
	var r := TextureRect.new()
	if sz != Vector2.ZERO:
		r.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		r.stretch_mode = TextureRect.STRETCH_SCALE
		r.custom_minimum_size = sz
	r.texture = tex(path)
	r.modulate = tint
	r.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(r)
	r.position = pos
	if sz != Vector2.ZERO:
		r.size = sz
	return r


func glow(pos: Vector2, sz: Vector2, col: Color) -> void:
	var r := pic("ui/glow.png", pos - sz / 2, sz, col)
	var m := CanvasItemMaterial.new()
	m.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
	r.material = m


# Centred labels are centred in their box both ways; left-aligned ones with a
# tall box wrap as a paragraph from the top.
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
	var b := Sprite2D.new()
	b.modulate = tint
	holder.add_child(b)
	var w := Sprite2D.new()
	b.add_child(w)
	figures.append([b, w, cls, dir])


func gauge(rect: Rect2, fill: float, col: Color, orb := false) -> void:
	var o := ColorRect.new()
	o.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var m := ShaderMaterial.new()
	m.shader = OrbShader
	m.set_shader_parameter("shape", 0 if orb else 1)
	m.set_shader_parameter("fill", fill)
	m.set_shader_parameter("colour", col)
	o.material = m
	add_child(o)
	o.position = rect.position
	o.size = rect.size


func bar(rect: Rect2, fill: float, track: Color, col: Color) -> void:
	for k in 2:
		var b := ColorRect.new()
		b.color = track if k == 0 else col
		b.mouse_filter = Control.MOUSE_FILTER_IGNORE
		add_child(b)
		b.position = rect.position + (Vector2.ZERO if k == 0 else Vector2(1, 1))
		b.size = rect.size if k == 0 else Vector2((rect.size.x - 2) * fill, rect.size.y - 2)


func sweep(rect: Rect2, frac: float) -> void:
	var p := TextureProgressBar.new()
	p.texture_progress = tex("ui/cd_round.png")
	p.fill_mode = TextureProgressBar.FILL_COUNTER_CLOCKWISE
	p.nine_patch_stretch = true
	p.max_value = 1.0
	p.step = 0.001
	p.value = frac
	p.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(p)
	p.position = rect.position
	p.size = rect.size


# ---------------------------------------------------------------- start screen
func build_select(sel: int) -> void:
	var C: Array = Classes.CLASSES
	shade(0.24)
	pic("ui/logo.png", Vector2(640 - 290, -8), Vector2(580, 99))
	for i in 3:
		var lit := i == sel
		var p := Vector2(34 if lit else 14, 146 + i * 132)
		pic("ui/plaque_lit.png" if lit else "ui/plaque.png", p)
		label(C[i]["name"].to_upper(), head(), 28, GOLD if lit else Color(0.64, 0.57, 0.44), p + Vector2(12, 24), Vector2(276, 40), HORIZONTAL_ALIGNMENT_CENTER, 3)
		label(C[i]["role"], body(), 17, CREAM if lit else Color(0.6, 0.58, 0.54), p + Vector2(12, 62), Vector2(276, 26), HORIZONTAL_ALIGNMENT_CENTER, 3)
	var c: Dictionary = C[sel]
	pic("ui/glow.png", Vector2(562 - 150, 498), Vector2(300, 56), Color(0, 0, 0, 0.7))
	glow(Vector2(562, 400), Vector2(460, 460), Color(1.0, 0.68, 0.32, 0.38))
	figure(c, Vector2(562, 520), 2.6, Color(1.45, 1.32, 1.18))
	pic("ui/stele.png", Vector2(812, 100))
	var px := 852.0
	var w := 370.0
	label(c["name"].to_upper(), head(), 38, GOLD, Vector2(px, 176), Vector2(w, 46), HORIZONTAL_ALIGNMENT_CENTER, 3)
	label("%s · %s" % [c["role"], c["tagline"]], body(), 18, Color(0.8, 0.76, 0.7), Vector2(px, 222), Vector2(w, 26), HORIZONTAL_ALIGNMENT_CENTER, 2)
	pic("ui/divider.png", Vector2(px + (w - 300) / 2, 252))
	label(c["text"], body(), 18, CREAM, Vector2(px + 14, 288), Vector2(w - 28, 128), HORIZONTAL_ALIGNMENT_LEFT, 2)
	var y := 432.0
	for k: String in c["bars"]:
		label(k.to_upper(), head(), 17, Color(0.86, 0.8, 0.7), Vector2(px + 40, y - 6), Vector2(130, 26), HORIZONTAL_ALIGNMENT_LEFT, 2)
		for j in 5:
			pic("ui/rune_on.png" if j < int(c["bars"][k]) else "ui/rune_off.png", Vector2(px + 182 + j * 28, y - 5))
		y += 31.0
	label("KILL POWER · %s" % c["power"].to_upper(), head(), 18, GOLD, Vector2(px, 562), Vector2(w, 26), HORIZONTAL_ALIGNMENT_CENTER, 3)
	label(c["power_text"], body(), 16, CREAM, Vector2(px + 14, 590), Vector2(w - 28, 48), HORIZONTAL_ALIGNMENT_CENTER, 2)
	pic("ui/button_lit.png", Vector2(562 - 162, 604))
	label("BEGIN", head(), 30, GOLD, Vector2(562 - 162, 606), Vector2(324, 90), HORIZONTAL_ALIGNMENT_CENTER, 4)


# ---------------------------------------------------------------- HUD
# s: {hp, hp_max, mp, mp_max, xp (0-1), level, potions, tonics, quest,
#     skills: [{name, cd (0-1 left), power: bool}] (the marked skill first),
#     power, stacks, stacks_max}
func build_hud(s: Dictionary) -> void:
	gauge(Rect2(29, 27, 106, 106), 1.0, Color(0.03, 0.028, 0.03), true)
	pic("ui/medallion.png", Vector2(8, 6))
	label(str(s["level"]), head(), 46, GOLD, Vector2(8, 10), Vector2(148, 148), HORIZONTAL_ALIGNMENT_CENTER, 4)
	gauge(Rect2(176, 31, 284, 30), float(s["hp"]) / s["hp_max"], HP_COL * 1.15)
	pic("ui/gauge.png", Vector2(150, 22))
	gauge(Rect2(176, 79, 284, 30), float(s["mp"]) / s["mp_max"], MP_COL * 1.15)
	pic("ui/gauge.png", Vector2(150, 70))
	label("%d / %d" % [s["hp"], s["hp_max"]], head(), 18, CREAM, Vector2(176, 30), Vector2(284, 32), HORIZONTAL_ALIGNMENT_CENTER, 5)
	label("%d / %d" % [s["mp"], s["mp_max"]], head(), 18, CREAM, Vector2(176, 78), Vector2(284, 32), HORIZONTAL_ALIGNMENT_CENTER, 5)
	bar(Rect2(180, 124, 276, 6), s["xp"], Color(0.03, 0.03, 0.035, 0.9), Color(0.88, 0.7, 0.36))
	label(s["quest"], body(), 20, Color(0.93, 0.9, 0.84), Vector2(16, 150), Vector2(520, 60), HORIZONTAL_ALIGNMENT_LEFT, 5)
	var tabs := ["Bag", "Talents", "Quests"]
	for i in 3:
		var p := Vector2(1148, 232 + i * 58)
		pic("ui/tab.png", p)
		label(tabs[i].to_upper(), head(), 17, GOLD, p, Vector2(124, 54), HORIZONTAL_ALIGNMENT_CENTER, 3)
	for i in 2:
		var p := Vector2(12 + i * 112, 602)
		pic("ui/flask_ring.png", p)
		pic("items/potion.png", p + Vector2(21, 19), Vector2(64, 64), Color(0.45, 0.6, 1.6) if i == 1 else Color.WHITE)
		label("%d" % (s["potions"] if i == 0 else s["tonics"]), head(), 22, CREAM, p + Vector2(64, 68), Vector2(30, 30), HORIZONTAL_ALIGNMENT_RIGHT, 5)
	var skills: Array = s["skills"]
	var main := Vector2(1186, 628)
	var spots := [main, main + Vector2(-138, 18), main + Vector2(-106, -102), main + Vector2(4, -144)]
	for i in 4:
		var big := i == 0
		var sz := 150.0 if big else 104.0
		var p: Vector2 = spots[i] - Vector2(sz, sz) / 2
		if big:
			glow(spots[i], Vector2(250, 250), Color(1.0, 0.72, 0.3, 0.3))
		pic("ui/skill_ring.png", p, Vector2(sz, sz))
		if i >= skills.size():
			continue
		var sk: Dictionary = skills[i]
		label(sk["name"].to_upper().replace(" ", "\n"), head(), 18 if big else 14, GOLD, p + Vector2(12, 12), Vector2(sz - 24, sz - 24), HORIZONTAL_ALIGNMENT_CENTER, 3)
		if sk["cd"] > 0.0:
			sweep(Rect2(p + Vector2(sz, sz) * 0.13, Vector2(sz, sz) * 0.74), sk["cd"])
	for j in int(s["stacks_max"]):
		var a := deg_to_rad(198.0 + j * 21.0)
		var c := main + Vector2(cos(a), sin(a)) * 94.0
		pic("ui/rune_on.png" if j < int(s["stacks"]) else "ui/rune_off.png", c - Vector2(13, 13))
	label("%s %d" % [s["power"].to_upper(), s["stacks"]], head(), 17, GOLD, main + Vector2(-200, -88), Vector2(110, 26), HORIZONTAL_ALIGNMENT_CENTER, 4)
