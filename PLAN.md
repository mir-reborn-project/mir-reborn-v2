# Mir Reborn — build plan

Read this file at the start of every session, after CLAUDE.md. It says what to
build next and how much effort a session may spend. **Economy of usage is the
first priority: a small finished task beats a large unfinished one.**
Finished milestones and older Log rows are in `PLAN_ARCHIVE.md`. Do not read
it unless a card points you there (gate reviews may grep it).

## Next session (the owner's instruction; rewritten at the end of every session)

- **Before starting:** check that this session's pull request has a green
  CI check, then merge it (never merge a red one). Then open the web build
  on itch.io (or install the APK from the `dev` release) and play for ten
  minutes; Dev → Go → Lineup shows the new figures (T52).
- **Model:** top model
- **Paste this as the first message:**

  > Gate 10 review. Read PLAN.md and run the review. Open a pull request when done. My play notes: <owner fills in>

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

## v0.1 — the finish line (owner, 2026-11-17)

Finish what exists; no new zones.

- **Content:** Saltmere with its interiors, the Warrens and the Hollow Deep;
  three classes chosen on a start screen (owner, 2026-11-19: Sellsword,
  Ashcaller, Saltbinder, each with three talent trees, mana and a kill
  power; Milestones 11–12); both quest chains; levels 1–15 (there is no
  level cap yet: setting one and the XP curve to reach it is part of
  finishing).
- **Length:** about two hours from a new save to both bosses dead and both
  chains done.
- **Done when** (confirmed by the owner at Gate 8):
  1. a new player gets from a new save to the end in about two hours
     without getting lost or stuck;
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

Milestones 1–10 are in `PLAN_ARCHIVE.md`. T31 (forge glow) is a tweak: the
owner sets the light in the dev menu (Lights tab) and pastes the Copy lines
into a tweak session. T32 (people at home) waits in Later until after the
slice (owner, Gate 8).

