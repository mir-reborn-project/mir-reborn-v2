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
#   "kit"      (T91) top-left tile (Vector2i) of a building -> kit piece id: it draws tiles/<theme>/bld_kit_<id>.png
#              (and bldshadow_kit_<id>, lantern_kit_<id>) instead of its own bld_<x>_<y>. The footprint must be the
#              piece's (tools/render_buildings.py KIT); one render serves any number of buildings.
#   "rocks"    (T93b) top-left tile (Vector2i) of a rock piece's footprint -> piece id (tools/render_rocks.py): it draws
#              tiles/<theme>/rock_<id>.png and rockshadow_<id>; the footprint (data/props.gd rockfoot_<id>) is solid
#              except its steps and a gate's opening (T98's rampart: 'o' in the mask). A cliff's raised ground is the
#              map's own ground up-screen of its face (Mir's way).
#   "structures" char -> multi-tile prop: connected tiles of that character are
#              one solid object, drawn from prop_<name><w>x<d>_<n>.png.
#   "npcs"     char -> NPC kind (see NPC_TYPES in main.gd).
#   "crowds"   true: villagers get companions and walk in groups (data/chatter.gd).
#   "spawns"   char -> monster type (data/monster_types.gd).
#   "portals"  char -> {"to": map, "at": marker (or a Vector2i tile), "label", "color",
#              optional "needs_clear" (boss must be dead), "decal"}.
#   " "        void: impassable, nothing drawn.
#   d          doorway / gateway: walkable, with a timber frame.
#   *          ember vent (theme glow decal + light).
#   "mouth"    [map, marker]: a dungeon (underground); Daylight Salt lands there (T69)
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
#                   "rigid" grounds with straight crisp edges, "warp_large" (extra wander, big slow bulges, default 0), "warp" (tiles a
#                   border may wander), "softness", "patch_strength", "antitile",
#                   "edge_grime" (darker borders), "wall_shadow" (floor darkening
#                   at the foot of walls, cliffs and hedges), "shore_calm" and
#                   "shore_warp" (T93: a clean water line; with it, T96's
#                   shallows and foam), "beach" (T96: grounds with a wet band
#                   and the swash above the water line).
#   "tide_line"     T96: {"ground": [grounds], "kinds": [decal kinds], "share":
#                   decals per tile, "at": tiles inland of the water line}: wrack
#                   and shingle along the top of the wet band.
#   "start_view"    tile the camera looks at while the start screen is up (Saltmere: the
#                   north-east wood); without it the view sits on screen (0, 0)
#   "wildlife"      {NPC kind: [tiles]}: the wood's animals (stag, hind, boar, hare, rook), placed
#                   after the map loads; they graze, run from the hero and are left alone
#   "sun"           {"alpha", "colour"}: sunlit map with cast shadows. Props
#                   rendered from 3D models bring their own shadow sprites;
#                   characters, hand-drawn props and walls get theirs laid over
#                   in the same direction (SUN in data/props.gd). alpha = how
#                   dark the shadow layer is, colour = its tint.
#   "grade"         colour grade: saturation, contrast, brightness, tint,
#                   vignette (see lighting.gdshader)
#
# Sound (T40; ids in data/sounds.gd, played by sound.gd):
#   "ambience"       AMBIENCES id: the looping beds and spot sounds heard here
#   "ambience_night" the same while the lamps are lit (maps with "day_night")
#   "ambience_zones" [{"rect": Rect2i of tiles, "day": id, "night": id}]: the first zone that
#                    holds the hero's tile wins over the map's own ambience
#   "sound_spots"    fixed emitters: [{"id": SOUNDS id, "tile", "every": [shortest, longest s],
#                    optional "day_only"}]; they pan and fade with distance from the hero.
#                    {"id", "tile", "loop": true} plays a loop on without a break (the inn's piano)

const World := preload("res://data/world_saltmere.gd")

# T65: Saltmere is a 256 x 280 province (T100: 24 rows of sea added under its south edge) and the town (the 80 x 80 of T64c) stands at TOWN in it. Saltmere's fixed
# tiles below are written in the town's own coordinates plus TOWN.
const TOWN := Vector2i(88, 176)

