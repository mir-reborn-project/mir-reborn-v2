# Map definitions.
#
# Legend shared by every map:
#   #        wall
#   (space)  void (impassable, not drawn)
#   .        floor
#   S        hero start / respawn point
#   R        return point used by portals coming back to this map
#   *        ember vent / light source (uses the theme's glow decals)
#   d        doorway: floor with a timber frame over it (mark every tile of
#            the opening; posts go where the opening meets wall)
#
# Look: "theme" picks the texture folder res://tiles/<theme>/ (made by
# tools/gen_tiles.py; swap in your own art there). "ambient" is the darkness
# level (white = daylight, no lighting pass). "decal_chance" / "glow_chance"
# are the share of floor tiles that get clutter / glowing embers.
# "torch_chance" is the share of wall blocks facing floor that get a torch
# (torches also keep at least 4 tiles apart). The
# "floor"/"wall" colours are only used if a texture is missing.
# Set "respawns": false for dungeons: dead monsters stay dead until the hero
# leaves and re-enters (re-entering reloads the map and resets it).
# Each map also lists its own "spawns" (letter -> monster type, see
# monster_types.gd) and "portals" (letter -> destination). Rows may have
# different lengths; short rows are padded with void.

const MAPS := {
	"field": {
		"name": "Greenwood Field",
		"theme": "field",
		"ambient": Color(1, 1, 1),
		"decal_chance": 0.16,
		"floor": Color(0.20, 0.25, 0.19),
		"floor_alt": Color(0.23, 0.28, 0.21),
		"wall": Color(0.42, 0.38, 0.33),
		"spawns": {"f": "fox"},
		"portals": {
			"D": {"to": "warrens", "at": "S", "label": "The Foxfire Warrens", "color": Color(1.0, 0.55, 0.2)},
		},
		"rows": [
			"##############################",
			"#............................#",
			"#...f..........#.............#",
			"#..............#......f......#",
			"#..............#.............#",
			"#.......f....................#",
			"#....................###.....#",
			"#.............S......#D......#",
			"#.....................R......#",
			"#..##..................f.....#",
			"#..##.......f................#",
			"#............................#",
			"#......###...................#",
			"#......#..............f......#",
			"#............................#",
			"#...f..............##........#",
			"#...................#........#",
			"#............................#",
			"##############################",
		],
	},
	"warrens": {
		"name": "The Foxfire Warrens",
		"theme": "warrens",
		"ambient": Color(0.22, 0.19, 0.22),
		"decal_chance": 0.14,
		"glow_chance": 0.025,
		"torch_chance": 0.35,
		"floor": Color(0.17, 0.12, 0.10),
		"floor_alt": Color(0.20, 0.14, 0.11),
		"wall": Color(0.36, 0.22, 0.16),
		"respawns": false,
		"spawns": {"a": "ashen", "c": "cub", "B": "ember"},
		"portals": {
			"<": {"to": "field", "at": "R", "label": "Greenwood Field", "color": Color(0.4, 0.7, 1.0)},
			"X": {"to": "field", "at": "R", "label": "Leave the Warrens", "color": Color(1.0, 0.85, 0.3), "needs_clear": true},
		},
		"rows": [
			"##########    ##############",
			"#........#    #...........*#",
			"#..<.....#    #..a.........#",
			"#........######.........c..#",
			"#...S....*....d........a...#",
			"#........######............#",
			"#........#    #...a........#",
			"##########    ######dd######",
			"                   #..#",
			"                   #..#",
			"                   #..#",
			"        ############dd############",
			"        #*......................*#",
			"        #..a..c..........c...a...#",
			"        #........................#",
			"        #.....a..........a.......#",
			"        #...........*............#",
			"        ###########dddd###########",
			"                  #....#",
			"                  #....#",
			"        ###########dddd###########",
			"        ##......................##",
			"        #........................#",
			"        #...#................#...#",
			"        #...*................*...#",
			"        #...........B............#",
			"        #........................#",
			"        #...*................*...#",
			"        #...#................#...#",
			"        #........................#",
			"        ##..........X...........##",
			"        ##########################",
		],
	},
}
