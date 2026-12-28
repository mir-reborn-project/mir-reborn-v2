---
paths:
  - "party.gd"
  - "run_back.gd"
  - "party_ui.gd"
  - "data/party.gd"
  - "tools/tests/party.gd"
---

# The party from the Tarred Gull (T201), death and the run back (T204)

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
  shown (the blow already as one nears his foe, `_warm`) and go after `BRIEF` 5 s (`_let_go`): all five clips in every facing were 40 MB. No `Cast` (T202: add it to `_let_go`'s list).
- They go for his foe if it is awake or he stands beside it, else the nearest awake within `FIGHT_RANGE`; more than `BREAK_OFF` tiles from him they leave the fight and run (`n["runs"]`).
- `way()` asks for a path to the target's own tile (the nearest free tile beside it may lie behind a wall). Somebody standing in a one-wide passage makes the way round 80 to 139 steps, or none: then one goes up to them and
  does not set out on the long way. Right behind one of his own he waits, up to 1 s (`WAIT`, `WAITS`): for one who walks before more than a step aside (`ASIDE`), for one who fights before a long one.
- Over 10 tiles off (`SEEN`: at the edge of the screen or past it) they make up the way at `UNSEEN`, 2.4 times his pace.
- Their bars, under his own: `hud.party_box`, drawn in one go (`_draw_party`); the quest line moves below them. Small, thin and dim on purpose (the Lookout).
- **Who is the hero?** (the Lookout) With one of them within 4 tiles he wears the pale rim he has at Vael, faint, and whole when one of them or a foe stands over him (`painter.gd` `CROWD`, `in_the_crowd`); they
  are drawn a step darker (`"tint"` of `mate`). A damage number stands beside the last one, not on it (`main.add_floater`).
- Where the card was silent: they mend out of a fight as he does; their gear stops at blue; no names over their heads; the bosses' slams still hit only the hero (T202).

## Death, and the run back (T204, 2026-12-28)

`game.run_back` (`run_back.gd`) decides what a death does; `party.gd` keeps the bodies and the rows, `data/party.gd` the words and numbers.

- **The hero** wakes at Saltmere's marker `chapel`, (88, 242) (a map's `"places"`: named tiles with nothing drawn on them; T205 builds the chapel round it), from any death, with a line of the salt priest's (`Chatter.PRIEST`).
- **One of the three**: a row's `"back"` is `""` standing, `"lies"` (the body, `BODY` 4 s), `"road"` (chapel to mouth), `"floors"` (coming down), `"waits"` (at the first stair). The road is `ROAD` tiles at the hero's pace; `party.gd` (the test)
  walks the map again and fails if it is a tenth out: then put its number in `data/party.gd`.
- **The way down** is looked at once, at the mouth: `shut()` is any living foe within `BESIDE` 4 of the way from stair to stair, by `floor_memory` (dead foes are back after 180 s: the longer ago he cleared the upper floors, the likelier they wait). A floor he has not
  walked since the game started counts as full.
- **The hero dies and some stand**: they fight on (`crew.aim_for` turns the foes on them; a boss starts no new cast over a dead man), he watches, `hud.wake_button` takes him to the chapel. **All four dead is a wipe**: every floor of the dungeon
  forgotten (so full, the boss whole), all run, and the rite, `RITE` 10 gold a level or what he has. It takes no experience (owner, 2026-12-28: "No, no cost").
- A chat row holds **one line** (`chat_ui.ROW` 580 px, about 55 letters with the name) and drops the rest: `words()` in the test measures every line of the run and the priest's. Measure a new one there.
- **Where the card was silent**: once those standing have won he wakes by himself 3 s later, and they bring him what lies within 14 tiles (loot is lost with the map). Whoever lies or runs counts as dead for a wipe, whoever waits or is coming down stands. One
  on the road when he leaves the dungeon runs on; that is not saved, so a closed game puts them at the first stair. The bar's seconds count the way down only while it looks clear. They come into sight 12 tiles off, on the way from the stair. A wipe brings back
  neither a boss he had already killed nor what was in the chests.
- **The Lookout** (one screen, `SCENES=party_back` in `screen_shots.gd`): 6, REVISE, then 7, PASS: a bare "33 s" read as a cooldown, so it is "back in 33 s" in gold, and the chat's rows stand inside its frame. For another card: a faint dark track under
  the bars, so that a hurt one can be told from a short line.
- The dungeons are still too easy with four until T203.

## Measured (2026-12-28, `perf_render.gd`'s three `party` areas: 8 s of a fight with eight awake, the most of it, 1280x720)

The fight goes differently each time, so both runs are here: this session's, then CI run 757's.

| | draw calls (limit 400) | before | texture memory, Godot's count (limit 100 MB) | before |
|---|---|---|---|---|
| the three, in the Warrens | 241, 202 | 397 | 74, 67 MB | 107 |
| and the Captain with five sailors | 287, 296 | 487 | 84, 89 MB | 116 |
| all of them at Vael | 252, 280 | 395 | 65, 88 MB | 117 |

- Godot's count is a third too high for every picture without mipmaps (`tests.md`), so on a 2400x1080 phone (+21 MB of screen) the worst, 89 MB, is about 94 and not the ~110 `budget.py` prints as OVER: just under the card's 95. What grows in a longer
  fight is no longer the party's: the foes', the crew's and the hero's own blows stay 30 s (`SHEET_KEEP`); that is the next thing to shorten.
- The draw calls were the walls', not theirs: a fight alone in the Warrens was 335, the Captain's crew alone 457. The dungeons' walls are now one picture (`dungeons.md`, `tools/pack_dwalls.py`).
- **Left behind** (mended 2026-12-27): `party.gd` `walked` runs the hero to every stair without a stop: nobody may be over 10 tiles behind for 60 frames. 63 walks: 55 once (three foes in turn shut one in), 36 or less otherwise. If
  it goes over, look first whether foes held him.
- **The Lookout:** 4/10, then 6/10 after one send-back: the hero is found at a glance in all four screens. What holds it under 7: how dark the dungeons are (not the party's), numbers and bars piled up in a fight of nine, the greeting's
  line across the hero's head, the rim a hairline over a dark ally.
