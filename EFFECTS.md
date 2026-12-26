# Mir Reborn — effects reference (strikes and spells)

Written for the owner on 2026-11-30, from an online search of how games like ours
draw their skills. It is the yardstick for every effects card: read it before
one, then put the card's screenshot beside the ladder in section 4 and add a row
to the comparison log at the end. **A first pass is in the game** (owner,
2026-12-02: "implement them in motion"): `fx.gd` plays every ability's effect
from these designs (the Crypt Keeper is not a game system yet); its textures are
`fx/`, drawn by `tools/fx/gen_fx.py`.

**A side project** (owner, 2026-12-02; "Side project: effects" in `plan/sessions.md`): effects
sessions touch only this file, `tools/fx/` (the scripts that draw the
mock-ups; `bash tools/fx/render_all.sh` redraws them all) and
`tools/mockups/effects_*.png`. They never edit PLAN.md, CLAUDE.md or the
game. CI skips their pushes, and their pull requests can be merged any time. The first pass into the game (`fx.gd`, `fx/`,
`tools/tests/fx.gd`) was built on the owner's word in an effects session, so
that branch runs CI.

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
- Variety (after the ladders): **one attack for each class has the same move
  that scales through the game** (the rune ring, sections 4–5); the other
  effects complement that style without being too similar. Self-buffs get a
  glyph above the head, as Mir 2's Taoist buffs show one, made a complex rune
  (section 5b).

Three kinds of effect, then:

| Kind | Abilities | Its mark |
|---|---|---|
| Signature attack | Cleave, Firebolt, Salt Charm | The rune ring under the hero that lights with kill power (sections 4–5) |
| Self-buff | Iron Skin, Ash Ward, Brine Mend | A sigil above the head and an effect on the body (5b) |
| The others | Shoulder Rush, Flashfire, Bind the Drowned | Motion, ground or water; no runes but the power move's (5c) |
| Familiar | The Crypt Keeper (working name; Saltbinder; designed, not built) | Bone, grave dust and teal: skeletons rising, hands from the floor, cords of vertebrae (5d) |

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

