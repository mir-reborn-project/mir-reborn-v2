extends RefCounted
# Villagers: the silly things they shout at the hero (chat_ui.gd), and how they
# walk about town (main.gd: spawn_group, update_npcs).
# Lines are keyed by NPC kind; "any" is shared by every kind listed in KINDS.

const KINDS := ["townsfolk", "farmer", "innkeeper", "drinker_bar", "drinker_bar2", "drinker_stand", "drinker_e",
	"drinker_w", "drinker_w2", "pedlar", "carrier", "salt_priest"]
const OWN := ["pedlar", "carrier", "salt_priest"]     # T129a: these say only their own lines, never "any"
const RANGE := 4             # tiles from the hero at which they may pipe up on their own
const TALK_RANGE := 3        # tap a villager: they answer once the hero is this close
const GAP := Vector2(9.0, 20.0)   # seconds between one person's remarks (min, max)
const QUIET := 2.5           # seconds after anyone speaks before the next can

# Walking: an unhurried stroll, long pauses, mostly in little groups.
const GROUP_KINDS := ["townsfolk", "farmer"]
const ALONE := 0.3           # share of placed villagers with no companions
const THREES := 0.3          # share with two companions (the rest have one): 1 extra on average
const STEP_TIME := 0.95      # seconds per tile (was 0.45)
const WALK_ANIM := 0.32      # run-cycle speed, times RUN_FPS (was 0.6)
const PAUSE := Vector2(5.0, 12.0)  # seconds a group leader stands before strolling on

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
		"Evenin', sock sniffer!",
		"Is that your face, or did a bat land on you?",
		"Hullo, pickle pants!",
		"Big hero, tiny brain. Nice to meet you!",
		"Did you comb your hair with a fork?",
		"Ooh, a real adventurer! Smells like old cheese.",
		"Hiya, toad toes!",
		"My nan swings a sword better than you.",
		"You've got something on your chin. It's your chin.",
		"Hey, dingbat! Mind the puddle. Too late.",
		"Greetings, Lord of the Smelly Socks!",
		"Don't trip over your own feet again, clumsy clogs.",
		"Who let the snail out? Oh, it's you, slowpoke.",
		"Brave hero, can you count to ten yet?",
		"Say, wobble knees, how's the rat hunting?",
		"I'd wave, but I'm holding my nose.",
		"Psst! Your armour's on backwards. Made you look!",
		"Hello, lumpy! I mean... hero.",
	],
	"townsfolk": [
		"Ahoy, barnacle bottom!",
		"Fair winds, fish face!",
		"Smells like low tide... oh, it's you.",
		"Swab the deck with your hair, mop top!",
		"I've met eels with better manners, slimy.",
		"Careful, the gulls think you're a sardine.",
		"Ahoy, bilge brain! Seen any mermaids?",
		"You walk like a crab with a cramp!",
		"Avast, soggy socks!",
		"I've caught bigger heroes in my nets, minnow.",
		"Oi, squid lips! The docks are that way.",
		"Smell that sea air? No? Because you're in the way, stinker.",
		"Yo-ho-ho and a bottle of bath water, for you!",
		"Shiver me timbers, it's Captain Pong!",
		"Hey, kipper breath! Catch anything? A cold, maybe?",
	],
	"farmer": [
		"Shoo! Thought you were a turnip.",
		"Hullo, potato head!",
		"My pig washes more than you do.",
		"Mind the cabbages, clompy!",
		"Oi, carrot nose! Get off my field!",
		"Even my scarecrow has better hair, straw brain.",
		"You've got hay in your ears, hayseed.",
		"Moo! Sorry, thought you were one of my cows.",
		"Hello, muddy boots! Fancy a turnip?",
		"Shoo, shoo, chicken legs!",
	],
	# the Tarred Gull's regulars (every drinker_* kind)
	"drinker": [
		"Marta! Another one, and less brine in it!",
		"Sit down, sword waver, you're blocking the fire.",
		"Saw a fox the size of a cart past the farm. Swear on my boots.",
		"Hands off my mug, mud muncher.",
		"Fenn knows two tunes. I love them both.",
		"The Warrens? You'd have to be soup for brains. Cheers!",
		"To the Hollow Deep: may it stay deep and far away!",
		"This ale tastes of tar and regret. Lovely.",
	],
	# T129a: the traders on the road inland (trade_road.gd)
	"pedlar": [
		"Pins, pots, pickled eggs! No? Your loss, egg face.",
		"Four days over the pass, and the first face I see is that one.",
		"Mind the road past the gibbet. The bones there don't stay put.",
		"Odric's my cousin. He got the stall, I got the blisters.",
		"I'd sell you soap, but I've only the one crate.",
		"They've cleared the rockfall! Well, a cart's width of it.",
		"Never buy a boot from a man who's limping. That's free, that one.",
		"If a fox asks, I went the other way.",
	],
	"carrier": [
		"Salt fish out, turnips in. That's trade, turnip.",
		"Can't stop. If I stop, I sit, and if I sit, I stay.",
		"The guards walk as far as the gibbet. After that I walk faster.",
		"Smell that? Forty herring. And you, a bit.",
		"Over the pass by dark, or I sleep in a ditch again.",
		"My feet have feet of their own by now.",
		"You could carry this for me, noodle arms. No, I thought not.",
		"Straight up the valley, left at nothing, over the top. Easy.",
	],
	# T205: the salt priest in his chapel on the beach
	"salt_priest": [
		"Sit where you like. Not that one, it floats.",
		"Salt on them, salt round them. Then they lie down. Mostly.",
		"The sea wants the chapel. I've asked it to wait.",
		"Mind your boots. I gave up on mine years ago.",
		"It was a grain when I came. I've been here a while.",     # T212: the great crystal
	],
	"innkeeper": [
		"Wipe your feet, mud muncher!",
		"A bath's two coppers, stinky. Just saying.",
		"Back again, belly rumble? Stew's on the fire.",
		"No sword fights near the soup, butterfingers!",
		"Your room's ready, snore monster.",
	],
}

