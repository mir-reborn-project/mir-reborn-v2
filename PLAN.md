# Mir Reborn — build plan

Read this file at the start of every session, after CLAUDE.md. It says what to
build next and how much effort a session may spend. **Economy of usage is the
first priority: a small finished task beats a large unfinished one.**
Finished milestones and older Log rows are in `PLAN_ARCHIVE.md`. Do not read
it unless a card points you there (gate reviews may grep it).

## Next session (the owner's instruction; rewritten at the end of every session)

- **Before starting:** check that this session's pull request (T40) has a
  green CI check, then merge it (never merge a red one). After the merge,
  open itch.io on your phone: the ground should be drawn (T42) and no error
  panel should appear. If one does, screenshot it and send it in a session
  ("Read PLAN.md. Here are the browser errors.").
- **Model:** Sonnet
- **Paste this as the first message:**

  > Read PLAN.md and do the next task: T41 Character test (one CC0 character rendered at real size beside the mannequins in the Lineup gym). One task, then open a pull request and stop.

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
   with the GitHub tools. Ignore three known stale branches, duplicates
   left unmerged on purpose: `ccr-bf77fb54-1xxtyg` (T23),
   `claude/monster-attack-tells-xaec31` (T18) and
   `claude/t2-merchant-merge-twy626` (a T2 Log line). Never do a task that
   a Log line on any unmerged branch already reports as DONE.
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

## v0.1 — the finish line (owner, 2026-11-17)

Finish what exists; no new zones.

- **Content:** Saltmere with its interiors, the Warrens and the Hollow Deep;
  one hero; both quest chains; levels 1–15 (there is no level cap yet:
  setting one and the XP curve to reach it is part of finishing).
- **Length:** about two hours from a new save to both bosses dead and both
  chains done.
- **Done when** (confirmed by the owner at Gate 8):
  1. a new player gets from a new save to the end in about two hours
     without getting lost or stuck;
  2. every area meets the slice's look (below);
  3. combat and the town have sound;
  4. the hero, NPCs and monsters are no longer mannequin renders;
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

## Owner setup: itch.io (once, before T37's CI run)

About ten minutes from a phone browser (for GitHub's settings pages, switch
the browser to its desktop site).

Not done yet at Gate 8: CI skips the publish step on every run because
the `ITCH_TARGET` variable is not set, so nothing has reached itch.io.

1. Make an itch.io account.
2. itch.io dashboard → **Create new project**: title "Mir Reborn (dev)",
   Kind of project **HTML**, Visibility **Draft** (only you can see it, when
   logged in). Save. Note the page address, `https://<you>.itch.io/<project>`.
3. itch.io → Settings → **API keys** → generate a new key and copy it.
4. GitHub → this repository → Settings → Secrets and variables → Actions:
   - **Secrets** tab → New repository secret: name `BUTLER_API_KEY`, value
     the key from step 3;
   - **Variables** tab → New repository variable: name `ITCH_TARGET`, value
     `<you>/<project>`: the two names in step 2's page address, not the
     project's title (for `https://ann.itch.io/mir-reborn-dev` it is
     `ann/mir-reborn-dev`).
