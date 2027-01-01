# The party (T201, plan/cards/group_party.md): the Tarred Gull's regulars, who of them comes, what they wear, and what Marta says.
# Names and lines are placeholders for the owner to change.

const MATES := {
	"garrick": {"name": "Garrick Stroud", "class": "sellsword", "gender": "m"},
	"ysolt": {"name": "Ysolt Venn", "class": "sellsword", "gender": "f"},
	"perrin": {"name": "Perrin Sloe", "class": "ashcaller", "gender": "m"},
	"morwen": {"name": "Morwen Tarr", "class": "saltbinder", "gender": "f"},
}

# Three come, by the hero's class, so that with him all three classes are there.
const COME := {
	"sellsword": ["garrick", "perrin", "morwen"],
	"ashcaller": ["garrick", "ysolt", "morwen"],
	"saltbinder": ["garrick", "ysolt", "perrin"],
}

# The dungeons Marta sends them to; the id is what every floor's map id begins with (warrens, warrens_2, warrens_den).
const DUNGEONS := {
	"warrens": {"name": "The Warrens"},
	"hollow": {"name": "The Hollow Deep"},
}

# What they wear, by the hero's level: the last row at or under it. What that level finds, never a boss's own gear.
# `spare`: the weapon taken instead when the hero has both their outfit and their weapon.
const KIT := [
	{"level": 1, "armour": "padded_tunic", "weapon": "rusty_sword", "spare": "bronze_blade"},
	{"level": 3, "armour": "padded_tunic", "weapon": "bronze_blade", "spare": "ashwood_sabre"},
	{"level": 5, "armour": "studded_leather", "weapon": "ashwood_sabre", "spare": "bronze_blade"},
]

# Their levels (owner, 2026-12-28): each up to APART above or below the hero's own; now and then (CARRY_ODDS of the parties) one of them CARRY
# above it, who carries him through the dungeon.
const APART := 2
const CARRY := 10
const CARRY_ODDS := 0.1

# ---- What each does in a fight (T202, party_fight.gd). The abilities are the hero's own of that class at the first rank (data/skills.gd), without
# mana, stones or kill power, and `WAIT` s apart: longer than his. The first in the list whose turn has come and that has a use is the one.
const DOES := {
	"garrick": ["iron_skin", "shout", "shoulder_rush", "sunder", "cleave"],
	"ysolt": ["iron_skin", "shoulder_rush", "sunder", "cleave"],
	"perrin": ["flashfire", "cinder_step", "ash_ward", "firebolt"],
	"morwen": ["mend", "bind_drowned", "bitter_mark", "salt_charm"],
}
const WAIT := {"shout": 12.0, "cleave": 9.0, "flashfire": 10.0, "firebolt": 5.0, "mend": 16.0, "salt_charm": 3.0,
	"iron_skin": 25.0, "shoulder_rush": 12.0, "sunder": 14.0, "cinder_step": 18.0, "ash_ward": 25.0, "bind_drowned": 60.0, "bitter_mark": 16.0}
const AT_ONCE := ["flashfire", "cinder_step"]     # of these one thinks before he walks away from a foe beside him
const TALENTS := {"perrin": {"wildfire": 1}}      # the one talent any of them has: his Firebolt burns the foes beside its target too, for half
const OFF := {"ashcaller": [4, 6], "saltbinder": [4, 6]}      # tiles from their foe these keep: no nearer, no further
const CROWD := 2                                  # foes beside the Ashcaller at which it is time for Flashfire
const SHOUT := {"range": 4, "time": 5.0}          # tiles round the Sellsword, s the foes stay on them
const MEND := {"under": 0.7, "range": 8}          # share of their health under which one is mended, tiles from the Saltbinder
const BURN := {"foes": 3, "steps": 5}             # foes a Flashfire must reach for the Ashcaller to walk in among them, and how far he walks for it
const GUARD := {"foes": 3, "under": 0.5}          # Iron Skin: so many foes on him, or one and less health than this share
const WARD := {"foes": 3, "under": 0.7, "taken": 0.5}     # Ash Ward: a foe after him and near, so many within 6 tiles, or less health than this; what he then takes of a blow (no mana to pay with)
const CREW := {"foes": 2, "most": 3}              # the Saltbinder's Drowned Captain: for so many foes awake, an elite or a boss; sailors at the most (the hero's: five)
const WORTH := {"sunder": 3.0, "bitter_mark": 8.0}     # how many of his plain blows a foe must still have in it for these (Sunder also for one nearly dead)

# The marked tiles of a boss's slam or embers: s after the mark at which one sees it and goes (most of the time; else `LATE`: too late).
const SEES := Vector2(0.35, 0.8)
const LATE := Vector2(1.25, 1.5)
const LATE_ODDS := 0.17

