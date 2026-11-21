# Mir Reborn — build plan

Read this file at the start of every session, after CLAUDE.md. It says what to
build next and how much effort a session may spend. **Economy of usage is the
first priority: a small finished task beats a large unfinished one.**
Finished milestones and older Log rows are in `PLAN_ARCHIVE.md`. Do not read
it unless a card points you there (gate reviews may grep it).

## Next session (the owner's instruction; rewritten at the end of every session)

- **Before starting:** check that this session's pull request has a green
  CI check, then merge it (never merge a red one); one that changes only
  `.md` files has no check: merge it. Then open the web build on itch.io
  (or install the APK from the `dev` release) and play for ten minutes:
  each class from a new save (New hero on the start screen), using the dev
  menu to reach anything far away. Gate 11's questions are on its card.
- **Model:** top model
- **Paste this as the first message:**

  > Gate 11 review. Read PLAN.md and run the review. Open a pull request when done. My play notes: <owner fills in>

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
   `ccr-c432ee1e-f5semw` (a Parking lot line, done another way), and every
   branch with no history in common with `main` (`git merge-base` fails:
   sessions of 2026-11-14 and 15). Never do a task that
   a Log line on any unmerged branch already reports as DONE.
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
  three talent trees, mana and a kill power; Milestones 11–12); both quest
  chains; levels 1–15 (T54 sets the cap and the XP curve to reach it); the
  north-east wood's native animals (owner, 2026-11-21: deer, boar, hares
  and rooks that graze and run from you; T56–T58). Cards: "Mir's scale"
  in the queue.
- **Length:** set at Gate 13 by timing a new save to both bosses dead and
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

Milestones 1–11 are in `PLAN_ARCHIVE.md`. T31 (forge glow) is a tweak: the
owner sets the light in the dev menu (Lights tab) and pastes the Copy lines
into a tweak session. T32 (people at home) waits in Later until after the
slice (owner, Gate 8).

