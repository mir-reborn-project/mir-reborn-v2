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

## Log

Older rows are in `PLAN_ARCHIVE.md`.

| Date | Task | Status | Tool calls | CI | Notes |
|---|---|---|---|---|---|
| 2026-12-18 | GATE 16b | DONE | ~45 | No check (docs and tools/session.py only); no Godot run (no game code) | Top model; no play notes, so three rounds of tap questions: the floors and the 2x characters pass, heights wait for v0.2 with the Deep Runs flattened (T154), the sailors' leap gets a rendered Leap clip and fixed-size leaps (T155, T156), Salt Charm's power move a rendered Catherine wheel of salt (T157), Cleave's power move marks that linger (T158), the leash's walk home stays, a seams pass goes to Later after Gate 17, v0.1 not timed; usage since Gate 16: the art cards T143-T146 ~506 calls of 330, the code cards T142 and T147 ~140 of 130, the side cards T149-T153 ~283 of 235; the Parking lot cleared, T142-T153 and their Log rows archived, T107's stopped branch added to STALE. |
| 2026-12-18 | T147 A floor that falls to its way down (a test) | DONE | ~66 of 70 | run 570 green (all 32 tests; locally too) | The Deep Runs fall 5 m from < to > (rooms flat, ramps between, walls in runs of 2 stepped on a ramp, gym_slope first): the stepped walls read, the fall itself does not (~2 px a tile); Surveyor REVISE fixed in draft 2. |
| 2026-12-18 | T146 Light and mood below ground | DONE | ~84 of 70 | CI run 568 green (budget recorded: worst 307 draw calls, 72 MB) | The rendered iron sconce at every torch (owner: "Bigger", 2x; Weatherby REVISE on drafts 1 and 2, owner: "Render with fixes", filed HELD), a warm pool past full light round each flame, each floor's light its own, the way down lit, shimmer, drips, motes and mist (air.gd). |
| 2026-12-18 | T145 More landmark rooms | DONE | ~125 of 80 | CI run 566 green | Nine more landmark rooms (fourteen, two or more a floor) from T143's and T144's pieces plus four one-offs (dig tools, smelter, bell, altar) and the opened chest; the Hearth's fire and the Fallen Gallery's collapse made to read; the Surveyor REVISE on layout 1 (fixed), Weatherby REVISE on drafts 1 and 2 (fixed), owner Yes to the target and to draft 2. |
