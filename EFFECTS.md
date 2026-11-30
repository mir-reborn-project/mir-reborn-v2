# Mir Reborn — effects reference (strikes and spells)

Written for the owner on 2026-11-30, from an online search of how games like ours
draw their skills. **Nothing here is built.** It is the yardstick for every
effects card: read it before one, then put the card's screenshot beside the
ladder in section 4 and add a row to the comparison log at the end.

Names of other games' skills appear here only to point at a look; none of them,
and none of their art or glyphs, go into the game (CLAUDE.md: original content
only).

Marks: **✓** checked online (sources at the end); **○** from memory (watch
footage before copying a detail).

## 1. What the owner wants (2026-11-30)

- For now, simple elemental swirls and slashes. They don't have to match
  today's abilities yet; they are matched up as skills develop.
- The aim: **animations inlaid with runes that grow with power**, and
  special attacks drawn bigger.
- Held to the game's look: dark, gritty and pre-rendered, not cartoony
  (CLAUDE.md); free art for now, every effect a named PNG slot.

## 2. How similar games do it

### The Legend of Mir 2 (2001): the main reference
- **Look ○:** short pre-rendered sprite loops drawn additively over the dark
  ground (black in the sprite disappears, so the effect glows), few frames
  and chunky timing. Shapes are sized to the tile grid, so the picture shows
  the area hit.
- **Shapes ✓:** a crescent sweep round the warrior that hits up to four
  foes; a thrust that reaches two tiles; a single blow by "the spirit of
  fire"; a column of flame five tiles straight ahead; a wave of electricity
  round the caster within two tiles; a ball of ice that slows or freezes.
- **How power grows:** skill levels 0–3 raise the numbers ✓ (the thrust
  40% → 100%, the fire blow 140% → 260%), and the picture stays the same ○.
  Power you can *see* comes from learning a bigger sibling spell (a fireball,
  then a great fireball ✓).
- **Take:** tile-sized shapes that tell you the area; glow over darkness; a
  silhouette for each skill that reads at a glance in a crowd.
- **Leave:** effects that don't change as the skill grows. We want them to.

### Diablo II (2000)
- **Look ○:** each element keeps one colour everywhere (fire orange-red, cold
  pale blue, lightning white-yellow, poison green), and a glow of that colour
  shows at the hands as the spell leaves them.
- **Runes on the ground ○:** while a Paladin's aura is on, a glyph of that
  aura turns on the ground under him, a different one for each aura. This is
  the closest classic match to our rune ring.
- **How power grows:** levels change the numbers and the radius ✓ (each aura
  has a radius per level); the picture barely changes ○.
- **Take:** a rune under the feet for a lasting state (Iron Skin, Ash Ward,
  Brine Mend); strict colours for each element.

### Path of Exile (2013–)
- **Look ○:** layered effects: a bright core, a ring or wave, debris, a
  ground decal that stays (burning ground), a light.
- **How power grows ✓:** the drawn size follows the real area **in steps**:
  a skill uses the largest picture that doesn't exceed its real radius.
  Bonuses to area grow the area, so the radius grows by its square root.
- **Take:** the picture's size is the size of the area hit (Flashfire with
  Wide Ring must *look* three tiles wide), and it grows in steps you can see.
- **Leave ○:** at end game the screen fills with effects. A phone can't afford
  that, so cap the layers.

### Ragnarok Online (2002)
- **Countable power ○:** a bolt spell drops as many bolts as its level, so you
  can count a skill's power on screen.
- **Ground magic ✓:** spells are aimed at the ground (in 3×3 cells); a circle
  shows under the caster while casting ○.
- **Take:** power you can count: one rune lights for each kill-power stack.

### MU Online (2001)
- **Gear glow ✓:** items at +7 and +8 glow slightly in the item's colour, and
  at +9 the glow is stronger.
- **Look ○:** bright, saturated and flashy: the cartoony end of the genre.
- **Take:** glow that steps up at set levels. **Leave:** the saturation and
  the constant glare.

### Lineage II (2003)
- **Weapon glow ✓:** enchanted weapons glow from +4, white turning blue as the
  number climbs and red from +16. Later updates added new looks at fixed steps
  (+4, +10, +16, +20 and on).
