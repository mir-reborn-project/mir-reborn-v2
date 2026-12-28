# Everyone who is not a monster: townsfolk, sentries, trainers, the wood's animals, the Captain's crew (npcs.gd moves them).
# A row: `names` (one is picked), `set` (sprites/<set>), `tint`, `scale`, `wander` (tiles from home, 0 stays), `col` (the name's
# colour), `face` (a fixed facing), `nudge` (tiles off its own), `label` (false: no name tag), `blob` (px of its shadow),
# `idle_fps`. What a tap on one does: `shop`, `train` (the class taught), `quest` (the chain given), `ferry` or `party`; `reach`: from
# how many tiles off (1).

const TURNED_TINT := Color(0.55, 0.68, 0.52)   # T130: the turned dead, drained grey-green
const TURNED_BAR := Color(0.45, 0.8, 0.72)   # T130: their HP bar and name (turned_bar: the Dev menu's)

const NPC_TYPES := {
	"sentry": {"names": ["Sentry"], "set": "sentry", "tint": Color(1, 1, 1), "scale": 1.05, "wander": 0, "col": Color(0.55, 0.75, 1.0),
		"label": false},   # T92: only people with names of their own wear name tags
	# T51: the Saltbinder's bound Drowned (spawned by Bind the Drowned, never placed by a map)
	# T58: the wood's animals (update_wild); "wild" ones graze, run from the hero, and nobody harms them
	"stag": {"names": ["Red Stag"], "set": "stag", "tint": Color(1, 1, 1), "scale": 1.0, "wander": 0,
		"col": Color(0.8, 0.6, 0.4), "label": false, "wild": true, "blob": 22.0},
	"hind": {"names": ["Hind"], "set": "hind", "tint": Color(1, 1, 1), "scale": 1.0, "wander": 0,
		"col": Color(0.8, 0.6, 0.4), "label": false, "wild": true, "blob": 20.0},
	"boar": {"names": ["Wild Boar"], "set": "boar", "tint": Color(1, 1, 1), "scale": 1.0, "wander": 0,
		"col": Color(0.6, 0.5, 0.4), "label": false, "wild": true, "blob": 18.0},
	"hare": {"names": ["Hare"], "set": "hare", "tint": Color(1, 1, 1), "scale": 1.0, "wander": 0,
		"col": Color(0.8, 0.7, 0.5), "label": false, "wild": true, "blob": 8.0, "alert": 3},
	"rook": {"names": ["Rook"], "set": "rook", "tint": Color(1, 1, 1), "scale": 1.0, "wander": 0,
		"col": Color(0.4, 0.45, 0.6), "label": false, "wild": true, "blob": 7.0, "alert": 3, "flies": true},
	# The Drowned Captain and his sailors (crew.gd; owner, 2026-12-03): the Binding tree's familiar and his crew
	"captain": {"names": ["The Drowned Captain"], "set": "drowned", "tint": Color(0.72, 0.9, 0.95), "scale": 1.1, "wander": 0,
		"col": Color(0.6, 0.95, 0.85)},
	"sailor": {"names": ["Drowned Sailor"], "set": "skeleton", "tint": Color(0.5, 0.8, 0.76), "scale": 0.95, "wander": 0,   # sea-green: not the Warrens' own skeletons
		"col": Color(0.6, 0.95, 0.85), "label": false},
	# T130: a turned one (crew.gd) takes its monster's set, scale and arms
	"turned": {"names": ["Turned"], "set": "skeleton", "tint": TURNED_TINT, "scale": 1.0, "wander": 0, "col": TURNED_BAR, "label": false},
	# T201: one of the party (party.gd gives each a name, a body and a weapon)
	"mate": {"names": ["Regular"], "set": "hero_sellsword_m_padded", "tint": Color(0.76, 0.76, 0.79), "scale": 1.0, "wander": 0,
		"col": Color(0.7, 0.85, 0.6), "label": false},
	"townsfolk": {"names": ["Dockhand", "Fishmonger", "Sailor", "Townsfolk", "Net Mender"], "set": "townsfolk", "label": false,
		"women": ["Fishmonger", "Net Mender"], "tint": Color(1, 1, 1), "scale": 0.97, "wander": 5, "col": Color(0.85, 0.85, 0.8)},
	"farmer": {"names": ["Farmer"], "set": "farmer", "tint": Color(1, 1, 1), "scale": 0.97, "wander": 4, "col": Color(0.9, 0.85, 0.6),
		"label": false},
	# "shop": click to trade (shop_ui.gd); "face": fixed facing instead of a random one
	"merchant": {"names": ["Odric the Pedlar"], "set": "merchant", "tint": Color(1, 1, 1), "scale": 1.0, "wander": 0,
		"col": Color(1.0, 0.78, 0.35), "shop": true, "face": "180"},
	# T100c: "ferry": click to be rowed across (boat.gd); each is placed by the map's "boatmen"
	"boatman": {"names": ["Boatman Corran"], "set": "townsfolk", "tint": Color(0.82, 0.88, 1.0), "scale": 0.97, "wander": 0,
		"col": Color(0.6, 0.8, 1.0), "ferry": true, "face": "135"},
	# T129a, T184: the traders on the road inland (trade_road.gd), packs on their backs; a tap gets a line (chatter.gd)
	"pedlar": {"names": ["Pedlar"], "set": "pedlar", "tint": Color(1, 1, 1), "idle_fps": 8.0, "scale": 0.97, "wander": 0,
		"col": Color(1.0, 0.8, 0.5), "label": false},
	"carrier": {"names": ["Carrier"], "set": "carrier", "tint": Color(1, 1, 1), "idle_fps": 8.0, "scale": 0.97, "wander": 0,
		"col": Color(0.75, 0.85, 1.0), "label": false, "nudge": Vector2(0.3, -0.3)},   # half a pace aside: climbing straight up the screen the two were one figure
	# "quest": click to talk to the quest-giver (data/quests.gd)
	"questgiver": {"names": ["Warden Hale"], "set": "warden", "tint": Color(1, 1, 1), "scale": 1.05, "wander": 0,
		"col": Color(0.9, 0.6, 1.0), "quest": "hale", "face": "180"},
	# T129c: the guard's captain in the barracks' yard, his bounties on the road's monsters (data/quests.gd)
	"guard_captain": {"names": ["Captain Hesketh"], "set": "sentry", "tint": Color(1.0, 0.88, 0.7), "scale": 1.1, "wander": 0,
		"col": Color(0.75, 0.85, 1.0), "quest": "hesketh", "face": "135", "beckons": false},     # (his "Attack" is a blow)
	# behind the bar, polishing a tankard (owner request, 2026-11-20: the inn as a tavern); T201: finds the hero a party, over the bar
	"innkeeper": {"names": ["Marta, Innkeeper"], "set": "barkeep", "tint": Color(1, 1, 1), "scale": 1.0, "wander": 0,
		"col": Color(1.0, 0.75, 0.5), "face": "180", "nudge": Vector2(0, 0.25), "party": true, "reach": 3},   # over the drinkers, who stand in the way
	# The Tarred Gull's regulars (owner request, 2026-11-20): one pose and direction each, the seat
	# rendered under them and a tankard they drink from; "nudge" puts them at the bar or the table,
	# "label": false keeps the room free of name tags (they still talk: data/chatter.gd "drinker").
	"drinker_bar": {"names": ["Dockhand"], "set": "drinker_bar", "tint": Color(1, 1, 1), "scale": 1.0, "wander": 0,
		"col": Color(0.85, 0.85, 0.8), "face": "045", "nudge": Vector2(0, -0.28), "label": false},
	"drinker_bar2": {"names": ["Sailor"], "set": "drinker_bar2", "tint": Color(1, 1, 1), "scale": 1.0, "wander": 0,
		"col": Color(0.85, 0.85, 0.8), "face": "045", "nudge": Vector2(0, -0.28), "label": false},
	"drinker_stand": {"names": ["Net Mender"], "set": "drinker_stand", "tint": Color(1, 1, 1), "scale": 1.0, "wander": 0,
		"col": Color(0.85, 0.85, 0.8), "face": "045", "nudge": Vector2(0, -0.35), "label": false},
	"drinker_e": {"names": ["Fisherman"], "set": "drinker_e", "tint": Color(1, 1, 1), "scale": 1.0, "wander": 0,
		"col": Color(0.85, 0.85, 0.8), "face": "135", "nudge": Vector2(0.28, 0), "label": false},
	"drinker_w": {"names": ["Cooper"], "set": "drinker_w", "tint": Color(1, 1, 1), "scale": 1.0, "wander": 0,
		"col": Color(0.85, 0.85, 0.8), "face": "315", "nudge": Vector2(-0.28, 0), "label": false},
	"drinker_w2": {"names": ["Ropewalker"], "set": "drinker_w2", "tint": Color(1, 1, 1), "scale": 1.0, "wander": 0,
		"col": Color(0.85, 0.85, 0.8), "face": "315", "nudge": Vector2(-0.28, 0), "label": false},
	# the Tarred Gull's pianist (owner request, 2026-11-20): his "Idle" is the playing loop, rendered
	# facing the piano only; "nudge" (tiles) draws him on his bench at the keys, sorted at his own tile
	# (in front of the piano's last column)
	"pianist": {"names": ["Old Fenn, Pianist"], "set": "pianist", "tint": Color(1, 1, 1), "scale": 1.0, "wander": 0,
		"col": Color(0.85, 0.8, 0.95), "face": "315", "nudge": Vector2(-0.43, -0.5)},
	"gravedigger": {"names": ["Tolvar the Gravedigger"], "set": "gravedigger", "tint": Color(1, 1, 1), "scale": 1.0, "wander": 0,
		"col": Color(0.6, 0.85, 0.7), "quest": "tolvar", "face": "180"},
	# T205: the salt priest, barefoot in the shallows of the chapel on the beach (the map's "folk"); a tap gets a line (chatter.gd)
	"salt_priest": {"names": ["Selwyn the Salt Priest"], "set": "warden", "tint": Color(1.3, 1.24, 1.06), "scale": 1.0, "wander": 0,
		"col": Color(0.8, 0.88, 0.9), "face": "135"},
	# T121: the trainers (SKILLS.md section 4; "train": the class taught, train_ui.gd), existing sets recoloured
	"trainer_sellsword": {"names": ["Brennick, the Old Blade"], "set": "warden", "tint": Color(0.86, 0.8, 0.74), "scale": 1.05, "wander": 0,
		"col": Color(0.95, 0.7, 0.55), "train": "sellsword", "face": "180"},
	"trainer_ashcaller": {"names": ["Wenna the Chandler"], "set": "barkeep", "tint": Color(1.0, 0.86, 0.72), "scale": 1.0, "wander": 0,
		"col": Color(1.0, 0.6, 0.35), "train": "ashcaller", "face": "180"},
	"trainer_saltbinder": {"names": ["Elowen the Saltcooper"], "set": "gravedigger", "tint": Color(0.84, 0.92, 1.0), "scale": 1.0, "wander": 0,
		"col": Color(0.6, 0.9, 0.95), "train": "saltbinder", "face": "180"},
	# T41: a CC0 test character for Gate 9 to judge (only in the Lineup gym)
	# T52: the same test, Quaternius's Regular male in a villager's and a fighter's outfit
}
