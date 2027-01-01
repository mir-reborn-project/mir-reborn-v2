# Monster stats. All numbers are placeholders to tune by playing.
#
#   hp, dmg [min, max]   health and bite damage
#   move, attack         seconds between steps / between bites
#   aggro                tiles at which it notices the hero
#   respawn              seconds until it returns (< 0 = never, e.g. bosses)
#   set                  sprite set in main.gd SETS (default "fox")
#   elite_set            T138: the set an elite of this type draws (a rare render with more detail), its tint softer
#   scale, tint          how the sprite is drawn for this type
#   arms                 T131: which of ARMS this kind carries; each spawn takes one by its tile
#   level                monster level, scales XP (XP_LEVEL)
#   xp                   experience for a kill (default: hp / 2)
#   slam, embers         a boss's marked tiles: what each takes from whoever still stands there (monsters.gd resolve_cast)
#   boss                 uses the boss logic in main.gd (phases + telegraphed attacks)
#   blob                 px, the dark under it, for a body broader than the common 26 (main.gd foot_shade)
#   skid                 px its body slides back in each of its Hit frames (tools/flinch.py), for that dark to follow
#   tell                 seconds of wind-up before a bite (TELL's time otherwise)
#   waves                T209: whom a boss calls up and when ([how much of its health is left, which of WAVES])
#   bare                 T209: no health bar over it until it is hurt
#   sound                whose cry and death it uses (data/sounds.gd "cry_<x>", "death_<x>"; its own id otherwise)
#   resist               T124 (SKILLS.md section 6): a multiplier per status, missing = 1. "poison", "bleed",
#                        "scorch" the damage (0 = immune); "chill" how much slower; "chill_time" how long;
#                        "freeze" 0 = never freezes (bosses never do, whatever this says)

# Elites: ordinary monsters (never bosses) that roll tougher on spawn.
#   chance   per spawn / respawn      min_town  tiles from the start point
#   extra    one guaranteed extra loot roll, one rarity up from the type's weakest drop
const ELITE := {
	"chance": 0.06, "scale": 1.15, "hp": 2.5, "dmg": 1.5, "xp": 3, "min_town": 12,
	"tint": Color(1.0, 0.8, 0.45), "prefix": "Elite",
	"rare_tint": 0.5,   # T138: a kind with its own "elite_set" (a rare render, more detail) takes this much of the tint
}

# Wind-up before a bite (a per-type "tell": seconds overrides `time`). A glow laid over the foe's own colour rises for
# that long and is at its height as the blow comes (T196: `faint` for a foe whose clip has its own wind-up, BITES `keyed`;
# `strong` for the rest), and it grows by `scale` with it; the bite lands only if the hero is still in reach at the end. `longer` is added to every wind-up (a type's and an arm's "tell" too) and the Attack clip
# slows to match (start_tell): the jogging hero's longest step, a diagonal, takes 0.4 s, and he must get clear mid-step.
const TELL := {"longer": 0.1, "time": 0.45, "boss_time": 0.6, "scale": 1.08, "faint": Color(1.65, 1.15, 0.7), "strong": Color(2.3, 1.35, 0.65)}

# T196: a boss under a quarter of its health: its own tint gone this `much` of the way to `col`, for good.
# Its wind-up has a `glow` of its own: it is red already, and a redder red says nothing, so it turns gold.
const ENRAGED := {"col": Color(1.1, 0.4, 0.25), "much": 0.55, "glow": Color(1.7, 2.1, 0.9)}

# XP by level difference (T54): full XP from a monster up to `free` levels below the hero,
# `drop` less for each level beyond that (never under `floor`), `rise` more for each level
# it stands above the hero (at most `rise_max`).
const XP_LEVEL := {"free": 1, "drop": 0.25, "floor": 0.1, "rise": 0.1, "rise_max": 0.5}

# T131: the Bones' arms and the Captain's sailors' (crew.gd): `set` is drawn over the body (tools/bones_gear.py).
# `attack` and `dmg` multiply the kind's own, `tell` replaces its wind-up, `swing` is the Attack clip's speed (so the
# blow falls as the wind-up ends), `clip` the clip it plays for its attack (the Bones' sword and axe "Cut", the greatsword's own,
# two-handed; the sailors "Attack"), `gather`, `land`, `home` and `keyed` as in BITES. A slow weapon hits harder: damage over time stays within 5%
# of the kind's (tools/tests/arms.gd).
const ARMS := {
	"sword": {"set": "bones_sword", "attack": 1.0, "dmg": 1.0, "swing": 1.0, "clip": "Cut", "gather": 9, "land": 12, "home": 0.3, "keyed": true},
	"axe": {"set": "bones_axe", "attack": 1.2, "dmg": 1.2, "tell": 0.5, "swing": 0.9, "clip": "Cut", "gather": 9, "land": 12, "home": 0.35, "keyed": true},
	"great": {"set": "bones_great", "attack": 1.6, "dmg": 1.6, "tell": 0.7, "swing": 0.6, "clip": "Swing", "gather": 9, "land": 11, "home": 0.25},
	"cutlass": {"set": "sailor_cutlass", "attack": 1.0, "dmg": 1.0, "swing": 1.0},
	"boarding_axe": {"set": "sailor_axe", "attack": 1.2, "dmg": 1.2, "swing": 0.9},
	"boat_hook": {"set": "sailor_hook", "attack": 1.6, "dmg": 1.6, "swing": 0.6},
}

