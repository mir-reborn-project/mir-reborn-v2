---
paths:
  - "world.gd"
  - "elevation.gd"
  - "daynight.gd"
  - "data/maps.gd"
  - "data/world_saltmere.gd"
  - "data/spawns.gd"
  - "data/gyms.gd"
  - "ground.gdshader"
  - "water.gdshader"
  - "lighting.gdshader"
  - "wall.gdshader"
  - "see_through.gdshader"
  - "tools/gen_world.py"
  - "tools/gen_tiles.py"
  - "tools/gen_noise.py"
  - "tools/gen_palette.py"
  - "tools/gym_{hills,cove,blend}.py"
  - "data/gym_{hills,cove,blend}.gd"
  - "tools/tests/{big_map,hills_preview,cove_preview,perf_logic,perf_render,draw_calls,palette}.gd"
---

# The map code: sectors, the province, ground, water, light, heights

Moved word for word from CLAUDE.md on 2026-12-17, so a session loads it only when it reads
or edits one of the files above (or when its card's `Read:` line names it). Add new notes
here, not to CLAUDE.md.

## From CLAUDE.md's "Code map"

- `world.gd` (T59) — the map code, split out of `main.gd` (`extends RefCounted`; made in `_ready` as
  `world`, with `world.game = self`): `load_map`, `load_theme`/`build_decal_atlas`, `build_block`,
  `build_prop`, `build_door`, `place_buildings`/`place_structures`/`add_building` and their shadows,
  `build_water`, `build_chunks`/`build_splat`/`draw_ground_splat`, `draw_decals`, the minimap build, and
  the classes `WallBlock`, `FaceDecal`, `Chunk`, `DoorBeam`, `DoorPost`. Map state stays on main
  (`wall_nodes`, `props_by_tile`, `theme`, …) and world.gd reaches it as `game.<var>`; `main.load_map`
  is a one-line wrapper (tests call `g.load_map`; call other map functions as `g.world.<fn>`). Helpers
  the actors share (`tile_rand`, `diamond`, `make_shadow`, `ttex`, `sprite_anchor`, …) stay in main.
  The map constants `CHUNK`, `SPLAT_MAX`, `SIDE_SPAN`, … live in world.gd (`TILE_W`/`TILE_H` are in both).
  Sectors (T60, held at Gate 13): `load_map` looks the map up and calls `load_map_def(id, def, at)` (tests can
  load made-up maps). The map-wide passes (characters, ground, A*, portals, markers, lamp positions, splat, water,
  minimap) run at load and file what stands on each tile under its 16×16 sector (`sectors`); T132: a theme's props load per kind the first time a sector builds one (`theme_props`; the
  inn no longer holds the harbour's), and `release_unused` (from `update_sectors`, a frame after `free_sector` or a load)
  drops empty shadow bins and every `ttex` entry nothing else holds (a freed sector's buildings and rocks, the ground
  photos once in the ground array), which `ttex` loads again if needed; `build_sector` builds
  a sector's blocks, props, buildings and structures (by their top-left tile), doors, torches (decided map-wide by
  `plan_torch`), lamp glows, decals and glows (seeded by tile: `build_decor`), its ground and decal chunks and its
  block-shadow mesh, all kept in `built[s]["nodes"]` (and `wall_nodes`). Monsters too (T60b): spawns are filed per sector
  (`sectors[s]["spawns"]`), `build_monsters` makes them, `free_sector` takes them off `monsters` and keeps each
  one's dict on its spawn (alive or dead, its respawn time less the time away, by `world.clock`); a sector with an
  engaged monster is `held`, not freed. NPCs stay map-wide; `sync_actor_shadows` skips actors beyond `AI_SLEEP`. `update_sectors()` (from `_process`) builds
  those within `SECTOR_BUILD` (2) of the hero's, 2 a frame, and frees those beyond `SECTOR_FREE` (3); maps no
  bigger than `SMALL_MAP` (96) build every sector at load. Static shadows sit in `shadow_static`, one bin per
  texture (`bin_shadow`), so they batch with no sorting. `tools/tests/big_map.gd` (not in `run_all.sh`) times
  Saltmere against its rows tiled 4×4.

