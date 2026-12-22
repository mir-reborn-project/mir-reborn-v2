| 2026-12-22 | Owner request: the seam sweep's four small fixes | DONE | ~45; ≥61.1M tokens (5.7M new), 108 steps, Opus, helpers 34.9M | all 35 tests pass here; CI on the pull request | The black holes at the bridges and rocks (ground.gdshader), most black gaps over the moor's crag blocks (world.gd skirt), the black heather (its leaf cut-out was never fetched) and the 32 stray crag cubes (gen_world.py) are fixed; art lead PASS, Geographer PASS, draw calls and texture memory as before. |

Parking lot:
- Leaf cut-outs (art, small a model): Poly Haven ships the cut-out as its own map and the renders never fetch it, so grass_medium_02 and any other leaf card with a black ground draws dark round its leaves; render_rocks.py uses wild_rooibos_bush too. render_props3d.py CUTOUT takes one model at a time (.claude/rules/art.md).
- The thin black tears between a plank bridge's deck and the water are still there: they go with the bridges' own card (plan/seam_sweep.md 6).
