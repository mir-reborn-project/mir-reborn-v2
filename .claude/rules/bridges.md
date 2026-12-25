---
paths:
  - "tools/render_bridges.py"
  - "tools/bridge_sheet.py"
  - "tools/province_base.py"
  - "tools/gen_world.py"
  - "tools/crossings.py"
  - "tools/gym_{hills,cove,blend}.py"
  - "elevation.gd"
  - "water.gdshader"
---

# Bridges and waterways (owner request, 2026-12-22)

- Owner: "concept art for some bridges ... water width various sizes and gorge depths not complete so this art will be for
  more accurate topography in future", then "This needs to be available for other sessions when bridges and waterways are
  developed". The clapper, the logs (T178), the packhorse and the trestle (T179) are laid in the game (below); the rest are concepts. Look at `tools/mockups/bridges.jpg` (every bridge over a
  section with its measures) before shaping a river, a gorge or a crossing; `tools/mockups/bridge_<id>.jpg` is each at full
  size. Owner, Gate 17 (2026-12-23): "The small ones" come into v0.1: `clapper` and `logs` (T178), `packhorse` and `trestle`
  (T179), their crossings shaped by T172. The other four wait for v0.2 (`plan/later.md`): don't build them before.

## The eight, and the land each needs

`BRIDGES` in `tools/render_bridges.py` is the source (plain data, importable without Blender). Tiles are 1.05 m.

| id | bridge | rim to rim | water | drop | deck | could stand at |
|---|---|---|---|---|---|---|
| `clapper` | stone slabs on stacked piers | 5 | 2.5 | 0.6 m | 2 | (82, 143) west track, Oak Brook |
| `logs` | barked logs, split-log deck | 6 | 3.5 | 1.4 m | 2 | (161, 126) gibbet crossroads, Millburn |
| `packhorse` | one humped arch | 8 | 5 | 1.6 m | 2 | (167, 159) meadows, the Salt |
| `trestle` | timber on five rows of piles | 12 | 9 | 1.5 m | 3 | (178, 228) coast road, the Salt |
| `threearch` | three arches, cutwaters | 16 | 13 | 2.2 m | 3 | (178, 232) below the coast road, the Salt |
| `mended` | broken arch, logs and rope | 8 | 3 | 5.5 m | 2 | (87, 130) the Downs' scarp, Oak Brook |
| `rope` | planks on rope | 12 | 4 | 9 m | 2 | (146, 51) the Salt's gorge; TURN it |
| `viaduct` | two arches on a tall pier | 16 | 5 | 12 m | 3 | (141, 33) Hollow track, gorge's head |

- `python3 tools/render_bridges.py --sites` (a second, no Blender) prints today's water and rise at each spot beside what
  the bridge needs, and today's plank crossings (`+`). Run it before and after changing a river. It flags `TURN` (the river
  runs along the bridge as drawn) and `WATER BEHIND` a bank (a bridge there leads nowhere: the first three-arch spot,
  (171, 238), was a 2-tile spit with the sea behind it).
- T172 cut the land for v0.1's four (`CROSSINGS` in `province_base.py`: the middle, rim, drop, deck; level flat rims 3 tiles back,
  no pool behind them, no tree within 8 tiles down-screen). Measured after it: `clapper` 2.8 tiles of water and rims 0.7 m over
  it, `logs` 3.8 and 1.5 / 1.2, `packhorse` 5.0 and 1.7 / 1.3, `trestle` 9.0 and 1.5 / 1.2; no `TURN`, no `WATER BEHIND`. The trestle and
  `threearch` moved 7 tiles east with the Salt: the town's stamp is flat at 0 m to x 167, so no rim 1.5 m up fits beside it.
  `mended`, `rope` and `viaduct` still need new relief (v0.2).
