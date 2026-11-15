# Mir Reborn — build plan

Read this file at the start of every session, after CLAUDE.md. It says what to
build next and how much effort a session may spend. **Economy of usage is the
first priority: a small finished task beats a large unfinished one.**

## Next session (the owner's instruction; rewritten at the end of every session)

- **Before starting:** merge the previous session's pull request once CI is
  green. This is **Gate 1**: install the APK from CI and play for ten minutes.
- **Model:** top model
- **Paste this as the first message:**

  > Gate 1 review. Read PLAN.md and run the review. My play notes:
  > <owner fills in>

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

- [ ] **GATE 1** — owner plays the APK; review session plans Milestone 2.

### Milestone 2 — more to do (outline only; cards are written at Gate 1)

- Second dungeon built from existing tiles and monsters with a new colour
  grade and tougher stat variants (data only: `data/maps.gd`,
  `data/monster_types.gd`). Model: Haiku.
- Elite monsters: rare tinted variants with better loot. Model: Haiku/Sonnet.
- Merchant stock that improves with hero level. Model: Haiku.
- **GATE 2**

### Later (decided at a gate, not before)

- Split `main.gd` into monsters / NPCs / map / UI files (top model, one
  session, no behaviour change).
- Day/night cycle; new art; paid art swap.

## Parking lot (one line each; reviewed at gates)

- (empty — the ccr-46ba49c9-vgl2lx branch question was settled: full merge, done as T2.)

## Log

| Date | Task | Status | Tool calls | CI | Notes |
|---|---|---|---|---|---|
| 2026-11-15 | T1 Levels and XP | DONE | ~14 | pass (run 41) | Level curve 30*lv XP; +10 HP, +1 dmg per level; full heal on level-up; sentry kills give no XP. |
| 2026-11-15 | T2 Merchant | DONE | ~14 | see PR (run 43) | Merged ccr-46ba49c9-vgl2lx; only conflict was update_ui in main.gd (kept Lv label + shop auto-close). |
| 2026-11-15 | Plan written | DONE | 6 | n/a | Top model; no game code changed. |
| 2026-11-15 | T3 Quest-giver | DONE | ~22 | see PR | Warden Hale (`Q`, plaza); chain fox x3 / enter Warrens / kill Old Ember; progress counts once started, payout in order; saved to user://quests.json; local playthrough prints PASS quest. |