const TITLE := "The Gull's regulars"
const ASK := "Going below, are you, belly rumble? Not by yourself, you're not. These three have eaten my stew all winter and owe me for every bowl. Say where."
const ASK_CARRY := "You're in luck, belly rumble. %s is in tonight, and has been deeper than any of you. Stay close, touch nothing, and say where."
const ALONE := ["Chalked by the stair", "Go in four. Ask Marta at the Gull."]      # T203: what a hero who comes without them reads, once in each dungeon (one row of chat)
const WORD := "You have my word, mud muncher. They'll be waiting at the bottom of the first stair."
const WAITING := "They're in %s already, stinky, sat by the first stair with my good lamp. Don't keep them. Or do you want them somewhere else?"
const HELLO := ["There you are. Took your time.", "Marta said you'd come. Lead on.", "Mind your feet, it's foul down here."]
const CARRY_HELLO := ["Stay behind me. This won't take long.", "I know these floors. Keep up.", "Just follow, and pick up what falls."]
const FALLS := ["I'm done. Go on without me...", "Tell Marta... I'll pay for the stew...", "Not... down here..."]
const WON := ["That's that, for now. We'll be by the first stair.", "It's gone quiet. See you at the first stair.", "Go on, wake up. We'll be sat by the first stair."]
const MET := ["You came back for me. I'll not tell anyone.", "About time. My foot's gone to sleep.", "There you are. It was getting dark in here."]

# ---- Death, and the run back (T204, run_back.gd)

# Each dungeon's floors, from its mouth down.
const FLOORS := {
	"warrens": ["warrens", "warrens_2", "warrens_3", "warrens_den"],
	"hollow": ["hollow", "hollow_2", "hollow_3", "hollow_4", "hollow_chamber"],
}

# Tiles of road from the salt chapel to each mouth, by the way the hero can really go (63 and 70 s at his pace; T205: from the foot of the altar steps). tools/tests/party.gd walks
# it again and fails if either is a tenth out: then put here what it says (or tools/road_length.gd).
const ROAD := {"warrens": 224.0, "hollow": 251.0}

const RITE := 10      # gold a level of the hero's, for the rite over all four after a wipe

# What each says on the run: awake in the chapel; two places on the road to each dungeon, [share of the way, line]; at the mouth, and then
# he is on the first floor or not there at all ("mouth"), the way down to him is clear ("clear"), or it has filled again ("full").
const RUN := {
	"garrick": {
		"wake": "Awake in the chapel. Salt in my beard again.",
		"warrens": [[0.28, "Up the west road. Keep them busy."], [0.85, "Over the heath now. Nearly there."]],
		"hollow": [[0.3, "Up the west side, past the farms."], [0.7, "In among the barrows. Nobody's up yet."]],
		"mouth": "At the mouth. Give me a breath.",
		"clear": "At the mouth. It's still clear, I'm coming down.",
		"full": "It's filled up again. Come and get me."},
	"ysolt": {
		"wake": "Chapel. Cold floor, colder priest. I'm up.",
		"warrens": [[0.35, "On the west road, running."], [0.6, "Over the packhorse bridge. Leave me some."]],
		"hollow": [[0.25, "Going north, along under the Downs."], [0.65, "Up on the moor. The wind's got teeth."]],
		"mouth": "I'm at the mouth.",
		"clear": "At the mouth, and nothing's moved. Coming down.",
		"full": "At the mouth, and it's full again. Come and fetch me."},
	"perrin": {
		"wake": "Oh, I hate that chapel. My robe's all salt.",
		"warrens": [[0.3, "The west road. I don't run, as a rule."], [0.8, "Over the log bridge. That's the heath ahead."]],
		"hollow": [[0.35, "Somewhere west of the river. Uphill, of course."], [0.75, "Past the barrows. I said good evening, to be safe."]],
		"mouth": "At the mouth. I may be sick.",
		"clear": "At the mouth. Quiet as you left it. On my way down.",
		"full": "They're all back. I'm by the stair till you come."},
	"morwen": {
		"wake": "Awake, in the chapel. The salt let me go.",
		"warrens": [[0.25, "On the west road."], [0.65, "Past the bridge. The heath next."]],
		"hollow": [[0.3, "Under the Downs. The tide's behind me."], [0.68, "The barrow moor. They know me here."]],
		"mouth": "I am at the mouth.",
		"clear": "At the mouth. The way still lies open. I'm coming.",
		"full": "The dead are up again. I'll wait at the first stair."},
}
const HOME := "The dungeon is done: your party goes home to the Tarred Gull"


# How far each stands from the hero's level: {id: levels}. `carry`: one of them far above him.
static func levels(ids: Array, carry: bool) -> Dictionary:
	var out := {}
	for id: String in ids:
		out[id] = randi_range(-APART, APART)
	if carry:
		out[ids[randi() % ids.size()]] = CARRY
	return out


# The same from a save: what is not such a thing is left out.
static func levels_saved(from: Variant) -> Dictionary:
	var out := {}
	for id in (from if from is Dictionary else {}):
		var by = from[id]
		if MATES.has(id) and (by is int or by is float) and (absi(int(by)) <= APART or (int(by) == CARRY and not CARRY in out.values())):
			out[id] = int(by)
	return out


static func kit(level: int) -> Dictionary:
	var out: Dictionary = KIT[0]
	for k: Dictionary in KIT:
		if level >= int(k["level"]):
			out = k
	return out
