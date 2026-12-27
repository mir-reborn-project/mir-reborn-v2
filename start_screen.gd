extends Control
# The start screen (T43): carved stone and gold, shown before the game runs.
# T196: its shade covers the whole picture, whatever its shape; the page itself (`page`) stays together in the middle.
# Class plaques on the left (tap to choose), the chosen class large in the
# middle, its stele on the right, Begin (or Continue) below. Layout lifted from
# tools/mockups/ui_preview.gd's build_select. The caller pauses the tree and
# puts this on a CanvasLayer with process_mode always.
#   done(class_id)  Begin / Continue pressed (the hero class is already saved)
#   new_hero        New hero confirmed and the save files deleted

signal done(class_id: String)
signal new_hero

const Classes := preload("res://data/classes.gd")
const GOLD := Color(0.95, 0.78, 0.45)
const CREAM := Color(0.9, 0.87, 0.8)
const DIMMED := Color(0.5, 0.5, 0.52)
const SaveFile := preload("res://savefile.gd")

const Logbook := preload("res://logbook.gd")
const Edges := preload("res://edges.gd")
var g                       # main.gd: its sprite sheets draw the class figures
var page: Control           # 1280 x 720: all but the shade
var sel := 0
var has_class := false      # a saved hero: Continue instead of Begin
var figure_body: Sprite2D
var gender := "m"            # the chosen body, "m" or "f"
var gender_buttons: Array[Button] = []   # [Man, Woman]
var t := 0.0
var confirm: Control
var notice: Label           # "New hero to change class" (T181), hidden until a locked choice is tapped
var finished := false
var begin_button: Button
var plaque_buttons: Array[Button] = []
var new_button: Button
var yes_button: Button
var no_button: Button
var _font := {}


func _init(game) -> void:
	g = game
	process_mode = Node.PROCESS_MODE_ALWAYS
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	has_class = g.inv.hero_class != ""
	sel = maxi(0, _index_of(g.inv.hero_class))
	gender = g.inv.hero_gender
	build()


static func has_save() -> bool:
	return FileAccess.file_exists("user://save.json")


static func _index_of(id: String) -> int:
	for i in Classes.CLASSES.size():
		if Classes.CLASSES[i]["id"] == id:
			return i
	return -1


func _process(delta: float) -> void:
	t += delta
	if figure_body == null:
		return
	for n: Dictionary in g.npcs:    # T58: the wood's animals graze and stand behind the screen
		if g.NPC_TYPES[n["kind"]].get("wild", false):
			var an := "Eat" if int(n["anim_t"] + t * 0.2 + float(n["home"].x)) % 3 == 0 else "Idle"
			g.show_frame(n["spr"], n["set"], an, n["face"], t + float(n["home"].y), 12.0, true)
			n["spr"].position = g.grid_to_screen(n["draw"]) + Vector2(0, g.GROUND_DROP)
	g.sync_actor_shadows()
	var cls: Dictionary = Classes.CLASSES[sel]
	g.show_frame(figure_body, "figure_%s_%s" % [cls["id"], gender], "Idle", "180", t, 12.0, true)


# ---------------------------------------------------------------- helpers
func head() -> Font:
	return font("MarcellusSC.ttf")


func body() -> Font:
	return font("Spectral-Medium.ttf")


func font(file: String) -> Font:
	if not _font.has(file):
		_font[file] = load("res://fonts/" + file)
	return _font[file]


func pic(path: String, pos: Vector2, sz := Vector2.ZERO) -> TextureRect:
	var r := TextureRect.new()
	if sz != Vector2.ZERO:
		r.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		r.stretch_mode = TextureRect.STRETCH_SCALE
	r.texture = load("res://" + path)
	r.mouse_filter = Control.MOUSE_FILTER_IGNORE
	page.add_child(r)
	r.position = pos
	if sz != Vector2.ZERO:
		r.size = sz
	return r


func glow(pos: Vector2, sz: Vector2, col: Color) -> void:
	var r := pic("ui/glow.png", pos - sz / 2, sz)
	r.modulate = col
	var m := CanvasItemMaterial.new()
	m.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
	r.material = m


