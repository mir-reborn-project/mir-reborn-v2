# T211: the light he carries (light.gd, data/lights.gd): what painter.gd sends, how long a candle lasts, where none burns,
# putting it out, the save, loot, armour that shines, and the 24 lights with the party.
#   godot --headless --path . --fixed-fps 60 -s tools/tests/light.gd
extends SceneTree

const Data := preload("res://data/lights.gd")
const Items := preload("res://data/items.gd")
const Interiors := preload("res://data/interiors.gd")

var g
var t := 0.0
var done := false
var fails: Array[String] = []


func _initialize() -> void:
	g = load("res://main.tscn").instantiate()
	root.add_child(g)


func check(ok: bool, what: String) -> void:
	print(("ok   " if ok else "FAIL ") + what)
	if not ok:
		fails.append(what)


func _process(delta: float) -> bool:
	t += delta
	if t < 0.3 or done:
		return false
	done = true
	var SaveFile := preload("res://savefile.gd")
	var was: Dictionary = SaveFile.read(g.inv.SAVE_PATH)      # the suite's tests share one save: put it back
	run()
	if was.is_empty():
		DirAccess.remove_absolute(g.inv.SAVE_PATH)
	else:
		SaveFile.write(g.inv.SAVE_PATH, was)
	if fails.is_empty():
		print("PASS light")
		quit(0)
	else:
		print("FAIL light: ", ", ".join(fails))
		quit(1)
	return false


# The hero's light as the lighting pass gets it: [radius before zoom, strength, colour], and how many lights there are.
func sent() -> Dictionary:
	g.camera.position = g.grid_to_screen(g.draw_grid)
	g.camera.force_update_scroll()
	g.painter.update_lights()
	var ls: PackedVector4Array = g.light_mat.get_shader_parameter("lights")
	var cs: PackedVector4Array = g.light_mat.get_shader_parameter("colors")
	return {"reach": ls[0].z / g.camera.zoom.x, "strength": ls[0].w, "colour": Color(cs[0].x, cs[0].y, cs[0].z), "count": g.light_mat.get_shader_parameter("count")}


func is_as(s: Dictionary, want: Dictionary, times := 1.0) -> bool:
	return absf(s["reach"] - want["reach"]) < 0.5 and absf(s["strength"] - want["strength"] * times) < 0.001 and (s["colour"] as Color).is_equal_approx(want["colour"])


func burn(secs: float) -> void:
	g.light.tick(secs)


func fresh() -> void:
	var inv = g.inv
	inv.lights = Data.START.duplicate()
	inv.light_left = {"candle": 0.0, "glim": 0.0, "deep": 0.0}
	inv.light_kind = "candle"
	inv.light_out = false
	inv.told_dark = false
	inv.equipped["armour"] = ""