# How a foe without arms strikes (and the Bones, by their weapon's row in ARMS), by its set's Attack clip: it draws back over the wind-up to frame `gather` and holds there,
# strikes at the clip's own speed so that frame `land` (its claw, teeth or tail first on the hero) comes as the blow hurts,
# and is `home` seconds going back (main.gd bite_frame; tools/fight_check.py "bites" measures it from the pictures).
# `reach` is how far before its feet that claw is at `land` (px): short of the hero, the body darts the rest (main.gd dart);
# `past`, how far beyond his near side (the crab's thin whip must lie across him). `keyed`: the clip has its own wind-up
# (tools/windup.py, pack_sprites.py MADE), feet planted, so the picture is not slid and tilted back for it. `held`: its last frames before `gather` she sways through while she holds.
const BITES := {
	"fox": {"gather": 8, "land": 12, "home": 0.3, "reach": 63, "keyed": true},
	"rat": {"gather": 8, "land": 10, "home": 0.35, "reach": 83, "keyed": true},
	"squirrel": {"gather": 8, "land": 11, "home": 0.35, "reach": 98, "keyed": true},
	"limule": {"gather": 10, "land": 13, "home": 0.4, "reach": 62, "past": 20, "keyed": true},
	"mudeater": {"gather": 8, "land": 11, "home": 0.35, "reach": 79, "keyed": true},
	"drowned": {"gather": 9, "land": 12, "home": 0.5, "reach": 72, "keyed": true},
	# T209 (tools/vael.py CLIPS): her claw; and `cast`, a boss's slam and fall in a clip of their own (without it they are played with the Attack's)
	"vael": {"gather": 7, "land": 10, "home": 0.4, "reach": 114, "keyed": true, "cast": {"clip": "Cast", "gather": 9, "land": 12, "keyed": true, "held": 2}},
}

# T209 (the owner: "in waves, some pairs of powerful elites, others low health but flood the room subject to fps"): what a boss with `waves` in its row
# ([how much of its health is left, which]) calls up. `count` come in all, `every` seconds one, `most` of them standing at once; on a phone that draws fewer
# than FULL_FPS pictures a second fewer stand at once, down to `least` at SLOW_FPS, and the rest climb out as the first fall. When it falls they fall with it.
const WAVES := {
	"flood": {"type": "her_thrall", "count": 16, "most": 12, "least": 5, "every": 0.2},
	"pair": {"type": "her_guard", "count": 2, "most": 2, "least": 2, "every": 0.5, "elite": true},
}
const FULL_FPS := 50.0
const SLOW_FPS := 28.0

# T203: a dungeon is made for four (plan/cards/group_party.md): on these maps a foe has so many times its kind's health and strikes so much harder. The
# kinds stay as they are in the province (the Ashen Fox, the Gloomfox and Barrow Bones live in both), and pay the experience they always did. The bosses'
# own numbers are in their rows. Weighed with tools/boss_table.py; the tables are in plan/cards/T203.md.
const FOR_FOUR := {
	"warrens": {"hp": 3.0, "dmg": 2.6},      # one alone in blue still gets through this one, with care
	"warrens_2": {"hp": 3.0, "dmg": 4.5},
	"warrens_3": {"hp": 3.0, "dmg": 4.5},
	"warrens_den": {"hp": 3.0, "dmg": 5.0},
	"hollow": {"hp": 4.0, "dmg": 5.0},
	"hollow_2": {"hp": 4.0, "dmg": 3.4},
	"hollow_3": {"hp": 3.0, "dmg": 3.2},
	"hollow_4": {"hp": 3.0, "dmg": 2.8},
	"hollow_chamber": {"hp": 3.0, "dmg": 2.5},
}