**Few clean lines** (owner, 2026-11-30, on Cleave: "looks a little digital
... needs less lines"). Effects are glows, smears, dust and sparks, not
outlines:
- runes stand alone on the floor in a soft glow, with no circles round them;
- every glow is feathered, with no hard edge where it starts or stops;
- a blade's trail is broken up like motion blur, not drawn as a neon line;
- a hit is a flash and sparks, not drawn cuts.

Spells keep their runes (owner, 2026-11-30): Firebolt's and Salt Charm's
rings, with their circle lines, stay as they are ("they are spells").

Motion will soften a still further, but a still has to pass first.

**Fire from the ground burns from the feet up** (owner, 2026-11-30): when
fire on the floor reaches a mob, the hit is a short torch of fire rising
from under it, about the mob's height, not a radial burst at its chest. A
bolt that bursts in the air (Firebolt) keeps its burst.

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
| 4b Ready (5 stacks held; T159, T160) | The power move can be cast | A rim of the power colour round the hero's own outline (about 2 px inside it, a fainter halo 4 px outside), breathing over 1.6 s: Fury flickers like a live current with a short crackle down the blade arm, Cinders licks upward with embers off the shoulders, Tithe swells like a tide with salt glittering in it and a drop of brine from the hand. One flare and a flash at his feet when the fifth stack lands, a faint light while it lasts, it flickers before a stack is lost and goes out in 0.15 s when spent. Owner, 2026-12-18: "Some kind of aura that is subtle but visible on the character itself". As he walks he leaves a trail (T160, section 5c): burning prints, crimson lightning to the floor, or brine prints crusting to salt | 1 |
| 5 | Empowered cast (5 stacks spent) | The power colour (section 6); a full ring with all runes lit, a second ring turning the other way, the ring echoed under the target with its shockwave (owner, 2026-11-30: keep it), a flash of light, a short hard sound; the HUD ring already flashes gold (T46) | 4 |
| Later (v0.2) | Higher levels, new gear tiers | A colour ladder running hotter (ember → white-gold → blue-white, as Lineage II does); gear glow at set levels (as MU does) | — |

Pictures, one per class, each a mock-up at true scale in the Warrens with the
real sprites and our own runes (the target, not the game):
`tools/mockups/effects_ladder.png` (Firebolt, Ashcaller, Cinders),
`effects_ladder_cleave.png` (Cleave, Sellsword, Fury; reworked, see section 7:
seven panels, the later move in two moments; the echo is a small ring under
each foe the second strike reaches, with no shockwave) and
`effects_ladder_salt_charm.png` (Salt Charm, Saltbinder, Tithe).

Step 5 is Later's "a distinct animation and effect for the empowered cast"
(`plan/later.md`, v0.2: Kill power beyond damage).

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
- **Where:** under the hero when a signature attack is cast; its echo under
  the target (Firebolt, Salt Charm) or a small one under each foe the second
  strike reaches (Cleave). Cleave's first rank splashes a half ring in front
  (four runes, set between the foes), and its later move closes it into the
  full ring. Only the three signature attacks have it.

## 5b. Self-buffs: a sigil above the head

Picture: `tools/mockups/effects_buffs.png`. Second pass, 2026-11-30: each
row shows the buff, then with its capstone, then its power move.

- **The sigil:** a complex rune about 52 px across, glowing above the head
  for as long as the buff lasts, with a thread of motes falling to the head
  and its light on the hair and shoulders. It is upright, not laid on the
  floor, so it never reads as the ring. One for each class, built from that
  class's glyphs:
  - Iron Skin: a hexagon shield cut with a fang.
  - Ash Ward: a flame curling into a spiral, in a circle.
  - Brine Mend: a knot of brine in a crystal diamond.
- **Grows with the capstone:** the sigil gets richer (about 66 px): a second
  hexagon and spokes, flame tongues round the circle, an outer ring with four
  crystals.
- **The sigil glows**, as Mir's Taoist glyphs do, a little quieter than in
  the first pass. The body effects are physical and give off no light, after
  what the owner chose for Cleave and Bone Link: no outlines, no neon.
- **On the body:**
  - Iron Skin: the hero partly turned to pale, weathered stone (the Warrens'
    wall texture, about 60% over the body), cracked, shedding dust and stone
    chips. It replaces the pale outline.
  - Ash Ward: silky grey strands of ash circling the waist, braided like
    Bone Link's, the far side behind the hero, with flakes of ash drifting.
  - Brine Mend: drops of brine spiralling up the body (small drops of water
    with a bright point, no glow), shrinking as they rise, with a soft
    ripple at the feet.
- **Capstones add a second element:**
  - Unbroken: pale gold-green motes of healing rising, laid over the scene.
  - Burning Ward: embers caught in the ash.
  - Salt Circle: a ring of plain white salt on the floor, with no glyphs.
- **The power move** (section 6) is the capstone in the class's power colour:
  - Iron Skin: the sigil and the cracks in the stone turn crimson.
  - Ash Ward: the sigil and the embers turn blue-edged white.
  - Brine Mend: the sigil and the brine turn deep blue; the salt stays white.
- **Fading:** in the last seconds the sigil flickers and dims, so the player
  sees the buff running out (still to be drawn).

## 5c. The others: motion, ground, water

Picture: `tools/mockups/effects_others.png` (Shoulder Rush and Bind the
Drowned: the ability, its capstone, its power move; Flashfire: the ability and
its capstone). No runes and no sigil at their ranks, so those stay the marks
of the other two kinds. A power move (the empowered cast) may wear the class's
glyphs upright or seared into the floor, never as the flat ring under the
hero (owner, 2026-11-30: "add some runes to jazz it up, maybe for the power
move"; drawn for Flashfire, Battering Ram and Two Bound), scattered, never
set evenly round a circle.

- **Shoulder Rush** (second pass, 2026-12-02, in the style settled on for
  Cleave, Bone Link and the self-buffs: few lines, no neon, physical). The
  charge shows in what it does to the floor and the air, with no lines or
  tints:
  - *The rush:* three faint afterimages of the stride, the sprite itself
    blurred along its path (untinted, giving off no light); a dust wake
    kicked from his heels, the older puffs bigger, higher and fainter; two
    skid marks scuffed into the floor where he plants his feet. The hit is a
    soft flash, a few gold sparks and dust knocked off the foe, who staggers
    back half a step, blurred. The speed lines, the star and the upright arc
    are gone.
  - *Battering Ram:* the floor under the target cracks (the Warrens' crack
    decals) and a ring of dust rolls out a tile round it, its near half
    passing in front of the foes' legs, grit thrown past it. The foes beside
    the target are struck (a smaller flash, sparks, a puff of dust) and
    pushed aside. The glowing ring is gone.
  - *The power move:* Battering Ram in the Sellsword's crimson. The cracks
    burn crimson from inside; five Fury glyphs are seared into the floor
    between the foes (dark burnt grooves with embers in them); the flash and
    sparks are crimson and so is the light on the dust. The dust stays dust.
- **Flashfire** (owner, 2026-11-30; storyboard `tools/mockups/effects_flashfire.png`):
  called down as a straight, thick pillar of fire that falls directly to the
  ground from above the head and rolls out as a wave. It happens in three
  moments:
  1. The call: the pillar falls, with a small ring of orbs at its top and a
     glow on the floor where it will land.
  2. The wave: it lands, and a low curtain of fire rises round it and rolls
     outward, its lip curling out in a gentle scallop, small flames
     flickering all along its top (owner: so it reads as fire, not a glowing
     ring), orbs riding the crest.
  3. The reach: the crest is lower the further it runs, and the fire dies
     back behind it (owner: more real; then "increase the effect much
     more"). Fire fills a band nearly three fifths of the radius deep behind
     the crest: flames as tall as the crest just behind it, shrinking and
     dimming toward the centre, scattered and small at its inner edge.
     Inside that band, round the hero, the floor is burnt out, with embers
     and wisps of smoke. Under each foe it passes, a short torch of fire
     rises from the ground, about the mob's height. It is drawn behind the mob
     and, fainter, over it, so the mob stands in the flames (owner: from the
     ground up, not a radial burst). The pillar dissolves from the top.

  Owner's second pass: the pillar straighter and thicker, the flow less
  fractal (smooth, no crust or veins), no traced lines, a wave. **Stronger,
  higher and further:** at first rank 2 tiles, a pillar from 165 px above the
  feet and 46 px wide, a crest 40 px high near the centre and 24 px at the
  reach. With Wide Ring 3 tiles, 235 px, 62 px wide, a 54 → 32 px crest, 12
  orbs instead of 8.

  **The power move** (the empowered cast, storyboard panels 7–9) is all of
  this again, bigger, with runes. The pillar starts 300 px up and is 76 px
  wide. It reaches 3.5 tiles on a 66 → 40 px crest, and its band of fire is
  deeper. Our Cinders glyphs appear in three places:
  - round the pillar's top during the call, in place of the orbs;
  - riding the crest, in place of the orbs;
  - seared into the floor behind the wave, glowing among the dying flames
    and fading toward the centre as the fire dies.
- **Bind the Drowned** (second pass, 2026-12-02): real water, with no rim
  drawn and nothing glowing on its surface.
  - *The binding:* a pool of black water opens on the floor, its edge
    uneven, the floor round it dark with damp. The light lies in a sheen on
    its far half, broken by ripples spreading from the Drowned, and a faint
    cold teal glow lies far down in it (in place of the soft teal rim). The
    Drowned rises to the thighs: its reflection dark and rippled under it,
    thin broken streams running down its body, water falling off its arms in
    drops, a broken ring of foam at the waterline, drops thrown up as it
    breaks the surface. The caster lets salt trickle from her hand (pale
    grains, no glow) in place of the teal glow at her hand.
  - *Two Bound:* two pools; the first Drowned nearly out of the water (to
    its knees), the second, further off, to its waist.
  - *The power move:* Two Bound in the Saltbinder's deep blue. The water is
    deep blue-indigo, the glow in it deeper; a crust of white salt rings each
    rim, and three Tithe glyphs are crusted in salt on the wet floor by each
    pool, a deep-blue glow beneath them. Both Drowned stand further out. The
    salt stays white (section 6's white core).
- **Salt Charm's power move: a Catherine wheel of salt** (T157). T152's spin
  worked, but the owner at Gate 16b: "Works well but is a little subtle, it
  doesnt wow like the other classes power move", and chose "a cathrin wheel
  effect for the salt that spreads out". The stepped turn stays (no Spin
  clip); round it:
  - *The wheel* (`fx_salt_wheel`, 8 frames through the turn): salt flung off
    both hands as he turns, each grain flying on from where it left him and
    falling, so the grains lie along two arms winding once round him and
    spreading wider through the turn; bright at his hands (the light row, in
    Tithe's power colour), falling as grains further out (the salt row,
    sun-lit, streaked along its flight, its shadows on the floor). The salt
    is pale turquoise (owner, on the target: "Make the salt pale turquoise";
    later "All his salt"; on T185's drafts "Paler", then "B: a hint": the
    charm's shards, Salt Circle and Bitter Mark's glyph and crust are white
    with a hint of it, a quarter of the way).
    The crystals now leave from the wheel's rim.
  - *The burst* (`fx_salt_burst`, 5 frames out, 3 dying): at the turn's end
    a low wave of deep-blue light rolls out over the floor to about 4 tiles,
    a flash at his feet, salt thrown out; the crystals carry the charm on to
    the foes beyond. The Tithe ring stays under him.
  - Rendered like every effect (owner: 1:1, compressed, though the target's
    grey renders looked sharper: the game draws its 1280 x 720 picture 1.5x
    on a 1920 x 1080 screen or a phone).
- **The trails: what he leaves behind while the power move is ready** (T160).
  Owner, 2026-12-18: "Wizard - burned footsteps behind. Sellsword - red
  lightning arcing out the the floor where hero has been. Salt binder - some
  combination of the above that suits the ability and colour scheme." On the
  target: "Brighter and short lived", and prints at 1.5 times a real boot.
  About a mark a tile, only while he walks, gone in about two seconds:
  - *Ashcaller:* burning footprints. Each is ember-bright at the ball and the
    heel, cools through orange to a few last embers, and leaves a charred
    print that fades. Cinders burn what they touch.
  - *Sellsword:* no prints. About every two tiles a crimson fork leaps from
    his heels to the floor where he stepped, cracks it with light, and a low
    arc runs back to the last strike. A dark copy lies under each arc: red
    light added to pale cobbles turns orange-white without it.
  - *Saltbinder:* the two together in brine and salt. Prints of brine dry to
    a crust of T157's pale turquoise salt, a thin broken thread of deep-blue
    light runs from each to the next (its own strip: `fx_arc` read as
    lightning), and now and then a drop off his hand rings in the newest.

## 5d. Familiars: the Drowned Captain (was the Crypt Keeper)

Storyboard: `tools/mockups/effects_crypt_keeper.png` (drawn as "the Crypt Keeper",
a stand-in: a skeleton with a drawn shroud and scythe).

**A first playable is in the game** (owner, 2026-12-03, `crew.gd`): the
Binding tree became the familiar's, and Bind the Drowned left the game. The
familiar is **the Drowned Captain**, and his skeletons are **his drowned
sailors** (owner: "drowned captain, they can be his sailors"). Built so far:
- the ability (id still `bind_drowned`, so saves keep it) raises the Captain
  out of black water two tiles from the hero, for 40 s (Long Binding adds
  10 s a rank); he follows the hero and strikes;
- a sailor rises round him every 4 s, up to five, and a new one when one
  falls; they go for the foes near the hero; they wear the Warrens' skeleton
  sprites, tinted sea-green so they never read as the enemy's;
- every 6 s he roars (no effect, the owner's invisible taunt) and every foe
  within 3 tiles turns on him for 3 s. Monsters now hit the crew: a taunted
  one goes for the Captain, one with a crew member beside it and the hero out
  of reach bites that one. If the Captain falls, his crew sinks with him;
- **Grasping Deep** (the capstone, in Two Bound's place): with all five up,
  the hands grab at every foe within 3 tiles of a sailor each second, small
  damage and half speed;
- the power move raises three sailors with him, the water deep blue with salt
  and Tithe glyphs round his pool;
- each rises out of its pool of black water, cut at the water line as he
  climbs (`rise.gdshader`), water running off him; one who falls goes down in
  dark water and grave dust.

Not yet built: Bone Link, the debuff stacks and their pips, the Captain's own
render (he wears the Drowned's sprite, a little larger), a beckon for the
taunt, and the numbers' balance.

**The owner's design (2026-11-30).** The Saltbinder's familiar manager. It
doesn't replace Salt Charm, which stays the class's signature attack.
- It raises a skeleton every few seconds, up to five, and raises a new one at
  the same pace when one falls.
- It defends the hero and steers its skeletons' aggro. It tanks, with area
  taunts.
- With five skeletons up, hands grab out of the floor at every mob within 3
  tiles of a skeleton: small damage, and a 50% slow.
- A possible move, **Bone Link**: a tendril leaves the hero and lashes from
  skeleton to skeleton, back and forth, up to 10 passes. It travels rather
  than staying whole, fading out behind after each second connection.
  Anything within one tile of it takes damage on every global tick. It
  heals the party (hero, Keeper and skeletons) for double the damage it
  deals, with the numbers balanced later if that proves too strong. Two are
  visible at a time, four in the power move.
- It plays as a build that stacks damage-over-time debuffs, alongside Salt
  Charm's Marsh Rot.

**Its look:** a scythe, and ragged clothes over its bones. Its art would be a
Blender render like the other characters: a skeleton rig with cloth and a
scythe.

**Its effects:**
1. **Raising:** a skeleton claws up out of a dark hole in the floor, with
   grave dust, bone chips and a teal glow from below. The Keeper's scythe
   glows as it calls.
2. **The taunt** is invisible (owner, 2026-11-30): no ring, dust or marks.
   The Keeper beckons with both hands, an animation to make with its render
   if it fits combat's pace, and every mob near turns on it.
3. **The grasping hands** (five up): pale, see-through bony hands reach from
   small dark holes round each mob near a skeleton. A cold grey mist round
   the legs shows the slow, and puffs of grave dust show the bites. They have
   no glow and cast no light (owner: ghostly, no fluorescence).
4. **Bone Link** (owner, 2026-11-30): each tendril starts at the hero and
   lashes skeleton to skeleton. Only its last two connections show: it fades
   to nothing at its oldest end and is strongest at its head. Anything within
   a tile of it is hurt on each tick, and it heals the party.

   **Its look** follows the owner's reference picture of ethereal silk:
   - **Strands:** each tendril is a bundle of fine, silky strands of smoke
     braided round one line, sagging between skeletons. The strands share
     one slow rhythm with staggered phases, so they twist round each other
     instead of scribbling.
   - **Layers:** fine filaments over a few wider, softer ribbons, from faint
     to dense, fanning out loosely at the head with a soft pale bloom.
   - **Colour:** the reference's pale silver-blue.
   - **No light:** translucent strands laid over the scene; it gives off no
     light and casts none (owner: "ghostly but not any fluorescence").

   It replaced, in turn, the green cord with a black core, the grit and the
   haze. A mob it strikes gives off a puff of pale dust, not a flash. Its
   healing shows as pale motes rising from each ally it runs through (the
   hero and the skeletons). The power move sends four at once, in a deeper
   violet-indigo.
   **Opacity** (owner, 2026-11-30): the tendrils and the floor hands (bones,
   holes, the mist of the slow and the bites) are drawn at 75% opacity, after
   a try at half, so they read as ghostly rather than solid.
5. **The stacks:** hands, links and Marsh Rot all land on one mob. A row of
   five small diamonds over its head shows the stack count (a UI suggestion).

Its colours are the Saltbinder's: teal magic, bone white and grave dust,
and Bone Link's pale silver-blue strands, ghostly, with no light of their
own (violet-indigo in its power move). Its power
move takes Tithe's deep blue (section 6).

**Decided (owner, 2026-12-03):**
- **Where it sits:** the Binding tree became the familiar's; Bind the Drowned
  left the game.
- **When:** a first playable now (above): allies the game manages (up to six)
  and a taunt are built; stacking debuffs wait for Bone Link's round.
- **The name:** the Drowned Captain and his drowned sailors.

**Still open:** the numbers (the pace of raising, the damage, the stack cap),
balanced later, as for Cleave.

## 6. Elements and colours

| Class | Element | Body | Runes | Power move |
|---|---|---|---|---|
| Sellsword | Edge and fury | White-gold arcs, dust, sparks (no steel blue) | Deep red-gold | Bloodier: arcs and runes crimson |
| Ashcaller | Fire and ash | Orange core turning white-hot; grey ash smoke; embers | Ember orange | Hotter: blue at the flames' edges and halo, as a gas flame; the body orange, the heart white-gold |
| Saltbinder | Salt, brine, the drowned | Pale salt crystals; teal brine; dark-water green for rot and the Drowned | Pale teal | Deeper: deep-sea blue-indigo, a white salt core |

**The power move's colour** (owner, 2026-11-30: "a slight colour change for
the special version"; before and after in `tools/mockups/effects_power_colours.png`,
with Battering Ram and Two Bound added on 2026-12-02).
The rule is the same for every class:
- **The element one step further:** fire hotter, the blade bloodier, the sea
  deeper. It stays in the class's family, so the move is still recognisably
  the same move.
- **A white core in all three.**
- **The light follows:** the light the effect throws on the floor and the
  figures takes the new colour; the world's own colours don't change.
- **Only the power move:** the colour shift appears only on the empowered
  cast, so a player learns that it means the power has been spent.
- **One exception, the ready aura** (T159): the same colour sits faintly on
  the hero while the move is ready, so the player learns it before it shows.

It is one pass over the effect's own layers: their brightness is mapped
through the class's power ramp. In the mock-ups that pass is `emp.py`; in
the game it is `power.gdshader` (T119b), one shared material a class on every
light part an empowered cast makes. The fire keeps 30% of its own colour, so
it still reads as fire; the other two keep 15%. The game maps each part on its
own, where `emp.py` mapped the summed screen, so the fire's stops sit lower and
its gain is 1.0 (only its faint edges go blue; its parts overlap into the
white-gold heart).

Monsters keep their own colours (Old Ember, Vael), so a player can tell their
effects from his. In a dark world effects are the brightest thing on screen, so
keep them less saturated than MU's and give them a dark smoky edge to stay
gritty.

## 7. Today's abilities
When each hurts its foe (2026-12-25: on arrival, never on the press; `fx.arrivals`): Cleave and Shoulder Rush 0.17 s, Sunder 0.2, Firebolt 0.12 to 0.32 by
the distance, Salt Charm 0.28 to 0.45, Flashfire 0.14 to 0.52 as its wave passes. Bitter Mark is a curse and takes hold at once.


| Ability | Kind | Shape | Capstone changes it to | Free source to try |
|---|---|---|---|---|
| Cleave | Signature | A half-moon sweep in front, striking the three in front; a half ring of Fury runes splashes on the floor | Reaper, the final form, a thunder strike: a full turn striking all within 2 tiles, the ring closing, while electricity gathers in a column round the hero (wide at the base, thinning to forks above his head, growing through the turn); it ends in a two-handed blow into the floor in front; a bolt of lightning strikes the same spot and runs on through the floor as a cone, and lightning spikes up from the ground under every mob it reaches (the three in front take double). T158: the power move's crimson mark on each foe, each strike, holds about half a second (0.03 in, 0.15 held, 0.32 out), its sparks slower; Reaper's bolt holds 0.5 s; a normal Cleave's stays 0.18 s. Owner, 2026-12-18 ("Cleave still doesn't do a second animation"): the power move's second strike is a second swing, the hero's Attack clip and the whole effect again in crimson (`fx.strike_again`: the sweep, the runes, the marks; Reaper's turn, column and thunder), even when the first strike killed every foe it struck (owner: "Always swing twice, just for show") | Drawn in code |
| Iron Skin | Self-buff | A shield sigil above the head; the hero partly turned to pale cracked stone, shedding dust | Unbroken: a richer sigil, healing motes rising; power move: the cracks crimson | The Warrens' wall texture; drawn in code |
| Shoulder Rush | Other | Blurred afterimages, a dust wake, skid marks; a flash, sparks and dust on the hit | Battering Ram: a ring of dust rolls out a tile, the floor cracks, the foes beside struck; power move: the cracks crimson, Fury glyphs seared into the floor | Kenney `smoke_*`; the Warrens' crack decals; drawn in code |
| Firebolt | Signature | A glow at the hands, a bolt with an ember trail, a burst on hit; the Cinders ring | Wildfire: a body of flame over the target, tallest at its heart (`fx_wildfire`, T118b), sinking to embers on a scorch | Fire-and-spell `fireball2`, `firespell1`, `torch` |
| Flashfire | Other | A straight, thick pillar falls from above the head and rolls out as a wave of fire, 2 tiles, orbs on its crest | Wide Ring: a higher, thicker pillar; a taller wave, 3 tiles | Drawn in code |
| Ash Ward | Self-buff | A flame sigil above the head; silky grey strands of ash circling the waist | Burning Ward: a richer sigil, embers in the ash; power move: blue-edged | Drawn in code |
| Salt Charm | Signature | A thrown charm glinting on its arc, a burst of salt crystals; the Tithe ring | Marsh Rot: green rot drifting on the foe | Drawn in code; Kenney `smoke_*` |
| Brine Mend | Self-buff | A crystal sigil above the head; drops of brine spiralling up the body | Salt Circle: a richer sigil, plain white salt on the floor; power move: deep blue | Drawn in code |
| Bind the Drowned | Other | Black water opens, a cold glow deep in it; the Drowned rises, streaming | Two Bound: two pools, one Drowned further out; power move: deep blue water, white salt on the rims, Tithe glyphs in salt | Drawn in code |
| The Drowned Captain (first playable; designed as the Crypt Keeper) | Familiar | Skeletons clawing up from the floor; a taunt of bone dust; hands from the floor (five up); Bone Link's tendrils from the hero, skeleton to skeleton, fading two links behind; silky silver-blue strands of smoke, no glow; a tile round them hurt each tick (two at a time, up to 10 passes; four, violet-indigo, in the power move) | Not set (section 5d) | Skeleton sprites; Kenney dust; drawn in code |

**Cleave's rules change with its look** (owner, 2026-11-30): first rank strikes
the three in front, not all within a tile. Reaper becomes the full turn,
ending in a two-handed blow and a thunder strike (owner: "final form thunder
strike"). The bolt runs on through the floor as a cone: lightning crawling
across the ground. Under every mob the cone reaches, the front three
included, lightning spikes up from the ground: a few jagged bolts, wide at
the floor and thinning to forks above the head, like Flashfire's fire from
the feet up. The owner tried three wisps flying to targets in its place, then
chose this. The blow needs a two-handed overhead clip for the Sellsword
(`render_chars.py`); the mock-up borrows the follow-through of today's
one-handed `Attack`.

**The colours.** All the lightning (the column, the bolt, the floor and the
spikes) is one colour, the same from the sky and from the ground (owner): a
pale violet with white cores, so blow, bolt and spikes read as one force.
Violet sits opposite the Sellsword's gold and red on the colour wheel (owner:
"a different but complementary colour"), and stays clear of the Saltbinder's
teal and of steel blue. In the power move the blade turns crimson and all the
lightning red, with white-pink cores and a red flash. (Moonlight white and
ochre earth were tried for an earlier cone, in git history as
`effects_cleave_cone_colours.png`; so were red wisps with black hearts, drawn
by laying a dark core over the glow.)

Its text in `data/talents.gd` changes when an
effects card builds it, and the numbers are balanced later against the other
abilities.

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
| 2026-11-30 | Cleave, reworked | 0, 1, 2, 3 (turn, second strike), 4, 5 | `tools/mockups/effects_ladder_cleave.png` (redrawn) | Owner: a half-moon with a half ring of runes first; later a full turn, then a second strike on the three in front coning out to the foes behind; then fewer lines (runes alone, soft trails and cone, flashes for hits) | Talent text and numbers with the card; the same pass for Firebolt's and Salt Charm's rings? |
| 2026-11-30 | Cleave, final form | 3 (turn, finishing strike), 4, 5 | `tools/mockups/effects_ladder_cleave.png`; `effects_cleave_cone_colours.png` | Owner: the turn ending in a two-handed strike that sends out the cone, in a different but complementary colour (pale violet chosen; moonlight white and ochre earth beside it) | A two-handed overhead clip |
| 2026-11-30 | Cleave, thunder strike | 3 (the turn begins, the turn, the thunder strike), 4, 5 | `tools/mockups/effects_ladder_cleave.png` (eight panels) | Owner: electricity builds in a column during the turn, wide at the base and forking above the hero, growing; a bolt strikes where the two-handed blow lands | A two-handed overhead clip |
| 2026-11-30 | Cleave, power move | 5 | `tools/mockups/effects_ladder_cleave.png` | Owner: the lightning red in the power move (the cone stays violet) | |
| 2026-11-30 | Cleave, the wisps | 3 (thunder strike, the wisps strike), 4, 5 | `tools/mockups/effects_ladder_cleave.png` (nine panels) | Owner: three wisps heading out to targets instead of the cone; the cone-colour sheet retired | |
| 2026-11-30 | Cleave, power move | 5 | `tools/mockups/effects_ladder_cleave.png` | Owner: the wisps red with black centres in the power move | |
| 2026-11-30 | Cleave, the spikes | 3 (thunder strike, the spikes), 4, 5 | `tools/mockups/effects_ladder_cleave.png` | Owner: back to the cone, bringing lightning spikes up from the ground under the mobs, the same colour as the bolt from above (violet; red in the power move); the wisps dropped. Owner: "Perfect" | The target for Cleave's effects card |
| 2026-11-30 | The Crypt Keeper (designed) | raising, taunt, hands, Bone Link, stacks | `tools/mockups/effects_crypt_keeper.png` | Owner's design: a Saltbinder familiar raising up to five skeletons, tanking, hands from the floor, Bone Link; a debuff-stacking build. The Keeper is a stand-in | Where it sits, v0.1 or v0.2, its name |
| 2026-11-30 | Bone Link | rank, power move | `tools/mockups/effects_crypt_keeper.png` | Owner: tendrils between the skeletons, not dots; back and forth up to 10 passes, two seen at a time (four in the power move); green with a black central cord, another colour in the power move (deep blue) | |
| 2026-11-30 | Bone Link | rank, power move | `tools/mockups/effects_crypt_keeper.png` | Owner: from the hero, travelling and fading after each second connection; damage each global tick within a tile; more gritty and dirty, black noise, less neon | |
| 2026-11-30 | Bone Link, the hands | rank, power move | `tools/mockups/effects_crypt_keeper.png` | Owner: the tendrils and the floor hands at half opacity | |
| 2026-11-30 | Bone Link, the hands | rank, power move | `tools/mockups/effects_crypt_keeper.png` | Owner: ghostly but no fluorescence: pale mist and bone laid over the scene, no glow, no light; dust puffs for hits | The Keeper's raising glow and taunt ring still glow |
| 2026-11-30 | Bone Link, the hands | rank, power move | `tools/mockups/effects_crypt_keeper.png` | Owner: back up to 75% opacity; the tendrils heal the party for double their damage (numbers later), shown by pale motes rising from each ally they touch | |
| 2026-11-30 | Bone Link | rank, power move | `tools/mockups/effects_crypt_keeper.png` | Owner's reference picture, "more like this": silky braided strands of smoke, pale silver-blue, no cord or grit; violet-indigo in the power move | The picture isn't in the repo |
| 2026-11-30 | Firebolt, Salt Charm | 0–5 | the ladders | Owner: they look OK with the runes; they are spells (no fewer-lines pass) | |
| 2026-11-30 | The Keeper's taunt | taunt | `tools/mockups/effects_crypt_keeper.png` panel 2 | Owner: invisible; a two-handed beckon if it fits combat | The beckon animation |
| 2026-11-30 | Self-buffs, second pass | buff, capstone, power move | `tools/mockups/effects_buffs.png` | Physical body effects (stone, silky ash, brine), no outlines or neon; the power move in each class's colour | The fading flicker |
| 2026-11-30 | Salt Charm | 0–5 | `tools/mockups/effects_ladder_salt_charm.png` | The target picture for the Saltbinder (a mock-up) | |
| 2026-11-30 | Self-buffs | buff, capstone | `tools/mockups/effects_buffs.png` | Owner: a glyph above the head, as Mir 2's Taoist buffs, made a complex rune | The fading flicker is not drawn |
| 2026-11-30 | Shoulder Rush, Flashfire, Bind the Drowned | rank 1, capstone | `tools/mockups/effects_others.png` | Owner: variety that complements the ring without copying it | |
| 2026-11-30 | Flashfire | call, fall, flow × 2 strengths | `tools/mockups/effects_flashfire.png` | Owner: a pillar from above flowing out like liquid, the orbs and lines kept to direct it; stronger is higher and further | |
| 2026-11-30 | Flashfire | call, wave, reach × 2 strengths | `tools/mockups/effects_flashfire.png` (redrawn) | Owner: pillar straighter and thicker, a direct fall; less fractal; no lines; flows out as a wave; then small flickering flames along the top (done); the hit on each foe a ground-up torch the mob's size, not a radial burst (done); the fire dies back behind the advancing ring, then much more of it (done) | |
| 2026-11-30 | Flashfire, power move | call, wave, reach | `tools/mockups/effects_flashfire.png` panels 7–9 | Owner: the same again, with runes to jazz it up for the power move | |
| 2026-11-30 | The power move's colour | Firebolt, Flashfire, Cleave, Salt Charm | `tools/mockups/effects_power_colours.png`; step 5 of the three ladders and Flashfire's panels 7–9 recoloured | Owner: a slight colour change for the special version, thought through for all four | |
| 2026-12-02 | Shoulder Rush, Bind the Drowned, second pass | rank 1, capstone, power move | `tools/mockups/effects_others.png` (panels 1–3 and 6–8); `effects_power_colours.png` (two rows added) | Owner: in the style settled on (few lines, no neon, physical), Battering Ram and Two Bound their capstones, each with its power move in the class's power colour. Gone: the speed lines, the star and arc, the glowing shockwave ring, the teal rims and sparkles. Now: blur, dust, skid marks, cracks, black water, foam, salt; crimson cracks and seared Fury glyphs, deep-blue water and Tithe glyphs in salt | The owner's verdict |
| 2026-12-02 | Every ability, in motion in the game | 1–5, capstones, power moves | `tools/tests/fx.gd` (`fx_sheet.png`: two moments of each cast in the Warrens) | Owner: "implement them in motion", all of them, now. First pass: Cleave's sweep and half ring, Reaper's turn, column, thunder strike, cone and spikes; Firebolt's and Salt Charm's rings lighting with kill power, bolt and thrown charm, burst, echo; Wildfire's tongues; Flashfire's pillar, wave, crest and torches; the three sigils (flickering as they run out) with stone dust, ash strands and brine drops; Shoulder Rush and Bind the Drowned as in the second pass. Smooth tweens rather than the 10–15 fps flipbooks of section 3 | The owner's verdict in the web build; then the flipbook atlas (section 8), Iron Skin's stone on the body (a shader), the Drowned rising from its pool (it fades in) |
| 2026-12-03 | The Saltbinder in the game; the Drowned Captain | gaps against the mock-ups; a first playable familiar | `tools/mockups/effects_vs_game.png` (every cast beside its mock-up, `tools/fx/vs_game.py`) | Owner: the Saltbinder's abilities "did not work as we planned" (the Crypt Keeper and his five skeletons were never built). Fixed: Brine Mend's drops on a real spiral with a faint light, a bigger thrown charm with a glint, Marsh Rot drifting in front of the foe with a sickly glow, the spell rings by the ladder (none at first rank). Built: the Drowned Captain and his sailors (owner's name; the Binding tree is his), rising out of black water two tiles out, a sailor every 4 s up to five, the taunt, monsters able to hit the crew, Grasping Deep's hands | Bone Link and the debuff stacks; the Captain's own render; the numbers |
| 2026-12-10 | Wildfire, rendered whole (T118b) | capstone | `tools/mockups/fx_wildfire_draft.png`, `fx_wildfire_draft2.png` (18 torches beside the strip) | Owner: "It needs to lose the ring burner look for its aoe". One strip of volume fire from the game camera in place of the ring of torches; the art lead's draft 1 note: too tall and bright, "reads as an explosion", no scorch: draft 2 lower, cooler at its edges, an ember bed that holds, the soot as wide as the fire | The owner's verdict in the web build |
| 2026-12-10 | The power move's colour, built (T119b) | every power move | `tools/mockups/fx_power_draft.png` (each beside its normal cast) | Owner: "I don't think there is a current colour change for the special version of each move". `power.gdshader` per light part. The art lead's REVISE on draft 1 (`fx_power_draft.png`): the sea pale lilac, fire bleached pink, Flashfire and the Ram hardly told apart. Draft 2 (`fx_power_draft2.png`): the sea's ramp deeper at gain 1.0; fire's stops lower, its power parts fed the normal ember colour (a blue input bleached it), blue only at faint edges, Ash Ward's sigil a dim halo the ramp keeps blue, Flashfire's wave a faint copy 5% wider that turns blue; the test's rush foes on the floor so the crimson cracks show | The owner's verdict in the web build |
| 2026-12-18 | Salt Charm's power move, a Catherine wheel of salt (T157) | power move | `tools/mockups/t157_target.png` (grey shapes beside T152's spin), `t157_draft.png` | Owner: "it doesnt wow like the other classes power move"; a Catherine wheel of salt spreading as he turns, then a deep-blue burst and a flash; the target approved with "Make the salt pale turquoise". The art lead's REVISE on draft 1 (a weak flash, a thick burst, even streaks, one arm early): draft 2 PASS; the owner: "Yes, render it" | All his salt pale turquoise (the shards, Salt Circle) |
| 2026-12-22 | The power trails (T160) | 4b, walking | `tools/mockups/t160_target.png` (grey shapes), `t160_draft.png`, `t160_draft2.png`, `t160_final.png` | Owner, on the target: "Brighter and short lived", prints at 1.5x. The art lead's REVISE on draft 1 (peanut prints, white-orange lightning, salt and char that did not show, a thick even thread) and on draft 2 (orange-white on the cobbles, fresh prints a blur of flame, the thread still thick there). Owner, on draft 2: "Yes, with those fixes"; made in the final | |
| 2026-12-23 | All his salt turquoise (T185) | shards, Salt Circle, Bitter Mark's glyph and crust | `tools/mockups/t185_draft.png` (the wheel's own turquoise), `t185_draft2.png` (two paler strengths) | The art lead's PASS on draft 1; the owner: "Paler", then "B: a hint": a quarter of the way from white to the wheel's turquoise (`PALE_SALT`); shapes, sizes and light unchanged | |

## Sources

- Mir 2's skills: [LOMCN wiki, Warrior](https://www.lomcn.net/wiki/index.php/Warrior), [LOMCN wiki, Wizard](https://www.lomcn.net/wiki/index.php/Wizard), [Mir Arcadia, Wizard skills](https://mirarcadia.com/guide/classes/wizard-skills/), [RaGEZONE server thread](https://forum.ragezone.com/threads/legend-of-mir-2-server-halloween-event-in-a-week.1168628/)
- Diablo II's aura radii: [Fextralife, Blessed Aim](https://diablo2.wiki.fextralife.com/Blessed+Aim), [Fextralife, Offensive Auras](https://diablo2.wiki.fextralife.com/Offensive+Auras)
- Path of Exile's picture and area: [forum: visual vs hitbox](https://www.pathofexile.com/forum/view-thread/1526200), [wiki: area of effect](https://pathofexile.fandom.com/wiki/AoE)
- Ragnarok's ground magic: [Renewal skill list, Sorcerer](https://renewal.playragnarok.com/gameguide/classes_skill.aspx?c=46)
- MU Online's item glow: [Webzen guide library](https://muonline.webzen.com/en/gameinfo/guide/detail/32)
- Lineage II's weapon glow: [Gamemeca](https://www.gamemeca.com/view.php?gid=53927), [update timeline](https://time.graphics/line/601975)
- Lost Ark's tripods: [Death Sentence](https://lostark.fandom.com/wiki/Death_Sentence), [Steed Charge](https://www.invenglobal.com/lostark/skill/2003001/steed-charge), [Released Will](https://www.invenglobal.com/lostark/skill/2020001/released-will), [patch overview (Red Storm)](https://maxroll.gg/lost-ark/news/november-class-balance-patch-overview)
- Free packs: [Kenney Particle Pack](https://opengameart.org/content/particle-pack-80-sprites), [Fire and spell animations](https://opengameart.org/content/fire-and-spell-animations), [Animated Particle Effects 1](https://opengameart.org/content/animated-particle-effects-1), [Weapon Slash Effect](https://opengameart.org/content/weapon-slash-effect), [Teleport circle](https://opengameart.org/content/teleport-circle-sprite-sheet), [Fire trap rune](https://opengameart.org/content/fire-trap-rune-animation-sprite-sheet), [Spell Animation Spritesheets](https://opengameart.org/content/spell-animation-spritesheets), [Free VFX Asset Pack](https://opengameart.org/content/free-vfx-asset-pack), [Unity Labs flipbooks](https://unity.com/blog/engine-platform/free-vfx-image-sequences-flipbooks), [JangaFX sims](https://www.cgchannel.com/2022/04/download-15-free-smoke-fire-and-dust-sims-in-vdb-format)
