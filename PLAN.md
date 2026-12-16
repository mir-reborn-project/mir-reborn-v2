# Mir Reborn — build plan

Read this file at the start of every session, after CLAUDE.md. It says what to
build next and how much effort a session may spend. **Economy of usage is the
first priority: a small finished task beats a large unfinished one.**
Finished milestones and older Log rows are in `PLAN_ARCHIVE.md`. Do not read
it unless a card points you there (gate reviews may grep it).

## Next session (the owner's instruction; rewritten at the end of every session)

- **Before starting:** check that T138's pull request has a green CI check, then merge it (never merge a red one).
  Close PR #223 (T133's first copy) without merging, if still open. Then open the web build on itch.io (or, for
  the phone, Actions → Build Android APK → Run workflow on `main`, then install the APK from the `dev` release)
  and play for ten minutes from a new save, using the dev menu to reach anything far away: both dungeons to the
  base (the GATE 16 card in the queue lists what to note).
- **Model:** top model
- **Paste this as the first message:**

  > Gate 16 review. Read PLAN.md and run the review. Open a pull request when done. My play notes: <owner fills in>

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
   test), `claude/new-abilities-effects-render-fdaur6` (T126's Log row,
   folded in at Gate 15), `ccr-7699fe9b-m7048o` and
   `claude/t127-finish-179700282921033` (T127's copies, superseded by
   #213 and #214), `ccr-7f2eeadf-ympp9f` (the Captain's blink, reversed
   by T139 at Gate 15), `claude/mir-floor-dimensions-t133-vbniyh` (T133's first copy, PR #223), and every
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

- **Which cards.** At Gate 15: none. T139 and T140 both change
  `tools/tests/stones.gd` and `CLAUDE.md`, and T132 comes after them. Render cards
  still run one at a time ("Art cards"). A gate may mark cards that can
  run side by side; no card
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
  `PLAN_ARCHIVE.md` unless the card names it. The render scripts
  (`tools/render_*.py`, 2,000–3,500 lines each) are read the same way:
  `grep -n "^def \|^[A-Z_]* = "`, then only the builders and tables the
  card names (Gate 14: T107 spent most of its 70 calls reading them
  whole).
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
  Warrens (three floors and Old Ember's den at the base) and the
  Hollow Deep (four floors and Vael's chamber at the base), with the most
  monsters at the way down and kiting past them part of the game (Gate
  14: floors of about 150×150 with runs twice as wide, rendered walls,
  each floor its own look, clutter and landmark rooms, the dungeons'
  own monsters: T132–T138, T107b); the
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
- **Length:** set at Gate 16 by timing a new save to both bosses dead and
  both chains done (Gate 14 did not time it; the floors grow after Gate
  15). A first guess: about four hours; it was two before the province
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
   gets the sheet, which shows the board's Yes row beside the draft (and
   an art card's target panel, "Art cards"), and answers PASS or REVISE
   with at most five fixes, each naming a STYLE.md rule (or "Target": a
   piece that does not read as its target). On REVISE the session fixes
   them in one more draft round and sends that to the owner whatever the
   second verdict (one send-back at most, so it never loops). Both
   verdicts go in the Log beside the owner's answer. It judges look only,
   never the card's choices; the owner has the final say.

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
| **The Surveyor** | a place's layout from the game camera | agent `surveyor` | every draft of a place, a dungeon floor or a piece set in the world, whether its card names it or not ("Places made for the camera") |
| **The Quartermaster** | the phone budget: draw calls, texture memory, logic, texture sizes, the web build | script `tools/budget.py` | every CI run (summary page, "Budget"); recorded at the end of every card (below) |

The Quartermaster warns at 80% of a limit (WARN) and when a number moved
more than 20 draw calls or 5 MB since the last recorded card (GREW); a
WARN or GREW is one Parking lot line for the next gate. Since the review
of the reviewers (owner, 2026-12-15) it judges texture memory on a
2400×1080 phone as well: CI measures at 1280×720 and the screen buffers
grow with the screen, so a phone holds ~21 MB more than CI says (run 522:
Saltmere's 70–71 MB is ~91–92 MB on a phone, a WARN CI's number never
showed). Logic and Saltmere's load time are GREW past twice the last
record, not before: the CI runner alone moved them 1.7–1.8× at T134 with
no code changed. At the end of a
card whose CI run is green, record it as the new baseline with the Log
row: `python3 tools/budget.py --run <CI run number> --record <card>`
(reads the run's job log through `gh`; commit `tools/budget.json` with
the Log row). Its history shows which recorded card moved texture memory
most.

To come, written as cards at a gate when their work starts (Later):
**the Notary** (originality and licences: every new PNG and OGG credited
CC0 or OFL in its `CREDITS.md`, a script; new names, NPC lines and item
text free of Mir's and other games', an agent), **the Gilder** (the HUD
and panels against the mock-up at phone size, with the UI cards; the
art check measures nothing in `ui/`, so T120's icons have only the Log),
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
- starts from a **target the owner approves** (owner, 2026-12-15, after
  the review of the reviewers: 5 of the 18 drafts Weatherby passed came
  back on how they read, and the fox, the fire and the cave spent their
  rounds finding out what was meant). Before draft 1 the session makes
  one panel, `tools/mockups/<card>_target.png`: each new piece from the
  game camera at 1:1 beside the slice's cottage, with one line under it
  on what it must read as ("a cave mouth cut into a hillside; its dark
  inside is the first thing you see"). It holds whichever of these the
  piece has: a grey shape render (no materials, 8 samples: outline,
  size and mass; seconds here); the passed pieces it must match; the
  card's mock-up (the effects' `tools/mockups/effects_*.png`); photos the
  owner sends. No painted concept art (STYLE.md: painted reads as
  cartoon) and nothing from another game; a picture that is not ours,
  CC0 or the owner's own is reference only, never committed (T120's
  hat). The panel goes to the owner with one tap question ("Is this the
  target?") before any material is rendered; a "no" redoes the panel and
  is not a draft round. Every draft sheet then shows the approved panel
  beside the draft, and the art lead judges the draft against it. A card
  that only re-renders a piece the owner has passed (a full set, a
  recolour, a fix the owner named) skips it: the passed piece is the
  target;
- renders a draft first, runs the art check and the art lead on its
  sheet, then sends it to the owner (below); at most three draft rounds
  before the owner's word;
- makes every draft sheet show, beside the board's Yes row and the
  target: each piece at 1:1 in the game; a 3×3 patch of anything that
  repeats (a decal, a heap, a wall run, a ground), tiled as the game
  lays it, so a printed look shows (T107b's heaps "need to tessellate so
  they don't look printed"); and, on a redraft, the owner's last
  send-back word for word under it, which the art lead checks point by
  point (owner, 2026-12-15, the review of the reviewers);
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
  waits), so art cards are budgeted 55–90;
- counts the owner's send-back of the same piece toward the stop rule's
  two fix attempts (Gate 14). After the second, the session keeps the
  closest version, says so, and holds the piece for the gate. T120's
  Captain went through five hats, and T118 ran four sessions.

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
  | dungeon wall (`render_rocks.py --dwall`) | ~22 s (T134: the 40 renders of both kits 14.8 min, ~6 s a draft piece) |
  | quay, rampart, timber (`render_rocks.py`) | ~30 s (T109: the 21 renders 10 min) |
  | hedge (`render_rocks.py`) | ~50 s (T105) |
  | building (`render_buildings.py`) | ~4 min (T110: the lighthouse and four board-roofed pieces 20.5 min; T91's 14 kit pieces ~12 min) |
  | tree (`render_props3d.py`) | ~1.5 min |
  | prop (`render_props3d.py`) | ~1-4 min (T106's stalls ~4 min) |
  | decal (`render_props3d.py`) | not timed yet |
  | effect strip (`render_fx.py`, T117) | ~1-6 s a strip (T117: the Sellsword's 15 slots 61 s at 32 samples, its two dust strips of volume noise ~50 s of it); fire of volume noise ~3-6 s a 96-128 px frame at 8 samples (T118: the Ashcaller's 10 slots 237 s at 8 samples; at 32 samples its eight shared slots 220 s, `fx_fire_band` (10 frames of 320 x 248 at twice the samples) 332 s and `fx_pillar` 43 s; T118b: `fx_wildfire` (10 frames of 224 x 200 at twice the samples) ~140 s at 8 samples, ~220 s at 32 (beside a Godot test); Mantaflow fails in the pip bpy 5.3 build; T119: the Saltbinder's 9 slots 48 s at 32 samples, `fx_rot`'s volume 40 s of it, the same at 8; T126: the six new strips 84 s at 32 samples, `fx_embers`' and `fx_ash_burst`'s volumes 69 s of it, ~75 s at 8; T127: its five status strips and the sigils' Hagstone row 6.5 s at 8 samples, 4.6 s at 32) |
  | character set (`render_chars.py`, every clip and direction) | ~0.6-0.75 s a frame (T149 at 2x, 16 samples: ~0.55 s a frame here, ~2.5 min a set; the 15 town sets and the Drowned 35 min, Bones, its rare and the five animals 23 min; T113: the merchant's ~4 min, the 13 sets ~1 hour here; T114: a hero set is 776 frames, ~10 min; since T114 a fresh clone, Kaggle's too, fetches the itch.io character packs, `tools/itch.py`). **Here, never Kaggle**: T114's 30 sets took 709 min on Kaggle's T4s, ~3x this cloud (a small frame is mostly Blender's per-frame work, not Cycles); over 2 hours, split into background commands under 2 hours |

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
  sends its art sheet to Weatherby as well. Since the review of the
  reviewers (owner, 2026-12-15) that means every draft that lays out a
  place or a dungeon floor, or sets a piece in the world (a cave mouth in
  a hillside, clutter on a floor, a landmark room), whether or not its
  card names the Surveyor: T71–T73's floors and T107b–T107d's cave mouth
  had none, and it was the owner who found the cave "out in the open". On
  REVISE the session fixes the points in one more draft before the owner
  sees it (T133 sent its REVISE on unfixed, and a ~45-call session
  followed).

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
fixes (T108–T114, T113b), Gate 13d and its fixes (T117–T120), the
dungeons going down (T70–T73, and T107, carried on as T107b), Gate
14's line, Gate 14's note, the skills (T121–T127) and Gate 15's line are
in `PLAN_ARCHIVE.md`.
T31 (forge glow) is a tweak: the owner sets the light in the dev menu
(Lights tab) and pastes the Copy lines into a tweak session. T32 (people
at home) waits in Later until after the slice (owner, Gate 8).

Gate 15, 2026-12-13. The owner's message carried no play notes, so the
review asked two rounds of tap questions, then one on the Captain.
- **The trainers pass** ("Yes, they pass"): the visits, the lesson prices,
  ranks by use, and each class different from level 1.
- **The nine builds are fair** ("Fair, keep numbers"): no balance pass.
- **The statuses and the new effects pass** ("Yes, they pass").
- **The stones' drops pass; leech is too weak.** Asked with the model's
  three weighings, the owner chose the cap at 3% of max HP a second and
  Bloodstone at 9/14/18% (all nine stay `fair`, power 0.86–1.13). A cap of
  4% would push the Reaper and the Pyre out (1.16, 1.15). See T139.
- **Stones stack in the bag** (T124's Parking lot line; `SKILLS.md`
  section 6 says they stack). See T140. The Training panel's Mark button
  was offered too and not picked, so it is closed.
- **The Captain's pool** (owner: "more like castling in chess"). The blink
  on `ccr-7f2eeadf-ympp9f` (T122's branch, pushed after its pull request
  merged) sank the hero and raised him beside the Captain. The owner wants
  the reverse: the Captain rises on the nearest free tile; his pool stays
  open 3 s or until used; a second press sinks the hero and brings him up
  out of the pool. "In a gauntlet scenario it enables you to run to the
  middle of the pack and jump out to the pool that still hasnt closed."
  The branch is not merged; T139 takes what fits from it.
- **Order:** T139 and T140 (then T139b, the owner's sequence for the
  pool, 2026-12-14), then the dungeons rebuilt (T132–T138, Gate
  16), the river valley, the owner's four ideas (Gate 17).
- **Brought in:** T126's Log row, which never reached `main` (its last
  commit was pushed after PR #211 merged); the tap-to-read side record.

### Gate 15 fixes (owner, Gate 15)

Every card here takes its names and numbers from `SKILLS.md`. A
deliberate change is made in `SKILLS.md` and `tools/balance.py` first, and
the Log row carries `python3 tools/balance.py`'s verdicts. The skills
cards (T121–T127) and their rules are in `PLAN_ARCHIVE.md`.

- [x] **T139 Leech, and the Captain's pool** — model: Sonnet (budget 45) — `sketch`
  - **Leech** (owner, Gate 15: "Leech too weak"; their pick of the three the
    model weighed):
    - `LEECH_CAP` 0.02 → 0.03, and Bloodstone's grades 6/9/12% → 9/14/18%;
    - in `data/stones.gd` (the numbers and the stone's text) and
      `tools/balance.py`;
    - in `SKILLS.md` sections 6 and 7, and section 9's table (`--md`);
    - Den Mother's Fang stays 4%.
  - **The Captain's pool** (owner, Gate 15, above). In `crew.gd`:
    - `call_captain` raises him on the free tile nearest the hero (today
      two out);
    - his pool (`fx_pool`, T119's black water, as `fx.rise` opens it)
      stays open on that tile for 3 s after the call, then closes;
    - a second press of his ring while it is open (free: no mana, no
      cooldown; `use_ability` asks `crew` before its cooldown check) sinks
      the hero where he stands (`fx.sink`) and brings him up out of the
      pool (`fx.rise`), on the nearest free tile if the pool's is taken;
    - the pool then closes, and the Captain stays where he is, fighting.
      Once a call;
    - while the pool is open, the ring's rim is lit (`hud.gd`);
    - the ability's text in `data/skills.gd` says so.
    `git show d0f5fa6` (the blink, not merged) has a timer, a sink and a
    rise to start from.
  - Test:
    - `stones.gd`'s leech checks follow the new numbers;
    - `classes.gd`: the Captain beside the hero; the pool open, and shut
      after 3 s; a second press within it lands the hero on the pool's
      tile, the Captain unmoved; a third press does nothing; a press after
      3 s does nothing (still cooling down);
    - all tests pass. If `playthrough.gd` prints `FAIL elite` (T127's
      flake), one line in the Parking lot.
  - Images: the hero in a pack, the Captain fighting and the pool open
    behind them, viewed once.
  - Files: `data/stones.gd`, `tools/balance.py`, `SKILLS.md`, `crew.gd`,
    `main.gd` (`use_ability`'s hook), `fx.gd` (the pool held open),
    `hud.gd`, `data/skills.gd`, `tools/tests/stones.gd`,
    `tools/tests/classes.gd`, `CLAUDE.md` (`crew.gd`'s line).

- [x] **T140 Stones stack in the bag** — model: Sonnet (budget 40) — `sketch`
  - Owner, Gate 15: "Stones stack in bag". Today `inventory.gd`'s `bag` holds
    one id a slot, so 15–25 stones a run fill its 20 slots.
  - In `inventory.gd`:
    - stones of one id share one slot with a count; gear stays one a slot.
      Rec.: a `counts` array beside `bag`, so `bag` stays one id a slot for
      every caller;
    - `add`, `remove`, `sell` (one at a time) and `buy_back` follow;
    - the save keeps the counts. An old save's loose stones fold into
      stacks on load.
  - `inventory_ui.gd` and `shop_ui.gd`: the count in the slot's corner.
  - `skills.gd` `set_stone` and `take_out`, and the talent panel's picker
    (`talent_ui.gd`), take one from a stack and give one back.
  - Loot on the ground stays an item a drop; picking one up adds it to its
    stack.
  - Test: `stones.gd`:
    - five rough Toadstones in one slot;
    - set one and four are left; take it out and there are five;
    - sell one;
    - an old save with loose stones loads as stacks;
    - `shop.gd` passes, and all tests pass.
  - Images: the bag with stacks, viewed once.
  - Files: `inventory.gd`, `inventory_ui.gd`, `shop_ui.gd`, `skills.gd`,
    `talent_ui.gd`, `tools/tests/stones.gd`, `CLAUDE.md`.

- [x] **T139b The Captain's pool, the right way round; Long Binding keeps him up** — model: Sonnet
  (budget 50) — `sketch`
  - Why (owner, 2026-12-14, after T139): T139 raises the Captain beside the hero
    and opens the pool on his tile, so the jump back moves the hero one tile.
    The owner's sequence:
    1. the hero runs into a pack;
    2. the Captain and crew walk slower (4.5 tiles a second against the
       hero's ~5.5 steps; slower again on diagonal steps), so he trails,
       often off screen;
    3. a press: he sinks where he stands and rises on a free tile beside
       the hero out of a second pool;
    4. his first move is to bring his crew up on the nearest free tiles;
    5. for 3 s the hero can sink and rise from the pool the Captain left;
    6. so the hero can leave the fight while the crew holds it.
    And: "have a talent point make him permanently up, resuming him is not
    the way I want to play his build."
  - The ring has two states (`main.use_ability`, `crew.gd`):
    - **He is down:** a press raises him beside the hero, as today (20 mana,
      45 s cooldown, the power move's three sailors). No pool opens.
    - **He is up: the pool.** A press (no mana; its own 10 s cooldown,
      `crew.pool_cd`; kill power is not spent on it):
      - he sinks where he stands (`fx.sink`);
      - he rises on the free tile nearest the hero (`fx.rise`);
      - the sailors standing sink with him and rise round him on the
        nearest free tiles: as many as stood, each keeping its HP (not a
        fresh five, so Grasping Deep's "all five up" is not free);
      - he roars as he rises (`taunt_t` 0): foes within 3 tiles turn on him
        for 3 s, so the pack stays on him when the hero leaves;
      - his old tile stays open as a pool for 3 s (`pool_tile`, `pool_t`,
        `fx.hold_pool`), only if it is within 12 tiles of the hero (the
        distance at which a lost thrall already steps out beside him);
        past that he still comes, but no pool stays open.
    - **The jump:** a press while that pool is open (free, once) sinks the
      hero and raises him on the pool's tile, or the nearest free tile if it
      is taken (T139's `crew.jump`, unchanged). He stays with the pack.
    - While he is up, the ring shows the pool's cooldown, and its rim is
      lit while the pool is open (T139's).
  - **Long Binding** (Binding's row 2, a fork with Hard Crew; the id stays
    `long_binding` so saves keep the point): "The Captain stays until he
    falls." (was 20 s longer). `talents.gd` `thrall_time` gives no end.
    If he falls, his crew sinks with him and the ring raises him again
    once its 45 s from his last raise are up (simplest; today's rule).
  - **He follows through a portal or a stair** while his time lasts (so
    always with Long Binding): after `load_map`, he and the sailors that
    stood rise beside the hero, each keeping its HP and the time left. A
    save does not keep him; after loading, the first press raises him.
  - **The Drowned Lord** (`SKILLS.md` section 8, `data/builds.gd`,
    `tools/balance.py`) takes Long Binding in place of Hard Crew: it is the
    Captain's build and the owner's way to play it. Weighed before writing
    this card (`balance.py` on a copy, Long Binding as no end): boss 46.8 →
    43.2 s, pack 16.9 s unchanged, toughness 1.14 → 1.02, power 1.07 →
    1.06, every build still `fair`. Its weakness reads "ramp-up after he
    falls" (was "5 s gap between Captains"). The model does not weigh the
    jump (movement is not modelled); one sentence in section 9 says so.
  - `SKILLS.md`: section 4's Captain row, section 5's Binding row,
    section 8's Drowned Lord row, section 9's table (`--md`).
  - `data/skills.gd` and `data/talents.gd`: the Captain's and Long
    Binding's text say all of this.
  - Test (`classes.gd`, `_t139` rewritten):
    - raise him; move the hero 6 tiles from him; a press: he stands beside
      the hero, the sailors that stood (as many, their HP) round him, the
      foes within 3 tiles of him taunted, the pool open on his old tile;
    - a second press within 3 s: the hero on the old tile, the Captain
      unmoved; a third press does nothing; after 10 s a press moves him
      again;
    - with him 13 tiles away, a press brings him and opens no pool;
    - with Long Binding he still stands after 120 s; without it he is gone
      after 40 s;
    - he and his crew come through a stair (`warrens` to `warrens_2`);
    - `builds.gd` passes the Drowned Lord with Long Binding, and all tests
      pass.
  - Images: the hero at the old pool, the Captain and his crew in the pack,
    viewed once.
  - Files: `crew.gd`, `main.gd` (`use_ability`'s hook, a line after
    `load_map`), `talents.gd`, `hud.gd`, `data/skills.gd`,
    `data/talents.gd`, `data/builds.gd`, `tools/balance.py`, `SKILLS.md`,
    `tools/tests/classes.gd`, `CLAUDE.md` (`crew.gd`'s line).

### The dungeons rebuilt (owner, Gate 14)

Owner, after playing both dungeons (Gate 14): "Floors arnt big enough.
Walls need a proper texture, wearherby should investigate. Not enough
character." Asked: the floors "150×150 another floor and corridors twice
as wide"; the walls "Rendered pieces" (Weatherby's first fix, below);
character, all four offered (clutter and set pieces, each floor its own
look, landmark rooms, their own monsters), "All of this assuming we can
fix the creating size of the game": read as room in the phone's memory
and the build first (T132). T107 "after Gate 15", so with these (T107b).

Weatherby on the walls (Gate 14, asked for by the owner): REVISE, texture
alone can't fix them. They are 0.9 m boxes (`h` 44) with a flat lid and a
straight, square top edge (rule 5): "a low garden brick wall around a
room". The brick is small, regular and orange-brown, repeated block to
block. There is no damp at the foot (rule 3), no overhang and no
variation along a run. T107's `rock_wall_08` is on the right road (rules
2, 4) but is still a box. His fixes, in order:
1. Pieces rendered like the rock kit (runs, corners, ends, 2–3 variants;
   a leaning, chipped, broken top; a rounded arris).
2. ~100–128 px tall (2–2.7 m), the see-through window kept.
3. A ragged lip, overhang, rubble and roots, fallen stone at the foot
   (`end_heaps`, `drape`).
4. Damp, moss and mineral streaks to ~0.8 m, and a contact shadow.
5. Variation from piece to piece.
6. Each dungeon its own stone: the Warrens warm sandstone and ash, the
   Hollow Deep cold green-black wet stone.

On character: torch pools on tall, uneven, wet rock; roots, bones, rubble
and collapsed arches; floors with irregular edges and ledges.

Every card here:
- follows "Places made for the camera": each floor's shots go to the
  Surveyor;
- follows "Art cards" where it is one;
- keeps the floors generated by `tools/gen_dungeon.py`; the boss
  chambers and the landmark rooms stay hand-made.

- [x] **T132 Room for the dungeons: what fills memory and the build** — model: top model (budget 50) —
  `sketch` (nothing on screen changes)
  - Why: the owner's condition above. The Quartermaster has warned since T109: Saltmere's areas use 80–83 MB
    of the 100 MB texture memory limit, the dungeons 38–39. `fx/` is 15.1 MB raw against EFFECTS.md's 8 MB
    cap, because `fx.gd` preloads every class's strips on every map. The web build is 110 MB (62 at run 151).
    The cards below add floors four times the area, rendered walls and props, and monster sets.
  - Measure: `perf_render.gd` prints each area's 15 largest textures (MB each, and what loads them); the
    table goes in the Log row.
  - Free room without changing the look. Rec.:
    - `fx.gd` loads only the hero's class's strips (and the crew's), on first use, not every class on every map;
    - textures loaded on a map that never draws them (another theme's) are not loaded;
    - `ui/` and `fx/` VRAM-compressed where it doesn't show, judged side by side at 1920×1080 (one shot).
    Target: every area under 70 MB, and the web build no larger.
  - Budget what comes: the Log row estimates T134–T138's memory per floor (a wall kit, the props, the
    monster sets at ~4 MB each as whole sets) against the 100 MB limit; a card that would pass 80 MB on a
    floor says so in its draft.
  - Test: all tests pass; `perf_render.gd` within budget; the Quartermaster recorded.
  - Files: `fx.gd`, `main.gd` (the preloads), `world.gd` (a theme's loads), `tools/tests/perf_render.gd`,
    `project.godot` (import defaults, if any), `CLAUDE.md`.

- [x] **T133 The floors at Mir's size** — model: Sonnet (budget 55) — `sketch`
  - **Done 2026-12-14**: every floor 150×150, runs 2–6 wide, `warrens`/`hollow` generated from a stamped entrance, `warrens_3` and `hollow_4` added; see the Log row. Not done: a zoomed-out shot that the game's own zoom does not override (the shots' zoom 0.5 reads near 1:1; T72's Parking lot line stands).
  - Owner: "150×150 another floor and corridors twice as wide".
  - `tools/gen_dungeon.py`: every floor ~150×150. Runs 2–6 tiles wide (twice today's 1–3), rooms larger in
    step, the path target from `<` to `>` about twice today's, and loops and dead ends in step. Packs per
    room as today, so about four times a floor's monsters. The gauntlet's widened stretch is 50 tiles at 10
    wide. Edges wander (a share of edge tiles nibbled or bulged), so no run is ruler-straight.
  - The first floors are generated too. The Upper Runs (`warrens`) and the Barrow Passage (`hollow`) move
    into `data/dungeons.gd` and keep their ids, their `"mouth"` and their kinds. Each keeps its entrance
    room, hand-made and under 20×20, stamped at `S`/`<`.
  - A floor more in each (working names; the owner may rename):
    - the Warrens: Upper Runs, Deep Runs, **the Cinder Galleries** (`warrens_3`: the warmest, ember vents,
      more elites), Old Ember's Den;
    - the Hollow Deep: Barrow Passage, Ossuary, Drowned Crypts, **the Sunken Nave** (`hollow_4`: flooded
      galleries under a drowned church, the deepest), Vael's Chamber.
    Today's kinds until T138. Stairs rechained (`>` to the next floor's `<`); stairs sit at a room's far
    end, not a random tile (T71's Parking lot line).
  - Floors over `SMALL_MAP` (96) build by sector as Saltmere does (T60). T70's floor memory, leash and
    explored minimap stay as they are.
  - Shots: `floor_shots.gd` zoomed out, with its zoom no longer overridden by the game (T72's Parking lot
    line), plus three routes at 1:1, 1920×1080: `tools/mockups/t133_floors.png`. The Surveyor once ("a
    dungeon floor: cross it, kite past packs, find the way down").
  - Test:
    - `floors.gd`: every floor loads, a way runs from `<` to `>`, nothing within 6 of `<`, no run under 2 wide;
    - `dungeon2.gd` and `playthrough.gd` follow the new chains, crossing a floor by the Dev menu's teleport
      past its first room where a walk would take minutes of CI;
    - `perf_render.gd` a spot on each new floor; `perf_logic.gd` a 150×150 floor loads faster than Saltmere;
    - all tests pass.
  - Files: `tools/gen_dungeon.py`, `data/dungeons.gd`, `data/maps.gd`, `dev_menu.gd` (Go: the new floors),
    `tools/tests/` (`floors.gd`, `dungeon2.gd`, `playthrough.gd`, `perf_render.gd`, `floor_shots.gd`,
    `screenshots.gd`), `tools/mockups/floor_*.png`, `CLAUDE.md`.

- [x] **T134 The dungeon wall kit** — model: top model (budget 90) — `final`, an art card
  - **Done 2026-12-14** (owner on draft 2: "Complete the renders on here for t134"): the full set of both kits, 40 renders
    here in 15 min (`render_rocks.py --dwall`), the doors and stairs added; sheet `tools/mockups/t134_kit.png` (overview
    `t134_kit_all.png`); Weatherby PASS; the ledger filed. All in `tiles/warrens/` (the Hollow Deep uses that theme until
    T136 gives it its own look; `tiles/hollow/` waits for it).
  - Why: Weatherby's finding above; owner: "Rendered pieces".
  - `tools/render_rocks.py` (the rock kit's camera, sun, passes, rays, `JOINS` and `chain`) renders a kit
    for each dungeon, `dwall_<dungeon>_<id>`:
    - pieces: runs along x and y (2 and 4 tiles, 3 variants each), outer and inner corners, ends, an
      opening with a broken arch over it, and a stair down and up (T70's stepped diamonds, Parking lot);
    - ~2.3 m tall (110 px);
    - a leaning, chipped, broken lip, with roots and rubble over it and fallen stone and scree at the
      foot (`end_heaps`, `drape`);
    - damp, moss and mineral streaks to ~0.8 m, and a blurred contact shadow;
    - the stone: the Warrens warm sandstone and ash, the Hollow Deep cold green-black wet stone (Poly Haven
      scans at real size; T107's `rock_wall_08` a candidate);
    - above the lip, the rock's broken top fades to the black beyond, as Mir's dungeons draw it.
  - Draft: a run, a corner and an end of each kit at 8 samples, placed in a test floor beside today's
    walls and shot from the game camera at 1920×1080: `tools/mockups/t134_draft.png`. The art check,
    Weatherby, then the owner.
  - Full set: estimated from the table (rock faces ~40–80 s a render); to Kaggle if over 20 minutes.
  - Files: `tools/render_rocks.py`, `tiles/warrens/dwall_*`, `tiles/hollow/dwall_*` (new folder),
    `data/props.gd`, `tools/style_ledger.json`, `tiles/CREDITS.md`, `tools/mockups/t134_*.png`.

- [x] **T135 The walls laid** — model: Sonnet (budget 50) — `sketch`
  - **Done 2026-12-15**: `tools/gen_dungeon.py` `lay_walls` lays every face the camera sees, floors and chambers; see the Log row.
  - `tools/gen_dungeon.py` writes each floor's `"rocks"` table, as `tools/town.py` `stamp()` does Saltmere's:
    - every wall edge facing a walkable tile gets a piece, chained by T134's `chain`;
    - variants picked by tile seed, never one next to itself;
    - the cells under a piece solid.
  - `world.gd` `place_rocks` lays them as in Saltmere. The code-drawn `#` blocks go from the dungeon floors
    and the chambers: the void beyond stays black. `wall.gdshader`'s atlas stays for any map still using blocks.
  - Draw calls: one dungeon's pieces in one atlas or a few textures; within 400 at the busiest spot.
  - Fire on the glow layer is drawn over a near wall's top (T118's Parking lot line): check it against the
    tall pieces, and fix it if it shows.
  - Shots: each dungeon's first and last floor at 1920×1080: Weatherby once on the in-game sheet, then
    the owner.
  - Test:
    - `floors.gd`: every edge has a piece, no walkable tile lies under a piece, a way still runs from `<` to `>`;
    - a hero behind a wall gets the see-through window (as `rocks.gd` checks behind `crag_f`);
    - `perf_render.gd` within budget; all tests pass.
  - Files: `tools/gen_dungeon.py`, `data/dungeons.gd`, `data/maps.gd` (the chambers), `world.gd`,
    `tools/tests/floors.gd`, `CLAUDE.md`.

- [x] **T141 Cleave's power move: two strikes in a blink** — model: Sonnet (budget 35) — `sketch`
  - Owner, 2026-12-15: "Sellsword's lightning cleave, on power move instead of increased damage, two
    strikes in a fraction of a second with a higher crit rate. No need for a double swing animation."
    Placed after T135 at the owner's word. A skills card, so Gate 15's rule holds: the change goes into
    `SKILLS.md` and `tools/balance.py` first, and the Log row carries `balance.py`'s verdicts.
  - Read as: "lightning" means the speed. The change is Cleave's power move in both its forms, Cleave
    and Reaper (Reaper's thunder strike keeps its look).
  - Today: Fury's fifth stack makes the marked ability's cast a doubled one (`abilities.power_factor`
    2.0, and `stones.on_hit` doubles its riders by `Stones.Data.POWER`). Only Cleave changes. The
    other Sellsword power moves (Rush, Iron Skin, Sunder) and the other classes' stay doubled.
  - The power move (`main.gd` `use_ability`, a branch for an empowered Cleave):
    - no doubled damage. Two strikes 0.15 s apart (`gap`), each at the cast's own damage (its rank,
      Keen Edge, Reaper's 140%), with no Fury factor;
    - each strike has +30% crit chance (`crit`), rolled per foe and per strike, and a crit doubles as
      today. `hero_roll` takes the extra chance as an argument. The Sellsword's crit is 0 otherwise;
    - the second strike falls on the foes the first struck that still live, none new;
    - each strike has its own floater (a crit's pops orange with "!", as today), carries its stones'
      riders once (not doubled: two rides stand for today's double) and bleeds once with Deep Cut;
    - it is one cast: mana, cooldown, training points, the Fury stacks spent and the "Fury!" banner
      count once;
    - the second strike waits in a pending entry ticked in `_process` (as `smoulders` are), dropped if
      the hero dies or the map changes;
    - the numbers go in Cleave's row in `data/skills.gd` (`"power": {"strikes": 2, "gap": 0.15,
      "crit": 0.30}`), and its text says what the power move does.
  - No second swing (owner): the hero plays `Attack` once, and `fx.cleave` (with Reaper, `thunder`)
    plays once in Fury's crimson, as today. The only new marks are the second strike's hits: `fx.cleave`'s
    per-foe flash, sparks and grit again at +0.15 s in crimson (a small `fx.gd` function, no new art).
  - Weighed before writing this card (`balance.py` on a copy; the Reaper is the only build that marks
    Cleave): two strikes at 100% with +30% crit (2.6x expected, against today's 2.0x):
    - Reaper boss 69.7 → 67.2 s, pack 10.4 s unchanged, power 1.13 → 1.14;
    - all nine builds stay `fair`; at +50% crit the Reaper goes OUT (1.15).
    `tools/balance.py` `cast` takes the same rule.
  - `SKILLS.md`:
    - section 5: kill power's sentence (Cleave's exception) and the Sellsword's Cleave row;
    - section 6: the kill power rule (Cleave's power move carries each stone once a strike);
    - section 9's table (`--md`).
    `data/stones.gd`'s `POWER` comment says the same.
  - Test:
    - `power.gd`: an empowered Cleave hits each foe twice about 0.15 s apart (neither hit doubled) and
      spends the stacks. Over 400 rolls under `seed(1)`, the power strike's crits fall within 25–35%.
      Its "about double" check moves to Sunder, which is still doubled;
    - `fx.gd`: a "Cleave, power move" case beside "Reaper, power move"; both power moves' second hit
      marks wear the power colour;
    - `stones.gd`'s "kill power doubles a rider" still passes (the Strike), and `builds.gd` passes the
      Reaper;
    - all tests pass.
  - Images: `fx.gd`'s Cleave and Reaper power moves at the second strike's moment
    (`FX_ONLY=Cleave,Reaper`), viewed once.
  - Files: `main.gd` (`use_ability`'s branch, `hero_roll`, the pending strike in `_process`), `fx.gd`,
    `data/skills.gd`, `data/stones.gd` (the comment), `tools/balance.py`, `SKILLS.md`,
    `tools/tests/power.gd`, `tools/tests/fx.gd`, `CLAUDE.md` (the Skills line).

- [x] **T107b The dungeons' pieces, finished** — STOPPED 2026-12-15 at its budget, carried on as T107c (draft 3 in the
  game at 8 samples; Weatherby PASS; the owner sent back the cave's setting and the dead ends' heaps: see the Log) — model: top model (budget 50) — `final`, an art card
  - T107's draft 1 (`tools/mockups/t107_draft.png`; its code on `main` since Gate 14):
    - the cave mouth `tall_cave` at both mouths;
    - the bones, ash and crack decals;
    - the crags' `rock_side` and `rock_top`.
    T107's `wall_side` and `wall_top` are dropped, since T134–T135 replace the walls.
  - Draft 1 goes to Weatherby, then the owner. T107's own look found three faults to fix in a draft 2 if he
    sends it back: the arch's bare sheet is smooth beside the scans, the bones are small and faint, the crack
    is thin. Then the full set renders here (~4 minutes). After it: `gen_world.py`, `run_all.sh`, the ledger,
    CLAUDE.md.
  - Reading: grep for `CLIFFS["cave"]` in `render_rocks.py`, `bones_decal`/`ash_decal`/`crack_decal` in
    `render_props3d.py` and `crag_faces` in `fetch_textures.py`. Read only those, never the scripts whole:
    T107 spent its budget reading them.
  - Files: T107's list without `tiles/warrens/wall_*`.

- [x] **T107c The dungeons' pieces, set in** — STOPPED 2026-12-15 at its budget, carried on as T107d (draft 1 in the game at
  8 samples, `tools/mockups/t107c_draft.png`: the hill at both mouths, the Warrens' dead ends closed by bones; see the Log) — model: top model (budget 60) — `final`, an art card
  - Why: T107b's draft 3 (`tools/mockups/t107b_draft.png`, Weatherby PASS, in the game at 8 samples). The owner
    passed the door and the single heaps, and sent back two settings:
    - the cave (owner: "The cave door itself looks great but the piece is out in the open and looks unnatural"):
      `tall_cave` stands alone among the crag blocks, both ends sloping to the open ground;
    - the heaps (owner: "need to tessellate so they dont look printed. One works as a stand alone but for any area
      larger than 1 tile it needs to be cohesive"; "If they block off the end of a run they need to be like a version
      of the wall not a floor tile"). T107b laid four rows of one-tile props in each dead end; they are out again
      (`gen_dungeon.py` keeps the dead ends in `Floor.stubs`).
  - The cave set into a hillside: `render_rocks.py` `CLIFFS["cave"]` with joined ends (`free` False), chained by
    `chain` with the tall land set either side (`tall_run_x4`, `tall_end_l`/`tall_end_r`), so the mouth is a door in a
    long face; `gen_world.py` `MOUTHS` lays the chain and the raised land behind it (the map's own ground up-screen of
    the face, crags past its ends), in place of the `^` blocks round both mouths. Keep the door as drafted.
  - The dead ends closed by bones: the wall kit gets `bones_x2`/`bones_y2` for each dungeon (`render_rocks.py`
    `DWALL`: the run piece with a heap of bones piled against it, about 2 m at the wall, spilling about 2 tiles onto the
    floor, one render, never props side by side; `render_props3d.py` `bone_heap`'s bones, dirty as draft 3's).
    `gen_dungeon.py` `lay_walls` puts one on the end face of every dead end the camera sees (one that runs up-screen);
    the tiles its heap covers are floor that can't be walked (a `"impassable_ground"` char). Dead ends that run
    down-screen end in the black void: no heap.
  - Draft: both mouths in Saltmere and two dead ends on a floor, 1920×1080, `tools/mockups/t107c_draft.png`; the art
    check, Weatherby, then the owner.
  - Then the full set here at 32 samples (~10 min: the cave, the bone wall pieces, `bones`, `ash`, `crack`,
    `bonepile`; `fetch_textures.py` `crag_faces` is already final), `gen_world.py`, `gen_dungeon.py`, `run_all.sh`,
    the ledger (draft 3's Weatherby PASS for the decals, the crack, the crag faces and the single heaps), CLAUDE.md.
  - Files: `tools/render_rocks.py`, `tools/render_props3d.py`, `tools/gen_world.py`, `tools/gen_dungeon.py`,
    `data/world_saltmere.gd`, `data/dungeons.gd`, `data/props.gd`, `tiles/saltmere/`, `tiles/warrens/`,
    `tools/tests/floors.gd`, `tools/style_ledger.json`, `tools/mockups/t107c_*.png`, `CLAUDE.md`.

- [x] **T107d The dungeons' pieces, rendered** — DONE 2026-12-15, `tall_cave` HELD for the gate (the owner's third send-back; see the Log) — model: top model (budget 45) — `final`, an art card
  - Why: T107c stopped at its budget with draft 1 (`tools/mockups/t107c_draft.png`) in the game at 8 samples:
    - the cave a door in a long face: `gen_world.py` `MOUTHS` chains `tall_end_l`, `tall_run_x4` (the Warrens only: the
      Hollow Deep's is by the map's west edge), `tall_cave` (`render_rocks.py`: both ends joined now), `tall_run_x4`,
      `tall_corner_out`, `tall_run_y4`, `tall_end_r`; the hill's top behind the faces is the map's own ground, not walkable
      (`'` heath, `}` frost grass: `data/maps.gd` `"impassable_ground"`), no `^` within `HILL_CLEAR` (5) rows of the face;
      crags (`CRAGS`) past both free ends; the Warrens' top backed by a band of `^` blocks; the road to the burnt mill goes
      round the hill's east face;
    - dead ends: `render_rocks.py` `bones_x2`/`bones_y2` (the run with a heap, `bone_wall`: `BONE_H` 1.7 m at the wall,
      `BONE_OUT` 2.1 m onto the floor; `render_props3d.py` `bone_heap`'s `shape`), `gen_dungeon.py` `bone_ends` (every
      up-screen dead end whose end face is still 2 wide; the 2x2 tiles under the heap `=`, impassable) and `lay_walls`
      (`ends`: the bones piece first, no corner on its tiles). Only the Warrens' two pieces are rendered: the Hollow
      Deep's floors get heaps once theirs are (`make` asks `kit`).
  - Weatherby on draft 1: REVISE, four fixes, made in draft 2 (8 samples, `tools/mockups/t107d_draft.png`), which then
    goes to the owner whatever his second verdict ("Style"):
    1. (rule 5) the heap a smooth ramp with straight edges and base, "a wedge with twigs on it": irregular lumps, a
       collapsed side, bones spilling loose over its foot (`bone_wall`'s `hgt`);
    2. (rules 5, 3) the wall over the heap a bare slab with a flat lid: the kit's ragged, stepped crown, damp and streaks
       (`build_cliff` breaks the top only `0.6` tiles from a join, so a run of 2 keeps none: let a bones piece break it);
    3. (rule 2) one fine stick texture, "straw or brushwood", no skull or long bone to be made out at 1:1: fewer and
       larger femurs, skulls and ribs, dirt and darker weathered bones;
    4. (rule 5) `tall_cave`'s left edge a straight vertical cut, the face a flat panel where it meets the hill: a lean, a
       broken edge, scree at the foot.
  - The owner's answer on draft 2; a "no" is one more draft round (a send-back of the same piece counts toward the stop
    rule's two).
  - Then the full set here at 32 samples (~10 min): `tall_cave`; `dwall_warrens_bones_x2/y2`, `dwall_hollow_bones_x2/y2`;
    `render_props3d.py` `bones`, `ash`, `crack`, `bonepile` (`fetch_textures.py` `crag_faces` is final); then
    `gen_world.py`, `gen_dungeon.py`, `run_all.sh`.
  - Test, `floors.gd`: every `=` tile solid, each beside a bones piece.
  - The ledger (T107b's draft 3 Weatherby PASS for the decals, the crack, the crag faces and the single heaps; this
    card's for the cave and the bones pieces), CLAUDE.md.
  - Files: T107c's list and `data/maps.gd` (Saltmere's legend).

- [x] **T136 Each floor its own look, and its clutter** — model: top model (budget 85) — `final`, an art card
  - Owner: "Clutter and set pieces", "Each floor its own look".
  - Each floor has a look of its own (a theme or a floor's `"look"` in `data/maps.gd`): its floor photos
    (`fetch_textures.py`, Poly Haven at real size), its light (ambient, torches, glows), its colour grade
    and its wall kit's tint. So the seven floors read apart:

    | Floor | Look |
    |---|---|
    | the Upper Runs | dry sandy earth and roots |
    | the Deep Runs | packed ash, ember vents |
    | the Cinder Galleries | scorched black rock, glowing seams |
    | the Barrow Passage | packed earth and grave slabs |
    | the Ossuary | dust and bone-lined niches |
    | the Drowned Crypts | wet flags and black water |
    | the Sunken Nave | salt-crusted flags and standing water |

    The Crypts' pools stop being plain `water` in the Warrens' theme (T71's Parking lot line).
  - Clutter rendered by `render_props3d.py` (photographed materials, a soft light from above as the torches
    give) and placed by `gen_dungeon.py` by room kind:
    - a den: bones, gnawed things, a nest;
    - a run: rubble, roots, fallen stone, a collapsed arch across it;
    - a crypt: coffins, urns, a broken bier;
    - water's edge: weed and salt crust.
    Webs go in corners, and T107b's decals among the rest. Solid props block; ground clutter doesn't.
  - Draft: rooms on two floors with their clutter, at 1920×1080: `tools/mockups/t136_draft.png`. The art
    check, Weatherby, then the owner.
  - Files: `tools/render_props3d.py`, `tools/fetch_textures.py`, `tiles/warrens/`, `tiles/hollow/`,
    `data/maps.gd`, `data/dungeons.gd`, `tools/gen_dungeon.py`, `data/props.gd`, `tools/style_ledger.json`,
    `tiles/CREDITS.md`, `tools/mockups/t136_*.png`, `CLAUDE.md`.

- [x] **T137 Landmark rooms** — model: top model (budget 60) — `final` (the Surveyor; Weatherby for new pieces)
  - Owner: "Landmark rooms".
  - Hand-made rooms stamped into the generated floors (`gen_dungeon.py` `LANDMARKS`: rows placed on a floor's
    path or a side branch, the floor generated round them), at least two in each dungeon, each with a
    purpose. Rec.:
    - the Warrens: the foxes' hearth (a den round a pit of old bones, a pack and an elite); a collapsed
      gallery crossed on fallen beams;
    - the Hollow Deep: a barrow shrine (a stone bier under a carved lintel, a chest); a bone hall (niches
      floor to roof); a flooded vault crossed on a causeway of coffins.
  - Built from T134's kit and T136's props, with a one-off rendered where a room needs one (the bier, the
    lintel). Each holds something: a chest (a loot roll one tier up), an elite, or a line of lore (STORY.md's
    voice).
  - Draft: the rooms from the game camera at 1920×1080 (`tools/mockups/t137_draft.png`). The Surveyor,
    Weatherby for new pieces, then the owner.
  - Test: `floors.gd`: each landmark placed and reachable; all tests pass.
  - Files: `tools/gen_dungeon.py`, `data/dungeons.gd`, `tools/render_props3d.py` (one-offs), `data/props.gd`,
    `data/items.gd` (the chests' rolls), `tools/tests/floors.gd`, `tools/mockups/t137_*.png`.

- [x] **T138 The dungeons' own monsters** — model: top model (budget 80) — `final`, an art card (character
  sets render here, ~10 min a set)
  - Owner: "Their own monsters". From Later's sources, checked at Gate 11 (CDmir's on OpenGameArt: CC0,
    rigged, animated, their textures packed; T57's `animal` stage takes them):
    - "Evil Giant Rat" (`rat_2.blend`): the Deep Runs and the Cinder Galleries;
    - "Undead Squirrel" (`undeadsquirrell.zip`): the Ossuary;
    - "Swamp Limule" (`limule-final.blend`) and "Mudeater" (`mudeater.blend`, a hunched man): the Drowned
      Crypts and the Sunken Nave.
    "Forest Monster" waits for the province. Each kind gets an original name, nothing of Mir's.
  - Each kind:
    - in `data/monster_types.gd`, with HP, damage, step and tell scaled by depth;
    - rendered (`render_chars.py` `animal`) and packed (`pack_sprites.py`);
    - on its floors' spawn lists and gauntlets, with today's sounds reused.
    The first floors keep today's kinds. The last floor of each dungeon has its toughest kind.
  - Memory: within T132's budget; only an area's kinds load.
  - Draft: the four beside the hero at real size, a frame in each of four directions, from the game camera.
    The art check, Weatherby, then the owner.
  - Test: `floors.gd` (each floor's kinds), `dungeon2.gd`, `perf_render.gd` within budget; all tests pass.
  - Files: `tools/render_chars.py`, `tools/pack_sprites.py`, `sprites/`, `data/sprites.gd`,
    `data/monster_types.gd`, `tools/gen_dungeon.py`, `data/dungeons.gd`, `sprites/CREDITS.md` (or where
    T57's animals are credited), `CLAUDE.md`.

- [ ] **T142 Cleave's power move: the second strike half a second later** — model: Sonnet (budget 20) — `sketch`
  - Owner, 2026-12-15: "A card is needed for the sellsword, the double lightning animation is too fast,
    make it half a second." The owner named no place; it goes before Gate 16, so the gate's play sees it.
    A skills card, so Gate 15's rule holds: `SKILLS.md` and `tools/balance.py` first, and the Log row
    carries `balance.py`'s verdicts.
  - Read as: T141's power move (Cleave and Reaper: the crimson swing or Reaper's lightning, then the second
    strike's crimson marks) puts its two strikes 0.15 s apart, too fast to read. The gap becomes 0.5 s.
    Nothing else changes: two strikes, +30% crit each, no second swing, `fx.strike_again`'s marks as
    today, one cast for mana, cooldown, training and Fury.
  - Today: `data/skills.gd` Cleave's `"power": {"strikes": 2, "gap": 0.15, "crit": 0.30}`; `main.gd`
    `tick_strikes` lands the second strike `gap` after the cast (it reads the number, so no code changes
    there); `fx.strike_again` draws its marks half a swing later (0.08 s, Reaper's 0.15 s).
  - The change:
    - `"gap": 0.5` in Cleave's row; its text "strikes twice in a blink" becomes "strikes twice, half a
      second apart", and its comment;
    - the second strike still falls on the foes the first struck that still live, wherever they step in
      that half second (today's rule: a foe that dies in it is skipped);
    - the hero's death or a map change in the half second still drops it (today's rule).
  - Balance: `tools/balance.py` Cleave's `gap` 0.15 → 0.5. The model lands both strikes at once (it never
    reads the gap), so its verdicts should stay T141's (Reaper 1.14, all nine `fair`); run it and put them
    in the Log row.
  - Words: `SKILLS.md`'s "0.15 s" for Cleave's power move (section 5's kill power sentence and Cleave's
    row: "strikes twice in 0.15 s"); `fx.gd` `strike_again`'s comment; `CLAUDE.md`'s Skills line
    (`"gap": 0.15`).
  - Test:
    - `power.gd`: the second strike falls about 0.5 s after the cast (0.45–0.6 s), its "never fell" wait
      1.0 → 1.5 s; `strikes()` ticks `tick_strikes(0.6)` (today 0.2) to stand in for the gap; its comments;
    - `fx.gd` unchanged (it counts the second marks when the next case starts, 2.6 s on);
    - all tests pass.
  - Images: `FX_ONLY=Cleave,Reaper FX_MOMENTS=0.3,0.7` (0.3 s: the first strike done, the second not yet;
    0.7 s: the second strike's marks on both), viewed once.
  - Files: `data/skills.gd`, `tools/balance.py`, `SKILLS.md`, `fx.gd` (the comment), `tools/tests/power.gd`,
    `CLAUDE.md`.

- [ ] **GATE 16** — the owner plays both dungeons to the base from a new save (the Dev menu to skip
  ahead). Play notes:
  - the floors' size and the wide runs;
  - the walls, each floor's look and its landmarks;
  - the new monsters;
  - is it still kiting past packs to the way down;
  - the elite packs standing outside both mouths in Saltmere (T107's shots): is coming back up a death trap;
  - any stutter at sector borders on the phone;
  - leech at T139's 3% cap: enough now? The Captain's pool in a gauntlet;
  - Cleave's power move with T142's half second between its strikes: readable now?
  - how long from a new save to both bosses dead and both chains done (this sets v0.1's length).

### The Saltbinder's charm and the pool (owner request, 2026-12-15)

- [ ] **T152 Salt Charm's power move flung round in a spin; the pool's landing ends the walk** — model: Sonnet
  (budget 40) — `sketch` — may run beside the main line, never at the same time as another card that changes
  `crew.gd`, `data/skills.gd`, `SKILLS.md` or `tools/tests/classes.gd` (T148 on PR #239 changes all four)
  - Owner, 2026-12-15: "I want a card that changes salt binders salt attack. The power move does double damage
    and sends salt out to any mob within 10 tiles. Will need a spinning cast animation for the attack. Will fit
    well with the rune circle." And: "When swapping places with the captain if the hero was running towards a
    tile they will attempt to run to the same tile once teleported. Movement needs to be re-selected after
    rising from the pool."
  - Numbered T152 because PR #239 (the Gate 16 review) uses T142–T151 and PR #238 uses T142. A skills card, so
    Gate 15's rule applies: the change goes into `SKILLS.md` and `tools/balance.py` first, and the Log row
    carries `balance.py`'s verdicts.
  - **Today.** Tithe's fifth stack makes the marked Salt Charm a doubled charm at one foe (with Salt Shards, also
    the three beside it at 60%), and its stones' riders are doubled (`Stones.Data.POWER`).
  - **The power move** (`main.gd` `use_ability`; the number goes in Salt Charm's row in `data/skills.gd`,
    `"power": {"reach": 10, "spin": true}`):
    - it is still doubled: kill power's factor 2, and the riders doubled by `Stones.Data.POWER`. T141's branch
      now checks `pw.has("strikes")`, not `not pw.is_empty()`, so the charm keeps both;
    - it needs a foe within the charm's 6 tiles to cast, as today. Then it strikes that target and every other
      live foe within 10 tiles of the hero (Chebyshev, `abilities._dist`, as the charm measures), each at the
      charm's full number, doubled. `abilities.use` runs before `empowered` is known, so `use_ability` adds the
      extra foes once it knows;
    - each foe is struck once. With Salt Shards, the 60% burst is not added on top, since every foe is already
      struck;
    - no line of sight, as with Flashfire: salt reaches through a wall and wakes what is behind it (the owner's
      "any mob within 10 tiles");
    - each strike is a full hit: its floater, its stones' riders (doubled), Marsh Rot's rot, and Bitter Mark's
      20% on the marked foe. Creeping Blight works as today;
    - it is one cast: mana, cooldown, training points, the stacks spent and the "Tithe!" banner count once;
    - the charm's text says what the power move does.
  - **The spin** (owner: "a spinning cast animation ... will fit well with the rune circle"):
    - the hero turns once on the spot, clockwise, through his eight directions. Each of the Cast clip's 7 frames
      shows in the next direction, starting 45° on from the target, so he faces the target again as the clip
      ends (7 frames at `CAST_FPS` 14, about 0.5 s). This is how 8-direction pre-rendered games spun a figure.
      It needs no render, and the weapon overlay follows, since it plays the same frame and direction.
      `hero_cast` starts it from the row's `"spin"`, and `update_hero` steps `facing` while the clip plays;
    - the rune circle: the Tithe ring under him (`spell_bolt`'s ring at 92 px, every rune lit, in Tithe's power
      colour) turns once with him over the clip (`rune_ring`'s `spin`), then holds and fades as today;
    - the salt: as his hand sweeps past each struck foe's direction, a charm crystal (`fx_charm`, thrown as `leap`
      throws it) flies from his hand to that foe and bursts (`impact`: the target full size, the rest at 0.6). At
      the spin's end a spray of salt grains is thrown out round him (`spray` or `grit`, today's strips). The light
      parts wear Tithe's power colour (`addm()`); the shards stay physical, as today. No new art;
    - if the stepped turn reads as stepping at the gate, a rendered `Spin` clip could ride with T150c's
      re-render of the Saltbinder's sets (the gate decides; not this card).
  - **Weighed before writing this card** (`balance.py` on a copy, each foe once, doubled):
    - the model's pack (six foes) never sees it. Tithe fills on the fifth kill, which leaves one foe, so every
      build's numbers stay the same (the Blight: boss 50.1 s, pack 10.4 s, power 1.06; all nine `fair`);
    - with five stacks carried into the pack (as `POWER_HOLD` lets a hero walk from one pack to the next), the
      Blight's pack goes 8.1 → 3.5 s. In that same weighing the Reaper's is 3.8 s and the Pyre's 0.6 s, since
      their power moves already strike the whole pack, so the charm is in step with them;
    - with only the target doubled and the rest at 100%, it would be 5.6 s.
    `tools/balance.py` `cast` takes the rule.
  - **`SKILLS.md`:**
    - section 5: kill power's sentence (Salt Charm's power move joins Cleave's as an exception) and the
      Saltbinder's Salt Charm row;
    - section 9: the table (`--md`, unchanged), plus one sentence in "What the model does not see": the
      model's pack only ever sees a power move on its last foe, with the carried-stacks weighing above.
  - **The pool's landing ends the walk** (owner, above). After `crew.jump()` the hero stands on the pool's tile
    until the next tap: no walk, strike or visit carries over.
    - Two suspects, neither confirmed; the test finds which. First, `start_step`'s tween keeps writing
      `draw_grid` toward the step's end tile for the rest of `STEP_TIME` after `jump` sets it, so the hero and
      the camera are drawn back where he was. Second, `jump` clears `target` and `moving` but not
      `attack_target`, `trade_with`, `train_with`, `ferry_with`, `quest_with` or `chat_with`, so
      `decide_hero_action` sends him back to what he was heading for.
    - The fix: `main.gd` `halt_hero()` kills the step's tween (`start_step` keeps it in `step_tw`) and clears
      the target, every `*_with`, `attack_target` and `moving`. `crew.jump()` calls it.
    - Cinder Step's `step_to` and the drift salt set the same lines. This card leaves them; if the test shows
      them carrying a walk on too, that is one Parking lot line.
  - **Test:**
    - `power.gd`: an empowered Salt Charm with foes 2, 6, 9 and 11 tiles away strikes the first three once each
      for about double a normal charm's hit, and not the fourth. It spends the stacks once. A normal charm still
      strikes one foe. With Salt Shards, each foe within 10 is struck once;
    - `fx.gd`: the "Salt Charm, power move" case gets foes round the hero at 2–9 tiles. The hero's facing steps
      through the eight directions during the cast and ends on the target. There is a crystal for each foe, and
      the parts wear the power colour;
    - `classes.gd`, beside `_t139`: the hero walks to a tile 8 away and, in a second run, to strike a foe 6 away;
      a jump mid-step. After 1 s he stands on the pool's tile, with `draw_grid` and `target` on it and
      `attack_target` null. A tap afterwards walks him as usual;
    - `stones.gd`'s "kill power doubles a rider" still passes, `builds.gd` passes the Blight, and all tests
      pass.
  - **Images:** `fx.gd`'s Salt Charm power move mid-spin (`FX_ONLY=Salt Charm`), the crystals in flight to a
    pack, viewed once.
  - **Files:** `main.gd` (`use_ability`'s branch, `hero_cast` and `update_hero`'s spin, `start_step`'s tween,
    `halt_hero`), `fx.gd` (the turning ring, the crystals, the spray), `crew.gd` (`jump`), `data/skills.gd`,
    `tools/balance.py`, `SKILLS.md`, `tools/tests/power.gd`, `tools/tests/fx.gd`, `tools/tests/classes.gd`,
    `CLAUDE.md` (the Skills line, `crew.gd`'s line).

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
(T121–T127) first, so after Gate 15; Gate 14 (owner): the dungeons rebuilt
(T132–T138) first, so after Gate 16. What the map holds today (measured on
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

### The owner's four ideas (owner, 2026-12-10; placed at Gate 14)

Owner (2026-12-10): "Three cards to be further discussed and placed in
order to be decided" (four came). At Gate 14:
- The owner brought all four into v0.1 and took every recommended answer
  ("Decided" on each card).
- They were renumbered T128–T131: two sessions had both used T121–T124,
  and the skills cards keep those numbers.
- They come after the river valley and the mill, in this order:
  1. **T128**: small, stands alone, no new art.
  2. **T131**: the Bones' arms, so a turned Bones keeps its blade.
  3. **T130**: needs T123's Binding tree, the real gauntlets (T72–T73,
     T133) and T131.
  4. **T129**: last, since it reopens the town's edge and the province
     after the valley.

- [ ] **T128 The town seen from inside** — model: Sonnet (budget 45) — `final`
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
  - Decided (Gate 14, the owner took the recommended answers): dimmed to 0.4, then by eye; the building's own walls hidden in the still; the lighthouse's light room black.

- [ ] **T131 Bones with their own arms** — model: top model (budget 70) — `final`, an art card ("Art cards"; character sets render here, ~10 min a set)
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
  - Decided (Gate 14, the owner took the recommended answers): the three arms (no fourth); the sailors too; one name a kind, the arms say the rest; the draft's slow greatsword swing first.

- [ ] **T130 Press Gang: the crew turn the dead** (working name) — model: Sonnet (budget 50) — `sketch` (the monsters' own sprites, tinted: no new art) — after the skills (T123's Binding tree) and T131
  - Owner: "Drowned captain's skeletons with a talent point can turn
    anything (except elites) to their side at the mob's death. Mobs become
    zombie versions. Slower and with a sliver of life. This needs to be
    calibrated so that in a gauntlet it can clear the room like a wave
    without burning through an entire floor of a dungeon. Health bar
    changes colour to show new undead lifebar."
  - The talent: `press_gang` (max 1, needs the Captain) in SKILLS.md's
    Binding tree as T123 builds it (four rows, a fork in row 2). Rec.: row
    4 becomes a fork, Grasping Deep or Press Gang (a departure from
    SKILLS.md's one fork a tree, made in SKILLS.md first), and
    `tools/balance.py` weighs it in the Drowned Lord build before any code,
    so the nine builds stay fair.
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
  - Decided (Gate 14, the owner took the recommended answers): the turned's own kills turn too (the wave; the cap and the leash bound it); they last 12 s; the bar sea-green; the name Press Gang.

- [ ] **T129 The trade road, its patrols and the barracks** — three cards when it starts (T129a, T129b, T129c)
  - Owner: "Some kind of trade route, not too busy, going from the fishing
    village towards an exit on the map. Guards patrol infrequently. A
    barracks at the edge of the town that heroes can't enter without
    permission. Barracks to be in its own fenced-off area abutting the
    town."
  - The fence: Gate 14 moved it into v0.1 (owner), though it adds a
    building kind, a compound beside a town that passed at Gate 13d, and
    people walking the province.
  - **T129a The road and who walks it** — Sonnet (budget 45) — `sketch`:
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
  - **T129b The barracks and its yard** — top model (budget 80) —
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
  - **T129c Leave to enter** — Sonnet (budget 45) — `sketch`:
    - Until the hero has leave, the yard's gate refuses him: its tile is
      blocked for him only, and the sentry says "No one passes without the
      Captain's leave."
    - Leave comes with (rec.) the end of the Warrens' quest chain.
    - Inside stands the guard's captain, a new NPC in the sentry's set;
      what he offers is an open point.
  - Decided (Gate 14, the owner took the recommended answers): in v0.1 (the owner, against the rec.: all three cards); the way out the Rockfall pass; the barracks outside the north-east gate; leave is for the guard captain's bounties on the road's monsters, so T129c brings in Later's "bring me N" quests for them (its budget 45); traders every 4 min, patrols every 6, then by eye.

- [ ] **GATE 17**: the owner plays the river valley and the mill
  (T115–T116), then the four ideas: a room's view of the town (T128), the
  Bones' arms (T131), Press Gang in a gauntlet (T130), and the trade road,
  its patrols and the barracks (T129). Play notes:
  - is the mill about 30 s up the valley;
  - does the dimmed town round a room help or distract;
  - do the three arms fight differently;
  - does Press Gang clear a gauntlet without clearing a floor;
  - is the road busy enough, and is leave to enter worth having.

### Later (decided at a gate, not before)

**Inside v0.1** (ordered at gates; most of it is the slice's art):

- Art after Milestone 13 (owner, Gate 9: the next step for the
  "primitive" feel): richer stalls (the effects and the ability icons
  are rendered: T117–T120, passed at Gate 14). Art cards may be `final`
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
  outcrops (the dungeon mouths are T107b's, the dungeons' walls T134–T135,
  Gate 14); cards once T108's pieces pass (Gate 13b: "needs more work for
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
- If the phone stutters at sector borders (Gate 16, on the bigger floors;
  none reported at Gate 14): free at most one sector a frame, as builds are (on a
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
  clip facing the target; T117–T119 render every effect in Blender (passed
  at Gate 14); an effect at the hands as each spell leaves them after them.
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
  reports a best build (Gate 11: the classes are "distinct and fair";
  Gate 15: the nine builds "Fair, keep numbers").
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
- New-land monsters (the dungeons' own kinds are T138, Gate 14; it takes
  the rat, the squirrel, the limule and the mudeater): the province's
  hunting grounds use today's kinds. Sources checked at Gate 11, all CDmir's on OpenGameArt, CC0, rigged and animated with their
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

- T138 (the Quartermaster, run 532): the web build grew 115 → 132 MB with the eight sets in full colour (~18 MB of sheets); texture memory held at 72 MB, as a floor loads only the clips it plays. Giving other sets `"super": 2` grows it the same way.
- T138: Weatherby last saw draft 5 (REVISE, fixed in draft 6); the Chitter's rework and the Grubber's colour and spikes were the owner's rounds, never the art lead's: the eight sets are HELD in the ledger.
- T138: every other character set (the heroes, townsfolk, the fox, Bones, the Drowned) still renders at 1x and is cut to 256 colours; `"super": 2` gives a set the 2x render and full colour the next time it is rendered (the owner found draft 4 "dull and low resolution").
- T138: the Ashen Fox's and Barrow Bones' elites have no rare render (the gold tint only); the Brine Crawler's wet shell glints as a white dot at 1:1.
- T137: draft 2 (the Surveyor's points fixed) still shows the hearth's fire and the Fallen Gallery's collapse faintly at 1:1; the owner's eye at Gate 16.
- T137: chests look the same opened (no open sprite) and are not saved (they refill with the floor's `floor_respawn`, as its monsters do); the lintel, the fallen beams and the bone niches the card names would be one-off renders.
- T136 (owner, draft 2: "Yes, but drop coffins"): the crypts' coffins left out (art check flat 45-47%, Weatherby "boxy"); `render_props3d.py` `coffin` is kept for a rework, then `"K"` back in `gen_dungeon.py` `STRUCTS`/`CLUTTER`.
- T136: the salt crust is over the art check's flat limit (37% against 30%); webs in corners dropped (Weatherby: "a flat white fan of thin lines that reads as a drawing"); the Ossuary's bone-lined niches not done (they are wall pieces: with T137's bone hall).
- T136: `tools/gym_dwall.py` still reads `warrens/rockfoot_*`, so its Hollow half draws nothing since the Hollow's kit moved to `tiles/hollow/`.
- T136 (pre-existing): dark vertical bars in wall pieces round the hero's see-through window (visible in `t136_draft*.png`).
- T135 (Weatherby REVISE on `t135_walls.png`, for T136): the near (down-screen) side of a run is a straight cut to black with no lip, rubble or break; the torches are small and low on 2.3 m walls (`main.gd` Torch draws at `WALL_H * 0.55`) with no sconce or warm pool on the stone; the runs' rounded clumps recur evenly (the join stones); the Hollow's stone near-black against the void (lift its rim light).
- T135: T118's fire on the glow layer over a near wall's top is not checked against the 2.3 m pieces (no cast in the shots).
- T134 (Weatherby, PASS with notes): the Warrens' doors run a little warm (sat 0.28-0.33 against the Yes row's 0.22-0.28); at 1:1 the stair doors are small and dark, the flight barely legible; long runs read as even bands of rubble (a taller chunk now and then). For T136's look pass.
- T139b: the Quartermaster at run 499 WARNs on Saltmere's six areas (82–85 MB texture, ±0): already T132's.
- T132: CI measures at 1280×720; screen buffers are ~3.3 screens, so a 2400×1080 phone holds ~23 MB more than every CI number (town ~93 MB). A gate may want the Quartermaster at a phone's size.
- T132: Saltmere's 12 ground layers are 9 MB of RGBA8 made at run time; a pre-imported, VRAM-compressed `Texture2DArray` per map would hold them in ~2–3 MB (the wall and decal atlases likewise).
- T132: `builds.gd` flaked once (run 502): the Drowned Lord at level 15 ran to 400 s with the boss alive and 182% HP lost to it; green on a re-run and in run 501 with the same game code (the bot's fights are unseeded).
- T132: the town's NPC sheets (barkeep, townsfolk, sentry, farmer; ~1.5 MB) stay loaded in the dungeons though `tex_cache` is cleared: something still holds them.
- T107d: `tall_cave` is HELD (draft 6, ledger): the owner sent it back three times (draft 3's shards, the mesh inside the mouth at draft 4, draft 5's boulders blocking the way in); the arch's walls are the sheet pushed `CAVE_DEEP` back along the face's columns, so they stay ruled surfaces; a gate may want the cave's inside as its own modelled tunnel.
- T107d: `tiles/saltmere/cave_mouth.png` (`gen_props.py`'s hand-drawn mouth) is still REVISE in the ledger though `tall_cave` replaced it at both mouths: delete it if nothing loads it.
- T107d: the card's budget was 45 calls; it took ~110 (six drafts: Weatherby's two rounds, the owner's three send-backs of the cave).
- T139b: `SKILLS.md` section 7 still gives the Duellist's and Drowned Lord's leech as 1.5% and 0.7%; section 9's table (T139's numbers) has 2.3% and 1.1%.

Cleared at Gate 15. Its lines went to cards or were closed:
- **To cards:**
  - T124's stones taking a slot each: T140;
  - T127's `FAIL elite` flake: T139 watches for it;
  - T126's and T127's Quartermaster WARNs (Saltmere's areas at 81–85 MB): T132.
- **Closed:**
  - T121's Mark button: offered at Gate 15 and not picked;
  - T126's crust on the Bones and Cinder Step's shot: the effects pass;
  - T125's `builds.gd` against the model: the builds are fair (owner).

## Log

Older rows are in `PLAN_ARCHIVE.md`.

| Date | Task | Status | Tool calls | CI | Notes |
|---|---|---|---|---|---|
| 2026-12-15 | T138 The dungeons' own monsters | DONE | ~240 of 80 | Local (Godot 4.7.2): `floors.gd` PASS (each floor's kinds, every kind's set and rare set packed in 8 directions, the last floors' toughest), `dungeon2.gd` PASS, `t138_shots.gd` 1920×1080; `run_all.sh` all pass but `dev_menu` (its lineup lacked the five new types: added to `gym_lineup`, then PASS); worst 285 draw calls, 72 MB (the dungeons 25–28 MB); CI run 532 green (every test; the Quartermaster against T137: worst 285 draw calls, 72 MB, ~93 MB on a 2400×1080 phone, texture memory unchanged in every area, draw calls within ±7, logic 0.97 ms, Saltmere loads in 383 ms, web build 115 → 132 MB) | Top model, three times its budget: ten drafts, the last five the owner's own rounds. CDmir's CC0 models (OpenGameArt) through the `animal` stage, each with an original name: the **Ash Gnawer** (the rat; the Deep Runs, beside the Ashen Fox, which keeps the Foxes' Hearth's elite), the **Cinder Gnawer** (the rat at 1.2 in a rust tint; the Cinder Galleries' toughest, with Ash Gnawers), the **Marrow Chitter** (the undead squirrel; the Ossuary, with Barrow Bones), the **Brine Crawler** (the limule) and the **Silt Grubber** (the mudeater; the Crypts and the Nave, the Nave's toughest); HP, damage, step and tell by depth; today's sounds through a type's `"sound"` (`main.gd`); `gen_dungeon.py` changes only the kinds, so every floor's layout is unchanged; the limule's and the mudeater's deaths are made in code (`"fall"`). **Owner:** the target panel "Yes, render the draft"; draft 3 "One more round, then render"; draft 4 "The drafts look dull and low resolution, is this deliberate?", then "1, 2 and 3 please. Maybe a small amount of colour on each? Perhaps a rare/semi rare version of each slight larger with extra detail?": every set rendered at 2x and shrunk (`"super"`, `shrink`), its sheets in full colour (no longer cut to 256, which banded the shading), a little more colour and light, judged in the game's own light (`t138_shots.gd`), and a rare version of each that an elite of the kind draws (`"elite_set"`; spurs and crusts by `growths`; the gold tint softened, `ELITE["rare_tint"]` 0.5); draft 6 "Squirrel way to boring": the Chitter reworked (its tail drawn in to a bare whip, `thin`; rib tips through its flanks; wounds and mould; a cold glow in its eyes); draft 7 "More colour on salt grubbler" (ochre silt, olive weed, rust); draft 8 "Some spikes on the normal grubber, more on the rare grubber"; draft 9 "Mirror the spikes on front and back" (`both_ways`); draft 10 "Yes, render the full set". **Weatherby** REVISE on drafts 2, 3 and 5, each fixed in the next draft; draft 3's fixes never rendered (the spec edit failed inside a background chain and the render ran on with draft 2's specs: a CLAUDE.md gotcha now), so draft 4 was the first with them; nothing reviewed after draft 6; the ledger holds the eight sets HELD. Art check: all eight PASS. Full set: 8 sets x 4 clips x 8 directions at 16 samples, ~28 min here; ~18 MB of PNGs. Departures: the early drafts were composed from renders on floor photos, the in-game shots from draft 5; the models' shapes kept (the rat's long tail, the crawler's thin spike); the Cinder Gnawer is a fifth type on the rat set. |
| 2026-12-15 | T137 Landmark rooms | DONE | ~62 of 60 | Local (Godot 4.7.2): `floors.gd` PASS twice (every floor as before; each landmark reached from the start, its banner, its elite an elite, its chest opening once; two in the Warrens, three in the Hollow Deep); `t137_shots.gd` 1920×1080; CI run 529 green, all tests pass; the Quartermaster recorded at run 529 (worst 285 draw calls, 72 MB) | `tools/gen_dungeon.py` `LANDMARKS` stamps five hand-made rooms as side branches (one door facing down-screen, set in rock after the gauntlet, the passes after it leave them alone, rows turned over the diagonal where that fits): the Foxes' Hearth (the Deep Runs: a fire in a pit of heaped bones, nests, the elite beyond it and two small packs), the Fallen Gallery (the Cinder Galleries: fallen stone across its middle, a chest between ember vents), the Barrow Shrine (the Barrow Passage: the bier between slabs and urns, a chest), the Bone Hall (the Ossuary: four of the wall kit's bones pieces along its back wall, its elite at the far end), the Flooded Vault (the Drowned Crypts: a causeway of slabs over black water to a dais, a chest and an elite); each a line of lore in the banner (`landmarks.gd`, STORY.md's voice), fixed torches and lights (`"torch_at"`, `"lights"`, `"fires"`). Chests: `render_props3d.py` `coffer` (the CC0 treasure_chest lit from above, both tints; art check PASS, **Weatherby PASS**), `data/items.gd` `CHESTS` (magic gear always, rare at 15/30%, a stone a grade up). **The Surveyor** REVISE on draft 1 (the vault and gallery black, the shrine's dressing scattered, the hearth one clump, the hall's elite on the hero): all five fixed in draft 2, `tools/mockups/t137_draft.png` (the chest `t137_coffer.png`). Departures: no rendered lintel, beams or niches (T136's fallen stone and the kit's bones pieces stand in); the Upper Runs and the Sunken Nave have none; the Sunken Nave's `pools` 44 → 52, so it stays wetter than the Crypts with the vault's water (`dungeon2.gd`: 1149 against 1074; found by T141's session on the combined code). |
| 2026-12-15 | T141 Cleave's power move: two strikes in a blink | DONE | ~55 of 35 | Local (Godot 4.7.2): `power.gd` PASS, `fx.gd` PASS (`FX_ONLY=Cleave,Reaper`), `run_all.sh` all 32 pass (worst 288 draw calls, 71 MB); CI run 527 green | Larger model than the card's Sonnet; a side session run beside T137 at the owner's word (Gate 15's "Side by side" named none), so its card came in from PR #229 (merged into this branch, its conflict with `main`'s T107b tick resolved) and its record is this file. `data/skills.gd` Cleave's `"power": {"strikes": 2, "gap": 0.15, "crit": 0.30}`; `main.gd` `use_ability` strikes once at the cast's own damage (no Fury factor, stones once) with `hero_roll`'s new `more_crit`, and leaves the second in `strikes_due`, which `tick_strikes` (from `update_monsters`) lands 0.15 s later on the foes still alive (its own roll, floater, stones, Deep Cut), dropped on death and `load_map`; `fx.gd` `strike_again` the first hit's flash, sparks and grit again in crimson (no second swing). `balance.py` (`cast`, `hit`'s `more`): Reaper boss 69.7 → 67.2 s, pack 10.4, power 1.13 → 1.14; Anvil 1.00 → 0.99; all nine `fair`; SKILLS.md sections 5, 6 and 9's table. Tests: `power.gd` second strike at 0.167 s on the same foe, 113 of 400 power strikes crit (28%), none over a roll's top (no Fury doubling), Sunder's power move still about double (42 vs 15); `fx.gd` "Cleave, power move" beside "Reaper, power move", each foe struck gets the second marks in the power colour (3 of 3, 4 of 4), normal Cleave and Reaper none. One look: both power moves at 0.26 and 0.34 s. |
| 2026-12-15 | Owner request (planning): Cleave's power move as two quick strikes | DONE | ~25 | None (`.md` only) | Owner: "Sellsword's lightning cleave, on power move instead of increased damage, two strikes in a fraction of a second with a higher crit rate. No need for a double swing animation." New card T141, placed after T135 at the owner's word: Cleave's power move (Cleave and Reaper) is no longer doubled but two strikes 0.15 s apart at the cast's own damage with +30% crit each; stones ride each strike once; one cast for mana, cooldown, training and Fury; no second swing, only the second strike's hit marks. "Lightning" read as the speed. `python3 tools/balance.py` on a copy: Reaper boss 69.7 → 67.2 s, power 1.13 → 1.14; all nine `fair` (at +50% crit the Reaper goes OUT, 1.15). The 0.15 s gap and the 30% are this session's picks. `power.gd`'s "about double" check moves to Sunder. |
| 2026-12-15 | Owner request: a review of how the reviewers perform in their roles | DONE (a review; no code, no agent file changed) | ~20 | none run (`.md` only: no check) | Read from the Log rows (this file's and the archive's), `tools/style_ledger.json` and `tools/budget.json`. **Weatherby** (since T101): its REVISEs hold up: of the 11 drafts that reached the owner with its REVISE standing, the owner sent back 9 too, and its Gate 14 call on the walls ("a low garden brick wall") set T134–T135. Its PASSes are weaker: of the 18 PASSed drafts that reached the owner, 5 came back on look (T110 roofs draft 2 "too broken, too stripy and busy", T118 draft 2 "not a solid ring of fire", T107b draft 3 "printed", T107d drafts 3 and 4 "glitchy", "shows the mesh") and T113b's draft 8 was dropped for `fox.zip`. The misses are how a piece reads at a glance and overworked surfaces, never materials. Twice it pushed for more breakup and then passed the overdone result. It is stricter than the owner on the rock kit: 67 assets HELD over its REVISE (T108's 52, T109's 15). **The Surveyor:** 4 looks in 11 days (`gym_cove`, `gym_hills`, `gym_blend`, T133), all REVISE; T133's points became `floors.gd` `surveyor_rules`, the most lasting output of any reviewer. Under-used: no look at T71–T73's floors or at the cave mouth's setting (T107b–T107d), the layout point the owner caught ("out in the open and looks unnatural"); T133's session sent its REVISE to the owner unfixed, which cost a ~45-call follow-up. **The Quartermaster:** recorded at 28 cards; its WARN (80–85 MB) ran from T109 to T139b before T132 cut it to 72 MB. It measures at 1280×720, so Saltmere's 71–72 MB is ~93–95 MB on a 2400×1080 phone, a WARN it never shows; its timings move with the runner (T134: 1.33 ms, 510 ms with no code changed). |
| 2026-12-15 | Owner request: a target the owner approves before draft 1 ("Write it into the Art cards rules") | DONE (planning) | ~8 | none run (`.md` files only: no check) | Asked after the review above: "Would it be helpful for weatherby to have a well fleshed out reference sheet of concept art?" Answered: a per-piece target, not a book of painted concept art. PLAN.md "Art cards": before draft 1 an art card makes `tools/mockups/<card>_target.png` (each new piece at 1:1 beside the cottage with one line on what it must read as, from a grey shape render, the passed pieces it must match, the card's mock-up or the owner's photos; nothing painted, nothing from another game, a picture not ours, CC0 or the owner's own never committed) and asks the owner "Is this the target?" before any material; a "no" is not a draft round; every draft sheet shows it and the art lead judges against it; a re-render of a passed piece skips it. "Style" names the panel on the sheet. `.claude/agents/art-lead.md`: says what each piece reads as against its target line, a miss is a fix naming "Target", never judging the target itself. |
| 2026-12-15 | Owner request: the review's Parking lot fixes into the rules ("Write the other Parking lot fixes into the rules too") | DONE (planning, and `tools/budget.py`) | ~25 | `python3 tools/budget.py --run 522 --md` (CI run 522: Saltmere's areas 62–71 MB, ~83–92 MB on a phone, WARN); a synthetic report (a 1080p log +7 MB; logic past 2× GREW) | **Weatherby:** STYLE.md rule 5 gains "Nor overworked" (the owner's T110 and T107d words: no shards, facets, mesh, stripes, noise); `.claude/agents/art-lead.md` says in one line what every piece reads as at 1:1 (a miss is "Target"), checks the owner's quoted send-back point by point ("Owner"), judges a tiled patch for a printed look, and flags overwork, checking its own asks for more breakup are not overdone. PLAN.md "Art cards": every draft sheet shows each piece at 1:1, a 3×3 patch of anything that repeats, and on a redraft the owner's last send-back word for word. **The Surveyor:** PLAN.md "Places made for the camera" and "Reviewers": every draft that lays out a place or a dungeon floor or sets a piece in the world, whether its card names it or not; a REVISE fixed before the owner sees it. `.claude/agents/surveyor.md`: dungeon rules (the way on, packs, not symmetrical; `surveyor_rules` not re-measured) and a piece's (set in the land). **The Quartermaster:** `tools/budget.py` judges texture memory on a 2400×1080 phone too (the log's `screen buffers ~` line, else CI's 1280×720), a column "On a phone"; logic and Saltmere's load time GREW past 2× the last record (before, a time had no GREW at all and load no verdict); PLAN.md "Reviewers", CLAUDE.md. Parking lot: the four lines of the review are done, none left. |
| 2026-12-15 | T136 Each floor its own look, and its clutter | DONE | ~110 (two sessions' halves; over its 85: two draft rounds and a 32-sample set) | Local (Godot 4.7.2): `run_all.sh` 31 of 32 pass, `dungeon2` failed (the Crypts and the Nave lifted for Weatherby were no longer darker than the floor above, T73's rule): the Ossuary's ambient raised, the Crypts' and Nave's lowered a little, `dungeon2` PASS alone; floors 145-285 draw calls (the Upper Runs 285), 26-28 MB; `t136_shots.gd` PASS; CI run 525 green (PR #234); Quartermaster recorded at run 525: worst 288 draw calls, 72 MB | Top model. **Looks** (`gen_dungeon.py` `WARRENS_LOOK` .. `NAVE_LOOK`, written to each floor's def): floor photos from Poly Haven at real size (`fetch_textures.py --t136` `FLOOR_PHOTOS`: Upper Runs `dirt`, Deep Runs `dry_mud_field_001`, Cinder Galleries `rocks_ground_06`, Barrow Passage `forest_ground_05`, Ossuary `gravelly_sand` (`moon_footprints_02` had a trail of footprints), Crypts `stone_tiles_02`, Nave and the chamber `slab_tiles`), ambient, grade, torch colour, radius and height (66 px up the 2.3 m pieces: T135's Parking lot), glow kinds (the Cinder Galleries' `seam`s, red-orange), wall-kit tint (`"rock_tint"`, the pieces' `self_modulate`; the Hollow's stone lifted, T135's note). The Hollow Deep has its own theme `tiles/hollow/` (its wall kit moved, the bones decals and heaps copied; `tiles/hollow/water.png` black, so the Crypts' pools are not the Warrens' water: T71's Parking lot line). **Clutter** (`render_props3d.py`, lit from above, solid pieces bake their shadow; `gen_dungeon.py` `Floor.clutter`, own rng so the floors are unchanged): roots and rubble along runs, fallen stone and fallen arches, nests and bones in dens, grave slabs, urns and broken biers in rooms, weed and salt crust at the water's edge; solids off the way, 6 apart, never closing a path. Draft 1 (`tools/mockups/t136_draft.png`): Weatherby REVISE: coffins boxy, slabs and bier bare, salt bright white blobs, the web a drawing, the Crypts and Nave near black, the ash and cinder floors a repeating grid; draft 2 (`t136_draft2.png`) fixed each (web dropped; 3 m photos at span 2.86) and went to the owner without a second verdict. Art check: coffins OUT flat 45-47% after two fixes, salt OUT 37%, the rest PASS. Owner on draft 2: "Yes, but drop coffins": coffins out (`coffin` kept in `render_props3d.py`), the rest rendered here at 32 samples (5.3 min). Ledger: 14 HELD (the owner's yes over the art lead's draft-1 REVISE); the Hollow's wall kit's T134/T107d verdicts moved with it. Departures: `tools/render_rocks.py` (two lines: a dungeon piece goes to its dungeon's dir; not in the card's files); webs and the Ossuary's bone-lined niches not done (Parking lot); `world.gd`/`main.gd` read the new look keys. |
| 2026-12-15 | T107d The dungeons' pieces, rendered | DONE (`tall_cave` HELD for the gate) | ~110 of 45 | Local (Godot 4.7.2, 1920×1080 shots; `run_all.sh` 64 pass, 0 fail, worst 288 draw calls, 72 MB); CI run 522 green, the Quartermaster recorded (worst 288 draw calls, 71 MB) | Top model. **Step check:** `main` at T107c's merge (#231); open PRs #229 (a plan) and #223 (T133's first copy, for the owner to close). **Drafts** (8 samples, `tools/mockups/t107d_draft*.png`): draft 2 made Weatherby's four fixes on draft 1 (the heap lumpy, slumped and spilling; the crown broken across a bones piece; fewer, bigger bones (`bone_heap(big=True)`: femurs, shins, upper arms at the top of real size, skulls on top); the cave's left a shoulder, ledges and scree). **Weatherby on draft 2:** REVISE (the slab over the heap, the wedge, the cave's even skyline). **Owner on draft 2:** "One more round". Draft 3 pushed the face out in stepped slabs, added ribcages, three bone tones, blocks in the heap and ledges along the cave's lip. **Weatherby on draft 3:** PASS. **Owner:** "Draft 3 looks like individual vetices have been pulled out? Creates a low poly glitchy look"; asked whether to stop at the budget, "Fix glitch, then render". The push buried `rock_layout`'s scans in the sheet and left their crests as shards: draft 4 has no push, broad `terrace` ledges, the heap's height field blurred ~12 cm, no blocks in it. **Weatherby on draft 4:** PASS. **Owner:** "The inside of the cave mouth still appears to show the mesh, if it cant be fixed then a tactically places boulder might do". Draft 5: 1.2 cm columns round the arch, boulders at the jambs and behind them. **Owner:** "It now doesnt work as an entrance"; asked (the third send-back of the cave), "Draft 6: small jamb stones": one small stone outside each jamb. **Owner on draft 6:** "Hold cave, render rest" (Weatherby did not see drafts 5 and 6: the owner's own fixes to one piece, a departure). **Full set** here at 32 samples, 7.8 min (the card's ~10): `tall_cave`, `dwall_warrens_bones_x2/y2`, `dwall_hollow_bones_x2/y2` (new: the Hollow Deep's four floors close 15 dead ends with bones), `bones`, `ash`, `crack`, `bonepile`; `gen_world.py` (two tiles beside the Hollow Deep's mouth, from the cave's footprint), `gen_dungeon.py`. Art check: none OUT. `floors.gd`: every `=` tile solid, within 2 of a bones piece. Ledger: the bones pieces and decals PASS, `tall_cave` HELD. |
| 2026-12-15 | T107c The dungeons' pieces, set in | STOPPED (at its budget; carried on as T107d) | ~70 of 60 | Local (Godot 4.7.2, 1920×1080 shots; `run_all.sh` all pass, worst 288 draw calls, 72 MB); CI run 520 green, the Quartermaster recorded | Top model. **Step check:** `main` at T107b's merge (#230), T107c the first unticked card; open PRs #229 (a plan) and #223 (T133's first copy). **The hill:** `render_rocks.py` `CLIFFS["cave"]` with both ends joined (a run of 8, `JOINS`); `gen_world.py` `MOUTHS` chains it with the tall land set (`tall_end_l`, `tall_run_x4` at the Warrens only, `tall_cave`, `tall_run_x4`, `tall_corner_out`, `tall_run_y4`, `tall_end_r`), the top behind it `'`/`}` (heath, frost grass; added to `data/maps.gd`'s legend and `"impassable_ground"`, a departure: the card did not list `maps.gd`, and without it monsters' spawn areas could pick the unreachable top), no `^` within 5 rows of the face, crags past both ends, the Warrens' top backed by `^` blocks (it stood in open heath, no crags near), the burnt mill road (it ran up the hill) round the east face; `data/spawns.gd` unchanged. **The bones:** `render_rocks.py` `bones_x2`/`bones_y2` (`bone_wall`, `heap_place`: a heap 1.7 m at the wall, 2.1 m out, of `render_props3d.py` `bone_heap`'s bones through its new `shape`; the old heaps' random sequences unchanged); `gen_dungeon.py` `bone_ends` (up-screen dead ends, `=` under the heap) and `lay_walls` `ends`; the Warrens' floors close 2, 3 and 5 dead ends; the Hollow Deep's wait for their pieces. Draft 1 at 8 samples (`tools/mockups/t107c_draft.png`). Art check: none OUT. **Weatherby on draft 1:** REVISE (the heap a wedge of twigs; the wall over it a flat-lidded slab; no skull or long bone readable; the cave's left edge a straight cut): written into T107d. **Stopped** at the budget before draft 2; the owner has not seen it. |
| 2026-12-15 | T107b The dungeons' pieces, finished | STOPPED (at its budget; carried on as T107c) | ~65 of 50 | Local (Godot 4.7.2, 1920×1080 shots); CI run 518 green, all tests pass (worst 291 draw calls, 71 MB); the Quartermaster recorded at run 518 | Top model. **Step check:** `main` at T133's merge (#227); T135's PR #228 open and green, not merged, so this branch is built on it (T107b is the card after T135). **Owner's note** in the message: "skulls and cross bones on floor look 2d and cartoonish. Small rendered piles of bones would be a good addition. Even larger piles up against walls or blocking off whole dead ends." Draft 2 went straight to Weatherby with T107's three faults fixed and the note built: `render_props3d.py` `bones_decal` is a small rendered heap (`bone_heap`: a core, limb bones with knobbed ends of femur to finger length, vertebrae, ribs, 1-3 skulls with dark sockets, `skull`, `bone_between`), `bonepile` a solid prop ~1.3 m round and 0.6 m high (3 variants, `prop_bonepile_<n>`); `crack_decal` wider; `render_rocks.py` the cave's arch and walls broken rock (`crag` waves round its rim) and its stone carried into the cave by depth; `gen_dungeon.py` `bone_piles` (`%`, the floors' `"props"`) after the checks with its own rng (walls, spawns and the way unchanged). **Weatherby on draft 2:** REVISE: the crag faces a straight slab with a dead-straight grass strip (rules 3, 5); the heaps on a hard oval, alike, sticks evenly scattered (5); pale, glowing in the dark (4); the crack thin squiggles (3); the cave passes. **Draft 3:** `crag_faces` turf in tongues, crevices, a higher damp foot, the grass greyed (it measured pure colour 0.01, now 0); the heaps' core fading into the dust, skulls 0.78-1.08 in size, on their side or face down, half in, twice the bones sticking out, dirtied; the crack uneven and lipped with chips and pale dust. **Weatherby on draft 3:** PASS (notes: the crag block's box shape is `world.gd`'s; the heaps' scatter a little even). Art check: none OUT. **Owner on draft 3:** "Bone heaps look good but need to tessellate so the dont look printed. One works as a stand alone but for any area larger than 1 tile it needs to be cohesive"; on the dead ends (4 rows of heaps in each): "If they block off the end of a run they need to be like a version of rhe wall not a floor tile"; then "The cave door itself looks great but the piece is out in the open and looks unnatural". **Stopped** at the budget: both are new render and layout work (a bone-heap piece of the wall kit; the cave chained into a hillside), written as T107c. In the game now: draft 3 at 8 samples (the cave at both mouths, `gen_world.py` `MOUTHS`; the bones and crack decals; 8 single heaps a floor against room walls; `rock_side`/`rock_top` final, a texture); the dead ends' heaps taken out again. The ash decal is still the old painted one (T107's rendered `ash` waits for T107c's full set). Ledger not filed (no full set). |
| 2026-12-15 | T135 The walls laid | DONE | ~50 | Local (Godot 4.7.2): `floors.gd` PASS (every floor and both chambers: 0 faces bare, 0 walkable tiles under a piece, 0 code-drawn blocks; a hero behind `dwall_warrens_run_x2` on the Upper Runs gets the window), `playthrough.gd` ran (elite, gear look, tell, feedback PASS); CI run 515 green; Quartermaster recorded at run 515: worst 289 draw calls (the Upper Runs, 72%; the floors 143-289, were 145-184), 71 MB, the dungeons 27-28 MB, no WARN | Opus (card: Sonnet). `tools/gen_dungeon.py` `lay_walls`: the faces the camera sees (rock with floor at +x or +y; the kit only looks down-screen) form monotone chains; a corner piece where both legs are 2 or more, runs of 4 and 2 between (the last stepped back over its neighbour when one tile is left; a one-tile jog takes a run of 2 over the rock beside it on its line), `end_l`/`end_r` at a chain's free ends, variants by seed never one next to itself; written as each floor's `"rocks"` (`"<id>:<n>"` names the variant, `"a|b"` two pieces at one tile) and the chambers' as `Dungeons.CHAMBER_ROCKS`. 528-628 pieces a floor, 16 and 10 in the chambers. The floors are unchanged: `"rock_trim"` keeps a piece's cells on rock only, so the corners' and ends' fallen stone lies on walkable floor. `world.gd`: `place_rocks` reads both forms, trims, and takes a chamber's table by map id; `"#": {"void": true}` builds no block (the rock black) but keeps its torches, 3 px down-screen so they sort in front of the piece. `data/maps.gd`: the Den's four pillars 2x2 (a corner piece fits; one tile fits none), its braziers moved below them, `S` one tile on. One look: `tools/mockups/t135_walls.png` (both first floors and both chambers, 1:1). Weatherby REVISE: the near side's straight cut is bare, the torches small and low with no sconce or pool, rounded clumps repeat at even spacing, the Hollow's stone near-black against the void; all art or light, not laying: Parking lot for T136, no second round (sketch, no art on this card). Not checked: T118's fire on the glow layer over a wall's top (no cast shot; Parking lot). PR #223 (`claude/mir-floor-dimensions-t133-vbniyh`, T133's first copy) is still open: superseded by #226/#227, on the stale list now. |
| 2026-12-15 | Owner request: fix the Surveyor's layout points on T133 (PR #226: 1, 4 and 5) | DONE | ~45 | Local (Godot 4.7.2): `floors.gd` PASS with the new `surveyor_rules` (no rock thinner than 3, no island under 40 tiles, at most 5 monsters within 4 of any); `run_all.sh` all 32 pass (the floors 145-184 draw calls, 26-27 MB; worst 258 draw calls, 72 MB); shots `floor_shots.gd` at 1920×1080, sheet `tools/mockups/t133_floors.png` | `tools/gen_dungeon.py`. **1, stubs and islands cutting the floor into slivers:** `thicken` opens rock thinner than 3 (the union of 3×3 blocks of rock is kept; the wall kit's footprints are 3-4 deep) and rock islands under 40 tiles, and repairs any one-tile gap it leaves, after the runs, after the bulges and after the gauntlet; the single-tile nibbles are now shelves 3-5 long and 1-2 deep (`try_shelf`) that keep both rules; dead ends keep 3 of rock either side. **4, one crowd, not packs:** monsters stand in packs of 2-5 (bigger and likelier deeper) round a middle with open floor 2 round it, middles 10 apart and 4 off the way from `<` to `>`, a fifth alone at least 6 from any other; as many as the old per-tile chance gave (114-165 a floor, was 116-186). **5, the mirrored diamond:** every room and den is a core set off-centre in its box with three lobes of their own size (`carve_room`); stairs go on the room's floor farthest by walking, against its rock. Pools keep off the gauntlet as well as the way (the way moves once walls open). Not done: 2 (the Sunken Nave nearly black) and 3 (torches at even spacing) are the floors' light, T136's. The Surveyor sends a draft back once at most, so this draft goes to the owner without a second verdict. |
| 2026-12-14 | T134 The dungeon wall kit | DONE | ~80 (drafts) + ~60 | Local Godot 4.7.2 (the gym's shots); CI run 508 green, 32 of 32 pass; Quartermaster recorded: worst 277 draw calls (69%), 72 MB (72%), no WARN or GREW; logic 1.33 ms and Saltmere's load 510 ms (0.74 and 296 at T132) with no game code changed, the runner by the look of it | Top model. Drafts 1-2 (an earlier session): art check all PASS; Weatherby REVISE on draft 1 (straight even lip, a pale ribbon, the Hollow stone dry, no roots or rubble, the Warrens stone near the floor's tone), draft 2 fixed each and went to the owner unreviewed a second time. Owner on draft 2: "Complete the renders on here for t134" (taken as a yes, and "render here" over the 20-minute Kaggle rule). This session built the pieces the card named and the drafts lacked: `render_rocks.py` `door` specs and `build_door`: `opening_x`/`opening_y` (a 2-tile way through, cells `'o'`, under a ring of worn voussoirs broken by its crown: one gone, two slipped, two fallen), `stair_up`/`stair_down` (an arched door on frame tile 1, a short flight up or down to a black back, a holdout floor in front of the stair down; the stair's portal is the floor tile in front, (1, 1) in the frame). Their first 8-sample draft showed the stair passages poking out of the wall as a lit tube and the arches standing 0.5 m proud of the face: every door became a hole through the wall's depth with the face running straight across it; looked at once more, then the full set. Also: no grass tufts round a dungeon wall's fallen stones (`end_heaps`). Full set here: 40 renders in 14.8 min (both kits: the runs x3, corners, ends, two openings, two stairs). `gym_dwall` chains every piece of both kits; shots at 1920x1080 (`tools/mockups/t134_kit.png`, `t134_kit_all.png`); the first set of shots lacked 15 Warrens pieces (Godot's import had run while they were written): re-imported, shot again (a second look, for that failure). Art check: all 24 pieces PASS. Weatherby on the full set: PASS (notes for the Parking lot). Ledger: 24 PASS. Departure: the Hollow Deep's pieces stay in `tiles/warrens/` (it has no theme of its own until T136), so no `tiles/hollow/`. |
| 2026-12-14 | T132 Room for the dungeons: what fills memory and the build | DONE | ~80 | Local (Godot 4.7.2, 1280×720 as CI): `perf_render.gd` PASS (worst 274 draw calls, 71 MB); `run_all.sh` all 32 pass (worst 270 draw calls, 72 MB); CI run 501 green, but its job log keeps a test's last 25 lines and the new listing pushed the area lines out (the Quartermaster read only the inn): `perf_render.gd` repeats them before its verdict; CI run 502 red on `builds` (the Drowned Lord at 15 ran to 400 s, the boss alive: a flake, the game code as in green run 501), its failed job re-run green; the Quartermaster recorded at run 502 (draw calls 106–280, texture 26–72 MB, logic 0.74 ms, Saltmere loads 296 ms, web build 112 MB, no WARN) | Top model, over its 50 (the count took four runs to trace). **Measured** (`perf_render.gd` now prints each area's 15 largest and a sum by loader): Godot's monitor counts ~3.3 screens of buffers (12 MB at 720p, 26 at 1080p) and font glyph caches (3.6 MB); before, the town plaza held 82 MB: the ground array 9.0 (12 RGBA8 layers, made in code), the wall atlas 2.0, the decal atlas 2.05, kit buildings 7.5 (lighthouse 0.98, warehouse 0.96, Gull 0.96, chandler 0.88, ropewalker 0.88, smithy 0.63, …), rock pieces 4.3 and their shadows 4.9, building shadows 2.2, every Saltmere prop and shadow 8.6 (4.3 of it drawn nowhere near, e.g. the wreck's 1.6), fx 4.6 (never drawn till a cast), ~16 untraced; the heath held all 20 MB of the town's buildings and rocks with no town in sight; the inn 8.3 MB of harbour props; each dungeon a 9 MB ground array for one ground. **Freed** (draw calls unchanged): fx loads a strip on first use (`fx.gd` `tx`); the ground array holds only the map's grounds (weight-0 layers were never sampled); a theme's props load per kind when first built (`world.gd` `theme_props`); `release_unused` drops textures nothing holds once a sector is freed, and the ground photos after the array; the decal atlas packs tallest first (2.05 → 1.48 MB). **After** (MB, before → after): town plaza 82 → 70, forest 84 → 70, shore 85 → 71–72, heath 85 → 63, barrows 85 → 63, warrens 40 → 26, deep runs 40 → 26, hollow 42 → 27, drowned crypts 42 → 28, vael chamber 41 → 27, night plaza 82 → 70, inn 58 → 32. The shore misses 70 by 1–2 MB: what is left in Saltmere is drawn (the town's buildings and rocks, its ground). The web build: no asset added. `ui/` and `fx/` not recompressed: `fx/` already imports VRAM-compressed (the default; 15.1 MB raw is 4.6 in VRAM), and an area holds 0.7 MB of `ui/`, so no shot was needed. **Budget for T134–T138, a dungeon floor at 720p:** today 26–28 MB; T133's 150×150 floors +0.5 (weights, minimap); T134–T135's wall kit ~+3 (~19 pieces with shadows ~5, less the 2 MB wall atlas it replaces); T107b +1; T136's floor photos +2–3 (0.75 MB a layer) and clutter +2–4 (only the kinds built load); T137 +1–2; T138 two new monster sets up to +8 (sheets load per clip and direction). About 45–50 MB a floor, ~70 on a 2400×1080 phone: within 80; a card that would pass it says so in its draft. |
| 2026-12-14 | T139b The Captain's pool, the right way round; Long Binding keeps him up | DONE | ~110 | Local (Godot 4.7.2): `run_all.sh` 31 of 32 pass, `dev_menu` failed (`crew.keep` read a Dev-menu captain with no `hp`), fixed and re-run alone: pass; CI run 498 red (`builds`, below), run 499 green: all 32 pass (incl. `PASS elite`); Quartermaster recorded at run 499 (worst 270 draw calls, 85 MB) | Opus (card: Sonnet). `crew.gd`: the ring's two states: down, `call_captain` raises him beside the hero (no pool now); up (`crew.up()`), `main.use_ability` calls `crew.come()`: no mana, kill power not spent, its own 10 s `pool_cd` (`data/skills.gd` `pool_cd`/`pool_open`/`pool_reach`): he and the sailors that stood sink (`fx.sink`) and rise round the hero (`fx.rise`, HP kept), `taunt_t` 0 so he roars at once, and his old tile is held open 3 s (`fx.hold_pool`) only within 12 tiles; T139's `jump` unchanged. `hud.gd`: while he is up the ring sweeps `pool_cd` and never greys for mana. Long Binding "stays until he falls" (`talents.thrall_time` 1e9; `data/talents.gd` lost its `time`). `main.load_map` wraps `crew.keep()`/`crew.follow()`: he and the sailors that stood (HP, time left) rise beside the hero after any stair, portal or salt; a save keeps none. Drowned Lord takes Long Binding over Hard Crew (`data/builds.gd`, `tools/balance.py`: `life` infinite with it); `python3 tools/balance.py`: Drowned Lord boss 46.8 → 43.2 s, pack 16.9, toughness 1.02, power 1.06; all nine `fair` (0.86–1.13). `SKILLS.md` sections 4, 5, 8 and 9 (`--md`, plus the sentence on the jump not being modelled). `classes.gd` `_t139` rewritten (two states, crew HP, roar, the pool, the jump, 10 s, 13 tiles, Long Binding 120 s, 40 s without) and `_t139b_stair` (`warrens` `>` to `warrens_2`, HP kept); its earlier "60 s" check now "until he falls". One shot (scratch script, not committed): the hero on the old pool, the Captain and sailors in a stunned fox pack, the ring's sweep running. Departure: `tools/tests/builds.gd` (not on the card's list) skips the Captain's ring while he is up, as `balance.py`'s bot does: CI run 498 was red on it (the Drowned Lord's level-15 boss stalled at 400 s) because the bot pressed the pool every 10 s once the call's 45 s were up and jumped to it, dragging the boss round the arena; with the skip, Drowned Lord 15 boss 52.3 s locally, `PASS builds`. |
| 2026-12-14 | T140 Stones stack in the bag | DONE | ~30 | `stones.gd` (new `_stacks`), `skills`, `classes`, `supply`, `shop` pass locally; full `run_all.sh` left to CI. `counts` beside `bag`; count in the slot's corner (`bag_stacks.png`); `set_stone` refuses "Bag is full" only when the stack keeps its slot and the old stone has none. |
| 2026-12-14 | Owner request (planning): the Captain's pool the right way round, and a permanent Captain | DONE | ~25 | None (`.md` only) | The owner's sequence (he sinks where he trails, rises beside the hero with his crew; the hero has 3 s to jump back to where he stood) reverses T139's pool, which opened beside the hero. Also "have a talent point make him permanently up". New card T139b, after T140: two ring states (down: raise him; up: the pool, 10 s cooldown, no mana), the standing crew comes with him, a roar as he rises, the pool only within 12 tiles, Long Binding becomes "stays until he falls", he follows through stairs and portals, the Drowned Lord takes Long Binding over Hard Crew. `python3 tools/balance.py` on a copy: Drowned Lord boss 46.8 → 43.2 s, toughness 1.14 → 1.02, power 1.07 → 1.06; all nine `fair`. Ten-second cooldown and no mana for the pool are this session's picks. |
| 2026-12-14 | T139 Leech, and the Captain's pool | DONE | ~25 | `run_all.sh` all pass (classes `PASS captain` with the new `_t139`, stones, skills, builds, fx, playthrough incl. `PASS elite`); no screenshot of the pack and pool (no display here; the pool is `fx_pool`'s last frame held, so judge it at Gate 16) | Sonnet. **Leech half = PR #217** (already on `main`, no Log row until now): `LEECH_CAP` 0.02 → 0.03, Bloodstone 6/9/12% → 9/14/18%, Den Mother's Fang stays 4%; `data/stones.gd`, `tools/balance.py`, `SKILLS.md` sections 6, 7 and 9 (all nine builds `fair`, power 0.86–1.13). **Pool half (this card):** `crew.gd` `call_captain` raises him on the nearest free tile (was two out) and opens his pool for 3 s (`pool_t`, `pool_tile`; `fx.hold_pool` holds `fx_pool`'s last frame); a second press (`main.use_ability` asks `crew.can_jump()` before mana and cooldown) sinks the hero and raises him from the pool (`crew.jump()`, nearest free tile if the Captain stands on it), free, once a call; the Captain stays and fights; `hud.gd` lights the ring's sweep while the pool is open; `data/skills.gd` text says so; the earlier blink branch `ccr-7f2eeadf-ympp9f` is superseded (stale list). The blink's commit was fetched for reference only. Not done: a pack-and-pool screenshot (card asked for one view). |
| 2026-12-13 | Gate 15 review | DONE | ~30 | No check (`.md` only); no Godot run (no game code); `python3 tools/balance.py` run on copies in the scratchpad (cap 2%, 3%, 4%, and 3% with Bloodstone ×1.5) | Top model. **Step check:** `main` at the tap-to-read merge (#215), no open pull requests. Four straggler branches: T126's Log row on `claude/new-abilities-effects-render-fdaur6` never reached `main` and is folded in here (its budget line is superseded by T127's at run 486); `ccr-7699fe9b-m7048o` and `claude/t127-finish-179700282921033` are copies superseded by #213 and #214; `ccr-7f2eeadf-ympp9f` holds the Captain's blink (below). All four are now on the stale list. **Owner:** the message carried no play notes, so three rounds of tap questions. The trainers, the nine builds ("Fair, keep numbers"), the statuses and the new effects pass. Leech is too weak: the owner chose cap 3% and Bloodstone 9/14/18% from the model's weighings (all `fair`, power 0.86–1.13; 4% put the Reaper at 1.16 and the Pyre at 1.15). Stones stack in the bag. The Mark button was offered and not picked, so it is closed. The blink is not merged: the owner wants it reversed ("castling"): the hero jumps back to the Captain's pool, which stays open 3 s. **New cards:** T139 (leech, the Captain's pool; Sonnet, 45) and T140 (stones stack; Sonnet, 40), before T132. Gate 16 also asks about leech and the pool. **Usage, T121–T127:** the code cards T121–T125 used ~245 calls of 260 budgeted (T121 70 of 60, T124 45 of 70). The art cards used ~189 of 140: T126 82 of 80, and T127 ~107 of 60 over two sessions, because its shot script showed no foes. The tap-to-read request used ~30 of 40. **Housekeeping:** the side record folded in. The Parking lot is cleared into T139, T140 and T132, or closed. Gate 14's note, the skills cards (T121–T127), Gate 15's line and their Log rows are archived. |
| 2026-12-11 | Owner request: tap to read, tap again to choose ("The talent tree and any other selectable option, have the first press bring up a floating description box and the second press activate it") | DONE | ~30 | Local (Godot 4.7.2): `run_all.sh` all 32 pass; one shot (the talent box on Wide Arc), its padding widened after it; CI run 489 green | `tap_tip.gd` (new): the floating box. Talents are never disabled now (dimmed instead), so a closed one reads and its box says why; the stone picker's stones, Reset, the Training panel's Learn and Mark and the HUD's salts act on the second tap. Left as they were: the bag and the shop (already tap to see, then Equip/Buy), the HUD's ability rings and potions (combat, at once). `skills.gd` presses Learn twice and taps Reaper and Keen Edge. |
| 2026-12-14 | T133 The floors at Mir's size | DONE | ~55 | Local (Godot 4.7.2): `floors`, `dungeon2`, `classes`, `supply`, `perf_logic` (floors load 127–159 ms against Saltmere's 362), `perf_render` (worst 71 MB, floors 26–27 MB, 179–235 draw calls) and `playthrough` (three floors, `PASS descent`) pass | `tools/gen_dungeon.py`: 150×150, runs 2–6 wide, rooms 9–22, path 196–322, gauntlet 50 at 10 wide, ragged edges that keep every run 2 wide, stairs at a room's far end, the first floors from a hand-made entrance (`ENTRANCE`); floors: Upper Runs, Deep Runs, Cinder Galleries (new), Ossuary, Drowned Crypts, Sunken Nave (new), 130–210 monsters a floor. `warrens`/`hollow` left `maps.gd`; `main.gd` looks dungeons up in `Dungeons` too. The playthrough carries the hero past each floor's first room. |
