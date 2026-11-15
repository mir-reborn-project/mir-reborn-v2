# The quest chain of Warden Hale, the quest-giver in Saltmere's plaza.
# Quest fields:
#   title, text (what Hale says), done_text (said when paying out)
#   kind   "kill" (n of monster type `target`), "reach" (enter map `target`),
#          "boss" (kill a boss of type `target`)
#   n      how many (kill only)
#   objective   progress label in the quest window ("Foxes slain" -> "Foxes slain 1/3")
#   gold, xp, item   rewards (item is optional)
# Quests are handed out in order; progress counts once the chain is started.

const GIVER := "Warden Hale"

const CHAIN := [
	{"title": "Thin the Foxes", "kind": "kill", "target": "fox", "n": 3, "objective": "Foxes slain",
		"text": "Foxes are raiding the fields. Kill three and I'll pay you.",
		"done_text": "Good work. The farmers sleep easier.", "gold": 30, "xp": 20},
	{"title": "Into the Warrens", "kind": "reach", "target": "warrens", "n": 1, "objective": "Foxfire Warrens entered",
		"text": "The beasts nest in the Foxfire Warrens, in the cave to the north. Go in and see for yourself.",
		"done_text": "You went in and came back. Few do.", "gold": 50, "xp": 30},
	{"title": "The Old Ember", "kind": "boss", "target": "ember", "n": 1, "objective": "Old Ember slain",
		"text": "Their leader, Old Ember, burns in the deepest chamber. End it.",
		"done_text": "Old Ember is dead. Saltmere owes you. Take this.", "gold": 120, "xp": 60, "item": "mending_ring"},
]
