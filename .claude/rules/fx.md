---
paths:
  - "fx.gd"
  - "fx/**"
  - "power.gdshader"
  - "rise.gdshader"
  - "tools/render_fx.py"
  - "tools/fx/**"
  - "tools/tests/{fx,status_preview,power}.gd"
  - "EFFECTS.md"
---

# Strike and spell effects in motion (`fx.gd`, `render_fx.py`)

Moved word for word from CLAUDE.md on 2026-12-17, so a session loads it only when it reads
or edits one of the files above (or when its card's `Read:` line names it). Add new notes
here, not to CLAUDE.md.

## From CLAUDE.md's "What the owner wants"

- Effects (owner, Gate 13d: "I would like to re-render the abilities. I think they are created in
  python"): the strike and spell effects in `fx/` are rendered in Blender (`tools/render_fx.py`, PLAN's
  T117–T119), not painted in numpy by `tools/fx/gen_fx.py`, keeping every choice in EFFECTS.md; and the
  HUD's skill rings get rendered icons (T120).

## From CLAUDE.md's "Code map"

- `fx.gd` (owner request, 2026-12-02) — strike and spell effects in motion, from EFFECTS.md and its mock-ups:
  `main._ready` makes `fx` (`fx.setup(self)`); `use_ability` calls `fx.cast(id, hits, stacks, marked, empowered)`,
  `_process` `fx.tick(delta)` (buff sigils that follow the hero and flicker in their last 1.5 s, Marsh Rot's rot),
  `update_lights` `fx.add_lights(add)`. Three layers: `fx.ground` (flat on the floor under the actors: rune rings,
  pools, cracks, fire band), the actors' y-sorted node (dust, afterimages, drops: physical), `fx.glow` (a CanvasLayer
  above the lighting pass, additive: sparks, fire, lightning, sigils); glows throw point lights. Tweens and one-shot
  `CPUParticles2D`. Textures are named slots in `fx/` (T132: `TEX_PATH`, each loaded on first use by `tx(id)`, so only
  the strips a hero casts take memory) (credits in `fx/CREDITS.md`): T117 renders the Sellsword's, T118 the
  Ashcaller's and T119 the Saltbinder's in Blender (`tools/render_fx.py`; never repaint them with `tools/fx/gen_fx.py`)
  as strips played by `hframes`/`vframes`: `fx_sweep` (Cleave's smear, 8 frames through `SWEEP_ARC`,
  Reaper turns it on round the full turn), `fx_bolt`/`fx_column`/`fx_spikes` (a glow row over a core row; `bolt()` and
  `spikes()` draw them as sprites stretched foot to tip, flickering to a second shape: no `Line2D`), `fx_dust` (8 frames,
  two variants: `smoke_puff`; Kenney's smoke is gone), `fx_grit` (`grit()`; `spray`'s `"frames"` gives each particle a
  frame, `"align"` turns sparks along their flight), `fx_cracks` (stone, then glow), `fx_skid` and `fx_stone` (Iron Skin:
  `stone_ghost` copies the hero's frame every tick, `HERO_LOOK`, and `STONE_CODE` maps the stone on it, his feet at its
  foot; the power move's crimson cracks a second ghost in `glow`). T118's fire is one flame shader for every flame
  (`render_fx.py` `fire_mat`: a heat field of 4D volume noise through the `FIRE` ramp, emission on black; Mantaflow fails
  in the pip bpy 5.3 build): `fx_fireball` (8 frames, the heart 20 px under the middle, turned so its flame trails the
  flight), `fx_burst` (8), `fx_torch` (8 frames x 2 variant rows, `torch()` picks a row and flips it at random),
  `fx_pillar` (4 frames of 64 x 256: a wide beam, a white core, a rounded cap; drawn 92-130 px wide), `fx_fire_band`
  (T118, the owner's pick of two sessions' restarts, look A over B: Flashfire's wave whole, 10 frames of 320 x 248 from
  the game camera at 0.55 of real size and the power move's reach, 3.5 tiles: a band of flames over a curtain at the
  crest, a few tall tongues, embers to a scorched middle, dying in clumps; `render_fx.py` `wave_frame`, coloured by
  brightness through `FIRE`, `fire_by_brightness`; `fx.gd` `wave_sprite` plays frames 0-6 as it rolls out, 7-9 as it
  dies, scaled to `flash_range()` by `WAVE_REACH`/`WAVE_STORED`; the power move's colour `power.gdshader`'s, T119b, its edge a faint copy 5% wider),
  `fx_wildfire` (T118b, owner: "It needs to lose the ring burner look for its aoe": Firebolt's splash rendered whole
  in place of 18 small torches in a ring, 10 frames of 224 x 200 at real size, the target at (112, 136): separate
  tongues narrowing to tips, tallest at its heart (about the target's height), darker patches, cooler toward a ragged edge, sinking to an
  ember bed thickest at its heart; `render_fx.py` `wild_frame`; `wildfire()` plays 0-4 out in 0.3 s, 5-9 down in 0.9 s,
  over `fx_burnt` as wide as the fire, which stays 2 s more),
  `fx_burnt` (soot, charcoal and ash with charred lumps, sun-lit), `fx_ash_front`/`fx_ash_back` (strands of ash, sun-lit,
  drawn near-white), `fx_runes_cinders` and `fx_sigils`' second row. T119, the Saltbinder's: `fx_charm` (8 frames, a salt
  crystal bound with a cord turning, light: `spell_bolt` steps its frame three turns along the arc), `fx_shards` (8, salt
  crystals flung out and falling, sun-lit: `impact` draws them among the actors at the foe's feet, normal blend), `fx_pool`
  (6, black water in damp floor, ripples spreading, a cold glow far down, salt on its rim: `raise_up` plays it as he climbs),
  `fx_hand` (6, a pale grey-green wet drowned hand rising through a holdout floor and grabbing, 1.7x a man's: `hands()`
  steps it, drops spraying off), `fx_rot` (8, Marsh Rot's wet green wisp, one a particle), `fx_salt_ring` (grains with
  their shadows, a shadow catcher), `fx_drop` (water, 8 x 12 from a 4x render), `fx_runes_tithe` and `fx_sigils`' third
  row. Salt Charm's line and Flashfire's diamond outline are gone (`bolts` stays for the
  sentries' shots; `fire_rings` is no longer filled). Rules unchanged: Reaper still strikes within 1 tile, as `data/talents.gd` says.
  The power move's colour (T119b, owner: "I don't think there is a current colour change for the special version of each
  move"; EFFECTS.md section 6): `power.gdshader` maps a light part's brightness (max channel x alpha) through its class's
  ramp (`fx.gd` `POWER`, from `tools/fx/emp.py`'s `RAMPS`/`AMOUNT`/`LIGHT`: `fury` crimson, `cinders` blue edges to a
  white-gold heart, `tithe` deep blue), normalised to keep the brightness, `gain` (1.3 for the blade, so one part reaches the white top; 1.0 for fire and
  the sea, whose parts overlap thickly enough to reach it: 1.3 whited Flashfire out and paled the sea to lilac);
  emp.py's stops read the screen's summed brightness, one part is dimmer, so `cinders`' stops sit lower (only faint
  edges go blue, the body stays orange) and `tithe`'s run deeper and higher (the body blue, only the heart white);
  fire's power parts take the normal ember colour as input (the ramp makes their power colour: a blue input
  bleached the orange); Flashfire's power wave has a faint copy 5% wider, dim enough that the ramp turns it blue;
  `fx.cast` sets `power` for an empowered cast (`POWER_OF`), `make_buff` and `rise` for theirs, and every light part
  made meanwhile takes `addm()` (the class's shared `power_mats` entry, additive) in place of `add_mat`; `later()`
  and `keep()` carry the cast's `power` into its delayed parts; `light()` leans 80% to the ramp's light colour. The
  physical layer (dust, ash, stone, water) keeps its colours. `tools/tests/fx.gd` checks a power move's parts wear it
  and a normal cast's none, at either moment (each power move beside its normal cast; the rush's and Firebolt's foes
  stand on the floor, so their cracks and splash show). Flashfire's ad-hoc tint (the wave brightened) is gone.

- T126, the new abilities' effects (`render_fx.py` `NEW`): `fx_sunder` (8 frames, the blow straight down seen side on from
  the game camera, the hero's foot at `SUNDER_FOOT` and the point striking the floor at `SUNDER_STRIKE`: `fx.gd` `sunder`
  anchors the strike at the foe's feet, flips it for a foe to the left and squashes it across, min 0.4, for one up or down
  the screen; tinted `BRONZE`, crimson in the power move), `fx_cleft` (frames 0-3 the floor breaking out from a crater,
  4 its cracks as light: the power move's), `fx_ash_burst` (Cinder Step: `ash_burst` forward where he stood, backward
  where he lands; `ash_ghost` copies his frame under `ASH_CODE`, crumbling from the head down, re-forming from the feet;
  the hero's `self_modulate.a` is 0 for 0.62 s), `fx_embers` (6 looping frames of low flames over embers, `EMBER_MID`;
  `embers()`: Cinder Step's smoulder, cooled and squashed, and Burning Ground's floor, `burning_ground` laying patches
  2 tiles apart over the ring, none under the hero or on a wall, lit as the wave reaches them; `main.burn_ground` no
  longer draws), `fx_salt_glyph` (96 px: row 0 the first Tithe glyph in salt grains, row 1 its strokes as light, added
  under it), `fx_crust` (mapped on the marked foe's own frame by `CRUST_CODE`, rising to 3/4 of him in 30% of the mark;
  `marks`, `tick_marks`). Forks and capstones from today's strips: Iron Call's `roar` (Battering Ram's dust ring out to
  3 tiles), Deep Cut's `bleed` (`fx_drop` darkened), `thorns` (from `main.gd`'s bite), Leaping Flame and Salt Shards'
  `leap` (a smaller fireball or the charm's crystal hopping from the target to each further foe, then its impact),
  `backdraft` (a skid, dust and a gust of flame where each foe stood), `creep` (Marsh Rot's wisps crawling from the dead
  foe to each it passes to; `main.creep` calls it). `tools/tests/fx.gd` casts each (`FX_ONLY=Sunder,Cinder Step` shoots
  only the cases whose label starts so).

- T127, the statuses' effects (`render_fx.py` `STATUS`; `fx.gd` `tick_statuses` from `tick`): `status_of(m)` reads
  a foe's statuses (frozen over chill; poison by its doses; scorch; bleed) and `status_parts` makes each one's ghosts of
  his own frame, copied every tick like `stone_ghost` (`HERO_LOOK`), their `foot` uniform the frame's bottom middle
  (monsters' frames are centred): `COAT_CODE` maps a `fx_coats` cell (poison 0, scorch 1, rime 2, ice 3; `tint`: bleed
  wears the poison film in blood) over him, a solid ghost among the actors and a light one in `glow`; `ICE_CODE` is
  the frozen shell, thickness from his outline's alpha gradient (lit from the upper left, palest at the rim,
  translucent), and with `rime` 1 chill's frost on the rims that face up. Poison and bleed drip (`drip`: `fx_venom`/
  `fx_blood` drops falling from his body to his feet, each leaving a `stain` that fades); scorch throws sparks; poison
  and scorch pulse. `stones.gd`'s leech calls `motes(m)` (beads of blood light curving to the hero, throttled), its arc
  `shock(a, b)` (`fx_arc`); `tick_ward` hangs Hagstone's holed stone (`fx_sigils` row 3) over the hero while the
  barrier holds. The Training panel (`train_ui.gd`) shows each lesson's rune: an ability's in the HUD's ring at 56 px, a
  passive's at 44 (passives never go on the HUD); `render_icons.py` `PASSIVE_ICONS` are the nine passives' runes.
