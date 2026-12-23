# The land made clear (owner, Gate 17)

What T172-T176 and T163b share.

Owner, Gate 17, of the heights and the coast (T166, T163, T164): **"Better than flat but not exactly clear."** Asked what would make
them clearest, all four of the answers offered: real cliffs at each step, fewer and taller steps, light and shade, high land that
looks different. And the order: "The land" first, "since the mill's rocks and the seams depend on them".

- **Why it doesn't read** (measured on `data/world_saltmere.gd`, 2026-12-23): 46% of the land is a slope of 0.15-1.3 m a tile, too
  gentle to see as a rise and too steep to look flat; the real steps (the Ember scarp up to 12.4 m, the gorge 11 m, the Downs' south
  scarp 9.2 m) are drawn as one-tile cubes 2 m high with a stretched photo above them.
- **The order is the point.** T172 cuts the land to the rock kit's heights; T173 mends the kit; T174 lays it; T192 fills its gaps with
  the rivers' falls and rapids; T175 carries the land
  past the edge; T176 lights and colours it; T163b finishes the coast. Between T172 and T174 the scarps still show cubes:
  expected, but counted: each draft's
  brief and pull request give `python3 tools/tile_check.py --against origin/main`, and a card that puts cubes where none stood says so to
  the owner (T172 put 1,169; "A known fault is counted", `plan/art.md`).
- **The kit's heights** (`rock_kit.md`): a face is 2.66 m or 5.32 m (`tall_`), `step_down` goes from one to the other, and two tall
  tiers with a ledge between make 10.64 m. Runs are 2 or 4 tiles along x or y, corners 2 x 2, ends 2. No other height can be laid.
- **Heights' rules** (`elevation.gd`, `world.md`): the sea's edge at 0 m; no rise toward +x or +y over `CAP_M` (0.6 m a tile); every piece
  on a flat pad; the town flat on its stamp and unchanged; A* does not change with height. Ember's tin mines and the dungeons' falls stay
  in v0.2.
- **The sun is from grid +y** (`elevation.gd` `LIGHT`, and in every rendered sprite), so the south faces are lit and their shadows
  fall behind them, up-screen: a scarp cannot throw a shadow on the land below it. The owner was offered that at the gate; T176 does
  what the light can do instead. Don't turn the sun: every sprite in the game has it baked in.
- **Judged** as `group_seams.md` says, and by the Surveyor (does the rise read from the camera?), the Joiner (does it read as boxes or
  as the grid? every draft that lays or reshapes land, whether its card names it or not) and the Geographer
  (`tools/geo_check.py` keeps its PASS lines). The question for the owner on each draft: "Is it clear which land is high?"
