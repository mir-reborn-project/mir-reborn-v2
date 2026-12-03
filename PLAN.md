# Mir Reborn — build plan

Read this file at the start of every session, after CLAUDE.md. It says what to
build next and how much effort a session may spend. **Economy of usage is the
first priority: a small finished task beats a large unfinished one.**
Finished milestones and older Log rows are in `PLAN_ARCHIVE.md`. Do not read
it unless a card points you there (gate reviews may grep it).

## Next session (the owner's instruction; rewritten at the end of every session)

- **Before starting:** check that this session's pull request (T106) has a green CI check, then merge it (never a red one); its "Style check" step on the summary page should read "all in range" or list only what the push changed. Then open the web build on itch.io (or, for the phone, Actions → Build Android APK → Run workflow on `main`, then install the APK from the `dev` release) and play for ten minutes, using the dev menu to reach anything far away: Gate 13c's line in the queue says what to look at.
- **Model:** top model
- **Paste this as the first message:**

  > Gate 13c review. Read PLAN.md and run the review. Open a pull request when done. My play notes: <owner fills in>

- **No side card for now:** T69 is in (PR #145).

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
   closed), `ccr-9f1aacbd-tk8w7d` (T94's first copy, PR #141, closed at
   Gate 13b), and every
   branch with no history in common with `main` (`git merge-base` fails:
   sessions of 2026-11-14 and 15). Never do a task that
   a Log line on any unmerged branch already reports as DONE, or that an
   open pull request already does: tell the owner to merge it (T51 was
   built twice on 2026-11-21 while its first pull request waited, and T94
   twice on 2026-11-28 while PR #141 waited).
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

- **Which cards.** At Gate 13b (owner: the look fixes on the main line,
  the supply run beside them): T69 may run beside the Gate 13b fixes
  (T94b–T100c); nothing else. A gate may mark cards that can run side by
  side; no card after a `GATE` starts before that gate's review.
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
  reads. *Final*: held to the slice's look (see "The slice"). Both are
  held to STYLE.md (see "Style"). Until Gate
  12d only work inside the slice could be final; the owner passed the
  slice there, so any art card may be `final` now.
- **The v0.1 fence.** No new maps, zones, building kinds or game systems
  outside the v0.1 box below (the gyms in T36 are test maps, not content).
  An idea outside it goes to Later under "v0.2", one line.
- **No subagents, no web search, no artifacts, no long explanations.**
  One exception (owner, 2026-12-03): the art lead, once per draft sheet,
  as "Style" says.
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

## Side project: effects (owner, 2026-12-02)

Strike and spell effects are designed beside the main line, in files of their
own, so the two never conflict:

- **Its files.** An effects session is an owner request that touches only
  `EFFECTS.md`, `tools/fx/` and `tools/mockups/effects_*.png`. It never edits
  this file, CLAUDE.md, game code or data. Main-line sessions never edit those
  three. Its record is EFFECTS.md's comparison log, not this file's Log.
- **No CI.** CI already skips a push that changes only docs and `tools/`
  (`build.yml`'s `paths`), so an effects branch never builds or publishes over
  the main line. Its pull requests have no check; merge them any time, in any
  order with the main line's. Keep that rule in `build.yml`.
- **Not main-line work.** Step 2's check passes over effects branches and pull
  requests, and "Next session" never names one.
- **Into the game.** An effect reaches the game only as a card in the queue,
  written at a gate from EFFECTS.md (Later: "Spell effects").
- **To start one:** "Read PLAN.md and EFFECTS.md, then <what to change>.
  Effects side project: its files only." `tools/fx/README.md` says how the
  mock-ups are redrawn.

## Stop rules (the brake on runaway usage)

Stop work at once if any of these happens:

- the same failure survives **2** fix attempts;
- the task has taken about its card's budget in tool calls (**40** where
  it names none) and is not at the verify step;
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
     the web build on itch.io (or, for the phone, Actions → Build Android APK → Run workflow on `main`, then install the APK from the `dev` release) and play for ten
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

## Style (owner, 2026-12-03)

`STYLE.md` and its board (`tools/mockups/style_board.png`, approved by the
owner as drawn) are the look every piece of world art is held to: rendered
in Blender from photographed materials, worn and muted, one sun, real size;
nothing painted in code or drawn by hand. Owner: "a whole lot of work
happens before I see its not right", so from T101 every sheet of new art
passes two checks before it is sent to the owner:

1. **The art check.** `python3 tools/style_check.py <the new PNGs>` against
   STYLE.md's ranges; an OUT piece is fixed or named in the sheet's tap
   question, never sent silently. CI lists what a push puts out of range on
   its summary page ("Style check"; it never fails the run).
2. **The art lead.** The `art-lead` agent (`.claude/agents/art-lead.md`)
   gets the sheet, which shows the board's Yes row beside the draft, and
   answers PASS or REVISE with at most five fixes, each naming a STYLE.md
   rule. On REVISE the session fixes them in one more draft round and
   sends that to the owner whatever the second verdict (one send-back at
   most, so it never loops). Both verdicts go in the Log beside the
   owner's answer. It judges look only, never the card's choices; the
   owner has the final say.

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
and its fix (T90), Mir's scale's engine and province (T59–T68), Gate 13
and its fixes (T91–T94) are in `PLAN_ARCHIVE.md`.
T31 (forge glow) is a tweak: the owner sets the light in the dev menu
(Lights tab) and pastes the Copy lines into a tweak session. T32 (people
at home) waits in Later until after the slice (owner, Gate 8).

Gate 13b, 2026-11-28 (the owner played the web build from a new save,
not yet the phone; three rounds of tap questions over T93c's and T94's
sheets): the town's buildings pass. Owner: "Building style and
positioning is great"; "Details good". Three things next: "the town needs
a better looking perimeter" (a wooden rampart, rendered, chosen over a
low stone wall or none); "The sea meeting the land need a lot more
attention" (all four offered: the quay's edge, the beach's edge, the
water itself, the black past the map's edge); "The cobbles are great but
thought is needed as to what areas would and should be cobbled". The
rocks: "Good upgrade, needs more work for a more seamless look. Im not
after perfection in an isometric game but a better blend"; "Rock stairs
need to be done again, stairs following face not as if carved from
protrusion"; "Lighthouse should be twice the [size] and on an actual
peninsula headland possibly island with causeway". So the province's
crags wait for the blend (Later). The palette: "Couldnt tell much of [a]
difference. Possible user issue": not the owner's; the merged T94 reads
its lookup from the PNG file, which an exported build doesn't hold, so on
itch.io and in the APK it never loaded (T94b). Play: both mouths found,
the walk right (kept); no stutter or long loads in the web build;
levelling and how the grounds toughen not judged (not played up from
level 1: Gate 14); the spread of monsters "feels fun but not like mir. I
dont mind the poe packs" (kept). Recorded, "No rush to implement this but
needs to be recorded": native creatures near town to level the first few
levels on, repeatable trade quests for their meat and skins, and
gathering such as tree chopping (Later). Order (owner): the look fixes on
the main line and the supply run (T69) beside them, then Gate 13c, then
the dungeons (T70–T73). PR #141 (T94's first copy) closed on the owner's
word.

### Gate 13b fixes — the town's edges and the rocks