- **Take:** a colour ladder that runs hotter with power, for end game. The
  Sellsword's power can show on his blade, not round him.

### Lost Ark (2018–)
- **Talents change the picture ✓:** a skill's "tripod" upgrades change its
  element and form: a strike turned to water leaves a cold zone, a charge
  turned to fire burns, a storm turns red.
- **Magic circles ○:** rune circles open under many casts.
- **Take:** every capstone talent changes how its ability looks, not only its
  numbers (section 7).

## 3. One effect, in parts

**Phases.** Wind-up (a glow at the hands; the rune ring opens) → release (a
flash; the slash or bolt leaves) → travel (the projectile and its streak) →
impact (a burst, sparks, a flash of light, the hit sound) → linger (smoke,
scorch, embers fading). Keep the wind-up under 0.2 s on basic skills; make the
impact 2–3 fast frames and the linger long and soft.

**Frames.** Flipbooks at 10–15 fps look right for the period (Mir's chunky
timing). The game adds the smooth part itself: spin, scale, fade.

**Layers.** At most four at once on a phone:
1. **Ground:** the rune ring or a decal, laid flat on the floor (squashed to
   2:3, as the 96×64 tile is).
2. **Body:** the swirl, slash or bolt (additive).
3. **Sparks:** particles.
4. **Light:** a point light in `lighting.gdshader` for the flash.

Glow is additive; smoke uses normal blending (additive smoke turns the night
grey).

**Shape tells you the area.** A ring hits all round; an arc hits in front; a
line hits a row; a column hits one target.

**Scale.** Everything is real size (the hero is 88 px, a tile 96×64). A
one-tile effect is about 96 px across; Flashfire at two tiles is about 400 px.

## 4. Grows with power: our ladder

Grow **in steps you can count, never smoothly**. Size always equals the real
area. Brightness, frames and particles show power; form changes show talents;
runes show kill power.

| Step | When | What changes | Layers |
|---|---|---|---|
| 0 | Basic hit | A weapon arc or a small spark at the hit; no rune | 1 |
| 1 | Ability, first rank | Its element's body, a glow at the hands on the cast; the size is its real range | 2 |
| 2 | Talent ranks (Kindling, Searing, Sharp Salt…) | A brighter core and more sparks each rank; a faint ring with its runes unlit | 2–3 |
| 3 | Capstone talent (Wildfire, Wide Ring, Reaper…) | The form changes (section 7); a white-hot core; a decal that stays | 3 |
| 4 | Kill power (Fury, Cinders, Tithe: 5 stacks) | The marked ability's ring lights **one rune for each stack** | 3–4 |
| 5 | Empowered cast (5 stacks spent) | A full ring with all runes lit, a second ring turning the other way, the ring echoed under the target with its shockwave (owner, 2026-11-30: keep it), a flash of light, a short hard sound; the HUD ring already flashes gold (T46) | 4 |
| Later (v0.2) | Higher levels, new gear tiers | A colour ladder running hotter (ember → white-gold → blue-white, as Lineage II does); gear glow at set levels (as MU does) | — |

Pictures, one per class, each a mock-up at true scale in the Warrens with the
real sprites and our own runes (the target, not the game):
`tools/mockups/effects_ladder.png` (Firebolt, Ashcaller, Cinders),
`effects_ladder_cleave.png` (Cleave, Sellsword, Fury: the echo is a small ring
under each foe struck, with no shockwave, as the foes stand within a tile) and
`effects_ladder_salt_charm.png` (Salt Charm, Saltbinder, Tithe).

Step 5 is Later's "a distinct animation and effect for the empowered cast"
(PLAN.md, v0.2: Kill power beyond damage).

## 5. The rune ring (ours)

- **Glyphs:** our own set, 12–16 of them, cut like carved stone (straight
  strokes and dots), in the UI's gold. Each class has its own set: the
  Sellsword's Fury in angular cuts, the Ashcaller's Cinders in flame tongues,
  the Saltbinder's Tithe in crystals and knots. No real or borrowed alphabet.
- **Built as:** one atlas of glyphs and one shader on a flat quad on the
  ground. Its uniforms are the radius, the glyph count, how many are lit,
  spin, colour and power. That costs one draw call, and power is just a
  number.
