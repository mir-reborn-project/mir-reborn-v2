# Later

Read at gates ("decided at a gate, not before"). Moved word for word from PLAN.md on 2026-12-17, with CLAUDE.md's old "Ideas not yet done" at the end.

### Later (decided at a gate, not before)

**Inside v0.1** (ordered at gates; most of it is the slice's art):

- Art after Milestone 13 (owner, Gate 9: the next step for the
  "primitive" feel): richer stalls (the effects and the ability icons
  are rendered: T117–T120, passed at Gate 14). Art cards may be `final`
  anywhere since Gate 12d.
- **The seams pass** (owner, Gate 16b): cards since Gate 17, T187–T191 after Gate 18, the worst seams in the land and water cards
  before it; how it is judged and which card has which cause: `plan/cards/group_seams.md`. Left here: the Deep Runs' one fallen
  beam and the Ossuary's 7 niche walls of 16 (T143, T144: the runs are too narrow for more).
- Rendered shore plants (T104b; owner: "can go for more scope down the line"): marram, sea thrift and sea purslane for the
  beach's edge, in place of the heath's tufts and the marsh's rushes; the east wreck's tufts repeat a little (Weatherby).
- A Quests tab on the HUD with a quest log (T45 has Bag and Talents).
- The mill after T180 (owner request, 2026-12-04; the wheel turning is T180's): its splash and creak as a looping sound spot
  (`gen_sounds.py`, a CC0 recording), a miller in the yard (an existing figure recoloured, as the boatman), the river's ambience
  along the valley.
- The wild fox (owner, T106: "It can be kept as a normal fox similar to the other indigenous creatures"): T106's
  rendered CC0 fox (`render_chars.py` `redfox`: Idle, Eat from its digging clip, Walk, Run; not packed yet) among
  the north-east wood's animals, grazing and running from you like the deer and hares; the many-tailed `fox` stays
  the monster. A small card at a gate (the animals' list, a spawn list, the wildlife test).
- The rock kit in the province: cards since Gate 17 (T173 its joints, ends and lids, T174 its laying on the crags). The
  dungeons' walls were T134–T135.
- Wild ground in Mir 3's mix (the Parking lot's line; owner's Mir 3 shots,
  2026-11-26): darker olive grass with bare earth and stones between and
  leafy shrub clumps, not an even lawn (`gym_rocks`'s bright grass shows
  the gap); the heath its own art (soil and frost sand until then).
- Town polish, if a later gate asks (Gate 13d passed the town with these
  open; each is the art lead's): the rock kit (T108, filed HELD: the tall
  `y2`, corner and end read as slab, chimney and blade; the crags as thin
  spires; a dark strip along the foot; dark scalloped rings in the water
  under every shore piece); the quay and the island's timber (T109, HELD:
  the jetty's and boardwalk's planks and piles still fairly regular, the
  quay's courses regular, the gates' and platforms' dark timber T98's;
  `timber.png`'s north gate and north-east platform crops missed the
  pieces); the board roofs' optional notes (T110: the smithy's chimney a
  plain box, the long ridge and eave lines straight but for the sag, the
  loft's plain dark ground-floor band and even posts); Gate 13d's review
  of T111-T112 (REVISE in the ledger): `prop_bench1x2` (a bare box, flat
  36%), `prop_bar1x2` and `prop_counter1x2` (cuboids, straight boards: a
  polish note), `prop_shrine2x2` (pale, clean stones, no moss or damp),
  `prop_fishing_boat` (flat 35%, an even dark inside, a clean spar, a
  smooth hull).
- People at home (T32; owner, Gate 8: after the slice): one person in
  every interior, existing sprites. The card is in `PLAN_ARCHIVE.md`,
  Milestone 9.
- Sound after T39–T40: a volume or mute setting; music (a town and a
  dungeon theme) only if the owner asks for it after hearing the beds.
  Gate 9: every sound kept as a placeholder ("sounds great"); the owner
  names swaps at a later gate (the Sound tab shows file names).
- Spell effects (owner, Gate 4: Firebolt's cast; 2026-11-30: swirls and slashes first, then
  runes that grow with power; the yardstick is `EFFECTS.md`): T78 plays the `Cast`
  clip facing the target; T117–T119 render every effect in Blender (passed
  at Gate 14); an effect at the hands as each spell leaves them after them.
- Hollow Deep gear tier (owner, Gate 3: wanted, can wait while the feel
  is being settled): a new weapon and armour dropped only there. **The weapons are in (T198): the
  cutlass, each class's own, the Bell; its armour and a ring are left.** (The armour is T215, HELD for its pictures; it lights his way.) Each new
  item now needs a `look` and its renders (T16), so plan it with art.
  Gate 12: the class looks are "a little similar but not a problem for the
  first class gear in the starting area"; later tiers should differ in
  shape (other outfit packs, or paid art), not only in dye.
- **The two bosses' own looks** (the owner's pictures of 2026-12-29 and 31). **Vael is card T209, Old Ember T210** (the owner's yes to both). Both bosses are the ordinary fox's sheet, tinted and at 1.8 (`data/monster_types.gd`, `ember` and `hollow_mother`).
  The pictures are `vael-front-1.jpg`, `vael-side-1.jpg`, `vael-back-1.jpg`, `old-ember-side-1.jpg` and `old-ember-side-2.jpg` (`plan/pictures.md` says where); both bosses were shrunk to the game's size on their own floors:
  - *Vael as `STORY.md`'s barrow queen: reads at once*, by the antlers, the pale face and the gold. A gaunt woman, grey-white skin `#827a77`; a gold band with two branching antlers `#746d66`, as wide together as her shoulders,
    standing clear of the hair; long wet pale ropes of hair `#8d8375` to the waist; a flat gold collar to the shoulders' ends `#77674b` (light `#a28f6b`); a belt of small bones hung on a cord; a rotted sea-green gown `#1b1f1b` `#2e332d` `#40453d`,
    sleeves torn open to the knee. To change: the hem pools on the floor (cut it where it touches, feet hidden: she could then glide, with no steps to draw) and the sleeves touch the skirt (they would fuse in a model made from the picture).
    *From the side (second picture, the same day): the hem and sleeves mended, so this view is the one to follow where the two differ.* The hem just touches the floor, about a third of her height from front to back, ragged; the sleeves end torn at the
    elbow, the forearms bare and thin; she stands straight, hands held a little forward; the hair falls behind to the hip and in thin ropes before the shoulder to the belt; the collar lies over the shoulder and dips at the breast; the crown is a low spiked
    band and the antlers rise from it over the ears. Not to follow: the antlers here spread to front and back, in the front view to the sides (the front and the back are right). Still wanted: the front again with this hem and these sleeves.
    *From behind (2026-12-31):* the hair is one long mass of wet ropes, half her shoulders' width, over the collar and down to the back of the thighs, ragged at its end; the collar is as broad behind, dipping to a point under the hair, with round bosses at the
    shoulders; the crown is higher here, a row of pointed leaves; behind, a plaited gold cord takes the place of the bones, its end hanging on her right; the sleeves are torn at the elbow and trail threads to the hip. The hem spreads a little again: the side view's is right.
    She is a fox to the code: her slam, embers and called "hollow young" need clips and a wind-up of their own.
  - *Old Ember as a burnt vixen with seven tails* (`old-ember-side-2.jpg`, 2026-12-31): *reads at once as the mother of the game's foxes.* Rust fur `#63381f` `#885330` `#a87046` burnt away along the back, shoulder and haunch to cracked black skin `#342925` `#524541`, black legs `#332c2a`, grey
    muzzle and chest, one ear burnt to a stump. The tails stand in a wide fan from upright to level, each as long as her body and thicker than her leg, banded rust and char, the last quarter black and ragged; the lowest hangs behind the haunch. To change: the two foremost seem to
    grow from the middle of her back (all seven should spring from the root of the tail), and her shoulders are still a fox's, not a bear's. The first picture had one tail, by the prompt's fault, and read as a big ordinary fox.
    T113b's many-tailed fox (`render_chars.py`, draft 8) has the seven tails and the clips; its body reads as a squirrel and must be made again (T210).
- Combat, after T18: knockback, ranged or charging monster attacks that
  use the tell (the hero's `Hit` clip is T78).
- Quests: a "bring me N of an item" kind with the "Required" row in the
  quest window; a quest chain that needs both dungeons.
- Hunting near town (owner, Gate 13b: "No rush to implement this but
  needs to be recorded"): native creatures round the town to level the
  first few levels on, their meat and skins taken in repeatable trade
  quests (the "bring me N" kind above). Today's packs keep their spread
  ("distribution feels fun but not like mir. I dont mind the poe packs").
- Talents: `SKILLS.md`'s model (`tools/balance.py`) and T125's
  `builds.gd` keep the nine builds fair; a balance pass only if a gate
  reports a best build (Gate 11: the classes are "distinct and fair";
  Gate 15: the nine builds "Fair, keep numbers").
- More draw-call room if a gate needs it (measured 2026-11-21 in the Hollow Deep): the HUD
  layer costs 86 draw calls on every map (T45). (T61 put each wall block in one draw call: the Hollow Deep 337 → 205.)
- The palette out (owner, Gate 13c: "No perceived change", twice; off for
  good): `lighting.gdshader`'s palette pass, `tiles/palette_lut.png` and its
  `.import`, `tools/gen_palette.py`, `tools/tests/palette.gd`, the Dev
  menu's toggle and `inv.palette`; with the `main.gd` split, or any card
  that touches `update_lights`.
- Split `main.gd` (2,847 lines at Gate 2, 2,992 at T30, 3,029 at Gate 8,
  3,151 at Gate 9, 3,161 at Gate 10, 3,563 at Gate 11, 3,622 at Gate 12, 3,639 at Gate 12c, 3,659 at Gate 12d) into monsters /
  NPCs / map / UI files (top model, one session, no behaviour change). Do
  it when a card can no longer name its functions within the 400-line
  reading limit. The map part is done (T59: `world.gd`, `main.gd` 3,673 → 2,598 lines; 2,760 at Gate 13);
  monsters, NPCs and UI remain.
- New-land monsters (the dungeons' own kinds are T138, Gate 14; it takes
  the rat, the squirrel, the limule and the mudeater): the province's
  hunting grounds use today's kinds. Sources checked at Gate 11, all CDmir's on OpenGameArt, CC0, rigged and animated with their
  textures packed (T57's `animal` stage takes them): "Evil Giant Rat"
  (`rat_2.blend`) for the Deep Runs; "Forest Monster"
  (`forest-monster_0.7z`) for the old oak woods or the barrows; "Swamp
  Limule" (`limule-final.blend`) and "Mudeater" (`mudeater.blend`, a
  hunched man) for the salt marsh; "Undead Squirrel"
  (`undeadsquirrell.zip`). His "Goblin" doesn't fit the setting, and he
  has no boneman: T80's Bones are sandsound's "Boneman".
- Before any public release: a smaller APK through a custom engine build
  without 3D (the engine library is 76 MB of the 98 MB download).
- Before any public release, the many-tailed fox: `fox.zip` has no
  licence on record (T113b closed at draft 8 with it kept, owner: "Stop,
  keep fox.zip"; Gate 13d: kept); draft 8's code (the art lead's PASS)
  renders the full set here in ~10 min, as T113b's card in the archive
  says, or the fox goes.

**v0.2 and later** (not before v0.1 is done):

- Heights and a north-Cornish coast for the province (owner requests,
  2026-12-04; brought into v0.1 on 2026-12-21 as T161–T164, carried on at Gate 17 as T172–T176 and T163b, all but the
  dungeons' falls and the tin-mining country, which stay here; Gate 13d: "Bring in, park the rest"; Gate 16, of the
  dungeons: "Including topology later will vastly improve the feel aslo.
  Moving down towards next doorway": T147 tested the Deep Runs falling 5 m to
  their way down; the walls stepped down the ramps but the fall itself barely showed, ~2 px a tile; Gate 16b:
  "v0.2, flatten Deep Runs", T154): the test maps `gym_slope` (T147: a ramp 4 wide falling 2 m between two
  rooms; a v0.2 floor's fall must be steep enough to show, past today's `CAP_M` and flat pads for the wall
  pieces),
  `gym_cove` (the coast at Mir's scale from the rock kit: sea cliffs, a
  cove, a wooded stream valley, three tiers of tall faces to a moor with
  tors), `gym_hills` (`elevation.gd`: the land's own heights on the flat
  plane) and `gym_blend` (the two together, every rock piece on a flat
  pad), all three under Dev menu → Go. Heights are a new engine system,
  outside the v0.1 box; a coast for Saltmere's province would remake its
  shore (cliffs and coves for today's beach, the ridge and the scarp as
  tiers of the rock kit, Ember's heath as tin-mining country: engine
  houses, spoil, adits, a rust-red stream). Open when they come back (the
  Surveyor): the cove's tier lines an even zigzag, its tors single, its
  stream straight, the beach too small and hidden; the hills' black voids
  at the near edges, the faces the ground photos stretched into stripes
  (a side projection for steep tiles, or rendered faces at these
  heights), no crest at the moor, even ridges zoomed out; the blend's even
  cliff rhythm, a mirrored cove, single tors on the lawn, no ridge behind
  the tall faces, soft dark patches from `elevation.gd`'s shade on steep
  ground (a softer floor than 0.3 changes `gym_hills` too); rendered
  shadows fall on flat ground; the rock kit sits on flat pads only.
- The four big bridges (owner, Gate 17: "The small ones" come into v0.1, T178 and T179): the three-arch, the mended arch, the
  rope bridge and the viaduct (`tools/mockups/bridges.jpg`). The ravine and gorge ones need new relief and a near-rim edge
  piece. **Any card that touches a river, a bank, a gorge or a crossing names `.claude/rules/bridges.md` in its `Read:` line.**
- **The two ways out of Saltmere** (owner, 2026-12-29): two short alley maps, a dense forest and a mountain pass, a couple of ambushes on
  each by monsters much harder than Saltmere's, so nobody reaches the next area too early. The card is written and HELD
  (`plan/cards/T208.md`): **whoever plans the next map opens it with that map's cards.**
- A coastal road (owner, after Gate 6): the world follows a road along
  the coast, zone to zone (separate maps joined by edge portals, as the
  dungeons are, so phone memory stays flat). A larger, more built-up
  fishing town further along it uses the current `timber_house` kinds,
  with new kinds: a town hall and a temple (original faith, no real-world
  or borrowed religions). Saltmere then becomes the older village at one
  end. Zones beyond Saltmere may join their land differently from its
  province (owner, 2026-11-21: "We can experiment with different methods of
  scale and exploration in other zones. It doesn't have to be a solid
  formula for the entire game"): a chain of fields joined at their edges
  (Diablo II, Ragnarok Online), winding valleys with a painted view past
  the edge (Path of Exile).
- Merchant: a dungeon-gear smith; rotating stock.
- Gear and heroes (owner, 2026-12-23: "something in between" Mir's two pieces and Warcraft's every slot; "narrow down our style before
  we over develop the current system"): `GEAR.md` and its eight ladders (`tools/mockups/gear_*.jpg`), a proposal and what each choice costs.
  Nothing is a card until the owner has picked; decide it with T193 (each class its own motion multiplies every shared piece).
- Gathering (owner, Gate 13b: "Good collection from tree chopping etc."):
  chopping trees and other collecting, for trade; a new system.
- Talents: a fourth tree or more ranks if the level cap rises.
- Stones (`SKILLS.md` section 11): cutting three into one of the next
  grade (a jeweller in town); stones set into gear; monsters' statuses on
  the hero (a poisoning bite) and what cures them; a trainer's own render
  and lines (STORY.md's voice).
- A Saltbinder familiar, the Crypt Keeper (owner, 2026-11-30; working name):
  raises up to five skeletons and tanks for them, hands grab from the floor
  with five up, Bone Link; a debuff-stacking build. It needs new systems
  (managed allies, taunts, debuff stacks), so it sits here unless a gate
  moves it into v0.1. Design and open questions: `EFFECTS.md` 5d.
- Kill power beyond damage (owner, 2026-11-20, after T46): small passive
  gains while the runes build (move or attack speed per stack); sound that
  turns more frenetic as the runes fill, like a berserk; armour sets whose
  effects depend on the rune count; a distinct animation and effect for
  the empowered cast. T46 gives +10% a stack and a ×2 empowered cast.
- Story (owner, 2026-11-20): `STORY.md`, a draft to pick from later, nothing
  built: twin gods woken under Saltmere's salt, the class chosen at the first
  meeting with them (the Warrens' boss), a dilemma at each boss meant to
  split players 50/50. A gate decides whether any of it comes into v0.1 (the
  quest and whisper text is the cheap part; moving the class choice changes
  the v0.1 box).

## Ideas not yet done
Look, next steps (owner's references: Path of Exile's lush ruins and long sun
shadows; a dense pre-rendered Asian-MMO market town): more stall types (fish, cloth, a forge with fire), Warrens clutter
(rubble, bones in 3D). The mannequins are gone (Milestone 13): at Gate 12
the heroes, townsfolk, Bones and Drowned all passed. At Gate 12b the
plaza's ground and ragged borders passed (T82–T82b: true-size photos with
the sun baked in), and the 1.5× houses looked no sharper on the phone than
the 1× sprites round them. At Gate 12d the houses passed (T88's faded
whitewash and few cracks, T89's L-shaped townhouses), and with them the
plaza and the slice: art anywhere may be `final` now, held to the slice's
look; PLAN's T90 lights the three door lanterns at night.
The people stay 1× (Gate 12c); the plaza's stalls and props stay at 1.5×.
Photos go in at their real size
(Poly Haven's API lists `dimensions` in mm; a tile's edge is 1.05 m).
The owner tested the ground shader on their phone:
runs well in the APK, and the web build draws it since T42 (Gate 9); the life-size trees and
rendered shadows still need a phone check.

Game ideas and their order live in PLAN.md (the v0.1 box and Later), not
here.
