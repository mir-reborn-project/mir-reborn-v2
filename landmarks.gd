# T137: a dungeon floor's landmark rooms (tools/gen_dungeon.py LANDMARKS -> each floor's "landmarks" in data/dungeons.gd:
# id, name, lore, rect, chests, roll). The first time on a visit that the hero walks into one, the banner gives its name
# and its line of lore; a chest (the room's `C` prop, "coffer") opens when he stands beside it: a roll from data/items.gd
# CHESTS (a tier up on the floor's own loot), shut again after the floor's "floor_respawn", by floor_clock, as its
# monsters come back (not saved); an opened chest shows its lid up (T145). Its elite is the floor's "elite_tiles" (world.gd files it as a guard: always elite).
extends RefCounted

const Items := preload("res://data/items.gd")
const LORE_TIME := 5.0   # s the banner holds a landmark's name and lore

var game
var at_map := ""
var seen := {}      # landmark id -> true, this visit
var opened := {}    # "map:x,y" -> floor_clock() when it was opened


func _init(g) -> void:
	game = g


# Each frame (main.gd _process).
func tick() -> void:
	if game.map_id != at_map:
		at_map = game.map_id
		seen.clear()
	var marks: Array = game.map_def.get("landmarks", [])
	if marks.is_empty() or game.hero_dead:
		return
	var t: Vector2i = game.player
	for mk: Dictionary in marks:
		if not seen.has(mk["id"]) and (mk["rect"] as Rect2i).has_point(t):
			seen[mk["id"]] = true
			game.show_banner("%s\n%s" % [mk["name"], lore_lines(str(mk["lore"]))])
			game.banner_t = LORE_TIME
		for c: Vector2i in mk["chests"]:
			if game.cheb(c - t) <= 1 and is_shut(c):
				open_chest(c, str(mk["roll"]))
			show_chest(c)


# T145: an opened chest shows its lid thrown back (prop "coffer_open", rendered with the shut "coffer") until it shuts
# again; its sector's build_prop makes the shut one, so the look is set here each frame.
func show_chest(c: Vector2i) -> void:
	var spr: Sprite2D = game.props_by_tile.get(c)
	if spr == null:
		return
	var list: Array = game.world.theme_props("coffer" if is_shut(c) else "coffer_open")
	if list.is_empty() or list.has(spr.texture):
		return
	var tex: Texture2D = list[0]
	spr.texture = tex
	var anchor = game.sprite_anchor(tex)
	if anchor != null:
		spr.offset = -anchor
		spr.scale = Vector2.ONE / game.sprite_scale(tex)


# The lore broken into lines of LORE_LINE characters or fewer, so the banner stays on a phone's screen.
const LORE_LINE := 40
func lore_lines(text: String) -> String:
	var lines: Array[String] = [""]
	for w: String in text.split(" "):
		if lines[-1] != "" and lines[-1].length() + 1 + w.length() > LORE_LINE:
			lines.append("")
		lines[-1] += (" " if lines[-1] != "" else "") + w
	return "\n".join(lines)


func key(c: Vector2i) -> String:
	return "%s:%d,%d" % [game.map_id, c.x, c.y]


func is_shut(c: Vector2i) -> bool:
	return not opened.has(key(c)) or game.floor_clock() - float(opened[key(c)]) > float(game.map_def.get("floor_respawn", 180.0))


# The roll, laid on the floor round the chest as a monster's loot is (main.gd drop_loot).
func open_chest(c: Vector2i, roll: String) -> void:
	opened[key(c)] = game.floor_clock()
	var drops: Array = []
	for e: Dictionary in Items.CHESTS.get(roll, []):
		if randf() >= float(e["chance"]):
			continue
		if e.has("gold"):
			drops.append({"id": "gold", "gold": randi_range(e["gold"][0], e["gold"][1])})
		elif e.has("item"):
			drops.append({"id": e["item"], "gold": 0})
		elif e.has("one_of"):
			var pool: Array = e["one_of"]
			drops.append({"id": Items.own(pool[randi() % pool.size()], game.inv.hero_class), "gold": 0})
		elif e.has("stone"):
			drops.append({"id": game.stones.roll(str(e["stone"])), "gold": 0})
	var spots: Array[Vector2i] = game.drop_spots(c, drops.size())
	for i in drops.size():
		var d: Dictionary = drops[i]
		d["tile"] = spots[i]
		d["age"] = 0.0
		game.ground_items.append(d)
	game.sound.play("coins", c)
