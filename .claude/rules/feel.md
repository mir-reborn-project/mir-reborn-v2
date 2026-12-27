---
paths:
  - "tools/motion_check.py"
  - "tools/fight_check.py"
  - "tools/blow_clips.py"
  - "tools/screen_check.py"
  - "tools/tests/fight_film.gd"
  - "tools/tests/blow.gd"
  - "tools/tests/screen_shots.gd"
  - "feedback.gd"
  - "monsters.gd"
  - "tools/swing.py"
  - "tools/flinch.py"
  - "tools/windup.py"
  - "tools/recoil.py"
  - ".claude/agents/dancing-master.md"
  - ".claude/agents/swordmaster.md"
  - ".claude/agents/lookout.md"
---
# Feel: movement, fights, the whole screen (owner, 2026-12-25)

The owner: "Storyline can wait till the feel is there. Feel for me comes from art, animation and combat style." Three checks, each a script
that measures and an agent that looks; whether a blow *feels* heavy in the hand stays with the owner. No screen shake (Gate 2).

| | Script | Agent, given | Today, of 10 (two sittings; 7 is good) |
|---|---|---|---|
| Movement | `tools/motion_check.py [sets]` (20 s, reads the sheets, no Godot) | `dancing-master`, strips from `--strip <set> <clip> <out> [--over <weapon set>]` | 4.6 (17 clips: 2 to 7.5) |
| Fights | `tools/fight_check.py <dir>` on the films of `tools/tests/fight_film.gd` | `swordmaster`, strips from `--strip <film> <out>` | 4.1 (15 blows: 2.5 to 7); after the blow was fixed 4.2, against 3.8 for the same 12 blows before (noise is 0.8); with the new swing 6.0, against 4.0 for the same 5 blows (blind); with the flinch 7, against 6 for the same 2 |
| The screen | `tools/screen_check.py <dir>` on the shots of `tools/tests/screen_shots.gd` | `lookout`, the full screens | 5.6 (11 screens: 3.5 to 7); at 20:9 5 (3 to 7), see T196 below |

- **The owner judges the moving clip**: `tools/blow_clips.py <old films> <new films> <out dir> bite_gnawer=Rat ...` makes a page for their phone, old and new in step and marked only A and B (its docstring: how to film
  the old game, what to ask back). Send it with the final message when a blow, a flinch or a recoil has changed; above all when the reviewers call it a tie.
- `fight_film.gd` plays 43 set fights in `gym_arena`; headless it logs every frame in seconds (enough for the script), under `xvfb-run` it also
  saves every other frame (~4 minutes for all, in four processes; `FILMS=strike_sword,bite_fox` for a few).
- `screen_shots.gd` takes each scene three times (as it is, no HUD, no hero): the difference is where the hero is. Look only near him:
  water and flames move between the shots.
- The script and the agent cover each other. Not seen by the agents: a loop that jumps where it closes, feet that slide (`motion_check` sees
  both). Not seen by the scripts: a blow that reads as an empty hand, a body lying so that it looks to stand.
- The exam and its limits: `tools/exam/RESULTS.md`. After changing a brief, sit it again (`exam.md`).

## The blow (built 2026-12-25; `tools/tests/blow.gd` holds it)
- **A blow counts when it arrives.** A swing: at the clip's frame `BLOW_FRAME` (5: 0.17 s; every hero weapon, both bodies). An ability: `use_ability` puts its
  blows in `blows_due`, each with the hit's `"at"`, and `land_blow` strikes then (damage, stones, riders, flash, sound). `fx.arrivals` writes `"at"` from the
  same functions that move the effect (`flight_time`, `leap_time`, `wave_time`, `spin_at`): **a new ability needs its arrival there**, or it hurts at once.
  A bolt follows its foe if he moves. Tests that ask what a cast did call `g.land_blows()` first.
