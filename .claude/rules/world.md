---
paths:
  - "world.gd"
  - "elevation.gd"
  - "daynight.gd"
  - "data/maps.gd"
  - "data/world_saltmere.gd"
  - "data/spawns.gd"
  - "data/routes.gd"
  - "trade_road.gd"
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
  - "tools/geo_check.py"
  - "tools/province_base.py"
  - "tools/scarps.py"
  - "tools/coast.py"
  - "tools/riverflow.py"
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
  `build_water`, `build_chunks`/`build_splat`/`ground_row`, `draw_decals`, the minimap build, and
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
  those within `SECTOR_BUILD` (2) of the hero's and frees those beyond `SECTOR_FREE` (3), one a frame. **A sector goes up in small steps**
  (2026-12-26: whole ones, up to nine at a border, froze the owner's phone): `build_sector` and `build_strip` return them (a rock, a prop, a row
  of decals or of ground), `update_sectors` runs `WORK_US` of them a frame, all at once for the hero's own sector and those beside it or when `now`.
  So anything new built with a sector is a step of its own, a few ms at most here, and a chunk only draws what its steps made (`ground_row`,
  `ground_mesh`, `light_decals`); `sectors.gd` holds it. A packed array kept in a dictionary is filled without `as` (it hands over a copy). Maps no
  bigger than `SMALL_MAP` (96) build every sector at load. Static shadows sit in `shadow_static`, one bin per
  texture (`bin_shadow`), so they batch with no sorting. `tools/tests/big_map.gd` (not in `run_all.sh`) times
  Saltmere against its rows tiled 4×4.