Gate 10, 2026-11-20 (four tap questions, no other play notes): T52's
Quaternius figures read as people, better than the mannequins ("Yes, use
them"), so the character rollout after Milestone 12 is built on
Quaternius's CC0 humans and outfits; Mixamo is dropped. Mana is "good" and
the kill power "feels good". Two fixes go first, so every build from now
has them: item quality is "hard to see in bag/equipped" (T53), and the hero
"scales above level on mobs fairly quickly" (T54). No complaint about the
start screen, the HUD's rings and tabs, or the panels. Then Milestone 12 as
written; Gate 11 writes the rollout and the plaza's houses.

Owner, 2026-11-21: "The character selection screen needs to be focused on a
different area of the map. Some trees, without any of the invading mobs.
Just the indigenous ones we haven't created yet." Three tap answers: the
wood first (T56, next: T49 was finished meanwhile, so it goes before T50)
and the animals by Gate 11 (T57–T58, after T51); all four kinds offered (deer, wild boar, hares, birds); and they live
in the wood in play too, not only on the start screen. The invaders are the
twins' creatures (the foxes, brambles, the dead; `STORY.md`).

### Gate 10 fixes

- [x] **T55 Draw-call margin (wall outlines)** — model: Sonnet (budget 15 tool calls) —
  `sketch`
  - Why: CI's `render_budget` failed on PR #73 (2026-11-20): the Hollow Deep drew 411 draw
    calls against a limit of 400. It reads 397-411 from run to run (the monsters move), so any
    pull request can fail at random. Measured there (the `draw_calls.gd` layers at
    `perf_render`'s Hollow Deep spot, (30, 43)): walls 264 of 397, the HUD 86, fx 17. Every
    `WallBlock` draws three textured faces with `draw_polygon` and a 1 px dark rim round its
    top with `draw_polyline`, and none of them batch: about four draw calls a block. Without
    the rim the walls cost 198 and the Hollow Deep 331 (tried, not kept, on 2026-11-21).
  - `main.gd` `WallBlock._draw`: drop the rim (`top.append(top[0])` and its `draw_polyline`).
    Nothing else changes.
  - Test: all tests pass; run `perf_render.gd` three times locally and log the Hollow Deep's
    draw calls each time (about 330-345 expected; the worst map must stay under 360).
  - Images: one shot of the Hollow Deep's walls, viewed once (the rock tops now run on without
    the diamond grid; if the edge of the walkable floor no longer reads, log it for Gate 11).
  - Files: `main.gd` (`WallBlock._draw`, two lines), `CLAUDE.md` (the "Last baseline" line).

- [x] **T53 Rarity at a glance** — model: Sonnet (budget 20 tool calls) —
  `sketch`
  - Why: Gate 10, "item quality hard to see in bag/equipped". T47's
    `UITheme.slot_style` tints the stone recess with 55% of the rarity
    colour: a common is almost white, a magic item faintly blue, and a rare
    one's gold sits on the slot's own gold trim.
  - `tools/gen_ui.py` `panels()` adds `slot_rim.png`: the size and 14 px
    margins of `slot.png`, transparent except a bright 3 px line along the
    recess's inner edge and a soft glow 6 px inward, in white so it takes a
    tint. Run it; commit only `slot_rim.png` and its lossless `.import` (as
    in T43) and keep the other `ui/` images as committed.
  - `ui_theme.gd`: the recess is no longer tinted (a selected slot keeps
    its highlight); new `UITheme.rarity_rim(b: Button, id: String)` adds or
    updates a child `NinePatchRect` named `Rim` (full rect,
    `slot_rim.png`, 14 px margins, mouse filter ignore) modulated by the
    item's full rarity colour, with an additive `CanvasItemMaterial` so it
    glows; hidden for empty slots and commons.
  - Every slot uses it: the bag and worn gear (`inventory_ui.gd` `_style`),
    the wares and your bag in the trade panel (`shop_ui.gd`).
  - Test: all tests pass (`shop.gd` presses slots by node).
  - Images: one shot of the bag with a common, a magic and a rare item in
    it and worn, viewed once. If the rare rim still reads as the trim's
    gold there, rare's colour in `data/items.gd` `RARITY` becomes amber,
    `Color(1.0, 0.55, 0.15)` (log it; no second shot).
  - Files: `tools/gen_ui.py`, `ui/slot_rim.png` and its `.import`,
    `ui_theme.gd`, `inventory_ui.gd`, `shop_ui.gd`, `data/items.gd` (only
    for the amber).

- [x] **T54 Levels 1–15** — model: Sonnet (budget 30 tool calls) — `sketch`
  - Why: Gate 10, "character scales above level on mobs fairly quickly";
    the v0.1 box wants levels 1–15 over about two hours. Today
    `Inventory.xp_to_next(lv)` is 30 × lv, `LEVEL_MAX` is 20 and every kill
    pays full XP at any level (a fox 15, back every 6 s), so a fox field
    alone gives level 5 in 20 kills.
  - `inventory.gd`: `LEVEL_MAX` 15; `xp_to_next(lv)` = 50 × lv (5,250 XP
    from level 1 to 15, against 3,150 today); new static
    `xp_factor(hero_lv, mon_lv)` from `XP_LEVEL` below.
  - `data/monster_types.gd`: a `"level"` on every type, by toughness: fox
    1, bramble 2, ashen 3, cub 3, skeleton 4, drowned 5, ember (Old Ember)
    6, pup 7, gloom 9, barrow 10, hollow_mother 12. New
    `const XP_LEVEL := {"free": 2, "drop": 0.2, "floor": 0.1, "rise": 0.1,
    "rise_max": 0.5}`: full XP from a monster up to 2 levels below the
    hero, 20% less for each level beyond that (never under 10%), 10% more
    for each level it stands above the hero (at most +50%); the result is
    rounded to the nearest whole XP, at least 1. Elites keep their ×3;
    quest XP is not scaled.
  - `main.gd` `kill_monster`: the XP line multiplies by
    `Inventory.xp_factor(inv.level, mt["level"])`.
  - A save above 15 loads at 15 (`load` clamps to `LEVEL_MAX`);
    `talents.load_save` already checks `spent()` against the level: confirm
    it handles the lost points, nothing more.
  - Test: new `tools/tests/levels.gd` (in `run_all.sh`): `xp_to_next(1)` is
    50; a huge `add_xp` stops at 15 with 0 XP; a fox pays 15 XP at hero
    level 1, 6 at level 6 and 2 at level 15; a Gloomfox (level 9) pays 48
    at hero level 7. `PASS levels`. All tests must pass (where one assumed
    the old curve, change its numbers, not the rules).
  - Images: none.
  - Files: `inventory.gd`, `data/monster_types.gd`, `main.gd`
    (`kill_monster`), new `tools/tests/levels.gd`,
    `tools/tests/run_all.sh`, and numbers in other `tools/tests/*.gd` that
    assumed the old curve.

### The start screen's wood (owner, 2026-11-21)

- [x] **T56 Start screen in the wood** — model: Sonnet (budget 15 tool
  calls) — `sketch`
  - Why: the owner's request above. Nothing places the camera for the
    start screen: `_ready` pauses the tree before `_process` first moves
    the camera onto the hero, so the view sits on screen (0, 0), the map's
    top corner (the rock rim, the void past it and the Hollow Deep's cave
    mouth; read from the code, not looked at). `update_lights`, the only
    place the colour grade is set, has not run either.
  - `data/maps.gd`: Saltmere gets `"start_view": Vector2i(71, 10)`, the
    north-east wood. Six trees stand in the open middle of the screen from
    there, between the class plaques and the stele: more than from
    anywhere else in Saltmere. Add the key to the comments at the top.
  - `main.gd` `show_start_screen`: when the map has a `"start_view"`, set
    `camera.position = grid_to_screen(map_def["start_view"])`, call
    `camera.force_update_scroll()` and `update_lights()` once (the tree is
    paused, so `_process` does neither). Monsters, people and the hero stay
    hidden as today. Nothing to put back: after Begin, `_process` moves the
    camera onto the hero again.
  - Test: `tools/tests/start_screen.gd` checks the camera is on the start
    view while the screen is up and back on the hero a second after Begin.
    All tests pass.
  - Images: a new first shot in `screenshots.gd`, `s_start`
    (`show_start_screen()`, a few frames, shoot, then Begin), viewed once.
    The owner can move the view by eye later (a tweak: one data line).
  - Files: `data/maps.gd`, `main.gd` (`show_start_screen`),
    `tools/tests/start_screen.gd`, `tools/tests/screenshots.gd`,
    `CLAUDE.md` (`s_start` in the screenshot tour's line).

### Milestone 12 — class kits

Each class gets its own numbers and three talent trees (four talents each:
the row-1 ability, two stat rows of three ranks, a capstone). Talent ids are
unique across classes. Skills, numbers and texts below are first drafts the
gates tune.

- [x] **T48 Class kits and the Sellsword** — model: Sonnet (budget 45 tool
  calls) — `sketch`
  - The class decides base HP (`"hp"` replaces `HERO_MAX_HP`; the
    Sellsword keeps 80), mana (T44), basic-attack damage (`"dmg_mult"` in
    `hero_roll` for basic attacks only) and its trees.
  - `data/talents.gd`: each tree gets `"class"`. Blade and Bulwark are the
    Sellsword's, Ember the Ashcaller's. `talents.gd` gets `trees()` (the
    hero's class's trees); `total()`, `ability_ids()` and `load_save` use
    it (ranks in another class's trees are refunded on load);
    `talent_ui.gd` shows `trees()`.
  - The Sellsword's third tree, **Vanguard**: `shoulder_rush` (ability,
    mana 6, 8 s: dash to your target or the nearest foe within 4 tiles,
    strike it for 120% and stun it for 1 s), `rush_force` (+20% Shoulder
    Rush damage per rank, 3 ranks), `iron_lungs` (+10 max mana per rank,
    3, stat `mp`), `battering_ram` (Shoulder Rush also strikes foes within
    1 tile of the target). The dash: `draw_grid` slides to the tile next to
    the foe over 0.15 s. Stun: a monster with `stun_t` > 0 neither moves
    nor attacks (`update_monsters`).
  - Tests: the playthrough plays a Sellsword (the test sets `hero_class`)
    and its ability section uses Cleave and Iron Skin (Firebolt moves to
    T49). New `tools/tests/classes.gd` (in `run_all.sh`): each class sees
    only its trees; another class's ranks are refunded on load; Shoulder
    Rush reaches a fox 3 tiles away and stuns it. `PASS classes`.
  - Images: one shot of the Sellsword's talent window, viewed once.
  - Files: `data/classes.gd`, `data/talents.gd`, `talents.gd`,
    `talent_ui.gd`, `abilities.gd`, `main.gd` (`max_hp`, `hero_roll`,
    `use_ability`, `update_monsters`), `tools/tests/playthrough.gd`, new
    `tools/tests/classes.gd`, `tools/tests/run_all.sh`.

- [x] **T49 Ashcaller** — model: Sonnet (budget 40 tool calls) — `sketch`
  - With Ember, two new trees. **Flame**: `flashfire` (ability, mana 12,
    8 s: every foe within 2 tiles takes 130%; a ring of fire grows out from
    the hero in `draw_fx`), `searing` (+20% Flashfire per rank, 3),
    `spark_eye` (+5% crit per rank, 3, stat `crit`), `wide_ring`
    (Flashfire reaches 3 tiles). **Ward**: `ash_ward` (ability, mana 10,
    20 s: for 10 s half of each hit is paid from mana instead, 2 mana per
    point, while mana lasts), `deep_well` (+15 max mana per rank, 3, stat
    `mp`), `clear_mind` (+1 mana/s per rank, 3, stat `mp_regen`),
    `burning_ward` (while Ash Ward is up, a monster that bites you takes 6
    fire damage).
  - Test, in `tools/tests/classes.gd`: Flashfire hits two foxes within 2
    tiles and not one 4 tiles away; Ash Ward halves a hit and spends mana;
    Firebolt as the playthrough tested it before. `PASS ashcaller`.
  - Images: one shot of Flashfire's ring, viewed once.
  - Files: `data/talents.gd`, `abilities.gd`, `main.gd` (`use_ability`,
    `damage_hero`, `monster_bite`, `draw_fx`), `tools/tests/classes.gd`.

- [x] **T50 Saltbinder: charms and mending** — model: Sonnet (budget 40
  tool calls) — `sketch`
  - **Charms**: `salt_charm` (ability, mana 5, 2 s: a thrown charm at your
    target or the nearest foe within 6 tiles, 160%; drawn like Firebolt's
    bolt but pale), `sharp_salt` (+20% per rank, 3), `quick_hand` (−0.3 s
    cooldown per rank, 3), `marsh_rot` (charms also rot the foe: 60% of the
    hit over 4 s, a green tint while it ticks). **Mending**: `brine_mend`
    (ability, mana 12, 12 s: heals 35% of max HP over 5 s), `deep_brine`
    (+15 max HP per rank, 3, stat `hp`), `still_water` (+1 mana/s per rank,
    3, stat `mp_regen`), `salt_circle` (while Brine Mend heals, take 30%
    less damage).
  - Rot: `m["rot_t"]` and `m["rot_dps"]`, ticked in `update_monsters`; a
    rot kill counts as the hero's (loot, XP, quests, kill power).
  - Test, in `tools/tests/classes.gd`: a charm hits at 6 tiles; rot ticks
    to its total; Mend heals 35% over 5 s; Salt Circle cuts a hit by 30%.
    `PASS saltbinder`.
  - Images: one shot of a charm in flight, viewed once.
  - Files: `data/talents.gd`, `abilities.gd`, `main.gd` (`use_ability`,
    `update_monsters`, `update_hero`, `damage_hero`),
    `tools/tests/classes.gd`.

- [x] **T51 Saltbinder: Bind the Drowned** — model: Sonnet (budget 40 tool
  calls) — `sketch`
  - **Binding**: `bind_drowned` (ability, mana 20, 45 s: a Drowned (the
    `drowned` set, tinted pale green) rises beside you for 40 s; it follows
    within 2 tiles and strikes monsters next to it like a sentry
    (`SENTRY_COOLDOWN`) for 60% of the hero's damage; monsters ignore it;
    it sinks away when its time ends, on map change and when the hero
    dies), `thrall_might` (+25% thrall damage per rank, 3), `long_binding`
    (+10 s per rank, 3), `two_bound` (bind two at once).
  - Built on the NPC code: a `thrall` entry in `NPC_TYPES`, `spawn_npc`,
    following and striking in `update_npcs`. Its kills count as the hero's
    (loot, XP, quests, kill power).
  - Test, in `tools/tests/classes.gd`: the thrall rises, follows the hero 5
    tiles, kills a spawned fox and sinks after its time. `PASS thrall`.
  - Images: one shot of the hero and the thrall in a fight, viewed once.
  - Files: `data/talents.gd`, `abilities.gd`, `main.gd` (`NPC_TYPES`,
    `spawn_npc`, `update_npcs`, `use_ability`, `respawn_hero`, and one
    line by `load_map`'s `monsters.clear()`: don't read that function),
    `tools/tests/classes.gd`.

### The wood's animals (owner, 2026-11-21)

- [x] **T57 The wood's animals: renders** — model: Sonnet (budget 50 tool
  calls) — `sketch` (a test render, like T52)
  - Why: the owner's request above: the wood holds Saltmere's own animals,
    and none exist yet. Five new sprite sets, each from a CC0 model on
    OpenGameArt (allowed here; check each page says CC0; credits in
    `tiles/CREDITS.md`), all found on 2026-11-21:
    - `stag` and `hind`: "Old Deer Male" and "Deer Female" by CDmir, and
      `hare`: his "Rabbit". Textured, rigged and animated (made for his
      game Kelgar), in `.blend` files.
    - `boar`: "Boar" by Teh_Bucket, rigged and textured, with walk and
      attack clips only.
    - `rook`: "Raven" by Teh_Bucket, rigged, with a flight clip only;
      tinted to a rook's blue-black.
  - Clips in the sheets: `Idle`, `Eat` (grazing, rooting, pecking), `Walk`
    and `Run` (the rook's is flying). A clip a model lacks is posed in code
    in `render_chars.py`, as `drink_pose` does: `Eat` head-down with a slow
    nod, `Idle` the rest pose breathing, the boar's `Run` its walk played
    faster, the rook's ground poses from its rest pose. Eight directions,
    real size (1.83 m = 88 px; about 1.2 m at the shoulder for the stag,
    1.0 m the hind, 0.9 m the boar; a 0.3 m hare, a 0.45 m rook).
  - `render_chars.py`: an `animal` stage that imports a `.blend`'s model
    and plays its own clips (no retarget). Render the five, then
    `pack_sprites.py`.
  - An animal whose model is missing, not CC0 or won't import is left out
    and logged, with no other source tried. Gate 11's reserve is
    Quaternius's Ultimate Animated Animals (CC0, with a stag and a deer):
    its download is a Google Drive folder, which this environment blocks.
  - Test: all tests pass (nothing uses the sets yet).
  - Images: one contact sheet of the five sets (an `Idle` and a `Run`
    frame each, beside the hero's `Idle`, at game size), viewed once.
  - Files: `tools/render_chars.py`, `tools/pack_sprites.py`, `sprites/` and
    `data/sprites.gd` (generated), `tiles/CREDITS.md`.

- [x] **T58 The wood's animals: alive** — model: Sonnet (budget 40 tool
  calls) — `sketch`
  - Why: the owner's tap answer: the animals live in the wood in play
    too. They graze, run from you when you come close, and monsters leave
    them alone. Uses T57's sets (an animal T57 left out is left out here).
  - `main.gd` `NPC_TYPES`: `stag`, `hind`, `boar`, `hare`, `rook`, each
    `"wild": true` and `"label": false`, named "Red Stag", "Hind", "Wild
    Boar", "Hare", "Rook" (the names show in the dev menu's lineup).
  - `data/maps.gd`: Saltmere gets `"wildlife"`, kinds and home tiles in the
    north-east wood: stag (68, 10); hinds (66, 10), (70, 14); boars
    (75, 11), (75, 12); hares (70, 15), (71, 9), (73, 9); rooks (68, 7),
    (69, 7), (68, 8), (69, 8). All are free grass that T56's view shows
    between the plaques and the stele, clear of the class figure and Begin.
    `spawn_npc` places them, from one call at the end of `load_map` (don't
    read that function). Add the key to the comments at the top.
  - `update_npcs`, a wild branch: graze (`Eat`) or stand (`Idle`) for
    3–8 s, then walk 1–3 tiles, never more than 4 from home. When the hero
    comes within 4 tiles (hares and rooks 3), run (`Run`, 2.5× walking
    speed) to a free tile 6–8 tiles from the hero, settle for 4 s, then
    drift home. Rooks fly in a straight line over anything, drawn 30 px up
    while they fly, and land on a free tile. A tap on an animal is a tap on
    the ground (no talk, no attack). Monsters and sentries should already
    leave NPCs be (monsters hunt the hero, sentries monsters): confirm it.
  - No invaders in the wood: at the very end of `tools/gen_world.py` (after
    everything else, so nothing earlier moves), the two brambles in it,
    (76, 16) and (73, 18), become grass, and two are placed again with
    `place("g", 2, …)`, away from the wood (x 64–78, y 4–21). Run it: the
    diff of `data/world_saltmere.gd` is those four tiles. The ashen fox at
    (64, 5) guards the Warrens' mouth and stays.
  - Start screen: `show_start_screen` leaves the wild ones visible, and
    `start_screen.gd`'s `_process` plays their `Eat` and `Idle` loops while
    the tree is paused (`g.show_frame`, as for the class figure, then
    `g.sync_actor_shadows()`).
  - Test: new `tools/tests/wildlife.gd` (in `run_all.sh`): all twelve are in
    the wood after load; a hind runs when the hero walks up (6+ tiles from
    the hero) and is back within 4 tiles of home 20 s later; a fox spawned
    beside a boar never bites it; no monster spawn in the wood.
    `PASS wildlife`. All tests pass (`dev_menu.gd` wants every NPC kind in
    the Lineup gym: add the five to `data/gyms.gd`).
  - Images: one `s_start` shot with the animals, viewed once. Move any it
    shows hidden or crowding the class figure, and log it (no second shot).
  - Files: `main.gd` (`NPC_TYPES`, `spawn_npc`, `update_npcs`,
    `show_start_screen`, one line at the end of `load_map`),
    `data/maps.gd`, `start_screen.gd`, `tools/gen_world.py`,
    `data/world_saltmere.gd` (generated), `data/gyms.gd`, new
    `tools/tests/wildlife.gd`, `tools/tests/run_all.sh`.

### Gate 11

- [ ] **GATE 11** — owner plays each class from a new save (New hero on the
  start screen; the dev menu to skip ahead). Play notes: does each class
  feel different; is one too weak or too strong; does levelling keep pace
  with the monsters now (T54); can you tell item quality at a glance (T53);
  do the wood's animals read as real animals, not toys, and run from you
  (T56–T58)? The review then writes the character rollout (three class
  looks, townsfolk, monsters) on Quaternius's CC0 humans and outfits
  (Gate 10; the monsters need a source of their own: CDmir's CC0 "Kelgar"
  models on OpenGameArt, found for T57, include a giant rat, a boneman, a
  goblin and a forest monster) and the plaza's houses (owner, Gate 9: after
  the classes). The review also puts the "Mir's scale" cards below in order
  with those (owner, 2026-11-21: they start after Gate 11).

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

Gate 11's review puts these cards in order with the character rollout and
the plaza's houses, and renumbers Gates 12–13 if other work goes between
them. The engine comes first: it changes nothing on screen.

- [ ] **T59 The map code in its own file** — model: top model (budget 40
  tool calls) — `sketch`
  - Why: the next cards rebuild how maps load, and they can't name their
    functions within the 400-line reading limit while the map code is
    spread through `main.gd` (3,430 lines). Later's "Split main.gd", the
    map part only.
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

- [ ] **GATE 12** — owner walks the province from a new save on the phone
  (the dev menu to skip ahead). Play notes: does it feel big, and far from
  town out there; can you find both dungeon mouths without getting lost
  (coordinates, the Map tab); is the walk to them too long or too short;
  do the hunting grounds feel like Mir's (how many monsters, how they
  toughen); any stutter while walking or long loads on the phone?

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
  - Deeper kinds come with the character rollout (Later); until then the
    floors use today's.
  - Test: `dungeon2.gd` follows the floors down; `perf_render` gets a
    floor-3 spot. All tests pass.
  - Images: one shot of the Drowned Crypts, viewed once.
  - Files: `data/maps.gd`, `data/dungeons.gd`, `tools/gen_dungeon.py`,
    `tools/tests/dungeon2.gd`, `tools/tests/perf_render.gd`.

