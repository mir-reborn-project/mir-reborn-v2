extends RefCounted
# Skills (content only; T121, SKILLS.md sections 3-5). What a class can do is learned from its trainer in
# Saltmere for gold at a level (LESSONS); abilities rank up by use (RANKS); passives belong to no tree.
# ABILITIES are the nine abilities' rows, moved here from data/talents.gd TREES with the same fields
# ("mana" = cost, "cooldown" in seconds, "clip" the hero's clip, numbers read by abilities.gd and main.gd).
# T122 adds Sunder, Cinder Step and Bitter Mark (level 10); T123 moved the numbers to SKILLS.md section 9's.

const ABILITIES := [
	{"id": "cleave", "name": "Cleave", "class": "sellsword", "clip": "Attack", "mana": 8, "cooldown": 6.0, "mult": 1.5, "range": 1,
		"power": {"strikes": 2, "gap": 0.5, "crit": 0.30},   # T141, T153: its power move, two strikes half a second apart (main.gd tick_strikes)
		"text": "Strike the three foes in front for 150%. Its power move swings twice, half a second apart, each with +30% crit. 6 s cooldown."},
	{"id": "iron_skin", "name": "Iron Skin", "class": "sellsword", "mana": 10, "cooldown": 20.0, "duration": 5.0, "taken": 0.5, "text": "Take half damage for 5 s. 20 s cooldown."},
	{"id": "shoulder_rush", "name": "Shoulder Rush", "class": "sellsword", "clip": "Attack", "mana": 6, "cooldown": 8.0, "mult": 1.2, "range": 4, "stun": 1.0, "text": "Dash to your target or the nearest foe within 4 tiles, strike it for 120% and stun it for 1 s. 8 s cooldown."},
	{"id": "firebolt", "name": "Firebolt", "class": "ashcaller", "mana": 6, "cooldown": 4.0, "mult": 2.0, "range": 6, "text": "A bolt of fire for 200% at your target or the nearest foe within 6 tiles. 4 s cooldown."},
	{"id": "flashfire", "name": "Flashfire", "class": "ashcaller", "mana": 12, "cooldown": 6.0, "mult": 1.5, "range": 2, "text": "A ring of fire burns every foe within 2 tiles for 150%. 6 s cooldown."},
	{"id": "ash_ward", "name": "Ash Ward", "class": "ashcaller", "mana": 10, "cooldown": 20.0, "duration": 10.0, "per_mana": 2, "text": "For 10 s half of each hit is paid from mana (2 mana a point) while mana lasts. 20 s cooldown."},
	{"id": "salt_charm", "name": "Salt Charm", "class": "saltbinder", "mana": 5, "cooldown": 2.0, "mult": 1.2, "range": 6,
		"power": {"reach": 10, "spin": true},   # T152: its power move, doubled, flung in a spin at every foe within 10 tiles
		"text": "Throw a charm at your target or the nearest foe within 6 tiles for 120%. Its power move is flung in a spin, doubled, at every foe within 10 tiles. 2 s cooldown."},
	{"id": "brine_mend", "name": "Brine Mend", "class": "saltbinder", "mana": 12, "cooldown": 15.0, "duration": 5.0, "heal": 0.25, "text": "Heal 25% of max HP over 5 s. 15 s cooldown."},
	# T122 (SKILLS.md section 5): the level-10 abilities, one a class.
	{"id": "sunder", "name": "Sunder", "class": "sellsword", "clip": "Attack", "mana": 10, "cooldown": 10.0, "mult": 3.0, "range": 1,
		"low": 0.30, "low_mult": 2.0,
		"text": "A two-handed blow on one foe in reach for 300%; a foe under 30% HP takes double. 10 s cooldown."},
	{"id": "cinder_step", "name": "Cinder Step", "class": "ashcaller", "mana": 8, "cooldown": 15.0, "no_mark": true, "reach": 4, "smoulder": 3.0, "dot": 0.25,
		"text": "Vanish in ash and step out up to 4 tiles away from the nearest foes; the floor you left smoulders for 3 s (25% of a hit a second). 15 s cooldown."},
	{"id": "bitter_mark", "name": "Bitter Mark", "class": "saltbinder", "mana": 10, "cooldown": 12.0, "range": 6, "duration": 8.0, "more": 0.20, "dot": 0.25,
		"text": "Mark a foe within 6 tiles for 8 s: it takes 20% more from every source (you, your crew) and the salt eats it, 25% of a hit a second. 12 s cooldown."},
	# The Drowned Captain (owner, 2026-12-03; crew.gd): the id stays "bind_drowned" so saves and the HUD keep it.
	{"id": "bind_drowned", "name": "Drowned Captain", "class": "saltbinder", "mana": 20, "cooldown": 45.0, "duration": 40.0, "mult": 0.5,
		"pool_cd": 10.0, "pool_open": 3.0, "pool_reach": 12,   # T139b: the ring while he is up
		"captain_hp": 0.6, "sailor_hp": 0.15, "sailor_mult": 0.35, "crew_max": 5, "raise_every": 4.0,
		"taunt_every": 6.0, "taunt_range": 3, "taunt_time": 3.0,
		"text": "The Drowned Captain rises from black water beside you for 40 s, follows you and strikes for 50% of your damage. Every 4 s one of his drowned sailors rises (up to five; a new one when one falls), each striking for 35% of his; sailors within 6 tiles of a foe you strike or cast at leap beside it, twice from afar. Every 6 s he roars: foes within 3 tiles turn on him. If he falls, his crew sinks with him. 45 s cooldown. While he is up, a press (no mana, 10 s cooldown) sinks him where he stands and raises him beside you with the sailors that stood, roaring; the pool he left stays open 3 s if it was within 12 tiles: press again to sink and rise from it, free (once). He follows you down stairs and through doors."},
]

