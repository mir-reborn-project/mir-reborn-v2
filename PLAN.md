# Mir Reborn — build plan

Read this file at the start of every session, after CLAUDE.md. It says what to
build next and how much effort a session may spend. **Economy of usage is the
first priority: a small finished task beats a large unfinished one.**
Finished milestones and older Log rows are in `PLAN_ARCHIVE.md`. Do not read
it unless a card points you there (gate reviews may grep it).

## Next session (the owner's instruction; rewritten at the end of every session)

- **Before starting:** check that this session's pull request has a green CI
  check, then merge it (never merge a red one). If you have not yet done the
  one-time itch.io setup under "Owner setup: itch.io", do it now; after the
  first push that publishes, finish step 5 there. Then open the web build on
  itch.io (or install the APK from CI) and play for ten minutes, using the
  dev menu (Go tab: the Lineup and Arena gyms) to reach anything far away.
- **Model:** top model (Gate 8 review)
- **Paste this as the first message:**

  > Gate 8 review. Read PLAN.md and run the review. Open a pull request when done. My play notes: <owner fills in>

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
   with the GitHub tools. Ignore three known stale branches, duplicates
   left unmerged on purpose: `ccr-bf77fb54-1xxtyg` (T23),
   `claude/monster-attack-tells-xaec31` (T18) and
   `claude/t2-merchant-merge-twy626` (a T2 Log line). Never do a task that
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
  *Sketch*: existing or placeholder art only, no art-pipeline runs,
  expected to change; done when it works and reads. *Final*: only for work
  inside the approved slice (see "v0.1"), held to the slice's look.
  Nothing outside the slice is final until the slice is approved.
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
     the web build on itch.io (or install the APK from CI) and play for ten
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
Tell the owner to open the web build (or install the APK) and play for ten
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

## v0.1 — the finish line (owner, 2026-11-17)

Finish what exists; no new zones.

- **Content:** Saltmere with its interiors, the Warrens and the Hollow Deep;
  one hero; both quest chains; levels 1–15 (there is no level cap yet:
  setting one and the XP curve to reach it is part of finishing).
- **Length:** about two hours from a new save to both bosses dead and both
  chains done.
- **Done when** (proposed; the owner confirms or edits it at Gate 8):
  1. a new player gets from a new save to the end in about two hours
     without getting lost or stuck;
  2. every area meets the slice's look (below);
  3. combat and the town have sound;
  4. the hero, NPCs and monsters are no longer mannequin renders;
  5. it runs within budget on the owner's phone.
- Everything else (the coastal road, a larger town, a temple, more
  merchants) is v0.2 and waits in Later.

## The slice (proposed; the owner picks it at Gate 8)

One small piece taken to "this is the game" quality before anything else is
polished, so art is made once against a fixed target instead of being
redone (Saltmere's houses have had two generations, T22–T26 replaced the
first, and a third is in Later). Proposal: the plaza (Odric's stall and
the buildings round it), one street to a town gate, and a stretch of wilds
outside it with foxes; day and night; with sound and the new characters.
Once approved it is the look every other area is judged against. Until
then all art work is `sketch`.

## Owner setup: itch.io (once, before T33's CI run)

About ten minutes from a phone browser (for GitHub's settings pages, switch
the browser to its desktop site).

1. Make an itch.io account.
2. itch.io dashboard → **Create new project**: title "Mir Reborn (dev)",
   Kind of project **HTML**, Visibility **Draft** (only you can see it, when
   logged in). Save. Note the page address, `https://<you>.itch.io/<project>`.