func label(s: String, f: Font, fs: int, col: Color, pos: Vector2, box := Vector2.ZERO,
		align := HORIZONTAL_ALIGNMENT_LEFT, outline := 0, parent: Node = null) -> Label:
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
	(parent if parent != null else page).add_child(l)
	l.position = pos
	if box != Vector2.ZERO:
		l.size = box
	return l


# An invisible tap area over art.
func tap(rect: Rect2, fn: Callable, parent: Node = null) -> Button:
	var b := Button.new()
	b.flat = true
	b.focus_mode = Control.FOCUS_NONE
	b.position = rect.position
	b.size = rect.size
	b.pressed.connect(fn)
	(parent if parent != null else page).add_child(b)
	return b


func shade(a: float) -> void:
	var r := ColorRect.new()
	r.color = Color(0, 0, 0, a)
	add_child(r)   # also blocks taps on the world behind
	r.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var v := pic("ui/vignette.png", Vector2.ZERO, Vector2(1, 1))
	v.reparent(self, false)
	v.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)


# ---------------------------------------------------------------- layout
func build() -> void:
	for c in get_children():
		remove_child(c)
		c.queue_free()
	plaque_buttons.clear()
	gender_buttons.clear()
	var C: Array = Classes.CLASSES
	page = Control.new()
	page.mouse_filter = Control.MOUSE_FILTER_IGNORE
	shade(0.24)
	add_child(page)
	g.edges.hold(page, Edges.MID)
	pic("ui/logo.png", Vector2(640 - 290, -8), Vector2(580, 99))
	for i in 3:
		var lit := i == sel
		var p := Vector2(34 if lit else 14, 146 + i * 132)
		var dim := DIMMED if has_class and not lit else Color.WHITE   # T181: a saved hero's class is locked
		pic("ui/plaque_lit.png" if lit else "ui/plaque.png", p).modulate = dim
		label(C[i]["name"].to_upper(), head(), 28, GOLD if lit else Color(0.64, 0.57, 0.44), p + Vector2(12, 24), Vector2(276, 40), HORIZONTAL_ALIGNMENT_CENTER, 3).modulate = dim
		label(C[i]["role"], body(), 17, CREAM if lit else Color(0.6, 0.58, 0.54), p + Vector2(12, 62), Vector2(276, 26), HORIZONTAL_ALIGNMENT_CENTER, 3).modulate = dim
		plaque_buttons.append(tap(Rect2(p, Vector2(300, 116)), pick.bind(i)))
	var c: Dictionary = C[sel]
	var m := pic("ui/glow.png", Vector2(562 - 150, 498), Vector2(300, 56))
	m.modulate = Color(0, 0, 0, 0.7)
	glow(Vector2(562, 400), Vector2(460, 460), Color(1.0, 0.68, 0.32, 0.38))
	var holder := Node2D.new()
	holder.position = Vector2(562, 520)
	holder.scale = Vector2(1.3, 1.3)
	page.add_child(holder)
	figure_body = Sprite2D.new()
	figure_body.modulate = Color(1.45, 1.32, 1.18)
	holder.add_child(figure_body)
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
	for gi in 2:
		var gid: String = ["m", "f"][gi]
		var glit: bool = gid == gender
		var gp := Vector2(562 - 130 + gi * 136, 548)
		var tabpic := pic("ui/tab.png", gp)
		if glit:
			tabpic.modulate = Color(1.6, 1.35, 0.95)
		if has_class:
			tabpic.modulate *= DIMMED
		var gl := label(["MAN", "WOMAN"][gi], head(), 19, GOLD if glit else Color(0.64, 0.57, 0.44), gp, Vector2(124, 54), HORIZONTAL_ALIGNMENT_CENTER, 3)
		gl.modulate = DIMMED if has_class else Color.WHITE
		gender_buttons.append(tap(Rect2(gp, Vector2(124, 54)), pick_gender.bind(gid)))
	pic("ui/button_lit.png", Vector2(562 - 162, 604))
	label("CONTINUE" if has_class else "BEGIN", head(), 30, GOLD, Vector2(562 - 162, 606), Vector2(324, 90), HORIZONTAL_ALIGNMENT_CENTER, 4)
	begin_button = tap(Rect2(562 - 162, 604, 324, 90), begin)
	new_button = null
	if has_save():
		pic("ui/tab.png", Vector2(14, 650))
		label("NEW HERO", head(), 17, GOLD, Vector2(14, 650), Vector2(124, 54), HORIZONTAL_ALIGNMENT_CENTER, 3)
		new_button = tap(Rect2(14, 650, 124, 54), ask_new_hero)
	notice = label("New hero to change class", body(), 20, CREAM, Vector2(562 - 162, 514), Vector2(324, 30), HORIZONTAL_ALIGNMENT_CENTER, 4)
	notice.visible = false
	if g.logbook != null and g.logbook.fresh and not g.logbook.notes.is_empty():     # the run before this one was cut off: said once
		label(Logbook.short(g.logbook.notes[0]), body(), 16, CREAM, Vector2(132, 86), Vector2(680, 52), HORIZONTAL_ALIGNMENT_CENTER, 4)


