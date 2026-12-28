# Gates, the finish line and the slice

Read at a gate review, at a planning request and when your card says so. Moved word for word from PLAN.md on 2026-12-17.

## Gates (owner oversight)

A `GATE` line in the queue is a hard stop. Do not start the task after it.
Tell the owner to open the web build (or, for the phone, Actions → Build Android APK → Run workflow on `main`, then install the APK from the `dev` release) and play for ten
minutes. Notes from anyone else who played the web build are welcome too:
the owner is the only playtester so far, and a nostalgia game is judged by
other people's memories as well.

At a gate the owner starts one **review session on the top model** with their
play notes. That session reads the Log, checks tool-call counts against the
40-call budget, re-sizes or re-orders tasks, writes cards for the next
milestone, checks Later against the v0.1 box, and clears the Parking lot.
It also moves the finished milestone's cards and Log rows to
`PLAN_ARCHIVE.md`, so this file holds only the rules, the open queue,
Later and the recent Log. It writes no game code. This is the only planned
use of the top model.

**The blind look** (owner, 2026-12-28: approved pieces are "marked again without the reviewer knowing, and the worst come to you"; why: "What a pass is
worth", `plan/art.md`). At every gate, before the review's questions:

1. `python3 tools/blind.py pick <scratch>/blind`: the 16 kinds of approved piece longest unlooked at, two places each, and the two commands that photograph
   them in the game as it is that day (under two minutes, both at once).
2. `python3 tools/blind.py deal <scratch>/blind`, then two fresh art leads, one a batch, told only to do what their `prompt.txt` says. Never tell them which
   card a picture is from, that it was passed, or what this is for.
3. `python3 tools/blind.py file <scratch>/blind`: the marks go into the ledger beside the verdict, the worst first.
4. The worst five under 7 go to the owner as one sheet from those photographs, each with its mark and its fault in a few words: "Make it again" is a card, "Leave
   it" a date in the ledger. A look alone never changes a verdict: a mark is one model's taste, steady to half a point (`tools/exam/RESULTS.md`).
   One that stands on the board's Yes row comes off it (`style_board.py` `OFF`).

It covers what stands in the open in Saltmere. Rooms, dungeons and people are not in it yet.

**Tokens** (owner, 2026-12-22). Each Log row since then holds its session's tokens (the "new" ones cost most; the
rest is the conversation re-read at every step), steps and model. With ten or more such rows, the review asks:
which kinds of card Sonnet does as well as the top model (CI tries, STOPPED rows), which cards were big enough to
split, and whether the reviewers' share ("helpers") is worth what they caught. An answer becomes a card's `Model:` or `Budget:`
or one rule, never a report. "≥" marks a count from a restarted container: at the first gate, check one against
the session's online record (how: the comment above `KINDS` in `tools/session.py`).

**What the first rows said** (Gate 17). Cards of code and fixes go to Sonnet: ten of them used ~386 calls of a budget of 395, their CI
green on the first or second try wherever the row counts tries. The top model keeps land, places and art. Its code and land cards kept to budget too (~389 of 375);
the art cards did not (~691 of 495), and the two that broke down (T163, T129b) each did several things. So **a land or art card does
one thing**: relief, pieces, their laying, the edge, or light. A card's reviewers cost ~0.1M tokens and earn it; the sweep of a whole map
(≥52.5M, 34.8M of it helpers) is not repeated: a card photographs its own places. The "≥" check, on T169's and T170's rows: the "new" figure
matches the online record, the total is about a quarter short, because the closing steps come after the row is written.

## v0.1 — the finish line (owner, 2026-11-17; rewritten 2026-11-21)

Finish what exists, at Mir's scale (owner, 2026-11-21: "I want this area to
be as much like Mir as possible"); no new zones.

