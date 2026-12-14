extends RefCounted
# The nine builds (T125, SKILLS.md section 8; the numbers are tools/balance.py's BUILDS). Each fills one tree
# (8 points) and most of another (6) at level 15; at level 8 (7 points) only the first tree to row 3, every stone
# rough. "talents" go in order, the first three being the main tree's row 1, its fork and row 3 (what level 8 buys);
# "prio" is the order a bot casts in; "mark" the ability kill power feeds; "stones" slot -> [[stone, grade 0-2]]
# at level 15 ("strike" is the Strike's socket). Dev menu -> Hero -> Build loads one (apply), tools/tests/builds.gd
# plays each.

const SkillData := preload("res://data/skills.gd")

const LEVELS := [8, 15]

const BUILDS := {
	"reaper": {"name": "Reaper", "class": "sellsword", "axis": "pack",
		"talents": [["keen_edge", 3], ["wide_arc", 1], ["whirling_steel", 3], ["reaper", 1], ["toughened", 3], ["unbroken", 1], ["hold_fast", 2]],
		"prio": ["cleave", "iron_skin", "shoulder_rush", "sunder"], "mark": "cleave",
		"stones": {"cleave": [["coal_garnet", 2], ["bloodstone", 2]], "strike": [["bloodstone", 1]]}},
	"anvil": {"name": "Anvil", "class": "sellsword", "axis": "tough",
		"talents": [["toughened", 3], ["thorned_skin", 1], ["hold_fast", 3], ["iron_call", 1], ["keen_edge", 3], ["wide_arc", 1], ["whirling_steel", 2]],
		"prio": ["iron_skin", "cleave", "shoulder_rush", "sunder"], "mark": "iron_skin",
		"stones": {"iron_skin": [["hagstone", 2]], "cleave": [["rime_pearl", 2], ["bloodstone", 1]], "strike": [["bloodstone", 1]]}},
	"duellist": {"name": "Duellist", "class": "sellsword", "axis": "boss",
		"talents": [["rush_force", 3], ["long_charge", 1], ["headsman", 3], ["relentless", 1], ["keen_edge", 3], ["deep_cut", 1], ["whirling_steel", 2]],
		"prio": ["sunder", "shoulder_rush", "cleave", "iron_skin"], "mark": "sunder",
		"stones": {"sunder": [["toadstone", 2], ["bloodstone", 1]], "strike": [["toadstone", 1]]}},
	"sniper": {"name": "Sniper", "class": "ashcaller", "axis": "boss",
		"talents": [["kindling", 3], ["searing_mark", 1], ["quick_spark", 3], ["leaping_flame", 1], ["dense_ash", 3], ["cinder_veil", 1], ["deep_well", 2]],
		"prio": ["firebolt", "flashfire", "ash_ward"], "mark": "firebolt",
		"stones": {"firebolt": [["toadstone", 2], ["thunder_egg", 1]], "flashfire": [["bloodstone", 1]]}},
	"pyre": {"name": "Pyre", "class": "ashcaller", "axis": "pack",
		"talents": [["searing", 3], ["burning_ground", 1], ["spark_eye", 3], ["backdraft", 1], ["kindling", 3], ["wildfire", 1], ["quick_spark", 2]],
		"prio": ["flashfire", "firebolt", "ash_ward"], "mark": "flashfire",
		"stones": {"flashfire": [["coal_garnet", 2], ["bloodstone", 2]], "firebolt": [["thunder_egg", 1]]}},
	"battle_mage": {"name": "Battle-mage", "class": "ashcaller", "axis": "tough",
		"talents": [["dense_ash", 3], ["burning_ward", 1], ["deep_well", 3], ["rekindle", 1], ["searing", 3], ["wide_ring", 1], ["spark_eye", 2]],
		"prio": ["ash_ward", "flashfire", "firebolt"], "mark": "flashfire",
		"stones": {"flashfire": [["bloodstone", 2], ["rime_pearl", 1]], "ash_ward": [["hagstone", 1]], "firebolt": [["coal_garnet", 1]]}},
	"blight": {"name": "Blight", "class": "saltbinder", "axis": "pack",
		"talents": [["sharp_salt", 3], ["marsh_rot", 1], ["quick_hand", 3], ["creeping_blight", 1], ["deep_brine", 3], ["quick_mend", 1], ["bitterness", 2]],
		"prio": ["bitter_mark", "salt_charm", "brine_mend"], "mark": "salt_charm",
		"stones": {"salt_charm": [["toadstone", 2], ["coal_garnet", 1]]}},
	"tidewarden": {"name": "Tidewarden", "class": "saltbinder", "axis": "tough",
		"talents": [["deep_brine", 3], ["salt_circle", 1], ["bitterness", 3], ["blood_tithe", 1], ["sharp_salt", 3], ["salt_shards", 1], ["quick_hand", 2]],
		"prio": ["bitter_mark", "brine_mend", "salt_charm"], "mark": "brine_mend",
		"stones": {"salt_charm": [["bloodstone", 2], ["rime_pearl", 1]], "brine_mend": [["hagstone", 1]]}},
	"drowned_lord": {"name": "Drowned Lord", "class": "saltbinder", "axis": "boss",
		"talents": [["crews_might", 3], ["long_binding", 1], ["swift_tide", 3], ["grasping_deep", 1], ["deep_brine", 3], ["salt_circle", 1], ["bitterness", 2]],
		"prio": ["bind_drowned", "bitter_mark", "salt_charm", "brine_mend"], "mark": "bind_drowned",
		"stones": {"bind_drowned": [["rime_pearl", 2], ["coal_garnet", 1]], "salt_charm": [["bloodstone", 1]]}},
}


