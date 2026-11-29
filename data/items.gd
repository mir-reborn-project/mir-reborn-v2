# Items, rarities and loot tables. Numbers are placeholders to tune by playing.
#
# Item fields:
#   name, slot ("weapon" / "armour" / "ring" / "potion" / "tonic" / "salt"), rarity
#   dmg [min, max]   added to the hero's base damage
#   hp               added to max HP
#   regen            extra HP per second, always on (even in combat)
#   value            the merchant's price in gold; he buys it back for SELL_RATE of that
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
	"dens_fang": {"name": "Den Mother's Fang", "slot": "weapon", "look": "fang", "rarity": "rare", "dmg": [5, 8], "hp": 5, "value": 400},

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
	],
	"drowned": [
		{"chance": 0.7, "gold": [8, 28]},
		{"chance": 0.2, "item": "potion"},
		{"chance": 0.08, "one_of": ["padded_tunic", "copper_band", "bronze_blade"]},
		{"chance": 0.05, "one_of": ["studded_leather", "mending_ring", "ashwood_sabre"]},
	],
	"cub": [
		{"chance": 0.5, "gold": [1, 4]},
		{"chance": 0.08, "item": "potion"},
	],
	"ashen": [
		{"chance": 0.8, "gold": [10, 24]},
		{"chance": 0.2, "item": "potion"},
		{"chance": 0.12, "one_of": ["bronze_blade", "padded_tunic", "copper_band", "rusty_sword"]},
		{"chance": 0.06, "one_of": ["ashwood_sabre", "studded_leather", "mending_ring"]},
	],
	"gloom": [
		{"chance": 0.9, "gold": [35, 55]},
	],
	"barrow": [
		{"chance": 0.9, "gold": [40, 60]},
	],
	"pup": [
		{"chance": 0.9, "gold": [20, 35]},
	],
	"ember": [
		{"chance": 1.0, "gold": [60, 100]},
		{"chance": 1.0, "item": "potion"},
		{"chance": 1.0, "item": "potion"},
		{"chance": 1.0, "one_of": ["dens_fang", "emberhide_vest", "cinder_ring"]},
		{"chance": 0.35, "one_of": ["ashwood_sabre", "studded_leather", "mending_ring"]},
	],
}
