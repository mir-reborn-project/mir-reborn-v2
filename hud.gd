extends Control
# The in-game HUD in carved stone and gold, built like build_hud in
# tools/mockups/ui_preview.gd (T45). Top left: level medallion, HP and mana
# gauges, XP bar, gold, quest tracker. Bottom left: potion and tonic rings.
# Bottom right: the skill arc (first owned ability big, the rest small).
# Right, under the minimap: Bag, Talents and Map tabs. At the foot, in the middle: the boss bar (T196).
# Every place is on a 1280 x 720 sheet; edges.gd keeps each group at its side of the picture (`into`: the group being built).
# main.gd calls refresh() every frame and rebuild_skills() when talents change.

const Inventory := preload("res://inventory.gd")
const Lights := preload("res://data/lights.gd")
const LIGHT_POS := Vector2(12, 336)   # above the chat (434), under the quest line
const LIGHT_SZ := 92.0
const OrbShader := preload("res://ui_orb.gdshader")
const RuneOn := preload("res://ui/rune_on.png")
const RuneOff := preload("res://ui/rune_off.png")
const HP_COL := Color(0.62, 0.05, 0.04)
const MP_COL := Color(0.09, 0.2, 0.75)
const GOLD := Color(0.95, 0.78, 0.45)
const CREAM := Color(0.9, 0.87, 0.8)
const MAIN_POS := Vector2(1186, 628)
const QUEST_Y := 150.0
const PARTY_Y := 146.0            # T201: three rows under the XP bar; the quest line then stands under them
const PARTY_H := 22.0
const PARTY_W := 70.0             # and small and dim beside his own (the Lookout)
const PARTY_NAME := 156.0         # px from a name's start to its bar
const PARTY_FS := 17
const PARTY_NOTE := 126.0         # T204: room beside a name for the seconds one still runs, or "at the entrance"
const WAKE := Rect2(630, 552, 340, 64)     # T204: between the chat and the rings, over the boss's bar
const PARTY_COL := Color(0.42, 0.12, 0.09)
const BOSS_X := 360.0            # T196: between the salts and the rings, the one place free at every shape
const BOSS_Y := 632.0
const BOSS_W := 560.0
const Edges := preload("res://edges.gd")
const TapTip := preload("res://tap_tip.gd")

var g                              # main.gd
var into: Control = self           # where pic, label, flat_button and gauge put what they make
var ability_buttons := {}          # id -> the ring's Button (shared with main.gd)
var runes: Array = []                # rune TextureRects round the big ring
var sweeps := {}                   # id -> TextureProgressBar (cooldown sweep)
var rings := {}                    # id -> Control holding ring art and name
var skill_layer: Control
var hp_mat: ShaderMaterial
var mp_mat: ShaderMaterial
var level_label: Label
var hp_text: Label
var mp_text: Label
var gold_label: Label
var quest_label: Label
var xp_fill: ColorRect
var xp_back: ColorRect
var potion_button: Button
var tonic_button: Button
var potion_count: Label
var tonic_count: Label
var potion_art: TextureRect
var tonic_art: TextureRect
var salt_button: Button
var salt_count: Label
var salt_art: TextureRect
var salt_panel: Control          # T69: the Salts ring opens it; one button per salt
var tip: Control                   # owner request (2026-12-11): a salt reads on the first tap, is used on the second
var salt_rows := {}              # salt id -> its Button
var light_button: Button          # T211: what he sees by: a ring above the potions, and its list
var light_count: Label
var light_art: TextureRect
var light_sweep: TextureProgressBar
var light_panel: Control
var light_rows := {}              # kind -> its Button
var bag_button: Button
var talent_button: Button
var talent_label: Label
var party_box: Control             # T201: the party's names and bars, under his own: drawn in one go, 4 draw calls (nine Labels and rects took 15)
var party_bars: Array = []         # what it shows (party.bars())
var wake_button: Button            # T204: he is dead and watches those who still fight: wake in the chapel now
var boss_box: Control
var boss_name: Label
var boss_fill: ColorRect
static var _font := {}


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE


func setup(game) -> void:
	g = game
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	into = g.edges.corner(self, Edges.TL)
	gauge(Rect2(29, 27, 106, 106), 1.0, Color(0.03, 0.028, 0.03), true)
	pic("ui/medallion.png", Vector2(8, 6))
	level_label = label("1", head(), 46, GOLD, Vector2(8, 10), Vector2(148, 148), HORIZONTAL_ALIGNMENT_CENTER, 4)
	hp_mat = gauge(Rect2(176, 31, 284, 30), 1.0, HP_COL * 1.15)
	pic("ui/gauge.png", Vector2(150, 22))
	mp_mat = gauge(Rect2(176, 79, 284, 30), 1.0, MP_COL * 1.15)
	pic("ui/gauge.png", Vector2(150, 70))
	hp_text = label("", head(), 18, CREAM, Vector2(176, 30), Vector2(284, 32), HORIZONTAL_ALIGNMENT_CENTER, 5)
	mp_text = label("", head(), 18, CREAM, Vector2(176, 78), Vector2(284, 32), HORIZONTAL_ALIGNMENT_CENTER, 5)
	xp_back = ColorRect.new()
	xp_back.color = Color(0.03, 0.03, 0.035, 0.9)
	xp_fill = ColorRect.new()
	xp_fill.color = Color(0.88, 0.7, 0.36)
	for r: ColorRect in [xp_back, xp_fill]:
		r.mouse_filter = Control.MOUSE_FILTER_IGNORE
		into.add_child(r)
	xp_back.position = Vector2(180, 124)
	xp_back.size = Vector2(276, 6)
	xp_fill.position = Vector2(181, 125)
	xp_fill.size = Vector2(0, 4)
	gold_label = label("", head(), 18, GOLD, Vector2(466, 116), Vector2(160, 22), HORIZONTAL_ALIGNMENT_LEFT, 4)
	quest_label = label("", body(), 20, Color(0.93, 0.9, 0.84), Vector2(16, QUEST_Y), Vector2(520, 60), HORIZONTAL_ALIGNMENT_LEFT, 5)
	party_box = Control.new()      # T201: the party: a name and a small bar each, nothing to tap
	party_box.mouse_filter = Control.MOUSE_FILTER_IGNORE
	party_box.position = Vector2(180, PARTY_Y)
	party_box.size = Vector2(PARTY_NAME + PARTY_NOTE, 3 * PARTY_H)
	party_box.visible = false
	party_box.draw.connect(_draw_party)
	into.add_child(party_box)
	# tabs under the minimap
	into = g.edges.corner(self, Edges.TR)
	talent_label = null
	for i in 3:
		var p := Vector2(1148, 246 + i * 58)
		pic("ui/tab.png", p)
		var l := label(["BAG", "TALENTS", "MAP"][i], head(), 17, GOLD, p, Vector2(124, 54), HORIZONTAL_ALIGNMENT_CENTER, 3)
		var b := flat_button(Rect2(p, Vector2(124, 54)))
		if i == 0:
			bag_button = b
			b.pressed.connect(g.toggle_bag)
		elif i == 2:
			b.pressed.connect(g.toggle_map)
		else:
			talent_button = b
			talent_label = l
			b.pressed.connect(g.toggle_talents)
	# potion and tonic rings
	into = g.edges.corner(self, Edges.BL)
	for i in 2:
		var p := Vector2(12 + i * 112, 602)
		pic("ui/flask_ring.png", p)
		var art := pic("items/tonic.png" if i == 1 else "items/potion.png", p + Vector2(21, 19), Vector2(64, 64))
		var cnt := label("0", head(), 22, CREAM, p + Vector2(64, 68), Vector2(30, 30), HORIZONTAL_ALIGNMENT_RIGHT, 5)
		var b := flat_button(Rect2(p, Vector2(106, 106)))
		if i == 0:
			potion_button = b
			potion_art = art
			potion_count = cnt
			b.pressed.connect(g.drink_potion)
		else:
			tonic_button = b
			tonic_art = art
			tonic_count = cnt
			b.pressed.connect(g.drink_tonic)
	# T69: the Salts ring and its list
	var sp := Vector2(12 + 2 * 112, 602)
	pic("ui/flask_ring.png", sp)
	salt_art = pic("items/salt.png", sp + Vector2(21, 19), Vector2(64, 64))
	salt_count = label("0", head(), 22, CREAM, sp + Vector2(64, 68), Vector2(30, 30), HORIZONTAL_ALIGNMENT_RIGHT, 5)
	salt_button = flat_button(Rect2(sp, Vector2(106, 106)))
	salt_button.pressed.connect(func() -> void:
		var was := salt_panel.visible
		g.close_panels()     # T182
		salt_panel.visible = not was
		for id: String in salt_rows:      # asked for as the list opens, not at the start
			(salt_rows[id] as Button).icon = g.item_icon(id))
	salt_panel = Control.new()
	salt_panel.visible = false
	into.add_child(salt_panel)
	var back := ColorRect.new()
	back.color = Color(0.05, 0.045, 0.05, 0.92)
	back.position = Vector2(sp.x - 4, 462)
	back.size = Vector2(300, 134)
	back.mouse_filter = Control.MOUSE_FILTER_STOP
	salt_panel.add_child(back)
	var si := 0
	for id: String in g.Inventory.SALT_IDS:
		var b := Button.new()
		b.focus_mode = Control.FOCUS_NONE
		b.add_theme_font_override("font", head())
		b.add_theme_font_size_override("font_size", 20)
		b.position = Vector2(sp.x, 468 + si * 42)
		b.expand_icon = true
		b.size = Vector2(292, 38)
		b.pressed.connect(func() -> void:
			var it: Dictionary = g.Inventory.info(id)
			if not tip.tap(id, b, it["name"], str(it.get("text", "")), "Tap again to read it (%.0f s; a hit breaks it)." % g.SALT_CAST):
				return
			if g.use_salt(id):
				salt_panel.visible = false)
		salt_panel.add_child(b)
		salt_rows[id] = b
		si += 1
	build_light()
	# skills
	skill_layer = g.edges.corner(self, Edges.BR)
	rebuild_skills()
	# boss bar: the gauge frame stretched, name above
	wake_button = Button.new()
	wake_button.text = "Wake in the chapel"
	wake_button.position = WAKE.position
	wake_button.size = WAKE.size
	wake_button.focus_mode = Control.FOCUS_NONE
	wake_button.add_theme_font_size_override("font_size", 24)
	wake_button.visible = false
	wake_button.pressed.connect(g.respawn_hero)
	g.edges.corner(self, Edges.FOOT).add_child(wake_button)
	boss_box = g.edges.corner(self, Edges.FOOT)
	boss_box.visible = false
	into = boss_box
	boss_name = label("", head(), 26, GOLD, Vector2(BOSS_X, BOSS_Y), Vector2(BOSS_W, 34), HORIZONTAL_ALIGNMENT_CENTER, 5)
	boss_fill = ColorRect.new()
	boss_fill.color = Color(0.85, 0.3, 0.1)
	boss_fill.mouse_filter = Control.MOUSE_FILTER_IGNORE
	boss_fill.position = Vector2(BOSS_X + 14, BOSS_Y + 42)
	boss_fill.size = Vector2(BOSS_W - 28, 24)
	boss_box.add_child(boss_fill)
	var frame := NinePatchRect.new()
	frame.texture = load("res://ui/gauge.png")
	for m in ["left", "right"]:
		frame.set("patch_margin_" + m, 34)
	frame.patch_margin_top = 10
	frame.patch_margin_bottom = 10
	frame.mouse_filter = Control.MOUSE_FILTER_IGNORE
	frame.position = Vector2(BOSS_X, BOSS_Y + 36)
	frame.size = Vector2(BOSS_W, 36)
	boss_box.add_child(frame)
	into = self
	tip = TapTip.new()
	add_child(tip)


