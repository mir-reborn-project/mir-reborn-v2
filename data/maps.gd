# Map definitions. Each map is a grid of characters ("rows"); what each
# character means is set per map:
#
#   "ground"   char -> ground texture (tiles/<theme>/<name>.png). Walkable,
#              except chars listed in "impassable_ground" (e.g. water).
#   "blocks"   char -> raised block: top/side textures and height in px.
#              Optional "side_alt" (variant used on some blocks, must line up
#              with "side"), "door" (texture for the face that looks onto
#              walkable ground) and "cave" (texture stretched over the +y face
#              of this block and the next one along x). "thick" (T167): metres, a room's wall thinner than its tile,
#              drawn along the edge that looks onto the floor (the tile stays solid; over 1.05 it grows outward);
#              none = the whole tile. "partition": the same for a wall with floor on both sides (default "thick").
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
#   "laps"     (T191) top-left tile of a dungeon's wall piece that lies over the piece it shares an odd tile with -> "x" or "y",
#              its face (tools/gen_dungeon.py)
#   "way_light" (T191) [colour, radius, strength, pool]: the daylight at a portal with "day": true, a first floor's way out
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
#   "mouth"    [map, marker]: every dungeon map (underground); Daylight Salt lands there (T69), and Continue knows one by it
#   S          start point.  R  return point for portals.
#   "places"   name -> tile: markers with a name and no character in the rows (T204: "chapel", where the dead wake)
#   "folk"     T205: [{"kind": npc kind, "tile", "face"}]: people placed by tile, not by a character in the rows
#   "shallows" T205: [{"rect": tiles, "from": grid y, "fall": metres a tile}]: a floor under still water (shallows.gd: whoever wades)
# Any other character is walkable and takes the ground of its neighbours.
#
# Look and feel:
#   "lights"        steady lights: tile, lift (px), radius (px), strength; "colour" where it is not a candle's; "night": true comes and goes with
#                   the lanterns' glass (T207)
#   "ambient"       darkness (white = daylight, no lighting pass)
#   "day_night"     true: daynight.gd drives the ambient light, lamps and shadow strength
#   "decals"        ground name -> [[decal kinds], decals per tile on average
#                   (0.3 = on 30% of tiles; 1.4 = one, plus a second 40% of the
#                   time), optional clumping 0..1 (thick patches, bare between),
#                   optional drift size in tiles (T187: wider bare ground, each drift mostly one kind)]
#   "glow_chance"   share of floor tiles with a glowing ember decal
#   "torch_chance"  share of wall blocks facing floor that get a torch  (on a map in data/crystals.gd, a crystal)
#   "respawns"      false: kills stay dead until you re-enter (boss chambers, gyms; floors refill, "floor_respawn")
#   "ground_span"   ground name -> tiles one texture covers (default 8); photo
#                   textures need small spans to stay at real-world scale
#   "high"          a map with "heights": how high ground looks and what grows on it (T176; Saltmere's says each key)
#   "splat"         tunes ground.gdshader, which draws all ground in one pass with
#                   organic borders (at most 8 ground types). Keys (all optional):
#                   "relief" ground -> how much its texture's light/dark decides
#                   borders (default 0.3; cobble high so stones poke into grass),
#                   "rigid" grounds with straight crisp edges, "warp_large" (extra wander, big slow bulges, default 0), "warp" (tiles a
#                   border may wander), "softness", "patch_strength", "antitile",
#                   "large_span" (T188: tiles to a copy of warp_large's noise), "warp_mid" (T188: bends of about 5 tiles), "loose", "loose_mix", "tuft" (T188: the grounds that
#                   grow into each other, over how many tiles, and how far their tufts reach),
#                   "edge_grime" (darker borders), "wall_shadow" (floor darkening
#                   at the foot of walls, cliffs and hedges), "shore_calm" and
#                   "shore_warp" (T93: a clean water line; with it, T96's
#                   shallows and foam), "beach" (T96: grounds with a wet band
#                   and the swash above the water line).
#   "litter"        T187: decal kinds laid only near trees, and how decals vary in size (Saltmere's says each key)
#   "looks"         T187: {a structure's top-left tile: which of its pictures}; one not in it takes its tile's own
#   "tide_line"     T96: {"ground": [grounds], "kinds": [decal kinds], "share":
#                   decals per tile, "at": tiles inland of the water line}: wrack
#                   and shingle along the top of the wet band.
#   "beach_edge"    T104b: {"ground", "next_to": [grounds], "reach": tiles, "share", "kinds", "not_in": [Rect2i]}:
#                   decals on the ground where it meets next_to, "share" a tile at the edge thinning to none "reach" out.
#   "road_edge"     T188: {"ground": [grounds], "kinds": {the ground beside it: [decal kinds]}, "share", "clump"}: tufts over a road's edge.
#   "still"         T177: [[Rect2i, how still]]: water in it that doesn't run: 1 a peat pool, about half a marsh's creeks (no lip)
#   "deeps"         T180: [[Rect2i, tiles]]: fresh water in it that many tiles deeper than its width makes it (fades at the rect's north and south)
#   "bank_edge"     T177: {"ground": [grounds], "slow", "fast": [decal kinds], "springs": [Vector3(x, y, tiles round it)],
#                   "stain": {kind: colour}}: rushes and stones along fresh water (a map with "river_flow"; world.gd bank_edge)
#   "past"          T175: the land past the west, north and east edges, drawn faded into the dark, never walked: "of" the
#                   map's size, "m" tiles deep, "stop" the edge's own solid tiles (west, north, east; its dirt stays open),
#                   "ground" and "heights" (rows of what lies outside), "rocks", "things" (tools/past.py writes it).
#                   Without it a map is black outside.
#   "start_view"    tile the camera looks at while the start screen is up (Saltmere: the
#                   north-east wood); without it the view sits on screen (0, 0)
#   "trade_road"    T129a: true: traders and a patrol walk the routes of data/routes.gd (trade_road.gd)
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
			# T166: the province's countries on tools/province_base.py's land: Ember's heath east of the valley (the
			# Ember scarp's plateau and its slope to the Millburn's combe), the barrow moor on the Downs west of it, the
			# salt marsh round the Salt's estuary (the base's MARSH); the valley between them and the lowland are the wilds
			{"rect": Rect2i(152, 0, 104, 128), "day": "heath_day", "night": "heath_night"},
			{"rect": Rect2i(0, 0, 138, 126), "day": "barrows_day", "night": "barrows_night"},
			{"rect": Rect2i(0, 126, 54, 12), "day": "barrows_day", "night": "barrows_night"},     # T172: the Downs' south-west corner
			{"rect": Rect2i(170, 199, 54, 46), "day": "marsh_day", "night": "marsh_night"},
		],
		"sound_spots": [{"id": "anvil", "tile": Vector2i(41, 45) + TOWN, "every": [5.0, 14.0], "day_only": true}],
		"places": {"chapel": Vector2i(88, 248)},     # T204, T205: the foot of the salt chapel's altar steps (tools/chapel.py; moved, data/party.gd ROAD too)
		"folk": [{"kind": "salt_priest", "tile": Vector2i(87, 249), "face": "135"}],
		"shallows": [{"rect": Rect2i(86, 248, 6, 5), "from": 248.25, "fall": 0.122}],     # T205: the chapel's nave, down into the sea
		"rows": World.ROWS,
		"hull": World.HULL,           # T163b: a wreck's own tiles, from her mark (world.gd build_hull)
		"heights": World.HEIGHTS,     # T166: the base's relief (tools/province_base.py, gen_world.py; elevation.gd)
		"past": World.PAST,           # T175: the land past its west, north and east edges (tools/past.py)
		"looks": World.LOOKS,     # T187: which picture each barrow and stone ring is (gen_world.py looks)
		"kit": World.KIT,     # T92: every town building is a kit piece (tools/town.py)
		"boatmen": [      # T100c: the quay's steps (their last tread) and the island's jetty; "to" is a tile beside the other
			{"tile": Vector2i(37, 66) + TOWN, "face": "135", "to": Vector2i(80, 80) + TOWN,
				"offer": "The island's jetty is a short pull across the water. Row out?"},
			{"tile": Vector2i(81, 80) + TOWN, "face": "315", "to": Vector2i(36, 66) + TOWN,
				"offer": "Back to the quay's steps, then? A short pull."},
		],
		"yard": {      # T129c: the barracks' yard (tools/town.py YARD): the ground inside, its gate, where a hero
			"rect": Rect2i(Vector2i(43, 9) + TOWN, Vector2i(14, 13)),      # turned back stands, the gate's sentry
			"gate": [Vector2i(57, 15) + TOWN, Vector2i(57, 16) + TOWN, Vector2i(57, 17) + TOWN],
			"step": Vector2i(58, 16) + TOWN, "sentry": Vector2i(58, 14) + TOWN, "captain": Vector2i(51, 16) + TOWN},
		"trade_road": true,       # T129a: the warehouse to the rockfall pass (data/routes.gd, trade_road.gd)
		"rocks": World.ROCKS, "rock_feet": World.ROCK_FEET,     # T93c, T97, T98, T105: the headland's rock pieces, the quay wall, the rampart and the hedges (tools/town.py)
		"default_ground": "grass",
		"ground": {
			".": "grass", ",": "dirt", ":": "cobble", "_": "sand",
			"=": "soil", "+": "planks", "~": "water",
			# T67: the province's heath, mud, scree, burnt earth and the barrow moor's frosted grass
			"%": "heath", "&": "mud", "$": "scree", "*": "burnt", "-": "frostgrass",
			# T107c: the hills' tops behind the dungeons' mouths (gen_world.py MOUTHS): the land's own ground, not walkable
			"'": "heath", "}": "frostgrass",
			"]": "sand",     # T104b: the sand under the wrecks' hulls (gen_world.py), not walkable
			"¤": "mud",     # T180: the bank under the mill race's wall (gen_world.py), not walkable (the plain letters are used up; W was the rampart's)
		},
		"impassable_ground": ["~", "'", "}", "]", "¤"],
		"ground_span": {"grass": 1.9, "dirt": 1.24, "cobble": 1.43, "sand": 3.0, "soil": 1.9, "planks": 1.9, "water": 8.0,
			"heath": 1.9, "mud": 1.9, "scree": 1.9, "burnt": 1.9, "frostgrass": 1.9},
		"splat": {
			"relief": {"cobble": 0.9, "grass": 0.35, "dirt": 0.25, "sand": 0.2, "soil": 0.3, "water": 0.0,
				"heath": 0.35, "mud": 0.2, "scree": 0.8, "burnt": 0.3, "frostgrass": 0.35},
			"rigid": ["planks"],
			"warp": 0.7,
			"warp_large": 1.0,
			"large_span": 40.0,      # T188: bulges about 7 tiles long, so a road's edge bends and never folds into islands
			"warp_mid": 0.6,
			"loose": ["grass", "dirt", "heath", "mud", "sand", "soil", "scree", "burnt", "frostgrass"],     # (all but the paving and the planks)
			"loose_mix": 0.55,
			"tuft": 0.5,
			"shore_calm": 1.0,       # T93: one clean, slightly ragged shore (ground.gdshader)
			"shore_warp": 0.22,
			"beach": ["sand"],       # T96: a wet band and the swash above the water line (ground.gdshader)
		},
		# T176: high ground, from "from" m up to all of it at "full": paler and barer ("bare": the photo that shows through),
		# "low" kinds of decal giving way to "instead", decals down to "thin" of their share and in thicker clumps, up to "fewer" of the trees gone,
		# the rest down to "lower" of their size and leaning up to "lean" radians away from the sea; "stain":
		# what a picture (a decal's kind, a structure's) is multiplied by on the tops: green to straw, red stones to grey
		"high": {"from": 3.5, "full": 26.0, "bare": "scree", "low": ["fern", "flowers", "weeds", "grass", "reeds", "sprouts", "branches"],
			"instead": ["tuft", "stones", "stones", "pebbles", "none"], "thin": 0.6, "fewer": 0.5, "lower": 0.66, "lean": 0.2,
			"stain": {"tuft": Color(1.06, 0.95, 0.86),
			"grass": Color(1.06, 0.95, 0.86), "weeds": Color(1.06, 0.95, 0.86), "frost": Color(1.04, 0.96, 0.9), "stones": Color(1.08, 1.08, 1.08),
			"heather": Color(0.9, 1.0, 1.05), "barrow": Color(1.1, 1.0, 1.0)}},
		"river_flow": "res://tiles/saltmere/riverflow.png",     # T192: where rivers run white, which way (tools/riverflow.py)
		# T177: the moor's tarn, peat-dark, and the marsh east of the Salt, its creeks mud-edged
		"still": [[Rect2i(22, 38, 21, 21), 1.0], [Rect2i(179, 197, 50, 46), 0.5]],
		"deeps": [[Rect2i(226, 46, 9, 19), 1.9]],     # T180: the mill's stream, from the weir down
		"bank_edge": {"ground": ["grass", "dirt", "mud", "scree", "heath", "frostgrass", "soil"],
			"slow": ["reeds", "reeds", "reeds", "weeds", "grass"], "fast": ["pebbles", "shingle", "shingle", "stones"],
			"springs": [Vector3(142, 11, 5.5), Vector3(245, 11.5, 5.5), Vector3(100, 86, 5.5)],     # province_base.py RIVERS' pools
			"stain": {"reeds": Color(1.3, 1.24, 1.08), "pebbles": Color(0.8, 0.8, 0.78), "shingle": Color(0.8, 0.8, 0.78)}},
		# T100: the island's back (north and west), 5 m high with no face the camera sees: deep water from its edge
		"shore_steep": [Rect2i(Vector2i(56, 72) + TOWN, Vector2i(6, 15)), Rect2i(Vector2i(56, 67) + TOWN, Vector2i(22, 6))],
		# T96: wrack and shingle along the top of the wet band, "at" tiles inland of the water line
		"tide_line": {"ground": ["sand"], "kinds": ["wrack", "wrack", "shingle"], "share": 1.1, "at": 1.05},
		# T104b: tufts and rushes where the beach meets the grass (world.gd beach_edge), outside the town
		"beach_edge": {"ground": ["sand"], "next_to": ["grass", "heath", "frostgrass"], "reach": 3, "share": 2.2,
			"kinds": ["tuft", "tuft", "tuft", "reeds", "reeds", "grass", "weeds"], "not_in": [Rect2i(TOWN, Vector2i(80, 104))]},
		# T188: tufts over a road's edge, by what grows beside it, "share" of them a tile's side where they are thickest, in clumps "clump" tiles across
		"road_edge": {"ground": ["dirt", "mud"], "share": 2.4, "clump": 3.0, "kinds": {"grass": ["grass", "grass", "tuft", "weeds"],
			"heath": ["tuft", "frost", "grass"], "frostgrass": ["frost", "tuft", "tuft"]}},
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
		"sown": {"soil": {"spread": 4.4, "sizes": [0.8, 1.12]}},      # T189: how far a clump lies from its tile's middle (x12, x6 px), its size
		"decals": {
			# T187: fewer, in thicker clumps with bare ground between; sticks and bark only near a tree ("litter")
			"grass": [["grass", "grass", "grass", "grass", "grass", "tuft", "fern", "fern", "weeds", "weeds", "weeds", "stones", "flowers", "flowers", "branches", "branches"], 1.15, 1.0],
			"soil": [["wheat", "wheat", "wheat", "sprouts", "wheat"], 2.6, 0.3],     # T189: thick enough to run together, bare in places: one to a tile, they were its diamonds
			"sand": [["shells", "pebbles", "stones"], 0.15],
			"dirt": [["stones", "stones", "weeds", "grass", "grass", "litter", "branches"], 0.42, 0.85],
			# T67: heather tufts on the heath, reeds and pebbles on the mud, twigs on burnt earth, frost on the barrows
			"heath": [["heather", "heather", "heather", "frost", "frost", "frost", "grass", "tuft", "stones", "branches"], 0.9, 1.0, 8.0],
			"mud": [["reeds", "reeds", "pebbles", "weeds"], 0.6, 1.0],
			"scree": [["stones", "stones", "pebbles"], 0.7, 0.85],
			"burnt": [["twigs", "twigs", "litter"], 0.6, 0.85],
			"frostgrass": [["frost", "frost", "frost", "tuft", "stones", "branches"], 0.8, 1.0],
			"cobble": [["weeds", "grass", "stones", "litter"], 0.24, 0.8],
		},
		# T187: "kinds" lie within "reach" tiles of a tree ("trees", the rows' characters), thinning outward, and nowhere else;
		# "sizes": no two decals of a size (from, to)
		"litter": {"kinds": ["branches", "twigs", "litter"], "trees": "TP!{", "reach": 5, "sizes": [0.72, 1.12],
			# a drift (a ground's fourth value in "decals"): its plants' sizes, how far each strays from its tile's middle, how small its knots
			# are (tiles), and the pale grass dulled toward the heath
			"drift": {"sizes": [0.45, 1.25], "spread": 4.0, "knot": 1.8, "stain": {"frost": Color(0.84, 0.72, 0.56), "tuft": Color(0.95, 0.85, 0.7)}}},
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
			")": "armsrack", "[": "pell", "`": "trough",     # T129b: the barracks' yard (tools/town.py YARD_PROPS)
			"/": "millstone",     # T116: the old millstone leaning in the mill's yard (tools/gen_world.py MILL_PROPS)
		},
		# Connected tiles of these characters form one multi-tile prop, drawn from
		# prop_<kind><w>x<d>_<n>.png (a stall is three tiles in a row).
		"structures": {"m": "stall", "z": "barrow", "f": "shrine", ">": "tower"},
		# The smithy forge (building 38,44..44,50 since T92, hearth against its north wall): burns day and night,
		# so it is a map light, not one of the lamps that switch on at dusk.
		"fires": [{"at": Vector2(41.0, 44.6) + Vector2(TOWN), "lift": 40, "size": 1.7}],
		"lights": [{"tile": Vector2i(41, 45) + TOWN, "lift": 45, "radius": 360.0, "strength": 1.3},
			{"tile": Vector2i(88, 247), "lift": 92, "radius": 430.0, "strength": 1.25},     # T205: the candles on the salt chapel's altar
			{"tile": Vector2i(88, 252), "lift": 30, "radius": 420.0, "strength": 0.62, "colour": Color(0.5, 0.8, 0.78), "night": true},     # T207: the drowned in its pews
			{"tile": Vector2i(89, 246), "lift": 34, "radius": 240.0, "strength": 0.5, "colour": Color(0.56, 1.0, 0.82), "night": true}],     # T212: the great salt crystal by its altar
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
			"P": {"top": "stone_top", "side": "plaster_side", "h": 125, "thick": 0.28},
			"e": {"top": "stone_top", "side": "plaster_side", "h": 16, "thick": 0.28},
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
	"warrens_den": {
		"name": "Old Ember's Den",
		"ambience": "cave",
		"theme": "warrens",
		"mouth": ["saltmere", "R"],
		"boss_respawn": 1800,
		"leash": 18,   # T170: as every floor has
		"ambient": Color(0.215, 0.165, 0.15),
		"rock_tint": Color(0.95, 0.87, 0.82),      # T191: its light as the floors' (T146): the sconces' pools and motes, the stair, the embers
		"torch_light": [Color(1.0, 0.6, 0.3), 350, 1.3],
		"torch_pool": 0.85,
		"stair_light": [Color(1.0, 0.85, 0.62), 440, 1.4, 0.8],
		"glow_power": 1.4,
		"respawns": false,
		"default_ground": "floor",
		"ground": {".": "floor"},
		"ground_span": {"floor": 3.0},
		"splat": {"relief": {"floor": 0.3}, "patch_strength": 0.18, "wall_shadow": 0.65},
		"grade": {"saturation": 0.85, "contrast": 1.05, "brightness": 1.0, "tint": Color(1.02, 0.97, 0.92), "vignette": 0.55},
		"decals": {"floor": [["crack", "bones", "ash"], 0.14]},
		"torch_height": 66,   # T136: high on the 2.3 m wall pieces
		"glow_chance": 0.025,
		"torch_chance": 0.35,
		"blocks": {"#": {"top": "wall_top", "void": true}},    # T135: the walls are rendered pieces (Dungeons.CHAMBER_ROCKS)
		"rock_trim": true,
		"lips": true,      # its near edges broken into the dark, and lit from under (crystals.gd)
		"spawns": {"B": "ember"},
		"portals": {
			"<": {"to": "warrens_3", "at": "v", "label": "Up", "color": Color(0.55, 0.75, 1.0), "stair": true, "down": false},
			"X": {"to": "saltmere", "at": "R", "label": "Leave the Warrens", "color": Color(1.0, 0.85, 0.3), "needs_clear": true},
		},
		"rows": [
			"        ##########################",
			"        ##.<.........####.......##",
			"        #..u##S..............##..#",
			"        #...##...............##..#",
			"        #...*................*...#",
			"        #...........B............#",
			"        #........................#",
			"        #........................#",
			"        #...##...............##..#",
			"        #...##...............##..#",
			"        ##..*.......X.......*...##",
			"        ##########################",
		],
	},
	"hollow_chamber": {
		"name": "Vael's Chamber",
		"ambience": "cave",
		"theme": "hollow",    # T136: the Hollow Deep's own theme (its wall kit, its floors' photos and clutter)
		"mouth": ["saltmere", "E"],
		"boss_respawn": 1800,
		"leash": 18,
		"ambient": Color(0.17, 0.2, 0.25),
		"respawns": false,
		"default_ground": "saltflags",
		"ground": {".": "saltflags"},
		"ground_span": {"saltflags": 2.26},
		"splat": {"relief": {"saltflags": 0.3}, "patch_strength": 0.18, "wall_shadow": 0.65},
		"grade": {"saturation": 0.8, "contrast": 1.08, "brightness": 1.0, "tint": Color(0.88, 1.0, 1.02), "vignette": 0.58},
		"decals": {"saltflags": [["crack", "bones", "salt"], 0.14]},
		"rock_tint": Color(1.02, 1.06, 1.06),
		"torch_light": [Color(1.0, 0.74, 0.5), 300, 1.0],      # T191: as the Sunken Nave's (T146)
		"torch_pool": 1.0,
		"stair_light": [Color(0.95, 0.8, 0.62), 420, 1.15, 0.55],
		"torch_height": 66,
		"glow_chance": 0.0,
		"torch_chance": 0.3,
		"blocks": {"#": {"top": "wall_top", "void": true}},    # T135: the walls are rendered pieces (Dungeons.CHAMBER_ROCKS)
		"rock_trim": true,
		"lips": true,      # its near edges broken into the dark, and lit from under (crystals.gd)
		"spawns": {"w": "barrow", "p": "her_dead", "B": "hollow_mother"},
		"portals": {
			"<": {"to": "hollow_4", "at": "v", "label": "Up", "color": Color(0.55, 0.75, 1.0), "stair": true, "down": false},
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
