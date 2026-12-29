# The quest chains of Saltmere's quest-givers (CHAINS by chain id; an NPC's "quest" value is its chain id).
# Quest fields:
#   title, text (what Hale says), done_text (said when paying out)
#   kind   "kill" (n of monster type `target`), "reach" (enter map `target`),
#          "boss" (kill a boss of type `target`),
#          "bring" (T129c: carry n of item `target`, which monster `from` drops by the trade road at `chance`;
#          paying out takes them)
#   n      how many (kill and bring)
#   objective   progress label in the quest window ("Foxes slain" -> "Foxes slain 1/3")
#   gold, xp, item   rewards (item is optional)
# Quests are handed out in order; progress counts once the chain is started.

const CHAINS := {
	"hale": {"giver": "Warden Hale", "farewell": "Saltmere is safe, thanks to you. Walk well, friend.", "quests": [
		{"title": "Thin the Foxes", "kind": "kill", "target": "fox", "n": 3, "objective": "Foxes slain",
			"text": "Foxes are raiding the fields. Kill three and I'll pay you.",
			"done_text": "Good work. The farmers sleep easier.", "gold": 30, "xp": 20},
		{"title": "Into the Warrens", "kind": "reach", "target": "warrens", "n": 1, "objective": "Foxfire Warrens entered",
			"text": "The beasts nest in the Foxfire Warrens, in the cave to the north. No one goes in alone and comes out. Ask Marta at the Tarred Gull for company first.",
			"done_text": "You went in and came back. Few do. Take this stone: set it in a ring and it feeds you.", "gold": 50, "xp": 30, "item": "bloodstone_rough"},
		{"title": "The Old Ember", "kind": "boss", "target": "ember", "n": 1, "objective": "Old Ember slain",
			"text": "Their leader, Old Ember, burns in the deepest chamber. End it.",
			"done_text": "Old Ember is dead. Saltmere owes you. Take this. The guard's captain will see you now.", "gold": 120, "xp": 60, "item": "mending_ring"},
	]},
	# T129c: the guard captain's bounties on the road's monsters, inside the yard (so only with leave)
	"hesketh": {"giver": "Captain Hesketh", "farewell": "The road is quieter than it has been in years. The guard won't forget it.", "quests": [
		{"title": "Bramble on the Road", "kind": "bring", "target": "bramble_pelt", "from": "bramble", "chance": 0.7, "n": 5,
			"objective": "Bramble pelts", "text": "Bramble foxes are worrying the carriers on the inland road. Bring me five of their pelts.",
			"done_text": "Five fewer at the carriers' heels. Your pay.", "gold": 90, "xp": 60},
		{"title": "Ash by the Wayside", "kind": "bring", "target": "ashen_pelt", "from": "ashen", "chance": 0.7, "n": 6,
			"objective": "Ashen pelts", "text": "Ashen foxes den beside the road up the valley. Six pelts, and I'll know you thinned them.",
			"done_text": "The traders will walk easier. Take this jerkin from our stores.", "gold": 150, "xp": 110, "item": "studded_leather"},
		{"title": "The Pass Road", "kind": "bring", "target": "gloom_pelt", "from": "gloom", "chance": 0.7, "n": 4,
			"objective": "Gloom pelts", "text": "Gloomfoxes hold the road under the rockfall, and my men will not go. Bring me four pelts.",
			"done_text": "Four gloom pelts. I had not thought to see one. This is yours.", "gold": 280, "xp": 180, "item": "thunder_egg_cut"},
	]},
	"tolvar": {"giver": "Tolvar the Gravedigger", "farewell": "The dead rest. So do I. Go well.", "quests": [
		{"title": "Cold Lights", "kind": "reach", "target": "hollow", "n": 1, "objective": "Hollow Deep entered",
			"text": "Cold lights burn under the north-west hills. The dead are restless. Ask Marta at the Tarred Gull who will go with you, then go down and look.",
			"done_text": "You saw them too. Then I am not mad. Here, a cold stone for cold work.", "gold": 60, "xp": 40, "item": "rime_pearl_rough"},
		{"title": "Restless Barrows", "kind": "kill", "target": "barrow", "n": 4, "objective": "Barrow dwellers slain",
			"text": "The barrow dwellers walk again. Put four back in the ground.",
			"done_text": "Four less. My spade rests a little.", "gold": 90, "xp": 60},
		{"title": "The Hollow Mother", "kind": "boss", "target": "hollow_mother", "n": 1, "objective": "Hollow Mother slain",
			"text": "Something calls them up. The Hollow Mother, in the deepest dark. End her.",
			"done_text": "It is quiet at last. Take this from the old stones.", "gold": 180, "xp": 100, "item": "cinder_ring"},
	]},
}
