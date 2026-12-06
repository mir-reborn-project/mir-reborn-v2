# Mir Reborn — build plan

Read this file at the start of every session, after CLAUDE.md. It says what to
build next and how much effort a session may spend. **Economy of usage is the
first priority: a small finished task beats a large unfinished one.**
Finished milestones and older Log rows are in `PLAN_ARCHIVE.md`. Do not read
it unless a card points you there (gate reviews may grep it).

## Next session (the owner's instruction; rewritten at the end of every session)

- **Before starting:** check that this session's pull request (T114, the heroes' full set) has a green CI check, then merge it (never merge a red one). Then open the web build on itch.io (or, for the phone, Actions → Build Android APK → Run workflow on `main`, then install the APK from the `dev` release) and play for ten minutes, using the dev menu to reach anything far away: the town after T108-T114.
- **Model:** top model
- **Paste this as the first message:**

  > Gate 13d review. Read PLAN.md and run the review. Open a pull request when done. My play notes: <owner fills in>

- **No side card for now:** the re-render cards run one at a time.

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
   Gate 13b), `ccr-b09a8148-7f0pjz` (the Kaggle page's first copy,
   carried into PR #149), `ccr-b195f615-kosvoj` and
   `claude/palette-exported-builds-ycxsxk` (T94b's copies; T94b reached
   `main` with T95), `ccr-5e1ea272-djz1sq`,
   `claude/island-jetty-stair-n518rq`, `ccr-3f7c3b85-4x7kct` and
   `ccr-2bdc2b30-y63x7s` (Log rows' CI results and T104b, folded in at
   Gate 13c), `kaggle-render-20261201-1036` and `-1037` (Kaggle's first
   test), and every
   branch with no history in common with `main` (`git merge-base` fails:
   sessions of 2026-11-14 and 15). Never do a task that
   a Log line or a side record (`side/`, on `main` or any unmerged branch;
   "Side records") already reports as DONE, or that an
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

- **Which cards.** At Gate 13c: none (the re-render cards T108–T114 each
  wait on the owner's taps, and two renders at once overwrite
  `data/props.gd`). A gate may mark cards that can run side by side; no
  card after a `GATE` starts before that gate's review.
- **Main line and side.** The first unticked card is the main line; any
  other card allowed above is a side card. A side session works like any
  other (pull request, final message) but keeps its record out of this
  file ("Side records") and leaves "Next
  session" alone: only a main-line session rewrites it, giving the next
  main-line message and, under it, one message for each side card that
  may start. A side session's final message ends with the next side
  card's message instead (if one is left).
- **Never twice.** Before a side card starts, check with step 2's lists
  that no open pull request, unmerged branch's Log line or side record
  already does it.
- **One merge at a time.** The owner merges one green pull request at a
  time. If that leaves another open pull request with a conflict (two Log
  rows on one line, as a rule), the owner tells its session: "Main moved:
  merge origin/main into your branch, keep both sides, then push." The
  session checks out its branch from origin if its copy is gone, runs
  `git fetch origin main && git merge origin/main` (never a rebase or a
  force push), keeps both sides' lines, pushes, and reports the new CI
  check; the owner merges it once that is green.

## Side records (owner, 2026-12-04)

Two sessions writing this file at once caused nearly every merge conflict:
of 192 merges (2026-11-12 to 12-04), 21 conflicted, 19 of them over Log rows
and ticks in this file (one in `main.gd`, one in `build.yml`). The effects
side project keeps its record in a file of its own and never had one. So:

- **Only the main line writes this file's Log**: the session doing the first
  unticked card, and a gate review. Every other session (a side card, a
  tweak, an owner request) writes its record in a new file of its own,
  `side/<date>-<card or topic>.md`, and never edits this file's Log, ticks,
  Parking lot or "Next session", nor `tools/budget.json` (the main line's
  next record covers its CI run).
- **A record holds** its Log row in the Log's columns, `Tick: <id>` if it
  finished a card, and any Parking lot lines under `Parking lot:`. Nothing
  else: it is folded in and deleted. CI skips `.md` pushes, so a record
  alone builds nothing.
- **Planning requests** (new cards, a rule) still edit this file's cards and
  rules, as they must, but their Log row is a side record too: the top of
  the Log is where two sessions collide.
- **Folding in.** A main-line session, first thing at its end-of-session
  steps, moves every record in `side/` on `origin/main` into this file (Log
  rows in date order, ticks, Parking lot lines) and deletes those files in
  the same commit. Records on branches not yet merged wait for the next one.
  A side session only adds its own file, so folding never conflicts.
- CLAUDE.md, code and data are edited as before; if one conflicts, "One
  merge at a time" applies. The effects side project keeps EFFECTS.md as
  its record.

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
  Two exceptions (owner): Weatherby, the art lead, once per draft sheet,
  as "Style" says (2026-12-03), and the Surveyor, once per draft of a
  place, as "Places made for the camera" says (2026-12-04); see
  "Reviewers".
- **Verifying.** Either run the headless playthrough locally with the output
  cut short (`… -s tools/tests/playthrough.gd 2>&1 | tail -15`), or push and
  read the CI pass/fail table. At most **3** verification runs per task.
- **Performance is frozen.** Do not measure or tune it unless CI's
  render_budget test fails or a card says so. The Quartermaster
  (`tools/budget.py`, on CI's summary page under "Budget") watches it:
  a WARN or GREW there is one Parking lot line for the next gate, never
  a fix inside the card.

## Tweaks (numbers the owner sets by eye)

A light's strength or position, a colour, a price: these are not cards.
Once T35 is in, the owner sets lights and fires in the dev menu on the
phone, taps **Copy**, and pastes the lines into a session:

> Read PLAN.md and apply these tweaks: <pasted lines>. Then open a pull request and stop.

A tweak session edits only the data lines it is given (`data/maps.gd`,
`data/items.gd`, …), runs the playthrough once, takes no images, has a
budget of **10** tool calls, and writes a side record ("Side records"). Several tweaks go in
one session. It does not tick or rewrite queue items, and leaves "Next
session" as it is.

## Owner requests

A request that is neither a card nor a tweak either plans or builds.
Planning ends in cards (the draw-call margin took ~12 calls). Building has
a card's budget, 40 tool calls, and the stop rules; past it, commit what
works and write the rest as a card (Gate 11 counted the pianist at ~105
calls with no card, the tavern at ~45). Either way its Log row is a side
record ("Side records").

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

A session that is not the main line skips steps 1–3: it writes its side
record ("Side records"), reading CI as step 2 says, then goes on at step 4.

1. Fold in `side/` ("Side records"), then tick the task in the queue (`[x]`).
2. Add one Log line: date, task, DONE/STOPPED, approximate tool calls, CI
   result, one sentence of notes. If Godot was not run locally, CI is the
   only check: after opening the pull request (step 4), wait for the CI run
   on the pushed commit and read its pass/fail table before the final
   message. If it is red, fix it (this counts toward the 3 verification
   runs and the stop rules); never report DONE on a red or unread run.
   On a green run, record the budget with the Log row ("Reviewers"):
   `python3 tools/budget.py --run <n> --record <card>`; a WARN or GREW
   in its report is one Parking lot line.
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
  and rooks that graze and run from you; T56–T58); a river valley from
  the town to a watermill with a clay-tiled roof, about 30 s up it
  (owner, 2026-12-04: T115–T116). Cards: "Mir's scale" in the queue.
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
2. **The art lead.** Weatherby, the `art-lead` agent (`.claude/agents/art-lead.md`)
   gets the sheet, which shows the board's Yes row beside the draft, and
   answers PASS or REVISE with at most five fixes, each naming a STYLE.md
   rule. On REVISE the session fixes them in one more draft round and
   sends that to the owner whatever the second verdict (one send-back at
   most, so it never loops). Both verdicts go in the Log beside the
   owner's answer. It judges look only, never the card's choices; the
   owner has the final say.

**The art lead runs on Sonnet** (its file's `model`, whatever the
session's model): the first full review (15 sheets, 2026-12-03) ran on
Opus and cost about 1.4M tokens; a card's own sheet is one review of a few
pieces, and it stays on the sheet (at most five other files opened).

**Everything is reviewed** (owner, 2026-12-03: "set it up so everything
is systematically reviewed"; brought to `main` at Gate 13c):
`tools/style_review.py` keeps the art lead's verdict per asset in
`tools/style_ledger.json`; a card that adds or changes art files its
sheet's verdict (`--record`); `--status` lists what is sent back,
unreviewed or changed (CI's summary shows it under "Style check"). The
first pass over everything ran on 2026-12-03 (121 of 228 sent back);
Gate 13c filed T103–T106's pieces as passed.

## Reviewers (owner, 2026-12-04)

The art lead showed that a cheap check before the owner sees a draft
saves whole rounds of their time, so the team has a few more, each
judging one thing only. Every reviewer answers in a fixed short form
(PASS or REVISE, at most five fixes, each naming its rule), never edits
files, runs on Sonnet (its file's `model`) and sends a draft back once at
most; the session fixes and sends the next draft to the owner whatever
the second verdict. Verdicts go in the Log beside the owner's answer. The
owner has the final say.

| Reviewer | Judges | Form | When |
|---|---|---|---|
| **Weatherby**, the art lead | the look of new world art, against STYLE.md | agent `art-lead` | every draft sheet of art ("Style") |
| **The Surveyor** | a place's layout from the game camera | agent `surveyor` | every draft of a place ("Places made for the camera") |
| **The Quartermaster** | the phone budget: draw calls, texture memory, logic, texture sizes, the web build | script `tools/budget.py` | every CI run (summary page, "Budget"); recorded at the end of every card (below) |

The Quartermaster warns at 80% of a limit (WARN) and when a number moved
more than 20 draw calls or 5 MB since the last recorded card (GREW); a
WARN or GREW is one Parking lot line for the next gate. At the end of a
card whose CI run is green, record it as the new baseline with the Log
row: `python3 tools/budget.py --run <CI run number> --record <card>`
(reads the run's job log through `gh`; commit `tools/budget.json` with
the Log row). Its history shows which recorded card moved texture memory
most.

To come, written as cards at a gate when their work starts (Later):
**the Notary** (originality and licences: every new PNG and OGG credited
CC0 or OFL in its `CREDITS.md`, a script; new names, NPC lines and item
text free of Mir's and other games', an agent), **the Gilder** (the HUD
and panels against the mock-up at phone size, with the UI cards),
**the Regular** (a player's eye on the bot's shots and the effects
sheets: tells, HP bars, the way out; with the dungeons' polish), and a
gotchas lint (CLAUDE.md's "Hard-won gotchas" as a CI script: local
arrays in shaders, `mat2` uniforms, `FileAccess` on `res://`).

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
- **The Surveyor** (owner, 2026-12-04). Before the owner sees a draft of
  a place, the `surveyor` agent (`.claude/agents/surveyor.md`) gets the
  sheet of in-game shots, the card's name and one line on what the place
  is for, and answers PASS or REVISE against this section, as the art
  lead does for the look ("Reviewers"). A card that also makes new art
  sends its art sheet to Weatherby as well.

## Web build on itch.io

Set up by the owner (the steps are archived). Every green push of any
branch publishes to the owner's draft itch.io page, so a pull request can
be checked before merging; the top-left corner shows which build it is
(`v0.0.<run>`). Judge look, layout and feel there; judge speed on the APK.

## Task queue

Milestones 1–13, the Gate 11 fix, Gate 12 and its fixes (T82–T84), Gate
12b and its fixes (T85–T87), Gate 12c and its fixes (T88–T89), Gate 12d
and its fix (T90), Mir's scale's engine and province (T59–T68), Gate 13
and its fixes (T91–T94), Gate 13b and its fixes (T94b–T100b), the style
gate and its fixes (T101–T106), the supply run (T69) and Gate 13c's line
are in `PLAN_ARCHIVE.md`.
T31 (forge glow) is a tweak: the owner sets the light in the dev menu
(Lights tab) and pastes the Copy lines into a tweak session. T32 (people
at home) waits in Later until after the slice (owner, Gate 8).

Gate 13c, 2026-12-04 (the owner's message carried the template's "<owner
fills in>", so the review asked with two rounds of tap questions): the
town does not pass yet. Owner: "Need more work", on "Rocks, stairs,
quay" and "Island and lighthouse" (no detail typed: the cards below take
the art lead's reasons). Salts: "Yes, as they are". The palette: "No
perceived change" again. It loads (T94b's test), but built from our own
shots it moves the picture very little (on `palette.png`, 3-6/255 on
average, 12-13% of pixels more than 8/255): off for good (owner), its
code out in Later. The art lead's review of every asset (owner,
2026-12-03, made on T101's branch after PR #165 had merged: 121 assets
sent back, re-render cards T103-T113) never reached `main`, where T102's
shorter list ran as T103-T106; brought in here with its ledger, its cards
re-written below, all before the dungeons (owner: "Bring in, before
dungeons"). The boar, the bronze and fang blades and the many-tailed fox,
kept at T102 and T106, are re-rendered too (owner: "Re-render them too";
the fox keeps its tails; the rook passed the review). T104b (the wrecks'
sand, owner after T104's pull request, low priority) sat on T104's
branch, unmerged: in the queue after Gate 14.

### Gate 13c fixes — the art lead's list

Every asset the art lead sent back is on one card below
(`python3 tools/style_review.py --status`: 109 REVISE at Gate 13c, each
with its reason), grouped by the script that makes it: the owner's two
areas first (the rocks, stairs and quay; the island and the lighthouse),
then the rest of the town, then the people. The province's crag blocks
(`rock_side`, `rock_top`: `^` and `C`) and the Warrens' art go with the
dungeons (T107). Judge the look at **1920×1080**
(`xvfb-run -a -s "-screen 0 1920x1080x24" <godot> --resolution 1920x1080 …`)
and follow "Places made for the camera". One card at a time: each waits
on the owner's taps, and two renders at once overwrite `data/props.gd`.
Every card:

- keeps what the owner chose at a gate or in a draft round (the card
  names it) and fixes how it is made: photographed materials, wear,
  bevels, broken outlines, one sun (STYLE.md's rules 1-5; each asset's
  reason is its line in `--status`);
- renders a draft first, runs the art check and the art lead on its
  sheet, then sends it to the owner ("A draft first", below); at most
  three draft rounds before the owner's word;
- renders the full set once, where "A draft first" says, then files the
  verdicts: `style_review.py --record PASS <keys> -- "<card>: art lead
  PASS on draft <n>; owner: <their words>"`, or `--record HELD <key> --
  "<their words>"` for a piece the owner keeps as it is. It is done when
  `--status` lists none of its assets as REVISE or changed;
- has a budget from T103-T106's run (75-120 calls for budgets of 60:
  draft rounds, the art lead's revise rounds and the renders' waits).

**A draft first, then the full set once** (owner, 2026-12-01; the render's
place, owner, 2026-12-03: "Can this be coded in as procedure please").
Before its full set a card renders the few pieces its "Draft" line names
at 8 samples (`RENDER_DRAFT=1`; 32 otherwise), here, places them in the
gym or the town and shoots them from the game camera at 1920×1080: one
sheet `tools/mockups/<card>_draft.png` (the card's one look before its
final one). The sheet passes the art check and the art lead first
("Style"); the session sends it to the owner with one or two tap
questions and waits; the answer goes in the Log. A "no" means another
draft round, never a full render. Then the full set renders once, where
its time here says (Kaggle saves hours of waiting, not usage: a render
costs no tokens, and Kaggle costs the owner a step and ~4 minutes of
setup a run):
- **Estimate** the full set's time here: renders (each variant counts; a
  character set counts once) × the time one takes here, at full samples
  on this cloud's 4 cores. A kind with no time in the table: render one
  piece of the set here first, time it and put the time in the table.

  | Kind (script) | One render here |
  |---|---|
  | rock face, 128 px (`render_rocks.py`) | ~40 s (`run_x4` 38 s) |
  | rock face, tall (`render_rocks.py`) | ~80 s (`tall_run_x4` 79 s) |
  | quay, rampart, timber (`render_rocks.py`) | ~30 s (T109: the 21 renders 10 min) |
  | hedge (`render_rocks.py`) | ~50 s (T105) |
  | building (`render_buildings.py`) | ~4 min (T110: the lighthouse and four board-roofed pieces 20.5 min; T91's 14 kit pieces ~12 min) |
  | tree (`render_props3d.py`) | ~1.5 min |
  | prop (`render_props3d.py`) | ~1-4 min (T106's stalls ~4 min) |
  | decal (`render_props3d.py`) | not timed yet |
  | character set (`render_chars.py`, every clip and direction) | ~0.6-0.75 s a frame (T113: the merchant's ~4 min, the 13 sets ~1 hour here; T114: a hero set is 776 frames, ~10 min; since T114 a fresh clone, Kaggle's too, fetches the itch.io character packs, `tools/itch.py`). **Here, never Kaggle**: T114's 30 sets took 709 min on Kaggle's T4s, ~3x this cloud (a small frame is mostly Blender's per-frame work, not Cycles); over 2 hours, split into background commands under 2 hours |

- **Over 20 minutes: Kaggle** (`tools/kaggle_render.py`; not character sets, which render here: the table). The session
  commits its scripts, pushes its branch and gives the owner the two
  lines to set in the notebook, `COMMAND = "python3 tools/<script>
  <args>"` and `BRANCH = "<the session's branch>"`; when the owner says it
  has run, the session fetches the `kaggle-render-*` branch the run's log
  names, checks its renders (the art check, one look) and merges it into
  its own branch. An estimate over 10 hours is split into commands under
  10 hours each (Kaggle stops a run at 12 and gives ~30 GPU hours a
  week). The Log row gives Kaggle's time beside the estimate.
- **20 minutes or less: here**, as a background command (a foreground
  one stops at 10 minutes).
- **Here anyway** if a Kaggle run fails once, or the owner says "render
  here".

- [x] **T108 Rock kit v4: the shallows, the foot and the stairs** —
  model: top model (budget 80) — `final`
  - Why: Gate 13c: the rocks and stairs "need more work" (owner). The art
    lead (checked by eye): rows of pale, hard-edged squares in every
    shore piece's shallows (`rock_shore_*`, `rock_tall_shore_*`); the
    foot's shadow breaks into even stripes like floorboards
    (`rock_run_y2`, `rock_run_y4`, `rock_step_down`); `corner_out`s with a
    slab ledge across them, ends as flat wedges or knife-thin blades, the
    `y2` runs flat slabs (`rock_tall_corner_out`, `rock_tall_end_l/r`,
    `rock_tall_run_y2`, `rock_tall_shore_corner_in/out`,
    `rock_tall_shore_end_l/r`, `rock_tall_shore_run_y2`); a drawn white
    foam ring round `rock_shore_boulder_a/b`; `rock_boulder_b` unworn;
    foil-like facets on `rock_crag_e`; a black shrub on `rock_outcrop_c`'s
    sunlit side; a fern twice real size on `rock_outcrop_d`; the stairs
    read as voxel steps (`rock_steps`, `rock_shore_steps`,
    `rock_tall_steps`, `rock_tall_shore_steps`).
  - Keeps T99's choices: the tone, the lip and the foot, the flight along
    the face (round 6, "leave it like that"): its steps only lose their
    sameness (heights and widths vary a little, nosings chipped and
    rounded, hollows and moss on the treads), and the owner judges that
    at the draft.
  - The shallows' sand, stones and foam broken and blended (no hard-edged
    patch); the foot's contact shadow smooth; corners and ends break
    their lines with ledges, fallen stone and turf; the `y2` runs get the
    `y4`s' boulders and recesses; shore boulders a ragged foam and a wet
    line with weed; the shrub lit by the sun, the fern at its size.
  - Draft: a shore run, a land `y4` run, a `corner_out` and a stair in
    `gym_rocks`, and the island's faces from `town_preview.gd`'s
    `town_head` (`tools/mockups/rock_kit5_draft.png`).
  - Full set: ~85 renders at 40-80 s, ~1.5-2 hours: Kaggle. `gym_rocks`
    and the island's chain re-laid only where footprints change.
  - Test: `rocks.gd` and `town_view` pass; all tests pass.
  - Images: `tools/mockups/rock_kit5.png` (`rock_kit4.png`'s two views),
    viewed once.
  - Files: `tools/render_rocks.py`, `tiles/saltmere/rock_*` and
    `rockshadow_*`, `data/props.gd`, `tools/tests/rocks.gd`,
    `tools/town.py`, `data/world_saltmere.gd`, `tools/style_ledger.json`,
    `tools/mockups/rock_kit5*.png`, `CLAUDE.md`.

- [x] **T109 The quay, the gates and the island's timber** — model: top
  model (budget 70) — `final`
  - Why: Gate 13c: the quay and the island "need more work" (owner). The
    art lead: the quay wall reads as stacked boxes (even square-edged
    courses, ruler-straight coping, a voxel stair, the edge-on sides one
    grey bar, `quay_end_l`'s unlit black triangle: `rock_quay_*`, 7
    pieces); the rampart's gates have bare cuboid posts and lintels
    (`rock_rampart_gate_x/y/ey`), its watch platforms are cages of
    identical sticks (`rock_rampart_corner_in/out`); the boardwalk and the
    jetty are ruler-straight, even, near-black and unworn
    (`rock_boardwalk_lh`, `rock_boardwalk_lh_w`, `rock_tall_shore_jetty_y`).
  - Keeps T97's granite, courses and colour ("darker and warmer"), T98's
    regular stakes and T100's layout (the stair on the east face, dark
    timber, the boardwalk raised, wider, lighter and round three sides):
    the quay's arrises chipped, its coping stones of varied length and
    set, weed in the joints and a damp band, the steps' nosings worn; the
    gates' posts and lintel hewn and chamfered, checked, a slight sag; the
    platforms braced and lashed, their ends worn, a slight lean; the
    boardwalk's and the jetty's planks of varied width and tone, a sag
    between posts, worn ends, the grain showing, the piles wet and weedy
    at the water.
  - Draft: a quay run with its steps, a gate and the jetty with its stair
    (`tools/mockups/timber_draft.png`).
  - Full set: 21 renders at ~1 min, ~21 minutes: Kaggle.
  - Test: `rocks.gd` (the quay, the rampart, the island's planks),
    `town_view` and `boat.gd` pass; all tests pass.
  - Images: `tools/mockups/timber.png`, viewed once.
  - Files: `tools/render_rocks.py`, `tiles/saltmere/rock_quay_*`,
    `rock_rampart_*`, `rock_boardwalk_*`, `rock_tall_shore_jetty_y*`, their
    shadows and lanterns, `data/props.gd`, `tools/style_ledger.json`,
    `CLAUDE.md`.

- [x] **T110 Board roofs and the lighthouse** — model: Sonnet (budget 55)
  — `final`
  - Why: Gate 13c: the lighthouse "needs more work" (owner). The art lead:
    `bld_kit_lighthouse` looks new (no damp, salt or weed at its
    sea-washed foot, no rust under the gallery, flat black holes for
    windows, razor corners); the board roofs of `bld_kit_loft`,
    `bld_kit_shed`, `bld_kit_smithy` and `bld_kit_warehouse` are one
    width, dead straight and evenly spaced, moss sprinkled to the ridge
    (the smithy's forge front plain square posts; the warehouse a long box
    on an even plinth).
  - The lighthouse weathered at its foot, rust streaks under the gallery,
    windows and door set in reveals, corners softened; its shape as T100's
    round 6 (the square storey cut back to six sides, the gallery, the
    lantern, the dome). `board_roof`: boards of varied width, a few
    slipped or patched, a ragged eave, moss gathering low; the forge
    front's posts hewn; the warehouse's plinth and walls broken by wear and
    patching.
  - Draft: the lighthouse and the smithy from the game camera
    (`tools/mockups/roofs_draft.png`).
  - Full set: 5 buildings, ~5-10 minutes: here.
  - Test: `kit.gd`, `town_view` and all tests pass.
  - Images: `tools/mockups/roofs.png`, viewed once.
  - Files: `tools/render_buildings.py`, `tiles/saltmere/bld_kit_*`,
    `bldshadow_kit_*`, `lantern_kit_*` of those five, `data/props.gd`,
    `tools/style_ledger.json`.

- [x] **T111 The shore's small things and the outdoor props** — model:
  Sonnet (budget 70) — `final`
  - Why: the art lead: `decal_pebbles`, `decal_shells`, `decal_shingle`,
    `decal_wrack` (painted dots, ovals and strokes, no shadow; the last
    two T96's tide line) and `decal_hatch` (a clean square frame, T100b's
    light room); `prop_menhir`, `prop_cairn`, `prop_barrow2x2`,
    `prop_shrine2x2`, `prop_tower2x2` (jittered boxes), `prop_handcart`,
    `prop_lamppost` (a bare box post; its brace lies loose on the ground),
    `prop_hurdle_x`, `prop_hurdle_y` (a grid of box stakes),
    `prop_rowboat`, `prop_rowboat_y` (oars apart from their blades, flat
    strakes), `prop_fishing_boat` (untextured primitives).
  - The decals as T103's (3D by `render_props3d.py`, the sun's shadow
    baked in, real size): pebbles and shingle from the rock library's
    scans, shells modelled, wrack as wet kelp strands, the hatch in the
    planks' photo with worn edges; same slots and variant counts, so no
    map changes; `gen_tiles.py` stops painting them. The stones (menhir,
    cairn, barrow, shrine, tower) from the rock library's scans and the
    well's rubble stone, never boxes; the handcart, lamppost and hurdles
    in hewn, worn timber and woven withies (the lamppost's brace joined to
    it); the boats' oars whole, their strakes in weathered paint, the
    fishing boat's sail a furled canvas, its net a mesh. Shapes, places
    and sizes as now. And T103's rendered `tuft` decals go on the heath
    (`data/maps.gd`: no map listed them, so they showed nowhere).
  - Draft: wrack and shingle on the landing, the tower, the handcart and
    the fishing boat (`tools/mockups/outdoor_draft.png`).
  - Full set: ~19 prop renders at ~1-4 min and ~16 decals (time the
    first): Kaggle.
  - Test: all tests pass (`town_view`, `boat.gd`, `interior.gd`).
  - Images: `tools/mockups/outdoor.png`, viewed once.
  - Files: `tools/render_props3d.py`, `tools/gen_tiles.py`,
    `tiles/saltmere/decal_{pebbles,shells,shingle,wrack,hatch}_*`, the
    `prop_*` and `shadow_*` of those pieces, `data/props.gd`,
    `data/maps.gd` (the heath's `tuft`), `tools/style_ledger.json`.

- [x] **T112 The tavern's and the lighthouse's furniture** — model: Sonnet
  (budget 65) — `final`
  - Why: the art lead: bare cuboids with one texture on every face
    (`prop_bar1x2`, `prop_bar2x1`, `prop_counter1x2`, `prop_counter2x1`,
    `prop_bench`, `prop_shelf`), flat paint (`prop_bench1x2`,
    `prop_wallshelf`), box hearths with a flat orange firebox
    (`prop_hearth1x2`, `prop_hearth1x3`), a striped procedural grain on a
    box piano (`prop_piano1x2`), new-looking wood and a spotless cloth
    (`prop_table1x2`), clean bright white (`prop_bed2x1`, `prop_chair`),
    flat bands for the lens (`prop_lens`) and untextured treads
    (`prop_lhstair3x3`).
  - Bevelled edges, worn tops and scuffed feet, planks of varied width,
    the grain from the planks' photo; the shelves stocked; faded, chipped
    paint; the hearths in soot-stained stone with a fire that is light,
    not a flat fill; linen and paint dulled; the lens in modelled prism
    rings (T100b: "Lens bigger", kept); the stair's iron rusted and worn
    on its treads ("slimmer, open", kept). Shapes and places as now
    (`build_counter`, `build_inglenook`, `build_piano`, `build_lens`,
    `build_lh_stair`).
  - Draft: the bar, the hearth and the piano inside the Tarred Gull, and
    the lighthouse's stair (`tools/mockups/furniture_draft.png`).
  - Full set: 16 renders at ~1-4 min: Kaggle if the estimate is over 20
    minutes.
  - Test: `interior.gd` and all tests pass.
  - Images: `tools/mockups/furniture.png`, viewed once.
  - Files: `tools/render_props3d.py`, `tiles/saltmere/prop_*` and
    `shadow_*` of those pieces, `data/props.gd`,
    `tools/style_ledger.json`.

- [x] **T113 Stools, the merchant's pack, the boar, the fox and the
  blades** — model: top model (budget 80) — `final` (the fox split out to
  T113b, owner at draft 2)
  - Why: the art lead: the stools rendered under the drinkers and the
    pianist are plain cubes (`sprites/drinker_bar`, `drinker_bar2`,
    `drinker_e`, `drinker_w`, `drinker_w2`, `pianist`); the merchant's
    pack is a bare box (`sprites/merchant`); the boar is one flat
    near-black (`sprites/boar`); the bronze blade is glossy orange and the
    fang blade a flat red with comb teeth (`sprites/hero_w_f_bronze`,
    `hero_w_m_bronze`, `hero_w_f_fang`, `hero_w_m_fang`); the many-tailed
    fox is a bought pack in another style (`sprites/fox`, the board's No
    row). Kept at T102 and T106, re-rendered on the owner's word at Gate
    13c.
  - `render_chars.py`: the stools from `prop_stool`'s CC0 model
    (`drink_stage`, `piano_stage`); the pack in leather with straps, a
    flap and a sag; the boar's bristled coat, a paler snout, mud on its
    legs; the bronze dull and patinated with worn edges (the sentry
    carries it too), the fang a toothed blade in a photographed bone. The
    fox stays the many-tailed dungeon mob (owner, T106: the plain fox was
    "a completely different shape"): T106's CC0 rig (`redfox`) with
    `fox.zip`'s tails modelled on and fanned as its sprite shows, its
    coat muted, the clips the game plays kept by name; `fox.zip` retired
    once the owner passes it (it has no licence on record).
  - Draft: a drinker, the merchant, the boar and the fox, one direction
    each (`tools/mockups/chars_draft.png`).
  - Full set: the drinkers and the pianist (one sheet each, a clip in one
    direction): here. The merchant (16 sheets), the boar (32), the fox
    (~40), the sentry (16) and the blades (4 sets of 48): character sets
    are not timed yet, so time the merchant's here first, then the rule
    decides the rest (likely Kaggle).
  - Test: all tests pass (`playthrough`, `shop`, `pianist`, `wildlife`).
  - Images: `tools/mockups/chars.png`, viewed once.
  - Files: `tools/render_chars.py`, `tools/pack_sprites.py`, `sprites/`
    of those sets and `sprites/sentry`, `data/sprites.gd`, `fox.zip`
    (removed), `tools/style_check.py` (no exception left for the fox),
    `tools/style_ledger.json`, `CLAUDE.md`.

- [x] **T114 The heroes' wear** — model: Sonnet (budget 50) — `final` — done 2026-12-06: draft 3 art lead PASS; the full set on Kaggle (709 min, `kaggle-render-20261206-0800`, merged); the art lead on it 25 PASS, 5 REVISE (the bare shirts flat and bright); one fix round here (the Sellsword's and Saltbinder's bare dyes muted, their 4 bare sets and 4 figures re-rendered, 33 min): ALL PASS; sheet `tools/mockups/heroes.png`
  - Why: the art lead passed the heroes with notes: the padded tunic is
    the most saturated cloth (the Sellsword's, male, sent back:
    `sprites/hero_sellsword_m_padded`, a loud mustard), the ember looks
    read almost black, every outfit is clean at hems and boots.
  - Every hero set and start-screen figure re-rendered with grime at the
    hems and boots and wear on the cloth, the padded tunics in a duller
    dye, the ember look's material readable; proportions, rig and clips as
    now.
  - Draft: the Sellsword (male, padded) and the Ashcaller (female, ember),
    four directions each (`tools/mockups/heroes_draft.png`).
  - Full set: 24 hero sets (three classes, two genders, four looks; 48
    sheets, 776 frames each) and 6 figures: ~4 hours here (~0.75 s a
    frame), so Kaggle, one run.
  - Test: all tests pass (`classes`, `playthrough`).
  - Images: `tools/mockups/heroes.png`, viewed once.
  - Files: `tools/render_chars.py`, `sprites/hero_*`, `sprites/figure_*`,
    `data/sprites.gd`, `tools/style_ledger.json`.

- [x] **T113b The many-tailed fox** — model: top model (budget 60) —
  `final` — closed 2026-12-05 at draft 8 by the owner: "Stop, keep fox.zip" (fox.zip stays in the game, filed HELD
  in the ledger; draft 8's code stays in `render_chars.py`, never packed)
  - Draft 8 (2026-12-05, `tools/mockups/fox_draft8.png`; draft 7 `fox_draft7.png`): the tails' pile is hair strands
    (`tail_hair`: a Curves object per tail, in locks that draw in toward their tips, tapering to a pointed brush,
    flyaways, cream-tipped locks; `hair_mat`), the body's coat particle hair (`body_fur`: lengths by a weight from the
    rest shape, a ruff and cheeks, short on the muzzle and paws) coloured by the coat baked to its UVs (`bake_coat`,
    `coat_hair_mat`), no denoiser (`samples` 32), ember sparks in Appear (`embers`), a warm rust (sat 0.55, pure colour
    19%). The art lead: REVISE on draft 7 (a broom of brown tails, an even rust body, flat value, no embers), PASS on
    draft 8 (notes: the body squirrel-like at 1x, a short snout; the fur edge noisy on dark ground). To use it later:
    `render_chars.py fox` here (~10 min), `pack_sprites.py` with `PACKS` empty, `(r"sprites/fox/", ...)` in
    `style_check.py` `EXCEPT`, `fox.zip` removed.
  - Draft 6 (2026-12-05, `tools/mockups/fox_draft6.png`; draft 5 `fox_draft5.png`): `tails` `"pose"` is now (length,
    azimuths at root and tip from straight back, elevations at root and tip, girth, an S wave): the heading turns
    steadily root to tip, so each tail is an arc; 1.35-1.75 m, from a thin root to a fat middle and a soft point,
    hair clumps along each column (more toward the tip), two drooping to trail, roots spread over the rump; the grain
    in metres both ways under patches (Object coordinates: no rings). `reshape` `"lift"` (longer front legs, the paws
    kept), `"muzzle"` (a second pass: the snout narrowed and lowered to a point, fuller cheeks), `"ear_point"`; `eyes`
    (two glossy spheres on `root.004`, set into the head by a ray). Grade (0.485, 0.66, 0.5): the hue toward rust,
    saturation 0.45 (the limit); patches, matting, mud on the paws. Appear's black blots were Cycles' 8 transparent
    bounces (64 when dissolving). Every direction fits the 256 px frame (13 px spare). The art lead: REVISE on draft 5
    (a star of fat fingers, a sausage body, a plastic coat, grey-brown) and on draft 6. **Owner on draft 6: "Stop,
    lift the limit"**: the fox's coat may go past the character limit 0.45 (pure colour still under 20%); add
    `(r"sprites/fox/", ...)` to `style_check.py` `EXCEPT` when the new fox is packed (not before: fox.zip's art sits
    there). **Next, the art lead's draft 6 fixes:** (1) the tails smooth clay tubes in one flat brown, fanned at
    near-equal angles: fur clumps and flyaway strands at the edges, length, girth and curve varied more, two or three
    crossing; (2) the coat's grain and patches unseen at 1x and 2x, the legs straight rods, the head a plain wedge: a
    shaggy ruff, matted flanks, ragged ears, the grain in the silhouette; (3) still grey-mauve, the tails and body one
    colour: a warm muted rust-ochre on the tails and back (now allowed past 0.45), a paler underside and tail tips;
    (4) flat light: a contact shadow where the tails cross the body, a sun-side highlight. The draft is made by
    `fox_draft.py` (scratchpad, not committed; rebuilt this session as below).
  - Draft 4 (2026-12-05, `tools/mockups/fox_draft4.png`; draft 3 `fox_draft3.png`): at fox.zip's size (`ref` 2.25 m,
    the tails 1.1-1.45 m; fox.zip's Idle 135 stands ~55 px feet to ears, draft 2 ~35); `reshape` `"legs"` (longer,
    thicker along the normal) and `"head"` (raised on a neck), a waist pinch in `"bulk"`; grade (0.515, 0.9, 0.45)
    (draft 2's value 0.28 made it chocolate; saturation 0.43 PASS); a mark may take a second axis (the cream chest);
    `tails` `"brush"` (bushy from the root to a pointed, tufted cream tip, ragged hair, no scale rows) and `"spread"`
    (roots over the rump). The art lead: REVISE on draft 3 and on draft 4. Its draft 4 fixes (worked on in drafts 5-6): (1) the tails
    still read as straight stiff spokes from one knot (a star): each a real S or arc, a fat middle and a wispy tip,
    spread in depth with some falling behind the body, thickness varied, gaps, some overlap with the rump, none
    straight up at 135; (2) the torso still a tube: taper deep chest to narrow haunch, a neck, a shaped muzzle and
    cheeks with a readable nose and eye, the front legs longer (dark stumps); (3) the coat still tan-brown: a warmer
    rust on the back and tails, darker flanks, a cream belly, the tails' fur pile not combed hatching, fur tufts
    breaking the outline at the tail edges and haunches; (4) damp or dirt at the paws, some matting. The draft is
    made by `fox_draft.py` (scratchpad, not committed: imports `render_chars` and calls `render_animal("fox", ...)`
    with `RENDER_DRAFT=1`, `ANIM_DIRS=135`, `ANIM_ONLY=Idle,Appear`, ~8 s; then from the repo root a sheet: the
    board's Yes row (`style_review.YES`, `board_path`), fox.zip's and the draft's frames over `tiles/saltmere/grass.png`
    in 176x184 windows cropped at (40, 36) of the 256 px frame, 1x and 2x; then `style_check.py` on the strips copied
    as `sprites/fox/Idle_135.png` and `Appear_135.png`).
  - Since T113 (2026-12-05, drafts `tools/mockups/fox_draft.png`, `fox_draft2.png`): T113's draft was
    rendered at half size in the frame's corner (`fox.blend`'s own 50% render size; `setup_render` now sets
    100%, and the fox's metres were halved, `ref` 1.5 m, so it kept the drafted size). In `render_chars.py`:
    `reshape` (ears taller, chest and haunch fuller), `ruff` (a UV Voronoi displacement for a ragged
    outline), marks by the normal (`"N"`: darker flanks), `grain_contrast` and a `(u, v)` fur scale,
    stockings to the elbow and a larger dark muzzle, `tails` from a `"pose"` table (each tail its own
    length and three spans; roots spread; tufted; a darker underside; a soft fade to cream). The art lead:
    REVISE on draft 1 (a splayed hand of tails, no grain, muddy brown, a sausage body) and on draft 2
    (fixes still open, below). Owner on draft 2: "Bigger, next session".
  - Next: **the size first**: fox.zip's (about 1.5x the drafted; measure fox.zip's Idle 135 frame against
    the draft's, then `ref` and the tails' metres with it, frames still 256 px). Then the art lead's draft 2
    fixes: (1) a fox's shape at 1x: a tapering torso, a readable neck, head and muzzle, legs with the black
    stockings; (2) the tails longer, tapering, curved and fluffy with tufted tips and clear gaps between them,
    no stubby cones out of one knot, none straight up; (3) a warm rust-ochre on the back and tails, a cream
    belly and tail tips, darker flanks (it read flat chocolate, the tone of the bark and mud), the pile's grain
    reading as fur, not coarse pixel noise; (4) ears upright and clear of the tails. Saturation stays under
    the character limit (0.45; draft 2 measured 0.43).
  - Why: T113 (owner, draft 2: "Render all but the fox"; its own card).
    The rebuild on T106's rig was drafted twice
    (`tools/mockups/chars_draft1.png`, `chars_draft2.png`); the art lead's
    last word REVISE: the body one flat tan with no fur grain and no
    darker legs, muzzle or belly; the seven tails a stiff, paddle-like fan
    of near-identical lobes on one flat shape. `fox.zip` stays in the game
    until this passes.
  - `render_chars.py` `ANIMALS["fox"]`, `tails()` and `dissolve()` (T113's
    code, never packed): the coat darker, the photographed pile's grain
    reading, dark legs, muzzle and belly; the tails separate and tapering,
    more spread and overlap, a darker underside; the Appear speckle as
    drafted (passed at draft 2). Size and clips as drafted (body ~1.35 m,
    256 px frames, Idle, Run, Attack, Death, Appear).
  - Draft: the fox's Idle and Appear in one direction
    (`tools/mockups/fox_draft.png`, T113's sheet: `chars_draft2.png`'s
    layout).
  - Full set: the fox, 5 clips in 8 directions at 256 px: here (~15 min;
    a 128 px frame renders in ~0.6 s here, T113).
  - Test: all tests pass (`playthrough`, `wildlife`).
  - Images: `tools/mockups/fox.png`, viewed once.
  - Files: `tools/render_chars.py`, `tools/pack_sprites.py` (`PACKS`
    empty), `sprites/fox`, `data/sprites.gd`, `fox.zip` (removed),
    `tools/style_ledger.json`, `CLAUDE.md`.

- [ ] **GATE 13d** — the owner looks at the town in the web build again
  (T108-T114): the rocks, their shallows and stairs; the quay wall and its
  steps; the rampart's gates and platforms; the island's jetty, stair and
  boardwalk; the lighthouse and the board roofs; the props, boats and
  shore decals; the Tarred Gull's and the lighthouse's furniture; the
  people, the boar and the many-tailed fox. Play notes: does the town
  pass now (if so the dungeons are next; if not, which part, and what
  reads wrong)?

### The river valley and the mill (owner request, 2026-12-04)

Owner: "I would like to add a tiled roof mill further up a river valley,
the river could change path to be closer to the town if needed but the
mill should be about 30 seconds walk up stream from the town." Asked with
`tools/mockups/mill_plan.png` (two ways, both moving the river's last
stretch past the east gate: A, the mill in the river meadows, 30 s up the
river path but 14 s by the road north; B, up a new glen through the
scarp, ~28 s by any way): "Im happy for anything beyond the town to be
completely changed to accommodate this. The green area around the town
can be expanded if necessary." Roof: "Clay pantiles". When: "After Gate
13d" (the re-render cards first). What the map holds today (measured on
`data/world_saltmere.gd`, 8 directions, 0.18 s a tile): the river is
9-19 s from the gates and meets the sea at x 220, 50 tiles east of the
town; the road north reaches the river meadows in ~60 tiles, so no point
in them is 30 s away; the Warrens' mouth is 163 tiles (29 s). Gate 13d's
review may re-order these two against the dungeons.

- [ ] **T115 The river valley** — model: top model (budget 60) —
  `sketch`
  - Why: the owner's request above: the mill ~30 s up a river valley
    from the town, the land beyond the town free to change.
  - `gen_world.py`'s province code re-lays the land beyond the town round
    one river (the town's 80 columns, with the north-east wood, the
    island and the rows south of the town, unchanged; so is `town.py`):
    - the river meets the sea beside the town, past the east gate: the
      coast road (`EAST_ROAD`, on to the east track) crosses it on a
      bridge of plank ground (`#`, as today's two) just past the town's
      east edge (x ≥ 168, so the stamp is untouched); its old mouth at
      x 220 and the ford go;
    - its valley runs inland from there, green (the meadow country round
      the town widened up it, owner), its sides the ridge's and the
      scarp's crags (`^`: the rock kit comes to the province later), so
      the upper valley is shut off from the meadows and the roads: the
      only way to its head is up the valley. The mill's site at the head
      is **~165 tiles (30 s) from the nearest gate by A\*, whichever way
      you walk**, printed on the picture with the mouths' walks;
    - a path up the valley on the river's bank (`,`, the river path); at
      the site a weir across the river and a mill race (water tiles) along
      the mill's down-screen side, the yard and the path in front of it
      open ("Places made for the camera");
    - keeps: the Warrens' mouth ~29 s and the Hollow Deep's ~64 s from
      the north gate; the countries (Ember's heath, the Hollow's moor and
      barrows, the salt marsh, the oak woods); the landmarks (moved with
      the land, none in the valley's path); the hunting grounds toughening
      with distance (`spawns.gd` from the walk, as now; a list in the
      valley like the meadows'); the road north, the passes and the Gap
      (moved if the valley needs it). One river: the meadows' branch may
      stay as a tributary, its bridges with it.
    - One way to start (not a decision): the river rises in the east
      where the ridge and the scarp close in (x ~235-245), flows west down
      the meadows' east end, turns south through a gorge in the ridge at
      x ~176 and runs down the town's east side; walls from the ridge's
      east arm to the scarp close the upper valley off from the road
      north and the east track. The sketch on `mill_plan.png` (the
      gorge, the bridge) measured 30 s up such a river path.
  - Draft: `gen_world.py --province tools/mockups/valley_draft.png` (the
    river, the valley, the site, the walks), sent to the owner with one
    tap question; at most two rounds. Then the game's rows.
  - Test: `gen_world.py`'s checks print the walks (the mill's site
    165 ± 15 tiles by any way); `run_all.sh` passes (`playthrough`,
    `supply`, `wildlife`, `screenshots`; `big_map.gd` times the load).
  - Images: the draft picture; one in-game shot of the bridge by the east
    gate and one of the valley's head (1920×1080), viewed once.
  - Files: `tools/gen_world.py`, `data/world_saltmere.gd`,
    `data/spawns.gd`, `tools/mockups/province.png` (redrawn),
    `tools/mockups/valley*.png`, `data/maps.gd` (only if an ambience
    zone or a portal moves), `CLAUDE.md` (the province paragraph).

- [ ] **T116 The mill** — model: top model (budget 80) — `final`
  - Why: the owner's request above: "a tiled roof mill"; the roof "Clay
    pantiles".
  - `render_buildings.py` kit one-off `mill` (`--kit mill`; the kit's
    camera, sun and passes, `KIT_ONE_OFFS`), at 1x: a watermill of two
    storeys, its ground storey on the water side in rubble stone (the
    well's), the upper storey the town's daub between dark timbers (one
    look); a new roof, `pantile_roof`: modelled S-shaped clay pantiles in
    courses (a CC0 Poly Haven clay roof-tile photo for colour and wear,
    fetched by `fetch_textures.py`; the session picks it from the API's
    list), sizes and set varying a little, a few slipped, cracked or
    patched, the ridge in half-round tiles bedded in mortar, a ragged
    eave, lichen and moss on the lowest third (`roof_age`), muted and
    worn (STYLE.md); a wooden waterwheel ~4 m across on its down-screen
    wall over the race (wet, weedy and dark at the water), its sluice and
    launder; the door on the yard (south or east wall), its lantern
    (`lantern_kit_mill`, lit at night). The weir a `render_rocks.py`
    piece (`weir`) in the quay's worn stone (`block()`), water over its
    lip as the map's water. Round it the existing props (sacks as
    `goods`, `crates`, `@handcart`, `barrel`) and a leaning millstone
    (`@millstone` in `render_props3d.py`, the well's stone), placed by
    hand.
  - `gen_world.py` lays its footprint (body and door chars, `PIECES`' way)
    and its `KIT` entry, and the weir's `ROCKS` entry, at T115's site.
  - The wheel stands still (a turning wheel is a new system: Later).
  - Draft: the mill and the weir at 8 samples on the site from the game
    camera at 1920×1080, by day and at midnight
    (`tools/mockups/mill_draft.png`): the art check, Weatherby and the
    Surveyor, then the owner (tap questions: the roof, the wheel's side).
  - Full set: the mill, the weir and the millstone (~4 + 1 + 2 min):
    here.
  - Test: `kit.gd` (the mill in `gym_town_kit`), a route check that the
    river path and the yard keep no tile under the mill drawn in front of
    a hero (`town_view.gd`'s 10% rule, a "to the mill" route); all tests
    pass.
  - Images: `tools/mockups/mill.png`, viewed once.
  - Files: `tools/render_buildings.py`, `tools/render_rocks.py`,
    `tools/render_props3d.py`, `tools/fetch_textures.py`,
    `tiles/saltmere/bld_kit_mill.png`, `bldshadow_kit_mill`,
    `lantern_kit_mill`, `rock_weir*`, `prop_millstone*` and their
    shadows, `data/props.gd`, `tools/gen_world.py`,
    `data/world_saltmere.gd`, `tools/tests/kit.gd`,
    `tools/tests/town_view.gd`, `tools/style_ledger.json`,
    `tiles/CREDITS.md`, `CLAUDE.md`.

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

- [ ] **T107 The dungeons' pieces** — model: top model (budget 70) — `final` (owner, T102: "with the
  dungeons"; runs after T73; Gate 13c added the art lead's other dungeon finds)
  - Why: T102's audit and the art lead's review (`style_review.py --status`): the cave mouth drawn by
    hand (saturation 0.49, flat 90%); the crags' `rock_side` (a bare box face repeating at half its
    width, brown) and `rock_top` (mustard noise with no stone grain, saturation 0.74); the Warrens'
    `decal_bones` (a skull-and-crossbones icon), `decal_ash` (blurred grey ellipses), `decal_crack` (an
    even pen stroke), `wall_side` (straight even brick courses repeated block to block, no damp at the
    foot) and `wall_top` (a real photo, orange-red flecks, a uniform lid).
  - How: the cave mouth as a rendered piece in `render_rocks.py` (a dark opening cut into a tall land
    face, so it joins the crags' look); `rock_side`/`rock_top` from a photographed stone (a Poly Haven
    rock texture at real size) until Later's crag line replaces the blocks; the bones, ash and crack as
    3D decals by `render_props3d.py` (bones scattered, half-buried, in the floor's dust; ash and cinders
    with charred bits; a crack cut into the floor's own photo with a broken lip); the Warrens' walls
    from a photographed stone with broken courses, damp and grime at the foot, in `wall.gdshader`'s
    atlas as now; `wall_top` regraded (its saturation under 0.45) and its edge broken.
  - Draft: the mouth, a crag and the Warrens' cavern at 8 samples: `tools/mockups/t107_draft.png`.
  - Test: `style_check.py --all` lists nothing `OUT`; `style_review.py --status` lists none of these as
    REVISE; `run_all.sh` passes.
  - Images: the draft sheet; the final shot of a mouth and the Warrens.
  - Files: `tools/render_rocks.py`, `tools/render_props3d.py`, `tools/gen_props.py`, `tools/gen_tiles.py`,
    `tools/fetch_textures.py` (the stones), `tiles/saltmere/{cave_mouth,rock_side,rock_top}.png`,
    `tiles/warrens/*`, `data/props.gd`, `data/maps.gd` (if the mouth becomes a piece),
    `tools/style_ledger.json`, `tools/mockups/t107_*.png`.

- [ ] **GATE 14** — owner plays both dungeons to the base from a new save
  on the phone (the dev menu to skip ahead). Play notes: does getting
  through feel like Mir's dungeons (kiting past packs, the crowd at the way
  down); is running past a pack too easy (if so, the next fix: a monster
  already winding up bites a hero who passes); are the floors too long,
  too short or too tangled; are potions and salts too dear or too cheap; is
  dying back to town too harsh; do the hunting grounds toughen right and
  does levelling keep pace, played up from level 1 (not judged at Gate
  13b); any stutter or slow load on the phone (none in the web build at Gate 13b;
  T96's shore field adds ~120 ms to Saltmere's load: if it feels slow,
  bake it in `gen_world.py`); how
  long from a new save to both bosses dead and both chains done (this sets
  v0.1's length)? And the river valley and the mill (T115–T116), if they
  came before it: is the walk up the valley about right, does the mill
  read?

- [ ] **T104b The wrecks' sand, blended into the ground** — model: top model (budget 30) — `final` — low
  priority (owner, after T104's pull request: "blend the sand under the boat to the texture on the floor";
  on T104's branch until Gate 13c brought it in)
  - Why: T104's ship sprite carries its own heap of sand (the game's `sand.png`, darkened), so at each
    wreck a band of rendered sand lies on the map's grass and shore with an edge of its own, not the
    ground shader's. And the ship (12 m) stands on one tile like the boats, so the hero walks through her
    hull (the see-through window shows him).
  - How: the ground does the blending. `gen_world.py` lays the map's sand (`_`) in a ragged patch round
    each wreck (`Z` at (58, 243) and (226, 243)), so `ground.gdshader`'s warped, relief-decided borders
    run sand into the grass as they do everywhere else; `build_ship`'s heap keeps only its wet, darker
    rings against the hull and fades to nothing (a holdout by the same per-ring attribute as `wet`)
    before its edge, so the sprite's sand dies into the game's own sand; shingle and wrack stay on the
    part that is drawn. The tiles under her hull solid (`gen_world.py`), so no one walks through her.
  - Draft: the ship at 8 samples at both wrecks, from the game camera at 1920×1080:
    `tools/mockups/t104b_draft.png`.
  - Test: `style_check.py` all `PASS`; `run_all.sh` passes.
  - Images: the draft sheet; the final shot of both wrecks.
  - Files: `tools/render_props3d.py`, `tools/gen_world.py`, `data/world_saltmere.gd`, `data/props.gd`,
    `tiles/saltmere/prop_ship_0.png` and its `shadow_`, `tools/style_ledger.json`, `tools/mockups/t104b_*.png`.

### Later (decided at a gate, not before)

**Inside v0.1** (ordered at gates; most of it is the slice's art):

- Art after Milestone 13 (owner, Gate 9: the next step for the
  "primitive" feel): ability icons (the HUD's skill rings show names until
  then) and spell effects, richer stalls. Art cards may be `final`
  anywhere since Gate 12d.
- A Quests tab on the HUD with a quest log (T45 has Bag and Talents).
- The mill after T116 (owner request, 2026-12-04; not in its card): the
  wheel turning (an animated piece: a new system), its splash and creak as
  a looping sound spot (`gen_sounds.py`, a CC0 recording), a miller in the
  yard (an existing figure recoloured, as the boatman), the river's
  ambience along the valley.
- The wild fox (owner, T106: "It can be kept as a normal fox similar to the other indigenous creatures"): T106's
  rendered CC0 fox (`render_chars.py` `redfox`: Idle, Eat from its digging clip, Walk, Run; not packed yet) among
  the north-east wood's animals, grazing and running from you like the deer and hares; the many-tailed `fox` stays
  the monster. A small card at a gate (the animals' list, a spawn list, the wildlife test).
- The rock kit in the province and the dungeons (T93b–T93e's "not in
  this card"): the province's crags (`^`) from the kit's faces, crags and
  outcrops, the dungeon mouths set into them, and the dungeons' walls the
  same way; cards once T108's pieces pass (Gate 13b: "needs more work for
  a more seamless look"; Gate 13c: the rocks "need more work").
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
- The palette out (owner, Gate 13c: "No perceived change", twice; off for
  good): `lighting.gdshader`'s palette pass, `tiles/palette_lut.png` and its
  `.import`, `tools/gen_palette.py`, `tools/tests/palette.gd`, the Dev
  menu's toggle and `inv.palette`; with the `main.gd` split, or any card
  that touches `update_lights`.
- `tools/style_board.py`'s No row reads `hedge_side.png`, deleted in T105,
  so redrawing the board stops there: point it at a saved copy when the
  board is next redrawn (T105's Parking lot line, Gate 13c).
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

- `wildlife` failed on CI run 430 (T114: "the hind ran from the hero: 5 tiles away, state flee", one step short of its goal) on a commit that changed only hero PNGs: the cause is the test's fixed 3 s wait. `main.gd` `wild_flee_goal` picks its tile with the unseeded global `randi`, 6-8 tiles from the hero by a path of up to 18 steps; at 3.5 tiles/s a run longer than ~10 straight or ~7 diagonal steps is still going at 3 s. Fix: `wildlife.gd` step 1 waits until the hind leaves "flee" (up to ~8 s) before measuring (a test change, a CI run: past T114's three); the job re-run: for Gate 13d.
- The many-tailed fox (T113b, closed with fox.zip kept): draft 8's code passed the art lead and renders the full set here in ~10 min (the card's last bullet); fox.zip has no licence on record: for Gate 13d.
- Budget (the Quartermaster's first report, CI run 392, T109): texture memory 79-80 MB in the province's barrows, about 80% of the 100 MB limit (WARN at run 392; 68 MB at T99, a step of 1-4 MB with each re-render card since); Saltmere loads in ~310 ms (CLAUDE.md: ~130); web build 106 MB (62 at run 151): for Gate 13d.

- Rock kit (T108, filed HELD): the art lead's points still open at draft 2 (the tall `y2`, corner and end read as slab, chimney and blade; the crags as thin spires; a dark strip along the foot) and the dark scalloped rings in the water under every shore piece in `rock_kit5.png`: for Gate 13d.
- Board roofs (T110, all PASS): the art lead's optional notes: the smithy's chimney a plain box (chips, soot); the long ridge and eave lines straight but for the sag (a slight lean or hip); the loft's plain dark ground-floor band and evenly spaced posts: for Gate 13d.
- Quay and timber (T109, filed HELD): the art lead's points still open at draft 2 (the jetty's and boardwalk's planks and piles still fairly regular, the quay's courses regular, the gates' and platforms' dark timber T98's); `timber.png`'s north gate and north-east platform crops missed the pieces (seen in `timber_draft2.png`): for Gate 13d.
- North-Cornish coast (owner, 2026-12-04, after `gym_cove`): if the scale passes, a gate decides whether Saltmere's province takes the coast (cliffs and coves for today's beach, the ridge and the scarp as tiers of the rock kit, Ember's heath as a tin-mining country: engine houses, spoil, adits, a rust-red stream); needs the rock kit to pass first (Later).
- `gym_cove` draft 2 (the Surveyor's REVISE on draft 1, 2026-12-04): (1) the tier lines and east cliffs still read as an even zigzag: longer straight stretches, a few deep bays, each tier staggered against the next; (2) the moor's tors in two or three clusters with boulders, some at the lips; (3) the spires and the big tree down-screen of the valley's stream and path hide the route: move them up-screen, keep the down-screen bank open; (4) the cliff end and boulder down-screen of the beach cover the way from beach to valley, and the beach is too small to read as a cove: widen it, open it to the sea; (5) the stream a straight band parallel to the cliffs: a bend or two, a wider valley, trees in clumps on its up-screen bank.
- Heights (owner, 2026-12-04, after `gym_hills`): if the owner wants them for Saltmere, a gate decides (a new engine system, outside the v0.1 box). Open: steep faces are the ground photos stretched down the slope (a side projection in `ground.gdshader` for steep tiles, or rendered faces at these heights); a raised map edge shows the void; rendered shadows of props and buildings fall on flat ground (pads under them); the rock kit's pieces sit on flat ground only.
- `gym_hills` after draft 2 (the Surveyor's open points): black voids where raised land meets the map's near edges (fill the edge with sea or ground, or a skirt down from it); the cliff faces the ground photos stretched into vertical stripes, no ledges, no foot or rocks at the sea (a side projection for steep tiles, rendered faces, rocks at the foot); no crest line at the moor's rise; the rolling term in `tools/gym_hills.py` reads as even ridges zoomed out (break it up).

## Log

Older rows are in `PLAN_ARCHIVE.md`.

| Date | Task | Status | Tool calls | CI | Notes |
|---|---|---|---|---|---|
| 2026-12-06 | T114 The heroes' wear | DONE | ~105 of 50 | all 28 local tests pass on the Kaggle renders (Godot 4.7.2); `classes` and `playthrough` again after the fix round; CI run 430 green on the PR (8e47014) after one re-run of its failed job (`wildlife`: the test's fixed 3 s wait, Parking lot); the Quartermaster recorded (`budget.py --run 430 --record T114`: 254 draw calls, 79 MB, no WARN or GREW) | Top model (the owner's session). Kaggle could not render characters: the Quaternius packs were unpacked by hand, so `tools/itch.py` downloads a free itch.io file and `render_chars.py` `fetch_quaternius` fetches both packs when a set needs them (~25 s); the `heroes` group keeps the notebook's COMMAND one line; a dress rehearsal through `kaggle_render.py` from a fresh clone passed. The owner's first run replaced the whole cell with the two lines (15 s, nothing ran); the full cell again. Kaggle: 30 sets in 709 min by OptiX on the T4s against ~4 h estimated here, ~3x slower (a small frame is Blender's per-frame work): character sets now render here (the table, CLAUDE.md). Art check: all 30 in range. The art lead on the full set (asked to, after this session's permission check refused filing draft 3's PASS for it): 25 PASS, 5 REVISE (`hero_sellsword_m_bare`, `hero_saltbinder_m_bare`, three figures: the bare shirts flat, bright, clean); the owner: "Fix them now": the Sellsword's bare dye (0.95, 0.52, 0.46) -> (0.64, 0.41, 0.35), the Saltbinder's (0.84, 0.86, 0.82) -> (0.66, 0.68, 0.64), their 4 bare sets and 4 figures re-rendered here (~8 min a set): ALL PASS on the second look. Ledger: the 30 sets PASS. Over budget: the Kaggle setup, the itch.io fetch, two art-lead rounds and the fix render. |
| 2026-12-05 | T113b The many-tailed fox | DONE (closed by the owner at draft 8: "Stop, keep fox.zip") | ~55 of 60 | none (only `tools/` and docs change: no check) | Top model. Step check passed (no open pull requests, no side records). Draft 7 (`fox_draft7.png`): real hair, Curves strands on the tails in locks and particle fur on the body (fixes on the way: Blender's `hair_length` is 4x `normal_factor`, one field; a particle hair's radius is in the mesh's scaled units; the denoiser smoothed strands back into tubes; a stale `matrix_world` drew the tails' hair 5.8x too big); sat 0.55 past the lifted limit, pure colour 11%; art lead REVISE (a broom of brown tails, the body an even rust, flat value, Appear without embers). Draft 8 (`fox_draft8.png`): tapering locks to a brush, cream-tipped locks, the coat baked to its UVs so the fur wears its marks, ember sparks; sat 0.55, pure 19%; art lead PASS (notes: squirrel-like at 1x, noisy edge on dark ground). The owner asked why the fox cost so much (fox.zip can't be copied: no licence on record and against STYLE.md; no many-tailed model to render, built in code from a 342-triangle fox; the 0.45 limit until draft 6; render snags; per-session overhead), then: "Stop, keep fox.zip". `sprites/fox` filed HELD; not packed. |
| 2026-12-04 | T113 Stools, the merchant's pack, the boar, the fox and the blades | DONE (the fox split out to T113b, owner) | ~100 of 80 | all 28 local tests pass (Godot 4.7.2: `playthrough`, `shop`, `pianist`, `wildlife`, `classes`, `interior` too; worst draw calls 254, texture memory 79 MB); CI run 426 green on the PR (16e4380, after merging T112's #179); the Quartermaster recorded (`budget.py --run 426 --record T113`: 254 draw calls, 79 MB, no WARN or GREW) | Top model. Step check: T112 (first unticked on `main`) was done in open PR #179, unmergeable (a `PLAN.md` conflict after #178); asked, the owner: "Do T113 now". `render_chars.py`: `photo_mat` (CC0 Poly Haven photos box-projected in the object's own coordinates); `stool` (`prop_stool`'s `wooden_stool_01`, its legs drawn out to the seat, darkened, grime up the feet) under the drinkers and the pianist (no more bench of boxes); `gear_pack` (a sagging body in `brown_leather`, a flap, straps and iron buckles, a `hessian_230` roll, tied), the purse in leather; `blade_mesh` (one swept mesh: ridge, thin edges, nicks; the bronze a cast leaf, the fang curved with a serrated back) with `bronze_mat` (patina in patches, edges worn bright) and `bone_mat` (`lambis_shell`'s photo: Poly Haven has no bone); the boar's coat lifted from near-black (`coat_grade` `marks`: a pale snout, mud up the legs, a dark broken crest; the pile's grain; particle-hair bristles tried and dropped, a fin at 45 px); the many-tailed fox on T106's rig (`ANIMALS["fox"]`: its own tail folded by a Limit Scale, seven lofted tails fanned and swaying, `TICKS`; Appear a fine speckle in through embers, `dissolve`), drafted, not packed. Draft 1 (`chars_draft1.png`): art lead REVISE (the fox pink and smooth with comb tails, Appear blotches, the pack too small, the stool pale and clean, the boar dark); draft 2 (`chars_draft2.png`): REVISE on the fox only (flat tan body, paddle tails), the boar a minor note, the rest passed. Owner on draft 2: "Render all but the fox": T113b (before Gate 13d), `fox.zip` stays. Full set here: 13 sets in 44 min (the merchant's frames ~0.6 s each; Kaggle's script cannot fetch the itch.io character packs, unpacked by hand into `tools/.cache/q_ubc` and `q_mco`); `chars.png`. Art check: all in range. Ledger: the 13 sets PASS. Folded in the side records (the side-records row, `gym_cove`, `gym_hills` and their Parking lot lines). Over budget: two art-lead rounds, the step check, the itch.io downloads and the fox's four looks. |
| 2026-12-04 | T112 The tavern's and the lighthouse's furniture | DONE | ~45 of 65 | all 28 local tests pass (Godot 4.7.2 headless: `interior`, `kit`, `town_view`, `rocks`, `boat` too); worst draw calls 254, texture memory 79 MB; CI on the PR not yet read | Rendered here (16 props, 3.5 min: Kaggle not needed). `render_props3d.py`: `wbox` (T109's `rough_block`: bevelled, uneven), boards of varied width (`boards_run`), coursed soot-stained stone (`course_block`), embers glowing in the logs' cracks (`ember_mat`, no flat fill), `patina_mat` (rusted iron, greened brass, pewter), stocked shelves, creased bedding; the table, settle, bed, shelf, cabinet and chair are built in code in place of the CC0 models (same sizes and places); the stair's treads worn bright, its iron rusted; the lens in stepped prism rings. Art lead REVISE on draft 1 (flat bed, benches, piano; boxy bars and hearths); one fix round (grainier stain, creased blanket, rounder edges); art check then passes for 15 of 16, `prop_bench1x2` flat 36% against 35%. Not done: the owner's tap round on the draft, a second art-lead look, and the ledger verdicts (`style_review.py --record`): file them at the owner's word; `--status` lists these as changed until then. |
| 2026-12-04 | Side records (owner request) | DONE | ~25 | none (`.md` only) | Top model; no game code. The owner asked what opening several sessions at once costs. Replayed all 192 merges (2026-11-12 to 12-04): 21 conflicted, 19 over Log rows and ticks in PLAN.md (one `main.gd`, one `build.yml`); ~19 mid-branch merges rebuilt CI (~100 Actions minutes); the expensive case was duplicate cards (T18, T23 on 2026-11-16), gone since "Never twice". Owner: "Yes" to the effects side project's way for all side work: PLAN.md's "Side records" (only the main line writes the Log; others write `side/<date>-<topic>.md`, folded in by the next main-line session). This row is the first such record. |
| 2026-12-04 | Owner request: `gym_cove`, a north-Cornish coast at Mir's scale (a test map, sketch) | DONE (draft 1) | ~42 | see the pull request | Asked after a chat on recreating Cornwall's north coast with tin mines: sea cliffs, a cove, a wooded stream valley and three tiers of tall faces to a moor with tors, all from today's rock kit, no new art (`tools/gym_cove.py` chains the pieces by their joins, floods the sea behind the shore faces, checks every tier is reached by a flight; `tools/tests/cove_preview.gd` shoots `tools/mockups/cove_test.jpg`). Dev menu → Go → "Cove (scale test)" to walk it. Heath left out (its placeholder reads orange); the stream is two tiles of water, which the shore shader widens to a river. The Surveyor: REVISE (five fixes, below), not done in this request (its 40-call budget); the owner judges scale from draft 1. |
| 2026-12-04 | Owner request: `gym_hills`, the land's own heights on the flat plane (a test, sketch) | DONE (draft 1) | ~30 | see the pull request | After `gym_cove`'s tiers read as stratified, the owner asked for cliffs that rise and fall round the valleys: `elevation.gd` (new) lifts the ground mesh's corners, the water's and every position by a per-tile height and shades the ground by its slope; `screen_to_grid` finds the lifted tile under a tap; `tools/gym_hills.py` lays sea cliffs of 4-18 m that sink into a cove, a valley down to it with a stream, a moor to 34 m, capping rises toward the camera so nothing folds; `tools/tests/hills_preview.gd` shoots `tools/mockups/hills_test.jpg` and checks taps (PASS). Only maps with `"heights"` change; the playthrough passes locally. The Surveyor: REVISE on draft 1 (the slopes too faint to read; voids at the map's edges; the valley's fall and the moor's rise not shown; the faces one striped wall); draft 2 shades slopes 2.2 times steeper (`RELIEF`), the rest below. |
| 2026-12-04 | The river valley and the mill (owner request) | DONE (planned) | ~30 | none run (no game code; `PLAN.md` and a picture only) | Top model. Owner: a tiled-roof mill ~30 s up a river valley, the river moved nearer the town if needed. Measured on today's rows (8 directions, 0.18 s a tile): the river is 9-19 s from the gates and meets the sea 50 tiles east of the town; the road north reaches the meadows in ~60 tiles, so nothing in them is 30 s out. Sent `tools/mockups/mill_plan.png` (both ways move the river's last stretch past the east gate: A in the meadows, 30 s up the river path but 14 s by road; B up a new glen through the scarp, ~28 s by any way) and asked: "anything beyond the town" may change completely, the green country round the town may grow; roof "Clay pantiles"; "After Gate 13d". Cards T115 (the river valley, `gen_world.py`: the river by the east gate on a bridge, a valley shut off from the roads, the site 165 tiles by any way; drafted on paper) and T116 (the `mill` kit one-off with a new `pantile_roof`, a still waterwheel, a weir piece, a millstone) after Gate 13d; the turning wheel, its sound and a miller to Later; the v0.1 box and Gate 14's notes name them. Merged `main` (T111, #176) first. |
| 2026-12-04 | T110 Board roofs and the lighthouse | DONE | ~145 of 55 | CI run 410 green on the PR (3c6f46f): all tests pass, `kit`, `town_view`, `rocks`, `boat` and `interior` too; worst draw calls 254, texture memory 79 MB; the Quartermaster recorded (`budget.py --run 410 --record T110`) | Opus (a larger model than the card's Sonnet). `render_buildings.py`: `board_roof` boards of varied width (0.24-0.4 m) in a warm tone each, bowed a little, a few slipped down the slope, broken short at the eave or patched with a fresher piece, a ragged eave over a deck set back 0.2 m, low wandering battens, a few broken; `board_age` (per-vertex `tone` and `up`): the photo's brown, its grain in contrast pivoting on its own mean, damp and moss in clumps only low on the slope. `hewn()` sweeps a chamfered, chipped, uneven, sagging section: the smithy's forge front (posts, footings, plate) and a floor of worn flags; the warehouse's plinth a course of stones of every length and projection with an uneven top, fresher daub patches and boards over a hole. The lighthouse: arrises bevelled, the wash muted and warmed and flaked back to the stone (`flake`), grime denser low (`rundown`), a damp weedy foot (`sea_foot`), rust run under the gallery (`streak_mat` tinted), aged lead with muted verdigris and a rusty, bent rail (`aged_metal`), windows and door in dressed-stone surrounds with sills and drips, glazing that shows the sky, a planked door, a worn step; shape as T100. `KIT_SLICE` falls back to the slice's footprints (`SLICE_FOOT`, town.py's) since T92 moved the town (the smithy could not render). `town_preview.gd` gains `town_roofs` and `town_light` (outside the card's files, for the sheet). Drafts (`roofs_draft*.png`): the art lead PASS on the smithy, REVISE on the lighthouse at draft 1 (not sent: foot, value, lead and iron, openings), PASS on draft 2 (two optional notes, taken at draft 3) and draft 3; the owner on draft 2: "Roof needs more work: too dark and grey, too broken, too stripy and busy"; on draft 3: "Yes, render the full set". Full set here in 20.5 min (the card estimated 5-10). Art check: all five PASS (lighthouse sat 0.20 flat 14%, smithy 0.30/24%, warehouse 0.25/19%, loft 0.28/22%, shed 0.26/20%); the art lead PASS on all five at full samples; ledger filed PASS. Over budget: three draft rounds, four art-lead looks, a flat-check fix (Blender's contrast node crushed the dark photo) and the renders' waits. |
| 2026-12-04 | Reviewers (owner request) | DONE | ~30 | CI run 400 green on the PR (39d0e04): all tests pass; the new Budget step on the summary page (worst 254 draw calls, 79 MB) | Top model. Owner: name the art lead and add other review roles ("All of this sounds great, proceed"). The art lead is Weatherby (`art-lead.md`, the id unchanged); the Surveyor (`.claude/agents/surveyor.md`: a place's layout from the game camera, PASS or REVISE against "Places made for the camera"); the Quartermaster (`tools/budget.py`, a CI step "Budget": draw calls, texture memory, logic, load time, web build and texture sizes against the limits, WARN at 80%, the change since the last recorded card in `tools/budget.json`, seeded from run 392 and the Log's T99-T108 figures). A "Reviewers" section; the Notary, the Gilder, the Regular and a gotchas lint to come as cards at a gate. Its first report: texture memory at 80% (Parking lot). Next session unchanged (T110). |
| 2026-12-04 | T109 The quay, the gates and the island's timber | DONE | ~100 of 70 | CI run 392 green on the PR (36c3753): all 28 tests pass, `rocks`, `town_view` and `boat` too; worst draw calls 254, texture memory 80 MB | Top model. `render_rocks.py` `block()` sweeps a chamfered, chipped, checked, sagging section along every timber and stone (`hewn_post`, `lashing`, `pile_weed`, `joint_weed`): the quay's stones on tilted beds, some split, a damp band, weed in the joints, its coping varied and set unevenly with moss over the lip, its stair coursed under worn dished treads; the gates hewn, pegged and strapped, a brace a leaf; the platforms leaning, X-braced and lashed; the boardwalk's and jetty's planks of varied width and tone, sagging between leaning, wet, weedy piles. Four drafts (`timber_draft*.png`): the art lead REVISE on drafts 1 and 2 (open points to the Parking lot); the owner on draft 2: "The texture of the boardwalk is different to the stairs and jetty" (the jetty's planks lifted to the boardwalk's tone, `JETTY_LIFT`); on draft 3: "The quay needs more work, only one side has been re-rendered" (draft 4 the whole quay); on draft 4: "Yes, render on Kaggle". Kaggle stayed queued over an hour; the owner: "Still queued, render here": the 21 renders here in 10 min (estimated ~21). Footprints as before (`KEEP_FOOT` keeps the quay's and the jetty's where the new rays differ by a cell). Art check: all 21 PASS. Ledger: the 15 pieces filed HELD (the art lead's last word REVISE, the owner's pass). Over budget: four draft rounds, two art-lead rounds, the Kaggle setup and wait. |
| 2026-12-04 | T108 Rock kit v4 | DONE | ~135 of 80 | CI run 390 green on the PR (b927f6a): all tests pass, `rocks` and `town_view` too; worst draw calls 255, texture memory 79 MB | Top model. The ground layers at the foot (skirt, shallows, foam, a tread's moss) are their own material kinds: the stripes and pale squares came from a few sine waves in vertex alpha, now a smooth envelope broken per pixel by fBm noise in the material; ends get fallen stone (`end_heaps`), short runs' stones shrink to fit, crags stand on lying boulders, plants capped at 1.15x real size and no sorrel, wrack as clumps of blades, boulders their own foam, sand, weed and soil, the flight's steps vary under one cap each (chipped round nosing, a hollow, a slope, moss). Three drafts (`rock_kit5_draft*.png`): the art lead REVISE on drafts 1 and 2 (open points to the Parking lot); the owner on draft 2: "Nearly done, where a cliff or any texture meets salt water the texture cannot be grass" (draft 3: a shore face's grass ends where its lip meets the sea, `gen_world.py` turns grass touching the sea to sand, 247 tiles, and `gym_rocks` too). Full set on Kaggle (~70 min against 1.5-2 h estimated; branch `kaggle-render-20261204-0945` merged; footprints as at draft 3, `gym_rocks` re-keyed for the crags' and tall ends' new offsets). Art check: only T109's quay pieces OUT. Ledger: the 52 pieces filed HELD (owner, asked: "HELD as they are"; recording them PASS was refused by this session's permission check). Over budget: three draft rounds, two art-lead rounds, the owner's Kaggle setup (a ConcurrencyViolation, the full cell) and the 70-minute wait. |
| 2026-12-04 | Gate 13c review | DONE | ~45 | none run (no game code); CI run 383 green on the PR (032631e: it changes `build.yml`'s summary step); `main` green (run 382, T106's merge) | Top model. Step check: `main` at T106's merge (#170), no open pull request. The owner's message carried the template's "<owner fills in>", so two rounds of tap questions. Town: "Need more work" on the rocks, stairs and quay and on the island and lighthouse (no detail typed). Salts: "Yes, as they are". Palette: "No perceived change" again; it loads (T94b's test), but built from our own shots it moves `palette.png` by 3-6/255 on average: off for good (owner), its code to Later. Unmerged branches: T101's session went on after PR #165 merged (2026-12-03, on the owner's word: STYLE.md's rule 5 "Not blocky", `tools/style_review.py` and its ledger, the art lead over all 228 assets, 107 PASS and 121 REVISE, re-render cards T103-T113, the art lead on Sonnet, where renders run) and never had a pull request, while T102's shorter list ran on `main` as T103-T106. Asked, the owner: "Bring in, before dungeons"; the boar, blades and fox kept at T102 and T106: "Re-render them too". Merged here (`style_check.py`'s `EXCEPT` keeps only the art lead's: the crates, the rusty blade); T103-T106's 24 pieces filed PASS in the ledger (109 REVISE left); the branch's cards re-written as T108-T114 (the owner's two areas first), then GATE 13d, before the dungeons; the crag blocks and the Warrens' art joined T107. T104's branch held T104b (owner request, low priority): in the queue after Gate 14, with T104's Parking lot line (the hull walkable). Other branches' Log rows (T100's CI runs, T104's run 373, T105's) folded into the archived rows; those branches, T94b's two copies, the Kaggle page's first copy and Kaggle's test branches on the stale list. Since Gate 13b: T94b ~14 of 20, T95 ~40 of 50, T96 ~46 of 60, T97 ~85 of 65, T98 ~80 (stopped) and ~115 of 70, T99 ~175 of 75, T100 ~125 (stopped) and ~185 of 70, T100c ~30 of 40, T100b ~85 of 60, T101 ~30 of 30, T102 ~27 of 25, T103 ~75 of 60, T104 ~120 of 60, T105 ~75 of 60, T106 ~85 of 60, T69 ~45 of 50: ~1,440 calls on ~855 of budget; the code cards kept theirs, the art cards ran 1.2-2.6x (the owner's draft rounds, the art lead's revise rounds, the renders' waits), so T108-T114 are budgeted 50-80. Parking lot cleared: the hull into T104b, the unused tufts into T111, T96's load time into Gate 14, `style_board.py`'s No row to Later. Archived Gate 13b's note and fixes, the style gate and fixes, T69, Gate 13c's line and their Log rows. |
| 2026-12-04 | T111 The shore's small things and the outdoor props | DONE | ~55 of 70 | town_view, boat, interior, rocks, kit pass locally (Godot 4.7.2 headless); CI on the PR not yet read | Rendered here (all 17 kinds ~8 min: Kaggle not needed). Decals pebbles/shingle (scanned `boulder_01`/`rock_07`, tinted), shells (modelled scallop/whelk/mussel), wrack (kelp ribbons, pods), hatch (hewn worn trim); stones (menhir, cairn, barrow, shrine, tower: scans, the tower hewn courses); handcart, lamppost, hurdles (`rough_block`/`beam`/`post`: bevelled, uneven hewn timber, woven withies); boats' oars whole, weathered paint, canvas furled sail, mesh net. `coast_rocks_05` is over 300k polygons so is not used. gen_tiles.py stops painting them; heath gets `tuft`. Art lead: round 1 REVISE, round 2 PASS hurdles, tower; REVISE lamppost, rowboats, fishing boat (still too clean). Round 3 (moss, green hull, stains, lean, tilted thwarts) was not re-reviewed (budget): those four are REVISE in the ledger, the other 21 assets unreviewed. Parking lot: re-review round for T111's boats and lamppost; the decals' sheet is too small for the art lead to judge. |
| 2026-12-05 | T113b The many-tailed fox | STOPPED (owner at draft 2: "Bigger, next session") | ~55 of 60 | none run (no game code or sprites changed) | Top model. Step check: T114 STOPPED; its branch's unmerged last commit named T113b next (merged here). Found T113's draft fox rendered at half size (`fox.blend`'s 50% render size): `setup_render` sets 100%, `ref` halved to keep the drafted size. Draft 1 (`fox_draft.png`, art check sat 0.50 OUT, toned to 0.44 PASS): art lead REVISE (a splayed hand of tails, no grain, muddy, a sausage body). Draft 2 (`fox_draft2.png`, sat 0.43 PASS): each tail its own pose and length, ragged outline, ears taller, chest and haunch fuller; art lead REVISE again (a log body, stubby tails from one knot, flat chocolate, ears lost). Owner: bigger, next session (the card holds the size and the four fixes). Not packed; `fox.zip` stays. |
| 2026-12-05 | T113b The many-tailed fox | STOPPED (owner at draft 4: "Stop, next session") | ~58 of 60 | none run (no game code or sprites changed; Godot imported, unused) | Top model. Step check passed (no open pull requests). Measured fox.zip against draft 2: the same frame extent, but its fox stands ~55 px feet to ears against ~35, so `ref` 1.5 to 2.25 m and the tails with it. Draft 3 (`fox_draft3.png`; art check sat 0.52 OUT, toned to 0.43 PASS): longer legs, the head on a neck, a waist, bushy brush tails, a lighter warmer grade; art lead REVISE (sausage tails like a hand, a tube body, grey-brown, small ears). Draft 4 (`fox_draft4.png`, sat 0.43 PASS): pointed tufted cream tips arcing sideways, ears taller and dark, thicker stockinged legs, a dark nose, a cream chest, stronger grain and ruff; art lead REVISE again (star of straight tails, tube body, tan not rust, no tufts or dirt). Owner: "Stop, next session". Not packed; `fox.zip` stays. |
| 2026-12-05 | T113b The many-tailed fox | STOPPED (owner at draft 6: "Stop, lift the limit") | ~52 of 60 | none run (no game code or sprites changed; Godot imported, unused) | Top model. Step check passed (no open pull requests, no side records). Rebuilt `fox_draft.py` (scratchpad). Draft 5 (`fox_draft5.png`, five rounds here; sat 0.43 PASS): tails as arcs ending in rounded cream brushes, the forequarters lifted, a pointed muzzle, eyes, the hue toward rust, dirt and matting; Appear's black blots were Cycles' transparent bounces; art lead REVISE (a star of fat fingers, a sausage body, a plastic coat, grey-brown; a black strip that was the sheet's crop). Draft 6 (`fox_draft6.png`, sat 0.45 PASS at the limit): longer tapering tails, two trailing, pointed ears and muzzle, finer grain, patches; art lead REVISE again (clay tubes with no hair, the grain unseen, grey-mauve, flat light; Appear passed). Owner: "Stop, lift the limit" (the fox's coat may pass 0.45). Not packed; `fox.zip` stays. |
| 2026-12-05 | T114 The heroes' wear | STOPPED | ~40 of 50 | none run (no game code or sprites changed) | Sonnet. `render_chars.py` `grime_attr`/`wear_nodes` (grime at hems, cuffs, boots; scuffs, stains, cloth bump), padded dye (0.62, 0.55, 0.4), ember dye (1.0, 0.45, 0.27), Ashcaller soot lifted. Art lead REVISE on draft 1 (flat mustard, ember near black, no visible grain); draft 2 (`tools/mockups/heroes_draft.png`) is muted olive-brown but the wear still reads faint at 2x and the ember still dark: not re-reviewed. Full set (24 sets + 6 figures) not rendered; the Q packs are in `tools/.cache` only for this session. |
