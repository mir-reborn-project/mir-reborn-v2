# Mir Reborn — gear and heroes: how far to go

Written 2026-12-23 for the owner's request: "Mir had limited customization beyond weapon and armor. Wow had much
higher customization on both gear and character creation. Im looking for something in between." It holds the concept
sheets, the ideas behind them, what each choice costs, and the questions the owner's answers settle. **Nothing here is
built, and nothing is decided until the owner picks.** Names of other games only point at a mechanic; none of their
names, art or data go into the game. ○ marks what is from memory.

## How many slots (owner, 2027-01-01): all of them

"We need a AAA equipment window. All the conventional armour slots and an image of the hero." Built: head, neck, shoulders, cloak, chest, wrists, hands, belt,
legs, feet, two rings, weapon and off hand (`inventory_ui.gd`). This answers "Five pieces showing, or more?" for what he can *wear*. The owner, the same day,
on what to fill first and on the second ring: "Start with helmets, and keep the two rings". Helmets are T219 (`plan/cards/T219.md`), HELD for their pictures. Still open: what fills the other nine, and how many of them
are drawn on him in the field.

| Helmet (T219, proposed) | Level | Where | Gives |
|---|---|---|---|
| Oiled Leather Cap | 1 | Everyday: Odric, foxes, brambles | +5 health |
| Watchman's Helm | 5 | Prize: the Warrens' chests; Odric | +12 |
| Emberbrush Helm | 6 | Boss's own: Old Ember, one time in three | +18 |
| Tidewarden's Helm | 9 | Prize: the Hollow Deep | +26 |

Every class wears them, the Ashcaller over the hood. One number each, as today's armour has: no random lines and no sets, which stay the owner's to decide. Nothing else would drop less often for them, and the nine builds stay "fair" (`tools/balance.py`).

## The direction now (owner, 2026-12-23): pictures first, then Meshy

The owner on the sheets below: "it looks like a low budget nativity". The coded figures are not the look; they stay only
for what the ladders measure (pieces, light, memory). The look comes from pictures the owner makes with an image
generator, turned into 3D by Meshy (not tried yet), then rendered to sprites by our tools as every character is.

**The level 4 Sellsword is drawn** (the owner has the pictures; they are not in this public repository without their
word): blackened iron helmet, pale fur collar, layered shoulder plates, split knee-length coat of dark hide with worn
bronze edges, one torn red sash, wrapped boots. The owner: "a mid game set outfit. Good gear but not mythic or
legendary", with versions wanted "going down to peasant". At the game's size he reads by the pale fur, the red and the
bronze edges.

| Level (proposed) | Look | New at this step | Stands for today |
|---|---|---|---|
| 1 Peasant | Undyed wool shirt, rope belt, bare head | A red rag at the waist | no armour |
| 2 Recruit | Quilted jacket to the hip, cloth cap | Padding, a belt | `padded_tunic` |
| 3 Hired sword | Leather coat to the knee, plain iron cap | One iron shoulder, a longer coat | `studded_leather` |
| 4 Veteran | The one drawn | Fur, both shoulders, bronze edges | `emberhide_vest` |
| 5 Champion, 6 Legend | v0.2 | A cape and full plate; one thing only it has | none |

- The red cloth runs through every level. Each level must have its own outline and main colour at 88 px.
- Style proposed: northern (fur, wool, worn iron); southern later. The owner has gone on with northern, not said yes to it.
- Not Mir's: no fan or yin-yang and no Warrior/Wizard/Taoist. The Ashcaller burns (charcoal and ember, not blue), the
  Saltbinder is of the sea (sea-green, shell, bone, rope). Men and women both.
- Pictures for Meshy: one figure, empty hands, no cape, arms off the body, plain grey ground; front, back and side as
  separate files. Weapons and capes are made apart, since they fuse to the body.
