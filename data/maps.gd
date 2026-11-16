# Map definitions. Each map is a grid of characters ("rows"); what each
# character means is set per map:
#
#   "ground"   char -> ground texture (tiles/<theme>/<name>.png). Walkable,
#              except chars listed in "impassable_ground" (e.g. water).
#   "blocks"   char -> raised block: top/side textures and height in px.
#              Optional "side_alt" (variant used on some blocks, must line up
#              with "side"), "door" (texture for the face that looks onto
#              walkable ground) and "cave" (texture stretched over the +y face
#              of this block and the next one along x).
#   "buildings" chars whose connected tiles form a pre-rendered building.
#   "props"    char -> prop sprite name (tiles/<theme>/prop_<name>_<n>.png), or
#              a list of names to pick from. Props are solid.
#   "structures" char -> multi-tile prop: connected tiles of that character are
#              one solid object, drawn from prop_<name><w>x<d>_<n>.png.
#   "npcs"     char -> NPC kind (see NPC_TYPES in main.gd).
#   "spawns"   char -> monster type (data/monster_types.gd).
#   "portals"  char -> {"to": map, "at": marker, "label", "color",
#              optional "needs_clear" (boss must be dead), "decal"}.
#   " "        void: impassable, nothing drawn.
#   d          doorway / gateway: walkable, with a timber frame.
#   *          ember vent (theme glow decal + light).
#   S          start / respawn point.  R  return point for portals.
# Any other character is walkable and takes the ground of its neighbours.
#
# Look and feel:
#   "ambient"       darkness (white = daylight, no lighting pass)
#   "day_night"     true: daynight.gd drives the ambient light, lamps and shadow strength
#   "decals"        ground name -> [[decal kinds], decals per tile on average
#                   (0.3 = on 30% of tiles; 1.4 = one, plus a second 40% of the
#                   time), optional clumping 0..1 (thick patches, bare between)]
#   "glow_chance"   share of floor tiles with a glowing ember decal
#   "torch_chance"  share of wall blocks facing floor that get a torch
#   "respawns"      false for dungeons: kills stay dead until you re-enter
#   "ground_span"   ground name -> tiles one texture covers (default 8); photo
#                   textures need small spans to stay at real-world scale
#   "splat"         tunes ground.gdshader, which draws all ground in one pass with
#                   organic borders (at most 8 ground types). Keys (all optional):
#                   "relief" ground -> how much its texture's light/dark decides
#                   borders (default 0.3; cobble high so stones poke into grass),
#                   "rigid" grounds with straight crisp edges, "warp" (tiles a
#                   border may wander), "softness", "patch_strength", "antitile",
#                   "edge_grime" (darker borders), "wall_shadow" (floor darkening
#                   at the foot of walls, cliffs and hedges).
#   "sun"           {"alpha", "colour"}: sunlit map with cast shadows. Props
#                   rendered from 3D models bring their own shadow sprites;
#                   characters, hand-drawn props and walls get theirs laid over
#                   in the same direction (SUN in data/props.gd). alpha = how
#                   dark the shadow layer is, colour = its tint.
#   "grade"         colour grade: saturation, contrast, brightness, tint,
#                   vignette (see lighting.gdshader)

const World := preload("res://data/world_saltmere.gd")