- T158: Cleave's and Reaper's power move marks each foe (both strikes) with `flash(p, CRIMSON_CORE, 0.5, 0.32, 0.15)` (a `hold` argument, ~0.5 s all told); a normal Cleave keeps 0.18 s; Reaper's power bolt holds 0.5 s. `step_to` and the drift salt kill `step_tw`.
- Owner, 2026-12-18 ("Cleave still doesn't do a second animation"): the power move's later strike is a second swing: `main.gd` `tick_strikes` replays the hero's Attack clip (`hero_cast`, not while he walks) and `fx.strike_again(hits)` replays `cleave` whole in the power colour (`second`: its marks count in `again`); it swings even when no foe it struck is left alive (owner: "Always swing twice, just for show"; no damage, no marks, his facing kept).
- T159: the ready aura (`fx.gd` `tick_aura` from `tick`): while `abilities.power` is full with an ability marked, a ghost
  of the hero's frame in `glow` under `AURA_CODE` (rim and halo from neighbouring texels, the quad grown `pad` px, the
  class's `POWER` ramp as uniforms, `AURA_STYLE`/`AURA_HEAT`), with `aura_motion` (crackle, ember, brine drop), a flare
  and a faint light; hidden with him (ash, `rise.gdshader`, dead). Test: `tools/tests/power.gd` `aura_checks`.
