# Mir Reborn — build plan

Read this file at the start of every session, after CLAUDE.md. It says what to
build next and how much effort a session may spend. **Economy of usage is the
first priority: a small finished task beats a large unfinished one.**
Finished milestones and older Log rows are in `PLAN_ARCHIVE.md`. Do not read
it unless a card points you there (gate reviews may grep it).

**Where things are** (owner, 2026-12-17: the plan was split so a session reads only what its card needs,
and the mechanical steps became a script):

| File | Holds | Who reads it |
|---|---|---|
| `PLAN.md` (this file) | "Next session", how a session works, the usage, stop and end rules, the queue's order | every session |
| `plan/cards/<id>.md` | one card each: a header (Status, Line, Model, Budget, Kind, After, Read, Message), then the card as written; `group_*.md` what a group of cards shares | the session doing it |
| `plan/art.md` | Style, the Reviewers, Art cards, "A draft first" and the render-time table | art cards, a draft for a reviewer |
| `plan/places.md` | Places made for the camera | cards that lay out a place; the Surveyor |
| `plan/sessions.md` | Side by side, Side records, Tweaks, Owner requests, the effects side project | side, tweak and owner-request sessions |
| `plan/gates.md` | Gates, the v0.1 box, the slice, the web build, the latest gate's notes | gate reviews, planning |
| `plan/later.md` | Later, inside v0.1 and v0.2 | gate reviews, planning |
| `plan/log.md` | the Parking lot and the Log | gate reviews; written by `session.py finish` |
| `tools/session.py` | `start`, `finish`, `queue`, `new-id`, `tokens`, `fold`, `check`, `archive` (`--help`) | every session |

## Next session (the owner's instruction; rewritten at the end of every session)

- **Before starting:** merge this session's pull request (T191) once its CI check is green (never merge a red one).
  Then open the web build on itch.io (or, for the phone, Actions → Build Android APK → Run workflow on `main`, then install the APK from the `dev` release) and play for ten
  minutes from a new save, using the dev menu to reach anything far away. The two bosses are still foxes: their cards (T209, T210) may run before the gate or beside it.
- **Model:** top model
- **Paste this as the first message:**

  > Gate 19 review. Read PLAN.md and run the review. Open a pull request when done. My play notes: <owner fills in>

- **Side cards that may start now** ("Side by side", `plan/sessions.md`), each in a session of its own:
  - T209, model top model:

    > Read PLAN.md and do the side card T209 Vael, the barrow queen (the last boss is a drowned barrow queen crowned with antlers, no longer a big teal fox, with a claw, a slam and a fall of her own). One task, then open a pull request and stop.

  - T210, model top model:

    > Read PLAN.md and do the side card T210 Old Ember, the burnt vixen (the Den Mother is a great burnt vixen with seven charred tails, no longer the ordinary fox drawn big and red). One task, then open a pull request and stop.

## How a session works

1. The owner merges the last session's pull request **only if its CI check
   is green** (a red check means a broken test reaches `main`: PR #30 was
   merged red on 2026-11-16 and broke `shop.gd`). A pull request that
   changes only `.md` files (or `tools/` outside `tools/tests/`) has no check; merge it. If it is red, do not
   merge; start a fix session with "Read PLAN.md. CI on PR #<n> is red:
   fix only that, then open a pull request." Then the owner starts a **new
   session** on the model named in "Next session" above and pastes its
   message. One task per session, then stop (tweaks are batched; see
   "Tweaks", `plan/sessions.md`).
2. **Check you are in step before anything else:** `python3 tools/session.py start <id>`, with the card your
   message names. It fetches every branch, reads the queue and the cards from `origin/main`, and passes only
   if the card is the first open card on the main line (passing over STOPPED and HELD ones), or a side card
   whose `After:` cards are done and which stands before the first open `GATE`. It fails, and prints the two
   lines to tell the owner, if the card is neither, or if a side record, an unmerged branch or an open pull
   request already does it (T18 and T23 were each built twice on 2026-11-16, T51 on 2026-11-21 and T94 on
   2026-11-28 while their first pull requests waited). On a pass it prints the card's model, budget and what
   to read. Work from `origin/main`. **If it fails, stop without writing code** and tell the owner what it
   printed. The branches left unmerged on purpose are `STALE` in `tools/session.py`; a stale branch is
   added there, never left to be guessed. Never do a task that a Log line or a side record already reports
   as DONE, or that an open pull request already does: tell the owner to merge it.
