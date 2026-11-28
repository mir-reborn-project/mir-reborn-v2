# Mir Reborn — build plan

Read this file at the start of every session, after CLAUDE.md. It says what to
build next and how much effort a session may spend. **Economy of usage is the
first priority: a small finished task beats a large unfinished one.**
Finished milestones and older Log rows are in `PLAN_ARCHIVE.md`. Do not read
it unless a card points you there (gate reviews may grep it).

## Next session (the owner's instruction; rewritten at the end of every session)

- **Before starting:** check that this session's pull request (T94, the palette test) has a green CI check, then merge it (never merge a red one). Look at `tools/mockups/palette.png` in it (the market and the Warrens: off, on, on with dither). Next in the queue is Gate 13b, the owner's own play session (the dev menu's Look tab has the palette toggle); after it, T69.
- **Model:** the owner's choice (Gate 13b is play, no code); T69's card names its model.
- **Paste this as the first message:**

  > Read PLAN.md and do the next task: T69 Potions you carry, salts that take you home. One task, then open a pull request and stop.

## How a session works

1. The owner merges the last session's pull request **only if its CI check
   is green** (a red check means a broken test reaches `main`: PR #30 was
   merged red on 2026-11-16 and broke `shop.gd`). A pull request that
   changes only `.md` files has no check; merge it. If it is red, do not
   merge; start a fix session with "Read PLAN.md. CI on PR #<n> is red:
   fix only that, then open a pull request." Then the owner starts a **new
   session** on the model named in "Next session" above and pastes its
   message. One task per session, then stop (tweaks are batched; see
   "Tweaks").
2. **Check you are in step before anything else** (added after T18 and T23
   were each built twice on 2026-11-16, because finished branches had no
   pull request and `main` still showed their tasks unticked):
   `git fetch origin main`, read `PLAN.md` from `origin/main`, and work
   from that commit. The task named in the owner's message must be the
   first unticked item in the queue there (passing over items marked
   STOPPED or HELD for a gate), or a card "Side by side" below lets start
   now. If it is neither, **stop without
   writing code** and tell the owner in two lines which task `main` says
   is next and that an earlier pull request is probably unmerged or was
   never opened. To list the candidates, fetch every branch first (a fresh
   clone may know only `main`, and then the list comes back empty even
   with a pull request waiting, as on 2026-11-17):
   `git fetch origin '+refs/heads/*:refs/remotes/origin/*'`, then
   `git branch -r --no-merged origin/main`; also list open pull requests
   with the GitHub tools. Ignore the known stale branches, left unmerged
   on purpose: `ccr-bf77fb54-1xxtyg` (T23),
   `claude/monster-attack-tells-xaec31` (T18),
   `claude/t2-merchant-merge-twy626` (a T2 Log line),
   `ccr-939ec885-o5arnp` (T37's Log line, archived at Gate 9),
   `ccr-2615bdaf-pssth4` (a Later line written after T46, carried over at
   Gate 10),
   `ccr-c432ee1e-f5semw` (a Parking lot line, done another way),
   `claude/draw-call-margin-wall-rim-ls18w4` (T55's CI line, archived at
   Gate 11), `claude/plan-md-t51-updates-5evuev` (T51's first copy, PR
   #83, closed), `ccr-ec649c0a-gdjer8` (T74's branch: its
  last commit parked the wildlife flake, fixed 2026-11-22), `ccr-07ec8c01-8hbsr9` (T64b's first copy, PR #119,
   closed), and every
   branch with no history in common with `main` (`git merge-base` fails:
   sessions of 2026-11-14 and 15). Never do a task that
   a Log line on any unmerged branch already reports as DONE, or that an
   open pull request already does: tell the owner to merge it (T51 was
   built twice on 2026-11-21 while its first pull request waited).
3. Use the model named on the task card. If you are a larger model than the
   card names, say so in one line and carry on.
4. Follow the usage rules. If a stop rule triggers, stop.
5. Finish with the end-of-session steps. A session that ends without an
   open pull request has not finished.

The owner does not plan tasks or answer design questions mid-task. The cards
already hold the decisions; where a card is silent, pick the simplest option
and note it in the log. The owner works from a phone only (no computer, no
Godot editor): everything they see comes through CI builds.

## Side by side (owner, 2026-11-22; written at Gate 12c)

Some cards may run in sessions at the same time, so Mir's scale goes
faster:

- **Which cards.** None at Gate 13: the queue runs one card at a time. A
  gate may mark cards that can run side by side; no card after a `GATE`
  starts before that gate's review.
- **Main line and side.** The first unticked card is the main line; any
  other card allowed above is a side card. A side session works like any
  other (tick, Log row, pull request, final message) but leaves "Next
  session" alone: only a main-line session rewrites it, giving the next
  main-line message and, under it, one message for each side card that
  may start. A side session's final message ends with the next side
  card's message instead (if one is left).
- **Never twice.** Before a side card starts, check with step 2's lists
  that no open pull request or unmerged branch's Log line already does it.
- **One merge at a time.** The owner merges one green pull request at a
  time. If that leaves another open pull request with a conflict (two Log
  rows on one line, as a rule), the owner tells its session: "Main moved:
  merge origin/main into your branch, keep both sides, then push." The
  session checks out its branch from origin if its copy is gone, runs
  `git fetch origin main && git merge origin/main` (never a rebase or a
  force push), keeps both sides' lines, pushes, and reports the new CI
  check; the owner merges it once that is green.

## Usage rules (apply to every task)

- **The card is the spec.** Read the whole card before writing code and
  build what it says, with its names and numbers. A deliberate departure is
  one sentence in the Log, not a surprise (T8 was built twice for this).
- **Scope.** Touch only the files the card lists, plus small hooks in
  `main.gd`. No refactors, no optimisation, no art, no "while I'm here" fixes.
  Put any idea or unrelated bug in the Parking lot as one line.
- **Reading.** Never read `main.gd` whole. `grep -n "^func " main.gd`, then
  read only the functions the card names (about 400 lines at most per task).
  Do not re-read a file you have already read this session. Do not read
  `PLAN_ARCHIVE.md` unless the card names it.
- **New code goes in new files** (`shop_ui.gd`, `data/quests.gd`…), modelled
  on `inventory_ui.gd` / `data/items.gd`, so `main.gd` stops growing.
- **One look.** A card that changes what is on screen takes **one**
  screenshot of the change at its verify step and views it. That costs
  about 1–2k tokens, under a tenth of reading this file, and it catches
  what tests can't (T29 built the forge light under the smithy roof
  without looking; the owner found it at Gate 7). A second shot only if
  the first shows the change failed; log it. Cards that change nothing
  visible take none. (Replaced "No images" on 2026-11-17.) Do not run
  Blender or any `tools/gen_*`/`render_*` script unless the card says so.
- **Sketch or final.** Every card is marked `sketch` or `final`.
  *Sketch*: existing or placeholder art, or a test a card asks for (a
  render, fetched sounds); expected to change; done when it works and
  reads. *Final*: held to the slice's look (see "The slice"). Until Gate
  12d only work inside the slice could be final; the owner passed the
  slice there, so any art card may be `final` now.
- **The v0.1 fence.** No new maps, zones, building kinds or game systems
  outside the v0.1 box below (the gyms in T36 are test maps, not content).
  An idea outside it goes to Later under "v0.2", one line.
- **No subagents, no web search, no artifacts, no long explanations.**
- **Verifying.** Either run the headless playthrough locally with the output
  cut short (`… -s tools/tests/playthrough.gd 2>&1 | tail -15`), or push and
  read the CI pass/fail table. At most **3** verification runs per task.
- **Performance is frozen.** It is well inside budget; do not measure or tune
  it unless CI's render_budget test fails.

## Tweaks (numbers the owner sets by eye)

A light's strength or position, a colour, a price: these are not cards.
Once T35 is in, the owner sets lights and fires in the dev menu on the
phone, taps **Copy**, and pastes the lines into a session:

> Read PLAN.md and apply these tweaks: <pasted lines>. Then open a pull request and stop.

A tweak session edits only the data lines it is given (`data/maps.gd`,
`data/items.gd`, …), runs the playthrough once, takes no images, has a
budget of **10** tool calls, and adds one Log line. Several tweaks go in
one session. It does not tick or rewrite queue items, and leaves "Next
session" as it is.

## Owner requests

A request that is neither a card nor a tweak either plans or builds.
Planning ends in cards (the draw-call margin took ~12 calls). Building has
a card's budget, 40 tool calls, and the stop rules; past it, commit what
works and write the rest as a card (Gate 11 counted the pianist at ~105
calls with no card, the tavern at ~45).

## Stop rules (the brake on runaway usage)

Stop work at once if any of these happens:

- the same failure survives **2** fix attempts;
- the task has taken about **40** tool calls and is not at the verify step;
- the task needs a design decision the card does not cover and that is not
  trivially reversible;
- the task turns out to need large changes outside the listed files.

When stopping: commit and push what works (never leave the playthrough
broken — revert the broken part if needed), add a Log line with status
`STOPPED` and the reason in one sentence, and end the session. Do not try
another approach. The next gate review will resize the task.

## End-of-session steps

1. Tick the task in the queue (`[x]`).
2. Add one Log line: date, task, DONE/STOPPED, approximate tool calls, CI
   result, one sentence of notes. If Godot was not run locally, CI is the
   only check: after opening the pull request (step 4), wait for the CI run
   on the pushed commit and read its pass/fail table before the final
   message. If it is red, fix it (this counts toward the 3 verification
   runs and the stop rules); never report DONE on a red or unread run.
3. Rewrite the "Next session" block at the top for the first unticked item
   (a side session leaves it alone; see "Side by side"):
   - a task: the model on its card, and a message of the form "Read PLAN.md
     and do the next task: <id and name> (<one clause from the card>). One
     task, then open a pull request and stop.";
   - a `GATE`: model "top model", "Before starting" tells the owner to open
     the web build on itch.io (or install the APK from the `dev` release) and play for ten
     minutes, using the dev menu to reach anything far away, and the
     message is "Gate <n> review. Read PLAN.md and run the review. Open a
     pull request when done. My play notes: <owner fills in>";
   - "Before starting" always begins by telling the owner to check that
     this session's pull request has a green CI check, then merge it (never
     merge a red one);
   - if this session STOPPED, add that and the reason to "Before starting",
     and mark the task's queue line "STOPPED <date>, held for Gate <n>: do
     not start"; the next item is then the one after it.
