# Mir Reborn — build plan

Read this file at the start of every session, after CLAUDE.md. It says what to
build next and how much effort a session may spend. **Economy of usage is the
first priority: a small finished task beats a large unfinished one.**
Finished milestones and older Log rows are in `PLAN_ARCHIVE.md`. Do not read
it unless a card points you there (gate reviews may grep it).

## Next session (the owner's instruction; rewritten at the end of every session)

- **Before starting:** check that T84's pull request has a green CI check,
  then merge it (never merge a red one). The next item is GATE 12b: the owner
  looks at the build on the phone and sends play notes; no session until then.
- **Model:** Top model for the gate review
- **Paste this as the first message:**

  > Read PLAN.md. Gate 12b play notes: <the owner's notes>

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
   STOPPED or HELD for a gate). If it is not, **stop without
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
  last commit parked the wildlife flake, fixed 2026-11-22), and every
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
  reads. *Final*: only for work inside the slice (see "v0.1"; approved at
  Gate 8), held to the slice's look. Nothing outside the slice is final
  until the owner passes the finished slice at a gate.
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
3. Rewrite the "Next session" block at the top for the first unticked item:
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
  map); the Warrens (two floors and Old Ember's den at the base) and the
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
It is the look every other area is judged against. Art cards inside it
may be `final`; all other art stays `sketch` until the owner passes the
finished slice at a gate.

## Web build on itch.io

Set up by the owner (the steps are archived). Every green push of any
branch publishes to the owner's draft itch.io page, so a pull request can
be checked before merging; the top-left corner shows which build it is
(`v0.0.<run>`). Judge look, layout and feel there; judge speed on the APK.

## Task queue

Milestones 1–13, the Gate 11 fix and Gate 12 are in `PLAN_ARCHIVE.md`.
T31 (forge glow) is a tweak: the owner sets the light in the dev menu
(Lights tab) and pastes the Copy lines into a tweak session. T32 (people
at home) waits in Later until after the slice (owner, Gate 8).

Gate 12, 2026-11-22 (no play notes in the message; six tap questions, then
three Mir screenshots from the owner): the heroes are "a little similar but
not a problem for the first class gear in the starting area"; Odric, Hale,
the sentries and the townsfolk read as Saltmere's people; the Bones and the
Drowned both read as monsters; levelling wasn't played enough (Gate 13
asks again). The plaza does **not** pass: the houses and the ground and
street, because in Mir "the texture are more detailed". The style is free
("I don't mind which part of the world it is"), so T81's village stays.
Plaza first, then Mir's scale (owner's pick). Two notes after the review:
"The borders between objects are not straight lines" (in Mir; T82b), and
"Perhaps Norse would be a fun aesthetic?", which is open: T83 keeps T81's
village unless the owner picks Norse before T83 starts (a short `.md`
session then rewrites T83 for Norse houses: dark tarred timber, stone
footings, turf or shingle roofs, carved gables; the architecture only, no
real Norse gods or runes, as the temple line rules out real faiths).

### Gate 12 fixes — the plaza in detail

What the review measured on 2026-11-22 (T81's renders at 1:1, `w_merchant`,
Poly Haven's `dimensions` for every photo in use):

- **Flat.** Poly Haven's colour maps are de-lit, and nothing puts the light
  back: no normal, AO or bump on the ground or the houses. Mir's
  pre-rendered art has every stone, tile and plank lit by its sun.
- **Larger than life.** A tile's edge is 1.05 m (48 px at 64.5 px/m, turned
  45°; `fetch_textures.py` assumes "about 1.3 m"), and the ground spans were
  set by eye: the plaza's cobbles are 1.5 m of photo laid over 2.6 m (1.75×
  too big), dirt 1.3 m over 3.2 m (2.4×), grass and soil 2 m over 3.2 m
  (1.6×). On the houses the thatch photo (0.54 m of thatch) repeats every
  1.5 m (2.8×), and every building photo is shrunk to 256 px first. The
  chimneys are plain grey boxes.
- **Magnified on the phone.** The owner's phone shows the 1280×720 view
  at 1.5× (`canvas_items`), so every sprite stored at 1× is stretched and
  soft; Mir was seen at 1:1. The ground is drawn minified, so it isn't.

Judge every look in these cards at **1920×1080**, what the phone shows:
`xvfb-run -a -s "-screen 0 1920x1080x24" <godot> --resolution 1920x1080 …`.

