# Mir Reborn — project guide

A nostalgic isometric action RPG for Android, built in Godot 4.7 (GDScript,
Compatibility renderer). It recreates the *feel and mechanics* of old Korean
MMOs like Legend of Mir 2 (click-to-move tile combat, open world, dungeons,
loot) with **original content only**. Never copy names, characters, maps, art
or data from Mir or other games; "inspired by" themes are fine.

## Read PLAN.md first
`PLAN.md` holds the session rules, the stop rules and the queue's order; every card is a file in
`plan/cards/`. Do the card your message names and nothing else: `python3 tools/session.py start <id>`
checks it is yours to do and prints what to read. PLAN.md's rules override the habits below (for
example its "One look" rule). Finished milestones and older Log rows are in `PLAN_ARCHIVE.md`;
don't read it unless a card points there.

**This file is the core only** (owner, 2026-12-17: Claude Code's docs advise under ~200 lines; longer
files are followed less reliably). Each system's notes are in `.claude/rules/<topic>.md`. A rule file
loads by itself when you Read or edit a file its `paths:` names; `grep` does not load it, so read the
ones your card's `Read:` line names. A new note goes into its system's rule file in a line or two, never
here; a new system gets a new rule file with `paths:` (a rule file without `paths:` loads in every session).

| `.claude/rules/` | Holds |
|---|---|
| `world.md` | `world.gd` and sectors, the province, `data/maps.gd`, spawn lists, the minimap, sun shadows, structures, decals, the ground, water and lighting shaders, `elevation.gd` |
| `town.md` | the owner's town plan in full, the town kit, stored scales, the inn (pianist, tavern), Odric, the harbour, the island and lighthouse, the boat, the mill (T116) |
| `rock_kit.md` | `render_rocks.py`: the rock kit (T93b–T108), the quay wall, the rampart, hedges, worn timber and stone |
| `bridges.md` | bridges and waterways: the eight bridge concepts and their sizes, the rules they set for rivers and gorges, `--sites` |
| `dungeons.md` | the owner's dungeon notes in full, `gen_dungeon.py`'s floors, the wall kit and its laying, each floor's look, landmark rooms, the dungeons' pieces (T107–T107d) |
| `characters.md` | the dungeons' monsters (T138), every set at 2x (T149), the Blender character gotchas (rigs, hair, blades) |
| `fx.md` | the owner's effects note in full, `fx.gd` and `render_fx.py` (T117–T119, T126, T127), the power colour |
| `skills.md` | the owner's skills note in full, the classes, `skills.gd`, talents, stones, `crew.gd` (the Drowned Captain), mana |
| `party.md` | the party from the Tarred Gull (T201): `party.gd`, `party_ui.gd`, `data/party.gd`; what is not finished |
| `ui.md` | `hud.gd`, the start screen, `tap_tip.gd`, `inventory.gd` and the bag's stacks |
| `voice_notes.md` | the owner's spoken play notes: `voice_note.gd`; a `mir-notes-*.zip` from them is read with `python3 tools/voice_notes.py <zip>` |
| `main.md` | `main.gd` at runtime, monster and item data, `sound.gd`, the supply run |
| `art.md` | the scale and grounding rule, the art pipeline's rebuild order in full, Blender and Poly Haven gotchas, Kaggle |
| `tiles.md` | the Joiner: what gives the tile grid away, the ladder of fixes, the baseline |
| `feel.md` | movement, fights and the whole screen (owner, 2026-12-25): the three checks, today's scores, what to fix first |
| `tests.md` | every test in `tools/tests/` and what it checks, the last budget baseline |
| `ci.md` | `build.yml` in full: what builds when, the APK, the quotas, itch.io |

## What the owner wants
- Nostalgia first: dark, gritty, pre-rendered look. **Not** cartoony
  (no Stardew/Pokémon outlines or bright palettes).
- UI (owner, 2026-11-19): carved dark stone with gold filigree, ancient and
  embellished (scrolls, beads, set gems), **no steel and no rivets**, in a
  phone layout. The target is the mock-up in `tools/mockups/` (PLAN
  Milestone 11).
- **Pictures before models** (owner, 2027-01-01, on four helmets built in code: "You are better at requesting images than
  creating them, we are hitting the same problem as before, this is a workflow issue"): anything with a design of its own (a figure,
  creature, armour, helmet, weapon, set piece) starts as prompts on the owner's picture board (`plan/pictures.md`), an owner request too.
  The session stops there; nothing of it is modelled before the owner's picture is in. In full: "Art cards" in `plan/art.md`.
- Free art for now (CC0 photos, Blender renders of CC0 models, generated
  textures); paid art later as fine-tuning. Every asset is a named PNG slot so
  it can be swapped.
- Town (owner, 2026-11-23 to Gate 13d): Saltmere keeps a fishing village's story, laid out for the camera
  (the crowded part up-screen, the routes open like a dock), built from a kit of pieces placed by hand and
  judged from in-game shots, never symmetrical. The town passed at Gate 13d. In full: `town.md`.
