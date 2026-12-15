extends RefCounted
# Stones (content only; T124, SKILLS.md sections 6-7). Six old folk stones in three grades, set into an
# ability's ring (or the Strike's) in the talent panel's top row; each rides that ability's hits with a status.
# The items themselves are data/items.gd's 18 "<stone>_<grade>" rows (slot "stone"); the riders are stones.gd;
# the sockets and what is set in them are skills.gd's `settings`; monsters' resistances data/monster_types.gd.
#
#   name, status   what it adds to a hit
#   grade          its number at rough / cut / polished (a share of the hit, a chance, a share of max HP)
#   time           seconds (poison and scorch over that long, chill that long, the barrier that long)
#   colour         the HUD's cabochon and the panel's swatch until the icons are on (sketch)

const GRADES := ["rough", "cut", "polished"]
const GRADE_NAMES := ["Rough", "Cut", "Polished"]

const STONES := {
	"toadstone": {"name": "Toadstone", "status": "poison", "grade": [0.25, 0.35, 0.50], "time": 5.0, "doses": 5,
		"colour": Color(0.62, 0.7, 0.3), "text": "%d%% of each hit as poison over 5 s; doses stack, at most 5 on a foe."},
	"coal_garnet": {"name": "Coal Garnet", "status": "scorch", "grade": [0.20, 0.30, 0.40], "time": 3.0, "burst": 2, "burst_range": 1,
		"colour": Color(0.85, 0.25, 0.12), "text": "%d%% of each hit as scorch over 3 s; a scorched foe that dies bursts, the two beside it taking what was left."},
	"rime_pearl": {"name": "Rime Pearl", "status": "chill", "grade": [0.30, 0.40, 0.50], "time": 3.0,
		"freeze": [1.0, 1.5, 2.0], "count": 3, "window": 3.0,
		"colour": Color(0.75, 0.88, 1.0), "text": "A foe's steps and bites %d%% slower for 3 s; chilled three times within 3 s, it freezes."},
	"thunder_egg": {"name": "Thunder Egg", "status": "shock", "grade": [0.20, 0.30, 0.40], "arc": 0.60, "range": 2,
		"colour": Color(0.65, 0.5, 0.95), "text": "A %d%% chance a hit arcs 60%% of itself to another foe within 2 tiles."},
	"bloodstone": {"name": "Bloodstone", "status": "leech", "grade": [0.09, 0.14, 0.18],
		"colour": Color(0.25, 0.45, 0.3), "text": "%d%% of the damage dealt heals you (all leech together at most 3%% of max HP a second)."},
	"hagstone": {"name": "Hagstone", "status": "ward", "grade": [0.05, 0.08, 0.12], "time": 5.0, "every": 6.0,
		"colour": Color(0.7, 0.68, 0.62), "text": "Casting raises a barrier of %d%% of max HP for 5 s, at most once every 6 s."},
}

# Section 7: all leech together (Bloodstones and Den Mother's Fang) heals at most this share of max HP a second.
const LEECH_CAP := 0.03

# The self-buffs take only a Hagstone; the Strike takes any stone but a Hagstone (it is never cast).
const SELF_BUFFS := ["iron_skin", "ash_ward", "brine_mend", "cinder_step"]
const ONLY_HAGSTONE := ["hagstone"]

# Kill power doubles a stone's rider on the empowered cast (shock's chance, poison's share, the barrier, ...);
# chill counts twice toward a freeze. Not Cleave's (T141): its power move is two strikes, each carrying its stones once.
const POWER := 2.0

# Where they come from (section 6): data/items.gd LOOT rows {"chance": p, "stone": grade}. An elite's extra roll
# is a stone one grade up from its kind's lowest with this chance (its kind must drop stones).
const ELITE_STONE := 0.3


# "toadstone_cut" -> "toadstone"; "" if not a stone id.
static func kind_of(item_id: String) -> String:
	for g: String in GRADES:
		if item_id.ends_with("_" + g):
			var k := item_id.trim_suffix("_" + g)
			return k if STONES.has(k) else ""
	return ""


# "toadstone_cut" -> 1; -1 if not a stone id.
static func grade_of(item_id: String) -> int:
	var k := kind_of(item_id)
	return GRADES.find(item_id.trim_prefix(k + "_")) if k != "" else -1


# The stone's number at its grade.
static func amount(item_id: String) -> float:
	var k := kind_of(item_id)
	return float(STONES[k]["grade"][grade_of(item_id)]) if k != "" else 0.0


static func describe(item_id: String) -> String:
	var k := kind_of(item_id)
	if k == "":
		return ""
	return str(STONES[k]["text"]) % roundi(amount(item_id) * 100.0)
