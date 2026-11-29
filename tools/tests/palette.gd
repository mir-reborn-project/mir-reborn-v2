# T94b: the palette lookup is an imported resource (exported builds hold no PNG file): the preloaded texture is
# 1024x32 and uncompressed, and eight cells equal the PNG's own pixels (read with Image.load_from_file, which
# works where the tests run).
#   godot --headless --path . -s tools/tests/palette.gd
extends SceneTree
func _initialize() -> void:
	var fails := 0
	var tex: Texture2D = load("res://tiles/palette_lut.png")
	var img: Image = tex.get_image()
	if img.is_compressed():
		img.decompress()
	var raw := Image.load_from_file(ProjectSettings.globalize_path("res://tiles/palette_lut.png"))
	if tex == null or img.get_width() != 1024 or img.get_height() != 32:
		print("FAIL palette: size %s" % [img.get_size()]); fails += 1
	if tex is CompressedTexture2D and tex.get_image().is_compressed():
		print("FAIL palette: texture is VRAM-compressed"); fails += 1
	for p in [Vector2i(0, 0), Vector2i(1, 0), Vector2i(33, 5), Vector2i(100, 7), Vector2i(517, 20), Vector2i(800, 31), Vector2i(1023, 31), Vector2i(1023, 0)]:
		var a := img.get_pixelv(p)
		var b := raw.get_pixelv(p)
		if a.to_html(false) != b.to_html(false):
			print("FAIL palette: cell %s is %s, the PNG has %s" % [p, a.to_html(false), b.to_html(false)]); fails += 1
	if fails == 0:
		print("PASS palette")
	quit(1 if fails else 0)
