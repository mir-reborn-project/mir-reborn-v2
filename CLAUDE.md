# Mir Reborn — project guide

A nostalgic isometric action RPG for Android, built in Godot 4.7 (GDScript,
Compatibility renderer). It recreates the *feel and mechanics* of old Korean
MMOs like Legend of Mir 2 (click-to-move tile combat, open world, dungeons,
loot) with **original content only**. Never copy names, characters, maps, art
or data from Mir or other games; "inspired by" themes are fine.

## What the owner wants
- Nostalgia first: dark, gritty, pre-rendered look. **Not** cartoony
  (no Stardew/Pokémon outlines or bright palettes).
- Free art for now (CC0 photos, Blender renders of CC0 models, generated
  textures); paid art later as fine-tuning. Every asset is a named PNG slot so
  it can be swapped.
- Phones are the target: keep draw calls < 400, texture memory < 100 MB,
  textures ≤ 2048 px wide.
- Show work with in-game screenshots; verify with the playthrough bot.

## Running and testing
Godot isn't installed; download the 4.7.2 Linux binary (from GitHub releases)
into the scratchpad. Sprites are committed in `sprites/`, so no unpacking is
needed. First import: `godot --headless --path . --import`.

| Test (tools/tests/) | What it does |
|---|---|
| `playthrough.gd` | Bot: town → cave → Warrens → Old Ember → loot/equip/save → exit. Must end "back in Saltmere". |
| `shop.gd` | Clicks the merchant, walks over, buys/sells, checks prices, refusals, save, panel closing. |
| `perf_logic.gd` | Map load time and per-frame logic cost (headless). |
| `perf_render.gd` | Draw calls and memory per area (needs `xvfb-run` + `--rendering-driver opengl3`). |
| `screenshots.gd` | Screenshot tour; PNGs to `$SHOT_DIR` (ends with `w_merchant`, `w_behind_house` (see-through window) and the open trade panel `w_shop`). |
| `draw_calls.gd` | Which layer costs how many draw calls. |

All at once: `GODOT=<binary> tools/tests/run_all.sh` (pass/fail table, exit
code 1 on any failure). **CI runs this on every push**: results are on the
run's summary page, with "screenshots" and "test-logs" artifacts, so sessions
that can't download Godot can push and read the results through GitHub.
Headless: `godot --headless --path . --fixed-fps 60 -s tools/tests/<x>.gd`.
Delete `~/.local/share/godot/app_userdata/Mir Reborn/save.json` before a clean
playthrough. Last baseline: draw calls 136–302, texture memory 15–25 MB,
logic ~0.5 ms/frame, Saltmere loads ~45 ms, APK 40.8 MB.

## CI
`.github/workflows/build.yml` builds a signed debug APK on every push (artifact
"Mir-Reborn-Android"); a GitHub *release* is only published on manual
"Run workflow". Work happens on a feature branch; don't push to main.

## Code map (main.gd is the game; data files hold content)
- `main.gd` — everything at runtime: map loading, ground chunks, blocks,
  props, buildings, NPCs, monsters + boss, hero, loot, lighting, UI glue.
  Key functions: `load_map`, `build_chunks`/`draw_ground` (ground as one mesh
  per texture per 16×16 chunk; maps with `"splat"` use `build_splat` +
  `draw_ground_splat` instead: one mesh per chunk, blended by `ground.gdshader`), `build_water` (one mesh + `water.gdshader`),
  `place_buildings`/`add_building` (16 px depth-sorted slices), `show_frame`
  (packed sprite sheets via `data/sprites.gd`), `update_monsters`/
  `update_boss`, `update_npcs` (sentries kill nearby monsters, villagers
  wander, the merchant greets), `update_lights` (post shader), `update_prop_fade`
  (building columns and tall props covering the hero get `see_through.gdshader`:
  a soft round window centred on the hero; only those sprites, so batching holds).
  Trading: `NPC_TYPES` entries with `"shop": true` are clickable (`shop_npc_at`);
  the click sets `trade_with`, `decide_hero_action` walks the hero next to them
  and calls `open_shop`; `update_ui` closes the panel beyond `TRADE_LEAVE` tiles.
- `data/maps.gd` — map definitions: char legends for ground / blocks / props /
  buildings / npcs / spawns / portals, colour grade, decals, spans. Comments at
  the top explain every key. Maps: `saltmere` (overworld, rows from
  `data/world_saltmere.gd`), `warrens` (dungeon, inline rows).