func pick(i: int) -> void:
	if finished or confirm != null:
		return
	if has_class:
		if i != sel:
			notice.visible = true
		return
	sel = i
	build.call_deferred()


func pick_gender(gid: String) -> void:
	if finished or confirm != null:
		return
	if has_class:
		notice.visible = true
		return
	gender = gid
	build.call_deferred()


# ---------------------------------------------------------------- actions
func begin() -> void:
	if finished or confirm != null:
		return
	finished = true
	var id: String = g.inv.hero_class if has_class else str(Classes.CLASSES[sel]["id"])
	g.inv.hero_class = id
	if not has_class:
		g.inv.hero_gender = gender
	g.refresh_hero_look()
	g.hero_hp = g.max_hp()        # T169: set up before a class was chosen, as a Sellsword's
	g.hero_mp = g.max_mp()
	g.rebuild_ability_row()
	g.inv.save()
	var tw := create_tween()
	tw.tween_property(self, "modulate:a", 0.0, 0.5)
	tw.finished.connect(func(): done.emit(id))


func ask_new_hero() -> void:
	if finished or confirm != null:
		return
	confirm = Control.new()
	page.add_child(confirm)
	var dim := ColorRect.new()
	dim.color = Color(0, 0, 0, 0.7)
	dim.position = Vector2(-4096, -4096)     # all of the picture, from the page
	dim.size = Vector2(9472, 8912)
	confirm.add_child(dim)
	var box := ColorRect.new()
	box.color = Color(0.1, 0.09, 0.085)
	box.position = Vector2(340, 240)
	box.size = Vector2(600, 240)
	confirm.add_child(box)
	label("Start again? Your hero, bag, gold, talents and quests are lost.", body(), 24, CREAM, Vector2(370, 262), Vector2(540, 100), HORIZONTAL_ALIGNMENT_CENTER, 3, confirm)
	pic("ui/tab.png", Vector2(410, 390)).reparent(confirm, false)
	label("KEEP", head(), 20, GOLD, Vector2(410, 390), Vector2(124, 54), HORIZONTAL_ALIGNMENT_CENTER, 3, confirm)
	no_button = tap(Rect2(410, 390, 124, 54), close_confirm, confirm)
	pic("ui/tab.png", Vector2(746, 390)).reparent(confirm, false)
	label("START OVER", head(), 17, Color(0.95, 0.5, 0.4), Vector2(746, 390), Vector2(124, 54), HORIZONTAL_ALIGNMENT_CENTER, 3, confirm)
	yes_button = tap(Rect2(746, 390, 124, 54), erase_and_restart, confirm)


func close_confirm() -> void:
	confirm.queue_free()
	confirm = null


func erase_and_restart() -> void:
	for f: String in SaveFile.FILES:
		if FileAccess.file_exists(f):
			DirAccess.remove_absolute(f)
	finished = true
	new_hero.emit()
