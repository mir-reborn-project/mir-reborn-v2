# Mir Reborn — skills: trainers, passives, talents and stones

Written 2026-12-10 for the owner's request of 2026-12-07. It is the spec for PLAN.md's cards T121–T127
and the yardstick for any later change to the classes. Nothing here is built yet. Every number is checked
by `tools/balance.py` (section 9) and is a first draft to be tuned by playing at Gate 14.

Names of other games appear only to point at a mechanic; none of their names, art or data go into the
game (CLAUDE.md: original content only). Marks: **○** from memory.

## 1. What the owner asked (2026-12-07)

1. Passive abilities.
2. Each class needs a trainer.
3. Abilities are learned, not selected (today a talent point buys each tree's ability).
4. Talent trees improve the abilities.
5. Stones (a gem system of our own) augment the abilities: poison, freeze, scorch and the like.
6. Damage turning into self-healing is possible without spending a whole talent tree on it.
7. All of it balanced, with a distinct way to play for each class and each build.

## 2. How games of the era did it (○)

| Game | What it did | What we take |
|---|---|---|
| Legend of Mir 2 | Skills learned from a book bought at a level, then trained from level 1 to 3 by using them; the warrior's passives (a periodic heavy blow); the Taoist's poisons | Lessons at a level for gold; ranks by use; a heavy-blow passive; poison as a status |
| Diablo II | Skill points; gems socketed into gear | Stones set into a socket |
| Path of Exile | Support gems linked to a skill change what it does | A stone changes the skill it sits in, not the hero |
| Diablo III | One rune per skill changes its form | Each tree's fork changes its ability's form |
| Lost Ark | Pick one of two or three changes per tier of a skill | The fork: one of two, the other locked until a reset |

Our own form: a stone is **set into the gold settings of an ability's ring** (the owner's UI target:
carved stone, gold filigree, set gems), and the HUD's rings show the stones they hold.

## 3. Four layers, one job each

| Layer | Where | It decides | A class has |
|---|---|---|---|
| **Lessons** | The class's trainer in Saltmere, for gold, at a level | *What* you can do | 4 abilities, 3 passives |
| **Use** | Fighting | *How well*: ranks 1–3 | Ranks on each ability |
| **Talents** | The talent panel, a point a level (14 at 15) | *How it behaves*: numbers and forms | 3 trees of 4 rows |
| **Stones** | Found as loot, set into an ability | *What it carries*: a status or leech | 2 sockets an ability at rank 3, 1 on the Strike |

Rules that keep them apart: talents never grant an ability; stones never raise an ability's own damage;
passives belong to no tree; every class learns every lesson (builds come from talents and stones, never
from missing an ability).

## 4. Trainers, lessons and ranks

### The trainers

| Class | Trainer | Where (Saltmere) | Figure (no new art) |
|---|---|---|---|
| Sellsword | **Brennick, the Old Blade** | In the smithy's open front on the quay, beside the anvil | The warden's set, recoloured |
| Ashcaller | **Wenna the Chandler**, a reader of the burnt script | Chandler's Townhouse (candles and tallow: fire kept tame) | The barkeep's set, recoloured |
| Saltbinder | **Elowen the Saltcooper**, keeper of the shrines | Saltcooper's Cottage by the harbour mouth | The gravedigger's set, recoloured |

A tap walks you to your trainer, as to Odric, and opens the **Training** panel (built like the trade
panel). Another class's trainer says one line and nothing opens ("I teach only those who carry fire.").
A trainer's figure gets a proper render later, at a gate's word.

### The lessons

| Level | Sellsword | Ashcaller | Saltbinder | Gold |
|---|---|---|---|---|
| 1 | Cleave | Firebolt | Salt Charm | known from the start |
| 2 | *Heavy Hand* | *Flame Script* | *Lingering Salt* | 40 |
| 4 | Shoulder Rush | Flashfire | Brine Mend | 80 |
| 6 | Iron Skin | Ash Ward | The Drowned Captain | 150 |
| 8 | *Hold the Line* | *Far Burning* | *Brine Blood* | 220 |
| 10 | **Sunder** (new) | **Cinder Step** (new) | **Bitter Mark** (new) | 320 |
| 12 | *Spoils of War* | *Ashen Hide* | *Tithe of the Dead* | 450 |