func run() -> void:
	var inv = g.inv
	var I = g.Inventory
	inv.hero_class = "sellsword"
	g.daynight.paused = true
	fresh()
	check(inv.lights == {"candle": 5, "glim": 0, "deep": 0}, "a new hero has five candles")

	# by day, in town, in a room: nothing burns, today's light
	g.daynight.time = 0.5
	g.load_map("saltmere", "S")
	burn(100.0)
	check(g.light.burning == "" and inv.light_left["candle"] == 0.0, "none burns by day")
	check(is_as(sent(), Data.TODAY) or g.daynight.ambient() == Color.WHITE, "by day as it was")
	g.daynight.time = 0.0
	g.light.snap()
	burn(100.0)
	check(g.light.burning == "" and inv.light_left["candle"] == 0.0 and is_as(sent(), Data.TODAY), "none burns in the walled town at night")
	g.load_map(Interiors.LIST.keys()[0], "S")
	burn(100.0)
	check(g.light.burning == "" and inv.light_left["candle"] == 0.0 and not g.light.wanted(), "none burns in a room")

	# in a dungeon: a candle sends what was sent before
	g.load_map("warrens", "S")
	var hero_times: float = 1.0 if g.crystals.look.is_empty() else g.crystals.HERO
	burn(0.1)
	check(g.light.burning == "candle" and is_as(sent(), Data.TODAY, hero_times), "a lit candle is today's light")
	burn(Data.KINDS["candle"]["burn"] - 1.0)
	check(inv.lights["candle"] == 5 and g.light.now()["reach"] < 360.0, "its last seconds gutter")
	burn(1.0)
	check(inv.lights["candle"] == 4 and inv.light_left["candle"] == 0.0, "one lasts 330 s")
	burn(0.1)
	check(g.light.burning == "candle" and inv.light_left["candle"] > 329.0, "the next lights itself")

	# the save keeps what is left
	burn(30.0)
	inv.save()
	var left := float(inv.light_left["candle"])
	fresh()
	inv.load_save()
	check(inv.lights["candle"] == 4 and absf(float(inv.light_left["candle"]) - left) < 0.01, "the save keeps what is left (%.1f)" % left)

	# chosen, then the cheapest
	inv.lights = {"candle": 1, "glim": 1, "deep": 0}
	g.light.choose("glim")
	burn(0.1)
	check(g.light.burning == "glim", "the chosen kind burns")
	burn(1900.0)
	burn(0.1)
	check(inv.lights["glim"] == 0 and g.light.burning == "candle", "then the cheapest he has")

	# put out holds; nothing at all is dim, and said once
	g.light.put_out()
	burn(1.0)
	g.load_map("warrens", "S")
	burn(1.0)
	check(g.light.burning == "" and is_as(sent(), Data.NONE, hero_times), "Put it out holds")
	g.light.choose("candle")
	burn(1.0)
	check(g.light.burning == "candle", "until he lights one again")
	inv.lights = {"candle": 0, "glim": 0, "deep": 0}
	inv.told_dark = false
	burn(1.0)
	check(inv.told_dark and is_as(sent(), Data.NONE, hero_times), "with none he sees the next tile, and is told")

	# armour that shines burns nothing
	fresh()
	g.light.shining = ["padded_tunic"]
	inv.equipped["armour"] = "padded_tunic"
	g.light.snap()
	burn(500.0)
	check(inv.lights["candle"] == 5 and g.light.burning == "" and is_as(sent(), Data.KINDS[Data.ARMOUR], hero_times), "shining armour burns nothing")
	g.light.shining = []
	inv.equipped["armour"] = ""

	# an old save
	fresh()
	inv.save()
	var data: Dictionary = g.inv.SaveFile.read(g.inv.SAVE_PATH)
	for key in ["lights", "light_left", "light_kind", "light_out", "told_dark"]:
		data.erase(key)
	g.inv.SaveFile.write(g.inv.SAVE_PATH, data)
	inv.lights["candle"] = 0
	inv.load_save()
	check(inv.lights["candle"] == 5, "an old save has five")

	# the belt and the shop
	inv.lights["candle"] = 20
	inv.gold = 1000
	check(not inv.add("light_candle") and inv.cannot_buy("light_candle") != "", "the 21st candle is refused")
	inv.lights["candle"] = 5
	check(inv.buy("light_candle") and inv.lights["candle"] == 6 and inv.gold == 996, "bought a candle for 4")
	var low := Items.ware_ids(1)
	check("light_candle" in low and not "light_glim" in low and "light_glim" in Items.ware_ids(7) and "light_deep" in Items.ware_ids(11), "Odric sells them from levels 1, 7 and 11")
	for deep in [false, true]:
		for rarity in ["common", "magic", "rare"]:
			check(not Items.elite_pool(rarity, deep).any(func(id: String) -> bool: return id.begins_with("light_")), "no elite drops one (%s %s)" % [rarity, deep])

	# the party's candle ends come last, and the hero is always first of no more than 24
	inv.party = {"to": "warrens", "done": false, "levels": {}}
	g.load_map("warrens", "S")
	for tc: Dictionary in g.torches.duplicate():
		for i in 4:
			g.torches.append(tc.duplicate())
		break
	for m: Dictionary in g.monsters:
		m["cast"] = null
	burn(0.1)
	var s := sent()
	check(g.party.here.size() == 3 and s["count"] <= 24 and is_as(s, Data.TODAY, hero_times), "with the three: his first, %d lights" % s["count"])
