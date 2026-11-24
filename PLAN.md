# Mir Reborn — build plan

Read this file at the start of every session, after CLAUDE.md. It says what to
build next and how much effort a session may spend. **Economy of usage is the
first priority: a small finished task beats a large unfinished one.**
Finished milestones and older Log rows are in `PLAN_ARCHIVE.md`. Do not read
it unless a card points you there (gate reviews may grep it).

## Next session (the owner's instruction; rewritten at the end of every session)

- **Before starting:** check that this session's pull request (T68, the new lands' sound) has a green CI check, then merge it (never merge a red one). T60 stays held for Gate 13. Then open the web build on itch.io (or install the APK from the `dev` release) and play for ten minutes, using the dev menu to reach anything far away.
- **Model:** top model
- **Paste this as the first message:**

  > Gate 13 review. Read PLAN.md and run the review. Open a pull request when done. My play notes: <owner fills in>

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

- **Which cards.** T64, then T64b, may run beside any of T59–T63 (they
  write only `tools/gen_world.py` and pictures, so not beside each other).
  Once T60 is ticked, T60b, T61, T62
  and T63 may run side by side (each touches its own functions, mostly in
  `world.gd`). The queue marks these cards; nothing else runs side by
  side unless a gate says so, and no card after a `GATE` starts before
  that gate's review.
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
  2026-11-23: the harbour and the crossroads market; T64b–T64c); the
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
(2026-11-23), with T90's lit door lanterns still to come: art cards
anywhere may be `final` now.

## Web build on itch.io

Set up by the owner (the steps are archived). Every green push of any
branch publishes to the owner's draft itch.io page, so a pull request can
be checked before merging; the top-left corner shows which build it is
(`v0.0.<run>`). Judge look, layout and feel there; judge speed on the APK.

## Task queue

Milestones 1–13, the Gate 11 fix, Gate 12 and its fixes (T82–T84), Gate
12b and its fixes (T85–T87), Gate 12c and its fixes (T88–T89) and Gate 12d
are in `PLAN_ARCHIVE.md`.
T31 (forge glow) is a tweak: the owner sets the light in the dev menu
(Lights tab) and pastes the Copy lines into a tweak session. T32 (people
at home) waits in Later until after the slice (owner, Gate 8).

Gate 12d, 2026-11-23 (no play notes in the message; five tap questions,
asked over 1:1 shots of the four houses and the plaza by day and by
night): the houses pass, after one small fix. The faded whitewash, the
few faint cracks and the L-shaped townhouses are right as they are (both
read as L shapes); the fix the owner picked is the door lanterns lit at
night (dark since T85, kept at Gate 12c): T90, with no gate of its own.
So the plaza and the slice pass: art outside the slice may be `final`
from now, held to the slice's look. Mir's scale starts after T90 (T59,
with T64 beside it). After the review the owner added: "the layout of the
market is too symmetrical" (the two townhouses face each other across the
plaza, the stalls and lamps stand in mirrored pairs, the well in the
middle): T64b re-lays the market with the town, and T64c builds it.

### Gate 12d fix — the door lanterns at night

Judge the look at **1920×1080**, what the phone shows (as T88–T89):
`xvfb-run -a -s "-screen 0 1920x1080x24" <godot> --resolution 1920x1080 …`.

- [x] **T90 Door lanterns lit at night** — model: Sonnet (budget 35) —
  `final`
  - Why: Gate 12d: the houses pass after one small fix, their door
    lanterns lit after dusk. T85's lantern glass is baked into the day
    render, so at night the lighting pass darkens it with everything else.
  - Which: the three daub houses, Netmender's Cottage (8, 58), Chandler's
    (8, 45) and Ropewalker's (34, 58). The smithy (22, 46) has its sign
    instead (`sign=True`: no lantern).
  - `tools/render_buildings.py`: `timber_house` keeps the lantern glass's
    centre (world space) where it builds the lantern (the "lantern on an
    iron bracket" lines). `render` projects it and the footprint centre
    (`cx`, `cy`, on the ground) with the scene camera
    (`bpy_extras.object_utils.world_to_camera_view`) and writes
    `"saltmere/lantern_<x0>_<y0>": [px, py]` to `ANCHORS`: the `bld_`
    anchor plus the difference, in the stored texture's pixels (× `S`).
    A `--lanterns` flag builds each `LOOKS` house's scene, writes only
    these anchors (merged into `data/props.gd` as a render does) and
    renders nothing, so no PNG changes. Run it once (`pip install bpy`).
  - `daynight.gd`: `build_glow(tile_pos, offset := LANTERN_OFFSET)`; the
    lampposts as today.
  - `main.gd`, small hooks:
    - `place_buildings`: a building with a `lantern_` anchor puts its
      glass at the footprint centre's screen point plus (lantern px −
      `bld_` anchor px) / stored scale, appends it to a new `door_lamps`
      (cleared with `lamps`), and adds `DayNight.build_glow(glass +
      Vector2(0, DayNight.LANTERN_HEIGHT), Vector2.ZERO)` to `actors`,
      `wall_nodes` and `lamp_glows` (so it fades in and out with the
      street lamps). Its holder sorts by that foot point, about 0.35 m in
      front of the wall; if the shot shows the glow cut by a slice's edge,
      move the holder down and the sprite up by the same amount.
    - `update_lights`: while `daynight.lamps_on()`, each door lamp is a
      light of radius 200 and strength 0.7, `DayNight.LAMP_COLOUR`,
      centred 40 px below the glass so its pool takes in the door and the
      ground in front (a street lamp is 300 and 0.9; the owner may tweak
      these later).
  - `tools/tests/screenshots.gd`: the four `h_*` spots again at midnight,
    `hn_8_58`, `hn_34_58`, `hn_8_45` and `hn_22_46` (`daynight.time =
    0.0`, put back to noon after); `CLAUDE.md`'s screenshot line names
    them.
  - Test: all tests pass; `tools/tests/interior.gd` also checks that
    Saltmere has three door lamps, each within 150 px of its house's door
    tile on screen, and that at midnight with the hero on Chandler's step
    `update_lights` sends a light at Chandler's lamp (the `lights` uniform
    holds one within 2 px of its screen point) and at noon none.
  - Images: `hn_8_45` and `hn_8_58` at 1920×1080 as one sheet, viewed
    once: the glass glows and a warm pool lights the door and the ground
    in front; by day nothing has changed.
  - Files: `tools/render_buildings.py`, `data/props.gd` (three `lantern_`
    anchors), `daynight.gd`, `main.gd` (`place_buildings`,
    `update_lights`, the `door_lamps` list), `tools/tests/interior.gd`,
    `tools/tests/screenshots.gd`, `CLAUDE.md`.