- **Size:** the ring's radius is the ability's area; at least 0.75 tile when
  it sits under the hero. The runes fill the ring's band, about 40 px across
  at true scale (owner, 2026-11-30: "make the runes bigger"), so they read as
  glyphs, not sparks.
- **First draft:** the mock-ups' sigils are shaped so none reads as a letter.
  Cinders: a zigzag tongue, a twin fork, a cup, a spiral, a teardrop. Fury: a
  fang, crossed cuts, a stepped bolt, a broken chevron, a shield. Tithe: a
  crystal, a knot, a crystal spray, a wave, a ring knot.
- **Where:** under the hero for a cast or a lasting state, under the target
  for a strike.

## 6. Elements and colours

| Class | Element | Body | Runes |
|---|---|---|---|
| Sellsword | Edge and fury | White-gold arcs, dust, sparks (no steel blue) | Deep red-gold |
| Ashcaller | Fire and ash | Orange core turning white-hot; grey ash smoke; embers | Ember orange |
| Saltbinder | Salt, brine, the drowned | Pale salt crystals; teal brine; dark-water green for rot and the Drowned | Pale teal |

Monsters keep their own colours (Old Ember, Vael), so a player can tell their
effects from his. In a dark world effects are the brightest thing on screen, so
keep them less saturated than MU's and give them a dark smoky edge to stay
gritty.

## 7. First ideas for today's abilities

| Ability | Shape | Capstone changes it to | Free source to try |
|---|---|---|---|
| Cleave | An arc sweeping all round the hero (1 tile) | Reaper: a double arc with a red edge | Kenney `slash_01–04`; Cethiel's arcs |
| Iron Skin | A rune ring under the feet; a stone-grey shell that flickers when hit | Unbroken: a gold-green pulse of healing | Kenney `magic_01–02` + our runes |
| Shoulder Rush | A speed streak and dust, a star burst on impact | Battering Ram: a one-tile shockwave | Kenney `trace_*`, `scorch_01` |
| Firebolt | A glow at the hands, a bolt with an ember trail, a burst on hit | Wildfire: a one-tile splash and a scorch decal | Fire-and-spell `fireball2`; Viktor Hahn's fireball (CC-BY) |
| Flashfire | A ring of fire spreading to 2 tiles | Wide Ring: 3 tiles, a second ring | Particle Effects 1, `particlefx_09` |
| Ash Ward | A grey ash swirl round the hero over a rune ring | Burning Ward: embers burst when bitten | Kenney `twirl_01–03` tinted grey |
| Salt Charm | A thrown charm glinting, a burst of salt crystals | Marsh Rot: green rot drifting on the foe | Kenney `star_*`, `spark_*` |
| Brine Mend | A teal ring rising, droplets | Salt Circle: a white salt ring on the ground while it heals | `particlefx_14`; Kenney `light_01` |
| Bind the Drowned | A summoning circle (our glyphs), dark water rising | Two Bound: two circles | Teleport circle (CC0) for a test only |

## 8. Phone budget

- Pack every effect into **one atlas no wider than 2048 px**, so effects of one
  blend mode batch together (CLAUDE.md: mixed small textures break batching).
- Flipbook frames 128–256 px, about 12 frames; the ring is a shader, not frames.
- About 20 effect sprites on screen at most. Draw calls stay under 400; check
  with `perf_render.gd` once a card adds effects.
- Every effect is a named PNG slot (`fx_<id>_<n>.png`), so paid art can replace
  it later.

## 9. Free sources (searched 2026-11-30)

Preview sheet: the session's `vfx_candidates.png` (not committed). Every source
is on OpenGameArt; CC0 unless marked.

- **Kenney Particle Pack:** 97 greyscale 512 px sprites to tint (swirls,
  slashes, magic rings, sparks, flares, streaks). The base to start from.
- **Fire and spell animations:** rendered fire, 512 px, about 65 frames each
  (fireball, bursts, wall, torch, barrier).
- **Animated Particle Effects 1:** rings of fire, ice, arcane, gold and ash, in
  1024 px sheets of 8×8 frames.