# T211: the light's ring, with as much of it left as the light has, and the number he carries; a tap lists the three.
func build_light() -> void:
	var p := LIGHT_POS
	var sz := LIGHT_SZ
	pic("ui/flask_ring.png", p, Vector2(sz, sz))
	light_art = pic("items/light_candle.png", p + Vector2(sz, sz) * 0.2, Vector2(sz, sz) * 0.6)
	light_sweep = TextureProgressBar.new()
	light_sweep.texture_progress = load("res://ui/cd_round.png")
	light_sweep.fill_mode = TextureProgressBar.FILL_COUNTER_CLOCKWISE
	light_sweep.nine_patch_stretch = true
	light_sweep.max_value = 1.0
	light_sweep.step = 0.001
	light_sweep.mouse_filter = Control.MOUSE_FILTER_IGNORE
	into.add_child(light_sweep)
	light_sweep.position = p + Vector2(sz, sz) * 0.16
	light_sweep.size = Vector2(sz, sz) * 0.68
	light_count = label("0", head(), 22, CREAM, p + Vector2(sz - 40, sz - 36), Vector2(30, 30), HORIZONTAL_ALIGNMENT_RIGHT, 5)
	light_button = flat_button(Rect2(p, Vector2(sz, sz)))
	light_button.pressed.connect(func() -> void:
		var was := light_panel.visible
		g.close_panels()
		light_panel.visible = not was)
	light_panel = Control.new()
	light_panel.visible = false
	into.add_child(light_panel)
	var at := p + Vector2(sz + 10, -76)
	var back := ColorRect.new()
	back.color = Color(0.05, 0.045, 0.05, 0.92)
	back.position = at - Vector2(4, 6)
	back.size = Vector2(300, 176)
	back.mouse_filter = Control.MOUSE_FILTER_STOP
	light_panel.add_child(back)
	var rows: Array = Lights.ORDER + [""]
	for i in rows.size():
		var kind: String = rows[i]
		var b := Button.new()
		b.focus_mode = Control.FOCUS_NONE
		b.add_theme_font_override("font", head())
		b.add_theme_font_size_override("font_size", 20)
		b.position = at + Vector2(0, i * 42)
		b.size = Vector2(292, 38)
		if kind == "":
			b.text = "Put it out"
			b.pressed.connect(func() -> void:
				tip.dismiss()
				g.light.put_out()
				light_panel.visible = false)
		else:
			b.pressed.connect(func() -> void:
				var it: Dictionary = g.Inventory.info(Lights.KINDS[kind]["item"])
				if not tip.tap("light_" + kind, b, it["name"], str(it.get("text", "")), "Tap again to light it."):
					return
				g.light.choose(kind)
				light_panel.visible = false)
		light_panel.add_child(b)
		light_rows[kind] = b


