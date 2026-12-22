# Later

Read at gates ("decided at a gate, not before"). Moved word for word from PLAN.md on 2026-12-17, with CLAUDE.md's old "Ideas not yet done" at the end.

### Later (decided at a gate, not before)

**Inside v0.1** (ordered at gates; most of it is the slice's art):

- Art after Milestone 13 (owner, Gate 9: the next step for the
  "primitive" feel): richer stalls (the effects and the ability icons
  are rendered: T117–T120, passed at Gate 14). Art cards may be `final`
  anywhere since Gate 12d.
- **The seams pass** (owner, Gate 16b, as the floors passed: "They pass, another gate in future to come after
  gameplay. Will focus on seamlessly trying the assets into the map in a more seamless manor. Maybe a script or
  agent that focuses on only this."): after the gameplay cards and Gate 17, a pass with a gate of its own on how
  the pieces sit in the map: where a piece meets the ground, a wall or another piece, a repeat, a hard edge.
  How it is judged (a script, a reviewer that looks only at seams beside the Surveyor and Weatherby, or both)
  and its cards: at Gate 17. Its list so far, from the Parking lot at Gate 16b:
  - the dungeons: the join stones between run pieces still repeat (T143, T144); the wall tops' spiky crest shows
    behind the set pieces (T143, Weatherby); where two wall pieces overlap, a whole column can change piece, a
    hard vertical edge (`world.gd`'s 16-px slicing, T144, seen at a lintel's jamb); the Deep Runs' ash floor reads
    cold grey and the Upper Runs' earth bright ochre against the new timber (T143, Weatherby: T136's floor photos);
    T118's fire over a near wall's top and the dark bars round the see-through window, never shot (T146); the boss
    chambers (`maps.gd`) without T146's torch pools, stair light and sconce air; the Deep Runs' one fallen beam and
    the Ossuary's 7 niche walls of 16 (T143, T144: runs too narrow for more);
  - the province and the town: T104b (the wrecks' sand, its card), Town polish's open points and Wild ground in
    Mir 3's mix (below).
  - **Saltmere, swept 2026-12-22 (owner request): `plan/seam_sweep.md`**, 223 faults by cause, worst first, with the
    cheapest fix for each, a map and the ten worst (`tools/mockups/seam_sweep_*.jpg`). The dungeons were not swept.
- A Quests tab on the HUD with a quest log (T45 has Bag and Talents).
- The mill after T116 (owner request, 2026-12-04; not in its card): the
  wheel turning (an animated piece: a new system), its splash and creak as
  a looping sound spot (`gen_sounds.py`, a CC0 recording), a miller in the
  yard (an existing figure recoloured, as the boatman), the river's
  ambience along the valley.
- The wild fox (owner, T106: "It can be kept as a normal fox similar to the other indigenous creatures"): T106's
  rendered CC0 fox (`render_chars.py` `redfox`: Idle, Eat from its digging clip, Walk, Run; not packed yet) among
  the north-east wood's animals, grazing and running from you like the deer and hares; the many-tailed `fox` stays
  the monster. A small card at a gate (the animals' list, a spawn list, the wildlife test).
- The rock kit in the province and the dungeons (T93b–T93e's "not in
  this card"): the province's crags (`^`) from the kit's faces, crags and
  outcrops (the dungeon mouths are T107b's, the dungeons' walls T134–T135,
  Gate 14); cards once T108's pieces pass (Gate 13b: "needs more work for
  a more seamless look"; Gate 13c: the rocks "need more work"; Gate 13d:
  the town passes with them, HELD, their open points in Town polish).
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
- If the phone stutters at sector borders (Gate 16, on the bigger floors;
  none reported at Gate 14 or Gate 16): free at most one sector a frame, as builds are (on a
  desktop, a walk's one slow frame, 27 ms, freed two sectors at once).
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
  is being settled): a new weapon and armour dropped only there. Each new
  item now needs a `look` and its renders (T16), so plan it with art.
  Gate 12: the class looks are "a little similar but not a problem for the
  first class gear in the starting area"; later tiers should differ in
  shape (other outfit packs, or paid art), not only in dye.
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
- `tools/style_board.py`'s No row reads `hedge_side.png`, deleted in T105,
  so redrawing the board stops there: point it at a saved copy when the
  board is next redrawn (T105's Parking lot line, Gate 13c).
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
  2026-12-04; brought into v0.1 on 2026-12-21 as T161–T164, all but the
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
- Bridges and waterways (owner request, 2026-12-22): eight bridge concepts with their sizes (`tools/mockups/bridges.jpg`), drawn
  so rivers and gorges can be shaped to fit. **Any card that touches a river, a bank, a gorge or a crossing names
  `.claude/rules/bridges.md` in its `Read:` line.** To decide at a gate: which bridges, and whether any comes into v0.1. The
  brook, burn and river ones need little more than a local width; the ravine and gorge ones need new relief and a near-rim
  edge piece.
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
