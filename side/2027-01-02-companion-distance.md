| 2027-01-02 | A companion with no way to the hero steps out beside him from 12 tiles, not 15 (owner request) | DONE | ~12 of 40; Opus | party.gd in its parts, party_fight and arms pass here; the whole suite is CI's | `LOST` 11. 39 walks of warrens_3 before and after: the longest behind 48 frames, then 28 (the limit is 60); such steps 9, then 21, none of them seen leaving. It does nothing for the Hollow, where 1 walk in 50 still goes over: nobody is shut in there. |

Parking lot:
- Companions are slower than their pace on a slow phone: `npcs.gd` drops what is left of a frame at every tile (the hero's own step was mended so on 2026-12-27). Carried over, in a trial, the Hollow's longest went from 86 to 93 frames behind to 26 in 36 walks. It is what still turns `party.gd` red by luck.
