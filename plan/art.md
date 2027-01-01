# Art: the style, the reviewers and the art cards

Read when your card makes or re-makes art, or sends a draft to a reviewer. Moved word for word from PLAN.md on 2026-12-17.

## Style (owner, 2026-12-03)

`STYLE.md` and its board (`tools/mockups/style_board.png`, approved by the
owner as drawn) are the look every piece of world art is held to: rendered
in Blender from photographed materials, worn and muted, one sun, real size;
nothing painted in code or drawn by hand. Owner: "a whole lot of work
happens before I see its not right", so from T101 every sheet of new art
passes two checks before it is sent to the owner:

1. **The art check.** `python3 tools/style_check.py <the new PNGs>` against
   STYLE.md's ranges; an OUT piece is fixed or named in the sheet's tap
   question, never sent silently. CI lists what a push puts out of range on
   its summary page ("Style check"; it never fails the run).
2. **The art lead.** Weatherby, the `art-lead` agent (`.claude/agents/art-lead.md`)
   gets the sheet, which shows the board's Yes row beside the draft (and
   an art card's target panel, "Art cards"), and answers PASS or REVISE
   with at most five fixes, each naming a STYLE.md rule (or "Target": a
   piece that does not read as its target). On REVISE the session fixes
   them in one more draft round and sends that to the owner whatever the
   second verdict (one send-back at most, so it never loops). Both
   verdicts go in the Log beside the owner's answer. It judges look only,
   never the card's choices; the owner has the final say.

