---
paths:
  - "tools/render_chars.py"
  - "tools/swing.py"
  - "tools/hero_match.py"
  - "tools/flinch.py"
  - "tools/windup.py"
  - "tools/recoil.py"
  - "tools/motion.py"
  - "tools/pack_sprites.py"
  - "tools/itch.py"
  - "tools/bones_gear.py"
  - "data/sprites.gd"
  - "data/monster_types.gd"
  - "hero_look.gd"
  - "tools/gear_*.py"
  - "GEAR.md"
  - "sprites/**"
  - "tools/tests/t138_shots.gd"
---

# Characters and monsters rendered in Blender (`render_chars.py`)

Moved word for word from CLAUDE.md on 2026-12-17, so a session loads it only when it reads
or edits one of the files above (or when its card's `Read:` line names it). Add new notes
here, not to CLAUDE.md.

## From CLAUDE.md's "Code map"

- The dungeons' own monsters (T138): CDmir's CC0 models (`render_chars.py` `ANIMALS` `rat`, `squirrel`, `limule`,
  `mudeater`; `tiles/CREDITS.md`) through the `animal` stage, their old materials rebuilt on their own images (`"uv"`: the
  mesh's UV map), graded (`coat_grade` now skips a flat colour and grades a material shared by several meshes once, as `tint_materials` tints it once: five passes drew the mudeater near black; a `"tint"` goes on after the grade; `"rough"` the roughness, the limule's wet shell 0.18), the limule's and the
  mudeater's deaths made in code (`"fall"`: (axis, degrees, frames), the body rolled or toppled on the pivot and put back on
  the floor each frame); `CHAR_GREY=1` renders flat grey (the target panel), `CHAR_OUT` renders a draft outside
  `chars_raw` (which `pack_sprites.py` packs whole). `data/monster_types.gd`: `gnawer` the Ash Gnawer (the Deep Runs, with
  the Ashen Fox, which stays the floor's first kind for the Foxes' Hearth's elite), `cinder_gnawer` (the Cinder Galleries'
  toughest: the rat set at 1.2, ember tint), `chitter` the Marrow Chitter (the Ossuary, with Barrow Bones), `crawler` the
  Brine Crawler and `grubber` the Silt Grubber (the Crypts and the Nave, the Nave led by the grubber); a type's `"tell"` and
  `"sound"` (whose cry and death: `main.gd` `kill_monster`, `update_monsters`). The first floors keep their kinds;
  `gen_dungeon.py` `FLOORS` `"kinds"`/`"gauntlet"` (the guardian before `>` is the gauntlet's highest-HP kind).
  Owner (draft 4: "dull and low resolution"): `"super": 2` renders a set at 2x and `shrink`s each frame (Lanczos on
  premultiplied colour); such a set's strips and sheets keep full colour (`meta.json` `"full"`; `pack_sprites.py` cuts
  the rest to 256, which banded their shading). The rare versions (owner: "a rare/semi rare version of each slight larger
  with extra detail"): `rat_rare`, `squirrel_rare`, `limule_rare`, `mudeater_rare`, the same specs with `"growths"`
  (`growths`: bone spurs raked back along a bone chain, or barnacle crust, placed by rays cast at the posed body from
  above or behind and parented to their bones; `growth_mat`; `both_ways` mirrors the ones cast from behind to the front,
  `"avoid"` lets the rays pass through a bone group's faces), also on the plain Chitter and Grubber; the Chitter's
  `"thin"` draws its tail's flesh to the bone and `"glow_eyes"` lights its eyes; a type's `"elite_set"` is the set its elite draws
  (`main.gd`, beside `show_frame`), and `roll_elite` gives such an elite only `ELITE["rare_tint"]` of the gold tint.
  `floors.gd` `floor_kinds` (both sets packed), `data/gyms.gd` `gym_lineup` (every type, `dev_menu.gd`); shots `tools/tests/t138_shots.gd` (not in `run_all.sh`; `xvfb-run`,
  1920×1080; each floor's kinds 2 tiles from the hero, in his light, a rare one beside the normal).

- Every character at 2x (T149, owner at Gate 16: "Yes, all of them"): `render_char` (the human stage) takes `"super"` too;
  `render_chars.py` `TWO_X` sets it on the 15 town sets, the Drowned, Bones, `skeleton_rare` and the five animals
  (`python3 tools/render_chars.py t149` renders them; the heroes, weapons and figures follow, T150a-c); `shrink` ends
  in a light unsharp mask (`SHARPEN`, on premultiplied colour; Weatherby: "softer than 1x" in the game). `skeleton_rare`
  (Barrow Bones' `"elite_set"`): short spurs out of the spine from behind and knobs of bone on the spine and collarbones,
  the skull plain (draft 1's horns read as "a demon skeleton"). The many-tailed fox stays `fox.zip` (owner: "Keep
  fox.zip"; not a render, so no 2x and no rare Ashen Fox). The web copy imports every full-colour sheet in `sprites/`
  lossy WebP (`build.yml`, PNG colour type not 3), a third of its lossless size; a 256-colour sheet stays lossless.

- Bones' clips (T155): Idle, Run, Attack and Death from the Boneman pack (md5 anims), and `Leap`, keyed by hand
  (the pack has no jump; owner, Gate 16b: "Yes, render a Leap clip"): `render_chars.py` `LEAP_KEYS` are key poses in the
  md5 anims' space (+x forward, +y his left, z up; `root` moves the hips, `rot` turns a joint about that space's axes
  at the joint, carried down the hierarchy, `feet` moves the ankles, which the legs reach by two-bone IK, knees
  forward), `LEAP` the 8 frames (crouch, crouch, spring, a mix, tuck, a mix, land, strike), `leap_world` builds a
  frame on the idle's first; `"ground"` puts every frame back on the floor (the height is the game's lift, T156). The
  striking arm is the left, as the pack's Attack. Only `skeleton` has it (the sailors); `skeleton_rare` keeps its own
  `anims` (`dict()` copies `ANIMALS["skeleton"]` shallowly, so `Leap` is added after it). Shots:
  `tools/tests/t155_shots.gd` (not in `run_all.sh`; `xvfb-run`, 1920×1080; the base resolution is 1280×720, so
  1:1 there is 1.5x the sprite's pixels).

- Bones' arms (T131): `tools/bones_gear.py` `LOOKS` builds each weapon and worn piece on the boneman in his idle's first
  frame and parents it to his bones; the body is a holdout, so each of the six sets (`render_chars.py t131`: `bones_*`,
  `sailor_*`) is an overlay that `main.gd` `show_arms` draws as the body's child, with half the body's tint (a full
  sea-green tint swallowed the scarf). `data/monster_types.gd` `ARMS`: set, attack, dmg, tell, swing speed, clip; a kind's
  `"arms"` lists them, a spawn takes one by its tile. The pack's Attack strikes left (frames 4-7) then right (11-14): the
  Bones' bite lands on the second, so their weapon is in the right hand; a sailor's hit lands on the first and his Leap
  strikes left, so his is in the left. `Swing` (owner: "Make it two-handed") is the greatsword's own clip, in `skeleton`
  and `skeleton_rare`: `SWING_KEYS`, `"grip"` brings the left fist to the hilt by IK. `CHAR_WHOLE=1` draws the body too;
  `ANIM_FRAMES=0,12` renders only those frames (a look in seconds). `render_chars.py` never writes `data/props.gd`, so
  its sets may render side by side; `pack_sprites.py` keeps a set's other clips when the raw set holds only some.
  Gear must be dark and thick to read at 88 px (Weatherby on draft 1: cream blades "a pale pole of light", cuffs unseen).
  Shots: `tools/tests/t131_shots.gd` (not in `run_all.sh`).

- Gear concepts (owner request, 2026-12-23; `GEAR.md`, nothing in the game): `tools/gear_body.py` is a posed human
  from MakeHuman's CC0 mesh (the `anny` wheel's `data/mpfb2` on PyPI, data only), with age, build, face and race
  shapes and Unreal bone names; it needs no itch.io pack. `tools/gear_kit.py` dresses it: `settle` is the cloth
  simulation (cached in `.cache/gear_sim`; skirts need `gap` 24 mm or the trousers come through), `clip` cuts a suit
  piece on a clean line, `strands` is hair, `lay` lifts cloth off plate that pokes through it, `mark` puts a scar or
  paint in the skin (strips laid on it read as tape), `game_light` is the game sprites' own light, `shoot(glow=True)`
  renders the light alone for the bloom. `tools/gear_concepts.py` names the figures (`SHARD=0/3` to run three side by
  side), `tools/gear_sheets.py` lays out `tools/mockups/gear_*.jpg`.

## From CLAUDE.md's "Hard-won gotchas"

- Stylised low-poly characters (Quaternius's RPG pack, T41) read as
  deformed at real size: the head is too big at 88 px (owner, Gate 9: "a
  deformed boss"): characters need regular human proportions.

- Quaternius's free Universal Base Characters pack holds only the
  Superhero body: T52 took the Regular rig from an outfit file (Modular
  Character Outfits - Fantasy) with `Superhero_Male`'s head, hands and
  neck. Its bones are Unreal-named, not the Mannequin's: `render_chars.py`
  `retarget()` copies the UAL clips by each bone's turn in armature space.

- Blender: a `.blend` opened with `open_mainfile` keeps its own render settings: `fox.blend`'s 50% resolution drew
  T113's draft fox at half size in the frame's corner (feet ~80 px above where the game puts them); `render_chars.py`
  `setup_render` sets 100% (T113b).

- The two Quaternius packs (T184): itch.io now shows a check only a person's browser passes, so `tools/itch.py` fails; they are
  on this repository's draft release `art-sources` (`gh api repos/{owner}/{repo}/releases`, then each asset by its id with
  `Accept: application/octet-stream`; unzip into `tools/.cache/q_ubc` and `q_mco`). `graft` takes the parts from the pack's
  Legacy folder, whose `T_*_ORM.png` lie elsewhere: a missing image is magenta, so metal 1, and cloth goes near black
  (`setup_ue` repoints them, not for the heroes' `"wear"` sets).

- **The heroes' swing** (2026-12-25, `tools/swing.py`; `ANIMS_HERO` `"Attack": ("swing", 1)`): the last chop of Quaternius' CC0 Universal Animation
  Library 2 (OpenGameArt's copy, fetched to `tools/.cache/ual2`), taken frame by frame at our own times (`KEYS`, a row a frame: the arms' and back's share of
  his stand, how far the hips and chest turn and bow, the sword arm's lift, the hips' way and sink, the front foot's step, the back heel), the legs by two-bone
  IK so the feet stand. The blade is turned in the fist until the camera sees its flat (`_rolls`; all 19 frames chosen together, or it flips) and shines through the cut
  (`GLINT`; dark iron, bronze and bone need more of it and glass less: `shine` in `render_chars.py` `WEAPONS`, T198; try one with `SHINE=8`). Look first: `python3 tools/swing.py out.png 90,270 sabre m` (40 s a direction), `--measure` for the px of blade the camera sees. Facing right, a cut that goes as
  much to his left as down stands still on the screen: it must go DOWN after the blow. Facing straight away
  his back hides a short blade, so there alone the sword arm goes on round to his left (`AWAY`): look at 000 with `rusty`, the shortest and every new hero's (the swing's alone since T199: every clip on this rig had it, and the drowned man's arm stood out sideways). All 32 sets: `ONLY=Attack`, one set a process, two side by side, ~50 minutes.
- **A foe's flinch** (2026-12-25, `tools/flinch.py`): the `Hit` clip, one set of curves a kind (`BONES`, `DROWNED`: degrees and metres off his stand, by frame) played on two rigs:
  the Boneman's by `md5_keys` (with `leap_world`), a Quaternius figure's by `human` (swing.py's legs). His arms and gear come too: `bones_*` need a `Hit` as well, or the weapon vanishes as
  he is struck (`main.gd` `show_arms`); the Captain wears `drowned`; the sailors wear `skeleton` but strike with the left, so theirs is `HitL` (`other_hand`; `skeleton` and `sailor_*`; `crew.hit_clip`): in `Hit` the left arm flies up, and a weapon over his head is a threat. A new kind: its curves, `"Hit"` in its `anims`, `ANIM_ONLY=Hit` (animals) or `ONLY=Hit`, pack; the game plays it by itself.
  The rat, squirrel, limule and mudeater (2026-12-26): CDmir's rigs move by handles (IK bones), so `beast` throws the hips and turns the rest about them (`HANDLES`; `struck` in
  `render_chars.py` starts it from the first frame of his Idle, so it ends where he stands). Their own clips (`Hit`, `Pain.000` to `.003`) are too timid to see at this size. The fox plays his pack's
  `Hit` from its sixth frame (`SPAN` in `pack_sprites.py`): the five before it duck, and the game holds the first with the blow; its last three melt into Idle, or the tails jump.
  An animal is centred on its tile by the box round all of it: one with a long tail stands too far forward; `"ahead"` (metres) puts it back (the limule: 0.68; the rat's body is over its shadow without).
- **A foe's blow with its own wind-up** (2026-12-26, `tools/windup.py`): the `Attack` clip of the mudeater (`"wind"` in his `anims`) and the drowned man (`"windup"`). Each frame mixes his stand with
  the model's own blow (`mix`, `of`), so it starts and ends in his stand; `flinch.py`'s channels throw the body; the hands are put where they should be (`l_f`, `l_o`, `l_u`, `r_...`: from the
  shoulder, in arm's lengths). Look at six frames from three sides first (`ANIM_DIRS`, `ANIM_FRAMES`, `CHAR_OUT`: 45 s); all eight sides of a set are ~2 minutes, four at a time. The mudeater's
  LEFT leg is the back one: his step is the right. The fox is a bought pack with no model: `MADE` in `pack_sprites.py` strings its frames together and `crouch` lets its body down and back over planted paws
  (more than ~13 px, or a frame whose head is already low, squashes the head; seen from behind less).
  Since T197 the rat's, squirrel's and crab's too (`wound` in `render_chars.py`; `OWN` in `windup.py`: the handles for head, chest, paws and the tail's tip; `end_on`: how much less a channel moves as it faces the camera or away).
  A beast's `sink` goes UP, against `flinch.py`'s docstring: every curve so far is tuned to that. `reach` in `BITES` is measured from the packed sheet at `land`, side on: measure it again after any redraw. Keep the lunge short:
  `dart` adds what lacks, and a long one goes past a hero on the next tile. The Bones' is a clip of its own, `Cut` (`windup.bones`, `leap_world`'s `"hands"`: both arms by IK, `r_bf/o/u` the way the blade points): the sailors wear the
  same body and strike with the left. The blade is turned out of the camera's line and its flat to the light, or it is a dark hair from some sides. A new weapon for the Bones needs `Cut` (or a clip named in its `ARMS` row).
- **The heroes' recoil** (T195, drawn anew by T199; `tools/recoil.py`; `ANIMS_HERO` `"Hit": ("recoil", 1)`): keyed by hand on `Swing`'s rig (its legs by IK, its 256 px frame), from his stand and back to it. `HERO` holds one curve a channel by
  frame; `facing` changes them by the side he is seen from (facing right a lean to his right is a lean at the camera and shortens him: a crouch). Both hands are PUT (`l_f/o/u`, `r_f/o/u`, two-bone IK, `windup.arm`; `FAR_HAND` is the free hand's own
  path facing right) and the fist is turned a set way (`yaw`, `tip`): `Swing`'s own turning of the blade to the camera chose each frame by itself, and the sabre jumped. **The clip holds the whole throw** (`back`, in metres): `main.gd` does not push his picture while it plays.
  Look first: `python3 tools/recoil.py out.png 90,180 sabre m`; `--measure` (4 s, no picture): px the front foot strays, how high the back foot is lifted, the head, the free arm, the wrist, the blade. All 32 sets, eight sides: `ONLY=Hit`, four at a time, ~20 minutes.
  A step that goes sideways as well as back can cancel its own lift on the screen (seen from his right, out is down the screen): the foot then skates, however high it is lifted.
- **The helmets (T219, 2027-01-01).** Four, worn by every class: `tools/helmets.py` (`HELMS`, built on one of four heads, `FITS`: a man's, a woman's, and each over the Ashcaller's cowl, `h`), so a look is four sets, `hero_h_<m|f>[h]_<look>`,
  drawn over the body and under the weapon (`main.gd` `hero_helm`). An overlay can only add: a helmet must cover every hairstyle of its sex, and the body that cuts it is bald (the hair goes only after the body was brought to its height with it, else the
  head sits 2 cm off). The woman Sellsword's knots stand out 2 px past any helmet in the field; the window has pictures of her without (`_tucked`). Iron and bronze came out near black under the field's one sun: `HELM_LOOKS` holds how far each look's darks
  are lifted. At 88 px a rib or a strap must be 2 px wide to be seen: `helmets.FINE` is the window's and the icons' finer make. A new one: its builder in `HELMS`, its `HELM_LOOKS` row, `render_items.HELM_LOOKS` (`--helmets`), `data/items.gd`,
  `render_chars.py hero_h_m_<look> hero_h_f_<look> hero_h_mh_<look> hero_h_fh_<look>`, `render_portraits.py helm_<class>_<g>_<look>`; `equipment.gd` fails if a set, a clip or a picture is missing. The party's companions wear none (texture memory).
- **The weapons (T198, 2026-12-28).** Thirteen, worn by every class: `render_chars.WEAPONS`; all but the bronze are swept meshes with a `make` (`tools/hero_weapons.py`, `tools/class_weapons.py`),
  the curve's outside, the cutting edge, to the knuckles and the foe (the owner had seen the sabre and the fang the wrong way round). The swing's turning of the blade keeps the edge in front in every frame that cuts, from all eight sides (measured).
  A new one: its builder and `WEAPONS` row, its name in the `hero_w_*` loop, `render_items.WEAPON_LOOKS` (its icon, `--weapons`), `data/items.gd`; `classes.gd` fails if a set, a clip or the icon is missing. `render_chars.py t198` renders them and
  the four figures that hold one. Only the weapon's part of the frame is rendered (`weapon_window`; `WHOLE=1` for all of it): three times as fast, and none of the specks of his body that the whole frame let through.
- **The fallen hero is cut in half (found 2026-12-28, not fixed; the owner: "Dont worry about the death animation yet").** His `Death` is drawn in the 128 px frame every other clip fits: lying down he is up to 100 px from his feet, so in the last pictures his head, chest or arms are missing from
  seven of the eight sides (whole only facing 180), in every class and armour, and his weapon with them. The mend: a frame of its own for `Death`, as the swing and the recoil have (`own` in `render_char`), for the 24 `hero_*` sets, the 26 `hero_w_*` and the 16 `hero_h_*` ones together, never one without the other.
- The drowned man had no forearms until 2026-12-25 (two hands afloat): the pack's newer Peasant arms stop at the elbow; `graft` takes the Legacy ones, so a set drawn before T150a may lack them too.
- **A clip drawn anew must match the sheets the set already has**: run `tools/hero_match.py` first (its docstring). The heroes' sheets were drawn by two rules for the
  pack's parts: six of the Sellsword's looks from the newer export (`"newer"`), the rest from Legacy with their missing maps near black. Drawn one way, a hero changes colour at each blow.
- A clip may have a frame size of its own (`meta.json` `"clips"`: the swing 256 px, the others 128); `Swing.window()` renders only the part of the frame he fills: 2.5 times faster, the same pixels.

- Blender: an object's `matrix_world` is stale until `bpy.context.view_layer.update()`; `render_chars.py`
  `attach()` reads it, so move an object, update, then attach (T113's pack first rendered at the hip).

- Cycles draws black where a ray crosses more than `transparent_max_bounces` (8) transparent surfaces: the fox's
  Appear (seven tails and the body dissolving through Transparent BSDFs) showed black blots where they overlap;
  `render_chars.py` `render_animal` sets 64 when it dissolves (T113b).

- Particle hair on an animal at sprite size (the boar is ~45 px) reads as a solid fin, and its length does not
  follow the model's units under a scaled rig (T113): fur is a photographed pile's grain (`coat_grade`'s `fur`).

- Hair (T113b, the fox's draft 8): Blender's particle `hair_length` is 4x `normal_factor` (one field: setting one
  overwrites the other), and a particle hair's radius is in the emitter's own scaled units (lengths are not); particle
  hair reads the emitter's UVs at its root, not its Generated or normal, so bake a coat's marks to the UVs
  (`render_chars.py` `bake_coat`); Cycles' denoiser smooths strands back into a solid tube (render hair without it).

- The bronze blade (T113): one mesh (`blade_mesh`: waisted, a ridge, thin edges, nicks), `bronze_mat` (patina in patches,
  edges worn bright by the `edge` attribute). Poly Haven has no bone scan: `lambis_shell`'s photo stands for it.

- A clip made in code for the human rigs (`tools/lope.py`, the hero's loping jog, a draft of 2026-12-23, dropped by T193 on 2026-12-28): `lope_action(rig)` adds the action `Lope_Loop` to the mannequin after `setup_scene`, so a set can name it as it names the library's. The back and arms are half the jog and half the walk; the legs are solved from foot paths whose planted foot moves back at the hero's speed at `FPS`, and the hips' bounce follows from the time both feet are off the ground, shown 1.3x (6 cm was 3 px, and a side-to-side sway hid every other step's: owner, "doesnt move up and down with each step"). The Run frames need 144 px, feet at 112 (at 128 the toes toward the camera are cut): a change to `main.gd` `STEP_TIME` means a change to `SPEED` and a re-render. The library's Jog_Fwd_Loop is a sprint (7.3 m/s, 23 cm of bounce, 24 degrees of lean).

- **Each class his own way** (T193, an investigation; `tools/motion.py`, findings and costs at the end of `plan/cards/T193.md`): a run and a stand a class, made in code (`STYLES`), or a real man's jog from CMU's motion
  capture put on our rig (`captured`; clone github.com/una-dinosauria/cmu-mocap and set `MOCAP`), today's clip measured beside them (`--measure`, 20 s). Builds by stretching the rest pose (`BUILDS`), cloth by `Hang`. What today's run
  lacks: hips that turn, a head and wrists that move, a foot that stays put. A new stand means the swing and the recoil again (they start and end in it); a new build or coat means every clip; a new run touches nothing else.

- Vael, the barrow queen (T209, the last boss; `tools/vael.py`, all of her): modelled in code from the owner's three pictures on `gear_body.py`'s human,
  dressed with `gear_kit.py`; `build` writes `tools/.cache/vael/vael.blend` in ~25 s, `clips tools/.cache/chars_raw/vael 1.932 Idle,Attack,Cast,Death` renders
  (496 frames, ~35 min on 4 cores, one process a clip, `DENOISE=0`: without the denoiser it is faster and the hair keeps its strands), then `pack_sprites.py`
  (which writes the fox's sheets again too). Frames split over processes: `FRAMES=0,4,8,12`, the strips joined after. No armature: `Rig` turns her body's own skeleton in numpy from the stand she was dressed in (`QUEEN`), and each
  part is carried its own way by the name `build` gave it (`o["part"]`). A pose is a row of `CLIPS` (which way each bone points, `twist`, `curl`, `move`, how far
  hem and hair lag). What hangs near a sleeve is laid before the sleeve, or it stands off the body when the arm rises.
  In the game (`monster_types.gd` `hollow_mother`): `glides` (her Idle is her walk), `pace` (a clip's speed), `says`, `burn`, `tap`, `tall`, `waves`; `BITES`
  `"vael"` `"cast"` is a boss's own clip for the slam and the fall (Old Ember has none, so the Attack's plays: T210); `held`: how many frames she sways through while the arms are up.
  Her dead come in waves (the owner, 2026-12-31; `monster_types.gd` `WAVES`, `monsters.gd` `tick_waves`): a flood of weak ones or a pair of elite guards, by how much of her health
  is left. The flood stands 12 at once (356 draw calls with party and crew, limit 400; 0.04 ms of logic each), fewer below 50 pictures a second (`room_for`). They fall with her and pay almost nothing. Enraged she is her own negative
  (`negative.gdshader`, `monsters.gd` `turn_over`; the owner: "goes into negative colour"), not red; the sprite keeps the shader as its `mat`, and the hero's
  window is inside it, for one sprite wears one shader (`painter.gd` `see_past_boss`). `meta.json` `"room"`: px kept clear round each frame for its glow.
  Shots: `tools/tests/t209_shots.gd`; clips: `tools/tests/t209_film.gd` (neither in `run_all.sh`).
- Old Ember (T210, not in the game yet; `tools/ember.py`): a beast built in code. Her skin is drawn round a list of muscles (`parts`: capsules and balls, each on a bone; marching cubes), and the same list gives the weights and which way, how long and how steep
  the fur lies. Hair is Blender's `hair_curves` filled from numpy, rendered without the denoiser. In a dark den a coat must be painted much paler than its picture, tails need blunt full ends (pointed ones read as palm fronds), and bare
  skin reads as burnt only in one joined piece. The owner asked for a Meshy body instead (the card says what is kept).