- **Content:** Saltmere as a Mir-style province with its interiors (owner,
  2026-11-21: one seamless 256×256 map round the town; hunting grounds that
  toughen with distance, spawn lists that refill, map coordinates and a full
  map), its town laid out the way a fishing village grows (owner,
  2026-11-23: the harbour and the crossroads market) and made for the
  camera (Gate 13: the crowded part up-screen, the routes open like a
  dock; T91–T93); the
  Warrens (three floors and Old Ember's den at the base) and the
  Hollow Deep (four floors and Vael's chamber at the base), with the most
  monsters at the way down and kiting past them part of the game (Gate
  14: floors of about 150×150 with runs twice as wide, rendered walls,
  each floor its own look, clutter and landmark rooms, the dungeons'
  own monsters: T132–T138, T107b; Gate 16: each floor its own shape,
  set pieces, two landmark rooms a floor, light and mood, T142–T146,
  passed at Gate 16b; T147's floor falling to its way down went to v0.2
  there, T154); every character rendered at 2x in full colour (Gate 16,
  T149–T150c, passed at Gate 16b); the
  supply run (potions bought and carried, salts that take you home or out
  of a dungeon, death sends you to town); three classes chosen on a start
  screen (owner, 2026-11-19: Sellsword, Ashcaller, Saltbinder, each with
  three talent trees, mana and a kill power; Milestones 11–12), each as a man
  or a woman (Gate 11), each with a trainer in Saltmere who teaches four
  abilities and three passives, talent trees that reshape them and stones
  set into them (owner, 2026-12-07: `SKILLS.md`, T121–T127); both quest chains; levels 1–15 (T54 set the cap,
  T74 the XP table); the
  north-east wood's native animals (owner, 2026-11-21: deer, boar, hares
  and rooks that graze and run from you; T56–T58); a river valley from
  the town to a watermill with a clay-tiled roof, about 30 s up it
  (owner, 2026-12-04: T115–T116); and the owner's four ideas (Gate 14:
  "all four", T128–T131): the town seen round a room from inside, a
  trade road to the Rockfall pass with traders, patrols and a barracks
  yard, Press Gang, and Bones with their own arms (the last two and the
  barracks passed at Gate 17; the room's view and the road go on in
  T183–T184); the land's heights and a north-Cornish coast (owner,
  2026-12-21, brought from v0.2: T161–T164, T166; the dungeons stay
  flat), made clear with rock cliffs, fewer and taller steps, light and a
  land that goes on past the map's edge (Gate 17: T172–T176, T163b);
  rivers with banks, the four small bridges and the mill's water (Gate
  17: T177–T180); then a seams pass (Gate 16b: the pieces tied into the
  map seamlessly; T187–T191). Cards: the queue.
- **Length:** set at Gate 18 from T186's measure, a new save to both bosses
  dead and both chains done (Gates 14 to 17 could not time it: the owner
  skipped ahead by the Dev menu or did not time it). A first guess: about
  four hours; it was two before the province and the floors.
- **Done when** (confirmed by the owner at Gate 8; item 1's length changed
  2026-11-21):
  1. a new player gets from a new save to the end in about the length
     above without getting lost or stuck;
  2. every area meets the slice's look (below);
  3. combat and the town have sound;
  4. the three classes, NPCs and monsters are no longer mannequin renders;
  5. it runs within budget on the owner's phone.
- Everything else (the coastal road, a larger town, a temple, more
  merchants) is v0.2 and waits in Later.

## Length

T186, 2026-12-23: `tools/tests/run_length.gd`, a new Sellsword, no Dev menu, the game's own gold, drops, potions and lessons.
**About 32 minutes on the game's clock, 48 at x1.5** (four runs: 30 to 34 minutes; 0 or 1 death each; nothing had to be worked
out). Level 14 at the end. Read it as a floor, not a player's time: the bot knows the way to every stair, fights only what
comes at it (and the quest's kills), opens no chest, sees no landmark room, plays no bounty and sets no stone, and x1.5 does
not cover finding the way across floors of 150×150.

- **Drags:** trips home for lessons. A floor's monsters and the walk come back, so each lesson due mid-dungeon (levels 8, 10
  and 12, all met in the Hollow Deep or just before it) costs the walk from town again: in the run below, about 7 of the
  Hollow's 18 minutes (town panels and "again" rows). Walking is over a third of the whole (11:44 of 32:00).
