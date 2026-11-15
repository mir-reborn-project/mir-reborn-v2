extends Control
# Conversation window of the quest-giver (Warden Hale), built in code like the trade
# panel (shop_ui.gd). Top to bottom: giver, quest title, text, objective + progress,
# rewards (item thumbnail, gold, XP), buttons. The state comes from `quests`:
#   not started -> Accept / Decline;  in progress -> Goodbye;
#   complete -> Complete Quest;  chain finished -> farewell + Goodbye.
# Pressing Complete asks main.gd (signal) to pay out, then the next quest shows.

signal complete_requested

const Inventory := preload("res://inventory.gd")
const InventoryUI := preload("res://inventory_ui.gd")
const QuestData := preload("res://data/quests.gd")
const BG := Color(0.08, 0.065, 0.06, 0.96)
const GOLD := Color(1.0, 0.82, 0.35)
const DIM := Color(0.6, 0.56, 0.5)

var quests
var chain := "hale"      # chain of the NPC being talked to
var giver_label: Label
var title_label: Label
var text_label: Label
var objective_label: Label
var rewards_title: Label
var item_icon: TextureRect
var item_label: Label
var coin_label: Label
var accept_button: Button
var decline_button: Button
var complete_button: Button
var goodbye_button: Button
var reward_nodes: Array[Control] = []
var objective_nodes: Array[Control] = []


func setup(q) -> void:
	quests = q
	_build()


func open(c: String) -> void:
	chain = c
	visible = true
	refresh()


func close() -> void:
	visible = false


func _box(border: Color, width := 2, bg := Color(0.16, 0.13, 0.11)) -> StyleBoxFlat:
	var b := StyleBoxFlat.new()
	b.bg_color = bg
	b.border_color = border
	b.set_border_width_all(width)
	b.set_corner_radius_all(6)
	return b


func _label(text: String, pos: Vector2, font_size := 22, col := Color(0.86, 0.82, 0.76)) -> Label:
	var l := Label.new()
	l.text = text
	l.position = pos
	l.add_theme_font_size_override("font_size", font_size)
	l.add_theme_color_override("font_color", col)
	add_child(l)
	return l


func _button(text: String, pos: Vector2, cb: Callable) -> Button:
	var b := Button.new()
	b.text = text
	b.position = pos
	b.size = Vector2(240, 64)
	b.focus_mode = Control.FOCUS_NONE
	b.add_theme_font_size_override("font_size", 24)
	b.pressed.connect(cb)
	add_child(b)
	return b


func _build() -> void:
	position = Vector2(20, 70)
	size = Vector2(600, 560)
	var bg := Panel.new()
	bg.size = size
	bg.add_theme_stylebox_override("panel", _box(Color(0.42, 0.26, 0.14), 3, BG))
	add_child(bg)
	giver_label = _label("", Vector2(24, 14), 22, DIM)
	title_label = _label("", Vector2(24, 44), 32, GOLD)
	text_label = _label("", Vector2(24, 100), 22)
	text_label.size = Vector2(552, 130)
	text_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	objective_nodes.append(_label("Objective", Vector2(24, 240), 18, DIM))
	objective_label = _label("", Vector2(24, 266), 22)
	objective_nodes.append(objective_label)
	rewards_title = _label("Rewards", Vector2(24, 316), 18, DIM)
	reward_nodes.append(rewards_title)
	item_icon = TextureRect.new()
	item_icon.position = Vector2(24, 346)
	item_icon.size = Vector2(64, 64)
	item_icon.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	item_icon.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	item_icon.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(item_icon)
	reward_nodes.append(item_icon)
	item_label = _label("", Vector2(100, 364), 22)
	reward_nodes.append(item_label)
	coin_label = _label("", Vector2(24, 420), 22, GOLD)
	reward_nodes.append(coin_label)
	accept_button = _button("Accept", Vector2(24, 478), _on_accept)
	decline_button = _button("Decline", Vector2(290, 478), close)
	complete_button = _button("Complete Quest", Vector2(24, 478), func(): complete_requested.emit())
	goodbye_button = _button("Goodbye", Vector2(24, 478), close)


func _on_accept() -> void:
	quests.start(chain)
	close()


func refresh() -> void:
	if quests == null:
		return
	giver_label.text = quests.giver(chain)
	var i: int = quests.current(chain)
	var fin: bool = i < 0
	var shown: bool = not fin
	for n in reward_nodes + objective_nodes:
		n.visible = shown
	accept_button.visible = false
	decline_button.visible = false
	complete_button.visible = false
	goodbye_button.visible = true
	if fin:
		title_label.text = "Farewell"
		text_label.text = QuestData.CHAINS[chain]["farewell"]
		return
	var q: Dictionary = quests.list(chain)[i]
	title_label.text = q["title"]
	var done: bool = quests.started(chain) and quests.is_complete(chain, i)
	text_label.text = q["done_text"] if done else q["text"]
	var prog: int = quests.progress(chain, i) if quests.started(chain) else 0
	objective_label.text = "%s  %d/%d" % [q["objective"], mini(prog, int(q["n"])), int(q["n"])]
	var has_item: bool = q.has("item")
	item_icon.visible = has_item
	item_label.visible = has_item
	if has_item:
		item_icon.texture = InventoryUI.icon_of(q["item"])
		item_label.text = Inventory.Items.ITEMS[q["item"]]["name"]
		item_label.add_theme_color_override("font_color", Inventory.rarity_color(q["item"]))
	coin_label.position.y = 420 if has_item else 346
	coin_label.text = "%d gold    %d XP" % [int(q["gold"]), int(q["xp"])]
	if not quests.started(chain):
		accept_button.visible = true
		decline_button.visible = true
		goodbye_button.visible = false
	elif done:
		complete_button.visible = true
		goodbye_button.visible = false
