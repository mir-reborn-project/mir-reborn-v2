---
paths:
  - "tools/gen_dungeon.py"
  - "data/dungeons.gd"
  - "landmarks.gd"
  - "crystals.gd"
  - "data/crystals.gd"
  - "tools/render_crystals.py"
  - "tools/gym_dwall.py"
  - "tiles/warrens/**"
  - "tiles/hollow/**"
  - "tools/tests/{crystals,crystal_shots,floors,floor_shots,dungeon2,t136_shots,t137_shots,t138_shots}.gd"
---

# The dungeons: generated floors, the wall kit laid, looks, landmarks, pieces

Moved word for word from CLAUDE.md on 2026-12-17, so a session loads it only when it reads
or edits one of the files above (or when its card's `Read:` line names it). Add new notes
here, not to CLAUDE.md.

## From CLAUDE.md's "What the owner wants"

- Dungeons (owner, Gate 14: "Floors arnt big enough. Walls need a proper texture ... Not enough character"):
  floors of about 150×150 with runs twice as wide and one more floor in each dungeon. The walls become rendered
  pieces like the rock kit; Weatherby found today's to be 0.9 m code-drawn boxes with a flat lid, "a low garden
  brick wall". Each floor gets its own look, clutter, landmark rooms and monsters of its own. Room in memory and
  the build comes first. PLAN's T132–T138 and T107b, after Gate 15's fixes. Gate 16 (2026-12-15): the floors' size,
  the new monsters and kiting pass; the floors "need more character": each floor its own shape, set pieces in the runs,
  two landmark rooms a floor, light and mood, then a test of a floor falling to its way down ("Moving down towards next
  doorway"; PLAN's T142–T147, Gate 16b); the elites at the mouths and `tall_cave` stay. Then the river valley, then the
  owner's four ideas (all in v0.1: PLAN's T128–T131, Gate 17). v0.1's length is still untimed (Gate 17).

## From CLAUDE.md's "Code map"

- T133: every floor is 150×150 (`tools/gen_dungeon.py`: runs 2–6 wide, ragged edges, a 50-tile gauntlet 10 wide, stairs at a room's far end); the first floors `warrens` and `hollow` are generated too (their entrance room is `ENTRANCE`, `"mouth"` kept) and each dungeon has a floor more: `warrens_3` the Cinder Galleries, `hollow_4` the Sunken Nave; `maps.gd` keeps only the boss chambers. `floors.gd` checks size and that no run is under 2 wide; `playthrough.gd` carries the hero past each floor's first room. The Surveyor's layout points (owner, 2026-12-15): `thicken` opens rock thinner than `MIN_WALL` (3: every rock tile in a 3×3 block of rock, as the wall kit's footprints are 3-4 deep) and islands under `ISLAND_MIN` (40), after the runs, the bulges and the gauntlet; the nibbles are `try_shelf` shelves 3-5 long that keep both rules; runs meet a room at its `hub` (T133's three-lobed `carve_room` went at T142: each shape cuts its own rooms); `spawn` stands monsters in `PACK`s of 2-5 round a middle with open floor round it, `PACK_GAP` apart and `WAY_CLEAR` off the way from `<` to `>`, and a `SINGLES` share alone, as many as the old per-tile chance gave; `floors.gd` `surveyor_rules` checks the walls, the islands and no crowd.

- Each floor its own shape (T142): a floor's spec names its `"shape"` and `build()` calls `shape_<it>`: `burrows` (the Upper Runs: round dens, winding runs 2-3 by `wind`, 30 short dead ends), `cavern` (the Deep Runs: wide tunnels 4-6 and one great cavern, an oval with seven lobes, its `pillars` rock islands each `ISLAND_MIN` or more, kept from the bulges by `keep`), `galleries` (the Cinder Galleries: three long halls along x by `gallery`, one along y, cross-cuts, chambers and bays by `side_rooms`), `barrow` (the Barrow Passage: one winding way in bands from the entrance, square chambers cut off it), `ossuary` (halls 2-3 in a loose 6x6 grid by `zed`, `carve_cross` rooms, niches), `crypts` (`carve_box` rooms half flooded, runs as causeways 3 wide with a `basin` of pools along their middle third; `flood_strays` puts dry floor the water cuts off under it), `nave` (the Sunken Nave: one nave along x, flooded down its middle with a dry aisle either side kept straight for T144's columns (`dry`, `square`), the crossing off-centre so its two pools differ, chapels in clusters, undercrofts). The rooms the bulges and shelves leave square are `square`; a floor's `"rag"` sets their share. `widen_gauntlet` drains water. The Nave must stay wetter than the Crypts (`dungeon2.gd`). Draft: `tools/mockups/t142_floors.png` (the Surveyor's draft-1 points on light at `>` wait for T146).
- `tools/gen_dungeon.py` (T71) → `data/dungeons.gd` `FLOORS` (`world.gd` `load_map` looks them up after `Maps` and `Gyms`) and `tools/mockups/floor_<id>.png` + `floors.png`: seeded floors from a spec per floor (rooms, runs 1-3 wide, loops, dens, dead ends, `<`/`>` path target, the last 25 tiles before `>` widened to 5, spawns thicker with distance from `<`, torches thinning, `~` pools on the Drowned Crypts), each checked (connected, path in target, nothing within 6 of `<`) and re-seeded until it passes. `warrens_2`, `hollow_2`, `hollow_3` are first drafts; T72/T73 hook them to the hand-made floors (their `u`/`v` markers) and tune the numbers. A floor's `<` has `u` beside it (landing from above), `>` has `v`.