- **Too strong:** the bosses. Old Ember falls in 11 to 16 s of fighting, Vael in 6 to 10 s.
- **Too weak:** nowhere badly. The few deaths are in the Cinder Galleries (level 8) and the Ossuary (level 10).

One run's table (times are minutes:seconds; "again" is a floor or a walk taken a second time after a trip home):

| Stage | Time | walk | fight | wait | read | Level | Foes' level | Deaths | Gold |
|---|---|---|---|---|---|---|---|---|---|
| Hale and the foxes | 1:15 | 0:11 | 0:08 | 0:01 | 0:55 | 1→2 | 1 | 0 | 30 |
| **province** | **1:15** |  |  |  |  |  |  |  |  |
| Walk to the Warrens | 0:53 | 0:25 | 0:25 | 0:02 | 0:00 | 2→4 | 2-3 | 0 | 74 |
| Warrens: The Upper Runs | 1:21 | 0:30 | 0:47 | 0:03 | 0:00 | 4→6 | 3 | 0 | 102 |
| Warrens: The Deep Runs | 2:27 | 0:29 | 1:30 | 0:26 | 0:00 | 6→7 | 3-4 | 0 | 250 |
| Warrens: The Cinder Galleries | 1:47 | 0:28 | 1:01 | 0:17 | 0:00 | 7→8 | 4-5 | 1 | 11 |
| Town: sell, buy, learn (trips: 1) | 0:51 | 0:01 | 0:00 | 0:00 | 0:50 | 8→8 | - | 0 | 11 |
| Walk to the Warrens (again) | 0:42 | 0:24 | 0:16 | 0:02 | 0:00 | 8→8 | 2-3 | 0 | 46 |
| Warrens: The Upper Runs (again) | 0:36 | 0:33 | 0:00 | 0:03 | 0:00 | 8→8 | - | 0 | 46 |
| Warrens: The Deep Runs (again) | 0:36 | 0:33 | 0:00 | 0:03 | 0:00 | 8→8 | - | 0 | 46 |
| Warrens: The Cinder Galleries (again) | 0:58 | 0:29 | 0:13 | 0:15 | 0:00 | 8→8 | 4-5 | 0 | 66 |
| Warrens: Old Ember's Den | 0:14 | 0:02 | 0:11 | 0:00 | 0:00 | 8→8 | 3-6 | 0 | 159 |
| Home from the Warrens | 2:12 | 0:26 | 0:12 | 0:02 | 1:30 | 8→9 | 3 | 0 | 181 |
| **warrens** | **12:43** |  |  |  |  |  |  |  |  |
| Tolvar, in town | 0:21 | 0:01 | 0:00 | 0:00 | 0:20 | 9→9 | - | 0 | 13 |
| Town: sell, buy, learn (trips: 3) | 2:20 | 0:04 | 0:00 | 0:00 | 2:15 | 9→12 | - | 0 | 13 |
| Walk to the Hollow | 1:14 | 0:33 | 0:37 | 0:03 | 0:00 | 9→10 | 1-10 | 0 | 185 |
| Hollow: The Barrow Passage | 1:14 | 0:42 | 0:26 | 0:06 | 0:00 | 10→10 | 7-9 | 0 | 35 |
| Walk to the Hollow (again) | 2:18 | 1:07 | 1:04 | 0:07 | 0:00 | 10→12 | 1-10 | 0 | 159 |
| Hollow: The Barrow Passage (again) | 1:43 | 1:33 | 0:00 | 0:09 | 0:00 | 11→12 | - | 0 | 159 |
| Hollow: The Ossuary | 1:27 | 0:41 | 0:39 | 0:06 | 0:00 | 11→12 | 10 | 0 | 13 |
| Hollow: The Ossuary (again) | 0:48 | 0:44 | 0:00 | 0:04 | 0:00 | 12→12 | - | 0 | 159 |
| Hollow: The Drowned Crypts | 1:15 | 0:33 | 0:38 | 0:03 | 0:00 | 12→13 | 11-12 | 0 | 327 |
| Hollow: The Sunken Nave | 2:01 | 0:26 | 1:02 | 0:31 | 0:00 | 13→14 | 11-12 | 0 | 509 |
| Hollow: Vael's Chamber | 0:10 | 0:01 | 0:08 | 0:00 | 0:00 | 14→14 | 10-12 | 0 | 647 |
| Home from the Hollow | 3:04 | 0:37 | 0:33 | 0:03 | 1:50 | 14→14 | 1-10 | 0 | 547 |
| **hollow** | **18:01** |  |  |  |  |  |  |  |  |

