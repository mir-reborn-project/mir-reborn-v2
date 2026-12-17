# Mir Reborn — build plan

Read this file at the start of every session, after CLAUDE.md. It says what to
build next and how much effort a session may spend. **Economy of usage is the
first priority: a small finished task beats a large unfinished one.**
Finished milestones and older Log rows are in `PLAN_ARCHIVE.md`. Do not read
it unless a card points you there (gate reviews may grep it).

## Next session (the owner's instruction; rewritten at the end of every session)

- **Before starting:** merge this session's pull request (#243, the Gate 16 review with `main` merged in). It
  may show no check: CI run 537 on its merge commit was green, and its last commits change only `PLAN.md` (its
  diff from `main` is only docs and `tools/style_ledger.json`). Then close PR #239 without merging (#243
  replaces it). PR #223 (T133's first copy) is closed.
- **Model:** top model
- **Paste this as the first message:**

  > Read PLAN.md and do the next task: T142 Each floor its own shape (a shape of its own for each of the seven floors in `gen_dungeon.py`, keeping their size). One task, then open a pull request and stop.

- **Side cards that may start now** ("Side by side"), each in a session of its own:
  - T153, model Sonnet (T148 follows once its pull request merges):

    > Read PLAN.md and do the side card T153 Cleave's power move: the second strike half a second later (T141's gap between its two strikes 0.15 → 0.5 s). One task, then open a pull request and stop.

  - T148, model Sonnet, only after T153's pull request has merged (both change `data/skills.gd` and `SKILLS.md`):

    > Read PLAN.md and do the side card T148 The sailors leap at your target (the sailors within 3 tiles of the foe you strike leap beside it). One task, then open a pull request and stop.

  - T149, model top model (T150a–T150c follow it one at a time):

    > Read PLAN.md and do the side card T149 The townsfolk, monsters and animals at 2x (every non-hero character set rendered at 2x in full colour, the web build held). One task, then open a pull request and stop.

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