Gate 9, 2026-11-20 (four tap questions, no other play notes): the web build
loads on the owner's phone and draws the ground, so T42 worked and its
error panel goes (first step of T47; T43–T46 were built while this
review's pull request waited, at the owner's request). The T41 test character failed: "he
looks like he could be a deformed boss" (the low-poly pack's big stylised
head). T52 tests Quaternius's CC0 humans in regular proportions before
Gate 10, so the character rollout can start after Milestone 12 on a chosen
source (Mixamo, which needs the owner's downloads, if T52 fails too).
Sounds: "great as placeholders"; no swaps for now (the owner has no time to
go through each one). Order: classes first, Milestones 11 and 12 as
written, then the character rollout (three class looks, townsfolk,
monsters) and the plaza's houses, written at Gate 11. No answer on combat
feel; the farmhouse question is dropped (T30 fixed the door, no complaint
since); the forge light stays a tweak for any time.

### Milestone 11 — classes: start screen, mana and HUD

Owner request, 2026-11-19, outside a gate (archived Log row "Owner request:
classes, start screen and UI style"): three classes, picked on a screen before the
game loads; a UI that matches it; mana; stacking power from kills that
strengthens the skill the player marks. The classes are part of v0.1. The
owner picked carved dark stone with gold filigree (style A of the first
mock-ups) in the phone layout (style C): ancient and embellished, **no steel
and no rivets**. The target is `tools/mockups/ui_preview.gd`, rendered by
`tools/mockups/ui_options.gd` into `select.png` and `hud.png`; its layout
code may be lifted as it is (it loads files directly; game code uses
`load()`). Art: `ui/` from `tools/gen_ui.py` (procedural; re-run only when a
card says so). Fonts: `fonts/` (Marcellus SC for headings, Spectral for
text; OFL). Classes: `data/classes.gd` (names kept by the owner). The
figures stay mannequins until the character rollout.

- [x] **T43 Start screen** — model: Sonnet (budget 40 tool calls) — `sketch`
  - Lossless UI art first: `.gitignore` gets `!ui/*.import`; import
    `ui/*.png` with `"compress/mode": 0` (edit the generated `.import`
    files, re-import, commit them), so phones show the gold lines without
    block artefacts.
  - New `start_screen.gd`, a Control on its own CanvasLayer above the HUD
    (`process_mode` always), built like `build_select` in the mock-up:
    three class plaques on the left (tap to choose), the chosen class large
    in the middle (its `body`/`weapon` sets, Idle, facing "180", scale
    2.6), its stele on the right (name, role, text, ratings as runes, kill
    power), and Begin.
  - `main.gd` `_ready`, after `load_map`: unless a test script runs the
    game (`get_tree().get_script() != null`), show it: pause the tree, hide
    the hero and its shadow. Begin sets `inv.hero_class`, saves, fades the
    screen out over 0.5 s, unpauses and shows the hero.
  - A save with a class opens the screen with that class lit, **Continue**
    instead of Begin, and a small **New hero** button: after a confirm
    ("Start again? Your hero, bag, gold, talents and quests are lost.") it
    deletes `save.json`, `talents.json` and the quest save and reloads the
    scene. A save without a class (made before T43) picks one and keeps
    its level, gear and gold.
  - `inventory.gd`: `hero_class` ("" until chosen), saved and loaded. The
    class changes nothing in play yet (T44 and Milestone 12 do).
  - Test: new `tools/tests/start_screen.gd` (in `run_all.sh`): from no
    save, show the screen, pick the Ashcaller, Begin: `hero_class` is
    `ashcaller` and saved; show it again: Continue is offered; New hero and
    confirm: the save files are gone. Print `PASS start screen`. The
    playthrough must still pass (tests skip the screen).
  - Images: one shot of the screen with the Ashcaller chosen, viewed once;
    it should match the mock-up's `select.png`.
  - Files: new `start_screen.gd`, `main.gd` (`_ready`), `inventory.gd`,
    `.gitignore`, `ui/*.import`, new `tools/tests/start_screen.gd`,
    `tools/tests/run_all.sh`, `CLAUDE.md` (one code-map line).

- [x] **T44 Mana** — model: Sonnet (budget 30 tool calls) — `sketch`
  - `main.gd`: `hero_mp` and `max_mp()` = the class's `"mp"` +
    `"mp_per_level"` × (level − 1) + talents' `"mp"` stat; regeneration
    0.5 + 2% of `max_mp()` per second plus talents' `"mp_regen"`, always on;
    full on level-up and respawn. A hero with no class counts as the
    Sellsword.
  - Costs: a `"mana"` key on each ability talent in `data/talents.gd`
    (Cleave 8, Iron Skin 10, Firebolt 6). `use_ability` refuses when mana
    is short (a blue "Not enough mana" floater, no cooldown spent) and
    spends it when the ability goes off.
  - Mana Tonic: item `tonic` in `data/items.gd` (slot `"tonic"`, restores
    30 mana, value 40, in Odric's `SHOP_STOCK`); `inv.tonics` (max 5,
    saved, refilled wherever potions are); `drink_tonic()` shares the
    potion cooldown. Until T45: a "Tonic xN" button left of the potion
    button, and "MP a/b" in the HP line.
  - Test: new `tools/tests/mana.gd` (in `run_all.sh`): a cast spends its
    cost; at 0 mana `use_ability` fails and spends no cooldown; a tonic
    restores 30; a tonic can be bought from Odric. `PASS mana`. The
    playthrough and `shop.gd` must pass.
  - Images: none (the temporary button goes in T45).
  - Files: `main.gd` (`max_mp`, `update_hero`, `use_ability`,
    `drink_tonic`, `build_ui`/`update_ui`, the level-up and respawn
    refills), `abilities.gd`, `data/talents.gd`, `data/items.gd`,
    `inventory.gd`, new `tools/tests/mana.gd`, `tools/tests/run_all.sh`.

- [x] **T45 HUD** — model: Sonnet (budget 45 tool calls) — `sketch`
  - New `hud.gd`, built like `build_hud` in the mock-up, replaces
    `build_ui`'s title, HP and quest labels, the potion, bag and talent
    buttons and the ability row:
    - top left: the level medallion (its glass is `ui_orb.gdshader`'s
      orb), HP and mana gauges (its tube) with "a / b", the XP bar, the
      quest tracker under them;
    - bottom left: potion and tonic rings (tap to drink; the count; dimmed
      when empty or cooling);
    - bottom right: the skill arc: the marked ability (first owned until
      T46) in the big ring, the others in small rings; cooldown sweeps
      (`ui/cd_round.png` in a TextureProgressBar); dimmed when mana is
      short; the kill-power runes round the big ring stay hidden until T46;
    - right, under the minimap: Bag and Talents tabs (Quests waits for a
      quest log: Later);
    - the boss bar: `ui/gauge.png` as a NinePatchRect (34 px side margins)
      at the top centre, the name above it;
    - the chat log moves up to sit above the potion rings.
  - Keep `ability_buttons` (id → the ring's Button) and the functions the
    tests and the dev menu call; the Dev button stays.
  - Test: new `tools/tests/hud.gd` (in `run_all.sh`): after a hit the HP
    gauge's fill is hp / max; after a cast its ring shows a sweep; tapping
    the potion ring drinks one. `PASS hud`. All tests must pass.
  - Images: one shot of a fight in the plaza at noon, viewed once (compare
    with the mock-up's `hud.png`).
  - Files: new `hud.gd`, `main.gd` (`build_ui`, `update_ui`,
    `rebuild_ability_row`), `chat_ui.gd` (position), new
    `tools/tests/hud.gd`, `tools/tests/run_all.sh`, `CLAUDE.md`.

- [x] **T46 Kill power** — model: Sonnet (budget 30 tool calls) — `sketch`
  - Each kill adds a stack, up to the class's `"power_max"` (5). Eight
    seconds after the last kill they fall away one every 2 s. Each stack
    adds 10% to the marked ability. At the maximum, the marked ability's
    next use is **empowered**: double damage (Iron Skin and other effects
    with a duration last twice as long; heals heal twice as much) and it
    spends every stack; the big ring flashes gold and a floater says
    "<Power>!".
  - Marking: in the talent window each owned ability talent gets a small
    Mark toggle (the gold rune); one ability is marked at a time, saved in
    `talents.json` as `"marked"`; the first ability bought is marked by
    default.
  - The power's name is the class's `"power"` (Fury, Cinders, Tithe); the
    HUD's runes show the stacks. Stacks are not saved and reset on death
    and on map change.
  - Test: new `tools/tests/power.gd` (in `run_all.sh`): five kills give 5
    stacks; the marked ability then deals about double (fixed rolls) and
    the stacks go to 0; 20 s with no kill empties them. `PASS power`.
  - Images: one shot with three runes lit, viewed once.
  - Files: `main.gd` (`kill_monster`, `use_ability`, `update_hero`,
    `load_map`, `respawn_hero`), `talents.gd` (marked), `talent_ui.gd`,
    `hud.gd`, new `tools/tests/power.gd`, `tools/tests/run_all.sh`.

- [x] **T47 Panels in stone and gold** — model: Sonnet (budget 40 tool
  calls) — `sketch`
  - First, the T42 error panel goes (the owner saw the ground drawn at
    Gate 9): delete `web_errors.gd` and its line in `_ready`; in CLAUDE.md's
    shader gotcha its sentence becomes "`web_errors.gd` (removed in T47,
    in git history) showed a phone browser's errors on screen: restore it
    if a web build draws wrong."
  - `tools/gen_ui.py` adds nine-patch pieces in the same stone and gold and
    is run: `panel.png` (gold rule and corner filigree, 40 px margins),
    `button9.png` and `button9_down.png` (16 px margins), `slot.png` (an
    item slot). Commit their `.import` files lossless, as in T43.
  - New `ui_theme.gd` builds one Theme (panels, buttons and their states,
    labels, rich text; Marcellus SC headings, Spectral text); `main.gd`
    sets it on the window. The bag, talents, trade, quest and dev panels
    and the chat log drop their hand-made `StyleBoxFlat`s (`_box` in each)
    for the theme; bag and trade slots use `slot.png`. Colours that carry
    meaning stay (rarities, prices, can't-afford red).
  - Test: all tests pass (`shop.gd` presses buttons by node; keep
    positions and sizes).
  - Images: one shot of the bag and one of the trade panel (two allowed
    for this card), each viewed once.
  - Files: `tools/gen_ui.py`, `ui/`, new `ui_theme.gd`, `main.gd` (one
    line, and the `web_errors.gd` line in `_ready`), `web_errors.gd`
    (deleted), `CLAUDE.md` (the gotcha), `inventory_ui.gd`, `talent_ui.gd`, `shop_ui.gd`, `quest_ui.gd`,
    `dev_menu.gd`, `chat_ui.gd`.

- [x] **T52 Character test 2** — model: Sonnet (budget 50 tool calls) —
  `sketch` (a test render)
  - Why: "done when" item 4. Gate 9 failed T41's low-poly Monk ("he looks
    like he could be a deformed boss": the big stylised head). Quaternius
    also makes CC0 humans in regular proportions (both pages on
    quaternius.com say CC0, checked at Gate 9): "Universal Base
    Characters" (six bodies: Superhero, Regular and Teen, male and female;
    20 hairstyles; FBX, OBJ, glTF) and "Modular Character Outfits -
    Fantasy" (12 outfits from 62 parts made for those bodies, three colour
    textures each). Both have a humanoid rig; Gate 9 did not check whether
    its bone names match the UAL `Mannequin`'s (`UAL_GLB`).
  - Fetch: quaternius.com is allowed here, but its downloads are on
    itch.io (`https://quaternius.itch.io/universal-base-characters` and
    `https://quaternius.itch.io/modular-character-outfits-fantasy`), which
    is not. When the proxy refuses a host, propose that exact host with the
    environment tools (the owner approves on the phone). A free itch.io
    download takes the page's `csrf_token` and POSTs that each return a
    link (`<page>/download_url`, then the file's from the download page).
    Unpack into `tools/.cache/` (git-ignored). At most 12 tool calls on
    fetching.
  - Render: from one Regular male body, two `CHARS` entries in
    `tools/render_chars.py`: `testbase` in the plainest outfit (a
    villager) and `testbase2` in the most armoured one (how a Sellsword
    might look), the outfit's parts bound to the body's armature, one
    hairstyle, the darkest of the three textures. Clips: the pipeline's
    own Idle and Walk if the bone names match the `Mannequin`'s, otherwise
    the pack's own as T41 did. Then as T41: 8 directions, 128 px frames,
    feet at `FEET`, true height (1.83 m = 88 px), the sun and shadow
    passes, `"mute"`; then `tools/pack_sprites.py`. Leave every other set
    alone (T41's `testchar` stays until the rollout).
  - Game: two `NPC_TYPES` lines like `testchar` ("Test: Quaternius
    villager", "Test: Quaternius fighter"); the lineup puts them next to
    `testchar`.
  - Credits: a line in `tiles/CREDITS.md`.
  - Test: `PASS gyms` and the playthrough.
  - Images: one noon shot of the lineup (both, `testchar`, the townsfolk,
    sentry and merchant), viewed once.
  - Stop: if a page no longer says CC0; if the files aren't in hand after
    12 calls of fetching; if a model won't import or render at the right
    size after two attempts. Log what was tried; Gate 10 then picks
    Mixamo.
  - Files: `tools/render_chars.py`, `sprites/` and `data/sprites.gd` (from
    `pack_sprites.py`), `main.gd` (two `NPC_TYPES` lines), `data/gyms.gd`,
    `tiles/CREDITS.md`.

- [ ] **GATE 10** — owner plays the web build on itch.io (or the APK).
  Play notes: does the start screen read on the phone; are the HUD's rings
  and tabs big enough for a thumb; is mana too tight or too loose; does the
  kill power feel good; is any panel hard to read? **Characters (T52):**
  Dev → Go → Lineup: do the two new figures read as people, better than
  the mannequins? If yes, the rollout after Milestone 12 uses them; if
  not, Mixamo (an Adobe account; you download its files on a tablet or
  computer and upload them). Then Milestone 12.

### Milestone 12 — class kits

Each class gets its own numbers and three talent trees (four talents each:
the row-1 ability, two stat rows of three ranks, a capstone). Talent ids are
unique across classes. Skills, numbers and texts below are first drafts the
gates tune.

- [ ] **T48 Class kits and the Sellsword** — model: Sonnet (budget 45 tool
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

- [ ] **T49 Ashcaller** — model: Sonnet (budget 40 tool calls) — `sketch`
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

- [ ] **T50 Saltbinder: charms and mending** — model: Sonnet (budget 40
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

- [ ] **T51 Saltbinder: Bind the Drowned** — model: Sonnet (budget 40 tool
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

- [ ] **GATE 11** — owner plays each class from a new save (New hero on the
  start screen; the dev menu to skip ahead). Play notes: does each class
  feel different; is one too weak or too strong? The review then writes the
  character rollout (three class looks, townsfolk, monsters, on the source
  Gate 10 picked) and the plaza's houses (owner, Gate 9: after the
  classes).

### Later (decided at a gate, not before)

**Inside v0.1** (ordered at gates; most of it is the slice's art):

- Art, the owner's stated next step for the "primitive" feel: ability
  icons and spell effects, real character models (T41's low-poly Monk
  failed at Gate 9; T52 tests regular proportions), richer houses and
  stalls. Order (owner, Gate 9): after Milestone 12, cards at Gate 11. Art
  cards are `final` only inside the slice.
- Class looks (owner, 2026-11-19: three classes in v0.1): each class its
  own body and weapon renders in the character rollout; the start screen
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
- Level cap 15 and the XP curve to reach it in about two hours (v0.1 box).
- Quests: a "bring me N of an item" kind with the "Required" row in the
  quest window; a quest chain that needs both dungeons.
- Talents: a balance pass only if a later gate reports a best tree.
- Split `main.gd` (2,847 lines at Gate 2, 2,992 at T30, 3,029 at Gate 8, 3,151 at Gate 9) into monsters /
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
- Story (owner, 2026-11-20): `STORY.md`, a draft to pick from later, nothing
  built: twin gods woken under Saltmere's salt, the class chosen at the first
  meeting with them (the Warrens' boss), a dilemma at each boss meant to
  split players 50/50. A gate decides whether any of it comes into v0.1 (the
  quest and whisper text is the cheap part; moving the class choice changes
  the v0.1 box).

## Parking lot (one line each; reviewed at gates)

- CI artifact uploads still fail on the storage quota (run 151, 2026-11-20) though no artifact older than a day is left: no screenshots or test logs attached; the APK and web build still publish. Gate 10: check it cleared (GitHub recounts every 6–12 h).

## Log

Older rows are in `PLAN_ARCHIVE.md`.

| Date | Task | Status | Tool calls | CI | Notes |
|---|---|---|---|---|---|
| 2026-11-20 | Owner request: storyline | DONE | ~16 | none (`.md` only) | Not a queue card; no game code. Worked the owner's idea (a dead god's whisper leads to the first dungeon, twin gods wake together, the class is chosen at the first boss, a trolley-problem choice that splits players 50/50) into `STORY.md`: a shared core plus options to pick from later (three dilemmas, three takes on who whispered, three name sets). One line in Later (v0.2). Queue and "Next session" untouched. |
| 2026-11-20 | T43 Start screen (started with Gate 9 still unticked, at the owner's explicit request) | DONE | ~30 | local `start_screen` + playthrough + dev_menu passed; CI on the PR | `start_screen.gd` lifts the mock-up's layout; `main.show_start_screen` pauses the tree and hides the hero, people, effects and HUD (not when a test script runs the game); Begin/Continue saves `inv.hero_class` and fades out; New hero (confirm) deletes the three save files and reloads the scene. `ui/*.import` committed lossless. One shot, matches `select.png`. A save without a class gets Begin and keeps its level; New hero shows whenever a save file exists. `PASS start screen`. |
| 2026-11-20 | T44 Mana | DONE | ~30 | local mana, shop, playthrough; CI on the PR | `main.gd` `hero_mp`/`max_mp()`/`mp_regen()` (class mp + per level + talents' `mp`/`mp_regen`; no class = Sellsword), full on level-up and respawn; `"mana"` on the three ability talents (8/10/6), `use_ability` refuses short (blue floater, nothing spent). Mana Tonic (`tonic`, 30 MP, 40g, in Odric's stock; `inv.tonics` max 5, saved, refilled with potions; key E; shares the potion cooldown); temporary Tonic button and MP in the HP line until T45. Shop stock grid is now 5 columns so ten wares fit. New `tools/tests/mana.gd`. |
| 2026-11-20 | T45 HUD | DONE | ~32 | local hud, playthrough, shop, mana pass; CI on the PR | New `hud.gd` (medallion + orb, HP/mana tubes, XP bar, gold, quest tracker, potion/tonic rings, skill arc with `cd_round` sweeps, Bag/Talents tabs, NinePatch boss bar); `main.gd` drops the old labels and buttons (`ability_buttons` kept, shared with the HUD); chat log moved up to y 450; new `tools/tests/hud.gd`. Departures: gold shown beside the XP bar (no other home); the map-name/version label stays, small and faint at top centre. One screenshot viewed. |
| 2026-11-20 | T46 Kill power | DONE | ~28 | local run_all passed (incl. new power); CI on the PR | `abilities.gd` holds `power`/`power_idle` (+1 per looted kill up to the class's `power_max`; 8 s hold, then one lost every 2 s; reset on death and map change) and `power_factor` (+10% a stack, x2 when empowered); `use_ability` applies it to the marked ability's damage, Iron Skin duration and Unbroken heal, spends all stacks at max, shows "<Power>!" and flashes the ring (`hud.flash_ring`). `talents.gd` `marked` (saved in `talents.json`, first ability bought by default, `marked_id()`, `mark()`); `talent_ui.gd` Mark toggle on owned abilities; the HUD puts the marked ability in the big ring with `rune_off/on` runes along an arc over it. New `tools/tests/power.gd` (ratio test, not fixed rolls: empowered >= 1.3x a base cast). Mark toggle is a plain button, not the gold rune art (Panels card restyles). One screenshot viewed. |
| 2026-11-20 | Gate 9 review | DONE | ~40 | none (`.md` only; main green, run 151) | Top model; no game code. No play notes in the message; asked once with four tap questions: the web build loads on the phone and draws the ground (T42 confirmed; T47 now first removes the error panel); the T41 Monk "looks like he could be a deformed boss" (failed); sounds "great as placeholders", no swaps for now; classes first. M10 used ~19/16/28/50/36 calls (T37-T41) and ~30 for T42 over three sessions: T40 is the one over 40, after the owner's message widened it; T42's cause came from the on-screen error panel in one round trip. Sizes for M11-M12 stand. Added T52, a second character test (Quaternius's CC0 humans in regular proportions, with his fantasy outfits) before Gate 10; T51 now names one line of `load_map` (257 lines). T43-T46 were built while this review's pull request waited (owner's request), so the merge moved the error panel's removal from T43 to T47 and pointed Next session at T47. Checked quaternius.com (allowed here): both packs say CC0, their downloads are on itch.io (not allowed; T52 asks). Run 151: web build 62 MB on itch.io; artifact uploads still hit the storage quota (Parking lot). T37's Log row, left on an unmerged branch, archived with the M10 rows; the itch.io setup steps archived too. |
| 2026-11-20 | T47 Panels in stone and gold | DONE | ~36 | local run_all passed (all 15); CI on the PR | `web_errors.gd` deleted (CLAUDE.md gotcha reworded). `gen_ui.py` `panels()` adds `panel.png`, `button9.png`, `button9_down.png`, `slot.png` (committed with lossless `.import`). New `ui_theme.gd` builds the one Theme (Marcellus SC buttons and headings, Spectral text; variations `SlotButton`, `Heading`, `ChatPanel`); bag, talents, trade, quest, dev panels and chat log lose their `_box` StyleBoxFlats; slots use `slot.png` tinted by rarity (`UITheme.slot_style`). Departure: a window theme did not reach the panels (a Control inherits only from a Control or Window parent, and ours sit under CanvasLayers), so `main.gd` sets `theme` on each panel instead. Two screenshots (bag, trade) viewed. |
| 2026-11-20 | T52 Character test 2 | DONE | ~45 | local: `PASS gyms`, playthrough ends back in Saltmere; CI on the PR | Fetched both packs from itch.io (needed `quaternius.itch.io` and `itch.io` allowed; the file itself comes from an R2 mirror that was reachable): csrf POST `/download_url`, then POST `/file/<id>?source=view_game`. Departures: the free "Standard" packs hold only the Superhero base body (no Regular body), so the outfit files' Regular rig is used with the head, hands, neck of `Superhero_Male` (the rest deleted), hair `Hair_SimpleParted` / `Hair_Buzzed` and `Eyebrows_Regular`; the bone names are Unreal-style, not the Mannequin's, so `render_chars.py` `retarget()` copies the Mannequin's UAL clips by each bone's turn in armature space (works; idle/walk/jog look natural). `testbase` = Peasant (Peasant_2, the darkest), `testbase2` = Ranger (Ranger_3, hooded, pauldron). Sets `testbase`, `testbase2` (Idle, Run); two `NPC_TYPES` lines; lineup row has both next to `testchar`. Seen at noon: both read as regular men, not boss-like; the fighter's green hood is the brightest thing in the row (mute 0.8/0.9 left as is). One screenshot viewed. |