Total x1.0 32:00, x1.5 48:00 (walk 11:44, fight 9:58, wait 2:37, read 7:40, deaths 1)

## The slice (approved by the owner at Gate 8)

One small piece taken to "this is the game" quality before anything else is
polished, so art is made once against a fixed target instead of being
redone (Saltmere's houses have had two generations, T22–T26 replaced the
first, and a third is in Later): the plaza (Odric's stall and the
buildings round it), one street to a town gate, and a stretch of wilds
outside it with foxes; day and night; with sound and the new characters.
It is the look every other area is judged against. Passed at Gate 12d
(2026-11-23; T90 then lit its door lanterns): art cards anywhere may be
`final` now, and since Gate 13 places are also held to "Places made for
the camera".

## Web build on itch.io

Set up by the owner (the steps are archived). Every green push of any
branch publishes to the owner's draft itch.io page, so a pull request can
be checked before merging; the top-left corner shows which build it is
(`v0.0.<run>`). Judge look, layout and feel there; judge speed on the APK.

## The latest gate's notes

Gate 17, 2026-12-23. The owner had played; the message carried no play notes, so the review asked four rounds of tap
questions, as Gates 16 and 16b did. Words in quotes are the owner's or the option they tapped.
- **The land is "Better than flat but not exactly clear"** (T161-T166). Asked what would make it clearest, they took all four:
  "Real cliffs at each step" (T173, T174), "Fewer, taller steps" (T172), "Light and shade" and "High land looks different" (T176).
  Two notes on that: the option said a scarp would throw a long shadow on the land below, and it can't, because the sun baked into every
  sprite shines on the south faces and their shadows fall behind them, so T176 does what light can do instead; and the owner had asked
  for rendered rock on the crag boxes on 2026-12-21, on a branch that was never merged (T165): it is T174 now.
- **The mill fails on "The water" and "The rocks round it"** (T177, T180; T173, T174). The walk to it was offered as a fault and not taken.
- **The barracks and leave to enter pass.** The town seen from a room does not: "Darker and softer" (T183). Nor does the trade road: "Too
  empty" (T183) and "Walkers look wrong" (T184).
- **The fights pass:** the Bones' three arms, Press Gang, the sailors' leaps, the lower floors' loot. **The effects pass:** Salt Charm's
  wheel, Cleave's marks, the rim on the hero, the power trails.
- **Three choices from the bug hunt** (T181): "Lock the class"; dungeon monsters "Come back after 3 min"; Cinder Step "Can't be marked".
- **The seams** are judged from the "Same spots, before/after" by one fresh reviewer who looks at nothing else: the Caulker
  (`plan/cards/group_seams.md`).
- **Bridges: "The small ones"** in v0.1 (stone slabs, split logs, packhorse arch, trestle: T178, T179); the other four in v0.2.
- **Not timed** ("Didn't time it"): a bot measures v0.1's length (T186), and Gate 18 sets it.
- **Order:** "The land" first, then the water, the mill, the road and the room's view; the seams pass after Gate 18.
