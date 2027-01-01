---
paths:
  - "tools/town.py"
  - "tools/chapel.py"
  - "shallows.gd"
  - "tools/render_buildings.py"
  - "data/interiors.gd"
  - "boat.gd"
  - "outside_view.gd"
  - "tools/gen_world.py"
  - "tiles/saltmere/**"
  - "tools/tests/{town_view,kit,boat,town_preview,screenshots,interior}.gd"
---

# Saltmere's town: the kit, the harbour, the island, the inn, the boat

Moved word for word from CLAUDE.md on 2026-12-17, so a session loads it only when it reads
or edits one of the files above (or when its card's `Read:` line names it). Add new notes
here, not to CLAUDE.md.

## From CLAUDE.md's "What the owner wants"

- Town plan (owner, 2026-11-23; Gate 13, 2026-11-24): Saltmere keeps a fishing
  village's story (the landing, the road inland, the market where it meets the
  coast road, the harbour, a small wooden rampart), but T64c's town "looks
  thrown together" (too crowded, props in odd places, mixed house styles, too
  many name tags), so it is laid out for the camera: "the most crowded section
  being above the camera so nothing gets in the way. A bit like a dock that
  have free space on one side." Built Mir's way: a kit of pieces rendered
  together, placed by hand and judged from in-game shots, never a plan
  picture ("Places made for the camera" (`plan/places.md`), T91–T93). The
  market must not be symmetrical (owner, after Gate 12d): no mirrored houses,
  stalls or lamps. T92 laid it out from the kit in `tools/town.py`: the quay across
  the screen, the market open to it, the houses up-screen (`tools/mockups/town_view.png`).
  Gate 13b (2026-11-28): the buildings' style and placing pass; next the perimeter (a
  rendered wooden rampart), the quay wall and the water's edge, which ground is cobbled,
  the rocks' blend and stairs along the face, and a lighthouse twice the size (T100: an
  island ~10 tiles out at sea, a square storey cut back to a six-sided tower, a wooden stair down its east face to
  a jetty, a boardwalk round the tower; T100c a boat out to it, T100b its interior's stair to the light room).
  Gate 13c (2026-12-04): not yet; the rocks, stairs and quay and the island and lighthouse
  "need more work": PLAN's T108–T114 re-rendered what the art lead sent back. Gate 13d (2026-12-06):
  the town passes; the art lead's open points wait in PLAN's Later ("Town polish").

## From CLAUDE.md's "Code map"

