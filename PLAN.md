# Mir Reborn — build plan

Read this file at the start of every session, after CLAUDE.md. It says what to
build next and how much effort a session may spend. **Economy of usage is the
first priority: a small finished task beats a large unfinished one.**
Finished milestones and older Log rows are in `PLAN_ARCHIVE.md`. Do not read
it unless a card points you there (gate reviews may grep it).

## Next session (the owner's instruction; rewritten at the end of every session)

- **Before starting:** check that this session's pull request has a green
  CI check, then merge it (never merge a red one).
- **Model:** top model
- **Paste this as the first message:**

  > Read PLAN.md and do the next task: GATE 12 (the slice, finished). One task, then stop.

## How a session works

1. The owner merges the last session's pull request **only if its CI check
   is green** (a red check means a broken test reaches `main`: PR #30 was
   merged red on 2026-11-16 and broke `shop.gd`). A pull request that
   changes only `.md` files has no check; merge it. If it is red, do not
   merge; start a fix session with "Read PLAN.md. CI on PR #<n> is red:
   fix only that, then open a pull request." Then the owner starts a **new
   session** on the model named in "Next session" above and pastes its
   message. One task per session, then stop (tweaks are batched; see
   "Tweaks").
2. **Check you are in step before anything else** (added after T18 and T23
   were each built twice on 2026-11-16, because finished branches had no
   pull request and `main` still showed their tasks unticked):
   `git fetch origin main`, read `PLAN.md` from `origin/main`, and work
   from that commit. The task named in the owner's message must be the
   first unticked item in the queue there (passing over items marked
   STOPPED or HELD for a gate). If it is not, **stop without
   writing code** and tell the owner in two lines which task `main` says
   is next and that an earlier pull request is probably unmerged or was
   never opened. To list the candidates, fetch every branch first (a fresh
   clone may know only `main`, and then the list comes back empty even
   with a pull request waiting, as on 2026-11-17):
   `git fetch origin '+refs/heads/*:refs/remotes/origin/*'`, then
   `git branch -r --no-merged origin/main`; also list open pull requests
   with the GitHub tools. Ignore the known stale branches, left unmerged
   on purpose: `ccr-bf77fb54-1xxtyg` (T23),
   `claude/monster-attack-tells-xaec31` (T18),
   `claude/t2-merchant-merge-twy626` (a T2 Log line),
   `ccr-939ec885-o5arnp` (T37's Log line, archived at Gate 9),
   `ccr-2615bdaf-pssth4` (a Later line written after T46, carried over at
   Gate 10),
   `ccr-c432ee1e-f5semw` (a Parking lot line, done another way),
   `claude/draw-call-margin-wall-rim-ls18w4` (T55's CI line, archived at
   Gate 11), `claude/plan-md-t51-updates-5evuev` (T51's first copy, PR
   #83, closed), and every
   branch with no history in common with `main` (`git merge-base` fails:
   sessions of 2026-11-14 and 15). Never do a task that
   a Log line on any unmerged branch already reports as DONE, or that an
   open pull request already does: tell the owner to merge it (T51 was
   built twice on 2026-11-21 while its first pull request waited).
3. Use the model named on the task card. If you are a larger model than the
   card names, say so in one line and carry on.
4. Follow the usage rules. If a stop rule triggers, stop.
5. Finish with the end-of-session steps. A session that ends without an
   open pull request has not finished.

The owner does not plan tasks or answer design questions mid-task. The cards
already hold the decisions; where a card is silent, pick the simplest option
and note it in the log. The owner works from a phone only (no computer, no
Godot editor): everything they see comes through CI builds.

## Usage rules (apply to every task)

- **The card is the spec.** Read the whole card before writing code and
  build what it says, with its names and numbers. A deliberate departure is
  one sentence in the Log, not a surprise (T8 was built twice for this).
- **Scope.** Touch only the files the card lists, plus small hooks in
  `main.gd`. No refactors, no optimisation, no art, no "while I'm here" fixes.
  Put any idea or unrelated bug in the Parking lot as one line.
- **Reading.** Never read `main.gd` whole. `grep -n "^func " main.gd`, then
  read only the functions the card names (about 400 lines at most per task).
  Do not re-read a file you have already read this session. Do not read
  `PLAN_ARCHIVE.md` unless the card names it.
- **New code goes in new files** (`shop_ui.gd`, `data/quests.gd`…), modelled
  on `inventory_ui.gd` / `data/items.gd`, so `main.gd` stops growing.
- **One look.** A card that changes what is on screen takes **one**
  screenshot of the change at its verify step and views it. That costs
  about 1–2k tokens, under a tenth of reading this file, and it catches
  what tests can't (T29 built the forge light under the smithy roof
  without looking; the owner found it at Gate 7). A second shot only if
  the first shows the change failed; log it. Cards that change nothing
  visible take none. (Replaced "No images" on 2026-11-17.) Do not run
  Blender or any `tools/gen_*`/`render_*` script unless the card says so.
- **Sketch or final.** Every card is marked `sketch` or `final`.
  *Sketch*: existing or placeholder art, or a test a card asks for (a
  render, fetched sounds); expected to change; done when it works and
  reads. *Final*: only for work inside the slice (see "v0.1"; approved at
  Gate 8), held to the slice's look. Nothing outside the slice is final
  until the owner passes the finished slice at a gate.
- **The v0.1 fence.** No new maps, zones, building kinds or game systems
  outside the v0.1 box below (the gyms in T36 are test maps, not content).
  An idea outside it goes to Later under "v0.2", one line.
- **No subagents, no web search, no artifacts, no long explanations.**
- **Verifying.** Either run the headless playthrough locally with the output
  cut short (`… -s tools/tests/playthrough.gd 2>&1 | tail -15`), or push and
  read the CI pass/fail table. At most **3** verification runs per task.
- **Performance is frozen.** It is well inside budget; do not measure or tune
  it unless CI's render_budget test fails.

## Tweaks (numbers the owner sets by eye)

A light's strength or position, a colour, a price: these are not cards.
Once T35 is in, the owner sets lights and fires in the dev menu on the
phone, taps **Copy**, and pastes the lines into a session:

> Read PLAN.md and apply these tweaks: <pasted lines>. Then open a pull request and stop.

A tweak session edits only the data lines it is given (`data/maps.gd`,
`data/items.gd`, …), runs the playthrough once, takes no images, has a
budget of **10** tool calls, and adds one Log line. Several tweaks go in
one session. It does not tick or rewrite queue items, and leaves "Next
session" as it is.

## Owner requests

A request that is neither a card nor a tweak either plans or builds.
Planning ends in cards (the draw-call margin took ~12 calls). Building has
a card's budget, 40 tool calls, and the stop rules; past it, commit what
works and write the rest as a card (Gate 11 counted the pianist at ~105
calls with no card, the tavern at ~45).

## Stop rules (the brake on runaway usage)

Stop work at once if any of these happens:

- the same failure survives **2** fix attempts;
- the task has taken about **40** tool calls and is not at the verify step;
- the task needs a design decision the card does not cover and that is not
  trivially reversible;
- the task turns out to need large changes outside the listed files.

When stopping: commit and push what works (never leave the playthrough
broken — revert the broken part if needed), add a Log line with status
`STOPPED` and the reason in one sentence, and end the session. Do not try
another approach. The next gate review will resize the task.

## End-of-session steps

1. Tick the task in the queue (`[x]`).
2. Add one Log line: date, task, DONE/STOPPED, approximate tool calls, CI
   result, one sentence of notes. If Godot was not run locally, CI is the
   only check: after opening the pull request (step 4), wait for the CI run
   on the pushed commit and read its pass/fail table before the final
   message. If it is red, fix it (this counts toward the 3 verification
   runs and the stop rules); never report DONE on a red or unread run.
3. Rewrite the "Next session" block at the top for the first unticked item:
   - a task: the model on its card, and a message of the form "Read PLAN.md
     and do the next task: <id and name> (<one clause from the card>). One
     task, then open a pull request and stop.";
   - a `GATE`: model "top model", "Before starting" tells the owner to open
     the web build on itch.io (or install the APK from the `dev` release) and play for ten
     minutes, using the dev menu to reach anything far away, and the
     message is "Gate <n> review. Read PLAN.md and run the review. Open a
     pull request when done. My play notes: <owner fills in>";
   - "Before starting" always begins by telling the owner to check that
     this session's pull request has a green CI check, then merge it (never
     merge a red one);
   - if this session STOPPED, add that and the reason to "Before starting",
     and mark the task's queue line "STOPPED <date>, held for Gate <n>: do
     not start"; the next item is then the one after it.
4. Commit, push to the session's branch, and **open a pull request to
   `main`**. This is a standing instruction from the owner and applies to
   every session, STOPPED ones too, whatever a general rule about not
   opening pull requests says: the pull request is the only way the ticked
   box reaches `main`, and without it the next session repeats the task.
