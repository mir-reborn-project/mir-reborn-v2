# The land's heights (owner, 2026-12-21: brought forward from v0.2)

What every card of this group shares.

Owner, 2026-12-21, on the Geographer's fixes waiting behind the heights: "Bring the 3d task next. It risks
having to re-do all the other stuff." So the land's heights and the coast they bring (Later's "Heights and a
north-Cornish coast", owner requests of 2026-12-04, parked for v0.2 at Gates 13d and 16b) go before every open
card, T104b's beach and the four ideas' trade road included: what is laid on the land after them is laid once.

- **What is there.** `elevation.gd` lifts a map with `"heights"` (two characters a tile, centimetres): every
  position by the height under it, each ground and water corner, shaded by its slope; a tap looks through the
  heights. Its test maps, Dev menu → Go: `gym_hills` (the land's own heights: sea cliffs, a cove, a valley, a moor
  25-35 m up), `gym_cove` (the coast from the rock kit alone), `gym_blend` (the two together, every rendered piece
  on a flat pad: its footprint and a tile round it at one height), `gym_slope` (T147). The rules it needs: tiles
  beside the sea at 0 m (the water mesh is flat there) and no rise toward +x or +y steeper than `CAP_M` (0.6 m a
  tile), or a slope facing away from the camera folds over the ground behind it. A rise toward -x or -y (a face
  toward the camera) has no cap. So a sea cliff is the rock kit's tall shore faces at the water with the land
  rising behind them (gym_blend's way), never the ground itself.
- **What stays.** The town (passed at Gate 13d) stays flat on its stamp, its buildings rendered for flat ground;
  the dungeons stay flat (Gate 16b: their falls are v0.2, T154); A* and what is walkable do not change with
  height; the routes the Surveyor passed still read.
- **Memory.** Heights are a string in the rows' file and a mesh's corners: 0 MB. No new ground photo (Saltmere
  holds all 12 of `SPLAT_MAX`; the Geographer's ladder, `world.md`). A new rock piece only where the kit has none,
  through Weatherby; the Quartermaster's numbers recorded at each card's end as usual.
- **Reviewers.** Each draft of land goes to the Surveyor (layout from the camera) and the Geographer (could it
  exist: `tools/geo_check.py`, the agent `geographer`) before the owner; art to Weatherby. Once each, as
  `plan/art.md` says.
- **The land first** (owner, 2026-12-21: "Lets work out a good base to put all of our set pieces on rather than retrofit
  upgrades into a grid like map"): T166 rebuilds Saltmere on `tools/province_base.py`'s base (one valley between the
  Downs and Ember's heath, every river from a real source, the set pieces on sites the land gives them) and writes its
  heights; T162 (heights on the banded land) is folded into it and HELD.
- **Parked still (v0.2):** Ember's heath as tin-mining country (engine houses, spoil, adits: new building
  kinds), the dungeons' falls.