- Town kit (T91): `render_buildings.py` `KIT`/`KIT_ONE_OFFS`/`KIT_SLICE` (`--kit [id ...]` renders them; `lamp=False` in a piece's overrides drops its door lantern) make `tiles/saltmere/bld_kit_<id>.png`, `bldshadow_kit_<id>` and `lantern_kit_<id>` (anchors in `data/props.gd`): seven new pieces, the Gull and farmhouse, and the slice's four (rendered from `LOOKS`), all at 1x. One look (owner, after T91): every thatched roof `thatch` (the fine straw; `thatch_b` unused), the work buildings (shed, loft, warehouse, smithy) `board_roof` (modelled boards and battens on a thin deck, moss on the lowest third), daub between dark timbers on every piece. A map's `"kit"` table (top-left tile -> id; `world.gd` `place_buildings`) makes a building draw a piece instead of its own `bld_<x>_<y>`; `gym_town_kit` shows them all, `tools/tests/kit.gd` checks it (shot: `tools/mockups/town_kit.png`).

- The Tarred Gull's pianist (owner request, 2026-11-20): `pianist` in `NPC_TYPES` (his
  `Idle` is the playing loop, rendered facing the piano only; `"nudge"` draws him on his bench
  off his tile, which keeps him sorted in front of the piano), the `piano1x2` structure
  (`render_props3d.py` `build_piano`) and a `"loop": true` sound spot (`sound.gd` `start_loop`:
  `piano_1.ogg`, Joth's CC0 piano loops made into a set list by `gen_sounds.py piano`).
  `render_chars.py` `piano_stage`/`piano_pose`: the bench, IK hands on the keys, the sway.

- The Tarred Gull as a tavern (owner request, 2026-11-20): the bar (`bar2x1`/`bar1x2`: the
  counter with tankards and bottles, `build_counter(angle, True)`), keg racks behind it, the
  inglenook `hearth1x3` (`build_inglenook`) with a big fire, Marta (`barkeep` set) polishing a
  tankard behind the bar, six regulars (`drinker_*` in `NPC_TYPES`, chat lines `"drinker"`):
  one pose and direction each, the stool rendered under them (T113: `prop_stool`'s CC0 model, `render_chars.py` `stool`, its legs drawn out to the seat; the pianist sits on one too) and a tankard they drink from
  (`render_chars.py` `drink_stage`/`drink_pose`; female bodies and tinted hair in `setup_ue`).
  `"label": false` hides an NPC's name tag. The hubbub is its own bed, `crowd` (the town's
  synthesised murmur layered three times and dulled: up close the murmur sounded buzzy). A
  tapped NPC turns to the hero only if its set has that direction.

- The merchant, Odric the Pedlar (`M` in `gen_world.py`), stands at the near
  end of his stall in the market at (37, 52) (T92; behind a stall its roof would
  hide him); his sprites are a Blender render
  (`render_chars.py merchant`: hood, long coat, pack, purse; T113: `gear_pack` a sagging pack in photographed leather with a flap, straps and a hessian roll, `photo_mat` a Poly Haven photo box-projected in the object's own coordinates; Idle + a beckoning
  "Attack" from the Interact clip).

- Stored scales (T84): the slice's four houses (`LOOKS` in `render_buildings.py`) are rendered at
  `SCALE = 1.5` and drawn at 1/1.5, so they land 1:1 on the phone. Their `bld_<x>_<y>` entry in
  `data/props.gd` `ANCHORS` is `[x, y, scale]` (texture px of the footprint centre, stored scale);
  `place_buildings` passes it to `add_building`, which cuts a slice every `SLICE_W × s` texture px and
  draws it at 1/s. Buildings with no entry are 1×. Their `bldshadow_` stay at 1× (half size).
  The plaza's stalls and props (owner request after Gate 12b: `barrel`, `crates`, `goods`, `well`,
  `lamppost`, `stall3x1`, `stall1x3`; `"scale": SCALE` in `render_props3d.py`) are stored at 1.5× the
  same way: `main.gd` `sprite_scale(tex)` reads the anchor's third number, `build_prop` draws at 1/s,
  `place_structures` passes s to `add_building`; their `shadow_` stay 1×.

- Harbour (T93): boats are one-tile props whose big sprites overhang their neighbours: `e` rowboat and `@` fishing boat
  (`render_props3d.py` `build_rowboat`/`build_fishing_boat`, lofted clinker hulls; placed in `tools/town.py` `BOATS`).
  The shore: Saltmere's `"splat"` has
  `shore_calm`/`shore_warp`, so `ground.gdshader` draws the water line from a lookup that hardly wanders (no islands).
  Re-rendering one kind overwrites `data/props.gd` from what it loaded at start: never run two renders at once.