const MAPS := {
	"saltmere": {
		"name": "Saltmere",
		"theme": "saltmere",
		"ambient": Color(1, 1, 1),
		"day_night": true,
		"respawns": true,
		"rows": World.ROWS,
		"default_ground": "grass",
		"ground": {
			".": "grass", ",": "dirt", ":": "cobble", "_": "sand",
			"=": "soil", "+": "planks", "~": "water",
		},
		"impassable_ground": ["~"],
		"ground_span": {"grass": 3.0, "dirt": 3.0, "cobble": 2.5, "sand": 3.0, "soil": 3.0, "planks": 2.0, "water": 8.0},
		"splat": {
			"relief": {"cobble": 0.9, "grass": 0.35, "dirt": 0.25, "sand": 0.2, "soil": 0.3, "water": 0.0},
			"rigid": ["planks"],
			"warp": 0.45,
		},
		"sun": {"alpha": 0.56, "colour": Color(0.03, 0.04, 0.1)},
		"grade": {"saturation": 0.88, "contrast": 1.18, "brightness": 1.1, "tint": Color(1.07, 1.0, 0.86), "vignette": 0.42},
		"decals": {
			"grass": [["grass", "grass", "grass", "grass", "grass", "fern", "fern", "weeds", "weeds", "weeds", "stones", "flowers", "flowers", "branches"], 1.4, 0.85],
			"soil": [["sprouts", "wheat"], 0.55],
			"sand": [["shells", "pebbles", "stones"], 0.15],
			"dirt": [["stones", "stones", "weeds", "grass", "grass", "litter", "branches"], 0.45, 0.5],
			"cobble": [["weeds", "grass", "stones", "litter", "litter"], 0.3, 0.6],
		},
		"blocks": {
			"W": {"top": "stone_top", "side": "stone_side", "h": 56},
			"H": {"top": "roof_top", "side": "plaster_side", "h": 78},
			"n": {"top": "roof_top", "side": "plaster_side", "door": "door_side", "h": 78},
			"h": {"top": "hedge_top", "side": "hedge_side", "h": 28},
			"^": {"top": "rock_top", "side": "rock_side", "h": 96},
			"C": {"top": "rock_top", "side": "rock_side", "h": 96, "cave": "cave_mouth"},
			"L": {"top": "stone_top", "side": "stone_side", "h": 70},
			"I": {"top": "roof_top", "side": "plaster_side", "h": 78},
			"i": {"top": "roof_top", "side": "plaster_side", "door": "door_side", "h": 78},
		},
		# Connected tiles of these characters form one building. If a pre-rendered
		# sprite tiles/<theme>/bld_<x0>_<y0>.png exists (tools/render_buildings.py) it is
		# drawn instead of the blocks; the blocks still make the tiles solid.
		"buildings": {"H": "house", "n": "house", "L": "lighthouse", "I": "inn", "i": "inn"},
		"props": {
			"T": "tree", "P": "pine", "b": "bush", "o": "well", "l": "lamppost",
			"k": ["barrel", "crates", "goods"], "y": "haystack", "c": "scarecrow", "Z": "ship",
			"r": "rocks", "j": "stump",
		},
		# Connected tiles of these characters form one multi-tile prop, drawn from
		# prop_<kind><w>x<d>_<n>.png (a stall is three tiles in a row).
		"structures": {"m": "stall"},
		"npcs": {"G": "sentry", "v": "townsfolk", "u": "farmer", "M": "merchant", "Q": "questgiver", "q": "gravedigger"},
		"spawns": {"f": "fox", "g": "bramble", "a": "ashen", "s": "skeleton", "z": "drowned"},
		"portals": {
			"D": {"to": "warrens", "at": "S", "label": "The Foxfire Warrens", "color": Color(1.0, 0.55, 0.2)},
			"F": {"to": "hollow", "at": "S", "label": "The Hollow Deep", "color": Color(0.35, 0.9, 0.85)},
			"J": {"to": "inn", "at": "S", "label": "The Tarred Gull", "color": Color(1.0, 0.75, 0.4)},
		},
	},
	"warrens": {
		"name": "The Foxfire Warrens",
		"theme": "warrens",
		"ambient": Color(0.22, 0.19, 0.22),
		"respawns": false,
		"default_ground": "floor",
		"ground": {".": "floor"},
		"ground_span": {"floor": 3.0},
		"splat": {"relief": {"floor": 0.3}, "patch_strength": 0.18, "wall_shadow": 0.65},
		"grade": {"saturation": 0.85, "contrast": 1.05, "brightness": 1.0, "tint": Color(1.02, 0.97, 0.92), "vignette": 0.55},
		"decals": {"floor": [["crack", "bones", "ash"], 0.14]},
		"glow_chance": 0.025,
		"torch_chance": 0.35,
		"blocks": {
			"#": {"top": "wall_top", "side": "wall_side", "side_alt": "wall_side_1", "h": 44},
		},
		"spawns": {"a": "ashen", "c": "cub", "B": "ember"},
		"portals": {
			"<": {"to": "saltmere", "at": "R", "label": "Saltmere", "color": Color(0.4, 0.7, 1.0)},
			"X": {"to": "saltmere", "at": "R", "label": "Leave the Warrens", "color": Color(1.0, 0.85, 0.3), "needs_clear": true},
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
	# Second dungeon: one winding passage, three side chambers, a boss room.
	"hollow": {
		"name": "The Hollow Deep",
		"theme": "warrens",
		"ambient": Color(0.17, 0.2, 0.25),
		"respawns": false,
		"default_ground": "floor",
		"ground": {".": "floor"},
		"ground_span": {"floor": 3.0},
		"splat": {"relief": {"floor": 0.3}, "patch_strength": 0.18, "wall_shadow": 0.65},
		"grade": {"saturation": 0.8, "contrast": 1.08, "brightness": 1.0, "tint": Color(0.88, 1.0, 1.02), "vignette": 0.58},
		"decals": {"floor": [["crack", "bones", "ash"], 0.14]},
		"glow_chance": 0.025,
		"torch_chance": 0.3,
		"blocks": {
			"#": {"top": "wall_top", "side": "wall_side", "side_alt": "wall_side_1", "h": 44},
		},
		"spawns": {"g": "gloom", "w": "barrow", "p": "pup", "B": "hollow_mother"},
		"portals": {
			"<": {"to": "saltmere", "at": "E", "label": "Saltmere", "color": Color(0.4, 0.7, 1.0)},
			"X": {"to": "saltmere", "at": "E", "label": "Leave the Hollow Deep", "color": Color(0.5, 1.0, 0.9), "needs_clear": true},
		},
		"rows": [
			"",
			" #########",
			" #.......#",
			" #.<.....###################",
			" #..S......g.........g.....#",
			" #...............g.........#",
			" #.......#########..#####..#",
			" #.......#     ###..#####..#",
			" #########     #.......##..#",
			"               #.*...w.##g.#",
			"               #..w....##..#",
			"               #.......##..#",
			"               #.....*.##..#",
			"               ##########..#",
			"           ##############g.#",
			"           #...............#",
			"           #...g...........#",
			"           #..####..########",
			"           #..####..####",
			"           #..##.......#",
			"           #..##.......#",
			"           #..##.w.....#",
			"           #.g##.....w.#",
			"           #..##...w...#",
			"           #..##.*.....#",
			"           #..##########",
			"           #.g##################",
			"           #...................#",
			"           #........w...w......#",
			"           #########..#######..#",
			"                 ###..#######..#",
			"                 #.........##..#",
			"                 #......p..##..#",
			"                 #..p......##.w#",
			"                 #....p....##..#",
			"                 #.........##..#",
			"                 ############..#",
			"                      #######..########",
			"                      #...............#",
			"                      #...............#",
			"                      #....w.....w....#",
			"                      #...............#",
			"                      #...............#",
			"                      #.......B.......#",
			"                      #...............#",
			"                      #..p.........w..#",
			"                      #...............#",
			"                      #.......X.......#",
			"                      #...............#",
			"                      #################",
		],
	},
	# The inn's interior (T23): a 7 x 9 plank floor, the building's own footprint, ringed by walls.
	# The two far walls (row 0, column 0) are 125 px plaster; the near ones (last row/column) are
	# 16 px so they hide nothing; "=" is a mid-height partition with a gap, making a back room.
	# Hearth and candle lights come from "lights" (tile, lift px above the floor, radius, strength).
	"inn": {
		"name": "The Tarred Gull",
		"theme": "saltmere",
		"ambient": Color(0.36, 0.3, 0.27),
		"respawns": false,
		"default_ground": "planks",
		"ground": {".": "planks"},
		"ground_span": {"planks": 2.0},
		"splat": {"rigid": ["planks"], "patch_strength": 0.15, "wall_shadow": 0.5},
		"grade": {"saturation": 0.9, "contrast": 1.1, "brightness": 1.0, "tint": Color(1.1, 0.98, 0.82), "vignette": 0.5},
		"blocks": {
			"#": {"top": "stone_top", "side": "plaster_side", "h": 125},
			"-": {"top": "stone_top", "side": "stone_side", "h": 16},
			"=": {"top": "stone_top", "side": "plaster_side", "h": 60},
		},
		"props": {"t": "table", "b": "bench", "B": "bed", "s": "shelf", "H": "hearth", "k": ["barrel", "crates", "goods"]},
		"npcs": {"A": "innkeeper"},
		"portals": {
			"X": {"to": "saltmere", "at": "N", "label": "Leave The Tarred Gull", "color": Color(1.0, 0.75, 0.4)},
		},
		"lights": [
			{"tile": Vector2i(1, 7), "lift": 30, "r": 400.0, "s": 1.3, "col": Color(1.0, 0.55, 0.22)},
			{"tile": Vector2i(6, 7), "lift": 45, "r": 150.0, "s": 0.5, "col": Color(1.0, 0.75, 0.4)},
			{"tile": Vector2i(4, 2), "lift": 45, "r": 150.0, "s": 0.5, "col": Color(1.0, 0.75, 0.4)},
		],
		"rows": [
			"#########",
			"#B.s.s.B#",
			"#.......#",
			"#.....A.#",
			"#===.===-",
			"#.......-",
			"#.b.....-",
			"#H.t.bt.-",
			"#.k...k.-",
			"#...S...-",
			"----X----",
		],
	},
}
