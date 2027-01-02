---
paths:
  - "party.gd"
  - "party_fight.gd"
  - "run_back.gd"
  - "party_ui.gd"
  - "data/party.gd"
  - "tools/tests/party.gd"
  - "tools/tests/party_film.gd"
---

# The party from the Tarred Gull (T201), what each does in a fight (T202), death and the run back (T204)

Three of Marta's regulars wait inside a dungeon and fight beside the hero. The plan: `plan/cards/group_party.md`.

- `main.party` (`party.gd`): who comes, what they wear, whom they strike, how hard, how they fall. Rows and words: `data/party.gd`. Marta's window:
  `party_ui.gd` (`main.party_with`; she is tapped from 3 tiles, `"reach"` in `NPC_TYPES`, for her guests shut the way to the bar). The word given: `inv.party` {"to", "done", "levels"}.
- Each is an NPC of the kind `"mate"` in the crew's list. `npcs.gd` `update_thrall` walks them and `crew_blow` strikes for them; monsters hit them through `crew.aim_for` and `crew.bite`.
  **`Crew.KINDS` is everyone who fights beside him, `Crew.HIS` only the Captain's own** (`is_his`): his clocks, his end and his talents touch `HIS` only.
- **Their levels** (owner, 2026-12-28: "+/- 2 of our own with a rare chance that one of them is +10"; `party.level_of(id)`): thrown once, when Marta's window opens or the word is given (`meet`), kept in `inv.party["levels"]` as the distance from his, until
  they have gone home. One party in ten (`CARRY_ODDS`) has one of them 10 above: gold in her window, her words and the greeting say so. Health, blow and kit go by it. At his level 6 a Sellsword 10 above has 75% more health and hits 67% harder, at 3 both
  more than double, at 12 about half as much again. A party with no `"levels"` (an older save, most tests) stands at his own. Dev -> Hero -> "Party: one 10 above" throws one. T203 should weigh the dungeons with all three at his own level, or luck decides its table.
- `load_map` calls `party.leave()` before and `party.arrive()` after. From outside the dungeon (or Continue on a lower floor) they are all there and whole; from floor to floor those who stand come beside him, hurt as they were.
- Their Run and Idle sheets load a few a frame after the floor stands (`due`, `LOAD_US`); `sheets` holds them from floor to floor. Attack, Hit and Death load a facing at a time as they are
  shown (the blow already as one nears his foe, `_warm`) and go after `BRIEF` 5 s (`_let_go`): all five clips in every facing were 40 MB. `Cast` (T202) loads and goes as Attack does.
- They go for his foe if it is awake or he stands beside it, else the nearest awake within `FIGHT_RANGE`; more than `BREAK_OFF` tiles from him they leave the fight and run (`n["runs"]`).
- `way()` asks for a path to the target's own tile (the nearest free tile beside it may lie behind a wall). Somebody standing in a one-wide passage makes the way round 80 to 139 steps, or none: then one goes up to them and
  does not set out on the long way. Right behind one of his own he waits, up to 1 s (`WAIT`, `WAITS`): for one who walks before more than a step aside (`ASIDE`), for one who fights before a long one.
- Over 10 tiles off (`SEEN`: at the edge of the screen or past it) they make up the way at `UNSEEN`, 2.4 times his pace.
- Their bars, under his own: `hud.party_box`, drawn in one go (`_draw_party`); the quest line moves below them. Small, thin and dim on purpose (the Lookout).
- **Who is the hero?** (the Lookout) With one of them within 4 tiles he wears the pale rim he has at Vael, faint, and whole when one of them or a foe stands over him (`painter.gd` `CROWD`, `in_the_crowd`); they
  are drawn a step darker (`"tint"` of `mate`). A damage number stands beside the last one, not on it (`main.add_floater`).
- Where the card was silent: they mend out of a fight as he does; their gear stops at blue; no names over their heads.

## What each does in a fight (T202, 2026-12-28)

`game.party.fight` (`party_fight.gd`): the short path beside `main.use_ability`. Who does what, the waits, the distances and how late they see a mark: `data/party.gd` (`DOES`, `WAIT`, `OFF`, `SHOUT`, `MEND`, `BURN`, `GUARD`, `WARD`, `CREW`, `SEES`, `LATE`); their
words: `Chatter.PARTY` (each fits one chat row: `words()` in the test measures them).

