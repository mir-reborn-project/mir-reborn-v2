# The Parking lot and the Log

Only the main line and a gate review write this file (`python3 tools/session.py finish` does it); every other session writes a side record (`plan/sessions.md`). Moved word for word from PLAN.md on 2026-12-17.

## Parking lot (one line each; reviewed at gates)

Cleared at Gate 16b. Its lines went to cards or Later, or were closed:
- **To cards:**
  - T152's Cinder Step `step_to` (and Rekindle's) and the drift salt leaving `step_tw` drawing the hero on: T158;
  - T152's spin cut short when cast on the way to a tapped foe: T157;
  - `floors.gd` `walls_laid` asking the A* grid for tiles off the map (8 out-of-bounds errors): T154;
  - T149's Saltmere phone WARN (~84–92 MB): T151, as Gate 16 said.
- **To Later** (the seams pass, owner at Gate 16b: "seamlessly trying the assets into the map"): T143's and T144's
  repeating join stones; T143's spiky wall crest behind the set pieces; T144's hard vertical edge where two wall
  pieces overlap; T143's cold grey ash and bright ochre earth against the timber; T146's unshot fire over a near
  wall's top and dark bars round the see-through window; T146's boss chambers without the new look keys; T143's one
  fallen beam and T144's 7 niche walls of 16.
