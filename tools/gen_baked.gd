# T151: bakes a map's ground array, wall atlas and decal atlas, which world.gd otherwise builds at run time
# as RGBA8 (an export template can't compress): tiles/baked/<map>_grounds.png (a 4-wide grid of 384 px
# layers, imported as a VRAM-compressed, mipmapped Texture2DArray by its committed .import),
# <map>_walls.png and <theme>_decals.png (imported as VRAM-compressed textures by the project's defaults),
# and data/baked.gd, what each holds; world.gd uses a bake only while the map still holds exactly that.
# T175: <map>_past.png holds every tree, bush and rock past the map's edge and its shadow (the map's "past"), so a strip
# of them is one draw call; without it each is drawn from its own picture.
# Run it after any change to a baked map's grounds, blocks or decals, or to their PNGs, then import:
#   godot --headless --path . -s tools/gen_baked.gd && godot --headless --path . --import
extends SceneTree

const MAPS := ["saltmere"]     # the maps whose areas were over the phone budget (T151)
const COLS := 4
const OUT := "res://tiles/baked/"
var g
var done := false


func _initialize() -> void:
	g = load("res://main.tscn").instantiate()
	root.add_child(g)


# An untyped array of strings (var_to_str writes a typed one as a constructor, not a constant).
func plain(list) -> Array:
	var a := []
	for v in list:
		a.append(str(v))
	return a


# T175: the pictures of the map's "past" in rows, tallest first, each on whole 4x4 blocks with 4 px round it. Its cells.
func pack_past(path: String) -> Dictionary:
	var stems := {}
	for one: Array in g.world.past["things"]:
		for stem: String in [one[0], g.world.past_shadow_stem(one[0])]:
			if g.ttex(stem) != null:
				stems[stem] = g.ttex(stem).get_image()
	var names: Array = stems.keys()
	names.sort_custom(func(a: String, b: String) -> bool: return [-stems[a].get_height(), a] < [-stems[b].get_height(), b])
	var cells := {}
	var at := Vector2i.ZERO
	var row := 0
	for stem: String in names:
		var im: Image = stems[stem]
		var need := Vector2i(ceili((im.get_width() + 4) / 4.0) * 4, ceili((im.get_height() + 4) / 4.0) * 4)
		if at.x + need.x > 2048:
			at = Vector2i(0, at.y + row)
			row = 0
		row = maxi(row, need.y)
		cells[stem] = [at.x, at.y, im.get_width(), im.get_height()]
		at.x += need.x
	var sheet := Image.create(2048, at.y + row, false, Image.FORMAT_RGBA8)
	for stem: String in names:
		var im: Image = stems[stem]
		if im.is_compressed():
			im.decompress()
		im.clear_mipmaps()
		im.convert(Image.FORMAT_RGBA8)
		sheet.blit_rect(im, Rect2i(Vector2i.ZERO, im.get_size()), Vector2i(cells[stem][0], cells[stem][1]))
	sheet.save_png(ProjectSettings.globalize_path(path))
	print("baked %s: %d pictures, %dx%d" % [path, cells.size(), sheet.get_width(), sheet.get_height()])
	return cells


func _process(_delta: float) -> bool:
	if done:
		return true
	done = true
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(OUT))
	var grounds := {}
	var walls := {}
	var decals := {}
	var past := {}
	g.world.baking = true
	for id: String in MAPS:
		g.load_map(id, "S")
		# the ground layers as one RGB grid, COLS wide (every side within 2048 px); spare cells repeat layer 0
		var layers: Array[Image] = g.world.splat_layers()
		var n := layers.size()
		var rows := ceili(n / float(COLS))
		var px: int = g.world.GROUND_LAYER_PX
		var sheet := Image.create(px * COLS, px * rows, false, Image.FORMAT_RGB8)
		for i in COLS * rows:
			var img: Image = layers[i if i < n else 0].duplicate()
			img.clear_mipmaps()
			img.convert(Image.FORMAT_RGB8)
			sheet.blit_rect(img, Rect2i(0, 0, px, px), Vector2i((i % COLS) * px, (i / COLS) * px))
		var path: String = OUT + id + "_grounds.png"
		sheet.save_png(ProjectSettings.globalize_path(path))
		var imp := FileAccess.open(ProjectSettings.globalize_path(path + ".import"), FileAccess.WRITE)
		imp.store_string("[remap]\n\nimporter=\"2d_array_texture\"\ntype=\"CompressedTexture2DArray\"\n\n[params]\n\n" +
			"compress/mode=2\nmipmaps/generate=true\nmipmaps/limit=-1\nslices/horizontal=%d\nslices/vertical=%d\n" % [COLS, rows])
		imp.close()
		grounds[id] = {"path": path, "names": plain(g.ground_names)}
		print("baked %s: %d grounds, %dx%d" % [path, n, sheet.get_width(), sheet.get_height()])
		if g.world.wall_atlas != null:
			path = OUT + id + "_walls.png"
			g.world.wall_atlas.get_image().save_png(ProjectSettings.globalize_path(path))
			var names: Array = g.world.wall_cells.keys()
			names.sort_custom(func(a, b) -> bool: return g.world.wall_cells[a] < g.world.wall_cells[b])
			walls[id] = {"path": path, "names": plain(names)}
			print("baked %s: %d textures" % [path, names.size()])
		var tid: String = g.theme["id"]
		if g.theme.get("atlas") != null and not decals.has(tid):
			path = OUT + tid + "_decals.png"
			(g.theme["atlas"] as Texture2D).get_image().save_png(ProjectSettings.globalize_path(path))
			decals[tid] = {"path": path, "paths": plain(g.world.decal_paths)}
			print("baked %s: %d textures" % [path, g.world.decal_paths.size()])
		if not g.world.past.is_empty():
			path = OUT + id + "_past.png"
			past[id] = {"path": path, "cells": pack_past(path)}
	var f := FileAccess.open("res://data/baked.gd", FileAccess.WRITE)
	f.store_string("# Generated by tools/gen_baked.gd (T151): never edit by hand. What each bake in tiles/baked/ holds;\n" +
		"# world.gd uses a bake only while its map (or theme) still holds exactly these.\n")
	f.store_string("const GROUNDS := %s\nconst WALLS := %s\nconst DECALS := %s\n" % [var_to_str(grounds), var_to_str(walls), var_to_str(decals)])
	f.store_string("# T175: each picture's place in the sheet of what stands past the edge (x, y, w, h)\nconst PAST := %s\n" % var_to_str(past))
	f.close()
	quit(0)
	return true