*Italics* are passives. A visit every two levels, 1,260 gold in all: a reason to come back to town on the
supply run, as Mir's book shops were. The signature ability is known from level 1, so the opening plays
as today.

### Ranks by use (Mir's training)

- Each cast that hits a foe or takes effect earns **training points equal to the ability's base
  cooldown in seconds** (Salt Charm 2, Iron Skin 20, the Captain 45), so every ability needs about the
  same time in combat to rank up.
- **Rank 2**: 120 points and your level at least the lesson's + 2; the ability's main number +10%.
- **Rank 3**: 400 points and the lesson's level + 5 (an ability learned at 10 reaches it at 15); +20%,
  and its **second socket** opens.
- The main number is the damage, or the duration (Iron Skin, Ash Ward), or the heal (Brine Mend), or the
  reach (Cinder Step, 4/5/6 tiles), or the Captain's share.
- A rank-up is a banner and a sound, like a level. The Training panel shows each ability's points.

### Saves

On the first load after T121 every talent point comes back (a free reset, a banner says why) and every
lesson the hero's level allows is learned free, so no one loses an ability they had.

## 5. The classes

The class sheet changes in `data/classes.gd`: HP per level becomes the class's own (today 10 for all,
so the Sellsword's lead at level 1, 80 against 55, has shrunk to 13% by level 15).

| | Sellsword | Ashcaller | Saltbinder |
|---|---|---|---|
| HP at 1 / per level / at 15 | 80 / **12** / 248 | 55 / **7** / 153 | 68 / **9** / 194 |
| Mana at 1 / per level | 30 / 2 | 90 / 6 | 70 / 4 |
| Strike (basic attack) | 100% | 60% | 80% |
| Kill power (unchanged) | Fury | Cinders | Tithe |
| Lives by | standing in the pack, trading blows | never being reached | outlasting: rot, mend, the drowned |

