# Mir Reborn — project guide

A nostalgic isometric action RPG for Android, built in Godot 4.7 (GDScript,
Compatibility renderer). It recreates the *feel and mechanics* of old Korean
MMOs like Legend of Mir 2 (click-to-move tile combat, open world, dungeons,
loot) with **original content only**. Never copy names, characters, maps, art
or data from Mir or other games; "inspired by" themes are fine.

## Read PLAN.md first
`PLAN.md` holds the task queue, the usage rules and the stop rules. Do the
next unticked task there and nothing else. Its rules override the habits
below (for example: one screenshot per card that changes what's on screen,
its "One look" rule). Finished milestones and older Log rows are in
`PLAN_ARCHIVE.md`; don't read it unless a card points there.

## What the owner wants
- Nostalgia first: dark, gritty, pre-rendered look. **Not** cartoony
  (no Stardew/Pokémon outlines or bright palettes).
- UI (owner, 2026-11-19): carved dark stone with gold filigree, ancient and
  embellished (scrolls, beads, set gems), **no steel and no rivets**, in a
  phone layout. The target is the mock-up in `tools/mockups/` (PLAN
  Milestone 11).
- Free art for now (CC0 photos, Blender renders of CC0 models, generated
  textures); paid art later as fine-tuning. Every asset is a named PNG slot so
  it can be swapped.
- Town plan (owner, 2026-11-23; Gate 13, 2026-11-24): Saltmere keeps a fishing
  village's story (the landing, the road inland, the market where it meets the
  coast road, the harbour, a small wooden rampart), but T64c's town "looks
  thrown together" (too crowded, props in odd places, mixed house styles, too
  many name tags), so it is laid out for the camera: "the most crowded section
  being above the camera so nothing gets in the way. A bit like a dock that
  have free space on one side." Built Mir's way: a kit of pieces rendered
  together, placed by hand and judged from in-game shots, never a plan
  picture (PLAN's "Places made for the camera", T91–T93). The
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
- Effects (owner, Gate 13d: "I would like to re-render the abilities. I think they are created in
  python"): the strike and spell effects in `fx/` are rendered in Blender (`tools/render_fx.py`, PLAN's
  T117–T119), not painted in numpy by `tools/fx/gen_fx.py`, keeping every choice in EFFECTS.md; and the
  HUD's skill rings get rendered icons (T120).
- Skills (owner, 2026-12-07: "Passive abilities. Each class needs a trainer. Abilities need to be learned
  and not selected. Talent trees need to improve the abilities", stones that add poison, freeze and scorch,
  self-healing from damage "without it being an entire talent tree", balanced, "unique playing styles for
  each class/build"): `SKILLS.md` is the design (a trainer each, four abilities and three passives learned
  for gold at a level and ranked by use, trees with a fork in every one, six stones set into abilities, a
  leech cap, nine named builds); `tools/balance.py` weighs the builds. PLAN's T121–T127, after Gate 14 (owner, 2026-12-10). Gate 15
  (2026-12-13): the trainers, builds and effects pass; leech too weak (T139: cap 3%, Bloodstone 9/14/18%),
  stones stack in the bag (T140), and the Drowned Captain's pool (T139: a second press jumps the hero back
  to where he was summoned, "like castling"). Gate 16: the Captain "works well"; the sailors near the foe you strike
  leap at it (PLAN's T148).
- Dungeons (owner, Gate 14: "Floors arnt big enough. Walls need a proper texture ... Not enough character"):
  floors of about 150×150 with runs twice as wide and one more floor in each dungeon. The walls become rendered
  pieces like the rock kit; Weatherby found today's to be 0.9 m code-drawn boxes with a flat lid, "a low garden
  brick wall". Each floor gets its own look, clutter, landmark rooms and monsters of its own. Room in memory and
  the build comes first. PLAN's T132–T138 and T107b, after Gate 15's fixes. Gate 16 (2026-12-15): the floors' size,
  the new monsters and kiting pass; the floors "need more character": each floor its own shape, set pieces in the runs,
  two landmark rooms a floor, light and mood, then a test of a floor falling to its way down ("Moving down towards next
  doorway"; PLAN's T142–T147, Gate 16b); the elites at the mouths and `tall_cave` stay. Then the river valley, then the
  owner's four ideas (all in v0.1: PLAN's T128–T131, Gate 17). v0.1's length is still untimed (Gate 17).
- Characters (owner, Gate 16: "Yes, all of them"): every character set rendered at 2x and kept in full colour, as
  T138's monsters (`"super": 2`; PLAN's T149–T150c), the web build held near today's size.
