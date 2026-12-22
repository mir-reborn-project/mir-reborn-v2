# Items, rarities and loot tables. Numbers are placeholders to tune by playing.
#
# Item fields:
#   name, slot ("weapon" / "armour" / "ring" / "potion" / "tonic" / "salt" / "stone" / "trophy"), rarity
#   dmg [min, max]   added to the hero's base damage
#   hp               added to max HP
#   regen            extra HP per second, always on (even in combat)
#   value            the merchant's price in gold; he buys it back for SELL_RATE of that
#   leech            share of the Strike's damage that heals you (T124; under data/stones.gd LEECH_CAP)
#   stone, grade     a stone (slot "stone", T124): its kind in data/stones.gd and "rough" / "cut" / "polished"
# Icons are res://items/<id>.png (made by tools/gen_items.py; replaceable).

const RARITY := {
	"common": {"name": "Common", "color": Color(0.88, 0.88, 0.85)},
	"magic": {"name": "Magic", "color": Color(0.45, 0.65, 1.0)},
	"rare": {"name": "Rare", "color": Color(1.0, 0.55, 0.15)},
}

const ITEMS := {
	"rusty_sword": {"name": "Rusty Shortsword", "slot": "weapon", "look": "rusty", "rarity": "common", "dmg": [1, 2], "value": 20},
	"bronze_blade": {"name": "Bronze Blade", "slot": "weapon", "look": "bronze", "rarity": "common", "dmg": [2, 3], "value": 45},
	"ashwood_sabre": {"name": "Ashwood Sabre", "slot": "weapon", "look": "sabre", "rarity": "magic", "dmg": [3, 5], "value": 60},
	"dens_fang": {"name": "Den Mother's Fang", "slot": "weapon", "look": "fang", "rarity": "rare", "dmg": [5, 8], "hp": 5, "leech": 0.04, "value": 400},

	"padded_tunic": {"name": "Padded Tunic", "slot": "armour", "look": "padded", "rarity": "common", "hp": 10, "value": 30},
	"studded_leather": {"name": "Studded Leather", "slot": "armour", "look": "leather", "rarity": "magic", "hp": 20, "value": 220},
	"emberhide_vest": {"name": "Emberhide Vest", "slot": "armour", "look": "ember", "rarity": "rare", "hp": 35, "regen": 0.5, "value": 450},

	"copper_band": {"name": "Copper Band", "slot": "ring", "rarity": "common", "dmg": [0, 1], "value": 35},
	"mending_ring": {"name": "Ring of Mending", "slot": "ring", "rarity": "magic", "regen": 1.0, "value": 150},
	"cinder_ring": {"name": "Cinder Ring", "slot": "ring", "rarity": "rare", "dmg": [2, 2], "hp": 10, "value": 380},

	"potion": {"name": "Healing Potion", "slot": "potion", "rarity": "common", "value": 60},
	"tonic": {"name": "Mana Tonic", "slot": "tonic", "rarity": "common", "restore_mp": 30, "value": 40},
	# T69: salts ride the belt (Inventory.salts), read from the HUD's Salts ring (main.use_salt). Names are placeholders.
	"salt_home": {"name": "Homeward Salt", "slot": "salt", "salt": "home", "rarity": "common", "value": 25, "text": "Takes you to Saltmere's plaza. A hit breaks the spell."},
	"salt_day": {"name": "Daylight Salt", "slot": "salt", "salt": "day", "rarity": "common", "value": 15, "text": "From a dungeon, to its mouth."},
	"salt_drift": {"name": "Drifting Salt", "slot": "salt", "salt": "drift", "rarity": "common", "value": 10, "text": "A free tile 30 or more tiles away. Not underground."},
	# T124: the six stones in three grades (data/stones.gd, SKILLS.md section 6), set into abilities' rings in the
	# talent panel; Odric buys them (SELL_RATE) and never sells them.
	"toadstone_rough": {"name": "Rough Toadstone", "slot": "stone", "stone": "toadstone", "grade": "rough", "rarity": "common", "value": 40},
	"toadstone_cut": {"name": "Cut Toadstone", "slot": "stone", "stone": "toadstone", "grade": "cut", "rarity": "magic", "value": 120},
	"toadstone_polished": {"name": "Polished Toadstone", "slot": "stone", "stone": "toadstone", "grade": "polished", "rarity": "rare", "value": 300},
	"coal_garnet_rough": {"name": "Rough Coal Garnet", "slot": "stone", "stone": "coal_garnet", "grade": "rough", "rarity": "common", "value": 40},
	"coal_garnet_cut": {"name": "Cut Coal Garnet", "slot": "stone", "stone": "coal_garnet", "grade": "cut", "rarity": "magic", "value": 120},
	"coal_garnet_polished": {"name": "Polished Coal Garnet", "slot": "stone", "stone": "coal_garnet", "grade": "polished", "rarity": "rare", "value": 300},
	"rime_pearl_rough": {"name": "Rough Rime Pearl", "slot": "stone", "stone": "rime_pearl", "grade": "rough", "rarity": "common", "value": 40},
	"rime_pearl_cut": {"name": "Cut Rime Pearl", "slot": "stone", "stone": "rime_pearl", "grade": "cut", "rarity": "magic", "value": 120},
	"rime_pearl_polished": {"name": "Polished Rime Pearl", "slot": "stone", "stone": "rime_pearl", "grade": "polished", "rarity": "rare", "value": 300},
	"thunder_egg_rough": {"name": "Rough Thunder Egg", "slot": "stone", "stone": "thunder_egg", "grade": "rough", "rarity": "common", "value": 40},
	"thunder_egg_cut": {"name": "Cut Thunder Egg", "slot": "stone", "stone": "thunder_egg", "grade": "cut", "rarity": "magic", "value": 120},
	"thunder_egg_polished": {"name": "Polished Thunder Egg", "slot": "stone", "stone": "thunder_egg", "grade": "polished", "rarity": "rare", "value": 300},
	"bloodstone_rough": {"name": "Rough Bloodstone", "slot": "stone", "stone": "bloodstone", "grade": "rough", "rarity": "common", "value": 40},
	"bloodstone_cut": {"name": "Cut Bloodstone", "slot": "stone", "stone": "bloodstone", "grade": "cut", "rarity": "magic", "value": 120},
	"bloodstone_polished": {"name": "Polished Bloodstone", "slot": "stone", "stone": "bloodstone", "grade": "polished", "rarity": "rare", "value": 300},
	"hagstone_rough": {"name": "Rough Hagstone", "slot": "stone", "stone": "hagstone", "grade": "rough", "rarity": "common", "value": 40},
	"hagstone_cut": {"name": "Cut Hagstone", "slot": "stone", "stone": "hagstone", "grade": "cut", "rarity": "magic", "value": 120},
	"hagstone_polished": {"name": "Polished Hagstone", "slot": "stone", "stone": "hagstone", "grade": "polished", "rarity": "rare", "value": 300},
	# T129c: what the captain's bounties ask for (data/quests.gd); they stack. Placeholder icons.
	"bramble_pelt": {"name": "Bramble Pelt", "slot": "trophy", "rarity": "common", "value": 6},
	"ashen_pelt": {"name": "Ashen Pelt", "slot": "trophy", "rarity": "common", "value": 9},
	"gloom_pelt": {"name": "Gloom Pelt", "slot": "trophy", "rarity": "common", "value": 20},
}