- **The Hollow Deep's armour, the Sellsword's, first picture in** (owner, 2026-12-29; `armour-hollow-sellsword-front-1.jpg`, `plan/pictures.md`; no yes given yet): overlapping plates of pitted iron (`#373535` to `#797778`) on chest, shoulders and upper
  arms, a skirt of plates in three rows with a long one in front, all edged in worn gold (`#7b664b`), over a knee-length fur-side-out hide coat (`#2b2420` to `#6e5c4b`), one torn red sash hanging to the coat's hem (`#412324`), wrapped boots, bare head. The
  pose is right for a model: arms and legs well apart, hands empty. Shrunk to the game's size on the Hollow Deep's floor it is far richer than today's armour, but the coat and boots sink into the ground and the red is faint, and
  by its description it is close to the Veteran (dark iron, red sash, metal edges). Proposed: the same with a pale silver-grey sealskin coat, which would tell the two apart and show in the dark.
- Next: the Veteran through Meshy on its free plan (the owner, screenshots, one from above). If he is good, a month of Pro,
  then him walking and fighting in the game before any other model. Free downloads are untextured and need a credit to Meshy.

## Loot and looks (owner, 2026-12-27): the order is agreed, the loot is not

The owner on T198's panel: "Lets get them ordered in a sheet and focus on coverage for a bit. Look into other mmos and how they structure look progression. I like the legend of mir loot system with a little poe
twist." The sheet is `tools/mockups/gear_ladder.jpg` (`tools/gear_ladder.py`): every weapon in the order it is found. Since 2026-12-28 each class's own and the rare find are drawn on it too, after the owner's photographs
(`tools/mockups/t198_target2.jpg`). The owner on all eleven, 2026-12-28: "yes to all eleven". They are in the game (T198), each where the sheet has it; the numbers are first ones, for T203 to weigh.

**Where each weapon is found (T198, `data/items.gd`)**

| Weapon | Damage | Where |
|---|---|---|
| Wrecker's Hatchet | 3 to 4 | Odric from level 3 (60 gold); the Warrens' ordinary monsters |
| Ashwood Sabre; an Ashcaller finds the Charred Rod in its place, a Saltbinder the Marsh Hook | 3 to 5 | as the sabre always was: chests, elites, now and then a monster. Odric sells the sabre alone, from level 5 (200 gold; it was level 3 and 60) |
| Den Mother's Fang | 5 to 8, heals | Old Ember; Odric from level 7. No longer in the Hollow Deep's chests |
| Tidewarden's Cutlass | 6 to 9 | the Hollow Deep: its chests, elites, 1 in 100 of its monsters |
| Barrow Blade; the Crypt Candle, the Tidebone Sceptre | 7 to 10 | the Hollow Deep's chests and elites |
| The Hollow Bell | 8 to 12 | Vael, always |
| The Keeper's Light | 7 to 13 | 1 in 50 of the Hollow Deep's chests, 3 in 100 from Vael |

Anyone can wear any of them; a class's own is only what that class finds (`Items.own`).

**What our own data said** (2026-12-27, before the weapons went in)
- Nothing better drops after Old Ember in any slot. Levels 7 to 15 are 94% of all the experience in the game (`XP_TABLE`), and the Hollow Deep's chests and elites give the Warrens' gear again.
- Odric sells the Den Mother's Fang from level 7 for 400 gold, so the first boss's prize can be bought. He also sells the sabre (level 3, 60 gold) before the hatchet would come (level 5): the sheet has them 3 and 5.
- Two of the three classes have no weapon of their own in the game (theirs are drawn, T198): an Ashcaller casts with a sword. A weapon's damage counts in spells too (`hero_roll`).
- Damage alone fades as a reward, since each level adds 1. Average hit: the rusty blade is +25% on bare hands at level 1; the cutlass +4% on the fang at level 9; the bell +14% on the fang at level 12.