- `elevation.gd` (owner request, 2026-12-04; a test: `gym_hills`, `gym_blend`, and since T147 `gym_slope`; the Deep Runs lost theirs at T154, `dungeons.md`) — heights on the flat plane, as Ultima Online and
  Age of Empires II did it: a map with `"heights"` (two characters a tile, centimetres) gets `main.elev`; `grid_to_screen` lifts
  every position by the height under it (so actors, props, shadows and lights follow), `world.ground_row` and
  `build_water` lift each corner (the ground shaded by its slope through the vertex colour, which `ground.gdshader` already
  multiplies), `screen_to_grid` searches down-screen for the lifted ground under a tap (u is exact), `dir_name` stays flat.
  The map must keep tiles beside the sea at 0 m and every rise toward +x or +y under `CAP_M` (0.6 m) a tile: steeper, a slope
  facing away would fold over the ground behind it and break the y-sort (`tools/gym_hills.py` enforces both). Maps without
  `"heights"` are unchanged.
  T161: a raised tile's near edge (+x, +y) at the map's edge or a block gets a skirt (`world.gd` `skirt`, in the chunk's mesh)
  down to 0 m past the edge, to where the block is drawn inside (`piece_lift`; to the block tile's own height it left a black
  gap over the block, 2026-12-22; to 0 m it would hang over the ground past the block); the
  vertex colour's alpha tells `ground.gdshader` a skirt (1: `face_layer`'s photo, `rock_side`, upright, `elevation.gd`
  `face_shade`) or how steep (0-0.5, `steep`: from `STEEP_LO` 0.7 to `STEEP_HI` 1.3 m a tile the photo turns to one laid flat
  on the screen, its rows wandering by two slow sine waves: laid by the land's height it zig-zagged with each tile's step, and
  noise made teeth, owner: "soften"); flat maps' ground
  has alpha 0. The shade's `FLOOR` is 0.62 (0.3 left dark patches; a slope's `BANK`, T176). Blocks, buildings and structures stand at `piece_lift`
  (the rocks' `front_lift`, T147); `check_pads` warns at load listing every piece whose footprint and a tile round it are
  not flat (`PAD_TOL` 5 cm); `gym_hills.py` `level` pads each tree and bush (`gym_blend.py` too, and its hamlet: the shed,
  a barrow, rock blocks). The huge soft dark tree-shaped patches on both gyms are the trees' sun shadows (T176).

- A `"buildings"` tile is solid whether or not it is in `"blocks"` (T171); adding block rows instead would change the baked wall atlas.

- Spawn lists (T66): Saltmere's monsters come from `data/spawns.gd` `LISTS` (written by `gen_world.py`; `{at, r, kind, count, respawn, elite}`), filed per sector by `world.gd` at load, after `place_rocks` (T171: none inside a cliff); a listed monster has `m["area"]` and `revive_monster` re-homes it (`pick_area_tile`). Dungeons keep row-character spawns.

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

- T166, the land first (owner, 2026-12-21): `gen_world.py` builds Saltmere on `province_base.build(town)` (the town's rows
  passed in, stamped first): its G is the ground, its crags `^` blocks on scree, its O the scatter (barrows and shrines made
  2x2, gorse `b`), its `SITES` the mouths, the mill (`MILL_R`/`MILL_HY` are T115's `HX`/`HY`: the burn three wide past the
  weir, a pool under it), the landmarks (moved to the nearest dry tile off a road) and `ROADS` (a road through a face cuts
  it). Its H, then a flat pad under every piece (the mouths' hills and the mill, yard, race and weir one pad each; props
  whose rings touch share one, each held within `CAP_M` a tile of the pads already beside it; no tree, stump or bush on
  land climbing toward the camera near the cap; scatter that still can't stand flat goes), no fold, the crag blocks at
  the floor in front, written as `World.HEIGHTS` (`maps.gd` `"heights"`). The sea for heights is the base's (T108's flood
  includes every river). `check_pads` lists only the crag blocks (a face is uneven by nature). Walks from the nearest gate:
  the Warrens 112, the mill 142 (asserted 141 ± 15), the Hollow Deep 176, the pass 194. Shots: `tools/tests/t166_shots.gd`.

- T172, fewer, taller steps (owner, Gate 17): `province_base.py`'s relief is `S` (the benches: `STEPS`, hand-written foot lines
  at 2.66, 5.32 or, in two tiers, 10.64 m) plus `B` (one gentle base under them all, 0.1 m a tile at most), so a step is its own height
  all along. A foot line only steps north as it goes east (south and east faces are all the camera and `CAP_M` allow); a
  bench's west and north sides come down as slopes, and a face starts out of one at its full height (`nose`). No tier echoes the next
  (the Surveyor): ledges 5 to 30 tiles deep, `SPURS` coming forward of the line. `RAMPS` take the roads up in a step's corner, the bench on the inner side coming down to the road as a bank; the shoulder beside a ramp drops to
  the foot's ground once under 1.6 m, or its last block hangs in the air (`front_lift` takes the first floor in front). `FLATS` keep the
  mouths' and the mill's pads level, the step's wall standing behind the hill's kit. `^` still marks a face's top tile until T174.
  The water: a bed is the bench less `cut`, so a fall drops exactly the step's height; each fall digs a pool; `build()["falls"]` lists
  the ten (T192 lays pieces there). An unbroken river can't be walked over: a new reach needs a road across it (the wreckers' path, the
  heath path and the herders' ford are there for that). `gen_world.py` prints `shut in` (about 3,300 tiles, the crags' tops and ledges)
  and asserts no spawn list lies there. A walk may move 15 tiles at most: now 115, 147, 176, 194.