- Dungeon wall kit (T134): `render_rocks.py` `DWALL`/`DW_SET`, `dwall_<dungeon>_<id>` (`--dwall` all 40 renders, ~15 min
  here; `--dwall-draft` a run, a corner and an end): the rock kit's cliff (`build_cliff` with `spec["dw"]`: its camera, sun,
  rays, `JOINS` and `chain`), 2.3 m (`DW_H`, 110 px), no turf: a stepped, broken top fading back `DW_TOP` to black, roots
  from the lip and rubble on it, damp, moss and mineral streaks to 0.8 m, no tufts; the scans graded per dungeon
  (`grade_stone`: the Warrens warm sandstone, the Hollow Deep green-black wet stone). Pieces: the runs (3 variants), the
  corners and ends, and the doors (`door` = t range, crown, kind; `build_door`): `opening_x`/`opening_y` (a 2-tile way
  through, its cells `'o'`, under a ring of worn voussoirs broken by its crown) and `stair_up`/`stair_down` (an arched
  door on frame tile 1 of an x run, a short flight up or down to black; a `holdout_mat` floor in front of the stair down;
  the stair's portal is the floor tile in front, (1, 1) in the frame). Both kits are in `tiles/warrens/` (the Hollow Deep
  uses the Warrens' theme until T136), anchors `warrens/rock_dwall_*`. `gym_dwall` (`tools/gym_dwall.py`) chains every
  piece of both; shots `GYM=gym_dwall SHOT_WAIT=4 hills_preview.gd` (`tools/mockups/t134_kit.png`). T135 lays them.

- The walls laid (T135): `tools/gen_dungeon.py` `lay_walls` puts a wall kit piece on every face the camera sees (rock with
  floor at +x or +y) of every floor and both chambers (`maps.gd` rows; `Dungeons.CHAMBER_ROCKS`, read by `place_rocks` by map
  id): the faces make monotone chains; corners where both legs are 2+, runs of 4 and 2 (stepped back one over a neighbour
  when one tile is left), `end_l`/`end_r` at free ends; `"<id>:<n>"` names a variant, `"a|b"` two pieces at one tile. A
  map's `"rock_trim"` keeps a piece's cells on rock only (`" "` or a block char), so fallen stone at a corner lies on the
  floor; a block def's `"void": true` builds nothing (the void stays black) but keeps its torches (`VOID_TORCH_LIFT`).
  The near (down-screen) side of a run has no piece. `floors.gd` `walls_laid` checks it.

- Each floor its own look (T136): the Hollow Deep has its own theme, `tiles/hollow/` (its wall kit moved there, anchors
  `hollow/rock_dwall_*`; `render_rocks.py` writes a dungeon piece to its dungeon's dir; `gym_dwall` still reads only
  `warrens/`). A floor's look is set in `gen_dungeon.py` (`WARRENS_LOOK` .. `NAVE_LOOK`: its ground, from
  `fetch_textures.py --t136` `FLOOR_PHOTOS`, Poly Haven photos lit and tinted at real size; ambient, `grade()`, decals) and
  written to the floor's def with the keys `world.gd` reads: `"rock_tint"` (the wall pieces' `self_modulate`),
  `"torch_light"` `[colour, radius, strength]` and `"torch_height"` (66 px up the 2.3 m pieces; `main.gd` `Torch.height`),
  `"glow_kinds"` (which `glow_<kind>` a floor draws: the Cinder Galleries' `seam`s) and `"glow_light"`, `"clutter"` (chars
  drawn as a decal on a walkable tile). Clutter (`render_props3d.py`, lit from above, `"light": "above"`; solid ones bake
  their shadow, as a dungeon has no sun): `CLUTTER_DECALS` roots, rubble, grave slab, weed, salt, bones; `SOLIDS` nest,
  fallen stone or arch, urns; `STRUCTS` the broken bier (2 tiles); `Floor.clutter` lays them per den, room, run and
  water's edge (`CLUTTER`, own rng: the floors are unchanged), solids off the way and never closing a path. The Crypts'
  pools are `tiles/hollow/water.png` (black). No webs (Weatherby) and no coffins (owner, draft 2: `coffin` is kept in
  `render_props3d.py` for a rework). Shots: `tools/tests/t136_shots.gd` (not in `run_all.sh`; `xvfb-run`, 1920×1080,
  `T136_ONLY`), each floor at its busiest clutter, `t136_<id>.png`.