- Headland (T93c; T100 made it an island, the owner's pick over a peninsula): `tools/town.py` `HEAD`'s chain
  (`POINT`) lays T99's tall shore pieces (`render_rocks.chain`) along the island's south and east sides, its faces
  in the sea toward the camera; its north and west sides have no face (the camera can't see them): a rim of outcrops,
  a crag and boulders (`ROCK_ONE`) over deep water (the map's `"shore_steep"` rects: `world.gd` `build_shore` marks
  their water far out to sea, so no shallows and no foam; T100 draft 3, the owner: "no cliff face from behind");
  the cells under the faces are its ground, the channel, the bay and the cove round it sea (`point_top`, `channel`); `stamp()` fills `ROCKS` (footprint
  top-left -> piece, from `rockfoot_` in `data/props.gd`), which `gen_world.py` writes as `World.ROCKS` (the map's
  `"rocks"`); drowned marks the point covers keep their spawn list (`KEEP_Z`). T100 (six draft rounds with the owner,
  `tools/mockups/island_draft*.png`): the island ~10 tiles out (top (62, 73)-(73, 84)), no causeway (a path of
  earth runs down the basin's east side to Saltcooper's; until T100c's boat no way out); its east face is
  `tall_shore_jetty_y` (`render_rocks.py` `CLIFFS["jetty_y"]`, `build_wood_stair`: the tall shore face with a flight
  in the rampart's dark timber on a trestle, its landing raised `WALK_Z` over the lip at the face's south end, down
  along the face to a plank jetty on piles at the water's level, out east), and `boardwalk_lh` (`WALKS`,
  `build_boardwalk`: raised on posts, lighter planks, a rail on its outer side) runs from the landing round the
  tower's south, west and north sides past its door (two pieces, `boardwalk_lh_w` the west and north sides behind
  the tower, so no slice holds both sides); their treads, landing and decks are `'p'` tiles (walkable over any ground,
  the sea too, never a building's tile: `world.gd` `place_rocks`, applied after every piece; any piece's slices over
  them sort just behind a hero on the highest of them in that column, `planks_front`, not at the piece's back, so the
  tower behind sorts first (owner: "The step is over the handrail"); `footprint()` joins a stair's pieces across a
  cell its rays skip and gives every diagonal step both its side cells, as the pathfinder needs). The ledge (`,`) round the
  lighthouse (`WAY_OUT`): the kit one-off `lighthouse` (`render_buildings.py --kit lighthouse`, T100: 6x6 at (67, 76),
  ~24.5 m: a square storey on its tiles, corners rounded, the door on its south face, cut back in sloping planes by
  `hull()` to a six-sided tower; six-sided gallery, glazed lantern and lead dome; `LH_TALL`; so its ~37-step strip
  falls on the sea and Saltcooper's roof, nowhere near a route). Its `lantern_kit_lighthouse` is lit at night as a lamp
  (`world.gd` `place_buildings`: `game.lamps`, not `door_lamps`). `town_view.gd` checks the way up from the jetty too.

- The boat (T100c, `boat.gd`, a Control built in code like `quest_ui.gd`): a map's `"boatmen"` (`maps.gd`: `tile`, `face`,
  `to` the tile he lands you beside at the other end, `offer`; `world.gd` spawns them after the NPC pass as the `boatman` kind,
  `"ferry": true`, a recoloured townsfolk figure, no new art) are at the quay steps' last tread and the island's jetty. A tap
  (`folk.npc_at(p, "ferry")`, `ferry_with`, `call_on` like the quest-giver's) walks the hero to him;
  `boat.open` offers the trip, `boat.row()` fades (`FADE` 0.45 s, a black `veil`), `land`s the hero on the free tile nearest `to`
  and fades back: no voyage on screen. The island's rowboat is `rowboat_y` (`render_props3d.py`, the rowboat along y, char `(`), across the jetty's far end (`town.py` `OUT_BOATS` (82, 80), past the town's 80 columns, so `gen_world.py` sets it after the stamp), afloat, her side to the last planks, the island's boatman at the tip (81, 80); `boat.gd` checks its tile is sea and nothing walkable lies under its length.

- The lighthouse's interior (T100b, `data/interiors.gd`): its door (69, 81) + TOWN (`town.py` PIECES) is portal `8` on the
  boardwalk into "lighthouse", the tower's 6x6 storey (corner tiles wall: rounded corners; `"island": true`, so
  `interior.gd`'s walk from the start skips it and `lighthouse_checks` walks from the boat's landing). A slim cast-iron stair
  winds round a central stone column (`lhstair3x3`, `render_props3d.py` `build_lh_stair`: thin treads, open risers, a rail;
  owner, draft 1: "slimmer, open") as a 3x3 structure; the map's `"free_standing": ["lhstair"]` gives it the L-houses' narrow
  see-through rule (`world.gd` `build_structure`). Its foot `U` (east walk) is a portal up, Mir's way (no climb on screen),
  to `light_room()` ("lighthouse_top"): a 5x5 floor with cut corners, the far walls `glazing_side` (`gen_tiles.py lantern`:
  helical astragals, the sky and sea through them; `lantern_low` the near walls' parapet), the lens (`build_lens`, 1.5 m
  across: owner, "Lens bigger") on its middle tile with a map light and a glow, the hatch (`build_hatch`, a decal drawn with
  a holdout floor) as portal `D` down to `Q` beside the stair's foot. Drafts: `tools/mockups/lighthouse_draft*.png`.

- The salt chapel (T205), on the beach west of the palisade: `tools/chapel.py` builds it, its graves and the stone wall (three scenes; `PIECES` their tiles; `chapel|yard|wall [layer ...] --work <dir>`,
  then `--file <dir>`; `CHAPEL_K=1.5`, `RENDER_DRAFT=1` 8 samples), and `gen_world.py` lays it last of all. The standing pieces share one sheet, `rocksheet_chapel.png` (a picture each cost 190 draw calls), cut in half-tile
  columns (`world.gd` `add_building(..., on_sheet)`), each packed by itself: whole, 77% of the sheet was air and the browser build, whose textures are raw, went over its 230 MB; `laid_*` pieces lie flat. A single stone wears `PLAIN`, never the wall's photo (a whole coursed wall: brickwork in miniature). `shallows.gd` is the wading. The faith is ours: a ship's rib and a holed stone, never a cross. All that is dug there is the game's own `sand.png` (owner:
  "sandy and not random earth"). The wall comes out of the sea, leaves the way along the shore open at (92,243) and (92,244), meets the palisade, and goes on from it into the cliff (owner, 2026-12-28). East of about x 90 the palisade's
  bank hides whatever stands on the yard.
- The drowned in its pews (T207; the owner: "ethereal drowned like figures sit in the pews at night"; twenty, then "Fewer of them": thirteen): `tools/pew_sitters.py` dresses seven people and says who sits where (`ROWS`; run it
  first, `<who ...>` side by side), `chapel.py chapel chapel_dead_l chapel_dead_r --work <dir>` renders them (`clear`: how much of each is there), and `--file <dir>` keeps every piece not in the folder as it is on the sheet.
  `pew_ghosts.gd` hangs them among `game.lamp_glows`, so `fade_glows` brings them and takes them; the sway and the faintness are `pew_ghosts.gdshader`'s, worn by the whole chapel sheet. **A sprite whose `self_modulate` or
  `modulate` is not white draws by itself**: with the faintness there they cost 18 draw calls all night, now none (18 only while they fade at dusk and dawn). Hair must stay lighter than the black water, or they are headless.
- The great salt crystal in the chapel's heap (T212; the target the owner approved: `tools/mockups/t212_target.png`): `chapel.py` `GREAT` (where each stands, its lean, length and thickness), `great_crystal`, by the dungeons' builder
  (`render_crystals.py`: `crystal`, `worn` its knocked edges, `stone_mat` the crystal with no light in it, `HUES["salt"]`). By day it is in the altar's own picture (`chapel_altar`, solid as the altar was); by night `chapel_glow`, the same picture with the
  light in it, lies over it from `game.lamp_glows` (`pew_ghosts.gd` `NIGHT`), and carries its light on the salt, the steps and the altar's side (`lit_picture`): the candles light that corner as far as the lighting pass goes, so the map's own light there
  (`data/maps.gd`, 240 px at 0.5) shows no colour. Render `laid_chapel chapel_altar chapel_glow` together after moving any of it. A crystal leaning at the camera (+x -y) is a slab lying down. `RENDER_GREY=1` greys it alone.
- The mill (T116, at T115's site; `gen_world.py` `MILL`): the kit one-off `mill` (`render_buildings.py --kit mill`, preset
  `village_mill`, 7x8 at (220, 47) since T166 (below the Millburn's fall), door (223, 54) on the yard): two storeys and a loft, the ground storey `stone_ground` in rubble
  (`rubble`: `castle_wall_slates`, the well's and the town wall's photo), the rest T194's (`tools/mill_house.py`, after the owner's photograph; its daub and
  `pantile_roof` are gone from the game, the code kept): `boarded` puts `clad`'s boards on the upper storey, lapped on the yard's face, upright on the wheel's wall,
  under `shingle_roof` at 46 degrees; `panes` six panes a window; `LOFT` a window in the gable, `LAND` a landing on brackets at a dark doorway over the left bay.
  Every board and shingle is a `plank`: one plank of Poly Haven's CC0 `brown_planks_03` with its own `tone`, and `wet` (0-1), where `silver`'s shader runs
  rust-brown and dark down the wall (under the sills, at the foot, by the wheel; none on the roof). From this camera a lap's shadow is under a pixel: the lines between
  the lapped boards are the photo's own dark joint (`lip`). The game's noon multiplies a picture by about (1.18, 1.09, 0.92), so neutral grey wood reads straw there: `WALL_RGB`,
  `ROOF_RGB` lean cold to land silver. The picture is stored in full colour (256 colours lost the rust); moss sits in clumps at the eave, dark green (owner: a paler green "looks like lichen"). `crooked` leaves `shingles*` and `wallboards*` uncut; the wall behind the boards stands 0.1 m back, or
  the warp pokes it through. Its water is T180's (below). The mill's works
  are not the house's: the mill is in `World.KIT` from
  `VALLEY_KIT`; `MILL_PROPS` places the yard's props by hand (`/` the `@millstone`, `render_props3d.py`). `RENDER_GREY=1`
  renders `render_buildings.py`'s grey shapes too. Shots: `tools/seam_sweep/shoot.sh` (`t116_shots.gd` frames the house); `town_view.gd` checks the yard and
  the river path ("to the mill", "the river path", province tiles).

- The mill's water (T180, `tools/mill.py`, `mill_wheel.gd`; the owner's photograph of a mill: a high launder on braced trestles, an overshot wheel of closed
  buckets, its axle on a stone pier). Heights (`gen_world.py`): the yard 7.40 m, the pond 7.60, the stream and the race 6.55 (one level, the race a backwater of
  the stream: a bank at y 47 parts it from the pond). `mill.py` works in province tiles and metres over the yard and holds out the ground as the game draws it
  (`terrain`), so **re-render the works after moving the land there**.
  - The wheel: an eighth eight times over, FRAMES 8 to an eighth of a turn (`mill_wheel.png`, 4 x 2); `mill_spill.png` the water on it with
    `rockflow_mill_0.png`. `world.gd` `build_building` makes the node for `kit_mill`, kept with its sector; it sorts just behind a hero at (226, 55) and pulls the
    house's columns under it back. 6 pictures a second, half that while the lamps are lit.
  - The launder is a rock piece (`rock_launder_0`, `VALLEY_ROCKS`, set after the pads so that none is made under it); it comes over the cliff's top, so
    `stand_launder` sorts its columns on the ground under the trough, never behind the cliff's foot. Nobody walks under it.
  - The weir is `render_rocks.py` `weir` (`mill.build_weir`: a sill, a step, an apron of scans), its water `falls.py`'s over the finished stone (`froth`, `calm`,
    `deep` in its spec). `calm`: on a slow level the shader magnifies the noise's compression into blocks, so it hardly runs there.
  - The race is a stone trough (owner: it looked shallow): `race` a rubble wall under flat sawn slabs (round mossy caps read as sandbags), `race_water` its own dark sheet, both
    in the launder's picture. The stream's depth is the map's `"deeps"` (`maps.gd`, `build_shore`): water is coloured by its distance to land, so a narrow reach shows its bed;
    its pale strand crests fade over deep fresh water (`water.gdshader`: on the dark they read as slivers). Set stones by the water want sharp arrises and no `bulge`: pillowed, they
    read as sandbags.
  - What stands in water needs a foot (owner: "water flows under trough wall and makes it look like a floating asset"): no water tile under it (the race's outer strip is
    `¤`, mud nobody walks on, written last in `gen_world.py` so nothing re-rolls), `foot_stones` at its base (the rock kit's scans; `props3d.scan`'s came out black discs or pale cut-outs), and a shadow. `render_passes(catcher=mill.land(..))` drops the
    shadows into the race's cut; on the level plane whatever lies below the yard casts none, on the land as it is the house's climbs the cliff.
  - The house: `at_house` carries its rubble down to the water, sets the corner by the wheel in big stones (owner) and hangs `lantern2_kit_mill` there (in
    `game.lamps`, not `door_lamps`). `fill` in its preset is `mill.fill_light`, from the race's side only. `render_passes(model_z=)`: with the bounce plane at the
    yard's height everything below it rendered black.
  - `python3 tools/mill.py [wheel launder]` ~4 min, the house ~4, the weir ~4; `RENDER_GREY=1` greys all but the water. Test: `mill.gd`.

- The town seen from inside (T128, `outside_view.gd`, a CanvasLayer built in code): `main.check_portal` calls
  `outside.enter(p)`; into a `LIST` room or the inn from Saltmere it hides the building (slices, shadow, lantern glow),
  the hero, HP bars and HUD, moves the camera to the footprint at `TAKE_ZOOM` 0.7, holds one frame (`taking`: main's
  `_process` returns) and keeps the viewport's image, halved (`shot`). Drawn on layer 1 after the lighting pass (so the room's
  lights and darkness never touch it) with the room's outline cut out of its mesh, at `OUTSIDE_ALPHA` 0.22, shrunk
  `OUTSIDE_BLUR` 2 halvings (an eighth of the screen each way, drawn linear) and half desaturated (T183; Dev -> Lights ->
  Outside, Blur; Copy writes both), placed footprint top-left on room tile (1, 1). `world.load_map_def` calls `on_load`: a room
  in `views` shows its own still, anywhere else frees them. The light room has one of its own (owner, 2027-01-01: no black
  round it), taken at the same door with the camera on the lantern's glass and the tower left in, by `force_draw(false)`
  (drawn, never shown: no jump up the tower on screen; tried in WebGL too); the room's lamp lies on that glass, and `soften`
  lifts its dark tones, since deep sea at 0.22 is black. Headless the still is blank and the load is immediate.
  `tools/tests/inside_view.gd`; shot `tools/tests/t128_shots.gd`. A save resumed indoors has none (black).