Kill power is as T46 made it: five stacks, +10% a stack to the marked ability, the fifth spent on a
doubled cast; Cleave's (and Reaper's) is two strikes 0.5 s apart instead, each at the cast's own damage with
+30% crit (T141, owner: "two strikes in a fraction of a second with a higher crit rate"; one swing). Salt
Charm's stays doubled but is thrown in a spin: its target and every other live foe within 10 tiles of the hero
are each struck once at the doubled charm, no line of sight needed (T152, owner: "sends salt out to any mob
within 10 tiles"). Abilities are marked in the Training panel.
Cinder Step takes no mark (owner, Gate 17: it strikes nothing, so the fifth stack would be wasted).

### Sellsword — steel for hire

*Loop:* rush in, Cleave the pack, Iron Skin when it closes, Sunder whatever is left standing. His
strikes pay for his abilities (Heavy Hand), so he swings between casts.

| Ability | What it does (rank 1) | Cooldown | Mana |
|---|---|---|---|
| Cleave | 150% to the three foes in front (EFFECTS.md's rule); its power move swings twice, 0.5 s apart (owner, 2026-12-18: a second swing, the clip and the effect again, always, for show when the first killed them all), each +30% crit | 6 s | 8 |
| Shoulder Rush | Dash up to 4 tiles to a foe, 120% and a 1 s stun | 8 s | 6 |
| Iron Skin | Take half damage for 5 s | 20 s | 10 |
| **Sunder** (new) | A two-handed blow on one foe for 300%; a foe under 30% HP takes double | 10 s | 10 |

| Passive | What it does |
|---|---|
| Heavy Hand (2) | Each Strike that lands restores 1 mana; every 4th Strike lands for double and stokes a Fury stack (Fury on a boss, too) |
| Hold the Line (8) | 5% less damage taken for each foe within 1 tile, at most 25% |
| Spoils of War (12) | Each kill heals 4% of max HP |

| Tree | Row 1 (3 ranks) | Row 2: one of two | Row 3 (3 ranks) | Row 4 |
|---|---|---|---|---|
| **Blade** (Cleave) | Keen Edge: Cleave +10% a rank | **Wide Arc**: Cleave strikes every foe within 1 tile / **Deep Cut**: Cleave's hits bleed 40% of the hit over 4 s | Whirling Steel: Cleave's cooldown −0.3 s a rank | **Reaper**: the full turn, every foe within 2 tiles for 140%, 4.5 s cooldown |
| **Bulwark** (Iron Skin) | Toughened: Iron Skin +1 s a rank | **Unbroken**: Iron Skin heals 15% of max HP / **Thorned Skin**: while it is up, a biter takes half its bite back | Hold Fast: Hold the Line +2% a foe and +5% to its cap a rank | **Iron Call**: Iron Skin roars; every foe within 3 tiles turns on you and steps in, and Hold the Line counts each twice while it lasts |
| **Vanguard** (Rush, Sunder) | Rush Force: Shoulder Rush +20% a rank | **Battering Ram**: Rush strikes the foes beside its target too / **Long Charge**: Rush reaches 6 tiles and stuns 2 s | Headsman: Sunder's threshold +5% a rank (30% → 45%) | **Relentless**: Shoulder Rush makes Sunder ready; a Sunder kill makes Shoulder Rush ready |

### Ashcaller — fire from afar

*Loop:* Firebolt from as far as you can, Flashfire when they close, Cinder Step out, Ash Ward when caught.
Every spell crit pays half its mana back, so a hot streak feeds itself.

| Ability | What it does (rank 1) | Cooldown | Mana |
|---|---|---|---|
| Firebolt | 200% to a foe within 6 tiles | 4 s | 6 |
| Flashfire | A ring of fire, 150% to every foe within 2 tiles | 6 s | 12 |
| Ash Ward | For 10 s half of each hit is paid from mana, 2 mana a point | 20 s | 10 |
| **Cinder Step** (new) | Vanish in ash and step out up to 4 tiles away from the nearest foes; the floor you left smoulders 3 s (25% a second) | 15 s | 8 |

| Passive | What it does |
|---|---|
| Flame Script (2) | +10% crit chance with spells; a spell crit refunds half its mana |
| Far Burning (8) | +2% spell damage for each tile between you and the foe hit, at most +12% |
| Ashen Hide (12) | At 30% HP, Ash Ward raises itself, free (once every 60 s) |

| Tree | Row 1 (3 ranks) | Row 2: one of two | Row 3 (3 ranks) | Row 4 |
|---|---|---|---|---|
| **Ember** (Firebolt) | Kindling: Firebolt +15% a rank | **Wildfire**: the foes beside the target take half / **Searing Mark**: the target burns for 40% of the hit over 4 s | Quick Spark: Firebolt's cooldown −0.5 s a rank | **Leaping Flame**: Firebolt leaps on to two more foes within 3 tiles of its target for 50% |
| **Flame** (Flashfire) | Searing: Flashfire +20% a rank | **Wide Ring**: it reaches 3 tiles / **Burning Ground**: the ring's floor burns 4 s, 25% a second to foes on it | Spark Eye: +5% spell crit a rank | **Backdraft**: Flashfire throws the foes it hits a tile back and dazes them 0.8 s |
| **Ward** (Ash Ward, Cinder Step) | Dense Ash: Ash Ward pays 0.25 mana less a point a rank (2 → 1.25) | **Burning Ward**: while it is up, a biter takes 30% of a basic hit as fire / **Cinder Veil**: Cinder Step's cooldown −5 s, and it leaves Ash Ward up for 4 s | Deep Well: +15 max mana a rank | **Rekindle**: once every 90 s a blow that would kill you leaves you at 1 HP, casts Cinder Step and restores 30% mana |

### Saltbinder — charms, mending and the drowned

*Loop:* Bitter Mark the strongest, charm everything, let the rot and the crew do the rest, mend before
it matters. Their damage arrives late and lasts long (Lingering Salt), so they lean on stones the most.

| Ability | What it does (rank 1) | Cooldown | Mana |
|---|---|---|---|
| Salt Charm | 120% to a foe within 6 tiles. Its power move (Tithe) is thrown in a spin: doubled, at that foe and every other within 10 tiles, each once (T152) | 2 s | 5 |
| Brine Mend | Heal 25% of max HP over 5 s | 15 s | 12 |
| The Drowned Captain | As today (`crew.gd`): he strikes for 50% of your damage, a sailor every 4 s up to five at 35% of his; the sailors within 6 tiles of a foe you strike or cast at leap beside it, twice from 4 or more (T148, T156: fixed leaps of 3 tiles, a man's height high, one leap a 2 s), his roar turns foes within 3 tiles on him every 6 s; 40 s. While he is up the ring is his pool (T139b): a press, free, 10 s cooldown, sinks him where he stands and raises him beside you with the sailors that stood (their HP kept), roaring (foes within 3 tiles turn on him); his old tile stays open 3 s if it was within 12 tiles, and a second press sinks you there. He follows you through stairs and portals | 45 s | 20 |
| **Bitter Mark** (new) | Mark a foe within 6 tiles for 8 s: it takes 20% more from every source (you, the crew, your stones) and the salt eats it, 25% a second | 12 s | 10 |

| Passive | What it does |
|---|---|
| Lingering Salt (2) | Your damage over time (rot, bleed, poison, scorch, the mark's salt) lasts a quarter longer |
| Brine Blood (8) | +20% healing received (Brine Mend, potions, leech) |
| Tithe of the Dead (12) | A foe that dies under your damage over time or your mark gives back 3% HP and 3 mana |

| Tree | Row 1 (3 ranks) | Row 2: one of two | Row 3 (3 ranks) | Row 4 |
|---|---|---|---|---|
| **Charms** (Salt Charm) | Sharp Salt: Salt Charm +15% a rank | **Marsh Rot**: the charm rots its foe for 25% of the hit over 4 s / **Salt Shards**: the charm bursts, three foes beside the target take 60% | Quick Hand: its cooldown −0.15 s a rank | **Creeping Blight**: when a foe dies under your damage over time, what was left of it creeps on to the two nearest foes within 2 tiles |
| **Mending** (Brine Mend, Bitter Mark) | Deep Brine: Brine Mend heals +3% of max HP a rank | **Salt Circle**: take 40% less while it heals / **Quick Mend**: it heals over 3 s and its cooldown is 3 s shorter | Bitterness: Bitter Mark +5% a rank (20% → 35%) | **Blood Tithe**: 10% of all damage dealt to your marked foe heals you (yours and the crew's) |
| **Binding** (the Captain) | Crew's Might: the Captain and crew +10% a rank | **Long Binding**: the Captain stays until he falls / **Hard Crew**: the crew has half as much HP again and he roars every 4 s | Swift Tide: a sailor rises 1 s sooner a rank (4 s → 1 s) | one of two: **Grasping Deep** (as today) / **Press Gang**: a foe the crew kills (not an elite or boss) rises as a turned one, slow (twice its step, 1.3x its attack), at 30% of its HP draining over 12 s, striking for half its own damage; up to six, none past 6 tiles of the Captain, all crumbling when he sinks (T130; the one tree with a second fork) |

## 6. Stones

### The six

Each in three grades, **rough**, **cut** and **polished**. Names are old folk names for stones: no
game's gems.

| Stone | Status | Rough / cut / polished | Notes |
|---|---|---|---|
| **Toadstone** | Poison | 25 / 35 / 50% of each hit as poison over 5 s | Doses stack, at most 5 on a foe; best on bosses, wasted on foes that die fast |
| **Coal Garnet** | Scorch | 20 / 30 / 40% of each hit over 3 s | A scorched foe that dies bursts: the two beside it take what was left of the scorch. Pack clearing |
| **Rime Pearl** | Chill, freeze | A foe's steps and bites 30 / 40 / 50% slower for 3 s; chilled three times within 3 s, it freezes for 1.0 / 1.5 / 2.0 s | Defence by control; bosses never freeze and their chill is halved |
| **Thunder Egg** | Shock | 20 / 30 / 40% chance a hit arcs 60% of itself to another foe within 2 tiles | Spreads single-target abilities a little |
| **Bloodstone** | Leech | 9 / 14 / 18% of the damage dealt heals you | Section 7's cap |
| **Hagstone** | Ward | Casting raises a barrier of 5 / 8 / 12% of max HP for 5 s, at most once every 6 s | The only stone a self-buff (Iron Skin, Ash Ward, Brine Mend, Cinder Step) takes |

### Rules

- **Sockets:** one in every ability at ranks 1 and 2, two at rank 3; one on the **Strike** (the basic
  attack) from level 1. Nine at the cap.
- **One of a kind** an ability: two Toadstones in one ring do not stack.
- **A stone rides the ability's hits.** In an area ability (Cleave, Flashfire, Reaper) it rides every
  foe hit: that is an area build's reward, and why leech has a cap. In the Drowned Captain it rides every
  blow of the Captain and his crew. In Bitter Mark it rides the salt, once a second.
- **Set and unset freely**, out of combat, in the talent panel's top row of rings (tap a setting, pick a stone from the
  bag). A stone out of its ring goes back to the bag. Stones are items (`slot: "stone"`), so they drop,
  stack in the bag, sell to Odric (40 / 120 / 300 gold) and are saved as items are.
- **Kill power** doubles a stone's rider on the empowered cast with the rest of it; Cleave's power move (T141)
  carries each stone once a strike, so twice, not doubled.

### Monsters' resistances

A monster kind may resist (`"resist"` in `data/monster_types.gd`). The first table:

| Kinds | Poison, bleed | Scorch | Chill |
|---|---|---|---|
| The dead: Restless Bones, the Drowned, Barrow Bones | immune | — | — |
| Fire beasts: Ember Cubs, Ashen Foxes, Old Ember | — | half | lasts half as long again |
| Bosses: Old Ember, Vael | — | — | never freeze, chill halved |

So the Warrens (foxes and Old Ember) favour poison and frost, the Hollow Deep's barrows scorch and
shock: a reason to carry more than one set and swap at a dungeon's mouth.

### Where they come from

| Source | Stones |
|---|---|
| Saltmere's wilds, level 3 kinds and up | rough, 1.5% a kill |
| The Warrens' floors | rough 3%, cut 1% a kill; Old Ember one cut, always |
| The Hollow Deep's floors | cut 3%, polished 0.5% a kill; Vael one polished, always |
| Elites | their extra roll may be a stone, one grade up |
| Quests | Hale's "Into the Warrens": a rough Bloodstone (every hero gets leech early); Tolvar's "Cold Lights": a rough Rime Pearl |

About 15–25 stones in a run to both bosses. Odric buys them and never sells them.

### How they look

On the monster: poison a sickly yellow-green pulse and drips; scorch embers and a charred tint; chill a
pale blue tint and slowed animation; frozen a rime shell (Iron Skin's stone ghost, `fx.gd`
`stone_ghost`, with ice in place of stone); shock a violet arc (`fx_bolt`); bleed dark drops. On the
hero: leech red motes drawn to him; Hagstone's barrier a holed-stone sigil above the head (EFFECTS.md
5b). On the HUD: each ring shows its stones as small cabochons in gold claws on its rim. T124 uses tints
and today's strips (`sketch`); T127 renders them.

## 7. Healing from damage, without a tree

| Route | Who | How much |
|---|---|---|
| A Bloodstone in any ability or the Strike | Every class, from the Warrens' first quest | 6–12% of that ability's damage |
| Den Mother's Fang (Old Ember's drop) gains leech | Every class | 4% of the Strike's damage |
| Spoils of War | Sellsword's passive (12) | 4% of max HP a kill |
| Blood Tithe | Saltbinder's Mending capstone | 10% of damage to the marked foe |

**The cap:** all leech together (Bloodstones and the Fang) heals at most **3% of max HP a second**
(about 6–7 HP a second at 15), so filling every socket with Bloodstones buys sustain, not immortality,
and costs every status those sockets could hold. Blood Tithe and Spoils of War are outside the cap: they
are what a build paid points or a lesson for. In the model every build carrying a Bloodstone reaches the
cap in a pack fight, but the Duellist (1.5%) and the Drowned Lord (0.7%), whose stones sit in single blows.

## 8. The nine builds

Each build fills one tree (8 points) and most of another (6). Each leads its class in one thing and is
weakest in another. Others are possible (two trees to row 3, a different fork, other stones): these are
the ones `balance.py` weighs and the Dev menu loads.

| Build | Trees | Stones | How it plays | Strong | Weak |
|---|---|---|---|---|---|
| **Reaper** | Blade (Wide Arc, Reaper) + Bulwark (Unbroken) | Cleave: polished Coal Garnet, polished Bloodstone; Strike: cut Bloodstone | Wade in and turn; scorched foes burst into the next | Packs (melee's fastest) | Bosses |
| **Anvil** | Bulwark (Thorned Skin, Iron Call) + Blade (Wide Arc) | Iron Skin: polished Hagstone; Cleave: polished Rime Pearl, cut Bloodstone; Strike: cut Bloodstone | Iron Call pulls the pack in, Iron Skin and Hold the Line soak it, frost slows every bite | Toughest in the game | Slowest kills |
| **Duellist** | Vanguard (Long Charge, Relentless) + Blade (Deep Cut) | Sunder: polished Toadstone, cut Bloodstone; Strike: cut Toadstone | Rush, Sunder, Rush again; finishes elites and bosses | Bosses | Packs, toughness |
| **Sniper** | Ember (Searing Mark, Leaping Flame) + Ward (Cinder Veil) | Firebolt: polished Toadstone, cut Thunder Egg; Flashfire: cut Bloodstone | Burn from 6 tiles, step away, burn again | Bosses, from range | Caught in a pack |
| **Pyre** | Flame (Burning Ground, Backdraft) + Ember (Wildfire) | Flashfire: polished Coal Garnet, polished Bloodstone; Firebolt: cut Thunder Egg | Stand in the middle and set it alight; Backdraft keeps them off | Packs (the game's fastest) | Bosses, toughness |
| **Battle-mage** | Ward (Burning Ward, Rekindle) + Flame (Wide Ring) | Flashfire: polished Bloodstone, cut Rime Pearl; Ash Ward: cut Hagstone; Firebolt: cut Coal Garnet | Ash Ward always up, mana as a second life, dies once in 90 s and walks away | Toughest Ashcaller | Damage; long fights drain it |
| **Blight** | Charms (Marsh Rot, Creeping Blight) + Mending (Quick Mend) | Salt Charm: polished Toadstone, cut Coal Garnet | Charm everything, kite, watch the rot creep from the dead to the living | Packs, safely; strong on bosses too | Nothing until the rot lands; no leech |
| **Tidewarden** | Mending (Salt Circle, Blood Tithe) + Charms (Salt Shards) | Salt Charm: polished Bloodstone, cut Rime Pearl; Brine Mend: cut Hagstone | Mark, drain, mend; never in danger | Toughest Saltbinder | Slowest Saltbinder |
| **Drowned Lord** | Binding (Long Binding, Grasping Deep) + Mending (Salt Circle) | The Captain: polished Rime Pearl, cut Coal Garnet; Salt Charm: cut Bloodstone | The crew holds the line, frozen; you mark and charm from behind | Bosses (the game's fastest) | Ramp-up after he falls |

## 9. Balance

### The method

- **One unit:** H, one basic hit (`hero_roll(1.0)` before the class's Strike share; about 28 damage at
  15 with the Fang and the Cinder Ring). Every ability, talent and stone is a share of H, so gear and
  levels move all classes alike.
- **Three axes**, as `tools/balance.py` measures them at level 15: **boss** (seconds to kill one foe of
  200 H), **pack** (seconds to clear six foes of 12 H standing round you), **toughness** (effective
  health over 30 s with four foes biting: damage taken, healing and bites prevented).
- **Fair** means: each build leads its class on the axis it is for, and every build's **power** (the
  geometric mean of its three axes, each against the nine builds' geometric mean) lies within **±15%**.
  So a class can be fragile only if it kills faster, and a build can be slow only if it is hard to kill.

### Today's model (`python3 tools/balance.py --md`)

| Build | Class | For | Boss s | Pack s | Toughness | Leech %HP/s | Power |  |
|---|---|---|---|---|---|---|---|---|
| Reaper | sellsword | pack | 67.2 | 10.4 | 1.23 | 3.0 | 1.14 | fair |
| Anvil | sellsword | tough | 81.9 | 18.3 | 1.74 | 3.0 | 0.99 | fair |
| Duellist | sellsword | boss | 52.6 | 18.3 | 0.89 | 2.3 | 0.92 | fair |
| Sniper | ashcaller | boss | 53.4 | 11.8 | 0.78 | 3.0 | 1.02 | fair |
| Pyre | ashcaller | pack | 66.1 | 6.6 | 0.72 | 3.0 | 1.12 | fair |
| Battle-mage | ashcaller | tough | 89.3 | 13.3 | 0.95 | 3.0 | 0.88 | fair |
| Blight | saltbinder | pack | 50.1 | 10.4 | 0.73 | 0.0 | 1.06 | fair |
| Tidewarden | saltbinder | tough | 79.9 | 22.6 | 1.34 | 3.0 | 0.86 | fair |
| Drowned Lord | saltbinder | boss | 43.2 | 16.9 | 1.02 | 1.1 | 1.06 | fair |

The model does not weigh the Captain's pool (T139b: him brought to you, your jump back to where he stood) or the sailors' leaps (T148): movement is not modelled.

Stones matter without deciding everything: without them the attacking builds' fights run 10–40% longer,
except the Blight's pack clear, which takes twice as long (Creeping Blight carries the stones' poison and
scorch from the dead to the living, and Lingering Salt lengthens both): the Blight is the build that most
needs its stones, so they must drop reliably. The defensive builds' stones (frost, wards) count in
toughness instead.

### What moved from today's numbers, and why

| Today | New | Why |
|---|---|---|
| Talent row 1 buys the tree's ability | Lessons from the trainer | Owner, point 3 |
| Stat talents (Keen Edge +2 damage, Toughness, Second Wind, Iron Lungs, Clear Mind, Still Water, Killing Eye) | Gone; every talent changes an ability | Owner, point 4; raw stats stay with levels and gear |
| HP +10 a level for every class | +12 / +7 / +9 | The classes' gap in health was gone by level 15 |
| Cleave: all within 1 tile; Reaper 200%, 4 s, within 1 | Three in front; Reaper 140%, 4.5 s, within 2 | EFFECTS.md's shapes; at 2.5 s with Whirling Steel, a Reaper on six foes out-cleared the Pyre, the build made for it |
| Flashfire 130%, 8 s | 150%, 6 s | The Pyre has to lead pack clearing, the Ashcaller's whole reason to be fragile |
| Salt Charm 160%; Sharp Salt +20%; Quick Hand −0.3 s; Marsh Rot 60% | 120%; +15%; −0.15 s; 25% | Today's charm, 2.6 H every 1.1 s, out-damages the Sellsword's Strike for little mana; with stones and Lingering Salt on top, the model's first run put the Blight at 1.9 power |
| Brine Mend 35% over 5 s, every 12 s | 25%, every 15 s; Salt Circle 30% → 40% | 3% of max HP a second for one button was more sustain than the leech cap |
| The Captain 60%, sailors 40%, Crew's Might +25% a rank | 50%, 35%, +10% | The crew is single-target damage that also tanks; with Bitter Mark it killed the boss a quarter faster than any other build |
| Unbroken 20% heal | 15% | The Reaper's toughness |

### What the model does not see

- **Movement.** Kiting is real skill, so the Sniper and the Blight get only a small allowance (15% fewer
  bites) and Cinder Step two free seconds a cast. Gate 14's play decides whether the Ashcaller is too
  fragile in fact.
- **Monsters' own numbers.** Today's monsters die in 2–3 hits at 15 (Barrow Bones 70 HP against H ≈ 28);
  the dungeon floors' kinds (Later, at Gate 14) set the absolute pace. The model only weighs builds
  against each other.
- **Level 8.** Halfway, a build has one tree to row 3 and its stones are rough. T125's test fights each
  build at 8 as well.
- **A power move in the pack.** The model's pack only ever sees a power move on its last foe: the fifth
  stack comes with the fifth kill. Weighed with five stacks carried into the pack (as `POWER_HOLD` lets a
  hero walk from one pack to the next), the Blight's pack goes 8.1 → 3.5 s with Salt Charm's spin (T152),
  against the Reaper's 3.8 and the Pyre's 0.6 in that weighing, whose power moves already strike the whole
  pack (5.6 s if only the target were doubled).

### Keeping it fair after this

1. `tools/balance.py` holds the numbers. A card that changes an ability, talent or stone changes it there
   first and its table goes in the Log row; an OUT is fixed in the same card or written down as a
   Parking lot line.
2. `tools/tests/builds.gd` (T125) fights the nine builds in the game with a bot, in a gym, against a pack
   and a boss at levels 8 and 15, and prints the same table from real fights. It fails only if a build
   dies or a fight takes three times the median; drift from the model is a Parking lot line.
3. The owner tries builds from the phone: **Dev menu → Hero → Build** loads any of the nine at level 8 or
   15 (lessons, ranks, talents and stones); numbers are tweaks ("Tweaks" in `plan/sessions.md`).

## 10. What it costs to build (PLAN.md T121–T127, after Gate 14; then Gate 15)

| Card | What | Art |
|---|---|---|
| T121 Trainers and lessons | The trainers, the Training panel, lessons, passives, ranks by use, save migration; the trees lose their ability rows | None (recoloured figures) |
| T122 The three new abilities | Sunder, Cinder Step, Bitter Mark in code, drawn with today's strips | None new |
| T123 The talent trees | Section 5's trees and forks, the new numbers, the class sheet | None |
| T124 Stones | Items, sockets, the six riders, resistances, drops and quest rewards, the talent panel's settings, the HUD's cabochons | Six stone icons (rendered), status tints |
| T125 Builds | The Dev menu's nine builds, `builds.gd`, `balance.py` against the game | None |
| T126 The new abilities' effects | The three abilities, the new forks and capstones, rendered (`render_fx.py`) | Yes |
| T127 Statuses and the new icons | The six statuses rendered; icons for the three new abilities and the nine passives (T120 makes today's nine) | Yes |

Reused, not redrawn: Iron Call's roar is Battering Ram's dust ring; Cinder Step is the ash strands and
dust; Bitter Mark is the Tithe glyph; Leaping Flame and Searing Mark are today's fireball and torches;
the frozen shell is Iron Skin's stone ghost. Sunder plays today's Attack clip until a two-handed overhead
clip is rendered with Reaper's (EFFECTS.md section 7).

## 11. Open, for a gate

- Cutting three stones into one of the next grade (a jeweller in town), and stones set into gear: v0.2.
- The class chosen at the first meeting (STORY.md): the trainers would be where a Wayfarer goes after it.
- A trainer's own render, and a line or two of story each (STORY.md's voice).
- Monster statuses on the hero (a poisoning bite) and potions or salts that cure them: v0.2.
