# Items, rarities and loot tables. Numbers are placeholders to tune by playing.
#
# Item fields:
#   name, slot, rarity. Worn: "head" / "neck" / "shoulders" / "cloak" / "armour" (the chest) / "wrists" / "hands" / "belt" / "legs" /
#                    "feet" / "ring" (two of them) / "weapon" / "offhand". Not worn: "potion" / "tonic" / "salt" / "light" / "stone" / "trophy".
#                    Only weapon, armour, ring and head have items yet; one for another slot needs its row here, its icon and a place in LOOT,
#                    CHESTS or SHOP_STOCK, and nothing else (elite_pool takes everything worn)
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
	"wreckers_hatchet": {"name": "Wrecker's Hatchet", "slot": "weapon", "look": "hatchet", "rarity": "common", "dmg": [3, 4], "value": 60},
	"ashwood_sabre": {"name": "Ashwood Sabre", "slot": "weapon", "look": "sabre", "rarity": "magic", "dmg": [3, 5], "value": 200},
	"dens_fang": {"name": "Den Mother's Fang", "slot": "weapon", "look": "fang", "rarity": "rare", "dmg": [5, 8], "hp": 5, "leech": 0.04, "value": 400},
	# T198 (GEAR.md's ladder). `deep`: an elite drops it in the Hollow Deep alone. `set_apart`: never in an elite's roll, only where
	# LOOT and CHESTS name it (a boss's own, the rare find) or as a class's own (OWN)
	"charred_rod": {"name": "Charred Rod", "slot": "weapon", "look": "charred_rod", "rarity": "magic", "dmg": [3, 5], "value": 200, "set_apart": true},
	"marsh_hook": {"name": "Marsh Hook", "slot": "weapon", "look": "marsh_hook", "rarity": "magic", "dmg": [3, 5], "value": 200, "set_apart": true},
	"tidewardens_cutlass": {"name": "Tidewarden's Cutlass", "slot": "weapon", "look": "cutlass", "rarity": "rare", "dmg": [6, 9], "value": 600, "deep": true},
	"barrow_blade": {"name": "Barrow Blade", "slot": "weapon", "look": "barrow", "rarity": "rare", "dmg": [7, 10], "value": 700, "deep": true},
	"crypt_candle": {"name": "Crypt Candle", "slot": "weapon", "look": "candle", "rarity": "rare", "dmg": [7, 10], "value": 700, "set_apart": true},
	"tidebone_sceptre": {"name": "Tidebone Sceptre", "slot": "weapon", "look": "tidebone", "rarity": "rare", "dmg": [7, 10], "value": 700, "set_apart": true},
	"hollow_bell": {"name": "The Hollow Bell", "slot": "weapon", "look": "bell", "rarity": "rare", "dmg": [8, 12], "value": 1000, "set_apart": true},
	"keepers_light": {"name": "The Keeper's Light", "slot": "weapon", "look": "keeper", "rarity": "rare", "dmg": [7, 13], "value": 1500, "set_apart": true},

	"padded_tunic": {"name": "Padded Tunic", "slot": "armour", "look": "padded", "rarity": "common", "hp": 10, "value": 30},
	"studded_leather": {"name": "Studded Leather", "slot": "armour", "look": "leather", "rarity": "magic", "hp": 20, "value": 220},
	"emberhide_vest": {"name": "Emberhide Vest", "slot": "armour", "look": "ember", "rarity": "rare", "hp": 35, "regen": 0.5, "value": 450},

	# T219: helmets, worn by every class (hero_look.gd's `helm_set`, tools/helmets.py). About half of what the chest piece of its tier gives
	"leather_cap": {"name": "Oiled Leather Cap", "slot": "head", "look": "cap", "rarity": "common", "hp": 5, "value": 20},
	"watchmans_helm": {"name": "Watchman's Helm", "slot": "head", "look": "watch", "rarity": "magic", "hp": 12, "value": 210},
	"emberbrush_helm": {"name": "Emberbrush Helm", "slot": "head", "look": "brush", "rarity": "rare", "hp": 18, "value": 320},
	"tidewardens_helm": {"name": "Tidewarden's Helm", "slot": "head", "look": "shell", "rarity": "rare", "hp": 26, "value": 500, "deep": true},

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
	# T211: what he sees by in the dark (data/lights.gd); on the belt, not in the bag. Placeholder icons (T212's).
	"light_candle": {"name": "Tallow Candle", "slot": "light", "light": "candle", "rarity": "common", "value": 4, "text": "One night of light in the dark."},
	"light_glim": {"name": "Salt Glim", "slot": "light", "light": "glim", "rarity": "common", "value": 90, "text": "Half an hour of light."},
	"light_deep": {"name": "Deep Glim", "slot": "light", "light": "deep", "rarity": "common", "value": 300, "text": "Two hours of light, and further."},

	# T129c: what the captain's bounties ask for (data/quests.gd); they stack. Placeholder icons.
	"bramble_pelt": {"name": "Bramble Pelt", "slot": "trophy", "rarity": "common", "value": 6},
	"ashen_pelt": {"name": "Ashen Pelt", "slot": "trophy", "rarity": "common", "value": 9},
	"gloom_pelt": {"name": "Gloom Pelt", "slot": "trophy", "rarity": "common", "value": 20},
}

