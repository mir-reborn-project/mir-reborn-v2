extends Control
# The merchant's trade panel, built in code like the bag (inventory_ui.gd).
# Left: his wares (data/items.gd SHOP_STOCK, only those your level allows) with
# prices. Right: your bag; tap an item to see what he pays for it. One button
# buys or sells the selected item.

const UITheme := preload("res://ui_theme.gd")
const Inventory := preload("res://inventory.gd")
const InventoryUI := preload("res://inventory_ui.gd")
const GOLD := Color(1.0, 0.82, 0.35)

var inv
var title_label: Label
var gold_label: Label
var status_label: Label      # why the selected ware can't be bought (red)
var notice_label: Label      # what just happened (green, fades)
var details: RichTextLabel
var action_button: Button
var stock_buttons: Array[Button] = []
var stock_prices: Array[Label] = []
var bag_buttons: Array[Button] = []
var selected := {}            # {"buy": stock index} or {"sell": bag index}
var tab := "wares"            # "wares" or "sold" (buy-back)
var wares_tab: Button
var sold_tab: Button
var sold_buttons: Array[Button] = []
var sold_prices: Array[Label] = []
var notice_t := 0.0
var sound: Node             # main.gd's sound player (T40): coins on a trade


func setup(inventory) -> void:
	inv = inventory
	inv.changed.connect(refresh)
	_build()
	refresh()


func open(merchant_name: String) -> void:
	title_label.text = merchant_name
	selected = {}
	tab = "wares"
	notice_label.text = ""
	visible = true
	refresh()


# Shared look with the bag panel.
func _label(text: String, pos: Vector2, font_size := 22, col := Color(0.86, 0.82, 0.76)) -> Label:
	var l := Label.new()
	l.text = text
	l.position = pos
	l.add_theme_font_size_override("font_size", font_size)
	if font_size >= 26:
		l.theme_type_variation = "Heading"
	l.add_theme_color_override("font_color", col)
	add_child(l)
	return l


func _button(text: String, pos: Vector2, sz: Vector2, cb: Callable) -> Button:
	var b := Button.new()
	b.text = text
	b.position = pos
	b.size = sz
	b.focus_mode = Control.FOCUS_NONE
	b.add_theme_font_size_override("font_size", 22)
	b.pressed.connect(cb)
	add_child(b)
	return b


func _slot_button(pos: Vector2, cb: Callable, sz := Vector2(80, 80)) -> Button:
	var b := _button("", pos, sz, cb)
	b.theme_type_variation = "SlotButton"
	b.expand_icon = true
	b.icon_alignment = HORIZONTAL_ALIGNMENT_CENTER
	b.vertical_icon_alignment = VERTICAL_ALIGNMENT_CENTER
	return b


func _build() -> void:
	position = Vector2(240, 70)
	size = Vector2(800, 560)
	var bg := Panel.new()
	bg.size = size
	add_child(bg)
	title_label = _label("", Vector2(24, 14), 30, GOLD)
	gold_label = _label("", Vector2(560, 18), 24, GOLD)
	wares_tab = _button("Wares", Vector2(24, 54), Vector2(104, 38), _set_tab.bind("wares"))
	sold_tab = _button("Sold", Vector2(134, 54), Vector2(104, 38), _set_tab.bind("sold"))
	for t in [wares_tab, sold_tab]:
		t.add_theme_font_size_override("font_size", 18)
	_label("Sell from your bag", Vector2(330, 62), 20, Color(0.6, 0.56, 0.5))

	# One slot per ware in the whole list; refresh() shows only the ones this
	# hero's level allows. Six columns so eighteen wares fit left of the bag, over the text (T211: sixteen).
	for k in Inventory.Items.SHOP_STOCK.size():
		var pos := Vector2(24 + (k % 6) * 51, 96 + (k / 6) * 74)
		stock_buttons.append(_slot_button(pos, _select.bind({"buy": k}), Vector2(50, 50)))
		var price := _label("", pos + Vector2(0, 51), 16, GOLD)
		price.size = Vector2(50, 20)
		price.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		stock_prices.append(price)

	# Buy-back cells sit where the wares do; only one of the two sets shows.
	for k in Inventory.BUYBACK_MAX:
		var pos := Vector2(24 + k * 76, 96)
		sold_buttons.append(_slot_button(pos, _select.bind({"back": k}), Vector2(68, 68)))
		var price := _label("", pos + Vector2(0, 70), 16, GOLD)
		price.size = Vector2(68, 20)
		price.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		sold_prices.append(price)

	for k in Inventory.BAG_SIZE:
		var pos := Vector2(330 + (k % 5) * 88, 96 + (k / 5) * 88)
		bag_buttons.append(_slot_button(pos, _select.bind({"sell": k})))

	details = RichTextLabel.new()
	details.bbcode_enabled = true
	details.scroll_active = false
	details.position = Vector2(24, 318)
	details.size = Vector2(296, 144)
	details.add_theme_font_size_override("normal_font_size", 18)
	details.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(details)
	status_label = _label("", Vector2(24, 442), 18, Color(1.0, 0.5, 0.35))
	notice_label = _label("", Vector2(330, 452), 20, Color(0.75, 0.9, 0.6))
	action_button = _button("Buy", Vector2(24, 470), Vector2(200, 64), _on_action)
	_button("Close", Vector2(650, 470), Vector2(126, 64), func(): visible = false)


func _set_tab(t: String) -> void:
	tab = t
	selected = {}
	refresh()


