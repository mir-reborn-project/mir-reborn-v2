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

const TITLE := "The Gull's regulars"
const ASK := "Going below, are you, belly rumble? Not by yourself, you're not. These three have eaten my stew all winter and owe me for every bowl. Say where."
const WORD := "You have my word, mud muncher. They'll be waiting at the bottom of the first stair."
const WAITING := "They're in %s already, stinky, sat by the first stair with my good lamp. Don't keep them. Or do you want them somewhere else?"
const HELLO := ["There you are. Took your time.", "Marta said you'd come. Lead on.", "Mind your feet, it's foul down here."]
const FALLS := ["I'm done. Go on without me...", "Tell Marta... I'll pay for the stew...", "Not... down here..."]
const HOME := "The dungeon is done: your party goes home to the Tarred Gull"


static func kit(level: int) -> Dictionary:
	var out: Dictionary = KIT[0]
	for k: Dictionary in KIT:
		if level >= int(k["level"]):
			out = k
	return out