func refresh_light() -> void:
	var inv = g.inv
	var kind: String = g.light.pick()
	var shown: String = kind if kind != "" else inv.light_kind
	var path := "res://items/%s.png" % Lights.KINDS[shown]["item"]
	if light_art.texture.resource_path != path:
		light_art.texture = load(path)
	var free: bool = g.light.armoured()
	# put out, it is still his to tap (the Lookout: at a potion's grey it read as dead); only none left greys it out
	var dim := 0.4 if g.hero_dead or (not free and int(inv.lights[shown]) <= 0) else (0.75 if not free and kind == "" else 1.0)
	light_art.modulate = Color(dim, dim, dim, 1.0)
	light_count.text = "" if free else str(inv.lights[shown])
	light_sweep.value = 1.0 - g.light.share(shown) if not free and int(inv.lights[shown]) > 0 else 0.0
	for k: String in Lights.ORDER:
		var b: Button = light_rows[k]
		b.text = "%s   x%d" % [g.Inventory.info(Lights.KINDS[k]["item"])["name"], inv.lights[k]]
		b.disabled = inv.lights[k] <= 0


# The ability rings: the first owned ability big, the rest small round it.
func rebuild_skills() -> void:
	into = skill_layer
	for c in skill_layer.get_children():
		c.queue_free()
	ability_buttons.clear()
	sweeps.clear()
	rings.clear()
	var spots := [MAIN_POS, MAIN_POS + Vector2(-138, 18), MAIN_POS + Vector2(-106, -102), MAIN_POS + Vector2(4, -144)]
	var i := 0
	runes.clear()
	var order: Array = g.skills.ability_ids()
	var mk: String = g.skills.marked_id()
	if mk != "":
		order.erase(mk)
		order.push_front(mk)
	for id: String in order:
		if i >= spots.size():
			break
		var big := i == 0
		var sz := 150.0 if big else 104.0
		var p: Vector2 = spots[i] - Vector2(sz, sz) / 2
		var holder := Control.new()
		holder.mouse_filter = Control.MOUSE_FILTER_IGNORE
		skill_layer.add_child(holder)
		var ring := pic("ui/skill_ring.png", p, Vector2(sz, sz))
		ring.reparent(holder, false)
		ring.position = p
		# T120: the ability's rune (tools/render_icons.py) over the ring's inner disc; its name if it has none
		if ResourceLoader.exists("res://ui/icon_%s.png" % id):
			var ic := pic("ui/icon_%s.png" % id, p + Vector2(sz, sz) * 0.13, Vector2(sz, sz) * 0.74)
			ic.reparent(holder, false)
			ic.position = p + Vector2(sz, sz) * 0.13
		else:
			var nm := label(str(g.skills.Data.find(id)["name"]).to_upper().replace(" ", "\n"), head(), 18 if big else 14, GOLD,
					p + Vector2(12, 12), Vector2(sz - 24, sz - 24), HORIZONTAL_ALIGNMENT_CENTER, 3)
			nm.reparent(holder, false)
			nm.position = p + Vector2(12, 12)
		var sw := TextureProgressBar.new()
		sw.texture_progress = load("res://ui/cd_round.png")
		sw.fill_mode = TextureProgressBar.FILL_COUNTER_CLOCKWISE
		sw.nine_patch_stretch = true
		sw.max_value = 1.0
		sw.step = 0.001
		sw.value = 0.0
		sw.mouse_filter = Control.MOUSE_FILTER_IGNORE
		sw.position = p + Vector2(sz, sz) * 0.13
		sw.size = Vector2(sz, sz) * 0.74
		holder.add_child(sw)
		var b := flat_button(Rect2(p, Vector2(sz, sz)))
		b.reparent(holder, false)
		b.position = p
		b.pressed.connect(g.use_ability.bind(id))
		ability_buttons[id] = b
		sweeps[id] = sw
		rings[id] = holder
		# T124: the ring's stones as small cabochons in a gold bezel on its lower rim (left, then right)
		var set_in: Array = g.skills.stones_in(id)
		for k in set_in.size():
			if not ResourceLoader.exists("res://items/%s.png" % set_in[k]):
				continue
			var cs := 30.0 if big else 24.0
			var a := deg_to_rad(200.0 - 40.0 * k)
			var cp: Vector2 = spots[i] + Vector2(sin(a), -cos(a)) * (sz / 2 - cs * 0.25)
			var bz := pic("ui/skill_ring.png", cp - Vector2(cs, cs) * 0.68, Vector2(cs, cs) * 1.36)
			bz.reparent(holder, false)
			bz.position = cp - Vector2(cs, cs) * 0.68
			var cb := pic("items/%s.png" % set_in[k], cp - Vector2(cs, cs) / 2, Vector2(cs, cs))
			cb.reparent(holder, false)
			cb.position = cp - Vector2(cs, cs) / 2
		if big:
			# kill-power runes in an arc over the big ring (lit = a stack)
			var n: int = int(g.class_data()["power_max"])
			for k in n:
				var a := deg_to_rad(-60.0 + 120.0 * k / maxf(1.0, n - 1.0))
				var rp: Vector2 = spots[0] + Vector2(sin(a), -cos(a)) * (sz / 2 + 6) - Vector2(14, 14)
				var r := pic("ui/rune_off.png", rp, Vector2(28, 28))
				r.reparent(holder, false)
				r.position = rp
				runes.append(r)
		i += 1
	into = self


