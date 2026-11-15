extends RefCounted
# Passive talents: three small trees, one talent point per level (level - 1 points in total).
# Each talent: name, per-rank text, max rank, and "req" = points needed in the same tree
# before it unlocks. "stat" is read by Inventory.talent_total(stat) and used in main.gd.

const TREES := [
	{"id": "might", "name": "Might", "talents": [
		{"id": "strong_arm", "name": "Strong Arm", "stat": "dmg", "per": 1, "max": 5, "req": 0,
			"text": "+1 damage per rank"},
		{"id": "keen_edge", "name": "Keen Edge", "stat": "crit", "per": 4, "max": 5, "req": 0,
			"text": "+4% chance to hit for double damage"},
		{"id": "brutality", "name": "Brutality", "stat": "dmg", "per": 2, "max": 3, "req": 3,
			"text": "+2 damage per rank"},
	]},
	{"id": "vigor", "name": "Vigor", "talents": [
		{"id": "tough_hide", "name": "Tough Hide", "stat": "hp", "per": 8, "max": 5, "req": 0,
			"text": "+8 max HP per rank"},
		{"id": "recovery", "name": "Recovery", "stat": "regen", "per": 0.3, "max": 3, "req": 0,
			"text": "+0.3 HP/s regeneration per rank"},
		{"id": "stoneskin", "name": "Stoneskin", "stat": "guard", "per": 1, "max": 3, "req": 3,
			"text": "-1 damage taken per rank"},
	]},
	{"id": "fortune", "name": "Fortune", "talents": [
		{"id": "greed", "name": "Greed", "stat": "gold", "per": 10, "max": 5, "req": 0,
			"text": "+10% gold from drops"},
		{"id": "quick_learner", "name": "Quick Learner", "stat": "xp", "per": 5, "max": 5, "req": 0,
			"text": "+5% XP from kills"},
		{"id": "potion_mastery", "name": "Potion Mastery", "stat": "potion", "per": 10, "max": 3, "req": 3,
			"text": "+10 HP healed by potions"},
	]},
]


static func find(id: String) -> Dictionary:
	for t: Dictionary in TREES:
		for tl: Dictionary in t["talents"]:
			if tl["id"] == id:
				return tl
	return {}


static func tree_of(id: String) -> Dictionary:
	for t: Dictionary in TREES:
		for tl: Dictionary in t["talents"]:
			if tl["id"] == id:
				return t
	return {}