- The land past the edge (T175, `tools/past.py`, called by `gen_world.py`; `World.PAST`, the map's `"past"`): 24 tiles past the west, north and
  east edges (the south is `sea_past`): grounds and heights, the faces that cross the edge run on (`crosses`: a piece with none of its line where
  he can come is drawn there, not with the map's rock), crags, trees, gorse and rocks at fractional positions, dark over the last 12 (`past_fade`
  and both shaders). `world.gd` `lay_past`, `build_strip`: strips built with the sectors (a sector of -1, or one past the last), drawn just under and
  just over `actors`; nothing in it is solid or in a table. The edge's own tiles (`"stop"`) stop him, all but the pass's road; `inside(t)` is a tap's
  nearest tile. Its pictures and shadows are one sheet (`tiles/baked/saltmere_past.png`, `gen_baked.gd`: a strip is a draw call or two, 70-120
  without it): re-run `gen_baked.gd` after a new sprite there or a re-rendered tree, bush or rock, and keep only what you meant to change (it re-encodes the others).
- T174, rock along the steps (STOPPED before its draft passed: `plan/cards/T174.md` says what is open): `tools/scarps.py` `install`, called by
  `gen_world.py` before `t164_relay`, traces T172's steps, lays each as a chain of `tall_` pieces (`lay`, `vary`; split at the rivers' falls, each
  side ending with a join), levels the bench and the foot to the piece's own height (`level`, exact within `STRIP` 3.6 tiles), then `dress`
  and `outcrops`. The pieces stand on real drops: `World.ROCK_FEET` (maps.gd `"rock_feet"`) holds each one's foot in cm, -1 for a piece on a flat
  pad (the mouths, the weir, the coast's tors and stacks). Two neighbouring tiles more than `Elevation.CLIFF` (1.6 m) apart are two levels: the ground is cut there,
  not folded (`cut_corner`, `scarp_near`, `skirt_cut`), and the upper tile is solid from `FACE_DROP` 2.2 m (`scarp_lips`, dark on the minimap; at 1.6 m it shut the trade road
  at (137, 26)). All four tiles round
  a parting corner must be cut, or it shows as a black crack (`close_cuts`). A piece's bench cells stay in its `tiles` for sorting, or the hero at the foot is half hidden.

- T163b, the coast: `tools/coast.py`, called by `gen_world.py`, holds the sea cliffs by hand (`CHAINS`: `"!id"` is drawn by `past.py`, `"<id"` is the low
  set in a tall chain; `ONE` the tors, stacks and stones; `PATH` the way down to the West Burn's cove). The cliffs are real drops with their foot at
  the sea (`ROCK_FEET` 0): `rise` lifts the land to stand over them (`CLIMB` 0.5 m a tile toward the camera, never falling faster than `FALL` 0.8 but
  over a face) and lets each free end come down to the shore; T163 had flattened that land to 0-0.5 m, which is why they read as a screen before a
  lawn. A chain's left end must be the low set beside a beach (`CAP_M`). `beach`, `lone`, `shingle` finish the coves, `bank` heaps sand on a wreck
  (1.25 m: over 1.3 a tile `geo_check` calls it a step). `python3 tools/gen_world.py --coast` prints the heights.
  A ship sorts by her columns: her map's `"hull"` (`World.HULL`, her tiles from her mark) sends `build_prop` to `build_hull`. `riverflow.make` takes
  the sea's tiles, so no cove is drawn as a river. `build_water`'s sheets past the edge lie at 0 m (they were lifted by the edge's land: black sea).
  A sea cliff sorts by its foot at 0 m (`sea_foot`, `tiles_front`), not by its bench as an inland scarp does: with a top that falls, neighbours cut each other plumb.
  A tall face needs land that has climbed to it: start with the low set and step up (`geo_check` `steps` counts the lips that fall short).

- T205, the chapel's cove: `coast.py`'s `COVE` (x -> its last dry row) is the sand `gen_world.py` lays in front of the pushed-back cliff at x 71-85; a chain's `dry` flag says how many faces have sand, not sea, at their
  foot. The cave there (`tall_cave`) is a mouth only, with nothing behind it.
- T190, waymarks: `tools/waymarks.py` holds by hand what a walker heads for on the empty ground (tracks, the ruined fold, a barrow, hedges, oaks, the pass's rocks), laid last of all in
  `gen_world.py` so no spawn or river rock re-rolls; it refuses a piece on a track, on water or on a slope. A dirt track over heath needs 2.4 tiles or more: at 1.6-2 the loose border eats it. The
  kit has no low field wall: a pen reads as one by hurdles (`p`, `t`) in line with its stones. A tree's picture comes from its tile (`tile_rand`), so an oak is chosen by where it stands. A
  `hedge_end_s` ends in a round of turf with a hard rim: stand a bush at its foot.
- T176, light and high ground. A mesh keeps vertex colours as bytes cut at 1.0, so until T176 no slope was ever brighter than flat ground:
  on a map with heights the ground's vertex colour is now data (`elevation.gd` `packed`): r the light / `BYTE_K` 1.7, g the height of this side
  of a cut / `TOP_M` 40.8 m, a the face's side; `ground.gdshader` unpacks it when `heights_on` (flat maps: the old path, pixel for pixel).
  Slopes: gain toward the sun x `LIT`, never under `BANK` 0.72 (an upright face: `FLOOR`), its edge broken by noise (at 0.62 a 2.6 m
  bank was a stain with a hard edge); `slope` reads three tiles of g's own level only, the same beside a cut as past it (two ways of
  reading left a ruled line). `cast` lays a hill's long shadow where the land falls from the sun faster than `SUN_FALL`.
  The heights as a picture (`picture`, R8 a tile, the band past the edge too: 304x304, 92 KB; the shader's 8th sampler) find a step
  beside a spot: a dark foot to its north or west (three reaches, both ways in a turn), a pale worn lip; neither on a stretched face (`side`),
  and only where the vertex colour's b says a step is near (`find_steps`, cells of 4 tiles).
  A map's `"high"` (`maps.gd` says each key): green to straw to grey, drained up to a third, the darks lifted, broken dun patches, `bare`
  stones showing (`ground.gdshader`; its `up` and `world.gd` `high` are one curve: change both); decals thinner and clumped, no two of a size,
  `low` kinds giving way to `instead`, pictures `stain`ed (never up in red: brown tips went orange); trees fewer (`blown_down`, at load, so
  the tile is walkable), lower, leaning.
  The dark patches (T161's line) were the trees' own sun shadows, Saltmere's too: a soft crown up to 7 tiles from the trunk, laid flat at the
  tree's height. `shadow_climb` lays each on the plane that fits the land under it best (T188; one transform a sprite, so they still batch); the disc round every tree was two faults (T187, below).
  Shots: `tools/tests/t176_shots.gd` (before and after from the same places, day and night).

- T192, falls and the running rivers: `scarps.py` lays a fall or rapids (`FALLS`) in the chain at each of the ten, so both banks join; `rivers()` levels
  each reach to its lip and its pool (each side of a lip reads only its own side, or the whole river is lifted a step); `gen_world.py` asserts a piece at
  every fall. The water mesh is cut at a fall as the ground is (`build_water`, `cut_corner`): none hangs on the drop.
  Pools match the flow (owner; the Geographer's sizes): `POOL` in `province_base.py`, tiles past the fall's own columns row by row, by the river's width at
  the lip, then by a free drop or rapids. No river is narrower below its fall than above it.
  `tools/riverflow.py` writes `tiles/saltmere/riverflow.png` (a pixel a tile; the map's `"river_flow"`; lossless `.import`): R how white it runs, G how far
  the banks wander off the tiles (none at a lip, a foot, a bridge, the mill, the town's quays), B which way it runs. `water.gdshader` draws rivers from it
  (a dark middle over stones, strands along the current, froth torn by noise); `ground.gdshader` reads G. The wander is one slow noise: turning up the
  shore's fine one broke the banks into islands. A new bridge over a river is found by its `+` tiles.
  Rocks: riffles, stones in the water and rocks on the banks thinning over five tiles (owner: "if there are rocks in the river there should also be
  some rocks in the surrounding area"), none in front of a fall. The valley road by the Salt's fall (135-139, 26-33) is graded by hand there.

- T177, rivers with banks: the shore field is RGBA8: B how fresh the water is and the land beside it (`find_fresh`: all water but what reaches the
  map's edge without going up a river of `"river_flow"`; up over four tiles at a mouth), A how still (the map's `"still"`: 1 the tarn, 0.5 the marsh).
  `water.gdshader`: foam and sand shallows where B is 0 only; fresh water brown over its bed, dark under a bank (its shadow falls from +y).
  `ground.gdshader`, last, after the high ground's colours: a bank of `mud`'s photo up to half a tile (narrow where it faces away from the camera), a
  shadow, a worn lip held under 0.36 bright (paler, it was the torn rim again), damp turf; the marsh slick mud and no lip; none on planks. The grade
  crushes darks: water under ~0.09 is black on screen. `"bank_edge"` (`world.gd` `bank_edge`): rushes on the inside of a bend (`bend`), stones on the
  outside and by white water, both round the springs, none by a path or a bridge; laid by `shore_wander`, the shaders' own wander, or they stand off the
  drawn line. Decals are laid on walkable tiles only (never on `~`). The tide line's wrack had lain ~1,400 px up-screen since the heights: a small grid
  offset must be `grid_to_screen(t + off) - grid_to_screen(t)`, never `grid_to_screen(off)` (that lifts it by tile (0, 0)'s height).

- The trade road (T129a, `trade_road.gd`, a map's `"trade_road": true`): `gen_world.py` clears the rockfall to a 3-tile gap
  (`PASS_GAP`) and writes `data/routes.gd`, turning points only: `TRADE` (the warehouse's step to the pass, 281 tiles since T179),
  `PATROL` (the guard yard's gate, T129b, to the gibbet's crossroads) and `POSTS` (inside that gate). T183: pairs (`PAIRS`:
  two pedlars, pedlar and carrier, carrier alone) every 50 s, out and in by turns; none sets out from `DUSK` to `DAWN`
  (`leaves` works the hour back from `daynight.time`; one due in the night's last `NIGHT_WAIT` 80 s goes at dawn). Meeting
  pairs stop `MEET_STOP` 2 s, then walk past each other (`open`: going round, they circled for ever), each drawn `SIDE` to its
  own side (`road.side`, added to the nudge in `update_npcs`). The patrol every 180 s (no longer kept clear of pairs at the
  gate: at 50 s it can't be), killing within `REACH` 3 of the road. All by a timetable on `world.clock`, so
  a reload puts everyone where they would have got to (less their stops); `tick` (after `update_npcs`' loop) walks them, undrawn and through
  anything beyond `AI_SLEEP`; `dress` picks the set. A trader more than `STRAY` 3 tiles ahead of his pair's other waits for him
  (`ahead`). Looks (T184): `pedlar` and `carrier` have packs and straps; a third man, `carrier_load` (`LOADED`: no hat, a second dye, a
  bigger load), is the second of two pedlars and the carrier alone; the sentry's `Run` is the library's `Walk_Formal_Loop`.
  His iron hat (`gear_helmet`) is the owner's pick of four heads; Captain Hesketh wears it too.
  Shots: `tools/tests/t129a_shots.gd`, `t184_shots.gd`.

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
  **A line that looks like a cut shadow may be none** (T188 traced 18, `plan/seam_sweep.md` 11): shoot the shadow layer alone first. The meadows' were
  slope light turning along the grid (`elevation.gd` `stray` wanders it now), the squares on the sea `shore_steep`'s rectangles of deep water
  (`STEEP_FADE`), one a shadow cut at its picture's rim (`render_props3d.py` `fade_rim`, called by `render_rocks.py`).

- **Soft shadows need a see-through window** (T187, `main.gd` `_ready`, `transparent_bg`): a CanvasGroup goes through a copy of the window's
  buffer, and the Compatibility renderer gives an opaque window 2 bits of alpha: every shadow since the first came out in four flat steps with
  hard edges ("a contour map"; the disc round each tree). See-through it has 8, in the same memory; `behind` is the dark rectangle it is cleared to.

- Litter and looks (T187): a map's `"litter"` (`near_tree`) keeps branches and sticks within `reach` tiles of a tree and gives every decal its own
  size; the shares in `"decals"` are low and clumped, so the ground shows. `"looks"` (`World.LOOKS`, `gen_world.py` `looks`) names which picture a
  barrow or a stone ring gets, never its near neighbour's. The posts (`!`) stand two or three by a barrow, set last of all in `gen_world.py`:
  a prop taken out any earlier re-rolls the rivers' rocks and re-levels the land round it.
  The heath's ground is so even that evenly spread litter read as stamped dots (Weatherby, twice): a fourth value in `"decals"` lays it in drifts
  that many tiles across, each mostly one plant (never fallen branches: round a tree they looked like bones); `"litter"`'s `"drift"` gives the knots
  inside one, the plants' sizes (0.45 to 1.25), how far they stray from their tile's middle, and the pale grass's stain.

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

- The ground's short way (owner, 2027-01-02, "more efficient without losing quality"): the ground is 60-75% of a frame's GPU time in Saltmere, and most of it was
  spent weighing up to 12 grounds where there is one. `world.gd` `splat_codes` notes each tile (G of the `heights` texture, which every map has now; R is the heights):
  one ground in it and its next tiles, or nothing else as far as a border can wander. `ground.gdshader` then takes that photo alone (`only`, `mat_alone`) and skips
  what would change nothing; the long way stays where grounds meet. Anything added to the long way that also shows on one ground alone goes after the two join, and
  `ground_same.gd` draws both ways and compares. A spot with one ground is `textureGrad`, its slopes taken before any branch. No ninth sampler: the code sits in
  `heights` because Godot's own start at the ninth unit on a phone with sixteen. Worth what a map wanders: `reach` comes from `warp` + `warp_large` + `warp_mid`.

- `ground.gdshader` — all ground, every map: per-tile weight textures read
  bilinearly, borders warped by `tiles/noise.png` and decided by each texture's
  brightness ("relief": cobbles rise over grass, grass fills mortar), grime band
  along borders, contact shadow where ground meets a tile with no ground (walls,
  cliffs, hedges), large damp/dry patches, anti-tiling second placement. Planks
  are "rigid" (straight edges). Water is transparent there and drawn below,
  including under shoreline tiles. Tune per map in `data/maps.gd` "splat".
  **Loose grounds** (T188, `"splat"` `loose`, `loose_mix`, `tuft`; Saltmere only, off by default): where every ground at a spot is loose the border
  mixes over half a tile and is torn at a tuft's size; paving, planks and rock keep their line. Three ways a border fails, each seen: a wander as far
  out as its bends are wide folds it into islands and rings (`large_span` 40, `warp_mid` 0.6; at 0.9 rings came back); no bends of 3-5 tiles and the
  map's rows and square corners show ("some show the grid more", owner; `world.gd` `smooth_weights` runs the weights through them, ~0.1 s a load);
  tuft noise of one size, or along the axes, is confetti or blots a tile apart (three sizes, turned). `"road_edge"` (`road_edge`) lays the neighbouring ground's tufts
  along a dirt road in clumps; `land_wander` is the shader's wander in GDScript: change both.
  Where the wander lands in planks or under a block it finds no ground (black holes until 2026-12-22): under half a
  ground found, the straight lookup is used.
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

- What a load keeps (T200; every door back into Saltmere loaded the whole map in one frame): for the maps in `world.gd` `KEEP` (Saltmere), `keeping`
  holds between visits what only the map's tables decide: the weight and height textures, the water's mesh, the shore field with `shore_dist`/`shore_wet`/
  `shore_fresh`, the minimap's picture, and `lay_rocks`' result (pieces, lips, cuts, decks, and the tiles they shut or open: `shut_rock`, never
  `astar` straight). A second load is ~575 ms here, was ~1,760. Nothing a visit, a save or the hour changes may go in, nor anything filled in later
  (make a new one, never `clear()` a kept one). The materials are made again each load, or they would hold the ground photos in the dungeons too.
  Cost: nothing in Saltmere, 1.9 MB of textures and 1.7 MB of buffers elsewhere. A made-up map under a kept name, and `baking`, keep nothing.
  What is left of a second load: the first 25 sectors ~390 ms, the characters and the decals' files ~65 each.

- Thin walls (T167): a block's `"thick"` (metres) draws only `world.gd` `thin_parts` of its tile, against the floor
  side (a partition down its middle, the floor laid on under it); the tile stays solid. A doorway's floor is as deep as
  its wall (`floor_of`). `outside_view.gd` cuts the town's still to `outline()`, the room exactly as drawn (a mesh, no
  shader), so a new wall shape needs nothing there.

- Bridges, rivers and gorges: `.claude/rules/bridges.md` (concepts with sizes, the rules a crossing sets for the land, and
  `render_bridges.py --sites`, today's rivers against them). Read it before changing `RIVERS`, a bank or a crossing.

## The Geographer (owner request, 2026-12-21): could this land exist?

- `tools/geo_check.py` (a script) and the agent `geographer` judge the outdoor ground as a sniff test (owner: "Hyper
  realism and scale not the target"; their examples: lawn-green grass against sand, a river with no bank). The script
  reads the rows and the ground photos, never the game, in a second: `beach` (pairs that need a band between them:
  grass|sand, frostgrass|grass, ...), `bank` and `shore` (turf straight into a river's or the sea's water, 3+ tiles in
  a row; water whose 15x15 round it is under 45% water is a river), `causes` (sand with no water in 10 tiles, mud none in
  8, scree no rock in 3), `straight` (a border between natural grounds dead straight 10+ tiles), `colour` (each ground
  photo's mean through the map's grade, its CIELAB chroma against a ceiling). `--png` draws the map in the grounds'
  on-screen colours with every flag marked. Baseline 2026-12-21, all but `shore` OUT: grass|sand on 347 tiles along
  both beaches; the rivers' edges 46% bank (the meadows' river and the valley's, turf to the water); the moor's sand
  circle with no water (the frost sand stand-in) and the marsh's mud 8+ tiles from water; the countries' borders ruled
  (x 112, the marsh's sides); grass C* 42 (the lawn), heath 46 (rust), frostgrass 28.
- The base (owner request, 2026-12-21; the Geographer's whole-map REVISE, then PASS as a base): `tools/province_base.py`
  `build()` makes Saltmere land first (relief, then water down it from real sources, then countries by the land, then
  `SITES` by hand with their reasons) and checks it (no fold, the sea's edge at 0 m, every bed falls); `province_base.py
  <png>` draws it from above and from the camera (`tools/mockups/province_base.png`). T166 moves `gen_world.py` onto it.
- T164, the Geographer's fixes (2026-12-21): `gen_world.py` `t164_relay` re-lays grounds the map has (rung 1), run after
  T166's re-lay and again after the scatter that could not stand flat went (it puts the base's ground back; no water
  changed then): scree with no rock in 3 tiles (as the script reads rock: `^`/`C` and every rock piece's footprint) is mud by
  water, else the turf round it; turf into a river is mud; grass by sand is heath (a ragged second row; `,` inside the
  rampart), the town's stamp and the island too; grass by the mouths' frosted tops `}` heath; a ruled border between natural
  grounds jogged a tile (runs of 3, 1, 2, 1), never new scree off rock, mud off water or sand off the sea, never thinning a
  heath or mud band; a river's ruled edge gets a bar where 2+ wide stays past it (never widened: the Geographer, draft 1). The sea's edge is left: its runs are the
  town's landing and island (T163b cleared the coast's two). `grass`, `heath`, `frostgrass` re-graded in place
  (saturation toward luminance x0.63, x0.50, x0.68: C* 30.5, 26.5, 22.5 on screen); T188 dulled `dirt` too, and `fetch_textures.py`
  (`dull`) now holds all four grades, so a rebuild keeps them. Shots: `tools/tests/t164_shots.gd` (`SHOT_TAG` names them).
- **The fix ladder** (cheapest first; Saltmere holds all 12 grounds of `SPLAT_MAX`, and the phone sits near the 80 MB
  WARN line since T151). A fix names the lowest rung that does it:
  1. Re-lay grounds the map already has (`gen_world.py`, `town.py`): a band of dirt or heath between turf and sand, mud,
     sand or scree along a bank, a ragged border for a ruled one. 0 MB.
  2. Tint in `ground.gdshader` from data it already holds: the shore field (RG8 a tile, tiles from the water line and
     how open the water is, every water, rivers too) gives a damp, darker band and a contact-shadow lip at a river's
     edge (the beach's wet band, `"beach"`, opened to any ground there) and straw, salt-burnt turf within ~2 tiles of
     sand; the slope's vertex colour; a photo re-graded in place (same name, re-run `gen_baked.gd`). 0 MB. A new per-tile
     byte (moisture, exposure: R8, 256x280, 70 KB) would carry many such tints at once: the most a rule may add.
  3. Decals the atlas already holds along an edge: reeds, pebbles, tuft, shingle, wrack. 0 MB.
  4. Heights (`"heights"`, elevation.gd): a river 0.3-0.5 m under its banks shows a lip by its slope shading; a string,
     0 MB; Saltmere gets them at T162 (its sea tiles stay at 0 m).
  5. Last, a new ground photo: a 13th ground needs a fourth weight texture and sampler, so it replaces one (~0.17 MB
     baked, 0.75 MB a run-time RGBA8 layer). A dune-grass or bank photo is a tint of grass or mud first (rung 2).

