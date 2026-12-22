# fx/ — strike and spell effect textures

Every file here is a named slot (`fx_<id>.png`) played by `fx.gd` (EFFECTS.md). Paid art can replace any slot at the
same size and frame count.

**Rendered in Blender** by `tools/render_fx.py` (T117; never paint these again with `tools/fx/gen_fx.py`):

- `fx_sweep` (8 frames), `fx_runes_fury`, `fx_ring`, `fx_ring_outer`, `fx_bolt` (4), `fx_column` (8), `fx_spikes` (6),
  `fx_glow`, `fx_spark`, the first row of `fx_sigils` (Iron Skin): light, emission on black. The runes, rings and sigil
  are the owner's glyphs from `tools/fx/` (`ladders2.py`, `gen_fx.py`, `fxlib.py`, `others.py`), read by parsing.
- `fx_dust` (8 x 2), `fx_grit` (4), `fx_stone`, `fx_cracks` (2), `fx_skid`: the physical layer, lit by the game's sun.
  `fx_stone` and `fx_grit` wear Poly Haven's `boulder_01` scan's photo (CC0, https://polyhaven.com/a/boulder_01);
  `fx_cracks` and `fx_skid` the Warrens' own floor photo (`tiles/warrens/floor.png`, see `tiles/CREDITS.md`).

- The Ashcaller's (T118): `fx_torch` (8 x 2 variants), `fx_fireball` (8), `fx_burst` (8), `fx_pillar` (4),
  `fx_fire_band` (10, Flashfire's wave whole), `fx_wildfire` (10, Firebolt's splash whole; T118b), `fx_runes_cinders` (the owner's Cinders glyphs, `fxlib.py`'s `GLYPHS`) and the second row of
  `fx_sigils` (Ash Ward): light. Every flame is volume noise through one flame shader (`fire_mat`, the `FIRE` ramp).
  `fx_burnt` (soot, crazed charcoal, a ring of ash and charred lumps wearing `boulder_01`'s photo, blackened),
  `fx_ash_front`, `fx_ash_back` (strands of ash): the physical layer, lit by the game's sun.

- The Saltbinder's (T119): `fx_charm` (8 frames: a crystal of salt bound with a cord, turning, its facets glinting),
  `fx_runes_tithe` (the owner's Tithe glyphs, `ladders2.py`'s `TITHE`) and the third row of `fx_sigils` (Brine Mend): light.
  `fx_shards` (8, salt crystals flung out and falling), `fx_salt_ring` (grains of salt in a ring with their shadows, thickest
  in the Warrens' floor photo's joints), `fx_drop` (a drop of water), `fx_pool` (6, black water in damp floor, the Warrens'
  floor photo, ripples spreading, a cold glow far down, salt on the rim), `fx_hand` (6, a drowned hand rising out of the
  floor and grabbing, wet) and `fx_rot` (8, Marsh Rot's wisp of volume noise): the physical layer, lit by the game's sun.
- The new abilities' (T126): `fx_sunder` (8 frames: Sunder's blow straight down, the blade's bronze sheen smeared along
  its arc, seen side on) and `fx_embers` (6 looping frames: low flames over embers, T118's flame shader; Burning Ground's
  floor and Cinder Step's smoulder): light. `fx_cleft` (5: the Warrens' floor photo breaking in a crater, wide cracks,
  heaved slabs and grit, then the cracks alone as light), `fx_ash_burst` (8, a man's height of ash, volume noise and
  flakes, billowing out), `fx_salt_glyph` (the first Tithe glyph written in salt grains, standing; under it its strokes as
  light) and `fx_crust` (a crust of salt grains and crystals, mapped on the marked foe): the physical layer, lit by the sun.
- Salt Charm's power move (T157): `fx_salt_wheel` (8 frames through his turn: rows 0-1 the light of two arms of salt
  winding out from his hands, rows 2-3 their pale turquoise grains streaked along their flight with their shadows) and
  `fx_salt_burst` (8 frames at half size: a low wave of light rolling out over the floor and dying, volume noise through
  T118's flame shader in white): rendered in Blender, no outside source.

- The statuses' (T127): `fx_coats` (four 128 px cells mapped over the foe's own frame, row 0 solid and row 1 its light:
  poison's wet film, scorch's char cracked over embers, chill's rime of needles and hoar, the frozen ice; voronoi plates
  and fBm noise, vertex-coloured), `fx_venom` and `fx_blood` (4 frames: a drop hanging, falling, landing, a splat) and
  the physical layer's; `fx_mote` (4, a bead of blood light trailing behind it), `fx_arc` (shock, a glow row over a
  core row) and `fx_sigils`' fourth row (Hagstone's holed stone on its cord): light.

- The power trails' (T160): `fx_print_burnt` (3 variants x 3 rows: a boot print charred into the Warrens' floor photo,
  its crumbs wearing `boulder_01`'s photo; the same print burning; its last embers) and `fx_print_wet` (5 x 2: the floor
  photo soaked in brine, drying in 4 frames to a crust of salt grains; the light in the wet, and a drop's ripple): the
  first row of each the physical layer, the rest light. `fx_brine_thread` (4: a thread of cold light in water): light.

Nothing is left from `tools/fx/gen_fx.py`: every slot is rendered.

Kenney's Particle Pack (`fx_smoke_*`) is gone: `fx_dust` replaced it (T117). OpenGameArt's "Fire and spell animations"
(`fx_fireball`, `fx_burst`, `fx_torch`) is gone: rendered in its place (T118).
