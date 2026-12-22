extends RefCounted
# Talent trees (content only; T123, SKILLS.md section 5). Three trees a class, four rows; a talent needs at
# least one rank in a talent of the row above. Row 2 is a fork ("fork": true): buying one locks the other until
# a Reset (talents.gd can_buy). Every talent changes an ability; "stat" is summed by talents.gd (per rank).

# Reset price: RESET_COST_PER_LEVEL gold x the hero's level; free below RESET_FREE_BELOW.
const RESET_COST_PER_LEVEL := 5
const RESET_FREE_BELOW := 5

const TREES := [
	# Sellsword (SKILLS.md section 5)
	{"id": "blade", "name": "Blade", "class": "sellsword", "talents": [
		{"id": "keen_edge", "name": "Keen Edge", "row": 1, "stat": "cleave_dmg", "per": 10, "max": 3, "text": "Cleave +10% a rank."},
		{"id": "wide_arc", "name": "Wide Arc", "row": 2, "fork": true, "max": 1, "range": 1, "text": "Cleave strikes every foe within 1 tile, not only the three in front."},
		{"id": "deep_cut", "name": "Deep Cut", "row": 2, "fork": true, "max": 1, "dot": 0.4, "time": 4.0, "text": "Cleave's hits bleed 40% of the hit over 4 s."},
		{"id": "whirling_steel", "name": "Whirling Steel", "row": 3, "stat": "cleave_cd", "per": 0.3, "max": 3, "text": "Cleave's cooldown -0.3 s a rank."},
		{"id": "reaper", "name": "Reaper", "row": 4, "max": 1, "cooldown": 4.5, "mult": 1.4, "range": 2, "text": "Cleave becomes the full turn: every foe within 2 tiles for 140%. 4.5 s cooldown."},
	]},
	{"id": "bulwark", "name": "Bulwark", "class": "sellsword", "talents": [
		{"id": "toughened", "name": "Toughened", "row": 1, "stat": "skin_time", "per": 1.0, "max": 3, "text": "Iron Skin +1 s a rank."},
		{"id": "unbroken", "name": "Unbroken", "row": 2, "fork": true, "max": 1, "heal": 0.15, "text": "Iron Skin heals 15% of max HP."},
		{"id": "thorned_skin", "name": "Thorned Skin", "row": 2, "fork": true, "max": 1, "back": 0.5, "text": "While Iron Skin is up, a biter takes half its bite back."},
		{"id": "hold_fast", "name": "Hold Fast", "row": 3, "max": 3, "per_foe": 0.02, "cap": 0.05, "text": "Hold the Line +2% a foe and +5% to its cap a rank."},
		{"id": "iron_call", "name": "Iron Call", "row": 4, "max": 1, "range": 3, "count": 2, "text": "Iron Skin roars: every foe within 3 tiles turns on you and steps in, and Hold the Line counts each twice while it lasts."},
	]},
	{"id": "vanguard", "name": "Vanguard", "class": "sellsword", "talents": [
		{"id": "rush_force", "name": "Rush Force", "row": 1, "stat": "rush_dmg", "per": 20, "max": 3, "text": "Shoulder Rush +20% a rank."},
		{"id": "battering_ram", "name": "Battering Ram", "row": 2, "fork": true, "max": 1, "text": "Shoulder Rush strikes the foes beside its target too."},
		{"id": "long_charge", "name": "Long Charge", "row": 2, "fork": true, "max": 1, "range": 6, "stun": 2.0, "text": "Shoulder Rush reaches 6 tiles and stuns for 2 s."},
		{"id": "headsman", "name": "Headsman", "row": 3, "stat": "sunder_low", "per": 5, "max": 3, "text": "Sunder's threshold +5% a rank (30% to 45%)."},
		{"id": "relentless", "name": "Relentless", "row": 4, "max": 1, "text": "Shoulder Rush makes Sunder ready; a Sunder kill makes Shoulder Rush ready."},
	]},
	# Ashcaller
	{"id": "ember", "name": "Ember", "class": "ashcaller", "talents": [
		{"id": "kindling", "name": "Kindling", "row": 1, "stat": "firebolt_dmg", "per": 15, "max": 3, "text": "Firebolt +15% a rank."},
		{"id": "wildfire", "name": "Wildfire", "row": 2, "fork": true, "max": 1, "splash": 0.5, "text": "The foes beside Firebolt's target take half."},
		{"id": "searing_mark", "name": "Searing Mark", "row": 2, "fork": true, "max": 1, "dot": 0.4, "time": 4.0, "text": "Firebolt's target burns for 40% of the hit over 4 s."},
		{"id": "quick_spark", "name": "Quick Spark", "row": 3, "stat": "firebolt_cd", "per": 0.5, "max": 3, "text": "Firebolt's cooldown -0.5 s a rank."},
		{"id": "leaping_flame", "name": "Leaping Flame", "row": 4, "max": 1, "count": 2, "range": 3, "mult": 0.5, "text": "Firebolt leaps on to two more foes within 3 tiles of its target for 50%."},
	]},
	{"id": "flame", "name": "Flame", "class": "ashcaller", "talents": [
		{"id": "searing", "name": "Searing", "row": 1, "stat": "flash_dmg", "per": 20, "max": 3, "text": "Flashfire +20% a rank."},
		{"id": "wide_ring", "name": "Wide Ring", "row": 2, "fork": true, "max": 1, "range": 3, "text": "Flashfire reaches 3 tiles."},
		{"id": "burning_ground", "name": "Burning Ground", "row": 2, "fork": true, "max": 1, "time": 4.0, "dot": 0.25, "text": "Flashfire's floor burns for 4 s, 25% of a hit a second to foes on it."},
		{"id": "spark_eye", "name": "Spark Eye", "row": 3, "stat": "spell_crit", "per": 5, "max": 3, "text": "+5% spell crit a rank."},
		{"id": "backdraft", "name": "Backdraft", "row": 4, "max": 1, "stun": 0.8, "text": "Flashfire throws the foes it hits a tile back and dazes them for 0.8 s."},
	]},
	{"id": "ward", "name": "Ward", "class": "ashcaller", "talents": [
		{"id": "dense_ash", "name": "Dense Ash", "row": 1, "stat": "ward_mana", "per": 0.25, "max": 3, "text": "Ash Ward pays 0.25 mana less a point a rank (2 to 1.25)."},
		{"id": "burning_ward", "name": "Burning Ward", "row": 2, "fork": true, "max": 1, "fire": 0.3, "text": "While Ash Ward is up, a biter takes 30% of a hit as fire."},
		{"id": "cinder_veil", "name": "Cinder Veil", "row": 2, "fork": true, "max": 1, "cooldown": 5.0, "ward": 4.0, "text": "Cinder Step's cooldown -5 s, and it leaves Ash Ward up for 4 s."},
		{"id": "deep_well", "name": "Deep Well", "row": 3, "stat": "mp", "per": 15, "max": 3, "text": "+15 max mana a rank."},
		{"id": "rekindle", "name": "Rekindle", "row": 4, "max": 1, "every": 90.0, "mana": 0.3, "text": "Once every 90 s a blow that would kill you leaves you at 1 HP, casts Cinder Step and restores 30% mana."},
	]},
	# Saltbinder
	{"id": "charms", "name": "Charms", "class": "saltbinder", "talents": [
		{"id": "sharp_salt", "name": "Sharp Salt", "row": 1, "stat": "charm_dmg", "per": 15, "max": 3, "text": "Salt Charm +15% a rank."},
		{"id": "marsh_rot", "name": "Marsh Rot", "row": 2, "fork": true, "max": 1, "rot": 0.25, "rot_time": 4.0, "text": "The charm rots its foe for 25% of the hit over 4 s."},
		{"id": "salt_shards", "name": "Salt Shards", "row": 2, "fork": true, "max": 1, "count": 3, "mult": 0.6, "text": "The charm bursts: three foes beside the target take 60%."},
		{"id": "quick_hand", "name": "Quick Hand", "row": 3, "stat": "charm_cd", "per": 0.15, "max": 3, "text": "Salt Charm's cooldown -0.15 s a rank."},
		{"id": "creeping_blight", "name": "Creeping Blight", "row": 4, "max": 1, "count": 2, "range": 2, "text": "When a foe dies under your damage over time, what was left of it creeps on to the two nearest foes within 2 tiles."},
	]},
	{"id": "mending", "name": "Mending", "class": "saltbinder", "talents": [
		{"id": "deep_brine", "name": "Deep Brine", "row": 1, "stat": "mend_heal", "per": 3, "max": 3, "text": "Brine Mend heals +3% of max HP a rank."},
		{"id": "salt_circle", "name": "Salt Circle", "row": 2, "fork": true, "max": 1, "taken": 0.6, "text": "Take 40% less while Brine Mend heals."},
		{"id": "quick_mend", "name": "Quick Mend", "row": 2, "fork": true, "max": 1, "duration": 3.0, "cooldown": 3.0, "text": "Brine Mend heals over 3 s and its cooldown is 3 s shorter."},
		{"id": "bitterness", "name": "Bitterness", "row": 3, "stat": "mark_more", "per": 5, "max": 3, "text": "Bitter Mark +5% a rank (20% to 35%)."},
		{"id": "blood_tithe", "name": "Blood Tithe", "row": 4, "max": 1, "heal": 0.1, "text": "10% of all damage dealt to your marked foe heals you (yours and the crew's)."},
	]},
	# The Drowned Captain's tree (owner, 2026-12-03; crew.gd).
	{"id": "binding", "name": "Binding", "class": "saltbinder", "talents": [
		{"id": "crews_might", "name": "Crew's Might", "row": 1, "stat": "thrall_dmg", "per": 10, "max": 3, "text": "The Captain and his crew +10% a rank."},
		{"id": "long_binding", "name": "Long Binding", "row": 2, "fork": true, "max": 1, "text": "The Captain stays until he falls. If he falls, the ring raises him again once its 45 s from his last raise are up."},
		{"id": "hard_crew", "name": "Hard Crew", "row": 2, "fork": true, "max": 1, "hp": 1.5, "taunt_every": 4.0, "text": "The crew has half as much HP again and the Captain roars every 4 s."},
		{"id": "swift_tide", "name": "Swift Tide", "row": 3, "stat": "raise_sooner", "per": 1.0, "max": 3, "text": "A sailor rises 1 s sooner a rank (4 s to 1 s)."},
		{"id": "grasping_deep", "name": "Grasping Deep", "row": 4, "fork": true, "max": 1, "mult": 0.2, "range": 3, "slow_time": 1.2, "text": "With all five sailors up, drowned hands grab from the floor at every foe within 3 tiles of a sailor: 20% of your damage each second, and half speed."},
		{"id": "press_gang", "name": "Press Gang", "row": 4, "fork": true, "max": 1, "hp": 0.3, "life": 12.0, "mult": 0.5, "max_up": 6, "leash": 6, "rise_after": 0.8, "step": 2.0, "attack": 1.3, "text": "A foe the crew kills (not an elite or boss) rises as a turned one: slow, with a sliver of life that drains over 12 s, and half its own damage. Up to six; none stray past 6 tiles of the Captain."},
	]},
]


static func find(id: String) -> Dictionary:
	for t: Dictionary in TREES:
		for tl: Dictionary in t["talents"]:
			if tl["id"] == id:
				return tl
	return {}


# The talents of the row above this one in its tree ([] for row 1): one rank in any of them opens this one.
static func row_above(id: String) -> Array:
	for t: Dictionary in TREES:
		for tl: Dictionary in t["talents"]:
			if tl["id"] == id:
				return t["talents"].filter(func(x): return int(x["row"]) == int(tl["row"]) - 1)
	return []


# The other half of a row-2 fork ("" when the talent is no fork).
static func fork_of(id: String) -> String:
	for t: Dictionary in TREES:
		for tl: Dictionary in t["talents"]:
			if tl["id"] == id and tl.get("fork", false):
				for o: Dictionary in t["talents"]:
					if o["id"] != id and o.get("fork", false) and int(o["row"]) == int(tl["row"]):
						return o["id"]
	return ""