- `data/monster_types.gd`, `data/items.gd` (items, rarities, loot tables,
  item `value`s, the merchant's `SHOP_STOCK` and `SELL_RATE`),
  `data/sprites.gd` (generated sheet layouts).
- `inventory.gd` (bag/gear/gold/potions, buy/sell/prices, saved to
  `user://save.json`), `inventory_ui.gd` (bag panel), `shop_ui.gd` (trade
  panel: wares left, your bag right; same look as the bag).
- The merchant, Odric the Pedlar (`M` in `gen_world.py`), stands behind the
  north-west plaza stall at (14, 50); his sprites are a Blender render
  (`render_chars.py merchant`: hood, long coat, pack, purse; Idle + a beckoning
  "Attack" from the Interact clip).
- `lighting.gdshader` — one full-screen pass: darkness + point lights + colour
  grade. `water.gdshader` — water drift/shimmer.
- `ground.gdshader` — splat ground (Saltmere): per-tile weight textures read
  bilinearly, borders warped by `tiles/noise.png` and decided by each texture's
  brightness ("relief": cobbles rise over grass, grass fills mortar), grime band
  along borders, large damp/dry patches, anti-tiling second placement. Planks
  are "rigid" (straight edges). Water is transparent there and drawn below,
  including under shoreline tiles. Tune per map in `data/maps.gd` "splat".
  Up to 8 ground types per map. The Warrens still use the old per-tile fades.

## Art pipeline (all scripts in tools/, ignored by Godot via tools/.gdignore)
Rebuild order:
1. `gen_world.py` → `data/world_saltmere.gd` (80×80 layout from shapes).
   Placements after existing ones keep earlier spawns stable.
2. `gen_tiles.py` → procedural textures/decals (water, hedges, decals, glows).
   `gen_noise.py` → `tiles/noise.png` (tileable noise for `ground.gdshader`).
3. `fetch_textures.py` → CC0 Poly Haven photo textures over the placeholders.
4. `gen_props.py` → trees, bushes, well, stalls, ship, cave mouth…
5. Blender (`pip install bpy`): `render_chars.py` (people/monsters →
   `tools/.cache/chars_raw`), `render_buildings.py` (→ `tiles/saltmere/bld_<x0>_<y0>.png`,
   re-run after moving buildings), `render_items.py` (→ `items/`).
6. `pack_sprites.py` → `sprites/` + `data/sprites.gd` (hero.zip, fox.zip and
   renders: 8 directions, used anims only, cropped, ≤2048 px wide). Sets with
   no raw renders in `tools/.cache/chars_raw` keep their committed layout, so
   re-render only the characters you changed.

Downloads cache in `tools/.cache/` (git-ignored). Credits: `tiles/CREDITS.md`.

## Hard-won gotchas
- Isometric tile is 96×64; camera pitch = asin(64/96). Character scale: the
  1.83 m mannequin = 88 px tall (matches the hero). Directions are "000"–"315",
  clockwise from screen-up.
- Blender: colours are linear — convert sRGB with `c ** 2.2`; glTF rigs import
  with quaternions (set `rotation_mode = "XYZ"` before using Euler); clear
  objects, not the factory settings, between renders or materials vanish.
- Godot canvas shaders: fragment `COLOR` already includes the texture; meshes
  without vertex colours render transparent black — always give colours.
- Shader uniforms can't be named `mat2`/`mat3`/`mat4` (GLSL types).
- `draw_polygon` calls never batch: build `ArrayMesh`es instead. Mixed small
  textures break batching: atlas them (decals/glows do).
- Poly Haven's API rejects default Python user agents; `tools/polyhaven.py`
  sends a generic one. OpenGameArt/Poly Haven hosts are allowed in the
  `mir-reborn-v2` cloud environment.
- Buildings: connected tiles of H/n (house) or L (lighthouse) form one
  building; buildings must not touch or they merge.
- Textures import VRAM-compressed by default (`[importer_defaults]` in
  project.godot); `.import` and `.uid` files are git-ignored.

## Ideas not yet done
Ground look, next steps (after the splat prototype): fray the town layout in
`gen_world.py` (ragged cobble edges into loose stones/trodden dirt, worn mud at
the well/doors/stalls, roads of varying width), contact shadows at the base of
buildings/walls/props, weeds along borders, splat for the Warrens. Check the
ground shader's cost on a real phone (CI's software renderer can't).

More merchants/stock tiers (e.g. a dungeon-gear smith; stock that rotates),
buy-back of sold items, day/night cycle (lampposts/lighthouse
lights), second dungeon, quest-givers, more monster families, real CC0
character models (Quaternius Universal Base Characters share the rig; itch.io
only — needs the owner to download), larger town buildings.
