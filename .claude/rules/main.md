---
paths:
  - "main.gd"
  - "monsters.gd"
  - "npcs.gd"
  - "painter.gd"
  - "savefile.gd"
  - "logbook.gd"
  - "data/npc_types.gd"
  - "sound.gd"
  - "inventory.gd"
  - "quests.gd"
  - "feedback.gd"
  - "data/items.gd"
  - "data/sounds.gd"
  - "data/monster_types.gd"
  - "tools/gen_sounds.py"
  - "sounds/**"
  - "tools/tests/{playthrough,shop,supply}.gd"
---

# `main.gd` at runtime, items, sound and the supply run

Moved word for word from CLAUDE.md on 2026-12-17, so a session loads it only when it reads
or edits one of the files above (or when its card's `Read:` line names it). Add new notes
here, not to CLAUDE.md.

## From CLAUDE.md's "Code map"

- **The parts of the game (2026-12-26).** `main.gd` holds the game's state (`monsters`, `npcs`, `player`, `ground_items`...),
  the hero, his abilities, loot and salts, and the frame (`_process`). What works on that state is beside it, one object each,
  made in `main.gd` with `game` set in `_ready`, every function under the name it always had:
  - `game.world` (`world.gd`): the map → `world.md`.
  - `game.mobs` (`monsters.gd`): monsters and bosses: `spawn_monster`, `update_monsters`, `start_tell`, `give_way`, `hurt_monster`, `kill_monster`, `remember_floor`. It holds `game` untyped on purpose: typed as `main.gd`, this one file made Godot keep 26 MB more of parsed script (`load_size.gd` watches it; `npcs.gd`, `painter.gd` and `world.gd` are typed and cost nothing).
  - `game.folk` (`npcs.gd`): townsfolk, sentries, animals, the crew's steps: `update_npcs` (its steps `talk`, `watch`, `stroll`, `crew_blow`, `sentry_shot`), `update_wild`, `update_thrall`, `npc_at(p, "shop")`.
  - `game.painter` (`painter.gd`): what is drawn over the map: `update_lights`, `update_prop_fade`, `see_past_boss`, `draw_fx`, `draw_overlay`. It decides nothing.
  - `minimap.gd`, `torch.gd`, and the people's table `data/npc_types.gd` (`NPC_TYPES`, also `game.NPC_TYPES`).
  A new function goes where its subject is, not into `main.gd`; a number only one part uses stands in that part (clip speeds, `*_FPS`,
  stay in `main.gd`: `tools/motion_check.py` reads them there). `spawn_monster`, `spawn_npc`, `spawn_group`, `spawn_wildlife`,
  `recall_monster`, `remember_floor` and `floor_clock` can also be called on `main` itself (`world.gd` and the tests do).
  After moving a name run `names.gd`: Godot does not notice a missing one until its line runs.
- Who he is sent to: a tap sets one of `trade_with`, `train_with`, `ferry_with`, `quest_with` (or `chat_with`); `_hero_action` walks him
  there and `call_on` does what they are for. `let_go()` clears all five: a tap, a halt and a map change call it.
- Saves: `savefile.gd` writes and reads all four `user://*.json`; a save is written beside the old one and takes its place when whole
  (`saves.gd`). A new file goes through it and into its `FILES` (New hero erases those).

- `main.gd` as it was before the split: map loading, ground chunks, blocks,
  props, buildings, NPCs, monsters + boss, hero, loot, lighting, UI glue.
  Key functions: `load_map`, `build_chunks`/`build_splat`/`ground_row`
  (ground as one mesh per 16×16 chunk, blended by `ground.gdshader`), `build_water` (one mesh + `water.gdshader`),
  `place_buildings`/`add_building` (16 px depth-sorted slices), `show_frame`
  (packed sprite sheets via `data/sprites.gd`), `update_monsters`/
  `update_boss`, `update_npcs` (sentries kill nearby monsters, villagers
  wander, the merchant greets), `update_lights` (post shader), `update_prop_fade`
  (building columns and tall props covering the hero get `see_through.gdshader`:
  a soft round window centred on the hero; only those sprites, so batching holds).
  Trading: `NPC_TYPES` entries with `"shop": true` are clickable (`folk.npc_at(p, "shop")`);
  the click sets `trade_with`, `decide_hero_action` walks the hero next to them
  and calls `open_shop`; `update_ui` closes the panel beyond `TRADE_LEAVE` tiles.

- `data/monster_types.gd`, `data/items.gd` (items, rarities, loot tables,
  item `value`s, the merchant's `SHOP_STOCK` and `SELL_RATE`),
  `data/sprites.gd` (generated sheet layouts).

- `sound.gd` (added by `_ready` as `sound`): effects `play(id, at_tile)` from a pool of 8;
  ambience: `_process` calls `sound.follow()` every frame, which picks the map's
  `"ambience"` (`"ambience_night"` while the lamps are lit; `"ambience_zones"` rects win:
  Saltmere's walled town and its shore, woods outside) from `AMBIENCES` in
  `data/sounds.gd`: looping beds that crossfade over 2 s, plus spot sounds (gulls, bells,
  owls, drips) started at random round the listener on panned `AudioStreamPlayer2D`s.
  A map's `"sound_spots"` are fixed emitters (the smithy's anvil). Dev menu → Sound plays
  every slot and pins an ambience. Sounds are slots `sounds/<id>_<n>.ogg` (credits in
  `sounds/CREDITS.md`).

- Supply (T69): potions and tonics are carried (belt 20 each, `Inventory.BELT_MAX`/`TONIC_MAX`), never refilled by a map load or a death; Odric sells three salts (`salt_home`, `salt_day`, `salt_drift`; `Inventory.salts`, `SALT_MAX` 20) read from the HUD's Salts ring (`hud.salt_panel`; `main.use_salt`, 2 s `SALT_CAST`, a hit cancels). Death wakes you on the beach at Saltmere, where the salt chapel will stand (`respawn_hero`, T204: `party.md`). Dungeon maps carry `"mouth": [map, marker]`. The save keeps `map`/`tile` (`inv.where`); `main.resume_position` loads them after the start screen. `tools/tests/supply.gd`.

- Potions in three sizes and packs of six (owner, 2027-01-02): the small ones are still `inv.potions`/`inv.tonics` (ids `potion`, `tonic`), the rest `inv.bigger` (`potion_medium`, `potion_large`, and the tonics'). Count a kind with `inv.on_belt("potion")`, never
  `inv.potions` alone: all sizes share its 20 places. The ring drinks `inv.next_drink(kind, missing)`, the largest that all goes in, else the smallest he has, and shows that one. What each gives back is in `data/items.gd` (`heal`, `restore_mp`); medium is sold from level 5, large from 9. A pack
  (slot `"pack"`, `holds`, `count`) stacks in the bag and `inv.open_pack` pours it onto the belt whole, or not at all. Packs are in the chests and on the two bosses. The bosses were weighed (T203, `fight_bot.gd`) with ten small potions. `supply.gd`.

- No markers at the entrances (T168): only a `"stair"` or `"needs_clear"` portal draws its mark, name and light
  (`portal_marked`); any other is what is built there, and a tap on it (`portal_at`, from `tap_world`) targets its tile.

- Doors, Continue and loot (T169): setting `target` chooses (a door he then stands on takes him), `stand_here()` stops him without choosing (`door_shut`: a kill, a blink, a visit, a map load), so new code that halts the hero calls `stand_here()`, and one that moves him `stop_step()` first. `behind_start` keeps the saved place until Continue; loot goes only on `loot_ok` tiles, `way_between` asks for a path. Every dungeon map needs `"mouth"`.

- Banners, quests and floor memory (T170): `show_banner` queues behind the one on screen; pass `urgent` for a warning or the answer to a tap. Call `quest_event` after the banners it should follow. A quest with no room for its `item` stays open. `remember_floor` also keeps the monsters put aside with their sectors. Every monster kind a floor spawns needs a `LOOT` row (`economy.gd`).

- Pace (owner, 2026-12-23, "more like a jog"; `pace.gd`): the hero covers a tile in `STEP_TIME` 0.28 s, 13 km/h (it was 0.18 s: 21, and 29 straight across the screen). A diagonal step takes 1.41x as long for him, the monsters and the crew, so each keeps one speed every way. His Run clip plays at `HERO_RUN_FPS` 30, its own speed, 164 steps a minute (owner, 2026-12-27: at 22, 120 steps, it was "slowed down", "a little uncanny", and 22 pictures never fall evenly on a screen's 60 or 30). It is a runner's stride (its planted foot fits 7.4 m/s), so his feet slide about 3.6 m/s (1.7 at 22): only a clip with a shorter stride mends both (T193, `tools/lope.py`). Dev -> Hero -> "Run legs" tries 22, 26 and 30 (`hero_run_fps`; not saved; the party's legs follow it). The Captain's crew go at 0.8 of his pace (`THRALL_SPEED`). Every wind-up has `TELL.longer` 0.1 s added in `start_tell`, the Attack clip slowed to match (`m["swing"]`), because his longest step takes 0.4 s; the kinds' and arms' own `tell`s stay as they are.
- Creatures' sheets (2026-12-27; `sheets.gd`): `get_tex` loads one the first time it shows and notes when it was last asked for; `release_sheets` (every 3 s)
  lets go of one nothing has shown for `SHEET_KEEP` 30 s and takes the picture off whoever sleeps past `AI_SLEEP`. The hero's own stay (`load_turns`).
  Draw a creature through `show_frame` each frame it is awake: a texture set once and left would be taken from it when it sleeps.
- No hitch at a tile (owner, 2026-12-27; `pace.gd`): a frame seldom ends just as a step does. What is left of it (`step_over`) goes into the next step (`start_step`), or that frame moves him only part of the way: 80% at 60 frames a second, 40% at 30, 20% at 40, three times a second. Judge it by what is drawn (the camera, after `_process`), not by `draw_grid` between frames. Monsters and the crew still lose theirs (`move_toward` stops at the tile).
- Turns (owner, 2026-12-23; `pace.gd`): running or standing, the hero is drawn in `shown`, which sweeps to `facing` through the facings between (`turn_shown`, `TURN_TIME` 0.033 s each, an about-turn 0.1 s by the viewer's side); a 45-degree turn, a blow, a cast and a fall are at once. Game rules read `facing`, never `shown`. `load_turns` loads his Run and Idle sheets with the map and with a change of gear, so no turn waits for a file.

## When the game stops by itself (owner, 2026-12-27)
`logbook.gd` (`game.logbook`; none in tests) writes down every 5 s where the hero is, the version, minutes, frames a second (by the
clock: Godot cuts a slow frame's delta to 133 ms), the picture's size and its memory. A start that finds the last run still open makes
a note of it: on the start screen once, all of them in Dev -> Notes, under this run's own frames a second. The app keeps them in `user://run.json` and `notes.json`; in the
browser the page does, in the script in `export_presets.cfg` (`html/head_include`: one string, so no double quotes or backslashes).
That script also (1) never tells Godot a frame under 100 px: with aspect "expand" (T196) a frame with no height, as when itch.io puts
the game aside, made the picture endless, and the UI and the taps never came back or the engine stopped; and (2) on a lost WebGL
context, or an error that stops the engine, saves the hero and loads the page again: once by itself, at a tap if it happens again
within three minutes. A new thing that sizes itself from the picture must not be told 0 either (the app has no such guard).

## The light he carries (T211)
`light.gd` (`game.light`) decides what burns and what `painter.gd` `update_lights` draws round him; numbers in `data/lights.gd`. It is dark (`wanted()`) in every map with a `"mouth"` and outdoors while the lamps are on, but not in Saltmere's first two `"ambience_zones"` (town, island) nor a room: there he has today's light for nothing, and a lit candle is that same light.
Candles and crystals are belt things (`inv.lights`, the one begun among them; `inv.light_left`), slot `"light"` (`light` in `data/items.gd` names the kind), kept out of `Items.elite_pool`. Armour with `"light": true` would burn nothing (none has it: T215). The three from the Gull add a candle end each, last in the list, so the 24 drop them first. Dev -> Hero -> "Light". `tools/tests/light.gd`.