- The rivers are `RIVERS` in `tools/province_base.py`: `w` the water's radius (tiles) at the source and the end, `floor`
  the valley floor's half-width, `wall` how steep the sides may be, `bed` the source's height; the bank is the 0.4 m lip in
  `V`. The roads that cross them are `ROADS`; a road over water becomes planks (`bridge`), which `gen_world.py` ramps from
  bank to bank. A river wider at one crossing has a `wide` entry
  ((x, y, the water's radius, half the length it holds)); its depth there is `cut`.

## A bridge in the game (T178, T179)

- **The piece:** `PIECES` in `tools/render_bridges.py` (`bridge_clapper_x/_y`, `bridge_logs_x/_y`: which bridge, which way the road runs,
  tiles of water, bank tiles far and near, depth, how high its deck stands over the rims, looks). `--pieces --work <dir> [id or id:n]` renders
  (`RENDER_DRAFT=1` 8 samples), each look into `<dir>`; `--file --work <dir>` writes `data/props.gd` once, so looks can render side by side.
  The land and water it was built for are held out (`section`), so the map's own bank and river show; its shadow is in the picture.
- **Three tiles across, every one** (`DECK`; the owner, 2026-12-24: "Make them all slightly wider i want to introduce cart traffic layer"):
  the concepts stay as they were (two), the pieces add a slab, a trunk and a trestle leg for the third. The roads are three wide too, so set a
  crossing's rows on its road's. ~3.15 m clear: a cart of two tiles and one on foot
  beside it, never two carts (the Parking lot's "Cart widths"). Nothing drives over them yet.
- Three pictures at most: the deck, and its rails or parapets `_far` and `_near`. `rockfoot_<id>` is all `p`, `rockdeck_<id>` is [way, height
  over the rims], and for a hump [.., [metres over the rims every half tile, far end to near]] (T179, `walk`).
- **The land:** `tools/crossings.py` `AT` lists each crossing (its far rim's tile, piece, look, why). `gen_world.py` calls `cut` (straight water
  under the deck, road rims, nothing standing close), `level` (one level of water; the near bank climbs `CAP_M` a tile, so 1.2 m needs two near
  tiles) and `check`. While it runs a deck tile is `+` (a way across, to every step there); `written` makes it `~` in the rows, and the heights
  under it are the river's bed.
- **The game:** `world.gd` `place_rocks` hands a deck to `elevation.gd` `add_deck`; `over(g)` is where whoever stands at g is drawn (`lift(g)`
  stays the ground's), one tile past each end the step up. The ground and water meshes add back `over`, never `lift`, or they rise with the
  deck. `screen_to_grid` asks the decks first. `lay_deck`: the deck in `deck_root` (over the ground, under every shadow, so his falls on it),
  rails in columns among the actors, sorted on the deck's edge lines. `rocks.gd` `check_bridges` walks and taps every one.
- **T179, the arch and the trestle:** no `+` crosses water now but the mill's footbridge and the harbour's timber. A piece's own shape is in its
  `PIECES` row (`OWN`: `over`, `ease`, `spring`, `arch`, `wall`; `sit`, `gap`, `ashore`), so the concepts stay as they were.
  - A hump: `elevation.gd` `add_deck` takes the row, `deck_metres` reads it, `deck_tile` finds a tap by halving along it; toward the camera it
    rises `CAP_M` a tile at most (`walk` asserts it). Its steep far bank left the arch's foot in a point in the air: it springs from a short pier in the water.
  - A near wall under 0.8 m hides only his boots' tips, so he seems to stand on it (the Caulker). The arch's whole down-screen face is in `_near`
    with the parapet: with the parapet alone, a big carcass lay on the arch.
  - Rails sort past anyone up to `RAIL_REACH` along (`world.gd` `lay_deck`), as wide as an elite fox; `rocks.gd` `check_rails` tries every deck with rails.
  - The bank tiles beside a railed deck's ends are shut (`crossings.py` `sides`, `place_rocks`), or paths cut the corner through a parapet's end;
    the trade road is laid after them (281 tiles, was 278). `BANK` caps how far a bank beside the water is eased, or `geo_check` finds new odd steps.
  - No plank is missing from a walked deck: he stood on air. Shots: `tools/tests/t179_shots.gd` (him on every tile of both).
- A crossing with hardly a bank (the heath path, the marsh) has its rims raised 0.6 m, not its water cut: `geo_check.py` `uphill` fails if the
  level under a deck breaks the river's fall.

## Rules for the land (from the camera; they hold for any bridge)

- **Depth hides water.** A metre of drop hides 0.75 tile of floor behind the near rim (`HIDE`): 5.5 m hides 4 tiles, 9 m 7,
  12 m 9. Keep a gorge wider than that, its river under the far wall.
- **The rims** stand level with each other, flat 3 tiles back and 1 tile wider than the deck each side; rim and water run
  straight for the deck plus 1 tile each side and wander again 3 tiles away.
- **The near wall is a piece, not heights**: `CAP_M` (0.6 m a tile toward +x or +y) folds anything steeper. The kit has no
  piece for a rim seen from behind; it must be made. The far wall can be the rock kit's faces (`rock_kit.md`).
- **~12 m is the limit**: a metre is 48 px of the 720 the view shows, so 9 m fills 60% of the screen, 12 m 80%.
- The sun comes from +y: a far wall facing +y (bridge along y) is lit, one facing +x (bridge along x) is in shade.

## Making one for the game (a card each)

- The concepts are whole scenes, not sprites. A game bridge is a kit piece (`render_rocks.py`'s passes, footprint and
  anchors: `rock_kit.md`), its deck walkable at a height, the hero drawn over the deck and behind the near parapet.
  `Site.b_<id>()` builds each bridge's geometry and can be reused. Then the usual reviews (`plan/art.md`).
- What the art lead sent back, so a piece needn't earn it again: masonry too even and clean, slabs like cushions, square
  "logs", timber ruler-straight, a gorge wall of one rock repeated on a smooth face.
- To draw a new size or turn one: change or add a `BRIDGES` row (`axis`, `rim`, `water`, `off`, `depth`, `deck`), then
  `--out <dir> --draft <id>` (~1 min on 4 cores with an empty cache; `pip install bpy`). Nothing else is needed: photos and
  plants download themselves. Run the first alone (parallel ones would build the same cache), then up to four at once with
  `BR_THREADS=1`; the full set is ~30 min. `--sheet` needs all eight in `<dir>`.
- `render_rocks.py` defines `stone_tint` twice (T144), so its `lay_face`, `lay_coping` and `quay_stair` raise TypeError;
  the bridges use their own `quarry()`. Fix that before reusing the quay's masonry.