- Landmark rooms (T137): `tools/gen_dungeon.py` `LANDMARKS` (floor id -> rooms: `rows`, `out` the door's way, `lore`,
  `torches`, `lights`, `fires`) stamps hand-made rooms as side branches (`place_landmarks`, after the gauntlet, in rock
  `MIN_WALL` clear, its door's run to the floor `LM_CLEAR` from both stairs; `lock`/`lock_near` keep the later passes off it;
  rows may turn over the diagonal); `+` the door, `!` an elite (the floor's first kind: `"elite_tiles"`, filed by `world.gd` as
  a guard), `C` a chest (prop `coffer`, `render_props3d.py`), `=` heaps under bones pieces (`lm_faces` to `lay_walls`); the floor's
  `"landmarks"` (id, name, lore, rect, chests, roll) and `"torch_at"` (`plan_torch` always lights those). `landmarks.gd`
  (`main.landmarks`, ticked in `_process`): the banner shows name and lore on walking in, a chest opens beside the hero, a roll
  from `data/items.gd` `CHESTS` (refills after `floor_respawn`, not saved). `floors.gd` `landmarks_placed`; shots
  `tools/tests/t137_shots.gd` (not in `run_all.sh`; `xvfb-run`, 1920×1080).

- The dungeons' pieces (T107, T107b, draft 3 in the game; T107c sets them in): `render_rocks.py` `tall_cave` (a tall land face
  with a ragged arch over frame tile 4 running `CAVE_DEEP` back into the hill, its rim broken rock) at both mouths in
  Saltmere (`gen_world.py` `MOUTHS`); `render_props3d.py` the Warrens' decals `bones` (a small rendered heap, `bone_heap`:
  `bone_between`, `skull`, ribs, vertebrae), `ash`, `crack` and the prop `bonepile` (a heap ~1.3 m round, solid);
  `gen_dungeon.py` `bone_piles` stands `WALL_PILES` heaps (`%`, the floors' `"props"`) against room walls, its own rng after
  the checks; `fetch_textures.py` `crag_faces` (`rock_side`/`rock_top`, the crag blocks' faces).

- T107c (draft 1, 8 samples; T107d renders the set): `tall_cave`'s ends are joined, and `gen_world.py` `MOUTHS` sets it in a
  hill: chained with the tall land set (`tall_end_l` .. `tall_end_r`, turning north at its east end), the top behind it
  `'`/`}` (Saltmere's `"impassable_ground"`), crags past its ends, the mill road round its east face. The dungeons' wall kit
  has `bones_x2`/`bones_y2` (`render_rocks.py` `bone_wall`: a run with a heap of `bone_heap`'s bones in the same render);
  `gen_dungeon.py` `bone_ends` puts one on every up-screen dead end's end face (`lay_walls` `ends`), `=` under the heap.

- T107d (six drafts; the full set at 32 samples, `tools/mockups/t107d_draft*.png`): the bones pieces of both dungeons
  (`dwall_warrens_bones_*`, `dwall_hollow_bones_*`, so the Hollow Deep's floors get heaps too). `bone_wall`'s heap is a
  height field blurred ~12 cm before it is a mesh (no creases or teeth), with big lumps and knobs, one side slumped, a
  collapsed notch, a wandering foot and sides, and bones spilled past its foot; `bone_heap(big=True)` lays fewer, larger
  bones (femurs, shins and upper arms at the top of their real size), full-size skulls on top, `ribcage`s, and three tones.
  A bones piece's crown is broken in `terrace` steps across its run of 2. `tall_cave` (HELD for the gate: the owner's
  third send-back) has its lip broken in broad ledges, tilted beds, a shoulder and scree left of the mouth, a small stone
  at each jamb, and columns of 1.2 cm (`sample_path` step) round the arch. Gotcha: never push a face's sheet forward over
  `rock_layout`'s scans; it buries them and leaves only their crests as shards (draft 3's "low poly glitchy look").
  `floors.gd`: every `=` tile solid, within 2 of a bones piece.

- Set pieces in the Warrens' runs (T143): `render_rocks.py` `SETS`/`EDGES` and `CLIFFS["timber_*"/"beam_*"]`, all
  `dwall_warrens_<id>` (`--t143` the set and the four doors, `--t143-draft` a few; `RENDER_GREY=1` the target's grey shapes,
  vertex shading kept; `RENDER_ONE=1` one variant of a lip): `roots_x3`/`_y3` (a curtain of ~115 roots across a run 3 wide,
  cells `'o'`: walked through), `timber_x4`/`_y4` (a run of 4 shored: leaning posts, a sagging cap, laggings; `shoring`),
  `beam_x4`/`_y4` (one post snapped, the cap come down ~3 m across the run), `bridge_x4` (two logs, planks `'p'`, a rope on
  posts; frame (0, 0) the west lip, the gap x 1-3, rows 0-1); and decals written by `render_piece`, anchored at their tile:
  `lip_x`/`lip_y` (4 each: the floor's near edge bitten ragged, a broken face fading to black, rubble) and `drop_x`/`drop_y`
  (3 each: a chasm's near face, 2.6 m) — decals because they lie below the floor (a piece sorted with the actors covers a
  hero on the bridge). `world.gd` `build_decor`: a map with `"lips"` lays a lip on every floor tile with void at +x or +y,
  a drop where that void is `" "` (a chasm: no block, no torch). `gen_dungeon.py` `SET_PIECES` (own rngs, the floors
  unchanged): `chasms` (before the walls: 3 tiles across a hall's straight stretch, the deck `BRIDGE` written `" "`, a torch
  at each landing, no run left under 2 wide), `set_pieces` (after them: roots where a run's cross-section is 3, timber and
  beams in place of a run of 4 with floor in front, their solid cells on the floor `SET_SOLID` `_`). The Warrens' doors are
  graded `DOOR_GREY` toward grey (T134's note). `floors.gd` `set_pieces_placed`; shots `tools/tests/t143_shots.gd` (not in
  `run_all.sh`). `gym_dwall.py` reads each dungeon's anchors from its own dir.

- Set pieces in the Hollow Deep (T144): `render_rocks.py` `SETS` `lintel_x3`/`_y3` (jambs and a carved lintel with
  cup-and-ring marks over a run 3 wide, cells `'o'`; `gen_dungeon.py` puts a torch beside it), `column` (2 variants: whole,
  fading to black from 2.4 m, and broken), `colfall_x4` (drums down in the water), `pews_y3` (three drowned pews, listing);
  `CLIFFS` `slabs_x4`/`_y4` (`stood_slabs`: grave slabs stood `SLAB_OUT` 0.78 m out from a run, one snapped) and
  `niche_x4`/`_y4` (`niche_wall`/`niche_bones`: `NICHE`'s four tiers of niches, ossuary bones laid ends out); a `dress`
  piece gets no `drape`; `--t144`/`--t144-draft`. `render_props3d.py` `coffin` reworked (boards, a broken coped lid slid
  askew, bones inside; `coffin2x1`/`coffin1x2`, the Crypts' structure `K`, `coffins()`) and `salt_decal` (crust plates).
  `gen_dungeon.py`: slabs and niches replace a run of 4 (`SET_DEEP`), never within 3 of a `corner_out` (its rock is drawn
  over them); `nave_pieces` stands columns on the aisles' water edge; every generated floor has `"lips"`.
  Gotcha (T144): pieces that overlap took turns in front column by column, 2-px slivers of one over the other that read
  as "bars" and "poles"; `world.gd` `add_building(grid)` lays a generated floor's wall pieces on one 16-px screen grid,
  and `place_rocks` keeps a piece's `_` cells as its own (it sorts by its dressing's front). Shots `t144_shots.gd`.

- More landmark rooms (T145): two or more on every floor (fourteen; `floors.gd` checks each floor and that an opened chest
  shows open). `LANDMARKS` rooms may carry `pieces` (set pieces at their frames: `column` on a `_` tile, `pews_y3` on the
  room's water), `door_piece` (`roots` or `lintel` over the 3-wide door; a lintel gets a torch) and `dress` {kind: n}
  (timber, beam, slabs, niche in place of runs of 4 on its back walls, SET_DEEP of its floor in front), laid by
  `landmark_pieces` after `set_pieces` (a dressing with no run of 4 prints `SHORT`, the floor unchanged); `turn: False` keeps
  a room as drawn (pews have no x piece). One-offs (`render_props3d.py`, lit from above): `LM_PROPS` `T` digtools, `M`
  smelter, `B` bell (props, solid) and `A` the altar (`altar2x1`/`altar1x2`, a structure); `coffer_open` (T137's coffer,
  its lid thrown back) is swapped in by `landmarks.gd` `show_chest` while a chest is open. `RENDER_GREY=1` renders the
  props as grey shapes for a target panel. Shots: `t137_shots.gd` with `NO_BANNER=1`, `LM_ONLY=<ids>`; the sheet
  `tools/mockups/t145_final.png`.

- Light and mood (T146): `render_props3d.py` `sconce` (owner, the target: "Bigger": a forged bracket at 2x, grey iron
  edge-lit by its own flame's point light; `prop_sconce_0` on a face looking down-left, `_1` down-right; HELD "Render with
  fixes"); `main.gd` `Torch` draws it at its anchor on the face and the flame from `fx/fx_torch.png`'s steady frames
  (`flame_pos`; maps with no sconce keep the old code-drawn bracket). A floor's look (`gen_dungeon.py` `*_LOOK`) writes
  `"torch_pool"` (a warm pool past full light round each flame: `lighting.gdshader` reads `colors[i].a`, 0.46 of the
  light's radius, unsquashed), `"stair_light"` [colour, radius, strength, pool] on each `<`/`>` (up-screen of its tile),
  `"glow_power"` (the Cinder Galleries' seams), and on the wet floors `"shimmer"` [colour, strength] (water tiles' moving
  lights, filed with the glows as `shim`), `"air"` (the mist's colour) and `"ambience": "cave_wet"` (no random drips:
  `air.gd`'s drips play the drip sound where they land). `air.gd`: motes at every torch, drips (a drop, a ring) and mist
  puffs on a few water tiles a sector (`world.gd` `build_decor`, by `tile_rand`). Each Hollow floor stays darker than the
  one above by its ambient's value (`dungeon2.gd`). Shots `tools/tests/t146_shots.gd` (`T146_ONLY`; the way down and the
  most-torched run, by the water on wet floors); sheets `tools/mockups/t146_draft*.png`, `t146_final.png`.

- **Flattened at Gate 16b (T154):** the owner's answer was "v0.2, flatten Deep Runs": `warrens_2` has no `"fall"`, so no generated floor has `"heights"` and its walls are laid in runs of 4 again. The system below waits in `gym_slope` (Dev menu → Go) for v0.2; `floors.gd` checks that no generated floor has heights.
- A floor that falls to its way down (T147, a test since T154): a floor's spec with `"fall"` (metres; only the Deep Runs,
  5.0) gets `"heights"` (`elevation.gd`): `gen_dungeon.py` `floor_heights` (after `chasms`, before `lay_walls`) levels each tile
  by walking (`dd / (du + dd)`: 1 at `<`, 0 at `>`), sets every room, den and landmark room flat at its tiles' mean, relaxes the
  runs between them into ramps (`RELAX`: red-black over-relaxation, numpy), gives the rock its nearest floor's height held to
  `CAP_M`, and reports folds and the steepest step (the Deep Runs: 0 folds, 0.08 m a tile; the way falls 5 m over 263 steps);
  `lay_walls(..., hgt)` lays runs of 2 where a run of 4's floor in front changes by more than `RAMP_STEP` (0.1 m); `world.gd`
  `place_rocks` stands each piece at the height of the floor in front of its middle tile (`front_lift`, `add_building(lift)`).
  The floor's rows are unchanged. `gym_slope` (`data/gyms.gd`; rows, heights and pieces `Dungeons.SLOPE_*` from `gen_dungeon.py`
  `gym_slope`): a ramp 4 wide falling 2 m between two rooms. `floors.gd` `sloped_floors`; shots `tools/tests/t147_shots.gd`
  (`T147_ONLY`), sheet `tools/mockups/t147_slope.png`. What reads: the walls stepping down the ramps, torches and lips on them;
  what doesn't: the fall itself (5 m over the way is ~2 px a tile on screen).
- The walls are one picture (T201): `tools/pack_dwalls.py` lays every `rock_dwall_<theme>_*.png` in `tiles/<theme>/dwalls.png` (`data/dwalls.gd` says where) and `add_building` (`grid`) cuts its columns from it. **Run it after any
  change to those pieces, then import** (`floors.gd` fails otherwise; a piece whose size changed draws from its own picture meanwhile). With a picture each, the columns, sorted by depth, broke every batch: the Warrens 310 draw
  calls, now 123. It also draws them truer: Godot pads a compressed picture to a multiple of 4 px and stretches it by the old size, up to 3 px at its far side (59 of the 63 pieces); in the sheet nothing is stretched.
- **The light is crystal, not torches** (owner, 2026-12-31: "some kind of self glowing crystal", the drop-offs lit "from underneath", more of it in "the boss rooms and gauntlet areas"; "Yes, Warrens warm": amber to ember-red
  there, sea-green to deep blue in the Hollow Deep). `crystals.gd` (`game.crystals`) + `data/crystals.gd` (a floor's three colours; **a map not listed keeps its torches**) + `tools/render_crystals.py` (`tiles/<theme>/crystals.png`,
  `data/crystal_cells.gd`; ~25 s here, then import). `plan_torch` still says where: `chance()` and `gap()` thicken it within `GAUNTLET` steps of the way down and in a boss chamber, `faces()` keeps it off a wall's ends.
  So `torch_light`, `torch_pool`, `torch_height` and the sconce do nothing on those maps; `torch_chance`, `torch_at` and `stair_light` still do.
- Under a near edge (every `lip_*` and `drop_*`): the same broken rock (`render_rocks.build_edge`, the same seed) lit from below, added over the lighting pass in one mesh a sector, so it takes none of the pass's 24
  lights. `under()` works the light out along the edge (`walk()`), not by the tile, or each tile's ends show as upright cuts; `seen()` drops it where the next wall's crown stands in front. Clumps: `hangs()`, `clump()`.
- What the reviewers sent back once (2026-12-31): many thin prisms read as leaves or flames (now 3-5 thick ones, one the greatest); evenly spaced ones under an edge read as runway lamps; a soft-edged root reads as smoke, a
  broken edge as rock. A wall's crystal is drawn in 32 px strips sorted on the wall's line, or the wall's own columns cut it off. At most 20 crystals' lights a screen (`tools/tests/crystals.gd`): near ones share one (`lights()`).
- Seams, the way out, the chambers' light (T191): the wall kit wears T173's joints (`rock_kit.md`) and the whole scans, its lip chipped in slopes (a step left
  a tower at every join). New pieces: `nook_out` (three looks; an outer corner whose legs are too short for `corner_out`, 483 of them) and `stair_day`, a first
  floor's way out: `gen_dungeon.py` `way_out` puts `<` at the foot of the arrival room's up-screen wall, `"way_light"` (a look's `"day"`) lights it, the portal's `"day"` says so.
  Its light is a card at the stair's head that shines one way (`day_mat`): an even one lit the vault, not the steps.
  Which piece lies in front where two meet: `"laps"` (an odd tile two pieces share: the one whose stones cross the join) and, in an inner corner, the right-hand
  face always (`world.gd` `sort_spill`): both own that join, and each covering the other in turn drew a strip with two upright edges.
  `"bays"` (a floor's spec) breaks ruled edges, its own rng, the routes unchanged; a number is the length to break, on the near edges too, where the floor ends on the black.
  Left: about 980 wall ends cut plumb against the black where the rock turns away. Fading their last columns failed twice: what lies past an end is often more rock or lit floor.
  Shots: `tools/tests/t191_shots.gd`; before and after `tools/mockups/t191_seams.jpg`.