# The Saltmere merchant's wares. Each entry: "id" (an ITEMS key) and optional
# "lv", the minimum hero level to see it (default 1). Use ware_ids(level) to get
# the list a hero of that level sees. He pays SELL_RATE of an item's value when
# buying it from you (rounded down, at least 1 gold).
const SHOP_STOCK := [
	{"id": "potion"},
	{"id": "tonic"},
	{"id": "salt_home"},
	{"id": "salt_day"},
	{"id": "salt_drift"},
	{"id": "rusty_sword"},
	{"id": "padded_tunic"},
	{"id": "copper_band"},
	{"id": "bronze_blade"},
	{"id": "ashwood_sabre", "lv": 3},
	{"id": "studded_leather", "lv": 5},
	{"id": "dens_fang", "lv": 7},
]
const SELL_RATE := 0.3


# Item ids the merchant sells to a hero of this level, in stock order.
static func ware_ids(level: int) -> Array:
	var out := []
	for w in SHOP_STOCK:
		if level >= int(w.get("lv", 1)):
			out.append(w["id"])
	return out

# Per monster type: each entry rolls independently.
#   {"chance": p, "stone": grade}          one of the six stones at that grade (T124)
#   {"chance": p, "gold": [min, max]}      a pile of gold
#   {"chance": p, "item": id}              that item
#   {"chance": p, "one_of": [ids...]}      one of these, picked at random
const LOOT := {
	"fox": [
		{"chance": 0.6, "gold": [4, 12]},
		{"chance": 0.10, "item": "potion"},
		{"chance": 0.05, "one_of": ["rusty_sword", "padded_tunic", "copper_band"]},
	],
	"bramble": [
		{"chance": 0.7, "gold": [6, 16]},
		{"chance": 0.12, "item": "potion"},
		{"chance": 0.08, "one_of": ["rusty_sword", "padded_tunic", "copper_band", "bronze_blade"]},
		{"chance": 0.02, "one_of": ["ashwood_sabre", "studded_leather", "mending_ring"]},
	],
	"skeleton": [
		{"chance": 0.8, "gold": [10, 24]},
		{"chance": 0.15, "item": "potion"},
		{"chance": 0.10, "one_of": ["rusty_sword", "bronze_blade", "copper_band"]},
		{"chance": 0.04, "one_of": ["ashwood_sabre", "studded_leather", "mending_ring"]},
		{"chance": 0.015, "stone": "rough"},   # T124: Saltmere's wilds, level 3 kinds and up
	],
	"drowned": [
		{"chance": 0.7, "gold": [8, 28]},
		{"chance": 0.2, "item": "potion"},
		{"chance": 0.08, "one_of": ["padded_tunic", "copper_band", "bronze_blade"]},
		{"chance": 0.05, "one_of": ["studded_leather", "mending_ring", "ashwood_sabre"]},
		{"chance": 0.015, "stone": "rough"},   # T124: Saltmere's wilds, level 3 kinds and up
	],
	"cub": [
		{"chance": 0.5, "gold": [1, 4]},
		{"chance": 0.08, "item": "potion"},
		{"chance": 0.03, "stone": "rough"},   # T124: the Warrens' floors
		{"chance": 0.01, "stone": "cut"},
	],
	"ashen": [
		{"chance": 0.8, "gold": [10, 24]},
		{"chance": 0.2, "item": "potion"},
		{"chance": 0.12, "one_of": ["bronze_blade", "padded_tunic", "copper_band", "rusty_sword"]},
		{"chance": 0.06, "one_of": ["ashwood_sabre", "studded_leather", "mending_ring"]},
		{"chance": 0.03, "stone": "rough"},   # T124: the Warrens' floors
		{"chance": 0.01, "stone": "cut"},
	],
	"gloom": [
		{"chance": 0.9, "gold": [35, 55]},
		{"chance": 0.03, "stone": "cut"},   # T124: the Hollow Deep's floors
		{"chance": 0.005, "stone": "polished"},
	],
	"barrow": [
		{"chance": 0.9, "gold": [40, 60]},
		{"chance": 0.03, "stone": "cut"},   # T124: the Hollow Deep's floors
		{"chance": 0.005, "stone": "polished"},
	],
	"pup": [
		{"chance": 0.9, "gold": [20, 35]},
		{"chance": 0.03, "stone": "cut"},   # T124: the Hollow Deep's floors
		{"chance": 0.005, "stone": "polished"},
	],
	# T170: the lower floors' own kinds (T138): the Warrens' as an Ashen Fox, the Deep's as Barrow Bones
	"gnawer": [
		{"chance": 0.8, "gold": [12, 26]},
		{"chance": 0.2, "item": "potion"},
		{"chance": 0.12, "one_of": ["bronze_blade", "padded_tunic", "copper_band", "rusty_sword"]},
		{"chance": 0.06, "one_of": ["ashwood_sabre", "studded_leather", "mending_ring"]},
		{"chance": 0.03, "stone": "rough"},   # T124: the Warrens' floors
		{"chance": 0.01, "stone": "cut"},
	],
	"cinder_gnawer": [
		{"chance": 0.8, "gold": [16, 32]},
		{"chance": 0.2, "item": "potion"},
		{"chance": 0.12, "one_of": ["bronze_blade", "padded_tunic", "copper_band", "rusty_sword"]},
		{"chance": 0.06, "one_of": ["ashwood_sabre", "studded_leather", "mending_ring"]},
		{"chance": 0.03, "stone": "rough"},   # T124: the Warrens' floors
		{"chance": 0.01, "stone": "cut"},
	],
	"chitter": [
		{"chance": 0.9, "gold": [40, 60]},
		{"chance": 0.03, "stone": "cut"},   # T124: the Hollow Deep's floors
		{"chance": 0.005, "stone": "polished"},
	],
	"crawler": [
		{"chance": 0.9, "gold": [45, 65]},
		{"chance": 0.03, "stone": "cut"},   # T124: the Hollow Deep's floors
		{"chance": 0.005, "stone": "polished"},
	],
	"grubber": [
		{"chance": 0.9, "gold": [50, 70]},
		{"chance": 0.03, "stone": "cut"},   # T124: the Hollow Deep's floors
		{"chance": 0.005, "stone": "polished"},
	],
	"ember": [
		{"chance": 1.0, "gold": [60, 100]},
		{"chance": 1.0, "item": "potion"},
		{"chance": 1.0, "item": "potion"},
		{"chance": 1.0, "one_of": ["dens_fang", "emberhide_vest", "cinder_ring"]},
		{"chance": 0.35, "one_of": ["ashwood_sabre", "studded_leather", "mending_ring"]},
		{"chance": 1.0, "stone": "cut"},   # T124: Old Ember one cut, always
	],
	"hollow_mother": [
		{"chance": 1.0, "stone": "polished"},   # T124: Vael one polished, always
	],
}


# T137: the landmark rooms' chests (landmarks.gd), by dungeon: a tier up on its floors' own loot (the Warrens' kinds
# drop gold, common gear, magic at a few in a hundred and rough stones; the Hollow Deep's gold and cut stones): magic
# gear always, rare at a chance, a stone a grade up, a potion or a tonic.
const CHESTS := {
	"warrens": [
		{"chance": 1.0, "gold": [40, 90]},
		{"chance": 1.0, "one_of": ["ashwood_sabre", "studded_leather", "mending_ring"]},
		{"chance": 0.15, "one_of": ["dens_fang", "emberhide_vest", "cinder_ring"]},
		{"chance": 0.5, "stone": "cut"},
		{"chance": 0.5, "item": "potion"},
	],
	"hollow": [
		{"chance": 1.0, "gold": [90, 170]},
		{"chance": 1.0, "one_of": ["ashwood_sabre", "studded_leather", "mending_ring"]},
		{"chance": 0.3, "one_of": ["dens_fang", "emberhide_vest", "cinder_ring"]},
		{"chance": 0.35, "stone": "polished"},
		{"chance": 0.5, "item": "tonic"},
	],
}
