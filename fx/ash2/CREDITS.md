# Ashcaller two's effects (fx_ash2.gd)

Every slot here is rendered in Blender by `tools/render_fx_ash2.py` (owner, 2026-12-06: one session's T118 draft 4,
kept beside the other's to compare in the game; Dev menu -> Hero -> "Ashcaller two"). No third-party files: every
flame is volume noise through `render_fx.py`'s one flame shader (`fire_mat`, the `FIRE` ramp); `fx_fire_band` (10
frames, Flashfire's wave whole) and `fx_pillar` (4) are this version's own builders; `fx_fireball`, `fx_burst`,
`fx_torch`, `fx_burnt`, `fx_ash_front`, `fx_ash_back`, `fx_runes_cinders` (the owner's Cinders glyphs) and
`fx_sigils` are `render_fx.py`'s. `fx_burnt`'s charred lumps wear Poly Haven's `boulder_01` scan's photo (CC0,
https://polyhaven.com/a/boulder_01).
