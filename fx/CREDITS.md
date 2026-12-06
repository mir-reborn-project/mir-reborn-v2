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

**Still from `tools/fx/gen_fx.py`** until T118 (the Ashcaller) and T119 (the Saltbinder) render them:

- `fx_fireball`, `fx_burst`, `fx_torch`: "Fire and spell animations" (CC0), https://opengameart.org/content/fire-and-spell-animations
- the Ashcaller's and the Saltbinder's rows of `fx_sigils`, `fx_runes_cinders`, `fx_runes_tithe`, the pillar, the fire
  band, `fx_burnt`, the charm, shards, drop, pool, ash, salt ring and hand: drawn in code.

Kenney's Particle Pack (`fx_smoke_*`) is gone: `fx_dust` replaced it (T117).