4. Commit, push to the session's branch, and **open a pull request to
   `main`**. This is a standing instruction from the owner and applies to
   every session, STOPPED ones too, whatever a general rule about not
   opening pull requests says: the pull request is the only way the ticked
   box reaches `main`, and without it the next session repeats the task.
5. Final message to the owner: what changed and the CI result in three lines
   at most, the pull request's link, then the "Next session" block copied
   word for word.

## Gates (owner oversight)

A `GATE` line in the queue is a hard stop. Do not start the task after it.
Tell the owner to open the web build (or install the APK from the `dev` release) and play for ten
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
  Warrens (two floors and Old Ember's den at the base) and the
  Hollow Deep (three floors and Vael's chamber at the base), with the most
  monsters at the way down and kiting past them part of the game; the
  supply run (potions bought and carried, salts that take you home or out
  of a dungeon, death sends you to town); three classes chosen on a start
  screen (owner, 2026-11-19: Sellsword, Ashcaller, Saltbinder, each with
  three talent trees, mana and a kill power; Milestones 11–12), each as a man
  or a woman (Gate 11); both quest chains; levels 1–15 (T54 set the cap,
  T74 the XP table); the
  north-east wood's native animals (owner, 2026-11-21: deer, boar, hares
  and rooks that graze and run from you; T56–T58). Cards: "Mir's scale"
  in the queue.
- **Length:** set at Gate 14 by timing a new save to both bosses dead and
  both chains done (a first guess: about four hours; it was two before the
  province and the floors).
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

## Places made for the camera (owner, Gate 13)

T64b's town was approved as a plan drawn from above and failed in the game
(Gate 13: "It looks thrown together. The way we are building this needs
to change."). From Gate 13, a card that lays out a place the player walks
through (the town above all; dungeon floors as they come) works this way.

How Mir did it (researched after Gate 13 in the code of Crystal, the
open-source Mir 2 client that reads Wemade's own files, and in Korean and
Chinese sources): the map is a grid of 48×32 px cells in rows straight
across the screen; each cell holds a large and a small ground tile and one
object image; buildings, walls and trees are images cut into strips 48 px
wide and of any height, each standing on its cell; the client draws the
ground, then row by row each strip and the characters in that row, so tall
things hide what stands behind them (characters behind them are shown
half-transparent); the art was rendered from 3D and stored in 256 colours
from one palette; designers assembled every map by hand from those
libraries in an editor that shows the map as the game draws it. Our engine
already draws the same way (renders cut into slices, sorted with the
characters); what we take from Mir is how it made its maps.

- **Judged from the camera.** The owner approves in-game shots taken with
  the game's camera (the main routes at 1920×1080 and the whole place
  zoomed out), committed as one sheet in `tools/mockups/` for the pull
  request. A plan from above may help the session but is never what the
  owner approves.
- **Placed by hand.** In the town every building, stall, lamp, prop, boat
  and person is a line in a hand-written list (its tile, its kind, what it
  is there for), never a random scatter. Random sequences stay for the
  wild land, ground clutter (decals, grass) and dungeon floors.
- **The viewpoint.** The camera looks from the bottom of the screen: a
  tile with a larger x + y is nearer the viewer. A building or a tall prop
  is drawn upward from its footprint, so it hides the ground behind it
  (up-screen, smaller x + y) for about its height on screen (a cottage
  about 260 px, 8 steps of x + y; a townhouse about 380 px) and never what
  is in front of it. So:
  - the crowded part sits up-screen of everything the player uses ("the
    most crowded section being above the camera so nothing gets in the
    way");
  - every street, square and quay has its buildings on its up-screen side
    (north and west of it) and is open on its down-screen side (south and
    east): water, an open square, a yard or field, stalls, low walls and
    props under about 1 m ("a bit like a dock that have free space on one
    side");
  - doors face down-screen (a building's south or east wall), onto a
    street or a square; streets are 3 tiles wide or more, and lanes go
    only where nothing behind them matters.
- **One look.** Every building in a place in one style (in Saltmere the
  slice's look, through T91's kit); no placeholder among finished art.
- **A kit, made together.** Like Mir's object libraries: a place's
  buildings are pieces rendered in one session (one camera, one sun, one
  look) and reused, the same piece never next to itself; one-offs only
  where a place needs one (the inn).
- **An editor loop.** Placing goes in rounds: place, preview from the game
  camera (a script that takes about a minute), look, adjust, as Mir's
  designers placed pieces in an editor that showed the map as the game
  draws it.
- **Composed for the screen.** Mir's grid runs straight across the
  screen; ours has the same tilt (cells two-thirds as tall as
  they are wide on screen, 41.8° down) turned 45°, so
  its lines run diagonally on screen. The lines that matter (the quay, a
  market's open side) run straight across the screen where the land
  allows, the open side below.
- **A test.** A route-view test checks that no tile of the main routes is
  hidden by a building drawn in front of a hero standing on it (T92's
  `town_view.gd`).

## Web build on itch.io

Set up by the owner (the steps are archived). Every green push of any
branch publishes to the owner's draft itch.io page, so a pull request can
be checked before merging; the top-left corner shows which build it is
(`v0.0.<run>`). Judge look, layout and feel there; judge speed on the APK.

## Task queue

Milestones 1–13, the Gate 11 fix, Gate 12 and its fixes (T82–T84), Gate
12b and its fixes (T85–T87), Gate 12c and its fixes (T88–T89), Gate 12d
and its fix (T90), Mir's scale's engine and province (T59–T68) and Gate 13
are in `PLAN_ARCHIVE.md`.
T31 (forge glow) is a tweak: the owner sets the light in the dev menu
(Lights tab) and pastes the Copy lines into a tweak session. T32 (people
at home) waits in Later until after the slice (owner, Gate 8).

Gate 13, 2026-11-24 (no play notes: the owner hadn't played yet and asked
for screenshots; seven in-game shots at 1920×1080 by day, then seven tap
questions): the town fails. Owner: "No it looks terrible"; "Looks like a
mess, sorry for the bluntness"; all four causes offered (too crowded,
props in odd places, mixed house styles, too many name tags), and "It
looks thrown together. The way we are building this needs to change."
The fix, in the owner's words: "We need a layout that makes use of our
viewpoint. The most crowded section being above the camera so nothing
gets in the way. A bit like a dock that have free space on one side."
Before the supply run. The three faults pointed out in the shots all get
fixed: the landing's boats (the old hand-drawn two-masted ship, sails
set, beached and overlapping), the Map tab's label on the Tarred Gull (T63
meant dungeon mouths only) and the sand blotches in the water off the
quay. Kept: the distances to the mouths (from the start, 162 steps or
29 s to the Warrens, 352 or 63 s to the Hollow Deep). Card files (the
Parking lot's line): not now. T60 is closed (its limits pass since T65).
Gate 13's play questions go to Gate 13b, when the owner plays. So "Places
made for the camera" (after The slice) says how places are built from
now on. After the review the owner asked how Mir builds its towns
(researched: the note at the top of that section) and chose to build the
town Mir's way: T91 renders a kit of building pieces together in the
slice's look; T92 lays the town out by hand from it, previewed from the
camera round by round, with the quay straight across the screen; T93
makes the harbour's boats, lighthouse and shore; T94 tests one 256-colour
palette over the screen ("yes, with"). Then Gate 13b, then the supply run
(T69).

### Gate 13 fixes — the town made for the camera, Mir's way

Judge the look at **1920×1080**, what the phone shows:
`xvfb-run -a -s "-screen 0 1920x1080x24" <godot> --resolution 1920x1080 …`.
Follow "Places made for the camera" above. The kit comes first, so the
layout is judged in its final style.

- [x] **T91 The town kit** — model: Sonnet (budget 45) — `final`
  - Why: Gate 13's mixed house styles. Mir built its maps from one library
    of pieces made together and reused; Saltmere's town is built the same
    way from a kit rendered in one session (one camera, one sun, the
    slice's look), before the layout (T92).
  - `tools/render_buildings.py`: a `KIT` of building pieces (id, footprint,
    ridge direction, door tile and side, `LOOKS`-style settings), each
    rendered once to `tiles/saltmere/bld_kit_<id>.png` and
    `bldshadow_kit_<id>.png` with its anchors: six to eight new pieces
    covering T64c's sizes (a small cottage or shed about 4×5, cottages
    about 6×7, a long cottage or net loft about 4×8 or 5×8, a townhouse
    7×8, an L-shaped townhouse, a large warehouse about 10×8), no two
    alike, at 1× (Gate 12b), a door lantern (`lantern_kit_<id>`, lit as
    T90's) on at most three. The slice's four (Netmender's, Chandler's,
    Ropewalker's, the smithy) join the kit as they are (their renders
    copied under kit names, still 1.5×). One-offs in the same look: the
    Tarred Gull (its tiles and door as now) and the farmhouse. The
    lighthouse is T93's. About 3 min a piece, then `--lanterns`.
  - `world.gd` `place_buildings`: a building listed in the map's `"kit"`
    table (its top-left tile → a piece id) draws that piece's `bld_kit_`,
    `bldshadow_kit_` and anchors, so one render serves many buildings;
    buildings not in the table draw as today (the town keeps today's
    renders until T92 lays it out).
  - New gym `gym_town_kit` (`data/gyms.gd`): every piece and one-off on
    grass in two rows, the hero in front.
  - Test: new `tools/tests/kit.gd` (in `run_all.sh`): the gym has one
    building per piece, each drawing its kit texture. All tests pass.
  - Images: the gym from the game camera at 1920×1080 by day, the whole
    kit in one shot, viewed once and committed as
    `tools/mockups/town_kit.png` for the owner.
  - Files: `tools/render_buildings.py`, `tiles/saltmere/bld_kit_*` and
    `bldshadow_kit_*`, `data/props.gd`, `world.gd` (`place_buildings`),
    `data/gyms.gd`, `data/maps.gd` (the `"kit"` key in the comments), new
    `tools/tests/kit.gd`, `tools/tests/run_all.sh`,
    `tools/mockups/town_kit.png`, `CLAUDE.md`.

- [x] **T92 The town laid out from the kit** — model: top model (budget
  55) — `final`
  - Why: Gate 13: T64c's town "looks thrown together" (too crowded, props
    in odd places, too many name tags). The owner: "a layout that makes
    use of our viewpoint. The most crowded section being above the camera
    so nothing gets in the way. A bit like a dock that have free space on
    one side."
  - The town's 80×80 at `TOWN` is laid out again by hand from T91's kit,
    keeping its story (the landing, the road inland to the north gate, the
    market where the road inland meets the coast road, the harbour), in a
    new hand-written list, `tools/town.py`: each building (a kit piece or
    a one-off at its top-left tile), stall, lamp, prop, boat and person,
    with its tile and what it is for. `gen_world.py` stamps it in place of
    T64b's six layers and T87's `round_houses` scatter (both go) and
    writes the map's `"kit"` table. Outside the town (the farm, the
    north-east wood, the wilds, the province) stays as it is, and so does
    the north gate (T64's road, the playthrough).
  - The editor loop: new `tools/tests/town_preview.gd` (not in
    `run_all.sh`) loads Saltmere and saves the town zoomed out with the
    game camera (every town sector built) and the market, the quay and
    the road inland at 1920×1080, in about a minute. Place, preview, look,
    adjust: at least three rounds, each round's overview viewed (an
    exception to "One look": this card's work is looking).
  - Shape: a stretch of the harbour front runs straight across the screen
    (in grid terms the shore runs south-west to north-east, the water to
    its south-east), the water below it on screen and the town rising
    behind it: the dock. The market an open square of about 10 × 8 tiles
    beside it, built up on its up-screen sides and open to the quay and
    the water; the four stalls (today's 3×1 and 1×3) along its built sides
    at uneven spacings, awnings toward the square; the well off centre;
    lamps where roads come in, not in pairs (the owner's tweaked numbers
    kept). The road inland (3+ tiles) climbs from the market to the north
    gate. The crowded part (the oldest cottages, yards, sheds) sits
    up-screen of the market, the quay and the road, where nothing the
    player needs is behind it. The rampart (T64c's timber palisade, 40 px)
    follows the new core; its north gate stays.
  - Buildings: about ten, every one a kit piece or a one-off: the seven
    with interiors (Netmender's, Chandler's, Ropewalker's, the Tarred Gull,
    Saltcooper's, the Harbour Warehouse, the Tallow Store), the smithy,
    the lighthouse on the point, and at most two more; the same piece never
    next to itself. Every interior keeps its map and goes with its door;
    doors face down-screen. Renders no longer used go (`git rm`, with
    their anchors).
  - Props by hand, few, each where it belongs (woodpiles against side
    walls, barrels and crates at the warehouse doors and the stalls, the
    handcart by the smithy, a bench by a door, nets on the quay), none in
    random rings. Boats only on water (moored at the quay or the jetty)
    until T93's: no ship on land.
  - Name tags only on people with a name of their own (Odric the Pedlar,
    Warden Hale, Tolvar…); generic kinds (Townsfolk, Dockhand, Net Mender,
    Sentry…) get `"label": false` in `main.gd` `NPC_TYPES`. The Map tab
    labels only dungeon mouths (`Minimap`: the inn's interior is in
    `Maps.MAPS` too, so it was labelled).
  - Everything fixed in the town moves with what it belongs to, as at
    T64c: NPC and sentry posts, lamps and their lights, fires, the anvil's
    sound spot, `ambience_zones`, `start_view`, quest markers,
    `data/interiors.gd`'s doors and steps, the town's spawn lists, and the
    town's tiles in the tests and `dev_menu.gd`.
  - Test: new `tools/tests/town_view.gd` (in `run_all.sh`): for every
    tile of the market, the quay and the road inland (rects in the test),
    a hero standing there is not hidden: at most 10% of his rect (40 × 88
    px) lies under opaque pixels of a building or structure drawn in
    front of him. `PASS town_view`. All tests pass (the playthrough leaves
    by the north gate); `perf_render`'s town spots under 400 draw calls.
  - Images: the last round's overview and routes as one sheet,
    `tools/mockups/town_view.png` (`screenshots.gd` gets `w_town`,
    `w_quay` and `w_road` beside `w_market`). The owner looks at it in the
    pull request before T93 and sends changes as a notes session ("Read
    PLAN.md and apply these notes to the town: …", top model).
  - Files: new `tools/town.py`, `tools/gen_world.py`,
    `data/world_saltmere.gd`, `data/spawns.gd`, `data/maps.gd`,
    `data/interiors.gd`, `data/props.gd`, `tiles/saltmere/bld_*` and
    `bldshadow_*` (unused ones go), `main.gd` (`NPC_TYPES`' labels,
    `Minimap`'s labels), new `tools/tests/town_preview.gd` and
    `tools/tests/town_view.gd`, `tools/tests/run_all.sh`,
    `tools/tests/*.gd` (town tiles), `dev_menu.gd`,
    `tools/mockups/town_view.png`, `CLAUDE.md` (the town lines, the
    screenshot list).

- [x] **T93 The harbour's boats and shore** — model: Sonnet (budget 40) — `final`
  - Why: Gate 13: the landing's boats were the old hand-drawn two-masted
    ship, sails set, on the sand and overlapping; sand blotches float in
    the water off the quay and the landing. (The lighthouse moved to T93c,
    owner after T92.)
  - `tools/render_props3d.py`, built in code like `"@well"`, real size with
    their shadows: `@rowboat` (a clinker-built open boat about 5 m long,
    oars shipped, drawn up on the shingle) and `@fishing_boat` (about 8 m,
    one mast stepped, its sail furled, nets in the stern, moored with its
    waterline at the water's surface). `tools/town.py` puts two or three
    rowboats on the landing and one or two fishing boats at the quay; the
    hand-drawn `ship` stays only for the province's wrecks.
  - The town's shore without islands: along the landing and the quay the
    sand meets the water in one clean, slightly ragged line (Saltmere's
    water border in `"splat"`, or the shore tiles in `tools/town.py`).
  - Test: all tests pass; `town_view` passes.
  - Images: the landing and the quay at 1920×1080 by day as one sheet,
    viewed once.
  - Files: `tools/render_props3d.py`, `tiles/saltmere/` (new files),
    `data/props.gd`, `data/maps.gd`, `tools/town.py`, `tools/gen_world.py`,
    `data/world_saltmere.gd`.

- [x] **T93b The rock kit** — model: top model (budget 50) — `final`
  - Why: owner, after T92: elevation "can't be a cube with a texture on
    each side". Today's `^` (and `C`, the dungeon walls) are blocks: a top
    texture and two side textures. Mir had no heights at all: the map is
    one flat plane, and cliffs are pre-rendered objects cut into strips
    and placed on cells, their faces always toward the camera, the raised
    ground simply lying up-screen of the face and the cells under the face
    unwalkable; designers built them from a library of pieces (runs,
    corners, ends, steps). Path of Exile does the same with 3D modules
    whose edges match. We render ours, like the town kit (T91).
  - `tools/render_rocks.py` (new; the sun, camera and passes of
    `render_buildings.py`): a kit of rock pieces in the kit's look: real
    displaced rock (a CC0 Poly Haven rock texture and its displacement, or
    sculpted noise), grass and sea pinks on the top edge, scree at the foot;
    a land set and a shore set (wet rock, weed and a foam line at the
    foot, standing in water). Pieces, each facing down-screen, about 2-4 m
    high: straight runs along x and along y (two lengths each), outer
    corner, inner corner, two ends, a run of steps (walkable), and two
    loose boulders. Written as `tiles/saltmere/rock_<id>.png` with
    `rockshadow_<id>` and anchors in `data/props.gd`; drawn as sliced,
    depth-sorted structures like buildings (`place_structures`).
  - A map's `"rocks"` table (top-left tile -> piece id, like `"kit"`):
    the piece's footprint is solid except its steps.
  - New gym `gym_rocks` (`data/gyms.gd`): every piece on grass and in
    water, a small plateau built from them with steps up, the hero on top
    and below. Test: new `tools/tests/rocks.gd` (in `run_all.sh`): one
    structure per table entry, each drawing its piece; the steps walkable,
    the faces not; the hero on the plateau is not hidden (`town_view`'s
    10% rule). All tests pass.
  - Images: the gym from the game camera at 1920×1080 by day, viewed
    once, committed as `tools/mockups/rock_kit.png` for the owner (an
    owner look before T93c, like T91's kit).
  - Not in this card: replacing `^` in the province's crags and the
    dungeons (cards at a gate once the kit passes).
  - Files: new `tools/render_rocks.py`, `tiles/saltmere/rock_*`,
    `data/props.gd`, `world.gd` (`place_structures`: the `"rocks"` table),
    `data/maps.gd` (the key in the comments), `data/gyms.gd`, new
    `tools/tests/rocks.gd`, `tools/tests/run_all.sh`,
    `tools/mockups/rock_kit.png`, `CLAUDE.md`.

- [x] **T93d Rock kit v2: scanned rock, Mir's mass and light** — model: top
  model (budget 50) — `final`
  - Why: owner, after T93b ("a great start"), with four Mir 2 and Mir 3
    shots, asked how to close the gap. Side by side with `rock_kit.png`:
    Mir's rock is *mass*, not a wall (stacked, fractured blocks and rounded
    boulders, crevices half a metre deep, ledges, the top line broken by
    outcrops), *light grey stone lit hard* (sunlit facets near white,
    crevices near black), and its edges wander in plan. T93b's faces are a
    dark brown sheet with ±10 cm of relief, lit evenly, straight in plan
    and flat on top: they read as retaining walls.
  - `tools/render_rocks.py`: each face built from Poly Haven's CC0
    photoscanned rocks, decimated on import: the shore set from the
    smugglers_cove scans (`coastal_cliff_01/02/04`, `coast_rocks_01`–`05`),
    the land set from verdant_trail (`mountainside`, `boulder_01`,
    `rock_07`, `rock_09`). Scans are scaled, turned and pressed into the
    face along its base line, big blocks low and smaller ones up, with
    today's displaced sheet left only behind the gaps; relief 0.3–0.8 m,
    ledges, and outcrops rising 0.5–1.5 m above the lip away from the
    joins. The base line wanders up to 0.4 tile inside the footprint
    (bays, noses); at the joins it stays straight and at full height, so
    chains still meet.
  - Look: the scans' own grey, with lichen and moss on ledges and the grass
    edge kept; the sun stronger against the sky than for the houses and
    cavity darkening in the crevices, chosen in a preview row beside the
    slice's cottage (one contact sheet, `--preview`).
  - Three variants of every run (`rock_<id>_<n>`, picked by tile like
    props), so a chain never shows the same face twice; corners, ends and
    steps one each.
  - Footprints by raycast, `JOINS`, `world.gd` and `rocks.gd` stay as
    they are (masks may grow; the test must still pass); `gym_rocks` as it is.
  - Images: `tools/mockups/rock_kit2.png`, the gym from the same camera as
    `rock_kit.png`, for the owner to set beside it; viewed once.
  - Files: `tools/render_rocks.py`, `tiles/saltmere/rock_*` and
    `rockshadow_*`, `data/props.gd`, `world.gd` (variants), `data/gyms.gd`,
    `tools/tests/rocks.gd`, `tools/mockups/rock_kit2.png`, `tiles/CREDITS.md`,
    `CLAUDE.md`.

- [x] **T93e Tall faces, crags and outcrops** — model: top model (budget 50)
  — `final`
  - Why: the same shots: Mir's drama is height. Mir 3's plateau cliffs
    stand four or five heroes high (T93b's 1.45), and Mir 2's plains carry
    free-standing rock formations, which is what the province's crags
    (today's `^` blocks) should become.
  - A tall set: every cliff piece of both sets also at 256 px (5.3 m; the
    raised ground 4 tiles up from its 3D top), ids `tall_<id>`, the same
    joins, footprints 4 rows deep; a `step_down` piece joins a tall run to
    a 128 px one.
  - Crags: six free-standing formations from the scans (2×2 to 6×6 tiles,
    3–8 m high) and four outcrops (1×1 to 2×2, 1.5–3 m) for lips and feet,
    stood like buildings: the cells under them solid, the hero behind them
    in the see-through window.
  - Dressing rendered in: CC0 bushes and leafy clumps (the models
    `render_props3d.py` already uses) along the lips and feet, creepers on
    the land faces, weed and barnacles on the shore faces.
  - `gym_rocks` gains a tall plateau, the step down and the crags;
    `rocks.gd` covers them (the hero on a tall plateau not hidden).
  - Images: `tools/mockups/rock_kit3.png`, viewed once.
  - Not in this card: replacing `^` in the province and the dungeons'
    walls (a gate card once the owner passes the kit).
  - Files: as T93d's, `tools/mockups/rock_kit3.png`.

- [x] **T93c The headland and the lighthouse** — model: top model (budget
  50) — `final`
  - Why: owner, after T92: "where a lighthouse would be placed": on a
    headland or a rocky island with a causeway, not on the beach. The
    striped lighthouse is the old 3×3 render (Later's true-size line).
  - `tools/town.py`: a rocky point closing the harbour basin on its east
    side, built from the shore pieces (T93b, v2 in T93d; tall ones from
    T93e where the preview reads better), its faces toward the camera
    (the basin below them); a causeway of set stones from the quay's east
    end along the point (walkable, 2-3 tiles wide), steps up onto a ledge
    round the tower; boulders where the point meets the sea. Whether it is
    a headland or an islet joined by the causeway is decided in the
    preview rounds (`town_preview.gd`), the one that reads better from the
    camera; logged.
  - The lighthouse at true size in the kit's look (`render_buildings.py`:
    whitewashed stone, weathered, a lantern room), a one-off on the point;
    its lantern lit at night like T90's lamps. The old
    `bld_148_239`/`bldshadow_148_239` go.
  - Test: `town_view` gains the causeway as a route; all tests pass.
  - Images: the point by day and at night at 1920×1080 and the town
    zoomed out, one sheet, `tools/mockups/headland.png`, viewed once.
  - Files: `tools/town.py`, `tools/gen_world.py`, `data/world_saltmere.gd`,
    `tools/render_buildings.py`, `tiles/saltmere/` (new and gone files),
    `data/props.gd`, `data/maps.gd`, `tools/tests/town_view.gd`,
    `tools/mockups/headland.png`.

- [x] **T94 One palette over the screen (a test)** — model: Sonnet
  (budget 30) — `sketch`
  - Why: owner, after Gate 13 ("yes, with"): Mir 2 stored its art in 256
    colours from one palette, which made everything in it belong together.
    A test of the same idea over our whole screen, with a palette made
    from our own shots (never Mir's: CLAUDE.md's original-content rule).
  - New `tools/gen_palette.py`: 256 colours by median cut over our own
    in-game shots (the `screenshots.gd` tour: the town by day and night,
    the wilds, the Warrens, the Hollow Deep), written as a lookup texture
    `tiles/palette_lut.png` (a 32×32×32 colour cube laid out as 1024×32,
    each cell the nearest palette colour).
  - `lighting.gdshader`: after the grade, each pixel takes its colour from
    the lookup (nearest filtering, so no new colours), with an optional
    4×4 ordered dither; vec4s only (no local arrays: phone WebGL). Off by
    default; the dev menu gets a toggle (Palette: off, on, on with
    dither), kept in the save, so the owner can compare on the phone.
  - Test: all tests pass; `perf_render` within budget with it on.
  - Images: the market by day and the Warrens, each off and on side by
    side as one sheet, viewed once and committed as
    `tools/mockups/palette.png` for the owner.
  - Files: new `tools/gen_palette.py`, `tiles/palette_lut.png`,
    `lighting.gdshader`, `main.gd` (`update_lights`: the uniforms),
    `dev_menu.gd`, `CLAUDE.md`.

- [ ] **GATE 13b** — owner plays from a new save on the phone (the dev
  menu to skip ahead) and looks at the town in the web build. Play notes:
  does the town look made now, not thrown together (nothing in the way,
  one style, the market open like a dock); the palette (T94, the dev
  menu's toggle): off, on, or on with dither; and Gate 13's play
  questions, answered there from screenshots only: can you find both
  dungeon mouths without getting lost (coordinates, the Map tab); is the
  walk to them right (kept at Gate 13: 29 s and 63 s from the start); do
  the hunting grounds feel like Mir's (how many monsters, how they
  toughen; the mouths mob a level-1 hero, about 30 within 12 tiles); any
  stutter while walking or long loads (on a desktop Saltmere loads in
  0.35 s, and the one slow frame of a walk, 27 ms, frees two sectors at
  once); does levelling keep pace (T74)?

### Mir's scale: the supply run

- [ ] **T69 Potions you carry, salts that take you home** — model: Sonnet
  (budget 40) — `sketch`
  - Why: Mir's loop: buy potions, go out, hunt until they run low or the
    bag is full, read a scroll home. Today potions refill free whenever a
    map loads and when you die, so distance costs nothing.
  - `refill_potions` is no longer called from `load_map` or
    `respawn_hero`; a new save starts with 5 potions and 5 tonics as now.
    The belt holds 20 of each (`BELT_MAX`, `TONIC_MAX`); Odric already
    sells both.
  - Three salts (on the belt, sold by Odric; the names are placeholders):
    **Homeward Salt** (25 gold: after a 2 s cast, broken by a hit, you
    stand on Saltmere's plaza), **Daylight Salt** (15 gold: from a dungeon
    to its mouth; dungeon maps get `"mouth": ["saltmere", "R"]`),
    **Drifting Salt** (10 gold: a random free tile on the same map at
    least 30 tiles away; not underground). A third HUD ring, Salts, opens
    the three with their counts; tap one to use it.
  - Death anywhere wakes you on Saltmere's plaza, as in Mir (today: the
    map's start); nothing else is lost.
  - The save keeps the map and tile you stand on and loading puts you
    there (in a dungeon, on that floor's `<`; in a boss chamber, on the
    floor above's `<`).
  - Test: new `tools/tests/supply.gd` (in `run_all.sh`): no refill on a
    map load or a death; the 21st potion is refused; Homeward Salt from
    the heath lands on the plaza and a hit during the cast cancels it;
    Daylight Salt from the Warrens lands at its mouth; Drifting Salt is
    refused underground; dying in the Hollow Deep wakes you in Saltmere; a
    save on the heath loads on the heath. `PASS supply`. Other tests that
    counted on free refills get potions at their start.
  - Images: one shot of the Salts ring open, viewed once.
  - Files: `data/items.gd`, `inventory.gd`, `hud.gd`, `main.gd`
    (`respawn_hero`, new `use_salt`), `world.gd` (the refill line), new
    test, `run_all.sh`, numbers in `shop.gd`/`economy.gd` if needed.

### Mir's scale: the dungeons go down

- [ ] **T70 Floors, the way down and kiting** — model: Sonnet (budget 40)
  — `sketch`
  - Why: the owner, above: floors with a boss chamber at the base; the
    most monsters at the entrance to the next floor; kiting past them.
  - Stairs are portals with `"stair": true`: no ring, a stair decal, the
    label only within 3 tiles. A floor's `>` leads to the next floor's `<`
    and back.
  - Floors remember: leaving one keeps its monsters (alive or dead, time
    left) by map id; back within `FLOOR_MEMORY` (600 s) you find them as
    you left them, with the time away counted; later the floor is fresh.
    Dungeon kinds get a respawn (today −1): 180 s underground (Mir's
    dungeons refill). Bosses keep −1: a boss chamber map has
    `"boss_respawn": 1800` (s), the kill time is saved, and until then the
    chamber is empty and its exit open.
  - The way down: no spawn within 6 tiles of a floor's `<` (you never
    arrive into a crowd); the floor's densest pack within 10 tiles of `>`,
    and a guardian (`force_elite`, the floor's toughest kind) on the tile
    in front of it. Floors say so with `"gauntlet": {"kinds": [...],
    "count": n}`, placed round `>` at load.
  - Kiting: dungeon maps set `"leash": 18` (today `LEASH` is 10
    everywhere), so a pack follows far enough to be drawn off the way down
    and lost round a loop. Monsters stay slower than the hero (0.4–0.9 s a
    step against the hero's 0.18 s); body blocking and the bite tells stay as
    they are; monsters never follow through a stair. A monster standing on
    `>` has to be drawn off it.
  - Floors set `"minimap": "explored"` (T63).
  - Test: new `tools/tests/floors.gd` (in `run_all.sh`) on a two-floor gym
    and a chamber (`data/gyms.gd`): the stair goes down and back; kills
    stay dead on a quick return and are back after `FLOOR_MEMORY`; nothing
    within 6 of `<`; the guardian stands at `>`; a pack drawn 14 tiles
    from home still chases and gives up past 18; a hero tapping a tile
    past a pack in a 3-wide run gets through to `>`; a killed boss stays
    dead across a save and load until its time is up. `PASS floors`.
  - Images: one shot of a gauntlet round a stair in the gym, viewed once.
  - Files: `main.gd` (`update_monsters`, `check_portal`, `draw_fx`,
    `_draw_overlay`), `world.gd`, `data/monster_types.gd`, `inventory.gd`
    (boss times), `data/gyms.gd`, new test, `run_all.sh`.

- [ ] **T71 Floor layouts** — model: Sonnet (budget 40) — `sketch`
  - New `tools/gen_dungeon.py` writes floors into new `data/dungeons.gd`
    (`FLOORS`, merged into the maps `load_map` knows) from a seed and a few
    numbers per floor: size; rooms (count, sizes); runs 1–3 tiles wide
    (Mir's narrow passages); loops (a share of extra links, so a pack can
    be led round and lost); dead ends; side dens; `<` and `>` far apart (a
    path-length target); the last 25 tiles before `>` widened for the
    gauntlet; spawn characters thin near `<` and thicker towards `>`;
    torches thinning with depth. It lists T72–T73's floors with first-draft
    numbers and writes a preview per floor (`tools/mockups/floor_<id>.png`).
  - It checks every floor: all floor tiles connected, `<` to `>` within its
    target, nothing within 6 of `<`. Boss chambers stay hand-made in
    `data/maps.gd`.
  - Test: `floors.gd` also loads each floor in `data/dungeons.gd` and walks
    `<` → `>` in god mode.
  - Images: one contact sheet of the floor previews and an in-game shot
    of each floor zoomed out with the game camera ("Places made for the
    camera"), viewed once.
  - Files: new `tools/gen_dungeon.py`, new `data/dungeons.gd`, `world.gd`
    (the merge), `tools/mockups/floor_*.png`, `tools/tests/floors.gd`.

- [ ] **T72 The Warrens go down** — model: Sonnet (budget 40) — `sketch`
  - Floor 1, **the Upper Runs** (keeps the id `warrens`): today's map
    without its boss hall (the den and the long hall), `>` where the hall's
    door was; ashen foxes and cubs.
  - Floor 2, **the Deep Runs** (`warrens_2`): from `gen_dungeon.py`, about
    70×70: tangled narrow runs, side dens, ember vents; ashen foxes, cubs
    and elites; the gauntlet and guardian before `>`. Its last room before
    `>` is the chamber before the boss (`STORY.md`, beat 4; the text comes
    later).
  - The base, **Old Ember's Den** (`warrens_den`): today's boss hall;
    `boss_respawn` 1800; its exit returns to Saltmere (`needs_clear` as
    now).
  - Portals: Saltmere `D` → floor 1 `S`; floor 1 `>` → floor 2 `<`; floor 2
    `>` → the den's `<`; the den's `X` → Saltmere `R`.
  - Test: the playthrough goes down all three; `perf_render` gets a floor-2
    spot; `screenshots.gd` adds `d_deep` (floor 2). All tests pass.
  - Images: one shot of floor 2's gauntlet, viewed once.
  - Files: `data/maps.gd`, `data/dungeons.gd`, `tools/gen_dungeon.py`,
    `tools/tests/playthrough.gd`, `tools/tests/perf_render.gd`,
    `tools/tests/screenshots.gd`, `CLAUDE.md` (the screenshot list).

- [ ] **T73 The Hollow Deep goes down** — model: Sonnet (budget 40) —
  `sketch`
  - Floor 1, **the Barrow Passage** (keeps the id `hollow`): today's
    winding passage and side chambers, `>` where the boss room's door was;
    Gloomfoxes and Hollow Pups.
  - Floor 2, **the Ossuary** (`hollow_2`): rooms of niches and bone-lined
    runs from `gen_dungeon.py`, about 80×80; Barrow Bones and Gloomfoxes.
  - Floor 3, **the Drowned Crypts** (`hollow_3`): flooded galleries (water
    tiles to go round), the darkest floor with the fewest torches; Barrow
    Bones and Gloomfoxes, more of them elite.
  - The base, **Vael's Chamber** (`hollow_chamber`): today's boss room;
    `boss_respawn` 1800.
  - Deeper kinds wait in Later ("Deep-floor and new-land monsters");
    until then the floors use today's.
  - Test: `dungeon2.gd` follows the floors down; `perf_render` gets a
    floor-3 spot. All tests pass.
  - Images: one shot of the Drowned Crypts, viewed once.
  - Files: `data/maps.gd`, `data/dungeons.gd`, `tools/gen_dungeon.py`,
    `tools/tests/dungeon2.gd`, `tools/tests/perf_render.gd`.

- [ ] **GATE 14** — owner plays both dungeons to the base from a new save
  on the phone (the dev menu to skip ahead). Play notes: does getting
  through feel like Mir's dungeons (kiting past packs, the crowd at the way
  down); is running past a pack too easy (if so, the next fix: a monster
  already winding up bites a hero who passes); are the floors too long,
  too short or too tangled; are potions and salts too dear or too cheap; is
  dying back to town too harsh; how long from a new save to both bosses
  dead and both chains done (this sets v0.1's length)?

### Later (decided at a gate, not before)

**Inside v0.1** (ordered at gates; most of it is the slice's art):

- Art after Milestone 13 (owner, Gate 9: the next step for the
  "primitive" feel): ability icons (the HUD's skill rings show names until
  then) and spell effects, richer stalls. Art cards may be `final`
  anywhere since Gate 12d.
- A Quests tab on the HUD with a quest log (T45 has Bag and Talents).
- The rampart (a small wooden rampart since T64b's note) and its gates:
  the same true-size check as the houses (the lighthouse is T93c's). The
  slice's street ends at a town gate.
- If the phone stutters at sector borders (Gate 13b): free at most one
  sector a frame, as builds are (on a desktop, a walk's one slow frame,
  27 ms, freed two sectors at once).
- People at home (T32; owner, Gate 8: after the slice): one person in
  every interior, existing sprites. The card is in `PLAN_ARCHIVE.md`,
  Milestone 9.
- Sound after T39–T40: a volume or mute setting; music (a town and a
  dungeon theme) only if the owner asks for it after hearing the beds.
  Gate 9: every sound kept as a placeholder ("sounds great"); the owner
  names swaps at a later gate (the Sound tab shows file names).
- Spell effects (owner, Gate 4: Firebolt's cast): T78 plays the `Cast`
  clip facing the target; an effect at the hands as each spell leaves
  them waits for the art above.
- Hollow Deep gear tier (owner, Gate 3: wanted, can wait while the feel
  is being settled): a new weapon and armour dropped only there. Each new
  item now needs a `look` and its renders (T16), so plan it with art.
  Gate 12: the class looks are "a little similar but not a problem for the
  first class gear in the starting area"; later tiers should differ in
  shape (other outfit packs, or paid art), not only in dye.
- Combat, after T18: knockback, ranged or charging monster attacks that
  use the tell (the hero's `Hit` clip is T78).
- Quests: a "bring me N of an item" kind with the "Required" row in the
  quest window; a quest chain that needs both dungeons.
- Talents: a balance pass only if a later gate reports a best tree
  (Gate 11: the classes are "distinct and fair").
- More draw-call room if a gate needs it (measured 2026-11-21 in the Hollow Deep): the HUD
  layer costs 86 draw calls on every map (T45). (T61 put each wall block in one draw call: the Hollow Deep 337 → 205.)
- Split `main.gd` (2,847 lines at Gate 2, 2,992 at T30, 3,029 at Gate 8,
  3,151 at Gate 9, 3,161 at Gate 10, 3,563 at Gate 11, 3,622 at Gate 12, 3,639 at Gate 12c, 3,659 at Gate 12d) into monsters /
  NPCs / map / UI files (top model, one session, no behaviour change). Do
  it when a card can no longer name its functions within the 400-line
  reading limit. The map part is done (T59: `world.gd`, `main.gd` 3,673 → 2,598 lines; 2,760 at Gate 13);
  monsters, NPCs and UI remain.
- Deep-floor and new-land monsters (Mir's scale: T66 and T72–T73 use
  today's kinds): kinds of their own, cards at Gate 14. Sources checked at
  Gate 11, all CDmir's on OpenGameArt, CC0, rigged and animated with their
  textures packed (T57's `animal` stage takes them): "Evil Giant Rat"
  (`rat_2.blend`) for the Deep Runs; "Forest Monster"
  (`forest-monster_0.7z`) for the old oak woods or the barrows; "Swamp
  Limule" (`limule-final.blend`) and "Mudeater" (`mudeater.blend`, a
  hunched man) for the salt marsh; "Undead Squirrel"
  (`undeadsquirrell.zip`). His "Goblin" doesn't fit the setting, and he
  has no boneman: T80's Bones are sandsound's "Boneman".
- Before any public release: a smaller APK through a custom engine build
  without 3D (the engine library is 76 MB of the 98 MB download).

**v0.2 and later** (not before v0.1 is done):

- A coastal road (owner, after Gate 6): the world follows a road along
  the coast, zone to zone (separate maps joined by edge portals, as the
  dungeons are, so phone memory stays flat). A larger, more built-up
  fishing town further along it uses the current `timber_house` kinds,
  with new kinds: a town hall and a temple (original faith, no real-world
  or borrowed religions). Saltmere then becomes the older village at one
  end. Zones beyond Saltmere may join their land differently from its
  province (owner, 2026-11-21: "We can experiment with different methods of
  scale and exploration in other zones. It doesn't have to be a solid
  formula for the entire game"): a chain of fields joined at their edges
  (Diablo II, Ragnarok Online), winding valleys with a painted view past
  the edge (Path of Exile).
- Merchant: a dungeon-gear smith; rotating stock.
- Talents: a fourth tree or more ranks if the level cap rises.
- Kill power beyond damage (owner, 2026-11-20, after T46): small passive
  gains while the runes build (move or attack speed per stack); sound that
  turns more frenetic as the runes fill, like a berserk; armour sets whose
  effects depend on the rune count; a distinct animation and effect for
  the empowered cast. T46 gives +10% a stack and a ×2 empowered cast.
- Story (owner, 2026-11-20): `STORY.md`, a draft to pick from later, nothing
  built: twin gods woken under Saltmere's salt, the class chosen at the first
  meeting with them (the Warrens' boss), a dilemma at each boss meant to
  split players 50/50. A gate decides whether any of it comes into v0.1 (the
  quest and whisper text is the cheap part; moving the class choice changes
  the v0.1 box).

## Parking lot (one line each; reviewed at gates)

- Wild ground in Mir 3's mix (owner's Mir 3 shots, 2026-11-26): darker olive grass with bare earth and stones between and leafy shrub clumps, not an even lawn; `gym_rocks`'s bright grass shows the gap. T94's one palette may close part of it.

## Log

Older rows are in `PLAN_ARCHIVE.md`.

| Date | Task | Status | Tool calls | CI | Notes |
|---|---|---|---|---|---|
| 2026-11-24 | Gate 13 review | DONE | ~85 | none (`.md` only); PR #130 (T68) green before its merge | Top model; no game code. Step check: `main` at T67's merge, T68's PR #130 open and green: merged on the owner's word (asked first). No play notes: the owner hadn't played and asked for screenshots. Godot ran here: seven shots at 1920×1080 by day (a scratch script, not committed), sent to the owner: the town zoomed out with the game camera, the market from the road inland, the landing, the harbour, the Map tab, and the Warrens' and Hollow Deep's mouths (28 and 32 monsters within 12 tiles of a level-1 hero); seven tap questions. Owner: the town "looks terrible", "a mess", "thrown together" (too crowded, props in odd places, mixed house styles, too many name tags), "the way we are building this needs to change"; the fix "a layout that makes use of our viewpoint", the crowded part above the camera, "a bit like a dock that have free space on one side", before the supply run; the three faults shown (beached ships at the landing, the Map tab's inn label, sand blotches in the harbour) fixed; the distances kept (A* from `S`: the Warrens 162 steps, 29 s; the Hollow Deep 352, 63 s); card files not now. Measured headless on a desktop: Saltmere (256×256) loads in 346 ms and walks at 2.05 ms a frame (p95 3.1 ms); `big_map` passes (load 1.79×, walk 1.24×), so T60 is closed; a walk's one slow frame (27 ms) frees two sectors at once (Later). New: "Places made for the camera" (judged from in-game shots, placed by hand, the viewpoint rules), T91–T93 and Gate 13b, which carries Gate 13's play questions. After the pull request the owner asked how Mir builds its towns; researched (the owner lifted the no-web-search rule for it): Crystal's client code (`MapCode.cs`'s reader of Wemade's map files, `GameScene.cs`'s `DrawFloor`/`DrawObjects`, the `.wil` palette in `WeMadeLibrary.cs`), Korean sources (3D-rendered art, 256 colours) and Chinese map-making guides (objects 48 px wide, any height); medium.com, gamemeca.com and namu.wiki are blocked here, so those came through search excerpts. Owner: build the town Mir's way, "yes, with" the palette test: T91 the kit, T92 the layout from it with a preview loop and the quay across the screen, T93 as before, T94 the palette test; the rules gained a kit, an editor loop and composing for the screen; T71 shows its floors from the camera too. Since Gate 12d: T90 ~35 of 35, T59 ~25 of 40, T60 ~52 of 45 (stopped), T60b ~32 of 35, T61 ~25 of 40, T62 ~22 of 30, T63 ~25 of 35, T64 ~15 of 35, T64b ~32 of 40, T64c ~42 of 50, T65 ~45 of 45, T66 ~40 of 40, T67 ~50 of 50, T68 ~22 of 30. Archived Gate 12d's note, T90, T59–T68, Gate 13 and their Log rows (their CI cells as written, not re-read); the Parking lot cleared. |
| 2026-11-24 | T91 The town kit | DONE | ~55 | not yet read | Seven new pieces (`shed` 4x5, `cottage_a`, `cottage_b` 6x7, `loft` 4x8, `townhouse` 7x8, `townhouse_l` 7x8, `warehouse` 10x8) at 1x, lanterns on three (`cottage_a`, `townhouse`, `townhouse_l`), the slice's four copied under kit names (still 1.5x) and the Tarred Gull and farmhouse re-rendered in the village look (`render_buildings.py --kit`, about 8 min a piece here, not 3); `world.gd` reads the map's `"kit"` table, `gym_town_kit` and `tools/tests/kit.gd` (in `run_all.sh`), shot in `tools/mockups/town_kit.png`; playthrough passes locally. Departures: the ridge always runs along the footprint's long side (timber_house has no other), the gym has three rows not two (it will not fit one screen otherwise), and a new `lamp=False` switch turns the door lantern off per piece (`lantern` was never a switch). `cottage_a` and `cottage_b` share a silhouette (different roofs, walls, door, windows). |
| 2026-11-24 | Owner request: the kit in one look | DONE | ~80 (over the 40 for a request: the owner looked and chose round by round) | not yet read | Owner: the kit's pieces "dont fit a cohesive artistic style"; a contact sheet showed why (two thatch photos 4.6x apart in scale, flat photo board roofs beside modelled thatch, tarred and planked walls, the slice's four at 1.5x and softer). Owner's taps: board roofs for the work buildings, modelled as well as the thatch; the fine thatch (`thatch`) everywhere; daub and timber on every piece; one pilot first (the net loft), then "Yes" to the rest and a thinner eave. New `render_buildings.py` `board_roof` (boards ~0.3 m eave to ridge, ragged feet, a few curled, battens over the joints, `roof_age` moss on the lowest third, a thin deck sunk 0.1 m so the warp never pokes it through); the warehouse's walls and the smithy's gable in daub; the slice's four rendered from `LOOKS` at 1x under their kit names (the town's own `bld_<x>_<y>` untouched until T92). All thirteen re-rendered (~2-4 min a piece here); `kit.gd` and the playthrough pass locally; `tools/mockups/town_kit.png` re-shot and `town_kit_pieces.jpg` added. |
| 2026-11-25 | T92 The town laid out from the kit | DONE | ~78 (over the 55: the first round's zoom, a spawn list in the market, CI's two fails) | run 298 red: `spawns` (seven of the stamp's own lists within 18 of the new east gate) and `interior doors` (the farmhouse 66 steps away once its gate went); fixed (the lists step away from the gates; the farmhouse gate at (37, 43) by the lane between the warehouse and the smithy, the farmer a step aside), both pass locally; the next run read before the final message | New `tools/town.py`: eight kit buildings and the old lighthouse, four stalls, four lamps, the props, two boats on the water and the people, each a line with what it is for; the quay straight across the screen (x + y 96-99) with the basin below, the road inland from the north gate first south then straight down the screen, the market between the Harbour Warehouse (north) and the Tarred Gull (west) open to the quay and the landing, the work buildings along the north wall on the coast road east, the rampart round them (north, west, east and farmhouse gates; the farmhouse gate moved to the lane between the warehouse and the smithy). `gen_world.py` stamps it (T64b's layers, `round_houses` and the `--town` pictures went) and writes `World.KIT`; 32 unused `bld_`/`bldshadow_` renders and their anchors went. Three rounds with `town_preview.gd`, each overview viewed: round 1 the overview zoom was too close (the window's 1.5 content scale: 0.28 shows the town) and a spawn list stood on the market (lists now keep off the town); round 2 `town_view` failed 6 tiles beside the stall ends (barrels and goods there now); round 3 0 of 360. Departures: the farmhouse draws the kit's `farmhouse` (outside the town, one table line); Saltcooper's is `cottage_b` so the three lit doors stay Netmender's, Chandler's and Ropewalker's (`interior.gd` counts three); the ropewalk went and there is no nets prop (none exists); the lighthouse stays on its tile for T93; the sand blotches on the beach are T93's. |
| 2026-11-25 | Owner request: elevation and the lighthouse (planning) | DONE | ~3 | none (`.md` only) | Owner, after T92: the lighthouse belongs on a headland or a rocky island with a causeway, and elevation "can't be a cube with a texture on each side"; asked how Mir and Path of Exile do it. Answered (Mir: one flat plane, cliffs are pre-rendered objects in strips from a library of pieces, faces toward the camera, raised ground lying up-screen, cells under the face unwalkable; PoE: 3D modules with matching edges, as far as known from outside). New cards: T93 keeps the boats and shore (the lighthouse moved out), T93b the rock kit, T93c the headland and the lighthouse. |
| 2026-11-26 | T93 The harbour's boats and shore | DONE | ~80 | CI not read yet (see the PR) | `render_props3d.py` `@rowboat`/`@fishing_boat` (lofted clinker hulls, `hull_point`/`lap_hull`; props `e` and `@` in `maps.gd`); `tools/town.py` BOATS: three rowboats drawn up on the landing, two fishing boats moored off the quay (the hand-drawn `ship` stays for the province's wrecks); the shore: `ground.gdshader` `shore_calm`/`shore_warp` (Saltmere's `"splat"`): the water line comes from a lookup that hardly wanders and water never competes with land, so no islands. Departures: boats are one-tile props (hulls overlap neighbours; only the centre tile is solid); no jetty exists, so both fishing boats lie at the quay; `town_harbour.png` is 1440 px wide, 256 colours; the lighthouse stayed as it was (T93c's, after the owner's move). |
| 2026-11-26 | T93b The rock kit | DONE | ~62 (over the 50: three render rounds, see notes) | local: `rocks` PASS; CI see the PR | New `tools/render_rocks.py`: 22 pieces (land and `shore_` sets: runs along x and y of 2 and 4, outer and inner corner, two ends, steps, two boulders), faces built as meshes from a base line and a 128 px (2.66 m) height with `dark_rock_02`'s displacement, fixed strata and per-piece noise faded out at joins; footprints found by casting the camera's rays at each model, stored as `rockfoot_<id>` in `data/props.gd` ANCHORS (departure: the card named only anchors; the mask and frame offset had to live somewhere generated); `world.gd` `place_rocks`/`build_rock`, `add_building`'s `steps` (the columns over a stair sort behind the footprint, so the hero climbs over it) and a guard for footprints with empty columns; `gym_rocks` (written by a one-off script from the footprints and `chain()`), `tools/tests/rocks.gd` in `run_all.sh`, `tools/mockups/rock_kit.png`. Choices: the stair stands out in front of its face as set stones (a cut-in stair hides behind its right cheek from this camera), so `steps` is 6 long with the flight at its right; a shore stair's foot stands in the sea. Three looks (the One Look rule allows two): the first showed join seams, potato boulders and a framing that cut off the hero; the second showed the faces' shadows falling on the raised ground behind them; the third confirmed the fixes (shadows kept only on the low side of a face, no end caps, faces overlapping 2 cm at joins). |
| 2026-11-26 | Owner request: closing the gap to Mir's terrain (planning) | DONE | ~5 | none (`.md` only) | Owner, after T93b, with four Mir 2/3 shots: how to close the gap. Read from the shots: rock as mass (fractured blocks, boulders, deep crevices, outcrops above the lip), light grey stone lit hard, edges that wander, faces 4-5 heroes high, free-standing crags on the plains, shrubs and creepers at lips and feet; T93b has a flat dark sheet. New cards T93d (rock kit v2 from Poly Haven's CC0 rock scans: smugglers_cove for the shore, verdant_trail for the land; variants; wandering plan) and T93e (tall 256 px set, crags and outcrops, dressing), both before T93c; the wild ground's look to the Parking lot. |
| 2026-11-27 | T93d Rock kit v2: scanned rock | DONE | ~38 | local: `rocks` PASS; CI see the PR | `render_rocks.py`: a scan library built once (`build_library`: decimated to ~15k faces, greyed with a Hue/Saturation node since the scans are brown, cavity AO, moss on upward ledges, a wet weedy foot for the shore set), rocks stacked in three `TIERS` in front of the displaced sheet (pushed back 45 cm, wandering up to 0.4 tile inward between joins), each cut just behind the sheet so nothing shows on the raised ground; three `JOIN_STONES` at every join, cut at the join plane, so chains meet in one stone; three variants of every run (`rock_<id>_<n>`, `world.gd` picks by tile; one footprint, the union); `--preview` (LIGHTS against the netmender cottage; chose "hard": sun 4.5, sky 0.35). Departures: the card's scans mostly aren't rocks (coast_rocks_02/03 and the coastal cliffs are 20-90 m strips, coast_land_rocks and rock_09 flat, mountainside an open shell that rendered as shards, coast_rocks_04 missing): used `boulder_01`, `rock_07` (both sets) and `coast_rocks_05` (shore). Looks: the preview twice (the first showed brown shards, the second rocks standing behind the face), the gym once. Left for the owner's look: a dark band of sheet behind the front rocks along parts of the lip, the plan's wander is subtle, the steps and boulders as T93b's. Also: PR #137 merged without its planning commit (GitHub took the T93b commit), so T93d started from a main without its card; the planning commit is cherry-picked here. |
| 2026-11-27 | T93e Tall faces, crags and outcrops | DONE | ~95 (over the 50: ~2 h of renders run three times, the gym rebuilt, four test runs) | local: `run_all.sh` passes (the rows shown; `rocks` PASS); CI run 313 green | Started by merging PR #138 (T93d, green) on the owner's word. `render_rocks.py`: the tall set `tall_<id>` (all nine cliff pieces of both sets at 256 px, `H_TALL`, five `TIERS_TALL` courses of rock), `step_down`/`shore_step_down` (the lip falls from 256 to 128 px over a shoulder: a cross face would look away from the camera), six crags and four outcrops (`build_crag`: the land scans are wider than tall, so each stone is a scan stood on end, stretched at most 1.35, stacked; solid by vertical rays like boulders), dressing on every piece (library plants from `build_plants` on lips and feet; `drape()` creepers, barnacles and wrack). Departures: the sheet behind the rocks is greyed by `dress` like the scans (the tall faces showed mostly the dark sheet; it was T93d's open "dark band"); the 128 px set re-rendered with the dressing and grey sheet (footprints unchanged); stairs' footprints take a tread hit within 15 cm behind a stone's own side, and the cell behind the top step is walkable (the tall stair broke without both); boulders and crags no longer have their shadows cut into strips by the cliffs' column rule (T93b's boulders had it too). `gym_rocks` rebuilt by a one-off script round one coast (72x78: T93b's chains, the tall plateau stepping down, a tall bluff, the tall shore, the shore step down, the crags in front; the sea down-right of the shore chains). `rocks.gd`: 52 pieces, the tall plateau checked, the step down deeper at its tall end, a hero behind `crag_f` gets the window, two views as one sheet (its old `await` in `_process` ended the main loop). Looks: three render sheets (a faceted top-heavy crag, tall faces of dark sheet, dressing too small: all fixed), the shot, a crop of it (the shadow strips). |
| 2026-11-27 | T93c The headland and the lighthouse | DONE | ~72 | local run_all.sh all pass; CI: see the PR | `tools/town.py` `POINT`: a raised point south of Saltcooper's from the shore set (end_l, steps, corner_out, run_y4, end_r) with two shore boulders, its faces in the sea toward the camera, a cove east of it; the causeway of set stones from the quay's east end down the basin's east side (the basin's edge moved from u -10 to -14, two boats moved clear) and along the faces' foot to the stair, up onto a packed ledge round the lighthouse; the map's `"rocks"` table from `World.ROCKS`. Headland, not islet (decided from the camera: the islet's back would meet the water at the top's own level with no face, and the beach behind joins the point naturally). The lighthouse a kit one-off (`render_buildings.py`: rubble stone under a worn limewash, gallery on a corbel ring, glazed lantern room, lead dome), its lantern a night lamp; the old `bld_148_239` gone. Three preview rounds (logged): the first wash read as black blotches and a 1-tile channel beside the causeway broke into pools (both fixed), the second left the lantern out of frame (the point shots now zoom 0.48 from the point's top; a third shot and a fourth look, logged). The lantern's glow sorts at the footprint's front (at its own height the tower hid it; checked on a crop of the midnight shot). Spawns kept stable (`KEEP_Z`). Over the 50 budget by about 22 calls (the renders and the preview rounds). |
| 2026-11-28 | T94 One palette over the screen (a test) | DONE | ~40 | local: `run_all.sh` all pass; `perf_render` 247 draw calls / 62 MB with `palette_mode` 2 in the save (the shader adds one fetch; I did not confirm the test reads the save); CI: see the PR | `tools/gen_palette.py`: median cut (weighted, 5-bit buckets) of the `screenshots.gd` tour's world shots (HUD strip cropped; 19 M pixels; no Hollow Deep or wilds shot in that tour beyond `w_woods`, so redo it when the tour has them) to 256 colours, written as `tiles/palette_lut.png` (32³ cube as 1024×32, `x = b*32+r`, `y = g`; its `.import` is committed lossless, `.gitignore` exempts it, since the project default is VRAM-compressed and would corrupt the lookup). `lighting.gdshader`: `palette_mode` 0/1/2 after the grade, nearest lookup, 4×4 Bayer (arithmetic, no arrays) ±1/20 before it. `inv.palette_mode` is in the save; dev menu gets a Look tab (Palette: off / on / on with dither). Sheet `tools/mockups/palette.png`: on, the market looks flatter and slightly posterised with banding on the cobbles, the dither softens that; the dark Warrens lose the most (few palette entries cover its dim range). Not tested on a phone. |
