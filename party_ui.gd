extends Control
# Marta's window (T201), made as the quest-giver's (quest_ui.gd): who would come with the hero, and a button for each dungeon she
# sends them to. The word is party.gd's; she gives it at once and free.

const Data := preload("res://data/party.gd")
const Classes := preload("res://data/classes.gd")
const GOLD := Color(1.0, 0.82, 0.35)
const DIM := Color(0.6, 0.56, 0.5)
const TEXT := Color(0.86, 0.82, 0.76)

var game
var giver_label: Label
var text_label: Label
var rows: Array = []             # three of [name, class, level] Labels
var send := {}                   # dungeon id -> its Button


func setup(g) -> void:
	game = g
	position = Vector2(340, 70)     # in the middle, as every panel
	size = Vector2(600, 560)
	var bg := Panel.new()
	bg.size = size
	add_child(bg)
	giver_label = _label(Vector2(24, 14), 22, DIM)
	_label(Vector2(24, 44), 32, GOLD).text = Data.TITLE
	text_label = _label(Vector2(24, 100), 22)
	text_label.size = Vector2(552, 130)
	text_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_label(Vector2(24, 234), 18, DIM).text = "Who would come"
	for i in 3:
		var y := 260.0 + i * 34.0
		rows.append([_label(Vector2(24, y), 24), _label(Vector2(290, y), 22, DIM), _label(Vector2(460, y), 22, DIM)])
	_label(Vector2(24, 374), 18, DIM).text = "Where they wait for you"
	var x := 24.0
	for id: String in Data.DUNGEONS:
		send[id] = _button(Data.DUNGEONS[id]["name"], Vector2(x, 402), _on_send.bind(id))
		x += 292.0
	_button("Goodbye", Vector2(24, 480), close)


func _label(pos: Vector2, font_size: int, col := TEXT) -> Label:
	var l := Label.new()
	l.position = pos
	l.add_theme_font_size_override("font_size", font_size)
	if font_size >= 26:
		l.theme_type_variation = "Heading"
	l.add_theme_color_override("font_color", col)
	add_child(l)
	return l


func _button(text: String, pos: Vector2, cb: Callable) -> Button:
	var b := Button.new()
	b.text = text
	b.position = pos
	b.size = Vector2(260, 64)
	b.focus_mode = Control.FOCUS_NONE
	b.add_theme_font_size_override("font_size", 24)
	b.pressed.connect(cb)
	add_child(b)
	return b


func open(who: String) -> void:
	giver_label.text = who
	visible = true
	refresh()


func close() -> void:
	visible = false


func refresh() -> void:
	var to: String = game.party.sent_to()
	game.party.meet()
	var top: String = game.party.carries()
	text_label.text = (Data.ASK if top == "" else Data.ASK_CARRY % Data.MATES[top]["name"]) if to == "" else Data.WAITING % Data.DUNGEONS[to]["name"].replace("The ", "the ")
	var ids: Array = game.party.who()
	for i in 3:
		var m: Dictionary = Data.MATES[ids[i]]
		rows[i][0].text = m["name"]
		rows[i][1].text = Classes.find(m["class"])["name"]
		rows[i][2].text = "level %d" % game.party.level_of(ids[i])
		rows[i][2].add_theme_color_override("font_color", GOLD if ids[i] == top else DIM)
	for id: String in send:
		(send[id] as Button).disabled = id == to     # they are there already


func _on_send(id: String) -> void:
	game.party.ask(id)
	refresh()
	text_label.text = Data.WORD
