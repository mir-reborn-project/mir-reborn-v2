# Mir Reborn — build plan

Read this file at the start of every session, after CLAUDE.md. It says what to
build next and how much effort a session may spend. **Economy of usage is the
first priority: a small finished task beats a large unfinished one.**

## Next session (the owner's instruction; rewritten at the end of every session)

- **Before starting:** merge the T8 pull request once CI is green.
- **Model:** Sonnet
- **Paste this as the first message:**

  > Read PLAN.md and do the next task: T6 Elite monsters (6% of ordinary
  > monsters spawn as tougher elites with extra loot). One task, then stop.

## How a session works

1. The owner starts a **new session** on the model named in "Next session"
   above and pastes its message. Do the first unticked task in the queue
   below. One task per session, then stop.
2. Use the model named on the task card. If you are a larger model than the
   card names, say so in one line and carry on.
3. Follow the usage rules. If a stop rule triggers, stop.
4. Finish with the end-of-session steps.

The owner does not plan tasks or answer design questions mid-task. The cards
already hold the decisions; where a card is silent, pick the simplest option
and note it in the log.

## Usage rules (apply to every task)

- **Scope.** Touch only the files the card lists, plus small hooks in
  `main.gd`. No refactors, no optimisation, no art, no "while I'm here" fixes.
  Put any idea or unrelated bug in the Parking lot as one line.
- **Reading.** Never read `main.gd` whole. `grep -n "^func " main.gd`, then
  read only the functions the card names (about 400 lines at most per task).
  Do not re-read a file you have already read this session.
- **New code goes in new files** (`shop_ui.gd`, `data/quests.gd`…), modelled
  on `inventory_ui.gd` / `data/items.gd`, so `main.gd` stops growing.
- **No images.** Do not take, open or view screenshots. Do not run Blender or
  any `tools/gen_*`/`render_*` script unless the card says so.
- **No subagents, no web search, no artifacts, no long explanations.**
- **Verifying.** Either run the headless playthrough locally with the output
  cut short (`… -s tools/tests/playthrough.gd 2>&1 | tail -15`), or push and
  read the CI pass/fail table. At most **3** verification runs per task.
- **Performance is frozen.** It is well inside budget; do not measure or tune
  it unless CI's render_budget test fails.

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
   result, one sentence of notes.
3. Rewrite the "Next session" block at the top for the first unticked item:
   - a task: the model on its card, and a message of the form "Read PLAN.md
     and do the next task: <id and name> (<one clause from the card>). One
     task, then stop.";
   - a `GATE`: model "top model", "Before starting" tells the owner to
     install the APK from CI and play for ten minutes, and the message is
     "Gate <n> review. Read PLAN.md and run the review. My play notes:
     <owner fills in>";
   - if this session STOPPED, add that and the reason to "Before starting".
4. Commit, push to the session's branch, and open a pull request to `main`
   (the owner has asked for this here; they merge it when CI is green).
5. Final message to the owner: what changed and the CI result in three lines
   at most, then the "Next session" block copied word for word.

## Gates (owner oversight)

A `GATE` line in the queue is a hard stop. Do not start the task after it.
Tell the owner to install the APK from CI and play for ten minutes.

At a gate the owner starts one **review session on the top model** with their
play notes. That session reads the Log, checks tool-call counts against the
40-call budget, re-sizes or re-orders tasks, writes cards for the next
milestone, and clears the Parking lot. It writes no game code. This is the
only planned use of the top model.

## Task queue

### Milestone 1 — a reason to play

- [x] **T1 Levels and XP** — model: Sonnet
  - Monsters give XP (`xp` field in `data/monster_types.gd`; default from max
    HP). Level-up raises hero max HP and damage by a small fixed step; show a
    banner and floater. Level and XP are saved with the inventory save.
  - Files: `data/monster_types.gd`, `inventory.gd` (store level/xp, save/load),
    `main.gd` (`kill_monster`, `max_hp`, `hero_hit_monster`, `stats_text`).
  - Check: playthrough bot ends "back in Saltmere" and prints `PASS level`
    when hero level > 1 at the end.