- **Which cards.** At Gate 16: T153 (Cleave's half second), then T148
  (the sailors), and T149 (the townsfolk, monsters and animals at 2x),
  then T150a, may run beside the main line (T142–T147). T150b and T150c
  (owner, 2026-12-17: "run them in parallel") start once the owner has
  passed T150a's draft, each in a session of its own, beside T150a's
  full render and each other; the owner's message starting the session
  is that word. Their pull requests merge one at a time ("Every
  character at 2x": the sprite layouts). T153 and T148 both touch
  `data/skills.gd` and `SKILLS.md`, so they run one after the other,
  T153 first (the smaller); no
  main-line card lists those files or `crew.gd` and `update_thrall`, which
  T148 touches; T149–T150c touch `render_chars.py`, `sprites/` and
  `data/sprites.gd`, and `render_chars.py` writes no `data/props.gd`, so
  they may render while a main-line art card does. `CLAUDE.md` and
  `tools/style_ledger.json` may conflict: "One merge at a time". Other
  render cards still run one at a time ("Art cards"). A gate may mark cards that can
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
14's line, Gate 14's note, the skills (T121–T127), Gate 15's line, Gate
15's note and fixes (T139, T140, T139b), the dungeons rebuilt (T132–T138,
T141, T107b–T107d) and Gate 16's line are in `PLAN_ARCHIVE.md`.
T31 (forge glow) is a tweak: the owner sets the light in the dev menu
(Lights tab) and pastes the Copy lines into a tweak session. T32 (people
at home) waits in Later until after the slice (owner, Gate 8).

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

### The dungeons' character (owner, Gate 16)

Owner, after playing both dungeons: the size, the monsters and the kiting
pass, but the floors "need more character": all four of more landmark
rooms, set pieces in the runs, light and mood, and the floors' shapes;
then a test of a floor falling toward its way down. T132–T138 (the
dungeons rebuilt) and Weatherby's Gate 14 findings on the walls are in
`PLAN_ARCHIVE.md`.

Every card here:
- follows "Places made for the camera" (each floor's shots go to the
  Surveyor) and "Art cards" where it is one;
- keeps what the owner passed: 150×150 floors, runs 2–6 wide, the packs
  and the gauntlets, the five monster kinds;
- keeps the floors generated by `tools/gen_dungeon.py`; the boss chambers
  and the landmark rooms stay hand-made.

- [ ] **T142 Each floor its own shape** — model: top model (budget 60) — `sketch` (the Surveyor)
  - Why: owner, Gate 16, "Shape of the floors". Every floor is one grammar
    today (T133's rooms with three lobes, runs 2–6 wide, ragged edges), so
    the seven read as one generator.
  - `tools/gen_dungeon.py`: a `"shape"` in each floor's spec in `FLOORS`,
    so the floors read apart as T136's looks do. Rec.:

    | Floor | Shape |
    |---|---|
    | the Upper Runs | burrows: narrow winding runs (2–3), small round dens, many short dead ends |
    | the Deep Runs | wide tunnels and one great ash cavern, its roof held up by rock islands (each ≥ `ISLAND_MIN`) |
    | the Cinder Galleries | worked galleries: long, nearly straight halls with side bays and cross-cuts (the one floor where straight reads right) |
    | the Barrow Passage | a winding way between square burial chambers cut off it |
    | the Ossuary | narrow halls in a loose grid, cross-shaped rooms |
    | the Drowned Crypts | crypt rooms half under water, joined by causeways between the pools |
    | the Sunken Nave | one long flooded nave with an aisle either side (left open for T144's columns), side chapels |

  - Keeps: the size, the path target, runs never under 2 wide, the packs
    and the gauntlet, `MIN_WALL`, `ISLAND_MIN`, `thicken`, `bone_ends`,
    T136's clutter, T137's landmarks (stamped after), stairs at a room's
    far end.
  - The way down reads: the gauntlet's last stretch opens into the room of
    `>`, its stair piece facing the way in.
  - Draft: each floor zoomed out (`floor_shots.gd`) and one route at 1:1 on
    three of them, 1920×1080, `tools/mockups/t142_floors.png`; the Surveyor
    ("a dungeon floor: cross it, kite past packs, find the way down"), then
    the owner.
  - Test: `floors.gd` (as today, with `surveyor_rules`, `walls_laid`,
    `landmarks_placed`), `dungeon2.gd`, `playthrough.gd`; `perf_render.gd`
    within budget; all tests pass.
  - Files: `tools/gen_dungeon.py`, `data/dungeons.gd`,
    `tools/mockups/floor_*.png`, `tools/mockups/t142_*.png`,
    `tools/tests/floors.gd`, `CLAUDE.md`.

- [ ] **T143 Set pieces in the Warrens' runs** — model: top model (budget 90) — `final`, an art card
  - Why: owner, Gate 16, "Set pieces in runs" (offered: collapsed arches
    across a run, fallen beams, bone niches in walls, a bridge over a
    chasm).
  - Rendered one-offs along the runs (not in rooms), each floor its own.
    Rec.:
    - the Upper Runs: a curtain of roots hanging over a run's way (walked
      through, under the see-through window);
    - the Deep Runs: a shored run, timber props, and a fallen beam across
      it (T137's "fallen beams");
    - the Cinder Galleries: a chasm across a gallery crossed on a plank
      bridge (`'p'` tiles, as the island's boardwalk); the floor's edge that
      faces the camera falls away in a rendered face into black
      (`render_rocks.py`, new `drop_*` pieces: a wall kit face whose top is
      the floor's lip);
    - every floor: the near (down-screen) side of a run gets a broken lip
      (rubble, a ragged edge into the black; T135's Weatherby note: "a
      straight cut to black"), and the runs' join stones vary, a taller
      chunk now and then (T134's and T135's notes);
    - the Warrens' doors less warm (T134's note: saturation 0.28–0.33
      against the Yes row's 0.22–0.28).
  - `gen_dungeon.py` places them (`SET_PIECES`, its own rng, so the floors
    are unchanged), on the way or beside it, never closing a path.
  - `tools/gym_dwall.py` reads each dungeon's own dir (T136's line: its
    Hollow half draws nothing).
  - The target panel, a draft, the art check, Weatherby, the Surveyor (set
    in a floor), then the owner. Full set here (a dungeon wall piece ~22 s,
    a prop ~1–4 min).
  - Test: `floors.gd`: each set piece placed, a way from `<` to `>` still
    runs; all tests pass.
  - Files: `tools/render_rocks.py`, `tools/render_props3d.py`,
    `tools/gen_dungeon.py`, `tools/gym_dwall.py`, `data/dungeons.gd`,
    `data/props.gd`, `tiles/warrens/`, `tools/style_ledger.json`,
    `tiles/CREDITS.md`, `tools/tests/floors.gd`, `tools/mockups/t143_*.png`,
    `CLAUDE.md`.

- [ ] **T144 Set pieces in the Hollow Deep** — model: top model (budget 90) — `final`, an art card
  - T143's way, for the Hollow Deep's four floors. Rec.:
    - the Barrow Passage: a carved lintel over a passage (T137's), grave
      slabs stood against the walls;
    - the Ossuary: bone niches in the walls, floor to roof, as wall kit
      pieces (`dwall_hollow_niche_*`; T136's and T137's "not done");
    - the Drowned Crypts: the coffins reworked (`render_props3d.py`
      `coffin`: T136's Weatherby "boxy", flat 45–47%; the owner dropped them
      at T136's draft 2), and the salt crust under the art check's flat
      limit (37% against 30%);
    - the Sunken Nave: columns down the nave's aisles (T142 leaves them
      room), fallen ones lying in the water, drowned pews;
    - the near lip and the join stones as T143's.
  - Files: T143's, with `tiles/hollow/` and `tools/mockups/t144_*.png`.

- [ ] **T145 More landmark rooms** — model: top model (budget 80) — `final` (the Surveyor; Weatherby for new pieces)
  - Owner, Gate 16, "More landmark rooms": at least two on every floor.
    Today five (one each on the Deep Runs, the Cinder Galleries, the Barrow
    Passage, the Ossuary and the Drowned Crypts; none on the Upper Runs or
    the Sunken Nave), so nine more: two each on the Upper Runs and the
    Sunken Nave, one each on the other five.
  - T137's way (`LANDMARKS`: side branches; a chest, an elite or a line of
    lore in STORY.md's voice; fixed torches), built from T143's and T144's
    pieces. Each has a purpose the player reads at once. Rec. (the session
    names them, nothing of Mir's): an abandoned dig with its tools, a
    shaft of daylight through a collapse (the Upper Runs); a smelter gone
    cold (the Cinder Galleries); a bell fallen through the floor, the
    drowned church's altar (the Sunken Nave).
  - T137's open points: the Foxes' Hearth's fire and the Fallen Gallery's
    collapse read only faintly at 1:1 (make them read); an opened chest
    gets its own sprite (`coffer` with its lid up, both tints).
  - Draft: the nine rooms from the game camera at 1920×1080
    (`tools/mockups/t145_draft.png`); the Surveyor, Weatherby for new
    pieces, then the owner.
  - Test: `floors.gd` `landmarks_placed`: at least two a floor, each
    reached from `<`; all tests pass.
  - Files: `tools/gen_dungeon.py`, `data/dungeons.gd`, `landmarks.gd` (the
    opened chest), `tools/render_props3d.py` (one-offs, the opened chest),
    `data/props.gd`, `data/items.gd` (the rolls), `tiles/warrens/`,
    `tiles/hollow/`, `tools/style_ledger.json`, `tools/tests/floors.gd`,
    `tools/mockups/t145_*.png`, `CLAUDE.md`.

- [ ] **T146 Light and mood below ground** — model: top model (budget 70) — `final`
  - Owner, Gate 16, "Lighting and mood" (offered: stronger torch pools on
    the walls, glowing seams, drips, mist, each floor's light more
    distinct).
  - Torches: a rendered iron sconce on the wall piece
    (`render_props3d.py`, lit from above), its flame at a height that reads
    on the 2.3 m pieces, and a warm pool of light on the stone round it
    (T135's Weatherby note: "small and low ... no sconce or warm pool";
    `main.gd` `Torch`, T136's `"torch_height"`).
  - Each floor's light its own, pushed past T136's looks (`gen_dungeon.py`
    `*_LOOK`: ambient, torch colour and radius). Rec.: the Upper Runs dry
    and warm; the Cinder Galleries' seams glowing red through the dark;
    the Hollow Deep cold; the Crypts' and the Nave's water throwing a faint
    moving shimmer.
  - The air: drips falling from the roof on the wet floors (a ring on the
    water; today's drip sounds at the same spots), dust motes in torch
    light, a low mist over the Crypts' and the Nave's water; CPU
    particles, a few a screen.
  - The way down lit: a light at each `>` and `<`, so the stair door reads
    from a screen away (T134's note: the stair doors small and dark, the
    flight barely legible).
  - The Hollow's stone lifted off the void (T135's note: a rim light or a
    lighter `"rock_tint"`).
  - From the Parking lot: T118's fire on the glow layer over a near wall's
    top, checked against the 2.3 m pieces (T135's line), and fixed if it
    shows; the dark vertical bars in wall pieces round the hero's
    see-through window (T136's line).
  - Draft: a room and a run on four floors (each dungeon's first and last)
    at 1920×1080, `tools/mockups/t146_draft.png`; the art check, Weatherby
    (the sconce and the light), then the owner.
  - Test: `perf_render.gd` within budget (draw calls < 400); `dungeon2.gd`
    (each floor darker than the one above, T73's rule, or the rule changed
    in the Log); all tests pass.
  - Files: `main.gd` (`Torch`), `world.gd` (torches, glows, lights),
    `lighting.gdshader`, `see_through.gdshader`, `tools/gen_dungeon.py`,
    `data/dungeons.gd`, `tools/render_props3d.py` (the sconce),
    `data/props.gd`, `tiles/warrens/`, `tiles/hollow/`,
    `tools/style_ledger.json`, `tools/tests/dungeon2.gd`,
    `tools/mockups/t146_*.png`, `CLAUDE.md`.

- [ ] **T147 A floor that falls to its way down (a test)** — model: top model (budget 70) — `sketch` (a test the owner judges at Gate 16b)
  - Owner, Gate 16: "Including topology later will vastly improve the feel
    aslo. Moving down towards next doorway." Asked when: "v0.1, a test
    first".
  - One floor (rec. the Deep Runs, `warrens_2`) gets `"heights"`
    (`elevation.gd`, `gym_hills`' test system): the floor falls from `<` to
    `>`, about 4–6 m in all, so the walk to the way down is a walk down.
  - Today's limits (CLAUDE.md's `elevation.gd` line): every rise toward +x
    or +y under `CAP_M` (0.6 m) a tile; the wall pieces stand on flat pads
    only; a raised edge shows the void past it. Rec.: rooms and dens flat,
    each a step below the one before it on the way; the runs between them
    ramps; each wall piece set at the height of the floor in front of its
    middle tile, a ramp's walls runs of 2 stepped down a piece at a time.
    The session tries it in a gym first (`gym_slope`: a ramp between two
    rooms) and says in the Log what reads and what doesn't.
  - Taps still find the tile under them (`hills_preview.gd`'s "PASS
    taps"); monsters and the hero walk the slope (the lift is in
    `grid_to_screen`; paths unchanged).
  - Shots: the floor zoomed out and its way down at 1:1, 1920×1080,
    `tools/mockups/t147_slope.png`; the Surveyor once.
  - At Gate 16b the owner decides: every floor (a card), or v0.2 with the
    heights.
  - Test: `floors.gd` and `playthrough.gd` pass on the sloped floor;
    `perf_render.gd` within budget; all tests pass.
  - Files: `tools/gen_dungeon.py` (the heights), `data/dungeons.gd`,
    `elevation.gd`, `world.gd` (`place_rocks` at a height), `data/gyms.gd`
    (`gym_slope`), `tools/tests/floors.gd`, `tools/mockups/t147_*.png`,
    `CLAUDE.md`.

- [ ] **T148 The sailors leap at your target** — model: Sonnet (budget 40) — `sketch` — may run beside the main line ("Side by side"), after T153's pull request merges
  - Owner, Gate 16: "Drowned captain works well. I would like the the
    sailors to leap at a target I attack." Asked which: "Only nearby
    sailors leap".
  - Today (`main.gd` `update_thrall`): a sailor walks to the nearest foe
    within 4 tiles of the hero and strikes whatever stands beside it.
  - When the hero strikes a foe or casts at one (`hero_hit_monster`,
    `use_ability`'s target), every standing sailor within 3 tiles of that
    foe leaps onto the nearest free tile beside it (a quick arc, ~0.35 s,
    a puff of dust where he lands: `fx.gd`'s `smoke_puff`, no new art) and
    strikes it next. One already beside it turns to it. The rest keep
    fighting what they're on. The Captain keeps his place and his taunt.
  - A sailor leaps at most once every 2 s, so a flurry of strikes doesn't
    keep the crew in the air.
  - `SKILLS.md`: section 4's Captain row says the sailors leap; the model
    (`tools/balance.py`) does not weigh movement, one sentence in section 9
    says so. `data/skills.gd`'s text says it too.
  - From the Parking lot: `SKILLS.md` section 7's leech for the Duellist
    and the Drowned Lord (1.5% and 0.7%) agrees with section 9's table
    (`balance.py --md`: 2.3% and 1.1%); `builds.gd`'s fights are seeded,
    so the Drowned Lord's 400 s flake (T132, run 502) can't hide. Its
    cause was found and fixed on 2026-12-16 (the Captain's taunt dragged
    the boss past its leash; `disengage` now walks a foe home, `gym_arena`
    has `"leash": 99`): the seed stays, so a slow start tile shows.
  - Test (`classes.gd`): with the Captain and three sailors up, the hero
    strikes a foe: the sailor 3 tiles from it leaps beside it, the one 5
    tiles off does not, the Captain does not move; a second strike within
    2 s leaps no one; `builds.gd` passes the Drowned Lord; all tests pass.
  - Images: the sailors landing round the hero's target, viewed once.
  - Files: `crew.gd`, `main.gd` (`update_thrall`, the strike's hook),
    `fx.gd` (the leap, if not in `crew.gd`), `data/skills.gd`, `SKILLS.md`,
    `tools/tests/classes.gd`, `tools/tests/builds.gd`, `CLAUDE.md`
    (`crew.gd`'s line).

### Cleave's half second (owner request, 2026-12-15)

- [ ] **T153 Cleave's power move: the second strike half a second later** — model: Sonnet (budget 20) — `sketch` — may run beside the main line ("Side by side"), never at the same time as T148 (both change `data/skills.gd` and `SKILLS.md`)
  - Owner, 2026-12-15: "A card is needed for the sellsword, the double lightning animation is too fast,
    make it half a second." The owner named no place; it was written as T142 before Gate 16, but the gate
    was played and reviewed first (PR #239, which gave T142 to the floors' shapes), so it is T153, a side
    card, and Gate 16b's play sees it.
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

### Every character at 2x (owner, Gate 16)

Asked at Gate 16, since T138's sets went from "dull and low resolution" to
passing once rendered at 2x and kept in full colour: "Yes, all of them".
61 sets: 15 in town (barkeep, the six drinkers, farmer, gravedigger,
merchant, pianist, sentry, townsfolk, townsfolk_f, warden), three monsters
(the Drowned, Bones (`skeleton`), the many-tailed fox), five animals
(boar, hare, hind, rook, stag), 24 heroes (`hero_<class>_<g>_<look>`), 8
weapons (`hero_w_<g>_<weapon>`) and 6 start-screen figures. The recoloured
kinds (the trainers, the boatman, the Captain and his sailors) follow
their sets.

Every card here:
- renders at `"super": 2` (T138's `shrink`) and keeps full colour
  (`meta.json` `"full"`, so `pack_sprites.py` doesn't cut it to 256);
- takes the passed set as its target (no target panel; "Art cards");
  its draft is a set beside today's at 1:1 in the game;
- renders here, never on Kaggle (the table), in background commands under
  2 hours; files the ledger;
- may run beside any other card, render cards too: `render_chars.py`
  writes no `data/props.gd` (the reason "Art cards" runs renders one at a
  time).

T150a, T150b and T150c run in parallel (owner, 2026-12-17), one class a
session, each branch from `main`. Their pull requests meet in three files:
- `data/sprites.gd` holds every set's layout on one line (`const SPRITES
  := {...}`; the part after `:=` is JSON), so any two of the three
  conflict there and "keep both sides" can't work line by line. Combine
  it set by set: during the merge, read `git show :1:data/sprites.gd`
  (the base), `:2:` (this branch) and `:3:` (`main`), and take each set
  from the side that changed it (only this card's class from this
  branch, and the other classes from `main`). Write it back in the same
  form on one line, and check that every set in `sprites/` has an entry.
  No re-render or re-pack is needed;
- `tools/render_chars.py` (each class's 2x list and `GROUPS` entry, on
  the same lines) and `tools/style_ledger.json`: keep both sides;
- the web build: T149 left it at 123 MB (run 544), with T149's target of
  132 MB for all three classes. Each card's record gives its own growth
  over the build it merged onto. The card merged last checks all three
  together are within 132 MB; if not, its record says by how much (a
  Parking lot line).

- [ ] **T149 The townsfolk, monsters and animals at 2x** — model: top model (budget 70) — `final`, an art card — may run beside the main line
  - `render_chars.py`: `"super"` works only in `render_animal` today (T138);
    the human stage (the townsfolk, the Drowned, Bones, the heroes) takes
    it too.
  - The 23 sets of town, monsters and animals above. The Ashen Fox and
    Barrow Bones get rare versions their elites draw (T138's `growths` and
    `"elite_set"`; Parking lot), so every dungeon kind has one.
  - **The web build** (132 MB at T138, whose eight sets in full colour
    added ~18 MB; all 61 would add ~140). Rec.: the web copy imports
    `sprites/` lossy (`build.yml`'s web step: `compress/mode` 1, WebP, for
    `sprites/` only), judged beside lossless at 1:1 in the web build (one
    shot). Target: the web build no larger than 132 MB once T150c is in.
    The APK's import (VRAM-compressed) is unchanged, and so is texture
    memory.
  - Draft: `townsfolk` and `skeleton` at 2x at 8 samples beside today's at
    1:1 in the game, 1920×1080, `tools/mockups/t149_draft.png`; the art
    check, Weatherby, then the owner. Full set here: 25 sets (time one and
    put it in the table; a set was ~10 min at 1x).
  - Test: `perf_render.gd` within budget; `screenshots.gd` and
    `t138_shots.gd` run; all tests pass; the Quartermaster's web build line.
  - Files: `tools/render_chars.py`, `tools/pack_sprites.py`, `sprites/`,
    `data/sprites.gd`, `data/monster_types.gd` (the two `"elite_set"`s),
    `.github/workflows/build.yml` (the web copy's import),
    `tools/style_ledger.json`, `tools/mockups/t149_*.png`, `CLAUDE.md`.

- [ ] **T150a The Sellsword at 2x, and the weapons** — model: Sonnet (budget 35) — `final` — after T149, beside the main line
  - T149's way for the heroes, a class a session (about 3–4 hours of
    renders here each: a hero set is 776 frames, ~10 min at 1x): the
    Sellsword's eight sets, its two start-screen figures and the eight
    weapon sets (`hero_w_*`, worn by every class).
  - Draft (T150a only): `hero_sellsword_m_leather` at 2x beside today's at
    1:1 in the game and on the start screen; Weatherby, then the owner. Its
    yes holds for T150b and T150c, and lets them start beside T150a's full
    render (owner, 2026-12-17).
  - Test: `screenshots.gd` (`s_start`), `perf_render.gd`; all tests pass;
    the web build as "Every character at 2x" says.
  - Files: `tools/render_chars.py` (only if a set needs it), `sprites/`,
    `data/sprites.gd`, `tools/style_ledger.json`, `tools/mockups/t150_*.png`.

- [ ] **T150b The Ashcaller at 2x** — model: Sonnet (budget 35) — `final` — once the owner has passed T150a's draft, beside T150a and T150c
  - T150a's way: the Ashcaller's eight sets and two figures. No draft of
    its own (T150a's yes holds); the weapons are T150a's.
  - Its 2x list in `render_chars.py` from `main` (T150a's may not be
    merged yet); merging as "Every character at 2x" says.

- [ ] **T150c The Saltbinder at 2x** — model: Sonnet (budget 35) — `final` — once the owner has passed T150a's draft, beside T150a and T150b
  - T150a's way: the Saltbinder's eight sets and two figures. No draft of
    its own (T150a's yes holds); the weapons are T150a's.
  - Its 2x list in `render_chars.py` from `main` (T150a's may not be
    merged yet); merging as "Every character at 2x" says.

- [ ] **GATE 16b** — the owner plays the dungeons again from a new save
  (the Dev menu to skip ahead). Play notes:
  - does each floor read as a place of its own: its shape, set pieces,
    landmarks and light;
  - the sloped floor (T147): every floor, or v0.2;
  - the sailors leaping at your target;
  - the characters at 2x (the heroes, the townsfolk, Bones, the Drowned,
    the animals), and the web build's load time on the phone's browser;
  - Cleave's power move with T153's half second between its strikes:
    readable now?
  - Salt Charm's power move (T152): does the stepped turn read as a spin,
    or should T150c render a `Spin` clip? And a foe drawn past its leash
    walking home (2026-12-16's fix): fair, or does it read as a bug?
  - if there is time: how long from a new save to Old Ember dead without
    the Dev menu (a first measure of v0.1's length).

### The Saltbinder's charm and the pool (owner request, 2026-12-15)

- [x] **T152 Salt Charm's power move flung round in a spin; the pool's landing ends the walk** — model: Sonnet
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
(T132–T138) first, so after Gate 16; Gate 16 (owner, "Dungeons first"): the
dungeons' character (T142–T147) first, so after Gate 16b, with T151 before
it. What the map holds today (measured on
`data/world_saltmere.gd`, 8 directions, 0.18 s a tile): the river is
9-19 s from the gates and meets the sea at x 220, 50 tiles east of the
town; the road north reaches the river meadows in ~60 tiles, so no point
in them is 30 s away; the Warrens' mouth is 163 tiles (29 s).

- [ ] **T151 Room in Saltmere for the valley and the mill** — model: top model (budget 50) — `sketch` (nothing on screen changes)
  - Why: since the review of the reviewers the Quartermaster also judges a
    2400×1080 phone, and Saltmere's areas are ~83–93 MB there (CI's
    62–72 MB at T138's run 532, plus ~21 MB of screen buffers): over its
    80 MB WARN, against the 100 MB limit. T115's valley and T116's mill
    add to Saltmere.
  - Rec. (T132's Parking lot lines):
    - Saltmere's 12 ground layers (9 MB of RGBA8 made at run time,
      `world.gd` `build_splat`) as a pre-imported, VRAM-compressed
      `Texture2DArray` per map (~2–3 MB); the wall and decal atlases the
      same way if they show in `perf_render.gd`'s listing;
    - the town's NPC sheets (~1.5 MB) that stay loaded in the dungeons:
      find what holds them;
    - `tiles/saltmere/cave_mouth.png` (`gen_props.py`'s, replaced by
      `tall_cave`, REVISE in the ledger): deleted if nothing loads it, and
      its ledger entry with it.
  - Target: Saltmere's areas at or under 80 MB on a 2400×1080 phone (the
    Quartermaster's phone column). If the savings fall short, the Log row
    says by how much, and T116 budgets the mill against what is left. The
    look unchanged (one side-by-side shot of the market at 1920×1080).
  - Test: `perf_render.gd` within budget; all tests pass; the Quartermaster
    recorded.
  - Files: `world.gd` (`build_splat`), `ground.gdshader` (if the array's
    format changes it), a script in `tools/` that builds the arrays (if
    they are pre-built), `tiles/`, `tools/style_ledger.json`,
    `tools/tests/perf_render.gd`, `CLAUDE.md`.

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
  - Gate 16: renders at `"super": 2` in full colour, as T149 does every set.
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
  none reported at Gate 14 or Gate 16): free at most one sector a frame, as builds are (on a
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
  2026-12-04; Gate 13d: "Bring in, park the rest"; Gate 16, of the
  dungeons: "Including topology later will vastly improve the feel aslo.
  Moving down towards next doorway": T147 tests one floor falling to its
  way down, and Gate 16b decides whether every floor follows in v0.1): the test maps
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

Cleared at Gate 16. Its lines went to cards or were closed:
- **To cards:**
  - T138's web build (115 → 132 MB), the other sets at 1x and cut to 256 colours, the Ashen Fox's and Barrow Bones' elites with no rare render: T149–T150c;
  - T137's faint hearth and collapse, the chests that look the same opened: T145; its lintel, beams and niches: T143–T144;
  - T136's coffins, salt crust and the Ossuary's niches: T144; `gym_dwall.py` reading only `warrens/`: T143; the dark bars round the see-through window: T146;
  - T135's Weatherby notes: the near side's straight cut and the evenly recurring join stones (T143–T144), the small low torches and the Hollow's near-black stone (T146); T118's fire over a near wall's top: T146;
  - T134's notes: the warm doors and the even bands of rubble (T143), the small dark stair doors (T146);
  - T132's Saltmere ground layers, the town sheets held in the dungeons and T107d's `cave_mouth.png`: T151 (with the Quartermaster's phone WARN on Saltmere, T139b's line);
  - T132's `builds.gd` flake and T139b's leech numbers in `SKILLS.md` section 7: T148.
- **Closed:**
  - T138's eight sets HELD: the owner passed them ("All pass"), filed PASS;
  - T138's Brine Crawler glint: passed with the set;
  - T136's webs: Weatherby's "a drawing", not brought back;
  - T132's 1280×720 measure: the Quartermaster judges a phone since the review of the reviewers;
  - T107d's `tall_cave`: the owner keeps it ("Keep both as they are"), HELD with those words;
  - T107d's budget (~110 of 45): this gate's Log row.

Since Gate 16:
- T152, by reading, not tested: Cinder Step's `step_to` (and Rekindle's) and the drift salt, used mid-step, leave `start_step`'s tween drawing the hero on toward the old step's end, as the pool did; `halt_hero()`'s `step_tw.kill()` would fit.
- T152: walking up to a tapped foe ends a Cast clip in a swing, so Salt Charm's spin can stop short when cast on the way in (today's rule for every cast).
- 2026-12-16's CI fix: the leash's walk home is new behaviour players will see: a foe drawn past its leash turns its back and walks home (blows land, it doesn't answer) until within half its leash of home. Gate 16b's notes ask.

## Log

Older rows are in `PLAN_ARCHIVE.md`.

| Date | Task | Status | Tool calls | CI | Notes |
|---|---|---|---|---|---|
| 2026-12-16 | Owner request: merge `main` into the Gate 16 review (PR #239 conflicted) | DONE | ~55 | CI run 537 green (all 32 tests; the branch push built though its diff from `main` is docs only); the Quartermaster unchanged from T138 (worst 285 draw calls, 72 MB, ~92 MB on a phone: Saltmere's WARN, already T151's), not recorded (no card) | Owner: "What is next?", then "Yes please" to merging here. PR #239 (the Gate 16 review) conflicted with `main` in this file only: both gave T142 a card (PR #238 Cleave's half second, PR #239 the floors' shapes). Both sides kept: the floors keep T142; Cleave's half second is **T153**, a side card before Gate 16b (the gate was played without it), run before T148 since both change `data/skills.gd` and `SKILLS.md`; Gate 16's card dropped (its review is in), its Cleave note and T152's spin and the leash's walk home added to Gate 16b's notes; T148's card notes the Drowned Lord stall's fix. Folded in `side/` (four records; T152 ticked, three Parking lot lines). This pull request replaces PR #239. |
| 2026-12-16 | Owner request: the broken builds (CI run 534 on T152's PR #241: `builds` and `fx` red) | DONE | ~70 | Local `run_all.sh`: all 32 pass (`fx` under xvfb, real time); CI run 535 green | Two failures. **`builds`, Drowned Lord 15 "the boss fight stalled"** was not T152's: the same failure turned runs 498 and 517 red. A sweep of the fight from every start tile of `gym_arena` (210) stalled from 3 ((11, 9), (7, 12), (3, 14)): the Captain's taunt drags the boss across the arena 11 tiles from its home, past the leash (10), and every frame `disengage` healed it to full and the hero beside it engaged it again the same frame, so it could not be killed. A game bug (any foe drawn past its leash and fought there), not only the bot's. `disengage` now sets `homing`: it walks home and nothing (the hero beside it, a blow, the Captain's roar, the hero in aggro range) turns it back until it is within half its leash of home; healed once, blows on the way home stay. `floors.gd` checks it (fails on the old code). `gym_arena` has `"leash": 99`, so `builds.gd` weighs as `balance.py` does. Sweeps after: no stall from any tile, with the arena's leash or with 10 forced (there 3 tiles leash once, slowest 78 s against the median's 62). **`fx`, "he turns clockwise through his eight directions"**: `run_all.sh` runs `fx.gd` in real time, 5-10 frames a second on CI, so the 0.5 s spin showed 5 directions and the check wanted 6. It now reads the clip's 7 frames from `spin_facing` at the cast (the seven other directions, clockwise) and asks of the screen only a clockwise turn, at least two steps, once round to the target. |
| 2026-12-15 | T152 Salt Charm's power move flung round in a spin; the pool's landing ends the walk (side card) | DONE | ~55 | Local `run_all.sh`: all 33 pass (`fx` under xvfb); CI on the pull request | Card's model Sonnet; this session ran on a larger model. The card is on PR #240 (not yet merged): this branch merges its commit, so either pull request can merge first. `balance.py` (`cast` takes the rule: a `power` with `reach` strikes every live foe once, doubled): no build moves, all nine `fair` (Reaper 1.14, Anvil 0.99, Duellist 0.92, Sniper 1.02, Pyre 1.12, Battle-mage 0.88, Blight 1.06 (boss 50.1 s, pack 10.4 s), Tidewarden 0.86, Drowned Lord 1.06). The pool: `classes.gd`'s two new runs, played against the old `jump()`, found both suspects. Walking: the step's tween left him drawn at (5, 9) while he stood on the pool at (3, 5). Striking: the kept `attack_target` walked him back to the fox. `halt_hero()` fixes both; it also ends a swing in progress (`attacking`), so no strike carries over. `fx.gd`: in the spin case the hero stands still (no `attack_target`), because walking into the fox's reach ends the Cast clip in a swing (today's rule) and cut the spin short. Its facing check lets a slow frame skip one direction (`run_all.sh` runs `fx.gd` in real time); under `--fixed-fps 60` all eight show. One look: `fx.gd` mid-spin at 0.25 s, the Tithe ring turning in the power colour, a crystal leaving his hand, one in flight. |
| 2026-12-15 | Owner request (planning): Salt Charm's power move in a spin; the pool's landing | DONE | ~40 | None (`.md` only) | Owner: "The power move does double damage and sends salt out to any mob within 10 tiles. Will need a spinning cast animation for the attack. Will fit well with the rune circle", and the hero carrying a walk on after the Captain's pool jump. New card T152, before the river valley (T142–T151 are taken by PR #239, T142 also by PR #238), a side card. The power move stays doubled and strikes the target and every live foe within 10 tiles once each (no line of sight, as Flashfire). The spin is the Cast clip's 7 frames stepped through the eight directions, with the Tithe ring turning with him and a crystal to each foe, so no render (a rendered clip could ride with T150c if the gate wants it). The pool's fix is a `halt_hero()` called by `crew.jump()`, and its test finds the cause: the step's tween, or `attack_target`/`*_with` left set. `python3 tools/balance.py` on a copy: no build moves (the model's pack sees a power move only on its last foe; all nine `fair`). With five stacks carried into the pack, the Blight goes 8.1 → 3.5 s, against the Reaper's 3.8 and the Pyre's 0.6 in that weighing; with only the target doubled it would be 5.6 s. Reading the salt as doubled to every foe is this session's pick. |
| 2026-12-15 | Gate 16 review | DONE | ~45 | No check (docs and `tools/style_ledger.json` only); no Godot run (no game code) | Top model. **Step check:** `main` at T138's merge (#237); no side records; the only open pull request, #223 (T133's first copy, on the stale list), closed as the last "Next session" asked. **Owner:** the message carried no play notes, so three rounds of tap questions; the floors reached by the Dev menu. The floors' size ("Right size"), the new monsters ("All pass": T138's eight sets filed PASS) and kiting ("Yes, feels right") pass. The floors "need more character": all four kinds (more landmark rooms, set pieces in runs, light and mood, the floors' shapes), and "Including topology later will vastly improve the feel aslo. Moving down towards next doorway" ("v0.1, a test first"). The elites at the mouths and `tall_cave` stay ("Keep both as they are"; the cave HELD with those words). "Drowned captain works well. I would like the the sailors to leap at a target I attack" ("Only nearby sailors leap"); leech had no note. Every character at 2x: "Yes, all of them". Not timed (the Dev menu), no stutter reported. Order: "Dungeons first". **New cards:** T142 (each floor its own shape), T143 and T144 (set pieces, art), T145 (more landmarks), T146 (light and mood), T147 (a floor falling to its way down, a test), T148 (the sailors leap, Sonnet, a side card), T149 and T150a–c (every character at 2x, side cards), GATE 16b, then T151 (room in Saltmere on a phone, before the valley: the Quartermaster puts Saltmere at ~83–93 MB on a 2400×1080 phone). **Usage, T132–T141:** the code cards used ~405 calls of 325 (T139b 110 of 50 on a larger model than its card; T132 80 of 50; T141 55 of 35; T139 25 of 45, T140 30 of 40); the art cards ~800 of 470: T138 ~240 of 80 (ten drafts, the last five the owner's own rounds), T107b–T107d ~245 of 155 over three cards for the cave and the heaps (the cave still HELD), T134 ~140 of 90, T136 ~110 of 85, T137 62 of 60. Art cards past their third draft are the owner's choice ("One more round"); the new art cards are budgeted 80–90 and their Log rows count the owner's extra rounds apart. **Housekeeping:** the Parking lot cleared into the new cards or closed; Gate 15's note and fixes (T139, T140, T139b), the dungeons rebuilt (T132–T138, T141, T107b–T107d), Gate 16's line and their Log rows archived. |
| 2026-12-15 | Owner request (planning): Cleave's power move, the second strike half a second later | DONE | ~16 | None (`.md` only) | Owner: "A card is needed for the sellsword, the double lightning animation is too fast, make it half a second." New card T142, placed before Gate 16 (the owner named no place; the gate's play then sees it): T141's gap between the power move's two strikes 0.15 → 0.5 s (`data/skills.gd`, `tools/balance.py`, `SKILLS.md`, `power.gd`'s window and its `tick_strikes(0.6)`), nothing else; read as the gap between the strikes, not the marks' own speed. `balance.py` never reads the gap (both strikes land at once), so T141's verdicts should stand. Gate 16's play notes gain a line on it. "Next session" left as it is (an owner request never edits it): the next main-line message is T142's, not the Gate 16 review. |
