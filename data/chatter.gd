extends RefCounted
# Silly things townsfolk shout at the hero when they walk past (chat_ui.gd).
# Keyed by NPC kind; "any" is shared by every kind listed in KINDS.

const KINDS := ["townsfolk", "farmer", "innkeeper"]
const RANGE := 4             # tiles from the hero at which they may pipe up
const GAP := Vector2(9.0, 20.0)   # seconds between one person's remarks (min, max)
const QUIET := 2.5           # seconds after anyone speaks before the next can

const LINES := {
	"any": [
		"Hello, stink head!",
		"Hi there, butt breath!",
		"Oi, goblin nose! Lovely day.",
		"Mornin', mushroom feet!",
		"Look who it is: Sir Smells-a-Lot!",
		"Your boots squeak like a wet rat.",
		"Wipe your nose, hero. No, the other side.",
		"Ha! Nice helmet, bucket brain.",
		"Back from the caves? You smell like it.",
		"Hey, noodle arms! Lift anything yet?",
	],
	"townsfolk": [
		"Ahoy, barnacle bottom!",
		"Fair winds, fish face!",
		"Smells like low tide... oh, it's you.",
		"Swab the deck with your hair, mop top!",
		"I've met eels with better manners, slimy.",
		"Careful, the gulls think you're a sardine.",
	],
	"farmer": [
		"Shoo! Thought you were a turnip.",
		"Hullo, potato head!",
		"My pig washes more than you do.",
		"Mind the cabbages, clompy!",
	],
	"innkeeper": [
		"Wipe your feet, mud muncher!",
		"A bath's two coppers, stinky. Just saying.",
	],
}


static func pick(kind: String) -> String:
	var pool: Array = LINES["any"] + LINES.get(kind, [])
	return pool[randi() % pool.size()]
