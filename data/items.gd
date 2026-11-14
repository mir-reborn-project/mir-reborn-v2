# Items, rarities and loot tables. Numbers are placeholders to tune by playing.
#
# Item fields:
#   name, slot ("weapon" / "armour" / "ring" / "potion"), rarity
#   dmg [min, max]   added to the hero's base damage
#   hp               added to max HP
#   regen            extra HP per second, always on (even in combat)
# Icons are res://items/<id>.png (made by tools/gen_items.py; replaceable).

const RARITY := {
	"common": {"name": "Common", "color": Color(0.88, 0.88, 0.85)},
	"magic": {"name": "Magic", "color": Color(0.45, 0.65, 1.0)},
	"rare": {"name": "Rare", "color": Color(1.0, 0.78, 0.3)},
}

const ITEMS := {
	"rusty_sword": {"name": "Rusty Shortsword", "slot": "weapon", "rarity": "common", "dmg": [1, 2]},
	"bronze_blade": {"name": "Bronze Blade", "slot": "weapon", "rarity": "common", "dmg": [2, 3]},
	"ashwood_sabre": {"name": "Ashwood Sabre", "slot": "weapon", "rarity": "magic", "dmg": [3, 5]},
	"dens_fang": {"name": "Den Mother's Fang", "slot": "weapon", "rarity": "rare", "dmg": [5, 8], "hp": 5},

	"padded_tunic": {"name": "Padded Tunic", "slot": "armour", "rarity": "common", "hp": 10},
	"studded_leather": {"name": "Studded Leather", "slot": "armour", "rarity": "magic", "hp": 20},
	"emberhide_vest": {"name": "Emberhide Vest", "slot": "armour", "rarity": "rare", "hp": 35, "regen": 0.5},

	"copper_band": {"name": "Copper Band", "slot": "ring", "rarity": "common", "dmg": [0, 1]},
	"mending_ring": {"name": "Ring of Mending", "slot": "ring", "rarity": "magic", "regen": 1.0},
	"cinder_ring": {"name": "Cinder Ring", "slot": "ring", "rarity": "rare", "dmg": [2, 2], "hp": 10},

	"potion": {"name": "Healing Potion", "slot": "potion", "rarity": "common"},
}

# Per monster type: each entry rolls independently.
#   {"chance": p, "gold": [min, max]}      a pile of gold
#   {"chance": p, "item": id}              that item
#   {"chance": p, "one_of": [ids...]}      one of these, picked at random
const LOOT := {
	"fox": [
		{"chance": 0.6, "gold": [2, 6]},
		{"chance": 0.10, "item": "potion"},
		{"chance": 0.05, "one_of": ["rusty_sword", "padded_tunic", "copper_band"]},
	],
	"bramble": [
		{"chance": 0.7, "gold": [3, 8]},
		{"chance": 0.12, "item": "potion"},
		{"chance": 0.08, "one_of": ["rusty_sword", "padded_tunic", "copper_band", "bronze_blade"]},
		{"chance": 0.02, "one_of": ["ashwood_sabre", "studded_leather", "mending_ring"]},
	],
	"skeleton": [
		{"chance": 0.8, "gold": [5, 12]},
		{"chance": 0.15, "item": "potion"},
		{"chance": 0.10, "one_of": ["rusty_sword", "bronze_blade", "copper_band"]},
		{"chance": 0.04, "one_of": ["ashwood_sabre", "studded_leather", "mending_ring"]},
	],
	"drowned": [
		{"chance": 0.7, "gold": [4, 14]},
		{"chance": 0.2, "item": "potion"},
		{"chance": 0.08, "one_of": ["padded_tunic", "copper_band", "bronze_blade"]},
		{"chance": 0.05, "one_of": ["studded_leather", "mending_ring", "ashwood_sabre"]},
	],
	"cub": [
		{"chance": 0.5, "gold": [1, 4]},
		{"chance": 0.08, "item": "potion"},
	],
	"ashen": [
		{"chance": 0.8, "gold": [5, 12]},
		{"chance": 0.2, "item": "potion"},
		{"chance": 0.12, "one_of": ["bronze_blade", "padded_tunic", "copper_band", "rusty_sword"]},
		{"chance": 0.06, "one_of": ["ashwood_sabre", "studded_leather", "mending_ring"]},
	],
	"ember": [
		{"chance": 1.0, "gold": [60, 100]},
		{"chance": 1.0, "item": "potion"},
		{"chance": 1.0, "item": "potion"},
		{"chance": 1.0, "one_of": ["dens_fang", "emberhide_vest", "cinder_ring"]},
		{"chance": 0.35, "one_of": ["ashwood_sabre", "studded_leather", "mending_ring"]},
	],
}
