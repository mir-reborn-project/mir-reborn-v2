---
paths:
  - "tools/motion_check.py"
  - "tools/fight_check.py"
  - "tools/screen_check.py"
  - "tools/tests/fight_film.gd"
  - "tools/tests/blow.gd"
  - "tools/tests/screen_shots.gd"
  - "feedback.gd"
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
| Fights | `tools/fight_check.py <dir>` on the films of `tools/tests/fight_film.gd` | `swordmaster`, strips from `--strip <film> <out>` | 4.1 (15 blows: 2.5 to 7); after the blow was fixed 4.2, against 3.8 for the same 12 blows before (noise is 0.8) |
| The screen | `tools/screen_check.py <dir>` on the shots of `tools/tests/screen_shots.gd` | `lookout`, the full screens | 5.6 (11 screens: 3.5 to 7) |

- `fight_film.gd` plays 29 set fights in `gym_arena`; headless it logs every frame in seconds (enough for the script), under `xvfb-run` it also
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
- **What is left, and the reviewers name it first**: with the sabre side on, the blade points almost at the camera from frame 5 to 10, a dark sliver of 15 px, and
  shines only as he draws back (frame 14). The hit is on time, yet it looks to come before the cut. That is in the clip: a new swing, or a smear
  behind the blade (a new effect: the owner's to say).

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
- **The drowned's hand floats off its sleeve** in half his run, 58% of his attack, 68% of his death (`loose`): his render lacks the wrist.
- The hero's feet slip back at 143% of the ground (`main.md`'s pace note), the skeleton's at 224%; the brine crawler glides, no leg seen to move.
- The hare's, the hind's and the stag's loops jump where they close. Every stand plays at 12 pictures a second. Nobody has a start or a stop.
- The skeleton's attack throws its shield about; its sword hardly swings.

**The screen**
- **The picture is locked to 16:9** (`window/stretch/aspect` is unset, so "keep"): a 20:9 phone shows black bars on a fifth of its width.
- **The hero can't be seen in the boss fights**: 5% of him shows beside Vael, 63% beside Old Ember. The see-through window opens for trees and walls,
  not for foes.
- The boss's name and bar lie over his own health and mana bars. Names of townsfolk run under the BAG and TALENTS buttons.
- A foe about to strike is tinted solid red (`TELL`): fur, bone and scale turn into a flat red shape.
- BAG, TALENTS and MAP are 5.1 mm high, their letters 1.1 mm (7 and 1.6 wanted). In the inn, the crypts and the boss rooms more than half the picture is black.

## What to fix first (proposed 2026-12-25; 2 to 4 wait for the owner)
1. DONE 2026-12-25 (owner: "yes, fix the hit first and send me the build"). The blow: it counts when the blade arrives, the foe gives (a push and a tilt, no
   new art), 0.08 s of stillness, abilities that hurt on arrival.
2. The screen: fill the phone, show him through big foes, move the boss's bar, soften the red.
3. The drowned's wrist; bones that fall away; the label after the fall.
4. A swing for each kind of weapon, a cast for each kind of spell, a flinch clip for each foe (new renders; T193 looks at where better motion comes from).