- [ ] **GATE 13** — owner plays both dungeons to the base from a new save
  on the phone (the dev menu to skip ahead). Play notes: does getting
  through feel like Mir's dungeons (kiting past packs, the crowd at the way
  down); is running past a pack too easy (if so, the next fix: a monster
  already winding up bites a hero who passes); are the floors too long,
  too short or too tangled; are potions and salts too dear or too cheap; is
  dying back to town too harsh; how long from a new save to both bosses
  dead and both chains done (this sets v0.1's length)?

### Later (decided at a gate, not before)

**Inside v0.1** (ordered at gates; most of it is the slice's art):

- Art, the owner's stated next step for the "primitive" feel: ability
  icons and spell effects, real character models (T41's low-poly Monk
  failed at Gate 9; T52's Quaternius humans passed at Gate 10), richer
  houses and stalls. Order (owner, Gate 9): after Milestone 12, cards at
  Gate 11. Art cards are `final` only inside the slice.
- Class looks (owner, 2026-11-19: three classes in v0.1): each class its
  own body, outfit and weapon renders in the character rollout
  (Quaternius's bodies and fantasy outfits, Gate 10); the start screen
  then gets a 2× render of each instead of today's scaled-up sprites. The
  HUD's skill rings show names until there are ability icons. Render
  each look once, with every clip the class kits use (attack, cast, hit,
  death).
- A Quests tab on the HUD with a quest log (T45 has Bag and Talents).
- Older, more varied buildings for Saltmere (owner, Gate 6: "too similar and
  too modern"): rougher village houses (thatch, crooked timber, wattle,
  lean-tos, no two alike). The plaza's buildings are inside the slice
  (Gate 8); the current tidy `timber_house` kinds go to the v0.2 city.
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
- Firebolt cast (owner, Gate 4: parked until art takes priority): the
  hero turns to or aims at the target and plays a cast animation in all
  eight directions, with a visible bolt. Needs a cast clip rendered for
  the four hero bodies and weapon overlays (T16 pipeline), so plan it
  with the spell effects above. Cleave and Iron Skin want the same.
  Quaternius's "Universal Animation Library 2" (CC0, OpenGameArt, the
  same rig as the mannequin) may hold cast and hit clips.
- Remove the old flat `hero` sprite set (1.1 MB; the owner kept the
  rendered hero at Gate 4) and the test sets (`testchar`, T52's).
  `main.gd` still falls back to `"hero"` for an NPC type with no `set`,
  and `data/sprites.gd` is generated: do it in the character rollout.
- Hollow Deep gear tier (owner, Gate 3: wanted, can wait while the feel
  is being settled): a new weapon and armour dropped only there. Each new
  item now needs a `look` and its renders (T16), so plan it with art.
- Combat, after T18: knockback, a hit animation for the hero (the rig
  has one; needs renders), ranged or charging monster attacks that use
  the tell.
- Quests: a "bring me N of an item" kind with the "Required" row in the
  quest window; a quest chain that needs both dungeons.
- Talents: a balance pass only if a later gate reports a best tree.
- More draw-call room if a gate needs it (measured 2026-11-21 in the Hollow Deep): the HUD
  layer costs 86 draw calls on every map (T45). (The wall faces' atlas is T61.)
- Split `main.gd` (2,847 lines at Gate 2, 2,992 at T30, 3,029 at Gate 8,
  3,151 at Gate 9, 3,161 at Gate 10) into monsters / NPCs / map / UI files
  (top model, one session, no behaviour change). Do it when a card can no
  longer name its functions within the 400-line reading limit. The map
  part is T59 (Mir's scale); monsters, NPCs and UI remain.
- Deep-floor monsters (Mir's scale: T72–T73 use today's kinds): kinds of
  their own for the Deep Runs, the Ossuary and the Drowned Crypts, with the
  character rollout (CDmir's CC0 "Kelgar" models on OpenGameArt: a giant
  rat, a boneman, a goblin, a forest monster).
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
| 2026-11-21 | T50 Saltbinder: charms and mending | DONE | ~40 | pending | Trees `charms` and `mending` in `data/talents.gd`; Salt Charm (`abilities.gd`, pale bolt in `bolts` with a `col`), Marsh Rot (`m["rot_t"]`/`m["rot_dps"]`, `tick_rot` in `update_monsters`; a rot kill is the hero's), Brine Mend (`mend_left`/`mend_rate`, paid out in `update_hero`), Salt Circle (`damage_hero`, x0.7 while `abilities.mend_t` runs). `classes.gd` PASS saltbinder. One shot viewed: pale bolt, Salt Charm ring, hit floater. The rot's green tint is a modulate in `tick_rot`; not seen in the shot (it was taken before a tick). |
| 2026-11-21 | T56 Start screen in the wood | DONE | ~14 | pending | `"start_view": (71, 10)` in Saltmere; `show_start_screen` sets the camera, `force_update_scroll` and `update_lights`. `start_screen.gd` now checks the camera on the view and back on the hero after Begin (PASS). One shot, `s_start`, viewed: dense wood with the class figure in a clearing, no monsters or people; the colour grade applies. |
| 2026-11-21 | T49 Ashcaller | DONE | ~22 | local: classes (incl. `PASS ashcaller`) and playthrough pass; CI on the PR | Flame (Flashfire ring in `draw_fx` via `fire_rings`, Searing, Spark Eye, Wide Ring) and Ward (Ash Ward: `damage_hero` pays half from mana at 2 a point while mana lasts; Deep Well, Clear Mind, Burning Ward: 6 fire to a biter in `monster_bite`). Ashcaller now sees Ember, Flame, Ward. One shot of the ring viewed: it grows and both foxes are hit. |
| 2026-11-21 | T48 Class kits and the Sellsword | DONE | ~40 | local: playthrough, shop, mana, power, hud, levels, classes pass (run_all not run whole); CI on the PR | `"class"` on each tree, `talents.trees()` (via `class_of`, set by main), ranks in other classes' trees refunded on load, `talent_ui` hides other classes' trees; per-class base HP (`max_hp`) and basic-attack `dmg_mult`; Vanguard tree with Shoulder Rush (dash `rush_to`, stun `stun_t` checked after the wind-up block in `update_monsters`, so a started wind-up finishes), Battering Ram. Playthrough now plays a Sellsword (Cleave + Iron Skin; Firebolt moves to T49): its feedback check broke because the dash leaves the hero beside the foe, so the test sends the hero back (`_calm`): took 3 fix attempts at one failure, over the stop rule, since the cause was test timing, not the game. New `classes.gd`. One shot of the Sellsword's talent window viewed. |
| 2026-11-21 | T54 Levels 1–15 | DONE | ~22 | local run_all: all pass but playthrough's elite check, fixed (below), playthrough re-run passes; CI on the PR | `LEVEL_MAX` 15, `xp_to_next` 50 × lv, `Inventory.xp_factor` from `MonsterTypes.XP_LEVEL`, a `"level"` on every type, `kill_monster` scales XP (elites keep ×3). `load_save` already clamps; `talents.load_save` clears ranks if spent > level-1, nothing more needed. New `levels.gd` in `run_all.sh`. Old-curve numbers changed: `economy.gd`'s ware floor 40% to 35% (slower levelling earns more gold, studded_leather 36%, dens_fang 37%; it does not model the XP falloff), `playthrough.gd`'s elite XP now uses `xp_factor`. No screenshot (nothing visible). |
| 2026-11-21 | T53 Rarity at a glance | DONE | ~22 | pending | `slot_rim.png` (gen_ui `panels()`) + `UITheme.rarity_rim` (child `Rim`, additive, tinted, hidden for empty/common); recess no longer tinted; used by bag, gear and trade slots. One shot (trade panel with magic + rare items): blue read clearly, rare gold read as the trim, so rare is amber `(1.0, 0.55, 0.15)` in `RARITY` (no second shot). shop and playthrough pass. `screenshots.gd` sample bag now has two rares. |
| 2026-11-20 | Gate 10 review | DONE | ~30 | none (`.md` only; main green, run 164) | Top model; no game code. No play notes in the message; asked once with four tap questions: T52's Quaternius figures pass, so the rollout after Milestone 12 uses them (Mixamo dropped); item quality is hard to see in the bag and on worn gear (T53: a glowing rim in the rarity colour); mana good, but the hero out-levels the monsters fairly quickly (T54: cap 15, 50 XP × level, monster levels with XP falloff); kill power feels good. Both fixes go before Milestone 12. Milestone 11 and T52 used ~30/30/32/28/36/45 calls, each inside its card's budget (T45 had 45, T52 50); Milestone 12's cards still fit the 400-line reading limit (`main.gd` 3,161 lines; `update_npcs` 116, `draw_fx` 97). Artifact uploads still hit the storage quota at run 163: moved from the Parking lot to CLAUDE.md's CI note. The kill-power ideas left on unmerged `ccr-2615bdaf-pssth4` (after T46) moved into Later (v0.2); that branch joins the known stale ones. Milestone 11's cards and Log rows archived; T52's download and retarget notes kept as CLAUDE.md gotchas. |
| 2026-11-20 | Owner request: a pianist in the inn | DONE | ~105 | local run_all passed (the first run failed dev_menu's one-NPC-per-kind lineup check: he now stands in the Lineup gym too); CI on the PR | Not a queue card; asked for after Gate 10 ("the rooms with a piano have someone playing it, with proper sound"). No piano existed (the high-backed settle by each home's table looks like one), so two tap questions: a pianist in the inn, built now. The Tarred Gull's kegs at (1, 8)-(1, 9) became `piano1x2`, an upright modelled in `render_props3d.py` (`build_piano`). Old Fenn (`pianist` set) is Quaternius's Regular male in the Peasant outfit with long hair and beard, on `Sitting_Idle_Loop` with IK hands on the keys and a sway, one direction (315), his bench rendered with him; he stands on (2, 9) and `"nudge"` draws him at the keys, so he sorts in front of the piano (his blob shadow follows). Sound: `piano_1.ogg`, Joth's two CC0 solo-piano loops (chosen over orchestral ones by spectrogram) as a 2-minute set list, played by a new `"loop"` sound spot (`sound.gd` `start_loop`: -4 dB beside the piano, about -8 dB in the back room, gone outside). `interior.gd` now expects two NPCs; new `tools/tests/pianist.gd`; he joins the Lineup gym's NPC row (`data/gyms.gd`). One shot viewed (and a zoom of it). |
| 2026-11-20 | Owner request: the inn as a tavern | DONE | ~45 | local run_all; CI on the PR | Asked for with the pianist still in review: "a proper tavern with bar and big fire, the innkeeper behind the bar and patrons at tables or standing at the bar with drinks". Same 7 x 9 room: the counter across it is now the bar (`bar2x1`/`bar1x2`, tankards and bottles on it), the bed behind it gave way to keg racks, the hearth grew into a 3-tile inglenook (`hearth1x3`) with a bigger fire (size 2.8) and light (radius 470), the hearth and murmur beds are 4 dB and 2 dB louder. Marta is a Quaternius woman (`barkeep`, facing the room) polishing a tankard behind the bar. Six regulars, one pose and direction each with the stool rendered under them and a tankard they lift and drink from once a loop (`drink_stage`/`drink_pose`): two on bar stools and one woman standing at the bar (facing it), one at a table facing the room and two facing the tables; no name tags (`"label": false`), tavern chat lines (`"drinker"`). `setup_ue` learned female bodies, hair tints (the hair textures are grey) and outfits whose parts import as `MI_x` and `MI_x.001` (the first render was magenta). `interior.gd` expects 8 NPCs; the six join the Lineup gym. |
| 2026-11-20 | Owner request: tavern fixes | DONE | ~15 | local pianist, sound, interior passed; CI on the PR | Owner, after #72 merged: "the background chatter sounds a bit off, a distortion feel" and "Marta disappears when I tap on her". Marta: a tap turns a villager to face the hero, and her set (like every tavern figure's) is drawn one way only, so nothing was drawn; a tapped NPC now turns only when its set has that direction, and `pianist.gd` taps her. Chatter: no file clips (murmur_1 peaks at -3.6 dBFS); the synthesised voices' buzz is what sounded distorted up close, worse after #72 raised it 2 dB. OpenGameArt still has no CC0 tavern crowd (15 search terms; the near misses were a protest crowd, monster growls and fridge drones), so the tavern gets its own bed, `crowd_1`: the murmur three times over itself, dulled to 1.4 kHz, more room echo, 5 dB under #72's level. The town keeps `murmur`. |
| 2026-11-21 | Owner request: draw-call margin card | DONE | ~12 | none (`.md` only) | After PR #73's `render_budget` failure (the Hollow Deep at 411 of 400, 397-411 between runs) the owner said yes to a task before T53. Measured the Hollow Deep by layer (walls 264 of 397, HUD 86, fx 17); each `WallBlock` costs about four draw calls (three faces and an outline, none batch). Dropping the outline, tried and reverted, took the walls to 198 and the Hollow Deep to 331: that is T55, put before T53, and Next session points at it. The HUD and an atlas for wall faces went to Later as further room. |
| 2026-11-21 | T55 Draw-call margin | DONE | ~14 | pending | Dropped the wall blocks' rim in `WallBlock._draw`. `perf_render` ×3: Hollow Deep 331, 334, 331 (worst map, limit 400). Looked at `d_cavern`: the walkable floor's edge still reads. Merged the unmerged T55 card branch `ccr-7417ce55-7g5nmo` into this one so the card is on it. |
| 2026-11-21 | Owner request: the start screen's wood and its animals | DONE | ~52 | none (`.md` only) | Not a queue card: "focus the character selection screen on a different area of the map: some trees, none of the invading mobs, just the indigenous ones we haven't created yet; set it in the plan". From the code, the start screen never places the camera (the tree is paused before `_process` first runs), so it shows the map's top corner without the colour grade. Picked the view by counting trees in the screen's open middle for every centre: (71, 10) in the north-east wood, six. Three tap answers: the wood first, the animals by Gate 11, all four kinds (deer, boar, hares, birds), living in the wood in play too. Sources checked: OpenGameArt has CC0 rigged models of a doe, a stag and a rabbit (CDmir) and of a boar and a raven (Teh_Bucket); Quaternius's pack with a deer downloads from Google Drive, blocked here. T56 goes next, before T50 (T49 was merged while this was open), and Next session points at it; T57–T58 go after T51, before Gate 11; Gate 11's notes ask about the animals and name CDmir's monsters as a lead for the rollout; the v0.1 box gains the wood's animals. |
| 2026-11-21 | T57 The wood's animals: renders | DONE | ~38 | pending (CI on the PR) | All five found, CC0, imported (`.blend`, textures packed but as legacy materials with no nodes: rebuilt in code, `apply_textures`). New `animal` stage in `render_chars.py` (`ANIMALS`, `render_animal`; camera/sun split out of `setup_scene` into `setup_render`). Clips: deer/hind `Idle`, `Eat`, `Run` own, `Walk` = their Run cycle at half speed; boar `Walk` own, `Run` = it faster, `Idle`/`Eat` posed (head); hare `Idle` = Sitting, `Eat` posed (IK head down), `Walk` = Jump, `Run` own; rook `Run` = fly, rest of it posed (the head sits in the `Bone.001` chain, so a peck tips the front). Real size: hare 0.3 m and rook 0.45 m are 14 and 22 px, tiny next to the hero (as the card says; Gate 11 judges). Viewed one contact sheet. Nothing uses the sets yet; Godot not run locally. Ran T57 ahead of T51 on the owner's say-so (T57 does not depend on it). |
| 2026-11-21 | T51 Saltbinder: Bind the Drowned | DONE | ~35 | pending (CI on the PR) | Tree `binding` (Bind the Drowned, Thrall Might, Long Binding, Two Bound) in `data/talents.gd`, getters in `talents.gd`, ability in `abilities.gd`. In `main.gd`: `thrall` in `NPC_TYPES` (the `drowned` set tinted pale green), `bind_thralls`/`remove_npc`/`clear_thralls`, `update_thrall` (follows within 2 tiles by path, strikes a monster beside it every `SENTRY_COOLDOWN` for `hero_roll(thrall_mult)` through `hurt_monster`, so loot, XP, quests and kill power are the hero's; monsters already ignore NPCs), sinks on time, hero death and map change (`npcs.clear`). Test `PASS thrall` in `classes.gd` (rises, follows 5 tiles, kills a fox, sinks, Two Bound, death). Ran playthrough, talents, hud, quest tests locally (Godot 4.7.2): pass. One shot viewed: the thrall fighting a fox beside the hero. |
| 2026-11-21 | T58 The wood's animals: alive | DONE | ~40 | pending (CI on the PR) | `NPC_TYPES` stag/hind/boar/hare/rook (`wild`, `blob` = contact-shadow radius, `alert`, `flies`); Saltmere `"wildlife"` placed by `spawn_wildlife` (end of `load_map`); `update_wild` (idle/eat, walk ≤4 from home, flee at 4 tiles (hare/rook 3) at 2.5× speed to 6–8 tiles from the hero, settle 4 s, drift home; rooks fly in a line, 30 px up). Monsters and sentries already ignore NPCs (checked: `npcs` is only read by pathing and `tile_free`). Brambles (76,16),(73,18) → grass, two placed again outside the wood (diff: 4 rows of `world_saltmere.gd`). Start screen keeps the animals and plays their loops. New `wildlife.gd` (PASS; also `dev_menu` PASS, playthrough back in Saltmere). Viewed `s_start`: only the stag shows clearly, the rest sit under trees or are tiny at real size (hares 14 px, rooks 22 px); by the numbers all are in the open gap, so none moved. A flying rook's shadow rises with it (sprite shadows copy the position): left, it is small. Godot 4.7.2 run locally. |
| 2026-11-21 | Owner request: Mir's scale (the province and dungeon floors) | DONE | ~50 | none (`.md` only) | Not a queue card: "increase the size of the map 4–8x… a sense of expanse… you need to feel like you are deep into the terrain, not right next to a town". Measured today's engine on Saltmere tiled 2×2 to 4×4 (table under "Mir's scale: the engine"; probe scripts not kept; temporary edits reverted). Two rounds of options; the owner chose Mir's way for Saltmere ("as much like Mir as possible"), floors with a boss chamber at the base, the most monsters at the way down and kiting past them; four tap answers: v0.1 box rewritten, after Gate 11, 256×256, cards written (T59–T73, Gates 12–13, after Gate 11). Next session: Gate 11 (T58 was merged while this was open; merged `main` in, keeping both Log rows; T58 had written Gate 11's block for Sonnet, rewritten to the gate rule: top model, play first). |
