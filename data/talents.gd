extends RefCounted
# Talent trees (content only). Three trees of four talents, top to bottom; a talent
# needs at least one rank in the talent above it. Row 1 is the tree's ability
# ("ability": true, 1 rank; "mana" = cost; usable via abilities.gd, numbers on the talent). "stat" is summed by talents.gd.

# Reset price: RESET_COST_PER_LEVEL gold x the hero's level; free below RESET_FREE_BELOW.
const RESET_COST_PER_LEVEL := 5
const RESET_FREE_BELOW := 5

const TREES := [
	{"id": "blade", "name": "Blade", "class": "sellsword", "talents": [
		{"id": "cleave", "name": "Cleave", "ability": true, "clip": "Attack", "max": 1, "mana": 8, "cooldown": 6.0, "mult": 1.5, "range": 1, "text": "Ability: strike all foes within 1 tile for 150%. 6 s cooldown."},
		{"id": "keen_edge", "name": "Keen Edge", "stat": "dmg", "per": 2, "max": 3, "text": "+2 damage per rank."},
		{"id": "killing_eye", "name": "Killing Eye", "stat": "crit", "per": 5, "max": 3, "text": "+5% chance per rank to strike for double."},
		{"id": "reaper", "name": "Reaper", "max": 1, "cooldown": 4.0, "mult": 2.0, "text": "Cleave hits for 200%, 4 s cooldown."},
	]},
	{"id": "bulwark", "name": "Bulwark", "class": "sellsword", "talents": [
		{"id": "iron_skin", "name": "Iron Skin", "ability": true, "max": 1, "mana": 10, "cooldown": 20.0, "duration": 5.0, "taken": 0.5, "text": "Ability: take half damage for 5 s. 20 s cooldown."},
		{"id": "toughness", "name": "Toughness", "stat": "hp", "per": 15, "max": 3, "text": "+15 max HP per rank."},
		{"id": "second_wind", "name": "Second Wind", "stat": "regen", "per": 1.0, "max": 3, "text": "+1 HP/s regeneration per rank."},
		{"id": "unbroken", "name": "Unbroken", "max": 1, "heal": 0.2, "text": "Iron Skin also heals 20% of max HP."},
	]},
	{"id": "vanguard", "name": "Vanguard", "class": "sellsword", "talents": [
		{"id": "shoulder_rush", "name": "Shoulder Rush", "ability": true, "clip": "Attack", "max": 1, "mana": 6, "cooldown": 8.0, "mult": 1.2, "range": 4, "stun": 1.0, "text": "Ability: dash to your target or the nearest foe within 4 tiles, strike it for 120% and stun it for 1 s. 8 s cooldown."},
		{"id": "rush_force", "name": "Rush Force", "stat": "rush_dmg", "per": 20, "max": 3, "text": "+20% Shoulder Rush damage per rank."},
		{"id": "iron_lungs", "name": "Iron Lungs", "stat": "mp", "per": 10, "max": 3, "text": "+10 max mana per rank."},
		{"id": "battering_ram", "name": "Battering Ram", "max": 1, "text": "Shoulder Rush also strikes foes within 1 tile of its target."},
	]},
	{"id": "ember", "name": "Ember", "class": "ashcaller", "talents": [
		{"id": "firebolt", "name": "Firebolt", "ability": true, "max": 1, "mana": 6, "cooldown": 4.0, "mult": 2.0, "range": 6, "text": "Ability: bolt of fire for 200% at your target or the nearest foe within 6 tiles. 4 s cooldown."},
		{"id": "kindling", "name": "Kindling", "stat": "firebolt_dmg", "per": 20, "max": 3, "text": "+20% Firebolt damage per rank."},
		{"id": "quick_spark", "name": "Quick Spark", "stat": "firebolt_cd", "per": 0.5, "max": 3, "text": "Firebolt cooldown -0.5 s per rank."},
		{"id": "wildfire", "name": "Wildfire", "max": 1, "splash": 0.5, "text": "Firebolt also hits foes within 1 tile of its target for half damage."},
	]},
	{"id": "flame", "name": "Flame", "class": "ashcaller", "talents": [
		{"id": "flashfire", "name": "Flashfire", "ability": true, "max": 1, "mana": 12, "cooldown": 8.0, "mult": 1.3, "range": 2, "text": "Ability: a ring of fire burns every foe within 2 tiles for 130%. 8 s cooldown."},
		{"id": "searing", "name": "Searing", "stat": "flash_dmg", "per": 20, "max": 3, "text": "+20% Flashfire damage per rank."},
		{"id": "spark_eye", "name": "Spark Eye", "stat": "crit", "per": 5, "max": 3, "text": "+5% chance per rank to strike for double."},
		{"id": "wide_ring", "name": "Wide Ring", "max": 1, "range": 3, "text": "Flashfire reaches 3 tiles."},
	]},
	{"id": "ward", "name": "Ward", "class": "ashcaller", "talents": [
		{"id": "ash_ward", "name": "Ash Ward", "ability": true, "max": 1, "mana": 10, "cooldown": 20.0, "duration": 10.0, "per_mana": 2, "text": "Ability: for 10 s half of each hit is paid from mana (2 mana a point) while mana lasts. 20 s cooldown."},
		{"id": "deep_well", "name": "Deep Well", "stat": "mp", "per": 15, "max": 3, "text": "+15 max mana per rank."},
		{"id": "clear_mind", "name": "Clear Mind", "stat": "mp_regen", "per": 1.0, "max": 3, "text": "+1 mana/s per rank."},
		{"id": "burning_ward", "name": "Burning Ward", "max": 1, "fire": 6, "text": "While Ash Ward is up, a monster that bites you takes 6 fire damage."},
	]},
		{"id": "charms", "name": "Charms", "class": "saltbinder", "talents": [
			{"id": "salt_charm", "name": "Salt Charm", "ability": true, "max": 1, "mana": 5, "cooldown": 2.0, "mult": 1.6, "range": 6, "text": "Ability: throw a charm at your target or the nearest foe within 6 tiles for 160%. 2 s cooldown."},
			{"id": "sharp_salt", "name": "Sharp Salt", "stat": "charm_dmg", "per": 20, "max": 3, "text": "+20% Salt Charm damage per rank."},
			{"id": "quick_hand", "name": "Quick Hand", "stat": "charm_cd", "per": 0.3, "max": 3, "text": "Salt Charm cooldown -0.3 s per rank."},
			{"id": "marsh_rot", "name": "Marsh Rot", "max": 1, "rot": 0.6, "rot_time": 4.0, "text": "Charms also rot the foe: 60% of the hit over 4 s."},
		]},
		{"id": "mending", "name": "Mending", "class": "saltbinder", "talents": [
			{"id": "brine_mend", "name": "Brine Mend", "ability": true, "max": 1, "mana": 12, "cooldown": 12.0, "duration": 5.0, "heal": 0.35, "text": "Ability: heals 35% of max HP over 5 s. 12 s cooldown."},
			{"id": "deep_brine", "name": "Deep Brine", "stat": "hp", "per": 15, "max": 3, "text": "+15 max HP per rank."},
			{"id": "still_water", "name": "Still Water", "stat": "mp_regen", "per": 1.0, "max": 3, "text": "+1 mana/s per rank."},
			{"id": "salt_circle", "name": "Salt Circle", "max": 1, "taken": 0.7, "text": "While Brine Mend heals, take 30% less damage."},
		]},
		# The Drowned Captain (owner, 2026-12-03: Binding becomes the familiar's; crew.gd). The ability keeps the id
		# "bind_drowned" so saves and the HUD keep it; Grasping Deep took Two Bound's place (saved ranks in it come back).
		{"id": "binding", "name": "Binding", "class": "saltbinder", "talents": [
			{"id": "bind_drowned", "name": "Drowned Captain", "ability": true, "max": 1, "mana": 20, "cooldown": 45.0, "duration": 40.0, "mult": 0.6,
				"captain_hp": 0.6, "sailor_hp": 0.15, "sailor_mult": 0.4, "crew_max": 5, "raise_every": 4.0,
				"taunt_every": 6.0, "taunt_range": 3, "taunt_time": 3.0,
				"text": "Ability: the Drowned Captain rises from black water for 40 s, follows you and strikes for 60% of your damage. Every 4 s one of his drowned sailors rises (up to five; a new one when one falls), each striking for 40% of his. Every 6 s he roars: foes within 3 tiles turn on him. If he falls, his crew sinks with him. 45 s cooldown."},
			{"id": "thrall_might", "name": "Crew's Might", "stat": "thrall_dmg", "per": 25, "max": 3, "text": "+25% damage for the Captain and his crew per rank."},
			{"id": "long_binding", "name": "Long Binding", "stat": "thrall_time", "per": 10, "max": 3, "text": "+10 s for the Captain per rank."},
			{"id": "grasping_deep", "name": "Grasping Deep", "max": 1, "mult": 0.2, "range": 3, "slow_time": 1.2, "text": "With all five sailors up, drowned hands grab from the floor at every foe within 3 tiles of a sailor: 20% of your damage each second, and half speed."},
		]},
]


static func find(id: String) -> Dictionary:
	for t: Dictionary in TREES:
		for tl: Dictionary in t["talents"]:
			if tl["id"] == id:
				return tl
	return {}


# The talent above this one in its tree ({} for row 1).
static func above(id: String) -> Dictionary:
	for t: Dictionary in TREES:
		var list: Array = t["talents"]
		for i in list.size():
			if list[i]["id"] == id:
				return list[i - 1] if i > 0 else {}
	return {}
