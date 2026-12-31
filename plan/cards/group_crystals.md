# Light and crystals (owner, 2026-12-31)

What T211 to T215 share. The owner: "Make a system where candles are needed to illuminate around players. Higher levels with more gold can have access to longer lasting crystals and top tier armour has the ability built in. I think I want
the magic crystal theme to permeate the game. Big salt crytal amongst the pile of salt in the chapel. Some of the rocks around the dungeon entrances have bioluminescent crystals embedded."

What is marked (rec.) is this plan's, not the owner's word: a panel or a play may change it. The owner asked for these, so the v0.1 fence does not stop them, as it did not stop the party.

- **What a crystal is** (rec.). The game already says that salt keeps the dead lying down (T205). Where the old salt has lain thickest and longest it has grown into crystals, and they give light. So the nearer to what lies below, the more of
  them and the bigger. No new god, name or rite; `STORY.md` stays unpicked.
- **One family.** Every crystal in the game is made by one builder, `tools/crystal.py` (T212 writes it): long, six-sided, pointed, in leaning clusters of one big and several small, grown out of a crust of grains. It is the shape of the
  Saltbinder's charm (`render_fx.py` `crystal_mesh`), so what he throws is a piece of the same thing. Real salt grows in cubes: not used, for a cube reads as a block (STYLE.md rule 5).
- **Its look.** By day dull and cloudy, chipped, dirty at the foot, like a lump of rock salt; a stone first. By night, or underground, light stands *in* it: brightest deep inside and at the thin edges, the faces still showing. No halo,
  no outline, no neon, nothing additive over the faces but the lamps' own small glow. The owner asked for "bioluminescent" here, which goes before "not any fluorescence" (`EFFECTS.md` 5d), said of the ghosts; the ghosts stay as they are.
- **Its colour** (rec.): a pale sea-green, about `Color(0.62, 0.9, 0.82)`, the light the Hollow Deep's floors already name (`"glow_light"`). Never the blue of magic loot (0.45, 0.65, 1.0) nor the orange of rare (1.0, 0.55, 0.15): a player
  must not run to a rock for a sword. T213's panel asks whether the Warrens' are rose instead.
- **Warm is people, cold is salt** (rec.): candles, torches and lamps stay warm, so the two are told apart at a glance.

**How much, where**

| Place | How much | Card |
|---|---|---|
| In his bag | a candle, then a small crystal, then a great one | T211 |
| The salt chapel | one great crystal in the heap; the only one in or near the town | T212 |
| The two mouths | five to seven clusters each, thinning out within ten tiles | T213 |
| The Warrens' floors | a few, small | T214 |
| The Hollow Deep's floors | more on each floor down, the most and the biggest at Vael's | T214 |
| The Hollow Deep's armour | one set in the breast | T215 |

Not in any card, for the owner to pick at Gate 19 once T212 and T213 can be seen: Odric's stall, the lighthouse's lamp, the salts' icons as crystals, the six stones, the panels' set gems, the marsh's stone rings.

**Limits**

- The lighting pass takes 24 lights (`painter.gd` `MAX_LIGHTS`); past that the last added are dropped. The hero's is always first. Torches and fixed lights alone come to 18 at most on a 1600x720 screen, in the Drowned Crypts and the Sunken Nave to 8; spells, loot, stairs and glows are on top.
- Outdoors by day there is no lighting pass: a crystal's light is a night thing (`"night": true` in a map's `"lights"`, its lit picture among `game.lamp_glows`, as T207's sitters: `pew_ghosts.gd`).
- One sheet a card for its new pieces, never a picture each (`town.md`: that cost 190 draw calls at the chapel). The forest and the plazas stand at about 80 of the phone's 100 MB.

**In turn.** T211 is code and may run beside any of the others, T191 included. T212, T213 and T214 each rewrite `data/props.gd` and a generated map, so: after T191, one at a time, in that order. T209 and T210 write neither and may run beside them, but T209 and T214 both change Vael's chamber in `data/maps.gd`: never those two at once.
