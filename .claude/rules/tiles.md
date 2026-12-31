---
paths:
  - "tools/tile_check.py"
  - "tools/tests/tile_shots.gd"
  - ".claude/agents/joiner.md"
  - "data/interiors.gd"
---

# The Joiner (owner request, 2026-12-21): does anything give the tile grid away?

- Owner: "anything that points too heavily to the tiled nature of the game. The walls of the buildings being exactly a
  tile wide are a perfect example." Weatherby missed them: that review sees sheets of new art, and a room's walls are
  no sheet but blocks drawn at run time (`world.gd` `WallBlock`, a cube that always fills its tile).
- `tools/tile_check.py` (a script, under a second, no Godot) reads the maps' data: `thick` (walls of whole-tile blocks,
  1.05 m; and every rock cube, inland and border apart), `twin` (the same picture next to itself in a run of kit pieces, or A B A B), `even` (one kind of thing at
  one spacing, 5+ in a line), `ruled` (a cave's edge dead straight 14+ tiles), `centre` (loose props all on tile
  centres), `marks` (whole-tile diamonds drawn in play). It lists and never fails.
  `--against <rev>` counts the rock cubes before and now, and those on tiles that had none: a total can fall while they spread.
- The agent `joiner` judges shots: size, rhythm, block, joint, line, marks. Make them with `tools/tests/tile_shots.gd`
  (its header has the command; `SHOTS="$(python3 tools/tile_check.py --spots)"` for the script's worst places; it is
  not in `run_all.sh`).

## The ladder (cheapest rung first)

1. Data: another variant in the run (`<id>:<n>`), a prop moved a tile, an edge jogged. 0 MB.
2. Drawing: a nudge off the tile's centre or a thinner block drawn inside its tile, the tile staying solid. 0 MB. (A
   wall thinned this way gets `"thick": <metres>` in its block, which the script reads.)
3. Cover: existing decals, props or moss over a joint. 0 MB, a few draw calls at most.
4. A new variant of a piece, or a rendered piece in place of blocks: last (memory, an art card).

## Baseline (2026-12-21): what was there before the Joiner

- `thick`: Saltmere OUT, 1,275 rock cubes inland and 1,021 in the border (T172's land, 2026-12-23): T174 and T175 take them out. The script
  skipped every rock block until then, so 1,169 new ones passed it. For buildings, PASS since T167 (`tools/mockups/t167_draft.png`): each building's own wall, by what it
  is built of (`data/interiors.gd` `WALLS`; owner: one number is not right for all). It was
  the Tarred Gull and all eight rooms at 1.05 m (`tile_rooms.png`).
- `twin`: 10 runs, the rampart's x2 / x4 / x2 / x4 at (127, 198) and the dungeons' walls (`gen_dungeon.py` keeps a
  piece from standing next to itself, not two from taking turns).
  T191: 3 left in the dungeons (it was 8): `warrens_2` (57, 65), `hollow_2` (129, 124), `hollow_3` (95, 64).
- `ruled`: `warrens_3` 14 edges, up to 38 tiles; `warrens` 1, `warrens_den` 1 (T191: one left, `warrens_3` (118, 121), 16 tiles). The Hollow Deep's halls were built: not
  counted.
- `centre`: Saltmere's 745 trees, bushes and stones (`world.gd` `build_prop`).
- `marks`: the tap target's yellow diamond, the boss's cast tiles, the strike flash. They tell the player something;
  whether they stay is the owner's choice. The door markers went at T168 (owner: "No glow, no hint at entrance";
  `tools/mockups/t168_draft.png`).
- `even`: none.
- Seen only in shots (the agent's first review, 2026-12-21: REVISE): in the rooms, timber posts and windows on one beat
  and the same pale stone in the wall tops every ~3 tiles; the rampart's bank ruler-straight at its foot, its mossy caps
  and root lines coming back at even spacing; the portals' nested diamonds at the doors (gone at T168).
