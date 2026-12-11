# Mir Reborn — build plan

Read this file at the start of every session, after CLAUDE.md. It says what to
build next and how much effort a session may spend. **Economy of usage is the
first priority: a small finished task beats a large unfinished one.**
Finished milestones and older Log rows are in `PLAN_ARCHIVE.md`. Do not read
it unless a card points you there (gate reviews may grep it).

## Next session (the owner's instruction; rewritten at the end of every session)

- **Before starting:** check that this session's pull request (T127) has a green CI check, then merge it (never merge a red one). The Drowned Captain's blink still sits on T122's branch (`ccr-7f2eeadf-ympp9f`) with no pull request. Then open the web build on itch.io (or, for the phone, Actions → Build Android APK → Run workflow on `main`, then install the APK from the `dev` release) and play for ten minutes, using the dev menu to reach anything far away.
- **Model:** top model
- **Paste this as the first message:**

  > Gate 15 review. Read PLAN.md and run the review. Open a pull request when done. My play notes: <owner fills in>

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

- **Which cards.** At Gate 14: none. The skills cards (T121–T127) each
  need the one before, and all of them touch `main.gd`. Render cards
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
  | quay, rampart, timber (`render_rocks.py`) | ~30 s (T109: the 21 renders 10 min) |
  | hedge (`render_rocks.py`) | ~50 s (T105) |
  | building (`render_buildings.py`) | ~4 min (T110: the lighthouse and four board-roofed pieces 20.5 min; T91's 14 kit pieces ~12 min) |
  | tree (`render_props3d.py`) | ~1.5 min |
  | prop (`render_props3d.py`) | ~1-4 min (T106's stalls ~4 min) |
  | decal (`render_props3d.py`) | not timed yet |
  | effect strip (`render_fx.py`, T117) | ~1-6 s a strip (T117: the Sellsword's 15 slots 61 s at 32 samples, its two dust strips of volume noise ~50 s of it); fire of volume noise ~3-6 s a 96-128 px frame at 8 samples (T118: the Ashcaller's 10 slots 237 s at 8 samples; at 32 samples its eight shared slots 220 s, `fx_fire_band` (10 frames of 320 x 248 at twice the samples) 332 s and `fx_pillar` 43 s; T118b: `fx_wildfire` (10 frames of 224 x 200 at twice the samples) ~140 s at 8 samples, ~220 s at 32 (beside a Godot test); Mantaflow fails in the pip bpy 5.3 build; T119: the Saltbinder's 9 slots 48 s at 32 samples, `fx_rot`'s volume 40 s of it, the same at 8; T126: the six new strips 84 s at 32 samples, `fx_embers`' and `fx_ash_burst`'s volumes 69 s of it, ~75 s at 8; T127: its five status strips and the sigils' Hagstone row 6.5 s at 8 samples, 4.6 s at 32) |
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
fixes (T108–T114, T113b), Gate 13d and its fixes (T117–T120), the
dungeons going down (T70–T73, and T107, carried on as T107b) and Gate
14's line are in `PLAN_ARCHIVE.md`.
T31 (forge glow) is a tweak: the owner sets the light in the dev menu
(Lights tab) and pastes the Copy lines into a tweak session. T32 (people
at home) waits in Later until after the slice (owner, Gate 8).

Gate 14, 2026-12-10. The owner's message carried "<owner fills in>", so
the review asked two rounds of tap questions; the owner had played both
dungeons.
- **The effects and the HUD's runes pass** ("Yes, they pass"). T117–T119's
  Parking lot notes are closed.
- **The Drowned Captain's rune** is the eyepatched skull over crossbones
  (`CAPTAIN_HAT` "patch", rendered at the review), so T120 is done.
- **The dungeons** (owner): "Floors arnt big enough. Walls need a proper
  texture, wearherby should investigate. Not enough character." The
  answers, Weatherby's finding and the cards are in "The dungeons
  rebuilt" below (T132–T138, T107b, Gate 16). T107 (stopped in draft 1):
  "Finish it after Gate 15".
- **Order**, as told to the owner:
  1. the skills (T121–T127), then Gate 15;
  2. the dungeons rebuilt, then Gate 16;
  3. the river valley and the mill (T115–T116, T104b);
  4. the owner's four ideas, then Gate 17. All four come into v0.1 with
     their recommended answers. They are renumbered T128–T131, since the
     skills cards kept T121–T127.
- **Kept as they are**, since the owner raised none of them: kiting, the
  gauntlets, potion and salt prices, death back to town, the hunting
  grounds and levelling, and the phone's speed.
- **Not timed:** v0.1's length. Gate 16 times it, on the bigger floors.
- **Brought in:** PR #204 (T107's stopped work, no check of its own) and
  T71's Dev menu Go buttons for the generated floors and their gauntlets.
  The Go buttons were a commit pushed after T71's pull request merged.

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

- [x] **T121 Trainers and lessons** — model: top model (budget 60) —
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

- [x] **T122 The three new abilities** — model: Sonnet (budget 45) —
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

- [x] **T123 The talent trees** — model: Sonnet (budget 45) — `sketch`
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

- [x] **T124 Stones** — model: top model (budget 70) — `sketch`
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

- [x] **T125 Builds: the Dev menu's nine and their test** — model: Sonnet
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

- [x] **T126 The new abilities' effects, rendered** — model: top model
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
  - Each new strip is checked as a power pair (beside its empowered cast)
    before it is passed. `fx.gd` `POWER`'s ramp stops differ from
    `tools/fx/emp.py`'s, since the mock-ups recoloured the summed screen
    and the game recolours each part (T119b).
  - Test, Images (`tools/mockups/fx_new.png`) and Files as T117.
  - Full set: the six new strips 84 s here at 32 samples (T126).

- [x] **T127 The statuses' effects and the new icons** — model: top model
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
  - Full set: the five status strips and the sigils' Hagstone row 4.6 s here
    at 32 samples, the twelve runes ~5 s each at 64 (T127).

- [ ] **GATE 15** — owner plays the three classes on the phone: from a new
  save to level 8 or so (do the trainer's visits, the prices and the ranks
  feel like Mir's; does each class play differently from level 1), then
  the nine builds from the Dev menu (Hero → Build) in the Warrens and the
  Hollow Deep. Play notes: which builds feel strongest and weakest (the
  model says all within ±15%); does each play the way `SKILLS.md` section 8
  says; do stones drop often enough and is swapping them worth it; is
  leech too strong or too weak; do the statuses and the new effects read
  in a fight.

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

- [ ] **T132 Room for the dungeons: what fills memory and the build** — model: top model (budget 50) —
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

- [ ] **T133 The floors at Mir's size** — model: Sonnet (budget 55) — `sketch`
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

- [ ] **T134 The dungeon wall kit** — model: top model (budget 90) — `final`, an art card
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

- [ ] **T135 The walls laid** — model: Sonnet (budget 50) — `sketch`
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

- [ ] **T107b The dungeons' pieces, finished** — model: top model (budget 50) — `final`, an art card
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

- [ ] **T136 Each floor its own look, and its clutter** — model: top model (budget 85) — `final`, an art card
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

- [ ] **T137 Landmark rooms** — model: top model (budget 60) — `final` (the Surveyor; Weatherby for new pieces)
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

- [ ] **T138 The dungeons' own monsters** — model: top model (budget 80) — `final`, an art card (character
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

- [ ] **GATE 16** — the owner plays both dungeons to the base from a new save (the Dev menu to skip
  ahead). Play notes:
  - the floors' size and the wide runs;
  - the walls, each floor's look and its landmarks;
  - the new monsters;
  - is it still kiting past packs to the way down;
  - the elite packs standing outside both mouths in Saltmere (T107's shots): is coming back up a death trap;
  - any stutter at sector borders on the phone;
  - how long from a new save to both bosses dead and both chains done (this sets v0.1's length).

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

Cleared at Gate 14. Its lines went to cards or Later, or were closed:
- **To cards:**
  - T107's `wall_top` edge: T134–T135's rendered walls;
  - T70's stair decal: T134's stair pieces;
  - T118's fire over a wall top: T135;
  - T71's stairs and the Crypts' water: T133 and T136;
  - T72's `floor_shots.gd` zoom: T133;
  - the Quartermaster's WARNs and `fx/` at 15.1 MB: T132;
  - T119b's ramp stops: T126;
  - T120's unmeasured `ui/`: the Gilder.
- **To Gate 16:** the elite packs outside the dungeon mouths.
- **Closed:**
  - every effects note: the owner, "Yes, they pass";
  - T120's Captain: "patch";
  - Saltmere's 494–523 ms load: runner noise, 319 ms at T73;
  - the `classes.gd` flake: none since in CI runs 448–466;
  - T73's "hollow" GREW: the spot moved.
- T121: the Training panel's Mark toggle has no pressed look in the stone theme, so the marked ability isn't plain at a glance (the HUD's big ring still shows it).
- T124: stones take a bag slot each (the bag holds ids, not stacks; `SKILLS.md` says they stack), so 15-25 a run fill a 20-slot bag; the picker groups them, the bag does not.
- T124: the leech motes, the barrier's sigil and the arc's violet are tints and today's bolt; T127 rendered them (closed).
- T127: the Quartermaster (run 486, recorded) warns as before: Saltmere's areas at 82-85 MB of texture memory, +1-2 MB since T124 (the status strips and the twelve runes); T132 takes the WARNs.
- T127: `playthrough.gd` printed `FAIL elite: stats true xp 0 want 6 loot true` locally (it still ends `PASS playthrough`); not looked into; the next run (T127 finished) printed `PASS elite`, so it comes and goes.
- T126: Bitter Mark's salt crust shows little on the pale Bones (salt on bone); on a fox or a boss it reads. Cinder Step's collapse at 0.10 s is half out of shot, since the camera follows the hero to where he lands.
- T125: `builds.gd` against `tools/balance.py` at 15 (run 2026-12-11): all within 25% but the Drowned Lord's boss (52-67 s in game, 46.8 in the model: the crew's ramp-up and the foe walking to the Captain); the bot never kites, so the Sniper and Blight get no 15% allowance and Far Burning no range; at 8 the Tidewarden is the slowest pack clear (42 s) and the Battle-mage the slowest boss (98 s).

## Log

Older rows are in `PLAN_ARCHIVE.md`.

| Date | Task | Status | Tool calls | CI | Notes |
|---|---|---|---|---|---|
| 2026-12-11 | T127 The statuses' effects and the new icons (finished, owner: "Fix the shot script so the foes show, then finish T127") | DONE | ~45 | Local (Godot 4.7.2): `stones.gd` PASS, `fx.gd` PASS (its headless `get_width` errors as before), `perf_render.gd` PASS (worst 274 draw calls, 86 MB), `playthrough.gd` PASS (no `FAIL elite` this time), `status_preview.gd` PASS; art check 0 out of range; `tools/mockups/statuses.png` viewed once; CI run 486 green, the Quartermaster recorded (worst 274 draw calls, 85 MB) | Top model. The shot script (`tools/tests/status_preview.gd`) keeps its three foes (never killed, statuses cleared between rows, the last row's stains freed), pins the hero, `target` and camera every frame (he walked off toward his old target), hides the HUD and maps each coat by the frame's foot (monsters' frames are centred: the `foot` uniform); the Training panel is shot beside each class's trainer in Saltmere. Art lead on draft 1 (`status_draft.png`): REVISE (rime white blotches and a flat grey frozen fox; scorch and bleed barely show; poison a flame-shaped smear; leech motes flat red dashes; the rune grid cut off). Fixed: rime is frost on the rims that face up (`ICE_CODE` `rime`), the ice shell lit from the upper left with a pale rim and translucent (its light ghost had been sharing the solid's shader, `coat_ghost`'s key), scorch's cracks wider with embers along them, poison a fine film whose light is only glints, bleed a blood film, drops and stains (`stain`), the motes 32 px in a soft halo. Art lead on draft 2 (`status_draft2.png`): PASS, notes for the final (bleed more body, Hagstone's ring thicker and worn, poison's drips lit): bleed's film got glints, more and bigger drops, Hagstone's strokes thicker and `grained`, the venom drops brighter. Owner: "Yes, render final"; the passives' 44 px frame kept ("Yes, keep as is"). Full renders: the status strips at 32 samples (4.6 s), the twelve runes at 64. Departure (as before): two hooks in `stones.gd` (the motes, the arc) and the poison tint there. |
| 2026-12-11 | T127 The statuses' effects and the new icons | STOPPED | ~62 | Local (Godot 4.7.2): `stones.gd` PASS, `fx.gd` PASS (its headless `get_width` errors as before), `playthrough.gd` PASS (one `FAIL elite` xp line, Parking lot); CI not read | Stopped by the stop rule at the card's budget before the draft round. Done (drafts): `render_fx.py` `STATUS` (`fx_coats`: four 128 px cells over the foe's own frame, row 0 solid, row 1 light: poison's sheen, scorch's char with embers in its cracks, chill's rime, the frozen ice; `fx_venom` and `fx_blood` drops, `fx_mote` leech beads, `fx_arc` shock, `fx_sigils` row 3 Hagstone's holed stone, `hag_sigil`, `SIGILS=hag`) at 8 samples; `fx.gd` `COAT_CODE`, `ICE_CODE` (its rim palest at the outline), `tick_statuses`, `tick_ward`, `motes`, `shock`, Deep Cut's blood; `render_icons.py` the twelve runes (`PASSIVE_ICONS`) at 16 samples in `ui/`, seen on the HUD's rings and in the Training panel (`train_ui.gd`: a rune a row, an ability's in the ring at 56 px, a passive's at 44). Departure: two hooks in `stones.gd` (the motes, the arc), not in the card's files. Left: `tools/tests/status_preview.gd`'s status rows show no foes (crop and camera are right, the three spawned foes don't show), so no draft sheet, no art lead, no owner; then the full renders, `fx/CREDITS.md`, CLAUDE.md. Two looks (the first missed: the camera lagged the hero's jump). |
| 2026-12-11 | T125 Builds | DONE | ~40 | Local: `builds.gd` (new, ~28 s headless, 36 fights) PASS, `dev_menu`, `skills`, `stones`, `classes` pass. `data/builds.gd` holds the nine at 8 and 15; Dev menu → Hero → Build level + nine buttons; the bot (`gym_arena`, `Gyms.FIGHT`: boss bite 0.15 H after 0.25 H killed the level-8 Pyre) steps in beside a foe the crew shuts out. CI not yet read. |
| 2026-12-11 | T124 Stones | DONE | ~45 | Local `run_all.sh` (Godot 4.7.2, xvfb): all 31 tests pass, new `stones.gd` 39 checks (each rider within 1 of section 6 on a hit of 100, five doses, the burst on the two beside, a freeze after three chills, none on Old Ember and its chill halved and half as long again, 37% of hits arc for 60, the barrier taken first, the leech cap 24 of 24.8 in 5 s, the Fang 4%, one of a kind, the self-buffs and the Strike, sockets by rank, not in a fight, a save, the bosses' and an elite's stones, the HUD's cabochons); CI run 477 green, budget recorded (worst 274 draw calls, 84 MB) | `balance.py`: all nine `fair` (unchanged numbers). The six stones are 18 items (`data/items.gd`, icons by `render_items.py --stones`), set in the talent panel's new top row (the trees moved down 84 px), riding `use_ability`'s hits, the Strike, the crew's blows and the mark's salt (once a second) through `stones.gd`. Departures, each the simplest reading: chill has its own `chill`/`chill_t` (the hands' `slow_t` doubles, chill multiplies on top); the statuses tint the sprite's `self_modulate` in place of `monster_tint`, so feedback's flashes (on `modulate`) still end on the right colour; "30% slower" is 1.3x the step and bite time; the burst hits at once, each of the two taking all that was left; an elite's extra roll is a stone 30% of the time (`ELITE_STONE`) where its kind drops stones; the Strike takes no Hagstone (it is never cast); the leech cap's bank holds one second; Vael had no `LOOT` row and gets only her polished stone. One look: `stones_panel.png` (the panel with stones in Cleave, Iron Skin and the Strike, the cabochons on the big ring, a frozen, poisoned fox at the left). |
| 2026-12-11 | T123 The talent trees | DONE | ~50 | Local `run_all.sh` (Godot 4.7.2, xvfb): all 30 tests pass; `classes.gd`'s 20 new checks (a fork locks its pair and a Reset frees it, a save holding both halves comes back as points, Cleave's three in front, Reaper, Iron Call, Relentless both ways, Leaping Flame, Backdraft, Burning Ground, Rekindle, Creeping Blight, Blood Tithe; Grasping Deep's was there); `playthrough.gd`'s `talents` check, failing before, now passes. The talent panel with a fork taken viewed once: reads. CI run 475 green (every test); budget recorded at T123: worst 273 draw calls, 84 MB | Top model (the card names Sonnet). `data/talents.gd`: SKILLS.md section 5's nine trees, four rows (`"row"`), row 2 a fork (`"fork"`); `talents.gd` `can_buy` = `opened` and not `locked`, a getter a talent; `abilities.gd` (Cleave's `front_tiles`, `_pick`, `_nearest`), `main.gd` hooks, `crew.gd` (Hard Crew, Swift Tide), section 9's numbers in `data/skills.gd`, `hp_per_level` 12/7/9 in `data/classes.gd`. `python3 tools/balance.py`: all nine `fair`, power 0.86-1.12 (no number moved from SKILLS.md). **Departures:** damage over time stacks, an entry a hit (as `balance.py` adds them); Burning Ground's floor is 25 `smoulders` tiles (each now carries its `dot`), not `m["dots"]`, under `fx_burnt` as wide as the ring; `fx.gd` and `world.gd` each changed one line for `rot_t` -> `m["dots"]`, `skills.gd` and `playthrough.gd` tests followed the renamed talents; Crew's Might's id is `crews_might` (balance.py's). Choices where the card was silent: the stat talents are gone (their getters return 0); a save whose ranks no longer fit the rows or forks refunds them all; "a hit" for Burning Ward and Burning Ground is one basic hit (`hero_roll`), as T122's; Hard Crew's +50% HP is the Captain's too; Blood Tithe takes Brine Blood's +20%; Rekindle's Cinder Step needs no lesson; Leaping Flame and Salt Shards skip foes already hit. Straggler: `ccr-7f2eeadf-ympp9f` has a commit pushed after PR #207 merged (the Captain's blink), no pull request; left alone, noted in "Next session". |
| 2026-12-11 | T122 The three new abilities | DONE | ~40 | local: `classes.gd` PASS (new checks: Sunder one foe, 300%/600% under 30%, 10 mana; Cinder Step moves ≤4 tiles away from the nearest foes, smoulder burns a foe 3 s then ends; Bitter Mark +20% from `hurt_monster` incl. a crew-size blow, salt ticks), `skills.gd` PASS, `playthrough.gd` PASS (its `FAIL talents` and `fx.gd`'s headless `get_width` errors also occur without this change); Bitter Mark's shot viewed once (four rings, glyph over the foe) | Sonnet. Level-10 lessons (320 gold) in `data/skills.gd`; `abilities.gd` picks the target/tile (`free_tile` is `main.tile_free`); `main.gd` `use_ability`, `step_to`, `tick_mark`, `tick_smoulders` (`smoulders`), `hurt_monster` raises a marked foe's damage by `mark_more` (the ticks themselves are `raw`). Choices where the card was silent: "25% a second" is 25% of one basic hit (a `hero_roll(0.25)` taken at the cast, halved on a crit), the rank's bonus raises Bitter Mark's +20% and the power move's stacks its time; Cinder Step needs a foe within 8 tiles and a better tile, else is refused with no cost; Sunder strikes the target or nearest foe within 1. `fx.gd`: `sunder` (sweep, sparks, `fx_cracks`), `cinder_step` (dust and ash at both ends, `fx_burnt`), `bitter_mark` (`fx_runes_tithe` glyph following the foe); no runes yet (T126–T127), so the rings show their names. |
| 2026-12-10 | Gate 14 review | DONE | ~65 | CI run 468 green on the PR (all tests pass, `dev_menu` with T71's Go buttons and `hud` with the new icon; web build v0.0.468 on itch.io); no Godot run here (no game code written; the icon rendered in Blender here, viewed once) | Top model. **Step check:** `main` at T73's merge (#203). PR #204 was still open: T107, stopped in draft 1, and the commit that makes Gate 14 next (no check; merges clean). One straggler commit sat on `claude/t71-floor-layouts-side-card-n1mj9j`: the Dev menu's Go buttons for the generated floors and their gauntlets, pushed nine minutes after T71's PR #196 merged. Both are merged into this branch, so merging this PR merges #204. **Owner:** the message carried "<owner fills in>", so two rounds of tap questions. Effects and runes: "Yes, they pass". The Captain's rune: the eyepatched skull ("patch"; `render_icons.py`'s default now, `ui/icon_bind_drowned.png` re-rendered here in 10 s), so T120 is done. T107: "Finish it after Gate 15" (T107b). The dungeons: "Floors arnt big enough. Walls need a proper texture, wearherby should investigate. Not enough character." **Weatherby** (asked for by the owner): REVISE, texture alone can't fix the walls; they are 0.9 m boxes with a flat lid (rule 5), "a low garden brick wall"; rendered pieces 2–2.7 m tall with a broken lip, a damp foot and each dungeon its own stone. **Owner on the dungeons:** walls "Rendered pieces"; floors "150×150 another floor and corridors twice as wide"; character, all four (clutter and set pieces, each floor its own look, landmark rooms, their own monsters), "assuming we can fix the creating size of the game", read as memory and build room first. **New cards** in "The dungeons rebuilt", after Gate 15: T132 (room in memory and the build), T133 (the floors at ~150×150, a floor more each: the Cinder Galleries, the Sunken Nave), T134 (the wall kit rendered), T135 (the walls laid), T107b (T107 finished, its walls dropped), T136 (each floor its look and clutter), T137 (landmark rooms), T138 (the dungeons' own monsters: CDmir's CC0 rat, squirrel, limule, mudeater), Gate 16 (v0.1's length timed there). **The four ideas:** all into v0.1 with the recommended answers, against the rec. for the trade road. Renumbered T128–T131 (T121–T124 clashed with the skills cards), placed after the valley (T128, T131, T130, T129), then Gate 17. Press Gang is fitted to SKILLS.md's Binding tree (rec.: row 4 a fork with Grasping Deep, weighed by `balance.py` first); T129c gets Later's "bring me N" quests for its bounties (budget 45). **Usage since Gate 13d:** the code cards T70–T73 ran ~160 of 170. The art and effects cards ran ~890 of 460: T118 ~400 over four sessions of 75, T120 ~125 of 55 (five hats), T107 70 of 70, mostly owner draft rounds and reading 3,500-line render scripts. **Two rules added:** an owner's send-back of the same piece counts toward the stop rule's two fixes; render scripts are read like `main.gd`, by grep. **Housekeeping:** the Parking lot is cleared into cards, Later or closed. Gate 13d's note, its fixes, the dungeons' cards (T70–T73, T107), Gate 14's line and their Log rows are archived. Budget at T73: worst 267 draw calls, 83 MB on Saltmere's maps (T132), logic 0.65 ms, Saltmere's load 319 ms (T117–T119's 494–523 ms was runner noise). |
| 2026-12-10 | Skills plan (owner request, 2026-12-07: passives, trainers, learned abilities, trees that improve them, stones, leech without a tree, balance) | DONE (planning) | ~45 | No game change (CI skips `.md` and `tools/`); `python3 tools/balance.py`: all nine builds `fair`, power 0.86-1.12 | Top model. New `SKILLS.md` (the design) and `tools/balance.py` (the Weighmaster: the nine builds fought by a bot in Python at level 15, a boss of 200 H and six foes of 12 H, toughness over 30 s; fair = each leads its class on its axis and power within ±15%). A trainer each (Brennick at the smithy, Wenna at the Chandler's, Elowen at Saltcooper's), lessons for gold every two levels (4 abilities, 3 passives), ranks 1-3 by use (Mir's training), trees of four rows with a fork in row 2, six stones (Toadstone poison, Coal Garnet scorch, Rime Pearl chill and freeze, Thunder Egg shock, Bloodstone leech, Hagstone ward) in rough, cut and polished, leech capped at 2% of max HP a second. The model's first run, on today's numbers, put the Blight at 1.9 and the Reaper at 1.8 power: Salt Charm, Marsh Rot, Brine Mend, the crew, Reaper and Flashfire move (`SKILLS.md` section 9), HP per level becomes the class's own. Owner, asked: "After Gate 14", and a fourth ability each ("Yes, all three": Sunder, Cinder Step, Bitter Mark). Cards T121-T127 and Gate 15 between Gate 14 and the river valley; the v0.1 box, Later's talents line and v0.2's stones line updated; CLAUDE.md's owner line and test table. |
| 2026-12-10 | Owner request (planning): four ideas as cards, "to be further discussed and placed in order to be decided" | DONE | ~25 | no game change (`.md` only: no check) | Wrote T121 (the town seen from inside: a still taken at the door, dimmed round the room), T122 (a trade road to the Rockfall pass with traders and patrols, a fenced barracks yard outside the north-east gate, leave to enter; three cards, outside the v0.1 box as it stands), T123 (Press Gang: the Captain's crew turn non-elite kills into slow, draining "turned" allies, bounded by a cap of 6, a 6-tile leash and the Captain's 40 s; calibrated in `gym_floor2`'s gauntlet) and T124 (Bones with their own arms: sword and shield, axe, greatsword at equal DPS, two worn things each, overlay layers like the hero's for memory) as a section before Later, each HELD for Gate 14 with its open points and a recommended answer; Gate 14's card asks them and places them (suggested order T121, T124, T123, T122). |
| 2026-12-10 | T121 Trainers and lessons | DONE | ~70 | Local `run_all.sh` (Godot 4.7.2, xvfb): every test passes, the new `skills` included (28 checks). CI run 470 green (every test, `skills` included); budget recorded at T121: worst 276 draw calls, 83 MB | Top model. New `data/skills.gd` (the nine abilities' rows out of `data/talents.gd`, today's numbers; `LESSONS`, the nine `PASSIVES`, `RANKS`, `REFUSE`), `skills.gd` (lessons, points, ranks, the mark; `user://skills.json`), `train_ui.gd` (the Training panel, viewed once beside Brennick: reads), `tools/tests/skills.gd`. Brennick (`0`, the smithy's open front, 41,51), Wenna (`9`, by Chandler's door, 10,53), Elowen (`;`, Saltcooper's doorstep, 53,63) through `tools/town.py` and `gen_world.py` (three tiles changed). `python3 tools/balance.py`: all nine `fair`, power 0.86-1.12 (no number moved). **Departures:** the tests that granted abilities by talent rank (`fx.gd`, `hud.gd`, `mana.gd`, `power.gd`) learn them too, and `data/gyms.gd`'s lineup gained the three trainers (its test wants one NPC a kind); `crew.gd` reads the Captain's row from `data/skills.gd`; `world.gd` closes the Training panel on a map load; `start_screen.gd`'s "Start again" deletes `skills.json`; `gen_world.py` and `data/maps.gd` know the trainers' characters. Choices where the card is silent: a "spell" is any ability's hit (Flame Script and Far Burning are the Ashcaller's alone); Far Burning counts tiles by Chebyshev distance (+12% at Firebolt's 6); 120 and 400 points are totals; Tithe of the Dead counts a kill by rot's own tick or with rot or a mark still on; points are saved at most every 10 s (and at every rank and lesson). |
