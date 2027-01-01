extends RefCounted
# The light he carries (T211): what burns, how long it has left, and the light painter.gd is to draw round him.
# The counts and the seconds are the bag's (inventory.gd: lights, light_left), so they are saved.

const Data := preload("res://data/lights.gd")
const Inventory := preload("res://inventory.gd")
const SAVE_EVERY := 10.0

var game
var dev := ""          # Dev menu -> Hero -> Light: "", "endless" or "none"
var burning := ""      # the kind using itself up this frame ("" none)
var shining: Array = []   # armour ids that shine besides those data/items.gd gives "light" (the test: none has it yet)
var _from := {}
var _to := {}
var _k := 1.0
var _save_in := SAVE_EVERY


func _init(g) -> void:
	game = g


# Is it dark here, so that he needs a light of his own?
func wanted() -> bool:
	var def: Dictionary = game.map_def
	if def.has("mouth"):
		return true
	if not def.get("day_night", false) or not game.daynight.lamps_on():
		return false
	var zones: Array = def.get("ambience_zones", [])
	for i in mini(Data.LAMP_ZONES, zones.size()):
		if (zones[i]["rect"] as Rect2i).has_point(game.player):
			return false
	return true


func armoured() -> bool:
	var worn: String = game.inv.equipped["armour"]
	return worn in shining or bool(Inventory.info(worn).get("light", false))


# The kind that burns in the dark: the one he chose, else the cheapest he has. "" for none, or put out.
func pick() -> String:
	var inv = game.inv
	if inv.light_out:
		return ""
	if int(inv.lights[inv.light_kind]) > 0:
		return inv.light_kind
	for k: String in Data.ORDER:
		if int(inv.lights[k]) > 0:
			return k
	return ""


# Chosen from the HUD's list.
func choose(kind: String) -> void:
	game.inv.light_kind = kind
	game.inv.light_out = false
	game.inv._changed()


func put_out() -> void:
	game.inv.light_out = true
	game.inv._changed()


# The seconds left of kind's begun one, as a share of a whole one.
func share(kind: String) -> float:
	var left := float(game.inv.light_left[kind])
	return 1.0 if left <= 0.0 else clampf(left / float(Data.KINDS[kind]["burn"]), 0.0, 1.0)


func target() -> Dictionary:
	if not wanted():
		return Data.TODAY
	if armoured():
		return Data.KINDS[Data.ARMOUR]
	if dev == "none":
		return Data.NONE
	if dev == "endless":
		return Data.KINDS[game.inv.light_kind]
	var k := pick()
	return Data.NONE if k == "" else Data.KINDS[k]


func tick(delta: float) -> void:
	burning = ""
	if wanted() and dev == "" and not armoured() and not game.hero_dead:
		burning = pick()
		if burning != "":
			_burn(burning, delta)
		elif game.map_def.has("mouth") and not game.inv.told_dark and _total() == 0:
			game.inv.told_dark = true
			game.inv.save()
			game.show_banner("It is dark, and you carry nothing to see by", true)
	var t := target()
	if _to.is_empty():
		snap()
	elif t != _to:
		_from = _mixed()
		_to = t
		_k = 0.0
	_k = minf(1.0, _k + delta / Data.EASE)


# No easing: a new map, or before the first frame.
func snap() -> void:
	_to = target()
	_from = _to
	_k = 1.0


# What painter.gd draws this frame: {"reach", "strength", "colour"}.
func now() -> Dictionary:
	if _to.is_empty():
		snap()
	var out := _mixed()
	if burning != "":
		var left := float(game.inv.light_left[burning])
		if left > 0.0 and left < Data.GUTTER:
			var k := clampf((Data.GUTTER - left) / 2.0, 0.0, 1.0)
			var s := Time.get_ticks_msec() / 1000.0
			var flicker := 0.05 * sin(s * 17.0) + 0.04 * sin(s * 29.0)
			out["reach"] = float(out["reach"]) * (1.0 - k * (1.0 - Data.GUTTER_REACH - flicker))
	return out


func _mixed() -> Dictionary:
	if _k >= 1.0:
		return _to.duplicate()
	return {"reach": lerpf(_from["reach"], _to["reach"], _k), "strength": lerpf(_from["strength"], _to["strength"], _k),
		"colour": (_from["colour"] as Color).lerp(_to["colour"], _k)}


func _total() -> int:
	var n := 0
	for k: String in Data.ORDER:
		n += int(game.inv.lights[k])
	return n


func _burn(kind: String, delta: float) -> void:
	var inv = game.inv
	var left := float(inv.light_left[kind])
	if left <= 0.0:
		left = float(Data.KINDS[kind]["burn"])
		inv.light_left[kind] = left
	var before := left
	left -= delta
	inv.light_left[kind] = maxf(0.0, left)
	if before > Data.GUTTER and left <= Data.GUTTER and _total() == 1:
		game.show_banner("Your last light is guttering", true)
	if left <= 0.0:
		inv.lights[kind] = int(inv.lights[kind]) - 1
		var n := int(inv.lights[kind])
		var name: String = Data.KINDS[kind]["name"]
		game.chat_ui.say("Light", "Your %s burns out. %s left." % [name, str(n) if n > 0 else "None"], Color(0.95, 0.78, 0.45), null)
		inv._changed()
		_save_in = SAVE_EVERY
		return
	_save_in -= delta
	if _save_in <= 0.0:
		_save_in = SAVE_EVERY
		inv.save()
