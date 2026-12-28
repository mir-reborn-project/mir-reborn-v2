# Mir Reborn — style guide

Owner, 2026-12-03: "Some of the renders come out cartoon like and other look like the rough
pixel art of the 2000s which is what im going for." The owner approved this guide's board
(`tools/mockups/style_board.png`, made by `tools/style_board.py`) on 2026-12-03, as drawn, with
the stall awnings moved to the replace list. Every piece of world art is held to it, `sketch` or
`final`. `plan/art.md`'s "Style" section says when it is checked.

## The target

Pre-rendered like a 2000s Korean MMO: real 3D renders of photographed materials, worn and muted,
lit by one sun, at real size. Detail comes from the materials (stone grain, thatch, bark, grime),
never from drawn lines, flat fills or clean shapes. The slice (`plan/gates.md`, passed at Gate 12d) and
the board's Yes row are what "right" looks like: the kit's cottage, a tall rock face, the well,
the woodpile, a tree. A piece is on the row for what it looks like today, never because it was passed:
the town's wall came off it on 2026-12-28 (owner: "As the rest of the game is elevated the wall is looking
badly made"; `style_board.py` `OFF`), and any piece the blind look marks under 7 (`plan/gates.md`) comes off too.

## The rules

1. **Rendered, never painted.** Everything in the world is rendered in Blender with the shared
   camera, sun (`Props.SUN`) and passes (`render_buildings.py`, `render_props3d.py`,
   `render_rocks.py`, `render_chars.py`). Nothing is painted in code (`gen_tiles.py`'s crops and
   hedges) or drawn by hand (`gen_props.py`'s haystack, scarecrow, ship, cave mouth); a 3D
   decal (ferns, weeds, wrack) is how small ground things are made.
2. **Photographed materials.** Textures are CC0 photos or scans at real size (a tile's edge is
   1.05 m). A texture made in code starts from a photo (tinted, masked, cut, like `render_rocks.py`'s
   `wood_image`), never a flat fill or a clean stripe.
3. **Wear everywhere.** Damp and dirt at the foot, moss on the lowest third, streaks, chips,
   cracks, sag. Nothing new, clean or evenly coloured.
4. **Muted colour.** Earth, timber, stone, straw, sea-green, rust. Cloth and paint are faded:
   brick or madder red, dull indigo, grey-cream whitewash; never a primary colour on a surface.
   Bright colour only as light: fire, lamps, spells, glows (`fx/`, `glow_*`, lanterns).
5. **Not blocky.** Nothing may read as Minecraft (owner, 2026-12-03): no bare cuboids with square
   corners, no dead-straight evenly spaced planks, logs or stones, no flat faces of one repeated
   texture, no rectangular silhouette with nothing to break it. Real things lean, sag, chip and
   round at the edges (beveled corners, uneven courses, overhanging thatch, moss and tufts over
   the lip, varied stone sizes). A box needs bevels, wear, thickness and a broken outline. The
   numbers can't see this; the art lead's eye does. **Nor overworked** (owner: T110's roofs "too
   broken, too stripy and busy", T107d's cave "looks like individual vetices have been pulled
   out", "still appears to show the mesh"): breakup is in the material and the outline, never
   shards, spikes, visible facets or mesh, stripes, noise, or so many breaks the eye finds no rest.
   Real wear is uneven: some faces whole and quiet, a few broken.
6. **Checked before the owner sees it.** Every draft is shown beside the board's Yes row, and
   passes the art check and the art lead first (`plan/art.md`, "Style").

Characters follow the same rules: regular human proportions (`.claude/rules/characters.md`'s gotchas), real
materials, faded cloth. The UI has its own target, the mock-up in `tools/mockups/`
(`ui_preview.gd`): carved dark stone and gold, not measured here.

## The numbers (the art check)

`tools/style_board.py` `stats(png)` measures a sprite's opaque pixels: **saturation** (mean),
**flat** (the share of pixels inside the sprite with almost no change round them: a flat fill),
**pure colour** (the share both saturated over 0.55 and bright over 0.45: candy colour), **black** (the share so dark
that no material shows: luminance under 0.03) and **detail** (mean edge strength inside the sprite). On the board the Yes row measures saturation
0.22–0.36, flat 1–23%, pure colour 0%; the painted pieces 0.51–0.63, up to 100% and 100%; the fox
0.79 saturation, 55% pure colour.

Final ranges by kind (T101, `tools/style_check.py`: every board Yes piece, the slice's buildings, rock
kit, plaza props and the heroes and townsfolk pass; every No piece but the ship is out). A piece passed
at a gate and by the art lead that still measures out is in `style_check.py`'s `EXCEPT` with its
reason (the crates, the rusty blade); one the art lead sent back keeps its OUT line until it is fixed. Frames of a set and a piece's
variants are measured together.

| Kind (path) | saturation ≤ | flat ≤ | pure colour ≤ | black ≤ |
|---|---|---|---|---|
| building (`bld_*`) | 0.32 | 35% | 1% | 10% |
| kit piece (`rock_*`: rocks, quay, rampart, stairs) | 0.40 | 45% | 2% | 10% (not the dungeons' walls) |
| prop (`prop_*`, `cave_mouth`) | 0.45 | 35% | 6% (fires) | 10% |
| decal (`decal_*`) | — | 30% | 10% | — |
| block texture (`*_side`, `*_top`, `hedge_*`) | 0.45 | 35% | 1% | 10% |
| character (`sprites/`) | 0.45 | — | 20% | 10% |

Black came in on 2026-12-28: the town's wall, up to 42% of it, had passed every check since its first day. In the open nothing else is
over 8%, and it is the only thing the limit sends back. The dungeons' walls (`rock_dwall_*`: mouths, drops, the dark of a niche) are
measured and never OUT for it: 8 of theirs are over 10%, worst the Warrens' `opening_y` at 25% (T191 looks at them).

T102's audit settled the rest (`tools/mockups/style_audit.png`, `style_board.py --audit`): see
below.

Not measured: shadows, lanterns, glows and `fx/` (light), the ground photos (`grass`, `soil`,
`sand`, …: graded by `ground.gdshader`, judged in the game), water, `ui/`, `items/` (until a card
says).

**What the numbers miss.** They catch flat fills and candy colour, not shape: the hand-drawn ship
passes all three (saturation 0.28, flat 8%, pure colour 0%) and is plainly drawn. Shape, wear,
scale and "would it sit beside the cottage" are the art lead's eye, then the owner's.

## Review of everything (T101b)

Nothing is exempt from review, old or new. `tools/style_review.py` keeps a ledger
(`tools/style_ledger.json`: each asset's hash, the art lead's verdict, the date, the note):
`--status` lists assets with no verdict or changed since one (CI shows this under "Style check");
`--sheets <dir>` makes contact sheets of them, each under the board's Yes row with the art check's
verdict; the `art-lead` agent reviews each sheet; `--record PASS|REVISE --sheet <sheet>` (or
`<key ...>`) files the verdicts; a changed file is `changed` and goes round again. A REVISE asset
stays on the list until a card replaces or fixes it, or the owner keeps it as it is: `--record HELD
<key> -- "<their words>"`. The first full pass ran on 2026-12-03 (T101's session); Gate 13c
brought it to `main`.

## Off-style pieces (to replace)

Done before Gate 13c (T102's audit, the board's No row): the crops, tufts, flowers and rug (T103), the
haystack, scarecrow and ship (T104), the hedges (T105), the stall awnings (T106).

The rest is the art lead's review (`python3 tools/style_review.py --status`: 109 sent back at Gate 13c,
each with its reason), on PLAN.md's cards, in the owner's order (Gate 13c: before the dungeons):

- **T108:** the rock kit's shallows, foot shadows, corners, ends, shore boulders and stairs.
- **T109:** the quay wall, the rampart's gates and watch platforms, the island's boardwalk and jetty.
- **T110:** the lighthouse and the board roofs (loft, shed, smithy, warehouse).
- **T111:** the shore's decals (pebbles, shells, shingle, wrack, the hatch), the stones (menhir, cairn,
  barrow, shrine, tower), the handcart, lamppost, hurdles and boats.
- **T112:** the Tarred Gull's and the lighthouse's furniture.
- **T113:** the drinkers' and the pianist's stools, the merchant's pack, the boar, the bronze and fang
  blades, and the many-tailed fox (`fox.zip`), which keeps its tails (owner, T106 and Gate 13c).
- **T114:** the heroes' wear (the Sellsword's padded tunic sent back; the rest passed with notes).
- **T107, with the dungeons:** the cave mouth, the crags' `rock_side`/`rock_top`, the Warrens' decals
  and walls.

## Later: detail

Path of Exile 2's richness is mostly density (layered ground decals, clutter, light), not a
different method: ours (scans, Blender, one sun) is the same family. Consistency first (no piece
below the board), then more detail within these rules.