**The art lead runs on Sonnet** (its file's `model`, whatever the
session's model): the first full review (15 sheets, 2026-12-03) ran on
Opus and cost about 1.4M tokens; a card's own sheet is one review of a few
pieces, and it stays on the sheet (at most five other files opened).

**Everything is reviewed** (owner, 2026-12-03: "set it up so everything
is systematically reviewed"; brought to `main` at Gate 13c):
`tools/style_review.py` keeps the art lead's verdict per asset in
`tools/style_ledger.json`; a card that adds or changes art files its
sheet's verdict (`--record`); `--status` lists what is sent back,
unreviewed or changed (CI's summary shows it under "Style check"). The
first pass over everything ran on 2026-12-03 (121 of 228 sent back);
Gate 13c filed T103–T106's pieces as passed.

**What a pass is worth** (owner, 2026-12-25: "Sometimes I accept the standard after multiple revisions just to keep things moving"; 2026-12-28, of
the town's wall: "Are they holding my pass in too high regards?"). A pass, the owner's too, means "good enough to move on" on the day it was given:

- It is never a reason to call a piece good, to leave it out of a review, or to hold other work to it. The board's Yes row is chosen by look
  (`style_board.py` `OFF` names what came off it, and why).
- It runs out. The ledger used to look at a piece again only when its file changed, so the wall went four weeks unseen while everything round it
  got better. Now the pieces passed longest ago are marked again at every gate by someone who doesn't know they were passed: "The blind look",
  `plan/gates.md`, `tools/blind.py`.
- What the owner **chose** (the wall's line, its ditch outside, a design they picked) still stands until they say otherwise. How well it is
  made does not.
- A card that touches a passed piece says how it looks beside the newest work near it, in one line with its mark.

## Reviewers (owner, 2026-12-04)

The art lead showed that a cheap check before the owner sees a draft
saves whole rounds of their time, so the team has a few more, each
judging one thing only. Every reviewer answers in a fixed short form
(PASS or REVISE, at most five fixes, each naming its rule), never edits
files, runs on Sonnet (its file's `model`) and sends a draft back once at
most; the session fixes and sends the next draft to the owner whatever
the second verdict. Verdicts go in the Log beside the owner's answer. The
owner has the final say.

| Reviewer | Judges | Form | When |
|---|---|---|---|
| **Weatherby**, the art lead | the look of new world art, against STYLE.md | agent `art-lead` | every draft sheet of art ("Style") |
| **The Surveyor** | a place's layout from the game camera | agent `surveyor` | every draft of a place, a dungeon floor or a piece set in the world, whether its card names it or not ("Places made for the camera") |
| **The Quartermaster** | the phone budget: draw calls, texture memory, logic, texture sizes, the web build | script `tools/budget.py` | every CI run (summary page, "Budget"); recorded at the end of every card (below) |
| **The Geographer** (owner, 2026-12-21) | whether the land could exist: what meets what, banks and shores, causes, ruled borders, the grounds' colour on screen; each fix on the cheapest rung of the ladder (`world.md`) | script `tools/geo_check.py` and agent `geographer` | every draft that lays or changes outdoor ground or water (`gen_world.py`, `town.py`, a ground photo), beside the Surveyor; today's OUT lines are the baseline, so a card is held only to what it adds where it works |
| **The Joiner** (owner, 2026-12-21) | whether anything gives the tile grid away: walls a whole tile thick, the same piece twice in a row, rows, ruled edges, tile diamonds; each fix on the cheapest rung of the ladder (`tiles.md`) | script `tools/tile_check.py` and agent `joiner` | every draft that lays or reshapes land (`gen_world.py`, `province_base.py`), a place, a room, a run of kit pieces or props, whether its card names it or not, beside the Surveyor, on in-game shots (`tools/tests/tile_shots.gd`); today's OUT lines are the baseline, so a card is held only to what it adds where it works |
| **The Caulker** (owner, 2026-12-23) | whether a seam still shows where a card set out to close it: before and after shots of the same spots (`plan/cards/group_seams.md`) | agent `caulker` | every draft of a card that names a cause or a place in `plan/seam_sweep.md`, beside the others |
| **The Dancing Master** (owner, 2026-12-25) | movement: planted feet, loops, weight, a body that turns as one | script `tools/motion_check.py` and agent `dancing-master` | every draft that adds or changes a clip, on strips (`--strip`); how in `feel.md`, today's scores the baseline |
| **The Swordmaster** (owner, 2026-12-25) | how a blow answers: its moment, the struck one's give, the warning, the fall | script `tools/fight_check.py` and agent `swordmaster` | every draft that changes a fight, an ability, a weapon's swing or a foe's reaction, on film strips |
| **The Lookout** (owner, 2026-12-25) | the whole screen as held in the hand: the hero found at a glance, light, mood, clutter, buttons and writing | script `tools/screen_check.py` and agent `lookout` | every draft that changes light, the HUD or a whole place, on full screens |

**The 7 rule, on trial** (owner, 2026-12-25: "yes"; on T187 only, the card says how). Weatherby and the Joiner give a mark; 7 or more
from both at two separate looks is finished, less is fixed without asking the owner, and after two rounds they decide. The three
feel reviewers have marks too, but no rule hangs on them yet.

**A known fault is counted** (owner, 2026-12-23: "textured Minecraft boxes"). T172 put 1,169 rock cubes on tiles that had
none, and no reviewer said so: the Joiner was not called, since the card didn't list it, and the Surveyor and the Geographer were
told the cubes were "known and not this card's". So:

- A brief may call a fault known (a later card's, a placeholder) only with its count before and after, and how much of it stands
  where there was none: for rock cubes `python3 tools/tile_check.py --against origin/main`; for anything else, count it.
- If the card made more of it, or put it in new places, it is this card's too: the brief says so and asks the reviewer to judge it.
- The owner gets the same count, in the pull request and in the final message. Never "still there" for a thing the card put there.

The Quartermaster warns at 80% of a limit (WARN) and when a number moved
more than 20 draw calls or 5 MB since the last recorded card (GREW); a
WARN or GREW is one Parking lot line for the next gate. Since the review
of the reviewers (owner, 2026-12-15) it judges texture memory on a
2400×1080 phone as well: CI measures at 1280×720 and the screen buffers
grow with the screen, so a phone holds ~21 MB more than CI says (run 522:
Saltmere's 70–71 MB is ~91–92 MB on a phone, a WARN CI's number never
showed). Logic and Saltmere's load time are GREW past twice the last
record, not before: the CI runner alone moved them 1.7–1.8× at T134 with
no code changed. At the end of a
card whose CI run is green, record it as the new baseline with the Log
row: `python3 tools/budget.py --run <CI run number> --record <card>`
(reads the run's job log through `gh`; commit `tools/budget.json` with
the Log row). Its history shows which recorded card moved texture memory
most.

To come, written as cards at a gate when their work starts (Later):
**the Notary** (originality and licences: every new PNG and OGG credited
CC0 or OFL in its `CREDITS.md`, a script; new names, NPC lines and item
text free of Mir's and other games', an agent), **the Gilder** (the HUD
and panels against the mock-up at phone size, with the UI cards; the
art check measures nothing in `ui/`, so T120's icons have only the Log),
**the Regular** (a player's eye on the bot's shots and the effects
sheets: tells, HP bars, the way out; with the dungeons' polish), and a
gotchas lint (CLAUDE.md's "Hard-won gotchas" as a CI script: local
arrays in shaders, `mat2` uniforms, `FileAccess` on `res://`).

## Art cards (Gate 13c's rules for its re-render cards; standing since Gate 13d)

A card that makes or re-makes art:

- keeps what the owner chose at a gate or in a draft round (the card
  names it) and fixes how it is made: photographed materials, wear,
  bevels, broken outlines, one sun (STYLE.md's rules 1-5; an asset's
  reason is its line in `style_review.py --status`);
- judges the look at **1920×1080**
  (`xvfb-run -a -s "-screen 0 1920x1080x24" <godot> --resolution 1920x1080 …`)
  and follows "Places made for the camera";
- **asks for the owner's picture before it models anything** (owner, 2027-01-01: "You are better at requesting images than creating
  them, we are hitting the same problem as before, this is a workflow issue"). It was the fourth time: the gear's figures in code
  ("a low budget nativity"), the many-tailed fox, Old Ember's body, then T219's helmets, whose session had the right place for
  pictures written down and never looked there. So, for anything with a design of its own (a figure, creature, armour, helmet,
  weapon, set piece), and for an owner request as much as for a card:
  1. look in `plan/pictures.md` for its picture; if there is none, write the prompt, put it on the board and **stop there**, the
     card HELD for it. No shape, draft or panel of it is made in code first. Code that needs no look (a slot, an item's row, a test) may go ahead;
  2. once the picture is in and the owner has said yes to it, the model comes from it (Meshy, which the owner runs, or our mesh wearing the
     picture's own surface), and the target panel below shows the picture beside it;
  3. it needs no picture when it is a piece of a kit the owner has passed (rocks, walls, hedges), a recolour, a re-render or a fix they named;
- starts from a **target the owner approves** (owner, 2026-12-15, after
  the review of the reviewers: 5 of the 18 drafts Weatherby passed came
  back on how they read, and the fox, the fire and the cave spent their
  rounds finding out what was meant). Before draft 1 the session makes
  one panel, `tools/mockups/<card>_target.png`: each new piece from the
  game camera at 1:1 beside the slice's cottage, with one line under it
  on what it must read as ("a cave mouth cut into a hillside; its dark
  inside is the first thing you see"). It holds whichever of these the
  piece has: a grey shape render (no materials, 8 samples: outline,
  size and mass; seconds here); the passed pieces it must match; the
  card's mock-up (the effects' `tools/mockups/effects_*.png`); photos the
  owner sends. No painted concept art (STYLE.md: painted reads as
  cartoon) and nothing from another game; a picture that is not ours,
  CC0 or the owner's own is reference only, never committed (T120's
  hat). `plan/pictures.md` says which of the owner's there are and where. The panel goes to the owner with one tap question ("Is this the
  target?") before any material is rendered; a "no" redoes the panel and
  is not a draft round. Every draft sheet then shows the approved panel
  beside the draft, and the art lead judges the draft against it. A card
  that only re-renders a piece the owner has passed (a full set, a
  recolour, a fix the owner named) skips it: the passed piece is the
  target, unless the owner or a blind look has found it weak since;
- renders a draft first, runs the art check and the art lead on its
  sheet, then sends it to the owner (below); at most three draft rounds
  before the owner's word;
- makes every draft sheet show, beside the board's Yes row and the
  target: each piece at 1:1 in the game; a 3×3 patch of anything that
  repeats (a decal, a heap, a wall run, a ground), tiled as the game
  lays it, so a printed look shows (T107b's heaps "need to tessellate so
  they don't look printed"); and, on a redraft, the owner's last
  send-back word for word under it, which the art lead checks point by
  point (owner, 2026-12-15, the review of the reviewers);
- renders the full set once, where "A draft first" says, then files the
  verdicts: `style_review.py --record PASS <keys> -- "<card>: art lead
  PASS on draft <n>; owner: <their words>"`, or `--record HELD <key> --
  "<their words>"` for a piece the owner keeps as it is. It is done when
  `--status` lists none of its assets as REVISE or changed (`fx/`, `ui/`
  and `items/` are not in the ledger: the art lead's verdict goes in the
  Log row);
- runs one at a time with other render cards: two renders at once
  overwrite `data/props.gd`;
- has a budget from T103–T114's runs (45–145 calls, 1.2–2.6x their
  budgets: draft rounds, the art lead's revise rounds and the renders'
  waits), so art cards are budgeted 55–90;
- counts the owner's send-back of the same piece toward the stop rule's
  two fix attempts (Gate 14). After the second, the session keeps the
  closest version, says so, and holds the piece for the gate. T120's
  Captain went through five hats, and T118 ran four sessions.

**A draft first, then the full set once** (owner, 2026-12-01; the render's
place, owner, 2026-12-03: "Can this be coded in as procedure please").
Before its full set a card renders the few pieces its "Draft" line names
at 8 samples (`RENDER_DRAFT=1`; 32 otherwise), here, places them in the
gym or the town and shoots them from the game camera at 1920×1080: one
sheet `tools/mockups/<card>_draft.png` (the card's one look before its
final one). The sheet passes the art check and the art lead first
("Style"); the session sends it to the owner with one or two tap
questions and waits; the answer goes in the Log. A "no" means another
draft round, never a full render. Then the full set renders once, where
its time here says (Kaggle saves hours of waiting, not usage: a render
costs no tokens, and Kaggle costs the owner a step and ~4 minutes of
setup a run):
- **Estimate** the full set's time here: renders (each variant counts; a
  character set counts once) × the time one takes here, at full samples
  on this cloud's 4 cores. A kind with no time in the table: render one
  piece of the set here first, time it and put the time in the table.

  | Kind (script) | One render here |
  |---|---|
  | rock face, 128 px (`render_rocks.py`) | ~40 s (`run_x4` 38 s) |
  | rock face, tall (`render_rocks.py`) | ~80 s (`tall_run_x4` 79 s) |
  | a small bridge (`render_bridges.py --pieces`) | T178: 7 looks in 6 min, four processes side by side (`BR_THREADS=1`; ~140-350 s a look, rails and all) |
  | the packhorse, the trestle (`render_bridges.py --pieces`) | T179: ~5 min each at full samples; a draft 1-3 min |
  | the whole kit (`render_rocks.py --t173`) | T173: 127 renders in 108 min, three processes side by side (a low piece ~70-130 s, a tall one ~160-200 s that way) |
  | the falls and river rocks (`render_rocks.py --t192`) | T192: a tall fall ~10 min at full samples, three side by side (`RENDER_DRAFT=1` ~1-2 min); 22 renders |
  | the mill's works (`mill.py`, the house, `render_rocks.py weir`) | T180: ~4 min each at full samples, one after another (each writes `data/props.gd`); a draft of all three ~3.5 min |
  | dungeon wall (`render_rocks.py --dwall`) | ~22 s (T134: the 40 renders of both kits 14.8 min, ~6 s a draft piece) |
  | quay, timber (`render_rocks.py`) | ~30 s (T109: the 21 renders 10 min) |
  | the town's wall (`render_rocks.py <piece>:<look> --work <dir>`, then `--file <dir>`) | T206: its 39 looks 8.5 min at full samples, four side by side; a draft 6.5 |
  | hedge (`render_rocks.py`) | ~50 s (T105) |
  | building (`render_buildings.py`) | ~4 min (T110: the lighthouse and four board-roofed pieces 20.5 min; T91's 14 kit pieces ~12 min) |
  | the town's houses side by side (`render_buildings.py --kit <id> --work <dir>`, then `--file <dir>`, `HOUSE_THREADS=1` each) | T189: at full samples 5-20 min a house on one core with four to six side by side, the eleven with the lighthouse, the boats and the quay ~65 min; a draft (`RENDER_DRAFT=1`) 3-7 min each; the shadow passes run at half size now (`render_passes(half=)`) |
  | the mill's house (`render_buildings.py --kit mill`, T194) | a draft ~2 min; the colour pass alone (stop `render_passes` after its first render) 26 s, enough to judge the look |
  | tree (`render_props3d.py`) | ~1.5 min (T187, full samples: eight trees and pines ~17 min on four cores, two at a time beside the decals; a draft ~5) |
  | prop (`render_props3d.py`) | ~1-4 min (T106's stalls ~4 min) |
  | decal (`render_props3d.py`) | ~10 s at full samples (T187: 50 with three barrows and two rings inside those 17 min; a draft ~2) |
  | effect strip (`render_fx.py`, T117) | ~1-6 s a strip (T117: the Sellsword's 15 slots 61 s at 32 samples, its two dust strips of volume noise ~50 s of it); fire of volume noise ~3-6 s a 96-128 px frame at 8 samples (T118: the Ashcaller's 10 slots 237 s at 8 samples; at 32 samples its eight shared slots 220 s, `fx_fire_band` (10 frames of 320 x 248 at twice the samples) 332 s and `fx_pillar` 43 s; T118b: `fx_wildfire` (10 frames of 224 x 200 at twice the samples) ~140 s at 8 samples, ~220 s at 32 (beside a Godot test); Mantaflow fails in the pip bpy 5.3 build; T119: the Saltbinder's 9 slots 48 s at 32 samples, `fx_rot`'s volume 40 s of it, the same at 8; T126: the six new strips 84 s at 32 samples, `fx_embers`' and `fx_ash_burst`'s volumes 69 s of it, ~75 s at 8; T127: its five status strips and the sigils' Hagstone row 6.5 s at 8 samples, 4.6 s at 32) |
  | character set (`render_chars.py`, every clip and direction) | ~0.6-0.75 s a frame (T149 at 2x, 16 samples: ~0.55 s a frame here, ~2.5 min a set; the 15 town sets and the Drowned 35 min, Bones, its rare and the five animals 23 min; T113: the merchant's ~4 min, the 13 sets ~1 hour here; T114: a hero set is 776 frames, ~10 min; T184: a figure's scene now stays loaded between frames, 0.4-0.7 s each at 2x, and several processes side by side are no faster than one; since T114 a fresh clone, Kaggle's too, fetches the itch.io character packs, `tools/itch.py`). **Here, never Kaggle**: T114's 30 sets took 709 min on Kaggle's T4s, ~3x this cloud (a small frame is mostly Blender's per-frame work, not Cycles); over 2 hours, split into background commands under 2 hours |

- **Over 20 minutes: Kaggle** (`tools/kaggle_render.py`; not character sets, which render here: the table). The session
  commits its scripts, pushes its branch and gives the owner the two
  lines to set in the notebook, `COMMAND = "python3 tools/<script>
  <args>"` and `BRANCH = "<the session's branch>"`; when the owner says it
  has run, the session fetches the `kaggle-render-*` branch the run's log
  names, checks its renders (the art check, one look) and merges it into
  its own branch. An estimate over 10 hours is split into commands under
  10 hours each (Kaggle stops a run at 12 and gives ~30 GPU hours a
  week). The Log row gives Kaggle's time beside the estimate.
  A run that ends in seconds with "Output 0 B" and no lines of ours never held the cell (T173: the owner's notebook had been
  deleted): give them the cell in `tools/kaggle_render.py` again.
- **20 minutes or less: here**, as a background command (a foreground
  one stops at 10 minutes).
- **Here anyway** if a Kaggle run fails once, or the owner says "render
  here".