- [x] **T2 Merchant** — model: Sonnet
  - **Do not build a merchant.** One already exists (Odric the Pedlar,
    `shop_ui.gd`, `tools/tests/shop.gd`) on branch `ccr-46ba49c9-vgl2lx`,
    along with six art commits (ground shader, see-through buildings, sun
    shadows, 3D stalls/props). The owner chose a full merge of that branch.
  - Do: `git fetch origin ccr-46ba49c9-vgl2lx`, then
    `git merge origin/ccr-46ba49c9-vgl2lx` into the working branch. The only
    conflict is `main.gd`: keep both sides (T1's XP/level code and the
    branch's merchant/art code). Read only the conflict hunks. Do not re-run
    Blender or any `gen_*`/`render_*` script; the branch's assets are
    committed.
  - Files: `main.gd` (conflict hunks only); `tools/tests/shop.gd` only if the
    check below needs it.
  - Check: CI green with the shop test in `run_all.sh` passing (gold goes up
    after a sale; make it print `PASS shop` if it doesn't); playthrough still
    ends "back in Saltmere"; T1's level-up still works. Draw calls and texture
    memory stay inside the CLAUDE.md limits — if not, stop and log it.

- [x] **T3 Quest-giver** — model: Sonnet
  - New `data/quests.gd`: a chain of three quests for one NPC — kill N of a
    wilds monster, reach the Warrens, kill the boss. Rewards: gold, XP, one
    item. Tapping the NPC shows the current quest or pays out. Progress is
    saved. A one-line tracker sits under the HP label.
  - Files: new `data/quests.gd`, new `quests.gd` (state + save), `data/maps.gd`,
    `tools/gen_world.py` + `data/world_saltmere.gd` (one placement, as in T2),
    `main.gd` (`kill_monster`, `load_map`, `update_ui`, NPC tap from T2).
  - Check: bot takes the quest before leaving town and prints `PASS quest`
    when the boss quest is complete at the end.

- [x] **GATE 1** — reviewed 2026-11-15. Owner: quest mechanics ran perfectly;
  the conversation needs a proper window (T4).

### Milestone 2 — more to do

- [x] **T4 Quest window** — model: Sonnet
  - Owner's request: talking to Warden Hale opens a conversation window in
    the style of classic World of Warcraft quest dialogs, replacing the
    banner lines. Same dark panel look as `shop_ui.gd`; original wording and
    layout details, no copied art.
  - New `quest_ui.gd`, modelled on `shop_ui.gd` (reuse its `_box`/`_label`/
    `_button` style and `InventoryUI.icon_of` for thumbnails). A panel on the
    left half of the screen, top to bottom: giver name; quest title (gold);
    the quest text, word-wrapped; "Objective" line with progress (for
    example "Foxes slain 1/3", from new `objective` strings in
    `data/quests.gd`); "Rewards": the item's icon thumbnail with its name
    (only if the quest has an item), then gold and XP; buttons at the bottom.
  - Four states, chosen by `quests` state when the window opens:
    1. chain not started: quest 1 text, **Accept** and **Decline**. Accept
       calls `quests.start()`; Decline just closes. (The quest no longer
       starts on first talk.)
    2. current quest not complete: its text and progress, **Goodbye**.
    3. current quest complete: its `done_text` and rewards, **Complete
       Quest**. Pressing it pays out (move the payout code out of
       `talk_to_giver` into a `main.gd` function the panel calls), then the
       window shows the next quest in state 2 (later quests are accepted
       automatically), or state 4 after the last.
    4. chain finished: the farewell line, **Goodbye**.
  - Rewards show in every state so the player sees what they are working
    for. Buttons at least 64 px tall (phone). The window closes like the
    trade panel: on its button, on walking more than `TRADE_LEAVE` tiles
    away, on map change; taps on it must not move the hero. Keep the
    "Quest complete - return to" banner and the tracker line.
  - No quest needs a carried item yet; build the reward row so a "Required"
    row with the same thumbnails can be added later, but do not add it now.
  - Files: new `quest_ui.gd`, `data/quests.gd` (`objective` strings),
    `main.gd` (`build_ui`, `talk_to_giver`, `load_map`, `update_ui` and the
    input guard the trade panel uses), `tools/tests/playthrough.gd` (the bot
    opens the window and presses the buttons through the panel's functions),
    `tools/tests/screenshots.gd` (one new shot `w_quest` with the window
    open on the offer), `tools/tests/run_all.sh` (also delete `quests.json`
    before the run).
  - Images: exception to the no-images rule — if `xvfb-run` is installed,
    view `w_quest.png` **once** to check nothing overlaps or runs off the
    panel; otherwise skip and say so in the log.
  - Check: playthrough ends "back in Saltmere" with `PASS quest` and
    `PASS level`; add `PASS quest window` printed when the window was
    visible after the first talk and hidden after Accept.

- [x] **T5 Second dungeon** — model: Sonnet
  - A second cave reached from the Saltmere wilds, built only from existing
    tiles, props and monsters. Copy the `warrens` entry in `data/maps.gd` as
    the pattern: new inline rows (about the same size, a different shape:
    one long winding passage with three side chambers and a boss room), a
    colder colour grade (blue-green instead of ember), its own original
    name. Monsters: tougher variants in `data/monster_types.gd` (same
    sprite sets with a tint, about 1.6x HP and damage, more XP) and a boss
    variant of Old Ember with a new name and tint, about 1.5x stats.
  - One new cave-mouth placement in `tools/gen_world.py` on the far side of
    the map from the Warrens entrance, appended after existing placements
    so spawns stay stable; regenerate `data/world_saltmere.gd` (this one
    `gen_world.py` run is allowed).
  - Files: `data/maps.gd`, `data/monster_types.gd`, `tools/gen_world.py`,
    `data/world_saltmere.gd`, `main.gd` only if a portal hook is hard-coded
    to `warrens`, `tools/tests/perf_render.gd` only to add the new area.
  - Check: existing playthrough unchanged and passing; a short new test
    `tools/tests/dungeon2.gd` (added to `run_all.sh`) loads the new map,
    confirms a path exists from the entrance to the boss room, and prints
    `PASS dungeon2`. render_budget still passes.

- [ ] **T6 Elite monsters** — model: Sonnet
  - Each ordinary monster has a 6% chance to spawn as an elite: a tint, 1.15
    scale, 2.5x HP, 1.5x damage, 3x XP, a name prefix shown over its HP bar,
    and one guaranteed extra roll on its loot table at the next rarity up.
    Never bosses; never within 12 tiles of a town spawn point. Numbers live
    in one `ELITE` constant in `data/monster_types.gd`.
  - Files: `data/monster_types.gd`, `main.gd` (monster spawn function,
    `kill_monster`, `drop_loot`, the HP-bar draw).
  - Check: playthrough passes; the bot forces one elite spawn, kills it and
    prints `PASS elite` when it gave 3x XP and dropped loot.

- [ ] **T7 Merchant stock by level** — model: Haiku
  - `SHOP_STOCK` entries in `data/items.gd` get an optional `"lv"` (minimum
    hero level, default 1). Add three better wares at levels 3, 5 and 7 from
    existing items. `shop_ui.gd` lists only wares the hero's level allows.
  - Files: `data/items.gd`, `shop_ui.gd`, `tools/tests/shop.gd`.
  - Check: shop test still passes and prints `PASS stock tiers` when a
    level-1 hero sees fewer wares than a level-7 hero.

- [x] **T8 Talent points and passive talents** — model: Sonnet (added at the owner's request, done before T6/T7)
  - One point per level, three small trees (Might, Vigor, Fortune), Talents panel (button or `T`).
  - Files: new `data/talents.gd`, `talents_ui.gd`, `inventory.gd` (ranks, saved), `main.gd` hooks, `tools/tests/playthrough.gd` (`PASS talents`).

- [ ] **GATE 2** — owner plays the APK; review session plans Milestone 3.

### Later (decided at a gate, not before)

- A quest for the second dungeon and a second quest-giver (after T5; reuses
  the T4 window, including the "Required" item row).
- Split `main.gd` into monsters / NPCs / map / UI files (top model, one
  session, no behaviour change).
- Day/night cycle; new art; paid art swap.

## Parking lot (one line each; reviewed at gates)

- Talents have no respec yet (points are permanent).
- (empty — cleared at Gate 1. Stale `quests.json` between local test runs: folded into T4.)

## Log

| Date | Task | Status | Tool calls | CI | Notes |
|---|---|---|---|---|---|
| 2026-11-15 | T1 Levels and XP | DONE | ~14 | pass (run 41) | Level curve 30*lv XP; +10 HP, +1 dmg per level; full heal on level-up; sentry kills give no XP. |
| 2026-11-15 | T2 Merchant | DONE | ~14 | see PR (run 43) | Merged ccr-46ba49c9-vgl2lx; only conflict was update_ui in main.gd (kept Lv label + shop auto-close). |
| 2026-11-15 | Plan written | DONE | 6 | n/a | Top model; no game code changed. |
| 2026-11-15 | T3 Quest-giver | DONE | ~22 | see PR | Warden Hale (`Q`, plaza); chain fox x3 / enter Warrens / kill Old Ember; progress counts once started, payout in order; saved to user://quests.json; local playthrough prints PASS quest. |
| 2026-11-15 | Gate 1 review | DONE | ~8 | n/a | Top model; no game code. T1–T3 used 14/14/22 calls against the 40 budget, so task sizes stand. Owner asked for a quest conversation window: T4, Sonnet. Milestone 2 cards written; second dungeon moved from Haiku to Sonnet (map rows plus a world placement is too much for Haiku). |
| 2026-11-15 | T4 Quest window | DONE | ~25 | see PR | `quest_ui.gd` window (Accept/Decline, Goodbye, Complete Quest); payout moved to `main.gd complete_quest`; local playthrough prints PASS quest window/quest/level; viewed `w_quest.png` once, no overlap (panel covers the HUD tracker line while open). |
| 2026-11-15 | T5 Second dungeon | DONE | ~16 | see PR | `hollow` map (The Hollow Deep, NW cave `F`, return `E`), 4 new monster types incl. boss Vael; `tools/tests/dungeon2.gd` added to run_all; Godot not available locally so verified via CI only. |
| 2026-11-15 | T8 Talent points | DONE | ~14 | see PR | 9 passives in 3 trees (tier-3 needs 3 points in its tree); `talents_ui.gd`, saved in save.json; local playthrough prints PASS talents/quest/level; panel not viewed (no images rule). |