### Mir's scale: the engine (owner, 2026-11-21)

Owner, 2026-11-21, after two rounds of options: "I want this area to be as
much like Mir as possible." Saltmere becomes one seamless 256×256 province
round the town (about 10× today's land), built the way Mir's client worked:
the whole map is data, only the ground round the hero is built, and only
the monsters near you exist. Both dungeons go down in floors to a boss
chamber at the base: "Something that Mir did well was have a higher
concentration of mobs near the entrance to the next floor. One of the
fundamental feels of the game was kiting to get past mobs to navigate
dungeons." Four tap answers: rewrite the v0.1 box (done), start after
Gate 11, 256×256, write the cards. Other zones (v0.2) may join their land
in other ways (Later).

Today's engine, measured 2026-11-21 (Godot 4.7.2 on a desktop; Saltmere's
rows tiled 2×2 to 4×4, town and all, so pessimistic; a phone is several
times slower):

| Saltmere | Load | Walking, per frame | Plaza draw calls | Memory |
|---|---|---|---|---|
| 80×80 | 0.18 s | 1.7 ms | 320 | 74 MB |
| 160×160 | 0.53 s | 3.6 ms | 700 | 115 MB |
| 240×240 | 2.0 s | 6.6 ms | – | 182 MB |
| 320×320 | 4.9 s | 10.8 ms | 2,150 | 277 MB |

Off-screen ground, props and shadows cost no draw calls; all the growth was
every portal's rings and label (`draw_fx` and `_draw_overlay` draw them
map-wide). 3.0 s of the 320×320 load was `build_block_shadows`
(`wall_nodes.has()` and `move_child` for every shadow: quadratic).
Saltmere reloads each time the hero leaves an interior or a dungeon, so its
load time is felt often.

Ordered at Gate 11 (owner: characters first): these cards start after
Milestone 13 and Gate 12 (Gate 12: the plaza first; Gate 12c: the houses
first, nothing beside them; Gate 12d: one small house card first; so after
T90), and their gates are 13 and 14. The engine comes first: it changes nothing on screen. Side by side
(owner, 2026-11-22; see "Side by side"): T64 and then T64b beside T59–T63, and T60b,
T61, T62 and T63 together once T60 is ticked. Gate 12c split T60's
monsters off into T60b (T60 was the largest card in the queue).

