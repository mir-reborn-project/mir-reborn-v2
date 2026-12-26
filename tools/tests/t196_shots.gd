# T196's shots (not in run_all.sh): the picture at a phone's shape, for the owner's sheet and to look at its corners.
#   SHOTS="wood,bag" SHOT_DIR=<dir> xvfb-run -a -s "-screen 0 1600x720x24" <godot> --resolution 1600x720 \
#     --rendering-driver opengl3 --path . -s tools/tests/t196_shots.gd         (1024x768 for a tablet's shape)
extends SceneTree
const Builds := preload("res://data/builds.gd")
const Maps := preload("res://data/maps.gd")
# id -> [map, tile, time of day, what is open]
var shots := {
	"wood": ["saltmere", Vector2i(62, 34) + Maps.TOWN, 0.5, ""],
	"bag": ["saltmere", "S", 0.5, "bag"],
	"talents": ["saltmere", "S", 0.5, "talents"],
	"map": ["saltmere", "S", 0.5, "map"],
	"quest": ["saltmere", "S", 0.5, "quest"],
	"edge_west": ["saltmere", Vector2i(6, 60), 0.5, ""],
	"edge_north": ["saltmere", Vector2i(110, 5), 0.5, ""],
	"edge_corner": ["saltmere", Vector2i(12, 12), 0.5, ""],
	"high": ["saltmere", Vector2i(150, 40), 0.5, ""],
	"cottage": ["inn", "S", 0.5, "inside"],
	"start": ["saltmere", "S", 0.5, "start"],
}
var g


func _initialize() -> void:
	g = load("res://main.tscn").instantiate()
	root.add_child(g)
	_run()


func _run() -> void:
	var dir := OS.get_environment("SHOT_DIR")
	var pick := OS.get_environment("SHOTS")
	await create_timer(0.6).timeout
	g.daynight.paused = true
	g.title_label.visible = false      # the version line and the Dev button are the test build's own
	for b in g.find_children("*", "Button", true, false):
		if b.text == "Dev":
			b.modulate.a = 0.0
	Builds.apply(g, "reaper", 12)
	g.god_mode = true
	for id: String in (pick.split(",", false) if pick != "" else PackedStringArray(shots.keys())):
		var s: Array = shots[id]
		g.daynight.time = s[2]
		if s[3] == "inside":        # through the door, so the town lies round the room
			g.load_map("saltmere", "S")
			for p: Dictionary in g.portals:
				if p["to"] == s[0]:
					await g.outside.enter(p)
					break
		else:
			g.load_map(s[0], "S")
			if s[1] is Vector2i:
				g.player = g.world.inside(s[1])
				g.draw_grid = Vector2(g.player)
				g.target = g.player
				g.world.update_sectors(true)
		match s[3]:
			"bag": g.toggle_bag()
			"talents": g.toggle_talents()
			"map": g.toggle_map()
			"quest":
				for n: Dictionary in g.npcs:
					if g.NPC_TYPES[n["kind"]].get("quest", "") == "hale":
						g.talk_to_giver(n)
			"start":        # as at launch, him on the plaza; it pauses the game, so it is shot last
				g.show_start_screen()
		for i in 25:
			g.banner_queue.clear()
			g.banner_t = 0.0
			await process_frame
		root.get_texture().get_image().save_png(dir.path_join(id + ".png"))
		print("saved ", id, " at ", g.player)
		g.close_panels()
	print("PASS t196_shots")
	quit()