3. Read your card's file, its group file and the files its `Read:` line names. Use the model named on the
   card. If you are a larger model than the card names, say so in one line and carry on.
4. Follow the usage rules. If a stop rule triggers, stop.
5. Finish with the end-of-session steps. A session that ends without an
   open pull request has not finished.

The owner does not plan tasks or answer design questions mid-task. The cards
already hold the decisions; where a card is silent, pick the simplest option
and note it in the log. The owner works from a phone only (no computer, no
Godot editor): everything they see comes through CI builds.

**A new card** (a gate or a planning request) gets its number from `python3 tools/session.py new-id`: the
next number unused on `main`, on every branch and in every open pull request (T121–T124 were given twice on
2026-12-10, T142 on 2026-12-15, and a ~55-call session merged the two). Its file is `plan/cards/<id>.md`,
with the header every card has (copy one; `Line: main` or `side`, `After:` the cards it waits on, `Read:` the
plan and rule files it needs, `Message:` one clause for "Next session"), and its line goes into the queue
below where it is placed. `python3 tools/session.py check` checks the queue and every card's header.

## Usage rules (apply to every task)

- **The card is the spec.** Read the whole card before writing code and
  build what it says, with its names and numbers. A deliberate departure is
  one sentence in the Log, not a surprise (T8 was built twice for this).
- **Scope.** Touch only the files the card lists, plus small hooks in
  `main.gd`. No refactors, no optimisation, no art, no "while I'm here" fixes.
  Put any idea or unrelated bug in the Parking lot as one line.
- **Reading.** Read this file, your card and what its `Read:` line names; other
  cards, `plan/log.md` and `plan/later.md` only if your card names them. Never read `main.gd` whole. `grep -n "^func " main.gd`, then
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
  reads. *Final*: held to the slice's look (see "The slice", `plan/gates.md`). Both are
  held to STYLE.md (see "Style", `plan/art.md`). Until Gate
  12d only work inside the slice could be final; the owner passed the
  slice there, so any art card may be `final` now.
- **The v0.1 fence.** No new maps, zones, building kinds or game systems
  outside the v0.1 box (`plan/gates.md`) (the gyms in T36 are test maps, not content).
  An idea outside it goes to Later under "v0.2" (`plan/later.md`), one line.
- **No subagents, no web search, no artifacts, no long explanations.**
  The exceptions (owner): Weatherby, the art lead, once per draft sheet,
  as "Style" says (2026-12-03; `plan/art.md`), and the Surveyor, once per draft of a
  place, as "Places made for the camera" says (2026-12-04; `plan/places.md`); the
  Geographer and the Joiner (2026-12-21), the Caulker (2026-12-23), and the Dancing Master,
  the Swordmaster and the Lookout (2026-12-25) likewise, once per draft they cover: see
  "Reviewers" (`plan/art.md`); and at a gate the blind look's two art leads (2026-12-28; `plan/gates.md`).
  **They are called by what the draft holds, not by the card's list** (owner, 2026-12-23): a draft that lays or reshapes
  land gets the Joiner whether its card names it or not. A fault a brief calls "known" goes with its count before and after,
  and the owner gets the same count ("A known fault is counted", `plan/art.md`).
- **Verifying.** Either run the headless playthrough locally with the output
  cut short (`… -s tools/tests/playthrough.gd 2>&1 | tail -15`), or push and
  read the CI pass/fail table. At most **3** verification runs per task.
- **Performance is frozen.** Do not measure or tune it unless CI's
  render_budget test fails or a card says so. The Quartermaster
  (`tools/budget.py`, on CI's summary page under "Budget") watches it:
  a WARN or GREW there is one Parking lot line for the next gate, never
  a fix inside the card.

## Stop rules (the brake on runaway usage)

Stop work at once if any of these happens:

- the same failure survives **2** fix attempts;
- the task has taken about its card's budget in tool calls (**40** where
  it names none) and is not at the verify step;
- the task needs a design decision the card does not cover and that is not
  trivially reversible;
- the task turns out to need large changes outside the listed files.

When stopping: commit and push what works (never leave the playthrough
broken — revert the broken part if needed), record it with status `STOPPED` and the
reason in one sentence (`python3 tools/session.py finish <id> --status STOPPED --reason "..."`),
and end the session. Do not try
another approach. The next gate review will resize the task.

