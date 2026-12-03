# Mir Reborn — style guide

Owner, 2026-12-03: "Some of the renders come out cartoon like and other look like the rough
pixel art of the 2000s which is what im going for." The owner approved this guide's board
(`tools/mockups/style_board.png`, made by `tools/style_board.py`) on 2026-12-03, as drawn, with
the stall awnings moved to the replace list. Every piece of world art is held to it, `sketch` or
`final`. PLAN.md's "Style" section says when it is checked.

## The target

Pre-rendered like a 2000s Korean MMO: real 3D renders of photographed materials, worn and muted,
lit by one sun, at real size. Detail comes from the materials (stone grain, thatch, bark, grime),
never from drawn lines, flat fills or clean shapes. The slice (PLAN.md, passed at Gate 12d) and
the board's Yes row are what "right" looks like: the kit's cottage, a tall rock face, the
rampart, the well, the woodpile, a tree.

## The rules

1. **Rendered, never painted.** Everything in the world is rendered in Blender with the shared
   camera, sun (`Props.SUN`) and passes (`render_buildings.py`, `render_props3d.py`,
   `render_rocks.py`, `render_chars.py`). Nothing is painted in code (`gen_tiles.py`'s crops and
   hedges) or drawn by hand (`gen_props.py`'s haystack, scarecrow, ship, cave mouth); a 3D
   decal (ferns, weeds, wrack) is how small ground things are made.
2. **Photographed materials.** Textures are CC0 photos or scans at real size (a tile's edge is
   1.05 m). A texture made in code starts from a photo (tinted, masked, cut, like the rampart's
   `wood_image`), never a flat fill or a clean stripe.
3. **Wear everywhere.** Damp and dirt at the foot, moss on the lowest third, streaks, chips,
   cracks, sag. Nothing new, clean or evenly coloured.
4. **Muted colour.** Earth, timber, stone, straw, sea-green, rust. Cloth and paint are faded:
   brick or madder red, dull indigo, grey-cream whitewash; never a primary colour on a surface.
   Bright colour only as light: fire, lamps, spells, glows (`fx/`, `glow_*`, lanterns).
5. **Checked before the owner sees it.** Every draft is shown beside the board's Yes row, and
   passes the art check and the art lead first (PLAN.md, "Style").

Characters follow the same rules: regular human proportions (CLAUDE.md's gotchas), real
materials, faded cloth. The UI has its own target, the mock-up in `tools/mockups/`
(`ui_preview.gd`): carved dark stone and gold, not measured here.

## The numbers (the art check)

`tools/style_board.py` `stats(png)` measures a sprite's opaque pixels: **saturation** (mean),
**flat** (the share of pixels inside the sprite with almost no change round them: a flat fill),
**pure colour** (the share both saturated over 0.55 and bright over 0.45: candy colour) and
**detail** (mean edge strength inside the sprite). On the board the Yes row measures saturation
0.22–0.36, flat 1–23%, pure colour 0%; the painted pieces 0.51–0.63, up to 100% and 100%; the fox
0.79 saturation, 55% pure colour.

Final ranges by kind (T101, `tools/style_check.py`: every board Yes piece, the slice's buildings, rock
kit, plaza props and the heroes and townsfolk pass; every No piece but the ship is out). A passed
piece that still measures out is in `style_check.py`'s `EXCEPT` with its reason (the quay's side
pieces, the bench, hurdle and lens, the crates, the weapon sprites). Frames of a set and a piece's
variants are measured together.

| Kind (path) | saturation ≤ | flat ≤ | pure colour ≤ |
|---|---|---|---|
| building (`bld_*`) | 0.32 | 35% | 1% |
| kit piece (`rock_*`: rocks, quay, rampart, stairs) | 0.40 | 45% | 2% |
| prop (`prop_*`, `cave_mouth`) | 0.45 | 35% | 6% (fires) |
| decal (`decal_*`) | — | 30% | 10% |
| block texture (`*_side`, `*_top`, `hedge_*`) | 0.45 | 35% | 1% |
| character (`sprites/`) | 0.45 | — | 20% |

T102's audit settled the rest (`tools/mockups/style_audit.png`, `style_board.py --audit`): see
below.

Not measured: shadows, lanterns, glows and `fx/` (light), the ground photos (`grass`, `soil`,
`sand`, …: graded by `ground.gdshader`, judged in the game), water, `ui/`, `items/` (until a card
says).

**What the numbers miss.** They catch flat fills and candy colour, not shape: the hand-drawn ship
passes all three (saturation 0.28, flat 8%, pure colour 0%) and is plainly drawn. Shape, wear,
scale and "would it sit beside the cottage" are the art lead's eye, then the owner's.

## Off-style pieces (to replace)

On the board (owner, 2026-12-03), and from T102's audit (16 assets out on `--all`, the art lead's list,
taken by the owner), in the order they are re-made (PLAN.md's cards):

- **T103, before Gate 13c:** the painted crops `decal_wheat_*` and `decal_sprouts_*`, the heath's
  `decal_tuft_*`, the grass's `decal_flowers_*` (white dots), the rug `decal_rug_0` (a clean drawn
  rectangle): 3D decals by `render_props3d.py`.
- **T104, before Gate 13c:** the drawn haystack, scarecrow and ship (`gen_props.py`; the ship passes
  the numbers but is drawn): Blender props.
- **T105, before Gate 13c:** the hedges (`hedge_top`/`hedge_side` on blocks): rendered pieces like the
  rampart.
- **T106, before Gate 13c:** the stall awnings (`awning_cloth`, the canvas only). The fox (`fox.zip`)
  stays (owner, T106: the many-tailed fox is a dungeon mob, not a wild animal; excepted in `style_check.py`).
- **T107, with the dungeons:** the drawn cave mouth, the crags' `rock_top`, the Warrens' `decal_bones`;
  the Warrens' `wall_top` (a real photo, a little warm) is regraded, not replaced.

Kept after the audit, though the eye was asked: the rook and the boar (flat 55-58% at 1:1, yet proper
renders), the hero's bronze and fang blades (dull metal at game size; excepted in `style_check.py`).

## Later: detail

Path of Exile 2's richness is mostly density (layered ground decals, clutter, light), not a
different method: ours (scans, Blender, one sun) is the same family. Consistency first (no piece
below the board), then more detail within these rules.
