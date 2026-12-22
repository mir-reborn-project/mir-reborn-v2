| 2026-12-22 | Owner request: the seam sweep of Saltmere before Gate 17 | DONE | ~135; ≥52.5M tokens (5.5M new), 76 steps, Opus, helpers 34.8M | no CI (.md and tools/ only) | Every part of Saltmere photographed and judged twice, nothing in the game changed: 223 faults real of 233, sorted into 18 causes with the cheapest fix for each in plan/seam_sweep.md, the ten worst and a map in tools/mockups/. |

Parking lot:
- plan/seam_sweep.md, black holes in the ground (severity 1, small, tried in a scratch copy, never tested): ground.gdshader paints black where its wandering lookup lands in planks or under a block; tools/seam_sweep/tried.patch falls back to the straight lookup, and clears many of the slits in the cliffs too.
- plan/seam_sweep.md, cliff faces (severity 1, small, tried in a scratch copy, never tested): world.gd skirt stops at the block tile's own height, not where the block is drawn (piece_lift); the same patch.
- plan/seam_sweep.md, black heather (severity 1, small): decal_heather_0.png is nearly black (mean 22, the others 63 and 72); re-render it lighter in render_props3d.py, then gen_baked.gd.
- plan/seam_sweep.md, rock blocks (severity 1, small): 32 stray crag clumps of six tiles or fewer stand as lone cubes, one inside the town at 148:210; take them out in gen_world.py (T129b moves two).
- plan/seam_sweep.md, rock blocks and cliff faces (severity 1, a card or two, for Gate 17): the province's crags in the rendered rock kit, in Later since T93e, is the biggest single gain.
- plan/seam_sweep.md, the world's edge (severity 1, a card, for Gate 17): the land stops in pure black on its west, north and east sides; carry it on past the edge as sea_past does the sea.
- plan/seam_sweep.md, broken streams (severity 1, small to a card): 57 water tiles meet the next only at a corner, and the Salt climbs 1.5 m between y 74 and 83; geo_check.py checks neither.
- plan/seam_sweep.md, trees on discs (severity 1, a small art card): prop_tree_1 and prop_tree_2 carry a slab of scanned ground at the foot.
