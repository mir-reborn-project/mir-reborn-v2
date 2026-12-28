# The seams pass (owner, Gates 16b and 17)

What every card of this pass shares. The land, water and mill cards read it too: most of the worst seams are theirs.

Owner, Gate 16b: "seamlessly trying the assets into the map in a more seamless manor. Maybe a script or agent that focuses
on only this." The standard, 2026-12-22: **"AAA seamlessness on a 20 year old art style."** Saltmere's faults are listed in
`plan/seam_sweep.md`: 223, by cause, each with its places. How a fix is judged (owner, Gate 17: "Same spots, before/after"):

- **Before.** The card's faults are photographed first from their own places, on the code the card starts from:
  `tools/seam_sweep/shoot.sh <name> "<id>:<x>,<y>;..."` (its README; zoom 1, noon, about 20 at a time). Pick the
  worst 12 or so of the card's faults, those on a walk from the plaza first; the list goes in the pull request.
- **After.** The same places from the same command. A place that moved with the land is shot where the same thing now stands,
  and the sheet says so.
- **The sheet**, `tools/mockups/<card>_seams.jpg`: pairs, before on the left, the place under each.
- **The Caulker** (agent `caulker`) sees the sheet and the faults' lines once a draft and answers PASS or REVISE; one
  send-back at most, then the owner, as for every reviewer (`plan/art.md`, "Reviewers"). Where a card also makes art, lays land
  or lays runs of pieces, Weatherby, the Geographer or the Joiner see their part of it as usual, each once.
- **Tick what is gone:** in `plan/seam_sweep.md`, the cause's section gets one line, "**Fixed <date>, <card>**" with
  what stays.
- **The cheapest fix first:** data and placement, then a shader or a decal that is already loaded, then a render.
- **Nothing gets worse elsewhere:** `run_all.sh` passes; the Quartermaster's numbers stay under its limits (400 draw calls,
  100 MB on a 2400x1080 phone; the forest and the plazas stand at ~80 MB).

Which card has which cause (numbers as in `plan/seam_sweep.md`):

| Cause | Card |
|---|---|
| 1 rock blocks, 8 cliff faces | T173 (the pieces), T174 (laying them) |
| 3 the world's edge | T175 |
| 9 broken streams, 16 the Warrens' mouth | T172 (the land), T174 (the mouth's rock) |
| 14 the coast | T173 (joints and ends), T163b |
| 7 water with no bank | T177 |
| 6 flat plank bridges | T178, T179 |
| 17 the mill | T180 |
| 11 shadows | T174 (the blocks' go with the blocks), T188 (the rest) |
| 10 trees on discs, 12 repeated litter, 13 copied mounds and posts | T187 |
| 4 cut-out ground edges | T188 |
| 2 the town | T206 (its wall), T189 (the rest) |
| 18 empty ground | T190 |
| 5 black holes, 15 black heather | fixed 2026-12-22 |
| the dungeons (not swept; Gate 16b's list) | T191 |