- Effects (Gate 13d): the strike and spell effects are rendered in Blender (`tools/render_fx.py`), never
  painted in numpy by `tools/fx/gen_fx.py`, every choice kept in EFFECTS.md. In full: `fx.md`.
- Skills (2026-12-07): `SKILLS.md` is the design (a trainer each, abilities and passives learned and ranked by
  use, trees with a fork in every one, stones, a leech cap, nine named builds); `tools/balance.py` weighs the
  builds, and a number changes there first. In full: `skills.md`.
- Dungeons (Gates 14 and 16): floors about 150×150 with wide runs, rendered walls, each floor its own shape,
  look, set pieces, landmark rooms, light and mood; the elites at the mouths and `tall_cave` stay. In full:
  `dungeons.md`.
- Characters (owner, Gate 16: "Yes, all of them"): every character set rendered at 2x and kept in full colour, as
  T138's monsters (`"super": 2`; PLAN's T149–T150c), the web build held near today's size.
- Style (owner, 2026-12-03): `STYLE.md` and its board `tools/mockups/style_board.png`
  (`tools/style_board.py`) are the look all world art is held to: rendered in Blender
  from photographed materials, worn and muted, one sun, real size; nothing painted in
  code or drawn by hand (those read cartoon). From T101 a draft sheet passes the art
  check and the art lead before the owner sees it ("Style" in `plan/art.md`).
- Phones are the target: keep draw calls < 400, texture memory < 100 MB,
  textures ≤ 2048 px wide.
- Show work with in-game screenshots; verify with the playthrough bot.
- The owner works from a phone only (no computer, no Godot editor), so
  everything they see comes through CI builds.