- **Weapon Slash Effect (Cethiel):** five sword arcs in four colours, 126×150.
- **Teleport circle / fire trap rune:** rune circles, for a test only (the
  glyphs are someone else's).
- **Spell Animation Spritesheets (Viktor Hahn), CC-BY 4.0** (credit line
  needed): high-res fireball, freeze, heal, smoke.
- **Free VFX Asset Pack (CodeManu):** a mixed set; the vortex, the ring,
  "Charged" and the impact are usable, and the cartoony and pixel ones are not.
- **Not checked** (their sites are blocked in the cloud environment):
  - Unity Labs' CC0 flipbooks of smoke, fire and explosions.
  - JangaFX's CC0 volume simulations, to render in Blender with our camera.
  - PVFX Foundry Thirteen, listed as CC0 but 96 px.
- **Skip** the pixel-art packs (StarsteelGaming, Gothicvania, 2D Spell
  Effects): they clash with the pre-rendered look.

## 10. Comparison log

One row per effects card or gate: the shot, which step of the ladder (section
4) it is meant to be, and the verdict against this file.

| Date | Skill | Step | Shot | Verdict | Next |
|---|---|---|---|---|---|
| 2026-11-30 | Firebolt | 0–5 | `tools/mockups/effects_ladder.png` | The target picture (a mock-up, not the game). Owner: keep the echo ring; runes bigger (done) | Swirls and slashes first; the ring when kill power gets its effect |
| 2026-11-30 | Cleave | 0–5 | `tools/mockups/effects_ladder_cleave.png` | The target picture for the Sellsword (a mock-up) | |
| 2026-11-30 | Salt Charm | 0–5 | `tools/mockups/effects_ladder_salt_charm.png` | The target picture for the Saltbinder (a mock-up) | |

## Sources

- Mir 2's skills: [LOMCN wiki, Warrior](https://www.lomcn.net/wiki/index.php/Warrior), [LOMCN wiki, Wizard](https://www.lomcn.net/wiki/index.php/Wizard), [Mir Arcadia, Wizard skills](https://mirarcadia.com/guide/classes/wizard-skills/), [RaGEZONE server thread](https://forum.ragezone.com/threads/legend-of-mir-2-server-halloween-event-in-a-week.1168628/)
- Diablo II's aura radii: [Fextralife, Blessed Aim](https://diablo2.wiki.fextralife.com/Blessed+Aim), [Fextralife, Offensive Auras](https://diablo2.wiki.fextralife.com/Offensive+Auras)
- Path of Exile's picture and area: [forum: visual vs hitbox](https://www.pathofexile.com/forum/view-thread/1526200), [wiki: area of effect](https://pathofexile.fandom.com/wiki/AoE)
- Ragnarok's ground magic: [Renewal skill list, Sorcerer](https://renewal.playragnarok.com/gameguide/classes_skill.aspx?c=46)
- MU Online's item glow: [Webzen guide library](https://muonline.webzen.com/en/gameinfo/guide/detail/32)
- Lineage II's weapon glow: [Gamemeca](https://www.gamemeca.com/view.php?gid=53927), [update timeline](https://time.graphics/line/601975)
- Lost Ark's tripods: [Death Sentence](https://lostark.fandom.com/wiki/Death_Sentence), [Steed Charge](https://www.invenglobal.com/lostark/skill/2003001/steed-charge), [Released Will](https://www.invenglobal.com/lostark/skill/2020001/released-will), [patch overview (Red Storm)](https://maxroll.gg/lost-ark/news/november-class-balance-patch-overview)
- Free packs: [Kenney Particle Pack](https://opengameart.org/content/particle-pack-80-sprites), [Fire and spell animations](https://opengameart.org/content/fire-and-spell-animations), [Animated Particle Effects 1](https://opengameart.org/content/animated-particle-effects-1), [Weapon Slash Effect](https://opengameart.org/content/weapon-slash-effect), [Teleport circle](https://opengameart.org/content/teleport-circle-sprite-sheet), [Fire trap rune](https://opengameart.org/content/fire-trap-rune-animation-sprite-sheet), [Spell Animation Spritesheets](https://opengameart.org/content/spell-animation-spritesheets), [Free VFX Asset Pack](https://opengameart.org/content/free-vfx-asset-pack), [Unity Labs flipbooks](https://unity.com/blog/engine-platform/free-vfx-image-sequences-flipbooks), [JangaFX sims](https://www.cgchannel.com/2022/04/download-15-free-smoke-fire-and-dust-sims-in-vdb-format)