const TYPES := {
	"fox": {
		"level": 1, "name": "Fox", "hp": 30, "dmg": [2, 5], "move": 0.55, "attack": 1.3,
		"aggro": 5, "respawn": 6.0, "scale": 1.0, "tint": Color(1, 1, 1),
	},
	"bramble": {
		"level": 2, "name": "Bramble Fox", "hp": 38, "dmg": [2, 5], "move": 0.5, "attack": 1.3,
		"aggro": 4, "respawn": 12.0, "scale": 1.05, "tint": Color(0.78, 0.95, 0.6),
	},
	"skeleton": {
		"level": 4, "name": "Restless Bones", "set": "skeleton", "arms": ["sword", "axe", "great"], "hp": 44, "dmg": [3, 6], "move": 0.7, "attack": 1.5,
		"aggro": 5, "respawn": 14.0, "scale": 1.0, "tint": Color(1, 1, 1),
		"resist": {"poison": 0.0, "bleed": 0.0},
	},
	"drowned": {
		"level": 5, "name": "The Drowned", "set": "drowned", "hp": 52, "dmg": [3, 7], "move": 0.9, "attack": 1.7,
		"aggro": 4, "respawn": 16.0, "scale": 1.0, "tint": Color(1, 1, 1),
		"resist": {"poison": 0.0, "bleed": 0.0},
	},
	"cub": {
		"level": 3, "name": "Ember Cub", "hp": 14, "dmg": [1, 2], "move": 0.4, "attack": 1.0,
		"aggro": 4, "respawn": 25.0, "scale": 0.7, "tint": Color(1.0, 0.72, 0.5),
		"resist": {"scorch": 0.5, "chill_time": 1.5},
	},
	"ashen": {
		"level": 3, "name": "Ashen Fox", "hp": 40, "dmg": [2, 4], "move": 0.5, "attack": 1.5,
		"aggro": 3, "respawn": 30.0, "scale": 1.15, "tint": Color(0.68, 0.68, 0.78),
		"resist": {"scorch": 0.5, "chill_time": 1.5},
	},
	"ember": {
		"level": 6, "name": "Old Ember, the Den Mother", "hp": 5700, "dmg": [41, 55], "slam": 58, "embers": 46, "move": 0.7, "attack": 1.6, "xp": 150,
		"aggro": 6, "respawn": -1.0, "scale": 1.8, "tint": Color(1.0, 0.5, 0.35), "boss": true,
		"resist": {"scorch": 0.5, "chill_time": 1.5, "chill": 0.5, "freeze": 0.0},
	},
	# T138: the Warrens' own below the Upper Runs (render_chars.py "rat", CC0): quick biters with a short tell.
	"gnawer": {
		"level": 4, "name": "Ash Gnawer", "set": "rat", "elite_set": "rat_rare", "hp": 46, "dmg": [2, 5], "move": 0.45, "attack": 1.4, "tell": 0.4,
		"aggro": 5, "respawn": 30.0, "scale": 1.0, "tint": Color(1, 1, 1), "sound": "fox",
		"resist": {"scorch": 0.75},
	},
	"cinder_gnawer": {     # the Cinder Galleries' toughest: bigger, scorched
		"level": 5, "name": "Cinder Gnawer", "set": "rat", "elite_set": "rat_rare", "hp": 62, "dmg": [3, 6], "move": 0.45, "attack": 1.4, "tell": 0.42,
		"aggro": 5, "respawn": 30.0, "scale": 1.2, "tint": Color(0.82, 0.6, 0.48), "sound": "fox",
		"resist": {"scorch": 0.5, "chill_time": 1.5},
	},
	# The Hollow Deep: about 1.6x HP and damage, tinted blue-green, more XP.
	"gloom": {
		"level": 9, "name": "Gloomfox", "hp": 64, "dmg": [3, 6], "move": 0.5, "attack": 1.5, "xp": 40,
		"aggro": 4, "respawn": -1.0, "scale": 1.15, "tint": Color(0.5, 0.8, 0.85),
	},
	"barrow": {
		"level": 10, "name": "Barrow Bones", "set": "skeleton", "elite_set": "skeleton_rare", "arms": ["sword", "axe", "great"], "hp": 70, "dmg": [5, 10], "move": 0.7, "attack": 1.5, "xp": 45,
		"aggro": 5, "respawn": -1.0, "scale": 1.05, "tint": Color(0.6, 0.85, 0.9),
		"resist": {"poison": 0.0, "bleed": 0.0},
	},
	"pup": {
		"level": 7, "name": "Hollow Pup", "hp": 24, "dmg": [2, 3], "move": 0.4, "attack": 1.0, "xp": 20,
		"aggro": 4, "respawn": -1.0, "scale": 0.75, "tint": Color(0.5, 0.85, 0.8),
	},
	# T209: whom Vael calls (the owner: "Her dead"), and one who stands in her chamber: the Restless Bones, with the pups' numbers, so the fight weighs the
	# same; the sword's row in ARMS changes none of them
	"her_dead": {
		"level": 7, "name": "Restless Bones", "set": "skeleton", "arms": ["sword"], "hp": 24, "dmg": [2, 3], "move": 0.4, "attack": 1.0, "xp": 20,
		"aggro": 4, "respawn": -1.0, "scale": 1.0, "tint": Color(0.75, 0.95, 0.95), "sound": "skeleton",
	},
	# ... and who come in her waves (WAVES): the many, a blow apiece, and the pair, elites with the great sword. What they carry in all is what the three carried
	"her_thrall": {
		"level": 7, "name": "Restless Bones", "set": "skeleton", "arms": ["sword"], "hp": 5, "dmg": [1, 1], "move": 0.4, "attack": 1.6, "xp": 1,
		"aggro": 4, "respawn": -1.0, "scale": 0.95, "tint": Color(0.75, 0.95, 0.95), "sound": "skeleton", "bare": true,      # no bar over it till it is hurt
	},
	"her_guard": {
		"level": 11, "name": "Barrow Guard", "set": "skeleton", "elite_set": "skeleton_rare", "arms": ["great"], "hp": 45, "dmg": [4, 7], "move": 0.6, "attack": 1.5, "xp": 5,
		"aggro": 6, "respawn": -1.0, "scale": 1.1, "tint": Color(0.75, 0.95, 0.95), "sound": "skeleton", "resist": {"poison": 0.0, "bleed": 0.0},
	},
	# T138: the Hollow Deep's own below the Barrow Passage (render_chars.py "squirrel", "limule", "mudeater", CC0).
	"chitter": {           # the Ossuary
		"level": 10, "name": "Marrow Chitter", "set": "squirrel", "elite_set": "squirrel_rare", "hp": 58, "dmg": [4, 8], "move": 0.45, "attack": 1.3, "xp": 45,
		"tell": 0.4, "aggro": 5, "respawn": -1.0, "scale": 1.0, "tint": Color(1, 1, 1), "sound": "skeleton",
		"resist": {"poison": 0.0, "bleed": 0.0},
	},
	"crawler": {           # the Drowned Crypts and the Sunken Nave: slow, hard-shelled
		"level": 11, "name": "Brine Crawler", "set": "limule", "elite_set": "limule_rare", "hp": 80, "dmg": [4, 9], "move": 0.8, "attack": 1.6, "xp": 55,
		"tell": 0.55, "aggro": 4, "respawn": -1.0, "scale": 1.0, "tint": Color(1, 1, 1), "blob": 36.0,
		"skid": [8, 13, 16, 17, 16, 14, 12, 9, 6, 4, 2, 1, 0],
		"resist": {"chill": 0.5, "bleed": 0.5},
	},
	"grubber": {           # the Crypts and the Nave, the Sunken Nave's toughest
		"level": 12, "name": "Silt Grubber", "set": "mudeater", "elite_set": "mudeater_rare", "hp": 96, "dmg": [6, 11], "move": 0.75, "attack": 1.6, "xp": 65,
		"tell": 0.5, "aggro": 5, "respawn": -1.0, "scale": 1.0, "tint": Color(1, 1, 1),
		"resist": {"poison": 0.5},
	},
	"hollow_mother": {
		"level": 12, "name": "Vael, the Hollow Mother", "hp": 5400, "dmg": [53, 66], "slam": 95, "embers": 76, "move": 0.7, "attack": 1.6, "xp": 400,
		"aggro": 6, "respawn": -1.0, "set": "vael", "scale": 1.0, "tint": Color(1, 1, 1), "boss": true, "blob": 42.0, "tap": 2.0, "tall": 225.0,
		"resist": {"chill": 0.5, "freeze": 0.0},
		# T209: a finger finds her as it did the fox drawn at 1.8 (`tap`), and the numbers rise from over her head (`tall`, px); she glides (her Idle is her walk too), at her own pace; enraged, her colours turn over (negative.gdshader) in place of ENRAGED's red, and her warning is a deeper orange (`rage_glow`: ENRAGED's own came out green on her);
		# whom she calls; what her fall does to the hero is pale, for it is cold; and her words (placeholders)
		"glides": true, "pace": {"Idle": 0.7, "Death": 0.6}, "negative": true, "rage_glow": Color(2.1, 0.8, 0.3), "waves": [[0.85, "flood"], [0.65, "pair"], [0.45, "flood"], [0.2, "pair"]], "burn": Color(0.72, 0.92, 1.0),
		"says": {"flood": "Vael calls up her dead!", "pair": "Vael calls her guard!", "slam": "Vael lifts her hands — get clear!", "firefall": "Grave cold falls — move!"},
	},
}