- `elevation.gd` (owner request, 2026-12-04; a test: `gym_hills`, `gym_blend`, and since T147 `gym_slope`; the Deep Runs lost theirs at T154, `dungeons.md`) — heights on the flat plane, as Ultima Online and
  Age of Empires II did it: a map with `"heights"` (two characters a tile, centimetres) gets `main.elev`; `grid_to_screen` lifts
  every position by the height under it (so actors, props, shadows and lights follow), `world.draw_ground_splat` and
  `build_water` lift each corner (the ground shaded by its slope through the vertex colour, which `ground.gdshader` already
  multiplies), `screen_to_grid` searches down-screen for the lifted ground under a tap (u is exact), `dir_name` stays flat.
  The map must keep tiles beside the sea at 0 m and every rise toward +x or +y under `CAP_M` (0.6 m) a tile: steeper, a slope
  facing away would fold over the ground behind it and break the y-sort (`tools/gym_hills.py` enforces both). Maps without
  `"heights"` are unchanged. Not done: a raised map edge shows the void past it; steep faces are the ground photos stretched.

- Spawn lists (T66): Saltmere's monsters come from `data/spawns.gd` `LISTS` (written by `gen_world.py`; `{at, r, kind, count, respawn, elite}`), filed per sector by `world.gd` at load; a listed monster has `m["area"]` and `revive_monster` re-homes it (`pick_area_tile`). Dungeons keep row-character spawns.

- Province (T65): `saltmere` is 256 wide and 280 deep (T100: `gen_world.py` adds `town.py` `SOUTH` (24) rows of sea under the old south edge, like its last row, and the town's stamp runs on into them over the town's columns: the island); the town is the 80×80 at `Maps.TOWN` (88, 176) (also `Interiors.TOWN`), every fixed Saltmere tile in `maps.gd`, `interiors.gd` and the tests is `Vector2i(x, y) + TOWN`, and `bld_<x>_<y>`/`lantern_`/`bldshadow_` names are the town's tile plus TOWN. `gen_world.py` builds the land (the `--province` picture's code) and pastes the town from `tools/town.py` (T92); `D`/`R` (the Warrens) and `F`/`E` (the Hollow Deep) are in the land's crags. Heath is soil and frost sand until the new art.
  T115, the river valley: one river rises at the valley's head (`HX`, `HY`), runs down its east end, west along the ridge's
  north foot and south through a gorge (`GX` 178) down the town's east side into the sea; the coast road crosses it on a plank
  bridge at y 227-229 (x ≥ 168, past the stamp). The valley's floor (`FLOOR`) is walled by the ridge, the map's east edge and a
  3-tile band of `^` round the rest; the river hugs its west and north edges, so the only way up is the east-bank river path
  from the bridge (the west bank ends at the gorge's foot). At the head the mill's site (`MILL`, T116), a mill race down its east
  side off a plank weir, a footbridge into its packed-earth yard (`YARD`); `MILLC` is 165 tiles (30 s) from the east gate.
  The meadows' river (`RY`) is a tributary joining at the gorge's head; pass 208, the ford and the old mouth at x 220 went.
  The run ends by walking the game's rows from every town gate to the mill and the mouths (asserting 165 ± 15 for the mill);
  `--province <png>` now runs it all, writes no data file and draws the picture from the game's rows (`valley_draft.png`).
  T104b, the wrecks: `gen_world.py` widens the coast's sand round each wreck (`BEACH_R` 24 along the shore, ~11 tiles deep at
  her, ragged), and under each hull (build_ship's plan, `under_hull`) lays sea on the seaward half and `]` (sand, in
  `"impassable_ground"`) on the landward half, so she lies in the swash and no one walks through her (`t104b_shots.gd`).

- `data/maps.gd` — map definitions: char legends for ground / blocks / props /
  buildings / npcs / spawns / portals, colour grade, decals, spans. Comments at
  the top explain every key. Maps: `saltmere` (overworld, rows from
  `data/world_saltmere.gd`), `warrens` (dungeon, inline rows).

- Minimap (T63): `main.gd` `Minimap` shows a 64-tile window round the hero on maps wider than 96 (`WINDOW_FROM`), coordinates under it; `map_view` (`full`) is the HUD's Map tab; `"minimap": "explored"` shows only tiles walked near (`track`). `world.build_minimap` bakes the image and calls `set_map`.

- Sun shadows (maps with `"sun"`, Saltmere), all in one `CanvasGroup`
  (`shadow_root`) faded as a whole so overlaps never double-darken: rendered
  shadow sprites for props, structures and buildings (`add_rendered_shadow`,
  `add_ground_shadow`); characters and hand-drawn props get their silhouette
  laid over along `Props.SUN` (`shadow_xform`, `sync_actor_shadows`); wall
  blocks cast box shadows as one mesh (`build_block_shadows`). Light comes from
  the viewer's upper left, 45° up: shadows fall right and away.