- **The foe gives**: `give_way(m, from, k)` pushes his picture 16 px and leans it 15 degrees from the blow, held 0.08 s, eased back by 0.36 s
  (a boss 0.45 of it; the crew's blows half and without the hold; a killed foe stays pushed). He stays on his tile, a wind-up goes on.
  9 px and 8 degrees could not be seen.
- **The pause**: `BLOW_HOLD` 0.08 s on the hero's clip and the foe's, then the clip runs a quarter faster until it is made up, so a swing still takes
  38 frames and `balance.py` holds. Count the hold to the split second, not in whole frames: rounding it up slowed the builds.
- **The swing** (built 2026-12-25, owner: "make the new swing"; `tools/swing.py`, `characters.md`): the old clip pointed the sabre at the camera side on as it hit (a dark
  sliver of 15 px) and shone only as he drew back. The new one is cocked over the shoulder by frame 2, in the foe at 5 with 54 to 72 px of sabre in sight and shining
  whichever way he faces (19 to 56 before; the rusty sword 27 to 47, 15 to 48 before), down at his shin by 7, home by 16. The Dancing Master: 7, PASS, after five drafts at 5 or 6; blind against the old one 5 to 4 (the third draft 6 to 3), "clearly".
  All three classes, every weapon, and Cleave, Sunder and Shoulder Rush play it. It cuts from his right to his left: Cleave's `fx_sweep` is turned over to go with it.
- What the drafts taught: the frames right after the hit are the ones a reviewer calls dead (something must still be moving in each: shoulders, free arm, blade); a free arm left as
  the library has it sticks out like a signpost; what is measured (the tip 0.10 m over the floor, `--measure`) can still look as if it went through it, facing left.
- **The flinch** (built 2026-12-25, owner: "make the foes flinch"; `tools/flinch.py`, `characters.md`): the skeleton (all his weapons, the elite) and the drowned man play a `Hit` clip when
  struck: thrown back, caught on the back leg, up again within 0.52 s (his next blow comes at 0.63). It takes the place of the lean; the push stays, 14 px (at 6 he seemed to stay in the blow). Its first frame is
  held with the blow, so it must hold most of the throw. A foe struck on his way stops for `FLINCH_STOP`, then hurries on to be in time, so `balance.py` holds. A wind-up, a boss and the crew's blows know no flinch; the crew's small push does not cut one short.
  Struck from behind he only leans (`faces`): the clip throws him backwards, so it would throw him into the blow.
  The Swordmaster, blind against the same blow without it: skeleton 7 and 6, drowned man 7 and 6, "clearly" both. The Dancing Master: the drowned man 7, PASS; the skeleton 5 (6 the draft before):
  his back foot drags as it comes home and his bones do not rattle. Six drafts; his notes on the last ones pull against each other, so the owner's eye comes next.
- **The crew flinch too** (owner, 2026-12-26: "make the crew flinch"; `crew.struck`): the Captain, his sailors, and the turned, whatever they were. Up to eight foes strike
  the Captain at once, so he gives to one blow at a time and flinches once in `FLINCH_EVERY` (1.2 s) at most; not in a stride, a swing or a leap; his own next blow cuts it short, so the crew strike as often as before.
  The Swordmaster: the sailors 7, PASS; the Captain 6 (too light for his size; he has been pushed less far since, `CAPTAIN_GIVE`, not judged again).
- **Every foe flinches** (owner, 2026-12-26: "now do the other foes"): the foxes (all but the two bosses), the rats, the squirrel, the limule, the mudeater and their elites. The rat is shoved rump first,
  its head aside; the squirrel sprawls back; the crab's front is knocked up, its back rim on the floor; the mudeater is stood up straight and thrown back.
  The Swordmaster, blind, second draft, new against old: fox 6 and 3, rat 6 and 2.5, squirrel 5.5 and 3, crab 5 and 2 (its skid shortened since, not judged again), mudeater 7 and 2, "clearly" all five.
  Draft 1 taught: a beast that rears with head and paws at the hero is about to spring; a shell seen on edge is "a smaller, floating creature"; a tail moved by its end alone kinks and stretches.
- **The crab's shadow** (owner, 2026-12-26: "fix the crab's shadow"): it was drawn 44 px ahead of its tile (its middle measured with the tail on). Its shell is over its tile now (`"ahead"` in
  `render_chars.py`; the sheets' offsets moved, no picture drawn anew) with a shadow broad enough to be seen round it, which goes where the shell goes (`foot_shade`; `blob`, `skid` in `monster_types.gd`).
  From its own tile its whip fell short of the hero, so it darts at him as it strikes and settles back (`dart`). The Swordmaster, blind: 5 against 3, struck and striking, "clearly" both.
- **Foes' bites hurt as they land** (owner, 2026-12-26: "fix the foes' bites"). They hurt 0.12 to 0.48 s after the claw, teeth or tail had been and gone (8 of 9 films; the Bones' sword and axe were right), and most
  stopped short of him. Now a foe draws back over the wind-up, holds there, and strikes at the clip's own speed, so its `land` frame falls on the hurt (`BITES` in `monster_types.gd`, `gather` and `bite_frame` in `main.gd`);
  its body draws back 9 px, leaning further and further (`bite_lean`), and darts what its `reach` lacks (`dart`: from its tile to the hero's near side, so a cub darts far and Old Ember not at all). The greatsword is held overhead the same way (its row in `ARMS`),
  a boss draws back over the whole warning of a slam or a firefall and lands as it falls, and a turned foe's blow counts when it lands (`crew.lands`). Warning, damage and time between bites are as they were.
  Measured by `fight_check.py` "bites" (from the sheets' pixels: 0.05 s at most) and `blow.gd` (every kind, eight sides). A new foe needs a row in `BITES`, or its clip just plays through.
  The Swordmaster, blind, new against old: fox 6 and 4, rat 6 and 4, squirrel 7 and 2, crab 6 and 2, mudeater 6 and 2, drowned man 6 and 4, greatsword 7 and 5, "clearly" all seven. With the lean against without (at 0.11):
  "barely" better for three, the same for the squirrel; it was made bolder after (0.17), not judged again. Left: the tint still does most of the warning (a glow since T196; true wind-ups since, below); the
  greatsword stands up from its last frame in one jump (its clip does not end in Idle's pose).
- **True wind-ups** (owner, 2026-12-26: "make the new wind-ups"; `tools/windup.py` and `MADE` in `pack_sprites.py`, how: `characters.md`): three shapes that cannot be mistaken for each other or for a stand.
  The mudeater rears onto his back leg, an arm cocked behind his head, and stamps in and clubs down; the drowned man sinks with both arms behind him, then lunges for the throat; the fox (the cubs, Old Ember and Vael
  too) bows, nose down and rump up, springs clear of the ground and bites as it comes down. `"keyed"` in `BITES`: the picture is not slid or tilted (their feet are planted), and it loads on to the strike
  (`GATHER_KEYED`: a held pose reads as a statue). The Captain wears the drowned man's: his blow counts as his hands arrive, one every 1.73 s as before (`crew.BEAT`); a turned foe strikes every 1.3 times its
  own attack time whatever its clip's length (`crew.rest` took every clip for 16 frames).
  The Swordmaster, blind, new against old, third draft: PASS, 7; fox 7 and 5, mudeater 7 and 4, drowned man 8 and 4.5, "clearly" all three (the first two drafts the fox only "barely"). The Dancing Master is harder on
  the clips by themselves: drowned man 6, mudeater 5, fox 5, REVISE. Left, by his notes: the last two frames of each coil are nearly one pose; the mudeater's standing knee is too straight; the drowned man's
  hands do not close on anything; the fox's jaws do not snap (its pack has no such frame).
- **The rest of the wind-ups** (T197, 2026-12-26; how: `characters.md`): the rat hunches, rump high and head low, and darts out flat; the squirrel sits up tall under its tail and throws itself
  claws first; the crab settles flat, its whip (2.6 times thicker now, in every clip) drawn up and back, and lashes; the Bones cock the sword or axe behind the shoulder, shield held to him, and step in with the cut (a clip
  of their own, `Cut`; the sailors keep `Attack`). All `keyed`, elites too; warning, damage and time between blows as they were. Only the greatsword still slides and tilts.
  The Swordmaster, blind, new against old: Bones 7.5 and 5.5, squirrel 7.5 and 5, both PASS, "clearly"; crab 6.5 and 4, "clearly", but REVISE; **rat 5.5 and 6, the old one "barely" better**, REVISE, after its one send-back
  (5 the draft before). The Dancing Master on the clips: Bones 7, squirrel 7, rat 7 (5.5 the draft before), PASS; crab 6, REVISE, not sent back: the budget was spent.
  **The owner, 2026-12-26, on looping clips of old and new marked only A and B, at the game's speed: the new one is better, all four, the rat too.** The reviewers' strips show every second picture of a clip, so "jumps in one step" may be
  the strip's fault; and one sitting's marks vary by 0.8, so 5.5 and 6 is a tie: the owner's eye on a moving clip decides.
  Left, by the reviewers' notes. Rat: its paws reach out while it coils, so it looks like a stretch: hips and chest should draw back over the hind feet; the jaws do not snap. Crab: the shell hardly moves
  (sink and tip it, heave it up, drop it), the lash ends lying across the shell like a stick, and the tail folds in a sharp elbow at its root. Bones: the blade goes from high to low in one picture. Squirrel: it slides home without a hop.
  Before and after: `tools/mockups/t197_windups.jpg`. Look at a film before a reviewer does: two of the old game's showed only a white glow (once; filmed again they were right).
- **The hero feels a blow** (T195; `main.hero_struck`, `tools/recoil.py`): every bite, slam and firefall that takes health pushes his picture away from who struck him, as foes are pushed (16 px and a lean; when he
  recoils nothing pushes it: the clip throws him, T199), out in two frames (all of it in one read as a jump), held 0.08 s, home by 0.36 s. His tile, path, run, swing and the camera go on as if nothing had happened. Standing, facing the blow, he plays `Hit` as well: 12 frames
  at 30 a second (0.4 s, and `BLOW_HOLD` on the first), and any step, swing or cast cuts it in its own frame. The full push and the clip come once in `Crew.FLINCH_EVERY` (1.2 s); the blows between give him 0.35 of the push
  (`HERO_GIVE_SOFT`; none while he recoils: his feet stand). From behind only the push; a burn or a blow the barrier takes, nothing. `damage_hero` takes where the blow came from as its third argument: **a new way to hurt him passes it**, or he stands like a post.
  `fight_check.py`: "warn" had three fights where he did not answer (struck running, and twice in his swing), now none.
  The Swordmaster, blind, new against old, second draft: PASS, 7; standing 7 and 6, in his swing 7 and 5, running 6 and 5, "clearly" all three.
  The Dancing Master on the clip by itself, REVISE twice: 4, then 5. Before and after: `tools/mockups/t195_recoil.jpg`.
- **The recoil drawn again** (T199; how: `characters.md`). What slid was the game's push of 14 px, not the clip: the clip holds the throw now, his front foot stays where it is on the screen (0 px facing right, under 1 facing left), the back foot is lifted and set down
  once each way; the deepest bend is in the first two frames, the sabre keeps to one path clear of his legs (the wrist 29 degrees facing right, 39 facing left, where 30 was asked), the free arm bends and trails. **Struck as he runs**
  his stride is held for `BLOW_HOLD` and hurried after (`RUN_CATCH`), thrown back 22 degrees (`RUN_LEAN`; 15 before), and he reaches every tile in the frame he would have (`blow.gd`). **The flash** is a light, not a stain (`HURT_GLOW`: no channel below 1).
  The Swordmaster, blind, new against old, twice. First: standing 6 and 7, **the old one "clearly"** ("a crouch"); running 6 and 6, in his swing 5 and 5, "the same". After the one send-back: standing 6 and 7, **the old one "clearly"** again
  (its free arm flies high, the new one's "reaches toward the fox"; but the old one "drifts off his spot" and comes back abruptly); running 5 and 6, the old "barely"; in his swing 5 and 5, "the same". REVISE, all three.
  The Dancing Master on the clip: 5, REVISE, then **7, PASS** (left, by his notes: he does not sink enough as he catches himself, 4 to 7; the body is nearly still from 3 to 6; the chest could turn more against the hips). So the two pull against each other.
  **The owner, 2026-12-26, on looping clips of old and new marked only A and B, at the game's speed: standing, running and struck in the dark the new one is better; in his swing the same.** As with T197, the moving clip settled what still strips could not.
  Before and after: `tools/mockups/t199_recoil.jpg`. If running must be better still: a clip of its own (the same legs, chest and head thrown back, 22 frames) costs about what all his Run sheets hold, 33 MB of PNG, about 11 MB to the web copy.
- What T199's drafts taught: his body and his feet are one picture, so what the game pushes, slides: a push belongs in the clip or on a man off his feet; a lean toward the camera is a crouch; a way home that is the way out played backwards has no catch in it.
- What its drafts taught: a crouch that is too deep makes him smaller, not struck; the arm with the blade must stay low or he seems to parry; the back foot must be lifted and set down, or he slides; seen from the front the free arm
  must not swing out (`recoil.facing`) or he waves.
- **The warning glows** (T196; owner, 2026-12-26: "add softening the red warning"): it was one flat red in one frame. Now `mobs.show_tell` lays a warm glow over the foe's own colour every frame of
  the wind-up: 0.3 of it at once (`GLOW_START`; without that a rat's took 0.2 s to be seen), rising to its height at the blow, the 8% of growth easing in with it. `TELL` has two strengths: `faint` for a
  `"keyed"` foe, `strong` for the rest (since T197 only the greatsword). A blow's flash goes back to the glow (`feedback.gd`, the sprite's meta `glow`). An enraged boss keeps more of its own colour (`ENRAGED`)
  and glows gold, not red: on a red beast more red says nothing and is flat. It is `modulate` only; the times are as they were.
  The Swordmaster, blind, new against old: fox 7 and 6 and the Bones 7 and 6 "barely" (by day), both PASS; second draft the rat 7 and 5 "clearly", the crab in the dark 7 and 6.5 "barely", Vael enraged in the dark 7 and 4
  "clearly"; the first draft had the rat and the crab level at 6. Those are marks for the warning; for the whole blow the rat got 6 and the crab 5, REVISE: their bodies hardly moved (T197 since).
- What its drafts taught: a foe who steps, folds or reaches forward as he recovers reads as attacking; feet that go back and come home read as walking on the spot; facing away from the
  camera, a man bent back only gets shorter, so there he bends back less (`facing`); arms must swing wide of the body to be seen at all.
- **What is left**: struck in his own swing only the push and the flash show it (the Swordmaster: "mostly a repaint"; a jolt of head and shoulders would be a clip of its own); Old Ember and Vael only give a little (on purpose: they are bosses); the hero's body is still nearly the same in frames 7 to 10.

## What they found, 2026-12-25 (all checked by eye)
**Fights** (the first three are fixed, see above)
- The blade reaches the foe 0.17 s after the tap, the blow counts at 0.33 (`prog >= 0.5` in `main.gd`): flash, number and sound come 0.15 s late, while
  the sabre is edge-on to the camera and all but invisible. Every class, every weapon.
- 11 of 11 struck foes stand exactly as before: a flash (`feedback.gd`) and a number. No monster set has a Hit clip. No pause on the blow.
- Six of seven abilities hurt the foe in the frame the button is pressed (0.02 s): the firebolt's number shows before the bolt has flown.
- One sound family (`hit`) for every weapon on every foe. The three classes share 83 to 90% of their outline in every clip: one body, one swing.
  Every spell is the one `Cast` clip, a held pose of 7 frames; Cleave, Sunder and Shoulder Rush are the plain swing.
- A killed skeleton stands 0.3 s, then falls onto the hero. The "15 gold" label covers a foe before it has fallen. The dead fox seen from its feet's
  side looks as if it stood.
- Good: the tap answers in one frame; every foe's blow is announced 0.5 s or more; the great sword's blow got 7 twice.

**Movement**
- FIXED 2026-12-25: the drowned's hand floated off its sleeve in half his run, 58% of his attack, 68% of his death (`loose`): he had no forearms (`characters.md`). All his clips are drawn anew.
- The hero's feet slip back at 195% of the ground (143% until 2026-12-27, when his legs went from 22 pictures a second to 30: `main.md`'s pace note), the skeleton's at 224%; the brine crawler glides, no leg seen to move.
- The hare's, the hind's and the stag's loops jump where they close. Every stand plays at 12 pictures a second. Nobody has a start or a stop.
- The skeleton's attack throws its shield about; its sword hardly swings.

**The screen**
- FIXED by T196: the picture was locked to 16:9 (black bars on a fifth of a 20:9 phone; how it is laid out now: `ui.md`), the boss's name and bar lay over his own, a foe about to strike was a flat red shape.
- **The hero in the boss fights**: 3% of him showed beside Vael, 21% beside Old Ember. A boss before him wears the see-through window (T196, `painter.see_past_boss`, `SEE_BOSS`), cut to a man's shape: 59% and 70% now
  (the share moves with his swing). A wide faint one made a ghost of him and a ring of Vael; nearly clear, with a tight edge, the boss stays whole round it. The Lookout, twice: Old Ember's room 4, then 5; Vael's 3, then 4,
  REVISE: he is there to be seen, but dark on a dark floor.
- **The pale rim** (owner, 2026-12-26: "add the pale rim on the hero"; `painter.show_rim`, `rim.gdshader`): while a boss covers him a copy of his picture sorts just in front of the boss and draws only light along his edges, so his
  whole outline is seen, also over solid fur. An even line reads as a cartoon's: it falls from above, feathers in over 3 px and keeps some of his colours. "Find the hero" passes in both rooms (16 and 17; 15 and 14 without). The Lookout,
  twice: Old Ember's room 5 (found at a glance, light on his head and shoulders), Vael's 4 ("a drawn outline"), REVISE; what it asks for next is more of his own colour inside the rim, and no yellow tile line while he is covered.
- The Lookout on the wide picture, 11 screens: 5, REVISE (the square by day and the bridge 7; the crypts 3). The HUD's corners and the boss's bar are well placed. Left: names of townsfolk run under BAG, TALENTS and the
  minimap; the hero is dark on dark ground in the dungeons and at night.
- BAG, TALENTS and MAP are 5.1 mm high, their letters 1.1 mm (7 and 1.6 wanted). In the inn, the crypts and the boss rooms more than half the picture is black.

## What to fix first (proposed 2026-12-25; 2 to 4 wait for the owner)
1. DONE 2026-12-25 (owner: "yes, fix the hit first and send me the build"). The blow: it counts when the blade arrives, the foe gives (a push and a tilt, no
   new art), 0.08 s of stillness, abilities that hurt on arrival.
2. DONE 2026-12-26 (T196): the screen fills the phone, he shows through a boss, the boss's bar is at the foot, the red is a glow. Left: he is dark on dark in Vael's room (above).
3. The drowned's wrist DONE 2026-12-25; bones that fall away; the label after the fall.
4. The heroes' one swing DONE 2026-12-25 (owner: "make the new swing and send me the build"). The skeleton's and the drowned man's flinch DONE the same day
   (owner: "make the foes flinch and send me the build"). The other foes' DONE 2026-12-26. The hero's own DONE 2026-12-26 (T195, T199). Left: a
   swing for each kind of weapon, a cast for each kind of spell (new renders; T193 looks at where better motion comes from).