# The rank an ability has at this level (SkillData.RANKS: the lesson's level + 2 and + 5).
static func rank_at(id: String, level: int) -> int:
	var l: Dictionary = SkillData.lesson(str(SkillData.find(id).get("class", "")), id)
	var from := int(l.get("level", 1))
	return 3 if level >= from + int(SkillData.RANKS[2]["level"]) else (2 if level >= from + int(SkillData.RANKS[1]["level"]) else 1)


# The build's talent ranks at this level: 14 points at 15, the main tree's first three (7) at 8.
static func talent_ranks(id: String, level: int) -> Dictionary:
	var out := {}
	var rows: Array = BUILDS[id]["talents"]
	for i in rows.size():
		if level >= 15 or i < 3:
			out[rows[i][0]] = int(rows[i][1])
	return out


# The stones as [slot, socket, item id] at this level: the listed grade at 15, rough at 8.
static func stone_rows(id: String, level: int) -> Array:
	var out := []
	var stones: Dictionary = BUILDS[id]["stones"]
	for slot: String in stones:
		var list: Array = stones[slot]
		for i in list.size():
			out.append([slot, i, "%s_%s" % [list[i][0], ["rough", "cut", "polished"][int(list[i][1]) if level >= 15 else 0]]])
	return out


# Makes the hero this build at this level: class, level, lessons and their ranks, talents, and the stones (put in
# the bag and set into the sockets the ranks give). g is main.gd. Returns how many stones were set.
static func apply(g, id: String, level: int) -> int:
	var b: Dictionary = BUILDS[id]
	g.inv.hero_class = b["class"]
	if g.inv.hero_gender == "":
		g.inv.hero_gender = "m"
	g.inv.level = level
	g.inv.xp = 0
	g.skills.forget()
	g.skills.learn_free(level)
	for l: Dictionary in g.skills.lessons():
		if SkillData.is_ability(l["id"]) and g.skills.knows(l["id"]):
			var r := rank_at(l["id"], level)
			g.skills.ranks[l["id"]] = r
			g.skills.points[l["id"]] = int(SkillData.RANKS[r - 1]["points"])
	g.skills.marked = b["mark"]
	g.talents.ranks = talent_ranks(id, level)
	g.talents._changed()
	g.since_hit = 99.0
	var set := 0
	for row: Array in stone_rows(id, level):
		if row[0] != "strike" and not g.skills.knows(row[0]):
			continue
		if row[1] >= g.skills.sockets(row[0]) or not g.inv.add(row[2]):
			continue
		if g.skills.set_stone(row[0], row[1], g.inv.bag.rfind(row[2]), g.inv) == "":
			set += 1
	g.skills._changed()
	g.inv._changed()
	g.hero_hp = g.max_hp()
	g.hero_mp = g.max_mp()
	g.abilities.clear()
	g.rebuild_ability_row()
	g.refresh_hero_look()
	return set