- Style (owner, 2026-12-03): `STYLE.md` and its board `tools/mockups/style_board.png`
  (`tools/style_board.py`) are the look all world art is held to: rendered in Blender
  from photographed materials, worn and muted, one sun, real size; nothing painted in
  code or drawn by hand (those read cartoon). From T101 a draft sheet passes the art
  check and the art lead before the owner sees it (PLAN's "Style").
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
Godot isn't installed; download the 4.7.2 Linux binary (from GitHub releases)
into the scratchpad. Sprites are committed in `sprites/`, so no unpacking is
needed. First import: `godot --headless --path . --import`.

| Test (tools/tests/) | What it does |
|---|---|
| `playthrough.gd` | Bot: town → cave → the Warrens' three floors (T72: Upper Runs, Deep Runs, Old Ember's Den) → Old Ember → loot/equip/save → exit. Must end "back in Saltmere"; `PASS descent`. |
| `shop.gd` | Clicks the merchant, walks over, buys/sells, checks prices, refusals, save, panel closing. |
| `perf_logic.gd` | Map load time and per-frame logic cost (headless). |
| `perf_render.gd` | Draw calls and memory per area (needs `xvfb-run` + `--rendering-driver opengl3`); T132: each area's 15 largest textures (MB in VRAM, what loads them, "not on a node" if nothing draws it) and a sum by loader beside Godot's monitor (`top_textures`: every cached `res://` PNG, textures on nodes, materials and script variables, font glyph caches, ~3.3 screens of buffers; the rest, ~5 MB in a dungeon and ~13 in Saltmere, is untraced). |
| `screenshots.gd` | Screenshot tour; PNGs to `$SHOT_DIR`: `s_start` (the start screen over the north-east wood), Saltmere (incl. T92's `w_town` the whole town zoomed out, `w_market` the market from the road's foot, `w_quay`, `w_road`, `w_merchant`, `w_behind_house` see-through window, trade panel `w_shop`; `h_7_57`, `h_46_44`, `h_7_44`, `h_38_44` the slice's four houses 1:1 with the HUD hidden, and `hn_7_57`, `hn_46_44`, `hn_7_44`, `hn_38_44` the same at midnight, T90; named by their top-left tiles), then the Warrens (`d_entrance`, `d_cavern` on the Upper Runs, T72's `d_deep` floor 2 before its `>`, `d_boss_room` Old Ember's Den). |
| `tools/style_check.py` (T101) | The art check: measures PNGs against STYLE.md's ranges (`<png ...>`, `--changed [base]`, `--all`), `PASS`/`OUT` per asset; CI lists what a push puts out ("Style check", never fails). Run it on every draft's PNGs, then send the sheet to Weatherby, the `art-lead` agent (`.claude/agents/art-lead.md`: PASS or REVISE, at most five fixes) before the owner sees it; a place's layout goes to the `surveyor` agent the same way (PLAN.md "Reviewers"). |
| `tools/style_review.py` (T101b) | The systematic review: `tools/style_ledger.json` holds the art lead's verdict per asset (hash, PASS/REVISE, note); `--status` lists assets unreviewed or changed, `--sheets <dir>` makes contact sheets under the board's Yes row, `--record PASS\|REVISE --sheet <png>` files the verdicts. Every asset is reviewed, old and new; a changed file goes round again (STYLE.md "Review of everything"). |
| `tools/budget.py` (the Quartermaster) | The phone budget per area (draw calls, texture memory), logic, Saltmere's load time, the web build and textures over 2048 px, against the limits: WARN at 80%, GREW past +20 calls or +5 MB since the last recorded card (`tools/budget.json`); texture memory also on a 2400×1080 phone (2026-12-15: ~21 MB of screen buffers over CI's 1280×720), logic and load time GREW past 2× the last record (the runner alone moves them ~1.8×), and which card moved texture memory most. CI shows it under "Budget" (never fails); `--run <n> --record <card>` at the end of a card (PLAN.md "Reviewers"). |
| `tools/balance.py` (the Weighmaster) | `SKILLS.md`'s balance model: the nine builds fought by a bot in Python (a boss, a pack) and weighed for toughness at level 15, in basic hits; prints each build's power and `fair`/`OUT` (±15%, and each must lead its class on its axis); `--md` for `SKILLS.md`'s table. Change a number here first (PLAN's T121–T127). |
| `skills.gd` | T121: a lesson bought at Brennick (tapped, walked to, the Training panel's Learn); refused below its level, without the gold, at another class's trainer; ranks from points (and the level they wait for); each of the nine passives moves its number; lessons, points, ranks and the mark survive a save; an old `talents.json` holding abilities migrates. `SHOT_DIR` (and a display) saves `train_panel.png`. |
| `stones.gd` | T124: each stone's rider on a hit of 100 within 1 of `SKILLS.md` section 6 (poison and its 5 doses, scorch and its burst, chill and freeze, shock's arc, leech, Hagstone's barrier, kill power's double); one of a kind a ring; the self-buffs and the Strike; sockets by rank; out of combat only; the leech cap and Den Mother's Fang; the dead immune to poison; no freeze on a boss; settings survive a save; forced loot rolls drop stones (the bosses, an elite); the HUD's cabochons. `SHOT_DIR` (and a display) saves `stones_panel.png`. |
| `builds.gd` | T125: a bot plays the nine builds of `data/builds.gd` (`SKILLS.md` section 8, the same `Builds.apply` as Dev menu → Hero → Build) at levels 8 and 15 in `gym_arena` (`Gyms.FIGHT`: a boss of 200 H that bites, six foes of 12 H, H the build's own average hit; no leash there, as in `balance.py`); prints Boss s, Pack s and HP lost; fails if a build dies, a fight stalls or takes three times the median. ~30 s. |
| `status_preview.gd` | T127's shots (not in `run_all.sh`; `xvfb-run`, 1920×1080): a fox, a Bones and Old Ember in the Warrens' cavern under each status in turn (poison, scorch, chill, frozen, shock, bleed, leech with Hagstone's ward), `st_<status>.png`; then each class at level 15 with every lesson by its trainer in Saltmere, the HUD's rings and the Training panel, `st_ui_<class>.png`; `PASS status_preview`. |
| `draw_calls.gd` | Which layer costs how many draw calls. |
| `town_view.gd` | T92: no cobbled tile of the market, the quay, the road inland or the causeway (T93c) has more than 10% of a hero's rect under a building or stall slice drawn in front of him; nor (T100) a walkable tile of the way up from the island's jetty ("to the tower", "the stair": the jetty, the stair, its landing, the boardwalk before the door, the ledge); each route builds the sectors round it first. |
| `boat.gd` | T100c: taps the boatman on the quay steps' last tread, walks to him, "Row out" fades and lands the hero beside the island's boatman on the jetty (the rowboat moored beside him), taps him, "Row back" lands the hero at the quay; `PASS boat`. |
| `rocks.gd` | T93b: `gym_rocks` has one rock piece per `"rocks"` entry (a variant of it, T93d), every piece (52, T93e); faces solid, steps walkable and the land stair climbs; a hero on the plateau behind a face is not hidden (10% rule), the tall plateau too (T93e); the step down is deeper at its tall end; a hero behind `crag_f` gets the see-through window. T97: Saltmere's quay wall, every piece placed, faces solid, the quay walkable to its edge, the steps down to their last tread above the water. T98: the rampart, every piece placed, stakes solid, its four gates passed from outside to inside, no `W` left. T100: the island's stair and boardwalk placed, every plank tile walkable, from the jetty's end over the sea to the lighthouse door. Shot `rock_kit5.png` (two views, the tall land set and crags above the tall shore; T108, `rock_kit4.png` at T99) with `$SHOT_DIR` and a display (`tools/mockups/rock_kit5.png`). |
| `floors.gd` | T70: stairs, floors that remember, the gauntlet, kiting (and, past the leash, the walk home: `main.gd` `disengage` sets `homing`, nothing turns it back within half the leash of home), boss kills; T71: each generated floor in `data/dungeons.gd` loads, a way runs from the start to `>`, nothing within 6 of `<`. `floor_shots.gd` (T71, not in `run_all.sh`; `xvfb-run`) shoots each generated floor in game. |
| `fx.gd` | Effects in motion (owner request, 2026-12-02): every ability cast in the Warrens' cavern with its capstone or power move; checks each makes its effect and that they clear away. `FX_EACH=1` saves each moment, `FX_MOMENTS=0.45,0.7` shoots two other moments; `fx_sheet.png` two moments a cast (needs `xvfb-run`). With `FX_EACH=1`, `python3 -I tools/fx/vs_game.py . $SHOT_DIR tools/mockups/effects_vs_game.png` puts every cast beside its mock-up panel. |
| `cove_preview.gd` | `gym_cove`'s shots (owner request, 2026-12-04; not in `run_all.sh`): a north-Cornish coast at Mir's scale from today's rock kit, laid by `tools/gym_cove.py` (`data/gym_cove.gd`); eight shots, the sheet `tools/mockups/cove_test.jpg` (needs `xvfb-run`, 1920×1080). |
| `hills_preview.gd` | `gym_hills`'s shots (owner request, 2026-12-04; not in `run_all.sh`): the land's own heights (`elevation.gd`) on a north-Cornish coast laid by `tools/gym_hills.py` (`data/gym_hills.gd`: rows, heights, shot tiles); checks a tap finds the tile under it through the heights ("PASS taps"); the sheet `tools/mockups/hills_test.jpg` (needs `xvfb-run`, 1920×1080). `GYM=gym_blend` shoots `gym_blend` instead (owner request, 2026-12-04: the same land with the rock kit's faces, tors and a band, each piece on a flat pad; `tools/gym_blend.py`, sheet `tools/mockups/blend_test.jpg`). |
| `town_preview.gd` | T92's editor loop (not in `run_all.sh`): the town zoomed out and its three routes from the game camera, and the headland by day and at midnight (T93c, `town_point*`, zoom 0.48, from the quay's east end since T100), `town_head` (T100: the harbour, the island and the lighthouse, zoom 0.33), `town_jetty*` (T100: the stair, the jetty and the boardwalk 1:1), `town_boat` (T100c: the island's boatman and rowboat 1:1), ~25 s (needs `xvfb-run`, 1920×1080). |

All at once: `GODOT=<binary> tools/tests/run_all.sh` (pass/fail table, exit
code 1 on any failure). **CI runs this on every push**: results are on the
run's summary page, with "screenshots" and "test-logs" artifacts (kept one day), so sessions
that can't download Godot can push and read the results through GitHub.
Headless: `godot --headless --path . --fixed-fps 60 -s tools/tests/<x>.gd`.
Delete `~/.local/share/godot/app_userdata/Mir Reborn/save.json` before a clean
playthrough. Last baseline: `tools/budget.json` (the Quartermaster's; at T132, run 502: draw calls 106–280, texture memory
26–72 MB (82–85 in Saltmere, 40–42 in the dungeons before it), logic 0.74 ms/frame, Saltmere loads ~300 ms, web build 112 MB). Before it (CI run 119 at Gate 8, plus T37, T42 and T55): draw calls
190–290 (T61: each wall block is one mesh from `wall.gdshader`'s atlas, `world.gd` `build_wall_atlas`; the Hollow Deep went 337 → 205), texture memory ~23–44 MB (T42's
ground arrays added ~6 MB a map), logic ~0.67 ms/frame, Saltmere loads
~130 ms, APK 40.8 MB, web build 62 MB (run 151).

## CI
`.github/workflows/build.yml` builds the web build and runs the tests on every push that changes the game
(not docs, not `tools/` outside `tools/tests/`), and a signed release APK through Gradle only on a manual
"Run workflow" or a commit whose message has `[apk]` (owner, 2026-11-29: the APK isn't played every gate);
every green push puts it on the rolling `dev` pre-release (Releases page, last
push wins), and a numbered *release* is only published on manual "Run
workflow". Workflow artifacts are kept one day and a failed upload never fails
the run: the private repo's free Actions storage (500 MB) filled up after
Gate 8 and blocked every run. On `main` a small first job (`check`) deletes artifacts older than a day and
skips the build when, since one of the last 10 commits that built green, only docs and `tools/` outside
`tools/tests/` changed (37 of November's 40 builds on main): the free 2,000 Actions minutes a month ran
out on 2026-11-29, and the skip saves about a third of them. A job that fails in ~2 s with no runner and no log is that
billing block, not the code. At
Gate 10 (run 163) uploads still hit the quota though no artifact older
than a day is left (storage seems to count over the billing month), so
runs carry no screenshots or test logs until it clears: run Godot
locally to see them. Every green push also publishes a web build to the owner's draft itch.io page (`html5` channel, last push wins); the web build's textures are lossless (T149: but full-colour character sheets lossy WebP) (sharper than the APK's, about four times its texture memory), so judge look in the browser and speed on the APK. Work happens on a feature branch; don't push to main.

## Code map (main.gd is the game; data files hold content)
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
- T133: every floor is 150×150 (`tools/gen_dungeon.py`: runs 2–6 wide, ragged edges, a 50-tile gauntlet 10 wide, stairs at a room's far end); the first floors `warrens` and `hollow` are generated too (their entrance room is `ENTRANCE`, `"mouth"` kept) and each dungeon has a floor more: `warrens_3` the Cinder Galleries, `hollow_4` the Sunken Nave; `maps.gd` keeps only the boss chambers. `floors.gd` checks size and that no run is under 2 wide; `playthrough.gd` carries the hero past each floor's first room. The Surveyor's layout points (owner, 2026-12-15): `thicken` opens rock thinner than `MIN_WALL` (3: every rock tile in a 3×3 block of rock, as the wall kit's footprints are 3-4 deep) and islands under `ISLAND_MIN` (40), after the runs, the bulges and the gauntlet; the nibbles are `try_shelf` shelves 3-5 long that keep both rules; `carve_room` makes every room and den a core set off-centre with three lobes (no mirrored diamond; runs meet it at `hub`); `spawn` stands monsters in `PACK`s of 2-5 round a middle with open floor round it, `PACK_GAP` apart and `WAY_CLEAR` off the way from `<` to `>`, and a `SINGLES` share alone, as many as the old per-tile chance gave; `floors.gd` `surveyor_rules` checks the walls, the islands and no crowd.
- `tools/gen_dungeon.py` (T71) → `data/dungeons.gd` `FLOORS` (`world.gd` `load_map` looks them up after `Maps` and `Gyms`) and `tools/mockups/floor_<id>.png` + `floors.png`: seeded floors from a spec per floor (rooms, runs 1-3 wide, loops, dens, dead ends, `<`/`>` path target, the last 25 tiles before `>` widened to 5, spawns thicker with distance from `<`, torches thinning, `~` pools on the Drowned Crypts), each checked (connected, path in target, nothing within 6 of `<`) and re-seeded until it passes. `warrens_2`, `hollow_2`, `hollow_3` are first drafts; T72/T73 hook them to the hand-made floors (their `u`/`v` markers) and tune the numbers. A floor's `<` has `u` beside it (landing from above), `>` has `v`.
- `elevation.gd` (owner request, 2026-12-04; a test, only `gym_hills` uses it) — heights on the flat plane, as Ultima Online and
  Age of Empires II did it: a map with `"heights"` (two characters a tile, centimetres) gets `main.elev`; `grid_to_screen` lifts
  every position by the height under it (so actors, props, shadows and lights follow), `world.draw_ground_splat` and
  `build_water` lift each corner (the ground shaded by its slope through the vertex colour, which `ground.gdshader` already
  multiplies), `screen_to_grid` searches down-screen for the lifted ground under a tap (u is exact), `dir_name` stays flat.
  The map must keep tiles beside the sea at 0 m and every rise toward +x or +y under `CAP_M` (0.6 m) a tile: steeper, a slope
  facing away would fold over the ground behind it and break the y-sort (`tools/gym_hills.py` enforces both). Maps without
  `"heights"` are unchanged. Not done: a raised map edge shows the void past it; steep faces are the ground photos stretched.
- `main.gd` — everything at runtime: map loading, ground chunks, blocks,
  props, buildings, NPCs, monsters + boss, hero, loot, lighting, UI glue.
  Key functions: `load_map`, `build_chunks`/`build_splat`/`draw_ground_splat`
  (ground as one mesh per 16×16 chunk, blended by `ground.gdshader`), `build_water` (one mesh + `water.gdshader`),
  `place_buildings`/`add_building` (16 px depth-sorted slices), `show_frame`
  (packed sprite sheets via `data/sprites.gd`), `update_monsters`/
  `update_boss`, `update_npcs` (sentries kill nearby monsters, villagers
  wander, the merchant greets), `update_lights` (post shader), `update_prop_fade`
  (building columns and tall props covering the hero get `see_through.gdshader`:
  a soft round window centred on the hero; only those sprites, so batching holds).
  Trading: `NPC_TYPES` entries with `"shop": true` are clickable (`shop_npc_at`);
  the click sets `trade_with`, `decide_hero_action` walks the hero next to them
  and calls `open_shop`; `update_ui` closes the panel beyond `TRADE_LEAVE` tiles.
- Spawn lists (T66): Saltmere's monsters come from `data/spawns.gd` `LISTS` (written by `gen_world.py`; `{at, r, kind, count, respawn, elite}`), filed per sector by `world.gd` at load; a listed monster has `m["area"]` and `revive_monster` re-homes it (`pick_area_tile`). Dungeons keep row-character spawns.
- Town kit (T91): `render_buildings.py` `KIT`/`KIT_ONE_OFFS`/`KIT_SLICE` (`--kit [id ...]` renders them; `lamp=False` in a piece's overrides drops its door lantern) make `tiles/saltmere/bld_kit_<id>.png`, `bldshadow_kit_<id>` and `lantern_kit_<id>` (anchors in `data/props.gd`): seven new pieces, the Gull and farmhouse, and the slice's four (rendered from `LOOKS`), all at 1x. One look (owner, after T91): every thatched roof `thatch` (the fine straw; `thatch_b` unused), the work buildings (shed, loft, warehouse, smithy) `board_roof` (modelled boards and battens on a thin deck, moss on the lowest third), daub between dark timbers on every piece. A map's `"kit"` table (top-left tile -> id; `world.gd` `place_buildings`) makes a building draw a piece instead of its own `bld_<x>_<y>`; `gym_town_kit` shows them all, `tools/tests/kit.gd` checks it (shot: `tools/mockups/town_kit.png`).
- Province (T65): `saltmere` is 256 wide and 280 deep (T100: `gen_world.py` adds `town.py` `SOUTH` (24) rows of sea under the old south edge, like its last row, and the town's stamp runs on into them over the town's columns: the island); the town is the 80×80 at `Maps.TOWN` (88, 176) (also `Interiors.TOWN`), every fixed Saltmere tile in `maps.gd`, `interiors.gd` and the tests is `Vector2i(x, y) + TOWN`, and `bld_<x>_<y>`/`lantern_`/`bldshadow_` names are the town's tile plus TOWN. `gen_world.py` builds the land (the `--province` picture's code) and pastes the town from `tools/town.py` (T92); `D`/`R` (the Warrens) and `F`/`E` (the Hollow Deep) are in the land's crags. Heath is soil and frost sand until the new art.
- `data/maps.gd` — map definitions: char legends for ground / blocks / props /
  buildings / npcs / spawns / portals, colour grade, decals, spans. Comments at
  the top explain every key. Maps: `saltmere` (overworld, rows from
  `data/world_saltmere.gd`), `warrens` (dungeon, inline rows).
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
- `data/classes.gd` — the three classes (Sellsword, Ashcaller, Saltbinder):
  start-screen text and ratings, kill power, base HP and mana.
  `ui_orb.gdshader` — liquid orb and tube gauges for HP and mana.
- `start_screen.gd` — class-pick screen (carved stone and gold) shown by `main.show_start_screen` at launch (tree paused; skipped when a test script runs the game); `inv.hero_class` and `inv.hero_gender` (`"m"`/`"f"`, Man and Woman buttons) are the choice; the figure is the set `figure_<class>_<g>`. The hero wears `hero_<class>_<g>_<look>` and `hero_w_<g>_<look>` (`hero_look.gd`); `main.gd` `hero_cast` plays `Cast` (or a talent's `"clip"`) facing the target, `damage_hero` plays `Hit` on a standing hero.
- Minimap (T63): `main.gd` `Minimap` shows a 64-tile window round the hero on maps wider than 96 (`WINDOW_FROM`), coordinates under it; `map_view` (`full`) is the HUD's Map tab; `"minimap": "explored"` shows only tiles walked near (`track`). `world.build_minimap` bakes the image and calls `set_map`.
- `fx.gd` (owner request, 2026-12-02) — strike and spell effects in motion, from EFFECTS.md and its mock-ups:
  `main._ready` makes `fx` (`fx.setup(self)`); `use_ability` calls `fx.cast(id, hits, stacks, marked, empowered)`,
  `_process` `fx.tick(delta)` (buff sigils that follow the hero and flicker in their last 1.5 s, Marsh Rot's rot),
  `update_lights` `fx.add_lights(add)`. Three layers: `fx.ground` (flat on the floor under the actors: rune rings,
  pools, cracks, fire band), the actors' y-sorted node (dust, afterimages, drops: physical), `fx.glow` (a CanvasLayer
  above the lighting pass, additive: sparks, fire, lightning, sigils); glows throw point lights. Tweens and one-shot
  `CPUParticles2D`. Textures are named slots in `fx/` (T132: `TEX_PATH`, each loaded on first use by `tx(id)`, so only
  the strips a hero casts take memory) (credits in `fx/CREDITS.md`): T117 renders the Sellsword's, T118 the
  Ashcaller's and T119 the Saltbinder's in Blender (`tools/render_fx.py`; never repaint them with `tools/fx/gen_fx.py`)
  as strips played by `hframes`/`vframes`: `fx_sweep` (Cleave's smear, 8 frames through `SWEEP_ARC`,
  Reaper turns it on round the full turn), `fx_bolt`/`fx_column`/`fx_spikes` (a glow row over a core row; `bolt()` and
  `spikes()` draw them as sprites stretched foot to tip, flickering to a second shape: no `Line2D`), `fx_dust` (8 frames,
  two variants: `smoke_puff`; Kenney's smoke is gone), `fx_grit` (`grit()`; `spray`'s `"frames"` gives each particle a
  frame, `"align"` turns sparks along their flight), `fx_cracks` (stone, then glow), `fx_skid` and `fx_stone` (Iron Skin:
  `stone_ghost` copies the hero's frame every tick, `HERO_LOOK`, and `STONE_CODE` maps the stone on it, his feet at its
  foot; the power move's crimson cracks a second ghost in `glow`). T118's fire is one flame shader for every flame
  (`render_fx.py` `fire_mat`: a heat field of 4D volume noise through the `FIRE` ramp, emission on black; Mantaflow fails
  in the pip bpy 5.3 build): `fx_fireball` (8 frames, the heart 20 px under the middle, turned so its flame trails the
  flight), `fx_burst` (8), `fx_torch` (8 frames x 2 variant rows, `torch()` picks a row and flips it at random),
  `fx_pillar` (4 frames of 64 x 256: a wide beam, a white core, a rounded cap; drawn 92-130 px wide), `fx_fire_band`
  (T118, the owner's pick of two sessions' restarts, look A over B: Flashfire's wave whole, 10 frames of 320 x 248 from
  the game camera at 0.55 of real size and the power move's reach, 3.5 tiles: a band of flames over a curtain at the
  crest, a few tall tongues, embers to a scorched middle, dying in clumps; `render_fx.py` `wave_frame`, coloured by
  brightness through `FIRE`, `fire_by_brightness`; `fx.gd` `wave_sprite` plays frames 0-6 as it rolls out, 7-9 as it
  dies, scaled to `flash_range()` by `WAVE_REACH`/`WAVE_STORED`; the power move's colour `power.gdshader`'s, T119b, its edge a faint copy 5% wider),
  `fx_wildfire` (T118b, owner: "It needs to lose the ring burner look for its aoe": Firebolt's splash rendered whole
  in place of 18 small torches in a ring, 10 frames of 224 x 200 at real size, the target at (112, 136): separate
  tongues narrowing to tips, tallest at its heart (about the target's height), darker patches, cooler toward a ragged edge, sinking to an
  ember bed thickest at its heart; `render_fx.py` `wild_frame`; `wildfire()` plays 0-4 out in 0.3 s, 5-9 down in 0.9 s,
  over `fx_burnt` as wide as the fire, which stays 2 s more),
  `fx_burnt` (soot, charcoal and ash with charred lumps, sun-lit), `fx_ash_front`/`fx_ash_back` (strands of ash, sun-lit,
  drawn near-white), `fx_runes_cinders` and `fx_sigils`' second row. T119, the Saltbinder's: `fx_charm` (8 frames, a salt
  crystal bound with a cord turning, light: `spell_bolt` steps its frame three turns along the arc), `fx_shards` (8, salt
  crystals flung out and falling, sun-lit: `impact` draws them among the actors at the foe's feet, normal blend), `fx_pool`
  (6, black water in damp floor, ripples spreading, a cold glow far down, salt on its rim: `raise_up` plays it as he climbs),
  `fx_hand` (6, a pale grey-green wet drowned hand rising through a holdout floor and grabbing, 1.7x a man's: `hands()`
  steps it, drops spraying off), `fx_rot` (8, Marsh Rot's wet green wisp, one a particle), `fx_salt_ring` (grains with
  their shadows, a shadow catcher), `fx_drop` (water, 8 x 12 from a 4x render), `fx_runes_tithe` and `fx_sigils`' third
  row. Salt Charm's line and Flashfire's diamond outline are gone (`bolts` stays for the
  sentries' shots; `fire_rings` is no longer filled). Rules unchanged: Reaper still strikes within 1 tile, as `data/talents.gd` says.
  The power move's colour (T119b, owner: "I don't think there is a current colour change for the special version of each
  move"; EFFECTS.md section 6): `power.gdshader` maps a light part's brightness (max channel x alpha) through its class's
  ramp (`fx.gd` `POWER`, from `tools/fx/emp.py`'s `RAMPS`/`AMOUNT`/`LIGHT`: `fury` crimson, `cinders` blue edges to a
  white-gold heart, `tithe` deep blue), normalised to keep the brightness, `gain` (1.3 for the blade, so one part reaches the white top; 1.0 for fire and
  the sea, whose parts overlap thickly enough to reach it: 1.3 whited Flashfire out and paled the sea to lilac);
  emp.py's stops read the screen's summed brightness, one part is dimmer, so `cinders`' stops sit lower (only faint
  edges go blue, the body stays orange) and `tithe`'s run deeper and higher (the body blue, only the heart white);
  fire's power parts take the normal ember colour as input (the ramp makes their power colour: a blue input
  bleached the orange); Flashfire's power wave has a faint copy 5% wider, dim enough that the ramp turns it blue;
  `fx.cast` sets `power` for an empowered cast (`POWER_OF`), `make_buff` and `rise` for theirs, and every light part
  made meanwhile takes `addm()` (the class's shared `power_mats` entry, additive) in place of `add_mat`; `later()`
  and `keep()` carry the cast's `power` into its delayed parts; `light()` leans 80% to the ramp's light colour. The
  physical layer (dust, ash, stone, water) keeps its colours. `tools/tests/fx.gd` checks a power move's parts wear it
  and a normal cast's none, at either moment (each power move beside its normal cast; the rush's and Firebolt's foes
  stand on the floor, so their cracks and splash show). Flashfire's ad-hoc tint (the wave brightened) is gone.
- T126, the new abilities' effects (`render_fx.py` `NEW`): `fx_sunder` (8 frames, the blow straight down seen side on from
  the game camera, the hero's foot at `SUNDER_FOOT` and the point striking the floor at `SUNDER_STRIKE`: `fx.gd` `sunder`
  anchors the strike at the foe's feet, flips it for a foe to the left and squashes it across, min 0.4, for one up or down
  the screen; tinted `BRONZE`, crimson in the power move), `fx_cleft` (frames 0-3 the floor breaking out from a crater,
  4 its cracks as light: the power move's), `fx_ash_burst` (Cinder Step: `ash_burst` forward where he stood, backward
  where he lands; `ash_ghost` copies his frame under `ASH_CODE`, crumbling from the head down, re-forming from the feet;
  the hero's `self_modulate.a` is 0 for 0.62 s), `fx_embers` (6 looping frames of low flames over embers, `EMBER_MID`;
  `embers()`: Cinder Step's smoulder, cooled and squashed, and Burning Ground's floor, `burning_ground` laying patches
  2 tiles apart over the ring, none under the hero or on a wall, lit as the wave reaches them; `main.burn_ground` no
  longer draws), `fx_salt_glyph` (96 px: row 0 the first Tithe glyph in salt grains, row 1 its strokes as light, added
  under it), `fx_crust` (mapped on the marked foe's own frame by `CRUST_CODE`, rising to 3/4 of him in 30% of the mark;
  `marks`, `tick_marks`). Forks and capstones from today's strips: Iron Call's `roar` (Battering Ram's dust ring out to
  3 tiles), Deep Cut's `bleed` (`fx_drop` darkened), `thorns` (from `main.gd`'s bite), Leaping Flame and Salt Shards'
  `leap` (a smaller fireball or the charm's crystal hopping from the target to each further foe, then its impact),
  `backdraft` (a skid, dust and a gust of flame where each foe stood), `creep` (Marsh Rot's wisps crawling from the dead
  foe to each it passes to; `main.creep` calls it). `tools/tests/fx.gd` casts each (`FX_ONLY=Sunder,Cinder Step` shoots
  only the cases whose label starts so).
- T127, the statuses' effects (`render_fx.py` `STATUS`; `fx.gd` `tick_statuses` from `tick`): `status_of(m)` reads
  a foe's statuses (frozen over chill; poison by its doses; scorch; bleed) and `status_parts` makes each one's ghosts of
  his own frame, copied every tick like `stone_ghost` (`HERO_LOOK`), their `foot` uniform the frame's bottom middle
  (monsters' frames are centred): `COAT_CODE` maps a `fx_coats` cell (poison 0, scorch 1, rime 2, ice 3; `tint`: bleed
  wears the poison film in blood) over him, a solid ghost among the actors and a light one in `glow`; `ICE_CODE` is
  the frozen shell, thickness from his outline's alpha gradient (lit from the upper left, palest at the rim,
  translucent), and with `rime` 1 chill's frost on the rims that face up. Poison and bleed drip (`drip`: `fx_venom`/
  `fx_blood` drops falling from his body to his feet, each leaving a `stain` that fades); scorch throws sparks; poison
  and scorch pulse. `stones.gd`'s leech calls `motes(m)` (beads of blood light curving to the hero, throttled), its arc
  `shock(a, b)` (`fx_arc`); `tick_ward` hangs Hagstone's holed stone (`fx_sigils` row 3) over the hero while the
  barrier holds. The Training panel (`train_ui.gd`) shows each lesson's rune: an ability's in the HUD's ring at 56 px, a
  passive's at 44 (passives never go on the HUD); `render_icons.py` `PASSIVE_ICONS` are the nine passives' runes.
- `crew.gd` (owner request, 2026-12-03) — the Drowned Captain and his sailors, the Binding tree's familiar (EFFECTS.md 5d;
  Bind the Drowned is gone; the ability keeps the id `bind_drowned`, Grasping Deep replaced Two Bound). `main._ready` makes
  `crew` (`Crew.new(self)`); `use_ability` calls `crew.call_captain` (he rises on the nearest free tile; T139b, owner: the ring has two states: while he is up (`crew.up()`) a press is `crew.come()`, no mana, its own 10 s `pool_cd` (`data/skills.gd`): he and the sailors that stood sink and rise round the hero (their HP kept), roaring (`taunt_t` 0), and his old tile stays open 3 s as a pool (`pool_t`, `pool_tile`, `fx.hold_pool`) if within 12 tiles; a press then, `crew.can_jump()`/`jump()`, is free and sinks the hero to rise there, once (T152: `main.halt_hero()` ends any walk, strike or visit, killing the step's tween `step_tw`, which drew him back toward the step's end); the HUD's ring shows `pool_cd` while he is up; Long Binding, `talents.thrall_time`, gives no end; `main.load_map` carries him and his crew through a stair or portal, `crew.keep()`/`follow()`, a save does not); `crew.leap_at(m)` (T148, from `hero_hit_monster` and `use_ability`: sailors within 3 tiles of the foe leap beside it in 0.35 s, a dust puff, at most one leap a 2 s; the Captain stays; `tools/tests/classes.gd` `_t148`); `update_npcs` calls `crew.tick` (a sailor every
  `raise_every` s up to `crew_max`, the taunt, the hands); NPC kinds `captain` (the Drowned's set) and `sailor` (the
  skeleton set, sea-green) run `update_thrall`. Monsters can now hit allies: `update_monsters` sets `m["aim"] =
  crew.aim_for(m)` (the Captain while `taunt_t`, a crew member beside it when the hero is out of reach) and walks to it;
  `resolve_tell` hands the blow to `crew.bite`; `slow_t` doubles a monster's step time (the hands). `fx.rise` brings each
  out of black water through `rise.gdshader`; `fx.sink`, `fx.hands`. `clear_thralls` sinks the crew. Numbers in
  `data/talents.gd` (`bind_drowned`, `grasping_deep`); tested in `tools/tests/classes.gd` ("PASS captain").
- Skills (T121, `SKILLS.md` sections 3-5): `data/skills.gd` holds `ABILITIES` (the nine abilities' rows, moved out of
  `data/talents.gd` `TREES`, whose trees lost their ability row), `LESSONS` per class (level, gold; the level-1 lesson is
  known from the start; the level-10 abilities wait for T122), the nine `PASSIVES`, `RANKS` (120 and 400 points, the
  lesson's level + 2 and + 5, +10% and +20% to the main number) and `REFUSE` (another class's trainer's line).
  `skills.gd` (`main.skills`, saved to `user://skills.json`): `learned`, `points`, `ranks`, `marked` (kill power's
  ability, marked in the Training panel; T141: an ability row's `"power"` makes its power move strikes, not a doubled
  cast: Cleave's (and Reaper's) `{"strikes": 2, "gap": 0.15, "crit": 0.30}`, `use_ability` strikes once with the extra
  crit and leaves the rest in `strikes_due`, which `tick_strikes` (from `update_monsters`) lands on the foes still alive,
  each its own roll, floater, stones once and Deep Cut, with `fx.strike_again`'s crimson marks; dropped on death or
  `load_map`; `hero_roll`'s `more_crit`; T152: Salt Charm's `{"reach": 10, "spin": true}` stays doubled, `spin_hits` adds every
  live foe within 10 of the hero, each once at the charm's full number, no line of sight, Salt Shards' 60% dropped; `hero_cast`'s
  `spin` sets `spin_from` (the target's direction) and `update_hero` steps `facing` clockwise a Cast frame at a time
  (`spin_facing`), back on the target as the clip ends; `fx.salt_spin`: the Tithe ring turning once in `SPIN_TIME`
  (`rune_ring`'s `turn_t`), a crystal (`leap`, its `big` impact for the target) to each foe as his hand passes its
  direction, salt grains thrown out at the end); `knows`, `ability_ids()` (the HUD's rings, in lesson order), `marked_id`,
  `factor(id)` (the rank's bonus: `use_ability` multiplies damage, Iron Skin's and Ash Ward's time, Brine Mend's heal;
  `talents.thrall_mult` the Captain's share), `train(id, level)` (each cast that hits or takes effect earns its base
  cooldown; a rank-up emits `ranked`: a banner and the level-up sound), `learn(id, inv)`, `learn_free(level)`,
  `learn_all()` (Dev menu → Hero → Learn all), `teach`/`forget` (tests). `talents.gd` `has(<ability>)` asks it; an old
  `talents.json` holding an ability refunds every point and learns every lesson the level allows, free (`load_save`
  returns true; `main._ready` shows a banner). The trainers are `NPC_TYPES` `trainer_<class>` (`"train"`), recoloured
  sets: Brennick (`0`) in the smithy's open front, Wenna (`9`) by Chandler's door, Elowen (`;`) by Saltcooper's
  (`tools/town.py` `PEOPLE`); a tap (`train_npc_at`, `train_with`, `open_trainer`) walks the hero over and opens
  `train_ui.gd` (built like `shop_ui.gd`). The passives' hooks in `main.gd`: Heavy Hand `hero_hit_monster`
  (`abilities.strikes`), Hold the Line and Ashen Hide `damage_hero` (`abilities.ashen_t`), Spoils of War and Tithe of
  the Dead `kill_monster` (`m["dot_kill"]` from `tick_rot`), Flame Script and Far Burning `use_ability`/`hero_roll`
  (`spell`), Lingering Salt `m["rot_t"]` (`skills.dot_factor`), Brine Blood Brine Mend and potions
  (`skills.heal_factor`).
- T122, the level-10 abilities: `sunder` (one foe, 300%, double under 30% HP), `cinder_step` (`abilities.cinder_tile`: the free tile within 4 farthest from the nearest foe; `main.step_to`; the tile left is in `main.smoulders`, ticked by `tick_smoulders`) and `bitter_mark` (`m["mark_t"]`/`mark_more`/`mark_dps`; `hurt_monster` adds `mark_more` to every source, the crew's too; `tick_mark` the salt, `m["raw"]` marks a tick that is not raised again); `fx.gd` `sunder`/`cinder_step`/`bitter_mark` (rendered at T126, below). Test: `classes.gd`.
- T123, the talent trees (`SKILLS.md` section 5): `data/talents.gd` `TREES`, nine trees of four rows (`"row"`), row 2 a
  fork (`"fork": true`; `row_above`, `fork_of`); `talents.gd` `can_buy` is `opened` (a rank in the row above) and not
  `locked` (the fork's other half bought, until a Reset); `load_save` refunds ranks that no longer fit (`valid`); a getter per
  talent (`cleave_mult`, `rush_range`, `mend_time`, `raise_every`, ...). `talent_ui.gd` draws a fork side by side, the
  locked half dimmed. Monsters' damage over time is one list, `m["dots"]` (`kind`, `dps`, `t`, `acc`; `main.gd`
  `add_dot`/`has_dot`/`tick_dots`: Marsh Rot's rot, Deep Cut's bleed, Searing Mark's burn; Creeping Blight's `creep`);
  Burning Ground's floor joins Cinder Step's in `smoulders` (each with its `dot`); `throw_back` (Backdraft), `burn_ground`,
  `rekindle`; Cleave strikes `abilities.front_tiles` (the three in front) unless Wide Arc or Reaper; HP a level is the
  class's `hp_per_level` (`data/classes.gd`). Test: `classes.gd` `_t123`.
- T124, stones (`SKILLS.md` sections 6-7): `data/stones.gd` (the six, `grade` numbers by rough / cut / polished, `LEECH_CAP`,
  `SELF_BUFFS` take only a Hagstone, the Strike none, `POWER` kill power's double, `ELITE_STONE`; `kind_of`/`grade_of`/`amount`),
  18 items `<stone>_<grade>` in `data/items.gd` (`slot: "stone"`, 40 / 120 / 300; `LOOT` rows `{"chance", "stone": grade}`;
  Den Mother's Fang `"leech"`), `data/monster_types.gd` `"resist"`. `skills.gd` `settings` (ring -> stone ids by socket;
  `sockets`, `stones_in`, `set_stone`/`take_out` with the bag, refused `in_combat`), saved in `skills.json`. `stones.gd`
  (`main.stones`): `on_hit(ring, m, dmg, power)` from the ability loop in `use_ability`, `hero_hit_monster` ("strike"), the
  crew's blows ("bind_drowned") and `tick_mark` (once a second); `on_cast` (the barrier; `absorb` first in `damage_hero`);
  poison and scorch are `add_dot` kinds (`add_dot` applies `resist`), `burst` from `kill_monster`, chill `m["chill"]`/
  `chill_t` through `slow()` (steps in `update_monsters`, bites in `resolve_tell`), freeze `stun_t` + `frozen_t`, `arc`
  (`fx.bolt`), `leech` (a bank refilled at the cap); the statuses tint the sprite's `self_modulate` (`tick_monster`), so
  feedback's flashes keep `modulate`. `hurt_monster` returns what it dealt. The talent panel's top row (`talent_ui.gd`
  `_stones`, `_tap`): each ring's sockets, a tap lists the bag's stones; the HUD's rings show theirs as cabochons.
  Icons: `tools/render_items.py --stones` (`STONES`, `GRADES`: a grade is size and finish in one fixed frame).
- `hud.gd` (T45) — the in-game HUD (stone and gold, built like the mock-up's `build_hud`): `main.update_ui` calls `hud.refresh()`; `rebuild_ability_row` calls `hud.rebuild_skills()`; `ability_buttons` is the HUD's id → ring Button map. T120: each ring shows its ability's rune, `ui/icon_<id>.png` (`tools/render_icons.py`), over 0.74 of the ring (the cooldown sweep's square), in place of its name (the name stays for an ability with no icon); the Talents panel keeps the names.
- Supply (T69): potions and tonics are carried (belt 20 each, `Inventory.BELT_MAX`/`TONIC_MAX`), never refilled by a map load or a death; Odric sells three salts (`salt_home`, `salt_day`, `salt_drift`; `Inventory.salts`, `SALT_MAX` 20) read from the HUD's Salts ring (`hud.salt_panel`; `main.use_salt`, 2 s `SALT_CAST`, a hit cancels). Death wakes you on Saltmere's plaza (`respawn_hero`). Dungeon maps carry `"mouth": [map, marker]`. The save keeps `map`/`tile` (`inv.where`); `main.resume_position` loads them after the start screen. `tools/tests/supply.gd`.
- Mana (T44): `main.gd` `hero_mp`/`max_mp()`; abilities cost `"mana"` (`data/talents.gd`); Mana Tonic (`inv.tonics`, key E).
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
- `tap_tip.gd` (owner request, 2026-12-11: "the first press bring up a floating description box and the second
  press activate it") — a stone-and-gold box (`ui/panel.png`) a panel adds as its last child; an option's handler
  calls `tip.tap(key, button, title, text, hint)`: the first tap shows it above the option and returns false, a
  second tap of the same option returns true (act). Used by the talent tree (`talent_ui.gd` `_talent`: talents are
  never disabled now, only dimmed, and a closed one says why, `why_not`), the stone picker and Reset, the Training
  panel's name, Learn and Mark (`train_ui.gd` `_read`/`_act`) and the HUD's salts (`hud.gd`); a tap on a panel's
  back or closing it hides the box. The bag and the shop already select then act; the HUD's rings and potions act
  at once (combat). `tools/tests/skills.gd` presses twice.
- T140: stones of one id share a bag slot: `inv.counts` runs beside `bag` (`count_at(i)`, `count_of(id)`, `has_room(id)`, `clear_bag()`; `add`/`remove`/`sell`/`buy_back`/`equip` move one at a time through `_stow`/`_take`; `bag` stays one id a slot), the save keeps `counts` and folds an old save's loose stones into stacks; the bag and shop draw the count in the slot's corner (`InventoryUI.count_mark`); `skills.set_stone` takes one from a stack.
- `inventory.gd` (bag/gear/gold/potions, buy/sell/prices, saved to
  `user://save.json`), `inventory_ui.gd` (bag panel), `shop_ui.gd` (trade
  panel: wares left, your bag right; same look as the bag).
- The merchant, Odric the Pedlar (`M` in `gen_world.py`), stands at the near
  end of his stall in the market at (37, 52) (T92; behind a stall its roof would
  hide him); his sprites are a Blender render
  (`render_chars.py merchant`: hood, long coat, pack, purse; T113: `gear_pack` a sagging pack in photographed leather with a flap, straps and a hessian roll, `photo_mat` a Poly Haven photo box-projected in the object's own coordinates; Idle + a beckoning
  "Attack" from the Interact clip).
- Scale and grounding rule: **everything is real size** (1.83 m = 88 px) and
  comes with its **true shadow rendered in Blender**; nothing is enlarged "to
  read better" (that made props look like toys floating over guessed shadows).
  `data/props.gd` (generated) holds `SUN` (shadow direction) and `ANCHORS`: the
  pixel of each 3D-rendered sprite that sits on the tile centre, and for
  `shadow_*`/`bldshadow_*` sprites also the scale they are stored at. Sprites
  with an anchor are never mirrored or guessed at; since T104 every prop has one (a placeholder PNG with
  none falls back to `PROP_BASE`). T104's `@haystack` (2 variants), `@scarecrow` (both 1.5x) and `@ship`
  (1x, the two wrecks on the south shore, run aground and heeled) are built in code from CC0 photos
  (`tinted_mat`: tint, grey, noise-masked stains, wear bands by height; `loft`, `rope_line`, `spar`, `straws`).
- Stored scales (T84): the slice's four houses (`LOOKS` in `render_buildings.py`) are rendered at
  `SCALE = 1.5` and drawn at 1/1.5, so they land 1:1 on the phone. Their `bld_<x>_<y>` entry in
  `data/props.gd` `ANCHORS` is `[x, y, scale]` (texture px of the footprint centre, stored scale);
  `place_buildings` passes it to `add_building`, which cuts a slice every `SLICE_W × s` texture px and
  draws it at 1/s. Buildings with no entry are 1×. Their `bldshadow_` stay at 1× (half size).
  The plaza's stalls and props (owner request after Gate 12b: `barrel`, `crates`, `goods`, `well`,
  `lamppost`, `stall3x1`, `stall1x3`; `"scale": SCALE` in `render_props3d.py`) are stored at 1.5× the
  same way: `main.gd` `sprite_scale(tex)` reads the anchor's third number, `build_prop` draws at 1/s,
  `place_structures` passes s to `add_building`; their `shadow_` stay 1×.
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
  grade, then (T94; off for good at Gate 13c: built from our own shots it changed the picture too little to see, its code out in PLAN's Later) one 256-colour palette: `tools/gen_palette.py <shot dir>` (median cut over our own shots) writes `tiles/palette_lut.png`, a 32³ cube as 1024×32 read with `texelFetch`; `main.gd` `preload`s it (T94b: an imported resource, never read as a file: an exported build holds no PNG; its committed `tiles/palette_lut.png.import` is lossless, `compress/mode=0`, kept by an exception in `.gitignore`; `tools/tests/palette.gd`) and `update_lights` feeds `inv.palette` (0 off, 1 on, 2 on with 4×4 Bayer dither; saved; Dev menu → Hero → Palette). Side by side: `tools/mockups/palette.png` (off, on, dither; market and Warrens). `water.gdshader` — water drift/shimmer; T96 (maps with `shore_calm`): shallows lighter and clearer over a sand bed near land, a foam line that laps in and out (strongest on the open sea, faint in the basin), read from `world.gd` `build_shore`'s shore field (per tile: tiles from the water line, how open the sea is; one RG8 texture, also read by `ground.gdshader` for a beach's wet band and swash, `"splat"` `"beach"`); `sea_past` runs the water mesh `SEA_PAST` (64) tiles on past a map edge that is sea; `"tide_line"` lays wrack and shingle (`gen_tiles.py tide`) along the wet band's top (`world.gd` `tide_line`).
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
  (`main.gd` `ferry_npc_at`, `ferry_with`, a branch in `decide_hero_action` like the quest-giver's) walks the hero to him;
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
  `RENDER_DRAFT=1` renders any script's draft at 8 samples (`render_device.samples`, PLAN's "A draft first").
- Rampart (T98, PLAN's "The rampart round the farm"): `render_rocks.py` `RAMPART` (`build_rampart`): a piece is a polyline
  through its tiles' centres; split stakes `PER_TILE` to a tile, every one alike (`stake`, the `SPLIT` section; the owner
  wanted "regular stakes"), in the houses' dark timber (`wood_image`: `render_buildings.py`'s `timber_dark`), lashed to two
  rails on a small grassed earth rampart (`BANK_H` 0.6 m) with a dry ditch on its outside (`DITCH_W`/`DITCH_D`; each
  spec's `ditch` sign: -1 behind, the north and west walls; +1 toward the camera, the east wall's own `rampart_ey2/ey4`,
  `rampart_end_e`, `rampart_gate_ey`), the ditch stopping at the gates; gates of the same stakes and rails (`GATE_H`
  squared posts, a plain lintel, the leaves swung wide, a lantern: `rocklantern_<id>_<n>` in `data/props.gd`, lit at night
  by `world.gd` `place_rocks`); a watch platform at each corner (`platform`). Its footprint by tile, `'o'` a gate's opening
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
- The dungeons' own monsters (T138): CDmir's CC0 models (`render_chars.py` `ANIMALS` `rat`, `squirrel`, `limule`,
  `mudeater`; `tiles/CREDITS.md`) through the `animal` stage, their old materials rebuilt on their own images (`"uv"`: the
  mesh's UV map), graded (`coat_grade` now skips a flat colour and grades a material shared by several meshes once, as `tint_materials` tints it once: five passes drew the mudeater near black; a `"tint"` goes on after the grade; `"rough"` the roughness, the limule's wet shell 0.18), the limule's and the
  mudeater's deaths made in code (`"fall"`: (axis, degrees, frames), the body rolled or toppled on the pivot and put back on
  the floor each frame); `CHAR_GREY=1` renders flat grey (the target panel), `CHAR_OUT` renders a draft outside
  `chars_raw` (which `pack_sprites.py` packs whole). `data/monster_types.gd`: `gnawer` the Ash Gnawer (the Deep Runs, with
  the Ashen Fox, which stays the floor's first kind for the Foxes' Hearth's elite), `cinder_gnawer` (the Cinder Galleries'
  toughest: the rat set at 1.2, ember tint), `chitter` the Marrow Chitter (the Ossuary, with Barrow Bones), `crawler` the
  Brine Crawler and `grubber` the Silt Grubber (the Crypts and the Nave, the Nave led by the grubber); a type's `"tell"` and
  `"sound"` (whose cry and death: `main.gd` `kill_monster`, `update_monsters`). The first floors keep their kinds;
  `gen_dungeon.py` `FLOORS` `"kinds"`/`"gauntlet"` (the guardian before `>` is the gauntlet's highest-HP kind).
  Owner (draft 4: "dull and low resolution"): `"super": 2` renders a set at 2x and `shrink`s each frame (Lanczos on
  premultiplied colour); such a set's strips and sheets keep full colour (`meta.json` `"full"`; `pack_sprites.py` cuts
  the rest to 256, which banded their shading). The rare versions (owner: "a rare/semi rare version of each slight larger
  with extra detail"): `rat_rare`, `squirrel_rare`, `limule_rare`, `mudeater_rare`, the same specs with `"growths"`
  (`growths`: bone spurs raked back along a bone chain, or barnacle crust, placed by rays cast at the posed body from
  above or behind and parented to their bones; `growth_mat`; `both_ways` mirrors the ones cast from behind to the front,
  `"avoid"` lets the rays pass through a bone group's faces), also on the plain Chitter and Grubber; the Chitter's
  `"thin"` draws its tail's flesh to the bone and `"glow_eyes"` lights its eyes; a type's `"elite_set"` is the set its elite draws
  (`main.gd`, beside `show_frame`), and `roll_elite` gives such an elite only `ELITE["rare_tint"]` of the gold tint.
  `floors.gd` `floor_kinds` (both sets packed), `data/gyms.gd` `gym_lineup` (every type, `dev_menu.gd`); shots `tools/tests/t138_shots.gd` (not in `run_all.sh`; `xvfb-run`,
  1920×1080; each floor's kinds 2 tiles from the hero, in his light, a rare one beside the normal).
- Every character at 2x (T149, owner at Gate 16: "Yes, all of them"): `render_char` (the human stage) takes `"super"` too;
  `render_chars.py` `TWO_X` sets it on the 15 town sets, the Drowned, Bones, `skeleton_rare` and the five animals
  (`python3 tools/render_chars.py t149` renders them; the heroes, weapons and figures follow, T150a-c); `shrink` ends
  in a light unsharp mask (`SHARPEN`, on premultiplied colour; Weatherby: "softer than 1x" in the game). `skeleton_rare`
  (Barrow Bones' `"elite_set"`): short spurs out of the spine from behind and knobs of bone on the spine and collarbones,
  the skull plain (draft 1's horns read as "a demon skeleton"). The many-tailed fox stays `fox.zip` (owner: "Keep
  fox.zip"; not a render, so no 2x and no rare Ashen Fox). The web copy imports every full-colour sheet in `sprites/`
  lossy WebP (`build.yml`, PNG colour type not 3), a third of its lossless size; a 256-colour sheet stays lossless.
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

## Art pipeline (all scripts in tools/, ignored by Godot via tools/.gdignore)
Rebuild order:
1. `gen_world.py` → `data/world_saltmere.gd` (80×80 layout from shapes).
   Placements after existing ones keep earlier spawns stable. Since T92 the town is
   `tools/town.py`, a hand-written list (every building a kit piece at its top-left tile,
   stalls, lamps, props, boats, people, the rampart, each with what it is for; the quay
   straight across the screen at x + y 96-99, the basin below): `stamp()` lays it over
   today's map, `gen_world.py` checks every step is reachable and writes the map's `KIT`
   table. `python3 tools/town.py` prints it with a rough camera check; place, run
   `gen_world.py`, run `town_preview.gd`, look, adjust.
2. `gen_tiles.py` → procedural textures/decals (water, hedges, decals, glows).
   `gen_noise.py` → `tiles/noise.png` (tileable noise for `ground.gdshader`).
   `gen_tiles.py tide` writes only T96's tide line, `decal_wrack_0-3` and `decal_shingle_0-2`.
3. `fetch_textures.py` → CC0 Poly Haven photo textures over the placeholders.
4. `gen_props.py` → the cave mouth (hand-drawn; T107 replaces it).
5. Blender (`pip install bpy`): `render_chars.py` (people/monsters →
   `tools/.cache/chars_raw`), `render_buildings.py` (→ `tiles/saltmere/bld_<x0>_<y0>.png`,
   re-run after moving buildings), `render_items.py` (→ `items/`),
   `render_props3d.py` (CC0 Poly Haven 3D models → `prop_*`, `shadow_*`,
   `decal_*` PNGs + `data/props.gd`: kegs, crates, goods, rocks, stumps, trees,
   pines, bushes, ground cover; `"@stall"`, `"@well"`, `"@lamppost"` are built
   in code. Each sprite is rendered three times: model, sun shadow, contact
   darkening. `--sheet out.png` writes a contact sheet for checking sizes.
   `"id:mesh_prefix"` picks one model out of a multi-variant file).
   `render_fx.py` (T117) → `fx/fx_<id>.png`, the abilities' effects as strips of frames: the game's camera, or
   top-down for what fx.gd lays flat, or level for the sigils; a light pass (emission on black, stored as alpha) and
   a solid pass (sun-lit, alpha); the owner's glyphs read from `tools/fx/` by parsing (`recorded`); `--only <ids>`,
   `--draft`, `--sheet out.png`. The Sellsword's 15 slots take ~1 min here at 32 samples; the Ashcaller's fire
   (volume noise, T118) is the slow part, see PLAN's table; the Saltbinder's 9 slots (T119, `SALTBINDER`) ~1 min.
   `render_buildings.py` uses the same sun and passes and also writes
   `bldshadow_*`. Trees take ~1.5 min each, all buildings ~12 min.
   The slice's houses (T81–T86): `PRESETS` `village_cottage`, `village_house`,
   `village_smithy` (and T85's `norse_cottage`, a mock-up only); `LOOKS` gives
   the four (no two alike); `SHARED` is T85's wear and parts (damp to 0.8 m,
   streaks, `cracks`, `moss`, door hood, lantern, shutters, sag, woodpile);
   `thatch_roof` is T86's cut edge, block ridge and spars, `roof_age` its moss
   on the lowest third; the walls are the `daub` texture (`village_textures`).
   Round them stand `render_props3d.py`'s `@woodpile`, `@handcart`, `@hurdle`
   and `@bench` (T87; Saltmere props `A U p t Y`).
   `gen_props.py` now only makes the cave mouth.
6. `pack_sprites.py` → `sprites/` + `data/sprites.gd` (fox.zip and
   renders: 8 directions, used anims only, cropped, ≤2048 px wide). Sets with
   no raw renders in `tools/.cache/chars_raw` keep their committed layout, so
   re-render only the characters you changed.
7. `gen_ui.py` → `ui/` (UI art in stone and gold, procedural ornaments;
   sizes match `tools/mockups/ui_preview.gd`). Fonts in `fonts/`
   (Marcellus SC, Spectral; OFL licences beside them).
   `render_icons.py` (T120, Blender) → `ui/icon_<id>.png`, the nine abilities' runes (owner: "rune art that shows pictorial representation of the ability"): each rune's strokes (`ICONS`) cut as a groove into a disc of dark stone (Poly Haven's `rock_face_03` photo and displacement) and inlaid with worn gold, one sun from the upper left, the groove's floor faintly lit in the class's colour; 224 px (2x the big ring's 111 px icon), ~5 s an icon at 64 samples; `--only <ids>`, `--sheet out.png` (each in the big and the small ring); `S(..., hollow=True)` cuts a stroke's inside deep and dark (the skull's sockets); the Drowned Captain's rune is `CAPTAIN_HAT` "patch" (an eyepatched skull over crossbones, the owner's pick at Gate 14; "tricorn" and "none" kept).

7. `gen_sounds.py` → `sounds/` beds, spot sounds and town effects (T40): CC0 OpenGameArt
   recordings made into seamless loops, plus bells, owls, the dungeon chant, the town's
   murmur and cave drips synthesised in code (numpy + scipy, ffmpeg). `python3
   tools/gen_sounds.py chant owl` rebuilds only those slots. Combat sounds (T39) were
   cut by hand and have no script.

Downloads cache in `tools/.cache/` (git-ignored). Credits: `tiles/CREDITS.md`,
`sounds/CREDITS.md`.

Rendering on a GPU (owner request, 2026-11-29): `tools/kaggle_render.py` runs one render command on
Kaggle's free GPU and pushes what changed to a new `kaggle-render-<date>-<time>` branch (its docstring
holds the owner's one-time setup and the cell they paste; check that branch, then open its pull request).
`RENDER_GPU=1` makes the render scripts use every GPU Blender finds (`tools/render_device.py`: OptiX, then
CUDA), the CPU otherwise. A rock variant is 95-97% Cycles time (`run_x4` 38 s, `tall_run_x4` 79 s on the
cloud's 4 cores, 2026-11-28), so a GPU should make it about 3-8x faster. Tested 2026-12-01: `boulder_a` on
Kaggle's T4 by OptiX in 4 minutes with the setup (bpy, the clone, the rock library), the same as the CPU's
render (0.06/255 apart, the same anchors), so a run's fixed cost is a few minutes: give Kaggle whole sets.
Where a render runs is a rule in PLAN.md's "A draft first": drafts here; a full set estimated over 20 minutes
here goes to Kaggle (its table holds one render's time here, by kind; each re-render card a "Full set" line).
Character sets are the exception (T114): the 30 hero sets took 709 min on Kaggle's T4s by OptiX, ~3x this cloud's
CPU (~10 min a set), since a 128 px frame is mostly Blender's per-frame work, not Cycles: render characters here.

## Hard-won gotchas
- Texture memory counts the screen (T132): the window's two buffers and the lighting pass's screen copy
  (mipmapped) are ~3.3 screens of RGBA8, 12 MB at CI's 1280×720, 26 MB at 1920×1080, ~35 MB on a 2400×1080
  phone. The ground array, the wall atlas and the decal atlas are made at run time, so they are RGBA8, never
  compressed (export templates can't compress): one 384 px ground layer is 0.75 MB.
- Isometric tile is 96×64; camera pitch = asin(64/96). Character scale: the
  1.83 m mannequin = 88 px tall (matches the hero). Directions are "000"–"315",
  clockwise from screen-up.
- Blender: colours are linear — convert sRGB with `c ** 2.2`; glTF rigs import
  with quaternions (set `rotation_mode = "XYZ"` before using Euler); clear
  objects, not the factory settings, between renders or materials vanish.
- Godot canvas shaders: fragment `COLOR` already includes the texture; meshes
  without vertex colours render transparent black — always give colours.
- Actor sprites change `centered` when animating: anything mirroring them
  (shadows) must copy it every frame.
- Poly Haven "dry_quiver_leaf" looks like pale tentacles at game scale; don't use it.
  White porcelain vases glare; cannon_01 fails to import; tree models have
  1–17 M polygons (pine_tree_01 takes 100 s just to load).
- Stylised low-poly characters (Quaternius's RPG pack, T41) read as
  deformed at real size: the head is too big at 88 px (owner, Gate 9: "a
  deformed boss"): characters need regular human proportions.
- Quaternius's free Universal Base Characters pack holds only the
  Superhero body: T52 took the Regular rig from an outfit file (Modular
  Character Outfits - Fantasy) with `Superhero_Male`'s head, hands and
  neck. Its bones are Unreal-named, not the Mannequin's: `render_chars.py`
  `retarget()` copies the UAL clips by each bone's turn in armature space.
- A stall roof must stop short of the table front or the high camera hides the goods.
- Fading whole trees when monsters stand behind them left the woods full of
  ghost trees; only the hero gets the see-through window (HP bars show monsters).
- Shader uniforms can't be named `mat2`/`mat3`/`mat4` (GLSL types).
- Blender: a `.blend` opened with `open_mainfile` keeps its own render settings: `fox.blend`'s 50% resolution drew
  T113's draft fox at half size in the frame's corner (feet ~80 px above where the game puts them); `render_chars.py`
  `setup_render` sets 100% (T113b).
- A spec edit belongs in the foreground, never inside a background render command: T138's draft 3 rendered the old
  specs because the edit's assert failed in a `&&`-less chain and the render ran on (its frames byte-identical to draft 2's).
- Blender: an object's `matrix_world` is stale until `bpy.context.view_layer.update()`; `render_chars.py`
  `attach()` reads it, so move an object, update, then attach (T113's pack first rendered at the hip).
- Cycles draws black where a ray crosses more than `transparent_max_bounces` (8) transparent surfaces: the fox's
  Appear (seven tails and the body dissolving through Transparent BSDFs) showed black blots where they overlap;
  `render_chars.py` `render_animal` sets 64 when it dissolves (T113b).
- Particle hair on an animal at sprite size (the boar is ~45 px) reads as a solid fin, and its length does not
  follow the model's units under a scaled rig (T113): fur is a photographed pile's grain (`coat_grade`'s `fur`).
- Hair (T113b, the fox's draft 8): Blender's particle `hair_length` is 4x `normal_factor` (one field: setting one
  overwrites the other), and a particle hair's radius is in the emitter's own scaled units (lengths are not); particle
  hair reads the emitter's UVs at its root, not its Generated or normal, so bake a coat's marks to the UVs
  (`render_chars.py` `bake_coat`); Cycles' denoiser smooths strands back into a solid tube (render hair without it).
- The blades (T113): `WEAPONS` entries with a `profile` are one swept mesh (`blade_mesh`: a ridge, thin edges,
  nicks; the fang's back serrated), `bronze_mat` (patina in patches, edges worn bright by the `edge` attribute)
  and `bone_mat` (Poly Haven has no bone scan: `lambis_shell`'s photo); the rusty blade and the sabre keep the old
  segments until they are re-rendered.
- No local arrays in shaders (`float x[8]`, `float[8](...)`): phone browsers'
  WebGL (ANGLE on Mali) rejects them and the whole shader draws nothing. Use
  vec4s. `web_errors.gd` (removed in T47,
  in git history) showed a phone browser's errors on screen: restore it
  if a web build draws wrong.
- `draw_polygon` calls never batch: build `ArrayMesh`es instead. Mixed small
  textures break batching: atlas them (decals/glows do).
- Poly Haven's API rejects default Python user agents; `tools/polyhaven.py`
  sends a generic one. OpenGameArt, Poly Haven, quaternius.com,
  quaternius.itch.io and itch.io are allowed in the `mir-reborn-v2` cloud
  environment. A free itch.io download (T52): the page's `csrf_token`, POST
  `<page>/download_url`, GET that link, then POST `<page>/file/<upload id>?source=view_game`
  (under the game's page, not the site root; the download page writes its attributes in any
  order). itch.io answers 429 to bursts: one request at a time. T114: `tools/itch.py` `download` does all this;
  `render_chars.py` `fetch_quaternius` fetches the two Quaternius packs into `tools/.cache/q_ubc` and `q_mco` when a set
  needs them (~25 s), so a fresh clone and the Kaggle page render characters (their glTF names two normal maps the pack
  ships under other names, `*_Normal_png.png`: Blender's "Failed to load 2 image files" is harmless).
- Buildings: connected tiles of H/n (house) or L (lighthouse) form one
  building; buildings must not touch or they merge.
- Textures import VRAM-compressed by default (`[importer_defaults]` in
  project.godot); `.import` and `.uid` files are git-ignored.
- An exported build (itch.io, the APK) holds only the imported version of a PNG (any
  imported file), never the file itself: `FileAccess`/`Image.load_from_file` on `res://`
  finds it in the editor and the tests and nothing on the phone (T94's palette lookup never
  loaded there; Gate 13b, T94b). Load imported files with `load`/`preload`; one that must
  stay exact gets a committed lossless `.import`.

## Ideas not yet done
Look, next steps (owner's references: Path of Exile's lush ruins and long sun
shadows; a dense pre-rendered Asian-MMO market town): more stall types (fish, cloth, a forge with fire), Warrens clutter
(rubble, bones in 3D). The mannequins are gone (Milestone 13): at Gate 12
the heroes, townsfolk, Bones and Drowned all passed. At Gate 12b the
plaza's ground and ragged borders passed (T82–T82b: true-size photos with
the sun baked in), and the 1.5× houses looked no sharper on the phone than
the 1× sprites round them. At Gate 12d the houses passed (T88's faded
whitewash and few cracks, T89's L-shaped townhouses), and with them the
plaza and the slice: art anywhere may be `final` now, held to the slice's
look; PLAN's T90 lights the three door lanterns at night.
The people stay 1× (Gate 12c); the plaza's stalls and props stay at 1.5×.
Photos go in at their real size
(Poly Haven's API lists `dimensions` in mm; a tile's edge is 1.05 m).
The owner tested the ground shader on their phone:
runs well in the APK, and the web build draws it since T42 (Gate 9); the life-size trees and
rendered shadows still need a phone check.

Game ideas and their order live in PLAN.md (the v0.1 box and Later), not
here.
