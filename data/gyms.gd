# Test maps (T36), reached only from the dev menu's Go tab; no portals lead here.
# Same format as data/maps.gd. "dummy": true makes every monster on the map stand still
# (no AI, no attacks) so characters can be judged side by side.
#   gym_lineup: NPCs, monsters (dummies) and props in rows at real size, Saltmere look.
#   gym_arena:  a bare 14 x 14 floor in a wall ring, Warrens look; use the Spawn buttons.

const GYMS := {
	"gym_lineup": {
		"name": "Lineup",
		"theme": "saltmere",
		"ambient": Color(1, 1, 1),
		"day_night": true,
		"respawns": false,
		"dummy": true,
		"default_ground": "grass",
		"ground": {".": "grass", ":": "cobble"},
		"ground_span": {"grass": 3.0, "cobble": 2.5},
		"splat": {"relief": {"cobble": 0.9, "grass": 0.35}, "warp": 0.45},
		"sun": {"alpha": 0.56, "colour": Color(0.03, 0.04, 0.1)},
		"grade": {"saturation": 0.88, "contrast": 1.18, "brightness": 1.1, "tint": Color(1.07, 1.0, 0.86), "vignette": 0.42},
		"blocks": {"W": {"top": "stone_top", "side": "stone_side", "h": 56}},
		"props": {
			"T": "tree", "P": "pine", "b": "bush", "o": "well", "l": "lamppost",
			"k": ["barrel", "crates", "goods"], "y": "haystack", "c": "scarecrow", "Z": "ship",
			"r": "rocks", "j": "stump",
		},
		"structures": {"m": "stall"},
		# one of every NPC_TYPES kind
		"npcs": {"G": "sentry", "v": "townsfolk", "t": "testchar", "x": "testbase", "X": "testbase2", "Y": "farmer", "M": "merchant", "Q": "questgiver", "N": "innkeeper", "q": "gravedigger", "F": "pianist", "K": "thrall", "1": "stag", "2": "hind", "3": "boar", "4": "hare", "5": "rook",
			"B": "drinker_bar", "C": "drinker_bar2", "D": "drinker_stand", "E": "drinker_e", "I": "drinker_w", "J": "drinker_w2"},
		# one of every MonsterTypes.TYPES monster
		"spawns": {"f": "fox", "g": "bramble", "s": "skeleton", "z": "drowned", "u": "cub", "a": "ashen",
			"e": "ember", "h": "gloom", "w": "barrow", "p": "pup", "H": "hollow_mother"},
		"rows": [
			"WWWWWWWWWWWWWWWWWWWWWWWWWW",
			"W.T.P.b.o.l.k.y.c.r.j....W",
			"W...Z......mmm...........W",
			"W.1.2.3.4.5..............W",
			"W.f.g.s.z.u.a.e.h.w.p.H..W",
			"W::::::::::::::::::::::::W",
			"W.G.v.t.x.X.Y.M.Q.N.q.F..W",
			"W::::::::::::::::::::::::W",
			"W...S.B.C.D.E.I.J.K......W",
			"WWWWWWWWWWWWWWWWWWWWWWWWWW",
		],
	},
	"gym_arena": {
		"name": "Arena",
		"theme": "warrens",
		"ambient": Color(0.22, 0.19, 0.22),
		"respawns": false,
		"default_ground": "floor",
		"ground": {".": "floor"},
		"ground_span": {"floor": 3.0},
		"splat": {"relief": {"floor": 0.3}, "patch_strength": 0.18, "wall_shadow": 0.65},
		"grade": {"saturation": 0.85, "contrast": 1.05, "brightness": 1.0, "tint": Color(1.02, 0.97, 0.92), "vignette": 0.55},
		"torch_chance": 0.35,
		"blocks": {"#": {"top": "wall_top", "side": "wall_side", "side_alt": "wall_side_1", "h": 44}},
		"rows": [
			"################",
			"#..............#",
			"#..............#",
			"#..............#",
			"#..............#",
			"#..............#",
			"#..............#",
			"#......S.......#",
			"#..............#",
			"#..............#",
			"#..............#",
			"#..............#",
			"#..............#",
			"#..............#",
			"#..............#",
			"################",
		],
	},
}