## End-of-session steps

1. **Record it:** `python3 tools/session.py finish <id> --calls <n> --ci "<CI result>" --notes "<one sentence>"`
   (`--status STOPPED --reason "<one sentence>"` when stopped; `--side` on every session that is not the main
   line; `--parking "<line>"` once for each Parking lot line; run it again to replace the row once CI has
   read). The main line's run folds every record in `side/` on `origin/main` into `plan/log.md` (Log rows in
   date order, ticks, Parking lot lines) and deletes those files, sets the card's Status, adds the Log row,
   ticks the queue below from the card files, and prints a draft "Next session". A side session's `--side`
   writes its record `side/<date>-<id>.md` and sets its own card's Status (a card's file is its own, so this
   never conflicts); it never edits this file, `plan/log.md` or `tools/budget.json`. The Log row's notes
   are one sentence: the detail goes in the commit message and the pull request. The script adds the session's
   tokens, steps and model to the row itself; `--ci` says how many tries it took ("CI run 640 green, 1st try").
2. **CI.** If Godot was not run locally, CI is the only check: after opening
   the pull request (step 4), wait for the CI run on the pushed commit and
   read its pass/fail table before the final message. If it is red, fix it
   (this counts toward the 3 verification runs and the stop rules); never
   report DONE on a red or unread run. On a green run, the main line records
   the budget with the Log row ("Reviewers", `plan/art.md`):
   `python3 tools/budget.py --run <n> --record <card>`; a WARN or GREW in its
   report is one Parking lot line.
3. **The main line rewrites "Next session"** at the top from the draft `finish` printed (a side session
   leaves it alone; see "Side by side", `plan/sessions.md`):
   - a task: the model on its card, and a message of the form "Read PLAN.md
     and do the next task: <id and name> (<the card's `Message:`>). One
     task, then open a pull request and stop.";
   - a `GATE`: model "top model", "Before starting" tells the owner to open
     the web build on itch.io (or, for the phone, Actions → Build Android APK → Run workflow on `main`, then install the APK from the `dev` release) and play for ten
     minutes, using the dev menu to reach anything far away, and the
     message is "Gate <n> review. Read PLAN.md and run the review. Open a
     pull request when done. My play notes: <owner fills in>";
   - "Before starting" always begins by telling the owner to check that
     this session's pull request has a green CI check, then merge it (never
     merge a red one);
   - if this session STOPPED, add that and the reason to "Before starting";
     `finish --status STOPPED` marks the card's Status "STOPPED <date>, held for
     Gate <n>: do not start" (`--gate <n>`); the next card is then the one after it.
4. Commit, push to the session's branch, and **open a pull request to
   `main`**. This is a standing instruction from the owner and applies to
   every session, STOPPED ones too, whatever a general rule about not
   opening pull requests says: the pull request is the only way the ticked
   box reaches `main`, and without it the next session repeats the task.
5. Final message to the owner: what changed and the CI result in three lines
   at most, the pull request's link, then the "Next session" block copied
   word for word.

## Gates (in full: `plan/gates.md`)

A `GATE` line in the queue is a hard stop: do not start the card after it, and no side card after it
starts before that gate's review. At a gate the owner plays the web build (or the APK) and starts one review
session on the top model with their play notes. The review reads `plan/gates.md`, `plan/log.md` and
`plan/later.md`, re-sizes and re-orders cards, writes the next cards (`new-id`), clears the Parking lot, and
moves finished cards and old Log rows to `PLAN_ARCHIVE.md` (`python3 tools/session.py archive <ids>`). It
writes no game code.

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
T141, T107b–T107d), Gate 16's line, the dungeons' character (T142–T148),
Cleave's half second (T153), every character at 2x (T149–T150c), the
Saltbinder's charm and the pool (T152), Gate 16b's line, Gate 16b's fixes
(T154–T158), the land's heights (T161–T164, T166), the river valley and
the mill (T151, T115, T116, T104b), the Joiner's fixes (T167, T168), the
owner's four ideas (T128–T131), the power aura (T159, T160), the bug
hunt's fixes (T169–T171) and Gate 17's line are in `PLAN_ARCHIVE.md`.
T31 (forge glow) is a tweak: the owner sets the light in the dev menu
(Lights tab) and pastes the Copy lines into a tweak session. T32 (people
at home) waits in Later until after the slice (owner, Gate 8).

