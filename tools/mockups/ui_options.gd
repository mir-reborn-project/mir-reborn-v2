# Renders the three UI style mock-ups (owner request 2026-11-19) over the live
# world: <style>_select.png (start screen) and <style>_hud.png (in game) into
# $SHOT_DIR (default /tmp). Touches no save file.
#   SHOT_DIR=/tmp/shots xvfb-run -s "-screen 0 1280x720x24" godot --path . \
#     --rendering-driver opengl3 --resolution 1280x720 -s tools/mockups/ui_options.gd
extends SceneTree

const Preview := preload("res://tools/mockups/ui_preview.gd")
const STYLES := ["ember", "driftwood", "basalt"]
# start-screen backdrops: tile and time of day (0 midnight, 0.5 noon)
const SCENES := {"ember": [Vector2i(20, 62), 0.92], "driftwood": [Vector2i(16, 66), 0.79],
	"basalt": [Vector2i(60, 61), 0.03]}
const HUD_SPOT := Vector2i(24, 55)
const HUD_STATE := {"hp": 64, "hp_max": 100, "mp": 13, "mp_max": 30, "xp": 0.58, "level": 7,
	"potions": 4, "tonics": 2, "power": "Fury", "stacks": 3, "stacks_max": 5,
	"quest": "The Den Mother — find her lair in the woods (0/1)",
	"chat": [["Odric: Salt-fish, fresh off the boats! Cheap as tide.", Color(0.92, 0.88, 0.8)],
		["You picked up 12 gold.", Color(0.95, 0.8, 0.45)],
		["Fury 3 — your Cleave strikes harder.", Color(1.0, 0.6, 0.3)],
		["A fox is slain. +18 experience.", Color(0.75, 0.85, 0.7)]],
	"skills": [{"name": "Cleave", "cd": 0.0, "power": true}, {"name": "Iron Skin", "cd": 0.45},
		{"name": "Shoulder Rush", "cd": 0.0}]}

var g
var t := 0.0
var steps := []
var i := 0
var phase := 0
var next_at := 1.5
var layer: CanvasLayer
var preview: Control
var old_hud: CanvasLayer
var foxes := []


func _initialize() -> void:
	g = load("res://main.tscn").instantiate()
	root.add_child(g)
	g.daynight.paused = true
	g.god_mode = true
	layer = CanvasLayer.new()
	layer.layer = 20
	root.add_child(layer)
	for s in STYLES:
		steps.append(["select", s])
	for s in STYLES:
		steps.append(["hud", s])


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


func hero_visible(v: bool) -> void:
	g.hero.visible = v
	for pair in g.actor_shadows:
		if pair[0] == g.hero:
			pair[1].visible = v


func _process(delta: float) -> bool:
	t += delta
	if t < next_at:
		return false
	if i >= steps.size():
		quit(0)
		return true
	var kind: String = steps[i][0]
	var style: String = steps[i][1]
	if old_hud == null:
		for c in g.get_children():
			if c is CanvasLayer and c.layer == 10:
				old_hud = c
	if phase == 0:
		if preview != null:
			preview.queue_free()
			preview = null
		g.set_process(true)
		if kind == "select":
			put(SCENES[style][0])
			g.daynight.time = SCENES[style][1]
		else:
			g.daynight.time = 0.5
			if foxes.is_empty():
				put(HUD_SPOT)
				g.inv.equipped["armour"] = "studded_leather"   # set directly: no save
				g.inv.equipped["weapon"] = "ashwood_sabre"
				g.inv.changed.emit()
				var m: Dictionary = g.spawn_monster("fox", HUD_SPOT + Vector2i(2, 1), true)
				m["maxhp"] = 1000
				m["hp"] = 620
				foxes.append(m)
				g.attack_target = foxes[0]
		phase = 1
		next_at = t + 1.6
		return false
	if phase == 1:
		preview = Preview.new(g)
		layer.add_child(preview)
		if kind == "select":
			g.set_process(false)   # freeze the world; only the scenery stays in the shot
			hero_visible(false)
			old_hud.visible = false
			g.overlay.visible = false
			g.fx_layer.visible = false
			for list in [g.npcs, g.monsters]:
				for n: Dictionary in list:
					n["spr"].visible = false
					for pair in g.actor_shadows:
						if pair[0] == n["spr"]:
							pair[1].visible = false
			preview.build_select(style, 1)
		else:
			hero_visible(true)
			old_hud.visible = true
			g.overlay.visible = true
			g.fx_layer.visible = true
			for list in [g.npcs, g.monsters]:
				for n: Dictionary in list:
					n["spr"].visible = true
			for n in [g.title_label, g.hp_label, g.quest_label, g.potion_button, g.bag_button,
					g.talent_button, g.ability_row, g.banner]:
				n.visible = false
			for c in old_hud.get_children():
				if c is Button and c.text == "Dev":
					c.visible = false
			preview.build_hud(style, HUD_STATE)
		phase = 2
		next_at = t + 0.5
		return false
	snap("%s_%s" % [style, kind])
	i += 1
	phase = 0
	next_at = t + 0.1
	return false