- Structures (`"structures"` in a map): connected tiles of one char are one
  multi-tile prop drawn from `prop_<kind><w>x<d>_<n>.png` in depth-sorted
  columns like a building (`place_structures`); market stalls are 3 tiles.
  Trees are life-size (6–8 m), so `gen_world.py` thins them to ≥ 4 tiles apart.

- Decals: `"decals"` share can exceed 1 (decals per tile), with optional
  clumping (`patch_noise`: thick patches, bare ground between); the atlas packs
  into rows ≤ 2048 px (`build_decal_atlas`). 3D-rendered decals have their
  shadow baked in.

- `lighting.gdshader` — one full-screen pass: darkness + point lights + colour
  grade, then (T94; off for good at Gate 13c: built from our own shots it changed the picture too little to see, its code out in PLAN's Later) one 256-colour palette: `tools/gen_palette.py <shot dir>` (median cut over our own shots) writes `tiles/palette_lut.png`, a 32³ cube as 1024×32 read with `texelFetch`; `main.gd` `preload`s it (T94b: an imported resource, never read as a file: an exported build holds no PNG; its committed `tiles/palette_lut.png.import` is lossless, `compress/mode=0`, kept by an exception in `.gitignore`; `tools/tests/palette.gd`) and `update_lights` feeds `inv.palette` (0 off, 1 on, 2 on with 4×4 Bayer dither; saved; Dev menu → Hero → Palette). Side by side: `tools/mockups/palette.png` (off, on, dither; market and Warrens). `water.gdshader` — water drift/shimmer; T96 (maps with `shore_calm`): shallows lighter and clearer over a sand bed near land, a foam line that laps in and out (strongest on the open sea, faint in the basin), read from `world.gd` `build_shore`'s shore field (per tile: tiles from the water line, how open the sea is; one RG8 texture, also read by `ground.gdshader` for a beach's wet band and swash, `"splat"` `"beach"`); `sea_past` runs the water mesh `SEA_PAST` (64) tiles on past a map edge that is sea; `"tide_line"` lays wrack and shingle (`gen_tiles.py tide`) along the wet band's top (`world.gd` `tide_line`). T104b: `"beach_edge"` (`world.gd` `beach_edge`) lays the heath's tufts, the marsh's rushes, grass and weeds on the sand where it meets grass, heath or frost grass, thinning to none `reach` (3) tiles seaward; Saltmere's leaves out the town's rect (owner, draft 2: "bracish flora"; a rendered set of shore plants can come later).

- `ground.gdshader` — all ground, every map: per-tile weight textures read
  bilinearly, borders warped by `tiles/noise.png` and decided by each texture's
  brightness ("relief": cobbles rise over grass, grass fills mortar), grime band
  along borders, contact shadow where ground meets a tile with no ground (walls,
  cliffs, hedges), large damp/dry patches, anti-tiling second placement. Planks
  are "rigid" (straight edges). Water is transparent there and drawn below,
  including under shoreline tiles. Tune per map in `data/maps.gd` "splat".
  Up to 12 ground types per map (T62: three weight textures `weights0`–`weights2`, `SPLAT_MAX` 12; `gym_grounds12` shows all twelve), all in one `Texture2DArray` (`grounds`, RGBA8
  384 px layers built in `build_splat`; per-ground numbers in `mat_info`): one
  sampler per ground broke phone browsers' WebGL limits (black ground on itch.io).

- Bakes (T151): `tools/gen_baked.gd` (`godot --headless --path . -s tools/gen_baked.gd`, then `--import`) writes, for each
  map in its `MAPS` (Saltmere), `tiles/baked/<map>_grounds.png` (the ground layers as a 4-wide grid, made by `world.gd`
  `splat_layers` from the lossless PNGs; its committed `.import`, kept by a `.gitignore` exception, imports it as a
  VRAM-compressed, mipmapped `Texture2DArray`), `<map>_walls.png` and `<theme>_decals.png` (the project's default import),
  and `data/baked.gd`, the grounds, block textures and decal paths each holds. `build_splat`, `build_wall_atlas` and
  `build_decal_atlas` load a bake only while the map still holds exactly those (and the atlas is the same size);
  otherwise they build at run time as before. A changed photo with the same names is not caught: re-run after it.
  An imported array is a `CompressedTexture2DArray`, not a `Texture2DArray` (type it `TextureLayered`), and its 384 px
  layers import at 512 (power of two): 2 MB, not 9. The atlases' heights round up to whole 4×4 blocks.
- `release_cache` (T151): `(t as Texture2D).get_reference_count()` counted the cast as a third reference, so nothing was
  ever released (the town's buildings and rocks stayed in the heath, ~17 MB); it reads `t.get_reference_count()`.