- T160: the power trails (`fx.gd` `tick_trail`, after `tick_aura`): a mark a tile walked while `aura_ready()`, laid by
  `trail_mark` (`print_burnt`, `print_wet` with `brine_thread` and `drop_ring`, or `strike_back` every second tile);
  `trail` is {} while not ready and starts afresh on a jump. `trail_dark` (sun-lit) and `trail_lit` (the ramp) are two
  nodes under `ground`; `under(n)` keeps parts of one texture together so they batch; `trim` fades the oldest at
  `PRINTS_MAX`/`ARCS_MAX`; a delayed part checks `is_same(trail, on)`. Red or blue light added to a pale floor washes
  out: each arc and thread has a dark copy under it (`BLOOD_DARK`). Strips: `render_fx.py` `TRAIL` (`--grey` the target's
  shapes), prints stored at 2x (`PRINT_STORED`). Tests: `power.gd` `trail_checks`; shots: `tools/tests/t160_shots.gd`.
- T157: Salt Charm's power move, a Catherine wheel of salt (`render_fx.py` `SPIN`; `wheel_grains`, `wheel_light`, `wheel_solid`,
  `burst_light`; `--t157-target` the target's grey shapes): `fx_salt_wheel` (4 x 4 of 360 x 300, his feet at `WHEEL_FOOT`;
  rows 0-1 light, 2-3 pale turquoise salt, `WHEEL_SALT`) and `fx_salt_burst` (4 x 2 of 304 x 224 at half size, `BURST_FOOT`,
  `BURST_STORED`). `fx.gd` `salt_spin` calls `salt_wheel` (light in `glow`, salt among the actors just in front of him, 8 frames
  over `SPIN_TIME`, scaled 0.94-1.04), the crystals leave its rim (`WHEEL_RIM`), and at the end the burst (frames 0-4 in 0.3 s,
  5-7 in 0.3 s), a flash 2.6x at his feet and `SALT_TURQ` grit; `wheeled` counts the two power-colour parts. `main.gd`: a spin
  ends a swing under way (`hero_cast`) and `decide_hero_action` holds the next until `spin_from` clears.
- T185: his other salt (`fx_shards`, `fx_salt_ring`, `fx_salt_glyph`, `fx_crust`) is `PALE_SALT`, white with a hint of the wheel's
  turquoise (owner: "Paler", then "B: a hint"); the wheel stays `WHEEL_SALT`, the pool's rim and the frost `SALT_COL`.
