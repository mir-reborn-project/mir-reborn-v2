# Monster stats. All numbers are placeholders to tune by playing.
#
#   hp, dmg [min, max]   health and bite damage
#   move, attack         seconds between steps / between bites
#   aggro                tiles at which it notices the hero
#   respawn              seconds until it returns (< 0 = never, e.g. bosses)
#   set                  sprite set in main.gd SETS (default "fox")
#   scale, tint          how the sprite is drawn for this type
#   xp                   experience for a kill (default: hp / 2)
#   boss                 uses the boss logic in main.gd (phases + telegraphed attacks)

const TYPES := {
	"fox": {
		"name": "Fox", "hp": 30, "dmg": [2, 5], "move": 0.55, "attack": 1.3,
		"aggro": 5, "respawn": 6.0, "scale": 1.0, "tint": Color(1, 1, 1),
	},
	"bramble": {
		"name": "Bramble Fox", "hp": 38, "dmg": [2, 5], "move": 0.5, "attack": 1.3,
		"aggro": 4, "respawn": 12.0, "scale": 1.05, "tint": Color(0.78, 0.95, 0.6),
	},
	"skeleton": {
		"name": "Restless Bones", "set": "skeleton", "hp": 44, "dmg": [3, 6], "move": 0.7, "attack": 1.5,
		"aggro": 5, "respawn": 14.0, "scale": 1.0, "tint": Color(1, 1, 1),
	},
	"drowned": {
		"name": "The Drowned", "set": "drowned", "hp": 52, "dmg": [3, 7], "move": 0.9, "attack": 1.7,
		"aggro": 4, "respawn": 16.0, "scale": 1.0, "tint": Color(1, 1, 1),
	},
	"cub": {
		"name": "Ember Cub", "hp": 14, "dmg": [1, 2], "move": 0.4, "attack": 1.0,
		"aggro": 4, "respawn": 25.0, "scale": 0.7, "tint": Color(1.0, 0.72, 0.5),
	},
	"ashen": {
		"name": "Ashen Fox", "hp": 40, "dmg": [2, 4], "move": 0.5, "attack": 1.5,
		"aggro": 3, "respawn": 30.0, "scale": 1.15, "tint": Color(0.68, 0.68, 0.78),
	},
	"ember": {
		"name": "Old Ember, the Den Mother", "hp": 300, "dmg": [2, 5], "move": 0.7, "attack": 1.6,
		"aggro": 6, "respawn": -1.0, "scale": 1.8, "tint": Color(1.0, 0.5, 0.35), "boss": true,
	},
}