Judge the look at **1920×1080**:
`xvfb-run -a -s "-screen 0 1920x1080x24" <godot> --resolution 1920x1080 …`,
and follow "Places made for the camera". The main line runs in this
order (T100 needs T96's sea past the map's edge and T99's pieces); T69
may run beside it ("Side by side"). Budgets are sized from Gate 13's
run, where the art cards took 1.2–1.9× theirs (T93e 95 of 50): renders
and preview rounds are where the calls go, so keep to the rounds a card
names.

The town before anything else (owner, 2026-12-01: "Lets finish the town
before we do other things"): the main line runs T94b–T100c, the style
gate (T101–T102, owner, 2026-12-03: "Before") and Gate 13c before the
dungeons; nothing is moved ahead of it.

**A draft first, then the full set once** (owner, 2026-12-01; T97–T100,
which render new art). Before its full set a card renders the few pieces
its "Draft" line names, at 8 samples (`RENDER_DRAFT=1`; 32 otherwise: the
first card to need it adds the switch to `render_buildings.new_scene`,
whose scene `render_rocks.py` uses too), places them in the gym or
the town, and shoots them from the game camera at 1920×1080: one sheet
`tools/mockups/<card>_draft.png` (the card's one look before its final
one). From T101 the sheet passes the art check and the art lead first
("Style"). The session sends the sheet to the owner with one or two tap
questions and waits for the answer; the answer goes in the Log. A "no"
means another draft round, never a full render. Then the full set renders
once:
- **on Kaggle's GPU** when `tools/kaggle_render.py` is on `main` (PR #149)
  and the owner has done its one-time setup: the session commits its
  scripts and pushes its branch, then gives the owner the two lines to set
  in the notebook, `COMMAND = "python3 tools/<script> <args>"` and
  `BRANCH = "<the session's branch>"`; when the owner says it has run, the
  session fetches the `kaggle-render-*` branch the run's log names, checks
  its renders and merges it into its own branch. The first card to use it
  logs Kaggle's time beside the CPU's (`run_x4` 38 s, `tall_run_x4` 79 s);
- **here on the CPU** as before otherwise, or if the Kaggle run fails.

- [x] **T94b The palette in exported builds** — model: Sonnet (budget 20)
  — `sketch`
  - Why: Gate 13b: the owner "couldn't tell much of a difference" in the
    web build. `main.gd` reads `tiles/palette_lut.png` with
    `FileAccess.file_exists` and `Image.load_from_file`, and an exported
    build holds only a PNG's imported version, never the file, so on
    itch.io and in the APK the lookup is never set.
  - Load it as a resource (`preload`), its `.import` committed lossless
    (`compress/mode=0`, no mipmaps) and kept by an exception in
    `.gitignore` (`!tiles/palette_lut.png.import`), as PR #141 did. CI's
    web job deletes every `.import` and imports again with its lossless
    defaults, so the web build stays exact too.
  - Test: new `tools/tests/palette.gd` (in `run_all.sh`): the preloaded
    texture's image is 1024×32 and uncompressed, and eight cells equal
    the PNG's own pixels (read with `Image.load_from_file`, which works
    where the tests run). `PASS palette`. All tests pass.
  - Images: none (nothing new on screen; the owner tries the toggle in
    the web build at Gate 13c).
  - Files: `main.gd` (the lookup's lines), `tiles/palette_lut.png.import`,
    `.gitignore`, new `tools/tests/palette.gd`, `tools/tests/run_all.sh`,
    `CLAUDE.md` (the `lighting.gdshader` line).

- [x] **T95 The town's ground by use** — model: top model (budget 50) —
  `final`
  - Why: Gate 13b: "The cobbles are great but thought is needed as to
    what areas would and should be cobbled." Today `tools/town.py`
    cobbles the market, the quay, the whole road inland and the causeway;
    the coast road east and two lanes are dirt, the rest grass and the
    landing's sand.
  - `tools/town.py`: the town's ground as a hand-written list of areas,
    each with what it is for, like the buildings: cobbles only where
    carts, barrels and crowds wear the ground hardest (the quay where the
    boats unload, the market, the road's last stretch into it); packed
    earth for the road inland above that, the coast road and the lanes,
    worn to grass at their edges; a trodden path from each door to its
    street; earth or soil in the yards and before the smithy; sand at the
    landing; the causeway's set stones as now. Today's grounds only
    (grass, dirt, cobble, sand, soil); `"splat"` and the decals tuned
    where a border reads wrong.
  - The editor loop (`town_preview.gd`): at least two rounds, each
    overview viewed (as T92).
  - Test: `town_view` passes; all tests pass.
  - Images: the town zoomed out and the market and the road inland at
    1920×1080 by day, one sheet `tools/mockups/town_ground.png`, viewed
    once.
  - Files: `tools/town.py`, `tools/gen_world.py`, `data/world_saltmere.gd`,
    `data/maps.gd` (`"splat"`, `"decals"`), `tools/mockups/town_ground.png`.

- [x] **T96 The water's edge** — model: top model (budget 60) — `final`
  - Why: Gate 13b: "The sea meeting the land need a lot more attention."
    The owner picked all four offered: the beach's edge (sand meets the
    water in a flat line), the water itself (one dark colour with
    blotches, no shallows), the black past the map (zoomed out, the sea
    stops at the province's south edge), and the quay's edge (T97).
  - The water (`water.gdshader`, `world.gd` `build_water`): shallows
    lighter and clearer over sand near land, deepening to today's dark
    further out (the distance to land baked at load, into the water
    mesh's vertex colours or a small texture); a foam line along every
    shore that laps in and out slowly and breaks into pieces, strongest
    on the open sea, faint in the basin; today's blotches go if they are
    what reads as blotches. The sand (`ground.gdshader`): a wet band above
    the water line, darker and glossier, its top following the foam's
    reach. The tide line: wrack and shingle along the landing and the
    strand, as decals (rendered like T93e's dressing, or `gen_tiles.py`).
  - Past the map: the water mesh runs on past the province's edges where
    they are sea (the south edge and the sea's ends), far enough that no
    black shows in `town_preview.gd`'s zoomed-out overview.
  - Test: all tests pass; `perf_render`'s town spots under 400 draw
    calls.
  - Images: the landing and the basin at 1920×1080 by day and at
    midnight and the town zoomed out, one sheet `tools/mockups/shore.png`,
    viewed once.
  - Files: `water.gdshader`, `ground.gdshader`, `world.gd`
    (`build_water`), `data/maps.gd` (`"splat"`, decals),
    `tools/gen_tiles.py` or `tools/render_props3d.py` (the tide line),
    `tiles/`, `tools/mockups/shore.png`, `CLAUDE.md`.

- [x] **T97 The quay wall** — model: top model (budget 65) — `final`
  - Why: Gate 13b: the quay's edge: its cobbles run straight into the
    water. A harbour's quay stands on a wall of dressed stone, its face
    to the water, which here is toward the camera.
  - Kit pieces made with the rock kit's machinery (`tools/render_rocks.py`:
    its camera, sun and passes, footprints by raycast, `JOINS`/`chain()`,
    variants) in the town's look: courses of dressed granite (a CC0 Poly
    Haven stone texture or scan), long coping stones along the top, iron
    mooring rings and a few bollards, a dark wet band with weed and
    barnacles at the waterline; the top about 1.2 m over the water.
    Pieces: runs straight across the screen along the quay's line (x + y
    constant: the rock kit's runs along x or y would zigzag there), the
    turn down the basin's east side (seen edge on from this camera: a
    coping and a wet foot), ends, and a flight of steps down to the water
    that follows the face (the owner's rule for stairs, Gate 13b).
  - `tools/town.py`: the quay's front and the basin's sides chained from
    the pieces (the causeway's water side too if it reads better); the
    fishing boats moored against the wall; the landing stays a beach.
  - Draft: a straight run, the turn down the basin's side and the steps,
    in place on the quay (`tools/mockups/quay_draft.png`).
  - Test: `rocks.gd` covers the pieces (faces solid, the quay walkable to
    its edge, the steps walkable to their last tread above the water);
    `town_view` passes; all tests pass.
  - Images: the quay from the market and the basin at 1920×1080 by day,
    one sheet `tools/mockups/quay.png`, viewed once.
  - Files: `tools/render_rocks.py`, `tiles/saltmere/` (new files),
    `data/props.gd`, `tools/town.py`, `tools/gen_world.py`,
    `data/world_saltmere.gd`, `data/gyms.gd`, `tools/tests/rocks.gd`,
    `tools/mockups/quay.png`, `CLAUDE.md`.

- [x] **T98 The rampart round the farm** — model: top model (budget 70) — `final`
  - Draft rounds 2-5 (owner, 2026-12-01, over `tools/mockups/rampart_draft2.png`-`rampart_draft5.png`): round 2 (the
    line round the farm, dark timber, regular stakes, the gate of stakes and rails): "Would like to see the wall on a
    small rampart, if there is a dyke it needs to be on the outside. The corners need a rudimentary tower or just a
    viewing platform. Doesnt need to be tall." Round 3 (a 0.6 m bank, no ditch, corner platforms): "Add a ditch
    outside" (and, past the budget, "Carry on now"). Round 4 (the ditch outside: behind the north and west walls,
    toward the camera on the east wall, its own pieces): "Why does the base of the palisade look jagged?" (the stakes'
    shadow and a dark ditch floor meeting the map's ground in a ragged band). Round 5 (the ditch shallower and
    lighter, the skirt wider and smooth): "Yes, render it".
  - Why: Gate 13b: "the town needs a better looking perimeter"; the owner chose a wooden rampart, rendered.
    Draft round 1 (2026-12-01, `tools/mockups/rampart_draft.png`: grey split stakes on today's `W` line, a gate with a
    shingled roof and open board leaves): no. Owner: "Too close to the houses and not a consistent design"; asked
    again: the rampart "maybe on the outside of the farm area"; inconsistent: the wood against the houses, the stakes
    too irregular, the gate against the fence, and "No blocks whatsoever". Then (owner, 2026-12-01): "Redo T98 next".
  - Kept from round 1 (PR #153): `render_rocks.py` `RAMPART` (`build_rampart`: stakes `PER_TILE` to a tile, two rails,
    a grassed bank with nettles, tufts and stones, the noise fading at joins; footprint by tile, `'o'` an opening),
    `world.gd` (`'o'` walkable and sorted as the piece; `rocklantern_` lit at night as T90's), `town.py`
    `rampart_pieces()` (the chain), `town_preview.gd` (`town_gate`, `town_east`, `$SHOTS`).
  - The line (`tools/town.py`): the rampart closes the town **and the farm north of it** (the hedged fields and the
    farmhouse, town tiles x 4-41, y 22-42) and runs outside them, or in place of their outer hedges: up the west side
    from the landing's beach, along the north past the fields, down past the fields' east hedge, then round the
    open strip east of them (x 42-59) and down the east side to the shore. No building within 2 tiles of it (3 where a
    door faces it). Gates where today's roads cross it, each a line in `GATES` with what it is for: the road inland
    (the north gate, where it leaves the fields at x 20-24), the lane to the west, the coast road east, and the roads
    north (y 19-21) and east (x 60-62) where the line meets them (the line may take a road inside rather than cut it).
    The farmhouse gate and the wicket go (the farmhouse is inside). Today's `W` line (y 43, x 6 and x 58) goes: its
    tiles become the ground beside them (`GROUND`), so the north row of houses backs onto the farm. "No blocks
    whatsoever": no `W` left in Saltmere, its block in `data/maps.gd`, the `palisade_*` textures and
    `gen_tiles.py palisade` go. Spawn lists inside the line move out past it (`gen_world.py`: the fox list at town
    (29, 24) is in the fields). The editor loop (`town_preview.gd`): at least two rounds, each overview viewed.
  - The look (`render_rocks.py`): one build, in the town's wood. The stakes, rails, posts and gate in the houses' dark
    timber (`render_buildings.py`'s `timber_dark`: the town's `weathered_brown_planks` at its darkness, not greyed).
    Regular stakes: one height (1.8 m), upright, evenly spaced, the same split section and axe point; only the grain
    and a little tone vary (no leaning, broken, missing or patched stakes); variants differ in grain, tone and the
    bank's dressing. The gate built like the fence: its posts two taller squared stakes of the same timber, its two
    leaves panels of the same pointed stakes on the same two rails, swung open, a plain lintel beam of the same
    timber, no roof; the lantern on its post as before. Pieces: runs along x and y (2 and 4 long, 3 variants),
    the corners the line needs, ends at the shore, gates along x and y; lengths alternate so no run stands beside
    itself.
  - Draft: the whole set at 8 samples (`RENDER_DRAFT=1`, a few minutes here), so no `W` shows, on the new line: the
    north gate from the road inland, the west gate from the lane, and the town and farm zoomed out, one sheet
    `tools/mockups/rampart_draft2.png`, sent with one or two tap questions; a "no" means another draft round. Then the
    full set renders here on the CPU (owner, 2026-12-01: "Render here").
  - Test: `rocks.gd` `check_rampart` (as `check_quay`): every rampart piece in Saltmere's table placed, `'#'` solid,
    `'o'` walkable, each gate passed from outside to inside; no `W` in Saltmere's rows; `gen_world.py`'s game checks;
    `town_view` passes; the playthrough leaves by the north gate (it prints the gate tile it crossed); all tests pass.
  - Images: the north gate from the road inland and the town and farm zoomed out at 1920x1080 by day, one sheet
    `tools/mockups/rampart.png`, viewed once.
  - Files: `tools/render_rocks.py`, `tiles/saltmere/` (new `rock_rampart_*`/`rockshadow_rampart_*`, `palisade_*`
    gone), `data/props.gd`, `tools/town.py`, `tools/gen_world.py`, `tools/gen_tiles.py` (the palisade goes),
    `data/world_saltmere.gd`, `data/spawns.gd`, `data/maps.gd`, `world.gd` (if needed), `tools/tests/rocks.gd`,
    `tools/tests/playthrough.gd`, `tools/tests/town_preview.gd`, `tools/mockups/rampart_draft2.png`,
    `tools/mockups/rampart.png`, `CLAUDE.md`.

- [x] **T99 Rock kit v3: the blend and stairs along the face** — model:
  top model (budget 75) — `final`
  - Draft rounds (owner, 2026-12-01/02, over `tools/mockups/rock_kit4_draft.png`-`rock_kit4_draft6.png`; round 7 not
    kept): round 1 (the lip's turf, the foot's skirt, a flight along the face of set stones; the tone rows): "Stairs:
    rougher stone", tone c. Round 2 (rough set stones): no; asked: carve them from the face, fewer bigger slabs, a
    shorter and narrower flight, less contrast (all four). Round 3 (one slab a step in the face's rock): "Nearly there,
    now it needs the same texture as the surrounding rocks". Round 4 (the scans' photo on the slabs): "These look
    placed, not carved. Why is the texture not matching?" (the rocks round them are photoscans; code-built slabs can
    only wear a flat patch of that photo). Round 5 (each step carved from a scan): "Now the plinth that the stair sit on
    needs to be softened", with boulders or the cliff "a continuous dappled texture". Round 6 (both: boulders along the
    plinth, the sheet in the scans' stone): "The top step needs to return to the cliff in a more natural way, a long
    shallow gradient". Round 7 (a ramp from the top step up to the lip): "Go back one that is not what I meant at all.
    Go back to the previous render and leave it like that." Rendered as round 6, here on the CPU (owner: "Carry on,
    render here", past the budget).
  - Why: Gate 13b: "Good upgrade, needs more work for a more seamless
    look. Im not after perfection in an isometric game but a better
    blend." "Rock stairs need to be done again, stairs following face not
    as if carved from protrusion."
  - The blend where a piece meets the map: at its lip the raised ground
    is the map's own, so the piece's top gives way to it (soil and tufts
    over the edge, no band that reads as another ground: T93d's dark band
    of sheet gone everywhere); at its foot scree, soil and grass spread
    half a tile to a tile onto the lower ground and fade into it, the
    contact shadow soft; its tone (the rock's grey and its crevices)
    chosen in `--preview` rows beside the slice's cottage on the map's own
    grass and sand.
  - Stairs: every `steps` piece (land, shore, tall, tall shore) again as
    a flight that follows the face: it climbs sideways along the face
    from the foot at one end to the lip at the other, its treads cut into
    the rock or set against it, nothing standing out in front; walkable
    from foot to top (footprints by raycast, as now).
  - Draft: a land run and a shore run with the new lip and foot, and one
    new stair, in `gym_rocks`, with the `--preview` tone rows on the same
    sheet (`tools/mockups/rock_kit4_draft.png`).
  - All pieces re-rendered (~2 h on the CPU); `gym_rocks` and the headland's chain
    (`tools/town.py` `POINT`) re-laid where footprints change.
  - Test: `rocks.gd` passes (the new stairs climb; the 10% rule on the
    plateaus); `town_view` passes; all tests pass.
  - Images: `tools/mockups/rock_kit4.png`, the gym from `rock_kit3.png`'s
    two views, viewed once.
  - Files: `tools/render_rocks.py`, `tiles/saltmere/rock_*` and
    `rockshadow_*`, `data/props.gd`, `data/gyms.gd`,
    `tools/tests/rocks.gd`, `tools/town.py`, `data/world_saltmere.gd`,
    `tools/mockups/rock_kit4.png`, `CLAUDE.md`.

- [x] **T100 The island out at sea, its jetty and stair** — model: top
  model (budget 70) — `final`
  - Second run DONE 2026-12-02 after six draft rounds (owner, over
    `tools/mockups/island_draft.png`-`island_draft6.png`): round 1 (the
    stair down the south face): "Stair on the east face", the timber "Dark,
    as now". Round 2: "Boardwalk is needed to continue passage from top of
    stairs to front door. The back of the island doesnt look right. Scale
    seems off, no cliff face from behind" (asked: a rocky rim and deep water
    behind, a rendered boardwalk, carry on past the budget). Round 3 (the
    boardwalk down the tower's side and along its front): "Straight to the
    door", "Raise it on posts", "Wider, lighter planks". Round 4: "There
    needs to be some continuity in the way the stairs turn the corner and
    meet the house". Round 5 (one rail round the corner): "it stops to
    short of the step. It should probably wrap around the entire island. If
    it overlaps the stairs going up then maybe just three sides" (asked:
    hugging the tower). Round 6: "Yes, render it".
  - First run STOPPED 2026-12-02 after six draft rounds (owner, over
    `tools/mockups/peninsula_draft.png`-`peninsula_draft6.png`): round 1
    (a peninsula and an island side by side, a 25 m round tower on T99's
    tall shore faces): "B Island", and "If the tower was square would it
    fit the tile base more accurately?" (yes: a building blocks its square
    of tiles and sorts by its front corner). Round 2 (a square tower):
    "square base (slight rounding on the corners) then the original
    lighthouse on top", and "a central set of stairs in the interior that
    take you up to the light room" (T100b). Round 3 (a 12 m square base,
    T93c's tower on its roof): "The square section need to be a single
    story high". Round 4 (one storey, the round tower on its railed roof):
    "Have the brick transition from square to conicular without a flat
    deck area". Round 5 (one wall sweeping from square to round): "Make
    the top section hexagon, focus on the transition, if it doesn't look
    right then add details that disguise the transition". Round 6 (the
    storey cut back in sloping planes, a spire's broaches, to a six-sided
    tower; six-sided gallery, lantern and lead dome; 24.5 m): "Now move the
    whole thing further out to the sea. Scrap the causeway, we can have a
    boat row the hero out to the island. There needs to be a wooden stair
    going down to a sea level jetty on the side." Asked: "Grow the map
    south" (over cutting the shore back) and "Stop, write cards".
  - Kept from the first run: `tools/town.py` `HEAD` (the island: T99's
    tall shore faces on its south and east sides, its north and west sides
    a low rocky shore with no face, the channel, the ledge, the lighthouse
    6x6 at (65, 67), `WAY_OUT`); `render_buildings.py` `lighthouse()`
    (round 6, `LH_TALL`), rendered at 8 samples; `town_view.gd`'s "to the
    tower" route; `town_preview.gd`'s `town_head` and `town_point` (from
    the causeway).
  - The map grows south (owner): about 24 rows of sea added under the
    province's south edge (Saltmere 256 wide, ~280 deep), so the island
    stands about 10 tiles off the shore; `tools/gen_world.py` writes them
    (sea, with T96's `sea_past` on past the new edge) and `tools/town.py`
    stamps the island there (the town's stamp reaching below its 80 rows);
    the minimap and the tests that read the map's size follow.
  - The island moved out in `tools/town.py` (its tall faces toward the
    camera; the tower's strip, ~37 steps of x + y up-screen of it, on sea,
    as now). The causeway goes (its set stones down the basin's east side;
    the quay wall ends the basin as it needs). Until T100c's boat the
    island has no way in.
  - The wooden stair and the jetty (owner): rendered in the houses' dark
    timber (`render_buildings.py`'s `timber_dark`, as T98's rampart), a
    stair down the island's side along its face (the owner's rule for
    stairs, Gate 13b) from the ledge to a plank jetty on posts at the
    water's level, where the boat comes in; walkable from the jetty to the
    ledge (footprints by raycast, as the quay's steps).
  - The lighthouse (round 6) rendered once at full quality, its lantern
    lit at night as now.
  - Draft: the island in its new place with the stair and the jetty at 8
    samples, from the town's main view (`town_head`) and from the quay
    (`tools/mockups/island_draft.png`), sent with one or two tap questions.
  - Test: `rocks.gd` (the stair walkable from the jetty to the ledge);
    `town_view` (the jetty, the stair and the ledge in front of the
    tower); all tests pass.
  - Images: the island by day and at midnight at 1920×1080 and the town
    zoomed out, one sheet `tools/mockups/island.png`, viewed once.
  - Files: `tools/gen_world.py`, `tools/town.py`, `data/world_saltmere.gd`,
    `data/spawns.gd` (if lists move), `data/maps.gd`, `world.gd` (if the
    map's size needs it), `tools/render_rocks.py` or
    `tools/render_props3d.py` (the stair and the jetty),
    `tools/render_buildings.py`, `tiles/saltmere/`, `data/props.gd`,
    `tools/tests/town_view.gd`, `tools/tests/rocks.gd`,
    `tools/tests/town_preview.gd`, `tools/mockups/island.png`, `CLAUDE.md`.

- [x] **T100c The boat out to the island** — model: Sonnet (budget 40) —
  `sketch`
  - Why: the owner over T100's draft: "Scrap the causeway, we can have a
    boat row the hero out to the island."
  - A boatman by the quay's steps (a townsfolk set, clickable like the
    merchant: `NPC_TYPES` and `shop_npc_at`'s pattern): tapped, the hero
    walks to him and he offers the trip; yes, the screen fades and the hero
    stands on the island's jetty beside the moored rowboat; the boatman on
    the jetty rows him back the same way. Mir's way: no voyage on screen.
  - Test: new `tools/tests/boat.gd` (in `run_all.sh`): tap the boatman,
    out to the jetty, back to the quay; `PASS boat`. All tests pass.
  - Images: none beyond the boatman and the boat at the jetty in one shot.
  - Files: `main.gd` (small hooks), new `boat.gd`, `data/maps.gd`,
    `tools/town.py` (the boatman, the boat at the jetty),
    `data/world_saltmere.gd`, new `tools/tests/boat.gd`,
    `tools/tests/run_all.sh`, `CLAUDE.md`.

- [x] **T100b The lighthouse's interior: a stair to the light room** —
  model: top model (budget 60) — `final`
  - Why: the owner over T100's draft: "There needs to be a central set of
    stairs in the interior that take you up to the light room."
  - The lighthouse's door (on its storey's south face, over T100's boardwalk) a
    portal into an interior like the town's (`data/interiors.gd`): the
    storey's room, square with rounded corners, a stair winding up round a
    central stone column to a portal into the light room (the lamp and its
    lens in the middle, the glazing round it); each in the interiors' look.
  - Draft first, as T97–T100.
  - Test: `tools/tests/interior.gd` covers both rooms (in and out, up and
    down); all tests pass.
  - Files: `data/interiors.gd`, `data/maps.gd`, `tools/town.py` (the
    portal step), the interiors' art scripts, `tools/tests/interior.gd`,
    `CLAUDE.md`.

### The style gate (owner, 2026-12-03)

Owner: "Some of the renders come out cartoon like and other look like the
rough pixel art of the 2000s which is what im going for"; "Before we
attempt massive upgrade, how can we generate consistency. Especially if im
the final say and a whole lot of work happens before I see its not right."
The answer: STYLE.md and its board (approved 2026-12-03), a check by
numbers and an art lead before any sheet reaches the owner ("Style"), and
an audit of what is already in the game. Asked where: "Before" T100b,
which PR #162 had already built, so straight after it. No new art here:
the replacements are cards T102 writes.

- [x] **T101 The art check and the art lead** — model: Sonnet (budget
  30) — `sketch`
  - `tools/style_check.py` (numpy and Pillow; `stats` from
    `tools/style_board.py`): `style_check.py <png ...>` prints each file's
    kind, numbers and `PASS`/`OUT` (which range) against STYLE.md's table;
    `--changed <base>` the PNGs added or changed since `<base>`
    (`origin/main` by default); `--all` every art file. One line per
    asset, not per frame: a character set's frames are measured together
    (`sprites/<set>/`), as are a piece's variants. Kinds by path as in
    STYLE.md's table; the "Not measured" paths are skipped.
  - Calibrate: set the ranges so every piece in `style_board.py` `YES`
    and the slice's passed art (the kit's buildings, `rock_*`, the
    plaza's props, the heroes and townsfolk) passes and every `NO` and
    `NO_TOO` piece is OUT, except the ship, which the numbers can't see
    (STYLE.md says why). A passed piece that still measures out goes in
    `EXCEPT` (a path pattern and one line of why: the quay's side pieces,
    seen edge-on, are flat granite). Write the final ranges into
    STYLE.md's table.
  - CI: `build.yml`'s build job gains a step after the tests
    (`if: always()`, `continue-on-error: true`) that installs numpy and
    Pillow, runs `--changed` against the push's base and writes the OUT
    lines to the run's summary page under "Style check" ("all in range"
    when none).
  - The art lead: `.claude/agents/art-lead.md` (tools: Read, Glob, Bash
    for `style_check.py` only; no edits). Its brief: it is given a sheet
    (a PNG path), the card's name and the new PNGs; it reads STYLE.md and
    the board, views the sheet, runs the art check on the PNGs, and
    answers `PASS` or `REVISE` with at most five fixes, each naming the
    STYLE.md rule it breaks and where on the sheet; it judges look only
    (materials, wear, colour, scale, light, "would it sit beside the
    cottage"), never layout, gameplay or what the card chose, and
    answers in under 200 words.
  - Test: `python3 tools/style_check.py --all` lists every `NO`/`NO_TOO`
    piece but the ship as OUT and no `YES` piece; one run of the art lead
    on `tools/mockups/rampart.png` (T98's final sheet) and one on a sheet
    of the board's No row cut from `style_board.png` (it should say
    REVISE); both verdicts in the Log. CI's "Style check" seen on the
    pull request's run.
  - Images: none.
  - Files: new `tools/style_check.py`, `tools/style_board.py`, new
    `.claude/agents/art-lead.md`, `.github/workflows/build.yml`,
    `STYLE.md`, `CLAUDE.md` (the art check and the art lead, one line
    each).

- [x] **T102 The style audit** — model: top model (budget 25) — `sketch`
  - Why: raise the floor before more detail. Every piece already in the
    game below the board becomes a card, in the owner's order, instead
    of a surprise at a gate.
  - `style_check.py --all`; one sheet `tools/mockups/style_audit.png`
    (`style_board.py --audit`): the board's Yes row along the top, then
    every OUT asset (one cell an asset, worst first, grouped: decals,
    block textures, props, characters), its numbers under it. The art
    lead reviews the sheet first (its first real use: where does it
    disagree with the numbers? Log it).
  - Already known (the board): the crops (`decal_wheat_*`,
    `decal_sprouts_*`) and `decal_tuft_*`, the hedges, the haystack,
    scarecrow, ship and cave mouth, the fox, the stall awnings. Worth a
    look from this session's survey: `decal_flowers_*` (flat white dots),
    `decal_rug_0`, the hero's weapons (`hero_w_*_bronze` saturation 0.62,
    `hero_w_*_fang` flat 70-77%), the rook (flat 57%), the boar (little
    detail), `items/` (saturated icons; the UI's call).
  - Sends the sheet to the owner with tap questions: which go, and when
    (before Gate 13c, after it, or with the dungeons). The answer goes in
    the Log.
  - Writes one card per group in the owner's order, each saying how it is
    made under STYLE.md (crops and tufts as 3D decals by
    `render_props3d.py`, like the ferns; hedges as rendered pieces in
    `render_rocks.py`'s way, like the rampart; the haystack, scarecrow,
    ship and cave mouth as Blender props; the fox by `render_chars.py`,
    like the deer and boar; the awnings from a photographed canvas in
    `awning_cloth`), each with "Draft first", the art check and the art
    lead; budgets from T97–T100's run. No game code.
  - Images: the audit sheet, sent to the owner.
  - Files: `PLAN.md`, `tools/style_board.py`,
    `tools/mockups/style_audit.png`, `STYLE.md` (the off-style list).

### The style fixes (T102's audit, owner, 2026-12-03)

The audit sheet (`tools/mockups/style_audit.png`, `style_board.py --audit`): 16 assets out of
STYLE.md's range. The owner took the art lead's list: replace all 16 and the drawn ship, except the
Warrens' `wall_top`, which is a real photo a little warm and is only regraded; keep the rook, the boar
and the bronze and fang blades (at 1:1 they read as renders and dull metal). The town's pieces go
before Gate 13c, the dungeons' with the dungeons (T107). Every card here: "A draft first" (8 samples,
the sheet beside the board's Yes row), the art check on its PNGs (all `PASS` or named in the tap
question), the art lead (PASS, or one revise round), then the owner's tap answer, then the full set
once. Budgets from T97–T100's run (85–185 calls for budgets of 65–75, mostly draft rounds): these are
smaller pieces with no route tests, so 60, and at most three draft rounds before the owner's word.

- [x] **T103 The ground decals, rendered** — model: top model (budget 60) — `final`
  - Why: the painted crops (`decal_wheat_*`, `decal_sprouts_*`: flat 91-100%, pure colour 100%), the
    heath's `decal_tuft_*` (pure colour 69%), the grass's `decal_flowers_*` (white dots, flat 97%) and
    the rug (`decal_rug_0`, a clean drawn rectangle, flat 67%).
  - How: 3D decals by `render_props3d.py`, like the ferns and weeds (baked shadow, the shared sun and
    passes): wheat and sprouts from CC0 plant models or photographed blades on cards, muted straw and
    green; heather as low tufts of a CC0 shrub, its pink faded; wildflowers small and few among the
    grass; the rug a photographed weave (a CC0 fabric scan) in faded madder, frayed, trodden, dusty at
    its edges. Same ids and variant counts, so `data/maps.gd` is untouched; `gen_tiles.py` stops
    painting them.
  - Draft: one of each at 8 samples in the farm's field, the heath and the Gull, from the game camera
    at 1920×1080: `tools/mockups/t103_draft.png`.
  - Test: `style_check.py` on the new decals all `PASS`; `run_all.sh` passes.
  - Images: the draft sheet; the final shot of the field and the Gull.
  - Files: `tools/render_props3d.py`, `tools/gen_tiles.py`, `tiles/saltmere/decal_{wheat,sprouts,tuft,flowers,rug}_*.png`,
    `tools/mockups/t103_*.png`.

- [x] **T104 The haystack, the scarecrow and the ship, rendered** — model: top model (budget 60) — `final`
  - Why: drawn by hand in `gen_props.py` (haystack saturation 0.56, scarecrow 0.51; the ship passes
    the numbers but is plainly drawn).
  - How: Blender props in `render_props3d.py` (`@haystack`, `@scarecrow`, `@ship`, built in code like
    `@stall` and the boats): the haystack from the thatch photo, combed and weathered grey on top; the
    scarecrow in sacking and old timber, a faded coat; the ship a larger lofted clinker hull like
    `build_fishing_boat`'s, masts, rigging and furled or faded sails from a photographed canvas. Each
    gets its anchor and rendered shadow in `data/props.gd` and leaves `PROP_BASE` (a small hook in
    `world.gd`/`main.gd`); `gen_props.py` keeps only the cave mouth (T107).
  - Draft: the three at 8 samples in the farm and the harbour: `tools/mockups/t104_draft.png`.
  - Test: `style_check.py` all `PASS`; `run_all.sh` passes.
  - Images: the draft sheet; the final shot of the farm and the harbour.
  - Files: `tools/render_props3d.py`, `tools/gen_props.py`, `data/props.gd`, `world.gd` or `main.gd`
    (the `PROP_BASE` hook), `tiles/saltmere/prop_{haystack,scarecrow,ship}_*.png` and their `shadow_`,
    `tools/mockups/t104_*.png`.

- [x] **T105 The hedges, rendered** — model: top model (budget 60) — `final`
  - Why: `hedge_side`/`hedge_top` are a stamped leaf fill on blocks (saturation 0.51-0.53, flat 52-56%).
  - How: rendered pieces in `render_rocks.py`'s way, like the rampart: a piece is a polyline through
    its tiles' centres, a hedge of CC0 shrub models (the rock library's `searsia_lucida`,
    `shrub_sorrel_01` or a Poly Haven hedge plant) on a low earth bank, gaps and dead patches, the
    lowest third darker; runs, corners, ends and a gap where a path crosses, chained by `JOINS`, 3
    variants; footprint `'#'` under the hedge. The hedge char in Saltmere's legend becomes a
    `"rocks"` table entry through `town.py`/`gen_world.py`; its block textures and legend go.
  - Draft: a run, a corner and an end at 8 samples by the farm's field: `tools/mockups/t105_draft.png`.
  - Test: `style_check.py` all `PASS`; `rocks.gd` checks every hedge piece placed and solid;
    `run_all.sh` passes.
  - Images: the draft sheet; the final shot of the fields.
  - Files: `tools/render_rocks.py`, `tools/town.py`, `tools/gen_world.py`, `data/world_saltmere.gd`,
    `data/maps.gd`, `data/props.gd`, `tools/tests/rocks.gd`, `tiles/saltmere/rock_hedge_*.png`,
    `tools/mockups/t105_*.png`; delete `hedge_side.png`/`hedge_top.png`.

- [x] **T106 The stall awnings and the fox** — model: top model (budget 60) — `final`
  - Owner (draft 2): the awnings yes; the fox is not replaced ("a completely different shape"; the many-tailed
    fox "works too well as a dungeon mob"), but the rendered fox "can be kept as a normal fox similar to the other
    indigenous creatures": Later, "The wild fox".
  - Why: the awnings' clean stripe is the flattest colour in the market (flat 50-55%; the frame and
    the goods pass: canvas only); the fox from `fox.zip` is another game's look (saturation 0.81,
    pure colour 54%).
  - How: `awning_cloth` from a photographed canvas (a CC0 fabric scan), the stripes dyed into it in
    faded madder and grey-cream, sag, stains and a frayed hem; both stall pieces re-rendered, nothing
    else on them changed. The fox by `render_chars.py`, like the deer and boar (T56–T58): a CC0
    rigged fox from the same pack if it holds one, otherwise the nearest CC0 canid, a muted rust coat;
    its clips mapped to the ones the game plays (`Appear`, `Idle`, `Walk`, `Attack`, `Death`, …),
    `pack_sprites.py`; `fox.zip` goes.
  - Draft: one stall and the fox's Idle and Walk at 8 samples, in the market and the wilds:
    `tools/mockups/t106_draft.png`.
  - Test: `style_check.py` all `PASS`; `run_all.sh` passes.
  - Images: the draft sheet; the final shot of the market and a fox.
  - Files: `tools/render_props3d.py`, `tools/render_chars.py`, `tools/pack_sprites.py`, `sprites/fox/`,
    `data/sprites.gd`, `tiles/saltmere/prop_stall*_*.png` and their `shadow_`, `tools/mockups/t106_*.png`.

### Mir's scale: the supply run (beside the Gate 13b fixes)

- [x] **T69 Potions you carry, salts that take you home** — model: Sonnet
  (budget 50; a side card since Gate 13b) — `sketch`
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

- [ ] **GATE 13c** — the owner looks at the town in the web build again:
  the rampart, the quay wall, the water's edge and the black past the
  map, the ground by use, the rocks' blend and new stairs, the island,
  the lighthouse, the boat out to it and its stair to the light room, the
  re-made crops, heath and flowers, haystack, scarecrow, ship, hedges and awnings (T103–T106; the many-tailed fox stays); tries the palette (T94b; Dev menu, Hero tab,
  Palette: off, on, on with dither); and, if T69 is in, buys potions and
  salts from Odric and reads one home. Play notes: does the town pass now
  (its edges, the shore, the rocks); which palette; do the salts read and
  work?

### Mir's scale: the dungeons go down

- [ ] **T70 Floors, the way down and kiting** — model: Sonnet (budget 50)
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

- [ ] **T107 The dungeons' pieces** — model: top model (budget 60) — `final` (owner, T102: "with the
  dungeons"; runs after T73)
  - Why: T102's audit: the cave mouth drawn by hand (saturation 0.49, flat 90%), the crags' `rock_top`
    mustard noise with no stone grain (saturation 0.74), the Warrens' `decal_bones` a skull-and-
    crossbones icon (flat 51%), its `wall_top` a real photo a little warm (saturation 0.50, pure 4%).
  - How: the cave mouth as a rendered piece in `render_rocks.py` (a dark opening cut into a tall land
    face, so it joins the crags' look); `rock_top` from a photographed stone (a Poly Haven rock texture
    at real size); the bones as 3D decals by `render_props3d.py` (scattered, half-buried, in the floor's
    dust); `wall_top` only regraded (its saturation under 0.45), not replaced.
  - Draft: the mouth, a crag top and the bones at 8 samples at both mouths and in the Warrens:
    `tools/mockups/t107_draft.png`.
  - Test: `style_check.py --all` lists nothing `OUT`; `run_all.sh` passes.
  - Images: the draft sheet; the final shot of a mouth and the Warrens.
  - Files: `tools/render_rocks.py`, `tools/render_props3d.py`, `tools/gen_props.py`, `tools/gen_tiles.py`,
    `tiles/saltmere/{cave_mouth,rock_top}.png`, `tiles/warrens/{decal_bones_*,wall_top}.png`,
    `data/maps.gd` (if the mouth becomes a piece), `tools/mockups/t107_*.png`.

- [ ] **GATE 14** — owner plays both dungeons to the base from a new save
  on the phone (the dev menu to skip ahead). Play notes: does getting
  through feel like Mir's dungeons (kiting past packs, the crowd at the way
  down); is running past a pack too easy (if so, the next fix: a monster
  already winding up bites a hero who passes); are the floors too long,
  too short or too tangled; are potions and salts too dear or too cheap; is
  dying back to town too harsh; do the hunting grounds toughen right and
  does levelling keep pace, played up from level 1 (not judged at Gate
  13b); any stutter on the phone (none in the web build at Gate 13b); how
  long from a new save to both bosses dead and both chains done (this sets
  v0.1's length)?

### Later (decided at a gate, not before)

**Inside v0.1** (ordered at gates; most of it is the slice's art):

- Art after Milestone 13 (owner, Gate 9: the next step for the
  "primitive" feel): ability icons (the HUD's skill rings show names until
  then) and spell effects, richer stalls. Art cards may be `final`
  anywhere since Gate 12d.
- A Quests tab on the HUD with a quest log (T45 has Bag and Talents).
- The wild fox (owner, T106: "It can be kept as a normal fox similar to the other indigenous creatures"): T106's
  rendered CC0 fox (`render_chars.py` `redfox`: Idle, Eat from its digging clip, Walk, Run; not packed yet) among
  the north-east wood's animals, grazing and running from you like the deer and hares; the many-tailed `fox` stays
  the monster. A small card at a gate (the animals' list, a spawn list, the wildlife test).
- The rock kit in the province and the dungeons (T93b–T93e's "not in
  this card"): the province's crags (`^`) from the kit's faces, crags and
  outcrops, the dungeon mouths set into them, and the dungeons' walls the
  same way; cards at the gate after T99, once its blend passes (Gate 13b:
  "needs more work for a more seamless look").
- Wild ground in Mir 3's mix (the Parking lot's line; owner's Mir 3 shots,
  2026-11-26): darker olive grass with bare earth and stones between and
  leafy shrub clumps, not an even lawn (`gym_rocks`'s bright grass shows
  the gap); the heath its own art (soil and frost sand until then).
- If the phone stutters at sector borders (Gate 14; none in the web build
  at Gate 13b): free at most one sector a frame, as builds are (on a
  desktop, a walk's one slow frame, 27 ms, freed two sectors at once).
- People at home (T32; owner, Gate 8: after the slice): one person in
  every interior, existing sprites. The card is in `PLAN_ARCHIVE.md`,
  Milestone 9.
- Sound after T39–T40: a volume or mute setting; music (a town and a
  dungeon theme) only if the owner asks for it after hearing the beds.
  Gate 9: every sound kept as a placeholder ("sounds great"); the owner
  names swaps at a later gate (the Sound tab shows file names).
- Spell effects (owner, Gate 4: Firebolt's cast; 2026-11-30: swirls and slashes first, then
  runes that grow with power; the yardstick is `EFFECTS.md`): T78 plays the `Cast`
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
- Hunting near town (owner, Gate 13b: "No rush to implement this but
  needs to be recorded"): native creatures round the town to level the
  first few levels on, their meat and skins taken in repeatable trade
  quests (the "bring me N" kind above). Today's packs keep their spread
  ("distribution feels fun but not like mir. I dont mind the poe packs").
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
- Gathering (owner, Gate 13b: "Good collection from tree chopping etc."):
  chopping trees and other collecting, for trade; a new system.
- Talents: a fourth tree or more ranks if the level cap rises.
- A Saltbinder familiar, the Crypt Keeper (owner, 2026-11-30; working name):
  raises up to five skeletons and tanks for them, hands grab from the floor
  with five up, Bone Link; a debuff-stacking build. It needs new systems
  (managed allies, taunts, debuff stacks), so it sits here unless a gate
  moves it into v0.1. Design and open questions: `EFFECTS.md` 5d.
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

- T105: `style_board.py`'s NO row reads `hedge_side.png`, deleted in T105 (the painted hedge), so a rerun of the board stops there; point the row at a saved copy or drop the cell at a gate.
- T104: the ship (12 m) stands on one tile like the boats, so the hero walks through her hull (the see-through window shows him); solid tiles under her would need a footprint, like the rock kit's.
- T103: no map lists `"tuft"` (the heath's list has `"heather"`, Saltmere's other grounds none), so the rendered `decal_tuft_*` show nowhere; add `"tuft"` to the heath's or the grass's decals at a gate if wanted.
- T96's `build_shore` adds ~120 ms to Saltmere's load (a GDScript pass over 65k tiles); if the phone's load feels slow at Gate 13c or 14, bake the shore field in `gen_world.py` instead.

## Log

Older rows are in `PLAN_ARCHIVE.md`.

| Date | Task | Status | Tool calls | CI | Notes |
|---|---|---|---|---|---|
| 2026-11-29 | T69 Potions you carry, salts that take you home (side card) | DONE | ~45 | local: supply, shop, hud, mana, dungeon2, classes, power, playthrough pass; CI pending | No refill on a map load or a death; belt 20/20; three salts (`salt_home` 25g, `salt_day` 15g, `salt_drift` 10g; belt of 20 each, `Inventory.salts`) read from a third HUD ring (`hud.salt_panel`, `main.use_salt`/`tick_salt`, 2 s cast for all three, spent when it works, a hit cancels and spends nothing); death wakes you on the plaza; the save keeps map and tile (`resume_position`, run after the start screen; a dungeon loads at its `<` until T70's floors); `"mouth"` on both dungeons. Salts have no icon yet (the ring reuses the tinted potion). `playthrough.gd` gets full belts and walks back to the cave after a death (a level-1 run now dies ~3 times and takes ~630 s of the 1200). |
| 2026-11-28 | Gate 13b review | DONE | ~40 | none (`.md` only); T94's PR #142 green (run 318) and merged before the session, `main` green (run 319) | Top model; no game code. Step check: `main` at T94's merge; PR #141 open: T94's first copy (pushed 01:22; the copy merged as #142 was pushed at 11:29, its session's step check missing the open pull request), closed on the owner's word, its branch on the stale list. The owner played the web build from a new save (not yet the phone); three rounds of tap questions over T93c's and T94's sheets (sent again). Town: the buildings' style and placing pass, the details good; next a better perimeter (a rendered wooden rampart, chosen), the sea meeting the land (all four offered: the quay's edge, the beach's edge, the water, the black past the map's edge) and which ground is cobbled. Rocks: a good upgrade; a better blend, stairs along the face, and the lighthouse twice the size on a real peninsula or an island with a causeway; so the province's crags wait (Later). Palette: the owner saw little difference, and the code says why: `main.gd` reads the lookup with `FileAccess.file_exists`/`Image.load_from_file`, and an exported build holds only imported PNGs, so it never loaded on itch.io or in the APK (T94b; a gotcha in CLAUDE.md). Play: both mouths found, the walk right; no stutter or long loads in the web build; levelling and the grounds' toughening not judged (Gate 14); the spread "fun but not like mir", PoE packs fine. Recorded: hunting near town with trade quests (Later, inside v0.1), gathering (v0.2). Order (owner): the look fixes on the main line, T69 beside them. New: T94b, T95–T100 and Gate 13c, budgets sized from Gate 13's run; T69 and T70 resized to 50; the stop rule now reads the card's budget. Since Gate 13: T91 ~55 of 45, the kit in one look ~80 (a request, no card), T92 ~78 of 55, T93 ~80 of 40, T93b ~62 of 50, T93d ~38 of 50, T93e ~95 of 50, T93c ~72 of 50, T94 ~45 of 30 (its first copy ~40). Archived Gate 13's note, T91–T94, Gate 13b's line and their Log rows; the Parking lot's line went to Later. |
| 2026-11-29 | T94b The palette in exported builds | DONE | ~14 | pending | Sonnet. `main.gd` `preload`s `tiles/palette_lut.png` (was `Image.load_from_file`, absent in exports); committed lossless `.import` + `.gitignore` exception; new `tools/tests/palette.gd` (in `run_all.sh`): 1024x32, uncompressed, 8 cells equal the PNG. PASS palette, hud. Next main-line card: T95. |
| 2026-11-29 | Owner request: a Kaggle render page | DONE (CI could not run) | ~33 | red without running: runs 320-322 (#144, #145 and this PR) and a re-run all stopped after ~4 s with no log, so GitHub is not starting jobs (Actions minutes or the spending limit?); re-run once that clears, merge only green | The owner asked what a PC "harness" would add and whether the cloud can do it. Measured here: a rock variant is 95-97% Cycles time (`run_x4` 38 s, `tall_run_x4` 79 s on 4 cores), so a GPU should be about 3-5x faster on a T4 and 5-8x on an RTX 4070-class card; the owner chose Kaggle's free GPU. New `tools/kaggle_render.py` (the owner pastes one cell from its docstring into a Kaggle notebook: a clone with the GitHub token from Kaggle Secrets, Python 3.13 and bpy 5.3.0 by uv, a GPU check, one render command, the changes pushed to `kaggle-render-<date>-<time>`) and `tools/render_device.py` (`RENDER_GPU=1`: OptiX, then CUDA; the CPU otherwise), hooked into `render_buildings`, `render_props3d` and `render_chars`. Tested here end to end against a bare copy of the branch (CPU, one boulder); not yet run on Kaggle itself. |
| 2026-11-29 | Owner request: CI minutes | DONE | ~55 | runs 320–325 failed in ~2 s with no runner (the month's 2,000 free Actions minutes used up); run 325 green on 1 Dec's re-run (8.5 min: it built the APK, as its commit message has `[apk]`); actionlint clean, the check's script tried on real November merges against a stand-in `gh` | The owner's GitHub Actions minutes ran out; the billing settings aren't in the GitHub app and need a payment method before the Actions budget can be raised (told the owner how, or wait for the monthly reset). `build.yml`: a `check` job on pushes to main skips the build when, since one of the last 10 commits that built green, only docs and `tools/` outside `tools/tests/` changed (37 of November's 40 builds on main; about a third of all minutes; a first version compared trees with the branch head only and missed heads that were a docs-only push with no run); the artifact clean-up moved into it. Going public would make Actions free: every credited asset is CC0/OFL, but `fox.zip` (in the repo) and `hero.zip` (in history since T78) have no licence or source on record: the owner to say where they came from. |
| 2026-12-01 | Owner request: the town first, drafts and GPU renders | DONE | ~15 | none (`.md` only) | After a project review (4,430 logged calls: 56% look, 16% gameplay, 16% planning and gates; at least 8% on work later replaced), the owner: "Lets finish the town before we do other things": the queue keeps T94b–T100 and Gate 13c ahead of the dungeons (the review's proposal to move T70–T73 ahead declined). Adopted for T97–T100: a draft sheet of the pieces each card's "Draft" line names (8 samples, `RENDER_DRAFT=1`, added by the first card that needs it), the owner's tap answer before the full set, which renders once, on Kaggle's GPU when PR #146 is merged and set up, otherwise on the CPU. Not adopted for now: the pacing bot, a cap on the town, the CLAUDE.md trim, the CI caches. T69 (#145) awaits the owner's word. The Kaggle page carried into PR #149 (#146 conflicted with `main`); tested on Kaggle from #149's branch: `render_rocks.py boulder_a` on the T4 by OptiX, 4 minutes with the setup, the same as the CPU's render (branches `kaggle-render-20261201-1036`/`-1037`: the notebook ran twice). |
| 2026-12-01 | T95 The town's ground by use | DONE | ~40 | local `run_all.sh`: all 25 pass (`town_view` 433 route tiles, none hidden; `palette` pass); CI on the PR | Top model. Step check: `main` still listed T94b, whose commit reached #149's branch two minutes after #149 merged; on the owner's word this PR carries it (cherry-picked unchanged). `tools/town.py` `GROUND`: the town's ground as 18 hand-written areas laid in order, each with what it is for: cobbles on the quay, the market and the road's last stretch (y 50-53, from the lamp and Warden Hale down); packed earth on the road inland above that, the coast road east, the lanes to the west gate and the landing, the path to the farmhouse gate, the smithy's front, the Gull's and Saltcooper's doorsteps, the warehouse's back yard (from its hurdles, grass between it and the road: round 1 had them as one patch) and the yards in Chandler's and Ropewalker's L; soil for Netmender's kitchen plot; sand at the landing; the causeway and the ledge as before. Two preview rounds, each overview viewed; no border read wrong, so `"splat"` and the decals are unchanged and `gen_world.py` needed no change. `town_view` still checks only cobbled tiles, so the road inland's earthen part (unmoved buildings, passed before) drops out of its count. Sheet `tools/mockups/town_ground.png`. |
| 2026-12-01 | T96 The water's edge | DONE | ~46 | local `run_all.sh`: all 25 pass (`town_view` 433 route tiles, none hidden; `perf_render` town plaza 249, forest 179, shore 197 draw calls); CI run 332 green on the code commit (6b7952b; the later commits change only `PLAN.md`, which CI skips) | Top model. `world.gd` `build_shore`: a shore field baked at load (per tile, a chamfer distance to the water line through its own kind, 4 tiles inland to 10 out, and how open the sea is from 8-tile cells), one RG8 texture read by both shaders at the same wandered point as the water line: `water.gdshader` lightens the shallows over a sand bed and deepens them to today's sea (the texture's blotches halved toward its mean), and draws a foam line that swells as each wave breaks, a crest rolling in from two tiles out, broken into pieces, faint in the basin; `ground.gdshader` gives `"splat"` `"beach"` grounds (sand) a wet, glossier band and the swash running up it, its foamy edge in step with the waves. `sea_past`: the water mesh runs 64 tiles on past the south edge and round its corners. The tide line: `gen_tiles.py tide` (`decal_wrack_0-3`, `decal_shingle_0-2`), laid by `"tide_line"` along the wet band's top. `town_preview.gd`'s zoomed-out shots now build every sector in view (the black left in its overview was unbuilt land past x 160, not sea). Two preview rounds (round 1's wrack read as sticks: made matted). `build_shore` costs ~120 ms of Saltmere's load (GDScript over 65k tiles; `perf_logic` read 447 ms in all). `pow()` of a negative base is undefined in GLSL, so the foam's falloffs square by hand. Sheet `tools/mockups/shore.png`. |
| 2026-12-01 | T98 The rampart, rendered | STOPPED | ~80 (over the 65) | local: `rocks`, `town_view` pass (438 route tiles, none hidden); CI run 336 green on the PR (7437dfe) | Top model. Step check: `main` at T97's merge, no other copy. `render_rocks.py` `RAMPART`: split oak stakes (the town's plank photo greyed), six a tile so pieces meet without a seam, lashed to two rails on the face seen, on a grassed earth bank with nettles, tufts and stones, its noise fading at joins; `rampart_x2/x4/y2/y4` (3 variants), `corner_in`/`corner_out`, `end`, `gate_x`/`gate_y` (posts, lintel, knee braces, a shingled roof, both leaves swung back over the stakes, a lantern), `wicket` (the farmhouse gate); the footprint by tile, `'o'` an opening (`world.gd`: walkable, sorted as the piece; `rocklantern_` lit at night like a door lantern). `town.py` chained them round today's wall (the corners and gates fixed the lengths: the east wall one tile longer). Draft (x4, y4, gate_x at 8 samples, ~1 min): the owner said no (the card's draft line holds the answers): round the outside of the farm area, wood like the houses, regular stakes, a gate like the fence, no blocks. That layout is a decision the card didn't cover and the budget was spent, so stopped: the draft renders deleted (the map keeps `W` as before), the code kept. |
| 2026-12-01 | Owner request: T98's new card | DONE | ~8 | none (`.md` only) | Top model, the T98 session after its PR #153 merged. Owner: "Redo T98 next: write its new card first". T98 re-carded from the owner's round-1 answers ("The rampart round the farm", budget 70): the line round the outside of the farm, no house within 2 tiles, gates where today's roads cross it, the `W` line and its block, textures and script gone, the fox list in the fields moved out; the look in the houses' dark timber, regular stakes, the gate built like the fence (stake leaves on the rails, a plain lintel, no roof, the lantern kept); a draft of the whole set at 8 samples so no `W` shows; rendered here. Queue: T98, T99, T100, Gate 13c. |
| 2026-12-01 | T98 The rampart round the farm | DONE | ~115 (over the 70: five draft rounds, two test fixes; the owner said "Carry on now" at the budget) | local `run_all.sh`: all pass but `playthrough` and `interior`, then both fixed and passing alone (`rocks`: 13 pieces, 133 stake tiles, 4 gates; `town_view` 438 route tiles, none hidden); CI run 338 green on the PR (2cefebb) | Top model. Step check: `main` still listed T99 next, PR #154 (this card) unmerged; on the owner's word this PR carries it (merged unchanged). `town.py`: the rampart round the town and the farm (x 4, y 22, x 67; corners NW and NE, the west foot at the landing, the east foot above the point), gates north (the road inland), north-east (the road north), west (the lane) and east (the coast road, run on by `EAST_ROAD` to the east wood's road at x 80); trees, bushes and rocks cleared beside it; no building within 2 tiles (asserted); the old `W` line, its block, `palisade_*` and `gen_tiles.py palisade` gone (`gen_world.py` fails on a `W`); the fox lists inside it moved past the north wall. `render_rocks.py`: the houses' dark timber, every stake alike, gates of the same stakes and rails (squared posts, a plain lintel, leaves swung wide, the lantern), a 0.6 m grassed bank with a dry ditch on its outside (the east wall's toward the camera: its own `rampart_ey2/ey4`, `rampart_end_e`, `rampart_gate_ey`), a watch platform at each corner. Draft rounds 2-5 on the card; full set rendered here (13 pieces, 21 renders, ~20 min at 32 samples). The playthrough leaves by the west gate, not the north (it hunts the nearest fox first): it prints the gate and passes on any. Test fixes: `interior.gd` counted the gate lanterns as door lamps (now skipped); `playthrough.gd`'s flash check caught the struck monster mid-tell (the route changed which monsters live): calmed again and no wind-up during its second. |
| 2026-12-01 | T97 The quay wall | DONE | ~85 (over the 65: the draft round, a worker restart, two test fixes) | local: `rocks` (7 quay pieces, 12 edge tiles, 5 treads), `town_view` (438 route tiles, none hidden) pass after the fixes (the playthrough re-run under xvfb hit my 600 s timeout, not a failure); the full `run_all.sh` before them: all pass but those two (`playthrough`, `render_budget` worst 259 draw calls); CI run 334 green on the PR | Top model. Step check: `main` showed T96 (PR #151 open, green); the owner merged it, then this session. `render_rocks.py` `QUAY`: dressed granite (CC0 `granite_tile`'s slab middle) in quarry-faced courses, long coping, rings, bollards, weed, barnacles and rubble at the foot; pieces `quay_end_l`, `quay_steps` (a flight along the face, against it), `quay_run4`, `quay_turn`, `quay_side2`/`quay_side4` (edge on), `quay_end_r` (falls to the sea, the causeway on at the water's level); `town.py` `QUAY_WALL` chains them along the front (u -36..-14) and down the basin's east side, the basin starting at v 101. Draft (`tools/mockups/quay_draft.png`, 8 samples, `RENDER_DRAFT=1` in `render_device.samples`, used by `render_buildings.new_scene` and, one line, `render_props3d.render_passes`, which sets its own samples): the owner tapped "darker, warmer" stone and "one boat at the steps, the other out in the basin" (one moored just off the steps' foot, one in the basin). Full set rendered here on the CPU (owner: "render here", no Kaggle): 13 renders in 83 s. Departures: 1.33 m high, not "about 1.2", so the lip lands one tile up on the grid; `quay_run2` dropped (the chain needs none); `town_view.gd` now skips solid tiles (the cobbles under the face are never stood on); the side pieces' water column under the coping is `s` in the mask but stays water. Sheet: `tools/mockups/quay.png`. |
| 2026-12-02 | T99 Rock kit v3: the blend and stairs along the face | DONE | ~175 (over the 75: seven draft rounds, two worker restarts; the owner said "Carry on, render here" at the budget) | local `run_all.sh`: all 25 pass (`rocks` 65 pieces, 64 plateau tiles, 27 tall; `town_view` 440 route tiles, none hidden; `render_budget` worst 249 draw calls, 68 MB); CI run 340 green on the PR (f1f4e0d) | Top model. Step check: `main` at T98's merge (#155), no other copy. `render_rocks.py`: the lip gives way to the map's ground (its grass and soil photos hang ragged over the edge, tufts hanging; the sheet's dark top band gone); the foot spreads soil, scree and tufts 0.5-1 tile onto the ground (at sea a sandy shallow, wet stones, broken foam), casting nothing, the contact shadow blurred; `TONES` compared in `--preview` rows on grass and sand beside the cottage (owner: tone c); the sheet in the scans' own stone (`scan_image`, boulder_01's clean stretch). Stairs follow the face: a landing at the lip, steps down along it, each carved from a boulder_01 scan (flat caps on tread and riser), scanned boulders along the plinth; the rays walk the steps' boxes, the ground in front of the lowest open. Draft rounds on the card (round 7's ramp not kept: "Go back"). Full set rendered here: 52 pieces, 84 renders, 68 min at 32 samples. Every footprint's corner is unchanged, so `gym_rocks` keeps its keys; on the headland `shore_steps` climbs along the face, its foot reached by a causeway spur at y 71 (`town.py` `STAIR_SPUR`). `rocks.gd`: stair tiles are not counted as plateau (a tall tread was 13% under its own columns); its shot is `rock_kit4.png`. Departure: the land flight runs x 1.4-4.6 (owner: shorter), the tall one 0.2-4.6. |
| 2026-12-02 | T100 The peninsula and a lighthouse twice the size | STOPPED (on the owner's word; re-carded) | ~125 (over the 70: six draft rounds, two worker restarts; the owner said "Carry on" at the budget) | local `run_all.sh`: all 25 pass (`town_view` 442 route tiles, none hidden, with the new "to the tower"; `rocks` 65 pieces; `render_budget` worst 249 draw calls, 70 MB); CI run 343 green on the PR (bc7f8d7; the later commit changes only `.md` files and a comment in `tools/town.py`, which CI skips) | Top model. Step check: `main` at T99's merge (#156), no other copy. Built both layouts from T99's tall shore pieces (`tools/town.py`, `HEADLAND`): the tower stands at y 67-72 so its ~37-step strip clears the routes (the coast road it reaches is behind Saltcooper's roof already), and the tip's tall face fills y 74-78 in front of it. The owner over six draft rounds (on the card): the island; the tower square on its tiles, then a one-storey square base, then masonry running from square to round with no deck, then six-sided (round 6: `render_buildings.py` `lighthouse()`, the storey a loft, the broaches `hull()`, hexagonal prisms above). Then the owner asked for the island further out to sea, the causeway gone for a boat, and a wooden stair down to a sea-level jetty: beyond the card and its budget, so, asked, the owner chose "Grow the map south" and "Stop, write cards": T100 re-carded, T100c (the boat) and T100b (the interior's stair to the light room, asked in round 2) new. Kept: the island (the peninsula's code dropped), round 6's lighthouse at 8 samples, `town_view.gd`'s "to the tower", `town_preview.gd`'s `town_head`. Gotcha: after a render, re-run `--import` before Godot shots (the first sheet drew the old texture at the new anchor). |
| 2026-12-02 | T100 The island out at sea, its jetty and stair (second run) | DONE | ~185 (over the 70: six draft rounds with the owner, five worker restarts, a fix after the pull request; the owner said "Carry on" past the budget) | local `run_all.sh`: all 26 pass after the fixes below (`town_view` 384 route tiles, none hidden, with "to the tower" and "the stair"; `rocks` with the island: 46 plank tiles, the jetty's end to the door in 13 steps; `render_budget` worst 251 draw calls, 72 MB; `playthrough` passed twice); CI: green on the PR (`build` passed; the commit that records this changes only `.md` files) | Top model. Step check: `main` at T100's first run (#157), T69 merged (#145), no other copy; PR #158 (effects) merged into the branch midway. The province grows 24 rows south (`gen_world.py`, `town.py` `SOUTH`); the island moved (+2, +10) to ~10 tiles off the shore; the causeway gone (a path of earth down the basin's east side, the quay wall's chain one side piece shorter); the island unreachable until T100c. New `render_rocks.py` pieces: `tall_shore_jetty_y` (a tall shore face with a flight in the rampart's dark timber on a trestle, from a landing raised over the lip down to a jetty on piles; `build_wood_stair`) and `boardwalk_lh` (`WALKS`, `build_boardwalk`); their walkable cells a new mask char `'p'` (walkable over the sea too; `world.gd` `place_rocks` applies them after every piece and sorts any piece's columns over them as steps; `footprint()` joins a flight's pieces and adds a diagonal's side cells, as the pathfinder steps diagonally only past two open sides). The owner over `tools/mockups/island_draft.png`-`island_draft6.png` (on the card): the east face, not the south; the timber dark; a boardwalk to the door, raised, wider, lighter, straight, continuous round the corner, then round the tower's three sides; the back "no cliff face from behind": a rim of outcrops, a crag and boulders, and deep water there (`"shore_steep"`, a hook in `world.gd` `build_shore`). Deliberate departures: `world.gd` beyond the map's size (the `'p'` tiles, `shore_steep`, and T69's save: a map load saves only once a hero is chosen, which fixed `start_screen`, red on `main` since #145; `supply.gd` picks a class first), and `playthrough.gd` drinks whenever low and restocks its belt (it timed out on `main` since #145, dying on the walk). Rendered here on the CPU, not Kaggle (two small sets: the stair and jetty 32 samples with the boardwalk 194 s, the lighthouse 275 s; Kaggle's fixed cost is a few minutes). After the pull request, the owner: "The step is over the handrail" (the boardwalk's slices sorted at the piece's back, behind the tower): slices over planks now sort just behind a hero on them (`world.gd` `planks_front`), the boardwalk is two pieces (its south side apart from the west and north), and a plank never opens a building's tile (the landing's corner fell on the tower's). |
| 2026-12-02 | T100c The boat out to the island | DONE | ~30 | local `run_all.sh`: all pass (`dev_menu` first failed: the lineup holds one NPC per kind, so it got a boatman); CI: green on the PR (`build` passed; the commit that records this changes only `.md` files) | Sonnet. Step check: `main` at T100's merge (#160), no other copy. New `boat.gd` (offer window + black veil fade + landing), `boatman` NPC kind (`"ferry": true`, recoloured townsfolk figure, no new art), taps handled like the quest-giver's (`ferry_npc_at`, `ferry_with`, a branch in `decide_hero_action`, the window closes beyond `TRADE_LEAVE`). Deliberate departure: the two boatmen are a map table `"boatmen"` in `data/maps.gd` (not people in `tools/town.py`: a jetty tile is sea in the map's rows, and a person character would turn it to ground); `town.py` holds the island's rowboat (BOATS, (79, 82), afloat; (79, 81) drew it over the jetty planks; then the owner: "perpendicular to the jetty" and "the end of the jetty": a new `rowboat_y` sprite (the rowboat at 45, char `(`) at (82, 80), across the jetty's end over open water (`town.py` `OUT_BOATS`: past the town's columns), the island's boatman moved to the tip (81, 80), and `boat.gd` checks it: its tile is sea, nothing walkable under its length). `tools/tests/boat.gd` in `run_all.sh`: tap, walk, out, tap, back. One look: `town_preview.gd`'s new `town_boat`. |
| 2026-12-02 | Owner request: every ability's effect in motion (effects side project into the game) | DONE (first pass) | ~45 | local `run_all.sh` (see the pull request) | Owner, after the Shoulder Rush / Bind the Drowned mock-ups: "implement them in motion", all designed effects, build now (overriding "Side project: effects"' cards-at-a-gate rule for this once). New `fx.gd` (three layers: floor, among the actors, above the light), `fx/` textures from `tools/fx/gen_fx.py`, hooks in `main.gd` (`use_ability`, `_process`, `update_lights`, `_ready`), `tools/tests/fx.gd` in `run_all.sh`. Rules unchanged (Reaper still 1 tile). Not done: the flipbook atlas, Iron Skin's stone shader, the Drowned rising out of the water (it fades in); the owner judges the motion in the web build. |
| 2026-12-03 | Owner request: the Saltbinder against its mock-ups; the Drowned Captain (first playable) | DONE | ~60 | local `run_all.sh` (see the pull request) | Owner: the Saltbinder's abilities "did not work as we planned" (the familiar raising five skeletons was designed, never built); then "do this": the gap fixes, and a first playable familiar: the Binding tree became his (Bind the Drowned gone), named the Drowned Captain with his drowned sailors (owner). New `crew.gd`, `rise.gdshader`, `tools/fx/vs_game.py`; hooks in `main.gd` (monsters can now hit allies: `aim_for`, `crew.bite`, the hands' slow); `data/talents.gd` Binding rewritten (Grasping Deep for Two Bound); `fx.gd` fixes. Not done: Bone Link, debuff stacks, the Captain's render, balance. |
| 2026-12-03 | T100b The lighthouse's interior: a stair to the light room | DONE | ~85 (budget 60; two draft rounds, the owner said carry on at 63) | local `run_all.sh`: all pass (interior's template check fixed after the first run: its fallback far tile held a cask) | The door (69, 81) is portal `8` on the boardwalk (`town.py` PIECES gives the lighthouse its door) into `data/interiors.gd` "lighthouse": the 6x6 storey, its corner tiles wall (rounded corners), a 3x3 stair `lhstair3x3` round a central stone column (`render_props3d.py` `build_lh_stair`) whose foot `U` (a portal, Mir's way: no climb on screen) leads to `light_room()` ("lighthouse_top": a 5x5 floor with cut corners, the far walls glazing from `gen_tiles.py lantern`, the lens `build_lens` in the middle, the hatch decal `build_hatch` as portal `D` down to `Q` beside the stair's foot). Draft 1 (`tools/mockups/lighthouse_draft.png`), owner: "Slimmer, open" stair, "Lens bigger"; draft 2 (`lighthouse_draft2.png`): yes, treads a shade lighter. Departure: a one-line hook in `world.gd` `build_structure` (a map's `"free_standing"` kinds get the L-houses' narrow see-through rule), since the buildings' rule faded the whole stair whenever the hero stood level with its front corner (the door's tile, the stair's foot). |
| 2026-12-03 | Owner request: quality control, an art lead (the style gate) | DONE (planning; cards T101–T102) | ~35 | none (`.md` files, `tools/style_board.py` and a mock-up: CI skips) | Step check: `main` at #159's merge; PR #162 (T100b, green, run 358) open, so this branch merged it and the cards go straight after T100b (owner asked "Before" T100b). Measured every art file (saturation, flat fill, pure colour, detail; `tools/style_board.py` `stats`): Blender renders of photographed materials measure saturation 0.22–0.36, flat 1–23%, pure colour 0%; what reads cartoon was painted in code (`gen_tiles.py` crops, tufts, hedges: up to 100% flat and pure colour), drawn by hand (`gen_props.py`) or bought (`fox.zip`, saturation 0.79). Board `tools/mockups/style_board.png` (Yes, No, the awnings, colours, T98's shot, five rules); the owner's three taps: the split as drawn, the stall awnings replaced, the art lead adopted (one send-back at most). New: STYLE.md, PLAN.md's "Style" section, the subagent exception, T101 (the check, CI's summary line, `.claude/agents/art-lead.md`), T102 (the audit, the replacement cards in the owner's order). The numbers miss shape (the drawn ship passes them), so the art lead's eye stays. |
| 2026-12-03 | T101 The art check and the art lead | DONE | ~30 | `style_check.py --all` run locally: every board Yes and slice piece passes, every No and No-too piece but the ship is OUT (16 OUT in all: the board's, plus `decal_flowers`, `decal_rug`, Warrens `decal_bones` and `wall_top`, old `rock_top`, left to T102); CI "Style check" step to be seen on this PR's run | Sonnet. `tools/style_check.py` (stats from `style_board.py`; one line per asset, sets and variants pooled), final ranges in STYLE.md's table (kit pieces sat 0.40, buildings flat 35%, props pure 6% for fires), `EXCEPT` for the quay's edge-on pieces, bench/hurdle/lens, crates, weapon sprites. CI step `Style check` (`if: always()`, `continue-on-error`, the push's `before` as base). `.claude/agents/art-lead.md`. Art lead, run through general-purpose subagents given the file's brief (a new agent file is not registered until the next session): T98's `rampart.png` **PASS** (nit: more streaking and damp at the stakes' foot; it named `rock_rampart_end.png`, which does not exist, the file is `_end_0`); the board's No row **REVISE** (no Yes row beside it, the old painted pieces named, rules 1, 2, 4, 5). Note: the check names a piece without its variant number (`prop_ship_0.png` is `prop_ship.png`). |
| 2026-12-03 | T102 The style audit | DONE | ~27 (budget 25: the owner's message read "Gate 13", one question to settle it; a revise round) | none (`tools/` and `.md` only: CI skips) | Top model. Step check: `main` at T101's merge (#165), no open pull request, no branch doing T102; the owner's message "Gate 13" did not name the next card, and asked, they chose T102 before Gate 13c. `style_check.py --all`: 16 OUT (6 decals, 4 block textures, 5 props, the fox); `style_board.py --audit` writes `tools/mockups/style_audit.png` (the Yes row, the 16 grouped worst first with where each is seen, then "Worth a look": the ship, rook, boar, bronze and fang blades). Art lead, first real use: REVISE (show the watch row at 1:1 beside a hero, not blown up into smudges; mark the stalls "awning canvas only"); where it disagrees with the numbers: the Warrens' `wall_top` is a real photo, regrade, don't replace; the ship (in range) is drawn, replace; the rook and boar (flat 55-58%) and the excepted blades are fine at game size. Second round: PASS. Owner (tap): the art lead's list; the town's pieces before Gate 13c, the dungeons' with the dungeons; "All" to which group first, read as no preference, so the cards keep the sheet's order. Cards T103–T106 (before Gate 13c) and T107 (after T73), budget 60 each; STYLE.md's off-style list rewritten. `style_check.py`'s `EXCEPT` still says "T102 audits them" of the blades (outside this card's files; harmless). |
| 2026-12-03 | T103 The ground decals, rendered | DONE | ~75 (budget 60: two draft rounds and the art lead's revise round) | local `run_all.sh`: all 29 pass (`render_budget` worst 255 draw calls, 74 MB); CI on the PR below | Top model. Step check: `main` at T102's merge (#166; the first try of this session stopped until it was merged). `render_props3d.py`: `wheat` built in code (`build_crop`: five rows along grid x, stalks, leaves and drooping ears cut from the thatch photo's straw, the ears a shade paler; 64 samples), `sprouts` rows of the grass models (`rows()`), `tuft` CC0 `leipoldtia_schultzei` with grass, its pink faded by the tint, `flowers` CC0 heliophila, empodium and celandine among grass, the rug from a CC0 carpet scan (`dirty_carpet`: madder field, bands, lozenge, abrash, trodden middle, patchy dust, wandering edges, frayed short ends, a ruck and a lifted corner); same ids and counts, `data/maps.gd` untouched; `gen_tiles.py` paints only pebbles and shells now (a rerun redraws them from a shorter random stream). Art check: all five PASS (flowers and sprouts first measured nothing: under 50 solid pixels or no inner ones, so each got fuller clumps). Art lead: draft 1 (`t103_draft.png`) REVISE (the rug's even pale band and straight edges; the wheat round tussocks with unreadable ears, hazy at 8 samples), draft 2 (`t103_draft2.png`) PASS (a nit: the rug's outer band a little bright in the dim Gull). Owner: "Yes, render all". Final shot `tools/mockups/t103_final.png`. Departure: `data/props.gd` (the decals' anchors, generated) is not in the card's files. No map lists `tuft` (Parking lot). |
| 2026-12-03 | T104 The haystack, the scarecrow and the ship, rendered | DONE | ~120 (budget 60: four draft rounds, the art lead's two, a worker restart) | local `run_all.sh`: all 29 pass (`render_budget` worst 255 draw calls, 77 MB); CI on the PR | Top model. `render_props3d.py` builds the three in code from CC0 photos (`tinted_mat`: tint, grey, noise-masked stains, wear bands by height; `loft`, `rope_line`, `spar`, `straws`, `boards`): `@haystack` two ricks (straw combed down their sides from the thatch photo, ragged ends, a brown-grey weathered top, ropes and hanging stones or a girdle and stack pole, trodden hay round the foot), `@scarecrow` (timber post and bar, a hessian head and felt hat, a faded herringbone coat with creases, a grimed hem, patches and a rope belt, straw at the cuffs), `@ship` (a 12 m two-masted clinker trader at 1x, run aground and heeled 14°, sunk 0.35 m behind a holdout floor: tarred strakes lapping over the one below, salt, weed and damp bands, an ochre sheer strake, a deckhouse and hatch board by board, furled sails, shrouds and stays, sand heaped against her, wet at the hull, ragged at its edge, with shingle and wrack). Art check: ricks sat 0.30 flat 11%, scarecrow 0.19/27%, ship 0.24/27%, all PASS. Art lead: draft 1 (`t104_draft.png`) REVISE (five fixes), draft 2 (`t104_draft2.png`) REVISE for the ship only (the sand an even slab; the lap edges bright dashes), the ricks and scarecrow pass. Owner: "Ricks and scarecrow yes, ship again"; draft 3 (`t104_draft3.png`): "the cabin on the deck looks too monolithic"; draft 4 (`t104_draft4.png`): yes. Final shot `tools/mockups/t104_final.png`. Departures: the ship shot at the west wreck, not the harbour (both ships are the south shore's wrecks); `cut()` drops a lone shadow speck (one at the top of the ship's canvas); CLAUDE.md's lines on `gen_props.py` and the props updated; `gen_props.py` still runs its old generators unsaved, so the cave mouth's random stream is unchanged. |
| 2026-12-03 | T105 The hedges, rendered | DONE | ~75 (budget 60: the art lead's revise round, the full render's wait) | local `run_all.sh`: all 29 pass (`rocks`: 14 hedge pieces, 135 hedge tiles, 5 gaps passed; `render_budget` worst 253 draw calls, 78 MB); CI on the PR | Top model. Step check: `main` at T104's merge (#168), no open pull request, no branch doing T105. `render_rocks.py` `HEDGE` (`build_hedge`, `make_hedge`, `hedge_leaves`), the rampart's way: a polyline through its tiles' centres, CC0 `searsia_lucida` shrubs from the plant library (4 a tile, squashed across the line to 1 m, 1.25-1.6 m high, the top wandering) on a low bank (`build_bank` takes a `bank`, `skirt` and `tone`, no ditch), dead patches (an object attribute browns a shrub's leaves; holes with crooked bare twigs), the lowest third darker (both in the library's own leaf materials), leaf litter, nettles, tufts, ferns and stones at the foot. 14 pieces: `hedge_x2/3/4`, `hedge_y2/3/4` (3 variants), `hedge_end_w/n/s`, one-tile corners `hedge_corner_ne/se/sw/nw` (so no slice holds two arms far apart) and `hedge_gap_y`; 26 renders (~50 s each on the CPU at 32 samples; Kaggle not used); `--hedges` renders them all. `town.py` `HEDGES` (each field side a `chain`, by JOINS) and `HEDGE_CORNERS` replace the 136 `h` blocks (`'|'` under them, `','` in a gap); `gen_world.py` checks no `h` is left; the block's legend and `hedge_side`/`hedge_top` go. Art check: all 14 PASS (sat 0.34-0.39, flat 0-10%). Art lead: draft 1 (`t105_draft.png`) REVISE (leaves lavender and frosted: the model's packed metallic/roughness map, dropped; dead patches unseen; a bright clean bank; a pale skirt), draft 2 (`t105_draft2.png`) PASS (notes: the twigs too straight, now crooked). Owner: "Yes, render all". Final shot `tools/mockups/t105_final.png`. Departures: the lower fields' gates (y 38-39) a tile south (39-40), so one gap piece serves every side; the double hedges between the fields (y 34 and 35) kept; `gen_tiles.py` still draws the hedge leaves unsaved (the random stream after them unchanged); `town_preview.gd` gets `town_hedge` and `town_fields`; `style_board.py`'s NO row reads the deleted `hedge_side` (Parking lot). |
| 2026-12-03 | T106 The stall awnings and the fox | DONE (the fox not replaced: owner) | ~85 (budget 60: the art lead's revise round, the owner's answer undoing the fox, the full render's and the tests' waits) | local `run_all.sh`: all pass (`render_budget` worst 255 draw calls, 79 MB); CI on the PR | Top model. Step check: `main` at T105's merge (#169), no open pull request; `ccr-d8964b2d-m73jhw` (a re-plan after #165, never merged) does no card on `main`. `render_props3d.py` `awning_cloth`: Poly Haven's CC0 `hessian_380` laid at real size as the canvas, stripes dyed in (faded madder on the fruit stall, dull indigo on the wares stall, on grey-cream: STYLE.md's cloth), uneven dye bled at the edges, sun-faded toward the ridge, slubs and cm-scale mottling (the weave alone is sub-pixel: the first draft still measured flat 50-52%), small stains and two or three large tide-marks, mildew specks, a ragged damp band at the low edge, the valance darker and splashed, the hem frayed with torn notches (alpha); `cloth_sheet` makes the roof sag between the beams with creases and the valance hang in loops; frame and goods unchanged. Art check: stall3x1 sat 0.29 flat 29%, stall1x3 sat 0.30 flat 34%, PASS (before: flat 50% OUT). The fox: br-n518's CC0 rigged "Fox" (OpenGameArt: idle, walk, run, bite, digging, death) rendered by `render_chars.py` like the deer and boar (real size, 1.05 m; coat regraded in the shader, dark stockings, saddle, Poly Haven `curly_teddy_natural`'s grain, a subdivision; Appear the fall played back). Art lead: draft 1 (`t106_draft.png`) REVISE (the fox salmon and smooth, sat 0.41; the canvas even and its hem clean), draft 2 (`t106_draft2.png`) PASS (fox sat 0.28). Owner: "Keep the stall and scrap the fox, its a completely different shape"; "It can be kept as a normal fox similar to the other indigenous creatures. It cannot replace the fox with multiple tails that works to well as a dungeon mob." So `fox.zip`, `sprites/fox` and `pack_sprites.py` are unchanged; the render is kept as `redfox` with the wildlife clips (Idle, Eat, Walk, Run), not packed (Later: "The wild fox"); `style_check.py` excepts `sprites/fox` and STYLE.md's list says so (both outside the card's files). Full set: 4 renders at 32 samples here (~15 min). Final shot `tools/mockups/t106_final.png` (the warehouse's stalls and the Gull's). `town_preview.gd` gets `town_stall`; `render_chars.py` takes `RENDER_DRAFT`. |