5. Final message to the owner: what changed and the CI result in three lines
   at most, the pull request's link, then the "Next session" block copied
   word for word.

## Gates (owner oversight)

A `GATE` line in the queue is a hard stop. Do not start the task after it.
Tell the owner to open the web build (or install the APK from the `dev` release) and play for ten
minutes. Notes from anyone else who played the web build are welcome too:
the owner is the only playtester so far, and a nostalgia game is judged by
other people's memories as well.

At a gate the owner starts one **review session on the top model** with their
play notes. That session reads the Log, checks tool-call counts against the
40-call budget, re-sizes or re-orders tasks, writes cards for the next
milestone, checks Later against the v0.1 box, and clears the Parking lot.
It also moves the finished milestone's cards and Log rows to
`PLAN_ARCHIVE.md`, so this file holds only the rules, the open queue,
Later and the recent Log. It writes no game code. This is the only planned
use of the top model.

## v0.1 — the finish line (owner, 2026-11-17; rewritten 2026-11-21)

Finish what exists, at Mir's scale (owner, 2026-11-21: "I want this area to
be as much like Mir as possible"); no new zones.

- **Content:** Saltmere as a Mir-style province with its interiors (owner,
  2026-11-21: one seamless 256×256 map round the town; hunting grounds that
  toughen with distance, spawn lists that refill, map coordinates and a full
  map); the Warrens (two floors and Old Ember's den at the base) and the
  Hollow Deep (three floors and Vael's chamber at the base), with the most
  monsters at the way down and kiting past them part of the game; the
  supply run (potions bought and carried, salts that take you home or out
  of a dungeon, death sends you to town); three classes chosen on a start
  screen (owner, 2026-11-19: Sellsword, Ashcaller, Saltbinder, each with
  three talent trees, mana and a kill power; Milestones 11–12), each as a man
  or a woman (Gate 11); both quest chains; levels 1–15 (T54 set the cap,
  T74 the XP table); the
  north-east wood's native animals (owner, 2026-11-21: deer, boar, hares
  and rooks that graze and run from you; T56–T58). Cards: "Mir's scale"
  in the queue.
- **Length:** set at Gate 14 by timing a new save to both bosses dead and
  both chains done (a first guess: about four hours; it was two before the
  province and the floors).
- **Done when** (confirmed by the owner at Gate 8; item 1's length changed
  2026-11-21):
  1. a new player gets from a new save to the end in about the length
     above without getting lost or stuck;
  2. every area meets the slice's look (below);
  3. combat and the town have sound;
  4. the three classes, NPCs and monsters are no longer mannequin renders;
  5. it runs within budget on the owner's phone.
- Everything else (the coastal road, a larger town, a temple, more
  merchants) is v0.2 and waits in Later.

## The slice (approved by the owner at Gate 8)

One small piece taken to "this is the game" quality before anything else is
polished, so art is made once against a fixed target instead of being
redone (Saltmere's houses have had two generations, T22–T26 replaced the
first, and a third is in Later): the plaza (Odric's stall and the
buildings round it), one street to a town gate, and a stretch of wilds
outside it with foxes; day and night; with sound and the new characters.
It is the look every other area is judged against. Art cards inside it
may be `final`; all other art stays `sketch` until the owner passes the
finished slice at a gate.

## Web build on itch.io

Set up by the owner (the steps are archived). Every green push of any
branch publishes to the owner's draft itch.io page, so a pull request can
be checked before merging; the top-left corner shows which build it is
(`v0.0.<run>`). Judge look, layout and feel there; judge speed on the APK.

## Task queue

Milestones 1–12 are in `PLAN_ARCHIVE.md`. T31 (forge glow) is a tweak: the
owner sets the light in the dev menu (Lights tab) and pastes the Copy lines
into a tweak session. T32 (people at home) waits in Later until after the
slice (owner, Gate 8).

Gate 11, 2026-11-21 (no play notes in the message; four tap questions,
then two on the plan): the classes are "distinct and fair"; item quality
reads "clearly" (T53); the wood's animals "read as real animals" and run
from you (T56–T58); levelling is "still too fast" after T54, so T74 goes
first. Then "characters first": Milestone 13 replaces every mannequin and
the plaza's houses, and Gate 12 passes the finished slice before Mir's
scale (below) makes the province's art against it. The hero is a man or a
woman in every class, picked on the start screen as in Mir; armour still
changes the look, now per class.

### Gate 11 fix

- [x] **T74 Levelling keeps pace** — model: Sonnet (budget 15 tool calls)
  — `sketch`
  - Why: Gate 11, "still too fast". A level costs 50 × level XP and a kill
    pays about hp/2 (15–45), so every level is 3–12 kills of monsters at
    the hero's level, and monsters up to 2 levels below pay in full. In
    Mir each level cost more than the last: minutes at first, hours later.
  - `inventory.gd`: `const XP_TABLE := [55, 76, 106, 148, 205, 285, 397,
    551, 766, 1065, 1481, 2058, 2861, 3977]`, each about 1.39× the one
    before (14,031 XP from level 1 to 15, against 5,250); `xp_to_next(lv)`
    reads `XP_TABLE[lv - 1]` (its last entry from `LEVEL_MAX` on). At the
    hero's own level that is about 4 kills for level 2, 8 for level 6 and
    19 for level 10. The toughest kinds are level 10 and Vael 12, so
    levels 13–15 are slow on purpose until deeper kinds come (Later).
  - `data/monster_types.gd` `XP_LEVEL`: `"free": 1, "drop": 0.25` (the
    rest as it is): full XP only from monsters at most one level below; a
    fox pays 15 up to level 2, 11 at 3, 8 at 4, 4 at 5 and 2 from 6 on.
    Quest XP stays as it is.
  - Test: `levels.gd`: `xp_to_next(1)` is 55 and `xp_to_next(14)` 3977; a
    huge `add_xp` stops at 15 with 0 XP; a fox pays 15 at level 2, 11 at
    3, 8 at 4, and 2 at 6 and at 15; a Gloomfox (level 9) still pays 48 at
    level 7. `PASS levels`. All tests pass: where one levelled the hero by
    kills under the old numbers, change its numbers or give the XP with
    `inv.add_xp`, not the rules.
  - Images: none.
  - Files: `inventory.gd`, `data/monster_types.gd`,
    `tools/tests/levels.gd`, numbers in other `tools/tests/*.gd`.

### Milestone 13 — the characters, and the slice finished

Gate 10 chose Quaternius's CC0 humans for every person (Universal Base
Characters; Modular Character Outfits - Fantasy: 12 outfits from 62 parts,
male and female, three colour textures each); T52 and the tavern built the
pipeline (`setup_ue`, `retarget`, the UAL's clips). When this milestone is
done no mannequin render is left (v0.1's item 4) and the slice is ready for
Gate 12. The hero, the plaza's people and its houses are inside the slice:
`final`.

Hero looks: one set per class, gender and armour look,
`hero_<class>_<g>_<look>` (`sellsword`, `ashcaller`, `saltbinder`; `m`,
`f`; `bare`, `padded`, `leather`, `ember`, the armour `look`s in
`data/items.gd`): 24 sets. Weapon overlays per gender,
`hero_w_<g>_<look>` (`rusty`, `bronze`, `sabre`, `fang`): 8 sets. Sheets
load on first use (`get_tex`), so only the chosen hero's reach memory.
Clips (`ANIMS_HERO`): Idle `Idle_Loop`, Run `Jog_Fwd_Loop`, Attack
`Sword_Attack`, Cast `Spell_Simple_Shoot`, Hit `Hit_Chest`, Death
`Death01`; a clip the UAL lacks is logged and the nearest one used. The
looks are original; the sessions pick parts from the pack's outfits by
these descriptions and list the picks in the Log:

- **Sellsword**, a blade for hire: cropped hair (the woman's tied back),
  a soldier's trousers and boots, a belt; bare is a shirt and jerkin;
  iron grey, worn brown leather, a faded red.
- **Ashcaller**, who calls fire: a hood or cowl (else long hair, the
  woman's braided), a long robe or coat; soot black and ash grey with
  ember-orange trim.
- **Saltbinder**, a salt mystic of the coast: a long coat or mantle, the
  man older and bearded, the woman's long hair streaked grey; bleached
  salt-white and sea grey-green.
- **Armour** swaps the torso and arm parts on every class and keeps the
  class's head, legs and feet: Padded Tunic, a quilted ochre torso;
  Studded Leather, the most leathered torso (T52's Ranger); Emberhide
  Vest, a dark hide torso, black-red. Bare is the class's own torso.

- [x] **T75 Hero looks: the pipeline and the Sellsword** — model: Sonnet
  (budget 45 tool calls) — `final`
  - Why: Gate 11. The hero is four mannequin bodies by armour worn and
    four weapon overlays, the same for every class (T16, `hero_look.gd`).
  - `tools/render_chars.py`: hero looks are made in code, not typed out:
    `HERO_CLASSES` (per class and gender: body, height, hair and its
    tint, the class's parts and colours) and `HERO_ARMOUR` (the parts each
    look swaps in) fill `CHARS`. `setup_ue` learns to dress a figure in
    parts of several outfits, each with its own texture. The woman's body
    as the tavern's (`"body": "female"`, 1.7 m).
  - Render the Sellsword's eight (`hero_sellsword_m_*`,
    `hero_sellsword_f_*`): 8 directions, 128 px frames, true height, the
    sun and shadow passes, `mute`; then `pack_sprites.py`. Log the minutes
    one set takes (T76 plans by it). Nothing uses them yet: the old sets
    stay until T78.
  - Fetch the Quaternius packs and the UAL into `tools/.cache/` as T52 did
    (CLAUDE.md, itch.io); at most 10 tool calls on fetching.
  - Test: all tests pass.
  - Images: one contact sheet at game size, viewed once: the eight looks'
    `Idle` facing 180, and the bare man's `Attack`, `Cast` and `Hit`,
    beside today's `hero_leather`.
  - Files: `tools/render_chars.py`, `tools/pack_sprites.py` (only if a
    new clip needs it), `sprites/` and `data/sprites.gd` (generated).

- [x] **T76 Hero looks: the Ashcaller and the Saltbinder** — model: Sonnet
  (budget 30) — `final`
  - With T75's pipeline, the sixteen `hero_ashcaller_*` and
    `hero_saltbinder_*` sets (their `HERO_CLASSES` entries), rendered in
    the background, then `pack_sprites.py`. If T75's minutes per set put
    the sixteen past two hours, render the Ashcaller's eight only, log it,
    and add the Saltbinder's as the next card (T76b, the same budget).
  - Test: all tests pass.
  - Images: one contact sheet of the sixteen `Idle` frames facing 180 at
    game size, viewed once.
  - Files: `tools/render_chars.py`, `sprites/`, `data/sprites.gd`.

- [x] **T76b Hero looks: the Saltbinder** — model: Sonnet (budget 30) —
  `final`
  - T76 rendered the Ashcaller's eight (one set 8m42s: sixteen would pass
    two hours). Add the `saltbinder` entry to `HERO_CLASSES` (a long coat or
    mantle, the man older and bearded: `Hair_Beard`; the woman's long hair
    streaked grey; bleached salt-white and sea grey-green), render the eight
    `hero_saltbinder_{m,f}_*` sets in the background, then `pack_sprites.py`.
  - Test: all tests pass.
  - Images: one contact sheet of the sixteen `Idle` frames facing 180 at
    game size (Ashcaller's and Saltbinder's), viewed once.
  - Files: `tools/render_chars.py`, `sprites/`, `data/sprites.gd`.

- [x] **T77 Weapons in hand and the start screen's figures** — model:
  Sonnet (budget 35) — `final`
  - The weapon overlays on the new bodies, `hero_w_m_*` and `hero_w_f_*`
    (8 sets), made as T16's: the weapon alone with the bare Sellsword of
    that gender as a holdout, every clip. The weapon models stay
    (`WEAPONS`, `gear_weapon`); map the hand bone to the UE rig's name
    (`Q_BONES`).
  - The start screen's figures at twice the size, `figure_<class>_<g>` (6
    sets): the class's bare look holding the weapon `data/classes.gd`
    gives it (none for the Ashcaller), `Idle` facing 180 only, 256 px
    frames. Then `pack_sprites.py`.
  - Test: all tests pass.
  - Images: one contact sheet, viewed once: each weapon's `Attack` frame
    on a man and on a woman, and the six figures.
  - Files: `tools/render_chars.py`, `sprites/`, `data/sprites.gd`.

- [x] **T78 The hero in play: class, man or woman, cast and hit** — model:
  Sonnet (budget 40) — `final`
  - `inventory.gd`: `hero_gender` (`"m"` or `"f"`) saved beside
    `hero_class`; an old save loads as `"m"`.
  - `hero_look.gd`: `body_set` gives `hero_<class>_<g>_<look>` (with no
    class yet, as in some tests: `sellsword`), `weapon_set` gives
    `hero_w_<g>_<look>`.
  - `start_screen.gd`: Man and Woman buttons under the class plaques, in
    the screen's stone and gold, the chosen one lit; the figure shows
    `figure_<class>_<g>` at 1.3× (today's sprite is scaled 2.6×), with no
    separate weapon sprite; Begin saves both. `data/classes.gd`'s `body`
    and `weapon` give way to the figure sets.
  - `main.gd`: a spell plays `Cast` facing its target (an ability with
    `"clip": "Attack"` in `data/talents.gd` plays `Attack`: Cleave and
    Shoulder Rush); a hit on a standing hero plays `Hit` once, never over
    Attack, Cast or a walk.
  - Out (Later's removal line): the sets `hero`, `hero_bare`,
    `hero_padded`, `hero_leather`, `hero_ember`, `hero_w_rusty`,
    `hero_w_bronze`, `hero_w_sabre`, `hero_w_fang`, and T41's and T52's
    `testchar`, `testbase`, `testbase2` with their `NPC_TYPES` and `CHARS`
    entries and their places in the Lineup gym (`data/gyms.gd`); an NPC
    type with no `set` falls back to `townsfolk`, not `hero`;
    `pack_sprites.py` rewrites `data/sprites.gd`.
  - Test: `start_screen.gd`: Woman, Ashcaller, Begin gives
    `hero_ashcaller_f_bare` and saves `"f"`; `classes.gd`: a Saltbinder
    woman in Studded Leather with the Rusty Shortsword shows
    `hero_saltbinder_f_leather` and `hero_w_f_rusty`, Salt Charm plays
    `Cast`, and a bite while she stands plays `Hit`. All tests pass.
  - Images: one shot of the start screen with Woman picked, viewed once.
  - Files: `inventory.gd`, `hero_look.gd`, `start_screen.gd`, `main.gd`
    (`use_ability`, `damage_hero`, where the hero's frame is chosen,
    `NPC_TYPES`), `data/classes.gd`, `data/talents.gd`, `data/gyms.gd`,
    `tools/render_chars.py` (entries out), `sprites/`, `data/sprites.gd`,
    `tools/tests/start_screen.gd`, `tools/tests/classes.gd`, `CLAUDE.md`
    (code map).

- [x] **T79 Townsfolk** — model: Sonnet (budget 45) — `final`
  - The people still mannequins: `sentry` (Warden Hale wears it tinted),
    `townsfolk` (Tolvar wears it tinted), `farmer` and `merchant` (Odric).
    Each becomes a Quaternius figure (`"ue"` entries, as the tavern's)
    with today's set name and clips, so the game sees no change but three
    new sets:
    - `sentry`: a man in the most armoured parts, a helmet if the pack has
      one, a sword (`WEAPONS`); Idle and Attack.
    - `warden` (new): Warden Hale, an older man, a long coat over the
      sentry's armour, a grey beard; Idle. `NPC_TYPES` `questgiver` wears
      it untinted.
    - `townsfolk` and `townsfolk_f` (new): a man and a woman in plain
      working clothes, light and neutral (the game tints each
      townsperson); Idle and Run (`ANIMS_CIVIL`). `NPC_TYPES` `townsfolk`
      gives the woman's set to the Fishmonger and the Net Mender.
    - `farmer`: work clothes and a straw hat (`gear_strawhat` on the UE
      head bone, or none); Idle and Run.
    - `merchant`: Odric as he is now: a hooded man in a long oxblood coat
      with a pack and a purse (outfit parts, else `gear_pack` and
      `gear_purse`); Idle and Attack (`Interact`).
    - `gravedigger` (new): Tolvar, a stooped older man in a dirt-brown
      smock; Idle. `NPC_TYPES` `gravedigger` wears it untinted.
  - Then `pack_sprites.py`. A gear piece the UE rig won't take is left off
    and logged.
  - Test: all tests pass (the Lineup gym holds kinds, not sets).
  - Images: one shot of the plaza (`w_merchant`) with Odric, Hale and
    townsfolk, viewed once.
  - Files: `tools/render_chars.py`, `sprites/`, `data/sprites.gd`,
    `main.gd` (`NPC_TYPES`, and the townsfolk's set by name where a
    townsperson is spawned).

- [x] **T80 The Bones and the Drowned** — model: Sonnet (budget 40) —
  `sketch`
  - The last mannequins: `skeleton` (Restless Bones, Barrow Bones) and
    `drowned` (the Drowned, and the Saltbinder's thrall tinted pale
    green). Same set names, clips, 256 px frames and feet as today, so the
    game doesn't change.
  - `skeleton`: "Boneman" by sandsound on OpenGameArt (CC0; `boneman.zip`
    holds an md5 and a `.blend`; the mesh is from ScoutingNinja's CC0
    "Dungeon Pack"), with its own idle, walk, attack and dying clips,
    through T57's `animal` stage (no retarget): Idle, Run (its walk),
    Attack, Death (dying); 1.8 m tall; bone-white and grimy, as today's
    set. If it holds no weapon, it fights bare-handed.
  - `drowned`: a Quaternius man in the most ragged parts, skin and cloth
    in today's drowned greys and greens (its `regions`), hair dark
    weed-green; the UAL's zombie clips: Idle `Zombie_Idle_Loop`, Run
    `Zombie_Walk_Fwd_Loop`, Attack `Zombie_Scratch`, Death `Death01`
    (today's clip for any the UAL lacks).
  - A model that is missing, not CC0 or won't import keeps today's set and
    is logged, with no other source tried (Gate 12's reserve: "Skeleton
    with rig" by Gord Goodwin, CC0, `fgc_skeleton.blend`, rigged, no
    clips). Credits in `tiles/CREDITS.md`.
  - Test: all tests pass.
  - Images: one contact sheet, viewed once: both sets' `Idle` and
    `Attack` facing 180 beside the hero, at game size.
  - Files: `tools/render_chars.py`, `sprites/skeleton/`,
    `sprites/drowned/`, `data/sprites.gd`, `tiles/CREDITS.md`.

- [x] **T81 The plaza's houses** — model: Sonnet (budget 45) — `final`
  - Why: Gate 6 ("too similar and too modern"); Gate 9 put the houses
    after the classes. The slice's four buildings are tidy `timber_house`
    presets: the cottage west of the plaza (`bld_8_58`), the townhouse
    east of it (`bld_34_58`), and on the main street to the north gate the
    townhouse (`bld_8_45`) and the smithy (`bld_22_46`).
  - `tools/render_buildings.py`: a village look, each of the four its own
    (no two alike), on the same footprints and doors (the map doesn't
    change):
    - thatch roofs (Poly Haven CC0, `thatch_roof_angled` or
      `reed_roof_04`): thick, with rounded ridges and ragged, sagging
      eaves; the smithy keeps planks (its fire) and gets a lean-to over
      the forge;
    - crooked timber: posts and beams lean and bow a few degrees, seeded
      per building; dark and weathered;
    - wattle and daub between them: cracked clay plaster (`clay_plaster`,
      `rough_plaster_broken`) with patches fallen off over woven wattle
      (drawn in `make_textures()`: Poly Haven has none);
    - rough fieldstone footings (`old_stone_wall_02` or
      `mossy_stone_wall`), a stone chimney on two, a lean-to on the
      cottage and one townhouse, small deep-set windows.
    New presets beside today's (`village_cottage`, `village_house`,
    `village_smithy`), chosen by a building's top-left tile for these
    four only; the rest keep theirs (Later). Re-render the four (`bld_`
    and `bldshadow_`).
  - Test: all tests pass (`screenshots.gd`'s `w_behind_house` see-through
    window still works).
  - Images: one shot of the plaza by day (`w_merchant`), viewed once.
  - Files: `tools/render_buildings.py`, the four `tiles/saltmere/bld_*.png`
    and their `bldshadow_*.png`, `tiles/CREDITS.md`.

- [ ] **GATE 12** — the slice, finished. The owner plays from a new save
  on the phone: each class as a man and as a woman (New hero), the plaza
  and the street to the north gate by day and by night, the foxes outside,
  and the Bones and the Drowned (the dev menu to reach them). Play notes:
  does each class look like itself in every armour, as a man and as a
  woman; do Odric, Hale, the sentries and the townsfolk read as
  Saltmere's people; do the Bones and the Drowned read as monsters; does
  the plaza look like the game (if so, the slice passes and art outside it
  may be `final`); does levelling keep pace now (T74)? Then Mir's scale
  starts.

### Mir's scale: the engine (owner, 2026-11-21)

Owner, 2026-11-21, after two rounds of options: "I want this area to be as
much like Mir as possible." Saltmere becomes one seamless 256×256 province
round the town (about 10× today's land), built the way Mir's client worked:
the whole map is data, only the ground round the hero is built, and only
the monsters near you exist. Both dungeons go down in floors to a boss
chamber at the base: "Something that Mir did well was have a higher
concentration of mobs near the entrance to the next floor. One of the
fundamental feels of the game was kiting to get past mobs to navigate
dungeons." Four tap answers: rewrite the v0.1 box (done), start after
Gate 11, 256×256, write the cards. Other zones (v0.2) may join their land
in other ways (Later).

Today's engine, measured 2026-11-21 (Godot 4.7.2 on a desktop; Saltmere's
rows tiled 2×2 to 4×4, town and all, so pessimistic; a phone is several
times slower):

| Saltmere | Load | Walking, per frame | Plaza draw calls | Memory |
|---|---|---|---|---|
| 80×80 | 0.18 s | 1.7 ms | 320 | 74 MB |
| 160×160 | 0.53 s | 3.6 ms | 700 | 115 MB |
| 240×240 | 2.0 s | 6.6 ms | – | 182 MB |
| 320×320 | 4.9 s | 10.8 ms | 2,150 | 277 MB |

Off-screen ground, props and shadows cost no draw calls; all the growth was
every portal's rings and label (`draw_fx` and `_draw_overlay` draw them
map-wide). 3.0 s of the 320×320 load was `build_block_shadows`
(`wall_nodes.has()` and `move_child` for every shadow: quadratic).
Saltmere reloads each time the hero leaves an interior or a dungeon, so its
load time is felt often.

Ordered at Gate 11 (owner: characters first): these cards start after
Milestone 13 and Gate 12, and their gates are 13 and 14. The engine comes
first: it changes nothing on screen.

- [ ] **T59 The map code in its own file** — model: top model (budget 40
  tool calls) — `sketch`
  - Why: the next cards rebuild how maps load, and they can't name their
    functions within the 400-line reading limit while the map code is
    spread through `main.gd` (3,563 lines at Gate 11). Later's "Split
    main.gd", the map part only.
  - New `world.gd` (preloaded like `hud.gd`, made in `_ready` as `world`,
    with `world.g = self`) takes `load_map` and what it builds with:
    `ground_at` to `build_door`, `place_buildings` to `add_ground_shadow`,
    `build_water` to `draw_decals`, `load_theme`, `build_decal_atlas`, and
    the classes `WallBlock`, `FaceDecal`, `Chunk`, `DoorBeam`, `DoorPost`.
    Helpers the actors also use (`tile_rand`, `diamond`, `shadow_xform`,
    `make_shadow`, `add_actor_shadow`, `sync_actor_shadows`, …) stay in
    `main.gd`. Map state stays on main (`wall_nodes`, `props_by_tile`, …)
    so tests that read `g.<var>` keep working; `world.gd` reaches it as
    `g.<var>`. Main keeps one-line wrappers for what other files and tests
    call (`load_map`, `ground_at`, …).
  - No behaviour change.
  - Test: all tests pass unchanged.
  - Images: none.
  - Files: `main.gd`, new `world.gd`, `CLAUDE.md` (code map), `PLAN.md`
    (Later's split line).

- [ ] **T60 Build only near the hero** — model: top model (budget 45) —
  `sketch`
  - Why: the table above. Today every block, prop, shadow and monster is
    built at load and every list is walked every frame, so a 256×256
    Saltmere would load for seconds on a phone and slow every frame.
  - `world.gd`: the map-wide passes stay (characters, ground, A*, portals,
    markers, lamp positions, splat weights, water, minimap). Everything
    standing on tiles is built per **sector** (16 × 16 tiles, `CHUNK`):
    wall blocks, props and their shadows, structures, buildings (in the
    sector of their top-left tile), doors, torches, lamp glows, decals and
    glows (made when the sector is built, seeded by tile so they come out
    the same every time), the ground and decal chunks, and the
    block-shadow mesh (one per sector).
  - `update_sectors()`, called from `_process`: build every sector within
    `SECTOR_BUILD` (2) sectors of the hero's (Chebyshev), at most 2 a frame
    (all of them at load); free those beyond `SECTOR_FREE` (3). Small maps
    build everything at load.
  - Monsters: spawns are kept per sector; a built sector makes its
    monsters, a freed one removes them and keeps each one's alive or dead
    and respawn time left; a sector with an engaged monster isn't freed.
    NPCs stay map-wide (few, in town); `sync_actor_shadows` and
    `update_prop_fade` skip anything beyond `AI_SLEEP`.
  - The two costs found on 2026-11-21: `build_block_shadows` sorts with no
    list search (per sector), and `draw_fx`/`_draw_overlay` draw a
    portal's rings and label only when it is on screen.
  - `load_map_def(id, def, at)`: `load_map` looks the map up and calls it,
    so tests can load made-up maps.
  - Test: new `tools/tests/big_map.gd` (in `run_all.sh`): loads Saltmere
    and walks plaza → forest for 10 s (as `perf_logic.gd`), timing the load
    and the frames; then the same with Saltmere's rows tiled 4×4 (320×320)
    through `load_map_def`. `PASS big_map` if the big map loads in at most
    3× and walks in at most 1.5× the small map's times, and props and
    monsters are built round the hero where the walk ends. All tests pass;
    `perf_render` within ±10 draw calls of before.
  - Images: one shot while walking over a sector border (nothing missing
    on screen), viewed once.
  - Files: `world.gd`, `main.gd` (`_process`, `update_monsters`,
    `sync_actor_shadows`, `update_prop_fade`, `draw_fx`, `_draw_overlay`),
    new `tools/tests/big_map.gd`, `tools/tests/run_all.sh`, `CLAUDE.md`.

- [ ] **T61 Walls in one draw call a block** — model: Sonnet (budget 40) —
  `sketch`
  - Why: every `WallBlock` draws three faces with `draw_polygon`: three
    draw calls a block, which never batch. Walls are 198 of the Hollow
    Deep's 331 (T55); the province's ridge and crags and the tangled floors
    put more blocks on screen than any map today.
  - `world.gd`: at theme load the theme's block textures (each `top`,
    `side`, `side_alt` and `door` the map's blocks name) go into one atlas
    (rows ≤ 2048 px, like `build_decal_atlas`; pad each cell against mip
    bleed). Each `WallBlock` builds one `ArrayMesh` of its three faces,
    drawn with the atlas and a new `wall.gdshader` that wraps each face's
    running UVs inside its cell (`cell.xy + fract(uv) * cell.zw`), so
    bricks still run on from block to block. The vertex colour's rgb keeps
    the face shade and tint; its alpha is the cell's index into a
    `uniform vec4 cells[16]` (uniform arrays are fine on phone WebGL; local
    arrays are not).
  - Test: all tests pass; `perf_render` three times, the Hollow Deep's
    draw calls logged (about 200 or fewer expected).
  - Images: one shot of the Hollow Deep's walls, viewed once: they look as
    before.
  - Files: `world.gd` (`WallBlock`, theme load), new `wall.gdshader`,
    `CLAUDE.md` (baseline line), `PLAN.md` (Later's draw-call line).

- [ ] **T62 Twelve grounds a map** — model: Sonnet (budget 30) — `sketch`
  - Why: `ground.gdshader` blends at most 8 grounds a map and Saltmere uses
    7; the province's heath, mud, scree and burnt earth need four more.
  - `SPLAT_MAX` 12: a third weights texture (`weights2`), `mat_info[12]`,
    and in the shader a third group of vec4s beside the `_lo`/`_hi` ones
    (no local arrays). The `grounds` array gets 12 layers (about 9 MB, not
    6). The shader still samples only grounds with weight at a pixel.
  - Test: all tests pass; a new gym, `grounds12` (`data/gyms.gd`): twelve
    stripes of ground (today's textures, repeated), loaded without
    `build_splat`'s error.
  - Images: one shot of the gym (twelve stripes, borders as on Saltmere),
    viewed once.
  - Files: `ground.gdshader`, `world.gd` (`build_splat`), `data/gyms.gd`,
    a test, `CLAUDE.md` (the "up to 8 ground types" lines).

- [ ] **T63 Minimap, full map and coordinates** — model: Sonnet (budget
  35) — `sketch`
  - Why: today's minimap draws the whole map at 1.15 px a tile; at 256×256
    it would be 590 px wide. Mir showed where you stand as coordinates, a
    small map round you and a big map.
  - `Minimap` (`main.gd`): maps wider than 96 tiles show a 64 × 64-tile
    window round the hero, the size on screen of today's 80×80 minimap;
    smaller maps as today.
  - Coordinates under it, as Mir did: "Saltmere 131:212" (map name, x:y),
    on every map.
  - A **Map** tab beside Bag and Talents (`hud.gd`): the whole map fitted
    to the screen, the hero's dot, and the labels of dungeon mouths and
    stairs (not house doors); tap to close.
  - `"minimap": "explored"` on a map (the dungeon floors, T70): the
    minimap and the Map tab show only tiles within 6 of where the hero has
    walked on that floor this visit.
  - Test: `tools/tests/hud.gd`: on the 320×320 test map (`load_map_def`,
    T60) the window follows the hero, the coordinates read the hero's
    tile, the Map tab opens and closes, and an explored map hides tiles not
    walked near.
  - Images: one shot with the window and coordinates, viewed once.
  - Files: `main.gd` (`Minimap`), `world.gd` (`build_minimap`), `hud.gd`,
    `tools/tests/hud.gd`.

### Mir's scale: the Saltmere province

- [ ] **T64 The province on paper** — model: Sonnet (budget 35) — `sketch`
  - Why: the owner approves the land's shape before anything is built.
  - `tools/gen_world.py` builds today's 80×80 Saltmere exactly as now (same
    random sequence) and pastes it at `TOWN = (88, 176)` in a 256×256
    grid: the town on the south coast, the sea along the whole south edge.
    The new land comes after it, from its own `random.Random(2026)`,
    following `STORY.md`'s map:
    - the old north cliff becomes an inland ridge with three passes; the
      old east and west rims open where the land runs on;
    - north of the ridge, a river (2–3 tiles wide, west to east, into the
      sea east of the town) with two bridges and a ford;
    - north, the Ember's country: scorched heath, fox earths, burnt
      copses; the Warrens' mouth moves here, 140–170 tiles' walk from the
      north gate (25–30 s at 0.18 s a tile);
    - north-west, the Hollow's country: barrow fields, a frost-killed pine
      wood, standing stones; the Hollow Deep's mouth at its far end, 300 or
      more tiles' walk (about a minute);
    - east along the coast, the salt marsh (soil and pools) with the
      Saltbinders' old seal shrines;
    - west, old oak woods and meadows; along the north edge crags, with a
      pass blocked by a rockfall (the road out, v0.2); sea cliffs at the
      far west and east;
    - a road from the north gate over the ridge and the bridges, tracks
      into each country, and a landmark every 40 tiles or so (a ruined
      watchtower, a lone great tree, a wreck on the shore, a cairn, a
      gibbet) so places get names.
  - This session writes only a picture: `python3 tools/gen_world.py
    --province tools/mockups/province.png` (3 px a tile, coloured by
    ground and kind, a legend, and the A* walking distance from the north
    gate to each dungeon mouth printed on it). `data/world_saltmere.gd`
    stays as it is.
  - Test: none (the game doesn't change).
  - Images: the picture, viewed once. The owner looks at it in the pull
    request before T65 and sends any changes as a tweak session ("Read
    PLAN.md and apply these notes to the province picture: …").
  - Files: `tools/gen_world.py`, `tools/mockups/province.png`.

- [ ] **T65 The province in the game** — model: Sonnet (budget 45) —
  `sketch`
  - `gen_world.py` writes the approved land into `data/world_saltmere.gd`
    (256×256).
  - Every fixed Saltmere tile moves by `TOWN`: `data/maps.gd` gets
    `const TOWN := Vector2i(88, 176)` and writes its Saltmere tiles as
    `Vector2i(x, y) + TOWN` (ambience zones, sound spots, fires, lights,
    `start_view`, `wildlife`); tests and `dev_menu.gd` move their Saltmere
    tiles the same way (grep `Vector2i(` in each file that loads Saltmere;
    other maps' tiles stay); the building renders take new names by the
    same offset (`git mv tiles/saltmere/bld_<x>_<y>.png` and its
    `bldshadow_`; `render_buildings.py` reads the rows, so later renders
    agree).
  - The new land uses only today's art (grass, dirt, sand, soil, water;
    trees, pines, bushes, rocks, stumps; the ridge and crags as `^`
    blocks; barrow mounds and seal shrines as rocks for now) and today's
    monster kinds by country as row characters (T66 replaces them).
  - The dungeon mouths (`D` and `F`, with `R` and `E`) move to their new
    places; the old mouths in the ridge become rock. The new countries
    take the `wilds_*` beds for now.
  - Test: all tests pass with the moved tiles (the playthrough walks the
    new road to the Warrens: it follows `markers["D"]`); `big_map` passes;
    `perf_render` gets spots on the heath and in the barrows, worst under
    400.
  - Images: one shot from the ridge looking north, viewed once.
  - Files: `tools/gen_world.py`, `data/world_saltmere.gd`, `data/maps.gd`,
    `tiles/saltmere/bld_*` and `bldshadow_*` (renamed), `tools/tests/*.gd`,
    `dev_menu.gd`, `CLAUDE.md`.

- [ ] **T66 Hunting grounds: spawn lists and bands** — model: Sonnet
  (budget 40) — `sketch`
  - Why: Mir's servers listed spawns as an area, a kind, a count and a
    respawn time, and the land got tougher with distance from town.
  - New `data/spawns.gd`: `LISTS` by map id, each `{"at": Vector2i, "r":
    6, "kind": "ashen", "count": 8, "respawn": 30.0, "elite": 0.1}`. A list
    puts `count` monsters on free tiles within `r` of `at` (seeded per
    list: the same every load); a dead one comes back after `respawn` s on
    another free tile in its area, never within 12 tiles of the hero.
    `elite` replaces `ELITE.chance` for the list.
  - Saltmere's monsters all come from lists (`gen_world.py` stops writing
    spawn characters; the town stamp's foxes become lists where they
    stood). Bands by walking distance from the north gate: up to 60 tiles,
    foxes and bramble foxes (levels 1–2); the woods, river and heath,
    ashen foxes and Restless Bones (3–4), elites 10%; the marsh, the
    Drowned (5); the barrows, Restless Bones, Gloomfoxes and Barrow Bones
    (4–10), elites 15%. About 350 monsters in about 40 lists; the lists
    round each dungeon mouth are the densest (Mir's mouths were busy).
  - Dungeons keep row-character spawns (T70 builds on them). A list's
    monsters belong to the sectors of the tiles they stand on (T60).
  - Test: new `tools/tests/spawns.gd` (in `run_all.sh`): a list of 8 puts 8
    within `r`; a killed one comes back after its time on another tile in
    its area; nothing spawns within 12 tiles of a town gate.
    `PASS spawns`.
  - Images: one shot of a pack on the heath, viewed once.
  - Files: new `data/spawns.gd`, `world.gd`, `main.gd` (`revive_monster`),
    `tools/gen_world.py`, `data/world_saltmere.gd`, new test, `run_all.sh`.

- [ ] **T67 The new lands' look** — model: Sonnet (budget 50) — `sketch`
  (a test render, like T57)
  - Grounds in T62's four new slots, from Poly Haven (CC0,
    `fetch_textures.py`): heath (heather and bracken), mud, scree, burnt
    earth.
  - Props, real size with their shadows (`render_props3d.py`): dead and
    burnt trees, standing stones and marsh reeds from CC0 models; built in
    code like `"@well"`: a barrow mound (grassy, a stone-lintel door), a
    seal shrine (a ring of salt-white stones), a cairn, the ruined
    watchtower. A model that is missing, not CC0 or won't import is left
    out and logged. Decals: heather tufts, burnt twigs, frost on the
    barrow grass.
  - `gen_world.py` puts them in their countries; run it.
  - Test: all tests pass; `perf_render`'s heath and barrow spots under 400
    draw calls and 100 MB of textures.
  - Images: one contact sheet (`--sheet`) of the new props and grounds at
    game size beside the hero, viewed once.
  - Files: `tools/fetch_textures.py`, `tools/render_props3d.py`,
    `tools/gen_world.py`, `tiles/saltmere/` (new files), `data/props.gd`,
    `data/maps.gd`, `data/world_saltmere.gd`, `tiles/CREDITS.md`.

- [ ] **T68 The new lands' sound** — model: Sonnet (budget 30) — `sketch`
  - Beds and spot sounds (`gen_sounds.py`; CC0 OpenGameArt recordings or
    made in code, as T40): `heath` (wind over open ground, larks by day),
    `marsh` (frogs, curlews, water), `barrows` (a cold low wind, a far
    bell, crows), with night versions where the day bed has birds.
    `ambience_zones` for each country.
  - Test: all tests pass (`sound.gd` checks every slot).
  - Images: none.
  - Files: `tools/gen_sounds.py`, `sounds/`, `sounds/CREDITS.md`,
    `data/sounds.gd`, `data/maps.gd`.

- [ ] **GATE 13** — owner walks the province from a new save on the phone
  (the dev menu to skip ahead). Play notes: does it feel big, and far from
  town out there; can you find both dungeon mouths without getting lost
  (coordinates, the Map tab); is the walk to them too long or too short;
  do the hunting grounds feel like Mir's (how many monsters, how they
  toughen); any stutter while walking or long loads on the phone?

### Mir's scale: the supply run

- [ ] **T69 Potions you carry, salts that take you home** — model: Sonnet
  (budget 40) — `sketch`
  - Why: Mir's loop: buy potions, go out, hunt until they run low or the
    bag is full, read a scroll home. Today potions refill free whenever a
    map loads and when you die, so distance costs nothing.
  - `refill_potions` is no longer called from `load_map` or
    `respawn_hero`; a new save starts with 5 potions and 5 tonics as now.
    The belt holds 20 of each (`BELT_MAX`, `TONIC_MAX`); Odric already
    sells both.
  - Three salts (on the belt, sold by Odric; the names are placeholders):
    **Homeward Salt** (25 gold: after a 2 s cast, broken by a hit, you
    stand on Saltmere's plaza), **Daylight Salt** (15 gold: from a dungeon
    to its mouth; dungeon maps get `"mouth": ["saltmere", "R"]`),
    **Drifting Salt** (10 gold: a random free tile on the same map at
    least 30 tiles away; not underground). A third HUD ring, Salts, opens
    the three with their counts; tap one to use it.
  - Death anywhere wakes you on Saltmere's plaza, as in Mir (today: the
    map's start); nothing else is lost.
  - The save keeps the map and tile you stand on and loading puts you
    there (in a dungeon, on that floor's `<`; in a boss chamber, on the
    floor above's `<`).
  - Test: new `tools/tests/supply.gd` (in `run_all.sh`): no refill on a
    map load or a death; the 21st potion is refused; Homeward Salt from
    the heath lands on the plaza and a hit during the cast cancels it;
    Daylight Salt from the Warrens lands at its mouth; Drifting Salt is
    refused underground; dying in the Hollow Deep wakes you in Saltmere; a
    save on the heath loads on the heath. `PASS supply`. Other tests that
    counted on free refills get potions at their start.
  - Images: one shot of the Salts ring open, viewed once.
  - Files: `data/items.gd`, `inventory.gd`, `hud.gd`, `main.gd`
    (`respawn_hero`, new `use_salt`), `world.gd` (the refill line), new
    test, `run_all.sh`, numbers in `shop.gd`/`economy.gd` if needed.

### Mir's scale: the dungeons go down

- [ ] **T70 Floors, the way down and kiting** — model: Sonnet (budget 40)
  — `sketch`
  - Why: the owner, above: floors with a boss chamber at the base; the
    most monsters at the entrance to the next floor; kiting past them.
  - Stairs are portals with `"stair": true`: no ring, a stair decal, the
    label only within 3 tiles. A floor's `>` leads to the next floor's `<`
    and back.
  - Floors remember: leaving one keeps its monsters (alive or dead, time
    left) by map id; back within `FLOOR_MEMORY` (600 s) you find them as
    you left them, with the time away counted; later the floor is fresh.
    Dungeon kinds get a respawn (today −1): 180 s underground (Mir's
    dungeons refill). Bosses keep −1: a boss chamber map has
    `"boss_respawn": 1800` (s), the kill time is saved, and until then the
    chamber is empty and its exit open.
  - The way down: no spawn within 6 tiles of a floor's `<` (you never
    arrive into a crowd); the floor's densest pack within 10 tiles of `>`,
    and a guardian (`force_elite`, the floor's toughest kind) on the tile
    in front of it. Floors say so with `"gauntlet": {"kinds": [...],
    "count": n}`, placed round `>` at load.
  - Kiting: dungeon maps set `"leash": 18` (today `LEASH` is 10
    everywhere), so a pack follows far enough to be drawn off the way down
    and lost round a loop. Monsters stay slower than the hero (0.4–0.9 s a
    step against the hero's 0.18 s); body blocking and the bite tells stay as
    they are; monsters never follow through a stair. A monster standing on
    `>` has to be drawn off it.
  - Floors set `"minimap": "explored"` (T63).
  - Test: new `tools/tests/floors.gd` (in `run_all.sh`) on a two-floor gym
    and a chamber (`data/gyms.gd`): the stair goes down and back; kills
    stay dead on a quick return and are back after `FLOOR_MEMORY`; nothing
    within 6 of `<`; the guardian stands at `>`; a pack drawn 14 tiles
    from home still chases and gives up past 18; a hero tapping a tile
    past a pack in a 3-wide run gets through to `>`; a killed boss stays
    dead across a save and load until its time is up. `PASS floors`.
  - Images: one shot of a gauntlet round a stair in the gym, viewed once.
  - Files: `main.gd` (`update_monsters`, `check_portal`, `draw_fx`,
    `_draw_overlay`), `world.gd`, `data/monster_types.gd`, `inventory.gd`
    (boss times), `data/gyms.gd`, new test, `run_all.sh`.

- [ ] **T71 Floor layouts** — model: Sonnet (budget 40) — `sketch`
  - New `tools/gen_dungeon.py` writes floors into new `data/dungeons.gd`
    (`FLOORS`, merged into the maps `load_map` knows) from a seed and a few
    numbers per floor: size; rooms (count, sizes); runs 1–3 tiles wide
    (Mir's narrow passages); loops (a share of extra links, so a pack can
    be led round and lost); dead ends; side dens; `<` and `>` far apart (a
    path-length target); the last 25 tiles before `>` widened for the
    gauntlet; spawn characters thin near `<` and thicker towards `>`;
    torches thinning with depth. It lists T72–T73's floors with first-draft
    numbers and writes a preview per floor (`tools/mockups/floor_<id>.png`).
  - It checks every floor: all floor tiles connected, `<` to `>` within its
    target, nothing within 6 of `<`. Boss chambers stay hand-made in
    `data/maps.gd`.
  - Test: `floors.gd` also loads each floor in `data/dungeons.gd` and walks
    `<` → `>` in god mode.
  - Images: one contact sheet of the floor previews, viewed once.
  - Files: new `tools/gen_dungeon.py`, new `data/dungeons.gd`, `world.gd`
    (the merge), `tools/mockups/floor_*.png`, `tools/tests/floors.gd`.

- [ ] **T72 The Warrens go down** — model: Sonnet (budget 40) — `sketch`
  - Floor 1, **the Upper Runs** (keeps the id `warrens`): today's map
    without its boss hall (the den and the long hall), `>` where the hall's
    door was; ashen foxes and cubs.
  - Floor 2, **the Deep Runs** (`warrens_2`): from `gen_dungeon.py`, about
    70×70: tangled narrow runs, side dens, ember vents; ashen foxes, cubs
    and elites; the gauntlet and guardian before `>`. Its last room before
    `>` is the chamber before the boss (`STORY.md`, beat 4; the text comes
    later).
  - The base, **Old Ember's Den** (`warrens_den`): today's boss hall;
    `boss_respawn` 1800; its exit returns to Saltmere (`needs_clear` as
    now).
  - Portals: Saltmere `D` → floor 1 `S`; floor 1 `>` → floor 2 `<`; floor 2
    `>` → the den's `<`; the den's `X` → Saltmere `R`.
  - Test: the playthrough goes down all three; `perf_render` gets a floor-2
    spot; `screenshots.gd` adds `d_deep` (floor 2). All tests pass.
  - Images: one shot of floor 2's gauntlet, viewed once.
  - Files: `data/maps.gd`, `data/dungeons.gd`, `tools/gen_dungeon.py`,
    `tools/tests/playthrough.gd`, `tools/tests/perf_render.gd`,
    `tools/tests/screenshots.gd`, `CLAUDE.md` (the screenshot list).

- [ ] **T73 The Hollow Deep goes down** — model: Sonnet (budget 40) —
  `sketch`
  - Floor 1, **the Barrow Passage** (keeps the id `hollow`): today's
    winding passage and side chambers, `>` where the boss room's door was;
    Gloomfoxes and Hollow Pups.
  - Floor 2, **the Ossuary** (`hollow_2`): rooms of niches and bone-lined
    runs from `gen_dungeon.py`, about 80×80; Barrow Bones and Gloomfoxes.
  - Floor 3, **the Drowned Crypts** (`hollow_3`): flooded galleries (water
    tiles to go round), the darkest floor with the fewest torches; Barrow
    Bones and Gloomfoxes, more of them elite.
  - The base, **Vael's Chamber** (`hollow_chamber`): today's boss room;
    `boss_respawn` 1800.
  - Deeper kinds wait in Later ("Deep-floor and new-land monsters");
    until then the floors use today's.
  - Test: `dungeon2.gd` follows the floors down; `perf_render` gets a
    floor-3 spot. All tests pass.
  - Images: one shot of the Drowned Crypts, viewed once.
  - Files: `data/maps.gd`, `data/dungeons.gd`, `tools/gen_dungeon.py`,
    `tools/tests/dungeon2.gd`, `tools/tests/perf_render.gd`.

- [ ] **GATE 14** — owner plays both dungeons to the base from a new save
  on the phone (the dev menu to skip ahead). Play notes: does getting
  through feel like Mir's dungeons (kiting past packs, the crowd at the way
  down); is running past a pack too easy (if so, the next fix: a monster
  already winding up bites a hero who passes); are the floors too long,
  too short or too tangled; are potions and salts too dear or too cheap; is
  dying back to town too harsh; how long from a new save to both bosses
  dead and both chains done (this sets v0.1's length)?

### Later (decided at a gate, not before)

**Inside v0.1** (ordered at gates; most of it is the slice's art):

- Art after Milestone 13 (owner, Gate 9: the next step for the
  "primitive" feel): ability icons (the HUD's skill rings show names until
  then) and spell effects, richer stalls. Art cards are `final` only
  inside the slice.
- A Quests tab on the HUD with a quest log (T45 has Bag and Talents).
- Older, more varied buildings for the rest of Saltmere (owner, Gate 6:
  "too similar and too modern"): T81's village look on every house
  outside the slice once Gate 12 passes it; the current tidy
  `timber_house` kinds go to the v0.2 city.
- Town wall, gates and lighthouse: the same true-size check as the
  houses (the lighthouse is still the old 3x3 render). The slice's street
  ends at a town gate.
- People at home (T32; owner, Gate 8: after the slice): one person in
  every interior, existing sprites. The card is in `PLAN_ARCHIVE.md`,
  Milestone 9.
- Sound after T39–T40: a volume or mute setting; music (a town and a
  dungeon theme) only if the owner asks for it after hearing the beds.
  Gate 9: every sound kept as a placeholder ("sounds great"); the owner
  names swaps at a later gate (the Sound tab shows file names).
- Spell effects (owner, Gate 4: Firebolt's cast): T78 plays the `Cast`
  clip facing the target; an effect at the hands as each spell leaves
  them waits for the art above.
- Hollow Deep gear tier (owner, Gate 3: wanted, can wait while the feel
  is being settled): a new weapon and armour dropped only there. Each new
  item now needs a `look` and its renders (T16), so plan it with art.
- Combat, after T18: knockback, ranged or charging monster attacks that
  use the tell (the hero's `Hit` clip is T78).
- Quests: a "bring me N of an item" kind with the "Required" row in the
  quest window; a quest chain that needs both dungeons.
- Talents: a balance pass only if a later gate reports a best tree
  (Gate 11: the classes are "distinct and fair").
- More draw-call room if a gate needs it (measured 2026-11-21 in the Hollow Deep): the HUD
  layer costs 86 draw calls on every map (T45). (The wall faces' atlas is T61.)
- Split `main.gd` (2,847 lines at Gate 2, 2,992 at T30, 3,029 at Gate 8,
  3,151 at Gate 9, 3,161 at Gate 10, 3,563 at Gate 11) into monsters /
  NPCs / map / UI files (top model, one session, no behaviour change). Do
  it when a card can no longer name its functions within the 400-line
  reading limit. The map part is T59 (Mir's scale); monsters, NPCs and UI
  remain.
- Deep-floor and new-land monsters (Mir's scale: T66 and T72–T73 use
  today's kinds): kinds of their own, cards at Gate 14. Sources checked at
  Gate 11, all CDmir's on OpenGameArt, CC0, rigged and animated with their
  textures packed (T57's `animal` stage takes them): "Evil Giant Rat"
  (`rat_2.blend`) for the Deep Runs; "Forest Monster"
  (`forest-monster_0.7z`) for the old oak woods or the barrows; "Swamp
  Limule" (`limule-final.blend`) and "Mudeater" (`mudeater.blend`, a
  hunched man) for the salt marsh; "Undead Squirrel"
  (`undeadsquirrell.zip`). His "Goblin" doesn't fit the setting, and he
  has no boneman: T80's Bones are sandsound's "Boneman".
- Before any public release: a smaller APK through a custom engine build
  without 3D (the engine library is 76 MB of the 98 MB download).

**v0.2 and later** (not before v0.1 is done):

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
- Talents: a fourth tree or more ranks if the level cap rises.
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

## Parking lot (one line each; reviewed at gates)

- (none open)

## Log

Older rows are in `PLAN_ARCHIVE.md`.

| Date | Task | Status | Tool calls | CI | Notes |
|---|---|---|---|---|---|
| 2026-11-22 | Owner request: runs failing on the hind | DONE | ~36 | pending | Not a card. `wildlife` failed about one run in six (CI runs 208, 209 and 219's first attempt; locally 3/24 and 11/60): `wild_flee_goal` could pick a tile on the hero's side, so the hind ran at or past the hero, and a step blocked by another animal (the stag standing between them, a rook on the way home) ended the move on the spot, so it settled 1–5 tiles from the hero for 4 s or idled 5 tiles from home. `main.gd` only: flee goals on the far side (any if cornered), a blocked step re-routes round the animal to the same end, and a run that ends within 6 tiles of the hero runs on. Test unchanged; locally wildlife 100/100 (ends 6–8 tiles away) and run_all all pass. |
| 2026-11-22 | T81 The plaza's houses | DONE | ~40 | pending | `render_buildings.py`: presets `village_cottage`, `village_house`, `village_smithy` and `LOOKS` (by top-left tile; (8,45) overrides the second house: no chimney or lean-to, other windows, steeper roof, other daub and thatch). Thatch is a lumpy thick slab with ragged sagging eaves and a ridge roll (`thatch_roof`; Poly Haven `thatch_roof_angled`, `reed_roof_04`); `crooked()` subdivides and warps everything a few degrees; daub with fallen patches over drawn wattle (`clay_plaster`, `rough_plaster_broken`); fieldstone footings (`old_stone_wall_02`, `mossy_stone_wall`); small deep windows. Departure: the smithy's lean-to is the log store on its +u side (the forge stands against the back wall, which the camera can't see). Re-rendered the four `bld_`/`bldshadow_`. All tests pass locally. |
| 2026-11-22 | T80 The Bones and the Drowned | DONE | ~45 | pending | `skeleton` is sandsound's Boneman (CC0): its .blend has only idle and walk, so `render_chars.py` `md5_*` skins the rig with the `.md5anim` attack and dying files (Blender can't read them); fights bare-handed (no weapon). `drowned` is the Peasant parts + Universal head/hands tinted green-grey; the UAL has no zombie clips, so today's clips stay (Idle_Loop, Walk_Loop, Punch_Cross, Death01). Same set names, 256 px frames, feet. All tests pass locally. |
| 2026-11-22 | T79 Townsfolk | DONE | ~45 | pending | `sentry` (Ranger coat, pauldron, helmet, bronze sword), `warden` (new, grey beard, coat skirt), `townsfolk`/`townsfolk_f` (new), `farmer` (straw hat), `merchant` (oxblood Ranger parts, hood, pack, purse), `gravedigger` (new, dirt-brown Peasant parts) rendered as Quaternius figures and packed; `NPC_TYPES` `questgiver`/`gravedigger` wear theirs untinted, Fishmonger and Net Mender get `townsfolk_f` (`"women"` list, `spawn_npc`). `render_chars.py` gear functions now take UE bone names (`B()`); `gear_coat` takes a colour. Pack must be re-downloaded into `tools/.cache` (itch.io, see T52). Tolvar is not stooped (no pose hook); the pack has no heavier armour than Ranger. All tests pass. |
| 2026-11-22 | T78 The hero in play | DONE | ~40 | pending | `inv.hero_gender` (saved; old saves `"m"`), `hero_look.gd` gives `hero_<class>_<g>_<look>` / `hero_w_<g>_<look>`, start screen has Man/Woman tabs and `figure_<class>_<g>` at 1.3×; `start_cast` plays `Cast` facing the target (Cleave and Shoulder Rush carry `"clip": "Attack"`), `damage_hero` plays `Hit` on a standing hero. Old sets `hero*`, `hero_w_*`, `test*` removed (sprites, `sprites.gd`, `render_chars.py` entries, gym); `hero.zip` deleted with its `PACKS` entry, `pack_sprites.py` not re-run (sprites.gd edited to match). Fallback NPC set is `townsfolk`. |
| 2026-11-22 | T77 Weapons in hand + start-screen figures | DONE | ~60 | pending | Eight `hero_w_{m,f}_{rusty,bronze,sabre,fang}` overlays (the bare Sellsword of that gender as holdout, all 6 clips) and six `figure_<class>_<g>` sets (bare look + `FIGURE_WEAPON`, `Idle` 180, 256 px, `ZOOM` 2×), packed. `gear_weapon` maps the hand bone through `Q_BONES` (the blade sits right on the UE hand without changes). A weapon set takes ~10 min (about 80 min for the eight); the sandbox killed the background job twice, so `ONLY=Idle,Run` renders chosen clips. Nothing uses them yet (T78). All tests pass. |
| 2026-11-21 | T76b Hero looks: the Saltbinder | DONE | ~25 | pending | Eight `hero_saltbinder_{m,f}_*` sets rendered (4 in parallel on 4 cores: ~50 min wall) and packed. Picks: long coat = Ranger torso, salt-white (0.84,0.86,0.82); legs/boots sea grey-green; man Hair_SimpleParted + Hair_Beard grey, woman Hair_Long grey. Packs fetched from itch.io (took ~6 calls). All tests pass; contact sheet viewed (Ashcaller's raws were not in this container's cache, so Saltbinder's eight only). |
| 2026-11-21 | T76 Hero looks: the Ashcaller | DONE | ~25 | pending | Eight `hero_ashcaller_{m,f}_*` sets (plan limit: sixteen would pass two hours), rendered and packed; the Saltbinder's eight are T76b. Class: Ranger hood (`"hood"` key in `HERO_CLASSES`, no hair), soot-black legs and boots, ash-grey bare shirt; the pack has no long robe, so the look is a hooded coat (Ranger torso), and no orange trim (dye only). All tests pass. |
| 2026-11-21 | T75 Hero looks: pipeline + Sellsword | DONE | ~60 | green (run 200) | `HERO_CLASSES`/`HERO_ARMOUR`/`hero_spec` in `render_chars.py`; `setup_ue` takes `"parts"` (modular parts, each dyed). Eight `hero_sellsword_{m,f}_{bare,padded,leather,ember}` sets rendered and packed, all 6 clips (Idle, Run, Attack, Cast, Hit, Death). **One set takes 8m42s** (T76's sixteen: ~2.3 h, over its 2 h limit: render the Ashcaller's eight, add the Saltbinder's as T76b). Picks: Peasant Body+Arms (bare faded red; padded ochre), Ranger Body+Arms (leather brown, ember black-red; leather + Pauldron), Ranger Legs and Boots (iron grey / worn brown), hair Buzzed (man) and Buns (woman). Free pack holds only Peasant and Ranger parts, so looks differ by dye more than shape. The woman's rig must come from her Ranger legs (Peasant rig T-posed). All tests pass. |
| 2026-11-21 | T74 Levelling keeps pace | DONE | ~14 | pending | `XP_TABLE` in `inventory.gd`; `XP_LEVEL` free 1, drop 0.25; `levels.gd` updated, PASS. Playthrough, shop, power pass. `economy.gd` reset-price target lowered from 10–25% to 5–25% (it reads 6%: levels now take more kills, gold per level rose): a test number, not a rule. |
| 2026-11-21 | Owner request: Mir's scale (the province and dungeon floors) | DONE | ~50 | none (`.md` only) | Not a queue card: "increase the size of the map 4–8x… a sense of expanse… you need to feel like you are deep into the terrain, not right next to a town". Measured today's engine on Saltmere tiled 2×2 to 4×4 (table under "Mir's scale: the engine"; probe scripts not kept; temporary edits reverted). Two rounds of options; the owner chose Mir's way for Saltmere ("as much like Mir as possible"), floors with a boss chamber at the base, the most monsters at the way down and kiting past them; four tap answers: v0.1 box rewritten, after Gate 11, 256×256, cards written (T59–T73, Gates 12–13, after Gate 11). Next session: Gate 11 (T58 was merged while this was open; merged `main` in, keeping both Log rows; T58 had written Gate 11's block for Sonnet, rewritten to the gate rule: top model, play first). |
| 2026-11-21 | Gate 11 review | DONE | ~45 | none (`.md` only; main green, run 194) | Top model; no game code. No play notes in the message; asked once with four tap questions: the classes are "distinct and fair", item quality reads "clearly" (T53), the wood's animals "read as real animals" and run from you (T56–T58), levelling is "still too fast" (T74: an XP table rising about 1.39× a level, full XP only from monsters at most a level below). Two more on the plan: characters first (Milestone 13: hero looks, weapons and start-screen figures, the hero in play, townsfolk, the Bones and the Drowned, the plaza's houses; Gate 12 passes the slice), then Mir's scale (open PR #87, merged into this branch: T59–T73 unchanged but for their gates, now 13–14); a man or a woman for every class (24 hero looks and 8 weapon sets, split over T75–T77). Since Gate 10 the cards kept their budgets (T53 ~22 of 20; T50 and T58 at 40); T48 went past the two-fix stop rule; T51 was built twice (PR #83 closed, a session lost), hence the open-PR clause in the step check; building requests ran long with no card (the pianist ~105), hence "Owner requests". Checked on OpenGameArt: CDmir's monsters (all CC0, rigged, animated) but no boneman, so T80 uses sandsound's "Boneman" (CC0); Poly Haven's thatch and plaster ids for T81. Archived the Gate 10 fixes, T56, Milestone 12, T57–T58 and their Log rows, CI filled in (main green since run 172; PR #73 had merged red, run 170). |
