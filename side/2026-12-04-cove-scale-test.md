| Date | Task | Status | Tool calls | CI | Notes |
|---|---|---|---|---|---|
| 2026-12-04 | Owner request: `gym_cove`, a north-Cornish coast at Mir's scale (a test map, sketch) | DONE | ~40 | see the pull request | Asked after a chat on recreating Cornwall's north coast with tin mines: sea cliffs, a cove, a wooded stream valley and three tiers of tall faces to a moor with tors, all from today's rock kit, no new art (`tools/gym_cove.py` chains the pieces by their joins, floods the sea behind the shore faces, checks every tier is reached by a flight; `tools/tests/cove_preview.gd` shoots `tools/mockups/cove_test.jpg`). Dev menu → Go → "Cove (scale test)" to walk it. Heath left out (its placeholder reads orange); the stream is two tiles of water, which the shore shader widens to a river. |

Parking lot:
- North-Cornish coast (owner, 2026-12-04, after `gym_cove`): if the scale passes, a gate decides whether Saltmere's province takes the coast (cliffs and coves for today's beach, the ridge and the scarp as tiers of the rock kit, Ember's heath as a tin-mining country: engine houses, spoil, adits, a rust-red stream); needs the rock kit to pass first (Later).