- Room walls (T167): each as thick as what it is built of, `data/interiors.gd` `WALLS` (cottages 0.2 m, townhouses 0.25,
  warehouses 0.3, lath partitions 0.12, the lighthouse's foot 1.5 of `stone_side`) and `maps.gd` for the Tarred Gull
  (0.28); the light room's glazing 0.15. A new room asks the same of its walls.

- The barracks and its yard (T129b, `tools/town.py` `YARD`, `lay_yard`): outside the wall, against the north rampart west of
  the road north, fenced with the rampart's own pieces (`YARD_WN`, `YARD_E`), one gate (57, 15-17) on the road. The hall is
  the kit one-off `barracks` (`render_buildings.py --kit barracks`, preset `village_hall`, 10x5 at (44, 10), no interior):
  a hall lying across the screen, its long wall to the sun (`side_door`: the ridge along x, the door in the long wall),
  `bays` its posts in tiles off any even beat, `shields` round shields on the wall, `louvre` a smoke louvre on the ridge.
  Its props are `render_props3d.py`'s `@pell` (2: with a shield, hacked), `@armsrack`, `@trough` (`[`, `)`, `` ` ``): a pell's cuts are
  booleans with the `MANIFOLD` solver (`EXACT` lost the whole post at the fourth cut). `YARD_ROAD` takes the road between
  the north gates round the yard; monster marks the yard covers keep their list (`KEEP_M`) and the four lists on the site
  are moved by hand in `gen_world.py` after every random draw, so no other list re-rolls. A stone on a ditch tile floats:
  only bushes go there. Shots: `tools/tests/t129b_shots.gd`; `town_view.gd` checks the drill yard and the gate.
- Leave to enter (T129c, `guard_yard.gd`; the map's `"yard"`): the gate is solid for the hero's own pathing only, until
  `quests.all_done("hale")`; a walk, rush, blink or salt ending inside is refused, and the gate's sentry says why. Captain
  Hesketh (`guard_captain`) offers chain `hesketh`: `"bring"` quests, pelts that drop (stacking `"trophy"` items) from that
  monster within 16 tiles of the trade road while the bounty is open (`tools/tests/yard_leave.gd`).

## The town's seams (T189)

- Houses (`render_buildings.py`): the thatch lies `THATCH_UP` over the wall plate (flush, the plate showed through as a black pole along every eave), its
  straw is mapped down the slope, `valley_thatch` closes an L's two roofs, `stone_chimney` is open. `shade_light` (a shadowless sun from the shaded side,
  `SHADE`; `model_only`, so it is off in the shadow passes) lights the walls the sun never reaches: without it they were solid black.
- Several houses render side by side: `--kit <id> --work <dir>`, then `--file <dir>` once. The four kit houses only in `gym_town_kit` (shed, cottage_a,
  townhouse, townhouse_l) still have their pictures from before T189.
- Boats (`render_props3d.py`): `lap_hull(bottom=)` closes the hull to the floor, so no sea shows inside; `fishing_boat` has two looks, picked by its tile.
  A rowing boat drawn up (angle -45, 0) lies heeled in `sand_drift`, the map's own sand; only the one afloat (45) sits level.
- Wheat: the map's `"sown"` (`data/maps.gd`; `world.gd` `lay_decals`) lets a crop's clumps cross their tiles' joins and vary in size. Sowing it
  thicker alone still read as a quilt (the Joiner).
- `town.py`: `SALT_SHORE` is the strand under Saltcooper's cottage; a `'p'` in a `QUAY_WALL` piece's mask keeps the sea under a walkable stone.
