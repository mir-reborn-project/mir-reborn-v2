# Mir Reborn — build plan

Read this file at the start of every session, after CLAUDE.md. It says what to
build next and how much effort a session may spend. **Economy of usage is the
first priority: a small finished task beats a large unfinished one.**
Finished milestones and older Log rows are in `PLAN_ARCHIVE.md`. Do not read
it unless a card points you there (gate reviews may grep it).

## Next session (the owner's instruction; rewritten at the end of every session)

- **Before starting:** this session's pull request (T107 the dungeons' pieces) changes only `tools/` and docs, so it has no CI check: merge it. T107 **STOPPED** at its budget (70 tool calls) during its first draft round: the cave mouth piece, the three rendered decals and the new crag and wall textures are coded and drafted, but not yet reviewed or in the game; the draft is `tools/mockups/t107_draft.png`. Gate 14 decides how to resize it. Then open the web build on itch.io (or, for the phone, Actions → Build Android APK → Run workflow on `main`, then install the APK from the `dev` release) and play both dungeons for ten minutes, using the dev menu to reach anything far away.
- **Model:** top model
- **Paste this as the first message:**

  > Gate 14 review. Read PLAN.md and run the review. Open a pull request when done. My play notes: <owner fills in>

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

- **Which cards.** At Gate 13d: **T70 and T71** (code: the floors'
  engine and their generator) may run beside the effects cards
  T117–T120 (renders, `fx.gd`, `hud.gd`, never `main.gd` or `world.gd`),
  so the dungeons start while the effects wait on the owner's taps; T72
  onward wait for both. Render cards still run one at a time ("Art
  cards"). A gate may mark cards that can run side by side; no card
  after a `GATE` starts before that gate's review.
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
  or a woman (Gate 11), each with a trainer in Saltmere who teaches four
  abilities and three passives, talent trees that reshape them and stones
  set into them (owner, 2026-12-07: `SKILLS.md`, T121–T127); both quest chains; levels 1–15 (T54 set the cap,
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

## Art cards (Gate 13c's rules for its re-render cards; standing since Gate 13d)

A card that makes or re-makes art:

- keeps what the owner chose at a gate or in a draft round (the card
  names it) and fixes how it is made: photographed materials, wear,
  bevels, broken outlines, one sun (STYLE.md's rules 1-5; an asset's
  reason is its line in `style_review.py --status`);
- judges the look at **1920×1080**
  (`xvfb-run -a -s "-screen 0 1920x1080x24" <godot> --resolution 1920x1080 …`)
  and follows "Places made for the camera";
- renders a draft first, runs the art check and the art lead on its
  sheet, then sends it to the owner (below); at most three draft rounds
  before the owner's word;
- renders the full set once, where "A draft first" says, then files the
  verdicts: `style_review.py --record PASS <keys> -- "<card>: art lead
  PASS on draft <n>; owner: <their words>"`, or `--record HELD <key> --
  "<their words>"` for a piece the owner keeps as it is. It is done when
  `--status` lists none of its assets as REVISE or changed (`fx/`, `ui/`
  and `items/` are not in the ledger: the art lead's verdict goes in the
  Log row);
- runs one at a time with other render cards: two renders at once
  overwrite `data/props.gd`;
- has a budget from T103–T114's runs (45–145 calls, 1.2–2.6x their
  budgets: draft rounds, the art lead's revise rounds and the renders'
  waits), so art cards are budgeted 55–90.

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
  | effect strip (`render_fx.py`, T117) | ~1-6 s a strip (T117: the Sellsword's 15 slots 61 s at 32 samples, its two dust strips of volume noise ~50 s of it); fire of volume noise ~3-6 s a 96-128 px frame at 8 samples (T118: the Ashcaller's 10 slots 237 s at 8 samples; at 32 samples its eight shared slots 220 s, `fx_fire_band` (10 frames of 320 x 248 at twice the samples) 332 s and `fx_pillar` 43 s; T118b: `fx_wildfire` (10 frames of 224 x 200 at twice the samples) ~140 s at 8 samples, ~220 s at 32 (beside a Godot test); Mantaflow fails in the pip bpy 5.3 build; T119: the Saltbinder's 9 slots 48 s at 32 samples, `fx_rot`'s volume 40 s of it, the same at 8) |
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
gate and its fixes (T101–T106), the supply run (T69), Gate 13c and its
fixes (T108–T114, T113b) and Gate 13d's line are in `PLAN_ARCHIVE.md`.
T31 (forge glow) is a tweak: the owner sets the light in the dev menu
(Lights tab) and pastes the Copy lines into a tweak session. T32 (people
at home) waits in Later until after the slice (owner, Gate 8).

Gate 13d, 2026-12-06 (the owner's message was "Gate 13d", no notes, so
the review asked with two rounds of tap questions): **the town passes**
("Yes, it passes"): Saltmere's town is done for v0.1; the art lead's
points still open on its pieces are Later's "Town polish". Next (owner):
"I would like to re-render the abilities. I think they are created in
python", the effects and the HUD's icons (asked: "Effects and HUD
icons"): T117–T120 below; then **the dungeons** (owner: "Dungeons"),
T70–T73 and T107 to Gate 14; the river valley and the mill (T115–T116)
after Gate 14. The test maps' branch (the Dev menu's Go buttons for
`gym_rocks`, `gym_cove`, `gym_hills` and `gym_blend`, an owner request of
2026-12-04 that never had a pull request) is brought in; heights and a
Cornish coast for the province are parked in Later, v0.2 ("Bring in,
park the rest"). T111's and T112's 30 pieces, never filed, had the art
lead's one look (owner: "Art lead looks once"): 25 PASS, 5 REVISE (Town
polish). The wildlife test's flake is fixed (it waits for the hind's run
to end). The many-tailed fox keeps `fox.zip` (T113b) until before any
public release (Later).

### Gate 13d fixes — the abilities rendered (owner, Gate 13d)

Owner: "I would like to re-render the abilities. I think they are created
in python" (the effects and the HUD's icons, asked). Today `fx/` holds 30
textures for `fx.gd`: most painted in numpy and PIL by
`tools/fx/gen_fx.py` from the effects mock-ups' code (runes, rings,
sigils, Cleave's sweep, the fire pillar and band, pools, ash, salt, the
hands), the lightning drawn as `Line2D` polylines (`fx.gd` `bolt`), and
two CC0 packs (Kenney's smoke, OpenGameArt's fire). Every card here:

- **keeps every choice the owner made in EFFECTS.md** (sections 3-7 and
  5b-5d: the moves, shapes, sizes, timings, colours, the power moves'
  colours, "few clean lines", fire from the feet up, the runes that
  light with kill power, spells keeping their ring lines) and `fx.gd`'s
  choreography: only the pictures change, and an effect that was a
  tween of a still becomes a short flipbook where the card says so;
- **renders them in Blender** with a new `tools/render_fx.py`: the
  game's camera (pitch asin(64/96), real size: a tile 96 px, the hero
  88 px; `RENDER_DRAFT=1`), each effect a strip of 8-12 frames at
  128-256 px (`fx.gd` already plays 8-frame strips, `hframes`); light
  (glows, fire, lightning, sigils, runes) rendered as emission on black
  for additive blending, no glare (the game's lights add the bloom);
  the physical layer (dust, smoke, stone, ash, salt, water, rot) with
  alpha, shaded by the game's one sun, in normal blending (EFFECTS.md
  section 3); smoke, dust and fire from Blender's own simulations or
  volume noise, solids from photographed materials (the rock library's
  scans, the Poly Haven photos the props use); the runes and sigils are
  the owner's glyphs (read from `tools/fx/` by import, never edited
  there) as thin bevelled emissive strokes; no shape drawn in 2D;
- **keeps the slot names** (`fx/fx_<id>.png`; a new strip is
  `fx_<id>.png` with its frame count in `fx.gd`); `fx/CREDITS.md` says
  which script makes each slot; `tools/fx/` (the effects side project's
  files: EFFECTS.md, its scripts and `effects_*.png`) is not edited, and
  `gen_fx.py` is not run over the rendered slots again (the card's line
  in CLAUDE.md says so);
- **the phone budget** (EFFECTS.md section 8): every strip no wider than
  2048 px; `fx/` in all under **8 MB of texture memory** when the three
  classes are done (about a third each), so the Quartermaster's worst
  area (79 MB at T114, WARN) stays under 85 MB; draw calls under 400 in
  `fx.gd`'s busiest cast (`perf_render.gd`);