const MAPS := {
	"saltmere": {
		"name": "Saltmere",
		"theme": "saltmere",
		"ambient": Color(1, 1, 1),
		"day_night": true,
		"respawns": true,
		# woods and fields outside the rampart; inside it, the houses outside it and the quay the town; the beach
		# by the lighthouse the shore. The smith works by day.
		"ambience": "wilds_day",
		"ambience_night": "wilds_night",
		"ambience_zones": [
			{"rect": Rect2i(Vector2i(6, 43) + TOWN, Vector2i(52, 35)), "day": "town_day", "night": "town_night"},
			{"rect": Rect2i(Vector2i(58, 60) + TOWN, Vector2i(22, 36)), "day": "shore_day", "night": "shore_night"},   # T100: the island
			# T68: the province's countries (gen_world.py: heath x >= 112 and y < 100; the barrow moor and
			# frost wood west of it; the salt marsh y >= 196, x 168-222)
			{"rect": Rect2i(112, 0, 144, 100), "day": "heath_day", "night": "heath_night"},
			{"rect": Rect2i(0, 0, 112, 100), "day": "barrows_day", "night": "barrows_night"},
			{"rect": Rect2i(168, 196, 55, 60), "day": "marsh_day", "night": "marsh_night"},
		],
		"sound_spots": [{"id": "anvil", "tile": Vector2i(41, 45) + TOWN, "every": [5.0, 14.0], "day_only": true}],
		"rows": World.ROWS,
		"kit": World.KIT,     # T92: every town building is a kit piece (tools/town.py)
		"boatmen": [      # T100c: the quay's steps (their last tread) and the island's jetty; "to" is a tile beside the other
			{"tile": Vector2i(37, 66) + TOWN, "face": "135", "to": Vector2i(80, 80) + TOWN,
				"offer": "The island's jetty is a short pull across the water. Row out?"},
			{"tile": Vector2i(81, 80) + TOWN, "face": "315", "to": Vector2i(36, 66) + TOWN,
				"offer": "Back to the quay's steps, then? A short pull."},
		],
		"rocks": World.ROCKS,     # T93c, T97, T98, T105: the headland's rock pieces, the quay wall, the rampart and the hedges (tools/town.py)
		"default_ground": "grass",
		"ground": {
			".": "grass", ",": "dirt", ":": "cobble", "_": "sand",
			"=": "soil", "+": "planks", "~": "water",
			# T67: the province's heath, mud, scree, burnt earth and the barrow moor's frosted grass
			"%": "heath", "&": "mud", "$": "scree", "*": "burnt", "-": "frostgrass",
		},
		"impassable_ground": ["~"],
		"ground_span": {"grass": 1.9, "dirt": 1.24, "cobble": 1.43, "sand": 3.0, "soil": 1.9, "planks": 1.9, "water": 8.0,
			"heath": 1.9, "mud": 1.9, "scree": 1.9, "burnt": 1.9, "frostgrass": 1.9},
		"splat": {
			"relief": {"cobble": 0.9, "grass": 0.35, "dirt": 0.25, "sand": 0.2, "soil": 0.3, "water": 0.0,
				"heath": 0.35, "mud": 0.2, "scree": 0.8, "burnt": 0.3, "frostgrass": 0.35},
			"rigid": ["planks"],
			"warp": 0.45,
			"warp_large": 1.2,
			"shore_calm": 1.0,       # T93: one clean, slightly ragged shore (ground.gdshader)
			"shore_warp": 0.22,
			"beach": ["sand"],       # T96: a wet band and the swash above the water line (ground.gdshader)
		},
		# T100: the island's back (north and west), 5 m high with no face the camera sees: deep water from its edge
		"shore_steep": [Rect2i(Vector2i(56, 72) + TOWN, Vector2i(6, 15)), Rect2i(Vector2i(56, 67) + TOWN, Vector2i(22, 6))],
		# T96: wrack and shingle along the top of the wet band, "at" tiles inland of the water line
		"tide_line": {"ground": ["sand"], "kinds": ["wrack", "wrack", "shingle"], "share": 1.1, "at": 1.05},
		"start_view": Vector2i(71, 10) + TOWN,
		# T58: the wood's animals, placed by spawn_wildlife (NPC_TYPES kinds with "wild": true)
		"wildlife": {
			"stag": [Vector2i(68, 10) + TOWN],
			"hind": [Vector2i(66, 10) + TOWN, Vector2i(70, 14) + TOWN],
			"boar": [Vector2i(75, 11) + TOWN, Vector2i(75, 12) + TOWN],
			"hare": [Vector2i(70, 15) + TOWN, Vector2i(71, 9) + TOWN, Vector2i(73, 9) + TOWN],
			"rook": [Vector2i(68, 7) + TOWN, Vector2i(69, 7) + TOWN, Vector2i(68, 8) + TOWN, Vector2i(69, 8) + TOWN],
		},
		"sun": {"alpha": 0.56, "colour": Color(0.03, 0.04, 0.1)},
		"grade": {"saturation": 0.88, "contrast": 1.18, "brightness": 1.1, "tint": Color(1.07, 1.0, 0.86), "vignette": 0.42},
		"decals": {
			"grass": [["grass", "grass", "grass", "grass", "grass", "fern", "fern", "weeds", "weeds", "weeds", "stones", "flowers", "flowers", "branches"], 1.4, 0.85],
			"soil": [["sprouts", "wheat"], 0.55],
			"sand": [["shells", "pebbles", "stones"], 0.15],
			"dirt": [["stones", "stones", "weeds", "grass", "grass", "litter", "branches"], 0.45, 0.5],
			# T67: heather tufts on the heath, reeds and pebbles on the mud, twigs on burnt earth, frost on the barrows
			"heath": [["heather", "heather", "heather", "tuft", "tuft", "grass", "stones", "branches"], 1.2, 0.8],
			"mud": [["reeds", "reeds", "pebbles", "weeds"], 0.7, 0.8],
			"scree": [["stones", "stones", "pebbles"], 0.8, 0.6],
			"burnt": [["twigs", "twigs", "litter"], 0.6, 0.7],
			"frostgrass": [["frost", "frost", "frost", "stones", "branches"], 1.0, 0.8],
			"cobble": [["weeds", "grass", "stones", "litter", "litter"], 0.3, 0.6],
		},
		"blocks": {
			"H": {"top": "roof_top", "side": "plaster_side", "h": 78},
			"n": {"top": "roof_top", "side": "plaster_side", "door": "door_side", "h": 78},
			"^": {"top": "rock_top", "side": "rock_side", "h": 96},
			"C": {"top": "rock_top", "side": "rock_side", "h": 96, "cave": "cave_mouth"},
			"L": {"top": "stone_top", "side": "stone_side", "h": 70},
			"I": {"top": "roof_top", "side": "plaster_side", "h": 78},
			"i": {"top": "roof_top", "side": "plaster_side", "door": "door_side", "h": 78},
		},
		# Connected tiles of these characters form one building. If a pre-rendered
		# sprite tiles/<theme>/bld_<x0>_<y0>.png exists (tools/render_buildings.py) it is
		# drawn instead of the blocks; the blocks still make the tiles solid.
		"buildings": {"X": "townhouse", "x": "townhouse", "N": "cottage", "V": "cottage", "B": "warehouse", "w": "warehouse",
			"O": "smithy", "L": "lighthouse", "I": "inn", "i": "inn"},
		"props": {
			"T": "tree", "P": "pine", "b": "bush", "o": "well", "l": "lamppost",
			"k": ["barrel", "crates", "goods"], "y": "haystack", "c": "scarecrow", "Z": "ship",
			"r": "rocks", "j": "stump",
			# T87, round the houses: woodpile, handcart, hurdles along x and y, bench
			"!": "deadtree", "{": "burnt", "?": "menhir", "<": "cairn",
			"A": "woodpile", "U": "handcart", "p": "hurdle_x", "t": "hurdle_y", "Y": "bench",
			"e": "rowboat", "@": "fishing_boat", "(": "rowboat_y",     # T93: the harbour's boats (tools/town.py BOATS)
		},
		# Connected tiles of these characters form one multi-tile prop, drawn from
		# prop_<kind><w>x<d>_<n>.png (a stall is three tiles in a row).
		"structures": {"m": "stall", "z": "barrow", "f": "shrine", ">": "tower"},
		# The smithy forge (building 38,44..44,50 since T92, hearth against its north wall): burns day and night,
		# so it is a map light, not one of the lamps that switch on at dusk.
		"fires": [{"at": Vector2(41.0, 44.6) + Vector2(TOWN), "lift": 40, "size": 1.7}],
		"lights": [{"tile": Vector2i(41, 45) + TOWN, "lift": 45, "radius": 360.0, "strength": 1.3}],
		"npcs": {"G": "sentry", "v": "townsfolk", "u": "farmer", "M": "merchant", "Q": "questgiver", "q": "gravedigger",
			"0": "trainer_sellsword", "9": "trainer_ashcaller", ";": "trainer_saltbinder"},   # T121: the trainers
		"crowds": true,
		"spawns": {"g": "bramble", "a": "ashen", "s": "skeleton"},   # f and z are T67's shrine and barrow
		"portals": {
			"D": {"to": "warrens", "at": "S", "label": "The Foxfire Warrens", "color": Color(1.0, 0.55, 0.2)},
			"F": {"to": "hollow", "at": "S", "label": "The Hollow Deep", "color": Color(0.35, 0.9, 0.85)},
			"J": {"to": "inn", "at": "S", "label": "The Tarred Gull", "color": Color(1.0, 0.75, 0.4)},
			"1": {"to": "cottage_west", "at": "S", "label": "Netmender's Cottage", "color": Color(1.0, 0.75, 0.4)},
			"2": {"to": "cottage_east", "at": "S", "label": "Saltcooper's Cottage", "color": Color(1.0, 0.75, 0.4)},
			"3": {"to": "farmhouse", "at": "S", "label": "Hollowfield Farmhouse", "color": Color(1.0, 0.75, 0.4)},
			"4": {"to": "townhouse_north", "at": "S", "label": "Chandler's Townhouse", "color": Color(1.0, 0.75, 0.4)},
			"5": {"to": "townhouse_south", "at": "S", "label": "Ropewalker's Townhouse", "color": Color(1.0, 0.75, 0.4)},
			"6": {"to": "warehouse_north", "at": "S", "label": "Harbour Warehouse", "color": Color(1.0, 0.75, 0.4)},
			"7": {"to": "warehouse_south", "at": "S", "label": "Tallow Store", "color": Color(1.0, 0.75, 0.4)},
			"8": {"to": "lighthouse", "at": "S", "label": "The Lighthouse", "color": Color(1.0, 0.75, 0.4)},     # T100b
		},
	},
	# The Tarred Gull, inside: 7 x 9 tiles of floor (the building's footprint) in a ring of walls.
	# Far walls (west column, north row) are tall plaster; near walls are low so they hide nothing.
	"inn": {
		"name": "The Tarred Gull",
		"ambience": "tavern",
		"theme": "saltmere",
		"ambient": Color(0.36, 0.3, 0.25),
		"respawns": false,
		"default_ground": "planks",
		"ground": {".": "planks"},
		"ground_span": {"planks": 2.0},
		"splat": {"relief": {"planks": 0.2}, "rigid": ["planks"], "wall_shadow": 0.6},
		"grade": {"saturation": 0.9, "contrast": 1.1, "brightness": 1.0, "tint": Color(1.08, 0.98, 0.84), "vignette": 0.5},
		"blocks": {
			"P": {"top": "stone_top", "side": "plaster_side", "h": 125},
			"e": {"top": "stone_top", "side": "plaster_side", "h": 16},
		},
		"props": {"s": "shelf", "k": ["barrel", "crates", "goods"], "R": "rack", "d": "wallshelf", "t": "chest", "w": "chair", "o": "stool"},
		# a tavern (owner request, 2026-11-20): the bar with tankards on it, kegs behind it, a big inglenook fire
		"structures": {"B": "bed", "T": "table", "N": "bench", "H": "hearth", "C": "bar", "D": "bar", "Y": "piano"},
		# a rug lying in front of the hearth (grid position, may be fractional) and the fire's glow:
		# "at" is where the flames are (grid), "lift" how high above the floor in px
		"fixed_decals": [{"kind": "rug", "at": Vector2(2.6, 6.0)}],
		"fires": [{"at": Vector2(0.85, 6.0), "lift": 30, "size": 2.8}],
		"npcs": {"A": "innkeeper", "p": "pianist", "j": "drinker_bar", "J": "drinker_bar2", "i": "drinker_stand",
			"r": "drinker_e", "q": "drinker_w", "Q": "drinker_w2"},
		# the piano by the hearth plays all the time (owner request, 2026-11-20)
		"sound_spots": [{"id": "piano", "tile": Vector2i(1, 8), "loop": true}],
		# warm point lights through the same list torches use: tile, height above it, radius, strength
		"lights": [
			{"tile": Vector2i(1, 6), "lift": 46, "radius": 470.0, "strength": 1.6},      # the big fire
			{"tile": Vector2i(5, 6), "lift": 52, "radius": 150.0, "strength": 0.5},      # candles
			{"tile": Vector2i(6, 9), "lift": 52, "radius": 150.0, "strength": 0.5},
		],
		"portals": {
			"X": {"to": "saltmere", "at": "K", "label": "Saltmere", "color": Color(1.0, 0.8, 0.45)},
		},
		"rows": [
			"PPPPPPPPP",
			"P..RkRRde",
			"Ps.....De",
			"Ps.A...De",
			"PkCC.CCke",
			"PHji..J.e",
			"PH..rTq.e",
			"PH..oTwoe",
			"PY...NTQe",
			"PYp.SNTwe",
			"PeeeXeeee",
		],
	},
	"warrens": {
		"name": "The Upper Runs",
		"ambience": "cave",
		"theme": "warrens",
		"mouth": ["saltmere", "R"],   # T69: Daylight Salt lands here
		"ambient": Color(0.22, 0.19, 0.22),
		"respawns": false,
		"floor_respawn": 180.0,
		"leash": 18,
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
		"spawns": {"a": "ashen", "c": "cub"},
		"portals": {
			"<": {"to": "saltmere", "at": "R", "label": "Saltmere", "color": Color(0.4, 0.7, 1.0)},
			">": {"to": "warrens_2", "at": "u", "label": "Down", "color": Color(1.0, 0.8, 0.45), "stair": true, "down": true},
		},
		"rows": [
			"##########    ##############",
			"#........#    #...........*#",
			"#.u<.....#    #..a.........#",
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
			"        #...........v............#",
			"        ############>#############",
		],
	},
	"warrens_den": {
		"name": "Old Ember's Den",
		"ambience": "cave",
		"theme": "warrens",
		"boss_respawn": 1800,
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
		"spawns": {"B": "ember"},
		"portals": {
			"<": {"to": "warrens_2", "at": "v", "label": "Up", "color": Color(0.55, 0.75, 1.0), "stair": true, "down": false},
			"X": {"to": "saltmere", "at": "R", "label": "Leave the Warrens", "color": Color(1.0, 0.85, 0.3), "needs_clear": true},
		},
		"rows": [
			"        ##########################",
			"        ##.<....................##",
			"        #..u.S..................#",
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
	# Second dungeon (T73: it goes down): floor 1, the Barrow Passage, today's winding passage and side chambers, `>`
	# where the boss room's door was; floor 2 the Ossuary (`hollow_2`) and floor 3 the Drowned Crypts (`hollow_3`) in
	# data/dungeons.gd; the base, Vael's Chamber (`hollow_chamber`), today's boss room.
	"hollow": {
		"name": "The Barrow Passage",
		"ambience": "cave",
		"theme": "warrens",
		"mouth": ["saltmere", "E"],
		"ambient": Color(0.17, 0.2, 0.25),
		"respawns": false,
		"floor_respawn": 180.0,
		"leash": 18,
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
		"spawns": {"g": "gloom", "p": "pup"},
		"portals": {
			"<": {"to": "saltmere", "at": "E", "label": "Saltmere", "color": Color(0.4, 0.7, 1.0)},
			">": {"to": "hollow_2", "at": "u", "label": "Down", "color": Color(1.0, 0.8, 0.45), "stair": true, "down": true},
		},
		"rows": [
			"",
			" #########",
			" #.......#",
			" #u<.....###################",
			" #..S......g.........g.....#",
			" #...............g.........#",
			" #.......#########..#####..#",
			" #.......#     ###..#####..#",
			" #########     #.......##..#",
			"               #.*...g.##g.#",
			"               #..p....##..#",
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
			"           #..##.g.....#",
			"           #.g##.....p.#",
			"           #..##...g...#",
			"           #..##.*.....#",
			"           #..##########",
			"           #.g##################",
			"           #...................#",
			"           #........p...g......#",
			"           #########..#######..#",
			"                 ###..#######..#",
			"                 #.........##..#",
			"                 #......p..##..#",
			"                 #..p......##.p#",
			"                 #....p....##..#",
			"                 #.........##..#",
			"                 ############v.#",
			"                      #######>##",
		],
	},
	"hollow_chamber": {
		"name": "Vael's Chamber",
		"ambience": "cave",
		"theme": "warrens",
		"boss_respawn": 1800,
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
		"spawns": {"w": "barrow", "p": "pup", "B": "hollow_mother"},
		"portals": {
			"<": {"to": "hollow_3", "at": "v", "label": "Up", "color": Color(0.55, 0.75, 1.0), "stair": true, "down": false},
			"X": {"to": "saltmere", "at": "E", "label": "Leave the Hollow Deep", "color": Color(0.5, 1.0, 0.9), "needs_clear": true},
		},
		"rows": [
			"       ####",
			"       #<u#",
			"       #S.#",
			"       #..#",
			" #######..########",
			" #...............#",
			" #...............#",
			" #....w.....w....#",
			" #...............#",
			" #...............#",
			" #.......B.......#",
			" #...............#",
			" #..p.........w..#",
			" #...............#",
			" #.......X.......#",
			" #...............#",
			" #################",
		],
	},
}