5. After the first CI run that publishes (T37's), open the project's
   **Edit** page once: on the `html5` upload tick "This file will be played
   in the browser", set the viewport to 1280 × 720, tick the mobile-friendly
   option (landscape) and the fullscreen button, and save. (itch.io may word
   these slightly differently.)

Then open `https://<you>.itch.io/<project>` on the phone while logged in. It
shows the last green push of any branch, so a pull request can be checked
before merging; the version in the top-left corner (`v0.0.<run>`) says
which build it is. Judge look, layout and feel there; judge speed on the
APK (a phone browser is slower than the installed app).

## Task queue

Milestones 1–9 are in `PLAN_ARCHIVE.md`. T31 (forge glow) is now a tweak:
the owner sets the light in the dev menu (Lights tab) and pastes the Copy
lines into a tweak session. T32 (people at home) waits in Later until
after the slice (owner, Gate 8).

### Milestone 10 — hear it

Gate 8, 2026-11-17: the owner approved the slice and the v0.1 "done
when" list, chose CC0 sounds and a CC0 test character that a session
fetches itself, and put T32 after the slice. The review found that no web
build has reached itch.io (the owner's setup is not done yet) and that
the web build is 290 MB: the 456 sprite sheets are 16 MB as PNGs but
about 130 MB as GPU-compressed textures, which the `.pck` stores raw,
and the Web preset carries two GPU formats (desktop and phone). A phone
browser can't load that, so T37 comes first. A play note sent after
the answers (dev-menu spawns in the plaza can't be removed) is T38.

Sources the review checked on OpenGameArt (each page says CC0), all under
`https://opengameart.org/sites/default/files/`: "RPG Sound Pack"
(`rpg_sound_pack.zip`), "80 CC0 creature SFX"
(`80-CC0-creature-SFX_0.zip`) and "100 CC0 SFX" (`100-CC0-SFX_0.zip`).
OpenGameArt's search works with curl:
`https://opengameart.org/art-search?keys=<words>` (the advanced search
page returned nothing).

- [x] **T37 Web build for phones** — model: Sonnet (budget 15 tool calls)
  — `sketch`
  - Fix, only in the "Export web build" step of
    `.github/workflows/build.yml`: export from a copy of the project whose
    textures are imported lossless, so the APK and the tests keep their
    GPU-compressed import:
    - `WEB="$RUNNER_TEMP/webproj"`, then `rsync -a --exclude /.git
      --exclude /.godot --exclude /build --exclude /android --exclude
      /tools ./ "$WEB/"`;
    - `find "$WEB" -name '*.import' -delete` (the CI import step made
      them, GPU-compressed);
    - in `$WEB/project.godot`, `sed` `"compress/mode": 2` to
      `"compress/mode": 0`, then `grep -q '"compress/mode": 0'` so a
      silent miss fails the step;
    - `timeout 10m "$GODOT" --headless --path "$WEB" --import`;
    - the existing export, with `--path "$WEB"` and the output
      `"$GITHUB_WORKSPACE/build/web/index.html"`; keep `test -f` and
      `du -sh build/web`, add `ls -l build/web`.
  - `CLAUDE.md`, CI paragraph, one clause: the web build's textures are
    lossless (sharper than the APK's, about four times its texture
    memory), so judge look in the browser and speed on the APK.
  - Files: `.github/workflows/build.yml`, `CLAUDE.md`.
  - No images. Check: CI green; `du -sh build/web` under 80 MB (put it
    and the largest file in the Log); the publish step pushed (if the
    owner did the setup) or was skipped. If the build is still over
    80 MB, log the `ls -l` sizes and stop. If the copy's import or the
    export fails twice, stop and log the first error line.

- [x] **T38 Dev spawns that go away** — model: Sonnet (budget 15 tool
  calls) — `sketch`
  - Owner, after the Gate 8 answers: monsters spawned from the dev menu in
    the plaza could not be removed. Cause, found at the review:
    `dev_menu.gd`'s `spawn` calls `spawn_monster` with `summoned = false`,
    so on a map that respawns (Saltmere) a killed one comes back at its
    spawn tile (`update_monsters`, the `revive_monster` branch); only
    leaving the map (`load_map` clears `monsters`) or restarting removes
    them. Maps with `"respawns": false` (gyms, dungeons, interiors) keep
    kills dead.
  - Fix: `spawn` sets `"dev": true` on the Dictionary `spawn_monster`
    returns; in `update_monsters` a dead `dev` monster is removed after
    its corpse time, as a `summoned` one is, instead of reviving (do not
    set `summoned`: it changes elites and loot). A **Clear** button on the
    Hero tab, by the Spawn buttons, sets `remove` on every `dev` monster
    on the map, alive or dead (the removal at `if monsters[i]["remove"]`
    frees them), and drops the hero's target and any sentry `victim` that
    was one of them.
  - Test, in `tools/tests/dev_menu.gd`, in Saltmere: spawn two, kill one
    (`kill_monster`) and run past its type's `respawn` time: it does not
    come back; press Clear: no `dev` monster is left, and the map's own
    monsters are all still there. Print `PASS dev clear`.
  - Images: one shot of the Hero tab with Clear, viewed once.
  - Files: `dev_menu.gd`, `main.gd` (the dead-monster branch in
    `update_monsters`), `tools/tests/dev_menu.gd`.

- [x] **T39 Combat sound** — model: Sonnet (budget 35 tool calls) —
  `sketch`
  - The game has no audio yet. From the three packs above, pick by file
    name and length (a session can't listen; the owner judges at Gate 9
    and names swaps): grounded and gritty (steel, leather, grunts, wet
    hits), nothing cartoony or synthetic. Trim to 1.5 s at most, convert
    to mono OGG Vorbis (`ffmpeg` from apt, or Python `soundfile`), and
    commit them to `sounds/` as named slots `<id>_<n>.ogg` (up to 3
    variants), with `sounds/CREDITS.md` (file, pack, author, page, CC0).
    `sounds/` stays under 3 MB.
  - New `data/sounds.gd`: `const SOUNDS := {"swing": {"files":
    ["swing_1", "swing_2", "swing_3"], "db": -6.0}, …}`; the file names
    are the slots, as the PNGs are. New `sound.gd`, a Node that `_ready`
    in `main.gd` adds: a pool of 8 `AudioStreamPlayer`s (non-positional,
    the simplest on the web build; the oldest is reused);
    `play(id, at = null)` picks a random variant at pitch 0.94–1.06,
    skips an id played under 0.06 s ago, and for a tile `at` fades with
    distance from the hero (full within 4 tiles, −18 dB at 14, silent
    beyond). An id missing from `SOUNDS` drops `_<part>` from its end
    until one matches (`cry_cave_rat` → `cry_cave` → `cry`). `var played
    := {}` counts plays per id, for tests.
  - Hooks in `main.gd`, one line each:
    - `swing` where the hero's attack animation starts
      (`anim_name = "Attack"` in the hero's animation code);
    - `hit` in `hero_hit_monster` when the blow does damage;
    - `hero_hurt` in `damage_hero` when damage is taken (after the
      god-mode return);
    - `cry_<type>` in `update_monsters` where a monster becomes
      `engaged`, at its tile;
    - `death_<type>` in `kill_monster`, at its tile;
    - `cast` when `use_ability` succeeds; `boss_cast` in `start_cast`;
    - `level_up` next to both `"LEVEL UP"` floaters.
    The boss and two common monsters get their own cry and death; the
    rest use `cry` and `death`.
  - Test: new `tools/tests/sound.gd`, added to `run_all.sh`: every
    `SOUNDS` file loads as an `AudioStream`; a monster spawned next to the
    hero (`spawn_monster`) is fought until it dies, and `sound.played`
    then has `swing`, `hit`, a cry and a death; `sounds/` is under 3 MB.
    Print `PASS sound`. The playthrough must still pass. CI has no sound
    card (Godot uses its dummy driver), which is fine.
  - No images (nothing on screen changes).
  - Files: new `sound.gd`, new `data/sounds.gd`, new `sounds/` (with
    `CREDITS.md`), `main.gd` (the pool and the hooks), new
    `tools/tests/sound.gd`, `tools/tests/run_all.sh`, `CLAUDE.md` (one
    code-map line).

- [x] **T40 Town sound** — model: Sonnet (budget 35 tool calls) —
  `sketch`
  - Ambience, a looping bed per map: a new `"ambience"` key in
    `data/maps.gd` (documented with the other keys at the top). Saltmere
    `"town_day"` plus `"ambience_night": "town_night"`; the Warrens and
    the Hollow Deep `"cave"`; `Interiors.build` sets `"indoor"`; gyms
    none. `sound.gd` gets `ambience(id)`: two looping players that
    crossfade over 2 s, about 14 dB under the effects; `load_map` calls
    it, and in Saltmere it switches between day and night when
    `daynight.lamps_on()` changes. Loops are mono OGG, 30–90 s; set
    `loop = true` on the loaded stream in code (`.import` files are
    git-ignored).
  - Effects: `coins` (gold picked up in `pick_up_at`; a buy, sell or
    buy-back that succeeds in `shop_ui.gd`), `pickup` (an item picked
    up), `door` (when `check_portal` moves the hero).
  - Sources, CC0 only (the page says so). Cave candidates seen at Gate 8,
    licences not checked: "Loopable Dungeon Ambience", "Damp Cavern",
    "Crystal Cave + Mysterious Ambience (seamless loop)". No town or
    harbour bed turned up; try "sea waves", "ocean", "seagulls", "wind",
    "village ambience", "crickets". If no CC0 town bed is found within 8
    tool calls of looking, use a CC0 sea or wind loop for both Saltmere
    ids and say so in the Log. Effects from the three packs. Credits in
    `sounds/CREDITS.md`; `sounds/` stays under 6 MB.
  - Dev menu: a **Sound** tab in `dev_menu.gd`, a button per `SOUNDS` id;
    each tap plays the next variant and shows its file name, so the owner
    can name swaps at Gate 9. If five tabs don't fit the row, narrow the
    tab buttons.
  - Test, in `tools/tests/sound.gd`: every map's ambience ids are in
    `SOUNDS` and their streams loop; Saltmere at Midnight plays
    `town_night`; going through a door plays `door`, and a purchase plays
    `coins`. Print `PASS ambience`.
  - Images: one shot of the Sound tab, viewed once.
  - Files: `sound.gd`, `data/sounds.gd`, `sounds/`, `data/maps.gd`,
    `data/interiors.gd` (the key in `build`), `dev_menu.gd`, `main.gd`
    (calls in `load_map`, `pick_up_at`, `check_portal` and where the
    lamps switch), `shop_ui.gd`, `tools/tests/sound.gd`.

- [ ] **T41 Character test** — model: Sonnet (budget 50 tool calls) —
  `sketch` (a test render)
  - Why: "done when" item 4 (no mannequins). Gate 8 chose a CC0 source a
    session fetches. One CC0 character, rendered at real size, stands
    next to the mannequins in the Lineup gym; Gate 9 judges it and picks
    the source (Mixamo is next if it fails).
  - Source, in this order, at most 8 tool calls of looking:
    1. a CC0 rigged human on OpenGameArt whose armature has the bone
       names of the UAL `Mannequin` (`UAL_GLB` in `render_chars.py`), so
       the clips the pipeline uses play on it unchanged;
    2. otherwise Quaternius's "LowPoly RPG Characters"
       (`https://opengameart.org/content/lowpoly-rpg-characters`; confirm
       CC0 on the page), its plainest-dressed figure with its own rig and
       clips. It is stylised: the gate wants to see whether that reads as
       gritty at 88 px. (Quaternius's "Universal Base Characters", made
       for the UAL rig, are not on OpenGameArt.)
  - Render: in `tools/render_chars.py`, a `CHARS["testchar"]` entry with a
    `"model"` path that `setup_scene` imports instead of the mannequin;
    Idle and Walk, 8 directions, 128 px frames, feet at `FEET`, at its
    true height (1.83 m = 88 px), with the sun and shadow passes the
    others get. Mute bright colours to the town's palette (the owner:
    dark and gritty, not cartoony). Then `tools/pack_sprites.py` (sets
    without raw renders keep their layout). Leave the other sets alone,
    the old flat `hero` set included.
  - Game: one `NPC_TYPES` line, `"testchar"` (set `testchar`, wander 0,
    name "Test: <model name>", not clickable); in `data/gyms.gd` the
    lineup gets it, next to the `townsfolk`.
  - Credits: a line in `tiles/CREDITS.md`.
  - Test: `PASS gyms` (one sprite per NPC kind) and the playthrough.
  - Images: one noon shot of the lineup, the test character beside the
    townsfolk, sentry and merchant, viewed once.
  - Stop: if the model won't import or render at the right size after
    two attempts, stop and log what was tried; the gate then picks
    Mixamo.
  - Files: `tools/render_chars.py`, `sprites/` and `data/sprites.gd` (from
    `pack_sprites.py`), `main.gd` (one `NPC_TYPES` line), `data/gyms.gd`,
    `tiles/CREDITS.md`.

- [x] **T42 Ground in phone browsers** — model: Sonnet (budget 25 tool
  calls) — `fix`
  - Why (owner's play note, 2026-11-19): on itch.io, in the owner's phone
    browser, Saltmere has no ground. Grass, sand and cobbles are black;
    decals float over the black; water, blocks, props and characters
    draw normally. The APK on the same phone looks normal, and the same
    web build is fine in desktop Chromium (checked 2026-11-19), so
    `ground.gdshader` most likely fails to compile under the phone
    browser's tighter WebGL limits: it has 11 samplers (`ground0`–`7`,
    `weights0`/`1`, `noise`) plus Godot's own, and four `float[8]`
    uniform arrays, each element taking a whole vec4 slot in WebGL.
  - Fix, the same look with fewer samplers and uniforms:
    - `build_splat` builds one `Texture2DArray` from the map's ground
      PNGs (water excluded) with `create_from_images`. Each layer is
      RGBA8 at 384 px (cobble 320 and planks 256 are scaled up), with
      mipmaps. The water slot repeats layer 0 and is never sampled. Swap
      slots stay the same: one named PNG per ground.
    - `ground.gdshader`: `uniform sampler2DArray grounds` (filter_linear
      _mipmap, repeat_enable) replaces `ground0`–`7`; `mat_tex` becomes
      `texture(grounds, vec3(uv, float(i)))`. `span`, `relief`, `rigid`
      and `is_water` become one `uniform vec4 mat_info[8]` (x span,
      y relief, z rigid, w water). That's 4 samplers instead of 11 and
      8 uniform slots instead of 32.
  - Accepted costs (owner, 2026-11-19): about 4–5 MB of uncompressed
    ground per map on the APK (it was about 1–2 MB compressed); cobble
    and planks a little softer; a few ms more per map load.
  - Test: `run_all.sh` passes; in the Log, perf_render texture memory
    and Saltmere load time before and after.
  - Images: one noon shot of `w_shore` (beach, grass, water's edge),
    viewed once; it must look as it did before.
  - Stop: if the shot shows the ground changed in look after two tries,
    stop and log it. Only the owner can confirm the fix (itch.io on
    their phone, at Gate 9). If the ground is still black there, the
    next session's card moves `noise` into the array too.
  - Files: `ground.gdshader`, `main.gd` (`build_splat` only),
    `CLAUDE.md` (one line in the `ground.gdshader` paragraph).

- [ ] **GATE 9** — owner plays the web build on itch.io (or the APK) with
  the dev menu. Play notes should cover:
  - **Web build:** does it load on your phone, and how long does it take?
    Is the ground drawn (grass, sand, cobbles; T42)?
  - **Sound:** Dev → Sound plays every sound; name any to swap, or to make
    louder or quieter. Do the beds fit: the town by day and night (harbour,
    talk, gulls, bells, the smithy's anvil), the woods outside the wall
    (birds, wind; owls at night), the beach by the lighthouse, the inn, and
    the dungeons' chant? The `Amb:` buttons play any of them anywhere.
  - **Character test:** Dev → Go → Lineup. Does the test character read
    better than the mannequins at real size? If not, Mixamo is next (an
    Adobe account; you download the files on a tablet or computer and
    upload them).
  - **Combat, in the arena, with sound:** what is missing first now: hit
    reactions, monster variety, something else?
  - **Farmhouse** (asked at Gate 8, no answer): can you walk in from town?
  - **Forge light** (any time, no gate needed): at night outside the
    smithy, Dev → Lights → Add light here, tune it, Copy, and paste the
    lines into a tweak session.
  - The review writes Milestone 11 inside the slice; proposed first: the
    character rollout (hero first) if the test passes, then the plaza's
    buildings.

### Later (decided at a gate, not before)

**Inside v0.1** (ordered at gates; most of it is the slice's art):

- Art, the owner's stated next step for the "primitive" feel: ability
  icons and spell effects, real character models (T41 tests a CC0
  source), richer houses and stalls. Needs its own plan at a gate; art
  cards are `final` only inside the slice.
- Older, more varied buildings for Saltmere (owner, Gate 6: "too similar and
  too modern"): rougher village houses (thatch, crooked timber, wattle,
  lean-tos, no two alike). The plaza's buildings are inside the slice
  (Gate 8); the current tidy `timber_house` kinds go to the v0.2 city.
- Town wall, gates and lighthouse: the same true-size check as the
  houses (the lighthouse is still the old 3x3 render). The slice's street
  ends at a town gate.
- People at home (T32; owner, Gate 8: after the slice): one person in
  every interior, existing sprites. The card is in `PLAN_ARCHIVE.md`,
  Milestone 9.
- Sound after T39–T40: a volume or mute setting; music (a town and a
  dungeon theme) only if the owner asks for it after hearing the beds.
- Firebolt cast (owner, Gate 4: parked until art takes priority): the
  hero turns to or aims at the target and plays a cast animation in all
  eight directions, with a visible bolt. Needs a cast clip rendered for
  the four hero bodies and weapon overlays (T16 pipeline), so plan it
  with the spell effects above. Cleave and Iron Skin want the same.
  Quaternius's "Universal Animation Library 2" (CC0, OpenGameArt, the
  same rig as the mannequin) may hold cast and hit clips.
- Remove the old flat `hero` sprite set (1.1 MB; the owner kept the
  rendered hero at Gate 4). `main.gd` still falls back to `"hero"` for an
  NPC type with no `set`, and `data/sprites.gd` is generated: do it in
  the character rollout after T41 (T41 runs `pack_sprites.py` but leaves
  the set alone).
- Hollow Deep gear tier (owner, Gate 3: wanted, can wait while the feel
  is being settled): a new weapon and armour dropped only there. Each new
  item now needs a `look` and its renders (T16), so plan it with art.
- Combat, after T18: knockback, a hit animation for the hero (the rig
  has one; needs renders), ranged or charging monster attacks that use
  the tell.
- Level cap 15 and the XP curve to reach it in about two hours (v0.1 box).
- Quests: a "bring me N of an item" kind with the "Required" row in the
  quest window; a quest chain that needs both dungeons.
- Talents: a balance pass only if a later gate reports a best tree.
- Split `main.gd` (2,847 lines at Gate 2, 2,992 at T30, 3,029 at Gate 8) into monsters /
  NPCs / map / UI files (top model, one session, no behaviour change). Do
  it when a card can no longer name its functions within the 400-line
  reading limit.
- Before any public release: a smaller APK through a custom engine build
  without 3D (the engine library is 76 MB of the 98 MB download).

**v0.2 and later** (not before v0.1 is done):

- A coastal road (owner, after Gate 6): the world follows a road along
  the coast, zone to zone (separate maps joined by edge portals, as the
  dungeons are, so phone memory stays flat). A larger, more built-up
  fishing town further along it uses the current `timber_house` kinds,
  with new kinds: a town hall and a temple (original faith, no real-world
  or borrowed religions). Saltmere then becomes the older village at one
  end.
- Merchant: a dungeon-gear smith; rotating stock.
- Talents: a fourth tree or more ranks if the level cap rises.

## Parking lot (one line each; reviewed at gates)

- (empty)

## Log

Older rows are in `PLAN_ARCHIVE.md`.

| Date | Task | Status | Tool calls | CI | Notes |
|---|---|---|---|---|---|
| 2026-11-19 | T42 fix: the real cause | DONE | ~6 | local `run_all.sh` all pass | The owner's error panel (Mali-G78, ANGLE, Chrome): `ground.gdshader` failed with "no default precision defined for variable 'float[8]'", from its local `float[8](...)` arrays. Replaced every local array with vec4 pairs (same maths); screenshots unchanged. Keep `web_errors.gd` until the owner confirms the ground, then remove it. Gotcha for CLAUDE.md: no local arrays in shaders. |
| 2026-11-19 | T42 follow-up: still black on the owner's phone (v0.0.137) | DONE | ~8 | playthrough pass locally | The texture array didn't fix it, so the cause isn't the sampler count. Added `web_errors.gd`: web builds show the browser's console errors and the phone's WebGL limits in a panel on screen (tap to hide), so the owner's screenshot gives the real shader error. Remove it once the ground is fixed. |
| 2026-11-19 | T42 Ground in phone browsers (done before T40 at the owner's request) | DONE | ~16 | local `run_all.sh` all pass | Grounds now one `Texture2DArray` + `vec4 mat_info[8]` (4 samplers, 8 uniform slots). Saltmere load 124 → 132 ms; texture memory 35–38 → 41–44 MB in town, +6 MB in dungeons. `w_shore` before/after: same mean colour, ground looks the same. Only the owner's phone browser can confirm the fix. |
| 2026-11-19 | Off-plan: black ground on itch.io (owner's screenshot) | DONE | ~25 | none (`.md` only) | Owner question, no game code. Rendered the beach by the lighthouse natively, natively from the lossless web copy, and as the real web export in desktop Chromium: all three draw the ground. The APK on the owner's phone looks normal too, so only the phone browser fails, most likely on `ground.gdshader`'s WebGL limits. Owner accepted the costs of a texture array: card T42, before Gate 9. |
| 2026-11-19 | Off-plan: CI storage quota (owner reported) | DONE | ~32 | see PR | Re-runs of main's run 119 failed at the APK upload, before any test: "Artifact storage quota has been hit" (private repo on the free plan's 500 MB; about 77 MB of artifacts a run, 119 runs, kept 90 days; the owner's waiting didn't help, most artifacts were still there). The APK now goes to a rolling `dev` pre-release (release files don't count); screenshots and logs are kept one day and a failed upload can't fail the run; on `main` a last step deletes artifacts older than a day. The PR's first run then failed twice installing the virtual display (Ubuntu's mirrors unreachable from the runners): that step now skips apt when xvfb and Mesa are already installed, and drops the unused mesa-utils. The next run passed every test but failed publishing to itch.io: `ITCH_TARGET` held the project's title ("Mir Reborn (dev)/Mir Reborn (dev)"), not `<user>/<game>`; that step now checks the format and is best effort (it reports, but doesn't fail the build). |
| 2026-11-17 | Gate 8 review | DONE | ~37 | none (`.md` only; main green, run 119) | Top model; no game code. The message came without play notes; asked once with four tap questions: slice and "done when" approved, sounds and the test character from CC0 sources a session fetches, T32 after the slice (to Later); nothing on the forge light, farmhouse or combat. Found: the itch.io publish step was skipped on every run (`ITCH_TARGET` unset), and the web build is 290 MB (16 MB of sprite PNGs become ~130 MB per GPU texture format, and the web `.pck` holds two). M9 used 12/25/28/35 calls (T36 5 over its card's 30, all under 40): sizes stand. Render budget: the Hollow Deep is now the worst area, 360 of 400 draw calls (CLAUDE.md baseline updated). Checked OpenGameArt: three CC0 effect packs; no CC0 body for the UAL rig there. Then a play note: dev-menu spawns in the plaza can't be removed (they are not `summoned`, so Saltmere revives them). Milestone 10: T37 web build for phones, T38 dev spawns that go away, T39 combat sound, T40 town sound, T41 character test, Gate 9. M9 cards and the Gate 7 to T36 Log rows moved to the archive. |
| 2026-11-19 | Owner request: town chatter | DONE | ~20 | local playthrough passed | Not a queue card (asked directly by the owner): `chat_ui.gd` (bottom-left chat log, fades after 10 s, line floats over the speaker) + `data/chatter.gd` (silly PG lines); townsfolk, farmers and the innkeeper within 4 tiles pipe up every 9–20 s, one at a time. Hooks in `build_ui`, `spawn_npc`, `update_npcs`, `load_map`. Queue and "Next session" untouched. |
| 2026-11-19 | Owner request: villager chat, groups, pace | DONE | ~15 | local playthrough passed | Not a queue card: tap a townsperson, farmer or the innkeeper to hear a line (they had no tap action before); ~45 more lines; villagers stroll at half speed with 5–12 s pauses; each placed villager gets 0–2 companions (1 on average, own RNG so map spawns stay put) who follow them: 10 villagers became 23. Numbers in `data/chatter.gd`; groups only on maps with `"crowds"` (Saltmere), after CI run 128 failed the dev-menu lineup test (one NPC per kind). |
| 2026-11-19 | T38 Dev spawns that go away | DONE | ~16 | local dev_menu + playthrough passed; CI on the PR | Dev-menu spawns carry `"dev": true` and are removed after their corpse time instead of reviving; Clear (Hero tab, in the blank cell before the Spawn buttons) removes them and drops the hero's target and sentry victims; `PASS dev clear`. Took two shots: the first script toggled the menu open and shut within one frame window. |
| 2026-11-19 | T39 Combat sound | DONE | ~28 | local sound + playthrough passed; CI on the PR | 36 OGGs (336 KB) in `sounds/` from the three OpenGameArt packs (credits in `sounds/CREDITS.md`); `data/sounds.gd`, `sound.gd` (pool of 8, `main.gd` adds it as `sound`); hooks as on the card, but `swing` fires where `attacking = true` is set (the `anim_name` line runs every frame). Own cry/death for fox, skeleton and the boss; the rest use `cry`/`death`. Chosen by file name only, not heard: the owner names swaps at Gate 9. `PASS sound`. |
| 2026-11-19 | T40 Town sound, widened by the owner's message (town: bells, talk, gulls; outside the wall: woods, wind, owls at night; dungeons: a deep chant-like drone) | DONE | ~50 | local run_all passed; CI on the PR | Saltmere has zones (`ambience_zones`: town inside the wall, shore by the lighthouse; the map's own `ambience` is `wilds_day`/`wilds_night`, not the card's `town_day`), and each `AMBIENCES` entry in `data/sounds.gd` is looping layers plus spot sounds panned round the listener; the smithy has an anvil emitter (`sound_spots`); the test checks map ids against `AMBIENCES`. OpenGameArt has no CC0 bells, owls, chant or crowd talk (Freesound is blocked here), so new `tools/gen_sounds.py` synthesises those and cave drips; recordings for gulls, waves, woods, wind, crickets, cave, hearth, anvil, dog, clinks, coins, pickup, door. 37 new slots, `sounds/` 2.5 MB. Picked and synthesised without hearing them (spectrograms and loop seams checked): the owner judges at Gate 9. |
