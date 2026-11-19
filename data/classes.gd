extends RefCounted
# The three classes the start screen offers (content only). Owner request
# 2026-11-19: warrior, wizard and a Mir-style mystic, original names (kept by
# the owner); they are part of v0.1. Text and numbers are first drafts.
#   role / tagline   shown under the name
#   bars             start-screen ratings, 0-5
#   skills           what the class's talent trees will hold (not built yet)
#   power            the kill-stack resource; each kill adds a stack that
#                    strengthens the skill the player marks in the talent window
#   body / weapon    rendered sprite sets worn until the class has its own renders
#   hp / mp          level-1 health and mana (the Sellsword keeps today's 80 HP)
#   mp_per_level     mana gained per level
#   dmg_mult         basic-attack damage multiplier
#   power_max        most kill-power stacks

const CLASSES := [
	{"id": "sellsword", "name": "Sellsword", "role": "Warrior", "tagline": "Steel for hire",
		"text": "Came to Saltmere for the coin and stayed for the fighting. Heavy armour and a long blade: stands in the middle of a pack and cuts it apart.",
		"bars": {"Health": 5, "Mana": 1, "Melee": 5, "Magic": 0},
		"skills": ["Cleave", "Iron Skin", "Shoulder Rush"],
		"power": "Fury", "power_text": "Every kill stokes Fury. Each stack sharpens the skill you choose.",
		"body": "hero_leather", "weapon": "hero_w_sabre", "hp": 80, "mp": 30, "mp_per_level": 2,
		"dmg_mult": 1.0, "power_max": 5},
	{"id": "ashcaller", "name": "Ashcaller", "role": "Wizard", "tagline": "Fire from afar",
		"text": "Reads the burnt script from the Hollow Deep. Burns whole packs before they close in, and falls fast if they do.",
		"bars": {"Health": 2, "Mana": 5, "Melee": 1, "Magic": 5},
		"skills": ["Firebolt", "Flashfire", "Ash Ward"],
		"power": "Cinders", "power_text": "Every kill leaves Cinders. Each stack makes the spell you choose burn hotter.",
		"body": "hero_ember", "weapon": "", "hp": 55, "mp": 90, "mp_per_level": 6,
		"dmg_mult": 0.6, "power_max": 5},
	{"id": "saltbinder", "name": "Saltbinder", "role": "Mystic", "tagline": "Charms, mending and the drowned",
		"text": "Keeper of the marsh shrines. Throws salt-warded charms, mends wounds, rots foes from within, and binds one of the Drowned to fight at their side.",
		"bars": {"Health": 3, "Mana": 4, "Melee": 2, "Magic": 3},
		"skills": ["Salt Charm", "Brine Mend", "Marsh Rot", "Bind the Drowned"],
		"power": "Tithe", "power_text": "Every kill pays a tithe of spirit. Each stack strengthens the charm you choose.",
		"body": "hero_padded", "weapon": "hero_w_fang", "hp": 68, "mp": 70, "mp_per_level": 4,
		"dmg_mult": 0.8, "power_max": 5},
]


static func find(id: String) -> Dictionary:
	for c: Dictionary in CLASSES:
		if c["id"] == id:
			return c
	return {}
