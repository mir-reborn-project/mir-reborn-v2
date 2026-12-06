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
  `fx_wave` (10, Flashfire's wave whole; look B), `fx_fire_band` (10) and `fx_pillar_a` (4) (look A: the other T118 restart
  session's draft 4, the same `fire_mat`; one look goes when the owner picks), `fx_runes_cinders` (the owner's Cinders glyphs, `fxlib.py`'s `GLYPHS`) and the second row of
  `fx_sigils` (Ash Ward): light. Every flame is volume noise through one flame shader (`fire_mat`, the `FIRE` ramp).
  `fx_burnt` (soot, crazed charcoal, a ring of ash and charred lumps wearing `boulder_01`'s photo, blackened),
  `fx_ash_front`, `fx_ash_back` (strands of ash): the physical layer, lit by the game's sun.

**Still from `tools/fx/gen_fx.py`** until T119 (the Saltbinder) renders them:

- the Saltbinder's row of `fx_sigils`, `fx_runes_tithe`, the charm, shards, drop, pool, salt ring and hand: drawn in code.

Kenney's Particle Pack (`fx_smoke_*`) is gone: `fx_dust` replaced it (T117). OpenGameArt's "Fire and spell animations"
(`fx_fireball`, `fx_burst`, `fx_torch`) is gone: rendered in its place (T118).