- **Closed:**
  - the leash's walk home (2026-12-16's fix): the owner, "Fair, keep it";
  - T149's rare Bones unseen in `t138_shots.gd`, and the web copy's lossy WebP at 0.7: the 2x sets pass ("Pass,
    loads fine");
  - the split (owner, 2026-12-17), judged here: the main line since it, T145 ~125 of 80 (1.6x), T146 ~84 of 70
    (1.2x), T147 ~66 of 70 (0.9x), against T111+'s 1.57x; no session since has had to merge a conflict in PLAN.md.
    It stays. The one branch left unmerged on purpose that was not in `STALE` (T107's stopped draft) is added;
  - T142's dark way down on three floors, T143's unlit bridges and beam, T144's near-black Nave and Crypts, T145's
    warm shaft of daylight: T146's light, passed with the floors;
  - T142's gauntlet on a hero arriving at the room of `>`: the design (the most monsters at the way down; kiting
    passed at Gate 16);
  - T142 GREW, T143's and T144's Quartermaster lines: T146's run 568 recorded the worst at 307 draw calls and 72
    MB, under budget; the load passes on the phone;
  - T150a's `Legacy/Exports` fallback: used by T150b and T150c, done;
  - T146's two duplicated lines: once each, above.

Since Gate 16b:
- Owner (T157's target, "All his salt"): the Saltbinder's other salt pale turquoise too: fx_shards and fx_salt_ring (perhaps fx_salt_glyph and fx_crust) re-rendered with render_fx.py's WHEEL_SALT.
- tools/tests/fx.gd: its foes are set to 100000 HP without maxhp, so their HP bars stretch across every shot (T157's scratch shots set both).
- Quartermaster (run 584): Saltmere's areas WARN on a phone, ~84-93 MB of 100 (unchanged by T157).
- T151: the town and night plaza ~80.2 MB on a 2400x1080 phone (0.2 MB over the WARN line); the ground array's 384 px layers import at 512 (2 MB, not 1.1); the town's sheets kept in the dungeons are not in tex_cache (cleared each load): find their holder.
- T151: tiles/baked/ (derived bakes) is not skipped by style_check.py and style_review.py; style_board.py's No row still names cave_mouth (gen_props.py regenerates it).
- T115 (Surveyor): the province's thick `^` masses (the ridge, and the valley's crag bands where they meet it) draw black tops that read as holes; the rock kit's coming to the province should give them lids.
- T116 (Surveyor): the mill's yard is walled on its south and west by T115's crag band (the way in only by the footbridge); the province's ^ masses read as walls with black tops (T115's note).
- T116: at midnight the mill's east side and wheel are near black; the lamp by the footbridge lights the way in, not the wheel.
- gym_hills and gym_blend show huge soft dark tree-shaped patches on flat ground, before and after T161: not elevation.gd's slope shade; find their cause before T162.
- T104b: a rendered set of brackish shore plants (marram, sea thrift, sea purslane) for the beach's edge in place of the heath's tufts and the marsh's rushes (owner, draft 3: "can go for more scope down the line"); the art lead saw the east wreck's tufts repeat a little.
- T104b: monsters and the hero up-screen of a wreck's hull draw over her deck (the 12 m ship sorts by her one anchor tile; seen with the foxes at the Grey Margaret).
- Quartermaster at T104b (run 609): the town and night plazas WARN, ~80 MB on a 2400x1080 phone (unchanged by T104b; ~0.2 MB over since T151).
- The mill's walk on the base is 141 tiles (25 s); T115's 165 ± 15 would put it under the north crags: the owner's word at T166's start.
- T166: geo_check colour stays OUT (grass C* 42, heath 46, frostgrass 28): a re-grade of the three photos in place and gen_baked.gd (rung 2), the Geographer's point 3.
- T166: check_pads lists Saltmere's ~1,365 crag blocks (a face is uneven by nature); every rendered piece is on a pad. Count blocks out of it, or the faces become skirts and rock pieces (T163).
- T166: PR #277 (T162, heights on the banded land) is HELD and folded into T166: close it unmerged.
- T163 (run 615): the town plaza and night plaza WARN at ~80 MB on a phone, unchanged from T166; the coast moved draw calls by -6 to +3.
- fetch_textures.py's grass, heath and frostgrass tints are the old grade: re-running it undoes T164's re-grade (world.md)

## Log

Older rows are in `PLAN_ARCHIVE.md`.

| Date | Task | Status | Tool calls | CI | Notes |
|---|---|---|---|---|---|
| 2026-12-21 | T164 The Geographer's fixes | DONE | ~54 of 50 | run 617 green | geo_check beach, bank, causes, colour now PASS (straight OUT on 9: 7 at the sea's edge, T163's cliff line and the town's landing and island, 2 the Downs' 1-2 wide burn, whose jog the Geographer sent back); Weatherby PASS on the re-graded grass, heath, frostgrass; the Geographer REVISE on draft 1 (no bank widened in draft 2); owner to judge the draft |
| 2026-12-21 | T163 A north-Cornish coast | STOPPED | ~110 of 80 | CI run 615 green | Draft 1 used the card's 80-call budget (about 100 calls); the Surveyor and the Geographer both answered REVISE, and the draft-2 fixes (a jogged east cliff with rubble, a scree fringe on the tops, a knoll and clitter under the east tor, the path down to the West Burn read clearly, no rust heath round the wrecks) are left for the gate to resize. Four chains of shore faces (32 pieces) with the land rising from their tops, tors, stacks and a path down to the West Burn's cove, wreck beaches kept to the coves' low ground (BEACH_H 2.5); departures: geo_check.py reads rock footprints and tools/tests/t163_shots.gd was added. |
| 2026-12-21 | T166 Saltmere's base: the land first | DONE | ~82 of 90 | run 613 green | Saltmere rebuilt on province_base.py's base with its heights written (0-62 m, every piece on a flat pad, no fold), the mouths, mill and landmarks on their sites, banks 99%; Surveyor and Geographer REVISE on draft 1, fixed in draft 2 (tools/mockups/t166_draft.png). |
| 2026-12-21 | Owner request: the province's base (planning) | DONE | ~45 | No check (plans, cards and tools/ only) | The Geographer judged the whole map (REVISE: ruled bands, sourceless rivers, the mill at its stream's source), tools/province_base.py draws Saltmere land first from its proposal (PASS as a base), and T166 rebuilds the province on it with its heights, T162 HELD into it. |
| 2026-12-21 | T104b The wrecks' sand, blended into the ground | DONE | ~130 of 30 | CI run 609 green (605 before merging main) | Three draft rounds (art lead PASS on each): the wrecks lie at the water's edge on a beach widened ~11 tiles round each, the seaward half under each hull sea and the landward half solid sand (']', a one-line legend hook in data/maps.gd), the ship's heap held out to its wet rings, and (owner, draft 2) a band of the game's own tufts and rushes where any beach meets grass outside the town (world.gd beach_edge); owner on draft 3: "Much better, can go for more scope down the line." |
| 2026-12-21 | T161 Heights' open points, fixed on the test maps | DONE | ~82 of 70 | run 604 green (all tests pass; also run locally) | Skirts of rock_side under raised near edges, steep faces' photos laid flat on the screen with wandering rows, the shade floor 0.62, blocks/buildings/structures at their pad's lift with a load-time pad check, pads under every prop and a hamlet in gym_blend; the Surveyor REVISE twice (draft 1: chevrons, fixed; draft 2: the faces' rows break into spikes, a steep scrap on gym_blend's moor), sent to the owner as the rule says; owner: "first soften T161's spiky faces", done (two slow waves, draft 3); a skirt at a block goes to the block's height, not 0 m (it would hang over the ground past it). |
| 2026-12-21 | Owner request: the Geographer ("a subagent/script that checks if the geography of our terrain can exist in the real world ... without ballooning texture memory") | DONE | ~32 | no CI (tools/ outside tests and .md only) | tools/geo_check.py (beach, bank, shore, causes, straight, colour; --png map in tools/mockups/geo_saltmere.png) and the agent geographer, with a fix ladder in world.md that costs 0 MB before any new ground photo; Saltmere's baseline: all OUT but the sea's shore (grass on sand along both beaches, the rivers 46% bank, grass C* 42); the heights and the coast brought next as T161-T164, the Geographer's fixes after them (owner). |
| 2026-12-19 | T116 The mill | DONE | ~125 of 80 | CI run 594 never started (Actions billing block); all 32 tests pass locally (interior's door lamps now 4, the mill's the fourth); budget read locally ±0, not recorded (the plazas' WARN as T151's) | The watermill at T115's site (render_buildings.py kit one-off mill: rubble storey, daub and timber, modelled clay pantiles, the 4 m wheel with launder and sluice), the weir (render_rocks.py weir) and the millstone, placed in gen_world.py with the yard's props; target approved, Weatherby and the Surveyor REVISE on draft 1 (fixed in draft 2), owner on draft 2: "Redder clay" and the wheel to the front corner, Yes on draft 3; filed HELD. |
| 2026-12-18 | Owner request: Cleave's power move always swings twice ("Always swing twice, just for show") | DONE | ~16 | CI run 592 never started (the Actions billing block: 'recent account payments have failed or your spending limit needs to be increased'); all 32 tests pass locally (Godot 4.7.2) | tick_strikes swings again even when the first strike killed every foe it struck (no damage, no marks, his facing kept; hero_cast takes no foes); power.gd checks a power Cleave that killed its foe still swings twice. |
| 2026-12-18 | Owner request: Cleave's power move swings twice ("Cleave still doesn't do a second animation") | DONE | ~34 | CI run 589 green (all 32 tests; also all pass locally) | The later strike replays the hero's Attack clip (main.gd tick_strikes, hero_cast, not while he walks) and Cleave's whole effect in crimson (fx.strike_again calls cleave, Reaper's turn and thunder too); power.gd checks the clip restarts, fx.gd's second-strike count holds; Cleave's text 'swings twice, half a second apart'; one shot (FX_ONLY=Cleave,Reaper at 0.3 and 0.62 s) shows the second sweep. |
| 2026-12-18 | T115 The river valley | DONE | ~68 of 60 | CI run 588 green; budget ±0 (the plazas' WARN as T151's) | One river from the sea past the east gate (a plank bridge on the coast road) up the east bank, through a gorge and up a walled green valley to the mill's site, 165 tiles (30 s) from the east gate and further from every other gate; Surveyor REVISE fixed in one round, owner: Yes, go ahead. |
| 2026-12-18 | T151 Room in Saltmere for the valley and the mill | DONE | ~55 of 50 | run 586 green | Saltmere's ground array, wall and decal atlases baked VRAM-compressed by tools/gen_baked.gd and release_cache fixed (its cast kept every texture): Saltmere's areas 56-59 MB on CI, 77-80 MB on a 2400x1080 phone, the town and night plaza ~0.2 MB over the 80 MB WARN line, so T116 budgets the mill against ~0 MB. |
| 2026-12-18 | T157 Salt Charm's power move: a Catherine wheel of salt | DONE | ~108 of 80 | run 584 green | Salt Charm's power move now a rendered Catherine wheel of pale turquoise salt (fx_salt_wheel) and a deep-blue burst with a flash (fx_salt_burst), the spin holding any swing; target approved with turquoise salt, art lead REVISE on draft 1 and PASS on draft 2, owner: "Yes, render it"; Quartermaster run 584 recorded (no texture growth: the strips load only on a Saltbinder's cast); 108 calls against 80 (draft rounds and CI waits). |
| 2026-12-18 | T158 Cleave's power move: marks that linger (side card) | DONE | ~25 of 25 | pending | Power move marks (both strikes) hold ~0.5 s via flash's new hold arg; Reaper bolt 0.5 s; step_to and drift salt kill step_tw. fx, classes, power tests pass locally. The image was not taken (the fx test wrote no sheet here). |
| 2026-12-18 | T155 The sailors' Leap clip (side card) | DONE | ~64 of 70 | CI run 577 green | The Leap keyed by hand on Bones' set (render_chars.py LEAP_KEYS: crouch, spring, tuck, land; two-bone IK legs; every frame grounded), 8 frames x 8 directions at 2x, target approved, art check PASS, Weatherby PASS on draft 1, owner 'Yes, render the full set'; beyond the card's files, tools/tests/t155_shots.gd (the draft's in-game shots) and a one-line fix in pack_sprites.py (it no longer read sprites.gd since T150b wrote ':={'); the eight sheets add ~450 kB lossless. |
| 2026-12-18 | Owner request: the power aura's cards (T159, T160) | DONE | ~30 | no check (.md only) | Wrote T159 (a rim of the power colour on the ready hero) and T160 (the trails: burnt steps, crimson lightning, brine and salt), placed before Gate 17. |
| 2026-12-18 | GATE 16b | DONE | ~45 | No check (docs and tools/session.py only); no Godot run (no game code) | Top model; no play notes, so three rounds of tap questions: the floors and the 2x characters pass, heights wait for v0.2 with the Deep Runs flattened (T154), the sailors' leap gets a rendered Leap clip and fixed-size leaps (T155, T156), Salt Charm's power move a rendered Catherine wheel of salt (T157), Cleave's power move marks that linger (T158), the leash's walk home stays, a seams pass goes to Later after Gate 17, v0.1 not timed; usage since Gate 16: the art cards T143-T146 ~506 calls of 330, the code cards T142 and T147 ~140 of 130, the side cards T149-T153 ~283 of 235; the Parking lot cleared, T142-T153 and their Log rows archived, T107's stopped branch added to STALE. |
| 2026-12-18 | T147 A floor that falls to its way down (a test) | DONE | ~66 of 70 | run 570 green (all 32 tests; locally too) | The Deep Runs fall 5 m from < to > (rooms flat, ramps between, walls in runs of 2 stepped on a ramp, gym_slope first): the stepped walls read, the fall itself does not (~2 px a tile); Surveyor REVISE fixed in draft 2. |
| 2026-12-18 | T146 Light and mood below ground | DONE | ~84 of 70 | CI run 568 green (budget recorded: worst 307 draw calls, 72 MB) | The rendered iron sconce at every torch (owner: "Bigger", 2x; Weatherby REVISE on drafts 1 and 2, owner: "Render with fixes", filed HELD), a warm pool past full light round each flame, each floor's light its own, the way down lit, shimmer, drips, motes and mist (air.gd). |
| 2026-12-18 | T145 More landmark rooms | DONE | ~125 of 80 | CI run 566 green | Nine more landmark rooms (fourteen, two or more a floor) from T143's and T144's pieces plus four one-offs (dig tools, smelter, bell, altar) and the opened chest; the Hearth's fire and the Fallen Gallery's collapse made to read; the Surveyor REVISE on layout 1 (fixed), Weatherby REVISE on drafts 1 and 2 (fixed), owner Yes to the target and to draft 2. |