- [x] **T82 The ground in detail** — model: Sonnet (budget 30) — `final`
  - `tools/polyhaven.py`: `photo(asset, res="1k", kind="Diffuse")` also
    fetches `"nor_gl"` and `"AO"` (cached as today).
  - `tools/fetch_textures.py`, Saltmere's grass, dirt, cobble, soil and
    planks (sand keeps its span: its photo is 15 m of beach; other themes'
    files stay as they are, restore any the run rewrites):
    - true size: span = the photo's real width over `TILE_EDGE_M = 1.05`
      (forrest_ground_01 2.0 m, brown_mud_dry 1.3, cobblestone_floor_04
      1.5, farm_soil 2.0, weathered_planks 2.0, written beside each call);
      `data/maps.gd` Saltmere `ground_span` to match (grass 1.9, dirt 1.24,
      cobble 1.43, soil 1.9, planks 1.9); the docstring's "about 1.3 m"
      corrected;
    - each file saved at `GROUND_LAYER_PX` (384 px) whatever its span
      (today `PX_PER_TILE × span`, which `build_splat` then stretches);
    - the sun baked in: colour × AO × (0.55 + 0.6 × max(0, n·L)), n from
      the normal map (`nor_gl`'s green points up the image), L the sun of
      `Props.SUN` (light from the viewer's upper left, 45° up) in the
      texture's axes (`ground.gdshader`: u along grid x, v along grid y);
      then `level()` to today's targets, so brightness stays; then a light
      unsharp mask (radius 1, 50%).
  - `ground.gdshader`: the anti-tiling second placement keeps its offset
    but loses its 37° turn (it would turn the baked light); `grounds` is
    sampled with a −0.5 mip bias (the iso view picks a mip too blurry
    across).
  - Test: all tests pass.
  - Images: one shot of the plaza (`w_merchant`) at 1920×1080, viewed once.
  - Files: `tools/polyhaven.py`, `tools/fetch_textures.py`,
    `tiles/saltmere/{grass,dirt,cobble,soil,planks}.png`, `data/maps.gd`,
    `ground.gdshader`.

- [x] **T82b Ragged borders** — model: Sonnet (budget 30) — `final`
  - Why: Gate 12, owner: "The borders between objects are not straight
    lines" (in Mir). Ours follow the layout's rectangles: `gen_world.py`
    lays the plaza, the streets and the greens as rects and bands, and
    `ground.gdshader` lets a border wander only about ±0.45 tiles (noise at
    1/14 and 1/3.5 a tile), so a street's edge stays a ruled line.
  - `ground.gdshader`: a third, large wander, noise at `g / 9.0` adding up
    to `warp_large` tiles (a new uniform; `"warp_large"` in a map's
    `"splat"`, set beside `warp` in `main.gd`; Saltmere 1.2, other maps 0),
    so edges bulge and bite over several tiles; rigid grounds (planks)
    still skip it.
  - `tools/gen_world.py`, with its own `random.Random(1212)` after every
    existing placement (earlier spawns and props stay put); ground only,
    inside the slice (the plaza, the street to the north gate, the wilds
    just outside it):
    - frayed cobble edges: along every cobble–grass or cobble–dirt border
      about one cobble tile in four drops out, and grass or dirt tongues
      1–3 tiles long reach into the cobbles;
    - a worn dirt apron, one tile and ragged, round each house's footprint
      and each stall, so nothing meets cobble or grass on a ruled line;
    - dirt paths worn across the greens where people cut corners (each
      door to the nearest street, one tile wide, wandering).
    Never on water, blocks, buildings, structures, props or portals;
    walkability unchanged.
  - Test: all tests pass; `git diff data/world_saltmere.gd` shows only
    ground characters changed.
  - Images: one shot of the plaza (`w_merchant`) at 1920×1080, viewed once.
  - Files: `ground.gdshader`, `main.gd` (the `"splat"` keys loop),
    `data/maps.gd`, `tools/gen_world.py`, `data/world_saltmere.gd`.

- [x] **T83 The plaza's houses in detail** — model: Sonnet (budget 40) —
  `final`
  - `tools/render_buildings.py`, the `LOOKS` presets only (the other
    buildings keep theirs until Later's buildings line):
    - photos at 1k, not shrunk to 256 px, each repeated at its real size:
      `REAL_M` (thatch_roof_angled 0.54 m, reed_roof_04 2.5, clay_plaster
      2.0, rough_plaster_broken 1.5, old_stone_wall_02 2.09,
      mossy_stone_wall 2.0, weathered_brown_planks 1.8, wood_planks_dirt
      2.0) in `poly()`'s `scale` and the thatch's `uvf` (today 1.5 m);
    - relief: every photo material gets its `nor_gl` (a Normal Map node)
      and its `AO` multiplied into the colour; thatch and fieldstone also
      their `Displacement` as a Bump (about 3 cm); the thatch's courses as
      a sawtooth Wave texture across the slope every 0.3 m into the same
      Bump;
    - weathering: a grime band on the walls' bottom 0.5 m, thatch darker
      towards the eaves, soot over the smithy's forge and on the chimney
      tops (Geometry position into a ColorRamp);
    - chimneys in fieldstone; the daub's fallen patches smaller (10–30 cm),
      fewer and ragged (cut from noise, not ovals), the wattle showing in
      them;
    - after rendering, a light unsharp mask on the colour pass (radius 1,
      60%), not on the shadow passes.
  - Re-render the four (`bld_` and `bldshadow_`).
  - Test: all tests pass (`w_behind_house`'s window).
  - Images: one contact sheet, viewed once: the four new renders scaled
    1.5× beside today's (from git), as the phone shows them.
  - Files: `tools/render_buildings.py`, `tools/polyhaven.py` (if T82's
    change isn't there), the four `tiles/saltmere/bld_*.png` and
    `bldshadow_*.png`.

- [x] **T84 The plaza's houses at the phone's scale** — model: Sonnet
  (budget 35) — `final`
  - Why: the phone stretches every 1× sprite 1.5× (above). Rendered at
    1.5× and drawn at 1/1.5, the slice's houses land 1:1 on the owner's
    phone, as Mir's art did on its screens.
  - `render_buildings.py`: `SCALE = 1.5` for the `LOOKS` buildings
    (`PX_PER_M` and the frame × 1.5; the tallest about 1,660 px, under
    2,048), each one's stored scale written beside its anchor as the
    `bldshadow_` anchors carry theirs (`data/props.gd`). The shadows stay
    at 1× (they are soft anyway).
  - `main.gd` `add_building` (and the loop that reads its anchor): a
    building stored at scale s is sliced every `SLICE_W × s` texture px,
    each slice drawn at 1/s; origin, anchor and the front edge stay in
    screen px; `update_prop_fade`'s window still centres on the hero.
  - Re-render the four `bld_` only.
  - Test: all tests pass (`w_behind_house`'s window); `perf_render` once,
    the plaza's texture memory logged.
  - Images: one shot of the plaza (`w_merchant`) at 1920×1080, viewed once.
  - Files: `tools/render_buildings.py`, `data/props.gd`, `main.gd`
    (`add_building` and its caller), the four `tiles/saltmere/bld_*.png`,
    `CLAUDE.md` (a line on stored scales).

- [ ] **GATE 12b** — the plaza again. The owner opens the build on the
  phone (the web build on itch.io, or the APK from the `dev` release) and
  looks at the plaza and the street to the north gate by day and by night,
  beside the Mir shots sent at Gate 12. Play notes: is the ground as
  detailed as Mir's now; are the borders ragged enough; the houses; do
  the houses look sharper than the stalls and people round them (if so,
  Later's 1.5× line is next)? If the
  plaza passes, the slice passes, art outside it may be `final`, and Mir's
  scale starts (T59).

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
Milestone 13 and Gate 12 (Gate 12: the plaza first, so after Gate 12b), and
their gates are 13 and 14. The engine comes
first: it changes nothing on screen.

- [ ] **T59 The map code in its own file** — model: top model (budget 40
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

- [ ] **T60 Build only near the hero** — model: top model (budget 45) —
  `sketch`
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
    build everything at load.
  - Monsters: spawns are kept per sector; a built sector makes its
    monsters, a freed one removes them and keeps each one's alive or dead
    and respawn time left; a sector with an engaged monster isn't freed.
    NPCs stay map-wide (few, in town); `sync_actor_shadows` and
    `update_prop_fade` skip anything beyond `AI_SLEEP`.
  - The two costs found on 2026-11-21: `build_block_shadows` sorts with no
    list search (per sector), and `draw_fx`/`_draw_overlay` draw a
    portal's rings and label only when it is on screen.
  - `load_map_def(id, def, at)`: `load_map` looks the map up and calls it,
    so tests can load made-up maps.
  - Test: new `tools/tests/big_map.gd` (in `run_all.sh`): loads Saltmere
    and walks plaza → forest for 10 s (as `perf_logic.gd`), timing the load
    and the frames; then the same with Saltmere's rows tiled 4×4 (320×320)
    through `load_map_def`. `PASS big_map` if the big map loads in at most
    3× and walks in at most 1.5× the small map's times, and props and
    monsters are built round the hero where the walk ends. All tests pass;
    `perf_render` within ±10 draw calls of before.
  - Images: one shot while walking over a sector border (nothing missing
    on screen), viewed once.
  - Files: `world.gd`, `main.gd` (`_process`, `update_monsters`,
    `sync_actor_shadows`, `update_prop_fade`, `draw_fx`, `_draw_overlay`),
    new `tools/tests/big_map.gd`, `tools/tests/run_all.sh`, `CLAUDE.md`.

- [ ] **T61 Walls in one draw call a block** — model: Sonnet (budget 40) —
  `sketch`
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

- [ ] **T62 Twelve grounds a map** — model: Sonnet (budget 30) — `sketch`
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

- [ ] **T63 Minimap, full map and coordinates** — model: Sonnet (budget
  35) — `sketch`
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

- [ ] **T64 The province on paper** — model: Sonnet (budget 35) — `sketch`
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

- [ ] **T65 The province in the game** — model: Sonnet (budget 45) —
  `sketch`
  - `gen_world.py` writes the approved land into `data/world_saltmere.gd`
    (256×256).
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

- [ ] **T66 Hunting grounds: spawn lists and bands** — model: Sonnet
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
    monsters belong to the sectors of the tiles they stand on (T60).
  - Test: new `tools/tests/spawns.gd` (in `run_all.sh`): a list of 8 puts 8
    within `r`; a killed one comes back after its time on another tile in
    its area; nothing spawns within 12 tiles of a town gate.
    `PASS spawns`.
  - Images: one shot of a pack on the heath, viewed once.
  - Files: new `data/spawns.gd`, `world.gd`, `main.gd` (`revive_monster`),
    `tools/gen_world.py`, `data/world_saltmere.gd`, new test, `run_all.sh`.

- [ ] **T67 The new lands' look** — model: Sonnet (budget 50) — `sketch`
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

- [ ] **T68 The new lands' sound** — model: Sonnet (budget 30) — `sketch`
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
  (the dev menu to skip ahead). Play notes: does it feel big, and far from
  town out there; can you find both dungeon mouths without getting lost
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
  then) and spell effects, richer stalls. Art cards are `final` only
  inside the slice.
- A Quests tab on the HUD with a quest log (T45 has Bag and Talents).
- Older, more varied buildings for the rest of Saltmere (owner, Gate 6:
  "too similar and too modern"): T81's village look on every house
  outside the slice once Gate 12b passes it, with T83's relief and T84's
  scale; the current tidy `timber_house` kinds go to the v0.2 city.
- 1.5× art for the phone (Gate 12; T84 tries it on the slice's houses):
  if Gate 12b finds those houses sharper than what stands round them, the
  stalls, props, characters (192 px frames) and the rest of the town are
  stored at 1.5× and drawn at 1/1.5 (memory ×2.25 a sprite, renders about
  twice as long).
- Town wall, gates and lighthouse: the same true-size check as the
  houses (the lighthouse is still the old 3x3 render). The slice's street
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
  layer costs 86 draw calls on every map (T45). (The wall faces' atlas is T61.)
- Split `main.gd` (2,847 lines at Gate 2, 2,992 at T30, 3,029 at Gate 8,
  3,151 at Gate 9, 3,161 at Gate 10, 3,563 at Gate 11, 3,622 at Gate 12) into monsters /
  NPCs / map / UI files (top model, one session, no behaviour change). Do
  it when a card can no longer name its functions within the 400-line
  reading limit. The map part is T59 (Mir's scale); monsters, NPCs and UI
  remain.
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

- (none open)

## Log

Older rows are in `PLAN_ARCHIVE.md`.

| Date | Task | Status | Tool calls | CI | Notes |
|---|---|---|---|---|---|
| 2026-11-22 | T82b | DONE | ~16 | pending | `ground.gdshader` `warp_large` (noise at g/9, Saltmere 1.2 via `"splat"`, main.gd keys loop); `gen_world.py` own `Random(1212)`: cobble edges drop out (1 in 4) with 1-3 tile tongues, a ragged dirt apron round houses and stalls, dirt paths from doors to the nearest street; slice x 7-30, y 33-67. 130 ground chars changed, nothing else. All tests pass; `w_merchant` at 1920×1080 viewed: edges bulge and bite. |
| 2026-11-22 | T82 | DONE | ~22 | pending | Saltmere's grass, dirt, cobble, soil, planks rebuilt true-size (`lit_ground` in `fetch_textures.py`: colour × AO × (0.55+0.6 n·L), L = Props.SUN in grid axes (-0.186, 0.983)·cos45 + sin45 up; levelled, unsharp 1/50%, 384 px); spans 1.9/1.24/1.43/1.9/1.9; shader: no 37° turn, −0.5 mip bias; `polyhaven.photo(kind=)`. All tests pass locally. `w_merchant` at 1920×1080: cobbles read at life size, stones lit. Sand and other themes untouched. |
| 2026-11-22 | T83 | DONE | ~45 | pending | `render_buildings.py` village presets: 1k photos at real size (`REAL_M`/`VILLAGE_M`, thatch 0.54 m, UVs in `thatch_roof`), AO baked into the colour, `nor_gl` Normal Map on every photo, Displacement Bump (3 cm) on thatch and fieldstone plus a sawtooth Wave for thatch courses, grime on walls' bottom 0.5 m, thatch darker to the eaves, soot on chimney tops and the forge, chimneys in fieldstone (own material), daub patches 5-15 cm radius cut from noise (3 a texture) with wattle and flat normal inside, unsharp 1/60% on the colour pass only. `polyhaven.photo` gained `Displacement` and returns None for a missing map. Re-rendered the four (`bld_`, `bldshadow_`, `data/props.gd` anchors). All tests pass. Contact sheet viewed (new beside old at 1.5×): finer grain, relief and grime read; the thatch of (8, 45) has dark blotchy bands from the course Wave (Bump 0.6 × Wave): lower it if the owner dislikes it. Render took 15 min, textures at 1k add no game memory (sprites only). |
| 2026-11-22 | Gate 12 review | DONE | ~40 | none (`.md` only; main green, run 224) | Top model; no game code. No play notes in the message; six tap questions and three Mir screenshots from the owner: the heroes "a little similar" but fine for the first gear; the townsfolk read as Saltmere's; the Bones and the Drowned read as monsters; levelling not judged (Gate 13 asks); the plaza fails on texture detail (houses, ground and street; any style). Ran the screenshot tour and viewed `w_merchant` and T81's renders at 1:1, and read Poly Haven's `dimensions` for every photo in use: no relief anywhere (de-lit photos), ground drawn 1.6–2.4× and thatch 2.8× larger than life, building photos shrunk to 256 px, and the phone shows 1× sprites at 1.5×. Cards T82 (ground), T83 (the houses' textures), T84 (the houses at 1.5×), then Gate 12b; after the PR, two owner notes: ragged borders (T82b) and Norse houses (open; T83 keeps the village unless the owner picks Norse first); Mir's scale waits for it. Since Gate 11: T75 ~60 of 45 and T77 ~60 of 35 ran over (background renders killed, packs fetched again each session), T80 ~45 of 40, the rest within budget; main's only red run since was the wildlife flake (208), fixed by the 2026-11-22 owner request. Archived the Gate 11 fix, Milestone 13, Gate 12 and their Log rows; CI filled in. |
| 2026-11-22 | T84 | DONE | ~35 | pending | `render_buildings.py` `SCALE = 1.5` for the village presets (`new_scene(scale)`: same view, 1.5× pixels; shadow passes resized back to 1× and `bldshadow_` left untouched), each house's `ANCHORS` entry `saltmere/bld_<x>_<y>` = `[x, y, 1.5]`. `main.gd` `place_buildings` reads it, `add_building(…, stored_scale)` cuts a slice every `SLICE_W × s` texture px and draws it at 1/s (origin, anchor, front edge in screen px). Re-rendered the four `bld_` (largest 1248×1660). Tests all pass (render_budget worst 334 calls, 54 MB texture memory at the shore/plaza); `w_merchant` viewed: houses sit in place. Renders took ~8 min each (a 30-min background limit killed the first batch after one house; reran the rest). CLAUDE.md has a stored-scales line. |
| 2026-11-22 | Owner request: runs failing on the hind | DONE | ~36 | green (PR run 223; main run 224) | Not a card. `wildlife` failed about one run in six (CI runs 208, 209 and 219's first attempt; locally 3/24 and 11/60): `wild_flee_goal` could pick a tile on the hero's side, so the hind ran at or past the hero, and a step blocked by another animal (the stag standing between them, a rook on the way home) ended the move on the spot, so it settled 1–5 tiles from the hero for 4 s or idled 5 tiles from home. `main.gd` only: flee goals on the far side (any if cornered), a blocked step re-routes round the animal to the same end, and a run that ends within 6 tiles of the hero runs on. Test unchanged; locally wildlife 100/100 (ends 6–8 tiles away) and run_all all pass. |