# The big ring flashes gold when an empowered cast spends the stacks.
func flash_ring(id: String) -> void:
	if not rings.has(id):
		return
	var h: Control = rings[id]
	var tw := h.create_tween()
	h.set_meta("flash", tw)
	h.modulate = Color(2.2, 1.7, 0.6)
	tw.tween_property(h, "modulate", Color.WHITE, 0.6)


# All the bars, then all the names' edges, then all the names: what shares a texture is drawn together. One who has fallen is grey.
func _draw_party() -> void:
	var f := head()
	for i in party_bars.size():
		if party_bars[i][3] != "":
			continue
		var y := i * PARTY_H
		party_box.draw_rect(Rect2(PARTY_NAME, y + 8, PARTY_W + 2, 7), Color(0.03, 0.03, 0.035, 0.9))
		party_box.draw_rect(Rect2(PARTY_NAME + 1, y + 9, PARTY_W * float(party_bars[i][1]), 5), PARTY_COL)
	var base := (PARTY_H + f.get_ascent(PARTY_FS) - f.get_descent(PARTY_FS)) * 0.5
	for i in party_bars.size():
		for part: Array in [[0.0, party_bars[i][0]], [PARTY_NAME, party_bars[i][3]]]:
			party_box.draw_string_outline(f, Vector2(part[0], base + i * PARTY_H), part[1], HORIZONTAL_ALIGNMENT_LEFT, -1, PARTY_FS, 4, Color(0, 0, 0, 0.9))
	for i in party_bars.size():
		party_box.draw_string(f, Vector2(0, base + i * PARTY_H), party_bars[i][0], HORIZONTAL_ALIGNMENT_LEFT, -1, PARTY_FS, CREAM * (Color(0.8, 0.8, 0.8) if party_bars[i][2] else Color(0.56, 0.56, 0.58)))
		party_box.draw_string(f, Vector2(PARTY_NAME, base + i * PARTY_H), party_bars[i][3], HORIZONTAL_ALIGNMENT_LEFT, -1, PARTY_FS, GOLD)