# The salt priest over whoever wakes in the chapel on the beach (T204, run_back.gd; T205 builds it and him). A faith of our own: never
# named as any other. After a wipe: the rite paid in full, in part, or with nothing.
const PRIEST := {
	"name": "The salt priest", "col": Color(0.8, 0.88, 0.9),
	"alone": [
		"The salt wouldn't keep you. Up you get.",
		"Back again. Mind the step, it's under water.",
		"Cold, was it? They all say that.",
		"The tide brought you in. Next time, walk.",
	],
	"paid": "Four in one tide. The rite is %d gold. Done.",
	"short": "The rite is %d gold. You have %d. That will do.",
	"poor": "Four in one tide, and no coin. The salt can wait.",
}

# The party in a fight (T202, party_fight.gd): one line in PARTY_QUIET s at the most. "slam", "embers": the boss gathers itself; "mends": the
# Saltbinder to the hero; "mended": one of the others to her; "calls": she raises the Drowned Captain; "won": the boss is dead. As one falls: data/party.gd FALLS.
const PARTY_QUIET := 10.0
const PARTY := {
	"slam": ["It's rearing up. Back, back!", "Mind its feet. Get clear!", "Here it comes. Off you get!"],
	"embers": ["Look up! Embers!", "Hot above us. Scatter!", "It's raining fire. Move, turnip!"],
	"mends": ["Hold still. There.", "You're leaking. Not any more.", "Salt on it. Yes, it stings."],
	"mended": ["Ta, Morwen. That stings.", "Ooh, that's cold. Better, though.", "Good as new. Nearly."],
	"calls": ["Up, Captain. There's work.", "Rise, you wet lot. You owe me.", "They drowned. They'll get over it."],
	"won": ["It's down! Did you all see that?", "Dead as a herring. Well done, us.", "That's the big one. Stew's on me."],
}


static func pick(kind: String) -> String:
	var pool: Array = ([] if kind in OWN else LINES["any"]) + LINES.get(kind, LINES.get(kind.get_slice("_", 0), []))   # drinker_bar: "drinker"
	return pool[randi() % pool.size()]