# The nine passives (SKILLS.md section 5's numbers). Each is a hook in main.gd.
const PASSIVES := [
	{"id": "heavy_hand", "name": "Heavy Hand", "class": "sellsword", "mana": 1, "every": 4, "mult": 2.0,
		"text": "Each Strike that lands restores 1 mana; every 4th Strike lands for double and stokes a Fury stack."},
	{"id": "hold_the_line", "name": "Hold the Line", "class": "sellsword", "per_foe": 0.05, "cap": 0.25,
		"text": "5% less damage taken for each foe within 1 tile, at most 25%."},
	{"id": "spoils_of_war", "name": "Spoils of War", "class": "sellsword", "heal": 0.04,
		"text": "Each kill heals 4% of max HP."},
	{"id": "flame_script", "name": "Flame Script", "class": "ashcaller", "crit": 0.10, "refund": 0.5,
		"text": "+10% crit chance with spells; a spell crit refunds half its mana."},
	{"id": "far_burning", "name": "Far Burning", "class": "ashcaller", "per_tile": 0.02, "cap": 0.12,
		"text": "+2% spell damage for each tile between you and the foe hit, at most +12%."},
	{"id": "ashen_hide", "name": "Ashen Hide", "class": "ashcaller", "below": 0.3, "every": 60.0,
		"text": "At 30% HP, Ash Ward raises itself, free (once every 60 s)."},
	{"id": "lingering_salt", "name": "Lingering Salt", "class": "saltbinder", "longer": 1.25,
		"text": "Your damage over time lasts a quarter longer."},
	{"id": "brine_blood", "name": "Brine Blood", "class": "saltbinder", "healing": 1.2,
		"text": "+20% healing received (Brine Mend, potions, leech)."},
	{"id": "tithe_of_the_dead", "name": "Tithe of the Dead", "class": "saltbinder", "hp": 0.03, "mp": 3,
		"text": "A foe that dies under your damage over time or your mark gives back 3% HP and 3 mana."},
]

# What each class's trainer teaches, in level order (SKILLS.md section 4; T122 added the level-10 abilities).
# The level-1 lesson is known from the start (gold 0).
const LESSONS := {
	"sellsword": [
		{"id": "cleave", "level": 1, "gold": 0}, {"id": "heavy_hand", "level": 2, "gold": 40},
		{"id": "shoulder_rush", "level": 4, "gold": 80}, {"id": "iron_skin", "level": 6, "gold": 150},
		{"id": "hold_the_line", "level": 8, "gold": 220}, {"id": "sunder", "level": 10, "gold": 320}, {"id": "spoils_of_war", "level": 12, "gold": 450}],
	"ashcaller": [
		{"id": "firebolt", "level": 1, "gold": 0}, {"id": "flame_script", "level": 2, "gold": 40},
		{"id": "flashfire", "level": 4, "gold": 80}, {"id": "ash_ward", "level": 6, "gold": 150},
		{"id": "far_burning", "level": 8, "gold": 220}, {"id": "cinder_step", "level": 10, "gold": 320}, {"id": "ashen_hide", "level": 12, "gold": 450}],
	"saltbinder": [
		{"id": "salt_charm", "level": 1, "gold": 0}, {"id": "lingering_salt", "level": 2, "gold": 40},
		{"id": "brine_mend", "level": 4, "gold": 80}, {"id": "bind_drowned", "level": 6, "gold": 150},
		{"id": "brine_blood", "level": 8, "gold": 220}, {"id": "bitter_mark", "level": 10, "gold": 320}, {"id": "tithe_of_the_dead", "level": 12, "gold": 450}],
}

# Ranks by use (Mir's training): a cast that hits or takes effect earns its base cooldown in points.
# "points" in all, "level" above the lesson's, "bonus" to the ability's main number.
const RANKS := [
	{"rank": 1, "points": 0, "level": 0, "bonus": 0.0},
	{"rank": 2, "points": 120, "level": 2, "bonus": 0.10},
	{"rank": 3, "points": 400, "level": 5, "bonus": 0.20},
]

# The trainers (main.gd NPC_TYPES "train"): the line another class hears.
const REFUSE := {
	"sellsword": "I teach only those who live by the blade.",
	"ashcaller": "I teach only those who carry fire.",
	"saltbinder": "I teach only those the salt has bound.",
}


# An ability's or a passive's row ({} if none).
static func find(id: String) -> Dictionary:
	for a: Dictionary in ABILITIES:
		if a["id"] == id:
			return a
	for p: Dictionary in PASSIVES:
		if p["id"] == id:
			return p
	return {}


static func is_ability(id: String) -> bool:
	for a: Dictionary in ABILITIES:
		if a["id"] == id:
			return true
	return false


# A class's lesson for this id ({} if it teaches none).
static func lesson(cls: String, id: String) -> Dictionary:
	for l: Dictionary in LESSONS.get(cls, []):
		if l["id"] == id:
			return l
	return {}
