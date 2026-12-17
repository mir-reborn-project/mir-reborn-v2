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
  set pieces, two landmark rooms a floor, light and mood, and a test of
  a floor falling to its way down, T142–T147); every character rendered
  at 2x in full colour (Gate 16, T149–T150c); the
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
  yard, Press Gang, and Bones with their own arms. Cards: the queue.
- **Length:** set at Gate 17 by timing a new save to both bosses dead and
  both chains done (Gates 14 and 16 did not time it: at Gate 16 the owner
  skipped ahead by the Dev menu; Gate 16b asks for a first measure). A
  first guess: about four hours; it was two before the province
  and the floors.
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

Gate 16, 2026-12-15. The owner's message carried no play notes, so the
review asked three rounds of tap questions. The owner reached the floors
by the Dev menu.
- **The floors' size passes** ("Right size"): 150×150, runs 2–6 wide, a
  floor more in each dungeon.
- **The new monsters pass** ("All pass"): the ledger files T138's eight
  sets PASS.
- **Kiting passes** ("Yes, feels right"): the packs and the gauntlets stay.
- **The floors "need more character".** Of the four kinds offered the
  owner took all four: more landmark rooms, set pieces in the runs, light
  and mood, and the floors' shapes (T142–T146). And: "Including topology
  later will vastly improve the feel aslo. Moving down towards next
  doorway." Asked when: "v0.1, a test first" (T147, judged at Gate 16b).
- **The mouths stay** ("Keep both as they are"): the elite packs outside
  both mouths, and `tall_cave` (HELD in the ledger with these words).
- **The Captain works** ("Drowned captain works well. I would like the the
  sailors to leap at a target I attack."). Asked which: "Only nearby
  sailors leap" (T148). Leech had no note, so it stays at T139's numbers.
- **Every character at 2x.** Asked after T138 (its drafts were "dull and
  low resolution" until rendered at 2x in full colour): "Yes, all of
  them" (T149, T150a–c).
- **Not timed.** The owner skipped ahead by the Dev menu, so v0.1's length
  stays a guess (about four hours) until Gate 17. No stutter at sector
  borders reported.
- **Order** ("Dungeons first"): T142–T147 on the main line; T148 and
  T149–T150c beside it ("Side by side"); Gate 16b; then T151, the river
  valley and the mill, the four ideas, Gate 17.