- Each has an `abilities.gd` of their own (`m["does"]`, with a `talents.gd` that has no ranks): it says whom an ability hits and keeps the waits; the harm is a roll of their own Strike times its number. No mana, ranks, stones or kill power.
  No level gate either: what is in `DOES` they can do at any level. Who does what since 2027-01-01 (owner: "use more of their abilities. Skeletons and healing for soltbinder and AoE attacks for the mage. Also the mobility moves"):
  - **Sellswords**: Iron Skin (three foes on him, or one and under half his health: half damage), Shoulder Rush (a foe 2 to 4 tiles off; it stuns, but no boss: two of them would hold one), Sunder, Cleave; the first also shouts (4 tiles, 5 s, every 12).
  - **Ashcaller**: Firebolt with the talent Wildfire (half to the foes beside its target: `TALENTS`, the only talent any of them has), Flashfire with two foes beside him, and for three he **walks in** among them (`_goes_in`, `n["in"]`); out again by Cinder Step
    (also off a boss's mark; the floor he left smoulders), Ash Ward (half damage; he has no mana to pay with).
  - **Saltbinder**: Brine Mend's quarter in 5 s for the hero under 70%, else the worst hurt; Bitter Mark on a foe worth it; Salt Charm; and **her own Drowned Captain** with three sailors at the most (the hero's: five), for two foes or a boss.
  - **Whose Captain he is**: `crew.whose`, "" the hero, else the mate's id. Never both, for she comes with no Saltbinder hero (`COME`). Hers strike with her blow (`her_blow`), wake nobody (`prey()`), outlive the hero while she stands (`lord()`), sink with
    her and do not follow down a stair. New crew code asks `whose` first.
  - Nobody of the three mends by himself while a foe is after him (`party.tick`): the Ashcaller, last alive, kept away from Vael for five minutes and was whole again each time.
  - **Once the hero is down nobody steps back** (`_step_back`, `_cinder_step`; off a boss's marks they still go): the two who keep off wore a boss down for up to five minutes, and a Sellsword who only stood there won 17 fights of 40.
  - The Swordmaster 4, the Lookout 4, both REVISE, one look each (2027-01-01). Mended after: the Ashcaller's Flashfire dimmed again (`fx.gd` `FAINT_FIRE`). The rest is three cards: the hero in
    the thick of it T216, the Sellsword's own clips T217, marks and effects that get lost T218.
- `npcs.gd` `update_thrall` asks `fight.act(n, foe)` each time one stands on his tile: "Cast" or "Attack" (begun), "go" (a better place), "" (his Strike or his walk). **An ability must be thought of before each plain blow**, or the next Strike is always first;
  what gets the Ashcaller out (`AT_ONCE`) before his step back, or he only ever walks.
- The ranged two keep `OFF` 4 to 6 tiles from any foe awake, step back up to 3 tiles at most every `BACK` 2.2 s, never past `TETHER` 6 tiles from the hero; hemmed in they strike back. They take a foe in reach before the hero's further one: without that they paced.
- **Whom a foe goes for** (`crew.aim_for`): whoever shouted last (`taunt_t`, `taunt_by`; the hero's Iron Call `called_t`), else the nearest of the four, with `STICKS` 0.7 tiles for the one it is on; what it has begun to strike at it strikes at. The
  Captain's crew stand as before: only beside it with the hero out of reach.
- **A boss's marks** strike the hero and whoever of the three stands there, and throw them (`crew.struck` `hard`); embers fall on one of the four, each as likely, and a boss goes on casting over a dead hero. Each of the three sees a mark after 0.35 to 0.8 s, one time in six
  after 1.25 to 1.5 (too late: of 72 in a slam 66 got off). The Captain and his sailors are struck too since T203 (`resolve_cast`): unhurt, he drew the boss's bites and a Saltbinder alone won every other fight.
- **Fainter than his**: `fx.by = n` puts what is made next into layers of `FAINT` 0.6 (added light `FAINT_GLOW` 0.42, for it piles up past white); set it back to null, and set it again inside a `later`. Their numbers on one foe add up into one small grey one; no banners.
- One line in 10 s, in the chat alone (over a head it ran across the fight).
- In a fight he wears more of the rim (`CROWD["fight"]`).
- **Films**: `FILMS=pack|ember|vael tools/tests/party_film.gd` plays a whole fight with a plain bot as the hero (15 screens a second, `<id>.json` says what began when), `tools/party_strips.py` cuts strips from it. Old Ember with the four (34 s; the film gives her 2600 health so that all is seen, so her bar stands still and she does not die): `tools/mockups/t202_ember.mp4`; the busiest moment: `t202_pack.jpg`.
- **The Swordmaster**: 5, then 6, REVISE, after its one send-back. Mended: the mend's number comes with its light, the shout is a clean ring that foes start at, a slam throws whoever it strikes. Left: the bosses' slam and embers have no effect
  of their own (older than the party), the shout has no body of its own (the one `Cast` clip), Flashfire hides those it strikes. **The Lookout**: 4, then 5, REVISE: the hero is found on all three screens; left: the three are near-black on a dark floor
  (`"tint"` of `mate`), numbers pile up over a boss, the rim is thin. After its last look the pillar was dimmed and the grey numbers made to stay solid, then go: not judged again.

## Death, and the run back (T204, 2026-12-28)

`game.run_back` (`run_back.gd`) decides what a death does; `party.gd` keeps the bodies and the rows, `data/party.gd` the words and numbers.

- **The hero** wakes at Saltmere's marker `chapel`, (88, 248), before the altar of the salt chapel (T205; a map's `"places"`: named tiles with nothing drawn on them), from any death, with a line of the salt priest's (`Chatter.PRIEST`).
- **One of the three**: a row's `"back"` is `""` standing, `"lies"` (the body, `BODY` 4 s), `"road"` (chapel to mouth), `"floors"` (coming down), `"waits"` (at the first stair). The road is `ROAD` tiles at the hero's pace; `party.gd` (the test)
  walks the map again and fails if it is a tenth out: then put its number in `data/party.gd`.
- **The way down** is looked at once, at the mouth: `shut()` is any living foe within `BESIDE` 4 of the way from stair to stair, by `floor_memory` (dead foes are back after 180 s: the longer ago he cleared the upper floors, the likelier they wait). A floor he has not
  walked since the game started counts as full.
- **The hero dies and some stand**: they fight on (`crew.aim_for` turns the foes on them), he watches, `hud.wake_button` takes him to the chapel. **All four dead is a wipe**: every floor of the dungeon
  forgotten (so full, the boss whole), all run, and the rite, `RITE` 10 gold a level or what he has. It takes no experience (owner, 2026-12-28: "No, no cost").
- A chat row holds **one line** (`chat_ui.ROW` 580 px, about 55 letters with the name) and drops the rest: `words()` in the test measures every line of the run and the priest's. Measure a new one there.
- **Where the card was silent**: once those standing have won he wakes by himself 3 s later, and they bring him what lies within 14 tiles (loot is lost with the map). Whoever lies or runs counts as dead for a wipe, whoever waits or is coming down stands. One
  on the road when he leaves the dungeon runs on; that is not saved, so a closed game puts them at the first stair. The bar's seconds count the way down only while it looks clear. They come into sight 12 tiles off, on the way from the stair. A wipe brings back
  neither a boss he had already killed nor what was in the chests.
- **The Lookout** (one screen, `SCENES=party_back` in `screen_shots.gd`): 6, REVISE, then 7, PASS: a bare "33 s" read as a cooldown, so it is "back in 33 s" in gold, and the chat's rows stand inside its frame. For another card: a faint dark track under
  the bars, so that a hurt one can be told from a short line.

## Dungeons made for four (T203, 2026-12-28)

- **Where the numbers are:** the bosses' in their rows of `data/monster_types.gd` (`hp`, `dmg`, `slam`, `embers`, `xp`); every other foe's on a dungeon's map is its kind's times `FOR_FOUR[map]` (`monsters.gd` `grown`), so the province's foxes and
  Bones stay as they were. Experience goes by the kind's row, never by the grown health: a boss needs its `xp` written down.
- **Weighing them:** `python3 tools/boss_table.py [bosses] [white] [floors] [stairs] [alone] [--fights 20]` (20 fights a cell: a quarter of an hour for the bosses, the same again for the rest; 6 fights show a trend). It runs
  `tools/boss_try.gd` (one case; `TUNE=hp:1.2,dmg:0.9,...` tries numbers without writing them) with the bot in `tools/fight_bot.gd`. The tables, before and after: `plan/cards/T203.md`. `tools/tests/party_fight.gd` is the short watch over them.
- **What was learned:** a wide roll (24 to 60 a bite) makes a fight luck, a narrow one (39 to 52) makes it gear and play. White and blue gear are nearly the same thing in the numbers (`data/items.gd`: 1 more damage, 10 more health), so no
  boss can tell them apart as the target asks; orange it can. Builds differ more than classes do: of the nine, the Anvil and the Reaper win most with a party, the Battle-mage least.
- **Packs were not made bigger:** a floor has some forty packs of 1 to 5 and 8 to 12 at the stair down, which is the floor's hard fight; health and blows were enough.
- **Weighed again 2027-01-01**, the three with all their abilities: on the old numbers a party in blue won 69 of 72, so the bosses have about 10% more health and 5% more in each blow. Won since, played well: blue, Old Ember 28 of 42, Vael 25 of 42, 55 to 100 s;
  orange 44 of 48; white 28 of 48; alone in blue 0 of 48. Standing still with a Sellsword: white 0 of 20, blue 2 of 20. The crowds at the stairs of `warrens_3`, `hollow_2` and `hollow_3`: 68 of 72.
- One who goes in alone reads `Data.ALONE` once a dungeon, at the first stair (`party.gd` `arrive`; `inv.told`, saved).

## Measured (2026-12-28, `perf_render.gd`'s three `party` areas: 8 s of a fight with eight awake, the most of it, 1280x720)

The fight goes differently each time, so both runs are here: this session's, then CI run 757's.

| | draw calls (limit 400) | before | texture memory, Godot's count (limit 100 MB) | before |
|---|---|---|---|---|
| the three, in the Warrens | 241, 202 | 397 | 74, 67 MB | 107 |
| and the Captain with five sailors | 287, 296 | 487 | 84, 89 MB | 116 |
| all of them at Vael | 252, 280 | 395 | 65, 88 MB | 117 |

- Godot's count is a third too high for every picture without mipmaps (`tests.md`), so on a 2400x1080 phone (+21 MB of screen) the worst, 89 MB, is about 94 and not the ~110 `budget.py` prints as OVER: just under the card's 95. What grows in a longer
  fight is no longer the party's: the foes', the crew's and the hero's own blows stay 30 s (`SHEET_KEEP`); that is the next thing to shorten.
- **Vael's flood and the Grasping Deep** (2027-01-01): with a Saltbinder hero the worst fight went to 441 to 500 draw calls, by luck (CI runs 825 and 828 red, 823 and 827 not): the talent's hands, drips and mist round 17 foes were 175 to 214 of them, for their
  pieces alternated between pictures. `fx.hands` draws each kind together (four calls a foe, not nine) round the nearest `crew.HANDS` 8: 358 to 376 in seven runs since. An effect of several pieces in `game.actors`: one node, like pieces one after another. The HUD is 87 calls of every screen: the next thing to make smaller.
- The draw calls were the walls', not theirs: a fight alone in the Warrens was 335, the Captain's crew alone 457. The dungeons' walls are now one picture (`dungeons.md`, `tools/pack_dwalls.py`).
- **Left behind** (mended 2026-12-27 and 2027-01-01): `party.gd` `walked` runs the hero to every stair without a stop: nobody may be over 10 tiles behind for 60 frames (3 s) while he is free to run, nor for 160 in all. Foes that run
  after the hero shut the narrow ways behind him (T203's crowds at the stairs of `warrens_3`, `hollow_2` and `hollow_3`); a companion cuts through and catches up, and the time a foe beside him holds him (`held`) counts to the 160 alone:
  counted to the 60 it failed a walk in four over `warrens_3` by luck (CI runs 834 and 835). His Strike landed, he no longer stands out the swing when the hero is over `BREAK_OFF` tiles off (`party.left`, `npcs.update_thrall`), and strikes no sooner for it.
  46 walks: 43 frames free at the most, 56 in all; with `HURRY`, `RUNS` and `UNSEEN` at 1 it fails every walk of `warrens_3` (389 to 679). If it goes over, look first at the frames free to run: those are his own feet.
  - **No way at all** (owner, 2027-01-02): past `LOST` 11 (so at 12 tiles, it was 15) he steps out beside the hero. 39 walks of `warrens_3` before and after: 48 frames free to run at the most, then 28; 9 such steps, then 21, none from a tile a 2400x1080 phone shows.
  - **Still over now and then, in the Hollow** (1 walk in 50, before and after): there the way is free and he is only slow. `npcs.update_npcs` drops what is left of a frame each time one reaches a tile, as the hero's step did before `step_over` (`main.gd`), so at 20 frames a second
    `UNSEEN` 2.4 is about 2. Carried over, in a trial that is not in the game: 36 walks, 26 frames at the most.
- **The Lookout:** 4/10, then 6/10 after one send-back: the hero is found at a glance in all four screens. What holds it under 7: how dark the dungeons are (not the party's), numbers and bars piled up in a fight of nine, the greeting's
  line across the hero's head, the rim a hairline over a dark ally.