**What other games do** (from search results; the pages are closed to this session, and most Mir sources are private servers' forums and wikis)

| Game | How looks climb | How loot works |
|---|---|---|
| Legend of Mir 2 | A new armour look about every 11 levels: 1, 11, 22, 33, then one for each class at 50 ([armours](https://www.lomcn.net/wiki/index.php/Armours)). Weapons come faster: 1, 5, 13, 20, 40 ([weapons](https://www.lomcn.net/wiki/index.php/Weapons)) | Fixed, named things; any may drop with stats added ([one server](https://www.lomcn.net/forum/threads/legend-of-mir-ii-the-last-chapter.112139/)). The best are so rare that people talk about them |
| Path of Exile | A unique has art of its own; the rest look like their base ([rarity](https://pathofexile.fandom.com/wiki/Rarity)) | Magic: 2 lines at most; rare: up to 6; a unique's lines are fixed, and deeper places roll better ones |
| Diablo II | Some uniques have their own art, others are the plain thing in another colour ([items](https://diablo2.diablowiki.net/Item)) | As Path of Exile, which grew from it ○ |
| World of Warcraft | Gear themed from the place it comes from ([Classic](https://classic.wowhead.com/news=311835)) | Fixed things from known bosses ○ |
| MU Online | The same thing changes as it is improved: a tint at +3 and +5, a glow at +7, a stronger one at +9 ([guide](https://muonline.webzen.com/en/gameinfo/guide/detail/32)) | |

**The look: the further from town, the stranger.** The base decides the look; its lines never change it.
1. *Everyday* (Odric, ordinary monsters): tools of iron, wood and bronze. Rusty, bronze, hatchet.
2. *Prize* (chests, elites): made by someone who is gone. Sabre, cutlass, and each class's own.
3. *Boss's own*: made from the boss, seen nowhere else. Fang, bell.
4. *One very rare find*. The only thing in v0.1 that might carry a light ("Light is earned").

**The loot: Mir's bones, a little Path of Exile**
- Mir's: few things, each with a name you learn, known places to find them, long odds on the best. No piles of junk to sort.
- The twist: a found weapon, armour or ring may carry **one or two extra lines**, never more, and the deeper dungeon rolls the better grade. Odric's goods are always plain, so finding beats buying.
- The name's colour says it at a glance: white plain, blue one line, yellow two, orange a boss's own.
- A boss's own thing always has the same line, one that changes how you play. The fang heals you as you strike (it does today). The bell might toll on every fifth strike and stagger what stands near.
- First numbers, to be weighed in `tools/balance.py` before any data: ordinary monsters' finds 15% one line, 3% two; elites and chests always one, 20% two.

| Line | Warrens | Hollow Deep |
|---|---|---|
| Damage | +1 | +2 |
| Health | +5 to 10 | +12 to 20 |
| Healing a second | +0.3 | +0.8 |
| Critical chance | +2% | +4% |
| Mana for each kill | +1 | +2 |
| Leech (inside `SKILLS.md`'s cap) | 1% | 2% |
| Gold found | +10% | +20% |
| One named ability's damage | +8% | +15% |

**The owner's answer, the same day:** yes to the order. On loot: "I havent made up my mind". "The game should be playable but hard with a blue weapon." "Is there something to be said about not having colour coded weapons
but sets that unlock a talent tree ability": 2 pieces a bonus, 3 slightly more, the full set a "quirky character defining buff". Sets came late in Mir, from bosses "way to hard for the hero to kill alone. Guild runs
and generous friend". "An exercise in nostalgia with a modern twist"; "very carefully calibrated and thought through".

**How hard the bosses are** (T203, 2026-12-28; `tools/boss_table.py`, twenty fights a class; the hero with Marta's three, who wear blue from his level 5 whatever he wears; the whole table is in `plan/cards/T203.md`)

| Where, level | Who | Hero's gear | How | Sellsword | Ashcaller | Saltbinder | Won |
|---|---|---|---|---|---|---|---|
| Old Ember, 8 | party | white | well | 8, 222 s | 12, 131 s | 12, 127 s | 53% |
| Old Ember, 8 | party | white | still | 0 | 0 | 1, 391 s | 2% |
| Old Ember, 8 | party | blue | well | 13, 171 s | 8, 121 s | 13, 87 s | 57% |
| Old Ember, 8 | party | blue | still | 0 | 0 | 1, 179 s | 2% |
| Old Ember, 8 | party | orange | well | 20, 70 s | 19, 66 s | 20, 77 s | 98% |
| Old Ember, 8 | party | orange | still | 2, 228 s | 3, 308 s | 11, 126 s | 27% |
| Vael, 13 | party | white | well | 12, 197 s | 3, 301 s | 5, 100 s | 33% |
| Vael, 13 | party | white | still | 2, 391 s | 0 | 0 | 3% |
| Vael, 13 | party | blue | well | 18, 156 s | 11, 200 s | 10, 118 s | 65% |
| Vael, 13 | party | blue | still | 2, 387 s | 0 | 4, 94 s | 10% |
| Vael, 13 | party | orange | well | 20, 71 s | 17, 114 s | 19, 71 s | 93% |
| Vael, 13 | party | orange | still | 4, 327 s | 0 | 11, 74 s | 25% |

- Before T203 every boss fell to one hero alone, gear or none, in 5 to 15 s.
- **White and blue are nearly the same gear:** a blue weapon and vest are 1 more damage and 10 more health than white ones, so a boss can hardly tell them apart (the target was 1 in 5 against 2 in 3). Orange is felt. **For the loot card:** the
  step from white to blue is what is missing, not a harder boss.
- The target it was weighed against (the card's): white, 1 in 5; blue, 2 in 3, a minute or two, lost by standing still; orange, nearly always.

**Sets, a proposal**
- *They are truly Mir's.* One set was five pieces (blade, helmet, necklace, ring, bracelet) for damage, speed and never breaking; another was four and let its leader call the whole group to him
  ([sets](https://www.lomcn.net/wiki/index.php/Sets)). The second is the "quirky" kind.
- *Where others went wrong.* Diablo II: pieces weak alone, outgrown before the set was whole; its makers conceded it was poorly done ([wiki](https://www.purediablo.com/d2wiki/Set)). Diablo III: bonuses so large they chose the build for you
  ([Icy Veins](https://www.icy-veins.com/d4/news/diablo-4-devs-explain-how-sets-will-avoid-diablo-3s-biggest-mistake/)). So each piece is worth wearing alone, and the full set changes how you play far more than how hard you hit.
- *Colour then says only where a thing came from*, as it does today: white everyday, blue a prize, orange a boss's own, and a fourth for a set. No random lines: a few fixed things can be weighed one by one, hundreds of rolls cannot.
- *The talent tree is ready for it.* Every tree has a fork where taking one side locks the other (`data/talents.gd`). Two pieces: one more rank in a talent. Three: one more in another. The full set: **both sides of a fork**, which no hero can
  have otherwise. Sellsword, Wide Arc and Deep Cut: one Cleave leaves the whole ring of foes bleeding. Ashcaller, Wildfire and Searing Mark: everything a Firebolt splashes burns. Saltbinder, Marsh Rot and Salt Shards: a charm bursts and the rot goes with it.
- *It needs two more slots.* Three slots today can't hold 2, 3 and full. A helmet and a necklace make five; only the helmet is drawn on him.
- *Nobody to raid with?* Answered the same day: every dungeon becomes a party's work, three fighters called together by the tavern keeper (`plan/cards/group_party.md`, T201 to T205). For sets, still open: the two bosses back far
  stronger after their first death (same rooms, no new zone), and one of the party who trades a spare piece for the one you lack, the generous friend.
- One set a class, three in all. Start with one, and weigh it, before the others.

**The six missing weapons, for the owner's picture maker**: the prompts are in `plan/cards/T198.md`.

**What it takes** (if lines are chosen)
- The lines need no art. The bag holds ids as text, so a line can ride in the id (`ashwood_sabre+dmg1`) and old saves still load; whatever reads `Items.ITEMS[id]` directly must go through `Inventory.info`.
- Odric stops selling the fang, and `economy.gd` needs another level 7 ware.
- Six more weapons: the five class pieces and the rare one. Two sets each, about 20 minutes to render.
- Then armour and a ring for the Hollow Deep: its armour follows the ladder of looks above.
- Later, if wanted: a smith who eats spare finds to improve a weapon, and may fail (Mir's refining).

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

These were asked about the coded sheets; the direction above comes first.

1. Which of the five whole ways is closest, for a new hero and for the best gear in the game?
2. On the seven ladders: which number is too far?
3. Five pieces showing, or more?
4. How much of the hero is yours to choose at the start?