func refresh() -> void:
	var inv = g.inv
	var hp_max: int = g.max_hp()
	var mp_max: int = g.max_mp()
	level_label.text = str(inv.level)
	hp_mat.set_shader_parameter("fill", clampf(float(g.hero_hp) / maxf(1.0, hp_max), 0.0, 1.0))
	mp_mat.set_shader_parameter("fill", clampf(float(g.hero_mp) / maxf(1.0, mp_max), 0.0, 1.0))
	hp_text.text = "%d / %d" % [g.hero_hp, hp_max]
	mp_text.text = "%d / %d" % [g.hero_mp, int(mp_max)]
	xp_fill.size.x = 274.0 * clampf(float(inv.xp) / maxf(1.0, Inventory.xp_to_next(inv.level)), 0.0, 1.0)
	gold_label.text = "%d gold" % inv.gold
	quest_label.text = g.quests.tracker()
	var bars: Array = g.party.bars()
	quest_label.position.y = QUEST_Y if bars.is_empty() else PARTY_Y + 3 * PARTY_H + 4.0
	party_box.visible = not bars.is_empty()
	wake_button.visible = g.hero_dead and not g.run_back.standing().is_empty()
	if bars != party_bars:
		party_bars = bars
		party_box.queue_redraw()
	var tp: int = g.talents.available(inv.level)
	talent_label.text = "TALENTS (%d)" % tp if tp > 0 else "TALENTS"
	potion_count.text = str(inv.on_belt("potion"))
	tonic_count.text = str(inv.on_belt("tonic"))
	# the ring shows the size he would drink now
	var sip: String = inv.next_drink("potion", g.max_hp() - g.hero_hp, g.skills.heal_factor())
	var dram: String = inv.next_drink("tonic", g.max_mp() - g.hero_mp)
	potion_art.texture = g.item_icon(sip if sip != "" else "potion")
	tonic_art.texture = g.item_icon(dram if dram != "" else "tonic")
	salt_count.text = str(inv.salt_total())
	salt_art.modulate = Color.WHITE if inv.salt_total() > 0 and not g.hero_dead else Color(0.4, 0.4, 0.4, 0.8)
	for id: String in salt_rows:
		(salt_rows[id] as Button).text = "%s   x%d" % [g.Inventory.info(id)["name"], inv.salts[id]]
		(salt_rows[id] as Button).disabled = inv.salts[id] <= 0
	refresh_light()
	var busy: bool = g.potion_cd > 0.0 or g.hero_dead
	potion_art.modulate = Color.WHITE if sip != "" and not busy else Color(0.4, 0.4, 0.4, 0.8)
	tonic_art.modulate = Color.WHITE if dram != "" and not busy else Color(0.4, 0.4, 0.4, 0.8)
	for id: String in ability_buttons:
		var cl: float = g.abilities.left(id)
		var full: float = g.abilities.cooldown_of(id)
		var short: bool = g.hero_mp < g.abilities.mana_cost(id)
		if id == "bind_drowned" and g.crew.up():   # T139b: while he is up the ring is his pool: its cooldown, no mana
			cl = g.crew.pool_cd
			full = float(g.crew.spec()["pool_cd"])
			short = false
		var sw: TextureProgressBar = sweeps[id]
		sw.value = clampf(cl / maxf(0.01, full), 0.0, 1.0) if cl > 0.0 else 0.0
		if id == "bind_drowned":   # T139: the rim is lit while his pool is open
			sw.modulate = Color(0.7, 1.6, 1.4) if g.crew.pool_t > 0.0 else Color.WHITE
		var fl = rings[id].get_meta("flash") if rings[id].has_meta("flash") else null
		if not (fl is Tween and (fl as Tween).is_running()):
			rings[id].modulate = Color(0.55, 0.6, 0.85, 0.85) if short or g.hero_dead else Color.WHITE
	var stacks: int = g.abilities.power
	for k in runes.size():
		(runes[k] as TextureRect).texture = RuneOn if k < stacks else RuneOff
	boss_box.visible = false
	for m: Dictionary in g.monsters:
		if m["boss"] and m["alive"] and m["engaged"]:
			var mt: Dictionary = g.MonsterTypes.TYPES[m["type"]]
			boss_box.visible = true
			boss_name.text = mt["name"] + ("  (enraged)" if m["enraged"] else "")
			boss_fill.size.x = (BOSS_W - 28.0) * clampf(float(m["hp"]) / float(m["maxhp"]), 0.0, 1.0)


# ---------------------------------------------------------------- helpers
func font(file: String) -> Font:
	if not _font.has(file):
		_font[file] = load("res://fonts/" + file)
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
	r.texture = load("res://" + path)
	r.modulate = tint
	r.mouse_filter = Control.MOUSE_FILTER_IGNORE
	into.add_child(r)
	r.position = pos
	if sz != Vector2.ZERO:
		r.size = sz
	return r


func flat_button(rect: Rect2) -> Button:
	var b := Button.new()
	b.flat = true
	b.focus_mode = Control.FOCUS_NONE
	into.add_child(b)
	b.position = rect.position
	b.size = rect.size
	return b


func gauge(rect: Rect2, fill: float, col: Color, orb := false) -> ShaderMaterial:
	var o := ColorRect.new()
	o.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var m := ShaderMaterial.new()
	m.shader = OrbShader
	m.set_shader_parameter("shape", 0 if orb else 1)
	m.set_shader_parameter("fill", fill)
	m.set_shader_parameter("colour", col)
	o.material = m
	into.add_child(o)
	o.position = rect.position
	o.size = rect.size
	return m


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
	into.add_child(l)
	l.position = pos
	if box != Vector2.ZERO:
		l.size = box
	return l
