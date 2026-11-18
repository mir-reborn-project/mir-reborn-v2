# Mir Reborn — plan archive

Finished milestone cards and older Log rows, moved out of `PLAN.md` on
2026-11-17 so every session reads less. Nothing here is a task. Sessions
do not read this file unless a card points to it; gate reviews may grep it
(for example for a task's departures or its tool-call count).

At each gate the review session moves the finished milestone's cards and
its Log rows here, below the earlier ones.

## Finished milestones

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

- [x] **T8 Talent points and passive talents** — model: Sonnet
  - Owner's request: abilities, combat trees and talent points. Built in two
    tasks: T8 the points, trees, panel and passives; T9 the abilities.
  - **Points:** one per level above 1 (19 at the level cap). Never stored:
    `available = inv.level - 1 - spent`, so points cannot desync from level.
  - **New `data/talents.gd`** (content only, like `data/items.gd`): `TREES`,
    three trees of four talents, top to bottom. A talent needs at least one
    rank in the talent above it. Row 1 is the tree's ability (`"ability":
    true`, 1 rank; T8 lets the player buy it, T9 makes it do something).
    All numbers live in this file. Original names; keep these:

    | Tree | 1 ability (1 rank) | 2 passive (3 ranks) | 3 passive (3 ranks) | 4 capstone (1 rank) |
    |---|---|---|---|---|
    | Blade | Cleave | Keen Edge: +2 damage per rank | Killing Eye: +5% chance per rank to strike for double | Reaper: Cleave is stronger (T9) |
    | Bulwark | Iron Skin | Toughness: +15 max HP per rank | Second Wind: +1 HP/s regen per rank | Unbroken: Iron Skin also heals (T9) |
    | Ember | Firebolt | Kindling: +20% Firebolt damage per rank (T9) | Quick Spark: Firebolt cooldown -0.5 s per rank (T9) | Wildfire: Firebolt splashes (T9) |

    A full tree costs 8 points, so 19 points buy two trees and a little of
    the third: that is the build choice.
  - **New `talents.gd`** (state + save, modelled on `quests.gd`): `ranks`
    dictionary by talent id, saved to `user://talents.json`; `spent()`,
    `available(level)`, `can_buy(id, level)`, `buy(id)`, `reset()`, and the
    totals the game reads: `bonus_dmg()`, `bonus_hp()`, `bonus_regen()`,
    `crit_chance()`. If a loaded save has more points spent than the level
    allows, reset it.
  - **New `talent_ui.gd`**, modelled on `shop_ui.gd` (same `_box`/`_label`/
    `_button` look, same position and size as the bag panel): three columns,
    one per tree, tree name in gold on top; each talent is a button at least
    64 px tall showing name and rank ("Keen Edge 2/3"), greyed when locked or
    no points; a one-line description of the last talent tapped along the
    bottom; "Points: N" and a **Reset** button (free for now: it makes every
    choice reversible). Tapping a buyable talent spends a point at once.
  - **HUD:** a "Talents" button left of "Bag" at (720, 610), same size; its
    text is "Talents (N)" while points are unspent. Opening it closes the
    bag/trade/quest panels and the reverse; taps on it must not move the
    hero (same input guard as the trade panel). The level-up banner adds
    "+1 talent point".
  - **Hooks in `main.gd`:** `max_hp`, `hero_hit_monster` (damage bonus, then
    the double strike with a larger or differently coloured floater),
    the regen line in `update_hero`, `stats_text`, `build_ui`, `update_ui`,
    the level-up code, and the input guard. Nothing else.
  - Files: new `data/talents.gd`, new `talents.gd`, new `talent_ui.gd`,
    `main.gd` (hooks above), `tools/tests/playthrough.gd`,
    `tools/tests/run_all.sh` (also delete `talents.json` before the run).
  - Check: playthrough passes as before and prints `PASS talents` when,
    after the first level-up, the bot had 1 point, bought Toughness's
    prerequisite path through `talents.buy` (Iron Skin, then Toughness),
    and `max_hp()` rose by 15; and when `reset()` gave the points back.

- [x] **T9 Abilities** — model: Sonnet
  - The three row-1 talents become usable abilities, with their capstones
    and the Ember passives. Numbers go in `data/talents.gd` next to each
    talent (`cooldown`, `mult`, `range`, `duration`…).
    - **Cleave** (cooldown 6 s): strikes every living monster within 1 tile
      of the hero for 150% of a normal hit. Reaper: 200% and cooldown 4 s.
    - **Iron Skin** (cooldown 20 s): for 5 s the hero takes half damage
      (in `damage_hero`). Unbroken: also heals 20% of max HP on use.
    - **Firebolt** (cooldown 4 s): hits the current attack target, else the
      nearest living monster within 6 tiles, for 200% of a normal hit; no
      line-of-sight check. Kindling and Quick Spark apply. Wildfire:
      monsters within 1 tile of the target take half of that.
  - First take a `hurt_monster(m, dmg, col)` helper out of
    `hero_hit_monster` (damage, `engaged`, floater, `kill_monster`) and use
    it for the basic attack and all abilities, so XP, loot, quests and
    bosses behave the same. Abilities can be used while walking or
    attacking, not while dead; they do not interrupt the attack animation.
    Abilities can strike for double like normal hits.
  - **New `abilities.gd`** (cooldown timers, `can_use(id)`, `use(id)`
    returning what to hit; `main.gd` applies the damage). Not saved.
  - **HUD:** a row of 90x90 buttons above Potion/Bag at y = 505, right to
    left from x = 1170, one per learned ability only; text is the ability
    name, or the seconds left while cooling down (disabled). Rebuild the row
    when talents change (buy or reset).
  - **Effects without new art:** floaters only, plus a short tint: the hero
    sprite `modulate` goes steel-grey while Iron Skin is up; Firebolt and
    Cleave flash the struck monsters' `modulate` (orange / white) for 0.15 s
    with a tween. No new images, no particles, no shader changes.
  - Files: new `abilities.gd`, `data/talents.gd`, `talents.gd` (capstone and
    Ember getters), `main.gd` (`hero_hit_monster`, `damage_hero`,
    `build_ui`, `update_ui`, `update_hero` for timers, `respawn_hero` to
    clear Iron Skin), `tools/tests/playthrough.gd`.
  - Check: playthrough passes and prints `PASS abilities` when the bot,
    with Cleave and Firebolt bought, used each once on a monster: the
    monster lost HP, the ability went on cooldown, and a second press
    during cooldown did nothing.

- [x] **T6 Elite monsters** — model: Sonnet
  - Each ordinary monster has a 6% chance to spawn as an elite: a tint, 1.15
    scale, 2.5x HP, 1.5x damage, 3x XP, a name prefix shown over its HP bar,
    and one guaranteed extra roll on its loot table at the next rarity up.
    Never bosses; never within 12 tiles of a town spawn point. Numbers live
    in one `ELITE` constant in `data/monster_types.gd`.
  - Files: `data/monster_types.gd`, `main.gd` (monster spawn function,
    `kill_monster`, `drop_loot`, the HP-bar draw).
  - Check: playthrough passes; the bot forces one elite spawn, kills it and
    prints `PASS elite` when it gave 3x XP and dropped loot.

- [x] **T7 Merchant stock by level** — model: Haiku
  - `SHOP_STOCK` entries in `data/items.gd` get an optional `"lv"` (minimum
    hero level, default 1). Add three better wares at levels 3, 5 and 7 from
    existing items. `shop_ui.gd` lists only wares the hero's level allows.
  - Files: `data/items.gd`, `shop_ui.gd`, `tools/tests/shop.gd`.
  - Check: shop test still passes and prints `PASS stock tiers` when a
    level-1 hero sees fewer wares than a level-7 hero.

- [x] **GATE 2** — reviewed 2026-11-15. Owner: abilities, button reach, tree
  balance and the four-column wares grid all work well; the game feels
  primitive, to be improved by artwork later. Milestone 3 leads with the
  feel that needs no art (T10, T12).

### Milestone 3 — a livelier world

- [x] **T10 Combat feedback** — model: Sonnet
  - Owner's note at Gate 2: it all works but feels primitive. Art comes
    later; this task adds the feedback that needs none. No new images, no
    particles, no shader changes.
  - **No screen shake** (owner's decision at Gate 2): the camera is not
    touched.
  - **New `feedback.gd`** (modelled on `abilities.gd`; not saved): a
    `flash(sprite, col, back_to)` helper (tween `modulate` to `col` and
    back to `back_to` in 0.12 s) and `flashes`, a count of flashes started
    (for the test). Move T9's monster flash onto this helper.
  - **Hits:** a basic attack flashes the struck monster white. A hit on the
    hero flashes the hero red, then returns to the tint he should have
    (steel-grey while Iron Skin is up). Elites return to their elite tint.
  - **Floaters:** double strikes and ability hits start at 1.6x size and
    settle to 1.0 in 0.15 s (in `add_floater`/`update_floaters`, by an
    optional argument; ordinary floaters unchanged).
  - **Ability buttons:** while cooling down, a dark translucent `ColorRect`
    covers the button and shrinks from full height to nothing as the
    cooldown runs out; the seconds text stays.
  - Files: new `feedback.gd`, `main.gd` (`hurt_monster`, `damage_hero`,
    `use_ability`, `add_floater`, `update_floaters`, the ability-row part
    of `build_ui`/`update_ui`), `tools/tests/playthrough.gd`.
  - Check: playthrough passes with every earlier `PASS` line and prints
    `PASS feedback` when the bot's Cleave raised `feedback.flashes`, and
    one second later the struck monster's `modulate` was back to the tint
    it had before.

- [x] **T11 Hollow Deep quests** — model: Sonnet (the largest card here: if
  the quest state change is not done by about 25 tool calls, stop)
  - A second quest-giver whose chain sends the player into the Hollow Deep,
    so the second dungeon has a reason. Reuses the T4 window unchanged in
    look.
  - **Giver:** "Tolvar the Gravedigger", a new `NPC_TYPES` entry (`set`
    "townsfolk", a grey-green tint, `wander` 0, `face` "180"), placed by one
    new char in `tools/gen_world.py` on a free plaza tile at least 4 tiles
    from Warden Hale and Odric, appended after existing placements;
    regenerate `data/world_saltmere.gd` (this one `gen_world.py` run is
    allowed).
  - **Data:** `data/quests.gd` becomes `CHAINS`, a dictionary by chain id:
    `"hale"` (the existing three quests, unchanged) and `"tolvar"`, each
    `{"giver", "farewell", "quests": [...]}`. Tolvar's quests, original
    wording in the same terse voice:
    1. "Cold Lights" — reach `hollow`; 60 gold, 40 XP.
    2. "Restless Barrows" — kill 4 `barrow`; 90 gold, 60 XP.
    3. "The Hollow Mother" — boss `hollow_mother`; 180 gold, 100 XP and one
       existing rare item that Odric does not sell and Hale does not give.
    No level requirement and no link to Hale's chain. No "Required" item
    row yet.
  - **State:** `quests.gd` keeps one record per chain (started, index,
    progress) and every function takes a chain id; `note()` feeds every
    started chain. A save in the old single-chain format loads as `"hale"`.
    The tracker line shows the first started, unfinished chain in file
    order. An NPC's `"quest"` value becomes its chain id (Hale: `"hale"`);
    `quest_ui.gd` and `complete_quest` take the chain id from the NPC
    tapped.
  - Files: `data/quests.gd`, `quests.gd`, `quest_ui.gd`, `data/maps.gd`
    (npc legend), `tools/gen_world.py`, `data/world_saltmere.gd`, `main.gd`
    (`NPC_TYPES`, `quest_npc_at`, `talk_to_giver`, `complete_quest`, the
    `quests.` calls in `kill_monster`/`load_map`/`update_ui`, the minimap
    dot if givers have one), `tools/tests/playthrough.gd`.
  - Check: playthrough passes with every earlier `PASS` line (Hale's chain
    still completes) and prints `PASS quest chain 2` when the bot opened
    Tolvar's window, accepted through the panel's functions, and after
    `note("reach", "hollow")` Tolvar's first quest was complete while
    Hale's record was unchanged; and when an old-format save dictionary
    loaded into `"hale"`.

- [x] **T12 Day and night** — model: Sonnet
  - Saltmere slowly turns from day to night and back; lampposts and the
    lighthouse light up after dusk. Only maps with `"day_night": true` in
    `data/maps.gd` (Saltmere); dungeons unchanged.
  - **New `daynight.gd`** (not saved; every number a constant at the top):
    `time` from 0 to 1 (0 = midnight, 0.5 = noon), one full day in 600 s,
    starting at 0.3; `ambient()` blends between keyframes: night
    `Color(0.34, 0.36, 0.5)` (moonlit, clearly readable: much lighter than
    the dungeons), dawn and dusk a warm grey-orange, day white from 0.27 to
    0.73; `shadow_strength()` is 1 by day, 0 at night, fading through dawn
    and dusk; `lamps_on()` is true while the ambient is below white.
  - **Hooks:** `update_lights` uses `daynight.ambient()` instead of the
    map's `"ambient"` on such maps, and the lighting pass turns on only
    while that is not white, so daytime costs what it costs now. While
    `lamps_on()`, every lamppost prop and the lighthouse top add a warm
    point light through the same list torches and vents use (if the shader
    caps the number of lights, keep the nearest to the hero). The sun
    shadows' `shadow_root` alpha is multiplied by `shadow_strength()`.
    Nothing else changes at night (no monster or NPC behaviour).
  - `tools/tests/screenshots.gd` pins the time to noon so the existing
    shots stay the same, and adds one shot `w_night` (midnight, at a
    lamppost in the plaza). `tools/tests/perf_render.gd` measures Saltmere
    once more at midnight.
  - Images: exception to the no-images rule — if `xvfb-run` is installed,
    view `w_night.png` **once** to check the town is readable and the lamps
    glow; otherwise skip and say so in the log.
  - Files: new `daynight.gd`, `data/maps.gd` (one key), `main.gd`
    (`update_lights`, `load_map`, one line in `_process`, the lamppost and
    lighthouse positions gathered where props/buildings are placed), new
    `tools/tests/daynight.gd`, `tools/tests/run_all.sh`,
    `tools/tests/screenshots.gd`, `tools/tests/perf_render.gd`.
  - Check: playthrough passes; `daynight.gd` test prints `PASS daynight`
    when at midnight the ambient is darker than at noon, at least one lamp
    light is in the list, the shadow strength is 0, and at noon the
    lighting pass is off on Saltmere; render_budget passes at midnight
    (this is the one task allowed to read the perf numbers).

- [x] **T13 Reset price** — model: Haiku
  - The talent panel's Reset costs gold: `10 x level`, free below level 5.
    `RESET_COST_PER_LEVEL` and `RESET_FREE_BELOW` in `data/talents.gd`;
    `reset_cost(level)` in `talents.gd`. The button reads "Reset (70 g)"
    (or "Reset" when free) and is disabled with nothing spent or too little
    gold; pressing it takes the gold through `inventory.gd`'s existing gold
    functions and saves.
  - Files: `data/talents.gd`, `talents.gd`, `talent_ui.gd`,
    `tools/tests/playthrough.gd` (the new PASS line only).
  - Check: playthrough passes (its own reset happens below level 5, so it
    stays free) and prints `PASS reset cost` when `reset_cost(3) == 0` and
    `reset_cost(7) == 70`.

- [x] **GATE 3** — reviewed 2026-11-15. Owner: combat feels less primitive,
  a good foundation; Firebolt stops working with Wildfire (T14); day and
  night work well, but the lamp glass stays black and the light pool looks
  slightly off (T15); Tolvar's chain worked well; the hero not changing
  with his gear is now a bigger problem than variety (T16, T17); the Reset
  price cannot be judged until the economy is settled (Later).

### Milestone 4 — what you wear shows

Owner decision to confirm before T16: the hero today is a flat hand-made
sprite pack (`hero.zip`, body and sword painted together), so it cannot
show gear. T16 replaces it with a Blender render of the mannequin rig the
sentries and the merchant use, dressed per item. The hero will look like
the other townspeople's kin until real character models arrive; in return
every weapon and armour shows. If the owner would rather keep the current
hero, skip T16 and T17 and go to Gate 4.

- [x] **T14 Wildfire fix** — model: Haiku
  - Bug from Gate 3: with Wildfire bought, Firebolt does nothing. Cause:
    `abilities.gd` reads `Data.find("wildfire")["splash"]` and the
    `wildfire` entry in `data/talents.gd` has no `"splash"` key, so the
    function fails before the cooldown starts.
  - Fix in `data/talents.gd` only: add `"splash": 0.5` to `wildfire`. Also
    repair the three Ember texts that end in " ." (a note was cut out of
    them): Kindling "+20% Firebolt damage per rank.", Quick Spark "Firebolt
    cooldown -0.5 s per rank.", Wildfire "Firebolt also hits foes within 1
    tile of its target for half damage."
  - The bot missed this because it only buys Cleave and Firebolt. Add to
    `tools/tests/playthrough.gd`, after the existing abilities check: set
    every talent in `TREES` to its `max` rank directly in `talents.ranks`
    (no save), use each of the three abilities once with a monster in
    range, then restore the ranks it had. Print `PASS all talents` when
    each call to `use_ability` returned true and Firebolt's target lost HP.
  - Files: `data/talents.gd`, `tools/tests/playthrough.gd`.
  - Check: playthrough passes with every earlier `PASS` line and prints
    `PASS all talents`.

- [x] **T15 Lit lamps** — model: Sonnet
  - Gate 3: at night the lamppost glass stays black, and the pool of light
    looks slightly out of place. No Blender, no new image files.
  - **Pool:** `load_map` puts each lamppost's light 120 px above its tile,
    and the lighting shader draws the pool around that point, so the lit
    ground sits behind the post. Put the lamppost light at the foot of the
    post instead (the tile centre, raised 16 px). The lighthouse light
    stays where it is.
  - **Glass:** keep a second list of lantern positions (the tile centre
    raised by the lantern's height: take the lantern's height in metres
    from `build_lamppost` in `tools/render_props3d.py`; 1 m is 48 px on
    screen). On each, one small additive glow sprite: a shared
    `GradientTexture2D` (radial, about 48 px, white centre fading to clear)
    made in code, a shared `CanvasItemMaterial` with additive blend, warm
    colour as the lamp light, drawn in front of its lamppost. All of them
    are hidden by day and fade in with `1 - daynight.shadow_strength()`.
    New code in `daynight.gd` where it fits (for example a function that
    builds the glow sprite); `main.gd` only places and fades them.
  - Images: exception to the no-images rule — if `xvfb-run` is installed,
    view `w_night.png` **once** to check the glow sits on the glass and
    the pool is centred on the post's foot; otherwise skip and say so in
    the log. One correction of the two offsets is allowed after that view.
  - Files: `daynight.gd`, `main.gd` (the lamppost lines in `load_map`, the
    lamp lines in `update_lights`, the map-clear code that empties
    `lamps`), `tools/tests/daynight.gd`.
  - Check: playthrough passes; the daynight test still prints
    `PASS daynight` and also `PASS lamp glow` when at midnight every glow
    sprite is visible, at noon none is, and there is one per lamppost;
    render_budget passes.

- [x] **T16 Hero gear renders** — model: Sonnet (an art task: budget 60
  tool calls instead of 40; stop if no hero strip has rendered by call 30)
  - Renders the hero from the mannequin rig in layers, so T17 can show
    what he wears. This task makes sprites only; the game keeps using the
    old `hero` set until T17, so nothing changes in play.
  - **Looks** (new `"look"` key on items in `data/items.gd`): armour
    `bare` (nothing worn), `padded` (Padded Tunic), `leather` (Studded
    Leather), `ember` (Emberhide Vest); weapon `rusty`, `bronze`, `sabre`,
    `fang` (the four weapons, in file order). Rings show nothing.
  - **`tools/render_chars.py`:** four new `CHARS` entries `hero_bare`,
    `hero_padded`, `hero_leather`, `hero_ember`: the same anims the game
    plays for the hero (Idle, Run, Attack, Death; armed clips as the
    sentry uses), bare head with the existing `hair` gear, no sword.
    Original designs, dark and worn, told apart at a glance by colour and
    one added shape: bare = undyed linen shirt and breeches; padded = a
    quilted ochre tunic (thicker torso); leather = dark brown with metal
    shoulder pieces; ember = black-red hide with a raised collar. Reuse
    `regions`, `material` and `add_mesh`; at most two new `gear_*`
    functions.
  - **Weapons as an overlay:** four more entries `hero_w_rusty`,
    `hero_w_bronze`, `hero_w_sabre`, `hero_w_fang` that render the weapon
    alone: the body and clothes are in the scene with `is_holdout = True`
    so they cut the blade where the arm or torso covers it. Build each
    from `gear_sword` with different blade length, width and material
    (rust-brown short, bronze, long curved pale wood-and-steel, dark
    jagged fang with a faint red tint). Use the `hero_bare` body as the
    holdout for all four.
  - **`tools/pack_sprites.py`:** pack the eight sets like any render (8
    directions, cropped, ≤ 2048 px wide) into `sprites/` and
    `data/sprites.gd`. Leave the `hero` pack entry and its sprites alone.
  - Blender: `pip install bpy` and the two scripts above are allowed. Do
    not re-render any other character.
  - Images: exception to the no-images rule — make one contact sheet
    (Idle and Attack, direction 135, the four bodies each with one weapon
    laid over) and view it **once**; one more view is allowed after a fix.
    Check: 88 px tall like the old hero, the four armours tell apart, the
    weapon sits in the hand and is cut by the body where it should be.
  - Files: `tools/render_chars.py`, `tools/pack_sprites.py`,
    `data/items.gd` (`look` keys only), `sprites/hero_*`,
    `data/sprites.gd`.
  - Check: CI green (the game is unchanged); `data/sprites.gd` holds the
    eight new sets with all four anims in eight directions; the eight
    sets together add less than 6 MB of PNG files to the repository.

- [x] **T17 Hero wears his gear** — model: Sonnet
  - The hero is drawn from T16's sets: body by the armour worn, weapon
    overlay by the weapon held.
  - **New `hero_look.gd`** (modelled on `feedback.gd`; not saved):
    `body_set(inv)` returns `"hero_" + look` of the worn armour (`bare`
    with none); `weapon_set(inv)` returns `"hero_w_" + look` or `""` with
    no weapon. Unknown or missing `look` falls back to `bare` / the
    `rusty` weapon.
  - **Hooks in `main.gd`:** where the hero's sprite set is chosen, use
    `body_set`; add one child sprite for the weapon that is given the same
    anim, direction and frame as the body in `show_frame` every time the
    hero's frame is set (its own offsets come from its own set), hidden
    when `weapon_set` is empty. Both refresh when gear changes (the
    equip/unequip path in `inventory.gd` already tells the UI; use the
    same signal or call) and on load. The red hit flash, the Iron Skin
    grey and the see-through window apply to the weapon sprite as well
    (it is a child, so `modulate` carries; set the same material). The
    sun shadow keeps following the body only. Sprite sets load on first
    use, so only the worn ones cost memory.
  - Remove nothing: the old `hero` set stays in the repository until
    Gate 4 in case the owner prefers it.
  - `tools/tests/screenshots.gd`: one new shot `w_gear` (the hero in the
    plaza at noon wearing Studded Leather with the Ashwood Sabre).
  - Images: exception to the no-images rule — if `xvfb-run` is installed,
    view `w_gear.png` **once** to check the weapon lines up with the hand
    and the hero stands on his shadow; otherwise skip and say so.
  - Files: new `hero_look.gd`, `main.gd` (hero creation, `show_frame`
    call for the hero, the equip refresh, `update_prop_fade` only if the
    weapon needs the material set there), `tools/tests/playthrough.gd`,
    `tools/tests/screenshots.gd`.
  - Check: playthrough passes with every earlier `PASS` line and prints
    `PASS gear look` when, after the bot equips an armour and a weapon,
    the hero's body set and weapon set names changed to match their
    `look`s and the weapon sprite's frame equals the body's;
    render_budget passes.

- [x] **GATE 4** — reviewed 2026-11-16. Owner: Firebolt works with
  Wildfire; gear looks good on the hero, so the rendered hero stays.
  Firebolt needs a cast animation with the hero facing or aiming at the
  target: parked by the owner until art takes priority (Later). Milestone
  5 is code and sound only.

### Milestone 5 — it holds together

Owner, Gate 4 follow-up: sound waits; scale and artwork come first. Near
the buildings the town feels like a toy town, and buildings should have
interiors whose size matches the outside.

**Why it looks like a toy town (measured at Gate 4).** One tile is 1.05 m
(48 px per metre on the ground, hero 1.83 m). The houses are 4x2 to 5x4
tiles: 4.2 x 2.1 m to 5.3 x 4.2 m, one storey, 2.5 m walls. A real
cottage is about 6 x 9 m and a town house is two storeys. So the hero is
true size and the houses are garden sheds wearing house roofs; no texture
work fixes that. The walls are also flat boxes: door and windows are
painted on, nothing has depth at the height of a person.

**Strategy (decided at Gate 4, proven by a pilot before any rebuild):**
1. *True size.* Buildings get real footprints (7x9 tiles and up) and real
   storeys. Cost is small: a 7x9 two-storey sprite is about 770 x 1050
   px, about 1 MB of texture memory; ten of them stay far inside the
   100 MB budget. The price is space: Saltmere must be laid out again
   around fewer, larger buildings, and probably grow beyond 80x80.
2. *Real geometry at person height.* Still free, still Blender from
   code, still Poly Haven photo textures, but modelled, not painted: a
   stone plinth, timber beams standing proud of the plaster, recessed
   doors and windows with frames and shutters, a jettied upper storey,
   overhanging eaves, a chimney, a doorstep, a hanging sign. One
   parameterised builder makes every building type, so each stays a
   re-renderable named PNG. (Ready-made CC0 building kits are low-poly
   and read as cartoon; paid or commissioned models stay the later
   fine-tuning step and would drop into the same slots.)
3. *Interiors as instances.* A door is a portal to a small interior map
   (the dungeon mechanism), whose room is the building's own footprint in
   tiles, so inside and outside agree. Far walls full height, near walls
   cut low; plank floor; furniture from Poly Haven CC0 models through the
   existing prop renderer; dim warm light from a hearth.
4. *Pilot first.* T22 and T23 build one inn this way and stand it next to
   the old houses. The owner compares them on the phone at Gate 5. Only
   then is the town rebuilt (Milestone 6); if the pilot still looks like
   a toy, the gate changes the strategy having spent two sessions, not
   ten.

- [x] **T22 True-size pilot building** — model: Sonnet (an art task:
  budget 60 tool calls instead of 40; stop if no render of the inn exists
  by call 30)
  - One real-size inn, original name "The Tarred Gull", rendered from a
    modelled (not painted) Blender building, standing in Saltmere beside
    the old houses for comparison. The old houses are not touched.
  - **`tools/render_buildings.py`:** a new kind `inn` built by one new
    function `timber_house(x0, y0, x1, y1, doors, storeys, ...)`, written
    with parameters so Milestone 6 can reuse it for other sizes. Real
    dimensions, all constants at the top of the function:
    - footprint 7 x 9 tiles (7.4 x 9.5 m), 2 storeys of 2.6 m;
    - rough stone plinth 0.5 m high, 0.08 m proud of the wall;
    - plaster walls with a real timber frame: posts, rails and a few
      diagonal braces as boxes 0.18 m wide standing 0.05 m proud;
    - upper storey jettied out 0.4 m on the two faces the camera sees,
      on visible beam ends;
    - door 1.0 x 2.0 m, recessed 0.15 m in a timber frame, plank
      texture, a stone step 0.2 m high in front;
    - windows 0.9 x 1.2 m, sill 1.0 m above the floor, recessed 0.12 m,
      dark glass with one mullion and one transom, an open shutter each
      side; two per storey on the long visible face, one on the short;
    - roof pitch 50 degrees, eaves overhanging 0.5 m, a ridge board,
      the existing slate texture; one stone chimney 0.7 x 0.9 m rising
      1 m above the ridge;
    - a hanging sign on an iron bracket by the door: a dark board, no
      lettering.
    Dark and worn, as the rest of the town: reuse the existing plaster,
    timber, stone and roof textures. Same sun, passes and `bldshadow_*`
    output as the other buildings. Render only the inn (add a way to
    render one kind if the script has none); the other buildings' PNGs
    must not change.
  - **Placement:** two new chars in `tools/gen_world.py` (body and door
    tile; pick unused ones and add them to its legend and to the blocks
    legend in `data/maps.gd` like `H`/`n`), appended after existing
    placements so spawns stay stable. Put it on free ground within 15
    tiles of the plaza, at least 2 tiles clear of every building, wall,
    NPC and road tile, door on a camera-facing side with a short dirt
    path to the nearest road. Only trees, bushes and clutter may be
    removed to make room. If no such place exists inside the town wall,
    put it just outside the nearest gate. Regenerate
    `data/world_saltmere.gd` (this one `gen_world.py` run is allowed).
    The door is a plain wall tile for now; T23 makes it a portal.
  - `tools/tests/screenshots.gd`: one new shot `w_inn` (noon, the hero
    standing at the inn door, an old house in view if one is near).
  - Blender: `pip install bpy` and `render_buildings.py` are allowed.
  - Images: exception to the no-images rule — view the inn render once
    while building it and `w_inn.png` once at the end; one more view is
    allowed after a fix. Check: the door is a head taller than the hero
    and no wider than two of him, windows start at his chest, the plinth
    reaches his knee, the building stands on its shadow, nothing is
    mirrored or floating.
  - Files: `tools/render_buildings.py`, `tools/gen_world.py`,
    `data/world_saltmere.gd`, `data/maps.gd` (legend), `data/props.gd`
    if anchors are written there, the new `tiles/saltmere/bld_*` and
    `bldshadow_*` PNGs, `main.gd` only if `place_buildings` hard-codes
    `H`/`n`/`L`, `tools/tests/screenshots.gd`.
  - Check: playthrough passes with every earlier `PASS` line (the bot's
    route is unchanged); render_budget passes (this task may read the
    perf numbers: note Saltmere's texture memory before and after in the
    Log); the inn PNG is at most 2048 px wide.

- [x] **T23 Inn interior** — model: Sonnet (budget 60 tool calls; stop
  if the interior map does not load by call 30)
  - The inn's door leads inside. The room is the inn's own footprint, so
    inside and outside agree in size.
  - **Map:** a new `inn` entry in `data/maps.gd`, inline rows, modelled
    on `warrens`: a 7 x 9 tile room of plank floor (the building's
    footprint) ringed by wall blocks. The two far walls (top-left and
    top-right on screen) are plaster blocks 125 px high (2.6 m); the two
    near walls are 16 px high so they hide nothing; one inner partition
    with a gap makes a back room. No monsters, no day and night, a dim
    warm ambient and a warm colour grade, one strong point light at a
    hearth on a far wall and two weak ones (candles) through the list
    torches use. The exit is a doorway tile on the near wall, on the
    same side of the room as the door is on the outside.
  - **Portal:** the inn's door tile in Saltmere becomes a portal to
    `inn` (label "The Tarred Gull"), and the interior's doorway returns
    the hero to the tile in front of the inn door (its own return
    marker, as the Hollow Deep has). Day and night keep running outside.
  - **Furniture:** up to five new props from Poly Haven CC0 models
    through `tools/render_props3d.py` (a table, a bench or chair, a bed,
    a shelf or cabinet, a hearth built in code if no model fits), real
    size, with shadows as that script makes them; plus existing kegs,
    crates and goods. Skip any model that fails to import or has more
    than 300,000 polygons; the room may ship with fewer pieces. Add
    their credits to `tiles/CREDITS.md`.
  - One NPC inside using the `townsfolk` set with a new tint, name
    "Marta, Innkeeper", `wander` 0, not clickable (a later task gives
    her a use).
  - `tools/tests/screenshots.gd`: one new shot `i_inn` (hero in the
    middle of the room).
  - Blender: `pip install bpy` and `render_props3d.py` for the new
    props only are allowed.
  - Images: exception to the no-images rule — the script's `--sheet`
    contact sheet of the new props once, and `i_inn.png` once; one more
    view after a fix. Check: furniture is the right size next to the
    hero (table to his hip, bed longer than he is tall), the far walls
    read as a room, the near walls hide nothing.
  - Files: `data/maps.gd`, `tools/render_props3d.py`, `data/props.gd`,
    new `prop_*`/`shadow_*` PNGs, `tiles/CREDITS.md`, `main.gd`
    (`NPC_TYPES`; the portal code only if it cannot take a building door
    tile), new `tools/tests/interior.gd`, `tools/tests/run_all.sh`,
    `tools/tests/screenshots.gd`, `tools/tests/perf_render.gd` only to
    add the new area.
  - Check: playthrough passes with every earlier `PASS` line;
    `interior.gd` prints `PASS interior` when the `inn` map loads, its
    floor is 7 x 9 tiles, a path exists from the doorway to the far
    corner of the back room, and taking the doorway portal puts the hero
    on the tile in front of the inn door in Saltmere; render_budget
    passes with the new area.

- [x] **T18 Monster attack tells** — model: Sonnet
  - Gate 3: combat is a good foundation with a lot of room. Today a bite
    lands the moment it starts, so standing still and trading blows is the
    only way to fight. This task makes bites readable and avoidable. No new
    images, no particles, no shader changes.
  - **Wind-up:** when a monster or boss would bite (hero in reach, attack
    timer ready), it stops and winds up for `tell` seconds first: its
    sprite is tinted a warning colour (dark orange-red) and grows to 1.08x
    for that time, then returns to the tint and scale it should have
    (elite tint and 1.15 scale for elites). At the end of the wind-up the
    bite lands only if the hero is still in reach by the same test that
    started it; otherwise a grey "miss" floater shows over the hero and
    the attack timer restarts as after a bite. A monster that dies during
    the wind-up does not bite.
  - **Numbers** in `data/monster_types.gd`: a `TELL` constant
    `{"time": 0.45, "boss_time": 0.6, "scale": 1.08, "col": ...}` and an
    optional per-type `"tell"` override. Read how long the hero takes to
    walk one tile; if that is more than 0.35 s, set `time` to it plus
    0.1 s, so a hero who steps away as the wind-up starts always gets
    clear. Boss special attacks (summons and the like) are unchanged.
  - The attack animation, if the monster has one, starts with the wind-up
    rather than at the bite. Sentries and other NPCs are unchanged.
  - Put the tint and scale in `feedback.gd` as one helper (for example
    `tell(sprite, col, scale, time, back_col, back_scale)`); `main.gd`
    only holds the timer and the reach test.
  - Files: `data/monster_types.gd`, `feedback.gd`, `main.gd`
    (`update_monsters`, `update_boss`, `damage_hero` only if the miss
    floater needs it), `tools/tests/playthrough.gd`.
  - Check: playthrough passes with every earlier `PASS` line (the bot
    stands and fights, so its fights only get slightly slower) and prints
    `PASS tell` when, with the hero placed next to a monster: a wind-up
    began and the hero lost no HP before it ended; a hero moved 3 tiles
    away during the wind-up lost no HP after it; a hero who stayed lost
    HP; and the monster's `modulate` and scale were back to their earlier
    values one second later.

- [x] **T19 Economy pass** — model: Sonnet
  - Gate 3: the Reset price cannot be judged until the economy is settled.
    Nobody has yet checked gold income against prices. This task measures
    it from the data files and tunes numbers only; no new mechanics.
  - **New `tools/tests/economy.gd`** (headless, added to `run_all.sh`,
    reads only data files and `inventory.gd`/`talents.gd` functions; does
    not load a map). It prints one table and checks three targets:
    - per monster type: expected gold per kill (gold piles, plus dropped
      items at `value x SELL_RATE`) and XP per kill;
    - per hero level 2 to 10: kills needed to reach it and the gold
      earned on the way, hunting wilds monsters below level 4, Warrens
      monsters from 4, Hollow Deep monsters from 7 (the average of the
      ordinary types on that map's spawn legend), plus the gold of the
      quests a hero would have finished by then (Hale's chain by level 5,
      Tolvar's by level 9);
    - **Target 1:** a potion costs the gold of 3 to 6 wilds kills;
    - **Target 2:** each ware Odric unlocks at level 3, 5 and 7 costs
      between 40% and 100% of all gold earned by that level;
    - **Target 3:** a talent Reset at level 10 costs between 10% and 25%
      of the gold earned between levels 9 and 10.
    It prints `PASS economy` when all three hold.
  - Run it first and put the table as it stands in the PR description.
    Then tune only numbers until it passes, smallest change first: item
    `value`s, loot-table gold ranges, `SELL_RATE`, quest gold,
    `RESET_COST_PER_LEVEL`. Do not change HP, damage, XP, drop chances or
    the level curve. Put the before and after of every number changed in
    the PR description, and the count of them in the Log.
  - Files: new `tools/tests/economy.gd`, `tools/tests/run_all.sh`,
    `data/items.gd`, `data/quests.gd`, `data/talents.gd`;
    `tools/tests/shop.gd` and `tools/tests/playthrough.gd` only where a
    hard-coded price or the `reset_cost(7) == 70` check must follow.
  - Check: `PASS economy`; the shop test and the playthrough pass with
    every earlier `PASS` line.

- [x] **GATE 5** — reviewed 2026-11-16. Owner: the true-size inn is the
  right idea but needs work: its outside and its room hold up; what falls
  short is the furniture, and the inn clashes with the small old houses
  beside it (the toy-town gap the rebuild closes). Strategy confirmed:
  Milestone 6 rebuilds Saltmere at true size. Bite tells work (dodgeable,
  easy to see): no change. Gold and the Reset price not judged yet: ask
  again at Gate 6. Buy-back goes in Wares / Sold tabs.

### Milestone 6 — Saltmere at true size

Order: finish buy-back, furnish the inn properly (its furniture becomes
the kit every later interior reuses), give `timber_house` the other
building kinds, then lay the town out again around them. Gate 6 judges the
new town before any more interiors are built (T27 waits in Later).

- [x] **T20 Buy-back** — model: Sonnet (resumed: the logic and its test
  are on `main` from the STOPPED run; this is the panel only)
  - Already done, do not redo: `inventory.gd` `sold` list (4, session
    only), `sell()` records, `buy_back(i)`, `cannot_buy_back(i)`;
    `tools/tests/shop.gd` prints `PASS buy-back`.
  - `shop_ui.gd`: two small tab buttons "Wares" and "Sold" on the
    "Wares" label line (y 62, x 24 to 320, replacing that label). "Wares"
    shows Odric's stock as today. "Sold" shows the `sold` entries in the
    same grid cells (same size and look, price label = what he paid),
    newest first; tapping a cell selects it, the details box shows the
    item, the action button reads "Buy back" and calls `buy_back(i)`;
    refusals show `cannot_buy_back(i)` in the status label as the wares
    do. The "Sold" tab is disabled while `sold` is empty. Opening the
    panel always starts on "Wares"; switching tabs clears the selection.
    Nothing else on the panel moves.
  - Files: `shop_ui.gd`, `tools/tests/shop.gd`.
  - Check: shop test passes with every earlier `PASS` line and prints
    `PASS buy-back tab` when, through the panel (selecting the "Sold"
    tab, the cell, pressing the action button), a sold item is bought
    back, gold equals its value before the sale, and the tab is disabled
    again once `sold` is empty.

- [x] **T24 Inn furnishing** — model: Sonnet (an art task: budget 60
  tool calls; stop if no contact sheet exists by call 30)
  - Gate 5: the inn room is right but the furniture falls short: a stone
    block stands in for the hearth, the bar is a plaster partition, two
    tables and a bed fill 63 tiles. Make it a lived-in inn; these pieces
    become the kit for every later interior, so each is a separate,
    re-renderable named PNG at real size.
  - **New pieces** (through `tools/render_props3d.py`, Poly Haven CC0
    where a model fits, built in code like `@stall`/`@well` where none
    does; same 300,000-polygon limit and skip rule as T23):
    - `@hearth`: a stone fireplace against the far wall, 1.6 m wide, 1.4
      m tall opening 0.9 m, a chimney breast to 2.6 m, iron fire-dogs and
      logs; the fire itself is the existing hearth light plus an additive
      glow (`DayNight.build_glow`) at the opening, not a sprite;
    - `counter2x1` / `counter1x2`: a serving counter 1.05 m high, plank
      top, replacing the plaster partition `q` (keep the gap);
    - a stool and a chair (real size: seat at the hero's knee);
    - `rack`: a keg rack with two or three kegs behind the counter;
    - a rug (a decal, shadow baked in) in front of the hearth;
    - a chest at the foot of the bed; a wall shelf with mugs and jugs.
    At most 8 new pieces; existing kegs, crates, goods, shelf, tables,
    benches and bed stay.
  - **Room:** re-dress the `inn` rows: hearth on the far left wall where
    the `f` block is now (its light stays), counter where `q` is with the
    rack and Marta behind it, chairs and stools at both tables, the rug,
    the bed with its chest in the back room. Keep the doorway, the path
    the interior test walks (doorway to the back room's far corner) and
    at least 40% of the floor free.
  - Blender: `pip install bpy` and `render_props3d.py` for the new pieces
    only. Images: the `--sheet` contact sheet of the new pieces once and
    `i_inn.png` once; one more view after a fix. Check: chair seat at the
    hero's knee, counter at his hip, hearth opening below his shoulder,
    nothing floats, nothing is mirrored.
  - Files: `tools/render_props3d.py`, `data/props.gd`, new `prop_*` /
    `shadow_*` / `decal_*` PNGs, `tiles/CREDITS.md`, `data/maps.gd`
    (`inn` only), `main.gd` only to place the hearth glow.
  - Check: `PASS interior` and the playthrough with every earlier `PASS`
    line; render_budget passes (note the inn's draw calls and texture
    memory before and after in the Log).

- [x] **T25 Building kinds** — model: Sonnet (an art task: budget 60 tool
  calls; stop if no preview sheet exists by call 30)
  - `timber_house()` (T22) builds the inn. Give it the other kinds the
    new town needs, as presets of the same function (no second builder),
    each a dict of the constants at the top of the function:
    - `townhouse`: as the inn, 2 storeys, no sign, plainer door;
    - `cottage`: 1 storey of 2.6 m with the roof coming down to 2.2 m
      eaves, one dormer window on the camera side, plaster without the
      upper jetty, a lean-to log store;
    - `warehouse`: 1 storey of 4.5 m, stone walls to 1.2 m then planks,
      a double cart door 2.6 x 3.0 m, two small high windows, a hoist beam
      under the gable;
    - `smithy`: open-fronted on the camera side (posts carry the roof),
      stone back walls, a forge hearth of stone with a hood, an anvil on a
      stump; the forge glow is a light added in the map, not painted.
    Same textures, sun, passes and `bldshadow_*` as the inn; dark and
    worn. All doors and windows real size (door 1.0 x 2.0 m, sills at the
    hero's chest).
  - Add `render_buildings.py --preview out.png`: renders each kind once
    at a footprint given in its preset (townhouse 7x8, cottage 6x7,
    warehouse 10x8, smithy 7x7) into one contact sheet with an 88 px
    mannequin beside each, written to `tools/.cache/`; nothing in
    `tiles/` changes and no map changes in this task.
  - Blender: `pip install bpy` and `render_buildings.py --preview` only.
    Images: the preview sheet once; one more view after a fix. Check: as
    T22 (door a head taller than the hero, sills at his chest, plinth at
    his knee, roofs at true pitch, smithy front open).
  - Files: `tools/render_buildings.py`.
  - Check: the preview sheet exists and the inn renders byte-identical
    to its committed PNG (`render_buildings.py inn` then `git diff
    --stat tiles/` shows nothing), so the presets did not change it.

- [x] **T26 Saltmere rebuilt** — model: Sonnet (budget 60 tool calls;
  stop if `data/world_saltmere.gd` is not regenerated by call 30)
  - The town is laid out again around fewer, true-size buildings. The
    town grows east into the wilds; the map stays 80x80, the farm, wilds
    west of x 42, both caves, the Warrens and the Hollow Deep are
    untouched. The inn and its interior stay exactly where they are.
  - **Walls:** `ring(6, 43, 57, 70)` (north wall one row higher, east
    wall at x 57). North gate x 18-20 as now; east gate y 54-56 at x 57.
    Harbour: `shore[x] = 68` for 5 <= x <= 58, water inside the walls on
    rows 68-70 as now; boardwalk rows 66-67 from x 7 to 56; piers at x
    12-13, 25-26 and a new one at 44-45. The farm hedge column x 41 stops
    at y 42.
  - **Streets:** main street x 18-20 from the north gate to the
    boardwalk; cross street y 54-56 from x 7 to the east gate; a dirt
    lane x 31-32 from the cross street to the boardwalk. The east road
    starts at the new east gate (58, 55).
  - **Buildings** (x0, y0, x1, y1, door on a camera-facing side; at
    least 2 tiles from each other and 1 from the wall):
    - doors only on the two faces the camera sees (largest x or largest
      y), as the inn's;
    - north row: townhouse (8, 45, 14, 52) door (11, 52); smithy
      (22, 46, 28, 52) open to the south; the inn (35, 44, 41, 52)
      unchanged; warehouse (45, 45, 54, 52) door (49, 52);
    - south row: cottage (8, 58, 13, 64) door (13, 61); townhouse
      (34, 58, 40, 65) door (37, 65); cottage (43, 58, 48, 64) door
      (45, 64); warehouse (51, 57, 55, 64) door (53, 64) (narrower: 5x8,
      the gable end to the street);
    - exception: the inn's back row (y 44) stands against the new north
      wall; that is intended (keeping it means no re-render);
    - the farmhouse outside the north gate becomes a cottage of the
      largest footprint that fits (33, 36) onward with 1 tile clear.
    Remove every old `H`/`n` house and its PNGs (`bld_*`, `bldshadow_*`);
    new chars for each kind in the `gen_world.py` legend and the
    `buildings` legend in `data/maps.gd`. Doors are plain wall tiles
    (interiors come later).
  - **Plaza** x 14-29, y 57-65 (between the south-row buildings): the
    four stalls, Odric at the near end of one (never behind a stall
    roof), Hale and Tolvar 4+ tiles apart, the well `o`, the start `S`.
    Lampposts along both streets and in the plaza, sentries 2 tiles
    outside each gate, villagers, clutter by the stalls, the smithy and
    the warehouses (no clutter on doors or streets).
  - **Wilds:** `in_safe` follows the new wall (x <= 58 inside y >= 22);
    the eastern-shore spawns `z` move to x >= 60; the lighthouse moves
    to the beach east of the wall (3x3, 2 tiles clear of it). Trees and
    rocks inside the new walls are cleared.
  - Render all new buildings (`render_buildings.py` for the new kinds;
    the inn and lighthouse PNGs follow their position: re-render the
    lighthouse only). Regenerate `data/world_saltmere.gd` and
    `preview.png` (not committed).
  - Tests: update every fixed Saltmere coordinate in
    `tools/tests/screenshots.gd` (put `w_gear` clear of stall roofs) and
    `perf_render.gd` to the matching new places; add a shot
    `w_street` (noon, hero on the cross street, two new buildings in
    view). Images: `w_street.png` and `w_plaza.png` once each; one more
    view after a fix. Check: no building floats or overlaps, streets
    clear, Odric visible.
  - Files: `tools/gen_world.py`, `data/world_saltmere.gd`,
    `data/maps.gd` (Saltmere legends only), `tools/render_buildings.py`
    only if a kind needs its char, `tiles/saltmere/bld_*` and
    `bldshadow_*` PNGs, `tools/tests/screenshots.gd`,
    `tools/tests/perf_render.gd`.
  - Check: playthrough with every earlier `PASS` line, shop, interior,
    daynight and render_budget pass. Stop (stop rule) if the plaza or
    street spots exceed 400 draw calls or 100 MB; note Saltmere's draw
    calls and texture memory before and after in the Log.

- [x] **GATE 6** — owner plays the APK; review session plans the next
  milestone. Play notes should cover: walk the new town from the north
  gate to the docks — does it read as a real town now, does any building
  kind look wrong; is the inn furniture right; does buy-back work. Then,
  not judged at Gate 5: does gold feel too scarce or too plentiful, is
  the Reset price fair.

### Milestone 7 — every door opens

Gate 6: the owner approved the town ("scale good, crowding realistic").
The parked T27 is cut in two. T27 builds one interior template and uses
it for the three cottages. T28 reuses it for the townhouses and
warehouses. T29 lights the smithy's forge. Every interior is furnished
from the T24 kit only: no Blender, no new art, no new PNGs.

Every door is on the south face of its building (T26). The portal is the
step one tile south of the door, as `J` is for the inn. Leaving an
interior puts the hero one tile south of that step. The inn stays
exactly as it is.

| id | kind | footprint (x0, y0, x1, y1) | door | step | task |
|---|---|---|---|---|---|
| `cottage_west` | cottage | 8, 58, 13, 64 (6x7) | 10, 64 | 10, 65 | T27 |
| `cottage_east` | cottage | 43, 58, 48, 64 (6x7) | 45, 64 | 45, 65 | T27 |
| `farmhouse` | cottage | 33, 36, 38, 41 (6x6) | 35, 41 | 35, 42 | T27 |
| `townhouse_north` | townhouse | 8, 45, 14, 52 (7x8) | 11, 52 | 11, 53 | T28 |
| `townhouse_south` | townhouse | 34, 58, 40, 65 (7x8) | 37, 65 | 37, 66 | T28 |
| `warehouse_north` | warehouse | 45, 45, 54, 52 (10x8) | 49, 52 | 49, 53 | T28 |
| `warehouse_south` | warehouse | 51, 57, 55, 64 (5x8) | 53, 64 | 53, 65 | T28 |

- [x] **T27 Interior template and cottages** — model: Sonnet (budget 40
  tool calls)
  - New `data/interiors.gd` (modelled on `data/items.gd`):
    - `const LIST`: id -> {kind, name, x0, y0, x1, y1, door, step}. It
      holds the three cottage rows of the table above. Names are the
      session's choice: short, original, in the town's tone (for example
      "Netmender's Cottage").
    - `static func interior_rows(w, d, door_x, kind) -> Array`: a ring of
      walls around a `w` x `d` floor of `.`, laid out as the inn's rows.
      The far walls (west column, north row) are tall `P`. The near walls
      (east column, south row) are low `e`. The exit portal `X` sits in
      the south wall at `door_x - x0 + 1`, and the start `S` is on the
      floor tile just inside it.
    - `static func build(id) -> Dictionary`: a map definition with the
      inn's theme, ambient, ground, splat, grade, blocks, props and
      structures legends (copy those values; the inn entry in `maps.gd`
      does not change). It also holds the rows, furnished for the kind,
      the `lights`, the `fires`, and the exit portal `X` ->
      {"to": "saltmere", "at": <step + (0, 1)>, "label": "Saltmere"}.
  - **Cottage furnishing**, anchored to the far (north-west) corner so it
    fits the 6x6 farmhouse as well as the 6x7 cottages: hearth `H`
    against the west wall with a fire and a hearth light (as the inn's),
    the bed `B` along the north wall with a chest `t` at its foot, a
    table `T` with a bench `N` or two chairs `w`, a wall shelf `d`, one
    or two kegs/crates `k`. No NPCs. Keep at least 40% of the floor free
    and a path from `S` to the far corner.
  - **Saltmere:** the three steps get portal chars `1`, `2`, `3` in
    `gen_world.py` (put after the existing placements). In `maps.gd`
    Saltmere `portals`, `"1": {"to": "cottage_west", "at": "S", ...}`
    and so on, label = the interior's name. Regenerate
    `data/world_saltmere.gd`. If a step holds a lamppost or clutter,
    move that one thing a tile aside and note it in the Log.
  - **`main.gd` hooks only:** `load_map` takes
    `Interiors.build(id)` when `Maps.MAPS` has no `id`. A portal's
    `"at"` may be a `Vector2i` (the tile to stand on) as well as a
    marker char: `player = at if at is Vector2i else markers.get(...)`.
    Change the parameter type to match. Nothing else changes in
    `main.gd`.
  - Tests: extend `tools/tests/interior.gd` (the inn checks stay). For
    each `Interiors.LIST` id: the Saltmere portal exists at its step,
    the map loads, the floor equals the footprint, there is a path from
    `S` to the far corner, at least 40% of the floor is free, and the
    exit returns the hero to step + (0, 1). Print
    `PASS interior template`. Add a shot `i_cottage` (inside
    `cottage_west`, noon) to `screenshots.gd`.
  - Images: `i_cottage.png` once, and one more view after a fix. Check
    that nothing floats, nothing is mirrored, and the hearth sits
    against the wall.
  - Files: `data/interiors.gd` (new), `data/maps.gd` (Saltmere
    `portals` only), `tools/gen_world.py`, `data/world_saltmere.gd`,
    `main.gd` (the two hooks), `tools/tests/interior.gd`,
    `tools/tests/screenshots.gd`.
  - Check: `PASS interior` and `PASS interior template`, and the
    playthrough with every earlier `PASS` line.

- [x] **T28 Townhouse and warehouse interiors** — model: Sonnet (budget
  40 tool calls)
  - Add the four T28 rows of the table to `Interiors.LIST`, with portal
    chars `4`, `5`, `6`, `7` at their steps (same steps as T27).
  - **Townhouse (7x8):** two rooms. A low `e` partition across the
    floor at about two-thirds depth, with a 1-tile gap. The front room
    has the hearth, table and chairs. The back room has the bed, chest
    and shelf. Two lights: the hearth, and a candle in the back room.
  - **Warehouse:** kegs and crates (`k`, `rack` `R`) in rows along the
    far walls, with an aisle down the middle from `S` to the far wall.
    No hearth. One dim light near the door. The 5x8 warehouse keeps one
    row only.
  - Floor rule as T27 (at least 40% free, path to the far corner). No
    NPCs.
  - Files: `data/interiors.gd`, `data/maps.gd` (Saltmere `portals`
    only), `tools/gen_world.py`, `data/world_saltmere.gd`,
    `tools/tests/interior.gd` (it already loops over `LIST`; add
    nothing unless a kind needs its own check),
    `tools/tests/screenshots.gd` (add `i_townhouse`).
  - Images: `i_townhouse.png` once, and one more view after a fix.
  - Check: `PASS interior template` covers all seven interiors, and the
    playthrough passes; render_budget passes (left to CI).

- [x] **T29 Smithy forge light** — model: Sonnet (budget 20 tool calls)
  - T25 left the forge unlit: it is dark and mostly hidden by the roof
    from the game camera. Add a `fires` entry and a `lights` entry to
    the Saltmere map at the forge hearth inside the smithy footprint
    (22, 46, 28, 52). The session finds the forge tile from the
    `smithy` preset in `render_buildings.py`; read it, don't render.
    Glow size and lift as the inn's hearth. The light burns day and
    night (it is a working forge), so it is not added to the lamps.
  - Files: `data/maps.gd` (Saltmere only). Touch `main.gd` only if
    Saltmere's lights do not show because the day/night code overwrites
    `map_lights`; then make the smallest hook and note it.
  - Images: one shot of the smithy at night (reuse the `w_night` code
    path with the hero at (25, 54)), viewed once.
  - Check: the playthrough and daynight pass.

- [x] **GATE 7** — owner plays the APK. Play notes should cover: walk
  into every house. Do the interiors feel like the same world as the
  inn? Is any kind too empty or too crowded? Can you see the forge
  glowing at night? Any building whose door is hard to find or tap?

### Milestone 8 — the town works at the door

Gate 7 notes: the seven interiors match the inn. Some rooms feel too empty
(the owner did not say which kind). The forge glow is hidden under the
smithy roof. **The owner can't get into Hollowfield Farmhouse.**

Cause, found at the review: the farmhouse step (35, 42) is the only tile
row between the farmhouse (y 36-41) and the town wall (y 43). From the
camera the wall stands in front of the step and hides it, and the only
way round is the north gate (x 18-20): about 71 steps from the tile just
south of the wall. The map and the portal are fine (a BFS from `S` reaches
all seven steps). The interior test passes because it teleports.

- [x] **T30 Farmhouse gate** — model: Sonnet (budget 20 tool calls)
  - Open a one-tile gate in the town wall at (34, 43):
    `put(34, 43, "d")` in `gen_world.py`, after the existing placements,
    the same ground as the north gate's `ddd`. Regenerate
    `data/world_saltmere.gd`. Not (35, 43): the tile south of it, (35, 44),
    is the inn's corner. (34, 44) and (34, 42) are open, and (34, 42) is
    already the farmhouse's `"out"` tile, so `data/interiors.gd` does not
    change. The review measured the walk from Saltmere's `S` (19, 63) to
    the farmhouse step: 75 tiles now, 24 with the gate. The other six
    doors are 10-34 tiles away.
  - Test, in `tools/tests/interior.gd`: load Saltmere, and for each
    `Interiors.LIST` id check that `path_to(<S tile>, step)` is non-empty
    and at most 40 tiles long. This is the check the teleporting test
    lacked. Print `PASS interior doors`.
  - Files: `tools/gen_world.py`, `data/world_saltmere.gd`,
    `tools/tests/interior.gd`.
  - No images. Check: `PASS interior`, `PASS interior template`,
    `PASS interior doors`, and the playthrough.

- [-] **T31 Forge glow you can see** — FOLDED into Gate 8 on 2026-11-17 (the owner places and tunes the light by eye with the dev menu, T35; the values go into a tweak session). Was: model: Sonnet (budget 20 tool
  calls)
  - The forge entry T29 added (fire at (25, 46.6), light at tile
    (25, 47)) stays. The roof hides it. Add the light that spills out of
    the smithy's open south front onto the street. Add a second `fires`
    entry on the ground just outside the front, at (25.0, 53.0), with
    lift 0 and size 2.2. Add a second `lights` entry at tile (25, 53),
    with lift 10, radius 300 and strength 1.1. Both burn day and night,
    like the first pair.
  - Files: `data/maps.gd` (Saltmere `fires`/`lights` only).
  - Images: one night shot with the hero at (25, 55) (the T29 code path),
    viewed once. If the spill is still not visible, raise the strength
    once and log the value. Do not view it again.
  - Check: the playthrough and daynight pass.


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

- [ ] **T32 People at home** — moved to Later at Gate 8 (owner: after the slice); this is its card. Model: Sonnet (budget 30 tool calls) — `sketch`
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

- [x] **GATE 8** — owner plays the web build (or the APK) with the dev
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

Gate 8 answers (2026-11-17; four tap questions, no other play notes):
the slice and the "done when" list approved as proposed; sound from CC0
packs a session fetches; the test character from a CC0 source a session
fetches; T32 after the slice (to Later). No answer on the forge light,
the farmhouse, combat feel or which rooms. Milestone 10 is in `PLAN.md`.

## Log (archived rows)

| Date | Task | Status | Tool calls | CI | Notes |
|---|---|---|---|---|---|
| 2026-11-15 | T1 Levels and XP | DONE | ~14 | pass (run 41) | Level curve 30*lv XP; +10 HP, +1 dmg per level; full heal on level-up; sentry kills give no XP. |
| 2026-11-15 | T2 Merchant | DONE | ~14 | see PR (run 43) | Merged ccr-46ba49c9-vgl2lx; only conflict was update_ui in main.gd (kept Lv label + shop auto-close). |
| 2026-11-15 | Plan written | DONE | 6 | n/a | Top model; no game code changed. |
| 2026-11-15 | T3 Quest-giver | DONE | ~22 | see PR | Warden Hale (`Q`, plaza); chain fox x3 / enter Warrens / kill Old Ember; progress counts once started, payout in order; saved to user://quests.json; local playthrough prints PASS quest. |
| 2026-11-15 | Gate 1 review | DONE | ~8 | n/a | Top model; no game code. T1–T3 used 14/14/22 calls against the 40 budget, so task sizes stand. Owner asked for a quest conversation window: T4, Sonnet. Milestone 2 cards written; second dungeon moved from Haiku to Sonnet (map rows plus a world placement is too much for Haiku). |
| 2026-11-15 | T4 Quest window | DONE | ~25 | see PR | `quest_ui.gd` window (Accept/Decline, Goodbye, Complete Quest); payout moved to `main.gd complete_quest`; local playthrough prints PASS quest window/quest/level; viewed `w_quest.png` once, no overlap (panel covers the HUD tracker line while open). |
| 2026-11-15 | T5 Second dungeon | DONE | ~16 | see PR | `hollow` map (The Hollow Deep, NW cave `F`, return `E`), 4 new monster types incl. boss Vael; `tools/tests/dungeon2.gd` added to run_all; Godot not available locally so verified via CI only. |
| 2026-11-15 | Talents planned | DONE | ~6 | n/a | Top model; no game code. Owner asked for abilities, combat trees and talent points: cards T8 (points, three trees, panel, passives) and T9 (three abilities, capstones) written and queued ahead of T6/T7 so levelling pays off before elites arrive; Gate 2 stays after T7. |
| 2026-11-15 | T8 Talent points | DONE | ~25 | see PR | Built to the card (Blade/Bulwark/Ember, `talents.gd`, `talent_ui.gd`, reset); first attempt diverged from the card and was redone after merging main; local playthrough prints PASS talents/quest/level; panel not viewed. |
| 2026-11-15 | T9 Abilities | DONE | ~22 | see PR | `abilities.gd` + `hurt_monster`/`hero_roll`/`use_ability` in main.gd; ability row at y=505; abilities with no target spend no cooldown; local playthrough prints PASS abilities/talents/quest/level; buttons not viewed. |
| 2026-11-15 | T7 Merchant stock by level | DONE | ~22 | see PR | `SHOP_STOCK` entries are `{id, lv}` with `ware_ids(level)`; ashwood_sabre (3), studded_leather (5), dens_fang (7, chosen over cinder_ring); wares grid widened to 4 columns (68 px) so eight fit left of the bag; shop test prints PASS stock tiers; Godot not available locally, CI only. |
| 2026-11-15 | T6 Elite monsters | DONE | ~14 | see PR | `ELITE` in monster_types.gd; `roll_elite` in main.gd on spawn/respawn (not bosses/summons, >=12 tiles from `S`); extra loot = random non-potion item one rarity above the type's weakest `one_of` drop; name shown above HP bar; playthrough prints PASS elite; Godot not available locally, CI only. |
| 2026-11-15 | Gate 2 review | DONE | ~6 | n/a | Top model; no game code. T4–T9 used 14–25 calls against the 40 budget (T8 25 including a full redo after diverging from its card: "the card is the spec" rule added), so task sizes stand; T5, T6 and T7 were verified through CI only, which worked. Owner: everything works, feels primitive, art later. Milestone 3 written: T10 combat feedback, T11 Hollow Deep quests, T12 day and night, T13 reset price, Gate 3. |
| 2026-11-15 | Gate 2 follow-up | DONE | ~2 | n/a | Owner approved Milestone 3 except screen shake: removed from T10 (flashes, floater pop and cooldown sweeps stay). |
| 2026-11-15 | T10 Combat feedback | DONE | ~14 | see PR | `feedback.gd` flash helper; white hit flash, red hero flash (returns to Iron Skin grey), floater pop (1.6x to 1.0 in 0.15 s) for crits and ability hits, shrinking cooldown sweep on ability buttons; playthrough prints PASS feedback; Godot not available locally, CI only. |
| 2026-11-15 | T11 Hollow Deep quests | DONE | ~20 | see PR | `CHAINS` in data/quests.gd; `quests.gd` keeps a record per chain (old save loads as hale); Tolvar (`q` at 20,56 — `T` was already trees; cinder_ring reward); playthrough prints PASS quest chain 2; Godot not available locally, CI only. |
| 2026-11-15 | T12 Day and night | DONE | ~30 | see PR | `daynight.gd` (600 s day, starts 0.3); `"day_night": true` on Saltmere; `lamps` gathered in `load_map` (9 lampposts + lighthouse top at -260 px); lamp lights added in `update_lights` while `lamps_on()`; `shadow_root.modulate.a` follows `shadow_strength()`. Note: the lighting pass stays on in daytime because it also carries the colour grade; at noon it just has no lights (count 0). Local run (Godot 4.7.2): `PASS daynight`, playthrough passes, render budget passes at midnight (night plaza 244 draw calls, 26 MB); viewed `w_night.png` once: readable, lamps glow. |
| 2026-11-15 | T13 Reset price | DONE | ~24 | pending (no local Godot; check the run for this push) | `reset_cost(level)` in talents.gd (0 below level 5, else 10 x level); the button reads "Reset (70 g)" or "Reset", disabled with nothing spent or too little gold; paid through `inv.add_gold(-cost)` (no spend function existed). Playthrough prints PASS reset cost, not part of its exit check. |
| 2026-11-15 | Gate 3 review | DONE | ~12 | n/a | Top model; no game code. T10–T13 used 14–30 calls against the 40 budget, so task sizes stand (T12, the largest, 30). Owner: combat better, night works, Tolvar good, Reset price not judgeable yet. Found the Wildfire bug's cause (missing `splash` key; bot never bought the capstones). Milestone 4 written: T14 Wildfire fix, T15 lit lamps, T16 hero gear renders, T17 hero wears his gear, Gate 4. |
| 2026-11-16 | T16 Hero gear renders | DONE | ~25 | not run (game unchanged) | Eight sets (4 bodies, 4 weapon overlays via holdout) rendered, packed, 3.9 MB; contact sheet viewed once, fang glow toned down after and not re-viewed; 88 px height not measured. |
| 2026-11-16 | T14 Wildfire fix | DONE | ~14 | pending (CI run for this push) | Added `splash: 0.5` to wildfire and repaired the three Ember texts; playthrough gained `_test_all_talents` (every talent at max, Cleave/Firebolt/Iron Skin each used once, ranks restored), printing PASS/FAIL all talents and folded into the playthrough exit check. Local Godot not run; verify on CI. |
| 2026-11-16 | T15 Lit lamps | DONE | ~20 | pending (CI run for this push) | Lamppost light now at the post's foot (tile centre, 16 px up); additive glow (`DayNight.build_glow`, shared texture/material) on each lantern, faded by `1 - shadow_strength()`; viewed w_night.png once, glow was on the post top so lantern offset (22, 16) was added; daynight test prints PASS lamp glow; playthrough passes locally. |
| 2026-11-16 | T17 Hero wears his gear | DONE | ~30 | pending (CI run for this push) | New `hero_look.gd`; hero body set by armour, weapon overlay as child sprite (shares modulate, so flash and Iron Skin carry; hero has no see-through material). Playthrough prints `PASS gear look`. T16 was only on its own branch, merged in first. `w_gear` viewed once: hero stands partly under a stall roof, weapon not clearly readable at that size; check on the phone. |
| 2026-11-16 | Gate 4 review | DONE | ~8 | main green (runs 70, 72, 76) | Top model; no game code. T14–T17 used 14–30 calls (T16 25 of its 60), so task sizes stand; the three "pending" CI results all came back green on main. Owner: Firebolt works with Wildfire, gear looks good, Firebolt cast animation and facing parked until art. Milestone 5 written, no art: T18 attack tells, T19 economy pass, T20 buy-back, T21 sound (owner to confirm the OpenGameArt CC0 source), Gate 5. |
| 2026-11-16 | T18 Monster attack tells | DONE | ~40 | pending (CI run for this push) | `MonsterTypes.TELL`, `feedback.tell`, `start_tell`/`resolve_tell` in main.gd (wind-up starts the attack animation; bite and reach test at its end, grey "miss" floater otherwise; time stays 0.45 s since hero steps take 0.18 s); playthrough prints PASS tell; also fixed the `flash_tween` get_meta error spam with `has_meta`. Local playthrough passes (6 runs, over the 3-run rule while debugging the test). |
| 2026-11-16 | Gate 4 follow-up | DONE | ~5 | n/a | Top model; no game code. Owner: sound waits, scale and artwork first; toy-town feel near buildings; wants interiors sized to the outside. Measured: 1 tile = 1.05 m, houses are 4.2 x 2.1 m to 5.3 x 4.2 m with 2.5 m walls. Strategy written into Milestone 5: true-size footprints, modelled detail at person height, interiors as portal maps, pilot before rebuild. T22 (pilot inn) and T23 (its interior) queued first; T21 Sound moved to Later; T18–T20 keep their place before Gate 5. |
| 2026-11-16 | T20 Buy-back | STOPPED | ~14 | pending (CI run for this push) | Stop rule: the Sold row has no room under the wares grid (wares end y 298, details start y 318; the row needs about 94 px) and the card forbids moving the wares grid. Done: `inventory.gd` `sold` list (4, session-only), `sell()` records, `buy_back(i)` and `cannot_buy_back(i)`; `tools/tests/shop.gd` prints `PASS buy-back`. Not done: `shop_ui.gd` row (needs an owner decision on where it goes). Not ticked. Local: Godot not run; CI is the check. |
| 2026-11-16 | T22 True-size pilot building | DONE | ~30 | pending (CI run for this push) | `timber_house()` in render_buildings.py (box-built frame, recessed windows/door, jetty, 50 deg roof, chimney, sign; `render_buildings.py inn` renders only that kind); Tarred Gull at x35-41, y44-52, door `i` (38,52), outside the east gate (the town has no free 7x9 plot); sentry moved (34,53)->(33,51); hedge corner (41,43) is 1 tile from its back corner. Departures: upper-storey window sills 0.6 m not 1.0 (the 0.5 m eaves hide the tops from the camera). Viewed render and `w_inn` once each. Local: playthrough all PASS, render budget PASS (worst 358 draw calls, in `hollow`; Saltmere texture memory 31 MB at shore, 28 at plaza, about +1 MB). |
| 2026-11-16 | T19 Economy pass | DONE | ~28 | pending (CI run for this push) | New `tools/tests/economy.gd` (`PASS economy`). 14 numbers changed + 3 loot tables added: Hollow Deep monsters (gloom, barrow, pup) had no loot at all, so they now drop gold piles (a departure from "numbers only", needed for Target 3). Before/after in the PR. |
| 2026-11-16 | T23 Inn interior | DONE | ~32 | pending (CI run for this push) | `inn` map (7x9 floor, tall plaster far walls, 16 px near walls, partition with gap, hearth block + 2 candle lights via new `"lights"` map key and `map_lights`), portal `J` on the step in front of the door (the door tile itself is a solid building tile, so the portal is the step; return marker `K` one tile south), Marta (`innkeeper`, not clickable), furniture: table1x2, bench1x2, bed2x1, shelf (Poly Haven CC0, credited); `PASS interior`, playthrough and render_budget pass (inn: 228 draw calls, 21 MB texture; worst 357 calls / 31 MB). Bed switched from old_bed_frame to vintage_day_bed after the first sheet (bare iron frame). |
| 2026-11-16 | T24 Inn furnishing | DONE | ~50 | pending (CI run for this push) | 8 kinds + rug: `@hearth` (hearth1x2), `@counter` (counter2x1/1x2), `@rack`, `@rug` (decal) built in code; stool, chair, chest, wallshelf from Poly Haven (wooden_stool_01, painted_wooden_chair_01, treasure_chest, painted_wooden_cabinet + jug_01); polygon limit check added to `place()`. `inn` rows re-dressed (63-tile floor, ~47% free; one stool moved so the diagonal path stays open); new map keys `fixed_decals` and `fires` (`add_fire_glow` in main.gd, steady additive glow). Local: `PASS interior`, playthrough passes. Counters used one kind per orientation (C and D are not adjacent, or `tile_groups` would merge them). Draw calls/memory not measured (render_budget left to CI). |
| 2026-11-16 | Queue repair | DONE | ~12 | pending (CI run for this push) | Top model; no game code. T23 and T18 were each built twice and T19/T20 ran ahead: three sessions pushed without a pull request, so `main` kept their boxes unticked while the pasted messages moved on. Combined PR #28 (T23 + T18) and PR #29 (T20 logic) into one branch; duplicates left unmerged on `ccr-bf77fb54-1xxtyg` and `claude/monster-attack-tells-xaec31`. Added the in-step check, the pull request in every pasted message, and "merge before the next session". |
| 2026-11-16 | CI fix after PR #30 | DONE | ~15 | green (run 89) | Top model. `shop.gd` failed to parse on `main` (`var bb_ok :=` from untyped `inv`); typed `bb_ok`/`bb_poor` as `bool`. PLAN: merge only green pull requests; a session without local Godot waits for its CI result before reporting. |
| 2026-11-16 | Gate 5 review | DONE | ~25 | none (PLAN.md only; CI skips `.md` pushes; main green, run 90) | Top model; no game code. T18–T23 used 14–40 calls (T22 30 and T23 32 of their 60; T18 40 with 6 verification runs, over the 3-run rule), so task sizes stand. Owner: inn is the right idea, furniture short and it clashes with the old houses; tells work; gold and Reset not judged; buy-back as Wares/Sold tabs. Milestone 6 written: T20 resumed (Sonnet, tabs), T24 inn furnishing, T25 building kinds, T26 Saltmere rebuilt (layout with coordinates), Gate 6; T27 interiors in Later. |
| 2026-11-16 | T25 Building kinds | DONE | ~25 | none expected (art tool only; CI skips nothing but no game file changed) | `timber_house(..., preset=)` + `PRESETS` dict (inn, townhouse 7x8, cottage 6x7 with dormer and log lean-to, warehouse 10x8 with cart door and hoist, smithy 7x7 open-fronted with stone forge, hood, anvil on stump; no painted glow). `render_buildings.py --preview out.png` writes the 5-kind contact sheet (mannequin each) to `tools/.cache/`. Deliberate departure: the committed inn PNG is not reproducible in this environment (an unchanged-code render already differs), so I checked the refactor against a render of the *old* code made here: inn PNG and shadow byte-identical. Smithy interior (hearth, anvil) is dark and mostly hidden by the roof from the game camera: T26 may want to tilt it or add the forge light. No tiles or maps changed. |
| 2026-11-16 | T26 Saltmere rebuilt | DONE | ~45 | pending (CI run for this push); local run_all all pass | New layout in `gen_world.py` (wall to x 57, streets, lane, plaza y57-65, 9 buildings + inn + lighthouse at (60,63)); new chars X/x townhouse, N/V cottage, B/w warehouse, O smithy (`GROUPS`/`DOORS` in render_buildings.py, legends in maps.gd); old houses and their PNGs removed. Departures: cottage doors are on the south face (`timber_house` only builds doors on +v); farm cottage is 6x6 (33,36)-(38,41) (wall at y 43); no forge light added. `w_inn` moved last in screenshots (its portal step carried later shots into the inn). Budget: worst draw calls 363 (hollow, unchanged), Saltmere texture memory 37 MB at shore / 35 night plaza (was 31/28), plaza 201 calls. Viewed `w_plaza` (reads well) and `w_street`: the south-row roofs cover the cross street from the camera, so the hero walks half under them; check on the phone. Shadows of 4 new sprites touch their canvas edge (warning only). |
| 2026-11-16 | Gate 6 review | DONE | ~20 | none (PLAN.md only; main green, run 100) | Top model; no game code. T20 (resumed), T24–T26 used 25–50 calls; the art tasks stayed inside their 60, so task sizes stand. The owner's message came with the notes placeholder unfilled; asked once, answer: "scale good, crowding realistic", which approves the town. Milestone 7 written: T27 split into T27 (template + 3 cottages) and T28 (townhouses + warehouses), T29 smithy forge light (T25/T26 leftover), Gate 7. A portal's `"at"` may now be a tile, so the 7 interiors need no marker chars (only `npAHUY` and digits were free). Gold and the Reset price went unjudged at three gates and are dropped from the gate notes; the economy test holds the targets. Parking lot empty. |
| 2026-11-16 | Off-plan: APK install size (owner asked) | DONE | ~30 | green (run 102, all tests pass) | Phone showed 150+ MB. Measured: game data only 22 MB (ETC2 only); the engine library is 76 MB and was stored compressed, so Android kept a second unpacked copy. CI now exports a release build through Gradle with `compress_native_libraries=false` (engine runs in place), same key; APK is `MirReborn.apk` (97.7 MB download, libs stored; installed ~100 MB instead of ~122 MB plus the unpacked copy). `--install-android-build-template` must sit on the export command line or Godot just runs the game and hangs. Bigger cut later: a custom engine build without 3D (Parking lot). |
| 2026-11-16 | T27 Interior template and cottages | DONE | ~30 | pending (CI run for this push); local: interior, interior template, playthrough and every earlier PASS line pass | New `data/interiors.gd` (`LIST`, `interior_rows(w, d, door_x, kind)` where door_x is counted from x0, `build(id)`, plus `glow()` for rug/fire/lights and `exit_tile(id)`); `load_map` takes `Interiors.build` for unknown ids and accepts a `Vector2i` `at`. Names: Netmender's Cottage, Saltcooper's Cottage, Hollowfield Farmhouse. Departures: the town wall sits on the tile south of the farmhouse step, so that entry has an `"out"` tile (34, 42) instead of step + (0, 1); the farmer who stood on that step moved to (37, 42). Viewed `i_cottage.png` once: hearth against the wall, nothing floats or is mirrored; 29/42 floor free. |
| 2026-11-16 | T28 Townhouse and warehouse interiors | DONE | ~20 | pending (CI run for this push); local: interior, interior template, playthrough and every earlier PASS line pass | Four `LIST` rows (Chandler's and Ropewalker's Townhouse, Harbour Warehouse, Tallow Store), portal chars `4`-`7`, `_furnish_townhouse` (e partition at y 3, gap in the door's column, hearth/table front, bed/chest/shelf back, hearth + candle lights) and `_furnish_warehouse` (north row of R/k, west column + east pair only on the 10x8, aisle clear, one dim lantern). `glow` got an optional `door_x`. Chest sits at the bed's foot (4, 1): at (2, 2) it sealed the corner. Added `i_townhouse` to screenshots; not viewed (no-images rule). |
| 2026-11-16 | Gate 7 review | DONE | ~20 | none (PLAN.md only; main green, run 109) | Top model; no game code. T29 (PR #41, green) left no Log line and did not rewrite "Next session"; its diff is 4 lines in `maps.gd`. T27/T28 used 30/20 calls against 40, so task sizes stand. Asked once for the notes: interiors match the inn; some too empty (kind unnamed); forge hidden under the roof; can't get into the farmhouse. Traced the farmhouse to the town wall hiding its step and a 75-tile walk from `S` (map and portal are fine); a gate at (34, 43) makes it 24 ((35, 43) opens onto the inn corner). Milestone 8 written: T30 farmhouse gate, T31 forge spill light, T32 people at home (from Later), Gate 8. Parking lot empty. |
| 2026-11-16 | T30 Farmhouse gate | DONE | ~14 | green (run 110; main run 111) | Gate `put(34, 43, "d")` in `gen_world.py`; only that tile of `world_saltmere.gd` changed. New `door_walk_checks` in `interior.gd` (`PASS interior doors`): walks from `S` are 11-35 tiles, farmhouse 24 (was 75). Local run: interior passes; playthrough left to CI. |
| 2026-11-17 | Process review (owner asked) | DONE | ~45 | none (`.md` only) | Top model; no game code. Owner asked how to work better. Found: the loop to the owner's eyes is slow and blind (forge light and farmhouse each took a gate), art made at final quality before the look is set (houses redone, a third version in Later), 13 of ~43 sessions spent on process, PLAN.md 97 KB read every session. Owner chose: itch.io draft page for a web build, phone only (no editor), v0.1 = finish what exists. Changes: M1–M8 cards and older Log rows moved to `PLAN_ARCHIVE.md`; "No images" replaced by "One look"; `sketch`/`final` cards; v0.1 box and fence; slice proposal; Tweaks section; Milestone 9 (T33 web build, T34 dev menu, T35 light tweaks, T36 gyms); T31 folded into Gate 8; T32 held for Gate 8; Later split into v0.1 and v0.2. Follow-up: a Sonnet session started before this pull request was merged and stopped at the in-step check, as it should, but its `git branch -r --no-merged` found nothing (its clone knew only `main`); step 2 now fetches every branch, checks open pull requests and names the three stale branches. |
| 2026-11-17 | T33 Web build on itch.io | DONE | 12 | green (run 112; main run 113) | Web preset, export step and butler publish step added; Godot not run locally, so the web export size is unconfirmed until CI. Gate 8: it is 290 MB (both GPU texture formats in the `.pck`); T37 shrinks it. |
| 2026-11-17 | T34 Dev menu | DONE | ~25 | green (run 114; main run 115) | `dev_menu.gd` with Go/Time/Hero tabs, Dev button top right, `god_mode` hook. Local: `PASS dev menu`, playthrough passes, one screenshot viewed. Go to a portal stands on the tile beside it (standing on it would enter the building). |
| 2026-11-17 | T35 Light tweaks | DONE | ~28 | green (run 116; main run 117) | Lights tab in `dev_menu.gd` (nearest 6 rows, sliders, move, Remove, Add light/fire here, Copy + read-only TextEdit); `dev_overrides` + `rebuild_map_lights` in `main.gd`. Local: `PASS dev lights`, playthrough ends back in Saltmere, one night screenshot viewed. Departures: dev-menu info line shortened (no gold) so it clears the fourth tab. |
| 2026-11-17 | T36 Gyms | DONE | ~35 | green (run 118; main run 119) | `data/gyms.gd` (`gym_lineup`, `gym_arena`), two Go entries, `load_map` lookup, `"dummy"` map key (dummies skip AI, sentries, elites). Local: `PASS gyms`, playthrough back in Saltmere, one lineup shot viewed. Test waits a frame before loading the gym (chunks freed in the same frame draw once against the new map). |