# T198: a found weapon is the hero's own class's: where a roll says the first, an Ashcaller or a Saltbinder finds theirs (the same
# damage and price). Anyone can still wear any of them.
const OWN := {
	"ashwood_sabre": {"ashcaller": "charred_rod", "saltbinder": "marsh_hook"},
	"barrow_blade": {"ashcaller": "crypt_candle", "saltbinder": "tidebone_sceptre"},
}


static func own(id: String, hero_class: String) -> String:
	return OWN.get(id, {}).get(hero_class, id)


# What an elite's extra drop is rolled from: everything worn of that rarity; `deep`: in the Hollow Deep.
static func elite_pool(rarity: String, deep: bool) -> Array:
	return ITEMS.keys().filter(func(id: String) -> bool:
		var it: Dictionary = ITEMS[id]
		return it["rarity"] == rarity and it["slot"] not in ["potion", "tonic", "stone", "light"] and not it.has("set_apart") and (deep or not it.has("deep")))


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
	{"id": "light_candle"},
	{"id": "light_glim", "lv": 7},
	{"id": "light_deep", "lv": 11},
	{"id": "rusty_sword"},
	{"id": "padded_tunic"},
	{"id": "leather_cap"},
	{"id": "copper_band"},
	{"id": "bronze_blade"},
	{"id": "wreckers_hatchet", "lv": 3},
	{"id": "ashwood_sabre", "lv": 5},
	{"id": "studded_leather", "lv": 5},
	{"id": "watchmans_helm", "lv": 5},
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
		{"chance": 0.067, "one_of": ["rusty_sword", "padded_tunic", "copper_band", "leather_cap"]},
	],
	"bramble": [
		{"chance": 0.7, "gold": [6, 16]},
		{"chance": 0.12, "item": "potion"},
		{"chance": 0.1, "one_of": ["rusty_sword", "padded_tunic", "copper_band", "bronze_blade", "leather_cap"]},
		{"chance": 0.027, "one_of": ["ashwood_sabre", "studded_leather", "mending_ring", "watchmans_helm"]},
	],
	"skeleton": [
		{"chance": 0.8, "gold": [10, 24]},
		{"chance": 0.15, "item": "potion"},
		{"chance": 0.10, "one_of": ["rusty_sword", "bronze_blade", "copper_band"]},
		{"chance": 0.053, "one_of": ["ashwood_sabre", "studded_leather", "mending_ring", "watchmans_helm"]},
		{"chance": 0.015, "stone": "rough"},   # T124: Saltmere's wilds, level 3 kinds and up
	],
	"drowned": [
		{"chance": 0.7, "gold": [8, 28]},
		{"chance": 0.2, "item": "potion"},
		{"chance": 0.107, "one_of": ["padded_tunic", "copper_band", "bronze_blade", "leather_cap"]},
		{"chance": 0.067, "one_of": ["studded_leather", "mending_ring", "ashwood_sabre", "watchmans_helm"]},
		{"chance": 0.015, "stone": "rough"},   # T124: Saltmere's wilds, level 3 kinds and up
	],
	"cub": [
		{"chance": 0.5, "gold": [1, 4]},
		{"chance": 0.08, "item": "potion"},
		{"chance": 0.03, "stone": "rough"},   # T124: the Warrens' floors
		{"chance": 0.01, "stone": "cut"},
		{"chance": 0.0625, "item": "light_candle"},   # T211: nobody is stuck in the dark for want of 4 gold
	],
	"ashen": [
		{"chance": 0.8, "gold": [10, 24]},
		{"chance": 0.2, "item": "potion"},
		{"chance": 0.15, "one_of": ["bronze_blade", "padded_tunic", "copper_band", "wreckers_hatchet", "leather_cap"]},
		{"chance": 0.08, "one_of": ["ashwood_sabre", "studded_leather", "mending_ring", "watchmans_helm"]},
		{"chance": 0.03, "stone": "rough"},   # T124: the Warrens' floors
		{"chance": 0.01, "stone": "cut"},
		{"chance": 0.0625, "item": "light_candle"},   # T211: nobody is stuck in the dark for want of 4 gold
	],
	"gloom": [
		{"chance": 0.9, "gold": [35, 55]},
		{"chance": 0.02, "one_of": ["tidewardens_cutlass", "tidewardens_helm"]},
		{"chance": 0.03, "stone": "cut"},   # T124: the Hollow Deep's floors
		{"chance": 0.005, "stone": "polished"},
		{"chance": 0.0625, "item": "light_candle"},   # T211: nobody is stuck in the dark for want of 4 gold
	],
	"barrow": [
		{"chance": 0.9, "gold": [40, 60]},
		{"chance": 0.02, "one_of": ["tidewardens_cutlass", "tidewardens_helm"]},
		{"chance": 0.03, "stone": "cut"},   # T124: the Hollow Deep's floors
		{"chance": 0.005, "stone": "polished"},
		{"chance": 0.0625, "item": "light_candle"},   # T211: nobody is stuck in the dark for want of 4 gold
	],
	"her_dead": [      # T209: as the pups they stand in for
		{"chance": 0.9, "gold": [20, 35]},
		{"chance": 0.02, "one_of": ["tidewardens_cutlass", "tidewardens_helm"]},
		{"chance": 0.03, "stone": "cut"},
		{"chance": 0.005, "stone": "polished"},
	],
	"her_thrall": [],      # her waves: the many carry nothing, the four guards what her three dead did
	"her_guard": [
		{"chance": 0.7, "gold": [20, 35]},
		{"chance": 0.02, "one_of": ["tidewardens_cutlass", "tidewardens_helm"]},
		{"chance": 0.03, "stone": "cut"},
		{"chance": 0.005, "stone": "polished"},
	],
	"pup": [
		{"chance": 0.9, "gold": [20, 35]},
		{"chance": 0.02, "one_of": ["tidewardens_cutlass", "tidewardens_helm"]},
		{"chance": 0.03, "stone": "cut"},   # T124: the Hollow Deep's floors
		{"chance": 0.005, "stone": "polished"},
	],
	# T170: the lower floors' own kinds (T138): the Warrens' as an Ashen Fox, the Deep's as Barrow Bones
	"gnawer": [
		{"chance": 0.8, "gold": [12, 26]},
		{"chance": 0.2, "item": "potion"},
		{"chance": 0.15, "one_of": ["bronze_blade", "padded_tunic", "copper_band", "wreckers_hatchet", "leather_cap"]},
		{"chance": 0.08, "one_of": ["ashwood_sabre", "studded_leather", "mending_ring", "watchmans_helm"]},
		{"chance": 0.03, "stone": "rough"},   # T124: the Warrens' floors
		{"chance": 0.01, "stone": "cut"},
		{"chance": 0.0625, "item": "light_candle"},   # T211: nobody is stuck in the dark for want of 4 gold
	],
	"cinder_gnawer": [
		{"chance": 0.8, "gold": [16, 32]},
		{"chance": 0.2, "item": "potion"},
		{"chance": 0.15, "one_of": ["bronze_blade", "padded_tunic", "copper_band", "wreckers_hatchet", "leather_cap"]},
		{"chance": 0.08, "one_of": ["ashwood_sabre", "studded_leather", "mending_ring", "watchmans_helm"]},
		{"chance": 0.03, "stone": "rough"},   # T124: the Warrens' floors
		{"chance": 0.01, "stone": "cut"},
		{"chance": 0.0625, "item": "light_candle"},   # T211: nobody is stuck in the dark for want of 4 gold
	],
	"chitter": [
		{"chance": 0.9, "gold": [40, 60]},
		{"chance": 0.02, "one_of": ["tidewardens_cutlass", "tidewardens_helm"]},
		{"chance": 0.03, "stone": "cut"},   # T124: the Hollow Deep's floors
		{"chance": 0.005, "stone": "polished"},
		{"chance": 0.0625, "item": "light_candle"},   # T211: nobody is stuck in the dark for want of 4 gold
	],
	"crawler": [
		{"chance": 0.9, "gold": [45, 65]},
		{"chance": 0.02, "one_of": ["tidewardens_cutlass", "tidewardens_helm"]},
		{"chance": 0.03, "stone": "cut"},   # T124: the Hollow Deep's floors
		{"chance": 0.005, "stone": "polished"},
		{"chance": 0.0625, "item": "light_candle"},   # T211: nobody is stuck in the dark for want of 4 gold
	],
	"grubber": [
		{"chance": 0.9, "gold": [50, 70]},
		{"chance": 0.02, "one_of": ["tidewardens_cutlass", "tidewardens_helm"]},
		{"chance": 0.03, "stone": "cut"},   # T124: the Hollow Deep's floors
		{"chance": 0.005, "stone": "polished"},
		{"chance": 0.0625, "item": "light_candle"},   # T211: nobody is stuck in the dark for want of 4 gold
	],
	"ember": [
		{"chance": 1.0, "gold": [60, 100]},
		{"chance": 1.0, "item": "potion"},
		{"chance": 1.0, "item": "potion"},
		{"chance": 1.0, "one_of": ["dens_fang", "emberhide_vest", "cinder_ring"]},
		{"chance": 0.33, "item": "emberbrush_helm"},   # T219: the fox's own brush
		{"chance": 0.467, "one_of": ["ashwood_sabre", "studded_leather", "mending_ring", "watchmans_helm"]},
		{"chance": 1.0, "stone": "cut"},   # T124: Old Ember one cut, always
	],
	"hollow_mother": [
		{"chance": 1.0, "item": "hollow_bell"},   # T198: her own, always
		{"chance": 0.03, "item": "keepers_light"},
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
		{"chance": 0.33, "item": "watchmans_helm"},
		{"chance": 0.2, "one_of": ["dens_fang", "emberhide_vest", "cinder_ring", "emberbrush_helm"]},
		{"chance": 0.5, "stone": "cut"},
		{"chance": 0.5, "item": "potion"},
		{"chance": 1.0, "item": "light_candle"},   # T211
		{"chance": 1.0, "item": "light_candle"},
	],
	"hollow": [
		{"chance": 1.0, "gold": [90, 170]},
		{"chance": 1.0, "one_of": ["ashwood_sabre", "studded_leather", "mending_ring"]},
		{"chance": 0.33, "item": "watchmans_helm"},
		{"chance": 0.375, "one_of": ["tidewardens_cutlass", "barrow_blade", "emberhide_vest", "cinder_ring", "tidewardens_helm"]},
		{"chance": 0.02, "item": "keepers_light"},   # T198: the one very rare find
		{"chance": 0.35, "stone": "polished"},
		{"chance": 0.5, "item": "tonic"},
		{"chance": 1.0, "item": "light_candle"},   # T211
		{"chance": 1.0, "item": "light_candle"},
		{"chance": 0.1, "item": "light_glim"},
	],
}
