---
paths:
  - "tools/render_rocks.py"
  - "tools/falls.py"
  - "falls.gdshader"
  - "tools/town.py"
  - "tools/tests/rocks.gd"
---

# The rock kit and the town's worked stone and timber (`render_rocks.py`)

Moved word for word from CLAUDE.md on 2026-12-17, so a session loads it only when it reads
or edits one of the files above (or when its card's `Read:` line names it). Add new notes
here, not to CLAUDE.md.

## From CLAUDE.md's "Code map"

- Rock kit (T93b): heights Mir's way, on one flat plane: a cliff is a pre-rendered piece whose face looks down-screen; the
  raised ground is the map's own ground up-screen of it and the cells under the face are solid. `tools/render_rocks.py` (the
  buildings' camera, sun and passes) renders a land set (dry `dark_rock_02` rock, grass edge with tufts and sea pinks, scree)
  and a shore set (`shore_` ids: wet foot, weed, foam, for standing in water): `run_x2/4`, `run_y2/4`, `corner_out`,
  `corner_in`, `end_l`, `end_r`, `steps` (a 6-long run with a flight of set stones out in front of it), `boulder_a/b`, as
  `tiles/saltmere/rock_<id>.png` + `rockshadow_<id>`; a face is 128 px (2.66 m), so the ground above its top lies 2 tiles up
  in x and y from its 3D top. Each piece's footprint comes from casting the camera's rays at the model and sits in
  `data/props.gd` as `rockfoot_<id>` `[w, d, mask, ox, oy]` ('#' solid, 's' steps, '.' not the piece's; (ox, oy) the
  footprint's top-left relative to the piece's frame). Pieces chain screen-left to right by `JOINS` (`chain(frame, ids)`
  gives each frame; the table key is frame + (ox, oy)); texture and strata run on across joins and each face runs 2 cm into
  its neighbour, so no seam. A map's `"rocks"` table (top-left tile -> id) goes through `world.gd` `place_rocks`/`build_rock`
  into `add_building`, whose `steps` argument sorts the columns over a stair behind whoever stands on it. `gym_rocks` shows
  both sets (a plateau with steps up, the shore chain along the sea). Saltmere's headland (T93c) is the first use in a map;
  not yet in the province's crags or the dungeons.
  T93d: the faces are CC0 Poly Haven rock scans (`SCANS`: `boulder_01`, `rock_07`, `coast_rocks_05`; the others on Poly Haven
  are flat patches, 20-90 m strips or open shells) decimated once into `tools/.cache/rocks_lib_<set>.blend` (`build_library`,
  greyed, cavity-darkened, mossed, wet at the shore foot by `dress`), stacked in `TIERS` in front of the sheet (now `RECESS`
  behind the base line, wandering inward) and cut just behind it; the same `JOIN_STONES` stand at every join, each piece
  keeping its own side. Every run has `VARIANTS` (3) renders, `rock_<id>_<n>` (`world.gd` picks one by tile), sharing one
  footprint (their cells' union). `--preview sheet.png` compares `LIGHTS` beside the slice's cottage (`LIGHT` = "hard").
  ~15 min for all 38 renders.
  T93e: a tall set, `tall_<id>` (`tall_run_x4`, `tall_shore_steps`, ...: every cliff piece at 256 px, `H_TALL` 5.32 m, the raised
  ground 4 tiles up; same paths and `JOINS`; five `TIERS_TALL` courses of rock; `base_of(pid)` strips `tall_`/`shore_`;
  `H_M` is set per piece in `render_variant`), `step_down`/`shore_step_down` (a run whose lip falls from 256 to 128 px,
  `"drop"`; tall at its left join, 128 at its right), `CRAGS`: `crag_a`-`crag_f` (2x2-6x6, 3.2-8 m) and `outcrop_a`-`d`
  (1x1-2x2, 1.5-3 m), land only, scans stood on end and stacked (`build_crag`; solid by vertical rays, like boulders; the
  hero behind one gets the see-through window). Dressing on every piece: library plants (`build_plants`:
  `searsia_lucida`, `shrub_sorrel_01`, `wild_rooibos_bush`, `fern_02` into `rocks_lib_plants.blend`; low shrubs on the lip,
  bushes and ferns at a land foot), and `drape()` (after the footprint rays, so never solid): creepers down land faces and
  crags, barnacles and wrack on shore faces, laid by level rays on whatever they meet. The sheet is greyed by `dress` like the
  scans. ~1.5 min a render, ~2 h for all 84.
  T99 (Gate 13b: "a better blend", "stairs following face"; seven draft rounds with the owner,
  `tools/mockups/rock_kit4_draft*.png`): the lip gives way to the map's ground (`turf`/`lipsoil`: the map's grass and soil
  photos hang ragged over the edge, `TURF`/`LIP_SOIL`, tufts hanging over it; no band painted on the sheet's top); the
  foot spreads onto the lower ground (`skirt`: the soil photo, scree and tufts out to `FOOT_REACH`, 0.5-1 tile, fading; in
  the sea `shallows` of sand, wet stones and broken foam; `NOCAST` layers are seen and shaded but cast nothing) and its
  contact shadow is blurred ~4 px. The sheet wears the scans' own stone (`scan_image`: a clean stretch of boulder_01's
  atlas and its normal map, mirrored) and every rock one tone (`TONES`/`TONE` "c_light" by `set_tone` on the sheet, the
  scans and the scree; `--preview` writes the tones in rows on grass and sand beside the cottage). Stairs follow the face
  (`build_flight`, `flight_z`; `CLIFFS["steps"]` `stair`/`stair_tall`): a landing flush with the lip at the left, steps
  down to the right, against the face and cut into it (`FLIGHT_IN`/`FLIGHT_OUT`), each step a boulder_01 scan stretched
  over the step's box and cut flat at tread and riser (`make_flight`, explicit caps: a scan's cut outline is no closed
  loop), the plinth under it scanned boulders before a set-back buttress. The rays meet each step's box (`parts.extra`),
  so the footprint walks as the flight does; the ground in front of its lowest steps stays open.
  T108 (Gate 13c, the art lead's list; drafts `tools/mockups/rock_kit5_draft*.png`): the ground layers at the foot
  (`skirt`, `shallows`, `foam`, a tread's `moss`) are their own material kinds (`BREAKUP`): the vertex alpha is only a
  smooth envelope and fBm noise in the material breaks its edge per pixel (a few sine waves in vertex alpha over 9
  columns made stripes and pale squares). Wrack is clumps of tapering, swaying blades; short runs' stones shrink to fit
  (the y2s were bare slabs); a corner takes only the round scan; `end_heaps` lays fallen stone down a free end's
  broken slope, lodged up it and at a corner's foot (own rng: the rest of a piece is unchanged); the sheet's foot runs
  out under the first course (no black slot); plants never over `PLANT_UP` (1.15x) their real size and no sorrel (its
  ~5 cm leaves blown up black); crags never stretch the small flat scan and stand on lying boulders and damp soil;
  every scan its own shade round the tone (`dress`, Object Info); a damp foot on land, a ragged wet line at sea;
  shore boulders a ragged foam, sand, wrack and barnacles, land boulders soil, a plant and creepers. A flight's steps
  vary a little (own rng: the rays' boxes unchanged) under one cap each (`make_flight`): nosing rounded and chipped,
  a worn hollow, a forward slope, soil and moss at the back. Owner (draft 2): "where a cliff or any texture meets salt
  water the texture cannot be grass": a shore face's grass and soil end where its lip comes down to the sea (`gf`),
  and `gen_world.py` turns grass, frost grass and heath touching the sea (water joined to the south edge) to sand
  (`gym_rocks` too).

- Quay wall (T97): `render_rocks.py` `QUAY` (`build_quay`; the kit's camera, sun, passes, rays and `JOINS`): dressed
  granite (the middle of one slab of Poly Haven's CC0 `granite_tile`, `granite_image`) in three quarry-faced courses under
  long coping stones, iron rings with rust streaks, a few bollards, weed and barnacles (`wet_band`) and rubble at a wet
  foot; 1.33 m high (64 px: the lip one tile up in x and y, on the grid), darker and warmer than the first draft (owner).
  Plan coordinates there are screen units (u = x - y, v = x + y in the piece's frame). Pieces: `quay_run4`, `quay_steps`
  (a flight along the face and against it, its landing flush with the quay at the left, down to its last tread above
  the water at the right), `quay_turn` (the front turns down the basin's east side), `quay_side2`/`quay_side4` (seen edge
  on: the coping and the wet foot), `quay_end_l` (the west end turns to the sea and dies into the landing's sand),
  `quay_end_r` (the side falls to the sea; T100: where the land by Saltcooper's ends, `quay_side2` out of the chain
  with the causeway); runs and sides have 3 variants.
  The bond repeats every 4 units, so every join meets the same stones, and a stone belongs to the piece holding its left
  end. The cells behind the coping are `'s'` (walkable; the slices sort behind whoever stands there). `town.py`
  `QUAY_WALL` chains them; under the face v 100 is cobbled and v 101 water (`basin` starts at 101). ~1 min a render.
  `RENDER_DRAFT=1` renders any script's draft at 8 samples (`render_device.samples`, "A draft first" (`plan/art.md`)).
  T189: its sides lean back (`BATTER`), so the camera sees a face and not only the coping; its ends give out in `low_stones` (the wall's own blocks,
  broken; round lumps looked like pebbles); `landing_stage` is the slabs at the stair's foot, under the boatman. A quay piece always keeps its old
  footprint (`KEEP_FOOT`): change a cell by hand in `data/props.gd` `rockfoot_`, then run `gen_world.py`. A column over both stone steps (`'s'`) and a
  plank cell (`'p'`) sorts at the piece's back (`world.gd` `add_building`), or the stair hides whoever stands a step above the plank.

- Rampart (T98; made again at T206): `render_rocks.py` `RAMPART` has the pieces' lines, `tools/palisade.py` builds them: hand-split stakes
  (`STAKES`; the owner, 2026-12-28; "regular" is T98's), two lashed rails, a grassed bank, a dry ditch outside (each spec's `ditch` sign: -1 behind, +1
  toward the camera), gates (a lantern: `rocklantern_<id>_<n>` in `data/props.gd`, lit by `world.gd`), corner platforms, two shore ends. Its ground is a mesh
  painted from the map's own photos at the map's own scale (`Land`), so it meets the meadow. What went wrong before, so it is not done again: the ditch lay under
  `render_passes`' ground plane (black; the piece is lifted, `model_z`); a piece rendered alone has no neighbour's shade at its joins (`ghosts`, `share`); 256
  colours flatten dark timber (kept in full colour, in steps of 4); where a piece's ground goes clear over the ditch, the ditch ends in a black notch.
  `LOOKS`: how many looks a piece has; `town.py` `wall_looks` writes `<id>:<n>` so no two alike share a screen (`check_rampart` in `rocks.gd` holds it). Shadows
  are stored at a third (`SHADOW_K`), which pays for the looks. `painter.gd` judges the see-through window for the whole wall at once.
  Its footprint by tile, `'o'` a gate's opening
  (walkable, sorted as the piece). `town.py` `WALL`/`GATES`/`RAMPART_WN`/`RAMPART_E` chain it round the town and the farm
  north of it (x 4, y 22, x 67; gates north, north-east, west and east; `EAST_ROAD` runs the coast road out to the east
  wood), no building within 2 tiles (asserted); `'|'` under its stakes. No `W` block is left (`gen_world.py` checks).

- Hedges (T105): `render_rocks.py` `HEDGE` (`build_hedge`, `make_hedge`, `hedge_leaves`), the rampart's way: a piece is a
  polyline through its tiles' centres; CC0 `searsia_lucida` shrubs from the plant library (`build_plants`) stood
  `HEDGE_PER_TILE` to a tile on a low bank (`build_bank`'s `bank`/`skirt`, no ditch), squashed across the line to `HEDGE_W`,
  their height wandering; dead patches (`HEDGE_DEAD`: an object attribute browns a shrub's leaves, bare twigs) and the
  lowest third darker (both in the library's own leaf materials, `hedge_leaves`). Pieces: `hedge_x2/3/4`, `hedge_y2/3/4`
  (3 variants), `hedge_end_w/n/s` (a free end), one-tile corners `hedge_corner_ne/se/sw/nw` (so no slice holds two arms
  far apart) and `hedge_gap_y` (its middle two tiles `'o'`, where a path crosses); `--hedges` renders them all.
  `town.py` `HEDGES` (each field side a `chain`) and `HEDGE_CORNERS` replace the `h` blocks (`'|'` under them, `','` in a
  gap); `rocks.gd` checks them.

- Worn timber and stone (T109, Gate 13c's art lead): `render_rocks.py` `block()` sweeps a rectangle's section along a
  timber or a stone (its arrises chamfered and chipped, faces uneven or pillowed, `bulge` a pillow or a dished tread,
  `sag`, a check along a face, worn ends, `scale` for a post's point; tint a colour or a function of the vertices);
  `hewn_post` (damp at the foot, `bleach` silvered toward the top, `wet` a pile's wet band, weed and barnacles),
  `lashing`, `pile_weed`, `joint_weed` (a moss strip, the `moss` material). The quay's stones (`qstone`: tilted beds,
  some split, damp band `qtint`), its coping (`COPE_JOINTS` varied, set unevenly, moss over the lip, tufts), its stair
  (coursed under worn, dished treads), the gates' posts and lintel (pegged, iron straps, a brace on each leaf), the
  platforms (leaning, lashed X braces, plank floor), the boardwalk (`WALK_LIGHT` 3.3, no kerb) and the jetty
  (`JETTY_LIFT`, piles leaning) are made of it. The rampart's runs and stakes (`stake`) are T98's, unchanged.

## The jigsaw: joints, ends, lids and what is laid with a cliff (T173)

- The owner asked for "a set of angled pitches that can be put together like a jigsaw", then for "a lot busier": "Combinations of assets
  forming natural waves in elevation, boulders around the base, outcrops, rocky tiles that are walkable along [the] top". Only `kit` pieces
  (land and shore) have all of what follows; the dungeons' `dwall_` pieces have the joints and the whole scans (T191, `jig`).
- **Joints:** near a join both neighbours wear one shared relief (`jointed`, `JOINT_BLEND`); the piece that sorts in front there (`owned`: an x
  face's left join, a y face's right one) carries whole stones over it, its own for each variant, and its sheet dissolves over `SPILL` tiles.
  `ghost_faces` stand in for the neighbour's shade. `data/props.gd` gets `rockspill_<id>` (`spills`: the joins it crosses, in tiles from its
  footprint's corner; `[]` for a piece that crosses none) and `world.gd` `sort_spill` sorts the columns past a join just before the neighbour's.
  At a join with a plank deck (the jetty) they sort behind whoever walks on it instead (`town_view.gd` caught a stone over the hero).
  Kit pieces cut their columns on the shared 16 px grid (T144's `grid`), and their anchors are whole pixels (a half pixel left hairlines).
- **Pieces:** `PITCH` (`fwd_`, `back_`, `wide_out`, `wide_in`, `pitch_`: bends and a buttress, low and `tall_`), `STEPS` (`step_up`, `step_down_y`,
  `step_up_y`), `LIDS` (tops for a mass wider than a piece), `DRESS`: `crest_` (standing rock behind a lip), `talus_` (at a face's foot, one or two
  tiles in front of the line), `shelf_` (bedrock level with the turf: every cell walkable, drawn as ground in `decal_root`). Land only.
- **Laying them** (`gym_scarp`, Dev menu → Go): bunch crests in one or two groups with bare lengths between (a row of them reads as a second
  wall); a crest or talus that overlaps another cuts it in a straight line, so keep them clear of each other.
- `--t173` renders the whole kit (not the dungeon's shapes); an existing piece keeps its old `rockfoot_` whatever the rays find.
- Scans (T173): boulder_01 and coast_rocks_05 come in photo patches; decimated unjoined they tear along half their edges (chips up
  close, a see-through net once smoothed). The kit wears `whole_scan_*` (`welded`: joined, then decimated), smoothed a little (`calm`);
  the dungeons' walls too since T191 (`DW_SHADE`). A free end's fall is stacked stone down to the ledge
  below it, never one stone at the top; an end's shadow is kept beyond the end.

## Falls, rapids and the rivers' rocks (T192, `tools/falls.py`)

- Pieces (`--t192`): `tall_fall_x5` (5.32 m, water 3 tiles wide), `tall_fall_x3` (a beck's), `rapids_x5` (2.66 m, four ledges running out three
  tiles), `rapids_end_x5` (its right end free), each two looks or one; `stream_a`, `stream_b`, `riffle_x3` (rocks in the water, white and a wake
  round each) and `bank_a`, `bank_b` (the same stone on the banks; `bank_b` is cobbles he walks over: `o` cells, sorted under his feet).
- A fall is a cliff piece with a slot (`slope_of`, `FALLS`: ledges, `poke` stones through the sheet); `run_down` lets water fall over the finished
  rock column by column, so it breaks where the rock is. z 0 is the neighbours' foot, the pool `CUT` below it.
- `rockflow_<id>_<n>.png` (a quarter size, lossless `.import` kept by `.gitignore`): R how much water, G the seconds to get there / 8, B metres across / 8;
  `falls.gdshader` slides noise along G. `world.gd` `flow_on` puts it on any piece that has one: T180's weir and launder can use it as it is.
- They keep every colour (no 256-colour quantize: it made speckle of the froth). Wet rock's roughness stays over 0.42 and samples are clamped at 2 (sun
  glints were white dots). Only the round scan (`boulder` in its name) goes in water: slabs look dropped there (the art lead, the Surveyor).
- Sorting (`place_rocks`, `sort_spill`): a fall sorts by the bench, not by its stones in the pool, and at its own left join level with its columns
  past it, or its neighbour's sheet cuts the water in a straight line.
- Cost: the loose stones are one sprite each and the cobbles lie in `laid_root`, binned by picture (`lay_stone`): in columns they took river views to 420
  draw calls, where `perf_render.gd` has no spot. Worst river view now 299 (206:99); most loaded at one place 1.4 MB (the mill, 227:45), all of them 2.8.
- Time: a fall ~10 min at 32 samples with three side by side, a draft (`RENDER_DRAFT=1`) ~1-2; a stone seconds.