The order below is the queue. Each card's file holds its status (`python3 tools/session.py queue` prints
them); the ticks here are written from the card files by `session.py finish` and `check --fix`. The latest
gate's notes are in `plan/gates.md`; Later is `plan/later.md`.

### The land made clear (owner, Gate 17)

Shared rules: [`group_land_clear.md`](plan/cards/group_land_clear.md)

- [x] **T172** Fewer, taller steps
- [x] **T173** The rock kit's joints, ends and lids
- [ ] **T174** Rock cliffs for the blocks
- [x] **T192** Falls and rapids
- [x] **T175** The land past the map's edge
- [x] **T176** Light and high ground
- [x] **T163b** A north-Cornish coast, draft 2

### The water and the mill (owner, Gate 17)

Shared rules: [`group_water_mill.md`](plan/cards/group_water_mill.md)

- [x] **T177** Rivers with banks
- [x] **T178** Two small bridges: stone slabs and split logs
- [x] **T179** The packhorse arch and the trestle
- [x] **T180** The mill's water
- [x] **T194** The mill's house after the owner's photograph

### Beside them (side cards, Gate 17)

- [x] **T181** Your three choices, and rules that keep their word
- [x] **T182** Small bugs in the town and the panels
- [x] **T183** A busier road, a softer town round the room
- [x] **T184** The walkers' packs and the sentry's walk
- [x] **T185** All his salt turquoise
- [x] **T186** How long v0.1 is

### The phone first (owner, 2026-12-26: "Game is freezing and unplayable"; a side card)

- [x] **T200** Back through a door without the wait

### The feel of a fight (owner, 2026-12-26; side cards, two at a time)

Shared rules: [`group_feel.md`](plan/cards/group_feel.md)

- [x] **T195** The hero feels a blow
- [x] **T196** The whole phone, and the hero in sight
- [x] **T197** True wind-ups for the rest
- [x] **T199** The recoil's last faults
- [x] **T198** New weapons, and the swords the right way round

### The party (owner, 2026-12-27; side cards, in turn)

Shared rules: [`group_party.md`](plan/cards/group_party.md)

- [x] **T201** A party from the Tarred Gull
- [x] **T204** Death, and the run back
- [x] **T202** The party knows its trade
- [x] **T203** Dungeons made for four

### The salt chapel (owner, 2026-12-27; side cards, in turn)

- [x] **T205** The salt chapel on the tide line
- [x] **T207** The drowned in the pews
- [x] **GATE 18** the owner plays the land made clear, the coast, the rivers and bridges, and the mill

### The heroes' movement (owner, 2026-12-23; a side card)

- [x] **T193** Each class moves its own way: an investigation

### The bosses' own looks (owner, 2026-12-29 and 31; side cards, one at a time)

- [ ] **T209** Vael, the barrow queen
- [ ] **T210** Old Ember, the burnt vixen

### Light and crystals (owner, 2026-12-31; side cards, T212 and T213 in turn)

Shared rules: [`group_crystals.md`](plan/cards/group_crystals.md)

- [ ] **T211** The light he carries
- [ ] **T212** The great crystal in the salt chapel
- [ ] **T213** Crystals in the rocks at the dungeons' mouths
- [ ] **T214** Crystals down the floors
- [ ] **T215** The Hollow Deep's armour, with its own light

### Gear for the equipment window (owner, 2027-01-01; a side card, not beside another that draws figures)

- [ ] **T219** The first four helmets

### The party's abilities, as the reviewers left them (owner, 2027-01-01; side cards, in any order, T217 not beside another that draws figures)

- [ ] **T216** The hero found in the thick of it
- [ ] **T217** The Sellsword's own moves: the rush, the heavy blow, the brace
- [ ] **T218** Marks and effects that get lost

### The seams pass (owner, Gates 16b and 17)

Shared rules: [`group_seams.md`](plan/cards/group_seams.md)

- [x] **T187** Trees off their discs, litter and mounds
- [x] **T206** The town's wall, made again
- [x] **T188** Ground edges and shadows
- [x] **T189** The town's seams
- [x] **T190** The empty ground
- [x] **T191** The dungeons' seams
- [ ] **GATE 19** the owner plays v0.1 from a new save after the seams pass

### The ways out of Saltmere (owner, 2026-12-29; v0.2: held until the next map is added)

- [ ] **T208** The two ways out: a forest and a mountain pass