- The finish line is v0.1 (PLAN.md): Saltmere, the Warrens and the Hollow
  Deep finished and polished, no new zones; since 2026-11-21 at Mir's scale
  (Saltmere a seamless 256×256 province, both dungeons several floors deep
  with a boss chamber at the base: PLAN's "Mir's scale" cards). Ideas beyond
  it wait for v0.2.

## Running and testing
Godot isn't installed; download the 4.7.2 Linux binary (from GitHub releases) into the scratchpad.
Sprites are committed in `sprites/`, so no unpacking is needed. First import:
`godot --headless --path . --import`.
- All tests: `GODOT=<binary> tools/tests/run_all.sh` (a pass/fail table, exit code 1 on any failure). CI
  runs it on every push that changes the game; sessions that can't run Godot push and read CI's summary.
- One test: `godot --headless --path . --fixed-fps 60 -s tools/tests/<x>.gd`. Shots and `perf_render.gd`
  need `xvfb-run` (and `--rendering-driver opengl3`); judge look at 1920×1080.
- `playthrough.gd` is the bot (town → the Warrens' floors → Old Ember → loot, save → back in Saltmere,
  `PASS descent`). Delete `~/.local/share/godot/app_userdata/Mir Reborn/save.json` before a clean run.
- The checks that are scripts: `tools/style_check.py` (the art check), `tools/style_review.py` (the art
  lead's ledger), `tools/blind.py` (at a gate: approved pieces marked again, unnamed; `plan/gates.md`), `tools/budget.py` (the Quartermaster: draw calls, texture memory, logic, the web build;
  baseline in `tools/budget.json`), `tools/balance.py` (the Weighmaster: the nine builds),
  `tools/geo_check.py` (the Geographer: could the land exist; `world.md`),
  `tools/tile_check.py` (the Joiner: what gives the tile grid away; `tiles.md`),
  `tools/motion_check.py`, `tools/fight_check.py`, `tools/screen_check.py` (movement, fights, the screen; `feel.md`).
- Every test and what it checks: `tests.md` (it loads when you open a test).

## CI
- `.github/workflows/build.yml` builds the web build and runs the tests on every push that changes the
  game (not `.md` files, not `tools/` outside `tools/tests/`). A green push updates the rolling `dev`
  pre-release and the owner's draft itch.io page (last push wins). A signed APK only on "Run workflow" or
  a commit message with `[apk]`.
- Judge look in the browser (lossless textures), speed on the APK. Artifacts are kept one day; a job that
  fails in ~2 s with no runner and no log is the Actions billing block, not the code (a private repository's
  limit; the owner chose to make it public on 2026-12-19: never commit a key, token or password, `ci.md`).
- Work happens on a feature branch; don't push to main. In full: `ci.md`.

## Code map (main.gd holds the state; the parts beside it work on it; data files hold content)
- `main.gd` — the game's state, the hero, his abilities, loot, UI glue and the frame. What works on that state is beside it, one
  object each: `monsters.gd` (`game.mobs`), `npcs.gd` (`game.folk`), `painter.gd` (`game.painter`: lights, bars, loot, telegraphs),
  `world.gd` (`game.world`), `minimap.gd`, `torch.gd`. New code goes to its subject's file, not into `main.gd`. Never read it whole: `grep -n "^func " main.gd`, then the functions your card names. → `main.md`
- `world.gd` — the map code split out of `main.gd` (made in `_ready` as `world`, `world.game = self`):
  loading, sectors, ground, water, buildings, rocks, the minimap. Tests call `g.load_map`; other map
  functions as `g.world.<fn>`. → `world.md`
- `data/` — content: `maps.gd` (map definitions; the comments at its top explain every key),
  `world_saltmere.gd` and `dungeons.gd` (generated rows), `spawns.gd`, `interiors.gd`, `gyms.gd` (test
  maps), `monster_types.gd`, `npc_types.gd`, `items.gd`, `classes.gd`, `skills.gd`, `talents.gd`, `stones.gd`, `builds.gd`,
  `props.gd` (generated anchors) and `sprites.gd` (generated sheet layouts).
- The rest: `fx.gd` (effects → `fx.md`), `crew.gd`, `skills.gd`, `talents.gd`, `stones.gd`, `abilities.gd`
  (→ `skills.md`), `hud.gd`, the `*_ui.gd` panels, `start_screen.gd`, `tap_tip.gd`, `inventory.gd`
  (→ `ui.md`), `sound.gd`, `savefile.gd`, `logbook.gd` (→ `main.md`), `landmarks.gd` and `crystals.gd` (→ `dungeons.md`), `boat.gd` and `outside_view.gd` (→ `town.md`), `trade_road.gd` (→ `world.md`),
  `elevation.gd` (heights, a test → `world.md`); shaders `*.gdshader`.
- `tools/` — generators and the art pipeline (Godot ignores it: `tools/.gdignore`); `tools/tests/` the
  tests; `tools/session.py` a session's mechanical steps (PLAN.md).

## Art pipeline
Rebuild order: `gen_world.py` (with `town.py`) → `gen_tiles.py`, `gen_noise.py` → `fetch_textures.py`
→ `gen_props.py` → the Blender renders (`render_chars.py`, `render_buildings.py`, `render_rocks.py`,
`render_props3d.py`, `render_items.py`, `render_fx.py`, `render_icons.py`) → `gen_baked.gd` (T151) → `pack_sprites.py` →
`gen_ui.py`; sounds from `gen_sounds.py`. Downloads cache in `tools/.cache/` (git-ignored); credits in
`tiles/CREDITS.md` and `sounds/CREDITS.md`. Never run two renders at once: each rewrites
`data/props.gd` from what it loaded at start. Where a render runs (here or Kaggle) is a rule in
`plan/art.md`. In full: `art.md`.

## Hard-won gotchas (for every session; Blender's are in `art.md` and `characters.md`)
- Texture memory counts the screen (T132): the window's two buffers and the lighting pass's screen copy
  (mipmapped) are ~3.3 screens of RGBA8, 12 MB at CI's 1280×720, 26 MB at 1920×1080, ~35 MB on a 2400×1080
  phone. The ground array, the wall atlas and the decal atlas are made at run time, so they are RGBA8, never
  compressed (export templates can't compress): one 384 px ground layer is 0.75 MB. Unless baked (T151):
  `tools/gen_baked.gd` bakes Saltmere's three into `tiles/baked/` (VRAM-compressed); re-run it after changing a
  baked map's grounds, blocks or decals (`data/baked.gd` says what each holds; a mismatch builds at run time).
- Isometric tile is 96×64; camera pitch = asin(64/96). Character scale: the
  1.83 m mannequin = 88 px tall (matches the hero). Directions are "000"–"315",
  clockwise from screen-up.
- Godot canvas shaders: fragment `COLOR` already includes the texture; meshes
  without vertex colours render transparent black — always give colours.
- Actor sprites change `centered` when animating: anything mirroring them
  (shadows) must copy it every frame.
- A stall roof must stop short of the table front or the high camera hides the goods.
- Fading whole trees when monsters stand behind them left the woods full of
  ghost trees; only the hero gets the see-through window (HP bars show monsters).
- Shader uniforms can't be named `mat2`/`mat3`/`mat4` (GLSL types).
- No local arrays in shaders (`float x[8]`, `float[8](...)`): phone browsers'
  WebGL (ANGLE on Mali) rejects them and the whole shader draws nothing. Use
  vec4s. `web_errors.gd` (removed in T47,
  in git history) showed a phone browser's errors on screen: restore it
  if a web build draws wrong.
- `draw_polygon` calls never batch: build `ArrayMesh`es instead. Mixed small
  textures break batching: atlas them (decals/glows do).
- Buildings: connected tiles of H/n (house) or L (lighthouse) form one
  building; buildings must not touch or they merge.
- Textures import VRAM-compressed by default (`[importer_defaults]` in
  project.godot); `.import` and `.uid` files are git-ignored.
- An exported build (itch.io, the APK) holds only the imported version of a PNG (any
  imported file), never the file itself: `FileAccess`/`Image.load_from_file` on `res://`
  finds it in the editor and the tests and nothing on the phone (T94's palette lookup never
  loaded there; Gate 13b, T94b). Load imported files with `load`/`preload`; one that must
  stay exact gets a committed lossless `.import`.
