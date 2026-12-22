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

**Tokens** (owner, 2026-12-22). Each Log row since then holds its session's tokens (the "new" ones cost most; the
rest is the conversation re-read at every step), steps and model. With ten or more such rows, the review asks:
which kinds of card Sonnet does as well as the top model (CI tries, STOPPED rows), which cards were big enough to
split, and whether the reviewers' share ("helpers") is worth what they caught. An answer becomes a card's `Model:` or `Budget:`
or one rule, never a report. "≥" marks a count from a restarted container: at the first gate, check one against
the session's online record (how: the comment above `KINDS` in `tools/session.py`).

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
  yard, Press Gang, and Bones with their own arms; then a seams pass
  (Gate 16b: the pieces tied into the map seamlessly; Later, its cards at
  Gate 17); the land's heights and a north-Cornish coast (owner,
  2026-12-21, brought from v0.2 to go before the rest: T161–T164; the
  dungeons stay flat). Cards: the queue.
- **Length:** set at Gate 17 by timing a new save to both bosses dead and
  both chains done (Gates 14, 16 and 16b did not time it: the owner
  skipped ahead by the Dev menu; Gate 17 asks again). A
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

Gate 16b, 2026-12-18. The owner's message carried no play notes, so the
review asked three rounds of tap questions, as Gate 16's did.
- **The floors pass** ("They pass"): each floor's shape, set pieces,
  landmark rooms, light and mood (T142–T146). And: "another gate in future
  to come after gameplay. Will focus on seamlessly trying the assets into
  the map in a more seamless manor. Maybe a script or agent that focuses
  on only this": the seams pass, in Later after Gate 17, which writes its
  cards; the Parking lot's seam lines are its list.
- **Heights wait for v0.2** ("v0.2, flatten Deep Runs"): T147's fall barely
  showed (~2 px a tile); the Deep Runs go flat again (T154), `gym_slope`
  stays as the test map.
- **The sailors' leap is "Hard to see".** "Perhaps a fixed sized leap that
  they use until within that leaps distance. Two leaps if enough space.
  High enough to be noticed. Has a full sprite sheet for the leap been
  created for their jump?" None had (Bones' set: Idle, Run, Attack, Death).
  Asked: "Yes, render a Leap clip" (T155), then the leaps use it: up to 3
  tiles each, two from 4–6 tiles off, a man's height high (T156).
- **The characters at 2x pass** ("Pass, loads fine"), the web build's load
  time on the phone's browser with them.
- **Cleave's power move "Still too fast"** at T153's half second; asked
  which part: "The flashes themselves" (T158: each strike's mark lingers
  ~0.5 s).
- **Salt Charm's power move** "Works well but is a little subtle, it doesnt
  wow like the other classes power move"; asked what would: "Option one
  with a cathrin wheel effect for the salt that spreads out" (T157: a
  rendered Catherine wheel of salt, a deep-blue burst and a flash; no Spin
  clip).
- **The leash's walk home is fair** ("Fair, keep it").
- **Not timed** ("Didn't time it"): v0.1's length stays a guess until
  Gate 17.
- **Order:** the owner named none, so this gate's fixes come first (T154
  and T157 on the main line; T155 then T156, and T158 beside it), then
  T151, the river valley and the mill, the four ideas, Gate 17.