- [x] **T59 The map code in its own file** — model: top model (budget 40
  tool calls) — `sketch`
  - Why: the next cards rebuild how maps load, and they can't name their
    functions within the 400-line reading limit while the map code is
    spread through `main.gd` (3,563 lines at Gate 11). Later's "Split
    main.gd", the map part only.
  - New `world.gd` (preloaded like `hud.gd`, made in `_ready` as `world`,
    with `world.g = self`) takes `load_map` and what it builds with:
    `ground_at` to `build_door`, `place_buildings` to `add_ground_shadow`,
    `build_water` to `draw_decals`, `load_theme`, `build_decal_atlas`, and
    the classes `WallBlock`, `FaceDecal`, `Chunk`, `DoorBeam`, `DoorPost`.
    Helpers the actors also use (`tile_rand`, `diamond`, `shadow_xform`,
    `make_shadow`, `add_actor_shadow`, `sync_actor_shadows`, …) stay in
    `main.gd`. Map state stays on main (`wall_nodes`, `props_by_tile`, …)
    so tests that read `g.<var>` keep working; `world.gd` reaches it as
    `g.<var>`. Main keeps one-line wrappers for what other files and tests
    call (`load_map`, `ground_at`, …).
  - No behaviour change.
  - Test: all tests pass unchanged.
  - Images: none.
  - Files: `main.gd`, new `world.gd`, `CLAUDE.md` (code map), `PLAN.md`
    (Later's split line).

- [ ] **T60 Build only near the hero** — STOPPED 2026-11-23, held for Gate 13: do not start
  (the sector build is in; only `big_map.gd`'s limits fail, see the Log) — model: top model
  (budget 45) — `sketch`
  - Why: the table above. Today every block, prop, shadow and monster is
    built at load and every list is walked every frame, so a 256×256
    Saltmere would load for seconds on a phone and slow every frame.
  - `world.gd`: the map-wide passes stay (characters, ground, A*, portals,
    markers, lamp positions, splat weights, water, minimap). Everything
    standing on tiles is built per **sector** (16 × 16 tiles, `CHUNK`):
    wall blocks, props and their shadows, structures, buildings (in the
    sector of their top-left tile), doors, torches, lamp glows, decals and
    glows (made when the sector is built, seeded by tile so they come out
    the same every time), the ground and decal chunks, and the
    block-shadow mesh (one per sector).
  - `update_sectors()`, called from `_process`: build every sector within
    `SECTOR_BUILD` (2) sectors of the hero's (Chebyshev), at most 2 a frame
    (all of them at load); free those beyond `SECTOR_FREE` (3). Small maps
    build everything at load. Monsters stay map-wide here (T60b).
  - The two costs found on 2026-11-21: `build_block_shadows` sorts with no
    list search (per sector), and `draw_fx`/`_draw_overlay` draw a
    portal's rings and label only when it is on screen.
  - `load_map_def(id, def, at)`: `load_map` looks the map up and calls it,
    so tests can load made-up maps.
  - Test: new `tools/tests/big_map.gd` (in `run_all.sh`): loads Saltmere
    and walks plaza → forest for 10 s (as `perf_logic.gd`), timing the load
    and the frames; then the same with Saltmere's rows tiled 4×4 (320×320)
    through `load_map_def`. `PASS big_map` if the big map loads in at most
    3× and walks in at most 1.5× the small map's times, and props are
    built round the hero where the walk ends. All tests pass;
    `perf_render` within ±10 draw calls of before.
  - Images: one shot while walking over a sector border (nothing missing
    on screen), viewed once.
  - Files: `world.gd`, `main.gd` (`_process`, `draw_fx`, `_draw_overlay`),
    new `tools/tests/big_map.gd`, `tools/tests/run_all.sh`, `CLAUDE.md`.

- [x] **T60b Monsters by sector** — model: top model (budget 35) —
  `sketch`
  - Side by side, after T60 (see "Side by side").
  - Why: the province will hold about 350 monsters (T66); updating all of
    them every frame costs what the static things cost before T60. Split
    off T60 at Gate 12c.
  - Spawns are kept per sector (T60's sectors); a built sector makes its
    monsters, a freed one removes them and keeps each one's alive or dead
    and respawn time left; a sector with an engaged monster isn't freed.
    NPCs stay map-wide (few, in town); `sync_actor_shadows` and
    `update_prop_fade` skip anything beyond `AI_SLEEP`.
  - Test: `big_map.gd` also checks that monsters are built round the hero
    where the walk ends and none far from him, and that a monster killed
    before walking away is still dead, its time counted, on coming back.
    All tests pass.
  - Images: none (nothing changes on screen).
  - Files: `world.gd`, `main.gd` (`update_monsters`, `sync_actor_shadows`,
    `update_prop_fade`), `tools/tests/big_map.gd`.

- [x] **T61 Walls in one draw call a block** — model: Sonnet (budget 40) —
  `sketch`
  - Side by side, after T60 (see "Side by side").
  - Why: every `WallBlock` draws three faces with `draw_polygon`: three
    draw calls a block, which never batch. Walls are 198 of the Hollow
    Deep's 331 (T55); the province's ridge and crags and the tangled floors
    put more blocks on screen than any map today.
  - `world.gd`: at theme load the theme's block textures (each `top`,
    `side`, `side_alt` and `door` the map's blocks name) go into one atlas
    (rows ≤ 2048 px, like `build_decal_atlas`; pad each cell against mip
    bleed). Each `WallBlock` builds one `ArrayMesh` of its three faces,
    drawn with the atlas and a new `wall.gdshader` that wraps each face's
    running UVs inside its cell (`cell.xy + fract(uv) * cell.zw`), so
    bricks still run on from block to block. The vertex colour's rgb keeps
    the face shade and tint; its alpha is the cell's index into a
    `uniform vec4 cells[16]` (uniform arrays are fine on phone WebGL; local
    arrays are not).
  - Test: all tests pass; `perf_render` three times, the Hollow Deep's
    draw calls logged (about 200 or fewer expected).
  - Images: one shot of the Hollow Deep's walls, viewed once: they look as
    before.
  - Files: `world.gd` (`WallBlock`, theme load), new `wall.gdshader`,
    `CLAUDE.md` (baseline line), `PLAN.md` (Later's draw-call line).

- [x] **T62 Twelve grounds a map** — model: Sonnet (budget 30) — `sketch`
  - Side by side, after T60 (see "Side by side").
  - Why: `ground.gdshader` blends at most 8 grounds a map and Saltmere uses
    7; the province's heath, mud, scree and burnt earth need four more.
  - `SPLAT_MAX` 12: a third weights texture (`weights2`), `mat_info[12]`,
    and in the shader a third group of vec4s beside the `_lo`/`_hi` ones
    (no local arrays). The `grounds` array gets 12 layers (about 9 MB, not
    6). The shader still samples only grounds with weight at a pixel.
  - Test: all tests pass; a new gym, `grounds12` (`data/gyms.gd`): twelve
    stripes of ground (today's textures, repeated), loaded without
    `build_splat`'s error.
  - Images: one shot of the gym (twelve stripes, borders as on Saltmere),
    viewed once.
  - Files: `ground.gdshader`, `world.gd` (`build_splat`), `data/gyms.gd`,
    a test, `CLAUDE.md` (the "up to 8 ground types" lines).

- [x] **T63 Minimap, full map and coordinates** — model: Sonnet (budget
  35) — `sketch`
  - Side by side, after T60 (see "Side by side").
  - Why: today's minimap draws the whole map at 1.15 px a tile; at 256×256
    it would be 590 px wide. Mir showed where you stand as coordinates, a
    small map round you and a big map.
  - `Minimap` (`main.gd`): maps wider than 96 tiles show a 64 × 64-tile
    window round the hero, the size on screen of today's 80×80 minimap;
    smaller maps as today.
  - Coordinates under it, as Mir did: "Saltmere 131:212" (map name, x:y),
    on every map.
  - A **Map** tab beside Bag and Talents (`hud.gd`): the whole map fitted
    to the screen, the hero's dot, and the labels of dungeon mouths and
    stairs (not house doors); tap to close.
  - `"minimap": "explored"` on a map (the dungeon floors, T70): the
    minimap and the Map tab show only tiles within 6 of where the hero has
    walked on that floor this visit.
  - Test: `tools/tests/hud.gd`: on the 320×320 test map (`load_map_def`,
    T60) the window follows the hero, the coordinates read the hero's
    tile, the Map tab opens and closes, and an explored map hides tiles not
    walked near.
  - Images: one shot with the window and coordinates, viewed once.
  - Files: `main.gd` (`Minimap`), `world.gd` (`build_minimap`), `hud.gd`,
    `tools/tests/hud.gd`.

### Mir's scale: the Saltmere province

- [x] **T64 The province on paper** — model: Sonnet (budget 35) — `sketch`
  - Side by side with T59–T63 (see "Side by side").
  - Why: the owner approves the land's shape before anything is built.
  - `tools/gen_world.py` builds today's 80×80 Saltmere exactly as now (same
    random sequence) and pastes it at `TOWN = (88, 176)` in a 256×256
    grid: the town on the south coast, the sea along the whole south edge.
    The new land comes after it, from its own `random.Random(2026)`,
    following `STORY.md`'s map:
    - the old north cliff becomes an inland ridge with three passes; the
      old east and west rims open where the land runs on;
    - north of the ridge, a river (2–3 tiles wide, west to east, into the
      sea east of the town) with two bridges and a ford;
    - north, the Ember's country: scorched heath, fox earths, burnt
      copses; the Warrens' mouth moves here, 140–170 tiles' walk from the
      north gate (25–30 s at 0.18 s a tile);
    - north-west, the Hollow's country: barrow fields, a frost-killed pine
      wood, standing stones; the Hollow Deep's mouth at its far end, 300 or
      more tiles' walk (about a minute);
    - east along the coast, the salt marsh (soil and pools) with the
      Saltbinders' old seal shrines;
    - west, old oak woods and meadows; along the north edge crags, with a
      pass blocked by a rockfall (the road out, v0.2); sea cliffs at the
      far west and east;
    - a road from the north gate over the ridge and the bridges, tracks
      into each country, and a landmark every 40 tiles or so (a ruined
      watchtower, a lone great tree, a wreck on the shore, a cairn, a
      gibbet) so places get names.
  - This session writes only a picture: `python3 tools/gen_world.py
    --province tools/mockups/province.png` (3 px a tile, coloured by
    ground and kind, a legend, and the A* walking distance from the north
    gate to each dungeon mouth printed on it). `data/world_saltmere.gd`
    stays as it is.
  - Test: none (the game doesn't change).
  - Images: the picture, viewed once. The owner looks at it in the pull
    request before T65 and sends any changes as a tweak session ("Read
    PLAN.md and apply these notes to the province picture: …").
  - Files: `tools/gen_world.py`, `tools/mockups/province.png`.

- [x] **T64b The town on paper** — model: Sonnet (budget 40) — `sketch`
  - Side by side with T59–T63, after T64 (both edit `tools/gen_world.py`;
    see "Side by side").
  - Why: owner, 2026-11-23, after the Gate 12c review: "a plan drawn from
    above that maps onto how organic fishing villages develop over time:
    harbour and crossroads/market area". Today's Saltmere is a planned
    town (a walled rectangle, one straight east–west street, two rows of
    houses, a square plaza), so Gate 6's "too similar and too modern" is
    the layout as much as the houses. Owner, after Gate 12d: "the layout
    of the market is too symmetrical".
  - `tools/gen_world.py` lays the town out in the order a fishing village
    grows, each layer on top of the last:
    1. the landing: a cove or beach where boats were drawn up, the first
       cottages and fish cellars tight along it, gable end to the sea;
    2. the road inland, from the landing to the north gate (which stays
       where it is: T64's road and the playthrough leave through it), with
       houses along it on narrow plots;
    3. the crossroads: where the coast road (along the shore, east and
       west) meets the road inland, the way widens into the market, a
       funnel or a triangle: today's plaza;
    4. the harbour: a stone quay, warehouses, net lofts and salting houses
       with the saltcooper beside them, the lighthouse where it is on the
       point, and a ropewalk at the town's edge (a long straight strip of
       open ground with posts);
    5. infill: yards and outbuildings behind the frontages, lean-tos and
       L-shaped wings, narrow lanes down between the houses to the shore;
    6. the wall, built later round the old core, with its gate on the road
       inland, and a few newer houses (up to 6) outside it along the road.
  - Rules:
    - the inn keeps its tiles; the plaza's four houses (T81–T90) keep
      their kind, size and render but may move (T64c renames the renders);
      everything else in the town may move or change size; inside the town
      the coastline may change (the cove, the quay built out), and the sea
      stays along the south;
    - the market has no mirror axis (owner, after Gate 12d): an uneven
      funnel or triangle, one side longer than the other, widest where the
      road inland meets the coast road; its houses set back by different
      amounts and not facing each other in pairs; the stalls (today's 3×1
      and 1×3, as many as now) at uneven spacings, clustered along the
      busier side and the frontages, not in rows or mirrored pairs; the
      well off centre; lamps where the lanes and roads come in, not in
      pairs;
    - today's building kinds only (cottage, townhouse, inn, smithy,
      warehouse, lighthouse: the v0.1 fence): a net loft or a salting house
      is a warehouse or a cottage by another name; every interior keeps its
      map and goes with its building's door;
    - buildings stay on the grid (ridges along u or v); the plan looks grown
      through staggered frontages (set back 0–2 tiles), plots of different
      widths, streets that widen and narrow, and lanes that step across the
      grid;
    - easy to find your way: the harbour front and the road inland at least
      3 tiles wide end to end; lanes 1–2 tiles; no dead end longer than 6
      tiles; every door reachable from the market;
    - outside the town (the north-east wood, the wilds and their foxes, the
      farmhouse, the shore beyond the harbour) as today.
  - This session writes only pictures: `python3 tools/gen_world.py --town
    tools/mockups/town.png` (the 80×80 at 8 px a tile, coloured by ground
    and kind, each building outlined with its name, the two routes and the
    wall drawn over, and the A* walking distances market → north gate,
    market → quay and farthest door → market printed on it), and
    `tools/mockups/town_growth.png` (six small panels: the town after each
    layer). `data/world_saltmere.gd` stays as it is.
  - Test: none (the game doesn't change).
  - Images: `town.png`, viewed once. The owner looks at both pictures in
    the pull request (with T64's) before T64c, and sends changes as a
    tweak session ("Read PLAN.md and apply these notes to the town
    picture: …").
  - Files: `tools/gen_world.py`, `tools/mockups/town.png`,
    `tools/mockups/town_growth.png`.

- [x] **T64c The town in the game** — model: top model (budget 50) —
  `sketch`
  - After the owner approves T64b's picture; on today's 80×80 map, before
    T65 pastes the town into the province.
  - `tools/gen_world.py` writes the approved town into
    `data/world_saltmere.gd` (80×80; outside the town as today, with the
    same random sequences wherever nothing moved).
  - Buildings: one that keeps its kind and size keeps its render under its
    new name (`git mv` its `bld_` and `bldshadow_`, and its anchors' keys in
    `data/props.gd`); new or resized ones are rendered in today's look for
    their kind (`render_buildings.py`; the plaza's look on them is Later's
    line). The slice's four keep their renders (renamed if they moved).
  - The wall is a small wooden rampart (owner's note on T64b's picture,
    2026-11-23): Saltmere's `W` block becomes a timber palisade on a low
    bank, `"h"` about 40 (the stone wall is 56), with new `palisade_top`
    and `palisade_side` textures made in `tools/gen_tiles.py` (sketch);
    its gates (`d`) to match.
  - Everything fixed in the town moves with what it belongs to: NPC and
    sentry posts, lamps and their lights (the owner's tweaked numbers
    kept), fires, sound spots (the smithy's anvil), `ambience_zones`,
    `start_view`, quest markers, `data/interiors.gd`'s doors and steps, and
    the town's tiles in the tests and `dev_menu.gd` (grep `Vector2i(` in
    each file that loads Saltmere). T87's things round the houses are
    re-placed round the moved houses by its `Random(1213)`.
  - Test: all tests pass (the playthrough still walks from town to the
    cave through the north gate); `perf_render`'s town spots under 400
    draw calls.
  - Images: one shot of the market from the road inland at 1920×1080,
    viewed once.
  - Files: `tools/gen_world.py`, `data/world_saltmere.gd`, `data/maps.gd`,
    `data/interiors.gd`, `data/props.gd`, `tiles/saltmere/bld_*` and
    `bldshadow_*`, `tools/render_buildings.py` (only if a kind needs a new
    size), `tools/gen_tiles.py` and `tiles/saltmere/palisade_*` (the
    rampart), `tools/tests/*.gd`, `dev_menu.gd`, `CLAUDE.md`.

- [x] **T65 The province in the game** — model: Sonnet (budget 45) —
  `sketch`
  - `gen_world.py` writes the approved land round T64c's town into
    `data/world_saltmere.gd` (256×256).
  - Since T64c the town is laid over today's map at the end of `gen_world.py`
    (`if GAME:`), after the province section, which still pastes the old
    town (`G` as the top section builds it): paste the rows T64c writes.
  - Every fixed Saltmere tile moves by `TOWN`: `data/maps.gd` gets
    `const TOWN := Vector2i(88, 176)` and writes its Saltmere tiles as
    `Vector2i(x, y) + TOWN` (ambience zones, sound spots, fires, lights,
    `start_view`, `wildlife`); tests and `dev_menu.gd` move their Saltmere
    tiles the same way (grep `Vector2i(` in each file that loads Saltmere;
    other maps' tiles stay); the building renders take new names by the
    same offset (`git mv tiles/saltmere/bld_<x>_<y>.png` and its
    `bldshadow_`; `render_buildings.py` reads the rows, so later renders
    agree).
  - The new land uses only today's art (grass, dirt, sand, soil, water;
    trees, pines, bushes, rocks, stumps; the ridge and crags as `^`
    blocks; barrow mounds and seal shrines as rocks for now) and today's
    monster kinds by country as row characters (T66 replaces them).
  - The dungeon mouths (`D` and `F`, with `R` and `E`) move to their new
    places; the old mouths in the ridge become rock. The new countries
    take the `wilds_*` beds for now.
  - Test: all tests pass with the moved tiles (the playthrough walks the
    new road to the Warrens: it follows `markers["D"]`); `big_map` passes;
    `perf_render` gets spots on the heath and in the barrows, worst under
    400.
  - Images: one shot from the ridge looking north, viewed once.
  - Files: `tools/gen_world.py`, `data/world_saltmere.gd`, `data/maps.gd`,
    `tiles/saltmere/bld_*` and `bldshadow_*` (renamed), `tools/tests/*.gd`,
    `dev_menu.gd`, `CLAUDE.md`.

- [x] **T66 Hunting grounds: spawn lists and bands** — model: Sonnet
  (budget 40) — `sketch`
  - Why: Mir's servers listed spawns as an area, a kind, a count and a
    respawn time, and the land got tougher with distance from town.
  - New `data/spawns.gd`: `LISTS` by map id, each `{"at": Vector2i, "r":
    6, "kind": "ashen", "count": 8, "respawn": 30.0, "elite": 0.1}`. A list
    puts `count` monsters on free tiles within `r` of `at` (seeded per
    list: the same every load); a dead one comes back after `respawn` s on
    another free tile in its area, never within 12 tiles of the hero.
    `elite` replaces `ELITE.chance` for the list.
  - Saltmere's monsters all come from lists (`gen_world.py` stops writing
    spawn characters; the town stamp's foxes become lists where they
    stood). Bands by walking distance from the north gate: up to 60 tiles,
    foxes and bramble foxes (levels 1–2); the woods, river and heath,
    ashen foxes and Restless Bones (3–4), elites 10%; the marsh, the
    Drowned (5); the barrows, Restless Bones, Gloomfoxes and Barrow Bones
    (4–10), elites 15%. About 350 monsters in about 40 lists; the lists
    round each dungeon mouth are the densest (Mir's mouths were busy).
  - Dungeons keep row-character spawns (T70 builds on them). A list's
    monsters belong to the sectors of the tiles they stand on (T60b).
  - Test: new `tools/tests/spawns.gd` (in `run_all.sh`): a list of 8 puts 8
    within `r`; a killed one comes back after its time on another tile in
    its area; nothing spawns within 12 tiles of a town gate.
    `PASS spawns`.
  - Images: one shot of a pack on the heath, viewed once.
  - Files: new `data/spawns.gd`, `world.gd`, `main.gd` (`revive_monster`),
    `tools/gen_world.py`, `data/world_saltmere.gd`, new test, `run_all.sh`.

- [x] **T67 The new lands' look** — model: Sonnet (budget 50) — `sketch`
  (a test render, like T57)
  - Grounds in T62's four new slots, from Poly Haven (CC0,
    `fetch_textures.py`): heath (heather and bracken), mud, scree, burnt
    earth.
  - Props, real size with their shadows (`render_props3d.py`): dead and
    burnt trees, standing stones and marsh reeds from CC0 models; built in
    code like `"@well"`: a barrow mound (grassy, a stone-lintel door), a
    seal shrine (a ring of salt-white stones), a cairn, the ruined
    watchtower. A model that is missing, not CC0 or won't import is left
    out and logged. Decals: heather tufts, burnt twigs, frost on the
    barrow grass.
  - `gen_world.py` puts them in their countries; run it.
  - Test: all tests pass; `perf_render`'s heath and barrow spots under 400
    draw calls and 100 MB of textures.
  - Images: one contact sheet (`--sheet`) of the new props and grounds at
    game size beside the hero, viewed once.
  - Files: `tools/fetch_textures.py`, `tools/render_props3d.py`,
    `tools/gen_world.py`, `tiles/saltmere/` (new files), `data/props.gd`,
    `data/maps.gd`, `data/world_saltmere.gd`, `tiles/CREDITS.md`.

- [x] **T68 The new lands' sound** — model: Sonnet (budget 30) — `sketch`
  - Beds and spot sounds (`gen_sounds.py`; CC0 OpenGameArt recordings or
    made in code, as T40): `heath` (wind over open ground, larks by day),
    `marsh` (frogs, curlews, water), `barrows` (a cold low wind, a far
    bell, crows), with night versions where the day bed has birds.
    `ambience_zones` for each country.
  - Test: all tests pass (`sound.gd` checks every slot).
  - Images: none.
  - Files: `tools/gen_sounds.py`, `sounds/`, `sounds/CREDITS.md`,
    `data/sounds.gd`, `data/maps.gd`.

- [ ] **GATE 13** — owner walks the province from a new save on the phone
  (the dev menu to skip ahead). Play notes: does the town read as a
  fishing village grown over time (the harbour, the market at the
  crossroads, the lanes), is the market no longer symmetrical, and is it
  easy to find your way through; does it
  feel big, and far from town out there; can you find both dungeon mouths without getting lost
  (coordinates, the Map tab); is the walk to them too long or too short;
  do the hunting grounds feel like Mir's (how many monsters, how they
  toughen); any stutter while walking or long loads on the phone; does
  levelling keep pace (T74; not played enough at Gate 12)?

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
  - Images: one contact sheet of the floor previews, viewed once.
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
- Older, more varied buildings for the rest of Saltmere (owner, Gate 6:
  "too similar and too modern"): the plaza's look (passed at Gate 12d:
  T81's village, T83's relief, T85–T86's details, T88's faded whitewash,
  L plans like T89's where a footprint allows, T87's things round them,
  T90's lit door lanterns) on every house outside the slice, at 1× (Gate 12b: the 1.5×
  houses look no sharper on the phone than the 1× stalls and people round
  them; the slice's four stay at 1.5×); the current tidy `timber_house`
  kinds go to the v0.2 city. After T64c (the town's new plan), so each
  house is rendered once.
- The rampart (a small wooden rampart since T64b's note), its gates and
  the lighthouse: the same true-size check as the houses (the lighthouse is still the old 3x3 render). The slice's street
  ends at a town gate.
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
  reading limit. The map part is done (T59: `world.gd`, `main.gd` 3,673 → 2,598 lines);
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

- T60: the map-wide load passes cost a few µs a tile in GDScript (320×320: the char scan and markers ~110 ms, ground inheritance ~50 ms, splat weights ~50 ms, water mesh ~85 ms, minimap ~60 ms), so a map 16× Saltmere's area loads about 4.5× slower even with everything else built per sector.
- Card files (owner, 2026-11-24, for Gate 13): one file per card (`cards/T65.md`, holding its tick and its Log row), `PLAN.md` keeping the rules and the queue's order. A card session reads all of `PLAN.md` (72 KB, about 18k tokens) but needs only the rules (about 4k) and its own card (under 1k), and side-by-side pull requests would stop clashing on the Log.

## Log

Older rows are in `PLAN_ARCHIVE.md`.

| Date | Task | Status | Tool calls | CI | Notes |
|---|---|---|---|---|---|
| 2026-11-24 | T68 The new lands' sound | DONE | ~22 | pending; `sound.gd` test passes locally (`PASS sound`, `PASS ambience`) | Sonnet. All synthesised in `gen_sounds.py` (no downloads): beds `heath_1`, `marsh_1`, `barrows_1` (40–48 s loops, ~220 KB each), spots `lark`, `curlew`, `crow`; the far bell reuses `bell_*` as `farbell` at -26 dB. Night: owls instead of birds (`heath_night` adds crickets). Three `ambience_zones` in Saltmere (heath x≥112 y<100, barrows x<112 y<100, marsh x168–222 y≥196). Running `gen_sounds.py crow` also matched `crowd_1`; restored it. |
| 2026-11-24 | T64c The town in the game | DONE | ~42 | pending; `run_all.sh` all 20 green locally | Top model. `gen_world.py`'s default run now builds today's map (checked: unchanged before the town is laid), lays T64b's plan over it (`if GAME:` at the end of the file) and adds the interiors' steps from the plan's doors, the inn's `J`/`K` where they were, the start, Hale, Tolvar, seven townsfolk, barrels on the quay, then T87's things round the slice's four by its `Random(1213)` (`round_houses`), and checks every step and the tile below it reachable from `S`, the north gate and the cave. Six renders renamed with their anchors (Netmender's 8_59, Chandler's 11_44, Ropewalker's 48_44, the smithy 27_46, Harbour Warehouse 35_68, Saltcooper's 40_57; `LOOKS` keys too); eight rendered in today's look (~25 min): Pilot's, the two fish cellars, Cove Cottage, Gate Cottage, the Salting House, the Net Loft and the Tallow Store (4×8 now, so `bld_51_57` went). `W` is a palisade 40 high (`gen_tiles.py palisade`); the forge, its light and the anvil moved with the smithy (30, 47); the town's ambience rect reaches the quay; `interiors.gd`'s doors and steps; test spots (`h_8_59`…, new `w_market`), `perf_render`/`draw_calls` plaza at (22, 55). Draw calls: town plaza 290→344, night plaza 317, worst texture 69 MB. Seen once: `w_market` at 1920×1080. Departures: Cove Cottage without its back wing (the renderer builds an L only with the wing at the front left: Later's re-render); the ropewalk's posts are hurdles across the walk (`p`, its trestles); T87's way-round test is now "the ring round the house in no more pieces than before" (Chandler's ring has a grass corner outside the rampart; for today's four the same result); the gate frames (`d`) stay timber at 100 px; the east sentries stay where the coast road leaves the town. The `--province` picture still pastes the old town (T65's card says so). |
| 2026-11-24 | T65 The province in the game | DONE | ~45 | pending; `run_all.sh` locally all green after two test fixes (wildlife, interior door lamps), `big_map` monsters pass | `gen_world.py`: the `--province` land code now also runs in the default run (picture part under `if PROVINCE:`), the T64c town is pasted at TOWN (88, 176) and the file is 256×256 (same random sequences, so the picture's land is the written land). Ground names → today's chars (heath `=`, frost `_`, moor/meadow/marsh `.`, ford `_`, bridge `+`, pools `~`), objects → props (oak `T`, burnt `j`, fpine `P`, barrows/stones/shrines/rockfall/landmarks `r`, wrecks `Z`), trees thinned to 4 apart and stumps to 2. New mouths: `D`/`R` at (198, 82)/(198, 85) and `F`/`E` at (12, 12)/(12, 15), a four-tile rock face with `C`, dirt in front; the old mouths are gone, the old town rims open. Monsters from `Random(2065)` by country (ashen on the heath, skeletons on moor and frost, drowned in the marsh, foxes and brambles on meadow and grass; about 130) and every mouth walkable from `S` (checked in the script). `maps.gd` `TOWN` and every Saltmere tile + TOWN; `interiors.gd`, the 17 `bld_`/`bldshadow_` and 3 `lantern_` names and anchors, `LOOKS` keys moved by it; tests (`perf_render` gets `heath` and `barrows` spots, `big_map`/`hud` tile the town's 80×80 out of the rows). Worst draw calls 317, texture 71 MB. Seen once: the pass at (150, 157) (`ridge.png` view: the hero fights a fox on the heath's grass edge). Departures: the heath and frost are soil and sand (only today's ground art), so wheat sprouts and shells decal them; the `--province` picture still pastes the old town. |
| 2026-11-24 | T66 Hunting grounds: spawn lists and bands | DONE | ~40 | pending; `spawns`, `wildlife`, `playthrough` pass locally; `big_map`'s 1.5× walk limit still fails as at T60's stop | `data/spawns.gd` (written by `gen_world.py`, `Random(2066)`): 61 lists, 394 monsters, `{at, r, kind, count, respawn, elite}`. Bands by walking distance from the north gate (BFS): ≤60 tiles foxes and brambles (6%), then ashen/Restless Bones on meadow and heath (10%), Drowned in the marsh (10%), Bones/Gloomfoxes/Barrow Bones on moor and frost (15%); three lists of 12 round each dungeon mouth (15%); the town stamp's old foxes became lists where they stood; the heath's fox-earth `a` tiles and all row spawn chars are gone from the rows (dungeons keep theirs). `world.gd` files each list's monsters under their sector at load (seeded, free tiles within r; a map's `"spawn_lists"` overrides, which `big_map` uses); `main.gd` `spawn_monster` takes the list's elite chance, `kill_monster` the list's respawn time, `revive_monster` moves a listed monster to another free tile of its area 12+ tiles from the hero (retries in 2 s if none). New `tools/tests/spawns.gd` in `run_all.sh`. Seen once: a pack of ashen foxes at the Warrens' mouth. Departures: lists are not strictly "about 40" (61: the town stamp's lists and the mouths' six); a returning monster keeps its original sector's bookkeeping. |
| 2026-11-24 | T67 The new lands' look | DONE | ~50 | pending; `run_all.sh` locally: all pass after one fix (the spawn lists' floor test didn't know the new ground chars, so `spawns` and `playthrough` failed; both pass on rerun); `perf_render` barrows 211 draw calls, 74 MB texture, night plaza 310 | Five new grounds (`fetch_textures.py` `province()`: heath `%`, mud `&`, scree `$`, burnt `*` and a 12th, `frostgrass` `-` for the barrow moor, Poly Haven photos), props in `render_props3d.py` (code-built `@barrow`, `@shrine`, `@cairn`, `@menhir`, `@tower`; `deadtree`/`burnt` from `dead_quiver_trunk`) and decals (heather, reeds, twigs, frost) in `maps.gd`; `gen_world.py` puts them in their countries (barrows `z` and shrines `f` and the tower `>` are 2x2 structures, standing stones `?`, cairns `<`, dead trees `!`, burnt copse trees `{`; scree at crag feet, burnt earth round copses). Departures: `dead_tree_trunk` models are fallen logs, so standing snags use `dead_quiver_trunk` (thin, bare poles); the watchtower moved to (186, 171) because its map point is in the crags; Saltmere's `spawns` legend lost `f`/`z`; reeds are rendered at small size (first pass, not re-rendered). Seen once: the contact sheet. |
| 2026-11-24 | Owner request: card files parked for Gate 13 | DONE | ~20 | pending (`tools/` and pictures only) | The owner asked about a Reddit workflow (an issue tracker per task, a standing orchestrator, specs); its useful part here, one file per card, is in the Parking lot. Step check: the rampart note (`ccr-37a654bf-likokf`) was pushed after PR #120 merged and never reached `main`; merged here, both Log rows kept. `ccr-07ec8c01-8hbsr9` (T64b's first copy, PR #119) added to the stale list. "Next session" still named T61 (merged in #124): rewritten for T64c. |
| 2026-11-24 | T61 Walls in one draw call a block | DONE | ~25 | pending; playthrough and `perf_render` pass locally | Sonnet. `WallBlock` draws one `ArrayMesh` (3 quads) from `world.gd`'s `build_wall_atlas` (theme's block textures, 2 px wrapped border, white cell 0) with new `wall.gdshader` (`fract(UV)` inside the cell; vertex alpha = cell index into `cells[16]`). The mesh is kept on the block (a local one is freed and draws nothing). Draw calls (`perf_render`, one run): hollow 337→205, warrens 303→205, inn 274→204, plaza 290, forest 195. Cavern shot looked as before. |
| 2026-11-23 | T62 Twelve grounds a map | DONE | ~22 | pending; `run_all.sh` all 20 green locally | Sonnet, side card. `SPLAT_MAX` 12: `weights2` texture, `mat_info[12]`, a third vec4 group (`sc_xt`, `cr_xt`…) in `ground.gdshader`; the loop runs 12 and still samples only grounds with weight. New `gym_grounds12` (`data/gyms.gd`: twelve stripes, twelve of Saltmere's textures, no repeats) and `tools/tests/grounds12.gd` (in `run_all.sh`; checks 12 grounds, 3 weights textures, 12 layers). One shot viewed: borders as on Saltmere. Not in the dev menu's Go tab. |
| 2026-11-23 | T63 Minimap, full map and coordinates | DONE | ~25 | pending; `hud.gd` test passes locally | Side card, Sonnet. `Minimap` (`main.gd`) shows a 64×64-tile window round the hero on maps wider than 96 (`WINDOW_FROM`), drawn at the 80×80 map's size; coordinates "Saltmere x:y" under it on every map; the BAG/TALENTS/MAP tabs moved down 14 px. `map_view` is a second `Minimap` with `full`: the whole map fitted to the screen, dungeon-mouth labels (portals whose target is in `Maps.MAPS`, so no house doors), tap closes it (`toggle_map`, HUD tab). `"minimap": "explored"` reveals tiles within 6 of walked ones (`track`). `tools/tests/hud.gd` checks all of it on a 320×320 map. One shot of the window viewed. Departure: the window is clamped inside the map, so the hero's dot leaves its centre near an edge. |
| 2026-11-23 | T60b Monsters by sector | DONE | ~32 | pending; `run_all.sh` all 19 green locally | Top model. Pass 3 files each spawn under its sector; `build_sector` ends with `build_monsters` (new, or the kept dict back at home with a fresh sprite, its respawn and corpse times less the time away by `world.clock`, which `update_monsters` advances); `free_sector` takes the sector's monsters off `monsters` and keeps each dict on its spawn; a sector with an engaged monster is `held` and tried again every frame. `sync_actor_shadows` skips actors beyond `AI_SLEEP` (read off the screen offset). Departure: `update_prop_fade` is unchanged, since its view rect (±800×520 px, about 16 tiles) already skips everything beyond `AI_SLEEP`. `big_map.gd` keeps monsters in all 16 copies now (townsfolk still in the walked one) and prints `PASS big_map monsters (T60b)`: 42 monsters in the sectors round the walk's end, none far, every built sector with its spawns' count; a bramble killed there and left for 2.5 s (a jump 80 tiles off frees its sector) is still dead on return, 2.53 s counted. T60's limits still fail as at T60 (load 4.71×, walk 1.78×, with 16 towns' monsters now, against 7.8× with all of them map-wide), so it stays out of `run_all.sh`. `CLAUDE.md`'s sector lines got one sentence. |
| 2026-11-23 | T64b note: the wall a small wooden rampart | DONE | ~8 | pending | Owner's note on PR #120's picture: "Make the wall a small wooden rampart". Same line round the old core and the same gates; `town.png` and `town_growth.png` draw it as timber stakes on a low bank (the plan keeps `W` tiles; the rule checks are unchanged). "Small" taken as low, not a smaller ring. T64c's card now builds Saltmere's `W` as a timber palisade about 40 px high (stone 56) with new `palisade_*` textures; Later's wall line and CLAUDE.md's town plan line say rampart. Seen once. |
| 2026-11-23 | T64b The town on paper | DONE | ~20 (plus ~12 on the step check) | pending | Top model, side card. The owner asked for it again after PR #119 (Sonnet's first build), whose plan "still looked a little grid like": this one replaces it, so close #119 unmerged. `python3 tools/gen_world.py --town tools/mockups/town.png` clears today's town and lays it out in six layers (`town_growth.png` shows each): 1 the landing, a cove at x 16–25 with boats drawn up and two fish cellars and Netmender's tight round it; 2 the road inland, bending from the cove to the north gate (where it is), Chandler's and Pilot's Cottage on narrow plots; 3 the market, an uneven funnel (short west side, long east side, widest along the coast road), the four stalls staggered on the busy east side and the frontages, the well off centre to the south-west, one lamp at each road or lane mouth, the smithy's open front on it; 4 the harbour, a stone front, a quay built out with the Harbour Warehouse on it, a timber jetty, the Salting House beside Saltcooper's, the lighthouse where it is, the ropewalk along the east edge; 5 infill, five lanes down to the shore, yards, the Net Loft, a wing on Cove Cottage; 6 the wall, six-sided with diagonal corners (north and farmhouse gates where they are; west, east and harbour gates), Ropewalker's, Gate Cottage and the Tallow Store outside it. 16 buildings (today 9), today's kinds only; every interior goes with its building. Market → north gate 12 tiles, → quay 32, farthest door (Gate Cottage) 38; every door reachable, the road inland and the harbour front 3 wide end to end (3×3 flood), longest dead end 2, no two buildings touching (all checked in the script). Departures: three houses stand against the town wall; the ropewalk's posts are a picture mark (T64c picks a prop); the Tallow Store is 4×8 (was 5×8); the seven new buildings have no interiors; the town's east end (x 47–57) is outside the new wall, open at x 57. Seen once. Not run: the game tests (no game file changed); `data/world_saltmere.gd` and `province.png` are unchanged (checked). |
| 2026-11-23 | T60 Build only near the hero | STOPPED | ~52 | pending; `run_all.sh` all 19 green locally | Stop rule (the same failure survived two fixes): `big_map.gd` measures the 320×320 map (Saltmere tiled 4×4) at ~4.5× the load and ~1.7× the walk, against limits of 3× and 1.5×. So it is not in `run_all.sh`. The sector build itself is in and works. `load_map_def`; blocks, props, buildings and structures (by their top-left tile), doors, torches (decided map-wide), lamp glows, decals and glows (seeded by tile, so their layout differs from before), chunks and one block-shadow mesh per sector; `update_sectors` (2 a frame, build within 2, free beyond 3); maps ≤96 build all at load. Static shadows go in per-texture bins (no sorting, no list search). Portals' rings and labels are drawn only on screen. Fix 1: the minimap from per-char colours into a byte array (245→59 ms at 320×320). Fix 2: pass 3 and building grouping walk only the tiles that need them. Saltmere now loads in ~110 ms (was ~200) and walks at 1.2 ms/frame (was 1.65). Draw calls fell rather than staying within ±10 (plaza 333→278, forest 255→192, Hollow Deep 331→325; better batching, nothing missing in `w_merchant`/`w_behind_house`). Departure: the test map keeps monsters and townsfolk only in the walked copy (`CROWD_ONE_COPY`; T60b's job). With all 16 towns' worth (672 monsters, 502 NPCs) the walk was 7.8×. No big-map border shot (STOPPED). |
| 2026-11-23 | T64 The province on paper | DONE | ~15 | pending | Sonnet (side card). `gen_world.py --province tools/mockups/province.png` builds today's town unchanged (no data file written), pastes it at (88, 176) and adds the land from `Random(2026)`: ridge with passes at x 45/150/208, river with bridges at x 150 and 48 and a ford at x 205 (mouth east of the town), the scarp with one Gap (x 188–194, north of the river), the Cold Wall (gate at y 88–96), Ember's heath, the Hollow's barrows and pines, salt marsh with five shrines, oaks, 12 numbered landmarks. A* from the north gate (8 directions): Warrens mouth (198, 82) = 163 tiles (29 s), Hollow Deep mouth (12, 12) = 353 tiles (64 s). Seen once. Not run: the game tests (no game file changed). |
| 2026-11-23 | T59 The map code in its own file | DONE | ~25 | pending | Sonnet (card says top model). Moved by a script (36 items) into `world.gd` (`extends RefCounted`, `world.game = self`); main's refs become `game.<member>`, only `load_map` needs a wrapper. Also moved `uv_of`/`ground_corners` (used only by map code) and the map-only consts (`CHUNK`, `SPLAT_MAX`, …). `run_all.sh` green locally, draw calls unchanged (Hollow Deep 334). |
| 2026-11-23 | T90 Door lanterns lit at night | DONE | ~35 | pending | Sonnet. `render_buildings.py` `--lanterns` (46 s, no PNG changes) projects each LOOKS house's lantern glass with the scene camera and writes three `lantern_` anchors to `data/props.gd` (8_45 and 34_58 share one: same house, same door side). `place_buildings` adds `door_lamps`, a glow (`DayNight.build_glow(…, offset)`) and, at night, a light of 200 / 0.7 centred 40 px below the glass. `interior.gd` checks three lamps, each ≤150 px from a door tile (Netmender's is 132), and Chandler's light at midnight, none at noon; `screenshots.gd` has `hn_*` spots. All tests green locally (run_all). Seen at 1920×1080 (`hn_8_45`, `hn_8_58`): the glass glows, a warm pool lights the door and step; by day nothing changed. |
| 2026-11-23 | Gate 12d review | DONE | ~40 | none (`.md` only); main run 250 green (T89's merge) | Top model; no game code. Step check: `main` at T89's merge, no open pull requests, only the known stale branches. No play notes in the message; five tap questions. CI keeps no screenshots (the storage quota), so Godot ran here: the four houses at 1:1 (the `h_*` spots) and the plaza from Odric's stall, by day and by night at 1920×1080 (a scratch script, not committed), sent to the owner. Seen: the wash off-white, greyer and dirtier than Saltcooper's clean plaster, its worn clay as small even blotches (asked: right as it is); the cracks barely visible; both townhouses read as L shapes (the gable with the door, the valley, the notch with its barrel); the door lanterns still dark at night. Owner: the wash, the cracks and the L shapes right as they are; "pass after a small fix", which a second question named: the door lanterns lit at night. Card T90 (Sonnet, `final`: the renderer writes the three lanterns' pixels without re-rendering, `main.gd` adds a glow and a light at each); the slice passes, so `final` is open to all art (usage rules, The slice, Later); Mir's scale after T90. Since Gate 12c: T88 ~40 of 35, T89 ~45 of 50. Archived Gate 12c's note, T88–T89, Gate 12d and their Log rows; CI filled in. After the review the owner added "the layout of the market is too symmetrical": T64b's rules now re-lay the market with no mirror axis (the four houses keep their renders but may move), T64c builds it, Gate 13 asks. |