3. itch.io → Settings → **API keys** → generate a new key and copy it.
4. GitHub → this repository → Settings → Secrets and variables → Actions:
   - **Secrets** tab → New repository secret: name `BUTLER_API_KEY`, value
     the key from step 3;
   - **Variables** tab → New repository variable: name `ITCH_TARGET`, value
     `<you>/<project>` (from step 2's address).
5. After the first CI run that publishes (T33's), open the project's
   **Edit** page once: on the `html5` upload tick "This file will be played
   in the browser", set the viewport to 1280 × 720, tick the mobile-friendly
   option (landscape) and the fullscreen button, and save. (itch.io may word
   these slightly differently.)

Then open `https://<you>.itch.io/<project>` on the phone while logged in. It
shows the last green push of any branch, so a pull request can be checked
before merging; the version in the top-left corner (`v0.0.<run>`) says
which build it is. Judge look, layout and feel there; judge speed on the
APK (a phone browser is slower than the installed app).

## Task queue

Milestones 1–8 are in `PLAN_ARCHIVE.md`. T31 (forge glow) was folded into
Gate 8; T32 is held for Gate 8 (below).

### Milestone 9 — see it fast

Process review, 2026-11-17 (owner asked how to work better). The owner can
only judge look and feel through a slow loop: card, session, CI twice
(3–6 min each), a 98 MB APK, then a ten-minute play at a gate every 3–5
tasks. The forge light (flagged at T25, built under the roof at T29, found
at Gate 7) and the farmhouse door (noticed at T27, found at Gate 7) both
took a gate to surface. This milestone shortens that loop before any more
content: a browser build per push, a dev menu to reach and set things by
hand, and two small test maps.

- [x] **T33 Web build on itch.io** — model: Sonnet (budget 25 tool calls)
  — `sketch`
  - `export_presets.cfg`: add `[preset.1]` named "Web", platform "Web",
    `runnable=true`, `export_filter="all_resources"`,
    `export_path="build/web/index.html"`, and under `[preset.1.options]`
    only these (Godot fills the rest with defaults, as it does for the
    short Android preset): `variant/thread_support=false` (single-threaded:
    runs on plain static hosting and on iPhone browsers),
    `variant/extensions_support=false`,
    `vram_texture_compression/for_desktop=true`,
    `vram_texture_compression/for_mobile=true` (phones need ETC2/ASTC;
    `project.godot` already imports it for Android),
    `html/canvas_resize_policy=2`, `html/focus_canvas_on_start=true`,
    `progressive_web_app/enabled=false`.
  - `.github/workflows/build.yml`:
    - after "Export APK", a step "Export web build": `mkdir -p build/web`,
      `timeout 10m "$GODOT" --headless --path . --export-release "Web"
      build/web/index.html`, then `test -f build/web/index.html` and
      `du -sh build/web`. The export templates the workflow installs
      already include the web ones.
    - after "Run game tests", a step "Publish web build to itch.io" with
      `if: success() && vars.ITCH_TARGET != ''` and
      `env: BUTLER_API_KEY: ${{ secrets.BUTLER_API_KEY }}` (secrets cannot
      be used in `if:`, so the script itself exits 0 with "no
      BUTLER_API_KEY secret: skipping" when it is empty). It downloads
      butler (`https://broth.itch.zone/butler/linux-amd64/LATEST/archive/default`,
      a zip; unzip into `$RUNNER_TEMP/butler`, `chmod +x`), runs
      `butler push build/web "${{ vars.ITCH_TARGET }}:html5" --userversion
      "v0.0.${{ github.run_number }} ${{ github.ref_name }}"`, and appends
      `Web build v0.0.<run>: https://<user>.itch.io/<project>` (split
      `ITCH_TARGET` at the `/`) to `$GITHUB_STEP_SUMMARY`.
  - `.gitignore`: add `build/`.
  - `CLAUDE.md`, CI paragraph: one sentence saying every green push also
    publishes a web build to the owner's draft itch.io page (`html5`
    channel, last push wins), and that phone speed is judged on the APK.
  - Files: `export_presets.cfg`, `.github/workflows/build.yml`,
    `.gitignore`, `CLAUDE.md`.
  - No images (the owner looks on the phone). Check: CI green; the run log
    shows "Export web build" wrote `build/web/index.html` (note its size in
    the Log); the publish step either pushed or printed "skipping". If the
    web export fails twice (a template, shader or export error), stop and
    log the first error line.

- [x] **T34 Dev menu** — model: Sonnet (budget 35 tool calls) — `sketch`
  - Why: on a phone, checking a far door, the town at night or a level-5
    price should take seconds, not ten minutes of walking. Gold and the
    Reset price went unjudged at three gates for this reason.
  - New `dev_menu.gd`, modelled on `shop_ui.gd` (reuse its `_box`/`_label`/
    `_button` look; buttons at least 64 px tall). No polish: rows of
    buttons in one panel with three tabs.
    1. **Go**: a button per place. Every map's `S`; in Saltmere each
       portal step (`portals`' `"tile"`, as `tools/tests/interior.gd`
       reads them; label with the portal's `"to"`), Odric, Warden Hale and
       Tolvar (the tile next to each); in the Warrens and the Hollow Deep
       the tile two steps from the boss. Same map: set `player`,
       `draw_grid` and `target` (as `put` in `tools/tests/screenshots.gd`);
       another map: `load_map(id, tile)`.
    2. **Time**: a slider over `daynight.time` (0–1), a Pause toggle
       (`daynight.paused`), and Dawn / Noon / Dusk / Midnight buttons. Only
       on maps with `"day_night"`.
    3. **Hero**: Level +1 and −1 (keep XP at 0, re-apply max HP), Gold
       +100 and +1000, Full heal, God mode (a toggle; `damage_hero` returns
       at once while it is on), and Spawn: a button per
       `MonsterTypes.TYPES` id that spawns it two tiles from the hero with
       `spawn_monster`, plus an Elite toggle (`force_elite`).
  - `main.gd` hooks only: `const DEV_MENU := true` near `VERSION`; in
    `build_ui` a small **Dev** button in a top corner clear of the minimap
    and the HUD (hidden when `DEV_MENU` is false) that opens and closes the
    panel; taps on the panel must not move the hero (as the trade panel);
    the god-mode check in `damage_hero`.
  - Test: new `tools/tests/dev_menu.gd`, added to `run_all.sh`: press
    every Go entry and check the hero ends on a walkable tile of the
    named map; set Midnight and check `daynight.lamps_on()`; Level +1
    raises `inv.level` and `max_hp()`; each Spawn adds one monster. Print
    `PASS dev menu`. The playthrough must still pass (the panel starts
    closed).
  - Images: one screenshot with the panel open on the Go tab, viewed once.
  - Files: new `dev_menu.gd`, new `tools/tests/dev_menu.gd`,
    `tools/tests/run_all.sh`, `main.gd` (the hooks above).

- [x] **T35 Light tweaks** — model: Sonnet (budget 30 tool calls) —
  `sketch`
  - A fourth tab, **Lights**, in `dev_menu.gd`, for the current map's
    `"lights"` and `"fires"` (format: `data/maps.gd`, Saltmere's entries):
    - rows nearest the hero first, at most 6. A light: strength (0–3, steps
      of 0.05), radius (50–600), lift (0–120), and four buttons that move
      its tile by one. A fire: size (0.5–4), lift (0–120), four buttons
      that move `at` by 0.1. **Remove** on each row;
    - **Add light here** (the hero's tile, lift 40, radius 300, strength
      1.0) and **Add fire here** (the hero's tile as a `Vector2`, lift 0,
      size 1.7);
    - the map data are consts, so the tab edits deep copies kept in
      `main.gd` as `dev_overrides[map_id] = {"lights": [...], "fires": [...]}`,
      and `load_map` reads `lights` and `fires` from there when present.
      Light edits show at once (rebuild `map_lights` the way `load_map`
      does); fire edits apply by `load_map(map_id, player)` when a slider
      is released. Overrides are not saved;
    - **Copy** writes the two lines exactly as `data/maps.gd` has them
      (`"lights": [{"tile": Vector2i(25, 47), "lift": 45, "radius": 360.0,
      "strength": 1.3}, …],` and `"fires": [{"at": Vector2(25.0, 46.6),
      "lift": 40, "size": 1.7}, …],`), puts them on the clipboard
      (`DisplayServer.clipboard_set`) and also shows them in a read-only
      `TextEdit` the owner can select from, since a browser may block the
      clipboard. The owner pastes them into a tweak session.
  - Note: Saltmere draws map lights only out of full daylight
    (`update_lights` skips lights when the ambient is white), so the tab
    says "set the time to night to see lights" in daylight.
  - Test, in `tools/tests/dev_menu.gd`: add a light and change its
    strength, `map_lights` has it; the Copy text's arrays read back with
    `str_to_var` to the same values; add a fire, it survives the reload.
    Print `PASS dev lights`.
  - Images: one night screenshot with a light added and the tab open,
    viewed once.
  - Files: `dev_menu.gd`, `main.gd` (`dev_overrides`, the `load_map`
    read), `tools/tests/dev_menu.gd`.

- [x] **T36 Gyms** — model: Sonnet (budget 30 tool calls) — `sketch`
  - Two small test maps in a new `data/gyms.gd` (`const GYMS`, the
    `data/maps.gd` format), loaded by `load_map` for ids it finds there (as
    it does `Interiors.build`), reached only from the dev menu's Go tab
    (no portals; the Go tab's Saltmere `S` brings you back):
    1. `gym_lineup` "Lineup": about 24×10 tiles of grass and cobble, the
       Saltmere theme, `day_night` and `sun` as Saltmere has them. In
       rows, standing still: one of every `NPC_TYPES` kind (wander 0),
       one of every `MonsterTypes.TYPES` monster as a dummy (a
       `"dummy": true` key that `update_monsters` skips: no AI, no
       attacks, no respawn), and along the back one of each of Saltmere's
       prop chars. It is for judging characters and props side by side at
       real size, and later a new character render next to the mannequin.
    2. `gym_arena` "Arena": a 14×14 floor inside a ring of wall, the
       Warrens theme, hero in the middle, no spawns; the dev menu's Spawn
       buttons fill it. For judging combat feel.
  - Test, in `tools/tests/dev_menu.gd`: both load; the lineup has one
    sprite per NPC kind and per monster type and no dummy moves in 5
    seconds; in the arena the hero has a path to all four inner corners.
    Print `PASS gyms`.
  - Images: one shot of the lineup at noon, viewed once.
  - Files: new `data/gyms.gd`, `main.gd` (the `load_map` lookup, the dummy
    skip in `update_monsters`), `dev_menu.gd` (two Go entries),
    `tools/tests/dev_menu.gd`.

- [ ] **T32 People at home** — HELD for Gate 8 (2026-11-17: interiors are outside the proposed slice; the gate decides from the owner's room notes): do not start. Model: Sonnet (budget 30 tool calls) — `sketch`
  - The owner found some rooms too empty but did not say which. Every
    interior gets one person, using existing NPC kinds and sprite sets
    only (no art):
    - cottages and townhouses: a resident, a new `NPC_TYPES` entry
      `"resident"` (set `townsfolk`, wander 2, not clickable, names of
      the session's choosing in the town's tone, a tint unlike Marta's);
    - warehouses: a `"warehouse_hand"` (set `farmer`, wander 2, name
      "Warehouse Hand").
    - `Interiors.build` sets `"npcs"` to `{"A": <kind>}` and puts `A` on a
      free floor tile away from `S` and off the path from `S` to the far
      corner (the front room of a townhouse).
  - The 10x8 warehouse also gets a second row of `k` along the west
    wall, if the floor rule still holds (at least 40% free, a path to the
    far corner).
  - Files: `data/interiors.gd`, `main.gd` (two `NPC_TYPES` lines only),
    `tools/tests/interior.gd` (each interior has exactly one NPC; the
    free-floor and path checks treat the NPC's tile as blocked).
  - Images: `i_townhouse.png` once.
  - Check: `PASS interior template`, `PASS interior doors` and the
    playthrough.

- [ ] **GATE 8** — owner plays the web build (or the APK) with the dev
  menu. Play notes should cover:
  - **The slice:** is the proposal above the right piece? Confirm or edit
    the v0.1 "done when" list.
  - **Forge light (was T31):** at night outside the smithy, Dev → Lights →
    Add light here, tune it until it reads from the street, Copy, and paste
    the lines into the notes. The review hands them to a tweak session.
  - **Farmhouse:** can you walk in from town now?
  - **Combat, in the arena:** does ten minutes of fighting make you want to
    keep going? What is missing first: sound, hit reactions, monster
    variety, something else?
  - **Rooms:** still too empty? Which kind? (Decides T32.)
  - **Characters:** a Mixamo test (free rigged characters and animations,
    allowed in games but the raw files may not be shared; needs an Adobe
    account and is awkward on a phone, easier on a tablet in desktop mode)
    or another source?
  - **Sound source:** CC0 sounds a session can fetch itself (OpenGameArt,
    Kenney), or the free Sonniss GDC bundles (huge downloads; the owner
    would have to pick and upload files)?
  - The review writes Milestone 10 inside the slice; proposed first: combat
    sound, then a one-character render test in the lineup gym.

### Later (decided at a gate, not before)

**Inside v0.1** (ordered at gates; most of it is the slice's art):

- Art, the owner's stated next step for the "primitive" feel: ability
  icons and spell effects, real character models, richer houses and
  stalls. Needs its own plan at a gate; art cards are `final` only inside
  the approved slice.
- Older, more varied buildings for Saltmere (owner, Gate 6: "too similar and
  too modern"): rougher village houses (thatch, crooked timber, wattle,
  lean-tos, no two alike). Decide with the slice; the current tidy
  `timber_house` kinds go to the v0.2 city.
- Town wall, gates and lighthouse: the same true-size check as the
  houses (the lighthouse is still the old 3x3 render).
- Sound (owner, Gate 4, moved up by the 2026-11-17 review as the cheapest
  lever on feel): CC0 effects and one ambient loop per map as named files
  in `sounds/`, a small `sound.gd` pool; source chosen at Gate 8.
- Firebolt cast (owner, Gate 4: parked until art takes priority): the
  hero turns to or aims at the target and plays a cast animation in all
  eight directions, with a visible bolt. Needs a cast clip rendered for
  the four hero bodies and weapon overlays (T16 pipeline), so plan it
  with the spell effects above. Cleave and Iron Skin want the same.
- Remove the old flat `hero` sprite set (1.1 MB; the owner kept the
  rendered hero at Gate 4). `main.gd` still falls back to `"hero"` for an
  NPC type with no `set`, and `data/sprites.gd` is generated: do it in
  the next task that runs `pack_sprites.py`.
- Hollow Deep gear tier (owner, Gate 3: wanted, can wait while the feel
  is being settled): a new weapon and armour dropped only there. Each new
  item now needs a `look` and its renders (T16), so plan it with art.
- Combat, after T18: knockback, a hit animation for the hero (the rig
  has one; needs renders), ranged or charging monster attacks that use
  the tell.
- Level cap 15 and the XP curve to reach it in about two hours (v0.1 box).
- Quests: a "bring me N of an item" kind with the "Required" row in the
  quest window; a quest chain that needs both dungeons.
- Talents: a balance pass only if a later gate reports a best tree.
- Split `main.gd` (2,847 lines at Gate 2, 2,992 at T30) into monsters /
  NPCs / map / UI files (top model, one session, no behaviour change). Do
  it when a card can no longer name its functions within the 400-line
  reading limit.
- Before any public release: a smaller APK through a custom engine build
  without 3D (the engine library is 76 MB of the 98 MB download).

**v0.2 and later** (not before v0.1 is done):

- A coastal road (owner, after Gate 6): the world follows a road along
  the coast, zone to zone (separate maps joined by edge portals, as the
  dungeons are, so phone memory stays flat). A larger, more built-up
  fishing town further along it uses the current `timber_house` kinds,
  with new kinds: a town hall and a temple (original faith, no real-world
  or borrowed religions). Saltmere then becomes the older village at one
  end.
- Merchant: a dungeon-gear smith; rotating stock.
- Talents: a fourth tree or more ranks if the level cap rises.

## Parking lot (one line each; reviewed at gates)

- (empty)

## Log

Older rows are in `PLAN_ARCHIVE.md`.

| Date | Task | Status | Tool calls | CI | Notes |
|---|---|---|---|---|---|
| 2026-11-17 | T36 Gyms | DONE (CI pending) | ~30 | see PR | `data/gyms.gd` (`gym_lineup`, `gym_arena`), two Go entries, `load_map` lookup, `"dummy"` map key (dummies skip AI, sentries, elites). Local: `PASS gyms`, playthrough back in Saltmere, one lineup shot viewed. Test waits a frame before loading the gym (chunks freed in the same frame draw once against the new map). |
| 2026-11-17 | T34 Dev menu | DONE (CI pending) | ~25 | see PR | `dev_menu.gd` with Go/Time/Hero tabs, Dev button top right, `god_mode` hook. Local: `PASS dev menu`, playthrough passes, one screenshot viewed. Go to a portal stands on the tile beside it (standing on it would enter the building). |
| 2026-11-17 | T33 Web build on itch.io | DONE (CI pending) | 12 | see PR | Web preset, export step and butler publish step added; Godot not run locally, so the web export size is unconfirmed until CI. |
| 2026-11-16 | Gate 7 review | DONE | ~20 | none (PLAN.md only; main green, run 109) | Top model; no game code. T29 (PR #41, green) left no Log line and did not rewrite "Next session"; its diff is 4 lines in `maps.gd`. T27/T28 used 30/20 calls against 40, so task sizes stand. Asked once for the notes: interiors match the inn; some too empty (kind unnamed); forge hidden under the roof; can't get into the farmhouse. Traced the farmhouse to the town wall hiding its step and a 75-tile walk from `S` (map and portal are fine); a gate at (34, 43) makes it 24 ((35, 43) opens onto the inn corner). Milestone 8 written: T30 farmhouse gate, T31 forge spill light, T32 people at home (from Later), Gate 8. Parking lot empty. |
| 2026-11-16 | T30 Farmhouse gate | DONE | ~14 | pending (CI run for this push) | Gate `put(34, 43, "d")` in `gen_world.py`; only that tile of `world_saltmere.gd` changed. New `door_walk_checks` in `interior.gd` (`PASS interior doors`): walks from `S` are 11-35 tiles, farmhouse 24 (was 75). Local run: interior passes; playthrough left to CI. |
| 2026-11-17 | T35 Light tweaks | DONE (CI pending) | ~28 | see PR | Lights tab in `dev_menu.gd` (nearest 6 rows, sliders, move, Remove, Add light/fire here, Copy + read-only TextEdit); `dev_overrides` + `rebuild_map_lights` in `main.gd`. Local: `PASS dev lights`, playthrough ends back in Saltmere, one night screenshot viewed. Departures: dev-menu info line shortened (no gold) so it clears the fourth tab. |
| 2026-11-17 | Process review (owner asked) | DONE | ~45 | none (`.md` only) | Top model; no game code. Owner asked how to work better. Found: the loop to the owner's eyes is slow and blind (forge light and farmhouse each took a gate), art made at final quality before the look is set (houses redone, a third version in Later), 13 of ~43 sessions spent on process, PLAN.md 97 KB read every session. Owner chose: itch.io draft page for a web build, phone only (no editor), v0.1 = finish what exists. Changes: M1–M8 cards and older Log rows moved to `PLAN_ARCHIVE.md`; "No images" replaced by "One look"; `sketch`/`final` cards; v0.1 box and fence; slice proposal; Tweaks section; Milestone 9 (T33 web build, T34 dev menu, T35 light tweaks, T36 gyms); T31 folded into Gate 8; T32 held for Gate 8; Later split into v0.1 and v0.2. Follow-up: a Sonnet session started before this pull request was merged and stopped at the in-step check, as it should, but its `git branch -r --no-merged` found nothing (its clone knew only `main`); step 2 now fetches every branch, checks open pull requests and names the three stale branches. |