func _select(sel: Dictionary) -> void:
	selected = sel
	refresh()


# The wares this hero's level allows, in stock order.
func wares() -> Array:
	return Inventory.Items.ware_ids(inv.level) if inv != null else []


func selected_id() -> String:
	if selected.has("buy"):
		var list := wares()
		return list[selected["buy"]] if selected["buy"] < list.size() else ""
	if selected.has("back"):
		var b: int = selected["back"]
		return inv.sold[b]["item"] if b < inv.sold.size() else ""
	if selected.has("sell"):
		var k: int = selected["sell"]
		return inv.bag[k] if k < inv.bag.size() else ""
	return ""


func refresh() -> void:
	if inv == null:
		return
	gold_label.text = "Gold: %d" % inv.gold
	var list := wares()
	var on_wares := tab == "wares"
	if inv.sold.is_empty() and tab == "sold":
		tab = "wares"
		on_wares = true
		selected = {}
	wares_tab.disabled = on_wares
	sold_tab.disabled = not on_wares or inv.sold.is_empty()
	for k in sold_buttons.size():
		var has: bool = not on_wares and k < inv.sold.size()
		sold_buttons[k].visible = has
		sold_prices[k].visible = has
		if has:
			sold_prices[k].text = "%dg" % int(inv.sold[k]["price"])
			_style(sold_buttons[k], inv.sold[k]["item"], selected.get("back", -1) == k)
	for k in stock_buttons.size():
		var on := on_wares and k < list.size()
		stock_buttons[k].visible = on
		stock_prices[k].visible = on
		if on:
			stock_prices[k].text = "%dg" % Inventory.buy_price(list[k])
			_style(stock_buttons[k], list[k], selected.get("buy", -1) == k)
	for k in bag_buttons.size():
		var id: String = inv.bag[k] if k < inv.bag.size() else ""
		_style(bag_buttons[k], id, selected.get("sell", -1) == k, inv.count_at(k) if id != "" else 1)
	status_label.text = ""
	var id := selected_id()
	if id == "":
		selected = {}
		details.text = "[color=#9a9288]\"Coin for goods, goods for coin. Have a look.\"[/color]"
		action_button.text = "Buy"
		action_button.disabled = true
		return
	var text := InventoryUI.describe(id)
	var slot: String = Inventory.info(id)["slot"]
	var worn: String = inv.equipped.get(slot, "")
	if worn != "" and worn != id:
		text += "\n[color=#9a9288]Wearing:[/color] " + InventoryUI.describe(worn, true)
	if selected.has("buy"):
		var why: String = inv.cannot_buy(id)
		if slot == "potion":
			text += "\n[color=#9a9288]On your belt: %d / %d[/color]" % [inv.potions, Inventory.BELT_MAX]
		if slot == "tonic":
			text += "\n[color=#9a9288]On your belt: %d / %d[/color]" % [inv.tonics, Inventory.TONIC_MAX]
		if slot == "light":
			var k: String = Inventory.info(id)["light"]
			text += "\n[color=#9a9288]%s\nYou carry: %d / %d[/color]" % [Inventory.info(id)["text"], inv.lights[k], Inventory.Lights.MAX[k]]
		if slot == "salt":
			text += "\n[color=#9a9288]%s\nOn your belt: %d / %d[/color]" % [Inventory.info(id)["text"], inv.salts[id], Inventory.SALT_MAX]
		action_button.text = "Buy  %dg" % Inventory.buy_price(id)
		action_button.disabled = why != ""
		status_label.text = why
	elif selected.has("back"):
		var why: String = inv.cannot_buy_back(selected["back"])
		action_button.text = "Buy back  %dg" % int(inv.sold[selected["back"]]["price"])
		action_button.disabled = why != ""
		status_label.text = why
	else:
		action_button.text = "Sell  +%dg" % Inventory.sell_price(id)
		action_button.disabled = false
	details.text = text


func _style(b: Button, id: String, is_selected: bool, n: int = 1) -> void:
	InventoryUI.count_mark(b, n)
	b.icon = InventoryUI.icon_of(id)
	var col := Inventory.rarity_color(id) if id != "" else Color(0.3, 0.26, 0.22)
	if is_selected:
		col = Color.WHITE
	for state in ["normal", "hover", "pressed", "disabled"]:
		b.add_theme_stylebox_override(state, UITheme.slot_style(col, is_selected))
	UITheme.rarity_rim(b, id)


func _on_action() -> void:
	var id := selected_id()
	if id == "":
		return
	if selected.has("buy"):
		if inv.buy(id):
			_coins()
			_notice("Bought %s." % Inventory.info(id)["name"])
	elif selected.has("back"):
		if inv.buy_back(selected["back"]):
			selected = {}
			_coins()
			_notice("Bought back %s." % Inventory.info(id)["name"])
	else:
		var paid: int = inv.sell(selected["sell"])
		selected = {}
		if paid > 0:
			_coins()
			_notice("Sold %s for %d gold." % [Inventory.info(id)["name"], paid])
	refresh()


func _coins() -> void:
	if sound != null:
		sound.play("coins")


func _notice(text: String) -> void:
	notice_label.text = text
	notice_label.modulate.a = 1.0
	notice_t = 3.0


func _process(delta: float) -> void:
	if notice_t > 0.0:
		notice_t -= delta
		notice_label.modulate.a = clampf(notice_t, 0.0, 1.0)
