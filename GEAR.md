# Mir Reborn — gear and heroes: how far to go

Written 2026-12-23 for the owner's request: "Mir had limited customization beyond weapon and armor. Wow had much
higher customization on both gear and character creation. Im looking for something in between." It holds the concept
sheets, the ideas behind them, what each choice costs, and the questions the owner's answers settle. **Nothing here is
built, and nothing is decided until the owner picks.** Names of other games only point at a mechanic; none of their
names, art or data go into the game. ○ marks what is from memory.

## The sheets

Each is a ladder of five, minimal to extreme, with everything else held still. The small figures under each are at the
game's own resolution on its own cobbles: judge those first, since that is what a player sees.

| Sheet (`tools/mockups/`) | 1 | 2 | 3 | 4 | 5 | Today | My pick |
|---|---|---|---|---|---|---|---|
| `gear_0_ways.jpg` (all of it together) | Working folk | Old guard | The middle | Raid heroes | Mythic | 1 | **3** |
| `gear_1_shape.jpg` | Clothes | Close | Built up | Broad | Huge | 1 | **3**, best gear 4 |
| `gear_2_finish.jpg` | Black iron | Steel | Bronze edges | Gold scrolls | All gold | 1 | **3**, best gear 4 |
| `gear_3_colour.jpg` | Undyed | Faded | One dye | Two dyes | Bright | 2 | **3** |
| `gear_4_light.jpg` | None | One rune | Burning blade | Lit armour | Wings | 1 | **2**, best gear 3 |
| `gear_5_pieces.jpg` | Two | Three | Five | Eight | Twelve | 1 | **3** |
| `gear_6_classes.jpg` | Same coat | Own dye | Own cut | Own trade | Own legend | 2 | **4** |
| `gear_7_you.jpg` | Man or woman | Hair | Skin, beard, marks | Face, age | Build | 1 | **3** |

"Best gear" is where the last weapon and armour in the game would stand: the distance between a new hero and that is
what a player climbs, so a ladder is a range to use, not one step to pick.

## What other games show on the hero

| Game | What is drawn | What we could take |
|---|---|---|
| Legend of Mir 2 | Armour, hair, weapon and an effect (wings), each its own layer; the class picks the set ([open client code](https://github.com/Suprcode/Crystal/blob/master/Client/MirObjects/PlayerObject.cs)) | The class shows in the cut of the armour; light is saved for the best gear |
| Diablo II | A figure in up to nine parts (head, torso, legs, each arm, each hand, two shoulder parts), and a part comes in light, medium or heavy ([a guide to its files](https://doczz.net/doc/432103/extracting-diablo-ii-animations)) | **Few shapes, many items**: hundreds of armours share three shapes a part, told apart by tint ○ |
| Ragnarok Online | Headgear in three places (upper, middle, lower), a garment on the back; costumes change the look and not the numbers ([headgear](https://irowiki.org/wiki/Headgear)) | A small figure gets its character from its head: the cheapest place to spend |
| Guild Wars 2 | One to four dyeable areas a piece; a dye is unlocked once and kept ([dye](https://wiki.guildwars2.com/wiki/Dye)) | Dyes as finds, kept for good |
| World of Warcraft | Nearly every slot; outlines are drawn for the class ([PC Gamer on its armour](https://www.pcgamer.com/an-unusual-insight-into-the-world-of-warcrafts-armour-art/)) | Shoulders and head carry the outline |
| Albion Online | No classes: "you are what you wear" ([Engadget](https://www.engadget.com/2013/11/06/more-on-albion-onlines-unique-equipment-customization-system/)) | Not this: our three classes are kept |

These are from search results; the pages themselves are outside this session's network and were not opened.

## A system in between (a proposal)

1. **Five pieces show, the rest only count.** Weapon, body, head, shoulders, cloak are drawn. Hands, feet, belt, neck
   and two rings give numbers and an icon. The Pieces sheet is why: at the game's size gloves and boots do not read.
2. **Few shapes, many items.** Each drawn piece comes in three weights (light, medium, heavy). An item is a shape, a
   finish and a dye. Three heads and four finishes are twelve helmets from three renders' work.
3. **The body is the class's; the rest is anyone's.** Body armour is cut for each class. Heads, shoulders and cloaks fit
   all three, so a rare cloak is a find for everyone.
4. **Dyes are found and kept.** One dyed area on the body and the cloak, tinted by the game.
5. **Light is earned.** Common gear never glows. A rare weapon has its rune; the best burns. Improving a weapon at the
   smith could raise its light a step, the old Korean way ○.
6. **You choose the hair, skin, beard and a mark.** The face shows on the start screen, not in the field.

Ideas left out, to bring back if wanted: a wardrobe (wear one piece's numbers and another's look), sets whose seams
light when three are worn, a hero's build.

## What it costs

Measured from today's sprites: a body is 8.3 MB on the phone (5.4 MB to download), a weapon 6.8 MB (0.8 MB). A set is 776
frames, about 8 to 10 minutes to render. The heaviest place stands at about 84 of the 100 MB allowed on a phone.

| Choice | What it adds |
|---|---|
| A dye, a finish made by tint | Nothing to render |
| Hair, a head, shoulders | One layer each, for a man and a woman: ~20 minutes to render, about 2 MB in memory (an estimate, by their size beside the weapon's) |
| A cloak | The same work, about 6 MB: it is nearly as large as the body (an estimate) |
| Five pieces at once | About 10 MB over today (an estimate): it just fits, so it needs a measured test before anything is promised |
| Own cut for each class | Body armour three times over, as today |
| A build (step 5 of You) | **Every piece again for each build.** The dearest choice on the sheets |
| Each class moving its own way (T193) | Every shared piece three times over. Decide it together with this |

## The body these are drawn on

The heroes in the game are made from two packs only the owner can download (T184). These figures use another body, free
for any use (CC0) and reachable by any session: MakeHuman's, with its age, build and face shapes (`tools/gear_body.py`).
If the owner likes it, the heroes could be remade on it and would no longer depend on those packs.

The cloth is simulated, the plates, mail, hair and light are built in code (`tools/gear_kit.py`), the materials are Poly
Haven's photographs. They are concepts: the hem of a cloak or a shoulder plate has not been made to run, fight or die.

The art lead sent them back once (mantles, shield, hat, plate and scrollwork were fixed) and still finds: the
Saltbinder's belt too wide, a dark gap behind some mantles' collars, hair and skin not good enough for a close portrait,
the lit armour's scrolls in even rows, and leather shoulders and shells too clean. All would be done again for the game.

    python3 tools/gear_concepts.py render shape      # the figures whose names start so
    python3 tools/gear_concepts.py sheets            # the sheets

## For the owner

1. Which of the five whole ways is closest, for a new hero and for the best gear in the game?
2. On the seven ladders: which number is too far?
3. Five pieces showing, or more?
4. How much of the hero is yours to choose at the start?