- **is judged in motion**: the draft is `tools/tests/fx.gd`'s shots
  (`FX_EACH=1`, the Warrens' cavern, 1920×1080) of the class's casts,
  two moments each, today's beside the draft, as one sheet
  `tools/mockups/fx_<class>_draft.png`; the art lead judges it against
  STYLE.md (light may be bright, the physical layer muted and worn;
  `fx/` is not in the ledger, so its verdict goes in the Log), then the
  owner (tap questions: which reads better, what still looks painted);
  at most three draft rounds; the full set where "Art cards" says;
- touches `fx.gd`, `crew.gd` (only where it names a texture) and the
  files listed, never `main.gd` or `world.gd` (T70 and T71 may run beside
  these cards: "Side by side").

- [x] **T117 The effects renderer, and the Sellsword** — model: top model
  (budget 90) — `final`
  - `tools/render_fx.py` (above): its camera, the strip writer, the two
    passes (emission on black, the physical layer with alpha and the
    sun), `--only <ids>`, `--sheet`; then the Sellsword's effects.
  - Cleave: the half-moon sweep a motion-blurred smear of the blade's arc
    (Cycles' motion blur along the swing, the bronze's sheen), broken up
    like motion blur, not a neon line; the Fury half ring of runes on the
    floor (`fx_runes_fury`, `fx_ring`). Reaper: the turn's smear, the
    violet column of electricity (wide at the base, forking above the
    head, growing through the turn), the thunder strike's bolt, the cone
    crawling over the floor and the spikes up from under each mob: the
    lightning as rendered strips of branched bolts (a few variants each:
    `fx_bolt`, `fx_column`, `fx_spikes`), white, tinted violet (red in
    the power move) as now; `fx.gd` `bolt` and `thunder` draw them as
    sprites in place of `Line2D`. The hit: a flash and rendered sparks
    and grit (`fx_spark`, `fx_glow`).
  - Iron Skin: the shield sigil above the head (`fx_sigils`' shield
    cell); the cracked pale stone over the body and the dust it sheds,
    from the rock library's scan (`fx_cracks`, a dust strip); Unbroken's
    healing motes; the power move's crimson cracks.
  - Shoulder Rush: the dust wake and skid marks (a dust strip rendered
    from a smoke simulation, `fx_smoke_*` replaced: Kenney's pack goes),
    the floor cracking (`fx_cracks` from the Warrens' own floor photo,
    with a broken lip and grit), Battering Ram's ring of dust; the
    afterimages stay the hero's own sprite (as now).
  - Draft: Cleave (rank 1), Reaper's thunder strike and Iron Skin:
    `tools/mockups/fx_sellsword_draft.png`.
  - Full set: the Sellsword's strips (time the first; "Art cards").
  - Test: `tools/tests/fx.gd` (each cast makes its effect and clears
    away) and all tests pass; `perf_render.gd` under budget.
  - Images: `tools/mockups/fx_sellsword.png`, viewed once.
  - Files: new `tools/render_fx.py`, `fx.gd`, `fx/` (the slots above,
    `CREDITS.md`), `tools/tests/fx.gd` (a slot's name or frame count),
    `tools/mockups/fx_sellsword*.png`, `CLAUDE.md` (`fx.gd`'s paragraph,
    the pipeline list, the table of render times in PLAN's "Art cards").

- [x] **T118 The Ashcaller's effects, rendered** — model: top model
  (budget 75) — `final` — **finished 2026-12-07 with look A** (owner: "The effect looks better when A is showing in
  the Dev menu"); restarted 2026-12-06 in two sessions at once, both looks in the game until the pick
  (three draft rounds; owner on draft 3: "Closer to the mock-up". The drafts are
  `tools/mockups/fx_ashcaller_draft*.png`; the strips and `fx.gd` of draft 3 are
  in commit `e48dd68` on branch `ccr-ad4d2e15-xlh253`, the builders in
  `tools/render_fx.py`; the game keeps today's fire.)
  - **Restart brief** (owner after the stop: draft 3's Flashfire "looks like a ring burner
    on a stove"; he had chosen "One more round first" on draft 2, the form dropped it; "I will
    tell you if you can't tell the difference yourself"). Against `effects_flashfire.png`'s
    wave and reach: (1) the wave is a **body of fire**, a band about a third of the radius
    deep packed with flames of every size, tallest at the crest, shrinking, scattering and
    turning to embers toward a scorched middle, not one row of like flames; (2) the crest a
    **continuous curtain** with a lip curling out and uneven heights, not repeated cones;
    (3) **hot and bright**: white-hot where it is thickest, orange at its edge, a wide warm
    glow on the floor (draft 3 dim and thin); (4) the **pillar wide and soft** (about 1.5x
    the hero's width, a white core), not a beam; (5) the power move's blue only a **thin
    edge**: no blue rim ring, the Cinders glyphs dimmer. So render the wave whole: a new
    game-camera strip of the band expanding (8-12 frames, the crest and the dying fire
    behind it in one volume, `fire_mat`), in place of `fx_fire_band` plus a row of torches;
    keep torches for the fire under each foe and Wildfire. Check the same "stove" read on
    Wildfire's ring of tongues. Then the art lead, then the owner.
  - **Finish** (with the owner's pick of look A or B; the rest of the Ashcaller's strips are
    shared and rendered at full quality): keep the picked look, delete the other's strips and
    code (A: `fx_fire_band`, `fx_pillar_a`, `flashfire_a`, `wildfire_a`, `wave_sprite_a`; B:
    `fx_wave`, B's `fx_pillar`, `wave_reach`, `wave_time` and B's `flashfire`/`wildfire`),
    `fx.flash_look` and the Dev menu's "Fire look" button. If A wins: rename `fx_pillar_a` to
    `fx_pillar`, and bring its builders (`fx_fire_band`, `fx_pillar` in `tools/render_fx.py`) from
    commit `f03c589` on `ccr-ad4d2e15-xlh253` in place of B's `fx_wave` and `fx_pillar`. Then
    CLAUDE.md's `fx.gd` paragraph, `fx/CREDITS.md`, the Log row, the budget, the tick.
  - Fire from a Blender fire simulation (Mantaflow, or volume noise if a
    simulation is too slow here), rendered as strips in place of the CC0
    fire pack (`fx_fireball`, `fx_burst`, `fx_torch`): one look for every
    flame in the game's effects.
  - Firebolt: the glow at the hands, the bolt and its ember trail, the
    burst on the hit; the Cinders ring (`fx_runes_cinders`). Wildfire:
    flame tongues round the target and a scorch that stays (`fx_burnt`, a
    charred patch rendered like T103's decals, its shadow baked in).
  - Flashfire: the straight, thick pillar falling from above the head
    (`fx_pillar`), rolling out as a wave of fire with small flames along
    its crest (`fx_fire_band`), the torch of fire rising from under each
    foe it reaches (fire from the feet up); Wide Ring higher and further;
    the power move's runes.
  - Ash Ward: silky grey strands of ash circling the waist (`fx_ash_back`,
    `fx_ash_front`: curves of thin smoke, rendered), the flame sigil;
    Burning Ward's embers; the power move's blue edge.
  - Draft: Firebolt with its burst, Flashfire's fall and wave, Ash Ward:
    `tools/mockups/fx_ashcaller_draft.png`.
  - Full set: the Ashcaller's strips: fire simulations are slow on a CPU,
    so likely Kaggle ("Art cards").
  - Test, Images (`tools/mockups/fx_ashcaller.png`) and Files as T117
    (`fx_ashcaller*.png`).

- [x] **T118b Wildfire as a body of fire** — model: top model (budget 45) — `final`
  - Why: the owner, 2026-12-07, picking T118's look A: "A future card is needed for fireball. It needs to lose the
    ring burner look for its aoe." Firebolt's area, Wildfire (`fx.gd` `wildfire()`), is 18 small torches stood in a
    ring 0.72-1.05 tiles round the target over a floor glow: the "ring burner on a stove" the owner sent Flashfire back
    for (T118), and Weatherby's note on T118's draft 2 (the tongues in a fairly even line).
  - Render it whole, as Flashfire's wave was: a new game-camera strip `fx_wildfire` (8-10 frames, `render_fx.py`,
    `fire_mat` and `fire_by_brightness` as `fx_fire_band`): the fireball's fire splashing out from the target over
    about a tile and falling back, a filled patch of flames of every size (tallest at its heart, low and scattered
    toward a ragged edge, no rim of like flames), turning to embers and a little smoke over `fx_burnt`. `wildfire()`
    plays it over the target in place of the 18 torches (the floor glow and the light stay).
  - A fallback: look B's Wildfire (tongues scattered round and inside the target at mixed sizes; owner on B's draft 5:
    "Reads as fire") is `wildfire()` at commit `8eef5c0`, before T118's finish.
  - The test's Firebolt case (`tools/tests/fx.gd`) stands its foes across the cavern's wall, so the splash lands on
    the wall's top: move them onto the floor in front of the hero (e.g. (5, 0), (6, 0), (5, 1)).
  - Draft: Firebolt with Wildfire at 0.1, 0.32, 0.45 and 0.7 s (`FX_EACH=1`, `FX_MOMENTS`), today's beside the draft:
    `tools/mockups/fx_wildfire_draft.png`; Weatherby judges it against `effects_ladder.png`'s Wildfire panel and the
    owner's "ring burner" (not only STYLE.md), then the owner; at most two draft rounds.
  - Test: `fx.gd` and all tests pass; `perf_render.gd` (the strip ~1 MB of texture memory at most).
  - Files: `tools/render_fx.py`, `fx/fx_wildfire.png`, `fx/CREDITS.md`, `fx.gd` (`wildfire`), `tools/tests/fx.gd`,
    `tools/mockups/fx_wildfire*.png`, CLAUDE.md (`fx.gd`'s paragraph).

- [x] **T119 The Saltbinder's effects, rendered** — model: top model
  (budget 75) — `final`
  - Salt Charm: the thrown charm glinting on its arc (`fx_charm`, a
    modelled charm turning), the burst of salt crystals (`fx_shards`,
    modelled crystals with the sun on them); the Tithe ring
    (`fx_runes_tithe`). Marsh Rot: green rot drifting on the foe (a
    thin, dull smoke strip).
  - Brine Mend: drops of brine spiralling up the body (`fx_drop`,
    rendered water drops); the crystal sigil; Salt Circle's white salt on
    the floor (`fx_salt_ring`, rendered grains on the floor's photo); the
    power move's deep blue.
  - The Drowned Captain and Grasping Deep (`crew.gd`, EFFECTS.md 5d):
    the black water opening (`fx_pool`: rendered dark water with a cold
    glow deep in it and salt on its rim; `rise.gdshader` stays), the hands
    from the floor (`fx_hand`: modelled, wet, grey-green hands, from the
    character pack's hand rig if it reads), streaming water as they rise.
  - Draft: Salt Charm with its burst, the Captain rising, the hands:
    `tools/mockups/fx_saltbinder_draft.png`.
  - Full set: the Saltbinder's strips ("Art cards").
  - Test: as T117, and `tools/tests/classes.gd` ("PASS captain").
    Images: `tools/mockups/fx_saltbinder.png`. Files as T117, and
    `crew.gd` (only a texture's name).

- [x] **T119b The power moves' colours** — model: top model (budget 50) — `final` — after T119 (done before it, with
  T118b, at the owner's word, 2026-12-10: "Fix all of the above please"; T119's new Saltbinder strips take the pass
  as they are made: check its power pairs in `tools/mockups/fx_power_draft.png`'s way)
  - Why: the owner, 2026-12-07: "I don't think there is a current colour change for the special version of each
    move." Right: EFFECTS.md section 6's rule (the owner's "a slight colour change for the special version",
    2026-11-30: the element one step further, a white core, the light follows, only on the power move;
    `effects_power_colours.png`) was never built as the one pass it describes. `fx.gd` tints a few sprites by
    `modulate` (look A's Flashfire: the wave `Color(1.25, 1.2, 1.2)` and a faint copy in `GAS` at half alpha), and a
    rendered strip keeps its own colours under a tint, so on screen a power move reads as the normal cast.
  - The pass: a new `power.gdshader` (canvas_item) maps each texel's brightness through the class's ramp and mixes
    it with its own colour, normalised to keep its brightness (the heart stays white), as `tools/fx/emp.py` `recolor`
    does with its `RAMPS` and `AMOUNT` (fire keeps 30% of its colour, `cinders`; the blade and the sea 15%, `fury`,
    `tithe`); one material a class, additive in `fx.glow`, shared so it batches. `fx.cast(..., empowered)` puts it
    on every light part the cast makes (sprites, particles, rune rings, the wave, the pillar, torches, bolts), and
    the cast's `light()`s take the ramp's light colour (`emp.py` `LIGHT`); the physical layer (dust, ash, stone,
    water) keeps its colours. The ad-hoc tints it replaces go.
  - Every power move in `fx.gd` and `crew.gd`: Cleave and Reaper, Battering Ram, Iron Skin (crimson, `fury`);
    Firebolt, Flashfire, Ash Ward (blue at the flames' edges, `cinders`); Salt Charm, Brine Mend, the Drowned Captain
    (deep blue, `tithe`). Where one already has its own colour (Reaper's red lightning, Iron Skin's crimson cracks),
    check it against the ramp rather than doubling it.
  - Draft: each power move beside its normal cast at its peak (`tools/tests/fx.gd`'s shots; a normal case beside
    each power move where the test has none): `tools/mockups/fx_power_draft.png`, beside `effects_power_colours.png`;
    Weatherby, then the owner; at most two draft rounds.
  - Test: `fx.gd` (a power move's light parts carry its class's material, a normal cast's none), `classes.gd`, all
    tests pass; `perf_render.gd` (draw calls in the busiest cast).
  - Files: new `power.gdshader`, `fx.gd`, `crew.gd` (the material only), `tools/tests/fx.gd`,
    `tools/mockups/fx_power*.png`, CLAUDE.md (`fx.gd`'s paragraph).

- [ ] **T120 The abilities' icons** — model: top model (budget 55) —
  `final` — **STOPPED 2026-12-10, held for Gate 14: do not start.** The nine icons are in the game
  (`tools/render_icons.py`, `ui/icon_<id>.png`, `hud.gd`; `tools/mockups/icons.png`); the owner asked for
  "rune art that shows pictorial representation of the ability" and passed eight on draft 2; the Drowned
  Captain's (owner: "a skull with a pirate hat", then a reference picture) is still "wrong" after five redraws
  (Parking lot); at the gate: redraw it from a clearer brief, or keep one of `CAPTAIN_HAT`'s three.
  - Why: the owner, Gate 13d ("Effects and HUD icons"); Later had them
    since Gate 9 ("the HUD's skill rings show names until then").
  - New `tools/render_icons.py` (Blender) renders one icon for each of
    the nine abilities (`data/talents.gd` rows with `"ability": true`):
    `ui/icon_<id>.png`, sized to the ring's inner disc (the big ring 150
    px, the others 104: `hud.gd` `rebuild_skills`; rendered at 2x for the
    phone's screen), each a still of its own effect from T117-T119's
    scenes at its peak, with the class's weapon or the hero's hand where
    it helps it read (the bronze blade's arc for Cleave, the charm in a
    hand for Salt Charm), set on the carved dark stone of the HUD
    (`gen_ui.py`'s `stone_ring` look) under one light; muted, worn,
    nothing drawn flat; the nine told apart at a glance by shape first,
    colour second.
  - `hud.gd` `rebuild_skills`: the icon inside the ring in place of the
    name; the name in the Talents panel as now. The cooldown sweep, the
    kill-power runes and the empowered flash over the icon as they are
    over the name today.
  - Draft: the HUD with three icons (one a class) at 1920×1080 and at a
    phone's size (`tools/mockups/icons_draft.png`); the art lead, then the
    owner (tap questions: do they read; which to redo).
  - Full set: nine icons, here.
  - Test: all tests pass (`classes`, `playthrough`); `perf_render.gd`'s
    HUD stays within its draw calls (the icons share one atlas or one
    texture each, no more than today's labels cost).
  - Images: `tools/mockups/icons.png`, viewed once.
  - Files: new `tools/render_icons.py`, `ui/icon_*.png`, `hud.gd`,
    `tools/mockups/icons*.png`, `CLAUDE.md` (the HUD's line, the pipeline
    list).

### Mir's scale: the dungeons go down

- [x] **T70 Floors, the way down and kiting** — model: Sonnet (budget 50)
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

- [x] **T71 Floor layouts** — model: Sonnet (budget 40) — `sketch`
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

- [x] **T72 The Warrens go down** — model: Sonnet (budget 40) — `sketch`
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

- [x] **T73 The Hollow Deep goes down** — model: Sonnet (budget 40) —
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

- [ ] **T107 The dungeons' pieces** — STOPPED 2026-12-10, held for Gate 14: do not start (its code is in; draft 1
  `tools/mockups/t107_draft.png` not yet sent to the art lead or the owner: see the Log) — model: top model (budget 70) — `final` (owner, T102: "with the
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
  v0.1's length)? And the abilities (T117–T120): do the rendered effects
  and the rings' icons read in a fight, and does anything still look
  painted; texture memory (Later's line: the phone in the town)? Then the
  owner's four ideas (T121–T124, "The owner's four ideas" below): the
  review asks their open points, checks each against the v0.1 box and
  gives each its place in the queue.

### Skills: trainers, passives, talents and stones (owner request, 2026-12-07)

Owner: "Passive abilities. Each class needs a trainer. Abilities need to be
learned and not selected. Talent trees need to improve the abilities. Some
kind of non ip infringing gem system should be used to augment the
abilities so that they add things like poison/freeze/scorch. Damage done
turning into self healing should be possible without it being an entire
talent tree. Thought needs to be given to balance these out and create
unique playing styles for each class/build." The design is `SKILLS.md`
(written 2026-12-10, the spec for every card here); its numbers are
weighed by `tools/balance.py` (nine builds, all within ±15% of each
other). Asked (2026-12-10): "After Gate 14" (before the river valley and
the mill), and a fourth ability for each class, "Yes, all three". So the
v0.1 box grows by this system (below). Every card here:

- takes its names and numbers from `SKILLS.md`; a deliberate change is
  made in `SKILLS.md` and `tools/balance.py` first, and the card's Log row
  carries `python3 tools/balance.py`'s verdicts (an OUT is fixed in the
  card or is one Parking lot line);
- keeps every ability's look and choreography in `fx.gd` (T117–T119's
  renders) until T126–T127 render the new ones; new effects in T121–T125
  are today's strips, tinted or reused (`sketch`);
- runs in order, one at a time (each needs the one before).

- [ ] **T121 Trainers and lessons** — model: top model (budget 60) —
  `sketch`
  - Why: the owner's points 1–3 (`SKILLS.md` sections 3–4).
  - New `data/skills.gd`: `ABILITIES` (the nine abilities' rows move here
    from `data/talents.gd` `TREES`, the same fields; `main.gd`'s
    `talents.Data.find(<ability>)` calls follow them), `LESSONS` per class
    (section 4's table; the three new abilities wait for T122), `PASSIVES`
    (the nine, section 5's numbers), `RANKS` (120 and 400 points, the
    lesson's level + 2 and + 5, +10% and +20% to the main number).
  - New `skills.gd` (like `talents.gd`): lessons learned, training points
    and rank per ability (points = the ability's base cooldown in seconds
    for each cast that hits or takes effect, in `use_ability`), the main
    number's factor, `ability_ids()` in lesson order (the HUD's rings, the
    marked ability for kill power move here from `talents.gd`), saved to
    `user://skills.json`. A rank-up is a banner and the level-up sound.
  - The trainers: three `NPC_TYPES` kinds (`"train": <class>`), existing
    sets recoloured as the boatman was; Brennick in the smithy's open
    front, Wenna at the Chandler's Townhouse's door, Elowen at
    Saltcooper's Cottage's door (`tools/town.py` `PEOPLE`, then
    `python3 tools/gen_world.py`). A tap (`train_npc_at`, like
    `shop_npc_at`) walks the hero over and opens new `train_ui.gd` (built
    like `shop_ui.gd`): the lessons in level order, learned (rank, a bar
    of points, "Mark for <power>"), learnable (price, Learn), locked
    ("Level 8"); another class's trainer says one line and opens nothing.
  - The passives in `main.gd` hooks: Heavy Hand (`hero_hit_monster`),
    Hold the Line and Ashen Hide (`damage_hero`), Spoils of War and Tithe
    of the Dead (`kill_monster`), Flame Script and Far Burning
    (`use_ability`, `hero_roll`), Lingering Salt (`m["rot_t"]`), Brine
    Blood (Brine Mend's rate, potions).
  - `data/talents.gd`: each tree loses its ability row (today's rows 2–4
    stay until T123); `talents.gd` `has(<ability>)` asks `skills`.
  - Saves: a `talents.json` holding an ability id refunds every point and
    learns, free, every lesson the hero's level allows, with a banner.
  - Dev menu → Hero → "Learn all" (every lesson, rank 3).
  - Test: new `tools/tests/skills.gd` (in `run_all.sh`): a lesson bought
    at the trainer; refused below its level, without the gold, at another
    class's trainer; a rank from points; each passive moves its number
    (one check each); lessons and ranks survive a save and load; an old
    `talents.json` migrates. `playthrough.gd` and `classes.gd` learn in
    place of buying ability talents. All tests pass.
  - Images: the Training panel open beside Brennick, viewed once.
  - Files: new `data/skills.gd`, `skills.gd`, `train_ui.gd`,
    `tools/tests/skills.gd`; `data/talents.gd`, `talents.gd`,
    `abilities.gd`, `talent_ui.gd`, `hud.gd` (`rebuild_skills`' list),
    `main.gd` (the hooks above, `decide_hero_action`), `tools/town.py`,
    `data/world_saltmere.gd` (generated), `dev_menu.gd`,
    `tools/tests/` (`playthrough.gd`, `classes.gd`, `run_all.sh`),
    `CLAUDE.md` (the code map).

- [ ] **T122 The three new abilities** — model: Sonnet (budget 45) —
  `sketch`
  - Sunder, Cinder Step and Bitter Mark (`SKILLS.md` section 5) in
    `data/skills.gd` (`ABILITIES`, `LESSONS` at level 10), `abilities.gd`
    `use` and `main.gd` `use_ability`: Sunder plays the Attack clip on one
    foe in reach, double under 30% HP; Cinder Step picks the free tile up
    to its reach away from the nearest foes and lands the hero there (no
    walk), the tile left smoulders 3 s; Bitter Mark sets `m["mark_t"]`,
    `hurt_monster` adds 20% from every source while it lasts (the crew's
    blows too) and the salt ticks 25% a second.
  - `fx.gd`, today's strips: Sunder Cleave's sparks and `fx_cracks`;
    Cinder Step `fx_dust` greyed and the ash strands at both ends,
    `fx_burnt` under the smoulder; Bitter Mark a glyph of `fx_runes_tithe`
    over the foe. The HUD's fourth ring (its spot exists).
  - Test: `classes.gd`: each hits, moves or marks as written, the mark
    raises a crew blow; all tests pass.
  - Images: Bitter Mark on a foe with the four rings, viewed once.
  - Files: `data/skills.gd`, `abilities.gd`, `main.gd` (`use_ability`,
    `hurt_monster`), `fx.gd`, `tools/tests/classes.gd`.

- [ ] **T123 The talent trees** — model: Sonnet (budget 45) — `sketch`
  - `data/talents.gd`: `SKILLS.md` section 5's nine trees, four rows; row
    2 is a fork (two talents with `"fork"`; buying one locks the other
    until a Reset, `talents.gd` `can_buy`); `talent_ui.gd` draws a fork
    side by side, the locked one dimmed.
  - Each talent's change where its ability is decided (`abilities.gd`,
    `main.gd`, `crew.gd` for the Binding tree), named getters as today
    (`reaper()`, `wildfire()`, …). Monsters' damage over time becomes one
    list (`m["dots"]`: kind, damage a second, time left), Marsh Rot's
    `rot_t` with it, for Deep Cut, Searing Mark and Burning Ground.
    Cleave strikes the three in front (EFFECTS.md), Reaper every foe
    within 2. Iron Call turns the foes within 3 on the hero (engaged, a
    path to him); Backdraft moves each foe hit one tile away if free.
  - The numbers of section 9's "What moved" (`data/classes.gd`
    `hp_per_level`, `main.gd` `max_hp`; the abilities in `data/skills.gd`).
  - Test: `classes.gd`: a fork locks its pair; each row 4 changes what it
    says (one check each). All tests pass.
  - Images: the talent panel with a fork taken, viewed once.
  - Files: `data/talents.gd`, `talents.gd`, `talent_ui.gd`,
    `abilities.gd`, `main.gd`, `crew.gd`, `data/classes.gd`,
    `data/skills.gd`, `tools/tests/classes.gd`.

- [ ] **T124 Stones** — model: top model (budget 70) — `sketch`
  - Why: the owner's points 5–6 (`SKILLS.md` sections 6–7).
  - New `data/stones.gd` (the six, three grades, section 6's numbers; the
    leech cap) and 18 items in `data/items.gd` (`slot: "stone"`, `stone`,
    `grade`, `value` 40 / 120 / 300); Den Mother's Fang `"leech": 0.04`.
  - Sockets in `skills.gd` (`settings`: ability or `"strike"` → stone
    items; one at ranks 1–2, two at 3, one on the Strike; one of a kind a
    ring; saved). The talent panel's top row: the four rings and the
    Strike with their gold settings; tap one, pick a stone from the bag;
    out of combat only.
  - New `stones.gd`: `on_hit(source, m, dmg)` for every ability hit, the
    Strike, the crew's blows and the mark's salt; `on_cast` (Hagstone's
    barrier, taken first in `damage_hero`); poison doses (5 at most),
    scorch and its burst at death (`kill_monster`), chill (`slow_t`, bites
    slower too) and freeze (`stun_t`; never a boss), shock's arc, leech
    within the cap. `data/monster_types.gd` `"resist"` (section 6's
    table).
  - Drops: `data/items.gd` `LOOT` (section 6's rates; Old Ember a cut,
    Vael a polished; an elite's extra roll may be a stone one grade up);
    `data/quests.gd`: Hale's "Into the Warrens" a rough Bloodstone,
    Tolvar's "Cold Lights" a rough Rime Pearl.
  - Looks (`sketch`): the statuses as tints in `monster_tint` and today's
    strips; the HUD's rings show their stones as small cabochons on the
    rim (`hud.gd`); the six icons rendered in Blender
    (`tools/render_items.py`, as every item icon is; a grade is the
    stone's size and finish).
  - Test: new `tools/tests/stones.gd` (in `run_all.sh`): each rider on a
    gym dummy within 1 of section 6's numbers; one of a kind; sockets by
    rank; the leech cap; a resist; no freeze on a boss; settings survive a
    save; a forced loot roll drops a stone. All tests pass.
  - Images: the talent panel with stones set beside a frozen, poisoned
    foe, viewed once.
  - Files: new `data/stones.gd`, `stones.gd`, `tools/tests/stones.gd`;
    `data/items.gd`, `data/monster_types.gd`, `data/quests.gd`,
    `skills.gd`, `talent_ui.gd`, `hud.gd`, `inventory.gd`, `main.gd`
    (hooks), `crew.gd`, `fx.gd` (tints), `items/`,
    `tools/render_items.py`, `tools/tests/run_all.sh`, `CLAUDE.md`.

- [ ] **T125 Builds: the Dev menu's nine and their test** — model: Sonnet
  (budget 40) — `sketch`
  - New `data/builds.gd`: `SKILLS.md` section 8's nine builds at level 15
    and at 8 (one tree to row 3, rough stones, the lessons and ranks the
    level allows).
  - Dev menu → Hero → Build: one of the nine at 8 or 15 sets the class
    (and its look), level, lessons, ranks, talents and stones (given and
    set), so the owner can play each from the phone.
  - New `tools/tests/builds.gd` (in `run_all.sh`, under a minute
    headless): a bot plays each build in a gym (`data/gyms.gd`: six foes
    of 12 H round the hero, a boss of 200 H that bites, H the build's own
    average hit), casting in its order and swinging between; prints Boss
    s, Pack s and HP lost for each, at 8 and 15; fails if a build dies or
    a fight takes three times the median. Where it and `tools/balance.py`
    differ by more than 25%, one Parking lot line.
  - Images: the Dev menu's Build list, viewed once.
  - Files: new `data/builds.gd`, `tools/tests/builds.gd`; `dev_menu.gd`,
    `data/gyms.gd`, `tools/tests/run_all.sh`, `tools/balance.py` (if a
    number moved), `CLAUDE.md` (the test table).

- [ ] **T126 The new abilities' effects, rendered** — model: top model
  (budget 80) — `final`
  - After T119 (`tools/render_fx.py` has all three classes). Gate 13d's
    rules for T117–T119 hold (above: Blender, the game's camera, light as
    emission on black, the physical layer with the sun, the slot names,
    `fx/` under 8 MB in all, judged in motion, the art lead then the
    owner, at most three draft rounds, "Art cards").
  - Sunder: a heavier smear than Cleave's, straight down, and the floor
    breaking under it (`fx_cracks`' stone, deeper); Cinder Step: the hero
    collapsing into ash and blooming out of it (`fx_ash_*`'s strands, a
    rendered ash burst), the smouldering patch; Bitter Mark: a Tithe glyph
    in salt over the foe and a salt crust creeping on it. The new forks
    and capstones where today's strip does not fit: Iron Call's roar
    (Battering Ram's ring, bigger), Leaping Flame's leap, Burning
    Ground's floor of fire, Backdraft's push, Salt Shards' burst, Creeping
    Blight's creep, Deep Cut's bleed, Thorned Skin.
  - Draft: Sunder, Cinder Step, Bitter Mark: `tools/mockups/fx_new_draft.png`.
  - Test, Images (`tools/mockups/fx_new.png`) and Files as T117.

- [ ] **T127 The statuses' effects and the new icons** — model: top model
  (budget 60) — `final`
  - The six statuses of `SKILLS.md` section 6 rendered (`render_fx.py`):
    poison's drips and sheen, scorch's embers, chill's rime, the frozen
    shell (Iron Skin's `stone_ghost` with ice in place of stone, its own
    `ICE_CODE`), shock's arc, leech's motes, Hagstone's sigil (a row of
    `fx_sigils`), bleed's drops; each reads on a fox, a Bones and a boss.
  - Icons as T120's (`tools/render_icons.py`): the three new abilities
    and the nine passives (the passives in a smaller round frame in the
    Training panel, never on the HUD).
  - Draft: the statuses on three foes and the twelve icons in the HUD and
    the Training panel: `tools/mockups/status_draft.png`; the art lead,
    then the owner.
  - Test: `stones.gd`, `fx.gd` pass; `perf_render.gd` under budget.
  - Images: `tools/mockups/statuses.png`, viewed once.
  - Files: `tools/render_fx.py`, `tools/render_icons.py`, `fx/`, `ui/`,
    `fx.gd`, `hud.gd`, `train_ui.gd`, `tools/mockups/status*.png`.

- [ ] **GATE 15** — owner plays the three classes on the phone: from a new
  save to level 8 or so (do the trainer's visits, the prices and the ranks
  feel like Mir's; does each class play differently from level 1), then
  the nine builds from the Dev menu (Hero → Build) in the Warrens and the
  Hollow Deep. Play notes: which builds feel strongest and weakest (the
  model says all within ±15%); does each play the way `SKILLS.md` section 8
  says; do stones drop often enough and is swapping them worth it; is
  leech too strong or too weak; do the statuses and the new effects read
  in a fight.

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
13d" (the re-render cards first); Gate 13d (owner): the abilities and
the dungeons first, so after Gate 14; 2026-12-10 (owner): the skills
(T121–T127) first, so after Gate 15. What the map holds today (measured on
`data/world_saltmere.gd`, 8 directions, 0.18 s a tile): the river is
9-19 s from the gates and meets the sea at x 220, 50 tiles east of the
town; the road north reaches the river meadows in ~60 tiles, so no point
in them is 30 s away; the Warrens' mouth is 163 tiles (29 s).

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

### The owner's four ideas (owner, 2026-12-10; placed in order at Gate 14)

Owner (2026-12-10): "Three cards to be further discussed and placed in
order to be decided" (four came). Each is written as a card and is
**HELD for Gate 14: do not start**. The review asks the owner the card's
open points (each has a recommended answer, "rec."), checks it against
the v0.1 box and gives it its place in the queue. Suggested order for
that review:

1. **T121** first: small, stands alone, no new art.
2. **T124**, with Gate 14's deep-floor monster cards (Later).
3. **T123**, which needs three things first: T119's rise and hands, real
   gauntlets to calibrate on (T72–T73), and T124's arms, so a turned
   Bones keeps its blade.
4. **T122** last: outside the box as it stands. If it comes in, it goes
   after the valley and the mill (T115–T116), since all three reopen the
   town's edge and the province.

- [ ] **T121 The town seen from inside** — model: Sonnet (budget 45) — `final` — HELD for Gate 14: do not start
  - Owner: "When inside a building the external view without animation
    is shown around the outside with reduced opacity."
  - What: in Saltmere's interiors (the eight rooms of `data/interiors.gd`
    `LIST` and the Tarred Gull), the town round the building is drawn
    round the room, still and dimmed, so the hero sees where he is. Today
    the room floats on black.
  - How (rec.: a still taken at the door): when `check_portal` takes a
    portal into an interior, hold off `load_map` for one frame and hide
    the HUD, the hero, and the building's own slices, shadow and lantern
    (rec.: its walls go, so the room stands in the gap they leave). Wait
    for `RenderingServer.frame_post_draw`, read the frame
    (`get_viewport().get_texture().get_image()`, halved: ~2 MB) with the
    camera's position, then load the room. A new `outside_view.gd` (a
    Node2D, built in code like `boat.gd`) keeps the still while the map
    is an interior:
    - drawn under the room's ground, placed by the footprint's top-left
      (`LIST`'s `x0`, `y0`; the inn's from `maps.gd`), so the room's walls
      stand where the building's did;
    - at `OUTSIDE_ALPHA` 0.4 over black (a tweak in the Dev menu);
    - lit once only: it was lit when it was taken, so it stays out of the
      lighting pass's darkness (or that darkness is taken off it).

    Nothing in it moves. Leaving frees it.
  - Not chosen: keeping the town built under the room (`world.gd` holds
    one map); each house's surroundings rendered offline as PNG slots (a
    day and a night still for nine rooms: art and memory). A save resumed
    inside a room (`resume_position`) has no still: rec. black, as today
    (it is rare).
  - Test: `tools/tests/inside_view.gd` enters a cottage and the inn and
    checks that the still exists, is placed by the footprint and is freed
    on leaving; `run_all.sh` passes; draw calls +1 at most.
  - Images: one shot inside the Netmender's Cottage by day.
  - Files: `outside_view.gd` (new), `main.gd` (`check_portal`, a hook),
    `world.gd` (`load_map_def`, a hook), `data/interiors.gd`,
    `tools/tests/inside_view.gd`, `tools/tests/run_all.sh`, `CLAUDE.md`.
  - Open (Gate 14):
    - how dim: rec. 0.4, then by eye;
    - the building's own walls: hidden in the still (rec.), or kept as a
      ghost;
    - the lighthouse's light room: rec. black, since a still from its door
      is not the view from the top.

- [ ] **T122 The trade road, its patrols and the barracks** — three cards when it starts — HELD for Gate 14: do not start
  - Owner: "Some kind of trade route, not too busy, going from the fishing
    village towards an exit on the map. Guards patrol infrequently. A
    barracks at the edge of the town that heroes can't enter without
    permission. Barracks to be in its own fenced-off area abutting the
    town."
  - The fence: outside the v0.1 box as it stands. It adds a new building
    kind, a compound beside a town that passed at Gate 13d, and people
    walking the province. Gate 14 either moves it in or sends it to v0.2
    with the coastal road it leads to.
  - **T122a The road and who walks it** — Sonnet (budget 45) — `sketch`:
    - The way out (rec.): the Rockfall pass (128, 10). It is the
      province's one way out already drawn, on the full map too, and
      today's roads reach it (`gen_world.py` `ROADS`: the road north, the
      Hollow track, the track to the rockfall). The fall is cleared to a
      cart-wide gap between the fallen stones, with the map's edge past it
      (where v0.2 joins the next zone). The other way out: the coast road
      east (`town.py` `EAST_ROAD`) on to the province's east edge, the
      start of v0.2's coastal road; it needs a new road through the east's
      sea cliffs.
    - The route: a waypoint list (`data/routes.gd`, new, written by
      `gen_world.py` from `ROADS`) from the market out of the north-east
      gate to the pass, ~280 tiles.
    - Traders: two at a time, a pedlar and a carrier: townsfolk figures
      recoloured, with Odric's pack, like the boatman (no new art). A pair
      sets off every `TRADE_EVERY` 240 s, one way or the other, at a
      walking pace. They come out of the Harbour Warehouse's door and fade
      at the pass. Monsters let them be (scenery, like the villagers; no
      escort quest). A tap gives a line.
    - Patrols: two sentries leave the barracks every `PATROL_EVERY` 360 s,
      walk the road out to the crossroads gibbet (164, 114) and back, and
      kill monsters within 3 tiles of the road the way the gate sentries
      do (`update_npcs`). NPCs are map-wide; far from the hero they walk
      on along their list without drawing (`AI_SLEEP`), and a monster in
      an unbuilt sector isn't there, so they only fight near the hero.
    - Test: `tools/tests/trade_road.gd`: a trader runs the route end to
      end, a patrol leaves and comes back, and a monster by the road dies
      to a passing patrol.
  - **T122b The barracks and its yard** — top model (budget 80) —
    `final`, an art card ("Art cards": the Surveyor, then Weatherby):
    - Where (rec.): outside the north-east gate, against the rampart's
      outside west of the road north, so the patrols set out on the road
      inland and the yard abuts the town; about 14 × 10 tiles.
    - Inside its fence: the fence is the rampart's own stakes and rails
      (`render_rocks.py` `RAMPART`), with one gate (a `rampart_gate_*`
      piece) and a sentry at it. The barracks is a new kit piece
      (`render_buildings.py` `KIT`: a long timber hall, `board_roof` like
      the work buildings, daub between dark timbers: one look). Round it,
      a drill yard with a pell and a weapons rack (`render_props3d.py`)
      and a trough.
    - Files: `tools/town.py`, `tools/gen_world.py`; `town_view.gd` and
      `rocks.gd` extended.
  - **T122c Leave to enter** — Sonnet (budget 30) — `sketch`:
    - Until the hero has leave, the yard's gate refuses him: its tile is
      blocked for him only, and the sentry says "No one passes without the
      Captain's leave."
    - Leave comes with (rec.) the end of the Warrens' quest chain.
    - Inside stands the guard's captain, a new NPC in the sentry's set;
      what he offers is an open point.
  - Open (Gate 14):
    - v0.1 or v0.2: rec. v0.2. If the owner wants the province busier now,
      T122a alone, the cheapest and with no new art.
    - which way out: rec. the Rockfall pass;
    - where the barracks stands: rec. outside the north-east gate;
    - what leave is for, i.e. what inside is worth the hero's while:
      bounties on the road's monsters (Later's "Hunting near town", the
      "bring me N" kind), a trainer, a guarded chest, or nothing yet with
      the gate closed until v0.2. Rec. the bounties, with Later's quests.
    - how often traders and patrols go: rec. 4 and 6 min, then by eye.

- [ ] **T123 Press Gang: the crew turn the dead** (working name) — model: Sonnet (budget 50) — `sketch` (the monsters' own sprites, tinted: no new art) — HELD for Gate 14: do not start; after T119, T72–T73 and T124
  - Owner: "Drowned captain's skeletons with a talent point can turn
    anything (except elites) to their side at the mob's death. Mobs become
    zombie versions. Slower and with a sliver of life. This needs to be
    calibrated so that in a gauntlet it can clear the room like a wave
    without burning through an entire floor of a dungeon. Health bar
    changes colour to show new undead lifebar."
  - The talent: a fifth in the Binding tree (`data/talents.gd`
    `binding`, after `grasping_deep`), `press_gang`, max 1, needs
    `bind_drowned`.
  - The rule: a monster that isn't an elite or a boss, killed by a sailor
    (the owner's words; rec. the Captain's own kills and the turned's too:
    the wave), rises where it fell 0.8 s later as a turned one. It is an
    NPC of kind `turned` in `crew.gd`, run by `update_thrall` like the
    sailors, in the monster's own set, scale and clips, drained to
    `TURNED_TINT` (grey-green), out of `fx.rise`'s black water.
    - Slower: it steps at twice the monster's step time and attacks at
      1.3x its attack time.
    - A sliver of life: `turned_hp` is 0.3 of the monster's max HP and
      drains to nothing over `turned_life` 12 s, so its bar runs down as
      you watch.
    - Its blows: `turned_mult` 0.5 of the monster's own damage.
  - The brake (a gauntlet goes, a floor doesn't):
    - at most `turned_max` 6 are up; a seventh crumbles the oldest;
    - none strays past `turned_leash` 6 tiles from the Captain: they stop
      and turn back;
    - all crumble when the Captain sinks. He lasts 40 s on a 45 s
      cooldown, so the wave can't outlast him, and he has to be walked to
      the room;
    - elites (the gauntlet's guardian), bosses and the crew never turn.
  - What it doesn't change: the monster's loot and XP come at its first
    death, as now; the turned one drops nothing and gives nothing. Its
    respawn and T70's floor memory run from that first death. The turned
    don't count as sailors for Grasping Deep.
  - The bar: a turned one's HP bar is drawn in `TURNED_BAR` (rec. the
    crew's sea-green, Color(0.45, 0.8, 0.72), clear of the hero's green
    and the monsters' red), with its name in the same colour; a tweak in
    the Dev menu.
  - Calibration: `tools/tests/classes.gd` "PASS press gang", in T70's
    `gym_floor2` gauntlet. The Captain, called at the room's edge with
    five sailors up:
    - clears the gauntlet (all but its guardian) within his 40 s;
    - touches no monster farther than 16 tiles from `>`;
    - never has a turned one more than 6 tiles from him;
    - leaves none of them standing once he sinks;
    - and the floor's respawn timers run from the first deaths.

    The numbers above move until the test passes; after that the owner
    tunes them by eye (Tweaks).
  - Images: one shot of a wave mid-gauntlet.
  - Files: `crew.gd`, `data/talents.gd`, `main.gd` (the kill hook, the
    bar's colour), `fx.gd` (a crumble, if `sink` won't do),
    `tools/tests/classes.gd`, `CLAUDE.md`.
  - Open (Gate 14):
    - do the turned's own kills turn too: rec. yes, since that is the wave,
      and the cap and the leash bound it;
    - how long they last: rec. 12 s;
    - the bar's colour: rec. sea-green;
    - the name: working name Press Gang.

- [ ] **T124 Bones with their own arms** — model: top model (budget 70) — `final`, an art card ("Art cards"; character sets render here, ~10 min a set) — HELD for Gate 14: do not start
  - Owner: "Skeletons need some individuality: sword and shield, axe,
    greatsword etc. Slightly different hit rates but DPS levelling out.
    Perhaps some other way of distinguishing them, like a hat, some cuffs.
    Not fully clothed though."
  - Who: the three users of the `skeleton` set: the Warrens' Restless
    Bones, the Hollow Deep's Barrow Bones, and (rec.) the Captain's
    sailors.
  - Arms: `data/monster_types.gd` `ARMS`; a kind's `"arms"` lists which.
    Each spawn picks one by its tile's seed and keeps it on its dict, so
    it is the same Bones when its sector is rebuilt or its floor
    remembered. DPS (mean damage ÷ attack time) stays within 5% of the
    kind's:

    | Arms | Attack | Damage |
    |---|---|---|
    | sword and shield | 1.5 s (the kind's) | ×1.0 |
    | axe | 1.8 s | ×1.2 |
    | greatsword, two hands | 2.4 s | ×1.6, a longer tell |

    The greatsword's long wind-up is the one to step away from; the sword
    is the steady one. Rec.: the shield doesn't block, since a block would
    break "DPS levelling out".
  - Looks:
    - the blade from `render_chars.py` `WEAPONS` (T113's swept
      `blade_mesh`, iron and bronze worn bright at the edges) in the rig's
      right hand (`attach()`); the shield (wood, a rotted rim) on the left
      forearm;
    - at most two worn things each, never a full outfit. The Bones wear
      grave goods: a dented open helm or a leather cap, iron cuffs, a
      rotted belt with a rag of cloth. Rec. for the sailors, the sea's: a
      knotted head-scarf or a rotted tricorn, rusted manacles, a cutlass,
      a boat hook;
    - photographed materials, sun-lit (STYLE.md).
  - Clips: the boneman's own (Idle, Run, Attack, Death). In the draft the
    greatsword swings in his one-handed Attack at 0.6 speed (rec.); a
    two-handed swing keyed on his rig comes only if the owner or Weatherby
    sends it back.
  - Memory (texture memory is at WARN, 80 MB). Rec.: layers like the
    hero's (`hero_look.gd`: a body set with a weapon set drawn over it):
    the boneman once, and each arms-and-garb as an overlay set (mostly
    empty, cropped). Whole sets per variant would cost ~4 MB each in
    VRAM. Only the variants an area spawns load.
  - Draft: the three looks (six with the sailors') beside today's Bones,
    from the game camera: `tools/mockups/t124_draft*.png`. Then the art
    check, Weatherby, the owner.
  - Test: a check in `tools/tests/` that each kind's arms hold DPS within
    5% and that a floor spawns a mix; `run_all.sh` passes; `perf_render.gd`
    within budget.
  - Files: `tools/render_chars.py`, `tools/pack_sprites.py`,
    `sprites/skeleton*`, `data/sprites.gd`, `data/monster_types.gd`,
    `main.gd` (the overlay layer, as the hero's), `crew.gd` (the sailors'
    arms), `tools/style_ledger.json`, `CLAUDE.md`.
  - Open (Gate 14):
    - which arms: rec. the three; a spear or paired knives as a fourth?
    - the sailors too: rec. yes;
    - names: rec. one name a kind, the arms say the rest;
    - the greatsword's swing: rec. the draft's slow swing first.

### Later (decided at a gate, not before)

**Inside v0.1** (ordered at gates; most of it is the slice's art):

- Art after Milestone 13 (owner, Gate 9: the next step for the
  "primitive" feel): richer stalls (ability icons and the effects
  rendered: T117–T120, Gate 13d). Art cards may be `final` anywhere
  since Gate 12d.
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
  a more seamless look"; Gate 13c: the rocks "need more work"; Gate 13d:
  the town passes with them, HELD, their open points in Town polish).
- Wild ground in Mir 3's mix (the Parking lot's line; owner's Mir 3 shots,
  2026-11-26): darker olive grass with bare earth and stones between and
  leafy shrub clumps, not an even lawn (`gym_rocks`'s bright grass shows
  the gap); the heath its own art (soil and frost sand until then).
- Town polish, if a later gate asks (Gate 13d passed the town with these
  open; each is the art lead's): the rock kit (T108, filed HELD: the tall
  `y2`, corner and end read as slab, chimney and blade; the crags as thin
  spires; a dark strip along the foot; dark scalloped rings in the water
  under every shore piece); the quay and the island's timber (T109, HELD:
  the jetty's and boardwalk's planks and piles still fairly regular, the
  quay's courses regular, the gates' and platforms' dark timber T98's;
  `timber.png`'s north gate and north-east platform crops missed the
  pieces); the board roofs' optional notes (T110: the smithy's chimney a
  plain box, the long ridge and eave lines straight but for the sag, the
  loft's plain dark ground-floor band and even posts); Gate 13d's review
  of T111-T112 (REVISE in the ledger): `prop_bench1x2` (a bare box, flat
  36%), `prop_bar1x2` and `prop_counter1x2` (cuboids, straight boards: a
  polish note), `prop_shrine2x2` (pale, clean stones, no moss or damp),
  `prop_fishing_boat` (flat 35%, an even dark inside, a clean spar, a
  smooth hull).
- Texture memory (Gate 13d, the Quartermaster): Saltmere's areas at
  76-79 MB of the 100 MB limit (WARN since T109; 68 MB at T99, a step of
  1-4 MB a re-render card), Saltmere's load ~340 ms (~130 before the
  province), the web build 108 MB (62 at run 151). T117-T119 cap `fx/` at
  8 MB; before the valley and the mill (T115-T116 add a kit piece and a
  land of their own) a card finds what fills the province's memory
  (`perf_render.gd` by texture) and frees room without changing the look;
  Gate 14 says whether the phone feels it.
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
  clip facing the target; T117–T119 render every effect in Blender (Gate
  13d); an effect at the hands as each spell leaves them after them.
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
- Talents: `SKILLS.md`'s model (`tools/balance.py`) and T125's
  `builds.gd` keep the nine builds fair; a balance pass only if a gate
  reports a best build (Gate 11: the classes are "distinct and fair").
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
- Before any public release, the many-tailed fox: `fox.zip` has no
  licence on record (T113b closed at draft 8 with it kept, owner: "Stop,
  keep fox.zip"; Gate 13d: kept); draft 8's code (the art lead's PASS)
  renders the full set here in ~10 min, as T113b's card in the archive
  says, or the fox goes.

**v0.2 and later** (not before v0.1 is done):

- Heights and a north-Cornish coast for the province (owner requests,
  2026-12-04; Gate 13d: "Bring in, park the rest"): the test maps
  `gym_cove` (the coast at Mir's scale from the rock kit: sea cliffs, a
  cove, a wooded stream valley, three tiers of tall faces to a moor with
  tors), `gym_hills` (`elevation.gd`: the land's own heights on the flat
  plane) and `gym_blend` (the two together, every rock piece on a flat
  pad), all three under Dev menu → Go. Heights are a new engine system,
  outside the v0.1 box; a coast for Saltmere's province would remake its
  shore (cliffs and coves for today's beach, the ridge and the scarp as
  tiers of the rock kit, Ember's heath as tin-mining country: engine
  houses, spoil, adits, a rust-red stream). Open when they come back (the
  Surveyor): the cove's tier lines an even zigzag, its tors single, its
  stream straight, the beach too small and hidden; the hills' black voids
  at the near edges, the faces the ground photos stretched into stripes
  (a side projection for steep tiles, or rendered faces at these
  heights), no crest at the moor, even ridges zoomed out; the blend's even
  cliff rhythm, a mirrored cove, single tors on the lawn, no ridge behind
  the tall faces, soft dark patches from `elevation.gd`'s shade on steep
  ground (a softer floor than 0.3 changes `gym_hills` too); rendered
  shadows fall on flat ground; the rock kit sits on flat pads only.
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
- Stones (`SKILLS.md` section 11): cutting three into one of the next
  grade (a jeweller in town); stones set into gear; monsters' statuses on
  the hero (a poisoning bite) and what cures them; a trainer's own render
  and lines (STORY.md's voice).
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

- T107: a block's top face can't show a broken edge from its texture alone (it spans 4x4 tiles, edges anywhere): `wall_top`'s edge needs `wall.gdshader` (darken or fray where the next tile isn't solid), outside T107's files.
- T107: the mouth shots show elite packs standing on the dungeon mouths (Ashen Foxes at the Warrens', Gloomfoxes and Barrow Bones at the Hollow Deep's): check at Gate 14 that coming back up isn't a death trap.
- T70: the stair decal is drawn in `main.gd` `draw_fx` as four stepped diamonds; T71-T73 may want a rendered stair piece.
- T117: the owner marked all four of the Sellsword's effects still wrong on draft 2 ("One more round first"); round 3 (`tools/mockups/fx_sellsword.png`) is the look to judge at Gate 14; Weatherby said REVISE on drafts 1 and 2.
- T117: `fx_bolt` renders foot-first (a thick trunk at the floor), so the sky bolt's forks rise from where it lands; the cone lays the same bolts along the floor with a glow under each: a strip of its own if the owner wants forks falling from the sky.
- T118: owner on draft 3, "Closer to the mock-up", then "it looks like a ring burner on a stove" (Weatherby's PASS on draft 2 missed it); the differences from `effects_flashfire.png` are T118's restart brief. Weatherby's verdicts on effects want a check against the mock-up panel itself, not only STYLE.md.
- T118: Mantaflow (the card's fire simulation) fails in the pip `bpy` 5.3 build (its embedded scripts raise: `fluid_data_dict_final_s2`, `LevelsetGrid.setConst`), with the REPLAY and ALL caches alike; every flame is volume noise through one shader (`render_fx.py` `fire_mat`). A Kaggle run with Blender's own build might simulate.
- T118: fire on the glow layer draws over a wall's top when one stands near (Wildfire's tongues along the cavern wall in `tools/mockups/fx_ashcaller.png`; T118b moves the test's foes onto the floor).
- `classes.gd` failed once locally ("the crew killed the fox and the hero got the XP") while a Blender render held the CPU, and passed on the rerun (T118's finish): a timing flake to watch in CI.
- T118 restart (B): Weatherby's REVISE on draft 4 was judged against the mock-up panel on the sheet itself, as the Parking lot line above asks; it caught the band's depth and the pillar's width the owner had named.
- T118: Weatherby's two notes on draft 2 (PASS): Wildfire's tongues still stand in a fairly even line along a wall top (more spacing variation); the power move's blue Cinders glyphs round Flashfire are the most saturated thing on the sheet (dim them a little?).
- Budget (T117, run 438): WARN texture memory 80-81 MB on the shore, the heath and the barrows (+1-2 MB a map, the new `fx/` strips); Saltmere loads in 523 ms (+184 since T114; runner noise or the strips' preload, to check at Gate 14).
- Budget (T118, run 453): WARN texture memory 79-82 MB on the forest, the shore, the heath and the barrows (+1-2 MB a map since T117: the Ashcaller's fire strips; look B's gone); Saltmere loads in 391 ms (-132).
- T72/T73: the hand-made floors need `u` (beside `<`) and `v` (beside `>`) markers for the generated floors' portals; `floor_shots.gd`'s camera zoom is overridden by the game (shots are 1:1).
- T71: stairs sit at random room tiles; the Crypts' pools are plain `water` ground in the warrens theme (reads fine); no `D` decal or stair art beyond T70's.
- T118b: Wildfire's scorch (`fx_burnt`, under the fire and 2 s after) is faint on the Warrens' dark floor (Weatherby, draft 2 PASS); look at it on Saltmere's lighter ground in the web build.
- T119b: Weatherby's optional notes on draft 2 (PASS), for the owner's verdict in the web build: Flashfire's power move is only a little whiter than the normal one (pull the white to the heart or show more blue rim); Ash Ward's power halo could be bluer; Iron Skin's crimson stone cracks (T117's `stone_ghost`) are faint at game size.
- T119b: the ramps' stops in `fx.gd` `POWER` differ from `tools/fx/emp.py`'s (the mock-ups recoloured the summed screen, the game each part): a new effect strip (T119, T126) is checked in a power pair before it is passed.
- Budget (T119b, run 458): WARN texture memory 80-82 MB on the forest, the shore, the heath, the barrows and the night plaza (+1 MB a map since T118: `fx_wildfire`); the barrows 198 → 211 draw calls; logic 0.83 → 1.14 ms a frame and Saltmere's load 391 → 518 ms (T117's run had 523 ms: runner noise or the strips' preload, to check at the gate).

- T119: Grasping Deep's hands read dark at game size in the Warrens (pale grey-green at 75% opacity among the actors, lit only by the world's light, half under the foe); the owner passed draft 2 as it is: judge them in the web build at the gate.
- T120: the Drowned Captain's icon (`ui/icon_bind_drowned.png`, `render_icons.py` `rune_bind_drowned`, `CAPTAIN_HAT` "tricorn", "patch" or "none") is still wrong for the owner after five hats; the owner asked whether Claude can copy their reference picture (a licensed stock illustration: no; its idea, a skull under a big tricorn over crossed cutlasses, yes). At the gate: a sketch or a description of what is wrong, or keep "patch" (Weatherby's fallback, an eyepatched skull over crossbones).
- T120: the art check (`style_check.py`) measures nothing in `ui/` ("0 out of range"); the icons' verdicts are only in the Log.
- Budget (T119, run 460): WARN texture memory 80-83 MB on the same maps as T119b (+1 MB a map: the Saltbinder's strips, `fx.gd` preloads every slot on every map); logic 1.05 ms a frame, Saltmere's load 494 ms.
- T119: `fx/` is 15.1 MB as raw RGBA (14.1 before; `fx_pool` 0.9 MB of it), all three classes in; EFFECTS.md section 8's 8 MB cap on texture memory to check against the Quartermaster's numbers at the gate.
- Budget (T73, run 466 and locally): "hollow" GREW about +60 draw calls (~270) only because its spot moved from the old boss room (now "vael chamber", 194) to floor 1's passage at (22, 27); new spots "drowned crypts" 209, "vael chamber" 194; the same WARNs as T120 (texture 80-83 MB on Saltmere's maps).

## Log

Older rows are in `PLAN_ARCHIVE.md`.

| Date | Task | Status | Tool calls | CI | Notes |
|---|---|---|---|---|---|
| 2026-12-10 | T107 The dungeons' pieces | STOPPED | ~70 of 70 | no CI (only `tools/` and docs change; the game is as it was); draft renders and shots run locally (Godot 4.7.2, 1920x1080) | Stopped at the budget during draft round 1, before the art lead and the owner: the code is in, its renders are not. `render_rocks.py` `CLIFFS["cave"]` (`tall_cave`: a tall land face of 8 tiles, both ends sloping down, a ragged arch over frame tile 4 whose sheet runs `CAVE_DEEP` 3.4 m back into the hill and darkens to black over a dark earth floor; no tier stone, fallen stone, scree, bush or creeper across it; its footprint leaves the portal tile and the one before it open); `gen_world.py` lays it at both mouths in place of the `^C^^` blocks (`MOUTHS`, written into `ROCKS`) once `rockfoot_tall_cave` is in `data/props.gd`, else keeps the blocks (a departure: the card lists `data/maps.gd`, but the mouths' rows come from `gen_world.py`); `render_props3d.py` `bones`/`ash`/`crack` for the `warrens` theme (`bones_decal`: limb bones, ribs, a skull's dome or a jaw, bits, pressed onto the floor and half under a drift of the floor's dust, `fade_edge`; `ash_decal`: a lumpy heap of pale ash, charred sticks, glowing cinders, sooty scanned stones; `crack_decal`: a jagged hole in a holdout floor over the dark, flakes of the floor tilted up along it, grit); `fetch_textures.py --t107` (`crag_faces`: `rock_side` from the kit's own `dark_rock_02` in two shifted tilings mixed by wrapping noise, greyed, the map's turf and soil hanging ragged over the lip, rain streaks, a damp foot; `rock_top` `gray_rocks` sun-baked with the map's grass, greyed, in its hollows; `warrens_walls`: `wall_side` from `rock_wall_08` at real size, damp and grime rising from the foot, `wall_side_1` its roots, `wall_top` regraded to saturation 0.14). The art check passed all of it at draft 1 (none OUT). The sheet `tools/mockups/t107_draft.png` (the board's Yes row, four in-game shots, the decals, today's art) was not sent to the art lead or the owner. My own look at the draft: the mouth reads as a cave in a rock face, but the arch's bare sheet is smooth beside the scanned stones; the bones are small and faint on their dust; the crack is cleaner than the twig but still thin; the Warrens' wall reads as streaky stone, not broken courses; `wall_top`'s broken edge needs `wall.gdshader` (not in the card). Left: the art lead and the owner on draft 1 (or a draft 2), the full set at 32 samples here (the cave ~2 min, the seven decals ~2 min), `gen_world.py`, `run_all.sh`, the ledger and CLAUDE.md. Tool calls went on reading the 3,500-line render scripts and on two cave renders that hid the opening (end heaps and tier stones in front of it). |
| 2026-12-10 | T73 The Hollow Deep goes down | DONE | ~50 of 40 | CI run 466 green (all tests pass); budget recorded (worst 267 draw calls, 83 MB); locally (Godot 4.7.2) `run_all.sh` all 30 pass, `PASS descent`, `PASS dungeon2` | `hollow` is the Barrow Passage (rows 0-36 of today's map, `>` at (29, 37) where the boss room's door was, `v` above it, `u` beside `<`, `floor_respawn` 180, `leash` 18; its Barrow Bones became Gloomfoxes and Hollow Pups, alternating, as the card's kinds; no boss, no `X`), T71's `hollow_2` (the Ossuary) and `hollow_3` (the Drowned Crypts) as generated, and new `hollow_chamber` (Vael's Chamber: today's boss room, its door's run kept as a short way in with `<`, `u` and an `S` at its top, so the boss is 9 from `<`; `boss_respawn` 1800, `X` to Saltmere `E`, `needs_clear`). The Crypts are the darkest: `gen_dungeon.py` `CRYPTS_LOOK` (ambient 0.12/0.14/0.19 against the Ossuary's 0.17/0.2/0.25, fewer glows; torches 0.12 as T71 set) and "more of them elite": a floor's `"elite"` writes `"elite_chance"` (0.15 against `ELITE`'s 0.06), read by a one-line hook in `main.gd` `roll_elite` (the rows regenerate byte for byte). `dungeon2.gd` follows the four levels down (each stair's target and landing, the kinds, a path to every `>`, the boss and the exit), `perf_render` gets "drowned crypts" (50, 44) among the pools, "vael chamber" (the old "hollow" spot's room) and "hollow" now on floor 1; dev menu: Hollow Deep boss in the chamber. Image `tools/mockups/t73_crypts.png` (viewed once: dark, pools to go round, an elite Bones, a torch). No Surveyor (T71 laid the floors; T72 sent none either). |
| 2026-12-10 | T72 The Warrens go down | DONE | ~45 of 40 | see the pull request's CI; locally (Godot 4.7.2) `playthrough` PASS incl. `PASS descent` | `warrens` is the Upper Runs (rows 0-17, `>` at the long room's south wall, `v` above it, `u` beside `<`, `floor_respawn` 180, `leash` 18; no boss), `warrens_2` (T71's Deep Runs) and new `warrens_den` (Old Ember's Den: today's hall, `<` at its north-west so the boss (20, 5) is not within 6 of it, `u`, an `S` for the dev menu, `boss_respawn` 1800, `X` to Saltmere `R`, `needs_clear`). Only floor 1 keeps `"mouth"`. `playthrough.gd` walks each floor to its `>` fighting what engages. `perf_render` has a "deep runs" spot, `screenshots.gd` `d_deep`; dev menu: Deep Runs start, boss now in the den. Departure: floor 2's ember vents/elites are as T71 generated them. |
| 2026-12-10 | T120 The abilities' icons | STOPPED | ~125 of 55 | CI run 462 green (budget recorded: 254 calls, 83 MB at worst, as at T119); locally (Godot 4.7.2) `playthrough` PASS ("back in Saltmere"), `hud` PASS, `classes` PASS | Top model. Owner at the start: "I would like some rune art that shows pictorial representation of the ability", so each icon is a rune that pictures its ability in place of the card's "still of its own effect" (a departure). New `tools/render_icons.py` (Blender, ~5 s an icon at 64 samples here): the rune's strokes cut as a groove into a disc of dark stone (Poly Haven `rock_face_03` photo and displacement: pitted, stained, two cracks, a chipped rim) and inlaid with worn gold (flat in the groove, its width wandering, patina, dents), one sun from the upper left, the groove's floor faintly lit in the class colour (seen only by the camera, so the gold stays gold); 224 px, drawn by `hud.gd` over 0.74 of the ring in place of the name (kept for an ability with no icon), lossless like the rest of `ui/`. Cleave a blade and its arc, Iron Skin a cracked shield, Shoulder Rush chevrons, Firebolt a comet, Flashfire a ring of flames, Ash Ward a flame in a whirl of ash, Salt Charm a bound crystal, Brine Mend a drop. Weatherby: REVISE on draft 1 (stone too clean, gold like wire, crimson and ember both copper, strokes thin at 77 px), PASS on draft 2 (`tools/mockups/icons_draft.png`; notes: wear faint at 104 px, the teal a notch down, done). Owner on draft 2: "One more round", the Captain "a skull with a pirate hat" (the anchor out); then the hat: two tricorns ("looks like a cowboy hat"), a bicorne ("looks asian"), Weatherby's advice (a plain arc never reads at 77 px; a tall gabled hat with a badge, or an eyepatch), then the owner's reference picture (a skull under a big tricorn, crossed cutlasses; a licensed stock image, used only as a reference, not copied or committed), drawn as `CAPTAIN_HAT` "tricorn": "Its still wrong, are you capable of copying? This is using far to many tokens." Stopped there (same failure past two fixes, budget long passed); the tricorn stays in the game until the gate. No perf run (four TextureRects replace four Labels). |
| 2026-12-10 | T119 The Saltbinder's effects, rendered | DONE | ~85 of 75 | CI run 460 green (all tests pass; web build v0.0.460 on itch.io); budget recorded (WARN 80-83 MB texture memory, worst 254 draw calls); locally (Godot 4.7.2) `fx` PASS three times (1920x1080, the new hands case too), `classes` PASS ("PASS captain"), `perf_render` PASS (worst 254 draw calls, 83 MB) | Top model. `tools/render_fx.py` renders the Saltbinder's nine slots (`SALTBINDER`; 48 s here at 32 samples, so no Kaggle): `fx_charm` (8 frames: a six-sided salt crystal bound with a cord, turning through one turn of its facets, glinting in two hard lights; light), `fx_shards` (8: salt crystals, cubes of halite, flung out and falling, motion-blurred, sun-lit; `impact` draws them among the actors at the foe's feet, normal blend, in place of the painted star in `glow`), `fx_pool` (6: black water in the Warrens' damp floor photo, ripples spreading, a faint cold teal glow far down, the cave's light in a sheen on its far half, salt grains on the rim; `raise_up` steps it), `fx_hand` (6: a pale grey-green, wet, gaunt hand rising through a holdout floor, fingers wide, closing to grab, streams and drops of water; `hands()` steps it at 1.2, drops spraying off), `fx_rot` (new, 8: Marsh Rot's wet green wisp of volume noise, one a particle, in place of the tinted dust), `fx_salt_ring` (grains of salt in a ring thickest in the floor photo's joints, their shadows by a shadow catcher), `fx_drop` (a teardrop of water from a 4x render), `fx_runes_tithe` (the owner's Tithe glyphs, clean strokes) and `fx_sigils`' third row (Brine Mend; rows 0-1 re-rendered 0.0/255 from main). Departures: the hands are 1.7x a man's (`HAND_S`: at real size ~20 px, lost under the foe), grey-green as the card says, not EFFECTS.md 5d's bone; the charm's painted spark star is gone (its frames glint); `tools/tests/fx.gd` gains a Grasping Deep's hands case (calls `fx.hands` on two foes) and stands Salt Charm's foe on the floor at (5, 0) (across the wall its burst landed on the wall's top). No `gen_fx.py` slot is left. Weatherby: PASS on draft 1 (`tools/mockups/fx_saltbinder_draft.png`; art check 0 out of range; notes: the rot a pale speckle, the hands too faint to judge), draft 2 (`_draft2`: the hands paler and larger, the rot a darker wetter green, the burst on the floor) to the owner: "Draft, as it is". Image `tools/mockups/fx_saltbinder.png` (today left, final right). |
| 2026-12-10 | T118b Wildfire as a body of fire, and T119b The power moves' colours (both at the owner's word: "Fix all of the above please") | DONE | ~120 (of 45 + 50) | CI run 458 green (all tests pass; web build v0.0.458 on itch.io); budget recorded (WARN 80-82 MB texture memory, worst 254 draw calls); locally (Godot 4.7.2) `fx` PASS on every run (1920x1080, seven runs: the new power checks too), `classes` PASS, `perf_render` PASS (worst 254 draw calls, 83 MB) | Top model. T118b: Firebolt's splash is one rendered strip, `fx/fx_wildfire.png` (`render_fx.py` `wild_stages`/`wild_frame`/`fx_wildfire`: 10 frames of 224 x 200 at real size, volume fire through `fire_mat` and `fire_by_brightness`, separate tongues narrowing to tips, tallest at its heart, darker patches, cooler toward a ragged edge, sinking to an ember bed; ~220 s at 32 samples here), in place of the 18 torches in a ring; `fx.gd` `wildfire()` plays 0-4 out in 0.3 s and 5-9 down in 0.9 s over `fx_burnt` as wide as the fire, held 2 s; the test's Firebolt foes on the floor. Weatherby: REVISE on draft 1 (`tools/mockups/fx_wildfire_draft.png`: "reads as an explosion", no scorch), PASS on draft 2 (`fx_wildfire_draft2.png`); image `tools/mockups/fx_wildfire.png`. T119b: new `power.gdshader` maps each light part's brightness through its class's ramp (`fx.gd` `POWER`, from `tools/fx/emp.py`; `POWER_OF`), one shared additive material a class (`power_mats`, `addm()`), set by `fx.cast` for an empowered cast, by `make_buff` and `rise` for theirs, carried into delayed parts by `keep()`/`later()` (which now skip a call whose node is freed); `light()` leans to the ramp's light; fire's and the sea's stops retuned for one part's brightness (emp.py read the summed screen), fire's power parts fed the normal ember colour, Flashfire's wave brightening gone (a faint wider copy turns blue), Ash Ward's power sigil a dim blue halo; `tools/tests/fx.gd` has each power move beside its normal cast and checks a power move's parts wear its material and a normal cast's none. Weatherby: REVISE on draft 1 (`fx_power_draft.png`: the sea lilac, fire bleached pink), PASS on draft 2 (`fx_power_draft2.png`). T119b ran before T119: T119's new strips take the pass. Folded in `side/`: T71 (ticked), the four ideas, the skills plan. |
| 2026-12-10 | Skills plan (owner request, 2026-12-07: passives, trainers, learned abilities, trees that improve them, stones, leech without a tree, balance) | DONE (planning) | ~45 | No game change (CI skips `.md` and `tools/`); `python3 tools/balance.py`: all nine builds `fair`, power 0.86-1.12 | Top model. New `SKILLS.md` (the design) and `tools/balance.py` (the Weighmaster: the nine builds fought by a bot in Python at level 15, a boss of 200 H and six foes of 12 H, toughness over 30 s; fair = each leads its class on its axis and power within ±15%). A trainer each (Brennick at the smithy, Wenna at the Chandler's, Elowen at Saltcooper's), lessons for gold every two levels (4 abilities, 3 passives), ranks 1-3 by use (Mir's training), trees of four rows with a fork in row 2, six stones (Toadstone poison, Coal Garnet scorch, Rime Pearl chill and freeze, Thunder Egg shock, Bloodstone leech, Hagstone ward) in rough, cut and polished, leech capped at 2% of max HP a second. The model's first run, on today's numbers, put the Blight at 1.9 and the Reaper at 1.8 power: Salt Charm, Marsh Rot, Brine Mend, the crew, Reaper and Flashfire move (`SKILLS.md` section 9), HP per level becomes the class's own. Owner, asked: "After Gate 14", and a fourth ability each ("Yes, all three": Sunder, Cinder Step, Bitter Mark). Cards T121-T127 and Gate 15 between Gate 14 and the river valley; the v0.1 box, Later's talents line and v0.2's stones line updated; CLAUDE.md's owner line and test table. |
| 2026-12-10 | Owner request (planning): four ideas as cards, "to be further discussed and placed in order to be decided" | DONE | ~25 | no game change (`.md` only: no check) | Wrote T121 (the town seen from inside: a still taken at the door, dimmed round the room), T122 (a trade road to the Rockfall pass with traders and patrols, a fenced barracks yard outside the north-east gate, leave to enter; three cards, outside the v0.1 box as it stands), T123 (Press Gang: the Captain's crew turn non-elite kills into slow, draining "turned" allies, bounded by a cap of 6, a 6-tile leash and the Captain's 40 s; calibrated in `gym_floor2`'s gauntlet) and T124 (Bones with their own arms: sword and shield, axe, greatsword at equal DPS, two worn things each, overlay layers like the hero's for memory) as a section before Later, each HELD for Gate 14 with its open points and a recommended answer; Gate 14's card asks them and places them (suggested order T121, T124, T123, T122). |
| 2026-12-07 | T118 finished with look A (the owner's pick) | DONE | ~45 (the finish; T118 in all ~400 over four sessions and two at once, of 75) | CI run 453 green (all tests pass; web build v0.0.453 on itch.io); budget recorded (WARN 79-82 MB texture memory, worst 254 draw calls); locally (Godot 4.7.2) `fx` PASS (1920x1080, twice), `classes` PASS on its rerun (one flake under a Blender render's load, Parking lot), `perf_render` worst 252 draw calls, texture memory 102 MB here (the local import's count, above CI's: the Quartermaster's numbers are CI's) | Top model. Owner: "The effect looks better when A is showing in the Dev menu". Kept look A, deleted B: `fx.gd`'s `flashfire`/`wildfire`/`wave_sprite` are A's (`WAVE_REACH`/`WAVE_STORED`), B's `flashfire`, `wildfire`, `wave_reach`, `wave_time` and `fx_wave` gone, A's `fx_pillar_a` is `fx_pillar` (B's gone), `fx.flash_look` and the Dev menu's "Fire look" button gone; `tools/render_fx.py` holds A's `fx_pillar` and `fx_fire_band` (`wave_stages`, `wave_frame`, `fire_by_brightness`) in place of B's `fx_wave`, `fx_pillar` and `burn` (re-rendered: both 0.000/255 from the committed strips; 43 s and 332 s here), `tools/render_fx_look_a.py` deleted, `tools/tests/fx.gd` drops its two look-A cases (keeps `FX_MOMENTS`). Image: `tools/mockups/fx_ashcaller.png` (the three casts at 0.1, 0.32, 0.45 and 0.7 s). The owner's two notes on it became cards: T118b (Wildfire loses its ring of torches: "It needs to lose the ring burner look for its aoe") and T119b (the power moves' colour pass EFFECTS.md section 6 describes and the game never built: "I don't think there is a current colour change for the special version of each move"). |
| 2026-12-07 | T71 Floor layouts (side card) | DONE | ~30 of 40 | `floors` PASS locally (Godot 4.7.2: T70's checks plus each generated floor); see the pull request's CI | `tools/gen_dungeon.py` writes `data/dungeons.gd` (`warrens_2` 70x70, `hollow_2` and `hollow_3` 80x80: rooms, runs 1-3 wide, loops, dens, dead ends, `<`/`>` path target 90-150, 25 widened tiles before `>`, spawns thin to thick, torches thinning with depth, `~` pools in the Crypts) and `tools/mockups/floors.png` (+ `floor_<id>.png`); each floor is checked and re-seeded until it passes; `world.gd` looks `Dungeons.FLOORS` up in `load_map`. `floors.gd` loads each, finds a path start -> `>`, checks no spawn within 6 of `<`. Departures: portals name the neighbours T72/T73 will make (`warrens`/`warrens_den`, `hollow`/`hollow_chamber`, `at` `u`/`v`), so the test names the stair's target and does not take it; the "walk in god mode" is the pathfinder from the start over free tiles; added `tools/tests/floor_shots.gd` for the in-game look (viewed once, the Crypts: water, walls, torches read; its zoom did not take, so it is 1:1). |
| 2026-12-06 | Look A's sources (owner request: two sessions made T118's draft 4; "make it viewable via the dev window so I can test which version came out best") | DONE | ~100 (with draft 4) | see the pull request's CI; `fx` PASS locally (Godot 4.7.2) with look A's two casts | This session's draft 4 (Weatherby REVISE, then PASS on its one send-back) first came as "Ashcaller two" (its own `fx_ash2.gd`, `fx/ash2/`, a Dev toggle); PR #193 then put it on main as look A (`fx.flash_look` "a", Dev menu -> Hero -> "Fire look", the strips byte for byte the same), so Ashcaller two is gone and what is left is what main lacked: `tools/render_fx_look_a.py`, the source of `fx_fire_band` and `fx_pillar_a` (re-rendered here: the pillar 0.00/255 from the committed strip); `tools/tests/fx.gd` casts Wildfire and Flashfire in look A and gains `FX_MOMENTS`; draft 4's sheet `tools/mockups/fx_ashcaller_a_draft4.png`. |
| 2026-12-06 | T118 restart, look B (a second session restarted it too: look A) | HELD for the owner's pick | ~105 (over 75: two draft rounds, the art lead's send-back, both looks in one build) | CI run 448 green (all tests pass; web build v0.0.448 on itch.io); budget WARN 80-83 MB texture memory (+2-3 MB: both looks' strips), not recorded until the finish; locally (Godot 4.7.2, 1920x1080) `fx` PASS (both looks), `classes` PASS, `playthrough` ran to its end, `perf_render` PASS (worst 258 draw calls, 83 MB) | Top model, from the restart brief. Merged #192 first (it was already merged). `tools/render_fx.py` `fx_wave` (in place of `fx_fire_band` and the 28 crest torches): Flashfire's wave whole, 10 frames of 288 x 256 from the game camera, one volume through `fire_mat`: the crest a curtain of uneven tongues leaning out (`lip`), the band behind it ~0.6 of the reach deep with one flame to a Voronoi cell, shrinking inward to embers and sparks on a warm wash; `burn()` runs the thickest fire to white-hot; `fx.gd` plays frames 0-6 as the crest runs out, scaled between them (`wave_reach`), 7-9 as it dies, and each foe's torch waits `wave_time`; six floor lights ride the crest. `fx_pillar` 96 x 256, soft to its edges with a broad white core, drawn 120-150 px wide. The power move's blue is a faint copy of the wave 4.5% wider (no rim ring); the Cinders glyphs dimmer. Wildfire's tongues scattered round and inside the target at mixed sizes. Draft 4 (`tools/mockups/fx_ashcaller_b_draft4.png`): Weatherby REVISE (the band a tenth of the radius, not a third; a picket of tongues, no lip; the floor glow hugging the ring; the pillar narrow; Wildfire and the blue edge fine); draft 5 (`_b_draft5`) fixed the four and went to the owner. Owner on draft 5: "I have accidentally run two sessions asking for this, can you render it but make it viewable via the dev window so I can test which version came out best"; Wildfire: "Reads as fire". So: the Ashcaller's shared strips rendered at full quality here (220 s; with the wave and pillar ~7 min, under Kaggle's 20), and the other session's draft 4 (branch `ccr-ad4d2e15-xlh253`, commit `f03c589`: its `fx_fire_band` and pillar as `fx_pillar_a`, its code as `flashfire_a`/`wildfire_a`/`wave_sprite_a`) brought in as look A beside B, switched by `fx.flash_look` from the Dev menu (Hero → "Fire look"); both looks side by side: `tools/mockups/fx_ashcaller.png`. My drafts are named `_b_` so the two branches' `fx_ashcaller_draft4.png` don't collide. Not ticked: the finish waits on the pick (T118's "Finish"). |
| 2026-12-06 | T118 The Ashcaller's effects, rendered | STOPPED | ~77 of 75 | No game change in the pull request (CI skips it); `fx` PASS locally on every draft (Godot 4.7.2, 1920x1080) | Top model. Stopped at the card's three draft rounds: owner on draft 3, "Closer to the mock-up". `tools/render_fx.py` gained the Ashcaller's builders: one flame shader (`fire_mat`, the `FIRE` ramp; a heat field of 4D volume noise, emission on black) for `fx_torch` (8 x 2 variants), `fx_fireball` (8), `fx_burst` (8), `fx_pillar` (4), `fx_fire_band`; `fx_burnt` (near-black soot, crazed charcoal, ash, charred lumps), `fx_ash_front`/`_back` (gritty strands), `fx_runes_cinders`, Ash Ward's row of `fx_sigils`. Departure: Mantaflow fails in the pip bpy 5.3 build, so volume noise (the card's fallback). Draft 1 (`fx_ashcaller_draft.png`): Weatherby REVISE (the burst lost behind the sparks, torches copies of one flame, the pillar a laser, the wave a pale disc, scorch and ash invisible); draft 2 (`_draft2`, the strips at its foot): Weatherby PASS (two notes, Parking lot); owner: "Doesn't look like a solid ring of fire, am I missing something?" (and "One more round first", which the form dropped); draft 3 (`_draft3`, Flashfire: 28 overlapping flames on the crest, a solid crest): owner asked for the concept art, then "Closer to the mock-up"; after the stop: "it looks like a ring burner on a stove" (restart brief on T118's card). The pull request keeps `fx/`, `fx.gd` and CLAUDE.md as on `main` (draft 3 is commit `e48dd68`: torches picked from two rows, flipped, sized, leaned; the bolt turned along its flight; low licks round Wildfire's target). Over budget by the third round and a restart. |
| 2026-12-06 | T117 The effects renderer, and the Sellsword | DONE | ~92 of 90 | CI run 438 green (all tests pass); `fx` PASS locally (Godot 4.7.2, 1920x1080, three times); budget recorded (WARN 80-81 MB) | Top model. `tools/render_fx.py`: the game's camera, top-down (what fx.gd lays flat and turns) and level (the sigil) at 1.83 m = 88 px; a light pass (emission on black, stored as colour with alpha = brightness) and a solid pass (the sun, alpha); strips with `--only`, `--draft`, `--sheet`. Fifteen slots: `fx_sweep` (8 frames), `fx_runes_fury`, `fx_ring`, `fx_ring_outer`, `fx_bolt` (4), `fx_column` (8), `fx_spikes` (6), `fx_glow`, `fx_spark`, `fx_grit` (4), Iron Skin's row of `fx_sigils`, `fx_stone`, `fx_dust` (8 x 2, Kenney's `fx_smoke_*` deleted), `fx_cracks` (2), `fx_skid`; the full set 61 s here at 32 samples, so no Kaggle. `fx.gd`: the sweep and dust play as flipbooks, `bolt()`/`spikes()` are sprites (a glow row and a core row, flickering to a second shape) in place of `Line2D`, sparks fly aligned, `grit()` throws rendered chips, Iron Skin's stone is a copy of the hero's frame every tick through `STONE_CODE` (crimson cracks in the power move), skid marks under the rush, the cone's light on the floor, Cleave's runes 1.5x. Departures: Cycles' motion blur moves a turning blade along a straight chord (grain), so each smear frame adds 96 steps of the swing, older ones fainter; the owner's glyphs are read by parsing `tools/fx/` (its modules need the downloads to import); the cone reuses `fx_bolt` along the floor (no strip of its own); the Ashcaller's and Saltbinder's sigil rows wait for T118-T119; `fx/` is 8.1 MB as raw RGBA, all three classes (~2 MB compressed). Draft 1 (`fx_sellsword_draft.png`): Weatherby REVISE (runes flat as stickers, the stone a flat mask, lightning uniform hairlines, grit and dust invisible); draft 2 (`_draft2`): REVISE (the stone still flat at game size, the cone thin, the runes small); owner on draft 2: "One more round first", still wrong: Cleave's smear, Reaper's lightning, Iron Skin's stone, the Fury runes; round 3 fixed those (bigger plates with dark seams, lit top edges, darker feet; thick-trunked bolts, a floor glow; runes 1.5x, a stronger bloom; a wider, fuller smear, bigger grit) and finished without asking again, as the owner chose. Over budget in calls by the three rounds. |
| 2026-12-06 | T70 Floors, the way down and kiting (side card) | DONE | ~35 of 50 | all 29 local tests pass (Godot 4.7.2 `run_all.sh`, `floors` included); CI on the PR not yet read | Sonnet. A map with `"floor_respawn"` (seconds: 180 underground) is a floor: its non-boss kinds respawn at that rate (`main.gd` `respawn_secs`), leaving it files its monsters by map id for `FLOOR_MEMORY` 600 s (`remember_floor`; `world.gd` `build_monsters` calls `recall_monster`; the clock is `floor_clock()`, real seconds plus `floor_skew` for tests). Portals with `"stair": true` (`"down": false` for `<`) draw stepped diamonds in place of rings and name themselves within 3 tiles; arrival markers `u` (by a `<`) and `v` (by a `>`) are the landings, since a marker on the portal tile would bounce you back. `world.gd` `floor_rules()` at load: no spawn within 6 of a `<`; `"gauntlet": {"kinds", "count"}` adds that many within 10 of `>` and an elite guardian of the toughest kind on the free tile beside it nearest the `<`; a map's `"boss_respawn"` (s) keeps its boss away and `cleared` true while the saved kill (`inv.boss_kills`, in `save.json`) is younger. `"leash"` per map (default 10). Gyms `gym_floor1`, `gym_floor2`, `gym_chamber` (`data/gyms.gd`), `tools/tests/floors.gd` (`PASS floors`, in `run_all.sh`). Departures: the existing Warrens and Hollow Deep keep their old respawn rules until T72-T73 give them `floor_respawn`; "a hero tapping past a pack gets through" is checked as a free-tile path from `<` to `>` round the pack, not a tap with bites; no screenshot taken (the stair's look is a stepped placeholder). |
| 2026-12-06 | Gate 13d review | DONE | ~65 | CI run 432 green on the PR (the review's commit): all tests pass, `wildlife` with its new wait too; no Godot run here (no game code) | Top model. Step check: `main` at T114's merge (#188), no open pull request; one unmerged branch not on the stale list, `ccr-fc22ff54-kr8yt5` (the test maps' Go buttons and `gym_blend`, 2026-12-04, never a pull request). The owner's message was "Gate 13d" with no notes: two rounds of tap questions. Town: "Yes, it passes". Next: "I would like to re-render the abilities. I think they are created in python"; asked, "Effects and HUD icons", then "Dungeons": cards T117 (`tools/render_fx.py` and the Sellsword), T118 (the Ashcaller), T119 (the Saltbinder), T120 (the abilities' icons in the HUD's rings), then T70–T73 and T107 to Gate 14, the valley and the mill (T115–T116) after it; T70 and T71 may run beside the effects cards. The test maps: "Bring in, park the rest": the branch merged (its side record folded in), heights and the Cornish coast to Later, v0.2. T111's and T112's 30 pieces (never filed): "Art lead looks once": 25 PASS, 5 REVISE (`prop_bench1x2`, `prop_bar1x2`, `prop_counter1x2`, `prop_shrine2x2`, `prop_fishing_boat`), filed, to Later's Town polish with T108-T110's open points. `wildlife.gd` waits for the hind's run to end (up to 8 s; CI run 430's flake). Gate 13c's cards ran: T108 ~135 of 80, T109 ~100 of 70, T110 ~145 of 55, T111 ~55 of 70, T112 ~45 of 65, T113 ~100 of 80, T113b ~220 over four sessions of 60 (closed at draft 8, `fox.zip` kept), T114 ~145 over two of 50: ~950 calls on ~530 of budget, the draft rounds, the art lead's rounds and the renders' waits again, so the new art cards have 55–90. "A draft first" and the card rules are now a standing section, "Art cards". Parking lot cleared: the fox's licence to Later (before any public release), the budget's WARN to Later (texture memory) and Gate 14, the rock kit's, timber's and roofs' points to Town polish, the coast and heights to v0.2. Archived Gate 13c's note and fixes, Gate 13d's line and their Log rows. |
