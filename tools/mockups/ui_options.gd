# Renders the chosen UI mock-up (owner, 2026-11-19) over the live world:
# select.png (start screen at dusk on the docks) and hud.png (a fight in the
# plaza at noon) into $SHOT_DIR (default /tmp). Touches no save file.
#   SHOT_DIR=/tmp/shots xvfb-run -s "-screen 0 1280x720x24" godot --path . \
#     --rendering-driver opengl3 --resolution 1280x720 -s tools/mockups/ui_options.gd
extends SceneTree

const Preview := preload("res://tools/mockups/ui_preview.gd")
const SELECT_SPOT := Vector2i(16, 66)
const SELECT_TIME := 0.79      # dusk (0 midnight, 0.5 noon)
const HUD_SPOT := Vector2i(24, 55)
const HUD_STATE := {"hp": 64, "hp_max": 100, "mp": 13, "mp_max": 30, "xp": 0.58, "level": 7,
	"potions": 4, "tonics": 2, "power": "Fury", "stacks": 3, "stacks_max": 5,
	"quest": "The Den Mother — find her lair in the woods (0/1)",
	"skills": [{"name": "Cleave", "cd": 0.0, "power": true}, {"name": "Iron Skin", "cd": 0.45},
		{"name": "Shoulder Rush", "cd": 0.0}]}

var g
var t := 0.0
var step := 0
var next_at := 1.6
var layer: CanvasLayer
var preview: Control
var old_hud: CanvasLayer


func _initialize() -> void:
	g = load("res://main.tscn").instantiate()
	root.add_child(g)
	g.daynight.paused = true
	g.god_mode = true
	layer = CanvasLayer.new()
	layer.layer = 20
	root.add_child(layer)
	put(SELECT_SPOT)
	g.daynight.time = SELECT_TIME


func put(p: Vector2i) -> void:
	g.player = p
	g.draw_grid = Vector2(p)
	g.target = p


func snap(name: String) -> void:
	var dir := OS.get_environment("SHOT_DIR")
	if dir.is_empty():
		dir = "/tmp"
	root.get_texture().get_image().save_png(dir.path_join(name + ".png"))
	print("saved ", name)


# Hides (or shows again) the hero, NPCs, monsters, their shadows, names and HP bars.
func actors_visible(v: bool) -> void:
	var sprites := [g.hero]
	for list in [g.npcs, g.monsters]:
		for n: Dictionary in list:
			sprites.append(n["spr"])
	for spr in sprites:
		spr.visible = v
		for pair in g.actor_shadows:
			if pair[0] == spr:
				pair[1].visible = v
	g.overlay.visible = v
	g.fx_layer.visible = v


func _process(_delta: float) -> bool:
	t += _delta
	if t < next_at:
		return false
	if old_hud == null:
		for c in g.get_children():
			if c is CanvasLayer and c.layer == 10:
				old_hud = c
	match step:
		0:   # start screen: freeze the world so only the scenery stays
			g.set_process(false)
			actors_visible(false)
			old_hud.visible = false
			preview = Preview.new(g)
			layer.add_child(preview)
			preview.build_select(0)
			next_at = t + 0.5
		1:
			snap("select")
			preview.queue_free()
			g.set_process(true)
			actors_visible(true)
			old_hud.visible = true
			for n in [g.title_label, g.hp_label, g.quest_label, g.potion_button, g.bag_button,
					g.talent_button, g.ability_row, g.banner]:
				n.visible = false
			for c in old_hud.get_children():
				if c is Button and c.text == "Dev":
					c.visible = false
			g.daynight.time = 0.5
			put(HUD_SPOT)
			g.inv.equipped["armour"] = "studded_leather"   # set directly: no save
			g.inv.equipped["weapon"] = "ashwood_sabre"
			g.inv.changed.emit()
			var m: Dictionary = g.spawn_monster("fox", HUD_SPOT + Vector2i(2, 1), true)
			m["maxhp"] = 1000
			m["hp"] = 620
			g.attack_target = m
			next_at = t + 1.6
		2:
			preview = Preview.new(g)
			layer.add_child(preview)
			preview.build_hud(HUD_STATE)
			next_at = t + 0.5
		3:
			snap("hud")
			quit(0)
			return true
	step += 1
	return false
